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
