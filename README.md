<div align="center">

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="assets/invariant-cover-static.svg">
  <img src="assets/invariant-cover.svg" width="100%" alt="INVARIANT — obsidian-and-silver identity with crimson signal detail; project 001: NULLRADIUS.">
</picture>

<br>

# NULLRADIUS

**The model proposes. The boundary decides.**

*A practical experiment in autonomous work without autonomous authority.*

<br>

[![Vultr Agent Rush 2026](assets/badge-vultr.svg)](https://lablab.ai/ai-hackathons/vultr-hackathon)
[![Experimental stage](assets/badge-stage.svg)](docs/PROGRESS.md)
[![Interactive local console](assets/badge-console.svg)](ui/)

**[Explore the proof](docs/EVIDENCE_INDEX.md)** &nbsp;·&nbsp; **[Run the prototype](#run-it)** &nbsp;·&nbsp; **[See the boundaries](#trust-is-explicit)** &nbsp;·&nbsp; **[Read the experiment](docs/PRODUCT.md)**

</div>

---

## A powerful agent still needs someone to tell it *no*.

AI agents can generate code and request actions. That doesn't mean they should have unrestricted host access, network egress, or permission to release data.

NULLRADIUS investigates one narrow, testable proposition:

> **Useful execution and permission to act must be separate systems.**

The model may propose code. A constrained runtime executes it. An independent validator checks the output. A separate capability gateway decides whether an exact, human-reviewed report can be released **once**.

This is an **experimental engineering prototype**, not a certified security boundary or production financial product.

### The architecture, at a glance

<div align="center">
  <img src="assets/authority-map.svg" width="100%" alt="Five stages: model proposes, runtime contains, independent verifier checks, human approves exact artifact, local inbox receives it once. Unauthorized actions are denied.">
</div>

<details>
<summary><b>Text-only version of the flow</b></summary>

```text
Operator request -> Model-generated Python -> Restricted Docker execution
                                            -> Independent result verification
                                            -> Worker requests delivery
                          No permission -----X
                          Approved report + recipient + expiry
                                            -> One-use capability
                                            -> Controlled local inbox
```

The controller, Docker daemon, host kernel and signing keys remain **trusted**. Workloads are untrusted. See [the threat model](docs/THREAT_MODEL.md).

</details>

---

## Proof beats persuasion

The most important feature is an observable refusal.

| Testable property | Evidence in this repository |
| :--- | :--- |
| **Useful, bounded execution** | Synthetic invoice analysis + independent recalculation |
| **Isolation configuration** | Non-root Docker, no normal networking, read-only root, dropped capabilities, resource and output limits |
| **Authority separation** | Explicit approval of the exact report, recipient and short-lived one-use capability |
| **Fail-closed decisions** | Missing approval, modified report, wrong recipient, expiry and replay are rejected |
| **Lifecycle control** | Timeout/limit handling, forced removal, startup orphan recovery, final cleanup assertions |
| **Accountability** | Local SQLite history and keyed event chain with documented attestation limits |

<table>
<tr>
<td width="33%" align="center"><strong>37</strong><br><sub>unit + HTTP tests passed</sub></td>
<td width="33%" align="center"><strong>8</strong><br><sub>real Docker integration tests passed</sub></td>
<td width="33%" align="center"><strong>PASS</strong><br><sub>full rehearsal + cleanup in CI</sub></td>
</tr>
</table>

**Evidence boundary:** These results come from [GitHub Actions run 42220538472](https://github.com/rootuser39/NULLRADIUS-Vultr-Agent-Rush-2026-Blast-Radius-Zero/actions/runs/42220538472) on **6 November 2026**, at commit `d63546e5d45a33b1d6e56a9713202bcd75559b08`. The branch has since changed; this is **not** a claim that the latest commit was freshly tested. A replacement Vultr deployment and current live-model run remain unverified.

**[Open the full evidence index →](docs/EVIDENCE_INDEX.md)** &nbsp;|&nbsp; [Validation record](docs/VALIDATION.md) &nbsp;|&nbsp; [Current progress](docs/PROGRESS.md)

---

## One operator task. One boundary that matters.

The prototype uses a deliberately small finance-operations scenario: **review synthetic invoice exceptions without giving an AI the right to export business records**.

| What the operator sees | What the system enforces |
| :--- | :--- |
| A small CSV with invoice references, billed and expected amounts | Bounded input: up to 50 rows / 24 KB, single currency |
| Potential duplicate references and amount discrepancies | Independent integer-money validation against normalized source rows |
| A proposed report and a delivery request | The request alone does **not** grant delivery |
| Exact report approval in the UI | HMAC capability bound to run, report digest, recipient, expiry and nonce |
| Delivery result and audit trace | A controlled local inbox; wrong-recipient, tamper and replay checks |

**Sample fixture, not production results:** EUR 3,994 billed; EUR 4,024 expected; EUR 1,200 **potential** duplicate exposure; two amount discrepancies. These are **review flags**, not confirmed fraud or verified savings.

For this narrow problem, a deterministic script would be cheaper than a language model. The point is not to prove AI is necessary for arithmetic. The point is to demonstrate how **agent-authored work can be independently checked before an authorized action**. [Read the product hypothesis](docs/PRODUCT.md).

### A demo that can fail honestly

1. Run a synthetic invoice batch in **Rehearsal** mode, which executes known code in actual Docker and does **not** invoke paid inference.
2. Inspect the computed exceptions, source-row evidence and independent verification.
3. Watch the worker request delivery and get **denied by default**.
4. Approve one exact report; test a wrong recipient and changed report, then deliver the approved artifact.
5. Retry the same permission and observe **replay denial**.
6. Run the network/write/canary/timeout/output probes; confirm container cleanup.

**Live** mode uses Vultr Serverless Inference for code generation. Do **not** confuse the successful rehearsal or a browser test double with verified live-model execution. [Demo script](docs/DEMO_SCRIPT.md).

---

## Run it

Designed for **Linux, Python 3.11+ and Docker** on a dedicated development VM. This is not an internet-facing arbitrary-code execution service.

```bash
# From a checked-out copy of the private repository
bash scripts/setup.sh

# Verify the bounded workflow with fixed code / no model fees
python3 -m nullradius smoke
python3 -m nullradius verify

# Start the local authenticated console
python3 -m nullradius serve
```

Open `http://127.0.0.1:8080`. In another terminal, run `python3 -m nullradius token` and paste the operator token into the console. **Never share that token.**

For a fresh Ubuntu machine, firewall and service setup, or Windows-to-Linux SSH access, use the **[complete deployment runbook](docs/RUN_TONIGHT.md)**. On Windows, use WSL with a Linux Docker daemon or a dedicated remote Linux host; plain PowerShell is not the supported runtime.

To enable **actual Vultr-generated code**, configure credentials locally in `.env` (never commit it), discover an available model via `python3 -m nullradius models`, configure `VULTR_MODEL` and run **Live**. The replacement VM and live inference are still awaiting owner verification.

### Reproduce the tests

```bash
python3 -m unittest discover -s tests -v
NULLRADIUS_INTEGRATION=1 python3 -m unittest discover -s tests -p test_integration.py -v
python3 -m nullradius smoke
python3 -m nullradius verify
```

The Docker suite requires a built sandbox image and a working Linux Docker daemon. The smoke command expects exclusive ownership of its data directory; stop the server using that directory before running it. No Vultr credentials are needed for the deterministic test path.

---

## Trust is explicit

**Trusted:** host kernel, Docker daemon, controller, operator tokens, signing key, sandbox image supply chain, and Vultr service when live inference is enabled.

**Untrusted:** model-generated Python, invoice/document text, workload output, browser visitors and submitted capabilities.

| Enforced in the prototype | Not established |
| :--- | :--- |
| Restricted Docker configuration and selected boundary probes | Escape resistance against hostile kernel exploits or production multi-tenancy |
| Signed, scoped, expiring, single-use local delivery | Enterprise SSO, arbitrary external email/exports, general DLP |
| Local keyed event chain | Independent remote attestation or tamper resistance to an attacker who controls the host and signing key |
| Synthetic document/invoice evaluation | Safe execution of arbitrary internet-submitted code or general prompt-injection immunity |
| Successful CI snapshot | New VM deployment, current live-inference benchmark or real-customer ROI |

**[Read the full threat model →](docs/THREAT_MODEL.md)**

---

## Navigate the codebase

| Path | Purpose |
| :--- | :--- |
| [`nullradius/`](nullradius/) | Controller, inference adapter, restricted execution, verification, approvals and journal |
| [`ui/`](ui/) | Local authenticated operator console and event timeline |
| [`tests/`](tests/) | Unit, HTTP, security-boundary and Docker integration tests |
| [`deploy/`](deploy/) | Sandbox image, service and HTTPS proxy templates |
| [`scripts/`](scripts/) | Setup and Ubuntu operations |
| [`docs/EVIDENCE_INDEX.md`](docs/EVIDENCE_INDEX.md) | Reviewer-first record of what passed and what did not |
| [`docs/PRODUCT.md`](docs/PRODUCT.md) | Narrow real-world task and business hypothesis |
| [`docs/API.md`](docs/API.md) | Local HTTP API |
| [`docs/PROGRESS.md`](docs/PROGRESS.md) | Honest implementation state and pending deployment |

### What's next

**Near term:** reproduce the current branch on a replacement Vultr VM, capture a genuine live-inference demo, re-run CI after later changes, validate behavior against intentionally bad outputs.

**Longer term:** reduce controller privilege, explore stronger microVM isolation, externalize evidence integrity, and test whether bounded-authority agents actually help an operator.

No license has been selected by the owner; no implied rights to reuse this source. **The repository remains private.** Do not publish before a secret review and explicit owner approval.

---

<div align="center">

**INTELLIGENCE CAN PROPOSE. ONLY POLICY CAN PERMIT.**

<sub>INVARIANT // NULLRADIUS / PROJECT 001 · Experimental systems engineering</sub>

</div>
