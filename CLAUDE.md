# mtg-plugin

## Project Overview

Public Claude Code / Claude.ai plugin (`cliffcolvin/mtg-plugin`, MIT) bundling six Magic: The Gathering skills plus a remote MCP server connection to `https://mtgbench.com/mcp`. Free and mostly usable anonymously; a free API key unlocks the three collection tools and raises rate limits. The server itself (indexing ~39k cards, rulings, Comprehensive Rules, Commander Spellbook combos, commander-card pairings, prices) lives in a separate repository and deploys independently, so this repo ships only the client-side skills and the docs that point at it.

The point of the plugin is to ground Magic answers in real, current data instead of model recall: bans have changed four times in 2026, and an LLM asked about Magic will invent cards, rulings, or stale ban lists.

## Layout

- `plugin/` is the installable Claude Code plugin.
  - `.claude-plugin/plugin.json`: plugin manifest (name `mtg`, version, metadata).
  - `.mcp.json`: bundled MCP server entry, anonymous (no API key baked in, by design; see DECISIONS.md).
  - `skills/`: six skills, one per subfolder (`mtg-judge`, `mtg-deckbuilder`, `mtg-budget-upgrade`, `mtg-collection`, `mtg-precon-upgrade`, `mtg-rule-zero`).
  - `README.md`: plugin-scoped install and usage docs.
- `.claude-plugin/marketplace.json`: marketplace manifest so `/plugin marketplace add cliffcolvin/mtg-plugin` works. Points at `./plugin`.
- `README.md`: repo-root docs, a near-duplicate of `plugin/README.md`. Both are user-facing entry points depending on how someone lands on the repo, and they are kept in sync deliberately (see Conventions).
- `DECISIONS.md`: running decision log for this repo, newest entry first.
- `scripts/verify_tools.py` and `.github/workflows/verify-tools.yml`: CI (on push/PR and a daily cron) that calls the live MTG Bench server's `tools/list` plus real tool calls, and fails if anything the docs or skills promise (tool names, parameter and response fields, the Commander color-identity behavior) no longer holds. It exists because the server lives in a separate repo and can silently break this one.

## Conventions

- **Docs are the contract, and skills instruct an agent rather than a reader.** Per `DECISIONS.md`'s framing, a wrong claim here is worse than a missing one: a skill asserting "tool X doesn't do Y" stops an agent from checking any other way. Several logged decisions are specifically about correcting an absolute claim that became false when the server changed.
- **Root `README.md` and `plugin/README.md` are parallel, independently-worded copies** covering the same install, API-key, skill-table and rate-limit content, rather than one source and a symlink. An edit to one gets mirrored into the other.
- **This repo keeps its own decision log.** `DECISIONS.md` at the root, newest first, in Context / Decision / Alternatives considered / Consequences format. It is a public repo and is meant to stand alone, so judgment calls made here belong here.
- **Server behavior is verified against prod, not assumed.** Decisions repeatedly cite probing the live `mtgbench.com` server with concrete fixtures (Krenko plus Azorius Signet, for the color-identity checks) before asserting what a tool does or does not do.
- **Tool name prefixing is client-dependent**: `mcp__plugin_mtg_mtg__search_cards` in Claude Code versus `mcp__claude_ai_<Name>__search_cards` as a Claude.ai connector. Skills match on the bare tool-name suffix so they work across clients.
- **No test suite beyond `verify_tools.py`.** That script is the only automated check here. It validates the contract with the external server, not application logic, because there is none: this repo is skills, docs, and a server pointer.
- **No em dashes in prose.** Replace by function: a parenthetical, semicolon, colon, or comma.
