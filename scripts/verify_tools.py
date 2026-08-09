#!/usr/bin/env python3
"""Fail if the docs here promise something the live MCP server does not deliver.

The plugin and the server it talks to live in separate repositories and deploy
independently. That is fine for everything except the CONTRACT between them,
which nothing else enforces: rename a tool on the server and every installed
copy of these skills quietly loses that capability. No error, no bug report,
just an agent that stops being able to find combos.

This closes that gap by asking the running server what it actually has. Three
layers, because all three have broken silently at least once:

1. Tool names. The original check.
2. Parameter and output-field names. A skill that says "set `ownedOnly`" or
   "read `identity.offIdentityCards`" is quoting the server's schema exactly as
   much as when it names a tool, and a rename there is exactly as invisible.
   These used to sit in a hand-maintained "not a tool, skip it" denylist, which
   bought silence rather than safety.
3. Behaviour. Every name can survive while the capability behind it does not.
   That is the failure this repo actually shipped with: until 2026-08-09 the
   skills told the agent that `check_deck_legality` verified Commander color
   identity and that it should therefore stop checking by hand, and the server
   did not. A wrong capability claim is worse than a missing one, because it
   switches off the fallback. So both capabilities the skills now rest on get
   exercised for real against the live server: `deck_stats`'s
   `identity.offIdentityCards`, and `check_deck_legality`'s identity violations
   (which the server has since implemented, hence the rewrite).
"""

import json
import re
import sys
import urllib.request
from pathlib import Path

SERVER = "https://mtgbench.com/mcp"
PROTOCOL_VERSION = "2025-06-18"

# Backticked tokens that are deliberately NOT part of the server's contract.
# Keep it tight and keep the reason attached: an entry added without a reason
# is a rename this check will silently miss.
NOT_SERVER_CONTRACT = {
    # Client-side MCP config, documented in the READMEs and the collection
    # skill so people know where the API key header goes. Nothing to do with
    # the server's schema.
    "mcpServers",
    # A status VALUE resolve_card_names returns per name, not a field name.
    # Reads exactly like a tool name in prose, which is the whole problem.
    "not_found",
    # A worked example of how one client prefixes tool names. Its bare suffix
    # (search_cards) is checked on its own wherever the skills use it.
    "mcp__plugin_mtg_mtg__search_cards",
}

# Backticked identifiers, including dotted paths: `identity.offIdentityCards`
# is checked segment by segment, because that is how the skills cite nested
# response fields and the dot must not make the whole thing invisible.
TOKEN = re.compile(r"`([A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*)*)`")

# plugin/ is what gets installed. The repo-root README is how people decide to
# install it and it names tools too, so a rename should fail that file as well.
# DECISIONS.md is deliberately excluded: a decision log records history, names
# that were rejected, and names that have since been removed. Holding it to the
# current contract would force us to rewrite the past to keep CI green.
DOC_PATHS = sorted(Path("plugin").rglob("*.md")) + [Path("README.md")]


def post(body: dict, session: str | None = None) -> tuple[dict | None, str | None]:
    """One JSON-RPC call. Returns (parsed body, session id from the response)."""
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


def open_session() -> str | None:
    """Initialize a session and return its id."""
    _, sid = post({
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {
            "protocolVersion": PROTOCOL_VERSION,
            "capabilities": {},
            "clientInfo": {"name": "verify-tools", "version": "1"},
        },
    })
    post({"jsonrpc": "2.0", "method": "notifications/initialized"}, sid)
    return sid


def schema_fields(schema: dict | None, into: set[str]) -> None:
    """Collect every property name in a JSON schema, at any nesting depth."""
    if not isinstance(schema, dict):
        return
    for name, sub in (schema.get("properties") or {}).items():
        into.add(name)
        schema_fields(sub, into)
    schema_fields(schema.get("items"), into)
    for combinator in ("anyOf", "oneOf", "allOf"):
        for sub in schema.get(combinator) or []:
            schema_fields(sub, into)


def live_contract(sid: str | None) -> tuple[set[str], set[str]]:
    """Return (tool names, every parameter and response field name)."""
    result, _ = post({"jsonrpc": "2.0", "id": 2, "method": "tools/list"}, sid)

    tools = (result or {}).get("result", {}).get("tools", [])
    if not tools:
        # Distinguish "the server said zero tools" from "we failed to parse it".
        # Treating a parse failure as an empty tool list would fail every skill
        # at once and teach people to ignore this check.
        print(f"ERROR: could not read a tool list from {SERVER}", file=sys.stderr)
        print(f"  raw result: {json.dumps(result)[:400]}", file=sys.stderr)
        sys.exit(2)

    names = {t["name"] for t in tools}
    fields: set[str] = set()
    for t in tools:
        schema_fields(t.get("inputSchema"), fields)
        schema_fields(t.get("outputSchema"), fields)
    return names, fields


def call(sid: str | None, tool: str, arguments: dict) -> dict:
    """Invoke a tool and return its structured result."""
    result, _ = post({
        "jsonrpc": "2.0", "id": 3, "method": "tools/call",
        "params": {"name": tool, "arguments": arguments},
    }, sid)
    payload = (result or {}).get("result", {})
    if "structuredContent" in payload:
        return payload["structuredContent"]
    for block in payload.get("content", []):
        text = block.get("text", "")
        if text.startswith("{"):
            return json.loads(text)
    return {}


def referenced() -> dict[str, set[str]]:
    """Map every backticked identifier segment to the files that mention it."""
    found: dict[str, set[str]] = {}
    for path in DOC_PATHS:
        if not path.exists():
            continue
        text = path.read_text(encoding="utf-8")
        for token in TOKEN.findall(text):
            if token in NOT_SERVER_CONTRACT:
                continue
            for segment in token.split("."):
                found.setdefault(segment, set()).add(str(path))
    return found


def check_names(sid: str | None) -> int:
    tools, fields = live_contract(sid)
    known = tools | fields
    cited = referenced()

    missing = {t: files for t, files in cited.items() if t not in known}

    print(f"server offers {len(tools)} tools and {len(fields)} schema fields")
    print(f"docs cite {len(cited)} contract names")

    if missing:
        print("\nFAIL: the docs cite names the server does not have:\n")
        for name, files in sorted(missing.items()):
            print(f"  {name}")
            for f in sorted(files):
                print(f"      {f}")
        print(
            "\nEither it was renamed on the server (update these docs to match),"
            "\nor it is not a server name at all and belongs in"
            "\nNOT_SERVER_CONTRACT in this script, with a reason."
        )
        return 1

    # Not a failure, but worth surfacing: capability nothing here uses.
    unused = tools - set(cited)
    if unused:
        print(f"\nnote: {len(unused)} server tools are not referenced by any doc:")
        print("  " + ", ".join(sorted(unused)))

    print("\nOK: every cited tool, parameter, and response field exists")
    return 0


# The fixture both identity checks use, and it is deliberately the hard case:
# Azorius Signet costs {2} and has no colors, but its rules text adds {W}{U}, so
# its identity is white-blue and it does not belong in a mono-red deck. A check
# that merely compared mana costs would pass the easy cases and miss this one.
IDENTITY_COMMANDER = "Krenko, Mob Boss"
IDENTITY_OFFENDER = "Azorius Signet"
IDENTITY_DECK = [
    {"name": IDENTITY_OFFENDER, "count": 1},
    {"name": "Mountain", "count": 1},
]


def check_color_identity(sid: str | None) -> int:
    """Prove deck_stats still reports off-identity cards.

    The skills offer this as the structured route to the Commander
    color-identity check, and four of them (mtg-deckbuilder, mtg-budget-upgrade,
    mtg-judge, mtg-rule-zero) read `identity.offIdentityCards` by name. If the
    field goes away or stops firing, that guidance turns into the same
    false-confidence bug it was written to replace, so assert the behaviour
    rather than the field name.
    """
    result = call(sid, "deck_stats", {
        "format": "commander",
        "commander": IDENTITY_COMMANDER,
        "cards": IDENTITY_DECK,
    })
    off = (result.get("identity") or {}).get("offIdentityCards") or []

    if IDENTITY_OFFENDER not in off:
        print("\nFAIL: deck_stats no longer reports off-identity cards")
        print(f"  commander: {IDENTITY_COMMANDER} (mono-red)")
        print(f"  expected '{IDENTITY_OFFENDER}' (identity {{W}}{{U}}) in")
        print("  identity.offIdentityCards, got: " + json.dumps(off))
        print(
            "\nFour skills read this field by name. Fix the server or rewrite"
            "\nthat guidance; do not leave a claim standing that is no longer true."
        )
        return 1

    print("OK: deck_stats still catches an off-identity card by rules text")
    return 0


def check_legality_identity(sid: str | None) -> int:
    """Prove check_deck_legality reports off-identity cards as violations.

    This is the newer of the two claims and the one with history. The skills
    used to say flatly that this tool did NOT check color identity, because it
    did not; the server implemented it on 2026-08-09 and every skill was
    rewritten to say it does. A capability claim with no guard is exactly how
    the original bug shipped, so it gets the same treatment as the other one.

    Asserted against `violations`, not `notes`, because that distinction is what
    the skills promise: an off-identity card makes the deck illegal, and a
    Partner-family commander is the only case that downgrades to a note.
    """
    result = call(sid, "check_deck_legality", {
        "format": "commander",
        "commander": IDENTITY_COMMANDER,
        "cards": IDENTITY_DECK,
    })
    violations = result.get("violations") or []
    hit = [v for v in violations if IDENTITY_OFFENDER in v]

    if not hit:
        print("\nFAIL: check_deck_legality no longer reports color identity")
        print(f"  commander: {IDENTITY_COMMANDER} (mono-red)")
        print(f"  expected a violation naming '{IDENTITY_OFFENDER}', got:")
        print("  " + json.dumps(violations))
        print("  notes: " + json.dumps(result.get("notes") or []))
        print(
            "\nEvery skill now tells the agent this tool covers color identity"
            "\nwhen `commander` is passed. If the server dropped the check, that"
            "\nguidance switches off the fallback and nothing catches the error."
        )
        return 1

    print("OK: check_deck_legality still reports off-identity cards as violations")
    return 0


def main() -> int:
    sid = open_session()
    return check_names(sid) | check_color_identity(sid) | check_legality_identity(sid)


if __name__ == "__main__":
    sys.exit(main())
