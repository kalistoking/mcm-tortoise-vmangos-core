# Lord Kazzak (map 0, Blasted Lands, the world boss 12397): the audit sheet

Opus 5.5 (the coverage check of the event module). Same structure as `test-cases/Nerubian-Overseer/SHEET.md` (a world-boss
event sheet), `test-cases/Pompa/SHEET.md` (the near twin: Cleave, Thunderclap and Capture Soul with the same level gate) and
`test-cases/Bloody-Coins/SHEET.md`. the owner’s rule: an event is done like a dungeon, by its module and not by the flat
cards; measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is
proven wrong). Row ids (F4, K1 ...) are cited in the quotes of the card to be generated; D-numbers are the parity differences
of section 1.7.

It covers the whole module `modules/mod-wboss-lord-kazzak`: **two structs and one registered name**. `boss_lordkazzakAI`
(`bk:110-307`) is registered as `boss_lord_kazzak` (`bk:333-336`) and is the AI of the world boss **Lord Kazzak 12397**
(level 63 elite boss, 486610 hp, 113480 mana, faction 90, demon), spawned once as guid **156950** in the Blasted Lands on a
20-point waypoint path. **`boss_spirit_lordkazzakAI`** (`bk:316-324`, a child of the first that only adds a
`MovementInform`) has its registration commented out (`bk:337-342`): **dead code**. No creature names `boss_spirit_lord_kazzak`
and no "spirit" template exists (SP1-SP3). In a fight the boss times seven abilities (`bk:213-307`):
- **Shadow Bolt Volley** 21341 (self, area), first at 8-12 s, then every 4-6 s, **every 1 s** once enraged; cast by `DoCast`,
  so a volley due during a Void Bolt bar or under Thunderclap's global cooldown is lost and its timer re-armed anyway;
- **Cleave** 16044 on the victim, at 3 s, then 7-10 s;
- **Thunderclap** 8078 (around the boss), at 4-8 s, then 7.5-12 s;
- **Void Bolt** 22709 on the victim (a cast bar), at 10 s, then 9-12 s;
- **Mark of Kazzak** 21056 on a random player with mana (the tank too), at 10 s, then every 10 s; it leeches 250 mana a second
  and, at 0 mana, the marked player explodes (21058, 4000 shadow around him) (`SA:6321-6326`);
- **Twisted Reflection** 21063 on a random attacker (the tank and pets too, against the comment `bk:88`), at 12 s, then 15 s;
- **the scripted enrage** at 180 s: an emote text (today the row says "REUSE ME", a say), the first time a "supreme" yell and
  the 1 s volley; the text repeats every 600 s (the spell 21340 is declared and never cast).

Every cast but the volley goes through `DoCastSpellIfCan` and re-arms only on `CAST_OK` (a failed try is retried on every
update). A kill of a player of level 50+, or of a pet or totem of level 50+, casts **Capture Soul** 21054 (a 70000 self heal)
and yells "Your own strength feeds me!" (`bk:171-206`). Yells at the respawn (the intro), at each aggro (one of three) and at
death. **`JustRespawned` (`bk:140-143`) replaces ScriptedAI's without calling `Reset()`**: after a death the next life keeps the
last fight's timers and enrage (module defect 1).

**The module is an event in name only.** It hooks no `game_event`: no `game_event_creature`, `game_event_creature_data`, pool or
linking row names guid 156950 or entry 12397, and no `GameEventScript` exists for it. No card needs `.event start` (1.6).

**No stored pointer:** the timers are integers and two bools; `KilledUnit` reads its victim only inside the call. No
dangling-pointer risk; the rows keep nothing either (the KILL event's invoker, the random target types).

**Count:** 44 mechanic rows: M 17, E 19, U 8 (16 M read by the card; W1 is a log read for the lab). **Cards: 1** new (`kz-` prefix,
free in `test-cases/` and in the flat cards): **kz-kazzak**. No old card covers the module (section 2). **Rows today**
(fork/1181dev **db121435e**, the base world and every dated update): 12397 has `ai_name` '', `spell_list_id` 0 and
`script_name` 'boss_lord_kazzak', and no `creature_ai_events` row. On a rows world the boss is a plain melee mob: no yell, no
spell, no Capture Soul. **A rows wip package is needed** (R1, section 8.2; free ids **5502501-5502599**; no quest, so no quest
scripts). **D: 15** (rows wrong 3, module wrong 2, open 1, equal on both 9; none accepted). **Module defects: 9 items**
(medium 2, low 4, trivial 1, dead code 1, doc 1). **Rows defects: 2** (R1 high; R2 low, not the module's). **Lead faction
(4.1):** One, the level 60 Human Paladin (Alliance, alone): the boss is a demon (faction 90), hostile to both factions, neutral
content; a Paladin has mana, so the Mark has a target.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-wboss-lord-kazzak/` on fork/1181dev **db121435e** (the module's last commit **bfc12d0a1**), read by
  `git show`. This worktree is tc/kz-sheet off fork tc/cards-new-way 069b7088f. 346 + 22 lines of C++, the README and the conf:
  - `bk` = `src/boss_lord_kazzak.cpp` (346):
    - `bk:31-98` the enum: `NPC_KAZZAK` 12397; texts `SAY_INTRO` -1000147, `SAY_AGGRO1` -1000148, `SAY_AGGRO2` -1000149,
      `SAY_AGGRO3` -1000159, `SAY_SUPREME1` -1000150, `SAY_SUPREME2` -1000151, `SAY_SUPREME3` -1000161, `SAY_KILL` -1000160
      (KILL1-3 commented out), `SAY_DEATH` -1000155, `EMOTE_FRENZY` -1000156, `SAY_RAND1` -1000157 and `SAY_RAND2` -1000158
      (never used); spells `SPELL_SHADOWVOLLEY` 21341, `SPELL_CLEAVE` 16044, `SPELL_THUNDERCLAP` 8078, `SPELL_VOIDBOLT` 22709,
      `SPELL_MARKOFKAZZAK` 21056, `SPELL_ENRAGE` 21340 (unused, "scripted instead"), `TIME_FOR_ENRAGE` 180000 (unused),
      `SPELL_CAPTURESOUL` 21054, `SPELL_TWISTEDREFLECTION` 21063; `bk:88` the comment "on a random player in range other than the
      player with aggro"; `bk:94-97` French notes (a felguard at his feet, evades when pulled far, instant repop, an odd hitbox).
    - `bk:110` `struct boss_lordkazzakAI : public ScriptedAI`; the constructor calls `Reset()`; seven `uint32` timers,
      `Mode_Enrage`, `first_aggro`.
    - `Reset` `bk:127-138`: `first_aggro = true`; ShadowVolley `urand(8000, 12000)`, Cleave 3000, ThunderClap
      `urand(4000, 8000)`, VoidBolt 10000, MarkOfKazzak 10000, Enrage 180000, Twisted_Reflection 12000; `Mode_Enrage = false`.
    - `JustRespawned` `bk:140-143`: `DoScriptText(SAY_INTRO)` only (no `Reset()`, no `ResetCreature()`; item 1).
    - `Aggro` `bk:145-165`: on `first_aggro`, Enrage 180000 and `first_aggro = false`; then one of the three aggro yells.
    - `KilledUnit` `bk:171-206`: a player: `GetAffectingPlayer()`, none or level < 50 -> return; a creature: return unless
      `IsPet() || IsTotem()` (`Creature.h:630-631`: the creature subtype, so a guardian, a `Pet` of type `GUARDIAN_PET`, counts),
      level < 50 -> return; any other type -> return; then `DoCastSpellIfCan(m_creature, 21054)` (result not read) and
      `DoScriptText(SAY_KILL)`.
    - `JustDied` `bk:208-211`: `DoScriptText(SAY_DEATH)`; no respawn override.
    - `UpdateAI` `bk:213-307`: `SelectHostileTarget()` and a victim, or return; the volley `bk:219-229` (`DoCast(m_creature,
      21341)`, then always 1000 in `Mode_Enrage`, else `urand(4000, 6000)`); Cleave `bk:231-238` (the victim, on `CAST_OK`
      `urand(7000, 10000)`); Thunderclap `bk:240-247` (the victim, `CAST_OK`, `urand(7500, 12000)`); Void Bolt `bk:249-256`
      (the victim, `CAST_OK`, `urand(9000, 12000)`); the Mark `bk:258-266` (`SelectAttackingTarget(ATTACKING_TARGET_RANDOM, 0,
      nullptr, SELECT_FLAG_PLAYER | SELECT_FLAG_POWER_MANA)`, `CAST_OK` 10000; no target -> `CAST_FAIL_OTHER`, retried); the
      enrage `bk:268-294` (`DoScriptText(EMOTE_FRENZY)` at every expiry; the first time `Mode_Enrage = true` and one of three
      supreme yells; then 600000); Twisted Reflection `bk:296-304` (`SelectAttackingTarget(ATTACKING_TARGET_RANDOM, 0)`, the
      default flag `SELECT_FLAG_NO_TOTEM`, `CAST_OK` 15000); `DoMeleeAttackIfReady` `bk:306`.
    - `bk:310-313` `GetAI_boss_lordkazzak`; `bk:316-324` `struct boss_spirit_lordkazzakAI : public boss_lordkazzakAI` with
      `MovementInform(POINT_MOTION_TYPE)` -> `SaveHomePosition()`; `GetAI_boss_spirit_lordkazzak`.
    - `bk:330-343` the registration: `newscript->Name = "boss_lord_kazzak"`; the `boss_spirit_lord_kazzak` block commented out
      (`bk:337-342`).
  - `ldr` = `src/mod_wboss_lord_kazzak_loader.cpp` (22): `ldr:15` reads `mod-wboss-lord-kazzak.Enable` (default true);
    `ldr:17` "[mod-wboss-lord-kazzak] disabled by mod-wboss-lord-kazzak.Enable -- no script registered"; `ldr:20`
    `AddSC_boss_lord_kazzak()`; `ldr:21` "[mod-wboss-lord-kazzak] Lord Kazzak's scripts registered from the module".
  - `conf` = `conf/mod-wboss-lord-kazzak.conf.dist`: `Enable = 1`.
  - `readme` = `README.md`: taken from `src/scripts/events/boss_lord_kazzak.cpp`; it carries a task token in parentheses
    (item 9).
- **Core** (fork/1181dev db121435e, `src/game/`):
  - `CAI` = `AI/CreatureAI.cpp`: `CanCastSpell` `CAI:51` (a null target fails; power, target power type, LOS, range by
    combat distance), `DoCastSpellIfCan` `CAI:128` (a null target `CAST_FAIL_OTHER`; while a non-triggered spell is cast,
    `CAST_FAIL_IS_CASTING`), `DoCast` `CAI:354-360` (returns when the caster casts and the spell is not triggered, then
    `CastSpell` with no check: a refused spell is silently lost).
  - `SAI` = `AI/ScriptedAI.cpp`: `EnterEvadeMode` `SAI:88-106` calls `Reset()`; `JustRespawned` `SAI:108-112` calls `Reset();
    ResetCreature();` (the one `bk:140` replaces).
  - `Cr` = `Objects/Creature.cpp`: the respawn path `Cr:915-945` (`AI()->JustRespawned()`; a new AI only with
    `CSTATE_INIT_AI_ON_RESPAWN`; 5 s `SetTempPacified`), `m_respawnDelay = GetRandomRespawnTime()` `Cr:1915`, `SetDeathState`
    `Cr:2149-2215` (the delay, `SPAWN_FLAG_RANDOM_RESPAWN_TIME` and DRRS only by `spawn_flags`, a world boss's respawn time
    saved at death), `Respawn()` `Cr:2321` (a living creature is only re-sent to the clients; a dead one respawns at the next
    tick, its saved time cleared), `MeetsSelectAttackingRequirement` `Cr:2985-3035`, `SelectAttackingTarget` `Cr:3087`, its
    RANDOM case `Cr:3108-3124`; `Creature.h:986` (the default `SELECT_FLAG_NO_TOTEM`), `Creature.h:630-631` (`IsPet`,
    `IsTotem` by subtype), `Creature.h:67,73` (`flags_extra` 2129920 = `CHASE_GEN_NO_BACKING` 0x8000 + `LARGE_AOI` 0x200000).
  - `U` = `Objects/Unit.cpp`: `KilledUnit` called `U:1374`, `JustDied` `U:1429` (no reset at death).
  - `Sp` = `Spells/Spell.cpp`: the global cooldown check of a non-triggered spell `Sp:5640-5650` (`NOT_READY`); a non-triggered
    spell sends `SMSG_SPELL_START` and starts the global cooldown `Sp:3693-3697`, `TriggerGlobalCooldown` `Sp:8479-8503`.
  - `SA` = `Spells/SpellAuras.cpp:6321-6326`: the Mark's leech at 0 mana: the target casts 21058 on itself, triggered, and the
    aura ends. `UAP` = `Spells/UnitAuraProcHandler.cpp:518-519`: Twisted Reflection's proc casts 21064.
  - `SMc` = `ScriptMgr.cpp`: `DoScriptText` `SMc:6366` (a negative id from `script_texts`, a positive one from
    `broadcast_text`); the TALK loader `SMc:716-790` logs "out of range broadcast text id (expected positive value)" for a
    negative id (a red console, so R1 writes positive ids).
  - `SMh` = `ScriptMgr.h`: the commands (TALK 0 `SMh:79`, `datalong` the chat type, `dataint`-`dataint4` random texts
    `SMh:1483-1491`; CAST_SPELL 15; SET_PHASE 44; SET_RESPAWN_DELAY 100; SET_OBJECT_DATA 114; SET_EVENT_TIMER 115
    `SMh:546-552`, `SMh:2209-2220`), the cast flags (`CF_AI_CAST_PATH` 0x4000 `SMh:2525`: the step casts through the AI's
    `DoCastSpellIfCan`), the target types (`TARGET_T_HOSTILE` 1, `TARGET_T_HOSTILE_RANDOM` 4 with Param1 = select flags).
  - `SC` = `Maps/ScriptCommands.cpp`: CAST_SPELL `SC:1161-1260` (`CF_AI_CAST_PATH` -> `DoCastSpellIfCan`; otherwise
    `TryToCast`; a failed cast aborts the script only with the abort flag).
  - `Cnd` = `Conditions.h`: LEVEL 15 (value2 1 = equal or higher), IS_PLAYER 28 (value1 0 a player, 1 a player or
    player-owned), OBJECT_DATA 71, IS_CHARMED 79, AND -1, OR -2.
  - `EAI` = `AI/CreatureEventAI.h`: TIMER_IN_COMBAT 0, AGGRO 4, KILL 5 (players only unless `EFLAG_KILL_ANY_VICTIM` 0x100),
    DEATH 6, SPAWNED 11 (param1 2 = at a respawn only); `EFLAG_REPEATABLE` 0x01, `EFLAG_RANDOM_ACTION` 0x02,
    `EFLAG_CHECK_RESULT` 0x08 (no cooldown on a failed action), `EFLAG_PRECISE` 0x80 (counted on every update);
    `CreatureEventAI.cpp`: `JustRespawned` `:1130` (Reset and the SPAWNED events), `Reset` `:1154`, `EnterEvadeMode` `:1204`,
    `KilledUnit` `:1297-1309`.
  - `Cmd` = `Commands/Commands.cpp`: `.die` `Cmd:2862`, `.damage` `Cmd:2986`, `.npc info` `Cmd:3409`, `.respawn` `Cmd:4979`,
    `.modify mana` `Cmd:7506` (current and max), `.god` `Cmd:14372` (the 1 hp threshold).
- **Rows** (fork/1181dev, read as files):
  - `ctb` = `sql/base/tw_world_creature_template.sql` and `w0510` = `sql/database_updates/world/20260510092659_world.sql:9551`
    (REPLACE, the same values): 12397 'Lord Kazzak', display 12449, level 63, rank 3, health 486610, mana 113480, armor 4211,
    faction 90, scale 2.2, `detection_range` 20, damage 2617-2818, attack power 290, attack time 1800, type 3 (demon), all
    resistances 15, gold 1300000-1820000, `loot_id` 12397, `equipment_id` 12397, `movement_type` 1, `regeneration` 3,
    `mechanic_immune_mask` 2798337883, `flags_extra` 2129920, `spell_list_id` 0, `ai_name` '', `script_name`
    'boss_lord_kazzak'. `w0510:2108`: **63108**, a second 'Lord Kazzak' (attack time 2000, attack power 220, no scale) with
    `ai_name` 'EventAI', no script and no event rows, spawned nowhere (R2).
  - `cre` = `sql/base/tw_world_creature.sql`: guid **156950**, id 12397, map 0, (-12226.8, -2433.57, 1.76505), o 1.69492,
    `spawntimesecsmin` 259200 / `max` 604800 (3-7 days), `movement_type` 2, `spawn_flags` 0. `cm` =
    `tw_world_creature_movement.sql` 156950: 20 points, a loop of about 516 yd (point 1 the spawn; waits 40 s at point 6
    (-12105.1, -2514.27), 60 s at point 15 (-12282.3, -2570.56), 90 s at point 20 (-12260.2, -2442.24)); no movement scripts.
    No `creature_addon`, `game_event_creature`, `game_event_creature_data`, `pool_creature`, `creature_linking` or
    `creature_groups` row names 156950.
  - The neighbours (`cre`, faction 90, all hostile): Dreadlord 8716 (level 62), Felguard Elite 8717 (61), Doomguard Commander
    12396 (61), Manahound 8718 (60). The nearest to point 1 is 84 yd off (Dreadlord 2746), to point 2 62 yd, to point 3 32 yd,
    to point 4 **8 yd** (Dreadlord 3085), to point 6 7 yd (Doomguard 2647), to point 15 6 yd (Manahound 2794).
  - `w0511` = `20260511053220_world.sql:48459+`: `creature_loot_template` 12397 (two groups of five items at 20 %, 17111
    17112 17113 18204 18543 18544 18546 19133 19134 19135, and 12662 at 62.65 %, among others); `w0511:215057+` the copy's.
  - `stx` = `tw_world_script_texts.sql` (no update touches them; sound 0, language 0, emote 0): -1000147 "I remember well the
    sting of defeat at the conclusion of the Third War. I have waited far too long for my revenge. Now the shadow of the Legion
    falls over this world. It is only a matter of time until all of your failed creation... is undone." (yell); -1000148 "The
    Legion will conquer all!"; -1000149 "All mortals will perish!"; -1000159 "For the Legion! For Kil'Jaeden!"; -1000150 "All
    life must be eradicated!"; -1000151 "I'll rip the flesh from your bones!"; -1000161 "Kazzak is Supreme!"; -1000160 "Your
    own strength feeds me!"; -1000155 "The Legion... will never... fall." (all yells); **-1000156 "REUSE ME", type 0 (say)**;
    -1000157, -1000158, -1000152..-1000154 unused.
  - `bt` = `tw_world_broadcast_text.sql`: 8461 "Your own strength feeds me, $n!" (say), 8650 "For the Legion! For Kil'Jaeden!"
    (say), 8651 "Kazzak is supreme!" (say, a lower-case s); 1191 and 10645 "%s goes into a frenzy!" (chat type 2, emote). None
    equals every C++ text; R1 adds its own rows.
  - `st` = `tw_world_spell_template.sql` (the only dated update near them, `20260614124739_world.sql`, sets bonus
    coefficients): 21341 Shadow Bolt Volley (638-862 shadow, an area around the caster, radius index 12, instant, start
    category 133 with no global cooldown of its own); 16044 Cleave (on the next swing, weapon damage +50, chains to 10);
    8078 Thunderclap (24-26 nature and a slow, radius index 13, instant, **start category 133 for 1500 ms**: it blocks the
    volley 1.5 s); 22709 Void Bolt (2770-3222 shadow with `spell_effect_mod` "VOIDBOLT Kazzak", **castingTimeIndex 15**, a
    cast bar, range index 6); 21056 Mark of Kazzak (a curse, 250 mana leech a second, duration index 3); 21058 its explosion
    (4000 shadow to friends around the marked player, radius index 18); 21054 Capture Soul (a 70000 self heal); 21063 Twisted
    Reflection (magic, a dummy aura that procs, duration index 22); 21064 its heal (25000 to the attacker, Kazzak); 21340
    Frenzy (unused). The yards and seconds of the radius, duration and cast-time indexes are from memory of the 1.12 tables
    (about 100 yd for the volley, 10 yd for Thunderclap, 15 yd for the explosion, 60 s for the Mark): unverified (6.3). The
    Void Bolt bar is called **t** below.
  - Base tables cited by name: `game_event`, `game_event_creature`, `game_event_creature_data`, `pool_creature`,
    `creature_ai_events`, `creature_ai_scripts`, `creature_spells`, `conditions`, `generic_scripts`, `gossip_menu`, `npc_text`,
    `quest_template`, `creature_questrelation`, `creature_involvedrelation` (none names 12397, 156950 or 63108).
- **Old cards:** trt `Claude outputs/karty/test/*.toml` and every `test-cases/**` card on fork/tc/cards-new-way (section 2).

## 1. Inventory

### 1.1 Units, spells, texts (map 0)

| Unit / object | Id | Where | Role |
|---|---|---|---|
| Lord Kazzak | 12397, guid 156950 | (-12226.8, -2433.57, 1.77), a 20-point path (`cre`, `cm`) | the boss, `script_name` 'boss_lord_kazzak' |
| Lord Kazzak (copy) | 63108 | nowhere | an orphan EventAI template (R2) |
| (the spirit) | none | none | `boss_spirit_lordkazzakAI`, unregistered (SP1) |
| Shadow Bolt Volley | 21341 | self, area | shadow, the 1 s enraged cadence |
| Cleave | 16044 | the victim, next swing | physical |
| Thunderclap | 8078 | around the boss | nature + slow; a 1.5 s global cooldown |
| Void Bolt | 22709 | the victim, a cast bar | shadow |
| Mark of Kazzak | 21056 / 21058 | a random mana player / the explosion at 0 mana | mana leech, 4000 shadow around him |
| Twisted Reflection | 21063 / 21064 | a random attacker / the proc heal | heals Kazzak 25000 per proc |
| Capture Soul | 21054 | self, at a kill | a 70000 heal |
| Texts | -1000147 ... -1000161 | `stx` | 9 yells and the "REUSE ME" say |

### 1.2 The way in

The boss walks its 20-point path (`cm`) in the open south-west of the Blasted Lands; `.go creature 156950` lands a GM at its
live spot. The path runs through the demon camps: points 4, 6 and 15 have a hostile demon within 8 yd, and the boss waits 40 s
at point 6 and 60 s at point 15. Points 1-2 (the spawn and the first leg) are clear for 62 yd or more. The card therefore puts
the boss at its spawn by a GM kill and `.respawn` (the Kill and Respawn steps, judged themselves) and fights on the north side
of point 1, the stand about 28 yd north of the spawn (80 yd from the nearest demon). A level 60 is pulled from about 23 yd by a
level 63 boss (`detection_range` 20): One walks in GM off. After a respawn the boss walks on toward point 2 at once (5 s
pacified, not rooted), so each pull comes within about 10 s of the respawn or of the evade (7.5).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); "Script not found" for `boss_lord_kazzak` | the world log at start: a log read for the lab (6.8) | M | n/a | none |
| W2 | the AI class tells the worlds apart | the script's AI (`bk:333-336`) | rows today: the default melee AI (`ai_name` ''); after R1: EventAI | Setup: `.npc aiinfo` on the boss, recorded, and a premise per world: the script name on i1 / i2 / w2, not it on i3 / w1 | M | D12 | kz-kazzak |
| W3 | the module unloaded while running | the AI stays on the live boss until it is reloaded | the rows from the next load | none: `module unload` is a console command | U | D13 | none |
| W4 | one registered name; the second struct is dead code | `bk:110`, `bk:316-324`, `bk:330-343` | n/a | none: reading | E | n/a | none |

### 1.4 The spirit, "SP"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SP1 | `boss_spirit_lordkazzakAI` and `GetAI_boss_spirit_lordkazzak`: its registration is commented out, so no script name reaches it: **dead code** | `bk:316-324`, `bk:337-342` | n/a | none: reading (item 8) | E | n/a | none |
| SP2 | what it would change: every behaviour of the boss, plus a home position saved at the end of each point movement (an evade would walk it back to where a script last moved it, not to its spawn) | `bk:318-322` | n/a | none: unreachable | E | n/a | none |
| SP3 | how it would come into the world: nothing. No `creature_template` names `boss_spirit_lord_kazzak` (a `git grep` of the line finds only `bk:339`), no "spirit" Kazzak template exists, nothing summons one | `bk:339` | `ctb`, `w0510` | none: data | E | n/a | none |

### 1.5 The words, "A"

The chat recorder (5.1) reads `CHAT_MSG_MONSTER_YELL`, `CHAT_MSG_MONSTER_SAY` and `CHAT_MSG_MONSTER_EMOTE` from "Lord
Kazzak". The texts as the client shows them are benilla, unverified, until a first C++ run records them (7.1).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| A1 | the intro yell at a respawn (not at the first load: a grid load creates, it does not respawn) | `bk:140-143`, `Cr:915-945` | none (R1: SPAWNED 11 param1 2, TALK 5502501 yell) | Respawn: the intro yell ("I remember well the sting of defeat ...") in r..r+3 | M | D2 | kz-kazzak |
| A2 | one of three aggro yells at every aggro | `bk:145-165` | none (R1: AGGRO 4, TALK 5502502 / 5502503 / 5502504 at random) | Reset pull and Soul: one of "The Legion will conquer all!", "All mortals will perish!", "For the Legion! For Kil'Jaeden!" in p1-0.5..p1+2 and in p2-0.5..p2+2 | M | D2 | kz-kazzak |
| A3 | the kill yell "Your own strength feeds me!" at a counted kill, even when Capture Soul fails | `bk:203-205` | none (R1: TALK 5502508 after the cast, no abort flag) | Soul: the yell in d-0.5..d+2 | M | D2, D15 | kz-kazzak |
| A4 | the death yell "The Legion... will never... fall." | `bk:208-211` | none (R1: DEATH 6, TALK 5502509) | Kill: the yell in k-0.5..k+2 | M | D2 | kz-kazzak |
| A5 | one of three supreme yells at the first enrage | `bk:274-290` | none (R1: in the enrage script, under OBJECT_DATA 0) | Fight: one of "All life must be eradicated!", "I'll rip the flesh from your bones!", "Kazzak is Supreme!" in a+179..a+181.5; none in a+3..a+177 (a forbid ending on a `gps_probe`) | M | D2 | kz-kazzak |
| A6 | the frenzy text at every enrage expiry (180 s, then every 600 s): today the row -1000156 "REUSE ME", a say | `bk:270`, `stx` | none (R1: TALK, the text DECISIONS 3) | Fight: any Kazzak say or emote in a+179..a+181.5 is **recorded, not judged** (item 2) | U | D5 | none |
| A7 | the unused texts (RAND1, RAND2, KILL1-3) | `bk:31-60` | n/a | none: reading | E | n/a | none |

### 1.6 The fight, "F"

Times are from mark `a`, the boss's attack on One at the Fight's pull (5.1), with a fresh boss (its evade at the Soul step ran
`Reset`, B1). A C++ timer `T` fires on the first update after `T` ms of updates with a victim; R1 copies each with an
`EFLAG_PRECISE` EventAI timer, counted on every update too. Upper edges carry +1.5 s (an update and a rows spell-list tick of
1.25-1.35 s, if the builder picks a spell list instead, DECISIONS 6); lower edges -1 s.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| F1 | Shadow Bolt Volley 21341, self, first at 8-12 s, then every 4-6 s | `bk:219-229`, `st` | none (R1 5502533: TIMER_IN_COMBAT 8000/12000/4000/6000, CAST_SPELL 21341 self, plain path, no `EFLAG_CHECK_RESULT`) | Fight: no wire `spell 21341 by 12397` in a..a+7; 12 or more lines in a+7..a+179; no two consecutive lines in a+7..a+179 less than 3.9 s apart | M | D1 | kz-kazzak |
| F2 | a volley due during a Void Bolt bar (`DoCast` returns) or within 1.5 s after a Thunderclap (`NOT_READY`) is lost, its timer re-armed anyway | `bk:221-227`, `CAI:354-360`, `Sp:5640-5650`, `st` | R1: the plain path fails the same way and the event re-arms (no `EFLAG_CHECK_RESULT`) | none: not forced; F1's count and floor hold any loss (item 3) | E | D7 | none |
| F3 | the enraged volley: from the first volley after 180 s, every 1 s | `bk:227`, `bk:274-283` | none (R1: SET_OBJECT_DATA 0 = 1 at the enrage; the volley script ends with SET_EVENT_TIMER on its own event to 1000 under OBJECT_DATA 0 = 1) | Fight: 4 or more volley lines in a+180..a+196, two consecutive ones 0.8..1.6 s apart at least once | M | D1, D9 | kz-kazzak |
| F4 | Cleave 16044 on the victim at 3 s, then 7-10 s; retried on every update while it fails | `bk:231-238`, `CAI:128` | none (R1 5502534: 3000/3000/7000/10000, `EFLAG_CHECK_RESULT`, `CF_AI_CAST_PATH`, target 1) | Fight: wire `spell 16044 by 12397` first in a+3..a+6.5 (it lands on the next swing, up to 1.8 s on); 12 or more in a+3..a+179; no two consecutive lines less than 5 s apart | M | D1, D8 | kz-kazzak |
| F5 | Thunderclap 8078 at 4-8 s, then 7.5-12 s | `bk:240-247`, `st` | none (R1 5502535: 4000/8000/7500/12000, the same layout) | Fight: wire `spell 8078 by 12397` first in a+4..a+9.5; 12 or more in a+4..a+179; no two consecutive less than 7 s apart | M | D1, D8 | kz-kazzak |
| F6 | Void Bolt 22709 on the victim at 10 s, then 9-12 s after each start (a cast bar t) | `bk:249-256`, `st` | none (R1 5502536: 10000/10000/9000/12000, the same layout) | Fight: wire `spell 22709 by 12397` (the start) first in a+9..a+11.5; 13 or more in a+9..a+179; every gap 8.9..13.5 s | M | D1, D8 | kz-kazzak |
| F7 | Mark of Kazzak 21056 at 10 s, then every 10 s, on a random threat-list player with mana (alone: One); it waits for the Void Bolt bar that starts on the same update | `bk:258-266`, `Cr:2985-3035`, `st` | none (R1 5502537: 10000/10000/10000/10000, target 4, Param1 `SELECT_FLAG_PLAYER` + `SELECT_FLAG_POWER_MANA`) | Fight: wire `spell 21056 by 12397` first in a+9..a+15.5; every gap 9.9..15.5 s; `.list auras` on One at a+17 "id: 21056 "; `UnitMana('player')` (sampled every 1 s from a+8) falls by 600 or more over some 3 s in a+10..a+28 | M | D1, D6 | kz-kazzak |
| F8 | the Mark's explosion: at 0 mana the marked player casts 21058 on himself (4000 shadow to friends around him) and the aura ends | `SA:6321-6326`, `st` | follows F7 (core, the same on both) | Fight: `UnitMana('player')` at 100 or less at some sample in a+20..a+32; wire `spell 21058` by One in a+20..a+33 (the line's form a lab point, 7.2) | M | D1 | kz-kazzak |
| F9 | no mana player on the threat list: the Mark is retried on every update, its timer left expired | `bk:258-266`, `CAI:128` | R1: target type 4 finds none, the action fails, `EFLAG_CHECK_RESULT` retries | none: needs a party without mana (DECISIONS 2) | U | D8 | none |
| F10 | Twisted Reflection 21063 at 12 s, then 15 s, on a random attacker (the tank and pets too) | `bk:296-304`, `Creature.h:986` | none (R1 5502538: 12000/12000/15000/15000, target 4, Param1 `SELECT_FLAG_NO_TOTEM`) | Fight: wire `spell 21063 by 12397` first in a+11..a+15.5; every gap 14.9..20.5 s; 9 or more in a+11..a+179; `.list auras` on One at a+17 "id: 21063 " | M | D1, D10 | kz-kazzak |
| F11 | Twisted Reflection's proc: 21064 heals Kazzak 25000 when the marked player deals damage | `UAP:518-519`, `st` | core, the same on both | none: a triggered proc, and it would blur the Soul's heal read (the Soul pull deals no player damage) | U | equal | none |
| F12 | Cleave, Thunderclap, Void Bolt, the Mark and the Reflection wait out a Void Bolt bar (retried on every update) | `CAI:128` | R1: `EFLAG_CHECK_RESULT` with `CF_AI_CAST_PATH`, precise | none: the upper edges and the floors of F4-F7, F10 hold the wait | E | D8 | none |
| F13 | melee | `bk:306` | the default AI melee | Fight: wire `attack start by 12397 on player` (mark a); melee itself is not on the wire | E | equal | none |
| F14 | the enrage timer: fires at 180 s, then every 600 s (the text again; the volley stays at 1 s) | `bk:268-294` | none (R1 5502539: 180000/180000/600000/600000) | none for the 600 s repeat: a 13-minute fight; the first expiry is A5 / F3 | U | D1 | none |
| F15 | the timers count only while the boss has a victim | `bk:215-217` | R1: TIMER_IN_COMBAT | none: reading | E | equal | none |

### 1.7 The kills, the death and the life, "K", "B"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| K1 | Capture Soul 21054 (70000 self heal) when it kills a player of level 50+ | `bk:171-185`, `bk:203`, `st` | none (R1 5502540: KILL 5 under 5502521, CAST_SPELL 21054 self, `CF_AI_CAST_PATH`) | Soul: wire `spell 21054 by 12397` in d-0.5..d+1.5; the boss's health (per cent) at d+0.5 between h0+12 and h0+17 (the heal is 14.4 %) | M | D3 | kz-kazzak |
| K2 | the kill yell comes even if the cast fails (casting a Void Bolt bar at the kill) | `bk:203-205` | R1: TALK after the CAST step, no abort flag | none: the Soul's death falls before the first Void Bolt (a forbid holds it) | E | D15 | none |
| K3 | a pet, guardian or totem of level 50+ counts; a charmed creature or any other unit does not | `bk:187-196`, `Creature.h:630-631` | none (R1 5502541: KILL with `EFLAG_KILL_ANY_VICTIM` under 5502525: not a player, player-owned, not charmed, level 50+) | none: no pet class in the party (DECISIONS 2) | U | D6 | none |
| K4 | a victim below level 50 gets no Capture Soul | `bk:181-183`, `bk:194-195` | R1: LEVEL 15 value1 50 value2 1 | none: every lab character is 60 | U | D3 | none |
| K5 | the death: "Lord Kazzak dies." once; the respawn delay from the spawn row, 3-7 days, saved for a world boss | `bk:208-211` (no override), `Cr:1915`, `Cr:2149-2215` | the same spawn row on both | Kill: exactly one "Lord Kazzak dies." line in k..k+3; `.npc info` on the corpse at k+2: the delay between 3 and 7 days (the line's form, 7.3) | M | D11 | kz-kazzak |
| K6 | no DRRS, no random spread flag | `Cr:2149-2215` | `spawn_flags` 0 on 156950 | none: data | E | D11 | none |
| B1 | an evade runs `Reset`: every timer fresh, `Mode_Enrage` false, `first_aggro` true | `SAI:88-106`, `bk:127-138` | R1: the EventAI evade re-arms its events at the next combat; OBJECT_DATA 0 set to 0 by the AGGRO script | none: the Fight's windows from `a` rely on it (the Soul's evade); reading | E | equal | none |
| B2 | a respawn does **not** run `Reset`: after a death in a fight the next life keeps that fight's timers and enrage (a fresh pull can open with the 1 s volley, no supreme yell, the enrage already spent) | `bk:140-143`, `SAI:108-112`, `Cr:915-945` | R1: the EventAI respawn resets (`CreatureEventAI.cpp:1130`) | none: not played; the card's Reset pull absorbs it (item 1) | U | D4 | none |
| B3 | a grid load makes a new AI: the constructor's `Reset()` | `bk:112-115` | R1: a new EventAI, fresh | none: reading (`LARGE_AOI` is not an active object, 6.8) | E | equal | none |

### 1.8 The spawn, the data and the event, "S", "G"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| S1 | the spawn 156950 and its 20-point path | not the module's | `cre`, `cm` | Setup premises: alive, not in combat, `.npc info` "Entry: 12397", "Faction: 90" | E | equal | none |
| S2 | the template: 486610 hp, 113480 mana, level 63, faction 90, immunities, `script_name` | not the module's | `ctb`, `w0510:9551` | none: data | E | equal | none |
| S3 | the loot (12397) | not the module's | `w0511` | none: `.die` (`Cmd:2862`) | E | equal | none |
| S4 | the copy 63108 | not the module's | `w0510:2108`, spawned nowhere | none: reading (R2) | E | equal | none |
| S5 | no EventAI row for 12397 or 63108 | none | `creature_ai_events` | none: reading | E | equal | none |
| G1 | no `game_event` hangs on the boss: no event, pool or linking row, no `GameEventScript` | none | `game_event*`, `pool_creature` (none for 156950) | none: reading | E | equal | none |

**The event in the lab** (the brief's questions): nothing starts or stops this "event": it is a spawned world boss with no
`game_event` tie, so no card starts or stops one, and no time window can switch it during a run. If it is "running" it is the
boss alive on its path; the card's premise is "alive and not in combat" (a dead boss is respawned by `.respawn` in the Setup,
FALLBACK). A stop in the middle of a card cannot happen. What the card leaves: the Kill sets the 3-7 day delay and the Respawn
clears it at once (`Cr:2321`); the Restore ends the Fight by an evade (`.gm on`), so the boss walks home with fresh timers and
goes on along its path. Nothing is left running: no event, no summon, no item, no quest.

### 1.9 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the fight's seven abilities and the enrage | volley, cleave, thunderclap, void bolt, mark, reflection, the 180 s enrage | a plain melee boss | **rows wrong** (R1) | F1, F3-F8, F10 |
| D2 | the yells | intro, aggro, kill, death, supreme | none | **rows wrong** (R1) | A1-A5 |
| D3 | Capture Soul at a kill | 21054 and the yell | nothing | **rows wrong** (R1) | K1 |
| D4 | the state after a death | kept: no `Reset` at the respawn (item 1) | R1: fresh (the EventAI resets at a respawn) | **module wrong** (item 1; DECISIONS 4): the rows cannot keep a dead boss's timers (`EFLAG_TIMER_COMBAT_KEEP` is fresh again at death) and should not | B2 (U) |
| D5 | the frenzy text | "REUSE ME", a say, at every enrage expiry | R1: the fixed text (DECISIONS 3) | **module wrong** (item 2) | A6 (U) |
| D6 | which creature victims count | `IsPet() \|\| IsTotem()` by subtype, any owner (`Creature.h:630-631`) | R1: not a player, player-owned (IS_PLAYER 1), not charmed (IS_CHARMED reversed) | **open** (DECISIONS 5): equal for every pet, guardian, totem and charmed creature a player has; differs for a pet or guardian a **creature** owns (C++ counts it, R1 not) and for a player-owned unit of another subtype (none known). The exact core request: "CONDITION_IS_PLAYER value1 2 = the target is a creature of subtype pet or totem (`IsPet() \|\| IsTotem()`), any owner" | K3 (U) |
| D7 | a lost volley | dropped, timer re-armed (`DoCast`) | R1: the same (plain path, no `EFLAG_CHECK_RESULT`) | **equal on both** by R1's layout | F1, F2 |
| D8 | a failed cast of the others | retried on every update (`DoCastSpellIfCan`, re-arm on `CAST_OK`) | R1: `EFLAG_CHECK_RESULT`, `CF_AI_CAST_PATH`, `EFLAG_PRECISE` | **equal on both** by R1's layout | F4-F7, F9, F12 |
| D9 | the first enraged volley | at the pending 4-6 s timer's end, then 1 s | R1: the same (the volley's own SET_EVENT_TIMER under OBJECT_DATA) | **equal on both** by R1's layout, provided the step runs after the event's own re-arm (the builder proves it; if not, the exact core request: "SET_EVENT_TIMER on the running event wins over its re-arm") | F3 |
| D10 | the reflection's target | any attacker, the tank too (against `bk:88`) | R1: target 4 with `SELECT_FLAG_NO_TOTEM` | **equal on both** (item 4 is a design note) | F10 |
| D11 | the respawn delay | the spawn's 259200-604800 s | the same row | **equal on both** | K5, K6 |
| D12 | the rows on a C++ world | the script's AI | R1's EventAI rows inert (1.10) | **equal on both** by design | W2 |
| D13 | the module unloaded at run time | the live AI until a reload | the rows from the next load | **equal on both** by design | W3 (U) |
| D14 | the text source | `script_texts` (negative ids, `SMc:6366`) | R1: `broadcast_text` 5502501-5502509 with the same strings, chat type by TALK's `datalong` | **equal on both** (same text, type, language; no sound on either) | A1-A5 |
| D15 | the kill yell when the cast fails | the yell anyway | R1: TALK after a CAST step with no abort flag | **equal on both** by R1's layout | A3, K2 |

### 1.10 Under the loaded module (what the rows do on a C++ world)

| Rows (R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` 'EventAI' on 12397 | no | the registered script wins in the AI selector; `ai_name` is read only without one |
| R1's `creature_ai_events` and `creature_ai_scripts` | no | read only by the EventAI, which the boss does not get |
| R1's `conditions` and `broadcast_text` | no | read only by R1's scripts |

Verdict: nothing doubles; R1 needs no "the C++ runs" gate. Unloading the module (or `Enable = 0`) hands the boss to R1's
EventAI at its next load.

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (the flat cards) and every `test-cases/**` card on fork/tc/cards-new-way for
Kazzak, boss_lord_kazzak, the ids 12397, 156950, 63108, and the spells 21341, 16044, 8078, 22709, 21056, 21058, 21054, 21063.
The Blasted-Lands sheet and cards (`test-cases/Blasted-Lands/`) never name the boss.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| `ar14.toml`, `ar14-plain-waits-b115.toml`, `ar14-pre-b115.toml` (flat, and their copies in `test-cases/Scarlet-Citadel/_dungeon/`) | Mariella, Scarlet Citadel | keep (overlap note) | they share 21341 Shadow Bolt Volley; nothing of this module |
| `test-cases/Pompa/Avatar/po-avatar/card.toml` | the Avatar of Pompa | keep (overlap note) | it shares 16044, 8078 and 21054 and the same level-50 kill gate; another module |

No card names 12397, 156950 or 63108 (a "12397" in `d6-wip/ug-rows/README.md` is a hash substring). The other modules that
cast these spells (`mod-wboss-turtlhu`: 21341, 22709; `mod-zone-ashenvale`: 8078) are overlap notes only. Nothing to rewrite
or delete.

## 3. Gap classes (every E and U line)

- **E** (19): W4, SP1-SP3 (reading), A7, F2, F12, F13, F15, K2, K6, B1, B3 (reading), S1-S5 (data), G1 (the event machinery).
- **U** (8):
  - W3: `module unload` is a console command.
  - A6: the frenzy text is module defect 2: recorded, not judged.
  - F9: the Mark without a mana target needs a party with no mana (DECISIONS 2).
  - F11: the reflection's proc heal is triggered and blurs the heal read.
  - F14: the 600 s repeat needs a 13-minute fight.
  - K3: a pet or totem kill needs a pet class (DECISIONS 2).
  - K4: a victim below level 50: every lab character is 60.
  - B2: the stale state after a death is module defect 1; the card's Reset pull absorbs it.
- **M without a card** (1): W1, a log read for the lab (6.8).

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Paladin, Alliance (4.1). Alone, One
  is the whole threat list: the tank, the Mark's mana target and the reflection's target at once.
- **Survival:** `.god on` (the 1 hp threshold, `Cmd:14372`) and `.modify hp 500000` (it sets health and max) before each fight
  and again at a+60 and a+120: the boss's melee, cleave, void bolt and the 1 s volley take about 2000 a second. One dies on
  purpose twice (the Reset pull and the Soul): `.god off` and `.modify hp 800`, so the boss's next hit kills him; the dead
  client sends no SAY, so `.revive` goes by whisper to himself (`SendChatMessage('.revive', 'WHISPER', nil,
  UnitName('player'))`), then `.modify hp 500000` and `.god on`.
- **Mana:** `.modify mana 3000 3000` (`Cmd:7506`, current and max) before the Fight, so the Mark drains One in about 12 s
  (F8); the Restore puts One's own max back.
- **No fire or frost spell is needed**: the module has no `SpellHit` and no reaction to any school.
- GM only for the setup and the reads: `.gm on/off`, `.god on/off`, `.modify hp`, `.modify mana`, `.go creature`, `.go xyz`,
  `.npc info`, `.npc aiinfo`, `.list auras`, `.gps`, `.damage` (the Soul's health gap), `.die` (the Kill: 486610 hp),
  `.respawn`, `.revive`. The walk in, the pulls and the Fight's attack are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction | For One (Alliance) | For a Horde lead |
|---|---|---|---|---|
| Lord Kazzak 12397 | the boss | 90 (demon) | hostile | hostile |
| the camp demons 8716, 8717, 8718, 12396 | not the module's | 90 | hostile | hostile |

Lead faction: **One** (Alliance). The boss is hostile to both factions: neutral content, so One by default; the module has no
faction branch, so no Horde card.

## 5. Card plan (1 card)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| kz-kazzak | `Kazzak` | One | i1 / i2 / w2 | i3 / w1 | Setup; Reset pull; Kill; Respawn; Soul; Fight; Restore | W2, A1-A5, F1, F3-F8, F10, K1, K5 | about 5 min |

One card for both modes: no `-cpp` twin. The world proof is W2 (`.npc aiinfo`). Every clause expects the C++ value; the checks
the rows do not meet today carry a per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is
green). No check reads a module defect of 8.2 (A6 is recorded only; B2 is absorbed by the Reset pull).

Expected:
- C++: green.
- Rows today: the pulls, the Kill's "dies" line and respawn delay (K5) and the forbids are green (the default AI attacks, the
  spawn row is the same); every word, ability and Capture Soul check is red, expect-failed on i3 / w1 by R1. After R1: green.

**Split across worlds:** yes. The card is one file run on a C++ world and on a rows world; the runs share nothing. **Within one
world:** the boss is unique: the card is "not with" any other card that fights 156950 (none exists). **No cut into sub-cards**
(memory "Split cards for the lab"): the Fight needs a fresh boss, which only an evade gives (B1, B2), so a separate fight card
would repeat the Kill, Respawn and a death pull (about 1.5 min) before its 3.3 min fight; the default is one card (DECISIONS 1).

### 5.1 Card spec

Build it with a generator `test-cases/Lord-Kazzak/kz_cards.py` that copies, as they stand, the `.list auras` read
`self_auras` / `ult_has` of `test-cases/Stratholme/st_cards.py`, the chat recorder of `test-cases/Arathi-Highlands/ah_cards.py`
(with `CHAT_MSG_MONSTER_SAY` and `CHAT_MSG_MONSTER_EMOTE` in its event list), the `gps_probe` of
`test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait), the death poll, the
whispered `.revive` and the per-cent health samples of `test-cases/Pompa/po_cards.py` (as its review fixed them), and the wire
reads (`attack start by`, `spell ... by`, `target <entry> -> player`) of the newer dungeon generators.

The card's `[card]`:
- `dungeon = "Lord-Kazzak"`, `family = "kz"`, `suites = ["Lord-Kazzak"]`, `covers = ["modules/mod-wboss-lord-kazzak/"]`;
- `depends` = `core:modules/mod-wboss-lord-kazzak/`, the rows update `rows:<stamp of kz-rows>` (once R1 has its dated update),
  and `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on
  i3 / w1) and the line `Lead faction: One (Alliance): the boss is a demon, hostile to both factions`;
- `trash` = the camp demons 8716, 8717, 8718, 12396 (open check 6.6), with the pulls' forbid on any other attacker.

Quotes cite the row ids. English text. No task ids in code comments.

Rules the card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature 156950`, wait 8 s; the boss
  targeted by name (a frame late, then re-read); premises by `.npc info`; then the Kill and Respawn put the boss at its spawn,
  on open ground. `.gm off`, then **2 s before any `seen` / `gone` check** (a GM is sent objects a player is not).
- **No `.event start`**: nothing hangs on a game event (G1).
- **benilla is the client**: every yell, "Lord Kazzak dies." and the `.npc info` respawn line as the client shows them are
  assumptions until a first run records them; every quote says "benilla, unverified" until then (7.1).
- **The fight clock** is stamped in the client at the pull itself: `PLAYER_REGEN_DISABLED` in the watcher frame, armed before
  each pull; the fallback (the wire `attack start` time) is logged and a forbid on "clock fallback" makes it red.
- **A chat forbid needs a chat line in its window**: every step with a chat forbid ends with a `gps_probe` before its last mark.
  Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce**: the yells and the spells never come on a rows world today; every
  window is a clock window from its mark. The only `wait_for`s are the pulls' `attack start by 12397 on player`, which both
  modes produce (the default AI attacks).
- **Face the boss before the swing** (the Fight's `AttackTarget()` follows a face).
- **A respawned boss appears at its spawn**: the Respawn step hops there (`.go creature 156950` again) before reading it.
- **Played where a player can**: the walk in, the pulls, the Fight's attack; GM only for god mode, the health and mana pools,
  the reads, the deaths of One, the kill (`.die`) and the Restore.
- **Every window hangs on a mark set by the act and ends inside its step.** The `.list auras` and `.modify hp` reads sit off
  every judged first-cast window.
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors redden `forbid_err`; the Blasted Lands are map 0).

The card (played by One, 4.1):
- **kz-kazzak** (guid 156950). Lead faction: One (Alliance), because the boss is a demon, hostile to both factions.
  - Setup: `.gm on`, `.god on`; `.go creature 156950`, wait 8 s; `TargetByName('Lord Kazzak')`: if dead, `.respawn`, wait 3 s
    and hop again (FALLBACK); premises: alive, not in combat (`UnitAffectingCombat('target')` nil), `.npc info` "Entry: 12397"
    and "Faction: 90"; `.npc aiinfo` recorded and its class as the world's premise (W2); One's own max health and mana read;
    the chat recorder and the watcher frame armed. `forbid_err` from Setup.
  - Kill (A4, K5; mark `k`): `TargetByName('Lord Kazzak')`; `.die` (mark `k`). Checks: the death yell "The Legion... will
    never... fall." in k-0.5..k+2 (A4; `expect_fail` i3 / w1: R1); exactly one "Lord Kazzak dies." line in k..k+3 (count the
    "dies" lines); `.npc info` on the corpse at k+2: the respawn delay between 3 and 7 days (K5; the line's form, 7.3).
  - Respawn (A1; mark `r`): `.respawn` (mark `r`); the intro yell in r..r+3 (A1; `expect_fail` i3 / w1: R1); `.go creature
    156950` (the spawn), a `gps_probe` (s0); `.go xyz` 28 yd north of s0 (Lua-built; the ground, 7.6); `ClearTarget()`;
    `.gm off`; wait 2 s.
  - Reset pull (A2; marks `p1`): One walks toward s0 (`trt walk`) until `wait_for` wire `attack start by 12397 on player`
    (15 s); its time is `p1`. One aggro yell in p1-0.5..p1+2 (A2; `expect_fail` i3 / w1: R1). Then `.god off`;
    `TargetUnit('player')`, `.modify hp 800`; a Lua poll until `UnitHealth('player') <= 0` (8 s); the whispered `.revive`;
    `.modify hp 500000`; `.god on`; `TargetByName('Lord Kazzak')`; a poll until `UnitAffectingCombat('target')` is nil (the
    evade, at most 15 s). A Capture Soul here is recorded, not judged (a boss with a stale state may be casting, B2). A forbid
    wire `attack start by` or `target <entry> -> player` of any other entry in p1..the evade, ending on a `gps_probe`.
  - Soul (A2, A3, K1; marks `p2`, `d`): `TargetByName('Lord Kazzak')`; One walks to the boss until `wait_for` wire
    `attack start by 12397 on player` (15 s): `p2`. One aggro yell in p2-0.5..p2+2 (A2). At p2+0.5 `.damage 150000` on the
    boss; at p2+1 h0 = 100 * `UnitHealth('target')` / `UnitHealthMax('target')`; `.god off`; `TargetUnit('player')`,
    `.modify hp 800`; `TargetByName('Lord Kazzak')`; the death poll (6 s): `d`. Checks (`expect_fail` i3 / w1: R1): wire
    `spell 21054 by 12397` in d-0.5..d+1.5 (K1); h1 at d+0.5 between h0+12 and h0+17 (K1; FALLBACK, 7.4); the kill yell "Your
    own strength feeds me!" in d-0.5..d+2 (A3); no wire `spell 22709 by 12397` in p2..d (the first Void Bolt comes at p2+10, so
    no bar can refuse the cast). Then the whispered `.revive`; `.modify hp 500000`; `.god on`; `.modify mana 3000 3000`; the
    evade poll (15 s).
  - Fight (A5, F1, F3-F8, F10; mark `a`; every check `expect_fail` i3 / w1: R1): `TargetByName('Lord Kazzak')`; face the boss;
    `AttackTarget()`; `wait_for` wire `attack start by 12397 on player` (15 s); `a` = the watcher frame's
    `PLAYER_REGEN_DISABLED` stamp. The mana sampler logs `UnitMana('player')` every 1 s from a+8 to a+40.
    - F4: `spell 16044 by 12397` first in a+3..a+6.5; 12 or more in a+3..a+179; no consecutive pair under 5 s.
    - F5: `spell 8078 by 12397` first in a+4..a+9.5; 12 or more in a+4..a+179; no consecutive pair under 7 s.
    - F1: no `spell 21341 by 12397` in a..a+7; 12 or more in a+7..a+179; no consecutive pair under 3.9 s in a+7..a+179.
    - F6: `spell 22709 by 12397` first in a+9..a+11.5; 13 or more in a+9..a+179; every gap 8.9..13.5 s.
    - F7: `spell 21056 by 12397` first in a+9..a+15.5; every gap 9.9..15.5 s; `.list auras` on One at a+17 "id: 21056 "; a
      fall of 600 or more mana over 3 s in a+10..a+28.
    - F10: `spell 21063 by 12397` first in a+11..a+15.5; every gap 14.9..20.5 s; 9 or more in a+11..a+179; the a+17 read
      "id: 21063 ".
    - F8: mana at 100 or less at some sample in a+20..a+32; wire `spell 21058` by One in a+20..a+33 (7.2).
    - At a+60 and a+120: `TargetUnit('player')`, `.modify hp 500000`, `TargetByName('Lord Kazzak')`, face, `AttackTarget()`.
    - A5: one supreme yell in a+179..a+181.5; no supreme yell in a+3..a+177 (a forbid ending on a `gps_probe` at a+177).
      Any Kazzak say or emote in a+179..a+181.5 is recorded (A6, not judged).
    - F3: 4 or more volley lines in a+180..a+196, a consecutive pair 0.8..1.6 s apart at least once.
    - A forbid wire `attack start by` or `target <entry> -> player` of any other entry in a..a+196 (the camp, 6.6).
    - Every `.list auras` read is a self read (`TargetUnit('player')` first), then `TargetByName('Lord Kazzak')`, face and
      `AttackTarget()` again.
  - Restore (mark `e` at a+196): `.gm on` (mark `e`); the evade poll (15 s; FALLBACK: `.die`, `.respawn`, which leaves a C++
    boss with this fight's state until its next evade, item 1); `.unaura` 21056, 21063, 8078 on One; `.modify hp` and
    `.modify mana` back to One's own max (read in the Setup); `.god off`. Nothing else to undo (no event, no summon, no item, no
    quest).

## 6. Open checks (the lab, read-only)

Eight points (seven SELECT groups and one log read). Answer per world in the port notes,
then a section 9.x here. Points 1, 2 and 5 decide whether a world can run the card.

1. The templates as each world has them (1.1, 4.1, S2):
   ```sql
   SELECT `entry`, `name`, `level_min`, `rank`, `health_min`, `mana_min`, `faction`, `detection_range`, `loot_id`, `spell_list_id`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (12397, 63108);
   ```
   Expected: as `ctb` / `w0510`: 12397 faction 90, `ai_name` '', 'boss_lord_kazzak'; 63108 'EventAI', no script.
2. The spawn, its respawn state and any event tie (S1, G1, K5):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `movement_type`, `spawn_flags` FROM `creature` WHERE `id` IN (12397, 63108);
   SELECT * FROM `game_event_creature` WHERE `guid` = 156950;
   SELECT * FROM `pool_creature` WHERE `guid` = 156950;
   SELECT * FROM `creature_respawn` WHERE `guid` = 156950;   -- the DB that holds it
   ```
   Expected: one spawn 156950 at (-12226.8, -2433.57, 1.77), 259200 / 604800, movement 2, `spawn_flags` 0; no event or pool
   row; no pending respawn on a world that runs the card.
3. The spells' indexes (1.1, `st`, the windows of F6, F7, F10):
   ```sql
   SELECT `entry`, `name`, `castingTimeIndex`, `durationIndex`, `effectRadiusIndex1`, `rangeIndex`, `startRecoveryCategory`, `startRecoveryTime`, `effectImplicitTargetA1`, `effectImplicitTargetB1` FROM `spell_template` WHERE `entry` IN (21341, 16044, 8078, 22709, 21056, 21058, 21054, 21063, 21064);
   ```
   Expected: as `st`; the length of cast-time index 15 (t, the Void Bolt bar) and the yards and seconds of each index from the
   DBC tables. If t is over 4 s, the first-Mark and first-Reflection windows widen to a+9..a+10+t+1.5 in the generator.
4. The EventAI and R1's block (S5, R1):
   ```sql
   SELECT `id`, `creature_id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` IN (12397, 63108) OR `id` BETWEEN 5502501 AND 5502599;
   SELECT `id` FROM `creature_ai_scripts` WHERE `id` BETWEEN 5502501 AND 5502599;
   SELECT `condition_entry` FROM `conditions` WHERE `condition_entry` BETWEEN 5502501 AND 5502599;
   SELECT `entry` FROM `broadcast_text` WHERE `entry` BETWEEN 5502501 AND 5502599 OR `entry` IN (1191, 10645);
   SELECT `id` FROM `generic_scripts` WHERE `id` BETWEEN 5502501 AND 5502599;
   ```
   Expected today: no row for 12397 or 63108; the block empty in every table; 1191 and 10645 "%s goes into a frenzy!".
5. The configuration of each world (W1): `mod-wboss-lord-kazzak.Enable` in its module conf (1 on i1 / i2 / w2; the module not
   installed or 0 on i3 / w1). A read of the files, no change.
6. What is hostile near the stand and the first two legs (1.2, the forbids):
   ```sql
   SELECT c.`guid`, c.`id`, t.`name`, t.`level_min`, c.`position_x`, c.`position_y`, c.`wander_distance`, c.`movement_type` FROM `creature` c JOIN `creature_template` t ON t.`entry` = c.`id` WHERE c.`map` = 0 AND c.`position_x` BETWEEN -12330 AND -12130 AND c.`position_y` BETWEEN -2560 AND -2370;
   ```
   Expected: the demons of `cre` (the nearest to point 1 at 84 yd); none within 40 yd of the stand.
7. The texts as each world has them (A1-A6, D14):
   ```sql
   SELECT `entry`, `content_default`, `type` FROM `script_texts` WHERE `entry` BETWEEN -1000161 AND -1000147;
   ```
   Expected: as `stx` (-1000156 "REUSE ME", type 0).
8. The startup line per world (W1): the world log after start, `[mod-wboss-lord-kazzak]` "registered" on i1 / i2 / w2; on
   i3 / w1 no such line, and "Script not found ... boss_lord_kazzak" or none. And whether the boss's grid stays loaded with no
   player near (B3: a grid unload makes a new AI; not a card concern).

## 7. Notes for the first runs, lab questions

1. benilla texts: every yell, "Lord Kazzak dies." and the `.npc info` lines are recorded on the first C++ run; the card's
   quotes follow the record.
2. The wire forms: Cleave is a next-swing spell (its line may come only at the swing's go); Void Bolt's line is its start;
   21058 is cast by One on himself, triggered (no start, only the go). If a form never appears on a C++ run, the check reads the
   server trace `spell_go` for that id instead (`crates/trt/src/testrun/trace.rs`), and F8 keeps its mana read alone.
3. The `.npc info` respawn line on a corpse (mangos_string 582, "SpawnTime: Full:..."): its form for 3-7 days is recorded
   first; K5 reads the delay part.
4. The heal read (K1): whether `UnitHealth('target')` stays readable while One is dead, and whether the evade heals the boss at
   once. h1 is read at d+0.5; if the evade has already healed it, the FALLBACK is the wire line alone and the h0+17 upper edge
   is dropped (it shows a reset, not the 14.4 % heal).
5. The pulls' places: after the Respawn the boss walks toward point 2 (29 yd east) at once; each evade sends it back to where
   its fight began, then on along the path. The Soul and the Fight must start before it passes point 3 (32 yd from Dreadlord
   3085); point 4 has one at 8 yd. If a pull comes late, the forbid names the joiner.
6. The stand 28 yd north of the spawn: its ground (z) from the live `.gps`; if it is not open ground, the open side is picked
   from open check 6.
7. `.gm on` as the Restore's evade: whether it drops the boss's threat at once (else the FALLBACK).
8. Health over 196 s: about 2000 a second against 500000, refilled at a+60 and a+120; god mode holds 1 hp in any case.

## 8. Coverage check (Opus)

Independent inventory of the module (2 structs, 1 registered name, 7 hooks, 346 + 22 lines of C++, the README and the conf)
against the world rows on fork/1181dev db121435e and the core AI, spell and script code.

### 8.1 Every row to its card

Read by a card: W2, A1, A2, A3, A4, A5, F1, F3, F4, F5, F6, F7, F8, F10, K1, K5 (kz-kazzak).

No card: M: W1 (log read, 6.8); E: W4, SP1, SP2, SP3, A7, F2, F12, F13, F15, K2, K6, B1, B3, S1, S2, S3, S4, S5, G1; U: W3,
A6, F9, F11, F14, K3, K4, B2.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/kz-module`); none changes what the card judges on its path
(the Reset pull absorbs item 1, A6 is not judged).

1. **Medium.** `bk:140-143`: `JustRespawned` replaces `ScriptedAI::JustRespawned` (`SAI:108-112`) without `Reset()` or
   `ResetCreature()`. After a death in a fight, the next life keeps that fight's timers, `Mode_Enrage` and `first_aggro`: a
   boss killed enraged opens its next fight with the 1 s volley and no supreme yell, and its enrage clock is not restarted.
   Fix: call `Reset()` (or `ScriptedAI::JustRespawned()`) before the intro yell. R1 resets at a respawn already (D4).
2. **Medium.** `bk:270` with `stx` -1000156: the frenzy text is the placeholder "REUSE ME", a say, shown at 180 s and every
   600 s. Fix: the emote "%s goes into a frenzy!" (`broadcast_text` 1191, chat type emote) by its positive id. R1 copies the
   fix (DECISIONS 3).
3. **Low.** `bk:219-229`: the volley uses `DoCast` and re-arms its timer whatever happens, so a volley due during a Void Bolt
   bar or within 1.5 s of a Thunderclap (category 133) is lost; enraged, most volleys near a bar are lost. Fix:
   `DoCastSpellIfCan` and re-arm on `CAST_OK` (R1 then adds `EFLAG_CHECK_RESULT`; DECISIONS 7).
4. **Low (design).** `bk:296-304` against `bk:88`: Twisted Reflection's random pick includes the tank and pets; the comment
   says "other than the player with aggro". Fix, if the comment is the design: `SelectAttackingTarget(ATTACKING_TARGET_RANDOM,
   1)` or a pick that leaves out the victim (R1: `TARGET_T_HOSTILE_RANDOM_NOT_TOP` 5).
5. **Low.** `bk:203-205`: the kill yell comes even when Capture Soul is refused (a Void Bolt bar at the kill). Fix: yell only
   on `CAST_OK`.
6. **Low.** `bk:291-293`: the enrage timer is re-armed at 600000, so the frenzy text repeats every 10 min although nothing more
   changes. Fix: fire it once (with item 2).
7. **Trivial.** `bk:145-165`, `bk:31-98`: `first_aggro` re-sets a value `Reset` already set; unused `SPELL_ENRAGE`,
   `TIME_FOR_ENRAGE`, `SAY_RAND1/2`, KILL1-3; the French notes `bk:94-97` (an evade, an instant repop) describe another core.
   Fix: drop them.
8. **Dead code.** `bk:316-324`, `bk:337-342`: `boss_spirit_lordkazzakAI` and its `GetAI` are compiled but never registered;
   nothing uses the name. Fix: delete them (or register a creature that needs them; none exists).
9. **Doc.** `readme`: a task token in parentheses (no task names in code or docs of the module). Fix: drop it.

No stored pointer: the timers are plain integers; `KilledUnit` uses its victim only inside the call.

- **R1 (high): the rows package `kz-rows`** (ids **5502501-5502599**, checked free: `git grep -E '\b55025[0-9][0-9]\b'` in
  `sql/`, `modules/` and `src/` on fork/1181dev db121435e: no hit; the `test-cases/*/SHEET.md` on fork/tc/cards-new-way name
  no id in the block; no `Claude outputs/d6-wip/` package names one (the nearest: Turtlhu 5502401-5502499, Snowball
  5502301-5502399, Pompa 5502101-5502199, Nerubian Overseer 5502001-5502099); all below 16777215). What it writes:
  - `creature_template` 12397: `ai_name` 'EventAI' (`script_name` kept; inert on a C++ world, 1.10).
  - `broadcast_text` 5502501-5502509 with the `stx` strings (the intro; the three aggro yells; the three supreme yells; the
    kill yell; the death yell), and the frenzy text as DECISIONS 3 says (default: 1191, no new row).
  - `conditions`: 5502521 LEVEL 15 value1 50 value2 1; 5502522 IS_PLAYER 28 value1 0, reversed (not a player); 5502523
    IS_PLAYER 28 value1 1 (a player or player-owned); 5502524 IS_CHARMED 79, reversed; 5502525 AND -1 of 5502521-5502524;
    5502526 OBJECT_DATA 71 index 0 equal 1 (enraged); 5502527 OBJECT_DATA 71 index 0 equal 0.
  - `creature_ai_events` (creature 12397; the timers `EFLAG_REPEATABLE` and `EFLAG_PRECISE`):
    - 5502531 SPAWNED 11 param1 2 -> 5502531: TALK 5502501, yell (A1);
    - 5502532 AGGRO 4 -> 5502532: SET_OBJECT_DATA 114 index 0 = 0; TALK 5502502 / 5502503 / 5502504 at random, yell (A2);
    - 5502533 TIMER_IN_COMBAT 8000/12000/4000/6000 -> 5502533: CAST_SPELL 21341 self (plain path); SET_EVENT_TIMER 115 event
      5502533 ms 1000 under 5502526 (F1, F3);
    - 5502534 TIMER_IN_COMBAT 3000/3000/7000/10000, `EFLAG_CHECK_RESULT` -> 5502534: CAST_SPELL 16044, target 1,
      `CF_AI_CAST_PATH`, abort on failure (F4);
    - 5502535 4000/8000/7500/12000, `EFLAG_CHECK_RESULT` -> CAST_SPELL 8078, target 1, the same flags (F5);
    - 5502536 10000/10000/9000/12000, `EFLAG_CHECK_RESULT` -> CAST_SPELL 22709, target 1, the same flags (F6);
    - 5502537 10000/10000/10000/10000, `EFLAG_CHECK_RESULT` -> CAST_SPELL 21056, target 4 Param1 `SELECT_FLAG_PLAYER` +
      `SELECT_FLAG_POWER_MANA`, the same flags (F7, F9);
    - 5502538 12000/12000/15000/15000, `EFLAG_CHECK_RESULT` -> CAST_SPELL 21063, target 4 Param1 `SELECT_FLAG_NO_TOTEM`, the
      same flags (F10);
    - 5502539 180000/180000/600000/600000 -> 5502539: TALK the frenzy text (DECISIONS 3); TALK 5502505 / 5502506 / 5502507 at
      random, yell, under 5502527; SET_OBJECT_DATA 114 index 0 = 1 (A5, A6, F3, F14);
    - 5502540 KILL 5, repeat 0/0, under 5502521 -> 5502540: CAST_SPELL 21054 self with `CF_AI_CAST_PATH`, no abort; TALK
      5502508, yell (K1, A3);
    - 5502541 KILL 5 with `EFLAG_KILL_ANY_VICTIM` under 5502525 -> 5502540 (K3; D6);
    - 5502542 DEATH 6 -> 5502542: TALK 5502509, yell (A4).
  - Quest scripts: none (the module has no quest). No gossip, so no `npc_text` page. No `generic_scripts`.
  - Every id checked free again by the package's own gate (`scripts/package_gate.py`) before its hand-off; the exact layout of
    each step (the abort flag that lets `EFLAG_CHECK_RESULT` see a refused cast, the condition's target for a KILL event, the
    OBJECT_DATA value layout, the order of SET_EVENT_TIMER against the event's own re-arm, D9) is the builder's, against `SMh`.
  - **What rows cannot express here** and the exact core requests:
    - the creature victims by subtype (D6): "CONDITION_IS_PLAYER value1 2 = the target is a creature of subtype pet or totem
      (`IsPet() || IsTotem()`), any owner";
    - only if the builder's proof of D9 fails: "SET_EVENT_TIMER on the event that is running wins over its own re-arm";
    - the stale state after a death (D4): no request; the module is the one to fix (item 1).
  - Post-check: on a rows world the boss yells, volleys, cleaves, claps, bolts, marks, reflects, enrages at 180 s and captures
    souls on the C++ times; kz-kazzak turns green on i3 / w1 and its R1 `expect_fail`s are lifted.
- **R2 (low, not the module's): the orphan template 63108** (`w0510:2108`): a second Lord Kazzak with `ai_name` 'EventAI' and
  no events, its own loot rows, spawned nowhere. A data clean-up outside this package (DECISIONS 8).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | the yells on no line or the wrong text; F1 on a volley before a+7 or a pair under 3.9 s; F3 on no 1 s pair after a+180; F4-F6, F10 on a late first line or a gap off its range or too few lines; F7 on no mark, no aura or no mana fall; F8 on mana never reaching 0; K1 on no 21054 line or a heal off 12-17 %; K5 on two "dies" lines or a delay off 3-7 days; every rows check today |
| 2. GM-set vs played | (the character: 4.1) played: the walks, the pulls, the attack and the Fight; GM-set: the hops, god mode, the health and mana pools, One's two deaths, `.damage`, the reads, the kill (`.die`), the Restore |
| 3. places a player cannot reach | none: open ground north of the spawn |
| 4. which world | W2: `.npc aiinfo` names the script on a C++ world and not on a rows world (a premise per world) |
| 5. shortcut kills | `.die` on the boss (486610 hp; `JustDied` runs as at a real kill); One's deaths by the boss's own hits |
| 6. anchored windows | every fight window hangs on `a` (the client's combat stamp at the boss's attack); the Kill's on `k`, the Respawn's on `r`, the Soul's on `p2` and `d`; clock windows only, no `wait_for` but the pulls' |
| 7. scaled | none (the real timers; the pools are One's, not the boss's) |
| 8. what the card does not see | the E and U rows (section 3); a pet or totem kill; a party without mana; the stale state after a death (item 1); the 600 s repeat |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on rows today "Script not found" is the start's, before the run |
| 10. staleness | `depends` = `core:modules/mod-wboss-lord-kazzak/`, `rows:<stamp of kz-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop to the boss, the premises, `.god on`; the Kill and Respawn that place the boss are judged steps; no event start |
| 12. the lead's faction | One (Alliance): the boss is hostile to both factions (4.1) |

## DECISIONS (for the reviewer; the default first)

1. One card or two.
   - Default: **one card** `kz-kazzak` (about 5 min).
   - Alternative: `kz-kazzak-words` (Kill, Respawn, Reset pull, Soul) and `kz-kazzak-fight` (its own Kill, Respawn and death
     pull for a fresh boss, then the 196 s Fight).
2. The unplayed victims and targets (F9, K3).
   - Default: One alone; F9 and K3 are U (R1 copies both by reading).
   - Alternative: a Hunter or Warlock lead with a pet (K3: the pet killed by the boss) and a Warrior or Rogue (F9: no mana).
3. The frenzy text (A6, D5, item 2).
   - Default: fix the module to `broadcast_text` 1191 "%s goes into a frenzy!" as an emote; R1 uses 1191 too; A6 turns M.
   - Alternative: keep "REUSE ME" as a say; R1 adds 5502510 "REUSE ME" (say) to stay equal; A6 stays recorded only.
4. The state after a death (B2, D4, item 1).
   - Default: fix the module (`Reset()` in `JustRespawned`); R1 already resets.
   - Alternative: keep the C++; D4 stays module wrong and the rows stay fresh (they cannot copy it).
5. Which creature victims count (D6).
   - Default: open; R1 uses the four-part AND (not a player, player-owned, not charmed, level 50+); the core request
     (IS_PLAYER value1 2) is filed only if a creature-owned pet or another player-owned subtype is ever seen fighting the boss.
   - Alternative: file the core request now and R1 uses it.
6. The rows timers.
   - Default: precise EventAI timers (equal to the C++ within one update).
   - Alternative: a spell list for the volley, Cleave and Thunderclap (ticks of 1.25-1.35 s; the windows hold it).
7. The lost volleys (F2, item 3).
   - Default: keep the C++ as it is; R1 copies it (no `EFLAG_CHECK_RESULT` on the volley).
   - Alternative: fix the module (`DoCastSpellIfCan`, re-arm on `CAST_OK`) and R1 adds `EFLAG_CHECK_RESULT` in the same
     package.
8. R2 (the copy 63108).
   - Default: leave it (not the module's); noted here only.
   - Alternative: a data clean-up outside this package.
9. Module defects 1-9.
   - Default: items 1 and 2 (medium) fixed on `fix/kz-module`, R1 copying the fixed behaviour; items 3-9 notes.
   - Alternative: fix all; each behaviour change copied into R1 in the same package.

## Counts

44 mechanic rows: M 17, E 19, U 8. 16 of the 17 M are read by the card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (17) | W1, W2, A1, A2, A3, A4, A5, F1, F3, F4, F5, F6, F7, F8, F10, K1, K5 |
| E (19) | W4, SP1, SP2, SP3, A7, F2, F12, F13, F15, K2, K6, B1, B3, S1, S2, S3, S4, S5, G1 |
| U (8) | W3, A6, F9, F11, F14, K3, K4, B2 |

D: 15:

| Class | Count | D |
|---|---|---|
| rows wrong | 3 | D1, D2, D3 |
| module wrong | 2 | D4, D5 |
| open | 1 | D6 |
| accepted | 0 | none |
| equal on both | 9 | D7, D8, D9, D10, D11, D12, D13, D14, D15 |

Module defects: 9 items: medium 2 (items 1, 2), low 4 (items 3-6), trivial 1 (item 7), dead code 1 (item 8), doc 1 (item 9).
No dangling pointer. Rows defects: 2 (R1 high; R2 low and not the module's). Rows wip: **needed** (R1, one package `kz-rows`,
ids 5502501-5502599, no quest scripts; one core request for D6, a second only if D9's proof fails).

Old cards: none of the module's; 3 Scarlet Citadel cards and 1 Pompa card keep with an overlap note (section 2).

Open checks: 8 (6.1-6.8).

New cards: 1, led by One (Alliance):

| Folder | Cards |
|---|---|
| `Kazzak` | kz-kazzak |
