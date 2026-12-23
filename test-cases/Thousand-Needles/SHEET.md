# Thousand Needles (map 1, zone 400): the audit sheet

Opus 5.5, 2026-11-14 (the coverage check of the zone module). Same structure as `test-cases/Loch-Modan/SHEET.md`,
`test-cases/Westfall/SHEET.md` and `test-cases/Wetlands/SHEET.md`; the escort model is Loch Modan's Miran, Westfall's Daphne and
Wetlands' Tapoke (an `npc_escortAI` started at a quest accept) with the escort lessons of `test-cases/Searing-Gorge/SHEET.md`.
the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards; measure the C++ first,
then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (LK5,
GR6 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.11.

It covers the whole module `modules/mod-zone-thousand-needles`: **six registered names** in one legacy file (`ts:509-546`), for
five quests of the zone:
- `npc_lakota_windsong` (Lakota Windsong 10646): an `npc_escortAI` (`ts:68-134`). At the accept of "Free at Last" (4904) she
  says -1000365, turns faction 33 and walks 46 points from Arnak Grimtotem's camp down to the Needles floor. At points 8, 14 and
  21 she calls out (-1000366, -1000367, -1000368) and two Grimtotem Bandits 10758 appear beside the path; at point 45 the player
  (with his group) has 4904 complete. Thalia Amberhide 10645 at Freewind Post ends it.
- `npc_paoka_swiftmountain` (Pao'ka Swiftmountain 10427): an `npc_escortAI` (`ts:157-217`). At the accept of "Homeward Bound"
  (4770) she says -1000362, turns faction 232 and walks 28 points from the Highperch to Whitereach Post. At point 15 she says
  -1000363 and three Highperch Wyverns 4107 appear; at point 26 she says -1000364; at point 27 the player has 4770 complete.
  Motega Firemane 10428 ends it.
- `npc_plucky_johnson` ("Plucky" Johnson 6626): a `ScriptedAI` with a gossip (`ts:233-330`). The chicken of the Shimmering
  Flats turns human for 120 s at a /beckon from a player who has "Get the Scoop" (1950) or at a /chicken from anyone; human, his
  gossip offers "Please tell me the Phrase.." to a 1950 holder, whose choice completes 1950. Magus Tirth 6548 gives and ends it
  (a Mage quest).
- `go_panther_cage` (Panther Cage 176195): a gameobject use hook (`ts:346-360`). Opened with the key of "Hypercapacitor Gizmo"
  (5151) by a player who has 5151, it frees the Enraged Panther 10992 inside (immune to players until then), which attacks the
  opener; its corpse drops the Gizmo 12946. Wizlo Bearingshiner 10941 gives and ends 5151.
- `npc_grenka_bloodscreech` (Grenka Bloodscreech 4490) and `event_test_of_endurance` (event 747): the Harpy Foodstuffs 20447
  used by a player who has "Test of Endurance" (1150) summon an invisible Grenka (`ts:482-507`), who sends Screeching Harpies
  4100 at the player at 5 s, 20 s and 35 s and shows herself and attacks at 35 s (`ts:389-471`); her corpse drops Grenka's Claw
  5843. Dorn Plainstalker 2986 gives and ends 1150.

With them, the base data those hooks lean on: the templates and spawns, the paths `script_waypoint` 10646 and 10427, the eight
texts `script_texts` -1000362..-1000369, the factions 14, 16, 33, 35, 104, 189, 232, 514, the spells 9192 and 9220, the two
gameobjects, the event 747, the quest chains 1149 -> 1150 -> 1151 and 1949 -> 1950 -> 1951, and the escort base
`ScriptedEscortAI.cpp` (the 100 yd lost check, the fail at death, the path end, `ResetEscort`, the hostile pull).

**Count:** 68 mechanic rows: M 37, E 13, U 18 (36 M read by a new card; W1 is a log read for the lab). **Cards: 5** new (`tn-`
prefix, none exist): tn-free-at-last, tn-homeward-bound, tn-panther-cage, tn-test-of-endurance, tn-get-the-scoop. No old card
covers the module. **Rows today** (fork/1181dev **3f14b1d81**, the base world and every dated update): Lakota, Pao'ka, Plucky
and Grenka have `ai_name` '' (Lakota, Pao'ka and Plucky `ReactorAI`-like idlers, Grenka an `AggressorAI`), quests 4904 and 4770
have no `StartScript`, event 747 has no `event_scripts`, the cage has no `gameobject_use_generic_script` or `gameobject_scripts`,
Plucky has no gossip menu and no EventAI, and nothing names 10646, 10427, 6626, 4490, 4904, 4770, 1950 or 747 in
`creature_movement_template`, `creature_ai_events`, any script table, `sql/d6` or `sql/wip_updates`. On a rows world **all five
quests can never be completed**: 4904, 4770 and 1950 are event quests (`SpecialFlags` 2) that only a script completes, the
panther of 5151 stays immune to players (its own EventAI re-adds the flag), and the Grenka of 1150 never appears; with them
the Horde's Tests chain (1151 on) and the Mage chain (1951 on) stop. **A rows wip package is needed** (R1, section 8.2; free ids
**4000001-4000099**, the block given to Thousand Needles; map events 4000010 and 4000020; quest start scripts 4904 and 4770;
event script 747). **D: 17** (rows wrong 11, open 1, module wrong 1, equal on both 4). **Module defects: 8 items** (low 2,
trivial 5, doc 1). **Rows defects: 1** (R1 high: none of the five has rows). **Lead faction (4.1):** the four Horde cards play
**Orko** alone (4904, 4770, 5151 and 1150 are Horde only, `RequiredRaces` 434, and their givers are Thunder Bluff NPCs); the
Plucky card plays **One** alone (1950 is open to both factions, Plucky and Tirth are neutral; but it is a Mage quest and no lab
character is a Mage, DECISIONS 2).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-thousand-needles/` on fork/1181dev **3f14b1d81** (the module's last commit **bfc12d0a1**), read by
  `git show`. This worktree is tc/tn-sheet off fork tc/cards-new-way. 548 + 22 lines of C++, the README and the conf:
  - `ts` = `src/thousand_needles.cpp` (548):
    - the header `ts:17-23` ("Quest support: 1950, 4770, 4904, 4966"); ContentData `ts:25-29` names `npc_lakota_windsong`,
      `npc_paoka_swiftmountain` and `npc_plucky_johnson` only.
    - Lakota: the enum `ts:41-56` (texts -1000365 START, -1000366 LOOK_OUT, -1000367 HERE_COME, -1000368 MORE, -1000369 END;
      quest 4904; NPC 10758; `FACTION_ESCORTEE` 33; ambush ids 0, 2, 4); the bandit spots `ts:58-66` (six points, two per
      ambush); `npc_lakota_windsongAI : npc_escortAI` `ts:68-113`: an empty `Reset` `ts:75`; `WaypointReached` `ts:77-98` (8:
      LOOK_OUT and ambush 1; 14: HERE_COME and ambush 2; 21: MORE and ambush 3; 45: `GroupEventHappens(4904)`);
      `JustRespawned` `ts:100-104` (IMMUNE_TO_NPC on, then the base); `DoSpawnBandits` `ts:106-112` (two 10758,
      `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN` 20 s, no attack order); the accept hook `ts:120-134` (for 4904: START to the player,
      `SetFactionTemporary(33, TEMPFACTION_RESTORE_RESPAWN)`, IMMUNE_TO_NPC off, `Start(false, player, quest)`; returns true
      for every quest). SAY_LAKO_END is defined and never said.
    - Pao'ka: the enum `ts:140-148` (texts -1000362 START, -1000363 WYVERN, -1000364 COMPLETE; quest 4770; NPC 4107); the
      wyvern spots `ts:150-155`; `npc_paoka_swiftmountainAI : npc_escortAI` `ts:157-197`: `WaypointReached` `ts:166-182` (15:
      WYVERN and three wyverns; 26: COMPLETE; 27: `GroupEventHappens(4770)`); `JustRespawned` `ts:184-188`; `DoSpawnWyvern`
      `ts:190-196` (three 4107, `TIMED_OR_DEAD` 20 s, no attack order); the accept hook `ts:204-217` (for 4770: START to the
      player, `SetFactionTemplateId(232)` (`FACTION_ESCORT_H_NEUTRAL_ACTIVE`, `ScriptMgr.h:2454`), IMMUNE_TO_NPC off,
      `Start(false, ...)`; returns true for every quest).
    - Plucky: the enum `ts:223-229` (`FACTION_FRIENDLY` 35, quest 1950, spells 9192 human, 9220 chicken); the gossip item
      `ts:231` ("Please tell me the Phrase.."); `npc_plucky_johnsonAI : ScriptedAI` `ts:233-305`: the constructor `ts:235-239`
      keeps the template faction; `Reset` `ts:244-255` (timer 120 s, the faction back, the gossip flag off, casts 9220 on
      himself); `ReceiveEmote` `ts:257-281` (/beckon with 1950 incomplete: faction 35, gossip flag, cast 9192; /chicken from
      anyone while the gossip flag is off: the same and the wave emote); `UpdateAI` `ts:283-304` (with the gossip flag on, a
      120 s timer: no victim -> `EnterEvadeMode`; a victim -> only the gossip flag off; then melee); `GossipHello` `ts:312-319`
      (the option for a 1950 holder; menu 720); `GossipSelect` `ts:321-330` (menu 738 and `AreaExploredOrEventHappens(1950)`).
    - the cage: a comment with SQL `ts:336-339`; `go_panther_cage` `ts:346-360` (with 5151 incomplete: the nearest living
      10992 within 5 yd loses SPAWNING and IMMUNE_TO_PLAYER and `AttackStart(player)`; returns false "for the cage to open").
    - Grenka: the enum `ts:366-370` (4490, 4100); `Harpies[]` `ts:378-387` (index 0, 1, 3: a harpy at (-5587.69, -1571.45,
      11.21); index 2: a harpy at (-5589.63, -1575.89, 11.75); index 4: Grenka at that spot, o 6.02);
      `npc_grenka_bloodscreechAI : ScriptedAI` `ts:389-471`: the constructor `ts:391-400` (SPAWNING, PACIFIED and
      IMMUNE_TO_NPC on, invisible, wave 0, timer 5 s); `DoSummon` `ts:411-418` (`TIMED_OR_DEAD` 60 s); `JustSummoned`
      `ts:420-427` (attack the stored player if alive); `SummonedCreatureJustDied` `ts:429-432` (`loot.clear()`); `UpdateAI`
      `ts:434-470` (5 s: harpy 0; +15 s: harpies 1 and 2; +15 s: harpy 3, her flags off, visible, `AttackStart(player)`; then
      melee).
    - the event: `ProcessEventId_event_test_of_endurance` `ts:482-507` (source the player, target the GO; a living 4490 within
      100 yd of the GO: return; else summon Grenka at `Harpies[4]`, 60 s, and store the player by a `static_cast`; always
      returns true).
    - `AddSC_thousand_needles` `ts:509-546`: the six names with their hooks.
  - `ldr` = `src/mod_zone_thousand_needles_loader.cpp` (22): `ldr:15` the switch `mod-zone-thousand-needles.Enable` (default on),
    `ldr:17` the "disabled ... no script registered" line, `ldr:21` "Thousand Needles's scripts registered from the module".
  - `readme` = `README.md`: `readme:14-15` "the names find no script, and the core gives the creatures their `ai_name`".
  - `conf` = `conf/mod-zone-thousand-needles.conf.dist`: `Enable = 1`.
- **Core** on fork/1181dev:
  - `sea` = `src/game/AI/ScriptedEscortAI.cpp`: the first point after 2500 ms `sea:30`, pathfinding between points on by default;
    `AssistPlayerInCombat` `sea:95-134` (needs `CanAssistPlayers`, flags_extra 0x100000); `MoveInLineOfSight` `sea:136-166`
    (an escort hostile to a unit in its attack distance attacks it); `JustDied` `sea:168-178` (`GroupEventFailHappens`);
    `JustRespawned` `sea:180-195` (the template faction back, the quest giver flag back); the path end `sea:245-283` (the
    quest giver flag back, `DisappearAndDie`, the spawn's respawn); the lost check `sea:307-327` (every 5 s out of combat, the
    player or his whole group dead or beyond 100 yd: fail and `ResetEscort`); `ResetEscort` `sea:332-349`; `UpdateEscortAI`
    `sea:351-359` (escorting and out of combat: the nearest hostile creature in its aggro range, not in combat, is made to
    attack it); `MovementInform` `sea:371-433`; `Start` `sea:468-527` (refused in combat or while escorting; npc flags 0
    `sea:513`); `GetAIInformation` `sea:550-555`; `ReturnToCombatStartPosition` `sea:557-` (`fPosY` as Z at `sea:574`).
  - `GameObject.cpp`: `Use` `:1541-1790`: an AI's `OnUse` (`:1549`), then the entry's `gameobject_use_generic_script` rows
    (`:1552-1571`, before the C++), then `sScriptMgr.OnGameObjectUse` (`:1581`, the `pGOHello` of `go_panther_cage`); DOOR
    `:1596-1602` (`UseDoorOrButton`, then `gameobject_scripts` by guid); GOOBER `:1722-1771` (quest gate `:1746-1751`,
    `OnProcessEvent` and else `event_scripts` `:1757-1758`, `RewardPlayerAndGroupAtCast` `:1771`). Under `.gm on` a GM is sent
    unspawned objects (`:1278-1284`).
  - `SpellEffects.cpp`: `SendLoot` `:1887-1945` (a DOOR or GOOBER opened by a lock spell goes through `Use`), `EffectOpenLock`
    `:1947-`.
  - `Player.cpp`: the accept `:14985-15003` (the C++ hook, then the quest's `StartScript`); `CanAddQuest` `:14701-14710` (the log
    room and the source item only: no class gate, so `.quest add` gives a Mage quest to anyone); `CanCompleteQuest`
    `:14712-` (an event quest stays incomplete until its event); `CanRewardQuest` `:14805-` (no class gate);
    `AreaExploredOrEventHappens` `:15952-15974`; `GroupEventHappens` `:15977-15992`; `GroupEventFailHappens` `:15994-16008`.
  - `Commands.cpp`: `.quest add` `:4110-4146`; `.quest status` prints "Quest ID: N - [STATUS] - Rewarded: Yes/No" (`:4276`).
  - `Conditions.h:273`: `CONDITION_SCRIPT_LOADED` 62 ("a creature's AI, a gameobject's use"), the gate of rows that stand in
    for a module's C++.
  - `Object.h:87`, `TemporarySummon.cpp:124-143`: `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN` (the timer runs only out of combat and
    alive; a fight resets it).
- **Rows** on fork/1181dev (`sql/base/tw_world_*.sql` and the dated `sql/database_updates/world/*.sql`):
  - `w0510` = `20260510092659_world.sql` (the full `creature_template`): 4100 `:5449` (Screeching Harpy, L28-29, faction 514,
    spell list 41000, EventAI); 4107 `:5452` (Highperch Wyvern, faction 16, EventAI); 4490 `:5750` (Grenka, L31, 1316 hp,
    faction 514, `ai_name` '', 'npc_grenka_bloodscreech'); 6548 `:7054` (Magus Tirth, faction 35, gossip 1702, npc flags 7);
    6626 `:7087` ("Plucky" Johnson, L1, 46 hp, faction 189, npc flags 0, unit flags 256, display 5369, `ai_name` '', gossip
    menu 0, 'npc_plucky_johnson'); 10427 `:8550` (Pao'ka, L30, 1192 hp, faction 104, npc flags 2, unit flags 4608,
    flags_extra 1572864, `ai_name` '', 'npc_paoka_swiftmountain'); 10428 `:8551` (Motega, faction 104); 10645 `:8653`
    (Thalia, faction 104); 10646 `:8654` (Lakota, as Pao'ka, spell_id1 13534 Disarm, 'npc_lakota_windsong'); 10758 `:8696`
    (Grimtotem Bandit, L25-26, faction 16, EventAI); 10941 `:8792` (Wizlo, faction 104); 10992 `:8824` (Enraged Panther,
    L30, 3409 hp, faction 14, unit flags 320, flags_extra 2 NO_AGGRO, EventAI); 2986 `:4490` (Dorn, faction 104).
  - `w0507` = `20260507165648_world.sql` (`quest_template`): 1149 (races 434, `StartScript` 1149, next 1150); 1150 (races 434,
    prev 1149, needs 5843 x1, next in chain 1151); 1949 (class 128, next 1950); 1950 (class 128, races 0, prev 1949,
    `QuestFlags` 10, `SpecialFlags` 2, next in chain 1951); 4770 and 4904 (races 434, `QuestFlags` 2, `SpecialFlags` 2, no
    prev); 4966 (races 434, `StartScript` 4966, prev 4881); 5151 (races 434, source item 12942, needs 12942 and 12946).
  - `rel` = `20260507184157_world.sql`: enders `:984-986` (2986: 1149-1151), `:2037-2038` (6548: 1949, 1950), `:2755` (10428:
    4770), `:2787` (10645: 4904), `:2859` (10941: 5151); givers `:7141-7143` (2986: 1149-1151), `:8211-8212` (6548: 1950,
    1951), `:8874` (10427: 4770), `:8901` (10638: 4966), `:8902` (10646: 4904), `:8989` (10941: 5151).
  - `u0508` = `20260508192404_world.sql` (`gameobject_template`): 176195 `:6757` (Panther Cage, type 0 DOOR, flags 32, lock
    1019, data2 327680, 'go_panther_cage'); 20447 `:1522` (Harpy Foodstuffs, type 10 GOOBER, flags 4, lock 43, quest 1150,
    event 747).
  - `u0511a` = `20260511053220_world.sql` (loot): `:20644` (10992 drops 12946, quest drop 100 %); `:155474` (4490 drops 5843,
    100 %).
  - `cre` = `tw_world_creature.sql:58` (map 1): 21594 Lakota (-4742.52, -2103.0, 83.71), respawn 300, spawn_flags 1; 21692
    Pao'ka (-5156.69, -1220.49, 48.79), 300; 21701 Plucky (-6185.16, -3936.33, -58.63), 300; 21705 Enraged Panther (-4688.74,
    -1434.57, -50.46), 600; 21693 Motega (-4915.57, -1381.18, -52.60); 21694 Wizlo (-4921.56, -1376.35, -52.53); 21593
    Thalia (-5480.67, -2456.03, 89.37); 21690 Dorn (-5183.59, -2806.95, -6.92); `cre:61` 2555470 Magus Tirth (-6198.71,
    -3877.27, -58.75). No spawn of 4490 or 10758 (summons only).
  - `go` = `tw_world_gameobject.sql:56-57`: 16775 Panther Cage (-4689.41, -1434.10, -50.55), respawn 180, state 1; Harpy
    Foodstuffs 17206 (-5567.63, -1574.00, 9.91), 17207 (-5573.47, -1570.52, 9.83), 17208 (-5570.18, -1571.24, 9.65), 300.
  - `swp` = `tw_world_script_waypoint.sql:44`: 10646 points 0-45 (waits 5000 at 8, 14, 21 and 45; 45's comment
    "SAY_LAKO_END"); 10427 points 0-27 (waits 2500 at 5, 5000 at 15, 10000 at 26; 27 "quest complete"). No
    `script_escort_data` for either.
  - `stx` = `tw_world_script_texts.sql:52`: -1000362..-1000369, all type 0 (say), language 1.
  - `sev` = `tw_world_scripted_event_id.sql:39`: (747, 'event_test_of_endurance').
  - `cae` / `cas` = `tw_world_creature_ai_events.sql` / `..._scripts.sql`: 1099201 (10992 AGGRO: remove unit flags 258),
    1099202 (10992 TIMER_OOC 1 s, once per reset: add 258), 1075801 (10758 flee at 15 %), 410001 (4100 flee at 15 %), 410701
    (4107 SPAWNED: Poison Proc 3616).
  - `st` = `tw_world_spell_template.sql`: 9192 `:7585` ('"Plucky" Resumes Human Form', transform into 6666, instant, duration
    index 4); 9220 `:7613` ('"Plucky" Resumes Chicken Form', transform into 6626, cast time index 4); 13534 `:10422` Disarm.
  - `fac` = `tw_world_faction_template.sql:51` (masks: 1 player, 2 Alliance, 4 Horde, 8 monster): 14 (our 8, hostile 1); 16
    (our 8, hostile 1); 33 (our 5, friendly 4, hostile 0); 35 (friendly to all); 104 (Thunder Bluff, our 4, friendly 4,
    hostile 2); 189 (neutral to all); 232 (our 5, friendly 4, hostile 8); 514 (our 8, hostile 1). None is changed by a dated
    update.
  - `nt` = `tw_world_npc_text.sql`: 720 -> broadcast 2706, 738 -> 2721. No `gossip_menu` 720 or 738 in the base.
  - quest scripts: `quest_start_scripts` has 1149 (Dorn's Test of Faith) and 4966 (Kanati's escort) in this zone; nothing at
    4904, 4770, 1950, 5151 or 1150 in `quest_start_scripts` or `quest_end_scripts`, and nothing at 747 in `event_scripts`,
    in the base or any dated update.
  - Later files touching these entries: `20260511154529` (quest texts), `20260516210743` (1949 next in chain 1950); none
    changes an AI, a script name, a spawn or a path. No `sql/d6` or `sql/wip_updates` package names this zone.

## 1. Inventory

### 1.1 Units, objects, texts, quests (map 1)

| Entry | Name | Template (`w0510`) | Spawn (`cre` / `go`) | Script |
|---|---|---|---|---|
| 10646 | Lakota Windsong | L30, faction 104, npc 2, unit 4608 (IMMUNE_TO_NPC, PVP), flags_extra 0x180000 (PVP, CAN_ASSIST) | 21594 in Arnak's camp (-4742.5, -2103.0, 83.7), 300 s, active | `npc_lakota_windsong` |
| 10427 | Pao'ka Swiftmountain | as Lakota | 21692 on the Highperch (-5156.7, -1220.5, 48.8), 300 s | `npc_paoka_swiftmountain` |
| 6626 | "Plucky" Johnson | L1, faction 189, npc 0, unit 256 (IMMUNE_TO_PLAYER), a chicken (5369) | 21701 in the Shimmering Flats (-6185.2, -3936.3, -58.6), 300 s | `npc_plucky_johnson` |
| 10992 | Enraged Panther | L30, 3409 hp, faction 14, unit 320, NO_AGGRO, EventAI | 21705 in the cage (-4688.7, -1434.6, -50.5), 600 s | none (EventAI) |
| 176195 | Panther Cage | DOOR, lock 1019 (the key 12942) | 16775 (-4689.4, -1434.1, -50.5), 180 s | `go_panther_cage` |
| 20447 | Harpy Foodstuffs | GOOBER, lock 43, quest 1150, event 747 | 17206, 17207, 17208 around (-5570, -1572, 10), 300 s | event 747 -> `event_test_of_endurance` |
| 4490 | Grenka Bloodscreech | L31, 1316 hp, faction 514, `ai_name` '' | summoned only | `npc_grenka_bloodscreech` |
| 4100 | Screeching Harpy | L28-29, faction 514, EventAI, list 41000 | many in the zone; Grenka's are summons | none |
| 10758 | Grimtotem Bandit | L25-26, faction 16, EventAI | summoned only | none |
| 4107 | Highperch Wyvern | L28, faction 16, EventAI | many on the Highperch | none |
| 10645, 10428, 10941, 2986, 6548 | Thalia, Motega, Wizlo, Dorn, Magus Tirth | givers and enders, no script | 21593, 21693, 21694, 21690, 2555470 | none |

Texts (`stx`, says, language 1; benilla shows them, unverified until a first run): -1000362 "Let's go $N. I am ready to reach
Whitereach Post."; -1000363 "Now this looks familiar. If we keep heading east, I think we can... Ahh, Wyvern on the attack!";
-1000364 "Thanks a bunch... I can find my way back to Whitereach Post from here. Be sure to talk with Motega Firemane; perhaps
you can keep him from sending me home."; -1000365 "Be on guard... Arnak has some strange power over the Grimtotem... they will
not be happy to see me escape."; -1000366 "Look out, the Grimtotem are upon us!"; -1000367 "Here they come."; -1000368 "More
Grimtotems are coming this way!"; -1000369 "Finally, free at last... I must be going now, thanks for helping me escape. I can
get back to Freewind Post by myself." (never said, LK11).

Quests: 4904 Free at Last (Lakota -> Thalia), 4770 Homeward Bound (Pao'ka -> Motega), 1950 Get the Scoop (Tirth -> Tirth,
Mages), 5151 Hypercapacitor Gizmo (Wizlo -> Wizlo), 1150 Test of Endurance (Dorn -> Dorn).

### 1.2 The ways

- **Lakota's path** (`swp` 10646): 932 yd (about 373 s at walk speed 2.5 yd/s, plus 20 s of waits), from her spawn 61 yd to
  point 0, east along the mesa (z 84-92) to point 27, then down the cliff road (z 64, 32, 11) to the floor at point 45
  (-5052.66, -1797.04, -54.73). Point 8 lies 215 yd from the spawn (about 88 s), point 14 323 yd, point 21 466 yd. The spawn
  camp holds **Arnak Grimtotem 21587** (10896, L29, 14 yd) and **a Grimtotem Reaver 21122** (10761, L28, 11 yd), both faction
  16: hostile to Orko and to Lakota at faction 33 (16's hostile mask holds the player bit of 33), so `sea:351-359` makes them
  attack her the moment she escorts. **Harb Foulmountain 21564** (14426, L27, faction 16, a patrol) passes 23 yd from point 8.
  No other hostile spawn within 25 yd of the path (the base `cre`; 6.10 covers the dated updates).
- **Pao'ka's path** (`swp` 10427): 751 yd (about 300 s plus 17.5 s of waits), over the Highperch to Whitereach Post, the end
  (-4920.68, -1100.03, -51.94) 281 yd north of Motega. Point 15 (-4992.46, -920.98, -4.98) lies 481 yd from the spawn (about
  195 s). Hostile spawns within 25 yd of a point (all hostile to Orko and to her at 232): wyverns 4107 21130 (point 0, 8 yd),
  21134 (point 3, 20 yd), 21139 (point 9, 23 yd), 21131 (point 11, 18 yd), 21138 (point 13, 18 yd), 21142 (point 14, 18 yd),
  21132 (point 15, 13 yd, wander 15); Highperch Consort 21148 (4109, point 1, 8 yd); Needles Cougar 21269 (4124, point 26,
  2 yd); Elder Cloud Serpent 21212 (4119, point 26, 24 yd); and a wyvern 21133 27 yd from her spawn. Pao'ka at 232 is hostile
  to monsters (hostile mask 8): she attacks them herself (`sea:136-166`) and pulls them (`sea:351-359`). The wyvern summon spots
  are 15, 23 and 32 yd from point 15.
- **The cage** stands 0.8 yd from the panther, 240 yd east of Wizlo at Whitereach Post, on the floor (z -50); a Venomous Cloud
  Serpent 21195 (4118, L26, faction 14, wander 15) spawns 27 yd away.
- **The Harpy Foodstuffs** lie in a harpy roost (about 1250 yd from Dorn); Grenka's spot is 20 yd west of them. No static
  hostile within 45 yd in `cre` (6.10 for the dated updates).
- **Plucky** stands 60 yd south of Magus Tirth in the Shimmering Flats; nothing hostile within 40 yd.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module registers its six names at start (`ldr:21`), or logs `ldr:17` and registers none | `ldr:12-22`, `conf` | the rows world logs `ldr:17` (or the module is not built) | none: a log read (6.11) | M | = | none |
| W2 | the subject's AI class tells the world: `npc_lakota_windsongAI`, `npc_paoka_swiftmountainAI`, `npc_plucky_johnsonAI`, `npc_grenka_bloodscreechAI` on a C++ world | `ts:115-118`, `ts:199-202`, `ts:307-310`, `ts:473-476`, `sea:550-555` | today a default AI (`ai_name` ''); `CreatureEventAI` after R1 | Setup: `.npc aiinfo` with the subject selected, the class recorded against the run's world (premise); the cage card records the panther's (EventAI on both) and relies on the run's world | M | = | all |
| W3 | the module unloaded at run time: a creature already spawned keeps its C++ AI until it respawns | `readme:14-15` | the rows from the next spawn | none: `module unload` is a console command | U | = | none |

### 1.4 Lakota, "LK" (quest 4904)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LK1 | at rest: faction 104, quest giver, IMMUNE_TO_NPC | `w0510:8654`, `ts:100-104` | the same (the template) | Setup premise: `.npc info` "Faction: 104." and "npcFlags: 2." | E | = | tn-free-at-last (premise) |
| LK2 | at the accept she says -1000365 to the player | `ts:124` | none (R1) | Accept: -1000365 ("Be on guard... Arnak has some strange power ...", benilla, unverified) in the monster-say record in acc-1..acc+3 | M | D1 | tn-free-at-last |
| LK3 | faction 33 until her respawn, IMMUNE_TO_NPC off | `ts:125-127` | none: 104 stays (R1) | Accept: `.npc info` at acc+1 "Faction: 33." | M | D1 | tn-free-at-last |
| LK4 | the escort starts walking; npc flags 0 | `ts:129-130`, `sea:468-527`, `sea:513` | none: "npcFlags: 2." stays (R1) | Accept: `.npc info` at acc+1 "npcFlags: 0." (the premise of every later step) | M | D1 | tn-free-at-last |
| LK5 | she walks points 0-45 (the first move 2.5 s after the start, pathfinding between points), 5 s waits at 8, 14, 21, 45; only out of combat | `swp`, `sea:30`, `sea:245-305`, `sea:371-433` | none: she stays (R1) | Ambush 1-3, Free: `.gps` on her every second: the first read within 3 yd of point 8, 14, 21, 45, marks a1, a2, a3, fr | M | D2 | tn-free-at-last |
| LK6 | point 8: -1000366 and two bandits at the two spots of ambush 1 | `ts:81-84`, `ts:106-112` | none (R1) | Ambush 1: -1000366 ("Look out, the Grimtotem are upon us!", benilla, unverified) in a1-1..a1+3; two wire `seen 10758` in a1-1..a1+4 | M | D2 | tn-free-at-last |
| LK7 | point 14: -1000367 and two bandits (ambush 2) | `ts:85-88` | none (R1) | Ambush 2: -1000367 in a2-1..a2+3; two wire `seen 10758` in a2-1..a2+4 | M | D2 | tn-free-at-last |
| LK8 | point 21: -1000368 and two bandits (ambush 3) | `ts:89-92` | none (R1) | Ambush 3: -1000368 in a3-1..a3+3; two wire `seen 10758` in a3-1..a3+4 | M | D2 | tn-free-at-last |
| LK9 | the bandits: no attack order; they come by their own aggro or by her pull (`sea:351-359`, one at a time while she is out of combat); 20 s out of combat and they vanish; they flee at 15 % | `ts:109-111`, `TemporarySummon.cpp:124-143`, `cae` 1075801 | none (R1, the same summons) | none judged: their `attack start by 10758 on ` lines and the "Grimtotem Bandit dies." count recorded per ambush | U | D2 | tn-free-at-last (recorded) |
| LK10 | point 45: the player (and his group at reward distance) has 4904 complete | `ts:93-96`, `Player.cpp:15977-15992` | none: **4904 can never be completed** (R1) | Free: the quest log's 4904 complete in fr-1..fr+3; `.quest status 4904` "[COMPLETE] - Rewarded: No" at fr+1 | M | D3 | tn-free-at-last |
| LK11 | -1000369 ("Finally, free at last ...") is never said (the path's own comment puts it at 45) | `ts:47`, `swp` | none | none judged: the monster-say record in fr-1..fr+8 recorded (module defect 1) | U | D13 | tn-free-at-last (recorded) |
| LK12 | her template's Disarm 13534 is cast by no AI on either mode | `w0510:8654`, `ts:68-113` | the default AI casts no `spell_id1` | none | E | = | none |

### 1.5 Pao'ka, "PK" (quest 4770)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PK1 | at rest: faction 104, quest giver, IMMUNE_TO_NPC | `w0510:8550`, `ts:184-188` | the same | Setup premise: "Faction: 104.", "npcFlags: 2." | E | = | tn-homeward-bound (premise) |
| PK2 | at the accept she says -1000362 to the player | `ts:208` | none (R1) | Accept: -1000362 ("Let's go <Orko>. I am ready to reach Whitereach Post.", benilla, unverified) in acc-1..acc+3 | M | D4 | tn-homeward-bound |
| PK3 | faction 232 (set as the template faction; the base restores 104 at her respawn), IMMUNE_TO_NPC off | `ts:209-211`, `sea:180-195` | none (R1) | Accept: `.npc info` at acc+1 "Faction: 232." | M | D4 | tn-homeward-bound |
| PK4 | the escort starts walking; npc flags 0 | `ts:213-214`, `sea:513` | none (R1) | Accept: "npcFlags: 0." at acc+1 | M | D4 | tn-homeward-bound |
| PK5 | she walks points 0-27, waits 2.5 s at 5, 5 s at 15, 10 s at 26; only out of combat | `swp`, `sea:245-305` | none (R1) | Wyverns, Home: `.gps` on her: the first read within 3 yd of point 15 and of point 26, marks w, c26 | M | D5 | tn-homeward-bound |
| PK6 | point 15: -1000363 | `ts:170-171` | none (R1) | Wyverns: -1000363 ("... Ahh, Wyvern on the attack!", benilla, unverified) in w-1..w+3 | M | D5 | tn-homeward-bound |
| PK7 | point 15: three wyverns 4107 at the three spots (20 s, no attack order; the third spot 32 yd off) | `ts:172`, `ts:190-196` | none (R1) | none judged: static wyverns 21142 and 21132 stand on the same leg, so a `seen 4107` cannot tell a summon from a spawn; the `attack start by 4107 on ` lines in w..w+25 recorded | U | D5 | tn-homeward-bound (recorded) |
| PK8 | point 26: -1000364 | `ts:174-176` | none (R1) | Home: -1000364 ("Thanks a bunch... ", benilla, unverified) in c26-1..c26+3 | M | D5 | tn-homeward-bound |
| PK9 | point 27 (after the 10 s wait): the player (and group) has 4770 complete | `ts:177-180` | none: **4770 can never be completed** (R1) | Home: the quest log's 4770 complete in c26+8..c26+14, mark h; `.quest status 4770` "[COMPLETE] - Rewarded: No" at h+1 | M | D6 | tn-homeward-bound |
| PK10 | at 232 she is hostile to monsters: she attacks the path's wyverns, the Consort and the cougar and pulls them; her points stall in each fight | `fac`, `sea:136-166`, `sea:351-359` | n/a today; R1 the same faction | none judged: her fights and the time from acc to w recorded (7.4) | U | D5 | tn-homeward-bound (recorded) |

### 1.6 The escort base, "ES" (both escorts)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ES1 | the path end: the quest giver flag back, `DisappearAndDie` (a real despawn) | `sea:245-283` | none (R1) | Free / Home: wire `gone 10646` in fr+4..fr+12; wire `gone 10427` in h-1..h+5 | M | D7 | tn-free-at-last, tn-homeward-bound |
| ES2 | the respawn after the spawn's 300 s at the spawn: faction back, IMMUNE_TO_NPC on, quest giver | `sea:180-195`, `ts:100-104`, `ts:184-188`, `cre` | the template on respawn (the same) | none: the cards end at the path end; a rerun's Setup premise reads "Faction: 104." and "npcFlags: 2." | U | = | none |
| ES3 | the lost check: the player (or his whole group) dead or beyond 100 yd, every 5 s out of combat: the quest fails, `ResetEscort` puts her home and she vanishes | `sea:307-349` | none (R1, D7) | none: Orko follows her; the core check is read by the Loch Modan and Westfall cards | U | D7 | none |
| ES4 | her death fails the quest for the group | `sea:168-178` | none (R1, D7) | none judged: a forbid on "Lakota Windsong dies." / "Pao'ka Swiftmountain dies." over the escort (a death is a run fault, not a mechanic read) | U | D7 | none |
| ES5 | the group: the credit to members at reward distance, the fail to every incomplete member | `Player.cpp:15977-16008` | R1 sketch | none: Orko plays alone (4.1) | U | D7 | none |
| ES6 | an accept while she is in combat or already escorting: `Start` refuses, the quest stays with no escort | `sea:468-479` | n/a | none: npc flags 0 hide the quest while she escorts; in combat only if something attacks her at rest (IMMUNE_TO_NPC) | U | = | none |
| ES7 | the escort assists the player (CAN_ASSIST) and the nearest hostile in its aggro range is made to attack it | `sea:95-134`, `sea:351-359`, `w0510` flags_extra | R1: none of this (a wip check) | none judged: the `attack start by ... on Lakota` lines recorded | U | D7 | tn-free-at-last, tn-homeward-bound (recorded) |

### 1.7 Plucky, "PJ" (quest 1950)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PJ1 | at rest: a chicken, faction 189, npc flags 0, immune to players; the AI casts 9220 on himself at creation | `w0510:7087`, `ts:244-255` | the template (no cast) | Setup premise: "npcFlags: 0." and "Faction: 189." | E | = | tn-get-the-scoop (premise) |
| PJ2 | a /beckon from a player without 1950 incomplete does nothing | `ts:259-267` | nothing (the same) | Beckon 0: `.npc info` at b0+2 "npcFlags: 0." | M | = | tn-get-the-scoop |
| PJ3 | a /chicken from anyone while the gossip flag is off: faction 35, gossip flag, cast 9192 (human form), wave | `ts:269-279`, `st:7585` | nothing (R1) | Chicken: `.npc info` at c+2 "npcFlags: 1." and "Faction: 35."; the target's buffs and the emote recorded | M | D8 | tn-get-the-scoop |
| PJ4 | his gossip without 1950: text 720, no option | `ts:312-319`, `nt` | no gossip (R1) | Chicken: One opens his gossip: the gossip event with 0 options (`GetNumGossipOptions()`), the text recorded (720 -> 2706, benilla, unverified) | M | D9 | tn-get-the-scoop |
| PJ5 | 120 s after, with no victim: evade and `Reset`: faction 189, gossip flag off, cast 9220 | `ts:283-294`, `ts:244-255` | nothing (R1) | Reset: `.npc info` every 2 s in c+116..c+132: the first "npcFlags: 0." with "Faction: 189.", mark r | M | D8 | tn-get-the-scoop |
| PJ6 | a /beckon from a 1950 holder: faction 35, gossip flag, cast 9192 (no wave) | `ts:259-266` | nothing (R1) | Beckon: `.npc info` at bk+2 "npcFlags: 1." and "Faction: 35." | M | D8 | tn-get-the-scoop |
| PJ7 | his gossip for a 1950 holder: the option "Please tell me the Phrase.." | `ts:314-317` | no gossip (R1) | Phrase: one gossip option (text recorded, benilla, unverified) | M | D9 | tn-get-the-scoop |
| PJ8 | the option: menu 738 and 1950 complete (the chooser alone) | `ts:321-330`, `Player.cpp:15952-15974` | none: **1950 can never be completed** (R1) | Phrase: the quest log's 1950 complete in ph..ph+3; `.quest status 1950` "[COMPLETE] - Rewarded: No" at ph+1; the text recorded (738 -> 2721) | M | D9 | tn-get-the-scoop |
| PJ9 | a /chicken while the gossip flag is on does nothing | `ts:271-272` | n/a | none: reading | E | = | none |
| PJ10 | the timer's end with a victim: only the gossip flag off, the timer not restarted, the faction left at 35; unreachable (35 is friendly to all, he is immune to players) | `ts:287-293` | n/a | none (module defect 5) | U | = | none |
| PJ11 | the human form's own duration (9192, duration index 4) against the 120 s timer | `st:7585` | the same spell after R1 | none judged: the form at c+60 recorded | U | = | tn-get-the-scoop (recorded) |

### 1.8 The panther cage, "PC" (quest 5151)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PC1 | the panther in the cage: faction 14, immune to players (unit 320), NO_AGGRO; its EventAI adds 258 (IMMUNE_TO_PLAYER, SPAWNING) 1 s out of combat after each reset | `w0510:8824`, `cae` 1099202 | the same (EventAI on both) | Setup premise: `UnitCanAttack('player', 'target')` false with the panther selected | E | = | tn-panther-cage (premise) |
| PC2 | the cage is a locked door (lock 1019, the key 12942 that 5151 gives); the key's Opening goes through `Use` and opens it | `u0508:6757`, `SpellEffects.cpp:1887-1945`, `GameObject.cpp:1596-1602` | the same | none judged: the cast and the door recorded | E | = | tn-panther-cage (recorded) |
| PC3 | at the use by a 5151 holder: the nearest living panther within 5 yd loses IMMUNE_TO_PLAYER and SPAWNING and attacks the opener | `ts:346-356`, `GameObject.cpp:1581` | none: the panther stays immune (R1) | Open: wire `attack start by 10992 on ` in u-1..u+5; `UnitCanAttack('player', 'target')` true at u+2 | M | D10 | tn-panther-cage |
| PC4 | the panther's fight: its AGGRO event removes 258 | `cae` 1099201 | the same | none: base EventAI on both | E | = | none |
| PC5 | the panther dies and drops the Gizmo 12946 (100 %); with the key, 5151 is complete | `u0511a:20644`, `w0507` | unreachable today (D10) | Fight: one "Enraged Panther dies." line, mark k; Loot: `GetItemCount(12946)` 1 at k+6; the quest log's 5151 complete; `.quest status 5151` "[COMPLETE]" | M | D10 | tn-panther-cage |
| PC6 | the use with no living panther within 5 yd (dead, 600 s) or without 5151 incomplete: the door opens, nothing else | `ts:348-350` | the same | none: a second run on the same world inside 600 s meets it (5.1) | U | = | none |
| PC7 | the hook returns false so the door opens; no `gameobject_scripts` for 16775 | `ts:358-359`, `GameObject.cpp:1596-1602` | the same | none | E | = | none |

### 1.9 Grenka, "GR" (quest 1150)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GR1 | the Harpy Foodstuffs: a GOOBER for 1150 holders only (the event and nothing else without 1150 incomplete) | `u0508:1522`, `GameObject.cpp:1746-1758` | the same | none: base core | E | = | none |
| GR2 | the event with no living Grenka within 100 yd: Grenka summoned (60 s), invisible, SPAWNING, PACIFIED, IMMUNE_TO_NPC | `ts:482-507`, `ts:391-400`, `sev` | none: no `event_scripts` 747 (R1) | Use: a forbid wire `seen 4490` in u..u+30 with a `gps_probe` before u+30 | M | D11 | tn-test-of-endurance |
| GR3 | a second use while she lives: nothing more | `ts:493-494` | n/a today | Use: a second use (17207) at u+2; Wave 1: exactly one wire `seen 4100` in u+3..u+10 | M | D11 | tn-test-of-endurance |
| GR4 | at 5 s one harpy at (-5587.69, -1571.45) attacks the user | `ts:440-444`, `ts:420-427` | none (R1) | Wave 1: wire `seen 4100` in u+3..u+8, mark h1; `attack start by 4100 on ` Orko in h1..h1+3 | M | D11 | tn-test-of-endurance |
| GR5 | 15 s later two harpies attack | `ts:445-450` | none (R1) | Wave 2: two wire `seen 4100` in h1+13..h1+18 | M | D11 | tn-test-of-endurance |
| GR6 | 15 s later a fourth harpy; Grenka loses her flags, shows and attacks the user | `ts:451-463` | none (R1) | Grenka: wire `seen 4490` in h1+28..h1+35, mark g; `attack start by 4490 on ` Orko in g..g+3; `.npc aiinfo` on her at g+1 (W2) | M | D11 | tn-test-of-endurance |
| GR7 | the harpies she summons die with no loot | `ts:429-432` | R1 cannot copy it (D12) | none judged: one harpy corpse looted, the loot window recorded | U | D12 | tn-test-of-endurance (recorded) |
| GR8 | Grenka fights in melee; she dies and drops Grenka's Claw 5843 (100 %): 1150 complete | `ts:469`, `u0511a:155474`, `w0507` | unreachable today (D11) | Grenka: one "Grenka Bloodscreech dies." line, mark k; Loot: `GetItemCount(5843)` 1 at k+6; the quest log's 1150 complete | M | D11 | tn-test-of-endurance |
| GR9 | the user dead or gone: the summons get no attack, Grenka shows at 35 s with no target and goes at 60 s out of combat | `ts:422-425`, `ts:456-459`, `TemporarySummon.cpp:124-143` | n/a | none (god mode) | U | = | none |
| GR10 | the stored player by a `static_cast` (safe only with the module's AI); a Grenka corpse does not block a new event (living only) | `ts:493`, `ts:502-503`, `Object.h:1102` | n/a | none (module defect 6) | U | = | none |
| GR11 | the harpies flee at 15 % | `cae` 410001 | the same | none: base EventAI | E | = | none |

### 1.10 The quests, "Q", and the hooks' value, "H"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | 4904: Lakota gives it to the Horde (434, from level 25), Thalia at Freewind Post ends it; an event quest, party accept | `w0507`, `rel:8902`, `rel:2787` | the same (but never complete, D3) | Turn-in: Orko turns 4904 in at Thalia; `.quest status 4904` "[COMPLETE] - Rewarded: Yes" at t+2 | M | D3 | tn-free-at-last |
| Q2 | 4770: Pao'ka gives it to the Horde, Motega ends it | `w0507`, `rel:8874`, `rel:2755` | the same (never complete, D6) | Turn-in: at Motega; "Rewarded: Yes" | M | D6 | tn-homeward-bound |
| Q3 | 1950: Tirth gives it to Mages after 1949 and ends it; 1951 next | `w0507`, `rel:8211`, `rel:2038` | the same (never complete, D9) | none judged: One is not a Mage (DECISIONS 2); the turn-in at Tirth recorded | U | D9 | tn-get-the-scoop (recorded) |
| Q4 | 5151: Wizlo gives it with the key 12942 and ends it with the key and the Gizmo | `w0507`, `rel:8989`, `rel:2859` | the same (never complete, D10) | Accept: `GetItemCount(12942)` 1 (premise); Turn-in: "Rewarded: Yes" | M | D10 | tn-panther-cage |
| Q5 | 1150: Dorn gives it after 1149, ends it with the claw; 1151 next | `w0507`, `rel:7142`, `rel:985` | the same (never complete, D11) | Turn-in: at Dorn; "Rewarded: Yes"; his dialog then recorded (1151) | M | D11 | tn-test-of-endurance |
| Q6 | 4966 (Kanati's escort) is named in the header but has no code here: rows on both modes (`quest_start_scripts` 4966, Kanati `ReactorAI`) | `ts:20`, `rel:8901` | the same | none: not this module's (module defect 8) | E | = | none |
| H1 | both accept hooks return true for every quest | `ts:133`, `ts:216`, `Player.cpp:14993` | n/a | none: the core ignores the value (module defect 7) | E | = | none |

### 1.11 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | Lakota's accept | -1000365, faction 33, npc flags 0, the escort starts | nothing | **rows wrong** (R1) | LK2, LK3, LK4 |
| D2 | Lakota's walk and the three ambushes | 46 points, three texts, six bandits | she stays | **rows wrong** (R1) | LK5-LK8 (LK9 recorded) |
| D3 | Lakota's end | 4904 complete for the group | nothing: 4904 can never be done | **rows wrong** (R1) | LK10, Q1 |
| D4 | Pao'ka's accept | -1000362, faction 232, npc flags 0, the escort starts | nothing | **rows wrong** (R1) | PK2, PK3, PK4 |
| D5 | Pao'ka's walk and the wyverns | 28 points, two texts, three wyverns | she stays | **rows wrong** (R1) | PK5, PK6, PK8 (PK7, PK10 recorded) |
| D6 | Pao'ka's end | 4770 complete for the group | nothing: 4770 can never be done | **rows wrong** (R1) | PK9, Q2 |
| D7 | the escort base | the path end vanish, the lost check, the fail at death, the group rules, the hostile pull | nothing; R1 a failure condition on the starter alone | **rows wrong** (R1; its group shape as Westfall's and Wetlands' D7, DECISIONS 6) | ES1 (ES3-ES5, ES7 U) |
| D8 | Plucky's emotes and his 120 s reset | the human form at /chicken (anyone) or /beckon (1950), back after 120 s | nothing | **rows wrong** (R1) | PJ3, PJ5, PJ6 |
| D9 | Plucky's gossip and the 1950 credit | menu 720, the option, menu 738, 1950 complete | no gossip; 1950 can never be done | **rows wrong** (R1) | PJ4, PJ7, PJ8, Q3 |
| D10 | the panther's release | flags off, it attacks the opener | the cage opens, the panther stays immune: 5151 can never be done | **rows wrong** (R1) | PC3, PC5, Q4 |
| D11 | Grenka's event | Grenka, three waves of harpies, her attack | nothing: 1150 can never be done, the Tests chain stops | **rows wrong** (R1) | GR2-GR6, GR8, Q5 |
| D12 | the loot of the harpies she summons | cleared at death | R1's summons keep the template's loot | **open**: no rows form clears a summon's loot (a wip check, DECISIONS 7) | GR7 (recorded) |
| D13 | Lakota's last line | never said | n/a | **module wrong** (module defect 1; DECISIONS 4) | LK11 (recorded) |
| D14 | the rows on a C++ world | the module's AIs and hooks | R1's rows inert or ended at once (1.12) | **equal on both** by design | 1.12 |
| D15 | the module unloaded at run time | a creature already spawned keeps the C++ AI | the rows from the next spawn | **equal on both** by design | W3 |
| D16 | the panther's own fight and the cage door | EventAI, the door | the same | **equal on both** | PC1, PC2, PC4, PC7 |
| D17 | Kanati's 4966 | rows (no C++ here) | rows | **equal on both** | Q6 |

### 1.12 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 10646, 10427, 6626, 4490 ('' today, 'EventAI' after R1) | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); `.npc aiinfo` prints the class |
| R1's `creature_ai_events` for them | no | no `CreatureEventAI` is made while the module is loaded |
| R1's `quest_template.StartScript` 4904 and 4770 and their `quest_start_scripts` | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` (`Player.cpp:14985-15003`); R1's first step ends the script on the shared 230121 ("the C++ runs", `SCRIPT_LOADED` on the giver, whose script is in the same module), as the Loch Modan, Westfall and Wetlands packages |
| R1's `creature_movement_template` 10646 and 10427 | no | read only by START_WAYPOINTS from R1's start scripts; the C++ walks `script_waypoint` |
| R1's `gameobject_use_generic_script` for 176195 | **yes, unless gated** | it runs before the C++ hook (`GameObject.cpp:1552-1571`); its row carries the condition "`SCRIPT_LOADED` on the cage, reversed" (`Conditions.h:273`: "a gameobject's use"), and no HANDLED flag, so the C++ hook and the door still run |
| R1's `event_scripts` 747 | no | `OnProcessEvent` returns true on a C++ world (`ts:482-506`), so `event_scripts` never start (`GameObject.cpp:1757-1758`) |
| R1's Plucky gossip (`gossip_menu_id` 720, `gossip_menu` 720 / 738, the option) | no | the script's `GossipHello` / `GossipSelect` answer first and return true (`ts:312-330`) |

Verdict: nothing doubles once R1 carries the gates.

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (433 flat cards) and every `test-cases/**` card on fork/tc/cards-new-way for
Thousand Needles, Lakota, Pao'ka / Paoka, Plucky, Grenka, panther cage, Wizlo, Motega, Thalia, Dorn, Tirth and the ids 10646,
10427, 6626, 4490, 10992, 176195, 20447, 747, 4904, 4770, 1950, 5151, 1150.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| `test-cases/Windhorn-Canyon/` (wh-narlgom, wh-narlgom-evade, wh-shalk, wh-lords, wh-storm-guardian; the sheet and `wh_cards.py`) | the Windhorn Canyon cards leave the instance by its Thousand Needles exit and `.instance unbind 820` | **keep**, not this module's | another module's dungeon; they name no creature, object, quest or script of mod-zone-thousand-needles |
| `test-cases/Molten-Core/Majordomo/a27p`, `_trash/a27p2`, `_trash/a27pc2` (and their flat twins) | "Commands.cpp:10992" in a comment | **keep**, unrelated | a source line number, not the panther |

The other flat-card hits are numbers of other things (the coordinate -8290 1950 in the b294 and a29 families, hp values,
timings). No green card of another zone names a subject of this module. Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (13): LK1, PK1, PJ1, PC1 (premises read on both modes), LK12, PJ9 (reading), PC2, PC4, PC7, GR1, GR11 (base core and
  base EventAI, equal on both), Q6 (not this module's), H1 (the core ignores the value).
- **U** (18):
  - W3: `module unload` is a console command.
  - LK9, PK7, PK10: the summons' and the escorts' fights: recorded; PK7's summons cannot be told from the static wyverns.
  - LK11: the missing line is a module defect: recorded, not judged.
  - ES2: the 300 s respawn is not waited for (a rerun's Setup reads it).
  - ES3, ES4, ES5, ES6, ES7: the core's lost check, death fail, group rules, refused start and pull; Orko alone follows and
    defends; ES3 is read by the Loch Modan and Westfall cards.
  - PJ10: unreachable; PJ11: recorded.
  - PC6: needs a dead panther or no quest.
  - GR7: recorded (D12); GR9: god mode; GR10: a code note.
  - Q3: One is not a Mage; the turn-in is recorded.
- **M without a card** (1): W1, a log read for the lab (6.11).

## 4. Party

- **Orko alone** for tn-free-at-last, tn-homeward-bound, tn-panther-cage and tn-test-of-endurance (`party = ["Orko"]`, `group =
  false`, no `companion`): the level 60 Orc Warrior, Horde. trt refuses a second Horde character today, and an Alliance
  partner cannot take these Horde-only quests or talk to their Thunder Bluff givers, so every Horde card is a one-man card.
- **One alone** for tn-get-the-scoop (`party = ["One"]`): the level 60 Human, Alliance; Plucky and Tirth are neutral.
- `.god on` in each Setup (god mode is on in every card): the bandits, the wyverns, the panther and the harpies cannot end
  a run.
- GM only for the setup, the travel and the reads: `.gm on/off`, `.god on`, `.go creature`, `.go xyz`, `.npc aiinfo`, `.npc
  info`, `.quest status`, `.gps`, and the named FALLBACKs (`.aoedamage` when a lab character cannot hold the foes off an escort,
  `.damage` to end a fight that does not end, `.quest add 1950` for a non-Mage). The accepts, the follows, the fights, the
  emotes, the gossip, the clicks, the loot and the turn-ins are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac`) | For Orko (Horde) | For One (Alliance) |
|---|---|---|---|---|
| Lakota 10646, Pao'ka 10427 | escorts, givers of 4904 / 4770 | 104 at rest; 33 / 232 while escorting | friendly; the quests (`RequiredRaces` 434) | hostile city faction at rest (104 hostile mask 2); no quest |
| Thalia 10645, Motega 10428, Wizlo 10941, Dorn 2986 | enders and givers | 104 (Thunder Bluff) | friendly | hostile; no quest |
| Plucky 6626, Magus Tirth 6548 | 1950 | 189 / 35 | neutral / friendly (1950 for a Mage) | the same (1950 for a Mage) |
| bandits 10758, wyverns 4107 | the ambushes | 16 | hostile | hostile |
| Enraged Panther 10992 | 5151 | 14 | hostile once freed | the same |
| Grenka 4490, harpies 4100 | 1150 | 514 | hostile | hostile |

Lead faction: **Orko** (Horde) for the four Horde cards: 4904, 4770, 5151 and 1150 are Horde only (`RequiredRaces` 434), and
every giver and ender is a Thunder Bluff NPC (faction 104, hostile to the Alliance). Rogo would do the same; Orko is the default
Horde lead. **One** for tn-get-the-scoop: 1950 has no race gate (races 0) and Plucky and Tirth are neutral, so neutral content
takes the default lead; its class gate (Mage) is DECISIONS 2.

## 5. Card plan (5 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| tn-free-at-last | `Free-at-Last` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Ambush 1; Ambush 2; Ambush 3; Free; Turn-in | W2, LK2-LK8, LK10, ES1, Q1 | about 9 min |
| tn-homeward-bound | `Homeward-Bound` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Wyverns; Home; Turn-in | W2, PK2-PK6, PK8, PK9, ES1, Q2 | about 7 min |
| tn-panther-cage | `Hypercapacitor-Gizmo` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Open; Fight; Loot; Turn-in | PC3, PC5, Q4 | about 3 min |
| tn-test-of-endurance | `Test-of-Endurance` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Use; Wave 1; Wave 2; Grenka; Loot; Turn-in | W2, GR2-GR6, GR8, Q5 | about 3 min |
| tn-get-the-scoop | `Get-the-Scoop` | One | i1 / i2 / w2 | i3 / w1 | Setup; Beckon 0; Chicken; Reset; Quest; Beckon; Phrase; Turn-in | W2, PJ2-PJ8 | about 5 min |

One card per subject for both modes: no `-cpp` twin. How each card tells the modes apart: W2 in Setup (or, in the test of
endurance, on Grenka once she shows), the class recorded against the run's world. The checks the rows do not meet today carry a
per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is green). No check reads a module defect of
8.2: those are recorded (LK11), not expect-failed.

Expected:
- tn-free-at-last: green on C++. **Red on rows** today at Accept (LK2-LK4: no text, "Faction: 104.", "npcFlags: 2."),
  expect-failed on i3 / w1 by R1; the later steps "nelze posoudit" by their premise (npcFlags 0). Green after R1.
- tn-homeward-bound: the same shape (PK2-PK4 at Accept).
- tn-panther-cage: green on C++. **Red on rows** at Open (PC3: no attack, the panther not attackable), expect-failed by R1;
  Fight, Loot and Turn-in "nelze posoudit" (no attack start). Green after R1.
- tn-test-of-endurance: green on C++. **Red on rows** at Wave 1 (GR3, GR4: no harpy) and Grenka (GR6), expect-failed by R1
  (GR2's forbid is green on rows: nothing appears); Loot and Turn-in "nelze posoudit". Green after R1.
- tn-get-the-scoop: green on C++ but Q3 (recorded). **Red on rows** at Chicken (PJ3, PJ4), Beckon (PJ6) and Phrase (PJ7, PJ8),
  expect-failed by R1; Beckon 0 (PJ2) green on both; Reset "nelze posoudit" (no human form). Green after R1.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 1 is per world, so the runs share
nothing. **Within one world:** the five cards touch different creatures and run in parallel, each on its own character slot
only if the lab allows two Orko runs (it does not: one Orko, so the four Orko cards run one after the other; tn-get-the-scoop
runs beside them). A rerun of an escort card on the same world needs the escort back (300 s after its path end); a rerun of the
panther card needs the panther back (600 s); a rerun of the Grenka card needs the last Grenka gone (60 s out of combat) and
1150 absent again (the Setup). **No cut into sub-cards:** an escort cannot start at a later point; the Plucky card's two halves
share the 120 s timer and the reset read.

### 5.1 Card spec

Build them with a generator `test-cases/Thousand-Needles/tn_cards.py` that copies the helpers of
`test-cases/Wetlands/wl_cards.py` (itself from `test-cases/Westfall/wf_cards.py` and `test-cases/Loch-Modan/lm_cards.py`) as
they stand (the `.npc aiinfo` read waited for, `trtwatch` for the monster-say record, the quest accept `trtaccept`, the quest
log read, the walk legs, the marks, the clock `until`s), the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py`
(`TargetUnit('player')` first, then `.gps`, then a plain wait), and the attack loop of `test-cases/Searing-Gorge/sg_cards.py`
(repeat `AttackTarget()` until a combat-log blow names the target).

Each card's `[card]`:
- `dungeon = "Thousand Needles"`, `family = "tn"`, `suites = ["Thousand-Needles"]`, `covers =
  ["modules/mod-zone-thousand-needles/"]`;
- `depends` = `core:modules/mod-zone-thousand-needles/`, the rows update `rows:<stamp of tn-rows>` (once R1 has its dated
  update), and `trt:crates/trt/`;
- `[setup]` per card (below): `quests_rewarded` for the prerequisites, `quests_absent` for the subject and its follow-ups;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on
  i3 / w1) and the lead faction line;
- `trash` per card (below), with the reason.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature <guid>` to the giver (or `.go xyz`
  to a named spot), wait 8 s; the subject selected by `TargetByName` (a frame late, then re-read); premises: alive, within the
  stated range and |dz| < 3, not in combat; the at-rest reads (LK1, PK1, PJ1, PC1); `.npc aiinfo` (W2); `ClearTarget()`; `.gm
  off`, then **2 s before any `seen` / `gone` check** (a GM is sent units and objects a player is not,
  `GameObject.cpp:1278-1284`, and they leave the client only at the next visibility pass).
- **Server-side quest premises by `.quest status <id>`** with the player selected (`TargetUnit('player')`): "Quest ID: N -
  [COMPLETE]", "[INCOMPLETE]" or "[FAILED]" (`Commands.cpp:4276`); never `.quest complete` as a premise (it leaves the counters
  at 0). 4904, 4770 and 1950 are event quests and read "[INCOMPLETE]" after the accept (`Player.cpp:14712-`); a quest with no
  objective at all would read "[COMPLETE] - Rewarded: No" at once, which none of these is. The quest log read is the player's
  view beside it.
- **benilla is the client**: the dialog, gossip, objective and monster-say texts it shows are assumptions until a first run
  records them; every quote of a text says "benilla, unverified" until then (7.8).
- **A chat forbid needs a chat line in its window**: every step with a chat or wire forbid ends with `gps_probe` before its last
  mark, so a silent window is read as silence and not as a dead log. Windows close on the end mark; a read printed after the
  mark that closes its window falls outside it.
- **No `wait_for` on a line one mode may never produce**: no text, no `seen` and no quest event of this module comes on a rows
  world today, so every step uses clock windows from the act's mark (FALLBACK windows, widened from the first C++ run) and the
  later steps fall to "nelze posoudit" by their premise. A timeout stops the whole run.
- **Count "dies" lines only**: a kill by the player prints "You have slain X!" and "X dies."; the cards count "X dies.".
- **The escort is followed, never led into a fight**: Orko follows the escort by `FollowUnit` (she is friendly; the client
  refuses `FollowUnit` on a hostile, so never on a bandit, a wyvern or Grenka), stays within 30 yd (the lost check is 100 yd),
  and **keeps her path clear**: her points run only out of combat (`sea:245-248`), so anything fighting her stalls her.
- **Defend without a swing until the foe is in melee reach**: while a foe still runs in, Orko holds; he swings only once it is
  in melee reach (`CheckInteractDistance('target', 3)` is 9.9 yd, outside melee reach, and a swing from there fails the step
  with "swing refused: range"); the attack loop then repeats `TargetByName(<foe>)` and `AttackTarget()` every 0.5 s until a
  combat-log blow of Orko's names the foe. `{ melee = true }` before every long wait in a fight step (Loch Modan review F1).
- **The named FALLBACK `.aoedamage 60 10`** (it hits the player's valid targets only; a friendly escort is untouched) when a
  foe of the escort still lives 20 s after its `seen`, or when the escort's `.gps` shows no progress for 20 s outside a wait;
  each use is named, and its count recorded per run.
- **Aggro and ground**: plan as if a level 60 pulls a hostile spawn from about 23 yd and a spawn near a walk leg's end within
  5 yd; every `.go` / walk spot below is on open ground, away from spawns, branches and tent flaps; a spot not yet seen in the lab
  is a 7.x point.
- **A respawn of a living creature is a place read**: a reset or `Respawn()` of a living creature sends no wire `gone` / `seen`
  to benilla; read such a return by `.gps` distance. The escorts' path end and the summons' despawns are real despawns (wire
  `gone`).
- **Every window hangs on a mark set by the act and ends inside its step.**
- **Travel legs** (Freewind Post, Whitereach Post, Dorn's camp, the roost) are `.go creature` / `.go xyz` hops named "travel"
  (a player flies or rides them; DECISIONS 9); every subject step is played on foot.

Per card:
- **tn-free-at-last** (Lakota 21594, Thalia 21593). Lead faction: Orko (Horde), because 4904 is Horde only and Lakota and
  Thalia are Thunder Bluff NPCs. `[setup]`: `quests_absent = [4904]`. `trash`: Arnak Grimtotem 21587 and the Grimtotem Reaver
  21122 stand 14 and 11 yd from her and attack her as soon as she escorts (`sea:351-359`); Orko kills both in Setup as a player
  would; Harb Foulmountain 21564 (a patrol near point 8) and the ambushes are met on the way.
  - Setup: as the rules, `.go creature 21594`; premises on Lakota (within 15 yd, LK1, W2). `.gm off`, 2 s. Clear: Orko
    targets Arnak, then the Reaver, by the attack loop (FALLBACK `.damage 5000` on each after 30 s, named); check (premise): two
    "dies" lines, one each. `forbid_err` from Setup.
  - Accept: `trtwatch()` armed; Orko opens Lakota's dialog (4 yd; click guid 21594), accepts 4904 (`trtaccept`), mark acc;
    `.quest status 4904` "[INCOMPLETE]" (premise). Checks: -1000365 in acc-1..acc+3 (LK2); at acc+1 `TargetByName('Lakota')`:
    `.npc info` "Faction: 33." (LK3) and "npcFlags: 0." (LK4); `.npc aiinfo` recorded (the EscortAI state). At acc+2 Orko
    `FollowUnit('target')`.
  - Ambush 1 (premise: npcFlags 0): `.gps` on Lakota every second in acc+60..acc+150: the first read within 3 yd of point 8
    (-4907.26, -2074.93), mark a1 (LK5). Checks: -1000366 in a1-1..a1+3 (LK6); two wire `seen 10758` in a1-1..a1+4 (LK6). Orko
    defends (the rules); "Grimtotem Bandit dies." counted and `attack start by 10758 on ` recorded (LK9); FALLBACK `.aoedamage`
    per the rules. A forbid on "Lakota Windsong dies." from acc to the card's end (ES4). After the fight `FollowUnit` again.
    `gps_probe` before the step's end.
  - Ambush 2 (premise: a1 set): `.gps` every second in a1+30..a1+150: within 3 yd of point 14 (-4879.57, -1976.99), mark a2
    (LK5). Checks: -1000367 in a2-1..a2+3; two `seen 10758` in a2-1..a2+4 (LK7). Defend as Ambush 1.
  - Ambush 3 (premise: a2 set): `.gps` in a2+40..a2+180: within 3 yd of point 21 (-4779.45, -1882.76), mark a3 (LK5).
    Checks: -1000368 in a3-1..a3+3; two `seen 10758` in a3-1..a3+4 (LK8). Defend as Ambush 1.
  - Free (premise: a3 set): `.gps` in a3+140..a3+280: within 3 yd of point 45 (-5052.66, -1797.04), mark fr (LK5). Checks: the
    quest log's 4904 complete in fr-1..fr+3 and `.quest status 4904` "[COMPLETE] - Rewarded: No" at fr+1 (LK10); wire `gone
    10646` in fr+4..fr+12 (ES1); the monster-say record in fr-1..fr+8 recorded (LK11: -1000369 is expected absent).
    `gps_probe` before the step's end.
  - Turn-in (premise: 4904 complete): `.go creature 21593` (travel), 8 s; Orko walks to 4 yd of Thalia, opens her dialog and
    turns 4904 in, mark t. Check: `.quest status 4904` "[COMPLETE] - Rewarded: Yes" at t+2 (Q1). Cleanup (not judged): none
    (the next Setup resets the quest; Lakota is back 300 s after fr).
- **tn-homeward-bound** (Pao'ka 21692, Motega 21693). Lead faction: Orko (Horde), because 4770 is Horde only and Pao'ka and
  Motega are Thunder Bluff NPCs. `[setup]`: `quests_absent = [4770]`. `trash`: the Highperch Wyvern 21133 (27 yd from her
  spawn) if it is within 25 yd at the hop; the path's wyverns, Consort, cougar and serpent (1.2) are met on the way: she attacks
  them herself (PK10), Orko kills what fights her.
  - Setup: as the rules, `.go creature 21692`; premises on Pao'ka (PK1, W2). `.gm off`, 2 s. `forbid_err` from Setup.
  - Accept: as tn-free-at-last's: -1000362 in acc-1..acc+3 (PK2); "Faction: 232." (PK3) and "npcFlags: 0." (PK4) at acc+1;
    `FollowUnit` at acc+2.
  - Wyverns (premise: npcFlags 0): `.gps` on Pao'ka every second in acc+150..acc+330: within 3 yd of point 15 (-4992.46,
    -920.98), mark w (PK5). Checks: -1000363 in w-1..w+3 (PK6); the `attack start by 4107 on ` lines in w..w+25 recorded
    (PK7); her fights and the time acc..w recorded (PK10). Defend per the rules; a forbid on "Pao'ka Swiftmountain dies." from
    acc to the card's end (ES4). `gps_probe` before the step's end.
  - Home (premise: w set): `.gps` in w+60..w+220: within 3 yd of point 26 (-4920.68, -1100.03), mark c26 (PK5). Checks:
    -1000364 in c26-1..c26+3 (PK8); the quest log's 4770 complete in c26+8..c26+14, mark h; `.quest status 4770` "[COMPLETE] -
    Rewarded: No" at h+1 (PK9); wire `gone 10427` in h-1..h+5 (ES1). `gps_probe` before the step's end.
  - Turn-in (premise: 4770 complete): Orko walks (run mode) the 281 yd south to Motega (FALLBACK `.go creature 21693`, named
    "travel"), opens his dialog and turns 4770 in, mark t. Check: "Rewarded: Yes" at t+2 (Q2).
- **tn-panther-cage** (Wizlo 21694, the cage 16775, the panther 21705). Lead faction: Orko (Horde), because 5151 is Horde only
  and Wizlo is a Thunder Bluff NPC. `[setup]`: `quests_absent = [5151]`. `trash`: the Venomous Cloud Serpent 21195 (27 yd from
  the cage, wander 15): if it is within 25 yd at the hop, Orko kills it first (attack loop; recorded).
  - Setup: as the rules, `.go creature 21694`; `.gm off`, 2 s.
  - Accept: Orko opens Wizlo's dialog and accepts 5151, mark acc; `.quest status 5151` "[INCOMPLETE]" and `GetItemCount(12942)`
    1 (premises, Q4). Then `.go xyz -4697.0 -1434.0 -50.5` (travel; the spot 8 yd west of the cage, a 7.5 point), wait 8 s;
    `TargetByName('Enraged Panther')`: alive, within 12 yd; `UnitCanAttack('player', 'target')` false (PC1, premise); `.npc
    aiinfo` recorded (EventAI on both). `ClearTarget()`.
  - Open: Orko walks to 3 yd of the cage and clicks it (click guid 16775; the key's Opening cast), mark u at the cast's end
    (the cast and the door recorded, PC2). Checks: wire `attack start by 10992 on ` in u-1..u+5 (PC3); at u+2
    `TargetByName('Enraged Panther')`, `UnitCanAttack('player', 'target')` true (PC3). `gps_probe` before the step's end.
  - Fight (premise: the attack start seen): the attack loop on the panther, `{ melee = true }`; check: one "Enraged Panther
    dies." in u..u+60, mark k (PC5). FALLBACK `.damage 4000` at u+60, named.
  - Loot (premise: k set): Orko loots the corpse (`InteractUnit('target')`, then the loot slot of 12946); checks:
    `GetItemCount(12946)` 1 at k+6; the quest log's 5151 complete and `.quest status 5151` "[COMPLETE]" at k+8 (PC5).
  - Turn-in: `.go creature 21694` (travel); Orko turns 5151 in at Wizlo, mark t; "Rewarded: Yes" at t+2 (Q4);
    `GetItemCount(12942)` recorded (the key taken).
- **tn-test-of-endurance** (Dorn 21690, the Harpy Foodstuffs 17208 and 17207). Lead faction: Orko (Horde), because 1150 is
  Horde only and Dorn is a Thunder Bluff NPC. `[setup]`: `quests_rewarded = [1149]`, `quests_absent = [1150, 1151]`. `trash`:
  none in `cre` within 45 yd of the foodstuffs (6.10 for the dated updates); every unit that fights Orko is a subject.
  - Setup: as the rules, `.go creature 21690`; `.gm off`, 2 s. Accept: Orko opens Dorn's dialog and accepts 1150 (Q5), mark
    acc; `.quest status 1150` "[INCOMPLETE]" (premise). `.gm on`, `.go xyz -5562.0 -1568.0 10.0` (travel; open ground 8 yd east
    of the foodstuffs, a 7.6 point), `.gm off`, 2 s. A forbid wire `seen 4490` over the step (no Grenka before the use).
  - Use: Orko walks to 3 yd of the foodstuffs 17208 and clicks them (click guid 17208), mark u; at u+2 he clicks 17207 (GR3).
    Check: a forbid wire `seen 4490` in u..u+30 with a `gps_probe` before u+30 (GR2: she is invisible).
  - Wave 1: wire `seen 4100` in u+3..u+8, mark h1 (GR4); exactly one `seen 4100` in u+3..u+10 (GR3: a second Grenka would send a
    second harpy now); `attack start by 4100 on ` Orko in h1..h1+3 (GR4). Orko defends (the rules); "Screeching Harpy dies."
    counted; the first harpy corpse looted, the loot window recorded (GR7).
  - Wave 2: two wire `seen 4100` in h1+13..h1+18 (GR5). Defend.
  - Grenka: wire `seen 4490` in h1+28..h1+35, mark g; `attack start by 4490 on ` Orko in g..g+3 (GR6); at g+1
    `TargetByName('Grenka')`, `.npc aiinfo` (W2, the class recorded). The attack loop on Grenka; one "Grenka Bloodscreech
    dies." in g..g+60, mark k (GR8; FALLBACK `.damage 1500` at g+60, named).
  - Loot (premise: k set): Orko loots her; `GetItemCount(5843)` 1 at k+6 and the quest log's 1150 complete (GR8).
  - Turn-in: `.go creature 21690` (travel); Orko turns 1150 in at Dorn, mark t; "Rewarded: Yes" at t+2 (Q5); his dialog then
    recorded (1151 offered).
- **tn-get-the-scoop** (Plucky 21701, Magus Tirth 2555470). Lead faction: One (Alliance), because 1950 has no race gate and
  Plucky and Tirth are neutral (faction 189 and 35): neutral content takes the default lead. `[setup]`: `quests_absent =
  [1950]`. `trash = "none"`: nothing hostile within 40 yd of Plucky or Tirth (1.2).
  - Setup: as the rules, `.go creature 21701`; `TargetByName('Plucky')`: premises within 10 yd, "npcFlags: 0." and "Faction:
    189." (PJ1); `.npc aiinfo` (W2). `.gm off`, 2 s; Plucky selected again.
  - Beckon 0: One `DoEmote('BECKON')` with Plucky selected, mark b0. Check: `.npc info` at b0+2 "npcFlags: 0." (PJ2, green on
    both).
  - Chicken: One `DoEmote('CHICKEN')`, mark c. Checks: `.npc info` at c+2 "npcFlags: 1." and "Faction: 35." (PJ3); his buffs
    (`UnitBuff('target', i)`) and any emote recorded; One opens his gossip (click guid 21701): the gossip event with
    `GetNumGossipOptions()` 0 (PJ4), the text recorded; `CloseGossip()`. At c+60 the form recorded (PJ11).
  - Reset (premise: c+2 read "npcFlags: 1."): `.npc info` every 2 s in c+116..c+132: the first "npcFlags: 0." with "Faction:
    189.", mark r (PJ5); his buffs at r+2 recorded (9220).
  - Quest: `.quest add 1950` with One selected (**FALLBACK, setup**: One is not a Mage, `Player.cpp:14701-14710`, DECISIONS 2),
    then `.quest status 1950` "[INCOMPLETE]" (premise).
  - Beckon (premise: r set and 1950 incomplete): `DoEmote('BECKON')` with Plucky selected, mark bk. Check: `.npc info` at
    bk+2 "npcFlags: 1." and "Faction: 35." (PJ6).
  - Phrase: One opens his gossip: one option (PJ7; the text recorded, "Please tell me the Phrase..", benilla, unverified);
    `SelectGossipOption(1)`, mark ph. Checks: the quest log's 1950 complete in ph..ph+3 and `.quest status 1950` "[COMPLETE] -
    Rewarded: No" at ph+1 (PJ8); the new gossip text recorded (738).
  - Turn-in (recorded, Q3): One walks 60 yd north to Tirth (legs (-6190.0, -3910.0), (-6197.0, -3882.0)), opens his dialog and
    tries the turn-in; the result recorded. Cleanup (not judged): `.npc info` at bk+125 "npcFlags: 0." recorded (Plucky a chicken
    again for the next run).

## 6. Open checks (the lab, read-only)

Eleven points (ten SELECT groups and one log read). Answer per world in the port notes,
then a section 9.x here. Points 1, 2, 3, 4 and 5 decide whether a world can run the cards.

1. The templates as each world has them (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_min`, `faction`, `npc_flags`, `unit_flags`, `gossip_menu_id`, `spell_id1`, `spell_list_id`, `ai_name`, `movement_type`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (10646, 10427, 6626, 4490, 4100, 4107, 10758, 10992, 10645, 10428, 10941, 2986, 6548, 10896, 10761);
   ```
   Expected: as `w0510` (1.1); `ai_name` '' for 10646, 10427, 6626, 4490; 'EventAI' for 4100, 4107, 10758, 10992.
2. The spawns (1.2, ES1, PC6):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type`, `spawn_flags` FROM `creature` WHERE `id` IN (10646, 10427, 6626, 10992, 10645, 10428, 10941, 2986, 6548, 4490, 10758, 10896, 10761);
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `state` FROM `gameobject` WHERE `id` IN (176195, 20447);
   SELECT * FROM `creature_addon` WHERE `guid` IN (21594, 21692, 21701, 21705);
   ```
   Expected: as `cre` / `go`; no 4490 or 10758 spawn; no addon.
3. The C++ paths (LK5, PK5):
   ```sql
   SELECT `entry`, `pointid`, `location_x`, `location_y`, `location_z`, `waittime` FROM `script_waypoint` WHERE `entry` IN (10646, 10427) ORDER BY `entry`, `pointid`;
   SELECT * FROM `script_escort_data` WHERE `creature_id` IN (10646, 10427);
   ```
   Expected: 46 and 28 points as `swp`; the waits of 1.2; no escort data.
4. The quests and their givers (Q1-Q6):
   ```sql
   SELECT `entry`, `Title`, `MinLevel`, `RequiredClasses`, `RequiredRaces`, `QuestFlags`, `SpecialFlags`, `PrevQuestId`, `NextQuestInChain`, `SrcItemId`, `ReqItemId1`, `ReqItemId2`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (1149, 1150, 1151, 1949, 1950, 1951, 4770, 4904, 4966, 5151);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (1150, 1950, 4770, 4904, 5151);
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (1150, 1950, 4770, 4904, 5151);
   ```
   Expected: as `w0507` and `rel` (`StartScript` 0 for 4904 and 4770).
5. Nothing else scripts them, and R1's ids are free (D1-D12, 1.12):
   ```sql
   SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` IN (10646, 10427, 4490);
   SELECT `id`, `creature_id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` IN (10646, 10427, 6626, 4490, 10992, 4100, 10758, 4107);
   SELECT `id`, `command` FROM `quest_start_scripts` WHERE `id` IN (1150, 1950, 4770, 4904, 5151);
   SELECT `id`, `command` FROM `quest_end_scripts` WHERE `id` IN (1150, 1950, 4770, 4904, 5151);
   SELECT `id`, `command` FROM `event_scripts` WHERE `id` = 747;
   SELECT `id`, `command` FROM `gameobject_scripts` WHERE `id` IN (16775, 17206, 17207, 17208);
   SELECT * FROM `gameobject_use_generic_script` WHERE `entry` IN (176195, 20447);
   SELECT COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 4000001 AND 4000099;
   SELECT COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 4000001 AND 4000099;
   SELECT COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 4000001 AND 4000099;
   SELECT COUNT(*) FROM `creature_ai_scripts` WHERE `id` BETWEEN 4000001 AND 4000099;
   SELECT `entry`, `text_id` FROM `gossip_menu` WHERE `entry` IN (720, 738);
   SELECT COUNT(*) FROM `gossip_menu_option` WHERE `menu_id` IN (720, 738);
   SELECT `condition_entry`, `type`, `value1`, `value2`, `flags` FROM `conditions` WHERE `condition_entry` IN (230121, 230126, 230130, 999);
   ```
   Expected: 0; only the base EventAI rows of 10992 (1099201, 1099202), 4100 (410001), 10758 (1075801), 4107 (410701); none;
   none; none; none; none; 0, 0, 0, 0; none; 0; 230121 = (62, flags 3) and the others where a shared package is applied.
6. The texts (LK2-LK11, PK2-PK8, PJ4, PJ8):
   ```sql
   SELECT `entry`, `content_default`, `type`, `language` FROM `script_texts` WHERE `entry` BETWEEN -1000369 AND -1000362;
   SELECT `ID`, `BroadcastTextID0` FROM `npc_text` WHERE `ID` IN (720, 738);
   SELECT `entry`, `male_text` FROM `broadcast_text` WHERE `entry` IN (2706, 2721);
   ```
   Expected: as `stx` (says, language 1); 720 -> 2706, 738 -> 2721.
7. The spells (PJ3, PJ5, PJ11, LK12):
   ```sql
   SELECT `entry`, `name`, `effect1`, `effectApplyAuraName1`, `effectMiscValue1`, `durationIndex`, `castingTimeIndex` FROM `spell_template` WHERE `entry` IN (9192, 9220, 13534, 3616);
   ```
   Expected: as `st`: 9192 a transform to 6666, duration index 4; 9220 a transform to 6626, cast time index 4.
8. The factions (LK3, PK3, PJ3, 4.1):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask` FROM `faction_template` WHERE `id` IN (14, 16, 33, 35, 104, 189, 232, 514);
   ```
   Expected: as `fac`.
9. The objects, the event and the loot (PC2, GR1, PC5, GR8):
   ```sql
   SELECT `entry`, `type`, `flags`, `data0`, `data1`, `data2`, `data3`, `data4`, `script_name` FROM `gameobject_template` WHERE `entry` IN (176195, 20447);
   SELECT * FROM `scripted_event_id` WHERE `id` = 747;
   SELECT `entry`, `item`, `ChanceOrQuestChance` FROM `creature_loot_template` WHERE (`entry` = 10992 AND `item` = 12946) OR (`entry` = 4490 AND `item` = 5843);
   SELECT `entry`, `LockID`, `name` FROM `item_template` WHERE `entry` IN (12942, 12946, 5843);
   ```
   Expected: as `u0508`, `sev` and `u0511a` (-100 both).
10. Anything else near the ways (1.2, 7.4): the creatures of map 1 within 25 yd of each path point, of the cage, of the
    foodstuffs and of Plucky, with their faction:
    ```sql
    SELECT c.`guid`, c.`id`, t.`name`, t.`faction`, c.`position_x`, c.`position_y`, c.`position_z`, c.`wander_distance`, c.`movement_type` FROM `creature` c JOIN `creature_template` t ON t.`entry` = c.`id` WHERE c.`map` = 1 AND ((c.`position_x` BETWEEN -5080 AND -4730 AND c.`position_y` BETWEEN -2170 AND -1820) OR (c.`position_x` BETWEEN -5200 AND -4900 AND c.`position_y` BETWEEN -1240 AND -880) OR (c.`position_x` BETWEEN -4720 AND -4660 AND c.`position_y` BETWEEN -1465 AND -1405) OR (c.`position_x` BETWEEN -5620 AND -5530 AND c.`position_y` BETWEEN -1610 AND -1530));
    ```
    Expected: the base spawns of 1.2 plus whatever the dated updates added (`20260620003740` adds creatures on map 1 in the
    zone, for example near (-4791.8, -1683.7) and (-4718.3, -1918.9)); a hostile within 25 yd of a path point is the escort's
    stall and gets a trash line in its card.
11. Config and log (W1): in each world's last startup log the module line (`ldr:21` on a C++ world; `ldr:17` or none on a rows
    world) and any line naming the scripts or the paths: `grep -n -E "mod-zone-thousand-needles|npc_lakota_windsong|npc_paoka_swiftmountain|npc_plucky_johnson|go_panther_cage|npc_grenka_bloodscreech|event_test_of_endurance|script_waypoint" Server.log DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. **Arnak's camp:** whether Arnak 21587 and the Reaver 21122 pull Orko at the hop, and whether anything else of the camp
   attacks Lakota at acc (`sea:351-359`); their respawn time against a rerun.
2. **Lakota's way:** the times acc -> a1 (about 90 s), a1 -> a2, a2 -> a3, a3 -> fr (about 190 s with the cliff road), and
   whether `FollowUnit` keeps Orko on the cliff road; whether pathfinding takes her another way down. Narrow the windows.
3. **The ambushes:** whether both bandits of each ambush engage (the escort's pull takes one at a time), how many swings, and
   whether the FALLBACK ran; Harb Foulmountain's patrol against point 8.
4. **Pao'ka's way:** how many fights she starts on the Highperch (PK10), the time acc -> w, and whether the third wyvern
   (32 yd off) ever engages before its 20 s end.
5. **The cage:** the spot 8 yd west of the cage on open ground; the key's Opening cast time and whether the key stays in the
   bags; the door's state after the use and its auto-close (data2 327680); the serpent 21195's wander.
6. **The foodstuffs:** the spot 8 yd east of them; the GOOBER's flags 4 and lock 43 for the click; whether the second click at
   u+2 is accepted while the first goes on; where the harpies stand and whether they reach Orko.
7. `.npc aiinfo`'s class strings per world (namespace `mod_zone_thousand_needles`, MSVC `struct ` prefix) and the EscortAI
   lines ("State=0x...") before, during and after an escort: set the expects from the first runs.
8. The texts as Orko and One see them: -1000362..-1000368 (and the absence of -1000369), the gossip 720 / 738 and the option
   in benilla's gossip window; set the quotes and drop "unverified".
9. **Plucky:** whether `DoEmote('CHICKEN')` / `DoEmote('BECKON')` with him selected reach `ReceiveEmote` (the emote's target);
   whether `.npc info` shows "npcFlags: 1." and "Faction: 35."; the human form's buff name and duration (PJ11).
10. `.quest add 1950` for One (Paladin or Warrior): the reply and `.quest status 1950` "[INCOMPLETE]"; whether Tirth lists 1950
    for a non-Mage turn-in (`Player.cpp:14805-` has no class gate; the dialog may).
11. The core under the world: whether the world's core has `ScriptedEscortAI.cpp:343` with the respawn Z (fork/1181dev since
    04b0c6e94) or X as Z (the tree of tc/cards-new-way); only the lost check (ES3, no card) reaches it.

## 8. Coverage check (Opus, 2026-11-14)

Independent inventory of the module (6 names: 4 AIs, 2 accept hooks, 2 gossip hooks, a gameobject hook and an event hook; 548 +
22 lines of C++, the README and the conf) against the world rows on fork/1181dev 3f14b1d81 and the escort base.

### 8.1 Every row to its card

Read by a card: W2 (all); LK2-LK8, LK10, ES1, Q1 (tn-free-at-last); PK2-PK6, PK8, PK9, ES1, Q2 (tn-homeward-bound); PC3,
PC5, Q4 (tn-panther-cage); GR2-GR6, GR8, Q5 (tn-test-of-endurance); PJ2-PJ8 (tn-get-the-scoop).

No card: M: W1 (log read, 6.11); E: LK1, PK1, PJ1, PC1 (premises), LK12, PJ9, PC2 (recorded), PC4, PC7, GR1, GR11, Q6, H1; U:
W3, LK9 (recorded), LK11 (recorded), PK7 (recorded), PK10 (recorded), ES2, ES3, ES4, ES5, ES6, ES7 (recorded), PJ10, PJ11
(recorded), PC6, GR7 (recorded), GR9, GR10, Q3 (recorded).

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/tn-module`), and none changes what a card judges; each is a
gameplay note or a clean-up that needs a decision before any change (A16: the C++ is the reference until proven wrong).

1. **Low.** `ts:47`, `ts:93-96`, `swp` (point 45's comment "SAY_LAKO_END"): Lakota's last line -1000369 ("Finally, free at
   last ...") is defined and never said; the player gets 4904 in silence and she vanishes 5 s later. The path's own comment
   proves the C++ wrong (D13). Fix: `DoScriptText(SAY_LAKO_END, m_creature)` at point 45.
2. **Low.** `ts:106-112`, `ts:190-196`: the ambush summons get no attack order. They come only by their own aggro or by the
   escort's one-at-a-time pull (`sea:351-359`); the third wyvern spot is 32 yd from point 15, outside the escort's aggro range,
   and every summon vanishes after 20 s out of combat, so an ambush can shrink unseen. Fix: attack the escort (or the player)
   in `JustSummoned`.
3. **Trivial.** `ts:120-134`, `ts:204-217`, `sea:468-479`: an accept while the escort is in combat or escorting (or with
   another AI) gives the event quest with no escort; the hook's value changes nothing, and nothing can complete it. Fix: fail
   the quest at once when `Start` did not run.
4. **Trivial.** `ts:209`: Pao'ka's faction is set as the template faction (`SetFactionTemplateId`), Lakota's as a temporary one
   restored at respawn (`ts:125`); the base restores the template's at every respawn (`sea:180-195`), so both end the same.
   Fix: use `SetFactionTemporary(232, TEMPFACTION_RESTORE_RESPAWN)` for one style.
5. **Trivial.** `ts:269-279`: the /chicken has no quest gate (any player turns Plucky human and gets a gossip with no option);
   it may be meant. `ts:287-293`: the timer's end with a victim drops only the gossip flag, leaves faction 35 and never restarts
   the timer; unreachable (35 is friendly to all and he is immune to players). Fix: gate or note; evade in both branches.
6. **Trivial.** `ts:378-387`: three of the four harpies share one spot; `ts:502-503`: the player stored through a `static_cast`
   of the summon's AI (safe only while 4490 keeps the module's AI); `ts:482-506`: the event returns true even when it does
   nothing, so no `event_scripts` 747 could ever run beside it; a user who leaves leaves Grenka to show untargeted (GR9). Fix:
   spread the spots, `dynamic_cast`, note.
7. **Trivial.** `ts:133`, `ts:216`: both accept hooks return true for every quest; the core ignores the value
   (`Player.cpp:14993`). Fix: return true only for the hook's quest.
8. **Doc.** `ts:17-23`: "Quest support: 1950, 4770, 4904, 4966": 4966 (Kanati) has no code here (rows, `quest_start_scripts`
   4966); ContentData `ts:25-29` names three of the six scripts; `ts:336-339` keeps an old SQL comment that the world already
   carries (`u0508:6757`); `readme:14-15`: "the core gives the creatures their `ai_name`": the four scripted creatures have
   `ai_name` '' and nothing else scripts their quests or the event, so an unloaded module leaves 4904, 4770, 1950, 5151 and
   1150 impossible. The brief's "a generic npc_escort" and "npc_panter" do not exist as scripts: `npc_panter` is only a comment
   title (`ts:332-334`) and the panther runs its EventAI. Fix: say so, list all six, drop the comment, name R1 once it exists.

A core note (not counted, not this module's; noted, not planned around): `ScriptedEscortAI.cpp:343`, `ResetEscort`'s teleport
home. On fork/1181dev it reads `NearTeleportTo(fRetX, fRetY, fRetZ, o)` since 04b0c6e94; the tree of tc/cards-new-way (and any
world built from an older core) still reads `NearTeleportTo(fRetX, fRetY, fRetX, o)`, X as Z. Both escorts reach it only through
the lost check (ES3): they vanish right after the teleport and respawn at the spawn, so a player sees nothing; a world log may
show the odd height. `ScriptedEscortAI.cpp:574` (`fPosY` as Z) is the other known one, already in the Loch Modan sheet.

Rows defects: **1**, in one rows wip package `tn-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). The
ids: **4000001-4000099**, the block given to Thousand Needles. Checked by `git grep` on fork/1181dev in `sql/`, `modules/` and
`src/`: no script, condition, EventAI, map-event or gossip id in the block. The numbers do occur in **other id spaces**: 66
`gameobject` guids 4000000-4000099 on map 1 in `tw_world_gameobject.sql:59` (their removal in `sql/tools/realm_specific_telabim.sql`)
and a summoned gameobject entry 4000001 in `modules/mod-miscellaneous/src/random_scripts_1.cpp:5303`, `:5332`, `:5595`; R1
writes no gameobject, so nothing collides (DECISIONS 3). The creature entry 40000 (Red Fox) exists with no EventAI; its
entry-times-100 EventAI ids would fall in the block, so R1's EventAI ids sit there first and a later Red Fox script must pick
other ids. In `test-cases/` only a recording card's comment names a test-DB creature guid 4000067 (`y6-rat-live`); no
`test-cases/*/SHEET.md` claims the block, and the other zone blocks (Loch Modan 3800001-, Ashenvale 3310001-, Winterspring
6180001-, Arathi Highlands 4500001-, Teldrassil 3568001-, Thunder Bluff 3057001-, Undercity 1018101-1018199, Silverpine's,
Western Plaguelands 2800001-, Westfall 5400001-, Searing Gorge 5100001-, Ironforge 5200001-, Durotar 1400001-, Moonwhisper
Coast 6300001-, Wetlands 1150001-) are all elsewhere; every id stays at or below 16777215 (`generic_scripts.id` /
`condition_entry` are mediumint). The quest start scripts **4904** and **4770** are the quests' own numbers (no
`quest_start_scripts` or `quest_end_scripts` 4904, 4770, 1950, 5151 or 1150 exists in the base or any update;
`quest_template.StartScript` of 4904 and 4770 is 0); the event script **747** is the Harpy Foodstuffs' event (no
`event_scripts` 747 anywhere); the gossip menus **720** and **738** are the C++'s own (`ts:317`, `ts:325`; npc_text 720 and 738
exist, no `gossip_menu` rows). Inside the block: conditions 4000001-4000009; the map events **4000010** (Lakota) and
**4000020** (Pao'ka) with their failure scripts 4000011 and 4000021; generic scripts 4000012-4000019 (Lakota),
4000022-4000029 (Pao'ka), 4000030-4000039 (Plucky), 4000040-4000044 (the cage), 4000045-4000059 (Grenka);
`creature_ai_events` / `creature_ai_scripts` 4000060-4000099. One dated update in `sql/database_updates/world/` (the next free
stamp at build time), a copy in `sql/d6/thousand_needles_as_rows.sql` and its restore file; each id deleted before it is
inserted, each statement guarded by `WHERE EXISTS (... entry AND script_name = '<the module's name>')`, the template and quest
updates by `ai_name = ''` / `StartScript = 0`, the shared conditions by `INSERT IGNORE`. Described here in prose; the SQL is the
wip step's. The models are `sql/d6/loch_modan_as_rows.sql` and the Westfall and Wetlands packages (an escort started by a quest
accept, its summons and their lines).

- **R1 (high): none of the five has rows** (D1-D11; D12 per its decision; D13 per DECISIONS 4). The package:
  1. Lakota 10646, Pao'ka 10427, Plucky 6626 and Grenka 4490 get `ai_name` 'EventAI' (inert on a C++ world, 1.12).
  2. **Lakota.** Quest 4904 gets `StartScript` 4904. Its `quest_start_scripts` 4904 (source Lakota, target the player): end on
     230121 (her script loaded); end if she is in combat or 4000010 runs (condition 4000001 = map event 4000010 active); TALK
     -1000365 to the player (`script_texts`, a negative id); faction 33 until her respawn (SET_FACTION with the restore flag, a
     wip check); MODIFY_FLAGS unit flags IMMUNE_TO_NPC off; npc flags 0; START_MAP_EVENT 4000010 (no time limit) with the
     failure condition 4000003 ("the starter dead or beyond 100 yd while Lakota is out of combat", with 230126 and 999, the
     Westfall and Wetlands shape) and the failure script 4000011; walk; START_WAYPOINTS on her own
     `creature_movement_template`, the first move after 2.5 s (a wip check of the delay field).
  3. `creature_movement_template` 10646: points 0-45 of `swp` as points 1-46, waits 5 s at the old 8, 14, 21, 45;
     `creature_movement_template` 10427: points 0-27 as 1-28, waits 2.5 s at 5, 5 s at 15, 10 s at 26. Pathfinding between
     points if the row form allows (a wip check).
  4. Lakota's point events (EventAI MOVEMENT_INFORM under 4000001; the inform key is the point less one, a wip check): 8 ->
     generic 4000012 (TALK -1000366, SUMMON_CREATURE 10758 at the two spots of `ts:60-61`, 20 s timed-or-dead, no attack
     target, as the C++); 14 -> 4000013 (-1000367, `ts:62-63`); 21 -> 4000014 (-1000368, `ts:64-65`); 45 -> 4000015
     (QUEST_EXPLORED 7 for 4904 with the group, `datalong3` 1; END_MAP_EVENT 4000010 success; after the 5 s wait the quest giver
     flag back and a despawn with the spawn's 300 s respawn, the C++ path end, ES1). Her death under 4000001: FAIL_QUEST 70 for
     4904 with the group (ES4). The failure script 4000011: FAIL_QUEST 70 for 4904 with the group, the quest giver flag back,
     home and despawn (the C++ `ResetEscort`, with the right Z).
  5. **Pao'ka.** The same for 4770 under 4000002 (map event 4000020): `quest_start_scripts` 4770 (TALK -1000362, SET_FACTION
     232, IMMUNE_TO_NPC off, npc flags 0, the map event with failure condition 4000004 and script 4000021, START_WAYPOINTS);
     point 15 -> 4000022 (TALK -1000363, SUMMON 4107 at the three spots of `ts:152-154`, 20 s timed-or-dead); point 26 ->
     4000023 (TALK -1000364); point 27 -> 4000024 (QUEST_EXPLORED 7 for 4770 with the group, END_MAP_EVENT success, the path
     end); her death and 4000021 as Lakota's.
  6. **Plucky.** `gossip_menu_id` 720 on 6626; `gossip_menu` 720 (text 720) and 738 (text 738); `gossip_menu_option` 720/0
     "Please tell me the Phrase.." under condition 4000005 (the player has 1950 incomplete), `action_menu_id` 738, its
     `action_script_id` 4000032 (QUEST_EXPLORED 7 for 1950, the chooser alone). EventAI RECEIVE_EMOTE 22: /beckon (7) under
     4000005 -> 4000030; /chicken (22) under 4000006 (his gossip flag off, a wip check of the condition form) -> 4000031. 4000030:
     SET_FACTION 35, npc flags GOSSIP on, CAST 9192 on himself, and after 120 s 4000033 (if the gossip flag is still on: the
     template faction, GOSSIP off, CAST 9220); 4000031: the same and EMOTE wave (3). The cast of 9220 at his spawn is not copied
     (the template's display is already the chicken).
  7. **The cage.** A `gameobject_use_generic_script` row for 176195, no HANDLED flag (the door opens as before), under
     condition 4000007 (the user has 5151 incomplete, and `SCRIPT_LOADED` on the cage reversed): generic 4000040 on the nearest
     living 10992 within 5 yd: MODIFY_FLAGS unit flags 0x102 off, ATTACK_START on the user. The panther's own EventAI then runs
     as on C++ (`cae` 1099201).
  8. **Grenka.** `event_scripts` 747 (source the player, target the foodstuffs): under 4000008 (no living 4490 within 100 yd of
     the object, a wip check of the condition form) SUMMON_CREATURE 4490 at (-5589.63, -1575.89, 11.75, 6.02), 60 s
     timed-or-dead, the player as her summoner. Her EventAI SPAWNED -> 4000045: MODIFY_FLAGS SPAWNING, PACIFIED, IMMUNE_TO_NPC
     on and invisible (a wip check of the rows' visibility command); after 5 s SUMMON 4100 at `ts:380`, attacking the summoner
     player; after 20 s two more (`ts:382-383`); after 35 s the fourth, her flags off, visible, ATTACK_START on the summoner (a
     wip check: the summoner's player as a target; else the nearest player within 40 yd, D note).
  9. Wip checks: the inform key; the 2.5 s first delay; SET_FACTION's restore flag; the Plucky "gossip flag off" condition and
     two overlapping 120 s timers; the rows' invisibility and the summoner target for Grenka; on i1, that no R1 script starts
     (230121 / `SCRIPT_LOADED` on the cage) and that event 747 runs only the C++.
  - Not copied: the harpies' cleared loot (D12, DECISIONS 7); the group-wide "all lost" rule (D7, DECISIONS 6); Lakota's
    missing line per DECISIONS 4 (copied only if the module is fixed); module defects 2, 3, 5, 6 as they stand (DECISIONS 5).
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for the four; the five cards turn green; their R1
  `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | LK2 / PK2 on no text; LK3 / PK3 on another faction; LK4 / PK4 on "npcFlags: 2." (rows today); LK5 / PK5 on no read near the point; LK6-LK8 on no text or fewer than two bandits; PK6 / PK8 on no text; LK10 / PK9 on no credit; ES1 on no `gone`; PJ2 on a human form for a non-holder; PJ3 / PJ6 on "npcFlags: 0."; PJ4 on an option for a non-holder; PJ5 on no reset; PJ7 on no option; PJ8 on no credit; PC3 on no attack (rows today); PC5 on no Gizmo; GR2 on a visible Grenka before 35 s; GR3 on two harpies at once; GR4-GR6 on no harpy or no Grenka; GR8 on no claw; Q1, Q2, Q4, Q5 on no reward |
| 2. GM-set vs played | (the characters: 4.1) played: the accepts, the follows, the fights, the emotes, the gossip, the clicks, the loot, the turn-ins; GM-set: the hops (travel, named), god mode, the reads, the quest premises by `quests_rewarded` / `quests_absent`, the named FALLBACKs (`.aoedamage 60 10`, `.damage`, `.quest add 1950`) |
| 3. places a player cannot reach | none: the camp, the cliff road, the Highperch, the cage, the roost and the Flats are open ground; the spots by the cage and the foodstuffs are 7.5 / 7.6 points |
| 4. which world | `.npc aiinfo` class of the subject (W2) in each Setup; the cage card by the run's world (the panther is EventAI on both) |
| 5. shortcut kills | none of a subject: the bandits, the harpies, the panther and Grenka fall to the player's swings; the `.damage` / `.aoedamage` FALLBACKs are named and counted; Arnak and the Reaver are trash, killed in Setup |
| 6. anchored windows | `acc`, `a1`, `a2`, `a3`, `fr`, `w`, `c26`, `h`, `u`, `h1`, `g`, `k`, `b0`, `c`, `r`, `bk`, `ph`, `t`, each set by the act and inside its step; clock windows only (no `wait_for`) |
| 7. scaled | none (the full paths, the full 120 s timer and the full waves are played) |
| 8. what the card does not see | the E and U rows (section 3); the summons' engagement (recorded); module defects 1-8 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("Script not found" on a rows world is the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-thousand-needles/`, `rows:<stamp of tn-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop to the giver, the quest by its dialog, a travel hop where the subject is far, the same-level premises, `.god on`, the W2 read; only the trash that attacks the escort at its start is cleared |
| 12. the lead's faction | Orko (Horde) for the four Horde quests; One (Alliance) for the neutral Mage quest (4.1, DECISIONS 1 and 2) |

## DECISIONS (for the reviewer; the default first)

1. The lead faction of the Horde cards.
   - Default: **Orko** alone for tn-free-at-last, tn-homeward-bound, tn-panther-cage and tn-test-of-endurance.
   - Alternative: Rogo, the same plan; no Alliance lead can take the quests, and trt refuses a second Horde character.
2. The Mage quest 1950 (tn-get-the-scoop).
   - Default: **One** (neutral content) with `.quest add 1950` as a named Setup FALLBACK (the core gives it to any class,
     `Player.cpp:14701-14710`); Tirth's offer to a Mage is not judged and the turn-in is recorded (Q3 U).
   - Alternative: a lab Mage character (none exists today); the card then takes 1949 rewarded and the quest at Tirth, and Q3
     becomes M.
3. The id block 4000001-4000099 and the gameobject guids that use the same numbers.
   - Default: keep the block: R1 writes only script, condition, EventAI, map-event and gossip ids, none of which shares a table
     with `gameobject` guids or gameobject entries.
   - Alternative: move R1 to a block no table uses (4000100-4000199 holds 84 such numbers too; a fresh check needed).
4. Lakota's missing last line (LK11, D13, module defect 1).
   - Default: the C++ is wrong by its own path comment: fix the module on `fix/tn-module` (say -1000369 at point 45), R1 says
     it at point 45 too, D13 closes as equal; the cards record the line either way.
   - Alternative: keep the silent C++ as the reference (A16): R1 copies the silence, item 1 stays a note.
5. The ambush summons without an attack order (module defect 2).
   - Default: a note; R1 copies the C++ (no attack target); the cards record the engagement and lean on the named FALLBACK.
   - Alternative: fix both: the summons attack the escort at once.
6. The lost check's shape on rows (D7).
   - Default: as the Loch Modan, Westfall and Wetlands packages: the failure condition on the starter alone, out of combat by
     condition 999. The group case (ES5) stays a U row.
   - Alternative: a new core condition "every online group member of the starter dead or beyond N yd", shared with those zones.
7. The harpies' cleared loot (GR7, D12).
   - Default: a wip check whether a rows summon can drop no loot (a summon flag, or a loot condition on "summoned by 4490"); if
     none, D12 is accepted as a difference and recorded.
   - Alternative: a core change (a summon option "no loot"), shared with any other module that clears a summon's loot.
8. The escorts' 300 s respawn (ES2).
   - Default: not waited for in the cards; a rerun's Setup reads it.
   - Alternative: a closing step that waits for the respawn (about 5 more minutes per escort card) and reads it by `.gps`
     distance at the spawn.
9. The travel legs (Thalia at Freewind Post, Wizlo and the cage, Dorn and the roost).
   - Default: `.go creature` / `.go xyz` hops named "travel"; every subject step on foot.
   - Alternative: the flight paths or the walks (several minutes per card, nothing more measured).

## Counts

68 mechanic rows: M 37, E 13, U 18. 36 of the 37 M are read by a card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (37) | W1, W2, LK2, LK3, LK4, LK5, LK6, LK7, LK8, LK10, PK2, PK3, PK4, PK5, PK6, PK8, PK9, ES1, PJ2, PJ3, PJ4, PJ5, PJ6, PJ7, PJ8, PC3, PC5, GR2, GR3, GR4, GR5, GR6, GR8, Q1, Q2, Q4, Q5 |
| E (13) | LK1, LK12, PK1, PJ1, PJ9, PC1, PC2, PC4, PC7, GR1, GR11, Q6, H1 |
| U (18) | W3, LK9, LK11, PK7, PK10, ES2, ES3, ES4, ES5, ES6, ES7, PJ10, PJ11, PC6, GR7, GR9, GR10, Q3 |

D: 17:

| Class | Count | D |
|---|---|---|
| open | 1 | D12 |
| module wrong | 1 | D13 |
| rows wrong | 11 | D1, D2, D3, D4, D5, D6, D7, D8, D9, D10, D11 |
| accepted | 0 | |
| equal on both | 4 | D14, D15, D16, D17 |

Module defects: 8 items: low 2 (items 1, 2), trivial 5 (items 3-7), doc 1 (item 8); plus one core note (not counted). Rows
defects: 1 (R1 high). Rows wip: **needed** (R1, one package `tn-rows`, ids 4000001-4000099, map events 4000010 and 4000020,
quest start scripts 4904 and 4770, event script 747, gossip menus 720 and 738).

Old cards: none of this module; the Windhorn Canyon cards use the Thousand Needles exit and the a27p family cites a source line
10992: keep, not this module's (section 2).

Open checks: 11 (6.1-6.11).

New cards: 5: tn-free-at-last, tn-homeward-bound, tn-panther-cage and tn-test-of-endurance led by Orko (Horde), tn-get-the-scoop
led by One (Alliance, neutral content).
