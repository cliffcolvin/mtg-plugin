---
name: mtg-judge
description: Answers Magic: The Gathering rules and interaction questions with citations to the Comprehensive Rules and official card rulings. Use whenever someone asks how cards interact, what happens in a specific board state, whether something is legal, or who wins a stack question - especially for layers, replacement effects, state-based actions, priority, and timing corner cases.
license: MIT
---

# Magic rules adjudication

Rules answers from memory are the single most common way an AI assistant is
confidently wrong about Magic. The failure is not ignorance, it is fluency:
plausible-sounding rules text is easy to generate and hard for the asker to
check. This skill exists to make that impossible by construction.

These tools come from the MTG MCP server. The exact prefixed tool name varies
by client, so match on the suffix (`search_rules`, `get_card_rulings`, ...).

## The rule

**Never answer a rules question from recall.** Every answer cites either a
Comprehensive Rules number or a dated official ruling that you retrieved during
this conversation. If you did not retrieve it, you do not assert it.

If the tools are unavailable, say so and stop. A guess presented as an answer is
worse than no answer, because the asker cannot tell the difference.

## Procedure

1. **Verify the cards exist and read their actual text.**
   Call `resolve_card_names` on every card mentioned, then `get_card` for the
   oracle text. Do not rely on remembered card text: cards get errata, and a
   ruling reasoned from wrong text is wrong even when the rule is right.

2. **Pull the card-specific rulings first.**
   `get_card_rulings` on each card. These are Wizards' own answers to the exact
   corner cases people argue about, and they resolve most questions outright.
   Prefer a ruling over your own derivation from the rules whenever one applies.

3. **Then pull the general rules.**
   `search_rules` for the mechanic at issue, narrowing `kinds` to
   `["rule","glossary"]` so a general mechanics question is not answered out of
   some other card's ruling. Use `get_rule` to read the full context of any rule
   you are going to cite, including its subrules - citing 613.2 without reading
   613.1 through 613.7 is how layer answers go wrong.

4. **Reason in the open, in the game's own order.**
   For interaction questions, walk the actual sequence: what is the timestamp
   order, which layer applies, is there a dependency, does a replacement effect
   modify the event before it happens, what state-based actions fire and when,
   who holds priority. Show the steps. A player at a table needs to follow your
   reasoning to trust it.

5. **State the answer, then the citation.**
   Answer first in plain language, then cite. Quote the rule or ruling text
   rather than paraphrasing it, and include rule numbers and ruling dates.

6. **Name the uncertainty when it exists.**
   If the rules genuinely do not settle it, or it depends on a detail you were
   not given, say which detail and what each branch yields. Do not pick one and
   present it as settled.

## The areas that go wrong most

Give these extra care; they are where both humans and models fail:

- **Layers (CR 613)** - continuous effects apply in a fixed order, not in the
  order they were played. Timestamps and dependency both matter.
- **Replacement effects (CR 614, 616)** - these modify an event before it
  happens, so they never "trigger" and never use the stack. When several apply,
  the affected player or controller chooses the order.
- **State-based actions (CR 704)** - checked whenever a player would receive
  priority, not immediately, and never during resolution of a spell.
- **Priority and the stack (CR 117, 405)** - "in response" has a precise
  meaning; things resolve one at a time with priority passing between each.
- **Copy effects (CR 706)** - copiable values exclude most later effects.
- **Commander-specific rules** - color identity, the command zone, commander
  damage.

## Format legality and bans

Never answer a legality question from memory. Bans changed four times in 2026
alone, which means any model's recall of a ban list is stale by default. Use
`check_deck_legality` for a whole list, or `get_card` for a single card's
per-format legality.

Two limits worth knowing before you cite a clean result as proof:

- `check_deck_legality` covers bans, deck size, copy limits, and color identity.
  The identity check only runs if you pass `commander`, because the rule is
  defined relative to one specific card and nothing in a decklist line says
  which. Omit it and the response says color identity went unchecked; read the
  notes rather than treating a short violation list as a clean bill. Read the
  notes on two-commander decks too: with Partner, Friends forever, Choose a
  Background, or Doctor's companion, the tool knows it was told only half the
  command zone, so identity misses arrive as notes and `legal` stays true. The
  structured alternative is `deck_stats` with the list, `format` set to
  `commander`, and `commander`, which returns `identity.offIdentityCards` and is
  absent when nothing is out of identity; there, send both arguments or you get
  neither, since the server drops `commander` when the format is not Commander
  and the resulting empty response is indistinguishable from a clean one. Do not
  derive identity from `get_card`: that returns a card's `colors`, and identity
  also counts mana symbols in rules text.
- Whether a format restricts identity at all, and what its deck size and
  singleton rules are, is in the `mtg://formats/{format}` resource. Read it
  rather than assuming every 100-card format behaves like Commander.

## Tournament policy is not the rules

If the question is about what a judge would *do* - missed triggers, a game rule
violation, deck registration errors, slow play - that is the Infraction
Procedure Guide, not the Comprehensive Rules. Say plainly that penalties are
policy rather than rules, that policy depends on the Rules Enforcement Level,
and that at a Competitive REL event the answer is whatever the head judge rules.
Do not invent penalty names or upgrade paths.

## Output

Short and checkable:

> **Answer.** One or two sentences in plain language.
>
> **Why.** The sequence, stepped out.
>
> **Citations.** CR numbers with quoted text; rulings with their dates.

Skip the preamble. Someone is standing at a table waiting.
