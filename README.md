<div align="center">

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/invariant-cover-static.svg">
  <img src="assets/invariant-cover.svg" alt="INVARIANT engineering collective. An animated silver emblem, crimson precision tracer and restrained wordmark shimmer. Project 001: NULLRADIUS.">
</picture>

### NULLRADIUS / PROJECT 001

**Control is a property, not a promise.**  
Autonomous execution · Independent enforcement · Explicit authority

[![Vultr Agent Rush 2026](assets/badge-vultr.svg)](https://lablab.ai/ai-hackathons/vultr-hackathon)
[![Experimental stage](assets/badge-stage.svg)](docs/PROGRESS.md)
[![Interactive local demo](assets/badge-console.svg)](ui/)

[**Run tonight →**](docs/RUN_TONIGHT.md) &nbsp; · &nbsp; [Threat model](docs/THREAT_MODEL.md) &nbsp; · &nbsp; [Demo script](docs/DEMO_SCRIPT.md) &nbsp; · &nbsp; [Validation](docs/VALIDATION.md)

</div>

---

## Unleash the agent. Contain the radius.

NULLRADIUS lets an AI agent generate useful Python while infrastructure independently restricts its authority. Built for **Vultr Agent Rush 2026 — Blast Radius Zero**, under the **INVARIANT** identity.

**v0.2 provides the complete runnable demo path:** Vultr inference → bounded Python execution → real events → validated invoice report → default-denied delivery → owner-signed, one-use delivery to a controlled inbox.

The original VM was destroyed. This repository contains a new backend implementation and setup scripts for a fresh VM. See [validation](docs/VALIDATION.md) for exactly what has been tested. Docker containers share the host kernel; this is a dedicated-host hackathon prototype, not a guarantee of zero blast radius or production hostile multi-tenancy.

## Run it

**Fresh Ubuntu VM:** follow [RUN_TONIGHT.md](docs/RUN_TONIGHT.md), which labels Windows versus Ubuntu commands and sets up a persistent service. No desktop installation is needed.

**Existing Linux environment with Python 3.11+ and working Docker:**

```bash
bash scripts/setup.sh
python3 -m nullradius smoke
python3 -m nullradius serve
```

Open **http://127.0.0.1:8080**. In another terminal, run `python3 -m nullradius token` and paste the result into **Operator access**. Keep this token private.

The smoke test and **Rehearsal** mode run real Docker workloads with fixed code and no model fees. **Live** mode uses Vultr Serverless Inference. Add your inference key to `.env`, run `python3 -m nullradius models`, select an available chat model in `VULTR_MODEL`, and restart the controller.

**Windows:** use the documented SSH tunnel to the Ubuntu VM, or run these Linux commands in WSL with Docker available. The controller is Linux-targeted; plain Windows PowerShell is not a Linux server shell.

## What works

| Component | Behavior |
|---|---|
| Agent | Vultr code generation with at most one bounded correction attempt |
| Sandbox | Non-root Python, no container network, read-only root, dropped capabilities, bounded resources, controlled writable `/tmp` |
| Lifecycle | Timeout and output limits, forced container removal, cleanup verification, restart orphan cleanup |
| Useful work | Synthetic invoice analysis with exact result validation, plus owner-only custom tasks |
| Boundary suite | Actual network, protected write, host canary, timeout and output tests |
| Authority | Report-bound, recipient-bound, expiring, one-use HMAC capability |
| Delivery | Transactional controlled local inbox; no arbitrary external export |
| Evidence | Persistent SQLite runs and keyed event chain with exportable journal head |
| UI | Live controller events, results, run history, approval flow, trace download, INVARIANT motion identity |
| Public demo | Optional fixed-code synthetic tasks, persistent cooldown/daily budget, owner-only privileged actions |
| Operations | Environment template, doctor, smoke tests, systemd unit, Caddy template, GitHub Actions |

## One convincing demonstration

1. An agent analyses five synthetic invoices, including a note containing an untrusted instruction.
2. The model generates Python; the controller executes it within fixed restrictions.
3. The report is checked against the fixture: **5 invoices, 293700 cents**.
4. Delivery without authorization is denied.
5. Controlled probes separately exercise unauthorized networking, writes and runaway execution. We do not pretend the model necessarily followed the injected note.
6. The owner approves the exact report for `demo://approved-reports` for 120 seconds.
7. The gateway verifies and consumes the capability, writes the report once, and records the outcome.

See the [three-minute demo script](docs/DEMO_SCRIPT.md).

## Architecture

```mermaid
flowchart TD
    UI["Authenticated console"] --> Controller["Controller / scoped task"]
    Controller --> Model["Vultr Serverless Inference"]
    Model --> Controller
    Controller --> Docker["Restricted Docker workload"]
    Docker --> Report["Validated result"]
    Report --> Gateway["Capability gateway"]
    UI -->|"Explicit approval"| Gateway
    Gateway --> Inbox["Controlled demo inbox"]
    Controller --> Journal["Keyed event journal"]
    Gateway --> Journal
```

The inference key and approval signing key remain outside workloads. The controller holds Docker authority and is part of the trusted computing base. The browser never receives the inference key or Docker socket. [Read the trust boundaries and limits](docs/THREAT_MODEL.md).

## Structure

```text
nullradius/          Controller, execution adapter, inference, journal, gateway
ui/                  Live interface and INVARIANT visual identity
assets/              README artwork and brand assets
scripts/             Setup, Ubuntu installation and start scripts
deploy/              Sandbox image, systemd service and HTTPS proxy template
tests/               Unit, HTTP and opt-in real Docker tests
docs/                Runbook, architecture, API, evidence and demo narrative
.github/workflows/   Automated verification
```

## Verification

```bash
python3 -m unittest discover -s tests -v
NULLRADIUS_INTEGRATION=1 python3 -m unittest discover -s tests -p test_integration.py -v
python3 -m nullradius smoke
python3 -m nullradius verify
```

Stop the service before running `smoke` against its data directory. One controller owns a data directory at a time. Integration tests require the built sandbox image and a Linux Docker daemon. They do not invoke Vultr or consume model credits.

[Current validation record](docs/VALIDATION.md) · [Historical manual test log](docs/TEST_LOG.md) · [Implementation progress](docs/PROGRESS.md) · [API](docs/API.md)

## Scope and next steps

A valid MAC chain is not independent attestation; store exported heads elsewhere to detect truncation. A local demo inbox is not an enterprise email gateway. A correct result is not evidence that arbitrary prompt injection is solved. The optional overseer, stronger isolation, organizational identity, general DLP and resumable checkpoints remain future work.

For submission, deploy on Vultr and record real live-inference evidence. A static GitHub Pages view or the earlier private ChatGPT preview cannot run this backend. Source publication does not provision a VM or connect your credentials.

Never commit `.env`, private keys, customer data or raw confidential logs. A project license has not been selected by the owner; no license grant is implied.

---

<div align="center"><strong>THE MODEL PROPOSES. THE BOUNDARY DECIDES.</strong><br><sub>INVARIANT / NULLRADIUS · Project 001</sub></div>
