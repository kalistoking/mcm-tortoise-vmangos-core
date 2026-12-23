# Mulgore card review (tc/mu-sheet from e73acee5a), 2026-11-10

Scope: the two cards built by `test-cases/Mulgore/mu_cards.py`:
- mu-plains-vision: Setup, Far, Drink, Start, Walk, End;
- mu-skorn-story: Setup, Greeting, Story.

Both play Orko, the level 60 Orc Warrior, alone. They were checked against:
- SHEET.md sections 1, 5, 5.1, 7 and 8;
- `agent-wiki/gaps-checklist.md`;
- the module's C++ (`fork/1181dev:modules/mod-zone-mulgore/src/mulgore.cpp`) and the core's `ScriptedEscortAI.cpp`;
- the rows package `Claude outputs/d6-wip/mu-rows/` (trt repo; GO, C1 closed), read but not changed;
- the judge in `crates/trt/src/testrun/`;
- the model reviews `test-cases/Elwynn-Forest/REVIEW-cards.md` and `test-cases/Tirisfal-Glades/REVIEW-*.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks (dist `trt-0.2.0-11b20228-beb71828b2`), after the fixes:
- `mu_cards.py --check`: up to date, 2 cards. The generator, the cards and this file are LF (0 CR).
- `lint-cards test-cases/Mulgore`: 2 cards, 2 clean, 0 errors.
- `play --dry`: both cards resolve ("self-contained", precondition `lab=false`). Steps: vision 6, Skorn 3.

| card | as built | after the fixes |
|---|---|---|
| mu-plains-vision | **NO-GO** (F1: PV4 red on a rows world even after R1; F2: the removal can land before the End's window) | **GO**. Rows red only without R1 (D1/D2, expected). |
| mu-skorn-story | GO | **GO**. Rows red at SK3/SK4 only without R2 (D7, expected). |

---

## 1. Findings and fixes

### F1 (blocker, mu-plains-vision Start, rows mode). PV4 read only the C++ escort line
The clause was `expect "EscortAI. Player 0"` on the `.npc aiinfo` reply.
- **Rows after R1:** the vision is a CreatureEventAI. Its SPAWNED rule (298301) starts the entry's path (creature_movement_template 2983), so nothing prints an escort line. The clause stayed red on rows after mu-rows, which breaks the GO's "same clauses on both modes".
- **Fix:** expect `"EscortAI. Player 0 ["` with `any = ["Motion type = WAYPOINT_MOTION_TYPE"]`. The quote names both readings.
  - On C++ the alternative can never stand in for the escort: ScriptedEscortAI walks by point moves (POINT motion while moving, idle at a wait).
  - On rows without R1 neither line appears (ReactorAI, idle), so D1 stays red there as intended.

### F2 (high, mu-plains-vision Walk/End, both modes). `gone 2983` could land before the End's window opened
Timeline after the Walk's loop ends at `e` (the wolf within 20 yd of point 18):
- the wolf arrives at most about 4 s later;
- it waits 5 s;
- it is removed at e+5 to e+9.

The Walk then ran FACE, zoom, w1, a shot (up to 5 s for the picture, plus aim time), w1 and mark e2. That can pass e+7, so `gone` could fall in the Walk and the End's `expect gone after s5` would be red on a sound world.
- **Fix:** the Walk now ends `w(2.5)`, mark e2, right after the loop.
  - The point-18 move is sent when the wolf reaches point 17, which is 13.8 yd before point 18 and so already inside the 20 yd. It comes at most about 1.3 s after the loop's last read, so it lands before e2.
  - FACE, zoom, the "seer" shot and its EYES clause moved to the start of the End.
  - The End begins about e+2.6. Its window to `ge` (about 25 s) covers the removal and the forbid of a second sighting after it.

### F3 (medium, mu-plains-vision Start). The point-1 move's window was cut at the step's end
`P1` is anchored on `P0` plus 9 s within 7 s, which is about d+11.5 to d+18.5 after the summon. Start ended at d+17, so a late P1 fell outside the step and was cannot judge.
- **Fix:** Start's clock runs to 19 s (`START_END`).
- The Walk's quotes were updated to arrival times at 5 yd/s, counted from s4 = d+19:
  - P2 at about s4+11 (window 25);
  - P4 at about +28 (window 45);
  - P9 at about +107 (window 135);
  - P18 at about +227 (loop cap 296 s).

### F4 (low, mu-plains-vision Setup). A wolf left by a stopped run would be picked
The spell's duration index 21 is most likely unlimited. On a world without the wolf's walk, or after a run stopped mid-walk, a Plains Vision may still stand near the fire. Start's `TargetByName` would then select it instead of the new one.
- **Fix:** Setup adds a forbid premise on `seen 2983 ` from s0 to su. Such a world makes the run cannot judge, not red.
- The header says a rerun waits until no vision stands at the fire.

### F5 (low, both cards). `depends` lacked the rows package
Added `rows:Mulgore`, as Tirisfal does, so the cards are listed as stale when the rows change.

## 2. Builder's questions

1. **SK2, 861 "The Hunter's Way" for a level 60 Orc Warrior: it shows.**
   - The quest's data (`w0507:1816`): RequiredClasses 0, RequiredRaces 434 (Orc included), MinLevel 10, PrevQuestId 0. No later update changes those.
   - Skorn gives only 861 (`w0507b:7182`).
   - The quest menu is built the same way on both modes: C++ PrepareQuestMenu, and on rows the core's gossip for an NPC with the GOSSIP flag.
   - The clause stands. A world that hides 861 reds it on both modes alike, as the header already says.
2. **The 60 yd ground-move filter and the follow loop over 19 points: sound.**
   - trt sets FollowNonPlayers, so `FollowUnit` works on the friendly (faction 35) wolf.
   - Orko runs at 7 yd/s against the wolf's walk at 5 yd/s, and benilla's follow keeps him 3 to 4.5 yd behind.
   - The `.gps` sends and the re-picks do not cancel the follow (only a teleport, a move key or mouse-look do).
   - The filter uses the mover's current 2D distance to One, which stays under 5 yd.
   - The risk is terrain, not the filter (section 4, item 3).
3. **Skorn's Setup `.npc aiinfo`: keep it.** The parser refuses `lab = false` without a mark `ai` (the ti-door precedent). The read is harmless and records W3 against the run's world.

## 3. Checked and sound

- **Wire points.** They are written to one decimal and match `swp:44`. Pathfinding keeps the end xy of a point inside the navmesh. Rows points 1-19 are the same coordinates as script_waypoint 0-18.
- **Walk word.** It is "walk" on both modes: SetWalk sends SET_WALK_MODE in C++, and the rows WaypointMovementGenerator walks. PV6's run forbid holds on both.
- **Timers.**
  - C++: the escort's first wait is 2500 ms, the point-0 wait 10000, the last-point wait 5000.
  - Rows: the path's initial delay is 2500 and the waits 10000/5000, within one tick of C++ (accepted by the GO).
  - The 9 s window of P0 and the 9 s silence after it fit both.
- **The removal.** C++ DisappearAndDie and rows UnSummon(5000) both write `gone 2983` with no corpse. The GO accepted this difference and it reads the same, so neither mode goes red.
- **No attacks.** Faction 35 and NO_AGGRO: nothing attacks the wolf and it attacks nothing. PV10's wire forbids are judged with no line.
- **The Far step.** The `.gps` reply inside the window makes the `seen` forbid read, not assumed.
- **Skorn's text and options.** Text 522/523 and the single option "Tell me a story, Skorn." are equal on C++ and on rows after R2 (menus 305201/305202, condition "770 not rewarded"). GM is off at the reads, so no " (GM on)" suffix.
- **FALLBACKs.** Each one is justified:
  - the hops, the only short way to Bloodhoof for a fresh character;
  - `.god on`;
  - `.additem` of the Water, since the Q1 chain needs a gathering round;
  - the GM reads, which are not verdicts;
  - the End's `.die` cleanup, only for a wolf left standing and unjudged.
- **Plays like a player.** Use from the bag, walk to the fire, follow, click, choose the option by its text, close the gossip.
- **No task ids in code or comments.**

## 4. Left open for the first runs

1. **The walk to the fire.** The `walk_to` from Maur to Zarlman passes about 1 yd from the Tribal Fire GO. If the walk is blocked, Drink is cannot judge through its `reached X` premise. Record the trt log.
2. **The Water's cast time** (castingTimeIndex 9) is not verified. The 40 s `seen` window is generous.
3. **Follow snags.** The follow beelines with no pathing, and the climb at points 14-17 (z 16 to 63) may snag Orko. If he is stuck more than about 12 s, the wolf leaves the 60 yd filter and the P18 move or the loop's end is lost. Watch the Walk and keep the shot.
4. **The far use is refused by the server.** Benilla does no client-side focus check, so the server refuses it. Record the wire `cast failed 4981` line for the SHEET.
5. **A stopped run leaves a wolf**, because the summon duration is likely unlimited. Restart the world or `.die` it before a rerun; F4's premise refuses the run otherwise.
6. **Rows without R1.** The Walk's loop runs its full 296 s before the End's cleanup kills the standing wolf (expected D1/D2 reds).

## After the first runs (2026-11-10, fix on tc/mu-fix1)

Runs: `w1-20261110-094959` (rows) and `w2-20261110-094959` (C++), in `tortoise-runs/<id>/mu-plains-vision__pc__w?__20261110-095000/`.
Both said: Start FAILED; Drink, Walk and End cannot judge. The two worlds played the same timeline to within 0.3 s.

**The timeline** (w2 `wire.log`; w1 in brackets):
- `09:50:42.99` the drink, `trt.log` "lua -> mu use=used".
- `09:50:43.060 start 4981 by player [0xaa]` (w1 `09:50:43.075`): the cast starts.
- `09:51:12.910 spell 4981 by player hit on player` and `seen 2983 hp 251/251 at -2244.8 -405.4` (w1 `09:51:12.758`).
  The cast takes 29.85 s (castingTimeIndex 9 is a 30 s cast), and the summon lands on its last tick at Orko's feet.
  It is in view, not late.
- `09:51:15.492 move 2983 walk to -2237.2 -402.2` (w1 `09:51:15.208`): 2.58 s (2.45 s) after `seen`, as both modes promise.
- `09:51:27.126 move 2983 walk to -2177.2 -454.2`: 11.6 s after the first move.
- `09:51:42.945 move ... -2122.7 -446.4`: point 2, 30.0 s after `seen`.
- `09:55:27.007 gone 2983`.

**Why Start went red.** The card's own pacing caused it. Drink's clause `seen 2983 after u1 within 40` made the harness hold Drink to u1+40.
`trt.log` has "step Drink held 9.6 s after its last action to cover its clauses' windows" (w1: 9.8 s).
So `s3` landed at 09:51:22, 7.5 s after the first move, and P0's window "s3 + 9 s" missed it.
- P0 missing left the anchored 10 s wait and the point-1 move cannot judge ("kotva ... se v logu wire nevyskytla").
- Start then held 15 s ("step Start held 15.0 s"), so the Walk began at 09:51:48, 5 s after the point-2 move it waited for. Its premise failed on that.

**Why the walk was blocked.** `trt.log` has "walk 43.2 yd -> walked 43.2 yd, blocked at X -2244.8 Y -405.4" (w1 the same).
- The straight line from Maur's spawn to Zarlman's spot passes 1.0 yd from the Tribal Fire's spawn (-2240.45 -400.991), 37.5 yd into the walk.
- Orko slid round the fire and used up the yards 1.4 yd short of the point.
- The ground is flat: `.gps` dz 0.0, z -9.41 at the end. So the stop is the fire itself, not the terrain.
- The use worked anyway ("mu fp ok dz=0.0 d=6.2"), because the item's range is self (rangeIndex 1) and only the 10 yd focus counts.

**Far.** Both wires have `09:50:23.5 cast failed 4981 reason 0x5e`. 0x5e is SPELL_FAILED_REQUIRES_SPELL_FOCUS (`SpellDefines.h:380`, reason 94).
The despawn type on `.npc aiinfo` is "Timed Death and Dead Despawn (11)" on both worlds.

**The fix** (generator `mu_cards.py`, then regenerated):
- Drink walks to -2238.04 -394.42, on the line from Maur to the fire and 7 yd short of it. That is 30.6 yd of the corridor the first walk crossed cleanly, inside the 10 yd focus.
- Drink judges the cast's start, wire `start 4981 by player` within 3 s of the use, and ends with it.
- Start waits for `seen 2983` (40 s from its start, about 3 s after the cast's start) and judges it there with max 1.
- P0 is anchored on `seen 2983` itself, 1.5 to 4.5 s after it, so the window sits on the run's summon and not on a step boundary.
- The 10 s wait and point 1 stay anchored on P0. The Walk again starts about 19 s after the summon, so point 2 (30 s) falls inside it.
- Far adds `expect cast failed 4981 reason 0x5e`.

**Still open.**
- Both Walks failed their `forbid_err` on `09:53:20 ERROR:[map 1 inst 0] SCRIPT_COMMAND_ATTACK_START (script id 2478401) for an invalid attack target`.
  That is Thontek Rumblehoof's "Start Attack" (`tw_world_generic_scripts.sql`), a world script near the wolf's path, not the vision.
  It needs a world-noise row in trt's judge, which is not changed here.
- End's eyes clause stays for the reader (`shots/01-seer.png`).

## 5. Running split

One file per card, run on a C++ world (i2 / w2) and on a rows world (i3 / w1, after mu-rows): four runs in all. Per world, one Orko at a time:
1. mu-skorn-story (about 1 min);
2. mu-plains-vision (about 8 min), with no other player or bot within about 200 yd of the wolf's path.

Do not run between 02:00 and 03:00: event 152 makes map-0 console errors.
