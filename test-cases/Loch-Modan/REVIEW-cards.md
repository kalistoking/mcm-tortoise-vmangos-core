# Loch Modan card review (tc/lm-cards from da766d909), 2026-11-11

Scope: the three cards built by `test-cases/Loch-Modan/lm_cards.py`:
- lm-excavation: Setup, GM pass, Trigger, Fight, Turn-in, Respawn;
- lm-shipment-lost: Setup, Accept, Away, Back;
- lm-shipment: Setup, Accept, Path, Ambush, End, Turn-in.

All three play One, the level 60 Human, alone. They were checked against:
- SHEET.md (all sections: the mechanic rows W, AT, MI, Q and D, the card plan 5.1, the decisions, the open checks and the lab points);
- the module's C++ (`fork/1181dev:modules/mod-zone-loch-modan/src/loch_modan.cpp`) and the core's `ScriptedEscortAI.cpp`, `Creature.cpp` (the aggro distance) and `ScriptedAI.cpp` (an escort's own aggro);
- the fork's SQL by `git grep` and the base dumps: `script_waypoint` 1379 (the 24 points), `creature` round the camp, the walk-in spot, the away spot, Miran's path and Ironband, with their templates and `faction_template` rows;
- the judge in `crates/trt/src/testrun/` (judge.rs: `is_fight`, the swing clauses, `MARK_LEAD_MS`; card.rs: `melee`, `face`, `aim`; wire.rs: the move word and `NEAR`);
- the Swamp of Sorrows escort review (`fork/tc/cards-new-way:test-cases/Swamp-of-Sorrows/REVIEW-cards.md`) and the Thunder Bluff and Undercity reviews.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `lm_cards.py` then `lm_cards.py --check`: up to date, 3 cards (a second run writes nothing). The generator, the cards and this file are LF (0 CR).
- `lint-cards test-cases/Loch-Modan`: 3 cards, 3 clean, 0 errors (teleport-floor: 6 points checked).
- `play --dry` (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`): all three resolve ("self-contained", precondition `lab=false`). Steps: excavation 7, lost 5, shipment 7 (one written by the runner each).

| card | as built | after the fixes |
|---|---|---|
| lm-excavation | **NO-GO** (F1: the Fight step is a fight with no melee hold, so a range or facing refusal against the moving ambushers reads red on C++) | **GO** for the first runs. C++: every judged step green. Rows: Trigger and Turn-in declared; Fight and Respawn cannot-judge by their premises. |
| lm-shipment-lost | **GO**, with F3's trash reason wrong | **GO** for the first runs. C++: green. Rows: Accept declared; Away and Back cannot-judge. |
| lm-shipment | **NO-GO** (F1: the Ambush fight has no melee hold; F2: hostiles stand on Miran's path and nothing keeps him alive) | **GO** for the first runs, with the guesses of section 4. C++: green. Rows: Accept declared; the rest cannot-judge. |

---

## 1. Findings and fixes

### F1 (blocker, lm-excavation Fight and lm-shipment Ambush, C++ mode). Two fight steps with no melee hold
Both loops ran as `until(trtft(...), face = true)`, and the face turned the step into a fight (`judge.rs` `is_fight`). Each tick did an `AttackTarget()` with no walk-in:
- At the camp the two ambushers and Saean stand 4.7-8.5 yd from One's stop and move between Miran, Huldar and One.
- The raiders spawn 14 yd ahead of Miran and run to him.

So every swing at a unit out of reach or behind One is a "swing refused: range / facing" line. In a fight step that line is a red clause on C++.

Fix:
- `{ melee = true }` comes right before both loops. The hold faces One to the target, walks in by 8 yd legs and steps back. It follows the target that `trtft` picks.
- The loops' `face = true` is dropped (the hold makes the turns).
- The Ambush says `{ melee = false }` after the clock k, before One follows Miran again, so the follow draws no refused swing. The excavation's hold ends with its step, and the loop ends only when no hostile is left.
- `trtft` now clears the target on a tick that finds no subject. Otherwise a neutral Mangy Mountain Boar (19.9 yd from point 19), found by the nearest-enemy key, would draw the hold to it.

### F2 (blocker, lm-shipment Path, Ambush and End, C++ mode). Miran's path is not clear, and nothing kept him alive
SHEET 1.2, 5.1 (the trash line) and MI4 say nothing hostile stands by the path. The spawns say otherwise. Distances are measured from the 24 points of `script_waypoint` 1379, 2D, at 2.5 yd/s from the escort's start:
- Thragomm 7170, Haren Swifthoof 2478 and Gradok 2477 (guids 9205, 9203, 9204), faction 83, the Horde, L19-21, stand 3.1, 7.3 and 4.1 yd off the road between points 3 and 4, at about yd 101-105 (45 s in).
- Cliff Lurkers 1184 (guids 9200 and 9193), faction 22, L13-14, stand 0.6 and 5.4 yd off it between points 6 and 8, at about yd 142 and 160 (60-66 s in).

These units are hostile to Miran (faction 1618 is hostile to the Horde and to monsters), and an escort attacks hostiles inside his attack radius on his own. Three L19-21 units can kill a 722 hp Miran alone. The old follow tick only followed him, so a C++ run could lose the escort on its way, and that would read as red: a failed quest, a missing 510.

Fix:
- **The defence (new 392-399).** `trtkm(df)` with `df` true does what the escort's player does. When Miran is in combat, One assists him (takes Miran's target), follows that target and swings. When it is dead, he follows Miran again.
  - Path's two loops and End's last leg use it.
  - Ambush's follow loops stay plain. The Ambush is a fight step, so a swing at range there would count against the card, and the raiders are the only fight there, under F1's hold.
  - Path's last loop ends at acc + 90 **and** out of combat (at most 110 s), so no swing of One's runs into the Ambush step.
  - A record, not judged: `lm defended=N`, the count of foes One took on.
- **Miran's death is a premise (new 316-319).** A premise forbid on `hp- 1379 0/` sits in each step, inside the step's own marks (lint's window-step rule): Path s2 to pqe, Ambush s3 to k8, End s4 to h28. End's window stops at h28 so that his despawn after point 24 cannot trip it. A dead Miran makes the step cannot-judge, not red.
- `TRASH_WHY_SHIP` (new 525) replaces the wrong reason on both shipment cards and names the units. The header says what the fights cost. Path's timeout goes to 240 s and the estimate to 450 s.
- MI5's FALLBACK window (510 at acc + 100..200 s) still holds with the fights: 135 s of walk plus about 20-30 s of fights.

The SHEET's lines (1.2, the 5.1 trash line, MI4 and lab point 7) are not this generator's to change. They are recorded here for the SHEET's owner.

### F3 (minor, lm-shipment-lost). The trash reason, and the escort's exposure
The card shared the excavation's reason. It now carries `TRASH_WHY_SHIP`. The quest fails about 25 s into Miran's walk:
- One runs north-east at 7 yd/s while Miran walks south;
- the 100 yd come at about acc + 22;
- the next 5 s check fails the quest.

That is before Miran reaches the Horde's three, 45 s in, and the header now says so. A fail held off by a fight is left to the lab (section 4). No death premise is put here: after the fail Miran vanishes (`DisappearAndDie`) far beyond the wire's 60 yd `NEAR`, and before it nothing hostile reaches him.

### F4 (minor, all three). The excavation's trash reason and the prose
- The excavation's reason now speaks of One's walks and its own subjects only.
- The prose named the tool ("(trt walk)"). It now says "(on foot)".

---

## 2. The builder's points

Each one is accepted:
1. **`trash = "n/a"` with a `trash_why`.** Lint rejects "none", and the reason is in `trash_why` (now correct, F2/F3).
2. **AT5/AT6 run from the walk's start w to t4/t8, and MI6/MI9 from the step's start to amb4.** The trigger fires at the sphere's edge, about 20 yd before the stop, and the raiders come with 510, before the clock trtAmb is taken. Both marks of each window are in the step, so these are the honest windows.
3. **MI10's 511 window is -3..+4 around k.** k is the chat death event, or the first empty tick (at most a tick after the death and a corpse-pick late). -3 covers a late k, and +4 covers the say's delay.
4. **AT11's 62 s respawn window** (k + 285 to k + 347), with the chat death clock and the fight loop's fallback. Saean respawns 300 s after his death (`cre`), and the window covers a k up to 3 s late on either side.
5. **Saean's faction read may land after his death.** `.npc info` on his corpse (picked by name) still shows 54. The temporary faction holds to the respawn (`TEMPFACTION_RESTORE_RESPAWN`).
6. **The excavation Turn-in's premise is only "Huldar idle and near", so it is red on rows.** This matches the SHEET (Q3, D1: on rows 273 never completes, so it cannot be turned in), and the card declares it for i3 and w1.
7. **Deaths are read from CHAT_MSG_COMBAT_HOSTILE_DEATH, and the 1936 speaker from arg2.** Both are unverified on benilla. The death clocks have the empty-tick fallback. The speaker clause is a lab point (section 4).
8. **Miran's rows check is a position-based "moved" at 40 s.** On C++ the walk is about 94 yd of path by then, about 80 yd straight from the spawn, far over 30 yd. On rows he stands, and One beside him stays under 30 yd. The defence starts only when Miran fights, about 45 s in, so it does not move One before the read.
9. **The camp `.go xyz` floor hint is 303.4.** `lm_floor.tsv` says 303.418, and lint's teleport-floor is clean.
10. **The excavation Respawn wait is skipped when no hostile was met (`trtHost`).** Then the Fight step's death premise makes Respawn cannot-judge, so no 5 min wait is spent on rows.

---

## 3. Checked and sound

- **Coverage.** Every SHEET clause the cards claim (W2, AT1, AT2, AT4-AT6, AT11, Q3, MI1-MI3, MI5-MI7, MI9-MI14, Q4) is judged by a clause in its step and window, on both modes.
  - expect_fail goes only on i3 and w1: excavation Trigger and Turn-in, Accept on both shipment cards.
  - Module defects are in prose only.
  - No `rows:` depends.
  - The rows not covered are named in each header (AT3, AT8-AT10, AT12, MI4, MI8 recorded, MI15-MI19).
- **Windows, by hand.**
  - Every window's start and end marks are set in its own step, except premises that read an earlier step's record mark (`mv`), as the judge allows.
  - The one chat forbid (Away: no 498) has a `.gps` probe (`pg`) inside it.
  - The Path forbids read the step's own Lua record (`pq`).
  - The GM pass forbid is a wire forbid (`seen 1981`) and needs no probe.
- **wait_for.** The cards wait only for GM replies both modes give: `npcFlags: `, `Faction: `, `AIName: ` and `X: `. They wait for no module line.
- **GM and god.**
  - `.god on` is said once in Setup and never undone.
  - `.gm off` and `.gm visible on` are followed by 2 s before anything that needs One seen.
  - The Lua record is re-armed at each card's own moments: `trtwatch()` at the accept and at the walk-in, `trtDf`/`trtDN` at Path's start.
- **Reads.**
  - Quest state is read both ways: `.quest status` for the server, and the quest log for what the client shows.
  - Gossip lists step by 2.
  - benilla's quest frames and say texts are records or unverified clauses, named as such.
- **Spots, in 3D, against nearby hostiles** (level 60 aggro, the 5 yd floor at a 40 level gap):
  - the walk-in spot S, the stop T, the camp, MID and Ironband's stand are clear;
  - the away spot has a Threshadon at 34 yd, which is harmless.
- **Lead faction and Setup.**
  - Each card has its lead faction line: One, Alliance, by the quests and Ironforge's NPCs.
  - Setup is the shortest legal way: one hop, two for the excavation's giver, then god mode, the premises and the AI reads.
  - The judged parts are a player's: the dialogs, the walks, the follow, the fights and the turn-ins.
- **End's shot.** End's `face` is a lone face, so it is not a fight for the judge, and the swing rule does not apply to the defence's swings there. The `CameraZoomOut` after it, right before the shot, follows the face-resets-zoom rule.

---

## 4. Left open for the first runs

1. **MI3/MI13 `move 1379 walk to`.** A unit whose walk state the tap is never told is written `?walk`, and the clause would miss it. Miran's create block should carry the state (`Start(false)` sets walk mode). If a C++ run shows `?walk`, widen the clause with `any`.
2. **benilla's texts, unverified.** The CHAT_MSG_COMBAT_HOSTILE_DEATH clocks, 1936's sender in arg2, the monster-say patterns and the quest frames' titles.
3. **The path's fights.**
   - Whether the Horde's three and the Cliff Lurkers fight Miran, and how long: read the `lm defended=N` record and the wire's `attack start by` lines.
   - Narrow MI5/MI11 from those fights.
   - If a fight ever outlasts Path's 110 s cap, the last loop needs more time.
4. **lm-shipment-lost.** Whether the fail comes before Miran meets the Horde's three (expected at about acc + 25-30). If he fights first, the lost check waits for the fight's end, and "lm q=failed" at l + 15 may come late.
5. **AT6's targets** (lab point 4).
6. **AT11's `seen 1380`.** The corpse's decay and the respawn's create should give a `seen` in the window.
7. **SHEET lab point 7 (path hostiles) is answered by F2.** The SHEET's 1.2 and MI4 still say the path is clear.

---

## 5. Running split

The three cards share the camp and Miran, so on one world they run one after the other: lm-excavation first (Miran must not be escorting), then lm-shipment-lost, then lm-shipment. Across worlds they run in parallel. About 9 min, 5 min and 7.5 min.

---

## Round 2 (first runs: lm-excavation i3-20261114-092057 / w2-20261114-092054, lm-shipment-lost w1-20261114-093058 / i2-20261114-092421, lm-shipment w1-20261114-093407 / i2-20261114-093825), 2026-11-14

Each red or cannot-judge verdict, with its class: (a) card defect, fixed in lm_cards.py; (b) rows defect; (c) module defect; (d) lab or timing effect. No rows defect was found in these cards.

### lm-excavation Trigger AT6, both modes red: (a)
The ambushers come into sight already fighting. The create packet carries the victim, so the wire has `seen 1981` and `target 1981 -> X` with no `attack start by 1981` (C++ 09:22:40.835, rows 09:24:20.655). Fix: per ambusher (per_caster), `target 1981 -> `, or `attack start by 1981 on ` or `melee by 1981 on `. At least 2, from the walk's start to t+8.

### lm-excavation Respawn AT11, both modes red: (a)
The client still holds the corpse, so the respawn comes back as the same guid: `hp+ 1380 218/218 (+218)`, not a new `seen`. On C++ he died at 09:22:50.384 and was back at 09:27:50.128 (+299.7 s); on rows he died at 09:24:36.095 and was back at 09:29:36.086. Both returns fall inside rw..rw+62. Fix: expect `hp+ 1380 218/218`, or `seen 1380 `.

### lm-excavation Fight on C++, swing refused: (a)
The fight tick called AttackTarget whenever One was out of combat, at any distance: `attack start by player on 1981`, then `swing refused: range` at 09:22:54.919. The rows run had one too, at 09:24:36.200. The escort's defence did the same in lm-shipment Path, not judged there: w1 09:35:56.8 and 09:36:17.9; i2 09:42:10.9, 09:42:31.1 (range) and 09:42:33.15 (facing).
Fix: a tracked swing state (PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT; AttackTarget toggles it). The swing starts once, and only after the target has stood within 9.9 yd (CheckInteractDistance 3) for a second. Until then, the melee hold or the follow walks One in. The gate resets on every new pick.

### lm-shipment-lost Back MI14, rows red: (a), not a rows defect
The fail clock f is the quest log's event, and it comes 7-12 s after Miran's despawn on both modes:
- rows: gone at 09:32:18.8, back at 09:33:16.094, which was f+48, while the window opened at f+50 (09:33:18);
- C++: gone at 09:35:46.3, back at 09:36:44.077, which was f+53 (green only by 3 s).

Fix: the window is f+35..f+91. One reaches the camp at about f+44.

### lm-shipment Ambush MI9, both modes red: (a)
The raiders come into sight already on Miran: `target 2149 -> 1379` for both guids (w1 09:37:41.517 and .567, i2 09:44:20.505). Fix: per raider (per_caster), `target 2149 -> 1379`, or `attack start by 2149 on 1379` or `melee by 2149 on 1379`. At least 2, from the step's start to amb4.

### lm-shipment Ambush MI10, both modes red (missing from the lab summary): (a)
Miran said 511 at 4.1 s (rows, 09:37:56.951) and 5.2 s (C++, 09:44:35.174) after the second raider's death; k is 0.1-0.4 s after the death. Fix: the window is k-3..k+8. The read comes at k+9, and the following mark moves to k+10. MI13's move window is now k..k+10.

### lm-shipment End, by eye: green on both
Both shots/01-mr.png show Miran under the excavation tent, his bubble "Ah, here at last!..." and the quest "(Complete)".

### Left open for the lab
- The swing state assumes that benilla sends PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT on each auto-attack switch.
- MI14's wider window could pass falsely if Miran never despawned and One merely saw him again on the way back. MI14's FAILED read and the `npcFlags: 2.` clause still frame it.
- Order: lm-excavation, then lm-shipment-lost, then lm-shipment on one world.

## Round 3 (from the round 2 runs: lm-excavation w1-20261114-101935 / i2-20261114-101940, lm-shipment-lost w1-20261114-102154 / i2-20261114-103015, lm-shipment w1-20261114-102518 / i2-20261114-103552), 2026-11-14

Classes as in round 2: (a) card defect, fixed in lm_cards.py; (b) rows defect; (c) module defect; (d) lab or timing effect. No rows defect and no module defect was found.

### lm-excavation Turn-in on rows, cannot judge: (d), plus an (a) guard
Huldar (2057, spawn 8279, 361 hp) died in the fight at 10:21:36.146 (`hp- 2057 0/361`). The ambushers killed him:
- Huldar attacked ambusher ...16f5 at the ambush (10:21:21.746), and ...16f6 came into sight already on him (`target 1981 -> 2057`).
- From 10:21:23.795 both hit him, about 30 each every 2 s.
- One's first swing came at 10:21:36.897, 15 s after the ambush. The Trigger step holds One at the stop for its reads to t+8 (w+14), and then he runs into the camp.
This is not a rows defect. The rows summon the ambushers with no target, as the C++ does (`lm:273-274`, TEMP_SUMMON_CREATURE with no attack target). On C++ i2 an ambusher went for Huldar too (10:23:32.090, Huldar down to 268/361). Who they hit is their own aggro, by chance, on both worlds (AT6, lab point 4). In round 1 on i3 and in C++ round 2, Huldar lived.
Fix: a guard before the Turn-in. One picks Huldar, and only if the selected Huldar is dead, a FALLBACK `.respawn` on that corpse alone (`Commands.cpp:4972-4989`: a selected creature only; the area form is never said, because it would bring Saean back and spoil AT11). Then One waits 5 s, picks him again, and the premise read follows. The Lua log records `lm huldar=respawn|alive|unpicked`. Fighting earlier would not be enough: two ambushers kill him about 14 s after the ambush, and One cannot reach the camp much sooner.

### lm-shipment-lost Back MI14 on rows, red: (a), not a rows defect
The rows do what the C++ does. The fail script (generic_scripts 3800021: FAIL_QUEST, quest giver flag, home, DESPAWN) despawns him, and he respawns 60 s later.
- rows: `gone 1379` at 10:23:14.475, `seen 1379` back at 10:24:12.099 (+57.6 s);
- C++: gone at 10:33:24.268, back at 10:34:22.052 (+57.8 s).
The window opened at rw. That mark comes after the walk back, not at f+35: the walk back ended at hm 10:24:08.8 and the fallback's 4 s wait followed, so rw was at 10:24:14.116, 2 s after he was back. C++ was green only because rw fell 2.3 s before his return.
Fix: MI14 reads his own lines. The window is `seen 1379 ` in g+45..g+75, where g is the first `gone 1379` after the Away step's start (his despawn). The client's walk no longer moves the window. The wait to f+91 stays, so One is at the camp past g+75.

### lm-shipment on C++, Miran dead: (a)
The raiders did not kill him. Two Cliff Lurkers 1184 on the path did:
- ...23f0 attacked him at 10:39:26.219, and ...23e9 at 10:40:04.489;
- Miran went from 722 to 0 at 10:40:20.314, about 30 every 2 s plus the poison's 6.
One was 3 yd from Miran, but none of his swings landed. `attack start by player on 1184` at 10:39:29.312 was answered by `swing refused: facing`, and he never hit in the next 36 s. Two things kept him from hitting:
- the defence's FollowUnit on the lurker is refused (`follow: refused - ERR_INVALID_FOLLOW_TARGET` every second in trt.log), so nothing turned One to it;
- the tracked swing state stayed on, so AttackTarget was never pressed again.
On rows w1, One's first swing happened to face the lurker, which turned on him. The C++ raiders are no stronger.
Fix: the three defence ticks (the Path step's two and the End step's) turn One to his target on each tick (`until ... face = true`). The turn does not end a follow (`follow.rs`: only a movement start does). While One follows Miran, he turns to Miran.
The abort `creature 8199 not streamed within 5 s` followed from this: the escort was over, so One never reached Ironband.

### Green cards changed by the shared generator
lm-excavation (green on C++) changes only by the guard, which does nothing while Huldar lives. lm-shipment-lost (green on C++) changes only by MI14's window, which reads the same despawn and return on both modes. lm-shipment (green on rows) changes only by the defence's turn.

### Left open for the lab
- A third round reruns all three on both modes, in the order lm-excavation, lm-shipment-lost, lm-shipment on one world.
- The turn each second while One follows Miran has not run yet. Watch trt.log for `follow: arrived` and for the follow breaking off.

## Round 4 (lm-shipment-lost, rows)

Round 3's rows run i3-20261114-111022 could not judge Back: the MI14 clause read `after` the Away step's mark, so the judge cut its
window at the Away step's end, and g+45..g+75 started after that end (the window ends before it begins, a card fault). The wire
had the answer: `seen 1379` at g+58, as predicted. The clause now belongs to the Back step: `seen 1379` from the step's start for
95 s. Miran is already gone when Back starts (his despawn comes 7-12 s before the fail's clock, which Away reads), so the line is
his respawn, about 45 s into the step. Lint 3 clean, dry ok; only lm-shipment-lost's card.toml changed.
