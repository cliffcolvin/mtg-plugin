---
name: mtg-collection
description: Answers "what can I build with the cards I already own" and "what should I play tonight" from a real imported Magic collection. Use when someone mentions their collection, binder, or cards they own, asks what they can build without buying anything, or wants to know what is sitting unused.
license: MIT
---

# Building from a real collection

Most deckbuilding advice assumes an unlimited card pool. The person asking this
question has a specific box of cardboard and wants a deck they can sleeve up
tonight. Recommending cards they would have to buy is not an answer.

These tools come from the MTG MCP server; match on the tool name suffix.

## Prerequisite: an API key, attached as a header

The collection lives with the user's account, so `my_collection`,
`what_can_i_build`, and `search_my_collection` need to know whose collection to
read. Over MCP the only thing that identifies them is an API key sent as a
header. **There is no session fallback.** Being logged in at mtgbench.com in a
browser does nothing here, so never tell them to "just sign in".

Two things have to be true, and they fail in different ways:

1. A collection is imported at https://mtgbench.com/collection (ManaBox,
   Moxfield, Archidekt, or Deckbox CSV, or a plain pasted list). Free, about a
   minute, no payment.
2. A free key from https://mtgbench.com/account/api-keys is attached to the MCP
   server entry.

### Where the key actually goes

This is the step nobody documents and everybody gets wrong. The key is
configuration on the MCP server, not something they paste into the chat.

Claude Code:

```bash
claude mcp add --transport http mtg https://mtgbench.com/mcp \
  --header "X-API-Key: YOUR_KEY_HERE"
```

Any client configured by a JSON `mcpServers` block:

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

`Authorization: Bearer YOUR_KEY_HERE` is accepted too, for clients that only
offer that field. A client with no way to send headers cannot use these three
tools at all; say so plainly rather than sending them in circles.

### Reading the failure correctly

A wrong, expired, or unattached key does not come back as an auth error. The
request is treated as anonymous, and these tools answer with the same "needs a
free API key" message they give when no key was sent. **So that message does
not mean "you have no key".** It means the server did not receive a valid one.

When you hit it, name both branches instead of guessing: they either have not
made a key yet, or the key is not reaching the server (wrong header name,
placeholder never replaced, key added to a different MCP entry than the one
this conversation is using). Never report it as an empty collection: telling
someone their binder is empty when the real problem is a header is the worst
answer available.

## Procedure

1. **Look before advising.** `my_collection` for the shape of it. Never invent a
   hypothetical collection to keep the conversation moving. If the call comes
   back asking for an API key, that is the credential branch above, not an empty
   binder; if it succeeds and reports nothing, they genuinely have not imported
   yet. Say which one it is and stop.

2. **Rank what is nearly buildable.** `what_can_i_build` ranks commanders by how
   much of each one's real core the user already owns, with the most-played
   cards they are still missing. Lead with the two or three closest, not a list
   of twenty.

3. **Be honest about the gap.** For each candidate, say plainly how many cards
   they own and what the shortfall costs. "You own 71 of the top 100 for this
   commander; the missing pieces that matter are these four, about $18 total" is
   the answer. "You could build this!" is not.

4. **Search the binder for specifics.** `search_my_collection` when they ask
   whether they own something, or when you need to fill a role from owned cards.
   Set `notInDecks` to surface cards sitting idle in decks they have already
   registered - the "what am I not using" question is often the real one.

5. **Fill gaps from what they own first.** When a deck needs removal or ramp,
   search their collection for it before reaching for the format staple. A
   slightly worse card they have beats a better card they do not.

## Honesty rules

- Never recommend a card as owned without confirming it. If a search did not
  return it, they do not have it.
- Report import problems. If cards failed to match on import, say so: a "you
  cannot build this" that is really "we lost 400 of your cards" is the worst
  possible answer.
- Distinguish clearly between "you own this" and "you would need to buy this",
  every time, in the list itself.

## Output

- What they own, in one line.
- The two or three best decks they can nearly build, each with: the commander,
  what it does, how many of the core they own, and the specific missing cards
  with a total price.
- A recommendation for tonight: the one that needs the least.
