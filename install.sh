\
#!/usr/bin/env bash
set -euo pipefail

BASE="$HOME/.local/share/hexstrike-ai"
BIN="$HOME/.local/bin"
APPS="$HOME/.local/share/applications"
DESKTOP="$(xdg-user-dir DESKTOP 2>/dev/null || printf '%s/Desktop' "$HOME")"
HERE="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

mkdir -p "$BASE" "$BASE/logs" "$BIN" "$APPS" "$DESKTOP"

install -m 755 "$HERE/hexstrike_mcp_lite.py" "$BASE/hexstrike_mcp_lite.py"
install -m 755 "$HERE/hexstrike-mcp-lite-launcher" "$BIN/hexstrike-mcp-lite-launcher"

cat > "$APPS/hexstrike-mcp-lite.desktop" <<EOF
[Desktop Entry]
Type=Application
Name=HexStrike MCP Lite
Comment=Avvia HexStrike Server e MCP Lite
Exec=$BIN/hexstrike-mcp-lite-launcher
Icon=security-high
Terminal=true
Categories=Security;Development;
StartupNotify=true
EOF

chmod +x "$APPS/hexstrike-mcp-lite.desktop"
cp -f "$APPS/hexstrike-mcp-lite.desktop" "$DESKTOP/HexStrike MCP Lite.desktop"
chmod +x "$DESKTOP/HexStrike MCP Lite.desktop"

command -v update-desktop-database >/dev/null 2>&1 && \
    update-desktop-database "$APPS" >/dev/null 2>&1 || true
command -v kbuildsycoca6 >/dev/null 2>&1 && \
    kbuildsycoca6 >/dev/null 2>&1 || true

echo "Installazione completata."
echo "Icona desktop: $DESKTOP/HexStrike MCP Lite.desktop"
echo "Comando MCP per il client: $BIN/hexstrike-mcp-lite-launcher"
