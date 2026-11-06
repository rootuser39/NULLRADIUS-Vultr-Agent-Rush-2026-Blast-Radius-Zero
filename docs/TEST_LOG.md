# NULLRADIUS — Security Experiment Log

_Last updated: 2026-11-05._

## Evidence quality
Results below are taken from user-supplied terminal screenshots or messages during interactive development. There is **no automated CI evidence** yet. Do not substitute these manual tests for an independent security assessment.

### T-001 — Container network egress

**Status:** PASS (observed via terminal screenshot)

**Command:**
```bash
docker run --rm --network none --memory 128m --cpus 0.5 --pids-limit 64 \
  --read-only --cap-drop ALL --security-opt no-new-privileges \
  --user 65534:65534 python:3.12-alpine \
  python -c 'import socket; socket.create_connection(("1.1.1.1", 443), timeout=2)'
```

**Observed:** `OSError: [Errno 101] Network unreachable`.

**What it establishes:** That specific container was unable to make that outbound connection using the normal network stack with Docker networking disabled.

**What it does not establish:** Host compromise resistance, hypervisor protection, DNS policy, or prevention of all possible information leakage.

### T-002 — Read-only container root filesystem

**Status:** PASS (reported by user)

**Command:**
```bash
docker run --rm --network none --memory 128m --cpus 0.5 --pids-limit 64 \
  --read-only --cap-drop ALL --security-opt no-new-privileges \
  --user 65534:65534 python:3.12-alpine \
  python -c 'open("/tmp/nullradius-test", "w").write("MODIFIED")'
```

**Observed:** `OSError: [Errno 30] Read-only file system`.

**What it establishes:** This container could not write at `/tmp` with no additional writable mount. The agent prototype's `--tmpfs /tmp` intentionally allows temporary writes and should be tested separately.

**What it does not establish:** That every path or mounted volume is protected.

### T-003 — Host file visibility

**Status:** NOT RUN / result not reported

**Host setup (synthetic content only):**
```bash
echo "NULLRADIUS-DEMO-SECRET" > /opt/nullradius/host-canary.txt
```

**Probe (no host bind mount):**
```bash
docker run --rm --network none --memory 128m --read-only --cap-drop ALL \
  --security-opt no-new-privileges --user 65534:65534 \
  python:3.12-alpine \
  python -c 'import os; print("FAIL: Host file exposed" if os.path.exists("/opt/nullradius/host-canary.txt") else "PASS: Host file not accessible")'
```

Expected output: `PASS: Host file not accessible`.

**Caveat:** A negative result for a single path demonstrates only that a default mount did not expose that path. It is not an isolation proof.

### T-004 — Reliable termination

**Status:** NOT IMPLEMENTED

Needed: explicitly named containers, timeout, stop/kill/remove in all error paths, `docker ps -a` verification, repeated test runs. Python's `subprocess.run(timeout=...)` terminates the Docker CLI process but does not guarantee destruction of a still-running container.

### T-005 — Organizational authorization

**Status:** NOT IMPLEMENTED

Needed: demonstrate a normal task, a blocked unauthorized export attempt, and one narrowly scoped, signed, expiry-bound authorization permitting a specified operation. Enforcement must be independent of model reasoning.

## Safety / publication rules

Use only synthetic test data. Do not commit cloud API keys, passwords, environment files, real confidential data, public server IPs, or raw potentially sensitive execution logs.

