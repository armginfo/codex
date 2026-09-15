# launch_mcp_server.sh: sandboxed launch of a verified MCP server
#!/usr/bin/env bash
set -euo pipefail
SERVER_BIN="$1"
ALLOWED_HOSTS="${MCP_ALLOWED_HOSTS:-localhost,127.0.0.1}"

systemd-run --user --quiet \
  --property=PrivateNetwork=no \
  --property=IPAddressAllow="$ALLOWED_HOSTS" \
  --property=IPAddressDeny=any \
  --property=NoNewPrivileges=yes \
  --property=ProtectSystem=strict \
  --property=ProtectHome=yes \
  --property=PrivateTmp=yes \
  -- "$SERVER_BIN" --stdio
