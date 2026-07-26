# HexStrike MCP Lite

A lightweight Model Context Protocol wrapper and desktop launcher for HexStrike AI.

HexStrike MCP Lite reduces the amount of MCP tool-definition data loaded into the language model context while preserving access to the complete HexStrike tool catalog.

Instead of exposing every HexStrike function directly to the model, this wrapper exposes only five general-purpose MCP tools. The full HexStrike catalog remains available internally and is loaded only when a specific tool is searched, inspected, or executed.

This architecture can significantly reduce initial context usage when running local language models through applications such as Unsloth Studio, llama.cpp, Claude-compatible MCP clients, or other MCP-enabled interfaces.

## Why HexStrike MCP Lite?

The standard HexStrike MCP client exposes a large number of individual security tools.

Every exposed tool includes:

* Tool name
* Description
* Input schema
* Required parameters
* Optional parameters
* Execution instructions

These definitions are normally sent to the language model during MCP initialization. With a large tool catalog, this can consume tens of thousands of context tokens before the user even sends the first request.

HexStrike MCP Lite replaces this large catalog with a small dispatcher layer.

The language model can:

1. Search the HexStrike catalog.
2. Inspect one selected tool.
3. Execute that tool.
4. Check the HexStrike server health.
5. Manage running HexStrike processes.

The complete catalog is still available, but it is not exposed to the model all at once.

## Architecture

```text
Local LLM / MCP Client
          |
          v
HexStrike MCP Lite
   5 exposed tools
          |
          v
Official HexStrike MCP catalog
   Full internal tool access
          |
          v
HexStrike AI Server
http://127.0.0.1:8890
```

## Exposed MCP Tools

HexStrike MCP Lite exposes only five tools.

### `search_hexstrike_tools`

Searches the internal HexStrike catalog using keywords, tool names, descriptions, and category hints.

Example search categories include:

* Wireless security
* Reconnaissance
* Web security
* Password auditing
* Binary analysis
* Digital forensics
* Cloud security
* API testing
* OSINT

The search returns only a limited number of matching tools with concise descriptions and parameter summaries.

### `get_hexstrike_tool`

Returns the complete description and input schema for one selected HexStrike tool.

This allows the model to retrieve detailed information only when it actually needs to use that tool.

### `run_hexstrike_tool`

Executes a selected HexStrike tool.

Execution requires:

```text
authorized=true
```

This parameter is intended to remind the model and user that security tools must only be used on systems they own or are explicitly authorized to test.

Large results are automatically truncated before being returned to the model.

The complete output is saved locally as a JSON file.

### `hexstrike_server_health`

Checks the status of the HexStrike backend.

It can return:

* Server status
* HexStrike version
* Essential tool availability
* Installed tool totals
* Category statistics
* Cache statistics
* Telemetry
* System metrics

### `manage_hexstrike_process`

Manages processes launched through HexStrike.

Supported actions:

* `list`
* `status`
* `pause`
* `resume`
* `terminate`

## Reduced Output Token Usage

HexStrike MCP Lite also reduces token consumption from tool results.

Every complete result is saved locally in:

```text
~/.cache/hexstrike-lite/results/
```

If the result is larger than the configured output limit, the model receives only:

* A preview
* The total character count
* The returned character count
* The path to the complete JSON file

The default output limit is:

```text
8000 characters
```

The allowed range is between:

```text
1000 and 20000 characters
```

This prevents large Nmap, Nuclei, SQLMap, FFUF, directory scanning, or reconnaissance outputs from filling the language model context.

## Requirements

HexStrike AI must already be installed in:

```text
~/.local/share/hexstrike-ai
```

The following files must exist:

```text
~/.local/share/hexstrike-ai/.venv/bin/python
~/.local/share/hexstrike-ai/hexstrike_server.py
~/.local/share/hexstrike-ai/hexstrike_mcp.py
```

The launcher expects the HexStrike backend to use:

```text
http://127.0.0.1:8890
```

The project is designed primarily for:

* CachyOS
* Arch Linux
* Arch-based Linux distributions
* KDE Plasma

The Python wrapper itself may also work on other Linux distributions when HexStrike is installed with the same directory structure.

## Installation

Clone the repository:

```bash
git clone https://github.com/shivaH111/hexstrike-mcp-lite.git
cd hexstrike-mcp-lite
```

Run the installer:

```bash
chmod +x install.sh
./install.sh
```

The installer creates:

```text
~/.local/share/hexstrike-ai/hexstrike_mcp_lite.py
~/.local/bin/hexstrike-mcp-lite-launcher
~/.local/share/applications/hexstrike-mcp-lite.desktop
```

It also creates a desktop launcher named:

```text
HexStrike MCP Lite
```

## Starting HexStrike MCP Lite

Open **HexStrike MCP Lite** from the desktop or application menu.

The launcher will:

1. Verify the HexStrike Python virtual environment.
2. Verify the HexStrike server files.
3. Start the HexStrike backend on port `8890` when necessary.
4. Wait for the health endpoint to become available.
5. Start HexStrike MCP Lite using the official MCP STDIO transport.

The terminal window must remain open while the MCP connection is active.

## MCP Client Configuration

Configure your MCP-compatible application to execute:

```text
/home/YOUR_USERNAME/.local/bin/hexstrike-mcp-lite-launcher
```

For the user `shiva`, the command is:

```text
/home/shiva/.local/bin/hexstrike-mcp-lite-launcher
```

Do not configure it as an HTTP MCP endpoint.

HexStrike MCP Lite uses STDIO communication, meaning the MCP client starts the launcher and communicates through standard input and standard output.

## Manual Start

The wrapper can also be started manually:

```bash
~/.local/share/hexstrike-ai/.venv/bin/python \
  ~/.local/share/hexstrike-ai/hexstrike_mcp_lite.py \
  --server http://127.0.0.1:8890
```

## Self-Test

Run the built-in self-test with:

```bash
~/.local/share/hexstrike-ai/.venv/bin/python \
  ~/.local/share/hexstrike-ai/hexstrike_mcp_lite.py \
  --server http://127.0.0.1:8890 \
  --self-test
```

A successful test returns information similar to:

```json
{
  "lite_status": "ok",
  "server_status": "healthy",
  "server_version": "6.0.0",
  "full_catalog_tools": 150,
  "exposed_lite_tools": 5,
  "result_directory": "/home/user/.cache/hexstrike-lite/results"
}
```

The exact number of internal tools depends on the installed HexStrike version.

## Command-Line Options

Available options:

```text
--server
```

Sets the HexStrike backend URL.

Default:

```text
http://127.0.0.1:8890
```

```text
--timeout
```

Sets the request timeout in seconds.

Default:

```text
300
```

```text
--debug
```

Enables debug logging.

```text
--self-test
```

Checks the HexStrike server connection and internal tool catalog without starting the MCP server.

## Logs

The launcher stores HexStrike server startup logs in:

```text
~/.local/share/hexstrike-ai/logs/server-lite.log
```

To inspect the latest server messages:

```bash
tail -n 100 ~/.local/share/hexstrike-ai/logs/server-lite.log
```

MCP Lite messages are printed directly in the terminal because STDIO is also used for MCP communication.

## Result Files

Complete tool results are stored in:

```text
~/.cache/hexstrike-lite/results/
```

Example:

```text
20260726-104500-nmap_scan.json
```

Each file contains the complete normalized result returned by the selected HexStrike tool.

## Troubleshooting

### HexStrike virtual environment not found

Confirm that this file exists:

```bash
ls -l ~/.local/share/hexstrike-ai/.venv/bin/python
```

### HexStrike server not found

Confirm that this file exists:

```bash
ls -l ~/.local/share/hexstrike-ai/hexstrike_server.py
```

### Official MCP client not found

Confirm that this file exists:

```bash
ls -l ~/.local/share/hexstrike-ai/hexstrike_mcp.py
```

HexStrike MCP Lite imports the official client internally.

### Server does not start

Check:

```bash
tail -n 100 ~/.local/share/hexstrike-ai/logs/server-lite.log
```

Verify port `8890`:

```bash
ss -ltnp | grep 8890
```

Verify the health endpoint:

```bash
curl -sS http://127.0.0.1:8890/health
```

### MCP Lite immediately closes

The wrapper uses STDIO transport.

It should normally be started by an MCP client or through the included desktop launcher. Redirecting or closing its standard input can terminate the MCP session.

### Tool execution is rejected

The execution tool requires:

```json
{
  "authorized": true
}
```

Only enable this parameter when working on systems you own or are explicitly authorized to test.

## Uninstallation

From the repository directory:

```bash
chmod +x uninstall.sh
./uninstall.sh
```

The uninstaller removes:

* The MCP Lite wrapper
* The command-line launcher
* The application-menu entry
* The desktop shortcut

It does not remove the official HexStrike installation.

## Security and Legal Notice

HexStrike MCP Lite is intended for:

* Authorized penetration testing
* Security research
* Defensive security analysis
* Capture-the-flag environments
* Personal laboratories
* Systems owned by the user
* Systems for which explicit testing authorization has been granted

Do not use this software against systems, networks, accounts, devices, or services without permission.

The user is solely responsible for ensuring that all activity complies with applicable laws, contracts, policies, and authorization boundaries.

## Credits

This project is a lightweight wrapper for the official HexStrike AI MCP implementation.

HexStrike AI and its original tools remain the work of their respective developers and contributors.

## License

This launcher and MCP Lite wrapper are released under the MIT License.

See the `LICENSE` file for details.
