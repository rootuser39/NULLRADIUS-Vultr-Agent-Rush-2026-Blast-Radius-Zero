# Controller API

All paths are same-origin. Owner requests send `Authorization: Bearer <NULLRADIUS_TOKEN>`. POST bodies are JSON, at most 8 KB. Tokens never belong in URLs. No CORS access is enabled.

| Method and path | Function |
|---|---|
| GET `/api/health` | Public minimal service/version and public-demo setting |
| GET `/api/status` | Docker readiness, inference configuration, local journal integrity; owner or enabled public demo |
| GET `/api/runs` | Latest 20 runs; public visitors see only public runs |
| POST `/api/runs` | `{kind, mode, task}`; returns 202 `{id}` |
| GET `/api/runs/{id}` | Status, result and ordered events |
| GET `/api/runs/{id}/trace` | Downloadable evidence object with global journal head |
| POST `/api/runs/{id}/approve` | Owner-only, completed report only; returns signed one-use capability |
| POST `/api/runs/{id}/deliver` | Owner-only; `{capability, recipient}`; empty capability demonstrates denial |

Kinds: `invoice`, `custom`, `suite`, `egress`, `write`, `host`, `timeout`, `output`. Modes: `rehearsal`, `vultr`. Custom tasks require owner, live mode, a nonempty prompt of at most 1000 characters. Boundary tests use fixed code regardless of inference mode. The UI submits them as rehearsal.

Status transitions: `queued → running → completed | failed`; controller startup marks previously unfinished runs `interrupted`. The UI polls every 700 ms while a run is active. A finished run may acquire later approval/delivery events.

Public mode allows only invoice, suite, egress, write and timeout, forces rehearsal, rejects custom prompts, and applies a persistent global cooldown/daily budget. It never grants approval authority.

A default-denied report is still a successful analysis run. Its `denied` event concerns delivery authority, not the correctness of the computation. A failed boundary probe is a failed run, never a green containment claim.

## Reconciliation and reviewer access

`POST /api/runs` accepts `kind: "reconcile"`, `mode: "rehearsal" | "vultr"` and optional `csv` string. JSON body max 64 KB; CSV max 24 KB / 50 rows. Header exactly `invoice_id,vendor,amount,expected_amount,currency,note`. Uploaded inputs are operator-only. Monetary inputs are nonnegative decimal strings, at most two decimals; one uppercase three-letter currency per batch. Row references count data rows, excluding header.

Reconciliation results include `report`, normalized `source_rows` without notes, actual worker `request`, validation status, execution metadata and mode. The report must match an independently computed integer-money reference before completion. Unknown recipients in worker requests cannot be approved.

`POST /api/runs/{id}/deliver` optionally accepts a candidate `report`; it must exactly equal the stored approved report. Rejected scope/content attempts do not consume a valid capability.

Optional distinct `NULLRADIUS_REVIEWER_TOKEN` permits synthetic sample reconciliation (including live inference), suite, and approvals/delivery for reviewer runs only. It cannot upload or request arbitrary tasks. Public, reviewer and private histories are separated; reviewer runs share a synthetic-only history. Reviewer budget is separate: ten runs/day, one/minute. Public fixed-code sample budget: 120/day, one/minute. Status returns `reviewer` and `owner` flags.
