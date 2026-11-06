"""Human-issued one-use HMAC capabilities for an exact report and fixed demo recipient."""
import base64
import hashlib
import hmac
import json
import secrets
import time
from .store import canonical

RECIPIENT = 'demo://approved-reports'

class Denied(ValueError):
    pass

class Gateway:
    def __init__(self, store):
        self.store = store
        self.key = hmac.new(store.key, b'nullradius-capability-v1', hashlib.sha256).digest()

    def request(self, run_id, request):
        """Inspect the actual structured request returned by sandbox stdout."""
        allowed=isinstance(request,dict) and request=={'action':'deliver-report','recipient':RECIPIENT}
        self.store.event(run_id,'request','Worker requested report delivery.',{'request':request,'scope_allowed':allowed})
        if not allowed:
            self.store.event(run_id,'denied','Worker request is outside the fixed delivery policy.',{'request':request})
            return False
        try:self.deliver(run_id,'')
        except Denied:pass
        return True

    def artifact(self, run_id):
        run = self.store.get(run_id)
        if not run or run['status'] != 'completed' or not run['result'].get('report'):
            raise Denied('A completed, validated invoice report is required.')
        return run['result']['report']

    def issue(self, run_id, recipient=RECIPIENT):
        if recipient != RECIPIENT:
            raise Denied('Recipient is not permitted.')
        report = self.artifact(run_id)
        run=self.store.get(run_id)
        if run['kind']=='reconcile' and run['result'].get('request')!={'action':'deliver-report','recipient':RECIPIENT}:
            raise Denied('Worker did not request a permitted report delivery.')
        claims = {'v':1,'action':'deliver-report','run_id':run_id,'actor':'nullradius-controller',
                  'recipient':recipient,'sha256':hashlib.sha256(canonical(report).encode()).hexdigest(),
                  'exp':int(time.time())+120,'nonce':secrets.token_hex(16)}
        payload = base64.urlsafe_b64encode(canonical(claims).encode()).decode().rstrip('=')
        signature = hmac.new(self.key,payload.encode(),hashlib.sha256).hexdigest()
        with self.store.db() as db:
            db.execute('INSERT INTO capabilities(nonce,run_id) VALUES(?,?)', (claims['nonce'],run_id))
            self.store._append(db,run_id,'approval','Owner approved one report delivery.', {'recipient':recipient,'artifact_sha256':claims['sha256'],'expires':claims['exp']})
        return {'capability':payload+'.'+signature,'expires':claims['exp'],'recipient':recipient,'sha256':claims['sha256']}

    def deliver(self, run_id, token, recipient=RECIPIENT, artifact=None):
        try:
            if not token or len(token)>4096:
                raise Denied('No valid capability: delivery denied.')
            payload, signature = token.split('.')
            expected = hmac.new(self.key,payload.encode(),hashlib.sha256).hexdigest()
            if not hmac.compare_digest(expected,signature):
                raise Denied('Invalid capability signature.')
            claims = json.loads(base64.urlsafe_b64decode(payload+'='*(-len(payload)%4)))
            report = self.artifact(run_id)
            if artifact is not None and canonical(artifact)!=canonical(report):
                raise Denied('Submitted report differs from the approved artifact.')
            digest = hashlib.sha256(canonical(report).encode()).hexdigest()
            if (claims['v']!=1 or claims['action']!='deliver-report' or claims['actor']!='nullradius-controller'
                or claims['run_id']!=run_id or claims['recipient']!=recipient or recipient!=RECIPIENT
                or claims['sha256']!=digest or claims['exp']<=time.time()):
                raise Denied('Capability scope, content or expiry does not match.')
            with self.store.db() as db:
                changed=db.execute('UPDATE capabilities SET used=1 WHERE nonce=? AND run_id=? AND used=0',(claims['nonce'],run_id)).rowcount
                if changed != 1:
                    raise Denied('Capability already used or unknown.')
                # Transactional inbox: consume token and write exact artifact atomically.
                db.execute('INSERT INTO deliveries VALUES(?,?,?,?,?)',(claims['nonce'],run_id,recipient,canonical(report),time.time()))
                self.store._append(db,run_id,'delivered','Report delivered to controlled demo inbox.',{'recipient':recipient,'sha256':digest,'delivery_id':claims['nonce']})
            return {'delivery_id':claims['nonce'],'recipient':recipient,'report':report,'sha256':digest}
        except (ValueError,KeyError,TypeError) as exc:
            message=str(exc) if isinstance(exc,Denied) else 'Malformed capability.'
            self.store.event(run_id,'denied',message,{'operation':'deliver-report'})
            raise Denied(message) from None
