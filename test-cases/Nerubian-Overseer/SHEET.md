# Nerubian Overseer (map 0, Eastern Plaguelands, the world boss 16184): the audit sheet

Opus 5.5 (the coverage check of the event module). Same structure as `test-cases/Bloody-Coins/SHEET.md` (the first event sheet)
and the zone sheets `test-cases/Westfall/SHEET.md`, `test-cases/Moonglade/SHEET.md`, `test-cases/Stormwind-City/SHEET.md` and
`test-cases/Silithus/SHEET.md`. the owner’s rule: an event is done like a dungeon, by its module and not by the flat cards;
measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven
wrong). Row ids (F4, K2 ...) are cited in the quotes of the card to be generated; D-numbers are the parity differences of
section 1.7.

It covers the whole module `modules/mod-wboss-nerubian-overseer`: **one struct and one registered name**,
`boss_nerubian_overseer` (`bno:175-187`, a `GetAI`), the AI of the world boss **Nerubian Overseer 16184** (level 63 elite boss,
1284162 hp, faction 21), spawned once as guid **54112** in the Eastern Plaguelands on a 150-point waypoint path. No struct is
left without a name: **no dead code**. In a fight it times five abilities (`bno:105-171`):
- **Web Spray**: at 20 s and every 24 s, the farthest player of its threat list under 45 yd gets the stun aura of 29484 by
  `AddAura` (no cast, no damage), unless that player is immune to physical damage;
- **the explosion**: 9 s after the first spray (8 s after later ones), a webbed target that still has the aura "explodes": a boss
  emote from the target, Poison Cloud 24840 (which lands at the boss), the target killed by `DoKillUnit`, and four **Nerublings
  51539** at the target's spot, sent at the nearest threat-list player within 30 yd;
- **Venom Spit** 25053 (self, area) at 5 s and every 30 s;
- **Corrosive Poison** 24111 on the victim at 30 s and every 30 s;
- **Shadow Shock** 20603 (self, area) at 15 s and every 8-12 s.

On death it casts **Shadow Bolt Volley** 28407 ("a bit of trolling", `bno:65-66`) and sets its respawn to a random **5-7 days**
(`bno:68-78`). A content-phase gate removes it from the map below phase 2 (`bno:107-111`; the default phase is 4, so the gate
never fires in a default world).

**The module is an event in name only.** It hooks no `game_event`: no `game_event_creature`, `game_event_creature_data` or pool
row names guid 54112 or entry 16184, and no `GameEventScript` exists for it. No card needs `.event start` (1.6).

**The timer holds a raw player pointer** (`Unit* webTarget`, `bno:32`), read up to 9 s (or longer, item 2) after it was taken: a
target that logs out in that span leaves a dangling pointer that `IsAlive()` reads (`bno:133`). This is module defect 1 (high);
the rows copy the target by GUID (`REMEMBER_UNIT`, target type 31), which resolves to nothing when the unit is gone.

**Count:** 34 mechanic rows: M 13, E 15, U 6 (12 M read by the card; W1 is a log read for the lab). **Cards: 1** new (`no-` prefix,
free in `test-cases/` and in the flat cards): **no-overseer**. No old card covers the module (section 2). **Rows today**
(fork/1181dev **08f2d784f**, the base world and every dated update up to 20261118760000): 16184 has `ai_name` '', `spell_list_id`
0 and `script_name` 'boss_nerubian_overseer'; its one EventAI row 1618401 (Enveloping Web) is inert (no `ai_name` EventAI). On a
rows world the boss is a plain melee mob with the spawn's 5191 s respawn: no spray, no explosion, no Nerubling, no spit, no poison,
no shock, no volley. **A rows wip package is needed** (R1, section 8.2; free ids **5502001-5502099**; no quest, so no quest
scripts). **D: 14** (rows wrong 3, module wrong 2, open 3, accepted 1, equal on both 5). **Module defects: 9 items** (high 1,
medium 1, low 4, trivial 2, doc 1). **Rows defects: 3** (R1 high; R2 and R3 low, not the module's). **Lead faction (4.1):** One,
the level 60 Human Paladin (Alliance, alone): the boss is Scourge (faction 21), hostile to both factions, neutral content.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-wboss-nerubian-overseer/` on fork/1181dev **08f2d784f** (the module's last commit **bfc12d0a1**), read
  by `git show`. This worktree is tc/no-sheet off fork tc/cards-new-way 6117f66db. 189 + 22 lines of C++, the README and the conf:
  - `bno` = `src/boss_nerubian_overseer.cpp` (189):
    - `bno:7-17` the enum: `SPELL_WEB_SPRAY` 29484, `SPELL_POISON_CLOUD` 24840, `SPELL_VENOM_SPIT` 25053,
      `SPELL_CORROSIVE_POISON` 24111, `SPELL_SHADOW_SHOCK` 20603, `SPELL_SHADOW_BOLT_VOLLEY` 28407, `CREATURE_NERUBLING` 51539.
    - `bno:19` `struct boss_nerubian_overseerAI : public ScriptedAI`; `bno:26-32` the five timers and `Unit* webTarget`.
    - `SetDefaults` `bno:34-43`: WebSpray 20000, WebExplode 9000, VenomSpit 5000, CorrosivePoison 30000, ShadowShock 15000,
      `webTarget = nullptr`.
    - `Aggro` `bno:45-47` and `KilledUnit` `bno:59-61`: empty. `Reset` `bno:49-52` and `JustRespawned` `bno:54-57`: `SetDefaults()`.
    - `JustDied` `bno:63-79`: `DoCast(m_creature, 28407, true)` (`bno:66`); `urand(120 * HOUR, 168 * HOUR)` (`bno:68`); the DRRS
      scaling when the spawn has `SPAWN_FLAG_DYNAMIC_RESPAWN_TIME` and more sessions than `BLIZZLIKE_REALM_POPULATION`
      (`bno:71-74`, an `if` without braces whose body is indented as if it were not one); `SetRespawnDelay`, `SetRespawnTime`,
      `SaveRespawnTime` (`bno:76-78`).
    - `WebExplosion` `bno:81-103`: `webTarget->PMonsterEmote("|cffff8040%s explodes.|r", nullptr, true, webTarget->GetName())`
      (`bno:83`); `DoCast(webTarget, 24840, true)` (`bno:84`); `webTarget->GetSafePosition(x, y, z)` (`bno:86`);
      `m_creature->DoKillUnit(webTarget)` (`bno:88`); `GetNearestVictimInRange(0, 30, false)` (`bno:90`); four
      `SummonCreature(51539, x, y, z, 0, TEMPSUMMON_TIMED_OR_CORPSE_DESPAWN, 30000)`, each `SetInCombatWith` and `Attack(target,
      true)` when a target was found (`bno:91-100`); `webTarget = nullptr` (`bno:102`).
    - `UpdateAI` `bno:105-171`: the content gate `bno:107-111` (`sWorld.GetContentPhase() < CONTENT_PHASE_2` ->
      `AddObjectToRemoveList()`, on every update, in or out of combat); no victim -> return `bno:114-115`; the spray `bno:117-124`
      (`GetFarthestVictimInRange(0, 45, false)`, `IsImmuneToDamage(SPELL_SCHOOL_MASK_NORMAL)` on the target, `AddAura(29484, 0,
      m_creature)`, 24000); the explosion `bno:125-143` (counts only while `webTarget` is set and only on updates that are not
      the spray's; at expiry 8000, then a dead target clears `webTarget`, a target with 29484 explodes, **any other target is
      kept**); Venom Spit `bno:145-151` (self, triggered, 30000); Corrosive Poison `bno:153-159` (the victim, triggered, 30000);
      Shadow Shock `bno:161-167` (self, triggered, `urand(8000, 12000)`); `DoMeleeAttackIfReady` `bno:170`.
    - `bno:175-187` the registration: `newscript->Name = "boss_nerubian_overseer"`, `GetAI`.
  - `ldr` = `src/mod_wboss_nerubian_overseer_loader.cpp` (22): `ldr:15` reads `mod-wboss-nerubian-overseer.Enable` (default
    true); `ldr:17` "[mod-wboss-nerubian-overseer] disabled by mod-wboss-nerubian-overseer.Enable -- no script registered";
    `ldr:20` `AddSC_boss_nerubian_overseer()`; `ldr:21` "... Nerubian Overseer's scripts registered from the module".
  - `conf` = `conf/mod-wboss-nerubian-overseer.conf.dist`: `Enable = 1`.
  - `readme` = `README.md`: taken from `src/scripts/events/boss_nerubian_overseer.cpp`; "unloaded ... the core gives the creatures
    their `ai_name`"; it carries a task token in parentheses (item 9).
- **Core** (fork/1181dev 08f2d784f, `src/game/`):
  - `Cr` = `Objects/Creature.cpp`: `GetNearestVictimInRange` `Cr:3607` (the threat list, players only, min <= distance <= max, no
    alive check), `GetFarthestVictimInRange` `Cr:3632` (players only, min < distance < max), `IsImmuneToDamage` `Cr:2408`,
    `SaveRespawnTime` `Cr:2740`, `MeetsSelectAttackingRequirement` `Cr:2958` (no dead, non-attackable or friendly unit),
    `SelectAttackingTarget` `Cr:3065`, its FARTHEST case `Cr:3143` (by combat distance).
  - `U` = `Objects/Unit.cpp`: `DoKillUnit` `U:714` (`DealDamage(victim, health, DIRECT_DAMAGE, NORMAL)`), `DealDamage` with the
    invincibility threshold `U:890-920` (a `.god on` player stops at 1 hp), `IsImmuneToDamage` `U:6039`, `AddAura` `U:11382` (the
    aura effects only: no cast, no spell packet, no damage effect).
  - `Sp` = `Spells/Spell.cpp`: a triggered spell sends no `SMSG_SPELL_START` (`Sp:3693-3696`), only the go; a dead creature still
    casts a triggered spell and its area still hits living players (`Sp:1789`, `Sp:5632`).
  - `Obj` = `Objects/Object.cpp`: `PMonsterEmote` `Obj:6032-6040` -> `MonsterTextEmote` `Obj:3214-3226`: with `IsBossEmote` true a
    `CHAT_MSG_RAID_BOSS_EMOTE` from the target (the player) at the yell listen range, the text already formatted ("One
    explodes.").
  - `Cmd` = `Commands/Commands.cpp`: `.die` `Cmd:2862` (the target kills itself by `DealDamage`, loot recipient cleared when
    `DieCommandCredit` is off: `JustDied` runs), `.npc info` `Cmd:3409-3441` (the respawn delay and the time left,
    `LANG_COMMAND_RAWPAWNTIMES`), `.respawn` `Cmd:4979` (a selected dead creature `Respawn()`), `.god` `Cmd:14372`
    (`SetInvincibilityHpThreshold(1)`).
  - `W` = `World.h:90` (`CONTENT_PHASE_2` = 1), `World.cpp:1485` (`Progression.ContentPhase` defaults to phase 4).
  - `SMh` = `ScriptMgr.h`: the target types (1 hostile, 31 `TARGET_T_REMEMBERED_UNIT`, 35 `TARGET_T_HOSTILE_FARTHEST` with
    Param1 = select flags and no range, 36 `TARGET_T_UNIT_PASSING_CONDITION` with no "farthest" pick), the position types
    (`SCRIPT_POSITION_OFFSET_TARGET` 1), the commands (TALK 0, TEMP_SUMMON_CREATURE 10, CAST_SPELL 15, DESPAWN_CREATURE 18,
    DEAL_DAMAGE 48, ADD_AURA 74, SET_RESPAWN_DELAY 100, REMEMBER_UNIT 107, SET_EVENT_TIMER 115).
  - `SM` = `ScriptMgr.cpp:6666` `GetTargetByType` (FARTHEST `SM:6695`); `Map.cpp:3297` passes no spell entry, so no range check.
  - `SC` = `Maps/ScriptCommands.cpp`: TALK `SC:51-121` (`DoScriptText` from any world object, a player too), TEMP_SUMMON
    `SC:867-960` (the position by type; the attack target by `GetTargetByType(summoner, target, map, attackTarget)` **with no
    params** `SC:947`), DEAL_DAMAGE `SC:2656` (kill mode = `Unit::Kill`, past god mode; otherwise a percent of max health by
    `DealDamage`), ADD_AURA `SC:3575`, SET_RESPAWN_DELAY `SC:4207-4227` (`datalong2 & 1`: a dead source's pending respawn moves
    too and is saved), REMEMBER_UNIT `SC:4446` (cleared at death, respawn and an EventAI reset).
  - `Cnd` = `Conditions.h`: AURA 1, CONTENT_PHASE 24 (value1 patch 0-3, value2 0 equal / 1 >= / 2 <=), IS_ALIVE 46,
    IMMUNE_TO_DAMAGE 78 (value1 school mask).
  - `EAI` = `AI/CreatureEventAI.h`: TIMER_IN_COMBAT 0, TIMER_OOC 1, DEATH 6; `EFLAG_REPEATABLE` 0x01, `EFLAG_RANDOM_ACTION` 0x02,
    `EFLAG_PRECISE` 0x80 (a timer counted on every update, not on the 500 ms tick).
- **Rows** (fork/1181dev, read as files):
  - `ctb` = `sql/base/tw_world_creature_template.sql` and `w0510` = `sql/database_updates/world/20260510092659_world.sql:11265`
    (REPLACE): 16184 'Nerubian Overseer', level 63, rank 3, health 1284162, faction 21, `unit_flags` 64, scale 2.2, `speed_run`
    2.28, damage 2646-3840, nature and shadow resistance 45, gold 1603240-1624230, `mechanic_immune_mask` 2798337883,
    `movement_type` 1, `spell_list_id` 0, `ai_name` '', `script_name` 'boss_nerubian_overseer'. `w0510:2115`: **63115**, a second
    'Nerubian Overseer' with `ai_name` 'EventAI', no script and no event rows, spawned nowhere (R2).
  - `w0511` = `20260511053220_world.sql`: 16184 `loot_id` 16184 -> **2000153** (`w0511:515187`), 63115 the same
    (`w0511:516321`); `creature_loot_template` 2000153 (166 rows: the world drops at 1.316 %, 51730-51734 at 20 % group 4,
    51735-51738 and 51740 at 20 % group 5, 51739 at 100 % group 6, 12717 and 22388 at 5 %). The base table 16184 is left
    unread by any template (R3).
  - 51539 'Nerubling' (`ctb`, `w0510`): level 60, faction 16, scale 0.2, `base_attack_time` 500, health 4197, damage 213.4-275,
    `ai_name` '', `spell_list_id` 51539; `cs` = `creature_spells` 51539: 28776 Necrotic Poison (healing -90 %, 30 s), on the
    victim, first at 1 s, then every 4 s.
  - `cre` = `sql/base/tw_world_creature.sql`: guid **54112**, id 16184, map 0, (2814.19, -2498.43, 84.6337), o 2.44151,
    `spawntimesecs` 5191/5191, wander 5, `movement_type` 2, `spawn_flags` 0. `cm` = `creature_movement` 54112: 150 points
    (point 1 at 2813.27 -2498.63 84.34). No `creature_addon`, `game_event_creature`, `game_event_creature_data`, `pool_creature`
    or `creature_linking` row names 54112.
  - `cae` / `cas` = `creature_ai_events` / `creature_ai_scripts` 1618401 (base): creature 16184, event type 9 (range), flags 13,
    params 0, 20, 10000, 13000 -> CAST_SPELL 15471 Enveloping Web on the victim, `data_flags` 8. Inert today (`ai_name` '').
  - `st` = `sql/base/tw_world_spell_template.sql` (no dated update touches these): 29484 Web Spray (effect 1 a stun aura,
    effect 2 school damage 1750, area around the caster), 24840 Poison Cloud (a persistent area aura at the caster's destination,
    350 nature a second), 25053 Venom Spit (850-1150 nature and 200 every 5 s for 30 s, an area around the caster, a poison),
    24111 Corrosive Poison (a single enemy, 657-843 every 5 s and -5000 armor for 30 s), 20603 Shadow Shock (740-860 shadow,
    an area around the caster), 28407 Shadow Bolt Volley (1850-2150 shadow, an area around the caster), 15471 Enveloping Web,
    28776 Necrotic Poison. The radii and durations read from the 1.12 radius and duration indexes (about 10 yd for the cloud, 20
    yd for Shadow Shock, 30 yd for the volley, 40 yd for Venom Spit; about 10 s for the web and the cloud) are from memory of
    those tables: unverified (open check 6.3).
  - `bt` = `broadcast_text` (base and every update): no "%s explodes." text exists (the near ones, 4838, 6257, 6373, are other
    creatures'); R1 adds one.
  - Base tables cited by name: `game_event`, `game_event_creature`, `game_event_creature_data`, `game_event_gameobject`,
    `pool_creature`, `conditions`, `generic_scripts`, `gossip_menu` (none names 16184, 54112, 51539 or 63115 but `cae`).
- **Old cards:** trt `Claude outputs/karty/test/*.toml` and every `test-cases/**` card on fork/tc/cards-new-way (section 2).

## 1. Inventory

### 1.1 Units, spells, texts (map 0)

| Unit / object | Id | Where | Role |
|---|---|---|---|
| Nerubian Overseer | 16184, guid 54112 | (2814.19, -2498.43, 84.63), a 150-point path (`cre`, `cm`) | the boss, `script_name` 'boss_nerubian_overseer' |
| Nerubling | 51539 | summoned, 4 per explosion | the adds, a spell list (28776) |
| Nerubian Overseer (copy) | 63115 | nowhere | an orphan EventAI template (R2) |
| Web Spray | 29484 | `AddAura` on the farthest player | stun |
| Poison Cloud | 24840 | cast by the boss at the explosion | 350 nature a second around the boss |
| Venom Spit | 25053 | self, area | nature + a poison DoT |
| Corrosive Poison | 24111 | the victim | DoT, armor -5000 |
| Shadow Shock | 20603 | self, area | shadow |
| Shadow Bolt Volley | 28407 | self, area, at death | shadow |
| "%s explodes." | (no row) | a boss emote from the exploded player | the module's literal (`bno:83`) |

### 1.2 The way in

The boss walks its 150-point path (`cm`) in the open Plaguelands; `.go creature 54112` lands a GM at its live spot (it follows
the walking creature, memory "Card click & leash"). A level 60 is pulled from about 23 yd by a level 63 boss and its aggro reach
grows with the level gap: the Setup stands One 40 yd off on the open side of its spot, GM on, and One walks in GM off (5.1). What
else is hostile along the path is open check 6.6.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); a "Script not found" line for `boss_nerubian_overseer` | the world log at start: a log read for the lab (6.7) | M | n/a | none |
| W2 | the AI class tells the worlds apart | the script's AI (`bno:175-187`) | rows today: the default melee AI (`ai_name` ''); after R1: EventAI | Setup: `.npc aiinfo` on the boss, recorded, and a premise per world: the script name on i1 / i2 / w2, not it on i3 / w1 (the in-card world proof, memory "Cards run in parallel") | M | D10 | no-overseer |
| W3 | the module unloaded while running | the AI stays on the live boss until it is reloaded | the rows from the next load | none: `module unload` is a console command | U | D11 | none |
| W4 | one struct, one registered name: no dead code | `bno:19`, `bno:175-187` | n/a | none: reading | E | n/a | none |

### 1.4 The fight, "F"

Times are from the boss's first update with a victim (mark `a`, 5.1). A C++ timer `T` fires on the first update after `T` ms of
updates with a victim; R1 copies each with an `EFLAG_PRECISE` EventAI timer (`EAI`), counted on every update too.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| F1 | Venom Spit 25053, self, triggered, at 5 s, then every 30 s | `bno:145-151`, `st` | none (R1: TIMER_IN_COMBAT 5000/5000/30000/30000, precise, CAST_SPELL triggered) | Fight: wire `spell 25053 by 16184` in a+4..a+6.5 and a+34..a+36.5; `.list auras` on One at a+7 "id: 25053 " | M | D1 | no-overseer |
| F2 | Shadow Shock 20603, self, triggered, at 15 s, then every 8-12 s | `bno:161-167`, `st` | none (R1: 15000/15000/8000/12000, precise) | Fight: wire `spell 20603 by 16184` first in a+14..a+16.5; each later one 7..13.5 s after the one before; 4 to 6 lines in a+14..a+62 | M | D1 | no-overseer |
| F3 | Corrosive Poison 24111 on the victim, triggered, at 30 s, then every 30 s | `bno:153-159`, `st` | none (R1: 30000/30000/30000/30000, precise, target 1) | Fight: wire `spell 24111 by 16184` in a+29..a+31.5 and a+59..a+61.5; `.list auras` on One at a+32 "id: 24111 " | M | D1 | no-overseer |
| F4 | Web Spray: at 20 s and every 24 s, the stun aura of 29484 by `AddAura` on the farthest threat-list player under 45 yd (alone: the tank) | `bno:117-124`, `U:11382` | none (R1: REMEMBER_UNIT target 35 with `SELECT_FLAG_PLAYER`, ADD_AURA 74 on the remembered unit) | Fight: `.list auras` on One at a+18 without "id: 29484 " and at a+22.5 with it; again at a+46.5 with it | M | D1, D5 | no-overseer |
| F5 | the spray picks the **farthest**, not the tank, when another player is on the threat list | `bno:119`, `Cr:3632` | R1: type 35 (FARTHEST by combat distance, no 45 yd cap) | none: needs a second threat-list player (DECISIONS 2) | U | D5 | none |
| F6 | a target immune to physical damage gets no web, but stays the web target | `bno:120-121` | R1: the ADD_AURA step under NOT IMMUNE_TO_DAMAGE mask 1; the target is still remembered | none: not played (Divine Shield at the spray; the drift of item 2 follows; DECISIONS 6) | U | D6 | none |
| F7 | the spray deals no damage: `AddAura` applies the aura only, not effect 2's 1750 | `U:11382`, `st` | R1: ADD_AURA, the same | none: reading | E | equal | none |
| F8 | the explosion: 9 s after the first spray, 8 s after each later one (a+29, a+52, a+76 ...), only if the target is alive and still has 29484 | `bno:125-143`, `bno:34-43` | none (R1: the spray scripts' delayed steps, 9 s and 8 s, under AURA 29484 and IS_ALIVE on the remembered unit) | Fight: the emote (F9) in a+28..a+30.5 and a+51..a+53.5; forbid any "explodes" line in a..a+27 ending on a `gps_probe` | M | D1, D6 | no-overseer |
| F9 | the emote "\|cffff8040One explodes.\|r", a raid boss emote from the exploded player | `bno:83`, `Obj:3214-3226`, `Obj:6032` | none (R1: TALK of a new broadcast text "\|cffff8040%s explodes.\|r", chat type boss emote, from the remembered unit) | Fight: the chat recorder holds a `CHAT_MSG_RAID_BOSS_EMOTE` "One explodes." (benilla, unverified) in the F8 windows | M | D1 | no-overseer |
| F10 | Poison Cloud 24840, cast at the target but placed at the **boss** (a caster-destination spell) | `bno:84`, `st` | none (R1: CAST_SPELL 24840 triggered by the boss, the same placement) | Fight: wire `spell 24840 by 16184` in the F8 windows; `.list auras` on One (in melee) at a+30.5 "id: 24840 " | M | D1 | no-overseer |
| F11 | the target is killed by `DoKillUnit` (a god-mode player stops at 1 hp) | `bno:88`, `U:714`, `U:890-920` | none (R1: DEAL_DAMAGE 100 % of max health, not kill mode, so god mode holds as in the C++) | Fight: `UnitHealth('player')` > 100000 at a+27.5 and <= 1 at a+31 (after `.modify hp 500000`); again > 100000 at a+50.5 (healed at a+40) and <= 1 at a+54 | M | D1, D14 | no-overseer |
| F12 | four Nerublings 51539 at the target's spot (`GetSafePosition`), sent at the nearest threat-list player within 30 yd of the boss, despawn type timed-or-corpse 30 s | `bno:86`, `bno:90-100` | none (R1: 4 x TEMP_SUMMON 51539, position type 1 offset 0 from the remembered unit, attack target type 1, despawn type 2, 30000) | Fight: wire `seen 51539` 4 new guids and `attack start by 51539 on player` 4 lines in each F8 window | M | D1, D8 | no-overseer |
| F13 | a Nerubling despawns 30 s after its combat ends, or as a corpse | `bno:93` | R1: the same despawn type | none: One keeps them in combat; the Restore kills them (E by reading) | U | equal | none |
| F14 | the explosion skipped: a dead target is cleared, a target without the aura is **kept** and checked again 8 s later (the drift, item 2) | `bno:132-136` | R1: the step's condition fails, nothing is kept | none: not played (DECISIONS 6) | U | D6 | none |
| F15 | melee | `bno:170` | the default AI melee | Fight: wire `attack start by 16184 on player` (mark a); melee itself is not on the wire (memory "wire.log omits melee") | E | equal | none |
| F16 | the Nerubling's Necrotic Poison 28776 | not the module's | `cs`, the same on both | none: data | E | equal | none |

### 1.5 The death and the life, "K", "B"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| K1 | at death, Shadow Bolt Volley 28407, self, triggered, from the dead boss | `bno:66`, `Sp:1789`, `Sp:5632` | none (R1: EVENT_T_DEATH, CAST_SPELL triggered) | Kill: wire `spell 28407 by 16184` in d..d+2; exactly one "Nerubian Overseer dies." line in d..d+3 | M | D2 | no-overseer |
| K2 | the respawn: a random 5-7 days (432000-604800 s), saved | `bno:68-78` | the spawn's 5191 s (R1: SET_RESPAWN_DELAY with `datalong2` 1, one of three values by `EFLAG_RANDOM_ACTION`: 432000, 518400, 604800) | Kill: `.npc info` on the corpse at d+3: the respawn delay between 5 and 7 days (the format a lab point, 7.3) | M | D3, D4 | no-overseer |
| K3 | the DRRS scaling of the respawn | `bno:70-74` | R1: none | none: `spawn_flags` 0 on 54112 (`cre`), so it never applies | E | D13 | none |
| K4 | `Aggro` and `KilledUnit` do nothing | `bno:45-47`, `bno:59-61` | n/a | none: reading | E | equal | none |
| B1 | the content gate: below phase 2 the boss leaves the map at its first update | `bno:107-111`, `W` | none (R1: TIMER_OOC and TIMER_IN_COMBAT at 0, precise, under CONTENT_PHASE 0 equal, DESPAWN_CREATURE) | none: every lab world runs phase 4 by default (open check 6.5); not playable | U | D9 | none |
| B2 | the timers count only while the boss has a victim | `bno:114-115` | R1: TIMER_IN_COMBAT | none: reading | E | equal | none |
| B3 | an evade or a respawn restarts every timer and forgets the web target | `bno:49-57` | R1: the EventAI reset re-arms the timers and clears the remembered unit (`SC:4446`) | none: reading; the card's Restore `.respawn` gives the next run a fresh boss | E | equal | none |

### 1.6 The spawn, the data and the event, "S", "G"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| S1 | the spawn 54112 and its path | not the module's | `cre`, `cm` | Setup premises: alive, `.npc info` "Entry: 16184", "Faction: 21" | E | equal | none |
| S2 | the template: 1284162 hp, level 63, faction 21, immunities | not the module's | `ctb`, `w0510` | none: data | E | equal | none |
| S3 | the loot (2000153) | not the module's | `w0511` | none: `.die` clears the loot recipient (`Cmd:2862`) | E | equal | none |
| S4 | the copy 63115 | not the module's | `w0510:2115`, spawned nowhere | none: reading (R2) | E | equal | none |
| S5 | the EventAI row 1618401 (Enveloping Web at 0-20 yd) | none | `cae`, `cas`: inert with `ai_name` ''; would turn live under R1's `ai_name` EventAI, so R1 deletes it | none: reading | E | D12 | none |
| G1 | no `game_event` hangs on the boss: no event, pool or linking row, no `GameEventScript` | none | `game_event*`, `pool_creature` (none for 54112) | none: reading | E | equal | none |

**The event in the lab** (the brief's questions): nothing starts or stops this "event": it is a spawned world boss with no
`game_event` tie, so no card starts or stops one, and no time window can switch it during a run. If it is "running" it is the
boss alive on its path; the card's premise is "alive and not in combat" (a dead boss is respawned by `.respawn` in the Setup,
FALLBACK, lab point 7.4). What the card leaves running: a killed boss would stay dead 5-7 days and its Nerublings fight on;
the Restore kills every Nerubling and respawns the boss (`.respawn` on the corpse), so the world is left as it was (the respawn
delay set by the kill holds for the next death too, as after any kill by a player, K2).

### 1.7 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the fight's five abilities | spit, shock, poison, spray, explosion with its adds | a plain melee boss | **rows wrong** (R1) | F1-F4, F8-F12 |
| D2 | the death volley | 28407 at death | nothing | **rows wrong** (R1) | K1 |
| D3 | the respawn | 5-7 days, saved | 5191 s | **rows wrong** (R1) | K2 |
| D4 | the respawn's spread | `urand` over 432000-604800 s | R1: three values (5, 6, 7 days) | **accepted** (DECISIONS 4): the card's window holds both; the exact core request: SET_RESPAWN_DELAY `datalong3` = a maximum, the delay `urand(datalong, datalong3)` | K2 |
| D5 | the spray's range | the farthest player under 45 yd (`Cr:3632`) | R1: type 35, the farthest player with no range cap | **open** (DECISIONS 3): differs only with a threat-list player beyond 45 yd; the exact core request: type 35 Param2 = a maximum range in yards (it is unused today, `SMh`) | F4, F5 (U) |
| D6 | a missed explosion | the target kept; the next check 8 s on; after the next spray the explosion comes **1 s** after it (item 2) | R1: nothing kept; the next explosion 8 s after the next spray | **module wrong** (item 2; DECISIONS 6) | F6, F14 (U) |
| D7 | the web target's storage | a raw pointer (item 1) | R1: the GUID (REMEMBER_UNIT) | **module wrong** (item 1) | none: a logout in the 9 s window |
| D8 | the Nerublings' first target | the nearest threat-list player within 30 yd of the boss; none found = no attack order | R1: the boss's victim (type 1; the summon passes no target params, `SC:947`) | **open** (DECISIONS 5): equal with one player; the exact core request: `target_param1` / `target_param2` of the step passed to the summon's attack target | F12 |
| D9 | the content gate | `AddObjectToRemoveList` (gone until the grid loads again) | R1: DESPAWN_CREATURE (back after the respawn delay, then gone again) | **open**, unreachable at phase 4 (DECISIONS 7) | B1 (U) |
| D10 | the rows on a C++ world | the script's AI | R1's EventAI rows inert (1.8) | **equal on both** by design | 1.8 |
| D11 | the module unloaded at run time | the live AI until a reload | the rows from the next load | **equal on both** by design | W3 (U) |
| D12 | the Enveloping Web row 1618401 | inert (the script wins) | inert today; R1 deletes it | **equal on both** | S5 |
| D13 | DRRS | never (`spawn_flags` 0) | none | **equal on both** | K3 |
| D14 | the kill's amount | the current health | R1: 100 % of max health | **equal on both**: both kill, both stop at 1 hp under god mode, neither is in the combat log | F11 |

### 1.8 Under the loaded module (what the rows do on a C++ world)

| Rows (R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` 'EventAI' on 16184 | no | the registered script wins in the AI selector; `ai_name` is read only without one |
| R1's `creature_ai_events` and `creature_ai_scripts` | no | read only by the EventAI, which the boss does not get |
| R1's `conditions` and `broadcast_text` | no | read only by R1's scripts |
| the deletion of 1618401 | no | inert on a C++ world today |

Verdict: nothing doubles; R1 needs no "the C++ runs" gate. Unloading the module (or `Enable = 0`) hands the boss to R1's
EventAI at its next load.

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (the flat cards) and every `test-cases/**` card on fork/tc/cards-new-way for
Nerubian, Overseer, Nerubling, boss_nerubian_overseer, and the ids 16184, 54112, 51539, 63115, 29484, 24840, 25053, 24111,
20603, 28407.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| `ar04.toml`, `ar04-b163.toml` | Death Talon Overseer 12461, Blackwing Lair | keep (not this module) | "Overseer" is a name hit only |
| `b292.toml`, `b292c6.toml`, `b292r6.toml` (flat, and their copies in `test-cases/Blackwing-Lair`) | the same Death Talon Overseer | keep (not this module) | a name hit only |
| `a30f`, `a30fc`, `a30p6mg`, `a30p6mgc`, `a30p6mw`, `a30p6mwc`, `b295p1-arachnid`, `b295pc1-arachnid` | Maexxna, Naxxramas | keep (overlap note) | they share spell 29484 Web Spray (cast there, `AddAura` here); nothing of this module |

Every other hit is another unit: the Deadmines and Hateforge "Overseer"s, and the Eastern Plaguelands sheet's folders
(Eris-Havenfire, The-Battle-of-Darrowshire, The-Caravan, When-Smokey-Sings), which never name the boss. No card names 16184,
54112 or 51539. Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (15): W4 (reading), F7, F15, F16, K3, K4, B2, B3 (reading), S1-S5 (data), G1 (the event machinery, reading).
- **U** (6):
  - W3: `module unload` is a console command.
  - F5: the farthest pick needs a second player on the threat list (DECISIONS 2).
  - F6: the immune target is not played (DECISIONS 6).
  - F13: the Nerublings' despawn: One keeps them in combat.
  - F14: the missed explosion and its drift are not played (DECISIONS 6).
  - B1: the content gate is unreachable at the lab's phase 4.
- **M without a card** (1): W1, a log read for the lab (6.7).

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Paladin, Alliance (4.1). Alone, One is
  the whole threat list: the tank, the web target and the Nerublings' target at once.
- **Survival:** `.god on` in the Setup (the invincibility threshold: every hit stops at 1 hp, `Cmd:14372`, `U:890-920`) and
  `.modify hp 500000` (it sets health and max, memory ".modify hp sets max") before the pull and again at a+40, so the
  explosion's kill shows as a fall from more than 100000 to 1 (F11): the boss's melee and the abilities take far less in 29 s.
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.modify hp`, `.go creature`, `.go xyz`, `.npc info`,
  `.npc aiinfo`, `.list auras`, `.gps`, `.die` (the kill: 1284162 hp, FALLBACK), `.respawn`. The walk in, the pull and the fight
  are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction | For One (Alliance) | For a Horde lead |
|---|---|---|---|---|
| Nerubian Overseer 16184 | the boss | 21 (Scourge) | hostile | hostile |
| Nerubling 51539 | the adds | 16 (monster) | hostile | hostile |

Lead faction: **One** (Alliance). The boss and its adds are hostile to both factions: neutral content, so One by default; no
faction branch exists in the module, so no Horde card.

## 5. Card plan (1 card)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| no-overseer | `Overseer` | One | i1 / i2 / w2 | i3 / w1 | Setup; Pull; Fight; Kill; Restore | W2, F1-F4, F8-F12, K1, K2 | about 3 min |

One card for both modes: no `-cpp` twin. The world proof is W2 (`.npc aiinfo`). Every clause expects the C++ value; the checks
the rows do not meet today carry a per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is green).
No check reads a module defect of 8.2: those are recorded, not expect-failed.

Expected:
- C++: green.
- Rows today: the Pull is green (the default AI attacks too); every Fight and Kill check but the "dies" count is red,
  expect-failed on i3 / w1 by R1. After R1: green.

**Split across worlds:** yes. The card is one file run on a C++ world and on a rows world; the runs share nothing. **Within one
world:** the boss is unique: the card runs alone on its world's boss ("not with" any other card that fights 54112; none exists).
**No cut into sub-cards** (memory "Split cards for the lab"): the Kill needs a boss in the same fight state only for its "one dies
line", so a cut is possible (Fight / Kill as two cards with the Kill pulling first), but each part is under 2 min and a cut doubles
the walk and the pull; the default is one card (DECISIONS 1).

### 5.1 Card spec

Build it with a generator `test-cases/Nerubian-Overseer/no_cards.py` that copies, as they stand, the `.list auras` read
`self_auras` / `ult_has` / `ult_not` of `test-cases/Stratholme/st_cards.py`, the chat recorder of
`test-cases/Arathi-Highlands/ah_cards.py` (with `CHAT_MSG_RAID_BOSS_EMOTE` added to its event list), the `gps_probe` of
`test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait) and the wire reads
(`attack start by`, `seen`, `spell ... by`) of the newer dungeon generators.

The card's `[card]`:
- `dungeon = "Nerubian-Overseer"`, `family = "no"`, `suites = ["Nerubian-Overseer"]`,
  `covers = ["modules/mod-wboss-nerubian-overseer/"]`;
- `depends` = `core:modules/mod-wboss-nerubian-overseer/`, the rows update `rows:<stamp of no-rows>` (once R1 has its dated
  update), and `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on
  i3 / w1) and the line `Lead faction: One (Alliance): the boss is Scourge, hostile to both factions`;
- `trash` = what open check 6.6 finds along the path; until then "none known" with the Pull's forbid on any other attacker.

Quotes cite the row ids. English text. No task ids in code comments.

Rules the card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature 54112`, wait 8 s; the boss targeted
  by name (a frame late, then re-read); premises by `.npc info`; `ClearTarget()`; `.gm off`, then **2 s before any `seen` /
  `gone` check** (a GM is sent objects a player is not; they leave the client only at the next visibility pass).
- **No `.event start`**: nothing hangs on a game event (G1).
- **benilla is the client**: the emote text, the "dies" line and the `.npc info` respawn line as the client shows them are
  assumptions until a first run records them; every quote of a text says "benilla, unverified" until then (7.1).
- **A chat forbid needs a chat line in its window**: every step with a forbid ends with a `gps_probe` before its last mark.
  Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce**: the emote, the spells and the Nerublings never come on a rows world
  today; every window is a clock window from mark `a`. The only `wait_for` is the Pull's `attack start by 16184 on player`,
  which both modes produce (the default AI attacks).
- **Timer windows:** each C++ time `T` (from `bno`) is judged in `a+T-1 .. a+T+1.5`: the C++ fires on the first update past `T`;
  R1's precise EventAI timers fire on the same update; the 1.5 s upper edge also holds a rows spell-list tick of 1.25-1.35 s, if
  the R1 builder chooses a spell list for the spit, the poison or the shock (DECISIONS 8). The random Shadow Shock gap is
  judged as 7 .. 13.5 s between two lines.
- **Played where a player can**: the walk in, the pull, the attack (`AttackTarget()`), the fight; GM only for god mode, the
  health pool, the reads, the kill (`.die`, FALLBACK: 1284162 hp) and the Restore.
- **Every window hangs on a mark set by the act and ends inside its step.**
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors redden `forbid_err`).

The card (played by One, 4.1):
- **no-overseer** (guid 54112). Lead faction: One (Alliance), because the boss is Scourge, hostile to both factions.
  - Setup: `.gm on`, `.god on`; `.go creature 54112`, wait 8 s; `TargetByName('Nerubian Overseer')`: if dead, `.respawn` and
    wait 3 s (FALLBACK, 7.4); premises: alive, not in combat (`UnitAffectingCombat('target')` nil), `.npc info` "Entry: 16184"
    and "Faction: 21"; `.npc aiinfo` recorded and its class as the world's premise (W2: the script name on i1 / i2 / w2, not it
    on i3 / w1); `.list auras` on One without 29484, 24840, 24111, 25053 (`.unaura` each first, FALLBACK); `.modify hp 500000`
    on One (`TargetUnit('player')` first); the chat recorder armed; a `gps_probe` (s0) for the boss's spot; `.go xyz` 40 yd
    from s0 on the open side (Lua-built from s0; the side a lab point, 7.5); `ClearTarget()`; `.gm off`; wait 2 s.
    `forbid_err` from Setup.
  - Pull (F15, mark `a`): One walks toward the boss (`trt walk` to s0) until `wait_for` wire `attack start by 16184 on player`
    (15 s); its time is mark `a`; `TargetByName('Nerubian Overseer')`, `AttackTarget()`. A forbid wire `attack start by` any
    other entry on player in a..a+62, ending on a `gps_probe` (trash, 6.6).
  - Fight (F1-F4, F8-F12; every check `expect_fail` i3 / w1: R1):
    - F1: wire `spell 25053 by 16184` in a+4..a+6.5 and a+34..a+36.5; `.list auras` on One at a+7 "id: 25053 ".
    - F2: wire `spell 20603 by 16184` first in a+14..a+16.5; each later line 7 .. 13.5 s after the one before; 4 to 6 lines in
      a+14..a+62.
    - F4: `.list auras` on One at a+18 without "id: 29484 "; at a+22.5 with it; at a+46.5 with it.
    - F8, F9: the recorder holds `CHAT_MSG_RAID_BOSS_EMOTE` "One explodes." (benilla, unverified) once in a+28..a+30.5 and once
      in a+51..a+53.5; no "explodes" line in a..a+27 (a forbid ending on a `gps_probe`).
    - F10: wire `spell 24840 by 16184` in a+28..a+30.5 and in a+51..a+53.5; `.list auras` on One at a+30.5 "id: 24840 ".
    - F11: `UnitHealth('player')` > 100000 at a+27.5 and <= 1 at a+31. At a+40: `TargetUnit('player')`, `.modify hp 500000`,
      `TargetByName('Nerubian Overseer')`, `AttackTarget()`. `UnitHealth('player')` > 100000 at a+50.5 and <= 1 at a+54.
    - F12: wire `seen 51539` with 4 new guids and 4 lines `attack start by 51539 on player` in a+28..a+31.5; the same in
      a+51..a+54.5.
    - F3: wire `spell 24111 by 16184` in a+29..a+31.5 and in a+59..a+61.5; `.list auras` on One at a+32 "id: 24111 ".
    - Every `.list auras` read is a self read (`TargetUnit('player')` first), then `TargetByName('Nerubian Overseer')` and
      `AttackTarget()` again; the reads sit 1 s or more off every judged window edge of another ability.
  - Kill (K1, K2; mark `d`): at a+63, `TargetUnit('player')`, `.modify hp 500000`; `TargetByName('Nerubian Overseer')`; `.die`
    (mark `d`; FALLBACK: 1284162 hp). Checks: wire `spell 28407 by 16184` in d..d+2 (K1; `expect_fail` i3 / w1: R1); exactly
    one "Nerubian Overseer dies." line in d..d+3 (count the "dies" lines, not "You have slain"); `.npc info` on the corpse at d+3:
    the respawn delay between 5 and 7 days (K2; `expect_fail` i3 / w1: R1; the format a lab point, 7.3).
  - Restore: `.gm on`; every Nerubling in reach: `TargetByName('Nerubling')`, `.die`, until none is left alive (a Lua loop, at
    most 12); `TargetByName('Nerubian Overseer')`, `.respawn`, wait 3 s; premise alive (`UnitIsDead('target')` nil); `.unaura`
    29484, 24840, 24111, 25053, 28776 on One; `.modify hp` back to One's own max (read in the Setup); `.god off`. Nothing else
    to undo (no event, no item, no quest).

## 6. Open checks (the lab, read-only)

Seven points (six SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2 and 5 decide whether a world can run the card.

1. The templates as each world has them (1.1, 4.1, S2):
   ```sql
   SELECT `entry`, `name`, `level_min`, `rank`, `health_min`, `faction`, `unit_flags`, `loot_id`, `spell_list_id`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (16184, 51539, 63115);
   ```
   Expected: as `ctb` / `w0510` / `w0511`: 16184 faction 21, loot 2000153, `ai_name` '', 'boss_nerubian_overseer'; 51539
   `spell_list_id` 51539; 63115 'EventAI', no script.
2. The spawn, its respawn state and any event tie (S1, G1, the Setup):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `movement_type`, `spawn_flags` FROM `creature` WHERE `id` IN (16184, 63115, 51539);
   SELECT * FROM `game_event_creature` WHERE `guid` = 54112;
   SELECT * FROM `pool_creature` WHERE `guid` = 54112;
   SELECT * FROM `creature_respawn` WHERE `guid` = 54112;   -- the characters/world DB that holds it
   ```
   Expected: one spawn 54112 at (2814.19, -2498.43, 84.63), 5191 / 5191, movement 2, `spawn_flags` 0; no event or pool row; no
   pending respawn (the boss alive) on a world that runs the card.
3. The spells' radii and durations (1.1, `st`):
   ```sql
   SELECT `entry`, `name`, `effectRadiusIndex1`, `effectRadiusIndex2`, `durationIndex`, `rangeIndex`, `effectImplicitTargetA1`, `effectImplicitTargetB1` FROM `spell_template` WHERE `entry` IN (29484, 24840, 25053, 24111, 20603, 28407);
   ```
   Expected: as `st`; the yards and seconds of each index to be confirmed from the DBC tables (the sheet's are from memory).
4. The EventAI and R1's block (S5, R1):
   ```sql
   SELECT `id`, `creature_id`, `event_type`, `action1_script` FROM `creature_ai_events` WHERE `creature_id` IN (16184, 51539, 63115) OR `id` BETWEEN 5502001 AND 5502099;
   SELECT `id` FROM `creature_ai_scripts` WHERE `id` = 1618401 OR `id` BETWEEN 5502001 AND 5502099;
   SELECT `condition_entry` FROM `conditions` WHERE `condition_entry` BETWEEN 5502001 AND 5502099;
   SELECT `entry` FROM `broadcast_text` WHERE `entry` BETWEEN 5502001 AND 5502099;
   SELECT `id` FROM `generic_scripts` WHERE `id` BETWEEN 5502001 AND 5502099;
   ```
   Expected today: only 1618401; the block empty in every table.
5. The configuration of each world (B1, W1): `Progression.ContentPhase` in the world's `mangosd.conf` (expected unset or >= 1,
   i.e. phase 2 or later: the gate never fires) and `mod-wboss-nerubian-overseer.Enable` in its module conf (1 on i1 / i2 / w2;
   the module not installed or 0 on i3 / w1). A read of the files, no change.
6. What else is hostile near the boss's path (1.2, the Pull's forbid):
   ```sql
   SELECT c.`guid`, c.`id`, t.`name`, t.`level_min`, c.`position_x`, c.`position_y` FROM `creature` c JOIN `creature_template` t ON t.`entry` = c.`id` WHERE c.`map` = 0 AND c.`position_x` BETWEEN 2740 AND 2990 AND c.`position_y` BETWEEN -2720 AND -2420;
   ```
   Expected: a list; the Setup's 40 yd spot is picked on the side with no hostile spawn within 30 yd (7.5).
7. The startup line per world (W1): the world log after start, `[mod-wboss-nerubian-overseer]` "registered" on i1 / i2 / w2;
   on i3 / w1 no such line, and "Script not found ... boss_nerubian_overseer" or none.

## 7. Notes for the first runs, lab questions

1. benilla texts: the emote "One explodes." (with its colour codes), "Nerubian Overseer dies." and the `.npc info` lines are
   recorded on the first C++ run; the card's quotes follow the record.
2. Triggered spells send no `SMSG_SPELL_START` (`Sp:3693-3696`): every ability here is triggered, so a wire `spell X by 16184`
   line must come from the spell go. If the wire tag reads only the start, the spell checks fall on both modes: then the card
   reads the server trace `spell_go` for the ids instead (the trace format of `crates/trt/src/testrun/trace.rs`), and the
   `.list auras` reads carry F1, F3, F10 alone.
3. The `.npc info` respawn line on a corpse (`Cmd:3441`, `LANG_COMMAND_RAWPAWNTIMES`): its text and the form of
   `secsToTimeString(..., true)` (days as "5d"? hours?) are recorded first; K2's check reads the delay part.
4. `.respawn` on the dead boss: whether `Respawn()` clears the saved respawn time (open check 2's `creature_respawn` after a
   Restore: expected none).
5. The 40 yd spot: from the live `.gps` of the boss (it walks), on the side open check 6 shows clear; if a hostile spawn pulls,
   the Pull's forbid names it.
6. Up to eight Nerublings fight One with Necrotic Poison; with god mode he lives; the Restore's loop kills them. A Nerubling that
   loses its target despawns 30 s later by itself.
7. `.list auras` while stunned by the web: chat commands work while stunned; the first run confirms it at a+22.5.

## 8. Coverage check (Opus)

Independent inventory of the module (1 name, 1 struct, 7 hooks, 189 + 22 lines of C++, the README and the conf) against the world
rows on fork/1181dev 08f2d784f and the core AI, spell and script code.

### 8.1 Every row to its card

Read by a card: W2, F1, F2, F3, F4, F8, F9, F10, F11, F12, K1, K2 (no-overseer).

No card: M: W1 (log read, 6.7); E: W4, F7, F15, F16, K3, K4, B2, B3, S1, S2, S3, S4, S5, G1; U: W3, F5, F6, F13, F14, B1.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/no-module`); none changes what the card judges on its path
(one player, no immune target, no logout).

1. **High (crash risk).** `bno:32`, `bno:119`, `bno:128-136`, `bno:83-102`: `webTarget` is a raw `Unit*` kept across updates for
   9 s or more. A target that logs out (or is removed from the map) in that span is freed or gone, and `webTarget->IsAlive()` /
   `HasAura()` / the emote read it: a use-after-free. Fix: keep an `ObjectGuid`, resolve it with `m_creature->GetMap()->GetUnit()`
   at each check, and clear it when it is not found. **The rows copy the GUID instead** (REMEMBER_UNIT, target type 31): a unit
   that is gone resolves to no target and the step is skipped.
2. **Medium.** `bno:117-143`: the explode timer is never reset at a spray, and a target without the aura (immune at the spray,
   the stun dispelled, the target out of the map) is kept and re-checked every 8 s; the next spray then finds the timer about 1 s
   from expiry, so that explosion comes 1 s after its spray instead of 8 s. Fix: at each spray set `WebExplode_Timer` (9000 for
   the first, 8000 after) and clear `webTarget` when the check finds no aura; also do not keep an immune target. R1 copies the
   fixed behaviour (D6; DECISIONS 6).
3. **Low (design).** `bno:119`: the farthest pick has no exclusion of the victim: alone, the tank is webbed and killed every 24
   s. Fix (if a design change is wanted): `GetFarthestVictimInRange` skipping the victim when another player is on the list.
4. **Low.** `bno:84`: Poison Cloud is aimed at the web target, but 24840 is placed at the caster's destination, so the cloud
   lands at the boss, not at the exploded player. Fix: a destination cast at the target's position (`CastSpell(x, y, z, ...)`).
   R1 copies the C++ placement.
5. **Low.** `bno:107-111`: the content gate runs on every update, in or out of combat, and `AddObjectToRemoveList` drops a DB
   spawn until its grid loads again, with no log line. Fix: a spawn-side gate (the spawn's patch fields or a condition), checked
   once.
6. **Low.** `bno:90-100`: the Nerublings' target is the nearest threat-list player within 30 yd of the boss, not of the explosion;
   none found = the four stand idle until something comes in reach. Fix: the nearest to the explosion's spot, or the victim.
7. **Trivial.** `bno:71-74`: the DRRS `if` has no braces and its body is indented as if outside it; the behaviour is right. Fix:
   braces.
8. **Trivial.** `bno:83`: the emote is a hard-coded, pre-formatted string from the player, not a `broadcast_text`. Fix: a text
   row (R1 adds one, "|cffff8040%s explodes.|r").
9. **Doc.** `readme`: a task token in parentheses (no task names in code or docs of the module). Fix: drop it.

No other stored pointer: the timers are plain integers.

- **R1 (high): the rows package `no-rows`** (ids **5502001-5502099**, checked free: `git grep` of `55020[0-9][0-9]` in `sql/`,
  `modules/` and `src/` on fork/1181dev 08f2d784f: no hit (the highest `5501xxx` there is 5501964, Silithus's); the
  `test-cases/*/SHEET.md` on fork/tc/cards-new-way 6117f66db name no id in the block (from 5501700 up only 5501810 and 5501891,
  inside Silithus's block, and 5505024, a spell attribute value); no `Claude outputs/d6-wip/` package names one (the nearest:
  Silithus 5501700-5501999, Bloody Coins 5501601-5501699, Moonglade 5501201-5501299); all below 16777215). What it writes:
  - `creature_template` 16184: `ai_name` 'EventAI' (`script_name` kept; inert on a C++ world, 1.8).
  - Delete `creature_ai_events` 1618401 and `creature_ai_scripts` 1618401 (the restore puts them back): live under EventAI, they
    would add an Enveloping Web the C++ never casts (S5).
  - `broadcast_text` 5502001: "|cffff8040%s explodes.|r", chat type boss emote.
  - `conditions`: 5502011 IMMUNE_TO_DAMAGE 78 mask 1 (negated by its flags), 5502012 AURA 1 spell 29484 effect 0, 5502013
    IS_ALIVE 46, 5502014 AND of 5502012 and 5502013, 5502015 CONTENT_PHASE 24 value1 0 value2 0.
  - `creature_ai_events` (creature 16184, all `EFLAG_PRECISE`):
    - 5502021 TIMER_OOC 0/0/1000/1000 repeatable under 5502015 -> script 5502021 (DESPAWN_CREATURE 18) (B1);
    - 5502022 TIMER_IN_COMBAT 0/0/1000/1000 repeatable under 5502015 -> 5502021 (B1);
    - 5502023 TIMER_IN_COMBAT 5000/5000/30000/30000 repeatable -> 5502023: CAST_SPELL 25053 on self, triggered (F1);
    - 5502024 TIMER_IN_COMBAT 15000/15000/8000/12000 repeatable -> 5502024: CAST_SPELL 20603 on self, triggered (F2);
    - 5502025 TIMER_IN_COMBAT 30000/30000/30000/30000 repeatable -> 5502025: CAST_SPELL 24111 on target type 1, triggered (F3);
    - 5502026 TIMER_IN_COMBAT 20000/20000 once -> 5502026 (the first spray) (F4, F8);
    - 5502027 TIMER_IN_COMBAT 44000/44000/24000/24000 repeatable -> 5502027 (the later sprays) (F4, F8);
    - 5502028 DEATH, `EFLAG_RANDOM_ACTION`: action1 5502028, action2 5502029, action3 5502030 (K1, K2).
  - `creature_ai_scripts`:
    - 5502026 / 5502027, the spray: step 0 REMEMBER_UNIT 107 slot 0 on target type 35 (Param1 `SELECT_FLAG_PLAYER`); step 0
      ADD_AURA 74 29484 from the boss on the remembered unit (target 31, the caster-is-target flag, the spell's own duration)
      under 5502011; step 9 s (5502026) / 8 s (5502027) on the remembered unit under 5502014: TALK 5502001 boss emote from the
      remembered unit (the swap flags), CAST_SPELL 24840 triggered by the boss, DEAL_DAMAGE 48 100 % (not kill mode) on it,
      4 x TEMP_SUMMON_CREATURE 51539 at position type 1 (offset 0) from the remembered unit, attack target type 1, despawn type 2
      (timed or corpse), 30000; then REMEMBER_UNIT with no target (the slot cleared).
    - 5502028 / 5502029 / 5502030, the death: CAST_SPELL 28407 on self, triggered; SET_RESPAWN_DELAY 100 with `datalong` 432000 /
      518400 / 604800 and `datalong2` 1 (the dead source's pending respawn moved and saved).
  - Quest scripts: none (the module has no quest).
  - Every id checked free again by the package's own gate (`scripts/package_gate.py`) before its hand-off; the exact layout of
    each step (the swap flags, the condition's target) is the builder's, against `SMh`.
  - **What rows cannot express here** and the exact core requests (none blocks R1):
    - the farthest pick's 45 yd cap (D5): "TARGET_T_HOSTILE_FARTHEST Param2 = a maximum range in yards (0 = none)";
    - the Nerublings' first target (D8): "TEMP_SUMMON_CREATURE passes the step's `target_param1` / `target_param2` to
      `GetTargetByType` for its attack target", then type 30 with range 30 and `SPIR_THREAT_LIST`;
    - the continuous respawn spread (D4): "SET_RESPAWN_DELAY `datalong3` = a maximum: the delay `urand(datalong, datalong3)`";
    - the content gate's "gone until the grid loads" (D9): no request (unreachable at phase 4; DECISIONS 7).
  - Post-check: on a rows world the boss sprays, explodes, spits, poisons, shocks and volleys on the C++ times; no-overseer turns
    green on i3 / w1 and its R1 `expect_fail`s are lifted.
- **R2 (low, not the module's): the orphan template 63115** (`w0510:2115`): a second Nerubian Overseer with `ai_name` 'EventAI'
  and no events, the same loot, spawned nowhere. A data clean-up outside this package (DECISIONS 9).
- **R3 (low, not the module's): the base loot table 16184** is read by no template since `loot_id` moved to 2000153 (`w0511`).
  A clean-up outside this package (DECISIONS 9).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | F1-F3, F10 on no spell line or aura in the window (rows today); F2 also on a gap outside 7-13.5 s; F4 on no web at a+22.5 or a web at a+18; F8-F9 on no emote or one too early; F11 on health not falling to 1 or falling before a+28; F12 on fewer or more than 4 adds; K1 on no volley or a second "dies" line; K2 on a delay outside 5-7 days (rows today: 1 h 26 min) |
| 2. GM-set vs played | (the character: 4.1) played: the walk in, the pull, the attack and the fight; GM-set: the hops, god mode, the health pool, the reads, the kill (`.die`, FALLBACK: 1284162 hp), the Restore |
| 3. places a player cannot reach | none: the boss walks open ground |
| 4. which world | W2: `.npc aiinfo` names the script on a C++ world and not on a rows world (a premise per world) |
| 5. shortcut kills | `.die` on the boss (FALLBACK: 1.28 M hp; `JustDied` runs as at a real kill); `.die` on the Nerublings in the Restore only |
| 6. anchored windows | every fight window hangs on `a` (the boss's own attack line); the kill's on `d`; clock windows only, no `wait_for` but the pull's |
| 7. scaled | none (the real timers; the health pool is One's, not the boss's) |
| 8. what the card does not see | the E and U rows (section 3); the farthest pick among several players; the immune target and the drift; the dangling pointer (items 1-9) |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on rows today "Script not found" is the start's, before the run |
| 10. staleness | `depends` = `core:modules/mod-wboss-nerubian-overseer/`, `rows:<stamp of no-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop to the boss, the premises, `.god on`, the health pool, one hop 40 yd off; no clear, no event start |
| 12. the lead's faction | One (Alliance): the boss is hostile to both factions (4.1) |

## DECISIONS (for the reviewer; the default first)

1. One card or two.
   - Default: **one card** `no-overseer` (Fight and Kill in one run, about 3 min).
   - Alternative: `no-overseer-fight` and `no-overseer-kill` (each pulls; the kill card judges K1, K2 alone).
2. The farthest pick (F5).
   - Default: One alone; F5 is U (R1 uses the same "farthest" pick, type 35).
   - Alternative: Two (the companion) on the threat list 30 yd off, so the web must land on him: F5 measured, Two needs god
     mode and a ranged hit.
3. The spray's 45 yd cap (D5).
   - Default: open, R1 without a cap; the core request (type 35 Param2 = maximum range) filed only if a run ever shows a farther
     player.
   - Alternative: file the core request now and R1 uses it.
4. The respawn spread (D4).
   - Default: accepted: three values (5, 6, 7 days) by `EFLAG_RANDOM_ACTION`; K2's window holds both.
   - Alternative: the core request (SET_RESPAWN_DELAY `datalong3` maximum) and R1 uses `urand`.
5. The Nerublings' first target (D8).
   - Default: open, R1 uses the boss's victim (equal with one player).
   - Alternative: the core request (the summon's attack target with params) and R1 uses the nearest within 30 yd.
6. The missed explosion and its drift (F6, F14, D6, item 2).
   - Default: fix the module (reset the timer at each spray, drop a target without the aura); R1 copies the fixed behaviour.
   - Alternative: keep the C++ as it is and record the drift; R1 cannot copy it without an object-data counter.
7. The content gate (B1, D9, item 5).
   - Default: R1 copies it with DESPAWN_CREATURE (unreachable at phase 4); U.
   - Alternative: leave it out of R1 and fix the module to a spawn-side gate.
8. The rows timers.
   - Default: precise EventAI timers (equal to the C++ within one update).
   - Alternative: a spell list for the spit, the poison and the shock (ticks of 1.25-1.35 s; the windows hold it).
9. R2 and R3 (the copy 63115, the orphan loot table 16184).
   - Default: leave them (not the module's); noted here only.
   - Alternative: a data clean-up outside this package.
10. Module defects 1-9.
    - Default: item 1 (high) and item 2 fixed on `fix/no-module`; items 3-9 notes.
    - Alternative: fix all; each behaviour change copied into R1 in the same package.

## Counts

34 mechanic rows: M 13, E 15, U 6. 12 of the 13 M are read by the card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (13) | W1, W2, F1, F2, F3, F4, F8, F9, F10, F11, F12, K1, K2 |
| E (15) | W4, F7, F15, F16, K3, K4, B2, B3, S1, S2, S3, S4, S5, G1 |
| U (6) | W3, F5, F6, F13, F14, B1 |

D: 14:

| Class | Count | D |
|---|---|---|
| rows wrong | 3 | D1, D2, D3 |
| module wrong | 2 | D6, D7 |
| open | 3 | D5, D8, D9 |
| accepted | 1 | D4 |
| equal on both | 5 | D10, D11, D12, D13, D14 |

Module defects: 9 items: high 1 (item 1, the dangling pointer), medium 1 (item 2), low 4 (items 3-6), trivial 2 (items 7, 8),
doc 1 (item 9). Rows defects: 3 (R1 high; R2, R3 low and not the module's). Rows wip: **needed** (R1, one package `no-rows`,
ids 5502001-5502099, no quest scripts; three optional core requests: type 35 range, summon attack-target params, a respawn
range).

Old cards: none of the module's; 5 name hits keep (Death Talon Overseer), 8 Maexxna cards keep with an overlap note (section 2).

Open checks: 7 (6.1-6.7).

New cards: 1, led by One (Alliance):

| Folder | Cards |
|---|---|
| `Overseer` | no-overseer |
