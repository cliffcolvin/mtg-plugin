---
name: mtg-precon-upgrade
description: Turns a Commander preconstructed deck into a stronger deck with a small number of targeted swaps. Use when someone names a precon, says they just bought a Commander deck, or asks what to change in a preconstructed list to make it better.
license: MIT
---

# Upgrading a precon

This is the most common question a new Commander player has, and the standard
answer they get - a 40-card overhaul costing $300 - is the wrong one. Someone
who just bought a $45 box wants ten swaps that make it noticeably better next
week.

These tools come from the MTG MCP server; match on the tool name suffix.

## What precons are actually bad at

Precons are deliberately built to a price and a power level. They fail in
predictable, structural ways, and the highest-value swaps almost always fix
these rather than adding a splashy card:

1. **Mana.** Too many taplands, not enough ramp, sometimes a land count set for
   a different curve. Fixing mana is the cheapest real upgrade in Magic.
2. **Card draw.** Precons are chronically short of repeatable draw.
3. **Filler.** Every precon has 8-12 cards that are in the box for the theme and
   do nothing for the plan. These are the cuts; they are nearly free to remove.
4. **Curve.** Usually two or three cards too expensive at the top.

Work in that order. It produces a bigger improvement per dollar than any list of
"best cards in these colors".

## Procedure

1. **Get the actual list.** Ask them to paste it if you do not have it. Do not
   work from a remembered decklist of a product; contents vary and memory is
   unreliable. `resolve_card_names` on whatever they paste.

2. **Diagnose with `deck_stats`.** Land count, ramp count, draw count, curve.
   The diagnosis drives the swaps.

3. **Set a budget before suggesting anything.** Ask if they have not said. The
   default assumption should be small: $30-50, ten to twelve swaps.

4. **Run `upgrade_deck` in both of its phases.** This tool is two calls, not
   one, and stopping after the first is how a precon upgrade comes back as
   generic good-cards-in-these-colors.

   **Phase one:** call it with the format, the commander, the list, and the
   budget, but *without* `strategy`. It returns `phase: "analysis"` plus a
   `strategyPrompt` and no recommendations. That is not a failure; it is the
   tool asking you to commit to what the deck does.

   **Write the strategy sentence.** Two to four sentences, derived from the
   list and the `deck_stats` diagnosis you already have, never from the
   product's marketing: what the deck is trying to do, the synergy axis it is
   built around (a creature type, counters, graveyard, spells, tokens), and how
   it actually wins. A precon usually has one obvious axis and a lot of cards
   that ignore it; naming the axis is what makes the cuts defensible.

   > Example: "Goblin tribal aggro. It floods the board with cheap Goblin
   > tokens and converts them into damage through anthem effects and sacrifice
   > payoffs. It wins by attacking wide on turns five to seven, with reach from
   > damage triggers when the board stalls."

   **Phase two:** call `upgrade_deck` again with exactly the same arguments
   plus that text as `strategy`. Now you get the priced adds and the cuts. The
   cuts are theme-alignment judgments measured against the sentence you wrote,
   so a lazy sentence produces lazy cuts.

   Then cross-check with `commander_staples` filtered by synergy, for cards
   that belong specifically to this commander rather than to its colors.

5. **Stage it.** Present as tiers so they can stop anywhere:
   - **First ten dollars** - the two or three cheap cards with the biggest effect
     (usually mana and draw).
   - **First fifty** - the rest of the structural fixes.
   - **Later, if they enjoy it** - the expensive upgrades, clearly marked as
     optional.

6. **Verify** with `check_deck_legality`, and re-check `rate_deck` so they know
   whether the deck has moved out of the bracket their precon started in. Run
   `resolve_card_names` over the swap list too if any name in it came from you
   rather than from a tool response: someone new to the format cannot tell an
   invented card from a real one, and they are the person about to try to buy
   it.

## Tone

The person asking is often new. Explain *why* each swap helps in a few words -
"this replaces a tapland with one that enters untapped, so your turn-three play
happens on turn three". Do not assume they know what ramp, a rock, or a wipe is;
use the word and define it in passing the first time.

Do not recommend they buy singles from a store you cannot verify prices at.
Report the prices the tools return, with the caveat that prices move.

## Output

- One paragraph: what this precon does well and where it falls over.
- The staged swap tiers, as Out → In with a price and a short reason.
- A running total per tier.
- What to play around while they learn the deck.
