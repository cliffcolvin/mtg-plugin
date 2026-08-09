# Magic: The Gathering plugin

Six skills plus the MTG Bench MCP server, in one install. Free, no account
required for most of it, no paywall anywhere.

## Install

```
/plugin marketplace add cliffcolvin/mtg-plugin
/plugin install mtg@mtgbench
```

That wires up both the skills and the remote MCP server at
`https://mtgbench.com/mcp`.

## Or just the MCP server

If you only want the tools, without the skills:

```bash
claude mcp add --transport http mtg https://mtgbench.com/mcp
```

For Claude.ai: Settings → Connectors → Add custom connector →
`https://mtgbench.com/mcp`.

## Adding your API key

Anonymous works for everything except the three collection tools
(`my_collection`, `what_can_i_build`, `search_my_collection`), which need to
know whose collection to read. Over MCP the only credential the server accepts
is a header, so the key goes on the server entry, not into a prompt:

```bash
claude mcp add --transport http mtg https://mtgbench.com/mcp \
  --header "X-API-Key: YOUR_KEY_HERE"
```

For any client configured with a JSON `mcpServers` block:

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

`Authorization: Bearer YOUR_KEY_HERE` is accepted as an alternative, for clients
that only expose that field. Keys: https://mtgbench.com/account/api-keys

There is no browser-session fallback. Signing in at mtgbench.com does nothing
for an MCP client, and a client that cannot attach a header cannot use the
collection tools at all.

Note that the server bundled with the plugin is deliberately anonymous and
carries no key, so the entry above is a second, separate server. If your client
ends up listing the tools twice, the keyed one is the one that can see your
collection.

Worth knowing before you debug this: a key that is wrong, expired, or never
actually attached does **not** produce an auth error. The request is simply
treated as anonymous, and the collection tools answer "this tool needs a free
API key" (the same thing they say when you send no key). If you are sure you
have a key and still see that message, the header is the thing to check.

## What the skills do

| Skill | Use it when |
|---|---|
| `mtg-judge` | A rules or interaction question. Answers cite the Comprehensive Rules and official rulings, never recall. |
| `mtg-deckbuilder` | Building a deck from a commander, a theme, or an idea. Enforces the count, the singleton rule, color identity, and the structural quotas. |
| `mtg-budget-upgrade` | Improving a list within a budget, optionally using only cards you own. |
| `mtg-collection` | "What can I build with what I have." Needs a collection imported at mtgbench.com. |
| `mtg-precon-upgrade` | Turning a preconstructed deck into a better one with ten swaps, not forty. |
| `mtg-rule-zero` | Describing your deck honestly before a game: bracket, Game Changers, combos. |

## Why the tools rather than recall

A model asked about Magic invents cards that do not exist, invents rulings, and
recalls ban lists from a training snapshot. Bans changed four times in 2026
alone. Every tool here is backed by an indexed corpus:

- ~39,000 cards with oracle text, legalities, and printings
- 20,572 cards carrying official Wizards rulings
- The Comprehensive Rules and glossary, semantically searchable
- 99,484 combos from Commander Spellbook
- ~692,000 commander-card pairings across 2,631 commanders
- Current prices

`resolve_card_names` is the one to call reflexively: it verifies a whole
decklist's worth of card names in a single batched call, so an invented card
gets caught before it reaches the user.

## Rate limits

Free and anonymous works for real use. A free API key raises the limits roughly
tenfold and gives you a private bucket that other people's traffic cannot drain:
https://mtgbench.com/account/api-keys

Attach it as described in [Adding your API key](#adding-your-api-key); a key
that is not on the request buys you nothing.

Full limits: https://mtgbench.com/docs/api

## Note on tool names

The callable tool name is prefixed differently by each client
(`mcp__plugin_mtg_mtg__search_cards` in Claude Code,
`mcp__claude_ai_<Name>__search_cards` as a Claude.ai connector). The skills
refer to tools by bare name and match on the suffix, so they work in both.

MIT licensed. Unofficial Fan Content permitted under the Wizards of the Coast
Fan Content Policy. Not approved or endorsed by Wizards.
