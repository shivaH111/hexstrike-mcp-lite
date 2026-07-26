\
# HexStrike MCP Lite Launcher

Wrapper MCP leggero per HexStrike AI su CachyOS/Arch Linux.

Il server Lite espone al modello soltanto 5 strumenti MCP, mantenendo internamente
l'accesso al catalogo completo di HexStrike. Questo riduce il numero di definizioni
MCP caricate nel contesto del modello.

## Requisiti

HexStrike AI deve essere installato in:

```text
~/.local/share/hexstrike-ai
```

Devono esistere:

```text
~/.local/share/hexstrike-ai/.venv/bin/python
~/.local/share/hexstrike-ai/hexstrike_server.py
~/.local/share/hexstrike-ai/hexstrike_mcp.py
```

## Installazione

```bash
git clone URL_DEL_REPOSITORY
cd hexstrike-mcp-lite
chmod +x install.sh
./install.sh
```

L'installer crea:

```text
~/.local/share/hexstrike-ai/hexstrike_mcp_lite.py
~/.local/bin/hexstrike-mcp-lite-launcher
~/.local/share/applications/hexstrike-mcp-lite.desktop
Desktop/HexStrike MCP Lite.desktop
```

## Avvio

Aprire **HexStrike MCP Lite** dal desktop o dal menu applicazioni.

Il terminale deve restare aperto durante l'utilizzo, perché il trasporto MCP è
`stdio`.

Comando da configurare nel client MCP:

```text
/home/NOME_UTENTE/.local/bin/hexstrike-mcp-lite-launcher
```

## Self-test

```bash
~/.local/share/hexstrike-ai/.venv/bin/python \
  ~/.local/share/hexstrike-ai/hexstrike_mcp_lite.py \
  --server http://127.0.0.1:8890 \
  --self-test
```

## Log

```text
~/.local/share/hexstrike-ai/logs/server-lite.log
```

## Disinstallazione

```bash
./uninstall.sh
```

## Sicurezza

Usare gli strumenti di sicurezza esclusivamente su sistemi propri o per i quali
si dispone di autorizzazione esplicita.
