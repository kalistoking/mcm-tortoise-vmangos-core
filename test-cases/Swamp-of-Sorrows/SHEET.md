# Swamp of Sorrows (map 0, zone 8): the audit sheet

Opus 5.5, 2026-11-10 (board task SW1 step 1; SW2 = the module defect list of 8.2). Same structure as
`test-cases/Redridge-Mountains/SHEET.md` and `test-cases/Stonetalon-Mountains/SHEET.md`; the escort precedents are
`test-cases/Redridge-Mountains/SHEET.md` (Corporal Keeshan, an `npc_escortAI` started at a quest accept, and its rows
`sql/d6/redridge_mountains_as_rows.sql`), `test-cases/Maraudon/SHEET.md` (Celebras) and `test-cases/Feralas/SHEET.md` (the lost
escort). the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards; measure the C++
first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids
(GA5, Q2 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.6.

It covers the whole module `modules/mod-zone-swamp-of-sorrows`: **one** registered name (`sw:160-169`), `npc_galen_goodward`, with
two hooks:
- `GetAI` (`sw:155-158`): `npc_galen_goodwardAI`, an `npc_escortAI` for Galen Goodward 5391 (`sw:53-137`). Its path is the core's
  `script_waypoint` 5391 (22 points, 0-21). Leaving his spot he opens his cage (GO 37118) and shuts it at point 0; at point 20 he
  faces the player, thanks him, whispers the strongbox's secret and credits quest 1393; 15 s later he "disappears into the swamp",
  runs to point 21 and is gone. While escorting he says one of two lines when a fight begins (`sw:69-73`). A periodic "Help!" line
  is written but never said (`sw:120-127`, SW2 item 1).
- `pQuestAcceptNPC` (`sw:139-153`): at the accept of 1393 "Galen's Escape" it starts the escort (walking, the player tied, the quest
  given), gives him the escortee faction 495 until his respawn and says text 1854.

With them, the base data those hooks lean on: Galen's template and spawn, his cage and his strongbox (the quest's ender, GO 32569),
the 22 waypoints, the texts, the factions 35 / 495 and the Lost Ones' 51, quest 1393, and the escort base `ScriptedEscortAI.cpp`
(the 100 yd lost check, the fail, the assist of a player within 40 yd, the end of the path).

**Count:** 28 mechanic rows: M 20, E 3, U 5 (19 M read by a new card; W1 is a log read for the lab). **Cards: 2** new (`sw-` prefix,
none exist): sw-galen-escort and sw-galen-lost. No old card covers the module. **Rows today** (fork/1181dev **e091439dc**, the base
world and every dated update): Galen has `ai_name` '' (so `AggressorAI`), quest 1393 has no `StartScript`, and nothing names 5391,
1393, 37118 or 32569 in `creature_movement_template`, `creature_ai_events`, any script table, `sql/d6` or `sql/wip_updates`. On a
rows world the accept is silent, Galen stands in his cage, and **quest 1393 can never be completed** (an event quest,
`SpecialFlags` 2: only an escort's event completes it). **A rows wip package is needed** (R1, section 8.2; free ids **5391001-5391099**,
map event 5391020, quest start script 1393). **D: 10** (module wrong 1, rows wrong 6, open 1, accepted 0, equal on both 2).
**Module defects (SW2): 7 items** (medium 1, low 2, trivial 2, doc 2). **Rows defects: 1** (R1 high: the escort has no rows).
**Lead faction (4.1):** both cards play **Orko**, the level 60 Orc Warrior (Horde, alone). The quest itself is neutral (`RequiredRaces`
0, Galen faction 35, texts in the universal language 0), so the lead is chosen by the place: the path runs past the Stonard
Explorers (faction 125, Horde, hostile to the Alliance) near points 17-20, the quest's text and Galen's line 1855 send the player to a
camp "north of Stonard" (the Horde town), and Galen's player assist (GA9) would turn him on any Explorer that attacks an Alliance
lead. One (Alliance) could take the quest; the Explorers make his run noisy (DECISIONS 1).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-swamp-of-sorrows/` on fork/1181dev **e091439dc** (the module's last commit **bfc12d0a1**), read by
  `git show`. This worktree is tc/sw-sheet off fork tc/cards-new-way f2d6be1bf; its copy of `src/swamp_of_sorrows.cpp` is the same,
  and its loader and README differ in comments only. 171 + 22 lines of C++, the README and the conf:
  - `sw` = `src/swamp_of_sorrows.cpp` (171):
    - header `sw:17-22` (`SD%Complete: 100`, `SDComment: Quest support: 1393`, `SDCategory: Swap of Sorrows` at `sw:21`);
      ContentData `sw:24-26` (`npc_galen_goodward`).
    - the enum `sw:38-51`: `QUEST_GALENS_ESCAPE` 1393, `GO_GALENS_CAGE` 37118, `SAY_PERIODIC` 7124, `SAY_QUEST_ACCEPTED` 1854,
      `SAY_ATTACKED_1` 1628, `SAY_ATTACKED_2` 1629, `SAY_QUEST_COMPLETE` 1855, `EMOTE_WHISPER` 2076, `EMOTE_DISAPPEAR` 1856.
    - `struct npc_galen_goodwardAI : public npc_escortAI` `sw:53-137`: `Reset` `sw:64-67` (the periodic timer 6000 ms).
      - `Aggro` `sw:69-73`: if escorting, text 1628 or 1629 at random, to the attacker.
      - `WaypointStart` `sw:75-97`: 0 -> the cage (by its remembered guid, else the closest 37118 within `INTERACTION_DISTANCE`),
        `UseDoorOrButton`, remember its guid (`sw:79-92`); 21 -> emote 1856, no target (`sw:93-95`).
      - `WaypointReached` `sw:99-118`: 0 -> `ResetDoorOrButton` on the cage (`sw:103-106`); 20 -> with the escort's player:
        `SetFacingToObject`, text 1855 to him, emote 2076 to him, `GroupEventHappens(1393)`; then `SetRun(true)` (`sw:107-116`).
      - `UpdateEscortAI` `sw:120-136`: every 6 s `if (HasEscortState(STATE_ESCORT_NONE))` say 7124 (`sw:122-129`); then
        `SelectHostileTarget` / victim, `DoMeleeAttackIfReady`. It overrides the base's `UpdateEscortAI` and does not call it.
    - `QuestAccept_npc_galen_goodward` `sw:139-153`: for 1393, if the AI is the escort class: `Start(false, player guid, quest)`
      (`sw:146`), then `SetFactionTemporary(495, TEMPFACTION_RESTORE_RESPAWN)` (`sw:148`, a commented-out `setFaction` at `sw:147` and
      the comment `//231 //250`), then text 1854 with no target (`sw:149`); `return true` always.
    - `AddSC_swamp_of_sorrows` `sw:160-169` (`GetAI` and `pQuestAcceptNPC`, legacy `RegisterSelf`).
  - `ldr` = `src/mod_zone_swamp_of_sorrows_loader.cpp` (22): conf `mod-zone-swamp-of-sorrows.Enable`, default true (`ldr:15`). The
    lines are "[mod-zone-swamp-of-sorrows] disabled by mod-zone-swamp-of-sorrows.Enable -- no script registered" (`ldr:17`) or
    "[mod-zone-swamp-of-sorrows] Swamp Of Sorrows's scripts registered from the module" (`ldr:21`); `AddSC_swamp_of_sorrows` at `ldr:20`.
  - `conf` = `conf/mod-zone-swamp-of-sorrows.conf.dist` (12, `Enable = 1` at `conf:12`); `readme` = `README.md` (17; `readme:13-15`:
    unloaded, "the core gives the creatures their `ai_name`").
- **Core** (fork/1181dev):
  - `ScriptedEscortAI.h:32-35` (`STATE_ESCORT_NONE` = 0x000, `ESCORTING` 0x001, `RETURNING` 0x002, `PAUSED` 0x004), `:90`
    (`HasEscortState(s)` = `m_uiEscortState & s`: always false for 0).
  - the escort base `ScriptedEscortAI.cpp`: the constructor `:26-46` (first waypoint after 2500 ms, `SetEscortable`); `EnterCombat`
    `:75-89` (calls `Aggro`); assist `AssistPlayerInCombat` `:95-134` (needs `CanAssistPlayers`; a non-friendly unit whose victim is a
    player, within 40 yd and in sight), called from `MoveInLineOfSight` `:136-166` while escorting; `JustDied` `:168-178`
    (`GroupEventFailHappens(1393)`); `JustRespawned` `:180-195` (the template faction back); `EnterEvadeMode` `:197-212`; the lost
    check `IsPlayerOrGroupDeadOrAway` `:214-243` (solo: the player dead or beyond 100 yd; group: every online member dead, beyond
    100 yd or no longer holding the quest incomplete) and its call `:307-327` (every 5 s, only out of combat and not while a quest
    giver); `UpdateAI` `:245-330` (the next point's `MovePoint` and `WaypointStart(id)` `:284-298`, called again after each fight's
    return); the end of the path `:252-283` (the quest giver flag back, `DisappearAndDie`); `ResetEscort` `:332-349` (home,
    `DisappearAndDie`); the base `UpdateEscortAI` `:351-369`; `MovementInform` `:371-433` (the point's wait `:427-429`); `Start`
    `:468-527` (refused in combat `:470-474` and while escorting `:476-480`; the points from `script_waypoint` `:435-447`; npc flags 0
    `:513`; walk `:519`); `GetAIInformation` `:550-555`; `ReturnToCombatStartPosition` `:557-591`.
  - `CreatureAISelector.cpp:44-46` (the script's `GetAI` first), `:81-99` (the permit loop; `ai_name` '' -> `AggressorAI`).
  - `Player.cpp:14987-15004` (the accept: the C++ hook, then the quest's `StartScript` whatever the hook returned);
    `ScriptMgr.cpp:4785-4810` (`OnQuestAccept`); `Player.cpp:15977-15992` (`GroupEventHappens`: members at reward distance),
    `:15994-16008` (`GroupEventFailHappens`: every incomplete member); `Creature.cpp:2215` (TEMPFACTION_RESTORE_RESPAWN);
    `Creature.h:1115` (`CanAssistPlayers` = flags_extra 0x100000; read only by the C++ escort and follower bases and
    `Creature.cpp:759`, not by `CreatureEventAI`); `UnitDefines.h:412` (UNIT_FLAG_IMMUNE_TO_PLAYER 0x100); `ScriptMgr.h:2458`
    (`FACTION_ESCORT_N_FRIEND_ACTIVE` 495).
  - The door: `GameObject.h:468-482` (a door's autoclose = `data2` / 0x10000 s), `GameObject.cpp:1513-1526` (`UseDoorOrButton`),
    `:1503-1511` (`ResetDoorOrButton`), `:660-675` (the autoclose in `Update`); the strongbox: `GameObject::ActivateToQuest`
    `GameObject.cpp:1323` (a quest giver GO is usable while the player holds an involved quest unrewarded).
  - Rows tools: `ScriptMgr.h` commands TALK 0, MODIFY_FLAGS 4, QUEST_EXPLORED 7 (`datalong3` 2 = `GroupEventHappens`), OPEN_DOOR 11
    (`:132`), CLOSE_DOOR 12 (`:136`), SET_FACTION 22, SET_RUN 25 (`:186`), TURN_TO 35 (`:211`), START_SCRIPT 39, START_WAYPOINTS 60
    (`:283`), START_MAP_EVENT 61 (`:290`), END_MAP_EVENT 62 (`:297`), FAIL_QUEST 70 (`:340`), ASSIST_UNIT 72 (`:345`;
    `ScriptCommands.cpp:3121-3150`: the source attacks the target's attacker within 40 yd), RESET_DOOR_OR_BUTTON 87 (`:393`).
  - GM commands in `Commands.cpp`: `.aoedamage` `:2954`, `.npc info` `:3409` ("Faction: %u.", "npcFlags: %u."), `.npc aiinfo`
    `:10715`.
- **Rows and world** (all in `sql/`, fork/1181dev):
  - `w0510` = `database_updates/world/20260510092659_world.sql` (`creature_template` replaced whole): Galen Goodward 5391
    (`w0510:6334`): level 37, 1690 hp, armor 1340, faction 35, `npc_flags` 2 (quest giver), rank 0, damage 60.5-77, `unit_flags` 256
    (IMMUNE_TO_PLAYER), type 7, `ai_name` '', `movement_type` 0, `speed_walk` 1, `speed_run` 1.14286, `detection_range` 18,
    `spell_list_id` 0, `flags_extra` 1048576 (0x100000 CAN_ASSIST), `script_name` 'npc_galen_goodward'.
  - `cre` = `base/tw_world_creature.sql:59`: Galen 40210 at -9898.53 -3724.63 22.4164 o 3.63029, respawn 300 / 300 s, no wander; no
    `creature_addon`, no `creature_movement`. Lost One Seer 41705 (`id` 761, `id2` 762 Lost One Riftseeker) at -9932.96 -3715.22
    22.8054, 35.7 yd from Galen's spawn and 34.0 yd from point 0, 13.5 yd from point 3.
  - `gob` = `base/tw_world_gameobject.sql:56`: the cage 37118 guid **29361** at -9898.3 -3724.76 21.9428 (0.27 yd from Galen),
    respawn 600, state 1 (closed); the strongbox 32569 guid **29360** at -10228.8 -3319.46 22.3632, respawn 600, state 1.
  - `w0508` = `database_updates/world/20260508192404_world.sql`: 37118 (`w0508:2775`) type 0 (door), faction 14, flags 32
    (NODESPAWN), `data2` 196608 (autoclose 3 s); 32569 (`w0508:2556`) type 2 (quest giver), flags 4, `data0` lock 43, `data1` 896.
  - `swp` = `base/tw_world_script_waypoint.sql:44`: 5391 points 0-21, waits 3000 at 0 and 15000 at 20, 0 elsewhere; 18 and 19 at the
    same spot. Spawn -> point 0 3.7 yd; to point 20 406 yd of path; point 20 -> 21 35.2 yd; point 21 381 yd in a line from the spawn
    and 149 yd from the strongbox. No dated update touches it.
  - `bt` = `base/tw_world_broadcast_text.sql:49`, language 0 (universal):
    - 1628 "Look out! The $n attacks!" (say); 1629 "Help! I'm under attack!" (say);
    - 1854 "Let us leave this place." (say);
    - 1855 "Thank you, $n. I will remember you always. You can find my strongbox in my camp, north of Stonard." (say);
    - 2076 "%s whispers to $n the secret to opening his strongbox." (emote); 1856 "%s disappears into the swamp." (emote);
    - 7124 "Help! Please, you must help me!" (say; never said, SW2 item 1).
  - `w0507` = `database_updates/world/20260507165648_world.sql:2230`: 1393 "Galen's Escape", method 2, zone 8, min level 30, level 38,
    `RequiredRaces` 0 (both factions), `QuestFlags` 2 (party accept), `SpecialFlags` 2 (event), `PrevQuestId` 0, `LimitTime` 0,
    `StartScript` 0, `CompleteScript` 0; reward item 6828 (Visionary Buckler), 2850 XP; objectives "Escort Galen out of danger, then
    find his camp in the Swamp of Sorrows and open his strongbox."; end text "Escort Galen out of the Fallow Sanctuary."
    `w0511` = `20260511154529_world.sql:6163-6167` (its offer-reward text: the black resin, the hidden latch).
  - Givers: `w0507b` = `database_updates/world/20260507184157_world.sql`: Galen 5391 gives 1393 (`w0507b:7877`, base
    `creature_questrelation.sql:39`); the strongbox 32569 ends it (`w0507b:12318`, base `gameobject_involvedrelation.sql:39`).
  - `fac` = `base/tw_world_faction_template.sql:51`: 35 = faction 31, our 0, friendly 1, hostile 0 (friendly to all, hostile to
    none); 495 = faction 40, flags 2121, our 1, friendly 1, hostile 8 (the escortee: a player's friend, the monsters' foe); 125 (the
    Stonard Explorers) = faction 76, our 4, friendly 4, hostile 2 (Horde, hostile to the Alliance); 14 = our 8, hostile 1. 51 (the
    Lost Ones) is replaced by `u0513` = `20260513084003_world.sql` and stays hostile to players (mask 1): hostile to Galen at 495, not
    at 35.
  - The Lost Ones on the path (`cre`, `w0510`): Fishermen 757, Hunters 759, Muckdwellers 760, Seers 761 / Riftseekers 762, Mudlurkers
    755, Cooks 1106 and Ongeku 5622, levels 34-38, faction 51, `EventAI`; about 25 stand within 25 yd of the path (Seer 38799 3.4 yd
    from point 5, Ongeku 40214 8.6 yd from point 4, Mudlurker 38896 11.2 yd from point 20, Muckdweller 2563837 10.0 yd from point
    21). Stonard Explorers 862 (faction 125, levels 37-38): 38818 22.6 yd from point 17, 38858 20.5 yd from point 20. By the
    strongbox: a Swamp Jaguar 767 (faction 14) at 15.3 yd, a Sawtooth Crocolisk 1082 at 17.0 yd; the Stonard grunts are 150 yd off.
  - Nothing names 5391, 1393, 37118, 32569, 29360 or 29361 in `creature_movement_template`, `creature_ai_events`,
    `quest_start_scripts`, `quest_end_scripts`, `gameobject_scripts`, `generic_scripts`, `conditions`, the dated updates of
    2026-10 / 2026-11, `sql/d6` or `sql/wip_updates`. No id of the form 5391xxx exists anywhere in `sql/`.

## 1. Inventory

### 1.1 Units, objects, texts, quests (map 0)

| Entry | Name | Facts | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 5391 | Galen Goodward | 37, 1690 hp, faction 35, quest giver, IMMUNE_TO_PLAYER, CAN_ASSIST (`w0510:6334`) | 40210 (`cre:59`, respawn 300 s) | `npc_galen_goodwardAI` (`sw:53-158`) | `AggressorAI` (`ai_name` '') |
| 37118 (GO) | Galen's Cage | door, autoclose 3 s (`w0508:2775`) | 29361 (`gob:56`), 0.27 yd from Galen | opened and shut by the hooks | never moves |
| 32569 (GO) | Galen's Strongbox | quest giver GO, lock 43 (`w0508:2556`), ends 1393 | 29360 (`gob:56`) | default | default |
| 1628, 1629, 1854, 1855, 1856, 2076, 7124 (texts) | Galen's lines | universal (`bt:49`); 7124 never said | | said by the hooks | none |
| 1393 (quest) | Galen's Escape | both factions, event quest, party accept (`w0507:2230`) | | started by the hook, completed at point 20 | taken, never completed |

No other creature, gameobject, areatrigger, event or spell of the zone is named by the module.

### 1.2 The way in and the way

- **The hop:** `.go creature 40210` puts Orko on Galen in his cage at the Fallow Sanctuary. **No trash clear:** Galen's faction 35
  is hostile to nobody, so he is never in combat at rest and the accept is never refused (`ScriptedEscortAI.cpp:470-474`); the only
  Lost One within 40 yd is the Seer 41705 (35.7 yd), and it is the subject of the assist check (GA9), so it stays.
- The quest is taken the player's way: Orko talks to Galen (through the cage bars, lab point 2) and accepts 1393 (no prerequisite,
  `PrevQuestId` 0). Its absence before the run is the harness's `quests_absent = [1393]`.
- **The path** (`swp:44`, 22 points): out of the cage, west and north through the Lost Ones' camps to point 20 (406 yd of path), a
  15 s stop, a run to point 21 (35.2 yd), gone. At the walk speed (`speed_walk` 1, about 2.5 yd/s) about 165 s to point 20 with
  the 3 s at point 0, plus the fights (lab point 1). The strongbox is 149 yd on from point 21.
- The Lost Ones are grey to Orko; at faction 495 they are Galen's foes and attack him. Orko follows Galen and joins Galen's fights
  as a player escort does.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); a "Script not found" line for `npc_galen_goodward` | the world log at start: a log read for the lab (6.10) | M | n/a | none (the run starts after the world's start) |
| W2 | Galen's AI | class `npc_galen_goodwardAI` (`sw:155-158`, `CreatureAISelector.cpp:44-46`) | `AggressorAI` today (`ai_name` ''); `CreatureEventAI` after R1 | `.npc aiinfo` on Galen in Setup, reply waited for: the escort class on i1 / i2 / w2, `AggressorAI` or `CreatureEventAI` on i3 / w1 | M | n/a (the proof) | both |
| W3 | the module unloaded while running | a Galen already spawned keeps the escort AI (an escort under way walks on); the accept hook goes at once | the rows from the next accept and respawn | none: `module unload` is a console command | U | D10 | none |

### 1.4 Galen and his escort, "GA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GA1 | while not escorting he says 7124 every 6 s | **never**: `HasEscortState(STATE_ESCORT_NONE)` is `state & 0`, always false (`sw:122-129`, `ScriptedEscortAI.h:32`, `:90`; SW2 item 1) | none | Setup: the monster-say record over 13 s at Galen holds 7124; `expect_fail` on every world naming SW2 item 1 until the fix (DECISIONS 2) | M | D1 | both |
| GA2 | at the accept his npc flags go to 0 (no second accept while he walks) | `sw:146`, `Start` `ScriptedEscortAI.cpp:513` | none: "npcFlags: 2." stays (R1) | `.npc info` at acc+1: "npcFlags: 0." | M | D2 | both |
| GA3 | at the accept he takes faction 495 until his respawn | `sw:148`, `Creature.cpp:2215` | none: faction 35 stays (R1) | the same `.npc info`: "Faction: 495." | M | D2 | both |
| GA4 | at the accept he says 1854 (no target) | `sw:149` | **none** (no hook, `StartScript` 0; R1) | the monster-say record holds 1854 ("Let us leave this place.") within 3 s of acc | M | D2 | both |
| GA5 | he walks (not runs) the 22 points of `script_waypoint` 5391, the first 2.5 s after the accept, 3 s at point 0 | `sw:146` (`Start(false, ...)`), `ScriptedEscortAI.cpp:26-46`, `:284-298`, `:519`, `swp:44` | none (no `creature_movement_template` 5391; he stands) | wire `move 5391 walk` (or his first move line) in acc+2..acc+6 (the premise of every later step) | M | D3 | both |
| GA6 | leaving his spot (point 0's start) he opens the cage | `sw:79-92` (`UseDoorOrButton`) | none: the cage never moves (R1) | wire `go~ 37118 state 1 -> 0` in acc+2..acc+5, mark o | M | D3 | sw-galen-escort |
| GA7 | at point 0 he shuts the cage again | `sw:103-106` (`ResetDoorOrButton`; the door's own autoclose would do it at 3 s, `w0508:2775`) | none (R1) | wire `go~ 37118 state 0 -> 1` in o..o+3.5 (the delay recorded, lab point 3) | M | D3 | sw-galen-escort |
| GA8 | while escorting, a fight's start makes him say 1628 (to the attacker) or 1629 | `sw:69-73`, `ScriptedEscortAI.cpp:75-89` | none (R1) | Help: 1628 ("Look out! The ... attacks!") or 1629 ("Help! I'm under attack!") within 3 s of his `attack start by 5391` | M | D4 | sw-galen-escort |
| GA9 | while escorting he attacks a non-friendly unit that fights a player within 40 yd and in sight (CAN_ASSIST), beyond his own aggro range | `ScriptedEscortAI.cpp:95-134`, `:140`, `Creature.h:1115`, `w0510:6334` (0x100000) | **none**: `CreatureEventAI` reads no CAN_ASSIST (R1 item 6) | Help: Orko attacks the Seer 41705 (about 34 yd from Galen at point 0), mark a; wire `attack start by 5391 on ` in a..a+4 | M | D5 | sw-galen-escort |
| GA10 | the Lost Ones (51) attack him on the path; he fights, walks back to where the fight began and walks on | 495 vs 51 (`fac:51`, `u0513`), `ScriptedEscortAI.cpp:557-591`, `:371-390` | (R1: the waypoint movement resumes after combat; wip check) | the walk premise after the camps; GA11 at point 20 proves he walked on past them | M | D3 | sw-galen-escort |
| GA11 | at point 20 he faces the player and says 1855 to him | `sw:107-111` | none (R1) | text 1855 ("Thank you, ... strongbox in my camp") within 330 s of acc, mark h; a shot at h+1 of him facing Orko (the facing is not judged) | M | D6 | sw-galen-escort |
| GA12 | at point 20 the emote 2076 to the player | `sw:112` | none (R1) | the monster-emote record holds 2076 ("whispers to ... the secret") in h..h+2 | M | D6 | sw-galen-escort |
| GA13 | at point 20 the escort's player (with his group at reward distance) gets 1393 complete | `sw:113`, `Player.cpp:15977-15992` | **never**: nothing completes an event quest (R1) | the quest log's 1393 complete (`GetQuestLogTitle` isComplete 1) by h+3 | M | D6 | sw-galen-escort |
| GA14 | at point 20 he switches to run; after the 15 s wait he runs to point 21 | `sw:115`, `ScriptedEscortAI.cpp:449-466`, `swp:44` (15000) | none (R1) | wire `move 5391 run` in h+13..h+19 | M | D6 | sw-galen-escort |
| GA15 | leaving point 20 for 21 he emotes 1856 | `sw:93-95` (`WaypointStart(21)`) | none (R1) | the monster-emote record holds 1856 ("disappears into the swamp") in h+13..h+19 | M | D6 | sw-galen-escort |
| GA16 | at point 21 the path ends: the quest giver flag back, he disappears | `ScriptedEscortAI.cpp:252-283` | none (R1) | wire `gone 5391` in h+16..h+28 (the flag itself is read after his respawn, GA17) | M | D6 | sw-galen-escort |
| GA17 | 300 s after he is gone he is back at his spawn, faction 35 and quest giver again, the cage shut | spawn respawn 300 (`cre:59`), `ScriptedEscortAI.cpp:180-195`, `Creature.cpp:2215` | the same once R1 restores on respawn (today he never leaves) | sw-galen-lost: `seen 5391` in f+290..f+320 at the spawn; `.npc info` "Faction: 35." and "npcFlags: 2."; no `go~ 37118` change since f | M | = | sw-galen-lost |
| GA18 | the lost escort: his player dead or beyond 100 yd, checked every 5 s out of combat: 1393 fails, he goes home and disappears | `ScriptedEscortAI.cpp:214-243`, `:307-327`, `:168-178`, `:332-349`, `Player.cpp:15994-16008` | none (R1; D7, D8) | sw-galen-lost: Orko runs 150 yd off, mark l; the quest log's 1393 failed (isComplete -1) in l..l+15, mark f | M | D7 | sw-galen-lost |
| GA19 | his death on the way fails 1393 | `ScriptedEscortAI.cpp:168-178` | none (R1) | none: he is immune to players; a Lost One kill needs Orko to stand by, a GM kill is a shortcut | U | D7 | none |
| GA20 | the group: credit at point 20 to members at reward distance; the fail only when every online member is lost; a group whose quest is complete fails the escort within 5 s, so he goes home before point 21 (SW2 item 3) | `Player.cpp:15977-16008`, `ScriptedEscortAI.cpp:218-235` | R1 sketch (D8) | none: Orko plays alone | U | D8 | none |
| GA21 | an accept refused by `Start` (in combat, already escorting) still sets faction 495 and says 1854 (SW2 item 2) | `sw:146-149`, `ScriptedEscortAI.cpp:470-480` | n/a | none: at faction 35 nothing fights him, and his npc flags 0 hide the quest while he walks | U | = | none |
| GA22 | `WaypointStart` fires again after each fight's return: a fight between points 20 and 21 repeats 1856; one on the way to point 0 re-uses the cage (SW2 item 4) | `ScriptedEscortAI.cpp:284-298` after `:371-390` | (R1: no repeat, the emote hangs on point 20's inform) | none: the 4 s run to point 21 rarely meets a fight; recorded if it does (lab point 8) | U | = | none |

### 1.5 The quest, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | Galen offers 1393 to both factions from level 30, no prerequisite | `w0507:2230`, `w0507b:7877` | the same | none judged: the accept is the act of GA2-GA4 | E | = | none |
| Q2 | the strongbox 32569 ends 1393 and gives the Visionary Buckler 6828 | `w0507b:12318`, `GameObject.cpp:1323` | the same | sw-galen-escort's Strongbox: Orko opens the strongbox, turns 1393 in, the bag holds 6828 (the premise: GA13) | E | = | sw-galen-escort |
| Q3 | 1393 is an event quest (`SpecialFlags` 2) with party accept (`QuestFlags` 2) | `w0507:2230` | the same | none: base data; GA13 shows the event completing it | E | = | none |

### 1.6 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the periodic "Help!" | written for an idle Galen, never said (dead condition) | nothing | **module wrong** (SW2 item 1); the rows follow the fix (DECISIONS 2) | GA1 |
| D2 | the accept | npc flags 0, faction 495, text 1854 | nothing | **rows wrong** (R1) | GA2-GA4 |
| D3 | the walk and the cage | 22 points at walk speed 2.5 s after the accept, the cage opened and shut, resumed after each fight | he stands, the cage stays shut | **rows wrong** (R1) | GA5-GA7, GA10 |
| D4 | the fight line | 1628 / 1629 at a fight's start while escorting | none | **rows wrong** (R1) | GA8 |
| D5 | he joins his player's fights | `AssistPlayerInCombat` (CAN_ASSIST, any player within 40 yd) | `CreatureEventAI` does not assist | **rows wrong** (R1 item 6: an assist event on the escort's player only; the "any player" breadth is not copied, DECISIONS 5) | GA9 |
| D6 | the end | point 20: 1855, 2076, 1393 complete, run; 1856; gone at 21 with the quest giver flag back | none: 1393 can never be completed | **rows wrong** (R1) | GA11-GA16 |
| D7 | the fail | the lost check and his death fail 1393; he goes home and disappears | none | **rows wrong** (R1) | GA18, GA19 |
| D8 | the lost check's shape | every 5 s, out of combat only, the group's online members (all lost, or all complete -> fail) | a map event's failure condition on the starter alone (CONDITION_ESCORT, out of combat by condition 999) | **open**: no condition reads a group (DECISIONS 6) | GA18, GA20 |
| D9 | the rows on a C++ world | the module's AI and hook | the EventAI rows inert; R1's `StartScript` gated off (1.7) | **equal on both** by design | 1.7 |
| D10 | the module unloaded at run time | an escort under way keeps the C++ AI | the rows from the next accept / respawn | **equal on both** by design | W3 |

### 1.7 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 5391 ('' today, 'EventAI' after R1) | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); `.npc aiinfo` prints the class |
| R1's `creature_ai_events` for 5391 and the waypoint scripts | no | no `CreatureEventAI` is made; the C++ escort walks `script_waypoint`, not `creature_movement_template` |
| R1's `quest_template.StartScript` 1393 and its `quest_start_scripts` | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` whatever the hook returned (`Player.cpp:14987-15004`); ungated, a second 1854, a map event, a second path and a second cage open would start. R1's first step ends the script on the shared condition 230121 (SCRIPT_LOADED, "the C++ runs"), as `quest_start_scripts` 219 in `sql/d6/redridge_mountains_as_rows.sql` |
| R1's door commands on the cage 29361 | no | they run only from the gated start script and the EventAI's point events |

Verdict: nothing doubles once R1 carries the gate.

## 2. Existing cards (read)

None touches the module. Searched `test-cases/` (this worktree) and trt `Claude outputs/karty/` (492 flat cards in `test/`) for Galen,
Goodward, "Galen's Escape", Swamp of Sorrows and the ids 5391, 40210, 1393, 37118, 32569, 29360, 29361: the only hits are other
things (the Sunken Temple's and Stormwrought Ruins' exits onto the Swamp of Sorrows map, and line numbers in the Dire Maul,
Scarlet Monastery and Tirisfal cards).

Nothing to rewrite or retire.

## 3. Gap classes (every E and U line)

- **E** (3): Q1 (the offer, base data), Q2 (the strongbox turn-in, base data; read by sw-galen-escort as its last step), Q3 (the
  quest's flags, base data).
- **U** (5):
  - W3: `module unload` is a console command.
  - GA19: Galen is immune to players; his death needs Orko to let the Lost Ones kill him (long, not deterministic) or a GM kill (a
    shortcut).
  - GA20: Orko plays alone (D8 open; SW2 item 3 proven from the code).
  - GA21: at faction 35 nothing fights Galen, and his flags hide the quest while he walks; SW2 item 2 is proven from the code.
  - GA22: a fight on the 4 s run to point 21 is chance; lab point 8 records it if it comes.
- **M without a card** (1): W1, a log read for the lab (6.10).

## 4. Party

- **Orko alone** (`party = ["Orko"]`, `group = false`, no `companion`): the level 60 Orc Warrior, Horde (4.1).
- `.god on` in each Setup (god mode is on in every card).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature 40210`, `.npc aiinfo`, `.npc info`, `.gps`, and
  marked FALLBACKs (`.go xyz` when a walk fails). The accept, the follow, the fights, the run away, the walks and the strongbox are a
  player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac:51`) | For Orko (Horde) | For One (Alliance) |
|---|---|---|---|---|
| Galen Goodward 5391 (40210) | the subject, quest giver | 35, then 495 during the escort | friendly; gives 1393 (`RequiredRaces` 0) | the same |
| the strongbox 32569 (29360) | the quest's ender | GO | usable while 1393 is held | the same |
| Lost Ones 755-762, 1106, 5622 | the escort's enemies | 51 (hostile to players and to 495) | hostile, grey (34-38): they attack Galen, Orko joins those fights | the same |
| Stonard Explorers 862 (38818, 38858) | by points 17-20 | 125 (Horde; hostile 2 = Alliance) | friendly | **hostile**: they attack One within their range, and Galen's assist (GA9) turns him on them |
| Swamp Jaguar 767, Sawtooth Crocolisk 1082 | by the strongbox | 14 / 16 | hostile beasts, grey | the same |

Lead faction: **Orko** (Horde) for both cards. The quest and Galen are neutral (both factions, universal language), so the lead
follows the place: Stonard (Horde) is the town the quest's text and line 1855 name, and the Explorers on the path are Horde. With
One the Explorers by points 17-20 would fight One and Galen would join (a fight the C++ allows, but noise in GA10-GA11's windows).
Rogo would do the same as Orko; Orko is the default Horde lead.

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| sw-galen-lost | `Galens-Escape` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Back | W2, GA1, GA2-GA5, GA18, GA17 | about 6 min (5 of them his respawn) |
| sw-galen-escort | `Galens-Escape` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Help; Path; Credit; Leave; Strongbox | W2, GA1-GA16, Q2 | about 8 min |

One card per subject for both modes: no `-cpp` twin. How each card tells the modes apart: W2 in Setup, `.npc aiinfo` with Galen
selected, the class asserted as a premise and recorded against the run's world. The checks that the rows do not meet today carry a
per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is green); GA1 carries `expect_fail` on every
world naming SW2 item 1 (lifted with the module fix, DECISIONS 2).

Expected:
- sw-galen-lost: green on C++ (GA1 expect-failed). **Red on rows** today at Accept (GA2-GA4: "npcFlags: 2.", "Faction: 35.", no
  1854; GA5 no move), expect-failed on i3 / w1 by R1; Away and Back "nelze posoudit" by their premise. Green after R1.
- sw-galen-escort: green on C++ (GA1 expect-failed). **Red on rows** today at Accept and at Cage (no `go~`), expect-failed by R1;
  Help, Path, Credit, Leave and Strongbox "nelze posoudit" by their premise (Galen walking, 1393 complete). Green on rows after R1.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 0 is per world, so the two runs
share nothing. **Within one world:** the two cards use the same Galen, so they run one after the other: sw-galen-lost first (it ends
with Galen back and read, GA17), then sw-galen-escort (it ends with him gone for 300 s). **No cut into sub-cards:** an escort cannot
start at a later point; sw-galen-escort is one walk, and the lost check is cut out into its own short card.

### 5.1 Card spec

Build them with a generator `test-cases/Swamp-of-Sorrows/sw_cards.py` that copies the helpers of
`test-cases/Redridge-Mountains/rr_cards.py` as they stand (the `.npc aiinfo` read waited for, `trtwatch` for the monster-say and
monster-emote records, the quest accept `trtaccept`, the quest log read, the `.gps` barrier, the marks and the clock `until`s, the
follow, the assist).

Each card's `[card]`:
- `dungeon = "Swamp of Sorrows"`, `family = "sw"`, `suites = ["Swamp of Sorrows"]`, `covers = ["modules/mod-zone-swamp-of-sorrows/"]`;
- `depends` = `core:modules/mod-zone-swamp-of-sorrows/`, the rows update `rows:<stamp of sw-rows>` (once R1 has its dated update),
  and `trt:crates/trt/`;
- `[setup] quests_absent = [1393]`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on i3 /
  w1, SW2 item 1 everywhere) and the lead faction line (Orko, Horde: the quest is neutral, the place is Stonard's, the Explorers on
  the path are Horde);
- `trash = "none"` with the reason: Galen (faction 35) is never in combat at rest, and the one Lost One within 40 yd is GA9's
  subject.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, `.go creature 40210`, wait 8 s; `TargetByName('Galen
  Goodward')` (a frame late, then re-read); premises: he is alive, within 10 yd, not in combat; `.npc info`: "npcFlags: 2." and
  "Faction: 35." (premises); `.npc aiinfo`, the class as the W2 premise; `ClearTarget()`; `.gm off`; then 13 s idle at his side
  with `trtwatch()` armed: GA1 (7124 in the monster-say record; `expect_fail` SW2 item 1). `forbid_err` from Setup.
- **Played where a player can**: the accept by the quest dialog, the follow by `FollowUnit`, the fights by `AssistUnit` +
  `AttackTarget()`, the run away and the walks by trt walk, the strongbox by its own dialog.
- **Every window hangs on a mark set by the act and ends inside its step.**
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors).

Per card (played by Orko, 4.1):
- **sw-galen-lost** (Galen 40210). Lead faction: Orko (Horde), because the quest is neutral and the place is Stonard's.
  - Setup: as above.
  - Accept: `trtwatch()` armed; Orko opens Galen's dialog (target, interact) and accepts 1393 (`trtaccept`), mark acc. Checks: 1854
    within 3 s of acc (GA4); `.gm on`, `.npc info` at acc+1 with him selected: "Faction: 495." (GA3) and "npcFlags: 0." (GA2);
    `.gm off`; his first wire move in acc+2..acc+6 (GA5; the premise of the later steps).
  - Away (premise: Galen moving): at acc+4 Orko runs (trt walk, run mode) to a spot about 150 yd east-south-east of the spawn, away
    from the path (candidate -9780 -3830, lab point 4; `.go xyz` to it as the FALLBACK if the walk fails), mark l at arrival. Checks:
    the quest log's 1393 failed (isComplete -1) in l..l+15, mark f (GA18, D7). Forbid 1393 complete.
  - Back: Orko walks back to the spawn (trt walk; `.go xyz` FALLBACK), then waits there. Checks: wire `seen 5391` in f+290..f+320
    (GA17: back 300 s after he went); `.gm on`, `.npc info` with him selected: "Faction: 35." and "npcFlags: 2." (GA17); `.gm off`;
    no `go~ 37118` line since f (the cage shut). Cleanup (not judged): Orko abandons the failed 1393.
- **sw-galen-escort** (Galen 40210, the Seer 41705, the strongbox 29360). Lead faction: Orko (Horde), the same reason.
  - Setup: as above.
  - Accept: as sw-galen-lost's (GA2-GA5, mark acc).
  - Cage: wire `go~ 37118 state 1 -> 0` in acc+2..acc+5, mark o (GA6); `go~ 37118 state 0 -> 1` in o..o+3.5 (GA7; the delay
    recorded).
  - Help: at o, Orko runs to the Seer 41705 (trt walk to its spot, about 34 yd from Galen at point 0) and attacks it
    (`TargetByName` of the Seer or the Riftseeker that spawned there, `AttackTarget()`), mark a. Checks: wire `attack start by 5391
    on ` in a..a+4 (GA9: the Seer stands beyond Galen's own aggro range; D5); 1628 or 1629 within 3 s of that line (GA8, D4). Orko
    kills the Seer.
  - Path: `FollowUnit('Galen Goodward')`; each time Galen has a victim, `AssistUnit('Galen Goodward')`, `AttackTarget()`; out of
    combat, `FollowUnit` again. Forbid "1393 failed" in the quest log for the whole step (Orko stays within 100 yd). The step ends
    at GA11's mark.
  - Credit: 1855 in the monster-say record within 330 s of acc (FALLBACK window, lab point 1), mark h (GA11, GA10); 2076 in the
    monster-emote record in h..h+2 (GA12); the quest log's 1393 complete by h+3 (GA13, D6); a shot at h+1 of Galen facing Orko.
  - Leave: 1856 in the monster-emote record in h+13..h+19 (GA15); wire `move 5391 run` in h+13..h+19 (GA14); wire `gone 5391` in
    h+16..h+28 (GA16).
  - Strongbox: Orko walks to the strongbox 29360 (trt walk, 149 yd; `.go xyz` beside it as the FALLBACK), clears the beasts by it
    (FALLBACK `.aoedamage` 20 yd: the Sawtooth Crocolisk 1082 wanders into him and its hits interrupt the 5 s Opening 6478, the box
    never opens), opens it (interact) out of combat (premise) and turns 1393 in with its reward (Q2). Checks: the bag scan's count
    of 6828 is 1 (benilla's 1.12 API has no `GetItemCount`); 1393 no longer in the quest log.

## 6. Open checks (the lab, read-only)

Ten points (nine SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2, 3, 5 and 8 decide whether a world can run the cards.

1. The templates as each world has them (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `health_min`, `faction`, `npc_flags`, `unit_flags`, `speed_walk`, `speed_run`, `detection_range`, `ai_name`, `movement_type`, `spell_list_id`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (5391, 761, 762, 862);
   ```
   Expected: as `w0510:6334` (sources list): 5391 faction 35, `npc_flags` 2, `unit_flags` 256, `ai_name` '', `flags_extra`
   1048576, `script_name` 'npc_galen_goodward'; 761 / 762 faction 51 `EventAI`; 862 faction 125.
2. The spawns and the addon (1.2, GA17, GA9):
   ```sql
   SELECT `guid`, `id`, `id2`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `guid` IN (40210, 41705);
   SELECT * FROM `creature_addon` WHERE `guid` = 40210;
   ```
   Expected: 40210 at -9898.53 -3724.63 22.4164, respawn 300 / 300, wander 0; 41705 (761, 762) at -9932.96 -3715.22 22.8054, wander
   0; no addon.
3. The C++ path (GA5-GA16):
   ```sql
   SELECT COUNT(*), MIN(`pointid`), MAX(`pointid`), SUM(`waittime`) FROM `script_waypoint` WHERE `entry` = 5391;
   SELECT `pointid`, `location_x`, `location_y`, `location_z`, `waittime`, `point_comment` FROM `script_waypoint` WHERE `entry` = 5391 AND (`waittime` > 0 OR `pointid` IN (20, 21));
   ```
   Expected: 22, 0, 21, 18000; 0 (3000), 20 (15000) at -10072.9 -3408.92 20.43, 21 (0) at -10108 -3406.05 22.06.
4. Nothing else moves or scripts him (D2-D7, 1.7):
   ```sql
   SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` = 5391;
   SELECT COUNT(*) FROM `creature_movement` WHERE `id` = 40210;
   SELECT `id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` = 5391;
   SELECT `id`, `command` FROM `quest_start_scripts` WHERE `id` = 1393;
   SELECT `id`, `command` FROM `gameobject_scripts` WHERE `id` IN (29360, 29361);
   SELECT COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 5391001 AND 5391099;
   SELECT COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 5391001 AND 5391099;
   SELECT `condition_entry`, `type`, `value1`, `value2`, `flags` FROM `conditions` WHERE `condition_entry` IN (230121, 230126, 230130, 999);
   ```
   Expected: 0, 0, none, none, none, 0, 0 (the R1 range free); 230121 = (62, flags 3), 230126 = (25, 2, 100), 230130 = (25, 1, 0)
   where a shared package is applied (R1 reuses them), 999 = the source not in combat.
5. The quest and its givers (Q1-Q3, GA13):
   ```sql
   SELECT `entry`, `Title`, `Method`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `QuestFlags`, `SpecialFlags`, `PrevQuestId`, `LimitTime`, `StartScript`, `CompleteScript`, `RewItemId1`, `RewItemCount1` FROM `quest_template` WHERE `entry` = 1393;
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` = 1393;
   SELECT `id`, `quest` FROM `gameobject_involvedrelation` WHERE `quest` = 1393;
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` = 1393;
   ```
   Expected: as `w0507:2230` (races 0, flags 2, special flags 2, prev 0, limit 0, start script 0, item 6828 x1); 5391 gives, 32569
   ends, no creature ends it.
6. The texts (GA1, GA4, GA8, GA11, GA12, GA15):
   ```sql
   SELECT `entry`, `male_text`, `chat_type`, `language_id` FROM `broadcast_text` WHERE `entry` IN (1628, 1629, 1854, 1855, 1856, 2076, 7124);
   ```
   Expected: as `bt:49`, language 0; 1856 and 2076 emotes, the rest says.
7. The factions (GA3, GA10, 4.1):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask`, `enemy_faction1`, `friend_faction1` FROM `faction_template` WHERE `id` IN (35, 51, 125, 495);
   ```
   Expected: as `fac:51` and `u0513`: 51 hostile to the player mask (so to Galen at 495); 125 hostile to the Alliance only.
8. The cage and the strongbox (GA6, GA7, Q2):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `state` FROM `gameobject` WHERE `guid` IN (29360, 29361);
   SELECT `entry`, `type`, `name`, `faction`, `flags`, `data0`, `data1`, `data2` FROM `gameobject_template` WHERE `entry` IN (37118, 32569);
   ```
   Expected: as `gob:56` and `w0508:2775`, `:2556`: 37118 door, flags 32, `data2` 196608; 32569 quest giver, lock 43.
9. The Lost Ones and Explorers by the path (GA9, GA10, 4.1):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `wander_distance` FROM `creature` WHERE `map` = 0 AND `id` IN (755, 757, 759, 760, 761, 762, 862, 1106, 5622) AND `position_x` BETWEEN -10130 AND -9880 AND `position_y` BETWEEN -3740 AND -3390;
   ```
   Expected: about 25 Lost Ones within 25 yd of the path (sources list), 41705 the only one within 40 yd of the spawn; Explorers
   38818 and 38858 by points 17-20.
10. Config and log (W1): in each world's last startup log the module line (`ldr:21` on a C++ world; `ldr:17` or none on a rows
   world) and any line naming the script or the path: `grep -n -E "mod-zone-swamp-of-sorrows|npc_galen_goodward|script_waypoint"
   Server.log DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. The walk: Galen's walk speed on the wire, the time from acc to 1855 and the number of fights. The Credit window (330 s) is set
   from the path (406 yd at about 2.5 yd/s, 3 s at point 0) with the fights' margin; widen it from the first C++ run, and set the
   card's timeout (about 600 s) the same way.
2. The accept through the cage: whether Orko can open Galen's dialog with the cage shut (the GO between them), and from how far.
3. The cage's lines: the wire form of the door (`go~ 37118 state 1 -> 0`, `0 -> 1`) and the delay between them (point 0 reached at
   about 1.5 s by `ResetDoorOrButton`, else the door's own 3 s autoclose). Record it; GA7's window is the wider one.
4. The way away: whether the candidate spot -9780 -3830 is reachable on foot through the swamp and 150 yd from Galen when Orko gets
   there; the delay from arrival to the fail (the 5 s check; Galen should be out of combat, the first Lost One is near point 3).
5. The assist: that the Seer 41705 (or the Riftseeker that spawned there) is in Galen's sight from point 0, that Galen's own aggro
   does not reach it first, and the wire form of his attack line.
6. The monster-say and monster-emote records: the texts in the universal language as Orko hears them; whether 1854, said with no
   target, shows the same; the `$n` of 1855 and 2076.
7. The quest log's states: complete (isComplete 1) after point 20, failed (isComplete -1) after the lost check; the strongbox's
   dialog (lock 43: is any key or skill asked?) and the reward.
8. A fight between points 20 and 21: a second 1856 (SW2 item 4) if it comes; the Mudlurker 38896 stands 11.2 yd from point 20 and
   the Muckdweller 2563837 10.0 yd from point 21.
9. `.npc aiinfo`'s class string per world (namespace `mod_zone_swamp_of_sorrows`, MSVC `struct ` prefix) and the EscortAI line the
   C++ prints: set the expect from the first runs.
10. The respawn: `seen 5391` about 300 s after the fail; faction 35 and the flags back.
11. Anything else that comes in: record every `attack start by <entry> on player` that is not Orko's own fight (the Explorers,
    wandering Lost Ones, the beasts by the strongbox).

## 8. Coverage check (Opus, 2026-11-10)

Independent inventory of the module (1 name, 2 hooks, 171 + 22 lines of C++, the README and the conf) against the world rows on
fork/1181dev e091439dc and the escort base.

### 8.1 Every row to its card

Read by a card: W2, GA1, GA2, GA3, GA4, GA5 (both); GA6-GA16 (sw-galen-escort); GA17, GA18 (sw-galen-lost); Q2 (sw-galen-escort).

No card: M: W1 (log read, 6.10); E: Q1, Q3; U: W3, GA19, GA20, GA21, GA22.

### 8.2 Module defects (the SW2 list) and rows defects

SW2 is a fix on a branch off fork/1181dev e091439dc (`fix/sw2`). Item 1 changes behaviour a card reads (GA1); items 2-4 are
gameplay notes that need a decision before any change (A16: the C++ is the reference until proven wrong); items 5-7 change nothing.

1. **Medium.** `sw:122-129`: the periodic line is guarded by `HasEscortState(STATE_ESCORT_NONE)`. `STATE_ESCORT_NONE` is 0
   (`ScriptedEscortAI.h:32`) and `HasEscortState` is `m_uiEscortState & s` (`:90`), so the guard is always false and 7124 ("Help!
   Please, you must help me!") is never said. The intent is plain: an idle Galen calls for help every 6 s. Fix:
   `if (!HasEscortState(STATE_ESCORT_ESCORTING))`. Proven from the code; GA1 reads it (DECISIONS 2).
2. **Low.** `sw:146-149`: the hook calls `Start` first and then sets faction 495 and says 1854 whatever `Start` did. `Start` refuses
   in combat and while already escorting (`ScriptedEscortAI.cpp:470-480`); then Galen keeps faction 495 with no escort until his
   respawn, and 1854 is said again. At faction 35 nothing fights him and his npc flags 0 hide the quest while he walks, so a player
   rarely meets it (a group member's accept of the shared quest is the open case, lab). Fix: set the faction and say the line only
   when the escort runs (`HasEscortState(STATE_ESCORT_ESCORTING)` after `Start`).
3. **Low, group only.** `sw:113` then `swp:44` (15000 at point 20): the credit completes 1393 for the group, and then
   `ScriptedEscortAI.cpp:231-232` counts every member whose quest is no longer incomplete as lost; within the 15 s wait the 5 s
   check fails the escort, `ResetEscort` puts Galen home and he disappears: 1856 and the run to point 21 are lost (the quest stays
   complete). Solo is clean (`:237-240` reads only death and distance; the cards play solo). Fix: give the credit when the path
   ends, or keep the escort alive once the quest is complete. The rows' failure condition reads no quest state, so the rows keep
   the end in a group (D8).
4. **Trivial.** `ScriptedEscortAI.cpp:284-298`: after each fight's return the base calls `WaypointStart` again for the point he is
   heading to, so a fight between points 20 and 21 repeats 1856, and a fight before point 0 re-uses the cage. Fix: remember the
   points already started in the module (a flag for 0 and 21).
5. **Trivial.** `sw:120-136`: `UpdateEscortAI` overrides the base and does not call it (`ScriptedEscortAI.cpp:351-369`), so the
   base's pull of the nearest hostile onto a passive escortee and the spell list never run. No effect for Galen (the Lost Ones are
   aggressive, `spell_list_id` 0). Fix: none needed; a comment.
6. **Doc.** `sw:21`: `SDCategory: Swap of Sorrows`; `sw:147-148`: a commented-out `setFaction` and the comment `//231 //250`. Fix:
   the name, drop the dead lines.
7. **Doc.** `readme:13-15`: "the core gives the creatures their `ai_name`". Galen's `ai_name` is '' (`AggressorAI`) and nothing
   else scripts 1393, so an unloaded module leaves quest 1393 impossible. Fix: say so, and name R1 once it exists.

Rows defects: **1**, in one rows wip package `sw-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). The ids:
**5391001-5391099** (entry * 1000 + n, as Stonetalon's 4276001-4276099; free in every file of `sql/`), the map event **5391020**,
the quest start script **1393**; every id stays at or below 16777215 (`generic_scripts.id` / `condition_entry` are mediumint). One
dated update in `sql/database_updates/world/` (the next free stamp at build time, after 20261110180000), a copy in
`sql/d6/swamp_of_sorrows_as_rows.sql` and its restore file; each id deleted before it is inserted, each statement guarded by
`WHERE EXISTS (... entry 5391 AND script_name = 'npc_galen_goodward')`, the shared conditions by `INSERT IGNORE`. Described here in
prose; the SQL is the wip step's. The model is `sql/d6/redridge_mountains_as_rows.sql` (an escort started by a quest accept).

- **R1 (high): the escort has no rows** (D2-D7; D1 with the module fix; D8 per its decision). The package:
  1. Galen 5391 gets `ai_name` 'EventAI' (inert on a C++ world, 1.7).
  2. Quest 1393 gets `StartScript` 1393. Its `quest_start_scripts` 1393: first, end the script on the shared 230121 ("the C++
     runs") and if map event 5391020 already runs (a MAP_EVENT_ACTIVE 36 condition); then npc flags: remove the quest giver flag
     (MODIFY_FLAGS 4); faction 495 with the restore at respawn (SET_FACTION 22, `datalong2` 1); text 1854 (TALK 0, no target);
     START_MAP_EVENT 61 5391020 (no time limit, as `LimitTime` is 0) with the failure condition "Galen dead, or the starter dead or
     beyond 100 yd while Galen is out of combat" (an OR of 230130 and an AND of 230126 with 999, as Redridge's 3490030 / 3490031)
     and a failure script; walk (SET_RUN 25 0); START_WAYPOINTS 60 on his own `creature_movement_template`, 2.5 s initial delay;
     at +2.5 s OPEN_DOOR 11 on the cage 29361 (GA6).
  3. `creature_movement_template` 5391: the 22 points of `swp:44` copied as points 1-22 (so the inform key, the point less one, is
     the C++ point id), waits 3000 at 1 and 15000 at 21.
  4. The points' events (EventAI MOVEMENT_INFORM 29, waypoint motion, under condition MAP_EVENT_ACTIVE 5391020): key 0: the cage
     shut (CLOSE_DOOR 12 or RESET_DOOR_OR_BUTTON 87 on 29361, GA7). Key 20: TURN_TO 35 the player, text 1855 to the player, text
     2076 to the player, QUEST_EXPLORED 7 for 1393 with `datalong3` 2 (`GroupEventHappens`, GA13), SET_RUN 25 1; 15 s later (a
     delayed step or START_SCRIPT 39): text 1856 (GA15). Key 21: the quest giver flag back (MODIFY_FLAGS 4), END_MAP_EVENT 62 in
     success, DESPAWN 18 (back after his 300 s respawn with faction 35, GA17).
  5. The fight line: AGGRO 4 on 5391 under MAP_EVENT_ACTIVE 5391020: text 1628 to the attacker or 1629 (one of two at random,
     GA8).
  6. The assist (D5): a repeating timer event on 5391 under MAP_EVENT_ACTIVE 5391020, out of combat, every 1 s: ASSIST_UNIT 72 with
     the escort's player as target (`ScriptCommands.cpp:3121-3150`: Galen attacks the player's attacker within 40 yd). Wip checks:
     the map event's target as the step's target; the first swing within GA9's 4 s window.
  7. The failure script: FAIL_QUEST 70 for 1393 (`GroupEventFailHappens`, the group as the C++), the quest giver flag back, he
     disappears (the C++ `ResetEscort` puts him home first; a despawn and respawn at the spawn give the same).
  8. With the SW2 item 1 fix only (DECISIONS 2): TIMER_OOC 1 on 5391 every 6 s, under NOT MAP_EVENT_ACTIVE 5391020: text 7124
     (GA1).
  9. Wip checks: whether the waypoint movement resumes after a fight (GA10).
  - Not copied: the in-combat pause of the lost check beyond condition 999, the group-wide "all lost" rule (D8), SW2 items 2-4 (the
    rows have no refused start, give the credit as the C++ but keep the end in a group, and say 1856 once).
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI`; sw-galen-lost and sw-galen-escort turn green with the same
  windows and their R1 `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | GA1 on no 7124 (every world today); GA2 / GA3 on "npcFlags: 2." / "Faction: 35." (rows today); GA4 on no 1854; GA5 on no move; GA6 / GA7 on no door line; GA8 on no fight line; GA9 on no attack by Galen; GA11-GA15 on a missing text, run or quest state (rows today: 1393 never completes); GA16 on no `gone`; GA18 on a quest not failed; GA17 on no respawn or the wrong faction / flags; Q2 on no item |
| 2. GM-set vs played | (the character: 4.1) played: the accept, the run to the Seer and its kill, the follow, the fights, the run away, the walks, the strongbox; GM-set: the hop, god mode, the reads, the `.go xyz` FALLBACKs |
| 3. places a player cannot reach | none: the Fallow Sanctuary, the path and the camp are open swamp; the hop replaces a ride to the cage |
| 4. which world | `.npc aiinfo` class of Galen (W2) in each card's Setup |
| 5. shortcut kills | none: the Lost Ones on the path die to Orko's and Galen's hits; no `.aoedamage` (no trash clear needed) |
| 6. anchored windows | `acc`, `o` (the cage's open line), `a` (Orko's attack), `h`, `l`, `f`, each set by the act and inside its step |
| 7. scaled | none (the full walk is played; about 3 min) |
| 8. what the card does not see | the E and U rows (section 3); his facing (a shot); SW2 items 2-7 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ (a "Script not found" line on a rows world is the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-swamp-of-sorrows/`, `rows:<stamp of sw-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, `.god on`, the W2 read, the idle 13 s for GA1; the quest by its own dialog; no clear (the Seer is GA9's subject) |
| 12. the lead's faction | Orko (Horde): the quest is neutral; Stonard and the Explorers on the path are Horde (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead faction.
   - Default: **Orko** (Horde) for both cards: the quest and Galen are neutral, the place (Stonard, the Explorers by points 17-20)
     is Horde.
   - Alternative: One (Alliance); the Explorers 38818 / 38858 attack him by points 17-20 and Galen joins those fights (GA9), so
     the Credit window and the fight count grow; record it, no defect.
2. The dead periodic line (SW2 item 1, D1).
   - Default: fix the module (`!HasEscortState(STATE_ESCORT_ESCORTING)`), R1 carries the 6 s timer event with the fix, and GA1 reads
     7124 in Setup; until the fix is in a world, GA1 carries `expect_fail` there naming SW2 item 1.
   - Alternative: keep the C++ as it is (never said); GA1 becomes a forbid of 7124 in Setup on every world, R1 adds no timer; the
     fix later flips both.
3. The way away in sw-galen-lost.
   - Default: Orko runs away on foot (played) to a spot 150 yd off the path; `.go xyz` to it as the FALLBACK, recorded.
   - Alternative: `.go xyz` at acc+4 as fe-shay-lost and rr-keeshan-lost (deterministic, GM).
4. GA9's subject.
   - Default: the Seer 41705 at 34 yd from point 0, attacked by Orko during Galen's 3 s at point 0 (no trash clear; the Seer is
     the only Lost One within 40 yd).
   - Alternative: no assist check (GA9 U, D5 open as in Redridge's KE15); the Setup then clears the Seer with `.aoedamage`.
5. The rows' assist breadth (D5).
   - Default: R1 assists only the escort's player (ASSIST_UNIT on the map event's target); the C++ helps any player within 40 yd,
     a difference no solo card sees; recorded, accepted in R1's header.
   - Alternative: a per-player scan in a new core command; not worth it for one escortee.
6. The lost check's shape on rows (D8).
   - Default: the map event's failure condition on the starter alone, out of combat by condition 999, as the Redridge package; the
     group case is a U row (GA20), D8 stays open with no card.
   - Alternative: a new core condition "every online group member of the starter dead or beyond N yd" (shared with Redridge D7).
7. SW2 items 2-4 (the refused start, the group credit, the repeated 1856).
   - Default: notes; the cards play solo and never meet them.
   - Alternative: fix the module and copy each fix to the rows in the same package.

## Counts

28 mechanic rows: M 20, E 3, U 5. 19 of the 20 M are read by a card; W1 has none (a log read). Q2 (E) is read too.

| Class | Rows |
|---|---|
| M (20) | W1, W2, GA1, GA2, GA3, GA4, GA5, GA6, GA7, GA8, GA9, GA10, GA11, GA12, GA13, GA14, GA15, GA16, GA17, GA18 |
| E (3) | Q1, Q2, Q3 |
| U (5) | W3, GA19, GA20, GA21, GA22 |

D: 10:

| Class | Count | D |
|---|---|---|
| open | 1 | D8 |
| module wrong | 1 | D1 |
| rows wrong | 6 | D2, D3, D4, D5, D6, D7 |
| accepted | 0 | |
| equal on both | 2 | D9, D10 |

SW2: 7 items: medium 1 (item 1), low 2 (items 2, 3), trivial 2 (items 4, 5), doc 2 (items 6, 7). Rows defects: 1 (R1 high). Rows
wip: **needed** (R1, one package `sw-rows`, ids 5391001-5391099, map event 5391020, quest start script 1393).

Old cards: none touch the module (the hits are other ids; section 2).

Open checks: 10 (6.1-6.10).

New cards: 2, both led by Orko (Horde):

| Folder | Cards |
|---|---|
| `Galens-Escape` | sw-galen-lost, sw-galen-escort |
