#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
if ! command -v python3 >/dev/null; then
  echo 'Install Python 3.11+ first.' >&2
  exit 1
fi
python3 -c 'import sys; assert sys.version_info >= (3,11), "Python 3.11+ required"'
if ! command -v docker >/dev/null; then
  echo 'Docker is missing. On a fresh Ubuntu VM run: sudo apt-get update && sudo apt-get install -y docker.io' >&2
  exit 1
fi
docker info >/dev/null
python3 -m nullradius init
docker build --pull -t nullradius-sandbox:0.2 -f deploy/sandbox.Dockerfile .
python3 -m unittest discover -s tests -v
python3 -m nullradius doctor
printf '\nSetup complete. Next: python3 -m nullradius smoke\nThen: python3 -m nullradius serve\n'
