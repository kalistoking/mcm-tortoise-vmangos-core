# Mulgore (map 1, zone 215): the audit sheet

Opus 5.5, 2026-11-10 (EPIC10.33, board task MU1 step 1; MU2 = the module defect list of 8.2). Same structure as
`test-cases/Elwynn-Forest/SHEET.md` and `test-cases/Dun-Morogh/SHEET.md`; the gossip precedent is `test-cases/Shadowfang-Keep`
(sfk-prisoners: `.modify faction 35` so a hostile NPC talks to the Alliance One; not needed here, the cards play Orko, 4.1). the owner’s rule of 2026-11-02: a zone is done
like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that differ from
the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (PV5, SK3 ...) are cited in the quotes of the cards to be
generated; D-numbers are the parity differences of section 1.6.

It covers the whole module `modules/mod-zone-mulgore`: **two** registered names (`mu:98-112`):
- `npc_plains_vision` (`mu:59-95`): an `npc_escortAI` for The Plains Vision 2983, the spirit wolf summoned when a player drinks the
  Water of the Seers 4823 (spell 4981) at the Tribal Fire of Bloodhoof Village (quest 772 "Rite of Vision"). At its first update it
  starts its `script_waypoint` path with no player tied to it, walks 19 points to Seer Wiserunner at the foot of Thunder Bluff and is
  removed there (`mu:77-89`; `ScriptedEscortAI.cpp:256-283`).
- `npc_skorn_whitecloud` (`mu:38-57`): the gossip hooks of Skorn Whitecloud 3052. Greeting text 522 with his quest menu, and the
  option "Tell me a story, Skorn." while quest 770 is not rewarded; the option shows text 523 (the story).

With them, the base data those hooks lean on: the two templates, Skorn's spawn, the vision's 19 `script_waypoint` points, spell 4981
and its focus (the Tribal Fire 2914), the Water item, the texts 522 / 523, and the quests 770 / 772 around them.

**Count:** 23 mechanic rows: M 14, E 3, U 6 (13 M read by a new card; W1 is a log read for the lab). **Cards: 2** new (`mu-` prefix, none
exist): mu-plains-vision and mu-skorn-story. No old card covers the module. **Rows: none exist** on fork/1181dev. Nothing names 2983,
3052, 4981 or the guid 26779 in `creature_ai_events`, `creature_movement_template`, `gossip_menu` / `gossip_menu_option`,
`conditions` or any script table. There is no `sql/d6/mulgore_*` and nothing in `sql/wip_updates`. On a rows world the vision
stands at the fire, and Skorn has no story. **A rows wip package is needed** (R1, R2; section 8.2). **D: 9** (open 0, rows wrong 4,
accepted 1, equal on both 4, module wrong 0). **Module defects (MU2): 5 items** (trivial 2, doc 3). **Rows defects: 2** (R1 high:
the vision has no rows; R2 medium: Skorn's story has no rows).
**Character (4.1):** both cards play **Orko**, the level 60 Orc Warrior (Horde, alone). Skorn, Zarlman and the guards are friendly to him,
so the earlier FALLBACKs for an Alliance One (a faction change on Skorn, `.gm on` past the guards) are gone; only `.additem 4823`
(771 is a gathering round of Mulgore), the hops and god mode remain. SK5 stays unreachable (770 is dropped by an item).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-mulgore/` on fork/1181dev **bfc12d0a1**, read by `git show` (this worktree is tc/mu-sheet off fork
  tc/cards-new-way 1b4653395). 114 + 22 lines of C++, the README and the conf:
  - `mu` = `src/mulgore.cpp` (114):
    - header `mu:17-22` (`SD%Complete: 100`; `SDComment: Quest support: Skorn Whitecloud: Just a story if not rewarded for quest`
      `mu:20`); ContentData `mu:24-26` (names only `npc_skorn_whitecloud`).
    - Skorn's hello `mu:38-49`: `PrepareQuestMenu` if he is a quest giver `mu:40-41`; `if (!GetQuestRewardStatus(770))`
      ADD_GOSSIP_ITEM(GOSSIP_ICON_CHAT, "Tell me a story, Skorn.", GOSSIP_SENDER_MAIN, GOSSIP_ACTION_INFO_DEF) `mu:43-44`;
      `SEND_GOSSIP_MENU(522)` `mu:46`; `return true` `mu:48`.
    - Skorn's select `mu:51-57`: on GOSSIP_ACTION_INFO_DEF `SEND_GOSSIP_MENU(523)` `mu:53-54`; `return true` `mu:56`.
    - `struct plainVisionAI : public npc_escortAI` `mu:59-90`: the constructor calls `Reset()` and sets `isEngaged = false`
      `mu:61-65`; `Reset` empty `mu:69-71`; `WaypointReached` empty `mu:73-75`; `UpdateEscortAI` `mu:77-89`: the first call sets
      `isEngaged` and `Start(false, 0, nullptr, false)` (walk, no player, no quest, no instant respawn) `mu:79-83`; then
      `SelectHostileTarget` / `DoMeleeAttackIfReady` `mu:85-88`.
    - `GetAI_plainVision` `mu:92-95`; `AddSC_mulgore` `mu:98-112` (vision `mu:102-105`, Skorn `mu:107-111`, legacy `RegisterSelf`).
  - `ldr` = `src/mod_zone_mulgore_loader.cpp` (22): conf `mod-zone-mulgore.Enable`, default true. The lines are
    "[mod-zone-mulgore] disabled by mod-zone-mulgore.Enable -- no script registered" (`ldr:17`) or "[mod-zone-mulgore] Mulgore's
    scripts registered from the module" (`ldr:21`); `AddSC_mulgore` at `ldr:20`.
  - `conf` = `conf/mod-zone-mulgore.conf.dist` (12, `Enable = 1`); `readme` = `README.md` (17; the switch `readme:11-15`: unloaded,
    "the core gives the creatures their `ai_name`").
- **Rows**: none (above). The sketch of the wip package is in section 8.2.
- **World** (all in `sql/`, identical in this worktree and on fork/1181dev):
  - `w0510` = `database_updates/world/20260510092659_world.sql` (`creature_template` replaced whole):
    - The Plains Vision 2983 (`w0510:4487`): level 7, 251 hp, faction 35, `npc_flags` 0, `speed_walk` 2, `speed_run` 1.14286,
      detection 18, `unit_flags` 0, type 1 (beast), `ai_name` '', `movement_type` 0, inhabit 3, `flags_extra` 2 (NO_AGGRO),
      `gossip_menu_id` 0, `script_name` 'npc_plains_vision'. The base row (`base/tw_world_creature_template.sql:117`) has 228 hp.
    - Skorn Whitecloud 3052 (`w0510:4555`): level 21, 631 hp, faction 104, `npc_flags` 3 (gossip + quest giver), scale 1.35,
      `unit_flags` 4608 (PVP 0x1000 + IMMUNE_TO_NPC 0x200), type 7, `ai_name` '', `gossip_menu_id` 0, `equipment_id` 3052,
      `flags_extra` 524298 (0x80000 + SUMMON_GUARD 0x8 + NO_AGGRO 0x2), `script_name` 'npc_skorn_whitecloud'. The base row has
      531 hp.
    - Seer Wiserunner 2984 (`w0510:4488`, faction 104, `npc_flags` 2); Zarlman Two-Moons 3054 (`w0510:4557`).
  - `cre` = `base/tw_world_creature.sql:58`:
    - Skorn: guid 26779, map 1, -2335.79 -354.018 -8.70432, o 5.0091, 30 s.
    - Zarlman: guid 26870, -2243.48 -405.843 -9.34157, 30 s; 5.7 yd from the fire.
    - Wiserunner: guid 26570, -1508.91 367.215 62.8244, 30 s.
    - **No `creature` row of 2983**; it exists only as the summon. Neighbours (map 1, 2D distance):
      - of the fire: Kar Stormsinger 3690 (35.2), Maur Raincaller 3055 (guid 26893, 37.6), two riding kodos (38-40);
      - of Skorn: Seikwa 10050 (4.4), Magrin Rivermane 6776 (17.0), Vira Younghoof 5939 (21.4), Waya Tallgrain 60652 (28.0),
        Innkeeper Kauth 6747 (30.3), **Brave Ironhorn 3212** (guid 25222, `MovementType` 2, 31.7), Baine Bloodhoof 2993 (39.1);
      - of Wiserunner: nothing within 40 yd.
  - `swp` = `base/tw_world_script_waypoint.sql:44`: 2983, points 0-18.
    - Point 0 is at -2237.22 -402.207 -9.42413, wait 10000 ms; it is 3.4 yd from the fire and 7.2 yd from Zarlman, 110 yd from Skorn.
    - Points 1-17 have wait 0.
    - Point 18 is at -1516.17 350.146 62.5674, wait 5000 ms; it is 18.6 yd from Wiserunner.
    - The path is 1171.7 yd in 3D, points 0 to 18 (cumulative per point in 7.1).
  - `spl` = `base/tw_world_spell_template.sql:4168`: 4981 'Inducing Vision'.
    - effect1 41 (SUMMON_WILD), target A1 18 (TARGET_LOCATION_CASTER_DEST, `SpellDefines.h:43`), misc 2983.
    - **requiresSpellFocus 9**, castingTimeIndex 9, durationIndex 21, rangeIndex 1, interruptFlags 15, auraInterruptFlags 15373.
    - The cast time and the duration behind the two indexes are DBC values not in the repo (lab point 1, open check 4).
  - `itm` = `base/tw_world_item_template.sql:169`, as `20260505222630_world.sql:4847`: 4823 'Water of the Seers'.
    - class 12 (quest), flags 64, `max_count` 1, `spellid_1` 4981, charges -1 (used up).
  - `w0508` = `database_updates/world/20260508192404_world.sql:832`: gameobject 2914 'Tribal Fire'.
    - type 8 (SPELL_FOCUS), data0 9 (the focus id), data1 10 (the radius, yd), data2 2061.
    - `bgo` = `base/tw_world_gameobject.sql:56`: guid 20336, map 1, -2240.45 -400.991 -9.42564.
  - `w0507` = `database_updates/world/20260507165648_world.sql`:
    - 770 'The Demon Scarred Cloak' (`w0507:1738`): races 434 (Horde), level 12, started by the item 4854, no objective, ends at
      Skorn.
    - 771 'Rite of Vision' (`:1739`, Zarlman's first).
    - 772 'Rite of Vision' (`:1740`): races 434, SrcItem 4823, no objective, reward spell 1126, NextQuestInChain 773; objectives
      "Consume the Water of the Seers in front of the tribal fire in Bloodhoof Village and follow the vision once it appears.".
    - 773 'Rite of Wisdom' (`:1741`); 861 'The Hunter's Way' (`:1816`).
  - `w0507b` = `database_updates/world/20260507184157_world.sql`:
    - Skorn ends 770 (`w0507b:1015`) and gives 861 (`:7182`).
    - Zarlman gives 771 and 772 (`:7183`, `:7184`) and ends 771 (`:1017`).
    - Wiserunner ends 772 (`:982`) and gives 773 (`:7139`).
    - The base copies are `base/tw_world_creature_*relation.sql:39`.
  - The texts:
    - `ntx` = `base/tw_world_npc_text.sql:54`: 522 -> broadcast 2467, 523 -> broadcast 2471.
    - `bt` = `base/tw_world_broadcast_text.sql:49`: 2467 "Come closer, young one. In my time I could hear the flutter of a prey's
      beating heart, but now you must speak up if you want your words heard."; 2471 "I have run through these plains for many, many
      seasons. ..." (the Ghost Howl story); 2469 "Tell me a story, Skorn." (the option's text).
    - `ngo` = `base/tw_world_npc_gossip.sql:39`: (26779, 522).
    - `gm` = `base/tw_world_gossip_menu.sql:41`: menu **523 is taken** (texts 1040 / 4985 under conditions 98 / 99, a warrior
      trainer's menu); menu 522 is free.
    - `gmo` = `base/tw_world_gossip_menu_option.sql:52`: menu 0 holds the default options, one per `npc_option_npcflag` (option 0
      QUESTGIVER flag 2, vendor 4, ...); none for flag 1 (GOSSIP).
    - **No `conditions` row** of type 8 with value1 770.
  - `fac` = `base/tw_world_faction_template.sql:51`:
    - 35: faction 31, flags 0, our 0, friendly 1, hostile 0, friend1 31; friendly to players, not "neutral to all".
    - 104: faction 81, flags 0, our 4, friendly 4, hostile 2 (hostile to the Alliance): Skorn, Zarlman, Maur Raincaller,
      Wiserunner, Kar Stormsinger.
    - 105: faction 81, flags 2081, our 5, friendly 4, hostile 10 (the Alliance and monsters): the guards Brave Ironhorn 3212
      (`w0510:4699`) and Bluffwatcher 3084 (`w0510:4584`), level 55, `flags_extra` 525312.
    - The masks: 1 player, 2 Alliance, 4 Horde, 8 monster.
- **Core** on fork/1181dev bfc12d0a1 (read by `git show`):
  - The AI choice: `CreatureAISelector.cpp:44-46` (the script's `GetAI` first), `:52-73` (`ai_name`), `:82-99` (the permit loop),
    `:101-105` (NullCreatureAI).
  - The permits: `AggressorAI.cpp:25-32` (PROACTIVE unless NO_AGGRO and not neutral to all); `ReactorAI.cpp:26-32` (REACTIVE if
    NO_AGGRO or neutral to all); `CreatureAI.h:418-423` (the permit values). **Both 2983 and 3052 get `ReactorAI` without the
    module.**
  - `Creature.cpp:2533-2551`: `CanInitiateAttack` is false with NO_AGGRO (`:2547`). `Creature.h:52-81`: the `flags_extra` enum.
  - The escort, `AI/ScriptedEscortAI.cpp`:
    - constructor `:26-46` (`m_uiWPWaitTimer` 2500 `:30`, `:44`);
    - `MoveInLineOfSight` `:136-166` (`CanInitiateAttack` `:143`); `JustDied` `:168-178`; `JustRespawned` `:180-195`;
      `EnterEvadeMode` `:197-212`;
    - `IsPlayerOrGroupDeadOrAway` `:214-243` (false with no player, `:242`);
    - `UpdateAI` `:245-330`:
      - the waypoint wait only out of combat `:248`;
      - the end of the path `:256-283`: `ResetCreature` `:260`, no return to start, `SetFlag(UNIT_NPC_FLAG_QUESTGIVER)` `:274`,
        `DisappearAndDie` `:275`;
      - the next point `MovePoint` with pathfinding and walk `:292-297`;
      - the player check `:308-327` (skipped with no player);
      - `UpdateEscortAI` `:329`;
    - `MovementInform` `:371-433` (the wait `wp.WaitTimeMs + 1` `:429`);
    - `FillPointMovementListForCreature` `:435-447` (`GetPointMoveList` by entry = `script_waypoint`);
    - `Start` `:468-527`:
      - "EscortAI Start with 0 waypoints (possible missing entry in script_waypoint)." `:487-491`;
      - `UNIT_NPC_FLAG_NONE` `:513`, `SetWalk(!run)` `:519`, ESCORTING `:521`;
    - `GetAIInformation` `:550-555` ("EscortAI. Player %u [maxDist=%f]. State=0x%x", "CurrentWaypoint: %u/%u. ...").
  - `ScriptMgr.cpp`: the `script_waypoint` load `:5286-5333`; `OnGossipHello` `:4609-4625`; `OnGossipSelect` `:4683-4717`.
    `ScriptMgr.h`: `SCRIPT_COMMAND_START_WAYPOINTS` 60 `:283-289` (struct `:1691-1700`: datalong source, datalong2 start point,
    datalong3 initial delay, datalong4 repeat); DESPAWN_CREATURE 18 `:159`.
  - Waypoints and the summon's rules:
    - `ScriptCommands.cpp:2679-2696` (START_WAYPOINTS -> `MoveWaypoint`); `WaypointManager.h:30-36` (`PATH_FROM_ENTRY` 2);
      `WaypointManager.cpp:167-250` (`creature_movement_template`).
    - `CreatureEventAI.cpp:120-150`: a summon's SPAWNED rules run at `OnAddToWorld`; `CreatureEventAI.h:50` (SPAWNED 11, mode
      0 / 1 / 2).
  - The summon and its speed:
    - `SpellEffects.cpp:2583-2660` (`EffectSummonWild`: duration `:2609`, TIMED_DEATH_AND_DEAD_DESPAWN unless 0 `:2610`, at the
      caster `:2640-2645`, `SummonCreature` `:2648`); `TemporarySummon.cpp:198-217` (TIMED_DEATH_AND_DEAD_DESPAWN).
    - `Unit.cpp:78-81` (base walk 2.5 yd/s), `:7724` (times `speed_walk`): **5 yd/s for 2983**.
  - Gossip:
    - `NPCHandler.cpp:371-406` (`HandleGossipHello`: `GetNPCIfCanInteractWith` `:378`; `OnGossipHello` `:401`, else
      `PrepareGossipMenu(GetDefaultGossipMenuId)` + `SendPreparedGossip` `:403-404`).
    - `Player.cpp:3314-3360` (`CanInteractWithNPC`: hostile -> no `:3351-3352`; in combat -> no `:3355-3356`).
    - `Player.cpp:14045-14232` (`PrepareGossipMenu`: menu-0 options `:14067-14068`, QUESTGIVER gives no option `:14100-14102`,
      `PrepareQuestMenu` `:14232`); `:14236-14280` (`SendPreparedGossip`); `:14406-14415` (`GetGossipTextId(source)` = `npc_gossip`);
      `:15858-15870` (`GetQuestRewardStatus`).
  - Commands:
    - `.npc aiinfo` `Commands.cpp:10715-10751` (AIName, the class by `typeid`, ScriptName, the despawn type of a temp summon, then
      `GetAIInformation`); `.npc info` `:3409-3447`; `.modify faction` `:7263-7320`.
    - `.quest add` `:4110-4156` (refuses an item-started quest `:4130-4143`).
  - `Conditions.h`: QUESTREWARDED 8 (`:77`), FLAG_REVERSE_RESULT 0x1 (`:496`).
- `cons` ='s the port notes (boot 2026-11-02): w1 logs "ERROR:Script not found:
  npc_plains_vision." (`cons:487`) and "ERROR:Script not found: npc_skorn_whitecloud." (`cons:550`).

World convention: ONE card per subject, the same file run on a C++ world (i2 / w2: the module loaded) and on a rows
world (i3 / w1: the module not loaded, `cons:487`, `:550`). The world picks the mode; the card neither cleans nor switches it. The
C++ is the reference unless proven wrong (A16). A premise failure is "nelze posoudit", not red. Every card lists both of its runs
.

**World proof: in game, for the vision only.** `.npc aiinfo` on a summoned vision prints the class `plainVisionAI` (in namespace
`mod_zone_mulgore`) and an "EscortAI ..." line on a C++ world, and `ReactorAI` on a rows world without R1 (`CreatureEventAI` after
R1). ScriptName is `npc_plains_vision` on both (`CreatureAISelector.cpp:44-46`, `:82-99`; `Commands.cpp:10715-10751`).
mu-plains-vision records it at the drink (W2).

**Skorn has no module AI** (`mu:107-111` registers only gossip hooks): `.npc aiinfo` on him reads `ReactorAI` on both worlds (W3).
So mu-skorn-story has no in-game world proof. It is recorded against its run's world, as every card is (`drc` N1), and the module's
state of that world is the lab’s log read W1 (6.9). DECISIONS 2 offers the alternative.

Classes: **M** measurable (wire / chat / combat log / console / Lua / GM read), **E** eyes or a chance, **U** unobservable (the
reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

Marks: `f` the far use, `d` the drink's `seen 2983`, `p0` the first `move 2983` (to point 0), `p1` the move to point 1, `e` the
vision's last move (to point 18), `g` the `gone 2983`, `k` Skorn's gossip opened, `t` the story selected.

## 1. Inventory

### 1.1 Units, items, objects, quests (map 1)

| Entry | Name | Facts | Spawn | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 2983 | The Plains Vision | level 7, 251 hp, faction 35, beast, walk x2 (5 yd/s), NO_AGGRO (`w0510:4487`) | **none**; summoned by 4981 at the drinker (`SpellEffects.cpp:2640-2648`) | `plainVisionAI` (`mu:59-95`) | `ReactorAI` (permit: NO_AGGRO, `ReactorAI.cpp:26-32`); `CreatureEventAI` after R1 |
| 3052 | Skorn Whitecloud | level 21, 631 hp, faction 104 (hostile to the Alliance), gossip + quest giver, IMMUNE_TO_NPC, NO_AGGRO, SUMMON_GUARD (`w0510:4555`, `fac:51`) | 26779, -2335.79 -354.018 -8.70432, 30 s (`cre:58`) | `ReactorAI` + the module's gossip hooks | `ReactorAI`, the core's gossip |
| 2984 | Seer Wiserunner | ends 772, gives 773 (`w0507b:982`, `:7139`) | 26570, -1508.91 367.215 62.82 (`cre:58`) | default | default |
| 3054 | Zarlman Two-Moons | gives 771 / 772 (`w0507b:7183-7184`) | 26870, 5.7 yd from the fire (`cre:58`) | default | default |
| 2914 (GO) | Tribal Fire | spell focus 9, radius 10 yd (`w0508:832`) | 20336, -2240.45 -400.991 -9.43 (`bgo:56`) | | |
| 4823 (item) | Water of the Seers | quest item, use: 4981, used up, one at a time (`itm:169`) | SrcItem of 772 | | |
| 4981 (spell) | Inducing Vision | SUMMON_WILD 2983 at the caster, needs focus 9 (`spl:4168`) | | | |
| 770 (quest) | The Demon Scarred Cloak | Horde, started by the item 4854, ends at Skorn (`w0507:1738`, `w0507b:1015`) | | | |
| 772 (quest) | Rite of Vision | Horde, from Zarlman, SrcItem 4823, no objective, ends at Wiserunner (`w0507:1740`) | | | |

No other creature, gameobject, areatrigger, event or spell of the zone is named by the module.

### 1.2 The way in

- **The fire:** `.go creature 26870` puts One on Zarlman, 5.7 yd from the fire (inside its 10 yd focus radius) and 7.2 yd from
  point 0. **The far spot:** `.go creature 26893` puts One on Maur Raincaller, 37.6 yd from the fire. **Skorn:** `.go creature 26779`.
- No `game_tele` row is needed. The cards play Orko (Horde), for whom Bloodhoof Village is friendly; for an Alliance player two cautions would hold:
  - Skorn (faction 104) and Wiserunner refuse an Alliance player's gossip (`Player.cpp:3351-3352`).
  - The Horde guards (faction 105, hostile to the Alliance, level 55, detection 18 yd: Brave Ironhorn 25222 patrols 31.7 yd from
    Skorn; the Bluffwatchers 3084 of Thunder Bluff near the path's end) attack an Alliance player inside their aggro radius, about
    13 yd for a level 60 against a level 55. The hops land outside it, but a patrol may pass, and a 1170 yd walk will pass some
    (lab point 4); Orko meets none of this.
- The vision itself is friendly to everyone (faction 35, NO_AGGRO) and ignores the player entirely (no player link, PV9).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); w1 logs "Script not found: npc_plains_vision" / "npc_skorn_whitecloud" (`cons:487`, `:550`) | the world log at start: a log read for the lab (6.9) | M | n/a | none (the run starts after the world's start) |
| W2 | the vision's AI | class `plainVisionAI` (`mu:92-95`, `CreatureAISelector.cpp:44-46`) | class `ReactorAI` (`ai_name` '', permit loop `:82-99`); after R1 `CreatureEventAI` | `.npc aiinfo` on the vision after the drink, reply waited for: `plainVisionAI` on i2 / w2, `ReactorAI` (or `CreatureEventAI`) on i3 / w1 | M | n/a (the proof) | mu-plains-vision |
| W3 | Skorn's AI | `ReactorAI`: the module gives him no `GetAI` (`mu:107-111`) | `ReactorAI` | none: the same on both, so it proves no world | U | = | none (mu-skorn-story records its run's world, DECISIONS 2) |
| W4 | the module unloaded while running | a vision already summoned keeps its AI; Skorn's hooks go at once | the core's gossip from the next hello; a new vision gets `ReactorAI` | none: `module unload` is a console command | U | D9 | none |

### 1.4 The Plains Vision (2983), "PV"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PV1 | the Water works only within 10 yd of a Tribal Fire | core: `requiresSpellFocus` 9 (`spl:4168`), the fire's focus 9 / radius 10 (`w0508:832`) | the same | far use from Maur Raincaller (37.6 yd), mark f: forbid `seen 2983` f..f+8; bag count 4823 = 1 after a `.gps` barrier | M | = | mu-plains-vision |
| PV2 | the drink summons one vision at the drinker | core: SUMMON_WILD at TARGET_LOCATION_CASTER_DEST (`SpellEffects.cpp:2583-2660`) | the same | wire `seen 2983` within 40 s of the use (the cast time is open, lab point 1), mark d; premise: a missing summon is "nelze posoudit" | M | = | mu-plains-vision |
| PV3 | the Water is used up | `itm:169` (charges -1) | the same | Lua bag count of 4823 = 0 at d+3 | M | = | mu-plains-vision |
| PV4 | the vision starts its escort at its first update: walk, no player, no quest, npc flags cleared | `mu:79-83`; `ScriptedEscortAI.cpp:468-527` (flags `:513`, walk `:519`) | **nothing**: `ReactorAI` stands where it was summoned (R1) | `.npc aiinfo` at d+3 (W2): on C++ the "EscortAI. Player 0" line; on rows no such line | M | D1 | mu-plains-vision |
| PV5 | 2.5 s after the summon it walks to point 0 (by the fire) and waits there 10 s | the constructor's wait 2500 (`ScriptedEscortAI.cpp:30`, `:44`), `MovePoint` walk (`:292-297`), the wait `:429` (`swp:44` point 0 wait 10000) | nothing (R1) | wire `move 2983 walk to -2237 -402` (within 2 yd) d..d+8, mark p0; then `move 2983 walk to -2177 -454` (point 1) **not before** p0+10 and by p0+16, mark p1 | M | D1 | mu-plains-vision |
| PV6 | it walks the 19 points at 5 yd/s to Seer Wiserunner | `script_waypoint` 2983 points 1-18 (`swp:44`), walk, pathfinding (`ScriptedEscortAI.cpp:292-297`); `speed_walk` 2 (`Unit.cpp:7724`) | nothing (R1) | wire `move 2983 walk to` point 4 (-2052 -355) by p1+50, point 9 (-1829 -30) by p1+150, point 18 (-1516 350) by p1+270, mark e (each "walk", never "run"); One follows (FollowUnit) | M | D1 | mu-plains-vision |
| PV7 | at point 18 it waits 5 s and is removed (no corpse, no return) | the end of the path: `ResetCreature`, QUESTGIVER flag, `DisappearAndDie` (`ScriptedEscortAI.cpp:256-283`) | nothing (R1): the summon stays until its duration ends (open check 4) | wire `gone 2983` e+5..e+20 near Wiserunner, mark g; an eyes shot at e+2 (the wolf at the Seer) | M | D2 | mu-plains-vision |
| PV8 | the quest-giver flag set in the frame of its removal | `ScriptedEscortAI.cpp:274-275` (core; the vision has no quest) | none | none: set and removed in one update; no client sees it | U | = | none |
| PV9 | no player is tied to it: it does not wait for, follow or fail with the drinker; no quest credit | `Start(false, 0, ...)` (`mu:82`); the player check skipped (`ScriptedEscortAI.cpp:308-327`, `:242`); 772 has no objective (`w0507:1740`) | none | none: a vision left alone stops with its grid, so "it walks on without the player" has no observable (lab point 3) | U | = (n/a on rows) | none |
| PV10 | it never attacks by sight | NO_AGGRO: `CanInitiateAttack` false (`Creature.cpp:2547`, `ScriptedEscortAI.cpp:143`) | the same (`ReactorAI`) | forbid `attack start by 2983 on ` d..g (on rows d..the step end) | M | D3 | mu-plains-vision |
| PV11 | attacked: it fights back in melee, its walk pauses, it evades back to its path | `mu:85-88`, `ScriptedEscortAI.cpp:248`, `:197-212` | `ReactorAI` melee, no path | none: faction 35 is friendly to the Alliance and the Horde (`fac:51`), so no player can attack it; a creature's attack would be chance | U | D4 | none |

### 1.5 Skorn Whitecloud (3052), "SK", and the quests, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SK1 | the greeting: text 522 ("Come closer, young one. ...") | `SEND_GOSSIP_MENU(522)` (`mu:46`) | the core: menu 0, the text from `npc_gossip` (26779, 522) (`ngo:39`; `Player.cpp:14406-14415`) | Lua `GetGossipText()` contains "Come closer, young one" at k (`bt:49` 2467) | M | D5 | mu-skorn-story |
| SK2 | the quest menu comes with the greeting (861 'The Hunter's Way' for Orko, 770 not taken) | `PrepareQuestMenu` (`mu:40-41`) | `PrepareQuestMenu` in `PrepareGossipMenu` (`Player.cpp:14232`) | Lua `GetGossipAvailableQuests()` returns 861 'The Hunter's Way' first and `GetGossipActiveQuests()` nothing at k | M | D6 | mu-skorn-story |
| SK3 | the option "Tell me a story, Skorn." while 770 is not rewarded | `mu:43-44` | **none**: menu 0 has no option for the GOSSIP flag (`gmo:52`; R2) | Lua `GetGossipOptions()` at k: exactly one option, "Tell me a story, Skorn." | M | D7 | mu-skorn-story |
| SK4 | the option shows the story, text 523 | `mu:53-54` | none (R2) | `SelectGossipOption(1)` at t; `GetGossipText()` contains "I have run through these plains" by t+3 (`bt:49` 2471) | M | D7 | mu-skorn-story |
| SK5 | with 770 rewarded the option is gone | `mu:43` | none (R2's condition) | none: 770 is a Horde quest started by an item; `.quest add` refuses it (`Commands.cpp:4130-4143`) and One cannot reward it (DECISIONS 3) | U | D8 | none |
| SK6 | hostile to the Alliance: no gossip for an Alliance player | base: faction 104 (`fac:51`), `Player.cpp:3351-3352` | the same | none: the cards play Orko (Horde), so the refusal never arises | E | = | none |
| Q1 | the Rite of Vision chain: Zarlman gives 772 with the Water, Wiserunner ends it, no objective | `w0507:1739-1741`, `w0507b:982`, `:7183-7184` | the same | none: base data; Orko gets the Water by FALLBACK `.additem 4823` (771 is a gathering round) | E | = | none |
| Q2 | 770 ends at Skorn; Skorn gives 861 | `w0507:1738`, `:1816`, `w0507b:1015`, `:7182` | the same | none: Horde quests, base data | E | = | none |

### 1.6 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the vision's walk | the escort: point 0 after 2.5 s, 10 s wait, 18 more points at walk (`mu:79-83`) | stands where summoned (`ReactorAI`) | **rows wrong** (R1) | PV4-PV6 |
| D2 | the vision's end | removed 5 s after point 18 | stays until the spell's duration ends (perhaps never, open check 4); each drink adds one more | **rows wrong** (R1) | PV7 |
| D3 | sight aggro | none (NO_AGGRO) | none (NO_AGGRO) | **equal on both** | PV10 |
| D4 | the vision attacked | melee, the walk pauses, evade back to the path | `ReactorAI` melee | **accepted**: unreachable (no player can attack faction 35) | PV11 |
| D5 | the greeting text | 522 by the hook | 522 by `npc_gossip` | **equal on both** | SK1 |
| D6 | the quest menu | `PrepareQuestMenu` by the hook | the same by the core | **equal on both** | SK2 |
| D7 | the story option and its text | option + text 523 | no option | **rows wrong** (R2) | SK3, SK4 |
| D8 | the option hidden after 770 | `GetQuestRewardStatus(770)` | nothing to hide | **rows wrong** (R2's condition); not read by a card | SK5 |
| D9 | the rows on a C++ world; the module unloaded at run time | the module's AI and hooks | after R1 / R2 not read (1.7); after an unload the rows act from the next summon / hello | **equal on both** by design | W4 |

### 1.7 Under the loaded module (what R1 / R2 would add on a C++ world)

| Rows write (R1 / R2) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` 'EventAI' for 2983 | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); `.npc aiinfo` prints the name only |
| `creature_ai_events` / `creature_ai_scripts` for 2983 | no | no `CreatureEventAI` is made |
| `creature_movement_template` 2983 and its `creature_movement_scripts` | no | read only by START_WAYPOINTS; the escort reads `script_waypoint` (`ScriptedEscortAI.cpp:435-447`) |
| `creature_template.gossip_menu_id` for 3052, the two new `gossip_menu`, the option, the condition | no | `GossipHello` returns true (`mu:48`), so `PrepareGossipMenu` is never called (`NPCHandler.cpp:401-404`); the select goes to `mu:51-57` |

Verdict: nothing doubles. The R1 / R2 rows must use new ids and must not touch `script_waypoint` (the C++ reads it).

## 2. Existing cards (read)

None touches the module. Searched `test-cases/` (this worktree) and trt `Claude outputs/karty/test/` (494 files) for Skorn, Plains
Vision, Mulgore, Zarlman, Wiserunner, Water of the Seers, Rite of Vision and the ids 2983, 3052, 26779, 26870, 26570, 4823, 4981:
- `karty/test/ar25b.toml`: "15117 3052 hp" (another unit's hp numbers).
- `dungeon-entries.json`: 4823 in an id list of entries (not the item).
- `bs_cards.py` / `REVIEW-bs-r254.md`: 2983 as a `Commands.cpp` line number.
- `INDEX.md` "MU1"-like tokens: other cards' row ids (brd-plugger, fe-mushgog, wc-mutanus).

Nothing to rewrite or retire.

## 3. Gap classes (every E and U line)

- **E** (3): SK6 (an Alliance player would need a faction change to talk to Skorn; the cards play Orko, so it never arises), Q1 (the chain is not played; the Water is a
  FALLBACK `.additem`), Q2 (Horde quests, base data).
- **U** (6):
  - W3: Skorn has no module AI; the same on both worlds.
  - W4: `module unload` is a console command.
  - PV8: a flag set in the frame of the removal.
  - PV9: a vision without a nearby player stops with its grid.
  - PV11: no player can attack faction 35 (D4 accepted).
  - SK5: 770 is started by an item dropped by Ghost Howl and `.quest add` refuses it (DECISIONS 3).
- **M without a card** (1): W1, a log read for the lab (6.9).

## 4. Party

- **Orko alone** (`party = ["Orko"]`, `group = false`, no `companion`): the level 60 Orc Warrior, Horde (4.1). A Horde lead takes no
  bots: they are all Human.
- `.god on` in each Setup (god mode is on in every card).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature`, `.additem 4823`, `.npc aiinfo`, `.gps`, and in
  mu-plains-vision the cleanup `.die` of a vision left standing on a rows world. The follow is made as a player, GM off.
- No bots, no group.

### 4.1 Character and faction

Mulgore is Horde, so both cards play **Orko** (`card.rs` `HORDE_LEADS`: Orko the Orc Warrior, Rogo the Orc Rogue; trt release
`11b20228`). The earlier plan played the Alliance Human One and needed FALLBACKs only because he is the wrong faction: a faction
change on Skorn, `.gm on` past the Horde guards, and the Water by `.additem` because Zarlman refuses an Alliance player. With a
Horde lead those go. The player masks of `fac:51`: an Alliance player reacts to 2, a Horde player to 4.

Every unit a card meets, and how it treats Orko:

| Unit | Role | Faction (`fac:51`) | For Orko (Horde) |
|---|---|---|---|
| Skorn Whitecloud 3052 | gossip (the module's hooks), ends 770, gives 861 | 104, hostile 2 | talks (`Player.cpp:3351-3352` refuses only the Alliance); 861 shows in his quest menu (races 434, no class, level 10), so SK2 reads it |
| Zarlman Two-Moons 3054 | gives 771 / 772 (the Water) | 104 | friendly, not used: 771 asks for Well Stones and Ambercorn from round Mulgore (`w0507:1739`), so the Water is a FALLBACK `.additem` |
| Seer Wiserunner 2984 | ends 772 | 104 | friendly, only the path's end |
| Maur Raincaller 3055, Kar Stormsinger 3690 | hop spot | 104 | friendly |
| Brave Ironhorn 3212, Bluffwatcher 3084 | guards | 105, hostile 10 | friendly (105's friendly mask is 4), so no `.gm on` for the follow |
| The Plains Vision 2983 | the subject | 35 | friendly (every player) |
| Tribal Fire 2914 | spell focus | GO faction 0 | usable |

Per card:
- **mu-plains-vision**: the Water is used from the bag as a player, far from the fire (PV1) and at it (PV2). Orko walks from Maur
  Raincaller to the fire and follows the wolf with `FollowUnit`, GM off. FALLBACKs kept: the hop to Maur Raincaller, `.god on`, and
  `.additem 4823` (Q1: the chain's 771 is a gathering round of Mulgore). Q1 stays E: the chain is not played.
- **mu-skorn-story**: Skorn talks to Orko, so no faction change and no Restore step. FALLBACKs kept: the hop to Skorn and `.god on`.
  SK2 now reads 861 in the quest menu; SK5 (the option hidden after 770) stays U, since 770 starts from an item dropped by Ghost Howl
  and `.quest add` refuses it.
- Both cards keep `.gps` and `.npc aiinfo` as GM reads.

## 5. Card plan (2 cards)

| Card | Folder | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| mu-plains-vision | `Plains-Vision` | i2 / w2 | i3 / w1 | Setup; Far; Drink; Start; Walk; End | W2, PV1-PV7, PV10 | about 460 s on C++ (rows before R1: about 90 s, then "nelze posoudit") |
| mu-skorn-story | `Skorn-Whitecloud` | i2 / w2 | i3 / w1 | Setup; Greeting; Story | SK1-SK4 | 60 s |

How each card tells the modes apart:
- mu-plains-vision: W2 at the drink, `.npc aiinfo` with the vision selected, the class asserted as a premise and recorded against the
  run's world (`drc` N1).
- mu-skorn-story: no in-game proof (W3); it is recorded against its run's world, and the lab’s W1 log read (6.9) states the module's
  state of each world.
- Nothing else in either card switches on the mode; the expected results differ only where a D says so.

Expected:
- mu-plains-vision: green on C++. **Red on rows at Start** (D1: no `move 2983`) until R1 is applied. Walk and End then read nothing
  and are "nelze posoudit" by their premise (no p1 mark), not a second red.
- mu-skorn-story: green on C++. **Red on rows at Greeting's option read and at Story** (D7) until R2. Its greeting text and quest
  menu (D5, D6) are green on both.

**Split across worlds:** yes. Each card is one file run on the C++ world and on the rows world; map 1 is per world, so the two runs
share nothing. **Within one world:**
- The order is mu-skorn-story (about 45 s) -> mu-plains-vision (about 5.5 min), one One at a time.
- No other card may stand within about 200 yd of the vision's path while mu-plains-vision runs (lab point 3).
- No cut into sub-cards: the vision is one unit on one walk; Skorn is one unit at one place.

### 5.1 Card spec

Build them with a generator `test-cases/Mulgore/mu_cards.py` that copies the helpers of `test-cases/Elwynn-Forest/el_cards.py` as
they stand (the `.npc aiinfo` read waited for, the bag count, the `use` of a bag item by its link, the `.gps` barrier, the marks and
the clock `until`s).

Each card's `[card]`:
- `dungeon = "Mulgore"`, `family = "mu"`, `suites = ["Mulgore"]`, `covers = ["modules/mod-zone-mulgore/"]`;
- `depends` = the module and `trt:crates/trt/`, plus the R1 / R2 update once it exists;
- a header comment naming the C++ run (i2 / w2), the rows run (i3 / w1) and the world proof (W2, or "none, W3" for Skorn);
- `trash = "keep"` (no hostile is within reach of the hops).

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, the hop of 1.2, wait 8 s; the premises; `.gm off`.
  `forbid_err` from Setup.
- **Played where a player can**: the Water is used from the bag (`UseContainerItem` over the bags for `item:4823:`); Skorn's gossip
  is opened by a click on him (`{ click = guid }`, `reference_card_click_and_leash`) and the option by `SelectGossipOption`; the
  vision is followed by `FollowUnit('target')` (card Lua cannot move One otherwise).
- **Every window hangs on a mark set by the act and ends inside its step.**

Per card (as built in `mu_cards.py`, played by Orko, 4.1):
- **mu-plains-vision**:
  - Setup: `.gm on`, `.god on`, `.go creature 26893` (Maur Raincaller, 37.6 yd from the fire); `.additem 4823` only if the bag has
    none (FALLBACK, Q1); premises: bag count 4823 = 1, Orko within 15 yd of Maur; `.gm off`; the build-proof `.npc aiinfo` is not
    needed here (Start reads it).
  - Far: use the Water from the bag, mark f; forbid `seen 2983` f..f+8 with a `.gps` barrier inside (PV1); bag count 4823 = 1.
  - Drink: walk straight toward the fire to -2238.04 -394.42, 7 yd short of it (the line to Zarlman's spot meets the fire; premises
    `reached X` and a `.gps` read within 9 yd of the fire); use the Water; wire `start 4981 by player` within 3 s (PV2). The cast
    takes 30 s (first runs), so the summon is read in Start.
  - Start (from the cast's start): `seen 2983` within 40 s (PV2), mark d and the Lua clock; the first move 1.5-4.5 s after `seen`:
    - bag count 4823 = 0 at d+3 (PV3);
    - `.gm on`, pick the vision, `.npc aiinfo`, the class `plainVisionAI` or `ReactorAI` / `CreatureEventAI` as the W2 premise, and the
      "EscortAI. Player 0" line (PV4, D1);
    - `.gm off`, pick the vision as a player, `FollowUnit`, renewed until d+17;
    - wire `move 2983 walk to` point 0 within 9 s of the step start (PV5); no move for 9 s after it; point 1 at 9..16 s after it; forbid
      `attack start by 2983 on ` (PV10).
  - Walk: `FollowUnit` every 2 s with a `.gps` of the selected wolf, until it is within 20 yd of point 18 (mark e, and the flag the
    End reads):
    - premise: its move to point 2 within 25 s of the Walk's start (a standing wolf, D1, makes the Walk "nelze posoudit");
    - expect point 4 within 45 s, point 9 within 135 s, point 18 before the step's end (PV6; the windows allow 15 %); forbid `move 2983 run to ` and
      `attack start by 2983 on `;
    - the eyes shot of the wolf at the Seer, 2 s after e (PV7).
  - End (premise: the loop flag): wire `gone 2983` within 22 s of the End's start (PV7, D2); forbid `seen 2983` for 5.5 s after the
    `gone`; cleanup: a vision still standing is picked and `.gm on`, `.die`, `.gm off` (not judged).
- **mu-skorn-story**:
  - Setup: `.gm on`, `.god on`, `.go creature 26779`; Orko within 20 yd of Skorn; `.npc aiinfo` on Skorn (the build proof of
    `lab = false`, W3 recorded, no clause on the class); `.gm off`. No faction change.
  - Greeting: click Skorn (by guid), mark k; premise: the gossip frame is open; the text contains "Come closer, young one" (SK1, D5);
    `GetGossipAvailableQuests()` first entry "The Hunter's Way" and `GetGossipActiveQuests()` none (SK2, D6);
    `GetGossipOptions()` returns exactly one option, "Tell me a story, Skorn." (SK3, D7: red on rows until R2).
  - Story (premise: the option exists): `SelectGossipOption` by the option's text, mark t; the text contains "I have run through these
    plains" at t+3 (SK4); an eyes shot of the frame; `CloseGossip()`.
  - No Restore step: nothing was changed.

## 6. Open checks (the lab, read-only)

Nine points (eight SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 3, 4 and 9 decide whether a world can run the cards.

1. The templates as each world has them (W2, W3, PV4-PV7, PV10, SK6):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `speed_walk`, `speed_run`, `detection_range`, `type`, `ai_name`, `movement_type`, `inhabit_type`, `gossip_menu_id`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (2983, 3052, 2984, 3054);
   ```
   Expected 2983: 7, 251, 35, 0, 0, 2, 1.14286, 18, 1, '', 0, 3, 0, 2, `npc_plains_vision`. 3052: 21, 631, 104, 3, 4608, 1, 1.14286,
   18, 7, '', 0, 1, 0, 524298, `npc_skorn_whitecloud` (`w0510:4487`, `:4555`).
2. The spawns, the addon and nothing spawning the vision (1.1, 1.2):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `movement_type`, `spawn_flags` FROM `creature` WHERE `id` IN (2983, 3052, 2984, 3054) OR `guid` IN (26893, 25222);
   SELECT * FROM `creature_addon` WHERE `guid` IN (26779, 26570);
   SELECT `id`, `command`, `datalong` FROM `generic_scripts` WHERE `command` = 10 AND `datalong` = 2983;
   ```
   Expected: 26779, 26870, 26570, 26893 and 25222 (`MovementType` 2) as `cre:58`; no 2983; no addon; no summon script.
3. The vision's path (PV5-PV7):
   ```sql
   SELECT `entry`, `pointid`, `location_x`, `location_y`, `location_z`, `waittime` FROM `script_waypoint` WHERE `entry` = 2983 ORDER BY `pointid`;
   ```
   Expected: 19 rows, 0-18, waits 10000 at 0 and 5000 at 18, the rest 0 (`swp:44`).
4. The spell, the item and the fire (PV1-PV3, D2):
   ```sql
   SELECT `entry`, `name`, `requiresSpellFocus`, `castingTimeIndex`, `durationIndex`, `rangeIndex`, `interruptFlags`, `effect1`, `effectImplicitTargetA1`, `effectMiscValue1` FROM `spell_template` WHERE `entry` = 4981;
   SELECT `entry`, `name`, `class`, `flags`, `max_count`, `spellid_1`, `spellcharges_1` FROM `item_template` WHERE `entry` = 4823;
   SELECT `entry`, `type`, `name`, `data0`, `data1` FROM `gameobject_template` WHERE `entry` = 2914;
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z` FROM `gameobject` WHERE `id` = 2914;
   ```
   Expected: 4981 focus 9, cast index 9, duration index 21, range 1, 15, 41, 18, 2983; 4823 class 12, flags 64, max 1, 4981, -1;
   2914 type 8, data0 9, data1 10; guid 20336 at -2240.45 -400.991 -9.43 and any other Tribal Fire within 40 yd of Zarlman. Also,
   from the world's DBC tools if 230 has them: the milliseconds of SpellCastTimes 9 and of SpellDuration 21.
5. The texts (SK1, SK3, SK4):
   ```sql
   SELECT `ID`, `BroadcastTextID0`, `Probability0` FROM `npc_text` WHERE `ID` IN (522, 523);
   SELECT `npc_guid`, `textid` FROM `npc_gossip` WHERE `npc_guid` = 26779;
   SELECT `entry`, `male_text` FROM `broadcast_text` WHERE `entry` IN (2467, 2469, 2471);
   ```
   Expected: 522 -> 2467, 523 -> 2471; (26779, 522); the three texts of the sources list.
6. The gossip menus and the condition R2 would need (SK3-SK5, D7, D8):
   ```sql
   SELECT `entry`, `text_id`, `condition_id` FROM `gossip_menu` WHERE `entry` IN (522, 523) OR `text_id` IN (522, 523);
   SELECT `menu_id`, `id`, `option_text`, `option_id`, `npc_option_npcflag`, `action_menu_id`, `condition_id` FROM `gossip_menu_option` WHERE `menu_id` IN (0, 522, 523) OR `option_broadcast_text` = 2469;
   SELECT `condition_entry`, `type`, `value1`, `flags` FROM `conditions` WHERE `type` = 8 AND `value1` = 770;
   ```
   Expected: menu 523 = (1040, 98), (4985, 99) only; no menu 522; no menu with text 522 / 523; menu 0's 16 defaults (none with
   flag 1); no option with 2469; no condition.
7. Nothing else scripts the two units (D1, D2, D7):
   ```sql
   SELECT `id`, `creature_id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` IN (2983, 3052);
   SELECT `entry`, `point` FROM `creature_movement_template` WHERE `entry` IN (2983, 3052);
   SELECT `id`, `command`, `datalong` FROM `creature_ai_scripts` WHERE `datalong` IN (2983, 3052);
   SELECT `entry`, `script_name` FROM `gameobject_template` WHERE `entry` = 2914;
   SELECT `id`, `command`, `datalong` FROM `spell_scripts` WHERE `id` = 4981;
   ```
   Expected: none, none, none, '' (no script on the fire), none.
8. The quests and their givers (Q1, Q2, SK2, SK5):
   ```sql
   SELECT `entry`, `Title`, `RequiredRaces`, `PrevQuestId`, `NextQuestInChain`, `SrcItemId`, `ReqItemId1`, `ReqCreatureOrGOId1` FROM `quest_template` WHERE `entry` IN (770, 771, 772, 773, 861);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `id` IN (3052, 3054, 2984);
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `id` IN (3052, 3054, 2984);
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask` FROM `faction_template` WHERE `id` IN (35, 104);
   ```
   Expected: as `w0507:1738-1741`, `:1816`, `w0507b` and `fac:51` (sources list).
9. Config and log (W1, PV9): in each world's last startup log the module line (`ldr:21` on a C++ world; `ldr:17` or none on a rows
   world) and any line naming the scripts or the escort: `grep -n -E "mod-zone-mulgore|npc_plains_vision|npc_skorn_whitecloud|EscortAI
   Start with 0 waypoints|script_waypoint" Server.log DBErrors.log`. Also each world's `GridUnload` (expected 0) and the
   visibility distance on continents (`Visibility.Distance.Continents`; the follow needs One within it).

## 7. Notes for the first runs, lab questions

1. The Water's cast time (castingTimeIndex 9) and whether the client shows a cast bar: record the time from the use to `seen 2983`;
   if it is over 40 s, widen the Drink window. Record the wire form of the cast line (a location summon has no unit target).
2. The vision's despawn type and duration on `.npc aiinfo` (`Commands.cpp:10715-10751` prints the temp summon's despawn type):
   record it on both worlds. On a rows world, D2's "stays" lasts this long; if it is infinite, every rows run leaves a wolf at the
   fire unless the End cleanup removes it.
3. The follow: the vision walks only while its grid is active. If One falls behind (a guard fight, a stuck `FollowUnit`), the wolf
   may stop in an idle grid and the Walk windows run out. Record the `.gps` of One and the wolf's last `move` line. The path,
   cumulative from point 0 at 5 yd/s: point 1 79.5 yd (15.9 s), 4 250.5 (50.1 s), 9 649.7 (129.9 s), 13 1039.4 (207.9 s), 18
   1171.7 (234.3 s). Pathfinding may lengthen a leg; the windows allow about 15 %.
4. Horde guards on the path (Bloodhoof's braves, Thunder Bluff's guards near point 14-18): with `.gm off` and `.god on` (Orko, Horde; DECISIONS 1) none
   attacks; with `.gm off` record every `attack start by <guard> on player` and whether the follow survived it.
5. `.npc aiinfo`'s class string per world (namespace `mod_zone_mulgore`, MSVC `struct ` prefix): set the expect from the first runs.
6. Skorn: if the click opens no frame for Orko, record `.npc info` "Unit Flags" and "Faction Template" and whether Skorn was in combat.
7. SK2 expects 861 'The Hunter's Way' first in Skorn's quest list for Orko (a warrior, level 60); if it does not show, the clause is red on both worlds alike: read the lab’s quest SELECT (6.8). The story option is chosen by its text, not its index.

## 8. Coverage check (Opus, 2026-11-10)

Independent inventory of the module (2 names, 114 + 22 lines of C++, the README and the conf) against the world rows on fork/1181dev
bfc12d0a1.

### 8.1 Every row to its card

Read by a card: W2; PV1-PV7; PV10 (mu-plains-vision); SK1-SK4 (mu-skorn-story).

No card: M: W1 (log read, 6.9); E: SK6, Q1, Q2; U: W3, W4, PV8, PV9, PV11, SK5.

### 8.2 Module defects (the MU2 list) and rows defects

MU2 is a fix on a branch off fork/1181dev bfc12d0a1 (`fix/mu2`). None changes behaviour, so no card reads one:

1. **Doc.** `mu:17-26`: the header names only Skorn (`SDComment` `mu:20`, ContentData `mu:24-26`). The vision and quest 772 are
   missing. Fix: add `npc_plains_vision` to ContentData and "Quest support: 772 (the Plains Vision's walk)" to the comment.
2. **Doc.** `readme:13-15`: "the core gives the creatures their `ai_name`". Both `ai_name`s are '' today (`w0510:4487`, `:4555`),
   so an unloaded module leaves a vision that stands (`ReactorAI`) and a Skorn without his story. Fix: say so, and name the rows
   (R1 / R2) once they exist, as `dm`'s README does.
3. **Trivial.** `mu:61-75`: the constructor's `Reset()` call and the empty `Reset` / `WaypointReached` do nothing. `isEngaged`
   repeats what the escort already knows (`HasEscortState(STATE_ESCORT_ESCORTING)`). Fix: start the escort with
   `if (!HasEscortState(STATE_ESCORT_ESCORTING)) Start(...)` and drop the flag; same behaviour.
4. **Trivial.** `mu:85-88`: the override repeats the base `UpdateEscortAI` (`ScriptedEscortAI.cpp:351-369`) after the start. Fix:
   call the base after the start; same behaviour.
5. **Doc.** `mu:19` `SD%Complete: 100` and `mu:20`: the story is "just a story". Note in the header that the vision walks with no
   player tied to it (PV9): it neither waits for the drinker nor fails without him. Whether 1.12 behaved so is not proven here, so
   it is not claimed as a defect.

Data note, no defect: 251 hp (`w0510:4487`) vs 228 in the base row is a Turtle data change; it touches no mechanic.

Rows defects: **2**, both needing a rows wip package (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). Ids come
from a free block noted in the update's header as `r150` does (`20261020150500_world.sql:1-16`). Every id stays at or below 16777215
(`generic_scripts.id` / `condition_entry` are mediumint). Each update is idempotent (DELETE + INSERT) with an undo note.

- **R1 (high): the vision has no rows**. On a rows world it stands at the fire (D1, D2), so 772's "follow the vision" has nothing to
  follow. The package:
  1. `UPDATE creature_template SET ai_name = 'EventAI' WHERE entry = 2983` (undo: '').
  2. A `creature_ai_events` row for 2983: SPAWNED (11), mode 0 (a summon's SPAWNED rules run at `OnAddToWorld`,
     `CreatureEventAI.cpp:120-150`), chance 100, no repeat, action1 -> a `creature_ai_scripts` id.
  3. That script: START_WAYPOINTS (60), datalong `PATH_FROM_ENTRY` 2 (`WaypointManager.h:34`), datalong2 0 (the first point),
     datalong3 2500 (the escort's first wait, `ScriptedEscortAI.cpp:30`), datalong4 0 (no repeat).
  4. `creature_movement_template` 2983: the 19 points of `swp:44` in order, at the table's first-point convention (check against an
     existing row). Waits 10000 at the first and 5000 at the last, 0 between; orientation 0 (or the heading to the next point).
     The last point's `script_id` -> a `creature_movement_scripts` id.
  5. That script: DESPAWN_CREATURE (18) on the source, delay 0 (the 5000 wait has passed before the script runs; check whether this
     core runs a point's script at arrival or after the wait, and put the 5000 as the script's delay if at arrival).
  6. Walk: waypoint movement walks by default (`WaypointMovementGenerator.cpp:98`); `speed_walk` 2 is the template's.
  7. Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI`. mu-plains-vision's Start, Walk and End turn green with the
     same windows (2.5 s initial delay, 10 s at point 0, 5 s at the end).
  - Not needed in R1: a quest link (PV9: the C++ has none), the QUESTGIVER flag (PV8), a combat pause (PV11, unreachable).
  - Do not copy into `script_waypoint` or change it: the C++ reads it (1.7).
- **R2 (medium): Skorn's story has no rows**. On a rows world he greets with 522 and shows his quests, but no option (D7). The
  package:
  1. Two `gossip_menu` rows in the new block: menu A with `text_id` 522 and menu B with `text_id` 523. **Not 523 as a menu id**:
     that menu is a warrior trainer's (`gm:41`).
  2. A `gossip_menu_option` on menu A: id 0, icon 0 (chat), `option_text` 'Tell me a story, Skorn.', `option_broadcast_text`
     2469, `option_id` 1 (GOSSIP), `npc_option_npcflag` 1, `action_menu_id` = menu B, `condition_id` = C.
  3. `conditions` C: type 8 (QUESTREWARDED), value1 770, flags 1 (REVERSE): "770 not rewarded" (`Conditions.h:77`, `:496`).
  4. `UPDATE creature_template SET gossip_menu_id = <menu A> WHERE entry = 3052` (undo: 0). The greeting stays 522 either way:
     `npc_gossip` (26779, 522) wins over the menu's text (`Player.cpp:14406-14415`); keep both.
  5. The quest menu needs nothing: `PrepareGossipMenu` adds it (`Player.cpp:14232`).
  6. Post-check: mu-skorn-story's option and story reads turn green on rows.
  - SK5 (D8) has no card. Its condition is read by the lab’s SELECT (6.6) after the apply.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | PV1 falls on a summon away from the fire; PV2 / PV3 on no wolf / a kept Water; PV4-PV7 on the absent `move` / `gone` lines (they will on rows until R1); PV10 on an attack line; SK1-SK4 on the frame's text and options (SK3 / SK4 will on rows until R2) |
| 2. GM-set vs played | (the character: 4.1) played: the Water from the bag (twice), the walk followed, the click on Skorn, the option chosen; GM-set: `.additem`, the hops, god mode, the reads (the follow is a player's, GM off) |
| 3. places a player cannot reach | none: Bloodhoof Village and the path to Thunder Bluff are open ground |
| 4. which world | mu-plains-vision: `.npc aiinfo` class (W2); mu-skorn-story: none in game (W3), the run's world + the lab’s W1 (DECISIONS 2) |
| 5. shortcut kills | none judged; the End cleanup `.die`s a vision left standing on a rows world (not judged) |
| 6. anchored windows | `f`, `d`, `p0`, `p1`, `e`, `g`, `k`, `t`, each set by the act and inside its step |
| 7. scaled | none: the 10 s, the 5 s and the 234 s walk run in full |
| 8. what the card does not see | the E and U rows (section 3); MU2 (no behaviour); SK5 / D8 (770 is not reachable) |
| 9. console errors | `forbid_err` from Setup; none expected on C++ (the 19 points exist, so no "0 waypoints" line) |
| 10. staleness | `depends` = `modules/mod-zone-mulgore/`, `trt:crates/trt/`, and the R1 / R2 update once it exists |
| 11. Setup does only its subject | one hop, the Water, `.god on`, the faction change for Skorn; no trash clear |

## DECISIONS candidates

1. The follow in mu-plains-vision.
   - Default (decided with the Orko change, 4.1): `.gm off` with `.god on`, as a player. The guards of Bloodhoof and Thunder Bluff are
     friendly to a Horde Orko; lab point 4 records any fight that breaks the follow.
   - Alternative: `.gm on` for the follow, as planned for an Alliance One.
2. mu-skorn-story's world proof (W3).
   - Default: none in game. The run is recorded against its world (i2 / w2 C++, i3 / w1 rows), and the lab’s W1 log read (6.9) confirms
     each world's module state.
   - Alternative: fold Skorn into mu-plains-vision as its first steps, so the vision's `.npc aiinfo` proves the world for both. The
     cost: one longer card, and a Skorn red mixed into the vision's run.
3. SK5 (the option hidden after 770).
   - Default: U. The quest is item-started (the item drops from Ghost Howl), `.quest add` refuses it, and there is no GM reward
     command for a quest not in the log, even for the Horde Orko. R2 still writes the condition, and the lab reads it (6.6).
   - Alternative: play the item's source (kill Ghost Howl, take the cloak, hand 770 in at Skorn) as a long card, only if SK5 is wanted.

## Counts

23 mechanic rows: M 14, E 3, U 6. 13 of the 14 M are read by a card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (14) | W1, W2, PV1, PV2, PV3, PV4, PV5, PV6, PV7, PV10, SK1, SK2, SK3, SK4 |
| E (3) | SK6, Q1, Q2 |
| U (6) | W3, W4, PV8, PV9, PV11, SK5 |

D: 9:

| Class | Count | D |
|---|---|---|
| open | 0 | |
| module wrong | 0 | |
| rows wrong | 4 | D1, D2, D7, D8 |
| accepted | 1 | D4 |
| equal on both | 4 | D3, D5, D6, D9 |

MU2: 5 items: trivial 2 (items 3, 4), doc 3 (items 1, 2, 5). Rows defects: 2 (R1 high, R2 medium). Rows wip: **needed** (R1 + R2,
one package).

Old cards: none touch the module (the hits are other ids; section 2).

New cards: 2:

| Folder | Cards |
|---|---|
| `Plains-Vision` | mu-plains-vision |
| `Skorn-Whitecloud` | mu-skorn-story |
