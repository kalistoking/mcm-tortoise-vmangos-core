# Silverpine Forest (map 0, zone 130): the audit sheet

Opus 5.5, 2026-11-11 (the coverage check of the zone module). Same structure as `test-cases/Teldrassil/SHEET.md`,
`test-cases/Thunder-Bluff/SHEET.md` and `test-cases/Balor/SHEET.md`; the escort precedent is `test-cases/Swamp-of-Sorrows/SHEET.md`
(Galen Goodward, an `npc_escortAI` started at a quest accept, with its lost card). the owner’s rule of 2026-11-02: a zone is done
like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that differ from
the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (ER9, AS4 ...) are cited in the quotes of the cards to be
generated; D-numbers are the parity differences of section 1.7.

It covers the whole module `modules/mod-zone-silverpine-forest`: **two registered names** (`sp:230-246`), both legacy named scripts:
- `npc_deathstalker_erland` (Deathstalker Erland 1978): an `npc_escortAI` (`sp:116-210`) and the quest accept hook of quest 435
  "Escorting Erland" (`sp:212-223`). At the accept he says 481, takes the escortee faction 232 until his respawn and walks the 27
  points of `script_waypoint` 1978. At point 0 he warns the player of the wolves (482); at point 13 he thanks him (484) and credits
  435 for the group; then Rane Yorick 1950 greets him (534), he reports (535) and excuses himself (536), climbs to Quinn Yorick 1951
  (537), Quinn answers (539), he says goodbye (538), waits 30 s and is gone. At any fight's start he says one of 541 / 543 / 544.
  The escort base fails 435 when his player is dead or beyond 100 yd, and when he dies.
- `npc_astor_hadren` (Astor Hadren 6497): a gossip hello / select pair and a small `ScriptedAI` (`sp:40-88`). For a player holding
  quest 1886 "The Deathstalkers" incomplete (a Horde rogue quest) his greeting 623 carries the option "You're Astor Hadren,
  right?"; it leads to 624 and the option "You've got something I need, Astor. And I'll be taking it now.", which closes the
  dialog, turns him to the hostile faction 21 and makes him attack the player. His AI puts faction 68 back at every reset (evade)
  and at his death. His loot holds the quest item 7231 "Astor's Letter of Introduction", the objective of 1886.

With them, the base data that the hooks lean on: the five templates (Erland, Astor, Rane, Quinn, and the Mottled Worgs and
Ravenclaw Slaves on the path), the spawns, the 27 waypoints, Astor's road patrol, the texts and npc texts, the factions 21, 68, 98
and 232, quests 435 and 1886 with their givers and enders, Astor's loot, and the escort base `ScriptedEscortAI.cpp`.

The module's header and ContentData also name `npc_deathstalker_faerleia` and quest 452 (`sp:17-28`): there is **no code** for them.
Deathstalker Faerleia 2058 and "Pyrewood Ambush" run on rows on every world (F1, a doc defect, 8.2 item 8).

**Count:** 40 mechanic rows: M 27, E 5, U 8 (26 of the 27 M read by the new cards; W1 is a log read for the lab). **Cards: 3** new (`sp-`
prefix, none exists): sp-erland-lost, sp-erland-escort, sp-astor. **Old cards: none** touch the module, so none is kept, rewritten or
removed (section 2). **Rows today** (fork/1181dev **20055beb9**, the base world and every dated update):
- Erland and Astor keep their `script_name` and have `ai_name` '' with no NO_AGGRO, so a rows world gives both `AggressorAI`
  (`w0510:3678`, `:7025`, `CreatureAISelector.cpp:44-46` then the permit loop); no later update changes either;
- quest 435 has `StartScript` 0, Astor has `gossip_menu_id` 0, and no `creature_ai_events`, `creature_ai_scripts`,
  `creature_movement_template`, `generic_scripts`, `gossip_menu`, `gossip_menu_option`, `gossip_scripts`, `quest_start_scripts`,
  `quest_end_scripts` or `conditions` row names 1978, 6497, 1950, 1951, 435, 1886, 623 or 624;
- nothing in `sql/d6` or `sql/wip_updates` names them either.

So on a rows world: the accept of 435 is silent, Erland stands, and **quest 435 can never be completed** (an event quest,
`SpecialFlags` 2: only an escort's event completes it). Astor answers with the core's default greeting and no option, stays at the
Undercity faction 68 (friendly to the Horde, so a Horde rogue cannot attack or pick his pocket), and **quest 1886 cannot be
completed** by anyone who can hold it. **A rows wip package is needed**: R1 in section 8.2, the free id block **6497001-6497099**
plus `quest_start_scripts` 435.

**D: 12** (rows wrong 8, module wrong 0, open 1, accepted 0, equal on both 3). **Module defects (8.2): 9 items** (low 2, trivial 5,
doc 2). **Rows defects: 2** (RD1 and RD2, both high), fixed by the one package R1. **Lead faction (4.1):** the two Erland cards play
**Orko**, the level 60 Orc Warrior (Horde): 435 is Horde only (`RequiredRaces` 434) and Erland, Rane and Quinn are the Undercity's
Deathstalkers. sp-astor plays **Rogo**, the level 60 Orc Rogue (Horde): 1886 is Horde only and Rogue only (`RequiredClasses` 8), so
Orko cannot hold it.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions are in section 7.
Sources:

- **C++** = `modules/mod-zone-silverpine-forest/` on fork/1181dev **20055beb9** (the module's last commit **bfc12d0a1**), read by `git
  show`. This worktree is tc/sp-sheet off fork tc/cards-new-way 6812b6aa5; its copy of `src/silverpine_forest.cpp` is the same, and
  its loader and README differ in comments only. 248 + 22 lines of C++, the README and the conf:
  - `sp` = `src/silverpine_forest.cpp` (248):
    - header `sp:17-22` (`SDComment: Quest support: 435, 452, 1886`); ContentData `sp:24-28` (npc_astor_hadren,
      npc_deathstalker_erland, npc_deathstalker_faerleia); namespace `sp:32`.
    - `struct npc_astor_hadrenAI : public ScriptedAI` `sp:40-56`: `Reset` `sp:47-50` and `JustDied` `sp:52-55` both
      `SetFactionTemplateId(68)`; `GetAI_npc_astor_hadren` `sp:58-61`.
    - `GossipHello_npc_astor_hadren` `sp:63-71`: if `GetQuestStatus(1886) == QUEST_STATUS_INCOMPLETE`, the option "You're Astor
      Hadren, right?" (`GOSSIP_ACTION_INFO_DEF + 1`, `sp:65-66`); then `SEND_GOSSIP_MENU(623)` (`sp:68`); `return true`.
    - `GossipSelect_npc_astor_hadren` `sp:73-88`: +1 -> the option "You've got something I need, Astor. And I'll be taking it
      now." (+2) and `SEND_GOSSIP_MENU(624)` (`sp:77-80`); +2 -> `CLOSE_GOSSIP_MENU`, `SetFactionTemplateId(21)`,
      `((npc_astor_hadrenAI*)pCreature->AI())->AttackStart(pPlayer)` (`sp:81-85`). No re-check of 1886 at the select.
    - the enum `sp:94-114`: SAY_START_1 481, SAY_START_2 482, SAY_AGGRO_1 543, SAY_AGGRO_2 544, SAY_AGGRO_3 541, SAY_PROGRESS 483
      (never used), SAY_END 484, SAY_RANE 534, SAY_RANE_REPLY 535, SAY_CHECK_NEXT 536, SAY_QUINN 537, SAY_QUINN_REPLY 539, SAY_BYE
      538; QUEST_ERLAND 435, NPC_RANE 1950, NPC_QUINN 1951, FACTION_ESCORTEE 232.
    - `struct npc_deathstalker_erlandAI : public npc_escortAI` `sp:116-210`:
      - `MoveInLineOfSight` `sp:128-145`: while escorting, the first Rane 1950 and the first Quinn 1951 seen within 30 yd are
        remembered by guid; then the base's `MoveInLineOfSight`.
      - `WaypointReached` `sp:147-184`: nothing without the escort's player (`sp:149-152`); 0 -> 482 to the player; 13 -> 484 to
        the player and `GroupEventHappens(435, m_creature)` (`sp:159-162`); 14 -> Rane says 534 to Erland if remembered
        (`sp:163-166`); 15 -> 535; 16 -> 536; 24 -> 537; 25 -> Quinn says 539 to Erland if remembered (`sp:176-179`); 26 -> 538.
      - `Reset` `sp:186-193`: forget both guids when not escorting.
      - `Aggro` `sp:195-209`: one of 543 / 544 / 541 at random, to the attacker, with no escort-state check.
    - `QuestAccept_npc_deathstalker_erland` `sp:212-223`: for 435: 481 with no target (`sp:216`),
      `SetFactionTemporary(232, TEMPFACTION_RESTORE_RESPAWN)` (`sp:217`), then `Start(false, player guid, quest)` through a
      `dynamic_cast` (`sp:219-220`); `return true` for any quest (`sp:222`).
    - `GetAI_npc_deathstalker_erland` `sp:225-228`; `AddSC_silverpine_forest` `sp:230-246` (Astor: `pGossipHello`,
      `pGossipSelect`, `GetAI`; Erland: `GetAI`, `pQuestAcceptNPC`).
  - `ldr` = `src/mod_zone_silverpine_forest_loader.cpp` (22): conf `mod-zone-silverpine-forest.Enable`, default true (`ldr:15`). The
    lines are "[mod-zone-silverpine-forest] disabled by mod-zone-silverpine-forest.Enable -- no script registered" (`ldr:17`) or
    "[mod-zone-silverpine-forest] Silverpine Forest's scripts registered from the module" (`ldr:21`); `AddSC_silverpine_forest` at
    `ldr:20`.
  - `conf` = `conf/mod-zone-silverpine-forest.conf.dist` (12, `Enable = 1` at `conf:12`); `readme` = `README.md` (17; `readme:13-15`:
    unloaded, "the core gives the creatures their `ai_name`").
- **Core** (fork/1181dev):
  - `ScriptedEscortAI.h:32-35` (the escort states), `:90` (`HasEscortState`), `:105` (`GetPlayerForEscort`).
  - the escort base `ScriptedEscortAI.cpp`: the constructor `:26-46` (first waypoint after 2500 ms, `SetEscortable`);
    `AttackStart` `:56-73`; `EnterCombat` `:75-89` (calls `Aggro`); `AssistPlayerInCombat` `:95-134` (needs `CanAssistPlayers`; a
    non-friendly unit whose victim is a player, within 40 yd and in sight), called from `MoveInLineOfSight` `:136-166` while
    escorting; `JustDied` `:168-178` (`GroupEventFailHappens(435)`); `JustRespawned` `:180-195` (the template faction back);
    `EnterEvadeMode` `:197-212`; the lost check `IsPlayerOrGroupDeadOrAway` `:214-243` (solo: the player dead or beyond 100 yd;
    group: every online member dead, beyond 100 yd or no longer holding the quest incomplete) and its call `:307-327` (every 5 s,
    only out of combat and not while a quest giver; `JustDied` then `ResetEscort`); `UpdateAI` `:245-330` (the end of the path
    `:252-283`: the quest giver flag back, `DisappearAndDie`; the next point's `MovePoint` `:284-298`); `ResetEscort` `:332-349`;
    the base `UpdateEscortAI` `:351-369` (an idle hostile in his aggro range is sent at him); `MovementInform` `:371-433` (the
    point's wait `:429`); `Start` `:468-527` (refused in combat `:470-474` and while escorting `:476-480`; npc flags 0 `:513`; walk
    `:519`); `GetAIInformation` `:550-555` ("EscortAI. Player %u [maxDist=%f]. State=0x%x"); `ReturnToCombatStartPosition`
    `:557-591`.
  - `ScriptedAI.cpp:88-106` (`EnterEvadeMode`: threat and combat dropped, home, then `Reset()`, so Astor's faction 68 at every
    evade).
  - `CreatureAISelector.cpp:37-106` (the script's `GetAI` first `:44-46`, then the permit loop); `AggressorAI.cpp:25-32`;
    `Creature.h:53` (NO_AGGRO 0x2), `:55` (SUMMON_GUARD 0x8), `:71` (EXTRA_PVP 0x80000), `:72` (CAN_ASSIST 0x100000), `:530-533`
    (TEMPFACTION_RESTORE_RESPAWN 1, RESTORE_COMBAT_STOP 2, RESTORE_REACH_HOME 4), `:1115` (`CanAssistPlayers`); `Creature.cpp:2215`
    (the temporary faction restored at respawn); `Creature.cpp:3435-3447` (`DisappearAndDie`).
  - `GridNotifiersImpl.h:60-73` (`CallAIMoveLOS`: a creature's `MoveInLineOfSight` for each visible unit that moves near it) and
    `:78-83` (both sides when a creature moves near a creature: so Erland "sees" Rane and Quinn as he walks).
  - `ObjectMgr.h:138-175` (`BroadcastText::GetText`: a female speaker says the female text; 534 has only a female text and Rane is
    female).
  - Gossip: `NPCHandler.cpp:386-405` (the hello removes TALK-interrupt auras such as stealth, pauses out-of-combat movement, and
    uses the default menu only when no script answered, `:400-404`), `:408-460` (the select); `Player.cpp:14236-14280`
    (`SendPreparedGossip`), `:14282-14325` (`OnGossipSelect`: `action_menu_id` > 0 sends that menu, < 0 closes the dialog),
    `:14397-14402` (an option's `action_script_id` runs `gossip_scripts`, source the creature, target the player), `:14406-14414`
    (no menu: DEFAULT_GOSSIP_MESSAGE); `ScriptedGossip.h:79`, `:83`, `:95` (the macros).
  - Quests: `Player.cpp:14701-14710` (`CanAddQuest`: log space and source item only, no class or race check), `:14932-15010`
    (`AddQuest`: the C++ hook and the `StartScript` only when a giver is passed, `:14987-15004`), `:15977-15992`
    (`GroupEventHappens`: members at reward distance), `:15994-16008` (`GroupEventFailHappens`: every incomplete member).
  - `Conditions.h:80-83` (QUESTTAKEN 9, `value2` 1 = incomplete), `:139` (ESCORT 25), `:182` (MAP_EVENT_ACTIVE 36), `:273`
    (SCRIPT_LOADED 62); `Conditions.cpp:963-970` (SCRIPT_LOADED).
  - Rows tools (`ScriptMgr.h`): TALK 0, MODIFY_FLAGS 4, QUEST_EXPLORED 7, DESPAWN_CREATURE 18, SET_FACTION 22, SET_RUN 25,
    ATTACK_START 26, TERMINATE_CONDITION 32, START_SCRIPT 39, START_WAYPOINTS 60, START_MAP_EVENT 61, END_MAP_EVENT 62, FAIL_QUEST
    70, ASSIST_UNIT 72.
  - GM commands in `Commands.cpp`: `.npc info` `:3409` ("Faction: %u.", "npcFlags: %u."), `.go xyz` `:8438` (x, y and z all
    needed), `.quest add` `:4110-4156` (no giver passed), `.quest status` `:4228-4290` (the selected player, else oneself; "Quest ID:
    %u - [%s] - Rewarded: ..." `:4276`), `.quest complete` `:4306-4328`, `.npc aiinfo` `:10715-10745`, module unload `:273-292`.
  - `GameObject.cpp:1278-1284` (a GM in GM mode is sent what a player is not).
- **Rows and world** (all in `sql/`, fork/1181dev):
  - `w0510` = `database_updates/world/20260510092659_world.sql` (`creature_template` replaced whole):
    - Deathstalker Erland 1978 (`w0510:3678`): level 11, 244 hp, faction 98, `npc_flags` 2 (quest giver), `unit_flags` 36864, `ai_name`
      '', `speed_walk` 1, `detection_range` 18, `flags_extra` 1572864 (EXTRA_PVP | CAN_ASSIST), `script_name`
      'npc_deathstalker_erland', a male model 2684.
    - Astor Hadren 6497 (`w0510:7025`): level 13, 300 hp, faction 68, `npc_flags` 1 (gossip), `gossip_menu_id` 0, `unit_flags`
      32768, `loot_id` 6497, `pickpocket_loot_id` 6497, `ai_name` '', `script_name` 'npc_astor_hadren', a male model 5237.
    - Rane Yorick 1950 "Deathstalker" (`w0510:3656`): level 15, faction 68, `npc_flags` 2, `flags_extra` 524298 (NO_AGGRO |
      SUMMON_GUARD | EXTRA_PVP), no script, a female model 3540. Quinn Yorick 1951 (`w0510:3657`): level 14, faction 68, `npc_flags`
      2, the same flags, a male model 3541.
    - Mottled Worg 1766 (`w0510:3529`): level 11-12, faction 38, `ai_name` '', random movement; Ravenclaw Slave 1866
      (`w0510:3600`): level 11-12, faction 21, random movement. Deathstalker Faerleia 2058 (`w0510:3737`): `ai_name` 'EventAI', no
      `script_name`.
  - `cre` = `base/tw_world_creature.sql` (no dated update touches these guids):
    - Erland 19107 (`cre:60`) at 1409.68 1090.26 53.7694, respawn 413 s, no wander; Rane 19109 (`cre:60`) at 1290.69 1204.7 52.8049,
      respawn 30 s; Quinn 17744 (`cre:57`) at 1314.01 1205.91 58.5953 (upstairs), respawn 413 s.
    - Astor 44738 (`cre:60`) at 1608.22 564.291 36.0963, respawn 300 s, `movement_type` 2 (waypoints); Mennet Carkad 6467 (the giver
      and ender of 1886, faction 83) 28496 (`cre:60`) in the Undercity at 1435.6 71.97 -62.2; Faerleia 18352 (`cre:60`).
    - By the path (distances from `swp:44`): Mottled Worgs 28322 (11.6 yd from point 2, wander 10, 29.6 yd from Erland's spawn),
      19112 (28.8 yd from point 2, wander 5, 43.8 yd from the spawn), 18399 (29.4 yd from point 4), 28323 (4.8 yd from point 6),
      28325 (17.2 yd from point 10), 28324 (12.2 yd from point 11), 19118 (15.7 yd from point 12); Ravenclaw Slaves 19106 (15.3 yd
      from point 14, wander 10) and 18428 (26.0 yd from point 17). Nothing else within 30 yd of the path.
  - `mov` = `base/tw_world_creature_movement.sql:46`: guid 44738, 39 points from about 1597 566 out along the road to about 1981
    237 and back, no waits.
  - `swp` = `base/tw_world_script_waypoint.sql:44`: 1978 points 0-26, no dated update touches it. Point 0 at 1406.32 1083.1 52.55
    (8.0 yd from the spawn); point 13 at 1290.75 1168.67, wait 2000 (180.3 yd of path from point 0); point 14 at 1287.12 1203.49,
    wait 5000 (3.8 yd from Rane); 15 and 16 at 1288.3 1203.89, 5000 each (2.5 yd from Rane); 17-23 up the stairs to z 58.51; 24 at
    1310.51 1207.36, 5000 (3.8 yd from Quinn); 25 and 26 at 1312.59 1207.21, 5000 and 30000 (1.9 yd from Quinn, 22.8 yd from
    Rane). 272.5 yd from point 0 to point 26.
  - `bt` = `base/tw_world_broadcast_text.sql:49`, language 0 unless named:
    - 481 "Let's get to the others, and keep an eye open for those wolves outside..."; 482 "Be careful, $n. Those wolves like to
      hide among the trees."; 483 "We're almost there!" (never said); 484 "We made it! Thanks, $n. I couldn't have gotten here
      without you.";
    - 534 (a female text only) "It's good to see you again, Erland.  What is your report?"; 535 "Masses of wolves are to the east,
      and whoever lived at Malden's Orchard is gone."; 536 "If I am excused, then I'd like to check on Quinn..."; 537 "Hello, Quinn.
      How are you faring?"; 538 "Try to take better care of yourself, Quinn. You were lucky this time."; 539 "I've been better.
      Ivar the Foul got the better of me..." in **language 33 (Gutterspeak)**;
    - 541 "Beware! A $n is upon us!"; 543 "A $n attacks!"; 544 "Beware! I am under attack!";
    - the gossip: 2588 "What do you want, $c? I'm running late, and my employer doesn't look kindly on tardiness."; 2589 "You're
      Astor Hadren, right?"; 2590 "Yes, I am. What's it to you?"; 2591 "You've got something I need, Astor. And I'll be taking it
      now.".
  - `npct` = `base/tw_world_npc_text.sql:54`: 623 = broadcast 2588, 624 = broadcast 2590. No `gossip_menu` or `gossip_menu_option`
    row uses 623 or 624.
  - `fac` = `base/tw_world_faction_template.sql:51` (no dated update touches these ids): 68 = our 4, friendly 4, hostile 2 (the
    Undercity: friendly to the Horde, hostile to the Alliance); 98 = faction 68, our 4, hostile 10 (the Alliance and monsters); 232 =
    faction 40, our 5, friendly 4, hostile 8 (the escortee: a Horde player's friend, the monsters' foe); 21 = our 8, hostile 1
    (hostile to every player); 38 (the worgs) = our 8, hostile 1 (hostile to players, so to Erland at 232, not at 98).
  - `w0507` = `database_updates/world/20260507165648_world.sql`:
    - 435 "Escorting Erland" (`w0507:1411`): method 2, zone 130, min level 10, level 11, `RequiredRaces` 434 (Horde), `QuestFlags`
      2 (party accept), `SpecialFlags` 2 (event), `LimitTime` 0, `StartScript` 0, `NextQuestInChain` 449; reward item 3455 x1,
      Undercity (68) +100, 880 XP; objectives "Escort Erland through the wolves, to Rane Yorick."
    - 1886 "The Deathstalkers" (`w0507:2480`): `RequiredClasses` 8 (Rogue), `RequiredRaces` 434, min level 10, level 13,
      `PrevQuestId` 1885, next 1898; needs item 7231 x1; 680 XP; objectives "Get Astor's Letter of Introduction and return it to
      Mennet Carkad in the Rogues' Quarter."
    - 452 "Pyrewood Ambush" (`w0507:1428`): `StartScript` 452, needs creature 2068 x1.
  - `w0507b` = `database_updates/world/20260507184157_world.sql` (givers and enders): Erland gives 435 (`w0507b:6778`), Rane ends
    it (`w0507b:597`) and gives 449 (`w0507b:6764`); Mennet Carkad 6467 gives and ends 1886 (`w0507b:8192`, `:2017`); Faerleia
    gives and ends 452 (`w0507b:6786`, `:621`). The base relation files hold the same (`creature_questrelation.sql:39`,
    `creature_involvedrelation.sql:39`).
  - `w0511l` = `database_updates/world/20260511053220_world.sql` (both loot tables replaced whole): creature loot 6497 holds 7231 at
    -100 (a quest drop: always, for a player who needs it, `w0511l:217731`); pickpocket loot 6497 holds 7231 at -50
    (`w0511l:448129`).
  - Faerleia's rows: `qss` = `base/tw_world_quest_start_scripts.sql:58` (452: remove npc flags, SET_FACTION 232, START_MAP_EVENT
    452, text 542, summon Councilman Smithers 2060 at +9 s); `base/tw_world_creature_ai_events.sql:52` (205802, a potion when
    leaving combat).
  - Nothing names 1978, 6497, 1950, 1951, 435, 1886, 623 or 624 in `creature_ai_events`, `creature_ai_scripts`,
    `creature_movement_template`, `quest_start_scripts`, `quest_end_scripts`, `generic_scripts`, `gossip_menu`,
    `gossip_menu_option`, `gossip_scripts`, `conditions`, the dated updates up to 20261111140000, `sql/d6` or `sql/wip_updates`. No
    id of the form 6497xxx exists anywhere in `sql/`, `modules/` or `src/` of fork/1181dev, nor in any fork branch's
    `test-cases/`.

## 1. Inventory

### 1.1 Units, texts, quests (map 0)

| Entry | Name | Facts | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 1978 | Deathstalker Erland | 11, 244 hp, faction 98, quest giver, CAN_ASSIST (`w0510:3678`) | 19107 (`cre:60`, respawn 413 s) | `npc_deathstalker_erlandAI` (`sp:116-228`) | `AggressorAI` (`ai_name` '') |
| 6497 | Astor Hadren | 13, 300 hp, faction 68, gossip, menu 0, loot and pickpocket 6497 (`w0510:7025`) | 44738 (`cre:60`, respawn 300 s, road patrol `mov:46`) | `npc_astor_hadrenAI` (`sp:40-61`) | `AggressorAI` |
| 1950 | Rane Yorick | 15, faction 68, quest giver, NO_AGGRO, female (`w0510:3656`); ends 435 | 19109 (`cre:60`) | the core's (no script) | the same |
| 1951 | Quinn Yorick | 14, faction 68, quest giver, NO_AGGRO, male (`w0510:3657`) | 17744 (`cre:57`), upstairs | the core's | the same |
| 1766, 1866 | Mottled Worg, Ravenclaw Slave | 11-12, factions 38 / 21, random movement | 7 worgs and 2 slaves by the path (sources list) | the core's | the same |
| 6467 | Mennet Carkad | the giver and ender of 1886, Undercity | 28496 (`cre:60`) | the core's | the same |
| 481-484, 534-544 (texts) | Erland's, Rane's, Quinn's lines | `bt:49`; 539 in Gutterspeak; 483 never said | | said by the hooks | none |
| 623, 624 (npc texts) | Astor's greetings | `npct:54` (2588, 2590) | | sent by the hooks | none (the default greeting) |
| 7231 (item) | Astor's Letter of Introduction | a quest drop (`w0511l:217731`), pickpocket -50 | | dropped when he dies | the same, but he cannot be killed by its holder |
| 435 (quest) | Escorting Erland | Horde, event quest, party accept (`w0507:1411`) | | started by the hook, completed at point 13 | taken, never completed |
| 1886 (quest) | The Deathstalkers | Horde rogues, needs 7231 (`w0507:2480`) | | completed by Astor's loot | taken, never completed |
| 2058 / 452 | Deathstalker Faerleia / Pyrewood Ambush | named by the header only; `EventAI` and `qss:58` | 18352 | the rows (no code) | the rows |

No other creature, gameobject, areatrigger, event or spell of the zone is named by the module.

### 1.2 The way in

- **Erland:** `.go creature 19107` puts Orko at Erland's spot. **No trash clear:** at faction 98 he is hostile to monsters, but
  the nearest worg (28322) stands 29.6 yd off with a 10 yd wander, beyond his 18 yd detection most of the time (lab point 9);
  the worgs on the path are the escort's subject (ER6-ER8). The quest is taken the player's way: Orko talks to Erland and
  accepts 435 (no prerequisite). `.quest add` is no accept here: it passes no giver, so the hook never runs (`Player.cpp:14987-15004`).
- **The path** (`swp:44`, 27 points): 8.0 yd to point 0, then west along the road through the worgs to point 13 (180.3 yd), north
  to Rane by the house (points 14-16), up the stairs to Quinn (points 21-26). At the walk speed (`speed_walk` 1, about 2.5 yd/s):
  point 0 at about acc+5.7 s, point 13 at about acc+78 s without fights, the end (gone) about 95 s after point 13.
- **Astor:** `.go creature 44738` follows his live spot on the road patrol (the hop goes to where he is, not to the spawn). The
  hello pauses his patrol (`NPCHandler.cpp:386-405`). Quest 1886 is given in the Undercity by Mennet Carkad after 1885; the card
  takes it by `.quest add 1886` (a FALLBACK: the giver is in another zone, and no hook hangs on its accept; `CanAddQuest` checks no
  class, `Player.cpp:14701-14710`).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); "Script not found" lines for the two names | the world log at start: a log read for the lab (6.10) | M | n/a | none (the run starts after the world's start) |
| W2 | Erland's and Astor's AI | `npc_deathstalker_erlandAI` (the EscortAI line `ScriptedEscortAI.cpp:550-555`), `npc_astor_hadrenAI` (`sp:58-61`, `:225-228`, `CreatureAISelector.cpp:44-46`) | `AggressorAI` today (`ai_name` ''); Erland `CreatureEventAI` after R1, Astor stays `AggressorAI` | `.npc aiinfo` on the subject in Setup, the reply waited for: the C++ class on i1 / i2 / w2, the rows class on i3 / w1 | M | n/a (the proof) | all |
| W3 | the module unloaded while running | an Erland or Astor already spawned keeps the C++ AI; the hooks go at once | the rows from the next accept, hello and respawn | none: `module unload` is a console command | U | D11 | none |

### 1.4 Erland and his escort, "ER" (quest 435)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ER1 | at the accept his npc flags go to 0 (no second accept while he walks) | `sp:220`, `ScriptedEscortAI.cpp:513` | none: "npcFlags: 2." stays (R1) | `.npc info` at acc+1: "npcFlags: 0." | M | D1 | both Erland cards |
| ER2 | at the accept he takes faction 232 until his respawn | `sp:217`, `Creature.cpp:2215` | none: faction 98 stays (R1) | the same `.npc info`: "Faction: 232." | M | D1 | both |
| ER3 | at the accept he says 481 (no target) | `sp:216` | **none** (no hook, `StartScript` 0; R1) | the monster-say record holds 481 ("Let's get to the others ...") within 3 s of acc | M | D1 | both |
| ER4 | he walks the 27 points of `script_waypoint` 1978, the first 2.5 s after the accept | `sp:220` (`Start(false, ...)`), `ScriptedEscortAI.cpp:26-46`, `:284-298`, `:519`, `swp:44` | none (no `creature_movement_template` 1978; he stands) | his first wire move in acc+2..acc+6 (the premise of every later step) | M | D2 | both |
| ER5 | at point 0 he says 482 to the player | `sp:156-158` | none (R1) | 482 ("Be careful, ... wolves ...") in acc+4..acc+10 | M | D2 | both |
| ER6 | a fight's start makes him say 543, 544 or 541 (at random, to the attacker) | `sp:195-209`, `ScriptedEscortAI.cpp:75-89` | none (R1) | Path: one of the three within 3 s of each wire `attack start` on Erland (at least one fight: the worgs 28322 / 28323 stand 11.6 / 4.8 yd from points 2 / 6) | M | D3 | sp-erland-escort |
| ER7 | while escorting he attacks a non-friendly unit that fights a player within 40 yd and in sight (CAN_ASSIST), beyond his own 18 yd aggro range | `ScriptedEscortAI.cpp:95-134`, `:136-166`, `Creature.h:1115`, `w0510:3678` (0x100000) | **none**: `CreatureEventAI` reads no CAN_ASSIST (R1 item 6) | Help: Orko attacks the worg 19112 (about 29 yd from point 2, wander 5), mark a; wire `attack start by 1978 on ` in a..a+4 | M | D3 | sp-erland-escort |
| ER8 | the worgs (38) and slaves (21) attack him on the path (232 is a player-masked faction); he fights, walks back to where the fight began and walks on | `fac:51`, `ScriptedEscortAI.cpp:351-369`, `:557-591`, `:371-433` | (R1: the waypoint movement resumes after combat; wip check) | the walk premise after the fights; ER9 at point 13 proves he walked on | M | D2 | sp-erland-escort |
| ER9 | at point 13 (2 s wait) he says 484 to the player and the escort's player (with his group at reward distance) gets 435 complete | `sp:159-162`, `Player.cpp:15977-15992` | **never**: nothing completes an event quest (R1) | 484 ("We made it! ...") in acc+60..acc+200 (a clock `until`, not a `wait_for`), mark h; `.quest status 435` "[COMPLETE]" by h+3, `isComplete` 1 beside it | M | D4 | sp-erland-escort |
| ER10 | at point 14 Rane says 534 to him (if he saw her within 30 yd while escorting; she is 3.8 yd from point 14) | `sp:128-145`, `sp:163-166`, `GridNotifiersImpl.h:78-83`, `ObjectMgr.h:138-175` | none (R1) | a monster-say by Rane Yorick holding 534 ("It's good to see you again, Erland. ...") in h+10..h+30, mark r | M | D5 | sp-erland-escort |
| ER11 | at point 15 he says 535 | `sp:167-169` | none (R1) | 535 ("Masses of wolves ...") in r+3..r+9 | M | D5 | sp-erland-escort |
| ER12 | at point 16 he says 536 | `sp:170-172` | none (R1) | 536 ("If I am excused ...") in r+8..r+14 | M | D5 | sp-erland-escort |
| ER13 | at point 24 (upstairs, by Quinn) he says 537 | `sp:173-175`, `swp:44` | none (R1) | 537 ("Hello, Quinn. ...") in r+25..r+50, mark q | M | D5 | sp-erland-escort |
| ER14 | at point 25 Quinn says 539 to him (if seen within 30 yd while escorting; 1.9 yd), in Gutterspeak | `sp:176-179`, `bt:49` (language 33) | none (R1) | a monster-say **by Quinn Yorick** in q+3..q+9 (the speaker judged; the text unverified, an Orc may read it garbled, lab point 6) | M | D5 | sp-erland-escort |
| ER15 | at point 26 he says 538 | `sp:180-182` | none (R1) | 538 ("Try to take better care of yourself, Quinn. ...") in q+8..q+14, mark b | M | D5 | sp-erland-escort |
| ER16 | after point 26's 30 s wait the path ends: the quest giver flag back, he disappears | `ScriptedEscortAI.cpp:252-283`, `Creature.cpp:3435-3447` | none (R1) | wire `gone 1978` in b+26..b+40 (GM off since Setup; the flag itself is read after his respawn, ER17) | M | D5 | sp-erland-escort |
| ER17 | 413 s after he is gone he is back at his spawn, faction 98 and quest giver again | spawn respawn 413 (`cre:60`), `ScriptedEscortAI.cpp:180-195`, `Creature.cpp:2215` | the same once R1 restores on respawn (today he never leaves) | sp-erland-lost: `seen 1978` in f+400..f+440 at the spawn (GM off, at least 2 s before the window); `.npc info` "Faction: 98." and "npcFlags: 2." | M | = | sp-erland-lost |
| ER18 | the lost escort: his player dead or beyond 100 yd, checked every 5 s out of combat: 435 fails, he goes home and disappears | `ScriptedEscortAI.cpp:214-243`, `:307-327`, `:168-178`, `:332-349`, `Player.cpp:15994-16008` | none (R1; D6, D7) | sp-erland-lost: Orko runs about 130 yd off, mark l; `.quest status 435` "[FAILED]" (the string a lab point) and the quest log's `isComplete` -1 in l..l+15, mark f | M | D6 | sp-erland-lost |
| ER19 | his death on the way fails 435 | `ScriptedEscortAI.cpp:168-178` | none (R1) | none: the worgs are his level and would need Orko to stand by; a GM kill is a shortcut | U | D6 | none |
| ER20 | the group: credit at point 13 to members at reward distance; then the lost check counts every member whose quest is complete as lost, so within 5 s the escort fails, he goes home and the Rane / Quinn scene (points 14-26) never plays (8.2 item 1) | `sp:161`, `ScriptedEscortAI.cpp:218-235`, `:307-327` | R1 keeps the scene (its failure condition reads no quest state; D7) | none: Orko plays alone | U | D7 | none |
| ER21 | an accept refused by `Start` (in combat, already escorting) still says 481 and sets faction 232 (8.2 item 3) | `sp:216-220`, `ScriptedEscortAI.cpp:470-480` | n/a (R1 has no refused start) | none: at rest he fights only what wanders into his 18 yd; proven from the code | U | = | none |
| ER22 | the fight lines are said at any fight, also at rest (no escort check; at faction 98 he is hostile to monsters and the Alliance) (8.2 item 5) | `sp:195-209`, `fac:51` (98) | R1 copies it (no map-event gate on the aggro event) | none: a worg wandering into his range at rest is chance; recorded if it comes (lab point 9) | U | = | none |
| ER23 | 483 "We're almost there!" is declared and never said (8.2 item 6) | `sp:101` | none | none: proven from the code; no source says where it belongs | U | = | none |

### 1.5 Astor Hadren, "AS" (quest 1886)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AS1 | his hello without 1886: npc text 623 (2588), no option | `sp:63-71`, `npct:54` | the default greeting (menu 0, `Player.cpp:14406-14414`), no option | Setup: Rogo opens his dialog: `options=0`; the gossip text begins "What do you want" (unverified until a first run records it, lab point 5) | M | D8 | sp-astor |
| AS2 | his hello with 1886 incomplete: 623 and the option "You're Astor Hadren, right?" | `sp:65-68` | **none**: no option (R1) | Talk: `options=1`, its text "You're Astor Hadren, right?" (unverified, lab point 5) | M | D8 | sp-astor |
| AS3 | the first option: npc text 624 (2590) and the option "You've got something I need, Astor. ..." | `sp:77-80`, `npct:54` | none (R1) | Talk: after `SelectGossipOption(1)`, `options=1` and the text begins "Yes, I am." (unverified) | M | D8 | sp-astor |
| AS4 | the second option: the dialog closes, he takes faction 21 and attacks the player | `sp:81-85`, `fac:51` (21) | none (R1) | Turn: after `SelectGossipOption(1)`, mark t: `GossipFrame` hidden in t..t+2; wire `attack start by 6497 on ` in t..t+3; `UnitCanAttack('player','target')` 1 at t+1 (no `.gm on` in a fight: it would make him evade) | M | D9 | sp-astor |
| AS5 | an evade (the player out of reach) resets him to faction 68 | `sp:47-50`, `ScriptedAI.cpp:88-106` | none (R1: the temporary faction restored at combat stop) | Vanish: Rogo vanishes (the rogue's own Vanish), mark v; his `attack stop` or evade on the wire in v..v+8; `.npc info` "Faction: 68." at v+10 | M | D9 | sp-astor |
| AS6 | his death drops 7231 for the player who needs it, which completes 1886 | `w0511l:217731`, `w0507:2480` | **never**: no holder of 1886 can attack him (R1) | Kill: Rogo talks again (AS2, AS3 again), turns him (AS4 again), kills him, loots; the bag's count of 7231 is 1; `.quest status 1886` "[COMPLETE]" (oneself selected), `isComplete` 1 beside it | M | D9 | sp-astor |
| AS7 | his death puts faction 68 back (on the corpse) | `sp:52-55` | none (R1: restored at combat stop, which death calls) | `.npc info` on the corpse at k+3: "Faction: 68." | M | D9 | sp-astor |
| AS8 | the select does not re-check 1886: a player who saw the option and then lost the quest (abandon) can still turn him (8.2 item 2) | `sp:73-88` | n/a | none: proven from the code | U | = | none |
| AS9 | the pickpocket loot (7231 at -50) | `w0511l:448129` | the same | none: no holder of 1886 can pick his pocket on either mode (faction 68 is friendly to the Horde; after AS4 he is in combat); an Alliance rogue can, but cannot hold 1886 | U | = | none |
| AS10 | his road patrol (39 points) and the hello's pause of it | `mov:46`, `NPCHandler.cpp:386-405` | the same | none judged: the Setup hops to his live spot | E | = | none |

### 1.6 The quests, "Q", and Faerleia, "F"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | Erland offers 435 to the Horde from level 10; an event quest with party accept | `w0507:1411`, `w0507b:6778` | the same | none judged: the accept is the act of ER1-ER4 | E | = | none |
| Q2 | Rane ends 435 (item 3455, Undercity +100, 880 XP) and then offers 449 | `w0507b:597`, `:6764` | the same | sp-erland-escort's Turn-in: Orko walks to Rane and turns 435 in (`trtturnin`); the bag holds 3455; 435 leaves the log (premise: ER9) | E | = | sp-erland-escort |
| Q3 | 1886 (Horde rogues, after 1885) is given and ended by Mennet Carkad in the Undercity; it needs 7231 x1 | `w0507:2480`, `w0507b:8192`, `:2017` | the same | none: base data; the card takes 1886 by `.quest add` | E | = | none |
| F1 | Deathstalker Faerleia and "Pyrewood Ambush" are named by the module's header and ContentData, but have no code; they run on rows on every world | `sp:17-28` (no code) | `EventAI` (`w0510:3737`), `qss:58`, `base/tw_world_creature_ai_events.sql:52` | none: not the module's (8.2 item 8) | E | D12 | none |

### 1.7 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the accept | npc flags 0, faction 232, text 481 | nothing | **rows wrong** (R1) | ER1-ER3 |
| D2 | the walk | 27 points at walk speed 2.5 s after the accept, resumed after each fight; 482 at point 0 | he stands | **rows wrong** (R1) | ER4, ER5, ER8 |
| D3 | the fight line and the assist | 541 / 543 / 544 at a fight's start; he joins his player's fights (CAN_ASSIST) | neither | **rows wrong** (R1; the assist on the escort's player only, DECISIONS 4) | ER6, ER7 |
| D4 | the credit | point 13: 484 and 435 complete | none: 435 can never be completed | **rows wrong** (R1) | ER9 |
| D5 | the scene and the end | Rane's 534, his 535 / 536 / 537, Quinn's 539, his 538; gone after 30 s with the quest giver flag back | none | **rows wrong** (R1) | ER10-ER16 |
| D6 | the fail | the lost check and his death fail 435; he goes home and disappears | none | **rows wrong** (R1) | ER18, ER19 |
| D7 | the lost check's shape | every 5 s, out of combat only, the group's online members (all lost, or all complete -> fail, which loses the scene) | a map event's failure condition on the starter alone (CONDITION_ESCORT, out of combat by condition 999) | **open**: no condition reads a group (DECISIONS 5) | ER18, ER20 |
| D8 | Astor's greetings | 623, with the option while 1886 is incomplete; 624 with the second option | the default greeting, no option | **rows wrong** (R1) | AS1-AS3 |
| D9 | Astor turned | faction 21 and his attack at the second option; 68 back at evade and death; 1886 completable | he stays friendly to the Horde: 1886 cannot be completed by its holders | **rows wrong** (R1) | AS4-AS7 |
| D10 | the rows on a C++ world | the module's AI and hooks | the EventAI rows inert; R1's `StartScript` gated off; the gossip menu unused (1.8) | **equal on both** by design | 1.8 |
| D11 | the module unloaded at run time | a spawned Erland or Astor keeps the C++ AI | the rows from the next accept / hello / respawn | **equal on both** by design | W3 |
| D12 | Faerleia and 452 | no code (the header only) | `EventAI` and `qss:58` | **equal on both**: the rows run on both worlds | F1 |

### 1.8 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 1978 ('' today, 'EventAI' after R1) | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); `.npc aiinfo` prints the class |
| R1's `creature_ai_events` for 1978 and its `creature_movement_template` | no | no `CreatureEventAI` is made; the C++ escort walks `script_waypoint`, not `creature_movement_template` |
| R1's `quest_template.StartScript` 435 and its `quest_start_scripts` | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` whatever the hook returned (`Player.cpp:14987-15004`); ungated, a second 481, a map event and a second path would start. R1's first step ends the script on the shared condition 230121 (SCRIPT_LOADED, "the C++ runs"), as Swamp of Sorrows' and Redridge's escort packages |
| R1's `gossip_menu_id` on 6497 and its menus, options and gossip script | no | the C++ hello answers (`sp:63-71` returns true), so the core never builds the DB menu (`NPCHandler.cpp:400-404`); the options and their script are reachable only from that menu |

Verdict: nothing doubles once R1 carries the gate.

## 2. Existing cards (read)

None touches the module. Searched `test-cases/` (this worktree, every SHEET and generator) and trt `Claude outputs/karty/test/` (433
flat cards today) for Erland, Astor, Hadren, Yorick, Silverpine, "Escorting Erland", "The Deathstalkers" and the ids 1978, 6497,
19107, 44738, 435, 1886: no hit names the module's subjects. The only near hits are other things: the substring "erland" in Judge
Sutherland (Gilneas City), coordinates and line numbers that contain the digits. Shadowfang Keep (map 33, its own module) lies in
the zone but shares nothing with this module.

Nothing to keep, rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (5): AS10 (the patrol and the hello's pause, core and base data), Q1 (the offer), Q2 (the turn-in at Rane, base data; read
  by sp-erland-escort as its last step), Q3 (1886's giver and needs), F1 (Faerleia: rows on both worlds, not the module's).
- **U** (8):
  - W3: `module unload` is a console command.
  - ER19: his death needs Orko to let the worgs kill him (long, not deterministic) or a GM kill (a shortcut).
  - ER20: Orko plays alone (D7 open; 8.2 item 1 proven from the code).
  - ER21: a refused start needs him in combat at the accept; proven from the code (8.2 item 3).
  - ER22: a fight at rest is chance; recorded if it comes (8.2 item 5).
  - ER23: a line never said; proven from the code (8.2 item 6).
  - AS8: needs an abandon between the hello and the select; proven from the code (8.2 item 2).
  - AS9: no holder of 1886 can pick his pocket on either mode.
- **M without a card** (1): W1, a log read for the lab (6.10).

## 4. Party

- **Orko alone** for sp-erland-lost and sp-erland-escort, **Rogo alone** for sp-astor (`group = false`, no `companion`), both
  Horde (4.1).
- `.god on` in each Setup (god mode is on in every card).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature`, `.npc aiinfo`, `.npc info`, `.quest status`,
  `.gps`, and marked FALLBACKs (`.go xyz` when a walk fails, `.quest add 1886`). The accept, the follow, the fights, the run away,
  the walks, the dialogs, Vanish, the kill, the loot and the turn-in are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac:51`) | For Orko / Rogo (Horde) | For One (Alliance) |
|---|---|---|---|---|
| Erland 1978 (19107) | the escort's subject, quest giver | 98, then 232 during the escort | friendly; gives 435 (`RequiredRaces` 434) | **hostile**; cannot take 435 |
| Rane 1950 (19109), Quinn 1951 (17744) | the scene, Rane ends 435 | 68 | friendly | hostile (and SUMMON_GUARD) |
| Mottled Worgs 1766, Ravenclaw Slaves 1866 | the escort's enemies | 38 / 21 (hostile to players, so to 232) | hostile, grey (11-12): they attack Erland, Orko joins | the same |
| Astor 6497 (44738) | the gossip's subject | 68, then 21 after the second option | friendly until turned; Rogo holds 1886 (`RequiredClasses` 8) | hostile at 68; cannot hold 1886 |

Lead faction:
- **sp-erland-lost, sp-erland-escort: Orko** (Horde). 435 is Horde only and the Deathstalkers are the Undercity's; One cannot take
  it, and Erland, Rane and Quinn are hostile to him. Rogo could play them as well; Orko is the default Horde lead.
- **sp-astor: Rogo** (Horde, Rogue). 1886 is Horde only and Rogue only; Orko is a warrior and cannot hold it. Rogo's Vanish is also
  the played way to make Astor evade (AS5).

## 5. Card plan (3 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| sp-erland-lost | `Escorting-Erland` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Back | W2, ER1-ER5, ER18, ER17 | about 8 min (7 of them his respawn) |
| sp-erland-escort | `Escorting-Erland` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Help; Path; Credit; Rane; Quinn; Leave; Turn-in | W2, ER1-ER16, Q2 | about 5 min |
| sp-astor | `The-Deathstalkers` | Rogo | i1 / i2 / w2 | i3 / w1 | Setup; Quest; Talk; Turn; Vanish; Kill | W2, AS1-AS7 | about 2 min |

One card per subject for both modes: no `-cpp` twin. How each card tells the modes apart: W2 in Setup, `.npc aiinfo` with the
subject selected, the class asserted as a premise and recorded against the run's world. The checks that the rows do not meet today
carry a per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is green). No check carries an
`expect_fail` on a C++ world.

Expected:
- sp-erland-lost: green on C++. **Red on rows** today at Accept (ER1-ER3: "npcFlags: 2.", "Faction: 98.", no 481; ER4 no move; ER5
  no 482), expect-failed on i3 / w1 by R1; Away and Back "nelze posoudit" by their premise (Erland walking, 435 failed). Green after
  R1.
- sp-erland-escort: green on C++. **Red on rows** today at Accept, expect-failed by R1; Help, Path, Credit, Rane, Quinn, Leave and
  Turn-in "nelze posoudit" by their premise (Erland walking, 435 complete). The card still runs to its end on rows: every later
  window is a clock `until`, none a `wait_for` (5.1). Green on rows after R1.
- sp-astor: green on C++. **Red on rows** today at Talk (AS2: `options=0`), expect-failed by R1; AS1's text read differs too (the
  default greeting), expect-failed by R1; Turn, Vanish and Kill "nelze posoudit" by their premise (the option shown). Green after
  R1.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 0 is per world, so the two runs
share nothing. **Within one world:** the two Erland cards use the same Erland, so they run one after the other: sp-erland-lost first
(it ends with Erland back and read, ER17), then sp-erland-escort (it ends with him gone for 413 s). sp-astor shares nothing with
them and may run alongside (another character, about 560 yd away). **No cut into sub-cards:** an escort cannot start at a later point;
sp-erland-escort is one walk, and the lost check is cut out into its own short card. sp-astor is one dialog chain on one NPC: its
Vanish step must come before the kill (after the kill 1886 is complete and the option is gone).

### 5.1 Card spec

Build them with a generator `test-cases/Silverpine-Forest/sp_cards.py` that copies the helpers of
`test-cases/Swamp-of-Sorrows/sw_cards.py` (or Redridge's `rr_cards.py`) as they stand: the `.npc aiinfo` read waited for,
`trtwatch` for the monster-say record, `trtaccept`, `trtturnin`, the quest log read, the `.gps` probe of
`test-cases/Blackrock-Spire/bs_cards.py` (`gps_probe`), the marks and the clock `until`s, the follow, the assist; and for sp-astor
the `gossip_read` of `test-cases/Gnomeregan/gn_cards.py` and the `loot_part` / bag count of `test-cases/Maraudon/ma_cards.py`.

Each card's `[card]`:
- `dungeon = "Silverpine Forest"`, `family = "sp"`, `suites = ["Silverpine Forest"]`, `covers =
  ["modules/mod-zone-silverpine-forest/"]`;
- `depends` = `core:modules/mod-zone-silverpine-forest/`, the rows update `rows:<stamp of sp-rows>` (once R1 has its dated update),
  and `trt:crates/trt/`;
- `[setup] quests_absent = [435]` (the Erland cards) or `[1886]` (sp-astor);
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on i3 /
  w1) and the lead faction line (Orko, Horde: 435 is Horde only and the Deathstalkers are the Undercity's; Rogo, Horde Rogue: 1886
  is a Horde rogue quest);
- `trash = "none"` with the reason: Erland is not in combat at rest (the nearest worg is beyond his range), the worgs on the path are
  the subject; Astor patrols a road with nothing hostile to Rogo near.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps (the lessons of the last cards):
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature <guid>`, wait 8 s; `TargetByName` (a
  frame late, then re-read); the premises; `.npc aiinfo`, the class as the W2 premise; `ClearTarget()`; `.gm off`. `forbid_err`
  from Setup.
- **GM off before every `seen` / `gone` window, and the window starts at least 2 s after `.gm off`**: a GM in GM mode is sent what a
  player is not (`GameObject.cpp:1278-1284`), and the client drops it only at the next visibility pass (about 2 s). So ER16's `gone`
  and ER17's `seen` are read with GM off since well before; every `.gm on` read inside a step is followed by `.gm off` and 2 s.
- **A quest's server state is read by `.quest status <id>` ("Quest ID: N - [COMPLETE]", `Commands.cpp:4276`)**, with the player
  selected first (`TargetUnit('player')`: the command reads the selected player, else oneself), the client's `isComplete` beside it.
  Never `.quest complete` as a premise: it leaves spell-cast counters at 0 and the client's `isComplete` nil. `.quest add` is not an
  accept: it passes no giver, so `OnQuestAccept` never runs; 435 is accepted only by Erland's own dialog. `.quest add 1886` is fine
  (no hook hangs on 1886's accept), marked FALLBACK.
- **The client is benilla**: the gossip texts (2588, 2590), the option texts (2589, 2591), the quest log's objective lines and the
  text of a line in another language (539, Gutterspeak) are assumptions; each such read is marked unverified until a first run
  records it (lab points 5 and 6). The judged reads are the option counts, the speakers, the quest ids and states, the item counts
  and the wire records.
- **A chat `forbid` needs a chat line inside its window**, else the judge cannot tell silence from a dead log ("nelze posoudit").
  Where a forbid window may stay silent (sp-erland-lost's Away: no 484; sp-astor's Vanish: no attack line), a `gps_probe` goes
  before the window's end mark: `TargetUnit('player')` first (`.gps` reads the selection; a unit gone in the same tick leaves none),
  then `.gps`, then a plain wait of 2 s.
- **Never a `wait_for` on a line one mode may never produce**: a timeout stops the whole run. Every Erland line, the credit, the
  `gone`, the `seen` and Astor's attack are absent on a rows world today, so each is read in a clock window (`until` from the mark)
  and the next step starts on the clock. `wait_for` only on what both modes answer: the `.npc aiinfo` reply, `.npc info`, `.quest
  status`, `.gps`.
- **Played where a player can**: the accept by the quest dialog, the follow by `FollowUnit`, the fights by `AssistUnit` +
  `AttackTarget()`, the run away and the walks by trt walk, the dialogs by `SelectGossipOption`, Vanish by `CastSpellByName`, the
  kill by melee, the loot by a click, the turn-in by `trtturnin`.
- **Every window hangs on a mark set by the act and ends inside its step.**
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors redden `forbid_err`).

Per card:
- **sp-erland-lost** (Erland 19107). Lead faction: Orko (Horde), because 435 is Horde only and the Deathstalkers are the Undercity's.
  - Setup: `.go creature 19107`; Erland selected: alive, within 10 yd, not in combat; `.npc info` "npcFlags: 2." and "Faction: 98."
    (premises); `.npc aiinfo`, the class (W2). `.gm off`.
  - Accept: `trtwatch()` armed; Orko opens Erland's dialog and accepts 435 (`trtaccept`), mark acc. Checks: 481 within 3 s of acc
    (ER3); `.gm on`, `.npc info` at acc+1 with him selected: "Faction: 232." (ER2) and "npcFlags: 0." (ER1); `.gm off`; his first
    wire move in acc+2..acc+6 (ER4; the premise of the later steps); 482 in acc+4..acc+10 (ER5).
  - Away (premise: Erland moving): at acc+10 Orko runs (trt walk, run mode) to a spot about 130 yd east of the spawn, away from the
    path, which runs west (candidate 1530 1100, lab point 3; `.go xyz` to it as the FALLBACK, with the z from a first run's `.gps`),
    mark l at arrival. Checks: `.quest status 435` (Orko selected first) "[FAILED]" and the quest log's `isComplete` -1 in l..l+15,
    mark f (ER18, D6). Forbid 484 in acc+10..f (a `gps_probe` before f).
  - Back: Orko walks back to the spawn (trt walk; `.go xyz` FALLBACK), GM off, then waits there. Checks: wire `seen 1978` in
    f+400..f+440 (ER17: back 413 s after he went); `.gm on`, `.npc info` with him selected: "Faction: 98." and "npcFlags: 2."
    (ER17); `.gm off`. Cleanup (not judged): Orko abandons the failed 435.
- **sp-erland-escort** (Erland 19107, the worg 19112, Rane 19109, Quinn 17744). Lead faction: Orko (Horde), the same reason.
  - Setup: as above.
  - Accept: as sp-erland-lost's (ER1-ER5, mark acc).
  - Help: when Erland nears point 2 (about acc+13), Orko runs to the worg 19112 (trt walk to its spot, about 29 yd from point 2 and
    beyond Erland's 18 yd range) and attacks it (`TargetByName('Mottled Worg')` on the one nearest that spot, `AttackTarget()`),
    mark a. Checks: wire `attack start by 1978 on ` in a..a+4 (ER7, D3); one of 541 / 543 / 544 within 3 s of that line (ER6). Orko
    kills the worg.
  - Path: `FollowUnit('Deathstalker Erland')`; each time Erland has a victim, `AssistUnit('Deathstalker Erland')`, `AttackTarget()`;
    out of combat, `FollowUnit` again. Checks: one of 541 / 543 / 544 within 3 s of each further `attack start` on Erland (ER6,
    ER8). Forbid "435 failed" in the quest log for the whole step (Orko stays within 100 yd). The step ends on the clock at acc+200
    or at Credit's mark, whichever comes first.
  - Credit: 484 in the monster-say record in acc+60..acc+200 (a clock `until`, lab point 1), mark h (ER9); `.quest status 435`
    (Orko selected first) "[COMPLETE]" by h+3, `isComplete` 1 beside it (ER9, D4). Orko keeps following.
  - Rane: a monster-say by Rane Yorick holding 534 in h+10..h+30, mark r (ER10); 535 by Erland in r+3..r+9 (ER11); 536 in r+8..r+14
    (ER12).
  - Quinn: Orko follows him up the stairs. 537 in r+25..r+50, mark q (ER13); a monster-say by Quinn Yorick in q+3..q+9 (ER14, the
    speaker judged, the text recorded); 538 in q+8..q+14, mark b (ER15).
  - Leave: Orko stands still beside Quinn (no follow). Wire `gone 1978` in b+26..b+40 (ER16; GM off since Setup).
  - Turn-in: Orko walks down to Rane (trt walk, about 23 yd) and turns 435 in with its reward (`trtturnin`, Q2). Checks: the bag
    scan's count of 3455 is 1 (benilla's 1.12 API has no `GetItemCount`); 435 no longer in the quest log.
- **sp-astor** (Astor 44738). Lead faction: Rogo (Horde Rogue), because 1886 is a Horde rogue quest.
  - Setup: `.go creature 44738` (his live spot on the road); Astor selected: alive, within 10 yd, not in combat; `.npc info`
    "Faction: 68." (premise); `.npc aiinfo`, the class (W2); `ClearTarget()`; `.gm off`, 2 s. Rogo opens his dialog (target,
    interact): `gossip_read`: `options=0`, the text begins "What do you want" (AS1, unverified until recorded); close it.
  - Quest: `.quest add 1886` (FALLBACK: the giver is in the Undercity; marked), then `.quest status 1886` (Rogo selected first)
    "[INCOMPLETE]" (the premise of the later steps; the string a lab point).
  - Talk: Rogo opens his dialog: `gossip_read`: `options=1`, the option "You're Astor Hadren, right?" (AS2, D8);
    `SelectGossipOption(1)`, w 1; `gossip_read`: `options=1`, the text begins "Yes, I am." (AS3).
  - Turn: `SelectGossipOption(1)`, mark t. Checks: `GossipFrame` hidden in t..t+2; wire `attack start by 6497 on ` in t..t+3; with
    him selected, `UnitCanAttack('player','target')` 1 at t+1 (AS4, D9). Rogo does not strike (god mode keeps him alive).
  - Vanish: at t+4 Rogo casts Vanish (`CastSpellByName('Vanish')`), mark v. Checks: his `attack stop` or `evade` wire line in
    v..v+8 (the form a lab point 7); `.gm on`, `.npc info` at v+10 with him selected: "Faction: 68." (AS5); `.gm off`, 2 s. Forbid a
    new `attack start by 6497` in v+2..v+12 (a `gps_probe` before its end). FALLBACK if Vanish does not drop him (recorded):
    `.gm on` (a GM cannot be attacked, so he evades), then the same read.
  - Kill: Rogo waits for Astor at rest (premise: not in combat), opens his dialog again (`options=1`), picks both options (AS2,
    AS3 again) and Astor attacks (AS4 again); Rogo attacks (`AttackTarget()`) and kills him, mark k; loots (a click with auto-loot);
    the bag scan's count of 7231 is 1 (AS6); `.quest status 1886` (Rogo selected first) "[COMPLETE]", `isComplete` 1 beside it
    (AS6, D9); `.gm on`, `.npc info` on the corpse at k+3: "Faction: 68." (AS7); `.gm off`. Cleanup (not judged): Rogo abandons
    1886.

## 6. Open checks (the lab, read-only)

Ten points (nine SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2, 3, 5 and 8 decide whether a world can run the cards. None writes; none needs a client. Points 4 and 9
also guard the lessons of 5.1: a world with any extra row on these entries (a stray `creature_movement_template`, a gossip menu)
would answer a C++ card in a way the rows would not, and a forbid window would then hear an unexpected line.

1. The templates as each world has them (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `health_min`, `faction`, `npc_flags`, `unit_flags`, `speed_walk`, `detection_range`, `gossip_menu_id`, `loot_id`, `pickpocket_loot_id`, `ai_name`, `movement_type`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (1978, 6497, 1950, 1951, 1766, 1866);
   ```
   Expected: as `w0510` (sources list): 1978 faction 98, `npc_flags` 2, `ai_name` '', `flags_extra` 1572864, `script_name`
   'npc_deathstalker_erland'; 6497 faction 68, `npc_flags` 1, `gossip_menu_id` 0, loot 6497, `script_name` 'npc_astor_hadren';
   1950 / 1951 faction 68; 1766 faction 38; 1866 faction 21.
2. The spawns, addons and Astor's patrol (1.2, ER17):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `guid` IN (19107, 19109, 17744, 44738, 19112, 28322, 28323, 19106);
   SELECT * FROM `creature_addon` WHERE `guid` IN (19107, 44738);
   SELECT COUNT(*), MIN(`point`), MAX(`point`) FROM `creature_movement` WHERE `id` = 44738;
   ```
   Expected: as `cre` (19107 at 1409.68 1090.26 53.7694, respawn 413; 44738 respawn 300, movement 2); no addon; 39 points.
3. The C++ path (ER4-ER16):
   ```sql
   SELECT COUNT(*), MIN(`pointid`), MAX(`pointid`), SUM(`waittime`) FROM `script_waypoint` WHERE `entry` = 1978;
   SELECT `pointid`, `location_x`, `location_y`, `location_z`, `waittime` FROM `script_waypoint` WHERE `entry` = 1978 AND (`waittime` > 0 OR `pointid` IN (0, 26));
   ```
   Expected: 27, 0, 26, 57000; 0 at 1406.32 1083.1 52.55 (0); 13 (2000); 14, 15, 16, 24, 25 (5000 each); 26 (30000) at 1312.59
   1207.21 58.51.
4. Nothing else moves, scripts or greets them (D1-D9, 1.8):
   ```sql
   SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` IN (1978, 6497);
   SELECT COUNT(*) FROM `creature_movement` WHERE `id` = 19107;
   SELECT `id`, `creature_id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` IN (1978, 6497, 1950, 1951);
   SELECT `id`, `command` FROM `quest_start_scripts` WHERE `id` = 435;
   SELECT `id`, `command` FROM `quest_end_scripts` WHERE `id` IN (435, 1886);
   SELECT `entry`, `text_id` FROM `gossip_menu` WHERE `text_id` IN (623, 624) OR `entry` BETWEEN 6497001 AND 6497099;
   SELECT COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 6497001 AND 6497099;
   SELECT COUNT(*) FROM `gossip_scripts` WHERE `id` BETWEEN 6497001 AND 6497099;
   SELECT COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 6497001 AND 6497099;
   SELECT `condition_entry`, `type`, `value1`, `value2`, `flags` FROM `conditions` WHERE `condition_entry` IN (230121, 230126, 230130, 999);
   ```
   Expected: 0, 0, none, none, none, none, 0, 0, 0 (the R1 range free); 230121 = (62, flags 3), 230126 = (25, 2, 100), 230130 =
   (25, 1, 0) where a shared package is applied (R1 reuses them), 999 = the source not in combat.
5. The quests and their givers (Q1-Q3, ER9, AS6):
   ```sql
   SELECT `entry`, `Title`, `Method`, `MinLevel`, `QuestLevel`, `RequiredClasses`, `RequiredRaces`, `QuestFlags`, `SpecialFlags`, `PrevQuestId`, `LimitTime`, `StartScript`, `CompleteScript`, `ReqItemId1`, `ReqItemCount1`, `RewItemId1`, `RewItemCount1` FROM `quest_template` WHERE `entry` IN (435, 1886);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (435, 1886, 449);
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (435, 1886);
   ```
   Expected: as `w0507:1411` and `:2480` (435: races 434, flags 2, special 2, start script 0, item 3455 x1; 1886: classes 8, races
   434, prev 1885, needs 7231 x1); 1978 gives 435, 1950 ends it and gives 449; 6467 gives and ends 1886.
6. The texts (ER3-ER16, AS1-AS3):
   ```sql
   SELECT `entry`, `male_text`, `female_text`, `chat_type`, `language_id` FROM `broadcast_text` WHERE `entry` IN (481, 482, 483, 484, 534, 535, 536, 537, 538, 539, 541, 543, 544, 2588, 2589, 2590, 2591);
   SELECT `ID`, `BroadcastTextID0` FROM `npc_text` WHERE `ID` IN (623, 624);
   ```
   Expected: as `bt:49` and `npct:54`: language 0 except 539 (33); 534 with a female text only; 623 = 2588, 624 = 2590.
7. The factions (ER2, ER8, AS4, 4.1):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask`, `enemy_faction1`, `friend_faction1` FROM `faction_template` WHERE `id` IN (21, 38, 68, 98, 232);
   ```
   Expected: as `fac:51`: 232 our 5, hostile 8; 38 and 21 hostile 1 (so hostile to Erland at 232, not at 98); 68 hostile 2.
8. Astor's loot (AS6, AS9):
   ```sql
   SELECT `entry`, `item`, `ChanceOrQuestChance`, `mincountOrRef`, `maxcount`, `condition_id` FROM `creature_loot_template` WHERE `entry` = 6497;
   SELECT `entry`, `item`, `ChanceOrQuestChance`, `condition_id` FROM `pickpocketing_loot_template` WHERE `entry` = 6497;
   ```
   Expected: 7231 at -100 in the creature loot, at -50 in the pickpocket loot, no condition.
9. The path's neighbours (ER6-ER8, the Help step's subject):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `wander_distance` FROM `creature` WHERE `map` = 0 AND `id` IN (1766, 1866) AND `position_x` BETWEEN 1260 AND 1420 AND `position_y` BETWEEN 1040 AND 1240;
   ```
   Expected: the seven worgs and two slaves of the sources list; 19112 at 1384.2 1054.6, wander 5.
10. Config and log (W1): in each world's last startup log the module line (`ldr:21` on a C++ world; `ldr:17` or none on a rows
   world) and any line naming the scripts or the path: `grep -n -E
   "mod-zone-silverpine-forest|npc_deathstalker_erland|npc_astor_hadren|script_waypoint" Server.log DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. The walk: Erland's walk speed on the wire, the time from acc to 484 and the number of fights. The Credit window (acc+60..acc+200)
   is set from the path (188 yd at about 2.5 yd/s, 2.5 s start) with the fights' margin; narrow it from the first C++ run, and set
   the card's timeout (about 600 s for the escort, 720 s for the lost card) the same way.
2. The scene's timing: the delays from 484 to 534, from 534 to 535 / 536, to 537 and on to 538 and `gone`; set the windows of
   ER10-ER16 from the first C++ run (the sheet's are from the path and the waits). A Ravenclaw Slave (19106, 15.3 yd from point
   14, wander 10) may attack him by Rane and push the lines back; record it.
3. The way away: whether the candidate spot 1530 1100 is reachable on foot and more than 100 yd from Erland when Orko gets there;
   its z (`.gps`) for the `.go xyz` FALLBACK; the delay from arrival to the fail (the 5 s check, Erland out of combat).
4. The assist: that the worg 19112 is in Erland's sight from point 2, that his own 18 yd range does not reach it first, and the wire
   form of his attack line; whether a worg reaches him first anyway (28322 stands 11.6 yd from point 2).
5. The gossip as benilla shows it: `GetGossipText()` for 623 and 624 (the `$c` of 2588 resolved), `GetGossipOptions()` for the two
   options, and the default greeting on a rows world.
6. The monster-say record: the speakers' names for 534 (Rane) and 539 (Quinn), and how 539 in Gutterspeak shows to an Orc (plain
   or garbled); whether 481, said with no target, shows the same; the `$n` of 482 and 484.
7. Vanish: whether Astor drops Rogo and evades (and the wire form: `attack stop`, `evade`, the walk home), and how fast; if not, the
   `.gm on` FALLBACK's line. That `.npc info` reads 68 after the evade and on the corpse.
8. The strings of `.quest status`: "[INCOMPLETE]", "[COMPLETE]", "[FAILED]" as `QuestStatusToString` prints them; set the expects
   from the first run.
9. Anything else that comes in: every `attack start by <entry>` that is not Orko's or Rogo's own fight (a worg wandering into
   Erland's range at rest, ER22), and a fight line said then.
10. `.npc aiinfo`'s class string per world (namespace `mod_zone_silverpine_forest`, MSVC `struct ` prefix) and the EscortAI line the
   C++ prints for Erland: set the expect from the first runs.
11. GM visibility: every `seen` / `gone` read starts at least 2 s after `.gm off` (5.1); if a `gone 1978` still comes late, record
   the delay.

## 8. Coverage check (Opus, 2026-11-11)

Independent inventory of the module (2 names, 5 hooks, 248 + 22 lines of C++, the README and the conf) against the world rows on
fork/1181dev 20055beb9 and the escort base.

### 8.1 Every row to its card

Read by a card: W2 (all); ER1-ER5 (both Erland cards); ER6-ER16 (sp-erland-escort); ER17, ER18 (sp-erland-lost); AS1-AS7
(sp-astor); Q2 (sp-erland-escort).

No card: M: W1 (log read, 6.10); E: AS10, Q1, Q3, F1; U: W3, ER19-ER23, AS8, AS9.

### 8.2 Module defects and rows defects

The module fixes go on a branch off fork/1181dev 20055beb9 (`fix/sp-module`). Items 1 and 3 are gameplay notes that need a decision
before any change (A16: the C++ is the reference until proven wrong); items 2 and 4-7 change nothing a card reads; items 8 and 9
are text.

1. **Low, group only.** `sp:161` then `swp:44`: the credit at point 13 completes 435 for the group, and then
   `ScriptedEscortAI.cpp:231-232` counts every member whose quest is no longer incomplete as lost; within 5 s
   (`ScriptedEscortAI.cpp:307-327`) the escort fails, `ResetEscort` puts Erland home and he disappears, so the whole Rane and Quinn
   scene (points 14-26, ER10-ER16) is lost in a group (the quest stays complete). Solo is clean (`:237-240` reads only death and
   distance; the cards play solo). The same base rule as Swamp of Sorrows' item 3, but here it costs 13 points of story. Fix: in
   the escort base, count a member whose quest is complete as present (only dead, away, or failed / dropped as lost); shared with
   the other escorts, so a core change (DECISIONS 6).
2. **Trivial.** `sp:73-88`: the select does not re-check 1886. The options come from the menu the hello sent, so only a player who
   abandons 1886 between the hello and the select can still turn Astor (and then gets nothing from him). Fix: `if
   (pPlayer->GetQuestStatus(1886) != QUEST_STATUS_INCOMPLETE) { CLOSE_GOSSIP_MENU(); return true; }` at the top of the select.
3. **Low.** `sp:216-220`: the hook says 481 and sets faction 232 first and calls `Start` after, whatever `Start` does. `Start`
   refuses in combat and while already escorting (`ScriptedEscortAI.cpp:470-480`); then Erland keeps 232 with no escort until his
   respawn (hostile to the worgs and slaves around him), and 481 is said for nothing. At 98 he is hostile to monsters, so a worg
   wandering into his range can put him in combat at rest: more reachable than Galen's case. Fix: call `Start` first, then set the
   faction and say the line only if `HasEscortState(STATE_ESCORT_ESCORTING)`.
4. **Trivial.** `sp:222`: the accept hook returns true for every quest. The core runs the `StartScript` whatever the hook returned
   (`Player.cpp:14987-15004`), and Erland gives only 435, so nothing changes today. Fix: return true only for 435.
5. **Trivial.** `sp:195-209`: the fight lines have no escort-state check, so a fight at rest (a wandering worg; an Alliance player,
   to whom 98 is hostile) makes him shout "Beware! A $n is upon us!". It may be the original's behaviour; no card reads it (ER22).
   Fix: none until the owner’s call; R1 copies it as it is.
6. **Trivial.** `sp:101`: SAY_PROGRESS 483 "We're almost there!" is declared and never said. No source says at which point. Fix:
   drop the enum value, or place it if a source turns up (ER23).
7. **Trivial.** `sp:84`: `((npc_astor_hadrenAI*)pCreature->AI())->AttackStart(pPlayer)`, a C-style downcast of whatever AI the
   creature has; `AttackStart` is virtual on `CreatureAI`, so the cast is not needed, and it is wrong if Astor ever has another AI
   (a possess, a charm). Fix: `pCreature->AI()->AttackStart(pPlayer)` with a null check.
8. **Doc.** `sp:17-28`: the header's `SDComment: Quest support: 435, 452, 1886` and the ContentData's `npc_deathstalker_faerleia`
   name a script that is not in the file; Faerleia 2058 and quest 452 run on rows on every world (`w0510:3737`, `qss:58`). Fix: drop
   452 and Faerleia from the header.
9. **Doc.** `readme:13-15`: "the core gives the creatures their `ai_name`". Erland's and Astor's `ai_name` are '' (`AggressorAI`)
   and nothing else scripts 435 or Astor's gossip, so an unloaded module leaves quests 435 and 1886 impossible. Fix: say so, and
   name R1 once it exists.

Rows defects: **2**, both fixed by one rows wip package `sp-rows` (R1; none exists on fork/1181dev, in `sql/d6` or in
`sql/wip_updates`):
- **RD1 (high): Erland's escort has no rows** (D1-D6): the accept is silent, he stands, 435 can never be completed.
- **RD2 (high): Astor's gossip and turn have no rows** (D8, D9): the default greeting, no option, faction 68 for good; 1886 cannot be
  completed by anyone who can hold it.

The ids: **6497001-6497099** (Astor's entry * 1000 + n). It is free in every file of `sql/`, `modules/` and `src/` on fork/1181dev
(`git grep -E "\b6497[0-9]{3}\b"`: no hit) and in every fork branch's `test-cases/`; it does not overlap Teldrassil's 3568001-3568099,
Thunder Bluff's 3057001-3057099, Swamp of Sorrows' 5391001-5391099 or any block another SHEET claims, and it lies far from the
Undercity and Loch Modan sheets being written now. Erland's own 1978001-1978099 was not taken: the 1978xxx range already holds an
id (1978815, `20260506204945_world.sql:205`). Within the block: the map event **6497020**, the failure script 6497010, the
conditions 6497030-6497033, the gossip menus 6497040 and 6497041, the gossip script 6497042, the EventAI events and scripts
6497001-6497009 and 6497050-6497069; the quest start script **435**. Every id stays at or below 16777215 (`generic_scripts.id`,
`gossip_scripts.id` and `condition_entry` are mediumint). One dated update in `sql/database_updates/world/` (the next free stamp
at build time, after 20261111140000), a copy in `sql/d6/silverpine_forest_as_rows.sql` and its restore file; each id deleted before
it is inserted, each statement guarded by `WHERE EXISTS (... entry 1978 AND script_name = 'npc_deathstalker_erland')` or the same
for 6497 and 'npc_astor_hadren', the shared conditions by `INSERT IGNORE`. Described here in prose; the SQL is the wip step's. The
models: `20261110190000_world.sql` (Swamp of Sorrows' Galen, an escort started by a quest accept) and Balor's rows package with its new
gossip menus (`test-cases/Balor/SHEET.md`, 8.2).

- **R1, part A: Erland** (RD1; D7 per its decision).
  1. Erland 1978 gets `ai_name` 'EventAI' (inert on a C++ world, 1.8).
  2. Quest 435 gets `StartScript` 435. Its `quest_start_scripts` 435: first, end the script on the shared 230121 ("the C++ runs")
     and if map event 6497020 already runs (a MAP_EVENT_ACTIVE 36 condition); then npc flags: remove the quest giver flag
     (MODIFY_FLAGS 4); text 481 (TALK 0, no target); faction 232 with the restore at respawn (SET_FACTION 22, `datalong2` 1);
     START_MAP_EVENT 61 6497020 (no time limit, as `LimitTime` is 0) with the failure condition "Erland dead, or the starter dead or
     beyond 100 yd while Erland is out of combat" (an OR of 230130 and an AND of 230126 with 999, conditions 6497030-6497032) and
     the failure script 6497010; walk (SET_RUN 25 0); START_WAYPOINTS 60 on his own `creature_movement_template`, 2.5 s initial
     delay.
  3. `creature_movement_template` 1978: the 27 points of `swp:44` copied as points 1-27 (so the inform key, the point less one, is
     the C++ point id), waits 2000 at 14, 5000 at 15, 16, 17, 25 and 26, 30000 at 27.
  4. The points' events (EventAI MOVEMENT_INFORM 29, waypoint motion, under MAP_EVENT_ACTIVE 6497020): key 0: 482 to the player
     (ER5). Key 13: 484 to the player, QUEST_EXPLORED 7 for 435 with `datalong3` 2 (`GroupEventHappens`, ER9). Key 14: 534 said by
     Rane (TALK with the nearest 1950 within 30 yd as the source, Erland the target; ER10). Key 15: 535. Key 16: 536. Key 24: 537.
     Key 25: 539 said by Quinn (the nearest 1951 within 30 yd; ER14). Key 26: 538, then after 30 s the quest giver flag back
     (MODIFY_FLAGS 4), END_MAP_EVENT 62 in success, DESPAWN 18 (back after his 413 s respawn with faction 98, ER16, ER17).
  5. The fight line: AGGRO 4 on 1978, no gate (the C++ has none, 8.2 item 5): one of 541 / 543 / 544 to the attacker at random
     (ER6).
  6. The assist (D3): a repeating timer event on 1978 under MAP_EVENT_ACTIVE 6497020, out of combat, every 1 s: ASSIST_UNIT 72 with
     the escort's player as target (Erland attacks the player's attacker within 40 yd; ER7). Wip checks: the map event's target as
     the step's target; the first swing within ER7's 4 s window.
  7. The failure script 6497010: FAIL_QUEST 70 for 435 (`GroupEventFailHappens`, the group as the C++), the quest giver flag back,
     he disappears (the C++ `ResetEscort` puts him home first; a despawn and respawn at the spawn give the same).
  8. Wip checks: whether the waypoint movement resumes after a fight (ER8); whether a TALK with a buddy source finds Rane and Quinn
     (else a START_SCRIPT on them).
  - Not copied: the in-combat pause of the lost check beyond condition 999, the group-wide "all lost" rule (D7), 8.2 items 1 and 3
    (the rows keep the scene in a group and have no refused start).
- **R1, part B: Astor** (RD2).
  9. Astor 6497 gets `gossip_menu_id` 6497040 (inert on a C++ world, 1.8); his `ai_name` stays '' (`AggressorAI` attacks as the C++
     does, and the faction restore needs no AI).
  10. `gossip_menu` 6497040 with npc text 623, and 6497041 with npc text 624 (the existing texts, `npct:54`).
  11. `gossip_menu_option` (6497040, 0): chat icon, broadcast 2589 "You're Astor Hadren, right?", a gossip option, `action_menu_id`
     6497041, condition 6497033 (QUESTTAKEN 9 for 1886, `value2` 1: incomplete) (AS2, AS3).
  12. `gossip_menu_option` (6497041, 0): chat icon, broadcast 2591, `action_menu_id` -1 (close the dialog), `action_script_id`
     6497042, no condition (the C++ has no re-check at the select, 8.2 item 2).
  13. `gossip_scripts` 6497042 (source Astor, target the player): SET_FACTION 22 21 with `datalong2` 3 (restored at respawn and at
     combat stop, so at his evade and his death: AS5, AS7); ATTACK_START 26 on the player (AS4).
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for Erland; the three cards turn green with the same windows and
  their R1 `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | ER1 / ER2 on "npcFlags: 2." / "Faction: 98." (rows today); ER3 / ER5 on no line; ER4 on no move; ER6 on no fight line; ER7 on no attack by Erland; ER9 on no 484 or 435 not complete (rows today: never completes); ER10-ER15 on a missing line or the wrong speaker; ER16 on no `gone`; ER17 on no `seen` or the wrong faction / flags; ER18 on a quest not failed; AS1-AS3 on the option count; AS4 on no attack or `UnitCanAttack` nil; AS5 on faction 21 staying; AS6 on no item or 1886 incomplete; AS7 on a faction other than 68; Q2 on no item |
| 2. GM-set vs played | (the characters: 4.1) played: the accept, the run to the worg and its kill, the follow, the fights, the run away, the walks, the dialogs, Vanish, the kill, the loot, the turn-in; GM-set: the hops, god mode, the reads, `.quest add 1886`, the `.go xyz` and `.gm on` FALLBACKs |
| 3. places a player cannot reach | none: the path, Rane's house and Astor's road are open ground; the hops replace a ride; 1886's giver is in the Undercity, replaced by `.quest add` (FALLBACK) |
| 4. which world | `.npc aiinfo` class of Erland or Astor (W2) in each card's Setup |
| 5. shortcut kills | none: the worgs die to Orko's and Erland's hits, Astor to Rogo's; no `.aoedamage` (no trash clear needed) |
| 6. anchored windows | `acc`, `a` (Orko's attack), `h`, `r`, `q`, `b`, `l`, `f`, `t`, `v`, `k`, each set by the act and inside its step; the rows' absent lines in clock windows, never `wait_for` |
| 7. scaled | none (the full walk and the full 413 s respawn are played) |
| 8. what the card does not see | the E and U rows (section 3); the texts as benilla shows them (marked unverified); 8.2 items 1-9 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("Script not found" lines on a rows world are the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-silverpine-forest/`, `rows:<stamp of sp-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, `.god on`, the W2 read; the quest by its own dialog (435) or one FALLBACK (1886); no clear |
| 12. the lead's faction | Orko (Horde) for 435: Horde only, the Undercity's Deathstalkers; Rogo (Horde Rogue) for 1886: Horde and Rogue only (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead of sp-astor.
   - Default: **Rogo** (Horde Rogue): 1886 is a Horde rogue quest, and his Vanish is the played way to make Astor evade (AS5).
   - Alternative: Orko with `.quest add 1886` (the command checks no class); not a player's state, and AS5 then needs the `.gm on`
     FALLBACK.
2. How sp-astor gets 1886.
   - Default: `.quest add 1886` (FALLBACK, marked): the giver Mennet Carkad is in the Undercity, the quest follows 1885, and no hook
     hangs on its accept.
   - Alternative: a hop to Mennet Carkad (28496) and `trtaccept` after `.quest add 1885` + its completion; longer, and the
     prerequisite is set by GM anyway.
3. The way away in sp-erland-lost.
   - Default: Orko runs away on foot (played) to a spot about 130 yd east of the spawn; `.go xyz` to it as the FALLBACK, recorded.
   - Alternative: `.go xyz` at acc+10 as fe-shay-lost and rr-keeshan-lost (deterministic, GM).
4. ER7's subject and the rows' assist breadth (D3).
   - Default: the worg 19112 (about 29 yd from point 2, beyond Erland's own range), attacked by Orko as Erland nears point 2; R1
     assists only the escort's player (ASSIST_UNIT on the map event's target), a difference no solo card sees, recorded in R1's
     header.
   - Alternative: no assist check (ER7 U, D3's assist half open as Redridge's KE15).
5. The lost check's shape on rows (D7).
   - Default: the map event's failure condition on the starter alone, out of combat by condition 999, as the Swamp of Sorrows and
     Redridge packages; the group case is a U row (ER20), D7 stays open with no card.
   - Alternative: a new core condition "every online group member of the starter dead or beyond N yd" (shared with Redridge and
     Swamp of Sorrows).
6. The group credit that loses the scene (8.2 item 1).
   - Default: a note; the cards play solo and never meet it. If fixed, fix it once in the escort base (it hits every escort that
     credits before its last point) with its own core card.
   - Alternative: fix only this module (credit after point 26); it changes when the group sees the quest complete.
7. 8.2 items 2-7 (the select's re-check, the refused start, the return value, the fight lines at rest, the unused 483, the cast).
   - Default: items 2, 4 and 7 fixed in `fix/sp-module` (no card reads them); items 3, 5 and 6 notes until the owner’s call (they
     may be the original's behaviour).
   - Alternative: leave all of them as they are.

## Counts

40 mechanic rows: M 27, E 5, U 8. 26 of the 27 M are read by a card; W1 has none (a log read). Q2 (E) is read too.

| Class | Rows |
|---|---|
| M (27) | W1, W2, ER1, ER2, ER3, ER4, ER5, ER6, ER7, ER8, ER9, ER10, ER11, ER12, ER13, ER14, ER15, ER16, ER17, ER18, AS1, AS2, AS3, AS4, AS5, AS6, AS7 |
| E (5) | AS10, Q1, Q2, Q3, F1 |
| U (8) | W3, ER19, ER20, ER21, ER22, ER23, AS8, AS9 |

D: 12:

| Class | Count | D |
|---|---|---|
| open | 1 | D7 |
| module wrong | 0 | |
| rows wrong | 8 | D1, D2, D3, D4, D5, D6, D8, D9 |
| accepted | 0 | |
| equal on both | 3 | D10, D11, D12 |

Module defects: 9 items: low 2 (items 1, 3), trivial 5 (items 2, 4, 5, 6, 7), doc 2 (items 8, 9). Rows defects: 2 (RD1 and RD2,
high). Rows wip: **needed** (R1, one package `sp-rows`, ids 6497001-6497099, map event 6497020, quest start script 435).

Old cards: none touch the module (section 2).

Open checks: 10 (6.1-6.10).

New cards: 3:

| Folder | Cards | Lead |
|---|---|---|
| `Escorting-Erland` | sp-erland-lost, sp-erland-escort | Orko (Horde) |
| `The-Deathstalkers` | sp-astor | Rogo (Horde Rogue) |
