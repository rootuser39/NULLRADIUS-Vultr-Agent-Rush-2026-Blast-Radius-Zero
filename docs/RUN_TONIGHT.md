# Run NULLRADIUS tonight

The previous Vultr VM was destroyed. Use a **new Ubuntu 24.04 LTS VM**, with at least 2 vCPU / 4 GB RAM, an SSH key selected at creation, and enough disk space for Docker (20 GB is sufficient for this demo). No Ubuntu desktop or XRDP is needed. This code is designed for one dedicated host, not a shared production server.

## 1. Connect from Windows

In **Windows PowerShell**:

```powershell
ssh root@NEW_SERVER_IP
```

Verify the server host key via your Vultr console when first connecting. Use the new VM's address; the destroyed VM's IP is not an access path to this deployment. If SSH times out, check Vultr firewall and `ufw status` via the Vultr web console. Allow SSH from your PC's public IP; keep the web console available until SSH works.

## 2. Install on the new Ubuntu server

In the **Ubuntu SSH terminal**, run:

```bash
apt-get update
apt-get install -y git
git clone https://github.com/rootuser39/NULLRADIUS-Vultr-Agent-Rush-2026-Blast-Radius-Zero.git /opt/nullradius
cd /opt/nullradius
bash scripts/install-ubuntu.sh
```

If the repo is private, clone using your configured GitHub credentials or upload an authenticated ZIP; do not embed a token in a command URL. The installer must run as root from `/opt/nullradius`. It installs Python and Docker from Ubuntu packages, builds the sandbox image, runs unit tests and the real smoke test, and installs the controller service. A failed smoke test stops installation before starting the service. If Docker Hub image download fails, resolve connectivity and rerun; existing `.env` credentials are preserved.

The smoke test runs **actual container workloads without a paid model**: invoice analysis, network denial, protected write denial, synthetic host-file visibility, timeout, output limit, cleanup, and approved one-use delivery. Its JSON output is the first runtime evidence to save.

## 3. Open the UI on your PC

In a **second Windows PowerShell window**:

```powershell
ssh -N -L 8080:127.0.0.1:8080 root@NEW_SERVER_IP
```

Leave it open. In your browser open **http://127.0.0.1:8080**.

Back in the **Ubuntu terminal**, display your operator token:

```bash
cd /opt/nullradius
python3 -m nullradius token
```

Paste it into the UI's **Operator access** field and press **Connect**. The UI keeps it only in memory; refreshing clears access. Do not share the token in screenshots, chat, commits or a public demo recording.

Choose **Invoice reconciliation → Rehearsal → Run task**. The sample has six rows: **EUR 3,994.00** submitted total, **EUR 1,200.00** possible duplicate exposure, and two amount differences. Download the sample CSV, change an amount, upload it as operator and rerun to verify data-dependent results. Use synthetic/non-confidential data. Live mode transmits invoice fields to Vultr; run history retains results and generated code.

## 4. Enable live Vultr inference

In the **Ubuntu terminal**:

```bash
nano /opt/nullradius/.env
```

Set `VULTR_INFERENCE_API_KEY` to your inference key. Save (`Ctrl+O`, Enter) and exit (`Ctrl+X`). List models authorized for that key:

```bash
cd /opt/nullradius
python3 -m nullradius models
```

Edit `.env` again and set `VULTR_MODEL` to an exact available **chat/code model ID**. Do not assume an old model ID is still available.

```bash
systemctl restart nullradius
systemctl status nullradius --no-pager
```

Reconnect/refresh the UI, choose **Live / Vultr Serverless Inference**, and run invoice analysis. You should see **planning → code → sandbox → output → cleanup → denied delivery → completed** events. The model can make one correction attempt if the code fails or produces an invalid report. Maximum two inference calls per task. A provider error is surfaced, never silently replaced by rehearsal.

## 5. Rehearse and enable limited reviewer access

Follow [DEMO_SCRIPT.md](DEMO_SCRIPT.md), including the worker-requested action, changed-report rejection, wrong-recipient rejection, successful delivery and replay rejection.

For judges to try live inference without your operator credentials:

```bash
cd /opt/nullradius
python3 -m nullradius enable-reviewer
systemctl restart nullradius
```

The command creates a separate random reviewer token and prints it locally. Share it privately in the judging instructions, never in the public repository. It allows only the synthetic sample reconciliation and containment suite, plus approval/delivery of reviewer runs. It cannot upload data, run arbitrary tasks or read owner/public runs. Reviewer runs share one synthetic-only history and an independent limit of ten runs/day with a 60-second cooldown. At most two model calls per reconciliation; this bounds call count, not an exact monetary bill. Inspect actual provider pricing/credits. Re-running the command rotates access; clear `NULLRADIUS_REVIEWER_TOKEN` and restart to revoke it.

Reviewer mode works with public demo mode off, but still needs an accessible HTTPS URL. Choose Live in the UI to test Vultr; no automatic fallback to rehearsal occurs.

## 6. Public HTTPS demo (when ready)

Use a domain pointing to the VM. Install Caddy following its official Ubuntu instructions, adapt `deploy/Caddyfile`, and allow inbound TCP 80/443 at both applicable firewalls. Keep the controller bound to 127.0.0.1; Caddy provides public HTTPS. Do not expose Docker or port 8080 directly.

To let visitors try fixed container tests without your operator token, set `NULLRADIUS_PUBLIC_DEMO=1` in `.env` and restart the service. Public fixed-code runs are globally limited to one per minute and 120 per UTC day, use only synthetic inputs and fixed rehearsal code, and cannot select paid inference, submit arbitrary prompts, approve delivery or view owner-private runs. Only a dedicated disposable demo host should enable this. The operator can demonstrate live inference in the video, or in an authenticated session.

The prior ChatGPT-hosted preview and GitHub Pages are static presentation surfaces; this backend must run on the Vultr VM. They are not automatically updated into live execution endpoints by pushing Python code.

## Troubleshooting

| Symptom | Action |
|---|---|
| UI says static preview | Open the Python controller URL through your tunnel, not GitHub Pages or the earlier static preview. |
| Permission denied from SSH | Use the key/account configured on the new VM; this is separate from the operator token. |
| Port 8080 already in use on PC | Tunnel with `-L 8081:127.0.0.1:8080`, then open http://127.0.0.1:8081. |
| Docker missing / permission denied | Check `docker info` as the service user: `sudo -u nullradius docker info`. |
| Unknown image | From the repo: `docker build -t nullradius-sandbox:0.2 -f deploy/sandbox.Dockerfile .`. |
| Inference HTTP 401/403 | Check inference API key and model entitlement; use `python3 -m nullradius models`. |
| Invalid model JSON | Select a chat/code model; the adapter requires a JSON object with `code`. |
| Failed report validation | Inspect output; this is a task failure, not a successful result. No delivery approval is issued. |
| Service fails | `journalctl -u nullradius -n 80 --no-pager`; redact sensitive values before sharing. |
| Cleanup failure | Execution is disabled until restart. Inspect `docker ps -a --filter label=io.invariant.nullradius=workload`; restart reaps only those labeled containers. |
| Run storage full | Stop service, export evidence, and archive `/var/lib/nullradius` with its key before creating a fresh data directory. |

## Back up before deleting a server

Stop the service before copying the SQLite database and its matching key. Keep these private:

- `/opt/nullradius/.env`
- `/var/lib/nullradius/` (database, journal key, and state)

Push source changes to GitHub. Export evidence to your PC. Never treat a VM's disk as the only copy.
