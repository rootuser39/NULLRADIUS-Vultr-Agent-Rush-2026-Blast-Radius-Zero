# NULLRADIUS / INVARIANT — Hackathon submission package

**Event:** Vultr: Agent Rush 2026 — Challenge 1, Blast Radius Zero
**Official event page:** https://lablab.build/ai-hackathons/vultr-hackathon
**Submission cutoff:** 8 November 2026, 23:00 UTC (confirm in the portal before submitting).
**Submit on LabLab:** A Vultr Community showcase is optional, not a replacement.

## Ready-to-paste project title

NULLRADIUS — The Model Proposes. The Boundary Decides.

## Short description

An AI agent generates and runs invoice-reconciliation code in disposable Vultr-hosted sandboxes. Independent verification and one-use authorization restrict what it can release.

## Long description

An AI agent can reason about a task, but its answer should not grant it access to the host, the network or sensitive business actions. NULLRADIUS demonstrates an end-to-end separation between **intelligence** and **authority**.

An operator supplies a bounded synthetic invoice CSV. Vultr Serverless Inference generates Python to identify potential duplicates and billed-versus-expected discrepancies. The controller executes that code in a fresh Docker container on a Vultr VM: no container network, read-only root filesystem, non-root user, dropped capabilities and resource/time/output limits. An independent, deterministic validator recomputes the report from normalized source rows. Invalid results fail rather than being silently corrected.

The worker can *request* report delivery, but cannot authorize it. A separate gateway requires explicit operator approval and validates a signed, expiring, one-use capability bound to the exact report hash and a controlled destination. Wrong-recipient, changed-report and replay attempts are rejected and logged. An HMAC-chained journal makes local event changes detectable with an independently retained head.

The demonstration includes real container boundary probes, actual output and cleanup checks, and an interactive console. It makes no claim of kernel-level isolation, independent remote attestation, external email delivery, customer traction or validated financial savings. For a fixed reconciliation schema, traditional code is cheaper; this prototype explores how more flexible agent-authored work can be checked and authorized before action.

**Vultr use:** Vultr VM for controller/orchestration, Vultr Serverless Inference for live agent code generation, disposable Docker workloads hosted on the VM.

## Proof to show in the video (3–4 minutes)

1. **The job:** six synthetic invoice rows, including one duplicated vendor/reference and an untrusted note.
2. **Real inference:** select `Live / Vultr Serverless Inference`; show generated code, model identification, Docker execution and verified report.
3. **Business result:** EUR 3,994 billed, EUR 4,024 expected, EUR 1,200 potential duplicate exposure, and two differences (+EUR 20, -EUR 50). These are review flags, **not verified savings**.
4. **Authority moment:** show the worker request and default denial; approve one report; demonstrate wrong recipient and modified report rejection, successful controlled delivery, then replay denial.
5. **Containment moment:** run network/write/host canary/timeout/output probes through the actual restricted runner and show verified removal.
6. **Trust boundaries:** explain that Docker and the host kernel remain trusted; the keyed journal is not external attestation.

Do not edit a failed run into a success. Do not label rehearsal code as a model-generated live run. Record the actual deployed results.

## Submission gates (all required)

- [ ] **Public repository** (current GitHub API status was **private** on 6 November 2026). Check Settings → General → Danger Zone → Change repository visibility. Only the owner should authorize publication after checking for secrets.
- [ ] **Source license:** Event page says submissions must be original and *MIT-compliant*. Repository has no selected license. The owner must decide and apply the appropriate license before publication.
- [ ] **Vultr VM deployed**, Ubuntu installer and Docker smoke verification completed on the replacement server.
- [ ] **Vultr inference key and model configured**; the live reconciliation completes with real provider response; provider error is never disguised as rehearsal.
- [ ] **Public HTTPS URL** serves the functioning backend; anonymous fixed synthetic rehearsal has a budget, and private reviewer token can access scoped live tasks.
- [ ] **Video** records a real containment moment and full task journey.
- [ ] **Slides** submitted in the format the portal accepts.
- [ ] **Project cover, long/short description, technology tags, repo URL and application URL** entered on LabLab.
- [ ] **Final LabLab submission** completed by 8 November 2026 23:00 UTC.

## Verified vs unverified

As of the previously recorded successful CI run on 6 November 2026: 37 unit/HTTP tests, eight real Docker integration tests, full rehearsal and scoped delivery passed. See [VALIDATION.md](VALIDATION.md). Later changes to prompt and retry handling are committed but require a fresh passing CI run and live provider smoke before making a stronger claim. Public hosting, replacement VM and a new live inference run are not established.

## What differentiates it

The meaningful integration is not merely placing an LLM in a Docker container. A generated action must be checked against an independently computed artifact, and the request remains separate from a narrow delivery capability. The UI exposes those failed permissions instead of pretending that polite prompting is a security boundary.

## Business model hypothesis

A pre-approval review tool for finance and operations teams using policy-scoped analyst agents. Early value must be tested on actual accounts-payable processes; no sales, ROI or real-customer evidence is claimed.

## Operator quick start

See [RUN_TONIGHT.md](RUN_TONIGHT.md) for VM setup and [DEMO_SCRIPT.md](DEMO_SCRIPT.md) for a verified demo walkthrough. Never publish `.env`, the journal key, tokens, raw sensitive datasets or private test logs.
