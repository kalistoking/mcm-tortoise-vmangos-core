# Stonetalon Mountains (map 1, zone 406): the audit sheet

Opus 5.5, 2026-11-10 (board task SN1 step 1; SN2 = the module defect list of 8.2). Same structure as
`test-cases/Redridge-Mountains/SHEET.md`, `test-cases/Orgrimmar/SHEET.md` and `test-cases/Blasted-Lands/SHEET.md`; the closest rows
precedent is `sql/d6/orgrimmar_as_rows.sql` (a quest accept that starts a timed event on a ScriptedAI, as EventAI phases and timers).
the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards; measure the C++ first, then
make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (PZ3, Q2 ...)
are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.6.

It covers the whole module `modules/mod-zone-stonetalon-mountains`: **one** registered name (`sn:159-168`), `npc_piznik`, with two
hooks:
- `GetAI` (`sn:140-143`): `npc_piznikAI`, a `ScriptedAI` for Piznik 4276 (`sn:36-138`), the Venture Co. miner of Windshear Mine. At
  the accept of quest 1090 he turns faction 495 (hostile to monsters, friendly to players), takes the PVP unit flag, drops
  IMMUNE_TO_NPC and summons three waves of Windshear kobolds (wave 1 at once, wave 2 after 60 s, wave 3 after 120 s of time out of
  combat) that walk to his side. He never fights back during the event. After 180 s out of combat the starter (and his group at reward
  distance) gets 1090 complete and Piznik's faction comes back; his death on the way fails 1090 for the starter.
- `pQuestAcceptNPC` (`sn:145-153`): at the accept of 1090 "Gerenzo's Orders" it starts the event (`StartEvent`, `sn:77-88`).

With them, the base data those hooks lean on: Piznik's template, spawn and addon, the three summoned entries 3998 / 4001 / 4003, the
mine's own kobolds around him, the factions 35 / 495 / 22 / 26, quest 1090 and its chain (1483 -> 1093 -> 1090 -> 1092, all neutral),
and the core paths of the summons, the temporary faction and the event credit.

**Count:** 24 mechanic rows: M 14, E 3, U 7 (13 M read by a new card; W1 is a log read for the lab). **Cards: 2** new (`sn-` prefix,
none exist): sn-piznik-ore and sn-piznik-lost. No old card covers the module. **Rows today** (fork/1181dev **b0d294555**, the base
world and every dated update): Piznik has `ai_name` '' and `flags_extra` NO_AGGRO, so `ReactorAI`; quest 1090 has no `StartScript`;
nothing names 4276 or 1090 in `creature_ai_events`, `creature_movement_template`, `quest_start_scripts` or any script table. On a
rows world the accept is silent, no kobold comes, and **quest 1090 can never be completed** (an event quest, `SpecialFlags` 2: only
an event completes it). There is no `sql/d6/stonetalon*` and nothing in `sql/wip_updates`. **A rows wip package is needed** (R1,
section 8.2). **D: 10** (open 0, recorded divergence 1, rows wrong 6, accepted 1, equal on both 2, module wrong 0; D7 and D8 settled by the reviewer
2026-11-10). **Module defects (SN2): 6 items** (low
2, trivial 2, doc 2). **Rows defects: 1** (R1 high: the event has no rows).
**Lead faction (4.1):** both cards play **One**, the level 60 Human Warrior (Alliance, alone), by default. The content is **neutral**:
quest 1090 has `RequiredRaces` 0 (both factions), Piznik is faction 35 (friendly to all), the chain starts at Sputtervalve in Ratchet
(faction 69) and rewards Ratchet reputation (470). Either side can play it; One leads (DECISIONS 1, settled by the reviewer
2026-11-10).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-stonetalon-mountains/` on fork/1181dev **b0d294555** (the module's last commit **bfc12d0a1**), read by
  `git show`. This worktree is tc/sn-sheet off fork tc/cards-new-way b6ad7acd7; its copy of `src/stonetalon_mountains.cpp` is the
  same, and its loader and README differ in comments only (4 lines). 170 + 22 lines of C++, the README and the conf:
  - `sn` = `src/stonetalon_mountains.cpp` (170):
    - header `sn:17-22` (`SD%Complete: 95`, `SDComment: Quest support: 1090`); the comment `sn:30-32` ("npc_piznik (quest 1090 by
      Rockette)"); `#define QUEST_GERENOS_ORDERS 1090` `sn:34`.
    - `struct npc_piznikAI : ScriptedAI` `sn:36-138`: the phases `sn:38-44` (INIT, SECOND_WAVE, THIRD_WAVE, END); the constructor
      `sn:46-51` (`Reset`, `InEvent` false, `EventTimer` 0; `EventPhase` not set); `Reset` `sn:53-55` (empty).
      - `JustRespawned` `sn:57-61`: sets UNIT_FLAG_IMMUNE_TO_NPC, then `ScriptedAI::JustRespawned`.
      - `JustSummoned` `sn:63-67`: the summon walks to (959.93, -261.39, -5.75), point 2, `MOVE_PATHFINDING`, and takes (959.931335,
        -261.39, -5.74659, o 5.32) as its home.
      - `JustDied` `sn:69-75`: in the event, the starter (found by guid on the map) gets `FailQuest(1090)`; `InEvent` false.
      - `StartEvent` `sn:77-88`: returns if `InEvent`; else `InEvent`, phase INIT, timer 0, the starter's guid, UNIT_FLAG_PVP set,
        UNIT_FLAG_IMMUNE_TO_NPC removed, `SetFactionTemporary(495, TEMPFACTION_RESTORE_RESPAWN)`.
      - `AttackStart` `sn:89-95`: returns while `InEvent`.
      - `UpdateAI` `sn:96-132`: `if (SelectHostileTarget() || GetVictim()) DoMeleeAttackIfReady();` (`sn:98-99`), else in the event:
        INIT -> 3998 at (935.6930, -262.0789, -2.1552, o 0.5) and 4001 at (931.6735, -261.3967, -2.0203, o 6.5), both
        TEMPSUMMON_TIMED_OR_CORPSE_DESPAWN 120000 (`sn:102-107`); `EventTimer` > 60000 -> 3998, 4001 at the same spots and a second
        3998 at (930.4216, -266.4603, -1.6689) (`sn:108-114`); > 120000 -> 3998, 4001 and 4003 at the third spot (`sn:115-121`);
        > 180000 -> `GroupEventHappens(1090, m_creature)` on the starter if on the map, `InEvent` false, PVP removed,
        `RestoreFaction` (`sn:122-129`); `EventTimer += uiDiff` (`sn:130`) only on this out-of-combat branch.
      - members `sn:134-137`.
    - `GetAI_npc_piznik` `sn:140-143`; `QuestAccept_npc_piznik` `sn:145-153` (for 1090, a `dynamic_cast` to the AI, `StartEvent`;
      `return true` always); `AddSC_stonetalon_mountains` `sn:159-168` (`GetAI` and `pQuestAcceptNPC`, legacy `RegisterSelf`).
  - `ldr` = `src/mod_zone_stonetalon_mountains_loader.cpp` (22): conf `mod-zone-stonetalon-mountains.Enable`, default true
    (`ldr:15`). The lines are "[mod-zone-stonetalon-mountains] disabled by mod-zone-stonetalon-mountains.Enable -- no script
    registered" (`ldr:17`) or "[mod-zone-stonetalon-mountains] Stonetalon Mountains's scripts registered from the module" (`ldr:21`);
    `AddSC_stonetalon_mountains` at `ldr:20`.
  - `conf` = `conf/mod-zone-stonetalon-mountains.conf.dist` (12, `Enable = 1` at `conf:12`); `readme` = `README.md` (17;
    `readme:13-15`: unloaded, "the core gives the creatures their `ai_name`").
- **Core** (fork/1181dev b0d294555):
  - AI choice: `CreatureAISelector.cpp:44-46` (the script's `GetAI` first), `:81-99` (the permit loop), `:102` (`NullCreatureAI`);
    `AggressorAI.cpp:25-32` (NO_AGGRO and not neutral to all -> no); `ReactorAI.cpp:26-32` (NO_AGGRO -> REACTIVE); `Unit.cpp:5091-5102`
    and `DBCStructure.h:370-376` (faction 35 has a friendly mask, so it is not neutral to all); `CreatureEventAI.cpp:65-70` (EventAI by
    `ai_name`).
  - The accept: `Player.cpp:14987-15004` (the C++ hook `:14993`, then the quest's `StartScript` whatever the hook returned
    `:15001-15003`); `ScriptMgr.cpp:4785-4810` (`OnQuestAccept`).
  - The credit and the fail: `Player.cpp:15952-15974` (`AreaExploredOrEventHappens`), `:15977-15992` (`GroupEventHappens`: grouped,
    members at reward distance and not ghosts; solo, no distance check), `:15994-16009` (`GroupEventFailHappens`: every incomplete
    member, any distance), `:15398` (`FailQuest`, no status check); `QuestDef.h:151` (QUEST_FLAGS_STAY_ALIVE 1, "Not used currently"),
    `:152` (PARTY_ACCEPT 2), `:168` (EXPLORATION_OR_EVENT 2).
  - The summons: `Object.cpp:2206-2254` (`SummonCreature`, the summoner AI's `JustSummoned` at `:2254`); `Object.h:88`
    (TEMPSUMMON_TIMED_OR_CORPSE_DESPAWN 2); `TemporarySummon.cpp:101-123` (unsummoned on death; the timer counts only out of combat
    and starts again in full in combat).
  - The fight: `Unit.cpp:8182-8252` (`SelectHostileTarget`: a threat target -> `AI()->AttackStart`, true; none and in combat ->
    evade); `ScriptedAI.cpp:27-45` (`MoveInLineOfSight`), `:47-63` (`AttackStart`), `:77-86` (`UpdateAI`), `:88-106`
    (`EnterEvadeMode`: auras, threat, combat stop, the addon again, home, `Reset`), `:108-112` (`JustRespawned`).
  - The faction: `Creature.cpp:3406-3410` (`SetFactionTemporary`), `:3412-3422` (`ClearTemporaryFaction`), `:2215` (the restore at
    respawn); `Unit.cpp:5565-5574` (`RestoreFaction`: the template faction, no unit flag touched); `Creature.h:53` (NO_AGGRO 0x2),
    `:72` (CAN_ASSIST 0x100000), `:531` (TEMPFACTION_RESTORE_RESPAWN 1); `UnitDefines.h:413` (UNIT_FLAG_IMMUNE_TO_NPC 0x200), `:414`
    (UNIT_FLAG_PVP 0x1000); `ScriptMgr.h:2458` (FACTION_ESCORT_N_FRIEND_ACTIVE 495); `SharedDefines.h:631` (EMOTE_STATE_WORK 173).
  - Rows tools (`ScriptMgr.h`): MODIFY_FLAGS 4 `:97-100` (options `:874-878`: 0 toggle, 1 set, 2 remove); QUEST_EXPLORED 7 `:110-114`
    and `:1343-1348` (`datalong3` 2 = `GroupEventHappens`; `ScriptCommands.cpp:449-452`); TEMP_SUMMON_CREATURE 10 `:122-131`
    (`ScriptCommands.cpp:689-779`; `dataint2` a generic script with the summon as source `:775-776`); SET_FACTION 22 `:176-178`;
    TERMINATE_CONDITION 32 `:203`; SET_HOME_POSITION 34 `:208`; SET_MELEE_ATTACK 42 `:233`; SET_COMBAT_MOVEMENT 43 `:235`; SET_PHASE
    44 `:237`; FAIL_QUEST 70 `:340` (`ScriptCommands.cpp:3058-3064`: `GroupEventFailHappens`); REMEMBER_UNIT 107 `:467`
    (TARGET_T_REMEMBERED_UNIT 31 `:2359`); SET_OBJECT_DATA 114 `:507-512` (four int32 per object, not saved, 0 at creation; 0 set, 1
    add); SET_EVENT_TIMER 115 `:513-525`. `Conditions.h:316-321` (CONDITION_OBJECT_DATA 71: equal, >=, <=), `:273-276`
    (SCRIPT_LOADED 62); the shared condition 230121 = (62, flags 3), "the C++ runs" (`database_updates/world/20261101141500_world.sql:81`).
  - EventAI (`CreatureEventAI.h:39-77`, the event types; `CreatureEventAI.cpp`): TIMER_OOC 1 fires only out of combat and not
    evading (`:204-212`); the timers count down whatever the combat and an expired out-of-combat one waits for the first moment out of
    combat (`:1734-1773`); `Reset` puts the out-of-combat timers back to their initial values (`:1110-1140`); DEATH 6, EVADE 7,
    SPAWNED 11, QUEST_ACCEPT 19 (checked at load, `CreatureEventAIMgr.cpp:340`, but fired by nothing in `CreatureEventAI.cpp`, so a
    quest accept goes by `StartScript`).
  - GM commands in `Commands.cpp`: `.aoedamage` `:2954-2985` (damage to every valid AoE target within the range), `.npc info`
    `:3409-3442` ("Faction: %u." and "npcFlags: %u." `:3433`; "Unit Flags: %u." `:3440`), `.quest add` `:4110`, `.respawn` `:4979`,
    `.npc aiinfo` `:10715` (the AI class by `typeid`, and "Despawn Type" for a summon).
- **Rows and world** (all in `sql/`, fork/1181dev):
  - `w0510` = `database_updates/world/20260510092659_world.sql` (`creature_template` replaced whole):
    - Piznik 4276 (`w0510:5588`; base `creature_template.sql:117`, 484 hp): 'Piznik' 'Venture Co.', level 20, 532 hp, armor 852,
      faction 35, `npc_flags` 2 (quest giver), rank 0, damage 26.4-34.1, `unit_flags` 512 (IMMUNE_TO_NPC), type 7, `speed_walk` 1,
      `ai_name` '', `equipment_id` 4276, `flags_extra` 1048578 (0x100000 CAN_ASSIST, 0x2 NO_AGGRO), `script_name` 'npc_piznik'.
    - The summons: Windshear Vermin 3998 (`w0510:5358`, 20-21, 631 hp, faction 22, `ai_name` '', damage 61.9-72.6), Windshear Tunnel
      Rat 4001 (`w0510:5360`, 19-20, 575 hp, faction 22, `ai_name` '', `spell_list_id` 40010), Windshear Geomancer 4003
      (`w0510:5362`, 20-21, 524 hp, faction 26, 'EventAI', `spell_list_id` 40030).
    - The mine's own: Windshear Digger 3999 (`w0510:5359`, 21-22, 682 hp, faction 26, 'EventAI'), Windshear Overlord 4004
      (`w0510:5363`, 21-22, 682 hp, faction 26, 'EventAI', `spell_list_id` 40040).
  - `cre` = `base/tw_world_creature.sql:57`: Piznik guid 30013, map 1, (962.967, -263.785, -5.31819), o 5.32325, respawn 300 s, no
    wander. Within 45 yd of him (all respawn 300 s): Diggers 29629 at 8.3 yd, 29631 at 18.4, 29615 at 22.4, 29596 at 25.3, 29634 at
    27.1, 29630 at 38.0, 29600 at 38.5 (z 21.8, the level above), 29612 at 40.0 (z 17.9), 29619 at 41.1; Overlords 29647 at 35.2 and
    29660 at 42.5 (wander 5).
  - `base/tw_world_creature_addon.sql:45`: 30013 `emote_state` 173 (EMOTE_STATE_WORK), sheath 1. `base/tw_world_creature_equip_template.sql:41`:
    4276 = 1910 / 13610.
  - The geometry: the summons appear 27.3, 31.3 and 32.6 yd west of Piznik and walk to (959.93, -261.39), 3.9 yd from him.
  - `qt` = `base/tw_world_quest_template.sql:167`, replaced by `w0507` = `database_updates/world/20260507165648_world.sql:2036`
    (texts again in `database_updates/world/20260511154529_world.sql:5197`): 1090 "Gerenzo's Orders", method 2, zone 406, min level
    17, level 22, `RequiredRaces` 0 (both factions), `QuestFlags` 3 (STAY_ALIVE, unused, and PARTY_ACCEPT), `SpecialFlags` 2 (event),
    `PrevQuestId` 0, `LimitTime` 0, `NextQuestInChain` 1092, `StartScript` 0, `CompleteScript` 0; objectives "Get the mysterious ore
    from Piznik after he finishes mining it."; end text "Keep Piznik safe while he mines the mysterious ore"; 2200 XP, reputation
    470 +150.
  - Givers: `w0507b` = `database_updates/world/20260507184157_world.sql`: Piznik gives 1090 (`w0507b:7630`, base
    `creature_questrelation.sql:39`) and ends it (`w0507b:1467`, base `creature_involvedrelation.sql:39`). The chain, all
    `RequiredRaces` 0: 1483 "Ziz Fizziks" (Sputtervalve 3442, Ratchet, faction 69, `w0507b:7375` -> Ziz Fizziks 4201, faction 35,
    guid 29252 at 878.3 365.2, `:1449`), 1093 (Ziz to Ziz, after 1483), 1092 "Gerenzo's Orders" (Piznik `w0507b:7631` -> Ziz
    `:1445`, after 1090), 1094 (Ziz -> Sputtervalve). 1091 "Kaela's Update" (4077 -> 4080, `RequiredRaces` 589) is not part of it.
  - `fac` = `base/tw_world_faction_template.sql:51`: 35 = faction 31 (no reputation), our 0, friendly 1, hostile 0; 495 = faction
    40, our 1, friendly 1, hostile 8 (players' friend, monsters' enemy); 22 and 26 = our 8, hostile 1 (monsters, hostile to players).
    So the kobolds are hostile to Piznik only while he is 495.
  - Nothing names 4276 or 1090 in `creature_ai_events`, `creature_ai_scripts`, `creature_movement_template`, `quest_start_scripts`,
    `quest_end_scripts`, `script_waypoint`, `generic_scripts`, `event_scripts`, `gossip_scripts`, `conditions`, `sql/d6` or
    `sql/wip_updates` (the other hits for the numbers are creature 1090's own rows, skills and coordinates).
  - Free ids: no 7-digit `4276xxx` in fork/1181dev `sql/`, `modules/` or `src/` (`git grep`); the block 4276001-4276099 (entry *
    1000 + n, the Orgrimmar convention) is below 16777215.

## 1. Inventory

### 1.1 Units, texts, spells, quests (map 1)

| Entry | Name | Facts | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 4276 | Piznik | 20, 532 hp, faction 35, quest giver, NO_AGGRO, IMMUNE_TO_NPC (`w0510:5588`) | 30013 (`cre:57`, respawn 300 s), works (emote 173) | `npc_piznikAI` (`sn:36-143`) | `ReactorAI` today (NO_AGGRO, `ReactorAI.cpp:26-32`); `CreatureEventAI` after R1 |
| 3998 | Windshear Vermin | 20-21, 631 hp, faction 22 (`w0510:5358`) | summoned: 1 + 2 + 1 | `AggressorAI` | the same |
| 4001 | Windshear Tunnel Rat | 19-20, 575 hp, faction 22, spell list 40010 (`w0510:5360`) | summoned: 1 + 1 + 1 | `AggressorAI` | the same |
| 4003 | Windshear Geomancer | 20-21, 524 hp, faction 26, spell list 40030 (`w0510:5362`) | summoned: wave 3 | `CreatureEventAI` | the same |
| 3999, 4004 | Windshear Digger, Overlord | the mine's own, faction 26 (`w0510:5359`, `:5363`) | 9 Diggers, 2 Overlords within 45 yd (`cre:57`) | `CreatureEventAI` | the same |
| 1090 (quest) | Gerenzo's Orders | both factions, event quest, party accept (`w0507:2036`) | | started by the hook, completed after 180 s | taken, never completed |

No text, spell, gameobject, areatrigger or other creature of the zone is named by the module.

### 1.2 The way in and the way

- **The hop:** `.go creature 30013` puts One on Piznik in Windshear Mine (no `game_tele` row is needed). The mine has levels: two
  Diggers stand 17-22 yd above him. A Digger stands 8.3 yd from him and four more within 28 yd: at faction 495 Piznik is their enemy
  (they are faction 26), so they would join the event uninvited. One `.aoedamage 5000 40` at Piznik's side clears them before the
  accept (the Setup's trash clear). Piznik is friendly to One and is no AoE target (premise: his health stays full, lab point 2).
- The quest is taken the player's way: One talks to Piznik and accepts 1090 (no prerequisite, `PrevQuestId` 0). Its absence before the
  run is the harness's `quests_absent = [1090]`.
- **The fight:** each wave appears 27-33 yd west of Piznik and walks to his side. The kobolds are grey to One (levels 19-21); whether
  they turn on One or on Piznik first is lab point 3. One meets each wave on its way and kills it (a player's defence).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); a "Script not found" line for `npc_piznik` | the world log at start: a log read for the lab (6.9) | M | n/a | none (the run starts after the world's start) |
| W2 | Piznik's AI | class `npc_piznikAI` (`sn:140-143`, `CreatureAISelector.cpp:44-46`) | class `ReactorAI` today (`ai_name` '', NO_AGGRO, the permit loop `:81-99`); `CreatureEventAI` after R1 | `.npc aiinfo` on Piznik in Setup, reply waited for: `npc_piznikAI` on i2 / w2, `ReactorAI` or `CreatureEventAI` on i3 / w1 | M | n/a (the proof) | both |
| W3 | the module unloaded while running | a Piznik already spawned keeps the C++ AI (an event under way runs on); the accept hook goes at once | the rows from the next accept and respawn | none: `module unload` is a console command | U | D10 | none |

### 1.4 The event, "PZ"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PZ1 | at the accept of 1090 he takes faction 495 until his respawn | `sn:87`, `Creature.cpp:3406-3410`, `:2215` | **none** (no hook, `StartScript` 0; R1): 35 stays | sn-piznik-ore: `.npc info` once wave 1 is dead (step Faction): "Faction: 495." | M | D1 | sn-piznik-ore |
| PZ2 | at the accept he takes UNIT_FLAG_PVP and drops UNIT_FLAG_IMMUNE_TO_NPC | `sn:85-86` | none: "Unit Flags" keeps 0x200, no 0x1000 | the same `.npc info`: the "Unit Flags" value has bit 0x1000 and not bit 0x200 | M | D1 | sn-piznik-ore |
| PZ3 | wave 1 at once: Vermin 3998 and Tunnel Rat 4001, 27-31 yd west, 120 s summons | `sn:102-107` (the first out-of-combat update) | none (R1) | wire `seen 3998` and `seen 4001` within 3 s of acc | M | D1 | both |
| PZ4 | each summon walks (pathfinding) to (959.93, -261.39), 3.9 yd from him, makes it its home and fights there | `sn:63-67`, `Object.cpp:2254` | none (R1) | sn-piznik-lost (One does not meet them): wire `move 3998 <mode> to 959.9 -261.4` and the same for 4001 (the end point, a tenth either way) within 5 s of acc, then `attack start by 3998 on 4276` and `by 4001 on 4276` within 30 s of acc | M | D2 | sn-piznik-lost |
| PZ5 | during the event he never fights back (his `AttackStart` returns) | `sn:89-95`, `sn:98-99` (`DoMeleeAttackIfReady` with no victim) | today `ReactorAI` fights back when hit (nothing hits him); R1: melee and combat movement off | forbid wire `attack start by 4276` from acc to the step's end (both cards; judged in sn-piznik-lost, where he is hit) | M | D3 | sn-piznik-lost |
| PZ6 | the event's clock counts only time out of combat: any threat on Piznik stops it | `sn:98-100`, `sn:130`, `Unit.cpp:8182-8252` | R1: a 1 s out-of-combat counter (D8) | none: the pause shows only as late waves; the windows allow up to 45 s of it per stage (lab point 1) | U | D8 | none |
| PZ7 | wave 2 after more than 60 s: two Vermin and a Tunnel Rat | `sn:108-114` | none (R1) | sn-piznik-ore: no new `seen 3998` / `seen 4001` from wave 1's end to acc+59; then `seen 3998` in acc+59..acc+104 (a wire wait, mark w2); three new summons (3998 x2, 4001) within 3 s of the first | M | D2 | sn-piznik-ore |
| PZ8 | wave 3 after more than 120 s: a Vermin, a Tunnel Rat and a Geomancer 4003 | `sn:115-121` | none (R1) | `seen 4003` in w2+57..w2+102 (a wire wait, mark w3); 3998 and 4001 within 3 s of the first; no 4003 and no new 3998 before w2+57 | M | D2 | sn-piznik-ore |
| PZ9 | after more than 180 s: 1090 complete for the starter (and his group at reward distance) | `sn:122-125`, `Player.cpp:15977-15992` | **never**: nothing completes an event quest (R1) | the quest log's 1090 open at w3+56, then complete (`GetQuestLogTitle` isComplete 1) within w3+105, mark c | M | D4 | sn-piznik-ore |
| PZ10 | at the credit: faction 35 back, PVP off; IMMUNE_TO_NPC stays off until the respawn | `sn:126-128`, `Unit.cpp:5565-5574` (SN2 item 5) | none (R1) | `.npc info` at c+2: "Faction: 35."; "Unit Flags" has neither 0x1000 nor 0x200 | M | D5 | sn-piznik-ore |
| PZ11 | his death in the event fails 1090 for the starter (not his group) | `sn:69-75`, `Player.cpp:15398` | none (R1; D7) | sn-piznik-lost: wire `hp- 4276 0/532` within acc+60, mark d; the quest log's 1090 failed (isComplete -1) in d..d+3 | M | D6 | sn-piznik-lost |
| PZ12 | his respawn (300 s) brings faction 35, IMMUNE_TO_NPC and the quest giver back; PVP, set at the accept, stays on (his death does not remove it, the respawn does not reload the template's unit flags; SN2 item 7) | `cre:57` (300), `sn:57-61`, `sn:69-75`, `Creature.cpp:2215`, `Creature.cpp:2202-2235` | the same once R1 restores at respawn; today he never dies | sn-piznik-lost: Piznik alive at full health in d+290..d+330 (Lua on the target), mark r; `.npc info`: "Faction: 35.", "npcFlags: 2.", "Unit Flags" has 0x200 and 0x1000 (4608 on all four worlds, 2026-11-10) | M | = | sn-piznik-lost |
| PZ13 | a second accept in the event starts nothing (he stays a quest giver; `StartEvent` returns) | `sn:79-80` (SN2 item 4) | R1: the start script ends while the event runs | none: needs a second player | U | = | none |
| PZ14 | the group: the credit to members at reward distance, the fail to the starter only | `sn:72-73`, `sn:124-125`, `Player.cpp:15977-16009` (SN2 item 3) | R1: credit as the C++; the fail reaches the whole group (D7) | none: One plays alone | U | D7 | none |
| PZ15 | a summon out of combat for 120 s goes (the timer starts again in each fight) | `sn:104-119` (120000), `TemporarySummon.cpp:101-123` | none today (R1: the same summon type) | sn-piznik-lost: after d the kobolds lose their target; wire `gone 3998` and `gone 4001` in d+100..d+200 | M | D2 | sn-piznik-lost |
| PZ16 | kobolds alive at the credit stay (faction 35 is no longer their enemy) until killed or timed out | `sn:122-129` | R1 the same | none: in sn-piznik-ore One kills every wave | U | = | none |
| PZ17 | the starter off the map at the credit gets nothing; the event ends anyway | `sn:124-126` | R1: the remembered unit missing, the step skipped | none: leaving map 1 is a hearth or a portal | U | = | none |
| PZ18 | an accept while Piznik is in combat: faction and flags at once, wave 1 when the fight ends | `sn:77-88`, `sn:98-107` | R1: wave 1 at the accept (D8) | none: the Setup's clear keeps the accept out of combat | U | D8 | none |

### 1.5 The quest, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | Piznik offers 1090 to both factions from level 17, no prerequisite | `w0507:2036`, `w0507b:7630` | the same | none judged: the accept is the act of PZ1 | E | = | none |
| Q2 | Piznik ends 1090 and offers 1092 next | `w0507b:1467`, `:7631` | the same | none judged: sn-piznik-ore turns it in as its Cleanup | E | = | none |
| Q3 | 1090 is an event quest (`SpecialFlags` 2) with party accept (`QuestFlags` 2; flag 1 STAY_ALIVE is unused by the core) | `w0507:2036`, `QuestDef.h:151-152`, `:168` | the same | none: base data; PZ9 shows the event completing it | E | = | none |

### 1.6 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the accept | faction 495, PVP on, IMMUNE_TO_NPC off, wave 1 | nothing | **rows wrong** (R1) | PZ1-PZ3 |
| D2 | the waves | 3998 + 4001 at once, 3998 x2 + 4001 after 60 s, 3998 + 4001 + 4003 after 120 s, each walking to his side, 120 s summons | none | **rows wrong** (R1) | PZ4, PZ7, PZ8, PZ15 |
| D3 | he does not fight back in the event | `AttackStart` returns | `ReactorAI` fights back when hit (no one hits him today) | **rows wrong** (R1) | PZ5 |
| D4 | the credit | after 180 s out of combat, 1090 complete for the group at reward distance | none: 1090 can never be completed | **rows wrong** (R1) | PZ9 |
| D5 | the end of the event | faction 35, PVP off, IMMUNE_TO_NPC left off | none | **rows wrong** (R1) | PZ10 |
| D6 | the fail | his death fails 1090 | none | **rows wrong** (R1) | PZ11 |
| D7 | the fail's reach | the starter only (`FailQuest`) | FAIL_QUEST 70 fails every incomplete group member (`GroupEventFailHappens`) | **recorded divergence**, settled by the reviewer 2026-11-10: no script command fails one player of a group, so the rows fail the whole group (DECISIONS 2) | PZ14 |
| D8 | the clock's shape | per update, only on the branch where `SelectHostileTarget` and `GetVictim` are false; wave 1 waits for that branch | a 1 s out-of-combat timer adding to a counter (up to 1 s late per fight); EventAI may enter combat on sight where the C++ `AttackStart` refuses; wave 1 at the accept | **accepted**, settled by the reviewer 2026-11-10 (DECISIONS 3) | PZ6, PZ18 |
| D9 | the rows on a C++ world | the module's AI and hook | the EventAI rows inert; R1's `StartScript` gated off (1.7) | **equal on both** by design | 1.7 |
| D10 | the module unloaded at run time | an event under way keeps the C++ AI | the rows from the next accept / respawn | **equal on both** by design | W3 |

### 1.7 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 4276 ('' today, 'EventAI' after R1) | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); `.npc aiinfo` prints the class |
| R1's `creature_ai_events` / `creature_ai_scripts` for 4276 and the summons' generic script | no | no `CreatureEventAI` is made for Piznik; the generic script is only started by R1's own summon steps |
| R1's `quest_template.StartScript` 1090 and its `quest_start_scripts` | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` whatever the hook returned (`Player.cpp:14987-15004`); ungated, a second faction change and a second wave 1 would come. R1's first step ends the script on the shared condition 230121 (SCRIPT_LOADED, "the C++ runs"), as `quest_start_scripts` 2460 in `sql/d6/orgrimmar_as_rows.sql` |

Verdict: nothing doubles once R1 carries the gate.

## 2. Existing cards (read)

None touches the module. Searched `test-cases/` (this worktree) and trt `Claude outputs/karty/test/*.toml` for Piznik, Gerenzo,
Windshear, Stonetalon and the ids 4276, 30013, 1090, 3998, 4001, 4003 and zone 406: no hit names the zone. The only hits are other
things (quest 4003 of Blackrock Depths in brd-emperor, `timeout = 1090` in brd-hurley).

Nothing to rewrite or retire.

## 3. Gap classes (every E and U line)

- **E** (3): Q1 (the offer, base data), Q2 (the turn-in, base; done as a Cleanup, not judged), Q3 (the quest's flags, base data).
- **U** (7):
  - W3: `module unload` is a console command.
  - PZ6: the clock's pause shows only as a late wave; the windows allow it, the lab records it (D8 accepted).
  - PZ13: a second accept needs a second player.
  - PZ14: One plays alone (D7, a recorded divergence).
  - PZ16: sn-piznik-ore kills every wave, so none is left at the credit.
  - PZ17: leaving the map at the credit needs a hearth or portal at a set second; read from the code.
  - PZ18: the Setup's clear keeps the accept out of combat.
- **M without a card** (1): W1, a log read for the lab (6.9).

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Warrior, Alliance (4.1).
- `.god on` in each Setup (god mode is on in every card).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature 30013`, `.aoedamage 5000 40` (the trash clear),
  `.npc aiinfo`, `.npc info`, `.gps`. The accept, the defence, the walk away, the wait and the turn-in are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac:51`) | For One (Alliance) |
|---|---|---|---|
| Piznik 4276 (30013) | the subject, quest giver and ender | 35, then 495 in the event | friendly in both; gives 1090 to any race |
| Windshear Vermin 3998, Tunnel Rat 4001 | the waves | 22 | hostile, grey (19-21) |
| Windshear Geomancer 4003 | wave 3 | 26 | hostile, grey |
| Windshear Digger 3999, Overlord 4004 | the mine's own, cleared in Setup | 26 | hostile, grey |

Lead faction: **One** (Alliance) for both cards by default. The content belongs to no side: 1090 has `RequiredRaces` 0, Piznik is
faction 35 (friendly to all), the chain comes from Sputtervalve in Ratchet (faction 69) and pays Ratchet reputation (470); the kobolds
are enemies of both sides. A Horde lead (Orko alone) would play the same steps with the same expectations. One is taken as the
default lead; whether neutral content wants One, Orko or both is DECISIONS 1.

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| sn-piznik-ore | `Gerenzos-Orders` | One | i2 / w2 | i3 / w1 | Setup; Accept; Faction; Wave 2; Wave 3; Ore; Cleanup | W2, PZ1-PZ3, PZ7-PZ10 (PZ5 as a forbid) | about 5.5 min |
| sn-piznik-lost | `Gerenzos-Orders` | One | i2 / w2 | i3 / w1 | Setup; Lost; Gone; Back; Cleanup | W2, PZ3-PZ5, PZ11, PZ15, PZ12 | about 6.5 min |

How each card tells the modes apart: W2 in Setup, `.npc aiinfo` with Piznik selected, the class asserted as a premise and recorded
against the run's world. Nothing else switches on the mode; the expected results differ only where a D says so.

Expected:
- sn-piznik-ore: green on C++. **Red on rows** today at Accept (PZ3 no summon) and Faction (PZ1 "Faction: 35.", PZ2 the flags);
  the wire wait for wave 2 then ends the run and the later steps are "nelze posoudit", not further reds. Green on rows after R1.
- sn-piznik-lost: green on C++. **Red on rows** today at Lost (PZ3, PZ4); the wire wait for the kobolds' attack ends the run, and
  Gone and Back are "nelze posoudit". Green after R1.

**Split across worlds:** yes. Each card is one file run on the C++ world and on the rows world; map 1 is per world, so the two runs
share nothing. **Within one world:** the two cards use the same Piznik, so they run one after the other: sn-piznik-ore first (he
lives), then sn-piznik-lost (he dies and respawns). **No cut into sub-cards:** the waves hang on one clock from one accept; the fail
is cut out into its own card.

**Built** (generator `sn_cards.py`): both cards, `--check` clean; reviewed by Opus 2026-11-10 (`REVIEW-cards.md`: both NO-GO as built, GO for the first runs after the fixes). Deviations from the plan, after the review: sn-piznik-ore defends wave 1 from the accept and reads PZ1 / PZ2 after it (step Faction, no step Wave 1); sn-piznik-lost judges PZ1 / PZ2 nowhere (sn-piznik-ore does) and folds the accept into Lost; One stays by Piznik until both kobolds fight him, then walks 19 yd west along their corridor to 944 -262 (the mine is a dead-end tunnel; there is no spot 25 yd off their line on his level). The defence is the runner's melee hold with the waves' kobolds picked by name; the kills are counted from the client's "X dies." lines. PZ4 is judged by the move's end point, not by a `stop at`.

### 5.1 Card spec

Build them with a generator `test-cases/Stonetalon-Mountains/sn_cards.py` that copies the helpers of
`test-cases/Redridge-Mountains/rr_cards.py` and `test-cases/Orgrimmar/` as they stand (the `.npc aiinfo` read waited for, the quest
accept `trtaccept`, the quest log read, the `.npc info` reads, the `.gps` barrier, the marks and the clock `until`s, the wire waits).

Each card's `[card]`:
- `dungeon = "Stonetalon Mountains"`, `family = "sn"`, `suites = ["Stonetalon Mountains"]`, `covers =
  ["modules/mod-zone-stonetalon-mountains/"]`;
- `depends` = `core:modules/mod-zone-stonetalon-mountains/`, the rows update `rows:20261110180000` (the dated update of sn-rows), and `trt:crates/trt/`;
- `[setup] quests_absent = [1090]`;
- a header comment naming the C++ run (i2 / w2), the rows run (i3 / w1), the world proof (W2) and the lead (One by default for
  neutral content: the quest's races 0, Piznik's faction 35);
- `trash = "clear"` with the reason: one `.aoedamage` at Piznik's side so the mine's kobolds do not join the event; the waves are the
  subject and stay.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, `.go creature 30013`, wait 8 s; `.aoedamage 5000
  40` (the trash clear: the Diggers and Overlords within 40 yd, sources list); `.gps` premise: One within 15 yd of (962.97, -263.79)
  and |dz| < 3 (the mine has a level above); `TargetByName('Piznik')` (a frame late, then re-read); premises: he is alive, within 10
  yd, at full health (532, the clear did not hit him), not in combat; `.npc info`: "npcFlags: 2." and "Faction: 35." (premise);
  `.npc aiinfo`, the class as the W2 premise; `ClearTarget()`; `.gm off`. `forbid_err` from Setup.
- **Played where a player can**: the accept by the quest dialog, the defence by the runner's melee hold with the waves' kobolds
  picked by name (`TargetByName`) and `AttackTarget()` in reach, the walk away by trt walk, the turn-in by Piznik's dialog.
- **Every window hangs on a mark set by the act and ends inside its step.**
- Bit reads of "Unit Flags" in Lua 5.0 by `math.mod(math.floor(v / bit), 2)` (no `bit` library in the 1.12 client).

Per card (played by One, 4.1):
- **sn-piznik-ore** (Piznik 30013). Lead faction: One (Alliance) by default; 1090 is open to both factions (`RequiredRaces` 0) and
  Piznik is faction 35, so the seat is right for either side (DECISIONS 1, settled by the reviewer 2026-11-10).
  - Setup: as above.
  - Accept: One opens Piznik's dialog (target, interact) and accepts 1090 (`trtaccept`), mark acc. Checks: wire `seen 3998` and `seen
    4001` within 3 s of acc (PZ3). One meets the two kobolds at once (wave 1 reaches Piznik 6-8 s after the accept) and kills them
    (premises: `hp- 3998 0/`, `hp- 4001 0/`, a kobold met). Forbid wire `attack start by 4276` in every event step (PZ5); premises in
    every event step: no `hp- 4276 0/` (Piznik lives) and no `attack start by 3999 / 4004 on 4276` (no mine kobold on him).
  - Faction: `.gm on`, `.npc info` with him selected once wave 1 is dead: "Faction: 495." (PZ1) and the "Unit Flags" bits 0x1000 on,
    0x200 off (PZ2); `.gm off`. Forbid new `seen 3998` / `seen 4001` to acc+50 (PZ7's lower bound).
  - Wave 2: `seen 3998` in acc+59..acc+104 (a wire wait), mark w2 (lab point 1); three new summons (3998 x2, 4001) within 3 s of
    the first (PZ7, D2); One kills them as in Accept. Forbid `seen 4003` in the step.
  - Wave 3: `seen 4003` in w2+57..w2+102 (a wire wait), mark w3; 3998 and 4001 within 3 s of the first (PZ8, D2); One kills the three.
  - Ore: the quest log's 1090 open at w3+56, complete within w3+105, mark c (PZ9, D4); `.gm on`, `.npc info` at c+2:
    "Faction: 35."; "Unit Flags" bits 0x1000 off and 0x200 off (PZ10, D5); `.gm off`.
  - Cleanup (not judged): the Setup's hop back to Piznik (a straight walk east from the west end runs onto the corridor's rock spur,
    w2 2026-11-10), then One turns 1090 in (dialog), Q2; 1092 is not taken.
- **sn-piznik-lost** (Piznik 30013). Lead faction: One (Alliance), the same reason.
  - Setup: as sn-piznik-ore's.
  - Lost: the accept as in sn-piznik-ore, mark acc; wire `seen 3998` / `seen 4001` within 3 s (PZ3). One stays by Piznik (the
    kobolds take him at 18 yd, before they come within One's 5 yd) until wire `attack start by 3998 on 4276` and `by 4001 on 4276`,
    then walks west along their corridor in three legs, (954, -263), (950.4, -259.5), (944.8, -257.8) (a straight walk to the end
    slides along a rock spur south of the corridor and ends blocked; premise: each leg's `reached`) and does not fight. Checks: the summons' move
    to (959.9, -261.4) within 5 s of acc and both attacks on 4276 within 30 s of acc (PZ4, D2); no `attack start by 4276` in acc..d
    (PZ5, D3); premises: no kobold of wave 1 on One, no mine kobold on Piznik, wire `hp- 4276 0/532` within acc+60 (a wire wait, mark
    d; lab point 6); the quest log's 1090 failed (isComplete -1) right after d (PZ11, D6). PZ1 / PZ2 are judged in sn-piznik-ore:
    no GM read may come between the accept and the walk away.
  - Gone: wire `gone 3998` and `gone 4001` in d+100..d+200 (PZ15: the kobolds lose their target at d and time out 120 s later; One
    stays away and does not hit them).
  - Back: One waits at the spot. Piznik alive at full health (`UnitIsDead` false, health 532) in d+290..d+330, polled with him as the
    target, mark r (PZ12; wire `seen 4276` if the respawn shows as one, lab point 6); `.gm on`, `.npc info` at r+2: "Faction: 35.",
    "npcFlags: 2.", "Unit Flags" bits 0x200 on and 0x1000 on (PZ12, SN2 item 7); `.gm off`.
  - Cleanup (not judged): One abandons the failed 1090.

## 6. Open checks (the lab, read-only)

Nine points (eight SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2, 3, 4 and 9 decide whether a world can run the cards.

1. The templates as each world has them (W2, 1.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `health_min`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `rank`, `speed_walk`, `speed_run`, `ai_name`, `movement_type`, `equipment_id`, `spell_list_id`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (4276, 3998, 4001, 4003, 3999, 4004);
   ```
   Expected: as `w0510` (sources list): 4276 faction 35, `npc_flags` 2, `unit_flags` 512, `ai_name` '', `flags_extra` 1048578,
   `script_name` 'npc_piznik'; 3998 / 4001 faction 22, `ai_name` ''; 4003 / 3999 / 4004 faction 26, 'EventAI'.
2. The spawn, the addon and the equipment (1.2, PZ12):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` = 4276;
   SELECT * FROM `creature_addon` WHERE `guid` = 30013;
   SELECT * FROM `creature_equip_template` WHERE `entry` = 4276;
   ```
   Expected: 30013 on map 1 at 962.967 -263.785 -5.31819, respawn 300, wander 0; addon emote 173, sheath 1; 1910 / 13610.
3. Nothing else scripts or moves him (D1-D6, 1.7):
   ```sql
   SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` = 4276;
   SELECT COUNT(*) FROM `creature_movement` WHERE `id` = 30013;
   SELECT `id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` = 4276;
   SELECT `id`, `command` FROM `quest_start_scripts` WHERE `id` = 1090;
   SELECT `id`, `command` FROM `quest_end_scripts` WHERE `id` = 1090;
   SELECT `condition_entry`, `type`, `value1`, `value2`, `flags` FROM `conditions` WHERE `condition_entry` IN (230121, 230000);
   ```
   Expected: 0, 0, none, none, none; 230121 = (62, flags 3) and 230000 = (62, flags 1) where the shared packages are applied (R1
   reuses 230121), else none.
4. The quest and its givers (Q1-Q3, PZ9):
   ```sql
   SELECT `entry`, `Title`, `Method`, `ZoneOrSort`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `QuestFlags`, `SpecialFlags`, `PrevQuestId`, `NextQuestInChain`, `LimitTime`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (1090, 1092);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (1090, 1092);
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (1090, 1092);
   ```
   Expected: 1090 as `w0507:2036` (zone 406, races 0, flags 3, special flags 2, prev 0, next 1092, limit 0, start script 0); 4276
   gives 1090 and 1092, ends 1090; 4201 ends 1092.
5. The factions (PZ1, 4.1):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask`, `enemy_faction1`, `friend_faction1` FROM `faction_template` WHERE `id` IN (35, 495, 22, 26);
   ```
   Expected: as `fac:51`; 495 hostile to the monster mask, 22 / 26 hostile to the player mask.
6. The summons' spells (wave 3, Piznik's survival in sn-piznik-ore):
   ```sql
   SELECT * FROM `creature_spells` WHERE `entry` IN (40010, 40030);
   SELECT `id`, `event_type`, `action1_script` FROM `creature_ai_events` WHERE `creature_id` IN (4003, 3999);
   ```
   Expected: what the Tunnel Rat and the Geomancer cast; whether any of it hits a target 30 yd off (Piznik) before One reaches them.
7. The mine around him (1.2, the trash clear):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `wander_distance` FROM `creature` WHERE `map` = 1 AND `position_x` BETWEEN 917 AND 1008 AND `position_y` BETWEEN -309 AND -218;
   ```
   Expected: the Diggers and Overlords of the sources list (respawn 300).
8. The free id block (R1):
   ```sql
   SELECT 'events', COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 4276001 AND 4276099
   UNION ALL SELECT 'ai_scripts', COUNT(*) FROM `creature_ai_scripts` WHERE `id` BETWEEN 4276001 AND 4276099
   UNION ALL SELECT 'generic', COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 4276001 AND 4276099
   UNION ALL SELECT 'conditions', COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 4276001 AND 4276099;
   ```
   Expected: 0 in each.
9. Config and log (W1): in each world's last startup log the module line (`ldr:21` on a C++ world; `ldr:17` or none on a rows
   world) and any line naming the script: `grep -n -E "mod-zone-stonetalon-mountains|npc_piznik" Server.log DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. The clock: the seconds from acc to each wave's first `seen` and to the credit, and Piznik's time in combat in each wave (wire
   `hp- 4276` lines and `attack start by ... on 4276`). Each stage hangs on the one before (w2 on acc, w3 on w2, the credit on w3)
   and allows up to 45 s of pause; widen them from the first C++ run if a fight pauses longer.
2. `.aoedamage 5000 40` at Piznik: which Diggers and Overlords die, that Piznik is not hit (friendly; his health 532), and that the two
   Diggers of the level above (29600, 29612) are within reach or need nothing (they are 17-22 yd higher).
3. The waves' target: whether the grey kobolds turn on One when he meets them, or walk past him to Piznik; for sn-piznik-lost,
   that both take Piznik before they come near One, and that the walk west to 944.8 -257.8 is `reached` and draws none of them (or a
   respawned Digger) onto One.
4. "Unit Flags" per state: after the accept (expect 4096 plus any combat flag), after the credit (expect 0 plus runtime flags), after
   the respawn (512 planned; the first runs read 4608 on both modes: PVP stays, SN2 item 7): the cards read bits only.
5. The wire forms: `move 3998 <mode> to 959.9 -261.4` (the summons' end point at one decimal; the card allows a tenth either way
   and any mode), and no `attack start by 4276` while he is hit.
6. Piznik's death: the seconds from acc to `hp- 4276 0/532` with no defender (two kobolds, about 130 damage per 2 s against armor
   852); the fail's delay (expected at once); how the respawn shows on the wire (`seen 4276` or an `hp` line) and when (300 s, the
   corpse's own decay).
7. `.npc aiinfo`'s class string per world (namespace `mod_zone_stonetalon_mountains`, MSVC `struct ` prefix; `ReactorAI` today on
   rows): set the expect from the first runs.
8. The mine's respawn: the cleared kobolds come back 300 s after Setup. In sn-piznik-ore Piznik is still faction 495 until the credit
   (about acc+185): if a stage's pause pushes the credit past Setup+300, a Digger 8.3 yd away respawns hostile to him. Record the
   time; if it happens, the clear goes again right before the accept.
9. The kobolds of wave 3: whether the Geomancer's casts reach Piznik before One gets to it (open check 6).

## 8. Coverage check (Opus, 2026-11-10)

Independent inventory of the module (1 name, 2 hooks, 170 + 22 lines of C++, the README and the conf) against the world rows on
fork/1181dev b0d294555 and the core paths it calls.

### 8.1 Every row to its card

Read by a card: W2, PZ3 (both); PZ1, PZ2, PZ7, PZ8, PZ9, PZ10 (sn-piznik-ore); PZ4, PZ5, PZ11, PZ12, PZ15 (sn-piznik-lost; PZ5 is
also a forbid in sn-piznik-ore).

No card: M: W1 (log read, 6.9); E: Q1, Q2, Q3; U: W3, PZ6, PZ13, PZ14, PZ16, PZ17, PZ18.

### 8.2 Module defects (the SN2 list) and rows defects

SN2 is a fix on a branch off fork/1181dev b0d294555 (`fix/sn2`). Items 1, 2, 5 and 6 change no behaviour a card reads; items 3 and 4
are gameplay notes that need a decision before any change (A16: the C++ is the reference until proven wrong). Each is open work in
that branch until DECISIONS 5 closes it.

1. **Doc.** `readme:13-15`: "the core gives the creatures their `ai_name`". Piznik's `ai_name` is '' (`ReactorAI`, by NO_AGGRO) and
   nothing else scripts 1090, so an unloaded module leaves quest 1090 impossible. Fix: say so, and name R1 once it exists.
2. **Doc.** `sn:34`: `QUEST_GERENOS_ORDERS` misspells Gerenzo. Fix: the name.
3. **Low.** `sn:69-75` against `sn:122-125`: the credit goes to the starter's group at reward distance (`GroupEventHappens`), the
   fail to the starter alone (`FailQuest`). A group member whose 1090 was taken with the starter keeps it incomplete after Piznik
   dies, and no later event can complete it for him unless he is in a starter's group again. Fix: `GroupEventFailHappens` on the
   starter, as the escorts do (`ScriptedEscortAI.cpp:168-178`); then D7 closes as equal.
4. **Low.** `sn:79-80`: a second player who accepts 1090 during the event starts nothing (Piznik keeps his quest giver flag) and is
   credited only if he is in the starter's group at reward distance; else he holds 1090 until he abandons it and takes it after the
   event. Fix: remove the quest giver flag for the event (as the escorts, `ScriptedEscortAI.cpp:513`), or credit every player who
   holds 1090 within reach at the end.
5. **Trivial.** `sn:126-128`: the end of the event restores the faction and removes PVP, but does not set IMMUNE_TO_NPC again; it
   comes back only at the respawn (`sn:57-61`). At faction 35 no monster is his enemy, so nothing reads it but `.npc info` (PZ10).
   Fix: set the flag at the end; the rows copy the C++ as it stands until then (A16).
6. **Trivial.** `sn:46-51`: `EventPhase` is never initialised (set in `StartEvent` before any read, no effect); `sn:85`: the PVP
   unit flag on a creature changes nothing in combat (cosmetic). Fix: initialise; a comment.
7. **Trivial.** `sn:69-75`: his death in the event does not remove the PVP unit flag `StartEvent` set (`sn:85`; only the credit does,
   `sn:127`), and the respawn does not put it back to the template's (`Creature.cpp:2202-2235` removes only SKINNABLE; `JustRespawned`
   sets IMMUNE_TO_NPC only): after a failed event Piznik lives with flags 0x1200 until the next event's credit (read 4608 after the
   respawn on i2, w2, i3 and w1, 2026-11-10). Cosmetic as item 6. Fix: remove PVP in `JustDied` or `JustRespawned`; the rows copy
   the C++ as it stands until then (A16), and PZ12 reads it as it is.

Rows defects: **1**, in one rows wip package `sn-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). The ids
come from the free block 4276001-4276099 (sources list; open check 8), noted in the update's header; every id stays at or below
16777215 (`generic_scripts.id` / `condition_entry` are mediumint). Each update is idempotent with an undo (a restore file). Described
here in prose; the SQL is the wip step's. The model is `sql/d6/orgrimmar_as_rows.sql` (a quest accept on a ScriptedAI that starts a
timed event: `quest_start_scripts` gated on 230121, REMEMBER_UNIT, EventAI phases and out-of-combat timers, evade and spawn events).

- **R1 (high): the event has no rows** (D1-D6; D7, D8 per their decisions). The package:
  1. Piznik 4276 gets `ai_name` 'EventAI' (`UPDATE ... WHERE entry = 4276 AND script_name = 'npc_piznik'`; inert on a C++ world, 1.7).
     The shared condition 230121 by `INSERT IGNORE`.
  2. Conditions on Piznik's object data (CONDITION_OBJECT_DATA 71): 4276001 "index 1 = 1" (the event runs); 4276002, 4276003,
     4276004 "index 0 >= 61 / 121 / 181" (the seconds counted out of combat; the C++ waits for more than 60000 / 120000 / 180000 ms).
  3. Quest 1090 gets `StartScript` 1090. Its `quest_start_scripts` 1090 (source Piznik, target the player): end the script on 230121
     ("the C++ runs", as Orgrimmar's 2460) and on 4276001 (the event already runs, as `StartEvent`'s return); REMEMBER_UNIT 107 the
     player; SET_OBJECT_DATA 114 index 0 = 0 and index 1 = 1; MODIFY_FLAGS 4 on `UNIT_FIELD_FLAGS`: set 0x1000, remove 0x200;
     SET_FACTION 22 495 with TEMPFACTION_RESTORE_RESPAWN; SET_MELEE_ATTACK 42 off and SET_COMBAT_MOVEMENT 43 off (he does not fight
     back, D3); SET_PHASE 44 1; wave 1: TEMP_SUMMON_CREATURE 10 of 3998 and 4001 at the C++ spots and orientations, despawn type 2,
     120000 ms, `dataint2` = generic script 4276050.
  4. `generic_scripts` 4276050 (source the summon): MOVE_TO 3 (959.93, -261.39, -5.75) with pathfinding, point 2;
     SET_HOME_POSITION 34 at (959.931335, -261.39, -5.74659, o 5.32).
  5. `creature_ai_events` on 4276 (scripts with the same ids in `creature_ai_scripts`):
     - 4276011: TIMER_OOC 1 s, repeat 1 s, phases 1-3 only: SET_OBJECT_DATA index 0 add 1 (the clock).
     - 4276012: TIMER_OOC 1 s, repeat 1 s, phase 1, condition 4276002: wave 2 (3998 and 4001 at the first spots, a second 3998 at
       the third spot), phase 2.
     - 4276013: the same in phase 2 on 4276003: wave 3 (3998, 4001, 4003 at the third spot), phase 3.
     - 4276014: the same in phase 3 on 4276004: QUEST_EXPLORED 7 for 1090 with `datalong3` 2 (`GroupEventHappens`), the remembered
       player as its source (TARGET_T_REMEMBERED_UNIT 31) and Piznik as the event object; MODIFY_FLAGS remove 0x1000; SET_FACTION 0
       (the template back); melee and combat movement on; index 1 = 0; phase 0. IMMUNE_TO_NPC stays off, as the C++ (SN2 item 5).
     - 4276015: DEATH 6, condition 4276001: FAIL_QUEST 70 for 1090 on the remembered player (D7: the whole group, DECISIONS 2);
       index 1 = 0; phase 0.
     - 4276016: SPAWNED 11, mode 2 (a respawn): index 0 = 0, index 1 = 0, phase 0, MODIFY_FLAGS set 0x200 (the C++
       `JustRespawned`), melee and combat movement on.
     - No evade event: an evade keeps the phase and the counter, as the C++ (`Reset` is empty, `sn:53-55`); the core `Reset` keeps
       the phase.
  6. Wip checks: whether SET_MELEE_ATTACK off keeps the wire free of `attack start by 4276` when he is hit (PZ5); whether EventAI
     enters combat on sight of a kobold before it hits him, pausing the counter earlier than the C++ (D8); whether the summons'
     generic script runs before the 5 s pacify after a summon ends (they must not stand); that the object data survives an evade.
  - Not copied: the C++'s wait for an out-of-combat update before wave 1 (D8, PZ18); the starter-only fail (D7, DECISIONS 2).
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI`; sn-piznik-ore and sn-piznik-lost turn green with the same
  windows.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | PZ1 on "Faction: 35." (rows today); PZ2 on the bits (rows today); PZ3 on no `seen` (rows today); PZ7 / PZ8 on a wave early, late or missing; PZ9 on 1090 not complete (rows today: never) or complete too early; PZ10 on the faction or a bit; PZ4 on no move or no attack; PZ5 on a `attack start by 4276`; PZ11 on 1090 not failed; PZ15 on no `gone`; PZ12 on no respawn or the wrong faction / flags |
| 2. GM-set vs played | (the character: 4.1) played: the accept, the defence, the walk away, the wait, the turn-in; GM-set: the hop, god mode, the trash clear, the reads |
| 3. places a player cannot reach | none: Windshear Mine is open; the hop replaces the ride |
| 4. which world | `.npc aiinfo` class of Piznik (W2) in each card's Setup |
| 5. shortcut kills | none judged: the waves die to One's hits, Piznik to the kobolds'; the Setup's `.aoedamage` only clears the mine's own kobolds |
| 6. anchored windows | `acc`, `e60`, `w2`, `e120`, `w3`, `c`, `wk`, `d`, `g0`, `r`, each set by the act (w2, w3 and d by the wire line itself) and inside its step |
| 7. scaled | none (the full 180 s and the full 300 s respawn are played, DECISIONS 4) |
| 8. what the card does not see | the E and U rows (section 3); SN2 items 1-6; the group (D7, a recorded divergence) |
| 9. console errors | `forbid_err` from Setup; none expected on C++ (a "Script not found" line on a rows world is the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-stonetalon-mountains/`, `rows:20261110180000`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, one trash clear at Piznik, the `.gps` level premise, `.god on`, the W2 read; the quest by its own dialog |
| 12. the lead's faction | One (Alliance), settled by the reviewer 2026-11-10: 1090 is open to both factions (`RequiredRaces` 0) and Piznik is faction 35 (4.1, DECISIONS 1) |

## DECISIONS (taken 2026-11-10 by trt: every default below; 1, 2 and 3 settled by the reviewer 2026-11-10)

Taken: 1 One leads (settled by the reviewer 2026-11-10); 2 the rows' fail through FAIL_QUEST 70, group-wide (D7 a recorded divergence,
settled by the reviewer 2026-11-10); 3 the rows' clock as a 1 s out-of-combat counter (D8 accepted, settled by the reviewer 2026-11-10); 4 no scaling, the respawn waited out; 5
SN2 items 3 and 4 stay notes; 6 one rows package R1.

1. The lead for neutral content (quest races 0, NPC faction 35).
   - Default: One, the default Alliance lead; the cards say why (no side owns the content). **Settled by the reviewer 2026-11-10: One.**
   - Alternative: Orko alone (`party = ["Orko"]`); or both, a `-horde` twin of sn-piznik-ore as brd-kharan-horde, to prove the event
     for a Horde starter (the C++ does not look at the side).
2. The fail's reach on rows (D7).
   - Default: FAIL_QUEST 70 (`GroupEventFailHappens`), recorded; solo cards cannot tell; D7 with no card. **Settled by the reviewer
     2026-11-10: D7 is a recorded divergence (the rows fail the whole group, the C++ only the starter).**
   - Alternative: fix the module to fail the group (SN2 item 3), which makes D7 equal; or a new core form of FAIL_QUEST for one
     player.
3. The clock on rows (D8).
   - Default: a 1 s out-of-combat timer adding to object data, the waves and the credit on its thresholds (8.2 R1 item 5); at most
     a second late per fight, an evade keeps the count. **Settled by the reviewer 2026-11-10: D8 is accepted.**
   - Alternative: plain out-of-combat timers at 60 / 120 / 180 s; `Reset` at each evade puts them back to their start, so a wave
     that fights Piznik delays the next stage by the whole interval.
4. Time in the cards.
   - Default: the full 180 s event and the full 300 s respawn (sn-piznik-lost about 6.5 min).
   - Alternative: `.respawn` on the corpse at d+10 (GM, about 5 min shorter) with the 300 s proven once from the spawn row.
5. SN2 items 3 and 4 (the group fail, the second accept).
   - Default: notes; the cards play solo, one starter.
   - Alternative: fix the module (group fail; no quest giver flag in the event) and copy it to the rows.
6. The rows wip shape.
   - Default: one package `sn-rows` with R1.
   - Alternative: none smaller works: the accept, the waves and the credit only make sense together.

## Counts

24 mechanic rows: M 14, E 3, U 7. 13 of the 14 M are read by a card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (14) | W1, W2, PZ1, PZ2, PZ3, PZ4, PZ5, PZ7, PZ8, PZ9, PZ10, PZ11, PZ12, PZ15 |
| E (3) | Q1, Q2, Q3 |
| U (7) | W3, PZ6, PZ13, PZ14, PZ16, PZ17, PZ18 |

D: 10:

| Class | Count | D |
|---|---|---|
| open | 0 | |
| recorded divergence | 1 | D7 (settled by the reviewer 2026-11-10) |
| module wrong | 0 | |
| rows wrong | 6 | D1, D2, D3, D4, D5, D6 |
| accepted | 1 | D8 (settled by the reviewer 2026-11-10) |
| equal on both | 2 | D9, D10 |

SN2: 6 items: low 2 (items 3, 4), trivial 2 (items 5, 6), doc 2 (items 1, 2). Rows defects: 1 (R1 high). Rows wip: **needed** (R1,
one package `sn-rows`).

Old cards: none touch the module (the hits are other ids; section 2).

Open checks: 9 (6.1-6.9).

New cards: 2, both led by One (Alliance), settled by the reviewer 2026-11-10:

| Folder | Cards |
|---|---|
| `Gerenzos-Orders` | sn-piznik-ore, sn-piznik-lost |
