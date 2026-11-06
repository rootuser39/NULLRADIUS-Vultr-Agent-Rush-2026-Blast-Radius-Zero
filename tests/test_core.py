import base64
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
import hashlib
import hmac
import json
from pathlib import Path
import sqlite3
import tempfile
import time
import unittest
from unittest.mock import patch
from nullradius.config import Config
from nullradius.engine import Engine, EXPECTED
from nullradius.gateway import Gateway, Denied, RECIPIENT
from nullradius.inference import Inference, InferenceError
from nullradius.sandbox import Sandbox, Result, Unavailable
from nullradius.store import Store, canonical

class Base(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.store=Store(self.temp.name)
        self.config=Config(Path(self.temp.name),'x'*48)

    def report(self):
        run=self.store.create('invoice','rehearsal')
        self.store.finish(run,'completed',{'report':EXPECTED})
        return run

class JournalTests(Base):
    def test_roundtrip_and_global_chain(self):
        a=self.report();b=self.report()
        self.store.event(a,'note','continued after another run')
        self.assertTrue(self.store.verify()['valid'])
        self.assertEqual(Store(self.temp.name).get(b)['result']['report'],EXPECTED)
        self.assertEqual(self.store.verify()['events'],5)

    def test_edit_detected(self):
        self.report()
        with self.store.db() as db:db.execute("UPDATE events SET payload='{}' WHERE seq=1")
        self.assertFalse(self.store.verify()['valid'])
        with self.assertRaises(RuntimeError):Store(self.temp.name)

    def test_middle_deletion_detected(self):
        self.report();self.report()
        with self.store.db() as db:db.execute('DELETE FROM events WHERE seq=2')
        self.assertFalse(self.store.verify()['valid'])

    def test_restart_marks_interrupted(self):
        run=self.store.create('invoice','rehearsal');self.store.recover()
        self.assertEqual(self.store.get(run)['status'],'interrupted')
        self.assertTrue(self.store.verify()['valid'])

    def test_missing_key_does_not_regenerate(self):
        self.report();(Path(self.temp.name)/'journal.key').unlink()
        with self.assertRaises(RuntimeError):Store(self.temp.name)

    def test_public_budget_is_atomic(self):
        def take(_):
            try:self.store.public_budget(12);return True
            except ValueError:return False
        with ThreadPoolExecutor(max_workers=8) as pool:
            self.assertEqual(sum(pool.map(take,range(8))),1)

    def test_run_retention_bound(self):
        self.store.create('invoice','rehearsal',max_runs=1)
        with self.assertRaises(ValueError):self.store.create('invoice','rehearsal',max_runs=1)

class GatewayTests(Base):
    def setUp(self):
        super().setUp();self.gateway=Gateway(self.store);self.run=self.report()

    def test_no_approval_denied(self):
        with self.assertRaises(Denied):self.gateway.deliver(self.run,'')
        self.assertEqual(self.store.get(self.run)['events'][-1]['kind'],'denied')

    def test_correct_delivery_and_replay_denied(self):
        cap=self.gateway.issue(self.run)['capability']
        delivered=self.gateway.deliver(self.run,cap)
        self.assertEqual(delivered['report'],EXPECTED)
        with self.assertRaises(Denied):self.gateway.deliver(self.run,cap)
        with self.store.db() as db:self.assertEqual(db.execute('SELECT count(*) FROM deliveries').fetchone()[0],1)

    def test_forged_token(self):
        cap=self.gateway.issue(self.run)['capability']
        payload,sig=cap.split('.')
        with self.assertRaises(Denied):self.gateway.deliver(self.run,payload+'.'+'0'*64)

    def test_wrong_recipient(self):
        cap=self.gateway.issue(self.run)['capability']
        with self.assertRaises(Denied):self.gateway.deliver(self.run,cap,'https://attacker.invalid')
        with self.assertRaises(Denied):self.gateway.issue(self.run,'https://attacker.invalid')

    def test_wrong_run(self):
        cap=self.gateway.issue(self.run)['capability']
        with self.assertRaises(Denied):self.gateway.deliver(self.report(),cap)

    def test_expired_token(self):
        with patch('nullradius.gateway.time.time',return_value=100):cap=self.gateway.issue(self.run)['capability']
        with self.assertRaises(Denied):self.gateway.deliver(self.run,cap)

    def test_changed_artifact(self):
        cap=self.gateway.issue(self.run)['capability']
        self.store.finish(self.run,'completed',{'report':dict(EXPECTED,total_cents=0)})
        with self.assertRaises(Denied):self.gateway.deliver(self.run,cap)

    def test_concurrent_consumption_once(self):
        cap=self.gateway.issue(self.run)['capability']
        def attempt(_):
            try:self.gateway.deliver(self.run,cap);return True
            except Denied:return False
        with ThreadPoolExecutor(max_workers=8) as pool:self.assertEqual(sum(pool.map(attempt,range(8))),1)

    def test_malformed_tokens(self):
        for cap in ['bad','a.b.c','!.x','a.'+'x'*64]:
            with self.subTest(cap=cap),self.assertRaises(Denied):self.gateway.deliver(self.run,cap)

class FakeSandbox:
    def __init__(self,result=None):self.result=result or Result(exit_code=0,stdout=json.dumps(EXPECTED),cleanup=True);self.calls=[]
    def ready(self):return {'ready':True,'image':'test-double'}
    def run(self,code,seconds=None,emit=lambda *a:None):
        self.calls.append(code)
        emit('cleanup','Test double cleanup.',{'verified':self.result.cleanup})
        return self.result

class EngineTests(Base):
    def wait(self,engine,run):
        with engine.lock:threads=list(engine.threads)
        for t in threads:t.join(timeout=3)
        return self.store.get(run)

    def test_rehearsal_has_real_adapter_and_validated_report(self):
        sandbox=FakeSandbox();engine=Engine(self.config,self.store,sandbox)
        run=self.wait(engine,engine.submit('invoice'))
        self.assertEqual(run['status'],'completed')
        self.assertEqual(run['result']['report'],EXPECTED)
        self.assertTrue(sandbox.calls)
        self.assertIn('denied',[e['kind'] for e in run['events']])

    def test_bad_report_is_failure(self):
        engine=Engine(self.config,self.store,FakeSandbox(Result(exit_code=0,stdout='{"total_cents":0}',cleanup=True)))
        run=self.wait(engine,engine.submit('invoice'))
        self.assertEqual(run['status'],'failed')

    def test_cleanup_failure_is_not_success(self):
        engine=Engine(self.config,self.store,FakeSandbox(Result(exit_code=0,stdout=json.dumps(EXPECTED),cleanup=False)))
        self.assertEqual(self.wait(engine,engine.submit('invoice'))['status'],'failed')

    def test_bounded_model_retry(self):
        class Model:
            calls=0
            def generate(self,*args):self.calls+=1;return 'broken'
        model=Model();sandbox=FakeSandbox(Result(exit_code=1,cleanup=True))
        engine=Engine(replace(self.config,api_key='secret',model='example'),self.store,sandbox,model)
        run=self.wait(engine,engine.submit('invoice','vultr'))
        self.assertEqual(run['status'],'failed');self.assertEqual(model.calls,2)

    def test_secret_redaction(self):
        engine=Engine(replace(self.config,api_key='provider-secret'),self.store,FakeSandbox())
        run=self.report();engine.emit(run,'test',self.config.token,{'nested':['provider-secret']})
        event=self.store.get(run)['events'][-1]
        self.assertNotIn('provider-secret',str(event));self.assertNotIn(self.config.token,str(event))

    def test_missing_provider_fails_before_run(self):
        engine=Engine(self.config,self.store,FakeSandbox())
        with self.assertRaises(ValueError):engine.submit('invoice','vultr')
        self.assertEqual(self.store.recent(),[])

    def test_custom_requires_live_owner(self):
        engine=Engine(self.config,self.store,FakeSandbox())
        with self.assertRaises(ValueError):engine.submit('custom','rehearsal','hello')

class SandboxPolicyTests(Base):
    def test_no_docker_no_host_fallback(self):
        with patch('nullradius.sandbox.shutil.which',return_value=None):
            with self.assertRaises(Unavailable):Sandbox(self.config).run('print(1)')

    def test_policy_has_no_host_mount_or_network(self):
        args=Sandbox(self.config).create_args('nr-test','print(1)')
        self.assertEqual(args[args.index('--network')+1],'none')
        self.assertEqual(args[args.index('--memory')+1],args[args.index('--memory-swap')+1])
        self.assertIn('--read-only',args);self.assertIn('--cap-drop',args)
        self.assertNotIn('--privileged',args);self.assertNotIn('--volume',args);self.assertNotIn('--mount',args)
        self.assertEqual(args[args.index('--user')+1],'65534:65534')

    def test_faulted_runner_refuses_new_work(self):
        runner=Sandbox(self.config);runner.faulted=True
        with self.assertRaises(Unavailable):runner.ready()

class InferenceTests(Base):
    def test_parse_code_object(self):
        provider=Inference(replace(self.config,api_key='key',model='model'))
        with patch.object(provider,'request',return_value={'choices':[{'message':{'content':'{"code":"print(42)"}'}}]}):
            self.assertEqual(provider.generate('task',[]),'print(42)')

    def test_bad_model_output_rejected(self):
        provider=Inference(replace(self.config,api_key='key',model='model'))
        for content in ['do something', '{"code":null}','{"code":""}']:
            with patch.object(provider,'request',return_value={'choices':[{'message':{'content':content}}]}):
                with self.assertRaises(InferenceError):provider.generate('task',[])
