#!/bin/bash
# Connects Claude Desktop on this Mac to the company brain.
# People run it as one line:   curl -fsSL __SERVER_URL__/init/mac | bash
# Running it again is how you update or repair the connection.
set -euo pipefail

SERVER="__SERVER_URL__"
CONFIG="$HOME/Library/Application Support/Claude/claude_desktop_config.json"

echo "Company brain setup"
echo "==================="

# 1. the server must be reachable from this laptop (on the VPN, if it lives behind one)
if ! curl -fsS --max-time 10 "$SERVER/health" >/dev/null; then
  echo "Cannot reach $SERVER. Connect to the VPN and run this again." >&2
  exit 1
fi
echo "- $SERVER is reachable"

# 2. the connector runs on Node.js
if ! command -v npx >/dev/null 2>&1; then
  if command -v brew >/dev/null 2>&1; then
    echo "- installing Node.js"
    brew install node
  else
    echo "Node.js is missing. Install it from https://nodejs.org and run this again." >&2
    exit 1
  fi
fi
NPX="$(command -v npx)"
echo "- using npx: $NPX"

# 3. add the connector to Claude's config, leaving every other entry as it is
mkdir -p "$(dirname "$CONFIG")"
[ -f "$CONFIG" ] || echo '{}' > "$CONFIG"
SERVER="$SERVER" NPX="$NPX" CONFIG="$CONFIG" node -e '
  const fs = require("fs");
  const path = process.env.CONFIG;
  const config = JSON.parse(fs.readFileSync(path, "utf8") || "{}");
  config.mcpServers = config.mcpServers || {};
  const args = ["-y", "mcp-remote", process.env.SERVER + "/mcp/"];
  // demo only: the demo server takes a fixed token instead of a sign-in
  if (process.env.BRAIN_DEMO_TOKEN) args.push("--header", "Authorization: Bearer " + process.env.BRAIN_DEMO_TOKEN);
  config.mcpServers["company-brain"] = { command: process.env.NPX, args };
  fs.writeFileSync(path, JSON.stringify(config, null, 2) + "\n");
'
echo "- updated: company-brain in $CONFIG"

echo
echo "Done. Restart Claude."
echo "With a real sign-in on the server, a browser opens the first time Claude connects."
