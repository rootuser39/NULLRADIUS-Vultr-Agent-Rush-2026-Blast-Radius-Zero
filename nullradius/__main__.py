import argparse
import json
import os
import secrets
import signal
import sys
import threading
import time
from .config import Config, ROOT, load_env
from .engine import Engine
from .inference import Inference
from .sandbox import Sandbox, Unavailable
from .server import Server
from .store import Store


def main():
    parser=argparse.ArgumentParser(description='NULLRADIUS / INVARIANT')
    parser.add_argument('command',choices=['init','doctor','models','serve','smoke','verify','token','enable-reviewer'])
    args=parser.parse_args()
    if args.command=='init':
        path=ROOT/'.env'
        if path.exists():
            print('.env already exists; credentials preserved.')
            return
        fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w') as f:
            f.write('NULLRADIUS_TOKEN='+secrets.token_urlsafe(36)+'\nNULLRADIUS_HOST=127.0.0.1\nNULLRADIUS_PORT=8080\nNULLRADIUS_PUBLIC_DEMO=0\nVULTR_INFERENCE_API_KEY=\nVULTR_MODEL=\n')
        print('Created private .env. Run the token command to view your local console access token. Configure Vultr key/model before live inference.')
        return
    if args.command=='enable-reviewer':
        path=ROOT/'.env'
        if not path.exists():raise ValueError('Run init first.')
        value=secrets.token_urlsafe(36)
        lines=[line for line in path.read_text().splitlines() if not line.startswith('NULLRADIUS_REVIEWER_TOKEN=')]
        path.write_text('\n'.join(lines)+'\nNULLRADIUS_REVIEWER_TOKEN='+value+'\n')
        path.chmod(0o600)
        print('Reviewer token (share privately with judges; restart service): '+value)
        return
    config=Config.from_env()
    if args.command=='token':
        print(config.token)
        return
    if args.command=='models':
        for model in Inference(config).models():print(model)
        return
    if args.command=='doctor':
        try:
            docker=Sandbox(config).ready()
        except Unavailable as exc:
            print(json.dumps({'docker_ready':False,'error':str(exc)},indent=2));sys.exit(1)
        print(json.dumps({'docker':docker,'vultr_configured':bool(config.api_key and config.model),'model':config.model,'listen':f'{config.host}:{config.port}'},indent=2))
        return
    store=Store(config.data)
    if args.command=='verify':
        print(json.dumps(store.verify(),indent=2));return
    # Single controller lock also prevents a second instance reaping active workloads.
    import fcntl
    with open(config.data/'controller.lock','w') as lock:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:raise RuntimeError('A controller or smoke test is already running for this data directory.')
        sandbox=Sandbox(config)
        sandbox.ready()
        removed=sandbox.reap()
        store.recover()
        engine=Engine(config,store,sandbox)
        if args.command=='smoke':
            ids=[engine.submit('reconcile','rehearsal'),engine.submit('suite')]
            deadline=time.monotonic()+120
            while time.monotonic()<deadline:
                runs=[store.get(x) for x in ids]
                if all(r['status'] not in ('queued','running') for r in runs):break
                time.sleep(.2)
            runs=[store.get(x) for x in ids]
            ok=all(r['status']=='completed' for r in runs)
            if ok:
                cap=engine.gateway.issue(ids[0])
                delivery=engine.gateway.deliver(ids[0],cap['capability'])
                print('Scoped delivery succeeded:',delivery['delivery_id'])
            print(json.dumps({'passed':ok,'runs':[{'id':r['id'],'kind':r['kind'],'status':r['status'],'result':r['result']} for r in runs],'journal':store.verify()},indent=2))
            if not ok:sys.exit(1)
            return
        server=Server((config.host,config.port),engine)
        print(f'NULLRADIUS listening on http://{config.host}:{config.port}; removed {removed} orphan workloads. Token required for owner operations.',flush=True)
        def stop(*_):threading.Thread(target=server.shutdown,daemon=True).start()
        signal.signal(signal.SIGTERM,stop);signal.signal(signal.SIGINT,stop)
        try:server.serve_forever()
        finally:
            server.server_close()
            with engine.lock:workers=list(engine.threads)
            for worker in workers:worker.join(timeout=120)

if __name__=='__main__':
    try:main()
    except (ValueError,RuntimeError,OSError) as exc:
        print('ERROR:',str(exc),file=sys.stderr);sys.exit(1)
