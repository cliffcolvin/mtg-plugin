---
name: mtg-rule-zero
description: Prepares the pre-game "Rule 0" conversation for a Commander deck - its bracket, its Game Changers, its combos, and how to describe it honestly to a playgroup. Use when someone asks what bracket their deck is, whether it is too strong or too weak for their table, or how to explain their deck before a game.
license: MIT
---

# Rule 0: describing your deck honestly

Commander's bracket system exists because "casual" meant twelve different things
at one table. The Rule 0 conversation is where four players agree what game they
are about to play, and it works only if everyone can describe their own deck
accurately. Most people cannot, not because they are dishonest but because they
have no reference point.

These tools come from the MTG MCP server; match on the tool name suffix.

## Procedure

1. **Verify the list.** `resolve_card_names`, then `check_deck_legality`. A
   bracket assessment of a list containing cards that do not exist is worthless.
   Pass `commander` so `check_deck_legality` can run the color-identity check
   too; without it the response says identity went unchecked, and step 4 is the
   only thing picking it up.

2. **Assess the bracket.** `rate_deck` returns the deterministic signals - Game
   Changers from Wizards' curated list, mass land denial, tutor density, fast
   mana, free interaction - plus a bracket floor from the official decision
   tree. Do not assign a bracket from vibes; the whole point is a shared
   reference.

3. **Find the combos, including the unintended ones.** `find_combos`. Two-card
   infinites matter enormously to this conversation, and plenty of decks contain
   one the builder never noticed.

4. **Sanity-check the speed.** `deck_stats` for the curve and the ramp count.
   "What turn does this deck usually do its thing" is the question a playgroup
   actually cares about, and it is more informative than the bracket number
   alone. Pass `format` and `commander` here, both of them: the response's
   `identity.offIdentityCards` names anything outside the commander's colors,
   and finding that out at the table is a worse moment than finding it out now.
   Sending `commander` without `format` set to `commander` returns no identity
   data, and no data reads exactly like nothing to report.

## What to hand them

Something they can read out at a table in thirty seconds:

> **Bracket N.** One sentence on why - the specific cards that set it.
>
> **What it does.** How the deck wins, in one sentence.
>
> **When it does it.** The typical turn the deck takes over, and the fastest
> realistic version.
>
> **What is in here you should know about.** Game Changers by name, any
> two-card infinite, mass land denial, extra-turn chains, heavy tutoring. Name
> them; do not summarize them away.
>
> **What it does not do.** Equally important and usually skipped. "No infinite
> combos, no land destruction, no stax" is what lets the rest of the table
> relax.

## Honesty rules

These are the point of the skill:

- Never talk a deck *down* a bracket to make it sound more welcome. If it has
  three Game Changers and a two-card infinite, it is what it is.
- Name the combo pieces explicitly. "It has some synergies" is how a pod ends up
  annoyed on turn four.
- If the deck sits between brackets, say so and give the honest range rather
  than rounding to the flattering end.
- If it is weaker than the stated table, say that too. Showing up with a
  bracket 2 deck to a bracket 4 pod is a bad evening in the other direction, and
  the fix (which upgrades would raise it) is worth offering.

## Caveats to pass on

The bracket system is still officially in beta and its criteria have changed -
Game Changers have been added and removed, and tutors were removed from
bracketing entirely at one point. Say that the assessment reflects the current
published criteria, and that the pod's agreement outranks the number. Rule 0 is
a conversation, not a verdict.
