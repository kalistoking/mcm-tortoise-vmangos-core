# Gilneas City (map 815): the audit sheet

Opus 5.5, 2026-11-02 (board GC1 box 1, EPIC10.14). Same structure as `test-cases/Frostmane-Hollow/SHEET.md` and
`test-cases/Karazhan-Crypt/SHEET.md`, with the lessons of their 9.x reviews, `Crescent-Grove/SHEET.md` 9.4 and
`agent-wiki/gaps-checklist.md` carried into 5.1. The sheet behind a future `gc_cards.py` (section 5.1 is its spec). Row ids (HZ3,
GN8, HA6 ...) are cited in the quotes of the generated cards; D-numbers are the parity differences of section 1.13. It covers the whole
dungeon: the instance script (the rain on entering, the aggro and death yells with their sounds of six bosses, the Harlow Family
Chest's respawn on Celia's death), the five creature scripts (Regent-Lady Celia Harlow, Regent-Lord Mortimer Harlow, Genn Greymane,
the Greymane Knights and Nobles), the four district bosses the instance speaks for (Matthias Holtz, Judge Sutherland, Dustivan
Blackcowl, Marshal Magnus Greystone) with their base AI, the two bosses neither side touches (Packmaster Ragetooth, Horsemaster Levvin),
every object on map 815 (the chest, the quest objects, the books and plaques, the decorations; no door), the two areatriggers, the
quests that count inside, the trash scripts and the state after a load.

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (the literal SQL in this worktree's
the port notes, copied to's the port notes for the lab). Sources:

- **C++** = `modules/mod-gilneas-city/src/` (this worktree, tc/gc-sheet off cb004634e, 639 lines): `inst` =
  `instance_gilneas_city.cpp` (372 lines), `h` = `instance_gilneas_city.h` (36 lines), `celia` = `boss_celia.cpp` (104 lines), `mort` =
  `boss_lord_mortimer.cpp` (101 lines), `ld` = `mod_gilneas_city_loader.cpp` (26 lines). One instance script, five creature scripts:
  - `instance_gilneas_city` (`inst:9-169`): `OnPlayerEnter` (`:30-36`) sets the zone's weather to rain, grade 2, permanent
    (`Map::SetWeather`, `Map.cpp:2051-2055`; `Weather.cpp:249-270` sends only on a change). `OnCreatureEnterCombat` (`:38-70`):
    first `if (IsAlive() && !IsInCombat()) SetInCombatWithZone()` (`:40-41`, dead: the hook runs after `UNIT_FLAG_IN_COMBAT` is set,
    `Unit.cpp:6595` -> `:6620` -> `Creature.cpp:3381-3387`), then per entry `PlayDirectSound(id)` and `MonsterYell("<raw text>")`:
    Holtz 60384 (`:45-48`), Sutherland 60382 (`:49-52`), Blackcowl 60391 (`:53-56`), Greystone 60386 (`:57-60`), Genn 60388
    (`:61-64`), Celia 60400 (`:65-68`). `OnCreatureDeath` (`:72-102`, called at `Unit.cpp:1440` after `AI()->JustDied`): the same six,
    Holtz 60385 (`:76-79`), Sutherland 60383 (`:80-83`), Blackcowl 60392 (`:84-87`), Greystone 60387 (`:88-91`), Genn 60390
    (`:92-95`), Celia 60399 (`:96-100`); Celia's also `DoRespawnGameObject(chest, HOUR * IN_MILLISECONDS)` (`:97`;
    `ScriptedInstance.cpp:35-50`: nothing if the object stands, else `SetRespawnTime(3600000)` seconds + `Refresh`).
    `OnCreatureCreate` / `OnObjectCreate` (`:104-115`, `:130-138`) keep the Harlow and chest guids; `GetData64` (`:117-128`) and
    `GetRandomPlayers` (`:140-168`) are called by nothing. No `SetData` / `GetData` / `Save` / `Load`: the base `InstanceData`
    no-ops (`InstanceData.h:76-77`).
  - `genn_greymane` (`inst:173-239`): `Reset` (`:185-191`) clears the half flag, Drain Life 4 s, Mortal Strike 2 s, Curse of Agony 1 s.
    `UpdateAI` (`:193-238`) never calls `ScriptedAI::UpdateAI` (no spell list): Drain Life 17620 at the victim, CF_FORCE_CAST, then
    20-25 s (`:198-205`); Mortal Strike 21551 at the victim, CF_FORCE_CAST, 17-20 s (`:207-214`); Curse of Agony 11711 at a random
    player, CF_FORCE_CAST, 10-15 s (`:216-226`); each timer re-armed only on CAST_OK, else retried the next update. At
    `GetHealthPercent() < 50.0f`, once per `Reset` (`:228-235`): `DoScriptText(81055)`, then Fear 22678 at a random player with no
    cast flags: `CreatureAI.cpp:127-176` answers CAST_FAIL_IS_CASTING while he casts or channels (`:135`), and the Fear is never
    tried again (D1).
  - `greymane_knight` (`inst:246-290`): Strike 18368 at the victim, CF_FORCE_CAST, 1 s then 10 s; Hammer of Justice 853 at the
    top-aggro player, no flags, 12-20 s. `greymane_noble` (`inst:297-341`): Mind Blast 10945 at the victim, CF_FORCE_CAST, 2 s then
    9 s; Mind Flay 17312 at a random player, 10-18 s. Neither runs its spell list.
  - `boss_celia` (`celia:22-87`): `Reset` (`:22-29`) Immolate 8 s, Shadow Word: Pain 11 s, Corruption 6 s, Blast Wave 25 s, the native
    display back. `UpdateAI` (`:31-87`): under 50 % (`HealthBelowPct(50)`, `Unit.h:452`: strictly under) the dragonkin display 8249
    (`h`) and only Blast Wave 13021 at a random attacker, every 25 s, its timer counting only while under 50 %; otherwise only
    Immolate 25309 / Shadow Word: Pain 2767 / Corruption 11671 at a random attacker (8 / 11 / 6 s), their timers frozen while under;
    no cast flags, re-armed on CAST_OK. No `Aggro`, no `JustDied`: her lines are the instance's.
  - `boss_lord_mortimer` (`mort:20-85`): the same pattern, display 143, Holy Strike 2495 (9 s) and Consecration 20924 (12 s) over 50 %,
    Blast Wave 13021 (25 s) under. `Aggro` (`:77-80`) `MonsterYell(30138)`, `JustDied` (`:82-85`) `MonsterYell(30139)`:
    `Object.cpp:3239-3245` yells the broadcast text with the given language and NO sound and NO emote (D3; the base 30138 / 30139
    carry none, `tw_world_broadcast_text.sql`: chat type 0, sound 0, language 0, no emote).
  - Registration `inst:348-371`, `celia:95-103`, `mort:93-100`; conf `mod-gilneas-city.Enable` (default 1): on, `ld` logs
    "[mod-gilneas-city] Gilneas City's scripts registered from the module"; off, "[mod-gilneas-city] disabled by
    mod-gilneas-city.Enable -- no script registered" (`ld:17-25`).
- **rows** = d6 58823607a (fork trt/d6-dynamic-windows), `sql/d6/gilneas_city_as_rows.sql` (162 lines, cited `rows:<line>`; trt
  generator `scripts/tier2/gilneas_city.py`, cited `gen:<line>`) with `gilneas_city_restore.sql` (35 lines, `rst:<line>`).
  - `rows:24-32` `ai_name` EventAI on 61263, 61264, 61365, 61390, 61418, 61419, 61421, 61422, 61423; `spell_list_id` 0 on 61365,
    61390, 61418 (B63, `rows_lib.one_spell_source`). `script_name` is left: on a C++ world the script found by name wins
    (`CreatureAISelector.cpp:44-46`), on a rows world it is not registered and the AI name takes over.
  - `rows:35-38` condition 43001 = type 63 (CONDITION_INSTANCE_SCRIPTED), flags 1 (reversed): true where the map's data is not its C++
    instance script (`Conditions.cpp:724-729`: `data && !dynamic_cast<GenericInstanceData const*>(data)`), i.e. on a rows world.
  - `rows:40-55` broadcast texts 815001-815012: the twelve instance lines, chat type 1 (yell), language 0, the C++ sounds.
  - `rows:58-60` delete the base rules 899712 (61390), 899708 (61365), 899705 (61418) (D9).
  - `rows:61-101` rules: the six instance pairs under 43001 (aggro type 4 / death type 6): Holtz 6141901/02, Sutherland 6142101/02,
    Blackcowl 6142201/02, Greystone 6142301/02, Genn 6141801/02, Celia 6126301/02; Genn's timers 6141803-05 (flags 9) and his HP rule
    6141806 (max 49, flags 0); the knight 6136501/02, the noble 6139001/02 (flags 9); Celia 6126303 SPAWNED, 6126304 EVADE, 6126305
    HP max 49 in phase 0 (inverse mask 2, repeat 1 s), 6126306 HP 50-100 in phase 1, 6126307-09 her phase-0 timers, 6126310 Blast
    Wave in phase 1; Mortimer 6126401-07 the same, 6126408 aggro, 6126409 death (condition 0).
  - `rows:103-149` steps: the twelve TALKs (datalong 1, dataint 815001-815012); `:119` Celia's death, priority 1, RESPAWN_GO 5015837
    for 3600000 s; `:123-124` Genn's TALK 81055 (datalong 0: the broadcast's own type) then CAST 22678 with CF_INTERRUPT_PREVIOUS at
    a random player (B149); `:126` Hammer of Justice at the victim; `:129-147` MORPH 0 / MORPH 8249 or 143 (datalong2 1 = a display
    id), SET_PHASE, the casts at T_HOSTILE_RANDOM (data_flags 24); `:148-149` Mortimer's TALKs datalong 1, dataint 30138 / 30139.
  - `rows:151-161` generic script 815001 SET_WEATHER (rain, grade 200 / 100, permanent) and `map_player_script` (815, MAP_ENTER,
    815001, condition 43001, flags 0: any player).
  - `rst:5-13` put back `ai_name`, `spell_list_id` AND `script_name` and `flags_extra` 0 (D7); `rst:14-18` delete the added rows;
    `rst:19-32` re-insert 899712, 899708, 899705; `rst:35` the guarded condition delete.
- **Core**: `CreatureEventAI.cpp:68-117` (SPAWNED at create, m_Phase 0), `:130-200` (`ProcessEvent`, `:136` the phase mask, `:168-180`
  EVENT_T_HP on the truncated `hp*100/max`), `:454-455` / `:503-508` (non-repeatable disabled; CHECK_RESULT re-enables a failed event
  at timer 0), `:531-547` (SPAWNED at respawn), `:549-572` (`Reset` re-arms TIMER_OOC only), `:588-601` (EVADE rules), `:618-634`
  (DEATH rules, phase 0), `:684-718` (`EnterCombat`: AGGRO, every other rule re-armed; the phase is NOT reset), `:945-973` (the spell
  list in combat), `:975-1044` (500 ms tick; a timer out of its phase is not decremented, `:990-992`); `AggressorAI.cpp:60-69` (the
  spell list in combat); `CreatureAISelector.cpp:37-48`; `ScriptCommands.cpp:40-85` (TALK -> `DoScriptText`, `:82`), `:408-447`
  (RESPAWN_GO: nothing if the object stands), `:725-771` (CAST, `:755-756` CF_INTERRUPT_PREVIOUS), `:1043-1055` (SET_WEATHER);
  `ScriptMgr.cpp:3841-` (`DoScriptText`: the sound only if `GetSoundEntry` knows it, else "tried to process invalid sound id", then
  the emote, then say / yell); `Object.cpp:2566-2574` (`PlayDirectSound`: SMSG_PLAY_SOUND, trt `sound 2d N`, `wire.rs:395`),
  `:3186-3192` (`MonsterYell(text)`: no sound), `:3239-3245` (`MonsterYell(textId)`: no sound, no emote); `Map.cpp:460-463`
  (`OnPlayerEnter`, then the MAP_PLAYER_ENTER scripts), `Map.cpp:2003-2006` (a map with no instance script gets
  `GenericInstanceData`), `InstanceData.cpp:98-120` (its store, saved on write), `Commands.cpp:17901-17927` (`.debug instancedata`:
  "Instance data %u = %u"), `Commands.cpp:10719-10730` (`.npc aiinfo`: the AI class by typeid, `AIName: %s (%s) ScriptName: %s`).
- **Same on both sides**: core `sql/base/tw_world_*.sql` plus `sql/database_updates/world`. Map 815's spawns live only in the base dumps:
  `tw_world_creature.sql` (340 spawns, 25 entries), `tw_world_gameobject.sql` (269 objects); no update re-inserts or moves them.
  `creature_template` from the `upd 20260510092659` DROP + REPLACE; `creature_spells` `tw_world_creature_spells.sql` (180150, 180154,
  180166-180174, 180215, 180216); `creature_ai_events` / `_scripts` base (899705-899719, 2200029-2200033); one `creature_linking`
  row (a stable horse 61604 to the other, flag 3); `areatrigger_teleport` 5014 / 5015 (`tw_world_areatrigger_teleport.sql`),
  `areatrigger_template` `upd 20260513084003:545`; areas 5208 "Gilneas City" / 5209 "Greymane Tower" `upd 20260511211643:1388-1389`;
  quests `upd 20260507165648` (40841, 40849, 40881, 40942); `tw_world_sound_entries.sql` holds 60382-60392, 60399, 60400 (the core
  reads the `sound_entries` table, `ObjectMgr.cpp:7401`, and drops a broadcast's unknown sound at load, `:7453-7459`);
  `tw_world_broadcast_text.sql` 81055 (chat type 0, sound 60389), 30138 / 30139 (chat type 0, no sound, no emote). `map_template` 815 `script_name` 'instance_gilneas_city' (section 6
  point 2).
- **Old cards** = `Gilneas-City/_dungeon/{a10,a10-d6,a10c,a10i3}` (read; section 2).

World convention: ONE card per mechanic, the same file run on a C++ world (i1 / i2 / w2: mod-gilneas-city loaded) and on
a rows world (i3 / w1: the module not loaded or cut, the as_rows applied). The world picks the mode; the card neither cleans nor
switches it: no `module load/unload`, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` / `i3` twin. The C++ is the
reference unless proven wrong (A16); a red rows run beside a green C++ run is a rows defect (8.2). A premise failure is "nelze
posoudit", not red. Every card lists both of its runs (green once on a C++ world and once on a rows world).

**World proof.** Map 815 has an instance script on a C++ world and none on a rows world, so the CG proof works here: W1 is
`.debug instancedata 0 1`, then `.debug instancedata 0` on a fresh instance. `instance_gilneas_city` has no `SetData` / `GetData`: the
read says `Instance data 0 = 0` on a C++ world; `GenericInstanceData` stores the write and says `= 1` on a rows world. Nothing on this
map reads slot 0 on either side, so the write is harmless. W2 is the package proof at the card's own unit: `.npc aiinfo` prints the AI
class (`typeid(*AI()).name()`): `boss_celiaAI`, `boss_lord_mortimerAI`, `genn_greymaneAI`, `greymane_knightAI`, `greymane_nobleAI`
on a C++ world, `CreatureEventAI` on a rows world (MSVC prints `struct ...` / `class ...`, GCC a mangled name; both hold the
substring); for Sutherland and Greystone `AggressorAI` without the as_rows, `CreatureEventAI` with it (D8); its AI name says whether the
package is on the world (`AIName: EventAI` with it; the base names without it: 61263 / 61264 / 61419 / 61422 are EventAI in the base,
`rst:5-13`).

Classes: **M** measurable (wire / chat / trt.log / Lua / GM read), **E** eyes (a shot a person judges), **U** unobservable (the reason
given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

## 1. Inventory

### 1.1 Units (map 815)

The bosses respawn in 604800 s, trash in 18000 s (`tw_world_creature.sql`). Levels 41-49 (critters 1); detection range 18-20; a level 60
One meets the 5 yd aggro floor of every unit here, so a pull at a spawn takes only what stands within 5 yd. No `creature_linking` but one
horse pair; no `creature_groups`, pool or game event names a map-815 unit (section 6 point 14).

| Unit | Entry | Spawn guid | Position | HP | AI |
|---|---|---|---|---|---|
| Matthias Holtz | 61419 | 2575853 | -1100.35 2332.63 182.737 | 13262 | base EventAI 2200030 (Multi-Shot 2643 at 5-30 yd), list 180167 (13608 at 2 s / 7 s, 8413 at 4 s / 11 s); the instance's lines |
| Judge Sutherland | 61421 | 2575854 | -1475.25 2321.64 185.343 | 17944 | base `ai_name` '' (AggressorAI), list 180169 (8402 at 0 s / 8 s, 6060 4 s / 6 s, 10945 4 s / 10 s, 13019 9 s / 25 s); the instance's lines |
| Dustivan Blackcowl | 61422 | 2575855 | -1450.66 2567.06 182.67, waypoints (movement 2, 21 points, about 50 yd) | 19259 | base EventAI 2200031 (Evasion 5277 at 45-55 %), 2200032 (Gouge 12540 at 2-3 s, then 29-31 s); list 180170 (11574 at 1 s / 8 s, 15583 at 5 s / 10 s); the instance's lines |
| Marshal Magnus Greystone | 61423 | 2575856 | -1061.79 2805.39 182.25, waypoints (18 points, about 100 yd) | 23891 | base `ai_name` '' (AggressorAI), list 180171 (8380 at 0 s / 12 s, 11605 at 2 s / 10 s, 17142 at 4 s / 25 s, random target); the instance's lines |
| Genn Greymane | 61418 | 2575858 | -942.807 2968.6 212.164 (Greymane Tower top) | 35898 | C++ `genn_greymane` (`inst:173-239`); rows `rows:28`, `:73-80`; list 180166 unused on C++, 0 on rows |
| Regent-Lady Celia Harlow | 61263 | 2574990 | -962.3 2949.41 166.315 | 14899 | C++ `boss_celia`; rows `rows:24`, `:75-76`, `:85-92`; display 19140; no list |
| Regent-Lord Mortimer Harlow | 61264 | 2574991 | -956.412 2957.21 166.315 (9.8 yd from Celia; no link) | 16899 | C++ `boss_lord_mortimer`; rows `rows:25`, `:93-101`; display 19160; no list |
| Greymane Knight | 61365 | 20 spawns, 2576039 at -1189.84 2631.61 182.969 | | 5825 | C++ `greymane_knight`; rows `rows:26`, `:81-82`; list 180150 (Strike) unused on C++, 0 on rows |
| Greymane Noble | 61390 | 17 spawns, 2576006 at -1357.86 2466.37 183.59 | | 5937-6214 | C++ `greymane_noble`; rows `rows:27`, `:83-84`; list 180154 (Mind Blast) unused on C++, 0 on rows |
| Packmaster Ragetooth | 61420 | 2575852 | -1288.2 2221.51 183.195 (wander 8) | 13899 | base `ai_name` '' (AggressorAI), list 180168 |
| Horsemaster Levvin | 61605 | 2578268 | -947.452 2927.15 133.921 (waypoints) | 10203 | base AggressorAI, list 180216; the Gilneas Stable Horses 61604 (2, one link pair, flag 3) |
| Greymane trash | 61364, 61388, 61389, 61391, 61394, 61417 | 23 + 32 + 34 + 29 + 33 + 15 | | | base EventAI: say at 90 % (899707, 899710, 899711, 899713, 899715 chance 25; 899719 chance 50), Footman 2200029 (Shield Block at 25 %); lists 180149, 180152, 180153, 180155, 180165 |
| worgen trash | 61227, 61424, 61425, 61426 | 11 + 15 + 4 + 11 | | | Duskpelt Prowler EventAI; Darkpelt Rager 2200033 (Enrage 28131 at 45-55 %), list 180172; Alpha / Shadowcaster AggressorAI, lists 180173 / 180174 |
| critters | 4075, 61643, 22211 | 42 + 41 + 2 | | 8-46 | Rat, Raven, Lovely Pink Fox; flags_extra 2 |

Note: the creature's name is "Dustivan Blackcowl" (`creature_template`; the C++ constant is `NPC_DUSTIVAN_BLACKOWL`, `h:15`); every card picks it by that
name.

### 1.2 Objects and areatriggers

| What | Entry | Guid / position | Script |
|---|---|---|---|
| Harlow Family Chest | 2020027 | 5015837 at -968.23 2959.41 166.314, 6.2 yd from Celia (type 3, lock 57, loot 2020027, consumable; spawntimesecs 604800: it stands from the load) | Celia's death respawns it if gone (`inst:97`, `rows:119`) |
| quest and lore objects (type 3, lock 43) | 2020015 Dawnstone Plans, 2020024 "On the Powers of Blood", 2020033 Deed to Ravenshire, 2020039 Shard of Midnight (at Genn's spot), 2020055, 2020056, 2020057, 2020096 | 5015084, 5016809, 5015528, 5015578, 5016749, 5016494, 5016493, 5018523 | base, none |
| text objects (type 9) | 2020000 Joshua the Redeemer, 2011050 | 5015054, 5015674 | base, none |
| chairs (type 7), plaques and decorations (type 5, 255 incl. 2020001-2020014, the Ghost Gate) | | | base, none |
| areatrigger 5014 "Gilneas City - Entrance" | | map 0 at -1096.81 2234.77 182.86, r 3, level 40 | in to 815 -1100 2237.75 182.86 o 2.6 |
| areatrigger 5015 "Gilneas City - Exit" | | 815 at -1091.2 2232.21 182.86, r 3 | out to map 0 -1089.86 2231.4 182.859 o 5.54 |

No door object (no type 0 on map 815): no setup hop passes a door (each hop still marked `# SETUP`).

### 1.3 The way in and the outside point

`OUTSIDE = ".go xyz -1089.9 2231.4 182.9 0"` (5015's target, a10's point), `UNBIND = ".instance unbind 815"`,
`ENTRANCE = ".go xyz -1100 2237.75 182.86 815"` (5014's target). The entrance trigger is 7.7 yd from the outside point; the exit trigger
10.4 yd from the entrance landing. Every pull is at the unit's own spawn (`.go creature <guid>`, GM on, then `.gm off` there is the
pull): the spawn's z is known, and CG round 1 (9.4) lost two computed stand points under the floor. Blackcowl and Greystone patrol:
`.go creature` lands on the live spot. Celia and Mortimer stand 9.8 yd apart with no link, so a pull at either spawn takes one (the
5 yd floor); the Harlow pull is at their midpoint (-959.36 2953.31 166.32, 4.9 yd from each, one floor z 166.31 for both and the chest:
the one computed point, said).

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | which instance data the map runs | `instance_gilneas_city`: no `SetData`, `GetData` 0 | `GenericInstanceData`: the write kept | `.debug instancedata 0 1`, then `.debug instancedata 0` at w (reply waited for, window 22 s): premise E `Instance data 0 = [01]` (records the world: 0 C++, 1 rows) | M | world proof (D6) | every card |
| W2 | which AI runs the card's unit; whether the package is on the world | class of the script (1.4 text); Sutherland / Greystone `AggressorAI` without the package | `CreatureEventAI`, `AIName: EventAI` | the hop to the unit (GM on), pick, a `.gps` barrier, `.npc aiinfo` (mark `ai`, reply waited for, window 22 s): premise E `<class>\|CreatureEventAI` and E `AIName: ` | M | package proof (D6, D8) | every card but gc-entrance and gc-reload |

## 1.5 The rain on entering, "RN"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RN1 | a player entering sets rain, grade 2, permanent | `inst:30-36` | `rows:151-161`: MAP_ENTER script under 43001 (`Map.cpp:463`), SET_WEATHER 1 / 200 / 1 | a shot at in+8 and in+20 facing the open street (trt's wire has no SMSG_WEATHER line) | E | = | gc-entrance |
| RN2 | it fires for every player, GM or ghost; unchanged weather sends nothing | `OnPlayerEnter` | `map_player` flags 0; `Weather.cpp:253-254` | none: one player; the no-op is not on the wire | M | = | none |
| RN3 | the rain again after the map was unloaded | a new map, `OnPlayerEnter` again | the MAP_ENTER script again | a shot at in2+8 | E | = | gc-reload |

## 1.6 The district bosses, "HZ", "SU", "BO", "GS"

Each of the four has its aggro and death line from the instance (C++ `inst:38-102`: `PlayDirectSound` + `MonsterYell(text)`; rows: an
aggro / death rule under 43001 whose TALK yells the broadcast text with the same sound, `DoScriptText`; the same SMSG_PLAY_SOUND and the
same yell). Their own AI is base on both worlds except D8.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HZ1 | Holtz's aggro yell "This district is currently on lockdown!" | `inst:45-48` | `rows:40-55` 815001 (sound 60384), 6141901 | E (chat) in p..a+4, mn 1 mx 1 | M | = | gc-holtz |
| HZ2 | its sound 60384 | `PlayDirectSound` | broadcast sound (D4) | E `sound 2d 60384` in p..a+4, mn 1 mx 1 | M | = (D4) | gc-holtz |
| HZ3 | the death line "Foolish interloper, you do not belong here..." | `inst:76-79` | 815002, 6141902 | E in dk..d+4, mn 1 mx 1 | M | = | gc-holtz |
| HZ4 | its sound 60385 | | | E `sound 2d 60385` in dk..d+4, mn 1 mx 1 | M | = (D4) | gc-holtz |
| HZ5 | list 180167: 13608 at 2 s, 8413 at 4 s | base EventAI runs the list | the same | E `13608 by 61419` in a+1..a+6; E `8413 by 61419` in a+3..a+8 | M | = | gc-holtz |
| HZ6 | Multi-Shot 2643 at 5-30 yd (2200030) | base | the same | none: One fights at melee range | M | = | none |
| SU1 | Sutherland's aggro yell "Order must be maintained!" | `inst:49-52` | 815003, 6142101 | E in p..a+4, mn 1 mx 1 | M | = | gc-sutherland |
| SU2 | its sound 60382 | | | E `sound 2d 60382` in p..a+4, mn 1 mx 1 | M | = (D4) | gc-sutherland |
| SU3 | the death line "I will not let Gilneas fall to madness, not while I..." | `inst:80-83` | 815004, 6142102 | E in dk..d+4, mn 1 mx 1 | M | = | gc-sutherland |
| SU4 | its sound 60383 | | | E `sound 2d 60383` in dk..d+4, mn 1 mx 1 | M | = (D4) | gc-sutherland |
| SU5 | list 180169 runs under either AI: Fireball 8402 at 0 s, 10945 / 6060 at 4 s | `AggressorAI.cpp:60-69` | `CreatureEventAI.cpp:945-973` (D8) | E `8402 by 61421` in a..a+7; E `10945 by 61421\|6060 by 61421` in a+3..a+12 | M | = (D8) | gc-sutherland |
| SU6 | the AI class | `AggressorAI` (`AIName:  - ` without the package) | `CreatureEventAI` | W2 at Sutherland (records) | M | D8 | gc-sutherland |
| BO1 | Blackcowl's aggro yell "I hunt from the shadows, these streets have been cleared by my hand!" | `inst:53-56` | 815005, 6142201 | E in p..a+4, mn 1 mx 1 | M | = | gc-blackcowl |
| BO2 | its sound 60391 | | | E `sound 2d 60391` in p..a+4, mn 1 mx 1 | M | = (D4) | gc-blackcowl |
| BO3 | the death line "This was not meant to be..." | `inst:84-87` | 815006, 6142202 | E in dk..d+4, mn 1 mx 1 | M | = | gc-blackcowl |
| BO4 | its sound 60392 | | | E `sound 2d 60392` in dk..d+4, mn 1 mx 1 | M | = (D4) | gc-blackcowl |
| BO5 | list 180170: 11574 at 1 s, 15583 at 5 s; Gouge 12540 at 2-3 s (2200032) | base EventAI | the same, beside the added rules | E `11574 by 61422` in a..a+4; E `12540 by 61422` in a+1..a+6; E `15583 by 61422` in a+4..a+9 | M | = | gc-blackcowl |
| BO6 | Evasion 5277 at 45-55 % (2200031) | base | the same | E `5277 by 61422` in h0..h+3 (the push to 48 %) | M | = | gc-blackcowl |
| BO7 | the patrol | `creature_movement` | the same | the pull at the live spot (`.go creature`); none read | M | = | none |
| GS1 | Greystone's aggro yell "I have served as Marshal throughout all of the orcish incursions. You will not put an end to Gilneas." | `inst:57-60` | 815007, 6142301 | E in p..a+4, mn 1 mx 1 | M | = | gc-greystone |
| GS2 | its sound 60386 | | | E `sound 2d 60386` in p..a+4, mn 1 mx 1 | M | = (D4) | gc-greystone |
| GS3 | the death line "The brave defenders of this city... will not let you put it to ruin, outsider!" | `inst:88-91` | 815008, 6142302 | E in dk..d+4, mn 1 mx 1 | M | = | gc-greystone |
| GS4 | its sound 60387 | | | E `sound 2d 60387` in dk..d+4, mn 1 mx 1 | M | = (D4) | gc-greystone |
| GS5 | list 180171 under either AI: Sunder 8380 at 0 s, 11605 at 2 s, 17142 at 4 s | `AggressorAI` | `CreatureEventAI` (D8) | E `8380 by 61423` in a..a+3; E `11605 by 61423` in a+1..a+5; E `17142 by 61423` in a+3..a+8 | M | = (D8) | gc-greystone |
| GS6 | the AI class | `AggressorAI` | `CreatureEventAI` | W2 at Greystone (records) | M | D8 | gc-greystone |
| GS7 | the patrol | | | none read | M | = | none |

## 1.7 The Greymane Knights and Nobles, "KN", "NB"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KN1 | Strike 18368 at 1 s, then every 10 s, one source | `inst:268-274`, CF_FORCE_CAST; list 180150 not run | 6136501 (flags 9: repeatable, CHECK_RESULT); list 0 (B63) | E `18368 by 61365` in a..a+3; mn 2 mx 2 in a..a+13 | M | = | gc-greymanes |
| KN2 | Hammer of Justice 853 at 12-20 s | `inst:277-285`, the top-aggro player | 6136502, the victim | E `853 by 61365` in a+11..a+22 | M | = (D2) | gc-greymanes |
| KN3 | Hammer's target with a second attacker (a pet on top of threat) | the top-aggro player | the victim (the pet) | none: One alone; the two pick the same unit | M | D2 | none |
| KN4 | the base say-at-90 % rule 899708 (chance 25) | dead (the C++ AI) | deleted (`rows:59`) | none: a 25 % rule cannot be proven absent by one fight | M | = (D9) | none |
| NB1 | Mind Blast 10945 at 2 s, then every 9 s, one source | `inst:318-324`; list 180154 not run | 6139001; list 0 | E `10945 by 61390` in a+1..a+5; mn 2 mx 2 in a..a+13 | M | = | gc-greymanes |
| NB2 | Mind Flay 17312 at 10-18 s at a random player | `inst:327-335` | 6139002 (T_HOSTILE_RANDOM, player) | E `17312 by 61390` in a+9..a+20 | M | = | gc-greymanes |
| NB3 | the base say-at-90 % rule 899712 (chance 25) | dead | deleted (`rows:58`) | none (as KN4) | M | = (D9) | none |

## 1.8 Genn Greymane (61418), "GN"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GN1 | the aggro yell "My family has held power in Gilneas for countless generations. You will not change fate." | `inst:61-64` | 815009, 6141801 | E in p..a+4, mn 1 mx 1 | M | = | gc-genn |
| GN2 | its sound 60388 | | | E `sound 2d 60388` in p..a+4, mn 1 mx 1 | M | = (D4) | gc-genn |
| GN3 | Curse of Agony 11711 at 1 s at a random player | `inst:216-226` | 6141805 (`rows:122`, target 4 param 2) | E `11711 by 61418` in a..a+3 | M | = | gc-genn |
| GN4 | Mortal Strike 21551 at 2 s | `inst:207-214` | 6141804 | E `21551 by 61418` in a+1..a+4 (B149's wire read) | M | = | gc-genn |
| GN5 | Drain Life 17620 at 4 s | `inst:198-205` | 6141803 | E `17620 by 61418` in a+3..a+7 | M | = | gc-genn |
| GN6 | one source: list 180166 not run beside them | the C++ AI never runs it | `spell_list_id` 0 (B63) | E `21551 by 61418` mx 1 in a..a+16 (the next is 17-20 s on) | M | = | gc-genn |
| GN7 | under 50 % once: "Our nation stands strong! I did what was neccesary." (81055) | `inst:228-232`, `DoScriptText` | 6141806 (HP max 49, flags 0), TALK datalong 0 (`rows:123`) | E (chat) in h0..h+4, mn 1; mx 1 in h0..d+4 | M | = | gc-genn |
| GN8 | then Fear 22678 at a random player | no flags: refused while he casts (D1) | CF_INTERRUPT_PREVIOUS (`rows:124`): always | E `22678 by 61418` in h0..h+4 (the push lands outside his Drain Life channel) | M | = outside a channel (D1) | gc-genn |
| GN9 | the death line "It... it was pointless after all... This cannot be the way I fall..." | `inst:92-95` | 815010, 6141802 | E in dk..d+4, mn 1 mx 1 | M | = | gc-genn |
| GN10 | its sound 60390 | | | E `sound 2d 60390` in dk..d+4, mn 1 mx 1 | M | = (D4) | gc-genn |
| GN11 | the base 50 % rule 899705 | dead (the C++ AI) | deleted (`rows:60`); 6141806 says the line instead | GN7's mx 1 (a second source would say it twice) | M | = (D9) | gc-genn |
| GN12 | the half line again in a later fight after an evade | `Reset` clears the flag | 6141806 re-armed at `EnterCombat` | none: needs an evade under 50 % and a second fight; both re-arm by construction | M | = | none |
| GN13 | the half line's sound 60389 (81055's own) | `DoScriptText` | `DoScriptText` (TALK) | E `sound 2d 60389` in h0..h+4, mn 1 mx 1 | M | = | gc-genn |

## 1.9 Celia (61263) and Mortimer (61264) Harlow, "HA", "MO"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HA1 | Celia's aggro yell "Mortimer, it would appear we have someone here to interrupt our plans!" | `inst:65-68` | 815011, 6126301 | E in p..a+4, mn 1 mx 1 | M | = | gc-harlow |
| HA2 | its sound 60400 | | | E `sound 2d 60400` in p..a+4, mn 1 mx 1 | M | = (D4) | gc-harlow |
| HA3 | Corruption 11671 at 6 s, then 6 s | `celia:75-83` | 6126309 (phase 0) | E `11671 by 61263` in a+5..a+10 | M | = | gc-harlow |
| HA4 | Immolate 25309 at 8 s | `celia:55-63` | 6126307 | E `25309 by 61263` in a+7..a+13 | M | = | gc-harlow |
| HA5 | Shadow Word: Pain 2767 at 11 s | `celia:65-73` | 6126308 | E `2767 by 61263` in a+10..a+15 | M | = | gc-harlow |
| HA6 | under 50 %: the dragonkin display 8249 | `celia:36-41` | 6126305 MORPH 8249, phase 1 (repeat 1 s, D5) | `.npc info` at Celia at hc+4: E `DisplayID: 8249 ` | M | = | gc-harlow |
| HA7 | under 50 % her phase-0 spells stop | the else branch skipped | phase 1: 6126307-09 masked, timers frozen | forbid `25309 by 61263\|2767 by 61263\|11671 by 61263` in hc+5..hc+30 | M | = (D5) | gc-harlow |
| HA8 | Blast Wave 13021 25 s after she crossed, not before | `celia:43-51`, its timer counting only under | 6126310 in phase 1, initial 25 s, frozen in phase 0 | forbid `13021 by 61263` in hc..hc+22; E `13021 by 61263` in hc+22..hc+30 | M | = (D5) | gc-harlow |
| HA9 | the death line "All of our progress, our influence... What a pointless end..." | `inst:96-100` | 815012, 6126302 | E in dk..d+4, mn 1 mx 1 | M | = | gc-harlow |
| HA10 | its sound 60399 | | | E `sound 2d 60399` in dk..d+4, mn 1 mx 1 | M | = (D4) | gc-harlow |
| HA11 | after an evade the native display 19140 | `Reset` `SetDisplayId(native)` | 6126304 EVADE: MORPH 0, phase 0 | `.npc info` at ev+12: E `DisplayID: 19140 ` | M | = | gc-harlow-reset |
| HA12 | after an evade full health | the core | the core | Lua `celia=<hp>/<max>` at ev+13: E `celia=14899/14899` | M | = | gc-harlow-reset |
| HA13 | after an evade, a new fight starts over 50 %: phase-0 spells, Blast Wave not before 25 s under | `Reset` re-arms the timers | phase 0 (EVADE `SET_PHASE 0`; `EnterCombat` keeps the phase) | E `11671 by 61263` in a2+5..a2+10; forbid `13021 by 61263` in a2..a2+14 | M | = | gc-harlow-reset |
| HA14 | healed back over 50 %: phase-0 spells again, the dragonkin shape kept | the else branch, no display change | 6126306 SET_PHASE 0 only | none: no heal in reach (`.modify hp` sets the max too) | M | = | none |
| MO1 | Mortimer's aggro yell "You will not take what is mine!" (30138) | `mort:77-80` `MonsterYell(30138)` | 6126408, TALK yell 30138 | E in p..am+4, mn 1 mx 1 | M | = | gc-harlow |
| MO2 | its sound or emote | none (`Object.cpp:3239-3245`) | the broadcast's: none in the base (D3) | none: 30138 has no sound or emote (section 6 point 5 confirms per world) | M | = (D3) | none |
| MO3 | Holy Strike 2495 at 9 s | `mort` over 50 % | 6126405 | E `2495 by 61264` in am+8..am+13 | M | = | gc-harlow |
| MO4 | Consecration 20924 at 12 s | | 6126406 | E `20924 by 61264` in am+11..am+16 | M | = | gc-harlow |
| MO5 | under 50 %: the dragonkin display 143 | `mort` | 6126403 MORPH 143 | `.npc info` at Mortimer at hm+4: E `DisplayID: 143 ` | M | = | gc-harlow |
| MO6 | under 50 % his phase-0 spells stop | | 6126405-06 masked | forbid `2495 by 61264\|20924 by 61264` in hm+5..hm+30 | M | = (D5) | gc-harlow |
| MO7 | Blast Wave 13021 25 s after he crossed | | 6126407 | forbid `13021 by 61264` in hm..hm+22; E `13021 by 61264` in hm+22..hm+30 | M | = (D5) | gc-harlow |
| MO8 | the death yell "Father..." (30139) | `mort:82-85` | 6126409 | E in dk..d+4, mn 1 mx 1 | M | = | gc-harlow |
| MO9 | its sound or emote | none | the broadcast's: none in the base (D3) | none: as MO2 for 30139 | M | = (D3) | none |
| MO10 | after an evade the native display 19160 | `Reset` | 6126402 | `.npc info` at ev+12: E `DisplayID: 19160 ` | M | = | gc-harlow-reset |
| MO11 | after an evade full health | the core | the core | Lua `mort=<hp>/<max>`: E `mort=16899/16899` | M | = | gc-harlow-reset |

## 1.10 The Harlow Family Chest, "CH"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CH1 | the chest stands from the load (spawntimesecs 604800 > 0) | base | base | E `go+ 2020027` (the wire's object line) in w..w+12 at the Setup hop; mx 1 to d+10 | M | = | gc-harlow |
| CH2 | Celia's death respawns it if it is gone | `inst:97` -> `ScriptedInstance.cpp:44-45`: nothing, it stands | `rows:119` -> `ScriptCommands.cpp:439-440`: nothing, it stands | CH1's mx 1 to d+10 (no second spawn line) | M | = | gc-harlow |
| CH3 | looted before Celia dies, her death brings it back in 3600000 s (1000 h) | `HOUR * IN_MILLISECONDS` taken as seconds | the same value | none: a 1000 h timer is not observable (GC2 item 3) | U | = | none |
| CH4 | its loot (2020027: 61318-61321 at 25 %, 61322 at 5 %) | base | base | none: base loot, the same rows | M | = | none |

## 1.11 The state after a load ("L")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | a boss killed stays dead after the map unloads | the creature's respawn time, saved by the core | the same | after the walk out, 25 s and the walk in: Lua `holtz=dead\|none` at in2+12 (TargetByName at his spawn) | M | = | gc-reload |
| L2 | the instance data after the load | nothing saved: `Instance data 0 = 0` | `GenericInstanceData` loads slot 0 = 1 (W1's write) | `.debug instancedata 0` at in2+14: E `Instance data 0 = [01]`, the same digit as the Setup's W1 | M | world proof again | gc-reload |
| L3 | nothing else to save | no `Save` / `Load`: no boss state, no door | no slot written by a rule | none: the C++ is stateless across a load | M | = | none |

## 1.12 Trash, objects, areatriggers and quests ("T", "X", "QS")

| # | Mechanic | Card |
|---|---|---|
| T1 | Packmaster Ragetooth: AggressorAI, list 180168 (5484 at 0 s / 30 s, 11660 at 2 s / 12 s); no line, no script on either side | none: base, the same rows on both |
| T2 | Horsemaster Levvin: list 180216; the horse pair's link (flag 3) | none: base |
| T3 | Greymane trash say at 90 % (899707, 899710, 899711, 899713, 899715 chance 25; 899719 chance 50; texts 60350-60360) | none: base EventAI on both; chance rules |
| T4 | Greymane Footman Shield Block 15062 at 25 % (2200029) | none: base |
| T5 | Darkpelt Rager Enrage 28131 at 45-55 % (2200033) | none: base |
| T6 | the Greymane and worgen lists (180149, 180152, 180153, 180155, 180165, 180172-180174) | none: base |
| T7 | critters (Rat, Raven, Lovely Pink Fox) | none: base |
| X1 | areatrigger 5014 takes a level 40+ player in | gc-entrance (the walk in, `IsInInstance()`); gc-reload |
| X2 | areatrigger 5015 takes a player out | gc-reload (the walk out) |
| X3 | the level 40 rule of 5014 | none: One is 60 |
| X4 | the quest and lore objects (lock 43) and the text objects | none: base |
| X5 | chairs and decorations | none: base |
| QS1 | the quests that count inside: 40841 (Dawnstone Plans), 40849 (Genn Greymane Must Die!, his head), 40881 ("On the Powers of Blood"), 40942 (the Harlows) | none: base quest data and loot, no module or rows line; section 6 point 14 |

## 1.13 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | Genn's Fear at 50 % | `DoCastSpellIfCan(target, 22678)` with no flags: CAST_FAIL_IS_CASTING while he channels Drain Life (or casts anything), never retried (`inst:233-234`, `CreatureAI.cpp:135`) | CF_INTERRUPT_PREVIOUS: it breaks the channel and always fears (B149, decided 2026-10-11) | **C++ (module) defect, GC2 item 1**, medium (a half-health Fear lost in roughly one fight of five, by the channel's share of his time) | GN8 avoids it (the push outside the channel); a card that pushes inside the channel would read it red on C++ |
| D2 | the Knight's Hammer of Justice target | the top-aggro player | the victim | kept, low: the same unit unless a pet or another player tanks above One's threat; a rows fix needs a top-aggro-player target type the rows lack | nobody (KN3) |
| D3 | Mortimer's yells 30138 / 30139 | `MonsterYell(textId)`: the text only, no sound, no emote, language 0 | TALK yell -> `DoScriptText`: the broadcast's sound and emote, its language | none in the base data (30138 / 30139: sound 0, emote 0, language 0; both sides yell); a difference only if a world's broadcast rows differ (section 6 point 5) | MO1, MO8 (the text); MO2, MO9 (none) |
| D4 | the sound of the twelve instance lines | `PlayDirectSound(id)` always sends | `DoScriptText` sends only if `GetSoundEntry(id)` exists, else logs "invalid sound id" | none in the base data (`tw_world_sound_entries.sql` holds every id; FH's custom 60706 played on rows); section 6 point 6 confirms per world | every `sound 2d` clause; FERR |
| D5 | the phase switch and a refused cast's retry | each update | the HP rule repeats every 1 s on a 500 ms tick; CHECK_RESULT retries at the next tick | none: at most 1.5 s late; the windows allow it | HA7, HA8, MO6, MO7 hold both |
| D6 | the instance data and the AI class | `instance_gilneas_city` (data 0 stays 0); the scripts' AI classes | `GenericInstanceData` (0 = 1); `CreatureEventAI` | by design: the world proof | W1, W2, L2 |
| D7 | the restore's columns | | `rst:5-13` write `script_name` and `flags_extra` 0 besides `ai_name` / `spell_list_id`; the values equal the base, against the rule "a restore puts back only the columns its migration sets" (CG D6, FH D6) | restore note, low | nobody |
| D8 | Sutherland's and Greystone's AI | `AggressorAI` (no `ai_name`, no script) | `CreatureEventAI` (`rows:30`, `:32`): the yell rules need it | kept, low: both run the list in combat (`AggressorAI.cpp:60-69`, `CreatureEventAI.cpp:945-973`) and neither has a base rule (section 6 point 4) | SU5, GS5 (equal expected); SU6, GS6 record it |
| D9 | the base say rules 899708 / 899712 and Genn's 899705 | dead under the C++ AIs | deleted, so EventAI does not wake them | none by design (the restore puts them back) | KN4, NB3 (none); GN11 via GN7's mx 1 |
| D10 | the instance's zone pull | `SetInCombatWithZone` behind `!IsInCombat()` never runs (`inst:40-41`) | no row (`gen` notes it) | none: nothing on either side; the dead code is GC2 item 2 | nobody |

Equal by construction: the twelve instance lines' text, type and language (the broadcast copies, `rows:40-55`); the timers' freeze out of
phase (`CreatureEventAI.cpp:990-992` against the C++'s per-branch timers); the half thresholds (`HealthBelowPct(50)` and `< 50.0f`
against the truncated `<= 49`); the morphs and the native display at spawn and evade; the chest's respawn (a no-op while it stands, both);
the rain (rain, grade 2.0, permanent, any player); CF_FORCE_CAST and the immediate retry against CHECK_RESULT; one spell source per
caster (B63); the base lists, quests, objects and triggers.

## 1.14 Under the loaded module (what the as_rows state adds on a C++ world)

| Rows the package writes | Acts on a C++ world? | Why |
|---|---|---|
| `ai_name` EventAI on 61263 / 61264 / 61365 / 61390 / 61418 (`rows:24-28`) | no | the script found by name wins (`CreatureAISelector.cpp:44-46`); their EventAI rules never run |
| `spell_list_id` 0 on 61365 / 61390 / 61418 | yes, without effect | the C++ AIs never run a list |
| `ai_name` EventAI on 61419 / 61422 (already EventAI) and 61421 / 61423 (`rows:29-32`) | yes | 61421 / 61423 change from `AggressorAI` to `CreatureEventAI` (D8): the list still runs |
| the six aggro / death rule pairs of the instance's lines (`rows:61-76`) | no | condition 43001 is false where `instance_gilneas_city` runs: no doubled yell or sound beside the instance's |
| Mortimer's 6126408 / 6126409, Celia's and Genn's other rules | no | their AI is the C++ |
| the deleted 899705 / 899708 / 899712 | yes, without effect | they were dead under the C++ AIs |
| the rain script 815001 (`rows:151-161`) | no | its `map_player_script` row carries 43001 |
| broadcast texts 815001-815012 | yes, inert | read only by the rules above |

Verdict: under the loaded module nothing doubles; every clause expects the same on a C++ world with or without the package (W2's AI
name records which). The old a10 Krok 8 ("the module loaded, no doubled yells") is now every yell's `mx 1` on a C++ world that carries
the package.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a10 (304 lines) | RN1, HZ1-HZ4, SU1-SU4, BO1-BO4, GS1-GS4 (the sounds by eyes), KN1, KN2, NB1, NB2 (combat log), GN1, GN3-GN5, GN7, GN8, GN9, HA1, HA3-HA6, HA8, HA9, HA11, MO1, MO3-MO5, MO8, MO10, CH1 (`.gobject near`), Krok 8 (the module reloaded) | partly: `console = "module unload/load"` (forbidden since); One leveled to 45 and back (a crash leaves him 45); pulls by `.gm visible on` + `.damage 1` (not played); no world proof; the sounds by eyes though the wire has them; the chest by `.gobject near` | removed: rewritten into the cards of 5 |
| a10-d6 (314 lines) | a10 plus the B175 "discovered unknown area" forbids | the same; the d6 pin is gone | removed: rewritten |
| a10c (272 lines, C++ on i2) | a10 Krok 1-7 | the same, no module lines, no world proof; the twin form is gone | removed: rewritten |
| a10i3 (277 lines, rows on i3) | a10-d6 Krok 1-7 | the same | removed: rewritten |

Rewritten 9 (a10's Krok 1 into gc-entrance, Krok 2 into gc-holtz / gc-sutherland / gc-blackcowl / gc-greystone, Krok 3 into
gc-greymanes, Krok 4 into gc-genn, Krok 5 and 7 into gc-harlow, Krok 6 into gc-harlow-reset; Krok 8 into every yell's `mx 1`, 1.14),
new 1 (gc-reload), removed 4 (none kept).
`MAP.tsv` lines 176-179 and `INDEX.md` lines 19-22 go with them.

## 3. Gap classes (every E and U line)

- **E** (2): RN1, RN3 (the rain: trt's wire log has no SMSG_WEATHER line, `wire.rs` names none; a person judges the shot). A trt wire
  line for SMSG_WEATHER (type, grade) would make both M (8.2, trt note).
- **U** (1): CH3 (a 1000 h respawn timer).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), a level 60 warrior at his level (no `.levelup`: a10's level-down to 45 is gone), `.god
on` in the Setup. The bosses' spells are read on the wire (`X by Y`): the server sends the cast whether it lands, misses or is resisted,
so a level 60 One sees every cast without a level change; what a spell does to One (the Fear, the stun, the curse) is not read. GM only
for the setup and the reads (`.gm on/off`, `.god on`, `.instance unbind 815`, `.go creature|xyz`, `.damage`, `.debug instancedata`,
`.npc aiinfo`, `.npc info`, `.gps`), each that stands in for a player act marked `# FALLBACK`. No bot commands.

## 5. Card plan (10 cards)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| gc-entrance | `_dungeon` | i2 (or i1 / w2) | i3 (or w1) | Setup; In | W1, RN1, X1 | 60 s |
| gc-holtz | `_dungeon` | i2 | i3 | Setup; Pull; Death | W1, W2, HZ1-HZ5 | 90 s |
| gc-sutherland | `_dungeon` | i2 | i3 | Setup; Pull; Death | W1, W2, SU1-SU6 | 90 s |
| gc-blackcowl | `_dungeon` | i2 | i3 | Setup; Pull; Evasion; Death | W1, W2, BO1-BO6 | 100 s |
| gc-greystone | `_dungeon` | i2 | i3 | Setup; Pull; Death | W1, W2, GS1-GS6 | 90 s |
| gc-greymanes | `_dungeon` | i2 | i3 | Setup; Knight; Noble | W1, W2, KN1, KN2, NB1, NB2 | 120 s |
| gc-genn | `_dungeon` | i2 | i3 | Setup; Pull; Half; Death | W1, W2, GN1-GN11, GN13 | 130 s |
| gc-harlow | `_dungeon` | i2 | i3 | Setup; Pull; Half; Death | W1, W2, CH1, CH2, HA1-HA10, MO1, MO3-MO8 | 170 s |
| gc-harlow-reset | `_dungeon` | i2 | i3 | Setup; Half; Evade; Again | W1, W2, HA11-HA13, MO10, MO11 | 150 s |
| gc-reload | `_dungeon` | i2 only | i3 only | Setup; Done; Out; In; Reads | W1, L1, L2, RN3, X1, X2 | 150 s (+ the wait) |

Every card runs on both worlds (gc-reload on the 20 s UnloadDelay worlds only). Expected reds: none; D1 is not read (GN8 is timed
outside the channel), D3 and D4 are equal in the base data (section 6 points 5 and 6 confirm per world). A rows world needs the as_rows and a world start after it
(condition 43001 and the `map_player_script` row load at start): W2's AI name says the package is there; the yells' absence with W1 = 1
says the world started before it.

### 5.1 Card spec for `gc_cards.py`

Write `test-cases/Gilneas-City/gc_cards.py` on the pattern of `Frostmane-Hollow/fh_cards.py` (and `Karazhan-Crypt/kc_cards.py`):
`jstr` ... `render`, `write_card`, `update_map`, `pick_alive`, `gm_kill`, `kill_around`, `hp_to`, `new_instance`, `lab_proof`,
`engage_at_spawn`, `esc`, `EC`, `FERR`. `OUTSIDE`, `UNBIND`, `ENTRANCE` as in 1.3. Each card's `[card]`: `dungeon = "Gilneas City"`,
`suites = ["Gilneas City"]`, `covers = ["modules/mod-gilneas-city/"]`, `depends` = the module, `rows:GilneasCity`, `trt:crates/trt/`;
a header comment naming its C++ run and its rows run (5). Quotes cite the row ids. English text. `retire` removes
`_dungeon/{a10,a10-d6,a10c,a10i3}` and their `MAP.tsv` / `INDEX.md` lines.

Rules every card keeps (the lessons of GN / MA / CG / FH / KC 9.x):
- **Setup premises, said.** The unbind answered from outside (a new instance), W1 (`Instance data 0 = [01]`, recorded), W2 at the
  card's unit (either class, recorded), the unit's `seen <entry> hp` at its hop. W1's and W2's replies are waited for (`wait_for`, 20 s)
  and their premise windows are 22 s: i3 stalls 6-7 s (CG 9.4). W2's pick is followed by a `.gps` round trip (the barrier) before
  `.npc aiinfo`. A premise failure is "nelze posoudit". The premises hold before any control step (no pull before W1 / W2 answered).
- **Matchers fit both modes.** A chat clause holds the literal both sources carry (the C++ raw strings and the broadcast texts are the
  same, `rows:40-55` against `inst:45-100`); a sound is `sound 2d N` on both; a spell is `X by Y` (never `start`: Blast Wave and
  Consecration are instant); the AI class premise holds both class names as alternatives; W1's premise holds both digits.
- **The pull is at the spawn.** `.go creature <guid>` with GM on (no aggro, off every threat list), mark `p`, then `.gm off` there is
  the pull (the unit stands at 0 yd); `wait_for` the first `attack start by <entry>` sets `a`; the GM hit `.damage 1` after 10 s
  without it is the FALLBACK (`pull_loops`). No `.gm off` before `p` (MA 9.1 finding 1); no `.gm on` inside a fight unless the step
  means the evade (GN 9.1 finding 1). The Harlows: `.go xyz -959.36 2953.31 166.32 815` (their midpoint, said), mark `p`, `.gm off`;
  `wait_for` `attack start by 61263` (a) and `attack start by 61264` (am), each with its own FALLBACK hit.
- **Lines before a window.** Every aggro line comes on the pull's first tick: its window opens at `p`, the mark set before `.gm off`,
  never at `a`. Every death line comes on the killing hit: its window opens at `dk`, the mark set before the kill. A line that might
  still come before a step's first mark is read from the chat memory (`trtheard`) in the step after.
- **Names.** trt replaces the whole words One / Two / Three / Mago / Kleri in card strings; no Gilneas City unit or line holds one as a
  whole word ("someone" is safe), but every unit name and line goes through `esc` anyway. Pick by name only near the spawn
  ('Greymane Knight' and 'Greymane Noble' have 20 and 17 spawns: pick the nearest after the hop). Hostility in Lua under GM is nil:
  any Lua that must tell One from a unit picks by `UnitRace` / `UnitName`, never `UnitFactionGroup`.
- **Kills.** `hp_to` pushes to 45 % for a 50 % rule (`HealthBelowPct` and `<= 49` both under; the client rounds up) and 48 % for
  Blackcowl's 45-55 % window. A boss's death is a gated kill (`until` on `UnitName('target')`, `.damage <health_max>`, FALLBACK) with
  `dk` set before it. Units the card does not fight die by `gm_kill` (FALLBACK). `.respawn` is never used. An object is read by the
  wire's `go+` / `go-`, never by `.gobject near`.
- **Windows.** No window is cut by its step's end: each step holds to its last window's end (`{ melee = true }` before a long wait). The
  25 s Blast Wave windows end inside the Half step.
- FERR from Setup in every card (D4's "invalid sound id" would show there); `.god on`: One never dies, no line of One's death is read.

**gc-entrance** (W1, RN1, X1), timeout 120.
- Setup: `OUTSIDE`, `UNBIND` (answered), `.gm off` outside.
- "In": `walk_to` -1096.8 2234.8 (5014), `until` `IsInInstance()` (mark `in`), `.gps` at in+2; W1 (GM on for the reads); shots at in+8
  and in+20 facing the street (`face` to -1100 2332, Holtz's street). Checks: X1, RN1 (E), W1.

**gc-holtz** (W1, W2, HZ1-HZ5), timeout 200.
- Setup: new instance, W1, `.go creature 2575853` (SETUP), W2 at Holtz (`CreatureEventAI` on both: the premise records the AI name
  only), `seen 61419 hp`, `kill_around` 6 yd (FALLBACK).
- "Pull": mark `p`, `.gm off`, `wait_for` `attack start by 61419` (`a`), hold to a+9 (`{ melee = true }`). Checks: HZ1, HZ2, HZ5.
- "Death": mark `dk`, the gated kill (`d`), hold to d+5. Checks: HZ3, HZ4.

**gc-sutherland** (W1, W2, SU1-SU6), timeout 200. As gc-holtz at 2575854: W2 premise `AggressorAI|CreatureEventAI` (SU6 recorded);
"Pull" holds to a+13. Checks: SU1, SU2, SU5; SU3, SU4.

**gc-blackcowl** (W1, W2, BO1-BO6), timeout 220.
- Setup: new instance, W1, `.go creature 2575855` (SETUP, his live spot), W2, `seen 61422 hp`.
- "Pull": mark `p`, `.gm off`, `wait_for` `attack start by 61422` (`a`), hold to a+10. Checks: BO1, BO2, BO5.
- "Evasion": `hp_to('Dustivan Blackcowl', 48, 'h0', 'h')`, hold to h+4. Check: BO6.
- "Death": `dk`, the gated kill, hold to d+5. Checks: BO3, BO4.

**gc-greystone** (W1, W2, GS1-GS6), timeout 200. As gc-sutherland at 2575856 (his live spot); "Pull" holds to a+9. Checks: GS1, GS2,
GS5; GS3, GS4.

**gc-greymanes** (W1, W2, KN1, KN2, NB1, NB2), timeout 260.
- Setup: new instance, W1, `.go creature 2576039` (SETUP), pick the nearest 'Greymane Knight', W2 (`greymane_knightAI|CreatureEventAI`),
  `kill_around` 8 yd sparing the picked knight (FALLBACK).
- "Knight": mark `p`, `.gm off`, `wait_for` `attack start by 61365` (`a`), hold to a+23. Checks: KN1, KN2. Then `.gm on`, its
  `gm_kill`.
- "Noble": `.go creature 2576006` (SETUP), pick the nearest 'Greymane Noble', `.gps` barrier, `.npc aiinfo` (premise
  `greymane_nobleAI|CreatureEventAI`), `kill_around` 8 yd, mark `p2`, `.gm off`, `wait_for` `attack start by 61390` (`a2`), hold to a2+21.
  Checks: NB1, NB2 (their windows on `a2`).

**gc-genn** (W1, W2, GN1-GN11, GN13), timeout 280.
- Setup: new instance, W1, `.go creature 2575858` (SETUP), W2 (`genn_greymaneAI|CreatureEventAI`), `seen 61418 hp`, `kill_around` 15
  yd (FALLBACK).
- "Pull": mark `p`, `.gm off`, `wait_for` `attack start by 61418` (`a`), hold to a+12 (melee). Checks: GN1-GN5.
- "Half": at a+12 (his first Drain Life starts at a+4; the push comes after its channel, section 6 point 11 gives the duration; if it
  is over 7 s the push moves to its end + 1 s), `hp_to('Genn Greymane', 45, 'h0', 'h')`, hold to max(h+5, a+17). Checks: GN7's mn,
  GN8, GN13, GN6 (to a+16).
- "Death": mark `dk`, the gated kill (`d`), hold to d+5. Checks: GN9, GN10, GN7's mx (h0..d+4, GN11).

**gc-harlow** (W1, W2, CH1, CH2, HA1-HA10, MO1, MO3-MO8), timeout 340.
- Setup: new instance, W1, `.go creature 2574990` (SETUP; mark `w` before the hop: CH1's `go+ 2020027`), W2 at Celia
  (`boss_celiaAI|CreatureEventAI`), `seen 61263 hp`, `seen 61264 hp`.
- "Pull": `.go xyz` to the midpoint (GM on), mark `p`, `.gm off`, `wait_for` both `attack start` lines (`a`, `am`), hold to a+16
  (melee on Celia). Checks: HA1-HA5, MO1, MO3, MO4 (MO windows on `am`).
- "Half": `hp_to('Regent-Lady Celia Harlow', 45, 'hc0', 'hc')`, at once `hp_to('Regent-Lord Mortimer Harlow', 45, 'hm0', 'hm')`;
  `.npc info` at Celia (hc+4) and at Mortimer (hm+4), each after a pick and a `.gps` barrier; hold to max(hc, hm)+31 with the melee
  hold on Celia. Checks: HA6, HA7, HA8, MO5, MO6, MO7.
- "Death": mark `dk`; Mortimer's gated kill, then Celia's (`d` after the second); hold to d+10. Checks: HA9, HA10, MO8, CH1's mx
  and CH2 (w..d+10).

**gc-harlow-reset** (W1, W2, HA11-HA13, MO10, MO11), timeout 300.
- Setup: as gc-harlow.
- "Half": the midpoint pull (as gc-harlow, `a`), at a+3 both pushes to 45 % (`hc`, `hm`), `.npc info` at Celia (premise `DisplayID:
  8249 `: the shape this step is about, said), hold to hc+6.
- "Evade": `.gm on` (mark `ev`: both drop One and go home), wait 12 s; at ev+12 pick Celia, `.gps`, `.npc info`; pick Mortimer, `.gps`,
  `.npc info`; Lua `celia=` / `mort=` (UnitHealth / UnitHealthMax by a name pick) at ev+14. Checks: HA11, HA12, MO10, MO11.
- "Again": back to the midpoint (GM on), mark `p2`, `.gm off`, `wait_for` `attack start by 61263` (`a2`), hold to a2+14. Check: HA13.
  Then both by `gm_kill`.

**gc-reload** (W1, L1, L2, RN3, X1, X2), timeout 420, i2 / i3 only.
- Setup: new instance, W1 (records the digit), `.go creature 2575853` (SETUP), Holtz's `gm_kill` (FALLBACK: his fight is gc-holtz's),
  premise `holtz=dead`.
- "Out": `ENTRANCE` (SETUP hop back), `.gm off`, `walk_to` -1091.2 2232.2 (5015), `until` not `IsInInstance()` (mark `out`), `.gps` at
  out+3. Check: X2.
- "In": wait 25 s outside (the 20 s unload), `walk_to` -1096.8 2234.8 (5014), `until` `IsInInstance()` (mark `in2`), `.gps` at in2+2, a
  shot at in2+8. Checks: X1, RN3 (E).
- "Reads": `.go creature 2575853` (SETUP), `TargetByName('Matthias Holtz')` -> `holtz=dead|none` at in2+12, `.debug instancedata 0` at
  in2+14, hold to in2+20. Checks: L1, L2.

## 6. Open SELECTs (the lab, read-only)

Fifteen points; the literal SELECTs are in this worktree's the port notes (copied to's
the port notes); 230 answers there, then a section 9.x here. Points 1, 2, 5 and 6 matter first.

1. `creature_template` (`ai_name`, `script_name`, `spell_list_id`, `flags_extra`, `faction`, `unit_flags`, `health_max`,
   `display_id1`, `detection_range`, `loot_id`) of 61263, 61264, 61365, 61390, 61418, 61419, 61420, 61421, 61422, 61423, 61605 on
   i1, i2, w2, i3, w1: which worlds carry `gilneas_city_as_rows.sql`.
2. `map_template` 815 `script_name` per world; the startup log lines: the module's "registered" / "disabled" line, any "script not
   found" line for `instance_gilneas_city`, `boss_celia`, `boss_lord_mortimer`, `genn_greymane`, `greymane_knight`, `greymane_noble`,
   and any `creature_ai_events` / `_scripts` error naming 899705 or 61xxx per world.
3. `conditions` 43001 per world, and the world's start time against the time the as_rows went in (43001 and `map_player_script` load
   at start).
4. `creature_ai_events` / `_scripts` WHERE the creature is 61263, 61264, 61365, 61390, 61418, 61419, 61421, 61422, 61423 per world
   (the base rules beside the package's; 899705's script: the base has no `creature_ai_scripts` row 899705).
5. `broadcast_text` 815001-815012, 81055, 30138, 30139 (text, `chat_type`, `sound_id`, `language_id`, `emote_id1`) per world (D3).
6. `sound_entries` (the core's table, `ObjectMgr.cpp:7401`) 60382-60392, 60399, 60400 per world (D4).
7. `creature` 2574990, 2574991, 2575852-2575858, 2576006, 2576039, 2578268 (position, `spawntimesecsmin/max`, `movement_type`) per
   world; every spawn of 61263, 61264, 61418, 61419, 61421-61423.
8. `creature_linking` WHERE either guid is a map-815 spawn, per world (the base has one horse pair; R-changes would show).
9. `gameobject` 5015837 (`spawntimesecsmin/max`, state) and `gameobject_template` 2020027 (`type`, `data0`-`data3`) per world;
   `gameobject_loot_template` 2020027.
10. `creature_spells` 180150, 180154, 180166-180171 (spells, timers, `castFlags`) per world.
11. `spell_template` 17620 (`durationIndex` -> the duration, channel), 22678, 853, 18368, 10945, 17312, 11711, 21551, 13021, 25309,
    2767, 11671, 2495, 20924, 8402, 6060, 13019, 13608, 8413, 11574, 12540, 15583, 5277, 8380, 11605, 17142 (`castingTimeIndex`,
    `rangeIndex`): one world.
12. `areatrigger_teleport` / `areatrigger_template` 5014, 5015 per world.
13. `map_player_script` WHERE `map` = 815 and `generic_scripts` 815001 per world.
14. `quest_template` 40841, 40849, 40881, 40942 (`ReqCreatureOrGOId*`, `ReqItemId*`, `ReqSourceId*`) and any other quest whose
    objective is a map-815 unit or object; `instance_data_slot` WHERE `map` = 815; `pool_creature` / `game_event_creature` /
    `creature_groups` naming a map-815 guid.
15. `creature_movement` WHERE `id` IN (2575855, 2575856, 2578268) (point count and the first points).

`Instance.UnloadDelay` is known (20000 on i2 / i3, 1800000 on i1 / w1 / w2): no SELECT.

## 7. Notes for the first runs (guesses, said)

- The wire `X by Y` at level 60: a10 lost Shadow Bolt and Corruption in the combat log at 60 (a10-20261004, K3-K5), but the wire's
  cast line comes whether the spell lands; if a run shows no `X by Y` for a cast the C++ surely made, the fallback is a10's `.levelup
  One -15` in the Setup and `.levelup One 15` in a Teardown that runs on abort (said in the card, not taken first).
- Genn's push (GN8): the C++ refuses the Fear while he channels Drain Life (D1). The push at a+12 sits after the first channel (a+4 plus
  its duration, section 6 point 11) and before the second (a+24 at the earliest). A red GN8 on C++ with a `17620 by 61418` inside
  h0-8..h0 names D1, not the card.
- The Harlows: no link; the midpoint pull takes both by the 5 yd floor. If one stays out (`attack start` missing after 10 s), its
  FALLBACK hit pulls it and the quote says so. Celia and Mortimer both cast Blast Wave (13021): every clause names its caster.
- Celia's and Mortimer's casts go to a random attacker: with One alone, One. Blast Wave is a point-blank spell; One in melee is inside it.
- MO2 / MO9 (D3): the base 30138 / 30139 carry no sound and no emote, so both sides yell the bare text. If section 6 point 5 shows a
  world whose rows differ, MO2 / MO9 get a clause (`sound 2d <id>` mx 0, the C++ reference) and D3 becomes a rows-side data note.
- The patrollers (Blackcowl, Greystone): `.go creature` lands at the live spot; a pull there may bring a trash group they pass;
  `kill_around` 8 yd before the pull (FALLBACK).
- The rain shot: RN1 / RN3 need the client to draw it; the shots face the street (a roof hides it indoors).
- W1's write on a rows world stays in the instance's save (slot 0 = 1); nothing reads slot 0, and every card makes a new instance.
- Ten cards make ten new instances: `CheckInstanceCount` exempts a GM and every card enters under `.gm on` (GN 9.1).
- A rows world whose W2 says `AIName: EventAI` but whose yells are missing started before the as_rows went in (43001 loads at start):
  "nelze posoudit" for the yells, a world restart, not a rows defect.

## 8. Coverage check (Opus, 2026-11-02)

Board task GC1 box 1. An independent inventory of map 815 from the base SQL and every update (map 815's spawns are only in the base
dumps; no update touches them): every `creature` entry spawned on 815 (25 entries, 340 spawns), its `ai_name`, `script_name`, spell
list, EventAI rules, linking and path; every `gameobject` on 815 (269, by type); `areatrigger_teleport` to or from 815; the quests that
name the city; against the module C++ (one instance script, five creature scripts) and the d6 as_rows at 58823607a with its generator.

### 8.1 Every row to its card

Read by a card: W1, W2, RN1, RN3, HZ1-HZ5, SU1-SU6, BO1-BO6, GS1-GS6, KN1, KN2, NB1, NB2, GN1-GN11, GN13, HA1-HA13, MO1, MO3-MO8,
MO10, MO11, CH1, CH2, L1, L2, X1, X2 (71; RN1 and RN3 by a shot).
No card: RN2, HZ6, BO7, GS7, KN3, KN4, NB3, GN12, HA14, MO2, MO9, CH4, L3, T1-T7, X3-X5, QS1 (24, each with its reason), CH3 (U).

### 8.2 Rows notes and module defects

- **No rows defect found**: every module behaviour has its row, and every difference is kept with a reason (D2, D8), by design (D6,
  D9), equal in the base data (D3, D4: section 6 points 5 and 6 confirm per world) or a C++ defect (D1).
- **Restore note (D7)**: `gilneas_city_restore.sql` should put back `ai_name` and `spell_list_id` only, as CG's restore does now
  (`gen` writes `script_name` and `flags_extra` too).
- **Generator notes** (`gilneas_city.py`): RESPAWN_GO copies the module's 3600000 (GC2 item 3 decides the value for both);
  Mortimer's TALKs (datalong 1, the broadcast's sound) follow D3's answer; the restore re-inserts 899705, whose script id has no base
  `creature_ai_scripts` row (section 6 point 4; base data).
- **trt note**: an SMSG_WEATHER wire line (type, grade) would turn RN1 / RN3 from a shot into a read.
- **GC2 (module), a fix on a branch off fork/1181dev**:
  1. (D1) Genn's Fear: `DoCastSpellIfCan(pTarget, 22678, CF_INTERRUPT_PREVIOUS)` (`inst:234`), as the rows do since B149; after it,
     gc-genn may push inside the channel to prove it.
  2. Dead code, no behaviour change: the `SetInCombatWithZone` branch (`inst:40-41`, D10), `GetData64` and the guids only it reads
     (`inst:104-128`, `h` DATA_*), `GetRandomPlayers` (`inst:140-168`).
  3. The chest (`inst:97`): `HOUR * IN_MILLISECONDS` is passed where seconds are meant (1000 h), and the call is a no-op because the
     base spawns the chest at load (5015837, 604800 > 0), so it is lootable before the Harlows die. Either the call goes, or the chest
     spawns despawned (a negative spawn time, a d6 data change) and the call passes `HOUR`; the owner’s call, the rows follow.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every yell and sound has `mn 1 mx 1`; each spell clause has a window that ends before the spell's next repeat; HA7 / HA8 / MO6 / MO7 forbid the wrong phase; GN6 / KN1 / NB1 count one source; HA11-HA13 / MO10 / MO11 fall if the evade keeps the shape, the wound or the phase; L1 / L2 fall if the load breaks; KN4 / NB3 stay none because a 25 % rule cannot fall |
| 2. GM-set vs played | played: every pull (GM off at the spawn or the Harlows' midpoint), the walk in through 5014 and out through 5015, the melee. GM-set: the pushes, the kills, the evade (`.gm on`), the unbind |
| 3. places a player cannot reach | none: every hop is to a spawn in a door-less city; one computed point (the Harlows' midpoint, on their shared floor z) |
| 4. which world | W1 (the instance data, a world proof here) in every Setup, W2 (the AI class and name) at every card's unit; the header names each card's C++ and rows run |
| 5. shortcut kills | each boss is fought through his timers (Holtz a+9, Genn a+17, the Harlows a+16 and 31 s under half) before the gated kill; the kills are GM, said |
| 6. anchored windows | every window hangs on `in`, `w`, `p`, `a`, `am`, `a2`, `h0`, `h`, `hc`, `hm`, `dk`, `d`, `ev`, `out`, `in2` set by the act or a `wait_for` |
| 7. scaled | nothing scaled |
| 8. what the card does not see | the rain (a shot, no wire line); a spell's effect on One (Fear, stun, curse: only the cast is read); CH3 (U); D2 with One alone |
| 9. console errors | FERR from Setup in every card: D4's "invalid sound id" and any TALK error fall inside it |
| 10. staleness | `depends` = the module, `rows:GilneasCity`, `trt:crates/trt/` |

## Mechanic count

96 rows: M 93 (69 read by a card, 24 with no card: RN2, HZ6, BO7, GS7, KN3, KN4, NB3, GN12, HA14, MO2, MO9, CH4, L3, T1-T7, X3-X5,
QS1), E 2 (RN1, RN3, read by a shot), U 1 (CH3).
The four old cards read 43 of the 96 (RN1, the sixteen district lines and sounds, KN1, KN2, NB1, NB2, GN1, GN3-GN5, GN7-GN9, HA1, HA3-HA6,
HA8, HA9, HA11, MO1, MO3-MO5, MO8, MO10, CH1) with no world proof, the sounds by eyes, the chest by `.gobject near` and the module
switched by the console. 10 cards (gc-entrance, gc-holtz, gc-sutherland, gc-blackcowl, gc-greystone, gc-greymanes, gc-genn, gc-harlow,
gc-harlow-reset, gc-reload): 9 rewritten from a10 / a10-d6 / a10c / a10i3, 1 new (gc-reload); the 4 old cards removed. D1 is a module
defect (GC2 item 1), not read red (GN8 timed outside the channel); D2 and D8 kept rows differences; D3 and D4 equal in the base data;
D5-D7, D9, D10 have no failing read.

## 9. Reviews

Left for the reviews: the Opus review of this sheet (GC1 box 2) and of `gc_cards.py`, then the round-1 runs on i2 and i3 (section 9.x
each). Open for them: the lab’s answers to section 6 (points 5 and 6 confirm D3 and D4 per world, point 11 places GN8's push, point 1 says
which worlds carry the package); the choice of GC2 item 3 (the chest) by the owner.

### 9.1 Opus review (GC1 box 2, 2026-11-02)

Read against `gaps-checklist.md`, the lab’s section 6 (the port notes), the module (`mod-gilneas-city/src`) and GC2
86b9689b9; cards regenerated, lint 10 clean, the 10 dry runs resolve, `gc_cards.py --check` up to date. Cards are worded to the C++ with
GC2 (Fear with CF_INTERRUPT_PREVIOUS and retried, the dead code gone, option A: no chest call on Celia's death).

| # | Finding | Blocking | Fix |
|---|---|---|---|
| F1 | KN1, NB1 (mn 2 mx 2) and GN6 (mx 1) counted `X by Y`; every non-triggered cast writes `start X by Y` and `spell X by Y` (instants too, wire a47-20261020-102137), so one cast is two lines and a correct world goes red | yes | the counts read `start 18368 by 61365`, `start 10945 by 61390`, `start 21551 by 61418` (one line per cast); the timed TS windows (mn 1) keep `X by Y`; TS docstring corrected |
| F2 | NB1's second Mind Blast can wait out a Mind Flay channel (MF at 10-18 s, 3 s): up to a2+14, past the a2..a2+13 window | yes | window a2..a2+17; the third cast is a2+20 at the earliest; the step holds to a2+21 |
| F3 | a second knight or noble joining the fight (a knight stands 11.5 yd from the spawn, past the 11.1 yd `kill_around`; units of the card's name are spared) doubles KN1 / NB1 | yes (premise) | premise `attack start by 61365 on ` / `61390`, `per_caster = true`, mn 1 mx 1, from the pull to new marks `ke` / `ne` before the kill: a second attacker is `nelze posoudit`, not red |
| F4 | the `.gps` reads in gc-entrance (gp..gpe) and gc-reload (Out, In) had a bare `w(2)`; an i3 stall of 6-7 s puts the reply after the window: X1 / X2 red by setup | yes | `wait_for("chat", "X: ", 20)` after each `.gps`, then the end mark |
| F5 | literal fragility: gc-entrance read `X: -1100` after a walk that stops within a yard; gc-reload read `Map: 0 (Eastern Kingdoms)` (the map's name is the client DBC's) | yes | X1 also `X: -1099` / `X: -1101`; X2 `Map: 0 (` and `X: -1089` / `X: -1090` |
| F6 | gc-reload had no proof that the instance unloaded: L1 (`dead` or `none`) and L2 (the same digit) are both green without a load (KC F3) | yes (meaning) | the Customs plaque 5015087 (entry 2020012, type 5, DB state 1, 39.6 yd from the landing; no collision object) toggled to 0 in the Setup, premise `GO State: 0` at rw; read first in Reads, premise `GO State: 1` at rx |
| F7 | gc-harlow-reset: MO10 (native 19160) and MO11 (full health) were green had Mortimer never morphed | yes (premise) | `npc_info(MORT, "m")` in Half, premise `DisplayID: 143 ` |
| F8 | GC2 wording: GN8's quote, the genn header and D_TXT said "the C++ refuses the Fear inside a channel" | no | reworded: the push at a+12 is outside the a+4..a+9 channel, so the Fear is cast on either build; GC2 also fixes D1 |
| F9 | CH2's quote cited `ScriptedInstance.cpp:44-45` (Celia's DoRespawnGameObject), gone with GC2 option A | no | reworded: the C++ does nothing to the chest on her death, the rows' RESPAWN_GO is a no-op while it stands |
| F10 | the `inst:` / `celia:` line cites in quotes refer to the module before GC2 (lines moved by the dead-code removal) | no | kept: the function names in the quotes find them; refresh with the next regeneration that touches the quotes |

Checked and kept: the boss groups; each 45-48 % push as one sized GM hit with an 8 s guard; windows split at step borders (small gaps
only); the melee stop after `attack start` (One's swings stay out of the HP thresholds); Knight's Hammer in a+11..a+22 (the SHEET's
12-20 s); the `.npc info` reads at the end of Half (the shape holds until an evade); HP reads accepting points or percent; the literal
`DisplayID: 8249 ` (the reply is "DisplayID: %u (Native: %u)", the trailing space keeps 82490 out; expect texts are not trimmed); the
wire form `go+ 2020027`; gc-entrance's W2 at Holtz (EventAI everywhere, so it proves no world, but `lab = false` needs a mark `ai` and a
`.npc aiinfo`); HA13's Blast Wave forbid cannot fall on either world (Celia is over 50 %, phase 0, rule 6126306): the Corruption read is
the claim; GN6's Half forbid sees the next Mortal Strike (a+19 at the earliest) only if the push's guard re-hits. Every card plays as a
player at the pull (walk-in first, GM hit only as the said FALLBACK); C++ and rows read the same clauses (no world-split clause). Every
SHEET row is carded or in 8.1's not-carded list with its reason (24 rows, CH3 a U).

Rows package (for gc-rows):
- SPAWNED rules 6126303 / 6126401: event_flags 0 on i1 / i2 / w2, 1 on i3 / w1; `gilneas_city.py` writes 0. Settle which is meant,
  regenerate, apply on all five worlds.
- With GC2 option A the rows' RESPAWN_GO of the chest (3600000) should go too; it waits on the owner’s chest choice.
- The restore re-inserts event 899705, whose script exists on no world (D9): the restore should not bring back a dangling event.
- D7's restore columns; creature_groups 2575904 (3 rows) as the lab read it.

Risks for the first lab round:
- Genn's Fear may run One off the tower top (a fall under god: the Death step's hop is by `.go creature`, but a stray Fear in Half moves him).
- The Harlow midpoint is 4.9 yd from each, right at the 5 yd aggro floor; each has its FALLBACK hit.
- Blackcowl and Greystone patrol (`.go creature` lands on the live spot; Greystone's footmen are left to `kill_around`).
- gc-reload: the unload must happen inside the 25 s outside (i2 / i3 only, UnloadDelay 20000); the rx premise stops the card if not.
- w1 needs a start before a run.

### 9.2 Round 1 (231 r87, C++ only, build ab49185d, cards 1cfe293c6, 2026-11-02)

Runs C++ i2-20261102-094141, i1-20261102-094548. Green: gc-genn, gc-holtz, gc-sutherland, gc-reload, gc-entrance (i2), gc-harlow,
gc-harlow-reset, gc-greystone (i1). No GM hit inside a read window.

| # | Card | Read | Cause | Fix |
|---|---|---|---|---|
| G1 | gc-blackcowl FAILED (Pull) | BO5 `11574 by 61422` 0x in a..a+4 | Rend 11574 (list 180170, 1 s then every 8 s) is never cast: the i1 wire has Gouge 12540 at a+3, 15583 at a+5 and Evasion 5277 at a+10, no 11574 line in the 15 s fight. Blackcowl runs base EventAI with the same list on both modes (D-free), so this is base data, not parity; why the list's Rend never starts is not known (a warrior spell on a rogue NPC) | The 11574 clause dropped from BO5 (12540, 15583 stay); an open base-data question, not a card read |
| G2 | gc-greymanes NELZE POSOUDIT (Knight) | the one-knight premise | the next Greymane Knight (-1198.5 2639.2, 11.5 yd from 2576039, just outside the Setup's 11.1 yd sweep) joined the pull 1.5 s later; each cast Strike 18368, so KN1 saw four starts | Setup hops to the next Knight's spot and GM-kills him (fallback, setup), then back to 2576039 before the pull |
