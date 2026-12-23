# Elemental Invasions (map 1: Un'Goro Crater, Silithus, Azshara, Winterspring): the audit sheet

Opus 5.5 (the coverage check of the event module). Same structure as `test-cases/Bloody-Coins/SHEET.md` (an event with
`game_event` rows), `test-cases/Nerubian-Overseer/SHEET.md`, `test-cases/Lord-Kazzak/SHEET.md`, `test-cases/Snowball/SHEET.md` and
the zone sheets `test-cases/Moonglade/SHEET.md` and `test-cases/Silithus/SHEET.md`. the owner’s rule: an event is done like a
dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that differ from the
C++ are a rows defect unless the C++ is proven wrong). This is an EVENT (board decision), not a world boss module. Row ids
(R2, IF1, BF3 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.9.

It covers the whole module `modules/mod-event-elemental-invasions`: **eight registered names**, all registered (no dead struct;
one dead field, item 5), in two AI structs (`ei:329-372`):
- `elemental_invasion_riftAI` (a `GameObjectAI`), four names `go_elemental_invasion_rift_fire` / `_water` / `_earth` / `_air`, on
  the rift gameobjects 179666 / 179665 / 179664 / 179667. Every 70 s, while its element's `game_event` (68 fire, 69 air, 70 earth,
  71 water) runs and the rift stands in its zone, it reads the element's saved kill count and stage, raises the stage at 50 kills
  (or when this rift's own hour timer ran out), and refills each of its 2 + stage (at most 6) invader slots whose creature is gone
  from the map (`ei:49-133`).
- `npc_invaderAI` (a `ScriptedAI`), four names `npc_blazing_invader` 14460, `npc_whirling_invader` 14455, `npc_thundering_invader`
  14462, `npc_watery_invader` 14458: two element spells each on C++ timers, melee, and a death that adds one to the element's
  saved kill count while the element's rift event runs (`ei:178-327`).

**The module never brings the boss and never ends an invasion.** Both are the **core's**: the hardcoded world event 13
`ElementalInvasion` (`HE:18-162`) starts the rift events, starts the boss events 72-75 at stage 5, moves stage 6 (the boss died) to
7, stops everything after five minutes and resets the counts for the next invasion 2-4 days later. **Event 13 is disabled on the
line** (`ge13`), and a disabled hardcoded event never updates (`GE:628-640`). Events 68-75 are hardcoded with no time window, so
they never start or stop by themselves (`GE:645`): on every world today an invasion runs only when a GM types `.event start 68-71`,
its boss comes only by `.event start 72-75`, and nothing ends either but `.event stop` or a restart. The bosses 14461, 14454, 14464
and 14457 are **not the module's**: their spells, yells and death are rows on both modes (EventAI and `creature_spells`), and their
death writes the element's stage variable 6 (`cas`). No struct holds a creature or player pointer (the slots are `ObjectGuid`s):
no dangling-pointer risk.

**Count:** 77 mechanic rows: M 48, E 21, U 8 (47 M read by a new card; W1 is a log read for the lab). **Cards: 8** new (`ei-` prefix,
free in `test-cases/`, `MAP.tsv`, `INDEX.md` and the flat cards): four rift cards (ei-fire-rift, ei-air-rift, ei-earth-rift,
ei-water-rift) and four boss cards (ei-charr, ei-windreaver, ei-avalanchion, ei-tempestria). No old card covers the module.
**Rows today** (fork/1181dev **a40cc4acb**, the base world and every dated update): the four invaders have their `script_name`
and `ai_name` ''; the four rift templates have their `script_name` and nothing else; no EventAI, spell list, script or condition
row names an invader or a rift; no row but the four boss death scripts writes the variables 30008-30011, and no row reads any of
30008-30020. On a rows world the rifts appear and do nothing: **no invader ever comes from a rift, nothing counts, the stage never
moves**; the boss events spawn their boss and its 3-4 guards (invaders that only melee). **A rows wip package is needed** (R1,
section 8.2; free ids **5502601-5502699**; no quest scripts, the module has no quest). **D: 14** (rows wrong 4, open 2, accepted 1,
equal on both 7). **Module defects: 9 items** (medium 1, low 3, trivial 3, doc 2), plus 2 core notes. **Rows defects: 2** (R1
high: no rows twin; R2 low: the bosses' respawn). **Lead faction (4.1):** every card plays **One**, the level 60 Human Paladin,
alone: the invaders and bosses are faction 91, hostile to both factions, in contested zones (neutral content).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-event-elemental-invasions/` on fork/1181dev **a40cc4acb** (the module's last commit **bfc12d0a1**, docs),
  read by `git show`. This worktree is tc/ei-sheet off fork tc/cards-new-way d7d70fac0. 374 lines of C++ plus the loader, the
  README and the conf:
  - `ei` = `src/event_elemental_invasions.cpp` (374):
    - `ei:14-25` the entries: invaders 14460 Blazing, 14458 Watery, 14462 Thundering, 14455 Whirling; bosses 14461, 14457, 14464,
      14454.
    - `ei:27-43` `InvasionDataStruct {event, boss, invader, zone, varDeadInvaders, varStage}`: fire 68 / 14461 / 14460 / zone 490
      Un'Goro / 30012 / 30008; air 69 / 14454 / 14455 / 1377 Silithus / 30015 / 30011; earth 70 / 14464 / 14462 / 16 Azshara /
      30014 / 30010; water 71 / 14457 / 14458 / 618 Winterspring / 30013 / 30009. The `boss` field is never read.
    - `ei:45-47` `MIN_RIFT_SPAWN` 3, `MAX_RIFT_SPAWN` 6, `DEAD_INVADERS` 50.
    - `elemental_invasion_riftAI` `ei:49-133`: `m_uiTimer` 500 ms, `m_uiIncreaseTimer` 1 h, `ObjectGuid m_uiInvadersGuid[6]`.
      - `DoSpawn` `ei:63-91`: `SummonCreature` at the rift, `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN`, 2 h; up to 20 tries of
        `GetWalkRandomPosition(65 yd)` until the point is more than 15 yd (2D) from the rift; `SetHomePosition` there with a random
        orientation; wander 30, `RANDOM_MOTION_TYPE`, `SetCorpseDelay(5 min)`, `MoveRandom(true, 30)` if not in combat; the GUID
        into the slot.
      - `UpdateAI` `ei:93-132`: the hour timer counts down while it is larger than the frame's diff; every 70 s: return if the
        element's event is not active (`sGameEventMgr.IsActiveEvent`) or the rift's zone is not the element's; read kills (default
        0) and stage (default 1); if stage < 5 and (kills >= 50 or this rift's hour timer < the diff): stage + 1, kills 0, both
        saved, the hour timer back to 1 h; `spawnCount = min(3 + stage - 1, 6)`; `DoSpawn(i)` for each slot whose GUID the map
        does not find (a corpse is found).
    - the factories `ei:135-153`: fire, water, earth, air rift AI with their element index.
    - the spells `ei:159-176`: Chilled 20005, Frost Shock 19133, Knockdown 11428, Earth Shock 23114, Whirlwind 17207, Lightning
      Shield 12550, Blast Wave 23113, Fire Shield 11968.
    - `npc_invaderAI` `ei:178-307`:
      - `Reset` `ei:193-201`: Chilled 2-5 s, Shock 3-5 s, Knockdown 0.1-0.5 s, Whirlwind 0.1-0.5 s, Blast Wave 1-5 s, Shield
        0.1-0.2 s.
      - `JustDied` `ei:203-210`: if the element's event is active, kills + 1, saved. No killer check.
      - `UpdateAI` `ei:212-306`: returns without a hostile target and a victim (the timers run only in combat). Fire `ei:219-239`:
        Fire Shield on itself with `CF_AURA_NOT_PRESENT`, re-armed 6-8 s whatever the result; Blast Wave if the victim is within
        10 yd, re-armed 13-18 s only on `CAST_OK`. Air `ei:240-260`: Lightning Shield on itself, re-armed 10-12 s whatever the
        result; Whirlwind within 8 yd, 9-12 s on `CAST_OK`. Earth `ei:261-281`: Knockdown on the victim within 5 yd, 11-15 s on
        `CAST_OK`; Earth Shock on the victim, 9-13 s on `CAST_OK`. Water `ei:282-302`: Chilled within 5 yd, 5-8 s on `CAST_OK`;
        Frost Shock on the victim, 8-15 s on `CAST_OK`. Then `DoMeleeAttackIfReady`.
    - the factories `ei:309-327`; `AddSC` `ei:329-372` registers the eight names.
  - `ldr` = `src/mod_event_elemental_invasions_loader.cpp`: reads `mod-event-elemental-invasions.Enable` (default true); off:
    "[mod-event-elemental-invasions] disabled by mod-event-elemental-invasions.Enable -- no script registered"; on: "[mod-event-
    elemental-invasions] Elemental Invasions's scripts registered from the module".
  - `conf` = `conf/mod-event-elemental-invasions.conf.dist`: `Enable = 1`.
  - `readme` = `README.md`: taken from `src/scripts/events/event_elemental_invasions.cpp`; unloaded, the core gives the creatures
    their `ai_name`.
- **Core** (fork/1181dev a40cc4acb, `src/game/`):
  - `HE` = `HardcodedEvents.cpp`: `ElementalInvasion::Update` `HE:18-77`, `Enable` `HE:79-82` (empty), `Disable` `HE:84-102`,
    `StartLocalInvasion` `HE:104-108` (stage < 6 starts the rift event), `StartLocalBoss` `HE:110-119` (stage 5, or stage >= 6 with
    a delay set, starts the boss event), `StopLocalInvasion` `HE:121-144` (stage 6: the rift event stops, stage 7, delay = now + 5
    min; stage 7 and the delay passed: the boss event stops, delay 0), `ResetThings` `HE:146-162` (delay 0, kills 0, stage 1,
    `DELETE FROM creature_respawn` of the boss guid; the next invasion 2-4 days later by `urand`). `HEh` = `HardcodedEvents.h`:
    `EVENT_INVASION` 13, `EVENT_FIRE` 68 .. `EVENT_WATER` 71, `EVENT_BOSS_F` 72, `_A` 73, `_E` 74, `_W` 75; the variables
    `VAR_FIRE` 30008, `VAR_WATER` 30009, `VAR_EARTH` 30010, `VAR_AIR` 30011 (stage), `VAR_KILL_FIRE` 30012, `_WATER` 30013,
    `_EARTH` 30014, `_AIR` 30015, `VAR_INVAS_TIMER` 30016, the delays 30017-30020; `STAGE_BOSS` 5, `STAGE_BOSS_DOWN` 6,
    `STAGE_BOSS_DESPAWN` 7; the boss guids 58300 fire, 58000 air, 58100 earth, 1184054 water.
  - `GE` = `GameEventMgr.cpp`: `StartEvent` `GE:73-106` (with `overwrite`: start = now, end = start + `length`), `StopEvent`
    `GE:108-130`, `Update` `GE:622-683` (the hardcoded loop `GE:628-640` skips a disabled event; the window loop skips hardcoded
    events `GE:645`), `UnApply` / `ApplyNewEvent` `GE:685-735`. `GEh:30` `max_ge_check_delay` 86400. A restart truncates
    `game_event_status`; `activeAtShutdown` is used only in the window loop, so no hardcoded event comes back after a restart.
  - `Cmd` = `Commands/Commands.cpp`: `.event start` `Cmd:13012-13056` (refuses an active event, `LANG_EVENT_ALREADY_ACTIVE`, and a
    disabled one, `LANG_EVENT_DISABLED`; `StartEvent(id, true)`), `.event stop` `Cmd:13058-13098`, `.aoedamage [damage=1000]
    [range=10]` `Cmd:2954`, `.respawn` `Cmd:4979-5003` (the selected dead creature, else every dead creature in visibility
    range), `.npc delete` (a temporary summon is unsummoned). `.variable <index> [value]` (admin): no value or 0 reads ("Variable
    %u value is %u" / "Not found variable %u"), a value sets ("Variable %u changed from %u to %u" / "New variable %u set to %u"):
    **a GM cannot set 0**.
  - `OM` = `ObjectMgr` saved variables: kept in memory, written to the characters DB `variables` table (DELETE + INSERT on a saved
    set); they survive a restart.
  - `SC` = `Maps/ScriptCommands.cpp` (about `SC:2832-2850`): SET_SERVER_VARIABLE 54, `datalong3` 0 set, 1 add, 2 now; `datalong4`
    0x1 no save, 0x2 events next tick. TEMP_SUMMON_CREATURE 10: `datalong2` despawn delay, `datalong3` unique limit, `datalong4`
    unique distance, `dataint` flags, `dataint2` a generic script on the summon, `dataint3` attack target, `dataint4` despawn type.
  - `CAI` = `AI/CreatureAI.cpp`: `DoCastSpellIfCan` / `CanCastSpell` `CAI:51-176` (power `CAST_FAIL_POWER`, `CF_AURA_NOT_PRESENT`
    = `HasAura(spell)`, range and line of sight unless self range); the spell lists `CAI:197-272` (every `CREATURE_CASTING_DELAY`
    1200 ms, `AI/CreatureAI.h:146`; target 0 self, 1 victim, 4 a random hostile; a failed cast stays ready, a failed chance re-arms;
    delays in seconds). Observed rows tick: 1.25-1.35 s.
  - `TS` = `Objects/TemporarySummon.cpp:124-145`: `TIMED_OR_DEAD`: unsummoned after its corpse, or when the timer ran out while
    alive and out of combat; the timer restarts in combat and while dead.
  - `Map` = `Maps/Map.cpp:4286` `GetWalkRandomPosition`: moves the x / y / z it is given.
  - `Sel` = `AI/CreatureAISelector.cpp`: the script first; a script name not loaded and `ai_name` '' fall to the permit check:
    `AggressorAI` (melee only).
  - Conditions used by R1: `CONDITION_ACTIVE_GAME_EVENT` 12, `CONDITION_SAVED_VARIABLE` 70, `CONDITION_SAVED_VARIABLE_BIT` 94.
- **Rows** (fork/1181dev, read as files):
  - `ct` = `sql/database_updates/world/20260510092659_world.sql:10158-10168` (the table rebuilt): 14454 The Windreaver (60 elite,
    16786 hp, scale 3, `spell_list_id` 144540, EventAI, waypoints, `school_immune_mask` 8); 14455 Whirling Invader (57-58,
    3062-3158 hp, **mana 0**, `unit_class` 1, `npc_whirling_invader`, `ai_name` ''); 14457 Princess Tempestria (60 elite, 16786
    hp, 144570, EventAI); 14458 Watery Invader (56-58, `npc_watery_invader`, inhabit 1); 14460 Blazing Invader (54-56,
    `unit_class` 2, `npc_blazing_invader`); 14461 Baron Charr (58 elite, 15791 hp, 144610, EventAI); 14462 Thundering Invader
    (55-57, `npc_thundering_invader`); 14464 Avalanchion (58 elite, 15791 hp, scale 3, 144640, EventAI). All faction 91.
  - `fac` = `faction_template` 91: our mask 8, hostile mask 1: hostile to every player.
  - `gt` = `20260508192404_world.sql:8017-8020` (the table rebuilt): 179664 Earth rift (display 1647, size 1.5), 179665 Water
    (6397), 179666 Fire (6333, size 1.5), 179667 Air (6332); type 5, `data3` 1, the four script names.
  - `geg` = `sql/base/tw_world_game_event_gameobject.sql` with `go` = `tw_world_gameobject.sql`: **55 rifts**, all map 1, respawn
    25 s: event 68 fire, guids 399340-399354 (15, Un'Goro; 399340 at -7055.42 -1253.83 -266.09); 69 air, 58000-58015 (16,
    Silithus; 58000 at -6417.79 1498.31 4.66); 70 earth, 399355-399364 (10, Azshara; 399355 at 4683.27 -7180.39 98.83); 71 water,
    399365-399371 and 3996149-3996155 (14, Winterspring; 399365 at 6527.73 -3935.95 660.68). No other spawn of the four entries.
  - `gec` = `tw_world_game_event_creature.sql` with `cre` = `tw_world_creature.sql`: event 72 Baron Charr 58300 (-7359.95
    -1220.91 -267.63, 78 waypoints) and Blazing Invaders 58313-58315; 73 The Windreaver 58000 (-6693.16 1773.41 3.55, 49 points)
    and Whirling Invaders 58032-58034; 74 Avalanchion 58100 (4594.05 -7436.63 87.97, 39 points) and Thundering Invaders
    58130-58132; 75 Princess Tempestria 1184054 (6512.86 -4037.31 658.42, 10 points) and Watery Invaders 1184055, 1184057-1184059.
    Bosses respawn 999999999 s; guards 604800 s, `SPAWN_FLAG_ACTIVE`, wander 5-15. No other spawn of the eight entries.
  - `ge` = `sql/base/tw_world_game_event.sql:47`: 68-75 hardcoded 1, disabled 0, start and end 0000-00-00, occurence 1, length
    999999999; 13 hardcoded. `ge13` = `20260905183441_world.sql` ("elemental_invasion_disable.sql"): event 13 disabled 1. The only
    other dated `game_event` change is an end date of event 83. No `game_event_quest`, `game_event_creature_data` or event mail row
    names 13 or 68-75.
  - `cs` = `creature_spells` (base): 144610 Charr: Flame Buffet 9574 (target 4, first 8-12 s, then 8-12 s), Fireball Volley 15285
    (self, 6-10 / 15-20); 144540 Windreaver: Chain Lightning 23106 (target 0, 8-12 / 8-12), Enveloping Winds 23103 (target 4, 6-10
    / 18-24), Lightning Cloud 23105 (target 4, 10-16 / 14-20), Shock 23104 (target 1, 6-8 / 6-8); 144570 Tempestria: Cone of Cold
    22746 (target 0, 8-12 / 14-18), Frost Nova 14907 (6-10 / 15-20), Frostbolt 23102 (target 1, 4-6 / 6-8), Geyser 10987 (10-14
    / 10-14); 144640 Avalanchion: Ground Tremor 6524 (8-12 / 10-15), Boulder 23392 (target 1, 6-10 / 15-20), Trample 5568 (8-12 /
    8-12).
  - `cae` / `cas` = `creature_ai_events` / `creature_ai_scripts` (base): per boss an out-of-combat timer (33 %, every 60 s), a
    SPAWNED text and a DEATH script: Charr 1446101 (SET_SERVER_VARIABLE 30008 = 6, saved; text 9661), Windreaver 1445401 (30011,
    9668), Tempestria 1445701 (30009, 9664), Avalanchion 1446401 (30010, 9660). The only rows that write 30008-30020; no
    `conditions` row reads them.
  - `bt` = `broadcast_text` (base): spawn texts 9662 Charr "Hear me, denizens of the Crater! I come to burn this land of its
    impurity!", 9669 Windreaver (an emote) "%s and his invading forces appear amidst a tumultuous conflagration in the northwest
    of Silithus.", 9666 Tempestria "This frozen land shall suffice for a start. ...", 9658 Avalanchion "Tiny mortals - me HERE!
    Doom you meet!"; out-of-combat texts 9676, 9679, 9674, 9673 (in the boss order above).
  - `st` = `spell_template` (base): 11968 Fire Shield (an instant school damage of 1 to enemies around the caster, no aura); 12550
    Lightning Shield (aura 43 on self, 10 s recovery, **mana cost 5**); 17207 Whirlwind (aura 23 triggering 15576, 50 damage
    around, every 2 s); 11428 Knockdown (stun and 59 damage, melee range, 5 s recovery); 23114 Earth Shock (163 damage and an
    interrupt); 19133 Frost Shock (179 damage, -51 % speed); 20005 Chilled (auras 138 and 33, melee range); 23113 Blast Wave
    (122-140 damage, -51 % speed, category 250).
  - `lt` = `20260511053220_world.sql` (the loot tables rebuilt): 14461 Primordial Flame 83550 (100 %, group 6) and Un'Goro Ash
    11829 (quest); 14454 Unyielding Gust 83553; 14464 Evershifting Stone 83551; 14457 Unmelting Ice 83552; the rest world loot
    and references. Invaders: 11829 on 14460, Twilight Tablet Fragment 20378 on 14455 (quest drops). `it` =
    `tw_world_item_template.sql`: 83550-83553 class 15; no quest names them.
  - Updates that name the module's entries at all: 20260505222630, 20260508192404, 20260510092659, 20260511053220,
    20260513084003:100 (a `-14457` reference, not this boss), 20260516050606, 20260614124739, 20260629195406 (item ids and float
    substrings).
- **Old cards:** trt `Claude outputs/karty/test/*.toml` and every `test-cases/**` card on fork/tc/cards-new-way (section 2).

## 1. Inventory

### 1.1 Units, objects, texts (map 1)

| Element | Event | Rift (entry, spawns) | Invader | Boss (event, guid, spawn) | Stage / kills var | Zone |
|---|---|---|---|---|---|---|
| fire | 68 | 179666, 15 | 14460 Blazing Invader | 14461 Baron Charr (72, 58300, -7359.95 -1220.91 -267.63) | 30008 / 30012 | 490 Un'Goro Crater |
| air | 69 | 179667, 16 | 14455 Whirling Invader | 14454 The Windreaver (73, 58000, -6693.16 1773.41 3.55) | 30011 / 30015 | 1377 Silithus |
| earth | 70 | 179664, 10 | 14462 Thundering Invader | 14464 Avalanchion (74, 58100, 4594.05 -7436.63 87.97) | 30010 / 30014 | 16 Azshara |
| water | 71 | 179665, 14 | 14458 Watery Invader | 14457 Princess Tempestria (75, 1184054, 6512.86 -4037.31 658.42) | 30009 / 30013 | 618 Winterspring |

All eight creatures are faction 91 (`fac`), hostile to both factions. The boss texts are in 1.6; no gossip, no vendor, no quest
belongs to the module.

### 1.2 The way in and the way

A player meets an invasion by walking into the zone while it runs: the rifts stand at fixed points (`geg`), the invaders wander
up to 30 yd from a point 15-65 yd from their rift, and the boss walks its waypoints with its guards. A card hops to open ground
about 30 yd from the subject (`.go xyz`, z from `FLOOR.go`), before the event is started, so the start is seen as a player sees it.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader logs that the scripts are registered (on) or not (off) | `ldr` | none | none: a server log line (6.1) | M | equal | none |
| W2 | the world proof: an invader's AI class (`npc_invaderAI` on a C++ world, `AggressorAI` on a rows world today, `EventAI` after R1) | `ei:309-372`, `Sel` | `ct` (`ai_name` '') | `.npc aiinfo` on the first invader or guard (recorded as the world's mode) | M | D2 | every card |
| W3 | the module unloaded at run time | `ldr` | n/a | none: a console command | U | D14 | none |
| W4 | the conf key `Enable` (default 1) | `conf`, `ldr` | n/a | none: reading | E | equal | none |

### 1.4 The rifts, "R" (`elemental_invasion_riftAI`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| R1 | a rift appears with its event and leaves with its stop (`game_event_gameobject`, respawn 25 s) | core `GE:685-735` | `geg`, `go` | `seen` 179666 (and its element's entry) within 3 s of `.event start`; `gone` within 3 s of `.event stop` | M | equal | rift cards |
| R2 | the first tick 0.5 s after the AI starts: 3 invaders at stage 1 | `ei:54`, `ei:98-130` | none (R1) | 3 or more invader creates within 0.3-3 s of the start mark | M | D1 | rift cards |
| R3 | the spawn point: 20 tries of a 65 yd random walk until more than 15 yd from the rift; home there, random facing, wander 30 | `ei:63-91`, `Map` | none (R1) | each new invader's first position more than 15 yd from the rift (2D); the largest distance recorded (item 4) | M | D1, D5 | rift cards |
| R4 | the refill: every 70 s each missing slot is refilled; a corpse still holds its slot (5 min corpse delay) | `ei:124-128`, `ei:81` | none (R1) | after two kills and the stage bump, the tick adds the new slot only: no create at the two corpses' slots (counted by distance, recorded where rifts are close) | M | D1, D6 | rift cards |
| R5 | an inactive event: the tick returns, nothing spawns | `ei:104` | n/a | none: a rift exists only while its event runs (R1) | E | equal | none |
| R6 | the zone check: a rift outside its element's zone does nothing | `ei:107` | n/a | none: all 55 points read as inside their zones by position; the zone ids are open check 7.4 | E | equal | none |
| R7 | 50 kills: stage + 1, kills 0, both saved | `ei:113-119` | none (R1) | kills set to 49, one real kill, then within 72 s `.variable` reads stage 2 and kills 0 | M | D4 | rift cards |
| R8 | the hourly bump, per rift: each rift's own 1 h timer raises the stage, so N loaded rifts raise it N steps in one tick (item 1); a remainder at or above the tick's diff never fires (item 6) | `ei:95-96`, `ei:113` | none (R1) | none: an hour of C++ time, no lab knob (a scaled count would be a C++ change) | U | D7 | none |
| R9 | the slot count `min(2 + stage, 6)`: 3 at stage 1, 4 at stage 2 | `ei:121-122` | none (R1) | the new slot at stage 2 (R4) | M | D1 | rift cards |
| R10 | stage 5 and up: no bump; at 6 (the boss died) every rift keeps 6 slots and nothing ends the invasion while event 13 is disabled (item 8) | `ei:113`, `HE:121-144` | `cas` (the stage 6) | none: reading (the cards never run a rift and a boss of one element together) | E | equal | none |
| R11 | the slots are GUIDs, no pointer | `ei:61`, `ei:126` | n/a | none: reading | E | equal | none |
| R12 | only rifts in loaded grids act; a grid reload makes a new AI (empty slots, a new hour timer) | core grid update | n/a | none: reading; the card stays in its grid | E | equal | none |
| R13 | the rift data: type 5, displays, sizes, 55 spawns, respawn 25 s | `ei:329-345` | `gt`, `geg` | none: data, the same on both | E | equal | none |

### 1.5 The invaders, "I" (`npc_invaderAI`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| I1 | the four script names give each invader its element's AI | `ei:309-372` | `ct` (`script_name`) | `.npc aiinfo` on the first invader (W2) | M | D2 | rift cards |
| I2 | the timers start at `Reset` and count only while it has a victim | `ei:193-201`, `ei:214` | none (R1) | none: reading (each window is measured from the pull) | E | D2 | none |
| I3 | a death while its element's rift event runs: kills + 1, saved | `ei:203-210` | none (R1) | `.variable <kills>` before and after one real kill: + 1 | M | D3 | rift cards |
| I4 | a death while the rift event does not run: nothing counted | `ei:205` | none | the boss card's guards killed with event 68+n off, and the rift card's leftover after `.event stop`: `.variable <kills>` unchanged | M | equal | all cards |
| I5 | any death counts: no killer check (a GM kill, a guard's own death) | `ei:203` | none | none: reading (item 9) | E | D3 | none |
| I6 | a summon outlives `.event stop`: timed or dead, 2 h, out of combat | `ei:67`, `TS` | none | after `.event stop` the invaders are not `gone` (Restore) | M | D1 | rift cards |
| I7 | the corpse lies 5 min | `ei:81` | none | none: reading (R4 relies on it) | E | D6 | none |
| I8 | melee | `ei:305` | `Sel` (AggressorAI on rows) | swings of the invader on One | M | equal | rift cards |
| I9 | the boss events' guards are invaders (3 or 4 per boss, respawn 604800, active) and run the same AI | `ei:309-327` | `gec`, `cre` | `.npc aiinfo` on a guard (W2), then their kill (I4) | E | D2 | none |
| I10 | the invaders' loot: world loot and two quest drops (11829, 20378) | not the module's | `lt` | none: data | E | equal | none |
| IF1 | Fire Shield 11968 on itself (a 1-damage pulse): first 0.1-0.2 s, then every 6-8 s whatever the result | `ei:219-229` | none (R1) | the 14460's casts of 11968 on the wire: the first and two repeats | M | D2, D8 | ei-fire-rift |
| IF2 | Blast Wave 23113 with the victim within 10 yd: first 1-5 s, then 13-18 s after a success | `ei:230-238` | none (R1) | casts of 23113: the first and one repeat; the slow on One recorded | M | D2, D8 | ei-fire-rift |
| IA1 | Lightning Shield 12550 on itself: first 0.1-0.2 s, then every 10-12 s whatever the result; costs 5 mana, the invader has none: predicted never cast (item 2) | `ei:240-250`, `CAI:51-176` | none (R1) | recorded: casts of 12550 and the invader's buffs, not judged | U | D13 | ei-air-rift (recorded) |
| IA2 | Whirlwind 17207 with the victim within 8 yd: first 0.1-0.5 s, then 9-12 s after a success; its 15576 pulses every 2 s | `ei:251-259` | none (R1) | casts of 17207; the 15576 damage lines recorded | M | D2, D8 | ei-air-rift |
| IE1 | Knockdown 11428 on the victim within 5 yd: first 0.1-0.5 s, then 11-15 s after a success | `ei:261-271` | none (R1) | casts of 11428; One's stun recorded | M | D2, D8 | ei-earth-rift |
| IE2 | Earth Shock 23114 on the victim: first 3-5 s, then 9-13 s after a success | `ei:272-280` | none (R1) | casts of 23114 | M | D2, D8 | ei-earth-rift |
| IW1 | Chilled 20005 on the victim within 5 yd: first 2-5 s, then 5-8 s after a success | `ei:282-292` | none (R1) | casts of 20005; One's debuff recorded | M | D2, D8 | ei-water-rift |
| IW2 | Frost Shock 19133 on the victim: first 3-5 s, then 8-15 s after a success | `ei:293-301` | none (R1) | casts of 19133 | M | D2, D8 | ei-water-rift |

### 1.6 The bosses, "B" (not the module's: rows on both modes)

The bosses run EventAI and their spell lists on every world (`ct`, `cs`, `cae`, `cas`); the module only reads their entries in a
dead field (item 5). Their windows are spell-list windows on both modes: the first and repeat ranges of `cs`, plus one tick
(1.25-1.35 s), plus the cast time of a spell the boss was still casting (a failed cast stays ready to the next tick, `CAI:197-272`).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BF1 | Baron Charr spawns with event 72 (and 3 Blazing Invaders) and yells 9662 | core `GE:685-735` | `gec`, `cae` | `seen` 14461 within 3 s of `.event start 72`; the yell within 0-3 s | M | D9 | ei-charr |
| BF2 | Flame Buffet 9574 on a random hostile: first 8-12 s, then 8-12 s | n/a | `cs` 144610 | casts of 9574 from the pull: the first and two repeats | M | D9 | ei-charr |
| BF3 | Fireball Volley 15285 (self, around): first 6-10 s, then 15-20 s | n/a | `cs` 144610 | casts of 15285: the first and one repeat | M | D9 | ei-charr |
| BF4 | his death: stage 30008 set to 6, saved; text 9661 | n/a | `cas` 1446101 | the "dies" line; the text within 0-2 s; `.variable 30008` reads 6 | M | D9 | ei-charr |
| BF5 | his loot: Primordial Flame 83550 (100 %) | n/a | `lt` | One loots the corpse; 83550 in the bag | M | equal | ei-charr |
| BF6 | the out-of-combat text 9676 (33 % every 60 s) | n/a | `cae` | none: a chance, out of combat | U | equal | none |
| BA1 | The Windreaver spawns with event 73 (and 3 Whirling Invaders) with the emote 9669 | core | `gec`, `cae` | `seen` 14454 within 3 s; the emote recorded only (an emote's range is short, One stands out of pull range) | U | D9 | ei-windreaver (recorded) |
| BA2 | Chain Lightning 23106: first 8-12 s, then 8-12 s | n/a | `cs` 144540 | casts of 23106: the first and two repeats | M | D9 | ei-windreaver |
| BA3 | Enveloping Winds 23103 on a random hostile: first 6-10 s, then 18-24 s | n/a | `cs` 144540 | casts of 23103: the first and one repeat | M | D9 | ei-windreaver |
| BA4 | Lightning Cloud 23105 on a random hostile: first 10-16 s, then 14-20 s | n/a | `cs` 144540 | casts of 23105: the first and one repeat | M | D9 | ei-windreaver |
| BA5 | Shock 23104 on the victim: first 6-8 s, then 6-8 s | n/a | `cs` 144540 | casts of 23104: the first and three repeats | M | D9 | ei-windreaver |
| BA6 | his death: 30011 set to 6; text 9668 | n/a | `cas` 1445401 | "dies"; the text; `.variable 30011` reads 6 | M | D9 | ei-windreaver |
| BA7 | his loot: Unyielding Gust 83553 | n/a | `lt` | 83553 in the bag | M | equal | ei-windreaver |
| BA8 | the out-of-combat text 9679 | n/a | `cae` | none: a chance | U | equal | none |
| BW1 | Princess Tempestria spawns with event 75 (and 4 Watery Invaders) and says 9666 | core | `gec`, `cae` | `seen` 14457 within 3 s; the text within 0-3 s | M | D9 | ei-tempestria |
| BW2 | Cone of Cold 22746: first 8-12 s, then 14-18 s | n/a | `cs` 144570 | casts of 22746: the first and one repeat | M | D9 | ei-tempestria |
| BW3 | Frost Nova 14907: first 6-10 s, then 15-20 s | n/a | `cs` 144570 | casts of 14907: the first and one repeat; One's root recorded | M | D9 | ei-tempestria |
| BW4 | Frostbolt 23102 on the victim: first 4-6 s, then 6-8 s | n/a | `cs` 144570 | casts of 23102: the first and three repeats | M | D9 | ei-tempestria |
| BW5 | Geyser 10987: first 10-14 s, then 10-14 s | n/a | `cs` 144570 | casts of 10987: the first and one repeat | M | D9 | ei-tempestria |
| BW6 | her death: 30009 set to 6; text 9664 | n/a | `cas` 1445701 | "dies"; the text; `.variable 30009` reads 6 | M | D9 | ei-tempestria |
| BW7 | her loot: Unmelting Ice 83552 | n/a | `lt` | 83552 in the bag | M | equal | ei-tempestria |
| BW8 | the out-of-combat text 9674 | n/a | `cae` | none: a chance | U | equal | none |
| BE1 | Avalanchion spawns with event 74 (and 3 Thundering Invaders) and yells 9658 | core | `gec`, `cae` | `seen` 14464 within 3 s; the text within 0-3 s | M | D9 | ei-avalanchion |
| BE2 | Ground Tremor 6524: first 8-12 s, then 10-15 s | n/a | `cs` 144640 | casts of 6524: the first and one repeat | M | D9 | ei-avalanchion |
| BE3 | Boulder 23392 on the victim: first 6-10 s, then 15-20 s | n/a | `cs` 144640 | casts of 23392: the first and one repeat | M | D9 | ei-avalanchion |
| BE4 | Trample 5568: first 8-12 s, then 8-12 s | n/a | `cs` 144640 | casts of 5568: the first and two repeats | M | D9 | ei-avalanchion |
| BE5 | his death: 30010 set to 6; text 9660 | n/a | `cas` 1446401 | "dies"; the text; `.variable 30010` reads 6 | M | D9 | ei-avalanchion |
| BE6 | his loot: Evershifting Stone 83551 | n/a | `lt` | 83551 in the bag | M | equal | ei-avalanchion |
| BE7 | the out-of-combat text 9673 | n/a | `cae` | none: a chance | U | equal | none |
| BX1 | the bosses respawn after 999999999 s: once killed, the next start of their event spawns a corpse until `.respawn` or the core's reset (disabled) (rows defect R2) | `HE:146-162` | `cre` | none: the Restore's `.respawn` puts it back (5.1) | E | equal | none |
| BX2 | the waypoint paths (78, 49, 10, 39 points) and the guards' wander | n/a | `cre`, waypoints | none: reading; the card catches the boss near its spawn | E | equal | none |
| BX3 | faction 91, the Windreaver's nature immunity, the scales | n/a | `ct`, `fac` | none: data | E | equal | none |

### 1.7 The events, "G"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| G1 | events 68-75 are hardcoded with no window (start and end 0000-00-00, length 999999999): they never start or stop by themselves | core `GE:645` | `ge` | none: reading; open check 6.3 that none runs | E | equal | none |
| G2 | `.event start <id>` by a GM spawns the event's rows at once and is refused while the event runs; `.event stop` removes them | `Cmd:13012-13098`, `GE:73-130` | `ge`, `geg`, `gec` | each card's Setup and Restore (R1, BF1, BW1, BE1) | M | equal | all cards |
| G3 | event 13, the core's master of the whole cycle (start, boss at stage 5, the end five minutes after the boss, the reset and the next one 2-4 days later), is disabled: none of it runs | `HE:18-162`, `GE:628-640` | `ge13` | none: reading (DECISIONS 1) | E | D10 | none |
| G4 | a restart ends a running invasion silently (no hardcoded event comes back); the variables stay | `GE` | `OM` | none: reading (core note 1) | E | D11 | none |
| G5 | no quest, `creature_data` or mail row on 13 or 68-75 | n/a | `ge`, `gec` | none: reading | E | equal | none |

**The event in the lab** (the brief's questions):
- **Start and stop.** A rift card starts its element's event (`.event start 68` fire, `69` air, `70` earth, `71` water) in its
  Setup and stops it in its Restore; a boss card the same with 72-75. No card starts event 13 (disabled: `.event start 13` is
  refused) and no card runs a rift event and a boss event of one element together.
- **Already running.** `.event start` refuses an active event ("already active"): the card reads that line as a failed premise
  (cannot_judge) and its Restore still stops the event, so a run that crashed before its Restore does not leave it running for the
  next one. Open check 6.3 asks that nothing runs before the first card.
- **Stopped mid-card.** If a GM or a restart stops the event in the middle of a card, the rifts or the boss leave the client
  (`gone`), the invaders stay (I6) and nothing more is counted (I4); the card fails the next check that needs the event and its
  Restore runs as written.
- **By itself.** The time window can neither start nor stop 68-75 during a run (G1); event 13, the only thing that would, is
  disabled (G3).
- **Nothing left running:** every Restore stops its event and removes the invaders it can reach (5.1); the leftovers of other
  rifts in loaded grids go with the grid unload or their 2 h timer (open check 6.8).

### 1.8 The saved variables, "V"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| V1 | the kill counts 30012-30015: read (default 0) and written saved by the module | `ei:109`, `ei:207-209` | none (R1) | `.variable <kills>` lines | M | D3 | rift cards |
| V2 | the stages 30008-30011: read (default 1) and written by the module; set to 6 by the boss death rows | `ei:110`, `ei:117`, `cas` | `cas` | `.variable <stage>` lines | M | D4 | all cards |
| V3 | the timer and delays 30016-30020: the core's only, untouched while event 13 is disabled | `HE:18-162` | none | none: reading | E | equal | none |
| V4 | a GM cannot set a variable to 0 (`.variable` with 0 reads); only the module (or a script command) writes 0 | `Cmd` | `SC` | none: reading; shapes the Restore (5.1) | E | equal | none |
| V5 | what one invasion leaves after the Restore: stage 1 and kills 0 in the characters DB `variables` (rows that were absent before the first card) | `OM` | `OM` | the Restore's last reads: stage "value is 1", kills "value is 0" or "Not found" | M | equal | all cards |

### 1.9 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the rifts' invaders | 2 + stage (3-6) per rift, refilled every 70 s, 15-65 yd out | none: a rift is an object with no AI | **rows wrong** (R1) | R2, R3, R4, R9, I6 |
| D2 | the invaders' AI | two element spells on C++ timers and melee | melee only (`AggressorAI`) | **rows wrong** (R1) | W2, I1, IF1-IW2 |
| D3 | the kill count | + 1 per death while the rift event runs | nothing counts | **rows wrong** (R1) | I3, V1 |
| D4 | the stage bump at 50 kills | stage + 1, kills 0 | never | **rows wrong** (R1) | R7, V2 |
| D5 | the spawn point | a walkable random point by the navmesh, 15-65 yd, home there, random facing | R1: a fixed ring of six offsets per rift unless the core gives a random point (8.2) | **open** (core) | R3 |
| D6 | a corpse holds its slot | the slot is refilled only after the corpse left (up to 5 min + 70 s) | R1's `unique_limit` counts what it counts (alive only, or corpses too: a wip check) | **open** (wip check) | R4 |
| D7 | the hourly bump per rift (item 1) | each rift bumps on its own hour | R1 copies it: each rift trigger bumps on its own hour | **equal on both** (R1 copies it, DECISIONS 4) | R8 (U) |
| D8 | the first cast's precision | 0.1-5 s from the pull, per frame | R1: an EventAI timer or range event, checked per AI update; a first cast up to one tick late | **accepted** (the tolerance of 5.1) | IF1-IW2 |
| D9 | the bosses, their guards' spawn, texts and death | the same rows | the same rows | **equal on both** (not the module's) | BF1-BE5 |
| D10 | the boss never comes by itself, nothing ends the invasion | event 13 disabled | the same | **equal on both** (DECISIONS 1) | G3 (E) |
| D11 | a restart ends a running invasion | core | core | **equal on both** | G4 (E) |
| D12 | R1's rows on a C++ world | the scripts answer first | inert (1.10) | **equal on both** by design | 1.10 |
| D13 | Lightning Shield never cast for lack of mana (item 2) | `CAST_FAIL_POWER` | R1 copies the cast with the same check | **equal on both** (R1 copies it, DECISIONS 6) | IA1 (U, recorded) |
| D14 | the module unloaded at run time | the existing AIs stay until the object or creature is made again | the rows from the next spawn | **equal on both** by design | W3 (U) |

### 1.10 Under the loaded module (what R1's rows do on a C++ world)

| Rows (R1) | Acts on a C++ world? | Why |
|---|---|---|
| the invaders' `ai_name` 'EventAI' and their `creature_ai_events` | no | the invaders keep their `script_name`; the script is found first (`Sel`), so EventAI is never made |
| the four rift trigger templates and their 55 `game_event_creature` spawns | spawned, inert | each template carries its element's invader `script_name` (the gate, 8.2): on a C++ world it gets `npc_invaderAI`, which does nothing without a victim, and the trigger is not attackable and passive, so it never has one; its EventAI rows never run |
| R1's `conditions`, `creature_ai_scripts` and `generic_scripts` | no | read only by the rows above |

Verdict: nothing doubles; the gate is the `script_name` on the trigger template (a wip check on i1 proves it: no extra invader,
`.npc aiinfo` on a trigger shows `npc_invaderAI` with no victim).

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (the flat cards) and every `test-cases/**` card on fork/tc/cards-new-way for the
eight entries, 179664-179667, Invasion, invader, rift, Charr, Windreaver, Tempestria, Avalanchion, the variables 30008-30020 and
`ei-`.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| (none of the module's) | | | no card names a rift, an invader, a boss or a variable of the module |

Every hit is another thing: `a28.toml`, `a28r.toml` and the Blackwing Lair a28 / a28r cards match the boss entries only inside a
run id ("i1-20261018-114454", a number clash, confirmed); `ar25.toml` (Zul'Gurub) has the word "invaders"; the Deadmines
`dm-ironclad` SHEET ("Repel the invaders") and the Stranglethorn `sv-transpolyporter` card (-14460 is a coordinate) are unrelated.
No green card of another folder touches this module's units. Nothing to keep, rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (21): W4 (the conf); R5, R6, R10, R11, R12, R13 (rift reading and data); I2, I5, I7, I9, I10 (invader reading and data);
  BX1, BX2, BX3 (boss data); G1, G3, G4, G5 (the event machinery); V3, V4 (variable reading).
- **U** (8):
  - W3: `module unload` is a console command.
  - R8: the hourly bump needs an hour of C++ time; no lab knob exists and a scaled count would change the C++ (item 1).
  - IA1: Lightning Shield is predicted never cast (item 2): recorded, not judged.
  - BA1: the Windreaver's spawn emote has a short range and One stands out of the pull range: recorded.
  - BF6, BA8, BW8, BE7: the out-of-combat texts are a 33 % chance every 60 s while no one fights.
- **M without a card** (1): W1, a log read for the lab (6.1).

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Paladin, Alliance (4.1).
- **Survival:** `.god on` in each Setup: every ability still casts and lands its aura (the casts are what the cards judge), no
  damage kills One. No scaled health: the boss dies to One's real swings (2-3 min against 15791-16786 hp, inside duration "m").
- GM only for the setup and the reads: `.gm on/off`, `.god on/off`, `.go xyz`, `.event start/stop`, `.variable` (reads; the one
  set of the kill count to 49, 5.1), `.npc aiinfo`, `.die` on the guards and one leftover, `.npc delete` on the other leftovers,
  `.respawn`, `.additem` with a negative count (the loot back), `.unaura`, `.gps`. The pull, the fight, the kills and the loot
  are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac`) | For One (Alliance) | For a Horde lead |
|---|---|---|---|---|
| the rifts 179664-179667 | objects | none | seen | seen |
| the invaders 14455, 14458, 14460, 14462 | hostile | 91 (hostile to all) | hostile | hostile |
| the bosses 14454, 14457, 14461, 14464 | hostile | 91 | hostile | hostile |

Lead faction: **One** for all eight cards: neutral content (faction 91 attacks every player the same way) in contested zones; no
faction branch exists in the module or the rows, so no Horde card is planned.

## 5. Card plan (8 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| ei-fire-rift | `Fire` | One | i1 / i2 / w2 | i3 / w1 | Setup; Start; Fight; Kill; Threshold; Restore | R1-R4, R7, R9, I1, I3, I4, I6, I8, IF1, IF2, V1, V2, V5, G2, W2 | about 6 min |
| ei-air-rift | `Air` | One | i1 / i2 / w2 | i3 / w1 | the same | as fire with IA2 (IA1 recorded) | about 6 min |
| ei-earth-rift | `Earth` | One | i1 / i2 / w2 | i3 / w1 | the same | as fire with IE1, IE2 | about 6 min |
| ei-water-rift | `Water` | One | i1 / i2 / w2 | i3 / w1 | the same | as fire with IW1, IW2 | about 6 min |
| ei-charr | `Fire` | One | i1 / i2 / w2 | i3 / w1 | Setup; Spawn; Guards; Fight; Death; Loot; Restore | BF1-BF5, I4, G2, V2, V5, W2 | about 5 min |
| ei-windreaver | `Air` | One | i1 / i2 / w2 | i3 / w1 | the same | BA2-BA7 (BA1 recorded), I4, G2, V2, V5 | about 5 min |
| ei-avalanchion | `Earth` | One | i1 / i2 / w2 | i3 / w1 | the same | BE1-BE6, I4, G2, V2, V5 | about 5 min |
| ei-tempestria | `Water` | One | i1 / i2 / w2 | i3 / w1 | the same | BW1-BW7, I4, G2, V2, V5 | about 5 min |

One card per subject for both modes: no `-cpp` twin. Every clause expects the C++ value. **Why eight and not four:** a rift card
and a boss card start different events (68+n and 72+n), and the boss cards are green on both modes today (the bosses are rows),
while the rift cards are red on the rows worlds until R1; one card would hide a green boss behind a red rift for the whole life of
R1 (DECISIONS 2).

Expected:
- Rift cards: green on C++. **Red on rows today** from Start on: no invader comes (R2, D1); the checks R2-R4, R7, R9, I1, I3, I6,
  I8, the spell clauses and V1 carry a per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is
  green); Fight and Kill are "nelze posoudit" by their premise (an invader). R1 (the rift object) and G2 are green on both.
- Boss cards: green on C++ and on rows today. The guards' `.npc aiinfo` (W2) records the mode; nothing in a boss card depends on
  the module.
- No check reads a module defect of 8.2: those are recorded (IA1's mana, R3's largest distance), not expect-failed.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; the runs share nothing. **Within one
world:** a rift card and the boss card of the same element share the element's stage variable and must not run together
("not with ei-charr" in ei-fire-rift, and so on); cards of different elements share nothing and may run side by side. Each card is
"alone on its world" for its own global state only: `game_event` 68+n or 72+n and the element's saved variables. **No cut into
sub-cards:** each card is one subject and under 10 min.

### 5.1 Card spec

Build them with a generator `test-cases/Elemental-Invasions/ei_cards.py` that copies, as they stand, the bag scan `bag`
(`BAG_COUNT`, `trtcount`) of `test-cases/Gnomeregan/gn_cards.py`, the `.list auras` read `self_auras` / `ult_has` / `ult_not` of
`test-cases/Stratholme/st_cards.py`, the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first,
then `.gps`, then a plain wait), and the fight clock and cast windows of the newest world-boss generators (the Lord-Kazzak and
Nerubian-Overseer card specs).

Each card's `[card]`:
- `dungeon = "Elemental-Invasions"`, `family = "ei"`, `suites = ["Elemental-Invasions"]`, `covers =
  ["modules/mod-event-elemental-invasions/", "sql:world.game_event:68-75", "sql:world.game_event_gameobject:68-71",
  "sql:world.game_event_creature:72-75", "sql:world.creature_spells:144540-144640", "sql:world.creature_ai_events:<the boss's>"]`;
- `depends` = `core:modules/mod-event-elemental-invasions/`, the rows update `rows:<stamp of ei-rows>` (once R1 has its dated
  update), and `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2, recorded), the `expect_fail`s
  (R1 on i3 / w1, rift cards only), the state it holds alone ("game_event 68 and the variables 30008 / 30012; not with ei-charr")
  and the lead faction line (`Lead faction: One (neutral content: faction 91 is hostile to both factions)`);
- `trash`: the native hostiles within 40 yd of the spot from open check 6.7, or "none".

Quotes cite the row ids. English text. No task ids in code comments.

**A rift card** (ei-fire-rift; the others change the event, rift, invader, variables and spells):
1. **Setup.** `.gm on`, `.go xyz` to open ground about 30 yd from rift 399340 (the generator picks the first of eight points on
   a 30 yd ring with one floor and no native spawn within 40 yd, 6.7; air 58000, earth 399355, water 399365), `.god on`, wait 8 s.
   Premises: `.variable 30008` reads "Not found" or "value is 1", `.variable 30012` "Not found" or "value is 0" (else the world
   is dirty: cannot_judge, the Restore still runs). `.gm off`, then **2 s before any `seen` / `gone` check**; the rift 179666 is
   not seen (the event is off).
2. **Start** (mark `s` at `.event start 68`): the rift `seen` within 3 s (R1, G2); 3 or more 14460 creates within 0.3-3 s (R2,
   every create counted and each new one's distance to the rift recorded, more than 15 yd judged, R3); `.npc aiinfo` on the
   nearest (W2, I1). No `wait_for` on an invader: it never comes on a rows world today.
3. **Fight** (mark `p`): One walks to the nearest invader until it pulls (the 23 yd pull); the clock is stamped in the client at
   PLAYER_REGEN_DISABLED (the watcher frame armed first; a logged fallback that a forbid makes red); One does not swing for 40 s.
   Windows from `p`, each the C++ range plus one tick (1.35 s) for the rows after R1 and 0.5 s of slack: Fire Shield 11968 first at
   0-2.1 s, then two repeats 6-8 s apart (IF1); Blast Wave 23113 first at 1-6.8 s, a repeat 13-18 s after it (IF2); swings (I8).
   Air: Whirlwind 17207 first 0-2.3 s, repeat 9-12 s (IA2); 12550 recorded (IA1). Earth: Knockdown 11428 first 0-2.3 s, repeat
   11-15 s (IE1); Earth Shock 23114 first 3-6.8 s, repeats 9-13 s (IE2). Water: Chilled 20005 first 2-6.8 s, repeats 5-8 s
   (IW1); Frost Shock 19133 first 3-6.8 s, repeats 8-15 s (IW2). Only the first puller's casts are judged (its guid from its
   first `target ... -> player`), the others recorded. One's debuffs read by `UnitDebuff` and recorded.
4. **Kill** (mark `k1`): `.variable 30012` read (N), One faces and swings (`AttackTarget()`) until "14460 dies" (count "dies"
   lines); `.variable 30012` reads N + 1 (I3, V1). A `gps_probe` closes the step.
5. **Threshold** (mark `k2`): the Lua reads Kill's reply; only if it showed N + 1 it sends `.variable 30012 49` (on a rows world
   today it records "no count: skipped", so a rows world never holds a count it cannot clear); One kills a second invader
   ("dies"); a clock window of 72 s from the death: the creates of new 14460 are counted (one new slot per rift that ticks, none
   at the two corpses' slots: R4, R9); at the window's end `.variable 30008` reads 2 and `.variable 30012` reads 0 (R7, V2).
6. **Restore** (always): if the last kills read is not 0, `.variable 30008 1`, `.variable 30012 50` and wait up to 72 s for the
   tick (kills to 0, stage to 2; the event must still run and a rift be loaded); then `.variable 30008 1`; `.event stop 68`
   (mark `x`): the rift `gone` within 3 s (R1); the invaders not `gone` (I6); `.die` on one leftover and `.variable 30012`
   unchanged (I4); `.npc delete` on each other invader within 60 yd (targeted by name until none); last reads `.variable 30008`
   "value is 1" and `.variable 30012` "value is 0" (V5); `.unaura all` on One, `.god off`. A forbid on `forbid_err` from Setup;
   a `gps_probe` before the end mark.

**A boss card** (ei-charr; the others change the event, boss, guards, variable, texts, spells and item):
1. **Setup.** `.gm on`, `.go xyz` to open ground about 35 yd from the boss's spawn point (-7359.95 -1220.91 -267.63; the guards
   wander up to 10-15 yd, so 35 yd keeps One out of the 23 yd pull), `.god on`, wait 8 s; premise `.variable 30008` "Not found"
   or "value is 1"; `.gm off`, 2 s; 14461 not seen.
2. **Spawn** (mark `s` at `.event start 72`): 14461 `seen` within 3 s; the yell 9662 within 0-3 s (benilla, unverified); 3
   14460 seen (BF1, G2).
3. **Guards:** each guard targeted by name (a frame late, then re-read) and `.die`; three "dies" lines; `.npc aiinfo` on the first
   before (W2); `.variable 30012` unchanged (I4: event 68 is off). The guards are not the subject: the shortest legal way to a
   fight with the boss alone.
4. **Fight** (mark `p`): One walks to the boss (it walks its path: go to it, do not wait), faces it, `AttackTarget()`; the clock at
   PLAYER_REGEN_DISABLED as above; `{ melee = true }` held through the waits. Windows from `p` (the `cs` range, plus 1.35 s per
   tick, plus the longest cast time in the list): Flame Buffet 9574 first 8-13.4 s, repeats 8-12 s (BF2); Fireball Volley 15285
   first 6-11.4 s, repeat 15-20 s (BF3). The other bosses: BA2-BA5, BW2-BW5, BE2-BE4 by their `cs` rows. The fight goes on to the
   boss's death by One's swings.
5. **Death** (mark `d`): "Baron Charr dies"; the text 9661 within 0-2 s (benilla, unverified); `.variable 30008` reads 6 (BF4,
   V2).
6. **Loot:** One loots the corpse; the bag scan shows 83550 + 1 (BF5).
7. **Restore** (always): `.respawn` beside the corpse (the boss and the guards alive again: a new place only, so no `seen` is
   expected); `.event stop 72` (mark `x`): 14461 and the guards `gone` within 3 s; `.variable 30008 1` and the read "value is 1"
   (V5); `.additem 83550 -1` and every other looted item back; `.unaura all`, `.god off`.

Rules every card keeps:
- **Setup = the shortest legal way to the subject:** one hop, the premises, `.god on`; the event started by the card; the guards
  killed by `.die` only in a boss card; the kill count set to 49 only after a real kill counted.
- **The event starts in Setup and stops in Restore**, whatever the play ended in; a refused start is a failed premise, never a
  reason to skip the stop.
- **benilla is the client:** the boss texts, the emote and the `.variable` lines as the client shows them are assumptions until a
  first run records them; every quote of a text says "benilla, unverified" until then (7.1).
- **A chat forbid needs a chat line in its window:** every step with a forbid ends with a `gps_probe` before its last mark.
  Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce:** no invader comes on a rows world today, and its kill count never moves:
  every window is a clock window from the act's mark.
- **Under `.gm on` the server sends unspawned objects:** the `.gm off` comes before the start, then 2 s.
- **A respawn of a living creature is a new place only:** the boss card's `.respawn` acts on corpses; the guards' and the
  invaders' deaths are counted by "dies" lines.
- **A summoned invader's attack** shows as `target 14460 -> player` at its creation, not as `attack start`: the puller's guid
  comes from that line.
- **Face the boss before the swing**; the fight holds melee through every wait.
- **Played where a player can:** the pull by walking, the swings, the loot by the click.
- **Every window hangs on a mark set by the act and ends inside its step.**

## 6. Open checks (the lab, read-only)

6.1. The loader's line on each world: i1 / i2 / w2 "scripts registered from the module", i3 / w1 "disabled ... no script
     registered" (W1).
6.2. The characters DB `variables` rows 30008-30020 on each world (a SELECT): absent, or stage 1 and kills 0. Any other value is a
     dirty world before the first card.
6.3. `game_event_status` on each world: none of 13, 68-75 running; `game_event.disabled` of 13 is 1 on each world DB.
6.4. `creature_respawn` rows for the boss guids 58300, 58000, 58100, 1184054 and the guard guids (a killed boss left dead).
6.5. The world DB's mana cost of 12550, 17207, 23113, 11968, 11428, 23114, 20005 and 19133, and the mana of 14455, 14460, 14462,
     14458: which invader spells a 0-mana invader can never cast (item 2).
6.6. `broadcast_text` 9658-9679: the type of each text (say, yell, emote) and its language.
6.7. The native hostile spawns within 40 yd of each card spot (the eight spots the generator picks): the `creature` rows.
6.8. The grid unload setting and delay on w1 / w2 (how long the leftover invaders of other rifts live after a card).

## 7. Notes for the first runs, lab questions

7.1. Record the texts as the client shows them: 9662, 9669, 9666, 9658, 9661, 9668, 9664, 9660, and the `.variable` lines.
7.2. Record how many rifts stand in the loaded grids around each spot (the creates per tick depend on it): the rifts of one zone
     lie within a few hundred yards of each other.
7.3. Record the largest spawn distance from the rift (item 4) and the facing.
7.4. A `.gps` at the four card rifts: the zone id must be 490, 1377, 16, 618 (R6).
7.5. Record whether a 14455 ever casts 12550 or 17207 (items 2 and open check 6.5).
7.6. Record the bosses' path near the spawn: how far the boss walks in the first 10 s (the card goes to it).
7.7. Record whether `.god on` keeps the auras of the abilities (the debuff reads).

## 8. Coverage check (Opus)

Independent inventory of the module (8 names, 2 structs, 374 lines of C++, the loader, the README and the conf) against the world
rows on fork/1181dev a40cc4acb and the core's game event, hardcoded event, saved variable and creature AI code.

### 8.1 Every row to its card

Read by a card: R1, R2, R3, R4, R7, R9, I1, I3, I6, I8, V1 (the four rift cards); IF1, IF2 (ei-fire-rift); IA2 (ei-air-rift);
IE1, IE2 (ei-earth-rift); IW1, IW2 (ei-water-rift); BF1-BF5 (ei-charr); BA2-BA7 (ei-windreaver); BE1-BE6 (ei-avalanchion);
BW1-BW7 (ei-tempestria); W2, I4, G2, V2, V5 (every card).

No card: M: W1 (log read, 6.1); E: W4, R5, R6, R10, R11, R12, R13, I2, I5, I7, I9, I10, BX1, BX2, BX3, G1, G3, G4, G5, V3, V4;
U: W3, R8, IA1 (recorded), BA1 (recorded), BF6, BA8, BW8, BE7.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/ei-module`), and none changes what a card judges; each is a
gameplay note or a clean-up that needs a decision before any change (the C++ is the reference until proven wrong). No timer holds
a creature or player pointer: the rift keeps `ObjectGuid` slots and finds them through the map (`ei:126`); R1 copies that with
`unique_limit` counts, which hold nothing.

1. **Medium.** `ei:95-96`, `ei:113-119`: the hourly bump lives in each rift's own AI, and every loaded rift reads the shared stage.
   The rifts of one zone are made together at the event's start, so their hours run out in the same 70 s window: with N loaded
   rifts the stage climbs N steps in one tick (four loaded rifts take it from 1 to 5), whatever the kills. Fix: one shared bump
   time (a saved variable, the core's `VAR_INVAS_TIMER` style) and bump only when an hour has passed since it.
2. **Low.** `ei:240-250`: Lightning Shield 12550 costs 5 mana and the Whirling Invader has none (`ct`): the cast fails on power
   every 10-12 s and never lands (open check 6.5 for Whirlwind and the others). Fix: a triggered cast (`CF_TRIGGERED`) or mana on
   the template.
3. **Trivial.** `ei:219-229`: Fire Shield 11968 is an instant 1-damage pulse with no aura, so `CF_AURA_NOT_PRESENT` never blocks
   it; the "shield" is a pulse every 6-8 s. Fix: a comment, or the aura spell the name suggests.
4. **Low.** `ei:71-78`: `GetWalkRandomPosition` moves the x / y / z it is given (`Map`), so each failed try walks on from the last
   point instead of from the rift; after a few tries the point can lie well beyond 65 yd, and the home is set there. Fix: reset
   the point to the rift before each try.
5. **Trivial.** `ei:27-43`: `InvasionDataStruct.boss` is never read: dead data. The module never brings a boss (the core's event
   13 does, and it is disabled).
6. **Trivial.** `ei:95-96`, `ei:113`: the hour timer stops counting once it is not larger than a frame's diff, and the test is
   "smaller than this tick's diff": a remainder equal to or larger than the tick frame's diff never fires, so the hourly bump can
   be skipped for good. Fix: an "expired" flag set when the timer reaches the diff.
7. **Doc.** `ei:81`, `ei:126`: a corpse is still found by the map, so a killed invader's slot is refilled only after its 5 min
   corpse delay and the next tick (up to about 6 min), not at the next tick.
8. **Low.** `ei:113`, `ei:121-122`: at stage 6 (the boss died, written by the boss's death rows) a still running rift event keeps
   six invaders per rift, and only the core's disabled event 13 would stop it: a GM-started invasion whose boss is killed runs at
   its maximum until a GM stops it. Fix: spawn nothing at stage 6 and above, or a decision on event 13 (DECISIONS 1, 9).
9. **Doc.** `ei:203-210`: any death counts, with no killer check: a GM `.die`, an `.aoedamage`, a death to another creature.
   Fix: none needed; the cards rely on it only for I4 (with the event off).

Core notes (not counted): (1) a restart ends a running hardcoded event silently while the variables stay (G4); (2) event 13 is
disabled on the line, so the boss stages, the end and the reset never run (G3).

- **R1 (high): there is no rows twin.** On a rows world the rifts stand inert, no invader comes, nothing counts and the stage never
  moves (D1-D4). A rows wip package `ei-rows` must write, with ids **5502601-5502699** (checked: no hit in `sql/`, `modules/` or
  `src/` on fork/1181dev but a float substring and a run id; no other `test-cases/*/SHEET.md` on fork/tc/cards-new-way claims it;
  no package under trt `Claude outputs/d6-wip/` uses it; at most 16777215; the tables' id spaces are separate, so one number may
  serve several tables):
  1. **Four trigger templates** `creature_template` 5502601-5502604 (fire, air, earth, water): an invisible model, not selectable,
     passive, faction 35, `ai_name` 'EventAI', and the element's invader `script_name` (the C++ world gate, 1.10).
  2. **55 trigger spawns** `creature` guids 5502601-5502655 at the 55 rift points (`go`), each in `game_event_creature` of its
     rift's event (68-71), so they come and go with the rifts.
  3. **The tick** (per trigger template, `creature_ai_events` 5502601-5502604): an out-of-combat timer, first 0.5 s, then every
     70 s, running `creature_ai_scripts` 5502601-5502604:
     - the bump: under `conditions` 5502601-5502604 (`CONDITION_SAVED_VARIABLE` kills >= 50 and stage < 5, with
       `CONDITION_ACTIVE_GAME_EVENT` of the element's event), SET_SERVER_VARIABLE 54 kills set 0 and stage add 1, saved;
     - the refill: six TEMP_SUMMON_CREATURE 10 steps of the element's invader, step k (1-6) under a condition "stage >= k - 2"
       (steps 1-3 always), `unique_limit` k and `unique_distance` 70 yd around the trigger, despawn type timed or dead, 2 h, and a
       generic script (`generic_scripts` 5502601-5502604) on the summon: random movement, 30 yd.
  4. **The hourly bump** (`creature_ai_events` 5502605-5502608): an out-of-combat timer, first and repeat 3600 s, stage add 1
     and kills set 0 under "stage < 5": one per trigger, as the C++ is one per rift (D7, DECISIONS 4).
  5. **The invaders** 14460, 14455, 14462, 14458: `ai_name` 'EventAI' (inert on a C++ world, 1.10) and `creature_ai_events`
     5502611-5502630: the distance-gated casts as range events (Blast Wave within 10 yd, Whirlwind within 8, Knockdown within 5,
     Chilled within 5) with the C++ repeats; the others as in-combat timers with the C++ first and repeat ranges (Fire Shield 0.1-0.2
     / 6-8, Lightning Shield 0.1-0.2 / 10-12, Earth Shock 3-5 / 9-13, Frost Shock 3-5 / 8-15); the self casts on self, the others
     on the victim; a death event (`creature_ai_scripts` 5502631-5502634) that adds 1 to the element's kills, saved, under
     `conditions` 5502611-5502614 (`CONDITION_ACTIVE_GAME_EVENT` 68-71).
  6. Wip checks: that `unique_limit` counts only living invaders, or corpses too (D6); that a summon's corpse lies 5 min as the
     C++'s `SetCorpseDelay` (else a step in the summon's generic script); that a range event's first cast may come at once (the
     C++ waits 0.1-5 s: D8) and, if not, an in-combat timer under a victim-distance condition; that 12550 fails on mana the same
     way (D13); on i1, that no extra invader comes and a trigger's `.npc aiinfo` shows the C++ AI with no victim (the gate).
  - Not copied: the walkable random point by the navmesh (D5): R1 summons at six fixed offsets per trigger, 15-65 yd out on the
    floor the generator reads. **The exact core request:** a TEMP_SUMMON_CREATURE flag "random walkable point": the summon goes to
    `Map::GetWalkRandomPosition` around the source between a minimum (`x`) and a maximum (`y`) distance, with the home and a random
    facing there (the module's `ei:71-86`). No game event hook is needed: the trigger creatures carry the rifts' behaviour, so no
    gameobject AI from rows is asked for.
  - **What rows cannot express here:** only the navmesh point (D5) and, if the wip check fails, the corpse holding its slot (D6).
    The kill count, the stage, the slot count by stage, the hourly bump and the spells are all rows.
- **R2 (low, not the module's): the bosses respawn after 999999999 s** (`cre`): one kill leaves the next start of the boss event a
  corpse, and the only thing that clears it, the core's `ResetThings` (`HE:146-162`), never runs while event 13 is disabled. The
  cards' Restore uses `.respawn`; a world fix is a normal respawn time or an enabled event 13 (DECISIONS 8).
- Post-check: on a rows world a started invasion shows 3 invaders per loaded rift, the kill count moves with each kill, the stage
  rises at 50; the rift cards turn green with the same windows and their R1 `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | R2 on no invader (rows today); R3 on a spawn within 15 yd; R4 / R9 on a create at a corpse's slot or none at the stage-2 slot; R7 on a stage not 2 or kills not 0; I3 on a count that does not move by 1; I4 on a count that moves; I6 on invaders that leave with the stop; each spell on no cast or a cast outside its window; BF4 and the others on a stage not 6 |
| 2. GM-set vs played | (the character: 4.1) played: the walk, the pull, the swings, the kills, the loot; GM-set: the hops, god mode, the event start and stop, the count set to 49 (after a real counted kill), the guards' `.die`, the Restore's reads, `.respawn`, `.npc delete` |
| 3. places a player cannot reach | none: the rifts and the bosses stand on open ground in their zones |
| 4. which world | in-card: `.npc aiinfo` on an invader or guard (W2, recorded) |
| 5. shortcut kills | the boss cards' guards (`.die`, not the subject); the rift card's 49 kills (one `.variable` set after a real counted kill, DECISIONS 3); the boss dies to real swings |
| 6. anchored windows | `s`, `p`, `k1`, `k2`, `d`, `x`, each set by the act and inside its step; clock windows only (no `wait_for`) |
| 7. scaled | none: the real C++ constants and the real rows timers; the threshold is reached by a set count, not a scaled one (no lab overlay, no knob) |
| 8. what the card does not see | the E and U rows (section 3); the hourly bump; the navmesh point's spread; items 1-9 |
| 9. console errors | `forbid_err` from Setup; none expected ("Script not found" on a rows world is the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-event-elemental-invasions/`, `rows:<stamp of ei-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, the premises, `.god on`, the event start; the guards' `.die` in boss cards only; no clear of native mobs (the spot is picked clear, 6.7) |
| 12. the lead's faction | One: neutral content, faction 91 hostile to both (4.1) |

## DECISIONS (for the reviewer; the default first)

1. Event 13 (the core's master of the cycle).
   - Default: leave it disabled (the line's own update, `ge13`); the cards start 68-75 by hand and the boss never comes by itself
     (D10).
   - Alternative: enable it: the core runs the whole cycle (start, boss at stage 5, the end, the reset, the next one 2-4 days later);
     it then needs its own card with a world clock, and every world runs invasions on its own.
2. Eight cards or four.
   - Default: eight (a rift card and a boss card per element): the boss cards are green on both modes today, the rift cards red on
     rows until R1.
   - Alternative: four element cards (rift, then boss), each about 11 min.
3. The kill threshold.
   - Default: one real counted kill, then `.variable <kills> 49` and one more real kill (a GM premise, as a FALLBACK): no scale,
     no knob.
   - Alternative: 50 real kills per element (about 30 min per card, the real refill pace).
4. The hourly bump per rift (R8, item 1, D7).
   - Default: a note; R1 copies it (one hourly timer per trigger).
   - Alternative: fix the module (one shared bump time) and R1 one shared timer.
5. What a Restore leaves (V5).
   - Default: accept the `variables` rows stage 1 and kills 0, which the module reads exactly as the absent rows.
   - Alternative: 230 deletes the rows with a world restart (the values are cached in memory, a DB delete alone is not seen).
6. Lightning Shield (item 2, D13).
   - Default: record it; R1 copies the cast with the same mana check.
   - Alternative: fix it (a triggered cast or mana) in the module and in R1.
7. The rift twin in R1.
   - Default: trigger creatures per rift with the `script_name` gate, six fixed offsets per trigger (D5 open).
   - Alternative: the core request "random walkable point" for TEMP_SUMMON_CREATURE first, then R1 with it.
8. The bosses' respawn (R2, BX1).
   - Default: a note; the cards' Restore uses `.respawn`.
   - Alternative: a world update to a normal respawn time (not the module's).
9. A rift running at stage 6 (item 8).
   - Default: a note; no card runs a rift and a boss of one element together.
   - Alternative: fix the module (no spawn at stage 6 and above) and R1 the same (a condition on the refill).
10. The out-of-combat texts and the Windreaver's emote (BF6, BA8, BW8, BE7, BA1).
    - Default: U, recorded when they happen.
    - Alternative: a card that waits out of combat near each boss until a text comes (minutes of a 33 % chance).

## Counts

77 mechanic rows: M 48, E 21, U 8. 47 of the 48 M are read by a card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (48) | W1, W2, R1, R2, R3, R4, R7, R9, I1, I3, I4, I6, I8, IF1, IF2, IA2, IE1, IE2, IW1, IW2, BF1, BF2, BF3, BF4, BF5, BA2, BA3, BA4, BA5, BA6, BA7, BW1, BW2, BW3, BW4, BW5, BW6, BW7, BE1, BE2, BE3, BE4, BE5, BE6, G2, V1, V2, V5 |
| E (21) | W4, R5, R6, R10, R11, R12, R13, I2, I5, I7, I9, I10, BX1, BX2, BX3, G1, G3, G4, G5, V3, V4 |
| U (8) | W3, R8, IA1, BA1, BF6, BA8, BW8, BE7 |

D: 14:

| Class | Count | D |
|---|---|---|
| open | 2 | D5, D6 |
| module wrong | 0 | |
| rows wrong | 4 | D1, D2, D3, D4 |
| accepted | 1 | D8 |
| equal on both | 7 | D7, D9, D10, D11, D12, D13, D14 |

Module defects: 9 items: medium 1 (item 1), low 3 (items 2, 4, 8), trivial 3 (items 3, 5, 6), doc 2 (items 7, 9); plus two core
notes (not counted). No dangling-pointer risk (GUID slots). Rows defects: 2 (R1 high, R2 low and not the module's). Rows wip:
**needed** (R1, one package `ei-rows`, ids 5502601-5502699, no quest scripts; core request: a random walkable point for
TEMP_SUMMON_CREATURE).

Old cards: none of the module's (section 2).

Open checks: 8 (6.1-6.8).

New cards: 8, all led by One (neutral content):

| Folder | Cards |
|---|---|
| `Fire` | ei-fire-rift, ei-charr |
| `Air` | ei-air-rift, ei-windreaver |
| `Earth` | ei-earth-rift, ei-avalanchion |
| `Water` | ei-water-rift, ei-tempestria |
