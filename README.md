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

[**Explore the console ↗**](https://nullradius-command.thedarkking.chatgpt.site) &nbsp; · &nbsp; [Experiment log](docs/TEST_LOG.md) &nbsp; · &nbsp; [Build progress](docs/PROGRESS.md) &nbsp; · &nbsp; [Design brief](docs/DESIGN_BRIEF.md)

<sub>The hosted preview is owner-private. Anyone can run the committed UI locally using the instructions below.</sub>

</div>

---

## Unleash the agent. Contain the radius.

Agents become useful when they can act. NULLRADIUS explores how to give them that freedom while infrastructure independently restricts what they can access, change, and disclose.

Built for **Vultr Agent Rush 2026 — Blast Radius Zero**. The visual console makes the idea tangible: an agent operates inside an explicit boundary; attempted actions produce visible policy outcomes.

> **Current reality:** an early VM execution prototype and two limited manual container restriction tests. The console is a **local simulation**, with no model, VM, Docker daemon, or enforcement service connected. The deployed `agent.py` has not yet been committed. This is an experimental project, not a production sandbox.

## The containment console

**Console:** [Explore the interactive UI source](ui/) · [Setup and local run instructions](docs/UI.md)

*The prior screenshot is retained as a legacy asset; the current visual system is the INVARIANT obsidian theme.*

A purpose-built INVARIANT interface with an animated execution field, an obsidian-and-silver design language, restrained crimson accents, staged event traces, and policy verdicts.

| Experience | What it does |
|---|---|
| **Execution field** | Canvas-rendered rings, orbiting particles, execution activity and denial pulses |
| **Scenario control** | Replay legitimate computation, unauthorized egress, and a protected filesystem write |
| **Event stream** | Follow the intent, policy evaluation, simulated boundary response and result |
| **Trace export** | Download the current replay as JSON, explicitly labeled `SIMULATION` |
| **Architecture** | Inspect component responsibilities and implementation status |
| **Evidence** | Separate manual findings from planned work and illustrative behavior |
| **Motion controls** | Pause animation; respects the system's reduced-motion preference |

**Run it locally — no build, dependencies, API keys, or cloud account required:**

```bash
python3 -m http.server 8080 --directory ui
```

Open **http://localhost:8080**. See [UI setup and integration notes](docs/UI.md).

## The system we're building

```mermaid
flowchart TD
    Task["Task intent"] --> Worker["Worker agent"]
    Worker --> Boundary["Independent execution boundary"]
    Boundary --> Local["Restricted local work"]
    Boundary --> Gateway["Scoped capability gateway · planned"]
    Gateway --> External["Authorized external operation"]
    Boundary -.-> Journal["Evidence journal · planned"]
    Gateway -.-> Journal
```

| Layer | Responsibility | State |
|---|---|---|
| Worker | Generate and execute useful task code using Vultr inference | VM prototype reported; source sync pending |
| Boundary | Restrict network, filesystem, privileges and resources | Two specific manual restrictions observed/reported |
| Capability gateway | Verify actor, action, resource, recipient, signature and expiry | Planned |
| Evidence journal | Record redacted decisions and results with integrity protection | Planned; UI provides simulated export only |
| Overseer | Explain activity and flag anomalies without bypassing policy | Planned |

## Evidence, without inflated claims

| Experiment | Recorded result | Evidence quality |
|---|---|---|
| T–001 / Network egress | `Errno 101: Network unreachable` | User terminal screenshot |
| T–002 / Read-only root | `Errno 30: Read-only file system` | User-reported output |
| T–003 / Host canary | Pending | No result yet |
| T–004 / Forced teardown | Pending implementation | No result yet |
| T–005 / Scoped authorization | Pending implementation | No result yet |

The prime-number task was reported at **2.127 seconds end-to-end wall time**, including remote inference and Docker execution. This is one manual observation, not an inference latency benchmark.

Docker shares the host kernel. Specific denied operations do not demonstrate general escape resistance. See the [full experiment log and limitations](docs/TEST_LOG.md).

## Build sequence

- [x] Deploy Vultr VM and verify inference response
- [x] Observe network and filesystem restrictions
- [x] Commit project records
- [x] Build animated console and local scenario replays
- [ ] Sync and review the deployed agent source
- [ ] Verify synthetic host-file isolation
- [ ] Implement deterministic timeout and forced container cleanup
- [ ] Connect the UI through an authenticated controller
- [ ] Add event integrity and scoped authorization
- [ ] Deploy the working demonstration on Vultr

## Repository map

```text
assets/                  Animated SVG hero, static fallback, emblem and local badges
ui/                      Static containment console
  index.html             Three-view interface
  style.css              Base responsive console layout
  identity.css           INVARIANT obsidian design and restrained motion
  app.js                 Canvas animation and local replay logic
docs/
  UI.md                  Run, verify and integrate the console
  PROGRESS.md            VM build state and next actions
  TEST_LOG.md            Manual security observations
  DESIGN_BRIEF.md        Threat boundaries and proposed architecture
```

<details>
<summary><strong>Development and security notes</strong></summary>

The UI is deliberately static and accepts no arbitrary code. Backend integration needs authentication, a restricted controller API, resource and concurrency bounds, deterministic container cleanup, and redacted events. Never place API keys, SSH keys, Docker socket access or inference credentials in the browser.

Do not commit `.env` files, real confidential data or raw operational logs. The project license remains to be selected by the owner before submission.

The INVARIANT hero uses native SVG animation with a [static fallback](assets/invariant-cover-static.svg) for reduced-motion preferences. [Animated cover](assets/invariant-cover.svg) and [emblem](assets/mark.svg) remain editable vector assets. The earlier NULLRADIUS orbit GIF is retained as a legacy artifact. The web UI respects reduced motion and provides an explicit pause control. Google Fonts is optional; local fallback fonts are configured.

</details>

---

<div align="center">

**INVARIANT / CONTROL IS A PROPERTY, NOT A PROMISE.**

<sub>NULLRADIUS / Project 001 / Experimental prototype, November 2026</sub>

</div>
