# Razorfen Downs (map 129): the audit sheet

Opus 5.5, 2026-11-01 (board RD1 box 1). Same structure as the Shadowfang Keep sheet (`tc/sfk-cards` af054f691),
`test-cases/Blackfathom-Deeps/SHEET.md`, `test-cases/Razorfen-Kraul/SHEET.md` and the Wailing Caverns sheet. The sheet behind
`rfd_cards.py` (written 2026-11-01, board RD1 box 2: section 5.1 was its spec, section 7 lists what the builder chose where the spec was open). Row ids (G4, BE13, HS2 ...) are cited in the quotes of the generated cards;
D-numbers are the parity differences of section 1.13. It covers the whole dungeon: every boss (Tuten'kash, Plaguemaw, Mordresh,
Amnennar, Glutton, Ragglesnout, the event boss Lady Falther'ess), every instance event (the gong and its three waves, Belnistrasz's
escort and the Idol ritual, the state after a load), every scripted NPC (Henry Stern, Belnistrasz), object and areatrigger on map 129.

Read-only research: no run and no DB read; every fact only a world can answer is an open SELECT in section 6. Sources, all read in this
worktree (core `tc/rfd-cards` af054f691):

- **C++** = `modules/mod-razorfen-downs/src/`: `inst` = `instance_razorfen_downs.cpp` (the instance script: the gong count in
  `DATA_GONG_WAVES` = 1, the waves, the Tuten'kash save that never saves), `rfd` = `razorfen_downs.cpp` (Henry Stern, Lady Falther'ess,
  `go_gong`, `npc_tomb_creature`), `esc` = `razorfen_downs_escort.cpp` (Belnistrasz, an `npc_escortAI`), `escort base` =
  `src/game/AI/ScriptedEscortAI.cpp`. Six scripts are registered; `go_holding_pen` and `go_belnistrasz` are commented out.
- **rows** = d6 de753fce6, read with `git -C <wow>\source\tw-dm-284 show`: `sql/d6/razorfen_downs_as_rows.sql` (135 lines, cited
  `rows:<line>`, trt generator `scripts/tier2/razorfen_downs.py`) and `sql/d6/razorfen_downs_belnistrasz_as_rows.sql` (298 lines,
  cited `bel:<line>`, generator `scripts/tier2/razorfen_downs_belnistrasz.py`), with their two restores. **rfd-rows** (trt
  91e1ccc8, `Claude outputs/d6-wip/rfd-rows/README.md`, the step-by-step rows check of RD1 box 3) regenerates the Belnistrasz file with
  three fixes (D1-D3); it is a wip package, **not applied** on any world yet.
  **Update 2026-11-01 17:31:** rfd-rows (D1-D4, D8, D11, D12) is applied as d6 0d6a83598 on all five worlds (rows i3, w1; C++ restore i1, i2, w2;), so the "not applied" / "expected red until applied" notes below are history.
- **Same on both sides** (no module line, no as_rows line): core `sql/base/tw_world_*.sql` (`creature`, `creature_template`,
  `creature_ai_events` / `_scripts`, `creature_spells`, `creature_movement`, `pool_*`, `game_event_creature`, `gameobject`,
  `gameobject_template`, `areatrigger_*`, `broadcast_text`, `script_texts`) plus `sql/database_updates/world` (the `creature_template`
  refresh in `20260510092659_world.sql` sets the HP used below). Cited `base:<table> <id>`. The lab worlds may be ahead of the dump
  (section 6).
- **Old cards** = `Razorfen-Downs/_events/{a35,a35i3}`, `Belnistrasz/{a43,a43c}`, `_dungeon/ar12` and their trt flat copies (read;
  section 2).

World convention: ONE card per mechanic, the same file run twice by the lab, on a
C++ world (mod-razorfen-downs loaded; i1, i2 and w2, the lab’s confirmation section 9.1) and on a rows world (the module not loaded, the as_rows applied; i3 and w1). The world picks
the mode; the card neither cleans nor switches it: no `module load/unload` line, no clean/restore SQL, no `.reload`, no `[env] d6` pin,
no `c` twin. The C++ is the reference: both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect
(section 8.4), never worked around in a card. A premise failure is "nelze posoudit", not red.

**World proof.** The module owns three AI classes: `npc_tomb_creatureAI` (Tomb Fiend 7349, Tomb Reaver 7351), `boss_ladyFaltheressAI`
(14686) and `npc_belnistraszAI` (8516). On a rows world the same units answer `CreatureEventAI` (the as_rows sets `ai_name`). A card
that reads one of them carries a GM `.npc aiinfo` at that unit and a premise that accepts either line (the RFK 9.1 rule: the premise
names the world, it does not choose it): rfd-gong at the first Tomb Fiend, rfd-belnistrasz and rfd-belnistrasz-fail at Belnistrasz,
rfd-faltheress at her. Henry Stern has a gossip script only (no AI class): rfd-henry has no world proof, its clauses expect the C++ on
both worlds. The other bosses run base rows on both worlds: their cards are "any".

Classes: **M** measurable (wire / chat / trt.log / Lua / GM read, a value a clause can hold), **E** eyes (a shot a person judges),
**U** unobservable (the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or
"none" and why.

## 1. Inventory

### 1.1 Units (map 129)

HP is the refreshed `creature_template.health_max` (update 20260510092659; open SELECT 11). AI: `EventAI` = `ai_name`, `list` =
`spell_list_id`; "C++" = a module `script_name`.

| Unit | Entry | Spawn guid | Position | HP | AI |
|---|---|---|---|---|---|
| Tomb Fiend | 7349 | none: the gong's first wave (8) | summoned at A (2502.635 844.140 46.896) and B (2546.33 887.455 47.69) | 1597 | C++ `npc_tomb_creature`; rows: EventAI 734901 (`rows:15,45,53-54`) |
| Tomb Reaver | 7351 | none: the second wave (4) | A and B | 4769 | C++ `npc_tomb_creature` (Web 745); rows: EventAI 735101 + list 73510 (`rows:16,46,55-56`) |
| Tuten'kash | 7355 | none: the third wave (1) | A exactly | 17442 | list 73550; template auras 8876 12254 |
| Belnistrasz | 8516 | 87171 | 2610.66 730.58 54.65 (respawn 604800) | 1328 | C++ `npc_belnistrasz` (escort); rows: EventAI 851601-851607 (`bel:20,54-81`); faction 35, npc flags 2 (quest 3525) |
| Idol Room Spawner | 8611 | none: summoned by the ritual for 10 s | three places (section 1.6) | | no AI |
| Plaguemaw the Rotting | 7356 | none: the ritual's last wave | at the spawner | 18442 | list 73560 |
| Henry Stern | 8696 | 87169 | 2603.03 705.57 54.91 | 1615 | C++ `npc_henry_stern` (gossip only); rows: gossip menu 869600 (`rows:17,84-126`); faction 35, npc flags 17 |
| Sah'rhee | 8767 | 87170 | 2567.37 686.37 55.27 | | npc flags 3, no script |
| Lady Falther'ess | 14686 | 2351, game event 81 only | 2582.66 695.78 56.87 | 10789 | C++ `boss_lady_faltheress`; rows: EventAI 1468601 (`rows:18,47,57`); refreshed faction 35 |
| Mordresh Fire Eye | 7357 | 87187 | 2466.62 671.44 63.47 | 12999 | EventAI 735701-735702, list 73570 |
| Amnennar the Coldbringer | 7358 | 87209 | 2403.37 960.93 55.14 | 16972 | EventAI 735801-735807, list 73580 |
| Frost Spectre | 8585 | none: Amnennar's 12642 | | 2168 | EventAI 858501-858502 |
| Glutton | 8567 | 87242 | 2468.71 1006.83 23.76 (a path, `creature_movement` 10 points) | 20342 | EventAI 856702-856703; template auras 8876 12627 |
| Ragglesnout | 7354 | 31774, **pool 12901** (30 %) against the Splinterbone Warrior 87241 (70 %) on the same spot | 2413.04 1025.87 37.88 | 10449 | list 73540 |
| Other trash | 7327-7329, 7332-7335, 7337, 7341-7348, 7352, 7353 | | | | section 1.12 |

No placed Tomb Fiend, Tomb Reaver, Tuten'kash or Plaguemaw: they exist only as summons.

### 1.2 Objects and areatriggers

| What | Entry | Guid / position | Script |
|---|---|---|---|
| Gong | 148917 (type 10 goober, data2 event 3130, data3 196608 = autoclose 3 s, data4 1, data11 1; `script_name` `go_gong`) | 32045, 2552.44 856.98 51.50, spawn time 5400 (the as_rows sets 0, `rows:128`) | C++ `rfd:143-155` (`GOHello` returns true: the default use never runs); rows `event_scripts` 3130 (`rows:91-96`) |
| Idol Oven Fire | 151951 (type 8) | 32029, 2586.83 937.34 54.63 | C++ `esc:224-225` (nearest within 50 yd); rows `bel:105` |
| Idol Mouth Fire | 151973 (type 5) | 32031, 2582.49 941.55 64.26 | C++ `esc:226-227`; rows `bel:106` |
| Idol Cup Fire | 151952 (type 5) | 32027 (2590.95 944.91 63.54), 32030 (2579.30 933.34 63.88) | C++ `esc:230-233` (grid list within 50 yd); rows `bel:107-108`; C++ `inst` also keeps two guids for `EXTINGUISH_FIRES` (G17) |
| Belnistrasz's Brazier | 152097 (type 2, flags 4) | summoned at 2577.196 947.078 53.168 for 3600 s | C++ `esc:223`; rows `bel:104` |
| Holding Pen | 157816 (type 0, flags 32) | 32021, 2586.09 765.23 55.13 | `go_holding_pen` is not registered (X2) |
| Herbs, chests, campfires | | | none (X3) |
| Areatrigger 442 (map 1, -4666.52 -2536.82 86.97, r 10) -> map 129 (2593.68 1111.23 50.95); 444 (map 129, 2593.94 1124.64 56.18, r 11) -> map 1 (-4659.64 -2524.24 81.37) | | | `areatrigger_teleport` only (X1) |
| `map_template` 129 | | | `script_name` `instance_razorfen_downs` (kept by the as_rows; loaded = the C++ instance, unloaded = the generic store, AC7) |

The goober use path, read because it decides D5 (`src/game/Objects/GameObject.cpp:1735-1746`): `Use` sets `GO_FLAG_IN_USE` and
activates the gong, plays its custom animation (data4 1), starts `event_scripts` 3130 (player, gong), and after `data3 / 0x10000` = 3 s
the gong resets to ready. In an instance the `GO_FLAG_NO_INTERACT` the waves set is kept through that reset (`GameObject.cpp:743-745`),
and with a respawn delay of 0 the gong is not despawned. The use handler refuses only `NO_INTERACT` (`src/game/Handlers/SpellHandler.cpp:311`):
a click on a locked gong does nothing on either world, which is how G3 / G7 / G13 read the lock as a player.

### 1.3 The way in and the outside point

Every card: `.go xyz -4659.6 -2524.2 81.4 1` (the landing of areatrigger 444 on map 1, 14 yd from areatrigger 442), `.instance unbind
129` from there, then `.go creature <guid>` or `.go xyz ... 129` into a new instance (FALLBACK: the walk through the kraul is not what
any card tests). rfd-reload walks out through areatrigger 444 and in through 442 (a player's way, section 5.1). The old a35's outside
point (-4708 -3727 54 1, Dustwallow) works too; the 444 landing is nearer.

## 1.4 The gong and its waves ("G")

The C++ (`rfd:143-155`, `inst:100-170`): each use adds one to `DATA_GONG_WAVES` and `SetData` acts on the new value: 1 / 10 / 15 lock
the gong (`NO_INTERACT`) and summon the wave (first unit at A exactly, then `i < 7` (wave 1) or `i < 3` (wave 10): odd i at A, even i
at B, each at `x + irand(-5, 5)`, `y + irand(-5, 5)`; run, `MovePoint` to 2533.479 870.020 47.678 within a 5 yd square, pathfinding);
9 / 14 unlock it. `npc_tomb_creature`'s `JustDied` adds one (`rfd:200-204`). Wave 1 = 8 Tomb Fiends (A 4, B 4), wave 10 = 4 Tomb
Reavers (A 2, B 2), wave 15 = Tuten'kash at A. The rows (`rows:41-82,91-96`): event 3130 and both deaths add one to slot 1 (AC7) and
start generic 734950, whose steps run under conditions 129001 / 129009 / 129010 / 129014 / 129015 (slot 1 = 1 / 9 / 10 / 14 / 15): the
same lock, unlock and summons (A 4 + B 4, A 2 + B 2, Tuten'kash at A), each summon within 5 yd of its point (circle), running to the
gather point (734951: idle first, then a point move within 5 yd).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| G1 | a new instance: count 0, the gong usable | `Initialize` (`inst:46-57`) | slot 1 unset (0) | `.debug instancedata 1` -> `Instance data 1 = 0` (premise) | M | = | rfd-gong |
| G2 | a player's click rings it: count 1 | `GOHello` -> `SetData(1, 0 + 1)` | event 3130 p0 (`rows:95`) | click 32045 with GM off from 3 yd (mark `r1`); `Instance data 1 = 1` at r1+2 | M | = | rfd-gong |
| G3 | at 1 the gong locks | `SetFlag(NO_INTERACT)` | 734950 p2 under 129001 (`rows:65`) | a second click at r1+5; `Instance data 1 = 1` again at r1+7 | M | = | rfd-gong |
| G4 | wave 1: 8 Tomb Fiends, 4 near A and 4 near B | `inst:113-150` | 734950 p3-p10 (`rows:66-73`) | wire `seen 7349 hp 1597/1597` min 8 max 8 in r1..r1+6; `at 249` or `at 250` (A) 4, `at 254` or `at 255` (B) 4 | M | D7 | rfd-gong |
| G5 | they run to the gong's gather point | `SetWalk(false)` + `MovePoint` | 734951 (`rows:81-82`) | wire `move 7349 run` min 4 in r1..r1+8 | M | = | rfd-gong |
| G6 | after the run they wander back toward their summon point | the template's random movement resumes after the point move | idle at the gong (MOVEMENT 0 with clear, a35's written choice) | wire `move 7349` min 1 in r1+14..r1+30 with One at the gong under GM (they do not aggro) | M | D4 | rfd-gong |
| G7 | 7 dead: count 8, still locked | `JustDied` -> +1 each | 734901 (`rows:53-54`) | 7 gated GM kills; `Instance data 1 = 8`; a click; `Instance data 1 = 8` again | M | = | rfd-gong |
| G8 | the 8th dead: count 9, the gong usable | `RemoveFlag` at 9 | 734950 p0 under 129009 (`rows:63`) | `Instance data 1 = 9` | M | = | rfd-gong |
| G9 | ring 2: count 10, locked, 4 Tomb Reavers (A 2, B 2) | `SetData` 10 | 734950 p11-p15 (`rows:74-78`) | click (mark `r2`); `Instance data 1 = 10`; `seen 7351 hp 4769/4769` min 4 max 4, `at 249\|at 250` 2, `at 254\|at 255` 2 | M | D7 | rfd-gong |
| G10 | the Reaver's Web 745 on its victim, first after 5-8 s, then every 7-16 s | `npc_tomb_creatureAI` (`rfd:164-210`) | list 73510 (base), run by EventAI | `.aoedamage 1 40` (they fight One, a35's idiom), wire `start 745 by 7351` within 10 s | M | = | rfd-gong |
| G11 | 4 Reavers dead: count 14, usable | `RemoveFlag` at 14 | 734950 p1 under 129014 (`rows:64`) | `Instance data 1 = 14` | M | = | rfd-gong |
| G12 | ring 3: count 15, locked, Tuten'kash at A | `SetData` 15 | 734950 p16-p17 (`rows:79-80`) | click (mark `r3`); `Instance data 1 = 15`; `seen 7355` with `at 2502` | M | = | rfd-gong |
| G13 | after Tuten'kash dies the gong stays locked | nothing unlocks above 15 | no condition above 15 | a click after his death; `Instance data 1 = 15` | M | = | rfd-gong |
| G14 | the gong's own use: its 3 s in-use state and custom animation | never: `GOHello` returns true | the goober's default use runs before event 3130 | a shot at r1+1 | E | D5 | rfd-gong (shot `gong`) |
| G15 | a console line "SERVER STARTUP TIME ..." per ring | `rfd:150` `outString` | none | an info line, not an error: no clause reads it | U (no behaviour) | D6 | none |
| G16 | the gong locked on creation once Tuten'kash is DONE; his save | `inst:84-88,178-184`: nothing ever sets `BOSS_TUTEN_KASH`, and the class has no `Save` override, so `SaveToDB` saves nothing | none | dead code on the C++ side | U (no caller) | = | none |
| G17 | `EXTINGUISH_FIRES` puts the two cup fires out | `inst:186-192`: no caller (Belnistrasz puts the fires out himself, BE22) | none | dead code | U (no caller) | = | none |

## 1.5 Tuten'kash (7355), "TK"

Base rows on both worlds (no module line); his appearance is G12.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TK1 | template auras 8876 and 12254 | base | the same | `.list auras` at him: `id: 8876 eff: 0 type: ` and `id: 12254 eff: 0 type: ` | M | = | rfd-gong |
| TK2 | Web Spray 12252 (list 73550, cast type 4, first 3-5 s, then 6-8 s) | base | the same | wire `start 12252 by 7355` within 6 s of the pull, min 2 in 16 s | M | = | rfd-gong |
| TK3 | Curse of Tuten'kash 12255 (cast type 0, first 9-14 s, then 15-25 s) | base | the same | wire `start 12255 by 7355` in p+8..p+15 | M | = | rfd-gong |
| TK4 | his melee | base | the same | wire.log omits melee | U | = | none |

## 1.6 Belnistrasz, the escort and the Idol ritual ("BE")

Quest 3525 "Extinguishing the Idol" (prerequisite 3523). The C++ (`esc`): `QuestAccept` starts the escort (walk, the player's guid,
the quest), says READY to the player and sets faction 250; the path is `script_waypoint` 8516 points 1-25; at point 24 he says
START_RIT and pauses; while paused the ritual runs on a timer: +1 Idol Shutdown 12774 on himself and no combat movement; spawners
(8611 for 10 s at one of three places, at random) at +2, +41, +81, +121, +161; the minute yells at +61 (3), +121 (2), +181 (1); at +221
the last spawner brings Plaguemaw alone; +241 the finish yell; +244 `GroupEventHappens(3525)`, 12774 removed, the brazier for 3600 s,
the fires out, unpaused; point 25 ends the escort (questgiver flag, `DisappearAndDie`). Each spawner's `JustSummoned` puts 4 mobs (2 x
7333, 7329, 7335) 2 yd round it at a random angle, 60 s out-of-combat despawn, with +100 threat on the nearest hostile player within 15 yd.
While paused, `AttackStart` is refused and the update returns before `SelectHostileTarget` (`esc:91-97,170-244`): he never targets,
turns or evades; the first hit says one of two aggro lines, once per escort (`esc:77-89`). The escort base fails the escort every 5 s,
out of combat only, when the player (or the whole group) is dead or over 100 yd away (`escort base:307-326`, `IsPlayerOrGroupDeadOrAway`
`:214-240`): `JustDied` -> `GroupEventFailHappens`, then `ResetEscort` (`DisappearAndDie`, no instant respawn).

The rows (`bel`): `quest_start_scripts` 3525 (`bel:134-146`; it ends at once when the C++ script is loaded, condition 230121) says the
line, sets faction 250 and no npc flags, starts map event 851601 (1800 s, failure condition 10129050 -> 851630) and walks the
`creature_movement_template` 8516 path (`bel:148-296`, points 1-25, point 24 waits 3 s). 851601 at point 24 (`bel:58,70-73`) says
START_RIT, stops and starts generic 851620, the ritual clock (`bel:88-115`): the same seconds as the C++. Spawners 851621-851626
(`bel:116-121`) and waves 851627 / 851628 (`bel:122-126`); 851629 the attack and threat (`bel:127-128`); 851630 the failure
(`bel:129-132`). Failure condition 10129050 = he is dead (230130) OR (he is out of combat (999) AND every escort target is dead, over 100
yd away or off the quest (10129047)): the same out-of-combat gate as the C++.

**rfd-rows** (trt 91e1ccc8, not applied) changes three things in this file (D1-D3): the credit as `QUEST_EXPLORED` group mode 2
(`GroupEventHappens`), a COMBAT_HOLD with no self-evade from the first hit of the ritual to the finish, and no attack script on
Plaguemaw.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BE1 | he offers 3525 once 3523 is rewarded; a questgiver | base quest relations, npc flags 2 | the same | `.npc info` at him: `npcFlags: 2.` (premise); Lua: `QuestFrame` shows `Extinguishing the Idol` | M | = | rfd-belnistrasz |
| BE2 | accepting: he says "All right, stay close..." to the player | `esc:279-287` (`SAY_BELNISTRASZ_READY`) | `bel:140` (851670) | chat `All right, stay close` within 3 s of the accept mark `q` | M | = | rfd-belnistrasz |
| BE3 | faction 250, no npc flags while he walks | `esc:285`, the escort's flag removal | `bel:141-142` | `.npc info`: `Faction: 250` and `npcFlags: 0.` at q+4 | M | = | rfd-belnistrasz |
| BE4 | he walks the path | `script_waypoint` 8516 | `creature_movement_template` 8516 (`bel:146,148-296`) | wire `move 8516` within 5 s of `q` | M | = | rfd-belnistrasz |
| BE5 | at point 24 (2575.6 950.1) he says START_RIT and stops | `esc:150-155` | 851601 (`bel:58,70-72`) | chat `Okay, here we go` (mark `rit`); `.gps` at him at rit+3: `X: 2575.` `Y: 950.` | M | = | rfd-belnistrasz |
| BE6 | +1: Idol Shutdown 12774 on himself | `esc` phase 0 | 851620 +1 p3 (`bel:91`) | wire `12774 by 8516` in rit..rit+4 | M | = | rfd-belnistrasz |
| BE7 | spawners: 5 before the one-minute yell, 1 after | phases 1, 2, 4, 5, 6, 8 | 851620 +2 / +41 / +81 / +121 / +161 / +221 (`bel:92-97`) | wire `seen 8611` min 5 max 5 from `rit` to the `One more minute` line, min 1 max 1 after it | M | = | rfd-belnistrasz |
| BE8 | each wave: two Withered Battle Boars, a Withered Quilguard, a Death's Head Geomancer, 2 yd from the spawner | `esc:108-131` | 851627 (`bel:122-125`, a random point within 2 yd) | wire `seen 7333` min 2, `seen 7329` min 1, `seen 7335` min 1 within 3 s of the first `seen 8611` | M | = | rfd-belnistrasz |
| BE9 | the minute yells at +61, +121, +181 | phases 3, 5, 7 | 851620 (`bel:98-100`) | chat `Three minutes left` in rit+58..rit+66, `Just two minutes to go` in rit+118..rit+126, `One more minute` in rit+178..rit+186 | M | = | rfd-belnistrasz |
| BE10 | the last wave is Plaguemaw alone | `esc:102-107` | 851624-851626 -> 851628 (`bel:97,117-121,126`) | wire `seen 7356` after `One more minute`; F `seen 7333` after it | M | = | rfd-belnistrasz |
| BE11 | no Fireball, no Frost Nova during the ritual | the update returns while paused | 851603 / 851604 not in phase 1 (`bel:60-61`) | F `start 9053 by 8516` and F `start 11831 by 8516` from `rit` to the finish line | M | = | rfd-belnistrasz |
| BE12 | the first hit while he kneels: one of two aggro lines, once | `esc:77-89` (`m_bAggro`) | 851607 AGGRO in phase 1 (`bel:64,81`) | waves 1 and 2 reach him with One away: chat `You'll rue the day you crossed me` or `look sharp, friends` min 1 max 1 from `rit` to rit+75 (`$N` is the attacker, a wave mob: `esc:83`) | M | D9 | rfd-belnistrasz |
| BE13 | he goes on channelling after a wave dies: no target, no evade, 12774 stays | `esc:91-97,170-244` | **D2**: the line rows evade him when his attackers are dead (`CreatureAI.cpp:448-474`), which interrupts 12774; rfd-rows holds him (COMBAT_HOLD, no self-evade) | F `move 8516` in the 9 s after wave 1 and after wave 2 are dead; F `aura- 8662 12774` (the channel's aura on the Idol Oven Fire Target) from `w1` to the Ritual step's end `rend` (section 9.1) | M | D2 | rfd-belnistrasz |
| BE14 | he does not turn to his attacker while kneeling | the same | **D2**: he turns to his target (line rows) | shot `kneel` while wave 1 hits him | E | D2 | rfd-belnistrasz |
| BE15 | the wave mobs go for the nearest hostile player within 15 yd (+100 threat) | `esc:127-131` | 851629 (`bel:127-128`) | One at point 24 for wave 3: wire `attack start by 7333 on player` within 3 s of that wave's `seen 8611` | M | = | rfd-belnistrasz |
| BE16 | Plaguemaw gets no attack order | `esc:102-107` returns after the summon | **D3**: 851628 runs 851629 on him (line rows); rfd-rows: none | One at point 24 (8.4-9.2 yd from each spawner): F `attack start by 7356 on player` within 4 s of `seen 7356` | M | D3 | rfd-belnistrasz |
| BE17 | the wave mobs despawn after 60 s out of combat; the spawner after 10 s | `TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT` 60000 / `TIMED_DESPAWN` 10000 | dataint4 4 / 3, the same times | the card kills every wave; the spawner's 10 s is read by BE7's seen lines only | U (the card cannot leave a wave alive near a god One without a fight) | = | none |
| BE18 | +241: "That's it -- we made it! ..." with emote 4 | phase 9 | 851620 +241 (`bel:101`, broadcast 851677 emote 4) | chat `That's it -- we made it` (mark `fin`) in rit+238..rit+246; the cheer in shot `finish` | M (+E) | = | rfd-belnistrasz |
| BE19 | +244: the quest is complete for the starter | `GroupEventHappens(3525)` | 851620 +244 p0 (`bel:102`) | Lua `qlog done=1` at fin+6; `.quest status 3525` -> `Quest ID: 3525 - [COMPLETE]` | M | = | rfd-belnistrasz |
| BE20 | +244: 12774 removed | `RemoveAurasDueToSpell` on himself | `bel:103` | none: 12774 is a channel onto 8662, never an aura on him, so the removal changes nothing on either world (section 9.1) | U (no world where it falls) | = | none |
| BE21 | +244: the brazier 152097 for 3600 s | `SummonGameObject` | `bel:104` | wire `go+ 152097` with `at 2577.2 947.1` within 5 s of `fin` | M | = | rfd-belnistrasz |
| BE22 | +244: the oven, mouth and two cup fires go out | `SetLootState(GO_JUST_DEACTIVATED)` (nearest oven, nearest mouth, every cup within 50 yd) | `DESPAWN_GAMEOBJECT` on 32029, 32031, 32027, 32030 (`bel:105-108`) | `.gobject info 32029`, `32031`, `32027`, `32030` at fin+8: `Not spawned` each | M | = | rfd-belnistrasz |
| BE23 | the fires come back at their own 5400 s respawn | `GameObject.cpp:752-757` | the same (DESPAWN sets the respawn) | 90 min | U (too long for a card) | = | none |
| BE24 | he walks to point 25 and disappears; the questgiver flag comes back first | `escort base:274-281` | 851602 at point 25 (`bel:59,74-76`), 851620 +247 (`bel:113-115`) | Lua `TargetByName('Belnistrasz', true)`: `bel=nil` at fin+12 | M | = | rfd-belnistrasz |
| BE25 | +100 health every 5 s | `esc:158-165` | 851605 / 851606 (`bel:62-63,79-80`) | in combat the attackers' hits mix with the ticks; out of combat the core's own regeneration fills him faster | U (no clean read) | = | none |
| BE26 | fought on the walk: Fireball 9053 (first after 1 s, then 2-3 s) and Frost Nova 11831 (first after 6 s, then 10-15 s) | `esc:247-263` | 851603 / 851604 (`bel:60-61,77-78`) | a Withered Battle Boar summoned 3 yd ahead of him on the walk (mark `bo`): wire `start 9053 by 8516` within 4 s, `start 11831 by 8516` within 9 s | M | = | rfd-belnistrasz |
| BE27 | fought on the walk: no aggro line (the line is for the ritual only) | `AttackedBy` says it only while paused | 851607 phase 1 only | F `You'll rue the day` and F `look sharp, friends` from `bo` to `bo`+12 | M | = | rfd-belnistrasz |
| BE28 | the credit goes to the members at reward distance who are not ghosts | `Player::GroupEventHappens` | **D1**: `QUEST_EXPLORED` datalong3 1 credits every member at any distance, ghosts too (line rows); rfd-rows: mode 2, as the C++ | a far or dead member holding 3525 needs a second character on the quest; the bot Two never takes it | U (one player) | D1 | none |
| BE29 | the escort fails when the player is over 100 yd away out of combat: quest failed, he disappears | `escort base:307-326`, `JustDied` + `ResetEscort` | 10129050 -> 851630 (`bel:129-132`) | rfd-belnistrasz-fail: `.go xyz 2552 857 52 129` (140 yd) on the walk (mark `far`); Lua `qlog failed=1` at far+8; `bel=nil` back at his path at far+12 | M | D10 | rfd-belnistrasz-fail |
| BE30 | the escort fails when he dies | `JustDied` | 230130 (he is dead) | only a GM kill: a lone god One keeps every mob off him | U (no player path) | = | none |
| BE31 | a solo player who abandons 3525: the C++ escort walks on | `IsPlayerOrGroupDeadOrAway` reads alive and distance only for a player without a group | 129046 (off the quest) fails it at once | rfd-belnistrasz-fail step "Abandon": Lua abandon (mark `ab`); `bel=found` and wire `move 8516` in ab+6..ab+12 | M | D11 | rfd-belnistrasz-fail |
| BE32 | a member who joins the group after the start counts for the fail check | the group of the moment | the map event's targets are the group at the start | one player | U (one player) | D12 | none |
| BE33 | the escort has no time limit | none | the map event's 1800 s | the walk and the ritual take about 6 minutes | U (never reached) | D13 | none |
| BE34 | the starter leaves the map mid-escort (a port out, a hearth, a log-off): the C++ escort walks on | `IsPlayerOrGroupDeadOrAway` returns false when `GetPlayerForEscort()` is null (`ScriptedEscortAI.cpp:214-241`) | **D14**: the line's map event skips a target off the map and counts the group as lost: the escort fails at once; rfd-rows D12 (129060 "the starter is on his map" in 10129058) holds it | rfd-belnistrasz-fail step "Off the map" (same instance as Abandon): `bel=found` (premise), `.gps` at him, port to the outside point, 6 s, back to his `.gps` spot; `bel=found`, `npcFlags: 0.` and wire `move 8516` after the return | M | D14 | rfd-belnistrasz-fail |

## 1.7 Plaguemaw the Rotting (7356), "PM"

Summoned only by the ritual (BE10). The fight is a base spell list on both worlds: rfd-plaguemaw summons him at the spawner spot.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PM1 | Putrid Stench 12946 (list 73560, cast type 4, first 8-12 s, then 15-23 s) | base | the same | wire `start 12946 by 7356` in p+7..p+13 | M | = | rfd-plaguemaw |
| PM2 | Withered Touch 12947 in his template spells | none: not in list 73560, no event | | | U (never cast) | = | none |
| PM3 | his 60 s out-of-combat despawn in the ritual | `esc:104` | `bel:126` (dataint4 4, 60000) | the ritual card kills him; the summon card's Plaguemaw is a GM summon | U (no player path to leave him alone) | = | none |

## 1.8 Henry Stern (8696), "HS"

The C++ (`rfd:50-79`) builds his menu by hand: the cooking option when cooking (base value) is at least 175 and Goldthorn Tea 13028 is
not known; the alchemy option when alchemy is at least 180 and Mighty Troll's Blood Potion 3451 is not known; the greeting is
`GetGossipTextId(pCreature)`, which reads `npc_gossip` by spawn guid and otherwise sends `DEFAULT_GOSSIP_MESSAGE`
(`src/game/Objects/Player.cpp:14387-14396`). The choice casts 13029 / 13030 on the player (triggered) and shows 2114 / 2115. The rows
(`rows:17,28-33,84-126`): menu 869600 with text 2113, two options under 129032 / 129035 (`CONDITION_SKILL` uses the base value too,
`Conditions.cpp:248-252`), each a gossip script that casts the recipe (triggered) and a menu with 2114 / 2115.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HS1 | cooking 174 and alchemy 179: no option | `rfd:52-56` | 129030 / 129033 | Lua `h0 cook=0 alch=0` | M | = | rfd-henry |
| HS2 | the greeting: "Greetings, One" (the default) | `GetGossipTextId(pCreature)`: no `npc_gossip` row (open SELECT 6) | npc_text 2113 "Thank you for saving me! ..." | Lua `GetGossipText()`: `text=Greetings` | M | D8 | rfd-henry |
| HS3 | cooking 175 without 13028: the cooking option | `rfd:52-53` | 129032 | Lua `h1 cook=1` | M | = | rfd-henry |
| HS4 | alchemy 180 without 3451: the alchemy option | `rfd:55-56` | 129035 | Lua `h1 alch=1` | M | = | rfd-henry |
| HS5 | the cooking option: 13029 on the player, then 2114 "Hm... yes, I do have a recipe" | `rfd:63-67` | gossip script 869601 + menu 869601 | wire `13029 by 8696`; Lua `p1 text=Hm... yes, I do have a recipe` | M | = | rfd-henry |
| HS6 | the alchemy option: 2115 "Well yes, I do know a rare alchemical recipe", then 13030 | `rfd:69-73` | 869602 | wire `13030 by 8696`; Lua `p2 text=Well yes, I do know a rare alchemical recipe` | M | = | rfd-henry |
| HS7 | a known recipe hides its option | `HasSpell` | 129031 / 129034 | Lua `h2 cook=0 alch=1` after HS5, `h3 cook=0 alch=0` after HS6 | M | = | rfd-henry |

## 1.9 Lady Falther'ess (14686), "LF"

The C++ (`rfd:88-140`): Mind Blast 8105 on her victim every 8 s, the timer reset to 8000 only when the cast succeeds; the hostile
transform (faction 974, display, `rfd:104-106`) is reached only from `go_holding_pen`, which is not registered. The rows (`rows:18,47,57`):
TIMER_IC 8000 / 8000, repeatable, CHECK_RESULT with ABORT_ON_FAILURE: the same retry.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LF1 | she spawns only in game event 81 ("Scourge Invasion - Boss in instance activation", phase 3) | base `game_event_creature` | the same | no card starts the invasion; rfd-faltheress summons her (premise `seen 14686`) | U (an event's spawn: base, not started by a card) | = | none |
| LF2 | Mind Blast 8105 on her victim, the first 8 s after the pull, then every 8 s | `rfd:110-130` | 1468601 | `.modify faction 14` at her (FALLBACK: she is faction 35), pull (mark `p`); wire `start 8105 by 14686` in p+6..p+10, min 2 in p+6..p+18 | M | = | rfd-faltheress |
| LF3 | the hostile transform | only from the unregistered `go_holding_pen` | none | | U (no caller) | = | none |

## 1.10 The other bosses (base rows only; one card each, world any)

| # | Mechanic | Base row | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| MO1 | Mordresh: yell 6184 "Slay them, my brethren! For the Scourge!" at aggro | 735702 | chat `Slay them, my brethren` within 3 s of the pull | M | = | rfd-mordresh |
| MO2 | a random yell (4435 / 4436 / 4437) every 30-40 s in combat | 735701 | chat `enslave the quilboar` or `spread across this barren land` or `the Scourge will rule the world` in p+28..p+42 | M | = | rfd-mordresh |
| MO3 | Fire Nova 12470 (first 8-12 s, then 11-16 s) | list 73570 | wire `start 12470 by 7357` in p+7..p+13 | M | = | rfd-mordresh |
| MO4 | Fireball 12466 (every 2 s, 80 %) | list 73570 | wire `start 12466 by 7357` min 2 in 12 s, One at 15 yd | M | = | rfd-mordresh |
| MO5 | the call for help at aggro | 735702 | the trash round him dies first (setup): no helper left | U (nothing to call) | = | none |
| AM1 | Amnennar: yell 6187 "You'll never leave this place alive." at aggro | 735801 | chat within 3 s of the pull | M | = | rfd-amnennar |
| AM2 | Frostbolt 15530 (every 2 s at range; 2-6 s, 80 %, in melee) | list 73580 | wire `start 15530 by 7358` within 8 s | M | = | rfd-amnennar |
| AM3 | Frost Nova 15531 (10-15 s) | list 73580 | wire `start 15531 by 7358` within 16 s | M | = | rfd-amnennar |
| AM4 | Amnennar's Wrath 13009 (first 8 s, then 12 s) | list 73580 | wire `start 13009 by 7358` in p+7..p+10 | M | = | rfd-amnennar |
| AM5 | at 80-66 %: yell 6192 "I am the hand of the Lich King!" | 735803 | chat within 4 s of the 78 % mark | M | = | rfd-amnennar |
| AM6 | at 66-33 %: emote 4483, yell 6189 "To me, my servants!", Summon Frost Spectres 12642 | 735805 | chat `begins to summon wraiths` and `To me, my servants` within 4 s of the 62 % mark; wire `12642 by 7358`, `seen 8585` | M | = | rfd-amnennar |
| AM7 | at 33-1 %: emote 4483, yell 6190 "Come, spirits - attend your master!", 12642 again | 735804 | chat `Come, spirits` within 4 s of the 30 % mark | M | = | rfd-amnennar |
| AM8 | a rooted target: he moves 20 yd away (every 10 s) | 735806 | no read: every Wrath brings a `move 7358 run` chase, so a move after the nova proves nothing (round 1, 9.2) | U | = | none |
| AM9 | "Too easy." on a kill | 735802 | One under god never dies | U | = | none |
| AM10 | his death kills the Frost Spectres | 735807, 858502 | wire `died 8585` or no `seen 8585` alive within 3 s of his death; Lua `TargetByName('Frost Spectre', true)` -> `spec=none` at d+4 | M | = | rfd-amnennar |
| AM11 | the spectres despawn on evade | 858501 | a card cannot leash | U | = | none |
| GL1 | Glutton: template auras 8876 and 12627 | template | `.list auras`: `id: 8876 eff: 0 type: ` and `id: 12627 eff: 0 type: ` | M | = | rfd-glutton |
| GL2 | at 50 %: Frenzy 12795 and emote 4515 "%s is getting really hungry!" | 856702 | chat `is getting really hungry` within 4 s of the 48 % mark; `.list auras` `id: 12795 eff: 0 type: ` | M | = | rfd-glutton |
| GL3 | at 15 %: Frenzy again and emote 4516 "%s is VERY HUNGRY!" | 856703 | chat `is VERY HUNGRY` within 4 s of the 13 % mark | M | = | rfd-glutton |
| GL4 | his path (`creature_movement` 87242, 10 points) | base | a path: no clause holds a route | U | = | none |
| RS1 | Ragglesnout spawns in 30 % of instances (pool 12901, against the Splinterbone Warrior 87241) | `pool_creature` 12901 | Lua `rs=pooled` or `rs=summoned` (the Halmgar landing) | M | = | rfd-ragglesnout |
| RS2 | Shadow Word: Pain 11639 (first 3-5 s, then 20-25 s) | list 73540 | wire `start 11639 by 7354` within 6 s | M | = | rfd-ragglesnout |
| RS3 | Shadow Bolt 12471 (every 2 s) | list 73540 | wire `start 12471 by 7354` min 2 in 12 s, One at 15 yd | M | = | rfd-ragglesnout |
| RS4 | Heal 12039 on a hurt friend or himself (12-16 s) | list 73540 | `.damage` him to 50 %, wire `start 12039 by 7354` within 18 s | M (a guess, section 7) | = | rfd-ragglesnout |
| RS5 | Dominate Mind 7645 | list 73540 | the core refuses a charm on a level 60 One (SFK AR5) | U | = | none |

## 1.11 The state after a load ("L")

The C++ declares `strInstData` and `Load` but has no `Save` override, so `SaveToDB` saves nothing (`InstanceData::SaveToDB`,
`src/game/Maps/InstanceData.cpp:30-37`); a loaded instance starts from `Initialize`: count 0. The rows mark slot 1 TRANSIENT
(`instance_data_slot` 129 / 1 flags 4, `rows:129-134`): 0 after a load. The gong spawns from its DB row on both, without
`NO_INTERACT`. A load is worth a card because a slot that the store kept would leave the gong usable with a count past 1, and a ring
would summon nothing.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | the count is 0 after a load (it was 1 before) | nothing saved | TRANSIENT | `.debug instancedata 1` -> `Instance data 1 = 0` after the re-entry | M | = | rfd-reload |
| L2 | the gong is usable after a load (it was locked before) | the DB row | the same | a click: `Instance data 1 = 1` | M | = | rfd-reload |
| L3 | the ring after the load brings wave 1 again | `SetData` 1 | 129001 | wire `seen 7349` min 8 after the click | M | = | rfd-reload |

## 1.12 Trash, objects and areatriggers (no card)

The same base rows on both worlds, no module line: a card would compare a world with itself (the module-parity rule asks no trash card,
WC 1.11, RFK X1, BFD T1-T5, SFK 1.12). The class says what a card could read; "none" says why there is none.

| # | What | Source | Class | Card |
|---|---|---|---|---|
| T1 | Enrage at 30 %: Withered Warrior 7327 (732701), Withered Reaver 7328 (732801), Withered Quilguard 7329 (732901), Withered Spearhide 7332 (733201) | base | M | none (trash) |
| T2 | flee at 15 %: 733202 (7332), Death's Head Geomancer 7335 (733501), Death's Head Necromancer 7337 (733701) | base | M | none (trash) |
| T3 | the Necromancer's events 733702 / 733703 | base | M | none (trash) |
| T4 | Splinterbone Warrior 7344: Sunder Armor phases (734401-734405) | base | M | none (trash) |
| T5 | Splinterbone Captain 7345: Battle Shout (734501) | base | M | none (trash) |
| T6 | spell lists only or no AI: 7333, 7334, 7341-7343, 7346-7348, 7352, 7353 | base | M | none (trash) |
| T7 | Sah'rhee 8767: quests only (npc flags 3), no script | base | U (no mechanic) | none |
| T8 | paths: `creature_movement` for 14 guids (Glutton's is GL4) | base | U (a path) | none |
| X1 | areatriggers 442 (entrance) and 444 (exit) | `areatrigger_teleport` | M | none (core teleport, the same on both worlds; rfd-reload walks them as its way out and in) |
| X2 | the Holding Pen 157816 (32021) | `go_holding_pen` not registered | U (nothing bound) | none |
| X3 | herbs, chests, campfires on map 129 | base `gameobject` | U (no script) | none |
| X4 | map 129 `scripted_areatrigger`, `areatrigger_scripts`, `instance_hook_script`, `creature_groups`, `creature_linking` | none in base; the as_rows adds none | U | none |

## 1.13 Parity differences (D)

C++ is the reference; a D is a rows detail the rows cannot say or a defect for the rows package, never worked around in a card. D1-D4
and D10-D13 are the step-by-step rows check's (`Claude outputs/d6-wip/rfd-rows/README.md`, trt 91e1ccc8); D5-D9 this sheet's; D14 is
the README's D12 (the delta GO's finding 9), renumbered here because this sheet's D12 is another row.

| D | What differs | C++ | Rows | Seen by |
|---|---|---|---|---|
| D1 | who gets the 3525 credit at the finish | `GroupEventHappens`: the group's members at reward distance from him who are not ghosts | line rows: `QUEST_EXPLORED` datalong3 1, every member at any distance, ghosts too (`ScriptCommands.cpp:455-465`). **rfd-rows: datalong3 2 = `GroupEventHappens`** | BE28: U for a lone One (a second character on the quest is needed) |
| D2 | hit during the ritual | never targets, turns or evades while kneeling; 12774 runs to the finish | line rows: EventAI's `AttackStart` takes the attacker as target (he turns); once the attackers are dead he evades, and `CombatStop(true)` interrupts the Idol Shutdown channel 12774 mid-ritual. **rfd-rows: COMBAT_HOLD 1 with no self-evade (datalong2 4) from the first hit (851607 p1, or +1 when already in combat) to the finish (+244 p7)** | BE13 (F `move 8516` after waves 1 and 2 are dead, F `aura- 8662 12774` to the Ritual step's end), BE14 (shot) |
| D3 | Plaguemaw's attack order | none: the summon only | line rows: 851628 runs 851629 on him (attack the nearest player within 15 yd, +100 threat). **rfd-rows: no script** | BE16 (F `attack start by 7356 on player` with One 8.4-9.2 yd from each spawner) |
| D4 | the gong wave after its run | the template's random movement walks it back toward its summon point | idle at the gong (MOVEMENT 0 with clear): a35's written choice. **rfd-rows: the step dropped** | G6 (`move 7349` 14-30 s after the ring, One at the gong under GM) |
| D5 | the gong's own use | never (`GOHello` returns true) | the goober's default use runs: 3 s in use, its custom animation; spawn time 0 (`rows:128`) | G14 (E: shot). No clause: a click inside the 3 s is not refused (`SpellHandler.cpp:311` checks `NO_INTERACT` only) |
| D6 | the "SERVER STARTUP TIME" console line per ring | an info line (`rfd:150`) | none | nothing: not an error, no clause |
| D7 | the summon spread | whole-yard square, `irand(-5, 5)` on x and y | a 5 yd circle (`RANDOM_POINT`) | G4 / G9: the `at 249\|at 250` / `at 254\|at 255` reads hold on both |
| D8 | Henry's greeting | `DEFAULT_GOSSIP_MESSAGE` ("Greetings, $N"), unless `npc_gossip` holds guid 87169 (open SELECT 6) | npc_text 2113 ("Thank you for saving me! ...", broadcast 4534) | HS2: red on a rows world until rfd-rows (condition 129036, never true, on the row (869600, 2113): the default greeting, as the C++) |
| D9 | the ritual's aggro line | once per escort (`m_bAggro`), and also when hit while already in combat at the pause | once per fight in phase 1 (with D2's hold: once per ritual); not when the fight began before the pause. NOT EXPRESSIBLE (README) | BE12 (max 1 over waves 1 and 2: equal with rfd-rows; without it, wave 2 may say it again: red on rows) |
| D10 | the fail check's rate | every 5 s, the first after 1 s | the map event's failure condition every update | BE29's 8 s window holds both |
| D11 | a solo player who abandons 3525 | the escort walks on (alive and within 100 yd only) | 129046: the escort fails at once | BE31: red on a rows world until rfd-rows (129055: off the quest counts only in a group) |
| D12 | members who join after the start | counted (the group of the moment) | not counted (the map event's targets are the group at the start) | U for a lone One |
| D13 | a time limit | none | 1800 s | U: never reached (about 6 minutes) |
| D14 | the starter off the map (rfd-rows calls it D12) | the escort walks on: no player, no check | the map event skips him, the group counts as lost: the escort fails. **rfd-rows: 129060 in 10129058** | BE34: red on a rows world until rfd-rows |

Equal by construction (no D): the state after a load (both forget slot 1, L1-L3), the summons' despawn (`TEMPSUMMON_DEAD_DESPAWN`, the
`SummonCreature` default `src/game/Objects/Object.h:1094`, against dataint4 7), the wave counts (A 4 + B 4, A 2 + B 2, Tuten'kash at A),
the Reaver's Web numbers (list 73510 = the C++ timers), Lady Falther'ess's retry, Henry's conditions (base skill values, the spell not
known), point 24's 3 s wait, the ritual clock (+1 ... +247), the spawners' places and times, the fires (`DESPAWN_GAMEOBJECT` and
`SetLootState(GO_JUST_DEACTIVATED)` are the same call: both come back at the 5400 s respawn), the fail's out-of-combat gate (condition
999 in 129049), the end (questgiver flag, despawn).

## 1.14 Under the loaded module (what the as_rows state adds on a C++ world)

The as_rows keeps every `script_name`; a script found by name comes first. A C++ world may carry both packages (and rfd-rows when it
is applied).

| Rows the package writes | Acts on a C++ world that carries them? | Why |
|---|---|---|
| `ai_name` EventAI on 7349, 7351, 14686, 8516 and their `creature_ai_*` rows | no | the C++ AI takes the creature by its script name; no EventAI rule runs |
| `event_scripts` 3130 (the gong) | no | `GOHello` returns true, so `GameObject::Use` never reaches the event |
| generic 734950 / 734951 | no | started only by 3130 or the EventAI deaths |
| `gameobject` 32045 spawn time 0 | no effect | the default use, which would despawn the gong, never runs |
| Henry's `gossip_menu_id` 869600 and its menus, options, scripts | no | `GossipHello_npc_henry_stern` returns true: the C++ menu is sent, the DB menu never |
| `quest_start_scripts` 3525 and `quest_template.StartScript` | runs, ends at its first step | p0 terminates under 230121 (`CONDITION_SCRIPT_LOADED` reversed: the C++ answers), `bel:138` |
| Belnistrasz's generic 851620-851631, broadcast 851670-851677, `creature_movement_template` 8516 | no | started only from the quest start script or his EventAI |
| `instance_data_slot` 129 / 1 | no effect | read only by the generic store; a C++ map has the C++ instance |
| conditions 129001, 230121, 230126, 230130 (`INSERT IGNORE`) and rfd-rows's 509001 | as written by whichever package came first | open SELECT 3 |

Verdict: a C++ world may carry the packages; nothing in them acts there.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Replaced by |
|---|---|---|---|
| a35 (`_events`) | the gong's three waves: Krok 1 unloads the module, Krok 5 loads it again | a two-mode card (module unload and load inside it), which the one-card rule forbids | rfd-gong (G1-G13, TK), rfd-reload |
| a35i3 (`_events`) | a35's Krok 1-4 without the module lines, for i3; it accepts `at 249` / `at 255` beside `at 250` / `at 254` | yes for the waves on a rows world only: a world twin | rfd-gong (keeps its x-prefix reads, D7) |
| a43 (`Belnistrasz`) | the escort on the rows world i1: a 10-point `.aoedamage 50000 50` sweep, `trtfollow`, the ritual held by `.aoedamage 50000 25` every 6 s, Plaguemaw by `TargetByName`, the fires `Not spawned`, `qlog done=1`, `bel=nil`; world proof: forbid `npc_belnistraszAI` | for the finish, the fires and the credit; the ritual's middle (D2's evade, BE12, BE13) only through shots; a world twin of a43c; `companion = "Two"` on a group the card never needs | rfd-belnistrasz |
| a43c (`Belnistrasz`) | a43 on i2, expecting `npc_belnistraszAI` | the same, the C++ twin | rfd-belnistrasz |
| ar12 (`_dungeon`) | Henry's recipes (skills, options, casts, texts, the greeting) and Belnistrasz's ritual (spawner counts, the wave make-up, the aggro line max 1, the brazier, the fires, the quest status) on i2 only | yes on i2; "red by design on i3" (B281) is the world twin rule broken the other way; its header says `npc_belnistraszAI` "stays in the core", which is wrong (it is in mod-razorfen-downs) | rfd-henry (HS1-HS7 with ar12's reads), rfd-belnistrasz (BE7-BE9, BE12, BE21, BE22 with ar12's reads) |

All five are removed (section 8.2). The trt flat copies `Claude outputs/karty/test/a35*.toml`, `a43*.toml`, `razorfen_downs_belnistrasz_split.py` and
`ar12.toml` become obsolete with them; `MAP.tsv` and `INDEX.md` lose their five lines.

## 3. Gap classes (every E and U line)

- **E** (eyes): G14 / D5 (the gong's own use), BE14 / D2 (he does not turn while kneeling); the E part of BE18 (the cheer).
- **U** (unobservable), each with its reason in its row: G15 / D6 (an info line), G16, G17, LF3 (no caller), TK4 (wire.log omits melee),
  BE17, PM3 (no player path to leave a summon alone), BE23 (90 min), BE25 (no clean regen read), BE28 / D1, BE32 / D12 (one player),
  BE30 (no player path to his death), BE33 / D13 (never reached), PM2 (never cast), LF1 (an event's spawn), MO5 (nothing to call), AM9
  (One never dies), AM11 (an evade), GL4, T8 (a path), RS5 (a charm the core refuses), T7, X2, X3, X4 (nothing bound).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), a level 60 warrior, `.god on` in the setup (the fights are read, not survived; charms and
mana drains are U). GM only for the setup and for reads (`.gm on/off`, `.god on`, `.instance unbind 129`, `.go creature|xyz`,
`.damage`, `.aoedamage`, `.debug instancedata`, `.gobject info`, `.list auras`, `.npc info`, `.npc aiinfo`, `.npc summon`, `.modify
faction`, `.combatstop`, `.learn`, `.unlearn`, `.setskill`, `.quest status`), each marked `# FALLBACK`. A pull is One at `.gm off` 2 yd
from the unit; a click is One at `.gm off` within 3 yd. The escort cards need 3523 rewarded and 3525 absent (`[setup] quests_rewarded =
[3523]`, `quests_absent = [3525]`, a43's keys). No bot: a43's `companion = "Two"` is dropped (D1 and D12 are U for that reason).

## 5. Card plan (11 cards, the whole of Razorfen Downs)

| Card | Group | World | Steps | Measures | Est |
|---|---|---|---|---|---|
| rfd-gong | `_events` | both | Setup; Ring 1; Fiends; Ring 2; Reavers; Ring 3; Tuten'kash | G1-G14, TK1-TK3 | 420 s |
| rfd-reload | `_events` | both, i2 or i3 only | Setup; Out; In; The gong; Control | L1-L3 | 180 s (+ the wait) |
| rfd-belnistrasz | `Belnistrasz` | both | Setup; Sweep; Escort; Ritual; Finish | BE1-BE16, BE18, BE19, BE21, BE22, BE24, BE26, BE27 | 600 s |
| rfd-belnistrasz-fail | `Belnistrasz` | both | Setup; Far; Abandon; Off the map | BE29, BE31, BE34 | 240 s |
| rfd-henry | `Henry-Stern` | both | Setup; Low skills; Recipes | HS1-HS7 | 120 s |
| rfd-faltheress | `Faltheress` | both | Setup (summon); Fight | LF2 | 80 s |
| rfd-plaguemaw | `Plaguemaw` | any | Setup (summon); Fight | PM1 | 70 s |
| rfd-mordresh | `Mordresh` | any | Fight | MO1-MO4 | 90 s |
| rfd-amnennar | `Amnennar` | any | Fight | AM1-AM7, AM10 | 140 s |
| rfd-glutton | `Glutton` | any | Fight | GL1-GL3 | 90 s |
| rfd-ragglesnout | `Ragglesnout` | any | Setup (pool landing); Fight | RS1-RS4 | 100 s |

"both" = a card whose rows differ between the worlds (the module's units, the instance's slot, the escort, Henry's menu); "any" = no
module line and no slot read. The lab runs every card on a C++ and a rows world either way. rfd-belnistrasz and rfd-belnistrasz-fail
read D2, D3, D11 and D14: until rfd-rows is applied (and the world restarted), BE13, BE16, BE31 and BE34 are expected red on a rows
world (the line rows); rfd-gong's G6 (D4) and rfd-henry's HS2 (D8) the same. Their headers say so.

### 5.1 Card spec for `rfd_cards.py`

Write `test-cases/Razorfen-Downs/rfd_cards.py` on the pattern of `Shadowfang-Keep/sfk_cards.py` (its `say`, `w`, `lua`, `mark`, `shot`,
`wait_for`, `until`, `click`, `click_obj`, `walk_to`, `pick`, `pick_alive`, `clear_target`, `gm_pick`, `E` / `F` / `EYES` / `FERR`,
`state`, `kill`, `pull`, `hp_to`, `kill_adds`, `new_instance`, `lab_proof`, `setup_step`, `finish`, `add`, `reload_steps` with its
`RELOAD_*` constants, `plain_boss`, `render`, `write_card`, `update_map`, `retire`) and `Wailing-Caverns/wc_cards.py` (its `sweep()`,
`follow_to`, `disciple_steps` escort idiom, `gated_dmg`, `gm_kill`, `kill_nearby`, `gossip_read`, `EC(spell, entry, quote)`).
`OUTSIDE = ".go xyz -4659.6 -2524.2 81.4 1"`, the unbind `.instance unbind 129`. Each card's `[card]`: `dungeon = "Razorfen Downs"`,
`suites = ["Razorfen Downs"]`, `covers = ["modules/mod-razorfen-downs/"]`, `depends` = core module, `rows:Razorfen Downs`,
`trt:crates/trt/`; `[env] party = ["One"]`, `group = false`. Quotes cite the row ids (`G4: ...`). Card text, step names and comments in
English.

Rules every card keeps:
- Every Setup opens with the lint's lab proof (`{mark="ai"}`, `.npc aiinfo` at the card's unit, `wait 2`).
- Every NPC aura is a `.list auras` read in the form `id: <spell> eff: 0 type: `.
- Every kill is an `until` on `UnitName('target')` first (a Lua `.damage` hits the old selection); a GM kill of a unit the card does
  not fight is marked FALLBACK; GM hits that should look like a spell are `.damage N 1 585`, in steps small enough that an HP event
  fires at its mark.
- `pick_alive` tabs past corpses; `.combatstop One` after every sweep or `.aoedamage`.
- The player walks into reach (3 yd) before every click; wanderers (Glutton) are reached by `.go xyz`.
- Every window is bounded by marks inside its step; every chat forbid has a chat line inside its window (a `.gps`); yells and says
  that only reach chat take `anchor_log = "chat"`. Every RFD line is language 0: no Orcish handling.
- Triggered spells (the recipes 13029 / 13030, Idol Shutdown 12774) are read as `X by Y` (the `spell X by Y hit` line), not `start`.
- Premises are `premise=True` ("nelze posoudit" when they fail).

**rfd-gong** (G1-G14, TK1-TK3), timeout 600
- Setup: out, unbind, `.go xyz 2549.5 858.5 51.5 129` (3 yd from the gong); the trash within 30 yd dies to GM kills first (FALLBACK),
  `.combatstop One`, lab proof on the nearest trash. `.debug instancedata 1`. Premise: E `Instance data 1 = 0` (G1).
- "Ring 1": `.gm off`, `{ click = { object = 32045 } }` (mark `r1`), shot `gong` at r1+1 (G14), `.debug instancedata 1` at r1+2, a
  second click at r1+5, `.debug instancedata 1` at r1+7, `.gm on` (the Fiends do not aggro a GM), hold to r1+30. Checks: E `Instance
  data 1 = 1` after r1 within 3 (G2); E `Instance data 1 = 1` after r1+6 within 2 (G3); E `seen 7349 hp 1597/1597` mn 8 mx 8 in
  r1..r1+6 (G4), E `at 249|at 250` mn 4 and `at 254|at 255` mn 4 on those lines (G4); E `move 7349 run` mn 4 in r1..r1+8 (G5); E
  `move 7349` mn 1 in r1+14..r1+30 (G6; a35's choice D4: red on a rows world).
- "Fiends": `pick_alive('Tomb Fiend')` first, `.npc aiinfo` (mark `ai2`); premise E `npc_tomb_creatureAI|CreatureEventAI` (world
  proof). Seven gated kills (`.damage 1600 1 585`, marks `f1`..`f7`), `.debug instancedata 1`, `.gm off`, a click, `.gm on`, `.debug
  instancedata 1`; the eighth kill (mark `f8`), `.debug instancedata 1`. Checks: E `Instance data 1 = 8` twice, around the click (G7);
  E `Instance data 1 = 9` after `f8` within 3 (G8).
- "Ring 2": `.gm off`, click (mark `r2`), `.debug instancedata 1` at r2+2, `.aoedamage 1 40` at r2+8 (the Reavers fight One), hold
  12 s. Checks: E `Instance data 1 = 10` (G9); E `seen 7351 hp 4769/4769` mn 4 mx 4 in r2..r2+6, `at 249|at 250` mn 2, `at 254|at 255`
  mn 2 (G9); E `start 745 by 7351` after r2+8 within 10 (G10).
- "Reavers": `.gm on`, four gated kills (`.damage 4800 1 585`, mark `rv4` on the last), `.debug instancedata 1`. Check: E `Instance
  data 1 = 14` after `rv4` within 3 (G11).
- "Ring 3": `.gm off`, click (mark `r3`), `.debug instancedata 1`. Checks: E `Instance data 1 = 15` (G12); E `seen 7355` with `at 250`
  within 6 (G12).
- "Tuten'kash": `pick('Tuten''kash')`, `.list auras` (TK1), `.gm off`, pull at 2 yd (mark `p`), hold 16 s, gated kill (mark `d`),
  `.gm off`, click at d+3, `.debug instancedata 1` at d+5, `.gps` at d+6. Checks: E `id: 8876 eff: 0 type: ` and E `id: 12254 eff: 0
  type: ` (TK1); E `start 12252 by 7355` after `p` within 6, mn 2 in 16 (TK2); E `start 12255 by 7355` in p+8..p+15 (TK3); E `Instance
  data 1 = 15` after `d` within 7 (G13); FERR from Setup.

**rfd-reload** (L1-L3), on sfk-reload's pattern and its `RELOAD_CONF` text: `NEEDS Instance.UnloadDelay <= 20000` on the world (i2
and i3 have 20000); no `.instance unload`.
- Setup: out, unbind, `.go xyz 2549.5 858.5 51.5 129`, the trash within 30 yd dies (FALLBACK), lab proof, `.gm off`, click the gong
  (mark `r`), `.gm on` (the Fiends do not aggro a GM), `.debug instancedata 1`; `.npc summon 721` (a Rabbit, absent from map 129: the
  load marker, a summon is not saved) at the landing 2593.7 1111.2, Lua `marker=<present|none>`. Premises: E `Instance data 1 = 1`; E
  `marker=present`.
- "Out": `.go xyz 2593.7 1111.2 51.0 129` (the entrance, a marked setup move), walk into areatrigger 444 (2593.94 1124.64, r 11); a
  marked `OUTSIDE` only if still inside; wait `RELOAD_WAIT` (30 s) outside.
- "In": walk into areatrigger 442 (-4666.52 -2536.82, r 10), mark `re` at the arrival on map 129 (FALLBACK port only if not through);
  hold 10 s.
- "The gong": `.go xyz 2549.5 858.5 51.5 129`, `.debug instancedata 1`, `.gm off`, click (mark `r2`), `.debug instancedata 1` at
  r2+2, hold 8 s. Checks: E `Instance data 1 = 0` after `re` (L1); E `Instance data 1 = 1` after `r2` within 3 (L2); E `seen 7349` mn
  8 after `r2` within 6 (L3).
- "Control" (a `state()` step): `.go xyz` to the marker spot, Lua `marker=` again. Check: E `marker=none` ("State: new map; otherwise
  nelze posoudit": the world's UnloadDelay was too long).

**rfd-belnistrasz** (BE1-BE16, BE18, BE19, BE21, BE22, BE24, BE26, BE27), timeout 780, `[setup] quests_rewarded = [3523]`, `quests_absent = [3525]`
- Setup: out, unbind, `.go creature 87171`, lab proof at him with `.npc aiinfo` (premise E `npc_belnistraszAI|CreatureEventAI`: the
  world proof), `.npc info` (premise E `npcFlags: 2.`, BE1).
- "Sweep": `sweep()` over a43's ten points (2570.69 753.57 55; 2530.08 797.48 46.5; 2495.25 789.41 40; 2486.64 826.65 44; 2538.96
  877.36 48; 2544.29 909.12 46.8; 2522.69 933.55 48; 2540.23 973.34 50.5; 2558.75 969.24 51; 2577 947 53.5), `.aoedamage 50000 50`
  twice per point, `.combatstop One`, back to `.go creature 87171`.
- "Escort": `.gm off`, walk to 3 yd, click him, Lua accepts 3525 from the `QuestFrame` (mark `q`; Lua `qf=<title>` before the accept,
  BE1), `.npc info` at q+4; follow him with wc's `follow_to` (re-select, hop `.go creature 87171` when 28 yd behind, FALLBACK). At his
  point 10 (the `.gps` X under 2540 is the trigger) `.npc summon 7333` 3 yd ahead of him (mark `bo`, FALLBACK: the walk's own trash is
  swept), hold 12 s, `.aoedamage 50000 10`, `.combatstop One`. Checks: E `All right, stay close` after `q` within 3, anchor_log chat
  (BE2); E `Faction: 250` and E `npcFlags: 0.` (BE3); E `move 8516` after `q` within 5 (BE4); E `start 9053 by 8516` after `bo` within 4
  and E `start 11831 by 8516` after `bo` within 9 (BE26); F `You'll rue the day` and F `look sharp, friends` in bo..bo+12 with a `.gps`
  inside (BE27).
- "Ritual": follow to point 22, then `.go xyz 2547.2 977.5 50.0 129` (point 22, 30-42 yd from every spawner: the wave goes for him, not
  One) before his START_RIT line (mark `rit` on the chat line, `wait_for` chat `Okay, here we go`); `.go xyz 2577 952 53 129` only to
  read (`.gps` at him at rit+3, then back to point 22). Wave 1 (rit+2): hold until the wave hits him (shot `kneel` at rit+6), at most 6
  s, then `.go xyz 2577 952 53 129`, `.aoedamage 50000 35` (mark `w1`), `.combatstop One`, back to point 22; `.list auras` at him at
  w1+3. Wave 2 (rit+41): the same (mark `w2`, `.list auras` at w2+3). Waves 3-5 (rit+81, +121, +161): One stands at point 24 beside
  him (`.go xyz 2575.6 950.1 52.8 129`), the waves go for One, `.aoedamage 50000 35` 6 s after each `seen 8611`. Plaguemaw (rit+221):
  One at point 24, hold 4 s after `seen 7356`, then a gated kill (`.damage 18500 1 585`). Checks: E `X: 2575.` (BE5); E `12774 by 8516`
  after `rit` within 4 (BE6); E `seen 8611` mn 5 mx 5 from `rit` to the `One more minute` line and mn 1 mx 1 after it (BE7); E `seen
  7333` mn 2, `seen 7329` mn 1, `seen 7335` mn 1 within 3 of the first `seen 8611` (BE8); the three minute yells in their windows,
  anchor_log chat (BE9); E `seen 7356` after `One more minute`, F `seen 7333` after it (BE10); F `start 9053 by 8516`, F `start 11831
  by 8516` from `rit` to the finish line (BE11); E `You'll rue the day|look sharp, friends` mn 1 mx 1 in rit..rit+75 (BE12); F `move
  8516` after `w1` and `w2` within 9, F `aura- 8662 12774` from `w1` to `rend` (BE13, section 9.1); EYES `kneel` (BE14); E `attack start by 7333 on player`
  within 3 of the third `seen 8611` (BE15); F `attack start by 7356 on player` within 4 of `seen 7356` (BE16).
- "Finish": hold to the finish yell (mark `fin`, `wait_for` chat `That's it -- we made it`), shot `finish` at fin+1, Lua `qlog done=<1|0>` at fin+6, `.quest status 3525`, `.gobject info 32029`, `32031`, `32027`, `32030` at fin+8, Lua
  `bel=<found|nil>` (`TargetByName('Belnistrasz', true)`) at fin+12. Checks: E the finish yell in rit+238..rit+246 (BE18); E `qlog
  done=1` and E `Quest ID: 3525 - [COMPLETE]` (BE19); BE20 is U (section 9.1); E `go+ 152097` with `at 2577.2 947.1`
  after `fin` within 5 (BE21); E `Not spawned` mn 4 after fin+7 within 3 (BE22); E `bel=nil` (BE24); FERR from Setup.

**rfd-belnistrasz-fail** (BE29, BE31; BE34 added in 9.1), `[setup]` as rfd-belnistrasz
- Setup: out, unbind, `.go creature 87171`, lab proof + world proof at him, `.npc info` (premise `npcFlags: 2.`).
- "Far": accept 3525 (mark `q`), follow him 15 s (premise: E `move 8516` after `q` within 5), `.go xyz 2593.7 1111.2 51.0 129` (the
  entrance landing, 320-365 yd from every point of his path; the Gong's spot of the first plan was 140 yd from his spawn but only
  99 yd from where he stands at `far`, section 9.3), mark `far`, hold 10 s, `.go xyz` to his last `.gps` spot, Lua `qlog failed=<1|0>` (`GetQuestLogTitle` isComplete -1) and `bel=` at
  far+12. Checks: E `qlog failed=1` (BE29); E `bel=nil` (BE29).
- "Abandon" (instance 2): out, unbind, `.go creature 87171`, accept 3525 (mark `q2`), follow him 10 s, Lua abandon (`SelectQuestLogEntry`
  of 3525, `SetAbandonQuest()`, `AbandonQuest()`, mark `ab`), keep following, Lua `bel=` at ab+8. Checks: E `bel=found` (BE31); E
  `move 8516` in ab+6..ab+12 (BE31; D11: red on a rows world, open in 8.4).

**rfd-henry** (HS1-HS7): out, unbind, `.go creature 87169`, lab proof at him (no world proof: he has no AI class). `.learn 2550`,
`.setskill 185 174 300`, `.unlearn 13028`, `.learn 2259`, `.setskill 171 179 300`, `.unlearn 3451` (FALLBACK: the skills are the
premise, not the mechanic). "Low skills": `.gm off`, walk to 3 yd, click him, Lua `h0 cook=<option shown> alch=<option shown>
text=<GetGossipText()>`, close. Checks: E `h0 cook=0 alch=0` (HS1); E `text=Greetings` (HS2; D8: red on a rows world). "Recipes":
`.setskill 185 175 300`, `.setskill 171 180 300`, click, Lua `h1 cook= alch=` (HS3, HS4), choose the cooking option (mark `c`), Lua `p1
text=`, close, click, Lua `h2`, choose alchemy (mark `a`), Lua `p2 text=`, close, click, Lua `h3`. Checks: E `h1 cook=1 alch=1`; E
`13029 by 8696` after `c` within 3 and E `p1 text=Hm... yes, I do have a recipe` (HS5); E `13030 by 8696` after `a` within 3 and E `p2
text=Well yes, I do know a rare alchemical recipe` (HS6); E `h2 cook=0 alch=1`, E `h3 cook=0 alch=0` (HS7).

**rfd-faltheress** (LF2): out, unbind, `.go xyz 2582.7 695.8 56.9 129`, `.npc summon 14686` (FALLBACK: game event 81 is not
started, LF1), lab proof at her with world proof (premise E `boss_ladyFaltheressAI|CreatureEventAI`), `.modify faction 14` at her
(FALLBACK), `.gm off`, pull at 2 yd (mark `p`), hold 20 s, gated kill (10789 HP). Checks: E `start 8105 by 14686` in p+6..p+10; mn 2
in p+6..p+18.

**rfd-plaguemaw** (PM1): out, unbind, `.go xyz 2582.8 954.4 52.5 129` (the first spawner), `.npc summon 7356` (FALLBACK: the ritual
is rfd-belnistrasz's), lab proof, pull (mark `p`), hold 15 s, gated kill (18442 HP). Check: E `start 12946 by 7356` in p+7..p+13.

**rfd-mordresh** (MO1-MO4): `plain_boss` at 87187 (2466.62 671.44 63.47); the trash within 25 yd dies first (FALLBACK, MO5). Pull at
2 yd (mark `p`), hold 14 s in melee, step back to 15 yd (`walk_to`) for 12 s (MO4), back to melee, hold to p+44, gated kill. Checks:
MO1 chat `Slay them, my brethren` within 3 of `p`; MO2 one of the three lines in p+28..p+42; MO3 `start 12470 by 7357` in p+7..p+13;
MO4 `start 12466 by 7357` mn 2 in the 15 yd window.

**rfd-amnennar** (AM1-AM8, AM10): `plain_boss` at 87209 (2403.37 960.93 55.14). Pull (mark `p`), hold 16 s; `hp_to` 78 % (mark
`h78`), 62 % (`h62`), 30 % (`h30`) by `.damage N 1 585`, 6 s between; gated kill (mark `d`); Lua `spec=` at d+4. Checks: AM1 chat `You'll
never leave this place alive` within 3 of `p`; AM2 `start 15530 by 7358` within 8; AM3 `start 15531 by 7358` within 16; AM4 `start 13009
by 7358` in p+7..p+10; AM5 `I am the hand of the Lich King` within 4 of `h78`; AM6 `begins to summon wraiths` and `To me, my servants`
within 4 of `h62`, `seen 8585` after `h62` within 6; AM7 `Come, spirits` within 4 of `h30`; AM8 `move 7358` within 4 of `start 15531
by 7358` (a guess); AM10 E `spec=none`.

**rfd-glutton** (GL1-GL3): `.go xyz 2468.71 1006.83 23.76 129` (a wanderer: the card goes to his spawn and `pick`s him), `.list
auras` (GL1), pull, `hp_to` 48 % (mark `h48`), `.list auras` at h48+2, `hp_to` 13 % (`h13`), gated kill. Checks: GL1 both auras; GL2
chat `is getting really hungry` within 4 of `h48` and `id: 12795 eff: 0 type: `; GL3 chat `is VERY HUNGRY` within 4 of `h13`.

**rfd-ragglesnout** (RS1-RS4): the pool landing (RFK's Halmgar, sfk-captain's): `.go xyz 2413.04 1025.87 37.88 129`; if the
Splinterbone Warrior 87241 stands there, it dies to a GM kill and `.npc summon 7354` (FALLBACK), Lua `rs=<pooled|summoned>`. Lab
proof, pull (mark `p`), hold 8 s in melee, 12 s at 15 yd, `hp_to` 50 % (mark `h50`), hold 18 s, gated kill. Checks: RS1 E `rs=pooled|rs=summoned`;
RS2 `start 11639 by 7354` within 6 of `p`; RS3 `start 12471 by 7354` mn 2 in the 15 yd window; RS4 `start 12039 by 7354` within 18 of
`h50` (a guess).

## 6. Open SELECTs (the lab, read-only)

### 6.1 Answers

Answered by the lab on 2026-11-01 (`tortoise-development-maintainer/the port notes): every point on i1, i2, i3, w1 and w2
(point 10 on i1, w1 and w2; i2 and i3 are 20000 from the SFK answers). Each point below ends in **Resolved** or **Still open**.

1. `creature_template` 7349, 7351, 8696, 14686, 8516 (`ai_name`, `script_name`, `gossip_menu_id`, `faction`, `health_max`, `mana_max`)
   on i1, i2, i3 and w1: which worlds carry the as_rows (EventAI, 869600) and which the restore.
   **Resolved** (w2 asked too). Identical on all five worlds: Tomb Fiend 7349 and Tomb Reaver 7351 `ai_name` EventAI, script
   `npc_tomb_creature`, faction 152, HP 1597 and 4769; Henry Stern 8696 no `ai_name`, script `npc_henry_stern`, gossip menu 869600,
   faction 35, HP 1615; Lady Falther'ess 14686 EventAI, script `boss_lady_faltheress`, faction 35, HP 10789, mana 5132; Belnistrasz 8516
   script `npc_belnistrasz`, faction 35, HP 1328, mana 1097. **Belnistrasz's `ai_name` differs: EventAI on i1, i3 and w1, empty on i2 and
   w2.** So the Belnistrasz rows (`razorfen_downs_belnistrasz_as_rows.sql`) sit on i1, i3, w1 and the restore on i2, w2. That says where
   the DB rows are, not which world runs them: i1 loads mod-razorfen-downs, which takes Belnistrasz by script name over his EventAI
   (section 1.14). **Corrected in 9.1:** the C++ worlds are i1, i2 and w2, the rows worlds i3 and w1 (the lab, the BFD, RFK,
   WC and SFK split); reading "rows i1" from the `ai_name` was the builder's misread. The older
   `razorfen_downs_as_rows.sql` (EventAI on 7349, 7351, 14686, the gong, Henry's menu 869600) is on all five worlds; the loaded module
   takes those units by script name anyway (section 1.14), so the world proof for the gong and Falther'ess stays a premise on `.npc aiinfo`.
2. `gameobject` 32045 `spawntimesecsmin/max` and `gameobject_template` 148917 `data3`, `data4`, `data11` on each world (D5: the gong's
   own use and its despawn on a rows world).
   **Resolved.** Spawn time 0 / 0 on all five worlds (the as_rows value; no effect where the C++ runs, whose `GOHello` returns true
   before the default use); template 148917 `data3` 196608 (autoclose 3 s), `data4` 1, `data11` 1 on all five. D5 stands as written:
   the rows world plays the goober's default use, the C++ world never does.
3. `conditions` 129001, 230121, 230126, 230130, 509001 on every world: `INSERT IGNORE` entries; another package's values would change
   the waves or the escort's fail.
   **Resolved.** The five rows are identical on all five worlds: 129001 (type 34, 1, 1), 230121 (62, flags 3), 230126 (25, 2, 100), 230130
   (25, 1, 0), 509001 (43, 0, 0, 0, 0, flags 2). No other package wrote different values under the `INSERT IGNORE` entries. What wrote
   509001 on a world without rfd-rows is not in this read.
4. `instance_data_slot` WHERE `map` = 129 on every world (L1 rests on slot 1 flags 4).
   **Resolved.** One row on all five worlds: map 129, slot 1, flags 4 ("the gong: waves rung and their dead (1, 9, 10, 14, 15)"). L1 stands.
5. `event_scripts` WHERE `id` = 3130 on each world (G2 on a rows world).
   **Resolved.** Two rows on all five worlds: command 39 (start generic 734950, priority 1, flags 100) and command 37 (one more in slot 1,
   priority 0). G2 stands (the order in which i3 lists them differs, the rows do not).
6. `npc_gossip` WHERE `npc_guid` = 87169, and `npc_text` WHERE `text0_0` LIKE 'Greetings%$N%' (D8: whether the C++ greeting is the
   default, and an npc_text the rows could use instead of 2113).
   **Resolved.** No `npc_gossip` row for guid 87169 on any world: the C++ greeting is the default message (D8 stands, HS2 is red on a
   rows world). `npc_text` rows that read "Greetings, $n." exist (IDs 1, 68, 328, 384, 1228, 1569, 4258, 4732, 7800, all broadcast 10783):
   any of them is the rows' candidate for menu 869600's text instead of 2113.
7. `game_event` 81 and its active state on each world (LF1; the cards do not need it).
   **Resolved.** The row is the same on every world (no start or end date, occurence 525600, length 999999999, required phase 3); the
   runtime active state is not in the DB, so a SELECT cannot read it. LF1 stands; rfd-faltheress summons her.
8. `gameobject` 32027, 32029, 32030, 32031 `spawntimesecsmin/max` (BE22 / BE23).
   **Resolved.** 5400 / 5400 on all four guids on all five worlds. BE23 stands (90 minutes, U); the cards read BE22 as `Not spawned`.
9. `script_waypoint` WHERE `entry` = 8516 and `creature_movement_template` WHERE `entry` = 8516 (counts and point 24's `waittime`) on
   each world.
   **Resolved.** `script_waypoint` 8516: 25 points (max id 25), point 24 `waittime` 0, on all five worlds. `creature_movement_template`
   8516: 25 points (max 25), point 24 `waittime` 3000, on i1, i3 and w1; no rows on i2 and w2. The rows' 3 s wait at point 24 exists
   only where the rows do; the C++ pause there is the escort's own (START_RIT).
10. `Instance.UnloadDelay` in i1 / w1's mangosd.conf (rfd-reload; 20000 on i2 / i3 from SFK).
    **Resolved.** 1800000 on i1, w1 and w2; 20000 on i2 and i3. **rfd-reload runs on i2 and i3 only**; on the others the unload takes 30
    minutes and the card's control step reads "cannot judge: Instance.UnloadDelay too long".
11. `creature_template` `health_max` of 7355, 7356, 7357, 7358, 8567, 7354, 14686, 8585 on the worlds (the gated kills rest on them).
    **Resolved.** Identical on all five worlds and equal to the table of section 1.1: Ragglesnout 10449, Tuten'kash 17442, Plaguemaw
    18442, Mordresh 12999, Amnennar 16972, Glutton 20342, Frost Spectre 2168, Lady Falther'ess 10789. The cards' gated kills use
    `.damage N 1 585` with N a little over each: 10500, 17500, 18500, 13100, 17000, 20400, 10800; the Tomb Fiends (1597) die to 1600, the
    Reavers (4769) to 4800.
12. Which worlds hold rfd-rows (trt 91e1ccc8) once applied, and whether the freeze update 20261030181420 (the line's RFD as_rows, which
    puts D1-D3 back) was applied anywhere.
    **Resolved for the freeze update, still open for rfd-rows.** The freeze update 20261030181420 is not applied on any world (no
    `migrations` row on i1, i2, i3, w1, w2). Newest d6 revisions: i1 and i2 40655bd1b (2026-10-30), i3 69ebb79f8 (2026-11-01 15:14),
    w1 69ebb79f8 (16:17), w2 0d39b2177 (2026-10-21); 5670a73f7 and 69ebb79f8 are applied on i3 and w1 after de753fce6. 230 does not say
    whether those carry rfd-rows. **Still open:** which worlds hold rfd-rows (it is in the d6-wip, GO at trt ed9ff938, applied by the lab
    with a world restart). Until then BE13 (D2), BE16 (D3), G6 (D4), HS2 (D8), BE31 (D11) and BE34 (D14) are expected red on a rows
    world.

## 7. Notes for the first runs (guesses, said)

- BE12 / BE13 / BE14: the wave of rit+2 should go for Belnistrasz when One stands at point 22 (30-42 yd from each spawner, past the
  wave's 15 yd player search and its aggro radius against level 60). If the wave stands idle, the builder moves One to 20 yd (still
  past 15) or hits a wave mob once with `.damage 1` from point 22 (FALLBACK) and lets it run; BE12 / BE13 are then premise-gated on
  `attack start by 7333` on 8516 or any line that shows he was hit.
- BE13 reads 12774 on him with `.list auras`; the C++ casts it on himself and removes it from himself (`esc:219`), so the aura should
  be his. If `.list auras` shows nothing on both worlds, the builder reads the channel through `.npc info` or drops the clause to a
  shot (said in the card).
- BE16: Plaguemaw should go for Belnistrasz on the C++ world (he stands 8.8 yd from each spawner, nearer and of lower level). If the C++
  run shows `attack start by 7356 on player` anyway, the clause is wrong, not the rows.
- G6 (D4) is a35's written choice: red on a rows world until a35 drops the "stops wandering" step. If the C++ Fiends show no `move 7349`
  in r1+14..r1+30 either (the wander radius of the template may be 0), the row is not a difference and becomes U.
- AM8: the rooted-target move needs One rooted by his Frost Nova; a god One is still rooted. If no `move 7358` shows on either world,
  AM8 becomes U.
- RS4: Heal 12039 on himself needs him under the list's HP threshold (not read here); 50 % is a guess.
- `.gobject info` on a despawned fire answers `Not spawned` (a43's read, green on i1 and i2).
- The rfd-* cards make 12 new instances (rfd-belnistrasz-fail two): at most 5 an hour per account, so the lab spaces them.
- A `creature_ai_*` change on a lab world needs a world restart before the next run (trt `type5-skip-missing` README, 4966d01e); rfd-rows
  says the same for its apply.

### 7.1 Builder's guesses (rfd_cards.py, 2026-11-01)

Where the spec was open the builder took the reading most like the SFK and WC cards. All of these are first-run unknowns:

- **Worlds.** One file per mechanic for both modes; the C++ worlds are i1, i2 and w2, the rows worlds i3 and w1 (9.1; the builder's
  "rows i1" from 6.1 point 1 was a misread). The Tomb
  creatures, Falther'ess and Belnistrasz carry a premise that accepts the C++ class or `CreatureEventAI`.
- **Lab proof.** rfd-gong and rfd-reload take it on the nearest trash at the Gong (`TargetNearestEnemy`; the trash has no fixed name).
  rfd-reload runs on i2 and i3 only (6.1 point 10).
- **Gong lock.** The locked Gong is rung by `use = { object = 32045 }`, not `click` (a `click` refuses a locked Gong). G6 reads
  `move 7349` in r1+14..r1+30 off a mark offset, because a window mark floating after a bare wait is a lint error.
- **Tuten'kash.** One hops to 4 yd from summon point A (2506.5 846.5 47) before the pull, so the TK2 and TK3 windows are not eaten by a
  50 yd walk; they are anchored on the pull mark. His HP is 17442, the kill 17500.
- **BE13.** The spec reads Idol Shutdown 12774 with `.list auras`; a43 (i1 and i2, 2026-10-19) found it is a channel onto the Idol Oven
  Fire Target, not an aura on him ("Target unit has 0 auras"). BE13 is therefore a forbid on `move 8516` in the 9 s after each of waves 1
  and 2 are killed (a self-evade would run him home); BE20 stays a forbid on `id: 12774` after the finish. Both wait for the first run. (9.1: BE13 also forbids `aura- 8662 12774`; BE20 is U.)
- **Waves in the ritual.** Marks sit immediately before each read; waves 2-5 are synced on the wire `seen 8611` after a mark instead of
  fixed waits; waves 1 and 2 are killed 8 s and 5 s after their spawner (One hops beside them, `.aoedamage 50000 35`, back to point 22;
  `.aoedamage` spares friendly Belnistrasz only with `.gm off`). Point 22 is detected by his `.gps` within 9 yd of (2547.2 977.5), or by
  the START_RIT line when One lags.
- **BE26.** The Withered Battle Boar is summoned at One's position when his `.gps` X is under 2540 (`rfdwalk`); the windows are 6 s for the
  Fireball and 11 s for the Frost Nova (the spec's 4 and 9, widened by 2 for the summon).
- **BE12.** One line from the two, max 1 over waves 1 and 2; without rfd-rows wave 2 may say it again (D9).
- **BE18 and the minute yells.** The finish yell is read as the name-free fragment `we made it`; the minute yells are `literal` (they
  hold words the slot-name mapping would rewrite: "Three minutes left", "One more minute").
- **BE21.** The brazier is two clauses, `go+ 152097` and `at 2577.2 947.1`, both within 6 s of the finish yell.
- **BE31.** The first instance's failed entry is removed with `.quest remove 3525` (FALLBACK) before the second instance's accept.
- **Mordresh and Ragglesnout.** One steps back 12 yd from melee (`step_back`) and stays there; the spec's return to melee is dropped (a
  walk back needs a position). MO4 and RS3 are read in the 15 s after the step.
- **Amnennar.** The HP yells are read from the mark set before each `hp_to` step, not from the "reached" mark, so a yell that fires one
  tick early is still in its window; AM10 reads `spec=none` 4 s after a mark placed after the kill.
- **Glutton.** The hop is `.go creature 87242` (his live spot), not xyz.
- **Falther'ess and Plaguemaw** are `.npc summon` at the spot (LF1 and the ritual are not what these cards test).
- **Old cards.** a35, a35i3, a43, a43c and ar12 are not deleted by this generator (`RETIRED` is empty); section 8 still lists them.
- **Unverified formats.** The `.gps` reply is read with the pattern `X: <n> Y: <n>`; `Not spawned` is a43's `.gobject info` read;
  whether `any` counts combine across alternatives (BE12, MO2) is for the first run to show.

## 8. Coverage check (Opus, 2026-11-01)

Board task RD1 box 1. An independent inventory of map 129 from the base dump and its updates: every `creature` entry with a script name,
an EventAI, a spell list, a path, a link or a pool; every `gameobject` entry with a type, script or spawn state; `areatrigger_template`,
`areatrigger_teleport`, `scripted_areatrigger`; `map_template`; `game_event_creature`; against the module C++, the two d6 as_rows at
de753fce6 and the rfd-rows package (trt 91e1ccc8).

### 8.1 Every row to its card

| Rows | Card |
|---|---|
| G1-G14, TK1-TK3 | rfd-gong |
| G15-G17, TK4 | none (U) |
| L1-L3 | rfd-reload |
| BE1-BE16, BE18, BE19, BE21, BE22, BE24, BE26, BE27 | rfd-belnistrasz |
| BE29, BE31, BE34 | rfd-belnistrasz-fail |
| BE17, BE20, BE23, BE25, BE28, BE30, BE32, BE33 | none (U) |
| PM1 | rfd-plaguemaw |
| PM2, PM3 | none (U) |
| HS1-HS7 | rfd-henry |
| LF2 | rfd-faltheress |
| LF1, LF3 | none (U) |
| MO1-MO4 | rfd-mordresh |
| MO5 | none (U) |
| AM1-AM8, AM10 | rfd-amnennar |
| AM9, AM11 | none (U) |
| GL1-GL3 | rfd-glutton |
| GL4 | none (U) |
| RS1-RS4 | rfd-ragglesnout |
| RS5 | none (U) |
| T1-T8, X1-X4 | none (trash, objects and areatriggers: the same rows on both worlds; section 1.12) |

### 8.2 Verdict per card

| Card | Verdict |
|---|---|
| a35 | remove: a two-mode card (module unload and load inside it); its waves move to rfd-gong, the load to rfd-reload |
| a35i3 | remove: the rows-world twin of a35's Krok 1-4; its x-prefix reads move to rfd-gong (G4, G9) |
| a43 | remove: a world twin (rows, i1); its sweep, follow, ritual hold and finish reads move to rfd-belnistrasz |
| a43c | remove: a43's C++ twin (i2) |
| ar12 | remove: a C++-only card, "red by design" on a rows world; its Henry reads move to rfd-henry, its ritual reads to rfd-belnistrasz |
| rfd-gong, rfd-reload, rfd-belnistrasz | new (rewrites of a35 / a35i3 / a43 / a43c / ar12 under the one-card rule, plus the fight, the lock reads by click, D2-D4 and the load) |
| rfd-belnistrasz-fail, rfd-henry, rfd-faltheress, rfd-plaguemaw, rfd-mordresh, rfd-amnennar, rfd-glutton, rfd-ragglesnout | new (no old card covered them; rfd-henry takes ar12's Henry half) |

Obsolete in trt with the five: `Claude outputs/karty/test/a35.toml`, `a35i3.toml`, `a43.toml`, `a43c.toml`, `razorfen_downs_belnistrasz_split.py`,
`ar12.toml`.

### 8.3 Facts the check corrected

- `scripts/tier2/razorfen_downs.py`'s docstring and note ("Belnistrasz stays C++", `rows:13`) are out of date: a43's package
  carries the escort as rows.
- ar12's header says `npc_belnistraszAI` "stays in the core": it is in `modules/mod-razorfen-downs/src/razorfen_downs_escort.cpp`.
- The Belnistrasz rows header (`bel:15-16`) says the C++ held the fires out for the instance's life: `SetLootState(GO_JUST_DEACTIVATED)`
  on a spawn with a respawn delay despawns it for that delay (`GameObject.cpp:752-757`), as `DESPAWN_GAMEOBJECT` does; both come back
  at 5400 s. The rows check found the same and corrected the generator's note.
- The rows' escort fail is gated out of combat like the C++ (condition 999, `CONDITION_IS_IN_COMBAT` reversed with the swap, inside
  129049): only the rate differs (D10).
- The rows check's README counts Henry's text 2113 as equal; the C++ greeting is `GetGossipTextId(pCreature)`, which never reads a
  gossip menu (`Player.cpp:14387-14396`): the default, unless `npc_gossip` holds his guid. ar12's i2 clause `text=Greetings One` was
  the C++ answer. D8.
- The C++ instance declares `strInstData` and `Load` but no `Save`: `SaveToDB` saves nothing, and the `OnObjectCreate` lock (`inst:84-88`)
  and the Tuten'kash save (`inst:178-184`) never act (G16). `EXTINGUISH_FIRES` has no caller (G17).
- Ragglesnout is pooled (12901, 30 %) and Lady Falther'ess is an event spawn (81): both cards summon.

### 8.4 Rows defects

- **D1, D2, D3** (the rows check, fixed in rfd-rows trt 91e1ccc8, not applied): until it is, BE13 (D2) and BE16 (D3) are red on a
  rows world; D1 has no card (U). The freeze branch's 20261030181420 puts D1-D3 back if it merges unchanged (open SELECT 12).
- **D4, D8, D11, D14** (9.1 update): fixed in rfd-rows after its GO (trt a4b74bd7, 7a2e219e; delta GO 5c7ac6bc, D12 recheck
  ed9ff938), not applied. D4: 734951 p0's MOVEMENT 0 dropped, the wave walks back (G6). D8: condition 129036 (never true) on
  (869600, 2113), the default greeting (HS2). D11: off the quest counts only in a group (BE31). D14 (the README's D12): the starter
  off the map no longer fails it (BE34). Each stays red on a rows world until the lab applies the package and restarts the world.
- D9 is NOT EXPRESSIBLE (README); D10, D12, D13 are read differences no card turns red. D5-D7 are written choices or info lines with
  no failing read.

### 8.5 Rules carried in from the BFD, RFK, WC and SFK reviews

| Lesson (source) | In this spec |
|---|---|
| a card tests only its own mechanic (BFD 9.1, RFK review) | every card's checks cite its own rows; the sweep, the skill setup and the summons are setup, read only as premises |
| a world premise accepting either line (RFK 9.1) | rfd-gong, rfd-belnistrasz(-fail), rfd-faltheress: `<C++ class>\|CreatureEventAI` |
| the lone level 60 warrior One: charms and mana drains are U (SFK 9) | RS5 U; no mana-drain row on map 129 |
| NPC auras by `.list auras`, the form `id: S eff: 0 type: ` (RFK 9.1) | TK1, GL1, GL2 (BE13 reads the channel on the wire, BE20 U: 9.1) |
| walk into reach before a click (RFK round 2) | the gong (3 yd), Belnistrasz, Henry |
| `.go xyz` for wanderers (WC) | rfd-glutton |
| `.combatstop One` after sweeps (RFK round 2) | rfd-belnistrasz's sweep, the walk fight, every wave kill; rfd-gong's and rfd-reload's trash |
| pooled spawns made deterministic (RFK Halmgar, SFK Captain) | rfd-ragglesnout's landing (`rs=`); Falther'ess and Plaguemaw by summon |
| spell-form GM hits `.damage N 1 585`, small steps | every gated kill and `hp_to` |
| windows bounded by marks inside their step; chat-only lines take anchor_log chat (SFK 9) | `rit`, `w1`, `w2`, `fin`, `bo`, `far`, `ab`, `r1`-`r3` |
| triggered spells read as `X by Y`, not `start` (WC) | 12774 (BE6), 13029 / 13030 (HS5 / HS6) |
| `pick_alive` past corpses; `until` on `UnitName('target')` before a Lua kill (a44, WC 9.1) | the Fiend and Reaver kills |
| the lint's lab proof opens every Setup (SFK 8.5) | every card |
| at most 5 new instances an hour (BFD round 2) | section 7: 12 instances, spaced by the lab |
| a load inside a card through the unload delay, a marker and a control step (bfd-reload, sfk-reload) | rfd-reload |

## 9. Opus review (2026-11-01)

Board task RD1 box 2. All 11 cards were read against SHEET 5.1, the module C++ (`razorfen_downs.cpp`,
`razorfen_downs_escort.cpp`, `instance_razorfen_downs.cpp`), the escort base, the core's command replies, the trt wire and judge,
and the rfd-rows README. The fixes are in `rfd_cards.py`, regenerated. lint: 0 errors. `play --dry` is ok on all 11 cards.

### 9.1 Findings, fixes, first-run notes

**The world split.** C++ (module loaded) = i1, i2, w2; rows = i3, w1. Evidence:
- the i1 and i2 run consoles of 2026-11-01 load `mod-razorfen-downs`;
- i3's console says `Script not found: instance_razorfen_downs`;
- 230 confirmed it (d6 0d6a83598) as the BFD, RFK, WC and SFK split.

6.1 point 1's "rows i1" came from Belnistrasz's `ai_name`. That only shows where the as_rows sit; on i1 the module takes him by
script name and the rows are inert (1.14). The cards do not depend on the split: the world proof accepts `<class>|CreatureEventAI`.
rfd-reload's `Instance.UnloadDelay 20000` holds on i2 (C++) and i3 (rows), one of each mode.

| Card | Verdict | Why |
|---|---|---|
| rfd-gong | kept | G1-G14 and TK1-TK3 cited. The locked-Gong `use` is right: the server drops it on `NO_INTERACT` before distance (`SpellHandler.cpp:311`), and the count is read by `.debug instancedata 1` ("Instance data %u = %u"). G6's r1+14 mark offset is a plain bounded window. D4 is real: 7349/7351 have movement_type 1, and the README traces the random generator back. Header: G6 is red on rows until rfd-rows. |
| rfd-reload | kept | It targets i2 and i3 only, and that holds under the corrected split. |
| rfd-belnistrasz | fixed | (1) BE12: `any = ["Incoming One"]` could never match. `$N` in "Incoming $N - look sharp, friends!" is the attacker, a wave mob (`esc:83`, `DoScriptText(..., pAttacker)`). Fixed to `look sharp, friends`. (2) BE13: 12774 is a channel onto 8662 (spell_script_target 12774 -> 8662, durationIndex 21 = until removed). The `move 8516` forbids stay. Added F `aura- 8662 12774` from `w1` to a new mark `rend` at the Ritual step's end (before the +241 finish yell): the line rows' evade breaks the channel. (3) BE20: it was decoration. `RemoveAurasDueToSpell(12774)` acts on him, who never holds the aura, on both worlds, so no world makes the forbid fall. It is now U, and the clause and its `.list auras` read are gone. (4) BE6's quote names the channel target. (5) The header no longer says "BE31 not fixed" and states the split. |
| rfd-belnistrasz-fail | fixed | Added the step "Off the map" for rfd-rows D12 (this sheet's D14, row BE34). It runs in the Abandon step's instance, so no new instance. Premise `bel=found` (BE31 green). One reads `.gps` at him, ports to the outside point, waits 6 s, and ports back to his spot. Then `bel=found`, `npcFlags: 0.` (still escorting: a failed escort or an unloaded instance gives npcFlags 2) and `move 8516`. In C++, `GetPlayerForEscort()` is null and the check returns false. The line rows fail it at once. The header says D11 and D14 are fixed in rfd-rows, not applied. |
| rfd-henry | kept | Header and quote: HS2 is red on rows until rfd-rows (D8, condition 129036). |
| rfd-faltheress, rfd-plaguemaw | kept | Summoned at the spot; world proof, GM hits in the spell form. |
| rfd-mordresh, rfd-amnennar, rfd-glutton, rfd-ragglesnout | kept | "any" cards. Dropping the return to melee is fine: MO4 and RS3 are read at range in the 15 s after the step back. |

**The builder's guesses in 7.1, judged:**
- **`any` counts combine.** The judge counts one hit per line whichever text matched, so BE12's mx 1 covers both lines.
- **The `.gps` format is right.** The reply is "X: %f Y: %f Z: %f".
- **Tuten'kash's HP 17442 is confirmed.** 230 checked it (6.1).
- **The gong `use` is right** (see the table).
- **G6's anchor is right** (see the table).
- **BE13 moves from the aura read to the move and channel forbids** (above).
- **The dropped return to melee is fine** (see the table).

**Rows package coverage:**

| rfd-rows | Read by |
|---|---|
| D1 | U (BE28, one player) |
| D2 | BE13 and BE14 |
| D3 | BE16 |
| D4 | G6 |
| D8 | HS2 |
| D11 | BE31 |
| D12 (D14 here) | BE34 |

**First-run notes for the lab:**
- **The channel on the wire.** It is not proven that the wire shows `aura+ 8662 12774` on the trigger. If it never does, BE13's channel forbid has no teeth on that world, and the `move 8516` forbids carry BE13. Say which it was.
- **Point 22.** Waves 1 and 2 should go for Belnistrasz when One stands at point 22. If they idle, BE12/BE13 have nothing to read.
- **BE16.** Plaguemaw should go for Belnistrasz on C++. If the C++ run shows `attack start by 7356 on player`, the clause is wrong.
- **Off the map.** With no player on the map, the C++ may freeze him: his cell is inactive and he does not walk. `move 8516` is therefore read after the return, in a 20 s window. The return `.go xyz ... 129` must land in the same bound instance. The map is empty for about 10-15 s, under i2/i3's 20 s unload delay; an unload reads red through `npcFlags: 0.`.
- **Not yet run:** AM8 (rooted move), RS4 at 50 %, and `.gobject info` "Not spawned" on all four fires. They stay as in section 7.
- **Instances.** 12 new instances over the 11 cards: at most 5 an hour per account, so the lab spaces them.
- **Rows runs.** rfd-rows must be applied first, plus a world restart. Until then BE13, BE16, G6, HS2, BE31 and BE34 are red on i3/w1, and that is a package state, not a card defect.

### 9.2 Round 1 (fork 9a7fef5a9)

the lab ran the 11 cards on all five worlds (C++ on i1, i2 and w2; rows on i3 and w1, rfd-rows applied): batches i1-20261101-174006,
i2-20261101-174006, i3-20261101-174004, w1-20261101-173941 and w2-20261101-173941. Run ids below are the card runs (`<card>-<time>`).
Every red is a card cause; no rows defect (no red rows twin beside a green C++ twin) and no C++ or core issue. Green on every world
that ran them: rfd-faltheress, rfd-plaguemaw, rfd-mordresh, rfd-glutton, rfd-ragglesnout, rfd-reload. Not run, the slot was busy
("refused", not a red): rfd-faltheress on i3, w1, w2; rfd-henry, rfd-plaguemaw on w1, w2; rfd-glutton on w1; rfd-mordresh on w2;
rfd-reload has no run on i1, w1, w2.

| Card, clause | Runs | Cause | Class | Fix in `rfd_cards.py` |
|---|---|---|---|---|
| rfd-gong G7, G8 red; Ring 2 aborted ("no service on gameobject 32045") | 174907 (i1), 174859 (i2), 174119 (i3), 173944-vm10_12 (w1), 173943-vm10_14 (w2) | The count reached 5 (i1: 6). The four B Fiends died to the Gong; the four A Fiends wander back to summon point A (G6, green everywhere), 45-50 yd away, so `pick_alive` kept a corpse at 32 yd and the `.damage` hit nothing; the Gong stayed locked, the Ring 2 use found no service | card | Kills by position: One hops 7 yd from point B (f1-f4), then point A (f5-f7, f8), each kill waited for on `hp- 7349 0/`; the Reavers die while they still fight One, each waited for on `hp- 7351 0/` |
| rfd-belnistrasz BE9 red, Ritual aborted (`seen 8611` wait) | 174852 (i1), 174843 (i2), 173943-vm10_11 (w1) | Wave 1 was left on him 6-8 s (1328 to 88 HP on i1); wave 2 killed him at w2+1; no wave 3, so the wait aborted; the +61 s yell never came | card | Each wave waits on `seen 8611`, then on its first `hp- 8516`, and dies 1.5 s later (the kneel shot in between); the reads at `rit` come first |
| rfd-belnistrasz BE26 (Frost Nova 11831 at about 6 s) | 174852 (i1), 173943-vm10_11 (w1) | The nova's 6 s attempt fell inside a Fireball cast; the C++ `DoCastSpellIfCan` resets the timer anyway (esc:247-263), the rows list (851604) the same: the next try is 10-15 s on | card | Window 45 s; the boar is held at 5000 HP (`.modify hp`) and One waits 36 s before the kill |
| rfd-belnistrasz BE19 (`qlog done=1`) | 174116 (i3), 173943-vm10_13 (w2) | The read came at fin+2.6; the +244 s credit landed at fin+3, `[COMPLETE]` at fin+4 | card | An `until` on `trtq() == 'qlog done=1'` (10 s) before `qc` |
| rfd-belnistrasz BE14 (eyes) | all five | Eyes only: the kneel shot is the owner’s look; on i1, i2 and w1 he was being hit then | card (timing) | The shot comes right after the first hit of wave 1 |
| rfd-belnistrasz-fail BE29, BE31, BE34 | 175015 (i1), 174914 (i2), 174122 (i3), 174212-vm10_12 (w1), 174212-vm10_14 (w2) | Only the start area was swept: on every world he walked into the pack at 2550-2565 745-750 (7328, 7329, 7337 and pet 8477) and died at about 15 s (Abandon: `hp- 8516 0/` at ab+15-18 on i2, i3, w1, w2). The reads used `TargetByName`, which takes a corpse, so `bel=found` was his corpse; at `far` One landed at the unswept Gong spot in combat; the Abandon read came at ab+16, past its ab+14 window. BE34's reds (no move, npcFlags 2 on i3 and w1) follow from his death | card | `fail_sweep`: instance 1 sweeps SWEEP_PTS 0-1 and the far spot, instance 2 SWEEP_PTS 0-4; a corpse-safe `BEL_READ` (`bel=dead`) on all Belnistrasz reads; a premise `bel=found` before `far`; the Abandon read at about ab+7 (mark `abr`, window 3), One follows on through the move window. Timeout 540 to 660 |
| rfd-henry HS3/HS4, HS7 | 175533 (i1), 175555 (i2), 174635 (i3), 180130-vm10_13 (w2) | The `trtread` reply lands at or after the caller's next mark (`c`, `a`), which comes right after the call | card | `w(1)` after the read in `henry_visit` |
| rfd-amnennar AM3, AM4 | 175025 (i2), 174125 (i3), 174610-vm10_12 (w1), 174610-vm10_14 (w2) | `p` is about 1.5 s after his `attack start by 7358 on player`; the first nova came at aggro +15.6 to +20.9 s (window 18 s from `p`), the first Wrath at +7.6 to +20.9 s (window p+7..p+11) | card | Both read from his attack start (anchor): nova within 28 s, Wrath within 24 s plus a forbid on Wrath in the first 6 s (the 8 s first cast) |
| rfd-amnennar AM6 (the emote) | 175239 (i1), 174610-vm10_12 (w1) | He had moved over 25 yd away (the move away after a nova) at `b62`: the monster emote did not reach One, the yell did | card | `.go creature 87209` beside him before the 62 % step |
| rfd-amnennar AM8 | 175239 (i1), 175025 (i2), 174610-vm10_14 (w2) | Every Wrath is followed about 0.6 s later by `move 7358 run` (a chase), before any nova too, so a move after a nova proves nothing; the real move away (paths of 49-59 points over 22-25 s, 2.5-7.5 s after a nova) shows on i1, i2 and w1 but no wire line tells it from the chase | card (not readable) | AM8 to U, no clause; the card title is AM1-AM7, AM10 |

**The 9.1 first-run notes, answered from the wires:**
- **The channel on the wire.** It shows: `aura+ 8662 12774` at rit+1 on i3 (rows) and w2 (C++), `aura- 8662 12774` at fin+3 on both, so BE13's forbid has teeth. On i1 the `aura-` came at his death.
- **Point 22.** Waves 1 and 2 went for him with One at point 22 (`target 73xx -> 8516`); left on him, they killed him on i1, i2 and w1.
- **BE16.** Plaguemaw idles with no attack start on both i3 and w2: green, as rfd-rows D3 says.
- **Off the map.** Not judged: he was dead before the step on every world (see the rfd-belnistrasz-fail row).
- **Not yet run.** AM8 is U now (above). RS4 and the four "Not spawned" fires: green where the cards got that far (RS4 on all ragglesnout runs; the fires on i3 and w2, the escort's finish).
- **Rows runs.** rfd-rows was applied: no i3/w1 red is a package state.

**Reruns:** rfd-gong, rfd-belnistrasz, rfd-belnistrasz-fail, rfd-amnennar, rfd-henry on all five worlds, plus the cards that never ran
(above). The escort and the fail card make 3 instances per world: at most 5 new instances an hour per account.

### 9.3 Round 2 (fork 289b457d1)

the lab ran fork 289b457d1: C++ on i1, i2, w2; rows on i3, w1 (runs i1-20261101-182540, i2-20261101-182540, i3-20261101-182514,
w1-20261101-182454, w2-20261101-182454; rfd-amnennar on w1/w2 again in w1-20261101-184739, w2-20261101-184739). Green everywhere:
rfd-gong, rfd-henry; rfd-amnennar on i1, i2, i3, w1. Every red below is a card cause: no rows defect (C++ and rows fail BE29 the same
way; no red rows twin beside a green C++ twin), no module defect. A core note, harmless: `npc_escortAI::ResetEscort` calls
`NearTeleportTo(fRetX, fRetY, fRetX, o)` (ScriptedEscortAI.cpp, X passed as Z); `DisappearAndDie` follows at once, so nothing shows.
The rejudge column is the fixed card judged offline on the recorded logs (`rejudge_the_swings_of_recorded_runs`, `TRT_REJUDGE_CARD`):
a fix that changes what the card does (a hop, a GM command, a new mark) cannot show on a recording, so those clauses stay red or
cannot judge there; the column says which.

| Card, clause | Runs | Cause | Fix in `rfd_cards.py` | Offline rejudge (fixed card) |
|---|---|---|---|---|
| rfd-belnistrasz-fail BE29 (`qlog failed=1`, `bel=nil`) | 182913 (i1), 183608 (i2), 182628 (i3), 182455 (w1), 182456 (w2) | The premise was wrong, not the escort: the far spot (the Gong, 2552 857) is 140 yd from his spawn, but at `far` he stood at about 2552.6 758.0 on all five worlds, 99 yd from it, and walked toward it (his next points 84.5 and 65.7 yd from it). The 100 yd check (C++ `IsPlayerOrGroupDeadOrAway` every 5 s out of combat, `IsWithinDistInMap`; rows condition 230126, ESCORT 100 yd) never fired on either mode, so the quest stayed taken and he walked on. In round 1 he was 105-109 yd away, but in the pack's combat (9.2) | The far spot is the entrance landing (2593.7 1111.2 51.0), 320-365 yd from every point of his path, swept with the path first | Round 2, all five: premises green (he walks, `bel=found` at `bf`), BE29 both red (the recorded hop is the old spot). Round 1 (175009 i1, 174907 i2, 174120 i3, 174211 w1, 174211 w2): Far cannot judge (`bel=found` unjudged: he died in the pack, 9.2) |
| rfd-belnistrasz-fail, Abandon aborted ("creature 87171 not streamed within 5 s") | 182455 (w1), 182456 (w2) | `transfer aborted (reason 3)` on the hop into the second instance (trt.log 17:27:29 on w2): TRANSFER_ABORT_TOO_MANY_INSTANCES. The PC worlds have one account, which had entered over 5 instances that hour (round 1 and round 2 cards); the Far step's sweep left One a non-GM (`.gm off`), and `Player::CheckInstanceCount` passes GMs only | `.gm on` before the second instance's out-unbind-hop (the Abandon sweep turns it off again) | w1, w2: Abandon cannot judge (premise `seen 8516 hp` red: no entry), Off the map not reached. i1, i2, i3: Abandon and Off the map green (BE31, BE34 on C++ and rows); round 1's BE31/BE34 reds are 9.2's (his death in the pack) |
| rfd-belnistrasz BE26 (Frost Nova 11831) | 183603 (i2) | Two causes. The `pick` of the boar ran 0.06 s before the summon streamed, so `.modify hp 5000` hit another boar 172.8 yd away. And a nova try inside a Fireball's 3 s cast fails (`CAST_FAIL_IS_CASTING`) while its 10-15 s timer is reset anyway (esc:250-264; rows 851604 the same); after 5-6 Fireballs he is short of mana for either. Over the 10 recorded escort runs the first try (6 s) cast 5 times, the second 2 of 3 | `wait_for` `seen 7333` after `bo`, then `pick_alive`. At his first Fireball (mark `mn`) `.modify mana 80 80`: under Fireball 9053's 90, over Frost Nova 11831's 75; `Spell::cast` checks the power again at the cast's end, so the Fireball in cast fails and none starts, and the nova's first try casts. `.modify mana 1097` after the nova; window mn..mn+26 | All 10: the boar premise and BE26's Fireball green; the nova clause cannot judge (the mark `mn` is new) |
| rfd-belnistrasz BE18 (cannot judge) | 182455 (w2) | The Ritual step owns `rit`; its hold ran to om+60 (18:34:36.883, rit+241.30) and the yell came at 18:34:36.899 (rit+241.3, on time): BE18's window rit+238..rit+248 was cut at the step's end | The finish `wait_for`, the mark `fin` and the cheer shot end the Ritual step now, with BE18 and both BE21 clauses: its hold covers rit+248 and fin+6. Finish keeps BE19, BE22, BE24 | BE18 green on 182908 (i1), 183603 (i2), 174114 and 182626 (i3), 182455 (w1), 173942 (w2); 182455 (w2) still cannot judge (the recorded step ends where it ended); BE21 cannot judge on all 10 (`fin` lies past the recorded Ritual end) |
| rfd-amnennar, the kill premise (cannot judge) | 184740 (w2) | Not a one-off: Amnennar's Wrath 13009 is a knock-back (effect 98); at 18:49:22.6 it threw One off, a fall for 719 at 18:49:24.6, 62.8 yd from him at the kill. The Smite landed (combat log 18:49:24.775: 17000 Holy, "You have slain Amnennar the Coldbringer!"), but the wire got only `attack stop by 7358`, no `hp- 7358 0/` | `.go creature 87209` and `pick_alive` right before the kill | Green on 183457 (i1), 183619 (i2), 182635 (i3), 184740 (w1); 184740 (w2) still cannot judge (no hop on the recording) |

**Reruns:** rfd-belnistrasz-fail, rfd-belnistrasz and rfd-amnennar on all five worlds (each card was changed). The fail card enters its
second instance as a GM; the escort and the fail card's first instance still count against the account's 5 an hour.

### 9.4 Round 3 (fork de9b8f437)

the lab ran fork de9b8f437 (i1-20261101-192923, i2-20261101-192923, i3-20261101-192921, w1-20261101-192859, w2-20261101-192858): green
rfd-belnistrasz-fail, rfd-amnennar, rfd-gong, rfd-henry; rfd-belnistrasz red at BE26's nova on all five (C++ and rows alike), so no
rows defect. The cause is round 2's fix, a card cause: the costs it used were the template's, not the cast's.

| Card, clause | Runs | Cause | Fix in `rfd_cards.py` | Offline rejudge (fixed card) |
|---|---|---|---|---|
| rfd-belnistrasz BE26 (Frost Nova 11831, `wait_for` aborts the step) | 193059 (i1), 193049 (i2), 193032 (i3), 192900 (w1), 192900 (w2) | Fireball 9053 (90) and Frost Nova 11831 (75) are spell level 20 with `SPELL_ATTR_LEVEL_DAMAGE_CALCULATION`; `Spell::CalculatePowerCost` divides the cost by `1.117*20/36 - 0.1327` for his level 36 (Spell.cpp:7227-7228): Fireball 184, nova 153. The C++ (`CreatureAI::CanCastSpell`, CreatureAI.cpp:68, from `DoCastSpellIfCan`, esc:250-264) and the rows (851604, command 15 to `Creature::TryToCast`, then `Spell::CheckCast` -> `CheckPower`, Spell.cpp:6020) read that cost, so at `.modify mana 80 80` neither could cast: after `mn` no Fireball and no nova on all five. The 10 earlier runs fit it: at most 5 Fireballs and a nova (1073 of his 1097) or 6 Fireballs with a regen gap (i2 183603), never the 12 that 90 a Fireball would allow | `.modify mana 170 170` (`BEL_MANA`, 153..183): no Fireball can start (the in-combat regen stops at the max), the one in its cast fails at its end, the nova's next try casts | Round 3, all five: the boar premise and the Fireball green; the nova clause stays red (the recording plays the old 80: the fix is a GM setup, not a reading). Rounds 1-2 (10 runs): the nova clause cannot judge (no `mn` on those recordings) |

**Reruns:** rfd-belnistrasz on all five worlds (i1, i2, w2 C++; i3, w1 rows). No other card changed.

## Mechanic count

108 rows (BE34 added, BE20 to U in 9.1, AM8 to U in 9.2): M 79 (72 read by a card; T1-T6 and X1 are trash and areatrigger rows with no card,
section 1.12; BE18 also has an E part, its cheer), E 2 (G14, BE14), U 27 (G15-G17, TK4, BE17, BE20, BE23, BE25, BE28, BE30, BE32, BE33,
PM2, PM3, LF1, LF3, MO5, AM8, AM9, AM11, GL4, RS5, T7, T8, X2-X4). 11 cards (rfd-gong, rfd-reload, rfd-belnistrasz, rfd-belnistrasz-fail, rfd-henry, rfd-faltheress,
rfd-plaguemaw, rfd-mordresh, rfd-amnennar, rfd-glutton, rfd-ragglesnout); the 5 old cards (a35, a35i3, a43, a43c, ar12) removed, none
kept. D1-D14: D1-D4, D8, D11 and D14 fixed in the wip rfd-rows (GO, D12 recheck at trt ed9ff938; not applied); D9 not expressible;
D5-D7, D10, D12, D13 known differences with no failing read.
