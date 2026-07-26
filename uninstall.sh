\
#!/usr/bin/env bash
set -euo pipefail

DESKTOP="$(xdg-user-dir DESKTOP 2>/dev/null || printf '%s/Desktop' "$HOME")"

pkill -f "$HOME/.local/share/hexstrike-ai/hexstrike_mcp_lite.py" 2>/dev/null || true
rm -f "$HOME/.local/bin/hexstrike-mcp-lite-launcher"
rm -f "$HOME/.local/share/applications/hexstrike-mcp-lite.desktop"
rm -f "$DESKTOP/HexStrike MCP Lite.desktop"
rm -f "$HOME/.local/share/hexstrike-ai/hexstrike_mcp_lite.py"

command -v update-desktop-database >/dev/null 2>&1 && \
    update-desktop-database "$HOME/.local/share/applications" >/dev/null 2>&1 || true
command -v kbuildsycoca6 >/dev/null 2>&1 && \
    kbuildsycoca6 >/dev/null 2>&1 || true

echo "HexStrike MCP Lite rimosso."
