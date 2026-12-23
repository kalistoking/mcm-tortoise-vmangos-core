# Tirisfal Glades (map 0, zone 85): the audit sheet

Opus 5.5, 2026-11-09 (EPIC10.31, board task TI1; TI2 = the module defect list of 8.2). Same structure as
`test-cases/Grim-Reaches/SHEET.md`; the zone precedents are `test-cases/Windhorn-Canyon/SHEET.md`, `test-cases/Feralas/SHEET.md` and
`test-cases/Azshara/SHEET.md`. the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the flat
cards; measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven
wrong, A16). Row ids (MT3, MD4 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of
section 1.7.

It covers the whole module `modules/mod-zone-tirisfal-glades`: **two** registered names, both gameobject `pGOHello` hooks of the
quest 1819 "Ulag the Cleaver" (`tg:82-95`): `go_mausoleum_trigger` on the Mausoleum Trigger 104593 (a goober: with the quest taken
and the door within 30 yd it sets itself active and takes the door's Interact Condition flag off, `tg:67-80`) and `go_mausoleum_door`
on the Doors 176594 (with the quest taken and the trigger within 30 yd it puts the trigger back and summons Ulag the Cleaver 6390 at a
fixed spot unless a living Ulag is within 100 yd, `tg:49-65`). No creature has a module AI. With them the base data the hooks lean
on: the two templates and spawns, Ulag's template and the quest.

**Count:** 24 mechanic rows: M 17, E 4, U 3 (16 M read by a new card; W1 is a log read for the lab). **Cards: 2** new (`ti-` prefix,
none exist): ti-ulag, ti-door. No old card covers the module. **Rows: none exist** on fork/1181dev (no `gameobject_use_generic_script`,
`gameobject_scripts`, `event_scripts`, `generic_scripts` or conditions name 104593, 176594 or 6390; nothing in `sql/d6`,
`sql/wip_updates` or any fork branch): on a rows world quest 1819 cannot be done (Ulag has no spawn). **A rows wip package is
needed** (R1, section 8.2; sketch in 1.8). **D: 9** (open 2, to make equal in the wip 4, accepted 1, equal on both 2). **Module
defects (TI2): 6 items** (low 3, trivial 1, doc 2). **Rows defects: 2** (R1, high: the rows are missing; R2, medium: the door opens
before Ulag comes, so he fights at once and unmounted, D9, `REVIEW-mount.md`).

Research only: no run, no MySQL, no lab. Live-only facts are open checks in section 6; lab questions in section 7. Sources:

- **C++** = `modules/mod-zone-tirisfal-glades/` on fork/1181dev **281bc15c7**, read in this worktree (tc/ti-sheet off fork
  tc/cards-new-way 0dd2eeb8d; `git diff HEAD fork/1181dev -- modules/mod-zone-tirisfal-glades` is empty; the module's last change is
  795198132, AM1). 148 lines in all:
  - `tg` = `src/tirisfal_glades.cpp` (97): header `tg:17-22` (`SDComment: Quest support: 590, 1819` `tg:20`); ContentData `tg:24-28`
    (lists `npc_calvin_montague` `tg:27`, which the file does not hold); ids `tg:41-47` (QUEST_ULAG 1819, NPC_ULAG 6390, GO_TRIGGER
    104593, GO_DOOR 176594); the door hook `tg:49-65` (quest incomplete test `tg:51-52`; trigger search 30 yd from the player
    `tg:54`; `SetGoState(GO_STATE_READY)` on the trigger `tg:56`; `FindNearestCreature(6390, 100)` from the player `tg:58`; `if (!ulag
    || ulag->IsDead())` `tg:59`; `SummonCreature(6390, 2390.26, 336.47, 40.01, 2.26, TEMPSUMMON_TIMED_OR_DEAD_DESPAWN, 300000)`
    `tg:60`; `return false` `tg:61`, `tg:64`); the trigger hook `tg:67-80` (quest test `tg:69-70`; door search 30 yd from the player
    `tg:72`; `pGo->SetGoState(GO_STATE_ACTIVE)` `tg:74`; `pDoor->RemoveFlag(GAMEOBJECT_FLAGS, GO_FLAG_INTERACT_COND)` `tg:75`; `return
    true` `tg:76`; `return false` `tg:79`); `AddSC_tirisfal_glades` `tg:82-95` (door `tg:86-89`, trigger `tg:91-94`, legacy
    `RegisterSelf`).
  - `ldr` = `src/mod_zone_tirisfal_glades_loader.cpp` (22): conf `mod-zone-tirisfal-glades.Enable`, default true (`ldr:15`); the lines
    "[mod-zone-tirisfal-glades] disabled by mod-zone-tirisfal-glades.Enable -- no script registered" (`ldr:17`) or
    "[mod-zone-tirisfal-glades] Tirisfal Glades's scripts registered from the module" (`ldr:21`).
  - `conf` = `conf/mod-zone-tirisfal-glades.conf.dist` (12, `Enable = 1` at `conf:12`, text `conf:8-10`); `readme` = `README.md` (17).
- **Rows**: none (above). The wip package's sketch is section 1.8.
- **World** (all in `sql/`, identical in this worktree and on fork/1181dev):
  - `w0508` = `database_updates/world/20260508192404_world.sql` (`gameobject_template` replaced whole): 104593 'Mausoleum Trigger'
    (`w0508:3656`: type 10 GOOBER, display 1212, faction 0, flags 4 = Interact Condition, data0 lock 43, data1 quest 1819, data2 event
    0, data3 autoclose 655360 = 10 s, `script_name` 'go_mausoleum_trigger'); 176594 'Doors' (`w0508:7012`: type 0 DOOR, display 1189,
    flags 32 = No Despawn, data1 lock 0, data2 autoclose 196608 = 3 s, `script_name` 'go_mausoleum_door'); 103813 'Mausoleum Seal'
    (`w0508:3643`, template only, no spawn). The same values in `base/tw_world_gameobject_template.sql:72`.
  - `bgo` = `base/tw_world_gameobject.sql`: the door 44816 at 2389.1 337.902 40.013 o 2.24275, 900 s, state 1 (`bgo:56`); the trigger
    44766 at 2376.07 359.997 37.8147 o 2.36492, 900 s, state 1 (`bgo:57`). No later update moves or deletes them. Trigger to door
    25.65 yd; the summon spot is 1.84 yd from the door, on the side away from the trigger (inside).
  - `w0510` = `database_updates/world/20260510092659_world.sql` (`creature_template` replaced whole): Ulag the Cleaver 6390
    (`w0510:6998`: level 11, 260 hp, armor 538, faction 14, type 7, `ai_name` '', `script_name` '', `spell_list_id` 0, loot 0, gold
    2-10, `equipment_id` 6390); Deathguard Dillinger 1496 (`w0510:3361`); Calvin Montague 6784 (`w0510:7135`: `ai_name` 'EventAI',
    `script_name` '', faction 68); Deathguard Kel 12428 (`w0510:9561`: level 55, faction 68). Base template
    `base/tw_world_creature_template.sql:118` (222 hp, replaced by `w0510`). **No `creature` row of 6390** anywhere in `sql/`.
  - `w0507` = `database_updates/world/20260507165648_world.sql`: quest 1819 (`w0507:2450`: Method 2, ZoneOrSort -81 (Warrior),
    level 10, RequiredClasses 1, RequiredRaces 434 (Horde), PrevQuestId 1818, NextQuestInChain 1820, ReqCreatureOrGOId1 6390 x1, RewXP
    840, RewSpellCast 8121, no start or complete script); 1818 (`w0507:2449`); 590 (`w0507:1561`, Calvin's). `w0511` =
    `20260511154529_world.sql:7265` (1819's texts).
  - `w0507b` = `database_updates/world/20260507184157_world.sql`: Dillinger 1496 gives 1819 (`w0507b:6653`) and ends it
    (`w0507b:492`).
  - Neighbours (`base/tw_world_creature.sql`, distance from the door): rats 4075 at 35.7 / 42.1 / 49.5 yd; Deathguard Kel 12428 guid
    44557 at 2436.81 359.072 33.352 (52.2 yd); Deathguard Bartholomew 1742 guid 34111 (GuardAI, level 55, movement type 2,
    spawn 2289.3 391.4) whose patrol passes about 40 yd west of the door (his 43 yd aggro on Ulag: `REVIEW-mount.md` "After ti-rows2"); Dillinger guid 29796 at 2287.66 403.372 34.0 (about 120 yd). Four gameobjects 37097 at
    34-38 yd.
- **Core** on fork/1181dev 281bc15c7 (read by `git show`): `GameObject.cpp:1552-1572` (`Use`: the entry's
  `gameobject_use_generic_script` rows first, flags `GO_USE_HANDLED` 0x1 / `GO_USE_HANDLED_IF_MET` 0x2, `ObjectMgr.h:659-660`), `:1582`
  (then the player's `ScriptMgr::OnGameObjectUse`, `ScriptMgr.cpp:5038-5061`: `pGOHello` true ends the use), `:1597-1604` (DOOR:
  `UseDoorOrButton` + `gameobject_scripts` by guid), `:1723-1793` (GOOBER: quest not incomplete -> `break` before any change
  `:1749-1754`; `gameobject_scripts` `:1756-1763`; `RewardPlayerAndGroupAtCast` `:1772`; `GO_FLAG_IN_USE` `:1777`; `GO_ACTIVATED`
  `:1778`; `SetGoState(GO_STATE_ACTIVE)` `:1786`; cooldown = autoclose `:1788`), `:663-673` (door autoclose -> `ResetDoorOrButton`),
  `:675-684` (goober: `IN_USE` off, `GO_JUST_DEACTIVATED`), `:690-713` (`GO_JUST_DEACTIVATED` -> `SetGoState(GO_STATE_READY)`),
  `:1389-1393` (`ActivateToQuest`: the goober is clickable for 1819 incomplete), `:1504-1540` (`UseDoorOrButton`); `GameObject.h:468-482`
  (`GetAutoCloseTime` = data / 0x10000), `:603-604` (GO state ACTIVE 0, READY 1), `:660-663` (loot state NOT_READY 0, READY 1,
  ACTIVATED 2, JUST_DEACTIVATED 3); `SpellEffects.cpp:1887-1907` (`SendLoot`: a door or goober opened by a spell goes to `Use`), `:1947`
  (`EffectOpenLock`); `SharedDefines.h:295` (`GO_FLAG_INTERACT_COND` 0x4, printed "Interact Condition"); `Spell.cpp:5986` (the only
  server test of that flag); `GridSearchers.cpp:8-19` (`GetClosestGameObjectWithEntry`); `Object.h:1102` (`FindNearestCreature(entry,
  range, alive = true)`), `:87` (`TEMPSUMMON_TIMED_OR_DEAD_DESPAWN` = 1); `TemporarySummon.cpp:124-144` (gone when despawned, or after
  300 s alive out of combat); `CreatureAISelector.cpp:37-100` (no script and no `ai_name`: the AI by permit); `Commands/Commands.cpp:9730-9772`
  (`.gobject info <guid>`: "GO State: %u, Loot State: %u" `:9756`, "Flags: ..." when non-zero), `:10715` (`.npc aiinfo`);
  `Conditions.cpp:963-970` (`CONDITION_SCRIPT_LOADED`, also for a gameobject), `Conditions.h:80-83` (QUESTTAKEN 9, value2 1 =
  incomplete), `:117-127` (NEARBY_CREATURE 20, NEARBY_GAMEOBJECT 21), `:273`; `ScriptMgr.cpp:187` (`IsScriptLoaded`);
  `ScriptCommands.cpp:308-340` (MODIFY_FLAGS 4), `:691-781` (TEMP_SUMMON_CREATURE 10; the unique test `:727-748`, living only),
  `:3352-3363` (SET_GO_STATE 80); `ScriptMgr.h:888-889` (`SF_SUMMONCREATURE_UNIQUE` 0x04, `UNIQUE_TEMP` 0x08); `Map.cpp:2796`
  (`ScriptsStart`), `:1260` / `:3147` (`ScriptsProcess` in the map update); `Chat/Chat.cpp:857` (`module unload`, SEC_CONSOLE);
  `Maps/ServerTrace.cpp:160` (the trace covers dungeon maps only).

World convention: ONE card per subject, the same file run on a C++ world (i2 / w2: the module loaded) and on a rows
world (i3 / w1: the module not loaded, the rows applied). The world picks the mode; the card neither cleans nor switches it. The C++ is
the reference unless proven wrong (A16). A premise failure is "nelze posoudit", not red. Every card lists both of its runs.

**World proof: none in game once the rows exist.** The module holds no creature and Ulag gets his AI by permit on both worlds
(`CreatureAISelector.cpp:37-100`); the gameobjects' `script_name` is printed by no GM read that tells a held name from a free one; the
rows' skipped start on a C++ world (D6) is not traced on map 0 (`ServerTrace.cpp:160`). **Today** the worlds do differ in game (D1:
no Ulag and an auto-resetting trigger on a rows world), but that is the defect the wip removes, not a proof. So the cards record the
reads (W2) and rely on the run's world and on the lab’s startup-line read (W1, open check 9). DECISIONS candidate 1, the same as Grim
Reaches.

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes or a chance, **U** unobservable (the
reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

Marks: `s` the Setup hop, `t` the trigger use, `u` the door use, `u2` the second door use, `a` the pull (One's first swing at Ulag),
`d` Ulag's death, `t2` the trigger use after the kill, `n` the door use without the quest (ti-door).

## 1. Inventory

### 1.1 Gameobjects, units, quest (map 0)

| Entry | Name | Facts | Spawn | On a C++ world | On a rows world |
|---|---|---|---|---|---|
| 104593 (GO) | Mausoleum Trigger | GOOBER, flags 4 (Interact Condition), lock 43, quest 1819, event 0, autoclose 10 s (`w0508:3656`) | 44766, 2376.07 359.997 37.8147 o 2.36492, 900 s, state 1 (`bgo:57`) | `go_mausoleum_trigger` (`tg:67-80`) | the core's goober use (`GameObject.cpp:1723-1793`); after the wip, its row |
| 176594 (GO) | Doors | DOOR, flags 32 (No Despawn), lock 0, autoclose 3 s (`w0508:7012`) | 44816, 2389.1 337.902 40.013 o 2.24275, 900 s, state 1 (`bgo:56`) | `go_mausoleum_door` (`tg:49-65`) then the core's door use | the core's door use (`GameObject.cpp:1597-1604`); after the wip, its row first |
| 6390 | Ulag the Cleaver | level 11, 260 hp, faction 14, undead, no spells, no EventAI, no script (`w0510:6998`) | **none**: only the door hook's summon at 2390.26 336.47 40.01 o 2.26 (`tg:60`) | AI by permit | the same; never summoned today (D1) |
| 1496 | Deathguard Dillinger | gives and ends 1819 (`w0507b:6653`, `:492`) | 29796, 2287.66 403.372 34.0 (about 120 yd) | default | default |
| 1819 (quest) | Ulag the Cleaver | Warrior (class 1), Horde (races 434), level 10, prev 1818, kill 6390 x1 (`w0507:2450`) | Dillinger | | |

The template 103813 'Mausoleum Seal' (`w0508:3643`) has no spawn and no script: not part of the mechanic. No areatrigger, event,
gossip or creature AI of the zone is named by the module. The header's quest 590 and `npc_calvin_montague` (`tg:20`, `tg:27`) are
not in the file: Calvin Montague 6784 runs on his `EventAI` with or without the module (X1, TI2 item 5).

### 1.2 The way in

No `game_tele` row is needed: the Setup goes by `.go xyz` to a spot between the two objects (about 2377.6 357.4, z by `trt lint-cards
--fix-z`, lab point 3), 3 yd from the trigger and 22.6 yd from the door spot. The door is used from about 2387.6 340.5 (3 yd from the
door on the trigger's side, 22.7 yd from the trigger), reached by a trt walk. Both use spots keep the other object inside the hooks'
30 yd (MT6, MD8).

Amended after the first runs (`REVIEW-r357.md`): the straight walk between the two spots stalls 8.8 yd out against a tall hull (a
V-shaped model, apex near 2381.2 351.0, 6-9 yd high). Every walk between the trigger and the door now bends at 2383.0 354.5, and the
trigger spot is 2378.5 359.0 (2.6 yd north of the trigger, clear of the hull); the Setup's hop is `.go object 44766`.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0) | the world log at start: a log read for the lab (6.9) | M | n/a | none (the card's run starts after the world's start) |
| W2 | the reads that could tell the worlds apart | the trigger's state after a use with the quest (MT4), Ulag present (MD4) | the same once the wip is in; today they differ (D1) | `.gobject info 44766` / `44816` in the Setup, recorded; **not** a world proof | M | = (after the wip) | both cards (Setup) |
| W3 | the module unloaded while running | the hooks leave the script map | the rows act from the next use (`IsScriptLoaded` false, `ScriptMgr.cpp:187`) | none: `module unload` is a console command (`Chat.cpp:857`), not a player's act | U | D7 | none |

### 1.4 The Mausoleum Trigger (104593, guid 44766), "MT"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MT1 | the trigger stands, closed | base (`bgo:57`, state 1) | base | `.gobject info 44766` s: "GO State: 1, Loot State: 1" (premise; a run inside the 10 s of an earlier use waits and reads again) | M | = | ti-ulag, ti-door |
| MT2 | without 1819 taken (or after it is done) a use changes nothing | `tg:69-70` false -> the core: quest not incomplete -> `break` before any change (`GameObject.cpp:1749-1754`) | the core, the same | ti-door: use 44766 at n+5 without the quest; `.gobject info 44766` at +2: "GO State: 1"; ti-ulag: t2 after the kill (quest complete) the same | M | = | ti-door, ti-ulag |
| MT3 | with 1819 incomplete and the door within 30 yd of the player, the trigger opens | `tg:72`, `tg:74` `SetGoState(ACTIVE)` | today the core's goober (`:1786`), the same state; after the wip, its SET_GO_STATE 0 | `.gobject info 44766` at t+2: "GO State: 0" | M | = (state only; see MT4) | ti-ulag |
| MT4 | the hook ends the use: no "In Use", loot state stays READY, **no 10 s reset** | `tg:76` `return true` skips `:1777-1788` | today the goober runs: Loot State 2 (ACTIVATED), "In Use", back to "GO State: 1" after 10 s (`:675-713`); after the wip, the row's `GO_USE_HANDLED_IF_MET` ends the use like the C++ | `.gobject info 44766` at t+2: "GO State: 0, Loot State: 1", forbid "In Use"; again at t+14: "GO State: 0" | M | D1 -> D5 | ti-ulag |
| MT5 | the door's Interact Condition flag is taken off | `tg:75` | after the wip, MODIFY_FLAGS remove 0x4 on the door | `.gobject info 44816` at t+2: forbid "Interact Condition" (it is not on the door's data, flags 32: the read cannot fall, TI2 item 1); expect the "Flags: No Despawn" line | M | D8 | ti-ulag |
| MT6 | a use with the door beyond 30 yd of the player does nothing special | `tg:72` false -> the core's goober | the core's goober; after the wip, NEARBY_GAMEOBJECT from the player | none: the trigger's use range keeps the player within 26-30 yd of the door from any side; an edge for the eyes (lab point 7) | E | D3 | none |

### 1.5 The Doors (176594, guid 44816), "MD"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MD1 | the door stands closed | base (`bgo:56`, state 1, flags 32) | base | `.gobject info 44816` s: "GO State: 1", "Flags: No Despawn" (premise) | M | = | ti-ulag, ti-door |
| MD2 | without the quest the door opens and closes after 3 s, no Ulag | `tg:51-52` false -> `UseDoorOrButton` (`:1597-1604`, `:1504-1540`), reset `:663-673` | the core, the same | ti-door: use at n; `.gobject info 44816` at n+1 "GO State: 0", at n+6 "GO State: 1"; forbid `seen 6390` n..n+8 | M | = | ti-door |
| MD3 | with the quest the door puts the trigger back | `tg:54`, `tg:56` `SetGoState(READY)` | today nothing (the trigger has already reset itself after 10 s, MT4); after the wip, SET_GO_STATE 1 on the trigger | `.gobject info 44766` at u+2: "GO State: 1" (after MT4's "GO State: 0" at t+14) | M | D1 | ti-ulag |
| MD4 | with the quest the door summons Ulag at 2390.26 336.47 40.01 o 2.26 | `tg:58-60` | today **nothing** (no rows; Ulag has no spawn); after the wip, TEMP_SUMMON_CREATURE 6390 | `seen 6390` u..u+3 `mn 1`; `.gps` with Ulag selected at u+3 (recorded; within 2 yd of the spot); an eyes shot | M | D1, D2 | ti-ulag, ti-door |
| MD5 | one Ulag at a time: a second door use with a living Ulag within 100 yd of the player summons none | `tg:58-59` (`FindNearestCreature` living only, `Object.h:1102`) | after the wip, the summon's unique test (limit 1, 100 yd) | ti-ulag u2: `seen 6390` u..u2+5 `mx 1`; Lua count of units named "Ulag the Cleaver" around One = 1 | M | D2 | ti-ulag |
| MD6 | the trigger is not needed: the door alone brings Ulag with the quest | `tg:54` finds the trigger whatever its state | after the wip, the same (the condition asks the trigger's presence, not its state) | ti-door: no trigger use; `seen 6390` u..u+3 `mn 1` | M | = (after the wip) | ti-door |
| MD7 | with the quest the door still opens | `tg:61` `return false` -> `UseDoorOrButton` | the row has no handled flag -> the core | `.gobject info 44816` at u+1: "GO State: 0" | M | = | ti-ulag |
| MD8 | a use with the trigger beyond 30 yd of the player does nothing special | `tg:54` false -> the door only | after the wip, NEARBY_GAMEOBJECT from the player | none: an edge only from the far side of the door (lab point 7) | E | D3 | none |
| MD9 | Ulag goes 300 s after his summon if alive and out of combat, or when his corpse is gone | `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN`, 300000 (`tg:60`, `TemporarySummon.cpp:124-144`) | the wip's despawn type 1 and delay 300000 | none: a 300 s wait for one clause; the cards kill him | E | D2 | none |

### 1.6 Ulag the Cleaver (6390) and the quest, "UL" and "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| UL1 | his AI is the core's default (no script, no `ai_name`) | `CreatureAISelector.cpp:37-100` | the same | `.npc aiinfo` with him selected at u+3: recorded (AIName empty, ScriptName empty expected) | M | = | ti-ulag |
| UL2 | he fights in melee only and says nothing | no spell list, no event, no text (`w0510:6998`) | the same | forbid `start` / `spell` lines `by 6390` a..d; forbid "Ulag the Cleaver says" / "yells" u..d+3 | M | = | ti-ulag |
| UL3 | his death credits 1819 | `w0507:2450` (ReqCreatureOrGOId1 6390 x1) | the same | Lua quest log "Ulag the Cleaver" objective 1/1 (or complete) at d+3 | M | = | ti-ulag |
| UL4 | the summoner and the 100 yd centre are the player, not the door | `tg:58`, `tg:60` (`pPlayer->`) | after the wip, the step's source swapped to the user | none: at the door the two centres are 3 yd apart; nothing a player sees | U | D2 | none |
| Q1 | the quest chain: Dillinger gives 1819 after 1818, to a Horde Warrior | `w0507:2450`, `w0507b:6653`, `:492` | the same | none: the chain is base data, not the module's; Orko (Horde Warrior) gets it by FALLBACK `.quest add 1819` (the chain 1818 -> 1819 is not played) | E | = | none |
| X1 | `npc_calvin_montague` / quest 590 in the header | not in the file (`tg:20`, `tg:27`) | n/a | none: nothing registered, nothing to read | U | n/a | none |

### 1.7 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the rows do not exist | the trigger stays open and loot-ready until a door use (MT4); the door resets it and summons Ulag (MD3, MD4) | the trigger runs the core's goober (10 s, "In Use", Loot State 2); the door opens only; **no Ulag, quest 1819 cannot be done** | **open** (R1; the wip of 1.8 closes it) | MT4, MD3, MD4 |
| D2 | the summon's owner, uniqueness and despawn | `pPlayer->SummonCreature`, living Ulag within 100 yd of the player, type 1, 300 s (`tg:58-60`) | TEMP_SUMMON_CREATURE (`ScriptCommands.cpp:691-781`): the source must be swapped to the player, `SF_SUMMONCREATURE_UNIQUE` with limit 1 and distance 100 (`:727-748`, living only), despawn type 1, delay 300000 | **to make equal in the wip** | MD4, MD5 (MD9, UL4 unseen) |
| D3 | where the 30 yd searches start | the player (`tg:54`, `tg:72`) | NEARBY_GAMEOBJECT (`Conditions.h:117-127`) from the user (the condition's target) and the buddy search of the step from the player | **to make equal in the wip** | none (MT6, MD8 are E) |
| D4 | when the step acts | inside the use | one map update later (`Map.cpp:2796`, `:1260`, `:3147`) | **accepted** (the reads come at +1 to +3 s) | MT3, MD3, MD4 |
| D5 | the trigger's use ended by the script | `return true` (`tg:76`) skips the goober (no "In Use", no reset) | the trigger's row `GO_USE_HANDLED_IF_MET` 0x2 (handled only when the condition passed, `GameObject.cpp:1552-1572`); the door's row no handled flag (the door still opens, MD7) | **to make equal in the wip** | MT4, MD7 |
| D6 | the rows on a C++ world | the hooks act | SCRIPT_LOADED reversed on the gameobject (`Conditions.cpp:963-970`) fails while the module holds the name: no script starts, not handled, the hook runs | **equal on both** | none (U, not traced on map 0) |
| D7 | the module unloaded at run time, or `Enable = 0` at start | no hook | `IsScriptLoaded` false (`ScriptMgr.cpp:187`): the rows act from the next use | **equal on both** by design | none (W3) |
| D8 | the door's Interact Condition flag | `RemoveFlag` (`tg:75`) | MODIFY_FLAGS remove 0x4 on the door (`ScriptCommands.cpp:308-340`) | **to make equal in the wip** (equal either way on this data: the door has no 0x4, TI2 item 1) | MT5 |
| D9 | Ulag's mount and his first aggro (D4's consequence, found on w1 / w2-20261109-222840) | the summon comes inside the use, before `UseDoorOrButton` (`tg:60`; `GameObject.cpp:1581` before `:1599` on fork/1181dev 45b004d27): the door is still closed, its model blocks sight (`GameObject.cpp:2543-2544`), so the aggro check at his entry (`Unit.cpp:8945` -> `:10943`, `Creature.cpp:4022` `IsWithinLOSInMap`) fails; he stands **mounted** (template `mount_display_id` 10720, `w0510:6998`, put on by `Creature.cpp:2822-2826`) behind the door until One moves | the door's row has no handled flag: the core opens the door in the use (`GameObject.cpp:1599`) and the summon runs a map update later (`Map.cpp:2828`, `:1260`) with the door open: he sees One within his 5 yd at once, takes him as target in his create packet and enters combat, which **unmounts** him (`Creature.cpp:3539-3540`) | **open** (R2) | ti-ulag Door, ti-door Door alone: a forbid of `target 6390 -> player` / his attack on the player from the use; the step Mount after it: `.debug fields show 133` (UNIT_FIELD_MOUNTDISPLAYID) "Value of index 133 : 10720", the same forbid up to the read, premises: Ulag picked, no other unit attacks him (Deathguard Bartholomew 1742's patrol, `REVIEW-mount.md` "After ti-rows2") |

### 1.8 The rows to add (the wip sketch, R1)

Not on any line. The wip (step 3 of TI1, an Opus GO-review before the sha goes) writes, with its own ids:

| Rows | What | Acts on a C++ world? |
|---|---|---|
| condition c1 | SCRIPT_LOADED reversed, checked on the gameobject (the source) | the guard: false while the module holds the name |
| condition c2 | QUESTTAKEN 1819, value2 1 (incomplete), on the user | |
| conditions c3 / c4 | NEARBY_GAMEOBJECT 176594 within 30 / NEARBY_GAMEOBJECT 104593 within 30, from the user | |
| trigger condition | AND(c1, c2, c3) | false: no start, not handled |
| door condition | AND(c1, c2, c4) | false: no start |
| `gameobject_use_generic_script` 104593 | flags 0x2 (`GO_USE_HANDLED_IF_MET`) -> a generic script: SET_GO_STATE 0 on the source (`ScriptCommands.cpp:3352-3363`); MODIFY_FLAGS remove 0x4 on the buddy door 176594 within 30 yd of the player | skipped, the hook runs |
| `gameobject_use_generic_script` 176594 | flags 0 (the door still opens) -> a generic script: SET_GO_STATE 1 on the buddy trigger 104593 within 30 yd of the player; TEMP_SUMMON_CREATURE 6390 at 2390.26 336.47 40.01 o 2.26 from the player, `SF_SUMMONCREATURE_UNIQUE`, limit 1, distance 100, despawn type 1 (`TEMPSUMMON_TIMED_OR_DEAD_DESPAWN`), delay 300000 | skipped, the hook runs |

Verdict once applied: nothing doubles on a C++ world (D6); a rows world plays MT3-MT5, MD3-MD7 and UL1-UL3 like the C++. A world
needs a restart (or the right reload) after the update; open checks 4 and 9 say whether each world has it.

## 2. Existing cards (read)

None. A grep of `test-cases/` on fork tc/cards-new-way and of trt `Claude outputs/karty/test/` for 104593, 176594, 6390, 44766,
44816, 1819, Ulag, Mausoleum, Tirisfal and `mod-zone-tirisfal-glades` finds only false hits: a Deadmines `creature_spells` id 6390
(another table's id), line numbers in `test-cases/Dragonmaw-Retreat/`, and Scarlet Monastery cards whose exit lands in Tirisfal (map 0
landings, not this module). z6 / z6c (`_general/_world`) cover five other zone modules, not this one.

## 3. Gap classes (every E and U line)

- **E** (4): MT6 and MD8 (the 30 yd edges from the far side, lab point 7), MD9 (the 300 s despawn; the cards kill Ulag), Q1 (the
  chain is not played; `.quest add 1819` is the FALLBACK).
- **U** (3): W3 (`module unload` is a console command), UL4 (summoner / centre = the player; 3 yd from the door, no read), X1 (the
  header names a script the file does not hold).
- **M without a card** (1): W1, a log read for the lab (6.9).
- **Out of the module** (DECISIONS candidate 3): Calvin Montague's `EventAI` and quest 590, and the zone's other base AI, which no
  module or rows touch.

## 4. Party

Orko alone (`party = ["Orko"]`, `group = false`), the level 60 Orc Warrior (Horde; a Horde lead takes no bots). The Deathguards
around the Mausoleum are friendly to him, so none attacks him after `.gm off`; quest 1819 is a Horde Warrior quest he may hold, given
by `.quest add` all the same (the chain is not the subject). No `.god on`: Ulag hits for 21-25 and nothing else near is hostile to a
Horde level 60. GM only for the setup and the reads (`.gm on/off`, `.go object`, `.quest add 1819`, `.quest remove 1819`, `.gobject
info`, `.npc aiinfo`, `.gps`, `.debug fields show`). The kill is Orko's own melee (260 hp). No bots.

Until 2026-11-10 the cards played One (Human Warrior, Alliance) with `.god on`: on i2 Deathguard Elite 7980 attacked him after
`.gm off` and broke the trigger's Opening cast (`REVIEW-cards.md`, "After r385/r386"). Ulag (faction 14) is hostile to every
player and the hooks test only the quest (`tg:51-52`, `tg:69-70`), so the lead's side changes no mechanic of section 1.

## 5. Card plan (2 cards)

| Card | Folder | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| ti-ulag | `Mausoleum` | i2 / w2 | i3 / w1 | Setup; Trigger; Door; Again; Fight; After | W2, MT1-MT5, MD1, MD3-MD5, MD7, UL1-UL3, MT2 (after) | 120 s |
| ti-door | `Mausoleum` | i2 / w2 | i3 / w1 | Setup; Closed; Quest; Door alone; Kill | W2, MT1, MT2, MD1, MD2, MD4, MD6 | 90 s |

ti-ulag is the module's whole quest path (trigger, door, Ulag, credit); ti-door holds the no-quest negatives and the door-alone path
(TI2 item 1). **Both are expected red on the rows world until the wip of 1.8 is applied** (D1: MT4, MD3, MD4 / MD6 fall); green on the
C++ world. A red rows run before the wip is the measure of R1, not a card defect.

**Split across worlds:** yes, each card is one file run on the C++ world and on the rows world; map 0 is per world, so the two runs
share nothing. Within one world the two cards use the same two gameobjects and the same summoned Ulag: run them one after another,
not in parallel (ti-door's Kill leaves no living Ulag; ti-ulag's Setup premise asks for none). No cut into sub-cards: each is one
place, about 160 s (ti-ulag) and 120 s (ti-door). On one world ti-door goes first: a ti-ulag stopped between its Trigger and
Door steps leaves the trigger open with no timer (MT4) until a door use with 1819 incomplete or a world restart, and ti-door's MT1
premise fails until then.

**Built** (2026-11-09): `test-cases/Tirisfal-Glades/ti_cards.py` writes `Mausoleum/ti-ulag/card.toml` (7 steps, 46 clauses) and
`Mausoleum/ti-door/card.toml` (6 steps, 23 clauses); `--check`, `lint-cards` (0 errors) and `play --dry` pass. Reviewed by Opus
(2026-11-09, `REVIEW-cards.md`: the step Ulag and the step Place are added, the Opening cast is waited for). First runs (r357-r360)
stopped at the walk to the door; fixed in `REVIEW-r357.md`: ti-ulag 7 steps, 47 clauses; ti-door 7 steps (the trigger use of Closed
in a step Trigger of its own), 25 clauses.

### 5.1 Card spec

Each card's `[card]`: `dungeon = "Tirisfal Glades"`, `suites = ["Tirisfal-Glades"]`, `covers = ["modules/mod-zone-tirisfal-glades/"]`,
`depends` = the module, `rows:<the wip's update>` once it has a name, `trt:crates/trt/`; a header comment naming the C++ run and the
rows run and saying there is no in-game world proof (the world section above). Quotes cite the row ids. English text.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.go xyz` to the trigger spot (1.2), wait 5 s; premises
  `.gobject info 44766` "GO State: 1, Loot State: 1" (MT1) and `.gobject info 44816` "GO State: 1" (MD1), each reply waited for; a
  Lua premise: no living unit named "Ulag the Cleaver" near One (a living one from an earlier run: wait for his 300 s, or "nelze
  posoudit"). FERR from Setup.
- **Played where a player can**: the uses are One's own clicks (`{ click = { object = 44766 } }`, `{ click = { object = 44816 } }`;
  `use` if the click form cannot open the trigger's lock 43, lab point 1); the walk to the door is a trt walk; the pull is One's own
  swing (`.gm off`, `AttackTarget()`, then `{ melee = true }` before any long wait, B271). GM only for the reads and the quest.
- **Every window hangs on a mark set by the act and ends inside its step** (`t` the trigger use, `u` the door use, `u2` the second
  door use, `a` the first swing, `d` the death, `t2` the trigger use after the kill, `n` the door use without the quest).

Per card:
- **ti-ulag.** Setup as above, plus `.quest add 1819` (FALLBACK, Q1) and a Lua quest-log read "Ulag the Cleaver" 0/1. Trigger: `.gm
  off`, use 44766, mark t; `.gobject info 44766` at t+2: "GO State: 0, Loot State: 1", forbid "In Use" (MT3, MT4); `.gobject info
  44816` at t+2: forbid "Interact Condition", expect "Flags: No Despawn" (MT5); `.gobject info 44766` at t+14: "GO State: 0" (MT4, no
  10 s reset). Door: trt walk to the door spot, use 44816, mark u; `seen 6390` u..u+3 `mn 1` (MD4); `.gobject info 44816` at u+1 "GO
  State: 0" (MD7); `.gobject info 44766` at u+2 "GO State: 1" (MD3); pick Ulag (`until TargetByName('Ulag the Cleaver', true)`), `.gps`
  and `.npc aiinfo` recorded (MD4, UL1); an eyes shot. Again: wait for the door to close (u+5), use 44816, mark u2; `seen 6390` u..u2+5
  `mx 1`, Lua count 1 (MD5). Fight: `AttackTarget()`, mark a, melee hold until he is dead (260 hp), mark d; `hp- 6390 0/` a..a+30
  `mn 1`; forbid `start`/`spell` `by 6390` a..d and "Ulag the Cleaver says" / "yells" u..d+3 (UL2); Lua quest log "Ulag the Cleaver"
  1/1 at d+3 (UL3). After: trt walk back, use 44766, mark t2; `.gobject info 44766` at t2+2: "GO State: 1" (MT2, the quest is
  complete).
- **ti-door.** Setup as above, plus `.quest remove 1819` (no quest; a no-op if One never had it). Closed: trt walk to the door spot,
  `.gm off`, use 44816, mark n; `.gobject info 44816` at n+1 "GO State: 0", at n+6 "GO State: 1" (MD2); forbid `seen 6390` n..n+8;
  trt walk to the trigger, use 44766 at n+10; `.gobject info 44766` at +2 "GO State: 1" (MT2). Quest: `.quest add 1819`. Door alone:
  trt walk to the door spot, no trigger use, use 44816, mark u; `seen 6390` u..u+3 `mn 1` (MD6, MD4); an eyes shot. Kill: pick Ulag,
  `AttackTarget()`, melee hold until dead, `hp- 6390 0/` `mn 1` (cleanup for the next card, not judged); `.quest remove 1819` last.

## 6. Open checks (the lab, read-only)

Ten points (nine SELECT groups and one log read). Run each on the world DB of i2 (C++) and i3 (rows), and w1 / w2 if they are to run
these cards, and answer per world in the port notes, then a section 9.x here. Points 2, 4 and 9
decide whether a world can run the cards at all.

1. The two gameobject templates and the seal (MT1, MD1, MT5):
   ```sql
   SELECT `entry`, `type`, `displayId`, `name`, `faction`, `flags`, `data0`, `data1`, `data2`, `data3`, `script_name` FROM `gameobject_template` WHERE `entry` IN (104593, 176594, 103813);
   ```
   Expected 104593: 10, 1212, 0, flags 4, 43 / 1819 / 0 / 655360, `go_mausoleum_trigger`; 176594: 0, 1189, flags 32, data0-2 0 / 0 / 196608,
   `go_mausoleum_door`; 103813: no script.
2. The spawns (MT1, MD1):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `state` FROM `gameobject` WHERE `id` IN (104593, 176594, 103813);
   ```
   Expected: one 44766 (104593) at 2376.07 359.997 37.8147, one 44816 (176594) at 2389.1 337.902 40.013, both map 0, state 1; no 103813.
3. Ulag and his neighbours (UL1, UL2, MD4, lab point 4):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `health_max`, `faction`, `unit_flags`, `ai_name`, `script_name`, `spell_list_id`, `equipment_id`, `flags_extra` FROM `creature_template` WHERE `entry` IN (6390, 1496, 6784, 12428);
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` = 6390 OR (`map` = 0 AND `position_x` BETWEEN 2329 AND 2449 AND `position_y` BETWEEN 278 AND 398);
   ```
   Expected 6390: 11 / 11, 260, 14, `ai_name` '', `script_name` '', `spell_list_id` 0; no `creature` row of 6390; near the door the
   rats 4075 and Deathguard Kel 44557 (12428), whose movement decides lab point 4.
4. Nothing scripts the two objects or Ulag today (R1, D1, D6):
   ```sql
   SELECT * FROM `gameobject_use_generic_script` WHERE `entry` IN (104593, 176594);
   SELECT `id`, `command`, `datalong` FROM `gameobject_scripts` WHERE `id` IN (44766, 44816);
   SELECT `id`, `command`, `datalong` FROM `event_scripts` WHERE `datalong` IN (6390, 104593, 176594);
   SELECT `id`, `command`, `datalong`, `condition_id` FROM `generic_scripts` WHERE `datalong` IN (6390, 104593, 176594);
   ```
   Expected: no rows on any world before the wip (then the wip's rows on the rows world, and on a pooled DB on both).
5. The quest (UL3, Q1):
   ```sql
   SELECT `entry`, `Title`, `Method`, `ZoneOrSort`, `RequiredClasses`, `RequiredRaces`, `PrevQuestId`, `NextQuestInChain`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOCount1`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` = 1819;
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` = 1819;
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` = 1819;
   ```
   Expected: 2, -81, 1, 434, 1818, 1820, 6390, 1, 0, 0; Dillinger 1496 gives and ends.
6. The names bind one entry each (D6):
   ```sql
   SELECT `entry`, `name` FROM `gameobject_template` WHERE `script_name` IN ('go_mausoleum_door', 'go_mausoleum_trigger');
   SELECT `entry`, `name` FROM `creature_template` WHERE `script_name` = 'npc_calvin_montague';
   ```
   Expected: 176594 and 104593; no creature (X1).
7. Ulag has no AI rows (UL1, UL2):
   ```sql
   SELECT `id`, `event_type`, `action1_script` FROM `creature_ai_events` WHERE `creature_id` = 6390;
   SELECT `entry` FROM `creature_spells` WHERE `entry` IN (SELECT `spell_list_id` FROM `creature_template` WHERE `entry` = 6390 AND `spell_list_id` <> 0);
   ```
   Expected: none (the Deadmines `creature_spells` id 6390 is not his: his `spell_list_id` is 0).
8. The lock (lab point 1):
   ```sql
   SELECT `entry`, `name` FROM `gameobject_template` WHERE `data0` = 43 AND `type` IN (3, 10);
   ```
   For comparison only (the lock itself is DBC data the DB does not hold).
9. The log read (W1): in each world's last startup log, the module line (`ldr:21` on a C++ world; `ldr:17` or no line on a rows world)
   and any error naming the scripts: `grep -n -E "mod-zone-tirisfal-glades|go_mausoleum_door|go_mausoleum_trigger|npc_calvin_montague|104593|176594" Server.log`.
10. Ulag's mount (D9, R2), per world (w1 and w2 at least):
   ```sql
   SELECT `entry`, `mount_display_id`, `detection_range`, `display_id1`, `faction` FROM `creature_template` WHERE `entry` = 6390;
   SELECT * FROM `creature_addon` WHERE `guid` IN (8001199, 8001201, 8001204, 8001206);
   SELECT `entry`, `flags` FROM `gameobject_use_generic_script` WHERE `entry` = 176594;
   SELECT `id`, `priority`, `command`, `datalong`, `datalong2`, `data_flags` FROM `generic_scripts` WHERE `id` = 10459302 ORDER BY `priority`;
   ```
   Expected on both: 10720, 18 (`w0510:6998`); no `creature_addon` row at the summons' runtime guids (w2 0x7a16af / 0x7a16b1, w1
   0x7a16b4 / 0x7a16b6), so the mount is the template's on both. On w1 the door row flags 0 and 10459302 p0-p1 (today); after R2, flags 2
   and p0-p2. Equal templates prove D9 is a code-path difference (the order of the summon and the door), not a world DB difference.

## 7. Notes for the first runs, lab questions

1. The trigger's lock 43: whether `{ click = { object = 44766 } }` opens it (an open-lock cast, `SpellEffects.cpp:1947` -> `SendLoot` ->
   `Use`) and how long the cast is; if the click form fails, try `use`. Widen t..t+2 if the cast takes longer.
2. The trigger carries Interact Condition (flags 4): the client lets One click it only while 1819 is incomplete (`ActivateToQuest`,
   `GameObject.cpp:1389-1393`). In ti-door's Closed step (no quest) the click may be refused by the client: then the use goes by
   `use` (the server's own quest test, MT2, is what is judged); record which.
3. The floors: run `trt lint-cards --fix-z` on both cards for the `.go xyz` spot; the first run's `.gps` and shot confirm One stands
   on the ground between the stones.
4. Deathguard Kel (level 55, faction 68, 52 yd) and One (Alliance) with `.gm off`: if he aggroes, record his path; `.god on` keeps One
   up, but his swings fill the combat log. If he comes every time, the Setup may move the spots a few yards west (both stay within
   30 yd, 1.2). Superseded 2026-11-10: the cards play Orko (Horde), the guards are friendly (section 4).
5. Ulag (level 11) will likely not aggro a level 60: the pull is One's swing. If he walks out of the door gap before the swing, the
   melee hold follows him.
6. `.gobject info` prints several lines in one message (`Commands.cpp:9756`): the clauses match "GO State: 0, Loot State: 1" as one
   substring; check the chat log splits the lines as expected.
7. The 30 yd edges (MT6, MD8): from the trigger the door is 25.65 yd away, so the far sides are 26-30 yd; an eyes check only, if ever.
8. A rerun inside 300 s finds a living Ulag only if a card stopped before its Kill; the Setup premise catches it.
9. The world proof gap (section 1.3, W2): the review records which world each run used from its header; a green pair is one C++ and
   one rows run, the rows run only after the wip is applied.

## 8. Coverage check (Opus, 2026-11-09)

Independent inventory of the module (2 names, 97 lines of C++, the loader, the README and the conf) against the world rows on
fork/1181dev 281bc15c7; no rows exist to check.

### 8.1 Every row to its card

Read by a card: W2; MT1-MT5; MD1-MD7; UL1-UL3.

No card: M: W1 (log read, 6.9); E: MT6, MD8, MD9, Q1; U: W3, UL4, X1.

### 8.2 Module defects (the TI2 list) and rows defects

TI2, a fix on a branch off fork/1181dev 281bc15c7. What the cards cannot see is said per item.

1. **Low.** `tg:75`: the trigger takes 0x4 (Interact Condition) off the door, but the door's data has no 0x4 (flags 32, `w0508:7012`):
   a no-op. The door can be used without the trigger and the intended order (trigger, then door) is not enforced (MD6 reads it).
   Fix: the door's template flags 36 and the flag put back at the door's reset (the rows then copy it), or drop the line as dead.
   DECISIONS candidate 2.
2. **Low.** `tg:54`, `tg:72`: both 30 yd searches start at the player, not at the used object; the objects are 25.65 yd apart, so a
   use from the far side can miss the other one (MT6, MD8, E). Fix: search from `pGo`.
3. **Low.** `tg:76`: `return true` skips the goober's "In Use", loot state and 10 s reset, so the trigger stays open until a door use
   (MT4); a player who opens it and walks away leaves it open with no timer. Fix: return false and let the core's goober run
   (the state the hook sets is the one the core sets).
4. **Trivial.** `tg:59`: `ulag->IsDead()` cannot be true: `FindNearestCreature` finds living units only (`Object.h:1102`).
5. **Doc.** `tg:20`, `tg:27`: the header names quest 590 and `npc_calvin_montague`, which the file does not hold (Calvin is
   `EventAI`, `w0510:7135`). Fix: drop them from the header.
6. **Doc.** `readme:13-15`, `conf:8-10`: unloading "gives the creatures their `ai_name`"; this module holds only gameobjects, and
   their replacement is the rows of 1.8, which neither file names (none exist yet). Fix: name the gameobjects and the wip's update.

Rows defects:

- **R1** (high): no rows exist for either gameobject. On a rows world the trigger runs the core's goober and the door only opens:
  Ulag never comes and quest 1819 cannot be done (D1). Fix: the wip of 1.8 (TI1 step 3, Opus GO-review), applied on the rows world
  by the lab, then both cards green on both worlds.
- **R2** (medium, D9, `REVIEW-mount.md`): the door's row (176594, 10459302, flags 0) lets the core open the door in the use, and the
  summon follows a map update later through the open door: Ulag aggroes One at once and loses his mount (10720), where the C++
  summons him behind the closed door and he stands mounted until One moves. Fix (a delta to the wip `ti-rows`, Opus GO-review first):
  `UPDATE gameobject_use_generic_script SET flags = 2 WHERE entry = 176594 AND script_id = 10459302 AND flags = 0` (handled only
  when the condition passes) and a third step `generic_scripts` (10459302, delay 0, priority 2, command 11 OPEN_DOOR, datalong 0,
  datalong2 3, target_type 0, data_flags 0, the rest 0), so the steps run trigger reset, summon, then the door opens (the source
  is the door, OPEN_DOOR takes a gameobject source, `ScriptCommands.cpp:782-817` on 45b004d27; 3 s = the template's autoclose 196608). On a C++ world the
  condition fails, the use is not handled and nothing changes (D6).

Data note, no defect: 1819 is a Horde Warrior class quest (races 434, class 1); the cards take it by FALLBACK.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | MT4 falls on today's rows world (Loot State 2, "In Use", reset at 10 s); MD3 / MD4 / MD6 fall with no rows; MD5 falls on a second Ulag; MD2 falls on a summon without the quest; MT5 **cannot fall** on this data (TI2 item 1), kept as a recorded read |
| 2. GM-set vs played | played: the trigger and door uses, the walks, the pull and the kill; GM-set: `.quest add` / `.quest remove`, `.go xyz`, `.god on`, the reads |
| 3. places a player cannot reach | none: the Setup spot is open ground; lab point 3 checks z |
| 4. which world | no in-game proof once the wip is in (W2); the run header plus the lab’s W1 read; DECISIONS 1 |
| 5. shortcut kills | none: Ulag (260 hp) dies to One's melee |
| 6. anchored windows | `t`, `u`, `u2`, `a`, `d`, `t2`, `n`, each set by the act and inside its step |
| 7. scaled | none (the 300 s despawn is not waited for, MD9 E) |
| 8. what the card does not see | the E and U rows (section 3); TI2 items 2-6; UL4; D3, D6 |
| 9. console errors | FERR from Setup; a world without the wip gives no error, only red MT4 / MD3 / MD4 / MD6 on the rows run |
| 10. staleness | `depends` = `modules/mod-zone-tirisfal-glades/`, `rows:<the wip's update>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, the quest (FALLBACK), `.god on`, the premises |

## DECISIONS candidates

1. The world proof for this module: no in-game read tells i2 from i3 once the wip is in (W2; the rows' skip is not traced on map 0,
   `ServerTrace.cpp:160`). Default: accept the run's world plus the lab’s startup-line read per world (W1, 6.9), as Grim Reaches.
   Alternative: a core change (trace script steps on continents, or a GM read of `IsScriptLoaded` for the selected gameobject).
2. The door's intent (TI2 item 1): default, the rows copy the C++ as it acts (the flag removal a no-op, the door usable without the
   trigger) and the C++ fix waits for the owner; alternative, flags 36 on the template and the fix in both modes together.
3. Calvin Montague (6784, quest 590) and the zone's other base AI: no module touches them; default, leave them to the EPIC10 zones
   sweep.

## Counts

24 mechanic rows: M 17, E 4, U 3. 16 of the 17 M are read by a card (W2 as a recorded premise in both); W1 has none (a log read).

| Class | Rows |
|---|---|
| M (17) | W1, W2, MT1, MT2, MT3, MT4, MT5, MD1, MD2, MD3, MD4, MD5, MD6, MD7, UL1, UL2, UL3 |
| E (4) | MT6, MD8, MD9, Q1 |
| U (3) | W3, UL4, X1 |

D: 9:

| Class | Count | D |
|---|---|---|
| open | 2 | D1, D9 |
| to make equal in the wip | 4 | D2, D3, D5, D8 |
| accepted | 1 | D4 |
| equal on both | 2 | D6, D7 |

TI2: 6 items: low 3 (items 1-3), trivial 1 (item 4), doc 2 (items 5, 6). Rows defects: R1 (high, the rows are missing; a wip package
is needed); R2 (medium, the door opens before the summon, D9; a delta to the wip).

Old cards: 0.

New cards: 2:

| Folder | Cards |
|---|---|
| `Mausoleum` | ti-ulag, ti-door |
