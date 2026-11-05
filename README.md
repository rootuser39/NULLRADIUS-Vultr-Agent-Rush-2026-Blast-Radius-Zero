# NULLRADIUS

**Autonomous execution. Independently enforced authority.**

Prototype for **Vultr Agent Rush 2026 — Blast Radius Zero**.

> **Development status (5 November 2026):** An initial AI-generated Python execution prototype has been tested on a Vultr VM, and two specific container restrictions have been verified. The deployed agent source code has **not yet been pushed** to this repository. This is **not** a production-grade sandbox or a publicly deployed service.

## Why NULLRADIUS?

AI agents can gain tremendous usefulness when they are allowed to execute work rather than merely suggest it. But broad, implicit authority creates unacceptable failure modes: unintended disclosure, prompt-injection-driven tool use, persistent processes, and damaging external side effects.

NULLRADIUS is exploring a different tradeoff: **maximum useful autonomy within explicit, independent authority boundaries.**

- **Worker agent:** completes tasks and produces code using Vultr Serverless Inference.
- **Execution boundary:** restricts code execution and resources; a more robust lifecycle and isolation design is still required.
- **Delegated authority (planned):** signed, limited, time-bound permissions for consequential operations.
- **Overseer (planned):** analyzes activity and alerts operators, without replacing independent policy enforcement.
- **Evidence (planned):** redacted execution events, policy decisions, test outcomes, and recoverable checkpoints.

## Current findings

| Item | Result |
|---|---|
| Vultr inference API | Successfully returned `NULLRADIUS INFERENCE ONLINE` using `deepseek-v4.1-flash-1017` |
| Agent task (reported timing) | 2.127 seconds end-to-end wall clock for the prime-number task, including remote inference and Docker execution |
| T-001: network boundary | `--network none` blocked a connection attempt: `[Errno 101] Network unreachable` |
| T-002: read-only root filesystem | `--read-only` blocked a write attempt: `[Errno 30] Read-only file system` |
| T-003: host file visibility | Not tested yet |
| Sandboxed task cleanup after timeout | Not implemented yet |
| Signed delegated authorization | Not implemented yet |
| Public web application | Not deployed yet |

These are **limited manual observations**, not a claim of comprehensive protection. Docker containers share the host kernel, and a root-run Docker daemon has significant privileges.

## Project records

- [Development progress and prioritized backlog](docs/PROGRESS.md)
- [Security experiment log](docs/TEST_LOG.md)
- [Design brief: autonomy, stewardship, and delegated authorization](docs/DESIGN_BRIEF.md)

## Immediate execution plan

1. Verify host-file isolation with a synthetic canary.
2. Implement reliable container teardown under success, failure, and timeout.
3. Commit and review the server-side agent prototype without credentials.
4. Add an audit journal and independently verified scoped permissions.
5. Deploy a real public web application on Vultr, record containment evidence, and complete the competition submission.

## Security and contribution notes

**Never commit** API keys, private SSH keys, `.env` secrets, customer data, or unredacted operational logs. Avoid exposing Docker or agent execution interfaces directly to the internet.

Project license and contributor instructions will be added before submission. Do not treat this prototype as a hardened solution for executing arbitrary third-party code.

**Competition:** [Vultr Agent Rush on LabLab](https://lablab.ai/ai-hackathons/vultr-hackathon)
