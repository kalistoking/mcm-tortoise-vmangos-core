# Orgrimmar (map 1, zone 1637): the audit sheet

Opus 5.5, 2026-11-10 (EPIC10 zone sheet, board task OG1 step 1). Same structure as `test-cases/Elwynn-Forest/SHEET.md` and
`test-cases/Dun-Morogh/SHEET.md`. the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the flat
cards; measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven
wrong, A16). Row ids (SH5, W2 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of
section 1.5.

It covers the whole module `modules/mod-zone-orgrimmar`: **one** registered name, `npc_shenthul` (`og:127-136`), a `ScriptedAI` for
Shenthul 3401, the Rogue Trainer of the Cleft of Shadow, plus a quest-accept hook (`og:117-125`). Together they run the Horde
rogues' quest 2460 "The Shattered Salute": accept it from Shenthul, he salutes 6 s later, and the player has 60 s to salute him back
(the `/salute` text emote with him targeted). The salute completes the quest. With no salute the quest fails. With it the base data
the script leans on: Shenthul's template and his one spawn, quest 2460, its relations and the next quest 2458, his faction, and the
grunts around him. The file header also names `npc_thrall_warchief` and quest 6566 (`og:20`, `og:26`), but the module has **no code**
for either (module defect 1).

**Count:** 19 mechanic rows: M 9, E 6, U 4 (8 M read by the one new card; W1 is a log read for the lab). **Cards: 1** new (`og-`
prefix, none exist): og-shenthul-salute. **It needs a Horde seat** (a Horde rogue of level 20 or more; section 4). No old card touches
the module. **Rows: none exist.** With the module off, Shenthul is a `ReactorAI` (empty `ai_name`, `CreatureAISelector.cpp:82-99`,
`ReactorAI.cpp:26-32`), and 2460 can be taken but never completed. **D: 7** (rows wrong 1, open 0, accepted 4, equal on both 2;
module wrong 0). **Module defects: 6 items** (doc 2, low 2, trivial 2). **Rows defects: 1** (R1 high: the whole quest; a rows wip
package specified in 8.2).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-orgrimmar/` on fork/1181dev **bfc12d0a1**, read by `git show` (this worktree is tc/og-sheet off
  fork tc/cards-new-way 1b4653395; `orgrimmar.cpp` is byte-equal in both; the module's last code change is 0c037d8b1, comment cleanup;
  795198132 made it). 189 lines in all:
  - `og` = `src/orgrimmar.cpp` (138): header `og:17-22` (`SDComment: Quest support: 2460, 6566` `og:20`); ContentData `og:24-27`
    (`npc_shenthul` `og:25`, `npc_thrall_warchief` `og:26`); `QUEST_SHATTERED_SALUTE` 2460 (`og:41`); `npc_shenthulAI : public
    ScriptedAI` (`og:44-110`); the constructor calls `Reset()` (`og:46-49`); state `CanTalk`, `CanEmote`, `Salute_Timer`,
    `Reset_Timer`, `playerGUID` (`og:51-55`); `Reset` (`og:57-64`: both flags false, `Salute_Timer` 6000, `Reset_Timer` 0, GUID 0);
    `ReceiveEmote` (`og:66-76`: `TEXTEMOTE_SALUTE` from a player with 2460 incomplete (`og:68`), and only while `CanEmote` (`og:70`)
    -> `AreaExploredOrEventHappens(2460)` `og:72`, `Reset` `og:73`); `UpdateAI` (`og:78-109`: the open window counts `Reset_Timer`
    down and, at 0, fails 2460 for `playerGUID` if he is on the map and still incomplete, then `Reset` (`og:80-92`); the pending count
    `Salute_Timer` runs while `CanTalk && !CanEmote` and at 0 does emote 66 `EMOTE_ONESHOT_SALUTE` (`og:98`), opens the window
    (`og:99`) for 60 s (`og:100`) (`og:94-103`); then plain melee (`og:105-108`)); `GetAI` (`og:112-115`);
    `QuestAccept_npc_shenthul` (`og:117-125`: quest 2460 only (`og:119`): C-style casts of `pCreature->AI()` set `CanTalk` and
    `playerGUID` (`og:121-122`); returns true for every quest `og:124`); `AddSC_orgrimmar` (`og:127-136`: name `og:132`, `GetAI`
    `og:133`, `pQuestAcceptNPC` `og:134`, `RegisterSelf` `og:135`).
  - `ldr` = `src/mod_zone_orgrimmar_loader.cpp` (22): conf `mod-zone-orgrimmar.Enable`, default true (`ldr:15`); the lines
    "[mod-zone-orgrimmar] disabled by mod-zone-orgrimmar.Enable -- no script registered" (`ldr:17`) or "[mod-zone-orgrimmar]
    Orgrimmar's scripts registered from the module" (`ldr:21`), `AddSC` at `ldr:20`.
  - `conf` = `conf/mod-zone-orgrimmar.conf.dist` (12, `Enable = 1` at `conf:12`); `readme` = `README.md` (17; the switch
    `readme:11-15`: "the core gives the creatures their `ai_name`" `readme:15`).
- **Rows**: none. No `creature_ai_events` / `creature_ai_scripts` row for 3401, no `quest_start_scripts` for 2460 (its `StartScript`
  and `CompleteScript` are 0, `w0507:2582`), and no `ai_name` for 3401, in any file under `sql/` on fork/1181dev (`git grep` for 3401,
  2460, `npc_shenthul`, Shenthul; the hits are the template, the spawn, the quest and the relations below). The census docs on
  fork/1181dev do not name the unit either.
- **World** (`sql/` on fork/1181dev, read by `git show`):
  - `w0510` = `database_updates/world/20260510092659_world.sql`: **template 3401** (`w0510:4877`): 'Shenthul' 'Rogue Trainer',
    `gossip_menu_id` 50199, level 60, 4532 hp, faction **126**, **`npc_flags` 19** (gossip 1 | quest giver 2 | trainer 16),
    **`unit_flags` 4608** = 0x1000 PVP | 0x200 `IMMUNE_TO_NPC` (not immune to players), `trainer_class` 4 (rogue), detection 18 yd,
    `ai_name` '', **`flags_extra` 524298** = 0x80000 PVP | 0x8 `SUMMON_GUARD` | 0x2 `NO_AGGRO` (`Creature.h:53`, `:55`, `:71`),
    `script_name` 'npc_shenthul'. Neighbours: Orgrimmar Grunt 3296 (`w0510:4779`: level 55, faction 85, `flags_extra` 525312 incl.
    0x400 `GUARD`, `ai_name` 'EventAI', `script_name` 'npc_guard_emote'); Gest 3327 and Ormok 3328, rogue trainers (`:4804`,
    `:4805`, faction 29); Zando'zan 3402 (`:4878`, faction 1373); Therzok 6446 (`:7011`, faction 83, quest giver); Thrall 4949
    (`:6075`: faction 125, `ai_name` 'EventAI', **`script_name` ''**: no script would find `npc_thrall_warchief`).
  - `cre` = `base/tw_world_creature.sql:59`: **guid 6594, map 1, 1771.21 -4284.42 7.84054, o 5.75959, respawn 300 s, wander 0,
    movement 0, `spawn_flags` 0**; no later update moves or deletes 6594. Within 40 yd (same line): Therzok 6446 (guid 3370, 4.8 yd),
    Zando'zan 3402 (6595, 8.6 yd), Ormok 3328 (6593, 14.6 yd), **Orgrimmar Grunts 3296: 7942 (21.3 yd), 7945 (22.9 yd), 10352
    (33.2 yd, z 27), 3389 (35.7 yd, z -7.9)**, Gest 3327 (3454, 21.7 yd).
  - `fac` = `base/tw_world_faction_template.sql:51` (no later update touches these ids): **126** = faction 530 (Darkspear Trolls),
    flags 0, our 4, friendly 4, **`hostile_mask` 2** (hostile to the Alliance); **85** = faction 76 (Orgrimmar), flags 2081, our 5,
    friendly 4, **`hostile_mask` 10** (Alliance and monsters); 29 = faction 76, our 4, friendly 4, hostile 2; 83 = faction 67 (Horde
    generic), flags 33, hostile 2; 125 = faction 76, flags 33, hostile 2. 1373 is not in the base file (open check 5).
  - `w0507` = `database_updates/world/20260507165648_world.sql`: **2460** "The Shattered Salute" (`w0507:2582`): Method 2,
    ZoneOrSort -162 (Rogue), MinLevel 20, QuestLevel 20, **RequiredClasses 8 (Rogue)**, **RequiredRaces 434** (= `RACEMASK_HORDE`,
    `SharedDefines.h:68-70`: orc, undead, tauren, troll, goblin), **QuestFlags 2** (`QUEST_FLAGS_PARTY_ACCEPT`, `QuestDef.h:152`),
    **SpecialFlags 2** (`EXPLORATION_OR_EVENT`, `QuestDef.h:168`), no PrevQuestId, NextQuestInChain 2458, LimitTime 0, StartScript 0,
    CompleteScript 0, Objectives "Perform the Shattered Salute on Shenthul.", EndText "Shattered Salute Performed". 2458 "Deep Cover"
    (`w0507:2580`: Rogue, Horde, PrevQuestId 2460). His other quests 2378-2380 / 2478-2479 are Rogue, Horde, no script. 6566 "What
    the Wind Carries" (`w0507:3797`, SpecialFlags 2, no StartScript), Thrall's, no C++ in the module.
  - `w0507b` = `20260507184157_world.sql`: Shenthul **ends** 2378, 2380, 2460, 2478 (`w0507b:1157-1160`) and **gives** 2379, 2458,
    2460, 2479 (`w0507b:7327-7330`). `w0511` = `20260511154529_world.sql:7924-7927`: 2460's OfferRewardText "Well done, $N. You are
    now ready to proceed." and RequestItemsText "Practice!".
- **Core** on fork/1181dev bfc12d0a1, read by `git show`. The worktree's core is older in 70 files (among them `CreatureEventAI.cpp`,
  `ScriptCommands.cpp`, `ScriptMgr.cpp`, `Player.cpp`, `Creature.cpp`), so every line here is fork/1181dev's; `ChatHandler.cpp`,
  `QuestHandler.cpp`, `CreatureAISelector.cpp` and `ScriptedAI.cpp` are equal in both:
  - the emote path: `ChatHandler.cpp:985-1064` (`HandleTextEmoteOpcode`): the target is the packet's GUID (`:1047`), and
    `AI()->ReceiveEmote(player, textEmote)` (`:1055-1056`) is called **with no distance check** (only the bots' hook below has one,
    `:1061-1064`); `TEXTEMOTE_SALUTE` 78, `EMOTE_ONESHOT_SALUTE` 66 (`SharedDefines.h:473`, `:620`).
  - the accept path: `QuestHandler.cpp:116-198` (`HandleQuestgiverAcceptQuestOpcode`: `CanInteractWithQuestGiver` `:137`,
    `CanTakeQuest` `:148`, `AddQuest(qInfo, pObject)` `:163`, the party-accept offers `:165-185`); `HandleQuestConfirmAccept`
    `:541-584` (a party member's accept: `AddQuest(pQuest, nullptr)` `:581`, "this prevent DB script from duplicate running");
    `Player.cpp:14987-15004` (`AddQuest`: `OnQuestAccept` only with a quest giver `:14988-14998`, then the quest's `StartScript` with
    source = the giver, target = the player `:15001-15003`); `ScriptMgr.cpp:4785-4810` (`OnQuestAccept`: quest scripts first `:4788`,
    then the creature script's `pQuestAcceptNPC` `:4790-4797`); `Commands.cpp:4110-4156` (`.quest add`: `AddQuest(pQuest, nullptr)`
    `:4148`: **no quest giver, so no `OnQuestAccept`**), `:4158-4200` (`.quest remove`: status none, rewarded false `:4179-4185`).
  - quest gates: `Player.cpp:14668-14678` (`CanTakeQuest`), `:15586-15602` (`SatisfyQuestClass`), `:15604-15612`
    (`SatisfyQuestRace`), `:15699` (`SatisfyQuestNextChain`); NPC interaction refused while the NPC is hostile
    (`Player.cpp:3314-3351`, `IsHostileTo` `:3351`), used by `CanInteractWithQuestGiver` (`:3227-3244`). No GM bypass in any of them.
  - quest results: `Player.cpp:15952-15974` (`AreaExploredOrEventHappens`: objective complete, `SendQuestCompleteEvent`, then
    `CompleteQuest`), `:15398-15429` (`FailQuest`: slot state FAIL, status FAILED, `SendQuestFailed` `:15428`), `:15994-16009`
    (`GroupEventFailHappens`: every group member with the quest incomplete, any distance), `:14598-14615` (`IsCurrentQuest`).
  - the AI choice: `CreatureAISelector.cpp:44-46` (a script's `GetAI` first), `:52-73` (then `ai_name`), `:81-99` (else the best
    `Permissible`); `AggressorAI.cpp:25-32` (`NO_AGGRO` and not neutral: refused), **`ReactorAI.cpp:26-32` (`NO_AGGRO`: 100, chosen)**,
    `:39-52` (`ReactorAI::MoveInLineOfSight`: a guard call on a hostile player in detection range and sight); `CreatureEventAI.cpp:65-70`
    (`EventAI`: 800).
  - sight and guards: `ScriptedAI.cpp:27-45` (`MoveInLineOfSight`: attack only if `CanInitiateAttack`; **no guard call**), `:88-106`
    (`EnterEvadeMode` -> `Reset`), `:108-112` (`JustRespawned` -> `Reset`); `Creature.cpp:2533-2551` (`CanInitiateAttack`: false
    with `IMMUNE_TO_NPC` passive `:2541` or `NO_AGGRO` `:2547`), `:3517-3560` (`OnEnterCombat`: a guard call on a player at combat
    start `:3558-3559`, any AI), `:3798` (`CallNearestGuard`); `Creature.h:1116` (`CanSummonGuards` = `SUMMON_GUARD`); `GuardMgr.cpp:202`
    (area 1637 Orgrimmar: Orgrimmar Grunt 3296 for an Alliance enemy), `:413-452` (`SummonGuard`: area table, else the nearest guard).
  - EventAI (for R1): `CreatureEventAI.cpp:160-207` (`ProcessEvent`: inverse phase mask `:177`, the event's `condition_id` on the
    invoker `:182-183`, TIMER_OOC not in combat `:204-207`), `:587-592` (`SetPhase`), `:1110-1119` (`Reset` keeps `m_Phase`, clears the
    remembered units `:1116-1119`), `:1089-1107` (`JustRespawned`: `Reset`, then SPAWNED rows), `:1382-1430` (`MoveInLineOfSight`:
    the guard call `:1405-1409`, `CanInitiateAttack`), `:1745-1800` (`UpdateAI`: a timer counts only in a phase it may fire in
    `:1756-1760`), `:1813-1827` (`ReceiveEmote`: every RECEIVE_EMOTE row with that text emote, the player as invoker);
    `CreatureEventAI.h:61` (RECEIVE_EMOTE 22), `CreatureEventAIMgr.cpp:340-343` (QUEST_ACCEPT 19 is "not implemented"), `:359-372`
    (RECEIVE_EMOTE always repeatable); `ScriptMgr.h:83-85` (EMOTE 1), `:110-112` (QUEST_EXPLORED 7), `:237-239` (SET_PHASE 44),
    `:340-341` (FAIL_QUEST 70), `:467-474` (REMEMBER_UNIT 107, target type 31 `:2359`), `:513-519` (SET_EVENT_TIMER 115);
    `ScriptCommands.cpp:435-471` (QUEST_EXPLORED), `:2251-2290` (SET_PHASE: needs a `CreatureEventAI` source, else abort `:2262-2265`),
    `:3057-3070` (FAIL_QUEST -> `GroupEventFailHappens`), `:3961` (REMEMBER_UNIT), `:4157-4225` (SET_EVENT_TIMER);
    `Conditions.h:80-83` (QUESTTAKEN 9, value2 1 = incomplete), `:273-276` (SCRIPT_LOADED 62), `Conditions.cpp:963-970`.
  - GM reads: `Commands.cpp:10715-10740` (`.npc aiinfo`: AIName, ScriptName, the AI class by `typeid`), `:3409-3447` (`.npc info`).
- **Precedents**: `test-cases/Azshara/Loramus/az-loramus/card.toml:60` (`trtq` / `trtqc`: the quest-log reads by title, `complete=yes
  / no`); `test-cases/Naxxramas/Razuvious/a30p6zg/card.toml:605` (the wire line `emote 66 by <entry>`, a salute read on the wire);
  `test-cases/Tirisfal-Glades/SHEET.md:173` (a Horde class quest for One by `.quest add`, which works only where no accept hook is
  under test).

World convention: ONE card per subject, the same file run on a C++ world (i2 / w2: the module loaded) and on a rows
world (i3 / w1: the module not loaded; w1 logs "ERROR:Script not found: npc_shenthul.", the port notes in
the team notes). The world picks the mode; the card neither cleans nor switches it. The C++ is the reference unless proven wrong
(A16). A premise failure is "nelze posoudit", not red. Every card lists both of its runs.

**World proof: in game, yes.** `.npc aiinfo` on Shenthul prints the class `npc_shenthulAI` (in namespace `mod_zone_orgrimmar`) on a
C++ world. On a rows world it prints **`ReactorAI` today** (AIName empty; `CreatureAISelector.cpp:81-99`, `ReactorAI.cpp:26-32`) and
`CreatureEventAI` once R1 is applied (AIName `EventAI`). ScriptName `npc_shenthul` on both (`Commands.cpp:10715-10740`). The card's
Setup records it and asserts the class its run's world needs (W2).

Classes: **M** measurable (wire / chat / Lua / console / GM read), **E** eyes, a second seat or a chance, **U** unobservable (the
reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

Marks: `s` the Setup hop, `a` / `a2` an accept, `e` the early salute, `h` / `h2` his salute on the wire, `p` the player's salute in
the window, `f` the failed read, `p2` the salute after the fail.

## 1. Inventory

### 1.1 Units and quests (map 1)

| Entry | Name | Facts | Spawn | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 3401 | Shenthul | Rogue Trainer, level 60, 4532 hp, faction 126 (Horde, hostile to the Alliance), gossip + quest giver + trainer (19), `unit_flags` 4608 (PVP, immune to NPCs), `flags_extra` `NO_AGGRO` + `SUMMON_GUARD` + PVP (`w0510:4877`, `fac:51`) | 6594, 1771.21 -4284.42 7.84054 o 5.75959, 300 s, no wander (`cre:59`) | `npc_shenthulAI` | `ReactorAI` today; `CreatureEventAI` after R1 |
| 2460 (quest) | The Shattered Salute | Rogue, Horde races, level 20, party accept, event-completed, next 2458; given and ended by Shenthul (`w0507:2582`, `w0507b:1159`, `:7329`) | | | |
| 2458 (quest) | Deep Cover | the next quest; needs 2460 rewarded (`w0507:2580`, `w0507b:7328`) | | | |
| 3296 | Orgrimmar Grunt | the city guard: faction 85 (hostile to the Alliance), `GUARD`, `npc_guard_emote` (`w0510:4779`) | four within 40 yd of Shenthul (`cre:59`) | not this module | not this module |

Out of scope, named by the header only: Thrall 4949 (`ai_name` 'EventAI', `script_name` '', `w0510:6075`) and 6566 (`w0507:3797`).
No gameobject, areatrigger, event or gossip script of the zone is named by the module.

### 1.2 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); w1 logs "Script not found: npc_shenthul" | the world log at start: a log read for the lab (6.9) | M | n/a | none (the run starts after the world's start) |
| W2 | the AI of the module's unit | class `npc_shenthulAI` (`og:112-115`, `CreatureAISelector.cpp:44-46`) | class `ReactorAI` today (`CreatureAISelector.cpp:81-99`); `CreatureEventAI` after R1 (`:52-73`) | `.npc aiinfo` on Shenthul, reply waited for: the class the run's world needs (a wrong class is "nelze posoudit") | M | differs by design (the proof) | og-shenthul-salute (Setup) |
| W3 | the module unloaded while running | the AI already made stays until he is made again | the rows act from his next creation | none: `module unload` is a console command, not a player's act | U | D7 | none |

### 1.3 Shenthul and the salute (3401, 2460), "SH"

| # | Mechanic | C++ | Rows (today; after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SH1 | one Shenthul at the spot, the giver of 2460 to a Horde rogue | base (`cre:59`, `w0507b:7329`) | base | `seen 3401` s..s+8 `mn 1`; his gossip lists "The Shattered Salute" (premise) | M | = | og-shenthul-salute |
| SH2 | the accept at the NPC: the quest in the log, the accepter marked, the 6 s count started | `og:117-125` via `ScriptMgr.cpp:4790-4797` (`og:94-103` counts) | the accept is core (`QuestHandler.cpp:163`); no mark, no count today; after R1 the quest's `StartScript` (`Player.cpp:15001-15003`) | Lua quest read "The Shattered Salute" `complete=no` a..a+3 (premise); the count is read by SH3 | M | = (the accept); D1 (the count) | og-shenthul-salute |
| SH3 | 6 s after the accept he salutes (emote 66) and the 60 s window opens | `og:96-101` | nothing today; after R1 the timer event E1 (8.2) | wire `emote 66 by 3401` a+4..a+9 `mn 1` (mark h), and after the second accept a2+4..a2+9 (mark h2) | M | D1 | og-shenthul-salute |
| SH4 | a salute before his salute does nothing (no window yet) | `og:70` (`CanEmote` false) | nothing today; after R1 RECEIVE_EMOTE gated to phase 2 | One salutes at e = a+2 (chat "You salute Shenthul with respect." e..e+2, premise); Lua `complete=no` at e+2 (forbid `complete=yes` e..e+2) | M | = | og-shenthul-salute |
| SH5 | a salute in the window completes the quest | `og:68-73` -> `AreaExploredOrEventHappens(2460)` (`Player.cpp:15952-15974`) | nothing today (2460 can never complete); after R1 E3 -> QUEST_EXPLORED 7 | One salutes at p = h+2; Lua `complete=yes` p..p+3 | M | D1 | og-shenthul-salute |
| SH6 | the window closes at the success: no fail 60 s later | `og:73` (`Reset`) | after R1 E3 sets phase 0 | none: a fail of a completed quest is a no-op either way (`og:86`, `Player.cpp:16006-16008`); nothing to see | U | = | none |
| SH7 | no salute for 60 s: the quest fails | `og:80-89` -> `FailQuest(2460)` for `playerGUID` (`Player.cpp:15398-15429`) | nothing today; after R1 E2 -> FAIL_QUEST 70 on the remembered player | Lua `complete=no` at h2+54 (not early); `complete=failed` (log flag -1) at h2+64 (f) | M | D1 | og-shenthul-salute |
| SH8 | a salute after the fail does nothing | `og:68` (status not incomplete) | the same (the core status; after R1 the condition QUESTTAKEN 9 value 1) | One salutes at p2 = f+1; Lua still `complete=failed` at p2+2 | M | = | og-shenthul-salute |
| SH9 | the salute needs him **targeted**, at any distance on the map | `ChatHandler.cpp:1047`, `:1055-1056` (no range check) | the same (core) | none: the card salutes in front of him; a far salute is not a player's normal act | E | = | none |
| SH10 | any player with 2460 incomplete completes in the open window; the accepter is then neither completed nor failed | `og:68-73` (no check against `playerGUID`), `Reset` clears it | after R1: E3's condition is on the invoker, S3 clears the remembered player | none: needs a second Horde rogue | E | = | none |
| SH11 | a second accept while a count or window is pending | `og:121-122`: `playerGUID` overwritten, the timers kept; the first accepter is never failed | after R1: the start script remembers the new accepter and restarts the 6 s count | none: needs a second Horde rogue | E | D4 | none |
| SH12 | party accept (QuestFlags 2): members get the quest with no giver, so no window of their own; at the timeout the C++ fails only the accepter | `QuestHandler.cpp:165-185`, `:581`; `og:84-87` | after R1 FAIL_QUEST 70 = `GroupEventFailHappens`: every member still incomplete fails (`Player.cpp:15994-16009`) | none: needs a group of Horde rogues | E | D5 | none |
| SH13 | an evade or a respawn while a window is pending clears it: no fail | `ScriptedAI.cpp:88-106`, `:108-112` -> `Reset` | after R1 the EVADE and SPAWNED rows set phase 0 (`CreatureEventAI::Reset` alone keeps the phase, `:1110-1119`) | none: a Horde rogue cannot fight a friendly NPC, an Alliance one cannot hold the quest | E | D6 | none |
| SH14 | no aggro by sight; melee only when attacked | `ScriptedAI.cpp:27-45` (`CanInitiateAttack` false: `NO_AGGRO`, `Creature.cpp:2547`), `og:105-108` | `ReactorAI` reacts only; after R1 `CreatureEventAI` checks `CanInitiateAttack` too (`:1382-1430`); melee is core | none: friendly to the Horde seat; an Alliance player is attacked by the grunts first (section 4) | U | = | none |
| SH15 | the guard call on an Alliance player | at combat start only (`Creature.cpp:3558-3559`); `ScriptedAI::MoveInLineOfSight` has no call | also **by sight** in 18 yd: `ReactorAI.cpp:39-52` today, `CreatureEventAI.cpp:1405-1409` after R1 | none: the grunts 21-36 yd away (faction 85) aggro an Alliance player by sight themselves; a card cannot tell whose call brought a grunt | E | D3 | none |
| SH16 | accepting his other quests (2379, 2458, 2479) does nothing | `og:119` | nothing (no start script) | none: no event | U | = | none |

### 1.4 Under the loaded module (what the R1 rows would add on a C++ world)

| R1 writes (8.2) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` 'EventAI' for 3401 | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); `.npc aiinfo` prints the name only |
| `creature_ai_events` / `creature_ai_scripts` for 3401 | no | no `CreatureEventAI` is made |
| `quest_template.StartScript` of 2460 and its `quest_start_scripts` | **yes, it runs** (`Player.cpp:15001-15003` runs it whatever the creature's AI) | so every step needs a condition SCRIPT_LOADED 62 reversed on Shenthul (`Conditions.cpp:963-970`): skipped while the module holds the name. Without it SET_PHASE aborts (`ScriptCommands.cpp:2262-2265`) and SET_EVENT_TIMER finds no EventAI, which may print console lines on every C++ accept (D7) |

Verdict once R1 has the gate: nothing doubles; on either world one Shenthul salutes once per accept.

### 1.5 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the whole salute quest: the count, his salute, the window, the success, the fail | `og:66-125` | **none today**: a `ReactorAI`, so 2460 is taken and can never be completed (and never fails) | **rows wrong**, rows defect R1 | SH2, SH3, SH5, SH7 |
| D2 | the timers during a fight | `og:78-103` count in `UpdateAI` in or out of combat | after R1 TIMER_OOC pauses in combat (`CreatureEventAI.cpp:204-207`) | **accepted**: no player can fight him while holding the quest (SH13) | none |
| D3 | the guard call by sight on an Alliance player in 18 yd | none (`ScriptedAI.cpp:27-45`) | `ReactorAI.cpp:39-52` today; `CreatureEventAI.cpp:1405-1409` after R1 | **accepted** (DECISIONS 2 default): the template's `SUMMON_GUARD` is the data's intent, and the module's inherited `MoveInLineOfSight` drops the sight half (module defect 6). Rows cannot drop the call: `CreatureEventAI` caches the flag from the template at construction and at respawn, before any SPAWNED row runs (`CreatureEventAI.cpp:110`, `:1097`), no script command writes it, and clearing the template flag would change the C++ worlds too (the combat-start call, `Creature.cpp:3558-3559`) | SH15 (none) |
| D4 | a second accept during a pending window | the timers kept, the GUID replaced: the first accepter is never failed | R1 restarts the 6 s count for the new accepter | **accepted**: the rows' way is the better one; module defect 4 brings the C++ to it | SH11 (none) |
| D5 | who fails at the timeout | the accepter only (`og:84-87`) | FAIL_QUEST 70 fails every group member still incomplete | **accepted**: they took the same quest by the party offer and had the same window | SH12 (none) |
| D6 | an evade or respawn while a window is pending | `Reset`: the window is gone, no fail | R1's EVADE / SPAWNED rows set phase 0; `Reset` clears the remembered player | **equal on both** once R1 carries those two rows (its spec) | SH13 (none) |
| D7 | the rows on a C++ world; the module unloaded at run time | the module's AI | the AI rows are not read (gate); the quest start script runs on both and must be gated by SCRIPT_LOADED reversed; after an unload the rows act from his next creation | **equal on both** by design (R1 spec) | W3 |

## 2. Existing cards (read)

None touches the module. Searched `test-cases/` (this worktree) and trt `Claude outputs/karty/` (with `karty/test/`, 494 files)
for Shenthul, `npc_shenthul`, 3401, 6594, 2460, Orgrimmar, salute, Thrall and Cleft of Shadow:
- `test-cases/Naxxramas/Razuvious/a30p6zg*` (= `karty/test/a30p6zg.toml`, `a30p6zgc.toml`, `naxxramas_razuvious_party_cards.py`):
  the Deathknight Understudy's salute (emote 66) in Naxxramas; another unit, kept as is. Its wire clause is the model for SH3.
- The other hits are numbers of other things: 6594 inside coordinates (`Blackrock-Spire` bs-rookery / bs-rooms / bs-ubrs-door,
  `Dragonmaw-Retreat` dr-halgan and its SHEET), 3401 inside a height in `Stratholme/st_floor.tsv`.

Nothing to rewrite or retire.

## 3. Gap classes (every E and U line)

- **E** (6): SH9 (a far salute), SH10 and SH11 (a second Horde rogue), SH12 (a Horde rogue group), SH13 (a fight no quest holder can
  start), SH15 (the grunts' own aggro hides whose guard call it was).
- **U** (4): W3 (`module unload` is a console command), SH6 (a no-op fail), SH14 (no sight aggro on a friendly seat; an Alliance one
  is the grunts' first), SH16 (no event).
- **M without a card** (1): W1, a log read for the lab (6.9).

## 4. Character and faction

**One is an Alliance human Warrior** (the coordinator's note of 2026-11-10; the Dun Morogh and Elwynn sheets say "a level 60
Alliance Warrior"). Orgrimmar is a Horde city, and every gate of the module's subject shuts him out:

| Who / what | Gate | For One (Alliance human Warrior) | Cite |
|---|---|---|---|
| Shenthul 3401: gossip, quest giver, trainer (`npc_flags` 19) | faction 126: `hostile_mask` 2 | hostile: no gossip, no quest dialog, no training; the client offers attack, not talk | `w0510:4877`, `fac:51`, `Player.cpp:3351`, `QuestHandler.cpp:137` |
| quest 2460 (and 2378-2380, 2458, 2478-2479) | RequiredClasses 8, RequiredRaces 434 | not offered and refused (`INVALIDREASON_DONT_HAVE_REQ`): a Warrior and a human. A Horde Warrior is refused as well | `w0507:2582`, `Player.cpp:15586-15612` |
| `.quest add 2460` (FALLBACK) | skips class and race, but passes no quest giver | the quest lands in the log, but `OnQuestAccept` never runs: no count, no salute, no window. **The card's premise could never hold** (the Elwynn lesson in another form) | `Commands.cpp:4148`, `Player.cpp:14988-14998` |
| Shenthul's `SUMMON_GUARD` | an Alliance player in combat with him (both worlds) or in his 18 yd and sight (rows worlds, D3) | a grunt is sent at him | `Creature.cpp:3558-3559`, `ReactorAI.cpp:39-52`, `GuardMgr.cpp:202` |
| Orgrimmar Grunts 3296, four within 40 yd (7942 at 21.3 yd, 7945 at 22.9 yd) | faction 85: `hostile_mask` 10, `GUARD`, `EventAI` | attacked by sight; `.god on` keeps him alive but the fight runs through every step | `w0510:4779`, `fac:51`, `cre:59` |
| neighbours: Therzok 6446 (quest giver, faction 83), Gest 3327 / Ormok 3328 (rogue trainers, faction 29), Zando'zan 3402 (faction 1373) | `hostile_mask` 2 (83, 29); 1373 open check 5 | hostile; none is the module's | `w0510:7011`, `:4804-4805`, `:4878`, `fac:51` |
| Thrall 4949 (quest 6566), named in the module's header | faction 125, `hostile_mask` 2 | hostile; not the module's (module defect 1) | `w0510:6075`, `fac:51` |
| the way in | Orgrimmar is map 1; a Horde seat logs in or hops there | `.go creature 6594` puts an Alliance One among the grunts | `cre:59` |

**The seat the card needs**: a Horde Rogue (orc, undead, troll or goblin; a tauren cannot be a Rogue) of level 20 or more, who has
not been rewarded 2460 and has neither 2458 in the log nor rewarded (the next-chain gate, `Player.cpp:15699`). Alone (`group =
false`): a group would bring the party offer (SH12). No `.god on` needed (a Horde player in Orgrimmar meets no hostile). GM only for
the hop and the reads, and for the FALLBACK cleanup.

Per card:
- **og-shenthul-salute: needs a Horde seat.** One cannot open Shenthul's quest dialog (hostile, wrong class, wrong race), and a GM
  `.quest add` skips the very hook under test.

## 5. Card plan (1 card)

| Card | Folder | C++ run | Rows run | Seat | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| og-shenthul-salute | `Shenthul` | i2 / w2 | i3 / w1, **after R1** | Horde Rogue, level 20+ | Setup; Accept; Early; Salute; Again; Lapse; Clean | W2, SH1-SH5, SH7, SH8 | 130 s |

One card holds the whole quest, because the success and the fail are the same subject read twice, and the second accept starts from
the first one's end (Shenthul `Reset` by the success). Splitting would double the seat's setup for nothing.

How the card tells the modes apart: W2 in the Setup, `.npc aiinfo` with Shenthul selected; the class `npc_shenthulAI` (C++) or
`CreatureEventAI` (rows, after R1) asserted as a premise and recorded against the run's world. On a rows world **before R1** the class
is `ReactorAI`: the premise fails and the run is "nelze posoudit" by design. Do not run it there; D1 is already known.

Expected:
- C++ (i2 / w2): green on every step.
- Rows (i3 / w1): green once R1 is applied. Until then His-salute / Salute / Lapse would be red (D1); the premise keeps it from
  running.

**Split across worlds:** yes, the one file runs on the C++ world and on the rows world; map 1 is per world, so the runs share
nothing. **Within one world**: the one guid 6594 and the seat's quest log. The card leaves Shenthul reset (after the fail) and the
seat without 2460 (Clean), so it can be rerun at once. It must not run at the same time as another card of a Horde rogue at
Shenthul (SH10, SH11). No cut into sub-cards: one unit, one place.

### 5.1 Card spec

`[card]`: `dungeon = "Orgrimmar"`, `suites = ["Orgrimmar"]`, `covers = ["modules/mod-zone-orgrimmar/"]`, `depends` = the module,
the R1 rows update once it exists, `trt:crates/trt/`; `party` = the Horde seat, `group = false`. A header comment names the C++ run
(i2 / w2), the rows run (i3 / w1, after R1), the world proof (W2) and the seat. Quotes cite the row ids. English text.

Rules the card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.go creature 6594`, wait 8 s; `until TargetByName('Shenthul',
  true)`; `.npc aiinfo` (W2, reply waited for, the world's class asserted); the quest premise: Lua quest read "The Shattered
  Salute" `absent` (else FALLBACK `.quest remove 2460` with the seat selected, read again); `.gm off`. FERR from Setup.
- **Played where a player can**: the quest is taken from Shenthul's own dialog (`{ click = 6594 }`, then `GetGossipAvailableQuests`
  / `SelectGossipAvailableQuest` for the title, then `AcceptQuest()`), the salute is the client's text emote (`DoEmote('SALUTE')`)
  with him targeted (a fresh `TargetByName` before each), and the quest is dropped from the log by the client (`SelectQuestLogEntry`,
  `SetAbandonQuest`, `AbandonQuest`). Never turned in: 2460 is not repeatable, and a reward would lock the seat out of the next run.
- **Every window hangs on a mark set by the act and ends inside its step** (`a`, `e`, `h`, `p`, `a2`, `h2`, `f`, `p2`).
- **The quest read** is `trtqc` from az-loramus, extended with the log's failed flag: `complete=yes` (1), `complete=failed` (-1),
  `complete=no` (otherwise), `absent`.

Steps:
- **Setup.** As above. `seen 3401` s..s+8 `mn 1` (SH1).
- **Accept.** Click Shenthul; premise: his gossip lists "The Shattered Salute"; pick it, `AcceptQuest()`, mark a. Premise: `complete=no`
  a..a+3 (SH2).
- **Early.** At a+2: `TargetByName('Shenthul', true)`, `DoEmote('SALUTE')`, mark e. Premise: chat "You salute Shenthul with respect." e..e+2.
  Forbid `complete=yes` e..e+2 and read `complete=no` at e+2 (SH4; quote `og:70`).
- **Salute.** Wait for wire `emote 66 by 3401` a+4..a+9 `mn 1`, mark h (SH3; quote `og:96-101`). At h+2: target him, salute, mark p.
  Premise: the chat line. Expect `complete=yes` p..p+3 (SH5; quote `og:68-73`).
- **Again.** Abandon 2460 from the log; premise `absent`. Click, pick, accept, mark a2; premise `complete=no`. Wire `emote 66 by
  3401` a2+4..a2+9 `mn 1`, mark h2 (SH3 a second time: the success reset him).
- **Lapse.** No salute. `complete=no` at h2+54 (not early). Wait; `complete=failed` by h2+64, mark f (SH7; quote `og:80-89`). At
  f+1 target him and salute, mark p2; `complete=failed` at p2+2 (SH8; quote `og:68`). An eyes shot of the quest log.
- **Clean.** Abandon 2460 from the log; `absent`. FALLBACK `.quest remove 2460` only if the log still has it.

## 6. Open checks (the lab, read-only)

Nine points (eight SELECT groups and one log read). Run each on the world DB of i2 (C++) and i3 (rows), and w1 / w2 if they are to
run this card. Answer per world in the port notes, then a section 9.x here. Points 4 and 7 decide
whether a world can run the card at all.

1. Shenthul as each world has him (W2, SH1, SH14, SH15):
   ```sql
   SELECT `entry`, `name`, `subname`, `level_min`, `level_max`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `trainer_class`, `gossip_menu_id`, `detection_range`, `ai_name`, `script_name`, `flags_extra` FROM `creature_template` WHERE `entry` = 3401;
   ```
   Expected: 60 / 60, 4532, 126, 19, 4608, 4, 50199, 18, '' (until R1), `npc_shenthul`, 524298.
2. The spawn and the addon (SH1):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type`, `spawn_flags` FROM `creature` WHERE `id` = 3401;
   SELECT * FROM `creature_addon` WHERE `guid` = 6594;
   ```
   Expected: one row, 6594, map 1, 1771.21 -4284.42 7.84054, 300 / 300, 0, 0, 0; no addon row.
3. The quests and the relations (SH2, SH16, section 4):
   ```sql
   SELECT `entry`, `Title`, `MinLevel`, `RequiredClasses`, `RequiredRaces`, `QuestFlags`, `SpecialFlags`, `PrevQuestId`, `NextQuestInChain`, `LimitTime`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (2378, 2379, 2380, 2458, 2460, 2478, 2479);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `id` = 3401;
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `id` = 3401;
   ```
   Expected 2460: 20, 8, 434, 2, 2, 0, 2458, 0, 0, 0; gives 2379 2458 2460 2479, ends 2378 2380 2460 2478.
4. No rows yet, and nothing else scripts the unit or the quest (D1):
   ```sql
   SELECT `id`, `event_type`, `event_inverse_phase_mask`, `event_param1`, `action1_script` FROM `creature_ai_events` WHERE `creature_id` = 3401;
   SELECT `id`, `command`, `datalong` FROM `quest_start_scripts` WHERE `id` IN (2460, (SELECT `StartScript` FROM `quest_template` WHERE `entry` = 2460));
   SELECT `id`, `command`, `datalong` FROM `quest_end_scripts` WHERE `id` = (SELECT `CompleteScript` FROM `quest_template` WHERE `entry` = 2460);
   SELECT `id`, `command`, `datalong` FROM `generic_scripts` WHERE `datalong` IN (3401, 2460);
   ```
   Expected: all empty (a world with R1 shows its rows instead).
5. The factions (section 4, D3):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask` FROM `faction_template` WHERE `id` IN (126, 85, 83, 29, 125, 1373);
   ```
   Expected: 126 = 530 / 0 / 4 / 4 / 2; 85 = 76 / 2081 / 5 / 4 / 10; 1373 unknown here.
6. The grunts around him (SH15, section 4):
   ```sql
   SELECT `c`.`guid`, `c`.`id`, `t`.`name`, `t`.`faction`, `c`.`position_x`, `c`.`position_y`, `c`.`position_z` FROM `creature` `c` JOIN `creature_template` `t` ON `t`.`entry` = `c`.`id` WHERE `c`.`map` = 1 AND POW(`c`.`position_x` - 1771.21, 2) + POW(`c`.`position_y` + 4284.42, 2) < 1600 ORDER BY `c`.`guid`;
   ```
   Expected: the nine of `cre:59` listed above (3296 four times).
7. The gossip that opens the quest list (Accept): his menu and its conditions.
   ```sql
   SELECT `entry`, `text_id`, `condition_id` FROM `gossip_menu` WHERE `entry` = 50199;
   SELECT `menu_id`, `id`, `option_icon`, `option_text`, `option_id`, `npc_option_npcflag`, `action_menu_id`, `condition_id` FROM `gossip_menu_option` WHERE `menu_id` = 50199;
   ```
8. Thrall, for module defect 1:
   ```sql
   SELECT `entry`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` = 4949;
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` = 6566;
   ```
   Expected: 'EventAI', ''.
9. The log read (W1): in each world's last startup log, the module line (`ldr:21` on a C++ world; `ldr:17` or no line on a rows
   world) and any error naming the unit or the quest: `grep -n -E "mod-zone-orgrimmar|npc_shenthul|3401|2460" Server.log
   DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. The seat: the lab's Horde Rogue (the trt side names it; another agent researches the character code). Its level, race and its log
   for 2458 / 2460 decide the Setup premise. Record them in 9.x.
2. The dialog: with `npc_flags` 19 the click opens a gossip window, not a quest window. Does `GetGossipAvailableQuests()` list "The
   Shattered Salute" (point 7: a menu condition could hide it)? If the click opens the trainer instead, record what opened.
3. The salute: does `DoEmote('SALUTE')` send the target's GUID (the chat line reads "You salute Shenthul with respect.")? Without
   a target the server gets an empty GUID and no AI hears it (`ChatHandler.cpp:1047`, `:1055`): then the clause is "nelze posoudit".
   Answered by the first runs (REVIEW-cards.md, "After the first runs"): yes; the line is the one above, not "You salute Shenthul.".
4. The fail: which line the client shows at `SendQuestFailed` (`Player.cpp:15428`), and that `GetQuestLogTitle`'s complete flag reads
   -1. The clause asserts the log flag only.
5. The timing: his salute comes 6 s after the accept, counted in `UpdateAI` diffs (`og:96`); the fail 60 s after his salute
   (`og:82`, `og:100`). If a world is slow, widen the windows and say so.
6. The rows run after R1: the class `CreatureEventAI`, and the console read for the quest start script's gate. A C++ run after R1
   must show no SET_PHASE or SET_EVENT_TIMER line from 2460's accept (D7).
7. Abandon from the log: check that `AbandonQuest()` works for a failed quest, else use the FALLBACK `.quest remove 2460`.

## 8. Coverage check (Opus, 2026-11-10)

Independent inventory of the module (1 name, 138 + 22 lines of C++, the README and the conf) against the world rows on fork/1181dev
bfc12d0a1: no row for the unit or the quest's script exists.

### 8.1 Every row to its card

Read by the card: W2; SH1-SH5; SH7; SH8.

No card: M: W1 (log read, 6.9); E: SH9, SH10, SH11, SH12, SH13, SH15; U: W3, SH6, SH14, SH16.

### 8.2 Module defects and rows defects

Module defects, a fix on a branch off fork/1181dev. What the card cannot see is said per item.

1. **Doc.** `og:20`, `og:26`: the header claims "Quest support: 2460, 6566" and lists `npc_thrall_warchief`. The module has no code
   for either; Thrall 4949 runs on `EventAI` with `script_name` '' (`w0510:6075`). Fix: drop 6566 and the Thrall line. Not read by a
   card.
2. **Doc.** `readme:15`: "the core gives the creatures their `ai_name`". Shenthul's is '' (`w0510:4877`): with the module off he is a
   `ReactorAI` and 2460 cannot be completed until R1 exists. The README should say so and name R1's update once it lands. Not read
   by a card.
3. **Low.** `og:51-55`, `og:121-122`: one shared slot. A second accept during a pending count or window overwrites `playerGUID` and
   keeps the timers: the first accepter is neither failed nor given his own window (SH11, D4). Fix: at a 2460 accept also set
   `CanEmote = false` and `Salute_Timer = 6000` (a fresh count for the newest accepter), the way R1 does it. Not seen by the card
   (one seat).
4. **Trivial.** `og:121-122`: C-style casts of `pCreature->AI()` to `npc_shenthulAI*`. If his AI is not the script's (a charm or
   possess swaps it, `CreatureAISelector.cpp:40-41`, `:57-59`), the write lands in another class. Fix: `dynamic_cast` with a null
   check. No player can reach it: a Horde player cannot charm a friendly NPC, and an Alliance player gets no quest.
5. **Trivial.** `og:84`: the fail looks the accepter up on Shenthul's map only. An accepter who leaves map 1 within the 66 s keeps
   2460 incomplete with no window. Harmless (he abandons and retakes); keep.
6. **Low.** D3: `npc_shenthulAI` inherits `ScriptedAI::MoveInLineOfSight` (`ScriptedAI.cpp:27-45`), which has no guard call. That
   drops the sight half of the template's `SUMMON_GUARD` (`Creature.h:55`), which the core's `ReactorAI` (`ReactorAI.cpp:39-52`) and
   `CreatureEventAI` (`CreatureEventAI.cpp:1405-1409`) both have. Fix: a `MoveInLineOfSight` override that calls
   `sGuardMgr.SummonGuard` under the condition of `CreatureEventAI.cpp:1405-1409`. Not seen by a card (SH15: the grunts aggro an
   Alliance player by sight themselves).

Rows defects:

- **R1** (high): D1. No rows exist. On a rows world Shenthul is a `ReactorAI`, so 2460 is offered, taken, and can never be
  completed: the Horde rogue chain to 2458 "Deep Cover" is cut. Fix: a rows wip package (`wip_updates/` per table; ids from a free
  range, asserted below 16777215). Every step that a C++ world could also run carries the gate (D7). Phases: 0 idle, 1 counting,
  2 window open.
  - `creature_template` 3401: `ai_name` 'EventAI' (keep `script_name`).
  - `conditions`: C_GATE = SCRIPT_LOADED 62 **reversed** on Shenthul (true only while no script answers `npc_shenthul`); C_QT =
    QUESTTAKEN 9, value1 2460, value2 1 (incomplete), on the invoker.
  - `quest_template` 2460: `StartScript` = Q. `quest_start_scripts` Q (source = Shenthul, target = the accepting player,
    `Player.cpp:15001-15003`; it never runs for a party confirm or a `.quest add`, `QuestHandler.cpp:581`, `Commands.cpp:4148`,
    the same as the C++ hook), each step with `condition_id` C_GATE (which object the step's condition is tested on is a wip check):
    p0 REMEMBER_UNIT 107, `datalong` 0, target = the provided target (the player; the C++'s `playerGUID`); p1 SET_PHASE 44 -> 1; p2
    SET_EVENT_TIMER 115, `datalong` E1, `datalong2` 6000.
  - `creature_ai_events` for 3401 (with `creature_ai_scripts`):
    - E1 TIMER_OOC 1, inverse phase mask 5 (phase 1 only), not repeatable (115 arms it again), params 6000 -> S1: EMOTE 1
      `datalong` 66 (`og:98`); SET_PHASE 44 -> 2; SET_EVENT_TIMER 115 E2 60000 (`og:100`).
    - E2 TIMER_OOC 1, inverse phase mask 3 (phase 2 only), not repeatable, params 60000 -> S2: FAIL_QUEST 70 `datalong` 2460 with
      target type 31, slot 0 (the remembered player; none = the step is skipped, as `og:84` finds no player); SET_PHASE 44 -> 0;
      REMEMBER_UNIT 107 `datalong2` 1 (clear).
    - E3 RECEIVE_EMOTE 22, `event_param1` 78 (`TEXTEMOTE_SALUTE`), inverse phase mask 3 (phase 2 only), repeatable, `condition_id`
      C_QT -> S3: QUEST_EXPLORED 7 `datalong` 2460, distance 0, no group (target = the invoker; `og:72`); SET_PHASE 44 -> 0;
      REMEMBER_UNIT clear (`og:73`).
    - E4 EVADE 7 and E5 SPAWNED 11 (mode 0) -> S4: SET_PHASE 44 -> 0 (the C++ `Reset` at evade and respawn,
      `ScriptedAI.cpp:88-112`; `CreatureEventAI::Reset` keeps the phase, `:1110-1119`, the Dun Morogh R3 lesson).
  - Known, accepted: D2 (TIMER_OOC pauses in a fight), D4 (a second accept restarts the count), D5 (FAIL_QUEST 70 fails the whole
    group's incomplete copies). A second Shenthul AI concern: D3 stays as the core gives it (accepted, DECISIONS 2 default; module defect 6).
  - Proof: the card on i3 / w1 green; on i2 / w2 still green with no console line from Q (D7).

Data note, no defect: 2460 has no PrevQuestId, so any Horde rogue of level 20 can take it; the C++ hook acts on 2460 only (`og:119`).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | SH3 falls without the wire emote; SH4 falls if an early salute completes; SH5 falls without the completion; SH7 falls if the quest stays incomplete past h2+64 or fails before h2+54; SH8 falls if a late salute completes. The chat premise keeps a salute that did not reach him from reading as red |
| 2. GM-set vs played | played: the dialog, the accept (twice), the salutes, the wait, the abandon; GM-set: the hop, the reads, the FALLBACK cleanup |
| 3. places a player cannot reach | none (the Cleft of Shadow is a Horde player's normal ground) |
| 4. which world | in game: `.npc aiinfo` class (W2) in the Setup |
| 5. shortcut kills | none |
| 6. anchored windows | `a`, `e`, `h`, `p`, `a2`, `h2`, `f`, `p2`, each set by the act and inside its step |
| 7. scaled | none (the 6 s and the 60 s are waited out; 130 s in all) |
| 8. what the card does not see | the E and U rows (section 3); module defects 1-6; D2-D5 |
| 9. console errors | FERR from Setup; after R1 a C++ run must stay clean (D7) |
| 10. staleness | `depends` = `modules/mod-zone-orgrimmar/`, the R1 update, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, the quest premise, the world read |
| 12. the seat | a Horde Rogue (section 4); One cannot play it, and `.quest add` skips the hook under test |

## DECISIONS candidates

1. R1's shape: default, the package of 8.2 (EventAI with three phases, the quest's start script gated by SCRIPT_LOADED reversed).
   Alternative: the whole count in `quest_start_scripts` delays (EMOTE at 6 s, FAIL_QUEST at 66 s), with the EventAI only for the
   salute. It is simpler, but the fail would come even after an evade or a success by another player (SH10, SH13).
2. D3 (the guard call by sight): default, accept the rows' call as right (the template's `SUMMON_GUARD` is the data's intent; an
   Alliance player in the Cleft is attacked by the grunts anyway), and list it as a module fix (a `MoveInLineOfSight` override that
   calls the guard) without a card. Alternative: the C++ is the reference, and the rows need a way to drop the sight call (no
   script command does it today). **Taken: the default** (the rows package's GO review, 2026-11-10: no row can drop the call, so
   D3 is accepted and the module fix is module defect 6).
3. The seat: default, a Horde Rogue for this card (section 4), set up once. Alternative: no card for the module until a Horde seat
   exists; the module stays covered by this sheet's reads only.

## Counts

19 mechanic rows: M 9, E 6, U 4. 8 of the 9 M are read by the card (W2 as the world proof); W1 has none (a log read).

| Class | Rows |
|---|---|
| M (9) | W1, W2, SH1, SH2, SH3, SH4, SH5, SH7, SH8 |
| E (6) | SH9, SH10, SH11, SH12, SH13, SH15 |
| U (4) | W3, SH6, SH14, SH16 |

D: 7:

| Class | Count | D |
|---|---|---|
| rows wrong | 1 | D1 |
| open | 0 | |
| module wrong | 0 | |
| accepted | 4 | D2, D3, D4, D5 |
| equal on both | 2 | D6, D7 |

Module defects: 6 items: doc 2 (items 1, 2), low 2 (items 3, 6), trivial 2 (items 4, 5). Rows defects: R1 (high, a rows wip package).

Old cards: none.

New cards: 1, needs a Horde seat:

| Folder | Cards |
|---|---|
| `Shenthul` | og-shenthul-salute |
