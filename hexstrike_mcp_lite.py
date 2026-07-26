#!/usr/bin/env python3
"""
HexStrike MCP Lite

Espone pochi strumenti MCP al modello, ma riutilizza internamente tutte le
funzioni registrate dal client HexStrike ufficiale. In questo modo il catalogo
completo non viene inviato al modello durante tools/list.

Uso:
  python hexstrike_mcp_lite.py --server http://127.0.0.1:8890
  python hexstrike_mcp_lite.py --server http://127.0.0.1:8890 --self-test
"""

from __future__ import annotations

import argparse
import json
import logging
import re
import sys
import time
from pathlib import Path
from typing import Any, Dict, Literal

from mcp.server.fastmcp import FastMCP

# Importa il client ufficiale dalla stessa directory.
import hexstrike_mcp as full_hexstrike


DEFAULT_SERVER = "http://127.0.0.1:8890"
DEFAULT_TIMEOUT = 300
RESULTS_DIR = Path.home() / ".cache" / "hexstrike-lite" / "results"

logging.basicConfig(
    level=logging.INFO,
    format="[HexStrike Lite] %(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger("hexstrike-lite")


CATEGORY_HINTS: dict[str, set[str]] = {
    "wifi": {
        "aircrack", "aireplay", "airmon", "airodump", "kismet",
        "wifite", "reaver", "wash",
    },
    "wireless": {
        "aircrack", "aireplay", "airmon", "airodump", "kismet",
        "wifite", "reaver", "wash",
    },
    "recon": {
        "nmap", "rustscan", "masscan", "amass", "subfinder", "httpx",
        "dnsenum", "theharvester", "shodan", "censys", "recon",
    },
    "web": {
        "nuclei", "nikto", "sqlmap", "ffuf", "gobuster", "feroxbuster",
        "dirsearch", "wpscan", "dalfox", "xsser", "wafw00f", "whatweb",
    },
    "password": {
        "hashcat", "john", "hydra", "medusa", "patator", "hash",
    },
    "binary": {
        "ghidra", "gdb", "radare", "angr", "checksec", "ropper",
        "ropgadget", "pwntools", "one-gadget", "objdump",
    },
    "forensics": {
        "volatility", "autopsy", "binwalk", "foremost", "photorec",
        "sleuthkit", "exiftool", "bulk-extractor",
    },
    "cloud": {
        "prowler", "scout", "trivy", "checkov", "terrascan",
        "kube", "docker", "falco", "clair",
    },
    "api": {
        "graphql", "jwt", "arjun", "api", "postman", "insomnia",
    },
    "osint": {
        "sherlock", "spiderfoot", "maltego", "social", "theharvester",
        "shodan", "censys", "hibp",
    },
}


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="HexStrike MCP Lite")
    parser.add_argument("--server", default=DEFAULT_SERVER)
    parser.add_argument("--timeout", type=int, default=DEFAULT_TIMEOUT)
    parser.add_argument("--debug", action="store_true")
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Verifica caricamento catalogo e server senza avviare MCP",
    )
    return parser.parse_args()


def one_line(text: str, limit: int = 260) -> str:
    compact = " ".join((text or "").split())
    return compact[:limit] + ("…" if len(compact) > limit else "")


def words(text: str) -> set[str]:
    return set(re.findall(r"[a-z0-9][a-z0-9_+.-]*", text.lower()))


def serializable(value: Any) -> Any:
    """Converte ricorsivamente oggetti non JSON in stringhe."""
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    if isinstance(value, dict):
        return {str(k): serializable(v) for k, v in value.items()}
    if isinstance(value, (list, tuple, set)):
        return [serializable(v) for v in value]
    if hasattr(value, "model_dump"):
        try:
            return serializable(value.model_dump())
        except Exception:
            pass
    return str(value)


def save_and_limit(tool_name: str, result: Any, max_chars: int) -> Dict[str, Any]:
    """
    Salva sempre il risultato completo. Se è lungo, restituisce solo anteprima
    e metadati, riducendo il consumo di token del tool_result.
    """
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    normalized = serializable(result)
    full_text = json.dumps(normalized, ensure_ascii=False, indent=2, default=str)

    safe_name = re.sub(r"[^a-zA-Z0-9_.-]+", "_", tool_name)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    path = RESULTS_DIR / f"{stamp}-{safe_name}.json"
    path.write_text(full_text, encoding="utf-8")

    max_chars = max(1000, min(int(max_chars), 20000))
    if len(full_text) <= max_chars:
        return {
            "success": True,
            "truncated": False,
            "result": normalized,
            "saved_to": str(path),
            "characters": len(full_text),
        }

    return {
        "success": True,
        "truncated": True,
        "preview": full_text[:max_chars],
        "saved_to": str(path),
        "characters_returned": max_chars,
        "characters_total": len(full_text),
        "note": "Il risultato completo è nel file indicato; non richiederlo interamente salvo necessità.",
    }


def build_lite_server(
    client: full_hexstrike.HexStrikeClient,
) -> tuple[FastMCP, Any]:
    # Registra internamente tutti i tool originali, senza esporre questo server.
    full_mcp = full_hexstrike.setup_mcp_server(client)
    manager = getattr(full_mcp, "_tool_manager", None)
    if manager is None:
        raise RuntimeError(
            "FastMCP non espone _tool_manager. La versione MCP installata "
            "non è compatibile con questo wrapper."
        )

    lite = FastMCP("hexstrike-ai-lite")

    @lite.tool()
    def search_hexstrike_tools(query: str, limit: int = 8) -> Dict[str, Any]:
        """Cerca nel catalogo HexStrike; restituisce pochi nomi e sintesi."""
        query_terms = words(query)
        hint_terms: set[str] = set()
        for term in query_terms:
            hint_terms.update(CATEGORY_HINTS.get(term, set()))

        ranked: list[tuple[int, Any]] = []
        for tool in manager.list_tools():
            name = tool.name.lower()
            desc = (tool.description or "").lower()
            haystack_terms = words(name + " " + desc)

            score = 0
            for term in query_terms:
                if term == name:
                    score += 30
                elif term in name:
                    score += 12
                if term in desc:
                    score += 3
                if term in haystack_terms:
                    score += 2

            if any(hint in name or hint in desc for hint in hint_terms):
                score += 7

            if score > 0:
                ranked.append((score, tool))

        ranked.sort(key=lambda item: (-item[0], item[1].name))
        limit = max(1, min(int(limit), 15))
        matches = []
        for score, tool in ranked[:limit]:
            schema = tool.parameters or {}
            properties = list((schema.get("properties") or {}).keys())
            required = schema.get("required") or []
            matches.append(
                {
                    "name": tool.name,
                    "summary": one_line(tool.description),
                    "parameters": properties,
                    "required": required,
                    "score": score,
                }
            )

        return {
            "query": query,
            "matches": matches,
            "returned": len(matches),
            "catalog_size": len(manager.list_tools()),
            "next_step": "Usa get_hexstrike_tool per lo schema completo, poi run_hexstrike_tool.",
        }

    @lite.tool()
    def get_hexstrike_tool(name: str) -> Dict[str, Any]:
        """Restituisce descrizione e schema completi di un singolo tool."""
        tool = manager.get_tool(name)
        if tool is None:
            close = [
                t.name
                for t in manager.list_tools()
                if name.lower() in t.name.lower() or t.name.lower() in name.lower()
            ][:10]
            return {
                "success": False,
                "error": f"Tool sconosciuto: {name}",
                "possible_matches": close,
            }

        return {
            "success": True,
            "name": tool.name,
            "description": tool.description,
            "input_schema": tool.parameters,
        }

    @lite.tool()
    async def run_hexstrike_tool(
        name: str,
        arguments: Dict[str, Any],
        authorized: bool = False,
        max_output_chars: int = 8000,
    ) -> Dict[str, Any]:
        """Esegue un tool HexStrike su sistemi autorizzati e limita l'output."""
        if not authorized:
            return {
                "success": False,
                "error": "Imposta authorized=true solo per sistemi propri o esplicitamente autorizzati.",
            }

        tool = manager.get_tool(name)
        if tool is None:
            return {
                "success": False,
                "error": f"Tool HexStrike non trovato: {name}",
            }

        logger.info("Esecuzione tool: %s", name)
        try:
            result = await tool.run(arguments)
            return save_and_limit(name, result, max_output_chars)
        except Exception as exc:
            logger.exception("Errore durante %s", name)
            return {
                "success": False,
                "tool": name,
                "error": str(exc),
            }

    @lite.tool()
    def hexstrike_server_health(include_tools: bool = False) -> Dict[str, Any]:
        """Controlla salute e statistiche essenziali del server HexStrike."""
        health = client.check_health()
        if include_tools:
            return health
        return {
            "status": health.get("status"),
            "version": health.get("version"),
            "message": health.get("message"),
            "all_essential_tools_available": health.get(
                "all_essential_tools_available"
            ),
            "total_tools_available": health.get("total_tools_available"),
            "total_tools_count": health.get("total_tools_count"),
            "category_stats": health.get("category_stats"),
            "cache_stats": health.get("cache_stats"),
            "telemetry": health.get("telemetry"),
        }

    @lite.tool()
    def manage_hexstrike_process(
        action: Literal["list", "status", "pause", "resume", "terminate"],
        pid: int = 0,
    ) -> Dict[str, Any]:
        """Elenca o gestisce un processo avviato da HexStrike."""
        if action == "list":
            return client.safe_get("api/processes/list")
        if pid <= 0:
            return {
                "success": False,
                "error": "Per questa azione serve un PID valido.",
            }
        if action == "status":
            return client.safe_get(f"api/processes/status/{pid}")
        return client.safe_post(f"api/processes/{action}/{pid}", {})

    return lite, manager


def main() -> None:
    args = parse_args()
    if args.debug:
        logger.setLevel(logging.DEBUG)

    logger.info("Collegamento a %s", args.server)
    client = full_hexstrike.HexStrikeClient(args.server, args.timeout)
    lite, manager = build_lite_server(client)

    if args.self_test:
        health = client.check_health()
        print(
            json.dumps(
                {
                    "lite_status": "ok",
                    "server_status": health.get("status"),
                    "server_version": health.get("version"),
                    "full_catalog_tools": len(manager.list_tools()),
                    "exposed_lite_tools": 5,
                    "result_directory": str(RESULTS_DIR),
                },
                ensure_ascii=False,
                indent=2,
            )
        )
        return

    logger.info(
        "Avvio MCP Lite: 5 tool esposti; %d tool disponibili internamente",
        len(manager.list_tools()),
    )
    lite.run()


if __name__ == "__main__":
    main()
