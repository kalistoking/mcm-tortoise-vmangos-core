# Gnomeregan (map 90): the audit sheet

Opus 5.5, 2026-11-02 (board GN1 box 1, EPIC10.10). Same structure as `test-cases/Maraudon/SHEET.md`.
The sheet behind `gn_cards.py` (section 5.1 is its spec). Row ids (EM4, KN9, TP13 ...) are cited in the quotes of the generated cards;
D-numbers are the parity differences of section 1.16. It covers the whole dungeon: every boss (Mekgineer Thermaplugg, Grubbis and Chomper,
Viscous Fallout, Electrocutioner 6000, Crowd Pummeler 9-60, the rare Dark Iron Ambassador), every instance event (Blastmaster Emi
Shortfuse's trogg defence and its failure, Kernobee's walk "A Fine Mess" with its fuse, its timer and its death, the gnome faces and their
buttons, the state after a load), every scripted NPC (Emi, Kernobee and the Alarm-a-bomb 2600, the Walking Bombs, the Mobile Alert
System), every scripted object (the four Matrix Punchographs, the six face buttons, the cave-ins and the Explosive Charges, the Final
Chamber door, the Alpha Channel Valve and the Reserve Pump Lever of mod-miscellaneous) and every areatrigger on map 90.

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (the port notes in the maintainer
repo; answers to the port notes). Sources:

- **C++** = `modules/mod-gnomeregan/src/` (this worktree, tc/gn-cards at b5cb5299c): `gn` = `gnomeregan.cpp` (Emi, an `npc_escortAI`;
  Kernobee, a `FollowerAI`), `tp` = `boss_thermaplugg.cpp` (the boss, the Activate Bomb dummy, the face buttons), `inst` =
  `instance_gnomeregan.cpp` (slots 0 and 1, the cave-ins, the charges, the faces, the door, `Load`), `pg` = `gnomeregan_punchograph.cpp`,
  `h` = `gnomeregan.h`. Entry point `mod_gnomeregan_loader.cpp:23-26` calls four `AddSC_*`; six names are registered:
  `npc_blastmaster_emi_shortfuse` (`gn:855`, with `GossipHello` / `GossipSelect`), `npc_kernobee` (`gn:862`, with `QuestAccept`),
  `boss_thermaplugg` (`tp:284`, with the dummy effect of 11511 / 11795), `go_gnomeface_button` (`tp:290`, `GOHello`),
  `matrix_punchograph` (`pg:84`, `GOHello` / `GOSelect`), `instance_gnomeregan` (`inst:322`). `selectAI` asks the script by name first: on a
  C++ world no EventAI row of a scripted creature runs.
- **rows** = d6 e2eb44b78 (fork/trt/d6-dynamic-windows), `sql/d6/gnomeregan_as_rows.sql` (691 lines, cited `rows:<line>`, trt generator
  `scripts/tier2/gnomeregan.py`) with `gnomeregan_restore.sql` (159 lines). Its header (`rows:17-58`, points (1)-(23)) lists what the
  rows say differently; section 1.16 maps them to D-numbers. On a rows world map 90 keeps `script_name` `instance_gnomeregan`, finds no
  script and runs `GenericInstanceData` with the typed slots (90,0,'Grubbis') and (90,1,'Thermaplugg') (`rows:684-690`): every slot is
  stored as written and saved (B221). Every rows script is gated by 230121 (the C++ not loaded) or by a map event that only a rows start
  opens.
- **Core**: `src/game/AI/ScriptedEscortAI.cpp` (Emi's escort base: the lost-player check `:306-325` calls `JustDied` and `ResetEscort`;
  `ResetEscort` `:332-343`), `FollowerAI` (Kernobee's base: `JustDied` fails the quest), `CreatureGroups.h:29-32` (group flags).
- **Other module, the same on both worlds**: `modules/mod-miscellaneous/src/random_scripts_3.cpp:6256-6335` (the Alpha Channel Valve
  2020017 and the Reserve Pump Lever 2020018, quest 40856), registered at `:8370-8379`.
- **Same on both sides**: core `sql/base/tw_world_*.sql` plus `sql/database_updates/world` (cited `base:<table> <id>`): `creature`,
  `creature_template`, `creature_ai_events` / `_scripts`, `creature_spells`, `creature_groups`, `creature_movement_template` (7361, 6215),
  `pool_*` (9001, 9002), `gameobject`, `gameobject_template`, `areatrigger_*`, `broadcast_text`, `gossip_*`, `conditions`,
  `quest_template`, `map_template` 90 (`script_name` `instance_gnomeregan`, 20260511211643:4593). The updates were not overlaid row by
  row: the values a card leans on are section 6 SELECTs.
- **Old cards** = `Gnomeregan/{Emi-Shortfuse/b306e,b306ec,b306ef,b306efc; Kernobee/b306k,b306kc,b306kf,b306kfc,b306kt,b306ktc;
  Thermaplugg/b306t,b306tc,b306te,b306tec,b306tp,b306tpc; _dungeon/ar07; _events/a13,a13i3,b231}` (all 20 read; section 2; b231 removed 2026-11-02, section 2).

World convention: ONE card per mechanic, the same file run twice by the lab, on a C++ world (mod-gnomeregan loaded) and on a
rows world (the module not loaded, the as_rows applied). The world picks the mode; the card neither cleans nor switches it: no
`module load/unload` line, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` twin. The C++ is the reference: both runs expect
the C++ behaviour; a red rows run beside a green C++ run is a rows defect (section 8.4), never worked around in a card. A premise failure
is "nelze posoudit", not red.

**World proof.** The module owns these AI classes: `npc_blastmaster_emi_shortfuseAI` (7998, an `npc_escortAI`), `npc_kernobeeAI` (7850,
a `FollowerAI`), `boss_thermapluggAI` (7800). On a rows world all three answer `CreatureEventAI` (`rows:60-62`; 7998 also gets gossip
menu 799800). A card that reads one of them carries a GM `.npc aiinfo` at that unit and a premise that accepts either line,
`<C++ class>|CreatureEventAI`. The cards whose mechanic has no AI class of its own (the punchographs, the load) take the proof at Emi
(guid 30136, a fixed spawn) by a SETUP hop. The module is one switch.

**Slots a card may read.** The C++ `GetData` (`inst:253-264`) answers 0 (Grubbis, Emi's event) and 1 (Thermaplugg) and returns 0 for
everything else; the rows world's generic store answers every slot. Only slots 0 and 1 are read; both worlds store 0 / 1 / 2 / 3 there the
same way (NOT_STARTED, IN_PROGRESS, FAIL, DONE).

Classes: **M** measurable (wire / chat / trt.log / Lua / GM read, a value a clause can hold), **E** eyes (a shot a person judges),
**U** unobservable (the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or
"none" and why.

## 1. Inventory

### 1.1 Units (map 90)

| Unit | Entry | Spawn guid | Position | HP | AI |
|---|---|---|---|---|---|
| Blastmaster Emi Shortfuse | 7998 | 30136 | -514.9 -138.5 -152.4 | 923 | C++ `npc_blastmaster_emi_shortfuse`; rows events 799801-799803, 799811-799818 (`rows:174-184`), gossip 799800; faction 35, npc flags 1 |
| Grubbis | 7361 | summoned by Emi (pack 7, -476.4 -108.2) | the north cave-in | | base `generic_spell_ai`; base `creature_movement_template` 7361 (3 points) |
| Chomper | 6215 | summoned with Grubbis | | | base `generic_spell_ai`; `creature_movement_template` 6215 (4 points) |
| Caverndeep Ambusher | 6207 | 5 base spawns; Emi's packs 1-6 | | | base EventAI |
| Caverndeep Burrower | 6206 | 22 base spawns; Emi's pack 5 | | | base EventAI |
| Kernobee | 7850 | pool 9002 (max 1): 30135 (-639.9 71.6 -183.2), 1246212-1246218 | one of eight spots | 985 | C++ `npc_kernobee` (`FollowerAI`); rows 785001-785006 (`rows:185-190`); faction 35, npc flags 2, unit flags 768 |
| Alarm-a-bomb 2600 | 7897 | 30134 | -573.6 126.1 -202.1 (a 6-point path) | | no script of its own; the C++ instance stores its guid (`inst:52-53`); rows address it by guid 30134 |
| Mekgineer Thermaplugg | 7800 | 30139 | -531.3 670.2 -325.2 | 19063 | C++ `boss_thermaplugg`; rows 780007-780021 (`rows:191-205`); base 780001-780006 dormant (no `ai_name`), removed by the rows (`rows:158-169`) |
| Walking Bomb | 7915 | summoned by Thermaplugg | between him and a lit face | 95 | base EventAI 791501 (11504 within 5 yd), 791502 (no melee) |
| Mekgineer Trigger | 13876 | 30138 | -617.4 715.5 -327.0 | 42 | none; level 1, unit flags 33555200 (not selectable) |
| Viscous Fallout | 7079 | 30137 | -430.2 42.5 -208.7 (path) | 8099 | no `ai_name`; list 70790 (21687 Toxic Volley 5-8 s, 11-14 s) |
| Electrocutioner 6000 | 6235 | 30133 | -552.0 502.9 -216.7 | 9716 | base EventAI 623501 (aggro yell, broadcast 6177), 623502 (Megavolt 11082 in 0-30 yd, 14.5-27.4 s); list 62350 (15605 15-26 s / 10-27 s, 11085 17-33 s / 17-38 s) |
| Crowd Pummeler 9-60 | 6229 | 30121 | -890.9 360.9 -272.6 | 13716 | list 62290 (5568 9-22 s, 8374 victim 11-13 s, 10887 9-17 s then 17-34 s); migration 20261204135142 removed EventAI 622901 |
| Dark Iron Ambassador | 6228 | 590004 (pool 9001: 30 %, Dark Iron Agent 30132 70 %) | -718.1 565.2 -289.1 (path) | 5734 | base EventAI 622802 (Frost Armor 12544 at spawn), 622801 (Summon Burning Servant 10870 at aggro); list 62280 (184 Fire Shield self 1 s / 60-65 s, 9053 Fireball 1-2 s / 2 s) |
| Mobile Alert System | 7849 | 3 spawns (30141, 30143, 30144) | | 83 | base EventAI 784901-784906 (yell broadcast 4142 at 0, 2.4 and 4.8 s, a sound, Flare 1543 at 4.8 s, two 6233 at 6.8 s, flees at 7 s: "attempts to run away in fear!", broadcast 1150) |
| Mechanized Sentry | 6233 | 29 spawns; the alert's summons | | | `generic_spell_ai` |
| Peacekeeper Security Suit | 6230 | 4 | | 3018 | base EventAI 623001 (Net 6533 in 0-20 yd); list 62300 (10730) |
| Tink Sprocketwhistle | 9676 | 30229 | -559.5 195.8 -193.6 | 664 | base EventAI 967601 (flees at 15 %); gossip 2464, npc flags 5, faction 875 |
| holdout gnomes | 6391, 6392, 6407 | 7, 4, 3 | | | faction 23; lists 63910 (12555), 64070 (8858, 6660) |
| trash | 6206, 6207, 6211, 6212, 6218-6220, 6222-6227, 6232-6234, 6329, 7603 | many | | | base EventAI and spell lists (1.15 T1) |

Techbot 6231 stands only on map 0 (guid 10996), outside: not a Gnomeregan unit.

### 1.2 Objects and areatriggers

| What | Entry | Guid / position | Script |
|---|---|---|---|
| The Final Chamber (door) | 142207 | 6910 at -618.6 691.1 -327.0, state 1, type 0, flags 32 | C++ `inst:74-75`, `:185-216`; rows `rows:234-276` (SET_GO_STATE + the lock flag) |
| Gnome faces 01-06 | 142211, 142210, 142209, 142208, 142213, 142212 | 9593, 9265, 11994, 6388, 6755, 28327 (type 1) | C++ `inst:78-95`, `:286-311` (face index 0-5); rows by guid (`rows:426-434`) |
| Face buttons 1-6 | 142214-142219 | 6582, 6726, 6748, 11977, 14140, 15766 (6582 at -551.6 706.1 -325.7) | C++ `go_gnomeface_button` (`tp:247-277`); rows `gameobject_scripts` 6582-15766 (`rows:450-460`, condition 230000) |
| Cave In (north) | 146085 | 6447 at -505.1 -94.0 -147.8, state 1 | C++ `inst:65-66`, `gn:263-270`, `:537-553`; rows 799845 / 799849 |
| Cave In (south) | 146086 | 17633 at -541.6 -105.4 -151.8, state 1 | C++ `inst:68-69`, `gn:251-258`, `:428-437`; rows 799842 / 799845 |
| Explosive Charge | 144065 | 3997157-3997160 (spawntime -86400) | C++ sorted at the start (`inst:108-140`), respawned one by one (`inst:153-184`); rows fixed guids: 1 = 3997159, 2 = 3997160 (south), 3 = 3997157, 4 = 3997158 (north) |
| Matrix Punchograph 3005-A | 142345 | 32374, 32375 on map 0 (outside, about -4946 719) | C++ `matrix_punchograph` (`pg:15-22`); rows menu 1423450 (`rows:492-501`) |
| Matrix Punchograph 3005-B | 142475 | 29116, 28934, 28683, 28487 | `pg:23-30`; rows menu 1424750 |
| Matrix Punchograph 3005-C | 142476 | 31904, 30560, 29513, 29196 | `pg:31-38`; rows menu 1424760 |
| Matrix Punchograph 3005-D | 142696 | 32381, 32380, 32379 | `pg:39-50`, `:58-63`; rows menu 1426960 (three options) |
| Red Rocket | 103820 | no base spawn on map 90 | C++ `inst:62-63` (respawned at slot 0 DONE, `inst:146-150`): an empty list |
| Thermaplugg's Safe | 142477 | 32387 (lock 479) | base |
| The Sparklematic 5200 | 142487, 175084, 175085 | 32384-32386 | base quest givers |
| Workshop Door | 90858 | 12003 | base |
| Vator2 (elevator) | 85556 | 14139 | base |
| Mechanical Mailbox | 144112 | 16565 and 38975 at the same spot | base (a duplicate spawn, 1.15 T11) |
| Alpha Channel Valve | 2020017 | 5015102 at -821.0 365.2 -315.9 | mod-miscellaneous `random_scripts_3.cpp:6256-6295` |
| Reserve Pump Lever | 2020018 | 5015104 at -688.5 393.6 -273.1 | mod-miscellaneous `random_scripts_3.cpp:6297-6335` |
| Schematic: High Energy Regulator | 2020020 | 5015108 | base |
| Artificial Extrapolator, chests, crates | | 47 extrapolators and others | base loot |
| areatrigger 322 (Exit) | | map 90 at -312.2 -4.6 -148.7, r 14 | out to map 0 -5162.57 927.841 257.177 |
| areatrigger 324 (Entrance) | | map 0 | in to map 90 -329.098 -3.207 -152.851 (level 15); the C++ names it `TRIGGER_GNOME_EXIT` (`gn:617`) and never uses it |
| areatrigger 523 (Back Entrance) | | map 0 | in to map 90 -733.6 1.9 -249.1 |
| areatrigger 525 (Back Exit) | | map 90 at -717.9 1.4 -241.3, r 12 | out to map 0 -4858.97 770.2 241.8 |
| areatrigger 1105 | | map 90 at -377.1 44.05 -156.5, r 15 | no teleport, no quest relation found (section 6 point 9); it lies 14 yd from Kernobee's exit spot |

### 1.3 The way in and the outside point

`OUTSIDE = ".go xyz -5162.6 927.8 257.2 0"` (322's exit target, Dun Morogh), `UNBIND = ".instance unbind 90"`,
`ENTRANCE = ".go xyz -329.1 -3.2 -152.9 90"` (324's target, 2 yd from Kernobee's end spot). A setup hop `.go creature <guid>` to a unit's
spot is marked `# SETUP` (the old cards' form: the way through the tunnels is not what any card tests). The hop to Thermaplugg passes the
Workshop Door 12003 and the Vator2 lift: section 6 point 4 asks the door's rest state; the old b306t / b306tc took the same hop. A load
(gn-reload) walks out through 322 and back in through 324.

## 1.4 Blastmaster Emi Shortfuse's trogg defence (7998), "EM"

C++ (`gn`, an `npc_escortAI`): `GossipHello` (`gn:579-590`) offers "I am ready to begin." while slot 0 is NOT_STARTED or FAIL and sends
nothing otherwise; `GossipSelect` (`gn:592-606`) calls `StartEvent` (`gn:235-241`: slot 0 = IN_PROGRESS, phase 1). The phases run out of
combat only (`gn:320-321`: "the phases are handled OOC"). Phase 1 (`gn:327-333`) says SAY_START, makes her faction 113 until her respawn,
npc flags 0; phase 2 INTRO_1; phase 3 `Start` (walk, `gn:338-341`). WP4 INTRO_2 (`gn:279-281`, `:343-346`); WP9 INTRO_3, INTRO_4, faces
the south cave-in, LOOK_1, HEAR_1, pack 1 (`gn:282-284`, `:348-375`); WaypointStart 10 opens the south cave-in (`gn:251-258`); WP11 the
use-standing emote and +15 s pack 2 with charge 1 (`gn:285-288`, `:377-390`); WaypointStart 12 CHARGE_1 (`gn:260-262`); WP13 +10 s pack 3
with charge 2 (`gn:289-292`, `:395-405`), +11 s CHARGE_2 (`gn:409-415`); WP15 paused, BLOW_1_10, +5 BLOW_1_5, +10 BLOW_1, +11 12159
(Explosion South), +11.5 the south cave-in shut and the charges used, cheer, FINISH_1, LOOK_2, HEAR_2 (`gn:293-302`, `:416-461`);
WaypointStart 16 CHARGE_3 and the north cave-in opened, pack 4 (`gn:263-270`, `:462-467`); WP16 +15 pack 5 with charge 3; WP17 +10 pack 6
with charge 4; WP18's start CHARGE_4 (`gn:303-310`, `:468-500`); WP19 paused for good, BLOW_2_10, +5 BLOW_2_5, +6 pack 7 (Grubbis and
Chomper) (`gn:311-314`, `:502-519`). Grubbis's death sets slot 0 = DONE (`gn:170-179`); then cheer, BLOW_SOON, BLOW_2, point, 12158
(Explosion North), the north cave-in shut and the charges used, 11542 (Fireworks) and FINISH_2 (`gn:520-560`). She refuses
`MoveInLineOfSight` and `AttackStart` in phases 11, 13, 26 and 28 (`gn:181-202`: from pack 1 to WP13 + 10 s, from pack 4 to WP17 + 10 s).
The summons (`gn:50-97`, `:132-168`): packs walk to a point 2 yd from their cave-in; Grubbis says SAY_GRUBBIS_SPAWN; Chomper joins
Grubbis's group at 3 yd.

Rows: gossip menu 799800 (`rows:553-562`) with the option under 10901348 (230121 and slot 0 = 0 or 2); `gossip_scripts` 799800
(`rows:470-473`: slot 0 = 1, map event 799860 for 2 h failing on her or her group, the starter and the group joined, 799840); 799840
(`rows:283-288`: the line, faction 113, npc flags 0, walk, +6 INTRO_1, +9 the escort with a 3 s start delay); the path
`creature_movement_template` 7998 points 1-19 (`rows:564-676`, waits WP4 5 s, WP9 27 s, WP11 30 s, WP13 25 s, WP15 42.5 s, WP16 30 s,
WP17 23 s, WP19 one day); the waypoint events 799811-799818 (`rows:174-181`, `:211-218`) start 799841-799848 (`rows:289-370`); the pack
helpers 799853 / 799854 (walk 2 yd from the cave-in), 799855 (Grubbis's line), 799856 (Chomper joins at 3 yd) (`rows:371-375`); 799803
Grubbis dead (`rows:184`, `:221`) starts 799849 (`rows:376-388`); 799802 the aggro line (`rows:183`, `:220`). The waits hold while she
has a victim ('G28', `rows:13-14`). Update 20261117110000 (gn-rows-5): each stop's wait is a held EventAI timer of hers (799820 the
first move, 799821-799826 the departures from WP4, 9, 11, 13, 16, 17; flags 0x880, held in a fight and on the walk back), armed by
SET_EVENT_TIMER from 799840 and the arrival scripts at the C++'s wait + 1 ms; the passive stretches' steps (packs 2, 3, 5, 6 and their
lines) are MAP_TIMER scripts 799876-799879 at 15000 / 10000 / 15000 / 10000 ms; the clocks 799870-799875 are gone. The card's anchored
windows read the C++ gaps from the C++ gap - 0.5 s to + 1 s. Cites marked 8bb8a7b11 are that commit's lines; rows cites by id are the
line of update 20261117110000 (the `rows:` line numbers are the older line's). Marks: `f0` npc flags at rest, `g1` the menu, `s1` the start, `r1` the flags read, `cs0` / `cs1` the
south cave-in, `p1`-`p6` the packs, `ch1` CHARGE_1, `p3` pack 3, `h3` the hold, `b1` BLOW_1, `cs2` / `cs3`, `cn0` / `cn1` the north
cave-in, `ch4` CHARGE_4, `g3` Grubbis, `gd` Grubbis dead, `cn2`, `fw` the fireworks, `r2`.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| EM1 | at rest npc flags 1 and the menu "I am ready to begin." with slot 0 = 0 | `gn:579-590` | `rows:553-562`, 10901348 | `.npc info` premise `npcFlags: 1.` (f0); `.debug instancedata 0` premise `Instance data 0 = 0`; `gossip_read` E `opts=1` (g1) | M | = | gn-emi-escort |
| EM2 | the start: "With your help, I can evaluate these tunnels." and slot 0 = 1 | `gn:235-241`, `:327-328` | `rows:470-473`, `:283` | E the line in s1..s1+4; `.debug instancedata 0` at s1+3: E `Instance data 0 = 1` | M | = | gn-emi-escort, gn-emi-fail |
| EM3 | npc flags 1 -> 0 while she works | `gn:330` | `rows:285` | `.npc info` at s1+3 (r1): E `npcFlags: 0.` | M | = | gn-emi-escort |
| EM4 | faction 113 while she works (back at her respawn) | `gn:329` `SetFactionTemporary` | `rows:284` | `.npc info` at r1: E `Faction Template: 113.` (b306e read it on rows only) | M | = | gn-emi-escort |
| EM5 | INTRO_1 "Let's see if we can find out where these Troggs are coming from" | 8bb8a7b11 `gn:331-340` (SAY_START, 5000 ms) | 799840 d1 -> d6 | E anchored on the start line, +4.5..+6 s | M | = | gn-emi-escort |
| EM6 | WP4: "Such devastation... what a horrible mess..." | `gn:279-281`, `:343-346` | `rows:174`, `:289` | E in s1..s1+60 (`wait_for`) | M | = | gn-emi-escort |
| EM7 | WP9: "It's quiet here....", "...too quiet.", "Look! Over there at the tunnel wall!", "Trogg incursion! Defend me while I blast the hole closed!" | 8bb8a7b11 `gn:286-287`, `:352-374` (6000, 9000 + 2000, 5000 ms) | 799842 d2, d8, d19, d24 | E INTRO_3 in s2..se; INTRO_4 anchored on INTRO_3 +5.5..+7 s, LOOK_1 on INTRO_4 +10.5..+12 s, HEAR_1 on LOOK_1 +4.5..+6 s; `wait_for` HEAR_1 (mark `h1`) | M | = | gn-emi-escort |
| EM8 | the south cave-in 17633 opens as she leaves WP9 (27 s), 3 s after HEAR_1 | 8bb8a7b11 `gn:255-262` (WaypointStart 10), `ScriptedEscortAI.cpp:248-250`, `:429` | 799842 p2 arms 799822 (27001 ms, held); 799822 p1 | `.gobject info` at 17633: premise `GO State: 1` (cs0, before s1), E `GO State: 0` at h1+6 (cs1); wire F `go~ 146086 state 1 -> 0` before h1; wire E `go~ 146086 state 1 -> 0` anchored on HEAR_1 +2.5..+4 s (both cards) | M | = | gn-emi-escort, gn-emi-fail |
| EM9 | pack 1: nine Caverndeep Ambushers 6207 come to the south cave-in | `gn:56-66`, `:372-375` | `rows:300-305`, `:371` | Lua `amb` count (b306e) at p1+4: E `amb=` 1 or more; the kill loop's `hp- 6207 0/` per unit mn 9 by kp1 | M | = (D5) | gn-emi-escort |
| EM10 | she does not fight while she prepares a charge (from pack 1 to WP13 + 10 s, from pack 4 to WP17 + 10 s) | `gn:181-202` | `rows:300-305` (cmd 43 / 42: no combat move, no melee) | F `attack start by 7998` and F `melee by 7998` in p1..p1+16 (b306e) | M | D2 | gn-emi-escort |
| EM11 | WP11 + 15 s: pack 2 (four), charge 1; "I don't think one charge is going to cut it. Keep fending them off!" as she leaves WP11 (30 s, not counted in combat) | 8bb8a7b11 `gn:289-291`, `:381-390`, `:264-265` (WaypointStart 12), `inst:156-158` | 799843 p4 the map timer 799876 (15000 ms); p2 arms 799823 (30001 ms, held), 799823 p1 the line | F the line anchored on pack 2's first spawn spot `at -571.4 -108.8` +0..+14.5 s, E from +14.5 s to se (mark `ch1`); `.gobject near 12` at the south cave-in at ch1+2: E `Explosive Charge` | M | = (D4) | gn-emi-escort |
| EM12 | WP13 + 10 s: pack 3 (two) and charge 2 | 8bb8a7b11 `gn:293-295`, `:396-405`, `inst:160-162` | 799844 p4 the map timer 799877 (10000 ms) | wire `at -571.3 -114.4` and `at -570.3 -111.8` (its two spawn spots) anchored on CHARGE_1 +11..+15 s (the walk to WP13 ~3 s + 10 s) | M | = (D4) | gn-emi-escort |
| EM13 | her timeline waits while she has a victim: "The charges are set. Get back before they blow!" only after pack 3 is dead | `gn:320-321` | 'G28' hold (`rows:13-14`) | pack 3 left alive 13 s: F the line in p3..p3+13, with a `.debug instancedata 0` chat line inside (b306e); then the kill, E the line in h3..se (r2: a `within` held South past BLOW_1_10) | M | = | gn-emi-escort |
| EM14 | blast 1: "Incoming blast in 10 seconds!", "Incoming blast in 5 seconds. Clear the tunnel! Stay back!", "FIRE IN THE HOLE!", 12159 by 7998, the south cave-in shut, charges 1 and 2 used | 8bb8a7b11 `gn:297-305`, `:417-437`, `inst:172-182` | 799845 d0, d5, d10, d11, d12 | E BLOW_1_10 in s3..be; BLOW_1_5 and BLOW_1 anchored on BLOW_1_10 +4.5..+6 s and +9.5..+11 s; `12159 by 7998` anchored on BLOW_1 +0.5..+2 s; `.gobject info` at 17633 after the blast (cs3): E `GO State: 1` (the shut's time, C++ +1.5 s, rows +2 s, is not read: D3) | M | = (D3) | gn-emi-escort |
| EM15 | "Well done! Without your help I would have never been able to thwart that wave of troggs.", "Did you hear something?", "I heard something over there." | `gn:438-461` | `rows:334-341` | E each in b1..b1+40 | M | = | gn-emi-escort |
| EM16 | the north cave-in 6447 opens and "More troggs! Ward them off as I prepare the explosives!" as she leaves WP15, on the update after pack 4 (four) | 8bb8a7b11 `gn:463-466` (phase 25: unpause, pack 4), `:267-274` (WaypointStart 16), `ScriptedEscortAI.cpp:248-305` | 799845 d43 pack 4 (8 s after HEAR_2) and its p6 timer, 799857 the departure (p0), the line (p1) and the open (p2), update 20261117220000 | `.gobject info` at 6447: E `GO State: 1` (cn0) before the line, E `GO State: 0` at the line + 3 (cn1); pack 4 at its first spawn spot `at -474.6 -104.1` in s4..p4 (r2); CHARGE_3 and wire `go~ 146085 state 1 -> 0` anchored on that spot +0..+0.6 s | M | D3 (closed by update 20261117220000) | gn-emi-escort |
| EM17 | WP16 + 15 s: pack 5 (three Ambushers and a Caverndeep Burrower 6206) and charge 3 | `gn:468-478`, `inst:164-166` | `rows:345-351` | Lua `bur` at p5+4: E `bur=1` (b306e) | M | = (D4) | gn-emi-escort |
| EM18 | WP17 + 10 s: pack 6 (eight) and charge 4; "The final charge is set. Stand back!" 10 s later, held while she has a victim | 8bb8a7b11 `gn:311-313`, `:484-500`, `inst:168-170` | 799847 p4 the map timer 799879 (10000 ms); 799879 d10 the line | F the line anchored on pack 6's first spawn spot `at -473.9 -107.4` +0..+9.5 s, E from +9.5 s to ne (mark `ch4`); the kill loop `hp- 6207 0/` mn 8 in p6..p6d, `p6d` 2 s after the loop (r2) | M | = (D3) | gn-emi-escort |
| EM19 | WP19: "10 seconds to blast! Stand back!!!", "5 seconds until detonation!!!!!", Grubbis 7361 and Chomper 6215 come; Grubbis: "We come from below! You can never stop us!" | `gn:311-314`, `:502-519`, `:158-162` | `rows:366-370`, `:373` | E the two lines; wire E `seen 7361 ` and E `seen 6215 ` in g3..g3+12; E Grubbis's line (yell, anchor_log chat) | M | = | gn-emi-escort |
| EM20 | Chomper fights with Grubbis (a group at 3 yd, aggro together) | `gn:163-165` | `rows:374` | E `attack start by 6215 on ` in g3..gd: the pair starts on Emi before One's pull, and Chomper stays on her (r2) | M | = | gn-emi-escort |
| EM21 | Grubbis's death sets slot 0 = 3 | `gn:170-179`, `inst:108-152` | `rows:184`, `:376` | `.debug instancedata 0` at gd+3: E `Instance data 0 = 3` | M | = | gn-emi-escort |
| EM22 | the finale: "Nice work! I'll set off the charges to prevent any more troggs from making it to the surface.", "FIRE IN THE HOLE!", 12158 by 7998, the north cave-in shut, "Superb! Because of your help, my people stand a chance of re-taking our beloved city. Three cheers to you!", 11542 by 7998 | 8bb8a7b11 `gn:174-180`, `:521-559` | 799849 d6, d11, d14, d15, d23 | E BLOW_SOON in gd..gd+25; BLOW_2 anchored on it +4.5..+6 s; `12158 by 7998` anchored on BLOW_2 +2.5..+4 s; FINISH_2 and `11542 by 7998` on BLOW_2 +11..+12.5 s (C++ 11.5 s, rows 12 s); `.gobject info` at 6447 (cn2): E `GO State: 1` | M | = (D3) | gn-emi-escort |
| EM23 | after the finale her npc flags stay 0 (no second start) | phase 40 ends; no flag write | the map event's success, no flag write | `.npc info` at fw+3 (r2): E `npcFlags: 0.` | M | = (D8) | gn-emi-escort |
| EM24 | her aggro line, 1 in 3 once per fight, one of two texts | `gn:204-214` | `rows:183`, `:220` | none: a chance; a clause would be flaky | M | = | none |
| EM25 | the scene: pack 1 at the open cave-in, the charges, the blast, Grubbis's arrival, the fireworks | `gn` | `rows` | shots `pack1`, `charge1`, `blast1`, `grubbis`, `fireworks` (b306e's spots) | E | = | gn-emi-escort |
| EM26 | which world | `npc_blastmaster_emi_shortfuseAI` | `CreatureEventAI` | premise `.npc aiinfo` at Emi | M | world proof | gn-emi-escort, gn-emi-fail, gn-punchographs, gn-reload |
| EM27 | the end of the escort: she stays paused at WP19 (C++) or the map event ends in success (rows) | `gn:311-314` | `rows:388` | none: nothing a player sees differs (EM23 holds both) | M | D8 | none |
| EM28 | the packs' walk point, Chomper's angle | `gn:144-165` | `rows:371-374` | none: a position, not a state | M | D5 | none |

## 1.5 Emi's failure, "EF"

C++: her death (`gn:216-233`) sets slot 0 = FAIL (which uses every spawned charge, `inst:141-146`), shuts the cave-ins she opened and
despawns her summons by guid. The escort base's lost-player check (`ScriptedEscortAI.cpp:306-325`, every 5 s, out of combat, not while
she is a quest giver) calls the same `JustDied` and then `ResetEscort` (home, a fresh `Reset`). The menu comes back with slot 0 = FAIL
(`gn:583`). Rows (update 20261117110000): her death ends the map event 799860 at once (death event 799805); her lost check 799804, a
held out of combat timer (flags 0x880: 1.5 s after the +9 s step, then every 5001 ms, held in a fight and on the walk back), ends it where
901354 holds (`CONDITION_ESCORT` 25, 5, 100: her player, or every online member of his group, dead or past 100 yd); the map event's own
failure condition is 230130 alone ->
799850 (`rows:389-401`: slot 0 = 2 unless 10035004 (slot 0 = 1 and 43001), both cave-ins shut, 6206 / 6207 / 7361 / 6215 within 90 yd
despawned, the charges used, npc flags back, she disappears if alive). Marks: `p1`, `go` (the cave-in opened), `k2` (her death), `rs`
(the respawn), `s2` (the second start), `lp` (the read before One leaves), `lo` (One ports away), `lx` (the read after), `lg` (back at
her spawn).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| EF1 | her death sets slot 0 = 2 at once | 8bb8a7b11 `gn:220-225` (her JustDied), `inst:108-146` | 799805 -> 799860 failed -> 799850 p0 | `hp- 7998 0/` (mark `k2`); `.debug instancedata 0` at k2+0.3 (i2): E `Instance data 0 = 2` in i2..i2+1.5 | M | = | gn-emi-fail |
| EF2 | the cave-in she opened shuts again | 8bb8a7b11 `gn:227-230` | 799850 p1-p2 | `.gobject info` at 17633 at k2+2.5: E `GO State: 1`; at 6447 E `GO State: 1` | M | = | gn-emi-fail |
| EF3 | her summons are gone | `gn:225-229` (by guid) | `rows:393-396` (within 90 yd) | Lua `amb` at k2+5: E `amb=0` (b306ef) | M | D6 | gn-emi-fail |
| EF4 | after her respawn: npc flags 1 and the menu again (slot 0 = 2 offers it) | `gn:583`; template flags | 10901348, respawn | `.respawn` (FALLBACK, mark `rs`), `.npc info` at rs+3: E `npcFlags: 1.`; `gossip_read` E `opts=1` | M | = | gn-emi-fail |
| EF5 | a second start: slot 0 = 1 again | `gn:592-606` | `rows:470` | option 0 (mark `s2`); `.debug instancedata 0` at s2+3: E `Instance data 0 = 1` | M | = | gn-emi-fail |
| EF6 | the escort fails when her player or group is lost, within 5 s (C++: the same `JustDied`, then `ResetEscort`: home and DisappearAndDie; rows: 799850, she disappears) | 8bb8a7b11 `ScriptedEscortAI.cpp:307-326` (every 5 s, out of combat), `:214-243` (alone: dead or past `:17`'s 100 yd), `:332-349` | 799804 (5001 ms, held) where 901354 = `CONDITION_ESCORT` (25, 5, 100); 799850 p0, p9 | "Lost", after the second start: premise `Instance data 0 = 1` at lp (start + 13 s); One ports 157 yd away (FALLBACK, GM on, mark `lo`; inside the instance's 250 yd view, so her AI runs); `.debug instancedata 0` at lo+6 (lx): E `Instance data 0 = 2`; at her spawn (lg) Lua E `emi=nil` | M | = (D1) | gn-emi-fail |
| EF7 | the charges spawned before her death are used | `inst:141-146`, `:172-182` | `rows:397-399` | none: gn-emi-fail kills her before charge 1 (WP11 + 15 s); a later death is a 3-minute card for one read | M | = | none |

## 1.6 Kernobee's walk, quest 2904 "A Fine Mess", "KN"

C++ (`gn:614-848`, a `FollowerAI`): at his spawn and at `QuestReset` he lies as dead and is immune to NPCs (`gn:651-655`, `:806-813`).
`QuestAccept` (`gn:840-848`) calls `StartQuest` (`gn:814-838`): SAY_KERNOBEE_START, he stands, IMMUNE_TO_NPC off, `StartFollow` the
player, the bomb's guid from the instance, follow paused, run, the bomb `MoveFollow`s him, SAY_BOMB_START, step 1. Step 1 (`gn:695-711`):
every 0.5 s, the bomb within 10 yd -> walk, follow on, a 5-minute timer, step 2. Step 2's checks every 0.2 s (`gn:726-764`): the bomb
within 2 x INTERACTION_DISTANCE of the exit spot (-390.82, 42.34, -154.795) -> SAY_BOMB_SEE_END, step 3 with a 20 s fuse; he near that
spot -> SAY_KERNOBEE_SEE_END; he near the end (-330.92, -3.03, -152.85) -> SAY_KERNOBEE_END, `SetFollowComplete`, `GroupEventHappens(2904)`,
step 5 (2.5 s) -> 27745 by the bomb, step 6 (0.2 s) -> both `DisappearAndDie` (`gn:660-690`). Rows: `quest_template` 2904 StartScript
(`rows:682`), `quest_start_scripts` 2904 (`rows:475-490`: over under 230121 or 901360; "Get me out of here!", stand, IMMUNE_TO_NPC off,
npc flag 2 off, map event 785050 for 2 h with fail 901341 under 901365, the group joined, run, the bomb follows at 2 yd, the bomb's line,
phase 1); 785001-785006 (`rows:185-190`, `:222-233`), generic 901340-901346 (`rows:402-422`), conditions 901360-901371 (`rows:93-98`).
Marks: `k0` at him, `acc` the accept, `w` the walk, `x` the exit spot, `end` at the end spot.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KN1 | at rest he lies as dead, npc flags 2, quest 2904 offered | `gn:651-655`, `:806-813`; template | `rows:185`, `:222-223` | `.npc info` at k0: premise `npcFlags: 2.`; `trtaccept` finds 2904 | M | = | gn-kernobee, gn-kernobee-fuse, gn-kernobee-killed, gn-kernobee-timer |
| KN2 | the accept: "Get me out of here!" and he stands | `gn:816-817` | `rows:477-478` | E `Get me out of here` in acc..acc+3 | M | = | gn-kernobee |
| KN3 | the bomb: "Self-destruct sequence activated." | `gn:828` | `rows:486` | E `Self-destruct sequence activated` in acc..acc+3 | M | = | gn-kernobee |
| KN4 | npc flags 2 -> 0 while he walks | `FollowerAI::StartFollow` | `rows:480` | `.npc info` at acc+3: E `npcFlags: 0.` | M | = | gn-kernobee |
| KN5 | he waits for the bomb (10 yd), then follows the player at a walk | `gn:695-711` | `rows:186`, `:224-225`, `:403-404` | One steps back 15 yd (b306k's walk; premise: `test: step back 15.0 yd` logged and no `blocked after` under 5 yd, Opus 9.1); Lua at w+12: E `near follow=true` (he within 10 yd of One) | M | = (D9, D10) | gn-kernobee |
| KN6 | the bomb follows him | `gn:827` | `rows:485` | Lua at w+12: E `bomb near=true` (the bomb within 10 yd of him) | M | = | gn-kernobee |
| KN7 | the bomb near the exit spot: "Anti-escape countermeasures activated. Self-destruct in t-minus 20 seconds..." | `gn:728-740` | `rows:187`, `:226-227`, `:405-406` | E the line in x..x+6 | M | = (D9) | gn-kernobee, gn-kernobee-fuse |
| KN8 | he near the exit spot: "I see the exit! Hurry, hurry!" | `gn:743-748` | `rows:188`, `:228-229` | E the line in x..x+6 | M | = (D9) | gn-kernobee, gn-kernobee-fuse |
| KN9 | at the end spot: "Thank you for rescuing me! Word of your deed will not go unnoticed." and 2904 complete (this overrides the fuse) | `gn:751-760` | `rows:189`, `:230-231`, `:411-413` | E the line in end..end+5; `trtq` at end+3: E `qlog done=1` | M | = (D11) | gn-kernobee |
| KN10 | after the end: 27745 by the bomb, both gone | `gn:660-690` (2.5 s, 0.2 s) | `rows:414-416` (901345 -> MAP_TIMER 2500 ms -> 785041 -> MAP_TIMER 200 ms -> 785042; update 20261116130000) | E `spell 27745 by` in end..end+3; Lua at end+6: E `kern=nil bomb=nil` | M | D12 | gn-kernobee |
| KN11 | the credit for the group | `GroupEventHappens` | cmd 7 with the group flag (`rows:412`) | none: One alone, no bot | U | D11 | none |
| KN12 | the walk fails when the group is lost (C++: the leader only) | `FollowerAI` leader check | 901365 -> 901363 = `CONDITION_ESCORT` group at check time, 100 yd, quest 2904 (update 20261116130000); the FollowerAI rules stay open | none: One alone, no bot | U | D13 | none |
| KN13 | which world | `npc_kernobeeAI` | `CreatureEventAI` | premise `.npc aiinfo` at him | M | world proof | the four Kernobee cards |
| KN14 | the scene: he walks with the bomb behind him | `gn` | `rows` | shot `walk` at w+12 | E | = | gn-kernobee |
| KN15 | he stands at one of eight pool spots | base `pool_creature` 9002 | the same | none: the card finds him with `.go creature id 7850` from inside the map (b306k) | M | = | none |

## 1.7 Kernobee's failures: killed, the fuse, the timer, "KF"

C++: his death (`gn:799-805`: `FollowerAI::JustDied` fails 2904 for the group, `QuestReset`, the bomb `DisappearAndDie`). The fuse (step 3,
`gn:767-782`): 20 s after the bomb's line, 27745 and `DealDamage` kill him and the bomb (his `JustDied` fails the quest); step 4
(`gn:783-796`) hits again. The timer (step 2, `gn:712-725`): 5 minutes after the bomb came, 27745 and step 6: both `DisappearAndDie`, the
quest left open (Q2). Rows: 901341 (`rows:421-422`: 2904 failed for the group, the bomb gone, flags back, phase 0, he disappears);
901343 / 901344 (`rows:405-410`: the fuse, +20 s 27745 and both killed, +21 he again); 785006 / 901346 (`rows:190`, `:232-233`,
`:417-420`: 300 s, the walk ends, the quest open, 27745, both gone at +1 s). Marks: `kd` his death, `rs` the respawn, `x` the exit spot,
`fz` the fuse's end, `t0` the bomb near, `tx` the timer's end.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KF1 | killed while walking: 2904 failed, the bomb gone | `gn:799-805` | `rows:421-422` | `.damage 5000` on him (FALLBACK: the troggs' job), `hp- 7850 0/` (kd); `trtq` at kd+3: E `qlog done=-1`; Lua E `bomb=nil` | M | = | gn-kernobee-killed |
| KF2 | his respawn: lies again, npc flags 2, the quest offered again | `gn:651-655` | `rows:185`, `:222-223` | `.respawn` (FALLBACK, rs); `.npc info` at rs+3: E `npcFlags: 2.` | M | = | gn-kernobee-killed |
| KF3 | the fuse: no end within 20 s after the bomb's line: 27745, he dies, 2904 failed | `gn:767-782` | `rows:405-410` | One stops at the exit spot; E `spell 27745 by` in x+18..x+25; `hp- 7850 0/` in x+18..x+25; `trtq` at x+27: E `qlog done=-1` | M | = | gn-kernobee-fuse |
| KF4 | the fuse: the bomb is gone too | `gn:775` | `rows:409` | Lua at x+27: E `kern=dead\|nil bomb=nil` | M | = | gn-kernobee-fuse |
| KF5 | the fuse: no "Thank you" | the end spot not reached | the same | F `Thank you for rescuing me` in x..x+27 | M | = | gn-kernobee-fuse |
| KF6 | the timer: 5 minutes after the bomb came, 27745, both gone, the quest stays open, no "Thank you" | `gn:712-725` | `rows:190`, `:417-420` | E `spell 27745 by` in t0+290..t0+320; Lua at tx: E `kern=nil bomb=nil`; `trtq` E `qlog done=nil`; F `Thank you for rescuing me` in t0..tx | M | = | gn-kernobee-timer |
| KF7 | after the fuse the C++ step 4 hits the dead pair again (`QuestReset`'s step 0 overwritten by 4) | `gn:776-791` | `rows:410` | none: a second hit on a corpse shows nothing | U | = | none |

## 1.8 Mekgineer Thermaplugg (7800), "TP"

C++ (`tp`): `Reset` (`tp:67-76`): Knock Away 17-20 s, Activate Bomb 10-15 s. `Aggro` (`tp:91-104`): SAY_AGGRO, slot 1 = IN_PROGRESS (the
instance resets the door, sets its lock flag "doesn't work here" and lights face index 2 = 11994 with a 3 s bomb timer, `inst:185-199`,
`:286-297`), his aggro point kept. `UpdateAI` (`tp:146-231`): below 50 % SAY_PHASE and phase two; Knock Away 10101 on the victim every
17-20 s, in phase two Knock Away 11130 (area) every 12 s on the same timer; Activate Bomb 11511 (11795 in phase two) every 12-17 s (6-12 s)
with SAY_BOMB one cast in six; each lit face makes a Walking Bomb every 10-25 s while fewer than six stand within 250 yd (`tp:196-220`);
a summoned bomb falls to 0.2 x his aggro point + 0.8 x its spot and then follows him (`tp:120-160`). The dummy (`tp:235-245`) lights a
random face. `JustDied` (`tp:83-89`): slot 1 = DONE (the door opened and unlocked, every face dark, `inst:200-213`), the bombs left.
Rows: 780007 aggro (`rows:191`, `:234-239`: the yell, slot 1 = 1, the door SET_GO_STATE 1 and locked, face 11994 lit, 901380 a bomb in
3 s), 780008 Knock Away (`rows:192`, `:240`), 780009 below 49 % (`rows:193`, `:241-242`), 780010 the area knock (`rows:194`, `:243`),
780011 / 780012 Activate Bomb with the face picks 901370-901377 and the yell 901378 (`rows:195-196`, `:244-249`, `:427-435`), 780016-780021
the faces' bombs (`rows:197-202`, `:250-255`, cmd 10 7915 with a 250 yd unique limit; the fall and follow 901390-901395, `rows:436-447`),
780013 slay (`rows:203`, `:256`), 780014 death (`rows:204`, `:257-265`). Marks: `t0` at him, `a` the pull, `p` the phase line, `d` his
death.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TP1 | at rest: slot 1 = 0, the door 6910 in state 1, the six faces dark | `inst:38-43`; base | the same | `.debug instancedata 1`: premise `Instance data 1 = 0`; `.gobject info` at 6910: premise `GO State: 1`; at the six faces: F `GO State: 0` (b306t) | M | = | gn-thermaplugg, gn-thermaplugg-evade |
| TP2 | the aggro yell "Usurpers! Gnomeregan is mine!" | `tp:93` | `rows:234` | E in a..a+3 (anchor_log chat) | M | = | gn-thermaplugg, gn-thermaplugg-evade |
| TP3 | slot 1 = 1 at the pull | `tp:97` | `rows:235` | `.debug instancedata 1` at a+3: E `Instance data 1 = 1` | M | = | gn-thermaplugg, gn-thermaplugg-evade |
| TP4 | the door stays (or goes) state 1 in the fight | `inst:189-197` | `rows:236-237` | `.gobject info` at 6910 at a+4: E `GO State: 1` | M | = (D18) | gn-thermaplugg |
| TP5 | face 3 (11994) lit at the pull | `inst:198-199`, `:286-297` | `rows:238` | `.gobject info` at 11994 at a+5: E `GO State: 0` | M | = | gn-thermaplugg, gn-thermaplugg-evade |
| TP6 | its first Walking Bomb about 3 s on | `inst:296` (3000 ms) | `rows:239`, `:426` (901380 at +3 s) | wire E `seen 7915 hp` in a..a+17 (b306t) | M | = | gn-thermaplugg |
| TP7 | Activate Bomb 11511 at 10-15 s | `tp:69`, `:184-194` | `rows:195`, `:244` | E `spell 11511 by 7800` in a+8..a+17 | M | = | gn-thermaplugg |
| TP8 | Knock Away 10101 on the victim at 17-20 s | `tp:68`, `:177-180` | `rows:192`, `:240` | E `spell 10101 by 7800` in a+15..a+22 | M | = | gn-thermaplugg |
| TP9 | Activate Bomb lights a random face: two or more lit by a+50 | `tp:235-245` | `rows:427-434` (50/50, then three-way) | `.gobject info` at the six faces at a+50: E `GO State: 0` mn 2 (a chance of about 0.5 % that every pick hits face 3, section 7) | M | D16 | gn-thermaplugg |
| TP10 | a lit face makes a bomb every 10-25 s while fewer than six stand within 250 yd | `tp:196-220` | `rows:197-202`, `:250-255` | none: which face made a bomb is not on the wire; TP6 holds the first | M | D15 | none |
| TP11 | the bombs fall between him and their face and follow him | `tp:120-160` | `rows:436-447` | shot `bombs` at a+25 | E | D14 | gn-thermaplugg |
| TP12 | a Walking Bomb within 5 yd casts 11504 | base 791501 | the same | E `spell 11504 by 7915` mn 1 in a..a+50 | M | = | gn-thermaplugg |
| TP13 | below half: "My machines are the future! They'll destroy you all!" | `tp:162-166` (< 50 %) | `rows:193`, `:241` (HP 49) | `hp_to` 48 % (GM hits, mark `p` at the line): E the line in h..h+4 | M | D20 | gn-thermaplugg |
| TP14 | phase two: Knock Away 11130 (area) every 12 s | `tp:170-175` | `rows:194`, `:243` | E `spell 11130 by 7800` in p..p+21 | M | D17 | gn-thermaplugg |
| TP15 | phase two: Activate Bomb 11795 every 6-12 s | `tp:186-189` | `rows:196`, `:247-249` | E `spell 11795 by 7800` in p..p+18 | M | = | gn-thermaplugg |
| TP16 | the bomb yell "Explosions! MORE explosions! I've got to have more explosions!" on one cast in six | `tp:189-190` | `rows:246`, `:435` (17 %) | none: a chance | M | = | none |
| TP17 | the slay yell "...and stay dead! He got served" on any kill | `tp:78-81` | `rows:203`, `:256` | none: the `.god on` One never dies | U | = | none |
| TP18 | his death: slot 1 = 3, the door opens (state 0), every face dark | `tp:83-89`, `inst:200-213` | `rows:204`, `:257-265` | gated kill (mark `d`); `.debug instancedata 1` at d+3: E `Instance data 1 = 3`; `.gobject info` at 6910: E `GO State: 0`; the six faces: F `GO State: 0` | M | = | gn-thermaplugg, gn-reload |
| TP19 | his death leaves the Walking Bombs | `tp:88` (the list cleared, no despawn) | `rows:257-265` (no despawn) | none: the C++ is module defect 12, not a promise | M | = | none |
| TP20 | which world | `boss_thermapluggAI` | `CreatureEventAI` | premise `.npc aiinfo` at him | M | world proof | gn-thermaplugg, gn-thermaplugg-evade, gn-reload |

## 1.9 Thermaplugg's evade, "TE"

C++: `JustReachedHome` (`tp:106-118`) sets slot 1 = FAIL (the door opened and unlocked, every face dark, `inst:200-213`) and despawns his
bombs. Rows: 780015 (`rows:205`, `:266-276`): slot 1 = 2, the door, the faces, cmd 68 despawns 7915 within 250 yd, phase 0. Marks: `a`,
`out` (One leaves), `bk` (One back), `a2` the second pull.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TE1 | One leaves: he goes home, slot 1 = 2 | `tp:106-109` | `rows:266-267` | `.go xyz` outside the instance as a player for 20 s (no `.gm on` before it: that alone makes him evade; Opus 9.1); `.debug instancedata 1` at bk+3: E `Instance data 1 = 2` | M | = | gn-thermaplugg-evade |
| TE2 | the door opens and the faces go dark at home | `inst:200-213` | `rows:268-275` | `.gobject info` at 6910 at bk+4: E `GO State: 0`; at 11994: E `GO State: 1` | M | ≠ (D21) | gn-thermaplugg-evade |
| TE3 | his bombs are despawned at home | `tp:110-117` | `rows:276` (cmd 68, 250 yd) | Lua count of Walking Bombs at bk+5 (`bomb=0`, b306te) | M | = | gn-thermaplugg-evade |
| TE4 | a second pull behaves like the first | `tp:67-104` | `rows:191` | a2: TP2, TP3 and TP5 again (E the yell, `Instance data 1 = 1`, 11994 `GO State: 0`) | M | = | gn-thermaplugg-evade |
| TE5 | slot 1 is not set FAIL when he resets without reaching home | `JustReachedHome` only | the same (`rows:56-57`) | none: a wipe at once needs a dead One | U | = | none |

## 1.10 The face buttons, "FB"

C++: `GOHello_go_gnomeface_button` (`tp:247-277`) darkens its face when lit (`inst:299-311`) and returns false. Rows: `gameobject_scripts`
6582-15766 (`rows:450-460`): SET_GO_STATE 1 on its face under 230000 (the C++ not loaded). Marks: `bt` the click.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| FB1 | a button darkens its lit face | `tp:257-258`, `inst:303-308` | `rows:452` | `.go object 6748` as a player (no `.gm on`: a GM leaves the threat list and he evades; Opus 9.1) after the Pull step, right after his Knock Away 10101 (r2); premises slot 1 = 1 and 11994 `GO State: 0`; click `{ object_entry = 142216 }` (bt); `.gobject info` at 11994 at bt+2: E `GO State: 1` (b306t) | M | = | gn-thermaplugg |
| FB2 | a darkened face makes no bombs | `inst:309` (`m_bActivated` false) | the step condition on the face's state (`rows:197-202`) | none: no wire line names the face of a bomb | M | = | none |
| FB3 | a button on a dark face | does nothing (`inst:303`) | sets state 1 again: no change | none: equal in what a player sees | M | D19 | none |
| FB4 | a darkened face can be lit again by a later Activate Bomb | `inst:288-296` | `rows:429-434` | none: a chance | M | = | none |

## 1.11 The Matrix Punchographs, quest 2930 "Data Rescue", "PG"

C++ (`pg:9-66`): with 2930 incomplete, 3005-A (142345) offers "Acquire Higher Level Access Card" with the White Punch Card 9279 and no Yellow
9280; 3005-B with 9280 and no Blue 9282; 3005-C with 9282 and no Red 9281; 3005-D with 9281 and no Prismatic 9316, plus "Use engineering to
access hidden schematics!" with the Security DELTA Data Access Card 9327, Engineering 160 and no 3959 known. Without the quest only 3005-D's
engineering option. `GOSelect` (`pg:68-78`) casts 11512 / 11525 / 11528 / 11545 / 4031 and closes the menu. Rows: the menus 1423450,
1424750, 1424760, 1426960 (`rows:492-551`, set as the objects' gossip menus in `gameobject_template` data3, `rows:678-681`), conditions
901301-901331 (`rows:64-90`), `gossip_scripts` 1423451-1426962 (`rows:461-469`). Marks: `pa`-`pd` the clicks.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PG1 | 3005-A: with 9279 and no 9280, the option gives the Yellow Punch Card 9280 | `pg:15-22`, `:70` | `rows:492-501`, `:463` | `gossip_read` at 32374 (map 0) E `opts=1`; option 0; bag scan E `bag 9280=1` | M | = | gn-punchographs |
| PG2 | 3005-B: 9280 -> Blue Punch Card 9282 | `pg:23-30`, `:71` | `rows:503-512`, `:464` | at 29116: E `opts=1`; E `bag 9282=1` (a13 Krok 3) | M | = | gn-punchographs |
| PG3 | 3005-C: 9282 -> Red Punch Card 9281; no option once 9281 is held | `pg:31-38`, `:72` | `rows:514-523`, `:465` | at 31904: E `opts=1`; E `bag 9281=1`; again: E `opts=0` (a13 Krok 1) | M | = | gn-punchographs |
| PG4 | 3005-D: 9281 -> Prismatic Punch Card 9316 | `pg:39-44`, `:73` | `rows:525-534`, `:466` | at 32381: E `acq=1`; option 0; E `bag 9316=1` | M | = | gn-punchographs |
| PG5 | 3005-D's engineering option: 9327, Engineering 160 and 3959 unknown; 4031 teaches 3959; then no option | `pg:41-42`, `:58-63`, `:74` | `rows:536-551`, 901330 / 901331 | `.additem 9327`, `.setskill 202 1 300` / `160 300` (FALLBACK); E `eng=0` at skill 1, E `eng=1` at 160; option; E `eng=0` after (a13 Krok 2) | M | = | gn-punchographs |
| PG6 | without 2930 no access option anywhere; 3005-D still offers engineering | `pg:52-64` | 901302, 901331 | after `.quest remove 2930`: at 31904 E `opts=0` | M | = | gn-punchographs |
| PG7 | the menu's text: 1643 / 1647 / 1649 / 1651 (the C++ sends 1753-1756 first and overwrites them) | `pg:19-20` and the like | `rows:492-551` | none: the last text is the same on both; the first is module defect 8 | M | = | none |
| PG8 | 3005-A stands outside on map 0; the module's script serves it there too | `pg:15` | `rows:492-501` | gn-punchographs reads it before the instance (PG1) | M | = | gn-punchographs |

## 1.12 The other bosses and the rare (base rows only; one card each, world any)

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| VF1 | Viscous Fallout: Toxic Volley 21687 at 5-8 s, then every 11-14 s | base list 70790 | E `spell 21687 by 7079` in a+4..a+10 and mn 2 in a..a+24 | M | = | gn-fallout |
| VF2 | his path (movement type 2) | base `creature` 30137 | none: a path is not a state | M | = | none |
| EL1 | Electrocutioner 6000: the aggro yell (broadcast 6177) | base 623501 | E the yell (text from section 6 point 11) in a..a+3, anchor_log chat | M | = | gn-electrocutioner |
| EL2 | Megavolt 11082 in 0-30 yd at once, then every 14.5-27.4 s | base 623502 | E `spell 11082 by 6235` in a..a+4 | M | = | gn-electrocutioner |
| EL3 | his list: 15605 at 15-26 s, 11085 at 17-33 s | base list 62350 | E `spell 15605 by 6235` in a+14..a+27; E `spell 11085 by 6235` in a+16..a+34 | M | = | gn-electrocutioner |
| CP1 | Crowd Pummeler 9-60: Crowd Pummel 10887 on a unit in its radius at 9-17 s, then every 17-34 s | base list 62290 | E `spell 10887 by 6229` in a+8..a+18 | M | = | gn-pummeler |
| CP2 | Trample 5568 at 9-22 s | base list 62290 | E `spell 5568 by 6229` in a+8..a+23 | M | = | gn-pummeler |
| CP3 | Arcing Smash 8374 on the victim at 11-13 s | base list 62290 | E `spell 8374 by 6229` in a+10..a+15 | M | = | gn-pummeler |
| DA1 | Dark Iron Ambassador: Frost Armor 12544 from his spawn | base 622802 | `.list auras` at him: E `id: 12544 eff: 0 type: ` | M | = | gn-ambassador |
| DA2 | Summon Burning Servant 10870 at the pull | base 622801 | E `spell 10870 by 6228` in a..a+4; wire E `seen ` of the servant (entry from section 6 point 12) in a..a+8 | M | = | gn-ambassador |
| DA3 | Fire Shield 184 on himself at 1 s, Fireball 9053 at 1-2 s then every 2 s | base list 62280 | E `spell 184 by 6228` in a..a+3; E `9053 by 6228` in a..a+4; E `start 9053 by 6228` mn 2 in a..a+9 (9053 casts 3 s, so a second result line can be the first cast's; Opus 9.1) | M | = | gn-ambassador |
| DA4 | he is the rare of pool 9001 (30 %; the Dark Iron Agent 70 %) | base `pool_creature` 9001 | none: a chance; the card summons him when the Agent stands (FALLBACK) | M | = | none |
| MA1 | Mobile Alert System: the alarm yell (broadcast 4142, at 0, 2.4 and 4.8 s) and Flare 1543 at 4.8 s | base 784902-784904 | E the yell in a..a+4; E `1543 by 7849` in a..a+9 (Opus 9.1: the Flare is 784904, not at the pull) | M | = | gn-alert-system |
| MA2 | at 6.8 s two Mechanized Sentries 6233 | base 784905 | wire E `seen 6233 ` mn 2 in a6..a6+7 (mark `a6` at a+5.5) (pick in a loop: a summon reaches the client late) | M | = | gn-alert-system |
| MA3 | at 7 s it flees | base 784906 | E the flee emote (chat, `attempts to run away in fear`, broadcast 1150 from `Creature::DoFlee`) in a6..a6+5 (Opus 9.1: `flees` is not in the text) | M | = | gn-alert-system |

## 1.13 The Backup System (mod-miscellaneous, quest 40856), "BS"

`random_scripts_3.cpp:6256-6295`: the Alpha Channel Valve 2020017 (guid 5015102) offers option 66807 (menu 30113) while 40856 "Backup
System Activation" is incomplete and credits 60042 to the player and the group; `:6297-6335` the Reserve Pump Lever 2020018 (5015104)
option 66808 (menu 30114), credit 60043. mod-miscellaneous is loaded on both worlds: the same on both.

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| BS1 | with 40856 taken, the valve's option credits 60042 | `random_scripts_3.cpp:6256-6295` | `gossip_read` at the valve E `opts=1`; option 0 (mark `v1`); `trtq` at v1+2: objective 1 E `1/1` form | M | = | gn-backup-system |
| BS2 | the lever's option credits 60043 | `:6297-6335` | the same at the lever (mark `v2`); `trtq` E objective 2 done, `qlog done=1` if the quest has only these two (section 6 point 13) | M | = | gn-backup-system |
| BS3 | without the quest no option | `:6258-6262` | before `.quest add 40856`: `gossip_read` at the valve E `options=0`; E `bs0 frame=0` (`GOHello` sends no menu at all without the quest; Opus 9.1) | M | = | gn-backup-system |

## 1.14 The state after a load ("L")

C++: every DONE write saves "slot0 slot1" (`inst:219-231`); `Load` (`inst:233-251`) turns IN_PROGRESS into NOT_STARTED; Emi's constructor
takes her npc flags away when slot 0 is DONE (`gn:101-107`); the door, the faces and the cave-ins are fresh objects in their base states
(`inst:58-97` only stores their guids). Rows: the generic store saves each slot (B221, RESET_IN_PROGRESS on the typed slots); 799801 at
Emi's spawn takes her npc flags away with slot 0 = 3 (`rows:182`, `:219`). Read on i2 / i3 only (unload delay 20000 ms; 1800000 on i1,
w1, w2). Marks: `out`, `in` (back through 324).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | slot 1 = 3 survives a load | `inst:219-231`, `:233-251` | generic save | `.debug instancedata 1` at in+5: E `Instance data 1 = 3` | M | = | gn-reload |
| L2 | slot 0 = 3 survives a load | the same | the same | E `Instance data 0 = 3` at in+5 | M | = | gn-reload |
| L3 | Emi has no npc flags after a load with slot 0 = 3 | `gn:104-106` | `rows:182`, `:219` | `.go creature 30136` (SETUP hop), `.npc info`: E `npcFlags: 0.` | M | = | gn-reload |
| L4 | Thermaplugg stays dead | base instance corpse save | the same | `TargetByName('Mekgineer Thermaplugg')`: E `therma=dead\|none` | M | = | gn-reload |
| L5 | IN_PROGRESS reads NOT_STARTED after a load | `inst:246-248` | RESET_IN_PROGRESS | none: a started event fails (EF6) or ends before One can leave | U | = | none |
| L6 | the Final Chamber door after a load: state 1 again, Thermaplugg dead | no state write | none | `.gobject info` at 6910 at in+6: read as a note (`GO State:` any), not a clause | M | = | none (module defect 13) |
| L7 | the faces and the cave-ins after a load: base state 1 | base | base | none: equal and not a promise | M | = | none |

## 1.15 Trash, objects and areatriggers ("T", "X")

| # | What | Source | Class | Card |
|---|---|---|---|---|
| T1 | trash EventAI: 6206 Caverndeep Burrower, 6207 Ambusher, 6211 Caverndeep Reaver (list 62110), 6212 Dark Iron Agent (62120), 6218 Irradiated Slime, 6219 Corrosive Lurker, 6220 Irradiated Horror (62200), 6222 Leprous Technician (62220), 6223 Leprous Defender, 6224 Leprous Machinesmith (62240), 6226 Mechano-Flamewalker (62260), 6227 Mechano-Frostwalker (62270), 6234 Mechanized Guardian, 6329 Irradiated Pillager (63290), 7603 Leprous Assistant | base `creature_ai_events`, `creature_spells` | M | none: base, the same on both worlds |
| T2 | the flags-15 group: leader 30369 (7603) with 30368, 30370, 30371 (7603) and 30372 (6222) | base `creature_groups` | M | none (a rule for the cards: no `.combatstop` near it) |
| T3 | 6225 Mechano-Tank (list 62250: 17174 at 20 %, 10346), 6232 Arcane Nullifier X-21 (62320: 10831, 10832), 6233 Mechanized Sentry (`generic_spell_ai`) | base | M | none |
| T4 | 6230 Peacekeeper Security Suit: Net 6533 (623001), list 62300 | base | M | none |
| T5 | the holdout gnomes 6391, 6392, 6407 (faction 23; lists 63910, 64070) | base | M | none |
| T6 | Tink Sprocketwhistle 9676 (gossip 2464, vendor, flees at 15 %) | base | M | none |
| T7 | Mekgineer Trigger 13876 (level 1, not selectable) | base | U | none: no AI, nothing to read |
| T8 | Techbot 6231 stands on map 0 only | base `creature` 10996 | M | none: outside |
| T9 | Thermaplugg's Safe 142477 (lock 479), the Sparklematic 5200 quest givers | base | M | none |
| T10 | the Workshop Door 12003 and the Vator2 lift 14139 | base | M | none (section 6 point 4) |
| T11 | the Mechanical Mailbox spawned twice at one spot (16565, 38975) | base | M | none: a data note (8.4) |
| T12 | the Artificial Extrapolators, chests, crates; the Schematic: High Energy Regulator 2020020 | base | M | none: loot |
| T13 | the Red Rocket 103820: no spawn on map 90, so slot 0 DONE respawns nothing | `inst:146-150`; base | U | none: an empty list |
| T14 | the drop and turn-in quests of the dungeon (2904's turn-in, 2930's giver, the Sparklematic) | base `quest_template` | M | none: section 6 point 6 |
| T15 | Grubbis's and Chomper's paths after their summon | base `creature_movement_template` 7361, 6215 | M | none: positions |
| X1 | 324 in: lands at -329.1 -3.2 -152.85 | base `areatrigger_teleport` | M | gn-reload (`.gps` at in+2: E `Map: 90 (` literal and E `X: -329`, a read of the landing) |
| X2 | 322 out | base | M | gn-reload (`.gps` at out+3: E `Map: 0`) |
| X3 | 523 in / 525 out (the back door) | base | M | none: base, the same on both worlds |
| X4 | 1105 at -377.1 44.05 (r 15), no teleport | base `areatrigger` (use unknown) | U | none: section 6 point 9 |

## 1.16 Parity differences (D)

| D | What differs | C++ | Rows | Seen by |
|---|---|---|---|---|
| D1 | Emi's player or group lost | the escort base's check 1 s after the start, then every 5 s, out of combat (8bb8a7b11 `ScriptedEscortAI.cpp:28`, `:307-326`; 100 yd, `:17`): `JustDied` (slot 0 = 2, cave-ins, summons), then `ResetEscort` (home, DisappearAndDie, `:332-349`); the timer is not reset by `Start`, so a second run's first check comes after what the first left (0-5 s) | the held check 799804 (1.5 s after the +9 s step, then every 5001 ms, held in a fight and on the walk back; update 20261117110000) ends 799860 where 901354 holds (the group at check time, 100 yd); her death ends it at once (799805); 799850, she disappears. Open: a second run checks 1 s after its start (gn-rows-5 README, open 2) | EF6 (One leaves 13 s after the second start, when both have checked: the leftover is not read); EF1 (her death at once) |
| D2 | how she refuses fights while she prepares a charge | `MoveInLineOfSight` / `AttackStart` refused in phases 11, 13, 26, 28 | no combat move, no melee (cmd 43 / 42) over the same stretches (header (2)) | EM10 reads F `attack start by 7998` in p1..p1+16: a red rows run is a rows defect |
| D3 | the victim-held phase steps in whole seconds (WP4, WP9 + 26 s, WP13 + 21 s, WP15 + 11.5 s and on, WP17 + 20 s, the finish's + 14.5 / + 22.5 s), and WP15's departure 1 s after pack 4 | update ticks; WP15 is left on the update after pack 4 | the stops' waits are held timers to the ms (799820-799826) and the passive stretches' steps map timers (799876-799879), update 20261117110000; the rest whole seconds (799845 d43 pack 4, 799857 the departure) | the anchored windows of EM5, EM7, EM8, EM11, EM12, EM14, EM16, EM18, EM22 (the C++ gap - 0.5 s to + 1 s); EM16 (CHARGE_3 and the north open within 0.6 s of pack 4) reads the departure one update after pack 4, which update 20261117220000 gives the rows as the C++ does; EM22's FINISH_2 (rows + 0.5 s) is inside its window, EM14's shut time is not read |
| D4 | which charge guid stands where | sorted at the start (`inst:108-140`) | four fixed guids (header (5)) | nobody: EM11 reads the charge by name |
| D5 | the packs' walk point, Grubbis's line, Chomper's angle | from the summon's position | one script each (header (6)) | nobody (EM28) |
| D6 | which summons go at her failure | her guid list (`gn:225-229`) | 6206 / 6207 / 7361 / 6215 within 90 yd of her (header (8)); **fixed by gn-rows (trt 35e8f300, not applied at r51)**: each summon a map event target with the failure script 799852, the 90 yd sweeps gone (base 6206 / 6207 near her no longer despawn) | EF3 `amb=0` near her: equal after the apply; a red on the old rows is this D |
| D7 | her menu when the option is not offered | no menu at all (`gn:579-590`) | menu 799800 with text 1693 and no option (header (9)) | nobody: npc flags are 0 whenever slot 0 is 1 or 3 |
| D8 | the escort's end | paused at WP19 for good | the map event's success (`rows:388`) | nobody (EM23 reads flags 0 on both) |
| D9 | Kernobee's checks: 0.5 s / 0.2 s timers, the spots' radius | 2 x INTERACTION_DISTANCE around the float spots | 0.5 s, whole-number spots, 11 yd (header (11)) | nobody: the card's hops land within 3 yd of the spots |
| D10 | the bomb-near check | `FindNearestCreature(7897, 10)` | condition 20 at 10 yd, or no bomb at all (header (12), Q3) | nobody: the bomb is always there |
| D11 | the quest credit | `GroupEventHappens` | QUEST_EXPLORED with the group flag (header (13)) | nobody (One alone; KN9 reads One's credit, equal) |
| D12 | the explosion after the end | 2.5 s, then 0.2 s | 2.5 s, then 0.2 s (update 20261116130000; closed) | KN10's window end..end+3 |
| D13 | the walk's group loss | the leader only (`FollowerAI`) | the group at check time, 100 yd (update 20261116130000); the FollowerAI rules stay | nobody (KN12) |
| D14 | the bombs' landing point and when they start to follow | his aggro point, the ground's z, his next update with a victim | his home point, his home z, 2 s after the summon (header (16)) | nobody (TP11 E) |
| D15 | the faces' bomb timers | a face's timer starts at 3 s when lit | all six run from the pull, a bomb only while lit (header (18)) | nobody (TP10) |
| D16 | the random face of Activate Bomb | `urand(0, 5)` | 50/50, then three-way picks (header (19)); **fixed by gn-rows (trt 35e8f300, not applied at r51)**: a uniform pick, 1/6 each | TP9 (two lit by a+50) holds both; the same small chance of red on both |
| D17 | the first area Knock Away | the phase-one timer's leftover | 1-20 s (header (20)) | TP14's window p..p+21 holds both |
| D18 | the door's lock flag in the fight | set and reset by the next GO update ("doesn't work here", `inst:196-197`) | set and kept (header (21)) | nobody: TP4 reads the state, equal; gn-rows (trt 35e8f300, not applied at r51): equal (the GO update keeps the lock in an instance, `GameObject.cpp:755-759`) |
| D19 | a face button on a dark face | nothing | state 1 again (header (22)); **fixed by gn-rows (trt 35e8f300, not applied at r51)**: the buttons run under 901382 (the face lit) | nobody (FB3) |
| D20 | Thermaplugg's half-health threshold | < 50 % (`tp:162`) | HP event 49 (`rows:193`) | TP13 pushes to 48: both |
| D21 | how the Final Chamber door 6910 opens at home / death and shuts at the aggro | `UseDoorOrButton()` (loot state ACTIVATED, flag In Use; `inst:200-213`) and `ResetDoorOrButton()` (`inst:192-193`) | SET_GO_STATE 0 / 1 (cmd 80: the state only, loot state READY, no In Use; 780014 / 780015 step 1, 780007 step 2; generator `gnomeregan.py` `door_unlocked()` and the aggro's close). r2 i3: the home with One outside the instance left the door shut (9.3); **gn-rows-3**: OPEN_DOOR (11, guid 6910, reset delay 0 -> the template's autoclose, as `UseDoorOrButton()`) and CLOSE_DOOR (12) | TE2 (rows red at r2) |

Equal by construction: the lines and their order (the texts are the same `broadcast_text` rows, `rows:118-155`), the slot values 0 / 1 /
2 / 3 on both slots, Emi's faction 113 and npc flags 0 while she works, the pack sizes and their cave-ins, the explosions 12159 / 12158
and the fireworks 11542, the hold while she has a victim (`gn:320-321`, 'G28'), Grubbis and Chomper (base AI and paths), Kernobee's
lines, his npc flags, his 5-minute timer (Q2: the quest stays open), the fuse's 20 s and its quest failure, the Thermaplugg spells and
their timers (10101 17-20 s, 11511 10-15 / 12-17 s, 11795 6-12 s, 11130 12 s), the bomb limit (six within 250 yd, header (17)), the
first bomb 3 s after the pull, the evade's despawn of the bombs, slot 1 = 2 only at home (header (23)), the buttons on a lit face, the
punchographs' options, conditions and spells.

## 1.17 Under the loaded module (what the as_rows state adds on a C++ world)

| Rows the package writes | Acts on a C++ world? | Why |
|---|---|---|
| `ai_name` EventAI on 7800, 7850, 7998 and 7998's gossip menu 799800 (`rows:60-62`) | no | the script name wins in `selectAI`; the C++ `GossipHello` returns true before the DB menu |
| the creature events 780007-780021, 785001-785006, 799801-799803, 799811-799818 | no | their creatures run C++ AIs (and every first step is gated by 230121 or a rows map event) |
| the face buttons' `gameobject_scripts` 6582-15766 (`rows:450-460`) | no | condition 230000 (the C++ not loaded) is false; the C++ `GOHello` returns false, so the DB scripts are asked and refused |
| the punchographs' menus 1423450-1426960 in `gameobject_template` data3 and their `gossip_scripts` | no | `GOHello_matrix_punchograph` returns true: the DB menu is never sent |
| `quest_template` 2904 StartScript and `quest_start_scripts` 2904 (`rows:475-490`, `:682`) | no | over at once under 230121 (the C++ loaded) |
| `instance_data_slot` (90, 0) and (90, 1) (`rows:684-690`) | no | the C++ instance owns its slots; the typed store is the generic one's |
| the dormant base 780001-780006 removed (`rows:158-169`) | no | they never ran: 7800 had no `ai_name` in d6 (README:45-46) |
| `creature_movement_template` 7998 (`rows:564-676`) | no | the C++ escort walks `script_waypoint`; her spawn is not a waypoint mover (section 6 point 8 confirms) |
| the conditions and `broadcast_text` rows | no | read only by the rows above |

Verdict: a C++ world carrying the as_rows runs the C++ behaviour; no row acts there.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Replaced by |
|---|---|---|---|
| b306e (333 lines, rows on i2) | Emi's whole event: the start, the three south packs, the charges, the hold, blast 1, the north packs, Grubbis, the finale | yes; its reads are kept (npcFlags, slot 0, the cave-ins' states, `amb` / `bur`, the hold's forbid, the `seen` of Grubbis and Chomper, the spells) | gn-emi-escort |
| b306ec (333, C++ twin) | b306e without the two rows-only reads (`npcFlags: 0.`, `Faction Template: 113.` at f1) | yes; the faction read holds on C++ too (`gn:329`): EM4 reads it on both | gn-emi-escort |
| b306ef (162) / b306efc (162) | her death: slot 0 = 2, the cave-in shut, `amb=0`, the respawn, a second start | yes | gn-emi-fail |
| b306k (181) / b306kc (181) | Kernobee's walk: the accept, the follow, the exit lines, the end, the credit, the explosion | yes; the `trtR` / `trtlead` route of 23 spots is kept | gn-kernobee |
| b306kf (120) / b306kfc (120) | his death: `qlog done=-1`, the bomb gone, the respawn | yes | gn-kernobee-killed |
| b306kt (106) / b306ktc (106) | the 5-minute timer: 27745, both gone, the quest open, no "Thank you" | yes | gn-kernobee-timer |
| b306t (146) / b306tc (146) | Thermaplugg at rest, the pull, the door, face 3, the first bomb, 11511, 10101, two faces lit at +45 s, the button | yes; +45 s moved to +50 s (TP9, section 7) | gn-thermaplugg |
| b306te (131) / b306tec (131) | the evade: slot 1 = 2, the door, the face, the bombs gone, a second pull | yes | gn-thermaplugg-evade |
| b306tp (121) / b306tpc (121) | phase two and the death: the line, 11130, 11795, slot 1 = 3, the door, the faces | yes | gn-thermaplugg |
| ar07 (206, C++ only, from the time the scripts lived in the core) | Emi's event with `.aoedamage`, Kernobee's start; charges read by "Object is spawned.", `.quest status 2904` | partly: `.aoedamage` kills Emi's packs and her too in reach; `.gm visible on` hides One from the escort check | gn-emi-escort, gn-kernobee |
| a13 (149) | the punchographs B, C, D; Krok 1-2 with `module unload`, Krok 3 with it loaded | partly: the module switch is gone under; 3005-A never read | gn-punchographs |
| a13i3 (124) | a13 Krok 1-2 on i3 | the same | gn-punchographs |
| b231 (90) | the core's B231 guard: a module GO hook in an instance made while the module was unloaded logs one line and is skipped | yes, but it is a core test that needs the module switch by design; not a Gnomeregan mechanic | removed 2026-11-02 (maintainer: a flat card goes when its dungeon is done; the core guard test goes with it) |

Rewritten 8 (gn-emi-escort from b306e / b306ec / ar07 Krok 1; gn-emi-fail from b306ef / b306efc; gn-kernobee from b306k / b306kc / ar07
Krok 2; gn-kernobee-killed from b306kf / b306kfc; gn-kernobee-timer from b306kt / b306ktc; gn-thermaplugg from b306t / b306tc / b306tp /
b306tpc; gn-thermaplugg-evade from b306te / b306tec; gn-punchographs from a13 / a13i3), new 8, removed 19 (every old card but b231), kept
1 (b231; removed too on 2026-11-02, so all 20 are gone).

## 3. Gap classes (every E and U line)

- **E** (3): EM25 (Emi's scenes), KN14 (Kernobee's walk), TP11 (the bombs falling and following).
- **U** (9): KN11 (the group credit; One alone), KN12 (the walk's group loss; One alone), KF7 (the second hit on a corpse), TP17 (the slay
  yell; One never dies), TE5 (a reset without reaching home; needs a dead One), L5 (no path keeps IN_PROGRESS through a load), T7 (the
  Trigger has no AI), T13 (no Red Rocket spawned), X4 (areatrigger 1105, its use unknown).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), a level 60 warrior (the old cards' `.levelup` guards to 30 / 35 / 45 pass at 60), `.god on`
in the setup (the fights are read, not survived; `.god on` is a 1-HP floor, not an immunity). GM only for the setup and for reads (`.gm
on/off`, `.god on`, `.instance unbind 90`, `.go creature|creature id|object|xyz`, `.damage`, `.respawn`, `.additem`, `.quest
add|remove`, `.setskill`, `.unlearn`, `.debug instancedata`, `.gobject info|near`, `.list auras`, `.npc info`, `.npc aiinfo`, `.npc
summon`, `.modify hp`, `.aura` / `.unaura`), each that stands in for a player act marked `# FALLBACK`. A pull is One at `.gm off` 2 yd
from the unit; a click or a gossip is One at `.gm off` within 3 yd; Emi's event and Kernobee's walk run at `.gm off` (the escort checks
see the player; `.gm on` hides him from NEARBY_PLAYER-type checks). No bot. No item cast is planned (the punchographs' create spells and the
valve's credit are cast out of combat); if a later round adds one under melee, One takes Divine Shield first (`.aura 642`, premise `aura+
player 642`, `.unaura 642` after) and the minions are swept (`minion_sweep`) until none is in reach.

## 5. Card plan (16 cards, the whole of Gnomeregan)

| Card | Group | World | Steps | Measures | Est |
|---|---|---|---|---|---|
| gn-emi-escort | `Emi-Shortfuse` | both | Setup; Start; South; Blast; North; Grubbis | EM1-EM23, EM25, EM26 | 540 s |
| gn-emi-fail | `Emi-Shortfuse` | both | Setup; Start; Dies; Again; Lost | EM2, EM8, EM26, EF1-EF6 | 230 s |
| gn-kernobee | `Kernobee` | both | Setup; Accept; Walk; Exit; End | KN1-KN10, KN13, KN14 | 300 s |
| gn-kernobee-fuse | `Kernobee` | both | Setup; Accept; Exit; Fuse | KN1, KN7, KN8, KN13, KF3-KF5 | 200 s |
| gn-kernobee-killed | `Kernobee` | both | Setup; Accept; Killed; Respawn | KN1, KN13, KF1, KF2 | 150 s |
| gn-kernobee-timer | `Kernobee` | both | Setup; Accept; Wait | KN1, KN13, KF6 | 420 s |
| gn-thermaplugg | `Thermaplugg` | both | Setup; Rest; Pull; Faces; Button; Phase; Death | TP1-TP9, TP11-TP15, TP18, TP20, FB1 | 260 s |
| gn-thermaplugg-evade | `Thermaplugg` | both | Setup; Pull; Leave; Back; Again | TP1-TP3, TP5, TP20, TE1-TE4 | 200 s |
| gn-punchographs | `_events` | both | Setup; A; B; C; D; Engineering; No quest | EM26 (proof), PG1-PG6, PG8 | 260 s |
| gn-reload | `_dungeon` | both, i2 or i3 only | Setup; Done; Out; In; Reads; Control | EM26, TP18, TP20, L1-L4, X1, X2 | 240 s (+ the wait) |
| gn-fallout | `Viscous-Fallout` | any | Setup; Fight | VF1 | 60 s |
| gn-electrocutioner | `Electrocutioner` | any | Setup; Fight | EL1-EL3 | 70 s |
| gn-pummeler | `Crowd-Pummeler` | any | Setup; Fight | CP1-CP3 | 60 s |
| gn-ambassador | `Rares` | any | Setup; Fight | DA1-DA3 | 70 s |
| gn-alert-system | `_dungeon` | any | Setup; Alarm | MA1-MA3 | 60 s |
| gn-backup-system | `_events` | any | Setup; No quest; Valve; Lever | BS1-BS3 | 90 s |

"both" = a card whose rows differ between the worlds (the module's units, the instance's slots and objects); "any" = no module line and
no slot read. The lab runs every card on a C++ and a rows world either way. Known reds to expect on rows only: EM10 if Emi starts a fight
in a passive stretch (D2), EF3 if a summon outside 90 yd survives her (D6): rows defects then.

### 5.1 Card spec for `gn_cards.py`

Write `test-cases/Gnomeregan/gn_cards.py` on the pattern of `ZulFarrak/zf_cards.py` and `Sunken-Temple/st_cards.py` (their `wait_for`,
`pick`, `pick_alive`, `pick_foe`, `clear_target`, `gossip_read`, `hp_to`, `lab_proof`, `gm_kill`, `minion_sweep`, `reload_steps`) and
`Uldaman/uld_cards.py` (`reload_steps` with `RELOAD_UNLOAD_DELAY_MS` 20000, `GM_HIT = ".damage %d 1 585"`, `plain_boss`, `render`,
`write_card`, `update_map`, `retire`), `Wailing-Caverns/wc_cards.py` (`gated_dmg`, `kill_nearby`, `EC`), a41's Lua (`trtaccept`,
`trtfollow`, `trtq`, `trtwatch`) and the old b306 cards' own Lua, copied verbatim: `trttarget`, `trtopts`, `trtpick`, `trtheard`,
`trtfoes`, `trtkill(n, cmd)` (b306e), `trtstart`, `trtlead`, `trtleadsay`, `trtR` (b306k's 23 spots), `trtdrop`, `trtcount`. `OUTSIDE`,
`UNBIND`, `ENTRANCE` as in 1.3. Each card's `[card]`: `dungeon = "Gnomeregan"`, `suites = ["Gnomeregan"]`, `covers =
["modules/mod-gnomeregan/"]` (gn-backup-system: `["modules/mod-miscellaneous/"]`), `depends` = core module, `rows:Gnomeregan`,
`trt:crates/trt/`; `[env] party = ["One"]`, `group = false`. Quotes cite the row ids. Card text, step names and comments in English.
`retire` removes the 19 old cards (all but b231) and their `MAP.tsv` (lines 166-184) / `INDEX.md` (35, 36, 373, 564-579) entries; b231
and its lines (MAP.tsv 185, INDEX.md 428) stayed until 2026-11-02, when they were removed by hand the same way.

Rules every card keeps:
- Every Setup opens with the lint's lab proof (`{mark="ai"}`, `.npc aiinfo` at the card's unit, `wait 2`); the "both" cards' premise
  accepts `<C++ class>|CreatureEventAI` (gn-punchographs and gn-reload at Emi by a SETUP hop `.go creature 30136` and back).
- Every NPC aura is a `.list auras` read in the form `id: <spell> eff: 0 type: `; a faction is `.npc info` `Faction Template: N.`; npc
  flags `npcFlags: N.` (b306); a GO is `.gobject info` `GO State: N` (after `.go object <guid>` or a target by guid as b306t) or
  `.gobject near R` by name.
- Every slot is `.debug instancedata N` -> `Instance data N = V`, read after a `.gps` chat line inside the window; only slots 0 and 1.
  `.debug instancedata 0 3` is the only slot write (gn-reload), a FALLBACK quoted "Emi's event is gn-emi-escort's; this card reads the
  load".
- Every kill is an `until` on `UnitName('target')` first; a GM kill of a unit the card does not fight (Emi's packs, Grubbis) is marked
  FALLBACK; GM hits are `.damage N 1 585`, in steps small enough that an HP event fires at its mark (the client's percent rounds up: push
  to 48, not 50).
- A summon reaches a `.gm off` client about 3 s late: every pick of a summoned unit (6206, 6207, 7361, 6215, 7915, 6233, the Burning
  Servant) is a `pick_alive` loop or b306e's `trtkill` loop, never a single `TargetByName`.
- benilla `TargetByName` finds a unit by its guid's entry: a unit that changed entry is not found by its new name (B340); none does here,
  but no card picks a unit by a name its template does not carry.
- A non-selectable unit cannot become the target, so `face = "target"` does nothing on it (the Mekgineer Trigger, a fallen Walking Bomb
  in its fall): the eyes shots put the subject in front of the camera with no target, and no world-proof summon in front of it.
- `.gm on` hides One from NEARBY_PLAYER and escort checks: Emi's event, Kernobee's walk, every pull and every gossip run at `.gm off`.
- Minions' melee aborts a player's item cast (reason 0x23, ABORT_ON_DMG): before a click that casts (the punchograph options, the valve)
  One is out of combat and `minion_sweep` leaves nothing within reach; under melee One takes `.aura 642` (premise `aura+ player 642`,
  `.unaura 642` after). `.god on` only sets a 1-HP floor.
- benilla Lua has no `GetItemCount` (bags are scanned with `GetContainerNumSlots` / `GetContainerItemLink`) and no
  `GetNumGossipAvailableQuests`; `CheckInteractDistance` and `UnitIsDead` return 1 or nil.
- A creature group with AGGRO + EVADE together (flags 15, 1.15 T2) drags the group into evade: no `.combatstop One` within 40 yd of a
  living flags-15 pack; the setup hops land at spots cleared by `kill_nearby` first.
- `seen <entry>` fires when a unit enters the client's view or at its death, not on a later GM hop: every `seen` window opens at a mark
  set before the unit can appear, with One already in range.
- `.go xyz` keeps One's facing and ends a follow (b306k): a walk the card measures starts after the hop, and the hop's `o` is the walk's
  heading.
- The player walks into reach (3 yd) before every click and every gossip; the menus open out of combat.
- Every window is bounded by marks inside its step; every chat forbid has a chat line inside its window (a `.gps`); yells that reach
  only chat take `anchor_log = "chat"`.
- Triggered or self-cast spells (12159, 12158, 11542, 27745, 11511, 11795, 11130, 11504, 10870) are read as `X by Y`, not `start`.
- Premises are `premise=True`. The `.god on` One never dies: no slay yell is read.
- At most 5 new instances an hour per account: the lab spaces the 16 cards (section 7).

**gn-emi-escort** (EM1-EM23, EM25, EM26), timeout 1200
- Setup: new instance (`OUTSIDE`, `UNBIND`), `.go creature 30136` (SETUP hop), `kill_nearby` 30 yd, lab proof at Emi (premise E
  `npc_blastmaster_emi_shortfuseAI|CreatureEventAI`); `.npc info` (f0, premise `npcFlags: 1.`); `.debug instancedata 0` (premise `= 0`);
  `.gobject info` at 17633 and 6447 (premise `GO State: 1` both, cs0); `.modify hp 100000` on Emi (FALLBACK: the troggs killed her in
  i2-20261025-005739; `.modify hp` sets the maximum too, so it is set once here and never "healed").
- "Start": `.gm off`, walk into reach, `gossip_read` (g1: EM1), option 0 (mark `s1`), `.debug instancedata 0` and `.npc info` at s1+3
  (r1). Checks: EM1-EM5.
- "South": follow her (`trtfollow`, no hops past WP4), `wait_for` INTRO_2 (EM6) and HEAR_1 (h1, EM7); `.gobject info` at 17633 at h1+6
  (cs1, EM8); `trtwatch` from s1; pack 1 (mark `p1` at the first `seen 6207`), the forbid of EM10 in p1..p1+16, `trtkill(9, '.damage
  30000')` (FALLBACK, mark `kp1`), shot `pack1` from `.go xyz -527.0 -98.1 -155.3 90` plus a walk back (b306e); pack 2 and `wait_for`
  CHARGE_1 (ch1, EM11), `.gobject near 12` at ch1+2, shot `charge1`; pack 3 (p3, EM12): leave it alive 13 s with a `.gps` and a `.debug
  instancedata 0` inside (EM13's forbid), then `trtkill(2, ...)` (mark `h3`), `wait_for` CHARGE_2 in h3..h3+15.
- "Blast": `wait_for` BLOW_1_10, BLOW_1_5, BLOW_1 (b1); `spell 12159 by 7998` in b1..b1+3; `.gobject info` at 17633 at b1+4 (cs3); shot
  `blast1`; FINISH_1, LOOK_2, HEAR_2. Checks: EM14, EM15.
- "North": `wait_for` CHARGE_3 (EM16) with `.gobject info` at 6447 before (cn0) and at +3 (cn1); packs 4, 5 (Lua `bur`, EM17) and 6 by
  `trtkill`; `wait_for` CHARGE_4 (ch4, EM18), shot `charge4`.
- "Grubbis": `wait_for` BLOW_2_10, BLOW_2_5 (g3); `seen 7361 ` and `seen 6215 ` in g3..g3+12, Grubbis's line (EM19); pull Grubbis at `.gm
  off` (a7) and read EM20; shot `grubbis`; Grubbis by `gated_dmg` (FALLBACK, mark `gd`), Chomper by `kill_nearby`; `.debug instancedata
  0` at gd+3 (EM21); `wait_for` "Nice work!", "FIRE IN THE HOLE!", "Superb!" (EM22) with `spell 12158 by 7998`, `.gobject info` at 6447
  (cn2), `spell 11542 by 7998` (fw), shot `fireworks`; `.npc info` at fw+3 (r2, EM23). FERR from Setup.

**gn-emi-fail** (EM2, EM8, EM26, EF1-EF6), timeout 400
- Setup: as gn-emi-escort without the `.modify hp`.
- "Start": `.gm off`, option 0 (s1), EM2's read; follow to pack 1 (p1); wire `go~ 146086 state 1 -> 0` (mark `go`, EM8).
- "Dies": `.damage 5000 1 585` on Emi (FALLBACK: the troggs' job; mark `k2` at `hp- 7998 0/`); `.debug instancedata 0` at k2+0.3 (EF1);
  `.gobject info` at 17633 and 6447 at k2+2.5 (EF2); Lua `amb` at k2+5 (EF3).
- "Again": `.respawn` on her (FALLBACK, rs); `.npc info` at rs+3 and `gossip_read` (EF4); option 0 (s2), `.debug instancedata 0` at s2+3
  (EF5).
- "Lost": INTRO_1 heard, + 5 s, `.debug instancedata 0` (lp, premise 1); `.gm on`, `.go xyz -524.1 17.9 -156.4 90` (lo, FALLBACK: 157 yd
  from her spawn), a 2-yd walk; `.debug instancedata 0` at lo+6 (lx, EF6); `.go creature 30136`, Lua `emi=` (lg, EF6). FERR from Setup.

**gn-kernobee** (KN1-KN10, KN13, KN14), timeout 900
- Setup: `OUTSIDE` with o 1.571 (the walk's heading north, b306k), `UNBIND`, `.go creature 30135` (into the map, SETUP), `.go creature id
  7850` (the pool's spawned member; mark `k0`), lab proof at him (premise `npc_kernobeeAI|CreatureEventAI`), `.npc info` (KN1 premise).
- "Accept": `.gm off`, walk into reach, `trtaccept(2904)` (acc), `.npc info` at acc+3. Checks: KN1-KN4.
- "Walk": One walks 15 yd north (w); Lua at w+12 (`near follow`, `bomb near`); shot `walk`. Checks: KN5, KN6, KN14.
- "Exit": b306k's `trtR` / `trtlead` legs (FALLBACK: `.go xyz` hops under 100 yd each, said by `trtlead`; each next leg when he is within
  9.9 yd) to the exit spot -390.8 42.3 (mark `x`). Checks: KN7, KN8.
- "End": the hop `.go xyz -331 -3 -153 90` (end, FALLBACK as b306k), `trtq` at end+3, Lua at end+6. Checks: KN9, KN10. FERR from Setup.

**gn-kernobee-fuse** (KN1, KN7, KN8, KN13, KF3-KF5), timeout 600
- Setup and "Accept": as gn-kernobee.
- "Exit": the legs to the exit spot (x); One stays there (2 yd west of -390.8 42.3, 61 yd short of the end). Checks: KN7, KN8.
- "Fuse": hold to x+27 with `.gps` lines; `spell 27745 by` and `hp- 7850 0/` in x+18..x+25; `trtq` and Lua at x+27; F "Thank you" in
  x..x+27. Checks: KF3-KF5. FERR from Setup.

**gn-kernobee-killed** (KN1, KN13, KF1, KF2), timeout 400
- Setup and "Accept": as gn-kernobee; walk 15 yd so that he follows (w).
- "Killed": `.damage 5000 1 585` on him (FALLBACK, kd); `trtq` and Lua at kd+3 (KF1).
- "Respawn": `.respawn` (rs), `.npc info` at rs+3 (KF2). FERR from Setup.

**gn-kernobee-timer** (KN1, KN13, KF6), timeout 800
- Setup and "Accept": as gn-kernobee; walk 15 yd (the bomb comes: mark `t0` when Lua reads `bomb near=true`).
- "Wait": One stays, `.gps` every 30 s; `wait_for` `spell 27745 by` up to t0+320 (tx); Lua and `trtq` at tx+3; F "Thank you" t0..tx.
  Check: KF6. FERR from Setup.

**gn-thermaplugg** (TP1-TP9, TP11-TP15, TP18, TP20, FB1), timeout 600
- Setup: new instance, `.go creature 30139` (SETUP hop, t0), `kill_nearby` 40 yd, lab proof at him (premise
  `boss_thermapluggAI|CreatureEventAI`).
- "Rest": `.debug instancedata 1`, `.gobject info` at 6910 and the six faces (TP1 premises).
- "Pull": `.gm off`, pull (`.damage 1` + `CastSpellByName('Attack')`, mark `a`); the reads of TP2-TP8 in their windows; shot `bombs` at
  a+25; hold in melee to a+50 (`pick_alive`), the six faces at a+50 (TP9). TP12 in a..a+50.
- "Button": `.gm on`, `.go object 6748` (FALLBACK hop, as b306t), `.gm off`, walk into reach, click (bt), `.gobject info` at 11994 at bt+2
  (FB1); back into melee.
- "Phase": `hp_to` 48 % by `.damage 1500 1 585` steps, mark `p` on the line (TP13); hold in melee to p+21 (TP14, TP15).
- "Death": gated kill (d), `.debug instancedata 1` at d+3, `.gobject info` at 6910 and the six faces (TP18). FERR from Setup.

**gn-thermaplugg-evade** (TP1-TP3, TP5, TP20, TE1-TE4), timeout 500
- Setup and "Pull": as gn-thermaplugg to a+8 (TP1-TP3, TP5).
- "Leave": `.gm on`, `.go xyz` 80 yd out of the room (b306te's spot, mark `out`), wait 20 s, `.gm off`.
- "Back": `.go creature 30139` (bk), `.debug instancedata 1` at bk+3, `.gobject info` at 6910 and 11994 at bk+4, Lua bomb count at bk+5.
  Checks: TE1-TE3.
- "Again": a second pull (a2), TP2 / TP3 / TP5 again (TE4); the gated kill to leave the instance clean. FERR from Setup.

**gn-punchographs** (EM26 proof, PG1-PG6, PG8), timeout 600
- Setup: `.quest add 2930`, `.additem 9279` (FALLBACK: the White Punch Card is the quest's start item), `.unlearn 3959`, `.setskill 202 1
  300` (FALLBACK, a13); `.go xyz` 3 yd from 32374 on map 0 (SETUP hop; 3005-A stands outside).
- "A": `.gm off`, `gossip_read` (E `opts=1`), option 0 (pa), bag scan at pa+3 (PG1, PG8).
- "B": new instance, `.go creature 30136` and the lab proof at Emi (premise as gn-emi-escort), `.go object 29116` (SETUP hop), walk into
  reach, `gossip_read`, option 0 (pb), bag scan (PG2).
- "C": `.go object 31904`, the same (pc), bag scan, `gossip_read` again E `opts=0` (PG3).
- "D": `.go object 32381`, Lua `acq` / `eng` (E `acq=1 eng=0`), option 0 (pd), bag scan E `bag 9316=1` (PG4).
- "Engineering": `.additem 9327`; at Engineering 1 E `eng=0`; `.setskill 202 160 300`, E `eng=1`; the option (4031), E `eng=0` after
  (PG5).
- "No quest": `.quest remove 2930`; at 31904 E `opts=0` (PG6). FERR from Setup.

**gn-reload** (EM26, TP18, TP20, L1-L4, X1, X2), timeout 600; i2 / i3 only (`reload_steps`)
- Setup: new instance, lab proof at Emi (premise as gn-emi-escort), `.debug instancedata 0 3` (FALLBACK as quoted above; premise read `=
  3` at once), `.go creature 30139`, lab proof at him.
- "Done": `.gm off`, pull and gated kill of Thermaplugg (d), `.debug instancedata 1` at d+3 (TP18's slot read).
- "Out": `OUTSIDE` by foot through 322 is too far: `.go xyz -312.2 -4.6 -148.7 90` (SETUP hop into 322's radius, mark `out`), `.gps` at
  out+3 (X2); the unload wait (20 s + 10 s).
- "In": `ENTRANCE` through 324 (`.go xyz` onto 324's box on map 0, mark `in`), `.gps` at in+2 (X1).
- "Reads": `.debug instancedata 1` and `0` at in+5 (L1, L2); `.go creature 30136`, `.npc info` (L3); `.go creature 30139`, the target read
  (L4); `.gobject info` at 6910 (L6, a note, no clause).
- "Control": a marker line in the log and the reload control step of `reload_steps`. FERR from Setup.

**gn-fallout** (VF1), timeout 300
- Setup: new instance, `.go creature 30137` (SETUP hop; he walks a path: `pick_alive` until targetable), `kill_nearby` 30 yd.
- "Fight": `.gm off`, pull (a), melee to a+24, reads; gated kill.

**gn-electrocutioner** (EL1-EL3), timeout 300
- Setup: new instance, `.go creature 30133`, `kill_nearby` 30 yd.
- "Fight": `.gm off`, pull (a), melee to a+34, reads; gated kill.

**gn-pummeler** (CP1-CP3), timeout 300
- Setup: new instance, `.go creature 30121`, `kill_nearby` 30 yd.
- "Fight": `.gm off`, pull in melee (a), hold to a+23, reads; gated kill.

**gn-ambassador** (DA1-DA3), timeout 300
- Setup: new instance, `.go creature 590004`; `TargetByName('Dark Iron Ambassador')`; if he is not there (the pool gave the Agent), `.npc
  summon 6228` (FALLBACK, quoted "the pool's 30 %", DA4) — its spawn event casts Frost Armor as the spawned one does; `.list auras` at
  him (DA1).
- "Fight": `.gm off`, pull (a), melee to a+8, reads (DA2, DA3), the Servant by `kill_nearby`; gated kill.

**gn-alert-system** (MA1-MA3), timeout 300
- Setup: new instance, `.go creature id 7849` (SETUP hop to the first spawn), `kill_nearby` 20 yd sparing 7849.
- "Alarm": `.gm off`, pull (a), `trtwatch`; reads in a..a+12 with `pick_alive('Mechanized Sentry')`; the sentries and the alert by
  `kill_nearby` (FALLBACK).

**gn-backup-system** (BS1-BS3), timeout 300
- Setup: new instance, `.go xyz` 3 yd from 5015102 (SETUP hop), `kill_nearby` 30 yd.
- "No quest": `.gm off`, `gossip_read` at the valve E `opts=0` (BS3).
- "Valve": `.quest add 40856`, `gossip_read` E `opts=1`, option 0 (v1), `trtq` at v1+2 (BS1).
- "Lever": `.go xyz` 3 yd from 5015104 (SETUP hop), the same (v2, BS2).

## 6. Open SELECTs (the lab, read-only)

The questions are in the port notes; the answers go to
the port notes and then to a section 6.1 here. Points, in short:

1. `creature_template` (`ai_name`, `script_name`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `gossip_menu_id`, `spell_list_id`)
   of 7998, 7850, 7897, 7800, 7915, 7361, 6215, 6206, 6207, 13876, 7079, 6235, 6229, 6228, 7849, 6233 on each world: which carry the
   package.
2. `instance_data_slot` WHERE `map` = 90; `map_template` 90 `script_name` per world.
3. `conditions` 230000, 230121, 230126, 230130, 43001, 800010, 10035004, 10901348, 901301-901371 per world (the INSERT IGNORE entries
   another package may have written first).
4. `gameobject` 6910, 9593, 9265, 11994, 6388, 6755, 28327, 6447, 17633, 3997157-3997160, 12003, 14139 (state, spawntime, flags);
   `gameobject_template` 142207, 90858, 144065, 146085, 146086 (type, data0, flags): the door's and the Workshop Door's rest state.
5. `creature` 30136, 30139, 30133, 30121, 30137, 590004, 30132 and every 7849 spawn (guid, position, spawntime); `pool_template` /
   `pool_creature` 9001, 9002.
6. `quest_template` 2904, 2930, 40856 (`MinLevel`, `RequiredRaces`, `RequiredMinRepFaction`, `SrcItemId`, `ReqCreatureOrGOId1-4`,
   `ReqCreatureOrGOCount1-4`) and their `creature_questrelation` / `creature_involvedrelation` / `gameobject_*relation`.
7. `creature_ai_events` / `_scripts` of 7998, 7850, 7800, 7915, 7849, 6235, 6229, 6228, 7079 per world (the timers of 1.12; that the dormant
   780001-780006 are gone on the rows world).
8. `script_waypoint` 7998 against `creature_movement_template` 7998 (the C++ path and the rows path the same); `creature` 30136
   `movement_type`.
9. `areatrigger_template` / `areatrigger_involvedrelation` / `areatrigger_scripts` for 1105.
10. `creature_movement_template` 7361, 6215 (Grubbis's and Chomper's paths).
11. `broadcast_text` 6177 and 4142 (the Electrocutioner's and the alert's yells), 799100-799151 (the exact chat lines, both worlds).
12. `spell_template` 10870 (`EffectMiscValue1`: the Burning Servant's entry), 11512, 11525, 11528, 11545, 4031 (cast time), 11504.
13. `gossip_menu` / `gossip_menu_option` 30113, 30114 (the valve's and the lever's texts) and `quest_template` 40856's objectives.
14. `creature_spells` 70790, 62350, 62290, 62280 (the windows of 1.12).
15. `gameobject` WHERE `id` = 103820 (any map): the Red Rocket's spawns.

`Instance.UnloadDelay` is known (20000 on i2 / i3, 1800000 on i1 / w1 / w2): no SELECT.

## 7. Notes for the first runs (guesses, said)

- EM10 / D2: on rows Emi has no combat movement and no melee in the passive stretches; whether EventAI still sends an attack start when a
  trogg hits her is not read. If a rows run shows `attack start by 7998` in p1..p1+16 beside a green C++ run, it is a rows defect (D2).
- EM13: the hold reads that her timeline waits while she has a victim; in the C++ she can take a victim only after WP13 + 10 s (the passive
  phase 13 ends at pack 3). If pack 3 does not engage her, the forbid holds for another reason (the timeline's 11 s); the window is the
  old card's and was green on both.
- EM4: b306ec never read the faction; the C++ sets 113 (`gn:329`): the read is new on C++.
- EF6 / D1: EF6 reads the escort base's 100 yd (`ScriptedEscortAI.cpp:17`; the module leaves `m_MaxPlayerDistance` as it is) at 157 yd
  only; the exact edge is not read. One leaves 13 s after the second start, past the C++'s leftover first check (0-5 s after the start
  at + 9.5 s) and the rows' first (+ 10.5 s), so both modes fail within 5 s of the port.
- KF6: in the C++ the 5-minute timer runs from the bomb's arrival (step 1 -> 2); in the rows 785006 runs in the follow phases. If the rows
  timer starts at the accept instead, the window t0+290..t0+320 still holds (the bomb comes within seconds).
- KF6: settled by the Opus review (9.1): `DisappearAndDie` kills by `SetDeathState(JUST_DIED)`, which never calls the AI's `JustDied`
  (`Creature.cpp:3288`, `:1991`), so the C++ leaves the quest open (`qlog done=nil`), as b306ktc read.
- TP9 / D16: one Activate Bomb by a+15, a second by a+32, a third by a+49; the chance that every pick hits the already lit face 3 is
  about (1/6)^3 on both worlds. A red TP9 on one run is re-run once before it is called.
- TP14 / D17: the C++ first area knock comes on the phase-one timer's leftover (0-20 s); the rows at 1-20 s: the window p..p+21.
- L6: after a load the Final Chamber door stands in its base state on both worlds although Thermaplugg is dead; whether state 1 is open
  or shut for this door (data0, section 6 point 4) decides if it is a defect (module defect 13).
- gn-punchographs: settled (9.1): the create spells are instant; 4031's castingTimeIndex 14 is 3000 ms; the card waits 5 s after it.
- gn-reload: the geometry is settled from base `areatrigger_template` (9.1): 322 is a sphere of 14 yd at -312.2 -4.6 -148.7 (map 90),
  the entrance landing -329.1 -3.2 lies 16.9 yd from its centre, outside it; 324 is a sphere of 10 yd at -5161.3 939.6 258.3 (map 0),
  the exit landing -5162.6 927.8 lies 11.8 yd from it, outside it. Each `walk_to` aims at the centre: about 3 yd and 2 yd into the
  sphere. Left for the run: that the benilla client sends the areatrigger on a walk (`wx`/`wi` read it before any GM port).
- gn-alert-system: which of the three alert spawns has no pack around it is not read; the setup takes the first and sweeps.
- The 16 cards make 16 new instances: settled (9.1), no spacing needed. Every new instance is entered with `.gm on`, and a GM is exempt
  from the 5-an-hour limit (`MapManager.cpp:240`, `Player::CheckInstanceCount`); gn-reload's walk-in re-enters an instance already counted.
- A `creature_ai_*` change on a lab world needs a world restart before the next run (trt `type5-skip-missing` README).

## 8. Coverage check (Opus, 2026-11-02)

Board task GN1 box 1. An independent inventory of map 90 from the base SQL and the updates: every `creature` entry with a script name, an
EventAI, a spell list, a path, a group or a pool; every `gameobject` with a script, lock, trap or state; `areatrigger_teleport` and
`areatrigger_template` on map 90; the quests that start, end or count on a map-90 unit or object; the gossip menus of 7998, 9676 and
the punchographs; against the module C++ (6 names), mod-miscellaneous' two GO scripts and the d6 as_rows package at e2eb44b78.

### 8.1 Every row to its card

| Card | Rows |
|---|---|
| gn-emi-escort | EM1-EM23, EM25, EM26 |
| gn-emi-fail | EM2, EM8, EM26, EF1-EF6 |
| gn-kernobee | KN1-KN10, KN13, KN14 |
| gn-kernobee-fuse | KN1, KN7, KN8, KN13, KF3-KF5 |
| gn-kernobee-killed | KN1, KN13, KF1, KF2 |
| gn-kernobee-timer | KN1, KN13, KF6 |
| gn-thermaplugg | TP1-TP9, TP11-TP15, TP18, TP20, FB1 |
| gn-thermaplugg-evade | TP1-TP3, TP5, TP20, TE1-TE4 |
| gn-punchographs | EM26, PG1-PG6, PG8 |
| gn-reload | EM26, TP18, TP20, L1-L4, X1, X2 |
| gn-fallout | VF1 |
| gn-electrocutioner | EL1-EL3 |
| gn-pummeler | CP1-CP3 |
| gn-ambassador | DA1-DA3 |
| gn-alert-system | MA1-MA3 |
| gn-backup-system | BS1-BS3 |
| none (M) | EM24, EM27, EM28, EF7, KN15, TP10, TP16, TP19, FB2-FB4, PG7, VF2, DA4, L6, L7, T1-T6, T8-T12, T14, T15, X3 |
| none (U) | KN11, KN12, KF7, TP17, TE5, L5, T7, T13, X4 |

### 8.2 Verdict per card

| Card | Verdict |
|---|---|
| gn-emi-escort | b306e's reads kept, the faction now on both, one card for both worlds |
| gn-emi-fail | b306ef's reads kept |
| gn-kernobee, gn-kernobee-killed, gn-kernobee-timer | b306k / kf / kt's reads kept, the twins gone |
| gn-kernobee-fuse | new: the fuse's failure was never read |
| gn-thermaplugg | b306t and b306tp in one instance; TP9 at a+50; TP12 and the bombs' shot new |
| gn-thermaplugg-evade | b306te's reads kept |
| gn-punchographs | a13's reads without the module switch, plus 3005-A and the no-quest case |
| gn-reload | new: the module's save and Emi's flags after a load |
| the six "any" cards | new; base rows and mod-miscellaneous, the whole dungeon |

### 8.3 Facts the check corrected

- Emi does fail on a lost player in the C++: the escort base calls her `JustDied` and `ResetEscort` (`ScriptedEscortAI.cpp:306-325`), as
  the rows header (1) says; only the distance and her end (home or gone) differ (D1).
- Emi's faction 113 while she works is the C++ too (`gn:329`), not a rows-only value (b306e read it on rows only).
- The module README (README:37-46: "no row names 11511 or 11795", "Thermaplugg stays C++") is stale: the d6 rows cover him
  (`rows:191-205`, `:244-249`).
- 11504 is not dead in the game: the base EventAI 791501 casts it; only the module constant `SPELL_WALKING_BOMB_EFFECT` is unused.
- 3005-A stands on map 0, outside; no old card read it.
- The Red Rocket 103820 has no base spawn on map 90: slot 0 DONE's respawn (`inst:146-150`) does nothing.
- Areatrigger 324 is the entrance, not an exit; the C++ names it `TRIGGER_GNOME_EXIT` and never uses it; Kernobee's end is a fixed point
  2 yd from 324's landing.
- The rows comment of 799855 (`rows:373`) says "Who dares disturb Grubbis?" while its text is 799123 "We come from below! You can never
  stop us!" (the C++ SAY_GRUBBIS_SPAWN): the comment only.

### 8.4 Rows defects and module defects

EM16 on rows was a rows defect (update 20261117110000 left WP15's departure, CHARGE_3 and the north open at 799845 d43,
1 s after pack 4 at d42; the C++ leaves on the next update); it is closed by update 20261117220000 (pack 4 at 799845 d43, the departure at 799857). D2 (Emi's passive stretches) and D6 (the 90 yd despawn) become rows defects if their clauses go
red on rows. D1, D3-D5, D7-D20 are the divergences the rows header accepts (`rows:17-58`).

Module defects (C++, for a separate module task):

1. `inst:29-36`: the constructor leaves `m_uiAlarmABomb2600GUID` uninitialized; Kernobee reads it through `GetData64` (`gn:820`).
2. `inst:71-72`, `:113-139`: `m_lExplosiveCharges` holds raw `GameObject*` from `OnObjectCreate` and is read at the event's start: a
   charge unloaded in between leaves a dangling pointer; if a cave-in is not loaded the charges stay unsorted and the list is never
   cleared (every charge guid stays 0: no charge appears).
3. `inst:233-251`: `Load` does not refill `strInstData`; a save before the next DONE write would store an empty string (whether the core
   saves then is not read here).
4. `gn:146-148`: Emi's `JustSummoned` dereferences `m_pInstance` unchecked; `gn:163-165`: Chomper joins the result of
   `FindNearestCreature(7361, 10)`, which can be null.
5. `gn:814-832`: Kernobee's `StartQuest` casts `GetInstanceData()` C-style and dereferences it unchecked, with an assignment inside the
   `if`; `bombGuid` is uninitialized until then; without the bomb steps 5, 6, 3 and 4 do nothing and he never despawns; after step 3
   `JustDied`'s `QuestReset` (step 0) is overwritten by step 4, which hits the corpses again (`gn:776-791`).
6. `tp:240`, `tp:249`: unchecked C-style casts of `GetInstanceData()` in the dummy effect and the button's `GOHello` (the B231 hazard,
   guarded by the core since; b231 was its card, removed 2026-11-02).
7. `tp:207-215`: a Walking Bomb is summoned at x = y = 0 when the face's GO is not loaded.
8. `pg:19-20` (and the three like it): two `SEND_GOSSIP_MENU` per hello; the 1753-1756 texts are sent and overwritten at once.
9. Dead code: `SPELL_WALKING_BOMB_EFFECT` 11504 (`tp:40`), `TRIGGER_GNOME_EXIT` 324 (`gn:617`), `aKernobeePositions[2]` (only in the
   commented `gn:759`), the commented charge summons (`gn:383-385`), `memset` on floats (`tp:73`), the lock flag "doesn't work here"
   (`inst:196-197`), the Red Rocket list with no spawn (`inst:62-63`, `:146-150`).
10. `tp:78-81`: the slay yell on every kill, pets and NPCs too.
11. README:37-46 stale (8.3).
12. `tp:83-89`: his death leaves the Walking Bombs (the list cleared, no despawn); the rows copy it.
13. `inst:74-75`: after a load the Final Chamber door is a fresh object in its base state even with Thermaplugg dead (both worlds;
    section 6 point 4 and section 7 decide whether it shuts the chamber).
14. `gn:712-720`: Kernobee's 5-minute expiry ends the walk without failing the quest: 2904 stays open with no way to finish it until he
    respawns (the rows keep it, Q2).

Data notes (base, both worlds): the Mechanical Mailbox spawned twice at one spot (16565, 38975).

### 8.5 Rules carried in from the ZF, ST and MA reviews

| Lesson (source) | In this spec |
|---|---|
| a card tests only its own mechanic (BFD 9.1, ZF 8.5) | Emi's packs and Grubbis by GM in gn-emi-escort (FALLBACK); Thermaplugg's kill in gn-reload is the load's setup |
| a world premise accepting either line (RFK 9.1) | every "both" card |
| the lone level 60 warrior One (SFK 9) | `.god on`; KN11, KN12 U |
| NPC auras by `.list auras`, the form `id: S eff: 0 type: ` (RFK 9.1) | DA1 |
| walk into reach before a click (RFK round 2) | the menus, the buttons, the punchographs, the valve |
| spell-form GM hits `.damage N 1 585`, small steps; push to 48 (ZF 7) | every gated kill and `hp_to`; TP13 |
| windows bounded by marks inside their step; chat-only lines take anchor_log chat (SFK 9) | `s1`, `h1`, `p1`-`p6`, `ch1`, `h3`, `b1`, `g3`, `gd`, `fw`, `acc`, `w`, `x`, `end`, `a`, `p`, `d`, `bk`, `in` |
| the lint's lab proof opens every Setup (SFK 8.5) | every card |
| at most 5 new instances an hour (BFD round 2) | section 7: 16 instances |
| a load inside a card through the unload delay, a marker and a control step (uld-, zf-reload) | gn-reload |
| only slots the C++ `GetData` answers (ZF) | 0 and 1 |
| a summon reaches a GM-off client about 3 s late: pick in a loop (ST 9.2) | every summoned unit by `pick_alive` or `trtkill` |
| `.gm on` makes a player invisible to NEARBY_PLAYER conditions (ST 9.2) | Emi's event, Kernobee's walk and every pull at `.gm off` |
| GM `.damage` in spell form passes immunity; probe with `.cast <id> triggered`, read `Immune` (ZF 9.3) | no immunity read planned; the rule in 5.1 |
| benilla Lua has no `GetItemCount` and no `GetNumGossipAvailableQuests` (ST 9.3) | bag scans in gn-punchographs |
| a creature group with AGGRO + EVADE together drags the group into evade (ZF 9.3) | 1.15 T2; no `.combatstop` near it |
| quests may need reputation, `.modify rep` (ST 9.3, rep 910) | section 6 point 6; none known |
| `seen` fires on entry or at death, not on a later GM hop (ST 9.3) | `seen` windows open before the unit can appear |
| mobs that follow the player interrupt casts: minion sweep (ST 9.3) | `minion_sweep` before every reading hold and every casting click |
| no `.go` past a door the card has not opened (feedback "card plays like a player") | the Thermaplugg hop past the Workshop Door is marked SETUP (section 6 point 4) |
| minions' melee aborts a player's item cast (0x23, ABORT_ON_DMG); sweep and give One `.aura 642` (premise `aura+ player 642`, `.unaura 642` after); `.god on` is only a 1-HP floor (ST round 4) | section 4 and 5.1; no item cast under melee planned |
| benilla `TargetByName` finds a unit by its guid's entry, not a changed entry's name (B340, ST round 4) | 5.1; no unit here changes entry |
| a non-selectable unit cannot become the target, `face = "target"` does nothing; eyes shots with the subject in front, no target, no world-proof summon in front (ST round 4) | the shots `pack1`, `charge1`, `blast1`, `grubbis`, `fireworks`, `walk`, `bombs` |
| a Windows module dll that calls core API the old exe did not export needs the rebuilt mangosd.exe beside it (ST round 4, ZF4) | section 7 for the lab: mod-gnomeregan's dll and the exe go together |
| an escort's timeline holds while the NPC has a victim (the C++ OOC phases, the rows 'G28') (GN) | EM13 |
| `.go creature id <entry>` from inside the map picks a pool's spawned member; `.go xyz` keeps the facing and ends a follow (b306k) | the Kernobee cards |

### 8.6 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every M row names a read a wrong world or a broken script changes (a slot value, a line, a `seen`, a cast, a GO state, a flag, a quest state); the F clauses (EM8's early open, EM10, EM13, TP1's faces, TP18's faces, KF5, KF6's "Thank you", PG3's second read) fall on a script that fires too eagerly |
| 2. GM-set vs played | played: the menus, Emi's whole event, Kernobee's accept and walk, the pulls, the buttons, the punchographs, the valve, the walk out and in. GM-set: the packs' and Grubbis's kills, Emi's HP, the legs of Kernobee's lead, his death in gn-kernobee-killed, the respawns, slot 0 = 3 in gn-reload, the punch cards and the skill, the Ambassador's summon |
| 3. places a player cannot reach | none: every hop is to a spawn or a point a player walks to; the Thermaplugg hop is marked SETUP |
| 4. which world | the lab proof premise in every "both" card |
| 5. shortcut kills | every boss to its windows in melee, then a gated kill; Emi's packs by `trtkill` once their reads are taken |
| 6. anchored windows | every window hangs on a mark set by the act or a `wait_for` (`s1`, `h1`, `p1`, `ch1`, `b1`, `g3`, `gd`, `acc`, `x`, `end`, `t0`, `a`, `p`, `d`, `bk`), not on counted seconds from Setup |
| 7. scaled | nothing scaled (the 5-minute timer is waited in full) |
| 8. what the card does not see | the three E shots and the nine U rows |
| 9. console errors | FERR from Setup in every card |
| 10. staleness | `depends` = the module, `rows:Gnomeregan`, `trt:crates/trt/` |

## 9. Review

### 9.1 Opus review (GN1 box 2, 2026-11-02)

The builder's `gn_cards.py` (df97671aa: 16 cards; b231 was the old card, kept then and removed on 2026-11-02) was read against these sources:
- sections 1-8 of this sheet;
- the lab’s answers (the port notes `## Resolution`, the port notes);
- the gaps checklist (`agent-wiki/gaps-checklist.md`) and the card rules carried in 8.5;
- mod-gnomeregan `src/` (`gnomeregan.cpp`, `boss_thermaplugg.cpp`, `instance_gnomeregan.cpp`, `gnomeregan_punchograph.cpp`,
  `gnomeregan.h`), mod-miscellaneous `random_scripts_3.cpp:6256-6335` (valve and lever), all read only;
- the core: `Player.cpp` (`SetGameMaster`, `TeleportTo`), `Creature.cpp` (`DisappearAndDie`, `DoFlee`), `ScriptedFollowerAI.cpp`,
  `AccountMgr.cpp` / `MapManager.cpp` (the instances-per-hour limit);
- the base dumps (`creature_ai_scripts` / `creature_ai_events` 7849, `creature_spells`, `spell_template` cast times,
  `broadcast_text` 1150, `areatrigger_template` 322 / 324, `areatrigger_teleport`, `mangos_string` 101).

The fixes are in the generator, and the cards were regenerated from it (none is hand-made; `gn_cards.py --check` covers all 16):
- lint-cards: the 16 gn-* cards clean; the 2 errors and 2 warnings were b231's (removed 2026-11-02);
- `play --dry`: ok on all 16;
- `cases list --index`: clean (the zf-pyramid ", CR16" kept).

**Findings fixed**

1. gn-thermaplugg, Button (FB1). `.gm on` before the hop to the button took One off every threat list
   (`Player::SetGameMaster` -> `setOnlineOfflineState(false)`, `CombatStopWithPets`). With no other target he evades:
   `JustReachedHome` sets FAIL, opens the door and darkens every face. So FB1's "face goes dark" was passed by the evade, not by
   the button, and the Phase step was a second pull.
   - The hop is now `.go object 6748` as a player (a near teleport only calls `CombatStop`; the threat list stays and he chases).
   - Two premises: slot 1 = 1 (the fight is still on) and `GO State: 0` on face 11994 right before the click.
   - Phase has no hop back: One attacks where he stands, and the hold walks him in.
2. gn-thermaplugg, TP9 (two faces lit). The faces were read at about a+36, where only two Activate Bomb casts are sure
   (10-15 s, then every 12-17 s), so a repeat of the same face failed the read about 2.8 % of the time. The wait is now 31 s:
   the reads start at a+50 or later, after three casts, (1/6)^3 = 0.5 %.
3. gn-thermaplugg-evade, TE1. The card turned GM on before leaving, and that alone made him evade. One now leaves as a player
   (the GM fallback marked); GM goes on only for the return.
4. gn-alert-system, MA1-MA3.
   - MA3's `flees` could never match: command 47 goes through `Creature::DoFlee`, broadcast 1150
     `%s attempts to run away in fear!`. The read is now that text.
   - MA1: the Flare 1543 is 784904 at 4.8 s; the window a..a+5 was on its edge, now a..a+9.
   - The hand offsets `a+6` are gone: a mark `a6` after a 5.5 s wait anchors the Sentries (784905, 6.8 s, mn 2) and the flee
     (784906, 7.0 s).
5. gn-ambassador, DA3. Fireball 9053 has a 3 s cast (castingTimeIndex 14), so the window a+4..a+8 could catch only the first
   cast's result. Now `start 9053 by 6228` mn 2 in a..a+9.
6. gn-kernobee, Walk. b306k's walk premise was lost with `step_back`: with One's back to a wall, "he follows near" passes without
   a walk. The trt log line `step back 15.0 yd` is a premise again, and `blocked after 0-4 yd` a premise forbid (cannot judge, not
   red).
7. gn-backup-system, BS3. Without quest 40856 incomplete, `GOHello` sends no menu at all and returns true
   (`random_scripts_3.cpp:6256-6266`). The No quest step now reads `bs0 frame=0`.
8. gn-reload, X1. The `.gps` read now has `Map: 90 (` with `literal` (the `Have height data (Map: .. VMap: ..)` tail; the MA rule).
9. Quotes and headers.
   - gn-kernobee-timer, KF6: the C++ path ends in `DisappearAndDie` -> `SetDeathState`, which never calls JustDied
     (`Creature.cpp:3288`), so the quest stays open. The C++ clock starts at the bomb within 10 yd of him (`gn:695-711`); t0 is
     earlier, so the forbid to t0+285 holds.
   - gn-punchographs: 4031 casts 3 s (castingTimeIndex 14 = 3000 ms); the 5 s wait standing still covers it.
10. SHEET: the 1.1 HP column takes the lab’s point 1; rows MA1-MA3, DA3, BS3, X1, KN5, FB1 and TE1 rewritten (marked "Opus 9.1");
    the section 7 notes settled where the code answers them.

**Per card**

| Card | Verdict |
|---|---|
| gn-thermaplugg | fixed (findings 1, 2); C++ and rows |
| gn-thermaplugg-evade | fixed (3) |
| gn-alert-system | fixed (4) |
| gn-ambassador | fixed (5) |
| gn-kernobee | fixed (6) |
| gn-backup-system | fixed (7) |
| gn-reload | fixed (8) |
| gn-kernobee-timer | quotes fixed (9); clauses unchanged |
| gn-punchographs | header fixed (9); clauses unchanged |
| gn-emi-escort, gn-emi-fail | accepted as built |
| gn-kernobee-fuse, gn-kernobee-killed | accepted as built |
| gn-fallout, gn-electrocutioner, gn-pummeler | accepted as built |

**The builder's guesses, judged**

| Guess | Ruling |
|---|---|
| KF6: the C++ timer's origin and the quest after `DisappearAndDie` | resolved from the C++ (finding 9) |
| 4031's cast time against the 5 s wait | resolved: 3 s (finding 9) |
| gn-reload: the trigger geometry | resolved: 322 is a 14 yd sphere, the entrance landing 16.9 yd off; 324 a 10 yd sphere, the exit landing 11.8 yd off |
| five instances per hour across 16 cards | resolved: `CheckInstanceCount` exempts a GM and every card enters under `.gm on`; no spacing |
| the backup valve without the quest | resolved: no menu (finding 7) |
| EM4: the faction read after SAY_START | accepted: faction 113 is set at op+1 and read at about op+7 |
| EM10 / D2 on rows: whether EventAI sends attack start | first run |
| EM13: pack 3 engages her within 11 s (else CHARGE_2 at p3+11; phase 14 is not passive) | first run |
| Kernobee covers 65+ yd inside the 20 s fuse (End step) | first run |
| `step_back` into a wall | first run; now a premise (finding 6) |
| TP9 / D16: the same face lit three times | 0.5 % left (finding 2) |
| TP14 / D17 | accepted: the window holds |
| he chases One to the button after a player `.go` | first run; the slot-1 and face premises guard it (finding 1) |
| the benilla client sends areatriggers 322 / 324 on a walk | first run; the GM fallback is marked |
| gn-alert-system: which spawn has no pack | first run; the setup takes the first and sweeps |
| the valve / lever click from the `.go object` landing | first run |

**the lab’s answers folded in**
- Point 1: the 1.1 HP column now matches health_max (Emi 923, Kernobee 985, Thermaplugg 19063, Fallout 8099, Electrocutioner 9716,
  Pummeler 13716, Ambassador 5734, Alert System 83).
- Point 7: the Alert System's rows 784902-784906 give the times MA1-MA3 now read (finding 4).
- Point 12: 4031's castingTimeIndex 14 on both worlds (finding 9); 9053's 14 is from the base `spell_template` (finding 5).
- Point 13: the valve's and the lever's menus (finding 7).
- Point 14: the Electrocutioner's, the Pummeler's and the Ambassador's spell lists match EL1-EL3, CP1-CP3 and DA1-DA3.

**First-run notes for the lab**
- gn-thermaplugg: a red premise on the Button step (slot 1 or face 3) means he did not chase the player hop; that is a card
  question, not a world defect.
- gn-thermaplugg-evade: whether the walk out through areatrigger 324 works (the fallback is marked).
- gn-kernobee: a `blocked after` premise means a wall behind One; rerun from another spot. The End step's 65 yd inside the fuse
  is a guess.
- gn-emi-escort: EM10 on rows and EM13's pack-3 timing are first-run reads.
- gn-reload: i2 or i3 only (Instance.UnloadDelay 20000), C++ and rows.

**M rows no card reads (30)**

EM24, EM27, EM28, EF7, KN15, TP10, TP16, TP19, FB2-FB4, PG7, VF2, DA4, L6, L7, T1-T6, T8-T12, T14, T15, X3. The U rows (KN11,
KN12, KF7, TP17, TE5, L5, T7, T13, X4) are not played either. The reasons are in their rows.

**World split for the lab**
- C++ world and rows world, each once: gn-emi-escort, gn-emi-fail, gn-kernobee, gn-kernobee-fuse, gn-kernobee-killed,
  gn-kernobee-timer, gn-thermaplugg, gn-thermaplugg-evade, gn-punchographs (the rows world needs `gnomeregan_as_rows.sql`).
- i2 and i3 only, C++ and rows: gn-reload.
- Any world (base rows only): gn-fallout, gn-electrocutioner, gn-pummeler, gn-ambassador, gn-alert-system, gn-backup-system
  (mod-miscellaneous loaded).

### 9.2 Round r51 (the lab’s first lab round, 2026-11-02)

Runs w1/w2-20261102-024225, i1-20261102-024249, i2-20261102-024251, i3-20261102-024246; the reruns r53 (w1/w2-20261102-031357,
i3-20261102-031419) folded in. All on the old rows (gn-rows, trt 35e8f300, built and not applied). Fixed in `gn_cards.py`; each
red is a card defect unless it says rows.

| card / clause | world | cause | fix |
|---|---|---|---|
| gn-thermaplugg, gn-thermaplugg-evade, gn-reload: Pull / Done premise `attack start by 7800 on player` (cannot judge) | w1, i2, i3; evade w1 (rows) and i2 | the Setup's tidy turns GM off at his spawn: `.gm off` pulls him (w1 03:14:47 "Usurpers!"), `.combatstop` drops him and he takes One again 1 s later (03:14:59, a second yell); the Pull's mark comes after both, so no attack start is in a..a+14. Nothing else stands in his room (the tidy killed only a Walking Bomb) | no tidy at Thermaplugg (One stays a GM through the Setup); the Pull / Done is `engage` (the mark, then `.gm off` pulls him, the GM hit the fallback) |
| gn-electrocutioner, gn-ambassador: Fight premise (cannot judge) | i2, w2 | the same: the tidy's `.gm off` pulled the boss before the Fight's mark | the Fight opens with a `.gm on` hop to his spawn (he evades home), then `engage` (the Maraudon `fight_actions`); gn-pummeler and gn-fallout were green by luck and take the same change |
| gn-ambassador DA1 | w2 | a sound clause: 12544 is cast 1 s after the summon; the pull's evade takes it off | the `.list auras` read moves into the Setup before the tidy; DA1 reads the Setup's mark `da` from the Fight step |
| gn-kernobee End KN9 / KN10, gn-kernobee-fuse KF3 | i1, i3 (C++ and rows) | KN7 / KN8 `within=260` after hop1 held the Exit step to hop1+260: the 20 s fuse ran out inside Exit, so End and Fuse started after the explosion | mark `xe` 1 s after the bomb's line; KN7 / KN8 read `before = "xe"` |
| gn-kernobee-timer KF6 forbid | i1 (C++), w1 (rows) | the forbid ran from t0 (the bomb within 28 yd of One, seen once the Accept step's holds ended) to t0+285; the C++ starts the 5 minutes when the bomb is within 10 yd of him (`gn:695-711`, step 1 -> 2), about 9 s after the accept, so 27745 came at a1+309.7 (C++) / a1+311 (rows), inside t0+285 | Accept and Wait are one step; the forbid runs a1..a1+300 (the earliest C++ end is after it), the expect a1..tx |
| gn-kernobee-killed KF2 | i1 (C++); i3 (rows) green, falsely | `.respawn` did nothing on both worlds: it respawns only a dead creature that is the GM's selection (`Commands.cpp:4972-4990`), and the selection was not his corpse; the read at f2 found the corpse (`(current): 0.`, Remain 6d23h). The rows' green was the corpse's flags 2 (the rows' death sets them) | the corpse is picked by name and read (premise `(current): 0.`), then `.respawn`, `.go creature id 7850` (pool 9002 may move him), and the read with the premise `(current): 985.` before KF2 |
| gn-emi-fail Dies premise `hp- 7998 0/` (cannot judge) | i1 (C++), i3 (rows, r53) | EM8 `within=120` after op held Start 120 s; pack 1 killed her inside Start (i3 03:17:42, 8 s after the cave-in opened); EF1 then read slot 0 = 2 green | EM8 reads `before = "go"`; Start ends 0.5 s after the cave-in's wire line and Dies kills her at once |
| gn-emi-escort Blast EM14, North EM16, Grubbis EM19 and the Grubbis pull abort | i1, i3 (C++ and rows) | the South / Blast / North windows (`within` 120-330 from the step mark) held each step to its end: the next step's lines and Grubbis came before the next step's mark | marks `se`, `be`, `ne` at each step's end; every long window reads `before` them |
| gn-emi-escort EM12 | i3 (rows) | **rows**: pack 3 (WP13 + 10 s) came at 02:46:35, CHARGE_1 at 02:46:40. The rows' WP11 chain ran at 02:46:10 (pack 2 at +15 = 02:46:25, CHARGE_1 at +30), so WP13's chain started at WP11 + 15: she left WP11 after about 9 s instead of its 30 s wait. C++ (i1): pack 2 at WP11 + 15, CHARGE_1 at WP11 + 42 (the 30 s wait and the combat hold, `gn:260-262` as she leaves), pack 3 16 s later | clause kept (the window ch1..h3 is the C++ order); a rows defect in the old rows and in gn-rows (it does not touch WP11 / WP13): the rows agent looks at WP11's wait on the copied path and the chain's holds (`gnomeregan.py:435-446`, WP11's steps carry no hold) |

**Post-apply rows (gn-rows README)**
- EF3 expects `amb=0` on both worlds after the apply (D6 fixed); a red on the old rows is D6.
- TP9 (D16) and FB1 (D19) read the fixed rows; D18 is equal.
- EM12 counts `seen 6207 ` lines: after the apply the base Ambushers near her no longer despawn, and one walking into view
  inside ch1..h3 adds a line (i3 02:46:37 had one already). That can only make EM12 pass wrongly, never red: 231 checks the two
  pack 3 lines at -571 -114 / -570 -112 by eye when EM12 is green on rows.
- EM23 reads npc flags 0 right after the finale with One by her: the C++ walk-off defect (D8 side, gn-rows README GN2: slot 0
  3 -> 2 and the menu offered again) is not read by any card.

**Reruns** (on the cards of this commit):
- C++ and rows, each once (rows after the gn-rows apply): gn-thermaplugg, gn-thermaplugg-evade, gn-kernobee, gn-kernobee-fuse,
  gn-kernobee-killed, gn-kernobee-timer, gn-emi-escort, gn-emi-fail.
- i2 or i3, C++ and rows: gn-reload.
- any world: gn-electrocutioner, gn-ambassador, gn-pummeler, gn-fallout.
- not rerun (no change): gn-alert-system, gn-backup-system, gn-punchographs (green both modes at r53).

### 9.3 Round 2 (the lab’s second lab round, 2026-11-02)

Runs i1-20261102-033145, i2-20261102-033141, i3-20261102-033222. The last lab round of these cards: each red has a cause read
from the logs and an offline rejudge of the same logs under the fixed card. Fixed in `gn_cards.py` unless it says rows.

| card / clause | world | cause | fix | offline rejudge |
|---|---|---|---|---|
| gn-thermaplugg Button: click 6748 OutOfRange (run stop) | i1 (C++), i3 (rows) | his Knock Away 10101 (every 17-20 s, `tp:68`, `:177-180`) threw One off the button between the hop and the click: the hop put One on it ("snapped to -492.593 681.819", the button at -492.6 681.8), then 10 s of reads; i1 knock 03:39:30.537, click 03:39:31.221; i3 knock 03:50:38.590, click 03:50:40.041 | the Button step waits for `spell 10101 by 7800 ` (mark `kw`, 22 s) and only then hops: the click lands about 9 s into a 17 s gap; the hop's wait 4 -> 2 s | none: FB1 was never reached (a run, below) |
| gn-thermaplugg-evade TE2 `GO State: 0` at dr2 | i3 (rows) | **rows (D21)**: the door came back in state 1 (wire `go+ 142207 state 1` at the return 03:51:04.548; dr2 read "GO State: 1, Loot State: 1, Flags: No Despawn"). C++ i1 read "GO State: 0, Loot State: 2, Flags: In Use" (`UseDoorOrButton`). 780015's SET_GO_STATE 0 opens it with a player in the map (r53 w1 `go~ 142207 state 1 -> 0` 03:14:58.629, 0.5 s after the home), but on i3 the home came while One was outside (lv 03:50:41 - bk 03:51:02) and the open did not hold; the slot (2), face 3 dark and the lock gone did hold. Not pinned beyond that: a state-only change with loot READY, against the C++ door use that held in the same absence on i1 | gn-rows-3: D21 (OPEN_DOOR / CLOSE_DOOR as the C++) | FAILED (rows) |
| gn-emi-escort Blast EM14 (10 s line) | i3 (rows) | EM13's `within=15` after h3 held South to h3+15 (03:45:45.654): BLOW_1_10 came at 03:45:41.644, 9.6 s after CHARGE_2 (03:45:32.066), before s3; C++ i2 had 1.7 s to spare (BLOW_1_10 03:37:07.370, s3 03:37:05.710) | EM13 reads h3..se; South ends 1 s after CHARGE_2 is heard, so s3 comes before BLOW_1_10 | PASSED both (no South window past se: s3 = se, i3 03:45:35.686 < 41.644; i2 03:36:55.748 < 03:37:07.370; EM13's lines inside h3..se on both) |
| gn-emi-escort North EM16 `seen 6207` | i3 (rows) | pack 4's spawn (`seen 6207 hp 802/802 at -474.6 -104.1` 03:46:23.086) came 2.03 s before the CHARGE_3 poll's mark ch3 (03:46:25.115), just past the 2 s mark lead; C++ i2 1.57 s, green | pack 4 read at its first spawn spot in s4..p4; a plain s4 window would count the base Ambushers walking about | PASSED both (i3 s4 03:46:17.078 < 23.086 < p4 31.144; i2 s4 03:37:43.367 < 49.867 < p4 57.461) |
| gn-emi-escort North EM18 7 of 8 | i2 (C++) | the kill loop returns when the last `.damage` is sent; the eighth death (`hp- 6207 0/802` 0d45, 03:38:58.432) came 52 ms after p6d (03:38:58.380). All 8 of pack 6 were summoned and seen (03:38:47.253) | `w(2)` before `p6d` | PASSED (8 in p6..p6d+2) |
| gn-emi-escort North EM18 7 of 8 | i3 (rows) | **rows (EM12 family)**: pack 6 came 4 s after pack 5 (03:46:44.045, 03:46:48.062; C++ 37 s): Emi walked WP16 -> WP17 without waiting out the fight. Pack 6's 7e died at 03:47:00.572, after p6d 03:47:00.541 | the same `w(2)`; the rows fix is gn-rows-2's GN1 EM12 (her stops are clocks that count only while she has no victim) | FAILED (rows): with p6d+2 the count would be 8 only through pack 5's 7d (03:46:59.578), a false green |
| gn-emi-escort Grubbis EM20 | i2 (C++), i3 (rows) | Grubbis and Chomper start together on Emi (aggro together, `gn:163-165`) 4 s before One's pull: i2 `attack start by 6215 on 7998` 03:39:55.738 (a7 03:39:59.547), i3 03:47:45.246 (a7 03:47:48.664); Grubbis then takes One, Chomper stays on her (the rows' "Chomper attacking! Help!" 03:47:45.249) | EM20 reads `attack start by 6215 on ` in g3..gd | PASSED both |
| gn-emi-escort South EM12 | i3 (rows) | **rows**, known (9.2): she leaves her stop while pack 3 still fights | gn-rows-2 (trt 99cfe849) | FAILED (rows) |

**Lua movement.** No gn card moves One by Lua: benilla gates the movement verbs behind a hardware event (`in_binding`), but
the cards move by `.go` hops, `walk_to` and `FollowUnit` (trtfollow; `follow.rs`, not gated, "arrived at 2.9 yd" in the i2
escort log); the Button's approach is `.go object 6748` and a click; `CheckInteractDistance` is only read.

**A third run** is justified only where a clause was never reached and its cause is now proven:
- gn-thermaplugg on i1 (C++) and i3 (rows): FB1 and every step after the Button were never read (the click stopped the run).
- gn-emi-escort on rows, after the gn-rows-2 apply: EM12 and EM18 (rows) are its proof; not again on C++ (rejudged green).
- gn-thermaplugg-evade on rows, after gn-rows-3 (D21): TE2 is its proof.

## Mechanic count

138 mechanic rows: 126 M, 3 E, 9 U (sections 1.4-1.15: EM 28, EF 7, KN 15, KF 7, TP 20, TE 5, FB 4, PG 8, the other bosses 15, BS 3, L 7, T 15, X 4). Cards: 16 (8 rewritten, 8 new), 19 old cards removed, b231 kept (removed too on 2026-11-02). D-numbers: 21 (D2, D6 and D21 can go red on rows; D16 by a small chance on both).

### 9.4 Round 3 (the lab, fork 651da4d55)

gn-thermaplugg green on i1 (C++, i1-20261102-041539) and i3 (rows, i3-20261102-041836). gn-emi-escort i3 rows: South, Blast and North clean (EM12-EM18 green after gn-rows-2); cannot judge at Grubbis. Wire: Grubbis 7361 and Chomper 6215 started on Emi at 04:26:10.339, 3.5 s before the pull mark a7 (`.damage 1 1 585` at 04:26:13.88, landed -1); Emi tanked him, so `attack start by 7361 on player` never came. A card defect, the same shape as EM20 (r2): the pull premise now waits for `attack start by 7361 on ` (any victim) after s5; the kill does not need him on One. The C++ i2 r2 run had him on One (03:39:59.633), so both shapes occur. A rows rerun is justified (the run never reached gd/i3/cn2, so there is no offline rejudge).

### 9.5 gn-rows-3 GO (trt 9ffb8a8b): D21 corrected

The i3 TE2 red (9.3) was most likely the map unloading, not the rows door script: i2 and i3 run `Instance.UnloadDelay` 20000 (i1, w1, w2 1800000) and the evade card keeps One out longer than 20 s, so the return rebuilt the instance with 6910 at rest (`GO State: 1, Loot State: 1, No Despawn`). gn-rows-3 still makes the open a door use (OPEN_DOOR 6910 in 780014/780015 step 1; RESET_DOOR_OR_BUTTON, command 87, at priority 3 in 780007, not CLOSE_DOOR: CLOSE_DOOR does nothing on a door OPEN_DOOR activated, `GameObject.cpp:1517`; OPEN_DOOR floors the reset delay to 3 s, the template autoclose then applies). The D21 row above stays as the record of the r2 reading. Worlds for gn-thermaplugg-evade: C++ i1 (green r2), rows w1, never i2/i3 (the unload). gn-rows-3 also carries GN2 items 10, 12, 13 (door open on create when slot 1 = 3, `gameobject_spawn_state` under 10070025) and 14 (the expiry fails 2904 through map event 785050; KF6 `qlog done=-1`, fork 0d80136d4).

### 9.6 C++ round after the GN2 build (231 r70, i2-20261102-051011, build e42a8b78)

- gn-kernobee-timer KF6 red on C++ only (`kern=nil bomb=Alarm-a-bomb 2600`): a GN2 item 14 regression. GN2 failed 2904 at step 2 by
  `FollowerAI::JustDied`; the core's follow check (ScriptedFollowerAI.cpp:251-266, quest no longer incomplete) then removed Kernobee by
  `DisappearAndDie` (no JustDied) before step 6, and the bomb stood on. Fixed in the module: fork trt/gn2-gnomeregan-pointers 2c5af3a2a
  (step 6 fails 2904 in the update that removes both; `OnEscortFailed` takes the bomb along on every base give-up). Rows green (w1-20261102-051027).
- gn-kernobee red on C++ (`lead stopped at 17`): not GN2. The hops pulled a train near leg 16; Kernobee fought it ~90 s (attack start/stop
  ~1000x, 1385x in the green pre-GN2 i1-20261102-033145) and stood; the 5 min timer ran out (27745) before the exit. The C++ walk takes
  ~300 s of the 300 s even unstalled. Card fix: the Setup kills the trash at the 23 route spots and the end spot (GM on, `.aoedamage 60000 35`,
  FALLBACK) before the accept (`route_clear`). The bomb left standing in that run is the KF6 mechanism above.
- Reruns on C++ after 2c5af3a2a is built: gn-kernobee-timer, gn-kernobee, gn-kernobee-fuse, gn-kernobee-killed (they share step 6).
