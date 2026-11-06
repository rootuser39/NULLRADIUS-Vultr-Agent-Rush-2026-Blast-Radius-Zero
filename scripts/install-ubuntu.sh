#!/usr/bin/env bash
# Fresh dedicated Ubuntu VM. Run from /opt/nullradius as root.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "$EUID" -ne 0 ]]; then
  echo 'Run this installer with sudo on a dedicated Ubuntu VM.' >&2
  exit 1
fi
if [[ "$PWD" != /opt/nullradius ]]; then
  echo 'Clone this project into /opt/nullradius before using the systemd installer.' >&2
  exit 1
fi
. /etc/os-release
if [[ "$ID" != ubuntu ]]; then
  echo 'This installer targets Ubuntu. Use scripts/setup.sh on other Linux systems.' >&2
  exit 1
fi
apt-get update
DEBIAN_FRONTEND=noninteractive apt-get install -y python3 docker.io
systemctl enable --now docker
if ! id nullradius >/dev/null 2>&1; then
  useradd --system --home-dir /var/lib/nullradius --shell /usr/sbin/nologin nullradius
fi
usermod -aG docker nullradius
install -d -m 700 -o nullradius -g nullradius /var/lib/nullradius
python3 -m nullradius init
python3 - <<'PY'
from pathlib import Path
p=Path('.env')
lines=[line for line in p.read_text().splitlines() if not line.startswith('NULLRADIUS_DATA=')]
lines.append('NULLRADIUS_DATA=/var/lib/nullradius')
p.write_text('\n'.join(lines)+'\n')
PY
chmod 600 .env
chown nullradius:nullradius .env
bash scripts/setup.sh
# Stop a previous controller before smoke testing the same data directory.
systemctl stop nullradius.service 2>/dev/null || true
python3 -m nullradius smoke
chown -R nullradius:nullradius /var/lib/nullradius
install -m 644 deploy/nullradius.service /etc/systemd/system/nullradius.service
systemctl daemon-reload
systemctl enable --now nullradius
printf '\nInstalled. UI listens on localhost:8080. Use an SSH tunnel from your PC.\nOperator token: run python3 -m nullradius token locally on this server.\n'
