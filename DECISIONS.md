# Decisions

Running log for the public MTG Bench plugin repo, newest first.

Everything in this repo ships to people who have already installed the plugin,
and it instructs an agent rather than a reader. That makes a wrong claim here
worse than a missing one: a skill that says "tool X checks this" stops the agent
from checking it any other way. Most entries below are about that failure shape.

## [check_deck_legality now checks color identity, so the skills stop asserting it does not] — 2026-08-09
**Context:** the two entries below were written against prod v0.51.1, where
`check_deck_legality` advertised a color-identity check it did not perform. Both
correctly routed the check to `deck_stats` and, to stop an agent substituting the
wrong tool, stated flatly in five places that `check_deck_legality` "does not
report color identity". The server has since implemented it: passing `commander`
makes every off-identity card a legality violation, and omitting `commander`
produces an explicit note that the check did not run rather than a silently short
violation list. Those five absolute statements were about to become false in the
other direction, which is the same failure this repo keeps having, just mirrored.
**Decision:** state both routes and what each is for, and never assert the
negative about a sibling tool again. `check_deck_legality` with `commander` for
one verdict; `deck_stats` with `format` and `commander` for the structured
`identity.offIdentityCards`. The warnings that actually earn their place stay:
pass the arguments or the check does not run, and never derive identity from
`get_card`'s `colors`.
**Alternatives considered:** leaving the negative claims until the server change
was live. Rejected because the server change and this one ship together, server
first; a window where the plugin understates the tool is harmless (it prescribes
a second check that still works), whereas leaving a false absolute in place is
the exact defect being fixed. Also rejected: dropping the `deck_stats` route now
that legality covers it. It is still the better call when a skill is already
fetching deck statistics, and one tool having the answer is not a reason to
forget the other one does.
**Consequences:** these skills now assume a server that checks identity in
`check_deck_legality`. If that is ever reverted, the `deck_stats` route in every
skill still works, which is why both are documented rather than one.

## [The deck_stats identity check needs `format` too, not just `commander`] — 2026-08-09
**Context:** the entry below routed every color-identity check to `deck_stats`
called with `commander`, and five skills were rewritten to say exactly that. The
routing is right but the instruction was incomplete: `deck_stats` discards
`commander` unless `format` is also `commander`, so `commander` on its own
produces no identity data whatsoever. Verified against prod v0.51.1 with the
same Krenko plus Azorius Signet fixture the CI check uses: with `format` the
response carries `identity.offIdentityCards: ["Azorius Signet"]`; with the
identical call minus `format` the field is absent and `colors` degrades to
"Colorless". Because absence of that field is precisely how the skills were told
to recognise a clean deck, the incomplete instruction reproduced the bug it was
written to fix, one layer down: a check that silently does not run and reports
success.
**Decision:** every site that prescribes the identity check now names both
arguments and says why both are needed, plus the reason the failure is invisible
(no data and nothing to report look identical on the wire). Applied to
mtg-deckbuilder (steps 4 and 6), mtg-budget-upgrade (step 1), mtg-rule-zero
(step 4), and mtg-judge.
**Alternatives considered:** having the CI check also assert the negative, that
`commander` without `format` returns nothing. Rejected on the same reasoning as
the entry below: the server tightening that up would be an improvement, and a
job that fails on improvements gets switched off. The positive assertion already
in `verify_tools.py` passes `format`, so it covers the path the docs now
prescribe.
**Consequences:** the identity check is two required arguments in five places, so
a future change to either one has five call sites to update. `mtg-precon-upgrade`
still calls `deck_stats` without a commander on purpose (it is diagnosing curve
and counts, not identity), which is fine but is the site most likely to be
"helpfully" given a commander later without a format.

## [Color identity is checked by deck_stats, not check_deck_legality] — 2026-08-09
**Context:** mtg-deckbuilder told the agent that `check_deck_legality` verifies
Commander color identity and added "do not eyeball it". The tool does not do
that. Probing prod (v0.51.1) with Atraxa plus Lightning Bolt returns only ban
and deck-size violations. So the skill had no color-identity check at all, and
had explicitly disabled the manual fallback: worse than saying nothing.
**Decision:** route every color-identity check to `deck_stats` called with
`commander`, whose response carries `identity.offIdentityCards` (absent when the
deck is clean). Verified against the hard case: Krenko (mono-red) plus Azorius
Signet, whose identity is white-blue via rules-text mana symbols despite a
colorless mana cost, is correctly flagged. Applied to mtg-deckbuilder,
mtg-budget-upgrade, mtg-rule-zero, and mtg-judge, each of which also now states
plainly that `check_deck_legality` does not cover identity.
**Alternatives considered:**
- `search_cards` with `colorIdentity`. Rejected: that filter matches cards whose
  identity *contains all* the given colors, so it cannot answer "is this card
  inside the commander's identity". Confirmed by probe (identity W/U returns
  Azorius Signet but not mono-white Swords to Plowshares).
- `get_card` per card. Rejected: it returns `colors`, not color identity, and
  omits the field entirely for colorless cards. Azorius Signet comes back with
  no colors at all, which is exactly the card the check needs to catch.
- Telling the agent to read the list itself. Rejected: that is the eyeball check
  the original text was right to forbid, just without a replacement.
**Consequences:** `deck_stats` must now be called with `commander` even when the
caller only wanted the curve. The claim is behaviour, not a name, so a schema
that survives a behavioural regression would leave four skills lying again; the
CI check now exercises it for real (see below). Note that the server's own
`check_deck_legality` description still advertises color identity, which is a
fix owed in the private server repo.

## [The API key is a header, and there is no session fallback] — 2026-08-09
**Context:** mtg-collection and mtg-budget-upgrade both offered "a signed-in
session" as an alternative to an API key. Over MCP that is impossible: /mcp is
mounted with CORS, Identity, and rate limiting but no session middleware, and
`httpmw.Identity` accepts only `X-API-Key` or `Authorization: Bearer`. Separately
nothing in the repo showed a user where a key goes, and a bad key does not fail
loudly: probing prod with a bogus key returns a normal session and the collection
tools answer with the same "this tool needs a free API key" message they give an
anonymous caller. So a misconfigured user and an unconfigured user are
indistinguishable from the error text.
**Decision:** remove every mention of a session, and document the concrete
attachment in all three places a user might hit it (both READMEs and the
mtg-collection skill): the `claude mcp add --transport http ... --header
"X-API-Key: ..."` form and the equivalent JSON `headers` block. Document the
silent-degradation trap alongside it, and tell the skill to name both branches
(no key yet, versus key not reaching the server) rather than reporting an empty
collection.
**Alternatives considered:** putting `"headers": {"X-API-Key": "${VAR:-}"}` into
the shipped `plugin/.mcp.json` so the key could come from an environment
variable. Rejected for now: that file is executable config for everyone who has
the plugin installed, and it is not confirmed that plugin-bundled `.mcp.json`
resolves variable defaults the same way a project one does. A wrong guess there
breaks the MCP server for every installed user to save them one command. Left
byte-identical and documented instead; worth revisiting once the expansion
behaviour is confirmed.
**Consequences:** the plugin's bundled MCP server is still anonymous-only, so
anyone wanting collection tools adds a second, keyed server entry or edits their
own config. That is a real wart, and the reason to revisit the `.mcp.json`
question rather than close it.

## [verify_tools.py checks schema names and one behaviour, not just tool names] — 2026-08-09
**Context:** the check walked backticked snake_case tokens in `plugin/**.md` and
asserted each was a live tool name, with a `NOT_TOOLS` denylist for everything
else. Two holes. First, most denylist entries could never match its regex at all
(camelCase and single-word tokens have no underscore), so parameters and response
fields were not skipped deliberately, they were invisible, and the list bought
silence rather than safety. Second, and worse given the color-identity bug: names
can all be correct while the capability behind them is not, which is precisely
how the false claim survived.
**Decision:** keep the shape of the script and extend it. Collect tool names plus
every input and output schema property from `tools/list`, widen the token regex
to camelCase and to dotted paths (`identity.offIdentityCards` is checked segment
by segment), scan the repo-root README as well as `plugin/`, and replace the
denylist with a three-item `NOT_SERVER_CONTRACT` set that carries a reason per
entry. Then add one live behavioural assertion: call `deck_stats` for a mono-red
commander holding Azorius Signet and fail if `identity.offIdentityCards` does not
name it.
**Alternatives considered:** asserting the negative too, that
`check_deck_legality` still does *not* report color identity. Rejected: the
server adding that check would be an improvement, and a CI job that fails on
improvements gets ignored.
**Consequences:** CI now makes one tool call per run in addition to `tools/list`,
and the fixture depends on two card names staying in the index (Azorius Signet,
Mountain) and on Krenko, Mob Boss staying a legal commander. All four new failure
paths were mutation-tested by reintroducing each bug and confirming a non-zero
exit. Adding a doc that quotes a new response field now requires that field to
really exist, which is the intended cost.
