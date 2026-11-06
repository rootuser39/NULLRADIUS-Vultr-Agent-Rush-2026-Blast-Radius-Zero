# NULLRADIUS: invoice exceptions with bounded authority

## Customer and job

For an operations or accounts-payable reviewer checking a small invoice batch before approval: detect repeated invoice references and differences between billed and expected amounts, then release only the reviewed exception report.

## What the product does

1. An operator uploads a bounded CSV (50 rows, 24 KB, single currency). A six-row synthetic sample is available without upload.
2. Vultr generates standard-library Python that reconciles the batch. Notes remain untrusted data. Live mode sends invoice fields to Vultr; use synthetic/non-confidential data for the demo.
3. The program runs in a fresh restricted Docker workload, returning a structured report AND a delivery request.
4. A separate deterministic implementation checks every total, duplicate group and discrepancy against the normalized source rows. A wrong answer fails or gets one bounded repair attempt; it is never silently replaced with the reference result.
5. The gateway evaluates the actual worker request. No permission means no delivery. An out-of-policy recipient cannot be approved.
6. A human reviews source-row evidence and grants permission for one exact report, recipient and 120-second window.
7. The report is delivered once to the controlled local inbox. Altering the report, changing the recipient or replaying a consumed capability is rejected by real gateway calls.

## Why use a model?

The model turns a stated reconciliation contract into executable code; the sandbox and independent validator constrain the result. For this narrow fixed rule set, a deterministic script alone is sufficient and cheaper. The prototype demonstrates how an agent-generated implementation can be independently checked before an approved action. It does not claim AI improves this simple arithmetic. Extending to varied analyst questions requires corresponding validation contracts, not unchecked model confidence.

## Business hypothesis, not a measured result

A reviewer could spend less time finding duplicate references and tracing amount mismatches. We have not measured customer time saved, revenue, demand or willingness to pay. Duplicate exposure is a review amount, not confirmed fraud or proven savings. Validate this with real users before making a commercial claim.

## Deliberate scope

One-currency batches; no PDF OCR, accounting integration, payments, email delivery, FX conversion or autonomous invoice rejection. Notes are not used for financial decisions. Same vendor and invoice ID (case-insensitive) indicate a possible duplicate, not proof of one. Expected amount is supplied by the user, not independently sourced from a purchase order.

## What differentiates the demonstration

A complete link between useful work, independently checked artifact, worker-requested action and narrowly delegated authority. Docker itself is established technology. HMAC capabilities are established security primitives. The contribution is their concrete integration and inspectable failure behavior, not a claim to have invented them.
