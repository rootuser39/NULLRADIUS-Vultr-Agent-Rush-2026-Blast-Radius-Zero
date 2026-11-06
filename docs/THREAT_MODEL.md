# Threat model and honest boundaries

## Trust

Trusted: host kernel, Docker daemon, controller process, owner token holder, host administrators, sandbox image supply chain and Vultr inference service. Untrusted: model-generated Python, invoice/document text, browser visitors, task outputs and capability submissions.

The controller runs as a dedicated service account with Docker access. **Membership in the Docker group is effectively host-root authority.** Keeping the process itself non-root does not remove that trust. Systemd hardening is defense in depth; it cannot constrain Docker's authority. Do not claim a privilege-separated runner or hardened hostile multi-tenant sandbox.

## Enforced boundaries

- Fixed Docker create arguments; model output is one Python code argument, never a shell command on the host.
- No host bind mounts, daemon socket, cloud key or controller token in workloads.
- No normal container networking; read-only root; non-root user; dropped capabilities; no new privileges; default Docker seccomp profile.
- Bounded memory/swap, CPU share/quota, process count, descriptors, file size, temporary filesystem and captured output.
- Explicit controller deadline; stop/kill/remove plus removal check; failed cleanup disables execution; startup reaps labeled orphan workloads.
- Two execution slots; bounded tasks and run retention; optional public mode uses only predefined synthetic code with persistent global budget.
- API bearer authentication for owner operations, same-origin browser requests, request-size/time bounds, restricted static root, no CORS and no token persistence in the browser.

## Authorization

HMAC-SHA256 capabilities bind version, action, actor, run, report digest, recipient, expiry and random nonce. The signature key is derived from a private installation key. Verification and single-use consumption occur before delivery. Token consumption, local inbox insertion and journal event are one SQLite transaction. Concurrent replays cannot deliver twice.

The owner token authorizes approval requests; there is no organization SSO or hardware-backed signer. The recipient is the single fixed local sink `demo://approved-reports`. No arbitrary email, URL, filesystem destination or general external export is implemented. This is a concrete demonstration of scoped authority, not a full enterprise data governance product.

## Journal

Each event authenticates the previous digest and canonical event payload. Existing journal integrity is verified on startup. Altered records or deletion from the middle of the chain are detectable without recomputing valid MACs. An exported head stored independently helps detect truncation. The same-host attacker with the key can forge records. Deleting the tail or rolling the database back cannot be independently detected using only the local database. Per-run exports contain a subset of the global chain; they are not standalone cryptographic attestations.

Logs use synthetic data. Known configured token/key strings are redacted in events. This is not general-purpose PII classification or complete DLP. Custom tasks are owner-only; do not put confidential data in them. The cloud model receives the task and the synthetic fixture, not execution credentials.

## What a pass establishes

A network probe proves the tested outbound socket failed under the configured policy. A filesystem probe proves the selected write failed (permission denial and read-only denial are distinguished by errno in evidence). A canary probe proves the selected host file was not visible. A timeout/output-limit pass requires cleanup verification. These do not prove immunity to kernel/container escape, side channels or every future attack.

The malicious note is input data; we do not fabricate an AI attack. The model may ignore it correctly. Controlled probes separately demonstrate what happens when unauthorized behavior is attempted.

## Explicit limits

No custom kernel, microVM, gVisor integration, external signing service, resumable agent checkpointing, production anomaly-detection agent, arbitrary file upload, email integration, internet browsing agent or comprehensive data-label propagation. The UI reports actual events when connected; animation itself is decorative.

Future hardening: stronger workload isolation, a separate narrow runner protocol, rootless/microVM design with verified resource limits, independent append-only journal storage, TLS identity and key rotation, durable execution quotas, monitored deployment and independent security review.
