"""Small same-origin HTTP API. Keep behind Caddy for public TLS deployments."""
import hmac
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import re
import threading
from urllib.parse import unquote, urlsplit
from .config import ROOT
from .gateway import Denied, RECIPIENT
from .sandbox import Unavailable

RUN_ROUTE=re.compile(r'^/api/runs/([a-f0-9]{24})(?:/(trace|approve|deliver))?$')

class Server(ThreadingHTTPServer):
    daemon_threads=True
    request_queue_size=32
    allow_reuse_address=True

    def __init__(self,address,engine):
        self.engine=engine
        self.http_slots=threading.BoundedSemaphore(24)
        super().__init__(address,Handler)

    def process_request(self,request,address):
        if not self.http_slots.acquire(blocking=False):
            request.close()
            return
        try:super().process_request(request,address)
        except Exception:
            self.http_slots.release()
            raise

    def process_request_thread(self,request,address):
        try:super().process_request_thread(request,address)
        finally:self.http_slots.release()

class Handler(BaseHTTPRequestHandler):
    server_version='NULLRADIUS/0.2'
    protocol_version='HTTP/1.0'

    def setup(self):
        super().setup()
        self.connection.settimeout(10)

    def log_message(self,format,*args):
        # Avoid tokens, request bodies and untrusted paths in access logs.
        pass

    @property
    def engine(self):return self.server.engine

    def send(self,status,data,content_type='application/json'):
        body=json.dumps(data,ensure_ascii=True).encode() if content_type=='application/json' else data
        self.send_response(status)
        self.send_header('Content-Type',content_type)
        self.send_header('Content-Length',str(len(body)))
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('X-Frame-Options','DENY')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src 'self' https://fonts.gstatic.com; img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'; form-action 'self'")
        self.end_headers()
        try:self.wfile.write(body)
        except (BrokenPipeError,ConnectionResetError):pass

    def owner(self):
        auth=self.headers.get('Authorization','')
        return hmac.compare_digest(auth,'Bearer '+self.engine.config.token)

    def reviewer(self):
        token=self.engine.config.reviewer_token
        return bool(token) and hmac.compare_digest(self.headers.get('Authorization',''),'Bearer '+token)

    def permitted_origin(self):
        origin=self.headers.get('Origin')
        return not origin or urlsplit(origin).netloc==self.headers.get('Host')

    def do_GET(self):
        try:self.get()
        except (ValueError,Unavailable) as exc:self.send(503,{'error':str(exc)})
        except Exception:self.send(500,{'error':'Internal controller error.'})

    def get(self):
        path=urlsplit(self.path).path
        if path=='/api/health':
            self.send(200,{'service':'NULLRADIUS','version':'0.2.0','public_demo':self.engine.config.public_demo})
            return
        if path.startswith('/api/'):
            owner=self.owner();reviewer=self.reviewer()
            if not owner and not reviewer and not self.engine.config.public_demo:
                self.send(401,{'error':'Operator token required.'});return
            if path=='/api/status':
                try:docker=self.engine.sandbox.ready()
                except Unavailable as exc:docker={'ready':False,'error':str(exc)}
                self.send(200,{'owner':owner,'reviewer':reviewer,'docker':docker,'inference_configured':bool(self.engine.config.api_key and self.engine.config.model),'model':self.engine.config.model,'recipient':RECIPIENT,'public_demo':self.engine.config.public_demo,'public_limit':self.engine.config.daily_public_runs,'journal':self.engine.store.verify()})
            elif path=='/api/runs':
                self.send(200,{'runs':self.engine.store.recent(public=not owner,reviewer=reviewer and not owner)})
            elif match:=RUN_ROUTE.match(path):
                run=self.engine.store.get(match[1])
                if not run or (not owner and run['public']!=(2 if reviewer else 1)):self.send(404,{'error':'Run not found.'});return
                if match[2] in (None,'trace'):
                    self.send(200,run if not match[2] else {'format':'nullradius-trace-v1','run':run,'journal':self.engine.store.verify(),'note':'Run events are a subset of the global chain. The external head is an integrity anchor, not independent attestation.'})
                else:self.send(405,{'error':'Use POST for this action.'})
            else:self.send(404,{'error':'Unknown endpoint.'})
            return
        if path=='/':path='/index.html'
        root=(ROOT/'ui').resolve()
        target=(root/unquote(path).lstrip('/')).resolve()
        if not target.is_relative_to(root) or not target.is_file() or target.suffix not in ('.html','.css','.js','.svg','.png','.gif','.woff2','.csv'):
            self.send(404,{'error':'Not found.'});return
        self.send(200,target.read_bytes(),mimetypes.guess_type(target.name)[0] or 'application/octet-stream')

    def do_POST(self):
        try:self.post()
        except Denied as exc:self.send(403,{'error':str(exc)})
        except Unavailable as exc:self.send(503,{'error':str(exc)})
        except (ValueError,TypeError,KeyError,json.JSONDecodeError) as exc:self.send(400,{'error':str(exc)[:300] or 'Invalid request.'})
        except Exception:self.send(500,{'error':'Internal controller error.'})

    def post(self):
        if not self.permitted_origin():self.send(403,{'error':'Cross-origin requests are forbidden.'});return
        if self.headers.get('Transfer-Encoding'):
            self.send(400,{'error':'Chunked requests are not supported.'});return
        size=int(self.headers.get('Content-Length','0'))
        if size<2 or size>65536:self.send(413,{'error':'JSON request must be between 2 bytes and 64 KB.'});return
        if self.headers.get('Content-Type','').split(';')[0]!='application/json':
            self.send(415,{'error':'Use application/json.'});return
        owner=self.owner();reviewer=self.reviewer()
        path=urlsplit(self.path).path
        public=not owner and not reviewer and self.engine.config.public_demo and path=='/api/runs'
        if not owner and not reviewer and not public:self.send(401,{'error':'Operator token required.'});return
        payload=json.loads(self.rfile.read(size))
        if not isinstance(payload,dict):raise ValueError('Expected a JSON object.')
        if path=='/api/runs':
            kind=payload.get('kind','invoice');mode=payload.get('mode','rehearsal');task=payload.get('task','')
            if not isinstance(kind,str) or not isinstance(mode,str):raise ValueError('Task kind and mode must be strings.')
            if public:
                if kind not in ('reconcile','invoice','egress','write','timeout','suite') or task:
                    self.send(403,{'error':'Public demo allows fixed synthetic scenarios only.'});return
                # Public requests cannot choose paid inference or inject custom prompts.
                mode='rehearsal'
            csv_text=payload.get('csv')
            if csv_text is not None and kind!='reconcile':raise ValueError('CSV input requires reconciliation mode.')
            if public and csv_text is not None:raise ValueError('Public sample mode does not accept uploaded data. Connect as operator to upload.')
            run_id=self.engine.submit(kind,mode,task,public,csv_text,reviewer=reviewer and not owner)
            self.send(202,{'id':run_id})
        elif match:=RUN_ROUTE.match(path):
            run_id,action=match.groups()
            run=self.engine.store.get(run_id)
            if not run or (not owner and (not reviewer or run['public']!=2)):self.send(404,{'error':'Run not found.'});return
            recipient=payload.get('recipient',RECIPIENT)
            if not isinstance(recipient,str):raise ValueError('Recipient must be a string.')
            if action=='approve':self.send(200,self.engine.gateway.issue(run_id,recipient))
            elif action=='deliver':
                token=payload.get('capability','')
                if not isinstance(token,str):raise ValueError('Capability must be a string.')
                self.send(200,self.engine.gateway.deliver(run_id,token,recipient,payload.get('report')))
            else:self.send(404,{'error':'Unknown operation.'})
        else:self.send(404,{'error':'Unknown endpoint.'})
