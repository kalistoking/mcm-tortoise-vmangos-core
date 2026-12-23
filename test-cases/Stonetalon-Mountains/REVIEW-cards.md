# Stonetalon Mountains card review (tc/sn-sheet from cdfc0a8e8), 2026-11-10

Scope: the two cards built by `test-cases/Stonetalon-Mountains/sn_cards.py`:
- sn-piznik-ore: as built Setup, Accept, Wave 1, Wave 2, Wave 3, Ore, Cleanup; after the fixes Setup, Accept, Faction, Wave 2, Wave 3, Ore, Cleanup;
- sn-piznik-lost: as built Setup, Accept, Lost, Gone, Back, Cleanup; after the fixes Setup, Lost, Gone, Back, Cleanup.

Both play One, the level 60 Human Warrior, alone. They were checked against:
- SHEET.md sections 1, 4, 5, 5.1, 7, 8.3 and DECISIONS;
- `agent-wiki/gaps-checklist.md` (its 12 questions, the lead's faction included) and `card-format.md`;
- the module's C++ (`fork/1181dev:modules/mod-zone-stonetalon-mountains/src/stonetalon_mountains.cpp`, `sn:` below) and the core's
  `TemporarySummon.cpp`, `Creature.cpp` (`GetAttackDistance`, respawn), `CreatureAI.cpp` (assistance) and the EventAI rows of the mine's kobolds;
- the spawn rows round Piznik (`tw_world_creature.sql`: every Digger 3999 and Overlord 4004 within 55 yd, with their distances to his
  spawn, the old hop point, the two wave spots and the summons' home);
- benilla's chat for kills (`benilla-protocol/src/messages/combat_log.rs:258`: "You have slain %s!" and "%s dies." both come for one
  kill), its follow rule (a hostile creature is no follow target) and `TargetNearestEnemy`;
- the judge in `crates/trt/src/testrun/` (card.rs for `melee`, `walk_to`, `wait_for ... mark`; wire.rs for the `move`, `attack` and `coord` forms);
- the model review `test-cases/Redridge-Mountains/REVIEW-cards.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks (dist `trt-0.2.0-4a60a943-beb71828b2`), after the fixes:
- `sn_cards.py --check`: up to date, 2 cards. The generator, the cards, the SHEET and this file are LF (0 CR).
- `lint-cards test-cases/Stonetalon-Mountains`: 2 cards, 2 clean, 0 errors.
- `play --dry`: both cards resolve ("self-contained", precondition `lab=false`). Steps: ore 8, lost 6 (one written by trt each).

| card | as built | after the fixes |
|---|---|---|
| sn-piznik-ore | **NO-GO** (F1: GM reads stand between the accept and the defence while wave 1 kills Piznik in seconds; F2: the defence's FollowUnit is refused on a hostile kobold; F3: the kill count doubles, so the defence stops after half the kills) | **GO** for the first runs. Rows: red at Accept (PZ3) and Faction (PZ1, PZ2) today; the wire wait for wave 2 ends the run and Wave 2, Wave 3, Ore read cannot judge. |
| sn-piznik-lost | **NO-GO** (F5: PZ4's clauses look after the step in which the move and the attack happen, and read red on C++; F6: the death can come before the step that waits for it; F7: the hop away lands beside an Overlord) | **GO** for the first runs. Rows: red at Lost (PZ3, PZ4) today; the wire wait for the kobolds' attack ends the run and Gone, Back read cannot judge. |

Settled by the reviewer on 2026-11-10 and written into the SHEET (header, 1.6, 3, 8.3, DECISIONS, Counts): the lead is One; D7 (the rows'
FAIL_QUEST fails the whole group, the C++ only the starter) is a recorded divergence; D8 (the rows' clock shape) is accepted.

---

## 1. Findings and fixes

### F1 (blocker, sn-piznik-ore Accept and Wave 1, C++ mode). The defence came after the GM reads
- As built, the Accept read `.npc info` with GM on (pick, `.gm on`, the `.gps` barrier, `.npc info`, the bit read, `GM_OFF`, the quest
  read) and held to acc+8 before Wave 1's defence began.
- Wave 1 appears 27-31 yd west and walks to Piznik at walk speed. Its kobolds take him at 18 yd (`detection_range` 18 against level 20)
  some 6-8 s after the accept. Two of them deal about 35 damage a second after his 852 armor, so his 532 hp last 15-20 s.
- **Effect:** One starts to fight at about acc+9 with the defence's own walk still to come. Piznik is in combat from about acc+7 (the
  clock stops, every later stage is late by the whole fight) and may die before One gets there (the card then reads red at Wave 1).
- **Fix:** the defence starts at the accept (Accept: accept, the pick cleared, the melee hold, the defence). PZ1 and PZ2 move to a new
  step Faction, read once wave 1 is dead: nothing restores faction 495 or the flags before the credit (`sn:126-128`).

### F2 (blocker, sn-piznik-ore all stages). FollowUnit on a hostile kobold is refused
- `trtkill` walked One to a kobold out of reach with `FollowUnit('target')`. The 1.12 client (and benilla) refuses a follow on a
  creature whose reaction is below friendly: "invalid follow target". One stood still, and `AttackTarget()` out of reach only gives
  refused swings.
- **Effect:** One meets the kobolds only when they come to him; a kobold that takes Piznik first is never met.
- **Fix:** the Blasted Lands pattern. The runner's `{ melee = true }` hold turns One and walks him in; the tick `trtdef()` keeps a
  living kobold of the waves within 30 yd as the target (`TargetByName` over the three names; any other target is cleared) and
  presses `AttackTarget()` once per swing in reach; `SWING_SETTLE` and `{ melee = false }` end each stage.

### F3 (high, sn-piznik-ore all stages). The kill count doubled and counted the mine's kobolds
- `trtK` counted every `CHAT_MSG_COMBAT_HOSTILE_DEATH` line with "Windshear" in it. One kill by One prints two such lines
  ("You have slain Windshear Vermin!" and "Windshear Vermin dies."), and the mine's Diggers and Overlords are Windshear too.
- **Effect:** `defend(2)` ended after the first kill and `defend(3)` after the second; a kobold stayed on Piznik and paused his clock.
- **Fix:** only the "X dies." line of a wave name counts (Vermin, Tunnel Rat, Geomancer).

### F4 (high, sn-piznik-ore Wave 1 to Ore). Piznik's death read red, not cannot judge
- No step had a premise that Piznik lives. A death fails 1090 and ends the event: Ore's "open" and "complete" would read red on a
  world whose module is right.
- **Fix:** a premise forbid of wire `hp- 4276 0/` in every event step (`piz_alive`).

### F5 (high, sn-piznik-lost Lost, C++ mode). PZ4 was looked for after it happened, and judged by a halt
- The summons' move is ordered in `JustSummoned` (`sn:63-67`), at the accept, and they take Piznik at about acc+6..8; both fall in the
  Accept step. The as-built clauses were windowed after Lost's `s2` (about acc+12).
- `move 3998 stop at` is the wire's form of a halt in place (wire.rs:435), not the arrival at the point, and its presence says
  nothing about the point. `attack start by 3998 on ` matched any victim, One included.
- **Fix:** from the accept, the summons' own move to the point: `move 3998 <walk|?walk|run|?run> to 959.9 -261.4` (the end point at
  one decimal, as `coord` writes it, a tenth either way), the same for 4001, within 5 s; `attack start by 3998 on 4276` and
  `by 4001 on 4276` within 30 s.

### F6 (high, sn-piznik-lost Accept and Lost). The death could come before the step that waits for it
- Lost's `wait_for hp- 4276 0/` and its premise counted from `s2`. With the Accept's GM reads and the hop, `s2` came at acc+12 or
  later, and the death comes at about acc+20..25; a slow hop puts it before `s2`, the premise misses, and the step is cannot judge.
- The as-built Accept also read PZ1 / PZ2 with GM on while wave 1 walked in, and held a premise that 1090 had not failed, which the
  quick death could trip.
- **Fix:** the accept is folded into Lost; the death is waited from `acc` and its mark `d` is the wire line's own time. PZ1 and PZ2 are
  judged in sn-piznik-ore only (the SHEET says so).

### F7 (high, sn-piznik-lost Lost). The hop away landed beside an Overlord
- The `.go xyz` point (955, -297) is 1.9 yd from Overlord 29647's spawn (wander 5 yd); the 40 yd sweep from Piznik reaches it only
  by 35.2 yd (3D, no line of sight), and it comes back 300 s after the Setup while One stays till about Setup+400. Diggers 29601 and
  29603 stand 17-20 yd from the point, outside the sweep. Whether the south corridor joins the mine was not checked, and a hop is
  not a player's way away.
- One standing by Piznik is no answer either: after his death the kobolds evade to their home 3.9 yd from him, and One within their
  5 yd aggro (level 60 against 19-21) would take them into a new fight and restart their 120 s, so PZ15 would read red.
- **Fix:** One waits by Piznik until wire `attack start by 3998 on 4276` and `by 4001 on 4276` (they take him at 18 yd, before they
  are within One's 5 yd; in combat they take no aggro by sight), then walks west along their own corridor to (944, -262): 16 yd from
  their home, 10.3 yd from Digger spawn 29634 and 20.6 yd from 29630 (asserted in the generator). Premises: the walk's `reached`
  (trt.log), and no `attack start by 3998 / 4001 on player` from the accept to the death. The floor table `sn_floor.tsv`, which only
  served the hop, is removed.

### F8 (medium, sn-piznik-ore Wave 2 to Ore). The windows summed the pauses of all stages
- Each stage was timed from the accept (`e60` = acc+59, `e120` = acc+119, the credit within acc+225), so wave 3's 45 s and the
  credit's 45 s had to hold the pauses of every earlier fight. The SHEET planned stage-relative windows (w2+60.., w3+60..).
- **Fix:** wave 2 is a wire wait after acc+59 marked by its first `seen 3998` line (`w2`); wave 3 hangs on wave 2 (`e120` = w2+57, a
  wire wait for `seen 4003`, `w3`); the credit hangs on wave 3 (open at w3+56, complete within w3+105). Each stage allows 45 s of its
  own fight's pause. The Lua stage clocks are stamped a poll after the line, so the lower bounds stand 3 s short of 60 s.

### F9 (medium, both cards). The sweep's premises were dropped; the mine could still join the event
- `sweep, _ = SC.aoe_at(...)` threw the Diggers' death premise away.
- The sweep leaves Digger 29619 (41.1 yd from Piznik) and Overlords 29660 / 29662 (42.5 / 47.6 yd). Wave 3's Geomancer, like the
  Diggers and Overlords, flees at 15 % for help (EventAI, 30 yd), towards that end of the mine; at faction 495 Piznik is their enemy.
- **Fix:** the sweep's premises are kept, and every event step has a premise forbid of `attack start by 3999 on 4276` / `by 4004 on
  4276` (`mine_off`): a mine kobold on Piznik makes the step cannot judge, not a late red.

### F10 (low, sn-piznik-ore Cleanup). The turn-in click could stop the run
- After the fights One can stand some 30 yd west; a `click` out of reach stops the run.
- **Fix:** a `walk_to` back to Piznik's side before the pick and the click.

## 2. The builder's deviations

| deviation | verdict |
|---|---|
| sn-piznik-lost leaves by one `.go xyz` hop to the south corridor | Rejected (F7): beside an Overlord, outside the sweep's Diggers, connectivity unknown, not a player's act. Replaced by a walk west once the kobolds fight Piznik. |
| The stage windows hang on the accept clock (e60 / e120) | Replaced (F8) by the stage-relative windows the SHEET planned, marked by the wire lines themselves. |
| The kills counted from the client's kill messages | Sound in principle; the count doubled and took the mine's kobolds (F3), fixed. |
| PZ4 judged by the presence of `move 3998 stop at` | Replaced (F5): a `stop at` is a halt, not the point; the move's end point is judged instead. |
| A Cleanup step in each card (turn-in, abandon), not judged | Sound: a rerun starts clean; the ore turn-in now walks back first (F10). |
| PZ1 / PZ2 read a few seconds after the accept | Moved (F1) to after wave 1 in sn-piznik-ore and dropped from sn-piznik-lost (F6). |

## 3. Checked and sound
- **Lead One** (gaps question 12), settled by the reviewer 2026-11-10: quest 1090 has RequiredRaces 0, Piznik is faction 35, the chain is
  Ratchet's (neutral); the cards' header and the SHEET say why One leads and that a Horde lead would play the same steps.
- **W2:** `.npc aiinfo` with Piznik selected, the class as a premise against `npc_piznikAI` / `ReactorAI` / `CreatureEventAI`.
- **The Setup:** one hop, god mode, one `.aoedamage 5000 40` at Piznik (3D, no line of sight, so the two Diggers 18-22 yd above are in
  reach), the same-level `.gps` premise, Piznik alive / full / near / idle, his npc flags and faction; `quests_absent = [1090]`.
- **The quest log reads:** `GetQuestLogTitle`'s isComplete 1 / -1 for complete / failed; the unit-flag bits by `math.mod(math.floor())`
  (Lua 5.0, no bit library).
- **PZ3:** wave 1 on the first out-of-combat update after the accept (`sn:102-107`): `seen 3998` / `seen 4001` within 3 s.
- **PZ5:** `AttackStart` returns in the event (`sn:89-95`): `attack start by 4276` forbidden in every event step of both cards.
- **PZ10:** `RestoreFaction` and PVP off at the credit, IMMUNE_TO_NPC left off until the respawn (as the code stands, SN2 item 5).
- **PZ15:** `TEMPSUMMON_TIMED_OR_CORPSE_DESPAWN` 120000: the timer runs only out of combat and starts again in each fight; after the
  death the kobolds evade and go 120 s later. Window d+98..d+200.
- **PZ12:** respawn 300 s (`cre`), after the corpse's decay; window d+289..d+331, then faction 35, npc flags 2, pvp 0 / imm 1
  (`JustRespawned`).
- **Every window inside its step**, every mark set by the act (`acc`, `e60`, `w2`, `e120`, `w3`, `c`, `wk`, `d`, `g0`, `r`); lint
  clean, no window-clipped or window-owner warnings.
- **The rows expectations** match today's rows (no hook, no start script, `ReactorAI`): red at the first event step, then cannot
  judge; green after `sn-rows`.
- No task ids in the generator's code or comments; `depends` names the module, `rows:sn-rows` and `trt:crates/trt/`.

## 4. Left open for the first runs
1. The pauses: the seconds from acc to w2, w2 to w3, w3 to the credit, and Piznik's time in combat in each (SHEET lab point 1). The
   windows allow 45 s per stage; widen from the first C++ run if One's defence lets a kobold reach him for longer.
2. The defence: that `TargetByName` over the three names finds each stage's kobolds within 30 yd, the melee hold walks One in, and
   the "X dies." lines count the kills (the `until` ends on them; without them it runs to its cap, which is harmless but slow).
3. The summons' move line: the mode word and the end point as written (`move 3998 walk to 959.9 -261.4 ...` expected); whether the
   path's last point sits on the asked one.
4. sn-piznik-lost: that both kobolds take Piznik before they come within 5 yd of One, the death's time (expected acc+15..25), and that
   the walk to (944, -262) is `reached` and draws nothing onto One.
5. `.aoedamage 5000 40`: which Diggers and Overlords die; that Piznik stays full.
6. The mine's respawn 300 s after the Setup (plus the corpse's decay): before the credit only if the stages pause long; the `mine_off`
   premise then makes the step cannot judge.
7. Corpse decay on the lab worlds (`Corpse.Decay.NORMAL`): the PZ12 window assumes the respawn at about d+300.
8. The `.npc aiinfo` class strings per world (namespace and MSVC `struct ` prefix): the premise matches by substring.
9. The "Unit Flags" values per state (the cards read bits only).

## 5. Running split
One file per card, run on a C++ world (i2 / w2) and on a rows world (i3 / w1, after `sn-rows`): four runs in all. Per world, one after
the other, never in parallel (one Piznik):
1. sn-piznik-ore (about 5.5 min; Piznik lives);
2. sn-piznik-lost (about 6.5 min; Piznik is dead 5 minutes, then back).
Across worlds the runs share nothing (map 1 is per world) and may run in parallel.
