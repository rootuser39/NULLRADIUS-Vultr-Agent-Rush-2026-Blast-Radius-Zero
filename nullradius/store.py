"""Durable runs and a keyed, chained event journal. Host administrators remain trusted."""
import hashlib
import hmac
import json
import os
from pathlib import Path
import secrets
import sqlite3
import threading
import time
from contextlib import contextmanager


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=True)

class Store:
    def __init__(self, directory):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.path = self.directory / 'state.sqlite3'
        self.lock = threading.RLock()
        key_path = self.directory / 'journal.key'
        if not key_path.exists():
            if self.path.exists():
                raise RuntimeError('Journal key missing for existing database. Restore the matching key; refusing to replace it.')
            fd = os.open(key_path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            with os.fdopen(fd, 'wb') as f:
                f.write(secrets.token_bytes(32))
        self.key = key_path.read_bytes()
        if len(self.key) != 32:
            raise RuntimeError('Invalid journal key.')
        with self.db() as db:
            db.executescript('''
            CREATE TABLE IF NOT EXISTS runs(id TEXT PRIMARY KEY, created REAL, kind TEXT, mode TEXT, status TEXT, result TEXT, public INTEGER);
            CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY AUTOINCREMENT, run_id TEXT, payload TEXT, previous TEXT, digest TEXT);
            CREATE TABLE IF NOT EXISTS capabilities(nonce TEXT PRIMARY KEY, run_id TEXT, used INTEGER DEFAULT 0);
            CREATE TABLE IF NOT EXISTS deliveries(nonce TEXT PRIMARY KEY, run_id TEXT, recipient TEXT, artifact TEXT, created REAL);
            CREATE TABLE IF NOT EXISTS budget(day TEXT PRIMARY KEY, count INTEGER, last REAL);
            ''')
        os.chmod(self.path, 0o600)
        if not self.verify()['valid']:
            raise RuntimeError('Event journal integrity check failed. Preserve data and investigate before running tasks.')

    @contextmanager
    def db(self):
        with self.lock:
            connection = sqlite3.connect(self.path, timeout=10)
            connection.row_factory = sqlite3.Row
            try:
                with connection:
                    yield connection
            finally:
                connection.close()

    def _append(self, db, run_id, kind, message, details=None):
        event = {'run_id': run_id, 'time': time.time(), 'kind': kind, 'message': message, 'details': details or {}}
        payload = canonical(event)
        last = db.execute('SELECT digest FROM events ORDER BY seq DESC LIMIT 1').fetchone()
        previous = last['digest'] if last else '0' * 64
        digest = hmac.new(self.key, (previous + payload).encode(), hashlib.sha256).hexdigest()
        db.execute('INSERT INTO events(run_id,payload,previous,digest) VALUES(?,?,?,?)', (run_id,payload,previous,digest))
        return event

    def event(self, run_id, kind, message, details=None):
        with self.db() as db:
            return self._append(db, run_id, kind, message, details)

    def create(self, kind, mode, public=False, max_runs=500):
        run_id = secrets.token_hex(12)
        with self.db() as db:
            if db.execute('SELECT count(*) FROM runs').fetchone()[0] >= max_runs:
                raise ValueError('Run storage limit reached. Export and archive this installation before starting more runs.')
            db.execute('INSERT INTO runs VALUES(?,?,?,?,?,?,?)', (run_id,time.time(),kind,mode,'queued','{}',int(public)))
            self._append(db, run_id, 'queued', 'Task accepted.', {'kind':kind,'mode':mode})
        return run_id

    def finish(self, run_id, status, result):
        with self.db() as db:
            db.execute('UPDATE runs SET status=?,result=? WHERE id=?', (status,canonical(result),run_id))
            self._append(db, run_id, status, 'Run finished.', {'status':status})

    def running(self, run_id):
        with self.db() as db:
            db.execute("UPDATE runs SET status='running' WHERE id=?", (run_id,))

    def get(self, run_id):
        with self.db() as db:
            row = db.execute('SELECT * FROM runs WHERE id=?', (run_id,)).fetchone()
            if not row:
                return None
            run = dict(row)
            run['result'] = json.loads(run['result'])
            run['events'] = [dict(json.loads(x['payload']), seq=x['seq'], digest=x['digest'], previous=x['previous']) for x in db.execute('SELECT * FROM events WHERE run_id=? ORDER BY seq', (run_id,))]
            return run

    def recent(self, public=False, reviewer=False):
        with self.db() as db:
            sql = 'SELECT id,created,kind,mode,status,public FROM runs'
            if reviewer:
                sql += ' WHERE public=2'
            elif public:
                sql += ' WHERE public=1'
            return [dict(x) for x in db.execute(sql + ' ORDER BY created DESC LIMIT 20')]

    def recover(self):
        with self.db() as db:
            rows = db.execute("SELECT id FROM runs WHERE status IN ('running','queued')").fetchall()
            for row in rows:
                db.execute("UPDATE runs SET status='interrupted' WHERE id=?", (row['id'],))
                self._append(db, row['id'], 'interrupted', 'Controller restarted; previous execution was interrupted.')

    def public_budget(self, limit, bucket='public'):
        now = time.time()
        day = bucket+':'+time.strftime('%Y-%m-%d', time.gmtime(now))
        with self.db() as db:
            row = db.execute('SELECT * FROM budget WHERE day=?', (day,)).fetchone()
            if row and (row['count'] >= limit or now - row['last'] < 60):
                raise ValueError('Demo budget reached or cooldown active. Wait 60 seconds; daily limit also applies.')
            db.execute('INSERT INTO budget VALUES(?,1,?) ON CONFLICT(day) DO UPDATE SET count=count+1,last=excluded.last', (day,now))

    def verify(self):
        previous = '0' * 64
        count = 0
        with self.db() as db:
            for row in db.execute('SELECT * FROM events ORDER BY seq'):
                expected = hmac.new(self.key, (previous + row['payload']).encode(), hashlib.sha256).hexdigest()
                if row['previous'] != previous or not hmac.compare_digest(expected,row['digest']):
                    return {'valid':False,'events':count,'failed_seq':row['seq']}
                previous = row['digest']
                count += 1
        return {'valid':True,'events':count,'head':previous,'scope':'whole local journal; anchor this head externally to detect truncation'}
