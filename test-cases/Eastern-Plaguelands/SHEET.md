# Eastern Plaguelands (map 0, zone 139): the audit sheet

Opus 5.5, 2026-11-15 (the coverage check of the zone module). Same structure as `test-cases/Westfall/SHEET.md`,
`test-cases/Wetlands/SHEET.md` and `test-cases/Loch-Modan/SHEET.md`. the owner’s rule of 2026-11-02: a zone is done like a
dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that differ from the
C++ are a rows defect unless the C++ is proven wrong). Row ids (ER4, DS9 ...) are cited in the quotes of the cards to be generated;
D-numbers are the parity differences of section 1.9.

It covers the whole module `modules/mod-zone-eastern-plaguelands`: **eight registered names**, legacy named scripts
(`ep:1966-2014`), every one registered under the name the world rows use, so **no dead struct**:
- `npc_eris_havenfire` (Eris Havenfire 14494) with `npc_eris_havenfire_peasant` (14484, 14485): the Priest's defence event of quest
  7622 "The Balance of Light and Shadow". The accept (`ep:640-649`) roots 8 Scourge Archers, lights the end point and sends five
  waves of peasants (65 in all) down the hill to her; 50 saved complete the quest, 15 slain fail it (`ep:158-776`).
- `npc_darrowshire_trigger` (14495) and `npc_joseph_redpath` (10936): the Battle of Darrowshire of quest 5721. The Relic Bundle's
  spell summons the trigger, which runs a five-step battle (Davil Lightfire against Horgus, then Captain Redpath until Marduk turns
  him into Redpath the Corrupted); his death brings Joseph's spirit, whose gossip completes 5721 and starts a walk to Pamela
  (`ep:982-1748`).
- `go_mark_of_detonation` (gameobject 177668): the dummy effect of Smokey's Special Compound (spell 19250) kills the nearest
  Scourge Structure 12247 and gives its kill credit for quest 6041 (mod-miscellaneous, `gameobject_scripts.cpp`).
- `npc_guard_didier` (16226) and `npc_caravan_mule` (16232): the Light's Hope caravan stays passive until struck; a mule's death
  turns the next return home into a sad stop (a line, a gossip, a despawn in 90 s) (`ep:1782-1959`).
- `npc_demetria` (12339): a Scarlet priestess with nine troopers; **nothing spawns or summons her** on fork/1181dev (`ep:783-974`).

No escort: nothing here derives from `npc_escortAI` (`ScriptedEscortAI.cpp` is not used, no `ResetEscort`). Joseph's walk is a
plain point chain. No timer captures a creature or player pointer: Eris and the trigger keep guids; Didier's and the mules'
lambdas capture the attacker only within the same call (`ep:1856-1869`, `ep:1919-1932`).

**Count:** 65 mechanic rows: M 25, E 15, U 25 (24 M read by a new card; W1 is a log read for the lab). **Cards: 5** new plus 1
parked (`ep-` prefix, none exist): ep-darrowshire, ep-darrowshire-lost, ep-smokey, ep-caravan, ep-eris-sight; ep-eris waits
for a Priest (DECISIONS 1). No old card covers the module. **Rows today** (fork/1181dev **d227e529f**, the base world and every
dated update): Eris, the trigger, Joseph, Didier and the mules have `ai_name` ''; no quest of the module has a start or end script;
spell 19250's dummy has no DB path (`SpellEffects.cpp:1276-1281`). On a rows world **quests 7622, 5721 and 6041 can never be
completed** (7622 and 5721 are event quests, 6041 needs the kill credit), Eris is visible to everyone, and the caravan fights like
any guard. **A rows wip package is needed** (R1, section 8.2; free ids **5500701-5500799**, the block for Eastern Plaguelands; map
events 5500790 and 5500791; quest start script 7622). **D: 15** (rows wrong 8, module wrong 3, open 2, equal on both 2).
**Module defects: 12 items** (medium 2, low 6, trivial 3, doc 1). **Rows defects: 3** (R1 high, R2 low, R3 low).
**Lead faction (4.1):** every runnable card plays **One**, the level 60 Human Paladin: the quests 5721, 6041 and 9165 have no race
gate (`RequiredRaces` 0) and their NPCs (Chromie, Smokey LaRue, Pamela, Didier) are neutral; 7622 is Priest only and needs a Priest
seat that does not exist yet.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-eastern-plaguelands/` on fork/1181dev **d227e529f** (read at 529f4e076; nothing under the module,
  `src/game` or the module's rows changed since; the module's last commit **bfc12d0a1**, 2026-11-10), read by `git show`. This
  worktree is tc/ep-sheet off fork tc/cards-new-way 064575a37.
  - `ep:N` = `src/eastern_plaguelands.cpp` (2016 lines);
  - `ldr:N` = `src/mod_zone_eastern_plaguelands_loader.cpp` (22 lines; Enable defaults to 1, `ldr:15`; the startup lines
    `ldr:17` and `ldr:21`);
  - `conf` = `conf/mod-zone-eastern-plaguelands.conf.dist` (`Enable = 1`), README: "the core gives the creatures their ai_name".
- **Core** (fork/1181dev): `CreatureAISelector.cpp:44-46` (a script AI first, else the `ai_name`), `ScriptedAI.cpp:32` (no
  aggro while passive), `Player.cpp:15003-15021` (the accept runs the C++ hook, then the `StartScript` whatever the hook did),
  `Commands.cpp:4148` (`.quest add` gives no accept hook), `Commands.cpp:4276` (`.quest status`), `SpellEffects.cpp:1276-1281`
  (a dummy on a GO goes only to the script), `TemporarySummon.cpp:124-146` (TIMED_OR_DEAD: the timer runs only out of combat),
  `CreatureGroups.cpp:57-74` (0x40 tells the leader a member died), `Creature.cpp:932` (`JustRespawned` only at a respawn),
  `GameObject.cpp:1278-1284` (a GM is sent unspawned objects).
- **Rows** (fork/1181dev): the base `sql/base/tw_world_*.sql` (cited `b:<table>`) and the dated updates:
  - `w0510` = `20260510092659_world.sql` (`creature_template` REPLACE): 14494 Eris `:10197`, 14484 `:10187`, 14485 `:10188`, 14486
    `:10189`, 14489 `:10192`, 14495 `:10198`, 14503 `:10206`, 12339 `:9502`, 12352 `:9515`, 10926 `:8781`, 10936 `:8787`, 10937
    `:8788`, 10938 `:8789`, 10944 `:8795`, 10946 `:8797`, 10948 `:8799`, 12247 `:9470`, 16226 `:11274`, 16232 `:11279`;
  - `w0507` = `20260507165648_world.sql` (`quest_template` REPLACE): 5721 `:3586`, 6041 `:3664`, 7622 `:4014`, 9165 `:5142`;
  - `w0507r` = `20260507184157_world.sql` (quest relations);
  - `w0508` = `20260508192404_world.sql` (`gameobject_template` REPLACE): 177526 `:7515`, 177668 `:7530`, 177672 `:7534`,
    179693 `:8034`, 179694 `:8035`;
  - `w0804` = `20260804182219_world.sql` (the Darrowshire square focus 944 `:54`);
  - `w1012` = `20261012173340_world.sql` (`:19-23`, Field Marshal Chambers' reset of the caravan skips a missing Didier).
- **Old cards**: the flat cards in `Claude outputs/karty/test/*.toml` of the trt repo, grepped by every name and entry of the
  module; `test-cases/**` on tc/cards-new-way.
- **Gaps checklist**: `agent-wiki/gaps-checklist.md`.

## 1. Inventory

### 1.1 Units, objects, quests (map 0)

| Entry | Name | Template (rows) | Spawn | C++ |
|---|---|---|---|---|
| 14494 | Eris Havenfire | faction 35, npc flags 3, unit flags 386, gossip 5857, `ai_name` '', `w0510:10197` | guid 1173086 (3324.38, -2994.73, 164.79), respawn 900 s, `b:creature` | `npc_eris_havenfire` |
| 14484 / 14485 | Injured / Plagued Peasant | faction 290, `EventAI` (1448401 / 1448501: Death's Door 23127 at spawn) | summoned only | `npc_eris_havenfire_peasant` |
| 14486 / 14489 | Scourge Footsoldier / Archer | faction 14, no script | summoned only | spawned by Eris |
| 14503 | The Cleaner | faction 14, level 63 | summoned only | `npc_the_cleaner` (mod-miscellaneous) |
| 179693 / 179694 | Peasant Light Trap / Death Post | type 5, `w0508:8034-8035` | summoned only | summoned by Eris |
| 14495 | Darrowshire trigger | faction 14, unit flags 33554944, `flags_extra` 2 | summoned by `spell_scripts` 18987 (command 10, 3600 s, at (1446.8, -3694.27, 76.60)) | `npc_darrowshire_trigger` |
| 10944 / 10937 | Davil Lightfire / Captain Redpath | 10944 `EventAI` (Devotion Aura), 10937 '' | summoned only | the trigger's allies |
| 10946 / 10938 / 10939 | Horgus / Redpath the Corrupted / Marduk the Black | 10946 `EventAI` (Unholy Aura) | summoned only | the trigger's foes |
| 10951-10954, 10947 | corpse, skeleton, servant, Bloodletter, Betrayer | faction 974 | summoned only | the trigger's waves |
| 10948-10950 | Defender, Disciple, Militia | `EventAI`: at death cast 33029 Summon Darrowshire Betrayer | summoned only | the trigger's waves |
| 10936 | Joseph Redpath | faction 35, npc flags 1, gossip menu 0, `w0510:8787` | summoned only | `npc_joseph_redpath` |
| 10926 | Pamela Redpath | npc flags 2, ender of 5721, giver of 5149, 5152, 5241, 5942 | guid 53736 (1456.32, -3596.44, 86.96), respawn 25 s | spoken and despawned by Joseph |
| 10945 | Davil Crokford | gossip 3922 (page 4777) | summoned only | summoned at the end |
| 944 | Darrowshire square spell focus | type 8, focus 944, radius 20, `w0804:54` | guid 399422 (1440.56, -3699.46, 77.52) | none |
| 177526 | Relic Bundle | type 8, `w0508:7515` | summoned by 18987 effect 76 | none |
| 177668 | Mark of Detonation | type 8 focus 983 radius 4, `w0508:7530` | 8 spawns (45697, 45698, 45772, 45773, 45801, 45907, 45911, 45913), respawn 345 s | `go_mark_of_detonation` |
| 12247 | Scourge Structure | faction 77, unit flags 33555200 | 8 spawns, each within 0.8 yd of a mark, respawn 518 s | killed by the mark's script |
| 177672 | Smokey's Special Compound | type 6 trap, spell 19237 "Smokey's Explosion" | summoned by 19250 effect 2 | none |
| 16226 | Guard Didier | faction 1624, npc flags 1, gossip 7165, spell list 162260, `w0510:11274` | guid 1383 (2305.30, -5286.12, 82.06), respawn 14400 s, waypoint path 16226 (53 points) | `npc_guard_didier` |
| 16232 | Caravan Mule | faction 290, `w0510:11279` | guids 160009-160013 by Didier, respawn 14400 s; `creature_groups` leader 1383, flags 79 | `npc_caravan_mule` |
| 12339 / 12352 | Demetria / Scarlet Trooper | 12339 `EventAI`, spell list 123390, path 12339 (100 points) | **12339: none**, no summoner | `npc_demetria` |

Quests (`w0507`): 7622 (Priest only, `RequiredClasses` 16, races 0, `SpecialFlags` 2, after 7621, giver and ender Eris); 5721
(races 0, after 5941, giver Chromie 10667 in Andorhal, ender Pamela, `SrcItem` 15209 Relic Bundle with spell 18987, one charge,
`SpecialFlags` 2, next 5942); 6041 (races 0, after 6026, giver and ender Smokey LaRue 11033 at Light's Hope, `SrcItem` 15736 with
spell 19250 and 10 charges, 12247 x8); 9165 (races 0, giver Didier, ender Dispatch Commander Metz 16212). No `quest_start_scripts`
or `quest_end_scripts` row and no `StartScript`/`CompleteScript` for any of them.

### 1.2 The way in

All three runnable subjects are open ground in the zone, reached by one `.go` each:
- Darrowshire: Chromie (guid 45453, (1452.81, -1279.91), Western Plaguelands) for the accept, then `.go xyz 1446.8 -3694.27 76.6`
  (the trigger's spot; the focus 944 is 7 yd away, radius 20). The square's own hostiles are open check 6.4.
- Plaguewood: mark 45697 (2803.14, -3759.45, 126.20) and its structure 54271 (2803.04, -3759.51); inside a Scourge building
  (open check 6.4 for the trash).
- Light's Hope: Smokey (guid 68930, (2303.41, -5305.53)), Didier's spawn (guid 1383) and Metz (guid 54768); Didier walks a long
  path, `.go creature 1383` follows his live spot.
- Eris: guid 1173086 on the hill east of Corin's Crossing.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:21` (or `ldr:17` with Enable 0) | none (not loaded); "Script not found" lines for the eight names | the world log at start: a log read for the lab (6.1) | M | n/a | none |
| W2 | the AI of the subject | the module classes (`CreatureAISelector.cpp:44-46`) | the core's pick for `ai_name` '' today; `CreatureEventAI` after R1 | `.npc aiinfo` on Eris, Didier and Joseph (the trigger is not selectable: its first yell stands in) | M | n/a | every card |
| W3 | the module unloaded while an event runs | the running AI stays until the creature is recreated | the rows from the next spawn | none: a console command | U | D14 | none |

### 1.4 Eris Havenfire, "ER" (quest 7622)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ER1 | she casts Quest Invisibility 23196 on herself (aura 18, invisibility type 4): only a type 4 detector (See Priest Invis 23199) sees her | `ep:160-165` | no aura (no `creature_addon`/`creature_template_addon` row) and no AI cast: everyone sees her | One (no detection) after `.gm off`: wire `gone 14494` within 3 s and `TargetByName('Eris Havenfire')` empty | M | D1 | ep-eris-sight |
| ER2 | the accept of 7622 starts the event: 8 archers 14489 rooted at spots 5-12, not selectable; the light 179693 at (3327, -2970, 160.03) | `ep:436-464`, `ep:640-649` | none (R1) | 8 `seen 14489`, `seen 179693` | U (no Priest) | D2 | ep-eris (parked) |
| ER3 | five waves: 12, 12, 12, 13, 16 peasants (1-4 Plagued each), 6 yd around the start; the first at 10 s, then every 80 s; a spawn line on the first of each wave | `ep:466-533`, `ep:565-571` | none | `seen 14484/14485` counts per wave; one of 9712-9715 per wave | U (no Priest) | D2 | ep-eris (parked) |
| ER4 | footsoldiers 14486, 2-6 at a time at spots 2-4, from 100 s every 10-14 s (6 in 7) | `ep:500-513`, `ep:572-578` | none | `seen 14486` | U (no Priest) | D2 | ep-eris (parked) |
| ER5 | each archer shoots 23073 at a random living peasant every 3-4.4 s; an arrow deals 80-105 | `ep:597-636`, `ep:691-695` | none | combat log "Scourge Archer's Shoot hits Injured Peasant" | U (no Priest) | D2 | ep-eris (parked) |
| ER6 | an arrow casts Death's Door 23127 on its peasant 1 time in 11 | `ep:697-705` | rows EventAI 1448401/1448501 cast it at every spawn (dormant: no peasant spawns on rows) | combat log "afflicted by Death's Door" | U (no Priest) | D8 | ep-eris (parked) |
| ER7 | a peasant walks (Injured 1.0, Plagued 1.7) to a point 0-12 yd around (3347.8, -3048.2) and then 0-6 yd around (3324, -2973); a reset restarts the walk | `ep:673-688`, `ep:728-742` | none | wire moves | U (no Priest) | D2 | ep-eris (parked) |
| ER8 | a peasant at the end: saved +1, an end line 4 times in 15 (9650-9654), despawn | `ep:346-383` | none | `gone`, the lines | U (no Priest) | D2 | ep-eris (parked) |
| ER9 | a peasant's death: a Death Post 179694 (up to 14); at 15 dead the quest fails, Eris says 9648 or 9649, everything despawns and she disappears (respawn 900 s) | `ep:385-434` | none | "Injured Peasant dies." count, `seen 179694`, `.quest status 7622` "[FAILED]" | U (no Priest) | D2 | ep-eris (parked) |
| ER10 | 50 saved: 7622 complete, Eris says 9728, the light within 30 yd removed, everything despawns, she resets | `ep:535-553` | none | `.quest status 7622` "[COMPLETE]" | U (no Priest) | D2 | ep-eris (parked) |
| ER11 | Blessing of Nordrassil 23108 and line 9655 at 95 s, then every 75-90 s | `ep:584-595` | none | the cast and the line | U (no Priest) | D2 | ep-eris (parked) |
| ER12 | a moving other player (not GM) during the event: The Cleaner 14503 at him, the event fails and she disappears | `ep:211-232` | none | needs a second player | U (no Priest, two players) | D2 | none |
| ER13 | another player's spell on a peasant: The Cleaner at the start, the event fails and she resets | `ep:707-722` | none | needs a second player | U (no Priest, two players) | D2 | none |
| ER14 | the quest player's combat timer is held at 1.5 s during the event (no mount, no leave) | `ep:561-562` | none | `UnitAffectingCombat('player')` | U (no Priest) | D2 | ep-eris (parked) |
| ER15 | peasant chatter: every 20-50 s, 3 in 30, one of 9680/9682/9683 | `ep:744-776` | none | not judged (random) | U | D2 | none |
| ER16 | the constants 23107, 23119 and 23199 are never used | `ep:37-98` | n/a | none | E | = | none |

### 1.5 The Battle of Darrowshire, "DS" (quest 5721)

Times from the bundle's use `U`. Every summon is TEMPSUMMON_TIMED_OR_DEAD_DESPAWN 120 s (the timer runs only out of combat,
`TemporarySummon.cpp:124-146`). The lines 7366, 7368, 7369 and 7407 are said by the nearest living Defender within 100 yd.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DS1 | the bundle at the square (focus 944) places the Relic Bundle 177526 and summons the trigger | `spell_scripts` 18987 (both modes) | the same | wire `seen 177526` in U..U+3 | M | = | ep-darrowshire, ep-darrowshire-lost |
| DS2 | a second trigger within 100 yd removes itself (one battle at a time) | `ep:1259-1268` | none | needs a second bundle | U | D3 | none |
| DS3 | U+6: a Defender at the square yells 7358 and runs to the defenders' spot 4 | `ep:1453-1465` | none: the trigger has `ai_name` '' | the yell in U+4..U+10 | M | D3 | ep-darrowshire, ep-darrowshire-lost |
| DS4 | from U+15 every 25 s 3-6 corpses/skeletons (10951/10952) at spots 0-2; from U+17 every 45 s three Defenders 10948 | `ep:1272-1302` | none | `seen 10951`/`10952` 3-6 in U+14..U+20; `seen 10948` 3 in U+16..U+22 | M | D3 | ep-darrowshire |
| DS5 | a Defender's, Disciple's or Militia's death summons a Darrowshire Betrayer 10947 | rows `EventAI` on 10948-10950 (spell 33029, both modes) | the same | not judged (deaths are random) | E | = | none |
| DS6 | U+126..U+186: Davil Lightfire 10944 yells 7343; the servant and patrol timers start | `ep:1466-1478` | none | the yell in U+120..U+192 (mark `D`) | M | D3 | ep-darrowshire, ep-darrowshire-lost |
| DS7 | in step 2, every 35 s 3-6 Servants of Horgus 10953 | `ep:1304-1324` | none | `seen 10953` from D+4 | M | D3 | ep-darrowshire |
| DS8 | Silver Hand Disciples 10949 never come: their timer fires in step 2, fails its `PhaseStep <= 2` test, is zeroed and never re-armed (item 1) | `ep:1326-1341`, `ep:1474` | none | recorded, not judged | E | D11 | none |
| DS9 | D+60: Horgus 10946 appears by Davil, attacks him and yells 7344; 3 s later Davil says 7346 and the step waits for Horgus's death | `ep:1480-1501` | none | `seen 10946` and 7344 in D+58..D+66 (mark `H`); 7346 in H+2..H+5 | M | D3 | ep-darrowshire |
| DS10 | Horgus's death: a Defender says 7368; step 3 in 8 s | `ep:1212-1219` | none | "Horgus the Ravager dies." (mark `K`); 7368 in K..K+2 | M | D3 | ep-darrowshire |
| DS11 | Davil's death before step 3: a Defender says 7366 and everything despawns (no quest fail; the one-charge bundle is spent) | `ep:1220-1230`, `ep:1099-1119` | none | "Davil Lightfire dies." (mark `X`); 7366 in X..X+2; `gone` of every summon in X..X+7; no `seen 10946` | M | D3 | ep-darrowshire-lost |
| DS12 | K+8: Davil says 7227 and leaves in 2 s; K+18: Captain Redpath 10937 yells 7355 | `ep:1503-1521` | none | 7227 in K+7..K+10, `gone 10944` in K+9..K+12; `seen 10937` and 7355 in K+17..K+21 (mark `R`) | M | D3 | ep-darrowshire |
| DS13 | from R+4 every 35 s three Bloodletters 10954 patrol the square | `ep:1343-1352`, `ep:1405-1438` | none | `seen 10954` from R+3 | M | D3 | ep-darrowshire |
| DS14 | Captain Redpath's death before step 5: 7369 and everything despawns | `ep:1232-1241` | none | not judged (the same path as DS11) | E | D3 | none |
| DS15 | R+300..R+350: Marduk 10939 yells 7471 within 10 yd of Redpath; 5 s later he kills Redpath and Redpath the Corrupted 10938 yells 7357; Marduk leaves after 12 s | `ep:1524-1557`, `ep:1121-1160` | none | `seen 10939` and 7471 in R+298..R+352 (mark `M`); "Captain Redpath dies." and `seen 10938` with 7357 in M+4..M+7; `gone 10939` in M+11..M+14 | M | D3 | ep-darrowshire |
| DS16 | Redpath the Corrupted's death: a Defender says 7407; Joseph 10936 at the square (600 s) and Davil Crokford 10945 (120 s); every other summon leaves in 5 s and the trigger goes | `ep:1243-1251`, `ep:1099-1119` | none | "Redpath the Corrupted dies." (mark `C`); 7407 in C..C+2; `seen 10936`, `seen 10945` in C..C+2; `gone 10948` in C+4..C+7 | M | D3 | ep-darrowshire |
| DS17 | a Davil (step 2) or a Captain Redpath (step 4) that leaves by his 120 s out-of-combat timer is no death: no fail, the step waits forever and the trigger stays its 3600 s, refusing every new battle within 100 yd (item 2) | `ep:1480-1484`, `ep:1524-1557` | none | recorded, not judged | E | D12 | none |
| DS18 | the trigger's removal despawns everything (`OnRemoveFromWorld`) | `ep:1085-1090` | none | not judged | E | D3 | none |
| DS19 | Joseph's gossip: page 10935 (no `npc_text`: the core's fallback page, item 8); with 5721 incomplete it completes 5721, he begs and the walk starts in 30 s (once) | `ep:1737-1748`, `ep:1603-1611` | none (no Joseph on rows) | `.quest status 5721` "[INCOMPLETE]" before, "[COMPLETE]" after the click | M | D3, D9 | ep-darrowshire |
| DS20 | J+30: Joseph walks to P0, P1 (says 7397), P2; Pamela says 7399 and walks to her door; at P2 the dialog 7400, 7401, 7398, 7402, 7403; then Joseph leaves in 6 s and Pamela in 4 s | `ep:1613-1730` | none | wire moves of 10936 from J+29; the five lines in order; `gone 10936`, `gone 10926` | M | D3 | ep-darrowshire |
| DS21 | Pamela comes back (respawn 25 s) and takes 5721; 5942 follows | `b:creature` guid 53736, `w0507:3586` | the same | `seen 10926`; the turn-in; the next quest offered | M | = | ep-darrowshire |
| DS22 | the Redpath Militia 10950 never come: their timer fires in step 4, fails `PhaseStep <= 4`, is zeroed; their 8 random lines are never said (item 1) | `ep:1354-1403`, `ep:1520` | none | recorded, not judged | E | D11 | none |

### 1.6 Smokey's compound, "MD" (quest 6041)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MD1 | 19250 effect 0 (dummy, on the mark by `spell_script_target`) from a player: the nearest living 12247 within 8 yd gives its kill credit and dies | `ep:1757-1769` | none: a dummy on a GO only calls the script (`SpellEffects.cpp:1276-1281`) | "Scourge Structure dies." in P..P+2; the quest log objective 1/8; `.quest status 6041` still "[INCOMPLETE]" | M | D4 | ep-smokey |
| MD2 | 19250 effect 1 summons the trap 177672 (Smokey's Explosion 19237) | spell data (both modes) | the same | `seen 177672` in P..P+2 | M | = | ep-smokey |
| MD3 | the credit counts only for a player with 6041 (the core checks the quest) | `ep:1765` | n/a | not judged | E | = | none |
| MD4 | the mark is despawned at once (respawn 345 s) | `ep:1770-1771` | none | `gone 177668` in P..P+2 | M | D4 | ep-smokey |
| MD5 | eight structures complete 6041 (the other seven marks are the same code) | `w0507:3664` | none | not judged (one mark is played) | E | D4 | none |
| MD6 | the mark despawns even with no structure in 8 yd (item 11) | `ep:1770` | none | not judged (every structure stands at its mark) | E | D4 | none |
| MD7 | the structure's and the mark's return (518 s, 345 s) | `b:creature`, `b:gameobject` | the same | none: no card waits 9 min | U | = | none |

### 1.7 The Light's Hope caravan, "DC" (quest 9165)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DC1 | at a respawn Didier is passive and his gossip is 7165 | `ep:1802-1807` | the core's pick: not passive; gossip 7165 from the template | `.npc aiinfo` after `.respawn`; the gossip page (benilla, unverified) | M | D5 | ep-caravan |
| DC2 | the route: 53 points, lines 12105/12113 at point 1, the gossip flag off at 2, Mark of Didier 28114 at 6, the end at 52/53 (flags 3, menu 7167, 9165 offered for 30 s, line 12128, Field Marshal Chambers 16254 for 660 s) | rows `creature_movement_template` and scripts 1622601-1622653 (both modes) | the same | none: a whole cycle is a long watch | U | = | none |
| DC3 | a mule's death (leader flag 0x40) marks Didier; at his next return home after a fight he stops, says 12118, cries, offers gossip 7168 and despawns with the mules in 90 s, Mark of Didier removed | `ep:1817-1849`, `ep:1851-1854`, `CreatureGroups.cpp:57-74` | none | "Caravan Mule dies."; 12118 in E..E+10; `.npc info` gossip flag; `gone 16226` and `gone 16232` in E+88..E+95 | M | D6 | ep-caravan |
| DC4 | a hit on Didier or a mule turns the whole group aggressive against the attacker | `ep:1856-1878`, `ep:1919-1941` | group 0x2 (aggro together) only | combat log blows of Didier and of a mule on One within 3 s | M | open (D5) | ep-caravan |
| DC5 | passive: a hostile in sight is not attacked; a passive member out of reach only adds threat | `ep:1880-1895`, `ScriptedAI.cpp:32` | the core's AI attacks | none: no clean hostile near the route | U | D5 | none |
| DC6 | Didier's death despawns every living member | `ep:1809-1815` | none (the group only respawns together) | "Guard Didier dies."; `gone 16232` x4-5 in G..G+2 | M | D7 | ep-caravan |
| DC7 | 9165 given at the end, turned in to Metz | rows (both modes) | the same | none (DC2) | U | = | none |
| DC8 | Chambers resets the nearest Didier at his point 14, skipping a missing one | `w1012:19-23` (both modes) | the same | none | E | = | none |
| DC9 | after a server start Didier is not passive until his first respawn (`Reset` empty, item 9) | `ep:1800`, `Creature.cpp:932` | the core's AI, not passive | recorded, not judged | E | D15 | none |

### 1.8 Demetria, "DM", the quests "Q" and the source, "H"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DM1 | at her point 0 (DB point 1): with a trooper 12352 within 60 yd she leaves, else nine troopers in a 3 yd ring | `ep:805-838` | `EventAI` 1233905/1233906, path 12339 | none: no spawn, no summoner | U | D13 | none |
| DM2 | point 99 (DB 100): troopers and herself despawn; her death despawns them | `ep:805-860` | path only | none | U | D13 | none |
| DM3 | every 10 s she raises any dead 12352 within 40 yd (hers or not) | `ep:862-870`, `ep:952-969` | none | none | U | D13 | none |
| DM4 | her fight: Mind Blast, Pain, Mind Flay, Dominate Mind, dispels, Psychic Scream at 30 %, Shadowform; the `UpdateAI` override skips spell list 123390 | `ep:872-938` | spell list 123390 and the EventAI | none | U | D13 | none |
| DM5 | `guidScarletTrooper[9]` is never zeroed (item 10) | `ep:803`, `ep:847` | n/a | none | U | D13 | none |
| Q1 | 5721, 6041, 9165 have no race or class gate | `w0507` | the same | the accepts in the cards | E | = | none |
| Q2 | 7622 is Priest only (`RequiredClasses` 16), after 7621 | `w0507:4014` | the same | none (no Priest) | E | = | none |
| H1 | the header's quest list (5211, 5742) and ContentData (`mobs_ghoul_flayer`, `npc_darrowshire_spirit`) are stale (item 12) | `ep:17-27` | n/a | none | E | = | none |

### 1.9 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | Eris's invisibility | type 4 invisible | visible to all | rows wrong (R1) | ep-eris-sight |
| D2 | the defence event of 7622 | the whole event | nothing: 7622 can never be completed | rows wrong (R1) | ep-eris (parked) |
| D3 | the Battle of Darrowshire | the battle, Joseph, the walk | the trigger stands silent for an hour; no Joseph: 5721 can never be completed | rows wrong (R1) | ep-darrowshire, ep-darrowshire-lost |
| D4 | the compound at a mark | credit, kill, the mark despawned | the trap only: 6041 can never be completed | rows wrong (R1 + DECISIONS 2) | ep-smokey |
| D5 | Didier's and the mules' manner | passive until struck, then the whole group | the core's AI (aggressive) | rows wrong (R1) | ep-caravan |
| D6 | the mule-death stop | line, gossip 7168, despawn | none | rows wrong (R1) | ep-caravan |
| D7 | Didier's death | the mules despawn | they stay | rows wrong (R1) | ep-caravan |
| D8 | Death's Door on the peasants | 1 in 11 per arrow | at every spawn (rows EventAI, dormant today) | rows wrong, latent (R3) | ep-eris (parked) |
| D9 | Joseph's gossip page 10935 | no `npc_text`: the core's fallback | (no Joseph) R1 needs a page equal to the fallback | open (R1, 6.2) | ep-darrowshire |
| D10 | Didier's end menu 7167 | page 8437 missing: the core drops the menu | the same | equal on both (R2) | none |
| D11 | Disciples and Militia never come | as written | R1 copies or both are fixed | module wrong (item 1) | none |
| D12 | the stall on a timed-out Davil or Captain Redpath | as written | R1 copies or both are fixed | module wrong (item 2) | none |
| D13 | Demetria | not spawned | not spawned | equal on both | none |
| D14 | the module unloaded mid-event | the old AI runs on | rows from the next spawn | open | none |
| D15 | Didier after a server start | aggressive until his first respawn | always the core's AI | module wrong (item 9) | none |

### 1.10 Under the loaded module (what the rows do on a C++ world)

| Rows | Run under the module? | Why / effect |
|---|---|---|
| `spell_scripts` 18987 (the trigger's summon) and the bundle GO | yes, both modes | the module needs them |
| `EventAI` of 10944, 10946, 10948-10950, 10952 | yes, both modes | no `script_name`: their auras, heals and Betrayers are part of the C++ battle |
| `EventAI` 1448401/1448501 of the peasants | no | `script_name` set: the C++ AI wins (`CreatureAISelector.cpp:44-46`) |
| Didier's path scripts 1622601-1622653 and Chambers' 1625414/1625415 | yes, both modes | they set Didier's flags and menu 7167 under the C++ too |
| R1's `EventAI` on 14494, 14495, 10936, 16226, 16232 | no | `script_name` set |
| R1's quest start script 7622 | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` (`Player.cpp:15003-15021`); R1's first step ends when condition 230121 ("the C++ runs") holds |
| R1's gossip menu for Joseph | no | the C++ `GossipHello` returns true |
| R1's EventAI or generic scripts for the marks (DECISIONS 2, bridge) | **yes, unless gated** | an EventAI on 12247 (no `script_name`) runs on both modes: gate on 230121 |

## 2. Existing cards (read)

No flat card and no `test-cases/**` card touches the module. The grep hits are other subjects:
- `a30*`, `g9`, `b295p*`/`b295pc*`: Naxxramas cards that start "outside (Eastern Plaguelands)" or park bots at
  Light's Hope Chapel (2282, -5320): keep, not this module's; note only that they use Light's Hope as a parking spot near Didier's
  route (no overlap with a card here: the caravan card runs at Didier's live spot).
- `ar20`, `b321s-scene-clear` (7622 is another number there), `b212` (9165 a coordinate), `y6-rat-live` (16226 a guid), `a14`
  (6041 a number): keep, not this module's.
- `test-cases/Northwind/*` and `test-cases/Wailing-Caverns/SHEET.md` match only number ranges: no overlap.

## 3. Gap classes (every E and U line)

- **No Priest seat** (ER2-ER14): the event cannot start without a Priest's accept (`.quest add` gives no hook, `Commands.cpp:4148`).
  ER12 and ER13 need a second player as well. ep-eris is specified and parked (DECISIONS 1).
- **Random or not reachable by a card** (ER15, DS5, DS14 same path as DS11, MD3, MD5, MD6, DC5).
- **Recorded module defects** (DS8, DS17, DS22, DC9, DM5): read, not expect-failed.
- **Long or ambient** (DC2, DC7, MD7): a whole caravan cycle or a 9 min respawn; no watch card (DECISIONS 6).
- **Unreachable** (DM1-DM5): Demetria has no spawn (DECISIONS 5).
- **Console only** (W3), **one battle at a time** (DS2), **source hygiene** (ER16, H1), **data** (Q1, Q2, DC8, DS18).

## 4. Party

One level 60 lead, alone, `.god on` (the battles are long and the foes elite). No group.

### 4.1 Character and faction

| Card | Lead | Why |
|---|---|---|
| ep-darrowshire, ep-darrowshire-lost | One (Alliance) | 5721 and its chain have no race gate; Chromie, Pamela and Joseph are neutral (faction 35); neutral content uses One by default |
| ep-smokey | One (Alliance) | 6041 has no race gate; Smokey LaRue is at the neutral Light's Hope |
| ep-caravan | One (Alliance) | Didier (faction 1624) and the mules are friendly to both; Light's Hope is neutral |
| ep-eris-sight | One (Alliance) | the read needs a character without invisibility detection: One is a Paladin |
| ep-eris (parked) | a level 60 Priest (none exists) | 7622 is Priest only; either faction; DECISIONS 1 |

No card needs a second player; no Horde card is planned (the content has no Horde gate).

## 5. Card plan (5 cards, 1 parked)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| ep-darrowshire | `The-Battle-of-Darrowshire` | One | i1 / i2 / w2 | i3 / w1 | Setup; Use; Early; Davil; Horgus; Redpath; Marduk; Corrupted; Joseph; Walk; Turn-in | W2, DS1, DS3, DS4, DS6, DS7, DS9, DS10, DS12, DS13, DS15, DS16, DS19, DS20, DS21 | about 14 min |
| ep-darrowshire-lost | `The-Battle-of-Darrowshire` | One | i1 / i2 / w2 | i3 / w1 | Setup; Use; Davil; Lost; Quiet | DS1, DS3, DS6, DS11 | about 4 min |
| ep-smokey | `When-Smokey-Sings` | One | i1 / i2 / w2 | i3 / w1 | Setup; Plant; Away | MD1, MD2, MD4 | about 2 min |
| ep-caravan | `The-Caravan` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mule; Fight; Home; Gone; Respawn; Death; Cleanup | W2, DC1, DC3, DC4, DC6 | about 5 min |
| ep-eris-sight | `Eris-Havenfire` | One | i1 / i2 / w2 | i3 / w1 | Setup; Sight | W2, ER1 | about 1 min |
| ep-eris (parked) | `Eris-Havenfire` | a Priest | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Waves; Saved; Turn-in | ER2-ER11, ER14 | about 8 min |

One card per subject for both modes: no `-cpp` twin. The world proof is W2 in each Setup (`.npc aiinfo`, the class recorded
against the run's world); in the two Darrowshire cards the trigger cannot be selected, so the first yell (DS3) stands in, with the
module's startup line in the world log (W1, 6.1). The checks the rows do not meet today carry a per-world `expect_fail` on i3 / w1
naming R1 (lifted when R1 is applied and its run is green); for ep-smokey the expect_fail names R1 and DECISIONS 2. No check
reads a module defect of 8.2: those are recorded (DS8, DS17, DS22, DC9), not expect-failed.

Expected:
- ep-darrowshire: green on C++ if Davil and Captain Redpath stay in combat often enough (item 2: each leaves after 120 s with no
  fight; the patrols and waves normally keep them busy; if a run stalls, the card's Marduk step is red and the verdict names
  item 2, not the card). **Red on rows** at Use+6 (DS3) and every later step, expect-failed on i3 / w1 by R1; DS1 green on both.
- ep-darrowshire-lost: green on C++; red on rows at DS3/DS6 (expect_fail R1); Lost and Quiet "nelze posoudit" by their premise
  (no Davil).
- ep-smokey: green on C++; **red on rows** at MD1 and MD4 (expect_fail R1); MD2 green on both.
- ep-caravan: green on C++; **red on rows** at DC1 (the AI), DC3 and DC6 (expect_fail R1); DC4 open (both may pass).
- ep-eris-sight: green on C++; **red on rows** (expect_fail R1: she stays in One's client).

**Split across worlds:** yes; each card is one file run on a C++ and a rows world; map 0 is per world. **Within one world:** the
two Darrowshire cards share the square and the one-battle rule (DS2): run ep-darrowshire-lost first (it ends with everything
despawned and 5721 abandoned), then ep-darrowshire; never both at once. ep-caravan kills Didier and the mules and ends with a
`.respawn`; nothing else uses them. ep-smokey and ep-eris-sight share nothing. **No cut into sub-cards:** the battle cannot start
at a later step (the trigger's steps are internal), so the lost check is cut out into its own short card.

### 5.1 Card spec

Build them with a generator `test-cases/Eastern-Plaguelands/ep_cards.py` that copies the helpers of
`test-cases/Westfall/wf_cards.py` and `test-cases/Loch-Modan/lm_cards.py` as they stand (the `.npc aiinfo` read waited for, the
monster-say/yell watch, the quest accept, the quest log read, the marks, the clock `until`s, the combat-log death reads) and the
`gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait).

Each card's `[card]`:
- `dungeon = "Eastern Plaguelands"`, `family = "ep"`, `suites = ["Eastern-Plaguelands"]`,
  `covers = ["modules/mod-zone-eastern-plaguelands/"]`;
- `depends` = `core:modules/mod-zone-eastern-plaguelands/`, `rows:<stamp of ep-rows>` (once R1 has its dated update, after
  20261118130000), and `trt:crates/trt/`;
- `[setup]` per card below;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof, the `expect_fail`s and the lead
  faction line (`Lead faction: One (Alliance): no race gate, neutral NPCs; neutral content uses One`);
- `trash`: per card below, from open check 6.4.

Quotes cite the row ids. English text. No task ids in code comments. The line texts are read from `broadcast_text` by the
generator and marked unverified (benilla client); the checks match the speaker and the record type, a text fragment only where
the generator has it.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, the trash clear (one `.aoedamage` with its count
  recorded, only if 6.4 finds hostiles within 40 yd), one `.go` to the subject, wait 8 s; the premises (alive, within 15 yd,
  |dz| < 3); `.npc aiinfo` (W2) where the subject can be selected; `.gm off`, then **2 s before any `seen`/`gone` check**
  (`GameObject.cpp:1278-1284`: a GM is sent what a player is not; it leaves the client at the next visibility pass).
- **Server-side quest premises by `.quest status <id>`** with One selected (`TargetUnit('player')`): "[COMPLETE]",
  "[INCOMPLETE]" (`Commands.cpp:4276`); never `.quest complete` as a premise (a spell-cast counter stays 0).
- **No `wait_for` on a line the rows never produce** (every battle line, Joseph, the mule stop): the steps run on clock `until`s
  with fixed maxima, and each later window is anchored on its mark (`D`, `H`, `K`, `R`, `M`, `C`, `J`), which on rows is absent,
  so those checks are "nelze posoudit" there and carry the expect_fail.
- **Deaths are counted by "X dies." lines only** (a player's kill also prints "You have slain X!").
- **Fights**: defend without a swing while foes run in; swing only at a foe in melee reach; start `AttackTarget()` again until a
  combat-log blow names the target. Each kill the card needs has a named FALLBACK `.aoedamage` (One's valid targets only, the
  friendly Darrowshire allies untouched) after its window, its count recorded.
- **Forbid windows** that may stay silent get a `gps_probe` before their end mark; windows close on the end mark.
- **Spots**: the square is open ground; the `.go` spots stay 25 yd from any static hostile (6.4); a summon's random point may land
  near One, so One stands at the trigger's spot (the summons walk away from it).

**ep-darrowshire** (One; `[setup]` `quests_rewarded = [5941]` with its chain, `quests_absent = [5721, 5942]`; trash: the
square's static hostiles from 6.4, else "none").
1. Setup: `.go creature 45453` (Chromie), accept 5721 (the bundle 15209 in the bags, `GetItemCount(15209) == 1`); `.go xyz 1446.8
   -3694.27 76.6`; premises: `.gps` within 8 yd of (1446.8, -3694.27), no `seen 10948` (no battle runs: DS2), `.gm off`, 2 s.
2. Use: `UseItemByName('Relic Bundle')`, mark `U`. DS1: `seen 177526` in U..U+3 (both modes).
3. Early: DS3: the Defender's yell 7358 in U+4..U+10; DS4: 3-6 `seen 10951|10952` in U+14..U+20, 3 `seen 10948` in U+16..U+22.
   One holds the square (defends, no chase).
4. Davil: `until` U+192; DS6: Davil's yell 7343 in U+120..U+192 (mark `D`, anchor_on the yell); DS7: `seen 10953` from D+4.
5. Horgus: DS9: `seen 10946` and the yell 7344 in D+58..D+66 (mark `H`), Davil's 7346 in H+2..H+5. One attacks Horgus (repeat
   until a blow names him); FALLBACK FB1 `.aoedamage` at H+60 if he lives, count recorded. DS10: "Horgus the Ravager dies."
   (mark `K`), 7368 in K..K+2.
6. Redpath: DS12: Davil's 7227 in K+7..K+10, `gone 10944` in K+9..K+12; `seen 10937` and 7355 in K+17..K+21 (mark `R`); DS13:
   `seen 10954` from R+3. One stays by Captain Redpath and kills what attacks him (FALLBACK FB2 `.aoedamage` on any foe still
   alive 30 s after it reached him).
7. Marduk: `until` R+352; DS15: `seen 10939` and 7471 in R+298..R+352 (mark `M`); "Captain Redpath dies." and `seen 10938` with
   7357 in M+4..M+7; `gone 10939` in M+11..M+14.
8. Corrupted: One attacks Redpath the Corrupted; FALLBACK FB3 `.aoedamage` at M+70. DS16: "Redpath the Corrupted dies." (mark
   `C`); 7407 in C..C+2; `seen 10936`, `seen 10945` in C..C+2; `gone 10948` in C+4..C+7.
9. Joseph: walk to Joseph (`walk_to`, he stands at the trigger's spot); `.quest status 5721` "[INCOMPLETE]"; `{ click = guid }`
   opens his gossip (mark `J`); DS19: `.quest status 5721` "[COMPLETE]" at J+1 (the page itself is unverified: the fallback).
10. Walk: DS20: a wire move of 10936 in J+29..J+33; 7397 by Joseph, 7399 by Pamela, then 7400, 7401, 7398, 7402, 7403 in order
    by J+75; `gone 10936` and `gone 10926` within 8 s of 7403 (mark `E`).
11. Turn-in: DS21: `seen 10926` in E+20..E+32; walk to Pamela, turn in 5721; the next quest 5942 offered.

**ep-darrowshire-lost** (One; the same `[setup]`; trash as above).
1-2. Setup and Use as above (DS1).
3. Early: DS3 only.
4. Davil: DS6, mark `D`.
5. Lost: at D+5 `TargetByName('Davil Lightfire')`, `.die` (a GM shortcut standing for the defence lost, named FB-L, recorded);
   DS11: "Davil Lightfire dies." (mark `X`), 7366 in X..X+2, `gone` of every summon seen so far in X..X+7.
6. Quiet: a forbid `seen 10946` over X..X+70 with a `gps_probe` before X+70; `.quest status 5721` still "[INCOMPLETE]" (no quest
   fail); end with `.quest remove 5721` (not judged) so the next card's `[setup]` holds.

**ep-smokey** (One; `[setup]` `quests_rewarded = [6026]`, `quests_absent = [6041]`; trash: the building's hostiles from 6.4).
1. Setup: `.go creature 68930` (Smokey), accept 6041 (the compound 15736 in the bags); `.go xyz 2801.1 -3759.4 126.2` (2 yd from
   mark 45697, inside its radius 4); premises: `seen 177668` and the structure 54271 alive (`.npc near` in GM), `.gm off`, 2 s.
2. Plant: `UseItemByName("Smokey's Special Compound")` with the mark in range, mark `P`. MD1: "Scourge Structure dies." in
   P..P+2, the quest log objective 1/8 at P+2, `.quest status 6041` "[INCOMPLETE]"; MD2: `seen 177672` in P..P+2 (both modes);
   MD4: `gone 177668` in P..P+2.
3. Away: walk out of the building 15 yd (the quest's warning; One is in god mode anyway); not judged.

**ep-caravan** (One; no quest; trash: none on the route at Didier's live spot, 6.4).
1. Setup: `.go creature 1383` (his live spot), `TargetByName('Guard Didier')` (a frame late, re-read); premises: alive, within
   15 yd, five `16232` within 20 yd; `.npc aiinfo` (W2); `.npc info` (npc flags).
2. Mule: `TargetByName('Caravan Mule')`, `.die` (FB-M, a GM shortcut standing for a mule lost on the road); "Caravan Mule dies."
3. Fight: `TargetByName('Guard Didier')`, `.damage 1` (starts the fight, GM); DC4: blows of Guard Didier and of a Caravan Mule on
   One in the combat log within 3 s.
4. Home: `.gm on` (the group drops One and goes home), mark `E` when Didier's wire moves stop; DC3: Didier's say 12118 in
   E..E+10; `.npc info` gossip flag set.
5. Gone: `.gm off`, 2 s; DC3: `gone 16226` and 4 `gone 16232` in E+88..E+95.
6. Respawn: `.gm on`, `.respawn` (GM), 3 s; DC1: `.npc aiinfo` on Didier (the react state passive where the reply prints it,
   else the class only).
7. Death: `TargetByName('Guard Didier')`, `.die` (mark `G`); DC6: "Guard Didier dies."; `.gm off` 2 s; `gone 16232` x5 in G..G+3.
8. Cleanup: `.gm on`, `.respawn` (not judged).

**ep-eris-sight** (One; no quest; trash: none, open check 6.4).
1. Setup: `.go creature 1173086`, `TargetByName('Eris Havenfire')` in GM (a GM sees her); `.npc aiinfo` (W2); `.npc info`
   ("npcFlags: 3."); `ClearTarget()`.
2. Sight: `.gm off`, mark `S`; ER1: `gone 14494` in S..S+3; at S+4 `TargetByName('Eris Havenfire')` leaves no target
   (`UnitExists('target')` false). End with `.gm on`.

**ep-eris (parked: DECISIONS 1)** (a Priest; `[setup]` `quests_rewarded = [7621]`, `quests_absent = [7622]`; the Priest needs
the detection of type 4, open check 6.6). Setup at Eris; Accept 7622 (mark `A`): 8 `seen 14489` and `seen 179693` in A..A+2
(ER2); Waves: `seen 14484|14485` counts 12, 12, 12, 13, 16 at A+10, A+90, A+170, A+250, A+330 (ER3); the Priest heals and shields
peasants, defends without a swing, never leaves; Saved: `.quest status 7622` "[COMPLETE]" and 9728 by A+420 (ER10), or "[FAILED]"
with 9648/9649 (ER9); Turn-in at Eris.

## 6. Open checks (the lab, read-only)

1. The world log at start: "[mod-zone-eastern-plaguelands] Eastern Plaguelands's scripts registered from the module" on i1 / i2 /
   w2; on i3 / w1 the "Script not found" lines of the eight names (W1).
2. Pages: expected 0 rows for 8437 and 10935; `gossip_menu` 7167 present; the log's "are using non-existing text_id" for 7167.
   ```sql
   SELECT `ID` FROM `npc_text` WHERE `ID` IN (8437, 10935);
   SELECT `entry`, `text_id` FROM `gossip_menu` WHERE `entry` IN (7165, 7167, 7168, 5857, 5862);
   ```
3. Eris's aura: no row expected.
   ```sql
   SELECT * FROM `creature_template_addon` WHERE `entry` = 14494;
   SELECT * FROM `creature_addon` WHERE `guid` = 1173086;
   ```
4. The spots' hostiles (for each card's `trash`): every creature within 45 yd of (1446.8, -3694.27), (2803.1, -3759.5), (3324.4,
   -2994.7) and Didier's spawn (2305.3, -5286.1), with its faction.
   ```sql
   SELECT c.`guid`, c.`id`, t.`name`, t.`faction`, ROUND(SQRT(POW(c.`position_x` - 1446.8, 2) + POW(c.`position_y` + 3694.27, 2)), 1) AS d
   FROM `creature` c JOIN `creature_template` t ON t.`entry` = c.`id`
   WHERE c.`map` = 0 AND POW(c.`position_x` - 1446.8, 2) + POW(c.`position_y` + 3694.27, 2) < 2025 ORDER BY d;
   ```
   (the same for the other three points).
5. The caravan group: expected leader 1383, members 1383 and 160009-160013, `flags` 79.
   ```sql
   SELECT * FROM `creature_groups` WHERE `leader_guid` = 1383;
   ```
6. How a Priest sees Eris (for ep-eris): spell 23204 (Place Scryer) summons GO 179708 and sends an event; its `event_scripts`
   rows and whatever grants 23199.
   ```sql
   SELECT `effectMiscValue1`, `effectMiscValue2`, `effectMiscValue3` FROM `spell_template` WHERE `entry` = 23204;
   SELECT * FROM `event_scripts` WHERE `id` IN (SELECT `effectMiscValue3` FROM `spell_template` WHERE `entry` = 23204);
   ```
7. The caravan's cycle: the point count, the waits and the end scripts.
   ```sql
   SELECT COUNT(*), SUM(`waittime`) FROM `creature_movement_template` WHERE `entry` = 16226;
   SELECT `id`, `command`, `datalong`, `delay` FROM `creature_movement_scripts` WHERE `id` BETWEEN 1622601 AND 1622653;
   ```
8. The shared condition: expected `type` 62, `flags` 3.
   ```sql
   SELECT `condition_entry`, `type`, `value1`, `value2`, `flags` FROM `conditions` WHERE `condition_entry` = 230121;
   ```
9. The block: no row with an id in 5500701-5500799 in `generic_scripts`, `conditions`, `gossip_menu`, `gossip_menu_option`,
   `npc_text`, `broadcast_text`, `creature_spells`, `scripted_event_id`/map events.
10. The quest scripts: no rows expected.
    ```sql
    SELECT `id` FROM `quest_start_scripts` WHERE `id` IN (7622, 5721, 6041, 9165);
    SELECT `id` FROM `quest_end_scripts` WHERE `id` IN (7622, 5721, 6041, 9165);
    SELECT `entry`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (7622, 5721, 6041, 9165);
    ```
11. The Bloodletter 10954 has npc flags 2 (a quest giver flag on a hostile summon): any quest relation? None expected.
    ```sql
    SELECT * FROM `creature_questrelation` WHERE `id` = 10954;
    ```
12. The spells by reading: 23196 aura 18 misc 4 (invisibility type 4), 23199 aura 19 misc 4, 19250 effect 0 dummy target 38
    with focus 983, effect 1 summon object 177672 (read from `sql/base/tw_world_spell_template.sql`; 230 confirms on the world).

## 7. Notes for the first runs, lab questions

1. ep-darrowshire takes about 14 min, alone at the square per world. If Marduk never comes (item 2: Captain Redpath left out of
   combat), the verdict names item 2 and the run is repeated once; two stalls in a row move the fix of item 2 ahead (DECISIONS 3).
2. `.go creature 1383` puts One at Didier's live spot; if Didier is mid-route in a fight, wait it out before Mule.
3. Does `.respawn` bring back a despawned group leader and his members at once? If not, the Cleanup leaves the caravan away for
   4 h on that world: tell the reviewer; the next ep-caravan run waits.
4. Does `.npc aiinfo` print the react state? If yes, DC1 reads "passive"; if not, DC1 reads the class only.
5. On rows, ep-darrowshire's steps after Use run on their clocks with nothing to read: about 10 min of "nelze posoudit". A run
   that stops at the first absent anchor is acceptable if trt supports it.
6. Pamela despawns for 25 s at the walk's end (item 7): the turn-in waits for her `seen`.
7. The texts are benilla's: record the actual lines of the first green run in the card's notes.

## 8. Coverage check (Opus, 2026-11-15)

Independent inventory of the module (8 names, 4 hooks besides the AIs: a quest accept, a gossip hello, a GO dummy, the AIs'
summon and death callbacks; 2016 + 22 lines of C++, the README and the conf) against the world rows on fork/1181dev d227e529f.

### 8.1 Every row to its card

Read by a card: W2 (all); ER1 (ep-eris-sight); DS1, DS3, DS6 (ep-darrowshire, ep-darrowshire-lost); DS4, DS7, DS9, DS10, DS12,
DS13, DS15, DS16, DS19, DS20, DS21 (ep-darrowshire); DS11 (ep-darrowshire-lost); MD1, MD2, MD4 (ep-smokey); DC1, DC3, DC4, DC6
(ep-caravan).

No card: M: W1 (log read, 6.1). E: ER16, DS5, DS8, DS14, DS17, DS18, DS22, MD3, MD5, MD6, DC8, DC9, Q1, Q2, H1. U: W3,
ER2-ER15 (ep-eris parked), DS2, MD7, DC2, DC5, DC7, DM1-DM5.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/ep-module`); none changes what a card judges. Items 1, 2 and 9
change behaviour and need a decision before any change (the C++ is the reference until proven wrong).

1. **Medium.** Disciples and Militia never come (DS8, DS22). `ep:1326-1341`: the Disciples' timer is armed at step 2
   (`ep:1474`, 6 s), fires while `PhaseStep <= 2` holds, is zeroed and never re-armed; `ep:1354-1403`: the Militia's timer is
   armed at step 4 (`ep:1520`), fires while `PhaseStep <= 4`, is zeroed. The battle lacks two waves and the Militia's eight
   lines are never said. Fix: keep the timer running while the step is not reached (`MobTimer[i] = 1000` instead of 0), or arm
   each at its step.
2. **Medium.** The stall (DS17). Davil, Horgus and Captain Redpath are TIMED_OR_DEAD 120 s summons whose timer runs out of combat
   (`TemporarySummon.cpp:124-146`); a timed unsummon is no death, so neither fail branch (`ep:1220-1241`) runs: step 2 breaks on a
   missing Davil forever (`ep:1482-1484`), step 2 waits forever for a Horgus who left (`PhaseTimer` 0, `ep:1488`), step 4 finds
   neither Marduk nor Redpath and re-enters every tick (`ep:1524-1557`). The trigger then stands its 3600 s and its init check
   (`ep:1259-1268`) removes every new trigger within 100 yd: the battle is blocked on that world for up to an hour, and the
   one-charge bundle is spent. Fix: summon the three as TEMPSUMMON_DEAD_DESPAWN (or MANUAL), or treat a missing guid as the fail.
3. **Low.** Eris's `DebutEvent` (`ep:436-464`) has no guard against a second accept (another Priest during a running event: 8
   more archers, the waves restarted) and does not clear `DeathPostGUIDs`. Fix: return when `BeginQuete` is set; clear the list.
4. **Trivial.** `ep:385-411`: the "15 dead" test sits outside the peasant branch (runs for any summon's death; harmless).
5. **Trivial.** `ep:395`: 14 Death Posts for 15 deaths (the 15th fails at once; by design).
6. **Low.** `npc_eris_havenfire_peasantAI::Reset` (`ep:673-688`) reads its X/Y/Z before they are set (undefined values,
   overwritten at once). Fix: initialise them in the constructor.
7. **Low.** Joseph's end despawns the static Pamela (`ep:1715-1725`): the quest ender is away 25 s and another player's dialog
   with her is cut. Fix: none needed (vanilla shape); note.
8. **Low.** Joseph's `SEND_GOSSIP_MENU(10935)` (`ep:1739`) names a page with no `npc_text`: the client gets the core's fallback.
   Fix: an `npc_text` 10935 with the real text, or a page that exists.
9. **Low.** Didier is not passive after a server start: his constructor and `Reset` (`ep:1800`) set nothing, only
   `JustRespawned` (`ep:1802-1807`, called at a respawn only, `Creature.cpp:932`) and a plain return home do. Until his first
   respawn the caravan attacks what it sees. Fix: set REACT_PASSIVE in the constructor (as the mule does, `ep:1909-1912`).
10. **Low.** Demetria (unreachable): `guidScarletTrooper[9]` never zeroed (`ep:803`, despawn at `ep:847` reads garbage on a
    death before the ring), her raise takes any dead 12352 within 40 yd, and her `UpdateAI` override skips spell list 123390.
    Fix: zero the array; only if she is ever spawned (DECISIONS 5).
11. **Trivial.** The mark is despawned even with no structure within 8 yd (`ep:1770`).
12. **Doc.** The header (`ep:17-27`) lists quests 5211/5742 and scripts that are not here; constants 23107, 23119 and 23199 are
    unused.

No dangling pointer (timers keep guids; lambdas use the attacker within one call). No escort, so no `ResetEscort` and no lost
check to compare with `ScriptedEscortAI` (core batch 2, 95b2bf9c4).

**Rows defects:**
- **R1 (high).** No rows for the module: 7622, 5721 and 6041 can never be completed on a rows world; Eris is visible; the caravan
  is not passive and has no mule stop.
- **R2 (low).** `gossip_menu` 7167 points at `npc_text` 8437, which does not exist: the core drops the menu on both modes (D10).
  Fix in R1: a page 5500702 equal to the core's fallback, and 7167 pointed at it (DECISIONS 4).
- **R3 (low, latent).** The peasants' EventAI 1448401/1448501 cast Death's Door at every spawn; the C++ casts it 1 time in 11
  per arrow (D8). R1 replaces them.

**R1, the rows package `ep-rows`.** The free block is **5500701-5500799**, the block for Eastern Plaguelands:
- no `55007xx` id in `sql`, `modules` or `src` on fork/1181dev d227e529f (git grep);
- every id is far below 16777215;
- no SHEET on fork/tc/cards-new-way claims a `55007xx` id (Tanaris 5500001-5500099, Alah'thalas 5500101-5500199, Duskwood
  5500201-5500299, Hinterlands 5500301-5500399, Felwood 5500401-5500499; Darkshore and The Barrens take 5500501-5500599 and
  5500601-5500699).

The quest scripts go under the quest's own id (`ScriptMgr.cpp:3754-3777` logs an ERROR otherwise): `quest_start_scripts` **7622**
only (free in both tables, 6.10); 5721 starts from the bundle's existing `spell_scripts` 18987, 6041 from the compound.

What R1 writes (one dated update after 20261118130000, a `sql/d6`-style as_rows/restore pair and an undo):
1. **Eris** (7622): `creature_template_addon` 14494 with aura 23196 (equal on both: the C++ casts it too); `ai_name` 'EventAI'
   for 14494, 14484, 14485 (14484/14485 already); `quest_template.StartScript` 7622 and `quest_start_scripts` 7622: first step
   ends when condition 230121 holds, then START_MAP_EVENT **5500790** (Eris the source) with the fail condition "15 peasants
   dead" and the success "50 saved" (map event data counters, conditions **5500792-5500795**); generic scripts **5500701-5500739**:
   the 8 archers rooted and not selectable at spots 5-12, the light 179693, the five waves (12, 12, 12, 13, 16; 1-4 Plagued each)
   at 10 s then every 80 s with a spawn line, the footsoldiers from 100 s every 10-14 s, the blessing at 95 s then every 75-90 s,
   the end (7622 explored for the starter, 9728, everything despawned) and the fail (7622 failed, 9648 or 9649, everything
   despawned, Eris despawned for 900 s); the peasants' EventAI rows replaced: two MOVE_POINT legs, at the end SET_MAP_EVENT_DATA
   +1 and despawn, at death a Death Post (14 at most) and +1; the archers' spell list **5500701** on 14489 (Shoot 23073 at a
   random friendly peasant: the target type is a wip check, the C++ never shoots the player); The Cleaner (ER12, ER13) only if the
   core gives a "another player moved" event (wip check; else an accepted U).
2. **The battle** (5721): `ai_name` 'EventAI' for 14495 with timers and generic scripts **5500740-5500769** copying the five steps
   and the waves (as fixed by DECISIONS 3), EVENT_T_SUMMONED_JUST_DIED (25) on the trigger for Horgus, Davil, Captain Redpath and
   Redpath the Corrupted, the lines by the nearest Defender, the summons TIMED_OR_DEAD 120 s; map event **5500791** for the one
   battle at a time (DS2).
3. **Joseph**: `ai_name` 'EventAI' for 10936, `gossip_menu_id` 5500701 with a page **`npc_text` 5500701** equal to the core's
   fallback (all 8 slots on a new `broadcast_text` **5500703** "Greetings $N" at probability 0; no such broadcast exists in the
   base), `gossip_scripts` **5500770-5500775**: 5721 explored when incomplete (condition), the beg emote, the walk in 30 s (three
   MOVE_POINTs, Pamela by buddy entry 10926 for her lines and her move), the dialog with its waits, the despawns (Joseph 6 s,
   Pamela 4 s).
4. **The marks** (6041): DECISIONS 2 (default: a core change on the A22 path, no rows; the bridge: an EventAI on 12247 gated on
   230121, generic scripts **5500776-5500779**).
5. **The caravan**: `ai_name` 'EventAI' for 16226 and 16232: passive at spawn and at a respawn; EVENT_T_DAMAGE_TAKEN (37) turns
   the group aggressive against the attacker; EVENT_T_GROUP_MEMBER_DIED (32) sets a phase; EVENT_T_REACHED_HOME (21) in that phase:
   move idle, 12118, the cry, gossip menu 7168 and flag, Mark of Didier removed, the group and Didier despawned in 90 s;
   EVENT_T_DEATH: the living members despawned. Generic scripts **5500780-5500789**.
6. **R2**: `npc_text` **5500702** (the fallback page) and `gossip_menu` 7167 pointed at it (DECISIONS 4).
7. Free in the block for later: 5500796-5500799.

Every gossip menu R1 writes has a page that exists (5500701, 5500702); `scripts/rows_lint.py` checks it.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | DS3-DS16 on no yell, no `seen` (rows today, or a stall); DS19 on "[INCOMPLETE]" after the click; MD1 on no "dies", MD4 on no `gone`; DC3 on no 12118; DC6 on mules that stay; ER1 on no `gone 14494` |
| 2. GM-set vs played | played: the accepts, the bundle, the compound, the fights with Horgus and Redpath the Corrupted, Joseph's gossip, the turn-in; GM-set: the hops, god mode, the `.die` of Davil (FB-L), of a mule (FB-M) and of Didier, `.damage 1` on Didier, `.gm on` for the caravan's return, the `.aoedamage` FALLBACKs |
| 3. places a player cannot reach | none: the square, the building and Light's Hope are open; Eris's hill is open ground |
| 4. which world | `.npc aiinfo` (W2) on Didier, Eris, Joseph; in the battle cards the first yell and the startup line |
| 5. shortcut kills | Davil (ep-darrowshire-lost), a mule and Didier (ep-caravan) by `.die`, named; Horgus and the Corrupted die to One unless their FALLBACK fires (count recorded) |
| 6. anchored windows | `U`, `D`, `H`, `K`, `R`, `M`, `C`, `J`, `E`, `P`, `G`, `S`, each set by an act or a line inside its step; clock `until`s where the rows stay silent |
| 7. scaled | none: the battle's 9-11 min are played whole |
| 8. what the card does not see | the gossip pages (benilla), the beg and cry emotes, the bundle's look; the E and U rows (section 3); items 1-12 |
| 9. console errors | `forbid_err` from Setup; on rows the "Script not found" lines belong to the start, before the run |
| 10. staleness | `depends` = `core:modules/mod-zone-eastern-plaguelands/`, `rows:<stamp of ep-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop each; the quest by `[setup]`; the trash clear only where 6.4 finds hostiles |
| 12. the lead's faction | One: no race gate on 5721, 6041, 9165; neutral NPCs (4.1); 7622 needs a Priest (DECISIONS 1) |

## DECISIONS (for the reviewer; the default first)

1. A Priest for 7622 (ER2-ER15, ep-eris).
   - Default: no new seat now; ER2-ER14 stay U and ep-eris is parked. R1 still writes the event's rows, proven later.
   - Alternative: a level 60 Alliance Priest lab character with 7621 rewarded and the type 4 detection (6.6); then ep-eris runs.
2. The compound's dummy on rows (D4, R1 item 4).
   - Default: a small core change on the A22 path: a dummy effect on a gameobject with no script handler starts the spell's DB
     script (or a `spell_scripts` row on a GO target), so R1 writes the credit, the kill and the mark's despawn exactly.
   - Alternative: the bridge: an EventAI timer on 12247 (gated on 230121) that finds the trap 177672 within 8 yd and gives the
     credit to the nearest player with 6041 incomplete, kills itself and despawns the mark; differs in who gets the credit and by a
     1.25-1.35 s tick (recorded as a D).
3. Disciples, Militia and the stall (items 1 and 2, D11, D12).
   - Default: fix both in the module (`fix/ep-module`) and copy the fixed behaviour into R1; the cards then also see the Disciples
     and Militia (two rows added to ep-darrowshire).
   - Alternative: keep the C++ as the reference: R1 copies the dead timers and the stall; the defects stay notes.
4. Didier's end menu 7167 (R2, D10).
   - Default: R1 adds the fallback page 5500702 and points 7167 at it (the menu loads; equal on both modes).
   - Alternative: leave it; the menu stays dropped on both modes (equal, a log line per start).
5. Demetria (DM1-DM5).
   - Default: leave her unspawned; U rows; item 10 a note.
   - Alternative: spawn her (as in vanilla, a patrol between Tyr's Hand and Corin's Crossing) and write her rows; a new card.
6. The caravan's route and 9165 (DC2, DC7).
   - Default: U; no watch card for a whole cycle (its rows are equal on both modes).
   - Alternative: a long watch card from Light's Hope to the end point, with the 9165 accept and turn-in.
7. Didier after a server start (item 9, D15).
   - Default: fix the module (passive in the constructor); R1 sets passive at spawn.
   - Alternative: keep; R1 copies the boot behaviour (passive only from the first respawn).
8. The lead faction.
   - Default: **One** for every runnable card.
   - Alternative: Pali (the other Alliance lead), the same plan; Orko would do as well (no gate), but neutral content uses One.

## Counts

65 mechanic rows: M 25, E 15, U 25. 24 of the 25 M are read by a card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (25) | W1, W2, ER1, DS1, DS3, DS4, DS6, DS7, DS9, DS10, DS11, DS12, DS13, DS15, DS16, DS19, DS20, DS21, MD1, MD2, MD4, DC1, DC3, DC4, DC6 |
| E (15) | ER16, DS5, DS8, DS14, DS17, DS18, DS22, MD3, MD5, MD6, DC8, DC9, Q1, Q2, H1 |
| U (25) | W3, ER2-ER15 (14), DS2, MD7, DC2, DC5, DC7, DM1-DM5 (5) |

D: 15:

| Class | Count | D |
|---|---|---|
| rows wrong | 8 | D1, D2, D3, D4, D5, D6, D7, D8 |
| module wrong | 3 | D11, D12, D15 |
| open | 2 | D9, D14 |
| accepted | 0 | |
| equal on both | 2 | D10, D13 |

Module defects: 12 items: medium 2 (items 1, 2), low 6 (items 3, 6, 7, 8, 9, 10), trivial 3 (items 4, 5, 11), doc 1 (item 12).
Rows defects: 3 (R1 high, R2 low, R3 low). Rows wip: **needed** (R1, one package `ep-rows`, ids 5500701-5500799, map events
5500790 and 5500791, quest start script 7622).

Old cards: none of the module's; the grep hits are Naxxramas cards parked at Light's Hope and number collisions (section 2).

Open checks: 12 (6.1-6.12).

New cards: 5, all led by One (Alliance), plus 1 parked for a Priest:

| Folder | Cards |
|---|---|
| `The-Battle-of-Darrowshire` | ep-darrowshire, ep-darrowshire-lost |
| `When-Smokey-Sings` | ep-smokey |
| `The-Caravan` | ep-caravan |
| `Eris-Havenfire` | ep-eris-sight, ep-eris (parked) |
