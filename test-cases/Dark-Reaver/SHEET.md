# Dark Reaver of Karazhan (map 0, Deadwind Pass, the world boss 80936): the audit sheet

Opus 5.5 (the coverage check of the world boss module). Same structure as `test-cases/Nerubian-Overseer/SHEET.md` and
`test-cases/Lord-Kazzak/SHEET.md`. the owner’s rule: a world boss is done like a dungeon, by its module and not by the flat
cards; measure the C++ first, then make the rows identical (rows that differ from the fixed C++ are a rows defect; where
rows cannot say it, a core request, not a divergence). Row ids (F4, K2 ...) are cited in the quotes of the card to be generated;
D-numbers are the parity differences of section 1.7.

It covers the whole module `modules/mod-wboss-dark-reaver`: **two structs and two registered names**, `boss_dark_reaver`
(`bdr:50-325`) and `lurking_shadow` (`bdr:327-383`), registered at `bdr:385-398`. No struct is left without a name: **no dead
code**. The boss is **Dark Reaver of Karazhan 80936** (level 63 elite, rank 3, 1610432 hp, faction 73), spawned once as guid
**2561449** at the Karazhan door in Deadwind Pass (zone 41). It rides a steed out of combat (46224, cast at every reset, at home
and at a respawn) and dismounts at the pull with one of two yells. In a fight it times (`bdr:156-301`):
- **Cleave** 20684 on the victim at 10 s, then 10-16 s after each cast that lands;
- **Nimble Reflexes** 6264 (a parry aura on itself) at 26.5 s, then 26.5-30 s;
- **a summon yell** every 20 s (one of two);
- **a wave of four Forlorn Spirits 80937** every 22 s, 5 yd around the boss or around a random player (50/50), each with Ghost
  Visual 22650, a self-cast Twisting Nether 23700 and the boss's threat list copied, sent at that player;
- **a Lurking Shadow 81266** at 25 s, then 2-10 s after each later wave, at a random player with 10000 threat on him; the shadow
  takes damage only from the class of the first player it fights and wears that player's weapons;
- **Unbalancing Strike** 26613 on the victim at every 10 % of health lost;
- **Furious Anger** 16791 with Deterrence 19263 and an emote, once, below 15 %;
- **Pierce Armor** 6016 on the victim after a hit of 300 or more that beats the record hit, at most every 10 s
  (`bdr:142-154`), read from an **uninitialised** member (module defect 1);
- **an anti-leash**: outside zone 41 a yell and an evade (`bdr:161-166`).

At an evade or a death every spirit and shadow within 200 yd is despawned (`bdr:94-108`, `bdr:139`); a death yells (one of two)
and sets the respawn to a random **48-64 h**, saved (`bdr:130-140`). A player kill yells one time in two (`bdr:121-128`).

**The module is an event in name only.** It hooks no `game_event`: no `game_event_creature`, `game_event_creature_data`, pool,
addon or linking row names guid 2561449 or entry 80936, and no `GameEventScript` exists for it. No card needs `.event start`.

**Count:** 48 mechanic rows: M 23, E 16, U 9 (22 M read by the card; W1 is a log read for the lab). **Cards: 1** new (`rk-` prefix:
`dr-` is Dragonmaw Retreat's; `rk-` is free in `test-cases/` and in the flat cards): **rk-reaver**. No old card covers the
module (section 2). **Rows today** (fork/1181dev **f01d037cd**, the base world and every dated update): 80936 has `ai_name` '',
`spell_list_id` 0 and `script_name` 'boss_dark_reaver'; 81266 `ai_name` '' and 'lurking_shadow'; no EventAI row names any of
the three units. On a rows world the boss is a plain melee mob with the spawn's 205941 s respawn: no steed, no yell, no cleave,
no reflexes, no spirit, no shadow, no strike, no anger, no despawn. **A rows wip package is needed** (R1, section 8.2; free ids
**5503401-5503499**; no quest, so no quest scripts). **D: 19** (rows wrong 6, module wrong 5, open 2, accepted 2, rows equal 4).
**Module defects: 12 items** (high 1, medium 2, low 6, trivial 2, doc 1). **Rows defects: 3** (R1 high; R2 and R3 low, not the
module's). **Core requests: 2** (the Pierce Armor's hit memory; the shadow's weapon copy). **Lead faction (4.1):** One, the
level 60 Human Paladin (Alliance, alone): Deadwind Pass is contested ground and the boss is hostile to both factions (neutral
content).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-wboss-dark-reaver/` on fork/1181dev **f01d037cd** (the module's last commit **bfc12d0a1**), read by
  `git show`. This worktree is dr-sheet off fork tc/cards-new-way 7d8aeefb2. 400 + 22 lines of C++, the README and the conf:
  - `bdr` = `src/boss_dark_reaver.cpp` (400):
    - `bdr:9-27` the enum: `SPELL_MOUNT` 46224, `SPELL_CLEAVE` 20684, `SPELL_STRIKE` 26613, `SPELL_FURIOUS_ANGER` 16791,
      `SPELL_NIMBLE_REFLEXES` 6264, `SPELL_PIERCE_ARMOR` 6016, `SPELL_DETERRENCE` 19263, `SPELL_GHOST_VISUAL` 22650,
      `SPELL_TWISTING_NETHER` 23700, `MOB_FORLORN_SPIRIT` 80937, `MOB_LURKING_SHADOW` 81266, `DEADWIND_PASS_ZONE` 41.
    - `bdr:35` `quikmafs`, the four offsets (5, 0), (-5, 0), (0, 5), (0, -5).
    - `bdr:37-47` the hard-coded texts: aggro "Mortals shall not defile these lands!" / "You desecrate the Master's lands with
      your filthy footsteps!"; summon "Rise, spirits. Defend the Master's lands!" / "Spirits, rise, and drive back this
      rabble!"; death "Master, I am sorry... I have failed..." / "The Master... is not... well..."; leash "Cowards! I will
      hunt you if you ever return!" / "Leave and never again enter these lands!". `bdr:127` "Join those below...".
    - `bdr:52-55` the constructor calls `Reset()`; `bdr:57-67` the members; `Biggest_Hit` (`bdr:67`) is assigned only at
      `bdr:152`.
    - `SetDefaults` `bdr:69-85`: removes 16791 and 19263; `DoCast(me, 46224, true)`; Cleave 10000, Shadow 25000, Reflex 26500,
      `Last_Pierce_Time` 0, Skeleton 22000, Announce 20000; `Event_State` 0, `LastHealthPercentage` 100.
    - `Aggro` `bdr:87-92` (a yell, 46224 removed). `DespawnAdds` `bdr:94-102` (`GetCreatureListWithEntryInGrid` 81266 and 80937,
      200 yd, `ForcedDespawn`). `Reset` `bdr:104-108` (`SetDefaults`, `DespawnAdds`). `JustRespawned` `bdr:110-113`
      (`SetDefaults` only). `JustReachedHome` `bdr:115-119` (46224 **not triggered**, only out of combat).
    - `KilledUnit` `bdr:121-128` (players only, `urand(0, 1)`). `JustDied` `bdr:130-140` (a yell; `urand(48 * HOUR, 64 * HOUR)`;
      `SetRespawnDelay`, `SetRespawnTime`, `SaveRespawnTime`; `DespawnAdds`).
    - `DamageTaken` `bdr:142-154`: `damage < 300 || damage < Biggest_Hit` returns; at least 10 s (`difftime`) since the last:
      `DoCast(victim, 6016, true)`, the time and `Biggest_Hit = damage`.
    - `UpdateAI` `bdr:156-301`: the victim gate `bdr:158`; the anti-leash `bdr:161-166` (no `return` after `EnterEvadeMode`);
      Cleave `bdr:169-175` (`DoCastSpellIfCan`, re-armed `urand(10000, 16000)` only on `CAST_OK`); Reflexes `bdr:178-184`
      (`urand(26500, 30000)` on `CAST_OK`); Strike `bdr:187-191` (`uint8 LastHealthPercentage - float GetHealthPercent() >= 10`,
      the new value truncated to `uint8`); the announce `bdr:194-200` (20000); the wave `bdr:203-261` (the pick `bdr:206-208`,
      the 50/50 place `bdr:212-225`, four `SummonCreature(80937, x + dx, y + dy, z, o, TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT,
      5000)` `bdr:227-236`, `AddAura(22650)` `bdr:239`, `CastSpell(spawn, 23700, true)` "for visual" `bdr:240`, the threat
      copy `bdr:243-250` with `t->getSourceUnit() == randomTarget ? 5.0f : 0.01f` `bdr:248`, `SetInCombatWith` and
      `AttackStart` `bdr:253-254`, 22000 `bdr:258`); the shadow `bdr:264-288` (its own pick; `SummonCreature(81266, the
      target's x, y, z, randomTarget->GetAngle(its own x, y), TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT, 5000)`; 10000 threat;
      `AttackStart`; re-armed `urand(SkeletonSummonTime + 2000, SkeletonSummonTime + 10000)` `bdr:285`); Furious Anger
      `bdr:291-298` (`GetHealthPercent() < 15`, `MonsterTextEmote("$n becomes angered!", me, true)`, 16791 and 19263
      triggered, `STATE_ENRAGED`); `DoMeleeAttackIfReady` `bdr:300`.
    - `GetRandomNearbyEnemyPlayer` `bdr:304-319`: up to 5 tries of `SelectRandomUnfriendlyTarget(victim, 35.0f)`; a non-player
      or a unit it cannot attack is a retry; the comments at `bdr:205` and `bdr:266` say 25 yd.
    - `lurking_shadowAI` `bdr:327-378`: `currentClass` -1 at `Reset`; `SetClassIfNeeded` `bdr:341-354` (a player only, once:
      `MonsterTextEmote("A $c shadow appears next to $N...", pWho)` `bdr:346`, `SetVirtualItem` slots 0 and 1 from the
      player's main and off hand `bdr:348-351`, the class); `Aggro` `bdr:356-359`; `DamageTaken` `bdr:361-366`
      (`!source->IsPlayer() || class != currentClass && currentClass != -1` -> 0); `DamageDeal` `bdr:368-372` (the class from
      the unit it hits, "just in case"); `UpdateAI` `bdr:374-377` (`DoMeleeAttackIfReady` only).
    - `bdr:385-398` the registration: "boss_dark_reaver" and "lurking_shadow", each a `GetAI`.
  - `ldr` = `src/mod_wboss_dark_reaver_loader.cpp` (22): `ldr:15` reads `mod-wboss-dark-reaver.Enable` (default true);
    `ldr:17` "[mod-wboss-dark-reaver] disabled by mod-wboss-dark-reaver.Enable -- no script registered"; `ldr:20`
    `AddSC_boss_dark_reaver()`; `ldr:21` the "registered from the module" line.
  - `conf` = `conf/mod-wboss-dark-reaver.conf.dist`: `Enable = 1`.
  - `readme` = `README.md`: taken from `src/scripts/events/boss_dark_reaver.cpp`; "unloaded ... the core gives the creatures
    their `ai_name`"; it carries a task token in parentheses (item 12).
- **Core** (fork/1181dev f01d037cd, `src/game/`):
  - `U` = `Objects/Unit.cpp:10148` `SelectRandomUnfriendlyTarget(except, radius, ...)`: every unfriendly unit in range (a
    creature too), the `except` unit removed, line of sight required, one at random. `U:5160` (fork/1181dev) `Unit::Attack`
    sets the attacker's target before `SendMeleeAttackStart`.
  - `TM` = `Threat/ThreatManager.cpp:208` `HostileReference::getSourceUnit()` = the owner of the list (the boss), never a player.
  - `CAI` = `AI/CreatureAI.cpp:128` `DoCastSpellIfCan` (a null target fails), `CAI:354` `DoCast` (a null victim returns),
    `CAI:370` `DoMeleeAttackIfReady`.
  - `SAI` = `AI/ScriptedAI.cpp:88-106` `EnterEvadeMode` (`RemoveAurasAtReset`, `DeleteThreatList`, `CombatStop`, home,
    `Reset()`), `SAI:108-112` `JustRespawned` (`Reset`, `ResetCreature`; the boss overrides it, item 11).
  - `Obj` = `Objects/Object.cpp:3206` `MonsterYell`, `Obj:3214` `MonsterTextEmote` (the text sent as it is, no server-side
    token replacement; a boss emote at the yell range). `Obj:1937` (fork/1181dev) `SendObjectMessageToSet` (the attack start)
    goes only to a player whose visible list already holds the sender: a unit summoned and attacking in one update is not.
  - `TS` = `Objects/TemporarySummon.cpp:50` `TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT` (the 5 s count only out of combat).
  - `Cr` = `Objects/Creature.cpp:2373` `ForcedDespawn`, `Cr:2767` `SaveRespawnTime`, `Cr:4182` `SetVirtualItem`; `Cr:2454`
    (fork/1181dev) a GM sees every creature, a dead one too, a living player only living ones. `Cr:2342` (fork/1181dev)
    `DespawnOrUnsummon`: a temporary summon goes by `TS:245` `UnSummon` (off the map at once), anything else by `ForcedDespawn`.
    `ForcedDespawn` on these adds kills them, and they come back: their summon type 4 is respawnable (`Object.h:130`), so
    `TS:234` sets their respawn delay to the 5 s lifetime, `Cr:2196` (JUST_DIED) sets the respawn time 5 s on, and `Cr:890`
    respawns them (i1-20261122-155018: a spirit dead at the evade, alive again 4.5 s later, gone at +7 s). `DespawnAdds` calls
    `DespawnOrUnsummon` since fix/rk-module-2, so the evade and the death remove them for good, as the rows do.
  - `SMh` = `ScriptMgr.h`: the commands (TALK 0, TEMP_SUMMON_CREATURE 10, CAST_SPELL 15, SET_EQUIPMENT 19 with fixed item ids
    only, ENTER_EVADE_MODE 33, START_SCRIPT_FOR_ALL 68, ADD_AURA 74, ADD_THREAT 75, THREAT_COPY 99 with flag 0x8 EACH,
    SET_RESPAWN_DELAY 100, SET_HEALTH_MARK 104, SET_OBJECT_DATA 114, SET_EVENT_TIMER 115), the target types (1 the victim,
    36 `TARGET_T_UNIT_PASSING_CONDITION`, 44 `TARGET_T_RANDOM_UNFRIENDLY` = `U:10148` with flag 0x8 not the victim), the
    `TempSummonType` enum (4 = `TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT`).
  - `SC:1770` (fork/1181dev) DESPAWN_CREATURE: `DespawnOrUnsummon`, the call the fixed `DespawnAdds` makes (the rows' generic
    script 5503492, started for every add by START_SCRIPT_FOR_ALL from the evade's script 5503472 and the death's 5503475).
  - `SC` = `Maps/ScriptCommands.cpp:4255-4290` SET_RESPAWN_DELAY: `datalong3` = a maximum, the delay `urand(datalong,
    datalong3)` rolled once; `datalong2 & 1` moves a dead source's pending respawn and saves it.
  - `Cnd` = `Conditions.h`: AREAID 4, RACE_CLASS 14, LINE_OF_SIGHT 37, HEALTH_PERCENT 41, HEALTH_BELOW_MARK 65 (more than
    Value1 % of max below the stored mark), OBJECT_DATA 71.
  - `EAI` = `AI/CreatureEventAI.h:39-127`: TIMER_IN_COMBAT 0, AGGRO 4, KILL 5, DEATH 6, EVADE 7, SPAWNED 11 (mode 0 creation
    and respawn, 1 creation, 2 respawn), REACHED_HOME 21, DAMAGE_TAKEN 37 (modes REACT 0, CLAMP 1, ABSORB 2; `STRICT` 0x400);
    `EFLAG_REPEATABLE` 0x01, `EFLAG_RANDOM_ACTION` 0x02, `EFLAG_CHECK_RESULT` 0x08, `EFLAG_PRECISE` 0x80, `EFLAG_EVADE_EACH`
    0x400.
- **Rows** (fork/1181dev, read as files):
  - `ctb` = `sql/base/tw_world_creature_template.sql` and `w0510` = `sql/database_updates/world/20260510092659_world.sql`
    (REPLACE at `w0510:2243`): `w0510:14075` 80936 'Dark Reaver of Karazhan', display 18227, level 63, health 1610432, mana
    18840, faction 73, rank 3, damage 3420-4236, gold 2057-2692, equipment 10440, `mechanic_immune_mask` 1073741823,
    `spell_list_id` 0, `ai_name` '', `script_name` 'boss_dark_reaver'. `w0510:14076` 80937 'Forlorn Spirit', level 60, health
    4950-8580, faction 233, `ai_name` '', no script (the default AI). `w0510:14166` 81266 'Lurking Shadow', level 60, health
    11383, faction 21, `ai_name` '', `script_name` 'lurking_shadow'. `w0510:2113`: **63113**, a second 'Dark Reaver of
    Karazhan' with `ai_name` 'EventAI', no script and no event rows, spawned nowhere (R2).
  - `w0511` = `20260511053220_world.sql`: 80936 `loot_id` -> **2000375** (`w0511:516426`), 63113 the same (`w0511:516319`);
    `creature_loot_template` 2000375 holds 52 rows. `20261102112406_world.sql:262`: 80937 `loot_id` 10482 -> 0.
  - `cre` = `sql/base/tw_world_creature.sql:61`: guid **2561449**, id 80936, map 0, (-11120.1, -2011.99, 47.0912), o 3.81191,
    `spawntimesecs` 205941/205941 (57 h 12 min), wander 0, `movement_type` 0, `spawn_flags` 0. No `creature_addon`,
    `game_event_creature`, `pool_creature` or `creature_linking` row names 2561449 or 80936.
  - `cmt` = `sql/base/tw_world_creature_movement_template.sql:46`: 89 points for 80936, inert (the spawn's movement 0, R3).
  - `clt` = `sql/base/tw_world_creature_loot_template.sql:50`: the base table 80936 (52 rows), read by no template (R3).
  - `ceq` = `sql/base/tw_world_creature_equip_template.sql:41`: 10440 = (2181, 0, 0).
  - `st` = `sql/base/tw_world_spell_template.sql` (no dated update touches these): 46224 Dark Rider's Steed (cast index 14,
    a mount aura and a speed aura), 20684 Cleave (weapon damage + 29, melee range), 26613 Unbalancing Strike (349 % weapon
    damage, defense -101, duration index 32), 16791 Furious Anger (three auras, duration index 3), 6264 Nimble Reflexes (parry
    +75 %, self, duration index 31), 6016 Pierce Armor (armor -50 %, duration index 18), 19263 Deterrence (dodge and parry
    +25 %, duration index 1), 22650 Ghost Visual (a permanent self aura), 23700 Twisting Nether (effect 94 self-resurrect,
    attribute 0x800000). The seconds of each index are open check 6.3.
  - `cae` / `cas` = `creature_ai_events` / `creature_ai_scripts` (base): no row for 80936, 80937, 81266 or 63113.
  - `bt` = `broadcast_text` (base and every update): none of the eleven module texts (R1 adds them).
- **Old cards:** trt `Claude outputs/karty/test/*.toml` and every `test-cases/**` card on fork/tc/cards-new-way (section 2).

## 1. Inventory

### 1.1 Units, spells, texts (map 0)

| Unit / object | Id | Where | Role |
|---|---|---|---|
| Dark Reaver of Karazhan | 80936, guid 2561449 | (-11120.1, -2011.99, 47.09), Deadwind Pass, at the Karazhan door (`cre`) | the boss, `script_name` 'boss_dark_reaver' |
| Forlorn Spirit | 80937 | summoned, 4 per wave | the adds, the default AI |
| Lurking Shadow | 81266 | summoned, 1 per wave from 25 s | the class-locked add, `script_name` 'lurking_shadow' |
| Dark Reaver of Karazhan (copy) | 63113 | nowhere | an orphan EventAI template (R2) |
| Dark Rider's Steed | 46224 | self, out of combat | the mount |
| Cleave | 20684 | the victim | melee, a cleave |
| Nimble Reflexes | 6264 | self | a parry aura |
| Unbalancing Strike | 26613 | the victim | every 10 % lost |
| Furious Anger + Deterrence | 16791, 19263 | self, triggered | below 15 %, once |
| Pierce Armor | 6016 | the victim, triggered | after a record hit of 300 or more |
| Ghost Visual, Twisting Nether | 22650, 23700 | each spirit, self | visuals |
| 11 texts | (no rows) | yells and emotes, `bdr:37-47`, `bdr:127`, `bdr:293`, `bdr:346` | the module's literals |

### 1.2 The way in

The boss stands at the Karazhan door, on open ground, with no path (`cre`: movement 0). `.go creature 2561449` lands a GM at
its spot. A level 60 is pulled from about 23 yd by a level 63 boss: the Setup stands One 35 yd off on the open side, GM on, and
One walks in GM off (5.1). What else is hostile near the door is open check 6.6. **The 23 Karazhan cards** (Lower and Upper
Karazhan Halls, section 2) hop by `.go xyz` to 2 yd from this spot to walk into the instance: a GM there sits on the boss.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); a "Script not found" line for `boss_dark_reaver` and `lurking_shadow` | the world log at start: a log read for the lab (6.7) | M | n/a | none |
| W2 | the AI class tells the worlds apart | the script's AI (`bdr:385-398`) | EventAI (R1, applied: `ai_name` 'EventAI', class CreatureEventAI) | Setup: `.npc aiinfo` on the boss, recorded; step Mode C++ wants the class boss_dark_reaverAI, step Mode rows wants CreatureEventAI and not the script's class; each is expect-failed on the other mode's worlds, so a world in the wrong mode fails a step it does not declare | M | D17 | rk-reaver |
| W3 | the module unloaded while running | the AI stays on the live boss until it is reloaded | the rows from the next load | none: `module unload` is a console command | U | D18 | none |
| W4 | two structs, two registered names: no dead code | `bdr:50`, `bdr:327`, `bdr:385-398` | n/a | none: reading | E | n/a | none |
| W5 | the knob `Enable` (default 1) | `ldr:15`, `conf` | n/a | none: W2 proves the world; the conf value is open check 6.5 | E | n/a | none |

### 1.4 The fight, "F"

Times are from the boss's first update with a victim (mark `a`, 5.1). A C++ timer `T` fires on the first update after `T` ms of
updates with a victim; R1 copies each with an `EFLAG_PRECISE` EventAI timer (`EAI`), counted on every update too.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| F1 | the aggro yell, one of two | `bdr:87-89`, `bdr:37-38` | none (R1: AGGRO, TALK random of 5503401 / 5503402) | Pull: the recorder holds `CHAT_MSG_MONSTER_YELL` "Mortals shall not defile these lands!" or "You desecrate the Master's lands with your filthy footsteps!" from the boss in a-1..a+2 (benilla, unverified) | M | D2 | rk-reaver |
| F2 | the steed removed at the pull | `bdr:91` | none (R1: AGGRO, REMOVE_AURA 46224) | Pull: `.list auras` on the boss at a+2 without "id: 46224 " | M | D3 | rk-reaver |
| F3 | Cleave 20684 on the victim at 10 s, then 10-16 s after each landed cast | `bdr:169-175`, `st` | none (R1: TIMER_IN_COMBAT 10000/10000/10000/16000, precise, `EFLAG_CHECK_RESULT`) | Fight: wire `spell 20684 by 80936` first in a+9..a+11.5; each later line 9..17.5 s after the one before; 5 to 7 lines in a+9..a+78 | M | D1 | rk-reaver |
| F4 | Nimble Reflexes 6264 (a self parry aura) at 26.5 s, then 26.5-30 s | `bdr:178-184`, `st` | none (R1: 26500/26500/26500/30000, precise, `EFLAG_CHECK_RESULT`) | Fight: wire `spell 6264 by 80936` in a+25.5..a+28 and a+52..a+58; `.list auras` on the boss at a+29 "id: 6264 " | M | D1 | rk-reaver |
| F5 | the summon yell every 20 s, one of two | `bdr:194-200`, `bdr:40-41` | none (R1: 20000 x 4, precise, TALK random of 5503403 / 5503404) | Fight: "Rise, spirits. Defend the Master's lands!" or "Spirits, rise, and drive back this rabble!" in a+19..a+21.5, a+39..a+41.5, a+59..a+61.5; exactly 3 in a..a+78 | M | D1 | rk-reaver |
| F6 | a wave of four Forlorn Spirits 80937 every 22 s, 5 yd N, S, E, W of the spot, despawn type 4 (5 s out of combat) | `bdr:203-261`, `bdr:35` | none (R1: the wave events, 4 x TEMP_SUMMON at the offsets) | Fight: wire `seen 80937` 4 new guids in a+21..a+23.5, again 4 in a+43..a+45.5 and 4 in a+65..a+67.5; none before a+21 | M | D1 | rk-reaver |
| F7 | the wave's spot: 50/50 the boss or the picked player | `bdr:212-225` | R1: `EFLAG_RANDOM_ACTION` over two wave scripts | none: alone, both spots are within melee of One; not told apart | U | D1 | none |
| F8 | each spirit gets Ghost Visual 22650 and self-casts Twisting Nether 23700, triggered | `bdr:239-240`, `st` | none (R1: the spirit's generic script, ADD_AURA 22650, CAST_SPELL 23700 triggered) | Fight: wire `spell 23700 by 80937` 4 lines in each F6 window; `.list auras` on a spirit (`TargetByName('Forlorn Spirit')`) at a+25 "id: 22650 " | M | D1 | rk-reaver |
| F9 | each spirit copies the boss's threat list at 0.01 a unit and attacks the picked player | `bdr:243-254`, `TM:208` | none (R1: THREAT_COPY 99 flag 0x8 from the summoner, ATTACK the picked player, ADD_THREAT 75 of 5 on him: the fixed C++, item 4) | Fight: four spirits in each F6 window (+0.5 s), each by its `target 80937 -> player` or its `attack start by 80937 on player` (one per caster): the attack start of a unit summoned and attacking in one update does not reach the player (`Obj:1937`) | M | D1, D11, D14 | rk-reaver |
| F10 | the 5.0 threat on the picked player is dead code (`getSourceUnit` is the boss) | `bdr:248`, `TM:208` | R1 copies the fix (5 on the picked player) | none: reading (item 4) | E | D11 | none |
| F11 | a Lurking Shadow 81266 at 25 s, then 2-10 s after each later wave (one per wave), at the picked player's spot, facing 0, despawn type 4 (5 s) | `bdr:264-288` | none (R1: a 25 s event re-armed by SET_EVENT_TIMER 2000-10000 from each wave script from the second on) | Fight: wire `seen 81266` one new guid in a+24..a+26.5, one in a+45..a+55.5, one in a+67..a+77.5; none in a..a+24 | M | D1 | rk-reaver |
| F12 | the shadow's emote "A $c shadow appears next to $N..." at its first player | `bdr:341-346`, `Obj:3214` | none (R1: 81266 AGGRO, TALK 5503411, the same literal) | Fight: the recorder holds a `CHAT_MSG_MONSTER_EMOTE` from Lurking Shadow containing "shadow appears next to" in each F11 window (+1 s; the tokens as the client shows them, 7.8) | M | D1 | rk-reaver |
| F13 | the shadow attacks the picked player with 10000 threat | `bdr:280-282` | none (R1: the shadow's generic script, ADD_THREAT 10000, ATTACK) | Fight: wire `target 81266 -> player` or `attack start by 81266 on player` in each F11 window (+0.5 s) (`Obj:1937`, as F9) | M | D1 | rk-reaver |
| F14 | the shadow takes damage only from its first player's class (before that from any player; never from a non-player) | `bdr:361-366` | R1: 81266 DAMAGE_TAKEN 100 ABSORB, one row per class under OBJECT_DATA 0 = that class and NOT RACE_CLASS, one for a non-player invoker | none: needs a second class on the shadow (DECISIONS 2) | U | D16 | none |
| F15 | the shadow wears its first player's main- and off-hand weapons | `bdr:347-351`, `Cr:4182` | R1: none: SET_EQUIPMENT takes fixed item ids (core request 2) | none: an NPC's virtual items have no Lua read | U | D8 | none |
| F16 | the shadow's class from the first unit it hits, when no aggro set it | `bdr:368-372` | R1: none (the AGGRO row always runs first: the boss's `AttackStart` starts the fight) | none: reading | E | equal | none |
| F17 | the shadow has no target selection and no evade: it keeps its first victim's fight until the 5 s out-of-combat despawn | `bdr:374-377` | R1: the EventAI selects and evades as any creature (the fixed C++, item 2) | none: needs the victim to leave (not played) | U | D12 | none |
| F18 | the "random non-tank player within 25 yd" pick: 5 random unfriendly units in 35 yd, the tank when none is a player | `bdr:304-319`, `U:10148` | R1: target type 36, a player within 35 yd in line of sight, not the victim, else the victim (the fixed C++, item 5) | none: alone, both give One (DECISIONS 2) | U | D10 | none |
| F19 | Unbalancing Strike 26613 on the victim after each 10 % lost (the new mark truncated) | `bdr:187-191`, `st` | none (R1: a precise one-update timer under HEALTH_BELOW_MARK 10, CAST 26613 with `EFLAG_CHECK_RESULT`, then SET_HEALTH_MARK; the mark set at AGGRO) | HP pushes, the exact step (rk-rows-2: condition 65 value2 1): from a whole re-pull, wire `spell 26613 by 80936` none in x0..x1 (the boss at 1449389, 90.0000076 %), exactly one in x1..x1+2.5 (`.damage 1`, 1449388); then none in h0..h0+2.5 (to 82 %), one in h1..h1+2.5 (to 78 %) and one after each 12 % push h2..h6 (to 66 ... 18 %), none at h7 (to 14 %) | M | D4, D13 | rk-reaver |
| F20 | below 15 %: the emote "$n becomes angered!" (a boss emote), Furious Anger 16791 and Deterrence 19263, triggered, once per fight | `bdr:291-298`, `st` | none (R1: DAMAGE_TAKEN 15 with `STRICT`, mode REACT, once: TALK 5503410, CAST 16791, CAST 19263) | HP pushes: after h8 (to 14 %): `CHAT_MSG_RAID_BOSS_EMOTE` containing "becomes angered" in h8..h8+2.5; wire `spell 16791 by 80936` and `spell 19263 by 80936`; `.list auras` on the boss at h8+2 "id: 16791 " and "id: 19263 "; none of them in h0..h7+2.5 | M | D4 | rk-reaver |
| F21 | Pierce Armor 6016 after a hit of 300 or more that is at least the record hit, at most every 10 s | `bdr:146-157` | rk-rows-2: 5503488 DAMAGE_TAKEN, minimum 300, record mode, a 10 s gate (core batch 8; core request 1 met) | HP pushes, One's swing off, plain `.damage` only: exactly one wire `spell 6016 by 80936` in x0..x0+2.5 (the push to 1449389, 128836-161043, 11 s or more after the last swing); none in x1..x1+2.5 (1 point, under 300) and h0..h0+2.5 (128835, under the record), both 11 s or more after the Pierce; exactly one in h2..h2+2.5 (193252, a new record); the later pushes recorded | M | D7 | rk-reaver |
| F22 | the anti-leash: outside zone 41 a leash yell and an evade | `bdr:161-166` | R1: a precise timer under NOT AREAID 41: TALK random 5503407 / 5503408, ENTER_EVADE_MODE (the fixed C++, item 3) | none: the zone border is a long chase, not played (DECISIONS 6) | U | D9 | none |
| F23 | a player kill: "Join those below..." one time in two | `bdr:121-128` | R1: KILL, `event_chance` 50, TALK 5503409 | none: One is in god mode | U | D2 | none |
| F24 | the boss's melee | `bdr:300` | the default AI melee | Pull: wire `attack start by 80936 on player` (mark a); melee itself is not on the wire | E | equal | none |
| F25 | the spirit's own melee (no script, `ai_name` '') | not the module's | the same default AI on both | none: data | E | equal | none |

### 1.5 The death and the life, "K", "B"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| K1 | the death yell, one of two | `bdr:132`, `bdr:43-44` | none (R1: DEATH, TALK random 5503405 / 5503406) | Kill: "Master, I am sorry... I have failed..." or "The Master... is not... well..." in d..d+2; exactly one "dies" line for the boss in d..d+3 | M | D2 | rk-reaver |
| K2 | the respawn: a random 48-64 h (172800-230400 s), saved | `bdr:134-137`, `Cr:2767` | the spawn's 205941 s (57 h 12 min) (R1: SET_RESPAWN_DELAY 172800, `datalong3` 230400, `datalong2` 1, `SC`) | Kill: `.npc info` on the corpse at d+3: the respawn delay between 48 and 64 h (green on both today: 205941 s is inside) | M | D6 | rk-reaver |
| K3 | every spirit and shadow within 200 yd despawned at the death | `bdr:139`, `bdr:94-102`, `Cr:2342` | none (R1: DEATH, START_SCRIPT_FOR_ALL 68 on 80937 and 81266 within 200 yd -> the despawn script) | Kill: wire `gone` for every 80937 / 81266 guid still seen, in d..d+4 (a player's client is told at his next view update, about 2 s after the despawn; an add left alive keeps fighting) | M | D5 | rk-reaver |
| B1 | the evade despawns every spirit and shadow within 200 yd | `bdr:104-108`, `SAI:88-106` | none (R1: EVADE with `EFLAG_EVADE_EACH`, the same START_SCRIPT_FOR_ALL) | Evade: One hops to the stand and is a player at e+2 (a GM sees a despawned unit, `Cr:2454`); wire `gone` for every 80937 / 81266 guid in e..e+4.5, before any add's own 5 s out-of-combat despawn (`TS`) | M | D5 | rk-reaver |
| B2 | the evade remounts at once (46224 triggered, after the auras are cleared) and again at home (not triggered) | `bdr:106`, `bdr:74`, `bdr:115-119` | none (R1: EVADE, CAST 46224 triggered; REACHED_HOME, CAST 46224) | Evade: `.list auras` on the boss at e+3 "id: 46224 " | M | D3 | rk-reaver |
| B3 | the evade re-arms every timer, the strike mark and the anger state: the next pull yells and dismounts again | `bdr:69-85`, `bdr:87-92` | R1: the EventAI reset re-arms the timers; AGGRO sets the mark again | Re-pull: the F1 yell in p-1..p+2 and `.list auras` on the boss at p+2 without "id: 46224 " | M | D2, D3 | rk-reaver |
| B4 | a respawn mounts (46224 triggered) | `bdr:110-113`, `bdr:74` | none (R1: SPAWNED mode 0, CAST 46224 triggered) | Restore: `.list auras` on the boss 3 s after `.respawn` "id: 46224 " | M | D3 | rk-reaver |
| B5 | the creation: the constructor's `Reset` casts the steed and searches the grid before the boss is on the map | `bdr:52-55` | R1: SPAWNED mode 0 mounts at creation | none: a world start; the Setup records the boss's auras (7.5) | U | D15 | none |
| B6 | every summon despawns 5 s after its fight ends | `bdr:234-235`, `bdr:276-277`, `TS` | R1: the same despawn type 4, 5000 | none: reading; the evade and the death despawn them first | E | equal | none |
| B7 | the timers count only while the boss has a victim | `bdr:158` | R1: TIMER_IN_COMBAT | none: reading | E | equal | none |

### 1.6 The spawn, the data and the event, "S", "G"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| S1 | the spawn 2561449, no path | not the module's | `cre` | Setup premises: alive, `.npc info` "Entry: 80936" | E | D19 | none |
| S2 | the templates 80936, 80937, 81266 | not the module's | `ctb`, `w0510` | none: data (open check 6.1) | E | D19 | none |
| S3 | the loot 2000375 (80936), none on 80937 | not the module's | `w0511`, `20261102112406_world.sql:262` | none: `.die` clears the loot recipient | E | D19 | none |
| S4 | the copy 63113 | not the module's | `w0510:2113`, spawned nowhere | none: reading (R2) | E | D19 | none |
| S5 | the orphan base loot 80936 and the inert 89-point path | not the module's | `clt`, `cmt` | none: reading (R3) | E | D19 | none |
| S6 | the equipment 10440 (main hand 2181) | not the module's | `ceq` | none: data | E | D19 | none |
| S7 | faction 73 on the boss, 233 on the spirits, 21 on the shadow | not the module's | `w0510` | Setup premise: `UnitCanAttack('player', 'target')` on the boss (7.9) | E | D19 | none |
| G1 | no `game_event` hangs on the boss: no event, pool, addon or linking row, no `GameEventScript` | none | `game_event*`, `pool_creature`, `creature_addon` (none for 2561449 / 80936) | none: reading | E | equal | none |

**The event in the lab:** nothing starts or stops this "event": it is a spawned world boss with no `game_event` tie, so no card
starts or stops one, and no time window switches it during a run. The card's premise is "alive and not in combat" (a dead boss is
respawned by `.respawn` in the Setup, FALLBACK). What the card leaves running: a killed boss would stay dead 48-64 h; the Restore
respawns it (`.respawn` on the corpse), and the death has already despawned every add (K3); the respawn delay set by the kill
holds for the next death too, as after any player kill.

### 1.7 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the fight: cleave, reflexes, the summon yell, the spirit waves, the shadows | all of them | a plain melee boss | **rows wrong** (R1) | F3-F9, F11-F13 |
| D2 | the yells (aggro, death, kill, leash) | 2 + 2 + 1 + 2 texts | none | **rows wrong** (R1) | F1, K1, B3; F22, F23 (U) |
| D3 | the steed: off at the pull, on at the evade, at home and at a respawn | 46224 | never mounted | **rows wrong** (R1) | F2, B2, B3, B4 |
| D4 | the strike every 10 % and the anger below 15 % | 26613; 16791, 19263, the emote | none | **rows wrong** (R1) | F19, F20 |
| D5 | the adds despawned at the evade and the death | `DespawnAdds` | (no adds today) | **rows wrong** (R1) | B1, K3 |
| D6 | the respawn | `urand` 48-64 h, saved | the spawn's fixed 205941 s | **rows wrong** (R1; `SC`: SET_RESPAWN_DELAY with `datalong3` gives the same `urand`); K2's window holds both today | K2 |
| D7 | Pierce Armor | the record hit read uninitialised (item 1): undefined | none; after the fix, rows cannot keep a hit amount | **module wrong** (item 1, fixed); the exact **core request 1** ("EVENT_T_DAMAGE_TAKEN: a minimum hit amount in a parameter, and a record mode") landed in core batch 8 and rk-rows-2 (20261119090000) uses it: **rows equal** but the gate's wall-clock whole seconds (the C++ 9-10 s, the rows 10 s; never on the card's path) | F21 |
| D8 | the shadow's weapons | its first player's main and off hand | R1: the template's own (none) | **open**: the exact **core request 2**: "SET_EQUIPMENT copies the main, off and ranged hand of the step's target player (a flag in `datalong`)" | F15 (U) |
| D9 | the anti-leash's evade update | no `return`: the rest of the update runs on an evading boss (item 3) | R1: TALK and ENTER_EVADE, nothing after | **module wrong** (item 3) | F22 (U) |
| D10 | the random pick | 5 random unfriendly units (a creature counts), else the tank (item 5) | R1: type 36, a player when one is in 35 yd | **module wrong** (item 5) | F18 (U) |
| D11 | the picked player's 5.0 spirit threat | dead code: every unit 0.01 (item 4) | R1: zero from the copy, 5 on the picked player | **module wrong** (item 4) | F9, F10 |
| D12 | the shadow's AI | no target selection, no evade (item 2) | R1: the EventAI selects and evades | **module wrong** (item 2) | F17 (U) |
| D13 | the strike mark | an integer, truncated, `>= 10` | the health itself, "more than 10 %" | the first step **rows equal** since rk-rows-2 (condition 65 value2 1: at least 10 % of max, in integers, the C++ float test to the point); after a strike **accepted** (item 6): the C++ truncated mark, the rows the health, the same within 1 % of max; the card judges the first step exactly (1449389 / 1449388) and keeps the later pushes 1 to 2 % off the edge | F19 |
| D14 | the copied spirit threat | 0.01 a unit | 0 a unit (THREAT_COPY 0x8 EACH) | **accepted**: both leave the picked player on top; no card or player tells 0.01 from 0 | F9 |
| D15 | the steed at the world start | the constructor's cast before the boss is on the map: lands or not (item 11) | R1: SPAWNED mode 0 mounts at creation | **open**: the first run records it (7.5); if the C++ boss starts unmounted, R1 uses SPAWNED mode 2 | B5 (U) |
| D16 | the shadow's class lock | the C++ hook | R1's per-class ABSORB rows | **rows equal** (after R1) | F14 (U) |
| D17 | the rows on a C++ world | the scripts' AIs | R1's EventAI rows inert (1.8) | **rows equal** by design | W2, 1.8 |
| D18 | the module unloaded at run time | the live AI until a reload | the rows from the next load | **rows equal** by design | W3 (U) |
| D19 | the spawn, the templates, the loot, the equipment, the factions | not the module's | the same rows | **rows equal** | S1-S7 |

### 1.8 Under the loaded module (what the rows do on a C++ world)

| Rows (R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` 'EventAI' on 80936 and 81266 | no | the registered script wins in the AI selector; `ai_name` is read only without one |
| R1's `creature_ai_events` and `creature_ai_scripts` | no | read only by the EventAI, which neither unit gets |
| R1's `generic_scripts` (the spirit's, the shadow's, the despawn) | no | started only by R1's EventAI steps |
| R1's `conditions` and `broadcast_text` | no | read only by R1's scripts |

Verdict: nothing doubles; R1 needs no "the C++ runs" gate. Unloading the module (or `Enable = 0`) hands both units to R1's
EventAI at their next load. 80937 keeps `ai_name` '' on both (its setup comes from the boss's summon step).

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (the flat cards) and every `test-cases/**` card on fork/tc/cards-new-way for
Reaver, Dark Reaver, Forlorn Spirit, Lurking Shadow, boss_dark_reaver, lurking_shadow, the ids 80936, 80937, 81266, 63113,
2561449, 46224, 20684, 26613, 16791, 6264, 6016, 19263, 22650, 23700, and every `.go xyz` on map 0 within 80 yd of the spawn.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| `a30p6z`, `a30p6zc`, `a30p6zg`, `a30p6zgc`, `b295p3-military`, `b295pc3-military` (flat, and their `test-cases` copies; ar10b and ar10b-d6 are removed) | Naxxramas, the Military Quarter | keep (overlap note) | they share 26613 Unbalancing Strike; nothing of this module |
| the Stratholme cards citing 16791 (`st-barthilas` and 19 others) | Stratholme | keep (overlap note) | they share 16791 Furious Anger; nothing of this module |
| `dim-kromcrush-reavers`, `ei-windreaver` and the other "reaver" name hits | other units | keep (not this module) | a name hit only |
| 23 Karazhan cards (`test-cases/Lower-Karazhan-Halls` a14, a14c, a14i3, a14ra, a14rb; `test-cases/Upper-Karazhan-Halls` a17, a17b, a17h1, a17h1c, a17h3, a17h3c, a17h4, a17h4c, a17h5, a17h5c, a17h6, a17h6c, a17h7, a17h7c, a17p, a17pc, ar22, b206) and their 23 flat copies | the Karazhan instances | keep ("not with" rk-reaver, 5) | their hop to the door lands 2 yd from the boss; nothing of this module |

No card names 80936, 80937, 81266, 63113 or 2561449. Nothing to rewrite or retire.

## 3. Gap classes (every E and U line)

- **E** (16): W4 (reading), W5 (the conf, 6.5), F10, F16 (reading), F24, F25 (melee), B6, B7 (reading), S1-S7 (data), G1 (the
  event machinery, reading).
- **U** (10):
  - W3: `module unload` is a console command.
  - F7: the wave's two spots are both in melee of One alone.
  - F14: the class lock needs a second class on the shadow (DECISIONS 2).
  - F15: an NPC's virtual items have no Lua read.
  - F17: the shadow's stuck fight needs its victim to leave.
  - F18: the non-tank pick needs a second player (DECISIONS 2).
  - F22: the anti-leash needs a chase out of zone 41 (DECISIONS 6).
  - F23: a player kill: One is in god mode.
  - B5: the world start is not a card's.
- **M without a card** (1): W1, a log read for the lab (6.7).

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Paladin, Alliance (4.1). Alone, One is
  the whole threat list: the tank, the picked player of every wave and shadow, and the shadow's class.
- **Survival:** `.god on` in the Setup (every hit stops at 1 hp) and `.modify hp 500000` (health and max, memory ".modify hp
  sets max") before the pull, at a+40 and before the re-pull: up to 12 spirits and 3 shadows join the boss.
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.modify hp`, `.go creature`, `.go xyz`, `.npc info`,
  `.npc aiinfo`, `.list auras`, `.gps`, `.damage` (the HP pushes on the boss, one unit at a time), `.die` (the kill, FALLBACK:
  1610432 hp), `.respawn`, `.unaura`. The walk in, the pull, the fight and the re-pull are a player's, GM off. The evade is
  `.gm on` (the boss loses its only target).

### 4.1 Character and faction

| Unit | Role | Faction | For One (Alliance) | For a Horde lead |
|---|---|---|---|---|
| Dark Reaver of Karazhan 80936 | the boss | 73 | hostile (premise, 7.9) | hostile (premise, 7.9) |
| Forlorn Spirit 80937 | the adds | 233 | attacks (sent by the boss) | attacks |
| Lurking Shadow 81266 | the class-locked add | 21 | hostile | hostile |

Lead faction: **One** (Alliance). Deadwind Pass is contested ground and the boss attacks either faction: neutral content, so One by
default; no faction branch exists in the module, so no Horde card.

## 5. Card plan (1 card)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| rk-reaver | `Reaver` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; Evade; Re-pull; HP pushes; Kill; Respawn; Restore | W2, F1-F6, F8, F9, F11-F13, F19-F21, K1-K3, B1-B4 | about 5.5 min |

One card for both modes: no `-cpp` twin. The world proof is W2 (`.npc aiinfo`), judged by the steps Mode C++ and Mode rows.
Every other clause expects the C++ value, and R1 (`rk-rows`, update 20261119050000) with rk-rows-2 (update 20261119090000,
on core batch 8's forms), both applied on every rows world, meet each of them, so no step carries a rows bridge (`depends`
names both updates). KNOWN FAILS (`expect_fail`): Mode rows on the C++ worlds i1 / i2 / w2 / local, Mode C++ on the rows worlds
i3 / w1; nothing else. rk-rows-2 closed the four core requests: RK-C1 (Pierce Armor, D7) is F21 and RK-C4 (the strike at the
exact 10 % step, D13) is F19's first step, both judged in the HP pushes; RK-C2 (the shadow's weapons, D8) is F15, not read;
RK-C3 (the shadow's class from its own hit) is F16, not played. What rk-rows-2 leaves (the Pierce gate's wall-clock seconds, a
shadow's class from a hit of 0, the truncated mark after a strike) is never on the played path. No check reads a module defect
of 8.2.

Expected:
- C++: green but Mode rows (expected red).
- Rows: green but Mode C++ (expected red).
- A world in the wrong mode: both mode steps red, one of them undeclared (exit 1).

**Split across worlds:** yes. The card is one file run on a C++ world and on a rows world; the runs share nothing. **Within one
world:** the boss is unique: "not with" any card that hops to the Karazhan door (the 23 Karazhan cards of section 2: their GM
lands in the fight, and a GM-off step there would join it). No global state: **no "alone on its world"**. **No cut into
sub-cards** (memory "Split cards for the lab"): a cut at the evade is possible (rk-reaver-fight: Setup, Pull, Fight, Evade;
rk-reaver-life: Setup, Pull, HP pushes, Kill, Restore), but it doubles the walk and the pull for a 4 min card; the default is one
card (DECISIONS 1).

### 5.1 Card spec

Build it with a generator `test-cases/Dark-Reaver/rk_cards.py` that copies, as they stand, the `.list auras` reads
`self_auras` / `ult_has` / `ult_not` of `test-cases/Stratholme/st_cards.py`, the chat recorder of
`test-cases/Arathi-Highlands/ah_cards.py` (with `CHAT_MSG_RAID_BOSS_EMOTE` and `CHAT_MSG_MONSTER_EMOTE` in its event list), the
`gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait) and the
wire reads (`attack start by`, `seen`, `gone`, `spell ... by`) of the newer dungeon generators; the Kazzak card's evade and
re-pull steps (`test-cases/Lord-Kazzak/SHEET.md` 5.1) for the Evade and the Re-pull.

The card's `[card]`:
- `dungeon = "Dark-Reaver"`, `family = "rk"`, `suites = ["Dark-Reaver"]`, `covers = ["modules/mod-wboss-dark-reaver/"]`;
- `depends` = `core:modules/mod-wboss-dark-reaver/`, R1's dated update `core:sql/database_updates/world/20261119050000_world.sql`
  and `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (the mode
  steps only), the "not with" list (the 23 Karazhan cards) and the line `Lead faction: One (Alliance): Deadwind Pass is contested,
  the boss is hostile to both factions`;
- `trash` = what open check 6.6 finds near the door; until then "none known" with the Pull's forbid on any other attacker.

Quotes cite the row ids. English text. No task ids in code comments.

Rules the card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature 2561449`, wait 8 s; the boss targeted
  by name (a frame late, then re-read); premises by `.npc info`; `ClearTarget()`; `.gm off`, then **2 s before any `seen` /
  `gone` check**.
- **No `.event start`**: nothing hangs on a game event (G1).
- **Kills one unit at a time**: the HP pushes are `.damage` on the boss alone; the kill is `.die` on the boss; no `.aoedamage`.
- **benilla is the client**: every yell, emote, the "dies" line and the `.npc info` respawn line as the client shows them are
  assumptions until a first run records them; every quote of a text says "benilla, unverified" until then (7.1).
- **No eyes clause**: every check is a wire, chat, aura or `.npc info` read.
- **A chat forbid needs a chat line in its window**: every step with a forbid ends with a `gps_probe` before its last mark.
  Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce**: the yells, the spells and the adds never come on a rows world today;
  every window is a clock window from its mark. The only `wait_for`s are the Pull's and the Re-pull's `attack start by 80936 on
  player`, which both modes produce.
- **Timer windows:** each C++ time `T` (from `bdr`) is judged in `a+T-1 .. a+T+1.5`; the random gaps (Cleave 10-16 s, Reflexes
  26.5-30 s, the shadow 2-10 s after its wave) one second wider each side.
- **Every window hangs on a mark set by the act and ends inside its step.**
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors redden `forbid_err`).

The card (played by One, 4.1):
- **rk-reaver** (guid 2561449). Lead faction: One (Alliance), because Deadwind Pass is contested and the boss is hostile to both.
  - Setup: `.gm on`, `.god on`; `.go creature 2561449`, wait 8 s; `TargetByName('Dark Reaver of Karazhan')`: if dead, `.respawn`
    and wait 3 s (FALLBACK); premises: alive, not in combat, `.npc info` "Entry: 80936", `UnitCanAttack('player', 'target')`;
    `.npc aiinfo` recorded (W2, judged by the next two steps); `.list auras` on the boss recorded (B5, D15: the steed at
    the world start, not judged); `.list auras` on One without 26613, 6016 (`.unaura` each first, FALLBACK); `.modify hp 500000`
    on One (`TargetUnit('player')` first); the chat recorder armed; a `gps_probe` (s0) for the boss's spot; `.go xyz` 35 yd
    from s0 on the open side (Lua-built from s0, away from the Karazhan door; the side a lab point, 7.6); `ClearTarget()`;
    `.gm off`; wait 2 s. `forbid_err` from Setup.
  - Mode C++ (W2): the Setup's `.npc aiinfo` reply holds boss_dark_reaverAI (`expect_fail` i3 / w1: a rows world).
  - Mode rows (W2): the same reply holds CreatureEventAI and not boss_dark_reaverAI (`expect_fail` i1 / i2 / w2 / local: a C++
    world).
  - Pull (F1, F2, F24, mark `a`): One walks toward the boss (`trt walk` to s0) until `wait_for` wire `attack start by 80936 on
    player` (15 s); its time is mark `a`; `TargetByName('Dark Reaver of Karazhan')`, `AttackTarget()`. F1: the aggro yell in
    a-1..a+2. F2: `.list auras` on the boss at a+2 without "id: 46224 " (both modes dismount it). A forbid wire `attack start by` any entry but 80936, 80937, 81266 on player in
    a..a+78, ending on a `gps_probe` (trash, 6.6).
  - Fight (F3-F6, F8, F9, F11-F13), a..a+78:
    - F3: `spell 20684 by 80936` first in a+9..a+11.5, each later line 9..17.5 s after the one before, 5 to 7 lines.
    - F4: `spell 6264 by 80936` in a+25.5..a+28 and a+52..a+58; `.list auras` on the boss at a+29 "id: 6264 ".
    - F5: the summon yell in a+19..a+21.5, a+39..a+41.5, a+59..a+61.5; exactly 3 in a..a+78.
    - F6, F8, F9: in a+21..a+23.5, a+43..a+45.5 and a+65..a+67.5 each: `seen 80937` 4 new guids, `spell 23700 by 80937` 4
      lines, four spirits with `target 80937 -> player` or `attack start by 80937 on player` (one per caster, window +0.5 s;
      the attack start alone misses most spirits, `Obj:1937`); no `seen 80937` in a..a+21. `.list auras` on a spirit
      at a+25 (`TargetByName('Forlorn Spirit')`) "id: 22650 ".
    - F11, F12, F13: `seen 81266` one new guid in a+24..a+26.5, one in a+45..a+55.5, one in a+67..a+77.5, none in a..a+24; in
      each the emote containing "shadow appears next to" (window +1 s) and `target 81266 -> player` or `attack start by 81266
      on player` (+0.5 s).
    - At a+40: `TargetUnit('player')`, `.modify hp 500000`, `TargetByName('Dark Reaver of Karazhan')`, `AttackTarget()`.
    - Every `.list auras` read sits 1 s or more off every judged window edge; after a read the boss is targeted and attacked
      again.
  - Evade (B1, B2, mark `e`): at a+78 `.gm on` (mark `e`); at e+1 `.go xyz` to the stand; at e+2 `.gm off` (a GM sees a
    despawned unit, `Cr:2454`; `.gm off` refreshes One's view at once); at e+4 `.gm on` again until the Re-pull. B1: wire
    `gone` for every 80937 / 81266 guid seen in the Fight, in e..e+4.5, before any add's own 5 s out-of-combat despawn
    (unsummoned, `Cr:2342`, never respawned). B2: `TargetByName('Dark Reaver of Karazhan')`, `.list auras` on the boss at
    about e+5 "id: 46224 ". Wait until the boss is home (its `.gps` within 3 yd of s0, at most 30 s).
  - Re-pull (B3, mark `p`): `TargetUnit('player')`, `.modify hp 500000`; `.go xyz` 35 yd off again; `.gm off`; wait 2 s; the
    walk in until `wait_for` `attack start by 80936 on player` (15 s), mark `p`; `AttackTarget()`. B3: the aggro yell in
    p-1..p+2 and `.list auras` on the boss at p+2 without "id: 46224 ".
  - Re-pull premise: before `.gm off`, `.npc info` on the boss reads `(max): 1610432. (current): 1610432.` (whole: both modes
    take the strike's first mark at the maximum, the C++ 100 % from `SetDefaults`, the rows the health at the pull).
  - HP pushes (F19, F20, F21; One in melee with his swing off for the whole step, so the pushes are the boss's only damage; the
    boss selected, plain `.damage` on it alone; the amounts from its max 1610432):
    - sw: the swing off (premise), its clock; wait 11 s (any swing's Pierce gate gone on both modes); `.npc info` for the exact
      health.
    - x0: `.damage <health - 1449389>` (128836-161043, premise) to 1449389 (90.0000076 %): F19 no strike in x0..x1; F21 exactly
      one `spell 6016 by 80936` in x0..x0+2.5.
    - x1 (x0+11.5): `.damage 1` to 1449388 (89.9999466 %): F19 exactly one strike in x1..x1+2.5; F21 no 6016 (under 300).
    - h0: 8 % (128835, to 82 %): no strike (8 lost, 7 by the C++ mark 89); F21 no 6016 (under the record, the gate open).
    - h1: 4 % (64418, to 78 %): one strike. h2..h6: 12 % each (193252, to 66, 54, 42, 30, 18 %): one strike each; F21 exactly
      one 6016 in h2..h2+2.5 (a new record, about x0+20.5); the 6016 of h3..h6 recorded (3 to 12 s after it: the C++ gate's
      whole seconds).
    - h7: 4 % (64418, to 14 %): F20: the boss emote containing "becomes angered" in h7..h7+2.5, `spell 16791 by 80936` and
      `spell 19263 by 80936` in h7..h7+2.5, `.list auras` on the boss at h7+2 "id: 16791 " and "id: 19263 "; no strike in
      h7..h7+2.5; none of the F20 lines in x0..h7.
  - Kill (K1-K3, mark `d`): at h7+4, `TargetUnit('player')`, `.modify hp 500000`; `TargetByName('Dark Reaver of Karazhan')`;
    `.die` (mark `d`; FALLBACK: 1610432 hp). K1: the death yell in d..d+2; exactly one "dies" line
    for the boss in d..d+3. K3: wire `gone` for every 80937 / 81266 guid still seen, in d..d+4. K2:
    `.npc info` on the corpse at d+3: the respawn delay between 48 and 64 h (the format a lab point, 7.3).
  - Restore (B4): `.gm on`; `TargetByName('Dark Reaver of Karazhan')`, `.respawn`, wait 3 s; premise alive; B4: `.list auras` on
    the boss "id: 46224 "; any 80937 / 81266 left in reach: `TargetByName`, `.die`, one at a time
    (a Lua loop, at most 16); `.unaura` 26613, 6016 on One; `.modify hp` back to One's own max (read in the Setup); `.god off`.
    Nothing else to undo (no event, no item, no quest).

## 6. Open checks (the lab, read-only)

Seven points (six SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2 and 5 decide whether a world can run the card.

1. The templates and the equipment as each world has them (1.1, 4.1, S2, S6):
   ```sql
   SELECT `entry`, `name`, `level_min`, `rank`, `health_min`, `health_max`, `faction`, `loot_id`, `equipment_id`, `spell_list_id`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (80936, 80937, 81266, 63113);
   SELECT * FROM `creature_equip_template` WHERE `entry` = 10440;
   ```
   Expected: as `w0510` / `w0511`: 80936 faction 73, loot 2000375, equipment 10440, `ai_name` '', 'boss_dark_reaver'; 80937 loot
   0, no script; 81266 'lurking_shadow'; 63113 'EventAI'; 10440 = 2181, 0, 0.
2. The spawn, its respawn state and any event tie (S1, G1, the Setup):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `movement_type`, `spawn_flags` FROM `creature` WHERE `id` IN (80936, 80937, 81266, 63113);
   SELECT * FROM `game_event_creature` WHERE `guid` = 2561449;
   SELECT * FROM `pool_creature` WHERE `guid` = 2561449;
   SELECT * FROM `creature_addon` WHERE `guid` = 2561449;
   SELECT * FROM `creature_respawn` WHERE `guid` = 2561449;   -- the DB that holds it
   ```
   Expected: one spawn 2561449 at (-11120.1, -2011.99, 47.09), 205941 / 205941, movement 0, `spawn_flags` 0; no event, pool or
   addon row; no pending respawn (the boss alive) on a world that runs the card.
3. The spells' indexes (1.1, `st`):
   ```sql
   SELECT `entry`, `name`, `castingTimeIndex`, `durationIndex`, `rangeIndex`, `effect1`, `effectApplyAuraName1`, `effectBasePoints1` FROM `spell_template` WHERE `entry` IN (46224, 20684, 26613, 16791, 6264, 6016, 19263, 22650, 23700);
   ```
   Expected: as `st`; the seconds of each duration index and the cast time of index 14 to be confirmed from the DBC tables.
4. The EventAI, the texts and R1's block (R1):
   ```sql
   SELECT `id`, `creature_id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` IN (80936, 80937, 81266, 63113) OR `id` BETWEEN 5503401 AND 5503499;
   SELECT `id` FROM `creature_ai_scripts` WHERE `id` BETWEEN 5503401 AND 5503499;
   SELECT `condition_entry` FROM `conditions` WHERE `condition_entry` BETWEEN 5503401 AND 5503499;
   SELECT `entry` FROM `broadcast_text` WHERE `entry` BETWEEN 5503401 AND 5503499 OR `male_text` LIKE '%Master''s lands%' OR `male_text` LIKE '%shadow appears next to%' OR `male_text` LIKE '%Join those below%';
   SELECT `id` FROM `generic_scripts` WHERE `id` BETWEEN 5503401 AND 5503499;
   ```
   Expected today: no row in any; no existing text to reuse.
5. The configuration of each world (W1, W5): `mod-wboss-dark-reaver.Enable` in its module conf (1 on i1 / i2 / w2; the module
   not installed or 0 on i3 / w1). A read of the files, no change.
6. What else is hostile near the door (1.2, the Pull's forbid):
   ```sql
   SELECT c.`guid`, c.`id`, t.`name`, t.`level_min`, t.`faction`, c.`position_x`, c.`position_y`, c.`position_z` FROM `creature` c JOIN `creature_template` t ON t.`entry` = c.`id` WHERE c.`map` = 0 AND c.`position_x` BETWEEN -11220 AND -11020 AND c.`position_y` BETWEEN -2110 AND -1910;
   ```
   Expected: a list; the Setup's 35 yd spot is picked on the side with no hostile spawn within 30 yd (7.6).
7. The startup line per world (W1): the world log after start, `[mod-wboss-dark-reaver]` "registered" on i1 / i2 / w2; on i3 /
   w1 no such line, and "Script not found ... boss_dark_reaver" / "lurking_shadow" or none.

## 7. Notes for the first runs, lab questions

1. benilla texts: the eight yells, the two emotes, "Dark Reaver of Karazhan dies." and the `.npc info` lines are recorded on the
   first C++ run; the card's quotes follow the record.
2. Triggered spells send no spell start: 23700, 16791, 19263 and 6016 are triggered, so their wire `spell X by` lines must come
   from the spell go; if the wire tag reads only the start, those checks read the server trace `spell_go` instead and the
   `.list auras` reads carry F8 and F20 alone.
3. The `.npc info` respawn line on a corpse: its text and the form of the delay (hours, days) are recorded first; K2 reads the
   delay part.
4. `.respawn` on the dead boss: whether it clears the saved respawn time (open check 2's `creature_respawn` after a Restore:
   expected none).
5. The steed at the world start (B5, D15): the Setup's recorded `.list auras` on a boss that has not fought since the start
   tells whether the constructor's cast lands; R1's SPAWNED mode follows it.
6. The 35 yd spot: from the live `.gps` of the boss, on the side open check 6 shows clear and away from the Karazhan door; if a
   hostile spawn pulls, the Pull's forbid names it.
7. `.gm on` as the evade: the boss drops its only target and evades at its next update; the adds lose theirs too. If the boss
   does not evade within 2 s, the Evade step moves One out of reach first (`.go xyz` 60 yd off).
8. The `$c`, `$N`, `$n` tokens of the two emotes: sent as they are (`Obj:3214`); whether benilla replaces them (the class, the
   target's name) or shows them raw is recorded; the card's quotes use the token-free parts ("shadow appears next to",
   "becomes angered").
9. Faction 73: `UnitCanAttack('player', 'target')` and `UnitReaction('target', 'player')` on the boss are recorded for One; a Horde
   lead is not needed (4.1).
10. `.damage N` on a 1.6 M boss: whether the command caps N, and whether it runs the boss's `DamageTaken` (the strike reads the
    health, not the hook, so F19 holds either way). Answered by the rk-rows-2 review: a plain `.damage N` (no school) hands N
    itself to the AI's `DamageTaken` (a school argument cuts armor and absorbs first), so F21 is judged on plain pushes.

## 8. Coverage check (Opus)

Independent inventory of the module (2 names, 2 structs, 14 hooks, 400 + 22 lines of C++, the README and the conf) against the
world rows on fork/1181dev f01d037cd and the core AI, spell and script code.

### 8.1 Every row to its card

Read by a card: W2, F1, F2, F3, F4, F5, F6, F8, F9, F11, F12, F13, F19, F20, F21, K1, K2, K3, B1, B2, B3, B4 (rk-reaver).

No card: M: W1 (log read, 6.7); E: W4, W5, F10, F16, F24, F25, B6, B7, S1, S2, S3, S4, S5, S6, S7, G1; U: W3, F7, F14, F15, F17,
F18, F22, F23, B5.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/rk-module`); none changes what the card judges on its path (one
player, no zone exit, no second class), except item 1, which the card records and does not judge.

1. **High (undefined behaviour).** `bdr:67`, `bdr:144`, `bdr:152`: `Biggest_Hit` is never initialised (the constructor and
   `SetDefaults` leave it): the first `damage < Biggest_Hit` reads an indeterminate value, so Pierce Armor fires on the first big
   hit or never, by chance. Once set it is never reset, so after one Pierce Armor only a bigger hit ever fires it again, across
   evades and respawns. Fix: `Biggest_Hit = 0` in `SetDefaults`. The fixed behaviour needs core request 1 for the rows (D7).
2. **Medium.** `bdr:374-377`: the shadow's `UpdateAI` has no `SelectHostileTarget()` and no victim gate: it never changes target,
   never evades, and stays in its first fight (a dead or gone victim leaves it standing in combat until something ends the
   fight; only then the 5 s despawn runs). Fix: `if (!m_creature->SelectHostileTarget() || !m_creature->GetVictim()) return;`
   before the melee.
3. **Medium.** `bdr:161-166`: no `return` after `EnterEvadeMode()`: the rest of the update runs on the evading boss. Below 15 %
   the anger block (`bdr:291-298`) finds `Event_State` just cleared by `Reset` and casts 16791 and 19263 on the evading boss with
   the emote, and sets `STATE_ENRAGED`, which then holds into the next fight (no anger there, as nothing resets it before the
   next evade). The null victim is caught by `CAI:128` / `CAI:354`. Fix: `return;` after `EnterEvadeMode()`.
4. **Low.** `bdr:248`: `t->getSourceUnit() == randomTarget` is never true (`TM:208`: the source is the boss), so the picked
   player's 5.0 is dead code and every unit gets 0.01. Fix: compare `t->getTarget()`.
5. **Low.** `bdr:304-319`: the pick draws from every unfriendly unit in 35 yd (`U:10148`, creatures too) and gives up after 5
   draws, so with hostile creatures around it falls back to the tank while a player stands in range; the comments (`bdr:205`,
   `bdr:266`) say 25 yd. Fix: a player-only pick (the threat list or a player searcher), and one range in code and comment.
6. **Low.** `bdr:187-191`: `LastHealthPercentage` is a `uint8` set from a float: each strike's mark is truncated, so a strike can
   come up to 1 % of max early relative to the one before (D13).
7. **Low.** `bdr:361-366`: `source->IsPlayer()` with no null check (a hit with no attacker) and `a || b && c` without
   parentheses (it reads as meant, but a pet of the right class is refused too). Fix: a null check and parentheses.
8. **Low.** `bdr:37-47`, `bdr:127`, `bdr:293`, `bdr:346`: every text is a hard-coded literal, not a `broadcast_text`; the two
   emotes carry `$n`, `$c`, `$N` tokens that `MonsterTextEmote` sends unreplaced (`Obj:3214`). Fix: text rows (R1 adds them)
   and names formatted by the server.
9. **Low.** `bdr:81`, `bdr:197`, `bdr:258`: the "incoming summon" yell runs on 20 s, the waves on 22 s: the yell leads wave 1 by
   2 s, wave 2 by 4 s, and so on, until it no longer announces anything. Fix: yell from the wave block (or 2 s before it).
10. **Trivial.** `bdr:275`: the shadow's facing is `randomTarget->GetAngle(randomTarget's own x, y)`, an angle to itself: 0. And
    `bdr:240`: 23700 is a self-resurrect effect (94) cast "for visual". Fix: the target's orientation; a visual spell.
11. **Trivial.** `bdr:52-55`, `bdr:110-113`: the constructor's `Reset()` casts the steed and searches the grid before the boss is
    on a map (D15); `JustRespawned` replaces `SAI:108-112` and skips `ResetCreature`. Fix: no `Reset` in the constructor
    (`JustRespawned` and the first `Reset` run anyway), and call the base in `JustRespawned`.
12. **Doc.** `readme`: a task token in parentheses (no task names in code or docs of the module). Fix: drop it.

No stored unit pointer: the timers and the record are plain numbers; `randomTarget` lives for one update.

- **R1 (high): the rows package `rk-rows`** (ids **5503401-5503499**, checked free: `git grep` of `55034[0-9][0-9]` in `sql/`,
  `modules/` and `src/` on fork/1181dev f01d037cd: no hit; no `test-cases/*/SHEET.md` on fork/tc/cards-new-way 7d8aeefb2 and no
  `Claude outputs/d6-wip/` package names one (the nearest: Kazzak 5502501-5502599, Nerubian Overseer 5502001-5502099); all below
  16777215). A dated update `sql/database_updates/world/<stamp>_world.sql` built into the package. What it writes:
  - `creature_template`: 80936 and 81266 `ai_name` 'EventAI' (`script_name` kept; inert on a C++ world, 1.8).
  - `broadcast_text` 5503401-5503411: the aggro yells (01, 02), the summon yells (03, 04), the death yells (05, 06), the leash
    yells (07, 08), "Join those below..." (09), the boss emote "$n becomes angered!" (10), the emote "A $c shadow appears next
    to $N..." (11), the same literals and chat types as `bdr` (D2; the tokens as the first run shows them, 7.8).
  - `conditions` 5503421-5503459: NOT AREAID 41 (the leash); HEALTH_BELOW_MARK 10 (the strike); the pick's player within 35
    yd, in line of sight, not the victim; per class (the nine of 1.12): OBJECT_DATA 0 = the class, RACE_CLASS of the class,
    and their AND with the negation (the class lock); a non-player invoker.
  - `creature_ai_events` and `creature_ai_scripts` 5503461-5503489, 80936 (precise where a timer):
    - SPAWNED mode 0 (D15): CAST 46224 triggered (B4, B5);
    - AGGRO: TALK random 01 / 02, REMOVE_AURA 46224, SET_HEALTH_MARK (F1, F2, B3);
    - EVADE with `EFLAG_EVADE_EACH`: CAST 46224 triggered, START_SCRIPT_FOR_ALL 68 on 80937 and 81266 within 200 yd -> the
      despawn script (B1, B2); REACHED_HOME: CAST 46224 (B2);
    - KILL, `event_chance` 50: TALK 09 (F23); DEATH: TALK random 05 / 06, SET_RESPAWN_DELAY 172800 `datalong3` 230400
      `datalong2` 1, START_SCRIPT_FOR_ALL the despawn (K1-K3);
    - TIMER_IN_COMBAT 10000/10000/10000/16000 with `EFLAG_CHECK_RESULT`: CAST 20684 on the victim (F3); 26500/26500/26500/30000
      the same: CAST 6264 (F4); 20000 x 4: TALK random 03 / 04 (F5);
    - the waves: 22000/22000 once, and 44000/44000/22000/22000 repeatable, each with `EFLAG_RANDOM_ACTION` over "4 x
      TEMP_SUMMON 80937 at the boss" and "4 x TEMP_SUMMON 80937 at the picked player" (offsets (5, 0), (-5, 0), (0, 5),
      (0, -5); despawn type 4, 5000; each summon runs the spirit's generic script); the repeatable one's scripts also
      SET_EVENT_TIMER the shadow event to 2000-10000 (F6, F7, F11);
    - the shadow: 25000/25000, re-armed only by SET_EVENT_TIMER: TEMP_SUMMON 81266 at the picked player, facing 0, despawn type
      4, 5000, with the shadow's generic script (F11, F13);
    - the strike: a precise one-update repeat under HEALTH_BELOW_MARK 10, `EFLAG_CHECK_RESULT`: CAST 26613 on the victim, then
      SET_HEALTH_MARK (F19);
    - DAMAGE_TAKEN 15 with `STRICT`, mode REACT, not repeatable: TALK 10, CAST 16791 and 19263 triggered (F20);
    - the leash: a precise one-update repeat under NOT AREAID 41: TALK random 07 / 08, ENTER_EVADE_MODE (F22);
    - 81266: AGGRO: SET_OBJECT_DATA 0 to the aggroer's class (one step per class under RACE_CLASS), TALK 11 on him (F12);
      DAMAGE_TAKEN 100, mode ABSORB, one row per class (OBJECT_DATA 0 = that class AND NOT that class's RACE_CLASS on the
      invoker) and one for a non-player invoker (F14).
  - `generic_scripts` 5503490-5503499: the spirit's (ADD_AURA 22650, CAST 23700 triggered, THREAT_COPY 99 flag 0x8 from the
    summoner, ATTACK the picked player, ADD_THREAT 75 of 5 on him: the fixed C++, item 4) (F8, F9); the shadow's (ADD_THREAT
    10000, ATTACK) (F13); the despawn (DESPAWN_CREATURE) (B1, K3).
  - Quest scripts: none (the module has no quest).
  - Every id checked free again by the package's own gate (`scripts/package_gate.py`) before its hand-off; the exact layout of
    each step (the swap flags, the condition's target, the summon's script parameter) is the builder's, against `SMh` and `EAI`.
  - **What rows cannot express here** and the exact core requests (the default, no divergence):
    - **core request 1** (D7, after item 1's fix): "EVENT_T_DAMAGE_TAKEN: a minimum hit amount in a parameter, and a record
      mode: fire only on a hit at least the largest that fired the row since the reset". Landed in core batch 8; rk-rows-2
      (20261119090000) gives the rows Pierce Armor and the card judges F21.
    - **core request 2** (D8): "SCRIPT_COMMAND_SET_EQUIPMENT: a flag in `datalong` copies the main, off and ranged hand of the
      step's target player". Until it lands, the rows' shadow is unarmed; no card reads it (F15 is U).
  - Post-check: on a rows world the boss mounts, yells, cleaves, parries, summons, strikes and rages on the C++ times; rk-reaver
    turns green on i3 / w1 and its R1 `expect_fail`s are lifted (done: only the mode steps keep one).
- **R2 (low, not the module's): the orphan template 63113** (`w0510:2113`): a second Dark Reaver with `ai_name` 'EventAI' and no
  events, the same loot 2000375, spawned nowhere. A data clean-up outside this package (DECISIONS 8).
- **R3 (low, not the module's): the base loot table 80936** (`clt`, read by no template since `loot_id` moved to 2000375) and the
  89-point `creature_movement_template` 80936 (`cmt`, inert: the spawn is movement 0). A clean-up outside this package
  (DECISIONS 8).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | F1, F5, K1 on no yell or one too many; F2, B2, B3, B4 on the steed's aura the wrong way; F3, F4 on no spell line or a gap outside its range; F6, F8, F9 on fewer or more than 4 spirits, Nether lines or attacks a wave, or one before a+21; F11-F13 on no shadow, a second in one window or one before a+24; F19 on a strike at 1449389, none or two at 1449388, a strike at the 8 % push or none at a 12 % one; F21 on no 6016 or two at the record push, one at the 1-point or the under-record push, none at the new record; F20 on no anger at 14 % or anger before it; B1, K3 on an add still there after 2 s; K2 on a delay outside 48-64 h |
| 2. GM-set vs played | (the character: 4.1) played: the walk in, the pull, the attack, the fight and the re-pull; GM-set: the hops, god mode, the health pool, the reads, the evade (`.gm on`), the HP pushes (`.damage`), the kill (`.die`, FALLBACK: 1.6 M hp), the Restore |
| 3. places a player cannot reach | none: the boss stands on open ground at the door |
| 4. which world | W2: `.npc aiinfo` names the script on a C++ world and not on a rows world (a premise per world) |
| 5. shortcut kills | `.damage` pushes on the boss alone (one unit, never `.aoedamage`); `.die` on the boss (FALLBACK; `JustDied` runs as at a real kill); `.die` on leftover adds in the Restore only, one at a time |
| 6. anchored windows | the fight's windows hang on `a` (the boss's own attack line), the evade's on `e`, the re-pull's on `p`, the pushes' on `hN`, the kill's on `d`; clock windows only, no `wait_for` but the two pulls' |
| 7. scaled | none (the real timers; the HP pushes stand for the fight's damage, they scale nothing) |
| 8. what the card does not see | the E and U rows (section 3); the class lock, the weapons, the non-tank pick, the leash, the kill yell; Pierce Armor's 6016 after the later 193252 pushes, recorded only (the C++ gate's whole seconds) (items 1-12) |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on rows today "Script not found" is the start's, before the run |
| 10. staleness | `depends` = `core:modules/mod-wboss-dark-reaver/`, `rows:<stamp of rk-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop to the boss, the premises, `.god on`, the health pool, one hop 35 yd off; no clear, no event start |
| 12. the lead's faction | One (Alliance): Deadwind Pass is contested and the boss is hostile to both factions (4.1) |

## DECISIONS (for the reviewer; the default first)

1. One card or two.
   - Default: **one card** `rk-reaver` (Fight, Evade, Re-pull, pushes and Kill in one run, about 4 min).
   - Alternative: `rk-reaver-fight` (Setup, Pull, Fight, Evade) and `rk-reaver-life` (Setup, Pull, HP pushes, Kill, Restore).
2. The class lock and the non-tank pick (F14, F18).
   - Default: One alone; F14 and F18 are U (R1 copies both).
   - Alternative: Two (a level 60 of another class, god mode) 15 yd off on the threat list: the shadow and the waves must pick
     him (F18), and One's hits on Two's shadow must do nothing (F14, a health read of the shadow).
3. Pierce Armor (F21, D7, item 1).
   - Default: fix item 1 (`Biggest_Hit = 0` at `SetDefaults`), file core request 1, and the card records F21 until both land;
     then F21 becomes a judged M (a first hit of 300+ gives 6016, a smaller one within 10 s none). Done: both landed (rk-rows-2,
     20261119090000) and F21 is a judged M.
   - Alternative: drop the record clause from the fixed C++ (300+ and 10 s only): the rows then need only a minimum hit amount.
4. The strike's mark (F19, D13, item 6).
   - Default: accepted as it is (the rows' float mark; the card's pushes sit off the edge). Since rk-rows-2 the first step is
     equal to the point and judged exactly (1449389 none, 1449388 one); the mark after a strike stays accepted.
   - Alternative: fix item 6 to a float mark in the module; then rows and C++ are the same to the hundredth.
5. The steed at the world start (B5, D15, item 11).
   - Default: open until the first run records it (7.5); R1's SPAWNED mode follows the record.
   - Alternative: fix item 11 now (no constructor `Reset`; mount in `JustRespawned` and at the first update) and R1 uses
     SPAWNED mode 0.
6. The anti-leash (F22, item 3).
   - Default: U; fix item 3 (`return` after the evade); R1 copies the fixed behaviour.
   - Alternative: a card that drags the boss over the zone border (a long walk; the border spot a lab point).
7. The shadow's weapons (F15, D8).
   - Default: file core request 2; the rows' shadow is unarmed until it lands (no card reads it).
   - Alternative: accept the unarmed shadow on rows (a visual only) and file nothing.
8. R2 and R3 (the copy 63113, the orphan loot table and path of 80936).
   - Default: leave them (not the module's); noted here only.
   - Alternative: a data clean-up outside this package.
9. Module defects 1-12.
   - Default: items 1, 2 and 3 (high, medium) fixed on `fix/rk-module`; items 4 and 5 fixed with them (R1 already copies the
     fixed form); items 6-12 notes.
   - Alternative: fix all; each behaviour change copied into R1 in the same package.

## Counts

48 mechanic rows: M 23, E 16, U 9. 22 of the 23 M are read by the card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (23) | W1, W2, F1, F2, F3, F4, F5, F6, F8, F9, F11, F12, F13, F19, F20, F21, K1, K2, K3, B1, B2, B3, B4 |
| E (16) | W4, W5, F10, F16, F24, F25, B6, B7, S1, S2, S3, S4, S5, S6, S7, G1 |
| U (9) | W3, F7, F14, F15, F17, F18, F22, F23, B5 |

D: 19:

| Class | Count | D |
|---|---|---|
| rows wrong | 6 | D1, D2, D3, D4, D5, D6 |
| module wrong | 5 | D7, D9, D10, D11, D12 |
| open | 2 | D8, D15 |
| accepted | 2 | D13, D14 |
| rows equal | 4 | D16, D17, D18, D19 |

Module defects: 12 items: high 1 (item 1, the uninitialised record hit), medium 2 (items 2, 3), low 6 (items 4-9), trivial 2
(items 10, 11), doc 1 (item 12). Rows defects: 3 (R1 high; R2, R3 low and not the module's). Rows wip: **needed** (R1, one package
`rk-rows`, ids 5503401-5503499, no quest scripts; two core requests: the Pierce Armor's hit memory, the shadow's weapon copy).

Old cards: none of the module's; 8 Unbalancing Strike cards and 20 Stratholme Furious Anger cards keep with an overlap note; the
"reaver" name hits keep; the 23 Karazhan cards (and their flat copies) keep, "not with" rk-reaver (section 2).

Open checks: 7 (6.1-6.7).

New cards: 1, led by One (Alliance):

| Folder | Cards |
|---|---|
| `Reaver` | rk-reaver |
