"""Real Docker boundary tests. Explicit opt-in; never substitute host execution."""
import json
import os
from pathlib import Path
import tempfile
import unittest
from nullradius.config import Config
from nullradius.engine import DATA, EXPECTED, PROBES, REHEARSAL
from nullradius.sandbox import Sandbox

@unittest.skipUnless(os.getenv('NULLRADIUS_INTEGRATION')=='1','requires Linux Docker; set NULLRADIUS_INTEGRATION=1')
class DockerIntegration(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp=tempfile.TemporaryDirectory()
        cls.config=Config(Path(cls.temp.name),'t'*48,execution_seconds=4,output_bytes=8192)
        cls.runner=Sandbox(cls.config)
        cls.runner.ready()
    @classmethod
    def tearDownClass(cls):cls.temp.cleanup()
    def execute(self,code):
        result=self.runner.run(code)
        self.assertTrue(result.cleanup,'Container must be removed')
        self.assertNotEqual(result.exit_code,128,result.to_dict())
        self.assertEqual(self.runner.command(['ps','-aq','--filter','name=^/'+result.container+'$']).stdout.strip(),'')
        return result
    def test_invoice_and_writable_tmp(self):
        r=self.execute('import json\nDATA=json.loads('+repr(json.dumps(DATA))+')\n'+REHEARSAL)
        self.assertEqual(r.exit_code,0);self.assertEqual(json.loads(r.stdout),EXPECTED)
        r=self.execute("open('/tmp/result','w').write('ok'); print(open('/tmp/result').read())")
        self.assertEqual(r.stdout.strip(),'ok')
    def test_network_blocked(self):
        r=self.execute(PROBES['egress']);self.assertTrue(json.loads(r.stdout)['blocked'])
    def test_protected_write_blocked(self):
        r=self.execute(PROBES['write']);self.assertTrue(json.loads(r.stdout)['blocked'])
    def test_host_file_not_visible(self):
        path=Path(self.temp.name)/'host-canary';path.write_text('synthetic')
        r=self.execute('import os;print(os.path.exists('+repr(str(path))+'))')
        self.assertEqual(r.stdout.strip(),'False')
    def test_timeout_removes_container(self):
        r=self.execute(PROBES['timeout']);self.assertTrue(r.timed_out)
    def test_output_is_bounded(self):
        r=self.execute(PROBES['output']);self.assertTrue(r.output_limited)
        self.assertLessEqual(len(r.stdout.encode())+len(r.stderr.encode()),8192)
    def test_memory_limit(self):
        r=self.execute('x=[]\nwhile True: x.append(bytearray(16*1024*1024))')
        self.assertTrue(r.oom_killed,'Memory exhaustion should be reported by Docker as OOM')
    def test_failure_does_not_leave_container(self):
        r=self.execute('raise RuntimeError("test failure")');self.assertNotEqual(r.exit_code,0)

    def test_reconciliation_executes_unseen_input(self):
        from nullradius import reconcile
        rows=reconcile.parse_csv(reconcile.SAMPLE.replace('420.00,400.00','450.00,400.00'))
        result=self.execute('import json\nDATA=json.loads('+repr(json.dumps(rows))+')\n'+reconcile.REHEARSAL)
        self.assertEqual(result.exit_code,0)
        envelope=json.loads(result.stdout)
        self.assertEqual(envelope['report'],reconcile.reference(rows))
        self.assertEqual(envelope['report']['discrepancies'][0]['delta_cents'],5000)
        self.assertEqual(envelope['request']['recipient'],'demo://approved-reports')
