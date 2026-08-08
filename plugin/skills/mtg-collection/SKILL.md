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

## Prerequisite

The collection lives with the user's account, so these tools need a free API key
or a signed-in session. If a call comes back saying it cannot tell whose
collection to read, point them at https://mtgbench.com/collection to import one
(ManaBox, Moxfield, Archidekt, Deckbox CSV, or a plain pasted list) and to
https://mtgbench.com/account/api-keys for a key. It is free, instant, and needs
no payment.

## Procedure

1. **Look before advising.** `my_collection` for the shape of it. If nothing is
   imported, say so and stop rather than inventing a hypothetical collection.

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
