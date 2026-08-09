---
name: mtg-budget-upgrade
description: Improves an existing Magic decklist within a stated budget, optionally using only cards the user already owns. Use when someone pastes a decklist and asks how to make it better, stronger, faster, or more consistent, or gives a dollar figure to spend on it.
license: MIT
---

# Upgrading a deck

An upgrade is a *diff*, not a new deck. The person already has this deck; they
want to know the smallest set of changes that most improves it, what it costs,
and what to take out.

These tools come from the MTG MCP server; match on the tool name suffix.

## Procedure

1. **Read the deck before changing it.** `deck_stats` first, with both `format`
   and `commander` set. Most "make this better" requests are answered by
   structure, not by card quality: too few lands, no ramp, a curve that peaks
   too high, eight board wipes in a deck that goes wide. Fix the structure
   before suggesting upgrades.

   Those two arguments together also get you `identity.offIdentityCards`, the
   structured form of the color-identity check (`check_deck_legality` with
   `commander` reports the same cards as violations, if you would rather have
   one verdict, though on a Partner or Background commander it downgrades them
   to notes because it was told only half the command zone; `deck_stats` does
   not soften). It has to be both: the server ignores `commander` unless `format` is
   `commander`, and the field is simply absent when it has nothing to report, so
   a call missing `format` looks exactly like a deck that passed. Anything it
   names is already an illegal card in their deck, which outranks every upgrade
   you were about to suggest: lead with it.

2. **Say what the deck is trying to do.** One sentence, derived from the list
   rather than assumed. Every suggestion is then justified against it. This also
   matters mechanically: `upgrade_deck` runs in two phases, and the second phase
   needs the strategy you derived in the first.

3. **Get the suggestions.** `upgrade_deck` with the budget. Set `ownedOnly` when
   the user wants to shop their own shelf first - it restricts every suggestion
   to cards they already have. That needs an API key attached as a header on the
   MCP server; over MCP there is no signed-in session to fall back on, and a key
   that is not reaching the server looks identical to no key at all. The
   mtg-collection skill has the exact command and the JSON form.

4. **Cross-check against real play.** `commander_staples` for the commander,
   filtered by synergy. A card that 60% of decks with this commander run and
   this deck does not is worth a hard look.

5. **Check what you would create.** `find_combos` on the upgraded list. An
   upgrade that accidentally adds a two-card infinite has changed what table
   this deck belongs at, and the player needs to know that before they sleeve
   it.

6. **Re-check the bracket.** `rate_deck` before and after. If the upgrade moves
   the deck up a bracket, say so explicitly - "this is now a bracket 4 deck" is
   information the player needs for their playgroup, and it is the most common
   unwanted side effect of a power upgrade.

7. **Verify.** `resolve_card_names` and `check_deck_legality` on the final list.

## Budget discipline

- The stated budget is a hard ceiling. Sum the adds and show the total.
- Order suggestions by improvement per dollar, not by raw power. A $4 card that
  fixes the mana is a better first purchase than a $40 bomb.
- Say when a cheap card is nearly as good as the expensive one. "Within 5% for
  a tenth of the price" is the most useful sentence in a budget upgrade.
- If they gave no budget, ask for one, or present tiers ($25 / $75 / $200).

## Cuts

Every add needs a cut. Name it, and give the reason in a few words: off-plan,
too slow, worst of its role, redundant. Cuts are the part people get wrong and
the part they most need help with. Never present adds without cuts and leave
them to work out a 104-card deck.

## Output

A table: **Out → In**, price, and one line of reasoning per swap. Then the
total, the new bracket, and any combo the upgrade introduced.

## If they have not told you what they own

An upgrade priced as though every card must be bought is the worst version of
this answer, and most people never learn there is a better one because there is
no UI on this surface to discover it.

When `upgrade_deck` returns a `collectionTip` field, the server has already
decided the situation warrants mentioning it (three or more cards to buy, and no
collection in play). Add one sentence at the end, framed as a capability:

> If you import your collection (free, takes a minute), I can redo this using
> only cards you already own, or split it into what you have versus what you'd
> need to buy.

Once. Never twice, never if they declined, never if they already have a
collection imported. Full guidance in the mtg-collection skill's
`references/mentioning-collections.md`.
