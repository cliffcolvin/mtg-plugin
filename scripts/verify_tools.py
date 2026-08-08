#!/usr/bin/env python3
"""Fail if a skill references an MCP tool the live server no longer offers.

The plugin and the server it talks to live in separate repositories and deploy
independently. That is fine for everything except tool NAMES, which are a
contract between them that nothing else enforces: rename a tool on the server
and every installed copy of these skills quietly loses that capability. No
error, no bug report, just an agent that stops being able to find combos.

This closes that gap by asking the running server what it actually has.
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

SERVER = "https://mtgbench.com/mcp"
PROTOCOL_VERSION = "2025-06-18"

# Backticked snake_case tokens that are NOT tool names. Without this the check
# drowns in false positives from tool *parameters*, which are written the same
# way in prose. Keep it tight: a name wrongly listed here is a rename this
# check will silently miss.
NOT_TOOLS = {
    # tool parameters
    "ownedOnly", "notInDecks", "minSynergy", "collectionTip", "response_format",
    "names", "text", "strategy", "commander", "format", "limit", "budget",
    # output fields and enum VALUES (resolve_card_names returns not_found /
    # exact as a status, which reads exactly like a tool name in prose)
    "readOnlyHint", "destructiveHint", "totalDecks", "pctOfDecks", "synergy",
    "not_found", "no_data",
    # file paths and misc
    "SKILL.md", "plugin.json", "marketplace.json",
}

TOKEN = re.compile(r"`([a-z][a-z0-9]*(?:_[a-z0-9]+)+)`")


def live_tool_names() -> set[str]:
    """Initialize a session, then list tools. Returns the set of tool names."""

    def post(body: dict, session: str | None = None) -> tuple[dict | None, str | None]:
        req = urllib.request.Request(
            SERVER,
            data=json.dumps(body).encode(),
            headers={
                "Content-Type": "application/json",
                # The server may answer as SSE; accept both so we work either way.
                "Accept": "application/json, text/event-stream",
                # Cloudflare fronts the origin and 403s urllib's default agent.
                # Identify honestly rather than impersonating a browser.
                "User-Agent": "mtgbench-plugin-ci/1.0 (+https://github.com/cliffcolvin/mtg-plugin)",
                **({"Mcp-Session-Id": session} if session else {}),
            },
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            sid = resp.headers.get("Mcp-Session-Id")
            raw = resp.read().decode()
        # An SSE frame prefixes the JSON with "data: "; find the JSON line.
        for line in raw.splitlines():
            line = line[6:] if line.startswith("data: ") else line
            if line.startswith("{"):
                return json.loads(line), sid
        return None, sid

    _, sid = post({
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "verify-tools", "version": "1"},
        },
    })
    post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    result, _ = post({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, sid)

    tools = (result or {}).get("result", {}).get("tools", [])
    if not tools:
        # Distinguish "the server said zero tools" from "we failed to parse it".
        # Treating a parse failure as an empty tool list would fail every skill
        # at once and teach people to ignore this check.
        print(f"ERROR: could not read a tool list from {SERVER}", file=sys.stderr)
        print(f"  raw result: {json.dumps(result)[:400]}", file=sys.stderr)
        sys.exit(2)
    return {t["name"] for t in tools}


def referenced_tools() -> dict[str, set[str]]:
    """Map every backticked snake_case token to the files that mention it."""
    found: dict[str, set[str]] = {}
    for path in sorted(Path("plugin").rglob("*.md")):
        for token in TOKEN.findall(path.read_text(encoding="utf-8")):
            if token not in NOT_TOOLS:
                found.setdefault(token, set()).add(str(path))
    return found


def main() -> int:
    live = live_tool_names()
    referenced = referenced_tools()

    missing = {t: files for t, files in referenced.items() if t not in live}

    print(f"server offers {len(live)} tools")
    print(f"skills reference {len(referenced)} tool names")

    if missing:
        print("\nFAIL: skills reference tools the server does not offer:\n")
        for tool, files in sorted(missing.items()):
            print(f"  {tool}")
            for f in sorted(files):
                print(f"      {f}")
        print(
            "\nEither the tool was renamed on the server (update these skills to match),"
            "\nor this is a parameter name that belongs in NOT_TOOLS in this script."
        )
        return 1

    # Not a failure, but worth surfacing: capability the skills never use.
    unused = live - set(referenced)
    if unused:
        print(f"\nnote: {len(unused)} server tools are not referenced by any skill:")
        print("  " + ", ".join(sorted(unused)))

    print("\nOK: every referenced tool exists")
    return 0


if __name__ == "__main__":
    sys.exit(main())
