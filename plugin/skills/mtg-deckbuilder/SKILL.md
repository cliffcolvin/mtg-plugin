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
- **Every card is real.** Run the finished list through `resolve_card_names`
  before it reaches the reader, not after. Any `not_found` gets removed and
  replaced, never quietly left in. This is the one check that costs a single
  batched call and prevents the failure this whole plugin exists for.
- **Color identity holds.** Every card's identity must fit inside the
  commander's. Identity counts mana symbols in rules text, not just the mana
  cost, so a card can be colorless and still be off-limits: Azorius Signet
  costs {2} and has a white-blue identity. Step 4 is how you check it.
- **Nothing is banned.** `check_deck_legality` covers bans, deck size, copy
  limits, and, when you pass `commander`, color identity. Do not answer from
  memory.

For a format other than Commander, read the `mtg://formats/{format}` resource
before applying any of this. It gives that format's real deck size, whether it
is singleton, and whether it restricts color identity at all, rather than you
assuming Commander's numbers hold.

## Procedure

### 1. Settle the commander and the plan

If they named a commander, `get_card` it and read the actual text. If they gave
a theme or colors instead, use `search_cards` or `semantic_card_search` to find
candidates and offer two or three with a sentence each on how they play.

State the plan in one sentence before building: what the deck is trying to do,
and how it wins. Everything downstream gets measured against that sentence.

### 2. Ground it in what people actually play

`commander_staples` on the commander. This is EDHREC's aggregate across 2,631
commanders, not recall.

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

### 4. Check the curve, and the color identity

`deck_stats` gives the mana curve, color pips against sources, functional
buckets, and opening-hand probabilities. Look at it before presenting, not
after. A curve that peaks at five with eight ramp pieces is a deck that loses
to itself.

**Pass both `format` (set to `commander`) and `commander` on this call, even if
you only came for the curve.** Both are required: the server discards
`commander` unless the format is Commander, so sending the commander alone
returns no identity data at all. With both set, the response's
`identity.offIdentityCards` names every card in the list whose color identity
falls outside the commander's; the field is absent when there are none. That is
the color-identity check. Anything it names gets cut and replaced before you
present, no argument.

The absence of that field is what "clean" looks like, so a call that forgot
`format` is indistinguishable from a deck that passed. If you did not send both
arguments, you did not run this check.

Two tools answer this, and only these two, so do not substitute anything else:

- `check_deck_legality` with `commander` set reports every off-identity card as
  a legality **violation**, alongside bans, deck size, and copy limits. Pass
  `commander` or it cannot run the check, and it will say so in its notes rather
  than pretend the deck is clean. Prefer this when you want one verdict.
  One exception to read for: if the commander has Partner, Friends forever,
  Choose a Background, or Doctor's companion, the deck has two commanders and
  the tool was only told one, so it downgrades identity misses to **notes** and
  still returns `legal: true`. Read the notes on those decks; a clean `legal`
  flag is not an identity pass there.
- `deck_stats` with `format: "commander"` and `commander` set returns
  `identity.offIdentityCards`, the same finding as structured data. Prefer this
  when you are already calling `deck_stats` for the curve.
- `find_combos` and `upgrade_deck` filter *their own suggestions* to the
  commander's identity when you pass `format` and `commander`. That keeps new
  cards clean; it says nothing about the cards already in the list.
- `get_card` returns a card's `colors`, which is not its color identity.
  Azorius Signet reports no colors and is still a white-blue card.

And do not fall back to reading the list yourself. Colorless-looking cards with
colored activated abilities (signets, talismans), lands with colored abilities,
and cards with off-color reminder text are exactly the ones a human eye skips,
and they are why this check is mechanical.

### 5. Check for accidental combos and the bracket

`find_combos` surfaces two-card infinites you did not intend. `rate_deck` gives
the WotC bracket with its evidence. If the player told you what table this is
for, say whether the deck matches it, and name the specific cards moving it up.

### 6. Verify, then present

Three checks on the final list, in this order, before any of it is shown:

1. `resolve_card_names` on every card you are about to name. Any `not_found`
   is a card you invented; remove it and fill the slot.
2. `check_deck_legality` for bans, deck size, and copy limits.
3. `deck_stats` again, with both `format` and `commander`, if the list changed
   since step 4, and confirm `identity.offIdentityCards` is still absent.

Fix everything they flag, then present. A list that goes out unverified is the
one failure mode this skill cannot recover from, because the reader has no way
to tell a real card from a plausible one.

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
