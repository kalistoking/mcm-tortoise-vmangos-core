# Hillsbrad Foothills (map 0, zone 267): the audit sheet

Opus 5.5, 2026-11-10 (backlog EPIC10.39, step 1: the coverage check). Same structure as `test-cases/Swamp-of-Sorrows/SHEET.md`; the
precedent for a module that scripts **game objects** (no creature AI to print, so no in-game world proof) is
`test-cases/Tirisfal-Glades/SHEET.md`. the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the
flat cards; measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is
proven wrong, A16). Row ids (DR4, HG2 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences
of section 1.6.

It covers the whole module `modules/mod-zone-hillsbrad-foothills`: **two** registered names (`hb:163-178`), each a game object with
a GO AI (`GOGetAI`) and a quest-reward hook (`pQuestRewardedGO`):
- `go_dusty_rug` (the Dusty Rug 1728 in the Tarren Mill house, the ender of the Horde quest 524 "Elixir of Agony"). The hook
  (`hb:156-161`) starts the AI's event (`hb:139-150`): the hidden Tainted Keg 1729 is shown for 120 s; 2 s later every living
  Captured Farmer 2284 within 30 yd walks to the keg; 4.5 s later the first of them kneels; 2 s later the Tainted Keg Smoke 1730
  rises over the keg for 120 s, the kneeling farmer stands and every farmer of the event falls dead; 20 s later the event may run
  again (`hb:72-136`).
- `go_helcular_s_grave` (Helcular's Grave 1767 in the Southshore graveyard, the ender of the Horde quest 553 "Helcular's Revenge").
  The hook (`hb:41-52`) summons Helcular's Remains 2433 by the grave unless the Helcular it summoned before still exists
  (`hb:17-35`). Helcular himself is base data: `EventAI` (a spawn yell and spell, aggro and combat lines, his puppets) and a 17-point
  path (`creature_movement_template` 2433), the same on every world.

With them, the base data those hooks lean on: the four GO templates and three spawns, the three farmers, Helcular's template and
rows, quests 524 and 553 with their givers and enders, the texts and the factions, and the core's reward path
(`Player::RewardQuest`, which skips a quest's `CompleteScript` when a script hook handled the reward).

**Count:** 30 mechanic rows: M 11, E 9, U 10 (10 of the 11 M read by a new card; W1 is a log read for the lab). **Cards: 2** new (`hb-`
prefix, none exist): hb-dusty-rug and hb-helcular. **Old cards: none** touch the module, so none is removed or rewritten (section
2). **Rows today** (fork/1181dev **2b428be83**, the base world and every dated update): quests 524 and 553 have `CompleteScript` 0,
and nothing names 1728, 1729, 1730, 1767, 2284, 2433, 20800, 30031 or 17015 in `quest_end_scripts`, `gameobject_scripts`,
`generic_scripts`, `sql/d6` or `sql/wip_updates`. On a rows world both quests are rewarded normally and **nothing else happens**: no
keg, no farmers' walk or deaths, no smoke, no Helcular. **A rows wip package is needed** (R1, section 8.2; the quest end scripts
**524** and **553**, free ids **1728001-1728099** and **1767001-1767099**). **D: 10** (rows wrong 2, module wrong 2, accepted 4,
equal on both 2, open 0). **Module defects (8.2): 7 items** (medium 1, low 2, trivial 2, doc 2). **Rows defects: 1** (R1 high: the
two events have no rows). **Lead faction (4.1):** both cards play **Orko**, the level 60 Orc Warrior (Horde, alone): both quests
are Horde only (`RequiredRaces` 434), their givers are the Forsaken of Tarren Mill (faction 68), and Helcular (faction 83) is
friendly to the Horde and hostile to the Alliance. One cannot take either quest.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-hillsbrad-foothills/` on fork/1181dev **2b428be83** (the module's last commit **bfc12d0a1**), read by
  `git show`. This worktree is tc/hb-sheet off fork tc/cards-new-way b9eb0ec42; its copy of `src/hillsbrad_foothills.cpp` is the
  same, and its loader and README differ in comments only (4 lines). 180 + 22 lines of C++, the README and the conf:
  - `hb` = `src/hillsbrad_foothills.cpp` (180):
    - header `hb:1-9`: "Nostalrius *Alita: j'inaugure ce fichier!" and an empty ContentData (no SD lines); `namespace
      mod_zone_hillsbrad_foothills` `hb:13`.
    - `struct go_helcular_s_graveAI : GameObjectAI` `hb:17-35`: `uint64 guid_helcular` (0 at creation, `hb:21-23`);
      `CheckHelcularSpawned` `hb:25-30`: true when `me->GetMap()->GetCreature(guid_helcular)` finds him (alive **or a corpse**; the
      local `pHelcular` is unused); `SetHelcularGuid` `hb:31-34`. `GetAIgo_helcular_s_grave` `hb:36-39`.
    - `QuestRewarded_go_helcular_s_grave` `hb:41-52`: if the AI is the grave's and no Helcular is found,
      `pGo->SummonCreature(2433, -741.982, -621.186, 18.3853, 2.05043, TEMPSUMMON_DEAD_DESPAWN, 0)` (`hb:47`) and keep his guid;
      `return true` always, for any quest.
    - the enum `hb:54-60`: `NPC_CAPTURED_FARMER` 2284, `GO_TAINTED_KEG` 1729, `GO_TAINTED_KEG_SMOKE` 1730.
    - `struct go_dusty_rugAI : GameObjectAI` `hb:61-151`: `timer`, `GuidList Farmers`, `step` (0 idle).
      - `UpdateAI` `hb:72-136`, one step each time the timer runs out:
        - step 1 `hb:81-99`: the keg within 10 yd of the rug (`FindNearestGameObject`, which finds a hidden GO too:
          `GridNotifiers.h:717-729` checks no `isSpawned`); every **living** 2284 within 30 yd (`GetCreatureListWithEntryInGrid`)
          goes into `Farmers` and gets `MovePoint(1, the keg's contact point, MOVE_PATHFINDING)`; timer 4500. `float fX, fY, fZ`
          are declared in the case with no braces (`hb:81`).
        - step 2 `hb:100-105`: `Farmers.front()` kneels (`UNIT_STAND_STATE_KNEEL`); timer 2000. **No check that the list is
          not empty** (8.2 item 1).
        - step 3 `hb:106-126`: the keg's position -> `SummonGameObject(1730, x, y, z + 1, ..., 120)` (`hb:111`, a new
          `fX, fY, fZ` shadows step 1's); `Farmers.front()` stands (again unchecked, `hb:113`); then every farmer of the list
          `DealDamage(itself, its health)` and is popped (`hb:116-122`); timer 20000.
        - step 4 `hb:127-130`: idle again.
      - `StartEvent` `hb:139-150`: returns if a step runs (the lock); step 1, timer 2000; the keg within 10 yd gets
        `SetRespawnTime(120)` and `Refresh()` (shown now, for 120 s). `GetAIgo_dusty_rug` `hb:152-155`.
    - `QuestRewarded_go_dusty_rug` `hb:156-161`: `StartEvent`, `return true` always, for any quest.
    - `AddSC_hillsbrad_foothills` `hb:163-178`: `go_helcular_s_grave` (`hb:167-171`) and `go_dusty_rug` (`hb:173-177`), each
      `GOGetAI` + `pQuestRewardedGO`.
  - `ldr` = `src/mod_zone_hillsbrad_foothills_loader.cpp` (22): the conf read `ldr:15`, the disabled line `ldr:17`
    ("[mod-zone-hillsbrad-foothills] disabled by mod-zone-hillsbrad-foothills.Enable -- no script registered"), `AddSC` `ldr:20`,
    the loaded line `ldr:21` ("[mod-zone-hillsbrad-foothills] Hillsbrad Foothills's scripts registered from the module").
  - `conf` = `conf/mod-zone-hillsbrad-foothills.conf.dist` (12): `Enable = 1` (`conf:12`).
  - `readme` = `README.md` (17): `readme:14-15` "the names find no script, and the core gives the creatures their `ai_name`" (8.2
    item 7).
- **Core** (the same tree):
  - `Player.cpp:15289-15302`: `RewardQuest` sets `handled = false`, asks `sScriptMgr.OnQuestRewarded` for the ender (a GO at
    `:15296-15297`), and starts `sQuestEndScripts` only `if (!handled && pQuest->GetQuestCompleteScript() != 0)` (`:15301-15302`).
    Both hooks return true, so **a rows `CompleteScript` is skipped on a C++ world by the core itself** (1.7).
  - `ScriptMgr.cpp:4947` `OnQuestRewarded(Player*, GameObject*, Quest const*)` -> `pQuestRewardedGO`; `ScriptMgr.cpp:4495`
    `GetGameObjectAI`.
  - `GameObject.cpp:181-182`, `:213-217` (the GO AI made at `AddToWorld`), `:411-413` (`UpdateAI` each GO update), `:822-829`
    (`Refresh`), `:1105-1140` (a negative `spawntimesecs`: not spawned by default, delay = -spawntime), `:480-521` (a GO not
    spawned by default goes when its respawn time is up); `GameObject.h:738-752` (`SetRespawnTime`, `isSpawned`).
  - `Object.cpp:2274` `SummonGameObject` (a GO summoner: not spawned by default, gone after its respawn time); `Object.cpp:2206`
    `SummonCreature`; `Object.h:93` `TEMPSUMMON_DEAD_DESPAWN` 7, `TemporarySummon.cpp:92-100` (unsummoned only when the corpse
    is gone), `Object.h:130-140` (`IsRespawnableTempSummonType`: not this type); `Creature.cpp:568` (a summon takes the
    template's `movement_type`).
  - `PointMovementGenerator.cpp:43-46`: `MovePoint` sets the gait only with `MOVE_WALK_MODE` / `MOVE_RUN_MODE`; the rug passes
    neither, so the farmers keep their own walk state (lab point 3).
  - `Commands.cpp:4103` `.quest add` (`CanAddQuest` checks room, not the chain; gives the source item, completes the quest if it
    can), `:4151` `.quest remove` (status none, not rewarded: the quest can be done again), `:4299` `.quest complete`
    (`FullQuestComplete`, `Player.cpp:15048`: the required items and credits); `:9723` `.gobject info` (state, loot state, "Not
    spawned. Respawns in ..."; **no AI or script line**); `:10831-10898` `.npc delete` (a temporary summon is `UnSummon`ed,
    `:10889-10891`, no database row touched).
  - `ScriptCommands.cpp:518-575` `SCRIPT_COMMAND_TEMP_SUMMON_CREATURE` (the unique check counts the dead only for a respawnable
    type, `:556`); `ScriptMgr.h` command ids: RESPAWN_GAMEOBJECT 9 (`:118`), TEMP_SUMMON_CREATURE 10 (`:122`), STAND_STATE 28
    (`:191`), TERMINATE_SCRIPT 31 (`:198`), DEAL_DAMAGE 48 (`:246`), SUMMON_OBJECT 76 (`:349`).
- **World data** (fork/1181dev 2b428be83, `sql/`):
  - `w0508` = `database_updates/world/20260508192404_world.sql` (`gameobject_template`): 1728 'Dusty Rug' (`:337`, type 2
    quest giver, display 159, faction 2, flags 4, `script_name` 'go_dusty_rug'); 1729 'Tainted Keg' (`:338`, type 5 generic,
    display 32); 1730 'Tainted Keg Smoke' (`:339`, type 5, display 431); 1767 "Helcular's Grave" (`:365`, type 2, display 193,
    faction 2, flags 4, 'go_helcular_s_grave').
  - `gob` = `base/tw_world_gameobject.sql`: the rug 20800 at 0.490093 -943.409 61.9385 o 1.0821, respawn 10 (`gob:56`); the keg
    30031 at 0.437117 -942.794 61.9384, `spawntimesecs` **-6** (hidden by default; 0.62 yd from the rug); the grave 17015 at
    -738.663 -621.415 18.6241 o 3.14159, respawn 10; the three flames of 553: 1768 (20779, -198.6 -337.8 72.9), 1769 (20780,
    -166.4 -342.9 53.5), 1770 (31334, 263.4 -267.7 145.0, `gob:57`).
  - `w0507` = `database_updates/world/20260507165648_world.sql` (`quest_template`):
    - 524 'Elixir of Agony' (`:1497`): zone 267, min level 24, level 30, races 434 (Horde), `PrevQuestId` 517, source item 3520,
      required item 3520 x1, reputation 68 +200, `StartScript` 0, `CompleteScript` 0. "Place the Tainted Keg on the rug for the
      captured farmers."
    - 553 "Helcular's Revenge" (`:1524`): zone 267, min level 29, level 33, races 434, `PrevQuestId` 552, source item 3710 (the
      rod), required item 3710 x1, the three flames 1768 / 1769 / 1770 as GO credits by the cast of 1538 "Charging", scripts 0.
      "Charge the rod at the three flames, then drive it into Helcular's grave in Southshore."
  - `w0507b` = `database_updates/world/20260507184157_world.sql`: `gameobject_involvedrelation` (1728, 524) `:12162` and (1767,
    553) `:12219` (each GO ends only that quest); `creature_questrelation` 2216 gives 524 (`:6862`), 2429 gives 552 and 553
    (`:6920-6921`).
  - `w0510` = `database_updates/world/20260510092659_world.sql` (`creature_template`): 2216 Apothecary Lydon (`:3861`, 35,
    faction 68); 2284 Captured Farmer (`:3915`, level 4, 95 hp, faction 35, `ai_name` ''); 2429 Novice Thaivand (`:4034`, 30,
    faction 68); 2433 Helcular's Remains (`:4038`, 44 elite, 4706 hp, faction 83, `npc_flags` 2, undead, `ai_name` 'EventAI',
    `movement_type` 2, detection 20, `script_name` ''). No later dated update changes them.
  - `cre` = `base/tw_world_creature.sql`: the farmers 15891 (0.3503 -946.004, 2.6 yd from the rug), 15892 (-7.6096 -943.344,
    8.1 yd), 15893 (-0.7635 -938.919, 4.7 yd), respawn 300, no wander; Lydon 15301 (44.5 yd from the rug); Thaivand 15290 (39.4
    yd); **no `creature` row of 2433** (a summon only).
  - `cev` / `cas` = `base/tw_world_creature_ai_events.sql:52` / `base/tw_world_creature_ai_scripts.sql:58`: 243301 (spawned:
    TALK one of 604 / 602 / 603, cast 3390 "Helcular's Spawn"), 243302 (in combat, 5-10 s then every 10-140 s: say 601, cast 4950
    "Summon Helcular's Puppets", three 2946), 243303 (aggro, 10 %: say 599).
  - `cmt` = `base/tw_world_creature_movement_template.sql:46`: 2433, 17 points from -747.137 -605.765 north to -741.98 -575.80 /
    -725.2 -581.7 and back, 2000 ms at points 2-17; 165 yd a round, at most 47.3 yd from the grave.
  - `bt` = `base/tw_world_broadcast_text.sql:49` (language 0): 599 "I rise from the grave to take my revenge!" (say), 601 "The
    undead shall feast on your soul, $n." (say), 602 "I have risen!" (yell, emote 1), 603 "Revenge shall be mine at last!" (yell),
    604 "Southshore shall pay in blood!" (yell).
  - `fac` = `base/tw_world_faction_template.sql:51` (83 updated in `20260513084003_world.sql:632`): 2 (the GOs), 35 (friendly to
    all), 68 (Horde), 83 (Horde-friendly, hostile to the Alliance), 11 (Southshore guards: hostile to the Horde and monsters), 12
    (Alliance townsfolk).
  - spells (`base/tw_world_spell_template.sql`): 1538 (`:1337`), 3390 (`:2740`), 4950 (`:4150`).

## 1. Inventory

### 1.1 Units, objects, texts, quests (map 0)

| Entry | Name | Facts | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 1728 (GO) | Dusty Rug | quest giver GO, ends 524 (`w0508:337`, `w0507b:12162`) | 20800 (`gob:56`), Tarren Mill house | `go_dusty_rugAI` + reward hook | none (no script) |
| 1729 (GO) | Tainted Keg | generic, hidden by default (`spawntimesecs` -6) | 30031, 0.62 yd from the rug | shown 120 s by the rug | stays hidden (R1) |
| 1730 (GO) | Tainted Keg Smoke | generic, display 431 | none: summoned for 120 s | summoned by the rug | never (R1) |
| 2284 | Captured Farmer | 4, 95 hp, faction 35 (`w0510:3915`) | 15891, 15892, 15893 (`cre`, respawn 300) | walk, kneel, die by the rug | stand (R1) |
| 1767 (GO) | Helcular's Grave | quest giver GO, ends 553 (`w0508:365`, `w0507b:12219`) | 17015, Southshore graveyard | `go_helcular_s_graveAI` + reward hook | none (no script) |
| 2433 | Helcular's Remains | 44 elite, 4706 hp, faction 83, EventAI, path 2433 (`w0510:4038`) | none: summoned 3.3 yd from the grave | EventAI (base) | never summoned (R1) |
| 599, 601-604 (texts) | Helcular's lines | universal (`bt:49`) | | EventAI's | the same once he exists |
| 524 (quest) | Elixir of Agony | Horde, from Lydon 2216 after 517 (`w0507:1497`) | | ended at the rug | the same, no event |
| 553 (quest) | Helcular's Revenge | Horde, from Thaivand 2429 after 552 (`w0507:1524`) | | ended at the grave | the same, no Helcular |

No other creature, gameobject, areatrigger, event or spell of the zone is named by the module. The flames 1768-1770, the rod 3710,
the keg item 3520 and the spells 1538 / 3390 / 4950 / 2946 are base data that the cards meet only as premises.

### 1.2 The way in

- **The rug (hb-dusty-rug):** `.go xyz 2.5 -941.5 61.94 0` puts Orko inside the Tarren Mill house, 2.5 yd from the rug and clear of
  the farmers (15891 stands 2.6 yd south of the rug). Around it within 60 yd: Monika Sengutz 5.8 yd, Innkeeper Shay 6.6 yd, Tarren
  Mill Deathguards 2405 (faction 71, Horde) at 12-23 yd, Winter Revelers 15760 at 14-16 yd (seasonal), other Forsaken (68). Nothing
  is hostile to Orko; no trash clear.
- **The grave (hb-helcular):** `.go xyz -735.5 -621.4 18.62 0` puts Orko 3.2 yd east of the grave (Helcular rises 3.3 yd west of
  it). Southshore is Alliance: the guards 2386 (faction 11, level 55, wander 3-5) stand 49.6 / 56.8 / 57.1 yd off, Merideth Carlson
  (12) 48.4 yd, the Spirit Healer 34.3 yd, critters nearer. At level 60 Orko is out of the guards' reach at 50 yd; `.god on`
  covers a wanderer (lab point 11).
- **The quests:** both are the ends of Horde chains (517 -> 524 at Lydon; 552 -> 553 at Thaivand, plus the rod charged at three
  flames 140-1000 yd apart). The chains are base data, not the module's: each card takes its quest by FALLBACK `.quest add` (524:
  the source item 3520 is the required item, so the quest is complete at once) or `.quest add` + `.quest complete` (553: the rod
  and the three flame credits), as `test-cases/Tirisfal-Glades` and `test-cases/Stratholme` (`st-baron-run`). The **turn-in is
  played**: Orko right-clicks the GO and completes the quest in its dialog.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); "Script not found" lines for `go_dusty_rug` and `go_helcular_s_grave` | the world log at start: a log read for the lab (6.10) | M | n/a | none (the run starts after the world's start) |
| W2 | the reads that could tell the worlds apart | the events themselves (DR1-DR8, HG1-HG3) | none today; the same once R1 is in | `.gobject info 30031` / `17015` in Setup, recorded; **not** a world proof (it prints no AI or script, `Commands.cpp:9723`); the run's world (i1 / i2 / w2 vs i3 / w1) names the mode | M | = (after R1) | both (Setup) |
| W3 | the module unloaded while running | a rug event under way finishes (its GO AI stays); the hooks leave the script map | the rows from the next turn-in (`handled` false, 1.7) | none: `module unload` is a console command, not a player's act | U | D10 | none |

### 1.4 The Dusty Rug and the farmers, "DR" (quest 524; t = the turn-in)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DR1 | at t the hidden keg is shown, for 120 s | `hb:139-150`, `GameObject.h:738-752`, `GameObject.cpp:822-829` | **none**: the keg stays hidden (R1) | Setup: `.gobject info 30031` "Not spawned." (premise); wire `go+ 1729 state ` at 0.4 -942.8 in t..t+2 | M | D1 | hb-dusty-rug |
| DR2 | at t+2 every living farmer within 30 yd walks to the keg (its contact point, pathfinding) | `hb:81-99`, `PointMovementGenerator.cpp:43-46` | none (R1) | wire `move 2284 ` lines, at least 3, in t+1.5..t+5, each ending within 2 yd of 0.4 -942.8 (lab point 3) | M | D1, D6 | hb-dusty-rug |
| DR3 | at t+6.5 the first farmer of the list kneels | `hb:100-105` | none (R1) | a shot at t+7.5: one farmer kneeling at the keg (the wire has no stand-state line, as `test-cases/Deadmines` S9) | E | D1, D5 | hb-dusty-rug |
| DR4 | at t+8.5 the smoke rises at the keg, 1 yd up, for 120 s | `hb:107-112`, `Object.cpp:2274` | none (R1) | wire `go+ 1730 state ` at 0.4 -942.8 in t+8..t+11 (premise for DR6's window) | M | D1 | hb-dusty-rug |
| DR5 | at t+8.5 the kneeling farmer stands | `hb:113-114` | none (R1) | none: in the same tick he dies (DR6); a corpse lies, no eye sees the stand | U | D1 | none |
| DR6 | at t+8.5 every farmer of the event falls dead (its own full-health `DealDamage`) | `hb:115-122` | none (R1) | wire `hp- 2284 0/95` lines, 3, in t+8..t+11; forbid `hp- 2284` in t..t+8 (they die only with the smoke) | M | D1 | hb-dusty-rug |
| DR7 | at t+120 the keg is hidden again | `SetRespawnTime(120)` `hb:145-149`, `GameObject.cpp:480-521` | none (R1: hidden after 120 s too) | wire `go- 1729` in t+115..t+126 (lab point 2) | M | D1 | hb-dusty-rug |
| DR8 | at t+128.5 the smoke is gone | the summon's 120 s (`hb:111`, `Object.cpp:2274`) | none (R1) | wire `go- 1730` in t+123..t+135 (lab point 5) | M | D1 | hb-dusty-rug |
| DR9 | the lock: a turn-in from t to t+28.5 starts nothing | `hb:141-142` (`step` non-zero until step 4) | R1: a condition lock (D3) | none: a second turn-in needs `.quest remove` / `add` and meets dead farmers; if the lock failed, the world would take DR10's undefined path. Proven from the code | U | D3 | none |
| DR10 | a turn-in after the lock while the farmers are dead (up to 300 s after an event), or with none within 30 yd: `front()` on an empty list | `hb:101`, `hb:113` (8.2 item 1) | R1: the script ends when the farmer 15891 is dead | none: undefined behaviour, never played on a world (8.2 item 1) | U | D4 | none |
| DR11 | the farmers respawn 300 s after their deaths | base (`cre`, respawn 300) | the same | none judged: the next run's Setup waits for three living farmers (premise) | E | = | none |
| DR12 | any quest rewarded at the rug starts the event (no quest check) | `hb:156-161` (8.2 item 2) | R1 hangs on quest 524's `CompleteScript` only | none: 524 is the only quest the rug ends (`w0507b:12162`) | U | = | none |

### 1.5 Helcular's grave, "HG" (quest 553; t = the turn-in)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HG1 | at t Helcular's Remains 2433 rises at -741.982 -621.186 18.3853 o 2.05043 (3.3 yd west of the grave), no despawn timer | `hb:41-52`, `hb:47` | **none** (R1) | Setup: no `seen 2433` within 8 s of the hop (premise; FALLBACK `.npc delete` on a leftover); wire `seen 2433 hp 4706/4706 at -742.0 -621.2` in t..t+3 | M | D2 | hb-helcular |
| HG2 | while the Helcular it summoned exists, a turn-in summons none | `hb:25-30`, `hb:45` | R1: the summon's unique check (living only, D7) | Again: a second turn-in at t2 (about t+20); no second `seen 2433` line from t to t2+10 (count 1) | M | D2 | hb-helcular |
| HG3 | he stays: no timer, gone only when his corpse is gone | `TEMPSUMMON_DEAD_DESPAWN`, 0 (`hb:47`, `TemporarySummon.cpp:92-100`; 8.2 item 3) | R1: the same type, no timer | Again: no `gone 2433` from t to t2+10 (Orko stays within 60 yd of his path) | M | D2 | hb-helcular |
| HG4 | his corpse still counts: no new Helcular until it is gone | `hb:27` (`GetCreature` without `IsAlive`) | R1 counts the living only (`ScriptCommands.cpp:556`, `Object.h:130-140`) | none: he is friendly to the Horde (83); his death needs an Alliance killer or a GM kill (a shortcut) | U | D7 | none |
| HG5 | the guid lives in the GO's AI: a grid unload or a re-created grave forgets him, and a turn-in summons a second | `hb:21-23`, `GameObject.cpp:213-217` | R1's unique search finds the living one whatever the GO | none: a grid unload is not a player's act (8.2 item 3) | U | D8 | none |
| HG6 | any quest rewarded at the grave summons him (no quest check) | `hb:41-52` (8.2 item 2) | R1 on 553's `CompleteScript` only | none: 553 is the only quest the grave ends (`w0507b:12219`) | U | = | none |

### 1.6 Helcular's own rows, "HR" (base `EventAI` and path, the same on every world)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HR1 | at his spawn he yells one of 602 / 603 / 604 and casts 3390 "Helcular's Spawn" | base `cev:52` 243301, `cas:58` | the same (once R1 summons him) | Rise: the monster-yell record holds 602, 603 or 604 in t..t+3; wire `spell 3390 by 2433` in t..t+3 | E | = | hb-helcular |
| HR2 | he walks his 17-point path (2 s at points 2-17), round and round | base `cmt:46`, `movement_type` 2 (`Creature.cpp:568`) | the same | Rise: wire `move 2433 ` in t..t+6 ending near point 1 (-747.1 -605.8) (lab point 9) | E | = | hb-helcular |
| HR3 | on aggro (10 %) he says 599 | base 243303 | the same | none: no fight (friendly to Orko); a 10 % chance | U | = | none |
| HR4 | in combat he says 601 and summons three puppets 2946, again every 10-140 s | base 243302, spell 4950 | the same | none: no fight for Orko; recorded if the Southshore guards meet him (lab point 11) | U | = | none |

Data note, no row: Helcular has `npc_flags` 2 (quest giver) and no quest relation; Orko's click on him opens an empty dialog.

### 1.7 The quests, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | Lydon 2216 gives 524 to the Horde after 517 | `w0507:1497`, `w0507b:6862` | the same | none: the chain is base data; FALLBACK `.quest add 524` (the keg item 3520 given, the quest complete at once) | E | = | none |
| Q2 | the rug ends 524 (the keg item taken, the reward given) | `w0507b:12162` | the same | hb-dusty-rug TurnIn: 524 no longer in the quest log after the reward (the premise of DR1-DR8) | E | = | hb-dusty-rug |
| Q3 | Thaivand 2429 gives 553 after 552 | `w0507:1524`, `w0507b:6920-6921` | the same | none: FALLBACK `.quest add 553` | E | = | none |
| Q4 | 553's objectives: the rod 3710 charged by 1538 at the flames 1768 / 1769 / 1770 | `w0507:1524`, `gob` | the same | none: FALLBACK `.quest complete 553` (the rod and the three credits) | E | = | none |
| Q5 | the grave ends 553 (the rod taken, the reward given) | `w0507b:12219` | the same | hb-helcular TurnIn and Again: 553 no longer in the quest log after each reward (premises of HG1, HG2) | E | = | hb-helcular |

### 1.8 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the rug event | keg shown, walk, kneel, smoke, deaths, keg and smoke gone at 120 s | nothing | **rows wrong** (R1) | DR1-DR8 |
| D2 | Helcular | summoned at the turn-in, one at a time, no timer | nothing | **rows wrong** (R1) | HG1-HG3 |
| D3 | the rug's lock | `step` busy for 28.5 s from t | R1: a condition (the keg 30031 spawned, so 120 s; DECISIONS 4) | **accepted**: no card plays a second turn-in | DR9 |
| D4 | a turn-in with the farmers dead | undefined (`front()` on an empty list); in a release build in practice the keg and the smoke and no death | R1 ends the script when 15891 is dead: nothing | **module wrong** (8.2 item 1); the rows follow the fix | DR10 |
| D5 | which farmer kneels | the first of the grid list (any of the three) | R1: 15891 (the nearest to the keg) | **accepted** (the shot asks for one kneeling farmer) | DR3 |
| D6 | where the farmers stop | each at the keg's contact point toward him | R1: a fixed point per farmer by the keg | **accepted** (DR2's 2 yd) | DR2 |
| D7 | Helcular's corpse | blocks a new summon until it is gone | R1: the unique check counts the living only | **accepted** (no card kills him; HG4) | HG4 |
| D8 | the guid's life | in the GO's AI: a re-created grave forgets him, a second may rise | R1's unique search by entry and distance | **module wrong** (8.2 item 3) | HG5 |
| D9 | the rows on a C++ world | the hooks return true | R1's end scripts skipped by `handled` (1.9) | **equal on both** by design | 1.9 |
| D10 | the module unloaded at run time | a rug event under way finishes; no hook after | the rows from the next turn-in | **equal on both** by design | W3 |

### 1.9 Under the loaded module (what the rows do on a C++ world)

| Rows (R1) | Acts on a C++ world? | Why |
|---|---|---|
| `quest_template.CompleteScript` 524 / 553 and their `quest_end_scripts` | **no**, by the core | `RewardQuest` starts the end script only when no script hook handled the reward (`Player.cpp:15289-15302`); both hooks return true for every quest (`hb:51`, `hb:160`) |
| any `generic_scripts` 1728001-1728099 / 1767001-1767099 | no | started only from the end scripts above |
| the keg 30031's hidden spawn, the farmers' spawns, Helcular's EventAI and path | the same rows on both worlds | base data, untouched by R1 |

Verdict: nothing doubles; no SCRIPT_LOADED gate is needed (DECISIONS 3). The one way it could double: a later fix of 8.2 item 2 that
returns **false** for 524 / 553 themselves; the fix must keep `true` for its own quest.

## 2. Existing cards (read)

None touches the module, so **none is removed or rewritten**. Searched `test-cases/` (this worktree) and trt `Claude
outputs/karty/` (492 flat cards in `test/`) for Hillsbrad, Southshore, Tarren Mill, Helcular, Dusty Rug, Tainted Keg, Captured
Farmer and the ids 1728, 1729, 1730, 1767, 2284, 2433, 524, 553, 20800, 30031, 17015: the only hits are other things (event 152's
Southshore Assassins notes, coordinates in an ar25 card, an `npc_text` 2433 in Dire Maul / Feralas, a `.damage 20800` in
dr-hollowblood). The `_general/_world` zone-quest cards cover other modules.

## 3. Gap classes (every E and U line)

- **E** (9):
  - DR3: the kneel has no wire line; a shot.
  - DR11: the farmers' respawn is base data; the next run's Setup waits for it.
  - HR1, HR2: Helcular's own `EventAI` and path, base data on both worlds; read by hb-helcular as the summon's signs.
  - Q1-Q5: the quests' chains, objectives and enders are base data; Q2 and Q5 are read as the turn-ins' premises.
- **U** (10):
  - W3: `module unload` is a console command.
  - DR5: the stand and the death come in one tick.
  - DR9: the lock needs a second turn-in into dead farmers (DR10's risk); proven from the code.
  - DR10: undefined behaviour (8.2 item 1); never played on a world.
  - DR12, HG6: only one quest ends at each GO.
  - HG4: Helcular is friendly to the Horde; his death needs an Alliance killer or a GM kill.
  - HG5: a grid unload is not a player's act.
  - HR3, HR4: no fight with a Horde lead; HR3 is a 10 % chance.
- **M without a card** (1): W1, a log read for the lab (6.10).

## 4. Party

- **Orko alone** (`party = ["Orko"]`, `group = false`, no `companion`): the level 60 Orc Warrior, Horde (4.1).
- `.god on` in each Setup (god mode is on in every card).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go xyz`, `.gobject info`, `.gps`, `.quest add` / `.quest
  complete` / `.quest remove` (FALLBACK: the chains are not the subject), and `.npc delete` on a leftover Helcular (FALLBACK in
  Setup, Cleanup at the end). The turn-ins are a player's: a right-click on the GO and its quest dialog, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac:51`) | For Orko (Horde) | For One (Alliance) |
|---|---|---|---|---|
| the Dusty Rug 1728 (20800), Helcular's Grave 1767 (17015) | the quests' enders | GO, 2 | usable (no faction check on a GO, `Player.cpp:3386`) | usable, but One cannot hold 524 / 553 (races 434) |
| Captured Farmers 2284 | the rug's subjects | 35 | friendly | friendly |
| Lydon 2216, Thaivand 2429, Tarren Mill Deathguards 2405 | givers, by the rug | 68 / 71 | friendly | hostile |
| Helcular's Remains 2433 | the grave's subject | 83 | **friendly**: no fight | **hostile**: he and his puppets attack One |
| Southshore guards 2386, townsfolk | about 50 yd from the grave | 11 / 12 | hostile, out of reach at 50 yd | friendly |

Lead faction: **Orko** (Horde) for both cards. Both quests are Horde only, the rug stands in the Forsaken town, and Helcular is the
Horde's revenge on Southshore. Rogo would do the same as Orko; Orko is the default Horde lead.

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| hb-dusty-rug | `Elixir-of-Agony` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; TurnIn; Walk; Kneel; Smoke; Fade | W2, Q2, DR1, DR2, DR3, DR4, DR6, DR7, DR8 | about 3 min |
| hb-helcular | `Helculars-Revenge` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; TurnIn; Rise; Again; Cleanup | W2, Q5, HG1, HG2, HG3, HR1, HR2 | about 1.5 min |

One card per subject for both modes: no `-cpp` twin. How each card tells the modes apart: there is no in-game read of a GO's script
(W2), so the world the run names (i1 / i2 / w2 C++, i3 / w1 rows) is the mode, and `.gobject info` in Setup is recorded. The checks
that the rows do not meet today (DR1-DR8; HG1-HG3, HR1, HR2) carry a per-world `expect_fail` on i3 / w1 naming R1, lifted when R1 is
applied and its run is green.

Expected:
- hb-dusty-rug: green on C++. **Red on rows** today at TurnIn (no `go+ 1729`), expect-failed by R1; Walk, Kneel, Smoke and Fade
  "nelze posoudit" by their premise (the keg shown); Q2 green on both. Green on rows after R1.
- hb-helcular: green on C++. **Red on rows** today at TurnIn (no `seen 2433`), expect-failed by R1; Rise and Again "nelze
  posoudit" by their premise (Helcular risen); Q5 green on both. Green on rows after R1.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 0 is per world, so the two runs share
nothing. **Within one world:** the two cards meet different subjects 750 yd apart but share Orko, so they run one after the other
(either order). A rerun of hb-dusty-rug within about 5 min of its last run waits in Setup for the farmers (DR11); a rerun of
hb-helcular finds no leftover thanks to its Cleanup. **No cut into sub-cards:** each event is one turn-in and its timeline.

### 5.1 Card spec

Build them with a generator `test-cases/Hillsbrad-Foothills/hb_cards.py` that copies the helpers of
`test-cases/Swamp-of-Sorrows/sw_cards.py` / `test-cases/Tirisfal-Glades/ti_cards.py` as they stand (the monster-say / yell records `trtwatch`,
the quest log read, the `.gps` barrier, the marks and the clock `until`s, the GO click `{ click = { object = <guid> } }` as
`test-cases/Crescent-Grove/_dungeon/cg-strongbox`). The two hop spots' z come from the floor table `hb_floor.tsv` (vmapfloor,
as `sw_floor.tsv`): the rug's spot is inside the Tarren Mill house (floor 61.94 at the rug), so the hop must land on the floor
and under the roof.

Each card's `[card]`:
- `dungeon = "Hillsbrad Foothills"`, `family = "hb"`, `suites = ["Hillsbrad Foothills"]`, `covers =
  ["modules/mod-zone-hillsbrad-foothills/"]`;
- `depends` = `core:modules/mod-zone-hillsbrad-foothills/`, the rows update `rows:<stamp of hb-rows>` (once R1 has its dated
  update), and `trt:crates/trt/`;
- `[setup] quests_absent = [524]` / `[553]`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world line (W2: the run's world; no in-game proof
  for a GO script), the `expect_fail`s (R1 on i3 / w1) and the lead faction line (Orko, Horde: the quest is Horde only; the rug is in
  Tarren Mill / Helcular is friendly to the Horde);
- `trash = "none"` with the reason: nothing hostile to a Horde 60 stands within 40 yd of either spot.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, the `.go xyz` hop (1.2), wait 8 s, the quest by FALLBACK
  (Q1 / Q3-Q4), the premises, `.gm off`. `forbid_err` from Setup.
- **Played where a player can**: the turn-in by the GO's own dialog (right-click, the quest, complete, the reward).
- **Every window hangs on a mark set by the act (t, t2) and ends inside its step.**
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors, Southshore Assassins).

Per card (played by Orko, 4.1):
- **hb-dusty-rug** (the rug 20800, the keg 30031, the farmers 15891-15893). Lead faction: Orko (Horde), because 524 is Horde only
  and the rug is in Tarren Mill.
  - Setup: as above to 2.5 -941.5 61.94; premises: three `seen 2284 hp 95/95` lines (three living farmers; a run within 5 min of an
    earlier one waits up to 320 s for them, FALLBACK `until`); `.gobject info 30031` "Not spawned." (DR1, W2 recorded) and no `go+
    1729` / `go+ 1730` since the hop; `.quest add 524` (FALLBACK, Q1) and the quest log's 524 complete (isComplete 1).
  - TurnIn: Orko right-clicks the rug (`click = { object = 20800 }`), picks 524, completes it and takes the reward, mark t. Checks:
    524 no longer in the quest log by t+2 (Q2); wire `go+ 1729 state ` at 0.4 -942.8 in t..t+2 (DR1).
  - Walk: wire `move 2284 ` lines, at least 3, in t+1.5..t+5, each ending within 2 yd of the keg (DR2); forbid `hp- 2284` in t..t+8.
  - Kneel: a shot at t+7.5 facing the keg (DR3: one farmer kneeling; not judged by the log).
  - Smoke: wire `go+ 1730 state ` at 0.4 -942.8 in t+8..t+11 (DR4); `hp- 2284 0/95` lines, 3, in t+8..t+11 (DR6); a shot at t+11 (the
    smoke over the keg, three bodies).
  - Fade: Orko waits by the rug. Checks: `go- 1729` in t+115..t+126 (DR7); `go- 1730` in t+123..t+135 (DR8); no `go+ 1729` after
    t+1 (the keg not re-sent: no second event). The farmers' respawn (about t+308.5) is not waited for (DR11).
- **hb-helcular** (the grave 17015, Helcular 2433). Lead faction: Orko (Horde), because 553 is Horde only and Helcular is friendly
  to the Horde.
  - Setup: as above to -735.5 -621.4 18.62; premise: no `seen 2433` within 8 s of the hop (a leftover from an aborted run is
    selected and `.npc delete`d, FALLBACK, then re-read); `.gobject info 17015` recorded (W2); `.quest add 553`, `.quest complete
    553` (FALLBACK, Q3, Q4) and the quest log's 553 complete.
  - TurnIn: Orko right-clicks the grave (`click = { object = 17015 }`), picks 553, completes it and takes the reward, mark t.
    Checks: 553 no longer in the quest log by t+2 (Q5); wire `seen 2433 hp 4706/4706 at -742.0 -621.2` in t..t+3 (HG1; a 1 yd
    tolerance on x y).
  - Rise: the monster-yell record holds 602, 603 or 604 in t..t+3 (HR1); wire `spell 3390 by 2433` in t..t+3 (HR1); wire `move
    2433 ` in t..t+6 ending within 3 yd of -747.1 -605.8 (HR2).
  - Again: at t+20, `.gm on`, `.quest remove 553`, `.quest add 553`, `.quest complete 553` (FALLBACK), `.gm off`; Orko turns 553
    in at the grave again, mark t2. Checks: 553 no longer in the quest log by t2+2 (Q5); exactly one `seen 2433` line from t to
    t2+10 (HG2); no `gone 2433` from t to t2+10 (HG3).
  - Cleanup (not judged): Orko targets Helcular (`TargetByName("Helcular's Remains")`, a frame late), `.gm on`, `.npc delete`
    (`UnSummon`, no database row), wire `gone 2433` within 3 s; `.gm off`. The next run then finds no leftover.

## 6. Open checks (the lab, read-only)

Ten points (nine SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2, 4 and 6 decide whether a world can run the cards.

1. The GO templates as each world has them (DR, HG):
   ```sql
   SELECT `entry`, `type`, `displayId`, `name`, `faction`, `flags`, `data0`, `data1`, `script_name` FROM `gameobject_template` WHERE `entry` IN (1728, 1729, 1730, 1767);
   ```
   Expected: as `w0508:337-339`, `:365`; 1728 'go_dusty_rug', 1767 'go_helcular_s_grave', 1729 / 1730 type 5 and no script.
2. The GO spawns (1.2, DR1):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecs`, `state` FROM `gameobject` WHERE `guid` IN (20800, 30031, 17015) OR `id` IN (1728, 1729, 1730, 1767);
   ```
   Expected: three rows (20800, 30031 with `spawntimesecs` -6, 17015) and no other spawn of these entries.
3. The creature templates (4.1, HG1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_min`, `faction`, `npc_flags`, `ai_name`, `movement_type`, `detection_range`, `script_name` FROM `creature_template` WHERE `entry` IN (2216, 2284, 2429, 2433, 2946);
   ```
   Expected: as `w0510` (sources); 2433 faction 83, `ai_name` 'EventAI', `movement_type` 2, `script_name` ''.
4. The farmers and no spawned Helcular (DR2, HG1):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (2284, 2433);
   ```
   Expected: 15891, 15892, 15893 (respawn 300, wander 0); no 2433.
5. The quests and their relations (Q1-Q5):
   ```sql
   SELECT `entry`, `RequiredRaces`, `PrevQuestId`, `SrcItemId`, `ReqItemId1`, `ReqItemCount1`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOId2`, `ReqCreatureOrGOId3`, `ReqSpellCast1`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (524, 553);
   SELECT * FROM `gameobject_involvedrelation` WHERE `quest` IN (524, 553) OR `id` IN (1728, 1767);
   SELECT * FROM `gameobject_questrelation` WHERE `id` IN (1728, 1767);
   ```
   Expected: races 434, scripts 0; (1728, 524) and (1767, 553) only; no quest given by either GO.
6. Nothing else scripts them (D1, D2, 1.9):
   ```sql
   SELECT `id`, `command` FROM `quest_end_scripts` WHERE `id` IN (524, 553);
   SELECT `id`, `command` FROM `gameobject_scripts` WHERE `id` IN (20800, 30031, 17015);
   SELECT COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 1728001 AND 1728099 OR `id` BETWEEN 1767001 AND 1767099;
   SELECT COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 1728001 AND 1728099 OR `condition_entry` BETWEEN 1767001 AND 1767099;
   ```
   Expected: empty / 0 on every world today (R1's ids free).
7. Helcular's rows (HR1-HR4):
   ```sql
   SELECT `id`, `event_type`, `event_inverse_phase_mask`, `event_chance`, `event_flags`, `event_param1`, `event_param2`, `event_param3`, `event_param4`, `action1_script`, `action2_script` FROM `creature_ai_events` WHERE `creature_id` = 2433;
   SELECT `id`, `delay`, `command`, `datalong`, `dataint`, `dataint2`, `dataint3` FROM `creature_ai_scripts` WHERE `id` BETWEEN 243301 AND 243399;
   SELECT COUNT(*), SUM(`waittime`) FROM `creature_movement_template` WHERE `entry` = 2433;
   ```
   Expected: 243301 / 243302 / 243303 as `cev:52`; 17 points, 32000 ms of waits.
8. The texts (HR1, HR3, HR4):
   ```sql
   SELECT `entry`, `male_text`, `chat_type`, `language_id`, `emote_id1` FROM `broadcast_text` WHERE `entry` IN (599, 601, 602, 603, 604);
   ```
   Expected: as `bt:49`, language 0.
9. The factions (4.1):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask`, `enemy_faction1`, `friend_faction1` FROM `faction_template` WHERE `id` IN (2, 11, 12, 35, 68, 83);
   ```
   Expected: 83 our 4, friendly 4, hostile 2 (`20260513084003_world.sql:632`).
10. The log read (W1): each world's start log holds `ldr:21` on i1 / i2 / w2, and on i3 / w1 no module line (or `ldr:17`) plus the
    "Script not found" lines for `go_dusty_rug` and `go_helcular_s_grave`.

## 7. Notes for the first runs, lab questions

1. The turn-in by the rug's and the grave's dialogs: the right-click range from the hop spots, that `.quest add 524` (517 not done)
   and `.quest add 553` (552 not done) are accepted (`CanAddQuest` checks no chain) and show the quest complete in the GO's dialog,
   and the reward choice (if any).
2. The keg: the wire form of `go+ 1729` at the turn-in (its `state` word and x y) and the delay to its `go-` (120 s by
   `SetRespawnTime`; record it, DR7's window is the wider one). `.gobject info 30031` before (Not spawned) and, once, after.
3. The farmers' walk: the gait on the wire (the rug sets none, so `?walk` / `walk` / `run` as their state), one line per farmer or
   more, where each stops, and that the farthest (15892, 8.1 yd) is at the keg before t+6.5.
4. The kneel: which farmer kneels in the shot at t+7.5 (any of three, D5).
5. The smoke: `go+ 1730` (a summoned GO, no database guid), its x y, and the delay to `go- 1730`.
6. The deaths: the form of a self-dealt `hp- 2284 0/95 (-95)`; the corpses' `gone 2284` (about a minute later, not judged).
7. The farmers' respawn: `seen 2284` about 300 s after the deaths; the Setup's wait for a quick rerun.
8. `.quest complete 553`: the rod 3710 in the bag and the three flame credits, so the grave's dialog completes it.
9. Helcular: the `seen 2433` line (x y, hp), the yell in the record (`trtwatch` reads yells as says?), the form of `spell 3390 by
   2433` (self, or "no targets"), his first move (gait, to point 1 at -747.1 -605.8) and the 2 s waits.
10. Again: `.quest remove 553` then `.quest add` / `complete` accepted after a reward; the second reward given; no second Helcular.
11. Noise at the grave: record every `attack start by 2433`, any `seen 2946` (his puppets) and any `attack start by 2386`. His path
    passes 20.3 yd from Caretaker Smithers 2379 (point 13) and 25.8 yd from the guard 16386 (point 4, wander 3); the guards are
    hostile to faction 83. A fight there is base behaviour (HR3, HR4), not a defect.
12. The Cleanup: `.npc delete` with Helcular selected gives `gone 2433` and no error; the next turn-in summons again.
13. The Winter Revelers 15760 by the rug are seasonal (record whether they stand there on the run's date).

## 8. Coverage check (Opus, 2026-11-10)

Independent inventory of the module (2 names, 2 GO AIs, 2 reward hooks, 180 + 22 lines of C++, the README and the conf) against the
world rows on fork/1181dev 2b428be83 and the core's reward and GO paths.

### 8.1 Every row to its card

Read by a card: W2 (both, recorded); DR1, DR2, DR3, DR4, DR6, DR7, DR8, Q2 (hb-dusty-rug); HG1, HG2, HG3, HR1, HR2, Q5
(hb-helcular).

No card: M: W1 (log read, 6.10); E: DR11, Q1, Q3, Q4; U: W3, DR5, DR9, DR10, DR12, HG4, HG5, HG6, HR3, HR4.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev 2b428be83 (`fix/hb-module`). Item 1 is a crash risk with no behaviour a card
reads; items 2-3 need a decision before any change (A16: the C++ is the reference until proven wrong); items 4-7 change nothing.

1. **Medium.** `hb:101`, `hb:113`: steps 2 and 3 call `Farmers.front()` with no check. The list is empty when no living farmer stood
   within 30 yd at step 1 (`hb:88-89`) or no keg was within 10 yd (`hb:82`). The first happens to any player who turns 524 in after
   the 28.5 s lock and before the farmers' 300 s respawn (DR10): the event has killed all three. `std::list::front()` on an empty
   list is undefined behaviour; a release build reads the list's sentinel and in practice finds no creature (the keg and the smoke
   come, nobody dies), a checked build (MSVC debug iterators, `_GLIBCXX_ASSERTIONS`) aborts the world. Fix: `if
   (!Farmers.empty())` around both `front()` uses (or end the event at step 1 when the list is empty). Proven from the code; no card
   plays it.
2. **Low.** `hb:41-52`, `hb:156-161`: neither hook checks the quest; both `return true` for any quest the GO ends. Today each GO ends
   one quest (`w0507b:12162`, `:12219`), so nothing differs; a quest added to either GO later would start the event and have its own
   `CompleteScript` suppressed (`Player.cpp:15301`). Fix: check `pQuest->GetQuestId()` (524 / 553) and return false otherwise,
   keeping true for the own quest (1.9).
3. **Low.** `hb:17-35`, `hb:47`: Helcular is summoned `TEMPSUMMON_DEAD_DESPAWN` with no timer. Unkilled (a Horde player cannot kill
   him: faction 83), he walks Southshore until a restart or a grid unload, and every later turn-in of 553 summons nothing, so most
   players after the first see no Helcular at all (the quest still rewards). His corpse also counts (`hb:27`, no `IsAlive`), and
   the guid lives in the GO's AI, so a re-created grave forgets him and a second can rise (D8). Fix (a decision, DECISIONS 5): a
   timed despawn (for example `TEMPSUMMON_TIMED_OOC_OR_DEAD_DESPAWN`, 300 s) and an `IsAlive` check, or a search by entry near the
   grave instead of the kept guid.
4. **Trivial.** `hb:81`: `float fX, fY, fZ` declared in `case 1` with no braces (legal only because they are uninitialised scalars
   the later labels jump over), shadowed in `case 3` (`hb:109`); `hb:27` the unused `pHelcular`; `hb:23` a bare `uint64` guid
   where `ObjectGuid` is the type. Fix: braces, `ObjectGuid`, drop the variable.
5. **Trivial.** `hb:100-122`: only the first farmer kneels though all walk and all die; a farmer that never reached the keg (a
   blocked path) dies all the same; the deaths are self-dealt (no killer). Behaviour notes; no fix without a source.
6. **Doc.** `hb:1-9`: the header "Alita: j'inaugure ce fichier!" (French, "I open this file") and an empty ContentData, no SD lines.
   Fix: an English header naming the two scripts and quests 524 / 553.
7. **Doc.** `readme:14-15`: "the core gives the creatures their `ai_name`". The module scripts two game objects; unloaded, 524 and
   553 still reward but the farmers' event and Helcular never come. Fix: say so, and name R1 once it exists.

Rows defects: **1**, in one rows wip package `hb-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). The ids:
the quest end scripts **524** and **553** (by quest id, as Swamp of Sorrows' start script 1393), **1728001-1728099** (the rug) and
**1767001-1767099** (the grave) for any generic script or condition (entry * 1000 + n; free in every file of `sql/`, 6.6); every
id at or below 16777215 (`generic_scripts.id` / `condition_entry` are mediumint). One dated update in
`sql/database_updates/world/` (the next free stamp at build time), a copy in `sql/d6/hillsbrad_foothills_as_rows.sql` and its
restore file; each id deleted before it is inserted, each statement guarded by `WHERE EXISTS (... gameobject_template entry 1728
AND script_name = 'go_dusty_rug')` (or 1767 'go_helcular_s_grave'). Described here in prose; the SQL is the wip step's. Source =
the GO (the quest ender), target = the player (`Player.cpp:15302`).

- **R1 (high): the two events have no rows** (D1, D2; D4 with the module fix).
  1. Quest 524 gets `CompleteScript` 524. Its `quest_end_scripts` 524 (delays from the reward):
     - 0 s: end the script when the keg 30031 is already spawned (the lock, D3, DECISIONS 4) or the farmer 15891 is dead (D4); then
       RESPAWN_GAMEOBJECT 9 on 30031 with a despawn delay of 120 s (DR1, DR7).
     - 2 s: MOVE_TO 3 for each farmer (15891, 15892, 15893 by guid), to a point by the keg on his side (D6; pathfinding) (DR2).
     - 6.5 s: STAND_STATE 28 kneel on 15891 (DR3, D5).
     - 8.5 s: SUMMON_OBJECT 76 of 1730 at 0.437117 -942.794 62.9384, 120 s (DR4, DR8); STAND_STATE 28 stand on 15891; DEAL_DAMAGE
       48, 100 %, each farmer on itself (DR6).
  2. Quest 553 gets `CompleteScript` 553. Its `quest_end_scripts` 553: TEMP_SUMMON_CREATURE 10 of 2433 at -741.982 -621.186 18.3853
     o 2.05043, despawn type 7 (`TEMPSUMMON_DEAD_DESPAWN`), delay 0, unique (limit 1, distance 200: his path reaches 47.3 yd from
     the grave; the default `(distance + 50) * 2` is about 107 yd) (HG1-HG3; D7 and D8 recorded).
  3. No gate: `handled` skips both on a C++ world (1.9, DECISIONS 3).
  4. Wip checks: the farmers' MOVE_TO from a quest end script (source the rug, the buddy by guid); DEAL_DAMAGE with source and
     target the same farmer; the summoned smoke's 120 s; the keg's despawn delay reset when the lock condition reads it.
  - Not copied: the C++'s pick of the kneeler from the grid list (D5), the contact points (D6), the corpse counted (D7), the guid
    in the GO's AI (D8).
- Post-check: on a rows world hb-dusty-rug and hb-helcular turn green with the same windows and their R1 `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | DR1 on no `go+ 1729` (rows today); DR2 on no farmer moving or one stopping away from the keg; DR4 on no smoke; DR6 on fewer than three deaths or a death before t+8; DR7 / DR8 on the keg or smoke staying; HG1 on no Helcular or one in the wrong place; HG2 on a second Helcular; HG3 on his `gone`; HR1 / HR2 on no yell, spell or move; Q2 / Q5 on the quest left in the log |
| 2. GM-set vs played | (the character: 4.1) played: the two turn-ins and the second turn-in by the GOs' dialogs; GM-set: the hops, god mode, the quests by FALLBACK, the `.gobject info` reads, the Cleanup's `.npc delete` |
| 3. places a player cannot reach | none: the Tarren Mill house and the Southshore graveyard are open; the hops replace the rides |
| 4. which world | the run's world (W2): no in-game read of a GO's script exists; `.gobject info` recorded |
| 5. shortcut kills | none: the farmers die by the module; Helcular is not killed (removed by `.npc delete` in the Cleanup, not judged) |
| 6. anchored windows | `t` (the reward), `t2` (the second reward), each set by the act and inside its step |
| 7. scaled | none (the full 135 s of the rug event is played) |
| 8. what the card does not see | the E and U rows (section 3); the kneel (a shot); 8.2 items 1-7 |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on a rows world the "Script not found" lines are the start's, before the run |
| 10. staleness | `depends` = `core:modules/mod-zone-hillsbrad-foothills/`, `rows:<stamp of hb-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, `.god on`, the quest (FALLBACK), the premises (farmers alive, keg hidden / no leftover Helcular) |
| 12. the lead's faction | Orko (Horde): both quests are Horde only; Tarren Mill is Horde, Helcular is friendly to the Horde (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead faction.
   - Default: **Orko** (Horde) for both cards: both quests are Horde only (races 434).
   - Alternative: Rogo (the same quests and reads). One cannot hold the quests.
2. The quests' way in.
   - Default: FALLBACK `.quest add 524`; `.quest add 553` + `.quest complete 553` (the chains 517 -> 524 and 552 -> 553 with the
     three flames are base data, not the module's).
   - Alternative: play the chains (the flames are 140-1000 yd apart: a long card for no module line).
3. The rows' gate on a C++ world.
   - Default: none: the core skips a `CompleteScript` when a hook handled the reward (`Player.cpp:15289-15302`).
   - Alternative: a SCRIPT_LOADED condition as the end scripts' first step, as the other packages; redundant today, a guard if 8.2
     item 2's fix ever returned false for 524 / 553.
4. The rug's lock on rows (D3).
   - Default: end the script while the keg 30031 is spawned (a 120 s lock where the C++ has 28.5 s) or 15891 is dead; no card plays
     a second turn-in.
   - Alternative: a map event 1728020 for 28.5 s (the C++'s exact lock).
5. Helcular's lifetime (8.2 item 3).
   - Default: keep the C++ as it is (A16: no source says he leaves); R1 copies the untimed summon; hb-helcular's Cleanup removes him so
     reruns stay clean.
   - Alternative: a timed despawn in the module and in R1 together (a gameplay change: later players would see him rise).
6. The empty list (8.2 item 1).
   - Default: fix the module (the guard); R1 already ends the script with the farmers dead; no card read changes.
   - Alternative: leave it (a checked build aborts on a common player act).
7. 8.2 item 2 (the quest checks).
   - Default: fix with item 1 (no behaviour change today), keeping `return true` for 524 / 553.
   - Alternative: leave it as a note.

## Counts

30 mechanic rows: M 11, E 9, U 10. 10 of the 11 M are read by a card; W1 has none (a log read). DR3, HR1, HR2, Q2 and Q5 (E) are
read too.

| Class | Rows |
|---|---|
| M (11) | W1, W2, DR1, DR2, DR4, DR6, DR7, DR8, HG1, HG2, HG3 |
| E (9) | DR3, DR11, HR1, HR2, Q1, Q2, Q3, Q4, Q5 |
| U (10) | W3, DR5, DR9, DR10, DR12, HG4, HG5, HG6, HR3, HR4 |

D: 10:

| Class | Count | D |
|---|---|---|
| open | 0 | |
| module wrong | 2 | D4, D8 |
| rows wrong | 2 | D1, D2 |
| accepted | 4 | D3, D5, D6, D7 |
| equal on both | 2 | D9, D10 |

Module defects: 7 items: medium 1 (item 1), low 2 (items 2, 3), trivial 2 (items 4, 5), doc 2 (items 6, 7). Rows defects: 1 (R1
high). Rows wip: **needed** (R1, one package `hb-rows`, quest end scripts 524 and 553, ids 1728001-1728099 and 1767001-1767099).

Old cards: none touch the module, so none removed and none rewritten (section 2).

Open checks: 10 (6.1-6.10).

New cards: 2, both led by Orko (Horde):

| Folder | Cards |
|---|---|
| `Elixir-of-Agony` | hb-dusty-rug |
| `Helculars-Revenge` | hb-helcular |
