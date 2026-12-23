# Scarlet Monastery (map 189): the audit sheet

Opus 5.5, 2026-11-02 (board SM1 box 1, EPIC10). Same structure as `test-cases/Feralas/SHEET.md` and `test-cases/Azshara/SHEET.md`.
the owner’s rule of 2026-11-01: a dungeon is covered by its module, every boss, event, scripted NPC and object; measure the C++
first, then make the rows identical. Row ids (HE7, DO5, CA11 ...) are cited in the quotes of the cards to be generated; D-numbers are
the parity differences of section 1.15. It covers the whole module `modules/mod-scarlet-monastery` (ten registered names and two
never registered files): the Armory's Herod with his myrmidons, the trainees and the lever; the Library's Arcanist Doan and
Houndmaster Loksey; the Graveyard's Bloodmage Thalnos, Interrogator Vishas (with Vorrel's line) and Scorn; the Cathedral's High
Inquisitor Fairbanks; and the instance script, which owns the Cathedral stages (Mograine and Whitemane) and the Corrupted Ashbringer
event; with them the base data those lean on (the base EventAI of Mograine and Whitemane, the doors, the event-81 spawn of Scorn).

**Count:** 111 mechanic rows: M 98, E 9, U 4 (88 M read by a card, four of them recorded and not asserted). **Cards: 10**
(sm-herod, sm-herod-death, sm-doan, sm-loksey, sm-thalnos, sm-vishas, sm-scorn, sm-fairbanks, sm-cathedral, sm-ashbringer), none
built. **Rows:** all three sets **exist** on the d6 line (15c05c6ce): the seven bosses and the trainees (`ar`), the Cathedral stages
(`cat`), the Ashbringer event (`ab`), each with its restore; none is on fork/1181dev. **D: 19** (rows defects 0; module wrong 3, one
of them suspected; open 1; accepted 2; none 13). **Module defects (SM2): 9 items.**

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (literal, for the lab). Sources:

- **C++** = `modules/mod-scarlet-monastery/` (this worktree, tc/sm-sheet off fork tc/cards-new-way 8e318b45d; the module tree is
  identical to fork/1181dev 85921a006, `git diff` empty), 1989 lines with the README: `ldr` = `src/mod_scarlet_monastery_loader.cpp`
  (38 lines: conf `mod-scarlet-monastery.Enable`, default 1; startup line "[mod-scarlet-monastery] Scarlet Monastery's scripts
  registered from the module" (`ldr:37`) or "[mod-scarlet-monastery] disabled by mod-scarlet-monastery.Enable -- no script
  registered" (`ldr:26`)); `inst` = `src/instance_scarlet_monastery.cpp` (495 lines: GUIDs by entry `inst:125-145`, both dead ->
  DONE `inst:147-162`, `SetData` stages `inst:181-246`, the kneel lines `inst:256-274`, `OnCreatureSpellHit` `inst:276-327`, the
  redemption chain `inst:329-419`, the poll `inst:420-477`); `he` = `src/boss_herod.cpp` (415 lines: `boss_herodAI` `he:40-258`,
  `mob_scarlet_traineeAI` `he:263-359`, `go_herod_leverAI` `he:370-389`, registration `he:396-413`); `doan` =
  `src/boss_arcanist_doan.cpp` (139); `th` = `src/boss_bloodmage_thalnos.cpp` (136); `lok` = `src/boss_houndmaster_loksey.cpp`
  (87); `vis` = `src/boss_interrogator_vishas.cpp` (127); `sc` = `src/boss_scorn.cpp` (143); `fb` =
  `src/boss_high_inquisitor_fairbanks.cpp` (157); `azs` = `src/boss_azshir_the_sleepless.cpp` (105, never registered); `hh` =
  `src/boss_headless_horseman.cpp` (99, never registered); `scarlet_monastery.h` (25: TYPE_MOGRAINE_AND_WHITE_EVENT 1, DATA_MOGRAINE
  2, DATA_WHITEMANE 3, DATA_DOOR_WHITEMANE 4, DATA_VORREL 5). Ten names: `boss_arcanist_doan`, `boss_bloodmage_thalnos`,
  `boss_herod`, `mob_scarlet_trainee`, `go_herod_lever`, `boss_high_inquisitor_fairbanks`, `boss_houndmaster_loksey`,
  `boss_interrogator_vishas`, `boss_scorn`, `instance_scarlet_monastery`.
- **rows** = d6 15c05c6ce (read with `git show`, never checked out): `ar` = `sql/d6/scarlet_monastery_as_rows.sql` (408 lines; header
  Q1-Q7 and B65 `ar:1-16`; `ai_name` EventAI on 3974, 3975, 3983, 4542, 4543, 6487, 6575, 14693 `ar:18-25`; conditions `ar:27-46`;
  `broadcast_text` `ar:48-68`; `creature_ai_events` `ar:76-126`; `creature_ai_scripts` `ar:128-227`; `generic_scripts` `ar:229-243`;
  the lever's `gameobject_scripts` 32260 `ar:245-250`; the trainee paths 657501 / 657502 `ar:252-346`; Scorn's path 14693 points 1-10
  `ar:348-406`; Vorrel's spawn `ar:408`), `rr` = `sql/d6/scarlet_monastery_restore.sql` (63 lines, lab worlds only); `cat` =
  `sql/d6/scarlet_monastery_cathedral_as_rows.sql` (152 lines, every row under condition 43001 or 43002), its restore (27 lines);
  `ab` = `sql/d6/scarlet_monastery_ashbringer_as_rows.sql` (184 lines), its restore (19 lines); `doc` =
  `docs/a15-scarlet-monastery-core-copy-out.md` (39 lines: ten scripts in use; i1 skips the rows, its core has no G15 interval
  column). The rows' generators are trt `scripts/tier2/scarlet_monastery.py`, `scarlet_cathedral.py`,
  `scarlet_ashbringer.py`. Nothing else on the d6 line scripts map 189's units: `git grep` of `sql/database_updates` for the
  entries and the rule ids finds only item, quest and spawn rows of other maps.
- **Core** (this worktree): `CreatureAISelector.cpp` (a script found by name first, then `ai_name`), `CreatureAI.cpp:369-375`
  (`DoCast`: skipped while a non-melee spell is cast), `Object.cpp:5434-5480` (`SetCurrentCastedSpell`: a channel breaks a generic
  cast), `Unit.cpp:6563-6568` (`SetInCombatWith`: a combat state only, no threat), `GameObject.cpp:1540-1576` (a GO script's
  `OnUse` returning true ends the use: no `UseDoorOrButton` of the lever itself and no `gameobject_scripts`),
  `Commands.cpp:17901-17926` (`.debug instancedata N`: "Instance data N = V", or "This map has no instance data."),
  `modules/mod-naxxramas/src/boss_four_horsemen.cpp:136-160`, `:202-240`, `:344-348`, `:614-705` (the Highlord's AI, built on map
  189 too when he is summoned without the null AI; every hook returns off map 533).
- **Same on both sides** (`sql/base` on the d6 line): Mograine 3976 and Whitemane 3977 are `EventAI` on every world (`ev` =
  `tw_world_creature_ai_events.sql:52`: 397601-397608, 397701-397706; `scr` = `tw_world_creature_ai_scripts.sql`; `gen` =
  `tw_world_generic_scripts.sql` 9232; spell lists 39760 / 39770 in `tw_world_creature_spells.sql`); `creature_template` (the eight
  module entries with `ai_name` '' and their `script_name`; 16062 Highlord Mograine `boss_highlord_mograine`); `creature` (Loksey
  40088, Doan 40124, Herod 89097, Thalnos 39934, Vishas 27443, Vorrel 39850, Scorn 2350, Fairbanks 40039, Mograine 40029, Whitemane
  39946); `game_event_creature` (2350, 81); `gameobject` (11875, 11876, 11877, 11881, 11894, 32250, 32260); the base EventAI of the
  Scarlet trash; `item_template` 22691.
- **Old cards** = `Scarlet-Monastery/_dungeon/a15` (203 lines), `_dungeon/a15-i3` (151), `Scorn/ar15` (82),
  `Mograine-Whitemane/a38` and `a38c` (204 each), `_events/a39` (138) and `a39c` (137) (read; section 2).

World convention: ONE card per boss or event, the same file run on a C++ world (i1 / i2 / w2: mod-scarlet-monastery
loaded) and on a rows world (i3 / w1: the module not loaded, the three rows sets applied). The world picks the mode; the card neither
cleans nor switches it: no `module load/unload`, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` / `i3` twin. The C++ is
the reference unless proven wrong (A16); a red rows run beside a green C++ run is a rows defect (section 8.2). A premise failure is
"nelze posoudit", not red. Every card lists both of its runs (green once on a C++ world and once on a rows world). World-owning
commands (`.event start/stop`, any WORLD_WIDE_CHAT command) are refused under the lab lease (Feralas 9.4): Scorn is summoned, not
evented.

**World proof.** One read in every Setup, W2: `.npc aiinfo` at the card's module unit, its `AIName: ` reply waited for. A C++ world
shows the module's class (`boss_herodAI`, `boss_arcanist_doanAI`, `boss_houndmaster_lokseyAI`, `boss_bloodmage_thalnosAI`,
`boss_interrogator_vishasAI`, `boss_scornAI`, `boss_high_inquisitor_fairbanksAI`), a rows world `CreatureEventAI`. Mograine and
Whitemane cannot prove the world (EventAI on both): sm-cathedral and sm-ashbringer read W2 at Fairbanks (guid 40039) by a read hop
(section 5.1) and add W4, the instance read `.debug instancedata 1` before the pull (both reply 0; a reply "This map has no instance
data." is a premise failure). W3 (the AI name) is recorded in the same reply.

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes or an event / a long wait / a chance, **U**
unobservable (the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or
"none" and why. Marks: `a` the pull (One's first swing), `h` a health push, `d` a gated kill, `f` Mograine's fall, `r` the
resurrection, `q` the blade equipped, `k` the first pulse at Mograine, `c` / `e` / `w` / `m` step marks named in 5.1.

## 1. Inventory

### 1.1 Units (map 189, `sql/base`)

| Entry | Name | Lvl | Spawn guid (position) | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 3974 | Houndmaster Loksey | 34 | 40088 (119.94 -260.87 18.63), Library | `boss_houndmaster_lokseyAI` | `CreatureEventAI` (`ar:18`) |
| 6487 | Arcanist Doan | 37 | 40124 (148.32 -428.69 18.49), Library | `boss_arcanist_doanAI` | `CreatureEventAI` (`ar:23`) |
| 3975 | Herod | 40 | 89097 (1965.09 -431.61 6.26), Armory | `boss_herodAI` | `CreatureEventAI` (`ar:19`) |
| 4295 | Scarlet Myrmidon | 37-38 | 30 standing spawns (89065-89092 in Herod's hall); Herod summons four more | base EventAI | base EventAI + 429590 (`ar:111`) |
| 6575 | Scarlet Trainee | 30 | summoned only (20 at Herod's death) | `mob_scarlet_traineeAI` | `CreatureEventAI` (`ar:24`) |
| 4543 | Bloodmage Thalnos | 34 | 39934 (1820.34 1416.71 -7.92), Graveyard | `boss_bloodmage_thalnosAI` | `CreatureEventAI` (`ar:22`) |
| 3983 | Interrogator Vishas | 32 | 27443 (1786.55 1124.44 7.57), Graveyard | `boss_interrogator_vishasAI` | `CreatureEventAI` (`ar:20`) |
| 3981 | Vorrel Sengutz | 8, faction 68 | 39850 (1786.22 1119.48 8.76), 5 yd from Vishas | none (core default) | none |
| 14693 | Scorn | - | 2350 (1797.17 1308.18 18.67), only under game event 81 (never active) | `boss_scornAI` | `CreatureEventAI` (`ar:25`) |
| 4542 | High Inquisitor Fairbanks | 40 | 40039 (1158.86 1354.27 30.39), behind the Cathedral's secret door | `boss_high_inquisitor_fairbanksAI` | `CreatureEventAI` (`ar:21`) |
| 3976 | Scarlet Commander Mograine | 42 | 40029 (1153.87 1398.39 32.61), respawn 7 days | base EventAI (instance C++ beside) | base EventAI (+ `cat`, `ab` rows) |
| 3977 | High Inquisitor Whitemane | 42 | 39946 (1202.13 1399.07 29.09), behind door 11877 | base EventAI (instance C++ beside) | base EventAI (+ `cat` rows) |
| 16062 | Highlord Mograine | 63 | summoned only on map 189 (his one spawn 88755 is on map 533) | mod-naxxramas' `boss_highlord_mograineAI` (guarded) | null AI (`ab:21-22`, summon flag 16) |
| 6490 | Azshir the Sleepless | rare | 7 spawns (one alive at a time) | base EventAI (the module's file is never registered) | the same |
| 61972 | Duke Dreadmoore | - | 2583097 (1881.82 1087.25 -3.70) | mod-miscellaneous `npc_duke_dreadmooreAI` (not this module) | the same where that module loads |

The Scarlet trash of the four wings (4283-4303, 4306, 4540, 6488, 61971, 61982, 61983: base EventAI; 4304, 4308, 6426, 6427, 6489,
6547: no AI name) is base data, the same on both worlds and outside the module (T1). Nine of those entries (4294, 4295, 4298-4303,
4540) take part in the Ashbringer event through the instance (AB2, AB7).

### 1.2 Objects, items, events

- Herod's Door 101854, guid 32250 (1933.69 -431.65 18.67); Herod's lever 101855, guid 32260 (1939.48 -428.00 17.08),
  `script_name` `go_herod_lever`; base `gameobject_scripts` 32260 (command 11, open 32250 for 15 s), replaced by `ar:249-250` and put
  back by `rr` (X1).
- The Cathedral: Chapel Door 104591, guid 11875 (1069.95 1399.14 30.80), its inside lever 104589, guid 11881 (1073.91 1405.92); the
  High Inquisitor's Door 104600, guid 11877 (1173.01 1398.91 31.97) before Whitemane; Fairbanks' Secret Door 97700, guid 11876
  (1167.79 1347.26) with its Torch 97701, guid 11894 (1169.03 1345.63) (X1, X2).
- Item 22691 Corrupted Ashbringer: its equip aura pulses 28441 (every 5 s, `ab:14`); the Highlord's spells 28688 (Mograine Cometh),
  28697 (Forgiveness); Fairbanks' 28443 (Transform Ghost) (Q1).
- Game event 81 holds Scorn's spawn 2350 (T5).

### 1.3 The way in

Map 189 has four wings with their own entrances in Tirisfal (6.9 lists the area triggers). Each card's Setup unbinds One (`.instance
unbind all`, outside the map) and enters a fresh instance by the wing's entrance or by `.go xyz` to the wing's start (no door
passed); then it walks. The Armory: `.go xyz 1928.03 -368.61 18 189` (a15's, the passage into Herod's room, no door). The Library and
the Graveyard: the wing start, then a walk (the bosses are not behind doors). The Cathedral: `.go xyz 1055 1399 30.8 189` (a39's, the
courtyard side of the Chapel Door), the door opened by its key (Q2) or by the Ashbringer (AB4), a walk to Mograine; Whitemane only
after door 11877 opens (CA7); Fairbanks only through the Secret Door by its Torch (X2). Scorn: summoned at his spawn point.

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the startup line names the module's state | `ldr:26` / `ldr:37` | no line (the module is not loaded) | none: a log read for the lab (6.13) | M | = by design | none |
| W2 | the module at the card's unit | `.npc aiinfo`: `(...boss_herodAI) ScriptName: boss_herod` and the like (1.1) | `(...CreatureEventAI)` (`ar:18-25`) | pick the unit by name, `.npc aiinfo`, `wait_for` the reply 20 s; either class is the premise, the class names the world | M | differs by design | all ten |
| W3 | the AI name the same reply records | `AIName:  - ` on a restored world (`rr`), `EventAI` where `ar` was applied beside the module | `AIName: EventAI` | the same reply, recorded; 6.1 tells which worlds carry `ar` | M | = / by world | all ten |
| W4 | the instance store answers | `instance_scarlet_monastery` (`inst:89`) | the generic store (`cat:146-151`, `ab:176-183`) | `.debug instancedata 1`: "Instance data 1 = 0" before the pull | M | = | sm-cathedral, sm-ashbringer |

Counted with W: W1-W3 in the mechanic count; W4 is a premise of two cards and is counted with CA (CA1's premise).

## 1.5 Herod (3975), "HE"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HE1 | at the pull four Scarlet Myrmidons are summoned around 1926.03 -370.61 18 (3 yd), corpse gone 20 s after death | `he:73-78`, `he:125-136` | `ar:109`, `ar:169-173` (map event 3975, `ar:169`) | Pull: `seen 4295` per_unit `mn 4 mx 4` of guids not in 89065-89092, a..a+3 | M | = | sm-herod, sm-herod-death |
| HE2 | the pull yell "Ah, I have been waiting for a real challenge!" | `he:76` (-1189000) | `ar:174` (397501, `ar:63`) | chat by Herod a..a+2 `mn 1 mx 1` | M | = | sm-herod |
| HE3 | Rushing Charge 8260 at the pull | `he:77` | `ar:175` | `start 8260 by 3975` a..a+2 | M | = | sm-herod |
| HE4 | Rushing Charge at a victim beyond melee range + 10 yd, again after 4.5 s | `he:65`, `he:217-228` | `ar:115` (condition 189005, type 38 range 15, `ar:33`), `ar:189` | Charge: One steps 20 yd back at c; `start 8260 by 3975` c..c+3 | M | D11 | sm-herod |
| HE5 | Cleave 15496 at 12 s, every 12 s on a taken cast | `he:66`, `he:231-237` | `ar:116`, `ar:190` | Cleave step after the whirl (9.10): One back at Herod's spawn, melee held; premise `melee by 3975 on`; `start 15496 by 3975` within 25 s | M | = | sm-herod |
| HE6 | Whirlwind 8989 at 10-20 s, then every 20-30 s, with "Blades of Light!" | `he:67`, `he:240-252` (-1189001) | `ar:112`, `ar:178`, `ar:180` (397503, `ar:64`) | `start 8989 by 3975` a+9..a+21 `mn 1` (mark w); the yell w..w+1 | M | = | sm-herod |
| HE7 | rooted, no swing, no other timer for the 11 s of the whirl | `he:191-203` (unit state ROOT, the update returns) | aura 17507 `ar:179`, melee off and phase 1 `ar:181-182`, back at 11 s `ar:113`, `ar:183-185` | Whirl: One walks 10 yd off at w+2; `.gps` at Herod at w+3 and w+9 (GM read), moved < 1 yd; forbid `start 15496 by 3975` w..w+10 | M | D5 | sm-herod |
| HE8 | Frenzy 8269 at half health, once, with "%s becomes enraged!" and "Light, give me strength!" | `he:206-214` (<= 50.0 %, CAST_OK) | `ar:114` (HP 49, until it takes), `ar:186-188` (397504, 397505) | Frenzy: `.damage` to 45 % at h; `start 8269 by 3975`, the emote and the yell h..h+3 `mn 1 mx 1` | M | D1 | sm-herod |
| HE9 | the kill line "Hah, is that all?" | `he:80-83` (-1189003) | `ar:117`, `ar:191` | none: One would have to die | E | = | none |
| HE10 | out of his room (more than 32 yd from 1965.09 -431.61) his summoned myrmidons join his victim, checked every 500 ms | `he:181-189`, `he:108-123` (`SetInCombatWith`: combat state, no threat, `Unit.cpp:6563-6568`) | `ar:110` (189004, `ar:32`), `ar:176` (map event "join"), `ar:111` (429590, event 31), `ar:177` (ATTACK) | Room: One leads Herod 40 yd from the center at r; `attack start by 4295` or `hp-` on One by 4295 (a summoned guid) r..r+5 `mn 1` | M | D4 | sm-herod |
| HE11 | at an evade: unrooted, the summoned myrmidons alive and not fighting despawn | `he:138-158` | `ar:118`, `ar:192-195`, generic 397511 under condition 117 (`ar:234`) | Reset: One `.die` at e (FALLBACK, marked); `gone 4295` of the summoned guids e..e+6 | M | = | sm-herod |
| HE12 | at death: the summoned myrmidons despawn | `he:160-163` | `ar:119`, `ar:196`, `ar:234` | Death: gated kill at d; `gone 4295` of the summoned guids d..d+3 | M | = | sm-herod-death |
| HE13 | at death: 20 Scarlet Trainees at 1939.18 -431.58 17.09, timed-or-dead 180 s | `he:164-168` | `ar:197-216` | `seen 6575` per_unit `mn 20 mx 20` d..d+5 | M | = | sm-herod-death |
| HE14 | at death: Herod's Door (32250) opened if it is not active | `he:169-172` | `ar:217` (43001) | the door's `GO State` 1 before the pull, 0 at d+3 | M | = | sm-herod-death |
| HE15 | the first trainee says "The master has fallen! Avenge him my brethren!" | `he:85-93` (-1189022) | 397513 `ar:235` (`ar:68`) | chat by a Scarlet Trainee d..d+5 `mn 1 mx 1` | M | = | sm-herod-death |
| HE16 | the trainees: the first 10 to 1940.26 -434.45, the rest to 1940.51 -428.83, after 1-6 s down flank 1 / flank 2 (seven points each, speed 2.2) into the room, ending at 1965.04 -431.73 | `he:94-100`, `he:263-359` | `ar:120-121`, `ar:218-221`, `ar:236-241`, paths `ar:252-346` | Trainees: One stands at Herod's spot; `hp-` on One by 6575 or `attack start by 6575` d..d+25 `mn 5` | M | D6 | sm-herod-death |
| HE17 | the summoned myrmidons give no XP | `he:104` | `ar:170-173` (summon flag 32) | none: a kill of a summoned myrmidon inside Herod's fight costs the windows; low value | M | = | none |

### 1.6 Herod's lever (101855, guid 32260), "LV"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LV1 | a use toggles Herod's Door within 40 yd: open when ready / just deactivated, else shut | `he:370-389` | `ar:249-250` (189012 / 189013, door state 3600101 / 800010 under 43001, `ar:34-37`), generic 397520 / 397521 `ar:242-243` | Lever: `{ click = 32260 }` at l1, door `GO State` 1 at l1+2; again at l2, 0 at l2+2 | M | = | sm-herod-death |
| LV2 | the lever itself: the C++ `OnUse` returns true, so the lever does not animate and no `gameobject_scripts` runs | `he:386`, `GameObject.cpp:1540-1541` | the lever animates (Q7, `ar:15`) | none: the card reads the door only | M | D7 | none |

## 1.7 Arcanist Doan (6487), "DO"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DO1 | the pull line "You will not defile these mysteries!" | `doan:64-67` (-1189019) | `ar:95`, `ar:148` (648701, `ar:61`) | chat a..a+2 `mn 1 mx 1` | M | = | sm-doan |
| DO2 | Arcane Explosion 9433 at 3 s, every 8 s | `doan:59`, `doan:114-119` | `ar:99`, `ar:155` | `start 9433 by 6487` a+2..a+5, the next 7-9 s later | M | = | sm-doan |
| DO3 | Silence 8988 at 15 s, then every 15-20 s | `doan:58`, `doan:106-111` | `ar:98`, `ar:154` | `start 8988 by 6487` a+14..a+17 | M | = | sm-doan |
| DO4 | Polymorph 13323 on a random attacker that is not the top, every 20 s | `doan:57`, `doan:97-104` | `ar:97`, `ar:153` (target 5) | none: needs a second attacker on his threat list (section 4) | E | = | none |
| DO5 | at half health, once: waits out a cast, "Burn in righteous fire!", Arcane Bubble 9438 | `doan:84-95` (<= 50.0 %) | `ar:96` (HP 49, once), `ar:149-152` | Bubble: `.damage` to 45 % at h; the yell and `aura+ 6487 9438` h..h+3 `mn 1 mx 1` | M | D1, D8 | sm-doan |
| DO6 | Detonation 9435 on the update after the bubble | `doan:74-78` | `ar:101` (phase 1, once), `ar:158` | `start 9435 by 6487` h..h+12 `mn 1` (a15's window) | M | = | sm-doan |
| DO7 | his timers are held while 9438 is on him | `doan:80-81` | condition 189001 (`ar:31`) on `ar:97-99`, phase 1 `ar:152`, out at `ar:100`, `ar:156` | forbid `start 8988` / `start 9433` by 6487 between `aura+` and `aura-` of 9438 | M | = | sm-doan |
| DO8 | no swing in the bubble | `doan:80-81` (returns before `DoMeleeAttackIfReady`) | `ar:151`, `ar:157` | none: Detonation hits One in the same seconds; a melee-only read needs the wire's `in` tag | M | = | none |
| DO9 | the timers go on after the bubble | `doan:80-81` | `ar:100`, `ar:156-157` | `start 9433 by 6487` within 9 s after `aura- 6487 9438` | M | = | sm-doan |

## 1.8 Houndmaster Loksey (3974), "LK"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LK1 | the pull line "Release the hounds!" | `lok:51-53` (-1189021) | `ar:80`, `ar:132` (397401, `ar:52`) | chat a..a+2 `mn 1 mx 1` | M | = | sm-loksey |
| LK2 | Summon Scarlet Hound 17164 at the pull | `lok:54` | `ar:133` | `start 17164 by 3974` or `seen 10979 hp` a..a+2.5 (rows: a triggered cast, no SPELL_START, 9.10); a new `seen` of the hound entry (6.6) a..a+4; `melee by 10979 on player` or `attack start by 10979` or `target 10979 -> player` a..a+6 (9.11) | M | = | sm-loksey |
| LK3 | Bloodlust 6742 at 20 s, every 20 s | `lok:48`, `lok:57-66` | `ar:81`, `ar:134` | `start 6742 by 3974` a+19..a+22, the next 19-22 s later | M | = | sm-loksey |

## 1.9 Bloodmage Thalnos (4543), "TH"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TH1 | the pull line "We hunger for vengeance." | `th:64-67` (-1189016) | `ar:88`, `ar:141` (454301, `ar:58`) | chat a..a+2 `mn 1 mx 1` | M | = | sm-thalnos |
| TH2 | Shadow Bolt 1106 at 2 s, every 2 s | `th:59`, `th:110-115` | `ar:94`, `ar:147` | `start 1106 by 4543` a+1..a+4; `mn 5` in a..a+30 | M | = | sm-thalnos |
| TH3 | Flame Spike 8814 at 8 s, then every 30 s | `th:60`, `th:94-99` | `ar:92`, `ar:145` | `start 8814 by 4543` `mn 1` in a+7..a+40 (two chances, SM2 item 5) | M | = | sm-thalnos |
| TH4 | Flame Shock 8053 at 10 s, then every 10-15 s | `th:58`, `th:86-91` | `ar:91`, `ar:144` | `start 8053 by 4543` `mn 1` in a+9..a+30 | M | = | sm-thalnos |
| TH5 | Fire Nova 16079 at 40 s, every 40 s | `th:61`, `th:102-107` | `ar:93`, `ar:146` | recorded `start 16079 by 4543` a+39..a+42 (not asserted until the first C++ run, SM2 item 5) | M | = | sm-thalnos |
| TH6 | at 35 %, once: "No rest, for the angry dead." | `th:80-84` (-1189017) | `ar:90` (HP 34), `ar:143` | Low: `.damage` to 30 % at h; chat h..h+3 `mn 1 mx 1` | M | D1 | sm-thalnos |
| TH7 | the kill line "More... More souls." | `th:69-72` (-1189018) | `ar:89`, `ar:142` | none: One would have to die | E | = | none |

## 1.10 Interrogator Vishas (3983) and Vorrel Sengutz (3981), "VI"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| VI1 | the pull line "Tell me... tell me everything!" | `vis:63-66` (-1189011) | `ar:82`, `ar:135` (398301, `ar:53`) | chat a..a+2 `mn 1 mx 1` | M | = | sm-vishas |
| VI2 | Shadow Word: Pain 2767 at 5 s, then every 5-15 s | `vis:60`, `vis:101-106` | `ar:86`, `ar:139` | `start 2767 by 3983` a+4..a+7; the next 4-16 s later | M | = | sm-vishas |
| VI3 | at 60 %, once: "Naughty secrets!" | `vis:89-93` (-1189012) | `ar:84` (HP 59), `ar:137` | `.damage` to 55 % at h1; chat h1..h1+3 `mn 1 mx 1` | M | D1 | sm-vishas |
| VI4 | at 30 %, once: "I'll rip the secrets from your flesh!" | `vis:95-99` (-1189013) | `ar:85` (HP 29), `ar:138` | `.damage` to 25 % at h2; chat h2..h2+3 `mn 1 mx 1` | M | D1 | sm-vishas |
| VI5 | the kill line "Purged by pain!" | `vis:68-71` (-1189014) | `ar:83`, `ar:136` | none: One would have to die | E | = | none |
| VI6 | at his death Vorrel (guid 39850) says "The monster got what he deserved." | `vis:73-81` (the instance's DATA_VORREL, `inst:125-145`) | `ar:87`, `ar:140` (guid 39850) | gated kill at d; chat by Vorrel Sengutz d..d+3 `mn 1 mx 1` | M | D18 | sm-vishas |

## 1.11 Scorn (14693), "SC"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SC1 | his round: ten points, the next one on each arrival | `sc:40-52`, `sc:76-88` | `ar:126`, `ar:226-227`, path `ar:348-406` | Round: three `.gps` at Scorn 10 s apart, each moved > 8 yd (ar15's) | M | = | sm-scorn |
| SC2 | Lich Slap 28873 at 45 s, every 45 s | `sc:70`, `sc:94-99` | `ar:122`, `ar:222` | `start 28873 by 14693` a+44..a+47 | M | = | sm-scorn |
| SC3 | Frostbolt Volley 22643 at 30 s, then every 20 s | `sc:71`, `sc:102-107` | `ar:123`, `ar:223` | `start 22643 by 14693` a+29..a+32 | M | = | sm-scorn |
| SC4 | Mind Flay 17313 at 30 s, then every 20 s: the same seconds as the Volley, so `DoCast` skips it while the Volley is cast | `sc:72`, `sc:110-115`, `CreatureAI.cpp:369-375` | `ar:124`, `ar:224` | recorded: `start 17313 by 14693` count in a+29..a+52 (not asserted) | M | D10 | sm-scorn |
| SC5 | Frost Nova 29849 at 30 s, then every 15 s | `sc:73`, `sc:118-123` | `ar:125`, `ar:225` | recorded: `start 29849 by 14693` count in a+29..a+52 (not asserted) | M | D10 | sm-scorn |
| SC6 | after an evade he goes back to his round | `sc:68-75` (`MovePoint(LastWayPoint)`) | default movement, home first (Q6, `ar:226-227`) | Reset: One `.die` at e (FALLBACK); two `.gps` at Scorn e+20 and e+30, moved > 8 yd | M | D9 | sm-scorn |
| SC7 | his spawn is held by game event 81, never active | base `game_event_creature` (2350, 81) | the same | Setup premise: `.npc summon 14693` at 1797.17 1308.18 18.67 (FALLBACK, said, ar15's); `seen 14693` | M | = | sm-scorn |

## 1.12 High Inquisitor Fairbanks (4542), "FB"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| FB1 | Curse of Blood 8282 at 10 s, then every 25 s | `fb:58`, `fb:130-136` | `ar:107`, `ar:164` | `start 8282 by 4542` a+9..a+12, the next 24-27 s later | M | = | sm-fairbanks |
| FB2 | Sleep 8399 on the top of his threat at 30 s, every 30 s | `fb:62`, `fb:103-111` | `ar:104`, `ar:161` | `start 8399 by 4542` a+29..a+32 | M | = | sm-fairbanks |
| FB3 | Fear 12096 on a random attacker that is not the top, every 40 s | `fb:60`, `fb:93-101` | `ar:103`, `ar:160` (target 5) | none: needs a second attacker (section 4) | E | = | none |
| FB4 | Heal 12039 under a quarter, every 30 s | `fb:85-91`: the timer counts down only in the `else`; when it runs out above 25 % the uint32 wraps and no Heal comes again (SM2 item 2) | `ar:102` (HP 24, every 30 s), `ar:159` | Low: `.damage` to 20 % at h, h >= a+35; `start 12039 by 4542` h..h+5 `mn 1` | M | D3 | sm-fairbanks |
| FB5 | Power Word: Shield 11647 under a quarter, once | `fb:113-118` | `ar:105` (HP 24, once), `ar:162` | `start 11647 by 4542` once (`mn 1`, `mx 1`) over h0..he, after a second push to 20 % 5 s on (9.11) | M | D1 | sm-fairbanks |
| FB6 | Dispel Magic 15090 on a random attacker, the first at 20 s, then every 30 s | `fb:63`, `fb:120-128`: the test reads `Dispel_Timer`, which nothing lowers, so it never casts (SM2 item 1) | `ar:106` (20 s, then 30 s), `ar:163` | Dispel: One carries a magic buff of his own (said); `start 15090 by 4542` a+19..a+23 `mn 1` | M | D2 | sm-fairbanks |
| FB7 | hit by the Ashbringer's pulse in his line of sight, once: unarmed, Transform 28443, faces the bearer, gossip on | `fb:67-78` | `ar:108` (condition 189002, `ar:44`), `ar:165-168` | Inquisitor (sm-ashbringer): the bearer in his room; `aura+ 4542 28443` within 6 s, `UnitIsFriend` / gossip flag read by a click | M | = | sm-ashbringer |

## 1.13 The Cathedral: Mograine (3976), Whitemane (3977) and the instance's stages, "CA"

The two are base EventAI on both worlds; the instance (`inst:181-246`, type 1) or, on a rows world, `cat` under 43001 does the rest.
Data values (base command 37): 0 NOT_STARTED, 1 IN_PROGRESS, 2 DIED_ONCE, 3 REVIVED; 4 DONE from the C++ only.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CA1 | Mograine's pull: his line 2847, data 1, invincible at 1 HP (premise W4 before it) | base 397601 (`ev:52`, `scr`) | the same | Pull: chat by Mograine (text 6.7) a..a+2 `mn 1`; `.debug instancedata 1` = 1 at a+2 | M | = | sm-cathedral |
| CA2 | data 1: the High Inquisitor's Door (11877) shut | `inst:181-198` | `cat:47` | door `GO State` 1 at a+2 | M | = | sm-cathedral |
| CA3 | data 1: a dead Whitemane is respawned | `inst:181-198` | `cat:95` | none: Whitemane dead with Mograine alive and out of combat is not reached in play before CA4's wipe; CA4 reads the respawn | M | = | none |
| CA4 | an evade (wipe): data 0, the door shut, the dead partner respawned | base 397602 / 397705, `inst:181-198` | `cat:53`, `cat:59`, `cat:101`, `cat:107` | Wipe (a38's): Whitemane killed (gated), One `.die` at e (FALLBACK); premise `hp- 3977 0/` wk0..e; after `.revive` a Lua read of her (`whitemane back=yes`: an in-place Respawn keeps the guid, no new `seen`, 9.10); door `GO State` 1; `.debug instancedata 1` = 0 | M | = | sm-cathedral |
| CA5 | data 1 with Mograine fighting: Chaplain, Wizard, Centurion, Champion, Abbot, Monk within 82 yd attack his victim | `inst:199-217` | `cat:109-143` (six of command 68), generic 397610 `cat:40` | Pull: a Chaplain within 82 yd (a38's, 59 yd) `attack start by 4299` or in combat a..a+3 | M | D16 | sm-cathedral |
| CA6 | Mograine's fall at 1 HP: no melee, no move, lies dead, immune and unselectable, auras off, a death sound, data 2 | base 397605 (`ev:52`: HP 1, phase 0) | the same | Fall: `.damage` to 1 HP at f; `.debug instancedata 1` = 2 at f+2; forbid `gone 3976` f..f+10 | M | = | sm-cathedral |
| CA7 | data 2: the door opened | `inst:220-232` | `cat:65` | door `GO State` 0 f..f+3 | M | = | sm-cathedral |
| CA8 | data 2: Whitemane yells 2973 | `inst:220-232` | `cat:71` | chat by Whitemane f..f+3 `mn 1 mx 1` | M | = | sm-cathedral |
| CA9 | data 2: Whitemane runs to Mograine's spot (point 100) | `inst:220-232` | `cat:77` | premise: no `attack start by 3977` f0..f0+10; `move 3977 run to` f0..f0+3, no `move 3977 stop` f0..f0+10 (9.10) | M | = | sm-cathedral |
| CA10 | at the point: Scarlet Resurrection 9232 on Mograine | base 397703 (point 100, condition 999) / 397704 (point 101) | the same | `start 9232 by 3977` and `spell 9232 by 3977 hit on 3976` f0..f0+25 (9.10) | M | = | sm-cathedral |
| CA11 | revived: Whitemane's line 6532 and her spells; at 3 s Mograine stands, says 6533, casts Lay on Hands 9257; at 4 s melee, data 3, phase 2, his spells | base 397606, `gen` 9232 | the same | chat 6532 by Whitemane r..r+3, chat 6533 by Mograine r+2..r+5, `start 9257 by 3976` r+2..r+5; `.debug instancedata 1` = 3 at r+6 | M | = | sm-cathedral |
| CA12 | data 3: both into the zone's combat if out of combat | `inst:233-242` | `cat:83`, `cat:89` (43002 = 43001 and 999) | `attack start` by 3976 and by 3977 r+4..r+8 (or in combat already) | M | = | sm-cathedral |
| CA13 | Mograine's Divine Shield 1020 at half health (phase 2) | base 397607 | the same | `.damage` him to 45 % at m; `start 1020 by 3976` m..m+3 | M | = | sm-cathedral |
| CA14 | Whitemane at half health: Deep Sleep 9256, stops, goes to Mograine (guid 40029) and resurrects at point 101 | base 397702, 397704 | `cat:145` (the target by guid; the UPDATE has no condition: both worlds where `cat` is applied) | only on CA14's path (the Fallback step, a GM push before any resurrection). After a resurrection her phase is 1 and 397702 cannot fire (9.10): the Whitemane step forbids 9256 and a second 9232 | M | = | sm-cathedral |
| CA15 | Whitemane out of combat: invincible at 1 HP, phase 0 | base 397701 | the same | none: the gated kill bypasses it; a played kill is not in the card | M | = | none |
| CA16 | Mograine's Retribution Aura 8990 out of combat | base 397603 | the same | none: base data, not the module | M | = | none |
| CA17 | the kill lines 6197 (Mograine) and 6198 (Whitemane) | base 397608, 397706 | the same | none: One would have to die | E | = | none |
| CA18 | both dead: data 4 (DONE) | `inst:147-162` | no row: slot 1 stays 3 | recorded `.debug instancedata 1` after both die (not asserted) | M | D17 | sm-cathedral |

## 1.14 The Corrupted Ashbringer event (instance), "AB"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AB1 | every 5 s while not active: a player in the map wielding 22691 in the main hand starts the stand-down | `inst:420-430` | `map_player_script` `ab:174` (condition 10189023 = 43001, 189020 item 22691, slot 2 = 0, `ab:29-31`, `ab:38`) | Equip: `EquipCursorItem(16)` at q; AB5's yell q..q+7 | M | D14 | sm-ashbringer |
| AB2 | the nine Scarlet entries, Fairbanks and Mograine within 2000 yd turn faction 35 | `inst:430-460` | `ab:124-136` (command 68 per entry, generic 397624) | a Scarlet near the door: `.npc info` "Faction: 35." at q+8 (forbidden before q, a39's) | M | = | sm-ashbringer |
| AB3 | Mograine's charmer is the bearer | `inst:430-460` | `ab:137` (field set, G14) | none: no client or GM read shows the charmer guid | U | = | none |
| AB4 | the Chapel Door (11875) opens for good | `inst:460-470` (`DoOpenDoor`) | `ab:138` (SET_GO_STATE) | door `GO State` 0 at q+8 | M | = | sm-ashbringer |
| AB5 | Mograine's yell to the whole instance "Bow down! Kneel before the Ashbringer! ..." | `inst:470-477` (-1999926) | `ab:139` (397630, `ab:46`) | chat q..q+7 `mn 1` | M | = | sm-ashbringer |
| AB6 | once per instance: no second stand-down | `inst:420` (active) | slot 2 = 1 `ab:125` | the yell `mx 1` over q..q+35 (seven polls) | M | = | sm-ashbringer |
| AB7 | a Scarlet hit by the pulse 28441 stops, faces the bearer, kneels, rooted, once | `inst:276-310` | `ab:58-66`, `ab:69-117` (Passive Root 17507) | an eyes shot of a kneeling Scarlet on the walk (face, CameraZoomOut, shot) | E | D12 | sm-ashbringer |
| AB8 | kneel lines are 2 s apart at least (the instance's say timer) | `inst:296-305` | slot 3 and the door timer `ab:140-146` | forbid two kneel lines (12378-12384, 6.7) within 2 s, q..k | M | = | sm-ashbringer |
| AB9 | a kneeling Scarlet says a line one time in two, one of seven | `inst:256-274`, `inst:296-305` (`urand(0, 1)`, `urand(0, 6)`) | `ab:97` and the like (29 % four lines, 21 % three lines) | none: a chance; the lines heard are recorded | E | D13 | none |
| AB10 | Mograine hit by the pulse: faces, at 1 s unarmed and kneels | `inst:310-327`, `inst:329-340` | 397609 `ab:67`, `ab:118`, `ab:147-149` | the walk to Mograine; mark k = the first `start 28441` within 30 yd of him; AB11 is its proof | M | = | sm-ashbringer |
| AB11 | +3 s: "You hold my father's blade. ..." | `inst:340-350` (-1999920) | `ab:150` (397631) | chat by Mograine k..k+9 `mn 1 mx 1` | M | = | sm-ashbringer |
| AB12 | +13 s: Highlord Mograine at 1065.13 1399.35 30.76 (400 s, faction 35, twice the size, Mograine Cometh 28688), walks to 1148 1398.71 32 | `inst:350-370` | `ab:151`, `ab:158-161` | `seen 16062` k+10..k+20; `.npc info` at him "Faction: 35." | M | D15 | sm-ashbringer |
| AB13 | +43 s: the Highlord points, "Renault..."; the Commander faces him | `inst:370-380` (-1999923) | `ab:152`, `ab:162-163` (397634) | chat by the Highlord k+40..k+48 | M | = | sm-ashbringer |
| AB14 | +47 s the Commander stands; +49 s "Father... But... How?" | `inst:380-390` (-1999921) | `ab:153-154` (397632) | chat by Mograine k+46..k+54 | M | = | sm-ashbringer |
| AB15 | +53 s: "... I AM ASHBRINGER." | `inst:390-395` (-1999924) | `ab:164` (397635) | chat by the Highlord k+50..k+58 | M | = | sm-ashbringer |
| AB16 | +64 s: the battle roar | `inst:395-400` | `ab:165` | none: an emote with no chat line; the shot at k+65 shows it | E | = | none |
| AB17 | +68 s: unarmed, begs, "Forgive me, father!" | `inst:400-405` (-1999922) | `ab:155-157` (397633) | chat by Mograine k+65..k+73 | M | = | sm-ashbringer |
| AB18 | +71 s: Forgiveness 28697 on the Commander, who dies | `inst:405-410` | `ab:166` | `start 28697 by 16062` k+68..k+76; Mograine dead (`hp- 3976 0/` or UnitIsDead) by k+80 | M | = | sm-ashbringer |
| AB19 | +75 s: "You are forgiven..." | `inst:410-415` (-1999925) | `ab:167` (397636) | chat by the Highlord k+72..k+80 | M | = | sm-ashbringer |
| AB20 | +80 s: the Highlord gone | `inst:415-419` (UnSummon) | `ab:168` | `gone 16062` k+77..k+86 (GM off: `.gm on` hides) | M | = | sm-ashbringer |

The `inst` sub-ranges of AB11-AB20 are the event chain's steps inside `inst:329-419`, in order; the builder cites the chain range.

## 1.15 Dead code, base data, objects ("DC", "T", "X", "Q")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DC1 | Azshir the Sleepless' AI | `azs` (105 lines) never registered (`README.md:25`); 6490 runs its base EventAI on both worlds | none | none: nothing of the file runs | U | = | none |
| DC2 | the Headless Horseman's placeholder | `hh` (99 lines) never registered; no creature names it (`doc`) | none | none | U | = | none |
| DC3 | the instance's unused texts -1999916, -1999917, -1999918, -1999928 | `inst` (declared, never said) | none | none | U | = | none |
| T1 | the base EventAI of the Scarlet trash (1.1) | base | the same | none: not this module | M | = | none |
| T2 | Duke Dreadmoore: health 20.1 % at reset, lines 30237 / 30238 | mod-miscellaneous `random_scripts_2.cpp:851-885` | the same | none: not this module | M | D19 | none |
| T3 | Mograine and Whitemane are base EventAI everywhere, spell lists 39760 / 39770 | base | the same | W3 recorded in sm-cathedral's Fairbanks read; their EventAI is the CA rows | M | = | sm-cathedral |
| T4 | the Highlord's template names `boss_highlord_mograine` | base, mod-naxxramas | the same; summoned with the null AI (`ab:21-22`) | none: no read tells the AI class of a faction-35 summon without `.npc aiinfo` at him (6.12) | M | D15 | none |
| T5 | Scorn's spawn under game event 81 | base | the same | SC7 | M | = | sm-scorn |
| X1 | the doors and the lever (1.2) | base `gameobject`, `go_herod_lever` | the same; `ar:249-250` replace the lever's base `gameobject_scripts` | the cards' `GO State` reads (HE14, LV1, CA2, CA4, CA7, AB4) | M | = | sm-herod-death, sm-cathedral, sm-ashbringer |
| X2 | the Secret Door 11876 and its Torch 11894 by Fairbanks' room | base (6.5) | the same | sm-fairbanks' way in: `{ click = 11894 }`, door `GO State` 0 | M | = | sm-fairbanks |
| Q1 | the Corrupted Ashbringer 22691: level 60, two-handed swords | base `item_template` (6.8) | the same | sm-ashbringer Setup premise: equipped (`GetInventoryItemLink('player', 16)`) | M | = | sm-ashbringer |
| Q2 | the Chapel Door's lock (the Scarlet Key) | base `gameobject_template` 104591 (6.5) | the same | sm-cathedral / sm-fairbanks way in: `.additem` of the key (FALLBACK), a click | M | = | sm-cathedral, sm-fairbanks |

## 1.16 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | the health thresholds | `<= 60.0 / 50.0 / 35.0 / 30.0 / 25.0 %` floats | EventAI HP rules on integer percent, set one below: 59, 49, 34, 29, 24 (`ar:84-85`, `:90`, `:96`, `:102`, `:105`, `:114`) | none: the rows fire within one percent of the C++; the cards push five points below (Feralas F1 lesson: never read at the boundary) | nobody |
| D2 | Fairbanks' Dispel Magic | never (`fb:120-128`) | at 20 s, then every 30 s (Q4) | **module wrong, medium** (SM2 item 1); the rows carry the meant behaviour | sm-fairbanks Dispel: red on C++ worlds until the fix |
| D3 | Fairbanks' Heal | only if he is under 25 % when his 30 s timer runs out; else never (`fb:85-91`) | at the crossing of 24 %, then every 30 s (Q3) | **module wrong, medium** (SM2 item 2) | sm-fairbanks Low: red on C++ worlds until the fix |
| D4 | Herod's myrmidons when he leaves his room | a combat state with his victim, no threat (`he:108-123`, `Unit.cpp:6563-6568`): whether they attack is not proven | ATTACK his victim (`ar:177`) | **module suspected, medium** (SM2 item 3) | sm-herod Room: the C++ run decides |
| D5 | Herod's root in the whirl | unit state ROOT (`he:191-203`) | Passive Root 17507 (`ar:179`, `ar:183`) | none: no card reads 17507 | nobody |
| D6 | the trainees' start | a trainee that fights before its 1-6 s does not walk later; one whose timer ran out first walks (Q1, Q2, `ar:11-13`) | the other way round in both cases | accepted, low | nobody (HE16 reads only that they come) |
| D7 | the lever itself | `OnUse` true: no animation, no `gameobject_scripts` | the lever animates (Q7) | none: the door is the same | nobody |
| D8 | Doan's cast at half health | the update returns while a spell is cast at <= 50 %, holding the other timers (`doan:86-88`) | nothing held (Q5) | none: a cast's length | nobody |
| D9 | Scorn after an evade | straight to his last waypoint (`sc:68-75`) | home first, then the path (Q6) | accepted, low | sm-scorn Reset reads only "moving again" |
| D10 | Scorn's Mind Flay and Frost Nova in the Volley's second | skipped by `DoCast` while the Volley is cast (if 22643 has a cast time, 6.6) | EventAI refuses a cast while casting as well (to be read) | open | sm-scorn records the counts |
| D11 | Herod's Rushing Charge gate | the victim beyond melee range + 10 yd (`he:220`) | condition 189005, type 38 range 15 (`ar:33`) | none | nobody |
| D12 | the kneel's root | unit state ROOT (`inst:296`) | Passive Root 17507 (`ab:15`) | none: no card reads 17507 | nobody |
| D13 | the kneel-line odds | 1/2 x 1/7 each | 29 % x 1/4, 21 % x 1/3 (7.25 % and 7 % each) | none | nobody |
| D14 | the poll | the instance's 5 s timer, the main hand | the map's clock, 5000 ms, item 22691 equipped (condition type 3) | none: 0-5 s either way; the item is a two-hander | nobody |
| D15 | the Highlord's AI | `boss_highlord_mograineAI` (mod-naxxramas) when that module loads: every hook returns off map 533; the SM instance is cast to `instance_naxxramas` and never used there | the null AI (`ab:21-22`) | none while he is faction 35 and every hook keeps its map guard | nobody |
| D16 | the assist's target | Mograine's victim (`inst:199-217`) | the aggro event's target (`cat:18-19`) | none at the pull: the same unit | nobody |
| D17 | data 4 when both are dead | set (`inst:147-162`) | not set: slot 1 stays 3 | none seen: `SetData` has no case for 4; the value is only saved | sm-cathedral records it |
| D18 | Vorrel's line | the instance's stored GUID of entry 3981 | guid 39850 | none in a normal instance | nobody |
| D19 | Duke Dreadmoore | mod-miscellaneous | the same module where loaded | not this module; follows that module's world | nobody |

Equal by construction: the pulls and their lines (HE2, DO1, LK1, TH1, VI1), every spell timer with one cast per period (HE5, HE6,
DO2, DO3, LK3, TH2-TH4, VI2, SC2, SC3, FB1, FB2), the once-only flags (HE8, DO5, FB5), the myrmidon summon and despawns (HE1, HE11,
HE12), the trainees' count and line (HE13, HE15), the base EventAI of Mograine and Whitemane (CA1, CA4, CA6, CA10, CA11, CA13-CA17),
the Ashbringer's timeline (AB10-AB20: the rows' delays 0 / 1 / 3 / 13 and the Highlord's +30 / +40 / +51 / +58 / +62 / +67 from his
summon give +43 / +53 / +64 / +71 / +75 / +80, the C++'s).

### 1.17 Under the loaded module

On a C++ world the eight module entries find their script by name first (`CreatureAISelector.cpp`): where `ar` is applied beside the
module (`ai_name` EventAI, W3), its rules never run, so nothing runs twice. The map's instance data is `instance_scarlet_monastery`:
condition 43001 (type 63, the generic store) is false, so every `cat` and `ab` row is idle; the only row of the three sets that
changes a C++ world is `cat:145` (397702's target by guid 40029, the same Mograine). Mograine and Whitemane run their base EventAI on
both worlds; their command 37 calls the C++ `SetData` on a C++ world and the generic store on a rows world.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a15 (203 lines, i2, hand-written) | Herod 89097: the Blades of Light yell, Whirlwind, the myrmidons joining (`.go xyz 1928.03 -368.61 18`), a second pull; his death: the trainee line, three trainee hits, `seen 6575` exactly 20 (C++ leg); Doan 40124: `.damage 8500` below 49 %, "Burn in righteous fire!", `spell 9435 by 6487` within 12 s, Silence held (forbid 14 s, expect 26 s), Arcane Explosion; One at 40; Herod's aggro line as the control | mostly; it switches the world by `module unload/load` (not allowed now) and unbinds 189 by `.instance unbind 189` | **rewritten** as sm-herod, sm-herod-death and sm-doan |
| a15-i3 (151 lines, i3) | a15 without the module lines, with a step 5 of its own | the same | **removed**: the new cards run on both worlds |
| ar15 (82 lines) | Scorn summoned by `.npc summon 14693` (his spawn 2350 is held by event 81); his round by `.gps` prefixes (points 0, 3, 5, 7, back south), GM on | the round only; no spell is read; `.gm on` hides dead and despawned units and stops combat (Feralas 9.3) | **rewritten** as sm-scorn (round with GM off, spells, reset) |
| a38 (204 lines, i3, rows) | the Cathedral: `.go xyz 1135 1390 31 189` past the Chapel Door (STALL FALLBACK); W2 at Fairbanks; door 11877 `GO State` and `.debug instancedata 1`; Mograine `.damage 20000` to 1 HP; the door opens; the 2973 yell; Whitemane hit as she comes; Whitemane at 50 %: Deep Sleep 9256 and `start 9232`; a wipe by `.die`: Whitemane back, door shut, data 0; the assist (a Chaplain at 59 yd idle before, fighting after); Mograine's real death, a wipe, his respawn | yes; the `.go` past the Chapel Door breaks the rule "no .go past a door" | **rewritten** as sm-cathedral (the door by its key, CA9-CA13 added) |
| a38c (204 lines, i2, C++) | the same steps, the C++ world | the same | **removed** |
| a39 (138 lines, i3, rows) | the Ashbringer: `.levelup` to 60, `.learn 202`, `.additem 22691`, `EquipCursorItem(16)`; faction 35 forbidden before and read after; "Bow down!" exactly once; Chapel Door `GO State` 0; the walk to 1141 1396; the speech lines; the Highlord at faction 35; the Commander dead; the Highlord gone; FALLBACK `.go xyz 1055 1399 30.8` outside the door | yes | **rewritten** as sm-ashbringer (the kneel shot, the gap, Fairbanks' transform added) |
| a39c (137 lines, i2, C++) | the same | the same | **removed** |

Rewritten 4 (a15 into three, ar15, a38, a39), new 4 (sm-loksey, sm-thalnos, sm-vishas, sm-fairbanks), removed 3 (a15-i3, a38c,
a39c). `retire` in `sm_cards.py` removes the seven old folders with their `MAP.tsv` entries (lines 481-487) and `INDEX.md` entries
(lines 21-22, 314-317, 352), and the flat `Claude outputs/karty/test/<id>.toml` on trt main where one exists (memory: retire removes
the flat).

## 3. Gap classes (every E and U line)

- **E** (9): HE9, TH7, VI5, CA17 (a kill line needs One dead); DO4, FB3 (a second attacker); AB7, AB16 (eyes: a kneel and a roar
  are shots); AB9 (a chance).
- **U** (4): AB3 (the charmer guid has no read); DC1, DC2, DC3 (dead code and unused texts: nothing runs).

## 4. Party spec

One alone. Level 40 for the boss cards (a15's: the bosses are 32-42; a level-60 One kills them inside the timer windows and their
spells miss), 60 for sm-ashbringer (the blade's level, `.levelup`, read by `UnitLevel('player')`). One holds a boss by melee and keeps
alive by `.modify hp` heals between reads (it sets max too: fine on One, never on a boss); the boss's health only by `.damage` pushes.
Two is not used: DO4 and FB3 stay E. If a later round wants them, a grouped login (One 1, Two 4, the memory recipe) puts Two on the
threat list and the two rows become M in sm-doan and sm-fairbanks.

## 5. Card plan (10 cards)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| sm-herod | `Herod` | i2 (or i1 / w2) | i3 (or w1) | Setup; Pull; Charge; Whirl; Frenzy; Room; Reset | W2, W3, HE1-HE8, HE10, HE11 | 150 s |
| sm-herod-death | `Herod` | i2 | i3 | Setup; Pull; Death; Trainees; Lever | W2, W3, HE1, HE12-HE16, LV1, X1 | 120 s |
| sm-doan | `Doan` | i2 | i3 | Setup; Pull; Bubble; After | W2, W3, DO1-DO3, DO5-DO7, DO9 | 90 s |
| sm-loksey | `Loksey` | i2 | i3 | Setup; Pull; Bloodlust | W2, W3, LK1-LK3 | 70 s |
| sm-thalnos | `Thalnos` | i2 | i3 | Setup; Pull; Timers; Low | W2, W3, TH1-TH6 | 90 s |
| sm-vishas | `Vishas` | i2 | i3 | Setup; Pull; Sixty; Thirty; Death | W2, W3, VI1-VI4, VI6 | 80 s |
| sm-scorn | `Scorn` | i2 | i3 | Setup; Round; Fight; Reset | W2, W3, SC1-SC7, T5 | 150 s |
| sm-fairbanks | `Fairbanks` | i2 | i3 | Setup; Pull; Dispel; Timers; Low | W2, W3, FB1, FB2, FB4-FB6, X2, Q2 | 110 s |
| sm-cathedral | `Mograine-Whitemane` | i2 | i3 | Setup; Pull; Fall; Fallback; Whitemane; Wipe; Both (9.8) | W2, W3, W4, T3, CA1, CA2, CA4-CA14, CA18, X1, Q2 | 240 s |
| sm-ashbringer | `_events` | i2 | i3 | Setup; Equip; Walk; Redemption; Inquisitor | W2, W3, W4, AB1, AB2, AB4-AB6, AB8, AB10-AB15, AB17-AB20, FB7, Q1 | 200 s |

Ten cards, none built. Every card runs on both worlds and is written to the C++, except where the C++ is proven wrong (A16): FB4 and
FB6 are written to the meant behaviour, which the rows carry. **Expected reds.** C++ worlds: sm-fairbanks Dispel (D2) and Low's Heal
(D3) until SM2 items 1-2 are fixed; sm-herod Room if SM2 item 3 holds (the first C++ run decides; if the C++ myrmidons do attack,
there is no red and item 3 is struck). Rows worlds: none expected; the rows are written to the meant C++ throughout. Recorded only,
never red: TH5, SC4, SC5, CA18.

### 5.1 Card spec

A generator `test-cases/Scarlet-Monastery/sm_cards.py` on the pattern of `Feralas/fe_cards.py` and `Azshara/az_cards.py` (`render`,
`write_card`, `update_map`, `retire`, `pick`, `pick_alive`, `gm_kill`, `hp_to`, `lab_proof`, `engage_at_spawn`, `back_off`,
`gps_probe`, `trtheard`, `FERR`). Each card's `[card]`: `dungeon = "Scarlet-Monastery"`, `suites = ["Scarlet-Monastery"]`, `covers =
["modules/mod-scarlet-monastery/"]`, `depends` = the module, `rows:Scarlet-Monastery`, `trt:crates/trt/`; a header comment naming its
C++ run and its rows run, and its ROWS_PENDING list (empty for all ten; the rows exist). Quotes cite the row ids. English text.

Rules every card keeps:
- **Setup premises, said, with room.** `.instance unbind all` outside the map, a fresh instance; W2 waits for its reply (`wait_for`
  20 s) in a 22 s window; `lab_proof` puts a `.gps` round trip between the pick and `.npc aiinfo`; the unit's `seen <entry>` at the
  hop; One's level set and read. A premise failure is "nelze posoudit". FERR from Setup.
- **A card tests only its own thing.** The Setup sets only the state the subject needs, read from the module and the rows and cited (the C++ line, the row id). It does not start with walks: it first clears the interfering trash by AoE, then reaches the subject with one teleport (`.go creature` / `.go xyz`) next to him, on his level, within pull reach, followed by a `.gps` same-level premise (|dz| < 3, distance <= 15 yd); a walk stays only when the walk is the subject, and then the card states `setup_reason`. No per-spawn hops, no kill of a unit the subject does not need dead.
- **The trash clear (replaces the hop-and-kill per spawn of 9.7).** Clear only the trash that interferes with the subject (it would join the fight, stand on the walk, or is a unit the card reads; sm-ashbringer keeps its event NPCs), by the server-side clear action or by `.aoedamage`, as far as possible from outside, where a hop in would aggro. Then one teleport next to the subject, on his level, within pull reach, followed by a `.gps` same-level premise (|dz| < 3, distance <= 15 yd). A walk-in to a unit uses navmesh `walk_to` legs, never a straight `until CheckInteractDistance` hold, unless the same-level premise came first. "Hop" means a GM `.go` teleport. No per-spawn hops, no hop-again retry, no name pick per spawn. Marks `tc0` / `tce`. A walk stays only when the walk is the subject, and then the card states `setup_reason`. The premise stays a wire read of the deaths: `hp- <entry> 0/` per entry after `tce`, with min counts of the listed spawns that interfere. The lists of 9.7 are candidates for the clear, not hops.
- **Played where a player can.** One walks to the boss, pulls it by a swing (`AttackTarget()`), clicks doors, levers and the torch
  (`{ click = guid }`), equips the blade from the bag. GM only for the setup (`.instance unbind`, `.levelup`, `.learn 202`,
  `.additem`, `.npc summon 14693`), the reads (`.npc aiinfo`, `.npc info`, `.gps`, `.debug instancedata 1`, `.gobject` state), the
  health pushes (`.damage`) and the gated kills, each FALLBACK marked. No `.go` past a door. No `.event`. No `.gm on` across a read of
  `gone` / `seen` (it hides dead and despawned units and stops combat): the read hop to Fairbanks for W2 in sm-cathedral and
  sm-ashbringer is the one `.gm on` stretch, closed by `.gm off` back at the Chapel Door before any read.
- **Every window hangs on a mark** set by the act and ends inside its step; the server clock of the act, not the heard moment.
- **Health is a ratio.** `UnitHealth('target')` of an enemy is raw: a percent is `UnitHealth / UnitHealthMax` (Feralas 9.4).
- **Shots:** face, then `CameraZoomOut(10)`, then the shot, no step back (Azshara 9.6).

Per card:
- **sm-herod.** Setup: `.go xyz 1928.03 -368.61 18 189`, W2 / W3 at Herod. Pull: walk in, swing at a; HE1 (`seen 4295` new guids `mn
  4 mx 4` a..a+3), HE2, HE3. Charge: One steps 20 yd back at c; HE4. Whirl: HE5 Cleave a+11..a+14; HE6 at w; HE7 (One walks 10 yd off
  at w+2, `.gps` at Herod w+3 / w+9 moved < 1 yd, no Cleave w..w+10). Frenzy: `.damage` to 45 % at h; HE8. Room: One walks out of the
  room toward the hall door (40 yd from the center) at r with Herod following; HE10 (a summoned myrmidon attacks One r..r+5). Reset:
  One `.die` at e; HE11 (`gone` the summoned four e..e+6); `.revive`.
- **sm-herod-death.** Setup as sm-herod plus door 32250 `GO State` 1. Pull: swing at a; HE1. Death: gated kill at d (`.die` on
  Herod, FALLBACK); HE12, HE13 (`seen 6575` `mn 20 mx 20` d..d+5), HE14 (door 0 at d+3), HE15. Trainees: One at 1965 -431; HE16
  (`mn 5` trainee hits d..d+25); One heals and kills nothing. Lever: click 32260 at l1 (door 1 at l1+2), again at l2 (door 0 at l2+2)
  (LV1). Out: `.revive` if needed.
- **sm-doan.** Setup: the Library start, walk to 40124, W2 / W3. Pull at a: DO1, DO2 (a+2..a+5), DO3 (a+14..a+17). Bubble: `.damage`
  to 45 % at h (after a+17); DO5 (the yell, `aura+ 6487 9438` h..h+3), DO6 (`start 9435` h..h+12), DO7 (no 8988 / 9433 while 9438 is
  up). After: DO9 (`start 9433` within 9 s of `aura- 6487 9438`). Out: gated kill.
- **sm-loksey.** Setup: walk to 40088, W2 / W3. Pull at a: LK1, LK2 (the hound's entry from 6.6). Bloodlust: LK3 at a+19..a+22 and
  a+39..a+42 (One kills the hound first or heals). Out: gated kill.
- **sm-thalnos.** Setup: walk to 39934, W2 / W3. Pull at a: TH1, TH2. Timers: TH3 (a+7..a+40), TH4 (a+9..a+30), TH5 recorded
  (a+39..a+42). Low: `.damage` to 30 % at h (after a+42); TH6. Out: gated kill.
- **sm-vishas.** Setup: walk to 27443, W2 / W3, Vorrel `seen` (39850). Pull at a: VI1, VI2. Sixty: `.damage` to 55 % at h1; VI3.
  Thirty: `.damage` to 25 % at h2; VI4. Death: gated kill at d; VI6 (Vorrel's line d..d+3).
- **sm-scorn.** Setup: walk to 1797 1308 in the Graveyard; `.npc summon 14693` (FALLBACK, SC7); W2 / W3 at him. Round: three
  `.gps` 10 s apart (SC1). Fight: swing at a, One healed, no push; SC2 (a+44..a+47), SC3 (a+29..a+32), SC4 / SC5 recorded
  (a+29..a+52). Reset: One `.die` at e, `.revive`; SC6 (moving again e+20..e+30). Out: gated kill of the summon.
- **sm-fairbanks.** Setup: `.go xyz 1055 1399 30.8 189`, `.additem` the Scarlet Key (Q2, 6.5), click the Chapel Door, walk past
  Mograine (One at 40, 10 yd off; level 42 aggro: section 7), click the Torch 11894 (X2), walk in; W2 / W3 at 40039. One casts a
  magic buff on himself (his class's, said). Pull at a. Dispel: FB6 (a+19..a+23). Timers: FB1 (a+9..a+12), FB2 (a+29..a+32). Low:
  `.damage` to 20 % at h >= a+35; FB4 (h..h+5), FB5 (once over h0..he, a second push after the Heal, 9.11). Out: gated kill.
- **sm-cathedral.** Setup: `.go xyz 1055 1399 30.8 189`, the W2 read hop to Fairbanks (`.gm on`, `.go creature 40039`, `.npc aiinfo`,
  back to 1055 1399, `.gm off`), W4; the key, the Chapel Door, the walk to 1135 1390; door 11877 `GO State` 1. Pull at a: CA1, CA2,
  CA5. Fall: `.damage` Mograine to 1 HP at f; CA6, CA7, CA8, CA9, CA10 (mark r); CA11, CA12 on the point-100 path. Fallback (9.8):
  with no point-100 revival, CA14's push and CA11, CA12. Whitemane: `.damage` her to 45 % at w; CA14 (point-100 path). Then Mograine to 45 % at m: CA13. Wipe: gated kill of Whitemane, One `.die` at e; CA4; `.revive`. Both: pull
  again, gated kills of both; CA18 recorded.
- **sm-ashbringer.** Setup: `.levelup` to 60, `.learn 202`, `.additem 22691`, `.go xyz 1055 1399 30.8 189`, the W2 read hop to
  Fairbanks (as sm-cathedral), W4; a Scarlet's `.npc info` without "Faction: 35." Equip: `EquipCursorItem(16)` at q; AB1, AB4, AB5,
  AB2 at q+8; AB6 over q..q+35. Walk: through the open door to 1141 1396; the kneel shot (AB7), AB8. Redemption: k at the first pulse
  near Mograine; AB11-AB15, AB17-AB20 (shot at k+65 for AB16). Inquisitor: click the Torch 11894, walk into Fairbanks' room; FB7
  (`aura+ 4542 28443` within 6 s of entering his sight).

## 6. Open SELECTs (the lab, read-only)

Thirteen points (twelve SELECTs and one log read). Run each on the world DB of i1, i2, w2, i3 and w1 and answer per world in
the port notes, then a section 9.x here. Points 1, 2, 5, 6 and 13 matter first.

1. The templates per world (W3, T3, T4):
   ```sql
   SELECT `entry`, `name`, `ai_name`, `script_name`, `faction`, `flags_extra`, `unit_flags`, `spell_list_id`, `movement_type` FROM `creature_template` WHERE `entry` IN (3974, 3975, 3976, 3977, 3981, 3983, 4295, 4542, 4543, 6487, 6490, 6575, 14693, 16062, 61972);
   ```
2. Which worlds carry each rows set (expected on rows worlds: `ar` 47 rules, `cat` rows under 43001 more than 0, `ab` 10 rules and the poll; on C++ worlds the counts tell which sets ride along idle):
   ```sql
   SELECT COUNT(*) AS `ar_rules` FROM `creature_ai_events` WHERE `id` IN (397401, 397402, 397501, 397502, 397503, 397504, 397505, 397506, 397507, 397508, 397509, 397511, 398301, 398302, 398303, 398304, 398305, 398306, 429590, 454201, 454202, 454203, 454204, 454205, 454206, 454207, 454301, 454302, 454303, 454304, 454305, 454306, 454307, 648701, 648702, 648703, 648704, 648705, 648706, 648711, 657501, 657502, 1469301, 1469302, 1469303, 1469304, 1469305);
   SELECT COUNT(*) AS `cat_rows` FROM `creature_ai_scripts` WHERE `condition_id` = 43001 AND `id` IN (397601, 397602, 397605, 397705);
   SELECT COUNT(*) AS `ab_rules` FROM `creature_ai_events` WHERE `id` IN (397609, 429402, 429503, 429806, 429907, 430004, 430104, 430204, 430307, 454005);
   SELECT * FROM `map_player_script` WHERE `map_id` = 189;
   SELECT * FROM `instance_data_slot` WHERE `map` = 189;
   SELECT `condition_entry`, `type`, `value1`, `value2`, `value3`, `flags` FROM `conditions` WHERE `condition_entry` IN (999, 1000, 117, 43001, 43002, 189001, 189002, 189004, 189005, 189010, 189011, 189012, 189013, 189020, 10189023, 10189024, 209053, 309310, 3600101, 3600104, 800010);
   ```
3. The base Cathedral rules per world (CA1-CA17), and 397702's target after `cat:145`:
   ```sql
   SELECT `id`, `creature_id`, `condition_id`, `event_type`, `event_inverse_phase_mask`, `event_param1`, `event_param2`, `action1_script` FROM `creature_ai_events` WHERE `creature_id` IN (3976, 3977) ORDER BY `id`;
   SELECT `id`, `delay`, `command`, `datalong`, `target_type`, `target_param1`, `condition_id` FROM `creature_ai_scripts` WHERE `id` IN (397601, 397602, 397605, 397606, 397702, 397703, 397705) ORDER BY `id`, `delay`, `priority`;
   SELECT `id`, `delay`, `command`, `datalong`, `condition_id` FROM `generic_scripts` WHERE `id` IN (9232, 397610) ORDER BY `id`, `delay`, `priority`;
   ```
4. The spawns the cards stand on:
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `movement_type` FROM `creature` WHERE `guid` IN (40088, 40124, 89097, 39934, 27443, 39850, 2350, 40039, 40029, 39946, 2583097);
   SELECT * FROM `game_event_creature` WHERE `guid` = 2350;
   ```
5. The doors, the lever, the torch and their scripts (X1, X2, Q2):
   ```sql
   SELECT g.`guid`, g.`id`, t.`name`, t.`type`, t.`flags`, t.`data0`, t.`data1`, t.`script_name`, g.`state` FROM `gameobject` g JOIN `gameobject_template` t ON t.`entry` = g.`id` WHERE g.`guid` IN (11875, 11876, 11877, 11881, 11894, 32250, 32260);
   SELECT * FROM `gameobject_scripts` WHERE `id` IN (11875, 11876, 11881, 11894, 32250, 32260);
   SELECT `entry`, `name`, `LockID` FROM `item_template` WHERE `entry` = 7146;
   ```
6. The spells: cast times, channels, the hound (D10, SM2 items 4-5, LK2):
   ```sql
   SELECT `entry`, `name`, `castingTimeIndex`, `durationIndex`, `attributesEx`, `effect1`, `effectMiscValue1`, `effectApplyAuraName1` FROM `spell_template` WHERE `entry` IN (8260, 8989, 8269, 15496, 9433, 8988, 13323, 9438, 9435, 17164, 6742, 1106, 8814, 8053, 16079, 2767, 28873, 22643, 17313, 29849, 12039, 12096, 8399, 11647, 15090, 8282, 28441, 28443, 28688, 28697, 9232, 9256, 9257, 1020, 8990, 17507);
   ```
7. The texts the cards read (module ids and base broadcasts):
   ```sql
   SELECT `entry`, `content_default`, `type` FROM `script_texts` WHERE `entry` BETWEEN -1189022 AND -1189000 OR `entry` BETWEEN -1999928 AND -1999916;
   SELECT `entry`, LEFT(`male_text`, 80), LEFT(`female_text`, 80), `chat_type` FROM `broadcast_text` WHERE `entry` IN (2847, 2973, 6197, 6198, 6532, 6533, 12378, 12379, 12380, 12381, 12382, 12383, 12384, 30237, 30238);
   ```
8. The blade (Q1, AB1):
   ```sql
   SELECT `entry`, `name`, `InventoryType`, `RequiredLevel`, `RequiredSkill`, `spellid_1`, `spelltrigger_1` FROM `item_template` WHERE `entry` = 22691;
   ```
9. The wing entrances (1.3):
   ```sql
   SELECT `id`, `target_map`, `target_position_x`, `target_position_y`, `target_position_z` FROM `areatrigger_teleport` WHERE `target_map` = 189;
   ```
10. The paths (HE16, SC1): the rows' and anything else on those entries:
    ```sql
    SELECT `id`, COUNT(*) FROM `creature_movement_special` WHERE `id` IN (657501, 657502) GROUP BY `id`;
    SELECT `entry`, COUNT(*) FROM `creature_movement_template` WHERE `entry` IN (14693, 6575, 3975) GROUP BY `entry`;
    SELECT `id`, COUNT(*) FROM `creature_movement` WHERE `id` IN (2350, 39850) GROUP BY `id`;
    ```
11. Any other EventAI on the module's entries (expected only the `ar` ids; a hit means rows written elsewhere):
    ```sql
    SELECT `id`, `creature_id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` IN (3974, 3975, 3983, 4542, 4543, 6487, 6575, 14693, 3981, 16062) AND `id` NOT IN (397401, 397402, 397501, 397502, 397503, 397504, 397505, 397506, 397507, 397508, 397509, 397511, 398301, 398302, 398303, 398304, 398305, 398306, 454201, 454202, 454203, 454204, 454205, 454206, 454207, 454301, 454302, 454303, 454304, 454305, 454306, 454307, 648701, 648702, 648703, 648704, 648705, 648706, 648711, 657501, 657502, 1469301, 1469302, 1469303, 1469304, 1469305);
    ```
12. The Highlord's AI on a C++ world (D15; a read, not a SELECT, if 230 can): on i2, the Ashbringer event run by a39c's last run, or
    `.npc aiinfo` at a summoned 16062; and whether mod-naxxramas is loaded on each world (the log of point 13).
13. (A log read, not a SELECT.) The latest startup log of each world: the `[mod-scarlet-monastery]` line (W1), the
    `[mod-naxxramas]` and `[mod-miscellaneous]` lines (D15, D19), any `ScriptName` / `Script not found` line naming the ten names,
    and any "boss_four_horsemen_shared ctor could not get instance data" line (D15).

## 7. Notes for the first runs (guesses, said)

- One at level 40 against level 32-42 bosses: their spells may still miss; the cards read `start <spell> by <entry>` (the cast),
  never the aura on One.
- Herod's room: the myrmidons stand in the hall outside it (89065-89092); leading Herod out (HE10) may pull a standing myrmidon by
  proximity. The Room step reads only the four summoned guids (recorded at the pull), not the hall's.
- Herod's Whirlwind root (HE7): the `.gps` at Herod needs him selected; a GM `.gps` reads the selection. One stays within his reach so
  he does not evade.
- Doan's bubble at 45 %: a15 pushed with `.damage 8500` below 49 %; push by percent of `UnitHealthMax`, not a fixed number.
- Thalnos' Shadow Bolt every 2 s keeps him casting; if 1106 has a cast time (6.6) his other timers are refused often (SM2 item 5):
  TH3 / TH4 get two-period windows and TH5 is recorded until the first C++ run shows the rate.
- Scorn summoned by `.npc summon` stands where One stands: summon him at his spawn point (1797.17 1308.18), not elsewhere, so his
  round starts at its own points. The summon despawns at a reset? The Reset step reads movement only; if he is gone, it is a premise
  failure, said.
- The Cathedral at level 40: Mograine's and the Scarlets' aggro ranges reach One on the walk past (level 42 vs 40). sm-fairbanks
  walks the hall's south side to the Torch; if Mograine pulls, the card is "nelze posoudit" and the next round uses a 60 One with
  heals.
- The Chapel Door: its lock (6.5) decides between the key and the inside lever 11881 (reachable only from inside).
- Fairbanks' flags_extra 2 (`rr`): he does not aggro on sight; the Pull is One's swing.
- The Ashbringer's speech is anchored on k, the first pulse near Mograine (the pulse every 5 s): windows have +5 s of slack for it.
- `.gm on` hides dead and despawned units: AB18 / AB20 and CA6 / HE12 read with GM off.
- The as_rows file is skipped on i1 (`doc`: its core has no G15 interval column): i1 is a C++ world only for these cards.
- Herod's and the trainees' bodies: 20 trainees for 180 s; the next card in the same instance would meet them: each card unbinds
  first.

## 8. Coverage check (Opus, 2026-11-02)

Board task SM1. An independent inventory of the module (ten registered names, two never registered files, 1989 lines) against
`sql/base`: every entry naming one of the scripts (the eight creature entries, the lever), the instance's entries (nine Scarlet
entries, Fairbanks, Mograine, Whitemane, Vorrel, the Highlord), the summons (myrmidons, trainees, the hound, the Highlord), the doors
and the event-81 spawn; against the d6 rows at 15c05c6ce (`ar`, `cat`, `ab` and their restores) and the base EventAI of 3976 / 3977.

### 8.1 Every row to its card

Read by a card: W2, W3, HE1-HE8, HE10-HE16, LV1, DO1-DO3, DO5-DO7, DO9, LK1-LK3, TH1-TH6, VI1-VI4, VI6, SC1-SC7, FB1, FB2,
FB4-FB7, CA1, CA2, CA4-CA14, CA18, AB1, AB2, AB4-AB6, AB8, AB10-AB15, AB17-AB20, T3, T5, X1, X2, Q1, Q2 (TH5, SC4, SC5, CA18
recorded, not asserted). No card: W1, HE17, LV2, DO8, CA3, CA15, CA16, T1, T2, T4 (each with its reason); E: HE9, DO4, TH7, VI5,
FB3, CA17, AB7, AB9, AB16 (AB7 and AB16 have a shot in sm-ashbringer); U: AB3, DC1, DC2, DC3.

### 8.2 Rows defects and module defects

Rows defects: none found. The rows carry the meant behaviour where the C++ is wrong (D2, D3) and two accepted deviations (D6, D9,
`ar:11-15`). D4 and D10 wait on the first C++ run.

Module defects, the **SM2 list** (a fix on a branch off fork/1181dev):
1. `fb:120-128`: Dispel Magic tests `Dispel_Timer` (20000, never lowered) but lowers and resets `DispelMagic_Timer`: the cast never
   comes. Medium. The rows do not copy it (Q4, `ar:106`). Fix: one timer, 20 s then 30 s.
2. `fb:85-91`: the Heal timer counts down only in the `else`; when it runs out while he is above 25 %, `Heal_Timer -= diff` wraps the
   uint32 and no Heal comes for the fight. Medium. The rows do not copy it (Q3, `ar:102`). Fix: count down always, cast when both
   hold.
3. `he:108-123`: the room check puts the summoned myrmidons in combat with Herod's victim by `SetInCombatWith` (a combat state, no
   threat, `Unit.cpp:6563-6568`); a creature in combat with an empty threat list evades rather than attacks. Suspected, medium if the
   C++ run shows no attack (sm-herod Room). The rows do not copy it (they ATTACK, `ar:177`). Fix: `AddThreat` + `AttackStart`.
   **Struck by round 1 (9.4):** the four summoned myrmidons attacked One on i1; no fix.
4. `sc:94-123`: Volley, Mind Flay and Frost Nova share the 30 s start and Mind Flay the Volley's 20 s period; `DoCast` skips a cast
   while another is cast (`CreatureAI.cpp:369-375`) and the timers reset anyway, so Mind Flay (and Frost Nova on shared seconds) is
   lost whenever 22643 has a cast time (6.6). Low. The rows probably copy it (EventAI refuses a cast while casting; D10). Fix: stagger
   the timers, or reset only on a taken cast. **Holds after round 1 (9.4):** no Mind Flay in 53 s on i2.
5. `th:86-115`: Thalnos' timers reset whether the cast was taken; Shadow Bolt every 2 s keeps him casting (if 1106 has a cast time),
   so Flame Shock, Flame Spike and Fire Nova are refused and wait a whole period. Low. The rows copy it (the same refusal).
   **Proven by round 1 (9.4):** no Flame Spike in 44 s on i1, both chances inside a Shadow Bolt cast.
6. `doan:74-78`, `doan:84-95`: Detonation's and the bubble's flags are cleared / set whatever the cast result: a refused bubble or
   Detonation is lost for the fight. Low. The rows copy it (648702 and 648711 are once-only).
7. `fb:113-118`: Power Word: Shield's flag is set whatever the result: a refused Shield never comes. Low. The rows copy it (454204
   once-only).
8. `sc:76-88`: `MovementInform` ignores the motion type: any point arrival whose id equals a round index (a return home, a chase's
   point) advances the round. Low. The rows do not copy it (waypoint movement).
9. Cosmetic dead code: Azshir's and the Headless Horseman's files are never registered (`README.md:25`); `azs:63-66` has a line after
   a `return`; `hh` reuses -1189022, the trainee's text id; the instance declares -1999916..-1999918 and -1999928 and never says
   them. Nothing for the rows to copy. Fix: delete the two files and the four texts.
10. `lok:51-55`: Aggro casts Summon Scarlet Hound 17164, a SPELL_ATTR_CANT_USED_IN_COMBAT spell (0x10010000), when Loksey is already in combat:
   `Spell.cpp:5617-5621` refuses it every time and no hound comes. Medium (LK2 never happens). The rows copy it (`ar:133`, the same check). Fix:
   summon the hound directly (`SummonCreature(10979, ...)` beside him, as the spell's effect 56 would) or a spell script whose
   `OnCanCastNonCombatSpellInCombat` allows 17164; the rows take the matching summon action. (9.5) The sm-rows package (trt
   fb3b82b0) casts it triggered on the rows, which passes the check; LK2 reads the hound there (9.10). The C++ side stays open.

Not module defects, said: Mograine's charmer at the stand-down (`inst:430-460`) is the original's choice (AB3); the Chapel Door stays
open for good (AB4); the Highlord's AI from mod-naxxramas on map 189 (D15) is guarded in every hook (`boss_four_horsemen.cpp:150-160`,
`:202-206`, `:234-240`, `:344-348`, `:647-650`).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every once-only line `mn 1 mx 1`; the summons `mn 4 mx 4` and `mn 20 mx 20`; every forbid has its window; the door reads before and after; the Heal / Dispel reads red on C++ today (they can fall) |
| 2. GM-set vs played | played: the walks, the pulls, the doors, the lever, the torch, the blade equipped. GM-set: unbind, level, skill, items, Scorn's summon, the health pushes, the gated kills, One's `.die` for the wipes (FALLBACK marked) |
| 3. places a player cannot reach | no `.go` past a door; the Cathedral by the Chapel Door's key or the blade; Fairbanks by the Torch; the one `.gm on` read hop is closed before any read |
| 4. which world | W2 in every Setup (Fairbanks for the two Cathedral cards), W3 recorded, W4 in the two instance cards; the header names each card's C++ and rows run |
| 5. shortcut kills | gated kills only after the read windows (HE12-HE15 read the death itself; VI6 likewise) |
| 6. anchored windows | `a`, `c`, `w`, `h`, `r`, `e`, `d`, `l1`, `l2`, `f`, `m`, `q`, `k`, each set by the act and ending inside its step |
| 7. scaled | nothing scaled; Scorn's event 81 is replaced by a summon, said |
| 8. what the card does not see | the E and U rows (section 3); the chance lines; the charmer |
| 9. console errors | FERR from Setup in every card |
| 10. staleness | `depends` = the module, `rows:Scarlet-Monastery`, `trt:crates/trt/` |

## Mechanic count

111 rows: M 98, E 9 (HE9, DO4, TH7, VI5, FB3, CA17, AB7, AB9, AB16), U 4 (AB3, DC1, DC2, DC3) (W1-W3, HE1-HE17, LV1-LV2, DO1-DO9,
LK1-LK3, TH1-TH7, VI1-VI6, SC1-SC7, FB1-FB7, CA1-CA18, AB1-AB20, DC1-DC3, T1-T5, X1-X2, Q1-Q2). 88 M read by a card (four recorded,
not asserted: TH5, SC4, SC5, CA18), 10 M with no card (W1, HE17, LV2, DO8, CA3, CA15, CA16, T1, T2, T4). D: 19 (D1-D19; rows defects
0; module wrong D2, D3, suspected D4; open D10; accepted D6, D9; none D1, D5, D7, D8, D11-D19). SM2: 9 items. Rows: `ar`, `cat`, `ab`
exist on the d6 line. Cards: 10 (sm-herod, sm-herod-death, sm-doan, sm-loksey, sm-thalnos, sm-vishas, sm-scorn, sm-fairbanks,
sm-cathedral, sm-ashbringer), none built. Old cards a15, ar15, a38, a39 rewritten; a15-i3, a38c, a39c removed; all seven retired by
`sm_cards.py`.

## 9. Notes

### 9.0 Research notes (SM1 box 1, 2026-11-02)

- The d6 line was read only by `git -C <wow>/scratch/gc-3d7998c15 show 15c05c6ce:<path>` and `git grep` at that commit; never checked
  out. No MySQL.
- The worktree is one commit behind fork/tc/cards-new-way (92b9e66ae, Feralas 9.4); 9.4 was read from the fork branch.
- `inst` sub-line cites in 1.14 (AB11-AB20) are the chain's steps in order inside `inst:329-419`; the builder re-cites them exactly
  when quoting.
- Fairbanks' W2 hop is the only `.gm on` stretch planned; if the lab’s 6.5 shows the Secret Door opens by the Torch for a player, the
  two Cathedral cards can read W2 by walking instead (sm-fairbanks walks it anyway).

### 9.1 Build notes (SM1 box 2, 2026-11-02)

Built by `sm_cards.py` (generator, `--check` clean; it also retires the seven old cards and keeps MAP.tsv and INDEX.md in step). Ten cards, clause kinds
counted from the generated files (expect = non-premise expects; forbid_err is the one console clause per step):

| Card (folder) | Steps | expect | premise | forbid | forbid_err | eyes |
|---|---|---|---|---|---|---|
| `Herod/sm-herod` | 6 (Setup, Pull, Whirl, Frenzy, Room, Reset) | 13 | 11 | 1 | 6 | 0 |
| `Herod/sm-herod-death` | 5 (Setup, Pull, Death, Trainees, Lever) | 8 | 9 | 0 | 5 | 0 |
| `Doan/sm-doan` | 4 (Setup, Pull, Bubble, Out) | 8 | 9 | 2 | 4 | 0 |
| `Loksey/sm-loksey` | 4 (Setup, Pull, Bloodlust, Out) | 5 | 8 | 0 | 4 | 0 |
| `Thalnos/sm-thalnos` | 5 (Setup, Pull, Timers, Low, Out) | 6 | 8 | 0 | 5 | 0 |
| `Vishas/sm-vishas` | 5 (Setup, Pull, Sixty, Thirty, Out) | 7 | 9 | 0 | 5 | 0 |
| `Scorn/sm-scorn` | 5 (Setup, Round, Fight, Reset, Out) | 6 | 10 | 0 | 5 | 0 |
| `Fairbanks/sm-fairbanks` | 6 (Setup, Pull, Dispel, Timers, Low, Out) | 9 | 9 | 0 | 6 | 0 |
| `Mograine-Whitemane/sm-cathedral` | 7 (Setup, Pull, Fall, Revived, Whitemane, Wipe, Both) | 21 | 12 | 1 | 7 | 0 |
| `_events/sm-ashbringer` | 4 (Setup, Equip, Redemption, Inquisitor) | 16 | 11 | 1 | 4 | 3 |

`trt lint-cards test-cases/Scarlet-Monastery` 0 errors on all ten; `trt play --dry` ok on all ten. The old `_dungeon/a15`, `_dungeon/a15-i3`, `Scorn/ar15`,
`Mograine-Whitemane/a38`, `a38c`, `_events/a39` and `a39c` are removed. Every card runs the same file on a C++ world and a rows world; the mode tell is the
`.npc aiinfo` class (W2: `boss_*AI` on C++, `CreatureEventAI` on rows); W3 (the AIName) is recorded in the chat log, not asserted; W4 (`.debug instancedata 1`)
is a premise ("Instance data 1 = 0"). Every clause quotes its row (HE/DO/LK/TH/VI/SC/FB/CA/AB/W) and the C++ line.

Expected reds, C++ world: sm-fairbanks Dispel (FB6, D2, SM2 item 1) and Low's Heal (FB4, D3, SM2 item 2); sm-herod Room (HE10, D4, SM2 item 3) if the first C++
run shows it (no red there strikes item 3). Expected reds, rows world: none. Expected reds, both: none; sm-scorn SC1 / SC6 and sm-loksey's hound clause turn red on
both worlds only through a guess below.

Not built (no card clause, by 8.1): AB3, AB8, AB9 (no read / no pair-within-window clause), FB3 and DO4 (need a second attacker), HE9, TH7, VI5 and CA17 (a kill
line needs One's death), the gossip-flag read of FB7, CA3 and CA15-CA17 (base data or kill lines). Recorded only: TH5 (Shadow Bolt rate, SM2 item 5), SC4 / SC5
(Volley and Shield, D10), CA18 (D17: 4 on the module, 3 on the rows). Steps folded: Doan's "After" into Bubble; Ashbringer's "Walk" into Redemption (the walk and
the chain's anchor share a step). The Whitemane resurrection line (broadcast 6532, and 2973) has an empty text in the base data: it is not asserted.

### 9.2 Guesses and open points (SM1 box 2; the lab’s section-6 answers were not available, the SHEET values are used)

Numbering: the old 9.1 "Research notes (SM1 box 1)" is renamed 9.0; 9.1 is this build, 9.2 these guesses. Each guess below is also marked in the card's header or at
its action (`FALLBACK`).

- Routes and the hops. Library, Graveyard, Armory and Cathedral are walked GM-on from their landings (map 189; the area triggers 45, 610, 612, 614 and the exits
  602-608 were read from sql/base); every walk has a marked hop (`.go xyz` / `.go creature`) when it stalls. The positions are SHEET's, never walked once.
- Herod: the hop into the hall 1928.03 -368.61 18, then `.go creature 89097` into his room (door 32250 is shut); the lever (32260) is a GM `use`, then a 40 yd walk
  to 1925 -431.65. HE10 may be confounded by hall myrmidons (SM2 item 3 may also read red for that reason). The Cleave window is the whole Whirl step and Frenzy 14 s,
  because the 11 s root freezes the timers.
- Chapel Door: opened by the key (`.additem 7146`, click with GM off, 5 s lock); the inside lever 11881 is not used. Clicks run with GM off (the lint's gm-target
  rule): a Scarlet near the door may aggro One. `.go object 11894` (the Torch) is a fallback.
- Fairbanks: the magic buff for Dispel Magic is `.cast 1243 triggered` (Power Word: Fortitude): a buff Dispel cannot take turns FB6 red on both worlds. He does not
  aggro on sight (flags_extra 2): the Pull is One's swing.
- Loksey: the hound is entry 10979 (SHEET): a different entry turns the `seen` clause red on both worlds.
- Scorn: `.npc summon 14693` at his spawn point 1797.17 1308.18; a temporary summon may not walk his round (SC1 / SC6 red on both worlds then).
- Level: `.levelup One <delta>` (the delta form) to 40 / 60; the go_to tolerances (3-12 yd) are guesses.
- Cathedral: Mograine (level 42) may aggro One on the walks past; the card is then "nelze posoudit" and the next round needs a 60 One. Kills of Mograine, Whitemane,
  Doan and Fairbanks use a plain `.damage` (the immune / shield passes).
- Ashbringer: the redemption windows are anchored on the chat line AB11 (SHEET offsets less 3 s); AB7 / AB16 / the friendly Scarlet are eyes clauses read from a shot
  (the owner’s look), the roar at about k+55.
- Open for the first C++ round: the Thalnos Shadow Bolt rate (TH5), Scorn's SC4 / SC5, and whether D4 shows in Room at all.

### 9.3 Opus review (SM1 box 2, 2026-11-02)

The ten cards were read against the module's C++ (`modules/mod-scarlet-monastery/src`), the rows on d6 15c05c6ce (`ar`, `cat`, `ab`) and the lab’s section-6 answers
(the port notes, cited "230 n"). The generator was changed and the cards regenerated; no card was edited by hand.

Changed:

- sm-herod, Frenzy: the emote's id was cited as -1189002; that is the yell SAY_ENRAGE. The emote is EMOTE_ENRAGE -1189004 (`boss_herod.cpp:11-28`).
- sm-herod, Room (HE10): the clause took one `attack start` by any 4295, so one standing hall myrmidon that aggroed could make it green. It now asks for four
  distinct myrmidons (`per_unit`, min 4): Herod summons four (`boss_herod.cpp:125-136`) and engages every one without a victim (`:108-123`); the rows summon four in
  map event 397501 and attack with all of them (`ar:169-173`, `ar:176-179`).
- sm-loksey: the hound 10979 is no longer a guess. Spell 17164 is effect 56 with misc value 10979 (230 6).
- sm-vishas, Out: a new premise checks that Vorrel Sengutz is within 30 yd of One before the kill (CheckInteractDistance 4). His line -1189015 is a say, type 0
  (230 7.1). On the C++ worlds he walks a 10-point creature_movement path (230 4.1: movement_type 2), which the rows package deletes (`as_rows:73`, `as_rows:408`).
  If he has walked out of range, VI6 is "cannot judge", not red.
- sm-scorn, Round: the two `moved` reads are now one tag, and one of the two pairs is enough. The round turns back at its fifth point (`boss_scorn.cpp:40-52`:
  1799.39 1338.32, then 1797.71 1383.37, then 1796.63 1349.87), so a 10 s pair across the turn could come out under 8 yd while he walks (a false red).
- sm-fairbanks: the premise read "any buff on One"; it now reads Power Word: Fortitude's own icon, so an unrelated buff cannot satisfy it.
- sm-cathedral, Fall (CA9): Whitemane's point 100 is Mograine's current position (`instance_scarlet_monastery.cpp` SetData 2: MovePoint to his position;
  `cat:77`, command 3 to him), not his spawn. Mograine fights One before he falls, so the card now reads his `.gps` right after the fall (a premise) and measures
  Whitemane against that spot.
- sm-cathedral, Revived (CA11): broadcast 6532 is not empty. Its female_text is "Arise, my champion!" (230 7.2); the builder had read the empty male_text. Base 397606
  says it as 9232 lands (`tw_world_creature_ai_scripts.sql`, script 397606 command 0), so it is now asserted in the Revived window. 9.1's sentence about 6532 is
  wrong.
- sm-ashbringer, Redemption (AB16): the battle roar is the Highlord's, 11 s after "I AM ASHBRINGER." (`instance_scarlet_monastery.cpp:381-389`:
  EVENT_ROAR, pHighlord HandleEmote BATTLEROAR; `ab` 397621 at 51 s against 40 s). That is K+61, not K+55 on the Commander. The card now picks the Highlord at K+57,
  faces him, zooms out and shoots at K+61.5.
- Headers of sm-doan, sm-scorn, sm-fairbanks, sm-vishas, sm-loksey and sm-cathedral are updated to match.

Guesses settled by the data:

- Positions and landings: every position matches (230 4.1), and the area triggers match the wing landings 45, 610, 612, 614 (230 9).
- Doan patrols on every world (230 4.1, movement_type 2). The walk is GM-on, a hop to his live spot follows beyond 12 yd, and the pull's GM hit is the fallback.
- Fairbanks does not aggro on sight (flags_extra 2, 230 1).
- The Torch (11894) opens the Secret Door (11876) for 300 s on every world (230 5.2), so X2 has no world split.
- Spell 15090 is a DISPEL of Magic (230 6).
- Scorn's summon (Commands.cpp:10567-10580) is TEMPSUMMON_DEAD_DESPAWN and stays until killed.
  - C++: the AI's Reset sends him round the hardcoded points.
  - Rows: a summon runs its SPAWNED rules on entering the map (CreatureEventAI.cpp:116-128), so 1469305 starts the template path, which exists on the rows worlds
    only (230 10).
- The GM reply formats the cards read: "GO State: %u," (Commands.cpp:9749), "Instance data %u = %u" (Commands.cpp:17916), "Faction: %u." (mangos_string 539).

Guesses still open (marked in the cards):

- Fairbanks' buff: 1243 is Power Word: Fortitude (rank 1). Its dispel type, Magic, is not in the lab’s answers.
- The Chapel Door key: item 7146 (230 5.3 holds the item's own lock 0, not the door's key). Lock 299 is shared with Herod's Door (230 5.1). The key lives in
  Lock.dbc, so the first run tells.
- The Herod setup hops, 1928.03 -368.61 and `.go creature 89097`, stay marked.
  - The data does not show whether Herod's Door 32250 stands between the hall and the room.
  - The hall myrmidons' positions are not known; HE10's four-unit count makes them matter less.
- Every go_to tolerance and every `.go xyz` / `.go object` fallback stays marked.

Expected reds:

- C++ worlds (i1, i2, w2):
  - FB6 Dispel (D2, SM2 item 1).
  - FB4 Heal (D3, SM2 item 2).
  - HE10 Room, if SM2 item 3 holds (D4).
- Rows worlds (i3, w1): none.
- On both kinds of world, the first runs read SC4/SC5 and TH5, which are played through and not asserted.

Reads asked of 230 (SELECT only):

- `SELECT entry, name, dispel FROM spell_template WHERE entry = 1243;`
- `SELECT guid, position_x, position_y, position_z FROM creature WHERE id = 4295 AND map = 189;`
- `SELECT guid, id, position_x, position_y, position_z, state FROM gameobject WHERE guid IN (32250, 32260, 11875, 11877);`
- `SELECT id, point, position_x, position_y, position_z FROM creature_movement WHERE id = 39850 ORDER BY point;` (on i1, i2 and w2: Vorrel's leftover path)

### 9.4 Round 1 on the C++ worlds (i1 / i2, 2026-11-02), the failures

Runs: i1-20261102-192203 (sm-doan, sm-herod, sm-vishas), i1-20261102-192802 (sm-herod-death, sm-loksey, sm-thalnos), i1-20261102-193307
(sm-ashbringer), i2-20261102-192202 (sm-fairbanks, sm-scorn), i2-20261102-192803 (sm-cathedral). One card of ten was green (sm-ashbringer,
with its eyes clauses open). The fixes are in `sm_cards.py` only; the cards are regenerated. Times are local (the trt.log stamps are UTC, one hour
behind). "Rejudged" means the new card was judged over the recorded run (`rejudge_a_new_card_over_a_recorded_run`); for Loksey and Thalnos over a
scratch copy whose timeline joins the old Pull and the timer step (the new card's one Pull step), with `pe` at the old step's end mark. "Lab" means
the fix is in the play and only a run proves it.

Two causes ran through several cards:

- **The card's clock is late.** The mark `a` and the stamp `trtA` come 1.5-2.5 s after the wire's `attack start` (the wait_for poll and a Lua round
  trip). Every `at("trtA", ...)` window opened late. Loksey: wire pull 19:30:43.511, mark `a` 19:30:45.001; Bloodlust at 19:31:03.531 (a+20.02) and
  19:31:23.569 (a+40.06), the marks b1 19:31:03.950 and b2 19:31:23.999, so both windows opened after the casts. Fix: no timer window on the card's
  clock; every timed clause is a `T` window anchored on the wire's pull, in the Pull step held to the end of the timers (a window cannot cross a
  step). Applied to Loksey (hold 44), Thalnos (44), Fairbanks (38). The `Bloodlust`, `Timers` and `Dispel` steps are gone.
- **The swing before reach.** `engage_here` said AttackTarget() right after the hold came on, before One was in reach: `swing refused: range`
  (the swing clause makes it red). Fix: after the pick (GM off, a player's pick) the hold walks One in until CheckInteractDistance 2 (11.1 yd,
  `until` every 0.5 s, up to 40 s, facing), a 1.5 s breath, a face, then the swing. Every pull uses it.

Per card:

- **sm-doan** (i1): Pull red only on `swing refused: range` at 19:24:49.387 (wire 750); Doan patrols, and he aggroed by the walk-in at 19:24:51.465.
  Every other clause passed. Fix: reach before the swing. Lab. Expected reds on C++: none.
- **sm-loksey** (i1): LK3 red: the late clock (above). Fix: LK3 as two `T` windows a+19..a+22.5 and a+39..a+42.5 in Pull. Rejudged: both green
  (19:31:03, 19:31:23). LK2 red: no `start 17164` and no `seen 10979` anywhere in the run, no console line. The yell came (so Aggro ran) and the
  module AI is loaded (`.npc aiinfo` N21mod_scarlet_monastery25boss_houndmaster_lokseyAIE), so `DoCastSpellIfCan(m_creature, 17164)`
  (`lok:54`) was refused silently by CanCastSpell (power, range or target: the reply is not logged). Three Scarlet Tracking Hounds (4304) stand
  with him already. Open finding, a read for the lab below. Expected reds on C++: LK2 (rejudged red).
- **sm-thalnos** (i1): TH4 red: the late clock; Flame Shock 8053 came at 19:30:39.073 (a+9.99, a = 19:30:29.080), the mark t9 at 19:30:39.780.
  Fix: TH2 / TH3 / TH4 as `T` windows in Pull. Rejudged: TH2 and TH4 green. TH3 red, and it stays red: Shadow Bolt 1106 is a 3 s cast (230 6:
  castingTimeIndex 14) started every 4 s (19:30:31.05, 35.06, 41.06, ... 19:31:05.15); the Flame Spike timer ran out at a+8 and a+38, both inside a
  Bolt cast, the cast was refused and `th:94-99` reset the timer anyway. **SM2 item 5 is proven** for Flame Spike (no 8814 in 44 s); the second Flame
  Shock came only at a+35.26 (one 10-15 s period lost). Fire Nova came at a+39.97, between two Bolts: luck, not asserted (TH5). Expected
  reds: TH3 on C++ (rejudged red), and on the rows too (they copy the refusal, 8.2 item 5).
- **sm-vishas** (i1): Out cannot judge: the premise read `vorrel near=no` (lua 19:25:36.050) and VI6 had no line. Vorrel spawns beside Vishas
  (39850 at 1786.22 1119.48) but on the C++ worlds walks his leftover creature_movement path from the instance's start (230 4.1, READ 4: point 1
  at 1797.67 1214.44, 90 yd from Vishas, the path never comes nearer); his say (type 0) does not reach One. The card is right: Out is cannot
  judge on every C++ world while that path stands. Not a module defect; base data that the rows package deletes (`as_rows:73`, `as_rows:408`).
  No fix (the header says so). Expected on C++: Out cannot judge; VI1-VI4 green.
- **sm-scorn** (i2): Fight red only on `swing refused: range` at 19:24:53.961: Scorn was ~96 yd off on his round, the hold walked One in 8 yd steps,
  the GM-hit fallback pulled him at 19:25:04.5; SC3 (a+29.97) and SC2 (a+44.96) passed. Out cannot judge: `pre=GM_OFF` after the Reset's `.gm on`,
  Scorn 74-110 yd off on his round, `.damage 50000 1 585` said at ~110 yd; the trash (4308, 6493, 6426) attacked One, the gate's tab picked 4308
  (TargetByName did not reach Scorn), the kill loop ended at once and no `hp- 14693 0/` came. Fix: reach before the swing (Fight); Out: GM off, the
  pick, the hold walks One into reach, then the gated kill in the plain form (`out_step(..., walk_in=True)`). Lab. Also read: no Mind Flay 17313
  in the 53 s (lost at a+30 beside the Volley and at a+50), Frost Nova 29849 lost at a+30 and cast at a+45 beside Lich Slap: **SM2 item 4 holds**
  (D10 closed for C++). Expected reds on C++: none.
- **sm-herod** (i1): Room red on HE10, a card defect: `per_unit` keys on the last guid in the brackets, the victim (One), so every
  `attack start by 4295 on player` counted as one unit. In fact the four summoned myrmidons (…c77a167b-…c77a167e, in sight from the pull
  near 1926 -371) sent `attack start by 4295 on player` in one packet at 19:25:58.848 and meleed One; the hall's 015bfd-015bff attacked too.
  **SM2 item 3 does not hold: struck** (`SetInCombatWith` does start the attack here). Fix: HE10 `per_caster`. Rejudged: Room green. The
  lever: in this run the walk to it failed and the hop worked; the new ramp walk (below) is in this card too. Expected reds on C++: none.
- **sm-herod-death** (i1): Trainees red on HE16, the same `per_unit` defect: 19 distinct trainees attacked One from 19:31:02.395. Fix:
  `per_caster`. Rejudged: Trainees green. Lever red on LV1 (dg2 no `GO State: 1`), a card defect: the go_to walk to 1944.5 -428.4 stopped on the
  room's floor (`blocked at X 1949.6 Y -428.4`, `.gps` Z 6.515811, trt.log 18:31:21-23 UTC) and the 2D tolerance (7 yd) took it (`golv=walked`,
  lua 19:31:24.201); the lever (32260 at 1939.48 -428.0 17.08) was ~10 yd off in 3D, so both uses were out of range and the door never moved
  (dg3's `GO State: 0` is the door left open by the death). Fix: `lever_walk`: up the trainees' ramp backwards (`he:263-359` group 1, seven
  points from 1964.35 -418.63 to 1946.43 -435.96), a stand at 1942.5 -429.5 (3.4 yd from the lever), a 3D `.gps` check (4.5 yd) and the marked
  hop `.go xyz 1942.5 -429.5 17.1 189`. Lab (rejudged: Lever stays red on the old play, as it must). Expected reds on C++: none.
- **sm-fairbanks** and **sm-cathedral** (i2): both aborted in the Setup, `out of range: .go object 11875 first` (exit 3; trt.log 18:24:38 and
  18:31:06 UTC). One stood at 1064.05 1399.10 Z 30.44 (`reached X 1064.0 Y 1399.1`), 5.9 yd from the Chapel Door (1069.95 1399.14 30.80); a GO is
  used within about 5.5 yd (Feralas: 5.55). The way there was a hop too: the walk to 951 1360 blocked at 877.3 1328.8 (878.1 1339.4 in
  sm-ashbringer) in all three Cathedral runs, and the next point, 1050 1399, was 186 yd off, over the 150 yd walk cap. Fix: `cathedral_walk`, six
  legs under the cap along standing spawns (230 6b: the hall at x 873-877, the courtyard opening between 39954 and 39965, the courtyard's
  south-east corner 39961, the terrace 39977 / 39984 at z 29), then the old go_to with its marked hop; the stand point is 1066.0 1399.1 (4 yd) and
  the check is 3D (4.5 yd) with the marked hop `.go xyz 1066 1399.1 30.8 189`. The legs are read off the spawns, not walked: lab. Fairbanks'
  timers are in Pull now (above). Fairbanks' and the Cathedral's mechanics were never reached; their windows are unproven. Expected reds on
  C++: sm-fairbanks Pull's FB6 (SM2 item 1) and Low's FB4 (SM2 item 2); sm-cathedral none.
- **sm-ashbringer** (i1, green): AB16 is now a wire clause: the run has `emote 53 by 16062` (EMOTE_ONESHOT_BATTLEROAR) at 19:37:58.387, +62 s
  after the anchor "You hold my father's blade" (19:36:56); the window is +57..+66. Rejudged: green. The `roar` shot stays (taken 61 ms after the
  emote). AB2's shot had the picked Scarlet out of the frame: a 1 s wait after the face, before the zoom. AB2 / AB7 stay eyes clauses. The new
  Cathedral route is in this card too. Lab for the route and the shot.

The SM2 list (8.2) after round 1:

- Item 3 (Herod's myrmidons): struck, the C++ run shows the four attack.
- Item 4 (Scorn's shared timers): holds (no Mind Flay in 53 s, Frost Nova lost beside the Volley).
- Item 5 (Thalnos' timers): holds, proven for Flame Spike 8814 (never cast in 44 s) and seen for Flame Shock (one period lost).
- Items 1, 2 (Fairbanks' Dispel and Heal): not reached in round 1 (the Chapel Door abort).
- New, open: Loksey's Summon Scarlet Hound 17164 is never cast on C++ (no `start 17164`, no hound 10979, no console line) though Aggro runs. A
  silent CanCastSpell refusal; the read below tells whether it is base data (the spell's cost, range, targets, or Loksey's mana) or the module.
  Not on the SM2 list until the read is in.

Reads asked of 230 (SELECT only, any C++ world and one rows world):

- `SELECT entry, manaCost, manaCostPercentage, powerType, rangeIndex, castingTimeIndex, effectImplicitTargetA1, effectImplicitTargetB1, attributes, attributesEx FROM spell_template WHERE entry IN (17164, 6742);`
- `SELECT entry, name, unit_class, mana_min, mana_max, spell_list_id FROM creature_template WHERE entry IN (3974, 10979);`

Expected on C++ for round 2: sm-loksey Pull (LK2), sm-thalnos Pull (TH3), sm-fairbanks Pull (FB6) and Low (FB4) red; sm-vishas Out cannot
judge; the rest green, with the eyes clauses of sm-ashbringer open. Lab order: the Library (sm-doan, sm-loksey), the Graveyard (sm-thalnos,
sm-vishas, sm-scorn), the Armory (sm-herod, sm-herod-death), the Cathedral last (sm-fairbanks, sm-cathedral, sm-ashbringer: the route is new and
read off the spawns; if a leg blocks, its `blocked at` line and the go_to's hop say where).

### 9.5 Round 2 on the C++ worlds (i1 / i2, 2026-11-02), the failures

Runs: i1-20261102-200719 (sm-vishas), i1-20261102-201356 (sm-loksey), i1-20261102-201910 (sm-fairbanks), i2-20261102-201910 (sm-cathedral),
i1-20261102-202553 (sm-ashbringer). Green, logic untouched: sm-doan, sm-herod, sm-herod-death, sm-scorn. sm-thalnos red only on TH3 (SM2 item 5,
kept). Times are local. The fixes are in `sm_cards.py` only; five cards are regenerated (sm-fairbanks, sm-cathedral, sm-ashbringer, sm-vishas,
sm-loksey), the green five are byte-identical. "Rejudged" and "lab" as in 9.4. The module is fork/1181dev 85921a006 (`git show` only).

- **Q2, the Chapel Door (sm-fairbanks, sm-cathedral).** The door never opened in either run. Cause: `chapel_door` said `.gm off` beside the
  door; its four guards (Scarlet Centurion 4301) came at once (`attack start by 4301 on player` x4, 20:22:28.341, i1 wire) and a hit broke the
  key's 5 s lock cast: `start 3366 by player` 20:22:29.356, `cast failed 3366 reason 0x23` (SPELL_FAILED_INTERRUPTED) 20:22:29.951; on i2
  20:22:28.594 / 20:22:29.138. The `GO State` read after 6.5 s was right to say 1: the door was shut. Fix (lab): GM off, then a player deals with
  the guards first: a loop hits only the selected unit that is alive and targets One (one plain `.damage 5000`, FALLBACK, the kill only; the
  hit goes on the next tick, so the selection is a tick old) and picks the nearest enemy on a free tick; four free ticks in a row end it, then
  the right-click. A GM-on click was tried and refused by lint (`gm-target` (e)). The clause is now the wire's: `start 3366 by player` within
  3 s of the click and `go~ 104591 state 1 -> 0` within 9 s (entry 104591, the lab’s answer 6b READ 3). Rejudged over both runs: the cast clause
  green, the door clause red (as it must: the cast was broken). The Chaplains inside the shut chapel are never hit (they target nothing):
  CA5's premise is safe.
- **X2, the Secret Door (sm-fairbanks).** The door did open: `start 6477 by player` 20:22:49.775, `go~ 97701 state 1 -> 0` (the Torch) and
  `go~ 97700 state 1 -> 0` (the Secret Door) 20:22:54.794, tc+5.07. The Torch's use is itself a 5 s cast and the `.gobject info` at tc+3 read the
  door before it moved: the read came too early. Fix: the clause is the wire's `go~ 97700 state 1 -> 0` in tc..tc+9, the wait 7 s, the
  `.gobject info` read is gone. Rejudged: green (20:22:54, 5 s after tc).
- **FB6's premise, the magic buff (sm-fairbanks).** Fortitude did land: `spell 1243 by player hit on player` and `aura+ player 1243 x1`
  20:23:10.390, bf+0.02, and 1243 stays in One's aura list through the fight (`auras player: 1243 2457 8282 ...` to 20:24:20). The Lua read
  said `magicbuff=yes`, but its line was logged 1 ms after the Setup's end mark `su`, and a window cannot cross a step. Fix: the premise is the
  wire's `aura+ player 1243` within 3 s of bf, and a 1 s wait follows the Lua read. Rejudged: green (20:23:10). FB6 itself stays the expected
  C++ red (no `start 15090` in a+19..a+23: SM2 item 1, the buff was there to dispel), as does FB4 (SM2 item 2).
- **CA10, Whitemane's resurrection (sm-cathedral).** Not cast: the run aborted on `wait_for: no start 9232 by 3977 within 30 s` (Fall). Cause:
  DIED_ONCE sends Whitemane to Mograine's spot with `MovePoint(100, ..., MOVE_PATHFINDING | MOVE_RUN_MODE)` (`inst:220-232`); her resurrection
  is base 397703, event type 29 on point 100, with condition 999 (`(999, 43, 0, 0, 0, 0, 3)`: type 43 IN_COMBAT, negated) -- she must arrive out
  of combat. One stood beside the fallen Mograine (1133.55 1390.29) with the whole nave on him (CA5's Chaplains and the trash, 4299-4303, 4540).
  Whitemane, running in, took One 21 yd short of the point: `attack start by 3977 on player` and `move 3977 stop at 1154.7 1393.6`
  20:23:25.906; then she chased One (`start 9481 by 3977 at player` from 20:23:27) and the point-100 arrival never came. CA9 passed only
  because One stood at the spot (`whitemane atmog=yes d=3`). Not a module defect: a player who stays at the body fights her (CA14's 50 %
  resurrection, base 397704, is that branch). Fix (lab): after each fall (Fall and Both) One walks to 1100 1392, 33 yd west of the fall spot,
  out of her aggro radius (about 22 yd, level 42 on 40) and inside the say's range (ListenRange.Say 40) of CA11's two lines; CA8 is a yell. CA12 needs no
  walk back: REVIVED puts both in combat with the zone (`inst:233-242`, SetInCombatWithZone). Not rejudgeable (the run ended at the wait).
- **AB7, the kneel (sm-ashbringer).** No log clause can say it: the wire logger writes no stand state (`wire.rs:213-306` in trt: no
  UNIT_FIELD_BYTES_1 line) and the pulse 28441 leaves no spell line; the kneel is `SetStandState(KNEEL)` + root in `OnCreatureSpellHit`
  (`inst:276-327`). The round-2 shot could not show it: the pick took the nearest Scarlet Myrmidon, 99.3 yd off (trt.log by-name at 20:29:37,
  guid 0xf1300010c7009c37: no myrmidon in the nave), far outside the pulse's 15 yd (radius index 18). Fix (lab): the shot's pick tries the nave's
  own names first (Chaplain, Wizard, Champion, Abbot, Monk, Centurion; then Myrmidon, Defender) and takes one only within 11.1 yd
  (CheckInteractDistance 2), then a face, 1 s, the zoom, the shot (AB2's pattern, met in round 2). AB7 stays the owner’s look. Tool request
  for trt (not built here): a wire line for a unit's stand state (`stand <entry> <state>` from UNIT_FIELD_BYTES_1), which would make AB7 and
  AB8 log clauses.
- **VI6's premise, Vorrel (sm-vishas).** `vorrel near=no` at the kill (20:10:46.889); the by-name read put him 160.3 yd off (trt.log 19:10:46.396
  UTC, guid 0xf130000f8d009baa). His C++-world path is the lab’s READ 4 (answer 6b): ten points from 1797.67 1214.44 to 1797.71 1383.37 on i1, i2
  and w2, none on i3 and w1 (there he stands at his spawn beside Vishas, 1786.22 1119.48, answer 6 point 4.1). The nearest point is 90 yd from
  Vishas, so no wait at Vishas can work on a C++ world. Fix (lab), the same play on both world types and no GM: after Thirty One picks Vorrel,
  holds melee on him (the hold walks One in 8 yd legs, re-aimed as he walks) and stops once he is within 11.1 yd, Vishas following (a dungeon
  has no leash; he is in combat with One); then the 30 yd premise read, the rejoin and the kill. On a rows world Vorrel stands 5 yd from Vishas'
  spawn and the walk is short. The card's estimate is 260 s (was 170).
- **LK2, the hound (sm-loksey).** A module defect, new SM2 item 10 (8.2). `Aggro()` says the yell and then `DoCastSpellIfCan(m_creature, 17164)`
  (`lok:51-55`); Aggro runs when Loksey is already in combat, and 17164 (Summon Scarlet Hound) has attributes 268500992 = 0x10010000, which holds
  SPELL_ATTR_CANT_USED_IN_COMBAT 0x10000000 (base `spell_template`, sql/base/tw_world_spell_template.sql). CheckCast refuses a non-combat spell
  from a caster in combat (`Spell.cpp:5617-5621`, SPELL_FAILED_AFFECTING_COMBAT); a creature's refusal is not logged, which is the silent
  refusal of rounds 1 and 2 (no `start 17164`, no `seen 10979`, no console line). The rows' aggro cast (`ar:133`) hits the same check. The
  card keeps LK2 and now names it an expected red on both worlds (the header and the clause's quote). 9.4's open finding is closed by this;
  its reads are answered by the base dump and need only the confirmation below.

Reads asked of 230 (SELECT only, one C++ world and one rows world), to confirm item 10 on the worlds rather than the base dump:

- `SELECT entry, attributes FROM spell_template WHERE entry = 17164;` (expected 268500992 on both)
- `SELECT id, creature_id, event_type, action1_script FROM creature_ai_events WHERE creature_id = 3974;` (the rows world's aggro cast)

Expected on C++ for round 3: sm-loksey Pull (LK2), sm-thalnos Pull (TH3), sm-fairbanks Pull (FB6) and Low (FB4) red; the rest green, with
sm-ashbringer's eyes clauses (AB2, AB7, AB16's shot) for the owner. Reruns: sm-fairbanks, sm-cathedral, sm-ashbringer, sm-vishas (all play
fixes, lab); sm-loksey only to see LK2 red on the named cause (no play change). If the guards' loop at the Chapel Door ends with a guard still
coming (a patrol), the cast clause stays green and the door clause red, and the wire says which unit hit One in o..o+7.

### 9.6 Round 3 on the C++ worlds, the failures

Runs: i1-20261102-211619 (sm-fairbanks), i2-20261102-211619 (sm-cathedral, aborted), i2-20261102-212414 (sm-vishas). Times are local (wire).
The fixes are in `sm_cards.py` only; three cards are regenerated (sm-fairbanks, sm-cathedral, sm-vishas), the other seven are byte-identical
(`chapel_door` serves only the two door cards; sm-ashbringer uses `cathedral_walk` alone). "Rejudged" and "lab" as in 9.4. The module is
fork/1181dev 85921a006, the core's call for help is read from its source.

- **Q2, the Chapel Door (sm-fairbanks, sm-cathedral).** Still shut, and not because of the door. The right GO was clicked (`click gameobject
  11875` -> 0xf11001988f002e63, the `go+ 104591` guid), One stood 3.9 yd (3D) from it at 1066.06 1399.10 30.78, the key was in the bag ("You
  create: [The Scarlet Key]" 21:19:34), and the lock's cast started: `start 3366 by player` 21:20:28.918, then `cast failed 3366 reason 0x23`
  (SPELL_FAILED_INTERRUPTED) 21:20:29.354, the same instant as a `melee by 4301 on player`; on i2 21:20:36.730 / 21:20:37.091. No encounter
  keeps the door shut (GO_CHAPPEL_DOOR is used only by the Ashbringer event, `inst:469`). The four Centurions attacked at 21:19:44.068 (i2
  21:19:51.896) and none was hit: 0 `hp- 4301` in either wire. Cause, a card defect: the guards' loop (`lua "guards"` 21:19:47) started with One
  himself selected (SELF_PICK for `.additem`, then `gps_self`), and `UnitIsUnit('targettarget', 'player')` is true for a self-selection, so every
  tick was "busy" and said `.damage 5000` at god-mode One. Proof: a free tick would have changed the target (TargetNearestEnemy) and four would
  have ended the loop early; trt.log's target ring has no change from the self-pick to after the click, and the loop ran its full 40 ticks (the
  click came 41 s after it began). `.damage 5000` was also short of a Centurion's 4979-5207 HP. Fix (lab): the loop starts with ClearTarget,
  One himself is never busy, the hit is 50000, and the key goes in only once One is out of combat (`until not UnitAffectingCombat('player')`,
  15 s), so no hit can land inside the 5 s cast. One click only: a second use would shut an open door. The clauses are unchanged; rejudged
  over both runs as before (cast green, door red).
- **CA9 / CA10, Whitemane (sm-cathedral).** The 33 yd walk happened and Whitemane did run: `move 3977 stop at 1140.4 1387.6`, 2.8 yd from the
  fallen Mograine (`.gps` 1137.74 1386.78), then `attack start by 3977 on player` 21:21:34.687 with One 39.6 yd off at 1100.8 1393.4, beyond her
  aggro (about 22 yd). The nave's crowd (4299-4303, 4540, in combat with One since CA5, 21:21:14.578) had followed One west; within 5 yd of her
  stood only Mograine. Cause: Mograine fell 19.9 yd from his spawn (1153.87 1398.39), pulled from 1135 1390. His fake death keeps One as his
  victim (SetMeleeAttack(false) sends only an attack stop), and the core calls for help each second for a creature with a victim more than
  10 yd from its respawn point (Creature.cpp, the periodic CallForHelp; call_for_help_range 5 for 3976 and 3977, base creature_template);
  CallOfHelpCreatureInRangeDo puts any free friendly unit in range on the victim. So she came into combat at the point, base 397703's
  condition 999 (not in combat) failed, no 9232 (`wait_for` aborted), and she chased One with 9481: `whitemane atmog=no d=8` at f+12. Not a
  module defect: the same core path runs under the rows. Fix (lab): One pulls from 1146 1396, 8 yd west of the spawn (and again before Both),
  so Mograine fights and falls within 10 yd of it; the walk-off goes to 1118 1395, about 30 yd from the fall (out of her 22 yd, inside the
  say's 40 yd for CA11). New premise (rejudgeable): `mograine nearspawn=yes`, the `.gps` fall spot within 10 yd of the spawn; rejudged over
  the run, Fall is now cannot-judge on it (`d=19`) instead of a CA9 red.
- **VI6, Vorrel (sm-vishas).** Vorrel is spawned and alive: `seen 3981 hp 172/172 at 1786.2 1119.5` 21:27:24, guid 0xf130000f8d009baa (the
  wire names entry 3981, not the guid 39850). Round 3's walk to him failed: the 8 yd legs never closed on a unit walking his 10-point path
  (162, 224, 108 yd) and the 90 s loop ran out; `vorrel near=no` 21:30:06. What the C++ needs (`vis:73-81`, `inst:135`): at Vishas' death
  `GetMap()->GetUnit(DATA_VORREL)` says -1189015; DATA_VORREL is the last entry-3981 creature created in the instance (OnCreatureCreate runs
  for summons too), with no distance check; One must be inside the say's range. A second finding: -1189015 is language 1 (Orcish), and benilla
  garbles a monster's say in a language One lacks unless GM is on ("Deathstalker Adamant says: [Orcish] ..." 11/1), so the old text match
  could never have passed with GM off. Fix: (lab) Vorrel within 30 yd is used as he is; farther, `.npc summon 3981` at One's spot (FALLBACK,
  setup), which the instance takes as its Vorrel; TargetByName then takes the nearer one (the nearest exact name wins, `by_name.rs`); the
  walk is gone. (rejudged) VI6 matches the speaker, `Vorrel Sengutz says:`, once in d..de. Over the run: Out cannot judge (`vorrel near=no`),
  as it must. Lab risk: the summon (faction 68, IMMUNE_TO_NPC) may turn on One with GM off; harmless to the clause.

Reads asked of 230 (SELECT only, one C++ world and one rows world):

- `SELECT entry, type, language FROM script_texts WHERE entry = -1189015;` (expected 0, 1)
- `SELECT id, chatType, languageId FROM broadcast_text WHERE id = 398306;` (the rows' Vorrel line, `ar:87`)
- `SELECT entry, call_for_help_range, detection_range FROM creature_template WHERE entry IN (3976, 3977, 4299, 4301, 4303, 4540);`

SM2: nothing new. Expected on C++ for round 4: sm-fairbanks FB6 and FB4 red (SM2 items 1, 2), sm-loksey LK2, sm-thalnos TH3; the rest green.
Reruns (lab): sm-fairbanks, sm-cathedral, sm-vishas.

### 9.7 Round 4 on C++, and the trash clear (SM1, 2026-11-02)

Round 4 on C++ came back: sm-vishas green (Vorrel's summon fallback held), sm-fairbanks only the expected module reds FB6 / FB4 (SM2 items
1, 2). Round 4's fixes stay as built: the Chapel Door guard loop (9.6), Mograine's pull from 1146 1396 with the `mograine nearspawn` premise
(9.6), Vorrel's summon fallback (9.6).

- **What the owner saw.** On i2 he watched sm-cathedral: One fought Whitemane in the middle of the whole nave's trash, and no one could
  make sense of it. Every SM card had `trash = "n/a"` and cleared nothing. The same trash was CA10's cause: a trash unit still fighting One
  keeps Whitemane in combat, the out-of-combat condition of her point-100 resurrection (397703, condition 999) fails, and 9232 never comes.
  Run i2-20261102-215405 aborted at `wait_for start 9232 by 3977` (step Both, line 421).
- **The clear (sm_cards.py, `trash_clear`).** Every card but sm-ashbringer kills, in its Setup with GM on, the spawns of the 1.1 trash
  entries near its fight: one `.go creature <guid>` hop per spawn (FALLBACK, setup; the hop takes the live spot, `Commands.cpp:9142ff`), a pick
  by the spawn's name gated on a living unit within 11.1 yd (TargetByName takes the nearest of the name, a corpse too, so a dead pick goes on
  by the player's tab), then `.die`, said only while that living unit is selected (`Commands.cpp:2860ff`). A spawn
  already dead or not there is passed with no kill. Marks `tc0` / `tce`; about 6 s a spawn, added to the card's est.
- **The lists.** The base spawns of map 189 (`sql/base` creature, d6 gc-3d7998c15) of the trash entries within 60 yd in 3D of the card's
  fight and walk spots, the spawn's wander radius and its creature_movement path included (a patroller counts if any point of its path is in
  reach); in the Cathedral 82 yd of Mograine's spawn (CA5's reach, `inst:199-217`, 3D grid search) and 60 yd of the walk-off spot 1118 1395.
  Never a boss of a card, Vorrel (3981), a Suffering Victim (6547, civilian, flags_extra 2) or a rat (4075). The Graveyard's rare points are
  pools of one (pool_creature 18901-18905, 18907): one hop per point with the names of all its members (6426 / 6427 / 6488 / 6489 / 6490;
  Azshir 6490 is a rare, not a card's boss, and is killed where his pool put him). The order is the farthest first, so the last hop leaves One
  near the fight; the card's own walk or hop to the boss follows.

| card | where | hops | entries |
|---|---|---|---|
| sm-herod, sm-herod-death | Herod's room and the hall he is led into (1925 -431.65), the lever landing | 15 | 4289, 4290, 4292, 4295, 4298 |
| sm-doan | his spawn and 4-point patrol | 10 | 4291, 4299, 4540 |
| sm-loksey | his spawn | 8 | 4287, 4288, 4304 (his three Tracking Hounds 40089-40091 too: no clause reads them) |
| sm-thalnos | his spawn | 27 (30 spawns, pool 18907) | 4308, 6426, 6427, 6488, 6489, 6490 |
| sm-vishas | his spawn | 25 | 4283, 4293, 4306, 61971 |
| sm-scorn | his 10-point round (`sc:40-52`) | 64 (81 spawns, six pools) | 4293, 4308, 6426, 6427, 6488, 6489, 6490 |
| sm-fairbanks | his spawn, after the Torch opened the Secret Door | 14 | 4299, 4300, 4301, 4302, 4303, 4540 |
| sm-cathedral | 82 yd of Mograine, 60 yd of the walk-off | 45 | 4299, 4300, 4301, 4302, 4303, 4540 |

- **The read-back (premises).** For each entry: `hp- <entry> 0/` per unit, after `s0` before `tce`, min the number of listed spawns (the
  Graveyard's pooled undead as one group, a pool point one unit). The wire writes `hp` lines within 60 yd of One only, and every kill is made
  standing on the unit; the door guard loop's kills (One at the door) count too. In the fight windows (Pull / Fight; Herod's Room, the
  Cathedral's Fall and Both) a premise forbid of `attack start by <entry> on ` for the clear's entries (Herod's own summoned myrmidons 4295
  excepted). A missing spawn on a world is a cannot-judge, never a red.
- **CA5's witness (sm-cathedral).** CA5 needs a Scarlet within 82 yd to join Mograine, and the fall needs none. The Scarlet Chaplain 40030
  (1137.7 1455.6, 59.5 yd from Mograine, the Chaplain nearest the pull spot) is left by the clear; a Setup premise reads exactly four
  Chaplains dead (40001, 40008, 40012, 40042) and no Chaplain attack before the pull. In Pull, once Mograine fights, the witness is picked
  within 30 yd (the pick alternates the name and the tab: the four dead Chaplains can lie nearer) and dies to `.die`; CA5 is its `attack
  start by 4299` (or a melee / hit on One) in p..pk1, a premise reads its death in pk1..pk2. Round 4's Lua read of the nearest Chaplain's
  combat state (`pk0 chaplain=idle`, `pk1 chaplain=combat`) is gone: the nearest Chaplain can be a corpse now.
- **sm-ashbringer keeps its trash** (`trash = "keep"`): the Scarlets of the courtyard and the nave are the event's own NPCs (AB2 reads a
  Scarlet's faction at the Chapel Door, AB7's shot is a Scarlet kneeling beside One); One is level 60, so they are grey to him and friendly
  after the equip, and nothing fights.
- **Not verified offline (the lab shows it):** TargetByName and the tab on the Graveyard's ghosts with GM on; the hop lands within 11.1 yd of a patroller; `.die` writes the `hp- 0/` line on every kill; whether a Cathedral hop (the
  spawns by the Torch: 40044, 40037, 40035, 40032, 40031) passes Fairbanks' shut Secret Door in sm-cathedral (the W2 hop to Fairbanks already
  does); the witness comes within 30 yd in 20 s; the spawns of the live worlds match the base SQL.

Reads asked of 230 (SELECT only, one C++ world and one rows world):

- `SELECT guid, id, position_x, position_y, position_z, spawntimesecsmin FROM creature WHERE map = 189 AND id IN (4283, 4287, 4288, 4289, 4290, 4291, 4292, 4293, 4295, 4298, 4299, 4300, 4301, 4302, 4303, 4304, 4306, 4308, 4540, 6426, 6427, 6488, 6489, 6490, 61971);`
  (the clear's lists are the base SQL's: a spawn moved, added or gone on a world changes a count)
- `SELECT p.guid, p.pool_entry, t.max_limit FROM pool_creature p JOIN pool_template t ON t.entry = p.pool_entry WHERE p.pool_entry BETWEEN 18901 AND 18907;`
- `SELECT * FROM creature_linking WHERE guid IN (SELECT guid FROM creature WHERE map = 189) OR master_guid IN (SELECT guid FROM creature WHERE map = 189);` (expected none)

SM2: nothing new. Expected on C++ for round 5: sm-fairbanks FB6 and FB4 red (SM2 items 1, 2), sm-loksey LK2, sm-thalnos TH3; the rest green.
Reruns (lab): all ten (each Setup changed), sm-cathedral first.

### 9.8 Round 5 on C++ (i2), CA10: the root cause offline and the fallback (SM1, 2026-11-02)

Run i2-20261102-223920 (sm-cathedral__lab-linux-234__i2__20261102-224040), exit 3: `wait_for: no start 9232 by 3977 within 30 s`
(Fall, line 560). Setup and Pull green (the clear, the Chapel Door, CA1, CA2, the witness 4299 dead at 22:46:51.464). Mograine fell at
22:46:53.610 (`hp- 3976 1/13679`), 7 yd from his spawn (`mograine nearspawn`, d=7). Wire times are local; trt.log is UTC (one hour less).

- **Root cause: One never stepped away, because Mograine's Hammer of Justice had stunned him.** `start 5589 by 3976 at player`
  22:46:52.063, `aura+ player 5589` 22:46:52.342, `aura- player 5589` 22:46:57.314; trt.log mover Root granted 21:46:52.317Z, revoked
  21:46:57.323Z. The card's single walk-off was said inside that window: `walk 26.2 yd -> walked 0.0 yd, blocked at X 1144.1 Y 1395.5`
  (21:46:55.133Z), and the card never tried again. One stayed beside the fallen Commander.
- **Whitemane took One on her run and never reached point 100.** DIED_ONCE sent her at 22:46:53.994: `move 3977 run to 1146.7 1396.3
  32.3 11 pts 6979 ms` (due about 22:47:00.97; `go~ 104600 state 1 -> 0` at the same tick). At 22:46:59.064 came `attack start by 3977
  on player` and `move 3977 stop at 1162.0 1397.0`, 15.3 yd short of the point and 17.9 yd from One, then `move 3977 run to 1145.6
  1394.6` (a chase to One, not the point's motion). From 22:47:00.339 she cast Holy Smite 9481 at One, and Power Word: Shield 22187 at
  22:47:11.663; there was no 9232 to the end of the window (22:47:39). The point-100 inform never came, and had it come, 397703's
  condition 999 (out of combat) would have failed.
- **Nothing else put her in combat.** No trash `attack start` after the witness died (22:46:51.464). Mograine fell 7 yd from his spawn
  and she stopped 15.3 yd from him; her `attack start` is aimed at One, at 17.9 yd, which is her own aggro.
- **CA9's round-5 green was hollow.** The `atmog=yes` read (Whitemane's `.gps` 1145.89 1395.18 at 22:47:07) put her beside the
  Commander because she was fighting One there, not because MovePoint 100 had ended.
- **Verdict: the hypothesis holds.** One stayed inside her aggro on her run, so she was in combat before point 100, and 397703 could not
  fire. This is the card's fault. It is not a core or module defect: the same EventAI rows (397702-397704, 397606) run under C++ and
  under the rows.

The fix is in `sm_cards.py` only. Only sm-cathedral is regenerated; the other nine cards are byte-identical. Round 4's fixes stay: the
Chapel Door guards, the pull spot 1146 1396 with `mograine nearspawn`, the trash clear, and the witness.

- **(a) The step away, through a stun.** After the fall, the Commander's `.gps` and the nearspawn read come first. Then the walk to
  1118 1395 is tried six times, 0.5 s apart. A blocked try returns in about 0.9 s, so the six tries outlast a 6 s stun; once at the
  point, a try says `walked 0.0 yd, reached`. The two GM reads (data 2 and the door) are said between tries, so they do not delay the
  walk. It is a player's walk, with no `.go`. If a stun ends late (after about f+3), One is still in her aggro when she arrives (she
  aggroes at about f+5). That is the fallback's case, the same as for a stunned player.
- **A missing 9232 no longer stops the run.** The 30 s `wait_for start 9232` is now a Lua poll of the monster-say record for the
  revival's lines ("Arise, my champion!", "At your side, milady!"; 397606 on 9232's hit). When a line is heard it sets `rez=p100`; if
  none comes by f+30 it sets `rez=ca14`. Both's 30 s wait is the same poll; no clause there reads it.
- **Which path the Fall step judges.** At f+10, the Whitemane read adds `combat=yes|no` (UnitAffectingCombat). Her run takes about 7 s
  and the revived pair's combat starts at about f+13. CA9 and CA10 carry `when = ["combat=no"]`:
  - out of combat, she stands at point 100 and both are judged, so a missing 9232 is a real red;
  - in combat, both are n/a. Every guarded clause is then n/a, so the Fall step comes out nelze posoudit (cannot judge), never red.
  CA11 and CA12 of the point-100 path sit in the Fall step under `rez=p100`, from f0 to rve, 9 s after the line. Data 3 is read 5.5 s
  after the line.
- **(b) The Fallback step (new, between Fall and Whitemane): CA14's path.** It plays only on `rez=ca14`. Every action is gated in Lua,
  so on the point-100 path the step passes at once. On `rez=ca14` it does, in order:
  1. picks Whitemane;
  2. runs the sized GM push to 45 % (spell form, marked FALLBACK);
  3. runs the same poll for the lines (25 s);
  4. reads data at +5.5 s.
  The clauses, all guarded by `rez=ca14`:
  - CA14: `start 9256 by 3977` in kh0..kh0+20 s (her shield can eat the first hit), and `start 9232 by 3977` up to ke (397702,
    397704, point 101);
  - CA11: both lines, 9257, data 3;
  - CA12: Mograine's `attack start`, and Whitemane fighting after the revival. Any of these counts: an attack start, a spell at One,
    or a swing, since she was already in combat.
  On `rez=p100` the step asks one thing only: a forbid of 9256, since no push was made.
- **The Whitemane step on CA14's path.** Its CA14 clauses are guarded by `rez=p100`. On `rez=ca14` it asks for a forbid of a second
  9256 instead (397702 does not repeat). CA13 is asked on both paths.
- **The `when` lines.** A `when` text counts only inside the clause's own window, so `rez=...` is said again at the start of each
  guarded window (r, i3m, k0, kh0, kr, k3m, h0).

Rejudged over i2-20261102-223920 with the new card (`rejudge_a_new_card_over_a_recorded_run`):
- Setup and Pull PASSED.
- Fall cannot be judged, as before. Inside it, CA6, CA7, CA8 and both premises PASSED; CA9 is n/a (the old run has no `combat=no` line);
  CA10-CA12 and the trash premise are nelze posoudit (they use marks the old run never set).
- The later steps are unjudged.
- No clause turned red.

Only the lab can confirm these:
- that the six tries walk once the stun ends;
- that the lines reach One's say record unscrambled at about 29 yd;
- on CA14's path: that the push gets through Power Word: Shield, that 9256 comes within 20 s, that she walks to point 101 while One
  sleeps, and that Mograine is revived;
- her run time (CA9 at f+10 assumes about 7 s, as on this instance).

Expected on C++ for round 6:
- on the point-100 path, green;
- on CA14's path, Fall nelze posoudit (CA9 and CA10 n/a) and the rest green.

A read asked of 230 (SELECT only, one C++ world), on how often Mograine's Hammer of Justice can land, to size the tries:
- `SELECT entry, spell_list_id FROM creature_template WHERE entry = 3976;`
- `SELECT * FROM creature_spells WHERE entry = <that spell_list_id>;`

### 9.9 Round 5 on C++ (i2), the trash clear's misses and TH2: root causes offline (SM1, 2026-11-02)

Runs i2-20261102-224859 (sm-doan, sm-herod, sm-vishas, sm-scorn) and i2-20261102-230049 (sm-loksey, sm-thalnos, sm-herod-death,
sm-ashbringer). The clear held on sm-doan, sm-herod-death, sm-fairbanks and sm-cathedral. Every listed spawn was read per guid
against the wire (`hp- <entry> 0/` and `seen` by the guid's low part). Wire times are local; trt.log is UTC (one hour less).

- **sm-herod, Room (nelze posoudit): a spawn off the list, called to assist.** The attacker is the Scarlet Defender 89094
  (`attack start by 4298 on player [0xf1300010ca015c06 -> 0x1b]` 22:53:51.124; 0x15c06 = 89094). It is a plain base spawn at
  1931.72 -363.25 18.09 (no wander, no path, no pool), seen alive at 1931.7 -363.2 at 22:50:59. It is 77.0 yd from Herod's spawn, 68.7 yd
  from the walk-out spot 1925 -431.65 and 67.1 yd from the lever landing, so it was off the list. It stands 9.3 yd from HE1's summon spot
  1926.03 -370.61. The four summoned myrmidons wait there until the Room step; their `attack start by 4295 on player` x4 at
  22:53:49.641 came while they still stood there (`move 4295 walk to 1922.9 -370.7` at 22:53:48.120). The Defender started 1.48 s
  later: the core's assistance call (family assistance, 10 yd radius, 1.5 s delay). Afterwards it ran to One (`move 4298 run to
  1924.8 -431.4` 22:53:59.662). The cause is not the hop, the pick, a respawn or a door: a fight spot was missing.
- **sm-vishas, Setup and Pull (nelze posoudit): Scryer spawns that came as Torturers.** The seven Scryer spawns 27440, 27446-27448,
  39854, 39855 and 39857 have two entries in `sql/base` creature (id 4293, id2 4306), and the core rolls one at each spawn. On i2 four
  came as 4306: `seen 4306` 22:51:06.561 for 39855 (1807.5 1170.4), 27447 (1755.5 1146.7), 39854 (1793.1 1146.4) and 27446 (1784.4
  1118.8). The pick's name gate held only "Scarlet Scryer", so each hop found no living Scryer within 11.1 yd and passed, and none of
  the four died. The wire's four `hp- 4293 0/` are the four that came as Scryers: 39857 at 22:51:43.980, 2583149 at 22:51:57.655, 27448
  at 22:52:03.692 and 27440 at 22:53:13.660. 27446, 6.1 yd from Vishas, was the Pull's attacker: `attack start by 4306 on player
  [0xf1300010c5006b36 -> 0x31]` at 22:53:32.141 (0x6b36 = 27446; the guid carries id 4293, the wire's entry is the rolled 4306). The
  other 21 listed spawns all died. The count premise was right to say cannot-judge: those units lived.
- **sm-scorn, Setup (nelze posoudit): the same two-id Scryers, and a stale pool table.**
  - Its three Scryer spawns (39855, 39857, 27440) all came as 4306 (`seen 4306` 22:52:26.964 and 22:55:59.589); none died.
  - The undead count: the generator's pool table lacked 39859 (6427, pool 18903 in `sql/base` pool_creature, 8 yd from the other three
    members at 1749.61 1247.4) and the whole of pool 18906 (39907, 39926-39928). So 39859 was a hop and a count of its own, and the
    18903 hop (to 12164, unspawned: `watch: creature 12164 not streamed`, 21:51:26.836Z) picked without "Haunting Phantasm" and killed
    nothing. 39859 was the point's live member and died on its own hop (22:52:21.591). The 21 points all died (21 `hp-` of the undead
    entries); the premise asked 22 because pool 18903 was counted twice.
- **sm-thalnos, Pull, TH2 red: the card, not the module.** The clear's last hop, the Phantasm 39908 at 1814.89 1417.88 z 8.45, is 5.6 yd
  from Thalnos in 2D and 16.4 yd above him. The walk to his spawn stopped there: `walk 5.2 yd -> walked 1.1 yd, blocked at X 1816.2
  Y 1416.7` (22:04:55.673Z). One's `.gps` read Z 8.456085 (22:04:57.292Z) and Thalnos's read Z -7.917310 (22:05:02.913Z), so One stood
  on the floor above him. The 2D check called it reached (`gob=walked`, lua 23:04:57.990).
  - The melee hold read 4.1 yd in 2D and never came within reach. The swing was refused for range (23:05:53.189) and Thalnos never
    aggroed on it.
  - The GM-hit fallback pulled him 10 s later: `hp- 4543 13979/13980 (-1)` and `attack start by 4543 on player` at 23:06:03.977. With
    the same tick came `move 4543 run to 1816.0 1416.8 9.0 26 pts 10587 ms`: a 10.6 s path up to One's floor.
  - Through the floor One was out of his line of sight. His first spells came as he arrived: Flame Shock at 23:06:13.879 and Shadow
    Bolt at 23:06:13.985, with `move 4543 stop` at 23:06:14.025. Bolts then came every 4 s (TH2's second clause and TH4 PASSED).
  - The module is as the SHEET reads it: `ShadowBolt_Timer = 2000`, retried every 2 s with `DoCastSpellIfCan` on the victim
    (boss_bloodmage_thalnos.cpp:59, 110-116). A cast at a victim out of line of sight is refused and writes no `start`.
  - Rounds 1 and 2 (i1-20261102-192802, i1-20261102-201356) took the hop (`gob=hop`, One at Z -7.917). Their pull came 1 s after p,
    and TH2 PASSED.
  - The round-4 clear changed where One starts the walk. No SM2 item.

The fixes, in `sm_cards.py` only:
- **(a) Herod's summon spot is a fight spot.** The herod list is recomputed from `sql/base` with HE1's summon spot 1926.03 -370.61 18
  added to Herod's spawn, the walk-out and the lever landing (60 yd 3D, wander radius and path included). The method reproduces the old
  15 exactly without the spot. Nine spawns join: 89071 (4289), 89076, 89077, 89082, 89094 (4298), 89078, 89090-89092 (4295). The list
  goes from 15 hops to 24, farthest first. sm-herod and sm-herod-death share it.
- **(b) Two-id spawns.** `TRASH_IDS` holds the seven Scryer spawns (4293 / 4306, from `sql/base` creature id / id2; map 189 has no
  others). A spawn's pick takes every entry's name. The read-back joins entries that a spawn can come as into one group: sm-vishas
  asks 15 of 4293 or 4306 (8 two-id spawns + 7 Torturers), sm-scorn asks 3. The fight's forbid takes 4306 too (sm-scorn's lacked it).
- **(c) The pool table follows `sql/base`.** All seven pools 18901-18907 are listed with every member (guid, entry, spot). A point is
  one hop per distinct spot (members more than 2 yd apart; the listed member's spot first) and one count. Its pick takes every
  member's name, listed or not. Pool 18903 now hops to 12164's spot and then to 39859's, both with "Haunting Phantasm". sm-scorn's undead
  premise is 21; its hop count stays 64.
- **(d) The walk to a boss is checked in 3D.** `go_to` takes the spot's z. `boss_setup` passes the boss's spawn z (Doan 18.49, Loksey
  18.63, Thalnos -7.92, Vishas 7.57) and sm-scorn its point's 18.67. One off the boss's floor gets the marked hop (`.go creature`),
  as in rounds 1 and 2 at Thalnos. In the round-5 runs of sm-doan, sm-loksey, sm-vishas and sm-scorn the read z was within 0.1 yd of
  the spawn z, so the check still says `walked` there.
- **Unchanged:** the pick and `.die` gate (living, 11.1 yd, by name), the read-back's strictness (a spawn missing on a world stays a
  cannot-judge, never a red), the Chapel Door guards, Mograine's pull, Vorrel's summon, the cathedral's walk-off and its fallback,
  and the CA5 witness. sm-cathedral, sm-fairbanks and sm-ashbringer are byte-identical: the shared clear code changed, but their
  lists have no pool and no two-id spawn, and they have no `go_to` through `boss_setup`.

Rejudged over the round-5 runs (`rejudge_a_new_card_over_a_recorded_run`); no clause turned red:
- sm-herod: Setup nelze posoudit, because the nine new spawns were not hopped in the old run (4289 1 of 2, 4295 5 of 9, 4298 6 of 10).
  Room stays cannot be judged. The rest PASSED.
- sm-herod-death: Setup cannot be judged for the same reason (it was PASSED). Pull, Death, Trainees and Lever PASSED.
- sm-vishas: Setup cannot be judged (11 of 15: the four Torturers lived). Pull stays cannot be judged; Sixty, Thirty and Out PASSED.
- sm-scorn: Setup cannot be judged by the Scryer group alone (0 of 3); the undead premise is PASSED (21 of 21). The rest PASSED.
- sm-thalnos: as before (Pull FAILED by TH2: the recorded run stood on the wrong floor); Setup, Low and Out PASSED.
- sm-doan: all PASSED. sm-loksey: as before (Pull FAILED by LK2, SM2 item 10).

Only the lab can confirm these:
- that the 3D check hops One onto Thalnos's floor and the pull comes at once (TH2 green, as in rounds 1 and 2);
- that the nine new herod hops land and kill, especially the hall's myrmidons by the summon spot;
- that a two-id spawn's Torturer is picked by name within 11.1 yd;
- that pool 18903's second hop finds 39859 within 11.1 yd: it wanders 3 yd and `.go creature` follows its live spot.

Reads asked of 230 (SELECT only, one C++ world and one rows world):
- `SELECT guid, id, id2, id3, id4 FROM creature WHERE map = 189 AND (id2 <> 0 OR id3 <> 0 OR id4 <> 0);` (expected: the seven Scryer
  spawns, 4293 / 4306)
- `SELECT guid, pool_entry FROM pool_creature WHERE pool_entry BETWEEN 18901 AND 18907 ORDER BY pool_entry, guid;` (expected: the 28
  of `TRASH_POOLS`)

SM2: nothing new. Expected on C++ for round 6:
- sm-loksey: LK2 red (SM2 item 10);
- sm-thalnos: TH3 red (SM2 item 5);
- sm-fairbanks: FB6 and FB4 red (SM2 items 1, 2);
- the rest green.

Reruns (lab), the changed cards: sm-herod, sm-herod-death, sm-vishas, sm-scorn and sm-thalnos. sm-doan and sm-loksey changed only in
the reach check's text: the same behaviour, so a rerun is optional.

### 9.10 Round 6 on C++ (i2): sm-cathedral, sm-herod HE5, sm-loksey LK2 on the rows (SM1, 2026-11-02)

Runs: i2-20261102-230830 (sm-cathedral, cards edad7298d), i2-20261102-232602 (sm-herod) and i2-20261102-230049 (sm-loksey).
Wire times are local; trt.log is UTC (one hour less). Marks in sm-cathedral: f0 23:16:21.210, f 22.218, x10 32.534, r 34.176, h0 23:17:08.028,
he 28.072, m0 28.072, m 37.269, wk0 41.280, e 56.509, ee 23:18:18.534, f2 41.990, i4m 23:19:19.217.

**sm-cathedral**
- **RC1, CA9 and CA10 (Fall, n/a): the path was read too late.** Whitemane took the point-100 path, and the wire shows it:
  - Her run order came at f0+0.6: `move 3977 run to 1146.8 1396.8 32.3 11 pts 6973 ms` (23:16:21.785). Its end point is the `.gps`
    of the fallen Mograine (1146.77 1396.79).
  - She cast 9232 out of combat (`start 9232 by 3977` 23:16:28.750), and it landed on him (`spell 9232 by 3977 hit on 3976` 30.759).
  - The pair's `attack start` on One came only at 23:16:34.085, when data 3 called SetInCombatWithZone 4 s after the hit.
  - The Lua read of her combat state, meant for f+10, came at 34.177, 92 ms after that attack. It said `combat=yes`, and the
    `when` turned CA9 and CA10 into n/a.
- **RC2, CA14 after the point-100 resurrection (Whitemane): not reachable by design, not a defect.** The push took her to 49.3 %
  (`hp- 3977 4902/9937` 23:17:08.107) and to 28 % (2787/9937, 28.160). She cast no 9256 and no 9232 in h0..he. The cause:
  - 397703 (her resurrection script, at point 100 or point 101) ends with `Set Phase to 1`.
  - 397702 (Deep Sleep at 50 %) has an inverse phase mask of 2, so phase 1 bars it (`CreatureEventAI.cpp:136`).
  - Only an evade sets phase 0 again (397701, out of combat).
  - On CA14's own path 397702 fires before any resurrection (phase 0) and is once-only (event_flags 0, `CreatureEventAI.cpp:454`).
  - The base rows are the same on both worlds, and the d6 rows (cat) do not touch the phase. Parity holds; no SM2 item.
- **RC3, Wipe (red) and Both: Whitemane was never killed.**
  - `kill_named` counted in `trtKN`, which is also `trash_kill`'s table of names. `trtKN + 1` on a table is a Lua error on every tick.
  - A kill whose unit was not already selected therefore never picked it: there was no `.damage` and no by-name pick between
    22:17:28.086Z and `.god off` (22:17:54.976Z), and no `hp- 3977 0/` at all.
  - The Both step's CA18 read "Instance data 1 = 3" (23:19:19) came with her alive; only `hp- 3976 0/` landed (23:19:14.546).
- **RC3b: `seen 3977 hp` cannot see her respawn.** Respawn() keeps the guid, so the wire writes no `gone`/`seen` (wire.rs). At her
  spawn she is beyond the 60 yd of the `hp` lines. Round 4 (i2-20261102-215405) proves it:
  - `hp- 3977 0/9937` at 21:59:35.126;
  - no `seen 3977` and no `hp+` afterwards;
  - she was alive and running again at 22:00:25.410, under the same guid 0x...9c0a.
- **RC4: Mograine's push hit Whitemane.** The pick and the push's first `.damage` came in one tick. The server still had her
  selected, so `hp- 3977 2787/9937 (-3352)` landed at 23:17:28.160. He was hit only on the re-push (`hp- 3976 6156/13679` 36.336).
  CA13 still passed (1020 at 23:17:36).

The sm-cathedral fixes, in `sm_cards.py` only:
- `kill_named` counts in `trtKC`. The kill lines of sm-doan, sm-fairbanks, sm-herod-death, sm-loksey, sm-cathedral, sm-scorn, sm-thalnos
  and sm-vishas change only in that counter's name. sm-herod and sm-ashbringer have no kill.
- Fall: the path is read from the wire.
  - The premise is no `attack start by 3977` in f0..f0+10: she reached point 100 out of combat. Her run takes about 7 s, and the
    pair's combat starts past f+11.
  - CA9 is her run order in f0..f0+3, with no `move 3977 stop` in f0..f0+10.
  - CA10 is 9232 started and landed in f0..f0+25.
  - The f+10 Lua read is recorded only.
  - On CA14's path she takes One on her run: the premise fails and the step cannot be judged, as 9.8 meant.
- Whitemane: under rez=p100, forbids of `start 9256 by 3977` and `start 9232 by 3977` in h0..he (RC2). The ca14 forbid quotes the
  phase too. A w(1) follows each pick before a push (RC4), here and in the Fallback.
- Wipe: a premise that she died (`hp- 3977 0/` in wk0..e). CA4's respawn is a Lua read after `.revive`
  (`whitemane back=yes`, marks wb..wbe).
- Both: premises that both died between f2 and i4m, so CA18's read is judged only after the D17 kill.

Rejudged over i2-20261102-230830, nothing red:
- Setup, Pull and Fallback: PASSED.
- Fall: PASSED. CA9's run line and no stop are green, and CA10's 9232 start and hit are green.
- Whitemane: PASSED (the forbids hold, CA13 green).
- Wipe: nelze posoudit (she did not die: RC3). Both: nelze posoudit (the same).

**sm-herod, HE5 (Whirl, red): the charge left One where neither swings.**
- The whirl came at a+10.5 (`start 8989 by 3975` 23:30:35.308, pull 23:30:24.778), before the Cleave's 12 s, and froze both timers
  for the 11 s root (`he:191-203`).
- One's 20 yd step-back was blocked after 11.8 yd (22:30:39.666Z, 15.8 yd from Herod), at the foot of the lever's ramp.
- Root end and charge: `start 8260` at 23:30:46.347, then `move 3975 run to 1965.1 -446.0 7.2` (46.401), 1.4 yd from One. Herod's
  floor is z 6.26; the ramp beside it is at z 12 (his Room-step runs to 1970.5 -448.1 12.1).
- From there no swing either way for 23 s: one `melee by 3975 on player 0 state 2` at 46.957, then none until the Cleave at
  23:31:09.988, when One walked to the lever. The hold reported "1.4 yd, steps back 1.4 yd, blocked after 0.0 yd" each second.
- The Cleave keeps its timer until a cast lands (`he:231-237`), and DoCastSpellIfCan refuses it with the victim out of reach. Then
  the second whirl (23:31:10.326) froze it again, which gives the 23 s rhythm the lab saw.
- The melee reach check includes a z term (`Unit.cpp:11155`), which fits a 1.4 yd 2D gap at the ramp's foot. One's z is not on the
  wire, so this is the likely cause, not a proven one.
- Round 5 (i2-20261102-224859) had the same 23 s gap after its charge (`melee by 3975` 22:52:53.179, then nothing to 22:53:16.814).
  It was green only because its Cleave came at a+12, before its whirl at a+14.7. On i1 (round 2, i1-20261102-200719) Herod stopped
  2.1 yd off (-445.3, z 7.3), and the swings went on.
- Not a module defect.
- Fix: a Cleave step after the Whirl.
  - One walks back to Herod's spawn (1965.09 -431.61, the flat floor) and holds melee.
  - Premise: `melee by 3975 on`.
  - HE5: `start 15496 by 3975` within 25 s. An overdue Cleave fires on reach; otherwise it is due within 12 s.
- Rejudged over i2-20261102-232602:
  - Whirl: PASSED.
  - Cleave: nelze posoudit (the old run has no such step).
  - Reset: nelze posoudit, because the step marks shifted and the old run has no s6.
  - The rest: PASSED. Nothing is red.

**sm-loksey, LK2 on the rows.** The sm-rows package (trt fb3b82b0, Claude outputs/d6-wip/sm-rows) casts Summon Scarlet Hound 17164
triggered. That passes SM2 item 10's check but sends no SPELL_START, so the rows' evidence is the hound.
- LK2's cast clause takes `start 17164 by 3974` or `seen 10979 hp` (`any`) in a..a+2.5.
- The hound's `seen` stays (a..a+4).
- A new clause reads `attack start by 10979 on` in a..a+6.
- On a C++ world none of the three lines comes (SM2 item 10).
- Rejudged over i2-20261102-230049: the Pull is red only on LK2's three clauses; LK1, LK3, Setup and Out PASSED.

SM2: nothing new (item 10 notes the rows' triggered cast).

Only the lab can confirm these:
- the Wipe's kill of Whitemane and her respawn read (`whitemane back=yes`);
- the Both step's two kills;
- that CA9's run order is written: the wire writes it only within 60 yd of One, and One stands about 56 yd from her spawn;
- that Mograine's push now lands on him;
- that on CA14's path the Fall premise fails and the Fallback plays;
- that the Cleave comes on the flat floor;
- that on a rows world the hound is seen and attacks within the windows.

### 9.11 Round r167: sm-fairbanks FB5 and sm-loksey LK2 on the rows world i3 (SM1, 2026-11-03)

Run: i3-20261103-015543 (rows world; analysis in Claude outputs/d6-wip/sm-rows-2/README.md, sections 3 and 4).

**sm-fairbanks, Low FB5 (card defect).** No `start 11647` anywhere in the run.
- Root cause: the shield's rule 454204 (EVENT_T_HP at 24 %, CHECK_RESULT) fires on the tick that sees him under 24 %, but the Heal of
  the same tick (rule 454201, 12039, a 3 s cast) is already casting. TryToCast refuses the shield with SPELL_FAILED_SPELL_IN_PROGRESS
  (Creature.cpp:3805-3808), every ask is refused during the cast, and after the Heal he is at 30.5 % (hp+ 3288/10759), above the rule's range.
- The C++ as meant does the same (`fb:86-90` come before `fb:113-118`, CAST_FAIL_IS_CASTING, `PowerWordShield = true` anyway). The i1
  runs show the shield only because the Heal never comes there (SM2 item 2).
- Fix: Low pushes him to 20 %, waits 5 s (the Heal's cast is over), pushes him to 20 % again (marks h2s / h2), then waits 20 s.
  The second push takes him from about 30 % back to 20 % on the rows, where the shield casts at once. On a C++ world he is still under
  25 %, so the second push is a no-op (`hp_push` returns true with no hit). One clause: `start 11647 by 4542` over h0..he, `mn 1`, `mx 1`
  (it replaces the `within=5` clause and the `mx=1` one). FB4 is unchanged.
- Over the old runs the Low step cannot be green: they have no second push, so the step's marks h2s / h2 are missing.

**sm-loksey, Pull LK2 (card defect).** No `attack start by 10979` in the run.
- Root cause: the hound 10979 is a pet that attacks in the tick it is created, before the client has the object, so no SMSG_ATTACKSTART
  reaches the client. The wire has `target 10979 -> player` in the same ms (01:58:29.755) and `melee by 10979 on player` at 01:58:31.202.
  The rows' rule 397401 is right.
- Fix: the clause reads `melee by 10979 on player` in a..a+6, or (`any`) `attack start by 10979` or `target 10979 -> player`.

**Not card defects.**
- sm-herod Reset HE11 (the myrmidons stayed after One's death) is a rows defect: sm-rows-2 changes the generic 397511 delay-2 step.
  The card stays.
- sm-scorn's Fight swing red is a judge gap: Lich Slap 28873 is added to the judge's knockback table. The card stays.
