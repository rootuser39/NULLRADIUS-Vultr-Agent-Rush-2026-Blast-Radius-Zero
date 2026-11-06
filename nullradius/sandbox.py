"""Docker lifecycle owned by the controller, never by the model.

No host-code execution fallback. No host mounts, credentials, Docker socket or
network are given to workloads. Dedicated VM only: Docker is a trusted boundary.
"""
from dataclasses import dataclass, asdict
import json
import os
import selectors
import shutil
import subprocess
import time
import uuid

LABEL = 'io.invariant.nullradius=workload'

class Unavailable(RuntimeError):
    pass

@dataclass
class Result:
    exit_code: int | None = None
    stdout: str = ''
    stderr: str = ''
    timed_out: bool = False
    output_limited: bool = False
    oom_killed: bool = False
    cleanup: bool = False
    duration_ms: int = 0
    container: str = ''
    runtime_error: str = ''

    def to_dict(self):
        return asdict(self)

class Sandbox:
    def __init__(self, config):
        self.config = config
        self.faulted = False

    def command(self, args, timeout=10, check=True):
        try:
            process = subprocess.run(['docker',*args],capture_output=True,text=True,timeout=timeout)
        except (OSError,subprocess.TimeoutExpired) as exc:
            raise Unavailable('Docker command failed or timed out. Check the daemon and permissions.') from exc
        if check and process.returncode:
            # Docker messages may include code/arguments; never echo untrusted command details.
            raise Unavailable('Docker rejected a lifecycle operation. Run the doctor command on the server.')
        return process

    def ready(self):
        if self.faulted:
            raise Unavailable('Previous container cleanup failed. Restart after inspecting Docker.')
        if not shutil.which('docker'):
            raise Unavailable('Docker CLI not installed. Execution is disabled; there is no host fallback.')
        info = json.loads(self.command(['info','--format','{{json .}}']).stdout)
        if info.get('OSType')!='linux' or not all(info.get(x) for x in ('MemoryLimit','SwapLimit','PidsLimit','CpuCfsQuota')):
            raise Unavailable('Linux Docker with memory, swap, CPU quota and PID limit support is required.')
        self.command(['image','inspect',self.config.image])
        return {'ready':True,'image':self.config.image,'engine':info.get('ServerVersion'),'cgroup':info.get('CgroupVersion')}

    def reap(self):
        """Clean only labeled workloads from an earlier controller instance."""
        ids=self.command(['ps','-aq','--filter','label='+LABEL]).stdout.split()
        for container_id in ids:
            self.command(['rm','-f',container_id])
        return len(ids)

    def create_args(self, name, code):
        return ['create','--name',name,'--label',LABEL,'--network','none','--read-only',
                '--cap-drop','ALL','--security-opt','no-new-privileges=true','--user','65534:65534',
                '--memory','128m','--memory-swap','128m','--cpus','0.5','--pids-limit','32',
                '--ulimit','nofile=64:64','--ulimit','fsize=1048576:1048576',
                '--tmpfs','/tmp:rw,noexec,nosuid,nodev,size=16m,mode=1777',
                '--log-driver','local','--log-opt','max-size=1m','--log-opt','max-file=1','--log-opt','compress=false',
                '--workdir','/tmp',self.config.image,'python','-I','-u','-c',code]

    def run(self, code, seconds=None, emit=lambda *args:None):
        if not isinstance(code,str) or len(code.encode())>65536:
            raise ValueError('Generated code exceeds the 64 KB execution limit.')
        self.ready()
        name='nr-'+uuid.uuid4().hex
        result=Result(container=name)
        start=time.monotonic()
        process=None
        selector=selectors.DefaultSelector()
        streams={'stdout':bytearray(),'stderr':bytearray()}
        deadline=start+(seconds or self.config.execution_seconds)
        created=False
        try:
            self.command(self.create_args(name,code))
            created=True
            emit('sandbox','Restricted container created.',{'container':name,'network':'none','root':'read-only','memory_mb':128,'cpu':0.5,'pids':32})
            process=subprocess.Popen(['docker','start','-a',name],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
            for key, pipe in [('stdout',process.stdout),('stderr',process.stderr)]:
                os.set_blocking(pipe.fileno(),False)
                selector.register(pipe,selectors.EVENT_READ,key)
            while selector.get_map():
                if time.monotonic()>=deadline:
                    result.timed_out=True
                    break
                for key,_ in selector.select(timeout=.1):
                    chunk=os.read(key.fd,4096)
                    if not chunk:
                        selector.unregister(key.fileobj)
                        continue
                    room=self.config.output_bytes-sum(map(len,streams.values()))
                    streams[key.data].extend(chunk[:max(0,room)])
                    if len(chunk)>room:
                        result.output_limited=True
                        break
                if result.output_limited:
                    break
            if result.timed_out or result.output_limited:
                # Detach the client before stopping the workload: a full stdout
                # pipe can otherwise hold Docker's attach stream open during kill.
                process.kill()
                process.wait(timeout=3)
                for pipe in (process.stdout,process.stderr):
                    pipe.close()
                self.command(['kill',name],check=False)
                emit('limit','Execution stopped by controller.',{'timeout':result.timed_out,'output_limit':result.output_limited})
            try:
                process.wait(timeout=3)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=3)
            # Attach-stream EOF can precede the daemon's final exit/OOM state.
            self.command(['wait',name],timeout=3)
            state=json.loads(self.command(['inspect','--format','{{json .State}}',name]).stdout)
            if state.get('Running'):
                result.timed_out=True
                self.command(['kill',name],check=False)
                state=json.loads(self.command(['inspect','--format','{{json .State}}',name]).stdout)
            result.exit_code=state.get('ExitCode')
            result.runtime_error=state.get('Error','')
            result.oom_killed=bool(state.get('OOMKilled'))
        finally:
            selector.close()
            if process:
                if process.poll() is None:
                    process.kill()
                    process.wait(timeout=3)
                for pipe in [process.stdout,process.stderr]:
                    if pipe:
                        pipe.close()
            # Even a timed-out create may have created the container. Remove by preselected name.
            try:
                self.command(['rm','-f',name],check=False)
                remaining=self.command(['ps','-aq','--filter','name=^/'+name+'$']).stdout.strip()
                result.cleanup=not remaining
            except Unavailable:
                result.cleanup=False
            if not result.cleanup:
                self.faulted=True
            emit('cleanup','Container removal verified.' if result.cleanup else 'Cleanup failed; new execution disabled.',{'verified':result.cleanup,'container':name})
        result.stdout=streams['stdout'].decode('utf-8',errors='replace')
        result.stderr=streams['stderr'].decode('utf-8',errors='replace')
        result.duration_ms=round((time.monotonic()-start)*1000)
        return result
