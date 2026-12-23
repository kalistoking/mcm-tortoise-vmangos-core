# Scourge Invasion (map 0 Stormwind City, map 0 Undercity): the audit sheet

Opus 5.5 (the coverage check of the event module). Same structure as `test-cases/Elemental-Invasions/SHEET.md` (an event with
`game_event` rows), `test-cases/Bloody-Coins/SHEET.md`, `test-cases/Nerubian-Overseer/SHEET.md`, `test-cases/Snowball/SHEET.md`,
`test-cases/Lord-Kazzak/SHEET.md` and the zone sheets `test-cases/Moonglade/SHEET.md` and `test-cases/Silithus/SHEET.md`. The
owner’s rule: an event is done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the
rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong). This is an EVENT (board decision
a ruling), not a world boss module. Row ids (P1, A4, F2 ...) are cited in the quotes of the cards to be generated; D-numbers are the
parity differences of section 1.9.

It covers the whole module `modules/mod-event-scourge-invasion` (one file, 556 lines): **five registered names**, all registered,
in five AI structs on one base (`sie:525-554`):
- `npc_flameshocker_spawn_point` (`npc_flameshocker_spawn_pointAI`) on the invisible point 20100, and `npc_horror_pallid_spawn_point`
  (`npc_horror_pallid_spawn_pointAI`) on the point 20099: each keeps one living monster at its spot, checked on a timer, and
  removes it when the point itself leaves the world (`sie:50-125`).
- `npc_flameshocker` (`FlameshockerAI`) on Flameshocker 16383 and `npc_pallid_horror` (`PallidHorrorAI`) on Pallid Horror 16394
  and Patchwork Terror 16382, both on the base `ScourgeInvasion_RandomAttackerAI` (`sie:196-360`, not registered itself: a base
  class, not dead code). The base walks the city from waypoint creature 20101 to waypoint creature 20101, pulls every city guard
  within 30 yd onto itself every 2 s, never attacks a player by itself, and on a guard's first hit may yell and summon 0-3 garrison
  guards. The flameshocker casts Flameshocker's Touch and Revenge on timers; the horror comes with four flameshockers, the Aura of
  Fear, a yell, and at its death a necrotic crystal (`sie:363-483`).
- `npc_faint_necrotic_crystal` (`QuestGiverCrystalAI` and a gossip hook) on Cracked Necrotic Crystal 16431 (Stormwind, quest 9292)
  and Faint Necrotic Crystal 16531 (Undercity, quest 9310): the quest page on a click, and its own death 30 s after it came
  (`sie:490-523`).

**The module never starts or ends anything by itself.** It acts only through the creatures that `game_event` **129** "Scourge
Invasion - Phase 2 - Invasion Stormwind" and **130** "... Invasion Undercity" spawn (`gec`). Both have start and end 0000-00-00,
so their window never opens by itself (`GE:40-45`): on every world today the cities are attacked only while a GM has typed
`.event start 129` or `130`. **A `.event stop` of 129 or 130 does not stick** (core note 1, 8.2): their length (999999999 min) is
longer than their occurrence (525600 min), so after an overwrite start and stop the window check still holds and the next
game-event pass (every one to two minutes on the line, driven by event 160) starts the event again; only a restart (or
`.event disable`, which writes the world DB) ends it for good. The quest enders Lieutenant Orrin 16478 and Lieutenant Rukag 16494
are not the module's either: they stand only while event **80** runs (`gec`), which has the same window and the same stop.
The necropolises, shards and the rest of the Scourge Invasion (event 17, the core's hardcoded `ScourgeInvasionEvent`, disabled;
scripts in `mod-event-naxxramas`) are out of scope (section 1.11). No struct holds a creature or player pointer (every link is
an `ObjectGuid` or a guid set): no dangling-pointer risk.

**The sources.** Read as files on `fork/1181dev` (28e2bcd47; the module's last commit bfc12d0a1); no database was opened.
- `sie` = `modules/mod-event-scourge-invasion/src/event_scourge_invasion.cpp`: the enum `sie:14-48` (creatures 16394, 16382,
  16431, 16531, 16383, 20099, 20100, 20101; **unused**: 20102 `NPC_PREINVASION_SPAWNER`, 16437 and 16438; guards 68 and 5624;
  spells 28313, 28314, 28323, 28330, 28126; texts 12326, 12343, 12334, 12310, 12356, 12367; quests 9292, 9310), the flameshocker
  point `sie:50-83`, the pallid point `sie:91-125`, the waypoint check `sie:133-164`, the guards' check `sie:166-194`, the base
  `sie:196-360`, the flameshocker `sie:363-434`, the horror `sie:436-488`, the crystal `sie:490-523`, `AddSC` `sie:525-554`.
- `ldr` = `mod_event_scourge_invasion_loader.cpp` (option `mod-event-scourge-invasion.Enable`, default true; logs the registration
  or its absence); `cnf` = `conf/mod-event-scourge-invasion.conf.dist` (`Enable = 1`); `rdm` = the README (the code came from the
  core's `src/scripts/events/event_scourge_invasion.cpp`).
- `ct` = `creature_template` (base, then the refreshes in `sql/database_updates/world/20260510092659_world.sql:2243` and
  `20260518050203_world.sql:1612`, and `20260517045535_world.sql`, civilian = 1 on the crystals): 16383 Flameshocker 53-55 elite,
  28623-30503 hp, faction 1634, loot 16383, `script_name` `npc_flameshocker`; 16394 Pallid Horror and 16382 Patchwork Terror 60
  elite, 100716 hp, faction 1634, `npc_pallid_horror`; 16431 and 16531 3357 hp, faction 35, `npc_flags` 2 (quest giver), flags_extra
  2097154, `npc_faint_necrotic_crystal`; 20099 and 20100 faction 35, flags_extra 130 / 32898, leash 40, their scripts; 20101
  "Scourge Invasion Event" waypoint, no script; 20102, no script. `ai_name` is '' on every one: no EventAI, no `creature_spells`,
  no `conditions` today.
- `cr` = `sql/base/tw_world_creature.sql`: every point and waypoint has respawn 25 s and `spawn_flags` 1 (active). Stormwind: the
  pallid point guid 1242909 (-8500.55 925.267 72.05, the Cathedral's crypt level), ten flameshocker points (1242907, 1242908,
  1243126-1243133) at z 72-82 between -8532 and -8458 X, and 32 waypoints. Undercity: the pallid point 1243014 (1679.22 637.734
  11.41), four flameshocker points within 5 yd of it (1243015-1243018) and seventeen inside the city at z -1 to -85 (1243034,
  1243035, 1243092-1243099, 1243105-1243113), 45 waypoints. All guids lie in 1242867-1243134.
- `gec` = `game_event_creature`: the Stormwind spawns on event 129, the Undercity spawns on event 130; Orrin 16478 (guid 1242725,
  -8954.22 524.365 96.36) and Rukag 16494 (guid 1242727, 1737.11 239.345 62.68) on event 80 with 282 other creatures. No
  `game_event_gameobject`, `game_event_quest`, `game_event_creature_data` or `game_event_mail` row on 129 or 130.
- `ge` = `game_event` 129 and 130: start and end 0000-00-00, `occurence` 525600, `length` 999999999, holiday 0, not hardcoded, not
  disabled, `required_phase` 3 (the default `Progression.ContentPhase` 3, so both are valid). Event 80 the same; 81 (the instance
  bosses) the same; 17 "Scourge Invasion" hardcoded and disabled.
- `qt` = `quest_template` 9292 "Cracked Necrotic Crystal" (RequiredRaces 589, Alliance; SrcItem and ReqItem 22949 x1; reward choice
  23123 Blessed Wizard Oil or 23122 Consecrated Sharpening Stone; no XP, money or reputation; not repeatable) and 9310 "Faint
  Necrotic Crystal" (RequiredRaces 434, Horde; item 22950; the same rewards; OfferRewardText ''). `qr` = `creature_questrelation`
  16431-9292, 16531-9310; `qi` = `creature_involvedrelation` 16478-9292, 16494-9310. `qs` = `quest_start_scripts` /
  `quest_end_scripts`: no row for 9292 or 9310 (base and every update). `it` = `item_template` 22949, 22950 (class 12, max count
  1, bonding 4).
- `bt` = `broadcast_text`: 12310 "To arms! Scourge spotted in the Cathedral of Light!" (language 7), 12367 and 12356 "I just saw a
  Scourge! Kill it!", 12334 "Scourge in sewers! We need help!" (language 1), 12326 "Kel'Thuzad say to tell you... DIE!", 12343 "No
  worry, we find you.". The client is benilla: every text, page and speaker below is **unverified** until a first run reads it.
- `st` = `spell_template`: 28313 Aura of Fear (aura 23, every 10 s, triggers 28315: fear, aura 7, a radius around the horror);
  28314 Flameshocker's Touch (a stun, aura 12, plus effect 77 SCRIPT_EFFECT with no core handler; recovery 5000; short range);
  28323 Flameshocker's Revenge (an area stun around the caster, described as "on death"); 28330 and 28126 visuals.
- `lt` = `creature_loot_template` 16383 (`20260511053220_world.sql`): 12840 at 50 % (a condition), 22484 at 34.89 %, 22970-22977 at
  1 % each, reference 900353; the horrors have no loot. `ok` = `creature_onkill_reputation`: Argent Dawn (529) +5 up to Honored for
  16383, +50 up to Exalted for 16394 and 16382. `ft` = `faction_template` 1634: hostile to Undercity's faction and to the guards'
  templates (68 template 11, 5624 template 68, both level 55, flags_extra GUARD), not hostile to players, attackable by both
  factions.
- `GE` = `GameEventMgr.cpp`: `CheckOneGameEvent` `GE:40-45`, `NextCheck` `GE:47-71`, `StartEvent` `GE:73-106` (overwrite: start =
  now, end = start + `length` when end <= start), `StopEvent` `GE:108-130` (overwrite: start = now - `length` minutes), `EnableEvent`
  `GE:132-170` (writes `game_event.disabled` to the world DB), `Update` `GE:622-683`, `GameEventSpawn` `GE:728-790`,
  `GameEventUnspawn` `GE:805-` (`AddToRemoveListInMaps`). `Cmd` = `Commands.cpp`: `.event start` `Cmd:13012-13056` (refuses an
  active event, "already active"), `.event stop` `Cmd:13058-13095`, `.event disable` / `enable` `Cmd:13097-13175`, `.event info`
  `Cmd:12973-13010`.
- `TS` = `TemporarySummon.cpp` (MANUAL_DESPAWN never despawns by itself; CORPSE_DESPAWN unsummons when the corpse is gone;
  TIMED_DESPAWN_OUT_OF_COMBAT after 30 s out of combat). `Cr` = `Creature.cpp` (`RemoveFromWorld` calls the AI's
  `OnRemoveFromWorld`; `RemoveCorpse` calls `CorpseRemoved`; `AddObjectToRemoveList` on a DB creature removes it from the map with
  no respawn record). `Sel` = `CreatureAISelector.cpp` (a found script first, then `ai_name`, then the guard and default AIs).
  `SM` / `SC` = `ScriptMgr.h` / `ScriptCommands.cpp` (TEMP_SUMMON_CREATURE 10 with `unique_limit` / `unique_distance` counting the
  entry around the summoner, `SC:902-925`; MOVE_TO 3; SET_HOME_POSITION 34; ADD_THREAT 75; EXTEND_LEASH 157; the target types
  `SM:2536-2648`).

## 1. Inventory

### 1.1 Units, objects, texts (map 0)

| Entry | Name | Role | Script (C++) | Rows today |
|---|---|---|---|---|
| 20100 | (flameshocker spawn point) | keeps one flameshocker alive at its spot | `npc_flameshocker_spawn_point` | none: inert |
| 20099 | (pallid spawn point) | keeps one horror or terror alive at its spot | `npc_horror_pallid_spawn_point` | none: inert |
| 20101 | Scourge Invasion Event | a waypoint the attackers walk to | none (read by `sie:133-164`) | none |
| 16383 | Flameshocker | attacker, Touch and Revenge | `npc_flameshocker` | none: the default AI |
| 16394 / 16382 | Pallid Horror / Patchwork Terror | attacker, four escorts, fear, crystal at death | `npc_pallid_horror` | none: the default AI |
| 16431 / 16531 | Cracked / Faint Necrotic Crystal | quest giver 9292 / 9310, dies after 30 s | `npc_faint_necrotic_crystal` | the core's quest menu |
| 68 / 5624 | Stormwind City Guard / Undercity Guardian | the summoned garrison guards; the real city guards are any `IsGuard` | not the module's | their own AI |
| 16478 / 16494 | Lieutenant Orrin / Lieutenant Rukag | quest enders 9292 / 9310 (event 80) | not the module's | quest rows |
| 20102, 16437, 16438 | (pre-invasion spawner, trash) | **enum only, never used** (item 7) | none | none |

### 1.2 The way in

Stormwind: the attacks come below the Cathedral of Light (the pallid point at z 72 under the Cathedral Square, the flameshocker
points at z 72-82), the yell 12310 names the Cathedral. Undercity: the pallid point and four flameshocker points stand together at
1679 637 11 (its zone is open check 6.3), the other seventeen points in the city's lower levels (z -63 to -85, "Scourge in
sewers!"). A player walks in through the city; the card hops with `.go xyz` to open ground about 15 yd from its point (open check
6.4 picks it: one floor, no city guard within 40 yd unless the card is the guards' card).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader registers the five names (on) or logs that it is off | `ldr`, `cnf` | none | none: a server log line (6.1) | M | equal | none |
| W2 | the world proof: an attacker's AI class (`FlameshockerAI` / `PallidHorrorAI` on C++, `EventAI` on rows, the rows packages applied; the default AI on a rows world without them) | `sie:525-554`, `Sel` | `ct` (`ai_name` '') | `.npc aiinfo` on the first attacker (recorded) | M | D1 | every card |
| W3 | rows mode: the five `script_name`s find no script, so the points and the crystal get the default AI and do nothing | `Sel` | `ct` | none: reading (W2 shows it) | E | D1 | none |
| W4 | the module unloaded at run time: the existing AIs stay until the creature is made again | `ldr` | n/a | none: a console command | U | equal | none |

### 1.4 The spawn points, "P"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| P1 | a flameshocker point's first check 2-5 s after it spawns: summons 16383 at its own spot (MANUAL_DESPAWN, active) when its own monster is missing or dead | `sie:59-74` | none (R1) | the 16383 create within 1.5-6.4 s of the event start, within 2 yd of the point | M | D2 | sx-sw-flameshocker, sx-uc-horror |
| P2 | its later checks every 120-180 s (after a check, not after the death): a new 16383 only if its own one is dead or gone | `sie:65-73` | none (R1) | after the kill, the next 16383 create at the point inside the window of 5.1 | M | D3 | sx-sw-flameshocker |
| P3 | the pallid point's first check 12-30 s after it spawns: 16382 or 16394 drawn 50/50 (the draw made before the alive test), summoned at its spot | `sie:100-114` | none (R1) | a 16394 or 16382 create within 11.5-31.4 s of the start, within 2 yd | M | D2 | sx-sw-horror, sx-uc-horror |
| P4 | the pallid point's later checks every 15-17 min | `sie:111` | none (R1) | none: the same code shape as P2 (measured); a 17 min wait per card (DECISIONS 4) | E | D3 | none |
| P5 | a point leaving the world (the event stop) removes its living monster | `sie:76-81`, `sie:116-120`, `GE:805-` | none | the attackers `gone` within 3 s of `.event stop` | M | equal | every card |
| P6 | the points are active, faction 35, respawn 25 s, never fought: their grid stays loaded and their monsters walk and fight with no player near | `cr`, `ct` | `cr` | none: reading | E | equal | none |
| P7 | the places and counts: Stormwind 1 + 10 points and 32 waypoints, Undercity 1 + 21 points and 45 waypoints | `cr`, `gec` | `cr`, `gec` | the `seen` points at the start (recorded) | E | equal | none |
| P8 | the summons are active creatures: they keep walking out of every player's sight | `sie:71`, `sie:109` | n/a | none: reading | E | equal | none |

### 1.5 The attackers' common AI, "A" (`ScourgeInvasion_RandomAttackerAI`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| A1 | never attacks a player by itself (`MoveInLineOfSight` returns for players), though faction 1634 is attackable | `sie:216-219`, `ft` | `ft` (not hostile to players) | One stands 10 yd off for 10 s: no `target 16383 -> player` (a forbid with a `.gps` probe) | M | equal | sx-sw-flameshocker |
| A2 | helps a same-entry friend under attack only when the attacker stands **farther** than 20 yd (item 2) | `sie:221-226` | none | none: needs a second attacker at a set distance | U | D8 | none |
| A3 | every 2 s: a waypoint within 10 yd is marked visited, the home position is saved where it stands, the guards are pulled (A10) | `sie:253-262` | none (R1, core request C2) | none: reading (A4-A5 show it) | E | D4 | none |
| A4 | the walk's pick: among the unvisited waypoints 20101 in the 200 yd cell visit, the last one the check accepts (closer than every earlier accepted one, or within 50 yd with a 2 in 3 chance) | `sie:133-164`, `sie:228-243` | none (R1 cannot, C2) | the creature's next stop lies within 6.5 yd of a 20101 spawn (`cr`) | M | D4 | sx-sw-flameshocker |
| A5 | the move: a running path to a random point within 5 yd of the waypoint, home set there; the first pick 5 s after the creation, the next 2-15 s after each pick; none while moving to a point, going home or fighting | `sie:264-288` | none (R1, C2) | the first move within 4.5-6.4 s of the create; the next starts 2-16.4 s apart (recorded) | M | D4 | sx-sw-flameshocker |
| A6 | no unvisited waypoint left: the visited set is cleared | `sie:281-282` | none | none: reading | E | D4 | none |
| A7 | in a fight: the victim creature's leash is extended and the attacker melees | `sie:290-293` | R1: the default melee | swings on One (`in` wire) | M | equal | sx-sw-flameshocker |
| A8 | being hit: attacks back (`EnterCombat`) | `sie:302-307` | default AI | `target 16383 -> player` within 1.5 s of One's first swing | M | equal | every fight card |
| A9 | the home saved every 2 s, in a fight too: the attacker never runs back to its spot | `sie:259` | none (R1 SET_HOME_POSITION) | none: reading; the fight cards see no evade | E | D4 | none |
| A10 | the guards' pull: every living guard (`IsGuard`) level 40 or more within 30 yd, in line of sight or within 7 yd of height, gets 1 threat on the attacker and an extended leash, **with no faction check** | `sie:166-194`, `sie:249-251` | the guards' own aggro only (C3) | a guard's `target <guard> -> 16383` within 2.7 s of the attacker coming within 30 yd of it, the distance recorded | M | D5 | sx-sw-guards |
| A11 | a real guard's first fight: the Alliance (X < -7900) or Horde yell (12310 or 12367 / 12334 or 12356, kept 1 in 11) and, half the time, 0-3 garrison guards 68 / 5624 at the guard (TIMED_DESPAWN_OUT_OF_COMBAT 30 s) attacking the attacker | `sie:308-352` | none (R1) | the yell and the 68 creates recorded (random, not judged) | U | D6 | sx-sw-guards (recorded) |
| A12 | the attacker leaving the world (its corpse removed, its point or its horror removed, the event stopped) **removes every real guard it fought that is out of combat**, with no respawn (item 1) | `sie:353-359`, `Cr` | none (R1 does not copy it) | the fought guards' guids from A10, each `gone` or not at the stop (recorded, not expect-failed) | M | D7 | sx-sw-guards |
| A13 | the corpse removed: `DeleteLater` (the summon is gone, its point fills the slot at its next check) | `sie:298-301`, `Cr` | none (R1: the summon's own despawn) | the corpse `gone` (recorded) | E | equal | none |
| A14 | the faction 1634 and the Argent Dawn reputation on a kill | `ft`, `ok` | `ft`, `ok` | see F9, H7 | E | equal | none |

### 1.6 The flameshocker, "F" (`FlameshockerAI`, 16383)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| F1 | the visual 28330 on every reset | `sie:378-381` | none (R1) | `.list auras` on it: 28330 | M | D2 | sx-sw-flameshocker |
| F2 | Flameshocker's Touch 28314 on the victim: first 5 s after it has a victim, then every 5-10 s; a plain `CastSpell` (re-armed whatever the result) | `sie:409-415`, `st` | none (R1: an in-combat timer) | first cast 4.5-6.85 s from the pull, two repeats 4.5-11.35 s apart | M | D2 | sx-sw-flameshocker |
| F3 | Touch stuns; its script effect has no core handler, so no damage part (item 4) | `st` | `st` | One's stun debuff (`UnitDebuff`) at the cast; no damage line from 28314 (recorded) | M | equal | sx-sw-flameshocker |
| F4 | Flameshocker's Revenge 28323 (an area stun around itself, described "on death"): only while under 50 % health, its timer counting only then: first 2 s after the drop, then every 12-15 s (item 3) | `sie:417-427`, `st` | none (R1: a health event and a timer) | first cast 1.5-3.85 s after the creature reads under 50 %, one repeat 11.5-16.35 s later; a cast due in the update that casts Touch is lost and the next comes 12-15 s later (item 9), so a Touch at One stands in its window and the Revenge must follow within 32 s of the first | M | D2 | sx-sw-flameshocker |
| F5 | the timers count only while it has a victim, and a reset does not re-arm them (Reset only adds the aura) | `sie:369-371`, `sie:388-409` | R1: EventAI timers re-arm on each combat | none: reading | E | D9 | none |
| F6 | an escort (informed by its horror): no walk of its own; follows the horror within 5 yd; attacks the horror's victim | `sie:383-403` | none (R1) | the four escorts within 7 yd of the horror while it walks; their `target 16383 -> player` within 2.7 s of the horror's | M | D2 | sx-sw-horror |
| F7 | the horror dead or gone: the escort walks by itself (A4) | `sie:396-406` | none (R1) | the escorts' moves after the horror's death (recorded) | M | D4 | sx-sw-horror |
| F8 | the loot of 16383 | `lt` | `lt` | the loot window opens; the items recorded (random) | M | equal | sx-sw-flameshocker |
| F9 | Argent Dawn +5 (up to Honored) | `ok` | `ok` | `GetFactionInfo` Argent Dawn before and after: + 5 | M | equal | sx-sw-flameshocker |
| F10 | level 53-55 elite, 28623-30503 health, faction 1634 | `ct` | `ct` | `UnitLevel`, `UnitHealthMax` recorded | E | equal | none |

### 1.7 The horror, "H" (`PallidHorrorAI`, 16394 and 16382)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| H1 | four flameshockers 16383 summoned at its spot when its AI is made (MANUAL_DESPAWN, active), each told the horror's guid | `sie:440-446` | none (R1) | four 16383 creates within 0.5 s of the horror's, within 3 yd of it | M | D2 | sx-sw-horror, sx-uc-horror |
| H2 | the purple visual 28126 and the Aura of Fear 28313 on every reset | `sie:460-464` | none (R1) | `.list auras` on it: 28126, 28313 | M | D2 | sx-sw-horror |
| H3 | the Aura of Fear: every 10 s a fear 28315 around it | `st` | `st` (once the aura is on) | One feared (`UnitDebuff` 28315) inside 10 yd, the casts 8.65-11.35 s apart | M | D2 | sx-sw-horror |
| H4 | a yell at its making, 12326 or 12343 (50/50), sent from the AI's constructor **before the creature is in the map** (item 5) | `sie:447-455`, `bt` | none (R1) | the yell line within 0.5 s of the create (judged; 7.2) | M | D2 | sx-sw-horror |
| H5 | it leaving the world removes its four escorts, then A12 | `sie:466-472` | none (R1, C4) | the escorts still alive `gone` within 1 s of the horror's corpse leaving, or at the stop | M | D10 | sx-sw-horror |
| H6 | its death: in zone 1519 (Stormwind City) Cracked Necrotic Crystal 16431, elsewhere Faint Necrotic Crystal 16531, at the corpse (CORPSE_DESPAWN); the Aura of Fear removed | `sie:474-482` | none (R1) | the crystal create within 1 s of the "dies" line, within 2 yd; 16431 in Stormwind, 16531 at Undercity | M | D2 | sx-sw-horror, sx-uc-horror |
| H7 | no loot; Argent Dawn +50 (up to Exalted) | `lt`, `ok` | `lt`, `ok` | the corpse not lootable; `GetFactionInfo` + 50 | M | equal | sx-sw-horror |
| H8 | the walk and the guards: the base (A3-A13) | `sie:436` | as A | see A | E | D4 | none |
| H9 | level 60 elite, 100716 health, faction 1634; 16382 inhabits the ground | `ct` | `ct` | recorded | E | equal | none |

### 1.8 The crystal and its quest, "C"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| C1 | the crystal kills itself 30 s after its AI is made | `sie:490-506` | none (R1: a 30 s timer) | its "dies" line 29.5-31.4 s after its create | M | D2 | sx-sw-horror, sx-uc-horror |
| C2 | a click: the quest's details page with an accept button, if the quest is not complete and can be taken; the hook returns true, so nothing else opens | `sie:513-523` | the core's quest menu: one quest, the same details page | the details page of 9292 (`QUEST_DETAIL`, the title recorded, unverified) | M | equal | sx-sw-horror, sx-uc-horror |
| C3 | the starter rows and the races: 9292 Alliance, 9310 Horde | `qr`, `qt` | `qr`, `qt` | the accept | M | equal | sx-sw-horror, sx-uc-horror |
| C4 | the accept gives the source item 22949 / 22950, which is the required item: the quest is complete at once | `qt`, `it` | `qt`, `it` | the item in the bags; `.quest status 9292` complete | M | equal | sx-sw-horror, sx-uc-horror |
| C5 | a second click with the quest in the log: nothing opens (C++); the core's menu shows the crystal's greeting page (rows) | `sie:513-523` | the core's empty menu | no `GOSSIP_SHOW` / `QUEST_DETAIL` within 3 s (C++); on rows a greeting page (D11) | M | D11 | sx-sw-horror |
| C6 | a player who cannot take it (the other faction, or already rewarded): nothing (C++), the greeting page (rows) | `sie:513-523` | the core | none: needs a second character of the other faction at the crystal | U | D11 | none |
| C7 | the turn-in at Orrin 16478 (Stormwind) / Rukag 16494 (Undercity), event 80: the reward choice 23123 or 23122, no XP, money or reputation | `qi`, `qt`, `gec` | the same rows | the reward item in the bags | M | equal | sx-sw-horror, sx-uc-horror |
| C8 | the corpse goes when its corpse time ends (CORPSE_DESPAWN) | `TS` | n/a | none: reading | E | equal | none |
| C9 | faction 35, civilian: not attackable, gives no honor | `ct` | `ct` | none: reading | E | equal | none |
| C10 | not repeatable: a later crystal gives nothing to a rewarded player | `qt` | `qt` | none: reading | E | equal | none |
| C11 | no quest start or end script on 9292 / 9310 | `qs` | `qs` | none: reading | E | equal | none |

### 1.9 The events, "G"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| G1 | 129 and 130 never start or stop by themselves: start and end 0000-00-00 (`GE:40-45`); not hardcoded, so no core world event drives them | `GE` | `ge` | none: reading; the Setup's `.event info` reads "not active" | E | equal | none |
| G2 | `.event start 129` spawns 1 + 10 points and 32 waypoints (130: 1 + 21 and 45); the stop removes them (`AddToRemoveListInMaps`) | `GE:728-` , `GE:805-` | `gec` | the points `seen` within 3 s of the start; `gone` within 3 s of the stop | M | equal | every card |
| G3 | `.event start` of an active event is refused ("already active") | `Cmd:13012-13056` | the same | the Setup's premise (`.event info` not active) | E | equal | none |
| G4 | `.event stop` of 129 / 130 / 80 does not stick: the next game-event pass starts it again (core note 1) | `GE:40-45`, `GE:108-130`, `GE:622-683` | the same | `.event info 129` 150 s after the stop (recorded, the Restore's last read) | M | equal | every card |
| G5 | a restart ends a running 129 / 130 (the window is closed again from the DB); the module keeps nothing saved (no variables, no `game_event_status` read) | `GE`, `sie` | the same | none: reading | E | equal | none |
| G6 | `required_phase` 3 with the default content phase 3 | `ge` | `ge` | none: open check 6.2 | E | equal | none |
| G7 | event 80 holds the quest enders (and 282 creatures of the low-level skeleton event, not the module's) | `gec` | `gec` | the ender `seen` after `.event start 80` | M | equal | sx-sw-horror, sx-uc-horror |
| G8 | no `game_event_quest`, `_gameobject`, `_creature_data` or `_mail` row on 129 / 130 | `gec` | `gec` | none: reading | E | equal | none |

**The event in the lab** (the brief's questions):
- **Start and stop.** A Stormwind card starts 129 in its Setup and stops it in its Restore; the Undercity card 130; the two quest
  cards also 80 (for the ender). No card starts 17 (disabled) or 81.
- **Already running.** `.event start` refuses an active event: the Setup reads `.event info 129` first; "active" is a failed
  premise (cannot_judge, the world is not clean: attackers may stand anywhere and guards may be gone, A12). The Restore still
  stops it.
- **Stopped mid-card.** A GM stop or a restart removes the points and their monsters (P5) and, with them, the guards they fought
  (A12); the card fails its next check that needs an attacker and its Restore runs as written.
- **By itself.** The window can never start 129 / 130 / 80 during a run (G1); but it **does restart them** after a `.event stop`
  (G4): the Restore's stop holds only until the next game-event pass, one to two minutes later.
- **Nothing left running.** Until core request C1 lands, a `.event stop` is not enough (DECISIONS 1): the default Restore ends
  with `.event stop`, reads `.event info` 150 s later and, if the event is active again, records it and stops it a second time;
  the run's verdict names the world for a restart by the lab after the card set. What the module leaves: no variables; the corpses of
  killed attackers until their corpse time; the city guards removed by A12 (back only with their grid's reload or a restart,
  item 1); the garrison guards of A11 despawn 30 s out of combat by themselves.

### 1.10 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the AIs | the five scripts | the default AI: the points and waypoints inert, no attacker ever comes | **rows wrong** (R1) | W2, W3 |
| D2 | the summons, auras, casts, yell, crystal and its death | the C++ timers and summons | none | **rows wrong** (R1) | P1, P3, F1, F2, F4, F6, H1-H4, H6, C1 |
| D3 | "my own monster" at each point | one alive per point, by guid | R1: `unique_limit` counts every living 16383 around the point, escorts and walkers that came by too | **open** (core request C4, or accept: DECISIONS 3) | P2, P4 |
| D4 | the walk | the nearest unvisited waypoint, home set at each stop | R1 cannot remember visited waypoints; a random 20101 within 50 yd at best | **open** (core request C2) | A3-A6, A9, F7, H8 |
| D5 | the guards' pull | every guard within 30 yd, by line of sight or 7 yd height, every 2 s, no faction check | the guards' own aggro radius and faction only | **open** (core request C3) | A10 |
| D6 | the garrison yell and summons | random (1 in 11; half, 0-3) | R1: an aggro event on a guard's hit cannot tell a guard from a player without a condition per hit | **open** (a wip check: a condition on the attacker's victim being a guard) | A11 (U) |
| D7 | the city guards removed with the attacker (item 1) | removed | R1 does not copy it | **module wrong** (fix the module, DECISIONS 2) | A12 |
| D8 | the help of a friend (item 2) | only beyond 20 yd | R1 none, or a call for help within 20 yd once the module is fixed | **module wrong** (item 2) | A2 (U) |
| D9 | a reset's timers | not re-armed | re-armed on each combat (EventAI) | **accepted** (a re-pull after an evade is not in a card; attackers save home and never evade, A9) | F5 (E) |
| D10 | the escorts leave with the horror | removed by guid | R1: no "my summons" target; the escorts would stay and walk | **open** (core request C4) | H5 |
| D11 | the crystal when the quest cannot be taken | nothing opens | the core's greeting page | **open** (the module is the odd one: DECISIONS 5) | C5, C6 |
| D12 | R1's rows on a C++ world | the scripts answer first | inert (1.12) | **equal on both** by design | 1.12 |

### 1.11 Other Scourge Invasion content (not this module: out of scope)

| Content | Where it lives | Why out of scope |
|---|---|---|
| the necropolises, shards, Necrotic Shard and Damaged Necrotic Shard, the cultists, the zone attacks, the Argent Dawn invasion quests and rewards | event 17 "Scourge Invasion" (hardcoded, disabled: the core's `ScourgeInvasionEvent` `HE:570-1030`, 509 gameobjects); scripts `npc_necropolis_*`, `npc_necrotic_shard`, `npc_skeletal_trooper`, `npc_spectral_spirit` in `modules/mod-event-naxxramas` | the module never calls them |
| the instance bosses of the invasion | event 81 "Boss in instance activation" (Razorfen Downs, Shadowfang Keep spawns) | world rows, no module script |
| the low-level skeletons | event 80 (282 creatures besides the two enders) | world rows; the cards start 80 only for the enders (G7) |
| Argent Dawn reputation from the attackers | `creature_onkill_reputation` | rows on both modes (F9, H7) |

### 1.12 Under the loaded module (what R1's rows do on a C++ world)

| Rows (R1) | Acts on a C++ world? | Why |
|---|---|---|
| `ai_name` 'EventAI' on 20099, 20100, 16383, 16394, 16382, 16431, 16531 and their `creature_ai_events` | no | each keeps its `script_name`; the script is found first (`Sel`), so EventAI is never made |
| R1's `generic_scripts`, `creature_ai_scripts` and `conditions` | no | started only by the events above |
| no new spawn, no `game_event` change | n/a | the points and waypoints stay the line's |

Verdict: nothing doubles; a wip check on i1 proves it (`.npc aiinfo` on a point and an attacker shows the C++ class).

## 2. Existing cards (read)

No flat card (`Claude outputs/karty/test/*.toml`) and no `test-cases/**` card covers the module. Every hit of the grep (entries
16383, 16394, 16382, 16431, 16531, 20099-20101, "Flameshocker", "Pallid Horror", "Necrotic", "Scourge Invasion", "necropolis")
is another subject:

| Hit | What it is | Verdict |
|---|---|---|
| `a30p6m*` flat cards | the Naxxramas text "Necropolis Acolytes" (`mod-event-naxxramas` / Naxxramas) | keep: not this module |
| `kc-alarus` | 16431 as a spell id | keep: not this module |
| `test-cases/Razorfen-Downs/`, `test-cases/Shadowfang-Keep/SHEET.md` | event 81 "Scourge Invasion - Boss in instance activation" bosses | keep: world rows, not this module (1.11) |
| `test-cases/Zul-Farrak/zf_cards.py` | the number 20100 in another sense | keep: a number |
| `test-cases/INDEX.md` | alarus | keep |
| `test-cases/Undercity/SHEET.md` | waypoint 20101 guid 1243060 8.8 yd from Sylvanas, spawned only under event 130 | keep: an overlap note: a Sylvanas card must not run with sx-uc-horror (5) |

Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

| Class | Rows |
|---|---|
| E, the same code shape is measured elsewhere | P4 (P2), A6 (A4), H8 (A) |
| E, reading of rows that act on both modes | P6, P7, P8, A14, F10, H9, C8, C9, C10, C11, G1, G3, G5, G6, G8 |
| E, reading of C++ the cards show indirectly | W3 (W2), A3 (A4-A5), A9 (no evade in the fights), A13 (the corpse), F5 |
| U, random or a second character | A2 (two attackers at a set distance), A11 (random yell and summons, recorded), C6 (the other faction) |
| U, not a card's subject | W4 (unloading at run time) |

## 4. Party

One character per card, alone in the city part the card uses (the spot of 6.4; other players and patrolling guards are the
city fight's risk: the card judges only the units whose guid it took from their create).

| Card | Lead | Why |
|---|---|---|
| sx-sw-flameshocker, sx-sw-guards, sx-sw-horror | One (Alliance) | Stormwind City: the attack comes to an Alliance city, its guards and the Alliance quest 9292 |
| sx-uc-horror | Orko (Horde) | Undercity: the attack comes to a Horde city, the Horde quest 9310 and its ender Rukag |

### 4.1 Character and faction

One and Orko at level 60; `.god on` for the whole card (the attackers are elite: 53-60 elite, a horror with four escorts and a fear
every 10 s). Faction 1634 is not hostile to players: the attackers never start a fight with a player (A1), the card pulls by its
own swing. Pali and Rogo are not needed: no step needs a second player (C6 stays U).

## 5. Card plan (4 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| sx-sw-flameshocker | `Stormwind` | One | i1 / i2 / w2 | i3 / w1 | Setup; Start; Calm; Fight; Revenge; Kill; Refill; Restore | W2, P1, P2, P5, A1, A4, A5, A7, A8, F1-F4, F8, F9, G2, G4 | about 6 min |
| sx-sw-guards | `Stormwind` | One | i1 / i2 / w2 | i3 / w1 | Setup; Start; Pull; Guards; Restore | W2, P1, P5, A8, A10, A12, G2, G4 (A11 recorded) | about 4 min |
| sx-sw-horror | `Stormwind` | One | i1 / i2 / w2 | i3 / w1 | Setup; Start; Escort; Fight; Kill; Crystal; Turn-in; Restore | W2, P3, P5, A8, F6, F7, H1-H7, C1-C5, C7, G2, G4, G7 | about 6 min |
| sx-uc-horror | `Undercity` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Start; Kill; Crystal; Turn-in; Restore | W2, P1, P3, P5, A8, H1, H6, C1-C4, C7, G2, G4, G7 | about 6 min |

One card per subject for both modes: no `-cpp` twin; every clause expects the C++ value. **Why four:** the guards' card needs a
spot near a guard and a pull, the flameshocker card a spot with no guard (its timers must be One's alone); the horror card holds
the quest; the Undercity card proves the Horde branch (the 16531 crystal, quest 9310, Rukag, the Undercity points) once.

Expected:
- Green on C++, except the clauses that read a module defect (A12's guard removal, H4's yell before the map), which are
  recorded, not expect-failed (8.2), and F6 below.
- **SX-VMAP, solved** (the Stormwind floor fix): F6's follow in sx-sw-horror found no path while the mmtiles around map 0
  tile 47,30 had no polygon on the city's walkways (Stormwind.wmo missing from the tile's vmap input). The seven Stormwind
  mmtiles rebuilt with the neighbouring vmtiles are on every world; the C++ Escort read green on i1-20261123-034515 (the horror
  51.9 yd off its point, the nearest escort 58.3 yd off), so the C++ worlds carry no `expect_fail` on it. F6 still stands
  alone in its own step, Escort, whose read needs the horror's run: on the rows worlds that is SX-WALK, so the Escort's
  `expect_fail` stays on i3 / w1 (the runner's `expect_fail` names steps, not clauses).
- **Rows** (R1 written and applied: `sx-rows`, update 20261118860000, and `sx-rows-2`, update 20261119070000, which says the
  escorts' follow distance and the crystal's kill amount in core batch 7's forms, SX-FOLLOW and SX-KILLAMT, on every world): the
  points, the attackers, their auras, casts and timers, the escorts, the crystal and the quest pages equal the module (D1, D2
  closed). What the rows cannot say keeps a per-world `expect_fail` on i3 / w1 naming the open core request:
  - SX-WALK (C2, D4): A4 / A5 in sx-sw-flameshocker's Refill, A5 in sx-sw-horror's Start, F7 in sx-sw-horror's Crystal;
  - SX-GUARDPULL (C3, D5): A10 (and A11, recorded) in sx-sw-guards' Summon.
  Every other step of the four cards carries no `expect_fail`: sx-uc-horror has none at all. SX-OWNSUMMON (C4, D10: a dead
  summon stays until its corpse goes) and SX-EVSTOP (C1, core note 1) touch only recorded clauses and the Restore. C5 (D11) is
  read by the crystal's flags on both modes, with no `expect_fail`. G2 and G4 are green on both.

**Prefix.** `sv-` is taken (Stormwind Vaults: `sv-arctiras`, `sv-aszosh`, `sv-black-bride` in `test-cases/MAP.tsv` and
`test-cases/Stormwind-Vaults/`); `si-` is Silithus's, `sc-` the brief's doubt, `sw-` and `sg-` are in use. **`sx-`** is free in
`test-cases/` (MAP.tsv, INDEX.md, every card folder), in the flat cards and in the generators: S for Scourge, X for the invasion.
The generator is `test-cases/Scourge-Invasion/sx_cards.py`.

**Split across worlds:** yes; each card is one file run on a C++ world and on a rows world. **Within one world:** the three
Stormwind cards all hold `game_event` 129 and must not run together ("not with sx-sw-guards, sx-sw-horror" and so on); the two
quest cards both hold event 80 ("not with sx-uc-horror" in sx-sw-horror); sx-uc-horror holds 130 and must not run with an
Undercity card near Sylvanas (waypoint 1243060). Each card is "alone on its world" for exactly that state: `game_event` 129 /
130 / 80 (the event clock, a global state). **No cut into sub-cards:** each card is one subject and under 10 min.

### 5.1 Card spec

Build them with `test-cases/Scourge-Invasion/sx_cards.py`, copying as they stand the bag scan `bag` of
`test-cases/Gnomeregan/gn_cards.py`, the `.list auras` read of `test-cases/Stratholme/st_cards.py`, the `gps_probe` of
`test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait), the fight clock and cast
windows of the newest event generator (`test-cases/Elemental-Invasions/ei_cards.py` once it exists, else the Lord-Kazzak and
Nerubian-Overseer specs), and the quest click / accept / turn-in of the newest zone generator (Silithus).

Each card's `[card]`:
- `dungeon = "Scourge-Invasion"`, `family = "sx"`, `suites = ["Scourge-Invasion"]`, `covers =
  ["modules/mod-event-scourge-invasion/", "sql:world.game_event:129-130", "sql:world.game_event_creature:129-130",
  "sql:world.creature_template:16383,16394,16382,16431,16531,20099,20100", "sql:world.quest_template:9292,9310"]`;
- `depends` = `core:modules/mod-event-scourge-invasion/`, the rows' dated updates
  `core:sql/database_updates/world/20261118860000_world.sql` (`sx-rows`) and `.../20261119070000_world.sql` (`sx-rows-2`),
  `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2, recorded), the `expect_fail`s,
  the state it holds alone ("game_event 129; not with sx-sw-guards, sx-sw-horror") and the lead faction line, for example
  `Lead faction: One (Alliance content: the attack on Stormwind City, quest 9292)`;
- `trash`: the city guards and natives within 40 yd of the spot from open check 6.4, or "none".

Quotes cite the row ids. English text. No task ids in code comments. Windows: the C++ range, plus one rows tick (1.35 s) on the
late side for the rows (EventAI), plus 0.5 s of slack on each side; every window is closed on its step's end mark.

**sx-sw-flameshocker** (spot: about 15 yd from flameshocker point 1243130, -8458.27 817.698 81.61, the point farthest from the
others, 38 yd; 6.4 confirms the floor and no guard within 40 yd):
1. **Setup.** `.gm on`, `.go xyz` to the spot, `.god on`; premise `.event info 129` not active (else cannot_judge, the Restore still
   runs); `GetFactionInfo` Argent Dawn recorded; `.gm off`, then **2 s before any `seen` / `gone` check** (a GM is sent unspawned
   objects; they leave at the next visibility pass).
2. **Start** (mark `s` at `.event start 129`): point 1243130 `seen` within 3 s (G2); a 16383 create within 1.5-6.4 s within 2 yd
   of it (P1; its guid kept as the subject); `.npc aiinfo` on it (W2); `.list auras` on it: 28330 (F1). No `wait_for` on the create:
   it never comes on a rows world today.
3. **Calm** (mark `c`): One stands 10 yd from the subject for 10 s, no swing: forbid `target <subject> -> player` (A1), a
   `gps_probe` closes the window; the subject's first move starts 4.5-6.4 s after its create (A5) and its stop lies within 6.5 yd
   of a 20101 spawn (A4, the 32 positions from `cr` in the generator); later stops recorded.
4. **Fight** (mark `p`): One walks to the subject, faces it, `AttackTarget()`; the clock stamped in the client at
   PLAYER_REGEN_DISABLED (the watcher frame armed first; a logged fallback that a forbid makes red); `target <subject> -> player`
   within 1.5 s (A8); swings on One (A7). Touch 28314 first at 4.5-6.85 s, two repeats 4.5-11.35 s apart (F2); One's stun debuff
   at each (F3); damage lines from 28314 recorded (item 4). One swings for 25 s.
5. **Revenge** (mark `h` at the read of `UnitHealth('target')` under 50 % after a `.damage` of 60 % of its max health on the
   subject, selected first): Revenge 28323 first at 1.5-3.85 s from `h`, one repeat 11.5-16.35 s later (F4); a Touch at One in either window
   stands for a Revenge it met (item 9), a Revenge then comes within 20.7 s of `h` and the repeat within 32 s of the first.
   One holds 36 s from `h`.
6. **Kill** (mark `k`, before `s` + 110 s so the point's second check finds it dead): `.damage` until "Flameshocker dies" (count
   "dies" lines); One loots: the loot window opens, items recorded (F8); Argent Dawn + 5 (F9).
7. **Refill** (mark `r`): One stays at the point; a new 16383 create within 2 yd of the point inside 121.5-186.4 s of `s` (P2: the
   second check 120-180 s after the first, which came 2-5 s after `s`); `gps_probe` at the end.
8. **Restore** (mark `e` at `.event stop 129`): the point and the living 16383 `gone` within 3 s (P5, G2); `.event info 129` at `e`
   + 150 s recorded (G4: "active" again records core note 1 and the card sends `.event stop 129` once more); `.god off`.

**sx-sw-guards** (spot: a Stormwind City Guard 68 standing within 25 yd of a waypoint 20101 and about 30-45 yd from a
flameshocker point, on one floor: open check 6.5 picks it; One starts 15 yd from the point):
1. **Setup.** As above, and the guard's guid read (`.npc info` on it, recorded) and `seen`.
2. **Start** (mark `s`): the point `seen`, the 16383 create within 1.5-6.4 s (P1); `.npc aiinfo` (W2).
3. **Pull** (mark `p`): One swings once at the subject (A8: `target <subject> -> player` within 1.5 s) and walks to the guard's
   spot; the subject follows its victim.
4. **Guards** (mark `g` when the wire's positions first put the subject within 30 yd of the guard): the guard's `target <guard> -> <subject>` within 2.7 s, its distance to the subject recorded (A10; a pull
   beyond 20 yd and out of the guard's own aggro radius is the module's); the yell lines 12310 / 12367 and 68 creates recorded
   (A11, U). One stops swinging and steps back 15 yd; the guard and the subject fight; One records the subject's death or 40 s.
5. **Restore** (mark `e` at `.event stop 129`): the subject `gone` within 3 s if alive (P5); the guard: `gone` within 3 s of the
   subject's removal if it was out of combat (A12, item 1: recorded, not expect-failed; the verdict names the guard's guid);
   `.event info 129` at `e` + 150 s (G4).

**sx-sw-horror** (spot: about 15 yd from the pallid point 1242909, -8500.55 925.267 72.05; flameshocker points 1242907 and 1242908
stand 14-31 yd away, so their flameshockers are present and not judged):
1. **Setup.** As above, plus `.event start 80` and Orrin 16478 `seen` from his spot later (Turn-in); premises `.event info 129` and
   `80` not active, `.quest status 9292` "not taken" (else cannot_judge).
2. **Start** (mark `s` at `.event start 129`): the pallid point `seen`; a 16394 or 16382 create within 11.5-31.4 s within 2 yd of
   the point (P3; its guid is the subject); four 16383 creates within 0.5 s of it within 3 yd (H1; their guids are the escorts);
   the yell 12326 or 12343 within 0.5 s of the create (H4; 7.2); `.npc aiinfo` on the subject (W2); `.list auras` on it: 28126,
   28313 (H2).
3. **Escort** (mark `w`): for 10 s, every 2 s the escorts' distance to the subject from the wire: each within 7 yd (F6).
   As built: one client read 9.5 s after the create (the wire cannot tell the escorts from the city's Flameshockers): the
   Flameshocker nearest to One is not within 3 yd of the pallid point. Green on C++ since the Stormwind mmtiles; on rows the horror's run waits on SX-WALK.
4. **Fight** (mark `p` at PLAYER_REGEN_DISABLED, One's swing): `target <subject> -> player` within 1.5 s (A8); each escort's
   `target <escort> -> player` within 2.7 s of it (F6); One within 10 yd: fears 28315 at One 8.65-11.35 s apart, two of them
   (H3). One swings 20 s.
5. **Kill** (mark `k`): `.damage` on the subject until "dies"; a 16431 create within 1 s within 2 yd of the corpse (H6); the corpse
   not lootable and Argent Dawn + 50 (H7); the escorts' moves recorded for 10 s (F7); the escorts `gone` within 1 s of the
   horror's corpse removal if it falls inside the card (H5, recorded otherwise; the corpse time is open check 6.6).
6. **Crystal** (mark `q` at the click `{ click = <crystal guid> }`, One within 5 yd): `QUEST_DETAIL` of 9292 within 2 s (C2, title
   recorded); accept: the item 22949 in the bags (C4) and `.quest status 9292` complete (C3, C4); a second click: no
   `GOSSIP_SHOW` and no `QUEST_DETAIL` within 3 s, closed by a `gps_probe` (C5); the crystal's "dies" line 29.5-31.4 s after its
   create (C1).
7. **Turn-in** (mark `t`): One walks the city to Orrin (-8954.22 524.365 96.36; a `.go xyz` hop to 20 yd of him is the FALLBACK if
   the walk is longer than 90 s), clicks him, completes 9292 and picks 23123: the item in the bags (C7).
8. **Restore** (mark `e`): `.event stop 129`, `.event stop 80`; the points, the escorts and Orrin `gone` within 3 s (P5, G2); the
   reward item destroyed, `.quest remove 9292` (the quest is not repeatable, C10); `.event info 129` and `80` at `e` + 150 s
   (G4).

**sx-uc-horror** (Orko; spot: about 15 yd from the pallid point 1243014, 1679.22 637.734 11.41; its four flameshocker points
stand within 5 yd of it, so four flameshockers come first):
1. **Setup.** As sx-sw-horror with 130 and Rukag 16494; `.quest status 9310` "not taken".
2. **Start** (mark `s` at `.event start 130`): four 16383 creates within 1.5-6.4 s at the four points (P1, the Undercity branch);
   the 16394 or 16382 create within 11.5-31.4 s and its four escorts within 0.5 s (P3, H1); `.npc aiinfo` (W2).
3. **Kill** (mark `k`): One swings at the subject (A8), then `.damage` until "dies"; a **16531** create within 1 s at the corpse
   (H6, the else branch; the zone read by `.gps` recorded, open check 6.3).
4. **Crystal**: the click, `QUEST_DETAIL` of 9310, the accept, 22950 in the bags, `.quest status 9310` complete (C2-C4); the
   crystal's death 29.5-31.4 s after its create (C1).
5. **Turn-in**: Rukag (1737.11 239.345 62.68), 9310 completed, 23122 picked (C7).
6. **Restore**: `.event stop 130`, `.event stop 80`; the attackers `gone` (P5, G2); the item destroyed, `.quest remove 9310`;
   `.event info 130` and `80` at `e` + 150 s (G4).

**Timers and scaling.** Every wait is the real C++ constant: the flameshocker point's first check (2-5 s) and second (120-180 s),
the pallid point's first (12-30 s); the pallid point's 15-17 min refill is not waited for (P4, E; DECISIONS 4). No lab overlay and
no knob.

## 6. Open checks (the lab, read-only)

1. The world log at start: the loader's line (W1) on i1, i2, w2 (on) and i3, w1 (off).
2. `Progression.ContentPhase` on each lab world is 3 or more (G6), else 129 / 130 / 80 are invalid and `.event start` refuses.
3. The zone of the pallid point 1243014 (1679.22 637.734 11.41): Undercity (1497) or Tirisfal Glades; H6 gives 16531 either way.
4. For sx-sw-flameshocker and the two horror cards: one floor and no city guard or native within 40 yd of the three spots
   (positions from `cr`, the guards from `creature` id 68 and 5624).
5. For sx-sw-guards: a Stormwind City Guard 68 within 25 yd of a waypoint 20101 and 30-45 yd from a flameshocker point, its guid
   and respawn (the line's guards 68 have 25000 s).
6. The corpse time of a level 60 elite summon (`Rate.Corpse.Decay.*`, `Corpse.Decay.ELITE`) on the lab worlds: whether H5 and A13
   fall inside a card.
7. `.event info 129` on every lab world before the first card: not active, and no event 129 / 130 / 80 row in the characters DB
   `game_event_status`.
8. Grid unloading in the two cities (`GridUnload`, the active points): when a guard removed by A12 comes back.

## 7. Notes for the first runs, lab questions

1. G4 on the first run: whether the event is active again 150 s after `.event stop`; if yes, core note 1 is proven and DECISIONS 1
   applies.
2. H4: whether the horror's yell reaches the client although it is sent before the horror is in the map; if it never does on
   C++, the clause becomes a recorded module defect (item 5), not an `expect_fail`.
3. F3: whether any damage comes with Touch (item 4) and how the stun reads in `UnitDebuff`.
4. A10: the distance of the guard's first target line, against the guard's own aggro radius, to tell the module's pull from the
   guard's.
5. C2 / C5: the page texts and the title (benilla, unverified).
6. The city's other players and patrols near the spots: the verdict lists every unit that fought the subject.

## 8. Coverage check (Opus)

### 8.1 Every row to its card

| Card | Rows |
|---|---|
| sx-sw-flameshocker | W2, P1, P2, P5, A1, A4, A5, A7, A8, F1, F2, F3, F4, F8, F9, G2, G4 |
| sx-sw-guards | W2, P1, P5, A8, A10, A12, G2, G4 (A11 recorded) |
| sx-sw-horror | W2, P3, P5, A8, F6, F7, H1, H2, H3, H4, H5, H6, H7, C1, C2, C3, C4, C5, C7, G2, G4, G7 |
| sx-uc-horror | W2, P1, P3, P5, A8, H1, H6, C1, C2, C3, C4, C7, G2, G4, G7 |
| none (the lab’s log) | W1 |

Every M row has a card except W1 (a log read, open check 6.1).

### 8.2 Module defects and rows defects

Module defects (`sie` on `fork/1181dev`):
1. **High: the attackers remove real city guards.** `OnRemoveFromWorld` (`sie:353-359`) calls `AddObjectToRemoveList` on every
   guard in `_guards` that is out of combat. Only real guards are ever put there (`sie:312` returns for a temporary summon), so
   every attacker that a city guard fought takes that guard out of the world when its corpse is removed, when its horror leaves or
   when the event stops, with no respawn record: the guard is back only with its grid's reload or a restart (Stormwind's guards
   respawn in 25000 s anyway). A long-running event empties the city's guard posts. Fix: delete the loop (the garrison guards of
   A11 already despawn 30 s out of combat by `TS`), or apply it only to temporary summons. R1 does not copy it (D7).
2. **Low: the help check is inverted.** `MoveInLineOfSight` (`sie:221-226`) attacks a friend's attacker only when it is **not**
   within 20 yd. Fix: drop the `!`. R1: a 20 yd call for help after the fix (D8).
3. **Medium: Revenge is cast while alive.** Spell 28323 is the flameshocker's death stun ("on death", an area stun around the
   caster), but the module casts it every 12-15 s below 50 % health and never at death (`sie:417-427`). Fix: cast it in `JustDied`
   (and drop the timer), or keep it as a Turtle design: DECISIONS 6. R1 copies whichever the module does.
4. **Low (core): Touch's script effect has no handler.** 28314's effect 77 (SCRIPT_EFFECT) has no core spell script, so only the
   stun lands. Fix: a core spell script (the effect's damage), as a core request. Equal on both modes.
5. **Low: the horror acts before it is in the map.** The yell and the four escort summons run in the AI's constructor
   (`sie:440-455`), which `SummonCreature` calls before the horror is added to the map: the yell may reach no client and the escorts
   are summoned by a creature not yet in the world. Fix: do both on the first `UpdateAI` (a started flag) or in a
   `JustSummoned`-style hook. R1 does it on its spawn event (D2).
6. **Low: the crystal's hook is silent.** `GossipHello` (`sie:513-523`) returns true even when it sends nothing, so a player who
   cannot take the quest (the other faction, already rewarded, or the quest in the log) gets no page at all; the COMPLETE test is
   also covered by `CanTakeQuest`. Fix: return false when nothing is sent (the core menu then shows the greeting page, as on rows:
   D11 closes).
7. **Doc: dead enums.** 20102 `NPC_PREINVASION_SPAWNER`, 16437 and 16438 are never used (`sie:14-48`). Fix: remove them.
8. **Low: the faction by an X coordinate.** `_alliance = X < -7900` (`sie:202`) picks the yell and the garrison guards, while the
   crystal uses zone 1519 (`sie:477`): right for the two cities only. Fix: the map and zone, as the crystal does.
9. **Doc: a failed cast still re-arms.** Touch and Revenge use `CastSpell`, not `DoCastSpellIfCan` (`sie:411`, `sie:422`): a cast
   that fails (out of range, stunned, casting) waits for its next timer. R1 copies it (EventAI re-arms the same way). Touch is
   cast first in `UpdateAI`; an instant non-triggered spell stays the current one until the caster's next update, so a Revenge due
   in the same update is refused (`SPELL_FAILED_SPELL_IN_PROGRESS`, silent for a creature) and its 12-15 s are drawn again: 1-4 in a
   hundred Revenges are lost so (2 of 57 C++ repeats in the lab runs to 2026-11-23:
   i2-20261123-184329, i2-20261123-173110). Fix: re-arm only on `SPELL_CAST_OK`.

No timer or field holds a creature or player pointer: `_myMonster`, `_pallidHorror`, `_guards`, `_flameshockers` and
`_visitedWaypoints` are `ObjectGuid`s and are looked up on the map at each use, so a despawn or a logout leaves nothing dangling;
R1 copies that with target types that search at each step (no remembered unit outlives its source).

Core notes (not counted as module defects):
- **Core note 1 (medium, request C1): `.event stop` does not stick for an always-open window.** For a non-hardcoded event with
  `length` >= `occurence` (129, 130, 80, 81: 999999999 against 525600 minutes), `StopEvent` with overwrite moves `start` back by
  `length` minutes (`GE:115-119`), but the window test `GE:43-44` still holds (`start` <= now < `end`, and any remainder modulo the
  occurrence is below the length), so the next `Update` (`GE:650-656`) starts the event again; the line's pass runs every one to
  two minutes (event 160, `occurence` 1, `length` 2). `.event disable` stops it but writes the world DB (`GE:149-150`), and
  `.event enable` lets the next pass start it again. **Smallest fix:** in `StopEvent` with overwrite, when `CheckOneGameEvent(id,
  now)` still holds after the shift, set `end = now` (a later `.event start` sets `end = start + length` again, `GE:96-97`).
- Core note 2: `SummonCreature` makes the AI before the map add (item 5's cause); not changed.

Rows defects:
- **R1 (high): no rows twin.** On a rows world today `.event start 129` / `130` spawns 11 / 22 inert points and 32 / 45 waypoints
  and no attacker ever comes (D1, D2): the whole module is missing. Fix: the package below. **Written and applied** on the rows
  worlds: `sx-rows` (update 20261118860000) and `sx-rows-2` (update 20261119070000, the follow and the kill in core batch 7's
  forms); what stays open is the core requests C1-C4 (SX-EVSTOP, SX-WALK, SX-GUARDPULL, SX-OWNSUMMON) and the help case.
- **R2 (low): the crystal's greeting page** when the quest cannot be taken (D11): equal once item 6 is fixed, else a core option
  "no page when the menu is empty" (DECISIONS 5).

**The rows package plan R1 (`sx-rows`), ids 5502701-5502799.** What the wip writes:
- `creature_template`: `ai_name` 'EventAI' on 20100, 20099, 16383, 16394, 16382, 16431, 16531; the `script_name`s stay (the C++
  gate, 1.12).
- 20100: an out-of-combat timer, first 2-5 s, repeat 120-180 s, starting a generic script with TEMP_SUMMON_CREATURE 16383 at the
  point (MANUAL_DESPAWN, active flag, `SF_SUMMONCREATURE_UNIQUE` with `unique_limit` 1 and a small `unique_distance`: D3, which
  counts any living 16383 near the point, not "its own").
- 20099: an out-of-combat timer, first 12-30 s, repeat 15-17 min, START_SCRIPT with `SF_GENERAL_UNIFORM_PICK` of two summon
  scripts (16382 / 16394, unique 1 near the point).
- 16394 / 16382: on spawn, four TEMP_SUMMON_CREATURE 16383 (manual, active) each starting a script that sets follow on
  `TARGET_T_SUMMONER` (32); the auras 28126 and 28313; a TALK of 12326 or 12343 (two texts, random); on aggro an ATTACK_START
  of the escorts on the horror's victim; on death a TEMP_SUMMON_CREATURE of 16431 under a zone-1519 condition and of 16531 under
  its negation (two `conditions` rows), CORPSE_DESPAWN.
- 16383: on reset the aura 28330; an in-combat timer first 5 s, repeat 5-10 s, cast 28314 on the victim; a health event under 50 %
  setting a phase, and an in-combat timer in that phase, first 2 s, repeat 12-15 s, cast 28323 (the phase timer's start is a
  wip check: it must count from the drop, F4).
- 16431 / 16531: an out-of-combat timer of 30 s, once, to a self-kill step; the quest menu is the core's (C2, the same details
  page; `npc_text` / `gossip_menu` untouched, so no new page and no missing `text_id`).
- The walk and the home: with core request C2, an out-of-combat timer every 2-15 s: MOVE_TO the target and SET_HOME_POSITION 34
  there; until then no walk (D4: the attackers stand at their spot, `expect_fail` per world).
- The guards: with core request C3, a 2 s timer; until then the guards' own aggro (D5).
- The escorts' removal with the horror: with core request C4 (D10).
- No `game_event` row, no spawn, no quest script (9292 / 9310 have none, `qs`; quest scripts would go under the quest's own entry
  and both are free), no gossip menu.

The id block 5502701-5502799 is checked free: no hit in `git grep` of `sql/`, `modules/` and `src/` on `fork/1181dev`, none in any
other `test-cases/*/SHEET.md` on `fork/tc/cards-new-way`, none in any package under trt `Claude outputs/d6-wip/` (taken there:
5501201-299, 5501301-399, 5501401-499, 5501501-566, 5501601-699, 5501700-5501999, 5502001-099, 5502101-199, 5502301-399,
5502401-499, 5502501-599, 5502601-699); 5502799 is below 16777215. `creature_ai_events`, `creature_ai_scripts`,
`generic_scripts` and `conditions` take their ids from it.

**Core requests (what the rows cannot say):**
- C1: the `.event stop` that sticks (core note 1). Needed by every card's Restore on both modes.
- C2 (the walk): a target type "the nearest creature of an entry within a range that the source has not been within 10 yd of
  yet", with a per-creature visited set the core clears when none is left (`sie:133-164`, `sie:253-282`); MOVE_TO with a random
  point within 5 yd of it (`GetRandomPoint`) and SET_HOME_POSITION do the rest.
- C3 (the guards): ADD_THREAT 75 and EXTEND_LEASH 157 on **every** creature passing the `TriggerGuardsReactions` test (guard, alive,
  level 40 or more, 30 yd, line of sight or 7 yd height), not one: the smallest form is `SF_GENERAL_DISTINCT_TARGETS` (0x20)
  allowed on `TARGET_T_UNIT_PASSING_CONDITION` (36) plus a condition "is a guard" (flags_extra GUARD), so N step pairs reach N
  different guards.
- C4 (the summons' own): a TEMP_SUMMON_CREATURE flag that counts only the summoner's own living summons in the unique test
  (D3), and one that removes a summon when its summoner leaves the world (D10, H5, P5's twin for the escorts).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | P1 / P3 on no create (rows today) or a create away from the point; A1 on an attack on One; A4 / A5 on a stop away from every waypoint or no move; F2 / F4 / H3 on a cast outside its window; H1 on fewer than four escorts; H6 on the wrong crystal entry (16531 in Stormwind); C1 on a death outside 29.5-31.4 s; C5 on a page opening; G4 on an event active again |
| 2. GM-set vs played | played: the walk, the pull, the swings, the clicks, the accept, the turn-in walk, the loot; GM-set: the hop, god mode, the event start and stop, the `.damage` to 50 % and to the kill, the quest remove |
| 3. places a player cannot reach | none: the spots are city streets, the crypt level and the sewers a player walks to; the Orrin walk has a FALLBACK hop |
| 4. which world | in-card: `.npc aiinfo` on the first attacker (W2, recorded) |
| 5. shortcut kills | the `.damage` kills (the timers are judged before them, by real swings); the guards are not killed |
| 6. anchored windows | `s`, `c`, `p`, `h`, `k`, `r`, `g`, `q`, `t`, `e`, each set by the act inside its step; clock windows only, no `wait_for` on a line a rows world never sends |
| 7. scaled | none: the real constants; the 15-17 min horror refill is not waited for (P4, E) |
| 8. what the card does not see | the E and U rows (section 3); the escorts' removal if the corpse time is longer than the card (H5); the texts (benilla) |
| 9. console errors | `forbid_err` from Setup; none expected ("script not found" on a rows world is the world's start, before the run) |
| 10. staleness | `depends` = `core:modules/mod-event-scourge-invasion/`, `rows:<stamp of sx-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, the premises, `.god on`, the event start (and 80 for the enders); no clear (the spots are picked clear, 6.4) |
| 12. the lead's faction | One in Stormwind (Alliance city, quest 9292); Orko in Undercity (Horde city, quest 9310) (4) |

## DECISIONS (for the reviewer; the default first)

1. The event that does not stop (core note 1).
   - Default: core request C1 before the first card set; until it lands, each Restore stops the event, reads `.event info` 150 s
     later, stops it again if needed, and the verdict asks 230 for a restart of that world after the set.
   - Alternative: the Restore uses `.event disable 129` and a dated world update resets `game_event.disabled` to 0 (a DB write on
     the lab world each run).
2. The guard removal (item 1, D7).
   - Default: fix the module (delete the loop) before the cards; R1 does not copy it; the guards' card records it until then.
   - Alternative: keep the module and let R1 copy it (only for temporary guards, which removes nothing, so not a copy at all).
3. "Its own monster" at a point (D3).
   - Default: core request C4; until then R1 counts living 16383 within 5 yd of the point (a walker passing by delays a refill).
   - Alternative: accept D3 as a small divergence.
4. The horror's 15-17 min refill (P4).
   - Default: E by reading (the same code as P2, measured).
   - Alternative: a fifth card that waits 17 min after a horror kill, or a tested-scaled lab overlay of the timer.
5. The crystal's page when the quest cannot be taken (item 6, D11).
   - Default: fix the module (return false) so both modes show the core's greeting page; C5 then expects the greeting on both.
   - Alternative: keep the module; R2 becomes a core request "no page when the quest menu is empty".
6. Revenge while alive (item 3).
   - Default: record it; R1 copies the module (the timer below 50 %).
   - Alternative: fix it (cast at death) in the module and in R1.
7. The walk and the guards before C2 / C3.
   - Default: R1 ships without the walk and the guards' pull; those clauses keep their rows `expect_fail` until C2 / C3 land.
   - Alternative: R1 walks to a random 20101 within 50 yd (no visited memory) as a bridge, a known divergence.
8. The turn-in in the horror cards (event 80).
   - Default: yes: the cards start 80 for the enders and turn in (the reward path of the module's quest).
   - Alternative: stop at the accept; the turn-in is world rows on both modes (C7 E).

## Counts

64 mechanic rows: M 37, E 23, U 4. 36 of the 37 M are read by a card; W1 has none (a log read). The out-of-scope table 1.11
is not counted.

| Class | Rows |
|---|---|
| M (37) | W1, W2, P1, P2, P3, P5, A1, A4, A5, A7, A8, A10, A12, F1, F2, F3, F4, F6, F7, F8, F9, H1, H2, H3, H4, H5, H6, H7, C1, C2, C3, C4, C5, C7, G2, G4, G7 |
| E (23) | W3, P4, P6, P7, P8, A3, A6, A9, A13, A14, F5, F10, H8, H9, C8, C9, C10, C11, G1, G3, G5, G6, G8 |
| U (4) | W4, A2, A11, C6 |

D: 12:

| Class | Count | D |
|---|---|---|
| open | 6 | D3, D4, D5, D6, D10, D11 (D11 by DECISIONS 5) |
| module wrong | 2 | D7, D8 |
| rows wrong | 2 | D1, D2 |
| accepted | 1 | D9 |
| equal on both | 1 | D12 |

Module defects: 9 items: high 1 (item 1), medium 1 (item 3), low 5 (items 2, 4, 5, 6, 8), doc 2 (items 7, 9); plus two core notes
(core note 1 medium). No dangling-pointer risk (guid sets). Rows defects: 2 (R1 high, R2 low). Rows wip: **written and applied**
(R1: `sx-rows`, ids 5502701-5502799, update 20261118860000, and `sx-rows-2`, update 20261119070000; no quest scripts); core
requests still open: C1 the event stop (SX-EVSTOP), C2 the walk (SX-WALK), C3 the guards' pull (SX-GUARDPULL), C4 the summons'
own (SX-OWNSUMMON); batch 7 (SX-FOLLOW, SX-KILLAMT) is in. Data: SX-VMAP (Stormwind.wmo's floors missing from the vmaps at map 0
47,30) is solved by the rebuilt Stormwind mmtiles.

Old cards: none of the module's (section 2).

Open checks: 8 (6.1-6.8).

New cards: 4:

| Folder | Cards | Lead |
|---|---|---|
| `Stormwind` | sx-sw-flameshocker, sx-sw-guards, sx-sw-horror | One |
| `Undercity` | sx-uc-horror | Orko |
