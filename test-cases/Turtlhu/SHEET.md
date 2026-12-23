# Turtlhu (map 1, the world boss Concavius 92213 and its three summoners): the audit sheet

Opus 5.5 (the coverage check of the event module). Same structure as `test-cases/Nerubian-Overseer/SHEET.md` (the closest sibling:
a world boss module taken out of the core by the same split) and `test-cases/Bloody-Coins/SHEET.md`, with the lessons of
`test-cases/Nerubian-Overseer/REVIEW-cards.md` and the zone sheets (Moonglade, Stormwind-City, Silithus, Westfall). the owner’s
rule: an event is done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical
(rows that differ from the C++ are a rows defect unless the C++ is proven wrong). Row ids (F4, P1 ...) are cited in the quotes of
the cards to be generated; D-numbers are the parity differences of section 1.9.

It covers the whole module `modules/mod-wboss-turtlhu`: **two structs and two registered names**:
- `boss_concavius` (`bt:23-124`, `bt:309-321`): the AI of the world boss **Concavius 92213** "Voidspawn" (level 63 elite boss,
  364578 hp, 128821 mana, faction 14, scale 4), spawned once as guid **2567951** on map 1;
- `concavius_summoner` (`bt:285-305`): the AI of **Gozzo 92210, Liang 92211 and Jabiry 92212** "Twilight's Hammer" (level 60, faction
  16), spawned once each 7-9 yd from the boss. Out of combat each channels Dark Channeling 21157; in combat they only melee.

Both structs are registered: **no dead struct**. One **dead method**: the summoner's `void EnterCombat()` takes no `Unit*`, so it
overrides nothing and never runs (`bt:299-303`); Jabiry's line 66112 is never said (item 4).

In a fight the boss times ten abilities (`bt:126-275`, timers from `bt:42-55`):
- **Drain Life** 29155 on the victim at 3-6 s, then every 3-6 s (`DoCastSpellIfCan`, re-armed only on success);
- **Shadow Bolt** 17483 on a random threat-list unit at 4-6 s, then every 3-6 s (1.5-3 s in Shadowform) (`DoCast`);
- **Blackout** 15269 (a stun) on a random unit at 6-16 s, then every 6-12 s (`DoCast`);
- **Piercing Shadow** 16429 (shadow resistance -100, a cast time) on a random unit at 12 s, then every 12 s (`DoCast`);
- **Void Bolt** 22709 on the victim at 12 s, then every 9-12 s, not in Shadowform (`DoCastSpellIfCan`);
- **the warning** at 20 s and every 30 s: the yell "Embrace the void!", an interrupt, Twin Teleport Visual 26638, and **Summon Player
  21150** on every living player within 75 yd **but the victim**;
- **Mana Burn** 26049 (an area power burn and a fear) at 30 s and every 30 s, after the yell "Perish." and an interrupt;
- at **30 % health**, once per fight: the yell "Bask in the power of the infinite void!", an interrupt, **Shadowform 16592** and
  (intended) the Periodic Shadow Storm 2148; then **Shadow Shock** 30138 (6-10 s after the form, then every 6-10 s) and **Veil of
  Shadow** 22687 on the victim (12 s after the form, then every 12 s).

It yells at aggro ("Let the void claim you..."), at a respawn ("Make your peace mortals, void approaches!") and at a kill of a level
50+ player, pet or totem ("Your struggle is futile.", then Shadow Bolt Volley 21341). At death it says broadcast text 66111 "Void...
awaits." and sets its respawn to **exactly 3, 4 or 5 days** (`urand(3, 5) * DAY`), saved (`bt:109-124`).

**The Periodic Shadow Storm 2148 is never cast.** `DoCast(16592)` leaves Shadowform as the current generic spell until the next
spell tick (`Sp:3684-3685`), so the `DoCast(2148)` right after it finds the boss casting and returns without a cast (`CAI:354-359`);
`in_shadow_form` is already true, so it is never tried again. Module defect 1 (medium).

**The module is an event in name only.** It hooks no `game_event`: no `game_event_creature`, `game_event_creature_data`, pool or
linking row names the four guids or entries, and no `GameEventScript` exists for it. The boss is a permanent DB spawn; the
"summoners" summon nothing, they channel a visual. No card needs `.event start` (1.8).

**No stored pointer**: every timer is an integer and the players list of the warning is local to one update, so there is no
dangling-pointer risk (8.2).

**Count:** 50 mechanic rows: M 21, E 24, U 5 (20 M read by the cards; W1 is a log read for the lab). **Cards: 2** new (`tu-` prefix,
free in `test-cases/` and in the flat cards): **tu-concavius** and **tu-void-summon**. No old card covers the module (section 2).
**Rows today** (fork/1181dev 4c067fa80, the base world and every dated update): 92213 has `ai_name` '', `spell_list_id` 0 and
`script_name` 'boss_concavius'; 92210-92212 have `ai_name` '', `spell_list_id` 0 and 'concavius_summoner'; no `creature_ai_events`
row names any of them. On a rows world the boss is a plain melee mob with the spawn's 300 s respawn and no yell, and the summoners
are plain melee mobs with no channel. **A rows wip package is needed** (R1, section 8.2; free ids **5502401-5502499**; no quest,
so no quest scripts). **D: 17** (rows wrong 4, module wrong 2, open 4, equal on both 7). **Module defects: 12 items**
(medium 1, low 6, trivial 4, doc 1). **Rows defects: 3** (R1 high; R2 and R3 low, not the module's). **Lead faction (4.1):** One,
the level 60 Human Paladin (Alliance), on both cards: the boss (faction 14) and the summoners (faction 16) are hostile to both
factions (neutral content), and tu-void-summon needs a second character, which trt gives only as Two.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-wboss-turtlhu/` on fork/1181dev **4c067fa80** (the module's last commit **bfc12d0a1**), read by `git show`.
  This worktree is tc/tu-sheet off fork tc/cards-new-way ec2425b51. 323 + 22 lines of C++, the README and the conf:
  - `bt` = `src/boss_turtlhu.cpp` (323):
    - `bt:7-21` the enum: `SPELL_SHADOWVOLLEY` 21341, `SPELL_VOIDBOLT` 22709, `SPELL_MANA_BURN` 26049, `SPELL_SHADOWFORM` 16592,
      `SPELL_SHADOW_BOLT` 17483, `SPELL_SHADOW_SHOCK` 30138, `SPELL_PERIODIC_SHADOW_STORM` 2148, `SPELL_PIERCING_SHADOW` 16429,
      `SPELL_VEIL_OF_SHADOW` 22687, `SPELL_BLACKOUT` 15269, `SPELL_TWIN_TELEPORT_VISUAL` 26638, `SPELL_DRAIN_LIFE` 29155. Two more ids
      are literals: 21150 Summon Player (`bt:247`) and 21157 Dark Channeling (`bt:295`).
    - `bt:23` `struct boss_concaviusAI : public ScriptedAI`; `bt:30-40` eight `uint32` timers and two `bool`s.
    - `SetDefaults` `bt:42-55`: VoidBolt 12000, ManaBurn 30000, ShadowBolt `urand(4000, 6000)`, ShadowShock `urand(6000, 10000)`,
      PiercingShadow 12000, Veil 12000, Blackout `urand(6000, 16000)`, DrainLife `urand(3000, 6000)`; `mana_burn_warning_said` and
      `in_shadow_form` false.
    - `Aggro` `bt:57-60`: `PMonsterYell("Let the void claim you...")`. `Reset` `bt:62-65`: `SetDefaults()`. `JustRespawned`
      `bt:67-71`: `PMonsterYell("Make your peace mortals, void approaches!")`, `SetDefaults()`.
    - `KilledUnit` `bt:73-107`: a player victim needs `GetAffectingPlayer()` at level 50 or more; a creature victim must be a pet or
      a totem (`IsPet() || IsTotem()`) at level 50 or more; any other victim returns. Then `PMonsterYell("Your struggle is
      futile.")` and `DoCastSpellIfCan(m_creature, 21341)` (no retry).
    - `JustDied` `bt:109-124`: `PMonsterSay(66111)` (`bt:111`); `urand(3, 5) * DAY` (`bt:113`); the DRRS scaling when the spawn has
      `SPAWN_FLAG_DYNAMIC_RESPAWN_TIME` and more sessions than `BLIZZLIKE_REALM_POPULATION` (`bt:115-119`, an `if` without braces and a
      blank line before its body); `SetRespawnDelay`, `SetRespawnTime`, `SaveRespawnTime` (`bt:121-123`).
    - `UpdateAI` `bt:126-275`: no victim -> return (`bt:129-130`); the form `bt:133-140` (`GetHealthPercent() <= 30` and not yet:
      the yell, `InterruptNonMeleeSpells(false)`, `DoCast` 16592, `DoCast` 2148, `in_shadow_form = true`); Shadow Shock `bt:142-154`
      (in form only, `DoCast` self, re-armed 6-10 s unconditionally); Veil `bt:156-168` (in form only, `DoCastSpellIfCan` on the
      victim, 12000 only on `CAST_OK`); Drain Life `bt:170-177` (`DoCastSpellIfCan` on the victim, 3-6 s only on `CAST_OK`); Blackout
      `bt:179-195` (`SelectAttackingTarget(ATTACKING_TARGET_RANDOM, 0)`, `DoCast`, 6-12 s; no target: 1000); Shadow Bolt
      `bt:197-216` (random target, `DoCast`, 3-6 s, in form 1.5-3 s; no target: 1000); Piercing Shadow `bt:218-234` (random target,
      `DoCast`, 12000; no target: 1000); the warning `bt:236-252` (`(ManaBurn_Timer - 10000) <= diff && !mana_burn_warning_said`:
      `GetPlayersWithinRange(players, 75)`, `InterruptNonMeleeSpells(false)`, `DoCast` self 26638, `CastSpell(player, 21150, true)`
      for each player that is alive and not `GetVictim()`, the yell "Embrace the void!"); Mana Burn `bt:254-263` (the yell
      "Perish.", `InterruptNonMeleeSpells(false)`, `DoCast` self 26049, 30000, the warning flag cleared); Void Bolt `bt:265-272`
      (`VoidBolt_Timer < diff && !in_shadow_form`: `DoCastSpellIfCan` on the victim, 9-12 s on `CAST_OK`; otherwise `-= diff`, which
      wraps in form); `DoMeleeAttackIfReady` `bt:274`.
    - `bt:285-305` `struct concavius_summonerAI : public ScriptedAI`: `Reset() {}`; `UpdateAI` (`bt:291-298`): out of combat
      `CastSpell((Unit*)nullptr, 21157, true)` **on every update**, then `DoMeleeAttackIfReady()` (no `SelectHostileTarget`);
      `void EnterCombat()` (`bt:299-303`, no parameter: Jabiry 92212 `MonsterSay(66112)`); `JustRespawned() {}` (`bt:304`).
    - `bt:309-321` the registration: "concavius_summoner" and "boss_concavius", each a `GetAI`.
  - `ldr` = `src/mod_wboss_turtlhu_loader.cpp` (22): `ldr:15` reads `mod-wboss-turtlhu.Enable` (default true); `ldr:17`
    "[mod-wboss-turtlhu] disabled by mod-wboss-turtlhu.Enable -- no script registered"; `ldr:20` `AddSC_boss_turtlhu()`; `ldr:21`
    "[mod-wboss-turtlhu] Turtlhu's scripts registered from the module".
  - `conf` = `conf/mod-wboss-turtlhu.conf.dist`: `mod-wboss-turtlhu.Enable = 1`.
  - `readme` = `README.md`: taken from `src/scripts/events/boss_turtlhu.cpp`, generated by `scripts/split_modules.py`; line 3 carries a
    task token in parentheses (item 12).
- **Core** (fork/1181dev 4c067fa80, `src/game/`):
  - `CAI` = `AI/CreatureAI.cpp`: `DoCastSpellIfCan` `CAI:128` (`CAST_FAIL_IS_CASTING` while a non-triggered spell is current, then
    the cast checks), `DoSpellsListCasts` `CAI:211` (a due entry retried each tick while it fails), `DoCast` `CAI:354-359` (**returns
    silently** while `IsNonMeleeSpellCasted(false)` and not triggered; no other check).
  - `Sp` = `Spells/Spell.cpp`: `prepare` `Sp:3555-3720`: a non-triggered spell (an instant too) becomes the current generic spell
    (`Sp:3684-3685`), sends `SMSG_SPELL_START` (`Sp:3693-3696`) and is cast at the next spell event (`Sp:3585`); a triggered instant
    is cast at once (`Sp:3702-3709`) and sends only the go.
  - `Obj` = `Objects/Object.cpp`: `IsNonMeleeSpellCasted` `Obj:5552` (a generic spell counts unless finished or delayed),
    `InterruptNonMeleeSpells(false)` `Obj:5610` (a delayed, travelling spell is left); `MonsterYell` and `MonsterSay` `Obj:3100-3270`
    (`PMonsterYell(const char*)`: `CHAT_MSG_MONSTER_YELL`, a literal, at the yell range; `PMonsterSay(int32)`: the broadcast text,
    `CHAT_MSG_MONSTER_SAY`).
  - `SAI` = `AI/ScriptedAI.cpp`: `EnterCombat(Unit*)` -> `Aggro` `SAI:65-73`; `EnterEvadeMode` `SAI:88` (`RemoveAurasAtReset`, threat
    list deleted, `CombatStop`, the addon loaded, home, then `Reset`); `JustRespawned` `SAI:108` (the base: `Reset`; both structs
    override it); `GetPlayersWithinRange` `SAI:258-264` (`AnyPlayerInObjectRangeCheck`).
  - `GN` = `Maps/GridNotifiers.h`: `AnyPlayerInObjectRangeCheck` `GN:1318-1332` (alive players, `IsWithinDistInMap` 3D: a GM, a
    bystander, a friendly or a non-combatant player all pass); `AllWorldObjectsInRange` `GN:1684-1691` (`IsWithinDist(.., false)`,
    2D).
  - `Cr` = `Objects/Creature.cpp`: `JustRespawned` called only from the respawn branch of `Update` (`Cr:939`), never at the first
    load; the core leash and the 24 s unreachable evade `Cr:1048-1109`; `RemoveAurasAtReset` `Cr:3543-3561` (an aura whose spell is
    not `IsAuraRemovedOnEvade()` stays); `OnLeaveCombat` `Cr:3563-3575`; `SelectAttackingTarget` `Cr:3087`.
  - `SpE` = `Spells/SpellEntry.h:916-919` (`IsAuraRemovedOnEvade` = not `SPELL_CUSTOM_NOT_REMOVED_ON_EVADE`); `SD` =
    `Spells/SpellDefines.h:896` (`SPELL_CUSTOM_FACE_TARGET` 0x080), `SD:899` (`SPELL_CUSTOM_NOT_REMOVED_ON_EVADE` 0x400).
  - `SE` = `Spells/SpellEffects.cpp`: `EffectTeleUnitsFaceCaster` `SE:2862` (a near teleport to the caster's close point, combat
    kept), `EffectPowerBurn` `SE:1621` (the mana burned, then damage = burned x the effect's multiple value).
  - `SC` = `Maps/ScriptCommands.cpp`: CAST_SPELL `SC:1104-1262` (with `CF_AI_CAST_PATH` the cast goes through the AI's
    `DoCastSpellIfCan` `SC:1239-1246`; otherwise `Creature::TryToCast` `SC:1250-1255`, a failure aborts the step); START_SCRIPT_FOR_ALL
    `SC:3242-3400` (type 3 players by the grid `SC:3329-3335`, 2D; the condition sees the found object as its target and the step's
    source as its source `SC:3383-3385`; each found object runs the generic script as its **source**, the step's target as its target
    `SC:3397-3401`).
  - `SMh` = `Maps/ScriptMgr.h`: the commands (TALK 0, INTERRUPT_CASTS 5 `SMh:101`, CAST_SPELL 15, SET_PHASE 44 `SMh:246`,
    START_SCRIPT_FOR_ALL 68 `SMh:338-349`, SET_RESPAWN_DELAY 100 `SMh:466`, SET_EVENT_TIMER 115 `SMh:546`); the cast flags
    `SMh:2510-2531` (`CF_TRIGGERED` 0x002, `CF_AURA_NOT_PRESENT` 0x020, `CF_AI_CAST_PATH` 0x4000); the target types `SMh:2536-2668`
    (1 the victim, 4 `TARGET_T_HOSTILE_RANDOM`); the START_SCRIPT_FOR_ALL types `SMh:1412-1430` (3 players, 4 the threat list).
  - `Cnd` = `Conditions.h`: LEVEL 15 `Cnd:101`, IS_PLAYER 28 `Cnd:157` (value1 1 = a player or owned by one), DISTANCE 38 `Cnd:196`
    (value2 2 = at most, value3 0x1 = 2D), IS_ALIVE 46 `Cnd:229`, SOURCE_SELECTS_TARGET 67 `Cnd:316` (the source's `GetTargetGuid`
    is the target), the reverse flag.
  - `EAI` = `AI/CreatureEventAI.h`: TIMER_IN_COMBAT 0, TIMER_OOC 1, HP 2, AGGRO 4, KILL 5 (players only unless
    `EFLAG_KILL_ANY_VICTIM` 0x100), DEATH 6, SPAWNED 11 (`EAI:50`: mode 2 = at a respawn only); `EFLAG_REPEATABLE` 0x01,
    `EFLAG_RANDOM_ACTION` 0x02, `EFLAG_CHECK_RESULT` 0x08 (a failed action keeps the event due), `EFLAG_PRECISE` 0x80 (types 0, 1,
    27, 38 only: counted on every update); `EAIc` = `CreatureEventAI.cpp`: a timer out of its phase is not counted down
    (`EAIc:1972-1974`); spawned events at a respawn `EAIc:1148-1151`.
  - `Cmd` = `Commands/Commands.cpp`: `.die` (the target kills itself; `JustDied` runs), `.npc info` (the respawn line, mangos_string
    582, recorded as "SpawnTime: Full:5d" by the Nerubian Overseer review), `.respawn`, `.god`, `.damage` (as the sibling sheet cites
    them).
- **Rows** (fork/1181dev, read as files; no DB):
  - `w0510` = `sql/database_updates/world/20260510092659_world.sql` (it drops and refills `creature_template`):
    - `w0510:14595` **92213** 'Concavius' 'Voidspawn': level 63, rank 3, health 364578, mana 128821, armor 4960, faction 14, speed
      walk 1.8 / run 2, scale 4, damage 1468-1926, base attack 2400, `unit_class` 8 (mage), type 3, `type_flags` 4, `loot_id` 92213,
      every resistance 30, gold 324687-561234, `detection_range` 20, `call_for_help_range` 5, `leash_range` 0, `ai_name` '',
      `movement_type` 1, `mechanic_immune_mask` 2798337883, `spell_list_id` 0, `script_name` 'boss_concavius'.
    - `w0510:14592-14594` **92210 Gozzo, 92211 Liang, 92212 Jabiry** 'Twilight''s Hammer': level 60, rank 4, health 47626, mana
      22434, faction 16, `detection_range` 20, `leash_range` 40, damage 930.6-995.5, base attack 1150, `loot_id` 14479, `spell_id1`
      17439 and `spell_id2` 19816 (read by no AI here), `spell_list_id` 0, `equipment_id` 14479, `ai_name` '', `script_name`
      'concavius_summoner'.
    - `w0510:2114` **63114** 'Concavius': a second template with `ai_name` 'EventAI', no script, no event rows, spawned nowhere (R2).
  - `w0511` = `20260511053220_world.sql`: `loot_id` 92213 and 63114 -> **2000376** (`w0511:516656`, `w0511:516320`), 92210-92212 ->
    **2000142** (`w0511:516653-516655`); `creature_loot_template` 2000376 (`w0511:400320-400326`): 83236 Void-Linked Satchel of Goods
    at 100 %, and one of 83233, 83234, 83237, 83238, 83239, 83240 (rings, a choker and a charm) at 16.67 % each in group 1. The base
    table 92213 is read by no template since (R3).
  - `w0614` = `20260614124739_world.sql`: `customFlags` 1024 (`SPELL_CUSTOM_NOT_REMOVED_ON_EVADE`) on **16592** (`w0614:2434`);
    `customFlags` 128 (`SPELL_CUSTOM_FACE_TARGET`) on 17483 and 29155 (`w0614:2350`); spell-power coefficients on the rest (inert
    for a creature caster).
  - `cre` = `sql/base/tw_world_creature.sql:62`: guid **2567951** id 92213, map 1, (-1962.77, 545.571, 166.397), o 0.224561,
    `spawntimesecs` 300/300, wander 0, movement 0, `spawn_flags` 0; **2567309** Gozzo (-1958.3, 553.63, 165.999), respawn 474022 s;
    **2567313** Liang (-1953.85, 548.043, 166.152), 346104 s; **2567315** Jabiry (-1965, 552.622, 166.109), 595251 s. Next to them:
    Burning Blade Summoner 4668 guids 27748 (5 yd) and 27750 (7 yd), Burning Blade Invoker 4705 guid 28306 (24 yd), Bael'dun Diggers
    2989 from 83 yd. By those spawns the spot is in western Mulgore above the Bael'dun Digsite (the zone is open check 6.5).
  - No `creature_addon`, `creature_movement`, `creature_linking`, `creature_groups`, `game_event_creature`,
    `game_event_creature_data`, `pool_creature` or `creature_battleground` row names the four guids; no `creature_ai_events`,
    `creature_ai_scripts` or `creature_spells` row names 92210-92213 or 63114; no `npc_gossip`, `gossip_menu`, quest relation or
    vendor row names them.
  - `st` = `sql/base/tw_world_spell_template.sql` (the radii, ranges, durations and cast times as indexes; their yards, seconds and
    milliseconds are from memory of the 1.12 index tables: **unverified**, open check 6.3):
    - 21341 Shadow Bolt Volley: instant, school damage 638-862, an area around the caster (targets 22/15, radius index 12);
    - 22709 Void Bolt: a cast time (index 15), interruptible, 90 mana, range index 6, missile speed 14, 2770-3222 shadow;
    - 26049 Mana Burn: instant, effect 1 power burn 740-860 mana at multiple value 0.5 and effect 2 a fear aura (7), duration index
      31, an area around the caster (radius index 10);
    - 16592 Shadowform: auras 126 (melee damage taken -20 %) and 79 (shadow damage done +20 %), infinite, 40 % base mana; a plain
      aura, not a shapeshift;
    - 17483 Shadow Bolt: instant, missile speed 20, 150 shadow and a 40-every-2-s DoT (duration index 32), 40 mana, range index 4;
    - 30138 Shadow Shock: instant, 555-645 shadow, an area around the caster (radius index 20);
    - 2148 Periodic Shadow Storm: a periodic trigger every 9000 ms of **26546 Shadow Storm** (234-384 shadow on enemies 25-45 yd
      away, range index 134), infinite;
    - 16429 Piercing Shadow: a cast time (index 5), interruptible, 300 mana, shadow resistance -100 (aura 22), duration index 30,
      range index 4;
    - 22687 Veil of Shadow: instant, healing taken -75 % (aura 118), duration index 32, category 36, range index 5;
    - 15269 Blackout: a stun (aura 12, mechanic 12), duration index 39, range index 6;
    - 26638 Twin Teleport Visual: a dummy on the caster (the AQ40 twins' swap visual);
    - 29155 Drain Life: instant, a health leech 185-215, range index 5;
    - 21150 Summon Player: effect 43 (teleport to the caster, facing it), a single unit;
    - 21157 Dark Channeling: a channeled dummy aura on the caster, infinite, `auraInterruptFlags` 4127 (a hit, damage, movement end it).
  - `btx` = `broadcast_text` (base): 66111 "Void... awaits." (chat type 0, say); 66112 "Too late, miserable mongrels! The Master has
    sent one of his best soldiers to aid us! Your end is now!" (Jabiry's never-said line). No broadcast text holds any of the six
    yell literals; R1 adds six.
- **Old cards:** trt `Claude outputs/karty/test/*.toml` and every `test-cases/**` card on fork/tc/cards-new-way (section 2).

## 1. Inventory

### 1.1 Units, spells, texts (map 1)

| Unit / object | Id | Where | Role |
|---|---|---|---|
| Concavius | 92213, guid 2567951 | (-1962.77, 545.57, 166.40), standing (`cre`) | the boss, `script_name` 'boss_concavius' |
| Gozzo, Liang, Jabiry | 92210, 92211, 92212; guids 2567309, 2567313, 2567315 | 7-9 yd around the boss (`cre`) | the summoners, 'concavius_summoner': the 21157 channel |
| Concavius (copy) | 63114 | nowhere | an orphan EventAI template (R2) |
| Burning Blade Summoner, Invoker | 4668 (27748, 27750), 4705 (28306) | 5, 7 and 24 yd from the boss | not the module's: trash in the way (6.5) |
| Drain Life | 29155 | the victim | a leech |
| Shadow Bolt | 17483 | a random threat-list unit | shadow + a DoT |
| Blackout | 15269 | a random unit | a stun |
| Piercing Shadow | 16429 | a random unit | shadow resistance -100 |
| Void Bolt | 22709 | the victim | heavy shadow, a cast time |
| Twin Teleport Visual | 26638 | self | the warning's visual |
| Summon Player | 21150 | each living player in 75 yd but the victim | a teleport to the boss |
| Mana Burn | 26049 | self, area | a mana burn and a fear |
| Shadowform | 16592 | self, under 30 % | -20 % melee taken, +20 % shadow done; kept through an evade (`w0614:2434`) |
| Periodic Shadow Storm | 2148 (-> 26546) | self, under 30 % | never applied (item 1) |
| Shadow Shock | 30138 | self, area, in form | shadow |
| Veil of Shadow | 22687 | the victim, in form | healing -75 % |
| Shadow Bolt Volley | 21341 | self, area, at a kill | shadow |
| Dark Channeling | 21157 | each summoner, out of combat | a visual channel |
| the six yells | (no row) | the module's literals (`bt:59, 69, 105, 135, 250, 256`) | R1 adds broadcast texts |
| "Void... awaits." | 66111 (`btx`) | the death say | `bt:111` |
| Jabiry's line | 66112 (`btx`) | never said | `bt:299-303`, dead (item 4) |

### 1.2 The way in

The boss stands still at its spot (movement 0, wander 0) in a small camp: the three summoners 7-9 yd around it, two Burning Blade
Summoners at 5 and 7 yd and an Invoker at 24 yd (`cre`). A level 60 is pulled from about 23 yd by the level 63 boss
(`detection_range` 20 plus the level gap) and from about 20 yd by the level 60 summoners, so a walk to the boss pulls the summoners
first. The Setup therefore reads the summoners' channel (N1) and then clears the camp by `.die` (FALLBACK: the summoners' fight is
not a judged row, N3 / N4; `.aoedamage` would hit the boss too). One then stands about 32 yd off the boss on the open side (open
check 6.5) and walks in, GM off. `.go creature 2567951` lands a GM at the boss.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); "Script not found" for 'boss_concavius' and 'concavius_summoner' | the world log at start: a log read for the lab (6.7) | M | n/a | none |
| W2 | the AI class tells the worlds apart | the script's AI (`bt:309-321`) | rows today: the default melee AI (`ai_name` ''); after R1: EventAI | Setup: `.npc aiinfo` on the boss, recorded, and a premise per world: the script name on i1 / i2 / w2, not it on i3 / w1 | M | D13 | tu-concavius, tu-void-summon |
| W3 | the module unloaded while running | the AIs stay on the live creatures until they are reloaded | the rows from the next load | none: `module unload` is a console command | U | D14 | none |
| W4 | two structs, two registered names: no dead struct; the summoner's `EnterCombat()` without a `Unit*` overrides nothing (a dead method) | `bt:23`, `bt:285`, `bt:299-303`, `bt:309-321` | n/a | none: reading | E | D16 | none |
| W5 | `Enable = 0`: nothing registered, every creature falls to its `ai_name` | `ldr:15-17` | the same as a rows world | none: reading (1.10) | E | D13 | none |

### 1.4 The fight, "F"

Times are from the boss's first update with a victim (mark `a`, the client's `PLAYER_REGEN_DISABLED`, 5.1). A C++ timer `T` fires on
the first update after `T` ms of updates with a victim; R1 copies each with an `EFLAG_PRECISE` EventAI timer (`EAI`), counted on
every update too. **The C++ loses casts:** a `DoCast` that finds the boss casting returns without a cast and its timer is re-armed
anyway (`CAI:354-359`), while a `DoCastSpellIfCan` keeps its timer due and retries on every update. Because a non-triggered instant is
current until the next spell tick (`Sp:3684-3685`), the first non-triggered cast of an update blocks every later one in the same
update. At 12 s Piercing Shadow (a cast time) and Void Bolt are due together: Piercing Shadow goes first and Void Bolt waits for its
cast to end. Every window below holds these losses: a "first line" window is judged as at least one line, and counts are ranges.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| F1 | the aggro yell "Let the void claim you..." | `bt:57-60`, `SAI:65-73` | none (R1: AGGRO -> TALK 5502401, yell) | Pull: the chat recorder holds `CHAT_MSG_MONSTER_YELL` "Let the void claim you..." (benilla, unverified) in a-1..a+2 | M | D4 | tu-concavius |
| F2 | Drain Life 29155 on the victim at 3-6 s, then every 3-6 s, retried while casting | `bt:170-177`, `bt:51` | none (R1: 3000-6000 / 3000-6000, precise, `EFLAG_CHECK_RESULT`, CAST_SPELL with `CF_AI_CAST_PATH` on target 1) | Fight: wire `start 29155 by 92213` first in a+2..a+7.5; 3 to 9 lines in a+2..a+29 | M | D1 | tu-concavius |
| F3 | Shadow Bolt 17483 on a random unit at 4-6 s, then every 3-6 s (out of form) | `bt:197-216`, `bt:46` | none (R1: 4000-6000 / 3000-6000, precise, phase 0, CAST_SPELL on target type 4) | Fight: wire `start 17483 by 92213` first in a+3..a+7.5; no two lines under 2.9 s apart in a..h-1 (P5's contrast) | M | D1 | tu-concavius |
| F4 | Blackout 15269 on a random unit at 6-16 s, then every 6-12 s | `bt:179-195`, `bt:50` | none (R1: 6000-16000 / 6000-12000, precise, target type 4) | Fight: wire `start 15269 by 92213` first in a+5..a+17.5 | M | D1 | tu-concavius |
| F5 | Piercing Shadow 16429 on a random unit at 12 s, then every 12 s | `bt:218-234`, `bt:48` | none (R1: 12000 / 12000 / 12000 / 12000, precise, target type 4) | Fight: wire `start 16429 by 92213` in a+11..a+13.5; `.list auras` on One at a+16 "id: 16429 " | M | D1 | tu-concavius |
| F6 | Void Bolt 22709 on the victim at 12 s, then every 9-12 s on a success, not in form | `bt:265-272`, `bt:44` | none (R1: 12000 / 12000 / 9000 / 12000, precise, phase 0, `EFLAG_CHECK_RESULT`, `CF_AI_CAST_PATH`, target 1) | Fight: wire `start 22709 by 92213` first in a+11..a+17 (it waits for Piercing Shadow's cast) | M | D1 | tu-concavius |
| F7 | the warning at 20 s, then every 30 s: the yell "Embrace the void!", an interrupt, 26638 on self | `bt:236-252`, `bt:45` | none (R1: 20000 / 20000 / 30000 / 30000, precise: INTERRUPT_CASTS, CAST_SPELL 26638, START_SCRIPT_FOR_ALL, TALK 5502405) | Fight: wire `start 26638 by 92213` and the yell "Embrace the void!" in a+19..a+21.5 and a+49..a+51.5 | M | D1, D4 | tu-concavius |
| F8 | Summon Player 21150, triggered, on each living player within 75 yd **but the victim** | `bt:239-249`, `GN:1318`, `SE:2862` | none (R1: START_SCRIPT_FOR_ALL type 3, radius 75, condition 5502414 -> generic 5502451: CAST_SPELL 21150 triggered from the boss) | tu-concavius (One alone, the victim): no `spell 21150 by 92213` line in a+18..a+23, ending on a `gps_probe`; tu-void-summon: exactly one line in a+19..a+22.5 and Two within 10 yd of the boss after it | M | D1, D7, D8 | tu-concavius, tu-void-summon |
| F9 | the 75 yd list takes GMs, bystanders, friendly and non-combatant players too, in 3D | `bt:240`, `GN:1318-1332` | R1: the grid's players (GMs too) and DISTANCE 3D | none: needs a third, uninvolved player (DECISIONS 1) | U | D8 | none |
| F10 | Mana Burn at 30 s, then every 30 s: the yell "Perish.", an interrupt, 26049 (mana burned, a fear) | `bt:254-263`, `st` | none (R1: 30000 / 30000 / 30000 / 30000, precise: TALK 5502406, INTERRUPT_CASTS, CAST_SPELL 26049) | Fight: wire `start 26049 by 92213` and the yell "Perish." in a+29..a+31.5 and a+59..a+61.5; `UnitMana('player')` at a+32 at least 700 under its a+28 read; `.list auras` on One at a+32 "id: 26049 " | M | D1, D4 | tu-concavius |
| F11 | a `DoCast` that finds the boss casting loses that cast, its timer re-armed (Blackout, Shadow Bolt, Piercing Shadow, Shadow Shock) | `CAI:354-359`, `Sp:3684-3685` | R1: a plain CAST_SPELL fails while casting (`TryToCast`), the event re-armed without `EFLAG_CHECK_RESULT`: the same loss | none: reading; the windows hold it | E | D17 | none |
| F12 | the warning's and the burn's interrupt cancels an instant prepared earlier in the same update (a Drain Life then re-armed, lost) | `bt:241`, `bt:257`, `Obj:5610` | R1: the same order of events in one update | none: reading | E | equal | none |
| F13 | the random target is any unit of the threat list (alone: One) | `Cr:3087` | R1: type 4, the same pick | none: reading (one player) | E | equal | none |
| F14 | melee | `bt:274` | the EventAI melee | Pull: wire `attack start by 92213 on player` (melee itself is not on the wire) | E | equal | none |
| F15 | no `SpellHit`: a fire or frost spell gets no reaction | the module has no `SpellHit` | none | none: reading (no card casts fire or frost) | E | equal | none |

### 1.5 The Shadowform phase, "P"

Times from mark `h`, the client's tick that first sees the boss under 30 % (the push of 5.1); the server's form is in h-1..h+0.5.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| P1 | at 30 % health, once per fight: the yell "Bask in the power of the infinite void!", an interrupt, Shadowform 16592 | `bt:133-140` | none (R1: HP 30-0 once: TALK 5502404, INTERRUPT_CASTS, CAST_SPELL 16592, SET_PHASE 1) | Form: wire `aura+ 92213 16592` and the yell in h-1.5..h+1.5; no `aura+ 92213 16592` in a..h-2 | M | D2, D4, D11 | tu-concavius |
| P2 | the Periodic Shadow Storm 2148 is never applied: its `DoCast` comes right after Shadowform's | `bt:137-138`, `CAI:354-359`, `Sp:3684-3685` | R1: as the C++ (no 2148) unless DECISIONS 2 fixes both | Form: a **record** (not judged) of `aura+ 92213 2148` and of `spell 26546 by 92213` in h-1.5..h+20 | E | D6 | none (a record in tu-concavius) |
| P3 | Shadow Shock 30138 on self, 6-10 s after the form, then every 6-10 s | `bt:142-154`, `bt:47` | none (R1: 6000-10000 / 6000-10000, precise, phase 1 only: held until the form, `EAIc:1972-1974`) | Form: wire `start 30138 by 92213` first in h+4..h+11.5; 2 to 4 lines in h+4..h+25 | M | D2 | tu-concavius |
| P4 | Veil of Shadow 22687 on the victim, 12 s after the form, then every 12 s on a success | `bt:156-168`, `bt:49` | none (R1: 12000 / 12000 / 12000 / 12000, precise, phase 1 only, `EFLAG_CHECK_RESULT`, `CF_AI_CAST_PATH`) | Form: wire `start 22687 by 92213` in h+10.5..h+14; `.list auras` on One at h+14.5 "id: 22687 " | M | D2 | tu-concavius |
| P5 | Shadow Bolt every 1.5-3 s in form | `bt:205-208` | none (R1: a phase 1 Shadow Bolt event, 1500-3000 repeat) | Form: at least one gap under 2.8 s between two `start 17483 by 92213` lines in h+1..h+20 | M | D2, D10 | tu-concavius |
| P6 | Void Bolt stops in form | `bt:266` | none (R1: Void Bolt in phase 0 only) | Form: no `start 22709 by 92213` in h+2..h+25 | M | D2 | tu-concavius |
| P7 | the warning and the burn keep their 30 s cycle in form | `bt:236-263` | R1: their timers have no phase | Fight: the second warning (a+49..a+51.5) and burn (a+59..a+61.5) of F7 / F10 fall in form | M | D1 | tu-concavius |
| P8 | `VoidBolt_Timer` wraps below 0 in form (unsigned), harmless since Void Bolt is off until the reset | `bt:271` | R1: the event held out of phase | none: reading (item 8) | E | equal | none |
| P9 | Shadowform survives an evade (`customFlags` 1024), while `Reset` sets `in_shadow_form` false: back home at full health the boss keeps the aura, casts Void Bolt again and takes the form again at 30 % | `w0614:2434`, `Cr:3543-3561`, `SpE:916-919`, `bt:62-65` | R1: the EventAI evade keeps it too and resets the phase to 0: the same | none: reading; the Restore clears it by a death and a respawn (item 2) | E | D15 | none |

### 1.6 The death and the life, "K", "B"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| K1 | a kill of a level 50+ player, or a level 50+ pet or totem: the yell "Your struggle is futile." and Shadow Bolt Volley 21341 (no retry) | `bt:73-107` | none (R1: KILL with `EFLAG_KILL_ANY_VICTIM`, condition 5502417 -> TALK 5502403, CAST_SPELL 21341 `CF_AI_CAST_PATH`) | none: needs a level 50+ character the boss kills; every card character is in god mode (DECISIONS 5) | U | D9 | none |
| K2 | a kill below level 50, or of any other creature: nothing | `bt:83-99` | R1: the condition fails | none: as K1 | U | D9 | none |
| K3 | at death the say 66111 "Void... awaits." | `bt:111`, `btx` | none (R1: DEATH -> TALK 66111) | Kill: the recorder holds `CHAT_MSG_MONSTER_SAY` "Void... awaits." (benilla, unverified) in d..d+2; exactly one "Concavius dies." line in d..d+3 | M | D3 | tu-concavius |
| K4 | the respawn: exactly 3, 4 or 5 days (259200, 345600, 432000 s), saved | `bt:113-123` | the spawn's 300 s (R1: DEATH with `EFLAG_RANDOM_ACTION`, SET_RESPAWN_DELAY 259200 / 345600 / 432000, `datalong2` 1) | Kill: `.npc info` on the corpse at d+3: the respawn delay is 3d, 4d or 5d | M | D3, D12 | tu-concavius |
| K5 | the DRRS scaling of the respawn | `bt:115-119` | R1: none | none: `spawn_flags` 0 on 2567951 (`cre`), it never applies | E | equal | none |
| K6 | at a respawn (not at the first load): the yell "Make your peace mortals, void approaches!" | `bt:67-71`, `Cr:939` | none (R1: SPAWNED mode 2 -> TALK 5502402) | Respawn: the yell in r..r+5 after `.respawn` (mark r) | M | D4 | tu-concavius |
| B1 | the timers count only with a victim; an evade or a respawn restarts every timer and both flags | `bt:129-130`, `bt:62-71`, `SAI:88` | R1: TIMER_IN_COMBAT, the EventAI reset (timers and phase) | none: reading | E | equal | none |
| B2 | the warning's test `(ManaBurn_Timer - 10000) <= diff` fires once per 30 s cycle, when the burn timer is within one update above 10 s (it rests on the unsigned wrap) | `bt:237` | R1: two timers 20 s / 30 s on the same updates: within one update of each other | none: reading (item 9) | E | equal | none |

### 1.7 The summoners, "N"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| N1 | out of combat each summoner channels Dark Channeling 21157 | `bt:293-296`, `st` | none (R1: TIMER_OOC 0 / 0 / 1000 / 1000, precise, CAST_SPELL 21157 triggered with `CF_AURA_NOT_PRESENT`) | Setup: `.list auras` on Gozzo, Liang and Jabiry, each "id: 21157 " | M | D5 | tu-concavius |
| N2 | the channel is cast again **on every update** out of combat: each cast replaces the last (wire and CPU noise) | `bt:295`, `Sp:3684` | R1: once, then again only when the aura is missing | Setup: a **record** of the `spell 21157 by 9221x` lines in 3 s (not judged; item 3) | E | D5 | none (a record in tu-concavius) |
| N3 | in combat the summoners only melee (`spell_id1` / `spell_id2` and no spell list are read by nothing) | `bt:291-298`, `w0510:14592-14594` | R1: the EventAI melee, no cast row in combat | none: reading; the Setup kills them before any fight | E | equal | none |
| N4 | the summoner never calls `SelectHostileTarget`: it keeps its first victim whatever the threat, and ends a fight only by the core (leash 40, unreachable, leaving combat) | `bt:291-298`, `Cr:1048-1109`, `Cr:3563-3575` | R1: the EventAI picks by threat and evades as usual | none: not played (DECISIONS 9) | U | D16 | none |
| N5 | Jabiry's line 66112 is never said (`EnterCombat()` has no `Unit*`) | `bt:299-303`, `SAI:65` | R1: nothing, as the C++ | none: reading (item 4) | E | D16 | none |
| N6 | `Reset` and `JustRespawned` are empty | `bt:289`, `bt:304` | R1: nothing | none: reading | E | equal | none |

### 1.8 The spawn, the data and the event, "S", "G"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| S1 | the boss spawn 2567951, standing, 300 s in the spawn row (the script's 3-5 days replace it at each death) | not the module's | `cre` | Setup premises: alive, `.npc info` "Entry: 92213", "Faction: 14" | E | equal | none |
| S2 | the summoner spawns 2567309, 2567313, 2567315 and their respawns (474022, 346104, 595251 s) | not the module's | `cre` | none: data; the Restore respawns them | E | equal | none |
| S3 | the templates: 364578 hp, level 63, faction 14, immunities; the summoners level 60, faction 16 | not the module's | `w0510:14592-14595` | none: data | E | equal | none |
| S4 | the loot: 2000376 (the satchel, one of six epics) and 2000142 | not the module's | `w0511` | none: `.die` gives no loot | E | equal | none |
| S5 | the copy 63114 | not the module's | `w0510:2114`, spawned nowhere | none: reading (R2) | E | equal | none |
| S6 | no quest, item, gossip, vendor or currency hangs on the module | none | no relation row (`cre`, the gossip and quest tables) | none: reading | E | equal | none |
| G1 | no `game_event` hangs on the boss or the summoners: no event, pool or linking row, no `GameEventScript` | none | `game_event*`, `pool_creature` (none for the four guids) | none: reading | E | equal | none |

**The event in the lab** (the brief's questions): nothing starts or stops this "event". It is a permanent world boss with no
`game_event` tie, so no card starts or stops one, a stop leaves nothing behind, and no time window can switch it during a run. If it
is "running", the boss is alive at its spot with its summoners channelling; the cards' premise is "alive and not in combat" (a dead
boss is respawned in the Setup, FALLBACK, lab point 7.4). What a card would leave behind: a killed boss stays dead 3-5 days and the
killed summoners 4-7 days; a boss that evaded after the form keeps Shadowform (P9). Every card's Restore therefore ends with a living
boss without 16592 and the summoners and the camp respawned, so the world is left as it was (the respawn delay set by the kill holds
for the next death too, as after any kill by a player, K4).

### 1.9 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the fight's abilities | Drain Life, Shadow Bolt, Blackout, Piercing Shadow, Void Bolt, the warning with its summon, Mana Burn | a plain melee boss | **rows wrong** (R1) | F2-F8, F10, P7 |
| D2 | the Shadowform phase | the form, Shadow Shock, Veil, the faster bolts, no Void Bolt | nothing | **rows wrong** (R1) | P1, P3-P6 |
| D3 | the death | the say 66111, a 3-5 day respawn | nothing, 300 s | **rows wrong** (R1) | K3, K4 |
| D4 | the six yells | literals (`bt:59, 69, 105, 135, 250, 256`) | none (R1: six broadcast texts with the same words, chat type yell) | **rows wrong** (R1) | F1, F7, F10, P1, K6 |
| D5 | the summoners' channel | cast again on every update out of combat | none today; R1: refreshed only when it is missing | **module wrong** (item 3; DECISIONS 3): the aura is on in both; only the recast noise differs | N1, N2 |
| D6 | the Periodic Shadow Storm 2148 | never applied | R1: as the C++, or both fixed (DECISIONS 2) | **module wrong** (item 1) | P2 |
| D7 | "but the victim" | `player != GetVictim()` | R1: the reversed SOURCE_SELECTS_TARGET (the boss's selection, which is its victim unless a cast-time spell has set a casting target; the warning interrupts first) | **open** (DECISIONS 4): the exact core request: "a condition, true when the source unit's `GetVictim()` is the target" | F8 |
| D8 | the summon's search | the grid's living players, 3D, 75 yd | R1: the grid's players in 75 yd 2D (`GN:1684-1691`), then IS_ALIVE and DISTANCE 75 3D in the condition | **equal on both** | F8, F9 (U) |
| D9 | the kill filter | a player, or a pet or totem (`IsPet() \|\| IsTotem()`, an NPC's pet too), level 50+ | R1: IS_PLAYER value1 1 (a player or a unit a player owns: a guardian or a charmed unit too) and LEVEL 50+ | **open** (DECISIONS 5): the exact core request: "IS_PLAYER value1 2 = a player, or a pet or totem (`Creature::IsPet() \|\| IsTotem()`)" | K1, K2 (U) |
| D10 | the first Shadow Bolt in form | the running timer kept (up to 6 s), then 1.5-3 s | R1: the phase 0 event held, the phase 1 event armed 0-3 s at the form | **open** (DECISIONS 6; rows equal the C++, no divergence is accepted): no card judges it; the core request, filed with the rows: "SET_EVENT_TIMER mode: event B takes event A's remaining time" (mode 1 / 2 need an instance slot) | P5 |
| D11 | the 30 % check | on every update | R1: EVENT_T_HP on the 500 ms tick (`EFLAG_PRECISE` is for timers only) | **open** (DECISIONS 7; rows equal the C++, no divergence is accepted): up to 0.5 s later; P1's window holds it meanwhile; the core request, filed with the rows: "`EFLAG_PRECISE` for EVENT_T_HP" | P1 |
| D12 | the respawn's spread | `urand(3, 5) * DAY`: three values | R1: the same three by `EFLAG_RANDOM_ACTION` | **equal on both** | K4 |
| D13 | the rows on a C++ world | the scripts' AIs | R1's EventAI rows inert (1.10) | **equal on both** by design | W2, W5 |
| D14 | the module unloaded at run time | the live AIs until a reload | the rows from the next load | **equal on both** by design | W3 (U) |
| D15 | Shadowform after an evade | kept, the form flag cleared | kept, the phase cleared | **equal on both** | P9 |
| D16 | the summoners in a fight | no line from Jabiry, no threat pick (N4) | R1: no line; the EventAI threat pick | **equal on both** for the line; N4 differs only on a fight with two attackers, which no card plays | N4 (U), N5 |
| D17 | a lost or retried cast | `DoCast` re-armed, `DoCastSpellIfCan` retried; no target: 1 s | R1: a plain CAST_SPELL re-armed, `EFLAG_CHECK_RESULT` retried; no target cannot happen in a fight (the threat list is never empty) | **equal on both** | F11 |

### 1.10 Under the loaded module (what the rows do on a C++ world)

| Rows (R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` 'EventAI' on 92210-92213 | no | the registered script wins in the AI selector; `ai_name` is read only without one |
| R1's `creature_ai_events` and `creature_ai_scripts` | no | read only by the EventAI, which the creatures do not get |
| R1's `generic_scripts`, `conditions` and `broadcast_text` | no | read only by R1's scripts |

Verdict: nothing doubles; R1 needs no "the C++ runs" gate. Unloading the module (or `Enable = 0`) hands the four creatures to R1's
EventAI at their next load.

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (the flat cards) and every `test-cases/**` card on fork/tc/cards-new-way for Turtlhu,
Concavius, Gozzo, Liang, Jabiry, boss_concavius, concavius_summoner, the entries 92210-92213 and 63114, the four guids and the spell
ids of 1.1.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| flat `b294p8`, `b294pc8` and their copies in `test-cases/Temple-of-AhnQiraj`; `test-cases/**/hl-crystal` | the AQ40 twins' swap; a crystal | keep (overlap note) | they share 26638 Twin Teleport Visual only |
| flat `ar14` | Blackwing Lair | keep (overlap note) | 21341 in a comment only |
| `dim-alzzin` | Dire Maul | keep (overlap note) | they share 21157 Dark Channeling only |
| `gc-harlow` | Gilneas City | keep (overlap note) | it shares 30138 Shadow Shock only |
| `ar20`, `b294p3`, `b294pc3` | AQ40 | keep (overlap note) | they share 2148 only |
| `bm-harbinger`, `bm-harbinger-pali` | The Black Morass | keep (overlap note) | they read `aura+ 65114 16592` (Shadowform on another boss); their 35 % push (`hp_push` in `bm_cards.py`) is the model of 5.1's push |
| flat `a30p6k*`; `bm-aqir` | Naxxramas, Dire Maul, The Black Morass | keep (not this module) | 16429 is a creature id there, not Piercing Shadow |

No card names Concavius, its summoners, 92210-92213, 63114 or the guids. Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (24): W4, W5 (reading), F11-F15, P2 (a record), P8, P9, K5, B1, B2, N2 (a record), N3, N5, N6, S1-S6 (data), G1 (the event
  machinery, reading).
- **U** (5):
  - W3: `module unload` is a console command.
  - F9: the summon of a GM or an uninvolved bystander needs a third character (DECISIONS 1).
  - K1, K2: a kill by the boss needs a character out of god mode (DECISIONS 5).
  - N4: the summoners' fight is not played (DECISIONS 9).
- **M without a card** (1): W1, a log read for the lab (6.7).

## 4. Party

- **tu-concavius: One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Paladin (4.1). Alone, One is the
  whole threat list: the victim and every random target, so every summon is excluded (F8's forbid) and every aura lands on him.
- **tu-void-summon: One and Two** (`party = ["One", "Two"]`, `group = true`, `companion = [{ name = "Two", role = "dps" }]`, the
  grouped login recipe), Two the immortal bot as in `test-cases/Hateforge-Quarry` hq-hargesh-call (`.bot summon Two`, god mode on
  him). One tanks; Two is the player who is not the victim. How Two is kept 40-60 yd off during the pull is a lab point (7.6).
- **Survival:** `.god on` in the Setup (every hit stops at 1 hp) and `.modify hp 500000` on One (it sets health and max) before the
  pull. The boss's melee (1468-1926 per 2.4 s) and its spells take far less than that in the 90 s of the fight. Mana Burn takes One's
  mana and fears him (god mode does not stop either); One acts again after the fear (5.1).
- **Fire and frost:** the module has no `SpellHit`, so no card needs a fire or frost spell (F15). If a later fix adds a reaction,
  One casts it by `.cast <spell> triggered` at the boss, or Two is a Mage.
- **The push to 30 %:** a sized GM hit in the spell form, `.damage N 1 <Smite rank 1>` said from One, as `hp_push` in
  `test-cases/The-Black-Morass/bm_cards.py` (it corrects for the boss's 30 holy resistance; FALLBACK: 364578 hp).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.modify hp`, `.go creature`, `.go xyz`, `.npc info`, `.npc aiinfo`,
  `.list auras`, `.gps`, `.damage` (the push), `.die` (the camp clear and the kill), `.respawn`, `.unaura`. The walk in, the pull and
  the fight are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction | For One (Alliance) | For a Horde lead |
|---|---|---|---|---|
| Concavius 92213 | the boss | 14 (monster) | hostile | hostile |
| Gozzo, Liang, Jabiry 92210-92212 | the summoners | 16 (monster) | hostile | hostile |
| Burning Blade 4668, 4705 | trash in the camp | 554 | hostile | hostile |
| Bael'dun Digger 2989 | 83 yd off | 57 | friendly | hostile |

Lead faction: **One** (Alliance) on both cards. The module's units are hostile to both factions: neutral content, so One by
default. The spot lies in Horde-territory Mulgore by its neighbours (open check 6.5 confirms the zone and that no Horde guard
patrols within 150 yd; a guard there would turn the lead to Orko for tu-concavius). tu-void-summon needs a second character and trt
gives no second Horde one, so it is One and Two either way.

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| tu-concavius | `Concavius` | One | i1 / i2 / w2 | i3 / w1 | Setup; Pull; Fight; Form; Kill; Respawn; Restore | W2, N1, F1-F8, F10, P1, P3-P7, K3, K4, K6 | about 4 min |
| tu-void-summon | `Concavius` | One (with Two) | i1 / i2 / w2 | i3 / w1 | Setup; Pull; Warning; Restore | W2, F8 | about 2 min |

One card per scenario for both modes: no `-cpp` twin. The world proof is W2 (`.npc aiinfo`). Every clause expects the C++ value; the
checks the rows do not meet today carry a per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is
green). No check reads a module defect of 8.2: P2 and N2 are records, not checks.

Expected:
- C++: green.
- Rows today: the Pull is green (the default AI attacks too), and so are F8's forbid and P6's forbid (no summon, no Void Bolt at all);
  every other Fight, Form, Kill and Respawn check and N1 are red, expect-failed on i3 / w1 by R1. After R1: green.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; the runs share nothing. **Within one
world:** the boss is unique: tu-concavius and tu-void-summon run "not with" each other (each fights 2567951 and respawns it); no
global state is touched. **No further cut** (memory "Split cards for the lab"): tu-concavius could be cut at the form (Fight / Form-Kill),
but the form needs a boss already in a fight for P7 and a second pull doubles the camp clear; the default is one card (DECISIONS 1).

### 5.1 Card spec

Build both with a generator `test-cases/Turtlhu/tu_cards.py` that copies, as they stand, the `.list auras` reads `self_auras` /
`ult_has` / `ult_not` of `test-cases/Stratholme/st_cards.py`, the chat recorder of `test-cases/Arathi-Highlands/ah_cards.py`
(`CHAT_MSG_MONSTER_YELL` and `CHAT_MSG_MONSTER_SAY`), the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')`
first, then `.gps`, then a plain wait), `hp_push` and the swing record of `test-cases/The-Black-Morass/bm_cards.py`, the
`PLAYER_REGEN_DISABLED` fight clock of the Nerubian Overseer generator once it has one (the review's lesson), and the wire reads
(`attack start by`, `start ... by`, `spell ... by`, `aura+`) of the newer dungeon generators.

Each card's `[card]`:
- `dungeon = "Turtlhu"`, `family = "tu"`, `suites = ["Turtlhu"]`, `covers = ["modules/mod-wboss-turtlhu/"]`;
- `depends` = `core:modules/mod-wboss-turtlhu/`, the rows update `rows:<stamp of tu-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on i3 /
  w1) and the line `Lead faction: One (Alliance): the boss and its summoners are hostile to both factions`;
- `trash` = Burning Blade Summoner 4668 x2 and Burning Blade Invoker 4705 (cleared in the Setup), and what open check 6.5 adds.

Quotes cite the row ids. English text. No task ids in code comments.

Rules the cards keep:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature 2567951`, wait 8 s; the boss targeted by
  name (a frame late, then re-read); premises by `.npc info`; the camp cleared; `ClearTarget()`; `.gm off`, then **2 s before any
  `seen` / `gone` check** (a GM is sent objects a player is not; they leave the client only at the next visibility pass).
- **No `.event start`**: nothing hangs on a game event (G1).
- **benilla is the client**: the yells, the say, the "dies" line and the `.npc info` respawn line as the client shows them are
  assumptions until a first run records them; every quote of a text says "benilla, unverified" until then (7.1).
- **A chat forbid needs a chat line in its window**: every step with a forbid ends with a `gps_probe` before its last mark; windows
  close on the end mark.
- **No `wait_for` on a line one mode may never produce**: the yells, the spells and the form never come on a rows world today; every
  window is a clock window from mark `a`, `h`, `d` or `r`. The only `wait_for` is the Pull's `attack start by 92213 on player`, which
  both modes produce.
- **The fight clock** `a` is stamped in the client at `PLAYER_REGEN_DISABLED` by the watcher frame, armed first in the Setup (a
  stamp after the wire `wait_for` runs about 3.3 s late); the runner's own stamp is logged as a fallback, and a forbid on "the
  fallback clock was used" makes the run red.
- **Timer windows:** each C++ time `T` (from `bt:42-55`) is judged in `a+T-1 .. a+T+1.5`: the C++ fires on the first update past `T`;
  R1's precise EventAI timers fire on the same update; the 1.5 s upper edge also holds a rows spell-list tick of 1.25-1.35 s if the
  R1 builder chooses a spell list for any ability (DECISIONS 8). A random time `T1-T2` is judged in `a+T1-1 .. a+T2+1.5`. Windows of
  `DoCast` abilities are "at least one line", because the C++ itself loses a cast that collides (F11).
- **Face, then swing**: after every hop, fear or self read, `TargetByName('Concavius')`, a face, then `AttackTarget()` (`swing
  refused: facing` otherwise).
- **A respawned creature appears at its spawn point**: after `.respawn`, `.go creature 2567951` and wait 3 s before reading it.
- **Count the "dies" lines**, not "You have slain".
- **Played where a player can**: the walk in, the pull, the attack, the fight; GM only for god mode, the health pool, the reads, the
  push to 30 % (FALLBACK), the kill (`.die`, FALLBACK) and the Restore.
- **Every window hangs on a mark set by the act and ends inside its step.**

The cards (played by One, 4.1):
- **tu-concavius** (guid 2567951). Lead faction: One (Alliance), because the boss and its summoners are hostile to both factions.
  - Setup: the watcher frame armed (the fight clock, the swing record, the chat recorder); `.gm on`, `.god on`; `.go creature
    2567951`, wait 8 s; `TargetByName('Concavius')`: if dead, `.respawn` and wait 3 s (FALLBACK, 7.4); premises: alive, not in
    combat, `.npc info` "Entry: 92213" and "Faction: 14", no `aura+`/UnitBuff 16592 on it (`.unaura 16592` FALLBACK, P9); `.npc
    aiinfo` recorded and its class as the world's premise (W2); N1: `TargetByName('Gozzo')`, `.list auras` "id: 21157 ", the same
    for Liang and Jabiry (`expect_fail` i3 / w1: R1); N2: the record of `spell 21157 by 9221x` lines over 3 s; the camp cleared:
    `TargetByName` and `.die` for Gozzo, Liang, Jabiry, both Burning Blade Summoners and the Invoker (FALLBACK, 1.2); `.list auras`
    on One without 26049, 22687, 16429, 15269, 17483 (`.unaura` each first, FALLBACK); `UnitManaMax('player')` and
    `UnitHealthMax('player')` recorded; `.modify hp 500000` on One (`TargetUnit('player')` first); a `gps_probe` (s0) of the boss's
    spot; `.go xyz` 32 yd from s0 on the open side (Lua-built from s0; the side a lab point, 7.5); `ClearTarget()`; `.gm off`; wait
    2 s. `forbid_err` from Setup.
  - Pull (F1, F14, mark `a`): One walks toward the boss (`trt walk` to s0) until `wait_for` wire `attack start by 92213 on player`
    (15 s); `a` is the client stamp of `PLAYER_REGEN_DISABLED`; `TargetByName('Concavius')`, face, `AttackTarget()`. F1: the yell
    "Let the void claim you..." in a-1..a+2. A forbid of wire `attack start by` any other entry on player in a..a+90, ending on a
    `gps_probe`.
  - Fight (F2-F8, F10; every check `expect_fail` i3 / w1: R1, but F8's forbid):
    - F2: `start 29155 by 92213` first in a+2..a+7.5; 3 to 9 lines in a+2..a+29.
    - F3: `start 17483 by 92213` first in a+3..a+7.5.
    - F4: `start 15269 by 92213` first in a+5..a+17.5.
    - F5: `start 16429 by 92213` in a+11..a+13.5; `.list auras` on One at a+16 "id: 16429 ".
    - F6: `start 22709 by 92213` first in a+11..a+17.
    - F7: `start 26638 by 92213` and the yell "Embrace the void!" in a+19..a+21.5.
    - F8: no `spell 21150 by 92213` in a+18..a+23 (One is the victim and alone), ending on a `gps_probe` (passes on both modes today;
      it judges the victim's exclusion once R1 makes the warning fire on rows).
    - F10: `UnitMana('player')` read at a+28; `start 26049 by 92213` and the yell "Perish." in a+29..a+31.5; `UnitMana('player')` at
      a+32 at least 700 lower; `.list auras` on One at a+32 "id: 26049 " (the fear).
    - Every `.list auras` read is a self read (`TargetUnit('player')` first), then `TargetByName('Concavius')`, face and
      `AttackTarget()` again; the reads sit 1 s or more off every judged window edge of another ability.
  - Form (P1-P7; mark `h`): at a+40 (the fear over; `TargetByName('Concavius')`, face, `AttackTarget()`), `hp_push` to 29 %
    (marks `h0` at its start and `h` on the tick that sees the boss under 29.25 %; FALLBACK: 364578 hp). Checks:
    - P1: `aura+ 92213 16592` and the yell "Bask in the power of the infinite void!" in h-1.5..h+1.5; no `aura+ 92213 16592` in
      a..h0.
    - P2: the record of `aura+ 92213 2148` and `spell 26546 by 92213` in h-1.5..h+20 (not judged).
    - P3: `start 30138 by 92213` first in h+4..h+11.5; 2 to 4 lines in h+4..h+25.
    - P4: `start 22687 by 92213` in h+10.5..h+14; `.list auras` on One at h+14.5 "id: 22687 ".
    - P5: at least one gap under 2.8 s between two `start 17483 by 92213` lines in h+1..h+20; F3's contrast: no gap under 2.9 s in
      a..h0.
    - P6: no `start 22709 by 92213` in h+2..h+25, ending on a `gps_probe`.
    - P7 (with F7 / F10): `start 26638 by 92213` and "Embrace the void!" in a+49..a+51.5, `start 26049 by 92213` and "Perish." in
      a+59..a+61.5 (in form when `h` < a+49; when the push ends later, the second cycle is judged as F7 / F10 only, a lab point 7.3).
  - Kill (K3, K4; mark `d`): at the later of h+26 and a+63: `TargetUnit('player')`, `.modify hp 500000`; `TargetByName('Concavius')`;
    `.die` (mark `d`; FALLBACK: 364578 hp). Checks: the say "Void... awaits." in d..d+2 (K3; `expect_fail` i3 / w1: R1); exactly one
    "Concavius dies." line in d..d+3; `.npc info` on the corpse at d+3: the respawn delay is 3d, 4d or 5d (K4; `expect_fail` i3 /
    w1: R1).
  - Respawn (K6; mark `r`): `.gm on`; `TargetByName('Concavius')`, `.respawn` (mark `r`); the yell "Make your peace mortals, void
    approaches!" in r..r+5 (`expect_fail` i3 / w1: R1), ending on a `gps_probe`; `.go creature 2567951`, wait 3 s; premise alive, no
    16592 on it.
  - Restore: `.gm on`; `.respawn` for each of Gozzo, Liang, Jabiry, the two Burning Blade Summoners and the Invoker (by `.go xyz` to
    each corpse's spot and `TargetByName`, or the spot's nearest corpse); if the boss is alive with 16592 or in combat (an aborted
    run): `.die` and `.respawn` it; `.unaura` 26049, 22687, 16429, 15269, 17483 on One; `.modify hp` back to One's own max (read in
    the Setup); `.god off`. Nothing else to undo (no event, no item, no quest).
- **tu-void-summon** (guid 2567951). Lead faction: One (Alliance), with Two, because the boss is hostile to both factions and trt
  gives the second character only as Two.
  - Setup: as tu-concavius up to the camp clear (no N1 / N2 reads, the premises and W2 again); One `.gm off` 50 yd from s0 and Two
    summoned there (`.bot summon Two`, god mode on Two); premises: Two in the group, alive, `CheckInteractDistance('party1', 4)`
    true (Two near One); wait 2 s.
  - Pull (mark `a`): as tu-concavius; Two is told nothing (it follows its master; how it is kept 40-60 yd off the boss is a lab point,
    7.6).
  - Warning (F8; `expect_fail` i3 / w1: R1): exactly one `spell 21150 by 92213` line in a+19..a+22.5 (Two, the one living player in
    75 yd who is not the victim; two lines would mean the victim was not excluded); `CheckInteractDistance('party1', 3)` true at
    a+23 (Two within 10 yd of the boss's close point, One in melee); a record of the same read at a+18.
  - Restore: `.gm on`; Two out of the group and dismissed as in hq-hargesh-call; `TargetByName('Concavius')`, `.die` and `.respawn`
    (no form was taken, but the fight must end), `.go creature 2567951`, wait 3 s, premise alive; the camp respawned as in
    tu-concavius; `.unaura` 26049 on One; `.modify hp` back; `.god off`.

## 6. Open checks (the lab, read-only)

Seven points (five SELECT groups and two file or log reads). Answer per world in the port notes,
then a section 9.x here. Points 1, 2 and 5 decide whether a world can run the cards.

1. The templates as each world has them (1.1, 4.1, S3):
   ```sql
   SELECT `entry`, `name`, `level_min`, `rank`, `health_min`, `mana_min`, `faction`, `unit_flags`, `loot_id`, `spell_list_id`, `detection_range`, `leash_range`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (92210, 92211, 92212, 92213, 63114);
   ```
   Expected: as `w0510` / `w0511`: 92213 faction 14, loot 2000376, `ai_name` '', 'boss_concavius'; 92210-92212 faction 16, loot
   2000142, 'concavius_summoner'; 63114 'EventAI', no script.
2. The spawns, their respawn state and any event tie (S1, S2, G1, the Setup):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `movement_type`, `spawn_flags` FROM `creature` WHERE `id` IN (92210, 92211, 92212, 92213, 63114);
   SELECT * FROM `game_event_creature` WHERE `guid` IN (2567951, 2567309, 2567313, 2567315);
   SELECT * FROM `pool_creature` WHERE `guid` IN (2567951, 2567309, 2567313, 2567315);
   SELECT * FROM `creature_respawn` WHERE `guid` IN (2567951, 2567309, 2567313, 2567315);   -- the DB that holds it
   ```
   Expected: the four spawns of `cre`; no event or pool row; no pending respawn (all alive) on a world that runs the cards.
3. The spells' indexes and flags (1.1, `st`, `w0614`):
   ```sql
   SELECT `entry`, `name`, `castingTimeIndex`, `durationIndex`, `rangeIndex`, `effectRadiusIndex1`, `effectRadiusIndex2`, `effectImplicitTargetA1`, `effectImplicitTargetB1`, `customFlags` FROM `spell_template` WHERE `entry` IN (21341, 22709, 26049, 16592, 17483, 30138, 2148, 26546, 16429, 22687, 15269, 26638, 29155, 21150, 21157);
   ```
   Expected: as `st`; 16592 `customFlags` 1024, 17483 and 29155 128. The milliseconds and yards of each index from the DBC tables
   (Void Bolt's and Piercing Shadow's cast times decide F6's window; the fear's duration decides when One acts again, 5.1).
4. The EventAI and R1's block (R1):
   ```sql
   SELECT `id`, `creature_id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` IN (92210, 92211, 92212, 92213, 63114) OR `id` BETWEEN 5502401 AND 5502499;
   SELECT `id` FROM `creature_ai_scripts` WHERE `id` BETWEEN 5502401 AND 5502499;
   SELECT `id` FROM `generic_scripts` WHERE `id` BETWEEN 5502401 AND 5502499;
   SELECT `condition_entry` FROM `conditions` WHERE `condition_entry` BETWEEN 5502401 AND 5502499;
   SELECT `entry` FROM `broadcast_text` WHERE `entry` BETWEEN 5502401 AND 5502499 OR `entry` IN (66111, 66112);
   ```
   Expected today: no EventAI row; the block empty in every table; 66111 and 66112 as `btx`.
5. The spot and what is near it (1.2, 4.1, the Pull's forbid):
   ```sql
   SELECT c.`guid`, c.`id`, t.`name`, t.`level_min`, t.`faction`, c.`position_x`, c.`position_y`, c.`position_z`, c.`spawntimesecsmin` FROM `creature` c JOIN `creature_template` t ON t.`entry` = c.`id` WHERE c.`map` = 1 AND c.`position_x` BETWEEN -2120 AND -1810 AND c.`position_y` BETWEEN 390 AND 700;
   ```
   Expected: the module's four, 27748, 27750 (4668), 28306 (4705), the Bael'dun Diggers 2989 to the south and the 13836 / 13837 /
   4705 group about 100 yd north. Plus, in the lab, `.gps` at the boss: the zone and area (western Mulgore expected) and whether a
   Horde guard patrols within 150 yd (4.1). The Setup's 32 yd spot is picked on the side with no hostile spawn within 30 yd (7.5).
6. The configuration of each world (W1, W2): `mod-wboss-turtlhu.Enable` in its module conf (1 on i1 / i2 / w2; the module not
   installed or 0 on i3 / w1). A read of the files, no change.
7. The startup line per world (W1): the world log after start, `[mod-wboss-turtlhu]` "registered" on i1 / i2 / w2; on i3 / w1 no such
   line, and "Script not found" for 'boss_concavius' / 'concavius_summoner' or none.

## 7. Notes for the first runs, lab questions

1. benilla texts: the six yells, the say "Void... awaits.", "Concavius dies." and the `.npc info` lines are recorded on the first
   C++ run; the cards' quotes follow the record.
2. Wire tags: every judged boss cast here but 21150 is non-triggered, so it sends `SMSG_SPELL_START` (`start X by 92213`) even when
   the cast is later cancelled; 21150 is triggered and sends only the go. If the wire tag `spell X by` reads only the start, F8 falls
   on both modes: then the card reads the server trace `spell_go` for 21150 instead, and tu-void-summon's distance read carries F8.
3. The push's time: `hp_push` from a+40 takes some seconds (364578 hp, the 30 resistance). If `h` lands after a+49, P7's second cycle
   is out of form; the generator then judges P7 on the third warning (a+79..a+81.5) and the Kill moves to a+83.
4. `.respawn` on the dead boss: whether `Respawn()` runs `JustRespawned` (`Cr:939`, the respawn branch; K6) and clears the saved
   respawn time (open check 2's `creature_respawn` after a Restore: expected none).
5. The 32 yd spot: from the live `.gps` of the boss, on the side open check 5 shows clear of the camp's trash; if something else
   pulls, the Pull's forbid names it.
6. Two in tu-void-summon: a bot follows its master and is frozen while the master is GM. Whether Two can be left 40-60 yd off the boss
   at the pull (One drops GM out of Two's reach, then walks away from it) or simply follows One into the fight decides only the
   a+18 record; the judged count holds either way, as long as Two is not the victim (One holds the threat; a Two who takes it makes
   One the summoned player, still one line).
7. Mana Burn's fear moves One away from the boss for its duration (open check 3); the Form's push waits for a+40. If the fear is
   longer, the generator moves the push to its end.
8. `.list auras` while feared or stunned (Blackout): chat commands work in both; the first run confirms it at a+32.

## 8. Coverage check (Opus)

Independent inventory of the module (2 names, 2 structs, 9 hooks with the dead one, 323 + 22 lines of C++, the README and the conf)
against the world rows on fork/1181dev 4c067fa80 and the core AI, spell and script code.

### 8.1 Every row to its card

Read by a card: W2, N1, F1, F2, F3, F4, F5, F6, F7, F8, F10, P1, P3, P4, P5, P6, P7, K3, K4, K6 (tu-concavius; F8 and W2 also
tu-void-summon).

No card: M: W1 (log read, 6.7); E: W4, W5, F11, F12, F13, F14, F15, P2, P8, P9, K5, B1, B2, N2, N3, N5, N6, S1, S2, S3, S4, S5,
S6, G1; U: W3, F9, K1, K2, N4.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/turtlhu-module`); none changes what the cards judge on their path but
item 1 (P2 becomes a check once it is fixed, DECISIONS 2).

1. **Medium.** `bt:137-138`: the Periodic Shadow Storm 2148 is never applied. `DoCast(16592)` makes Shadowform the current generic
   spell until the next spell tick (`Sp:3684-3685`), so `DoCast(2148)` finds the boss casting and returns (`CAI:354-359`), and
   `in_shadow_form = true` means it is never tried again. The form's anti-ranged storm (26546 every 9 s on players 25-45 yd away) is
   missing from the fight. Fix: `DoCast(m_creature, SPELL_PERIODIC_SHADOW_STORM, true)` (triggered), or cast 2148 first.
2. **Low.** `bt:62-65` with `w0614:2434`: Shadowform has `SPELL_CUSTOM_NOT_REMOVED_ON_EVADE`, so it survives an evade, while `Reset`
   clears `in_shadow_form`: back at full health the boss keeps -20 % melee taken and +20 % shadow done, casts Void Bolt again, and
   at 30 % yells and casts the form again. Fix: `Reset` removes 16592 (and 2148 once item 1 is fixed), or the flag follows the aura.
   The rows copy the same behaviour (P9).
3. **Low.** `bt:293-296`: the summoner casts its triggered channel 21157 again **on every update** out of combat; each new channel
   replaces the last (a go packet and an aura update to every client in range, about ten a second per summoner, three summoners).
   Fix: cast only when `!m_creature->HasAura(21157)` (or a `creature_addon` aura). R1 refreshes it only when missing (D5).
4. **Low.** `bt:299-303`: `void EnterCombat()` has no `Unit*`, so it is not `ScriptedAI::EnterCombat(Unit*)` and never runs: Jabiry
   never says 66112 (a line written for a summon scene that does not exist). Fix: `void Aggro(Unit*) override` (or `EnterCombat(Unit*)
   override`); then R1 adds an AGGRO TALK 66112 on 92212.
5. **Low.** `bt:291-298`: the summoner's `UpdateAI` never calls `SelectHostileTarget`: it keeps its first victim whatever the threat,
   and ends a fight only through the core (leash 40, the 24 s unreachable timer, leaving combat). Fix: `if
   (!m_creature->SelectHostileTarget() || !m_creature->GetVictim()) return;` before the melee.
6. **Low.** `bt:179-234`, `bt:142-154`: the `DoCast` abilities re-arm their timers when the cast was skipped (Blackout, Shadow Bolt,
   Piercing Shadow, Shadow Shock): each one that comes due in the same update as an earlier cast, or during Piercing Shadow's or Void
   Bolt's cast time, is lost; and the warning's and the burn's interrupt cancels an instant prepared earlier in the same update whose
   timer was already re-armed (Drain Life). Fix: `DoCastSpellIfCan` and re-arm only on `CAST_OK`.
7. **Low (design).** `bt:239-249`: the summon list is every living player within 75 yd, GMs, bystanders, friendly players and players
   who never touched the fight included. Fix: the threat list, or skip `IsGameMaster()` and players not in combat with the boss.
8. **Trivial.** `bt:265-271`: `VoidBolt_Timer -= diff` wraps below 0 in form (harmless: the timer is reset before it is read again).
   Fix: skip the decrement in form.
9. **Trivial.** `bt:237`: the warning's test `(ManaBurn_Timer - 10000) <= diff` rests on the unsigned wrap below 10 s. It works.
   Fix: a separate warning timer, or `ManaBurn_Timer <= 10000 + diff && ManaBurn_Timer >= 10000`.
10. **Trivial.** `bt:115-119`: the DRRS `if` has no braces and a blank line before its body; the behaviour is right. Fix: braces.
11. **Trivial.** `bt:59, 69, 105, 135, 250, 256`: the yells are hard-coded literals, not `broadcast_text`. Fix: text rows (R1 adds
    them) and `DoScriptText`.
12. **Doc.** `readme`: line 3 carries a task token in parentheses (no task names in code or docs of the module). Fix: drop it.

No dangling-pointer risk: no `Unit*` or `Player*` is kept across updates; the warning's list lives inside one update.

- **R1 (high): the rows package `tu-rows`** (ids **5502401-5502499**, checked free: `git grep -E "55024[0-9]{2}"` in `sql/`,
  `modules/` and `src/` on fork/1181dev 4c067fa80 finds only two float literals (in `20260603094447` and `20260618114919`), no id;
  no `test-cases/*/SHEET.md` on fork/tc/cards-new-way ec2425b51 names one; no `Claude outputs/d6-wip/` package names one (the
  nearest: Snowball 5502301-5502399, Pompa 5502101-5502199, Nerubian Overseer 5502001-5502099); all below 16777215). What it writes:
  - `creature_template` 92210, 92211, 92212, 92213: `ai_name` 'EventAI' (`script_name` kept; inert on a C++ world, 1.10).
  - `broadcast_text`, chat type yell: 5502401 "Let the void claim you...", 5502402 "Make your peace mortals, void approaches!",
    5502403 "Your struggle is futile.", 5502404 "Bask in the power of the infinite void!", 5502405 "Embrace the void!", 5502406
    "Perish.". The death say uses 66111 as it is.
  - `conditions`: 5502411 IS_ALIVE 46; 5502412 SOURCE_SELECTS_TARGET 67 with the reverse flag; 5502413 DISTANCE 38 value1 75 value2
    2 (3D); 5502414 AND of 5502411, 5502412, 5502413; 5502415 IS_PLAYER 28 value1 1; 5502416 LEVEL 15 value1 50 value2 1; 5502417
    AND of 5502415 and 5502416.
  - `creature_ai_events`, creature 92213, every timer `EFLAG_PRECISE` and repeatable, the ids in the C++'s order within an update:
    - 5502421 AGGRO -> 5502421 (TALK 5502401) (F1);
    - 5502422 HP 30 / 0, once -> 5502422: TALK 5502404, INTERRUPT_CASTS 5, CAST_SPELL 16592 on self, SET_PHASE 44 to 1 (and 2148
      only if DECISIONS 2 fixes both) (P1);
    - 5502423 TIMER_IN_COMBAT 6000-10000 / 6000-10000, phase 1 only -> CAST_SPELL 30138 on self (P3);
    - 5502424 TIMER_IN_COMBAT 12000 / 12000, phase 1 only, `EFLAG_CHECK_RESULT` -> CAST_SPELL 22687 on target 1, `CF_AI_CAST_PATH` (P4);
    - 5502425 TIMER_IN_COMBAT 3000-6000 / 3000-6000, `EFLAG_CHECK_RESULT` -> CAST_SPELL 29155 on target 1, `CF_AI_CAST_PATH` (F2);
    - 5502426 TIMER_IN_COMBAT 6000-16000 / 6000-12000 -> CAST_SPELL 15269 on target type 4 (F4);
    - 5502427 TIMER_IN_COMBAT 4000-6000 / 3000-6000, phase 0 only -> CAST_SPELL 17483 on type 4 (F3);
    - 5502428 TIMER_IN_COMBAT 0-3000 / 1500-3000, phase 1 only -> the same cast (P5, D10);
    - 5502429 TIMER_IN_COMBAT 12000 / 12000 -> CAST_SPELL 16429 on type 4 (F5);
    - 5502430 TIMER_IN_COMBAT 20000 / 20000 / 30000 / 30000 -> 5502430: INTERRUPT_CASTS, CAST_SPELL 26638 on self,
      START_SCRIPT_FOR_ALL 68 (`datalong` 5502451, `datalong2` 3 players, `datalong4` 75, `dataint` 5502414), TALK 5502405 (F7, F8);
    - 5502431 TIMER_IN_COMBAT 30000 / 30000 / 30000 / 30000 -> 5502431: TALK 5502406, INTERRUPT_CASTS, CAST_SPELL 26049 on self (F10);
    - 5502432 TIMER_IN_COMBAT 12000 / 12000 / 9000 / 12000, phase 0 only, `EFLAG_CHECK_RESULT` -> CAST_SPELL 22709 on target 1,
      `CF_AI_CAST_PATH` (F6, P6);
    - 5502433 KILL, `EFLAG_KILL_ANY_VICTIM`, condition 5502417 -> 5502433: TALK 5502403, CAST_SPELL 21341 on self, `CF_AI_CAST_PATH`
      (K1);
    - 5502434 DEATH, `EFLAG_RANDOM_ACTION`: actions 5502434, 5502435, 5502436, each TALK 66111 then SET_RESPAWN_DELAY 100 with
      `datalong` 259200 / 345600 / 432000 and `datalong2` 1 (K3, K4);
    - 5502437 SPAWNED mode 2 -> TALK 5502402 (K6).
  - `creature_ai_events` 5502441, 5502442, 5502443 (creatures 92210, 92211, 92212): TIMER_OOC 0 / 0 / 1000 / 1000, precise,
    repeatable -> 5502441: CAST_SPELL 21157 on self, `CF_TRIGGERED | CF_AURA_NOT_PRESENT` (N1).
  - `generic_scripts` 5502451 (source = the found player, target = the boss, `SC:3397-3401`): CAST_SPELL 21150 triggered, the boss the
    caster and the player the target (the swap flags) (F8).
  - Quest scripts: none (the module has no quest).
  - Every id checked free again by `scripts/package_gate.py` before its hand-off; the exact layout of each step (the swap flags, the
    phase mask column, how ticked and precise rows share one update's order) is the builder's, against `SMh` and `EAI`.
  - **What rows cannot express here** and the exact core requests (none blocks R1): "a condition, true when the source unit's
    `GetVictim()` is the target" (D7); "IS_PLAYER value1 2 = a player, or a pet or totem" (D9); "SET_EVENT_TIMER: event B takes
    event A's remaining time" (D10); "`EFLAG_PRECISE` for EVENT_T_HP" (D11).
  - Post-check: on a rows world the boss yells, drains, bolts, blacks out, pierces, void-bolts, warns and summons, burns, takes the
    form with its shocks and veils, says its death line, keeps its 3-5 day respawn and yells at the respawn; the summoners channel;
    tu-concavius and tu-void-summon turn green on i3 / w1 and their R1 `expect_fail`s are lifted.
- **R2 (low, not the module's): the orphan template 63114** (`w0510:2114`): a second Concavius with `ai_name` 'EventAI' and no events,
  the same loot, spawned nowhere. A data clean-up outside this package (DECISIONS 10).
- **R3 (low, not the module's): the base loot table 92213** is read by no template since `loot_id` moved to 2000376 (`w0511`). A
  clean-up outside this package (DECISIONS 10).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | F2-F7, F10, P1, P3-P5, K3, K4, K6, N1 fall on no line, yell or aura in the window (rows today); F3 / P5 also on the wrong bolt rate; F8 (tu-concavius) on a summon of the victim; F8 (tu-void-summon) on none or two summons; P6 on a Void Bolt in form; K4 on a delay other than 3, 4 or 5 days (rows today: 5 min) |
| 2. GM-set vs played | (the character: 4.1) played: the walk in, the pull, the attack and the fight; GM-set: the hops, the camp clear, god mode, the health pool, the reads, the push to 30 %, the kill, the respawn, the Restore |
| 3. places a player cannot reach | none: the boss stands on open ground |
| 4. which world | W2: `.npc aiinfo` names the script on a C++ world and not on a rows world (a premise per world) |
| 5. shortcut kills | `.die` on the boss (FALLBACK, 364578 hp; `JustDied` runs as at a real kill) after every timed ability and the form were judged; `.die` on the summoners and the camp in the Setup (not the subject); the push to 30 % is a GM hit |
| 6. anchored windows | the fight windows hang on `a` (the client's `PLAYER_REGEN_DISABLED`), the form's on `h`, the kill's on `d`, the respawn's on `r`; clock windows only, no `wait_for` but the pull's |
| 7. scaled | none (the real timers; the health pool is One's, the boss's health is pushed, not scaled) |
| 8. what the card does not see | the E and U rows (section 3); the summon of a GM or bystander; the kill reaction; the summoners' fight; the lost casts (they are allowed for, not counted) |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on rows today "Script not found" is the start's, before the run |
| 10. staleness | `depends` = `core:modules/mod-wboss-turtlhu/`, `rows:<stamp of tu-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop to the boss, the premises, the summoners' read, the camp clear (it would pull with the boss), `.god on`, the health pool, one hop 32 yd off; no event start |
| 12. the lead's faction | One (Alliance): the module's units are hostile to both factions; the zone check (6.5) can only turn tu-concavius to Orko if a Horde guard patrols near (4.1) |

## DECISIONS (for the reviewer; the default first)

1. Two cards or one, and F9.
   - Default: **two cards**: tu-concavius (One alone: every random target and aura is One's, and the victim's exclusion is a forbid)
     and tu-void-summon (One and Two: the summon itself). F9 U.
   - Alternative: one card with Two through the whole fight (the random targets then split between One and Two, so the aura reads
     of F5 go and the warning is judged in the same run); or a third character, not in the fight, for F9.
2. The Periodic Shadow Storm 2148 (P2, D6, item 1).
   - Default: fix the module (2148 cast triggered right after the form); R1 copies the fixed behaviour; P2 turns from a record into
     a check (`aura+ 92213 2148` in h-1.5..h+1.5 and `spell 26546 by 92213` only with a player 25-45 yd off, so a check of the aura
     only).
   - Alternative: keep the C++ as it is (no storm); R1 leaves 2148 out; P2 stays a record.
3. The summoners' channel (N1, N2, D5, item 3).
   - Default: fix the module (cast only when the aura is missing); R1 refreshes it once a second when missing.
   - Alternative: keep the C++ and let R1 copy the recast with a precise OOC timer at the shortest repeat (the same noise).
4. "But the victim" (F8, D7).
   - Default: R1 uses the reversed SOURCE_SELECTS_TARGET; the core request is filed only if a run shows a summoned victim.
   - Alternative: file the core request now (a condition "the target is the source's victim") and R1 uses it.
5. The kill reaction (K1, K2, D9).
   - Default: U; R1 writes it with IS_PLAYER value1 1 and LEVEL 50+; the core request for the exact pet-or-totem test only if wanted.
   - Alternative: a third card in which a level 60 character out of god mode stands in the boss's area spells until it dies (the
     yell and the volley judged), and the core request filed.
6. The first Shadow Bolt in form (D10).
   - Default: open, the core request filed with the rows (SET_EVENT_TIMER takes another event's remaining time), unless the builder finds rows that say it today; no divergence is accepted.
7. The 30 % check on the 500 ms tick (D11).
   - Default: open, the core request filed with the rows (`EFLAG_PRECISE` for EVENT_T_HP), unless the builder finds rows that say it today (e.g. a precise timer gated on the health condition); no divergence is accepted.
8. The rows timers.
   - Default: precise EventAI timers (equal to the C++ within one update, the same lost-cast semantics).
   - Alternative: a spell list for the plain casts (ticks of 1.25-1.35 s; the windows hold it, but a spell list retries a failed
     cast, so the `DoCast` losses would not be copied).
9. The summoners' fight (N4, item 5).
   - Default: U; the module fix of item 5 left as a note (no card fights them).
   - Alternative: fix item 5 and add a card step that pulls one summoner and reads its target.
10. R2 and R3 (the copy 63114, the orphan loot table 92213).
    - Default: leave them (not the module's); noted here only.
    - Alternative: a data clean-up outside this package.
11. Module defects 1-12.
    - Default: items 1 and 3 fixed on `fix/turtlhu-module` (each copied into R1); items 2 and 4-12 notes.
    - Alternative: fix all; each behaviour change (2, 4, 5, 6, 7) copied into R1 in the same package and the cards' windows
      tightened where a lost cast no longer happens.

## Counts

50 mechanic rows: M 21, E 24, U 5. 20 of the 21 M are read by the cards; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (21) | W1, W2, F1, F2, F3, F4, F5, F6, F7, F8, F10, P1, P3, P4, P5, P6, P7, K3, K4, K6, N1 |
| E (24) | W4, W5, F11, F12, F13, F14, F15, P2, P8, P9, K5, B1, B2, N2, N3, N5, N6, S1, S2, S3, S4, S5, S6, G1 |
| U (5) | W3, F9, K1, K2, N4 |

D: 17:

| Class | Count | D |
|---|---|---|
| rows wrong | 4 | D1, D2, D3, D4 |
| module wrong | 2 | D5, D6 |
| open | 4 | D7, D9, D10, D11 |
| equal on both | 7 | D8, D12, D13, D14, D15, D16, D17 |

Module defects: 12 items: medium 1 (item 1, the storm never cast), low 6 (items 2-7), trivial 4 (items 8-11), doc 1 (item 12); no
dangling pointer. Rows defects: 3 (R1 high; R2, R3 low and not the module's). Rows wip: **needed** (R1, one package `tu-rows`, ids
5502401-5502499, no quest scripts; four optional core requests: a "victim" condition, a pet-or-totem test, a timer hand-over, a
precise HP event).

Old cards: none of the module's; 15 spell-id hits keep with an overlap note, 3 creature-id collisions keep (section 2).

Open checks: 7 (6.1-6.7).

New cards: 2, led by One (Alliance):

| Folder | Cards |
|---|---|
| `Concavius` | tu-concavius, tu-void-summon |
