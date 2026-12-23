# The Hinterlands (map 0, zone 47): the audit sheet

Opus 5.5, 2026-11-15 (the coverage check of the zone module). Same structure as `test-cases/Westfall/SHEET.md`; the escort
model is Westfall's Daphne and Loch Modan's Miran (an `npc_escortAI` started at a quest accept); the GO-use model is the
`gameobject_use_generic_script` gate of the Arathi Highlands package. the owner’s rule of 2026-11-02: a zone is done like a
dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that differ from the
C++ are a rows defect unless the C++ is proven wrong). Row ids (RJ4, LB2, CC16 ...) are cited in the quotes of the cards to be
generated; D-numbers are the parity differences of section 1.8.

It covers the whole module `modules/mod-zone-hinterlands`: **three registered names**, legacy named scripts (`hl:811-831`):
- `npc_rinji` (Rin'ji 7780): an `npc_escortAI` (`hl:79-215`) and the quest accept hook (`hl:217-231`). The accept of 2742
  "Rin'ji is Trapped!" (Horde) opens his cage, gives him the escortee faction 33 and starts him on the 24 points of
  `script_waypoint` 7780: at point 1 he says 3787, at points 7 and 13 he calls an ambush (a Highvale Ranger and two Highvale
  Outrunners run in), at point 17 he says 3790, the escort's player (with his group) has 2742 complete, he runs from there and
  says 3817 and 3818 at 3 s steps; at point 23 he vanishes. A lost player (dead or beyond 100 yd) or his death fails 2742.
- `go_lards_picnic_basket` (Lard's Picnic Basket 179910, `hl:242-299`): a click while 7840 "Lard Lost His Lunch" is incomplete
  opens the basket, makes the player kneel and summons three Vilebranch Kidnappers 14748 (they carry the lunch 19034); the basket
  closes again 60 s later.
- `go_corrupted_crystal` (Corrupted Crystal 3000510, `hl:305-808`): a click while 80411 "An Infinite Hunt" is incomplete starts a
  16-tick show: Kheyna Spinpistol 81041, Chromie 91002 and two Bronze Drakonids 91000 come through time rifts, Antnormi 81265
  arrives through her portal, the drakonids, Chromie and Kheyna fight her; at 90 % health she yells and leaves (she is never
  killed), Chromie says -1780408, the starter gets the credit of the dummy 60373, and both walk out through a rift.

With them, the base data those hooks lean on: the templates, spawns and texts, the path, the Highvale and the kidnappers' own
EventAI rows, the cage, the basket, the crystal and the force field 3000511, the factions, the quests 2742 -> 2782, 7840 and
80409 -> 80410 -> 80411, the escort base `ScriptedEscortAI.cpp` (the 100 yd lost check, the fail, the assist, the end of the
path) and the GO use order of `GameObject::Use`.

**Count:** 78 mechanic rows: M 39, E 20, U 19 (38 M read by a new card; W1 is a log read for the lab). **Cards: 4** new (`hl-`
prefix, none exist): hl-rinji, hl-rinji-lost, hl-basket and hl-crystal. No old card covers the module. **Rows today**
(fork/1181dev **639ae9371**, the base world and every dated update): Rin'ji has `ai_name` '' (so `AggressorAI`), quest 2742 has
no `StartScript`, the basket and the crystal have no `gameobject_use_generic_script` row, `event_scripts` 8605 is empty, and
nothing names 7780, 2742, 7840, 80411, 179910, 3000510, 81041, 91002 or 81265 in `creature_movement_template`,
`creature_ai_events`, any script table, `sql/d6` or `sql/wip_updates`; no 14748, 81041, 91002, 91000 or 81265 is spawned anywhere.
On a rows world the accept is silent and the cage stays shut, the basket opens like any goober and gives nothing, and the crystal
(a button with no auto-close) opens for good at the first click and gives nothing: **all three quests can never be completed**
(2742 an event quest, `SpecialFlags` 2; 7840 needs the kidnappers' lunch; 80411 needs the dummy's credit), and with 2742 the
follow-up 2782. **A rows wip package is needed** (R1, section 8.2; free ids **5500301-5500399**, the block reserved for the
Hinterlands; map events 5500301 and 5500350; the quest start script 2742). **D: 16** (rows wrong 11, open 2, module wrong 0,
accepted 0, equal on both 3). **Module defects: 14 items** (medium 2, low 6, trivial 5, doc 1). **Rows defects: 1** (R1 high:
no quest of the module has rows). **Lead faction (4.1):** hl-rinji, hl-rinji-lost and hl-basket play **Orko** alone (Horde:
2742 and 7840 are Horde only, `RequiredRaces` 434, Rin'ji speaks Orcish, Lard is a Revantusk troll); hl-crystal plays **One**
alone (Alliance: 80411 is open to both, but the helpers take faction 11, Stormwind, during the fight, hostile to a Horde player).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-hinterlands/` on fork/1181dev **639ae9371** (the module's last commit **bfc12d0a1**, 2026-11-10),
  read by `git show`. This worktree is tc/hl-sheet off fork tc/cards-new-way 336a8c075. The escort base is the same at the
  core batch 2 merge **95b2bf9c4** and at fork/1181dev. 833 + 22 lines of C++, the README and the conf:
  - `hl` = `src/hinterlands.cpp` (833):
    - the header `hl:17-27` ("Quest support: 863, 2742, 7840": 863 has no code here); `DoAfterTime` `hl:35-39` (never called).
    - Rin'ji's enum `hl:45-60`: `SAY_RIN_FREE` 3787, `SAY_RIN_BY_OUTRUNNER` 3827, `SAY_RIN_HELP_1` 3862, `SAY_RIN_HELP_2` 3861,
      `SAY_RIN_COMPLETE` 3790, `SAY_RIN_PROGRESS_1` 3817, `SAY_RIN_PROGRESS_2` 3818, `QUEST_RINJI_TRAPPED` 2742,
      `NPC_RANGER` 2694, `NPC_OUTRUNNER` 2691, `GO_RINJI_CAGE` 142036, `FACTION_ESCORTEE` 33.
    - the ambush points `hl:67-77`: Spawn 1 (191.30, -2839.33, 107.39) and 2 (70.97, -2848.68, 109.46); MoveTo 1 (166.63,
      -2824.78, 108.15) and 2 (70.89, -2874.34, 116.68). Spawn to MoveTo 28.6 and 25.7 yd; MoveTo 1 is 2.3 yd from point 8,
      MoveTo 2 7.3 yd from point 14; Spawn 1 is 30.8 yd from point 7, Spawn 2 36.3 yd from point 13.
    - `struct npc_rinjiAI : public npc_escortAI` `hl:79-215`: `Reset` `hl:93-97` (post count 0, post timer 3000);
      `JustRespawned` `hl:99-105` (the flags reset, IMMUNE_TO_NPC set, then the base); `Aggro` `hl:107-123` (while escorting:
      an Outrunner as the first foe says 3827, once; then `if (urand(0, 3)) return;`, so one aggro in four gives 3862 or 3861,
      50/50, by Rin'ji); `DoSpawnAmbush` `hl:125-140` (one 2694 and two 2691 at Spawn[n], orientation 0,
      `TEMPSUMMON_TIMED_OR_CORPSE_DESPAWN` 60 s); `JustSummoned` `hl:142-146` (`SetWalk(false)`, `MovePoint` to MoveTo[n], no
      attack order); `WaypointReached` `hl:148-173` (no player -> nothing; 1 -> 3787 to the player; 7 -> ambush 1; 13 -> ambush
      2; 17 -> 3790, `GroupEventHappens(2742)`, `SetRun()`, post count 1); `UpdateEscortAI` `hl:175-214` (overrides the base:
      out of combat, escorting and post count > 0: every 3 s 3817, then 3818, to the player; the player not found ->
      `ForcedDespawn`; with a victim, melee only).
    - `QuestAccept_npc_rinji` `hl:217-231`: for 2742 the closest 142036 within `INTERACTION_DISTANCE` gets `UseDoorOrButton`;
      `SetFactionTemporary(33, TEMPFACTION_RESTORE_RESPAWN)`; IMMUNE_TO_NPC removed; `Start(false, player, quest)` (walk, no
      instant respawn); `return true` for every quest (`hl:230`).
    - the basket `hl:242-299`: `GOHello_go_lards_picnic_basket` `hl:247-263` (7840 INCOMPLETE -> `UseDoorOrButton`, the player
      `HandleEmote(EMOTE_ONESHOT_KNEEL)`, the AI `SetData(1, 1)`, three 14748 summoned by the GO with
      `TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT` 15 s at (408.75, -4823.33, 10.92, 4.70), (409.01, -4830.60, 10.58, 1.55) and
      (413.80, -4826.17, 11.11, 3.3); `return true` always, `hl:263`); its `GameObjectAI` `hl:266-296` (`BackTimer` 60 s from
      `SetData(1)`, then `ResetDoorOrButton`; the inner `BackTimer == 0` test `hl:284` is redundant).
    - the crystal's enum `hl:305-336`: `QUEST_AN_INFINITE_HUNT` 80411; `NPC_KHEYNA` 81041, `NPC_CHROMIE` 91002, `NPC_ANTNORMI`
      81265, `NPC_DRAKONID` 91000; `SAY_KHEYNA_1` -1780400 (unused), `_2` -1780402, `_3` -1780404, `_4` -1780406; `SAY_CHROMIE_1`
      -1780401, `_2` -1780403 (yelled), `_3` -1780405, `_4` -1780408; `YELL_ANTNORMI` -1780407; `SPELL_TELEPORT` 26638,
      `SPELL_BRONZE_AFFLICTION` 23170, `SPELL_WHELP_TRANSFORM` 8357, `SPELL_FROSTBOLT` 21369 and `SPELL_ARCANE_MISSILES` 15254
      (both unused); `GOB_CHROMIE_PORTAL` 81048 and `GOB_DRAGON_PORTAL` 91001 (creatures, despite the names); `GOB_FORCEFIELD`
      3000511.
    - `struct go_corrupted_crystal : public GameObjectAI` `hl:338-779`: `UpdateAI` `hl:363-729`, one tick per expired timer
      while `state` is false (the ticks in table CC); `CheckCanStartEvent` `hl:732`; `SetInUse` `hl:737-743` (the GO_STATE_ACTIVE
      and IN_USE lines commented out: the crystal does not change its look); `PassPlayer` `hl:745`; `DespawnGuid` `hl:750-754`;
      `Reset` `hl:757-777` (the flags, `state` true, `SetGoState(READY)`, IN_USE removed, the seven guids despawned).
    - `GOHello_go_corrupted_crystal` `hl:786-808`: needs `IsCurrentQuest(80411, 1)` (INCOMPLETE only); free -> `SetInUse`,
      `PassPlayer`, the **player** summons Kheyna at (658.04, -4105.24, 99.43), `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN` 5 min; busy ->
      the notification "Event in Progress" (`hl:800`); no crystal AI -> "Internal Error" (`hl:803`); no quest -> "Requires An
      Infinite Hunt" (`hl:806`); `return true` always (`hl:808`).
    - `AddSC_hinterlands` `hl:811-831`: `npc_rinji` (`GetAI`, `pQuestAcceptNPC`) `hl:815-819`; **the same object reused** for
      `go_lards_picnic_basket` (`hl:821-824`, no `new Script`); `go_corrupted_crystal` `hl:826-830`.
  - `ldr` = `src/mod_zone_hinterlands_loader.cpp` (22): `ldr:15` reads `mod-zone-hinterlands.Enable` (default true); `ldr:17`
    "[mod-zone-hinterlands] disabled by mod-zone-hinterlands.Enable -- no script registered"; `ldr:20` `AddSC_hinterlands()`;
    `ldr:21` "[mod-zone-hinterlands] Hinterlands's scripts registered from the module".
  - `conf` = `conf/mod-zone-hinterlands.conf.dist`: `Enable = 1`.
  - `readme` = `README.md` (17): taken from `src/scripts/world/hinterlands.cpp` (`readme:9`); "the core gives the creatures their
    `ai_name`" (`readme:14-15`, wrong: see item 14). No Hinterlands code is left in the core, `sql/d6` or `sql/wip_updates`.
- **Core** (fork/1181dev, `git show`):
  - `esc` = `src/game/AI/ScriptedEscortAI.cpp`: `DEFAULT_MAX_PLAYER_DISTANCE` 100 (`esc:17`); the first move after 2500 ms
    (`esc:30`); `MoveInLineOfSight` `esc:136-166` (the assist of the player's fight, the attack of a hostile in reach and sight);
    `JustDied` `esc:168-180` (the escorting guid cleared, `GroupEventFailHappens`); `IsPlayerOrGroupDeadOrAway` `esc:216-247`
    (a group: every online member dead, beyond 100 yd or not `IsCurrentQuest`; solo: dead or beyond 100 yd); the waypoint clock
    out of combat only (`esc:251`); the end of the path `esc:256-287` (`DisappearAndDie`, respawn only if instant); the lost check
    `esc:311-331` (every 5 s, out of combat, no quest giver flag: `JustDied(nullptr)` + `ResetEscort`); `ResetEscort`
    `esc:336-353` (the quest giver flag, a near teleport to the respawn X, Y, Z (fixed by 04b0c6e94), `DisappearAndDie`);
    the base `UpdateEscortAI` `esc:355-373`; the start `esc:505-523`; the `.npc aiinfo` line `esc:559`.
  - `go` = `src/game/Objects/GameObject.cpp`: `GO_ACTIVATED` `go:659-690` (a door or button resets only with a non-zero
    auto-close; a goober goes `GO_JUST_DEACTIVATED` at its cooldown); `GO_JUST_DEACTIVATED` `go:690-785` (a goober goes
    READY, then, if despawn-at-action or `animprogress` > 0, the despawn animation, loot READY and the respawn delay);
    `ResetDoorOrButton` `go:1503`; `UseDoorOrButton` `go:1513` (only from READY / NOT_READY); `Use` `go:1555-1760`: `AI()->OnUse`,
    then the `gameobject_use_generic_script` rows (`GO_USE_HANDLED` 0x1, `GO_USE_HANDLED_IF_MET` 0x2, `GO_USE_GATE` 0x4; the GO
    the source, the user the target), then for a player `sScriptMgr.OnGameObjectUse` (true returns), then the cooldown and the
    per-type code (a door / button `UseDoorOrButton` + `gameobject_scripts`; a goober `go:1742`: its quest gate, `eventId` ->
    `event_scripts`, the cast credit, IN_USE, ACTIVATED, the auto-close as cooldown).
  - `pl` = `src/game/Objects/Player.cpp`: `IsCurrentQuest` `pl:14615`; `GroupEventHappens` `pl:15994` (members at reward
    distance, not ghosts); `GroupEventFailHappens` `pl:16011` (only members with the quest INCOMPLETE).
  - `obj` = `src/game/Objects/Object.cpp:3106-3150`: `MonsterSay` / `MonsterYell(int32)` and `PMonsterSay(int32)` take a broadcast
    text when the id is > 0, else `GetMangosString`; `script_texts` is loaded into the same map (`smgr` =
    `src/game/ScriptMgr.cpp:5453`), so the negative ids and 66156 / 66157 resolve; `PMonsterSay` is LANG_UNIVERSAL;
    `PMonsterEmote("")` is an empty emote.
  - `cnd` = `src/game/Conditions.cpp:993-1000`: CONDITION_SCRIPT_LOADED 62 (a creature's script id or a GO's template
    `ScriptId` loaded; REVERSE 0x1, SWAP 0x2). The shared **230121** = (62, flags 3): true only while no script holds the name.
  - `cmd` = `src/game/Commands/Commands.cpp`: `.aoedamage` `cmd:2954` (default 1000 at 10 yd; the player's valid AoE targets
    only); `.quest status` `cmd:4276` ("Quest ID: N - [STATUS] - Rewarded: Yes|No (...)"); `.gobject info` `cmd:9756` (by DB
    guid or the selection: "GO State: %u, Loot State: %u" and the flags).
- **Rows** (fork/1181dev): `w0510` = `sql/database_updates/world/20260510092659_world.sql` (the creature templates: 7780 at
  `w0510:7558`, 2691 `:4264`, 2694 `:4267`, 14748 `:10344`, 81041 `:14144`, 81265 `:14165`, 91000 `:14200`, 91002 `:14202`);
  `w0508` = `20260508192404_world.sql` (the GO templates 142036 `:4125`, 179910 `:8139`); `w0804` = `20260804182219_world.sql:156`
  (3000510); `w0511` = `20260511053220_world.sql:61358` (14748 drops 19034 at -100, a quest drop); `cre` =
  `sql/base/tw_world_creature.sql:60` (the spawns); `swp` = `sql/base/tw_world_script_waypoint.sql` (7780, points 0-23); `qt` =
  `sql/base/tw_world_quest_template.sql` (2742 `qt:167`, 7840 `qt:169`, 80410 / 80411 `qt:170`); `bt` = the broadcast texts and
  `script_texts` of the ids above; `ar` = `sql/d6/arathi_highlands_as_rows.sql:68,76` (230121 as the first step's
  TERMINATE_CONDITION); `fac` = the faction templates (DBC).

## 1. Inventory

### 1.1 Units, objects, texts, quests (map 0)

| Unit / object | Entry | Template (`w0510`, `w0508`, `w0804`) | Spawn (`cre`) | Script |
|---|---|---|---|---|
| Rin'ji | 7780 | level 46, 2556 hp, faction 126, `npc_flags` 2, walk 1, run 1.14286, detection 18, `unit_flags` 4864 (PVP + IMMUNE_TO_NPC + IMMUNE_TO_PLAYER; 4352 after the accept; `.npc info` reads "Unit Flags: 37632." at rest and 37120 after the accept on both modes, the core adding USE_SWIM_ANIMATION 0x8000, `Creature.cpp:718-720`, i1-20261115-141155, w1-20261115-140942), `flags_extra` 1572864, `ai_name` '' | guid 93194 at (262.982, -2758.03, 122.636), respawn 350 | `npc_rinji` |
| Rin'ji's Cage | GO 142036 | door, faction 14, flags 32, `data2` 262144 (auto-close 4 s) | guid 46065 at (262.882, -2758.3, 122.553) | none |
| Highvale Outrunner | 2691 | 43-44, 2545-2642 hp, faction 1576, run 1.42857, spell list 26910 (Shoot), EventAI | many, respawn 350 (1.2) | none |
| Highvale Ranger | 2694 | 46-47, 2327-2415 hp, faction 1576, EventAI (Faerie Fire, flight) | many, respawn 350 | none |
| Highvale Marksman | 2693 | faction 1576 | guid 93531 at (226.3, -2779.0), 42.3 yd from the cage, by the path's segment 3-4 (with Scouts 93533, 93268, 93380 and Marksman 93528 within 30 yd); it fought Rin'ji from about acc+14 on both modes (1.2) | none |
| Vicious Owlbeast | 2927 | 42-43, faction 14 | guid 93467 at (42.8, -2898.6), wander 10, 25.4 yd from point 17 | none |
| Rin'ji's Secret | GO 142127 | quest giver / ender (2742 ends here) | guid 46007 at (-47.878, -4897.72, 20.09) | none |
| Lard | 14731 | Revantusk, gives and ends 7840 | guid 92884 at (-622.033, -4583.4, 11.77) | none |
| Lard's Picnic Basket | GO 179910 | goober, lock 43, `eventId` 8605, auto-close 300 s | guid 46196 at (408.8, -4826.95, 10.575), respawn 10 | `go_lards_picnic_basket` |
| Vilebranch Kidnapper | 14748 | 49, 3241 hp, faction 795, walk 1.19, EventAI (Execute, flight); drops 19034 at -100 (`w0511`) | none | none |
| Corrupted Crystal | GO 3000510 | button, faction 35, data all 0 (no auto-close) | guid 4009668 at (670.72, -4092.2, 100.71), respawn 0 | `go_corrupted_crystal` |
| Force field | GO 3000511 | flags 38 (LOCKED + INTERACT_COND + NODESPAWN); **`script_name` 'go_corrupted_crystal' too** (item 9) | none | (item 9) |
| Kheyna Spinpistol | 81041 | 60, 26600 hp, faction 35, `npc_flags` 2, `unit_flags` 4608, spell list 200071, EventAI, hits 1380-1507 | none | none |
| Chromie | 91002 | 63, 98621 hp, faction 35, rank 3, `ai_name` '' | none (the giver of 80411 is Chromie 10667 in Andorhal) | none |
| Bronze Drakonid | 91000 | 60, 550 hp, faction 35, spell list 142630, EventAI | none | none |
| Antnormi | 81265 | 60, 275000 hp (90 % = 247500), faction 50, rank 2, 409-527, spell list 102020, `ai_name` '' (not the Black Morass boss 65125) | none | none |
| Time Rift / her portal | 81048 / 91001 | creatures (summoned) | none | none |
| the dummy | 60373 | the credit of 80411 | none | none |

Texts (`bt`; heard in the 2026-11-15 first runs where a step reached them: 3787 as "Rin'ji says: Rin'ji is free!", Kheyna's literal line, -1780401 .. -1780408, 66156 and 66157 on both modes; 3790, 3817, 3818 never reached, still benilla, unverified): Rin'ji's 3787, 3790, 3817, 3818, 3861, 3862 in language 1 (Orcish); 3827 (the Outrunner's)
in language 0; Kheyna's literal line "%s, you're early! What fortune! I believe I've finally tracked-" (`hl:388`, no text id);
-1780401 .. -1780408 from `script_texts`; 66156 (Kheyna) and 66157 (Chromie) broadcast texts said with `PMonsterSay`.

Quests (`qt`):
- 2742 "Rin'ji is Trapped!": `MinLevel` 42, level 47, `RequiredRaces` 434 (Horde), flags 2, `SpecialFlags` 2 (an event quest),
  `NextQuestInChain` 2782; given by 7780, ended by GO 142127. 2782 "Rin'ji's Secret": `PrevQuestId` 2742, source item 8724.
- 7840 "Lard Lost His Lunch": `MinLevel` 44, `RequiredRaces` 434, flags 8, `ReqItemId1` 19034 x1; given and ended by Lard 14731.
- 80411 "An Infinite Hunt": `MinLevel` 60, `RequiredRaces` 0, `PrevQuestId` 80410 (whose prev is 80409), `NextQuestId` 80604,
  `ReqCreatureOrGOId1` 60373 x1; given and ended by Chromie 10667 (Andorhal).

### 1.2 The way in and the way

- **Rin'ji** sits in his cage at Highvale (262.98, -2758.03), with Highvale Rangers and Outrunners around (respawn 350):
  93294 (248.6, -2767.3, wander 10) 15.7 yd from him and 3.0 yd from the path's segment 2-3; 93527 (244.6, -2760.9, wander 10)
  4.5 yd from it; 93521 (224.7, -2753.9) 22.2 yd from segment 3-4; 93270 (144.3, -2846.9) 7.8 yd from segment 10-11; 93271
  (145.9, -2819.3) 14.4 yd from segment 8-9; farther 93532 (34.5 yd), 93522 (39.2), 93283 (52.9), 93274 (56.0). The Vicious
  Owlbeast 93467 wanders 25.4 yd from point 17. Under faction 33 (hostile to 1576 and 14) every one of them is a foe of Rin'ji
  and stalls the escort (the waypoint clock runs out of combat only, `esc:251`): **the Setup clears them** (5.1).
- **The first runs' fight:** a clear of the cage, points 8-11 and 17 only left the Highvale Marksman 93531 (226.3, -2779.0), 42.3
  yd from the cage by segment 3-4, with Scouts 93533, 93268, 93380 and Marksman 93528 within 30 yd of it. It attacked Rin'ji at
  about acc+14 on both modes (wire "attack start by 2693 on 7780", i1-20261115-141155 14:15:38.254, w1-20261115-140942
  14:11:43.146) and held the escort until he died ("hp- 7780 0/2556" at i1 14:17:06.918, w1 14:13:01.199): no ambush was
  reached. The Setup now clears in path order, the last cleared the last reached: 93531 (30 yd), the Scouts 93276 / 93297 by
  points 6-8 (35 yd from 93276, with 93277 and 93271), 93271 (25), 93270 (25), the Silvermane Wolf 93397 by point 13 (20), the
  owlbeast 93467 (20), then the cage (40). The lost card clears 93531 only: its Rin'ji meets it before the fail (w1-20261115-142548,
  14:27:15.173).
- The path (`swp`): 24 points; 95.9 yd to point 7, 203.8 to point 13, 288.7 to point 17, 491.8 to point 23; point 17 waits 7.5 s.
  At his walk (2.5 yd/s) point 7 comes about acc+41 s, point 13 about 43 s plus the first fight later, point 17 about 34 s plus
  the second fight later; after 17 he runs (8 yd/s) and reaches 23 about 33 s after point 17.
- **Away** (hl-rinji-lost): A = (380.0, -2800.0), 124 yd east-south-east of his cage, open ground by the spawn rows (the nearest
  Highvale 93280 at 39 yd of the route, 92879 at 51 yd of A); Rin'ji walks west, so the gap grows. Its height is a lab point
  (7.3; `hl_floor.tsv`).
- **The basket** stands on the shore at (408.8, -4826.95); nothing within 36 yd but Saltwater Snapjaws 2505 in the water (36-50
  yd). Lard is 1 km west at (-622.0, -4583.4): the card hops between them (`.go creature 92884`, `.go object 46196`), the
  FALLBACK of a 1 km walk.
- **The crystal** stands at (670.72, -4092.2, 100.71) on open ground; the nearest hostiles are Verdantine Boughguards 12477
  (level 62, faction 50) at 65-70 yd, respawn 1800; the whole show plays within 60 yd of the crystal.
- **Rin'ji's Secret** (GO 142127, guid 46007) is 2 km from point 17: the card hops (`.go object 46007`, FALLBACK).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); "Script not found" lines for the three names | the world log at start: a log read for the lab (6.11) | M | n/a | none |
| W2 | Rin'ji's AI | class `npc_rinjiAI` with the EscortAI line (`esc:559`) | `AggressorAI` today (`ai_name` ''); `CreatureEventAI` after R1 | `.npc aiinfo` on him in the Setup of hl-rinji and hl-rinji-lost, the reply waited for: the module class on i1 / i2 / w2, `AggressorAI` or `CreatureEventAI` on i3 / w1 | M | n/a (the proof) | hl-rinji, hl-rinji-lost |
| W3 | the GO cards' world | a `GameObjectAI` from the script | none | none: no command prints a GO's AI; hl-basket and hl-crystal name their world from the run (the header), and their gate step (LB1, CC1) shows the mode | E | n/a | none |
| W4 | the module unloaded while running | `UnloadModuleWhileRunning` rebuilds only creature AIs: a crystal or basket AI already made keeps running its code; a Rin'ji already spawned keeps his | the rows from the next use / accept / respawn | none: `module unload` is a console command | U | D15 | none |

### 1.4 Rin'ji's escort, "RJ" (quest 2742)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RJ1 | at the accept the cage opens | `hl:221-223`, `go:1513` | none: the cage stays shut (R1) | Accept: wire `go~ 142036 state 1 -> 0` in acc..acc+2; `.gobject info 46065` at acc+2 "GO State: 0" | M | D1 | hl-rinji, hl-rinji-lost |
| RJ2 | the cage shuts again after its 4 s auto-close | `go:659-690`, `w0508:4125` (`data2` 262144) | none (R1: the door's own reset) | Accept: wire `go~ 142036 state 0 -> 1` in acc+3..acc+8 | M | D1 | hl-rinji |
| RJ3 | he takes faction 33 (restored at respawn) and loses IMMUNE_TO_NPC | `hl:224-225` | none: "Faction: 126." stays (R1) | Accept: `.npc info` at acc+1 "Faction: 33." and "Unit Flags: 37120." (4352 + the core's 0x8000; measured on both modes) | M | D1 | hl-rinji, hl-rinji-lost |
| RJ4 | his npc flags go to 0 | `esc:513` | none: "npcFlags: 2." stays (R1) | Accept: the same `.npc info` "npcFlags: 0." | M | D1 | hl-rinji, hl-rinji-lost |
| RJ5 | point 1: 3787 to the player | `hl:153-155`, `bt` | none (R1) | Walk: 3787 in the monster-say record in acc+2..acc+15 (heard as "Rin'ji says: Rin'ji is free!" at acc+3.9 on the C++, acc+4.0 on the rows) | M | D2 | hl-rinji |
| RJ6 | he walks the 24 points of `script_waypoint` 7780, the first move 2.5 s after the accept | `hl:228`, `esc:30`, `swp` | none: he stays at the cage (R1) | Post: `.gps` on him at h+1 within 3 yd of point 17 (the coordinates from `swp`, 6.4) | M | D2 | hl-rinji |
| RJ7 | point 7: ambush 1, one Ranger and two Outrunners at Spawn 1, running to MoveTo 1 | `hl:157-160`, `hl:125-146` | none (R1) | Ambush 1: `seen 2694` x1 and `seen 2691` x2 in acc+30..acc+70 (a clock window, no `wait_for`), mark a1 at the first | M | D3 | hl-rinji |
| RJ8 | point 13: ambush 2 at Spawn 2, to MoveTo 2 | `hl:161-164` | none (R1) | Ambush 2: the same three `seen` in a1+40..a1+120, mark a2 | M | D3 | hl-rinji |
| RJ9 | the ambushers get no attack order; they fight by aggro (1576 hostile to 33 and to the Horde) | `hl:142-146` | R1 the same (MOVE_TO only) | none judged: their `attack start` lines recorded | E | = | hl-rinji (recorded) |
| RJ10 | the ambushers vanish 60 s after their summon, or at once when they die | `hl:133-137` (`TEMPSUMMON_TIMED_OR_CORPSE_DESPAWN`) | R1 the same despawn type | none judged: `gone 2694` / `gone 2691` recorded | E | = | hl-rinji (recorded) |
| RJ11 | his first aggro on an Outrunner: the Outrunner says 3827, once | `hl:111-116` | R1 (AGGRO event, the victim's entry) | none judged: which foe he meets first is not fixed; recorded | U | D3 | hl-rinji (recorded) |
| RJ12 | one aggro in four: 3862 or 3861 | `hl:118-122` | R1 (a 25 % AGGRO event) | none judged: random; recorded | U | D3 | hl-rinji (recorded) |
| RJ13 | point 17: 3790, then the escort's player (and his group at reward distance) has 2742 complete | `hl:165-170`, `pl:15994` | **never**: nothing completes the event quest (R1) | Post: 3790 in a2+25..a2+100, mark h; the quest log's 2742 complete (isComplete 1) in h..h+3; `.quest status 2742` "[COMPLETE] - Rewarded: No" at h+2 | M | D4 | hl-rinji |
| RJ14 | after point 17 he runs | `hl:169` | none (R1: SET_RUN) | none judged: his wire speed after h recorded (7.8) | U | D4 | hl-rinji (recorded) |
| RJ15 | 3817 at h+3 and 3818 at h+6, to the player, while out of combat | `hl:175-200` | none (R1: two delayed texts) | Post: 3817 in h+1.5..h+4.5, 3818 in h+4.5..h+7.5 (benilla, unverified) | M | D4 | hl-rinji |
| RJ16 | a fight after point 17 loses the post texts (the evade calls `Reset`, post count 0) | `hl:93-97`, item 8 | R1 copies the texts on a timer (DECISIONS 6) | none: the Setup clear leaves nothing to fight after 17 | U | D4 | none |
| RJ17 | the post texts with no player found: `ForcedDespawn` | `hl:185-195` | R1 (a wip check) | none: Orko stays with him | U | D4 | none |
| RJ18 | point 23: the end of the path: `DisappearAndDie`, no instant respawn (back after 350 s with faction 126, npc flags 2) | `esc:256-287`, `hl:228` (`Start(false, ...)`) | none (R1) | End: wire `gone 7780` in h+15..h+60 with Orko following; a forbid `seen 7780` for 10 s after it | M | D5 | hl-rinji |
| RJ19 | the lost escort: his player dead or beyond 100 yd, checked every 5 s out of combat: 2742 fails, he is put home and vanishes, back after 350 s | `esc:311-331`, `esc:336-353`, `pl:16011` | none (R1) | Away: Orko runs 124 yd off, mark l; the quest log's 2742 failed (isComplete -1) in l..l+20, mark f; `.quest status 2742` "[FAILED]" at f+1. Back: at the cage, 2 s after `.gm off`, a forbid `seen 7780` for 10 s with a `gps_probe` | M | D6 | hl-rinji-lost |
| RJ20 | his respawn restores faction 126, npc flags 2 and IMMUNE_TO_NPC | `hl:99-105`, `TEMPFACTION_RESTORE_RESPAWN` | R1: the template's, **measured wrong**: a respawn does not read the template's `unit_flags` again (`Creature.cpp` JUST_ALIVED; only `UpdateEntry` sets them), so the rows leave IMMUNE_TO_NPC off: "Unit Flags: 37120." after `.respawn` on i3-20261115-162730, "37632." on the C++ i2-20261115-161831; a rows defect (a SPAWNED row that sets 0x200 is missing) | Back: `.gm on`, Rin'ji selected, `.respawn` (FALLBACK; it takes only a selected creature: with the player selected it answers "You should select a creature.", i1-20261115-142934), `.gm off`; he is seen by the player alive by the cage; `.npc info` "Faction: 126.", "npcFlags: 2.", "Unit Flags: 37632." | M | D6 | hl-rinji-lost |
| RJ21 | the group: the credit for members at reward distance; the fail only when every online member is lost, a member not INCOMPLETE on 2742 counting as lost | `esc:216-247` (95b2bf9c4), `pl:15994-16026` | R1: CONDITION_ESCORT with the group flag | none: a Horde group needs a second Horde character, which trt refuses | U | D7 | none |
| RJ22 | his death fails 2742 for the group | `esc:168-180` | R1: the failure condition | none: a GM kill of a friendly NPC is a shortcut | U | D6 | none |
| RJ23 | while escorting he joins the player's fight and attacks a hostile in reach and in sight | `esc:136-166` | R1: ASSIST_UNIT on the starter's foe (DECISIONS 6) | none judged: every fight on the way is his already | U | D3 | none |
| RJ24 | his `UpdateEscortAI` replaces the base: no passive pull, no spell list (he has none) | `hl:175-214`, `esc:355-373` | none needed | none: no effect | E | = | none |
| RJ25 | the accept hook returns true for every quest | `hl:230` | none | none: he gives one quest | E | = | none |
| RJ26 | the waypoint clock runs out of combat only: the ambush fights pause him | `esc:251` | R1: a wip check (the waits pause in combat) | none judged: the a1 / a2 windows allow for it | E | = | none |
| RJ27 | a second accept while he escorts: his npc flags 0 hide the quest | `esc:513` | R1: the start script ends while 5500301 runs | none: a second Horde player is needed | U | = | none |
| RJ28 | `ResetEscort` teleports to the respawn X, Y, Z (the Z-as-X bug fixed by 04b0c6e94) | `esc:344-347` | R1: a near teleport home | none: the vanish hides it; a core note | E | = | none |

### 1.5 Lard's Picnic Basket, "LB" (quest 7840)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LB1 | a click without 7840 INCOMPLETE does nothing, and the basket stays shut (the hook returns true before the goober's own code) | `hl:247-263`, `go:1555-1760` | **the goober opens** (state 0), runs the empty event 8605, gives nothing (R1) | Gate: click at mark g; a forbid `seen 14748` in g..g+6 with a `gps_probe`; `.gobject info 46196` at g+2 "GO State: 1" | M | D8 | hl-basket |
| LB2 | a click with 7840 INCOMPLETE opens the basket | `hl:252`, `go:1513` | none (R1) | Open: wire `go~ 179910 state 1 -> 0` in c..c+7, mark c at the click (the use comes at the end of the Opening cast, c+4.8 on both modes, 7.6) | M | D9 | hl-basket |
| LB3 | the player kneels | `hl:253` | none (R1: an emote on the target) | none judged: a shot at c+5.2 for eyes (the wire's `emote 16 by player` at c+4.8, 7.6) | U | D9 | hl-basket (shot) |
| LB4 | three Vilebranch Kidnappers at three spots by the basket, gone 15 s out of combat | `hl:255-262` | none (R1) | Open: three `seen 14748` in c..c+7 (c+4.8, in the open's tick) | M | D9 | hl-basket |
| LB5 | the kidnappers fight with their own rows (Execute, flight) | `w0510:10344` | the same rows | none judged: recorded | E | = | hl-basket (recorded) |
| LB6 | a kidnapper drops the lunch 19034 (a quest drop), so 7840 is complete | `w0511:61358`, `qt:169` | **never**: no kidnapper on rows (R1) | Fight: three "Vilebranch Kidnapper dies." in c+5..c+45; auto-loot; `trtcount(19034)` 1; `.quest status 7840` "[COMPLETE]" | M | D9 | hl-basket |
| LB7 | the basket shuts 60 s after the click | `hl:266-296`, `go:1503` | rows today: the goober's 300 s auto-close; R1 the same 60 s | Close: wire `go~ 179910 state 0 -> 1` or `go- 179910` in c+57..c+66 | M | D10 | hl-basket |
| LB8 | after the reset the goober plays its despawn and is back after 10 s | `go:690-785`, `cre` (respawn 10) | the same base code | none judged: `go- 179910` / `go+ 179910` recorded (7.6) | U | = | hl-basket (recorded) |
| LB9 | a click while it is open: three more kidnappers, the kneel again, the 60 s timer rearmed | `hl:247-263` (no guard), item 7 | R1 copies it (DECISIONS 5) | none: a second click is not a player's way: the use sets GO_FLAG_IN_USE (`go:1531`) and the client refuses an object in use ("-> NoAction" on both modes, 7.6) | U | D9 | none |
| LB10 | the goober's own use (lock 43, event 8605) never runs on C++ | `hl:263`, `go:1742` | R1: the rows end the use as handled | none: reading | E | = | none |
| LB11 | the turn-in of 7840 to Lard | `qt:169` | the same rows | Turn-in: by the dialog; `.quest status 7840` "Rewarded: Yes" | E | = | hl-basket |
| LB12 | the kidnappers are summoned by the GO, not by the player | `hl:255` | R1 the same (the GO the source) | none: no effect on the fight | E | = | none |

### 1.6 The Corrupted Crystal, "CC" (quest 80411)

Times from c (the click) by reading; k1 is tick 1 (the literal line), about c+4.5 (Kheyna walks 11.2 yd at 2.5 yd/s, item 3).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CC1 | a click without 80411 INCOMPLETE: the notification "Requires An Infinite Hunt", nothing spawns, the crystal stays shut | `hl:806-808` | **the button opens for good** (state 0, no auto-close); no notification | Gate: click at g; a forbid `seen 81041` in g..g+6 with a `gps_probe`; `.gobject info 4009668` at g+2 "GO State: 1". The notification recorded (7.4) | M | D11, D13 | hl-crystal |
| CC2 | a click with 80411: the player summons Kheyna at (658.04, -4105.24), 5 min | `hl:790-796` | none (R1) | Show: `seen 81041` in c..c+2 | M | D12 | hl-crystal |
| CC3 | tick 0: Kheyna walks to (669.26, -4105.60); the next tick only when her X equals 669.26 exactly | `hl:369-381`, item 3 | R1: a MOVE_TO and a timed step | none judged: k1 - c recorded (7.1) | U | D12 | hl-crystal (recorded) |
| CC4 | tick 1: the literal line with the player's name; a Time Rift 81048 for 5 s | `hl:382-394` | none (R1) | Show: "you're early" (with One's name) in c+1..c+15 (heard at c+1.6 on the C++, c+1.7 on the rows: tick 0 at about c+0.1, the run a fixed 1.5 s, `hl:376-379`), mark k1; `seen 81048` in k1-1..k1+2 | M | D12 | hl-crystal |
| CC5 | tick 2: Chromie 91002 through the rift (26638), -1780401 | `hl:395-408` | none (R1) | Show: `seen 91002` and -1780401 in k1+4..k1+7 | M | D12 | hl-crystal |
| CC6 | tick 3: two Bronze Drakonids 91000 (26638); the force field 3000511 on Kheyna | `hl:409-431` | none (R1) | Show: `seen 91000` x2 and `go+ 3000511` in k1+9..k1+12 | M | D12 | hl-crystal |
| CC7 | tick 4: -1780402 (Kheyna) | `hl:433-441` | none (R1) | Show: -1780402 in k1+11.5..k1+14.5 | M | D12 | hl-crystal |
| CC8 | tick 5: Antnormi 81265 and her portal 91001; she is immune to players and walks in | `hl:443-462` | none (R1) | Show: `seen 81265` and `seen 91001` in k1+19..k1+22 | M | D12 | hl-crystal |
| CC9 | tick 6: the force field goes; the drakonids take faction 11 and go for her | `hl:463-495` | none (R1) | Show: `go- 3000511` in k1+24..k1+27 | M | D12 | hl-crystal |
| CC10 | tick 7: Chromie yells -1780403 | `hl:496-504` | none (R1) | Show: the yell -1780403 in k1+25..k1+28 | M | D12 | hl-crystal |
| CC11 | tick 8: Antnormi casts 27567 on the nearest drakonid | `hl:505-515` | none (R1) | none judged: the combat-log form recorded (7.5); the drakonids' deaths recorded | U | D12 | hl-crystal (recorded) |
| CC12 | tick 9: -1780404 (Kheyna) | `hl:516-528` | none (R1) | Show: -1780404 in k1+30.5..k1+33.5 | M | D12 | hl-crystal |
| CC13 | tick 10: Chromie -1780405, faction 11 | `hl:529-544` | none (R1) | Show: -1780405 in k1+38..k1+41 | M | D12 | hl-crystal |
| CC14 | tick 11: Antnormi attackable; Kheyna -1780406 and the whelp form 8357; Chromie 66157; 23170 on Antnormi | `hl:545-570` | none (R1) | Show: -1780406 and 66157 in k1+43..k1+46, mark t11 | M | D12 | hl-crystal |
| CC15 | tick 12: Kheyna 66156 and attacks Antnormi | `hl:571-583` | none (R1) | Fight: 66156 in t11+0.5..t11+2.5, mark f; a blow by One naming Antnormi in f..f+20 (AttackTarget restarted until one lands) | M | D12 | hl-crystal |
| CC16 | at 90 % health: her yell -1780407, the music 30268, 23170 off; she leaves for her portal and is despawned, never killed | `hl:584-625`, item 13 | none (R1: an HP event) | Fight: the yell in f..f+90 (FALLBACK `.aoedamage 30000 15` at f+40, once, counted), mark y; `gone 81265` in y..y+10; a forbid "Antnormi dies." in f..y+12. The music recorded | M | D12 | hl-crystal |
| CC17 | tick 14: Chromie -1780408, a new rift for 60 s; the starter, if still INCOMPLETE, gets the credit of 60373 | `hl:649-683`, item 6 | **never** (R1) | Fight / Credit: -1780408 in y+0.5..y+5 (y+2.2 on the C++, y+1.1 on the rows), mark e; `seen 81048` in e-1..e+2; the quest log's 80411 complete in e-1..e+3; `.quest status 80411` "[COMPLETE] - Rewarded: No" at e+2 | M | D12 | hl-crystal |
| CC18 | tick 15: both walk into the rift, teleport and vanish | `hl:685-720`, item 5 | none (R1) | Credit: `gone 91002` and `gone 81041` in e+3..e+23, and 26638 by each (measured: the casts at e+5.35 / e+5.5 on the C++ and e+5.45 / e+5.55 on the rows, Kheyna first; the gones at e+7.9 .. e+8.0) | M | D12 | hl-crystal |
| CC19 | a second click while the show runs: "Event in Progress", nothing new | `hl:798-801` | R1: the use handled, nothing done | Show: One clicks at k1+15 (mark s); a forbid on a second `seen 81041` in s..s+5 (the count stays 1). The notification recorded | M | D11 | hl-crystal |
| CC20 | after the show the crystal takes a new start; a click with 80411 complete gives only the notification | `hl:757-777`, `hl:788` | R1: the start condition reads INCOMPLETE | Again: a walk back to the crystal (the fight leaves One 13.6 yd off: "-> OutOfRange", w2-20261115-134801), click at e+29 (mark r); a forbid `seen 81041` in r..r+6 with a `gps_probe` | M | D12 | hl-crystal |
| CC21 | the crystal keeps its look (GO state 1) through the show | `hl:737-743` (the look lines commented) | rows today: state 0 from the first click, for good | Show: `.gobject info 4009668` at k1+2 "GO State: 1" | M | D13 | hl-crystal |
| CC22 | the 5 min timers of Kheyna, Chromie and Antnormi: a fight that lasts past them resets the show, no credit | `hl:396`, `hl:443`, `hl:793` | R1 the same timers | none: the FALLBACK of CC16 ends the fight by f+42 | U | D12 | none |
| CC23 | the credit goes to the starter only; group members on 80411 get nothing and cannot start their own show meanwhile | `hl:669-675`, item 6 | R1 copies it (DECISIONS 7) | none: an Alliance group card is possible but not planned (DECISIONS 7) | U | D12 | none |
| CC24 | the crash paths: the starter gone before tick 1, the first drakonid gone before tick 5 | `hl:385-388`, `hl:453-454`, items 1 and 2 | none (R1 has no pointer) | none: a crash is not a card's subject | U | = | none |
| CC25 | the force field's own `go_corrupted_crystal` AI | item 9 | none | none: it cannot be used (LOCKED, INTERACT_COND) | E | = | none |
| CC26 | the tick 15 race: the first of the two to vanish resets the show and despawns the other | `hl:690-694`, item 5 | R1 per DECISIONS 8 | none judged: which vanishes how recorded (7.2) | U | D12 | hl-crystal (recorded) |

### 1.7 The quests, "Q", and the registration, "H"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | 2742: Horde only, `MinLevel` 42, an event quest | `qt:167` | the same rows | none: base data (the premises read it) | E | = | none |
| Q2 | 2742 ends at Rin'ji's Secret; 2782 follows | `qt:167` | the same rows | Turn-in: hl-rinji clicks the Secret, `.quest status 2742` "Rewarded: Yes"; 2782 offered (recorded) | E | = | hl-rinji |
| Q3 | 7840: Horde only, the lunch 19034 x1 | `qt:169` | the same rows | none: base data | E | = | none |
| Q4 | 80411: both factions, `MinLevel` 60, after 80410, the credit of 60373 x1, ended by Chromie 10667 in Andorhal | `qt:170` | the same rows | none: base data (the card adds it, 5.1) | E | = | none |
| H1 | three names registered; the basket reuses Rin'ji's `Script` object | `hl:811-831`, item 10 | none | none: "Script not found" never shows on C++ (6.11) | E | = | none |
| H2 | `DoAfterTime` is never called | `hl:35-39`, item 11 | none | none: dead code | E | = | none |
| H3 | the unused names: `SAY_KHEYNA_1`, the two spells, `forceField`, the empty emote, the commented look | `hl:305-336`, `hl:425`, `hl:454`, `hl:739-740`, item 11 | none | none: dead code | E | = | none |
| H4 | the README says the core gives the creatures their `ai_name` | `readme:14-15`, item 14 | nothing does | none: a doc defect | E | = | none |

### 1.8 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the accept of 2742 | the cage opens and shuts, faction 33, npc flags 0 | nothing | **rows wrong** (R1) | RJ1-RJ4 |
| D2 | the path and 3787 | he walks the 24 points | he stays in the cage | **rows wrong** (R1) | RJ5, RJ6 |
| D3 | the ambushes | two waves of three at points 7 and 13; the aggro lines; the assist | nothing | **rows wrong** (R1) | RJ7, RJ8 (RJ11, RJ12, RJ23 recorded or U) |
| D4 | point 17 | 3790, 2742 complete for the group, the run, 3817 / 3818 | nothing: 2742, and with it 2782, can never be done | **rows wrong** (R1) | RJ13, RJ15 (RJ14, RJ16, RJ17) |
| D5 | the end at point 23 | he vanishes, back after 350 s | nothing | **rows wrong** (R1) | RJ18 |
| D6 | the fail | the lost check and his death fail 2742; home, vanish, the respawn restores him | nothing | **rows wrong** (R1) | RJ19, RJ20 (RJ22) |
| D7 | the lost check's shape | every 5 s, out of combat, the group's online members | R1: the group by CONDITION_ESCORT; the rows check every second | **open** (as Westfall D8: the 1 s check stays) | RJ21 (U) |
| D8 | the basket clicked without 7840 | nothing, it stays shut | the goober opens and runs its empty event | **rows wrong** (R1) | LB1 |
| D9 | the basket clicked with 7840 | it opens, the kneel, three kidnappers, the lunch | the goober opens; nothing comes: 7840 can never be done | **rows wrong** (R1) | LB2, LB4, LB6 (LB3 shot, LB9 U) |
| D10 | the basket's close | 60 s | the goober's 300 s | **rows wrong** (R1) | LB7 |
| D11 | the crystal's notifications | "Requires An Infinite Hunt", "Event in Progress" (`SendNotification`) | none: no script command sends a notification (core SPEC N18 / N21, a batch 3 candidate) | **open** (core) | CC1, CC19 (recorded) |
| D12 | the crystal's show | Kheyna, Chromie, the drakonids, Antnormi, the texts, the fight, the credit, the walk out | nothing: 80411 can never be done | **rows wrong** (R1) | CC2, CC4-CC10, CC12-CC18, CC20 |
| D13 | the crystal's look | it stays shut (state 1) | the button opens at the first click and never shuts (no auto-close) | **rows wrong** (R1) | CC1, CC21 |
| D14 | the rows on a C++ world | the module's AIs and hooks | R1's rows inert or ended at once (1.9) | **equal on both** by design | 1.9 |
| D15 | the module unloaded at run time | GO AIs and a spawned Rin'ji keep the C++ | the rows from the next use / accept / respawn | **equal on both** by design | W4 |
| D16 | the Highvale and the kidnappers' own rows | Shoot, Faerie Fire, Execute, flight | the same rows | **equal on both** (the same rows act on both) | RJ9, LB5 |

### 1.9 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 7780 and 81265 ('' today, 'EventAI' after R1) | no for 7780; **yes for 81265, unless gated** | Rin'ji's script `GetAI` comes first; Antnormi has no script, so her EventAI runs on every world: R1's events for her run only under MAP_EVENT_ACTIVE 5500350, a map event only R1's gated crystal row begins |
| R1's `creature_ai_events` for 7780 (the points, the aggro lines, the assist) | no | no `CreatureEventAI` is made for him; the C++ escort walks `script_waypoint`, not `creature_movement_template` |
| R1's `quest_template.StartScript` 2742 and its `quest_start_scripts` | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` whatever the hook returned; R1's first step ends the script on the shared 230121 (`ar:68`) |
| R1's `gameobject_use_generic_script` rows for 179910 and 3000510 | **yes, unless gated** | `GameObject::Use` reads them before the script hook (`go:1555+`); every R1 row carries 230121 (SCRIPT_LOADED on the GO's template script, `cnd:993-1000`) with `GO_USE_HANDLED_IF_MET` and no `GO_USE_GATE`, so on C++ the condition fails, the row is skipped, and the C++ hook runs |
| R1's `creature_ai_events` for 2691 / 2694 / 14748 | not added | R1 moves and despawns its summons by generic scripts; their own rows stay as they are |
| R1's `creature_movement_template` 7780 | no | read only by START_WAYPOINTS from R1's start script |

Verdict: nothing doubles once R1 carries the gates.

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (492 flat cards) and every `test-cases/**` card on fork/tc/cards-new-way for
Hinterlands, Highvale, Rin'ji, Rinji, Lard, Picnic, Kidnapper, Vilebranch, Corrupted Crystal, Kheyna, Chromie, Antnormi, Infinite
Hunt and the ids 7780, 2742, 2782, 7840, 80411, 142036, 142127, 179910, 3000510, 3000511, 81041, 81265, 91000, 91002, 14748.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| `test-cases/The-Black-Morass/Antnormi/bm-antnormi`, `bm-antnormi-pali` | the Black Morass boss Antnormi 65125 on map 269 (`mod-dungeon-black-morass`) | **keep**, not this module's | a name overlap only: another entry, another map, another module |

No flat card names Hinterlands content. Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (20): W3 (no GO AI read), RJ9, RJ10 (recorded), RJ24, RJ25, RJ26, RJ28 (reading or no effect), LB5 (recorded), LB10,
  LB11 (the turn-in, read as a step), LB12, CC25, Q1-Q4 (base data; Q2 read as a step), H1-H4 (registration, dead code, the
  README).
- **U** (19):
  - W4: `module unload` is a console command.
  - RJ11, RJ12: who aggroes first and a 1-in-4 roll; recorded.
  - RJ14: the run is recorded from the wire, judged only if trt's wire shows it (7.8).
  - RJ16, RJ17: the Setup clear leaves no fight after point 17; Orko never leaves him.
  - RJ21: a Horde group needs a second Horde character (trt refuses one).
  - RJ22: his death needs a GM kill of a friendly NPC.
  - RJ23: every fight on the way is his already.
  - RJ27: a second Horde player.
  - LB3: no client call reads another unit's one-shot emote; a shot for eyes.
  - LB8: the goober's despawn depends on `animprogress` (6.3); recorded.
  - LB9: a second click on an open basket is not a player's way.
  - CC3, CC11, CC26: recorded (the tick 0 time, the 27567 form, the race).
  - CC22, CC23, CC24: a fight past 5 min, a group, a crash.
- **M without a card** (1): W1, a log read for the lab (6.11).

## 4. Party

- **Orko alone** for hl-rinji, hl-rinji-lost and hl-basket (`party = ["Orko"]`, `group = false`, no `companion`): the level 60
  Horde lead. trt refuses a second Horde character, so no Horde card is grouped.
- **One alone** for hl-crystal (`party = ["One"]`): the level 60 Alliance lead.
- `.god on` in each Setup (god mode is on in every card).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature`, `.go object`, `.go xyz` (the marked FALLBACKs),
  `.aoedamage` (the Setup clear and the named FALLBACKs, counted), `.respawn` (the hl-rinji-lost clean-up), `.quest add 80411`
  (hl-crystal, DECISIONS 3), `.npc aiinfo`, `.npc info`, `.gobject info`, `.quest status`, `.gps`. The accepts, the follow, the
  fights, the clicks, the loot, the run away and the turn-ins are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac`) | For Orko (Horde) | For One (Alliance) |
|---|---|---|---|---|
| Rin'ji 7780 | the escort, giver | 126 (Darkspear), then 33 | friendly; gives 2742 (`RequiredRaces` 434) | no quest |
| Highvale 2691 / 2694 | the ambushes, the trash | 1576 (hostile to the Horde and to 33) | hostile | not hostile to the Alliance |
| Lard 14731 | giver and ender of 7840 | Revantusk | friendly; gives 7840 | no quest |
| Vilebranch Kidnapper 14748 | the lunch thieves | 795 (hostile to all) | hostile | hostile |
| Kheyna 81041, Chromie 91002, drakonids 91000 | the show's helpers | 35, then 11 (Stormwind) at ticks 6, 10 and 11 | **hostile from tick 6** | friendly |
| Antnormi 81265 | the foe | 50 (hostile) | hostile | hostile |
| Corrupted Crystal 3000510 | the start | 35 | usable | usable |

Lead faction: **Orko** (Horde) for hl-rinji, hl-rinji-lost and hl-basket: both quests are Horde only, Rin'ji speaks Orcish and is
a Darkspear troll, Lard is a Revantusk troll; no Alliance lead can take them. **One** (Alliance) for hl-crystal: 80411 is open to
both, but from tick 6 the helpers wear faction 11, hostile to a Horde player, so a Horde lead would fight the helpers; the giver
Chromie 10667 stands in Andorhal (open to both).

## 5. Card plan (5 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| hl-rinji | `Rinji-is-Trapped` | Orko | i1 / i2 / w2 | i3 / w1 | Setup (the clear, the hop, the premises); Accept; Walk; Ambush 1; Ambush 2; Post; End; Turn-in | W2, RJ1-RJ8, RJ13, RJ15, RJ18, Q2 | about 9 min |
| hl-rinji-lost | `Rinji-is-Trapped` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Back (`.respawn`) | W2, RJ1, RJ3, RJ4, RJ19, RJ20 | about 3 min |
| hl-basket | `Lards-Picnic-Basket` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Gate; Take (Lard); Open; Fight; Close; Turn-in | LB1, LB2, LB4, LB6, LB7, LB11 | about 3 min |
| hl-crystal | `An-Infinite-Hunt` | One | i1 / i2 / w2 | i3 / w1 | Setup; Gate; Take (`.quest add`); Show; Fight; Credit (with the walk out); Again | CC1, CC2, CC4-CC10, CC12-CC21 | about 3 min |

One card per subject for both modes: no `-cpp` twin. How each card tells the modes apart: the Rin'ji cards read W2 in Setup;
the GO cards name the run's world in their header and their Gate step shows the mode (LB1, CC1: "GO State: 1" on C++, 0 on rows
today). The checks the rows do not meet today carry a per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied
and its run is green). No check reads a module defect of 8.2: those are recorded (RJ16, CC26, the race), not expect-failed.

Expected:
- hl-rinji: green on C++. **Red on rows** today at Accept (RJ1: no `go~ 142036`; RJ3: "Faction: 126."; RJ4: "npcFlags: 2."),
  expect-failed on i3 / w1 by R1; Walk, the Ambushes, Post, End and Turn-in "nelze posoudit" by their premise (no 3787 / no
  ambush seen / 2742 not complete). Green after R1.
- hl-rinji-lost: green on C++. **Red on rows** today at Accept (RJ1, RJ3, RJ4), expect-failed by R1; Away and Back "nelze
  posoudit" by their premise (npc flags 2 at acc+1). Green after R1.
- hl-basket: green on C++. **Red on rows** today at Gate (LB1: "GO State: 0") and Open (LB2 / LB4: no kidnapper), expect-failed
  by R1; Fight, Close and Turn-in "nelze posoudit" (no kidnapper seen; 7840 not complete). Green after R1.
- hl-crystal: green on C++. **Red on rows** today at Gate (CC1: "GO State: 0") and Show (CC2: no Kheyna), expect-failed by R1;
  the rest "nelze posoudit" (no Kheyna seen). On a rows world the Gate's click leaves the button open for good (D13): the Show's
  click still reaches the use code (an open button can be used again, a lab point 7.4). Green after R1.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 0 is per world, so the runs share
nothing. **Within one world:** hl-rinji and hl-rinji-lost both use Rin'ji: each Setup has a FALLBACK `.respawn` at the cage when
he is not found (he is back only 350 s after the end of a run), so they run in any order; hl-basket and hl-crystal share nothing
with them and can run beside them on the same world (different places, different leads: hl-crystal by One). **No cut into
sub-cards:** an escort cannot start at a later point and the ambushes come only from the path; the crystal's show runs from the
click; the lost check is cut out into its own short card.

### 5.1 Card spec

Build them with a generator `test-cases/Hinterlands/hl_cards.py` that copies the helpers of
`test-cases/Searing-Gorge/sg_cards.py` as they stand (`SELF`, `NO_TARGET`, `gps_probe`, `status_read`, `npc_info`,
`aiinfo_read`, `unit_premise`, `fallback_go`, `walk`, `click`, `hold_until`, `FLOOR` from a `hl_floor.tsv`), the escort helpers
of `test-cases/Westfall/wf_cards.py` (`trtwatch` for the monster-say record, `trtaccept`, the quest log read, the follow, the
assist, the marks, the clock `until`s, the combat-log death reads) and the loot helpers of `test-cases/Ashenvale/av_cards.py`
(`SetCVar('autoLootDefault', '1')`, `trtloot`, `trtcount(item)`).

Each card's `[card]`:
- `dungeon = "Hinterlands"`, `family = "hl"`, `suites = ["Hinterlands"]`, `covers = ["modules/mod-zone-hinterlands/"]`;
- `depends` = `core:modules/mod-zone-hinterlands/`, the rows update `rows:<stamp of hl-rows>` (once R1 has its dated update; the
  stamp comes after 20261117230000 and is not named here), and `trt:crates/trt/`;
- `[setup]`: hl-rinji and hl-rinji-lost `quests_absent = [2742, 2782]`; hl-basket `quests_absent = [7840]`; hl-crystal
  `quests_rewarded = [80409, 80410]`, `quests_absent = [80411]`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2, or the run's world for the GO
  cards), the `expect_fail`s (R1 on i3 / w1) and the lead faction line;
- `trash`: hl-rinji and hl-rinji-lost "cleared in Setup by `.aoedamage`: the Highvale by the cage and the path, the wolf by point 13, the
  owlbeast by point 17 (1.2)" (hl-rinji-lost: the cage and the Marksman 93531 only); hl-basket and hl-crystal "none: nothing hostile within 36 / 60 yd; every hostile the card meets is a subject".

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, the hop (`.go creature` / `.go object` by guid), wait
  8 s; the premises; `.gm off`, then **2 s before any `seen` / `gone` check** (a GM is sent units and unspawned objects a player
  is not, and they leave the client only at the next visibility pass).
- **Server-side quest premises by `.quest status <id>`** with the lead selected (`TargetUnit('player')`): "Quest ID: N -
  [COMPLETE] - Rewarded: No", "[INCOMPLETE]", "[FAILED]" (`cmd:4276`); never `.quest complete` as a premise. A quest with no
  objective reads "[COMPLETE] - Rewarded: No" right after its accept: none of the three is such a quest (2742 waits for its
  event, 7840 for 19034, 80411 for 60373), so "[INCOMPLETE]" after each accept is a check.
- **benilla is the client**: the gossip, objective and speaker texts it shows are assumptions until a run records them; the
  2026-11-15 first runs heard every text a step reached (7.5), and only 3790, 3817 and 3818 (never reached) still say "benilla,
  unverified".
- **A chat forbid needs a chat line in its window**: every step with a chat forbid ends with `gps_probe` (`TargetUnit('player')`
  first) before its last mark, so a silent window is read as silence and not as a dead log. Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce**: 3787, 3790, the literal line and every -17804xx never come on a rows
  world today, so their steps use clock windows from the act's mark (FALLBACK windows, widened from the first C++ run) and the
  later steps fall to "nelze posoudit" by their premise.
- **A level 60 pulls from about 23 yd**: the trash clear covers 25-40 yd, and the Away spot keeps 39 yd from the Highvale.
- **A rows spell-list tick is 1.25-1.35 s**: no window narrower than 1.5 s on a rows-driven cast (none is judged here).
- **Keep the escort's path clear**: the Setup clears in path order the Marksman 93531 by segment 3-4, the Scouts by points 6-8
  (93276), the Outrunners by points 8-11 (93271, 93270), the wolf 93397 by point 13, the owlbeast 93467 by point 17, and last the
  Highvale by the cage (93294, 93527, 93521), with `.aoedamage 20000 <r>` from `.go creature <guid>`, counted, before the accept;
  the last cleared is the last reached, so their 350 s respawn outlasts the walk (1.2, 7.7). Orko fights only the ambushers and stops when none is left.
- **The client refuses FollowUnit on a hostile**: Orko follows Rin'ji (friendly), never an ambusher; One never follows anyone.
- **A swing from 9.9 yd is refused**: every attack is `TargetByName(...)` + `AttackTarget()`, restarted each second until a blow
  names the target in the combat log.
- **Defend without a swing while a foe still runs in**: at each ambush Orko holds `{ melee = true }` by Rin'ji until the first
  `attack start` names a Highvale, then attacks.
- **A named FALLBACK `.aoedamage` with a count**: one per fight at most, at a fixed mark offset, only when a foe of the fight is
  still alive; the count is a recorded number (0 on a clean run).
- **Count "dies" lines only**: a kill is "<name> dies." in the combat log; a `gone` is not a kill (the ambushers vanish at death,
  RJ10; Antnormi vanishes alive, CC16).
- **A Respawn of a living creature shows only as a new place; a real despawn sends `gone` / `seen`**: RJ18, RJ19, CC18 read
  `gone`, the `.respawn` of RJ20 reads `seen`.
- **Every window hangs on a mark set by the act and ends inside its step.**
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors).

Per card:
- **hl-rinji** (Rin'ji 7780, the Highvale ambushes). Lead faction: Orko (Horde), because 2742 is Horde only and Rin'ji speaks
  Orcish.
  - Setup: `forbid_err` from Setup. `.gm on`, `.god on`; `.go creature <guid>`, `.aoedamage 20000 <r>`, wait 3 s, for 93531
    (30), 93276 (35), 93271 (25), 93270 (25), 93397 (20), 93467 (20); `.go creature 93194`, wait 8 s, `.aoedamage 20000 40` (93294, 93527,
    93521; Rin'ji is friendly and immune to players, not hit), wait 3 s; the count of "dies" lines recorded. FALLBACK: Rin'ji not
    found -> `.respawn`, wait 3 s, recorded. `TargetByName("Rin'ji")` (a frame late, then re-read); premises: alive, within 5 yd
    of (262.98, -2758.03), not in combat; `.npc info` "Faction: 126." and "npcFlags: 2."; `.npc aiinfo` (W2);
    `.gobject info 46065` "GO State: 1"; `.quest status 2742` not taken. `ClearTarget()`, `.gm off`, wait 2 s; a forbid
    `seen 2694` over the last 5 s of Setup with a `gps_probe`.
  - Accept: the dialog with Rin'ji (`trtaccept` 2742), mark acc. RJ1: `go~ 142036 state 1 -> 0` in acc..acc+2,
    `.gobject info 46065` at acc+2 "GO State: 0"; RJ2: `go~ 142036 state 0 -> 1` in acc+3..acc+8; RJ3 / RJ4: `.npc info` at
    acc+1 "Faction: 33.", "npcFlags: 0.", "Unit Flags: 37120."; `.quest status 2742` "[INCOMPLETE]" at acc+2.
  - Walk: `FollowUnit` on Rin'ji from acc+2; RJ5: 3787 in acc+2..acc+15.
  - Ambush 1: hold melee by him; RJ7: `seen 2694` x1, `seen 2691` x2 in acc+30..acc+70, mark a1; attack each Highvale that
    attacks; three "dies" lines (Highvale Ranger / Outrunner) in a1..a1+45; FALLBACK `.aoedamage 20000 30` at a1+30 if one
    lives, counted. Then `FollowUnit` again.
  - Ambush 2: the same in a1+40..a1+120, mark a2 (RJ8).
  - Post: RJ13: 3790 in a2+25..a2+100, mark h; the quest log's 2742 complete in h..h+3; `.quest status 2742` "[COMPLETE] -
    Rewarded: No" at h+2; RJ6: `.gps` on him at h+1 within 3 yd of point 17; RJ15: 3817 in h+1.5..h+4.5, 3818 in h+4.5..h+7.5.
    A forbid `attack start` on Rin'ji in h..h+8 (RJ16 would drop the texts) with a `gps_probe`.
  - End: `FollowUnit` (he runs); RJ18: `gone 7780` in h+15..h+60, mark x; a forbid `seen 7780` in x..x+10 with a `gps_probe`.
  - Turn-in: FALLBACK `.go object 46007` (2 km by road), wait 8 s, `.gm off`, wait 2 s; click the Secret, turn in 2742 by the
    dialog; `.quest status 2742` "[COMPLETE] - Rewarded: Yes" (Q2); 2782 offered (recorded).
- **hl-rinji-lost** (Rin'ji's lost check). Lead faction: Orko (Horde), because 2742 is Horde only.
  - Setup: as hl-rinji's (the clear of the Marksman 93531 and by the cage only; the FALLBACK `.respawn`).
  - Accept: as hl-rinji's RJ1, RJ3, RJ4 (not RJ2), mark acc.
  - Away: trt walk at once to A (380.0, -2800.0, z from `hl_floor.tsv`), FALLBACK `.go xyz` (recorded), mark l at arrival;
    RJ19: the quest log's 2742 failed in l..l+20, mark f; `.quest status 2742` "[FAILED]" at f+1.
  - Back: trt walk to the cage, FALLBACK `.go creature 93194`; 2 s after `.gm off`, a forbid `seen 7780` for 10 s with a
    `gps_probe` (he vanished at the fail and is not back for 350 s); then `.gm on`, Rin'ji selected (a GM sees him at his spawn),
    `.respawn`, `.gm off`, wait 2.5 s; RJ20: the player sees him alive by the cage; `.npc info` "Faction: 126.", "npcFlags: 2.",
    "Unit Flags: 37632.". Clean-up: abandon 2742 (`.quest remove 2742`).
- **hl-basket** (the basket 179910, the kidnappers 14748). Lead faction: Orko (Horde), because 7840 is Horde only and Lard is a
  Revantusk troll.
  - Setup: `.gm on`, `.god on`, `SetCVar('autoLootDefault', '1')`; `.go object 46196`, wait 8 s; premises: the basket within 5
    yd; `.gobject info 46196` "GO State: 1, Loot State: 1"; `.quest status 7840` not taken; `.gm off`, wait 2 s.
  - Gate (LB1): click the basket (the Opening cast, then the use), mark g; a forbid `seen 14748` in g..g+6 with a `gps_probe`;
    `.gobject info 46196` at g+2 "GO State: 1". On a rows world this click opens the goober (the expect_fail); the step waits
    10 s for a rows world's state to settle (7.6).
  - Take: `.go creature 92884` (FALLBACK of a 1 km walk), wait 8 s, `.gm off`, wait 2 s; accept 7840 by Lard's dialog;
    `.quest status 7840` "[INCOMPLETE]"; `.go object 46196` back, wait 8 s, `.gm off`, wait 2 s; on a rows world the premise
    "GO State: 1" (the goober shut again after the Gate) gates Open (else "nelze posoudit").
  - Open: click, mark c; the use lands at the end of the Opening cast, c+4.8 (w2-20261115-135123, i3-20261115-140553); LB2:
    `go~ 179910 state 1 -> 0` in c..c+7; LB4: three `seen 14748` in c..c+7 (in the same update as the state); a shot at c+5.2
    (LB3). No second click: the open basket is in use (LB9).
  - Fight: attack each kidnapper (`TargetByName('Vilebranch Kidnapper')` + `AttackTarget()`); LB6: three "Vilebranch Kidnapper
    dies." in c+5..c+45; FALLBACK `.aoedamage 20000 15` at c+30 if one lives, counted; click each corpse (auto-loot), `trtloot`;
    `trtcount(19034)` 1; `.quest status 7840` "[COMPLETE] - Rewarded: No".
  - Close: stay by the basket; LB7: `go~ 179910 state 0 -> 1` or `go- 179910` in c+57..c+66; `go+ 179910` (LB8) recorded.
  - Turn-in: `.go creature 92884`, wait 8 s, `.gm off`; turn in 7840 by the dialog; `.quest status 7840` "Rewarded: Yes" (LB11).
- **hl-crystal** (the crystal 3000510 and its show). Lead faction: One (Alliance), because the helpers take faction 11
  (Stormwind) during the fight and 80411 is open to both.
  - Setup: `.gm on`, `.god on`; `.go object 4009668`, wait 8 s; premises: the crystal within 6 yd; `.gobject info 4009668`
    "GO State: 1"; `.quest status 80411` not taken; `.gm off`, wait 2 s; a forbid `seen 81041` over the last 4 s.
  - Gate (CC1): click, mark g; a forbid `seen 81041` in g..g+6 with a `gps_probe`; `.gobject info 4009668` at g+2 "GO State: 1";
    the notification recorded.
  - Take: `.quest add 80411` (DECISIONS 3; One selected), `.quest status 80411` "[INCOMPLETE]".
  - Show: click, mark c; the checks CC2, CC4-CC10, CC12-CC14 and CC21 in their windows from c and k1 (table CC); CC19: a second
    click at k1+15 (mark s) and a forbid on a second `seen 81041` in s..s+5; the drakonids' deaths and the 27567 line recorded.
  - Fight: from t11 One attacks Antnormi (restarted each second until a blow names her), holding no follow; CC15: 66156 and the
    blow; CC16: the yell in f..f+90, FALLBACK `.aoedamage 30000 15` at f+40 once, counted, mark y; `gone 81265` in y..y+10; a
    forbid "Antnormi dies." in f..y+12. Stop attacking at y.
  - Credit (CC17): -1780408 in y+0.5..y+5 (heard in the Fight step, which holds to e+3 so `gone 81265` at e+0.9 / e+1.0 and the
    new rift's `seen 81048` at e+0.0 fall in it), mark e; the quest log's 80411 complete by about e+3; `.quest status 80411`
    "[COMPLETE] - Rewarded: No" at about e+4.5. CC18 and item 5 in the same step from its own mark, held to e+25: `gone 91002`,
    `gone 81041` and 26638 by each in e+3..e+23 (tick 15 at about e+5, before a separate step could start).
  - Again (CC20): a walk back to 2 yd from the crystal, click at e+29, mark r; a forbid `seen 81041` in r..r+6 with a `gps_probe`. Clean-up: `.quest remove 80411`.

## 6. Open checks (the lab, read-only)

Eleven points (ten SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2, 3, 5 and 7 decide whether a world can run the cards.

1. The templates as each world has them (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `speed_walk`, `speed_run`, `detection_range`, `spell_list_id`, `ai_name`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (7780, 2691, 2694, 2927, 14731, 14748, 81041, 91002, 91000, 81265, 81048, 91001, 60373);
   ```
   Expected: as `w0510`: 7780 faction 126, `npc_flags` 2, `unit_flags` 4864, walk 1, `ai_name` '', 'npc_rinji'; 81265 275000
   hp, faction 50, `ai_name` ''; 14748 3241 hp, faction 795, 'EventAI'; no `script_name` but Rin'ji's.
2. The spawns (1.2, RJ18, RJ20):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `wander_distance`, `movement_type` FROM `creature` WHERE `guid` IN (93194, 92884, 93467, 93270, 93271, 93294, 93527, 93521, 93532, 93280, 92879);
   SELECT COUNT(*) FROM `creature` WHERE `id` IN (14748, 81041, 91002, 91000, 81265, 81048, 91001);
   ```
   Expected: as `cre:60`, respawn 350 for the Highvale and Rin'ji; the count 0.
3. The objects (RJ1, LB1, CC1, item 9):
   ```sql
   SELECT `entry`, `type`, `name`, `faction`, `flags`, `data0`, `data1`, `data2`, `data3`, `data4`, `script_name` FROM `gameobject_template` WHERE `entry` IN (142036, 142127, 179910, 3000510, 3000511);
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `animprogress`, `state` FROM `gameobject` WHERE `guid` IN (46065, 46007, 46196, 4009668);
   ```
   Expected: 142036 door, `data2` 262144; 179910 goober, `data0` 43, `data2` 8605, `data3` 19660800, 'go_lards_picnic_basket';
   3000510 button, faction 35, data 0, 'go_corrupted_crystal'; 3000511 flags 38, 'go_corrupted_crystal'. The basket's
   `animprogress` decides LB8.
4. The C++ path (RJ5-RJ8, RJ13, RJ18):
   ```sql
   SELECT `pointid`, `location_x`, `location_y`, `location_z`, `waittime` FROM `script_waypoint` WHERE `entry` = 7780 ORDER BY `pointid`;
   ```
   Expected: points 0-23; 7500 at 17, 0 elsewhere.
5. The quests (Q1-Q4, the premises):
   ```sql
   SELECT `entry`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `QuestFlags`, `SpecialFlags`, `PrevQuestId`, `NextQuestId`, `NextQuestInChain`, `ReqItemId1`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOCount1`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (2742, 2782, 7840, 80409, 80410, 80411);
   SELECT * FROM `creature_questrelation` WHERE `quest` IN (2742, 7840, 80411);
   SELECT * FROM `creature_involvedrelation` WHERE `quest` IN (7840, 80411);
   SELECT * FROM `gameobject_involvedrelation` WHERE `quest` IN (2742);
   SELECT * FROM `gameobject_questrelation` WHERE `quest` IN (2782);
   ```
   Expected: as `qt`; `StartScript` 0 everywhere today; 2742 from 7780, ended by 142127; 7840 by 14731; 80411 by 10667.
6. The texts (RJ5, RJ15, CC4-CC17):
   ```sql
   SELECT `ID`, `MaleText`, `FemaleText`, `Language` FROM `broadcast_text` WHERE `ID` IN (3787, 3790, 3817, 3818, 3827, 3861, 3862, 66156, 66157);
   SELECT `entry`, `content_default`, `type`, `language` FROM `script_texts` WHERE `entry` BETWEEN -1780408 AND -1780400;
   ```
   Expected: every id present; Rin'ji's in language 1; -1780403 and -1780407 as yells by their callers.
7. The rows today (D1-D13):
   ```sql
   SELECT COUNT(*) FROM `creature_ai_events` WHERE `creature_id` IN (7780, 81265, 81041, 91002);
   SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` = 7780;
   SELECT COUNT(*) FROM `quest_start_scripts` WHERE `id` IN (2742, 7840, 80411);
   SELECT COUNT(*) FROM `quest_end_scripts` WHERE `id` IN (2742, 7840, 80411);
   SELECT COUNT(*) FROM `event_scripts` WHERE `id` = 8605;
   SELECT * FROM `gameobject_use_generic_script` WHERE `entry` IN (179910, 3000510);
   ```
   Expected: 0 everywhere and no use rows.
8. The id block of R1 (8.2):
   ```sql
   SELECT 'conditions', COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 5500301 AND 5500399
   UNION ALL SELECT 'generic_scripts', COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 5500301 AND 5500399
   UNION ALL SELECT 'creature_ai_events', COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 5500301 AND 5500399
   UNION ALL SELECT 'creature_ai_scripts', COUNT(*) FROM `creature_ai_scripts` WHERE `id` BETWEEN 5500301 AND 5500399;
   ```
   Expected: 0 on every world (the repo has no 55003xx on fork/1181dev, any fork tc / rows / wip branch, or the scratch
   worktrees; the card-block claims on cards-new-way end at 5500299).
9. The shared conditions R1 leans on:
   ```sql
   SELECT * FROM `conditions` WHERE `condition_entry` IN (230121, 230126, 230130, 999);
   ```
   Expected: 230121 (62, flags 3); 230126 (25, 2, 100); 230130 (25, 1, 0); 999 not in combat.
10. The loot (LB6):
    ```sql
    SELECT * FROM `creature_loot_template` WHERE `entry` = 14748 AND `item` = 19034;
    ```
    Expected: chance -100 (a quest drop, 100 % while needed), count 1.
11. The world log at start (W1): the line `ldr:21` on i1 / i2 / w2; on i3 / w1 no module line and "Script not found" lines for
    `npc_rinji`, `go_lards_picnic_basket`, `go_corrupted_crystal` (or `ldr:17` when the module is built but disabled).

## 7. Notes for the first runs, lab questions

1. **The crystal's tick 0 (item 3):** the time from the click to the literal line (k1 - c). By reading about 4.5 s; if Kheyna's X
   never equals 669.26 exactly, the show stalls until her 5 min timer ends and resets ("Event in Progress" meanwhile). Narrow the
   k1 window from this run.
   **Measured (2026-11-15):** the literal line at c+1.6 on the C++ (w2-20261115-134801) and c+1.7 on the rows (i3-20261115-140030):
   tick 0 comes at about c+0.1 and sets a fixed 1.5 s timer (`hl:376-379` on fork/1181dev), so the poll of item 3 no longer applies;
   the CC4 window is c+1..c+15. The rest from c: -1780401 c+5.0; -1780402 c+12.6 / 12.5; -1780403 c+26.2 / 26.0; -1780404
   c+32.2 / 32.0; -1780405 c+39.8 / 39.5; -1780406 and 66157 c+44.8 / 44.5; 66156 t11+1.0 (C++ / rows).
2. **The tick 15 race (item 5):** whether Chromie vanishes first and Kheyna is despawned by the reset (no teleport visual, no
   emote) or both teleport; the times of `gone 91002` and `gone 81041`.
   **Measured:** both teleport on both modes, Kheyna first: 26638 by 81041 at e+5.35 (C++) / e+5.45 (rows), by 91002 at e+5.5 /
   e+5.55; `gone 81041` at e+7.9 and `gone 91002` at e+7.95 / e+8.0 (e = -1780408 heard). -1780408 comes y+2.2 on the C++ and
   y+1.1 on the rows (both inside y+0.5..y+5; the C++'s extra second is likely case 13's bare increment, `hl:650-652`, unproven).
   Tick 15 comes before a separate Out step could start, so CC18 and item 5 are judged in the Credit step.
3. **The Away spot:** whether A (380.0, -2800.0) is open ground and reachable on foot, its height for `hl_floor.tsv`, the time to
   100 yd from him, the delay from arrival to the fail (the 5 s check).
   **Measured:** the walk is blocked after 5.0 yd at (267.8, -2759.4) on both modes (i1-20261115-142934, w1-20261115-142548), so
   the `.go xyz` FALLBACK carries Orko to A; the fail came at l+0.0 on the C++. The walk back to the cage is open (124.3 yd).
4. **The notifications** ("Requires An Infinite Hunt", "Event in Progress"): whether trt sees `SMSG_NOTIFICATION` (the UI error
   frame) at all; if yes, CC1 and CC19 can read them on C++ (D11 stays open for rows). Whether an open button (a rows world after
   the Gate) can be clicked again.
   **Measured:** on the C++ trt reads "Requires An Infinite Hunt" at the Gate and "Event in Progress" at the second click
   ("hl notify req=1", "evt=1", w2-20261115-134801); on the rows neither (i3-20261115-140030; D11 stays open). A rows Gate
   click now leaves the crystal at "GO State: 1" (CC1 green on i3).
5. **The texts:** the monster-say and yell record as Orko / One hear them (3787 ... in Orcish; the -17804xx in Common for One),
   the speaker names, the combat-log form of 27567 and of the drakonids' deaths. Set the quotes from the first runs and drop
   "unverified".
   **Measured:** 3787 heard as "Rin'ji says: Rin'ji is free!" at acc+3.9 (C++, i1-20261115-141155) / acc+4.0 (rows,
   w1-20261115-140942); every crystal text heard on both modes (item 1). 3790, 3817, 3818 not reached (the first runs' escort
   died at the Marksman, item 7): their quotes keep "benilla, unverified". The first runs' monster-say record lost every read to
   a missing space in the card's own Lua ("hl sayj3787=ok" for "hl say j3787=ok"), now fixed.
6. **The basket's states:** the wire forms around LB2 and LB7 (`go~` vs `go-` / `go+`), whether the goober despawns after the
   reset (`animprogress`), its 10 s respawn; on a rows world the state after the Gate's click and how long the goober stays open
   (300 s?) before the Take step can use it again; whether the Opening cast (lock 43) shows a cast bar.
   **Measured** (w2-20261115-135123, i3-20261115-140553): the click starts the Opening cast; the use lands at its end, c+4.8
   ("spell 6478 by player hit on 179910" on the C++, 22810 on the rows), and in the same update come the three `seen 14748` and
   `go~ 179910 state 1 -> 0` (c+4.86 / c+4.80). The Gate's click on the rows leaves "GO State: 1, Loot State: 1" (LB1 green on
   i3). The `go-` / `go+` around the Take step are the hop out of and back into sight, not a despawn. A second click on the open
   basket gets "-> NoAction" on both modes: the use set GO_FLAG_IN_USE (`go:1531`) and the client refuses an object in use, so
   LB9 has no player's way. LB7 not reached (the runs stopped at that click).
7. **The trash and its respawn:** the "dies" count of each Setup clear; that nothing respawns before point 23 (350 s from the
   clear); any `attack start` on Rin'ji that is not an ambusher's.
   **Measured:** the Marksman 93531 by segment 3-4 was outside the clear and attacked Rin'ji at about acc+14 on both modes; he died
   in that fight (1.2). The clear now covers it and the path in order (5.1).
   **Measured** (i3-20261115-160904 rows, i2-20261115-155917 C++): the clears held through the escort. The clear was complete
   at 16:12:27 (i3) and the escort ran to 16:16:08; every wire `attack start ... on 7780` came from a summoned ambusher (guids
   0xf130000a8...7a16xx), none from the cleared spawns, on both modes.
8. **The ambush timeline:** a1 - acc, a2 - a1, h - a2, the fight lengths; whether trt's wire shows a unit's walk / run state
   (RJ14); the run after 17 and x - h.
   **Measured** (i3-20261115-160904, rows): acc 16:12:50; the first summon seen at acc+42 (16:13:32.672), a1 acc+47, the fight
   30 s; the second summon seen at a1+71 (16:14:48.177, new guids), a2 a1+75, the fight 31 s; point 17 at about a2+63 (the walk to
   it ends 16:15:55.6), the run from 16:16:03 after the 7.5 s wait. On the C++ (i2-20261115-155917) Rin'ji died in the first
   fight at a1+26 ("Rin'ji dies." 16:04:33.211, 4 s before the FALLBACK blow at a1+30). In both runs the lead stood still after
   each fight while the step's windows ran out (to a1+72 and to the second step's start + 95 s); on the rows Rin'ji walked 106 yd
   ahead and lost his player at 16:16:08 (`esc:311-331`, `ResetEscort` `esc:336-353`: wire `stop at 263.0 -2758.0`, his spawn,
   and `gone 7780`), after point 17 had made 2742 complete. The cards now end each ambush step at the fight's end, count the
   ambushers' deaths by name and give the FALLBACK blow after 10 s; x - h is open for the rerun.
9. `.npc aiinfo`'s class strings per world (namespace `mod_zone_hinterlands`, MSVC `struct ` prefix) and the EscortAI line
   (`esc:559`) before, during and after the escort.
10. **Antnormi's fight:** who holds her (Chromie threat 100, Kheyna 50, One), the time to 90 % without the FALLBACK, and whether
    she walks beyond 30 yd of her portal (then the despawn waits for her to walk back within 30 yd, `hl:615-626`).
    **Measured:** 90 % at f+29.2 on the C++ and f+26.9 on the rows with no FALLBACK ("aoe=0"); One's first blow at f+4.2 / f+5.0
    (the first swing of the C++ run was refused for range: the card now waits 2.5 s after the melee hold). Her `gone 81265` at
    e+0.9 / e+1.0. The fight's hold leaves One 13.6 yd from the crystal. Each Time Rift 81048 summon writes "have
    UNIT_NPC_FLAG_TRAINER but have empty trainer spell list" to the console on both modes (`npc_flags` 16 in
    `tw_world_creature_template.sql`): a world-data defect, not the card's.

## 8. Coverage check (Opus, 2026-11-15)

Independent inventory of the module (3 names, 2 GO hooks, 1 quest hook, 2 `GameObjectAI`s, 1 escort AI, 833 + 22 lines of C++,
the README and the conf) against the world rows on fork/1181dev 639ae9371 and the escort base.

### 8.1 Every row to its card

Read by a card: W2 (hl-rinji, hl-rinji-lost); RJ1, RJ3, RJ4 (both Rin'ji cards); RJ2, RJ5, RJ6, RJ7, RJ8, RJ13, RJ15, RJ18,
Q2 (hl-rinji); RJ19, RJ20 (hl-rinji-lost); LB1, LB2, LB4, LB6, LB7, LB11 (hl-basket); CC1, CC2, CC4-CC10, CC12-CC21 (hl-crystal).

No card: M: W1 (log read, 6.11); E: W3, RJ9 (recorded), RJ10 (recorded), RJ24, RJ25, RJ26, RJ28, LB5 (recorded), LB10, LB12,
CC25, Q1, Q3, Q4, H1-H4; U: W4, RJ11, RJ12, RJ14 (recorded), RJ16, RJ17, RJ21, RJ22, RJ23, RJ27, LB3 (shot), LB8 (recorded),
LB9, CC3 (recorded), CC11 (recorded), CC22, CC23, CC24, CC26 (recorded).

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/hl-module`), and none changes what a card judges; each is a
gameplay note or a clean-up that needs a decision before any change (the C++ is the reference until proven wrong).

1. **Medium.** `hl:385-388`: tick 1 takes `GetMap()->GetPlayer(m_player)` and calls `pPlayer->GetName()` with no null check:
   a starter who logs out, hearths or dies and releases within about 5 s of the click crashes the world. Fix: no player -> Reset.
2. **Medium.** `hl:453-454`: tick 5 calls `PMonsterEmote("")` on `GetCreature(drakonidOne)` with no null check: a crash when the
   first drakonid's summon failed or its corpse is gone. Fix: drop the empty emote (it shows nothing) or check the pointer.
3. **Low.** `hl:369-381`: tick 0 re-issues Kheyna's move every update and advances only on a float equality of her X, with no
   timer: a busy poll that may never advance (the show then stalls until her 5 min timer and the crystal says "Event in
   Progress" meanwhile). Fix: a distance test or a fixed timer.
4. **Low.** `hl:426-431`, `hl:460-462` and the ticks 6-8: after `else Reset();` the code falls through into the next case (no
   `break` / `return`), and tick 3 still sets the timer and `m_uiTick++` after a Reset; the next click then starts at tick 1 with
   no Kheyna guid, resets at once and leaves the new Kheyna standing for 5 min. Fix: `return` after each Reset.
5. **Low.** `hl:685-720`: tick 15 resets the show as soon as one of the rift, Chromie or Kheyna is gone; Chromie walks about 1 yd
   ahead and vanishes 500 ms after reaching the rift, so the reset usually despawns Kheyna before her own teleport and emote.
   Fix: reset only when both are teleported (or the rift is gone).
6. **Low.** `hl:669-675`: the credit of 60373 goes to the starter only (`KilledMonster`, not the group); group members on 80411
   need their own show, and the crystal is blocked for them while it runs. Fix: credit the group at reward distance.
7. **Low.** `hl:247-263`: a click on the basket while it is open (or within the 60 s) summons three more kidnappers, kneels
   again and rearms the 60 s timer: no guard. Fix: ignore the hello while the AI's timer runs.
8. **Low.** `hl:93-97`, `hl:175-200`: the post texts after point 17 live in `Reset`'s fields: a fight after 17 (the run to 23
   passes the owlbeast's ground) evades into `Reset` and loses 3817 / 3818. Fix: keep the post state out of `Reset`.
9. **Trivial (data).** `w0804` (3000511): the force field's `script_name` is 'go_corrupted_crystal', so each summoned field gets a
   crystal AI of its own; it cannot be used (flags 38), so nothing runs. Fix: '' in the template.
10. **Trivial.** `hl:821-824`: the basket reuses Rin'ji's `Script` object (no `new Script`); both names are registered and the
    object is never freed twice (`ScriptMgr::~ScriptMgr` only clears the list), so it is harmless. Fix: `newscript = new Script;`.
11. **Trivial.** Dead code: `DoAfterTime` (`hl:35-39`, never called, so no dangling capture); `SAY_KHEYNA_1`, `SPELL_FROSTBOLT`,
    `SPELL_ARCANE_MISSILES`; the unused `forceField` (`hl:425`); the empty emote (`hl:454`); the commented look (`hl:739-740`);
    the redundant inner `BackTimer == 0` (`hl:284`); the idle crystal's `m_uiDialogueTimer` underflow (harmless while `state` is
    true). Fix: remove.
12. **Trivial.** `hl:230`: Rin'ji's accept hook returns true for every quest; `hl:131-137`: the ambushers spawn facing 0. No
    effect today. Fix: return false for other quests; face the MoveTo.
13. **Trivial (note).** `hl:615-626`: Antnormi is never killed: at 90 % she is despawned (twice: at once and again in 2 s), and
    only once she is within 30 yd of her portal; a fight pulled farther waits for her walk back. No loot, no kill credit. Fix:
    none needed (by design); recorded in CC16.
14. **Doc.** `readme:14-15`: "the core gives the creatures their `ai_name`" is wrong: on a world without the module nothing
    drives Rin'ji, the basket or the crystal, and all three quests are impossible. Fix: say so, and name R1.

Core note (not counted): the `ResetEscort` Z-as-X bug is already fixed (04b0c6e94, in the core batch 2 merge 95b2bf9c4);
`IsPlayerOrGroupDeadOrAway` reads the group's online members and `IsCurrentQuest` since the same merge (RJ21).

Rows defects:

- **R1 (high): no quest of the module has rows** (D1-D6, D8-D10, D12, D13; D7 and D11 open). One package `hl-rows` (named
  plainly), ids **5500301-5500399** (checked free, 6.8), map events 5500301 (the escort) and 5500350 (the show); the stamp comes
  after 20261117230000 and is not named here. Every part is gated on the shared 230121 so it stays inert on a C++ world (1.9).
  1. Rin'ji 7780 gets `ai_name` 'EventAI' (inert on a C++ world).
  2. Quest 2742 gets `StartScript` 2742. Its `quest_start_scripts` 2742: first, TERMINATE_CONDITION 32 on 230121 (`ar:68`);
     end while 5500301 runs (condition 5500303, MAP_EVENT_ACTIVE, RJ27); OPEN_DOOR on guid 46065 (its own 4 s reset, RJ1, RJ2);
     the temporary faction 33 restored at respawn (RJ3); IMMUNE_TO_NPC and the quest giver flag removed (MODIFY_FLAGS, RJ3, RJ4);
     START_MAP_EVENT 5500301 with the failure condition 5500304 ("he is dead, or the escort's group is dead or beyond 100 yd while
     he is out of combat": an OR of 230130 and an AND of a CONDITION_ESCORT with the group flag (5500305) and 999) and the
     failure script 5500302; START_WAYPOINTS on his own `creature_movement_template`, walking, the first move after 2500 ms (RJ6).
  3. `creature_movement_template` 7780: points 0-23 of `swp` copied as points 1-24, 7500 ms at point 17.
  4. The points' events (EventAI MOVEMENT_INFORM under condition 5500303; the inform key is the point less one in the template's
     numbering, a wip check), ids 5500320-5500339: point 1: 3787 to the starter (RJ5); point 7: generic script 5500310, ambush 1;
     point 13: 5500311, ambush 2; point 17: generic script 5500312: 3790, QUEST_EXPLORED for 2742 with the group (RJ13), SET_RUN
     (RJ14), 3817 at +3 s and 3818 at +6 s (RJ15; the despawn when the starter is gone a wip check, RJ17); point 24: generic
     script 5500313: he despawns (back after 350 s) and END_MAP_EVENT 5500301 in success (RJ18).
  5. The ambushes (5500310, 5500311): TEMP_SUMMON_CREATURE of 2694 and twice 2691 at Spawn 1 / 2, despawn type
     `TEMPSUMMON_TIMED_OR_CORPSE_DESPAWN` 60 s, each with a generic script (5500314-5500319) that sets the run and moves it to
     MoveTo 1 / 2 (no attack order, RJ9).
  6. The aggro lines (EventAI AGGRO under 5500303): 3827 said by the victim when it is a 2691, once per escort (a map event data
     slot, RJ11); 3862 / 3861 at 25 %, 50/50 (RJ12). The assist (RJ23): a repeating out-of-combat event, ASSIST_UNIT 72 with the
     escort's player as target.
  7. The failure script 5500302: FAIL_QUEST for 2742 (the group, only INCOMPLETE members), a near teleport home, the despawn with
     no instant respawn (RJ19); the respawn restores faction 126, the flags and npc flags from the template (RJ20). Conditions
     5500303-5500309, generic scripts 5500310-5500319.
  8. The basket 179910 (`gameobject_use_generic_script`, ids 5500340-5500349): row 1, condition 5500340 = 230121 AND 7840
     INCOMPLETE for the user (5500341), flags `GO_USE_HANDLED_IF_MET`, script 5500343: the basket opens (OPEN_DOOR on the GO
     itself, or a timed reset at +60 s, generic 5500344: a wip check that RESET_DOOR works on a goober, LB2, LB7), the user
     kneels (EMOTE on the target, LB3), three TEMP_SUMMON_CREATURE of 14748 at the three spots, `TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT`
     15 s (LB4), no guard (DECISIONS 5, LB9); row 2, condition 230121 alone, `GO_USE_HANDLED_IF_MET`, script 0 or a no-op
     (5500345): the use ends handled, nothing done (LB1, LB10). No `GO_USE_GATE` on any row: a gate on 230121 would end the use
     before the C++ hook on a C++ world.
  9. The crystal 3000510 (`gameobject_use_generic_script`, conditions 5500351-5500359, generic 5500360-5500389, EventAI
     5500390-5500399): row 1, condition 5500351 = 230121 AND 80411 INCOMPLETE for the user AND 5500350 not active, script 5500360:
     START_MAP_EVENT 5500350 (the starter recorded as its target), the user summons Kheyna at (658.04, -4105.24), 5 min (CC2);
     row 2, condition 230121 alone, a no-op: the use ends handled (the button never opens, CC21, D13); the notifications are not
     sent (D11, core SPEC N18 / N21). The show (5500361-5500389): timed generic steps from the click, one per tick, with the C++
     times (a fixed 4.5 s for tick 0, a wip check against the first C++ run, CC3), the summons by the GO, the texts by their
     speakers (the literal line with the starter's name: a wip check that a generic text can carry `%s`), the casts, the faction
     and flag changes, the force field as a TEMP_SUMMON_OBJECT. Antnormi 81265 gets `ai_name` 'EventAI' with one HP event
     (<= 90 %) under 5500350: the yell, the music, 23170 removed, the move to her portal, the despawn (CC16), then the credit step:
     -1780408, the new rift, KILL_CREDIT 60373 to the map event's target only (CC17, DECISIONS 7), the walk out and the despawns,
     END_MAP_EVENT 5500350 (CC18; the race per DECISIONS 8). The failure condition of 5500350: Kheyna, Chromie or Antnormi gone
     before the credit -> despawn the rest (the C++ `Reset`).
  10. Wip checks: the inform key; the summon despawn-type field; RESET_DOOR on a goober; `%s` in a generic text; the map event's
      target as the credit's receiver; on i1, that the accept of 2742 never starts 5500301, and the basket and the crystal never
      run a rows script.
  - Not copied: the crash paths (items 1, 2), the fallthroughs (item 4), the float poll (item 3: a fixed time instead), the
    redundant and dead code (item 11), the facing 0 (item 12). Items 5, 6, 7 and 8 per DECISIONS 5-8.
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for Rin'ji; the four cards turn green with the same windows
  and their R1 `expect_fail`s are lifted (the notifications stay recorded until N18 / N21).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | RJ1 / RJ2 on no `go~ 142036` (rows today); RJ3 on "Faction: 126."; RJ4 on "npcFlags: 2."; RJ5 on no 3787; RJ7 / RJ8 on fewer `seen`; RJ13 on no 3790 or 2742 not complete; RJ6 on a spot away from point 17; RJ15 on no 3817 / 3818 or late ones; RJ18 on no `gone 7780` or a `seen` after it; RJ19 on 2742 not failed or a `seen 7780` at the cage; RJ20 on a wrong faction or flags; LB1 on a kidnapper or "GO State: 0" (rows today); LB2 / LB4 on no open or fewer kidnappers; LB6 on no lunch; LB7 on no close by c+66; CC1 on a Kheyna or "GO State: 0" (rows today); CC2-CC18 on a missing unit, text or credit in its window; CC16 on an "Antnormi dies." line; CC19 on a second Kheyna; CC20 on a Kheyna after the credit; CC21 on "GO State: 0" |
| 2. GM-set vs played | (the characters: 4.1) played: the accepts, the follow, the fights, the clicks, the loot, the run away, the walk back, the turn-ins; GM-set: the hops, god mode, the Setup clears, the reads, the `.go` FALLBACKs, `.respawn`, `.quest add 80411`, the counted `.aoedamage` FALLBACKs, the quest premises by `quests_rewarded` |
| 3. places a player cannot reach | none: the cage, the path, the shore and the crystal's ground are open; A's height is a lab point (7.3) |
| 4. which world | `.npc aiinfo` class of Rin'ji (W2) in the Rin'ji cards; the run's world and the Gate step for the GO cards (W3) |
| 5. shortcut kills | the Setup clears of the trash (not the subject, counted); one counted FALLBACK `.aoedamage` per fight at most; no kill of Rin'ji or the helpers |
| 6. anchored windows | `acc`, `a1`, `a2`, `h`, `x`, `l`, `f`, `g`, `c`, `k1`, `s`, `t11`, `y`, `e`, `r`, each set by the act and inside its step; FALLBACK clock windows only where a mode may stay silent (no `wait_for`) |
| 7. scaled | none (the full path, the full waits, the full 60 s basket and the full show are played) |
| 8. what the card does not see | the E and U rows (section 3); the kneel (a shot); the notifications and the music (recorded); the race and the run (recorded); items 1-14 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("Script not found" on a rows world is the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-hinterlands/`, `rows:<stamp of hl-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop to the subject, the trash clear of the escort's path (the subject's own way), `.god on`, the W2 reads, the quest premises; the quests by their own dialogs (80411 by `.quest add`, DECISIONS 3) |
| 12. the lead's faction | Orko (Horde) for 2742 and 7840 (Horde only); One (Alliance) for 80411 (the helpers turn faction 11) (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead factions.
   - Default: **Orko** (Horde) for hl-rinji, hl-rinji-lost and hl-basket; **One** (Alliance) for hl-crystal.
   - Alternative: Rogo for the Horde cards (the same plan); a Horde lead for hl-crystal is not possible without fighting the
     faction 11 helpers.
2. The turn-in of 2742 at Rin'ji's Secret, 2 km from point 17.
   - Default: a marked FALLBACK `.go object 46007`, then the click and the dialog (played).
   - Alternative: leave the turn-in out of hl-rinji (Q2 an E row without a read).
3. How hl-crystal takes 80411.
   - Default: `.quest add 80411` with 80409 / 80410 rewarded by `[setup]` (the giver stands in Andorhal, not in the module).
   - Alternative: a hop to Chromie 10667 in Andorhal and the dialog (played; her spawn guid to be read in 6.5), then a hop back.
4. The crystal's notifications on rows (D11).
   - Default: not copied until the core gives a script command for a client notification (SPEC N18 / N21, a batch 3
     candidate); D11 stays open and CC1 / CC19 record the notification on C++ only.
   - Alternative: a whisper or a system text in their place (a visible difference, not parity).
5. The basket's second click (item 7, LB9).
   - Default: R1 copies the C++ (no guard), as rows must equal the C++.
   - Alternative: fix both (a guard in the module and a condition in R1) in the same package.
6. Rin'ji's post texts (item 8, RJ16).
   - Default: R1 says them on a timer that a fight does not cancel; the difference shows only after a fight past point 17,
     which no card plays; recorded in R1's header.
   - Alternative: copy the loss (cancel the texts on an evade), or fix the module first.
7. The crystal's credit to the starter only (item 6, CC23).
   - Default: R1 copies it (the map event's target only).
   - Alternative: credit the group in both (the module fixed on `fix/hl-module`), then a grouped Alliance card (One with Pali).
8. The tick 15 race (item 5, CC26).
   - Default: R1 copies the first-to-vanish reset after the first C++ run records what happens (7.2).
   - Alternative: fix the module so both teleport, and R1 does the same.
9. The Setup clear of the Highvale and the owlbeast.
   - Default: `.aoedamage 20000 <r>` from `.go creature` on each spot, counted (the trash is not the subject).
   - Alternative: Orko kills them by play before the accept (about 2 min longer, the same end).
10. Module defects 1-4 and 9-14.
    - Default: notes; items 1 and 2 (the crash paths) are filed as a fix on `fix/hl-module` before any wider use of the zone;
      R1 copies none of them.
    - Alternative: fix all on one branch and run the cards on it.

## Counts

78 mechanic rows: M 39, E 20, U 19. 38 of the 39 M are read by a card; W1 has none (a log read). Q2 and LB11 (E) are read too.

| Class | Rows |
|---|---|
| M (39) | W1, W2, RJ1, RJ2, RJ3, RJ4, RJ5, RJ6, RJ7, RJ8, RJ13, RJ15, RJ18, RJ19, RJ20, LB1, LB2, LB4, LB6, LB7, CC1, CC2, CC4, CC5, CC6, CC7, CC8, CC9, CC10, CC12, CC13, CC14, CC15, CC16, CC17, CC18, CC19, CC20, CC21 |
| E (20) | W3, RJ9, RJ10, RJ24, RJ25, RJ26, RJ28, LB5, LB10, LB11, LB12, CC25, Q1, Q2, Q3, Q4, H1, H2, H3, H4 |
| U (19) | W4, RJ11, RJ12, RJ14, RJ16, RJ17, RJ21, RJ22, RJ23, RJ27, LB3, LB8, LB9, CC3, CC11, CC22, CC23, CC24, CC26 |

D: 16:

| Class | Count | D |
|---|---|---|
| open | 2 | D7, D11 |
| module wrong | 0 | |
| rows wrong | 11 | D1, D2, D3, D4, D5, D6, D8, D9, D10, D12, D13 |
| accepted | 0 | |
| equal on both | 3 | D14, D15, D16 |

Module defects: 14 items: medium 2 (items 1, 2), low 6 (items 3-8), trivial 5 (items 9-13), doc 1 (item 14); plus one core note
(not counted). Rows defects: 1 (R1 high). Rows wip: **needed** (R1, one package `hl-rows`, ids 5500301-5500399, map events
5500301 and 5500350, the quest start script 2742).
| hl-crystal-group | `An-Infinite-Hunt` | One with Two (group) | i1 / i2 / w2 | i3 / w1 | Setup (Two staged on 80411); Take; Show (to CC4); Fight; Credit (both players' credit) | CC2, CC4, CC15-CC17, item 6 | about 3 min |

Old cards: none of this module; the Black Morass's `bm-antnormi` and `bm-antnormi-pali` share only a name: keep (section 2).

Open checks: 11 (6.1-6.11).

New cards: 5:

| Folder | Cards | Lead |
|---|---|---|
| `Rinji-is-Trapped` | hl-rinji, hl-rinji-lost | Orko |
| `Lards-Picnic-Basket` | hl-basket | Orko |
| `An-Infinite-Hunt` | hl-crystal, hl-crystal-group | One (group: One with Two) |
