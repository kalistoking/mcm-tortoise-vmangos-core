# Felwood (map 1, zone 361): the audit sheet

Opus 5.5, 2026-11-15 (the coverage check of the zone module). Same structure as `test-cases/Westfall/SHEET.md`,
`test-cases/Wetlands/SHEET.md` and `test-cases/Loch-Modan/SHEET.md`; the escort model is Westfall's Daphne and Loch Modan's Miran
(an `npc_escortAI` started at a quest accept, read with `test-cases/Loch-Modan/REVIEW-cards.md`). the owner’s rule of
2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows
identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (RS3, AK9 ...) are cited
in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.11.

It covers the whole module `modules/mod-zone-felwood`: **eight registered names** (`fw:817-866`), all live; no struct of the file
is unregistered (the one dead piece is a helper method, item 5):
- `npcs_riverbreeze_and_silversky` (Arathandris Silversky 9528, Maybess Riverbreeze 9529): gossip hello and select
  (`fw:39-94`). The page depends on the player's team and on the reward of "Cleansing Felwood" (4101 Alliance / 4102 Horde); after
  the reward an option "Please make me a Cenarion Beacon" makes the druid cast 15120 on the player (the beacon item 11511).
- `npc_niby_the_almighty` (Niby 14469): an AI and a quest rewarded hook (`fw:96-208`). The reward of 7603 "Kroshius' Infernal Core"
  (a Warlock quest) starts a 54 s show: he walks to a spot, says two lines, summons El Pollo Grande 659 (a chicken, the joke), his
  imp Impsy 14470 laughs and mocks him, he answers, and walks home.
- `npc_cursed_ooze` 7086 and `npc_tainted_ooze` 7092 (`fw:209-289`): each casts a self spell 3 s into a fight and every 60 s after
  (13483 Wither Touch / 3335 Dark Sludge) and despawns when hit by its "Filling Empty Jar" (15698 / 15699).
- `npc_captured_arkonarin` (Captured Arko'narin 11016): an `npc_escortAI` (`fw:291-472`) and the accept hook of 5203 "Rescue From
  Jaedenar" (`fw:474-491`). She walks out of her cage in Shadow Hold, finds her chest, becomes Arko'narin 11018, fights three
  Jaedenar Legionnaires and, outside, the Spirit of Trey Lightforge 11141, and credits 5203 (an event quest).
- `npc_arei` (Arei 9598): an `npc_escortAI` (`fw:493-668`) and the accept hook of 4261 "Ancient Spirit" (`fw:674-686`). Summoned by
  the Flute of the Ancients at her spell focus (base rows), she walks through Irontree Woods, is stopped by an Irontree Stomper and
  two Wanderers, then transforms, thanks the player and vanishes.
- `go_corrupted_plant` (29 corrupted plant entries): a GO AI and a quest rewarded hook (`fw:688-778`): the reward of a plant quest
  replaces the corrupted plant with its cleansed twin for up to 25 minutes.
- `at_irontree_wood` (area trigger 3587, `fw:785-815`): a Hunter with 7632 "The Ancient Leaf" complete summons the three ancients
  Vartrus 14524, Stoma 14525 and Hastat 14526 for 10 minutes.

With them, the base data those hooks lean on: the templates and spawns, 23 `script_texts`, two `script_waypoint` paths (9598 points
0-36, 11016 points 0-111), the npc_text pages 2842-2849, the flute's event 3839, the plant quests, and the escort base
`ScriptedEscortAI.cpp` (the 100 yd lost check, the group test, the fail, the end of the path).

**Count:** 86 mechanic rows: M 50, E 20, U 16 (49 M read by a new card; W1 is a log read for the lab). **Cards: 8** new (`fw-`
prefix, none exist): fw-beacon, fw-beacon-horde, fw-niby, fw-oozes, fw-plant, fw-arkonarin, fw-arkonarin-lost, fw-arei. No old card
covers the module. **Rows today** (fork/1181dev **9f0bc8ce2**, the base world and every dated update): the only module mechanic
with rows is the ooze despawn by the jar (the spell-hit census update `20261020143700_world.sql`, `creature_ai_events` 9026017 /
9026018, with `ai_name` 'EventAI' on 7086 / 7092). Nothing else names 9528, 9529, 14469, 11016, 11018, 9598, 7603, 5203, 4261,
3587 or the plant quests in `creature_ai_events`, any script table, `gossip_menu`, `areatrigger_generic_script`, `sql/d6` or
`sql/wip_updates`. On a rows world: the druids show the core's default page and **no beacon** (so no shard, no salve, no plant
quest, D2), Niby's show never plays, the oozes never cast, **5203 can never be completed** (an event quest,
`SpecialFlags` 2) so its chain 5204 / 5385 is closed, Arei stands still (4261 completes anyway, D7), no plant is cleansed, and the
area trigger does nothing. **A rows wip package is needed** (R1, section 8.2; free ids **5500401-5500499**; quest start scripts
5203 and 4261, quest end scripts 7603 and the 29 plant quests). **D: 13** (module wrong 1, rows wrong 8, open 1, accepted 0, equal
on both 3). **Module defects: 11 items** (medium 1, low 2, trivial 7, doc 1). **Rows defects: 2** (R1 high: the module has almost no
rows; R2 low: the end script of 4443 respawns an object on another map). **Lead faction (4.1):** One (Alliance or neutral content)
on seven cards; **Orko** alone on fw-beacon-horde (4102 is Horde only).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-felwood/` on fork/1181dev **9f0bc8ce2**, read by `git show`. This worktree is tc/fw-sheet off fork
  tc/cards-new-way bcead71cf. `src/game/AI/ScriptedEscortAI.cpp` is the same at **95b2bf9c4** (core batch 2, the `IsCurrentQuest`
  group test) and at 9f0bc8ce2 (no diff); every `esc:` line is that file.
- **Rows** = `sql/base/tw_world_*.sql` and every `sql/database_updates/world/*.sql` on fork/1181dev 9f0bc8ce2, read as files with
  a read-only parser (base, then each dated update in order). `sql/d6` and `sql/wip_updates` hold nothing for Felwood.

Citation keys:

| Key | File |
|---|---|
| `fw:` | `modules/mod-zone-felwood/src/felwood.cpp` (868 lines) |
| `ldr:` | `modules/mod-zone-felwood/src/mod_zone_felwood_loader.cpp` (22 lines; `ldr:15` the Enable read, `ldr:17` the disabled line, `ldr:20-21` AddSC and the registered line) |
| `rd:` | `modules/mod-zone-felwood/README.md` (17 lines) |
| `esc:` | `src/game/AI/ScriptedEscortAI.cpp` at 95b2bf9c4 |
| `pl:` | `src/game/Objects/Player.cpp` (`IsCurrentQuest` `pl:14615`, `CanRewardQuest` `pl:14822`, `AddQuest` `pl:14949`, the accept scripts `pl:15005-15017`, `RewardQuest` `pl:15211` and its hook and end script `pl:15320-15335`, `AreaExploredOrEventHappens` `pl:15969`, `GroupEventHappens` `pl:15994`, `GroupEventFailHappens` `pl:16011`) |
| `cai:` | `src/game/AI/CreatureAI.cpp` (`DoCastSpellIfCan` `cai:128-131`: a null target is `CAST_FAIL_OTHER`) |
| `mh:` | `src/game/Handlers/MiscHandler.cpp` (the area trigger: the C++ hook `mh:801`, the rows `mh:804`) |
| `sm:` | `src/game/ScriptMgr.cpp` (`areatrigger_generic_script` `sm:4026-4089`) |
| `cmd:4276` | `src/game/Commands.cpp`, `.quest status` ("Quest ID: N - [COMPLETE]") |
| `go:1278` | `src/game/Objects/GameObject.cpp:1278-1284` (a GM is sent unspawned objects) |
| `w0510:` | `sql/database_updates/world/20260510092659_world.sql` (creature_template) |
| `w0507:` | `sql/database_updates/world/20260507165648_world.sql` (quest_template, the INSERT at `:866`) |
| `qr:` | `sql/database_updates/world/20260507184157_world.sql` (quest relations: givers `qr:6160`, enders `qr:13`) |
| `u1020:` | `sql/database_updates/world/20261020143700_world.sql` (the spell-hit census: `ai_name` `:33`, events `:60-61`, scripts `:126-127`) |
| `cre:60` / `gob:57` | base `creature.sql` / `gameobject.sql` (one INSERT each) |
| `st:52` | base `script_texts.sql` (one INSERT; no update touches the 23 texts) |
| `swp` | base `script_waypoint.sql` (9598 points 0-36; 11016 points 0-111) |
| `es:58` / `qes:58` | base `event_scripts.sql` / `quest_end_scripts.sql` |
| `gm:41` / `nt:54` / `bt:49` | base `gossip_menu.sql` / `npc_text.sql` / `broadcast_text.sql` |
| `at:47` / `sat:39` | base `areatrigger_template.sql` / `scripted_areatrigger.sql` |

## 1. Inventory

### 1.1 Units, objects, texts, quests (map 1)

| Subject | Entry | Spawn | Template | Notes |
|---|---|---|---|---|
| Arathandris Silversky | 9528 | guid 39091 (3804.74, -1471.87, 210.386), 300 s, still (`cre:60`) | `w0510:8240`: faction 35, npc flags 3 (gossip, quest giver), `gossip_menu_id` 0, `ai_name` '', script `npcs_riverbreeze_and_silversky` | night elf druid, Emerald Sanctuary; gives and ends 4101 (`qr:6160`, `qr:13`) |
| Maybess Riverbreeze | 9529 | guid 39092 (3946.78, -1046.39, 246.118), 300 s, wanders 8 yd | `w0510:8241`: the same | tauren druid; gives and ends 4102 |
| Niby the Almighty | 14469 | guid 39106 (5413.9, -737.721, 344.624), 300 s | `w0510:10172`: faction 35, npc flags 3, `ai_name` '', script `npc_niby_the_almighty` | ends 7603 |
| Impsy | 14470 | guid 39105 (5407.59, -736.618, 344.249), 300 s | faction 35, npc flags 2, no script | gives 7602 and 7603, ends 7602 |
| El Pollo Grande | 659 | none (spell 23056, effect 41, duration index 3) | level 50, faction 16 (hostile), no script | Niby's summon |
| Cursed Ooze | 7086 | 24 spawns (e.g. 39300 at 4415.64, -726.783) | `w0510:7225`: level 49-50, faction 14, script `npc_cursed_ooze`; `ai_name` 'EventAI' since `u1020:33` | |
| Tainted Ooze | 7092 | 34 spawns (e.g. 39426 at 4984.95, -657.641) | `w0510:7230`: level 51-52, faction 14, script `npc_tainted_ooze`; 'EventAI' since `u1020:33` | |
| Captured Arko'narin | 11016 | guid 40428 (5007.17, -440.187, 319.142) o 3.7001, 300 s (`cre:60`) | `w0510:8828`: level 48, faction 250, npc flags 3, unit flags 768, `ai_name` '', script `npc_captured_arkonarin` | gives 5203 (`qr:6160`) |
| Arko'narin | 11018 | none (the `UpdateEntry` of point 40) | faction 250, npc flags 2, equipment 11018, no script | |
| Jaedenar Legionnaire | 9862 | 8 spawns (e.g. 39682 at 5182.75, -577.787) | level 55, faction 1434, 'EventAI' | the ambush of point 41 |
| Spirit of Trey Lightforge | 11141 | none | level 53, faction 90, 'EventAI', spell list 111410 | the summon of point 105 |
| Jessir Moonbow | 11019 | Talonbranch Glade | faction 35 | ends 5203 (`qr:13`), gives 5204 |
| Arei | 9598 | **none**: event 3839 summons her at (5998.7, -1208, 377.75) o 0.36 for 3000000 ms (`es:58`, command 10) | `w0510:8276`: level 56, faction 124, npc flags 2, walk 1.23, spell list 95980, `ai_name` '', script `npc_arei` | gives 4261 (`qr:6160`); Kayneth Stillwind 3848 ends it (`qr:13`) |
| Arei Spell Focus | GO 165760 | guid 99880 (5968.89, -1212.05, 379.832), 180 s (`gob:57`) | type 8, focus 523 | spell 15033 (item 11445 Flute of the Ancients, the reward of 4442 "Purified!") needs it and sends event 3839 |
| Irontree Stomper / Wanderer | 7139 / 7138 | spawns in Irontree Woods (6300-6440, -1150..-1320) | level 52-53, faction 91; 7139 'EventAI', 7138 '' | the stop of point 36 summons one 7139 and two 7138 |
| Toxic Horror | 7132 | spawns on Arei's way (e.g. 39438 at 6115.07, -1181.11) | level 53-54, faction 16, 'EventAI', list 71320 | Arei's aggro line |
| Arko'niran's Chest | GO 176225 | guid 48860 (5111.2, -534.145, 296.677), 180 s | type 10, faction 14 | used by her at point 38 |
| Arko'narin's cage | GO 176306 | guid 48840 (5007.41, -440.546, 318.9), 180 s | type 10, flags 2 | used by her at the accept |
| Corrupted plants | 29 entries, type 2, flags 4, script `go_corrupted_plant`, 7200 s | e.g. Corrupted Songflower 164886, guid 48943 (3766.65, -1400, 203.65) | quest giver and ender of its own quest (`gameobject_questrelation` = `involvedrelation`) | the cleansed twins (type 10, lock 43, event in data2) are never spawned |
| Vartrus / Stoma / Hastat the Ancient | 14524 / 14525 / 14526 | none | faction 35; 14524 gives 7633, ends 7632 / 7633 | the area trigger's summons |
| Area trigger 3587 | | (6221.89, -1153, 383.272) r 5 (`at:47`) | `sat:39`: `at_irontree_wood` | no `areatrigger_generic_script` |

Texts (`st:52`, all `script_texts`; benilla shows them, wording unverified on the client):
- Niby: -1000566 "Stand back! Stand clear! The infernal will need to be given a wide berth!", -1000567 "BOW DOWN TO THE ALMIGHTY!
  BOW DOWN BEFORE MY INFERNAL DESTRO... chicken?", -1000570 "Silence, servant! Vengeance will be mine! Death to Stormwind! Death by
  chicken!"; Impsy: -1000568 emote "%s rolls on the floor laughing.", -1000569 "Niby, you're an idiot."
- Arko'narin: -1001148 "I am ready, $N. Let's find my equipment and get out of here. ..." (start), -1001149 (the candles, first
  stop), -1001150 "There! Over there!", -1001151 "You will not stop me from escaping here, $N!" (aggro, 25 %), -1001152
  "All I need now is a golden lasso." (point 40), -1001153 "DIE DEMON DOGS!" (point 41), -1001154 "Ah! Fresh air at last! ...", -1001156 "What was that?! Trey?
  TREY?", -1001157 "You kept me in the cell for too long, monster!", -1001158 "No! My friend... what's happened? This is all my
  fault..."; Trey: -1001155 yell "BETRAYER!".
- Arei: -1001159 "Please, help me to get through this cursed forest, $r." (start), -1001160 (Irontree aggro), -1001161 (Toxic Horror
  aggro), -1001162 "I sense the taint of corruption upon this $N. Help me detroy it." (said to the Stomper), -1001163 "That I must
  fight against my own kind deeply saddens me.", -1001164 "I can sense it now, $N. Ashenvale lies down this path.", -1001165 "I
  feel... something strange...", -1001166 "$N my form has now changed! ...", -1001167 "Thank you, $N. Now my spirit will finally be
  at peace."

Quests (`w0507:866`):

| Quest | Gate | Giver / ender | Objective | Scripts |
|---|---|---|---|---|
| 4101 Cleansing Felwood | races 589 (Alliance), exclusive group 4101 | 9528 / 9528 | 15 Blood Amber 11503 | none |
| 4102 Cleansing Felwood | races 434 (Horde) | 9529 / 9529 | the same | none |
| 7603 Kroshius' Infernal Core | class 256 (Warlock), after 7602 | Impsy 14470 / Niby 14469 | the core 18625 | none; `RewSpell` 1122 (Inferno, taught), `RewSpellCast` 1413 |
| 4512 / 4513 A Little Slime Goes a Long Way | races 589 | Laris Geardawdle 9616 | 6 + 6 filled jars (4512) | 4512 `CompleteScript` 4512 (Ironforge, not this module) |
| 5203 Rescue From Jaedenar | none (both teams), `SpecialFlags` 2 (event) | 11016 / 11019 | the escort | none; next 5204 |
| 4261 Ancient Spirit | races 589 | 9598 / 3848 | **none**: no objective count, `SpecialFlags` 0 | none |
| 7632 The Ancient Leaf | class 4 (Hunter) | (item 18703) / 14524 | the leaf | none; next 7633 |
| 29 plant quests | none, repeatable (`SpecialFlags` 1) | the plant / the plant | 2-4 Cenarion Plant Salve 11516 | only 4443 has an end script (`qes:58`, R2) |

The plant quests by kind (corrupted entry, quest, spawn guid): Night Dragon 164885/4119/48848, 173324/4447/48849,
174608/4448/48847, 174684/4462/48850; Songflower 164886/4113/48943, 171939/4401/48852, 171942/2523/48924, 174594/2878/48929,
174595/3363/48955, 174596/4114/48851, 174598/4118/48952, 174712/4464/48942, 174713/4465/48957; Whipper Root 164888/4117/48844,
173284/4443/48935, 174605/4444/48845, 174606/4445/48915, 174607/4446/48846, 174686/4461/48843; Windblossom 164887/4115/48928,
173327/1514/48856, 174599/998/48858, 174600/996/48854, 174601/4403/48857, 174602/4343/48914, 174603/4222/48855, 174604/4221/48951,
174708/4466/48853, 174709/4467/48936. The cleansed twins are the second entry of each pair at `fw:695-726` (e.g. 164886 -> 164882
Cleansed Songflower, event 4059).

### 1.2 The way in

All subjects stand on map 1 in Felwood, reached by `.go creature <guid>` / `.go object <guid>` from anywhere. Felwood is
contested; every NPC of the module is faction 35 (friendly to both teams) except the oozes and the summons (hostile). Shadow Hold
(Arko'narin's cage, 5007, -440, 319) is a cave under Jaedenar: her path goes down to the chest (5110, -532, 297) and up and out
to (4848.7, -397.6, 351.2), past Jaedenar's demons. Arei's way runs east from (6004, -1180, 376) to (6574.6, -1204.6, 443.2)
through Irontree Woods. A level 60 pulls a hostile from about 23 yd (lesson f): the cards hop to open ground and keep the escort's
path clear (lesson h).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:21` "[mod-zone-felwood] Felwood's scripts registered from the module" | none (not loaded) or `ldr:17` (Enable 0); "Script not found" lines for the eight names | the world log at start: a log read for the lab (6.1) | M | n/a | none |
| W2 | the AI class of the subject | the module classes (`npc_niby_the_almightyAI`, `npc_cursed_oozeAI`, `npc_tainted_oozeAI`, `npc_captured_arkonarinAI`, `npc_areiAI`; the EscortAI lines `esc:557-562`) | `NullCreatureAI` / `AggressorAI` today (`ai_name` ''; Niby `ReactorAI`: faction 35 is neutral to all, w1-20261115-183417), `CreatureEventAI` for the oozes (`u1020:33`) and after R1 | `.npc aiinfo` on the subject in each card's Setup (Arei after her summon), the reply waited for, the class recorded against the world | M | n/a | every NPC card |
| W3 | the module unloaded while running | units already spawned keep the C++ AI; hooks go at once | the rows from the next accept, respawn or reward | none: `module unload` is a console command | U | D11 | none |

### 1.4 The druids' gossip, "RS" (4101 / 4102)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RS1 | Silversky, 4101 not rewarded, an Alliance player: the quest list and page npc_text 2844 (broadcast 5208 "These once beautiful woods suffer under a terrible curse! ...") | `fw:55-56`, `fw:66-67`, `nt:54` | none: `gossip_menu_id` 0, the core's default page (R1) | Page: `GetGossipText()` starts "These once beautiful woods" (benilla, unverified); 4101 offered in the list | M | D1 | fw-beacon |
| RS2 | Silversky, a Horde player: page 2845 (5209 "\"Darnassae?\" The night elf druid looks at you expectantly ...") | `fw:64-65` | none (R1) | Horde page: `GetGossipText()` contains "Darnassae" | M | D1 | fw-beacon-horde |
| RS3 | Silversky, 4101 rewarded: page 2848 (5241 "There are plants in Felwood that may be saved ...") and the option "Please make me a Cenarion Beacon" | `fw:59-63` | none (R1) | After: `GetGossipText()` contains "There are plants in Felwood"; `GetGossipOptions()` holds "Please make me a Cenarion Beacon" | M | D1, D2 | fw-beacon |
| RS4 | Maybess, 4102 not rewarded, a Horde player: page 2842 (5208, the same text as 2844) | `fw:76-77` | none (R1) | Page (Orko): "These once beautiful woods" | M | D1 | fw-beacon-horde |
| RS5 | Maybess, an Alliance player: page 2843 (5206 "\"Taurahe?\" The tauren druid looks at you expectantly ...") | `fw:74-75` | none (R1) | Other page (One): contains "Taurahe" | M | D1 | fw-beacon |
| RS6 | Maybess, 4102 rewarded: page 2849 (5241) and the option | `fw:69-73` | none (R1) | After (Orko): "There are plants in Felwood" and the option | M | D1, D2 | fw-beacon-horde |
| RS7 | the option: the gossip closes and the druid casts 15120 Cenarion Beacon on the player (create item 11511, cast time index 4) | `fw:86-94` | none (R1) | Beacon: the frame closes; "You receive item: [Cenarion Beacon]" in s..s+6 and `GetItemCount(11511)` 1 | M | D2 | fw-beacon, fw-beacon-horde |
| RS8 | the option is never offered before the reward, and the other team's druid never offers it (her quest is not his) | `fw:59`, `fw:69` | the same after R1 (conditions) | Page: no option in `GetGossipOptions()`; Other page: none | M | D1 | fw-beacon |
| RS9 | the quest list on top of the page (PrepareQuestMenu) | `fw:54-55` | the core's own quest list (no menu) | Page: 4101 / 4102 in the list (`GetGossipAvailableQuests`) on both | E | = | none |

### 1.5 Niby's show, "NB" (7603)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| NB1 | the reward of 7603 starts the show and removes his quest giver flag | `fw:200-208`, `fw:134-139` | none: 7603 `CompleteScript` 0 (R1) | Reward (mark r): `.npc info` on Niby at r+1 "npcFlags: 1." (was 3: the quest giver flag 2 goes, the gossip flag 1 stays, `fw:144-149`; round 1 read 1 on both modes) | M | D3 | fw-niby |
| NB2 | about 0.6 s later he walks to (5407.19, -753.00, 350.82) | `fw:149-153` (step 0 only advances) | none (R1) | Reward: a wire move of 14469 in r..r+3 toward that point | M | D3 | fw-niby |
| NB3 | at r+6.8 he faces 1.2 and says -1000566 | `fw:154-158` | none (R1) | Show: -1000566 in r+5..r+10 (monster say) | M | D3 | fw-niby |
| NB4 | at r+9.8 he says -1000567 and casts 23056: El Pollo Grande 659 appears (60 s, hostile) | `fw:159-163` | none (R1) | Show: -1000567 in r+8..r+13 and wire `seen 659` in pg..pg+7 (pg at r+7.5) | M | D3 | fw-niby |
| NB5 | at r+11.8, Impsy within 20 yd (he is 16.4 yd from the spot): Impsy's emote -1000568 and say -1000569 | `fw:164-170` | none (R1) | Show: both lines by Impsy in r+10..r+16 | M | D3 | fw-niby |
| NB6 | at r+14.3 Niby says -1000570 | `fw:178-181` | none (R1) | Show: -1000570 in r+12..r+19 | M | D3 | fw-niby |
| NB7 | at r+54.3 he walks home and the quest giver flag is back | `fw:182-186` | none (R1) | Home: `.npc info` "npcFlags: 3." in r+56..r+62 and a wire move of 14469 back to his spawn | M | D3 | fw-niby |
| NB8 | without Impsy within 20 yd he skips -1000570 and is home at r+51.8 | `fw:171-176` | R1 the same (a condition) | none: Impsy is spawned 6 yd from Niby and does not move | U | = | none |
| NB9 | the hook answers "handled" for every quest he ends, so no `CompleteScript` of those runs (item 7) | `fw:200-208`, `pl:15320-15335` | no hook: the end script runs | none: he ends only 7603 (`qr:13`) | E | = | none |

### 1.6 The oozes, "OZ"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| OZ1 | a Cursed Ooze hit by 15698 (the Empty Cursed Ooze Jar 11914; allowed on a dead target) despawns | `fw:226-230` | `u1020:60` event 9026017 (SPELLHIT 15698) -> `u1020:126` DESPAWN 18 | Jar 1 (mark j1): wire `gone 7086` in j1..j1+10 (the jar's cast is 7 s, cast time index 32) | M | D5 | fw-oozes |
| OZ2 | a Tainted Ooze hit by 15699 (jar 11948) despawns | `fw:263-267` | `u1020:61` -> `u1020:127` | Jar 2: wire `gone 7092` in j2..j2+10 | M | D5 | fw-oozes |
| OZ3 | a Cursed Ooze in combat casts 13483 Wither Touch on itself 3 s in, then every 60 s | `fw:231-248` | none: spell list 0, no timer event (R1) | Fight 1 (mark g1, the `.gm off`: the ooze aggroes then, GM mode is on before): wire `spell 13483 by 7086 hit on 7086` in g1..g1+20 (the client prints no gain line for this aura, round 1) | M | D4 | fw-oozes |
| OZ4 | a Tainted Ooze casts 3335 Dark Sludge (an area aura, cast time index 6) 3 s in, then every 60 s | `fw:268-285` | none (R1) | Fight 2 (g2, the `.gm off`): "Tainted Ooze begins to cast Dark Sludge" or "afflicted by Dark Sludge" in g2..g2+20 | M | D4 | fw-oozes |
| OZ5 | the timer resets to 3 s at evade; no cast out of combat | `fw:244-247`, `fw:233-234` | R1 the same (in-combat timer) | none: reading | E | = | none |
| OZ6 | melee only otherwise | `fw:243` | `CreatureEventAI` melee | none: reading | E | = | none |

### 1.7 Arko'narin's escort, "AK" (5203)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AK1 | the accept starts the escort walking (no instant respawn), stands her up, removes IMMUNE_TO_NPC and uses the cage 176306 within 5 yd | `fw:474-491`, `esc:472-534` | none: no `StartScript` (R1) | Accept (mark acc): the escort's first wire move of 11016 in acc+1..acc+6 | M | D6 | fw-arkonarin, fw-arkonarin-lost |
| AK2 | her npc flags go to 0 | `esc:517` | none (R1) | Accept: `.npc info` at acc+1 "npcFlags: 0." | M | D6 | fw-arkonarin, fw-arkonarin-lost |
| AK3 | point 0 (4 s wait): -1001148 to the player | `fw:376-380`, `swp` | none (R1) | Accept: -1001148 in acc+1..acc+10 | M | D6 | fw-arkonarin, fw-arkonarin-lost |
| AK4 | point 14 (6 s): -1001149 | `fw:382-384` | none (R1) | Walk: -1001149, mark p14 | M | D6 | fw-arkonarin |
| AK5 | point 34 (5 s): -1001150 and she runs from here | `fw:385-388` | none (R1) | Walk: -1001150, mark p34 | M | D6 | fw-arkonarin |
| AK6 | point 38: she uses the chest 176225 within 5 yd and kneels | `fw:389-393` | none (R1) | none judged: a shot at p34+15 for eyes | U | D6 | fw-arkonarin (shot) |
| AK7 | point 39: she casts 18163 Strength of Arko'narin on herself | `fw:394-396` | none (R1) | Chest: "Captured Arko'narin begins to cast Strength of Arko'narin" or "gains Strength of Arko'narin" in p34+5..p34+40 | M | D6 | fw-arkonarin |
| AK8 | point 40: she faces the player, becomes Arko'narin 11018 (`UpdateEntry`), may fight, faction 250 again (her template's, so no change), IMMUNE_TO_NPC off, and says -1001152 (SAY_FOUND_EQUIPMENT; -1001151 is her 25 % aggro line, `fw:353-356`) | `fw:397-405` | none (R1) | Chest: -1001152 (mark p40); `UnitName` of the re-selected escort = "Arko'narin" at p40+1 | M | D6 | fw-arkonarin |
| AK9 | point 41: -1001153 (SAY_ESCAPE_DEMONS) and three Jaedenar Legionnaires 9862 at (5082-5086, -488..-490), each attacking her, timed-or-dead 2 min | `fw:406-411`, `fw:361-366` | none (R1) | Chest: three wire `seen 9862` in p40..p40+9; Ambush: -1001153 in p40..p40+9 (mark a); three "Jaedenar Legionnaire dies." in a..a+90; FALLBACK `.aoedamage` with its count recorded | M | D6 | fw-arkonarin |
| AK10 | point 43: she walks again | `fw:412-414` | none (R1) | none judged: the gait recorded | U | D6 | none |
| AK11 | point 104 (5 s): -1001154 outside | `fw:415-417` | none (R1) | Out: -1001154, mark p104 | M | D6 | fw-arkonarin |
| AK12 | point 105: the Spirit of Trey 11141 at (4844.839, -395.763, 350.603) yells -1001155 | `fw:418-420`, `fw:367-369` | none (R1) | Trey: wire `seen 11141` and the yell -1001155 in p104+3..p104+10 | M | D6 | fw-arkonarin |
| AK13 | point 106: -1001156; point 107 she attacks Trey and her aggro says -1001157 | `fw:421-427`, `fw:353-356` | none (R1) | Trey: -1001156 then -1001157 in p104+5..p104+16; "Spirit of Trey Lightforge dies." in p104+5..p104+90, FALLBACK `.aoedamage` | M | D6 | fw-arkonarin |
| AK14 | point 108 (5 s): she faces the player and says -1001158 | `fw:428-432` | none (R1) | End: -1001158, mark e | M | D6 | fw-arkonarin |
| AK15 | point 109: 5203 complete for the player and his group at reward distance; she runs | `fw:433-436`, `pl:15994` | **never**: nothing completes the event quest (R1) | End: `.quest status 5203` "[COMPLETE]" in e+1..e+10 | M | D6 | fw-arkonarin |
| AK16 | after point 111 the path ends: she disappears; back as Captured Arko'narin 11016 after her 300 s respawn | `esc:256-287`, `cre:60` | none (R1) | End: wire `gone 11018` in e+3..e+30 | M | D6 | fw-arkonarin |
| AK17 | the respawned unit is entry 11016 again with npc flags 3 | `esc:182-197`, `Creature` respawn | the same | none: a 300 s wait (open check 7.5) | U | = | none |
| AK18 | Mortal Strike 16856 and Cleave 15496 only after point 40 | `fw:441-466`, `fw:338-345` | none (R1) | none judged: the combat log recorded in Ambush | U | D6 | fw-arkonarin (recorded) |
| AK19 | the lost check: her player (and group) dead or beyond 100 yd while she is out of combat, every 5 s: 5203 fails for the group's INCOMPLETE members, she is put home, disappears and respawns in 300 s | `esc:311-331`, `esc:168-180`, `esc:336-353`, `pl:16011` | none (R1) | Lost (mark l, One beyond 100 yd): `.quest status 5203` "[FAILED]" in l..l+12; at the cage at l+15: no "Captured Arko'narin" to select | M | D6 | fw-arkonarin-lost |
| AK20 | the group rule: a member is lost when dead, beyond 100 yd or not on the quest (`IsCurrentQuest`, `esc:235-237`); fail when every online member is lost | `esc:216-247` | none (R1) | none: the core's shared rule, measured by Westfall's wf-tome-group | U | D6 | none |
| AK21 | a fight ends with the run back to where it began, then the path goes on | `esc:199-214`, `esc:564-598` | none (R1: START_MAP_EVENT datalong4 6) | none judged: the ambush is fought on the path | E | D6 | none |
| AK22 | a respawned captive is IMMUNE_TO_NPC again (the cave's demons ignore her) | `fw:347-351` | the template's unit flags 768 | none: reading | E | = | none |

### 1.8 Arei's escort, "AR" (4261)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AR1 | the Flute 11445 at the Arei Spell Focus (guid 99880) casts 15033 and sends event 3839: Arei 9598 appears at (5998.7, -1208, 377.75) for 50 min | base: `es:58`, spell 15033 (focus 523), `gob:57` | the same base rows on both | Flute (mark fl): wire `seen 9598` in fl+1..fl+8 | M | = | fw-arei |
| AR2 | the accept: walking escort, faction 113 (passive, back at respawn), -1001159 to the player | `fw:674-686` | none (R1) | Accept (acc): -1001159 in acc..acc+4; `.npc info` "Faction: 113." at acc+1 | M | D7 | fw-arei |
| AR3 | her npc flags go to 0 | `esc:517` | none (R1) | Accept: "npcFlags: 0." at acc+1 | M | D7 | fw-arei |
| AR4 | 4261 is complete at once on both modes: it has no objective and no event flag | `w0507:866`, `pl:14949` | the same | Accept: `.quest status 4261` "[COMPLETE] - Rewarded: No" at acc+1 | M | = | fw-arei |
| AR5 | she walks points 0-35 (`swp` 9598) toward point 36 | `esc:249-334` | none: she stands (R1) | Walk: wire moves of 9598 east; mark p36 when -1001163 comes | M | D7 | fw-arei |
| AR6 | the first Irontree she fights: -1001160 (once per summon, item 4) | `fw:549-555` | none (R1) | none judged: whether an Irontree meets her before point 36 is the woods' choice; recorded | U | D7 | fw-arei (recorded) |
| AR7 | the first Toxic Horror: -1001161 to the player | `fw:556-561` | none (R1) | none judged: recorded | U | D7 | fw-arei (recorded) |
| AR8 | point 36: the escort pauses, -1001163, an Irontree Stomper and two Wanderers appear and attack her (60 s despawn out of combat) | `fw:629-640`, `fw:605-617` | none (R1) | Walk: -1001163 (mark p36); wire `seen 7139` once and `seen 7138` twice within 14 s of her move to point 36 (`anchor_on` "to 6574.6 -1204.6": the summons come in the tick of -1001163, before its mark) | M | D7 | fw-arei |
| AR9 | she says -1001162 to the Stomper | `fw:609-611` | none (R1) | Stop: -1001162 in p36-1..p36+5 | M | D7 | fw-arei |
| AR10 | the three dead start the dialogue | `fw:619-627` | none (R1) | Stop: three "dies." lines (one Stomper, two Wanderers, each its exact count) in s4..s4+130 (mark k3); FALLBACK `.aoedamage` with its count | M | D7 | fw-arei |
| AR11 | step 1: Wither Strike on her victim, then -1001164; with no victim left the cast fails and the line is skipped (item 2) | `fw:571-578`, `cai:128-131` | R1 copies the skip (DECISIONS 4) | none judged: -1001164 recorded, never expected nor forbidden | U | = | fw-arei (recorded) |
| AR12 | step 2: -1001165; 7 s later step 3: she casts 14888 Arei Transform (display of 9599) and says -1001166 | `fw:579-590` | none (R1) | End: -1001165 in k3..k3+8, then -1001166 in k3+6..k3+16 and wire `spell 14888 by 9598 hit on 9598` (14888 is hidden from the combat log: no "gains" line) | M | D7 | fw-arei |
| AR13 | step 4 (5 s later): -1001167, the credit (a no-op, AR4) and the end of the pause | `fw:591-598` | none (R1) | End: -1001167 in k3+10..k3+24 (mark t) | M | D7 | fw-arei |
| AR14 | point 36 is her last: she disappears when its 19 s wait has run out of combat (the pause does not stop it) and, a summon, never comes back | `esc:247-283`, `swp` | none (R1) | End: wire `gone 9598` in t..t+12 (about k3+19) | M | D7 | fw-arei |
| AR15 | a summon that leaves alive (60 s out of combat) leaves her paused at point 36 for the rest of her 50 min (item 1) | `fw:619-627` (no despawn hook) | R1 per DECISIONS 3 | none: the card keeps all three fighting | U | D13 | none |
| AR16 | the lost check: she is put at her summon point and disappears for good; 4261 stays complete (`GroupEventFailHappens` fails only INCOMPLETE) | `esc:311-353`, `pl:16011` | none (R1) | none: no lost card for Arei (the rule is AK19's) | U | D7 | none |

### 1.9 The corrupted plants, "CP"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CP1 | the plant gives and ends its own quest; 2-4 salve 11516 complete it | base: plant quests, `gameobject_questrelation` | the same | Cleanse at the plant: 4113 is auto-complete (Method 0), so the click opens its turn-in page (no accept, no quest log entry) and the turn-in is taken | E | = | fw-plant (premise) |
| CP2 | the reward: the corrupted plant despawns and leaves the client at once | `fw:751-765` | none (R1) | Cleanse (mark r): wire `go- 164886` in r..r+3 (a game object) | M | D8 | fw-plant |
| CP3 | the cleansed twin appears at the same spot (summoned for 25 min, spawned by default) | `fw:751-758`, `fw:736` | none (R1) | Cleanse: wire `go+ 164882` in r..r+3 | M | D8 | fw-plant |
| CP4 | the corrupted plant's next respawn is its spawn's random respawn time (7200 s) | `fw:760-761` | R1: the despawn's own delay (wip check) | none: a 2 h wait | U | D8 | none |
| CP5 | when the corrupted plant is back, the cleansed one is removed | `fw:741-749` | not copied (DECISIONS 6) | none: a 2 h wait | U | D8 | none |
| CP6 | using the cleansed plant runs its event (base rows, e.g. 4059 the Songflower Serenade) | base `gameobject_template` data2, event scripts | the same base rows | Use: the cleansed plant clicked, its buff "You gain Songflower Serenade." (the combat log) in u..u+10 (at the end of the 5 s opening cast) | M | = | fw-plant |
| CP7 | the hook answers "not handled", so the quest's end script runs too (4443's, R2) | `fw:772-778`, `pl:15320-15335` | the same | none: reading | E | = | none |
| CP8 | the pair table: each of the 29 corrupted entries maps to an existing cleansed entry | `fw:695-733` | R1 per quest id | none: reading (all 58 entries exist in `gameobject_template`) | E | = | none |

### 1.10 The area trigger, "AT", and the quests, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AT1 | a Hunter with 7632 complete entering trigger 3587 summons Vartrus, Stoma and Hastat for 10 min (the player as summoner) | `fw:796-812`, `mh:801` | none: no `areatrigger_generic_script` 3587 (R1) | none: no Hunter seat; the class gate is hard (`GetClass()`), no GM way around it | U | D9 | none |
| AT2 | Hastat within 100 yd blocks a second summon | `fw:802-804` | R1 (a reversed nearby-creature condition) | none: as AT1 | U | D9 | none |
| AT3 | anyone else: the trigger does nothing (the hook answers "not handled") | `fw:813-814` | no rows: nothing either | none: reading | E | = | none |
| AT4 | the trigger's rows would run where the C++ answered "not handled" | `mh:801-804`, `sm:4075-4089` | R1's condition is the C++ gate, so they never fire under the module | none: reading | E | = | none |
| Q1 | 4101 is Alliance only, 4102 Horde only | `w0507:866` (races 589 / 434) | the same | Accept: offered to the lead (premise) | E | = | fw-beacon, fw-beacon-horde (premise) |
| Q2 | 5203 is an event quest: only the escort's credit completes it | `w0507:866` (`SpecialFlags` 2) | no credit (D6) | AK15 | E | D6 | none |
| Q3 | 4261 is complete at the accept (AR4) | `w0507:866` | the same | AR4 | E | = | none |
| Q4 | 7603 is Warlock only; `CanRewardQuest` checks no class | `w0507:866`, `pl:14822` | the same | Setup: `.quest add 7603` (GM, no Warlock seat), `.quest status 7603` "[COMPLETE]" | E | = | fw-niby (premise) |
| Q5 | 7632 is Hunter only | `w0507:866` | the same | none | E | = | none |
| Q6 | the plant quests are repeatable | `w0507:866` (`SpecialFlags` 1) | the same | none: reading | E | = | none |
| Q7 | 4512 / 4513 (the jars' quest) end at Laris Geardawdle 9616 with no module part | `qr:6160` | the same | none: the jars are added by `.additem` | E | = | none |
| Q8 | the rewards' side effects: 7603 teaches Inferno 1122 (`RewSpell`), 4261 / 5203 give choice items / XP | `w0507:866` | the same | none: fw-niby `.unlearn 1122` at its end | E | = | none |
| Q9 | `ExclusiveGroup` 4101: one Cleansing Felwood per character | `w0507:866` | the same | none: reading | E | = | none |

### 1.11 Parity differences (D)

| D | Where | C++ | Rows today | Class |
|---|---|---|---|---|
| D1 | RS1-RS6, RS8: the druids' pages | the team / reward pages 2842-2849 | the core's default page (`gossip_menu_id` 0) | rows wrong (R1) |
| D2 | RS3, RS6, RS7: the beacon option | offered after the reward; 15120 cast on the player | **none**: no beacon, so (open check 6.5) no Corrupted Soul Shard 11515, no salve 11516, no plant quest | rows wrong (R1, high) |
| D3 | NB1-NB7: Niby's show | the 54 s show at the reward of 7603 | nothing; he stays a quest giver | rows wrong (R1) |
| D4 | OZ3, OZ4: the oozes' self casts | 3 s into a fight, then every 60 s | none | rows wrong (R1) |
| D5 | OZ1, OZ2: the jar despawn | `ForcedDespawn` | DESPAWN by `u1020` | equal on both (open check 7.2: the spell hit of a corpse in EventAI) |
| D6 | AK1-AK21, Q2: Arko'narin | the escort and the 5203 credit | nothing; **5203 never completes**, 5204 / 5385 closed | rows wrong (R1, high) |
| D7 | AR2-AR16: Arei | the escort and the show | she stands still; 4261 completes anyway (AR4) | rows wrong (R1) |
| D8 | CP2-CP5: the plants | cleansed twin for up to 25 min | the corrupted plant stays; nothing changes | rows wrong (R1) |
| D9 | AT1, AT2: the ancients | summoned for a Hunter | nothing | rows wrong (R1, unmeasured) |
| D10 | CP7, R2: 4443's end script | runs (hook "not handled") | runs | equal on both (the wrong guid, R2) |
| D11 | W3: the module unloaded mid-run | | | open |
| D12 | AR4, Q3: 4261's credit | complete at the accept | the same | equal on both (item 3, DECISIONS 2) |
| D13 | AR15: a summon gone alive | Arei paused for the rest of her 50 min | (after R1) per DECISIONS 3 | module wrong (item 1) |

### 1.12 Under the loaded module (what the rows do on a C++ world)

| Row | Runs under the module? | Why |
|---|---|---|
| `gossip_menu_id` of 9528 / 9529 (R1) | **no** | the C++ GossipHello answers true (`fw:83`): the menu is never sent |
| `quest_end_scripts` 7603 (R1) | **no** | Niby's hook answers "handled" (`fw:207`), so the end script is skipped (`pl:15320-15335`) |
| `quest_start_scripts` 5203 / 4261 (R1) | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` (`pl:15005-15017`): R1's first step ends the script on a SCRIPT_LOADED 62 condition on the giver (the shared 230121 shape, "the C++ runs") |
| `quest_end_scripts` of the 29 plant quests (R1) | **yes, unless gated** | the plant hook answers "not handled" (`fw:777`): R1's first step ends on SCRIPT_LOADED of `go_corrupted_plant` on the source object (a wip check: the condition on a game object source) |
| the oozes' EventAI (`u1020`, R1's casts) | **no** | the template's `script_name` wins over `ai_name` |
| `areatrigger_generic_script` 3587 (R1) | **no** | the C++ answers "handled" when it summons; otherwise R1's condition (the same gate) is false |
| R1's EventAI on 9598 / 11016 / 11018 / 9862 / 11141 / 7138 / 7139 | **no** for the scripted units; the summons' own EventAI runs on both | R1 conditions every summon event on its map event being active, which only R1's start scripts start |

## 2. Existing cards (read)

Grep of `<wow>/source/tortoise-restoration-tool/Claude outputs/karty/test/*.toml` for "Felwood", "Arei", "Arko'narin", "Niby",
"Ooze", "Corrupted", "Irontree", "Riverbreeze", "Silversky", "Jaedenar" and the entries (9528, 9529, 14469, 7086, 7092, 11016, 9598,
5203, 4261, 7603): 15 files match, **all by number only** (24261 is a ZG charm spell, 14261-14265 BWL drakonids, 87603 an AQ40
spawn guid, 75203-like substrings): a25e6, a25ed6, a30p6f, a30p6fc, ar04, ar04-b163, ar20, b292, b292c5, b292c5p, b292r5, b294p4,
b294p4b, b294pc4, b294pc4b. **None touches Felwood: keep all, not this module's.** No `test-cases/**` card names a Felwood subject
(the only "Fel" path is `test-cases/Duskwood/Commander-Felstrom`, another zone). No overlap with a green card of another zone.

## 3. Gap classes (every E and U line)

| Class | Rows | Why |
|---|---|---|
| no seat for the class | AT1, AT2, Q5 | the lab has no Hunter; the trigger reads `GetClass()` |
| timer too long for a card | CP4, CP5, AK17 | 2 h / 300 s waits |
| core rule measured elsewhere | AK20, AR16 | `esc:216-247` is shared; Westfall's wf-tome-group and AK19 measure it |
| reading only (no client trace) | RS9, NB9, OZ5, OZ6, AK21, AK22, CP1, CP7, CP8, AT3, AT4, Q1-Q4, Q6-Q9 | equal by the same rows, or a no-op on both |
| the fight's own choice | AR6, AR7, AK18 | which foe meets the escort first is not set by the card; recorded |
| not reachable by a card | NB8, AR11, AR15 | Impsy never leaves; the skipped line is a defect, recorded; the escape of a summon is avoided |
| visual only | AK6, AK10 | the kneel and the gait: shots / recorded |
| a console command | W3 | `module unload` |

## 4. Party

All cards play one character alone (no group): no subject needs two players. Under `.god on` for every card (the escorts walk
through hostile land); the subjects are not touched by GM commands except the FALLBACK `.aoedamage` (the player's valid targets
only: a friendly escort is untouched).

### 4.1 Character and faction

Felwood is contested (Talonbranch Glade Alliance, Bloodvenom Post Horde); each card's lead follows its subject's gate:

| Card | Lead | Why |
|---|---|---|
| fw-beacon | **One** (Alliance) | 4101 is Alliance only (races 589); Silversky is the Alliance druid; One also reads Maybess's Alliance page (RS5) |
| fw-beacon-horde | **Orko** (Horde), alone | 4102 is Horde only (races 434); Orko also reads Silversky's Horde page (RS2). trt refuses a second Horde character, and the card needs only Orko |
| fw-niby | **One** | 7603 has no team gate (a Warlock quest, no Warlock seat: `.quest add`), Niby is faction 35 |
| fw-oozes | **One** | the oozes are neutral hostiles; the jar quest 4512 is Alliance, but the jars are added, not earned |
| fw-plant | **One** | the plant quests have no team gate (races 0) |
| fw-arkonarin, fw-arkonarin-lost | **One** | 5203 has no team gate; its ender Jessir Moonbow stands at Talonbranch Glade (Alliance) |
| fw-arei | **One** | 4261 is Alliance only (races 589); her ender Kayneth Stillwind is in Forest Song (Ashenvale, Alliance) |

## 5. Card plan (8 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| fw-beacon | `Cenarion-Beacon` | One | i1 / i2 / w2 | i3 / w1 | Setup; Page; Accept; Turn-in; After; Beacon; Other page | W2 (none: no AI), RS1, RS3, RS5, RS7, RS8 | about 2 min |
| fw-beacon-horde | `Cenarion-Beacon` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Page; Accept; Turn-in; After; Beacon; Horde page | RS2, RS4, RS6, RS7 | about 2 min |
| fw-niby | `Niby-the-Almighty` | One | i1 / i2 / w2 | i3 / w1 | Setup; Reward; Show; Home; Cleanup | W2, NB1-NB7 | about 2 min |
| fw-oozes | `Oozes` | One | i1 / i2 / w2 | i3 / w1 | Setup; Fight 1; Jar 1; Fight 2; Jar 2 | W2, OZ1-OZ4 | about 2 min |
| fw-plant | `Corrupted-Plants` | One | i1 / i2 / w2 | i3 / w1 | Setup; Cleanse; Use | CP2, CP3, CP6 | about 1 min |
| fw-arkonarin | `Rescue-From-Jaedenar` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Walk; Chest; Ambush; Out; Trey; End | W2, AK1-AK5, AK7-AK9, AK11-AK16 | about 9 min |
| fw-arkonarin-lost | `Rescue-From-Jaedenar` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Lost | W2, AK1-AK3, AK19 | about 2 min |
| fw-arei | `Ancient-Spirit` | One | i1 / i2 / w2 | i3 / w1 | Setup; Flute; Accept; Walk; Stop; End | W2, AR1-AR5, AR8-AR10, AR12-AR14 | about 7 min |

One card per subject for both modes: no `-cpp` twin. Each card tells the modes apart by W2 in its Setup (`.npc aiinfo` on the
subject, the class asserted as a premise and recorded against the world; the druids and the plant have no AI to read: their cards
record the world by the run's world name only). The checks the rows do not meet today carry a per-world `expect_fail` on i3 / w1
naming R1 (lifted when R1 is applied and its run is green). No check reads a module defect of 8.2: those are recorded (AR11, AR15),
not expect-failed.

Expected:
- fw-beacon / fw-beacon-horde: green on C++. **Red on rows** at Page (RS1 / RS4: the default page), After (RS3 / RS6: no option)
  and Other page (RS5 / RS2), expect-failed by R1; Beacon cannot_judge by its premise (no option to select). Green after R1.
- fw-niby: green on C++ (lab point 7.1: the reward on a Paladin). **Red on rows** at Reward (NB1) and Show / Home, expect-failed by
  R1. Green after R1.
- fw-oozes: green on C++. On rows **Jar 1 / Jar 2 green** (D5) and **Fight 1 / Fight 2 red** (no cast), expect-failed by R1.
- fw-plant: green on C++. **Red on rows** at Cleanse (no `gone` / `seen`), expect-failed by R1; Use cannot_judge (no cleansed
  plant).
- fw-arkonarin: green on C++. **Red on rows** at Accept (AK1-AK3), expect-failed by R1; the rest cannot_judge by premise (no
  move after the accept). Green after R1.
- fw-arkonarin-lost: green on C++. **Red on rows** at Accept, expect-failed by R1; Lost cannot_judge (5203 INCOMPLETE but the
  escort never started: premise npc flags 0 at acc+1 fails).
- fw-arei: green on C++. On rows Flute and AR4 **green** (base rows); AR2, AR3, AR5 red, expect-failed by R1; Stop / End cannot_judge by premise.

**Split across worlds:** yes; each card is one file run on a C++ world and on a rows world. **Within one world:** fw-beacon and
fw-beacon-horde share the druids but differ in character, so they run in parallel; fw-arkonarin-lost runs **before** fw-arkonarin
(it leaves her despawned for 300 s: fw-arkonarin's Setup waits for her, premise alive within 320 s, or runs on another world);
the others share nothing. **No cut into sub-cards:** an escort cannot start at a later point; the lost check is its own short
card.

### 5.1 Card spec

Build them with a generator `test-cases/Felwood/fw_cards.py` that copies the helpers of `test-cases/Westfall/wf_cards.py` as they
stand (the `.npc aiinfo` read waited for, `trtwatch` for the monster-say record, the quest accept and turn-in, the quest log read,
the follow, the assist, the marks, the clock `until`s, the combat-log death reads) and the `gps_probe` of
`test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait).

Each card's `[card]`:
- `dungeon = "Felwood"`, `family = "fw"`, `suites = ["Felwood"]`, `covers = ["modules/mod-zone-felwood/"]`;
- `depends` = `core:modules/mod-zone-felwood/`, the rows update `rows:<stamp of fw-rows>` (once R1 has its dated update; fw-oozes
  also `rows:20261020143700`), and `trt:crates/trt/`;
- `[setup]`: the quests per card below;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on
  i3 / w1) and the lead faction line (section 4.1, e.g. `Lead faction: Orko (Horde): 4102 is Horde only, Maybess is the Horde
  druid; alone, trt refuses a second Horde character`);
- `trash` = "none" with the reason for the druids, Niby and the plant (no hostile within 40 yd of the spot); the escorts' foes are
  their subjects or met on the way (below).

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature <guid>` / `.go object <guid>`, wait 8
  s; `TargetByName(...)` (a frame late, then re-read); premises: alive, within 15 yd and |dz| < 3, not in combat, the npc flags
  by `.npc info`; `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, then **2 s before any `seen` / `gone` check** (a GM is sent
  units and objects a player is not, `go:1278`, and they leave only at the next visibility pass).
- **Server-side quest premises by `.quest status <id>`** with One selected (`TargetUnit('player')`): "[COMPLETE]",
  "[INCOMPLETE]", "[FAILED]" (`cmd:4276`); never `.quest complete` as a premise. A quest with no objective reads "[COMPLETE] -
  Rewarded: No" right after its accept (AR4).
- **Texts are benilla's**: gossip pages, option labels, objectives and speaker names are matched by a short distinctive part
  ("Darnassae", "There are plants in Felwood") and marked unverified in the quote.
- **No `wait_for` on a line one mode may never produce**: every line read on a rows world today sits in a clock window with an
  `until` FALLBACK; marks come from the act (accept, reward, flute, first blow) or from a line inside a window.
- **A chat forbid needs a chat line in its window**: none is planned; where a window may stay silent (rows), a `gps_probe` closes
  it, and windows close on the end mark.
- **A return of a living unit is a place**, never `gone` / `seen` (NB7: a wire move home; AK16 and AR14 are real despawns: `gone`).
- **Counts by "X dies." lines only**, never "You have slain".
- **Fights**: AttackTarget repeated until a combat-log blow names the target; no swing from beyond melee reach
  (CheckInteractDistance 3 is 9.9 yd: walk in first); while foes still run in, defend without a swing.
- **Escorts**: One follows the escort (`FollowUnit`, she is friendly), assists her target; a FALLBACK `.aoedamage 30 <hp>` when a
  named wave is not dead by its window, its count recorded (`fallback_aoe = N` in the run notes); the path kept clear (lesson h:
  `esc:249` moves only out of combat).
- **Rows spell-list ticks are 1.25-1.35 s**: no window narrower than 2 s on a rows cast.

Per card:

**fw-beacon** (One; `[setup]` `quests_absent = [4101]`):
1. Setup: `.go creature 39091`; `.additem 11503 15` (the Blood Amber the quest asks; the farming is not the subject); target
   Arathandris Silversky; `.npc info` "npcFlags: 3."; no `.npc aiinfo` (no AI class to read).
2. Page: open her gossip (`{ click = guid }`), wait 1 s; `GetGossipText()` contains "These once beautiful woods" (RS1);
   `GetGossipOptions()` has no "Cenarion Beacon" (RS8); 4101 in `GetGossipAvailableQuests()` (Q1 premise).
3. Accept: accept 4101 (mark acc); `.quest status 4101` "[COMPLETE]" at acc+1 (the items are in the bag).
4. Turn-in: open her gossip, select 4101, complete (mark r); `.quest status 4101` reads rewarded.
5. After: reopen the gossip at r+2; "There are plants in Felwood" (RS3) and the option present.
6. Beacon: select the option (mark s); the frame closed at s+1; "You receive item: [Cenarion Beacon]" in s..s+6;
   `GetItemCount(11511)` = 1 at s+6 (RS7).
7. Other page: `.go creature 39092` (Maybess), the same-level premise (she wanders 8 yd), open the gossip; contains "Taurahe"
   (RS5); no option (RS8).

**fw-beacon-horde** (Orko; `quests_absent = [4102]`): the same steps on Maybess (guid 39092): Page "These once beautiful woods"
(RS4), Accept / Turn-in 4102, After (RS6), Beacon (RS7), then Horde page on Silversky (39091): "Darnassae" (RS2).

**fw-niby** (One; `quests_absent = [7603]`, `spells_absent = [1122]` or an `.unlearn 1122` in Setup):
1. Setup: `.go creature 39106`; `.quest add 7603` (GM: no Warlock seat; Q4), `.additem 18625 1`; premise `.quest status 7603`
   "[COMPLETE]"; target Niby; `.npc info` "npcFlags: 3."; `.npc aiinfo` (W2); Impsy within 8 yd (premise).
2. Reward: open Niby's gossip, select 7603, complete (mark r); `.npc info` on Niby at r+1 "npcFlags: 1." (NB1).
3. Show: a wire move of 14469 in r..r+3 (NB2); -1000566 in r+5..r+10 (NB3); -1000567 in r+8..r+13 and `seen 659` in r+8..r+14
   (NB4); Impsy's -1000568 and -1000569 in r+10..r+16 (NB5); -1000570 in r+12..r+19 (NB6). El Pollo Grande is hostile: defend
   without a swing (`.god on` holds); not a subject beyond its `seen`.
4. Home: `.npc info` on Niby "npcFlags: 3." in r+56..r+62, and a wire move of 14469 toward (5413.9, -737.7) in r+53..r+60 (NB7).
5. Cleanup: `.unlearn 1122` (the reward taught Inferno, Q8); the reward item 18762 left (no harm).

**fw-oozes** (One):
1. Setup: `.additem 11914 1`, `.additem 11948 1` (the empty jars; open check 7.2: if the jar's use is refused without 4512,
   `.quest add 4512` here); `.go creature 39300`; target Cursed Ooze; `.npc aiinfo` (W2: `npc_cursed_oozeAI` / `CreatureEventAI`).
2. Fight 1: `.gm off` (mark g1; GM is on through the Setup, so the ooze aggroes here); walk into melee, AttackTarget until a blow
   names it (mark f1); wire `spell 13483 by 7086 hit on 7086` in g1..g1+20 (OZ3);
   the kill: "Cursed Ooze dies." in f1..f1+60.
3. Jar 1: target the corpse, `UseItemByName("Empty Cursed Ooze Jar")` (mark j1); wire `gone 7086` in j1..j1+10 (OZ1).
4. Fight 2 / Jar 2: `.go creature 39426` (one hop, `.gm on` / `.gm off` around it), target Tainted Ooze, `.npc aiinfo`, then `.gm off` (mark g2); "Dark
   Sludge" (cast or affliction) in g2..g2+20 (OZ4); "Tainted Ooze dies."; the jar 11948, `gone 7092` in j2..j2+10 (OZ2).

**fw-plant** (One; 4113 is repeatable and auto-complete, no quest premise):
1. Setup: `.go object 48943` (Corrupted Songflower); `.additem 11516 2`; `.gm off`, 2 s; wire `go+ 164886` present (premise).
2. Cleanse: click the plant (`{ click = guid }`): 4113 opens at its turn-in page (auto-complete, Method 0: no accept); turn in (mark r); wire `go- 164886` in r..r+3 (CP2) and `go+ 164882` in r..r+3 (CP3).
3. Use: click the Cleansed Songflower (mark u); "You gain Songflower Serenade." in u..u+10 (CP6, base rows; the 5 s opening cast first).

**fw-arkonarin** (One; `quests_absent = [5203]`):
1. Setup: `.go creature 40428`; premise "Captured Arko'narin" alive within 15 yd (if the lost card ran before on this world: a
   `until` of 320 s for her respawn); `.npc info` "npcFlags: 3."; `.npc aiinfo` (W2); the cave's hostiles within 30 yd of the
   cage and of the path's first leg: none expected (open check 7.3; if any, `trash` lists them and the Setup clears them by a
   FALLBACK `.aoedamage`, recorded).
2. Accept: accept 5203 from her (mark acc); `.npc info` "npcFlags: 0." at acc+1 (AK2); a wire move of 11016 in acc+1..acc+6
   (AK1); -1001148 in acc+1..acc+10 (AK3).
3. Walk: follow her (`FollowUnit`), assist her target; -1001149 (AK4, mark p14) and -1001150 (AK5, mark p34) each in a clock
   window of the path's time (walk 2.5 yd/s as 11016, 2.98 yd/s as 11018 after point 40; the waits counted) with a FALLBACK `until`.
4. Chest: the 18163 line (AK7) in p34+5..p34+40; -1001152 (mark p40, AK8); `UnitName` of the re-selected escort "Arko'narin" at
   p40+1; a shot at p34+15 (AK6, eyes).
5. Ambush: -1001153 (mark a, AK9; the three `seen 9862` in p40..p40+9 are judged in Chest); defend, then fight each at reach; three "Jaedenar
   Legionnaire dies." in a..a+90; FALLBACK `.aoedamage 30 <hp>` at a+60 if any lives, its count recorded.
6. Out: -1001154 (mark p104, AK11).
7. Trey: `seen 11141` and the yell -1001155 in p104+3..p104+10 (AK12); -1001156 then -1001157 in p104+5..p104+16; "Spirit of Trey
   Lightforge dies." in p104+5..p104+90, FALLBACK `.aoedamage` at p104+60 (AK13).
8. End: -1001158 (mark e, AK14); `.quest status 5203` "[COMPLETE]" in e+1..e+10 (AK15); wire `gone 11018` in e+3..e+30 (AK16).

**fw-arkonarin-lost** (One; `quests_absent = [5203]`): Setup and Accept as above; Away: at acc+6 (after -1001148) `.go xyz
4880 -390 352` (outside the cave, beyond 100 yd of her; DECISIONS 7), mark l; Lost: `.quest status 5203` "[FAILED]" in l..l+12
(AK19); then `.go creature 40428` at l+14 and the premise "no Captured Arko'narin to select" in l+15..l+25 (despawned; her
respawn is 300 s). Abandon 5203 at the end.

**fw-arei** (One; `quests_absent = [4261]`):
1. Setup: `.go object 99880` (the focus); `.additem 11445 1`; open ground, no hostile within 30 yd (7.6).
2. Flute: `UseItemByName("Flute of the Ancients")` (mark fl); wire `seen 9598` in fl+1..fl+8 (AR1); target Arei; `.npc aiinfo`
   (W2: `npc_areiAI` / rows).
3. Accept: accept 4261 (mark acc); -1001159 in acc..acc+4 (AR2); `.npc info` "npcFlags: 0." and "Faction: 113." at acc+1 (AR2,
   AR3); `.quest status 4261` "[COMPLETE] - Rewarded: No" at acc+1 (AR4, green on both).
4. Walk: follow, assist; wire moves of 9598 east (AR5); the aggro lines -1001160 / -1001161 recorded (AR6, AR7).
5. Stop: -1001163 (mark p36, in Walk) and `seen 7139` x1, `seen 7138` x2 within 14 s of her move to point 36 (AR8, in Walk); -1001162 (AR9); defend while they run in,
   then fight all three at reach (none left to despawn, item 1); three "dies." lines in s4..s4+130 (mark k3, AR10); FALLBACK
   `.aoedamage` at p36+90, count recorded. -1001164 recorded, neither expected nor forbidden (AR11).
6. End: -1001165 in k3..k3+8; -1001166 and wire `spell 14888 by 9598 hit on 9598` in k3+6..k3+16 (AR12); -1001167 in k3+10..k3+24 (mark t,
   AR13); wire `gone 9598` in t..t+12 (AR14). Abandon 4261 at the end (or turn it in at 3848 in Ashenvale: not needed).

## 6. Open checks (the lab, read-only)

All SELECTs, on each world (i1, i2, w2, i3, w1):
- 6.1 The world log at start: `ldr:21` on C++ worlds; on a rows world the eight "Script not found" names (W1).
- 6.2 `SELECT entry, ai_name, script_name, gossip_menu_id, npc_flags, faction FROM creature_template WHERE entry IN (9528, 9529,
  14469, 14470, 7086, 7092, 11016, 11018, 9598, 9862, 11141, 7138, 7139, 659);` (7086 / 7092 'EventAI').
- 6.3 `SELECT * FROM creature_ai_events WHERE id IN (9026017, 9026018);` and their `creature_ai_scripts` (D5).
- 6.4 `SELECT ID, BroadcastTextID0 FROM npc_text WHERE ID BETWEEN 2842 AND 2849;` (2842-2845, 2848, 2849 exist; 2846 / 2847 are
  not used) and `broadcast_text` 5206, 5208, 5209, 5241.
- 6.5 The Corrupted Soul Shard 11515: `SELECT * FROM creature_loot_template WHERE item = 11515;` and any `condition_id` on the
  beacon 11511 (D2: whether the shards need the beacon).
- 6.6 `SELECT * FROM quest_end_scripts WHERE id = 4443;` and `SELECT guid, id, map FROM gameobject WHERE guid = 44882;` (R2: map
  0, GO 22564).
- 6.7 `quest_start_scripts` / `quest_end_scripts` for 5203, 4261, 7603 and the 29 plant quests: only 4443 (end) exists; and
  `quest_template.StartScript` / `CompleteScript` of the same (only 4443's `CompleteScript` 4443).
- 6.8 `SELECT * FROM areatrigger_generic_script WHERE trigger_id = 3587;` (none) and `scripted_areatrigger` 3587.
- 6.9 The spawns: `creature` 39091, 39092, 39105, 39106, 40428, 39300, 39426; `gameobject` 48943, 99880, 48840, 48860 (place,
  respawn).
- 6.10 The block: every table R1 writes holds no id in 5500401-5500499 (`conditions`, `generic_scripts`, `gossip_menu`,
  `gossip_menu_option`, `creature_ai_events`, `creature_ai_scripts`, `creature_movement_template`, `npc_text`).
- 6.11 `SELECT entry, SpecialFlags, ReqCreatureOrGOId1 FROM quest_template WHERE entry IN (4261, 5203);` (4261 0 / 0: AR4).

## 7. Notes for the first runs, lab questions

- 7.1 fw-niby: does `.quest add 7603` take on a Paladin, and does Niby offer the turn-in (`CanRewardQuest` reads no class,
  `pl:14822`)? If refused, NB1-NB7 become U ("no Warlock seat") and the card is dropped (DECISIONS 3).
- 7.2 fw-oozes: the jar on a corpse vs a living ooze (spell 15698 allows a dead target); whether the EventAI SPELLHIT fires on a
  corpse (D5); whether the jar's use needs 4512 in the log.
- 7.3 fw-arkonarin: the hostiles of Shadow Hold along points 0-41 and outside to 111; the follow in the cave; the FALLBACK
  `.aoedamage` count; the times p14 / p34 / p104 for the windows.
- 7.4 fw-arkonarin: the cage at the accept and the chest at point 38 (shots).
- 7.5 After 300 s the respawned unit is entry 11016 again ("Captured Arko'narin", npc flags 3): read once by hand.
- 7.6 fw-arei: the Toxic Horrors and Irontrees on points 0-35 (lesson f: pulls within 23 yd); the stop's three foes must all be
  fought (item 1).
- 7.7 fw-plant: the click on a GO quest giver and the turn-in frame; the cleansed plant's click (lock 43).
- 7.8 fw-arkonarin-lost: the `.go xyz` spot beyond 100 yd and the lost check's 5 s period; she is out of sight there, so the read
  is `.quest status`, not the wire.

## 8. Coverage check (Opus, 2026-11-15)

### 8.1 Every row to its card

| Card | Rows |
|---|---|
| fw-beacon | RS1, RS3, RS5, RS7, RS8 (Q1 premise) |
| fw-beacon-horde | RS2, RS4, RS6, RS7 (Q1 premise) |
| fw-niby | W2, NB1-NB7 (Q4 premise) |
| fw-oozes | W2, OZ1-OZ4 |
| fw-plant | CP2, CP3, CP6 (CP1 premise) |
| fw-arkonarin | W2, AK1-AK5, AK7-AK9, AK11-AK16 |
| fw-arkonarin-lost | W2, AK1-AK3, AK19 |
| fw-arei | W2, AR1-AR5, AR8-AR10, AR12-AR14 |
| none (log read) | W1 |

### 8.2 Module defects and rows defects

Module defects (`fw:` at 9f0bc8ce2):
1. **Medium: Arei is paused forever when a stop summon leaves alive.** The summons are `TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT`
   60 s (`fw:634-637`); only `SummonedCreatureJustDied` empties the list (`fw:619-627`), there is no `SummonedCreatureDespawn`. A
   Wanderer that drops combat and despawns leaves her at point 36, paused, without npc flags, for the rest of her 50 min (D13).
   Fix: a `SummonedCreatureDespawn` doing the same as the death, or `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN`.
2. **Low: -1001164 "Ashenvale lies down this path" is never said.** Step 1 casts Wither Strike on `GetVictim()` (`fw:571-578`)
   after the last summon died, so there is no victim, the cast fails (`cai:128-131`), and the step advances without the line.
   Fix: say the line without the cast (or cast before the last death).
3. **Low: Arei's credit is a no-op.** `GroupEventHappens(4261)` (`fw:595`) meets a quest that is complete at the accept (no
   objective, `SpecialFlags` 0), so the escort earns nothing and a failed escort fails nothing (AR4, AR16, D12). The quest data
   or the module is wrong; fix per DECISIONS 2.
4. Trivial: Arei's two aggro lines are flagged once per AI (`fw:522-526`), never reset; each flute use makes a new Arei, so it is
   once per summon.
5. Trivial: `GetSpeakerByEntry` (`fw:642-648`) is never called (dead code).
6. Trivial: Arei's `UpdateAI` selects a target and swings again after the base's `UpdateEscortAI` did (`fw:650-666`); harmless.
7. Trivial: Niby's reward hook answers "handled" for every quest (`fw:200-208`), so any `CompleteScript` of a quest he ends is
   skipped (`pl:15320-15335`); he ends only 7603, which has none. Fix: answer false.
8. Trivial: Arko'narin's `UpdateEscortAI` override (`fw:441-466`) drops the base's pull of nearby hostiles onto a passive escort
   (`esc:355-373`); she is faction 250 (active), so no effect.
9. Trivial: point 40's `SetFactionTemporary(FACTION_ESCORT_N_NEUTRAL_ACTIVE)` (`fw:403`) sets 250, her template's own faction.
10. Trivial: the area trigger guards a second summon by Hastat alone (`fw:802`); a Hastat killed leaves Vartrus and Stoma to be
    doubled.
11. Doc: `rd:` does not say that an unloaded module leaves 5203 uncompletable and the beacon (with the salve and plant quests)
    unobtainable (D2, D6).

No timer of the module captures a creature or player pointer: Arko'narin keeps Trey's guid, Arei a guid list, the plant a guid,
Niby nothing; each is looked up again at use. Core note (not counted): `ResetEscort` (`esc:336-353`) is used by both escorts' lost
check; its teleport passed X as Z before core commit **04b0c6e94**, which is an ancestor of fork/1181dev (and of 95b2bf9c4), not
of tc/cards-new-way; `esc:577-585` is `ReturnToCombatStartPosition`'s far-away error branch. Arei's `ResetEscort` puts a summon at
its summon point and `DisappearAndDie` ends it for good.

Rows defects:
- **R2 (low): 4443's end script respawns a game object of another map.** `qes:58`: `quest_end_scripts` 4443, delay 5, command 9
  (RESPAWN_GAMEOBJECT) guid 44882 for 175 s, and guid 44882 is GO 22564 on map 0 at (1866.85, 1564.15, 99.28). It runs on both
  modes (the plant hook answers "not handled", CP7, D10). Fix: R1 replaces the row with the plant's own end script
  (DECISIONS 5).

**R1, the rows package.** Free ids: **5500401-5500499**, the next 100-block after Tanaris 5500001-5500099, Alah'thalas
5500101-5500199, Duskwood 5500201-5500299 and Hinterlands 5500301-5500399. Checked: no `55004xx` in `sql`, `modules` or `src` on
fork/1181dev 9f0bc8ce2 (git grep `\b55004[0-9]{2}\b`: none; the only `550xxxx` there is 5505024, a spell attribute value); no
`test-cases/*/SHEET.md` on fork/tc/cards-new-way 43d0ea3c9 nor on any other fork/tc/* branch names an id in it (the claimed ids
end at 5500399); every id is at most 16777215 (`generic_scripts.id` / `condition_entry` are mediumint). Inside it:

| Ids | Use |
|---|---|
| 5500401, 5500402 | `gossip_menu` of Silversky / Maybess |
| 5500403-5500409 | gossip / generic scripts of the beacon (one per druid) |
| 5500410-5500429 | conditions (rewarded 4101 / 4102, team, SCRIPT_LOADED gates, map event active, escort losses, the trigger's gate) |
| 5500430-5500439 | Niby's show (generic scripts called from `quest_end_scripts` 7603) |
| 5500440 / 5500441 / 5500442-5500449 | Arko'narin: map event / failure script / point scripts |
| 5500450 / 5500451 / 5500452-5500459 | Arei: map event / failure script / point and dialogue scripts |
| 5500460-5500489 | `creature_ai_events` / `creature_ai_scripts` (oozes, escorts' points, summons' deaths) |
| 5500490-5500499 | the area trigger's generic script and spare |

Quest scripts by the quest's own number (the core's rule, `LoadQuestStartScripts` / `LoadQuestEndScripts`): `quest_start_scripts`
**5203** and **4261**, `quest_end_scripts` **7603** and the **29 plant quests** (4443's row replaced, R2); each id is free in its
table today (6.7). One dated update in `sql/database_updates/world/` (the next free stamp at build time, after 20261118080000 and
the four packages above), a copy in `sql/d6/felwood_as_rows.sql` and its restore file; each id deleted before it is inserted,
each statement guarded by the module's script names, the template and quest updates by `ai_name = ''` / `StartScript = 0` /
`CompleteScript = 0`. Described here in prose; the SQL is the wip step's. Models: `sql/d6/loch_modan_as_rows.sql` and the Westfall
package (an escort started by an accept), the Alah'thalas package for the gossip pages.

- **R1 (high): the module has almost no rows** (D1-D4, D6-D9). The package:
  1. **The druids (D1, D2).** `gossip_menu_id` 5500401 on 9528 and 5500402 on 9529. `gossip_menu` 5500401: text 2848 under
     "4101 rewarded" (QUESTREWARDED 8), 2845 under "team Horde" (TEAM 6), 2844 otherwise; 5500402: 2849 under "4102 rewarded",
     2843 under "team Alliance", 2842 otherwise (the core picks the menu row by its condition: a wip check of the order). Every
     page exists (`nt:54`: 2842-2845, 2848, 2849 on broadcasts 5208, 5206, 5208, 5209, 5241, 5241), so no new npc_text is needed
     and rows_lint passes. `gossip_menu_option` (5500401, 0) / (5500402, 0) "Please make me a Cenarion Beacon" under the reward
     condition, its script: close the gossip, then CAST_SPELL 15 of 15120 by the druid on the player. Note: menus 2842-2849 of the
     base world are other NPCs' (guard menus on pages 3536-3543): R1 does not reuse those numbers.
  2. **Niby (D3).** 7603 gets `CompleteScript` 7603: remove the quest giver flag; at 0.6 s MOVE_TO (5407.19, -753.00, 350.82);
     at 6.8 s TURN_TO 1.2, text -1000566; at 9.8 s text -1000567, CAST_SPELL 23056 on himself; at 11.8 s, under "Impsy 14470
     within 20 yd" (NEARBY_CREATURE 20), Impsy's emote -1000568 and text -1000569, at 14.3 s -1000570, at 54.3 s home and the
     flag back; without Impsy, home at 51.8 s (NB8). Inert under the module (1.12).
  3. **The oozes (D4).** EventAI on 7086 / 7092: in combat, first at 3 s, then every 60 s, cast 13483 / 3335 on itself (the
     existing spell-hit rows 9026017 / 9026018 kept).
  4. **Arko'narin (D6).** 11016 `ai_name` 'EventAI'; 5203 `StartScript` 5203: end on the SCRIPT_LOADED gate; stand; remove
     IMMUNE_TO_NPC; use the cage 176306 within 5 yd; START_MAP_EVENT 61 5500440 with the failure condition (the starter and his
     group dead or beyond 100 yd while she is out of combat, the Westfall group shape) and the failure script 5500441, the run
     back to a fight's start (datalong4 6, AK21); START_WAYPOINTS 60 on `creature_movement_template` 11016 (points 0-111 of `swp`
     with their waits, the first move after 2500 ms). The points (MOVEMENT_INFORM under the map event): 0 -1001148; 14 -1001149;
     34 -1001150 + run; 38 use the chest 176225 + kneel; 39 cast 18163; 40 face the player, UPDATE_ENTRY 27 11018, IMMUNE_TO_NPC
     off, -1001152, the fight on (the MS / Cleave events of 11018 gated by the map event); 41 -1001153 + three TEMP_SUMMON 10 of
     9862 at the three points (timed-or-dead 2 min) attacking her; 43 walk; 104 -1001154; 105 TEMP_SUMMON 11141, its yell
     -1001155; 106 -1001156; 107 she attacks Trey (and -1001157 at her aggro on 11141); 108 face, -1001158; 109 QUEST_EXPLORED 7
     for 5203 with the group (`GroupEventHappens`), END_MAP_EVENT in success, run; after 111 she despawns (her 300 s respawn). The
     failure script: FAIL_QUEST 70 for 5203 (`GroupEventFailHappens`), home, despawn (`ResetEscort`, AK19).
  5. **Arei (D7).** 9598 `ai_name` 'EventAI'; 4261 `StartScript` 4261: the gate; faction 113 (restored at respawn); -1001159;
     START_MAP_EVENT 5500450 (failure script 5500451: home and despawn, no quest fail as 4261 is complete) and START_WAYPOINTS on
     `creature_movement_template` 9598 (points 0-36). Point 36: pause (the waypoint's own long wait, or a map-event pause: wip
     check), -1001163, TEMP_SUMMON 7139 at (6573.321, -1195.213, 442.489) and 7138 at (6573.240, -1213.475, 443.643) and
     (6583.354, -1209.811, 444.769) attacking her, -1001162 to the Stomper; their DEATH events under the map event count down a
     map-event data slot (SET_MAP_EVENT_DATA 65); at zero: (the skipped -1001164 per DECISIONS 4), -1001165, at 7 s cast 14888 and
     -1001166, at 12 s -1001167, then despawn (point 36 is her last). The aggro lines -1001160 / -1001161 once each (EventAI
     AGGRO with a target entry condition). The summons' despawn per DECISIONS 3.
  6. **The plants (D8).** `quest_end_scripts` under each of the 29 quest ids: end on the SCRIPT_LOADED gate; SUMMON_OBJECT 76 of
     the cleansed twin at the plant's place for 1500 s; DESPAWN_GAMEOBJECT 81 of the plant with its spawn's respawn delay (wip
     check: the despawn type that keeps the 7200 s); 4443's old RESPAWN step removed (R2). The removal of the cleansed twin when
     the corrupted one returns (CP5) is not copied (DECISIONS 6).
  7. **The area trigger (D9).** `areatrigger_generic_script` 3587 (flags ALIVE_ONLY) with the condition 5500420 = AND of
     RACE_CLASS 14 (Hunter), QUESTTAKEN 9 7632 complete (wip check: the "complete" value) and NOT NEARBY_CREATURE 14526 within
     100 yd (reverse flag); its script 5500490: three TEMP_SUMMON 10 by the player (14524, 14525, 14526 at the C++ points), timed
     despawn 600 s.
  8. Wip checks: the gossip row order by condition; the inform key numbering of `creature_movement_template` against `swp`; the
     SCRIPT_LOADED gate on a game object source; the summons' despawn-type field; that on i1 none of the accepts or rewards runs
     a row twice.
  - Not copied: item 2's skip only if DECISIONS 4 keeps it; items 4-10 (no behaviour). The group rule (AK20) as the Westfall
    package.
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for Niby, the oozes, Arko'narin and Arei; the eight cards
  turn green with the same windows and their R1 `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | RS1-RS6 on another page (rows today: the default page); RS7 on no beacon; NB1 on "npcFlags: 3."; NB2-NB7 on no move / line / `seen 659`; OZ1 / OZ2 on no `gone`; OZ3 / OZ4 on no cast line; CP2 / CP3 on no `gone` / `seen`; AK1-AK16 on no move, line, summon or credit; AK19 on "[INCOMPLETE]"; AR1 on no `seen 9598`; AR2-AR14 likewise; AR4 falls on "[INCOMPLETE]" |
| 2. GM-set vs played | (the character: 4.1) played: the gossip, the accepts, the turn-ins, the option, the fights, the jars, the flute, the follows, the plant clicks; GM-set: the hops, god mode, the reads, `.additem` of quest items (amber, salve, jars, flute, core), `.quest add 7603` (no Warlock seat), the lost card's `.go xyz`, the FALLBACK `.aoedamage` |
| 3. places a player cannot reach | none: Shadow Hold is walked; the focus, the druids, Niby and the plant stand on open ground |
| 4. which world | `.npc aiinfo` class (W2) of Niby, the oozes, Arko'narin and Arei in their Setups; the druid and plant cards by the run's world name |
| 5. shortcut kills | none planned: the oozes, the Legionnaires, Trey and the Irontrees die to One's and the escorts' hits; `.aoedamage` only as a named FALLBACK with its count recorded |
| 6. anchored windows | `acc`, `r`, `s`, `fl`, `f1` / `f2`, `j1` / `j2`, `p14`, `p34`, `p40`, `a`, `p104`, `e`, `l`, `p36`, `k3`, `t`, `u`, each set by the act or a line inside its step; FALLBACK clock windows where a mode may stay silent |
| 7. scaled | none (every wait and path played in full) |
| 8. what the card does not see | the E and U rows (section 3); the kneel and the cage (shots); the gait (recorded); items 1-11 |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on a rows world the "Script not found" lines are the start's, before the run; R2's RESPAWN of a map 0 object is not met (fw-plant turns in 4113, not 4443) |
| 10. staleness | `depends` = `core:modules/mod-zone-felwood/`, `rows:<stamp of fw-rows>` (fw-oozes also `rows:20261020143700`), `trt:crates/trt/` |
| 11. Setup does only its subject | one hop each, the subject's premises, the quest items by `.additem`, `.quest add` only where no seat exists; no clear except a named FALLBACK in the cave |
| 12. the lead's faction | per card (4.1): One on seven, Orko alone on fw-beacon-horde |

## DECISIONS (for the reviewer; the default first)

1. The lead factions.
   - Default: **One** on seven cards, **Orko** alone on fw-beacon-horde (4.1).
   - Alternative: Pali for the Alliance cards (the same plan); Rogo for fw-beacon-horde.
2. 4261's credit (item 3, D12).
   - Default: keep the data as it is (complete at the accept on both modes); R1 copies the escort and the show, and its credit
     stays a no-op; AR4 is read green on both.
   - Alternative: give 4261 `SpecialFlags` 2 in the rows package (the escort becomes needed, as the module means it); a data
     change seen on both modes, AR4 then reads "[INCOMPLETE]" and a new check reads the credit at AR13.
3. Arei's summons gone alive (item 1, D13).
   - Default: fix the module on a `fix/` branch (the summons `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN`, or a despawn hook doing the
     death's count) and R1 copies the fixed rule (a summon's despawn counts as its death).
   - Alternative: keep the module; R1 copies the stall; AR15 stays U.
4. The skipped -1001164 (item 2).
   - Default: R1 copies the skip (the line is never said on either mode); AR11 stays recorded.
   - Alternative: fix the module to say it and R1 says it too.
5. 4443's end script (R2).
   - Default: R1 replaces it with the plant's end script (the wrong respawn step dropped), so the fix applies to both modes.
   - Alternative: leave it (both modes run it; a runtime no-op on map 1).
6. The cleansed plant's end (CP5).
   - Default: R1 gives the cleansed twin a fixed 25 min life and does not remove it when the corrupted plant returns (2 h later on
     average, so they rarely meet); CP5 stays U.
   - Alternative: a new core hook (a game object's respawn starting a script) to copy it exactly.
7. The way away in fw-arkonarin-lost.
   - Default: `.go xyz` outside the cave (deterministic; she is in Shadow Hold), recorded as GM-set.
   - Alternative: One runs out of the cave on foot ahead of her (played, slower, risks pulls).
8. fw-niby on a Paladin.
   - Default: play it with `.quest add 7603` and `.additem 18625` (no Warlock seat; `CanRewardQuest` reads no class), then
     `.unlearn 1122`; if 7.1 refuses, NB1-NB7 become U.
   - Alternative: NB1-NB7 U now ("no Warlock seat"), no card.
9. The area trigger on rows (D9).
   - Default: R1 copies it (7) unmeasured; AT1 / AT2 stay U until a Hunter seat exists.
   - Alternative: leave the trigger to the C++ alone (D9 accepted).
10. Module defects 4-11.
   - Default: notes; the cards never meet them.
   - Alternative: fix items 7 and 10 with item 1 on the same branch.

## Counts

86 mechanic rows: M 50, E 20, U 16. 49 of the 50 M are read by a card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (50) | W1, W2, RS1, RS2, RS3, RS4, RS5, RS6, RS7, RS8, NB1, NB2, NB3, NB4, NB5, NB6, NB7, OZ1, OZ2, OZ3, OZ4, AK1, AK2, AK3, AK4, AK5, AK7, AK8, AK9, AK11, AK12, AK13, AK14, AK15, AK16, AK19, AR1, AR2, AR3, AR4, AR5, AR8, AR9, AR10, AR12, AR13, AR14, CP2, CP3, CP6 |
| E (20) | RS9, NB9, OZ5, OZ6, AK21, AK22, CP1, CP7, CP8, AT3, AT4, Q1, Q2, Q3, Q4, Q5, Q6, Q7, Q8, Q9 |
| U (16) | W3, NB8, AK6, AK10, AK17, AK18, AK20, AR6, AR7, AR11, AR15, AR16, CP4, CP5, AT1, AT2 |

D: 13:

| Class | Count | D |
|---|---|---|
| open | 1 | D11 |
| module wrong | 1 | D13 |
| rows wrong | 8 | D1, D2, D3, D4, D6, D7, D8, D9 |
| accepted | 0 | |
| equal on both | 3 | D5, D10, D12 |

Module defects: 11 items: medium 1 (item 1), low 2 (items 2, 3), trivial 7 (items 4-10), doc 1 (item 11); plus one core note
(not counted). Rows defects: 2 (R1 high, R2 low). Rows wip: **needed** (R1, one package `fw-rows`, ids 5500401-5500499, quest
start scripts 5203 and 4261, quest end scripts 7603 and the 29 plant quests).

Old cards: none of Felwood (15 number-only matches, all other raids: keep, section 2).

Open checks: 11 (6.1-6.11). Lab questions: 8 (7.1-7.8).

New cards: 8:

| Folder | Cards | Lead |
|---|---|---|
| `Cenarion-Beacon` | fw-beacon, fw-beacon-horde | One; Orko |
| `Niby-the-Almighty` | fw-niby | One |
| `Oozes` | fw-oozes | One |
| `Corrupted-Plants` | fw-plant | One |
| `Rescue-From-Jaedenar` | fw-arkonarin, fw-arkonarin-lost | One |
| `Ancient-Spirit` | fw-arei | One |
