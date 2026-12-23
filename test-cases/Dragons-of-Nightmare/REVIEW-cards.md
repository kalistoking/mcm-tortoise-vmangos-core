# Dragons of Nightmare card review (tc/dn-cards at 7ab0e3852), 2026-11-22

Scope: the five cards built by `test-cases/Dragons-of-Nightmare/dn_cards.py`: dn-spots (Setup, Spots, Respawn, Restore) and
the four dragon cards dn-ysondre, dn-lethon, dn-emeriss and dn-taerar (Setup, the two Mode steps, Pull and Fight, then each
dragon's own steps, Restore). None of them has run live.

It was checked against:
- SHEET.md: the section 1 rows, plan 5 / 5.1, the open checks (6), the lab notes (7) and the defects (8.2, item 3 judged as the
  C++ stands);
- the module at fork/1181dev (`mod-wboss-dragons-of-nightmare`: the shared dragon AI, Ysondre's druids, Lethon's shades,
  Emeriss, Taerar's banish and shades, the spot factory);
- the core it calls: `SelectHostileTarget`, `CreatureAI::CanCastSpell` (a stunned caster is refused), `IsNeedVisibleSlot` (a
  hidden or passive aura has no client slot), `IsNeedSendToClient`, the Dragons of Nightmare event's respawn handling, and the
  `.npc info` / `.list auras` handlers;
- the spell data (`spell_template`, `SpellDuration.dbc`): durations, cast times, attributes;
- the runner: `judge.rs` (an anchor searched from its mark, MARK_LEAD on an `until`'s mark, the owner-step cut, `when`,
  `premise`) and `card.rs` (`mark+N`, the melee hold, a negative `anchor_plus` refused);
- the gaps checklist (`agent-wiki/gaps-checklist.md`), its layers and its twelve questions, for every card.

After the fixes: `python -I dn_cards.py` and `--check` up to date, `lint-cards` 5 clean / 0 errors, `play --dry` ok for all
five cards.

## Verdicts

| Card | Verdict |
|---|---|
| dn-spots | **GO**, unchanged |
| dn-ysondre | **GO** after fixes 1, 6, 8 |
| dn-lethon | **GO** after fixes 5, 6, 7 |
| dn-emeriss | **GO** after fixes 6, 7, 10 |
| dn-taerar | **GO** after fixes 2-7 and 9; the first lab run must show the lab checks 1-3 below |

## Findings and fixes

### High

1. **Fog 2's C5 window could never be placed** (dn-ysondre). The clause was anchored on the dragon's
   `attack start by 14887 on player`, searched from the mark `fa` at a+139. That line comes at the pull, two steps back, so the
   search found the next attack line or none. The clause was then nelze posoudit, or a window at a random time. Fix: a plain
   mark `fa` after the hold to a+139, and `within = 3` (a+139..a+142, the second Seeping Fog at a+140.3), with no anchor.
2. **Taerar's Evade asked for fogs that cannot be there** (dn-taerar). The shared C17 clause `gone 15224` in e..e+4.5 cannot pass
   on Taerar:
   - the third shade's death (k3, about a+86) runs `RemoveGuardians`, which takes the first two fogs too (item 3);
   - the Seeping Fog timer comes after the banish test in `UpdateAI`, so it stands still during each banish. It has run about
     80 of its 120.3 s by the evade.

   Fix: `evade(fogs=False)` for Taerar. The reason is a comment in the generator, and TA6 still judges the fogs' removal at k3.
3. **The shade kill marks came before the pick, not the kill** (dn-taerar). `k1`-`k3` were the marks of the `until` hold that
   comes before the pick loop, and that loop can take up to 12 s. So the TA6 window k3..k3+2.5 could close before the third
   shade died. Fix: `kill_shade` sets a plain mark right before its `.die`.
4. **The banished Taerar's reads relied on a selection the client may drop** (dn-taerar; builder risk e). A banished Taerar is
   not selectable.
   - The core's `.list auras` falls back to One himself when there is no selection. That makes the F reads (t3, tw, b3) pass
     falsely on One, and the E reads (tx, t2, ty) fail falsely.
   - A `.npc info` on One answers "select a creature", so the flags read `tf` failed falsely.
   - The obvious wire proof does not exist: Self Stun 24883 carries SPELL_ATTR_HIDDEN_CLIENTSIDE, so it gets no aura slot and
     never shows as `aura+` / `aura-`.

   Fix:
   - Every read of Taerar is `sel_auras`. A Lua line inside the read's window records `sel=yes|no`, from the client's target,
     which the server's selection follows. Every clause on the read carries `when = ["dn <tag> sel=yes end"]`, so a lost pick
     makes the clause n/a and never a pass.
   - `tf` is guarded by `when = ["Entry: 14890"]` (chat).
   - A pick before `ty` and `tw`.
   - A wire clock for the banish. Aura of Nature 25044 is tried at every update before the banish test. It is refused while
     Taerar is stunned (`CreatureAI.cpp:59-60`, CAST_FAIL_STATE), so the new clauses read it:
     - TA4 for each push: no 25044 from p1+1 to the banish's end (k3, y1+119, e);
     - TA6: 25044 again in k3..k3+2.5;
     - TA7: 25044 again in y1+119..y1+122.5.
5. **A melee hold walked One back from the stand** (dn-taerar). In Banish 3 and Evade, the melee hold that `step_start` turns on
   was still on through the evade. After the hop to the stand, the hold walks One back to Taerar, also during his 2 s as a
   player. Fix: `{ melee = false }` before the evade. Lethon's Evade (fix 7) ends its hold the same way.

### Medium

6. **The post-evade F reads could read One** (dn-ysondre, dn-lethon, dn-emeriss, dn-taerar). After the evade, the dragon is
   picked by `TargetByName` from the stand, 35 yd off. Ysondre's previous step even ends selecting One for its `.gps`. A
   failed pick leaves that selection, and then `F id: 25041` (C17), `F id: 24834` (LE4) and `F id: 24883` (TA9) pass on One's
   own auras. Emeriss's `db` read after the death has the same risk. Fix: `b3` and `db` are `sel_auras`, and their F clauses
   carry the `sel=yes` guard.
7. **Long waits had no melee hold** (a lab rule: a long wait in a fight needs one, since a plain wait cannot face):
   - Lethon's Evade waited about 40 s to a+141.5 with the dragon on One;
   - Emeriss's Death waited to a+141.5;
   - Taerar's Banish 2 waited 120 s.

   Fix: each starts with `step_start` (pick, `{ melee = true }`, the swing off). The hold ends with `{ melee = false }` before
   the evade (Lethon) and before `.god off` (Emeriss). Banish 2's hold ends at its step end.

### Low

8. **YS7's window ignored the cast time** (dn-ysondre). Curse of Thorns 16247 has a 2 s cast, and its wire line comes at the
   cast's end: 4-10 s plus 2 s. Fix: the window is x1..x1+12.5 and the aura read is at about x1+13.
9. **TA3's window ignored the cast time** (dn-taerar). Bellowing Roar 22686 has a 1.5 s cast after its 27-30 s timer. Fix:
   a+26..a+33, which is still inside the Fight step.
10. **The Mushroom window started 2 s early** (dn-emeriss). `mk2` was an `until`'s mark, so the window gets MARK_LEAD and
    starts at d+117 instead of d+119. Fix: `mk1` and `mk2` are plain marks, and the quote matches the window.
11. **The C17 quote called the fogs' lifetime an open question.** The spell data settles it: 24813/24814 summon for 120 s. The
    quote says so now.

### Seen, not changed

- **No package pin** (gaps layer 3). The cards prove the mode by W2 (`.npc aiinfo`) only. The rows package is not built, so
  there is nothing to pin yet. The header says that a rows world is red until it lands.
- **Pushes that run late.** Fog 2 (a+139), Lethon's Evade and Emeriss's Death (a+141.5) assume the HP pushes end well before
  then. Today they end at about a+100-115. A slow `.npc info` reply would let a hold pass at once, and the C5 window would
  fall early. Read the mark times on the first run (lab check 4).
- **Self-select reads inside a melee hold.** `TargetUnit('player')` before a `.gps` or `.list auras` on One makes the hold's
  target One himself. The cards share this pattern. It is harmless if the hold idles on it; check the trt.log `melee:` lines.
- **LE5's first stun read is tight.** Draw Spirit 24811 lasts 5 s. The x read comes at about x1+3.6, after the h1 health read
  (builder risk f); the y and z reads come at about x1+1.6.

## Builder risks a-i

| Risk | Judgement |
|---|---|
| a: no negative `anchor_plus`, so "first in a-0.5" windows start at a | OK. The anchor is the server's attack start, and the timer-0 casts (25044, 24906) come at the first update after it. a..a+2 holds them. |
| b: windows meant from x1+N start at x1 | OK. They are looser on the early side only; no forbid depends on it. |
| c: Banish 2 skips the `.modify hp` refills | OK. Banish 2 starts with `.modify hp 500000`, and god mode holds One at 1 hp through the 120 s. |
| d: the fogs' lifetime against the waits to a+141.5 | Settled: 120 s (24813/24814). The waits read the second pair (a+140.3), which is the point of them. |
| e: the banished Taerar is not selectable | Fixed, finding 4. |
| f: Lethon's stun read at x1+2..4 | OK, tight (above). |
| g: lowercase substrings for the yells | OK. The substrings avoid the dash and the apostrophe. |
| h: `TargetNearestEnemy` after `TargetByName` | OK. The fogs carry UNIT_FLAG_NOT_SELECTABLE, so the cycle reaches the shades, and a corpse fails the health test. |
| i: the stand side (west, 35 yd, z+8) | Open, lab point 7.7. |

## Gaps checklist, per card

- **Q1, can it fail.** Every forbid has a world where it falls: an early fog, a cast during the banish, a second attacker. The
  F reads that could pass on the wrong unit are now guarded (fixes 4, 6).
- **Q2 / Q5, what is set by GM.**
  - The HP edges are `.damage` on the dragon alone.
  - One's death (Emeriss) and the shade kills are `.die`, one unit at a time.
  - The evade is `.gm on`.
  - No dragon is killed, except the dragon at 52350 in dn-spots, which is respawned at once.
  - The fights' timers, the specials and the banish all run on their own.
- **Q3, the places.** The stand is a Lua-built `.go xyz` (side open, 7.7). The walk-in from the stand is the melee hold's own
  walk, so no teleport bypasses it.
- **Q4, which world.** W2 decides, with the two Mode steps expect-failed across; there is no package pin yet (above).
- **Q6, anchors.** The Fight's timers hang on the dragon's attack line. The later steps hang on marks inside their own step or
  on the pull's clock (`trtA`, the client's own combat start). The banish now has the wire clock of fix 4.
- **Q7, scaling.** Nothing is scaled.
- **Q8, what no log sees.** The fog clouds, the sleep, the banish's look and the shades' look. No eyes clause; the wire and the
  chat carry every claim.
- **Q9, console errors.** `forbid_err` is on every step, with no `allow`. Do not run on map 0 between 02:00 and 03:00.
- **Q10, staleness.** `depends` names the module, `HardcodedEvents.cpp` and trt.
- **Q11, the Setup.** The locate loop makes up to four hops, because the spot is decided at run time; then one hop to the
  stand, with the premises.
- **Q12, the lead.** One, Alliance. The dragons are hostile to both factions, and their spots are contested or Alliance ground.

## What a lab run must prove first

1. **Whether the client keeps the banished Taerar as its target.** Read the `dn tx/t2/ty sel=` lines. If it does not, those
   reads are n/a, and TA4/TA6/TA7 rest on the 25044 clock and on `t3` / `tw` after the banish.
2. **That the third shade's death ends the banish.** A shade killed by `.die` must reach `SummonedCreatureJustDied` (shown by
   the 25044 line in k3..k3+2.5). The fogs must then go with it (item 3, the fogs' `gone` in k3..k3+2.5).
3. **That Taerar evades while stunned under `.gm on`.** Shown by TA9: the shades are gone, and 24883 is off at b3.
4. **The mark times.** The HP pushes must end before a+139 (Ysondre) and a+141.5 (Lethon, Emeriss).
5. **The wire form of the triggered spells**: Sleep 24778 (C9), the whirl volleys (LE3), 25043 (C22). See SHEET 7.2.
6. **The stand's side** (7.7), and `TargetByName` reaching the dragon from it for the `b3` reads (`sel=no` makes them n/a).
7. **dn-spots: `.respawn` after `.die`** while the event's update sets a dead dragon's respawn time to the maximum (P3).

GO for the first lab run on all five cards.

## Round 1 (first live runs)

The first live runs were on i2, a C++ world, with release trt-0.2.1-a6dc1d3c0-b383b27b03. The run folders are in
`<wow>\source\tortoise-runs\`.

The cause classes are:
- (a) a card bug;
- (b) a module defect the SHEET already lists;
- (c) a new module defect;
- (d) a lab or world problem.

No red was of class (b) or (c). The Mode rows step is the expected red on i2 and is not listed.

Times are i2 local. "a" is the pull mark: the wire line `attack start by <entry> on player`.

### dn-spots (i2-20261122-211128)

- **Spots: four guids n/a.** Class (a).
  - Evidence: the lua line `dn sp52350 found=yes` is at 21:13:29.723, and its mark sp52350 at 21:13:29.724. The found line
    came 1 ms before the window opened.
  - Fix: the mark now comes before the locate loop, so the found line lies inside its window.
- **P1: the entry clauses, red ×4.** Class (d).
  - Evidence: `dn sp52350 entry=14887 cls=boss_ysondreAI` at 21:13:31.608. i2 holds the identity map
    (52350→14887, 52359→14888, 52364→14889, 52357→14890), not the base map the card expects (open check 6.3, 7.8 item 8).
  - Fix: none in the card. the lab reads `variables` 30004-30007 on i2, then either seeds the base map or writes i2's map into
    dn-spots. P2 and P3 passed.
  - Follow-up (the lab’s read, 2026-11-22): the core keeps `variables` in the CHARACTERS database (`ObjectMgr.cpp:513-519`, loaded at
    `World.cpp:2052`); i2_char and w1_char hold none of 30004-30007, so every spawn keeps its own entry, and the identity map seen
    is correct. The world seed `tw_world_variables.sql` (30004 = 14888 ...) sits in a table the core never reads. Fix: Setup reads
    the four with `.variable <index>` ("Variable I value is V" / "Not found variable I"), premise `dn vars read=4`; P1 is now
    `dn spX p1=yes` (the entry equals the variable, or the spawn's own entry when unset). The world seed is a d6 data note,
    not a card matter.

### dn-ysondre (i2-20261122-211504)

- **C4: the two `spell 24813/24814 by 14887` expects.** Class (a).
  - Evidence: the two fogs are seen at 21:18:23.120 (a = 21:18:03.164, so a+20). No spell line exists, because 24813 and
    24814 are triggered with no visual: `Spell::IsNeedSendToClient` (`Spell.cpp:7896-7900`) sends no start or go packet.
  - Fix: the spell expects are gone. The `seen 15224` clause (two guids, `per_unit`, a+19..a+21.5) carries C4.
- **C6: the Dream Fog pick and its `.list auras`.** Class (a).
  - Evidence: the pick got NO MATCH (runner-trt.log 20:18:50-54 UTC, "2 unnamed"). Fog 15224 is NOT_SELECTABLE (33554434).
    The `.list auras` at 21:18:54.714 read the dragon's 25041.
  - Fix: the pick and the read are gone. C6 is now wire `spell 24778 by 15224` from both fogs (`per_caster`, a+20..a+24).
    The aura's casts begin at 21:18:24.140, from both guids.
- **C9.** Class (a), a tighter form.
  - Fix: the clause is now `spell 24778 by 15224 hit on player` (a+20..a+40). It was seen at 21:18:30.153.
- **YS8: Silence 6726, none.** Class (a).
  - Evidence: Silence goes through `SELECT_FLAG_POWER_MANA` (`ys:106-158`). The lead was One, a Warrior with no mana:
    the chat shows Battle Stance Passive at 21:18:27.447.
  - Fix: `party = ["Pali"]` (the Paladin), and the header says so.
- **Fog 2 (C5): the second fog pair fell outside the step.** Class (a).
  - Evidence: the HP pushes ran from a+96 to a+233 (s5/fb at 21:21:56). The second pair is seen at 21:20:23.475, which is
    a+140.3 and inside the HP pushes step. The fa mark at 21:22:19.681 came too late. Item 4 above (the pushes end before
    a+139) did not hold.
  - Fix: Fog 2 now plays before the HP pushes. The SHEET step order is updated to match.

### dn-lethon (i2-20261122-212334)

- **Pull and Fight: aborted, all later steps n/a.** Class (a).
  - Evidence: `wait_for: no attack start by 14888 on player within 15 s` at 21:26:26.428. The west stand landed at z 35.48
    against the dragon's z 52.73 (dz -17.3), on a slope. The melee walk stopped at 21 yd in 2D, inside the hold's reach, but
    at about 26.6 yd in 3D, outside the aggro.
  - Fix: the Setup's side loop (SHEET 7.7). It tries the guid's side first, then the other compass sides, and keeps the
    first landing within 6 yd of the dragon's z. It is a premise (`lv=yes`), on all four dragon cards.

### dn-emeriss (i2-20261122-212724)

- **Pull and Fight: aborted.** Class (a).
  - Evidence: `wait_for: no attack start by 14889 on player within 15 s` at 21:30:15.167. Spawn 52364 walks a path. The
    stand was level (dz -0.76), but the dragon was 57.5 yd off at the pull, and One had closed only to 24.6 yd when the wait
    ran out.
  - Fix: the pull's wait_for and its expect window are now 40 s (a chase).

### dn-taerar (i2-20261122-213102)

- **The evade at a+36, and its cascade.** Class (a), from the slope stand.
  - Evidence: the west stand was at z 159.2 against the dragon's 173.5 (dz -14.3). Arcane Blast 24857 knockbacks
    (21:33:53, 21:34:05) threw One about 90 yd downhill. Taerar chased him, left its home area and evaded: `attack stop by
    14890` at 21:34:18, with the fogs gone.
  - Fix: the side loop, as for Lethon.
  - This one cause made these red or n/a:
    - the C3/C11/C12/TA2 gap anchors (n/a);
    - Banish 1 TA6: no fogs at k3, because the evade removed them and the banish froze the Seeping Fog timer;
    - the Pull forbid: entry 12498 (seen at 3247.2 -3723.5, scale 2) attacked One at 21:34:36 on his walk back. This is
      also a (d) note: trash near the spot, open check 6.8.
- **C4 and C6.** Class (a). The same reds and the same fixes as dn-ysondre.
- **Banish 2 (y0/y1 clauses, the 25044 forbid at 21:38:46, the yell).** Class (a).
  - Evidence:
    - the y0 push at 21:36:44.239 found One asleep (24778 from 21:36:37);
    - `dn y0 sw stop` at 21:36:44.602 never reached the server;
    - a knockback at 44.719 woke him (aura- 24778 at 44.797);
    - his swing hit for 26 at 21:36:46.130, which set off the Self Stun at y0+2;
    - the server's `attack stop by player` came only at 21:36:47.432.
  - Fix: `swing_off` sends the stop again every 0.5 s while the client still has the swing on, for at most 4 s, after a
    0.5 s wait. A normal stop is answered in about 70 ms: lua 21:35:38.910, wire 21:35:38.979.
- **Banish 3: n/a, and TA9.** Class (a), a cascade.
  - Evidence: a second knockback evade at 21:39:09 healed Taerar to full (hp+ at 21:39:10.858), so the push read
    `dn z0 off n=485743`.
  - Fix: the side loop. A level stand keeps a knockback from carrying One out of the home area.

### Reruns

All five cards run again on a C++ world (i2), with these fixes.
- dn-spots P1 stays red until i2's map (open check 6.3) is read and either seeded or written in.
- If the side loop finds no level side at a spot, the `lv=yes` premise names it. That spot's side list is then a lab point.

## Round 3 (the round-2 reds)

The round-2 runs played the cards of 43b5fd00e on i2 (C++) and on w1 (rows). The causes come from the run folders' wire,
lua and trt logs, read against the module source and the rows package. The Mode step that is expected to be red on each
world is not listed. The cause classes are as in round 1, plus (e): the rows differ from the C++.

### dn-lethon, i2 (i2-20261123-002322), HP pushes

- **LE10: the shade's `gone` came too late for the window.** Class (a).
  - Evidence: on all three shades the `gone 15261` line came 2.28 to 2.34 s after the shade's first `spell 24804` line
    (00:28:43.234 to 45.527, 00:29:46.320 to 48.657, 00:30:44.552 to 46.836).
  - The C++ despawns the shade 300 ms after the offering (`ForcedDespawn(300)`). The client's destroy reaches the wire
    about 2 s after that.
  - Fix: the window is now 3.5 s.
- **LE9: `dn hh d=90000`, not 15000.** Class (c). New SHEET line D18; the clause stays red.
  - The cause is in `SummonedMovementInform(FOLLOW)`, which casts 24804. The core calls MovementInform at every update while
    a follow spline is finalized (`TargetedMovementGenerator.cpp:672-674`).
  - So the shade offers once per update, about six times, until its 300 ms despawn: 6 x 15000.

### dn-lethon, w1 (w1-20261123-002316), HP pushes: the z group cannot be judged

- **The rows shade never despawns.** Class (e). New SHEET line D19. No card change.
  - Evidence:
    - 24804 was cast 3084 times;
    - the shade was gone only at the evade (00:30:06);
    - Lethon healed to full (hh d=208188), so the z read gave `dn z0 off n=624562`.
  - The C++ line: `npc_spirit_shadeAI::SpellHitTarget` calls `ForcedDespawn(300)` (`le:105-109`). This queues an event per
    call, and the first one fires.
  - The rows row: event 5503595 (SPELL_HIT_TARGET 24804, repeatable) runs script 5503595. That script is command 18,
    DESPAWN_CREATURE, with datalong 300, which calls `TemporarySummon::UnSummon(300)`.
    - UnSummon sets the timer anew at each call. D18's per-update hit resets it every tick, so it never runs out.
  - The rows fix: make 5503595 not repeatable (event_flags 0).
  - The push cap (420000) stays: a `z0 off` line is the right answer to a dragon healed to full.

### dn-taerar, i2 (i2-20261123-003245), Pull and Fight

- **C9: no Sleep hit on One in a+20..a+40.** Class (a).
  - Evidence:
    - the fogs were seen at a+20 (00:36:10);
    - their 24778 casts found no target until 00:37:36, which is a+106, inside Banish 1;
    - Arcane Blast knockbacks (a+12, a+23, a+37, a+50) and the Roar's fear (a+31) kept One moving;
    - the slow fogs planned a new path at each move (paths of 20 to 80 points over 20 to 116 s).
  - On w1 the same spot gave a hit at a+23.
  - Fix: Taerar's C9 now lives in Banish 1, in the window from the step's start to k3. Taerar is stunned there, so nothing
    moves One, and the two fogs live until k3. The other three dragons keep C9 in the Fight.

### dn-taerar, w1 (w1-20261123-003035), Banish 2

- **The Pull forbid: `attack start by 12498`.** Class (d), handled by the card.
  - Evidence:
    - the Roar's fear (00:33:48) and an Arcane Blast (00:34:01.3) threw One off the ledge (z 174 to 135);
    - Summon Player 24776 (00:34:07.9) brought him back to 3252.0 -3716.6 z 149.7;
    - that spot is 8 yd from the Dreamstalker 12498 (guid 34181, faction 50, respawn 600 s, at 3247.17 -3723.5 149.634);
    - the Dreamstalker attacked at 00:34:08.77.
  - Round 1 saw the same unit (open check 6.8).
  - Fix: when the dragon is found at 52357, the Setup kills the Dreamstalker. It hops to it with `.go creature 34181`,
    picks it by name (three tries), sends `.die` if it is alive, and hops back.
    - A premise `dn ds=` accepts killed, dead, gone or none.
    - All four dragon cards carry this; it only acts at 52357.
    - The card's `trash` names the Dreamstalker.

### dn-emeriss, i2 (i2-20261123-004147), Mushroom

- **EM7: the `go-` came after the window.** Class (a), from one sample.
  - Evidence:
    - d was at 00:48:30.365, and `go+ 180517` at 30.512;
    - the `go-` came at 00:50:36.477, which is d+126.1, about 5 s after the AI's 121 s;
    - mk1 and mk2 both fell at d+118.4, because the evade and the walk home ran long;
    - the window mk2..mk2+6 ended at d+124.4.
  - Fix: the step holds to d+131.5, and the window is mk2..mk2+12.5. The forbid before d+114.5 stays. The step timeout is
    now 240 s.

### dn-emeriss, w1 (w1-20261123-003725), Re-pull aborted

- **The wait for the attack found nothing.** Class (a).
  - Evidence:
    - spawn 52364 walks a path, and Emeriss attacked One at 00:42:24.696, right after `.gm off` (00:42:24.0);
    - that was before the pull's mark pp (00:42:28.5);
    - 25040 plus 25044 then stunned One with 25043 (the trt log: `melee: One is stunned -- waits`);
    - the wait_for after pp saw no attack in 40 s, so rb was never reached and the Mushroom step never started.
  - On i2 the attack came at pp+5, after a walk in.
  - Fix: in the Re-pull the clock is armed and pp is marked before the GM off. Then the GM off, 2 s, the pick, the melee
    hold, and the wait_for after pp. C18's attack window is now 21 s from pp.
  - The Fight's pull is unchanged: there, One is a player 2 s before the pull, and the Setup's `id` premise proves he is
    out of combat.

### What only a live run can prove

- the Dreamstalker kill at 52357: the hop, the pick, the `.die`, the hop back, and no 12498 attack later in the card
  (its respawn is 600 s);
- Taerar's C9 inside Banish 1 on both worlds;
- the mushroom's `go-` in d+119..d+131.5;
- LE10 within 3.5 s on both worlds;
- the Re-pull with an early aggro on w1;
- D19's rows fix (5503595 not repeatable) on w1. D18 stays red on i2 until the module is fixed.

## Round 4 (the round-3 reds)

The round-3 runs played the cards of e3e7d3f5b on i2 (C++) and on w1 (rows); the lab’s report, Round 51. The causes come from the
run folders' verdict, wire, lua, trt and timeline files, read against fork/1181dev. The expected Mode reds are not listed. The
classes in this round: (a) card, (b) module, (c) the rows differ from the C++, (d) tool or trace, (e) bot or party.
dn-emeriss on i2, dn-ysondre on both worlds and dn-taerar on w1 had only their expected Mode red (exit 5).

### dn-lethon, i2 (i2-20261123-030840), HP pushes

- **LE9: `dn hh d=90000`, not 15000.** Class (b), SHEET D18 confirmed; now also module item 11 in 8.2. No card change.
  - Evidence: one shade (guid ...166b) cast 24804 six times in 252 ms (03:14:04.365 to .617), `gone` at 03:14:06.676.
  - The C++: `boss_lethon.cpp:71-75` casts at every FOLLOW inform; the core informs a finished follow at every update
    (`TargetedMovementGenerator.cpp:672-674`), until the shade's `ForcedDespawn(300)` (`boss_lethon.cpp:105-109`).
  - LE10 is green.

### dn-lethon, w1 (w1-20261123-030249), HP pushes

- **LE9: `dn hh d=75000`.** Class (b), the same D18: the rows equal the C++. No card change, no rows change now.
  - Evidence: five 24804 lines in 233 ms (03:06:29.500 to .733), `gone` at 31.834.
  - The rows' follow events 5503591-5503594 are repeatable, as the C++ casts at every update. They become one-shots with the
    module fix.
  - D19 is fixed by 20261119130000: each of the three shades was gone 2.3 s after its first offering, and LE10 is green.

### dn-taerar, i2 (i2-20261123-031828), Banish 3 and Evade: cannot judge

- **The dragon evaded before the z push, so `dn z0 off n=624562` (full health).** Class (a).
  - Evidence:
    - the banish ended by its timer at y1+120 (03:26:36.8, Aura of Nature again);
    - One stood 8 yd east of Taerar on the slope (3246.0 -3724.1 z 149.7, the uz `.gps`);
    - Arcane Blast 24857 at 03:26:48.840 threw him down to 3258 -3790 z 128;
    - Summon Player 24776 at 03:26:55.4 put him by the dragon at 3228 -3751 z 122;
    - at 03:26:59.079 every unit stopped attacking and Taerar ran home to 3301.1 -3732.6 z 174.2, healed to 832750 by 03:27:01.9.
  - The cause is the leash, not the home area (the `.gps` reads Area 438 down there too). `Creature.cpp:2779-2797` and
    `ThreatManager.cpp:322-326`: the dragon evades when it and its victim are both more than ThreatRadius (100 in the lab conf) from
    the combat start for 12 s after the last leash extension.
    - One's swing is off for the pushes: no melee by One from 03:24:36.8 to the evade, so no damage extends the leash.
    - The other source is a chaser standing reached for 5 s (`TargetedMovementGenerator.cpp:414-421`). The last time was about
      03:26:46, and 12 s later the pair was 103 yd from 3301 -3732 z 174.
    - The banish itself extends it (`boss_taerar.cpp:113`), so only the live gaps count: k3 to y1, and y1+120 to z1.
  - Fix (`ta_rehome`): before the y push and before the z push One hops back to the stand with `trtgostand()`. The stand is the
    Setup's level landing 32 yd from the pull point, so the victim is inside the area. The dragon walks back up to him, or its
    Summon Player takes him partway. Banish 1 keeps its start: its C9 needs One by the fogs.

### dn-emeriss, w1 (w1-20261123-031715), Mushroom

- **EM7: the `go-` came at d+126.0, inside the C++ time, but after the marks.** Class (a); the rows equal the C++ (i2: d+126.1
  and d+126.3).
  - Evidence: the Re-pull ended at d+118.3 (mq 03:24:37.974). The step's evade and walk home ran to d+128.8, so mk1 and mk2
    came at 03:24:48.429, after the `go-` at 03:24:45.616. The forbid mq..mk1 caught it, and the expect after mk2 saw nothing.
    On i2 (round 3) the Re-pull ended at d+109.9 and the marks fell at d+120.0, so the clause passed by 6 s.
  - A window cannot count from the death's mark d: a clause's window belongs to the step of its `after` mark and ends with it
    (the lint's window-owner-cut).
  - Fix:
    - the Mushroom step sets mk1 (d+114.5) and mk2 (d+119) **before** its evade;
    - a premise `dn mt early=yes` says the step started before d+121; otherwise the clause cannot be judged;
    - the Re-pull's forbid now ends at its pull clock p (about d+90) instead of rz, so a long walk home cannot put the real
      `go-` inside it.

### What only a live run can prove

- the hop to the stand before Taerar's y and z pushes: no leash evade, and the Banish 2 attack forbid stays green after the hop;
- the Mushroom's windows with the evade after mk2, on both worlds (`dn mt early=yes`);
- D18 stays red on both modes until the module offers once.

## Round 5 (the round-4 reds)

The round-4 runs played the cards of 22078ee11 on i2 (C++) and on w1 (rows); the lab’s report, Round 52. The classes are those of
round 4. dn-emeriss on i2 had only its expected Mode red (exit 5). dn-lethon was not part of the round.

### dn-taerar, i2 (i2-20261123-044300), Banish 2 and Banish 3

- **Banish 2: `attack start by 5314 on player` at 04:49:45.135 (y1+84), then the Emeraldon Oracle 12476 (guid 33213) at
  04:49:46.644, which summoned Phantim Illusions 12898.** Class (a).
  - Evidence: three Arcane Blasts (04:47:12.9, 26.3, 39.8) carried the fight down the slope before Banish 1. The hop to the stand
    (`dn go=sent` 04:48:19.46) left Taerar at the foot (3202.6 -3739 z 127.8) with a 16 s walk up; Summon Player 24776 at
    04:48:25.57 took One back down, so Banish 2 played at 3233 -3749 z 123, beside the Phantim's path and the Emeraldon camp.
  - The round-4 hop failed on C++: it only holds when the dragon's walk up is shorter than the summon's 6 s.
- **Banish 3: no Self Stun, no shades, no yell at z1.** Class (a), the same cause.
  - Evidence: z0 pushed 211802 and landed at 208188 (04:51:02.432); the Oracle's 20664 on Taerar (04:50:58.466, 04:51:09.407)
    healed +929 every 3 s, 209117 at 04:51:04.430, so `.damage 1` at z1 (04:51:07.380) left 209116, above the 25 per cent edge.
- No evade this time.
- Fix:
  - `CAMPS` is a list per spot, one hop each: the Dreamstalker 34181, the Phantim 33284 and the Emeraldon camp at 33213 (33212
    and 33244 stand within 3 yd). At each hop every live unit of the camp's names within 30 yd dies (picks alternate name and
    nearest foe). The premise `dn ds=` stays; `dn dr` records the kills.
  - `ta_rehome` is gone. One's swing is on in the live gaps instead (`ta_swing`, after the t3 and tw reads): damage by One extends
    the leash (`Unit.cpp:833-838`; the `.damage` pushes too, `Commands.cpp:3042`), and step_start stops it before each push.

### dn-taerar, w1 (w1-20261123-044526), Banish 2

- **The forbid on 25044 in y1+1..y1+119 failed: the banish lasted 116.2 s by the wire clock (Self Stun 04:49:22.253, 25044
  again at 04:51:18.477).** Class (d), a lab clock, not the rows.
  - Evidence: the Windows System log has Kernel-General event 1 at 04:50:02: w32time stepped the PC clock back 1960 ms
    (03:50:04.847Z to 03:50:02.887Z). The server's timer runs on a monotonic clock; the wire and Lua stamps are wall time.
    The world log's BOTPERF lines (<wow>/lab-w1/logs/server_2026-11-23_03-41-11.log), every 30 s, have one 26 s gap
    (04:49:38 to 04:50:04, ticks 442 instead of about 482). About 1.9 s more is not explained by a logged step.
  - Round 3 measured 120.0 s on w1 and on i2, so the rows' timer (event 5503582, SET_EVENT_TIMER 120000) matches the C++.
- The hop worked here: Taerar's walk up took 8.3 s and the summon left One at the top; Banish 3 passed.
- No card change. A rerun; a run on the PC should not overlap a w32time sync (or trt should flag Kernel-General 1 in its window).

### dn-emeriss, w1 (w1-20261123-045253), Setup: abort

- **`dn id ok=no` at 04:53:54.737, then no `attack start by 14889` within 40 s of pm.** Class (a).
  - Evidence: Emeriss stood at spot 52364, the Duskwood path. The stand was the west side, 35 yd off her live spot
    (-10433.8 -401.2), so One landed at -10468.8 -401.2: path point 3 (-10467.4 -402.6). She walked onto it (04:53:41.618)
    and took One up at GM off (04:53:51.971).
  - Fix: `PATHS` holds the 17 points of `creature_movement` 52364. At that spot the side loop sorts its candidates by the
    distance from the path, farthest first; from every point of the loop one candidate lies at least 28.8 yd off it. The `sd`
    line records the distance (`path=`). It applies to whichever dragon the shuffle puts there.
- The Mushroom's marks (round 4) were not reached on w1; they passed on i2.

### What only a live run can prove

- the camp sweep at 52357 (`dn dr` names the kills) and Banish 2 and 3 without a third-party attacker or heal;
- no leash evade with the swing on in Taerar's gaps instead of the hop;
- the Duskwood stand off the path (`dn side ... path=`) and `dn id ok=yes` on the first try.

## Round 6 (the round-5 reds)

The round-5 runs played the cards of 2951661a5; the lab’s report, Round 53. dn-taerar i2, dn-emeriss w1 and dn-ysondre on both
worlds had only their expected Mode red (exit 5). The w1 clock held: the world log's `ip_banned` reads keep their 5 s beat
through the fight (06:01:52.063 to 06:02:12.184), and the fogs' 1 s Sleep ticks never lie more than 1.07 s apart.

### dn-taerar, w1 (w1-20261123-055901), Pull and Fight: C11 gap

- **No breath in 06:02:01.149..06:02:05.649; the next one at 06:02:13.640, 20.5 s after 06:01:53.149.** Class (a); the rows
  equal the C++.
  - Evidence: Arcane Blast at 06:01:59.147 knocked One back (`aura- player 24778`, the fogs "no targets" from 06:01:59.706);
    Taerar ran after him (06:01:59.610), stopped for the Roar (06:02:01.093 to 06:02:02.674) and was in melee at 06:02:05.147.
    The breath due at about 06:02:03 found One outside its cone and sent no packet.
  - Cause: 24818's range is self (`rangeIndex` 1), so `CanCastSpell` passes it untested (`CreatureAI.cpp:97-98`) and
    `DoCastSpellIfCan` returns CAST_OK after `CastSpell` whatever that did (`CreatureAI.cpp:168-169`); `ed:111-112` sets the next
    9-11 s. The rows' CAST (AI path, CHECK_RESULT) reads the same CAST_OK, so neither retries.
  - The C++ does the same: i2-20261123-044300 04:47:20.529 to 04:47:40.066 (19.6 s, blast 04:47:26.353, melee again 04:47:33.942)
    and i2-20261123-003245 (20.8 s).
- Fix: dn-taerar's C11 gap is 8..23.5 s (two periods); the lower edge stays. The other dragons keep 8..12.5 s.

### dn-taerar, w1 (w1-20261123-055901), Banish 1: C9

- **No `spell 24778 by 15224 hit on player` in tq..k3 (06:02:16.671..06:02:55.394).** Class (a).
  - Evidence: here the fogs reached One in the Fight (40 hits, 06:01:30.649 to 06:01:58.750). The knockback at 06:01:59 left
    One up the slope; at x1 (06:02:27) each fog's path to him was 67-70 s long (`move 15224 run to 3337.5 -3702.4 144.5 46 pts
    66702 ms`, 06:02:28.577), longer than the banish (k3 at x1+26).
  - i2-20261123-055818 hit in Banish 1 at x1+25, one second inside k3: the round-5 window held by luck on both worlds.
- Fix: C9 on dn-taerar is a `latest` read in Banish 1: the last fog hit on One at or before k3, so the fogs' whole life
  (a+20..k3) counts (a window cannot leave its step: lint `window-step`).

### dn-emeriss, i2 (i2-20261123-060859), HP pushes: EM5 yell 0x

- **`dn sy in=0 pre=0 end` at 06:15:06.998, y1+1.93.** Class (a), exposed by a lab stall (d).
  - Evidence: `.damage 1` was said at 06:15:05.086 (y1 06:15:05.069); the wire has no packet from 06:15:04.346 to 06:15:06.962,
    then the fogs' 1 s Sleep ticks arrive two pairs at once (06:15:06.962, 06:15:07.030). The hit landed at 06:15:06.998 (416374),
    the Corruption 24910 at 06:15:07.093 (y1+2.02, passed). The yell came with the special, after the read.
  - What changed: nothing in the card. The x1 push of the same run took 0.054 s; the round-4 i2 run had no stall.
  - Cause in the card: with tail 1.0 (Emeriss) and 0.2 (Lethon) the yell read ran at p1+1.9 and p1+1.1, before its own window's
    end (p1+2.7); only a fast server hid it.
- Fix: `yell_read` waits for p1+2.8 and, in the three shared push groups, follows the group's own reads (Emeriss' and Lethon's
  aura and health reads keep their times). Ysondre and Taerar already read at p1+3.5.

### Reruns

- dn-taerar on w1 and on i2; dn-emeriss on i2 and on w1; dn-lethon and dn-ysondre on one world each (the yell read moved).
- No new D row: none of the three is a module or rows defect.

## Round 7 (the stale-green rerun)

the lab’s Round 56 played dn-taerar of a5f47d5fa (the card unchanged since 77185deb1, green on i1-20261123-064420 and on w1
w1-20261123-070054) on i1 again: i1-20261123-083127, exit 1, Banish 3 and Evade red.

### dn-taerar, i1 (i1-20261123-083127), Banish 3 and Evade: no banish at z1

- **No Self Stun, no shades, no yell at z1 (08:40:16.337).** Class (a): a camp the Setup did not kill joined the fight.
  - Evidence: the Roar's fear (22686, 08:39:41.053) and Arcane Blast (24857, 08:39:44.557) threw One down the north slope
    (track 3288 -3732 z 173 at 08:39:44.4 to 3239 -3660 z 126 at 08:39:48.9). The Emeraldon camp 33211 / 33227 / 33242
    (0x81bb, 0x81cb, 0x81da; seen at 3242 -3645 at 08:33:40, 105 yd from the spot) attacked One at 08:39:48.678. Its Oracle
    12476 cast 20664 on Taerar at 08:39:53.201, 08:40:05.467 (`aura+ 14890 20664` 08:40:05.581 to 08:40:20.974) and
    08:40:16.904. The `.npc info` at hz read 417203, 929 above the green run's 416274: one tick before the read. z0 pushed
    209015 to 208188 (08:40:11.438); the ticks at about 11.6 and 14.6 lifted him above it, so `.damage 1` at z1 (08:40:16.398)
    left him over 208187 and `event_dragons_of_nightmare.cpp:78-79` (health < 100 - counter * 25) never called the special.
  - The same cause as round 5's i2 (the camp 33213), now from a camp the list did not name. No attack forbid in Banish 3 named
    it (Banish 1 and 2 have one).
  - Not the module: the i1 build between the two runs changed the Naxxramas module only; the green i1 run's knockbacks kept
    One on the ledge.
- Fix (general, not this run's camp only):
  - `CAMPS` at 52357 takes every Emeraldon camp within 45 yd of a point One stood on after the stand in all fourteen
    dn-taerar runs to 2026-11-23 (`track.log`, matched against `tw_world_creature.sql`, map 1): 33211 (33227, 33242; 13 yd),
    33214 (33215, 33246; 29 yd) and 33230 (33231, 33245; 40 yd), beside 33213, 34181 and 33284. No other spawn lies within
    45 yd of those points. The camp loop's cap goes from 120 s to 180 s (six hops, about 90 s measured from three in 36 s).
  - Banish 3 and Evade gets the Pull's attack forbid from vq to e, so a joining camp is named in the step it spoils.
- The four dragon cards share the Setup (the camps only matter at 52357); dn-spots is unchanged.

### Reruns

- dn-taerar on i1 or i2 (C++) and on w1 (rows); the other three dragon cards on one world each (the Setup's camp list).

## Round 8 (the round-57 red)

the lab’s Round 57 played dn-lethon of 42970a482 on the C++ w2: w2-20261123-094000, exit 1, 5/2 (Mode rows expected; HP pushes red).
The same card was green on w1 (rows) in the same round and on i2 / w2 before.

### dn-lethon, C++ w2 (w2-20261123-094000), HP pushes: no 24811 in the ox read, hh d=0

- **Draw Spirit was cast and landed; the reads came late.** Wire: `spell 24811 by 14888 hit on player` 09:43:48.664 (x1 48.514),
  `aura+ player 24811` 48.714, `aura- player 24811` 53.698 (5 s). The `.list auras` (ox) went at 09:43:55, 7 s after x1. h1
  (`.npc info` at l1) read 639562 at 09:43:54, after Dark Offering's `hp+ 14888 639562 (+15000)` at 09:43:51.198, so `dn hh d=0`
  and LE9 red too. Class: card timing.
- **Why late:** One's swing was on. `attack start by player on 14888` at 09:43:05.983, in the Pull's hold after its last action
  (One's selection moved from himself to Lethon 106 ms before; no card or melee-hold action there; the source is a client
  question, see the read). One slept under the fogs' 24778 (trt: `melee: One is stunned`), so every Attack press of the stop
  loops was refused by his own state: `dn sw stop` 09:43:35, `dn x0 sw stop`, `dn x1 sw stop`, and each loop ran its whole 4 s.
  The swing ended only at the ox read's self-pick: `attack stop by player` 09:43:54.564, 33 ms after `self` (One still asleep).
  He landed no swing in those 49 s. The greens had `sw none` at every stop.
- Fix (general, every dragon): `back_off` and the stop after each push press once, then self-pick while the swing is still on
  (a friendly selection ends the attack in any state; at most 2 s, nothing when the swing is off) and pick the dragon again.
  Lethon's one-point pushes read at once (Draw Spirit stuns One there, so no press can stop a swing): h1 at about p1+0.5, before
  the offering at about p1+2.6; the aura read at about p1+1.6, inside the 5 s stun; its self-pick ends a swing still on.
- Regenerated: all four dragon cards (the shared stop); dn-spots unchanged.

### Reruns

- dn-lethon on a C++ world (w2 or i2) and on w1 (rows); dn-taerar, dn-emeriss, dn-ysondre on one world each (the shared stop).
