# Upper Karazhan Halls card fix round 2: review (cards/ukh-fix1, 5c7db1003 on ffe6a4546), 2026-11-29

**Verdict: GO** after the changes below. They are made in `uk_cards.py` and the cards are regenerated: `--check` is up to date,
`trt lint-cards` passes the 27 uk cards clean, and `trt play <dir> --dry` returns rc 0 on all 27. Release: `dist\trt-0.2.1-848545dc1-b36bf6d4f5`.
The regeneration changes 8 cards: uk-anomalus, -zone, -bands, uk-kruul, uk-echo-ire, uk-gnarlmoon-intermission, uk-council-pieces and
uk-council-rook-dead. All 8 were red in round 2, and the 16 green cards come out byte-identical.

Read against:
- the module at fix/ukh-portal e86532cc0 (`bk`, `bg`, `be`, `ba`, `bu`, `sp`) and the rows package;
- the spell rows in `sql/base/tw_world_spell_template.sql` and the SHEET;
- the w2 round-2 runs `w2-20261128-203406`..`214015` and the lab’s w1 table (the port notes). On w1 the 9 shared cards
  are red on the same clauses as on w2, so the causes are on the card side or shared, which fits the reads below.

## The nine items of 5c7db1003

1. **God on the bots: right, but the reply read was loose.**
   - `.god on` takes `GetSelectedPlayer()`, which finds the player by a global guid lookup (any map). It sets only the 1 hp
     invincibility floor. No judged mechanic reads health:
     - Anomalus's picks skip only his victim and the players holding Overload, Dampening or Prison;
     - Kruul's Mark takes mana users from the threat list.
   - The setup is legal. The "is alive" premises still prove the bot was there when it mattered.
   - Flaw: the reply `Mode GOD : [ON]` names no player, and each read was open for 5 s from its own mark. Three's reply about 1.7 s later
     could therefore satisfy Two's premise. **Fixed**: each read now closes at the next bot's mark, and the last one at a new `gdz` mark.
2. **Anomalus windows from the group's mark `pt`: right.**
   - The bot stands in the instance about 9 s after `pt` and attacks at once, so Overload is due about pt+9.
   - A window that opens earlier only grows, and the forbids stay inside the C++ timers.
3. **Echo Ire and Fury: two flaws, both fixed.**
   - The x5 `when` clause can never apply, because Guardian's Ire 51109 stacks to 4 at most. It is removed.
   - The Fury step could read a false red. Three resisted shocks, or an Ire that fell between the steps, give "no Fury" without any
     C++ fault. Round 2 shows the second case: the Ire fell at 20:46:49 and the step started at 20:46:53.
   - New premises in fb..f5:
     - at least one `spell 8042 by player hit on 61958`;
     - no `aura- 61958 51109`;
     - no `aura+ 61958 51109`. An Ire that fell comes back as `aura+ x1`; lint rejects an i4..f5 forbid that crosses the step.
   - The x4 anchor with 1.5 s is right: the Fury is cast in the same SpellHit call, and the wire shows both in the same ms.
4. **Gnarlmoon owls: the `gone` widening was half right, and G10 was red for a reason the card had not addressed.**
   - The owls are 60 s timed summons, and `gone` is also written for that despawn, which also ends the Dimension (OwlGone on an empty set).
     **Fixed**: the death count and G9 are anchored on the first `seen 59997 hp` with a 55 s limit, so only the GM kills count.
   - G10 was red because One stood 45-80 yd from the owls, and Owl Gaze 51087 has a 20 yd range (range index 3). **Fixed**: after mark
     `o`, One walks to (-11112.7, -1880.7). That spot is 12 yd from the near Red Owl and 33-57 yd from the other three, so every owl is
     inside the wire's 60 yd and its `hp-` line is written. G11 follows from the same walk.
5. **Incantagos p2, the `.gps` barrier before `rz`: right, no change.** It was green on w1. On w2 the clause names the module's own defect.
6. **Council positions: the positions fit, but two assumptions in the card were wrong.**
   - The positions:
     - KC_FAR is 12 yd from the Bishop, inside the Silence's 20 yd;
     - KC_FAR is 15.9 yd from KC_ONE, so Mago is out of the Rook's melee and inside the Advance's 40 yd;
     - the Cleave chains to the nearest ally of One, and Mago is not beside One.
   - Wrong assumption 1: `.bot stay` before `.bot attack` holds nothing. The attack order ends the stay (RelaxTacticalMovement, then
     EndStayForOrder). What keeps Mago in place is a ranged bot holding his casting place in combat. The command stays, as the player's own,
     and the text now says what holds him.
   - Wrong assumption 2: Mago attacks One's selection, so he is only on that piece's threat list. The Bishop's Silence picks from the
     Bishop's own list, and nothing in the council puts a player on every piece's list. **Fixed**: rook-dead sends Mago at the Bishop
     (`mago_far_join(boss="Bishop")`). The pieces card keeps the Rook, because the Advance picks from the Rook's list.
   - The walk back starts at about a+21, inside the Shield Bash stun (a+22, 5 s, seen on the wire). **Fixed**: a second walk after 5.5 s.
   - `mago_place` now also requires Mago past 11.1 yd of One (One stands at the Rook). Being 8 yd from the Bishop alone did not put him
     out of the Rook's melee.
   - C15 is now:
     - a forbid of any Advance before a+19 (the 20 s timer counts from combat);
     - an expect of `start 51220 by 59970 at player-` (another player: Mago, never One, the victim) from a+19 to a+62. An Advance at One
       out of melee during his walk is legal C++ behaviour and resets the timer to 20 s, so the window runs to the step's end.
7. **Council Fury queue, one step: right against `bk:413-427`, no change.**
8. **Sanv: no change.** The Death clause stays as it is; the portal race is being fixed in the C++ and the rows.
9. **The Lua CHAT_MSG_SYSTEM handler and `.gps` parse: right, low risk.** It only fills `trtGX`/`trtGY`/`trtGZ` and is used only by the
   council and p2 placement reads.

## Settled open points

- **`.bot stay` vs `.bot attack`**: the attack lifts the stay. The stay is harmless but holds nothing, and the combat engine keeps the
  ranged bot in place.
- **Shield Bash on the walk back**: it can cut the first walk. A retry walk after 5.5 s covers the 5 s stun.
- **Echo x4 in the same ms**: windows are inclusive, so the Fury in the ms of the x4 line counts.
- **x5 conditional**: impossible by the spell row (stackAmount 4). It is removed, and the Fury at each later interrupt is read in the Fury step.

## Open for the run

- The Advance 51220 and the Silence 51217 have never been seen on any world. If C15 or C11 stays red with the Mago premises green, it is
  a module or rows finding, not a card one. On rook-dead, that Mago is on the Bishop's list rests on his attack order and cannot be read.
- The owl spot has no line-of-sight proof. All four owls stand at z 165.77 with One, and a blocked `walk_to` is only a warning.
- That `UnitName('target')` of a bot on another map matches his name before `.god on` is unproven. If it does not match, the premise reads
  nelze, never a false pass.
- Kruul H4 (no 51166 on either world) depends on the god fix keeping the mana-user bot alive and on Kruul's threat list. If it stays red
  with the bot alive and near, it is a module or rows finding.
