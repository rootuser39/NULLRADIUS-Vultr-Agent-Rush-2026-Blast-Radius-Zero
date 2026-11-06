# NULLRADIUS — implementation progress

Updated 6 November 2026. This supersedes the old VM deployment status below.

## v0.2 delivered in source

- Python controller with authenticated API and optional limited public demo.
- Vultr inference adapter with configured model selection and a bounded repair attempt.
- Real Docker execution policy, deadline/output limits, forced cleanup and orphan recovery.
- Synthetic invoice fixture and result validation; five controlled boundary probes.
- HMAC-scoped, expiring, one-use report delivery to a transactional local inbox.
- Persistent keyed event journal and run history.
- Live UI with INVARIANT identity, run inspection, approval and export.
- Fresh Ubuntu setup, service, proxy template, tests and CI workflow.

## Validation

37 unit/HTTP tests and eight real Docker integration tests passed. The complete rehearsal, approved delivery and journal verification passed in GitHub Actions. Browser controls were separately exercised with a synthetic runner. See VALIDATION.md for evidence and limits.

## Still requires owner environment

- Provision the replacement Vultr VM; the previous VM was destroyed.
- Run setup and container validation on that VM.
- Configure Vultr inference credentials and an available chat model; record live evidence.
- Set up public HTTPS hosting, verify submission rules and submit the video/slides/repo.
- Make the repository public after a secret review; GitHub API reports private visibility on 6 November 2026. The historical public checkbox below is obsolete.
- Decide and apply an MIT-compatible source license to meet the event's stated submission terms; no license has been selected.

See [RUN_TONIGHT.md](RUN_TONIGHT.md) and [VALIDATION.md](VALIDATION.md).

## Historical record from the destroyed VM

The notes below describe the original deployment and manual observations. Pending items may now have source implementations above; old runtime evidence does not certify the new implementation.

# NULLRADIUS — Build Progress

_Last updated: 2026-11-05 (Europe/Dublin)_

## Status key
- **Verified by user-provided terminal screenshot/output:** observed during the build conversation; not an automated CI result.
- **Reported:** described as completed, without independently inspectable runtime evidence in GitHub.
- **Pending:** not yet completed or not yet verified.

## Mission
Create an autonomous AI agent that can do useful work while the execution environment independently enforces isolation and delegated organizational authority. Prioritize a functioning Vultr Agent Rush **Blast Radius Zero** demonstration over speculative infrastructure.

## Completed or observed

| Component | Status | Evidence / qualification |
|---|---|---|
| GitHub repository | Verified via GitHub | This repository exists; source and VM scripts still need to be pushed. |
| Vultr promotional credit | Reported | $200 credits claimed by project owner. Do not treat as a project expense ledger. |
| Vultr VM | Reported | Deployed in London; Shared CPU 2 vCPU / 4 GB was selected. Final OS version still needs an explicit check. |
| Ubuntu package updates | Verified by screenshot | Package upgrade completed; kernel reported up to date. |
| UFW | Verified by screenshot | Active; incoming denied by default. SSH had been allowed from anywhere at the time of the screenshot; later rule changes must be verified separately. |
| Docker and Python | Observed | Docker container test commands executed on the server. |
| Vultr Serverless Inference | Verified by screenshot | API returned model `deepseek-v4.1-flash-1017`, content `NULLRADIUS INFERENCE ONLINE`, no API error. |
| Python agent prototype | Reported and benchmarked | User ran `agent.py` from `/opt/nullradius`; **the script has not yet been committed to GitHub**. |
| End-to-end timing | Reported terminal timing | `time python3 agent.py <<< "Calculate the first 20 prime numbers."` produced real **2.127 s**, user **0.074 s**, sys **0.044 s**. This measures overall wall time, not model-only latency. |
| Network isolation test | Verified by screenshot | Container with `--network none` failed outgoing connection with `OSError: [Errno 101] Network unreachable`. |
| Read-only filesystem test | Reported by user | Container with `--read-only` failed write with `OSError: [Errno 30] Read-only file system`. |

The earlier `69.316 s` wall-time measurement was interactive and included time spent at the input prompt; **do not** compare it as a like-for-like performance benchmark. The initial claim of 0.001 ms was not established.

## Not yet completed / not yet proved

- [ ] Verify VM OS with `cat /etc/os-release`, and current firewall rules with `ufw status verbose`.
- [ ] Add SSH-key access and restrict administration exposure before public launch.
- [ ] Run the **host canary access** test and capture output. Never use real credentials as canaries.
- [ ] Build deterministic container timeout **and forced cleanup** (e.g. unique container IDs; stop/kill/remove reliably).
- [ ] Remove dependence on a privileged root-host orchestrator; protect Docker socket and host mounts.
- [ ] Add per-run CPU, RAM, PID, disk, output-size and concurrency limits; test exhaustion and error cases.
- [ ] Build append-only / tamper-evident event journal with task/action timestamps and redacted logs.
- [ ] Build signed, scoped, expiring authorization for the specific recipient, data scope, and action.
- [ ] Distinguish human-approved sensitive operations from ordinary autonomous work.
- [ ] Implement optional overseer analysis that cannot bypass the independent enforcement layer.
- [ ] Commit working `agent.py` and deployment instructions from VM to this repository.
- [ ] Build and deploy public web frontend + Vultr-hosted controller.
- [ ] Record demo including a successful legitimate operation and denied attempted data movement.
- [ ] Prepare slides, license, README, and final submission; verify event-specific rule details and cutoff.
- [x] **Make repository public:** verified through GitHub on 2026-11-05 (`visibility: public`).

## Engineering caveat

A Docker container with `--network none`, `--read-only`, `--cap-drop ALL`, `--security-opt no-new-privileges`, and resource limits is a **prototype containment layer**, not proof of hardened isolation against hostile code. Docker containers share the host kernel; the root-controlled Docker daemon is powerful; a Python subprocess timeout alone does not guarantee the container dies. The project must not claim complete protection or deploy arbitrary internet-submitted code until the threat model and boundary are strengthened.

## Next action

**Test 003 — host-file isolation:** create a *synthetic* host canary under `/opt/nullradius` and check that a container without a host mount cannot see it. Record the exact result in [TEST_LOG.md](TEST_LOG.md). After that, fix timeout/cleanup **before** broadening agent execution.

## Execution priority

1. **2026-11-05:** Source sync, host-file test, lifecycle cleanup.
2. **2026-11-06:** Event journal and Vultr-backed agent controller.
3. **2026-11-07:** Delegated authority demonstration and public UI; validation.
4. **2026-11-08:** Rehearse containment demo, finalize submission. Verify exact portal deadline.

This is a working log, **not** a claim that every planned item has been implemented.

