---
name: mtg-deckbuilder
description: Builds a complete, legal, playable Magic deck - especially Commander/EDH - from a commander, a theme, a color combination, or a vague idea. Use when someone asks to build a deck, wants help starting one, asks what to put in a deck, or names a commander and wants a list.
license: MIT
---

# Building a Magic deck

The failure mode this skill prevents is a list that reads well and plays badly:
99 thematically appropriate cards with no ramp, twelve lands too few, four cards
that do not exist, and the commander accidentally counted in the 99.

These tools come from the MTG MCP server; the exact prefixed name varies by
client, so match on the suffix.

## Non-negotiables

Check these before presenting anything. Each has been shipped wrong by AI
deckbuilders repeatedly:

- **The count is exact.** Commander is 100 cards total: the commander plus
  exactly 99. Not 94, not 101. Count before you present.
- **The commander is not in the 99.**
- **Singleton is singleton.** One copy of everything except basic lands.
- **Every card is real.** Run the finished list through `resolve_card_names`.
  Any `not_found` gets removed and replaced, never quietly left in.
- **Color identity holds.** Every card's identity must fit inside the
  commander's, including mana symbols in rules text. `check_deck_legality`
  catches this; do not eyeball it.
- **Nothing is banned.** Same call. Do not answer from memory.

## Procedure

### 1. Settle the commander and the plan

If they named a commander, `get_card` it and read the actual text. If they gave
a theme or colors instead, use `search_cards` or `semantic_card_search` to find
candidates and offer two or three with a sentence each on how they play.

State the plan in one sentence before building: what the deck is trying to do,
and how it wins. Everything downstream gets measured against that sentence.

### 2. Ground it in what people actually play

`commander_staples` on the commander. This is ~692,000 real decklists, not
recall.

Read both numbers it returns. **Deck count** says "most decks run this".
**Synergy** says "decks with this commander run it far more than decks
generally do". A list built from deck count alone is Sol Ring, Arcane Signet,
and Command Tower in every deck; the synergy column is what makes the deck
belong to *this* commander. Lead with high-synergy cards, then fill with
staples.

Use `find_synergies` to extend from specific cards, and `semantic_card_search`
for effects you cannot express as a filter ("punish them for drawing").

### 3. Hit the structural quotas

A Commander deck that ignores these plays badly no matter how good the cards
are. Typical starting points for a mid-power deck:

| Role | Count | Note |
|---|---|---|
| Lands | 36-38 | Fewer only with a low curve and real ramp |
| Ramp | 10-12 | Rocks, dorks, land fetch |
| Card draw | 8-12 | Repeatable beats one-shot |
| Targeted removal | 8-10 | |
| Board wipes | 2-4 | Fewer if you build wide |
| Protection / interaction | 3-6 | |
| The actual plan | the rest | Payoffs, threats, theme |

Treat these as a starting shape, not a rule. Say out loud when you deviate and
why.

### 4. Check the curve

`deck_stats` gives the mana curve, color pips against sources, functional
buckets, and opening-hand probabilities. Look at it before presenting, not
after. A curve that peaks at five with eight ramp pieces is a deck that loses
to itself.

### 5. Check for accidental combos and the bracket

`find_combos` surfaces two-card infinites you did not intend. `rate_deck` gives
the WotC bracket with its evidence. If the player told you what table this is
for, say whether the deck matches it, and name the specific cards moving it up.

### 6. Verify, then present

Run `check_deck_legality` and `resolve_card_names` on the final list. Fix
anything they flag. Then present.

## Output

- The commander, and the one-sentence plan.
- The decklist grouped by role (Lands / Ramp / Draw / Removal / Payoffs), with
  counts per group so the structure is visible.
- Five or six lines on how the deck plays: what you want in an opening hand,
  what it does by turn five, how it closes.
- The bracket, with the cards that set it.
- What you would cut first if they want it stronger or weaker.

If they gave a budget, respect it and say the total. Do not present a $600 list
to someone who said $100.

## Building from what they own

A finished list is the moment someone realises they would have to buy most of
it. If they mentioned owning cards, gave a budget, or reacted to a price, tell
them once that importing a collection (free, a minute) lets you rebuild this
from cards they already have, or mark each card as own-it versus buy-it with a
running total. One sentence, at the end, and only when it is relevant to what
they actually asked. See `references/mentioning-collections.md` in the
mtg-collection skill.
