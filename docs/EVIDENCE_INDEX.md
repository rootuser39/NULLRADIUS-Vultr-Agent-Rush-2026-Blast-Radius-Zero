# NULLRADIUS / Evidence index

> **Scope:** proof of a bounded experimental workflow, not independent security certification or production deployment.

## Verification snapshot

| Field | Recorded evidence |
| --- | --- |
| Verification date | 6 November 2026 |
| GitHub Actions run | [42220538472](https://github.com/rootuser39/NULLRADIUS-Vultr-Agent-Rush-2026-Blast-Radius-Zero/actions/runs/42220538472) |
| Validated commit | `d63546e5d45a33b1d6e56a9713202bcd75559b08` |
| Result | **Success** (verified by inspecting the GitHub Actions job and logs) |
| Unit / HTTP | **37 passed**; test discovery also included 8 Docker tests skipped until separately invoked with Docker enabled |
| Docker integration | **8 passed**, using real Docker on the Actions Linux runner |
| Full smoke path | Passed: useful invoice reconciliation, boundary probes, scoped approval, controlled local delivery and journal verification |
| Cleanup check | Passed: no labelled workload containers remained |
| UI browser test | Used a synthetic execution test double; **not** evidence of Docker or live inference |

**Important:** The successful run validates the commit above. Code changed after that run. Do not present its test counts as a fresh validation of the current branch. See [validation record](VALIDATION.md).

## Inspect what was tested

- [GitHub Actions workflow](../.github/workflows/verify.yml): build, unit/HTTP tests, Docker tests, smoke, cleanup.
- [Restricted Docker runner](../nullradius/sandbox.py): workload creation, limits, timeout handling and removal.
- [Architecture and trust assumptions](THREAT_MODEL.md): explicitly identifies the host kernel, Docker daemon and controller as trusted.
- [Customer-shaped workflow](PRODUCT.md): narrow invoice reconciliation, independently checked result, exact-report authorization.
- [Step-by-step demo](DEMO_SCRIPT.md): what to record in a genuine live demonstration.
- [Current implementation state](PROGRESS.md): the replacement VM and live provider environment still need owner verification.
- [Historical manual tests](TEST_LOG.md): VM observations before the machine was destroyed; not a replacement for current CI.

## What a reviewer should be able to see

1. The system reconciles **synthetic** invoice rows and returns source-linked flags.
2. A worker requests delivery but has **no authority** to grant it.
3. Without approval, delivery fails. A human permits an **exact report + recipient** for a short window.
4. Tampering with the report, changing recipient or replaying authorization fails.
5. Restricted execution blocks selected network/write actions and verifies cleanup.
6. The event journal records each step, with documented limits on same-host tampering.

The reference six-row sample has EUR 3,994 billed, EUR 4,024 expected, and EUR 1,200 **potential** duplicate exposure. These are synthetic review flags, **not** customer savings.

## Claims we do **not** make

- Production-grade hostile multi-tenant isolation or general resistance to container escape.
- Reproduction of the latest system on a replacement Vultr VM.
- Recent live Vultr inference, published HTTPS demo, real external email/data delivery.
- Independent cryptographic attestation, comprehensive DLP, full prompt-injection prevention.
- Independent audit, real-customer usage, financial ROI or validated fraud detection.

The repository is **private** as of 15 November 2026. Links require owner-provided reviewer access; never make it public without reviewing secrets and obtaining owner approval.

**Engineering thesis:** The model proposes. The boundary decides.
