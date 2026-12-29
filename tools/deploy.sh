#!/bin/sh
# Copy the dashboard to the home server. Usage: tools/deploy.sh   (needs Tailscale on; address in tools/.host)
set -eu
cd "$(dirname "$0")/.."
host="${CS336_HOST:-$(cat tools/.host 2>/dev/null)}"
[ -n "$host" ] || { echo "put user@address of the home server in tools/.host (not in git)"; exit 1; }
python3 -m json.tool dashboard/progress.json >/dev/null
o="-o ConnectTimeout=10 -o BatchMode=yes"
ssh $o "$host" 'mkdir -p ~/cs336-site/site'
scp -q $o deploy/compose.yaml "$host:cs336-site/compose.yaml"
scp -q $o dashboard/index.html dashboard/progress.json "$host:cs336-site/site/"
ssh $o "$host" 'cd ~/cs336-site && chmod 755 . site && chmod 644 site/* && docker compose up -d && sleep 2 && curl -fsS "http://127.0.0.1:${CS336_PORT:-8336}/progress.json" >/dev/null && echo "dashboard is live on the server"'
