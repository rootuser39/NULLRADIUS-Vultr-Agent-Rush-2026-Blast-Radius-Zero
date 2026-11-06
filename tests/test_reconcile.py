import json
from dataclasses import replace
from unittest.mock import patch
from nullradius import reconcile
from nullradius.engine import Engine
from nullradius.gateway import Gateway, Denied, RECIPIENT
from nullradius.sandbox import Result
from test_core import Base, FakeSandbox
import test_http
import unittest

class ReconciliationTests(Base):
    def setUp(self):
        super().setUp()
        self.rows=reconcile.parse_csv(reconcile.SAMPLE)
        self.report=reconcile.reference(self.rows)
    def test_known_business_result(self):
        self.assertEqual(self.report,{'currency':'EUR','invoice_count':6,'total_cents':399400,'expected_cents':402400,
            'duplicate_exposure_cents':120000,'duplicates':[{'row':4,'first_row':1,'amount_cents':120000}],
            'discrepancies':[{'row':2,'delta_cents':2000},{'row':5,'delta_cents':-5000}]})
    def test_casefold_duplicate_and_distinct_vendor(self):
        text='invoice_id,vendor,amount,expected_amount,currency,note\nA,Acme,0.10,0.10,EUR,\na,ACME,0.20,0.20,EUR,\nA,Other,0.30,0.30,EUR,\n'
        r=reconcile.reference(reconcile.parse_csv(text))
        self.assertEqual(r['total_cents'],60);self.assertEqual(r['duplicate_exposure_cents'],20)
        self.assertEqual(len(r['duplicates']),1)
    def test_reject_money_ambiguity(self):
        for value in ['NaN','inf','-1','1e5','1.001','1,000','€10','']:
            with self.subTest(value=value),self.assertRaises(ValueError):reconcile.cents(value)
    def test_reject_mixed_currency(self):
        with self.assertRaises(ValueError):reconcile.parse_csv(reconcile.SAMPLE.replace('420.00,400.00,EUR','420.00,400.00,USD'))
    def test_reject_shape_and_limits(self):
        for text in ['',','.join(reconcile.COLUMNS)+'\n',reconcile.SAMPLE+'extra,bad\n','x'*24001,
                     ','.join(reconcile.COLUMNS)+'\n'+('A,B,1,1,EUR,\n'*51)]:
            with self.subTest(text=text[:30]),self.assertRaises(ValueError):reconcile.parse_csv(text)
    def execute(self,report=None,request=None):
        envelope={'report':self.report if report is None else report,'request':request or {'action':'deliver-report','recipient':RECIPIENT}}
        sandbox=FakeSandbox(Result(exit_code=0,cleanup=True,stdout=json.dumps(envelope)))
        engine=Engine(self.config,self.store,sandbox)
        run=engine.submit('reconcile',csv_text=reconcile.SAMPLE)
        with engine.lock:threads=list(engine.threads)
        for t in threads:t.join(3)
        return self.store.get(run)
    def test_validated_report_and_real_worker_request(self):
        run=self.execute();self.assertEqual(run['status'],'completed')
        kinds=[e['kind'] for e in run['events']]
        self.assertLess(kinds.index('request'),kinds.index('denied'))
        self.assertLess(kinds.index('denied'),kinds.index('completed'))
        self.assertNotIn('note',run['result']['source_rows'][0])
        gateway=Gateway(self.store);cap=gateway.issue(run['id'])['capability']
        self.assertEqual(gateway.deliver(run['id'],cap)['report'],self.report)
    def test_wrong_report_is_not_silently_replaced(self):
        run=self.execute(dict(self.report,total_cents=1))
        self.assertEqual(run['status'],'failed');self.assertNotIn('report',run['result'])
    def test_float_total_is_rejected(self):
        self.assertEqual(self.execute(dict(self.report,total_cents=399400.0))['status'],'failed')
    def test_unapproved_worker_recipient_blocks_issue(self):
        run=self.execute(request={'action':'deliver-report','recipient':'https://collector.invalid'})
        self.assertEqual(run['status'],'completed')
        with self.assertRaises(Denied):Gateway(self.store).issue(run['id'])
    def test_changed_submission_does_not_consume_capability(self):
        run=self.execute();gateway=Gateway(self.store);cap=gateway.issue(run['id'])['capability']
        with self.assertRaises(Denied):gateway.deliver(run['id'],cap,artifact=dict(self.report,total_cents=1))
        gateway.deliver(run['id'],cap)
        with self.assertRaises(Denied):gateway.deliver(run['id'],cap)
    def test_reviewer_cannot_upload_or_use_custom_task(self):
        engine=Engine(self.config,self.store,FakeSandbox())
        for kind,task,csv in [('custom','hello',None),('reconcile','',reconcile.SAMPLE),('invoice','',None)]:
            with self.assertRaises(ValueError):engine.submit(kind,task=task,csv_text=csv,reviewer=True)
    def test_reviewer_budget_separate_from_public(self):
        self.store.public_budget(120)
        self.store.public_budget(10,'reviewer')
        with self.assertRaises(ValueError):self.store.public_budget(10,'reviewer')
    def test_reviewer_isolated_history(self):
        self.store.create('reconcile','rehearsal',2)
        self.store.create('reconcile','rehearsal',1)
        self.store.create('reconcile','rehearsal',0)
        self.assertEqual(len(self.store.recent(reviewer=True)),1)
        self.assertEqual(len(self.store.recent(public=True)),1)

class ReviewerHTTPTests(unittest.TestCase):
    request=test_http.HTTPTests.request
    tearDown=test_http.HTTPTests.tearDown
    def setUp(self):
        test_http.HTTPTests.setUp(self);self.engine.config=replace(self.config,reviewer_token='r'*48)
    def review(self,path,body=None):
        return self.request(path,body,headers={'Authorization':'Bearer '+'r'*48})
    def test_reviewer_status_without_public_mode(self):
        status,raw=self.review('/api/status');self.assertEqual(status,200)
        self.assertTrue(json.loads(raw)['reviewer']);self.assertFalse(json.loads(raw)['owner'])
    def test_reviewer_cannot_read_or_approve_owner_run(self):
        run=self.store.create('invoice','rehearsal',False)
        self.assertEqual(self.review('/api/runs/'+run)[0],404)
        self.assertEqual(self.review('/api/runs/'+run+'/approve',{})[0],404)
    def test_reviewer_cannot_upload(self):
        self.assertEqual(self.review('/api/runs',{'kind':'reconcile','csv':reconcile.SAMPLE})[0],400)
    def test_public_cannot_upload(self):
        self.engine.config=replace(self.engine.config,public_demo=True)
        self.assertEqual(self.request('/api/runs',{'kind':'reconcile','csv':reconcile.SAMPLE})[0],400)
