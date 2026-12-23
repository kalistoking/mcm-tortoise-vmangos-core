# Tanaris (map 1, zone 440): the audit sheet

Opus 5.5, 2026-11-15 (the coverage check of the zone module). Same structure as `test-cases/Westfall/SHEET.md`; the follower
model is that sheet's escort rules read against `ScriptedFollowerAI.cpp` (Tooga is a follower, not an escort), and the summon
models are the Westfall waves. the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the
flat cards; measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++
is proven wrong). Row ids (TG7, LM1 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity
differences of section 1.8.

It covers the whole module `modules/mod-zone-tanaris`: **five registered names** (`ts:716-748`) and one dead struct:
- `npc_tooga` (Tooga 5955, quest 1560 "Tooga's Quest"): a `FollowerAI` started at the quest accept (`ts:499-508`). He follows
  the player across Tanaris to his wife Torta 6015 south of Steamwheedle Port; within 5 yd of her he credits 1560 to the
  player's group, the two trade six lines, he walks into the water and vanishes. A lost player (beyond 100 yd) makes him vanish
  without failing the quest; his death fails it.
- `mob_aquementas` (Aquementas 9453, quest 4005 "Aquementas"): summoned by the Book of Aquor at the circle of stones (event
  3708, rows on both modes). Friendly for 10 s, then hostile; his yell, Frost Shock, Aqua Jet, and the Silver Totem of
  Aquementas 11522 put into the victim's bags while he fights a player carrying the Book, eleven Silvery Claws and the Irontree
  Heart.
- `go_inconspicuous_landmark` (GO 142189, quest 2882 "Cuergo's Gold"): a use while 2882 is incomplete summons five treasure
  hunting pirates (three fixed, two random) that attack the user; one of them drops Cuergo's Key; the landmark locks itself for
  10 minutes.
- `npc_yehkinya` (Yeh'kinya 8579, quest 8181 "Confront Yeh'kinya"): at the reward of 8181 she says a line and runs an
  `npc_escortAI` path with no player: at point 1 she drops her weapons, casts 24085, takes display 1336 and flies, yells after
  3 s, flies to point 2 and is put back at her spawn.
- `go_slickwick_control_panel` (GOs 2020225-2020228, quests 41762 "A Deal Worth Taking", Alliance, and 41764 "Oil-Based
  Grievances", Horde): a gossip with one option per quest; the option credits the panel's objective to the user.
- `npc_custodian_of_timeAI` (`ts:226-340`): no `AddSC` entry registers it, so it is dead code (X1).

With them, the base data those hooks lean on: the templates, spawns, quests, relations, texts, the event 3708 summon, the
pirates' own EventAI rows and key loot, `script_waypoint` 8579, Kalke's Toolbox, and the follower and escort bases
(`ScriptedFollowerAI.cpp`, `ScriptedEscortAI.cpp`).

**Count:** 68 mechanic rows: M 35, E 15, U 18 (34 M read by a new card; W1 is a log read for the lab). **Cards: 7** new (`ts-`
prefix, none exist): ts-tooga, ts-tooga-lost, ts-aquementas, ts-cuergo, ts-yehkinya, ts-slickwick and ts-slickwick-horde. No old
card covers the module. **Rows today** (fork/1181dev **3acbc3331**, the base world and every dated update): Tooga, Aquementas
and Yeh'kinya have `ai_name` ''; no quest of the module has a `StartScript` or `CompleteScript`; nothing names 5955, 9453, 8579,
142189, 2020225-2020228, 1560, 2882, 4005, 8181, 41762 or 41764 in `creature_ai_events`, `creature_movement_template`,
`gameobject_use_generic_script`, `gossip_menu` or any script table, `sql/d6` or `sql/wip_updates` (event 3708 aside, which both
modes share). On a rows world **1560, 4005, 2882, 41762 and 41764 can never be completed**, and 8181 is rewarded with no scene.
**A rows wip package is needed** (R1, section 8.2; free ids **5500001-5500099**, the block for Tanaris; map event 5500090; quest
start script 1560 and quest end script 8181 under the quests' own ids). **D: 15** (rows wrong 8, open 2, module wrong 2,
accepted 0, equal on both 3). **Module defects: 10 items** (low 3, trivial 6, doc 1). **Rows defects: 1** (R1 high). **Lead
faction (4.1):** six cards play **One** (Tanaris is goblin and neutral, 41762 is Alliance), ts-slickwick-horde plays **Orko
alone** (41764 is Horde only).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-tanaris/` on fork/1181dev **3acbc3331**, read by `git show`. This worktree is tc/ts-sheet off fork
  tc/cards-new-way e7ab4c592. 750 + 22 lines of C++, the README and the conf:
  - `ts` = `src/tanaris.cpp` (750):
    - the header `ts:17-22` (SDComment: "Quest support: 1560, 4005, 10277, 10279(Special flight path), 2882. Noggenfogger
      vendor"); ContentData `ts:24-30` (names `npc_marin_noggenfogger`, which has no code); "Disgusting hack for slickwick oil
      pumps / Can likely be entirely db driven" `ts:38-41`.
    - the panels `ts:43-122`: the enum `ts:43-58`; the panel to objective map (Alpha..Delta = 0-3) `ts:60-70`; the open
      objective check `ts:72-87`; `GossipHello` `ts:89-100` ("<Sabotage the pump station.>", `GOSSIP_ICON_CHAT`,
      `GOSSIP_ACTION_INFO_DEF+1`, while the 41762 objective is open; "<Deactivate the buzzing control panel.>", `+2`, while the
      player has 41995 and the 41764 objective is open; `SEND_GOSSIP_MENU(2020225)`; returns true); `GossipSelect`
      `ts:102-122` (the same checks again, `CastedCreatureOrGO(entry, guid, 0)` for the user alone, `SendGameObjectCustomAnim`,
      the gossip always closed, returns true).
    - `mob_aquementasAI` `ts:124-223`: `Reset` `ts:147-156` (faction 35, switch timer 10000, Aqua Jet 5000, Frost Shock 1000,
      SendItem 0); `SendItem` `ts:158-170` (11169 x1, 11172 x11, 11173 x1 in the bags, 11522 nowhere, bank included; no quest
      check; the items are not taken); `Aggro` `ts:172-175` (yell -1000168); `UpdateAI` `ts:177-218` (faction 91 after 10 s, in
      combat or not; then only in combat: SendItem on a player victim at once and every 5 s while not friendly, Frost Shock
      15089 on the victim at 1 s then every 15 s, Aqua Jet 13586 on himself at 5 s then every 15 s, melee).
    - `npc_custodian_of_timeAI` `ts:226-340` (whispers -1000217..-1000230 on the waypoints, spell 34883 and
      `AreaExploredOrEventHappens(10277)` at point 24, a start on aura 34877 within 10 yd): no `Name` is registered for it;
      10277, 34877, 34883 and creature 20129 are absent from the world rows.
    - `npc_tooga` `ts:342-508`: the says -1000391 (thirst), -1000392 (worried); the post-event lines Tooga -1000393, Torta
      -1000394, Tooga -1000395, Torta -1000396, Tooga -1000397, Torta -1000398; the water point (-7032.66, -4906.20, -1.61),
      point id 1. `Reset` `ts:378-386` (speech 2500, post-event 1000, phase 0); `MoveInLineOfSight` `ts:388-406` (no victim,
      neither COMPLETE nor POSTEVENT, Torta within `INTERACTION_DISTANCE` 5: the leader with 1560 incomplete gets
      `GroupEventHappens(1560)`; `SetFollowComplete(true)`); `MovementInform` `ts:408-417` (at the water `SetFollowComplete()`);
      `UpdateFollowerAI` `ts:419-491` (the post-event every 5 s from 1 s after the arrival, phase 0 doing nothing, so the lines
      at about +6, +11, +16, +21, +26 and +31 s, the move to the water at +31; Torta missing or dead: `SetFollowComplete` at
      once; while following, `urand(0,50)` every 5 s: 10 the thirst line, 25 the worried line; melee with a victim);
      `QuestAccept` `ts:499-508` (`StartFollow(player, 290, quest)`, returns true).
    - `go_inconspicuous_landmark` `ts:510-630`: the enum's `GO_PIRATES_TREASURE` 142194 never used; the lock (a state and a
      600000 ms timer; `SetInUse` sets `GO_STATE_ACTIVE` and the in-use flag; `UpdateAI` resets both); `GOHello` `ts:563-629`
      (`CheckCanStartEvent`, then `SetInUse` before the quest check; with 2882 incomplete: 7899 at (-10119.85, -4068.36, 4.55),
      7901 at (-10109.80, -4054.45, 5.64), 7902 at (-10127.80, -4047.04, 4.50), and two of `urand(0,2)` among 7899 / 7901 /
      7902 at (-10113.95, -4040.48, 5.17) and (-10136.78, -4063.18, 4.79); each `TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT` 310000,
      `AttackStart(player)`, `SetRespawnDelay(350000)`; `if (x = ...)` assignments; returns true).
    - `npc_yehkinya` `ts:632-714`: `Reset` `ts:649-657` (`LoadEquipment(1315, true)`, display 7902, fly off, walk off);
      `WaypointReached(1)` `ts:659-673` (`LoadEquipment(0, true)`, timer 3000, cast 24085 on herself, display 1336,
      `SetFly(true)`, paused); `UpdateEscortAI` `ts:676-691` (unpause, `MonsterYell(-1108998, LANG_UNIVERSAL)`, timer 15000:
      a second yell only if the flight lasts over 15 s); `Point` `ts:647` unused; `QuestRewarded` `ts:698-714` (for 8181:
      `DoScriptText(-1108999)`, `Start(true, 0, nullptr, true)`; returns true for every quest).
  - `ldr` = `src/mod_zone_tanaris_loader.cpp` (22): `ldr:15` reads `mod-zone-tanaris.Enable`; `ldr:17` "[mod-zone-tanaris]
    disabled by mod-zone-tanaris.Enable -- no script registered"; `ldr:20` `AddSC_tanaris()`; `ldr:21` "[mod-zone-tanaris]
    Tanaris's scripts registered from the module".
  - the conf: `mod-zone-tanaris.Enable = 1`. The README `readme:15-16` says "the core gives the creatures their `ai_name`"
    (they have `ai_name` '', item 10). No other file in `src` or `modules` names these scripts.
- **Core** (fork/1181dev 3acbc3331):
  - `fai` = `src/game/AI/ScriptedFollowerAI.cpp`: `fai:119-145` `JustDied` (fails 1560 for the incomplete members of the
    group, or the leader); `fai:147-158` `JustRespawned` (the faction back); `fai:209-278` `UpdateAI` (no victim: COMPLETE and
    not POSTEVENT -> `DisappearAndDie`; the abort when there is no leader, no online group member within 100 yd (dead members
    count as present), a solo leader beyond 100 yd, or the leader's quest not incomplete while the follow is not COMPLETE; the
    abort is `OnEscortFailed(false)` and `DisappearAndDie`, **no quest fail**); `fai:314-351` `StartFollow` (refused with a
    victim; the faction, npc flags 0, `MoveFollow` at `PET_FOLLOW_DIST`); `fai:353-378` `GetLeaderForFollower` (a dead leader
    replaced by a living member within 100 yd, else none); `fai:380-398` `SetFollowComplete`. The core batch 2 branch
    (e80644c09) does not touch the follower base; it changes the escort base and the `CONDITION_ESCORT` group test.
  - `esc` = `src/game/AI/ScriptedEscortAI.cpp`: `esc:28` the player check every 1000 ms; `esc:30` the first move 2500 ms after
    the start; `esc:214-243` `IsPlayerOrGroupDeadOrAway` (no player: false, so Yeh'kinya never fails); `esc:245-305` the path's
    end (the quest giver flag back, `DisappearAndDie`, `Respawn` when instant); `esc:307-327` the lost check; `esc:332-349`
    `ResetEscort` (its X-as-Z bug fixed by 04b0c6e94, an ancestor of 1181dev; no module escort reaches it); `esc:466-527`
    `Start` (npc flags 0, `SetWalk(!run)`).
  - `go` = `src/game/Objects/GameObject.cpp`: `go:1555-1603` `Use` (the AI's `OnUse`, then the `gameobject_use_generic_script`
    rows, a handled flag returning, then `OnGameObjectUse`); `go:1641-1655` the questgiver case (`OnGossipHello`, else
    `PrepareGossipMenu(gossipID)`); `go:1742-1812` the goober default; `go:1323-1395` `ActivateToQuest` (the interact-cond
    flag: a questgiver GO by `HasQuestForGO`, a goober by its `questId` incomplete); `go:1278-1284` the GM visibility.
  - `pl` = `src/game/Objects/Player.cpp`: `pl:15004-15022` the accept (the hook's return ignored, the `StartScript` always
    runs); `pl:15325-15338` the reward (the `CompleteScript` skipped when the hook returns true); `pl:16214-16284`
    `CastedCreatureOrGO` (needs `ReqSpell` = the spell id, 0 here); `pl:16287-16340` `TalkedToCreature` (skips GO objectives);
    `pl:21743-21777` `HasQuestForGO`.
  - `sc` = `src/game/Maps/ScriptCommands.cpp`: `sc:3500-3517` `QUEST_CREDIT` 83 (calls `TalkedToCreature`, so it **cannot
    credit a GO objective**); `sc:1632-1634` `MOVEMENT` 20 supports `FOLLOW_MOTION_TYPE`.
  - `sm` = `src/game/ScriptMgr.cpp`: `sm:3648-3670` the quest start / end script loaders; `sm:4751` `OnGossipHello(GO)`;
    `sm:4890` `OnQuestAccept`; `sm:5030` `OnQuestRewarded`; `sm:5139` `OnGameObjectUse`.
  - `cr` = `src/game/Objects/Creature.cpp`: `cr:1984-2003` `LoadEquipment` (0 with force clears the slots; an unknown entry
    does nothing); `cr:490-560` `InitEntry` loads the template's equipment; `cr:903-907` `UpdateEntry` only on an entry change;
    `cr:2289-2307` `Respawn` does not reload the equipment.
- **Rows** (base `sql/base/tw_world_*.sql` and `sql/database_updates/world/`, on 3acbc3331):
  - `ct:117-119` the creature templates as dumped, `cre:58` the creature spawns, `tw_world_gameobject.sql:56/59` the GO
    spawns, `got:72`, `qt:167-169`, `st:52` (`script_texts`), `bt:49-50` (`broadcast_text`), `swp:44` (`script_waypoint`),
    `es:58` (`event_scripts`), `aie:52`, `cs:127`, the relations `:39`, `gm:41` (`gossip_menu`), `ft:51`.
  - `w0510` = `20260510092659_world.sql` (templates: 5955 `:6757`, 6015 `:6796`, 8579 `:7916`, 9453 `:8208`, the pirates
    `:7633`, `:7635`, `:7636`); `w0507` = `20260507165648_world.sql` (quests: 41762 `:517`, 41764 `:519`, 1560 `:2345`, 2882
    `:2703`, 4005 `:3026`, 4788 `:3252`, 8181 `:4313`); `w0507r` = `20260507184157_world.sql` (relations: Tooga gives 1560
    `:8072`, Torta ends 1560 `:1865`, Yeh'kinya ends 8181 `:2472`, Ironboot 10460 gives 8181 `:8881`, the Shady Individual 62684
    gives and ends 41762 `:11702` / `:5751`, the chest 142194 ends 2882 `:12110`); `w0508` = `20260508192404_world.sql` (the
    landmark `:4164`, the chest `:4166`, the panels `:20875-20878`); `w0511` = `20260511053220_world.sql` (the key loot
    `:246232`, `:246349`, `:246381`); `w0513` = `20260513084003_world.sql:639` (faction 1682); `w0516` =
    `20260516210743_world.sql:4403-4407` (8181's previous quest 4788); `w0619a` = `20260619123444_world.sql:290-305` (the panel
    objectives); `w0619` = `20260619155101_world.sql` (Kalke 62627 `:97`, the Workers 62619 `:89`, the 41764 relations `:306` /
    `:219`, the panel spawns `:718-721`, Kalke's Toolbox `:723`, flags 36 `:736-748`, the script names `:931-932`, npc_text
    2020225 `:889-928`); `w0718` = `20260718120125_world.sql:290-299` (4005's source items).

## 1. Inventory

### 1.1 Units, objects, quests (map 1)

| Id | What | Rows |
|---|---|---|
| 5955 Tooga | faction 35, npc flags 2, run 1.14286, `flags_extra` can assist, `ai_name` '', 'npc_tooga'; spawn 22831 at (-8398.58, -3858.42, 11.93), wander 20, respawn 300 | `w0510:6757`, `cre:58` |
| 6015 Torta | Tooga's wife, ends 1560; spawn 23269 at (-7056.02, -4812.75, 0.79) (a second spawn 2578574 is on map 451, not Tanaris) | `w0510:6796`, `cre:58` |
| 9453 Aquementas | faction 14, no spell list, `ai_name` '', 'mob_aquementas'; no spawn: event 3708 summons him at (-8170.74, -5078.13, 15.83) for 300 s (timed or dead) | `w0510:8208`, `es:58` |
| 7899 / 7901 / 7902 | Treasure Hunting Pirate / Swashbuckler / Buccaneer, level 44-45, faction 16, EventAI aggro events 789901 / 790101 / 790201 (broadcast 3931 / 3932), spell lists 78990 (Strike 11976), 79010 (Disarm 6713), 79020 (Strike); each drops Cuergo's Key 9275 for the quest (-100) | `w0510:7633-7636`, `aie:52`, `cs:127`, `w0511` |
| 8579 Yeh'kinya | npc flags 3, equipment 8579 (2705), run 1.14286, `ai_name` '', 'npc_yehkinya'; spawn 23270 at (-6903.4, -4840.94, 8.46), respawn 30; gossip 50408 | `w0510:7916`, `cre:58`, `gm:41` |
| 10460 Prospector Ironboot | gives 8181; spawn 23449 at (-6981.96, -4833.08, 7.87), about 80 yd from Yeh'kinya | `cre:58`, `w0507r:8881` |
| 62684 Shady Individual | gives and ends 41762; spawn 2590840 at (-7176.47, -3741.38, 8.47) | `w0619`, `w0507r` |
| 62627 Chief Engineer Kalke | gives and ends 41764, faction 1682; spawn 2590613 at (-9225.12, -1896.00, 131.11) | `w0619:97`, `w0619:306` |
| 62619 Slickwick Worker / 62612 Animated Oil | faction 1682 (hostile to the Alliance) / 14 (hostile to all), around the pumps | `w0619:89`, `w0513:639` |
| GO 142189 Inconspicuous Landmark | goober, flags 4 (interact-cond), data0 43, `questId` 2882, autoclose 19660800 (300 s), 'go_inconspicuous_landmark'; spawn 230924 at (-10119.7, -4052.46, 5.33) | `w0508:4164`, `tw_world_gameobject.sql:56` |
| GO 142194 Pirate's Treasure! | questgiver chest, flags 4, ends 2882; spawn 399472 at (-10118.8, -4052.89, 5.38), next to the landmark | `w0508:4166`, `w0507r:12110` |
| GOs 2020225-2020228 Control Panel Alpha..Delta | questgiver, flags 36 (interact-cond + no despawn), data3 0, 'go_slickwick_control_panel'; at (-9515.34, -2062.75, 121.54), (-9390.39, -2020.92, 123.82), (-9430.09, -1941.62, 128.51), (-9379.01, -1879.19, 128.56) | `w0508:20875-20878`, `w0619:718-721`, `:736-748`, `:931-932` |
| GO 2020254 Kalke's Toolbox | chest, lock 43, loot 2020254 = 41995 at 100 %; at (-9859.92, -2176.43, 27.97) | `w0619:723` |
| 1560 Tooga's Quest | races 0, `LimitTime` 1800, `SpecialFlags` 2 (event), `QuestFlags` 2 | `w0507:2345` |
| 4005 Aquementas | races 0, previous 4084, `ReqItemId1` 11522; source items 11169, 11172, 11173 | `w0507:3026`, `w0718` |
| 2882 Cuergo's Gold | races 0, `ReqItemId1` 9275; started by item 9254 Cuergo's Treasure Map | `w0507:2703` |
| 8181 Confront Yeh'kinya | races 0, previous 4788 "The Final Tablets", no objective, `QuestFlags` 8 | `w0507:4313`, `w0516` |
| 41762 A Deal Worth Taking | races 589 (Alliance), objectives -2020225..-2020228 x1 | `w0507:517`, `w0619a` |
| 41764 Oil-Based Grievances | races 434 (Horde), the same four objectives | `w0507:519`, `w0619a` |

Items: 11169 Book of Aquor (spell 13978, charges 0, max 1), 11172 Silvery Claws, 11173 Irontree Heart, 11522 Silver Totem of
Aquementas (max 1), 9254 Cuergo's Treasure Map, 9275 Cuergo's Key, 41995 Kalke's Energy Regulator.

Texts (`st:52`, `bt:49-50`; every broadcast row has chat type 0, the type comes from the C++ or the script command):

| Script text | Module text | Broadcast text |
|---|---|---|
| -1000168 (yell) | "Who dares awaken Aquementas?" | 5465, identical |
| -1000391 | "I'm Thirsty." | none |
| -1000392 | "Torta must be so worried." | 2228, identical |
| -1000393 | "Torta, my love! I have returned at long last." | 2137, identical |
| -1000394 | "You have any idea how long I've been waiting here? ..." | 2138, identical |
| -1000395 | "My dearest Torta. I have been gone for so long. ..." | 2139 has "Torta," |
| -1000396 | "Enough with the rambling. I am starving! ..." | 2140, identical |
| -1000397 | "Yes Torta. Whatever your heart desires..." | none |
| -1000398 | "And try not to get lost this time..." | 2145 has four dots |
| -1108998 (yelled by `MonsterYell`) | "Blood and souls for Hakkar! HAHAHAH!" | 10457, identical |
| -1108999 | "It is true. The wheels of doom now turn, inevitably, toward the true return of Hakkar!" | none |

The texts are benilla's as dumped and unverified in the client (7.5).

### 1.2 The way in and the way

- Tooga stands in south-west Tanaris at (-8398.58, -3858.42), wandering 20 yd; Torta is about 1650 yd north-east at
  (-7056.02, -4812.75). The straight line passes 38 hostile spawns within 40 yd (5616 x12, 5615 x9, 5420 x5, 5423 x5, 5426 x3,
  5422 x2, 5419, 5429); Blisterpaw Hyenas 5426 stand 20-25 yd from Tooga's spawn and Glasshide Gazers 5420 nearby; Scorpid
  Hunters 5422 are 40-60 yd from Torta and the port's Gadgetzan Bruisers 9460 stand near her. The way is not the straight line:
  the card walks legs on open ground (7.1).
- The circle of stones (the Book's place) at (-8170.74, -5078.13, 15.83): no hostile spawn near it.
- The landmark at Lost Rigger Cove (-10119.7, -4052.46): Surf Gliders 5431 (faction 14) about 65 yd away.
- Yeh'kinya on the port's pier at (-6903.4, -4840.94); her path (`swp:44`): point 0 her spawn, point 1 (-6909.69, -4840.58,
  8.3), 6.3 yd away, point 2 (-6914.06, -4926.77, 28.71), 88.7 yd from point 1 and 20 yd up; no waits.
- The Slickwick pumps (the four panels within about 200 yd of each other, Kalke 160-300 yd away, the toolbox 380 yd south-west
  of panel Alpha): Workers 62619 and Animated Oil 62612 around them (6.9).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); "Script not found" lines for the five names | the world log at start: a log read for the lab (6.10) | M | n/a | none |
| W2 | the AI of Tooga, Aquementas and Yeh'kinya | the module classes (`npc_toogaAI`, `mob_aquementasAI`, `npc_yehkinyaAI`) | `AggressorAI` today (`ai_name` ''); `CreatureEventAI` after R1 | `.npc aiinfo` on the subject in the Setup, the reply waited for: the module class on i1 / i2 / w2, `AggressorAI` or `CreatureEventAI` on i3 / w1 | M | n/a (the proof) | ts-tooga, ts-tooga-lost, ts-aquementas, ts-yehkinya |
| W3 | the module unloaded while running | a creature already spawned keeps the C++ AI; the GO hooks go at once | the rows from the next use, accept or respawn | none: `module unload` is a console command | U | D14 | none |

The GO-only cards (ts-cuergo, ts-slickwick, ts-slickwick-horde) have no creature of the module to read: the pirates have
EventAI on both modes. They take the mode from the run's world, recorded in their header, plus a lab question (7.7): whether
`.gobject info` or `.gobject target` prints the GO's script name and whether it answers.

### 1.4 Tooga, "TG" (quest 1560)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TG1 | at the accept his faction goes to 290 and his npc flags to 0 | `ts:499-508`, `fai:314-351` | none (R1) | Accept: `.npc info` with him selected at acc+1: "Faction: 290." and "npcFlags: 0." | M | D1 | ts-tooga, ts-tooga-lost |
| TG2 | he follows the player | `fai:314-351` (`MoveFollow` at `PET_FOLLOW_DIST`) | none: he keeps wandering (R1) | Walk: at each leg's end, `.gps` on him within 6 yd of One | M | D1 | ts-tooga |
| TG3 | while following, every 5 s, `urand(0,50)`: 10 the thirst line, 25 the worried line (2/51 each) | `ts:466-482` | none (R1) | recorded: any "I'm Thirsty." / "Torta must be so worried." in the walk; never judged (random) | U | D11 | ts-tooga (recorded) |
| TG4 | monsters attack him (faction 290) | `ts:499-508` | R1 the same faction | none: the walk avoids them; any `attack start by <entry> on Tooga` recorded | E | = | none |
| TG5 | he melees a victim | `ts:490` | `AggressorAI` / EventAI melee | none | E | = | none |
| TG6 | he joins a fight within reach of the player (`flags_extra` can assist) | `fai` (`AssistPlayerInCombat`) | R1: ASSIST_UNIT on the leader's foe | none: no fight is wanted on the way | U | D4 | none |
| TG7 | Torta within 5 yd, no victim: 1560 complete for the leader's group | `ts:388-406` | none: 1560 can never be completed (R1) | Arrive: `.quest status 1560` with One selected: "[COMPLETE]" within a+0..a+3 of the arrival mark | M | D2 | ts-tooga |
| TG8 | the six lines, Tooga / Torta in turn, at about +6, +11, +16, +21, +26, +31 s | `ts:419-464` | none (R1) | Talk: the monster-say record holds 2137 (Tooga) in a+4..a+9, 2138 (Torta) in a+9..a+14, the module 2139 (Tooga) in a+14..a+19, 2140 (Torta) in a+19..a+24, "Yes Torta. Whatever ..." (Tooga) in a+24..a+29, the module 2145 (Torta) in a+29..a+34 | M | D2 | ts-tooga |
| TG9 | at +31 he walks to the water (-7032.66, -4906.20) and vanishes on arrival | `ts:408-417`, `fai:209-278` | none (R1) | Water: `gone 5955` in a+33..a+90 (96 yd at his gait, 7.1); a `.gps` read of him on the way 20 yd closer to the point | M | D2 | ts-tooga |
| TG10 | he respawns at his spawn after 300 s | `fai:147-158`, spawn 300 | R1 the same despawn | none: the card does not wait 300 s | U | = | none |
| TG11 | the solo leader beyond 100 yd: he vanishes, **1560 is not failed** | `fai:209-278` | none (R1) | Away: `gone 5955` within 10 s after One is 110 yd away; `.quest status 1560` "[INCOMPLETE]" at the end | M | D3 | ts-tooga-lost |
| TG12 | the leader's 1560 no longer incomplete (abandoned, timed out): he vanishes | `fai:209-278` | none (R1) | none: covered by the same abort as TG11 | U | D3 | none |
| TG13 | his death fails 1560 for the group | `fai:119-145` | none (R1: DEATH -> FAIL_QUEST) | none: a GM kill of a friendly unit is a shortcut | U | D4 | none |
| TG14 | the group rule: a dead member counts as present, a dead leader is replaced by a living member within 100 yd | `fai:209-278`, `fai:353-378` | R1 by `CONDITION_ESCORT` with the group flag (D10) | none: no group card (DECISIONS 4) | U | D10 | none |
| TG15 | Torta missing or dead at the arrival: complete at once | `ts:429-436` | none | none: Torta does not die in town | U | = | none |
| TG16 | the accept while he fights: no follow | `fai:314-351` | R1 ends the start script in combat | none: nothing fights him at his spawn after the Setup | U | = | none |
| TG17 | the 30 minute limit | `LimitTime` 1800 (core) | the same | none: the card needs about 6 minutes | E | = | none |
| TG18 | the turn-in at Torta | `w0507r:1865` | the same | Turn-in: the reward dialog, `.quest status 1560` reads rewarded | E | = | ts-tooga (a step) |

### 1.5 Aquementas, "AQ" (quest 4005)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AQ1 | the Book of Aquor at the circle summons him (event 3708, 3 s) | `es:58` (rows on both) | the same rows | Summon: `seen 9453` in u+2..u+6 after the Book's use | M | = | ts-aquementas |
| AQ2 | faction 35 at the spawn | `ts:147-156` | 14 (the template, hostile at once) (R1) | Summon: `.npc info` with him selected at s+1: "Faction: 35." | M | D5 | ts-aquementas |
| AQ3 | faction 91 after 10 s, so he attacks | `ts:179-188` | none (R1: a 10 s step) | Turn: "Faction: 91." at s+12; `attack start by 9453 on` One in s+10..s+16 | M | D5 | ts-aquementas |
| AQ4 | his aggro yell | `ts:172-175`, `bt` 5465 | none (R1) | Turn: 5465 in the monster-yell record within 2 s of the attack start | M | D5 | ts-aquementas |
| AQ5 | the totem while he fights a player with all the items | `ts:158-170`, `ts:192-201` | none: 4005 can never be completed (R1) | Totem: `GetItemCount(11522)` 1 within c+0..c+3 of the attack start; `.quest status 4005` "[COMPLETE]" | M | D5 | ts-aquementas |
| AQ6 | ten claws: no totem | `ts:158-170` | none | First: `GetItemCount(11522)` 0 at c+8 with ten claws in the bags | M | D5 | ts-aquementas |
| AQ7 | Frost Shock 15089 on the victim 1 s into combat, then every 15 s | `ts:203-208` | none (R1 timer) | First: a combat-log "Frost Shock" by Aquementas on One in c+0..c+3, the second in c+15..c+18 | M | D5 | ts-aquementas |
| AQ8 | Aqua Jet 13586 on himself 5 s into combat, then every 15 s | `ts:210-215` | none (R1 timer) | First: "Aqua Jet" in c+4..c+7 | M | D5 | ts-aquementas |
| AQ9 | the totem not given twice (bags and bank checked) | `ts:160-163` | R1 the same condition | none: max 1 and the bank check | E | = | none |
| AQ10 | an evade resets faction 35 and the 10 s switch | `ts:147-156` | R1 EVADE | none: One does not leave the fight | U | = | none |
| AQ11 | he despawns at 300 s or at death | `es:58` | the same rows | none: he dies in the card | E | = | none |
| AQ12 | he melees | `ts:217` | the same | none | E | = | none |

### 1.6 The landmark, "LM" (quest 2882)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LM1 | a use with 2882 incomplete summons five pirates (three fixed, two random) | `ts:563-629` | none: the goober default only (`go:1742-1812`, no event); 2882 can never be completed (R1) | Use: five `seen` of 7899 / 7901 / 7902 in u+0..u+3, entries recorded | M | D6 | ts-cuergo |
| LM2 | each attacks the user | `ts:563-629` (`AttackStart`) | none (R1: ATTACK_START) | Fight: five `attack start by 789x/790x on` One in u+0..u+5 | M | D6 | ts-cuergo |
| LM3 | their own aggro lines | `aie:52` (rows on both) | the same | recorded: any 3931 / 3932 in u+0..u+8 (chance per event) | M | = | ts-cuergo (recorded) |
| LM4 | each drops Cuergo's Key for the quest | `w0511` (rows on both) | the same | Loot: `GetItemCount(9275)` 1 after the first corpse's loot; `.quest status 2882` "[COMPLETE]" | M | = | ts-cuergo |
| LM5 | the chest takes the quest in | `w0507r:12110` | the same | Turn-in: the chest's reward dialog, `.quest status 2882` reads rewarded | M | = | ts-cuergo |
| LM6 | the 10 minute lock (state active, in use) | `ts:522-562` | R1 the same lock | recorded: a second use at u+4 gives no sixth pirate (the client may not send it, 7.6) | U | = | ts-cuergo (recorded) |
| LM7 | the lock is set before the quest check | `ts:563-573` | R1 copies it | none: without 2882 incomplete the client cannot use the goober (`go:1323-1395`) | U | = | none |
| LM8 | the summons vanish 310 s out of combat | `ts:563-629` | R1 the same despawn type | none: they die in the card | U | = | none |
| LM9 | the random pair | `urand(0,2)` | R1 uniform picks | recorded: the entries of the five | U | = | ts-cuergo (recorded) |
| LM10 | `SetRespawnDelay(350000)` on a summon | `ts:563-629` | not copied | none: no effect on a temporary summon | E | = | none |
| LM11 | the landmark is usable only with 2882 incomplete | `go:1323-1395` (core, both modes) | the same | none | E | = | none |

### 1.7 Yeh'kinya, "YK" (quest 8181)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| YK1 | at the reward of 8181 she says "It is true. The wheels of doom ..." | `ts:698-714` | none (R1) | Reward: the line in the monster-say record in r+0..r+3 | M | D7 | ts-yehkinya |
| YK2 | her npc flags go to 0 | `esc:466-527` | none: "npcFlags: 3." stays (R1) | Reward: `.npc info` at r+1 "npcFlags: 0." | M | D7 | ts-yehkinya |
| YK3 | she runs to point 1, 2.5 s after the start | `esc:30`, `swp:44` | none (R1) | Run: `.gps` on her within 2 yd of (-6909.69, -4840.58) in r+2..r+8, mark p1 | M | D7 | ts-yehkinya |
| YK4 | at point 1 she casts 24085 on herself | `ts:659-673` | none (R1) | Point: a combat-log or wire cast of 24085 by her in p1-1..p1+2; recorded if the client shows none (7.4) | M | D7 | ts-yehkinya |
| YK5 | display 1336, fly, the weapons cleared | `ts:659-673` | none (R1) | none judged: no client call reads an NPC's display or weapons; a shot at p1+2 for eyes | U | D7 | ts-yehkinya (shot) |
| YK6 | 3 s later she yells "Blood and souls for Hakkar! HAHAHAH!" | `ts:676-691`, `bt` 10457 | none (R1) | Yell: 10457 in the monster-yell record in p1+2..p1+5 | M | D7 | ts-yehkinya |
| YK7 | she flies to point 2 | `swp:44` | none (R1) | Fly: `.gps` on her with z above 20 in p1+5..p1+18 | M | D7 | ts-yehkinya |
| YK8 | at the end she vanishes and is back at her spawn at once | `esc:245-305` | none (R1) | End: `gone 8579` then `seen 8579` within 2 s in p1+8..p1+25, mark e; `.gps` on her within 2 yd of (-6903.4, -4840.94) at e+2 | M | D7 | ts-yehkinya |
| YK9 | her npc flags 3 back | `esc:245-305` | the template | End: `.npc info` at e+2 "npcFlags: 3." | M | D7 | ts-yehkinya |
| YK10 | a second yell if the flight lasts over 15 s | `ts:676-691` | R1 one yell | none: the flight takes about 11 s (item 5) | U | = | none |
| YK11 | the weapons stay cleared after the respawn | `cr:2289-2307`, `ts:649-657` (item 2) | R1 per DECISIONS 5 | none judged: a shot at e+2 for eyes | U | D12 | ts-yehkinya (shot) |
| YK12 | the hook returns true, so a `CompleteScript` would be skipped | `ts:698-714`, `pl:15325-15338` | none exists today | none: R1's end script is gated anyway (1.9) | E | = | none |
| YK13 | her gossip 50408 and Ironboot's accept | `gm:41`, `w0507r:8881` | the same | none (base data; the accept is the card's Setup way) | E | = | none |

### 1.8 The Slickwick panels, "SW" (quests 41762, 41764), and the rest, "X"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SW1 | the panel's gossip offers "<Sabotage the pump station.>" while the 41762 objective is open, over npc_text 2020225 | `ts:89-100`, `w0619:889-928` | none: data3 0, no menu (R1) | Click: `GetGossipOptions()` holds the option text, one option | M | D8 | ts-slickwick |
| SW2 | the option credits the panel's objective to the user | `ts:102-122`, `pl:16214-16284` | none (R1 needs a core change, D9) | Select: the quest log's objective "n/1" for this panel within 2 s | M | D8 | ts-slickwick |
| SW3 | the gossip closes | `ts:102-122` | none (R1) | Select: `GossipFrame:IsShown()` false at s+1 | M | D8 | ts-slickwick |
| SW4 | four panels: the quest is complete | the quest's four objectives | none (R1) | End: `.quest status 41762` "[COMPLETE]" | M | D8 | ts-slickwick, ts-slickwick-horde (41764) |
| SW5 | without Kalke's Energy Regulator the 41764 option is not offered | `ts:89-100` | none | No-item: the gossip has no "<Deactivate ...>" option (zero options) | M | D8 | ts-slickwick-horde |
| SW6 | with the regulator the option credits the 41764 objective | `ts:102-122` | none (R1, D9) | Select: the objective "n/1" | M | D8 | ts-slickwick-horde |
| SW7 | a panel is usable only while its own objective is open | `go:1323-1395`, `pl:21743-21777` (core, both modes) | the same | none: a done panel is not clickable on both | E | = | none |
| SW8 | the credit goes to the user alone; the regulator is not taken | `ts:102-122` | R1 the same | none: solo cards | E | = | none |
| SW9 | the panel's custom anim | `ts:102-122` | R1 PLAY_CUSTOM_ANIM | recorded: a shot at s+0 | U | = | ts-slickwick (shot) |
| X1 | the Custodian of Time | `ts:226-340`, not registered | nothing (no 20129, no 10277) | none: dead code (item 9) | E | = | none |
| X2 | Marin Noggenfogger in ContentData | `ts:24-30`, no code | his vendor rows | none: a comment (item 10) | E | = | none |

### 1.9 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | Tooga's accept | faction 290, npc flags 0, the follow | nothing | **rows wrong** (R1) | TG1, TG2 |
| D2 | the arrival | 1560 complete for the group, the six lines, the water, gone | nothing: 1560 can never be completed | **rows wrong** (R1) | TG7, TG8, TG9 |
| D3 | the lost player | he vanishes, 1560 kept | nothing | **rows wrong** (R1) | TG11 (TG12) |
| D4 | his death and assist | 1560 failed; he joins the player's fight | nothing | **rows wrong** (R1) | none (TG6, TG13 U) |
| D5 | Aquementas | friendly 10 s, the yell, the totem, Frost Shock, Aqua Jet | hostile at once, melee, no totem: 4005 can never be completed | **rows wrong** (R1) | AQ2-AQ8 |
| D6 | the landmark | five pirates on the user | nothing: no key, 2882 can never be completed | **rows wrong** (R1) | LM1, LM2 |
| D7 | Yeh'kinya's scene | the say, the run, the cast, the flight, the yell, the blink home | nothing: 8181 rewarded with no scene | **rows wrong** (R1) | YK1-YK9 |
| D8 | the panels | the options and the credit | no option: 41762 and 41764 can never be completed | **rows wrong** (R1) | SW1-SW6 |
| D9 | the panel credit by rows | `CastedCreatureOrGO` | `QUEST_CREDIT` 83 credits creature objectives only (`sc:3500-3517`, `pl:16287-16340`) | **open** (DECISIONS 1) | SW2, SW4, SW6 |
| D10 | the follower group rule | dead members count, a dead leader replaced | `CONDITION_ESCORT` with the group flag: the core's group test | **open** (DECISIONS 4) | none (TG14 U) |
| D11 | Tooga's line odds | 2/51 each per 5 s | R1 a whole percent | **module wrong** (item 4, DECISIONS 2) | TG3 (recorded) |
| D12 | Yeh'kinya's weapons after her scene | cleared for good | R1 per DECISIONS 5 | **module wrong** (item 2, DECISIONS 5) | YK11 (shot) |
| D13 | the rows on a C++ world | the module's AI and hooks | R1's rows inert or ended at once (1.10) | **equal on both** by design | 1.10 |
| D14 | the module unloaded at run time | a spawned creature keeps the C++ AI | the rows from the next use / accept / respawn | **equal on both** by design | W3 |
| D15 | the shared rows | event 3708, the pirates' EventAI, spells and key loot, the chest, the relations | the same rows | **equal on both** | AQ1, LM3, LM4, LM5 |

### 1.10 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 5955, 9453, 8579 ('' today, 'EventAI' after R1) | no | the script's `GetAI` comes first; `.npc aiinfo` prints the class |
| R1's `creature_ai_events` for 5955 and 9453 | no | no `CreatureEventAI` is made for them |
| R1's `quest_template.StartScript` 1560 and `quest_start_scripts` 1560 | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` whatever the hook returned (`pl:15004-15022`); R1's first step ends the script when a C++ script answers to Tooga (SCRIPT_LOADED 62) |
| R1's `quest_template.CompleteScript` 8181 and `quest_end_scripts` 8181 | no | the C++ hook returns true, so the `CompleteScript` is skipped (`pl:15325-15338`); gated by SCRIPT_LOADED as well |
| R1's `gameobject_use_generic_script` 142189 | **yes, unless gated** | it runs before `OnGameObjectUse` (`go:1555-1603`); its condition is SCRIPT_LOADED reversed, so on a C++ world it is not met, not handled, and the C++ runs |
| R1's panel `data3` = gossip menu 5500080 | no | the questgiver case calls `OnGossipHello` first and the C++ returns true (`go:1641-1655`) |
| R1's `creature_movement_template` 8579 | no | read only by START_WAYPOINTS from R1's gated end script |
| R1's map event 5500090 and the broadcast texts | no | the event is started only by the gated start script; a text row alone does nothing |

Verdict: nothing doubles once R1 carries the gates.

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` and every `test-cases/**` card on fork/tc/cards-new-way for Tanaris, Gadgetzan,
Steamwheedle, Lost Rigger, Tooga, Torta, Aquementas, Aquor, Cuergo, Yeh'kinya, Slickwick, Kalke, Custodian, Noggenfogger and
the ids 5955, 6015, 9453, 8579, 10460, 7899, 7901, 7902, 142189, 142194, 2020225-2020228, 1560, 2882, 4005, 8181, 41762, 41764.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| `b294p9`, `b294pc9` (flat) | Naxxramas cards that cite `Spell.cpp:7899` | **keep**, not this module's | "7899" is a line number |
| the Black Morass cards | they stand on Tanaris coordinates (the Caverns of Time) | **keep**, not this module's | another module |
| `test-cases/Feralas/SHEET.md` | names Yeh'kinya's Bramble | **keep**, not this module's | other content |

No card covers this module. Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (15): TG4, TG5 (the same faction and melee on both), TG17 (core timer), TG18 (the turn-in, read as a step), AQ9 (the
  same condition), AQ11, AQ12, LM10 (no effect), LM11 (core), YK12, YK13 (base data), SW7 (core), SW8 (solo), X1 (dead code), X2
  (a comment).
- **U** (18):
  - W3: `module unload` is a console command.
  - TG3: random; recorded. TG6: no fight wanted on the way. TG10: a 300 s wait. TG12: the same abort as TG11.
  - TG13: his death needs a GM kill of a friendly unit (a shortcut) or a fight lost on purpose.
  - TG14: needs a group with a dead member; no group card (DECISIONS 4). TG15: Torta does not die in town. TG16: nothing
    fights him at his spawn after the Setup.
  - AQ10: One does not leave the fight.
  - LM6: the client may not send a use of an in-use goober; recorded. LM7: without the quest the client cannot use it. LM8: a
    310 s wait. LM9: random; recorded.
  - YK5, YK11: no client call reads an NPC's display or weapons; shots for eyes. YK10: the flight is shorter than 15 s.
  - SW9: a custom anim has no client read; a shot.
- **M without a card** (1): W1, a log read for the lab (6.10).

## 4. Party

- **One alone** for six cards and **Orko alone** for ts-slickwick-horde (`group = false`, no `companion`).
- `.god on` in each Setup.
- GM only for the Setup and the reads: `.gm on/off`, `.god on`, `.go creature`, `.go xyz`, `.additem`, `.quest add`, `.npc
  aiinfo`, `.npc info`, `.quest status`, `.gps`, and the named FALLBACKs (`.aoedamage`, `.go xyz`, `.cast`, `.additem`). The
  accepts, the walk, the uses, the gossips, the fights, the loot and the turn-ins are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction | For One (Alliance) | For Orko (Horde) |
|---|---|---|---|---|
| Tooga 5955 / Torta 6015 | follower / ender | 35 (290 while following) | friendly; 1560 for all races | the same |
| Aquementas 9453 | the 4005 subject | 35 then 91 | friendly, then hostile | the same |
| the pirates 7899 / 7901 / 7902 | the 2882 summons | 16 | hostile | hostile |
| Yeh'kinya 8579 / Ironboot 10460 | 8181 ender / giver | as their templates (6.1) | friendly; 8181 for all races | the same |
| Shady Individual 62684 | 41762 giver | as its template | gives 41762 (races 589) | no quest |
| Kalke 62627, Workers 62619 | 41764 giver, the pumps' crew | 1682 | hostile | friendly; Kalke gives 41764 (races 434) |
| Animated Oil 62612 | around the pumps | 14 | hostile | hostile |

Lead faction: **One** (Alliance) for ts-tooga, ts-tooga-lost, ts-aquementas, ts-cuergo and ts-yehkinya (neutral goblin
content, every race takes the quests: One is the default) and for ts-slickwick (41762 is Alliance only); **Orko alone** for
ts-slickwick-horde (41764 is Horde only, Kalke and the Workers are Horde friendly).

## 5. Card plan (7 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| ts-tooga | `Toogas-Quest` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Walk (legs); Arrive; Talk; Water; Turn-in | W2, TG1, TG2, TG7, TG8, TG9 (TG18 a step) | about 7 min |
| ts-tooga-lost | `Toogas-Quest` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; End | W2, TG1, TG11 | about 1 min |
| ts-aquementas | `Aquementas` | One | i1 / i2 / w2 | i3 / w1 | Setup; First (ten claws); Kill; Second (eleven); Totem | W2, AQ1-AQ8 | about 3 min |
| ts-cuergo | `Cuergos-Gold` | One | i1 / i2 / w2 | i3 / w1 | Setup; Map; Use; Fight; Loot; Turn-in | LM1-LM5 (LM3, LM6, LM9 recorded) | about 2 min |
| ts-yehkinya | `Confront-Yehkinya` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Walk; Reward; Run; Point; Yell; Fly; End | W2, YK1-YK4, YK6-YK9 | about 2 min |
| ts-slickwick | `Slickwick-Oil-Rig` | One | i1 / i2 / w2 | i3 / w1 | Setup; Alpha; Beta; Gamma; Delta; End | SW1-SW4 | about 3 min |
| ts-slickwick-horde | `Slickwick-Oil-Rig` | Orko alone | i1 / i2 / w2 | i3 / w1 | Setup; No-item; Toolbox; Alpha..Delta; End | SW4, SW5, SW6 | about 4 min |

One card per subject for both modes: no `-cpp` twin. The creature cards tell the modes apart by W2 in the Setup; the GO cards
by the run's world (1.3). The checks the rows do not meet today carry a per-world `expect_fail` on i3 / w1 naming R1; the panel
credits (SW2, SW4, SW6) also name the core change of DECISIONS 1 until it is in. No check reads a module defect of 8.2: those are
recorded (TG3, YK11), not expect-failed.

Expected:
- every card green on C++.
- **Red on rows** today at the first subject check: ts-tooga and ts-tooga-lost at Accept (TG1: "Faction: 35."), ts-aquementas at
  Summon (AQ2: "Faction: 14."), ts-cuergo at Use (LM1: no pirate), ts-yehkinya at Reward (YK1, YK2), ts-slickwick at Alpha (SW1:
  no option), ts-slickwick-horde at Alpha after the regulator (SW6); each expect-failed on i3 / w1 by R1. AQ1 (the summon) green on
  both. The later steps "nelze posoudit" by their premise. SW5 green on both today (no option on rows either), but read for the
  C++ reason only after R1.
- Green after R1 (and the panel credits after the core change).

**Split across worlds:** yes; map 1 is per world, so the cards of two worlds share nothing. **Within one world:** ts-tooga-lost
first, then ts-tooga at least 300 s later (he respawns after his despawn); ts-cuergo once per 10 minutes per world (the lock);
the two Slickwick cards may run back to back (the panels never despawn and the credit is per player). **No cut into sub-cards:**
the follow cannot start mid-way; the lost check is its own short card.

### 5.1 Card spec

Build them with a generator `test-cases/Tanaris/ts_cards.py` that copies the helpers of `test-cases/Westfall/wf_cards.py` as they
stand (the `.npc aiinfo` read waited for, `trtwatch` for the monster-say and monster-yell records, the quest dialog accept, the
quest log read, the marks, the clock `until`s, the combat-log reads), the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py`
(`TargetUnit('player')` first, then `.gps`, then a plain wait), the object click `{ click = { object_entry = N } }` and the
gossip select of `bs_cards.py` / `az_cards.py`, and `UseContainerItem` for the Book and the map.

Each card's `[card]`:
- `dungeon = "Tanaris"`, `family = "ts"`, `suites = ["Tanaris"]`, `covers = ["modules/mod-zone-tanaris/"]`;
- `depends` = `core:modules/mod-zone-tanaris/`, the rows update `rows:<stamp of ts-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2 or the run's world), the
  `expect_fail`s (R1 on i3 / w1; the core change for the panel credits) and the `Lead faction:` line (below per card);
- `trash` with its reason per card.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one hop (`.go creature <guid>` or `.go xyz`) to the
  subject, a `.aoedamage` clear only where hostiles stand within 30 yd of the subject's ground, the premises, `.gm off`, then
  **about 2 s before any `seen` / `gone` check** (under `.gm on` a GM is sent units and objects a player is not, `go:1278-1284`,
  and they leave the client only at the next visibility pass).
- **Server-side quest premises by `.quest status <id>`** with One selected (`TargetUnit('player')`): "[COMPLETE]",
  "[INCOMPLETE]", rewarded or not; never `.quest complete` as a premise. On 8181 (no objective) the status reads "[COMPLETE] -
  Rewarded: No" right after the accept.
- **The texts are unverified** (benilla dumps): each quote is a substring of the module text; the first runs set the quotes.
- **A chat forbid** (no line where none belongs) needs a `gps_probe` with `TargetUnit('player')` before its window closes; every
  window closes on its step's end mark.
- **No `wait_for` on a line one mode never produces**: every subject line on rows today is absent, so the steps use clock
  `until`s with a FALLBACK, never a `wait_for` on the line.
- **Pull radii are about 23 yd**, and a unit within 5 yd of a walk leg's end joins in: every leg end and every place a card
  stands is open ground at least 30 yd from any hostile spawn (7.1).
- **A rows spell-list tick is 1.25-1.35 s**: R1 uses EventAI timers, not spell lists, for Aquementas; the windows of AQ7 and AQ8
  are 3 s wide.
- **Keep the escort's path clear**: One never stands on Yeh'kinya's line to points 1 and 2, nor in front of Tooga at a leg's end.
- The fights: a swing from 9.9 yd is out of reach, so One closes to melee before `AttackTarget()`; repeat `AttackTarget()` until
  a combat-log blow names the target; while a foe runs in, defend without a swing; each fight has a named FALLBACK `.aoedamage`
  with its count recorded. Deaths are counted only from "X dies." lines.
- A respawn of a living creature shows only as a new place (a wire move or `.gps`); a real despawn sends `gone` / `seen`. Both
  are read where a card expects a blink (YK8).
- No module creature reaches `ResetEscort` (Tooga is a follower; Yeh'kinya's escort has no player and never fails); Tooga's
  lost check is `fai:209-278`, read in ts-tooga-lost; the Custodian's is dead code.

**ts-tooga** (`Toogas-Quest/ts-tooga/card.toml`). Lead faction: One (Alliance): neutral goblin content, 1560 for every race.
`[setup]`: `quests_absent = [1560]`. `trash = "cleared"`: the Blisterpaw Hyenas 5426 and Glasshide Gazers 5420 by his spawn, by
one `.aoedamage` in the Setup.
1. Setup: `.go creature 22831`, wait 8 s; `.aoedamage` (the hyenas; count recorded); `TargetByName('Tooga')` (a frame late,
   re-read); premises: alive, within 15 yd and |dz| < 3 (he wanders 20 yd: else One walks to him), not in combat; `.npc info`
   "Faction: 35." and "npcFlags: 2."; `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, wait 2 s.
2. Accept: the dialog, accept 1560, mark acc. TG1 at acc+1. A forbid `gone 5955` until the Arrive step (no early abort).
3. Walk: the legs of 7.1 by `trt walk`, about 1650 yd; after each leg TG2 (him within 6 yd). A fight on the way: defend as the
   rules say, FALLBACK `.aoedamage` (count recorded). The last leg ends 2 yd past Torta, so he comes within 5 yd of her; mark a at
   the leg's end.
4. Arrive: TG7.
5. Talk: TG8 (six windows); the chat forbid "I'm Thirsty." / "Torta must be so worried." from a to a+34 with a `gps_probe`
   (the random lines stop at the arrival).
6. Water: TG9.
7. Turn-in: Torta's dialog, the reward (TG18).

**ts-tooga-lost** (`Toogas-Quest/ts-tooga-lost/card.toml`). Lead faction: One (Alliance): neutral content. `[setup]`:
`quests_absent = [1560]`. `trash = "cleared"`, as ts-tooga.
1. Setup as ts-tooga.
2. Accept: as ts-tooga, TG1.
3. Away: One runs on foot to a point 110 yd from him on open ground (7.2), FALLBACK `.go xyz` to it (recorded); mark l at the
   arrival; `gone 5955` in l+0..l+10 (TG11).
4. End: `.quest status 1560` "[INCOMPLETE]" (no fail, item 1); `.quest remove 1560` to leave the world clean.

**ts-aquementas** (`Aquementas/ts-aquementas/card.toml`). Lead faction: One (Alliance): neutral content, 4005 for every race.
`[setup]`: `quests_rewarded = [4084]`, `quests_absent = [4005]`, then `.quest add 4005` (the accept is not the subject; the giver
is in another zone); `.additem 11169 1`, `.additem 11172 10`, `.additem 11173 1`. `trash = "none"`: nothing hostile by the circle.
1. Setup: `.go xyz -8165.0 -5078.0 15.9` (5 yd from the circle, 7.3), premises: `GetItemCount` 1 / 10 / 1 / 0 for 11169 /
   11172 / 11173 / 11522; `.gm off`, wait 2 s.
2. First: use the Book (`UseContainerItem`, FALLBACK `.cast 13978`, recorded), mark u; AQ1; `TargetByName('Aquementas')`; AQ2
   and `.npc aiinfo` (W2); stand; AQ3, AQ4 (mark c at the attack start); AQ6 at c+8; AQ7, AQ8.
3. Kill: One fights him down, FALLBACK `.aoedamage` (count recorded); "Aquementas dies." in the combat log.
4. Second: `.gm on`, `.additem 11172 1` (eleven), `.gm off`, wait 2 s; the Book again (the Book's cooldown, 7.3), mark u2;
   AQ1 again; mark c2 at the attack start.
5. Totem: AQ5 in c2+0..c2+3; kill him (FALLBACK `.aoedamage`).

**ts-cuergo** (`Cuergos-Gold/ts-cuergo/card.toml`). Lead faction: One (Alliance): neutral content, 2882 for every race.
`[setup]`: `quests_absent = [2882]`, `.additem 9254 1` (the map). `trash = "none"`: the Surf Gliders stand 65 yd away; the
pirates are the subject.
1. Setup: `.go xyz` 6 yd east of the landmark on its sand (7.6); `.gm off`, wait 2 s; a forbid `seen 7899 / 7901 / 7902` from here
   to the use (no pirate before it) with a `gps_probe` before its end.
2. Map: use the map (`UseContainerItem`), accept 2882 from its dialog (FALLBACK `.quest add 2882`, recorded); `.quest status 2882`
   "[INCOMPLETE]".
3. Use: `{ click = { object_entry = 142189 } }`, mark u; LM1; at u+4 a second click (LM6, recorded).
4. Fight: LM2; One kills the five (FALLBACK `.aoedamage`, count recorded); five "dies." lines; LM3 and LM9 recorded.
5. Loot: the first corpse's loot (the loot helper, 7.6); LM4.
6. Turn-in: click the chest 142194, its reward dialog, the reward; LM5.

**ts-yehkinya** (`Confront-Yehkinya/ts-yehkinya/card.toml`). Lead faction: One (Alliance): neutral content, 8181 for every race.
`[setup]`: `quests_rewarded = [4788]`, `quests_absent = [8181]`. `trash = "none"`: the port's guards only.
1. Setup: `.go creature 23270`, wait 8 s; `TargetByName("Yeh'kinya")`; premises: alive, in place (within 2 yd of her spawn), not in
   combat, `.npc info` "npcFlags: 3."; `.npc aiinfo` (W2); `ClearTarget()`; `.go creature 23449` (Ironboot); `.gm off`, wait 2 s.
2. Accept: Ironboot's dialog, accept 8181; `.quest status 8181` "[COMPLETE] - Rewarded: No".
3. Walk: on foot to 4 yd of her, standing off her line to points 1 and 2 (7.4).
4. Reward: her dialog, the reward, mark r; YK1, YK2.
5. Run: YK3 (mark p1). 6. Point: YK4; a shot at p1+2 (YK5). 7. Yell: YK6. 8. Fly: YK7.
9. End: YK8, YK9; a shot at e+2 (YK11).

**ts-slickwick** (`Slickwick-Oil-Rig/ts-slickwick/card.toml`). Lead faction: One (Alliance): 41762 is Alliance only. `[setup]`:
`quests_absent = [41762]`, then `.quest add 41762` (the accept is not the subject). `trash = "cleared"`: the Workers (hostile to
the Alliance) and Animated Oil around each panel, by a `.aoedamage` at each hop.
1. Setup: `.go xyz` 4 yd from panel Alpha (7.8), `.aoedamage` (count recorded), `.gm off`, wait 2 s.
2. Alpha: `{ click = { object_entry = 2020225 } }`; SW1; select the option, mark s; SW2, SW3; a shot at s+0 (SW9).
3. Beta, Gamma, Delta: `.gm on`, hop 4 yd from the next panel, `.aoedamage`, `.gm off`, wait 2 s; the same reads.
4. End: SW4.

**ts-slickwick-horde** (`Slickwick-Oil-Rig/ts-slickwick-horde/card.toml`). Lead faction: Orko alone (Horde): 41764 is Horde only.
`[setup]`: `quests_absent = [41764]`, then `.quest add 41764`; no 41995 in the bags. `trash = "cleared"`: Animated Oil by a
`.aoedamage` at each hop (the Workers are friendly to the Horde).
1. Setup: as ts-slickwick at panel Alpha; premise `GetItemCount(41995)` 0.
2. No-item: click Alpha; SW5 (zero options); close the gossip.
3. Toolbox: `.gm on`, hop to Kalke's Toolbox (-9859.92, -2176.43, 27.97), `.gm off`, wait 2 s; loot it (FALLBACK `.additem 41995`,
   recorded); `GetItemCount(41995)` 1.
4. Alpha..Delta: as ts-slickwick, the 41764 option text; SW6 each.
5. End: SW4 for 41764; `GetItemCount(41995)` still 1 (SW8, recorded).

## 6. Open checks (the lab, read-only)

Eleven points (ten SELECT groups and one log read). Answer per world in the port notes, then
a section 9.x here. Points 1-5 decide whether a world can run the cards.

1. The templates (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `health_min`, `faction`, `npc_flags`, `unit_flags`, `speed_walk`, `speed_run`, `equipment_id`, `spell_list_id`, `ai_name`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (5955, 6015, 9453, 7899, 7901, 7902, 8579, 10460, 62684, 62627, 62619, 62612);
   ```
   Expected: as `w0510` / `w0619`; 5955, 9453, 8579 with `ai_name` '' and their module names; the pirates 'EventAI'.
2. The spawns:
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (5955, 6015, 8579, 10460, 62684, 62627);
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin` FROM `gameobject` WHERE `id` IN (142189, 142194, 2020225, 2020226, 2020227, 2020228, 2020254);
   ```
   Expected: as 1.1.
3. The GO templates:
   ```sql
   SELECT `entry`, `type`, `name`, `flags`, `data0`, `data1`, `data2`, `data3`, `script_name` FROM `gameobject_template` WHERE `entry` IN (142189, 142194, 2020225, 2020226, 2020227, 2020228, 2020254);
   ```
   Expected: 142189 type 10, flags 4, data1 2882, data3 19660800; the panels type 2, flags 36, data3 0.
4. The quests:
   ```sql
   SELECT `entry`, `RequiredRaces`, `PrevQuestId`, `LimitTime`, `SpecialFlags`, `QuestFlags`, `ReqItemId1`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOId2`, `ReqCreatureOrGOId3`, `ReqCreatureOrGOId4`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (1560, 2882, 4005, 4084, 4788, 8181, 41762, 41764);
   ```
   Expected: as 1.1; every `StartScript` and `CompleteScript` 0.
5. The relations:
   ```sql
   SELECT 'cq', `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (1560, 4005, 8181, 41762, 41764) UNION ALL SELECT 'ci', `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (1560, 4005, 8181, 41762, 41764) UNION ALL SELECT 'gi', `id`, `quest` FROM `gameobject_involvedrelation` WHERE `quest` = 2882;
   ```
6. The script tables and the free ids (R1):
   ```sql
   SELECT * FROM `event_scripts` WHERE `id` = 3708;
   SELECT COUNT(*) FROM `script_waypoint` WHERE `entry` = 8579;
   SELECT 'qs', `id` FROM `quest_start_scripts` WHERE `id` IN (1560, 2882, 4005, 8181, 41762, 41764) UNION ALL SELECT 'qe', `id` FROM `quest_end_scripts` WHERE `id` IN (1560, 2882, 4005, 8181, 41762, 41764);
   SELECT 'gs', `id` FROM `generic_scripts` WHERE `id` BETWEEN 5500001 AND 5500099 UNION ALL SELECT 'c', `condition_entry` FROM `conditions` WHERE `condition_entry` BETWEEN 5500001 AND 5500099 UNION ALL SELECT 'bt', `entry` FROM `broadcast_text` WHERE `entry` BETWEEN 5500001 AND 5500099 UNION ALL SELECT 'ae', `id` FROM `creature_ai_events` WHERE `id` BETWEEN 5500001 AND 5500099 UNION ALL SELECT 'gm', `entry` FROM `gossip_menu` WHERE `entry` BETWEEN 5500001 AND 5500099;
   SELECT * FROM `creature_movement_template` WHERE `entry` = 8579;
   SELECT * FROM `gameobject_use_generic_script` WHERE `entry` IN (142189, 2020225, 2020226, 2020227, 2020228);
   ```
   Expected: event 3708 one TEMP_SUMMON row; three waypoints; every other query empty.
7. The texts:
   ```sql
   SELECT `entry`, `content_default`, `type` FROM `script_texts` WHERE `entry` IN (-1000168, -1000391, -1000392, -1000393, -1000394, -1000395, -1000396, -1000397, -1000398, -1108998, -1108999);
   SELECT `entry`, `male_text`, `chat_type` FROM `broadcast_text` WHERE `entry` IN (2137, 2138, 2139, 2140, 2145, 2228, 3931, 3932, 5465, 10457);
   ```
8. The pirates' rows and the key loot:
   ```sql
   SELECT * FROM `creature_ai_events` WHERE `creature_id` IN (7899, 7901, 7902);
   SELECT `entry`, `item`, `ChanceOrQuestChance` FROM `creature_loot_template` WHERE `entry` IN (7899, 7901, 7902) AND `item` = 9275;
   SELECT `entry`, `item`, `ChanceOrQuestChance` FROM `gameobject_loot_template` WHERE `entry` = 2020254;
   ```
9. The hostiles near the places (7.1, 7.8):
   ```sql
   SELECT c.`id`, t.`name`, t.`faction`, c.`position_x`, c.`position_y`, c.`position_z` FROM `creature` c JOIN `creature_template` t ON t.`entry` = c.`id` WHERE c.`map` = 1 AND c.`position_x` BETWEEN -8420 AND -7030 AND c.`position_y` BETWEEN -4840 AND -3830 AND t.`faction` NOT IN (35, 120, 474, 475);
   SELECT c.`id`, t.`name`, t.`faction`, c.`position_x`, c.`position_y` FROM `creature` c JOIN `creature_template` t ON t.`entry` = c.`id` WHERE c.`map` = 1 AND c.`position_x` BETWEEN -9560 AND -9330 AND c.`position_y` BETWEEN -2100 AND -1840;
   ```
10. The item and spell: `SELECT `entry`, `spellid_1`, `spellcharges_1`, `spellcooldown_1`, `spellcategorycooldown_1`, `max_count` FROM `item_template` WHERE `entry` IN (11169, 11522, 9254, 9275, 41995);` (the Book's cooldown for the second summon).
11. The world log at start (W1): `[mod-zone-tanaris] Tanaris's scripts registered from the module` on i1 / i2 / w2; "Script not
    found" for the five names, or `ldr:17`, on i3 / w1.

## 7. Notes for the first runs, lab questions

1. **Tooga's way:** the legs from his spawn to 2 yd past Torta, each end on open ground 30 yd from any hostile (6.9), probably
   east to the road and then the road north-east to the port; his gait and the time per leg; whether he keeps within 6 yd at a
   leg's end; any pull on the way and the FALLBACK count. Set the card's timeout from this run (about 600 s).
2. **The lost point:** a place 110 yd from his spawn on open ground, reachable on foot; the delay from arrival to `gone 5955`.
3. **The circle:** where `.go xyz` lands by the circle; whether the Book needs a target or the circle's area; its cooldown
   (6.10); Aquementas' health and how long One needs to kill him; the faction read at s+1 and s+12.
4. **Yeh'kinya:** the side of her that is off her path; whether the client shows 24085's cast (combat log or wire); her flight
   time (about 11 s); the wire form of her end blink.
5. **The texts:** every line as One hears it, with the speaker names; set the quotes and drop "unverified".
6. **The landmark:** where One stands on the sand; whether a second click while in use is sent at all (LM6); the loot helper's
   corpse loot of the key; the chest's dialog.
7. **The world proof of the GO cards:** whether `.gobject info` / `.gobject target` prints the script name and whether it
   answers; if yes, the GO cards read it in their Setup as W2.
8. **The pumps:** the hop points by each panel, the Workers and Oils there (6.9), the gossip's option texts as the client shows
   them, the objective text in the quest log, the custom anim on a shot.
9. `.npc aiinfo`'s class strings per world (namespace `mod_zone_tanaris`, MSVC `struct ` prefix) and the FollowerAI and EscortAI
   state lines.
10. Anything else that comes in: every `attack start by <entry> on ` that is not a subject's.

### 7.1 What the first runs measured (r643, 2026-11-15; rows w1 / i3, C++ i1 / w2)

1. **Tooga (1, 2):** not reached. The Setup's `.aoedamage` ran with GM on and killed him on all four runs (w1-20261115-144049,
   i1-20261115-144053, w1-20261115-144704, i1-20261115-144921: wire `melee by player on 5955 20000`, then `ts unit=dead` and no
   "npcFlags: 2."): a GM is neutral to every unit (`GetReactionTo`, Object.cpp:3535-3536), so a GM's sweep takes a friendly unit
   whose faction has no reputation list (35). The cards clear with GM off now. His way, his timeline and the lost point are still
   open.
2. **The circle (3):** the hop lands, the Book summons him at u+4.7 (wire `seen 9453 hp 3916/3916 at -8170.7 -5078.1`, scale 2.00),
   "Faction: 35." at s+1 and "Faction: 91." at s+12 on both modes (w2-20261115-144750, i3-20261115-145136). With One standing still
   he never attacked: the faction switch schedules no AI notice (`Unit::SetFactionTemplateId`, Unit.cpp:5535-5562); a unit's move
   does (`OnRelocated`, 1 s `Visibility.AIRelocationNotifyDelay`, then `MoveInLineOfSight`). The card takes a step by him after each
   switch. His yell, Frost Shock, Aqua Jet, his health under One's blows: not reached.
3. **Yeh'kinya (4):** the straight walk from Ironboot stops at the gully's west wall after 17 yd (w1-20261115-144815,
   i1-20261115-145251: "walked 17.3 yd, blocked at X -6964.6 Y -4834.1"); the card goes round the walls' north ends (y -4790). The
   wire form of 24085, her flight time and her end blink: not reached.
4. **The texts (5):** none heard yet (every line sits behind a red step); the quotes stay "unverified".
5. **The landmark (6):** from the hop point 6 yd north the client refuses the click (a goober's use range is 5 yd: benilla
   `go_handler_range`, type 10; w1-20261115-145123, i1-20261115-145814 "click ... -> OutOfRange"); the card walks to 2.5 yd first.
6. **`.npc aiinfo` (9):** "AIName: EventAI" on every world (the rows are applied on all five); the class tells the mode: rows
   "(class CreatureEventAI)" (w1, MSVC) and "(15CreatureEventAI)" (i3, Linux); C++ "(struct mod_zone_tanaris::mob_aquementasAI)"
   (w2, MSVC) and "(N16mod_zone_tanaris11npc_toogaAIE)" / "(N16mod_zone_tanaris14npc_yehkinyaAIE)" (i1, Linux).
7. **Shared world (10):** on w1 a Thunder Bluff rows script spammed the console during ts-yehkinya's Setup ("FindScriptTargets:
   Failed to find target for script with id 305704 (target_type: 5)", 386 lines 14:48:54 .. 14:50:05, Cairne's Charge from a card
   beside it); not a Tanaris row, but it reddens any card's console forbid on that world while it runs.

## 8. Coverage check (Opus, 2026-11-15)

Independent inventory of the module (5 names and a dead struct, 750 + 22 lines of C++, the README and the conf) against the world
rows on fork/1181dev 3acbc3331 and the follower and escort bases.

### 8.1 Every row to its card

Read by a card: W2 (ts-tooga, ts-tooga-lost, ts-aquementas, ts-yehkinya); TG1 (ts-tooga, ts-tooga-lost); TG2, TG7, TG8, TG9
(ts-tooga); TG11 (ts-tooga-lost); AQ1-AQ8 (ts-aquementas); LM1-LM5 (ts-cuergo); YK1-YK4, YK6-YK9 (ts-yehkinya); SW1-SW3
(ts-slickwick); SW4 (both Slickwick cards); SW5, SW6 (ts-slickwick-horde). TG18 is read as a step.

No card: M: W1 (log read, 6.11); E: TG4, TG5, TG17, AQ9, AQ11, AQ12, LM10, LM11, YK12, YK13, SW7, SW8, X1, X2; U: W3, TG3
(recorded), TG6, TG10, TG12, TG13, TG14, TG15, TG16, AQ10, LM6 (recorded), LM7, LM8, LM9 (recorded), YK5 (shot), YK10, YK11
(shot), SW9 (shot).

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/ts-module`); none changes what a card judges. Each needs a
decision before any change (the C++ is the reference until proven wrong).

1. **Low.** `fai:209-278`: Tooga's abort (lost player, no leader) only makes him vanish; 1560 is not failed, so the player must
   abandon it or wait out the 30 minutes before he can take it again. Fix: fail the quest on the abort (as the escort base does),
   or keep it (DECISIONS 3).
2. **Low.** `ts:649-657`, `ts:659-673`: `LoadEquipment(1315, true)` names no equipment entry, so it does nothing; the
   `LoadEquipment(0, true)` at point 1 clears her weapons and nothing restores them (`cr:2289-2307`). Fix: `LoadEquipment(
   m_creature->GetCreatureInfo()->equipment_id, true)` in `Reset` (DECISIONS 5).
3. **Low.** `ts:563-573`: the landmark's 10 minute lock is set before any check, for everyone, even when the user has no quest
   (the client keeps that out, LM7) and even after the pirates are dead. Fix: lock only after a summon, shorter (DECISIONS 6).
4. **Trivial.** `ts:466-482`: `urand(0,50)` gives 51 values, so each line has 2/51 (about 3.9 %), not a whole percent. Fix:
   `urand(0,49)` (DECISIONS 2).
5. **Trivial.** `ts:676-691`: the 15 s yell timer would yell again on a flight over 15 s; the yell uses a type-0 text through
   `MonsterYell`. Fix: a one-shot flag.
6. **Trivial.** `ts:563-629`: `SetRespawnDelay` on temporary summons, the `if (x = ...)` assignments, the unused enum value
   `GO_PIRATES_TREASURE`, the unused `Point` (`ts:647`). Fix: clean-up.
7. **Trivial.** `ts:499-508`, `ts:698-714`: both quest hooks return true for every quest, so any other quest of Tooga or
   Yeh'kinya would lose its `CompleteScript`. Fix: return true only for 1560 / 8181.
8. **Trivial.** `ts:158-170`, `ts:192-201`: Aquementas checks no quest (a player without 4005 gets the totem) and a pet as his
   victim gives no totem. Fix: none needed (the items exist only for 4005); a note.
9. **Trivial.** `ts:226-340`: the Custodian of Time is dead code (no `Name`, no creature 20129, no quest 10277). Fix: delete it
   (DECISIONS 7).
10. **Doc.** `ts:17-30`, `ts:38-41`, `readme:15-16`: the header names 10277 and 10279, ContentData names Noggenfogger, the
    "Disgusting hack" comment, and the README's `ai_name` claim. Fix: a doc edit.

Core notes (not counted): the follower group rule (a dead member keeps him, a dead leader is switched, D10); the `ResetEscort`
fix 04b0c6e94 is in 1181dev and no module escort reaches it; `QUEST_CREDIT` 83 cannot credit a GO objective (D9).

**R1, the rows package `ts-rows`.** The free block **5500001-5500099** for Tanaris: no `55000xx` id in `sql`, `modules` or `src`
on fork/1181dev (the nearest are 5470880 below and 5505024, a spell attribute value, above); no SHEET on any fork/tc/* branch
or local worktree claims a `55xxxxx` block (claimed: 1018101, 1150001, 1400001, 1728001, 1767001, 2800001, 3057001, 3310001,
3568001, 3800001, 4000001, 4169800, 4500001, 4600001, 4800001, 4900001, 5100001, 5200001, 5391001, 5400001, 6180001, 6300001,
6497001); every id stays below 16777215 (`generic_scripts.id` / `condition_entry` are mediumint). Inside it:
- conditions **5500001-5500029**: 01 SCRIPT_LOADED 62 ("a C++ script answers to the target"; the shared 230121 where its
  target fits, a wip check), 02 not 01, 03 IS_IN_COMBAT 43, 04 not 03, 05 MAP_EVENT_ACTIVE 36 5500090, 06 `CONDITION_ESCORT`
  25 with the group flag (100 yd, quest 1560), 07 QUESTTAKEN 9 1560 incomplete, 08 and(06, 07), 09 not 08 (Tooga's failure),
  10 NEARBY_CREATURE 20 6015 within 5 yd, 11 and(10, 04) (Tooga's success), 12-14 ITEM 2 11169 x1 / 11172 x11 / 11173 x1, 15
  ITEM_WITH_BANK 23 11522, 16 not 15, 17 and(12, 13, 14, 16) (nested where an and takes two), 18 OBJECT_GO_STATE 55 ready,
  19 QUESTTAKEN 2882 incomplete, 20 QUESTTAKEN 41762 incomplete, 21 ITEM 2 41995, 22 QUESTTAKEN 41764 incomplete, 23 and(21, 22),
  24 not 05; 25-29 spare;
- generic scripts **5500030-5500049**; broadcast texts **5500050-5500059**; `creature_ai_events` / `creature_ai_scripts`
  **5500060-5500079**; gossip menu **5500080** with its option scripts **5500081-5500082**; map event **5500090**;
- the quest start script **1560** and the quest end script **8181** under the quests' own ids (no `quest_start_scripts` or
  `quest_end_scripts` 1560, 2882, 4005, 8181, 41762 or 41764 exists, each checked free); `creature_movement_template` 8579 and
  `gameobject_use_generic_script` 142189 under their own entries.

One dated update in `sql/database_updates/world/` (the next free stamp at build time) and its restore file, as the Westfall
package; each id deleted before it is inserted, each statement guarded by the template's script name (`WHERE EXISTS (...
script_name = 'npc_tooga')` and so on), the template and quest updates by `ai_name = ''` / `StartScript = 0` / `CompleteScript =
0` / `data3 = 0`. Described here in prose; the SQL is the wip step's.

- **R1 (high): 1560, 4005, 2882, 41762 and 41764 cannot be completed on rows, and 8181 is rewarded with no scene** (D1-D8). The
  package:
  1. Tooga, Aquementas and Yeh'kinya get `ai_name` 'EventAI' (inert on a C++ world, 1.10).
  2. **Tooga.** Quest 1560 gets `StartScript` 1560. `quest_start_scripts` 1560: end the script on 5500001 (on Tooga), on 5500003
     (in combat, TG16) and on 5500005 (the event already runs); SET_FACTION 22 290, MODIFY_FLAGS 4 npc flags to 0 (TG1); MOVEMENT
     20 follow on the accepting player (TG2); START_MAP_EVENT 61 5500090 with the failure condition 5500009 and failure script
     5500030 (he vanishes, no quest fail: item 1 copied per DECISIONS 3; the map event ended), and the success condition 5500011
     and success script 5500031: QUEST_EXPLORED 7 for 1560 with the group (`GroupEventHappens`, TG7), the six lines at +6, +11,
     +16, +21, +26, +31 s (Torta's by a TALK on the nearest 6015) from 2137, 2138, 5500051, 2140, 5500052, 5500053 (TG8), MOVE_TO 3
     the water point at +31, END_MAP_EVENT 62 in success; at the point (generic 5500032) he despawns (TG9) with his normal 300 s
     respawn (TG10). EventAI on 5955 under 5500005: a 5 s out-of-combat timer with a 4 % chance and a uniform pick of the two
     random lines 5500050 / 2228 (TG3, DECISIONS 2); DEATH 6: FAIL_QUEST 70 for 1560 (`GroupEventFailHappens`, TG13); the assist
     (ASSIST_UNIT 72 on the leader's foe, TG6). On the respawn: SET_FACTION back (the template's).
  3. **Aquementas.** EventAI on 9453: SPAWNED and EVADE: SET_FACTION 35 and a 10 s generic step (5500033) to faction 91 (AQ2,
     AQ3, AQ10); AGGRO: TALK 5465 as a yell (AQ4); in combat, a 0 ms then 5 s repeating timer under 5500017 on the victim when a
     player: CREATE_ITEM 17 11522 (AQ5, AQ6, AQ9); Frost Shock 15089 on the victim at 1 s then 15 s (AQ7); Aqua Jet 13586 on
     himself at 5 s then 15 s (AQ8). Wip check: the 10 s switch out of combat, as the C++.
  4. **The landmark.** `gameobject_use_generic_script` (142189, 5500034, condition 5500002, flags 0x2 handled if met):
     5500034 ends when the GO is not ready (5500018, the lock); SET_GO_STATE 80 active and MODIFY_FLAGS in use (before the quest
     check, item 3 copied per DECISIONS 6); then, under 5500019, three TEMP_SUMMON_CREATURE 10 (7899, 7901, 7902 at their places,
     `TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT` 310 s) and two START_SCRIPT 39 with the uniform pick (5500035-5500037 for the fourth
     place, 5500038-5500040 for the fifth), each summon with an attack on the user (ATTACK_START 26 or the summon's attack flag, a
     wip check; LM1, LM2); after 600 s SET_GO_STATE ready and the in-use flag cleared (LM6).
  5. **Yeh'kinya.** Quest 8181 gets `CompleteScript` 8181. `quest_end_scripts` 8181: end on 5500001 (on her); TALK 5500054 (YK1);
     MODIFY_FLAGS npc flags 0 (YK2); SET_RUN 25 1; START_WAYPOINTS 60 on `creature_movement_template` 8579, the first move after
     2500 ms (YK3). `creature_movement_template` 8579: the points of `swp:44` (1 and 2; point 0 is her spawn); point 1 with a
     3000 ms wait and script 5500041: SET_EQUIPMENT 19 cleared, CAST_SPELL 15 24085 on herself, MORPH 23 1336, SET_FLY 77 on
     (YK4, YK5), at 3 s TALK 10457 as a yell (YK6); point 2 with script 5500042: despawn and back at her spawn at once (YK8, YK9;
     wip check: a despawn with a 1 s respawn or RESPAWN_CREATURE 71), and per DECISIONS 5 the template's equipment back on the
     respawn (EventAI SPAWNED: SET_EQUIPMENT 19 default, YK11).
  6. **The panels.** `gameobject_template.data3` = 5500080 on 2020225-2020228 (inert on C++, 1.10). `gossip_menu` 5500080 over
     npc_text 2020225; option 0 "<Sabotage the pump station.>" (broadcast 5500055) under 5500020, option 1 "<Deactivate the
     buzzing control panel.>" (5500056) under 5500023; each runs 5500081 / 5500082: the credit (D9), PLAY_CUSTOM_ANIM 89 (SW9),
     CLOSE_GOSSIP 187 (SW3). QUESTTAKEN incomplete equals the C++'s "this objective open" here: a panel is clickable only while its
     own objective is open (SW7). **The credit needs a core change**: `QUEST_CREDIT` 83 on a GO source must call
     `CastedCreatureOrGO(entry, guid, 0)` (DECISIONS 1); until then SW2, SW4 and SW6 stay expect-failed on rows.
  7. The texts: 5500050 "I'm Thirsty.", 5500051 the module's -1000395 ("My dearest Torta. ..."), 5500052 "Yes Torta. Whatever your
     heart desires...", 5500053 "And try not to get lost this time..." (three dots), 5500054 "It is true. The wheels of doom ...",
     5500055 and 5500056 the option texts; the existing 2137, 2138, 2140, 2228, 5465, 10457 are used as they are.
  8. Wip checks: the map event's condition sources (Tooga as source, the starter as target); the follow's distance against
     `PET_FOLLOW_DIST`; the despawn-and-respawn form; the summon's attack; the uniform pick; on i1, that the accept of 1560, the
     reward of 8181 and a landmark use never start a rows path.
  - Not copied: the follower group rule's details beyond the core's group test (D10); items 5-8 (no behaviour).
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for Tooga, Aquementas and Yeh'kinya; the seven cards turn
  green with the same windows and their R1 `expect_fail`s are lifted (the panel credits after the core change).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | TG1 on "Faction: 35." (rows today); TG2 on him left behind; TG7 on 1560 not complete; TG8 on a missing line; TG9 on no `gone 5955`; TG11 on no `gone` or on "[FAILED]"; AQ2 on "Faction: 14." (rows today); AQ3 on no switch; AQ4 on no 5465; AQ5 on no totem; AQ6 on a totem with ten claws; AQ7 / AQ8 on no cast; LM1 on fewer than five pirates; LM2 on no attack; LM4 on no key; LM5 on no reward; YK1 on no line; YK2 on "npcFlags: 3."; YK3 / YK7 on no move; YK6 on no yell; YK8 on no blink or a place away from her spawn; YK9 on "npcFlags: 0."; SW1 on no option; SW2 / SW6 on no credit; SW3 on the frame open; SW4 on not complete; SW5 on an option without the regulator |
| 2. GM-set vs played | (the character: 4.1) played: the accepts, the walk, the Book, the map, the uses, the gossips, the fights, the loot, the turn-ins; GM-set: the hops, god mode, the reads, `.quest add` for 4005 / 41762 / 41764 (the accept is not their subject), `.additem` for the 4005 items and the eleventh claw, the `.aoedamage` clears and the named FALLBACKs |
| 3. places a player cannot reach | none: the circle, the cove, the pier and the pumps are open ground (7.3, 7.6, 7.8) |
| 4. which world | `.npc aiinfo` of the subject (W2) in the creature cards; the run's world in the GO cards (7.7) |
| 5. shortcut kills | none by plan: One kills Aquementas and the pirates; `.aoedamage` only as a named FALLBACK with its count recorded, and as the Setup's clear of non-subjects |
| 6. anchored windows | `acc`, `a`, `l`, `u`, `s`, `c`, `c2`, `r`, `p1`, `e`, each set by the act and inside its step; clock windows with FALLBACKs where a mode may stay silent (no `wait_for`) |
| 7. scaled | none (the full walk, the full timers and the full flight are played) |
| 8. what the card does not see | the E and U rows (section 3); the display and weapons (shots); the random lines and pirates (recorded); items 1-10 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("Script not found" on a rows world is the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-tanaris/`, `rows:<stamp of ts-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop to the subject, the same-level premise, `.god on`, the W2 read, a `.aoedamage` clear only of non-subjects near the subject, the quest premises by `quests_rewarded` / `.quest add` and the subject's own dialog |
| 12. the lead's faction | One (Alliance) for the neutral content and 41762; Orko alone for 41764 (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The panel credit on rows (D9).
   - Default: a core change, `QUEST_CREDIT` 83 with a GO source calling `CastedCreatureOrGO(entry, guid, 0)` (the user alone,
     as the C++); SW2, SW4 and SW6 expect-failed on rows until it is in.
   - Alternative: make the panels goobers in the rows (the goober's own credit), which loses the gossip and credits the group:
     a divergence, not accepted under the rows-equal-C++ rule.
2. Tooga's line odds (item 4, D11).
   - Default: fix the module to `urand(0,49)`; R1 uses a 4 % chance with a uniform pick of the two lines, exactly 2 % each.
   - Alternative: keep 2/51 and approximate it on rows (a recorded difference).
3. The abort without a fail (item 1).
   - Default: keep the C++ behaviour and copy it (he vanishes, 1560 kept).
   - Alternative: fail 1560 on the abort in both.
4. The follower group rule (TG14, D10).
   - Default: R1 uses `CONDITION_ESCORT` with the group flag; the remaining differences stay an open D; no group card.
   - Alternative: a group card (One with Two) and a new core condition for the follower's rule.
5. Yeh'kinya's weapons (item 2, D12).
   - Default: fix the module to load the template's equipment in `Reset`; R1 restores it on the respawn.
   - Alternative: keep the cleared weapons as the reference and copy that.
6. The landmark lock (item 3).
   - Default: copy it as it is.
   - Alternative: lock only after a summon, in both.
7. The Custodian of Time (item 9).
   - Default: delete the dead code on `fix/ts-module`.
   - Alternative: keep it as a comment for a later content port.
8. The Horde card's lead.
   - Default: Orko alone.
   - Alternative: Rogo alone, the same plan.
9. Module items 5-8 and 10.
   - Default: notes and clean-ups on `fix/ts-module`; nothing copied to the rows.
   - Alternative: leave the module as it is.

## Counts

68 mechanic rows: M 35, E 15, U 18. 34 of the 35 M are read by a card; W1 has none (a log read). TG18 (E) is read as a step.

| Class | Rows |
|---|---|
| M (35) | W1, W2, TG1, TG2, TG7, TG8, TG9, TG11, AQ1, AQ2, AQ3, AQ4, AQ5, AQ6, AQ7, AQ8, LM1, LM2, LM3, LM4, LM5, YK1, YK2, YK3, YK4, YK6, YK7, YK8, YK9, SW1, SW2, SW3, SW4, SW5, SW6 |
| E (15) | TG4, TG5, TG17, TG18, AQ9, AQ11, AQ12, LM10, LM11, YK12, YK13, SW7, SW8, X1, X2 |
| U (18) | W3, TG3, TG6, TG10, TG12, TG13, TG14, TG15, TG16, AQ10, LM6, LM7, LM8, LM9, YK5, YK10, YK11, SW9 |

D: 15:

| Class | Count | D |
|---|---|---|
| rows wrong | 8 | D1, D2, D3, D4, D5, D6, D7, D8 |
| open | 2 | D9, D10 |
| module wrong | 2 | D11, D12 |
| accepted | 0 | |
| equal on both | 3 | D13, D14, D15 |

Module defects: 10 items: low 3 (items 1-3), trivial 6 (items 4-9), doc 1 (item 10); plus three core notes (not counted). Rows
defects: 1 (R1 high). Rows wip: **needed** (R1, one package `ts-rows`, ids 5500001-5500099, map event 5500090, quest start script
1560, quest end script 8181).

Old cards: none of this module's; three hits kept as other content (section 2).

Open checks: 11 (6.1-6.11).

New cards: 7, six led by One (Alliance), one by Orko alone (Horde):

| Folder | Cards |
|---|---|
| `Toogas-Quest` | ts-tooga, ts-tooga-lost |
| `Aquementas` | ts-aquementas |
| `Cuergos-Gold` | ts-cuergo |
| `Confront-Yehkinya` | ts-yehkinya |
| `Slickwick-Oil-Rig` | ts-slickwick, ts-slickwick-horde |
