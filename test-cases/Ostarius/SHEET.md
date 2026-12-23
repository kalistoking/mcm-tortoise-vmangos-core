# Ostarius (map 1, Tanaris, the Gates of Uldum, the world boss 80935): the audit sheet

Opus 5.5 (the coverage check of the world boss module). Same structure as `test-cases/Dragons-of-Nightmare/SHEET.md`,
`test-cases/Dark-Reaver/SHEET.md` and `test-cases/Fireworks-Show/SHEET.md`. A world boss is done like a dungeon, by its module and
not by flat cards: measure the C++ first, then make the rows identical (rows that differ from the fixed C++ are a rows
defect; where rows cannot say it, a core request, not a divergence). Row ids (G4, Q5 ...) are cited in the quotes of the cards to
be generated; D-numbers are the parity differences of section 1.13.

It covers the whole module `modules/mod-wboss-ostarius`: **five AI structs, three gameobject functions, seven registered names**
(`bo:1202-1242`): `boss_ostarius`, `mob_uldum_construct`, `mob_uldum_sentry`, `go_uldum_portal` (an open hook),
`go_uldum_suppression` (a gameobject AI), `npc_uldum_pedestal` and `GO_pedestal_of_uldum` (gossip hello, gossip select, quest
accept). Every struct and function is reached: **no dead code** (the helpers `GetNearbyEnemyPlayer`, `GetRandomNearbyEnemyPlayer`,
`DeleteObject` and every sound constant are used). The boss is **Ostarius 80935** (level 63, rank 3, 2376000 hp, faction 7 at the
start, 14 from the intro on); **nothing of it is spawned**: the module summons it from a summoned **Uldum Pedestal 80970**, which a
**raid of 20 or more** starts by accepting the quest **Gate Keeper 40107** (Alliance) or **Guardian of the Gate 40115** (Horde) at
the **Pedestal of Uldum** gameobject 142343 (guid 17230, map 1, -9619.27, -2815.05, 8.21).

The fight (`bo:254-538`), from the boss's arrival 23 s after the pedestal starts:
- **The intro, 35 s**: five zone yells (2, 8, 18, 22, 29 s), the Scan of Ostarius 57000 on its victim (12 s), hostile at 18 s,
  the Target Channel 57004 on the pedestal bunny (22 s), the pedestal gameobject toggled (27 s); rooted, stunned, not attackable.
- **Phase 1** (35 s): Defensive Storm 57002 on itself (Harsh Winds 57001 on the players around), attackable, a yell; Defense
  Portals 3000270 in a 42 yd square (4, then 3, 4, ... every 40 s, at most 20); one Gate Construct 80938 per live portal every
  12 s (Mortality Scan 57005, then Conflagration 16805 after 11 s); Summon Player 26229 every 3 s on a victim out of melee reach.
- **Phase 2** (below 70 %): a yell, four Defense Sentries 80939 at fixed spots (Rain of Fire 24669 on a random player every
  15.5-25 s); constructs every 10 s.
- **Phase 3** (below 50 %): the frost flag (the sentries switch to Blizzard 21367 and Frost Breath 22479), a yell, Debilitating
  Devices 3000271 in the square (4, then 4, 6, ... every 20 s, at most 30), each putting Piercing Cold 57003 on the players within
  10 yd every 2 s until a player uses it.
- **Phase 4** (below 30 %): a yell, every summon removed, the storm off, 5 s later unrooted and in melee; Stomp 27993 and
  Earthquake 19798 at once and per 10 % lost, Sonic Burst 23918 (10 s, then 25-53 s), Chain Lightning 28293 every 15 s on a random
  player 15-30 yd off; below 15 % an emote, a yell, four sentries and the devices again.
- **The end**: a death yell, every summon removed, the pedestal bunny 80969 killed; an evade (no hostile player in 120 yd during
  phases 1-3) with its own yell; the boss despawns 30 s after it leaves combat alive.

**Count:** 78 mechanic rows: M 47, E 23, U 8. Every M row is read by a card. **Cards: 4** new (`os-` prefix, free in `test-cases/`
and in the flat cards): **os-gate, os-gate-horde, os-intro, os-phases**. No old card covers the module (section 2). **Rows today**
(fork/1181dev **cf4af65a6**, the base world and every dated update): the boss and its adds have `ai_name` '' and their script
names; the pedestal NPC and the bunny `NullAI`; no EventAI row, gossip menu row or quest script names any of them. On a rows world
the Pedestal of Uldum is a plain quest giver: a lone player turns in Gates of Uldum 40106 and takes Gate Keeper 40107, which then
gives no plates and summons nothing (an uncompletable raid quest); no Stone Watcher option, no pedestal NPC, no boss. **A rows wip
package is needed** (R1, section 8.2; free ids **5503801-5503899**, do not build now). **D: 22** (rows wrong 6, module wrong 6,
open 5, accepted 1, rows equal 4). **Module defects: 11 items** (medium 2, low 5, trivial 3, doc 1). **Rows defects: 1** (R1
high). **Lead faction (4.1):** One, the level 60 Human Paladin (Alliance), on three cards (with Pali on os-phases); **Orko**
(Horde) on os-gate-horde: Tanaris is contested ground and the boss is hostile to both, but the module has a faction branch at the
gate (40106/40114, 2946/2966, 40107/40115, `bo:1072-1088`, `bo:1105`).

Research only: no run, no MySQL, no lab, no live client. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-wboss-ostarius/` on fork/1181dev **cf4af65a6** (the module's last commit **bfc12d0a1**). This worktree is
  tc/ostarius-sheet off fork tc/cards-new-way 52e008aa5; its module differs from fork/1181dev only in the README's and the
  loader comment's wording. 1244 + 135 + 22 lines of C++, the README and the conf:
  - `bo` = `src/boss_ostarius.cpp` (1244):
    - `bo:13-16` `GetNearbyEnemyPlayer` = `FindNearestHostilePlayer` (GMs excluded, `U:10340`). `bo:19-35`
      `GetRandomNearbyEnemyPlayer`: `SelectRandomUnfriendlyTarget` (any unfriendly unit, `U:10148`); not a player -> up to 10
      retries, then `nullptr`. `bo:37-45` `DeleteObject` (the guid out of its list, `DeleteLater`).
    - `bo:47` `static time_t lastOstariusSummonTime`: the 7-day lockout, in the process's memory only.
    - `bo:49-127` the boss's members and `SetDefaults`: phase 0, state 0, frost off, portals 2, devices 2, the last health mark
      100 (an `uint8`, `bo:59`), Sonic Burst 10000, Chain Lightning 15000, the portal and device waves 0, the construct wave 10000,
      Summon Player 3000, the swing timer one day, faction 7, `UNIT_FLAG_SPAWNING | UNIT_FLAG_NON_ATTACKABLE_2`.
    - `bo:129-134` `Reset` (+ `DespawnSummons`); `bo:136-142` `OnRemoveFromWorld` (alive -> the lockout 0; `DespawnSummons`);
      `bo:144-148` `JustRespawned` (`JustReachedHome`, Teleport 26638 on itself); `bo:150-158` `JustReachedHome` (`Reset`,
      `UNIT_FLAG_STUNNED | UNIT_FLAG_DISABLE_MOVE`, Root Forever 31366); `bo:160-163` `Aggro` (the intro at 0 s).
    - `bo:165-186` `DespawnSummons` (constructs, sentries, portals, devices); `bo:188-221` `KilledUnit` (a player, `urand(0, 1)`:
      one of four zone yells and sound 80284); `bo:223-233` `JustDied` (`DespawnSummons`, sound 30290, the death yell, the bunny
      80969 within 300 yd `SetDeathState(JUST_DIED)`); `bo:235-241` `MakeNormal` (31366 off, the stun and move flags off);
      `bo:243-252` `TogglePedestal` (142343 within 100 yd: ready -> `UseDoorOrButton`, else `ResetDoorOrButton`).
    - `bo:254-341` `UpdateEvents`, the intro: RP 1 at 0 -> RP 2 +2 s (yell 1) -> RP 3 +6 s (yell 2) -> RP 4 +4 s (57000 on the
      victim, triggered) -> RP 5 +6 s (yell 3, faction 14) -> RP 6 +4 s (57004 on itself, triggered; yell 4) -> RP 7 +5 s (the
      pedestal toggled, 57004 interrupted) -> RP 8 +2 s (yell 5) -> phase 1 +6 s; `bo:326-338` the phase 4 delay (`MakeNormal`,
      the swing timer 2000, `SetInCombatWith` the victim).
    - `bo:343-538` `UpdateAI`: phase 0 -> return `bo:348`; no target -> return `bo:351`; the anti-leash `bo:355-356` (x more
      than 150 yd east of home -> `EnterEvadeMode()`, **no return**); Summon Player 26229 every 3000 ms on a victim out of melee
      reach `bo:358-366`; phase 1 start `bo:369-385`; below 70 % `bo:388-397`; below 50 % `bo:400-411`; below 30 % `bo:414-426`;
      phases 1-3: no hostile player in 120 yd -> the evade yell, `OnLeaveCombat()`, return `bo:428-435`; the construct wave
      (12 s in phase 1, 10 s in 2-3) `bo:437-444`; the portal wave (phase 1, 40 s, +1 portal) `bo:446-459`; the device wave
      (phase 3, 20 s, +2 devices) `bo:462-475`; phase 4 only from `bo:477`: Stomp and Earthquake `bo:480-487`, Sonic Burst
      `bo:490-497`, Chain Lightning `bo:499-522`, below 15 % `bo:524-535`; melee `bo:537`.
    - `bo:540-581` `ActivatePortals` (one 80938 per spawned portal at the ground under it, `TEMPSUMMON_TIMED_OR_CORPSE_DESPAWN`
      10 s; at 50 constructs stop; a failed summon says broadcast 66110; the construct attacks the nearest hostile player in 100
      yd, else the boss's `GetAttackerForHelper`); `bo:583-613` `SpawnPortals` (cap 20, a point `square + step * urand(0, 10)`
      on each axis, `SummonGameObject` respawn time 5 min, `SetActiveObjectState`); `bo:615-634` `SummonSentries` (four,
      `TEMPSUMMON_TIMED_COMBAT_OR_DEAD_DESPAWN` 30 min); `bo:636-666` `SpawnSupressionDevices` (cap 30, the square, 5 min).
    - `bo:669-742` `mob_uldum_constructAI`: `Reset` (the scan 11000, the wait 0, `CastStop`); `JustDied` (out of the boss's list
      `bo:693-702`); `EnterEvadeMode` (`CastStop`, `DeleteLater`, not out of the list `bo:704-708`); `UpdateAI`: Mortality Scan
      57005 on the victim (`CAST_OK` -> channelling) `bo:732-737`; 11 s later 57005 removed from the victim, Conflagration 16805
      triggered on it, the next scan 5 s later `bo:715-730`; no melee.
    - `bo:745-747` Blizzard 21367, Rain of Fire 24669, Frost Breath 22479. `bo:750-828` `mob_uldum_sentryAI`: `SetDefaults`
      (`NOT_SELECTABLE | STUNNED | SPAWNING | NON_ATTACKABLE_2 | DISABLE_MOVE`, combat reach and bounding radius times 20, 31366,
      26638; the AoE timer `urand(0, 8000)`) `bo:761-778`; `EnterEvadeMode` (`DeleteLater`); `UpdateAI` (no combat gate): a random
      player in 200 yd -> Blizzard if the boss is in its frost phase, else Rain of Fire, triggered; after Blizzard Frost Breath
      on itself in `urand(2500, 3500)`; the AoE again in `urand(15500, 25000)` `bo:791-827`.
    - `bo:830-841` `GOOpen_go_uldum_portal` (the portal out of the list and deleted; `true`). `bo:843` Piercing Cold 57003.
      `bo:846-907` `go_uldum_suppressionAI`: `OnUse` within 5 yd -> active state, inactive, 3000 `bo:853-864`; `ApplyAura`
      (custom anim; every player of the map within 10 yd, not stealthed, alive, not GM: `AddAura(57003)`) `bo:866-876`; every
      2000 ms with the boss within 500 yd: active -> the aura, inactive -> deleted `bo:884-906` (the first check at 500 ms).
    - `bo:911-1026` `npc_uldum_pedestalAI`: `Reset` -> say 1 at 2 s `bo:937-942`; say 2 +4 s and Shockwave 25425 triggered
      `bo:974-981`; say 3 +6 s; say 4 +7 s; the boss +4 s `bo:996-1022`: the live players within 100 yd -> 80935 summoned at
      (-9637.72, -2787.4, 7.838), `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN` 30000, its `JustRespawned`, `SetInCombatWith` and `AddThreat`
      for each; none -> the pedestal toggled and the lockout 0; then `DespawnOrUnsummon`.
    - `bo:1055-1067` the ids: plates 60102 / 60103, Stone Watcher of Norgannon 7918, the bunny 80969, Seeing What Happens 2946
      (A) / 2966 (H), Gates of Uldum 40106 (A) / Uldum Awaits 40114 (H), 80935.
    - `bo:1069-1116` `GossipHelloGO_pedestal_of_uldum`: 2946 or 2966 complete, not rewarded -> the quest menu and text 90630
      `bo:1071-1086`; 2946 rewarded, **or** 2966 rewarded with no 7918 and no 80970 within 10 yd (the `||` binds last,
      `bo:1088`) -> the option "Summon Stone Watcher" and text 90630 `bo:1088-1092`; in progress = Ostarius within 150 yd or a
      started pedestal NPC `bo:1098-1102`; 40106 or 40114 complete **and a group of 20 or more** -> the bunny alive within 10 yd,
      not in progress and the lockout over: the quest menu; else the option "<Pedestal is regaining energy...>" `bo:1105-1112`;
      text 90630 `bo:1113` (a second time after the watcher option).
    - `bo:1118-1142` `GossipSelectGO_pedestal_of_uldum`: +1 a GM -> the lockout 0, "Ostarius cooldown has been reset."; a
      player -> "Ostarius is on cooldown and cannot be summoned yet." `bo:1122-1132`; +2 -> 7918 at (-9619.19, -2815.02, 10.8949),
      `TEMPSUMMON_TIMED_DESPAWN` 60 s `bo:1133-1136`.
    - `bo:1144-1199` `QuestAcceptGO_pedestal_of_uldum`, 40107 or 40115: content phase below 2 -> `false` (the quest kept, nothing
      else) `bo:1154-1155`; the plates added where missing `bo:1157-1171`; a plate not added **or the lockout running** -> both
      quests removed, status none, "Your bags are full!" `bo:1173-1180`; else 80970 at (-9619.19, -2815.02, 10.8949, 2.23),
      `TEMPSUMMON_TIMED_COMBAT_OR_DEAD_DESPAWN` 120000, the lockout = now, `Start()`, 7918 within 10 yd deleted,
      `SetInCombatWith(player)`, the pedestal `UseDoorOrButton()` `bo:1183-1196`.
    - `bo:1202-1242` the registration of the seven names.
  - `bh` = `src/boss_ostarius.h` (135): `bh:5` `#pragma once` inside the file after the namespace opens; the events `bh:8-20`;
    the phase states `bh:22-29`; the spells `bh:31-45`; the ids `bh:47-54` (80935, 80969, 80938, 80939, 142343, 3000270, 3000271);
    the texts `bh:56-78`; the square `bh:81-84` (x -9606.21484, y -2806.25635, z 7.838724, step 4.191733: 0 to 41.9 yd on each
    axis); the sounds `bh:85-105`; the caps `bh:108-110` (20 portals, 50 constructs, 30 devices); the sentry spots `bh:112-118`;
    the pedestal events `bh:121-128`; `PlaySound` `bh:131-134` (ignores its zone flag).
  - `ldr` = `src/mod_wboss_ostarius_loader.cpp` (22): `ldr:1-3` a comment with a task token; `ldr:15` `mod-wboss-ostarius.Enable`
    (default true); `ldr:17` the "disabled ... no script registered" line; `ldr:20` `AddSC_boss_ostarius()`; `ldr:21` the
    "registered from the module" line.
  - `conf` = `conf/mod-wboss-ostarius.conf.dist`: `Enable = 1`.
  - `readme` = `README.md`: taken from `src/scripts/events/`; it carries a task token and a tool reference (item 11).
- **Core** (fork/1181dev cf4af65a6, `src/game/`):
  - `CAS` = `AI/CreatureAISelector.cpp:43-46` (a registered script wins), `CAS:52-72` (else the `ai_name`).
  - `SAI` = `AI/ScriptedAI.cpp:65-75` (`EnterCombat` -> `Aggro`), `SAI:88-106` `EnterEvadeMode` (`RemoveAurasAtReset`, combat
    stop, home, `Reset`). `CAI` = `AI/CreatureAI.cpp:128-131` (`DoCastSpellIfCan` with no target fails).
  - `Cr` = `Objects/Creature.cpp:3567-3583` (`OnLeaveCombat` -> the AI's `EnterEvadeMode`).
  - `TS` = `Objects/TemporarySummon.cpp:101-122` (timed or corpse: dead -> gone; out of combat the timer), `TS:124-143` (timed or
    dead: alive and out of combat the timer; a corpse stays), `TS:168-195` (timed, combat or dead). `Object.h:87-95` the types.
  - `Ob` = `Objects/Object.cpp:2274-2310` `SummonGameObject`, `Ob:2933` `GetAlivePlayerListInRange` (no GM filter).
  - `U` = `Objects/Unit.cpp:10148` `SelectRandomUnfriendlyTarget`, `U:10340` `FindNearestHostilePlayer` (`GridNotifiers.h:1579`,
    `IsValidAttackTarget`: no GM).
  - `SE` = `Spells/SpellEffects.cpp:2040-2049` (an open lock calls the gameobject's open hook).
  - `SM` = `ScriptMgr.cpp:5554-5575` (the gameobject's quest accept hook). `Pl` = `Objects/Player.cpp:15063-15079` (`AddQuest`
    runs the accept hooks only with a quest giver). `Cmd` = `Chat/Commands.cpp:4110` (`.quest add`: `AddQuest(quest, nullptr)`,
    no hook), `Cmd:10574` (`.npc summon <entry>`: a temporary summon at the GM's spot).
  - `Gr` = `Group/Group.h:259` `GetMembersCount` (the member slots, offline members counted). `Wd` = `World.h:90`
    `CONTENT_PHASE_2` = 1, `Wd:978` `GetContentPhase`.
  - `Cond` = `Conditions.h`: `QUESTREWARDED` 8 `:79`, `QUESTTAKEN` 9 `:82`, `NEARBY_CREATURE` 20 `:119`, `CONTENT_PHASE` 24
    `:138`, `IS_IN_GROUP` 45 `:227` (no member count), `DISTANCE_TO_POSITION` 54 `:264`, `NEARBY_PLAYER` 56 `:273`,
    `SAVED_VARIABLE` 70 `:335`.
  - `SMh` = `ScriptMgr.h`: `TEMP_SUMMON_CREATURE` 10 `:124`, `CREATE_ITEM` 17 `:157`, `START_SCRIPT_FOR_ALL` 68 `:338`,
    `SUMMON_OBJECT` 76 `:380`, `SET_GO_STATE` 80 `:399`, `GO_TIMER` 105 `:488`, `MAP_TIMER` 113 `:537`, `SET_COMBAT_GEOMETRY` 133
    `:621`, `SET_SUMMON_LIMIT` 142 `:659`, `SET_ROOTED` 155 `:691`, `SEND_GOSSIP_MENU` 186 `:751`, `UNIT_LIST` 188 `:754`;
    targets `TARGET_T_RANDOM_GAMEOBJECT_WITH_ENTRY` 27 `:2647`, `TARGET_T_UNIT_PASSING_CONDITION` 36 `:2678`,
    `TARGET_T_RANDOM_UNFRIENDLY` 44 `:2707`.
- **Rows** (the base world, every dated update to fork/1181dev cf4af65a6; the last commit, the Dragons of Nightmare update
  20261119100000, touches none of these ids):
  - `ctb` = `sql/base/tw_world_creature_template.sql:118-119`, and `w0510` = `sql/database_updates/world/20260510092659_world.sql`
    (REPLACE) `:7643` (7918), `:14074` (80935), `:14077` (80938), `:14078` (80939), `:14105` (80969), `:14106` (80970): 80935
    Ostarius (display 5988, level 63, rank 3, 2376000 hp, 174500 mana, faction 7, scale 2, damage 4617-4818, attack 2000,
    `unit_flags` 0, `loot_id` 80935, `mechanic_immune_mask` 1073741823, `ai_name` '', 'boss_ostarius'); 80938 Gate Construct (61,
    30800-38060 hp, faction 14, `spell_list_id` 72060 'Uldaman - Ancient Stone Keeper' (spell 10132, `tw_world_creature_spells.sql:127`),
    `ai_name` '', 'mob_uldum_construct'); 80939 Defense Sentry (61, 59180-93060 hp, faction 14, scale 6, `ai_name` '',
    'mob_uldum_sentry'); 80969 Uldum Pedestal Target Bunny (faction 35, `unit_flags` 33554432, 'NullAI'); 80970 Uldum Pedestal
    (faction 35, `unit_flags` 33554432, 'NullAI', 'npc_uldum_pedestal'); 7918 Stone Watcher of Norgannon (faction 35, 'EventAI',
    gossip 1061).
  - `cre` = `tw_world_creature.sql:61`: the bunny, guid 2565818, map 1 (-9619.19, -2815.02, 10.8949, o 2.23141), `spawntimesecs`
    25/25. No spawn of 80935, 80938, 80939, 80970 or 7918. `gob` = `tw_world_gameobject.sql:59`: 142343, guid 17230, map 1
    (-9619.27, -2815.05, 8.21132), respawn 2, state 1.
  - `got` = `tw_world_gameobject_template.sql:72` / `:74` (142343 also `20260508192404_world.sql:4188`; 3000270
    `20260804182219_world.sql:49`; 3000271 `:158`): 142343 Pedestal of Uldum (type 2, a quest giver, display 1627, flags 4,
    'GO_pedestal_of_uldum'); 3000270 Defense Portal (type 1, a button, faction 35, size 3, lock 93, 'go_uldum_portal'); 3000271
    Debilitating Device (type 10, a goober, size 0.9, lock 12, 'go_uldum_suppression').
  - `qt` = `tw_world_quest_template.sql:170` and `20260507165648_world.sql:5422-5423`, `:5430-5431`: 40106 Gates of Uldum (races
    589, prev 40105, the two plates required), 40107 Gate Keeper (589, a raid quest, prev 40106, the plates, kill 80935 once),
    40114 Uldum Awaits (434, prev 40113), 40115 Guardian of the Gate (434, kill 80935, the plates). `qr` =
    `tw_world_gameobject_questrelation.sql:39`, `20260507184157_world.sql:12383-12386`: 142343 starts 2967, 2977, 40107, 40115;
    `qi` = `tw_world_gameobject_involvedrelation.sql:39`, `20260507184157_world.sql:12112-12116`: 142343 ends 2946, 2954, 2966,
    40106, 40114. `qes` = `tw_world_quest_end_scripts.sql:58`: 2946's and 2966's complete script, 5 s, summon 7918 for 900000 ms at
    (-9619, -2815, 11.21) (rows, both modes).
  - `it` = `tw_world_item_template.sql:173`, `20260505222630_world.sql:19194-19195`: 60102 Plate of Uldum, 60103 Second Plate of
    Uldum (quest items).
  - `lt` = `tw_world_creature_loot_template.sql:50` and `20260511053220_world.sql:246898` (REPLACE): 80935's loot (83235 100 %,
    two epic groups, four 25 % items).
  - `bt` = `tw_world_broadcast_text.sql:50`: 66110 "Malfunction. Unable to create more constructs." `nt` =
    `tw_world_npc_text.sql:54`: 90630. No `gossip_menu` 90630 row (the module sends the text id directly).
  - `sst` = `tw_world_spell_script_target.sql:42`: 57004 -> creature 80969.
  - `snd` = `tw_world_sound_entries.sql:40`: 30276 sentry frost, 30277 sentry fire, 30278 portals, 30279-30282 pedestal 1-4,
    30283 manual phase, 30284 'Ostarius_Kill', 30285-30288 intro 1-4, 30289 'Ostarius_Death', 30290 'Ostarius_Enrage', 30291
    curse of flesh. **No 80284**.
  - `st` = `tw_world_spell_template.sql`: 16805 `:13021`, 19798 `:15532`, 21367 `:16801`, 22479 `:17412`, 23918 `:18604`, 24669
    `:19302`, 25425 `:19873` (Shockwave: an area of 22 yd, damage and a stun), 26229 `:20451`, 26638 `:20816`, 27993 `:21436`,
    28293 `:21637`, 31366 `:22795`, 57000 `:27630` (a stun aura), 57001 `:27631` (Harsh Winds: an area slow of 86 % and damage),
    57002 `:27632` (Defensive Storm: a periodic trigger of 57001), 57003 `:27633` (Piercing Cold: a slow of 36 % and damage over
    time), 57004 `:27634` (a dummy, script target), 57005 `:27635` (a stun aura).
  - No `creature_ai_events`, `creature_ai_scripts`, `generic_scripts`, `game_event`, pool, addon, movement or `*_as_rows.sql` row
    names any of these units or objects. The id block **5503801-5503899** has no hit in fork/1181dev's `sql/`, in every package
    under trt `Claude outputs/d6-wip/` (289 entries), in this worktree's `test-cases/`, `sql/` and `modules/`. The neighbours in use
    are 5503001-5503699 (5503501-5503598: the Dragons of Nightmare update).
- **Old cards**: trt `Claude outputs/karty/test/*.toml` (432 files, trt 081a250fa) and every `test-cases/**` on fork/tc/cards-new-way
  (section 2).

## 1. Inventory

### 1.1 Units, objects, spells, texts

| Unit / object | Entry | Script | Spawned by | Despawn |
|---|---|---|---|---|
| Ostarius | 80935 | boss_ostarius | the pedestal NPC (`bo:1003`) | 30 s alive out of combat (`TS:124-143`); a corpse stays |
| Uldum Pedestal (NPC) | 80970 | npc_uldum_pedestal | the quest accept (`bo:1184`); a GM's `.npc summon` | itself at 23 s (`bo:1020`); 120 s |
| Gate Construct | 80938 | mob_uldum_construct | `ActivatePortals` (`bo:553`) | 10 s out of combat or at death; its evade deletes it; `DespawnSummons` |
| Defense Sentry | 80939 | mob_uldum_sentry | `SummonSentries` (`bo:619`) | 30 min; its evade; `DespawnSummons` |
| Uldum Pedestal Target Bunny | 80969 | none ('NullAI') | `cre` guid 2565818 | killed by the boss's death, back in 25 s |
| Stone Watcher of Norgannon | 7918 | none ('EventAI') | `qes` (900 s); the option (`bo:1135`, 60 s) | its summon time; deleted by the quest accept |
| Pedestal of Uldum (gameobject) | 142343 | GO_pedestal_of_uldum | `gob` guid 17230 | none |
| Defense Portal (gameobject) | 3000270 | go_uldum_portal | `SpawnPortals` | opened; 5 min; `DespawnSummons` |
| Debilitating Device (gameobject) | 3000271 | go_uldum_suppression | `SpawnSupressionDevices` | 3 s after a use; 5 min; `DespawnSummons` |

Texts: the four pedestal says, five intro yells, four phase yells, the enrage, death and evade yells, four kill yells (all literal
strings in `bh:56-78`, `MonsterSay` / `MonsterSendTextToZone` yells to the zone), the enrage emote (`bo:527`), broadcast 66110,
npc text 90630, the option texts and three notifications (`bo:1090`, `bo:1111`, `bo:1127`, `bo:1130`, `bo:1179`). The spells:
`st` (Sources).

### 1.2 The way in

Everything happens at the Pedestal of Uldum in southern Tanaris (map 1, -9619.27, -2815.05, 8.21): the gameobject, the bunny on top
of it, the pedestal NPC's spot (-9619.19, -2815.02, 10.89), the boss's spot (-9637.72, -2787.4, 7.84, 33 yd north-west), the
portal and device square (x -9606.2 .. -9564.3, y -2806.3 .. -2764.3, z 7.84: east of the boss, 37 yd and more from it) and the
four sentry spots (`bh:112-118`, 13-58 yd off the boss). `.go xyz` lands a GM there. **The real start is out of a card's reach**:
it needs a group of 20 or more members (`bo:1106`, `Gr:259`), Gates of Uldum or Uldum Awaits complete, the bunny alive, the
lockout over and the quest accepted from the pedestal's quest menu (`.quest add` runs no accept hook, `Cmd:4110`, `Pl:15063-15079`).
The boss cards therefore start the module's own chain one step later: `.npc summon 80970` at the pedestal NPC's spot (`Cmd:10574`):
the pedestal NPC's `Reset` runs at its creation and its intro, the boss summon and everything after it are the module's as in a
real start (`setup_reason`, "the real start is a raid quest accepted at the pedestal by a group of 20 or more,
`bo:1105-1109`, `bo:1144-1196`; the summon starts the same pedestal AI"). What a real accept adds and the summon skips (the
plates, the lockout, the Stone Watcher's deletion, the pedestal used, the quest credit) are rows G6-G10, U (DECISIONS 1). The gate
cards read the pedestal gameobject's gossip as a player does (`{ click = guid }` on guid 17230). What else is hostile near the
pedestal is open check 6.9.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none, or `ldr:17` (Enable 0); a "Script not found" line per script name | none: the world log at start, open check 6.8 | E | n/a | none |
| W2 | the AI class tells the worlds apart | `npc_uldum_pedestalAI` on 80970, `boss_ostariusAI` on 80935 (`CAS:43-46`) | the pedestal 'NullAI' today; EventAI once R1 is applied (class CreatureEventAI) | Setup: `.npc aiinfo` on the summoned 80970 (os-gate, os-gate-horde) or on 80935 (os-intro, os-phases), recorded; step Mode C++ wants the module's struct, step Mode rows wants CreatureEventAI and not the struct; each expect-failed on the other mode's worlds | M | D21 | all four |
| W3 | the module unloaded while running | the AI stays on the live units until a reload | the rows from the next load | none: `module unload` is a console command | U | D22 | none |
| W4 | five structs, three gameobject functions, seven names: no dead code | `bo:1202-1242` | n/a | none: reading | E | n/a | none |
| W5 | the knob `Enable` (default 1) | `ldr:15`, `conf` | n/a | none: W2 proves the world; the conf value is open check 6.8 | E | n/a | none |

### 1.4 The gate, "G" (the Pedestal of Uldum gameobject)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| G1 | a player with Gates of Uldum 40106 (A) / Uldum Awaits 40114 (H) complete and **not in a group of 20**: text 90630, no quest, no option | `bo:1105-1113` | the default quest giver: 40106 / 40114 to turn in, then 40107 / 40115 offered | Lone: `{ click = 17230 }`; `GetNumGossipActiveQuests()` 0, `GetNumGossipAvailableQuests()` 0, `GetNumGossipOptions()` 0, the gossip frame shown (or the quest frame not shown) | M | D1 | os-gate (40106), os-gate-horde (40114) |
| G2 | Seeing What Happens 2946 (A) / 2966 (H) complete, not rewarded: the quest menu | `bo:1071-1086` | the default quest giver lists it too | Turn-in: `{ click = 17230 }`; `GetNumGossipActiveQuests()` 1 and its title; the turn-in by `SelectGossipActiveQuest(1)`, `CompleteQuest()`, `GetQuestReward(1)`; the chat line "Seeing What Happens completed." | M | D20 | os-gate (2946), os-gate-horde (2966) |
| G3 | that turn-in brings the Stone Watcher 7918 for 900 s | `qes` (data, both modes) | the same row | Turn-in: wire `seen 7918` (one new guid) in t+4..t+7.5 within 5 yd of the pedestal | M | D20 | os-gate, os-gate-horde |
| G4 | the option "Summon Stone Watcher" after 2946 / 2966 rewarded; for the Horde (and as meant for both) hidden while 7918 or 80970 stands within 10 yd | `bo:1088-1092` (the Alliance test ignores the 10 yd guard: item 3) | none | Watcher: 2954 taken first by `.quest add` (D28: else the pedestal takes no click); with the watcher of G3 standing, os-gate-horde reads `GetNumGossipOptions()` 0; after `.die` on the watcher both cards read 1 option "Summon Stone Watcher" | M | D2, D9, D28 | os-gate, os-gate-horde |
| G5 | the option summons 7918 at the pedestal for 60 s | `bo:1133-1136` | none | Watcher: `SelectGossipOption(1)` (mark w); `seen 7918` in w..w+2.5 within 3 yd of (-9619.19, -2815.02); `gone` for it in w+59..w+62.5 | M | D2 | os-gate, os-gate-horde |
| G6 | the raid branch: 40106 / 40114 complete and a group of 20 or more: the quest menu if the bunny lives within 10 yd, nothing is in progress (Ostarius within 150 yd, a started pedestal NPC) and the lockout is over | `bo:1098-1109`, `Gr:259` | none (a member count is no condition: core request candidate) | none: a group of 20 (DECISIONS 1) | U | D3, D17 | none |
| G7 | else the option "<Pedestal is regaining energy...>": a GM's select ends the lockout ("Ostarius cooldown has been reset."), a player's says it is on cooldown | `bo:1110-1111`, `bo:1122-1132` | none | none: the raid branch (DECISIONS 1) | U | D3 | none |
| G8 | the accept below content phase 2 keeps the quest and does nothing else | `bo:1154-1155`, `Wd:90` | none (`CONDITION_CONTENT_PHASE` 24 exists) | none: the raid branch; a lab world's phase is open check 6.8 | U | D3 | none |
| G9 | the accept adds the plates where missing; a plate not added or the lockout running removes both quests with "Your bags are full!" | `bo:1157-1180` (the message on a lockout: item 4) | none | none: the raid branch | U | D3, D10 | none |
| G10 | the accept starts the encounter: 80970 for 120 s, the lockout = now, the NPC started, 7918 within 10 yd deleted, the pedestal used | `bo:1183-1196` | none (R1: the quests' start script) | none: the raid branch; the boss cards start from the NPC (1.2) | U | D3 | none |
| G11 | the 7-day lockout lives in the process (`static`), 0 again when a living boss evades (a wipe frees the boss, decided 2026-11-23, both modes) or the pedestal finds no player; the bunny's 25 s respawn holds nothing | `bo:47`, `bo:136-142`, `bo:1017`, `bo:1095-1096`, `cre` | none | none: reading (item 2) | E | D7, D17 | none |
| G12 | the gossip text is sent twice when the watcher option shows | `bo:1091`, `bo:1113` | n/a | none: reading (item 10) | E | n/a | none |

### 1.5 The pedestal NPC, "N" (80970)

Mark `s` = the `.npc summon 80970` command.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| N1 | four says: "Initiating unlock sequence..." at 2 s, "Plates present, scanning for item validation..." at 6 s, "Plates authentication complete. Unlocking the gates..." at 12 s, "Activating Gate Keeper to greet the guests..." at 19 s | `bo:937-994` | none | Pedestal: each say (chat, "Uldum Pedestal says:") in s+T-1..s+T+1.5, the four in that order | M | D4 | os-intro |
| N2 | Shockwave 25425 (an area of 22 yd: damage, a stun) at the second say | `bo:979` | none | Pedestal: wire `spell 25425 by 80970` in s+5..s+7.5, One a GM beside the NPC (the NPC is invisible to a player: 7.6) | M | D4, D23 | os-intro |
| N3 | at 23 s with a live player within 100 yd: Ostarius at (-9637.72, -2787.4, 7.838), in combat with every live player within 100 yd | `bo:996-1013` | none | Pedestal: `seen 80935` (one guid) in s+22..s+24.5 (mark `b`); its spot from a `gps_probe` of it within 3 yd of the point | M | D4 | os-intro, os-phases |
| N4 | at 23 s with no live player within 100 yd: no boss, the pedestal gameobject toggled, the lockout 0 | `bo:1014-1018` | none | Empty: One 110 yd off from about s+6 to s+27: no `seen 80935` in s..s+30 (One back: `.npc near` lists no `entry 80935,`); a wire `go~` line for 142343, or the pedestal seen again in state 0, in s+22..s+36 (7.4) | M | D4 | os-gate, os-gate-horde |
| N5 | the NPC removes itself at 23 s | `bo:1020` | none (the 'NullAI' NPC stays) | `.npc near` lists no `entry 80970,` after the 23 s (Empty at about s+33, the Intro at about b+15, Portal at about b+5): the NPC is never streamed to a player, so no `gone` line can say it (7.6) | M | D4 | os-gate, os-gate-horde, os-intro, os-phases |

### 1.6 The intro, "I"

Mark `b` = the boss's `seen 80935` (N3). The intro times count from the boss's first update in combat (`Aggro`, `bo:160-163`),
which is `b` within one update if `SetInCombatWith` starts its combat (lab point 7.3).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| I1 | the boss arrives rooted (31366), stunned, not attackable (flags `SPAWNING`, `NON_ATTACKABLE_2`), faction 7, with Teleport 26638 | `bo:102-127`, `bo:144-158` | none | Intro: wire `spell 26638 by 80935` in b-0.5..b+1.5; at b+3 `.list auras` on it "id: 31366 "; `.npc info` "Faction: 7" (and the flags line, 7.1) | M | D5 | os-intro |
| I2 | yell 1 "Welcome, honored guests, to the research facility." at 2 s | `bo:263-274` | none | Intro: the yell (chat, zone) in b+1..b+3.5 | M | D5 | os-intro |
| I3 | yell 2 "Please wait for the initial scanning..." at 8 s | `bo:276-281` | none | Intro: the yell in b+7..b+9.5 | M | D5 | os-intro |
| I4 | Scan of Ostarius 57000 (a stun) on its victim at 12 s | `bo:283-288` | none | Intro: `.list auras` on One at b+13 "id: 57000 " (triggered: 7.2) | M | D5 | os-intro |
| I5 | yell 3 "WARNING! Curse of the flesh detected!" and hostile (faction 14) at 18 s | `bo:290-296` | none | Intro: the yell in b+17..b+19.5; `.npc info` on the boss at b+20 "Faction: 14" | M | D5 | os-intro |
| I6 | Target Channel 57004 on itself (aimed at the bunny, `sst`) and yell 4 "Initiating manual gate override... Gate locked successfully." at 22 s | `bo:298-305` | none | Intro: the yell in b+21..b+23.5; the wire `spell 57004 by 80935` (its hits on the bunny every 0.05 s) in about b+20.5..b+24 (the aura is the bunny's: never in the boss's `.list auras`) | M | D5 | os-intro |
| I7 | at 27 s the pedestal gameobject toggled and the channel stopped | `bo:307-312`, `bo:243-252` | none | Intro: a wire `go~` line for 142343 in b+26..b+28.5; no wire `spell 57004 by 80935` in about b+29..b+32 | M | D5 | os-intro |
| I8 | yell 5 "Activating defensive system for threat elimination." at 29 s | `bo:314-319` | none | Intro: the yell in b+28..b+30.5 | M | D5 | os-intro |
| I9 | the sounds: by `PlayDirectSound` to the visibility range (the zone flag ignored); 80284 is no sound entry, 30289 / 30290 swapped | `bh:85-105`, `bh:131-134`, `snd` | none | none: a sound has no Lua read (item 9) | E | D12 | none |

### 1.7 Phase 1 and the fight, "P"

Phase 1 starts at b+35 (`bo:321-324`, `bo:369-385`).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| P1 | phase 1: Defensive Storm 57002 on itself, attackable (the two flags off), the yell "Guardians, awaken and smite these intruders!" | `bo:369-385` | none | Phase 1: the yell in b+34..b+36.5; `.list auras` on the boss at b+37 "id: 57002 "; `UnitCanAttack('player', 'target')` 1 at b+37 (nil at b+3: the 1.12 client returns 1 or nil) | M | D5 | os-intro |
| P2 | the storm's Harsh Winds 57001 on the players around | `st:27631-27632` | follows P1 | Phase 1: `.list auras` on One at b+40 "id: 57001 " | M | D19 | os-intro |
| P3 | four Defense Portals at the start (two, then two more in the same update) inside the square | `bo:378`, `bo:446-459`, `bo:583-613` | none | Phase 1: exactly four wire `go+ 3000270` in b+34..b+36.5, each inside x -9607 .. -9563, y -2807 .. -2763 | M | D5, D13 | os-intro |
| P4 | one Gate Construct per live portal at 2.5 s, then every 12 s in phase 1; each attacks the nearest hostile player | `bo:382`, `bo:437-444`, `bo:540-581` | none | Phase 1: exactly four new `seen 80938` in b+37..b+39 (the first wave), four more in b+49..b+51; each new guid's `attack start by 80938 on player` or `target 80938 -> player` within 3 s of its `seen` | M | D5, D13 | os-intro |
| P5 | the portal wave: 40 s after the start three more (then four, five ...; at most 20 listed) | `bo:446-459`, `bh:108` | none | Phase 1: exactly three new `go+ 3000270` in b+74..b+76.5, none in b+37..b+74 | M | D5, D13 | os-intro |
| P6 | opening a portal closes it (out of the list, deleted): the next wave has one construct fewer | `bo:830-841`, `SE:2040-2049` | none | Portal: Pali opens the nearest portal (`{ click = guid }`, mark u); `go-` for that guid in u..u+5 (the open's cast time, 7.4); the next construct wave counts one `seen 80938` fewer than the live portals before u | M | D5, D27 | os-phases |
| P7 | Summon Player 26229 every 3 s on a victim out of melee reach | `bo:358-366` | none (a reach test: core request candidate) | Phase 1: One stands 25 yd off from the start; the trt log's `teleport: snapped to` (the pull; Summon Player sends its victim no spell line) in about b+36..b+42, with no hop of the card's there; a `gps_probe` of One at b+41 within 6 yd of the boss | M | D5, D15 | os-intro |
| P8 | phases 1-3: no hostile player within 120 yd -> the yell "Hostile units are retreating. Deactivating defensive system.", out of combat, every summon removed, home and rooted | `bo:428-435`, `Cr:3567-3583`, `SAI:88-106`, `bo:129-134` | none | Evade: at b+80 One `.go xyz` 130 yd off (mark e); the yell in e..e+2.5; `gone` for every 80938 and `go-` for every 3000270 still seen, in e..e+2.5 | M | D5 | os-intro |
| P9 | out of combat and alive, the boss despawns after 30 s (the lockout is already 0 from the evade: a wipe frees the boss, decided 2026-11-23) | `TS:124-143`, `bo:136-142` | none | Evade: `gone` for 80935 in e+29..e+33 (One back at e+20, 60 yd off, GM on) | M | D5 | os-intro |
| P10 | the anti-leash: more than 150 yd east of home (x only) -> evade, no return (item 1) | `bo:355-356` | none | none: the boss is rooted until phase 4 and Summon Player keeps its victim near (DECISIONS 3) | U | D8 | none |

### 1.8 The constructs, "K" (80938)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| K1 | a construct goes for the nearest hostile player within 100 yd (else the boss's attacker) | `bo:569-578` | none | as P4's attack line | M | D6 | os-intro |
| K2 | Mortality Scan 57005 (a stun) on its victim | `bo:732-737` | none | Phase 1: wire `spell 57005 by 80938` in about b+37.5..b+43.5 (the construct scans once it reaches One after its walk: b+41 on the first run); `.list auras` on One at b+45 "id: 57005 " | M | D6 | os-intro |
| K3 | 11 s later the scan removed and Conflagration 16805 on the victim; the next scan 5 s after | `bo:715-730` | none | Phase 1: `spell 16805 by 80938` (or `aura+ player 16805`) and `aura- player 57005` 10-13 s after the first `spell 57005 by 80938` line (an anchored window: the scan's time follows the walk; 7.5) | M | D6 | os-intro |
| K4 | no melee | `bo:710-741` | the template's spell list 72060 is unused under the script | none: the wire omits melee | E | n/a | none |
| K5 | at 50 listed constructs the wave stops and says broadcast 66110 (dead constructs leave the list; evaded ones stay, item 7) | `bo:544-545`, `bo:557-566`, `bo:693-708` | none | none: 50 constructs need minutes of waves (reading) | E | D6 | none |
| K6 | a construct's evade deletes it | `bo:704-708` | none | none: reading | E | D6 | none |

### 1.9 The sentries, "Y" (80939)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Y1 | below 70 % (strictly): the yell "Fire will burn your corruption!" and four sentries at the fixed spots | `bo:388-397`, `bo:615-634`, `bh:112-118` | none | HP push y (health 1663199): the yell in y..y+2.5; exactly four new `seen 80939` in y..y+2.5, each within 3 yd of one spot of `bh:112-118`; none at the push to 1663201 (y0) | M | D5, D18 | os-phases |
| Y2 | a sentry: rooted (31366), stunned, not selectable, not attackable, combat reach and bounding radius times 20, Teleport 26638 | `bo:761-778` | none | Sentry: `spell 26638 by 80939` in y..y+2.5; each of the four sightings lists Root Forever (`seen 80939 ... auras: 31366 [guid]`) in y..y+2.5 (not selectable, so no `.list auras` reaches it: the pick read `sel=no` in every run) | M | D6, D16, D24 | os-phases |
| Y3 | a sentry casts Rain of Fire 24669 on a random player within 200 yd at 0-8 s, then every 15.5-25 s | `bo:791-815` | none | Sentry: for each of the four, a first `spell 24669 by 80939` in y..y+9.5 (four lines from four guids), a second 14.5..26 s after its first | M | D6, D11, D25 | os-phases |
| Y4 | in the frost phase Blizzard 21367 instead, then Frost Breath 22479 on itself 2.5-3.5 s later | `bo:801-825` | none | Frost: at least one `spell 21367 by 80939` in f..f+26 and a `spell 22479 by 80939` from the same guid 2..4 s after it; no `spell 24669 by 80939` after f+1 | M | D6 | os-phases |
| Y5 | a sentry lives 30 min (it never fights); its evade deletes it | `bo:619-630`, `TS:168-195`, `bo:785-789` | none | none: reading | E | D6 | none |

### 1.10 Phase 3, "F"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| F1 | below 50 %: the frost flag, the yell "Elusive... Then face the might of the frost!", four devices at the start (two, then two more in the same update) inside the square | `bo:400-411`, `bo:462-475`, `bo:636-666` | none | HP push f (1187999): the yell in f..f+2.5; exactly four `go+ 3000271` in f..f+2.5 inside the square; none at the push to 1188001 (f0) | M | D5, D13, D18 | os-phases |
| F2 | the device wave: 20 s later four more (then six, eight ...; at most 30 listed) | `bo:462-475`, `bh:110` | none | Frost: exactly four new `go+ 3000271` in f+19..f+21.5, none in f+2.5..f+19 | M | D5, D13 | os-phases |
| F3 | a device puts Piercing Cold 57003 on every live, not stealthed, not GM player within 10 yd every 2 s | `bo:866-906` | none (a gameobject's area aura: core request candidate) | Device: Pali (GM off) `.go xyz` 15 yd from a device and walks to 4 yd of it (mark v); `.list auras` on Pali "id: 57003 " at v+2.5; One (in melee, 37 yd and more away) without it | M | D6, D14 | os-phases |
| F4 | a use within 5 yd: the device switched off, deleted 3 s later | `bo:853-864`, `bo:893-897` | none | Device: Pali `{ click = guid }` (mark k); a `go~` for it in k..k+1; `go-` in k+2.5..k+5.5 | M | D6 | os-phases |
| F5 | the construct wave every 10 s in phases 2-3 (from the portals still listed); no wave while 50 constructs or more are alive (`bh:109`, `bo:544-545`; the list shrinks only by a construct's death, `bo:695-701`) | `bo:437-444` | none | Frost: two construct waves (sets of new `seen 80938`) 9..11.5 s apart in f..f+25; Fire kills the constructs one by one by `.die` from y+8, so the cap is not reached by f (run w2-20261123-030249: 50 alive at f-5 s, no wave after) | M | D5, D13 | os-phases |

### 1.11 Phase 4, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | below 30 %: the yell "Still you persist, servants of the old ones? Very well.", every summon removed, the storm off | `bo:414-426`, `bo:165-186` | none | HP push q (712799): the yell in q..q+2.5; `gone` for every 80938 and 80939 and `go-` for every 3000270 and 3000271 still seen, in q..q+2.5; `.list auras` on the boss at q+3 without "id: 57002 " | M | D5, D18 | os-phases |
| Q2 | 5 s later unrooted and swinging (the stun flags off, the swing timer 2 s) | `bo:326-338`, `bo:235-241` | none | Melee: `.list auras` on the boss at q+3 "id: 31366 " (the same read as Q1's storm), at q+7 without it | M | D5 | os-phases |
| Q3 | Stomp 27993 on the victim and Earthquake 19798 at once, then again per 10 % lost (from the mark kept as a whole percent) | `bo:480-487` | none | Melee: `spell 27993 by 80935` and `spell 19798 by 80935` in q..q+2.5; a second pair after the push to 451439 (19 %) in +0..+2.5; none after the push to 475201 (20 %) | M | D5, D26 | os-phases |
| Q4 | Sonic Burst 23918 10 s into phase 4, then every 25-53 s | `bo:490-497` | none | Melee: `spell 23918 by 80935` first in q+9..q+11.5 | M | D5 | os-phases |
| Q5 | Chain Lightning 28293 every 15 s on a random player 15-30 yd off (one pick among the players 15-30 yd off on the ground in line of sight; none if no one stands there) | `bo:499-522` | none (a target at a distance band: 7.x of the package, D15) | Melee: Pali stands 20 yd off; `spell 28293 by 80935` on Pali first in q+14..q+16.5, a second 14..16.5 s later | M | D5, D11, D15 | os-phases |
| Q6 | below 15 %: the emote "Ostarius reactivates all defenses out of desperation!", the yell "NO! I will not fail again!", four sentries (casting Blizzard) and the devices again | `bo:524-535` | none | HP push z (356399): the emote and the yell in z..z+2.5; four new `seen 80939` and new `go+ 3000271` (as many as the device count then: six after F2's wave) in z..z+2.5; a `spell 21367 by 80939` in z..z+9.5 | M | D5, D18 | os-phases |
| Q7 | a player's death: one of four zone yells ("So fragile.", "You have failed!", "None shall pass!", "It had to be done.") on a coin | `bo:188-221` | none | none: half the deaths yell nothing (DECISIONS 5) | U | D5 | none |

### 1.12 The end and the data, "X", "S"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| X1 | the death: the yell "You will bring your own, undoing... it has already begun...", every summon removed, the bunny 80969 killed | `bo:223-233` | none | Death: `.damage` the rest (mark d); the yell in d..d+2.5; `gone` / `go-` for every 80939 and 3000271 in d..d+2.5; the bunny's corpse removed: `gone 80969` in d+15..d+32, One a player until d+33 (a direct `SetDeathState(JUST_DIED)` keeps its health 1/1, so no line at d; the corpse goes at the 25 s respawn time, `Creature.cpp:973-977`; a GM sees the dead, `:2455`) | M | D5 | os-phases |
| X2 | the loot | `lt` | the same rows | none: data | E | D20 | none |
| X3 | the kill credit of 40107 / 40115 | `qt`, core | the same rows | none: no card holds the raid quest | E | D20 | none |
| X4 | the bunny back after 25 s | `cre` | the same row | none: data (G11) | E | D20 | none |
| S1 | the templates of 1.1 | `ctb`, `w0510` | the same rows | none: open check 6.1 | E | D20 | none |
| S2 | the spawns: the bunny 2565818, the pedestal 17230; nothing else | `cre`, `gob` | the same rows | none: open check 6.2 | E | D20 | none |
| S3 | the gameobject templates 142343, 3000270, 3000271 (locks 93, 12) | `got` | the same rows | none: open check 6.3 | E | D20 | none |
| S4 | the quests, their relations and the watcher's complete script | `qt`, `qr`, `qi`, `qes` | the same rows | none: open check 6.4 | E | D20 | none |
| S5 | the plates | `it` | the same rows | none: data | E | D20 | none |
| S6 | the loot table | `lt` | the same rows | none: data | E | D20 | none |
| S7 | the texts: npc text 90630, broadcast 66110 (the yells are literal C++ strings) | `nt`, `bt` | the same rows | none: open check 6.5 | E | D20 | none |
| S8 | 57004's script target, the bunny | `sst` | the same row | none: data | E | D20 | none |
| S9 | the sound entries | `snd` | the same rows | none: data (I9) | E | D20 | none |
| S10 | the spells of `st` | `st` | the same rows | none: open check 6.6 | E | D20 | none |

### 1.13 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the pedestal's gossip for a player outside a group of 20 | text 90630 alone | the default quest giver: 40106 / 40114 to turn in, then the raid quest offered and taken alone | **rows wrong** (R1; the group test a core request, D17) | G1 |
| D2 | the "Summon Stone Watcher" option and its 60 s summon | `bo:1088-1092`, `bo:1133-1136` | none | **rows wrong** (R1: a gossip menu with the option under `QUESTREWARDED` 8 and a negated `NEARBY_CREATURE` 20, a generic script `TEMP_SUMMON_CREATURE` 10) | G4, G5 |
| D3 | the raid quest's accept: the plates, the lockout, the start, the refusals | `bo:1098-1196` | none | **rows wrong** (R1: the quests' start script; the member count and the lockout clock D17) | G6-G10 (U) |
| D4 | the pedestal NPC's intro, the boss summon, the empty run | `bo:911-1026` | 'NullAI': the NPC stands and says nothing | **rows wrong** (R1) | N1-N5 |
| D5 | the boss: the intro, the phases, the waves, the yells, the evade, the despawn, the death | `bo:49-667` | no boss (nothing summons it) | **rows wrong** (R1) | I1-I8, P1, P3-P9, Y1, F1, F2, F5, Q1-Q7, X1 |
| D6 | the adds' AIs: the construct's scan and conflagration, the sentry's state and AoE, the device's aura and use | `bo:669-907` | none | **rows wrong** (R1) | K1-K3, K5, K6, Y2-Y5, F3, F4 |
| D7 | the lockout | in the process, lost at a restart, 0 when a living boss evades (item 2) | R1: kept in the world (DECISIONS 4); os-rows-2: the evade step 5503827/0 ends it only for a living boss | the wipe ends the lock in both modes (decided 2026-11-23): fixed on fix/os-module (pending merge), the rows copy in os-rows-2 (update 20261119180000); the restart loss stays open | G11 |
| D8 | the anti-leash | east only, no return: the evading boss re-runs its HP phases (item 1) | R1: an evade ends the update | **module wrong** (item 1) | P10 (U) |
| D9 | the watcher option's guard | Alliance: none (item 3) | R1: the guard for both | **module wrong** (item 3); the cards read only what both agree on | G4 |
| D10 | the refusal's message on a running lockout | "Your bags are full!" (item 4) | R1: the fixed text | **module wrong** (item 4) | G9 (U) |
| D11 | the random player picks | a random unfriendly unit, 10 retries if not a player (item 6) | R1: a random player target | **fixed (fix/os-module-2)**: one pick among the alive unfriendly players in range and in line of sight (9cc04ccde), Chain Lightning one pick among those 15-30 yd off (4763aa3f1); alone or two players near, the same | Y3, Q5 |
| D12 | the sounds | wrong and swapped ids, no zone (item 9) | R1: the fixed ids, or none | **module wrong** (item 9) | I9 |
| D13 | the summon geometry: a random point of the square per portal and device, one construct per live portal, waves that grow by one / two | `bo:446-475`, `bo:540-666` | R1 needs a random point in a square, a summon at each listed gameobject, unrolled waves | **open**: the builder checks `SMh` (positions, `START_SCRIPT_FOR_ALL` 68, `UNIT_LIST` 188, `SET_SUMMON_LIMIT` 142); else core requests | P3, P4, P5, F1, F2, F5 |
| D14 | the device's aura | every 2 s on each player within 10 yd, not stealthed, not GM | R1: a gameobject timer (`GO_TIMER` 105) with a per-player step | **open**: else a core request ("an area aura from a gameobject") | F3 |
| D15 | the distance tests: Summon Player on a victim out of melee reach; Chain Lightning on a player 15-30 yd off | `bo:358-366`, `bo:499-522` | R1: `TARGET_T_UNIT_PASSING_CONDITION` 36 with a distance condition, if one fits | **open**: else core requests (as the Dragons of Nightmare's Summon Player) | P7, Q5 |
| D16 | the sentry's combat reach and bounding radius times 20 | `bo:767-770` | R1: `SET_COMBAT_GEOMETRY` 133 has no such mode | **open**: a core request or accepted (the sentries never swing) | Y2 |
| D17 | the raid gate and the lockout clock | a member count of 20; a 7-day clock | no condition counts members; no condition compares a stored time with now | **open**: core requests (a member count condition; a time stamp condition) or the bunny's respawn as the clock (DECISIONS 4) | G6, G11 |
| D18 | the phase edges | `< 70.f`, `< 50.f`, `< 30.f`, `< 15.f` on the float percent, all in one update in order | each HP event on its own, integer percent (max 69 / 49 / 29 / 14) | **accepted**: the edges are equal; a hit across two marks fires them in the same update both ways | Y1, F1, Q1, Q6 |
| D19 | the core effects the module's spells start (Harsh Winds from the storm, the stuns, the slows) | the spells | the same core once R1 casts the same spells | **rows equal** (after R1) | P2 |
| D20 | the quest chain data, the watcher's complete script, the loot, the credit, the templates, the texts | not the module's | the same rows | **rows equal** | G2, G3, X2-X4, S1-S10 |
| D21 | the rows on a C++ world | the scripts' AIs | R1's rows inert (1.14) | **rows equal** by design | W2 |
| D22 | the module unloaded at run time | the live AI until a reload | the rows from the next load | **rows equal** by design | W3 (U) |
| D23 | Shockwave 25425 at the pedestal NPC's second say | `DoCast(nullptr, 25425, true)` (`bo:979`): `CreatureAI::DoCast` returns on a null victim (`CreatureAI.cpp:354-356`), so the spell is never cast | the rows copy it: no 25425 step | **module wrong**; fixed on fix/os-module (pending merge), the rows copy in os-rows-2 (update 20261119180000); red on both modes until both are applied on the lab world. Was: red on both modes until the module casts it on itself (`DoCastSpellIfCan(m_creature, 25425, CF_TRIGGERED)`) and the rows get the step with it | N2 |
| D24 | the sentry's Teleport 26638 at its arrival | `DoCast(me, SPELL_TELEPORT_VISUAL)` in `SetDefaults()` (`bo:773`), run from the AI constructor (`bo:752-755`): `TemporarySummon::Summon` builds the AI (`TemporarySummon.cpp:240`) before `GetMap()->Add` (`:242`), so the cast is made off the map and no client is sent it; it is also not triggered while the sentry's own `UNIT_FLAG_STUNNED` is set ten lines up (`bo:763`), which `Spell::CheckCasterAuras` refuses for a non-triggered cast (`Spell.cpp:6043`, `:6066`, `:6953-6954`). Run w2-20261123-030249: the four sentries seen at y+0.8 with 31366, no `spell 26638 by 80939` (the boss's own triggered 26638, `bo:147`, is on the wire) | the rows copy it: the spawn step casts it with the fix | **module wrong**; fixed on fix/os-module (pending merge), the rows copy in os-rows-2 (update 20261119180000); red on both modes until both are applied on the lab world. Was: red on both modes until the module casts it on the first `UpdateAI` tick, triggered (`DoCast(me, SPELL_TELEPORT_VISUAL, true)` behind a once flag, out of `SetDefaults`) and the rows' spawn step does the same | Y2 |
| D25 | a sentry's AoE after its first cast | the first cast at 0-8 s, then every 15.5-25 s (`bo:775`, `bo:795-812`). Run w2-20261123-030249: first casts 7 of 8 (Fire 4 of 4 at y+1.9..y+7.4, Enrage 3 of 4 at z+0..z+3.2), later casts 3 in about 13 due turns (two sentries none in 83 s and 79 s after their first; the others 40.7 s, and 45.3 s then 18.3 s); Y3 read 4, not 8. Every first cast opens the sentry's combat (`attack start by 80939` at the same ms). Two causes in the code, not told apart without the trace: (a) D11's draw (`bo:19-35`): 10 random unfriendly units within 200 yd, Tanaris wildlife among them (Raging Dune Smasher 5470 seen 43 yd from a sentry), and a miss restarts the full timer (`bo:812`); (b) the core's unreachable gate: a creature in chase whose victim it cannot reach skips `UpdateAI` after 3 s (`Creature.cpp:1078-1083`, `Creature.h:1103`, `Creature.cpp:1111`), the rooted sentry (`bo:763`, `bo:772`) chasing the player its cast engaged. The split between the first turn and the later ones fits (b); no sentry took the 24 s evade (`Creature.cpp:1105`, its evade deletes it, `bo:785-789`), so the gate is not continuous | R1: a timer event of its own, no draw | **module wrong** (the cause open, and no server trace can decide it: ServerTrace v1 traces dungeon maps only (`ServerTrace.cpp:157-160`, `Of()` returns nullptr off a dungeon, so `.trace mark` on map 1 answers "map 1 is not traced"), and Uldum is map 1; runs w2-20261123-030249 and -040804 sent no `.trace mark`, and the fallback looked for a map 0/1 file made since the run started. Deciding it needs a core trace of continents (a core request) or a card read: the same fight with the wildlife within 200 yd killed first, where (a) gives the 15.5-25 s turns back and (b) does not); Run w2-20261123-065743 (after fix/os-module) decides the first turn: 5 of 8 in y..y+35; two sentries made no first cast in y..y+8 and cast first at y+21.4 and y+23.5, one waited 35.2 s for its second. A sentry has no victim before its first cast (that cast opens its combat, `attack start by 80939` at the same ms), so (b) cannot hold a first turn: a first-turn miss is (a), a missed draw that restarts the full 15.5-25 s timer. fix either way: the sentry stays out of combat (it never needs a victim), draws among players only, and restarts the timer only after a cast. Since fix/os-module-2: (a) **closed**, the draw is one pick among the players (9cc04ccde, D11); (b) **open**, the unreachable gate (`Creature.cpp:1079-1085`, `Creature.cpp:1104-1111`) on a sentry its first cast engaged, to be read on a rerun's later turns | Y3 |
| D26 | the first Stomp of phase 4 | `DoCastSpellIfCan(me->GetVictim(), SPELL_STOMP)` (`bo:483`) runs in the update that starts phase 4, while the boss still has `UNIT_FLAG_STUNNED` (set at `bo:154`, removed only by `MakeNormal`, `bo:239`, in the event 5 s later, `bo:421`, `bo:326-338`). The non-triggered Stomp fails in `Spell::CheckCasterAuras` (`Spell.cpp:6043`, `:6066`, `:6953-6954`), but `DoCastSpellIfCan` returns `CAST_OK` whatever `CastSpell` gives (`CreatureAI.cpp:166-169`): the triggered Earthquake goes and the mark drops to 29, so the first Stomp is lost. Run w2-20261123-030249: `spell 19798 by 80935` at q (03:07:01.544), no `27993` line at all until m2 (`start 27993` 03:07:47.010, after the unroot) | the rows: the first Stomp with phase 4's start (R1) | **module wrong**; fixed on fix/os-module (pending merge), the rows copy in os-rows-2 (update 20261119180000); red on both modes until both are applied on the lab world. Was: red on both modes until the module casts the Stomp triggered (`CF_TRIGGERED`) or tests the 10 % steps only once unrooted | Q3 |
| D27 | Pali's (the bot Two's) open of a portal | the portal 3000270 is a button (type 1) with lock 93, a skill lock (Lock.dbc row 93: Type[1] 2, Index[1] 12 `LOCKTYPE_OPEN_TINKERING`, skill 0); the module's hook is `GOOpen` (`bo:830-841`, `bo:1219-1221`), whose one caller is `Spell::EffectOpenLock` (`SpellEffects.cpp:2044`) | the same | **bot wrong** (TortoiseBots): `UseAction` (`ai/playerbot/strategy/actions/UseItemAction.cpp:841-985`) looks for a lock spell for `GAMEOBJECT_TYPE_DOOR` only; any other type gets a plain `CMSG_GAMEOBJ_USE`, which toggles the button (run w2-20261123-030249: `go~ 3000270 state 1 -> 0` at 03:04:55.696, no `go-` until Q1) without the open. Fix in TortoiseBots: the door branch's lock-spell search for any gameobject whose lock is a skill lock, proven on Farley / Bly first. The card stays: P6 and its wave count follow once Two's use is a lock cast | P6 |
| D28 | the pedestal's click after the turn-in | the option is offered to whoever rewarded 2946 / 2966 (`bo:1088-1092`), but the pedestal 142343 is a quest giver with template flags 4, `GO_FLAG_INTERACT_COND` (`20260508192404_world.sql:4188`): the client takes the click only while the server's per-player activate bit is set (benilla `target/cursor_mode.rs` `highlightable_flags`, the 1.12 client's `0x5f2f80`), and `GameObject::ActivateToQuest` (`GameObject.cpp:1347-1370`) sets it only for a quest the pedestal can start (2967, 2977, 40107, 40115) or an open one it ends (2946, 2954, 2966, 40106, 40114). With 2946 rewarded and 2954 not taken, nothing qualifies: runs i1-20261123-031350 and i1-20261123-031807, the Watcher step's click `NoAction` (the cursor a Point) after two `Interact` clicks before the turn-in | the same (the rows' gossip menu sits behind the same click) | **module wrong** (data): the option is meant for a player whose watcher is gone, and the one who lost it before taking 2954 from it cannot click the pedestal at all. Fix: drop flag 4 from 142343's template (the scripted hello gates the menu itself), or accept that the option needs 2954 open. The cards take 2954 first, so G4 and G5 read the option; no clause reads the unclickable case | G4 |
| D29 | Ostarius's aggro at his summon (the intro's start) | the pedestal NPC at 23 s: `SetInCombatWith(player)` then `AddThreat(player)` for every alive player within 100 yd (`bo:1057-1064`); `Unit::SetInCombatWith` enters combat with no target check (`Unit.cpp:6584-6644`) and `Creature::OnEnterCombat` calls the AI's `EnterCombat` (`Creature.cpp:3543`), so `Aggro` arms the intro (`bo:202-205`) | generic 5503810 has one step, `ADD_THREAT` (75) with SWAP, run per player by the NPC's `START_SCRIPT_FOR_ALL`; `ScriptCommand_AddThreat` returns at once when its source is not in combat (`ScriptCommands.cpp:3217-3218`), and the summoned boss never is: no AGGRO event 5503826, no intro, no phase 1, and the 30 s summon goes (run i3-20261123-065611: `gone 80935` 32 s after its arrival, no yell; w1-20261123-065743: the same, no portal for the Portal step) | **rows wrong**: fix in the package, generic 5503810 a step before the threat: `ATTACK_START` (26) with SWAP (the boss the source, the player the target): `CreatureEventAI::AttackStart` runs `Attack`, `AddThreat`, `SetInCombatWith` (`CreatureEventAI.cpp:1371-1375`), so the AGGRO event fires as the C++ Aggro does | I2-I8, P1-P5, P7-P9, K1-K3, os-phases from Portal |

### 1.14 Under the loaded module (what the rows do on a C++ world)

| Rows (R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` 'EventAI' on 80935, 80938, 80939, 80970 | no | the registered script wins in the AI selector (`CAS:43-46`) |
| R1's `creature_ai_events` / `creature_ai_scripts` | no | read only by the EventAI, which no unit gets |
| a `gossip_menu` with the watcher option on 142343 | no | the gameobject's script hello answers first and sends text 90630 itself |
| the quests' start script (40107, 40115) | **yes, unless gated** | the core runs a quest's start script on every accept; the module's accept hook runs too: two pedestal NPCs. R1 must leave `StartScript` 0 and start from a step the module never reaches, or gate it (the builder proves it, DECISIONS 1) |
| R1's `generic_scripts`, `conditions` | no | started only by R1's EventAI steps and menus |

Verdict: nothing doubles if the quest start is not a plain `StartScript` (the one row a C++ world would run). Unloading the module
hands every unit to R1 at its next load. The gameobjects keep their script names; on a rows world the core finds no script and
the pedestal is a plain quest giver, the portals and devices plain objects.

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (432 flat cards) and every `test-cases/**` card, generator and SHEET on
fork/tc/cards-new-way (1888 files) for Ostarius, Uldum, Gate Construct, Defense Sentry, Debilitating Device, Defense Portal,
Pedestal, Stone Watcher of Norgannon, Gates of Uldum, Gate Keeper, Uldum Awaits, Guardian of the Gate, the script names, the ids
80935, 80938, 80939, 80969, 80970, 7918, 142343, 3000270, 3000271, 2946, 2966, 40106, 40107, 40114, 40115, 60102, 60103, the guids
17230 and 2565818, the spells 57000-57005, and every `.go xyz` within 300 yd of the pedestal.

| Hit | What it is | Verdict |
|---|---|---|
| none | no card reads this module or names Ostarius | the 4 cards of section 5 are new |
| trt `scaled/d8-a30p6n.sql` | 57000 as a timer value | keep: a number only |
| Mirage-Raceway SHEET | the guid 4010615 | keep: a number only |
| Thunder-Bluff SHEET, `tb_cards.py`, tb-saern | the ids 3057002 | keep: a number only |
| Tanaris ts-slickwick, ts-slickwick-horde | the nearest cards, about 750 yd off; no chat forbid on a yell | keep; the zone yells reach them (5) |

Nothing to rewrite or retire.

## 3. Gap classes (every E and U line)

- **E** (23): W1 (a log, 6.8), W4 (reading), W5 (the conf, 6.8), G11, G12 (reading), I9 (sounds), K4 (melee), K5, K6 (reading),
  Y5 (reading), X2-X4 (data), S1-S10 (data).
- **U** (8):
  - W3: `module unload` is a console command.
  - G6-G10: the raid branch needs a group of 20 or more and a real quest accept (DECISIONS 1).
  - P10: the anti-leash needs the boss dragged 150 yd east; it is rooted until phase 4 and Summon Player keeps its victim near
    (DECISIONS 3).
  - Q7: the kill yell is a coin (DECISIONS 5).
- **M without a card**: none.

## 4. Party

- **One alone** on os-gate and os-intro (`party = ["One"]`, `group = false`): the level 60 Human Paladin, Alliance (4.1). Alone,
  One is the boss's whole threat list in os-intro: the victim (the scan, Summon Player), the constructs' nearest player.
- **Orko alone** on os-gate-horde (`party = ["Orko"]`): the Horde gate branch (40114, 2966).
- **One and Pali** on os-phases (`party = ["One", "Pali"]`, `group = false`): One the victim (in melee; the first to hit, so the
  top of the threat list), Pali the second player: the portal's opener (P6), the device's walker and user (F3, F4) and Chain
  Lightning's target 20 yd off (Q5), none of which the victim can do (Summon Player pulls him back within 3 s, P7).
- **Survival:** `.god on` on both in the Setup and `.modify hp 500000` (health and max) before each push group: the constructs'
  Conflagration, the sentries' Rain of Fire and Blizzard, Shockwave, Harsh Winds and the boss's melee. The stuns (Shockwave, the
  scan, Mortality Scan) hold a player; no judged action waits on a stunned player except Pali's clicks (7.5).
- GM only for the setup and the reads: `.gm on/off`, `.god on/off`, `.modify hp`, `.go xyz`, `.npc summon 80970`, `.npc info`,
  `.npc aiinfo`, `.npc near`, `.list auras`, `.gps`, `.damage` (the HP pushes on the boss alone), `.die` (the watcher in the gate
  cards; a leftover 80970 in a Restore), `.quest add`, `.quest complete`, `.quest remove`, `.additem`, `.unaura`. The clicks, the
  turn-ins, the option, the walks, the pull, the portal and the device are a player's, GM off.

### 4.1 Character and faction

| Unit / object | Role | Faction | For One / Pali (Alliance) | For Orko (Horde) |
|---|---|---|---|---|
| Ostarius 80935 | the boss | 7, then 14 from the intro's 18 s | not attackable until phase 1, then hostile | the same |
| Gate Construct 80938 | the wave add | 14 | attacks | attacks |
| Defense Sentry 80939 | the AoE turret | 14 | never selectable | never selectable |
| Uldum Pedestal 80970, the bunny 80969 | the start, the channel's target | 35 | not selectable | not selectable |
| Stone Watcher of Norgannon 7918 | the old chain's NPC | 35 | friendly | friendly |
| Pedestal of Uldum 142343 | the quest giver gameobject | none | 40106 / 40107, 2946 | 40114 / 40115, 2966 |

Lead faction: **One** (Alliance) on os-gate, os-intro and os-phases (Pali with him on os-phases); **Orko** (Horde) on
os-gate-horde. Tanaris is contested ground and the boss attacks either faction, so the fight's cards are One's by default; the
gate has a faction branch in the module (`bo:1072-1078`, `bo:1088`, `bo:1105`), the Horde quests 2966 / 40114 / 40115 and a guard
the Alliance side lacks (item 3), so the gate gets a Horde card.

## 5. Card plan (4 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| os-gate | `Gate` | One | i1 / i2 / w2 | i3 / w1 | Setup; Lone; Turn-in; Watcher; Empty; Mode C++; Mode rows; Restore | W2, G1-G5, N4, N5 | about 3 min |
| os-gate-horde | `Gate` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Lone; Turn-in; Watcher; Empty; Mode C++; Mode rows; Restore | W2, G1-G5, N4, N5 | about 3 min |
| os-intro | `Intro` | One | i1 / i2 / w2 | i3 / w1 | Setup; Pedestal; Mode C++; Mode rows; Intro; Phase 1; Evade; Restore | W2, N1-N3, N5, I1-I8, P1-P5, P7-P9, K1-K3 | about 3.5 min |
| os-phases | `Phases` | One (+ Pali) | w2 (i1 / i2 with ServerTrace.Enable 1: the `.trace at` hops) | i3 / w1 (the same) | Setup; Pedestal; Mode C++; Mode rows; Portal; Fire; Frost; Device; Melee; Enrage; Death; Restore | W2, N3, N5, P6, Y1-Y4, F1-F5, Q1-Q6, X1 | about 5 min |

One card per subject for both modes: no `-cpp` twin. The world proof is W2 (`.npc aiinfo`), judged by the steps Mode C++ and
Mode rows. Every other clause expects the C++ value. **R1 is not built** (section 8.2): until it lands every clause but W2's Mode
rows, G2, G3 and the Setup premises is red on the rows worlds; that red is D1-D6, not a card defect. On a rows world before R1 the
boss cards stop at their Pedestal step (no `seen 80935` in s..s+30: the later steps' marks are missing and they fail, no other
harm). KNOWN FAILS (`expect_fail`): Mode rows on the C++ worlds i1 / i2 / w2 / local, Mode C++ on the rows worlds i3 / w1; nothing
else (no rows bridge:). No check reads a module defect of 8.2 (G4 reads only the option both readings agree on).

Expected:
- C++: green but Mode rows (expected red).
- Rows (before R1): Mode rows green, Mode C++ expected red, G2 and G3 green, every other step red (D1-D6). After R1: green but
  Mode C++.
- A world in the wrong mode: both mode steps red, one of them undeclared (exit 1).

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; the runs share nothing. **Within one
world:** the four cards are mutually **"not with"**: they share the pedestal spot and its gameobject (each toggles it: N4, I7),
the watcher's 10 yd guard (G4 reads 7918 and 80970 within 10 yd), the "in progress" test and the adds' `GetClosestCreatureWithEntry(80935,
500 yd)` (a second boss would take over the first one's portals, devices and constructs). Run them one after another on a world.
No global state is touched: **no "alone on its world"**. The lockout (`bo:47`) is process-wide, but the cards only ever write 0 to
it (N4, P9) and none reads it (the raid branch is U); no event, no saved variable, no clock. The zone yells reach every card in
Tanaris on the same world (ts-slickwick, ts-slickwick-horde): they carry no chat forbid today; a Tanaris card that gains one is
"not with" os-intro and os-phases. **No cut into sub-cards** (memory "Split cards for the lab"): os-phases (about 5 min) hangs every
step on one boss and one push series; a cut repeats the 23 s pedestal and the 35 s intro and splits the device count Q6 reads from
F2 (DECISIONS 2).

### 5.1 Card spec

Build them with a generator `test-cases/Ostarius/os_cards.py` that copies, as they stand, the `.list auras` reads of
`test-cases/Stratholme/st_cards.py`, the chat recorder of `test-cases/Arathi-Highlands/ah_cards.py`, the `gps_probe` of
`test-cases/Blackrock-Spire/bs_cards.py`, the gossip clicks (`{ click = guid }`, `GetGossipOptions`) and quest turn-ins of the
newer zone generators, the wire reads (`attack start by`, `seen`, `gone`, `go+`, `go~`, `go-`, `spell ... by`) of the newer
generators, and the HP-push and swing-off steps of `test-cases/Dark-Reaver/rk_cards.py` (rk-reaver) and
`test-cases/Dragons-of-Nightmare/dn_cards.py`.

Each card's `[card]`:
- `title` starting "Ostarius: " (os-gate "Ostarius: the pedestal's gossip and the Stone Watcher (Alliance)", os-gate-horde
  "Ostarius: the pedestal's gossip and the Stone Watcher (Horde)", os-intro "Ostarius: the pedestal, the intro and phase 1",
  os-phases "Ostarius: the phases, the adds and the death");
- `dungeon = "Ostarius"`, `family = "os"`, `suites = ["Ostarius"]`, `covers = ["modules/mod-wboss-ostarius/"]`;
- `depends` = `core:modules/mod-wboss-ostarius/`, `rows:20261119180000` (os-rows-2) and `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (the mode
  steps only), the "not with" list (the other three os- cards) and the line `Lead faction: One (Alliance): the boss is hostile to
  both factions on contested ground` (os-gate-horde: `Lead faction: Orko (Horde): the module's Horde gate branch, 40114 and
  2966`);
- `setup_reason` (os-intro, os-phases) = "the real start is a raid quest accepted at the pedestal by a group of 20 or more; `.npc
  summon 80970` starts the same pedestal AI, which summons the boss"; (the gate cards) = "the quest states are set by `.quest add`
  / `.quest complete`: the chain's earlier quests are not the subject";
- `trash` = what open check 6.9 finds near the pedestal; until then "none known" with a forbid on any `attack start by` entry but
  80935, 80938 from the Pedestal step on.

Quotes cite the row ids. English text. No task ids in code comments.

Rules the cards keep:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`; `.go xyz` to the card's stand; premises: `.npc near`
  lists no 80935, 80938, 80939, 80970 and no 7918 (a leftover from another run: the card stops, it does not clean another card's
  world); the bunny 80969 alive (`.npc near`); the pedestal 17230 present (`.gobject near`); `.modify hp 500000`; the chat recorder
  armed; `.gm off`; then **2 s before any `seen` / `gone` / `go+` check**. `forbid_err` from Setup.
- **No raid quest**: no card holds 40107 or 40115 (U, DECISIONS 1); the gate cards' quest states are set with `.quest add` /
  `.quest complete` and taken back with `.quest remove` in the Restore.
- **Kills one unit at a time**: the HP pushes are `.damage` on the boss alone; `.die` only on the watcher (gate cards); no
  `.aoedamage`.
- **Swing off for the pushes**: One stays in melee with his swing stopped from the first push on, so the pushes are the boss's only
  damage and every `.npc info` health is exact. Each push first puts Pacify Self 19951 on One (`.aura`, removed by the Restore):
  a `.damage` starts the attacker's melee when he has no victim (`Unit.cpp:926-930`), and the next swing check would land a hit
  past the edge or, One facing away, send `swing refused: facing` (run w2-20261123-045517: y0, f0, q); pacified, the check
  ends in `ATTACK_RESULT_CANT_ATTACK` (`Unit.cpp:424-425`) with no swing and no packet.
- **Each push's amount from a fresh `.npc info`** (`health - target`), never from a sum.
- **benilla is the client**: every say, yell, emote, notification and `.npc info` line as the client shows it is an assumption
  until a first run records it; every text quote says "benilla, unverified" until then (7.1).
- **No eyes clause**: every check is a wire, chat, aura, gossip or `.npc info` read.
- **A chat forbid needs a chat line in its window**: every step with a forbid ends with a `gps_probe` before its last mark.
- **No `wait_for` on a line one mode may never produce**: only the boss cards' Pedestal `wait_for` `seen 80935` (30 s, with the
  Pedestal step's own fail when it times out on a rows world); every other window is a clock window from its mark.
- **Timer windows:** each C++ time `T` is judged in `mark+T-1 .. mark+T+1.5`; the random gaps one second wider each side.
- **The Restore** removes what the card made: `.die` on any 80970 left within 20 yd (rows worlds: the 'NullAI' pedestal
  NPC stays), `.quest remove` of the card's quests, the plates taken (`.additem 60102 -1`, `.additem 60103 -1`), `.unaura` of the
  card's auras, `.gm off`, `.god off`; the Gate cards delete every Stone Watcher 7918, its corpse too (`.npc delete` on each pick by name:
  a corpse of the Watcher step's `.die` lies 900 s and is the next card's leftover); the pedestal gameobject goes back to ready by
  `.gobject set gostate 17230 0` + `.gobject set lootstate 17230 2` + `.gobject select 10` + `.gobject reset`, in the Setup and
  the Restore of every card (7.4).

The cards:
- **os-gate** (One; stand 8 yd south of the pedestal).
  - Setup as above.
  - Lone (G1): `.quest add 40106`, `.additem 60102`, `.additem 60103`, `.quest complete 40106` (7.7); `{ click = 17230 }`;
    `GetNumGossipActiveQuests()` 0, `GetNumGossipAvailableQuests()` 0, `GetNumGossipOptions()` 0; `CloseGossip()`; `.quest
    remove 40106`.
  - Turn-in (G2, G3): `.quest add 2946`, `.quest complete 2946`; `{ click = 17230 }`: `GetNumGossipActiveQuests()` 1, title
    "Seeing What Happens"; the turn-in (mark t); the chat line "Seeing What Happens completed."; G3: one new `seen 7918` in
    t+4..t+7.5 within 5 yd of the pedestal.
  - Watcher (G4, G5): `TargetByName('Stone Watcher of Norgannon')`, `.die`; at +2 `{ click = 17230 }`: `GetNumGossipOptions()` 1,
    the text "Summon Stone Watcher"; `SelectGossipOption(1)` (mark w); G5: one new `seen 7918` in w..w+2.5 within 3 yd of
    (-9619.19, -2815.02), `gone` for it in w+59..w+62.5.
  - Empty (N4, N5), after the clicks (the card's summon skips the accept's own use of the pedestal, so the NPC's toggle at 23 s
    leaves it in use and the client refuses a click on it: 7.4): `.gm on` (the NPC is invisible and not selectable to a player:
    7.6), `.npc summon 80970` at One's stand (mark s); `TargetByName('Uldum Pedestal')`, `.npc aiinfo` (W2: Mode C++ wants
    `npc_uldum_pedestalAI`, Mode rows wants CreatureEventAI); `.go xyz` 110 yd north (a GM still counts for the 100 yd test);
    at s+27 back to the stand, `.gm off`; N4: no `seen 80935` in s..s+30, a `go~` for 142343 (or the pedestal seen again in state
    0) in s+22..s+36; N4 / N5: `.npc near` lists no `entry 80935,` and no `entry 80970,`.
  - Mode C++ / Mode rows (W2): the Empty step's `.npc aiinfo`.
  - Restore.
- **os-gate-horde** (Orko; the same stand).
  - Setup: as os-gate.
  - Lone (G1): as os-gate with 40114 (`.quest add 40114`, the plates are not its objective: `.quest complete 40114`).
  - Turn-in (G2, G3): as os-gate with 2966 ("Seeing What Happens", the Horde copy).
  - Watcher (G4, G5): with the watcher of G3 standing, `{ click = 17230 }`: `GetNumGossipOptions()` 0 (the guard); `CloseGossip()`;
    `TargetByName('Stone Watcher of Norgannon')`, `.die`; at +2 `{ click = 17230 }`: 1 option "Summon Stone Watcher" (FindNearestCreature
    takes the living only: 7.8); `SelectGossipOption(1)` (mark w); G5 as os-gate.
  - Empty, Mode C++ / Mode rows: as os-gate.
  - Restore.
- **os-intro** (One; stand 25 yd south-west of the boss's spot, out of its melee and of the square).
  - Setup as above.
  - Pedestal (N1-N3): `.go xyz` to the pedestal NPC's spot, `.gm on`, `.npc summon 80970` (mark s) at One's spot; One stays there
    a GM to s+19.4 (a say carries about 25 yd; a player is never sent the invisible NPC's cast), `.gm off`, `.go xyz` to the stand
    (inside 100 yd) before the 23 s; N1: the four says in their windows; N2: `spell 25425 by 80970` in s+5..s+7.5; N3: `wait_for`
    `seen 80935` (30 s), mark `b`, in s+22..s+24.5, a `gps_probe` of it within 3 yd of (-9637.72, -2787.4). N5: `.npc near` in the
    Intro at about b+15 lists no `entry 80970,`.
  - Mode C++ / Mode rows (W2): at b+4 `TargetByName('Ostarius')`, `.npc aiinfo`: `boss_ostariusAI` / CreatureEventAI.
  - Intro (I1-I8): as the rows; `UnitCanAttack('player', 'target')` false at b+3 (P1's contrast).
  - Phase 1 (P1-P5, P7, K1-K3): One stays at the stand: P7 (Summon Player in b+37..b+39.5, One then at the boss); P1 at b+34..b+37;
    P2 `.list auras` on One at b+40; P3 four `go+ 3000270` in b+34..b+36.5; P4 and K1 four constructs in b+37..b+39 and their
    attack lines, four more in b+49..b+51; K2 at b+37.5..b+42; K3 at b+48..b+53; P5 three new portals in b+74..b+76.5.
    `.modify hp 500000` on One at b+45 and b+65.
  - Evade (P8, P9): at b+79 `.unaura 16805` on One; at b+80 `.go xyz` 130 yd south (mark e), said again at e+1.2 (a hop under
    the construct's confuse did not move One's server place: run i3-20261123-140238); P8 in e..e+4; at e+20 `.gm on`, `.go xyz` 60 yd off; P9 `gone`
    80935 in e+29..e+33.
  - Restore.
- **os-phases** (One in melee of the boss's spot, Pali on a stand 20 yd south of it, out of the square).
  - Setup as above, both players.
  - Pedestal (N3): as os-intro's Pedestal without its say windows; mark `b`.
  - Mode C++ / Mode rows (W2): as os-intro.
  - Portal (P6, from b+36): One `AttackTarget()` (the top of the threat list), swing off at b+38; Pali `.go xyz` 10 yd from the
    nearest portal (its `go+` spot), walks to 3 yd, `{ click = guid }` (mark u); P6: `go-` for it in u..u+5; the next wave's new
    `seen 80938` count = the live portals before u minus one; Pali back to his stand (`.go xyz`).
  - Fire (Y1-Y3, from b+60): y0 push to 1663201 (no yell, no sentry in y0..y0+3); y push to 1663199 (Y1 in y..y+2.5); Y2 at
    y+3; Y3 in y..y+26.
  - Frost (F1, F2, F5, Y4, from y+30): f0 push to 1188001 (no yell, no device in f0..f0+3); f push to 1187999 (F1); Y4 in f..f+26;
    F5 two waves 9..11.5 s apart in f..f+25; F2 four new devices in f+19..f+21.5.
  - Device (F3, F4, from f+5): Pali (GM off, `.unaura 57001`) `.go xyz` 15 yd from a device of F1, walks to 4 yd (mark v); F3 at
    v+2.5; `{ click = guid }` (mark k); F4 in k..k+5.5; Pali back to his stand by f+25.
  - Melee (Q1-Q5, from f+30): `.modify hp 500000` on both; q push to 712799: Q1 in q..q+3; Q2 at q+4 and q+7; Q3 the first pair
    in q..q+2.5; Q4 in q+9..q+11.5; Q5 on Pali in q+14..q+16.5 and 14..16.5 s later; at q+35 the push to 475201 (no Stomp in
    +0..+3), at q+40 to 451439 (the second pair in +0..+2.5).
  - Enrage (Q6, from q+45): z push to 356399: Q6 in z..z+9.5 (six devices: F2's wave made the count six; q came before f+40, so
    no second device wave: the Frost step's clock keeps q inside f+30..f+39).
  - Death (X1, from z+12): `.damage` the rest (mark d); the yell and the summons in d..d+2.5; One a player to d+33, the bunny's
    `gone 80969` in d+15..d+32.
  - Restore.

## 6. Open checks (the lab, read-only)

Nine points (eight SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2, 3, 4 and 8 decide whether a world can run the cards.

1. The templates as each world has them (1.1, 4.1, S1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `rank`, `health_min`, `health_max`, `faction`, `unit_flags`, `loot_id`, `spell_list_id`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (80935, 80938, 80939, 80969, 80970, 7918);
   ```
   Expected: as `w0510`: 80935 2376000 hp, faction 7, `ai_name` '', 'boss_ostarius'; 80938 / 80939 faction 14 and their script
   names; 80969 'NullAI'; 80970 'NullAI', 'npc_uldum_pedestal'; 7918 'EventAI'.
2. The spawns and the bunny's state (S2, X4, the Setup premises):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax` FROM `creature` WHERE `id` IN (80935, 80938, 80939, 80969, 80970, 7918);
   SELECT * FROM `creature_respawn` WHERE `guid` = 2565818;   -- the DB that holds it
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `state` FROM `gameobject` WHERE `id` IN (142343, 3000270, 3000271);
   ```
   Expected: the bunny 2565818 alone (25 s), no pending respawn; the pedestal 17230 alone; no 3000270 / 3000271 spawn.
3. The gameobjects (S3, P6, F4):
   ```sql
   SELECT `entry`, `type`, `name`, `faction`, `flags`, `size`, `data0`, `data1`, `data3`, `data4`, `script_name` FROM `gameobject_template` WHERE `entry` IN (142343, 3000270, 3000271);
   ```
   Expected: as `got`. Locks 93 and 12 are the client's `Lock.dbc`: what opens them (a plain open, a skill, a cast time) is a lab
   point (7.4).
4. The quests and their relations (S4, G1-G3):
   ```sql
   SELECT `entry`, `Title`, `RequiredRaces`, `PrevQuestId`, `Type`, `ReqItemId1`, `ReqItemId2`, `ReqCreatureOrGOId1`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (2946, 2966, 40105, 40106, 40107, 40113, 40114, 40115);
   SELECT * FROM `gameobject_questrelation` WHERE `id` = 142343;
   SELECT * FROM `gameobject_involvedrelation` WHERE `id` = 142343;
   SELECT * FROM `quest_end_scripts` WHERE `id` IN (SELECT `CompleteScript` FROM `quest_template` WHERE `entry` IN (2946, 2966));
   ```
   Expected: as `qt`, `qr`, `qi`, `qes`; 40107 / 40115 `StartScript` 0 (1.14).
5. The texts (S7):
   ```sql
   SELECT * FROM `npc_text` WHERE `ID` = 90630;
   SELECT * FROM `gossip_menu` WHERE `entry` = 90630;
   SELECT `entry`, `male_text` FROM `broadcast_text` WHERE `entry` = 66110;
   ```
   Expected: the npc text; no gossip menu row; 66110 "Malfunction. Unable to create more constructs."
6. The spells (S10, the lifetimes without the script):
   ```sql
   SELECT `entry`, `name`, `durationIndex`, `effect1`, `effectApplyAuraName1`, `effectRadiusIndex1` FROM `spell_template` WHERE `entry` IN (25425, 26229, 26638, 27993, 19798, 23918, 28293, 31366, 16805, 21367, 22479, 24669, 57000, 57001, 57002, 57003, 57004, 57005);
   SELECT * FROM `spell_script_target` WHERE `entry` = 57004;
   ```
7. No rows yet, and the id block free (R1):
   ```sql
   SELECT * FROM `creature_ai_events` WHERE `creature_id` IN (80935, 80938, 80939, 80970);
   SELECT `id` FROM `creature_ai_events` WHERE `id` BETWEEN 5503801 AND 5503899;
   SELECT `id` FROM `creature_ai_scripts` WHERE `id` BETWEEN 5503801 AND 5503899;
   SELECT `id` FROM `generic_scripts` WHERE `id` BETWEEN 5503801 AND 5503899;
   SELECT `condition_entry` FROM `conditions` WHERE `condition_entry` BETWEEN 5503801 AND 5503899;
   SELECT `entry` FROM `broadcast_text` WHERE `entry` BETWEEN 5503801 AND 5503899;
   SELECT `entry` FROM `gossip_menu` WHERE `entry` BETWEEN 5503801 AND 5503899;
   ```
   Expected: all empty.
8. The module and the content phase on each world (W1, W5, G8): `mod-wboss-ostarius.Enable` in the world's conf (C++ worlds 1,
   rows worlds 0 or unloaded); the start log's `ldr:21` line (C++) or `ldr:17` line / "Script not found" lines (rows); the
   world's content phase setting (`Wd:978`).
9. What else is hostile near the pedestal (the Pedestal step's forbid, `trash`):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z` FROM `creature` WHERE `map` = 1 AND `position_x` BETWEEN -9760 AND -9480 AND `position_y` BETWEEN -2960 AND -2640;
   ```
   Expected: a list; each hostile entry goes into `trash` and the forbid list.

## 7. Notes for the first runs, lab questions

1. benilla texts: the says, yells, the emote, the notifications and the `.npc info` lines (faction, flags) are recorded on the
   first C++ run; the quotes follow the record.
2. Triggered spells send no spell start: 57000, 57002, 57004, 25425, 16805, 21367, 24669, 22479, 28293, 19798, 26638 are cast
   triggered; if the wire tag reads only the start, those checks read the server trace `spell_go`, and the `.list auras` reads
   (I4, I6, P1, K2) carry them alone.
3. Does `SetInCombatWith` + `AddThreat` on the summoned boss call `Aggro` (`SAI:65-75`)? If not, the intro never starts and the
   boss stands rooted in phase 0 (N3 passes, I2 on fails): that would be a module defect, recorded, and the cards would need a
   player's hit to start it (not possible: not attackable).
4. The gameobject lines: `go+` / `go-` for 3000270 and 3000271, `go~` for 142343 (N4, I7) and for a used device (F4); what lock 93
   asks of a player (P6: a plain open or a cast time) and whether a Mortality Scan breaks it; the pedestal's state after a card
   (each toggle flips it; the Restore does not reset it). First runs (i1, 2026-11-23): a toggle of a ready pedestal leaves it in use
   (`go~ 142343 state 1 -> 0`; a quest giver in GO_ACTIVATED has no reset of its own), and the client refuses a click on a
   gameobject in use ("no service on gameobject"). In play the quest accept uses it first (`bo:1195`) and the toggle at 23 s or
   27 s resets it; the cards' `.npc summon` skips the accept, so the gate cards click before Empty. The Setup and the Restore of
   every card reset the pedestal and judge it by its last wire state line, so the cards run one after another on one world.
   `ResetDoorOrButton` returns at once on a ready loot state, and the rows' use (`SET_GO_STATE` + the in-use flag; no script
   command sets a loot state) leaves the loot state ready, so a bare `.gobject reset` left the rows' pedestal in use (run
   w1-20261123-140235). The reset therefore first sets state 0 and loot state 2 (activated, the module's use) by guid, and then
   `.gobject select 10` + `.gobject reset` takes the module's path in both modes: in-use flag off, state 1, loot state ready.
5. Pali's clicks under a construct's Mortality Scan (a stun): if a click is refused, Pali clicks again after the scan's 11 s and
   the step's window opens from the click that took.
6. Not selectable units (80970, 80939): whether `TargetByName` and `.npc aiinfo` / `.list auras` reach them as a GM; if not, the
   reads go by `.npc near` and the wire `aura` lines. First runs (i1, 2026-11-23): 80970 (flags_extra 128, invisible) is never
   streamed to a player: no `seen` / `gone`, no spell line, no pick ("You should select a creature."); its says still carry about
   25 yd. A GM sees it and may pick it (the not-selectable flag is stripped for a GM); `.npc near` lists it either way.
7. Quest setup: `.quest add` with the prerequisite chain missing (40105 / 40113, the old chain before 2946 / 2966), `.quest
   complete`, and the gossip Lua (`GetNumGossipActiveQuests` on a gameobject's gossip, the turn-in frames).
8. `FindNearestCreature(entry, 10, true)` takes the living only: the watcher's corpse after `.die` must not hide the option (G4).
9. Settled (run w2-20261123-040804): the bunny has no death line at d (`bo:231-232` sets the death state directly, the health
   stays 1/1); its corpse goes at the 25 s respawn time, seen by a player only, so X1 reads `gone 80969` in d+15..d+32.
10. The Harsh Winds slow (86 %) on Pali's walks (F3): if 57001 is back before the walk ends, the walk is a `.go xyz` to 4 yd and
    the judged part is the click alone.

## 8. Coverage check (Opus)

Independent inventory of the module (7 names, 5 structs, 3 gameobject functions, 1244 + 135 + 22 lines of C++, the README and the
conf) against the world rows on fork/1181dev cf4af65a6 and the core's AI, summon, gossip, quest and spell code.

### 8.1 Every row to its card

Read by a card: W2 (all four); G1, G2, G3, G4, G5, N4 (os-gate, os-gate-horde); N5 (the gate cards, os-intro and os-phases); N1, N2, I1, I2,
I3, I4, I5, I6, I7, I8, P1, P2, P3, P4, P5, P7, P8, P9, K1, K2, K3 (os-intro); N3 (os-intro, os-phases); P6, Y1, Y2, Y3, Y4, F1,
F2, F3, F4, F5, Q1, Q2, Q3, Q4, Q5, Q6, X1 (os-phases). 47 of 47 M.

No card: E: W1, W4, W5, G11, G12, I9, K4, K5, K6, Y5, X2, X3, X4, S1-S10; U: W3, G6, G7, G8, G9, G10, P10, Q7.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/os-module`); none changes what the cards judge on their path
(one or two players, no raid, no leash run).

1. **Medium.** `bo:355-356`: the anti-leash tests only `x > home.x + 150` (a run west, north or south never leashes) and has no
   `return` after `EnterEvadeMode()`. The evade's `Reset` (`bo:129-134`, `bo:102-127`) sets the phase state to 0 while the health
   is still low, so the same update runs `bo:388-426` again on the evading boss: below 70 % the phase-2 yell to the zone and four
   new sentries for 30 min, below 50 % the frost yell and devices, below 30 % the phase-4 yell and a 5 s unroot; `m_currentPhase`
   becomes non-zero, so `bo:428-444` (the 120 yd evade yell, a construct wave) and below 15 % the enrage run too. Fix: a distance
   from home and `return;` after the evade.
   Not in the module fix of 2026-11-23; open.
2. **Medium.** `bo:47`, `bo:1095-1096`, `bo:1108`, `bo:1173`: the 7-day lockout is a `static` in the world process: a restart or
   crash reopens the boss at once; the comment says the bunny carries a 7-day respawn, but its spawn respawns in 25 s (`cre`)
   and nothing reads its respawn time. DECIDED 2026-11-23: a wipe (an evade of a living Ostarius, `bo:136-142`, `bo:182-183`) ends
   the 7-day lock in both modes, as the module's `EnterEvadeMode` now does for a living boss and as the rows' evade step 5503827/0
   (gated IS_ALIVE) does; it is no defect. Still open: a restart or crash reopens the boss at once (the `static`); a removal
   without an evade (a GM delete, a shutdown) keeps the lock. Fix of the rest: a saved variable with the time, or the bunny's
   respawn set to 7 days and read as the gate. The wipe part is fixed on fix/os-module (pending merge), the rows copy in os-rows-2 (update 20261119180000).
3. **Low.** `bo:1088`: `A || B && !watcher && !pedestal` binds as `A || (B && ...)`: an Alliance player who turned in 2946 gets
   the option with a watcher or the pedestal NPC standing there, and can stack Stone Watchers every click. Fix: parentheses.
   Not in the module fix of 2026-11-23; open.
4. **Low.** `bo:1173-1180`: a running lockout refuses the accept with "Your bags are full!" (and the plates were just added).
   Fix: its own message.
   Not in the module fix of 2026-11-23; open.
5. **Low.** `bo:1154-1155`: below content phase 2 the hook returns `false` before anything: the raid quest stays accepted with
   no plates and no boss (uncompletable until abandoned). Fix: remove the quest there too, or gate the quest by condition.
   Not in the module fix of 2026-11-23; open.
6. **Low.** `bo:19-35`: `GetRandomNearbyEnemyPlayer` draws a random unfriendly **unit** and retries up to 10 times when it is not
   a player: with hostile creatures or pets near (Tanaris mobs, hunter pets, the module's own faction-14 adds for a sentry), the
   sentry's AoE (`bo:795`) and Chain Lightning (`bo:503-516`, 20 draws) can skip a turn. Fix: draw among players only.
   Not in the module fix of 2026-11-23; open.
7. **Low.** Stale guids count toward the caps: an evading construct deletes itself without leaving the list (`bo:704-708`), and
   portals and devices that time out (5 min, `bo:611`, `bo:664`) stay listed; in a long fight `size() >= cap` (`bo:544`, `bo:591`,
   `bo:644`) stops the waves early. Fix: prune the lists of missing objects before the cap test.
   Not in the module fix of 2026-11-23; open.
8. **Trivial.** `bo:866-876`: every device walks every player of the map every 2 s (up to 30 devices); a grid search of 10 yd
   would do.
9. **Trivial.** The sounds: `SOUND_PLAYER_DEATH` 80284 is no sound entry (30284 'Ostarius_Kill' meant), `SOUND_ENRAGE` 30289 and
   `SOUND_DEATH` 30290 are swapped against `snd`, and `PlaySound` ignores its zone flag (`bh:131-134`).
10. **Trivial.** `bo:59`, `bo:485`: the health mark is a `uint8` (29.99 % kept as 29, harmless); `bo:1091` and `bo:1113` send the
    gossip text twice; `bo:739-740` the construct's wait underflows while channelling (reset before use); the construct
    template's spell list 72060 (Uldaman's Ancient Stone Keeper) is dead under the script; `bh:5` `#pragma once` after the
    namespace opens.
11. **Doc.** `readme`, `ldr:1-3`: a task token and a tool reference (no task names in code or docs of the module). Fix: drop them.

Rows defects:
- **R1 (high): no rows.** On a rows world nothing of the encounter exists: the pedestal is a plain quest giver that hands the raid
  quest to anyone who finished Gates of Uldum / Uldum Awaits (uncompletable), and no boss can appear. The package (a dated world
  update on fork/1181dev, like the Dragons of Nightmare's; **do not build now**):
  - Ids: **5503801-5503899** (99 ids, free: Sources). `creature_template.ai_name` 'EventAI' on 80935, 80938, 80939, 80970;
    `creature_ai_events` / `creature_ai_scripts`: the pedestal NPC (four says, Shockwave, the boss summon or the empty toggle,
    its despawn); the boss (the intro chain on timers, phase 1 at 35 s, HP events 69 / 49 / 29 / 14, the waves, Summon Player,
    the evade yell and clean-up, phase 4's timers, the death); the construct (the scan, conflagration, no melee); the sentry
    (root, flags, the AoE switched by the boss's frost phase); the gameobjects (the portal's open, the device's aura and use) by
    gameobject scripts or `GO_TIMER` 105; a `gossip_menu` on 142343 with the watcher option (`QUESTREWARDED` 8, negated
    `NEARBY_CREATURE` 20) and the raid gate's quest menu; the accept's start (plates `CREATE_ITEM` 17, the pedestal NPC
    `TEMP_SUMMON_CREATURE` 10, the watcher's removal, `SET_GO_STATE` 80), placed so that a C++ world never runs it (1.14);
    `broadcast_text` for the literal yells, says and the emote.
  - Every id checked free again by `scripts/package_gate.py` before its hand-off; each step's layout is the builder's, against
    `SMh`, `EAI` and `Cond`.
  - **What rows may not express here** (core request candidates; the builder confirms each against `SMh` / `EAI` / `Cond`
    first): a group member count condition (G6, D17); a stored-time-against-now condition for the lockout (G11, D17; or the
    bunny's 7-day respawn, DECISIONS 4); a random point in a square and a summon at each listed gameobject (D13); a gameobject's
    area aura with the stealth and GM filters (D14); "the victim out of melee reach" for Summon Player and a 15-30 yd target band
    for Chain Lightning (D15); a combat reach and bounding radius factor (D16). Up to seven.
  - Post-check: on a rows world the four cards turn green but Mode C++.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | G1 on any quest or option offered; G2 on no active quest; G3, G5 on no watcher or a second one, G5 on a watcher gone before 59 s or still there at 62.5 s; G4 on the option shown with the watcher standing (Horde) or missing after its death; N1-N3 on a say, Shockwave or boss missing or out of window; N4 on a boss with no player near; N5 on the NPC left; I1-I8 on a missing aura, yell, faction or toggle, or one out of window; P1 on the boss attackable before 35 s or not after; P3, P5, F1, F2 on another count of new objects or one outside the square; P4, F5 on a wave count other than the live portals or a gap outside its range; P6 on the portal still there or the next wave not one fewer; P7 on no summon; P8, P9 on an add or object left or the boss still there after 33 s; K2, K3 on no scan or no conflagration in window; Y1 on a sentry at 70 % exactly or not four below; Y2 on no root; Y3, Y4 on a sentry silent or the wrong school; F3 on no cold within 10 yd or cold on One far away; F4 on the device not gone; Q1 on an add left; Q2 on the root kept; Q3 on no second stomp at 19 % or one at 20 %; Q4, Q5 out of window; Q6 on another count; X1 on no yell or an add left |
| 2. GM-set vs played | (the character: 4.1) played: the clicks, the turn-in, the option, the walks, the portal's open, the device's use, the attack; GM-set: the stands, god mode, the health pool, the quest states, the pedestal NPC's summon, the HP pushes (`.damage`), the watcher's death, the reads, the Restore |
| 3. places a player cannot reach | none: the pedestal stands on open ground |
| 4. which world | W2: `.npc aiinfo` names the module's struct on a C++ world and CreatureEventAI on a rows world |
| 5. shortcut kills | `.damage` on the boss alone (the pushes and the death); `.die` on the watcher (a friendly summon, G4); no `.aoedamage` |
| 6. anchored windows | the pedestal on `s`, the boss on `b` (its `seen`), the pushes on `y`, `f`, `q`, `z`, the death on `d`, the evade on `e`, the clicks on `t`, `w`, `u`, `k`, the walk on `v`; one `wait_for` (`seen 80935`) |
| 7. scaled | none (the real timers; the HP pushes stand for the fight's damage) |
| 8. what the cards do not see | the E and U rows (section 3): the raid gate and the real accept, the lockout, the anti-leash, the kill yells, the caps; items 1-8, 10 off the path |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on rows "Script not found" is the start's, before the run |
| 10. staleness | `depends` = the module, `rows:20261119180000`, `trt:crates/trt/` |
| 11. Setup does only its subject | the stand, the premises, `.god on`, the health pool; the pedestal NPC's summon is the boss cards' first judged step, not Setup |
| 12. the lead's faction | One (Alliance) on the fight and the Alliance gate; Orko (Horde) on the Horde gate branch (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The raid branch and the real accept (G6-G10).
   - Default: **U**; the boss cards start from `.npc summon 80970` (1.2).
   - Alternative: 230 writes a group of 20 for One (group and member rows, the grouped-login recipe, offline members count,
     `Gr:259`); a card `os-gate-raid` then reads the quest menu, accepts 40107 for real (the plates, the lockout, the watcher's
     deletion, the pedestal used, the boss), and a GM select of "<Pedestal is regaining energy...>" ends the lockout (G7). It
     touches the process-wide lockout: that card is **"alone on its world"** (the state: `lastOstariusSummonTime`, `bo:47`).
2. Cards.
   - Default: **four cards** (os-phases about 5 min).
   - Alternative: cut os-phases into os-phases-fire (Portal, Fire, Frost, Device) and os-phases-end (Melee, Enrage, Death), each
     with its own pedestal and intro wait (+1 min each).
3. The anti-leash (P10, item 1).
   - Default: U; fix item 1.
   - Alternative: after the fix, a card drags the phase-4 boss 150 yd (Summon Player makes it a lab question first).
4. The lockout (G11, D7, D17, item 2).
   - Default: the bunny's respawn becomes the gate on both modes (its spawn 604800 s; the module and R1 read "the bunny alive");
     the `static` goes.
   - Alternative: a saved variable with the time and a core condition "a stored time older than N s".
5. The kill yells (Q7).
   - Default: U (a coin).
   - Alternative: a card lets One die (`.god off`) up to six times and wants at least one of the four lines (1/64 to fail).
6. Module defects 1-11.
   - Default: items 1-7 (medium, low) fixed on `fix/os-module`, R1 copies the fixed forms; items 8-11 notes (9 and 11 in the same
     fix).
   - Alternative: fix all; each behaviour change copied into R1 in the same package.

## Counts

78 mechanic rows: M 47, E 23, U 8. All 47 M are read by a card.

| Class | Rows |
|---|---|
| M (47) | W2, G1, G2, G3, G4, G5, N1, N2, N3, N4, N5, I1, I2, I3, I4, I5, I6, I7, I8, P1, P2, P3, P4, P5, P6, P7, P8, P9, K1, K2, K3, Y1, Y2, Y3, Y4, F1, F2, F3, F4, F5, Q1, Q2, Q3, Q4, Q5, Q6, X1 |
| E (23) | W1, W4, W5, G11, G12, I9, K4, K5, K6, Y5, X2, X3, X4, S1, S2, S3, S4, S5, S6, S7, S8, S9, S10 |
| U (8) | W3, G6, G7, G8, G9, G10, P10, Q7 |

D: 22:

| Class | Count | D |
|---|---|---|
| rows wrong | 6 | D1, D2, D3, D4, D5, D6 |
| module wrong | 6 | D7, D8, D9, D10, D11, D12 |
| open | 5 | D13, D14, D15, D16, D17 |
| accepted | 1 | D18 |
| rows equal | 4 | D19, D20, D21, D22 |

Module defects: 11 items: medium 2 (item 1, the one-sided anti-leash that re-runs the phases; item 2, the lockout in memory), low
5 (items 3-7), trivial 3 (items 8-10), doc 1 (item 11). Rows defects: 1 (R1 high). Rows wip: **needed** (R1, one package, ids
5503801-5503899, not built; up to seven core request candidates, 8.2).

Old cards: none of the module's; the number hits keep (section 2).

Open checks: 9 (6.1-6.9).

New cards: 4, led by One (Alliance) on three (Pali with him on os-phases) and by Orko (Horde) on os-gate-horde:

| Folder | Cards |
|---|---|
| `Gate` | os-gate, os-gate-horde |
| `Intro` | os-intro |
| `Phases` | os-phases |
