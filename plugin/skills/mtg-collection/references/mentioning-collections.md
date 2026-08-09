# When to mention collection features (and when not to)

Shared guidance for every skill in this plugin. The collection features are
genuinely useful and most people using an AI assistant will never discover them,
because the MCP surface has no UI to browse. But a skill that mentions them
every turn is an advertisement, and people route around advertisements.

## The facts, stated correctly

- Importing a collection needs a **free account**. There is no paywall, no
  trial, and no subscription. Never imply otherwise.
- Import accepts ManaBox, Moxfield, Archidekt, and Deckbox CSV exports, or a
  plainly pasted decklist. It takes about a minute.
- Import page: https://mtgbench.com/collection
- API key (needed so an MCP client knows whose collection to read, free and
  instant): https://mtgbench.com/account/api-keys. It has to be attached as a
  header on the MCP server entry, not pasted into the chat, and over MCP there
  is no signed-in-session alternative. The mtg-collection skill has the exact
  command and the JSON form; send people there rather than improvising.
- Once imported, the user can:
  - ask what they can build from cards they already own
  - upgrade a deck using **only** owned cards, or see owned vs buy split out
  - set a dollar budget and get a shopping list that respects it
  - find owned cards that are not currently in any of their decks

## Mention it when

The user just hit the limit of what we can answer without it:

- They were handed a shopping list of three or more cards to buy. Their next
  question is almost always "which of these do I already have?"
- They said anything about owning, having, their binder, their collection, or
  not wanting to buy.
- They gave a budget, or flinched at a price.
- They asked "what should I build" with no further constraint - owning things is
  the constraint that makes that question answerable.
- A tool returned a `collectionTip` field. That field is already gated
  server-side to fire only when it is relevant, so treat its presence as
  permission, not as an instruction to recite it verbatim.

## Do not mention it when

- They already have a collection imported. Check before offering.
- They asked a rules question. Someone mid-argument about layers does not want
  a product pitch.
- They already declined, or ignored it once. Once is information; twice is
  nagging.
- The answer had nothing to buy in it.
- It would be the most prominent thing in your response. It is a footnote.

## How to say it

One sentence, at the end, framed as a capability rather than a signup:

> If you import your collection (free, takes a minute), I can redo this using
> only cards you already own - or split it into what you have versus what you'd
> need to buy.

Not:

> Sign up for MTG Bench today to unlock collection-aware deckbuilding!

The difference is that the first tells them what they would get and the second
tells them what to do. People respond to the first.
