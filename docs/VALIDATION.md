# Validation record — 6 November 2026

## Verified results

- 37 unit and HTTP tests passed.
- 8 real Docker integration tests passed on the GitHub Actions Linux runner. They remain skipped locally where Docker is unavailable.
- Complete CLI smoke path passed: useful invoice work, containment suite, scoped approval, controlled delivery and journal verification.
- Final cleanup assertion passed: no labeled workload containers survived.
- Browser workflow verified using a synthetic execution test double: connect, invoice report, denial, approval, delivery, architecture navigation and disconnect. This browser check is not Docker evidence; CI supplies that separately.
- Python compilation, JavaScript syntax and shell syntax checks passed.
- No Vultr inference request was made: this environment has no project inference credentials.

## Container verification

Successful runtime verification: [GitHub Actions run 42220538472](https://github.com/rootuser39/NULLRADIUS-Vultr-Agent-Rush-2026-Blast-Radius-Zero/actions/runs/42220538472), commit `d63546e5d45a33b1d6e56a9713202bcd75559b08`. The workflow builds the image, runs eight Docker tests, executes the complete smoke path and checks container cleanup.

CI exposed and verified fixes for incompatible single-file log compression and output-flood attach backpressure during termination.

Run the same checks on your replacement Vultr VM before recording the demo. Resource-limit and kernel behavior depend on the actual host.

## Test coverage

Unit/HTTP: keyed journal integrity and restart recovery; missing-key refusal; concurrent public budgets; retention; capability tampering, scope, expiry, modified reports and concurrent replay; result validation; bounded model retry; credential redaction; fail-closed execution; authentication; cross-origin denial; static traversal denial; public/private isolation; no paid inference or arbitrary prompts in public mode.

Docker: useful invoice execution, writable temporary storage, blocked network, protected writes, host-file invisibility, timeout cleanup, output bounds, memory OOM and cleanup after code failure.

## Not established by these checks

No general container-escape resistance, external independent journal attestation, confidential-data classification, real external delivery or Vultr production deployment. The original VM's manual results remain historical in TEST_LOG.md.
