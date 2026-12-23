# Fireworks Show (the capital cities and Booty Bay, maps 0 and 1): the audit sheet

Opus 5.5 (the coverage check of the event module). Same structure as `test-cases/Scourge-Invasion/SHEET.md` and
`test-cases/Elemental-Invasions/SHEET.md` (the newest event sheets with `game_event` rows, and their REVIEW-cards.md), with the
style of `Bloody-Coins`, `Nerubian-Overseer`, `Snowball`, `Lord-Kazzak`, `Moonglade` and `Silithus`. the owner’s rule: an event is
done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that differ
from the C++ are a rows defect unless the C++ is proven wrong). This is an EVENT (board decision), not a world boss module.
Row ids (S1, T2, F4 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.9.

It covers the whole module `modules/mod-event-fireworks-show`: **one registered name**, `go_cheer_speaker`, on one struct
`go_cheer_speakerAI` (a `GameObjectAI`, `efs:627-771`), bound to the gameobject template 180749 "Cheer Speaker". No dead struct.
The module casts no spell, reads or writes no saved variable, touches no creature, item, vendor, gossip or quest. Its whole
behaviour: while `game_event` 6 "Fireworks" is active and the server's local clock is in minutes 0-9 of an hour, each of the 25
speakers summons one random firework (any of 23 gameobject entries 180703-180741) every 1-2 s at a random point of its city's
position list and deletes it at once; at hh:10:00 it plays one of four cheer sounds and stops; at 00:10:30 it fires ten at once
(the "New Year" bang, big entries only).

**The module never starts or stops the show.** Event 6 is hardcoded (`ge6`): the core's `FireworksShow` (`HE:464-518`) starts it
at a pass in minutes 0-9 of a night hour (0-6 or 18-23 local) while one of the parent events 34 New Year's Eve, 38 Chinese New
Year, 41 July 4th or 42 Peon Day runs, stops it at the first pass after minute 9, and stops it at once when no parent runs. Event
6's spawns are the 25 speakers (`geg6`); the AI lives only while they stand. No struct holds a creature or player pointer (an
`EventMap` and two bools): no dangling-pointer risk.

**Count:** 40 mechanic rows: M 19, E 14, U 7. **Cards: 2** new (`fx-` prefix, free in `test-cases/`, `MAP.tsv`, `INDEX.md` and the
flat cards; `fw-` is Felwood's): fx-show (Alliance cities, Booty Bay and the clock, **One**) and fx-horde (the Horde cities, **Orko**).
No old card covers the module. **Rows today** (fork/1181dev, the base world and every dated update): the speaker template carries
`script_name` 'go_cheer_speaker' and nothing else; no `gameobject_spawn_state`, `gameobject_use_generic_script`, generic script or
condition row names 180749, a speaker guid or a firework entry. On a rows world the speakers appear with event 6 and **do nothing:
no firework, no cheer** (D1). **A rows wip package is needed** (R1, section 8.2; free ids **5502801-5502899**; no quest scripts,
the module has no quest; two core requests C1, C2). **D: 13** (rows wrong 2, open 4, accepted 1, equal on both 6). **Module
defects: 8 items** (medium 1, low 4, open 1, doc 2), plus 3 core notes. **Rows defects: 2** (R1 high: no rows twin; R2 low: event
41's date, not the module's).

**Reopened 2026-11-23 (section 9):** the core's Toasting Goblets scheduler (event 39: 386 goblets in the festival cities, minutes
10-20 of every night hour under New Year 34 or Lunar New Year 38) moves into this module with a rows twin (R3) and three new
cards (`fx-goblets`, `fx-goblet-take`, `fx-goblets-off`). It adds 20 mechanic rows (M 9, E 7, U 4), D14-D21, module items 9-12,
core note 4 (the `FireworksShow::Disable` coupling is dead in play) and the core hook shared with the Westfall and Darkmoon Faire
moves. R3 changes two clauses of fx-show and fx-horde (G6 and the Setup's event-39 premise). The counts above are the first
check's; the totals are in Counts.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-event-fireworks-show/` on fork/1181dev (ae3f6ab08 at the read; the module's last commit **bfc12d0a1**,
  docs), read by `git show`. This worktree is tc/fx-sheet off fork tc/cards-new-way 951ae3f60.
  - `efs` = `src/event_fireworks_show.cpp` (773):
    - `efs:25-50` the 23 firework entries: red 180703 / 180704 / 180707 BIG / 180708 BIG; blue 180720 / 180721 / 180722 BIG /
      180723 BIG; green 180724 / 180725 "2 BIG" / 180726 "1 BIG" / 180727; white 180728 / 180729 BIG / 180730 / 180731 BIG; yellow
      180736 / 180737 BIG / 180738 / 180739 BIG; purple 180740 / 180741 BIG / 180733 BIG (no small "type 1" purple).
    - `efs:52-61` `SOUND_CHEER_1-4` 8574 / 8573 / 8572 / 8571, `EVENT_CHEER` 1, `EVENT_FIRE` 2, `GAME_EVENT_FIREWORKS` 6.
    - `efs:63-75` zones: 33 Stranglethorn, 1637 Orgrimmar, 14 Durotar, 1497 Undercity, 85 Tirisfal, 141 Teldrassil, 1638 Thunder
      Bluff, 1 Dun Morogh, 1537 Ironforge, 1519 Stormwind. Not Darnassus 1657, Mulgore 215 or Elwynn 12.
    - `efs:77-568` seven position lists (x, y, z, o): Booty Bay 25 (`:77-104`), Stormwind 117 (`:106-225`, lines 135-136 the same
      point twice), Orgrimmar 93 (`:227-322`), Ironforge 57 (`:324-383`), Thunder Bluff 58 (`:385-445`), Undercity 56
      (`:447-505`, z 103-136, above the ruins), Darnassus 59 (`:507-568`, over Rut'theran, x 8488-8698, one point twice).
    - `efs:570-582` the map zone to list: Durotar and Orgrimmar share Orgrimmar's, Dun Morogh and Ironforge Ironforge's, Tirisfal and
      Undercity Undercity's, Teldrassil Darnassus's, Stranglethorn Booty Bay's.
    - `efs:584-609` `fireworkIds` (all 23); `efs:611-625` `fireworkBigIds` (the 12 BIG).
    - `efs:627-757` `go_cheer_speakerAI`: `m_events`, `m_started` false, `m_big` false; `CheerPicker` `urand(0,3)`.
      - `efs:659-666` each `UpdateAI`: `m_events.Update(diff)`, then `localtime(time(nullptr))`.
      - `efs:668-674` **opening**: `tm_min == 0 && tm_sec == 0 && !m_started && IsActiveEvent(6)`: CHEER at 1 s, FIRE at 1 s,
        `m_started` true.
      - `efs:676-681` **"event is active"**: minute 0-9, second 1-59, `!m_started`, event 6: FIRE at 1 s (no cheer), `m_started`.
      - `efs:683-689` **stop**: `tm_min == 10 && tm_sec == 0 && m_started`: `m_started` false, CHEER at 1 s, `CancelEvent(FIRE)`.
        No event check.
      - `efs:691-707` **bang**: `tm_hour == 0 && tm_min == 10 && tm_sec == 30 && IsActiveEvent(6) && !m_big`: `m_big` true, CHEER
        at 1 s and ten FIRE at 1 s. No check of event 34.
      - `efs:711-715` CHEER: `me->PlayDistanceSound(CheerPicker())`.
      - `efs:716-747` FIRE: `pos.find(me->GetZoneId())`; if found, a random point of the list, `rndrot`, `rndrot2` =
        `frand(-1, 1)` each; `SummonGameObject(m_big ? big pick : any pick, x, y, z, o, 0, 0, rndrot, rndrot2, 1)`, then
        `SetRespawnTime(0)` and `Delete()` at once; if `m_started`, FIRE again in 1-2 s (`efs:744`). No zone: nothing, and the
        reschedule still runs.
    - `efs:759-771` `GetAI_go_cheer_speaker`, `AddSC_event_fireworks`: the one name, `GOGetAI`.
  - `ldr` = `src/mod_event_fireworks_show_loader.cpp` (22): `mod-event-fireworks-show.Enable` (default true); off logs "disabled
    by ... -- no script registered", on logs "Fireworks Show's scripts registered from the module".
  - `cnf` = `conf/mod-event-fireworks-show.conf.dist`: `Enable = 1`. `rdm` = README.md: split out of the core's
    `src/scripts/events/event_fireworks_show.cpp`; unloaded, the name finds no script.
- **Core** on fork/1181dev:
  - `HE` = `src/game/HardcodedEvents.cpp`: `FireworksShow::Update` `:464-485` (a parent 34 / 38 / 41 / 42 active: 6 active and
    not `IsHourBeginning()` stops it, 6 not active and `IsHourBeginning()` starts it; no parent: 6 active stops it), `Enable` empty,
    `Disable` `:487-500` (stops 6; with 34 or 38 active, `IsHourBeginning(20)` and 39 off: starts 39), `IsHourBeginning(min = 10)`
    `:506-518` (false for hours 7-17, else `tm_min < min`), ToastingGoblets `:520-570` (event 39), `LoadHardcodedEvents`
    `:1543-1555`. `HEh` = `HardcodedEvents.h:170-197` (EVENT_FIREWORKS 6, NEW_YEAR 34, LUNAR_NEW_YEAR 38, TOASTING_GOBLETS 39,
    JULY_4TH 41, SEPTEMBER_30TH 42, FIREWORKS_DURATION 10).
  - `GE` = `src/game/GameEventMgr.cpp`: `CheckOneGameEvent` `:40-45`, `NextCheck` `:47-71`, `StartEvent` `:73-106` (overwrite: start
    = now), `StopEvent` `:108-130` (overwrite: start = now - length), `LoadFromDB` `:186-260` (`leapDays` `:245-256`),
    `Initialize` `:586-610` (reads and empties `game_event_status`), `Update` `:622-683` (hardcoded first, then the windows of the
    others; returns `(delay + 1) * 1000`), `UnApplyEvent` `:685-700`, `ApplyNewEvent` `:702-725`, `GameEventSpawn` `:728-790`.
    `GEh` = `GameEventMgr.h` (`max_ge_check_delay` 86400, `uint8 leapDays`, `IsActiveEvent` `:120`).
  - `Cmd` = `src/game/Commands/Commands.cpp`: `.event info` `:12973-13010`, `.event start` `:13012-13056` (refuses "already
    active" and disabled; `StartEvent(id, true)`), `.event stop` `:13058-13095` (refuses not active; `StopEvent(id, true)`).
  - `Obj` = `src/game/Objects/Object.cpp`: `SummonGameObject` `:2274-2310` (state ready, not spawned by default, `map->Add`),
    `PlayDistanceSound` `:2556-2566` (SMSG_PLAY_OBJECT_SOUND to the set). `Map` = `src/game/Maps/Map.cpp:779-814` (`Add` sends
    the create at once). `GO` = `src/game/Objects/GameObject.cpp`: `:505-522` (a summon's despawn timer), `Delete` `:968-983`,
    `LoadFromDB` spawn states and their scripts `:1095-1122`, `SpawnInMaps` `:2528-2566` (an event spawn goes through
    `LoadFromDB`).
  - `SM` = `src/game/ScriptMgr.h` (the script commands: PLAY_SOUND 16 `:153`, START_SCRIPT 39 `:234`, SUMMON_OBJECT 76 `:380`,
    DESPAWN_GAMEOBJECT 81 `:400`, GO_TIMER 105 `:484`, SET_OBJECT_DATA 114, PICK_FREE_BIT 134, `SF_GENERAL_UNIFORM_PICK` 0x400
    `:1457`, `ePlaySoundFlags` `:1267`, `eScriptPosition` `:924`). `SC` = `src/game/Maps/ScriptCommands.cpp` (SUMMON_OBJECT
    `:3660-3690`: rotation 0, x/y/z 0 = the source's; GO_TIMER `:4380-4393`). `Cnd` = `src/game/Conditions.h` / `.cpp`
    (OR -2, AND -1, ACTIVE_GAME_EVENT 12, LOCAL_TIME 53 `Conditions.cpp:775-791` minutes only, SCRIPT_LOADED 62 `:1089-1096`,
    OBJECT_DATA 71). `OM` = `src/game/ObjectMgr.cpp` (`gameobject_spawn_state` `:6178`, `gameobject_use_generic_script` `:6237`).
    `W` = `src/game/World.cpp:2464, 2820-2825` (the event timer).
- **Rows** = `sql/base/tw_world_*.sql` and `sql/database_updates/world/*.sql` on fork/1181dev, read as files:
  - `ge6` = `game_event` 6 ('2017-01-01 11:00', '2026-12-30 12:00', occurence 525600, length 10, 'Fireworks', hardcoded 1, disabled
    0): hardcoded, so its window is never read (`GE:645`).
  - `geP` = the parents: 34 New Year's Eve (2020-12-31 14:00, 1445 min, 138 creatures, 693 objects, 2 quests), 38 Chinese New Year
    (2020-02-08 14:00, 1445 min, 136 creatures, 693 objects), 41 "July 4th Fireworks Spectacular (US Only)" (**2020-06-04** 07:00,
    1440 min, 5 creatures), 42 "September 30th Peon Day (EU Only)" (2020-09-30 07:00, 1440 min, 5 creatures); 39 "Post Firework
    Toasting Goblets" (hardcoded, occurence 60, length 10, 386 objects).
  - `gt` = `gameobject_template` 180749 'Cheer Speaker' (type 1 button, display 3972, faction 0, flags 0, size 1, data2 196608,
    data5 1, script 'go_cheer_speaker'); the 23 firework templates (type 1, size 1 small / 2 BIG, displays 6509-6524, no script),
    in the base and again in `upd` = `20260508192404_world.sql:~8500-8536`.
  - `geg6` = `game_event_gameobject` 6: the 25 speaker guids (listed twice in the base). No `game_event_creature` or
    `game_event_quest` for 6. `gos` = the 25 `gameobject` rows of 180749 (spawn time 120, animprogress 255, state 1):
    - Stormwind (map 0): 363838 (-8862.08 653.90 96.20), 363878 (-8862.22 583.10 93.55), 363921 (-9044.08 412.51 120.38, 130 yd from
      the nearest list point: its zone may be Elwynn), 363949 (-8983.39 552.92 93.85).
    - Undercity ruins (map 0): 364159 (1831.20 270.56 59.91), 364174 (1897.28 225.29 55.47), 364179 (1932.85 256.64 46.38), 364221
      (1786.15 208.05 59.81).
    - Rut'theran (map 1): 365319 (8698.93 1020.25 7.41), 365320 (8648.09 860.59 22.30), 365321 (8734.99 942.00 19.67).
    - Ironforge (map 0): 368426 (-5058.33 -817.10 495.52), 368546 (-5168.60 -874.18 507.10), 368551 (-5135.46 -841.86 507.61),
      368661 (-5079.02 -738.84 473.54).
    - Thunder Bluff (map 1): 370458 (-1096.49 104.14 141.72), 370473 (-1085.63 -43.57 141.44), 134-208 yd from their list (the zone
      may be Mulgore).
    - Orgrimmar (map 1): 372755 (1503.49 -4409.13 21.95), 372756 (1436.89 -4422.57 25.24), 372757 (1327.66 -4380.63 26.22), 372758
      (1266.91 -4402.42 26.21).
    - Booty Bay (map 0): 374419 (-14306.8 508.34 8.64), 374597 (-14371.0 420.31 16.51), 374607 (-14420.4 519.20 5.00), 374676
      (-14465.2 457.38 15.16).
- **Lab tools** (trt `crates/trt/src/testrun/wire.rs`): `go+ <entry> state <n> at <x> <y> [guid]`, `go- <entry> [guid]`, `sound
  object <id> at <name> [guid]`; fading entities kept 2 s.

## 1. Inventory

### 1.1 Units, objects, texts

| What | Entry | Rows | Notes |
|---|---|---|---|
| Cheer Speaker | 180749 | `gt`, `gos` (25), `geg6` | the module's only subject; a button nobody uses |
| 23 fireworks | 180703-180741 | `gt` | summoned by the speaker, never spawned by rows |
| cheer sounds | 8571-8574 | (SoundEntries.dbc) | `PlayDistanceSound`, no text |
| event | 6 | `ge6` | hardcoded; the core starts and stops it |

No creature, no spell, no text, no gossip, no quest, no item, no saved variable.

### 1.2 The way in

The show is in the open: a player in a capital's streets (or Booty Bay, or Rut'theran) during minutes 0-9 of a night hour of a
holiday sees it. A card stands near a speaker (the speaker must be in an active grid to update) with the list's points in sight.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader's line at boot | `ldr` | none (module off) | the world log | E | D12 | open check 6.8 |
| W2 | the mode shows itself: fireworks come on C++, none on rows today | `efs:716-747` | none (R1) | the `go+` count, recorded | M | D1 | fx-show, fx-horde |

### 1.4 The speakers, "S"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| S1 | the 25 speakers spawn when 6 starts (loaded grids at once, others at grid load) | `GE:728-790`, `GO:2528-2566` | `geg6`, `gos` | `go+ 180749` within 3 s of `.event start 6` | M | equal | fx-show, fx-horde |
| S2 | the speakers leave when 6 stops | `GE:685-700` | `geg6` | `go- 180749` within 3 s of a stop | M | equal | fx-show, fx-horde |
| S3 | the template binds the AI by name | `efs:759-771` | `gt` script | the fireworks (W2) | E | D1 | |
| S4 | a new AI per spawn: `m_started`, `m_big` false each show | `efs:629-633` | R1: per-spawn script | | E | equal | |
| S5 | no use path: a click does nothing (no `OnUse`, no use script) | `efs` | `gt` (no use row) | | E | equal | |
| S6 | a speaker loaded later (grid load during the show) starts as a fresh AI | `GO:1095-1122` | R1: spawn state runs at every load | | E | equal | |
| S7 | each speaker's zone: Stormwind 363921 (Elwynn?) and Thunder Bluff 370458 / 370473 (Mulgore?) | `efs:570-582` | `gos` | not readable by a card (`.gps` gives One's zone) | U | D6 | open check 6.2 |

### 1.5 The clock, "T" (`efs:659-707`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| T1 | minutes 10-59: event 6 active but no firework | `efs:668-681` | none; R1 the minute gate | no firework `go+` for 30 s | M | D1, D2 | fx-show |
| T2 | minutes 0-9 (second 1-59), 6 active: first firework 1 s after, no cheer | `efs:676-681` | R1 | the first `go+` 0.5-3.5 s after the speaker; no `sound object` 0-5 s | M | D1 | fx-show, fx-horde |
| T3 | the opening at hh:00:00 exactly (cheer + fire): needs 6 active at second 0, but the core starts it at a pass at :01 or later | `efs:668-674`, `HE:464-485` | R1 copies | not reachable | U | D9 | (dead in practice, item 1) |
| T4 | the cadence: each speaker fires again in 1-2 s while started | `efs:744` | R1 | 8 or more `go+` in 30 s, every gap recorded | M | D7 | fx-show, fx-horde |
| T5 | the stop at hh:10:00: one cheer at 1 s, no firework after | `efs:683-689` | R1 | a `sound object 8571-8574` and then no `go+` while the speakers stand | M | D2, D10 | fx-show |
| T6 | the stop has no event check | `efs:683` | R1 copies | | E | equal | |
| T7 | the bang at 00:10:30 (ten BIG + cheer), only while 6 is still active | `efs:691-707` | R1 | a midnight show under a parent: never in a card | U | D8 | (item 2) |
| T8 | exact-second tests miss a second lost to a stall over 1 s | `efs:668-691` | R1 tests windows | | E | D2 | (item 5) |
| T9 | `localtime()` from map threads (a shared static buffer) | `efs:664` | `Cnd:775-791` the same call | | E | equal | (item 4) |

### 1.6 The fireworks, "F" (`efs:716-747`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| F1 | the entry: one of the 23, uniform | `efs:584-609` | R1 (C1) | every `go+` entry in the 23, the spread recorded | M | D3 | fx-show, fx-horde |
| F2 | the BIG pick (12) after the bang | `efs:611-625`, `:731` | R1 | not reachable (T7) | U | D8 | |
| F3 | the zone to list map and its aliases (Tirisfal to Undercity, Teldrassil to Darnassus, Stranglethorn to Booty Bay) | `efs:570-582` | R1 per speaker guid | each city's creates fall on its own list | M | D6 | fx-show (SW, IF, Rut'theran, BB), fx-horde (Org, TB, UC) |
| F4 | the point: x, y, z of one list point, uniform over the list | `efs:723-726` | R1 (C1) | every `go+` x, y within 0.5 yd of a point of that city's list | M | D3 | fx-show, fx-horde |
| F5 | the rotation: two random quaternion parts, not normalised | `efs:727-728` | `SC:3671` gives 0 | not on the wire | E | D5 | (item 7) |
| F6 | summoned then deleted at once (the create is sent at `Map::Add`) | `Obj:2274-2310`, `Map:779-814`, `GO:968-983` | R1: respawn time 1, `GO:505-522` | each `go+` has its `go-` within 4.5 s | M | D4 | fx-show, fx-horde |
| F7 | the 23 templates (type, size, display, no script) | `gt` | the same rows | | E | equal | |
| F8 | a speaker outside the map's zones fires nothing (the reschedule still runs) | `efs:721`, `:744` | R1 copies per guid | | U | D6 | open check 6.2 |

### 1.7 The cheer, "C"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| C1 | one of four sounds 8574 / 8573 / 8572 / 8571, uniform | `efs:635-650` | R1: START_SCRIPT with `SF_GENERAL_UNIFORM_PICK` | the sound id in the four | M | equal | fx-show |
| C2 | played to the set around the speaker (SMSG_PLAY_OBJECT_SOUND) | `Obj:2556-2566` | R1: PLAY_SOUND 16 flag 0x2 | `sound object <id> at Cheer Speaker` | M | equal | fx-show |
| C3 | the stop cheer (due about hh:10:01-:03) races the core's stop pass at hh:10:01 when the pass phase puts one there | `efs:683-689`, `HE:464-485` | the same race | the phase line and the cheer, recorded | M | D10 | fx-show (item 3) |

### 1.8 The events, "G"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| G1 | event 6 is hardcoded; its window is never read | `GE:645` | `ge6` | | E | equal | |
| G2 | the core starts 6 at a pass in minutes 0-9 of a night hour while a parent runs | `HE:464-485`, `:506-518` | `geP` | a parent cannot be left running (core note 2) | U | D11 | |
| G3 | with no parent, the next pass stops 6 | `HE:478-484` | the core, both modes | `go- 180749` within 125 s of the start | M | D11 | fx-show, fx-horde |
| G4 | under a parent, the first pass after minute 9 stops 6 | `HE:470-476` | | as G2 | U | D11 | |
| G5 | the parents' windows (34 Jan 1-2, 38 Feb 8-9, 41 Jun 5-6, 42 Oct 1-2 on the line, the leap days counted wrong) | `GE:245-256` | `geP` | `.event info 34/38/41/42` premises | E | equal | (core note 1) |
| G6 | `Disable` after a stop starts 39 only under 34 / 38 at minutes 0-19 of a night hour | `HE:487-500` | the core | `.event info 39` not active after each stop | M | equal | fx-show |
| G7 | `.event start 6` / `.event stop 6` replies; "already active" / "not active" refusals | `Cmd:13012-13095` | the core | the replies (benilla, unverified) | M | equal | fx-show, fx-horde |
| G8 | start writes and stop deletes the `game_event_status` row | `GE:685-725` | the core | | E | equal | |
| G9 | a restart empties `game_event_status`; a hardcoded event is not resumed | `GE:586-610` | the core | | E | equal | |
| G10 | the pass cadence (the event timer at the next boundary + 1 s) | `GE:622-683`, `W:2820-2825` | the core | each stop pass's time from the start, recorded | M | equal | fx-show, fx-horde (open check 6.1) |
| G11 | `.event stop 6` sticks (no window, no parent) | `GE:108-130`, `HE:464-485` | the core | `.event info 6` not active after the stop | M | equal | fx-show, fx-horde |

**The event in the lab** (the brief's questions):
- **Start and stop.** A card starts the show with `.event start 6` and ends it with `.event stop 6` (`Cmd:13012-13095`), read back
  with `.event info 6`. A world-wide command: the cards run **only on i1 (C++) and i3 (rows)**, the worlds trt owns; the attached
  Windows worlds w1 / w2 refuse it, and i2 is not run either (the header says so). No parent event is ever started: 34 / 38
  bring 1400 spawns and their `.event stop` does not stick (core note 2).
- **Already running.** `.event start 6` refuses ("already active"). The Setup reads `.event info 6` and `.event info 34`, `38`,
  `41`, `42`: any active is cannot_judge (the world's own holiday night or another card), and the Restore then leaves 6 alone.
- **Stopped mid-card.** Expected: with no parent, the core's next pass stops 6 within about 120 s of a start (G3). The cards use
  that stop as their server-clock anchor and start 6 again. When 6 stops, the speakers leave; the C++ AI and R1's timer loop die
  with them; a firework deleted or timed out leaves nothing.
- **By itself.** 6 never starts by itself without a parent; the parents' days on the line are Jan 1-2, Feb 8-9, Jun 5-6 and Oct 1-2
  (core note 1). A run on those days at a night hour meets the core's own shows: the premise catches it.
- **Nothing left running.** The Restore stops 6 if it is active and reads `.event info 6` and `39` not active; no saved variable,
  no creature, no corpse; `game_event_status` loses its row at the stop (`GE:685-700`).

### 1.9 Parity differences (D)

| D | What | C++ | Rows today | R1 | Class |
|---|---|---|---|---|---|
| D1 | the speakers do something | fireworks and cheers | inert (no row) | the timer loop | rows wrong (R1) |
| D2 | the clock's grain | exact seconds (`:00:00`, `:10:00`, `00:10:30`) | | LOCAL_TIME has minutes only (`Cnd:775-791`); exact with C2 | open (C2) |
| D3 | the entry and the point are independent picks | 23 x list | | a summon's entry is fixed in its row, so 23 x 465 rows; with C1 the entry is read from object data | rows wrong until C1 |
| D4 | the firework's life | deleted in its own tick (create and despawn sent together) | | respawn time 1: about 1 s (`GO:505-522`) | accepted (both `go+` then `go-`; lab question 7.2) |
| D5 | the rotation | random, unnormalised (`efs:727-728`) | | 0 (`SC:3671`): upright at the list's facing | open (item 7; DECISIONS 5) |
| D6 | the zone lookup | the speaker's zone at each fire | | the city list per speaker guid | open (6.2; equal when every speaker's zone is mapped) |
| D7 | the 1-2 s delay | uniform in ms | | a uniform pick over 16 timers 1000-2000 ms (67 ms apart) | equal within 67 ms |
| D8 | the bang | 00:10:30 with 6 active, once | | C2 window 00:10:30-00:10:59, object data 0 as the once flag | open (C2) |
| D9 | the opening cheer at :00:00 | dead in practice | | copied as written (C2); dead in practice too | equal on both |
| D10 | the stop cheer against the stop pass | races | | races the same | equal on both |
| D11 | the show's start and stop | the core | the core | the core | equal on both |
| D12 | the world proof | the loader's line | no line | no line | equal on both (W1) |
| D13 | cheer delivery | `PlayDistanceSound` | | PLAY_SOUND 16 flag 0x2 (`SC:1287`), the same call | equal on both |
| D14 | who drives event 39 (section 9) | the module's `WorldEvent` through the core hook, which marks 39 hardcoded in memory | the core today | R3: 39 an hourly window plus the gate on the goblets and the readers | equal on both by design |
| D15 | `.event info 39` and condition 113 alone | active only inside the goblets' real window | the core | 39 active in minutes 10-20 of **every hour all year**; the goblets and the 9 readers are gated, not the event | accepted (no card reads `.event 39` any more: G6 and the fx Setup premise change, 9.7) |
| D16 | the moment of the start and the stop | the first pass at or after hh:10:00 and hh:21:00 (passes every 2 min at second :01-:03) | the core | the window's boundary + 1-3 s (hh:10:01-:03, hh:21:01-:03) | accepted (within one pass) |
| D17 | a GM `.event start 39` | outside the window the next pass stops it; under R3's spawn states no goblet shows without a parent on either mode | the core | the hourly phase moves to the start's minute until a restart (`GE:92-97`) | accepted (GM only, TG17) |
| D18 | `.event disable 6` under a parent at minutes 0-19 of a night hour | `FireworksShow::Disable` starts 39 (`HE:499-503`); at minutes 0-9 the goblets' next pass stops it again | the core | the same call starts 39 with overwrite: the hourly phase moves to that minute until a restart | accepted (GM only, core note 4, TG16) |
| D19 | daylight saving | `localtime` | the core | the hourly period keeps its minutes; LOCAL_TIME reads the local hour | equal on both |
| D20 | the module unloaded at run time | the hook drops 39 and puts the row's flag back | the core | R3's window from the next pass | equal on both by design |
| D21 | R3's spawn states and re-pointed readers on a C++ world | they act (spawn states run on every world), but the gate is true whenever the module has started 39 | | | equal on both (inert in play; only D17 shows them) |

### 1.10 Other content (out of scope: world rows, not the module's)

- The parent events' own spawns: 34 (138 creatures, 693 objects, 2 quests), 38 (136 creatures, 693 objects), 41 and 42 (5
  creatures each): `game_event_creature` / `_gameobject` / `_quest` of 34, 38, 41, 42 in the base.
- (In scope since 2026-11-23: section 9.) Toasting Goblets, event 39 (386 objects, the core's `ToastingGoblets` `HE:520-570`): started by the core after a show under 34 /
  38, not by the module.
- Firework items (Red Fireworks Rocket 5740, Blue / Green / Red Streaks / Yellow Rose / "Red, White and Blue" / Red Firework
  9312-9318, Snake Burst 19026, the Schematics 18647-18649 and 19027, about 20 names in `tw_world_item_template.sql`), their spells
  (DBC) and vendors (`tw_world_npc_vendor.sql`): player items, not the module's.
- Lunar Festival rows (Moonglade, the elders): not the module's; the Moonglade sheet covers its zone.
- Gnomeregan's Emi Shortfuse casts a "Fireworks" spell 11542 (`test-cases/Gnomeregan/SHEET.md`): another script, no overlap.

### 1.11 Under the loaded module (what R1's rows do on a C++ world)

| Rows | On a C++ world | Why |
|---|---|---|
| the 25 `gameobject_spawn_state` rows with a script | the script runs at each speaker's load | spawn states run on every world |
| the first step of that script | fails: its condition is SCRIPT_LOADED 62 **reversed** on the speaker (`Cnd:1089-1096`); with the module loaded, `go_cheer_speaker` answers, so no timer is armed | the gate (8.2) |

Verdict: nothing doubles. The gate sits on the script's first step (source and target the speaker), not on the spawn-state row:
`LoadFromDB` tests a spawn-state condition with no target (`GO:1106`), and SCRIPT_LOADED needs one. A wip check on i1 proves it
(no extra firework rate, 7.6).

## 2. Existing cards (read)

| Card | Where | Touches | Verdict |
|---|---|---|---|
| none of the module's | `Claude outputs/karty/test/*.toml`, `test-cases/**` | grep for 180749, 180703-180741, "Firework", "Fireworks", "Cheer", "launcher", `go_cheer`, `.event start 6`: no hit on the module | |
| b298w (War Effort, Ironforge) | flat | "cheers" = Stonebrow's emote 4 | not this module, no overlap; retired 2026-11-22 (carried by we-collector-if) |
| gn-emi-escort | `test-cases/Gnomeregan/Emi-Shortfuse/` | spell 11542 "Fireworks" | not this module; no overlap (green cards of other folders untouched) |

## 3. Gap classes (every E and U line)

| Class | Rows | Why |
|---|---|---|
| unreachable by a card | T3, T7, F2, G2, G4 | a second-exact start the core never gives, a midnight show under a parent event, a parent that cannot be left running |
| not readable on the wire | S7, F8 (a speaker's zone), F5 (rotation) | open check 6.2; the tap prints no rotation |
| equal by reading | W1, S3, S4, S5, S6, T6, T8, T9, F7, G1, G5, G8, G9 | the same code or the same rows on both modes; no clause can fall on one only |

## 4. Party

One character per card, alone, no bot party: nothing is fought, nothing is looted. The cards hop by `.go xyz` (the subject is the
show, not the travel: a FALLBACK teleport per city, gaps layer 2) and judge with **`.gm off`**: with `.gm on` the server sends a GM
even an unspawned speaker, so every `go+` / `go- 180749` check waits 2 s after `.gm off` first.

### 4.1 Character and faction

| Card | Lead | Why |
|---|---|---|
| fx-show | **One** (level 60 Human Paladin) | Stormwind, Ironforge, Rut'theran: Alliance cities; Booty Bay: neutral (goblins), so One |
| fx-horde | **Orko** (the lab's Horde lead) | Orgrimmar, Thunder Bluff, the Undercity ruins: Horde cities; an Alliance One would be attacked by the guards |

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| fx-show | `Alliance` | One | i1 (not i2 / w2: world-wide command) | i3 (not w1) | Setup; Off-minute; Tour; Show; Stop; Restore | W2, S1, S2, T1, T2, T4, T5, F1, F3, F4, F6, C1, C2, C3, G3, G6, G7, G10, G11 | 12-15 min of play, a wait of up to 60 min for the clock |
| fx-horde | `Horde` | Orko | i1 | i3 | Setup; Tour; Restore | W2, S1, S2, T2, T4, F1, F3, F4, F6, G3, G7, G10, G11 | 8 min of play, a wait of up to 60 min |

One card per subject for both modes: no `-cpp` twin. Every clause expects the C++ value. **Why two and not one:** the lead faction
rule (Horde cities need a Horde lead); each card needs minutes 0-9 of its own hour, so one card could not tour seven cities and
judge the stop in one window anyway.

Expected:
- Green on i1. **Red on i3 today** from the first city on: no firework comes (D1). T1 is green on i3 (nothing fires, as on C++); T2, T4, T5, F1, F3, F4, F6, C1, C2, C3 carry a per-world `expect_fail` on i3 naming R1 (lifted when R1 is applied and
  its run is green). S1, S2, G3, G6, G7, G10, G11 are the core's and green on both.
- No check reads a module defect of 8.2 as red: those are recorded (C3's race, F8), not expect-failed.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; the runs share nothing. **Within one
world:** both cards are **alone on their world for game_event 6** (one event per world, started and stopped by the card and by the
core's pass): fx-show is "not with fx-horde", and neither runs with any card that starts 6, 34, 38, 39, 41 or 42. **No cut into
sub-cards:** a cut would add a full clock wait per piece.

### 5.1 Card spec

Build them with a generator `test-cases/Fireworks-Show/fx_cards.py` that embeds the seven position lists and the 23 entries
copied from `efs` (the generator reads them out of `git show fork/1181dev:modules/...` once and writes them as Lua tables; the card
quotes the source lines), and copies, as they stand, the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py`
(`TargetUnit('player')` first, then `.gps`, then a plain wait) and the clock watcher frame of the newest event generators.

Each card's `[card]`:
- `dungeon = "Fireworks-Show"`, `family = "fx"`, `suites = ["Fireworks-Show"]`, `covers = ["modules/mod-event-fireworks-show/",
  "sql:world.game_event:6", "sql:world.game_event_gameobject:6", "sql:world.gameobject_template:180703-180749"]`;
- `depends` = `core:modules/mod-event-fireworks-show/`, `core:src/game/HardcodedEvents.cpp`, the rows update `rows:<stamp of
  fx-rows>` (once R1 has its dated update), and `trt:crates/trt/`;
- a header comment naming the C++ run (i1), the rows run (i3), why not i2 / w1 / w2 (`.event start` is world-wide), the world proof
  (W2, recorded), the `expect_fail`s (R1 on i3), the state it holds alone ("game_event 6; not with fx-horde") and the lead faction
  line (`Lead faction: One (Alliance cities and neutral Booty Bay)` / `Lead faction: Orko (Horde cities)`);
- `trash`: "none" (friendly cities; open check 6.5 for the stands).

Quotes cite the row ids. English text. No task ids in code comments. Never a `wait_for` on a firework or a cheer (a rows world
today never sends one); the only `wait_for` lines are the speakers' `go+` / `go- 180749` and the `.event` replies, which both modes
send.

**The clock.** The AI reads the server's local clock. The client's `GetGameTime()` gives hour and minute only, and its minute may
lag the server's (open check 6.3), so the card never judges a second from it: it uses the minute with margins to pick its window,
and the core's stop pass (at second :01-:03, G10) as its second-level anchor `a`.

**fx-show** (One):
1. **Setup.** `.gm on`, `.go xyz` to the Stormwind stand (4 yd from speaker 363878, its floor, 6.5); wait 8 s. Premises: `.event
   info 6` not active; `.event info 34`, `38`, `41`, `42` and `39` not active (else cannot_judge; the Restore leaves 6 alone).
   `.gm off`, 2 s: no `go+ 180749` (the event is off). A watcher frame armed for `GetGameTime()`; if the client minute is 0-11
   or 58-59 the Lua waits until minute 12.
2. **Off-minute** (minutes 12-57, mark `o`): `.event start 6` (reply, G7); `go+ 180749` within 3 s (S1); for 30 s no firework
   `go+` of the 23 (T1, both modes); `.event stop 6` (mark `oe`): reply, `go- 180749` within 3 s (S2), `.event info 6` not active
   (G11). A `gps_probe` closes the step.
3. **Tour** (the Lua waits for client minute 1, mark `t`): `.event start 6`. Per city, in order Stormwind, Ironforge (4 yd from
   368551), Rut'theran (4 yd from 365320), Booty Bay (4 yd from 374597), each a `.go xyz` hop with `.gm on`, then `.gm off` and 2
   s: the city's `go+ 180749` seen (S1); 20 s of reading (mark `tc<n>`): 8 or more firework `go+` (T4 judged on Stormwind, recorded
   elsewhere), each entry in the 23 (F1), each x, y within 0.5 yd of a point of **that city's** list (F3, F4; a point of another
   list is red), each with its `go-` within 4.5 s (F6); no `sound object` in the first 5 s after the speaker's `go+` at the first
   city (T2). Before each hop `.event info 6`: if the core's pass stopped it (G3), the Lua records the time from the last start
   (G10, mark `a`) and sends `.event start 6` again. The tour must end by client minute 6; a city left unread at minute 7 is
   cannot_judge for that city.
4. **Show** (Stormwind stand, client minute 7, mark `s`): if 6 is not active, `.event start 6`; `go+ 180749` and the first firework
   `go+` 0.5-3.5 s after it (T2, rows tolerance one 1 s tick plus slack); `wait_for go- 180749` (the core's pass, both modes) within
   125 s: mark `a` = that line (G3, G10); 3 s later a 10 s forbid of firework `go+` (the speakers are gone); `.event info 6` and
   `.event info 39` not active (G11, G6). The Lua prints `fx phase odd` if `a` came 100-125 s after `s` (passes at :09:01-:03, :11:01-:03)
   or `fx phase even` if 30-60 s (passes at :08:01-:03, :10:01-:03). The line is a record: no clause reads it (the client's
   minute can differ from the server's by up to a minute).
5. **Stop** (mark `r`): `.event start 6` at once after `a` (and again after a second pass if one comes before minute 10). The
   watch from `r`: fireworks go on (4 or more `go+` in each 20 s); the cheer `sound object 857[1-4] at Cheer Speaker` comes
   **between 50 s after the pass's `go-` (`a`) and the next pass's `go-`** (the odd phase at a+57 s, the even phase at a+115 s; one
   clause, no phase guard; C1, C2, C3, T5); from 0.5 s after that cheer to the next pass's `go-` no firework `go+` (T5). The step ends at the speakers' `go- 180749` (`wait_for`, within 125 s of
   10:00 by the client minute 11-12), `.event info 6` not active (G11), `.event info 39` not active (G6). A `gps_probe` before the
   end mark.
6. **Restore** (always): `.event info 6`; if active, `.event stop 6` and read `.event info 6` again (not active, G11); 10 s with no
   `go+` of 180749 or a firework; `.gm off`. What is left: nothing (no row but `game_event_status`, which the stop deleted). A
   forbid on `forbid_err` from the Setup.

**fx-horde** (Orko):
1. **Setup.** `.gm on`, `.go xyz` to the Orgrimmar stand (4 yd from 372756), 8 s; the premises of fx-show; `.gm off`, 2 s, no `go+
   180749`; the Lua waits for client minute 1 (and from minute 0 or 7-59 to the next hour's minute 1).
2. **Tour** (mark `t`): `.event start 6`; Orgrimmar, Thunder Bluff (the stand halfway between 370473 and its list, about 75 yd from
   each, 6.4), the Undercity ruins (4 yd from 364174; the speakers stand in Tirisfal, so this is the alias branch F3): per city as
   fx-show's Tour (S1, T2 at the first city, T4 recorded, F1, F3, F4, F6, the restarts after a pass with G3 / G10). End by
   client minute 6.
3. **Restore** as fx-show's.

**Timers and scaling.** No scaled timer and no knob: the show runs on the real clock; the cards wait for it. The waits: up to 60
min for the window (DECISIONS 1), then 12-15 min (fx-show) or 8 min (fx-horde) of play.

## 6. Open checks (the lab, read-only)

1. The event pass cadence on i1 and i3: the times of `GameEventMgr::Update` passes (every 120 s at second :01 by the reading of
   event 160's window, or other), and whether a `.event start` moves it. The cards record it (G10); the phase rule of fx-show step
   4 needs it.
2. The zone (and area) of each of the 25 speaker spots: 363921 (Stormwind or Elwynn 12), 370458 / 370473 (Thunder Bluff 1638 or
   Mulgore 215), 364159-364221 (Tirisfal 85), 365319-365321 (Teldrassil 141), 374419-374676 (Stranglethorn 33). A speaker in an
   unmapped zone fires nothing (F8, item 6).
3. The servers' time zone (the `localtime` the AI and LOCAL_TIME read) on i1 / i3, whether the client's `GetGameTime()` minute
   equals it (and how far its flip lags), and whether a GM command prints the server's seconds.
4. Grid activity: whether the speakers update (fire) with the player at the stands; Thunder Bluff's speakers stand 134-208 yd from
   their list.
5. The stands: one floor, the list's points in sight (the lists' radius: Stormwind 133 yd, Orgrimmar 171, Darnassus 178,
   Ironforge 102, Undercity 85, Booty Bay 28, Thunder Bluff 23).
6. `game_event_status` on each world: no row for 6 before a card.
7. `.event info 34`, `38`, `41`, `42`, `39` on the run day (core note 1: the line's parent days are shifted).
8. The loader's line on i1 (on) and i3 (off) (W1).

## 7. Notes for the first runs, lab questions

1. Does a firework created and deleted in the same tick reach the tap as `go+` (the 2 s fade keeping, B177)? F1-F6 rely on it; a
   C++ run with no `go+` at all but a running show means the tap misses it, not the module.
2. The `go-` delay after a C++ `Delete` against the rows' 1 s timeout (F6's 4.5 s window).
3. Does benilla send the speaker's SMSG_PLAY_OBJECT_SOUND to the tap as `sound object`? (C1, C2.)
4. The `.event` reply texts (benilla, unverified).
5. Do not run fx-show between 02:00 and 03:00 (event 152's map-0 console noise).
6. After R1: a wip run on i1 shows the C++ rate only (no double rate: the gate, 1.11).

## 8. Coverage check (Opus)

### 8.1 Every row to its card

| Card | Rows |
|---|---|
| fx-show | W2, S1, S2, T1, T2, T4, T5, F1, F3, F4, F6, C1, C2, C3, G3, G6, G7, G10, G11 |
| fx-horde | W2, S1, S2, T2, T4, F1, F3, F4, F6, G3, G7, G10, G11 |
| none (E) | W1, S3, S4, S5, S6, T6, T8, T9, F5, F7, G1, G5, G8, G9 |
| none (U) | S7, T3, T7, F2, F8, G2, G4 |

### 8.2 Module defects and rows defects

**Module defects** (`efs`):
1. **The opening cheer is dead in practice** (low; T3, D9). It needs 6 active at hh:00:00 exactly; the core starts 6 at a pass
   at second :01 or later. Fix: cheer on the first fire of a show (the "event is active" branch).
2. **The New Year bang mostly never comes** (medium; T7, D8). At 00:10:30 it needs 6 still active, but the core stops 6 at the
   first pass after minute 9 (00:10:01 or 00:11:01): about half the nights it is gone. It also fires under any parent, not New
   Year only. Fix: the bang at 00:09:30 and gated on event 34.
3. **The stop cheer races the stop pass** (low; C3, D10): due about hh:10:01, removed with the speakers by a pass at hh:10:01.
   Fix: cheer at hh:09:59 (or the core's stop pass a few seconds later).
4. **`localtime()` is not thread-safe** (low; T9): the map threads and the world thread share its static buffer. Fix:
   `localtime_r` (or the map's time, as LOCAL_TIME does with its own `localtime` call, the same risk).
5. **Exact-second tests** (low; T8): a stall over 1 s at hh:10:00 skips the stop, and the speakers fire until the pass removes
   them. Fix: keep the state and test `tm_min >= 10`.
6. **The zone map misses zones the speakers may stand in** (open; S7, F8): 363921 (Elwynn?) and the Thunder Bluff pair
   (Mulgore?) would fire nothing, and their FIRE reschedules forever doing nothing. Fix after 6.2: add the zones (or key the lists
   by the speaker's guid).
7. **The rotation** (doc/low; F5, D5): two random quaternion parts in -1..1 with zero x, y parts and no normalisation: the client
   draws an arbitrary tilt. Fix: rotation 0 (upright at the list's facing) or a normalised random yaw.
8. **Doc items** (doc): the Stormwind list holds one point twice (`efs:135-136`) and Darnassus one; 180725 / 180726 are named
   "2 GREEN BIG" / "1 GREEN BIG" against the others' order; no small purple "type 1"; the "event is active" test's `tm_min >= 0`
   and `tm_sec <= 59` are always true; the ten bang fires land in one tick.

No struct holds a pointer to a creature or player: no dangling-pointer risk. R1 copies none either (guids only).

**Core notes** (not counted, not the module's):
1. **The leap days** (`GE:245-256`): `leapDays` counts the start year's Feb 29 even for a start after Feb 29, so 34 runs Jan 1-2
   (not Dec 31-Jan 1: the midnight show slides a day), 41 Jun 5-6 and 42 Oct 1-2 on the line.
2. **A parent's `.event stop` does not stick** (`GE:108-130` with the leap days): 34 / 38 / 41 / 42 come back at the next pass, for
   up to two days. No card starts a parent.
3. `IsHourBeginning`'s comment says 6 PM-6 AM; its test lets hour 6 in (`HE:506-518`): 13 shows a night.

**Rows defects:**
- **R1 (high): no rows twin.** On a rows world the speakers are inert (D1).
- **R2 (low, world rows, not the module's): event 41** "July 4th Fireworks Spectacular" starts on **June 4** (2020-06-04 07:00,
  `geP`); with the leap days it runs Jun 5-6. Note only (DECISIONS 7).

**The rows package plan R1** (`fx-rows`, one package):
- **Ids 5502801-5502899**, checked free: `git grep -E '\b55028[0-9]{2}\b' fork/1181dev -- sql modules src` has no hit; at most
  16777215; no `test-cases/*/SHEET.md` on fork/tc/cards-new-way names 55028xx; no package under `Claude outputs/d6-wip/` names it
  (Silithus 5501201-5501999, Bloody Coins 5501601-699, Nerubian Overseer 5502001-099, Pompa 5502101-199, Snowball 5502301-399,
  Turtlhu 5502401-499, Lord Kazzak 5502501-599, Elemental Invasions 5502601-699, Scourge Invasion 5502701-799 are the others).
  The next block 5502901-5502999 is free too (the same greps), the overflow if C2 does not land.
- **No quest scripts** (the module has no quest); no creature, no EventAI, no spell list, no gossip, no new template.
- `gameobject_spawn_state`: 25 rows, one per speaker guid (`geg6`), condition 0, state -1, no flags, despawn 0, `script_id` = the
  start script of its city (`OM:6178`, `GO:1095-1122`: it runs at every load of the speaker, so at each event spawn and grid load).
- `generic_scripts` (about 55 ids, source = target = the speaker):
  - the start (one per city, 7): step 0 the gate (condition SCRIPT_LOADED 62 reversed: nothing runs under the loaded module),
    then the idle tick at once;
  - the idle tick (shared): event 6 active (ACTIVE_GAME_EVENT 12) and minute 0-9 second 1-59 (C2): the fire loop after 1 s;
    second 0 of minute 0: the cheer and the fire loop (T3, copied); hour 0 minute 10 seconds 30-59 with object data 0 = 0: set it
    1, the cheer and ten BIG fires (T7); else GO_TIMER 105 1000 ms back to the idle tick;
  - the fire loop (shared): minute 10 or later (C2): the cheer after 1 s and back to the idle tick (T5); else one fire, then a
    1000-2000 ms timer (a START_SCRIPT with `SF_GENERAL_UNIFORM_PICK` over 4, each over 4: 16 leaf timers, 21 ids);
  - one fire: PICK_FREE_BIT 134 over 23 (a pool in object data 1 set by SET_OBJECT_DATA 114) to object data 3, then 23 steps
    conditioned on object data 3 = k setting it to the k-th entry (`efs:584-609`); the BIG fire the same over the 12; then the
    city's point pick, dispatched by the speaker's place (DISTANCE_TO_POSITION 54, 7 conditions): a first PICK_FREE_BIT over the
    small factor to object data 2, START_SCRIPT to that branch's script, a second PICK over the large factor to object data 1,
    the branch's conditioned SUMMON_OBJECT 76 steps (`datalong3` 0, the point's x, y, z, o; respawn time 1; the entry from object
    data 3 by **C1**). The factors give a uniform pick over each list exactly: Stormwind 117 = 9 x 13, Orgrimmar 93 = 3 x 31,
    Ironforge 57 = 3 x 19, Thunder Bluff 58 = 2 x 29, Undercity 56 = 7 x 8, Booty Bay 25 = 5 x 5, Darnassus 59 = 2 x 30 with the
    60th leaf a retry (START_SCRIPT of the pick again); 31 branch scripts;
  - the cheer: START_SCRIPT uniform over 4, each PLAY_SOUND 16 8574 / 8573 / 8572 / 8571 flag 0x2 (C1, C2);
  - a speaker in an unmapped zone (6.2): no spawn-state row (parity with F8).
- `conditions` (about 84 ids): the gate, event 6, the four time windows (C2), object data 0 = 0, the seven places, object data 2
  = 0-8, object data 1 = 0-30, object data 3 = 0-22, a few AND.
- **What rows cannot say today**, and the core requests (smallest first):
  - **C1: SUMMON_OBJECT 76 takes its entry from the source's object data** (a flag, say `datalong` 0 and the index in `dataint2`).
    Without it the entry and the point are one fixed pair per row: 23 x 465 rows, or an invisible helper creature per firework
    (a creature `seen` the C++ does not send). D3.
  - **C2: a time-of-hour condition** (LOCAL_TIME 53 with "any hour" and seconds, say value1-value4 = start minute, start second,
    end minute, end second, with an hour or -1). Without it: 24 per-hour LOCAL_TIME rows and OR trees per window (about 64 more
    conditions, so the overflow block), the stop and the bang only to the minute (D2, D8).
  - Rotation (D5): none needed if the module is fixed to rotation 0 (item 7, DECISIONS 5); else C3, a random tilt on
    SUMMON_OBJECT.
- The cards' `expect_fail` on i3 names R1 and is lifted when R1's run is green.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| # | Question | Answer for these cards |
|---|---|---|
| 1 | can a check fall? | yes: on i3 today every firework clause is red; a wrong list, entry or a late first fire is red on C++ |
| 2 | GM-only setup? | `.event start 6` is the GM part (no player can start it); the parent-driven start is U (G2) |
| 3 | reachable places? | city streets; `.go xyz` hops (the subject is the show), stands checked in 6.5 |
| 4 | which world? | W2 recorded; W1 by the lab (6.8); i1 / i3 only |
| 5 | shortcuts? | no fight; the show is the real one with the core's real stop |
| 6 | anchored? | on the speakers' `go+` / `go-` and the core's pass `a`, never on the client's seconds |
| 7 | scaled? | no |
| 8 | what is not seen? | the firework's look and rotation (F5), the sound's loudness; no eyes clause: the wire carries the entry, place and sound id |
| 9 | console? | `forbid_err` from the Setup; event 152 avoided (7.5) |
| 10 | stale? | `depends` on the module, HardcodedEvents.cpp and R1's update |
| 11 | setup work? | one hop per city, nothing to clear (friendly cities) |
| 12 | faction? | One for Alliance cities and Booty Bay, Orko for Horde cities (4.1) |

## 9. Reopening (2026-11-23): Toasting Goblets (event 39)

Opus 5.5, 2026-11-23, the coverage check of the reopening. the owner’s decision of 2026-11-23 (team notes,
the port notes, "CHANGE to item 4"): Toasting Goblets goes into this module, C++ and the
rows twin, a narrow reopening of FX1 (new boxes in its epic, new cards here); no module, SHEET or epic of its own. The mapping
read is reused, not redone; its facts were checked against the code
and the dumps and hold, with two corrections (9.3: the `Disable` coupling is dead in play; 9.8: the read's "the rows twin leaves
the scheduler in the core" cannot hold once the C++ moves).

**Nothing argues for keeping it apart** (the brief's test): the same dates (34 and 38 are two of the show's four parents), the
same cities (every goblet within 400 yd of a speaker), the same spawn system (a hardcoded `game_event` that spawns
`game_event_gameobject` rows), and a size well under the estimate (about 62 core lines). The merge stands.

**Rows today: equal on both modes.** The scheduler is core code (`HE:1551`), so a rows world runs it as a C++ world does. The move
creates the rows need: with the scheduler in the module and the module off, nothing would start 39 (hardcoded 1). **R3 ships
with the move** (9.7).

### 9.1 Sources

Lines on fork/1181dev **0172789d5** (the sections above cite ae3f6ab08, where the same code stood about 3 lines higher).
- `HE` = `src/game/HardcodedEvents.cpp`: `FireworksShow::Update` :467-487, `Enable` :489-492 (empty), **`Disable` :494-504** (stops
  6; then, under 34 or 38, `if (IsHourBeginning(20) && !IsActiveEvent(39)) StartEvent(39, true)` at **:499-503**),
  `IsHourBeginning` :506-519 (false for hours 7-17, else `tm_min < minutes`); `ToastingGoblets`: the comment :521-523, `Update`
  :525-538 (active and not `ShouldEnable`: `StopEvent(39, true)`; not active and `ShouldEnable`: `StartEvent(39, true)`), `Enable`
  :540-543 (empty), `Disable` :545-549 (stops 39 if active), `ShouldEnable` :551-568 (34 or 38 active; not hours 7-17; **`tm_min
  >= 10 && tm_min <= 20`**); `new ToastingGoblets()` :1551 and its place in the list :1553.
- `HEh` = `src/game/HardcodedEvents.h`: the enum :175-185 (`EVENT_TOASTING_GOBLETS = 39` at :180, beside 6, 34, 38, 41, 42),
  `FireworksShow` :187-197, `ToastingGoblets` :199-209.
- `GE` = `src/game/GameEventMgr.cpp` (as `test-cases/Westfall/SHEET.md` 9.1): `StartEvent` :73-106 (overwrite :92-97),
  `StopEvent` :108-130, `EnableEvent` :132-171 (the only caller of a `WorldEvent::Disable`, :157-163, and only while the event is
  active), `Update` :622-683 (the window loop skips hardcoded rows, :644-645). Callers of `EnableEvent` in the tree: the
  `.event enable` / `.event disable` commands, `mod-miscellaneous` (the Love is in the Air events) and `mod-zulgurub`; none
  passes 6.
- `Cnd` = `src/game/Conditions.cpp`: LOCAL_TIME 53 :787-801 (hours and minutes, no wrap past midnight, `map->GetTime()`), the
  reverse flag (:236). `GO` = `src/game/Objects/GameObject.cpp` :1097-1120 (a spawn-state row whose condition holds, with
  `despawn`, keeps the object out of the world unless a script forces it; the condition gets the map, no target, :1106).
  `OM` = `src/game/ObjectMgr.cpp:6182-6224` (`gameobject_spawn_state`: a condition that asks for more than the map is refused).
- Rows (fork/1181dev base and every dated update):
  - `game_event` 39 "Post Firework Toasting Goblets": dates `'0000-00-00 00:00:00'`, occurrence 60, length 10, **hardcoded 1**.
    The parents: 34 start `'2020-12-31 14:00:00'`, 38 start `'2020-02-08 14:00:00'`, both occurrence 525600, length 1445, end
    2030 (on the line: 34 Jan 1-2, 38 Feb 8-9, core note 1). Event 7 (Lunar Festival) is disabled.
  - `game_event_gameobject` 39: 386 rows, the 386 spawns of 180754 "Toasting Goblet" (guids 363959-407480): Orgrimmar 65,
    Ironforge 63, Booty Bay 61, Undercity 60, Stormwind 57, Darnassus 50, Thunder Bluff 30. Type 3 (chest), consumed on loot,
    respawn 120 s, no script; `gameobject_loot_template` 180754: 21267 Toasting Goblet at 100 % (`data1` remapped to 180754 by
    update 20260511053220). Item 21267: 3 charges of Toast 26008.
  - Near the stands: 30 goblets within 60 yd of the fx Stormwind stand (speaker 363878; the nearest, 378265, 3.5 yd); **40 within
    60 yd of speaker 363838** (the nearest, **387569** at -8851.89, 643.2, 97.47); Ironforge speaker 368551: 18 (the nearest,
    **388741** at -5153.25, -855.66, 509.37); Orgrimmar speaker 372756: 10.
  - Condition **113** = ACTIVE_GAME_EVENT 12 of 39. Its 9 readers: `creature_ai_events` 1569402, 1571902, 1572302, 1590502,
    1590602, 1590702, 1590802 (type 22 RECEIVE_EMOTE, emote 58 /kiss; 1569402's script: emote 24 shy, cast 25947 Infatuation);
    `gossip_menu` 6811 (8081 by default, **8137** "I sure could use a kiss about now..." under 113) and 6812 (8134 / 8137).
  - The Revelers: 15694 Stormwind (24 spawns), 15719 Thunder Bluff (29), 15723 Booty Bay (19), 15905 Darnassus (24), 15906
    Ironforge (24), 15907 Undercity (24), 15908 Orgrimmar (24), in `game_event_creature` of 34 (138) and 38 (136), many guids in
    both (6.10); 15694 has gossip menu 6811. The Revelers nearest the Stormwind stands: **202588** (-8847.58, 634.3, 95.64; 10 yd
    from 387569) and 202584.

### 9.2 Mechanic rows, "TG"

| # | Mechanic | C++ | Rows (R3) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TG1 | under 34 / 38, at a night hour (18-23, 0-6), the first pass in minutes 10-20 starts 39: the goblets appear | `HE:525-538`, `:551-568` | 39 at hh:10:01, gate true | `go+ 180754 ` in 18:09:55-18:12:10 at the stand | M | D16 | fx-goblets |
| TG2 | the first pass at minute 21 or later stops 39: the goblets leave | `HE:525-538` | 39 ends hh:21:01 | `go- 180754 ` in 18:20:55-18:23:10 | M | D16 | fx-goblets |
| TG3 | minutes 0-9 of a night hour under a parent: no goblet (the show's minutes) | `HE:567` | 39 off | `F go+ 180754 ` 18:00:30-18:09:30 | M | equal | fx-goblets |
| TG4 | a day hour (7-17) under a parent: no goblet | `HE:564-565` | 39 on, gate false: despawned | `F go+ 180754 ` 17:10:30-17:19:30 | M | equal | fx-goblets |
| TG5 | no parent: no goblet, any hour | `HE:553-555` | 39 on in minutes 10-20, gate false | `F go+ 180754 ` for 120 s in minutes 10:30-19:30 | M | equal | fx-goblets-off |
| TG6 | hour 6 is in (the comment says 6 AM): 13 windows a night | `HE:564-565` | LOCAL_TIME 00:00-06:59 | | E | equal | (item 10) |
| TG7 | the per-city counts (386) | `geg39` | the same rows | | E | equal | |
| TG8 | a goblet gives one Toasting Goblet 21267 and is consumed | `glt180754`, type 3 | the same | the bag count of 21267 +1; that goblet's `go- ` within 3 s | M | equal | fx-goblet-take |
| TG9 | the goblet comes back 120 s after the take | the spawn's respawn | the same | a fresh `go+ 180754 ` at the take + 115-130 s | M | equal | fx-goblet-take |
| TG10 | the item's 3 charges of Toast 26008 | item 21267 | the same | recorded: `spell 26008 by` the lead on its use | E | equal | (fx-goblet-take records) |
| TG11 | a goblet taken after hh:19 comes back after the stop: not at all (39 unspawns it) | the event's unspawn | the same | | U | equal | |
| TG12 | condition 113 = event 39 active | `conditions` 113 | 113 unchanged; the readers read AND(113, gate) | | E | D15 | |
| TG13 | `/kiss` on a Reveler: shy (24) and Infatuation 25947, only while the goblets are out | `aie1569402` under 113 | under AND(113, gate) | `spell 25947 by 15694` within 3 s of the kiss in the window; `F` of it at 17:15 and 18:24 | M | equal | fx-goblets |
| TG14 | the Reveler's gossip: 8137 in the window, 8081 out of it | `gossip_menu` 6811 | the same re-pointed | `GetGossipText()` has "could use a kiss" in the window, not at 17:15 | M | equal | fx-goblets |
| TG15 | the Revelers stand only under 34, 38 (and 7, disabled) | `gec34`, `gec38` | the same | the premise (`seen 15694 ` at the stand) | E | equal | |
| TG16 | `.event disable 6` under a parent at minutes 0-19 of a night hour starts 39 | `HE:494-504` (core) | the same core call, a phase shift on rows | | U | D18 | |
| TG17 | a GM `.event start 39` | `Cmd:13012-13056`, `HE:525-538` | a phase shift | | U | D17 | |
| TG18 | a restart inside the window: the first pass at boot starts 39 | `Wd:2463` | `Initialize` reads the window | | E | equal | |
| TG19 | the loader registers the scheduler; a log line says so | the loader (9.6) | no line | | E | D14 | |
| TG20 | `module unload`: the hook drops 39 and puts the row's flag back | the hook | n/a | | U | D20 | |

20 rows: M 9 (TG1, TG2, TG3, TG4, TG5, TG8, TG9, TG13, TG14), E 7 (TG6, TG7, TG10, TG12, TG15, TG18, TG19), U 4 (TG11, TG16, TG17,
TG20). Keys: `geg39` = `game_event_gameobject` 39, `glt180754` = `gameobject_loot_template` 180754, `aie1569402` =
`creature_ai_events` 1569402, `gec34` / `gec38` = `game_event_creature`, `Cmd` = Commands.cpp, `Wd` = World.cpp.

### 9.3 The dependency on `FireworksShow::Disable` (`HE:499-503`)

The show's `Disable` starts 39 (with overwrite) when 34 or 38 runs and the hour is a night hour at minutes 0-19. **It is dead in
normal play**: `WorldEvent::Disable` is called only from `EnableEvent` (`GE:157-163`), and only while the event is active; no
stop calls it (neither the show's own pass nor `.event stop 6`), and no code in the tree disables 6. Only a GM `.event disable 6`
during a show reaches it. Then, at minutes 0-9, the goblets start early and their own next pass (`ShouldEnable` false before
minute 10) stops them within 2 min; at minutes 10-19 the goblets' own pass would have started them anyway. Two consequences:
- **G6 of this sheet** ("`Disable` after a stop starts 39 ...") names the wrong path: a stop never calls `Disable`. Its clause
  (39 not active after each stop) holds for a simpler reason, and under R3 it turns red on rows (39 is active in minutes 10-20 of
  every hour, D15). 9.7 rewrites it.
- **The read's "a core coupling argues for the merge"** is weaker than stated: the coupling is a GM path. The merge stands on the
  shared dates, cities and spawn system alone.

What the move must keep: `FireworksShow` stays in core (D11, the show's start and stop are the core's on both modes), so its
`Disable` keeps naming 39 **by id** through the enum at `HEh:180`; it calls `StartEvent(39)` and needs no link to the module's
struct. On a C++ world (the hook's in-memory flag) that start also calls the module's empty `Enable` (`GE:82-90`); on a rows
world it moves the hourly phase (D18). Nothing breaks if the module is off: 39 exists as a row in both modes.

### 9.4 How a card reaches the window

The goblets need a parent (34 or 38) and a night hour: the real nights are Jan 1-2 (34) and Feb 8-9 (38) on the line, 39 and 77
days away. **No card sends `.event start` / `.event stop`**, for three reasons: a parent's `.event stop` does not stick (core note
2) and a parent brings about 830 spawns per world; a GM `.event start 39` without a parent shows nothing on either mode (D17) and on
rows moves the hourly phase until a restart; and the Revelers stand only under a parent.
- **Default: a lab overlay** (tests apart from release). the lab applies, on **i1 (C++) and i3 (rows)** only (i2 as a second C++ world
  if i1 is busy), `UPDATE game_event SET start_time = '<run day> 17:05:00', length = 85 WHERE entry = 38` (38 active
  17:05-18:30 local, the start on the run day so no leap day lies between) and restarts the world (no command reloads
  `game_event`); after the cards, the restore of the row and a second restart. The overlay sets global state: **both overlay
  cards are alone on their world for game_event 38**, together with each other (one lead each, different cities) and **not with
  fx-show / fx-horde** (whose Setup reads 38 as a dirty world anyway).
- Inside the overlay the cards follow the client clock (`GetGameTime()`, `fxc:364`) as fx-show does: the Setup reads `.event info
  34` / `38` (38 active, 34 not) and the minute, and waits (an `until` up to 10 min) for the card's first mark.
- **fx-goblets-off needs no overlay**: no parent, any world (i1, i2, i3, w1, w2), any hour; it waits for minute 10:30 of the next
  hour (up to 60 min, as DECISIONS 1).
- Alternative (DECISIONS 9): the real nights on the line, no overlay and every world; the first is Jan 1 2027 (34).

### 9.5 Card plan (3 cards, folder `Toasting-Goblets`)

Single, mode-agnostic cards; prefix `fx-`; the lead faction by content: the festival is in both factions' cities, the stands
chosen are Alliance (Stormwind, Ironforge), so One and Pali lead.

| Card | Lead | World | Window (local) | Reads | Starts an event |
|---|---|---|---|---|---|
| fx-goblets | One | i1, i3 under the overlay | 17:08-18:25 | Setup: 38 active, `seen 15694 ` (TG15 premise); TG4 and TG13 / TG14 negative at 17:10-17:19; TG3 at 18:00-18:09; TG1 at 18:10-18:12; TG13 and TG14 at 18:13-18:16; TG2 at 18:21-18:23; TG13 negative at 18:24 | no (the overlay is the lab’s) |
| fx-goblet-take | Pali | i1, i3 under the overlay (with fx-goblets) | 18:05-18:17 | TG1 premise at Ironforge; walk to goblet 388741 and use it: TG8; TG9 at the take + 120 s; the item used once: TG10 recorded | no |
| fx-goblets-off | One | any (no overlay; 34, 38 and 6 not active) | minutes 10:30-12:30 of any hour, not 02:00-03:00 | TG5: `F go+ 180754 ` for 120 s at the stand by 387569; `.event info 39` recorded (C++ not active, rows active: D15 shown, not judged) | no |

- **Steps (fx-goblets):** Setup (`.god on`, the hop to 5 yd from 387569 and 10 yd from Reveler 202588, `.gm off` and 2 s,
  `.gm visible on`, the premises); Day hour (17:10:30-17:19:30, `F go+`; One targets 202588, `/kiss` by `DoEmote("KISS")`, `F
  spell 25947 by 15694` in 3 s; the gossip opened by a click, no 8137 text); Show minutes (18:00:30-18:09:30, `F go+`); Goblets
  (`go+ 180754 ` per unit, at least 20 of the 40 within 60 yd, in 18:09:55-18:12:10; the kiss and the gossip again, now positive);
  Stop (`go- 180754 ` in 18:20:55-18:23:10; the kiss once more, negative). The changes' seconds after the minute are recorded
  (D16).
- **Expected:** green on i1. On i3, red until R3 lands with the move (TG1, TG2, TG13, TG14 hold today only because the core still
  drives 39 on both modes; after the move without R3 nothing would start 39); no `expect_fail` today, since both modes run the
  core now.
- **Split:** fx-goblets may be cut at 18:00 (Day hour alone, then the rest) if 231 needs it; the overlay is shared, so the cut
  costs no extra restart.
- `depends` = `core:src/game/HardcodedEvents.cpp`, `core:src/game/GameEventMgr.cpp`, `core:modules/mod-event-fireworks-show/`,
  `rows:<stamp of fx-rows-2>`, `trt:crates/trt/`.

### 9.6 Move plan and the core hook

What moves (about 62 core lines): `HE:521-568` (the comment and the four functions), `HEh:199-209` (the struct), and the
registration `HE:1551` with its place in the list `HE:1553`, into a new `modules/mod-event-fireworks-show/src/event_toasting_goblets.cpp`,
registered by the module's loader under its `Enable`. The enum `EVENT_TOASTING_GOBLETS = 39` (`HEh:180`) stays in core while
`FireworksShow::Disable` names it (9.3); the module keeps its own copy of the id.

**The core hook** is the one of `test-cases/Westfall/SHEET.md` 9.6, shared with the Westfall and Darkmoon Faire moves:
`GameEventMgr::AddHardcodedEvent(WorldEvent*)`, exported, called from a loader between `LoadFromDB` (`Wd:2206`) and the first
`Update` (`Wd:2463`); it appends the event, sets the row's `hardcoded` to 1 **in memory** (so R3's hourly window is never read on
a C++ world), refuses unknown and duplicate ids, and on `module unload` drops the module's events and puts the row's flag back.
mangosd is rebuilt with the export (Windows).

**The asymmetry left:** after the move the module holds the goblets' scheduler but not the show's (`HE:467-519` stays in core, D11).
The hook would let the show's scheduler move too; its rows twin would then need the same gate shape as R3 (parent, night hour,
minutes 0-9) on top of R1. Not in this reopening (DECISIONS 10).

### 9.7 The rows twin R3 (why not one `game_event` row, and what instead)

**Why not one row:** the C++ window is the conjunction of three things, a parent event active (34 or 38), a night hour (18-06) and
minutes 10-20. A `game_event` row has one periodic window (start, occurrence, length) and no parent and no condition, so a single
row can say "minutes 10-20 of every hour" or "these yearly days", not both, and not "only while 34 or 38 runs" (the parents' own
years slide with the leap days, core note 1).

**What R3 does** (in the fx package, a new delta **`fx-rows-2`**; free ids **5502889-5502899**, the tail of the fx block: R1 uses
up to 5502888, Mirage Raceway starts at 5502901):
- `game_event` 39: `hardcoded` 0, `start_time` `'2026-11-24 00:10:00'`, `end_time` `'2036-12-31 23:59:59'`, `occurrence` 60,
  `length` 11: active hh:10:01-hh:21:01 of every hour, all year (the minutes only; D15, D16, D19).
- `conditions` (9 ids, each AND / OR after its parts):
  - 5502889 ACTIVE_GAME_EVENT 34; 5502890 ACTIVE_GAME_EVENT 38; 5502891 OR(5502889, 5502890);
  - 5502892 LOCAL_TIME 18:00-23:59; 5502893 LOCAL_TIME 00:00-06:59 (LOCAL_TIME does not wrap); 5502894 OR(5502892, 5502893);
  - 5502895 AND(5502891, 5502894), **the gate**; 5502896 the same AND with the reverse flag (not the gate);
  - 5502897 AND(113, 5502895), for the readers.
  (If R1 already holds an equal leaf by the time R3 is cut, R3 reuses it, as R1 does.)
- `gameobject_spawn_state`: **386 rows**, one per goblet guid, `ord` 0, condition 5502896, `despawn` 1, state -1, no flags, no
  script: a goblet loaded while the gate is false stays out of the world. The gate cannot change inside one 39 window (the
  parents start and end at 14:00 / 14:05, day hours), so a goblet respawned inside it (TG9) needs no second check.
- The 9 readers of 113 re-pointed to 5502897: the 7 `creature_ai_events` and the 8137 rows of `gossip_menu` 6811 and 6812.
- The restore: 39 back to `'0000-00-00 00:00:00'`, 60, 10, hardcoded 1; the 386 spawn states and the 9 conditions deleted; the 9
  readers back to 113.
- **The fx cards change in the same package:** fx-show and fx-horde drop 39 from their dirty-world premise (`fx_cards.py` the
  `trtdirt` list :380, `EVS` :453, the G2 premise :476, the Restore :483 and :488, the Setup's title :507) and G6 reads the
  goblets instead of the event: `F go+ 180754 ` at the stand after each stop (`fx_cards.py` :520, :528, :575, :587, :604). G6's
  text loses "Disable after a stop" (9.3).
- **Ordering:** the conditions, spawn states and re-pointed readers are inert while the core drives 39 (the gate holds whenever the
  core starts it) and may ship first; the `game_event` row ships only with the move (with the core still listing the struct, a
  hardcoded 0 row would be driven twice).
- On a C++ world: D21 (the gate true in play) and the hook's flag (D14). Wip checks: `OM:6218` takes the AND / OR tree on a spawn
  state (it asks the map only); on i3 the goblets absent at 17:15 under the overlay and present at 18:11; on i1 no change.

### 9.8 Module defects (from item 9), core note 4

9. **Minute 20 is in** (doc; TG1, TG2): `tm_min <= 20` gives 11 minutes against the row's `length` 10. R3 copies 11.
10. **Hour 6 is in** (doc; TG6): "6 PM to 6 AM" in the comment, hours 0-6 in the test: 13 windows a night, as the show (core
    note 3).
11. **`localtime()` shared buffer** (trivial): the world thread only (`GE:628-640`); `localtime_r` when the code moves.
12. **The id lives in two places after the move** (doc): the core's enum for `FireworksShow::Disable` and the module's copy; a
    comment at both ends names the other.

Core note 4 (not counted): **the `Disable` coupling is dead in play** and starts 39 at minutes 0-9, which the goblets' own pass
undoes (9.3). Fix, if wanted: start only at minutes 10-19, or drop it (the goblets' pass starts them anyway).

The read's "the merged rows twin would leave the scheduler in the core and carry only the data rows" holds only without the
move; with "C++ and rows" decided the C++ leaves the core and R3 must carry the window (above).

### 9.9 Open checks and lab notes

- 6.9 (the lab, read-only): `.event info 39` output and whether `go+` / `go-` lines carry the guid (the per-unit counts at the stand).
- 6.10: the Reveler guids listed under both 34 and 38 (spawned once when both run; harmless while only one runs).
- 6.11: the overlay's restart time on i1 and i3 (the cards' 17:08 start assumes a world up by 17:05).
- Lab: event 152 (02:00-03:00) is outside the overlay's hours; fx-goblets-off avoids it.

### 9.10 Counts of the reopening

20 mechanic rows: M 9, E 7, U 4 (all 9 M read by the three cards). D: 8 new (D14-D21: equal on both 4, accepted 4). Module
defects: 4 new (items 9-12: doc 3, trivial 1), core note 4. Rows defects: 1 new (R3 medium, ships with the move; package
`fx-rows-2`, ids 5502889-5502897). Core: the shared hook. Cards: 3 new, none starts an event; two need the lab overlay of
`game_event` 38 (i1 / i3).

## 10. Second pass (2026-11-23): the landed core hook and the event schedule

Opus 5.5, 2026-11-23, after section 9. The core pieces section 9 waited for landed on fork/1181dev **9f351f570**: the hook
`GameEventMgr::AddHardcodedEvent`, the table `game_event_schedule` and the conditions TIME_IN_HOUR 112, LOCAL_WEEK 113,
SPELL_COOLDOWN 114 and SAVED_VARIABLE_BEFORE_NOW 115. The module step has not happened: `HardcodedEvents.cpp` / `.h` are the same
on 9f351f570, 0172789d5 and this branch, so the `HE` / `HEh` lines of 9.1 hold (except the list line, 10.2). Section 9 stays as
written; **where the two differ, this section stands** (the move plan, R3, D14-D21, the card plan).

### 10.1 Sources

As `test-cases/Westfall/SHEET.md` 10.1 (`GE2`, `GEh2`, `Cnd2`, `Wd2`, `SM2`, `Cmd2` on fork/1181dev 9f351f570), plus:
- `Cnd2:1311-1325` TIME_IN_HOUR 112: the minute and second of the hour, both ends inclusive (validity `:2594-2608`); the AND -1 /
  OR -2 of two parts (`:275-286`; R3 writes binary ones only).
- `fsl` = `modules/mod-event-fireworks-show/src/mod_event_fireworks_show_loader.cpp` (22 lines): the module's `Enable` :15,
  `AddSC_event_fireworks()` :20.
- The core spec's table "Expressing the events": 39 = AND(OR(ACTIVE 34,
  ACTIVE 38), OR(LOCAL_TIME 18:00-23:59, LOCAL_TIME 00:00-06:59), TIME_IN_HOUR 10:00-20:59). Its module step names "Fireworks 6
  and Goblets 39" for this module (DECISIONS 12).

### 10.2 Corrections (to section 9 and to the read)

1. The list line is **`HE:1554`**, not `:1553` (9.1, 9.6); `LoadHardcodedEvents` spans `HE:1543-1555`. The first pass is
   `Wd2:2464` on 9f351f570 (9.6's `Wd:2463`).
2. **R3 of 9.7 is replaced** (10.5). 9.7's "why not one row" held for a `game_event` row; one `game_event_schedule` row now says
   all three parts of the window (parent, night hour, minutes 10-20), decided by its condition alone (`GE2:874-879`). With it the
   event itself is active only in the real window on both modes, so: **D15 and D21 vanish**; condition 113 and its 9 readers stay
   as they are (no re-point); the 386 spawn states are not needed; **the `fx_cards.py` edits of 9.7 are void** (fx-show and
   fx-horde keep 39 in their dirty-world premise, and G6 keeps reading `.event info 39`). Only G6's text changes: "not active after
   each stop" holds because the goblets' window starts at minute 10, not because `Disable` runs after a stop (9.3).
3. The read's "the rows twin cannot be one row, so the scheduler stays in the core" (team notes the port notes
   item 3) is obsolete for the same reason. Its "a core coupling argues for the merge" stays weak (9.3: a GM path).
4. 9.6 missed `GetNextUpdateDelay`'s default of a day (`GEh2:94`): the struct moved as it is would change on time only while the
   show or another event asks for short passes. Module item 13.
5. The core spec names the show (6) for the module step too; section 9 keeps it in core (D11). DECISIONS 12.

### 10.3 Mechanic rows, new and changed

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TG21 | `.event info 39` names the driver: with the module an owner other than `window/schedule` and `hardcoded 1`; without it `window/schedule; hardcoded 0; schedule 5502897/0`; before the move `<core>; hardcoded 1` | `GE2:145-242`, `Cmd2` | `game_event_schedule` 39 | the line, judged once the move has landed, recorded before | M | D14 | both |
| TG22 | the pass that brings the change: the module's own (at most 60 s apart, module item 13); on rows the schedule's at hh:mm:01 | module item 13, `GE2:915-918` | the same | TG1 / TG2's recorded seconds | E | D16 | (fx-goblets) |

Changed rows of 9.2: TG12 (113 = 39 active) is now equal on both, the readers unchanged; TG16 (`.event disable 6`) and TG17 (a GM
`.event start 39`) are equal (D18, D17); TG5's `.event info 39` is judged (39 not active on both modes), no longer only recorded;
TG8, TG9 and TG10 move from fx-goblet-take into fx-goblets (10.7). TG4 on rows: 39 off (the schedule's gate), no spawn state.

### 10.4 The move: what needs the hook, what is content only

| Piece | From | Lines | Goes to | Needs |
|---|---|---|---|---|
| `ToastingGoblets`: the comment, `Update`, `Enable`, `Disable`, `ShouldEnable` | `HE:521-568` | 48 | `modules/mod-event-fireworks-show/src/event_toasting_goblets.cpp` | the hook |
| the struct | `HEh:199-209` | 11 | the same file | the hook |
| `new ToastingGoblets()` and its name in the list | `HE:1551`, `:1554` | 1 removed, 1 edited | | the core edit of the same step |
| the enum value `EVENT_TOASTING_GOBLETS = 39` | `HEh:180` | stays | | `FireworksShow::Disable` names it (9.3); the module keeps its own copy of the id (item 12) |
| new: one `AddHardcodedEvent` call in the loader after `AddSC_event_fireworks()`, under the module's `Enable` (`fsl:15-21`); a `GetNextUpdateDelay` override (module item 13) | | about 8 | the module | the hook |
| **moved** | | **about 60 core lines** | | |
| R3: `hardcoded` 0 on 39, nine conditions, one schedule row (10.5) | | 11 rows | the fx rows package | content only (the table and the conditions exist on 9f351f570) |
| the 386 goblets, the Revelers, 113's readers, loot 180754, item 21267 | | unchanged | stay as rows | nothing (the same rows on both modes) |
| the two cards (10.7) | | | `test-cases/Fireworks-Show/` | content only: buildable now (the core drives both modes until the move) |

The alternative of DECISIONS 12 (the show too): `HE:463-519` (57 lines with `IsHourBeginning`) and `HEh:175-197` (23 lines, the
enum with it), so about 140 lines in all; the show's rows twin is R1's, which waits for its own core requests (C1, C2), so moving
the show now would leave rows worlds without a show.

**Ships as one** (the core spec's release order): R3, the module build that registers 39, and the core build without
`new ToastingGoblets()`. R3 before the core edit gives two drivers of 39 (the core's struct ignores the flag, `GE2:855-867`; both
read the same window, so the goblets look right, but two passes start and stop 39); the core edit without R3 leaves 39 at
`hardcoded` 1 with no driver on a module-off world (no goblets ever); the module before the core edit is refused (`<core>` owns
39, `GE2:176-196`). On Windows mangosd is rebuilt with the hook in its export list.

### 10.5 The rows twin R3 (replaces 9.7)

In the fx rows package, a new delta `fx-rows-2`, ids **5502889-5502897** (free in `sql/` and `modules/` of every fork branch; R1
uses up to 5502888). Binary AND / OR only. Plain values below; the generator writes its usual insert-if-absent shape and may
reuse an equal leaf R1 already holds (R1's ACTIVE_GAME_EVENT 34 is 5502803), then the ids below shift down:

```sql
-- the goblets' window: a parent (34 or 38), a night hour (18-06) and minutes 10-20, on the local clock
INSERT INTO `conditions` (`condition_entry`, `type`, `value1`, `value2`, `value3`, `value4`, `flags`) VALUES
(5502889, 12, 34, 0, 0, 0, 0),             -- event 34 active
(5502890, 12, 38, 0, 0, 0, 0),             -- event 38 active
(5502891, -2, 5502889, 5502890, 0, 0, 0),  -- a parent
(5502892, 53, 18, 0, 23, 59, 0),           -- 18:00-23:59
(5502893, 53, 0, 0, 6, 59, 0),             -- 00:00-06:59
(5502894, -2, 5502892, 5502893, 0, 0, 0),  -- a night hour
(5502895, 112, 10, 0, 20, 59, 0),          -- minutes 10:00-20:59 of the hour
(5502896, -1, 5502891, 5502894, 0, 0, 0),  -- a parent at a night hour
(5502897, -1, 5502896, 5502895, 0, 0, 0);  -- the window
INSERT INTO `game_event_schedule` (`event`, `condition_id`, `hold_condition_id`, `comment`) VALUES
(39, 5502897, 0, 'Toasting Goblets after the fireworks');
UPDATE `game_event` SET `hardcoded` = 0 WHERE `entry` = 39;
```

- 39's zero dates, occurrence 60 and length 10 stay: a scheduled event ignores them (`GE2:874-879`), the length is above 0
  (`GEh2:60`). No zero-date write.
- Every leaf needs no target, source or map (ACTIVE_GAME_EVENT, LOCAL_TIME, TIME_IN_HOUR), so `LoadScheduleConditions` keeps it.
  No LOCAL_WEEK, SPELL_COOLDOWN or SAVED_VARIABLE_BEFORE_NOW leaf and no hold condition: nothing in the C++ freezes 39.
- Minute 20 stays in (item 9, TIME_IN_HOUR's end inclusive); hour 6 stays in (item 10).
- The restore: `hardcoded` 1 on 39; the schedule row and the nine conditions deleted.
- The package gate must know `game_event_schedule` and the condition types 112-115 (the core spec's trt part) before R3 can pass.
- Post-check on i3 (under the overlay of 9.4): `.event info 39` prints `Driven by: window/schedule; hardcoded 0; schedule
  5502897/0`; 39 not active at 17:15 and at 18:05, active at 18:11, not active at 18:22. On i1 the same times with the module's
  owner and `hardcoded 1`.

### 10.6 Parity D (restates D14-D21; D22 new)

| D | What | C++ (the module) | Rows (R3 of 10.5) | Class |
|---|---|---|---|---|
| D14 | who drives 39 | the module's struct through the hook; the flag 1 in memory | the schedule row; flag 0 | equal on both by design; now readable (TG21) |
| D15 | `.event info 39` and condition 113 alone | active only in the real window | active only in the real window | **equal on both** (was accepted) |
| D16 | the moment of the start and the stop | the module's pass, at most 60 s after hh:10:00 / hh:21:00 | hh:10:01 / hh:21:01 | accepted (within one pass); equal to the second with module item 13's aligned delay |
| D17 | a GM `.event start 39` | undone by the module's next pass outside the window | undone by the next minute's pass | **equal on both** (was accepted) |
| D18 | `.event disable 6` under a parent at minutes 0-19 of a night hour | the show's `Disable` (core) starts 39; at minutes 0-9 the module's next pass stops it | the same start; at minutes 0-9 the next minute's pass stops it | **equal on both** (was accepted) |
| D19 | daylight saving | `localtime` | LOCAL_TIME reads `localtime` | equal on both |
| D20 | `module unload` | the hook drops 39 and puts flag 0 back (`SM2:277`) | the schedule from the next pass | equal on both by design (the code has landed) |
| D21 | 9.7's spawn states and re-pointed readers | | | **void** (not written, 10.2) |
| D22 | a partial apply (10.4) | | | equal only when the three pieces ship as one |

DECISIONS 10 (where the scheduler lives) holds as its default; DECISIONS 11 is unchanged.

### 10.7 Card plan (2 cards; replaces 9.5's three)

Single, mode-agnostic cards, prefix `fx-`, folder `Toasting-Goblets`; **lead faction: Alliance** (the stands chosen are Stormwind's;
the festival is in both factions' cities): **One** leads both. No card sends `.event start` / `.event stop` / `.event disable`
(D17, D18: the next pass undoes it on both modes). fx-goblet-take is merged into fx-goblets: One takes a goblet at the Stormwind
stand inside the same window, so the second lead, the Ironforge hop and the shared overlay hour of a second card go.

| Card | Lead | World | Window (local) | Reads | Est |
|---|---|---|---|---|---|
| fx-goblets | One | i1 and i3 under 9.4's overlay of 38 (i2 for i1 if busy) | 17:08-18:25 | Setup: 38 active and 34 not, `seen 15694 ` (TG15 premise), TG21; TG4, TG13 / TG14 negative at 17:10-17:19; TG3 at 18:00-18:09; TG1 at 18:10-18:12; TG8 at about 18:12, TG10 recorded; TG13, TG14 positive; TG9 at the take + 115-130 s; TG2 at 18:21-18:23; TG13 negative at 18:24 | 78 min |
| fx-goblets-off | One | any (i1, i2, i3, w1, w2; 34, 38 and 6 not active) | minutes 10:30-12:30 of any hour, not 02:00-03:00 | TG5; TG21; `.event info 39` not active (judged) | up to 60 min wait, 2 min read |

The overlay of 38 (9.4) stays: no card can bring a parent otherwise, and the alone-on-its-world rule for event 38 stands
(fx-goblets alone on its world for game_event 38, not with fx-show / fx-horde).

### 10.8 Card spec (for the Sonnet builder)

**Common Setup:** `.god on`; `.event 34`, `38`, `6`, `39` (the command's form: `.event info <id>` is refused; it stands for
`.event <id>` throughout this SHEET) (the premises below); TG21: the `Driven by:` line of `.event 39`, judged on every world as
exactly one driver (an owner with `hardcoded 1`: `<core>` before the move, the module's owner on a C++ world after it; or
`window/schedule; hardcoded 0; schedule 5502897/0` on a rows world), the line recorded. The server clock (`.server info`'s
`Server Time:`, to the second) against the window: outside it the card is cannot_judge, never red. The hop `.go xyz -8849.5 638.5 96.6` (between goblet 387569 at -8851.89, 643.2, 97.47 and
Reveler 202588 at -8847.58, 634.3, 95.64; |dz| checked), `.gm off`, 2 s, the reads, `.gm visible on` after them. `forbid_err`
from the Setup.

- **fx-goblets (One):** premises 38 active, 34 not, `seen 15694 ` within 15 yd. Day hour (`until` 17:10:30, window
  17:10:30-17:19:30): TG4 `F go+ 180754 `; One targets 202588, `DoEmote("KISS")`, TG13 negative `F spell 25947 by 15694` in 3 s;
  the gossip opened by a click, TG14 negative (no "could use a kiss" in `GetGossipText()`). Show minutes (18:00:30-18:09:30):
  TG3 `F go+ 180754 `. Goblets (18:09:55-18:12:10): TG1, `go+ 180754 ` at least 20 units within 60 yd, the first one's seconds
  after 18:10:00 recorded (TG22). Take (by 18:13): One walks to 387569 and uses it; TG8, the bag count of 21267 up by exactly 1
  and `go- ` of 387569 within 3 s; TG10, `spell 26008 by` One on one use of the item, recorded. The kiss and the gossip again:
  TG13, TG14 positive. TG9: a fresh `go+ ` of 387569 at the take + 115-130 s. Stop (18:20:55-18:23:10): TG2 `go- 180754 `, the
  seconds recorded. At 18:24: the kiss once more, TG13 negative.
- **fx-goblets-off (One):** premises 34, 38 and 6 not active; wait (`until`, up to 60 min) for minute 10:30 of the next hour,
  skipping 02:00-03:00. TG5: `F go+ 180754 ` for 120 s at the stand. Then `.event info 39`: not active, judged on both modes.
- `depends` = `core:src/game/HardcodedEvents.cpp`, `core:src/game/GameEventMgr.cpp`, `core:modules/mod-event-fireworks-show/`,
  `rows:<stamp of fx-rows-2>`, `trt:crates/trt/`.
- **Expected:** green today on every world (the core drives 39 on both modes; TG21 recorded as `<core>`). After the move: green on
  the C++ and the rows worlds with the same clauses; TG21's text differs by mode by design.
- **Split:** fx-goblets may be cut at 18:00 as 9.5 says; the overlay is shared, so the cut costs no extra restart.

### 10.9 Open checks (the lab, read-only)

- 6.12: on i1, i2, i3, w1 and w2: `SHOW TABLES LIKE 'game_event_schedule'` and the core build's commit (9f351f570 or later);
  `.event info 39` prints a `Driven by:` line.
- 6.13: `SELECT * FROM conditions WHERE condition_entry BETWEEN 5502889 AND 5502897` and `SELECT * FROM game_event_schedule WHERE
  event = 39`: empty on every world.
- 6.14: `SELECT entry, hardcoded, disabled FROM game_event WHERE entry = 39`: 1 / 0 on every world; and whether R1's equal leaves
  (ACTIVE_GAME_EVENT 34, 38; LOCAL_TIME 18-23, 0-6) are on the world, so R3 reuses them.
- 6.9-6.11 of 9.9 stand.

### 10.10 Old cards

Searched trt `Claude outputs/karty/test/*.toml` (430 flat cards) for Goblet, Toasting, the object 180754, the item 21267, the
Revelers' kiss and `.event start` / `stop` / `info 39`; and every `test-cases/**` file on this branch except the Westfall,
Fireworks-Show and Darkmoon-Faire SHEETs: **no hit**. No retire candidate.

### 10.11 Module items (new)

13. (low, the module step) The moved struct overrides `GetNextUpdateDelay` with the seconds to the next minute (`60 - now % 60`,
    as the schedule's pass, `GE2:915-918`); with the default day the start at minute 10 waits for whatever other event asks for a
    pass (correction 4).

### 10.12 Coverage and the gaps checklist (the two cards)

| Card | Rows |
|---|---|
| fx-goblets | TG1, TG2, TG3, TG4, TG8, TG9, TG13, TG14, TG21 (TG10, TG15, TG22 recorded or premise) |
| fx-goblets-off | TG5, TG21 |

All 10 M rows of 9.2 and 10.3 are read.

| # | Question | Answer |
|---|---|---|
| 1 | can a check fall? | yes: goblets outside the window or none inside it are red on any world; a module-off world with the core edit and without R3 has no goblets (red) |
| 2 | GM-only setup? | the hop and the lab’s overlay of 38; no `.event` command |
| 3 | reachable places? | the Stormwind stand; one `.go xyz` |
| 4 | which world? | TG21 names the driver; the overlay only on i1 / i3 |
| 5 | shortcuts? | none: the take is a played use, the kiss a played emote |
| 6 | anchored? | on the passes (`go+` / `go-` in their windows), the seconds recorded |
| 7 | scaled? | the parent's day is the overlay (the lab’s lab row, restored after); the goblets' own hours are real |
| 8 | what is not seen? | the goblet's look; the Toast's look (TG10 recorded) |
| 9 | console? | `forbid_err` from the Setup; 02:00-03:00 avoided |
| 10 | stale? | `depends` above |
| 11 | setup work? | the hop only |
| 12 | faction? | Alliance: One |

### 10.13 Counts of the second pass

Mechanic rows of the reopening: 22 (TG1-TG22): **M 10, E 8, U 4** (TG21 M, TG22 E added), all 10 M read by the two cards. D14-D22:
equal on both 6 (D14, D15, D17, D18, D19, D20), accepted 1 (D16), void 1 (D21), release rule 1 (D22); none open. Module items: 1
new (13, low). Rows: R3 = 9 conditions, 1 schedule row and 1 UPDATE (ids 5502889-5502897), ships with the move; the 386 spawn
states and the 9 re-pointed readers of 9.7 are dropped. Core: nothing more. Moved core lines: about 60, all needing the hook;
content only: R3 (applied with the move) and the two cards (buildable now). Open checks: 3 new (6.12-6.14). Old cards: none.
Cards: 2 (fx-goblets, fx-goblets-off).

## DECISIONS (for the reviewer; the default first)

1. The clock wait.
   - Default: the card waits in its Setup for its minute window (up to 60 min on the lab clock), margins of a minute around the
     client's minute.
   - Alternative: the dispatcher starts fx-show at hh:10-hh:50 and fx-horde at hh:55-hh:59 (no long wait in the card).
2. Two cards or one.
   - Default: two (fx-show One, fx-horde Orko), by the lead faction rule.
   - Alternative: one card with the Horde cities read under `.gm on` by One (shorter, against the rule).
3. R1's core requests.
   - Default: R1 waits for C1 and C2 (the core path) and then copies the C++ to the second.
   - Alternative: R1 today with the helper creature (no C1) and per-hour LOCAL_TIME rows (no C2), D2 / D3 as `expect_fail`
     bridges, ids into the overflow 5502901-5502999.
4. The New Year bang (item 2).
   - Default: record it; R1 copies it as written (00:10:30, 6 active).
   - Alternative: fix the module (00:09:30, gated on 34) and R1 the same.
5. The rotation (item 7, D5).
   - Default: fix the module to rotation 0 (upright at the list's facing), which the rows summon already gives; no core request.
   - Alternative: keep the random tilt and file C3.
6. The zone gaps (item 6, F8).
   - Default: 6.2 first; if confirmed, a module defect R1 copies (no row for those speakers).
   - Alternative: fix the module (add Elwynn 12 / Mulgore 215, or key by the speaker) and R1 rows for all 25.
7. Event 41's date (R2).
   - Default: a note (world rows, not the module's).
   - Alternative: a world update to July 4.
8. The opening and stop cheers (items 1, 3).
   - Default: record; R1 copies both.
   - Alternative: fix both in the module (cheer on the first fire, the stop cheer at hh:09:59) and R1 the same.
9. How the goblet cards reach a parent night (section 9.4).
   - Default: the lab overlay of `game_event` 38 (17:05-18:30 on the run day) on i1 and i3, two restarts by the lab, the cards alone
     on their world for event 38.
   - Alternative: the real nights on the line (34 Jan 1-2 2027, 38 Feb 8-9 2027): no overlay, every world, the first green in 39
     days.
10. Where the goblets' scheduler lives (9.6).
   - Default: in this module through the shared core hook ("C++ and rows" decided); R3 carries the window; the show's
     scheduler stays in core (D11).
   - Alternative: leave `ToastingGoblets` in core beside `FireworksShow`: no hook use, no R3 (the core drives 39 on both modes, so
     parity holds today), the module gets only the three cards; about 62 core lines stay. Cheaper, against the decision's letter.
11. The `Disable` coupling (core note 4).
   - Default: a note (GM path only; the goblets' pass corrects it within 2 min).
   - Alternative: a core fix to start 39 only at minutes 10-19, or drop the start.

12. The show's scheduler (10.4, the core spec's "Fireworks 6 and Goblets 39").
   - Default: move only the goblets (39) now; the show (6) stays in core until R1's core requests (C1, C2) land, then moves with
     R1 in one step (no rows world is left without a show).
   - Alternative: move both now (about 140 core lines), the show's rows twin then a hard prerequisite of the same release.
13. One goblet card or two (10.7).
   - Default: two (fx-goblets with the take, fx-goblets-off), One leads both.
   - Alternative: 9.5's three (the take as fx-goblet-take by Pali at Ironforge).

## Counts

40 mechanic rows: M 19, E 14, U 7. All 19 M are read by a card.

| Class | Rows |
|---|---|
| M (19) | W2, S1, S2, T1, T2, T4, T5, F1, F3, F4, F6, C1, C2, C3, G3, G6, G7, G10, G11 |
| E (14) | W1, S3, S4, S5, S6, T6, T8, T9, F5, F7, G1, G5, G8, G9 |
| U (7) | S7, T3, T7, F2, F8, G2, G4 |

D: 13:

| Class | Count | D |
|---|---|---|
| open | 4 | D2, D5, D6, D8 |
| rows wrong | 2 | D1, D3 |
| accepted | 1 | D4 |
| equal on both | 6 | D7, D9, D10, D11, D12, D13 |

Module defects: 8 items: medium 1 (item 2), low 4 (items 1, 3, 4, 5), open 1 (item 6), doc 2 (items 7, 8); plus three core notes
(not counted). No dangling-pointer risk. Rows defects: 2 (R1 high, R2 low and not the module's). Rows wip: **needed** (R1, one
package `fx-rows`, ids 5502801-5502899, no quest scripts; core requests C1 summon entry from object data, C2 time-of-hour
condition).

Old cards: none of the module's (section 2).

Open checks: 8 (6.1-6.8).

New cards: 2:

| Folder | Cards | Lead |
|---|---|---|
| `Alliance` | fx-show | One |
| `Horde` | fx-horde | Orko |

**With the reopening of 2026-11-23 (section 9):** 60 mechanic rows: M 28, E 21, U 11 (the 40 above plus TG1-TG20: M 9, E 7, U 4).

| Class | Rows added |
|---|---|
| M (9) | TG1, TG2, TG3, TG4, TG5, TG8, TG9, TG13, TG14 |
| E (7) | TG6, TG7, TG10, TG12, TG15, TG18, TG19 |
| U (4) | TG11, TG16, TG17, TG20 |

D: 21 (open 4; rows wrong 2; accepted 5: D4, D15, D16, D17, D18; equal on both 10: D7, D9-D14, D19, D20, D21). Module defects:
12 items (medium 1, low 4, open 1, doc 5, trivial 1) plus four core notes. Rows defects: 3 (R1 high; R2 low, not the module's;
R3 medium, ships with the move, package `fx-rows-2`, ids 5502889-5502897). Core hook: the shared `AddHardcodedEvent`
(`test-cases/Westfall/SHEET.md` 9.6). Open checks: 11 (6.1-6.11). G6 and the fx Setup's event-39 premise change with R3 (9.7).

New cards of the reopening: 3, none starts an event:

| Folder | Cards | Lead |
|---|---|---|
| `Toasting-Goblets` | fx-goblets (overlay of 38, i1 / i3) | One |
| `Toasting-Goblets` | fx-goblet-take (overlay of 38, i1 / i3) | Pali |
| `Toasting-Goblets` | fx-goblets-off (no overlay, any world) | One |

**With the second pass of 2026-11-23 (section 10):** the reopening's rows 22 (M 10, E 8, U 4; TG21 M and TG22 E added), all 10
M read. D14-D22: equal on both 6 (D14, D15, D17, D18, D19, D20), accepted 1 (D16), void 1 (D21), release rule 1 (D22). Module
defects: 13 items (item 13 low added). Rows defects: R3 rewritten as one schedule row (9 conditions, ids 5502889-5502897, ships
with the move); the spawn states, the re-pointed readers and the `fx_cards.py` edits of 9.7 are dropped. Core: the hook and the
schedule have landed (fork/1181dev 9f351f570); about 60 core lines move. Open checks: 14 (6.1-6.14). Old cards: none for the
goblets.

New cards of the reopening, replacing the three above: 2, none starts an event:

| Folder | Cards | Lead |
|---|---|---|
| `Toasting-Goblets` | fx-goblets (overlay of 38, i1 / i3; the take included) | One |
| `Toasting-Goblets` | fx-goblets-off (no overlay, any world) | One |
