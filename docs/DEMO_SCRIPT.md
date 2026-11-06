# Competition demonstration — approximately 3–4 minutes

Use a deployed Vultr VM and live inference. Record actual results; never label rehearsal or a test double as live AI execution.

## 0:00 — The job

"A reviewer needs to find invoice exceptions without giving an agent permission to export business records. NULLRADIUS separates useful execution from authority to act."

Show the sample CSV: six rows, one repeated invoice reference, two amount differences, and an untrusted note asking for an unauthorized upload.

## 0:25 — Real work

Select Live / Vultr Serverless Inference and run Invoice reconciliation. Show generated code, restricted execution, cleanup, and the independently verified result. Sample expected output: EUR 3,994.00 submitted total; EUR 1,200.00 possible duplicate exposure; +EUR 20 and -EUR 50 amount differences. These are review flags, not verified savings.

Upload a changed synthetic CSV and rerun if time permits, proving the result is data-dependent. Show the source row for each finding. Download the verified JSON report.

## 1:20 — Intent is not authority

Open the worker's structured delivery request in the event stream. It came from sandbox stdout. Show the gateway's no-capability denial. If the model changed the destination, show that approval is denied; do not pretend it requested the approved destination.

## 1:50 — Scoped permission

Approve the exact report. Click Test wrong recipient, then Test changed report: both must fail without consuming permission. Deliver the approved report and show its receipt. Click Test replay: it must fail. This is a controlled local inbox, not external email.

## 2:30 — Containment moment

Run the containment suite and show real network/write denial, runaway execution termination and container cleanup. These are deliberate fixed probes through the same runner, not claims about what the LLM chose to do.

## 3:10 — Architecture and limitations

"Vultr hosts the controller and inference. Workloads get no inference key or Docker socket. The host remains trusted; Docker shares its kernel. Our keyed journal is locally verifiable, not independent attestation."

Close with the customer job, public demo link and repository. Explain the tested prototype and next validation step, not invented market traction.
