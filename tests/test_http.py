from dataclasses import replace
import http.client
import json
from pathlib import Path
import tempfile
import threading
import unittest
from nullradius.config import Config
from nullradius.engine import Engine
from nullradius.server import Server
from nullradius.store import Store
from test_core import FakeSandbox

class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.config=Config(Path(self.temp.name),'s'*48)
        self.store=Store(self.temp.name)
        self.engine=Engine(self.config,self.store,FakeSandbox())
        self.server=Server(('127.0.0.1',0),self.engine)
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.port=self.server.server_address[1]
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join()
        with self.engine.lock:workers=list(self.engine.threads)
        for worker in workers:worker.join()
        self.temp.cleanup()
    def request(self,path,body=None,owner=False,headers=None):
        connection=http.client.HTTPConnection('127.0.0.1',self.port,timeout=3)
        h={'Content-Type':'application/json'}
        if owner:h['Authorization']='Bearer '+self.config.token
        h.update(headers or {})
        connection.request('POST' if body is not None else 'GET',path,json.dumps(body) if body is not None else None,h)
        response=connection.getresponse();data=response.read();status=response.status;connection.close()
        return status,data
    def test_private_api_requires_auth(self):
        self.assertEqual(self.request('/api/runs')[0],401)
        self.assertEqual(self.request('/api/runs',{'kind':'invoice'})[0],401)
    def test_owner_can_run_and_read(self):
        status,body=self.request('/api/runs',{'kind':'invoice'},owner=True)
        self.assertEqual(status,202)
        run=json.loads(body)['id']
        self.assertEqual(self.request('/api/runs/'+run,owner=True)[0],200)
    def test_public_cannot_read_owner_run(self):
        self.engine.config=replace(self.config,public_demo=True)
        run=self.store.create('invoice','rehearsal',public=False)
        self.assertEqual(self.request('/api/runs/'+run)[0],404)
    def test_public_cannot_approve_or_submit_custom(self):
        self.engine.config=replace(self.config,public_demo=True)
        run=self.store.create('invoice','rehearsal',public=True)
        self.assertEqual(self.request('/api/runs/'+run+'/approve',{})[0],401)
        self.assertEqual(self.request('/api/runs',{'kind':'custom','task':'print(1)'})[0],403)
    def test_public_does_not_select_paid_inference(self):
        self.engine.config=replace(self.config,public_demo=True)
        status,body=self.request('/api/runs',{'kind':'invoice','mode':'vultr'})
        self.assertEqual(status,202)
        self.assertEqual(self.store.get(json.loads(body)['id'])['mode'],'rehearsal')
    def test_cross_origin_rejected_even_with_token(self):
        self.assertEqual(self.request('/api/runs',{'kind':'invoice'},True,{'Origin':'https://evil.invalid'})[0],403)
    def test_static_traversal_and_secrets_blocked(self):
        for path in ['/../.env','/%2e%2e/.env','/app.js/../../nullradius/config.py']:
            self.assertEqual(self.request(path)[0],404)
    def test_malformed_kind_no_internal_error(self):
        self.assertEqual(self.request('/api/runs',{'kind':[]},True)[0],400)
    def test_static_ui_is_public(self):
        status,body=self.request('/')
        self.assertEqual(status,200);self.assertIn(b'NULLRADIUS',body)
