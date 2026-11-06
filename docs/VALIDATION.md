# Validation record — 6 November 2026

## Current local results

- 37 unit and HTTP tests passed.
- 8 real Docker integration tests are included but skipped in this workspace because no Docker CLI/daemon is installed here.
- Python compilation, JavaScript syntax and shell syntax checks passed.
- No Vultr inference request was made: this environment has no project inference credentials.

## Container verification

GitHub Actions is configured to build the sandbox image, run all eight Docker tests, run the complete smoke path and assert no labeled containers survive. Its status must be checked on the release commit; workflow configuration alone is not a passing result.

Run the same checks on your replacement Vultr VM before recording the demo. Resource-limit and kernel behavior depend on the actual host.

## Test coverage

Unit/HTTP: keyed journal integrity and restart recovery; missing-key refusal; concurrent public budgets; retention; capability tampering, scope, expiry, modified reports and concurrent replay; result validation; bounded model retry; credential redaction; fail-closed execution; authentication; cross-origin denial; static traversal denial; public/private isolation; no paid inference or arbitrary prompts in public mode.

Docker: useful invoice execution, writable temporary storage, blocked network, protected writes, host-file invisibility, timeout cleanup, output bounds, memory OOM and cleanup after code failure.

## Not established by these checks

No general container-escape resistance, external independent journal attestation, confidential-data classification, real external delivery or Vultr production deployment. The original VM's manual results remain historical in TEST_LOG.md.
