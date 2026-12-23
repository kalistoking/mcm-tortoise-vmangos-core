# Loch Modan (map 0, zone 38): the audit sheet

Opus 5.5, 2026-11-11 (the coverage check of the zone module). Same structure as `test-cases/Teldrassil/SHEET.md`,
`test-cases/Thunder-Bluff/SHEET.md` and `test-cases/Balor/SHEET.md`; the escort model is `test-cases/Swamp-of-Sorrows/SHEET.md`
(Galen, an `npc_escortAI` started at a quest accept). the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its
module and not by the flat cards; measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows
defect unless the C++ is proven wrong, A16). Row ids (AT4, MI6 ...) are cited in the quotes of the cards to be generated; D-numbers
are the parity differences of section 1.7.

It covers the whole module `modules/mod-zone-loch-modan`: **three registered names**, all legacy named scripts (`lm:291-310`):
- `npc_miran` (Miran 1379): an `npc_escortAI` (`lm:61-113`) and the quest accept hook of quest 309 "Protecting the Shipment"
  (`lm:115-123`). The accept starts a walking escort on `script_waypoint` 1379 (24 points). At point 19 Miran says 510 and two Dark
  Iron Raiders 2149 ride in; the first says 1936, both attack him; when both are dead he says 511. At point 23 he says 498 and
  credits 309 for the group, waits 30 s, walks to point 24 and is gone. A lost player fails 309.
- `npc_saean` (Saean 1380): a plain `ScriptedAI` (`lm:155-192`) that only holds the ambush's state (the summons and "event
  started") and clears it at his death.
- `at_huldar_miran` (area trigger 171, the excavation camp's 50 yd sphere): for a living, non-GM player with quest 273
  "Resupplying the Excavation" incomplete, it completes 273 for him at once (`lm:212-213`); then, when Huldar and Miran are there,
  not escorting and not fighting, Saean turns hostile (faction 54), two Dark Iron Ambushers 1981 appear, and Saean attacks Miran
  (`lm:201-289`).

With them, the base data those hooks lean on: the four NPCs' templates and spawns, the trigger's sphere, the path, the texts, the
factions 54 / 57 / 1618, the quest chain 302 -> 273 -> 454 -> 309, the raiders' and ambushers' own EventAI rows, and the escort base
`ScriptedEscortAI.cpp` (the 100 yd lost check, the fail, the assist, the end of the path).

**Count:** 38 mechanic rows: M 20, E 7, U 11 (19 M read by a new card; W1 is a log read for the lab). **Cards: 3** new (`lm-` prefix,
none exist): lm-excavation, lm-shipment-lost and lm-shipment. No old card covers the module. **Rows today** (fork/1181dev
**32c6046b7**, the base world and every dated update): Miran and Saean have `ai_name` '' (so `AggressorAI`), quest 309 has no
`StartScript`, trigger 171 has no `areatrigger_involvedrelation` and no `areatrigger_generic_script`, and nothing names 1379, 1380,
171, 273 or 309 in `creature_movement_template`, `creature_ai_events`, any script table, `sql/d6` or `sql/wip_updates`. On a rows
world the trigger does nothing, **quest 273 can never be completed** (an event quest, `SpecialFlags` 2), so 454 and 309 can never be
taken; and were 309 held, the accept would be silent and **309 could never be completed** either. **A rows wip package is needed**
(R1, section 8.2; free ids **3800001-3800099**, the zone id 38 times 100000; map events 3800020 and 3800040; quest start script
309). **D: 12** (module wrong 0, rows wrong 7, open 1, accepted 0, equal on both 4). **Module defects: 8 items** (low 3, trivial 3,
doc 2). **Rows defects: 1** (R1 high: neither quest has rows). **Lead faction (4.1):** every card plays **One**, the level 60 Human
Paladin (Alliance, alone): the three quests are Alliance only (`RequiredRaces` 589), the NPCs are Ironforge's (factions 57 and
1618), and Loch Modan is a Dwarven zone.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-loch-modan/` on fork/1181dev **32c6046b7** (the module's last commit **bfc12d0a1**; the core reads were
  made at 20055beb9, and 20055beb9..32c6046b7 touches only Thunder Bluff's rows), read by `git show`. This worktree is tc/lm-sheet
  off fork tc/cards-new-way 7f9626fb5; its copy of the module differs in the loader's comments only. 312 + 22 lines of C++, the
  README and the conf:
  - `lm` = `src/loch_modan.cpp` (312):
    - header `lm:17-22` (`SD%Complete: 100`, `SDComment: Quest support: 309,  273`); ContentData `lm:24-26` lists `npc_miran` only.
    - the enum `lm:38-48`: `QUEST_PROTECTING_THE_SHIPMENT` 309, `SAY_MIRAN_1` 510, `SAY_DARK_IRON_DWARF` 1936, `SAY_MIRAN_2` 511,
      `SAY_MIRAN_3` 498, `NPC_DARK_IRON_DWARF` 2149; the raiders' spots `lm:55-59`: (-5691.93, -3745.91, 319.159, o 2.21) and
      (-5706.98, -3745.39, 318.728, o 1.04).
    - `struct npc_miranAI : public npc_escortAI` `lm:61-113`:
      - `Reset` `lm:70-74`: the raider count to 0, only when not escorting.
      - `WaypointReached` `lm:76-91`: 19 -> text 510 (`lm:81`), two `SummonCreature(2149, ..., TEMPSUMMON_TIMED_DESPAWN, 180 s)`
        (`lm:82-83`); 23 -> text 498 (`lm:86`), then the escort's player `GroupEventHappens(309, Miran)` (`lm:87-88`).
      - `SummonedCreatureJustDied` `lm:93-101`: a 2149 died -> count less one; at 0, text 511 (`lm:99`).
      - `JustSummoned` `lm:103-112`: a 2149 -> the first says 1936 (`lm:107-108`), count plus one, `AttackStart(Miran)` (`lm:110`).
    - `QuestAccept_npc_miran` `lm:115-123`: for 309, if the AI is the escort class, `Start(false, player guid, quest)` (walk);
      `return true` for every quest. No faction change.
    - `GetAI_npc_miran` `lm:125-128`.
    - the second enum `lm:135-145`: `QUEST_RESUPPLYING_THE_EXCAVATION` 273, `NPC_SAEAN` 1380, `NPC_MIRAN` 1379, `NPC_HULDAR` 2057,
      `NPC_DARK_IRON_AMBUSHER` 1981, `FACTION_HOSTILE` 54; the ambushers' spots `lm:149-153`: (-5759.85, -3441.28, 305.57, o 2.17)
      and (-5757.63, -3437.68, 304.27, o 2.61).
    - `struct npc_saeanAI : public ScriptedAI` `lm:155-192`: the two summon guids, the summon count, `m_eventStarted`; `Reset`
      empty (`lm:173`); `JustSummoned` `lm:176-181` (stores, counts); `JustDied` `lm:183-191` (clears all, `m_eventStarted` false).
    - `GetAI_npc_saean` `lm:194-197`.
    - `AreaTrigger_at_huldar_miran` `lm:201-289`:
      - `lm:204-207`: `return false` if the player is dead, a GM, or 273 is COMPLETE or NONE.
      - `lm:212-213`: `CompleteQuest(273)`, `SendQuestCompleteEvent(273)` for this player alone, before any NPC check (the comment
        `lm:209-211`: so a player is not stuck when the NPCs are dead or away).
      - `lm:216-223`: the closest Huldar within 60 yd, else `return false`; `lm:226-244`: the closest Miran within 60 yd, else
        `return false`; Miran escorting -> `return false` (`lm:236-240`; the comment `lm:233-234` says the ambushers focus Miran).
        The `!IsAlive()` tests `lm:219`, `lm:229` are dead code: `GetClosestCreatureWithEntry` returns living creatures only
        (`GridSearchers.cpp:22-33`, `GridNotifiers.h:1224-1241`).
      - `lm:247-248`: Miran or Huldar in combat -> `return true` (nothing more).
      - `lm:251-286`: the closest living Saean within 60 yd; if `!m_eventStarted`: set it (`lm:263`), `SetFactionTemporary(54,
        TEMPFACTION_RESTORE_RESPAWN)` (`lm:266`), and if no ambusher was summoned: two `SummonCreature(1981, ...,
        TEMPSUMMON_TIMED_OR_DEAD_DESPAWN, 25000)` by Saean (`lm:273-274`), `AttackStart(Miran)` by Saean (`lm:276`); the `else
        return false` `lm:278-282` is unreachable (the flag and the count are set and cleared together).
      - `lm:288`: `return true`.
    - `AddSC_loch_modan` `lm:291-310`: `npc_miran` (`GetAI`, `pQuestAcceptNPC`), `npc_saean` (`GetAI`), `at_huldar_miran`
      (`pAreaTrigger`).
  - `ldr` = `src/mod_zone_loch_modan_loader.cpp` (22): `ldr:15` reads `mod-zone-loch-modan.Enable` (default true); `ldr:17` "...
    disabled by mod-zone-loch-modan.Enable -- no script registered"; `ldr:21` "[mod-zone-loch-modan] Loch Modan's scripts registered
    from the module".
  - `conf` = `conf/mod-zone-loch-modan.conf.dist`: `mod-zone-loch-modan.Enable = 1`.
  - `readme` = `README.md`: `readme:15` "the names find no script, and the core gives the creatures their `ai_name`".
- **Core** (fork/1181dev, `git show`), cited by file:line: `CreatureAISelector.cpp:44-46` (a script's AI first); `AggressorAI.cpp:
  25-32`; `ScriptedEscortAI.cpp` (`:95-134` the assist, `:168-178` the fail at his death, `:180-195` `JustRespawned`, `:214-243`
  the group lost rules, `:252-283` the end of the path, `:307-327` the 5 s lost check, `:332-349` `ResetEscort`, `:371-433`
  `MovementInform`, `:470-480` `Start`'s refusals, `:513` npc flags to 0, `:550-555` the EscortAI line of `.npc aiinfo`, `:557-591`
  a fight's return); `MiscHandler.cpp:770-818` (the trigger: the 5 yd slop, the C++ first, then `areatrigger_generic_script`, then
  `areatrigger_involvedrelation`); `ScriptMgr.cpp:3815-3880` (the generic trigger rows: flags 0x1 alive only, 0x2 not GM, the
  condition), `:4785-4807` (`OnQuestAccept`), `:5099-5115` (`OnAreaTrigger`), `:5687` (`DoScriptText`); `Player.cpp` (`:14712-14790`
  `CanCompleteQuest`, `:14805-14822` `CanRewardQuest`, `:14985-15004` the accept hook then the `StartScript`, `:15117-15135`
  `CompleteQuest`, `:15952-15973` `AreaExploredOrEventHappens`, `:15977` `GroupEventHappens`, `:15994` `GroupEventFailHappens`,
  `:16469` `SendQuestCompleteEvent`); `Creature.cpp:2215` and `:3406` (the temporary faction, restored at respawn with flag 0x01;
  `Creature.h:530-534`); `Unit.cpp:5276` (restored at a combat stop only with 0x02); `TemporarySummon.cpp:39-48` (TIMED_DESPAWN:
  gone at the timer whatever he does), `:124-145` (TIMED_OR_DEAD_DESPAWN: gone with the corpse, or at the timer out of combat);
  `Conditions.cpp:316-319` (QUESTTAKEN 9), `:963-970` (SCRIPT_LOADED 62: a creature or GO target only); `ScriptCommands.cpp:436-473`
  (QUEST_EXPLORED 7), `:1903-1945` (TERMINATE_SCRIPT 31, TERMINATE_CONDITION 32); `Commands.cpp` (`:3409` `.npc info`, `:4228-4280`
  `.quest status`: "Quest ID: N - [STATUS] - Rewarded: Yes/No", the statuses `QuestDef.h:107-116`, `:4306` `.quest complete`,
  `:6883` `.gps`, `:10715` `.npc aiinfo`); `GameObject.cpp:1278-1284` (a GM is sent unspawned GOs).
- **Rows** = fork/1181dev 32c6046b7, read as files only:
  - `w0510` = `sql/database_updates/world/20260510092659_world.sql` (the full `creature_template`): `:3263` 1379 Miran (15, 722 hp,
    faction 1618, `npc_flags` 2, `unit_flags` 4096, walk 1, detection 18, `flags_extra` 1572864 = PVP 0x80000 + CAN_ASSIST
    0x100000, `ai_name` '', `script_name` 'npc_miran'); `:3264` 1380 Saean (10, 218 hp, faction 57, `npc_flags` 0, loot 1380, gold
    3-15, `ai_name` '', 'npc_saean'); `:3679` 1981 Dark Iron Ambusher (10, 231 hp, faction 54, run 0.857, `EventAI`, no script);
    `:3736` 2057 Huldar (15, faction 57, `npc_flags` 3, gossip 4322, `flags_extra` 524288, `ai_name` '', no script); `:3804` 2149
    Dark Iron Raider (14, 356 hp, faction 54, mounted 2786, `EventAI`, no script). No later update touches these five.
  - `w0507` = `.../20260507165648_world.sql` (`quest_template`): `:1257` 273 "Resupplying the Excavation" (zone 38, min level 10,
    races 589, `QuestFlags` 12 = exploration 4 + sharable 8, `SpecialFlags` 2, `PrevQuestId` 302, next 454, objective "Speak with
    Huldar."); `:1292` 309 "Protecting the Shipment" (`QuestFlags` 2 party accept, `SpecialFlags` 2, `LimitTime` 0, choices 3217 /
    6188); `:1430` 454 "After the Ambush" (prev 273, "Speak with Miran."). Start and complete scripts 0 for all three.
  - `w0516` = `.../20260516210743_world.sql:269-273`: 309 `PrevQuestId` = 454. `w0511` = `.../20260511154529_world.sql` (offer
    texts: 273 `:1299-1302`, 309 `:1474-1477`). No `quest_start_scripts` or `quest_end_scripts` row for 273, 309 or 454.
  - `rel` = `.../20260507184157_world.sql`: involvedrelation `:361` (1105, 302), `:436` (1344, 309), `:458` (1379, 454), `:620`
    (2057, 273); questrelation `:6517` (1105, 273), `:6605` (1356, 302), `:6620` (1379, 309), `:6785` (2057, 454). So Jern
    Hornhelm 1105 gives 273, Huldar ends it and gives 454, Miran ends 454 and gives 309, Prospector Ironband 1344 ends 309.
  - `cre` = `sql/base/tw_world_creature.sql:57-58`: Miran 8975 (-5764.81 -3433.93 305.89, o 5.3058, respawn 60 s), Huldar 8279
    (-5762.77 -3433.36 305.765, 300 s), Saean 100000 (-5760.73 -3437.71 305.54, o 2.41, 300 s), Jern 8746 (-5359.14 -3020.87
    319.565, Thelsamar, 582 yd from the camp), Ironband 8199 (-5694.65 -3812.45 321.7). 1981 and 2149 have no spawn.
  - `att` = `sql/base/tw_world_areatrigger_template.sql` (and `.../20260513084003_world.sql:65`): 171, map 0, (-5763.72, -3439.58,
    306.366), a sphere of radius 50. `sat` = `sql/base/tw_world_scripted_areatrigger.sql`: (171, 'at_huldar_miran'). No
    `areatrigger_involvedrelation` and no `areatrigger_generic_script` row for 171 anywhere in `sql/`.
  - `swp` = `sql/base/tw_world_script_waypoint.sql`: 1379, points 1-24, 405 yd from the spawn to point 24: 1 (-5751.12 -3441.01
    301.743, inside the sphere), 19 (-5699.95 -3733.63 318.597, 'Protecting the Shipment - Ambush', 336 yd from the spawn), 23
    (-5699.23 -3792.65 322.448, wait 30000, '... - End', 404 yd, 20 yd from Ironband), 24 (-5700.8 -3792.78 322.588); every other
    wait 0. No `script_escort_data` row, no `creature_movement_template` 1379.
  - `aie` / `ais` = `sql/base/tw_world_creature_ai_events.sql` / `..._ai_scripts.sql`: 214901 (2149 AGGRO, 100 %, TALK 512 "Get
    him!", language 6 Dwarvish), 214902 (2149 flee at 15 % health), 198101 (1981 flee at 15 %). Nothing for 1379, 1380 or 2057.
  - `bt` = `sql/base/tw_world_broadcast_text.sql:49`: 498 "Ah, here at last! It's going to feel so good to get rid of these
    barrels.", 510 "Help! I've only one hand to defend myself with.", 511 "Send them on! I'm not afraid of some scrawny beasts!",
    1936 "Feel the power of the Dark Iron Dwarves!" (all say, language 7 Common), 512 (language 6). No later update changes them.
  - `fac` = `sql/base/tw_world_faction_template.sql`: 54 (faction 48, our 8, hostile 1 = players), 57 (Ironforge 47, our 3,
    friendly 2, hostile 12), 1618 (Ironforge 47, our 2, friendly 2, hostile 12). Ironforge's units are hostile to 54 (mask 8).
  - `gm` = `gossip_menu` (4322, 5494): Huldar's text, no option.

## 1. Inventory

### 1.1 Units, texts, quests (map 0)

| Entry | Name | Facts | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 1379 | Miran | 15, 722 hp, faction 1618, quest giver, CAN_ASSIST (`w0510:3263`) | 8975 (`cre:57`, respawn 60 s) | `npc_miranAI` (`lm:61-128`) | `AggressorAI` (`ai_name` '') |
| 1380 | Saean | 10, 218 hp, faction 57 (`w0510:3264`) | 100000 (`cre:58`, 300 s), 3.6 yd from the sphere's centre | `npc_saeanAI` (`lm:155-197`) | `AggressorAI` |
| 2057 | Huldar | 15, faction 57, quest giver, gossip 4322 (`w0510:3736`) | 8279 (`cre:57`, 300 s), 2.1 yd from Miran | `AggressorAI` (no script) | the same |
| 2149 | Dark Iron Raider | 14, faction 54, mounted, `EventAI` (`w0510:3804`, `aie`) | none: summoned by Miran at point 19 | `CreatureEventAI` | (never summoned today) |
| 1981 | Dark Iron Ambusher | 10, faction 54, `EventAI` (`w0510:3679`, `aie`) | none: summoned by Saean | `CreatureEventAI` | (never summoned today) |
| 1105, 1344 | Jern Hornhelm, Prospector Ironband | the givers and enders around the chain (`rel`) | 8746 (Thelsamar), 8199 (by point 23) | default | default |
| 171 (trigger) | the excavation camp | sphere r 50 (`att`), `at_huldar_miran` (`sat`) | | `lm:201-289` | nothing |
| 498, 510, 511, 512, 1936 (texts) | Miran's and the raiders' lines | `bt:49`; 512 is the raiders' own EventAI line | | said by the hooks (512 by EventAI) | 512 only, if a raider existed |
| 273, 454, 309 (quests) | the chain | Alliance only (`w0507`) | | 273 by the trigger, 309 at point 23 | 273 and 309 never completed |

No other creature, gameobject, area trigger, event or spell of the zone is named by the module.

### 1.2 The way in and the way

- **The camp:** Miran, Huldar and Saean stand within 6 yd of each other inside trigger 171's 50 yd sphere (Miran 5.8 yd, Saean 3.6
  yd, Huldar 6.3 yd from its centre). Nothing hostile stands in the camp; the level 60 One draws no aggro from the level 10-15 units
  around (aggro radius 18 less the level gap, down to the floor).
- **The trigger is walked into:** benilla sends CMSG_AREATRIGGER on entering a DBC trigger volume, once per entry, re-armed only after
  leaving, and only while alive (`benilla-twow/crates/benilla-app/src/area_trigger.rs`, benilla 383b27b03). A GM teleport straight
  into the sphere may be tested against the old position and lost (the latch does not retry). So every card that needs the trigger
  starts outside the sphere and walks in; the server re-checks the position with 5 yd slop (`MiscHandler.cpp:793`).
- **Quest 273** is taken the player's way from Jern Hornhelm in Thelsamar (`.go creature 8746`, his dialog), its prerequisite 302
  given by the harness (`[setup] quests_rewarded = [302]`). His accept has no hook, so the dialog and `.quest add` are the same to
  the server; the dialog is the player's.
- **Quest 309** needs 454 rewarded (`w0516`), which needs 273: `[setup] quests_rewarded = [302, 273, 454]`, `quests_absent = [309]`;
  One accepts 309 at Miran by his dialog (the hook's subject).
- **The path** (`swp`, 24 points): from the camp south along the road to the excavation (405 yd). At walk speed 1 (about 2.5 yd/s)
  point 19 comes about 135 s after the accept, point 23 about 27 s of walking later, plus the raiders' fight (lab point 2).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); "Script not found" lines for the three names | the world log at start: a log read for the lab (6.10) | M | n/a | none |
| W2 | Miran's and Saean's AI | classes `npc_miranAI`, `npc_saeanAI` (`CreatureAISelector.cpp:44-46`) | `AggressorAI` today (`ai_name` ''); `CreatureEventAI` after R1 | `.npc aiinfo` on Miran (all cards) and Saean (lm-excavation) in Setup, reply waited for: the module class on i1 / i2 / w2, `AggressorAI` or `CreatureEventAI` on i3 / w1 | M | n/a (the proof) | all |
| W3 | the module unloaded while running | a Miran or Saean already spawned keeps the C++ AI; the trigger and accept hooks go at once | the rows from the next trigger, accept and respawn | none: `module unload` is a console command | U | D11 | none |

### 1.4 The excavation ambush, "AT" (trigger 171, quest 273)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AT1 | a living non-GM player with 273 incomplete who enters the sphere has 273 complete at once, for him alone (not his group) | `lm:204-213`, `Player.cpp:15117-15135`, `:16469`, `MiscHandler.cpp:799-800` | **never**: no generic script, no `areatrigger_involvedrelation` (R1) | Trigger: the quest log's 273 complete (isComplete 1) by t+2; `.quest status 273` "Quest ID: 273 - [COMPLETE] - Rewarded: No" at t+2 | M | D1 | lm-excavation |
| AT2 | under `.gm on` the trigger does nothing | `lm:205` | nothing today; R1's flag 0x2 (`ScriptMgr.cpp:3872`) | GM pass: One walks in with GM on; 273 still incomplete at g+3 (quest log, and `.quest status 273` "[INCOMPLETE]"); Saean "Faction: 57."; no `seen 1981` in g..g+5 | M | D9 | lm-excavation |
| AT3 | a dead player, or one whose 273 is complete, rewarded or never taken: nothing | `lm:204-207` | the same (R1's flag 0x1 and condition) | none: a dead walk-in needs a `.die` (a shortcut); the shipment cards' hop into the sphere with 273 rewarded meets it unjudged | U | = | none |
| AT4 | then Saean takes faction 54 until his respawn and attacks Miran | `lm:263-266`, `lm:276`, `Creature.cpp:3406` | none (R1) | Trigger: `.npc info` on Saean at t+2 "Faction: 54."; wire `attack start by 1380 on ` in w..t+4 | M | D2 | lm-excavation |
| AT5 | two Dark Iron Ambushers 1981 appear at the two spots by Saean; each goes 25 s after leaving combat alive, or with its corpse | `lm:273-274`, `lm:149-153`, `TemporarySummon.cpp:124-145` | none (R1) | Trigger: two wire `seen 1981` in w..t+3 | M | D2 | lm-excavation |
| AT6 | the ambushers fight by their own aggro (the code never sends them at anyone; Miran, Huldar and Saean's foes stand 4-8 yd away) | `lm:273-274` (no `AttackStart`; the comment `lm:233-234` says otherwise, item 2), `w0510:3679` (detection 18) | none (R1 copies the C++: no attack order) | Trigger: a wire `attack start by 1981 on ` for each in w..t+8, the target recorded | M | D2 | lm-excavation |
| AT7 | an ambusher flees at 15 % health | `aie` 198101 (the same rows on both modes) | the same once summoned | none judged: One's hits kill a level 10 in one or two swings; recorded if seen | E | D12 | none |
| AT8 | Miran or Huldar already fighting: 273 completes, no new ambush | `lm:247-248` | R1: an in-combat end after the credit | none: needs a second walk-in during the fight (a second player or a walk out and back in 15 s) | U | = | none |
| AT9 | Miran escorting: 273 completes, no ambush | `lm:236-240` | R1: an end while the escort's map event runs | none: needs a second Alliance player on 309 at the same time | U | = | none |
| AT10 | Huldar or Miran dead or beyond 60 yd: 273 completes, nothing else | `lm:209-231` | R1: an end when no living Huldar / Miran is found | none: needs a kill of a friendly NPC (a GM shortcut) | U | = | none |
| AT11 | Saean's death ends the event (the next walk-in may ambush again); he is back after 300 s at faction 57 | `lm:183-191`, `cre:58`, `Creature.cpp:2215` (`TEMPFACTION_RESTORE_RESPAWN`) | none today (R1: his death ends the ambush's map event; SET_FACTION with the respawn restore) | Fight: Saean dead by t+60 (premise, mark k); Respawn: wire `seen 1380` in k+290..k+330; `.npc info` "Faction: 57." | M | D2 | lm-excavation |
| AT12 | Saean evading alive stays at faction 54 with the event still set until his death (item 1) | `lm:173`, `Creature.cpp:2215`, `Unit.cpp:5276` | R1 the same (the map event and the faction last until his death or respawn) | none: an evade needs Miran and Huldar to lose him; at 4 yd from two foes he turns on them again | U | = | none |

### 1.5 Miran's escort, "MI" (quest 309)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MI1 | at the accept of 309 his npc flags go to 0 | `lm:115-121`, `ScriptedEscortAI.cpp:513` | none: "npcFlags: 2." stays (R1) | Accept: `.npc info` at acc+1 "npcFlags: 0." | M | D3 | lm-shipment-lost, lm-shipment |
| MI2 | the accept changes no faction (1618 stays; unlike Galen) | `lm:115-123` (no `SetFactionTemporary`) | the same (R1 sets none) | Accept: the same `.npc info` "Faction: 1618." | M | = | lm-shipment-lost, lm-shipment |
| MI3 | he walks (not runs) the 24 points of `script_waypoint` 1379 | `lm:120` (`Start(false, ...)`), `swp` | none: no `creature_movement_template` 1379; he stands (R1) | Accept: his first wire move in acc+1..acc+6 (the premise of every later step) | M | D4 | lm-shipment-lost, lm-shipment |
| MI4 | while escorting he attacks a non-friendly unit that fights a player within 40 yd (CAN_ASSIST) | `ScriptedEscortAI.cpp:95-134`, `w0510:3263` (0x100000) | none: `CreatureEventAI` reads no CAN_ASSIST (R1 item 9) | none: no hostile stands by the path for One to pull (lab point 7); the raiders are his own fight | U | D5 | none |
| MI5 | at point 19 he says 510 | `lm:81` | none (R1) | Ambush: 510 ("Help! I've only one hand ...") in the monster-say record in acc+100..acc+200 (a FALLBACK window, lab point 2), mark amb | M | D4 | lm-shipment |
| MI6 | at point 19 two Dark Iron Raiders 2149 appear at the two spots (about 14 yd ahead), gone 180 s later whatever they do | `lm:82-83`, `lm:55-59`, `TemporarySummon.cpp:39-48` | none (R1) | Ambush: two wire `seen 2149` in amb-1..amb+2 | M | D4 | lm-shipment |
| MI7 | the first raider says 1936 | `lm:105-107` | none (R1) | Ambush: 1936 ("Feel the power ...") said by a Dark Iron Raider in amb..amb+3 | M | D4 | lm-shipment |
| MI8 | each raider says 512 "Get him!" when its fight starts | `aie` 214901 (the raiders' own rows, on both modes) | the same once summoned | none judged: Dwarvish (language 6) reaches a Human garbled; the monster-say record's count recorded | E | D12 | none |
| MI9 | the raiders attack Miran | `lm:110` | none (R1) | Ambush: two wire `attack start by 2149 on ` in amb..amb+4, the target recorded (expected Miran) | M | D4 | lm-shipment |
| MI10 | when both raiders are dead he says 511 | `lm:93-101` | none (R1) | Ambush: One kills both (played), mark k at the second death; 511 ("Send them on! ...") in k..k+3 | M | D4 | lm-shipment |
| MI11 | at point 23 he says 498 and the escort's player (with his group at reward distance) has 309 complete | `lm:86-88`, `Player.cpp:15977` | **never**: nothing completes the event quest (R1) | End: 498 ("Ah, here at last! ...") in k+10..k+70, mark h; the quest log's 309 complete by h+3; `.quest status 309` "[COMPLETE] - Rewarded: No" at h+3 | M | D6 | lm-shipment |
| MI12 | he waits 30 s at point 23, walks to 24, and the path ends: the quest giver flag back, he is gone; back at his spawn 60 s later | `swp` (30000 at 23), `ScriptedEscortAI.cpp:252-283`, `cre:57` | none (R1) | End: wire `gone 1379` in h+28..h+42 (the flag and the respawn are read in lm-shipment-lost's Back) | M | D6 | lm-shipment |
| MI13 | after a fight he walks back to where it began and on along the path | `ScriptedEscortAI.cpp:557-591`, `:371-433` | (R1: the waypoint movement resumes after combat; wip check) | Ambush: his wire move again in k..k+8; End's 498 proves he walked on | M | D4 | lm-shipment |
| MI14 | the lost escort: his player dead or beyond 100 yd, checked every 5 s out of combat: 309 fails, he goes home and is gone; back after 60 s with the quest giver flag | `ScriptedEscortAI.cpp:307-327`, `:168-178`, `:332-349`, `:180-195`, `Player.cpp:15994` | none (R1; D7, D8) | Away: One runs 150 yd off, mark l; the quest log's 309 failed (isComplete -1) in l..l+15, mark f; `.quest status 309` "[FAILED]"; Back: wire `seen 1379` in f+50..f+90 at the camp; `.npc info` "npcFlags: 2." | M | D7 | lm-shipment-lost |
| MI15 | his death on the way fails 309 | `ScriptedEscortAI.cpp:168-178` | none (R1) | none: One must let the raiders kill a 722 hp level 15 (slow, not deterministic) or kill a friendly NPC by GM (a shortcut) | U | D7 | none |
| MI16 | an accept refused by `Start` (in combat, already escorting) | `ScriptedEscortAI.cpp:470-480`; the hook does nothing else | R1: the start script ends in combat or while the escort runs | none: his npc flags 0 hide the quest while he walks; nothing fights him at the camp | U | = | none |
| MI17 | the group: credit at point 23 to members at reward distance; fail only when every online member is lost; a group whose quest is complete fails the escort in the 30 s wait (item 3) | `ScriptedEscortAI.cpp:214-243`, `Player.cpp:15977-16008` | R1 sketch (D8) | none: One plays alone | U | D8 | none |
| MI18 | a raider still alive after 180 s vanishes, even in a fight, and then 511 never comes (item 4) | `lm:82-83`, `TemporarySummon.cpp:39-48`, `lm:93-101` | R1 the same (the summon's timed despawn) | none: One kills them within seconds | U | = | none |
| MI19 | a raider flees at 15 % health | `aie` 214902 (both modes) | the same once summoned | none judged; recorded if seen | E | D12 | none |

### 1.6 The quests, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | the chain: 302 -> 273 (Jern Hornhelm) -> 454 (Huldar) -> 309 (Miran) -> Prospector Ironband | `rel`, `w0507`, `w0516` | the same | none judged: the Setups take it by `quests_rewarded` | E | = | none |
| Q2 | 273 and 309 are event quests (`SpecialFlags` 2): only a script completes them; 273's flags also say exploration and sharable | `w0507:1257`, `:1292` | the same | none: base data; AT1 and MI11 show the scripts completing them | E | = | none |
| Q3 | Huldar ends 273 once it is complete (the C++ sets the status, not the explored mark; the turn-in reads the status) and offers 454 | `rel:620`, `rel:6785`, `Player.cpp:14805-14822` | the same (but 273 never completes today, D1) | Turn-in: One turns 273 in at Huldar; `.quest status 273` "[COMPLETE] - Rewarded: Yes"; Huldar's dialog offers 454 (benilla text, unverified) | E | = | lm-excavation |
| Q4 | Ironband ends 309 with a choice of 3217 or 6188 | `rel:436`, `w0507:1292` | the same (309 never completes today, D6) | Turn-in: One turns 309 in with the first choice; the bag scan's count of 3217 is 1 | E | = | lm-shipment |

### 1.7 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the trigger's credit | 273 complete for the living non-GM player who walks in | nothing: 273, and with it 454 and 309, can never be done | **rows wrong** (R1) | AT1 |
| D2 | the camp ambush | Saean hostile until his respawn, attacks Miran, two ambushers; the event ends at his death | nothing | **rows wrong** (R1) | AT4-AT6, AT11 |
| D3 | the accept of 309 | npc flags 0, the escort starts | nothing | **rows wrong** (R1) | MI1 |
| D4 | the walk and the ambush at point 19 | 24 points at walk speed, 510, two raiders, 1936, their attack, 511, the walk on | he stands | **rows wrong** (R1) | MI3, MI5-MI7, MI9, MI10, MI13 |
| D5 | he joins any player's fight within 40 yd | `AssistPlayerInCombat` (CAN_ASSIST) | `CreatureEventAI` does not assist | **rows wrong** (R1 item 9: an assist of the escort's player only; the breadth not copied, DECISIONS 8) | none (MI4 U) |
| D6 | the end | 498, 309 complete for the group, 30 s, gone at point 24, back in 60 s | nothing: 309 can never be completed | **rows wrong** (R1) | MI11, MI12 |
| D7 | the fail | the lost check and his death fail 309; home and gone | nothing | **rows wrong** (R1) | MI14, MI15 |
| D8 | the lost check's shape | every 5 s, out of combat only, the group's online members | a map event's failure condition on the starter alone (out of combat by condition 999) | **open**: no condition reads a group (DECISIONS 6) | MI14, MI17 |
| D9 | the GM gate | `lm:205` | nothing today; R1's generic flag 0x2 (and not an `areatrigger_involvedrelation`, which has no GM gate, DECISIONS 2) | **equal on both** by design | AT2 |
| D10 | the rows on a C++ world | the module's AIs and hooks | R1's rows inert or never started (1.8) | **equal on both** by design | 1.8 |
| D11 | the module unloaded at run time | units already spawned keep the C++ AI | the rows from the next trigger / accept / respawn | **equal on both** by design | W3 |
| D12 | the summons' own lines and flight | 512, the flights at 15 % (`aie`) | the same rows | **equal on both** (the same rows act on both) | MI8, MI19, AT7 |

### 1.8 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 1379 and 1380 ('' today, 'EventAI' after R1) | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); `.npc aiinfo` prints the class |
| R1's `creature_ai_events` for 1379 and 1380 and the waypoint events | no | no `CreatureEventAI` is made for them; the C++ escort walks `script_waypoint`, not `creature_movement_template` |
| R1's `creature_ai_events` for 2149 (the 511 line) | **yes, unless gated** | the raiders have `EventAI` on every world; R1's event runs only under MAP_EVENT_ACTIVE 3800020, a map event only R1's gated start script begins |
| R1's `quest_template.StartScript` 309 and its `quest_start_scripts` | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` whatever the hook returned (`Player.cpp:14985-15004`); R1's first step ends the script on the shared 230121 ("the C++ runs", SCRIPT_LOADED on the giver), as Swamp of Sorrows' and Redridge's packages |
| R1's `areatrigger_generic_script` 171 | no, by its own row | the C++ returns true (rows skipped) on every path that acts (`lm:247-248`, `lm:288`). It returns false (rows run) only when the player is dead, a GM, or has 273 complete / not taken (`lm:204-207`: skipped by the row's flags 3 and its condition "273 taken and incomplete"), or after it has itself completed 273 (`lm:216-244`: the condition is false by then, `MiscHandler.cpp:799-804`). No SCRIPT_LOADED gate is needed; a wip check proves it on i1 (no map event 3800040) |

Verdict: nothing doubles once R1 carries the gates.

## 2. Existing cards (read)

None touches the module. Searched `test-cases/` (this worktree) and trt `Claude outputs/karty/test/*.toml` for Loch Modan,
Thelsamar, Stonewrought, Miran, Saean, Huldar, Ironband, Hornhelm and the ids 1379, 1380, 2057, 2149, 1981, 8975, 8279, 273, 309,
454: the only hits are other things (`timeout = 1380` in the Naxxramas flats a30p5pc1, a30p5r1, a30p5rc1; the line number `:309` in
the Blackwing Lair flats b292, b292c2, b292r2). No green card of another zone (Dun Morogh's included) names a Loch Modan unit.

Nothing to keep, rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (7): AT7, MI8, MI19 (the summons' own EventAI rows, the same on both modes; recorded, not judged), Q1, Q2 (base data), Q3
  and Q4 (the turn-ins, read by their cards as last steps).
- **U** (11):
  - W3: `module unload` is a console command.
  - AT3: a dead walk-in needs `.die`; the complete / none paths are met unjudged by the shipment cards' hops.
  - AT8, AT9: a second walk-in during the fight, or a second Alliance player escorting at the same time.
  - AT10, MI15: a friendly NPC's death (a GM kill is a shortcut; a raider kill of Miran is slow and not deterministic).
  - AT12: Saean cannot evade with two foes at 4 yd; item 1 is proven from the code.
  - MI4: no hostile stands by the path to pull (lab point 7 records any).
  - MI16: nothing fights Miran at the camp, and his flags 0 hide the quest while he walks.
  - MI17: One plays alone (D8 open; item 3 proven from the code).
  - MI18: One kills the raiders long before 180 s.
- **M without a card** (1): W1, a log read for the lab (6.10).

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Paladin, Alliance (4.1).
- `.god on` in each Setup (god mode is on in every card).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature`, `.go xyz` (the hop to the walk-in spot and the
  marked FALLBACKs), `.npc aiinfo`, `.npc info`, `.quest status`, `.gps`. The accepts, the walk-ins, the follow, the fights, the run
  away, the walks and the turn-ins are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac`) | For One (Alliance) | For a Horde lead |
|---|---|---|---|---|
| Jern Hornhelm 1105, Huldar 2057, Miran 1379, Ironband 1344 | givers and enders | Ironforge (57 / 1618) | friendly; give the quests (`RequiredRaces` 589 = Alliance) | hostile; no quest at all |
| Saean 1380 | the traitor | 57, then 54 | friendly, then hostile (grey); One kills him | hostile |
| Dark Iron Ambushers 1981, Raiders 2149 | the ambushes | 54 (hostile to players and to Ironforge) | hostile, grey; they go for Miran and Huldar | the same |

Lead faction: **One** (Alliance) for all three cards. The quests are Alliance only, the NPCs are Ironforge's, Loch Modan is a
Dwarven zone; a Horde lead could take none of the quests and would be attacked by the NPCs he must talk to. Pali would do the same
as One; One is the default Alliance lead.

## 5. Card plan (3 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| lm-excavation | `Resupplying-the-Excavation` | One | i1 / i2 / w2 | i3 / w1 | Setup; GM pass; Trigger; Fight; Turn-in; Respawn | W2, AT2, AT1, AT4, AT5, AT6, AT11, Q3 | about 7 min (5 of them Saean's respawn) |
| lm-shipment-lost | `Protecting-the-Shipment` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Back | W2, MI1, MI2, MI3, MI14 | about 3 min |
| lm-shipment | `Protecting-the-Shipment` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Path; Ambush; End; Turn-in | W2, MI1-MI3, MI5-MI7, MI9-MI13, Q4 | about 5 min |

One card per subject for both modes: no `-cpp` twin. How each card tells the modes apart: W2 in Setup, `.npc aiinfo` with Miran
(and in lm-excavation Saean) selected, the class asserted as a premise and recorded against the run's world. The checks the rows do
not meet today carry a per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is green). No check
reads a module defect of 8.2: those are recorded, not expect-failed.

Expected:
- lm-excavation: green on C++. **Red on rows** today at Trigger (AT1: 273 not complete; AT4: "Faction: 57."; AT5 / AT6: no
  ambusher) and at Turn-in (Q3: 273 cannot be turned in), expect-failed on i3 / w1 by R1; GM pass green on both (AT2: nothing
  happens on either; on rows today it cannot fail, so it is read as the GM gate only after R1); Fight and Respawn "nelze posoudit"
  by their premise (no fight). Green after R1.
- lm-shipment-lost: green on C++. **Red on rows** today at Accept (MI1 "npcFlags: 2."; MI3 no move), expect-failed by R1; MI2
  green on both; Away and Back "nelze posoudit" by their premise (Miran walking). Green after R1.
- lm-shipment: green on C++. **Red on rows** today at Accept (MI1, MI3), expect-failed by R1; Path, Ambush, End and Turn-in "nelze
  posoudit" by their premise. Green after R1.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 0 is per world, so the runs share
nothing. **Within one world:** the three cards share the camp, so they run one after the other: lm-excavation first (Miran must not
be escorting, AT9; it ends with Saean back), then lm-shipment-lost (it ends with Miran back and read, MI14), then lm-shipment (it
ends with Miran gone for 60 s). **No cut into sub-cards:** an escort cannot start at a later point, and the trigger's ambush is one
moment; the lost check is cut out into its own short card.

### 5.1 Card spec

Build them with a generator `test-cases/Loch-Modan/lm_cards.py` that copies the helpers of
`test-cases/Swamp-of-Sorrows/sw_cards.py` as they stand (the `.npc aiinfo` read waited for, `trtwatch` for the monster-say record,
the quest accept `trtaccept`, the quest log read, the follow, the assist, the marks and the clock `until`s) and the `gps_probe` of
`test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait).

Each card's `[card]`:
- `dungeon = "Loch Modan"`, `family = "lm"`, `suites = ["Loch Modan"]`, `covers = ["modules/mod-zone-loch-modan/"]`;
- `depends` = `core:modules/mod-zone-loch-modan/`, the rows update `rows:<stamp of lm-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`;
- `[setup]`: lm-excavation `quests_rewarded = [302]`, `quests_absent = [273, 454, 309]`; the shipment cards `quests_rewarded = [302,
  273, 454]`, `quests_absent = [309]`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on i3 /
  w1) and the lead faction line (`Lead faction: One (Alliance): the quests are Alliance only, the NPCs Ironforge's`);
- `trash = "none"` with the reason: nothing hostile stands in the camp or by the path within aggro of a level 60, and every hostile
  the cards meet (Saean, the ambushers, the raiders) is a subject.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature` (or `.go xyz` to the walk-in spot),
  wait 8 s; `TargetByName` (a frame late, then re-read); premises: the unit alive, within 10 yd (or in sight for the walk-in spot),
  not in combat; `.npc info` and `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, then **2 s before any `seen` / `gone` check** (a GM
  is sent units and objects a player is not, and they leave the client only at the next visibility pass).
- **Server-side quest premises by `.quest status <id>`** with One selected (`TargetUnit('player')`): "Quest ID: N - [COMPLETE]",
  "[INCOMPLETE]" or "[FAILED]" (`Commands.cpp:4276`, `QuestDef.h:107-116`); never `.quest complete` as a premise (it leaves spell
  counters at 0 and sets no explored mark). The quest log read is the player's view beside it.
- **benilla is the client**: the gossip, objective and speaker texts it shows are assumptions until a first run records them; every
  quote of a text says "benilla, unverified" until then (lab point 5).
- **A trigger is walked into, never teleported into**: each walk-in starts at least 55 yd from the sphere's centre, GM off, alive
  (benilla's latch, 1.2).
- **A chat forbid needs a chat line in its window**: every step with a chat forbid ends with `gps_probe` before its last mark, so a
  silent window is read as silence and not as a dead log.
- **No `wait_for` on a line one mode may never produce**: 510, 1936, 511 and 498 never come on a rows world today, so their steps
  use clock windows from the act's mark (FALLBACK windows, widened from the first C++ run) and the later steps fall to "nelze
  posoudit" by their premise.
- **Played where a player can**: the accepts and turn-ins by the dialogs, the walk-ins and the walks by trt walk, the follow by
  `FollowUnit`, the fights by `AssistUnit` + `AttackTarget()`, the run away by trt walk.
- **Every window hangs on a mark set by the act and ends inside its step.**
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors).

Per card (played by One, 4.1):
- **lm-excavation** (Jern 8746, Huldar 8279, Miran 8975, Saean 100000). Lead faction: One (Alliance), because the quests are
  Alliance only and the NPCs Ironforge's.
  - Setup: `.gm on`, `.god on`, `.go creature 8746`, wait 8 s; `.gm off`, 2 s; One opens Jern's dialog and accepts 273
    (`trtaccept`); the quest log holds 273 incomplete (premise). `.gm on`, `.go xyz` to the walk-in spot S, about 70 yd from the
    sphere's centre on the road towards Thelsamar (candidate -5715.0 -3389.3, the z from the map; lab point 1); wait 8 s;
    `TargetByName('Saean')`: `.npc aiinfo` (W2, `npc_saeanAI` or `AggressorAI` / `CreatureEventAI`), `.npc info` "Faction: 57."
    (premise); `TargetByName('Miran')`: `.npc aiinfo` (W2), not in combat (premise); `ClearTarget()`. `forbid_err` from Setup.
  - GM pass (GM still on): One walks from S to Huldar's side (trt walk, inside the sphere), mark g. Checks: at g+3 the quest log's
    273 still incomplete and `.quest status 273` "[INCOMPLETE]" (AT2); `.npc info` on Saean "Faction: 57." (AT2); forbid wire
    `seen 1981` in g..g+5; `gps_probe` at g+5. One walks back to S (outside 55 yd, the latch re-armed), `.gm off`, 2 s.
  - Trigger: `trtwatch()` armed; One walks from S towards Huldar (trt walk), mark w at the start, and stops at a point about 40
    yd from the centre (inside the sphere), mark t. Checks: the quest log's 273 complete by t+2 and `.quest status 273` "[COMPLETE]
    - Rewarded: No" at t+2 (AT1); `.npc info` on Saean at t+2 "Faction: 54." (AT4); wire `attack start by 1380 on ` in w..t+4
    (AT4); two wire `seen 1981` in w..t+3 (AT5); a wire `attack start by 1981 on ` for each in w..t+8, the targets recorded (AT6).
  - Fight (premise: an ambusher seen): One runs into the camp, `AssistUnit('Miran')`, `AttackTarget()`, until no Dark Iron
    Ambusher and no hostile Saean is left (Miran and Huldar may kill some first; the killer of each recorded). Checks: Saean dead
    by t+60 (his wire death line, mark k; the premise of Respawn); both ambushers dead or gone by t+60; any flight recorded (AT7).
  - Turn-in (premise: 273 complete, Huldar out of combat): One opens Huldar's dialog and turns 273 in, mark r. Checks: `.quest
    status 273` "[COMPLETE] - Rewarded: Yes" at r+2 (Q3); Huldar's dialog lists 454 (recorded, benilla text unverified).
  - Respawn: One waits by the camp. Checks: wire `seen 1380` in k+290..k+330 (AT11); `.npc info` on Saean "Faction: 57." (AT11).
- **lm-shipment-lost** (Miran 8975). Lead faction: One (Alliance), the same reason.
  - Setup: `.gm on`, `.god on`, `.go creature 8975`, wait 8 s; `TargetByName('Miran')`; premises: alive, within 10 yd, not in
    combat; `.npc info` "npcFlags: 2." and "Faction: 1618."; `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, 2 s. (The hop lands
    inside the sphere with 273 rewarded: the trigger, if it fires, does nothing, AT3.)
  - Accept: One opens Miran's dialog and accepts 309 (`trtaccept`), mark acc. Checks: `.npc info` at acc+1 with him selected
    "npcFlags: 0." (MI1) and "Faction: 1618." (MI2); his first wire move in acc+1..acc+6 (MI3; the premise of the later steps).
  - Away (premise: Miran moving): at acc+4 One runs (trt walk, run mode) north along the road, about 150 yd from the camp
    (candidate -5659.5 -3331.7, lab point 3; `.go xyz` to it as the FALLBACK if the walk fails), mark l at arrival. Checks: the
    quest log's 309 failed (isComplete -1) in l..l+15, mark f; `.quest status 309` "[FAILED]" at f+1 (MI14). Forbid 498 in the
    monster-say record for the step; `gps_probe` before the step's end.
  - Back: One walks back to the camp (trt walk; `.go xyz` FALLBACK), then waits there. Checks: wire `seen 1379` in f+50..f+90 at
    his spawn (MI14: gone at the fail, back after 60 s); `.npc info` with him selected "npcFlags: 2." (MI14, MI12's flag). Cleanup
    (not judged): One abandons the failed 309.
- **lm-shipment** (Miran 8975, Ironband 8199). Lead faction: One (Alliance), the same reason.
  - Setup: as lm-shipment-lost's.
  - Accept: as lm-shipment-lost's (MI1-MI3, mark acc).
  - Path: `FollowUnit('Miran')`. Read the quest log every 10 s: forbid "309 failed" for the step (One stays within 100 yd). The
    step ends at Ambush's mark.
  - Ambush: `trtwatch()` armed. Checks: 510 in the monster-say record in acc+100..acc+200 (FALLBACK window, lab point 2), mark amb
    (MI5); two wire `seen 2149` in amb-1..amb+2 (MI6); 1936 said by a Dark Iron Raider in amb..amb+3 (MI7); two wire `attack start
    by 2149 on ` in amb..amb+4, the target recorded (MI9); the count of the raiders' 512 lines recorded (MI8). One then
    `AssistUnit('Miran')`, `AttackTarget()` until both raiders are dead, mark k at the second death. Checks: 511 in k..k+3 (MI10);
    his wire move again in k..k+8 (MI13). One follows again.
  - End: 498 in the monster-say record in k+10..k+70, mark h (MI11); the quest log's 309 complete by h+3 and `.quest status 309`
    "[COMPLETE] - Rewarded: No" (MI11); a shot at h+1; wire `gone 1379` in h+28..h+42 (MI12).
  - Turn-in: One walks to Ironband (trt walk, 20 yd), opens his dialog and turns 309 in with the first choice. Checks: the bag
    scan's count of 3217 is 1 (benilla's 1.12 API has no `GetItemCount`); `.quest status 309` "Rewarded: Yes" (Q4).

## 6. Open checks (the lab, read-only)

Ten points (nine SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2, 3, 4 and 5 decide whether a world can run the cards.

1. The templates as each world has them (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_min`, `faction`, `npc_flags`, `unit_flags`, `speed_walk`, `speed_run`, `detection_range`, `ai_name`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (1379, 1380, 1981, 2057, 2149, 1105, 1344);
   ```
   Expected: as `w0510` (sources list): 1379 faction 1618, `npc_flags` 2, walk 1, `flags_extra` 1572864, `ai_name` '', 'npc_miran';
   1380 faction 57, '', 'npc_saean'; 1981 and 2149 faction 54 `EventAI`; 2057 faction 57, `npc_flags` 3, no script.
2. The spawns (1.2, AT11, MI12, MI14):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (1379, 1380, 2057, 1105, 1344, 1981, 2149);
   SELECT * FROM `creature_addon` WHERE `guid` IN (8975, 100000, 8279);
   ```
   Expected: as `cre:57-58`: 8975 respawn 60, 100000 and 8279 respawn 300, wander 0; no 1981 or 2149 spawn; no addon.
3. The trigger (AT1-AT11, 1.8):
   ```sql
   SELECT * FROM `areatrigger_template` WHERE `id` = 171;
   SELECT * FROM `scripted_areatrigger` WHERE `entry` = 171;
   SELECT * FROM `areatrigger_involvedrelation` WHERE `id` = 171 OR `quest` = 273;
   SELECT * FROM `areatrigger_generic_script` WHERE `trigger_id` = 171;
   ```
   Expected: 171 map 0 at (-5763.72, -3439.58, 306.366), radius 50; 'at_huldar_miran'; no involvedrelation; no generic script
   (before R1).
4. The C++ path (MI3-MI13):
   ```sql
   SELECT COUNT(*), MIN(`pointid`), MAX(`pointid`), SUM(`waittime`) FROM `script_waypoint` WHERE `entry` = 1379;
   SELECT `pointid`, `location_x`, `location_y`, `location_z`, `waittime`, `point_comment` FROM `script_waypoint` WHERE `entry` = 1379 AND (`waittime` > 0 OR `pointid` IN (1, 19, 23, 24));
   SELECT * FROM `script_escort_data` WHERE `creature_id` = 1379;
   ```
   Expected: 24, 1, 24, 30000; 1 (-5751.12 -3441.01), 19 (-5699.95 -3733.63, 'Ambush'), 23 (30000, 'End'), 24; no escort data row.
5. Nothing else moves or scripts them, and R1's range is free (D1-D8, 1.8):
   ```sql
   SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` IN (1379, 1380);
   SELECT COUNT(*) FROM `creature_movement` WHERE `id` IN (8975, 100000, 8279);
   SELECT `id`, `creature_id`, `event_type`, `action1_script` FROM `creature_ai_events` WHERE `creature_id` IN (1379, 1380, 2057, 1981, 2149);
   SELECT `id`, `command` FROM `quest_start_scripts` WHERE `id` IN (273, 309, 454);
   SELECT `id`, `command` FROM `quest_end_scripts` WHERE `id` IN (273, 309, 454);
   SELECT COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 3800001 AND 3800099;
   SELECT COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 3800001 AND 3800099;
   SELECT `condition_entry`, `type`, `value1`, `value2`, `flags` FROM `conditions` WHERE `condition_entry` IN (230121, 230126, 230130, 999);
   ```
   Expected: 0, 0; 214901, 214902 (2149) and 198101 (1981) only; none; none; 0, 0 (the R1 range free); 230121 = (62, flags 3),
   230126 = (25, 2, 100), 230130 = (25, 1, 0) where a shared package is applied (R1 reuses them), 999 = the source not in combat.
6. The quests and their givers (Q1-Q4):
   ```sql
   SELECT `entry`, `Title`, `Method`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `QuestFlags`, `SpecialFlags`, `PrevQuestId`, `NextQuestInChain`, `LimitTime`, `StartScript`, `CompleteScript`, `RewChoiceItemId1`, `RewChoiceItemId2` FROM `quest_template` WHERE `entry` IN (302, 273, 454, 309);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (302, 273, 454, 309);
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (302, 273, 454, 309);
   ```
   Expected: as `w0507`, `w0516` (273: races 589, flags 12, special 2, prev 302; 309: flags 2, special 2, prev 454, limit 0,
   choices 3217 / 6188; start scripts 0); the givers and enders of `rel`.
7. The texts (MI5, MI7, MI8, MI10, MI11):
   ```sql
   SELECT `entry`, `male_text`, `female_text`, `chat_type`, `language_id` FROM `broadcast_text` WHERE `entry` IN (498, 510, 511, 512, 1936);
   SELECT `id`, `command`, `datalong`, `dataint` FROM `creature_ai_scripts` WHERE `id` IN (214901, 214902, 198101);
   ```
   Expected: as `bt:49` (says; 512 language 6, the rest 7); 214901 TALK 512, 214902 and 198101 the flee.
8. The factions (AT4, AT6, MI9, 4.1):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask`, `enemy_faction1`, `friend_faction1` FROM `faction_template` WHERE `id` IN (54, 57, 1618);
   ```
   Expected: as `fac`: 54 hostile to players (mask 1); 57 and 1618 hostile to mask 12 (so to 54's mask 8).
9. Anything else in the sphere (1.2, AT6, lab point 6):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `wander_distance` FROM `creature` WHERE `map` = 0 AND `position_x` BETWEEN -5830 AND -5690 AND `position_y` BETWEEN -3510 AND -3370;
   ```
   Expected: the three camp NPCs and whatever wildlife wanders there (recorded: a hostile in the sphere would be the ambushers'
   first target or One's interference).
10. Config and log (W1): in each world's last startup log the module line (`ldr:21` on a C++ world; `ldr:17` or none on a rows
   world) and any line naming the scripts or the path: `grep -n -E "mod-zone-loch-modan|npc_miran|npc_saean|at_huldar_miran|script_waypoint" Server.log DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. The walk-in spot S: whether -5715.0 -3389.3 is on the road and open ground, its height from the map, and that the walk from it
   enters the sphere (the client's trigger line, if the run's logs carry it, and the server's reply). The stop point 40 yd in.
2. The escort's timing: Miran's walk speed on the wire, the time from acc to 510 and from the raiders' deaths to 498. The windows
   (acc+100..acc+200, k+10..k+70) are set from the path (336 yd to point 19, 67.5 yd more to 23, at about 2.5 yd/s); narrow them
   from the first C++ run, and set the card's timeout (about 420 s) the same way.
3. The way away: whether -5659.5 -3331.7 is reachable on foot and 100 yd past Miran when One gets there; the delay from arrival to
   the fail (the 5 s check).
4. The ambushers' targets (AT6): which of Miran, Huldar or One each attacks first, and whether Saean's attack on Miran comes before
   Miran's own aggro on the hostile Saean. Record the order; the check takes any target.
5. The monster-say record: the texts as One hears them (510, 511, 498 and 1936 in Common; 512 in Dwarvish, garbled); the speaker
   names; Huldar's dialog after the turn-in (454 offered). Set the quotes from the first runs and drop "unverified".
6. Anything else that comes in: every `attack start by <entry> on ` that is not a subject's (wildlife by the camp or the path).
7. Any hostile by the path that One could pull within 40 yd of Miran (the assist, MI4): record its entry and spot; with one, MI4 could
   become an M row of lm-shipment.
8. `.npc aiinfo`'s class strings per world (namespace `mod_zone_loch_modan`, MSVC `struct ` prefix) and the EscortAI line the C++
   prints (`ScriptedEscortAI.cpp:550-555`): set the expects from the first runs.
9. The respawns: `seen 1380` about 300 s after Saean's death with faction 57; `seen 1379` about 60 s after the fail with the flags
   back.
10. The wire forms of the summons' deaths and of `gone 1379` after the path's end (`DisappearAndDie`).

## 8. Coverage check (Opus, 2026-11-11)

Independent inventory of the module (3 names, 4 hooks, 312 + 22 lines of C++, the README and the conf) against the world rows on
fork/1181dev 32c6046b7 and the escort base.

### 8.1 Every row to its card

Read by a card: W2 (all); AT1, AT2, AT4, AT5, AT6, AT11, Q3 (lm-excavation); MI1, MI2, MI3 (both shipment cards); MI14
(lm-shipment-lost); MI5, MI6, MI7, MI9, MI10, MI11, MI12, MI13, Q4 (lm-shipment).

No card: M: W1 (log read, 6.10); E: AT7, MI8, MI19 (recorded only), Q1, Q2; U: W3, AT3, AT8, AT9, AT10, AT12, MI4, MI15, MI16,
MI17, MI18.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/lm-module`), and none changes what a card reads; each is a gameplay
note or a clean-up that needs a decision before any change (A16: the C++ is the reference until proven wrong).

1. **Low.** `lm:173`, `lm:183-191`, `lm:263-266`: Saean's `Reset` is empty and his faction is restored only at his respawn
   (`TEMPFACTION_RESTORE_RESPAWN`), so a Saean who evades alive stays at faction 54 with `m_eventStarted` set until he dies: no new
   ambush until then, and he is a hostile unit standing by two Ironforge NPCs (he turns on them again). In practice Miran and Huldar
   kill him. Fix: if an evade should end the event, clear the flag and restore the faction in `Reset` (or add
   `TEMPFACTION_RESTORE_COMBAT_STOP`); if not, a comment.
2. **Low.** `lm:273-276` against the comment `lm:233-234`: the ambushers are summoned with no attack order, so they pick a target by
   their own aggro (Miran, Huldar or a player, all within 8 yd); the comment says they focus Miran. Fix: `AttackStart(miran)` on each
   summon (in `npc_saeanAI::JustSummoned`, with Miran's guid), or correct the comment.
3. **Low, group only.** `lm:87-88` then `swp` (30000 at point 23): the credit completes 309 for the group, and then
   `ScriptedEscortAI.cpp:214-243` counts every member whose quest is no longer incomplete as lost; within the 30 s wait the 5 s
   check fails the escort, `ResetEscort` puts Miran home and he is gone; the walk to point 24 is lost (the quest stays complete).
   Solo is clean (the cards play solo). Fix: give the credit at point 24 (the path's end), or keep the escort alive once the quest is
   complete. The rows' failure condition reads no quest state, so the rows keep the end in a group (D8).
4. **Trivial.** `lm:82-83`, `lm:93-101`: the raiders are `TEMPSUMMON_TIMED_DESPAWN` 180 s, which removes them even in a fight
   (`TemporarySummon.cpp:39-48`); a raider gone that way never counts as dead, so 511 never comes. Fix:
   `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN`, or count `SummonedCreatureDespawn` too.
5. **Trivial.** `lm:219`, `lm:229`: the `!IsAlive()` tests can never be true (`GetClosestCreatureWithEntry` returns living
   creatures only); `lm:278-282`: the `else return false` is unreachable (the flag and the count are set and cleared together).
   Fix: drop the dead branches.
6. **Trivial.** `lm:122`: `QuestAccept_npc_miran` returns true for every quest. The core ignores the value (`Player.cpp:14993`), but
   `ScriptMgr.cpp:4795-4796` then skips a `CreatureScript` hook on the same creature. No effect today. Fix: return true only for 309.
7. **Doc.** `lm:24-26`: ContentData lists `npc_miran` only (not `npc_saean`, `at_huldar_miran`). Fix: list all three.
8. **Doc.** `readme:15`: "the core gives the creatures their `ai_name`". Miran's and Saean's `ai_name` is '' (`AggressorAI`) and
   nothing else scripts trigger 171 or quest 309, so an unloaded module leaves 273, 454 and 309 impossible. Fix: say so, and name R1
   once it exists.

A core note (not counted, not this module's): `ScriptedEscortAI.cpp:574` reads `GetPosition(fPosX, fPosY, fPosY)` (y overwritten,
z not set), but only in the error branch for a stored combat start more than 1000 yd away (`:570-577`); a normal fight's return
(MI13) does not pass there.

Rows defects: **1**, in one rows wip package `lm-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). The ids:
**3800001-3800099** (the zone id 38 times 100000 plus n: no `\b380[0-9]{4}\b` in `sql/`, `modules/` or `src/` on fork/1181dev,
none in any `test-cases/*/SHEET.md`; far from Teldrassil's 3568001-3568099, Thunder Bluff's 3057001-3057099 and the Undercity and
Silverpine zone ids 1497 and 130), the map events **3800020** (the escort) and **3800040** (the camp ambush), the quest start script
**309** (no `quest_start_scripts` 309 exists); every id stays at or below 16777215 (`generic_scripts.id` / `condition_entry` are
mediumint). One dated update in `sql/database_updates/world/` (the next free stamp at build time, after 20261111160000), a copy in
`sql/d6/loch_modan_as_rows.sql` and its restore file; each id deleted before it is inserted, each statement guarded by `WHERE
EXISTS (... entry 1379 AND script_name = 'npc_miran')` (or 1380 / 'npc_saean' for Saean's rows), the shared conditions by `INSERT
IGNORE`. Described here in prose; the SQL is the wip step's. The models are `sql/d6/redridge_mountains_as_rows.sql` and the Swamp
of Sorrows R1 (an escort started by a quest accept) and Zul'Farrak's / Sunken Temple's `areatrigger_generic_script` rows.

- **R1 (high): neither quest has rows** (D1-D7; D8 per its decision). The package:
  1. Miran 1379 and Saean 1380 get `ai_name` 'EventAI' (inert on a C++ world, 1.8).
  2. The camp ambush: `areatrigger_generic_script` (171, script 3800001, condition 3800002, flags 3 = alive only, not GM). Condition
     3800002 = QUESTTAKEN 9 (273, incomplete). Generic script 3800001 (source and target the player): QUEST_EXPLORED 7 for 273, no
     group, no distance (AT1); then end the script (TERMINATE_SCRIPT 31, "not found") when no living Huldar 2057 or no living Miran
     1379 is within 60 yd (AT10); end it (TERMINATE_CONDITION 32) when the escort's map event 3800020 runs (AT9, condition 3800004 =
     MAP_EVENT_ACTIVE 36 3800020), when Miran or Huldar is in combat (AT8, IS_IN_COMBAT 43 on each as the target, condition 3800003),
     when no living Saean 1380 is within 60 yd, or when the ambush's map event 3800040 already runs (condition 3800005 =
     MAP_EVENT_ACTIVE 3800040, the C++ `m_eventStarted`); then START_MAP_EVENT 61 3800040 on Saean (no time limit, no failure);
     SET_FACTION 22 on Saean, 54, restored at respawn (`datalong2` 1, AT4, AT11); two SUMMON_CREATURE 10 of 1981 by Saean at the
     two spots with the "timed or dead" despawn of 25 s (AT5); ATTACK_START 26, Saean on Miran (AT4). No attack order for the
     ambushers (AT6, as the C++). No SCRIPT_LOADED gate (1.8).
  3. Saean's death: EventAI DEATH 6 on 1380 under condition 3800005: END_MAP_EVENT 62 3800040 (the C++ `JustDied`, AT11).
  4. Quest 309 gets `StartScript` 309. Its `quest_start_scripts` 309: first, end the script on the shared 230121 ("the C++ runs"),
     while 3800020 already runs, and while Miran is in combat (`Start`'s refusals, MI16); then npc flags: remove the quest giver
     flag (MODIFY_FLAGS 4, MI1); no faction change (MI2); START_MAP_EVENT 61 3800020 (no time limit, as `LimitTime` is 0) with the
     failure condition "Miran dead, or the starter dead or beyond 100 yd while Miran is out of combat" (an OR of 230130 and an AND of
     230126 with 999, as Redridge's 3490030 / 3490031) and the failure script 3800021; walk (SET_RUN 25 0); START_WAYPOINTS 60 on his
     own `creature_movement_template` (MI3).
  5. `creature_movement_template` 1379: the 24 points of `swp` copied as points 1-24, wait 30000 at 23.
  6. The points' events (EventAI MOVEMENT_INFORM 29, waypoint motion, under condition 3800004; the inform key is the point less one,
     a wip check): key 18 (point 19): text 510 (MI5); two SUMMON_CREATURE 10 of 2149 by Miran at the two spots, timed despawn 180 s
     (MI6); text 1936 by the first raider (MI7; a buddy TALK on the nearest 2149); ATTACK_START 26, each raider on Miran (MI9). Key
     22 (point 23): text 498 (MI11); QUEST_EXPLORED 7 for 309 with `datalong3` 2 (`GroupEventHappens`, MI11). Key 23 (point 24): the
     quest giver flag back (MODIFY_FLAGS 4), END_MAP_EVENT 62 3800020 in success, DESPAWN 18 (back after his 60 s respawn, MI12).
  7. The 511 line: EventAI DEATH 6 on 2149 under condition 3800004 (inert on a C++ world: 3800020 never starts there), a script on
     Miran: end it when a living 2149 is within 60 yd of him (TERMINATE_SCRIPT 31, "found"), else text 511 by Miran (MI10). Wip
     check: the dying raider is not counted as living at its own DEATH event.
  8. The failure script 3800021: FAIL_QUEST 70 for 309 (`GroupEventFailHappens`), the quest giver flag back, he disappears (the C++
     `ResetEscort` puts him home first; a despawn and a respawn at the spawn give the same, MI14).
  9. The assist (D5): a repeating timer event on 1379 under condition 3800004, out of combat, every 1 s: ASSIST_UNIT 72 with the
     escort's player as target (as the Swamp of Sorrows R1 item 6).
  10. Wip checks: the inform key; the buddy forms of the generic script's ends (the search from the player, 60 yd, as
     `GetClosestCreatureWithEntry` from the player); the summon's despawn-type field; whether the waypoint movement resumes after the
     raiders' fight (MI13); on i1, that trigger 171 never starts 3800040 and the accept never starts 3800020.
  - Not copied: the group-wide "all lost" rule (D8), items 1-6 (the rows keep the C++ behaviour where it is defined: no attack order
    for the ambushers, the 180 s raiders, the event until Saean's death; and they keep the end in a group, item 3).
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for Miran and Saean; lm-excavation, lm-shipment-lost and
  lm-shipment turn green with the same windows and their R1 `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | AT1 on 273 not complete (rows today); AT2 on 273 complete under GM or Saean at 54 (a lost GM gate; on rows today it cannot fall, so it is read as a gate only after R1); AT4 on "Faction: 57." or no Saean attack; AT5 / AT6 on no ambusher or an idle one; AT11 on no respawn or faction 54 kept; MI1 on "npcFlags: 2."; MI2 on any faction change; MI3 on no move; MI5-MI7, MI10, MI11 on a missing text or quest state (rows today: nothing); MI9 on idle raiders; MI12 on no `gone`; MI13 on no move after the fight; MI14 on a quest not failed or no respawn; Q3 / Q4 on no turn-in or no item |
| 2. GM-set vs played | (the character: 4.1) played: the accepts, the walk-ins, the follow, the fights, the run away, the walks, the turn-ins; GM-set: the hops, god mode, the GM pass's `.gm on` (its subject), the reads, the `.go xyz` FALLBACKs |
| 3. places a player cannot reach | none: the camp, the road to Thelsamar and the excavation are open ground; the hops replace rides |
| 4. which world | `.npc aiinfo` class of Miran (and Saean) (W2) in each card's Setup |
| 5. shortcut kills | none: the ambushers, Saean and the raiders die to One's, Miran's and Huldar's hits; no `.aoedamage`, no `.die` |
| 6. anchored windows | `g`, `w` / `t` (the walk-in), `k`, `r`, `acc`, `amb`, `h`, `l`, `f`, each set by the act and inside its step; FALLBACK clock windows only where a mode may stay silent (no `wait_for`) |
| 7. scaled | none (the full walk and the full respawns are played; the longest wait is Saean's 300 s) |
| 8. what the card does not see | the E and U rows (section 3); the raiders' and ambushers' flights; the facing (a shot at h+1); items 1-6 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("Script not found" lines on a rows world are the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-loch-modan/`, `rows:<stamp of lm-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop (two in lm-excavation: Jern for the accept, then the walk-in spot), `.god on`, the W2 reads; the quests by their own dialogs or `quests_rewarded`; no clear (every hostile met is a subject) |
| 12. the lead's faction | One (Alliance): the quests are Alliance only, the NPCs Ironforge's (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead faction.
   - Default: **One** (Alliance) for all three cards: the quests are Alliance only and the NPCs Ironforge's.
   - Alternative: Pali (the other Alliance lead), the same plan; no Horde lead can take the quests.
2. How R1 credits 273 on the trigger.
   - Default: QUEST_EXPLORED in the `areatrigger_generic_script` 3800001, its row flagged "alive only, not GM" (the C++'s gates).
   - Alternative: an `areatrigger_involvedrelation` (171, 273) row, simpler, but the core's path there has no GM gate
     (`MiscHandler.cpp:806-815`), so a GM would get the credit (D9 would become rows wrong).
3. The 511 line on rows (MI10).
   - Default: an EventAI DEATH event on the raider under the escort's map event that says 511 by Miran when no living raider is
     left within 60 yd.
   - Alternative: a death counter in the map event's data (a new core command); not worth it for two summons.
4. The GM pass in lm-excavation (AT2).
   - Default: keep it (about 40 s): the GM gate is a C++ branch, and R1 must copy it.
   - Alternative: drop it; AT2 becomes U.
5. The Respawn step in lm-excavation (AT11).
   - Default: keep it (300 s): it proves Saean's faction comes back, which R1's SET_FACTION must copy.
   - Alternative: drop it; AT11 keeps only "Saean dies" (a premise) and the restore becomes U.
6. The lost check's shape on rows (D8).
   - Default: the map event's failure condition on the starter alone, out of combat by condition 999, as the Redridge and Swamp of
     Sorrows packages; the group case is a U row (MI17), D8 stays open with no card.
   - Alternative: a new core condition "every online group member of the starter dead or beyond N yd" (shared with Redridge and
     Swamp of Sorrows).
7. The way away in lm-shipment-lost.
   - Default: One runs north along the road on foot (played) to a spot 150 yd from the camp; `.go xyz` to it as the FALLBACK,
     recorded.
   - Alternative: `.go xyz` at acc+4 (deterministic, GM).
8. The rows' assist breadth (D5).
   - Default: R1 assists only the escort's player (ASSIST_UNIT on the map event's target); the C++ helps any player within 40 yd, a
     difference no solo card sees; recorded, accepted in R1's header.
   - Alternative: no assist row at all (D5 open, as Redridge's).
9. Module defects 1-6.
   - Default: notes; the cards play solo, kill Saean and the raiders at once, and never meet them.
   - Alternative: fix the module (items 1, 2 and 4 change behaviour) and copy each fix to the rows in the same package.

## Counts

38 mechanic rows: M 20, E 7, U 11. 19 of the 20 M are read by a card; W1 has none (a log read). Q3 and Q4 (E) are read too.

| Class | Rows |
|---|---|
| M (20) | W1, W2, AT1, AT2, AT4, AT5, AT6, AT11, MI1, MI2, MI3, MI5, MI6, MI7, MI9, MI10, MI11, MI12, MI13, MI14 |
| E (7) | AT7, MI8, MI19, Q1, Q2, Q3, Q4 |
| U (11) | W3, AT3, AT8, AT9, AT10, AT12, MI4, MI15, MI16, MI17, MI18 |

D: 12:

| Class | Count | D |
|---|---|---|
| open | 1 | D8 |
| module wrong | 0 | |
| rows wrong | 7 | D1, D2, D3, D4, D5, D6, D7 |
| accepted | 0 | |
| equal on both | 4 | D9, D10, D11, D12 |

Module defects: 8 items: low 3 (items 1, 2, 3), trivial 3 (items 4, 5, 6), doc 2 (items 7, 8); plus one core note (not counted).
Rows defects: 1 (R1 high). Rows wip: **needed** (R1, one package `lm-rows`, ids 3800001-3800099, map events 3800020 and 3800040,
quest start script 309).

Old cards: none touch the module (the hits are other ids; section 2).

Open checks: 10 (6.1-6.10).

New cards: 3, all led by One (Alliance):

| Folder | Cards |
|---|---|
| `Resupplying-the-Excavation` | lm-excavation |
| `Protecting-the-Shipment` | lm-shipment-lost, lm-shipment |
