# MTG Bench plugin for Claude

Six Magic: The Gathering skills plus the MTG Bench MCP server, in one install.
Free, no account needed for most of it, no paywall anywhere.

```
/plugin marketplace add cliffcolvin/mtg-plugin
/plugin install mtg@mtgbench
```

That wires up both the skills and the remote MCP server at
`https://mtgbench.com/mcp`.

## Just the tools, without the skills

```bash
claude mcp add --transport http mtg https://mtgbench.com/mcp
```

Claude.ai: Settings → Connectors → Add custom connector →
`https://mtgbench.com/mcp`

## Adding your API key

Everything works anonymously except the three collection tools
(`my_collection`, `what_can_i_build`, `search_my_collection`), which need to
know whose collection to read. The key travels as a header on the MCP server
entry; there is nowhere to type it at chat time.

```bash
claude mcp add --transport http mtg https://mtgbench.com/mcp \
  --header "X-API-Key: YOUR_KEY_HERE"
```

Or, for a client configured through a JSON `mcpServers` block:

```json
{
  "mcpServers": {
    "mtg": {
      "type": "http",
      "url": "https://mtgbench.com/mcp",
      "headers": { "X-API-Key": "YOUR_KEY_HERE" }
    }
  }
}
```

`Authorization: Bearer YOUR_KEY_HERE` works too. Get a key at
https://mtgbench.com/account/api-keys

Two things that catch people out:

- **There is no session fallback.** Being signed in at mtgbench.com in a browser
  does nothing for an MCP client. A client that cannot send headers cannot reach
  the collection tools.
- **A bad key fails quietly.** An expired, mistyped, or unattached key is not
  rejected; the request is just anonymous. The collection tools then say "this
  tool needs a free API key", exactly as they would with no key at all. If you
  believe you have a key and see that message, suspect the header.

## The skills

| Skill | Use it when |
|---|---|
| `mtg-judge` | A rules or interaction question. Cites the Comprehensive Rules and official rulings, never recall. |
| `mtg-deckbuilder` | Building a deck from a commander, a theme, or an idea. Enforces the count, singleton, color identity, and structural quotas. |
| `mtg-budget-upgrade` | Improving a list within a budget, optionally using only cards you own. |
| `mtg-collection` | "What can I build with what I have." |
| `mtg-precon-upgrade` | Turning a preconstructed deck into a better one with ten swaps, not forty. |
| `mtg-rule-zero` | Describing your deck honestly before a game: bracket, Game Changers, combos. |

## Why tools instead of recall

Ask a language model about Magic and it will invent cards that do not exist,
invent rulings, and recall ban lists from a training snapshot. Bans changed four
times in 2026 alone. Every tool here is backed by an indexed corpus:

- ~39,000 cards with oracle text, legalities, and printings
- 20,572 cards carrying official Wizards rulings
- The Comprehensive Rules and glossary, semantically searchable
- 99,484 combos from Commander Spellbook
- ~692,000 commander-card pairings across 2,631 commanders
- Current prices

`resolve_card_names` is the one worth calling reflexively: it verifies a whole
decklist of card names in one batched call, so an invented card gets caught
before it reaches the reader.

Unlike most Magic MCP servers, this one queries its own index rather than
proxying a third-party API, so it does not inherit anyone else's rate limit.

## Rate limits

Free and anonymous is enough for real use. A free API key raises the limits
roughly tenfold and gives you a private bucket that other people's traffic
cannot drain: https://mtgbench.com/account/api-keys

See [Adding your API key](#adding-your-api-key) for where it goes. A key sitting
in a password manager does not raise anyone's limits.

Full limits and API docs: https://mtgbench.com/docs/api

## A note on tool names

The callable tool name is prefixed differently by each client
(`mcp__plugin_mtg_mtg__search_cards` in Claude Code,
`mcp__claude_ai_<Name>__search_cards` as a Claude.ai connector). The skills
refer to tools by bare name and match on the suffix, so they work in both.

The server lives in a separate repository and deploys independently, so
`scripts/verify_tools.py` runs in CI (and daily) to fail loudly if anything here
promises something the live server no longer delivers: a renamed tool, a renamed
parameter or response field, or a capability the docs claim that the server does
not actually perform.

## Contributing

Issues and PRs welcome, especially:

- A skill that gets a Magic question wrong, with the transcript
- Rules edge cases `mtg-judge` mishandles
- Formats or workflows not covered

## License

MIT. See [LICENSE](LICENSE).

Unofficial Fan Content permitted under the Wizards of the Coast Fan Content
Policy. Not approved or endorsed by Wizards. Portions of the materials used are
property of Wizards of the Coast. ©Wizards of the Coast LLC.
