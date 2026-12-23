# Upper Karazhan Halls part 1 card review (cards/ukh-cards from 24758d901), 2026-11-27

Scope: the 12 cards built by `test-cases/Upper-Karazhan-Halls/uk_cards.py`:
- Gnarlmoon: uk-gnarlmoon-moons, uk-gnarlmoon-kit, uk-gnarlmoon-intermission;
- Anomalus: uk-anomalus, uk-anomalus-zone, uk-anomalus-bands;
- Kruul: uk-kruul, uk-kruul-enrage;
- Echo of Medivh: uk-echo, uk-echo-ire, uk-echo-phases;
- _dungeon: uk-loot-1.

This review does not cover the older cards in the folder (a17*, b206, ar22).

The cards were checked against these sources:
- SHEET.md: sections 1 (the G, A, H, E and L rows), 5 and 5.1 (the plan), 7, the D parity rows, the R rows items, and the DECISIONS
  (the rows follow the C++'s late Gaze, D34).
- The module at fork/1181dev `modules/mod-upper-karazhan-halls/src` (`bg`, `ba`, `bu`, `be`, `sp`, as cited in the SHEET's Sources).
- The rows package `sql/d6/upper_karazhan_halls_as_rows.sql` (`ra`), including condition 10814003, the Anomalus pick.
- The core:
  - every non-triggered cast sends a `start` line and then a `go` line (`Spell.cpp:3693`);
  - `.cast <id> triggered` skips the cooldown and the power cost (`Spell.cpp:5623`, `:7287`);
  - the unbind reply is "instances unbound: %d" (`Commands.cpp:5359`).
- The spell data in `tw_world_spell_template.sql`:
  - cast times: 51086 Lunar Shift 5 s, the Owl Gaze 4 s, 51174 Volley 2 s;
  - durations: the Owl Gaze aura 2.5 s, Root 22707 1.7 s, Guardian's Ire 51109 15 s with 4 stacks;
  - cooldowns: Counterspell 2139's category cooldown is 30 s.
- trt's `wire.rs` line forms:
  - `start`, and `spell ... hit on`;
  - `aura+`, and `aura~` for a later stack of a holder that already has the aura;
  - `seen`, which is a unit's first sight (`first_sight`);
  - `melee by ... state`, `hp-`/`hp+` (within 60 yd only), and `gone`.
- `judge.rs`: `when` is a list, and the clause is not applicable when its window holds none of the texts.
- The form of the Emerald review (8d8bb676e).

There was no DB write, no lab run, no live trt run and no sub-agent. The fixes are in the generator only, and the cards were
regenerated from it.

## Tool checks, after the fixes

- `uk_cards.py`, then `uk_cards.py --check`: up to date, 12 cards. The generator, the 12 cards and this file have 0 CR.
- `lint-cards`, run per card on the 12 uk- cards: rc 0 and 0 findings each.
  - Over the whole folder the run exits 1. Every finding (preconditions, trash, premise-flag, one card-parse) is in the older a17* and
    b206 cards.
  - Before the fixes, two of the findings were in uk- cards:
    - uk-kruul: `when` was written as a string, so the card did not parse;
    - uk-kruul-enrage: two open windows.
- `play --dry` (dist `trt-0.2.1-f953360ef-b36bf6d4f5`): all 12 cards resolve and are self-contained, rc 0.

| card | as built | after the fixes |
|---|---|---|
| uk-gnarlmoon-moons | NO-GO (F7: G1 was read from combat text) | **GO**; rows `expect_fail` (R1) |
| uk-gnarlmoon-kit | NO-GO (F7; F1; G6 not expressed) | **GO** |
| uk-gnarlmoon-intermission | **NO-GO** (F4: stale owl selection; F5: phase read from the push's end; G11 not expressed) | **GO** |
| uk-anomalus | **NO-GO** (F8: A3 and A2 could never pass with one bot; F1) | **GO** |
| uk-anomalus-zone | **NO-GO** (F6: the zone's aura, death and 51104 forms; F1) | **GO** |
| uk-anomalus-bands | NO-GO (F9: the Low window could be empty on C++) | **GO**; A8 is read only in part |
| uk-kruul | **NO-GO** (F2: H3 red on C++; F1: H2 double count; the card did not parse) | **GO** |
| uk-kruul-enrage | **NO-GO** (F3: the push was too slow for the windows; F1; H9 yell missing) | **GO**; rows `expect_fail` (R7) |
| uk-echo | NO-GO (F1: E4 missed the start lines with no target) | **GO**; rows `expect_fail` (R19) |
| uk-echo-ire | **NO-GO** (F10: one mage can never stack x4) | **GO**; rows `expect_fail` (R9) |
| uk-echo-phases | NO-GO (F5: phases read from the push's end) | **GO** |
| uk-loot-1 | NO-GO (F11: too few loot passes) | **GO** |

**Verdict: NO-GO as built, GO after the fixes.** The fixes are F1-F11. Section 4 lists what only the first runs can settle.

## 1. Findings (all fixed in uk_cards.py)

- **F1. A cast read counted twice.** `cast()` matched both the `start` line and the launch line of one cast (`Spell.cpp:3693`), so the
  counts with `mx` (H2's 9-13 strikes, H11's Volleys) and the E4 and A5 counts read double.
  - Fix: `starts(id, entry)` reads `start <id> by <entry> ` alone wherever a cast is counted.
  - A cast with no target prints `start <id> by <e> [g]`, so E4 gets the extra form `start 511`.
- **F2. H3 was red on C++.** Each Remorseless Strike also sends a swing packet with no damage, state 1 (`bu:145`). The forbid on any
  `melee by 59991 on player` therefore failed on C++.
  - Fix: the forbid names only a real swing: damage 1-9 as the first digit, or 0 with a state other than 1.
  - The swing packet is now the H2 animation check: 9-13 in 52 s, with `when = ["melee by 59991 on "]`. The rows send none (D8), so
    that clause is not applicable on a rows world.
- **F3. The Kruul push was too slow.** The enrage has to come before the phase-0 Call at a+25, and outside a+13..a+16.5. Inside that
  span, a first Volley at e+10 would hold the Call. A 30000 hit a second reached 25 % around a+60.
  - Fix: Mago is dropped, because no H9-H11 clause needs a mana user. The push starts at a+3: hits of 300000 down to 35 %, then
    50000 hits to below 25 %.
  - The windows are a+24..26.5 and a+39..43.5. The second window is 2 s wider than the builder's 41.5: a Volley's 2 s cast can hold the
    Call (`bu:80-88`).
  - The Wings and the yell are read from the push's start to a+66.
- **F4. The owl kills used a stale selection.** `trtowl` picked an owl and hit it in the same tick, but the hit went to the old
  selection (memory: Lua `.damage` hits the old selection).
  - Fix: `trtkillowl` selects on one tick and hits on the next, as `trtkillmaj` does in the Emerald cards. It gives up after 16 misses.
- **F5. Phase lines were read from the push's end mark.** A phase line comes at the crossing, a hit or two before the loop's own read
  says so (`bg:53-66`, `be:95-117`).
  - Fix: `push_to(..., pre=)` sets a mark before the first hit. The G7-G10 and E5-E8 checks read from that mark.
  - In E6/E7, Shadowform and Enrage are read as an `aura+` line, the cast, or the aura id on him.
- **F6. The zone forms in uk-anomalus-zone.**
  - The zone 59996 casts 51103 on itself as a visual (`ba:106`): it is read as `59996 51103` or as the id in an `auras:` list.
  - Its end is `hp- 59996 0/` or `gone 59996 `, 7-9 s after it is created (R5 sets the edge).
  - Its damage is `spell 51104 by 59996 ` (`ba:128-135`).
  - The A2 quote was corrected.
- **F7. G1 and G4 were read from combat text.**
  - The moon lands by AddAura at EnterCombat (`bg:36-49`). G1 now reads `aura+ player 51081` in 0..1.5 s, and forbids
    `aura+ player 51080` in 0..6 s.
  - G4 (Lunar Shift's swap) reads `aura+ player 51080` or `51081` within 2 s of `spell 51086 by 61939`.
  - G4 for 51085 and G5 are anchored on the cast's launch line.
- **F8. A3 and A2 in uk-anomalus could never pass.**
  - The picks, the C++'s (`ba:46`) and the rows' (10814003) alike, skip the victim and any player with Overload, Dampening or Prison.
  - Overload locks its player for 60 s: 15 s of Overload, then 45 s of Dampening.
  - With Two as the only other player, Overload's turn always comes first, and Unstable Magic and Prison never come in 0..45.
  - Fix: on the one-bot card, A3 and A2 are now forbids over 0..45 s, which is that rule's proof. The positive reads move to
    uk-anomalus-zone, which has Two and Three: A3 is `spell 51107 by 61951 hit on player-` in 0..40.
  - A5's Dampening read was tightened from `aura+ player-` to `spell 51101 by player-` or ` 51101 x1 [`.
- **F9. The Low band in uk-anomalus-bands could be empty on C++.** Overload's 60 s lock masks the band, so the Low window is now 0..45.
  The push is coarse: 300000 down to 31 %.
  - A8 is read only in part, and the card's header says so.
- **F10. uk-echo-ire could never reach four stacks.**
  - Counterspell 2139 has a 30 s category cooldown, and Guardian's Ire lasts 15 s (`be:55-60`), so one mage casts only one interrupt
    per stack window.
  - Also, the second stack prints `aura~ 61958 51109 x2`, not `aura+`.
  - Fix: Mago is dropped. One casts `.cast 2139 triggered` (no cooldown, no mana) at the Echo every 1.5 s, seven times. 2139 is in the
    rows' list (6195801-57).
  - The checks: E1 is `aura+ 61958 51109`; the premise is `61958 51109 x4`; then three more interrupts with `spell 51110 by 61958`
    inside 15 s.
  - The Fury step is `expect_fail` on w1 and i3 (R9).
- **F11. Too few loot passes in uk-loot-1.** A window confirms only one bind-on-pickup item per open (the benilla sweep, cited in
  `loot_pass`). Five such rows were seen in one window (w2-20261127-133319). The extra passes go from 3 to 5, so there is one pass per
  row plus a spare.

## 2. The builder's points

- **The Anomalus windows read from the bots' attack command.** Kept. The keep hit (1500 a second, `keep_hold`) holds One on top of the
  threat table, so the "non-victim" picks go to Two/Three. This rule is the one F8 depends on.
- **Zone and Bands use Two and Three.** Correct: Prison and Unstable Magic need a second eligible player (F8).
- **The Kruul enrage windows, with `expect_fail` on w1 (R7).** Correct in principle. The second window is widened to a+43.5 (F3).
  `expect_fail` is set on w1 and i3.
- **The Echo Gaze step reads a..a+30, with `expect_fail` on w1 (R19).** Correct. The C++ Gaze timer sits below the
  `IsNonMeleeSpellCasted` return (`be:81-86`), so no Gaze comes in a..a+30. Per the rows follow the late Gaze (D34); until the
  rows package carries that, w1 stays expected red.

## 3. The lines the builder could not express

Now expressed:
- **Root 22707:** read as `59990 22707` or as the id in an `auras:` list of the Infernal. The aura is 1.7 s.
- **Inferno 51167:** it is triggered on the summon, so it is read as `spell 51167 by 59990`, `59990 51167` or ` 22707 51167`.
- **One's zero-damage hit on a raven (G6):** Blood Ravens take no damage from a player without Blue Moon (`bg:118-140`).
  - The step "Raven" waits for a raven, picks it, faces it and holds melee for 8 s.
  - Premises: the raven is seen, and there are 2 or more `melee by player on 59999 ` lines.
  - It forbids `hp- 59999 `.
- **The G11 gaze flip:** the first Owl Gaze on One runs out (4 s cast, 2.5 s aura), and the moon swaps at the expiry (`sp:165-188`).
  - The read is an `aura+ player 51080` or `51081` within 1 s of `aura- player 51087`.
  - One waits 12 s among the owls before the kills.
- **Kruul's yell 50878:** "Tremble before the Legion's might!" (`bu:119`). It is read once, on chat, from the push's start to a+66.
- **The H2 strike animation:** this is F2.

Not card checks:
- **The R2 edge:** a stop between 66.0 and 66.6 % (or 33.0 and 33.3 %) is a band of about 22,000 health. A GM hit a second cannot stop
  inside it on purpose. The pushes go to 65 % and 32 %, and the card's header says so.
- **The A7 "outside" branch:** the zone is created at the boss (Unstable Magic is cast on the target, and the zone is summoned at the
  caster), and the bots fight in melee there. A player outside the zone cannot be set up by a card without moving a bot, and bots take
  no position orders. The A7 "inside" branch is read.
- **One's zero-damage hits on the zone (A6):** the zone has unit_flags 0x2000000 (not selectable, SHEET 1). No player can target it, so
  nothing plays this.
- **R5, the rows' zone that can end up to 1 s early:** one run cannot tell it apart from the C++'s 8 s. The window of 7-9 s after the
  create line passes both.

## 4. For the first runs (lab, not proven here)

- **The bot join:** Two, Three and Mago are added at the pull as in the Dragonmaw cards. Their join and first attack are premises, so
  a failed join gives an open card, not a red one.
- **The Mago Mark timing against the join (uk-kruul):** the Mark at 30 s reads `hit on player-`. Mago has to be in the group and in
  range by then.
- **The keep hit's threat:** a GM hit of 1500 a second has to hold One as the victim over a bot's melee, on Anomalus and Kruul. If a
  bot takes the top of the threat table, the picks go to One and A1-A5 read wrong.
- **`.cast 2139 triggered` hit rate:** each cast has to land as an interrupt (the Echo is casting about every 2 s). The premise
  `61958 51109 x4` keeps a short count open, not red.
- **The raven melee packet:** a hit for zero has to send a `melee by player on 59999` line. If it is suppressed, the premise leaves G6
  open.
- **The Anomalus first casts:** Overload at 7.5 s (`ba:29`), then the picks at the bots. The windows read from the bots' attack
  command; a slow join shifts them inside their width.
- **The BoP pass count:** 6 passes per corpse. More than five bind-on-pickup rows in one window would leave one in the corpse.
- **Mago interrupting on his own:** no card depends on it now. uk-echo-ire uses the GM cast.
- **The unbind reply:** "instances unbound: %d" (`Commands.cpp:5359`), the same form 354 cards use.

# Part 2 build (cards/ukh-cards), 2026-11-28

The 15 part-2 cards are added to `uk_cards.py` (same helpers, same style) and to `test-cases/MAP.tsv` (`--map`). The part-1 cards are byte-identical.
The lessons F1-F11 above were applied while building:
- counts read `start` lines only (a triggered cast is read as `spell <id> by <entry>`);
- a selection is made on one tick and the hit comes on the next (`trtkn`, in `LUA_UK2`);
- no check needs a second bot (the Advance and the Silence are read with Mago, the one player out of melee);
- every forbid has a window inside its step; windows hang on a mark or an anchor line, never on a bare wait;
- loot has 6 passes with `LootSlot` and `ConfirmLootSlot`, and One is an unseen GM at the corpse (no stun or fear is on him).

One card serves both modes (C++ on w2, rows on w1). No card was run on a lab world.

## Tool checks

- `uk_cards.py --map`, then `uk_cards.py --check`: up to date, 27 cards.
- `lint-cards` per new card: rc 0, no findings (15 of 15). `play --dry` per new card: rc 0 (dist `trt-0.2.1-f953360ef-b36bf6d4f5`).
- Fixed in the generator while linting: a negative `anchor_plus`, a mark set twice, a window with no bound, a mark right after a lua chunk, a hold set twice.

## Cards

| card | rows covered | card checks | `expect_fail` |
|---|---|---|---|
| uk-council-pieces | W2, C3-C5, C9, C14, C15, C18, C19 | Pawn creates, Void Zone, Curse, Volley count, Bash, Advance, Cleave count, the Knight's aura | none |
| uk-council-pawns | C6, C8 | three Pawns come, swing lines at one and three Pawns (premises), the Heal on a Pawn under 75 % | none |
| uk-council-rook-dead | C2, C11, C20 | Fury, Silence, Trample read from the Rook's death line | none |
| uk-council-knight-dead | C10, C17 | Redemption stands up one Pawn (count max 1); the Siege 10-38 s after the death | w1 step Redemption (R12) |
| uk-council-bishop-dead | C16, C21 | Fortify at 35 s, three Horsemen | none |
| uk-council-alone | C1, C12, C22 | Invulnerability (no health taken), Episcopacy, alone Bash count 4-6 in 30 s, Invulnerability off | none |
| uk-council-fury | C2 (D14) | first Fury within 1.5 s; no second Fury start in 1.5 s after the second death; the second follows within 9 s | w1 step Queue (R11) |
| uk-bishop-bolts | C13 (D16) | near bolt only at 8 yd, far bolt only at 12 yd | w1 step Near (R13) |
| uk-sanv | W2, S1-S6 | opening kit, portals, phase-1 silence of the four spells, Hatred times | none |
| uk-sanv-feedback | S7-S10, S13 | 6000 Fire, Phase 2 Rift and Feedback, held Curse takes no 12000, cleansed takes 12000 Arcane, Enrage, portals outlive him | w1 steps Hatred, Cleansed (K1 / D19) |
| uk-rift-portal | P1-P4, S12 | draenei and walker creates, no melee, no movement, the Elemental, the evade destroys the portals | none |
| uk-incantagos-watchers | W2, N1-N5 | creates, channels, stack count by Lua, yell, stacks after a death, emote | none |
| uk-incantagos-p1 | N6-N10 | Gaze, Blizzard, Whelps, Ley-Line, Affinity, Ley-Seeker, Missiles, Berserk at 15 s | w1 step Berserk (R5 / R16) |
| uk-incantagos-p2 | N11-N13 | yell once, Curse of Manascale, no second yell on the last watcher's death | w2 step Recount (module defect 3) |
| uk-loot-2 | L5-L7 | Amethyst, Ley Crystal, Tiny Warp Stalker, the King's Ley Crystal | none |

## Not expressed

- **C6 amounts:** the wire damage is after armor and `.npc info` prints no damage line. Only the swing lines at one and three Pawns are read.
- **The alone Advance (C22):** it needs a player out of melee, and One is the only player in that card.
- **The Siege and Horsemen rates in uk-council-alone:** a count in 30 s does not tell the two rates apart.
- **The Rift Elemental (P4):** read only where a Riftwalker came.
- **The Siphon emote:** its text is not known; the card reads the triggered launch line of 51187.
- **Loot gear:** item counts are read, the gear is not judged.

## Lab questions

- The Fury cast time (casting-time index 6, assumed 5 s): the Queue step needs the first Fury still in progress 1.5 s after the Rook's death.
- Whether `seen` is sent again for a unit that comes back in range; the Pawn and portal counts depend on it.
- The duration of the Curse of the Rift (the Feedback step holds it for about 64 s).
- Whether `.gm on` evades Sanv (uk-rift-portal Leave).
- Mago's join time against the a+13 and a+19 windows (Advance, Silence).
- The form of the `hp+` line for a Redemption stand-up.
- Whether the Lua `UnitBuff` scan reads the Ley Charge stack count on a unit that is not a friend.
- The floor at the two bolt points (8 and 12 yd west of the Bishop's spawn), and the stamp lag on the clocks.
- Whether phases 2 and 3 of Sanv cast the four spells again (the card reads phase 1 only).

# Part 2 review (Opus, 2026-11-28)

Scope: the 15 part-2 cards and `uk_cards.py` at 134e7febf. They were read against the SHEET, the module at fork/1181dev
(`bk`, `bs`, `bi`, `sp`, `ra`), the core (`Unit::DealDamage`, `SpellNonMeleeDamageLog`, `Player::SetGameMaster`,
`SummonCreature`, `Spell::HandleEffects`, the EventAI flags), the spell and creature data on the local test DB (SELECTs only), and
`judge.rs` and the wire format of the dist below. There was no DB write, no lab run, no live trt run and no sub-agent. The fixes
are in the generator only, and the cards were regenerated from it.

**Verdict: NO-GO as built, GO after the fixes P1-P11.** Ten of the 15 cards held a read that a correct world would fail, or
that could not tell the C++ from the rows. uk-sanv, uk-bishop-bolts, uk-council-knight-dead and uk-council-alone stand as built.

## Fixes

- **P1 uk-council-pieces:** Summon Pawn runs 8-14 s from its cast start, and the Pawn comes at the end of a 5 s cast. C3 now
  counts three to six Pawn creates in 60 s (it was four to eight). A due timer retries each second behind a running Summon
  Pawn cast, so C4 Void Zone reads 19-26.5 s and C5 King's Curse reads 39-56.5 s.
- **P2 uk-council-pawns:** C8. The C++ Heal retries each second with no CF_INTERRUPT_PREVIOUS while the Bishop's 2 s bolts
  chain, so it lands only on a tick where a bolt has just ended. This is new module defect 9 (D35); the Redemption has the
  flag for this reason (`bk:101-102`). The Heal step gets `expect_fail` on w2.
- **P3 uk-council-rook-dead:** C11. The Silence needs a dead Rook (`bk:121`), and the C++ cast lands by chance (module defect 9).
  - It was read within 2.5 s of the Rook's death.
  - Now a forbid reads it before the death.
  - A new Silence step counts exactly two casts in the 27.5 s from 5 s after the death.
  - The Silence step gets `expect_fail` on w2.
- **P4 uk-council-bishop-dead:** C21. Each cast brings one Horseman while another piece lives; three come only when the Knight
  is alone (`bk:338`). The card read three. It now reads exactly one at 19-31.5 s.
- **P5 uk-council-fury:** the Fury is a 5 s cast, and a Fury in progress finishes.
  - Two new premises: the first Fury has not launched by the Knight's death, and it has not launched 1.5 s after it.
  - The second Fury is read 1.5-5.5 s after the second death. The old window was 0-9 s, and the rows' interrupt-and-recast
    passed it too.
  - A premise that crossed a step was moved inside its step (lint `window-step`).
- **P6 uk-sanv-feedback:**
  - S7. The Hatred and the Feedback deal their damage by DealDamage (`sp:249-273`, and DEAL_DAMAGE 48 on the rows). DealDamage
    sends no damage log, so the old combat-log reads were red on both worlds. S7 is now read as One's health line
    `/500000 (-6000) `: One's health is set to 500000 (`.modify hp`, read back by UnitHealthMax), and the line is read 6-13.5 s
    after the Hatred start.
  - The melee hold is stopped before that buffer and held again after it (card-parse: the hold was set twice).
  - S8. The Feedback is read at 60-64.5 s, behind his casts, and the next one 44-47.5 s after the first.
  - S9 is dropped; see the list of what is not a card check.
  - The w1 `expect_fail` is removed. The school (D19) is not seen on either world.
- **P7 uk-rift-portal:**
  - P1. Three portals every 7 s: exactly 12 draenei creates in 30 s (it was 9-15).
  - P4. Read in phase 2 (push to 49 %, hold 60 s). In phase 1, Hatred comes every 8.5 s and its effect 2 (B 31, friendly area,
    15 yd) deals 6000 to his own side, which kills a 4033 hp Riftwalker before its Form at 3 s. The Form start is read 2-4.5 s
    after a 59977 create. The Elemental and the two deaths are read with `when` on the Form's launch line.
  - Leave. `.gm on` evades him (SetGameMaster: faction 35 and the offline state, so the threat goes). The three portal destroys
    are read within 5 s.
- **P8 uk-loot-2:**
  - Draconic Ley Charge 51176 is -25 % damage taken per watcher, four stacks, so Incantagos takes no damage while all four watchers live.
    The four watchers are now killed first, under a premise of four deaths.
  - The King drops his Invulnerability only in UpdateAI with a victim (`bk:466-467`), so he is now pulled as a player before
    the kill, under an attack-start premise.
  - The items read are 41403, 41485 and 69001. The quest is not used.
- **P9 uk-incantagos-watchers:**
  - N2. The channels start at the grid load, before One is on the map, so no `start 51187` line reaches him. N2 now reads four
    51187 holders in his aura list (the `seen` or `auras` line).
  - N3. A watcher despawns 10 s after its death, so the last destroy needs the 12 s hold (it was 8 s).
- **P10 uk-incantagos-p1:**
  - A due timer waits behind his casts and channels (the Missiles, the Gaze). The N6 windows are now: Blizzard 13-30 s,
    Whelps 29-48 s, Ley-Line 29-43.5 s, Ley-Seeker 44-66.5 s.
  - N10 counts two to four Missiles or Ley-Beams in the 29 s before the Ley-Line (it was three to five in 40 s).
  - N7 and N8 are read from the first Ley-Line's launch line:
    - the Affinity create and the siphon at +0-1.5 s;
    - the Berserk aura, the emote 2384 "becomes enraged" and the Affinity's death at +14-16.5 s.
  - The rows' whole-second 15 s delay (R5) falls inside that window, so the w1 Berserk `expect_fail` is gone.
  - The SPELL_GO 1449 comes from the Affinity (59982-59987), not from 61946, so the old read could never match. Step 2,
    renamed Visual, reads it at 14-16.5 s from the next Ley-Line, with `expect_fail` on w1 (R16).
- **P11 uk-incantagos-p2:** N12. The Curse of Manascale is read at 12-24.5 s, behind his casts.

The SHEET follows the fixes:
- D35 and module defect 9 are added, and DECISION 2 now takes defect 9;
- the reads of C8, C11, C21, S7, S8, S9, P4, N2 and N8 are rewritten;
- the counts are now D 35, module wrong 5, module defects 9.

## Not a card check

- **S9:** the Feedback's 12000 without the curse, and none with it. The Curse of the Rift is recast on One every 15 s (600 s,
  `bs:142-151`). At each Feedback the swings of the Opening draenei and the portal draenei land in the same update as the hit, so
  no health line can show 12000 or its absence.
- **D19, the school of the Hatred and the Feedback:** neither world sends a damage log for DealDamage. Only the amount is read.
- **L5, Draconic Focus 41373:** a quest drop (-100, quest 41312). The card takes no quest, so it is not read.
- **C15, the Rook's Advance at Mago:** depends on Mago's distance. See the lab questions.

## The builder's lab questions, answered

- **The Fury cast time:** 5 s (casting-time index 6).
- **The Curse of the Rift:** 600 s, recast every 15 s. S9 is dropped anyway.
- **The Siphon emote:** 52133 "%s begins to siphon off the magical affinity's power."
- **The Berserk emote:** 2384 "%s becomes enraged!", now read in P10.
- **Sanv's phases 2 and 3:** they cast the four spells again. The phase-1 skip is `phase == 1` only.
- **`seen` for a unit that comes back in range:** it repeats only after a `gone`. The Pawn and portal counts are read near the
  units (within 60 yd).
- **Whether `.gm on` evades Sanv:** yes, through SetGameMaster (faction 35, the offline state, CombatStop).

## Lab questions left

- C15: whether Mago stands within 20 yd of the Rook in time for the Advance pick (SPELL_SILENCE's range, D18).
- P4: the Form's target is a random friendly (castTarget 14), which may be Sanv or a portal. The two deaths are guarded by `when`,
  but the Elemental's create could come at a unit other than the walker.
- uk-loot-2: whether the King aggros by proximity alone, before the pull.
- Module defect 9: a C++ Heal or Silence can still land by chance. On w2 that step would pass under its `expect_fail`, and the
  pass should be read as chance, not as the defect being fixed.

## Tool checks, after the fixes

- `uk_cards.py`, then `uk_cards.py --check`: up to date, 27 cards. `--map` leaves `MAP.tsv` unchanged.
- The 12 part-1 card.toml files are byte-identical to 0d683d454. Only the 15 part-2 cards differ.
- `lint-cards` per part-2 card: rc 0, 1 clean and 0 errors each (15 of 15). `play --dry`: rc 0 on all 15 (dist
  `trt-0.2.1-f953360ef-b36bf6d4f5`).
- The generator, the cards, the SHEET and this file have 0 CR and 0 TAB.
