# Rares (maps 0 and 1, twelve spots, the world rares of `mod-wboss-rares`): the audit sheet

Opus 5.5 (the coverage check of the world boss module). Same structure as `test-cases/Dragons-of-Nightmare/SHEET.md` and
`test-cases/Dark-Reaver/SHEET.md`. A world boss module is done like a dungeon, by its module and not by flat cards: measure the
C++ first, then make the rows identical (rows that differ from the fixed C++ are a rows defect; where rows cannot say it, a
core request, not a divergence). Row ids (TG1, ML3 ...) are cited in the quotes of the cards to be generated; D-numbers are the
parity differences of section 1.15.

It covers the whole module `modules/mod-wboss-rares`: **twelve structs and twelve registered names** (`br:1050-1112`), one per
unit, one spawn each, no adds, no texts, no gameobjects:

| Spawn guid | Entry, name | Lvl, rank | Health | Faction | Map, zone, spot | Respawn (s) | Script name |
|---|---|---|---|---|---|---|---|
| 2563284 | 49001 Tarangos 'The Dampener' | 56, 2 | 27019 | 14 | 1, Azshara (2639.09, -5401.57, 87.97), wander 5 | 54000-86400 | boss_tarangos |
| 2565066 | 49002 Blademaster Kargron | 59, 2 | 31475 | 40 | 0, Burning Steppes (-7654.18, -1589.64, 150.95) | 54000-86400 | boss_blademaster_kargron |
| 2563304 | 49004 Mallon The Moontouched | 58 | 30182 | 14 | 1, Winterspring (5652.46, -4385.75, 842.29) | 54000-86400 | boss_mallon_the_moontouched |
| 2563305 | 49005 Grug'thok the Seer | 47 | 18425 | 38 | 1, Feralas (-5659.05, 1374.8, 78.45) | 54000-86400 | boss_grugthok_the_seer |
| 2565702 | 49006 Twilight-Watcher Crendus | 61, 0 | 29480 | 16 | 1, Silithus (-6554.62, 189.67, 29.77) | 300-600 | boss_twilight_watcher_crendus |
| 2565697 | 49007 The Wandering Knight | 55 | 26070 | 14 | 0, Western Plaguelands near Caer Darrow (1262.92, -2338.57, 58.76) | 54000-86400 | boss_the_wandering_knight |
| 2565698 | 49008 Crusader Larsarius | 61 | 30954 | 14 | 0, Eastern Plaguelands (2255.71, -4024.24, 102.3) | 54000-86400 | boss_crusader_larsarius |
| 2568713 | 80269 Kin'Tozo 'Exiled Bloodscalp Warlord' | 45 | 21987 | 28 | 0, Stranglethorn Vale (-13521.5, 507.57, 98.5), wander 5 | 54000-86400 | boss_kintozo |
| 2565699 | 49009 Zareth Terrorblade 'Demon Hunter' | 57 | 27861 | 14 | 0, Blasted Lands (-11889.9, -3087.96, 30.38) | 54000-86400 | boss_zareth_terrorblade |
| 2565701 | 49010 Jal'akar 'Dire Troll' | 50 | 22333 | 14 | 0, The Hinterlands (586.4, -3629.12, 116.61) | 54000-86400 | boss_jalakar |
| 2565700 | 49011 Explorer Ashbeard | 49 | 19587 | 14 | 0, Searing Gorge (likely; 6.9) (-6367.02, -1915.26, 275.85) | 54000-86400 | boss_explorer_ashbeard |
| 2576992 | 61498 M-0L1Y 'Weather Tracking Unit' | 47, 4 | 3200 | 90 | 1, far north of Winterspring, zone unknown (13977.4, -6458.33, 218.52), wander 4 | 86400-172800 | mob_molly_winterveil |

Every boss is a timer fight (`EventMap`): spells on random first timers and fixed repeats from its first update with a victim,
a failed cast retried every 100 ms; six of them have a one-time self buff below a health mark (`SPELL_ENRAGE` 28131, Kargron also
5256); Mallon changes form below 50 % (a visual, display 18750, a new spell set) and casts Regrowth below 10 %; Larsarius and
Zareth wear an aura from the pull; M-0L1Y runs two plain timers (Strike, Overclock). Eleven of the twelve call
`SetInCombatWithZone()` at the pull on an open-world map, which only logs an error (item 3).

**Count:** 82 mechanic rows: M 54, E 24, U 4. Every M row is read by a card. **Cards: 12** new (`ra-` prefix, free in
`test-cases/` and in the flat cards), one per unit: **ra-tarangos, ra-kargron, ra-mallon, ra-grugthok, ra-crendus, ra-knight,
ra-larsarius, ra-kintozo, ra-zareth, ra-jalakar, ra-ashbeard, ra-molly**; every title starts with `Rares:`. No old card covers
the module (section 2). **Rows today** (fork/1181dev **7bfc8d402**, the base world and every dated update): the twelve units have
`ai_name` '', their script names and `spell_list_id` 0, except M-0L1Y with **180181**; no EventAI row names any of them. On a rows
world eleven bosses are plain melee elites with no spell, aura, form change or enrage (AggressorAI), and M-0L1Y casts its spell
list (Shock, Frostbolt Volley) instead of Strike and Overclock. **A rows wip package is needed** (R1, section 8.2; free ids
**5503701-5503799**, do not build now). **D: 17** (rows wrong 5, module wrong 5, accepted 1, rows equal 6, open 0). **Module
defects: 10 items** (high 1, medium 2, low 3, trivial 3, doc 1). **Rows defects: 1** (R1 high; the spell list of 61498 folded
into it). **Core needs: none**; one trt need (a `world_noise` row) only if item 3 is not fixed before the first C++ run. **Lead
faction (4.1):** One, the level 60 Human Paladin (Alliance, alone): every unit is hostile to both factions on contested or
neutral ground.

Research only: no run, no MySQL, no lab, no live client. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-wboss-rares/` on fork/1181dev **7bfc8d402** (the module's last commit **bfc12d0a1**). This worktree is
  rares-sheet off fork tc/cards-new-way 52e008aa5; its module differs from fork/1181dev only in the loader's and the README's
  wording (four lines). 1114 + 22 lines of C++, the README and the conf:
  - `br` = `src/boss_rares.cpp` (1114):
    - `br:7` a stray comment `/* boss_taranaszz */`; `br:9-58` the spell enum; `br:60-103` the event enum.
    - `br:105-160` Tarangos; `br:162-219` Kargron; `br:221-322` Mallon (the phase enum `br:221-225`); `br:324-389` Grug'thok;
      `br:391-456` Crendus; `br:458-534` the Wandering Knight; `br:536-643` Larsarius; `br:645-711` Kin'Tozo; `br:713-793`
      Zareth; `br:795-871` Jal'akar; `br:873-929` Ashbeard; `br:931-984` the `GetAI` factories; `br:986-1048` M-0L1Y
      (`br:987-988` its two spells); `br:1050-1112` `AddSC_boss_rares`, twelve `Script` registrations.
  - `ldr` = `src/mod_wboss_rares_loader.cpp` (22): `ldr:15` reads `mod-wboss-rares.Enable` (default true); `ldr:17` logs
    "[mod-wboss-rares] disabled by mod-wboss-rares.Enable -- no script registered"; `ldr:20` calls `AddSC_boss_rares()`;
    `ldr:21` logs "[mod-wboss-rares] Rares's scripts registered from the module".
  - `readme` = `README.md` (17): the move out of `src/scripts/events/boss_rares.cpp`; `readme:3` carries a task token.
  - `conf` = `conf/mod-wboss-rares.conf.dist` (12): `mod-wboss-rares.Enable = 1`.
- **Core** (fork/1181dev 7bfc8d402):
  - `Sel` = `src/game/AI/CreatureAISelector.cpp:37-106`: a registered script wins; with `ai_name` '' a hostile unit gets
    AggressorAI (`Agg` = `src/game/AI/AggressorAI.cpp:29` the permit, `Agg:65-66` the spell list).
  - `SAI` = `src/game/AI/ScriptedAI.cpp`: `SAI:82-83` the spell list runs only in the base `UpdateAI` (every module struct
    overrides it, so a spell list is inert on C++); `SAI:88-106` `EnterEvadeMode` (`RemoveAurasAtReset`, `SetSpellsList`,
    `Reset()`); `SAI:108-112` `JustRespawned` (`Reset`).
  - `CAI` = `src/game/AI/CreatureAI.cpp`: `CAI:108-122` `CanCastSpell` (no range check on a self target); `CAI:128-177`
    `DoCastSpellIfCan`: `CAST_FAIL_IS_CASTING` while casting unless `CF_TRIGGERED`; `CF_FORCE_CAST` skips `CanCastSpell`;
    **`CAST_OK` once `CastSpell` is called, whatever the spell's own check returns** (`CAI:168-169`).
  - `Cre` = `src/game/Objects/Creature.cpp:2911-2934`: `SetInCombatWithZone` on a map that is not a dungeon logs "Creature
    entry %u call SetInCombatWithZone for map (id: %u) that isn't an instance." (`Cre:2934`) and returns.
  - `EAI` = `src/game/AI/CreatureEventAI.h` (the event types and flags); `SMh` = `src/game/ScriptMgr.h` (commands, target
    types).
  - `spa` = `src/scripts/spells/spell_paladin.cpp:222-234`: 24239's spell script (damage bonuses only, no health check), named
    by `20260721013813_world.sql:158`.
- **Rows** (fork/1181dev 7bfc8d402):
  - `ctb` = `sql/base/tw_world_creature_template.sql:119` (the base templates); `w0510` =
    `sql/database_updates/world/20260510092659_world.sql`: the `REPLACE` at `w0510:2243`, the twelve rows at `w0510:11578`
    (49001), `:11579` (49002), `:11581`-`:11588` (49004-49011), `:13252` (61498), `:13950` (80269); `w0510:11580` is 49003
    Xalvic, an EventAI unit that is not the module's (S6).
  - `w0511` = `20260511053220_world.sql`: the loot ids (`w0511:510796`, each unit keeps its own; 49006 -> 2000118 at
    `w0511:515228`; pickpocket 988012 at `w0511:517581`, `w0511:519124`).
  - `cre` = `sql/base/tw_world_creature.sql:58`, `:61`, `:62` (the twelve spawns); `cs` = `tw_world_creature_spells.sql:127`
    (180181 ': M-0L1Y': Shock 12553, target 1, flags 4, initial 0, repeat 10 s; Frostbolt Volley 8398, initial 3 s, repeat
    16 s); `ft` = `tw_world_faction_template.sql:51` (14 Monster; 16 -> 14; 28 'Troll, Bloodscalp'; 38 'Beast - Wolf'; 40 'Orc,
    Blackrock'; 90 'Demon': every one `hostile_mask` 1); `st` = `tw_world_spell_template.sql` (the spells, lines in 1.1).
  - No `creature_ai_events`, `creature_ai_scripts`, `game_event_creature`, `pool_creature`, `creature_addon`,
    `creature_linking` or `creature_movement` row names the twelve entries or spawns (the only EventAI row near the block is
    4900301, 49003's). No dated update names the guids. The module has no `sql/`. The id block **5503701-5503799** has no hit
    (`\b55037[0-9][0-9]\b`) on fork/1181dev in `sql/`, `modules/` or `src/`, in fork tc/cards-new-way, or in any of the 284
    entries of `Claude outputs/d6-wip/` (5503601-5503699 is Naxxramas-Opening's, the blocks below are taken).
- **Old cards**: trt `Claude outputs/karty/test/*.toml` (the flat cards) and every `test-cases/**` on fork/tc/cards-new-way
  (section 2).

## 1. Inventory

### 1.1 Units, spells, texts

| Unit | Entry | Spells the module casts (`st` line) |
|---|---|---|
| Tarangos | 49001 | Freeze 16350 (12642, a cone with a stun), Rend 17153 (13351) |
| Kargron | 49002 | Thrash 21919 (17184), Claw Cover 5256 (4419, a parry aura), Enrage 28131 (21502) |
| Mallon | 49004 | Moonfire 27737 (21255, an area round the caster, radius 19), "Wrath" = 27737 again (item 2), Transform Visual 24085 (18740), Healing Touch 25297 (19812), Regrowth 27637 (21159) |
| Grug'thok | 49005 | Lightning Bolt 15207 (11729), Lightning Shield 10432 (8397), Healing Stream Totem 10463 (8428, summons totem 3909) |
| Crendus | 49006 | Fireball 20678 (16337), Immolate 20294 (15987), Fire Nova 23462 (18229, radius 12) |
| the Wandering Knight | 49007 | Cleave 26350 (20565), Shield Block 12169 (9611), Spellstone 128 (300), Enrage 28131 |
| Larsarius | 49008 | Devotion Aura 10293 (8288), Holy Strike 17284 (13482), Hammer of Justice 10308 (8303), Holy Light 25292 (19808), Hammer of Wrath 24239 (18886, an enemy target) |
| Kin'Tozo | 80269 | "Enrage" 12686 (9935, `SPELL_RAGE`), Sunder Armor 11596 (9219), Enrage 28131 |
| Zareth | 49009 | Fire Shield 19626 (15374, triggers 19627), Evasion 15087 (11690), Slice and Dice 6434 (5470), Sweeping Strikes 12292 (9668), Immolate 20294 |
| Jal'akar | 49010 | Thunder Clap 11581 (9203), Knockback 19813 (15545), Demoralizing Shout 11556 (9179), Enrage 28131 |
| Ashbeard | 49011 | Demoralizing Shout 11556, Enrage 28131 |
| M-0L1Y | 61498 | Strike 11976 (9466), Overclock 46266 (24934, a 30 % self haste with a proc of 46267 'Stun') |

No texts (no `DoScriptText`), no summons by the module (Grug'thok's totem is the spell's), no gameobject, no saved variable,
no world state, no game event. Declared and unused: `SPELL_AOE_FEAR` 5246, `SPELL_POISON_BOLT` 22937, `SPELL_IMMOLATE1` 25309,
`EVENT_AOE_FEAR`, `EVENT_POISON_BOLT` (`br:29-30`, `br:53`, `br:77-78`; item 8).

### 1.2 The way in

Each unit has one spawn: `.go creature <guid>` lands a GM at its live spot (memory "Card click & leash": the hop follows a
wanderer, so Tarangos, Kin'Tozo and M-0L1Y are found where they walk). The Setup hops there GM on, reads `.npc info` (entry,
health, alive), takes a `gps_probe` of the unit and stands One 30 yd off on the open side (`.go xyz`, Lua-built from the
probe), then `.gm off`. Five units are grey to a level 60 (Kin'Tozo 45, Grug'thok 47, M-0L1Y 47, Ashbeard 49, Jal'akar 50) and
may not pull on their own, so every pull is One's: he walks to melee, `TargetByName`, `AttackTarget()`, and the mark is the
unit's own `attack start by <entry> on player`. What else is hostile at each spot is open check 6.9; the zone of Ashbeard's and
M-0L1Y's spots is lab question 7.1.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none, or `ldr:17` (Enable 0); a "Script not found" line per script name | none: the world log at start, open check 6.7 | E | n/a | none |
| W2 | the AI class tells the worlds apart | the unit's struct (`br:931-984`, `br:1046-1048`) | EventAI (R1, applied: `ai_name` 'EventAI', class CreatureEventAI) | Setup: `.npc aiinfo` on the unit, recorded; step Mode C++ wants its struct (boss_tarangosAI ... mob_molly_winterveilAI, 5.1), step Mode rows wants CreatureEventAI and not the struct; each expect-failed on the other mode's worlds | M | D15 | every card |
| W3 | the module unloaded while running | the AI stays on the live units until a reload | the rows from the next load | none: `module unload` is a console command | U | D16 | none |
| W4 | twelve structs, twelve names; the dead enums | `br:1050-1112`; `br:29-30`, `br:53`, `br:77-78` | n/a | none: reading (item 8) | E | n/a | none |
| W5 | the knob `Enable` (default 1) | `ldr:15`, `conf` | n/a | none: W2 proves the world; the conf value is open check 6.7 | E | n/a | none |

### 1.4 Every boss, "C"

Times are from the unit's first update with a victim (mark `a`, 5.1): every `UpdateAI` returns at once without a victim
(`br:129-130` and each struct's first lines), so the `EventMap` counts only fight time. A C++ timer `T` fires on the first update
after `T` ms of fight; a random first timer `lo-hi` is one `urand` draw in whole seconds. R1 copies each with an
`EFLAG_PRECISE` EventAI timer (initial `lo..hi`, repeat `R..R`) and `EFLAG_CHECK_RESULT` (no cooldown when the cast fails).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| C1 | the pull calls `SetInCombatWithZone()` on an open-world map: one `[err]` line per pull, nothing else | `br:121`, `:180`, `:248`, `:340`, `:407`, `:476`, `:553`, `:663`, `:730`, `:813`, `:891`; `Cre:2911-2934` | none (R1 copies the fixed form: no call) | every card's `forbid_err` from Setup: no "isn't an instance" line (after item 3's fix; DECISIONS 3) | M | D6 | every card but ra-molly |
| C2 | no AI step without a victim; timers from the first update with one | each `UpdateAI`'s first lines | EventAI combat timers (the same start) | none: the windows' base (mark `a`) | E | n/a | none |
| C3 | a failed cast retries every 100 ms; a cast due during another cast waits for its end | each `Repeat(100)`; `CAI:136-137` | `EFLAG_CHECK_RESULT`: retried every update | none: the windows carry the wait (5.1, "Timer windows") | E | D10 | none |
| C4 | the evade: `RemoveAurasAtReset`, `Reset()` clears every timer and flag; no spell from the unit after it | `SAI:88-106`, each `Reset` | EventAI's evade (R1: an EVADE row per unit where a flag, form or aura must go) | Evade step: `.gm on`; no `spell ... by <entry>` in e+2..e+15; `.list auras` on the unit at e+8 without the fight's auras (the card's list) | M | D1 | every card |
| C5 | melee | `DoMeleeAttackIfReady` in each struct | AggressorAI / EventAI melee | none: the core's swing on both modes | E | n/a | none |
| C6 | the evade's walk home and full heal | the core's `EnterEvadeMode` | the same core | none: the Re-pull reads the full health as a premise only | E | n/a | none |

### 1.5 Tarangos, "TG" (49001)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TG1 | Freeze 16350 on the victim, first 15-60 s, then 60 s | `br:123`, `br:137-145` | none (R1) | Fight: `spell 16350 by 49001` first in a+14..a+61.5, the next 59..61.5 s later | M | D1 | ra-tarangos |
| TG2 | Rend 17153 on the victim, first 10-45 s, then 45 s | `br:124`, `br:146-153` | none (R1) | Fight: `spell 17153 by 49001` first in a+9..a+46.5, the next 44..46.5 s later; `.list auras` on One 3 s after the first: "id: 17153 " | M | D1 | ra-tarangos |
| TG3 | Battle Shout 9128 in `spell_id1` | not cast by the module | not cast | none: a template field for a charmed unit's bar | E | n/a | none |

### 1.6 Kargron, "KG" (49002)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KG1 | Thrash 21919 at the victim, first 5-30 s, then 30 s | `br:182`, `br:205-213` | none (R1) | Fight: `spell 21919 by 49002` first in a+4..a+31.5, the next 29..31.5 s later | M | D1 | ra-kargron |
| KG2 | below 20 %, once: Claw Cover 5256 and Enrage 28131 on itself, triggered and forced | `br:190-198` (the check `br:192`) | none (R1: an HP event, once) | HP push: x0 to 6295 (20.0 %): `.list auras` at x0+3 without 28131; x1 `.damage 1` to 6294: `.list auras` at x1+2 "id: 28131 " and "id: 5256 " | M | D2 | ra-kargron |
| KG3 | the flag back at the reset: a second pull enrages again | `br:172-176` | R1: the HP event re-armed by the evade | Re-pull: x2 to 6294 again: "id: 28131 " at x2+2 | M | D2 | ra-kargron |
| KG4 | `spell_id1` 11972 | not cast | not cast | none: a template field | E | n/a | none |

### 1.7 Mallon, "ML" (49004)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ML1 | Moonfire 27737 at itself (an area of 19 yd), at 15 s, then 50 s | `br:250`, `br:285-293` | none (R1) | Fight: a `spell 27737 by 49004` in a+14..a+16.5 (the Moonfire; the wire's target, if shown, is the caster: 7.3) | M | D1 | ra-mallon |
| ML2 | "Wrath" at the victim, first 5-20 s, then 20 s: the same id 27737 (item 2) | `br:20-21`, `br:251`, `br:294-302` | none (R1, the fixed id) | Fight: the first 27737 in a+4..a+21.5; in a..a+58 at least three 27737 lines, no two more than 21.5 s apart; the clause names the id as it stands and changes with item 2's fix | M | D1, D7 | ra-mallon |
| ML3 | below 50 %, once per pull: Transform Visual 24085 at itself (a cast with a start), the Wrath timer cancelled, Moonfire rescheduled to 15 s, Healing Touch armed | `br:259-270` (the check `br:261`) | none (R1: an HP event, `SET_PHASE` 44) | HP push 1: x0 to 15091 (50.0 %): no `spell 24085` in x0..x1; x1 `.damage 1` to 15090: `spell 24085 by 49004` in x1..x1+2.5; no 27737 in x1+2..x1+13.5; a 27737 in x1+14..x1+16.5 | M | D3 | ra-mallon |
| ML4 | 250 ms after: display 18750 | `br:268`, `br:312-316` | none (R1: `MORPH_TO_ENTRY_OR_MODEL` 23, model 18750) | HP push 1: `.npc info` at x1+3 "Display ID: 18750" (the line as benilla shows it, 7.2) | M | D3 | ra-mallon |
| ML5 | Healing Touch 25297 at itself, first 30-70 s after the mark, then 70 s | `br:266`, `br:303-311` | none (R1, phase 2 only) | Phase 2: `spell 25297 by 49004` first in x1+29..x1+71.5 (plus the cast wait, 5.1) | M | D3 | ra-mallon |
| ML6 | below 10 % in the second form, once: Regrowth 27637 at itself, triggered and forced | `br:271-277` (the check `br:273`) | none (R1: an HP event in phase 2) | HP push 2 (after ML5's line): y0 to 3019 (10.003 %): `.list auras` at y0+3 without 27637; y1 `.damage 1` to 3018: "id: 27637 " at y1+2 | M | D3 | ra-mallon |
| ML7 | the reset: the first form back, the native display | `br:238-244` | R1: EVADE, `MORPH` 23 back, `SET_PHASE` 0 | Evade: `.npc info` at e+8 "Display ID: 12237"; Re-pull: a 27737 in p+4..p+21.5 (the Wrath timer again) and no 24085 before a push | M | D3 | ra-mallon |
| ML8 | a push from above 50 % straight below 10 %: the form changes on one update, Regrowth on the next | `br:259-277` | R1: the same order (phase 2 event after the phase change) | none: reading (the card pushes in two steps) | E | n/a | none |
| ML9 | `spell_id1` 5568 | not cast | not cast | none: a template field | E | n/a | none |

### 1.8 Grug'thok, "GT" (49005)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GT1 | Lightning Bolt 15207 at the victim, first 2-10 s, then 10 s | `br:342`, `br:357-365` | none (R1) | Fight: `spell 15207 by 49005` first in a+1..a+11.5 (plus the cast wait), later 9..11.5 s apart (plus the cast wait) | M | D1 | ra-grugthok |
| GT2 | Lightning Shield 10432 on itself, first 10-30 s, then 30 s | `br:343`, `br:366-374` | none (R1) | Fight: `spell 10432 by 49005` first in a+9..a+31.5; `.list auras` on the unit 3 s after: "id: 10432 " | M | D1 | ra-grugthok |
| GT3 | Healing Stream Totem 10463, forced, first 30-60 s, then 60 s: a totem 3909 | `br:344`, `br:375-383` | none (R1) | Fight: `spell 10463 by 49005` first in a+29..a+61.5 and a `seen 3909` within 2 s of it; the next 59..61.5 s later | M | D1, D14 | ra-grugthok |
| GT4 | the totem's heal | the spell's (core) | the same core | none: the pushes read a fresh health (5.1) | E | D14 | none |

### 1.9 Crendus, "CR" (49006)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CR1 | Fireball 20678 at the victim, first 20-40 s, then 40 s | `br:409`, `br:424-432` | none (R1) | Fight: `spell 20678 by 49006` first in a+19..a+41.5, the next 39..41.5 s later (plus the cast wait) | M | D1 | ra-crendus |
| CR2 | Immolate 20294 at the victim, first 5-25 s, then 25 s | `br:410`, `br:433-441` | none (R1) | Fight: `spell 20294 by 49006` first in a+4..a+26.5, the next 24..26.5 s later (plus the cast wait); "id: 20294 " on One 3 s after the first | M | D1 | ra-crendus |
| CR3 | Fire Nova 23462 at itself, forced, first 10-15 s, then 15 s | `br:411`, `br:442-450` | none (R1) | Fight: `spell 23462 by 49006` first in a+9..a+16.5, later 14..16.5 s apart (plus the cast wait) | M | D1 | ra-crendus |
| CR4 | rank 0, a 300-600 s respawn, loot 2000118, pickpocket 988012 | data, not the module's | the same rows | none: data (S2, S3) | E | D17 | none |

### 1.10 The Wandering Knight, "KN" (49007)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KN1 | Cleave 26350 at the victim, first 10-20 s, then 20 s | `br:478`, `br:502-510` | none (R1) | Fight: `spell 26350 by 49007` first in a+9..a+21.5, later 19..21.5 s apart | M | D1 | ra-knight |
| KN2 | Shield Block 12169 on itself, first 5-15 s, then 15 s | `br:479`, `br:511-519` | none (R1) | Fight: `spell 12169 by 49007` first in a+4..a+16.5, later 14..16.5 s apart | M | D1 | ra-knight |
| KN3 | Spellstone 128 on itself, first 20-45 s, then 45 s | `br:480`, `br:520-528` | none (R1) | Fight: `spell 128 by 49007` first in a+19..a+46.5, the next 44..46.5 s later | M | D1 | ra-knight |
| KN4 | below 10 %, once: Enrage 28131, forced (a cast with a start) | `br:488-495` (the check `br:490`) | none (R1) | HP push: x0 to 2607 (10.0 %): no `spell 28131` in x0..x1; x1 `.damage 1` to 2606: `spell 28131 by 49007` in x1..x1+2.5 | M | D2 | ra-knight |
| KN5 | the flag back at the reset | `br:468-472` | R1: re-armed by the evade | Re-pull: x2 to 2606: `spell 28131` in x2..x2+2.5 | M | D2 | ra-knight |

### 1.11 Larsarius, "LA" (49008)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LA1 | Devotion Aura 10293 on itself at the pull, triggered | `br:554` | none (R1: AGGRO, `CAST_SPELL` triggered) | Pull: `.list auras` on the unit at a+2 "id: 10293 " | M | D4 | ra-larsarius |
| LA2 | Holy Strike 17284 at the victim, first 8-20 s, then 20 s | `br:556`, `br:599-607` | none (R1) | Fight: `spell 17284 by 49008` first in a+7..a+21.5, later 19..21.5 s apart (plus the cast wait) | M | D1 | ra-larsarius |
| LA3 | Hammer of Justice 10308 at the victim, first 10-30 s, then 30 s | `br:557`, `br:608-616` | none (R1) | Fight: `spell 10308 by 49008` first in a+9..a+31.5, the next 29..31.5 s later (plus the cast wait) | M | D1 | ra-larsarius |
| LA4 | Holy Light 25292 at itself, first 20-40 s, then 40 s | `br:558`, `br:617-625` | none (R1) | Fight: `spell 25292 by 49008` first in a+19..a+41.5, the next 39..41.5 s later (plus the cast wait) | M | D1 | ra-larsarius |
| LA5 | Hammer of Wrath: one look at 5 s for a player below 20 % on the threat list; none found, the event is never re-armed (item 1) | `br:559`, `br:562-587`, `br:626-636` | none (R1, the fixed form) | Low One: One full at a+5; at a+30 `TargetUnit('player')`, `.damage 420000` (One at 16 %); no `spell 24239` in a+30..a+50; `.modify hp 500000` at a+50; the clause changes with item 1's fix | M | D8 | ra-larsarius |
| LA6 | Hammer of Wrath with a player below 20 % at the look: cast at **itself** (`DoCastSpellIfCan(m_creature, ...)`), then every 6 s (item 1) | `br:626-636`, `CAI:168-169`, `spa` | n/a | none: the self cast's outcome (a failed cast with no wire line, or a self hit) is lab question 7.4 | U | D8 | none |
| LA7 | the reset removes 10293 | `br:545-549` | R1: EVADE, `REMOVE_AURA` 14 | Evade: `.list auras` on the unit at e+8 without 10293 | M | D4 | ra-larsarius |

### 1.12 Kin'Tozo, "KT" (80269), and Zareth, "ZA" (49009)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KT1 | "Enrage" 12686 on itself, first 20-45 s, then 45 s | `br:665`, `br:688-696` | none (R1) | Fight: `spell 12686 by 80269` first in a+19..a+46.5, the next 44..46.5 s later | M | D1 | ra-kintozo |
| KT2 | Sunder Armor 11596 at the victim, first 10-20 s, then 20 s | `br:666`, `br:697-705` | none (R1) | Fight: `spell 11596 by 80269` first in a+9..a+21.5, later 19..21.5 s apart; "id: 11596 " on One 3 s after the first | M | D1 | ra-kintozo |
| KT3 | below 20 %, once: Enrage 28131, forced | `br:674-681` (the check `br:676`) | none (R1) | HP push: x0 to 4398 (20.003 %): no `spell 28131`; x1 `.damage 1` to 4397: `spell 28131 by 80269` in x1..x1+2.5 | M | D2 | ra-kintozo |
| KT4 | the flag back at the reset | `br:655-659` | R1: re-armed by the evade | Re-pull: x2 to 4397: `spell 28131` in x2..x2+2.5 | M | D2 | ra-kintozo |
| KT5 | `unit_flags` 32768, `flags_extra` 1048576, `spell_id1` 21949 | data, not the module's | the same rows | none: data (open check 6.1) | E | D17 | none |
| ZA1 | Fire Shield 19626 on itself at the pull (`AddAura`, no spell start) | `br:732` | none (R1: AGGRO, `ADD_AURA` 74) | Pull: `.list auras` on the unit at a+2 "id: 19626 " | M | D4 | ra-zareth |
| ZA2 | the shield's periodic 19627 | the spell's (core) | the same core once R1 adds the aura | none: core (recorded on the first run, 7.5) | E | n/a | none |
| ZA3 | Evasion 15087 on itself, first 20-45 s, then 40 s | `br:733`, `br:749-757` | none (R1) | Fight: `spell 15087 by 49009` first in a+19..a+46.5, the next 39..41.5 s later | M | D1 | ra-zareth |
| ZA4 | Slice and Dice 6434 on itself, first 15-30 s, then 30 s | `br:734`, `br:758-766` | none (R1) | Fight: `spell 6434 by 49009` first in a+14..a+31.5, the next 29..31.5 s later | M | D1 | ra-zareth |
| ZA5 | Sweeping Strikes 12292 on itself, forced, first 25-45 s, then 45 s | `br:735`, `br:767-775` | none (R1) | Fight: `spell 12292 by 49009` first in a+24..a+46.5, the next 44..46.5 s later | M | D1 | ra-zareth |
| ZA6 | Immolate 20294 at a random attacker (no totem, no pet), first 5-20 s, then 20 s | `br:736`, `br:776-787` | none (R1: `TARGET_T_HOSTILE_RANDOM` 4 with the select flags) | Fight: `spell 20294 by 49009` first in a+4..a+21.5 (plus the cast wait), the next 19..21.5 s later; "id: 20294 " on One 3 s after the first | M | D1 | ra-zareth |
| ZA7 | Immolate with no eligible attacker: the event is not re-armed (item 6) | `br:778-786` | R1: the fixed form | none: alone One is always eligible | U | D13 | none |
| ZA8 | the reset removes 19626 | `br:722-726` | R1: EVADE, `REMOVE_AURA` 14 | Evade: `.list auras` on the unit at e+8 without 19626 | M | D4 | ra-zareth |

### 1.13 Jal'akar, "JA" (49010), and Ashbeard, "AB" (49011)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| JA1 | Thunder Clap 11581 on itself, first 5-15 s, then 15 s | `br:815`, `br:839-847` | none (R1) | Fight: `spell 11581 by 49010` first in a+4..a+16.5, later 14..16.5 s apart | M | D1 | ra-jalakar |
| JA2 | Knockback 19813 at the victim, first 10-20 s, then 20 s | `br:816`, `br:848-856` | none (R1) | Fight: `spell 19813 by 49010` first in a+9..a+21.5, later 19..21.5 s apart | M | D1 | ra-jalakar |
| JA3 | Demoralizing Shout 11556 at the victim, first 15-35 s, then 35 s | `br:817`, `br:857-865` | none (R1) | Fight: `spell 11556 by 49010` first in a+14..a+36.5, the next 34..36.5 s later; "id: 11556 " on One 3 s after the first | M | D1 | ra-jalakar |
| JA4 | below 15 %, once: Enrage 28131, forced | `br:825-832` (the check `br:827`) | none (R1) | HP push: x0 to 3350 (15.0002 %): no `spell 28131`; x1 `.damage 1` to 3349: `spell 28131 by 49010` in x1..x1+2.5 | M | D2 | ra-jalakar |
| JA5 | the flag back at the reset | `br:805-809` | R1: re-armed by the evade | Re-pull: x2 to 3349: `spell 28131` in x2..x2+2.5 | M | D2 | ra-jalakar |
| AB1 | Demoralizing Shout 11556 at the victim, first 15-35 s, then 35 s | `br:893`, `br:915-923` | none (R1) | Fight: `spell 11556 by 49011` first in a+14..a+36.5, the next 34..36.5 s later | M | D1 | ra-ashbeard |
| AB2 | below 15 %, once: Enrage 28131, forced | `br:901-908` (the check `br:903`) | none (R1) | HP push: x0 to 2939 (15.005 %): no `spell 28131`; x1 `.damage 1` to 2938: `spell 28131 by 49011` in x1..x1+2.5 | M | D2 | ra-ashbeard |
| AB3 | the flag back at the reset | `br:883-887` | R1: re-armed by the evade | Re-pull: x2 to 2938: `spell 28131` in x2..x2+2.5 | M | D2 | ra-ashbeard |

### 1.14 M-0L1Y, "MO" (61498), and the data, "S"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MO1 | Strike 11976 at the victim on the first update with one, then every 8 s, the result ignored (item 5) | `br:1013-1020` | none (R1) | Fight: `spell 11976 by 61498` first in a..a+1.5, later 7..9.5 s apart, in a..a+55 at least six | M | D5, D12 | ra-molly |
| MO2 | Overclock 46266 at the victim, first at 3 s | `br:1023-1031` | none (R1) | Fight: the first `spell 46266 by 61498` in a+2..a+4.5 | M | D5, D12 | ra-molly |
| MO3 | the first Overclock's timer is not reset: a second cast on the next update (item 4) | `br:1023-1031` | R1: the fixed form (one cast) | none: whether the second shows (an instant recast, or `CAST_FAIL_IS_CASTING`) is recorded on the first run, 7.6 | U | D9 | none |
| MO4 | then Overclock every 24 s | `br:1033-1039` | none (R1) | Fight: the next 46266 23..25.5 s after the first, the third 23..25.5 s after that | M | D5, D12 | ra-molly |
| MO5 | Overclock's proc 46267 'Stun' on its hits | the spell's (core) | the same core | none: core | E | n/a | none |
| MO6 | no pull hook, no `SetInCombatWithZone` | `br:986-1048` | n/a | none: reading | E | n/a | none |
| MO7 | the reset: Strike at once, Overclock at 3 s again | `br:1003-1007` | R1: EventAI timers restart | none: C4 reads the evade; the restart is the Fight's own reads | E | n/a | none |
| MO8 | the spell list 180181 (Shock 12553, Frostbolt Volley 8398): inert under the C++ AI, active under AggressorAI | `SAI:82-83`; `cs` | today: cast on a rows world (`Agg:65-66`); R1 sets `spell_list_id` 0 | Fight: no `spell 12553` and no `spell 8398` by 61498 in a..a+55 | M | D5 | ra-molly |
| S1 | the twelve spawns (guid, map, spot, respawn, movement) | data | the same rows | none: data (open check 6.2) | E | D17 | none |
| S2 | the templates (level, rank, health, faction, `ai_name` '', script name) | `w0510` | the same rows (R1 changes `ai_name`, and 61498's `spell_list_id`) | Setup premises: `.npc info` health "(max): <health>" (the table above) | E | D17 | none |
| S3 | the loot and pickpocket ids | `w0511` | the same rows | none: data | E | D17 | none |
| S4 | the factions: hostile to every player | `ft` | the same rows | Setup premise: `UnitCanAttack('player', 'target')` | E | D17 | none |
| S5 | the equipment (10196, 55066, 55031, 20063, 20043, 20062, 1061) | `w0510` | the same rows | none: data (open check 6.8) | E | D17 | none |
| S6 | 49003 Xalvic: EventAI 4900301, between the module's entries | `w0510:11580` | the same rows | none: not the module's | E | n/a | none |

### 1.15 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | every boss's timed spells | `br` | a plain melee elite | **rows wrong** (R1) | C4, TG1, TG2, KG1, ML1, ML2, GT1-GT3, CR1-CR3, KN1-KN3, LA2-LA4, KT1, KT2, ZA3-ZA6, JA1-JA3, AB1 |
| D2 | the health-mark buffs (28131, 5256) and their reset | `br:190-198`, `:488-495`, `:674-681`, `:825-832`, `:901-908` | none | **rows wrong** (R1) | KG2, KG3, KN4, KN5, KT3, KT4, JA4, JA5, AB2, AB3 |
| D3 | Mallon's second form: 24085, display 18750, the spell swap, Healing Touch, Regrowth, the reset | `br:238-316` | none | **rows wrong** (R1: phases, `MORPH` 23) | ML3-ML7 |
| D4 | the pull auras 10293 and 19626 and their removal | `br:554`, `br:732`, `br:548`, `br:725` | none | **rows wrong** (R1) | LA1, LA7, ZA1, ZA8 |
| D5 | M-0L1Y's fight | Strike and Overclock (`br:1013-1039`) | its spell list 180181 under AggressorAI: Shock, Frostbolt Volley | **rows wrong** (R1: EventAI, `spell_list_id` 0) | MO1, MO2, MO4, MO8 |
| D6 | the pull's `SetInCombatWithZone` error line | one `[err]` per pull (item 3) | R1: none | **module wrong** (item 3) | C1 |
| D7 | Mallon's Wrath | 27737, the Moonfire's id (item 2) | R1: the fixed id | **module wrong** (item 2); the card judges the C++ as it stands until the fix | ML2 |
| D8 | Larsarius's Hammer of Wrath | one look at 5 s; a hit cast at himself (item 1) | R1: the fixed form | **module wrong** (item 1); LA5 judges the C++ as it stands until the fix | LA5, LA6 (U) |
| D9 | M-0L1Y's first Overclock twice | `br:1023-1031` (item 4) | R1: once | **module wrong** (item 4) | MO3 (U) |
| D10 | the retry of a failed cast | every 100 ms (`Repeat(100)`) | `EFLAG_CHECK_RESULT`: every update | **accepted**: both retry until the cast goes; the difference is under one update | C3 |
| D11 | the health marks | a strict float below `P` % on every update | R1: an HP event built strict (the builder proves the edge at `x0` / `x1`, 8.2) | **rows equal** (after R1) | KG2, ML3, ML6, KN4, KT3, JA4, AB2 |
| D12 | M-0L1Y's plain timers | `m_spell1Timer` / `m_spell2Timer`, fixed | EventAI timers with fixed periods | **rows equal** (after R1, item 4 fixed) | MO1, MO2, MO4 |
| D13 | Zareth's Immolate with no eligible attacker | the event dropped (item 6) | R1: retried | **module wrong** (item 6) | ZA7 (U) |
| D14 | Grug'thok's totem and its heal | the spell's summon | the same core once R1 casts 10463 | **rows equal** (after R1) | GT3, GT4 |
| D15 | the rows on a C++ world | the scripts' AIs | R1's rows inert (1.16) | **rows equal** by design | W2 |
| D16 | the module unloaded at run time | the live AI until a reload | the rows from the next load | **rows equal** by design | W3 (U) |
| D17 | the spawns, templates, loot, factions, equipment | not the module's | the same rows | **rows equal** | CR4, KT5, S1-S5 |
| D18 | the rage-cost spells: Sunder Armor 11596, Thunder Clap 11581, Demoralizing Shout 11556, Sweeping Strikes 12292 | never cast: the units have no rage, `DoCastSpellIfCan` answers `CAST_FAIL_POWER` (`CAI:68-69`); 11581 and 12292 also need a warrior stance (`Spell.cpp:5669`), and 12292's `CF_FORCE_CAST` skips only the AI's check, the stance check fails it (a creature's own power check is exempt, `Spell.cpp:7305-7309`) (item 11) | R1: a triggered cast, which skips the power and the stance check (fix branch aeef3c583) | **module wrong** (item 11); the clauses stay red until the fix | KT2, JA1, JA3, AB1, ZA5 |
| D19 | Kin'Tozo's regeneration | its template 80269 has `regeneration` 0 (every other rare 3): an evade leaves it hurt | the same row | **rows equal** (world data, not the module's); the Re-pull and the Restore fill it by `.modify hp` | KT4, the Restore |
| D20 | Jal'akar's leash against its Knockback | its template 49010 has `leash_range` 40 (`Creature.cpp`: an evade every 3 s once the unit stands more than the leash from its combat start); Knockback 19813 (`br:848-856`) throws One about 50 yd, the unit chases him past 40 yd and evades, its timers reset (w2-20261123-005604: the knock at 00:57:05.2, the evade at 00:57:13.1, the second Knockback never came) | the same row | **rows equal** (world data, not the module's); the card hops One back onto the unit after a knock (`.go creature`, the knock watch) | JA2, JA4, JA5 |
| D21 | a player below the unit, out of its reach | the C++ (`ScriptedAI::MoveInLineOfSight`, `ScriptedAI.cpp:27-44`) attacks him by sight with no height gate | the rows (`CreatureEventAI::MoveInLineOfSight`) skip anyone more than 3 yd above or below (`CreatureEventAI.cpp:1424-1425`, `CREATURE_Z_ATTACK_RANGE` 3, `Creature.h:474`) | **core**: the two AI bases differ, not the module or the rows; Crendus (49006) stands on a knoll whose banks rise 1.4 yd a yard out of a ditch, and from the old west stand One stopped at the bank 10 yd off and 9 yd below it: the C++ pulled him there (w2-20261123-031525: `attack start by 49006` with One at z 20.2), the rows never did (w1-20261123-043538, i3-20261123-070934); the card's stands moved to the hill south of the knoll's saddle, so One walks up to the unit and swings on both worlds | CR1-CR3 |

### 1.16 Under the loaded module (what the rows do on a C++ world)

| Rows (R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` 'EventAI' on the twelve entries | no | the registered script wins in the AI selector (`Sel`) |
| `creature_template.spell_list_id` 0 on 61498 (today 180181) | no | the module's structs override `UpdateAI`; the list runs only in the base (`SAI:82-83`) |
| R1's `creature_ai_events` / `creature_ai_scripts` | no | read only by the EventAI, which no unit gets |
| R1's `conditions` (Hammer of Wrath's health check, if used) | no | started only by R1's EventAI steps |

Verdict: nothing doubles. Unloading the module hands every unit to R1 at its next load. Today, before R1, 180181 already is
inert on a C++ world and live on a rows world (D5).

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (the flat cards) and every `test-cases/**` card and generator on fork/tc/cards-new-way
for the twelve names, the script names, Rares, Winterveil, the entries 49001-49011, 61498, 80269, the guids, the spells of 1.1
(with `\b` on both sides), and every `.go xyz` within 250 yd of the twelve spots.

| Hit | What it is | Verdict |
|---|---|---|
| none | no card reads this module | the 12 cards of section 5 are new |
| Scholomance `so-kirtonos`, `so-jandice`, `so_cards.py` | 49001 / 49011 as other units' spawn guids | keep: a number only |
| Stratholme `st-traps`, its SHEET | 49006 as a gameobject guid | keep: a number only |
| Snowball's SHEET | "Winterveil" for its own content | keep: not this module |
| flat a47, a47c, ar11 | the text ids -1249002 (a substring of 49002) | keep: a number only |
| Burning-Steppes `bp-grark`, `bp-grark-lost` | their hop is 121 yd from Kargron's spawn; the escort walks the zone | keep; **"not with" ra-kargron** |
| Searing-Gorge `sg-suntara`, `sg-suntara-lost` | their hop is 72 yd from Ashbeard's spawn; the escort walks the zone | keep; **"not with" ra-ashbeard** |

Nothing to rewrite or retire.

## 3. Gap classes (every E and U line)

- **E** (24): W1 (a log, 6.7), W4 (reading), W5 (the conf, 6.7), C2, C3 (the windows' base), C5, C6 (core), TG3, KG4, ML9
  (template fields), ML8 (reading), GT4, ZA2, MO5 (core spells), CR4, KT5 (data), MO6, MO7 (reading), S1-S6 (data).
- **U** (4):
  - W3: `module unload` is a console command.
  - LA6: the self cast's outcome is unknown until a lab record (7.4); after item 1's fix it becomes an M row (the hit on One).
  - ZA7: alone, One is always an eligible attacker.
  - MO3: whether the second Overclock shows is unknown until a lab record (7.6).
- **M without a card**: none.

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Paladin, Alliance (4.1). Alone, One is
  the whole threat list: the victim and Zareth's random attacker. A Paladin has no pet, so Zareth's select flags never bite.
- **Survival:** `.god on` in the Setup (every hit stops at 1 hp) and `.modify hp 500000` (health and max, memory ".modify hp
  sets max") before the pull, after LA5's low step and before each Re-pull. The stuns (Freeze, Hammer of Justice, Overclock's
  proc) and the knockback hold or move One; no read needs One to act during them; the unit chases him.
- **Swing off after the pull**: One swings once (`AttackTarget()`), then his swing stops (rk-reaver's swing-off step); the unit
  keeps him as its victim. The HP pushes are the unit's only damage, so every `.npc info` health is exact.
- GM only for the setup and the reads: `.gm on/off`, `.god on/off`, `.modify hp`, `.go creature`, `.go xyz`, `.npc info`,
  `.npc aiinfo`, `.list auras`, `.gps`, `.damage` (the HP pushes on the unit, one unit at a time; LA5's low step on One). The
  walk in, the pull and the re-pull are a player's, GM off. The evade is `.gm on` (the unit loses its only target).

### 4.1 Character and faction

| Unit | Faction (`ft`) | For One (Alliance) | For a Horde lead | Ground |
|---|---|---|---|---|
| Tarangos 49001 | 14 Monster | hostile (premise `UnitCanAttack`) | hostile | Azshara, contested |
| Kargron 49002 | 40 'Orc, Blackrock' | hostile | hostile | Burning Steppes, contested |
| Mallon 49004 | 14 | hostile | hostile | Winterspring, contested |
| Grug'thok 49005 | 38 'Beast - Wolf' | hostile | hostile | Feralas, contested |
| Crendus 49006 | 16 (-> 14) | hostile | hostile | Silithus, contested |
| the Wandering Knight 49007 | 14 | hostile | hostile | Western Plaguelands, contested |
| Larsarius 49008 | 14 | hostile | hostile | Eastern Plaguelands, contested |
| Kin'Tozo 80269 | 28 'Troll, Bloodscalp' | hostile | hostile | Stranglethorn Vale, contested |
| Zareth 49009 | 14 | hostile | hostile | Blasted Lands, contested |
| Jal'akar 49010 | 14 | hostile | hostile | The Hinterlands, contested |
| Ashbeard 49011 | 14 | hostile | hostile | Searing Gorge (6.9), contested |
| M-0L1Y 61498 | 90 'Demon' | hostile | hostile | far north of Winterspring (7.1) |

Lead faction: **One** (Alliance) on every card. Every unit attacks either faction (`hostile_mask` 1) and stands on contested
or neutral ground: neutral world content, so One by default (the zone SHEETs of Silithus, the Plaguelands, Searing Gorge and
Winterspring chose One for their neutral content too); the module has no faction branch, so no Horde card.

## 5. Card plan (12 cards)

| Card | Title | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|---|
| ra-tarangos | Rares: Tarangos 'The Dampener', Azshara: Freeze and Rend on their timers, the evade (W2, C1, C4, TG1, TG2) | `Tarangos` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; Evade; Restore | W2, C1, C4, TG1, TG2 | about 3.5 min |
| ra-kargron | Rares: Kargron, Burning Steppes: Thrash, the 20 % Enrage and Claw Cover, again after the evade (W2, C1, C4, KG1-KG3) | `Kargron` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; HP push; Evade; Re-pull; Restore | W2, C1, C4, KG1, KG2, KG3 | about 3 min |
| ra-mallon | Rares: Mallon The Moontouched, Winterspring: Moonfire and Wrath, the 50 % form change, Healing Touch, the 10 % Regrowth, the reset (W2, C1, C4, ML1-ML7) | `Mallon` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; HP push 1; Phase 2; HP push 2; Evade; Re-pull; Restore | W2, C1, C4, ML1-ML7 | about 5 min |
| ra-grugthok | Rares: Grug'thok the Seer, Feralas: Lightning Bolt, Lightning Shield, the Healing Stream Totem (W2, C1, C4, GT1-GT3) | `Grugthok` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; Evade; Restore | W2, C1, C4, GT1, GT2, GT3 | about 3 min |
| ra-crendus | Rares: Twilight-Watcher Crendus, Silithus: Fireball, Immolate, Fire Nova (W2, C1, C4, CR1-CR3) | `Crendus` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; Evade; Restore | W2, C1, C4, CR1, CR2, CR3 | about 2.5 min |
| ra-knight | Rares: The Wandering Knight, Western Plaguelands: Cleave, Shield Block, Spellstone, the 10 % Enrage, again after the evade (W2, C1, C4, KN1-KN5) | `Wandering-Knight` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; HP push; Evade; Re-pull; Restore | W2, C1, C4, KN1-KN5 | about 3.5 min |
| ra-larsarius | Rares: Crusader Larsarius, Eastern Plaguelands: Devotion Aura, Holy Strike, Hammer of Justice, Holy Light, Hammer of Wrath, the evade (W2, C1, C4, LA1-LA5, LA7) | `Larsarius` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; Low One; Evade; Restore | W2, C1, C4, LA1-LA5, LA7 | about 2.5 min |
| ra-kintozo | Rares: Kin'Tozo, Stranglethorn Vale: Enrage and Sunder Armor on their timers, the 20 % Enrage, again after the evade (W2, C1, C4, KT1-KT4) | `Kintozo` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; HP push; Evade; Re-pull; Restore | W2, C1, C4, KT1-KT4 | about 3.5 min |
| ra-zareth | Rares: Zareth Terrorblade, Blasted Lands: Fire Shield, Evasion, Slice and Dice, Sweeping Strikes, Immolate, the evade (W2, C1, C4, ZA1, ZA3-ZA6, ZA8) | `Zareth` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; Evade; Restore | W2, C1, C4, ZA1, ZA3-ZA6, ZA8 | about 2.5 min |
| ra-jalakar | Rares: Jal'akar, The Hinterlands: Thunder Clap, Knockback, Demoralizing Shout, the 15 % Enrage, again after the evade (W2, C1, C4, JA1-JA5) | `Jalakar` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; HP push; Evade; Re-pull; Restore | W2, C1, C4, JA1-JA5 | about 3 min |
| ra-ashbeard | Rares: Explorer Ashbeard, Searing Gorge: Demoralizing Shout, the 15 % Enrage, again after the evade (W2, C1, C4, AB1-AB3) | `Ashbeard` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; HP push; Evade; Re-pull; Restore | W2, C1, C4, AB1, AB2, AB3 | about 3 min |
| ra-molly | Rares: M-0L1Y 'Weather Tracking Unit': Strike every 8 s, Overclock at 3 s and every 24 s, no spell list (W2, C4, MO1, MO2, MO4, MO8) | `Molly` | One | i1 / i2 / w2 | i3 / w1 | Setup; Mode C++; Mode rows; Pull and Fight; Evade; Restore | W2, C4, MO1, MO2, MO4, MO8 | about 2 min |

One card per unit for both modes: no `-cpp` twin. The world proof is W2 (`.npc aiinfo`), judged by the steps Mode C++ and Mode
rows. Every other clause expects the C++ value. **R1 is not built** (section 8.2): until it lands every clause but C1, C4 and the Setup premises is red on the rows worlds
(Mode rows too: the class is AggressorAI); that red is D1-D5, not a card defect.
KNOWN FAILS (`expect_fail`): Mode rows on the C++ worlds i1 / i2 / w2 / local, Mode C++ on the rows worlds i3 / w1; nothing
else (no rows bridge:, the rows must meet the C++). Two clauses read the C++ as it stands and change with their module
fix: ML2 (item 2) and LA5 (item 1). C1 needs item 3's fix before the first C++ run (DECISIONS 3).

Expected:
- C++ (item 3 fixed): green but Mode rows (expected red).
- Rows (before R1): Mode rows red as well (AggressorAI, not CreatureEventAI), Mode C++ expected red, the fight steps red (D1-D5).
  After R1: green but Mode C++.
- A world in the wrong mode: both mode steps red, one of them undeclared (exit 1).

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; the runs share nothing. **Within one
world:** every card claims its own unit at its own spot, so the twelve may run together. "Not with": ra-kargron with
`bp-grark` and `bp-grark-lost` (their escort passes 121 yd from Kargron); ra-ashbeard with `sg-suntara` and `sg-suntara-lost`
(72 yd). No global state: **no "alone on its world"** (no game event, saved variable, world state, overlay or restart; no card
kills a unit, and the respawns of 15-24 h are never started). **No cut into sub-cards** (memory "Split cards for the lab"): the
longest card, ra-mallon (about 5 min), hangs every step on one pull and one push series; a cut doubles the walk, the pull and the
first-form fight (DECISIONS 1).

### 5.1 Card spec

Build them with a generator `test-cases/Rares/ra_cards.py` that copies, as they stand, the pull, evade, HP-push and swing-off
steps of `test-cases/Dark-Reaver/rk_cards.py` (rk-reaver), the `.list auras` reads and the `gps_probe` of
`test-cases/Dragons-of-Nightmare/dn_cards.py`, and the wire reads (`attack start by`, `seen`, `spell ... by`) of the newer
generators.

Each card's `[card]`:
- `title` as in section 5 (every one starts with `Rares:`; the board groups by that prefix); `dungeon = "Rares"`,
  `family = "ra"`, `suites = ["Rares"]`, `covers = ["modules/mod-wboss-rares/"]`;
- `depends` = `core:modules/mod-wboss-rares/` and `trt:crates/trt/`; R1's dated update once it exists;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (the mode
  steps only), the "not with" list and the line `Lead faction: One (Alliance): <unit> is hostile to both factions on contested
  ground`;
- `trash` = what open check 6.9 finds at the spot; until then "none known" with the Pull's forbid on any other attacker.

Quotes cite the row ids. English text. No task ids in code comments.

Rules the cards keep:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`; `.go creature <guid>`, wait 8 s, `TargetByName('<name>')`
  (a frame late, then re-read); premises by `.npc info` ("(max): <health>. (current): <health>.", alive, not in combat) and
  `UnitCanAttack('player', 'target')`; `.npc aiinfo` recorded (W2); a `gps_probe` (s0) of the unit; `.go xyz` 30 yd from s0 on
  the open side (Lua-built, the side a lab point, 7.7); `ClearTarget()`; `.modify hp 500000`; `.gm off`; then **2 s before any
  `seen` check**. `forbid_err` from Setup.
- **Kills nothing**: the respawns are 5 min (Crendus) to 48 h (M-0L1Y); every card ends with the unit alive and evaded.
- **One unit at a time**: the HP pushes are `.damage` on the unit alone (TargetByName first; memory "Lua .damage hits the old
  selection"); no `.aoedamage`.
- **Each push's amount from a fresh `.npc info`** (`health - target`), never from a sum: Mallon's Healing Touch and Regrowth,
  Larsarius's Holy Light and Grug'thok's totem heal.
- **benilla is the client**: every `.npc info` and `.list auras` line as the client shows it is an assumption until a first run
  records it (7.2).
- **No eyes clause**: every check is a wire, chat, aura or `.npc info` read.
- **A chat forbid needs a chat line in its window**: every step with a forbid ends with a `gps_probe` before its last mark.
- **No `wait_for` on a line one mode may never produce**: only the pulls' `attack start by <entry> on player`, which both modes
  produce; every other window is a clock window from its mark.
- **Timer windows:** a fixed time `T` is judged in `a+T-1 .. a+T+1.5`; a random first timer `lo-hi` in `a+lo-1 .. a+hi+1.5`; a
  repeat `R` as a gap of `R-1 .. R+1.5` between two lines. For a unit with cast-time spells (Mallon 25297; Grug'thok 15207;
  Crendus 20678, 20294; Larsarius 25292; Zareth 20294) each window's upper edge grows by the longest cast time of that unit's
  other spells (a due spell waits out a cast, C3); the cast times are open check 6.3.
- **Map 0 between 02:00 and 03:00**: ra-kargron, ra-knight, ra-larsarius, ra-kintozo, ra-zareth, ra-jalakar and ra-ashbeard do
  not run then (event 152's map-0 console errors redden `forbid_err`).

The common steps (every card; `<entry>` its unit):
- Mode C++: `.npc aiinfo` on the unit wants its struct (`boss_tarangosAI`, `boss_blademaster_kargronAI`,
  `boss_mallon_the_moontouchedAI`, `boss_grugthok_the_seerAI`, `boss_twilight_watcher_crendusAI`,
  `boss_the_wandering_knightAI`, `boss_crusader_larsariusAI`, `boss_kintozoAI`, `boss_zareth_terrorbladeAI`, `boss_jalakarAI`,
  `boss_explorer_ashbeardAI`, `mob_molly_winterveilAI`; the class name as `.npc aiinfo` prints it, 7.2). Mode rows: it wants
  CreatureEventAI and not the struct.
- Pull (mark `a`): One walks toward the unit (`trt walk` to a fresh `gps_probe` of it) to melee, `TargetByName`,
  `AttackTarget()`, until `wait_for` wire `attack start by <entry> on player` (15 s); its time is `a`; the swing off from a+2.
  A forbid wire `attack start by` any entry but `<entry>` (and 3909 for ra-grugthok) on player from a to the card's last mark,
  ending on a `gps_probe` (trash, 6.9).
- Fight, a..a+F (F per card below): the unit's timer reads (section 1); every `.list auras` read sits 1 s or more off a judged
  window edge; after it the unit is targeted again.
- HP push (the cards with a health mark): `TargetByName`, `.npc info` for the exact health, `.damage <health - x0>`, wait 5 s,
  `.damage 1` (x1); the reads of the row; `.modify hp 500000` on One after.
- Evade (mark `e`): `.gm on` (One leaves the threat list); C4's reads at e+2..e+15 and e+8; the card's reset reads (LA7, ZA8,
  ML7); then `.gm off` 30 yd off (a fresh `.go xyz` from a `gps_probe`, the unit back home).
- Re-pull (mark `p`, the threshold cards and ra-mallon): `.modify hp 500000`; the Pull again; the push to the mark at p+10 (x2);
  the row's read; then the Evade's `.gm on` again.
- Restore: `.gm on`, the unit evaded and alive (`.npc info`), `.god off`, `.modify hp` back to One's own maximum, `.gm off`.

Per card:

| Card | Hop guid | Name for `TargetByName` | F | Pushes and extra steps |
|---|---|---|---|---|
| ra-tarangos | 2563284 | Tarangos | 125 s (TG1's second line by a+121.5) | none |
| ra-kargron | 2565066 | Kargron | 65 s | x0 6295, x1 6294 at a+65; Re-pull x2 6294 |
| ra-mallon | 2563304 | Mallon The Moontouched | 58 s | HP push 1 at a+60: x0 15091, x1 15090; Phase 2 x1..x1+75 (ML3's Moonfire, ML5); HP push 2 after ML5's line (or at x1+75): y0 3019, y1 3018; Evade (ML7's display); Re-pull: 25 s of first-form reads (ML7), no push |
| ra-grugthok | 2563305 | Grug'thok the Seer | 125 s (GT3's second totem by a+121.5) | none |
| ra-crendus | 2565702 | Twilight-Watcher Crendus | 85 s | none |
| ra-knight | 2565697 | The Wandering Knight | 95 s | x0 2607, x1 2606 at a+95; Re-pull x2 2606 |
| ra-larsarius | 2565698 | Crusader Larsarius | 85 s | Low One a+30..a+50 inside the Fight (LA5: `TargetUnit('player')`, `.damage 420000`, then `.modify hp 500000`) |
| ra-kintozo | 2568713 | Kin'Tozo | 95 s | x0 4398, x1 4397 at a+95; Re-pull x2 4397 |
| ra-zareth | 2565699 | Zareth Terrorblade | 95 s | none |
| ra-jalakar | 2565701 | Jal'akar | 75 s | x0 3350, x1 3349 at a+75; Re-pull x2 3349 |
| ra-ashbeard | 2565700 | Explorer Ashbeard | 75 s | x0 2939, x1 2938 at a+75; Re-pull x2 2938 |
| ra-molly | 2576992 | M-0L1Y | 55 s | none |

The health marks are strict floats (`GetHealthPercent() < P`): x0 is the lowest health at or above `P` % of the maximum, x1 one
less (computed from the premise maximum; a world with another maximum, open check 6.1, gets its own pair from `.npc info`).

## 6. Open checks (the lab, read-only)

Ten points (eight SELECT groups and two log or data reads). Answer per world in the port notes (maintainer
repo), then a section 9.x here. Points 1, 2, 5 and 7 decide whether a world can run the cards.

1. The templates as each world has them (the table at the top, S2, KT5, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `rank`, `health_min`, `health_max`, `faction`, `unit_flags`, `flags_extra`, `display_id1`, `equipment_id`, `loot_id`, `spell_list_id`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (49001, 49002, 49004, 49005, 49006, 49007, 49008, 49009, 49010, 49011, 61498, 80269);
   ```
   Expected: as `w0510`: `ai_name` '', the twelve script names, health as the table at the top (`health_min` = `health_max`),
   `spell_list_id` 0 but 61498 180181.
2. The spawns, the respawn state and every tie (S1):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (49001, 49002, 49004, 49005, 49006, 49007, 49008, 49009, 49010, 49011, 61498, 80269);
   SELECT `guid`, `respawn_time` FROM `creature_respawn` WHERE `guid` IN (2563284, 2565066, 2563304, 2563305, 2565702, 2565697, 2565698, 2568713, 2565699, 2565701, 2565700, 2576992);
   SELECT 'event', `guid` FROM `game_event_creature` WHERE `guid` IN (2563284, 2565066, 2563304, 2563305, 2565702, 2565697, 2565698, 2568713, 2565699, 2565701, 2565700, 2576992)
   UNION ALL SELECT 'pool', `guid` FROM `pool_creature` WHERE `guid` IN (2563284, 2565066, 2563304, 2563305, 2565702, 2565697, 2565698, 2568713, 2565699, 2565701, 2565700, 2576992)
   UNION ALL SELECT 'addon', `guid` FROM `creature_addon` WHERE `guid` IN (2563284, 2565066, 2563304, 2563305, 2565702, 2565697, 2565698, 2568713, 2565699, 2565701, 2565700, 2576992)
   UNION ALL SELECT 'linking', `guid` FROM `creature_linking` WHERE `guid` IN (2563284, 2565066, 2563304, 2563305, 2565702, 2565697, 2565698, 2568713, 2565699, 2565701, 2565700, 2576992);
   ```
   Expected: one spawn each as the table at the top; no respawn row (every unit alive); no tie. A unit dead on a world waits its
   respawn (15-48 h): that world cannot run its card until then.
3. The spells as each world has them (1.1, the cast times of 5.1, MO3, LA6):
   ```sql
   SELECT `entry`, `name`, `casting_time_index`, `duration_index`, `range_index`, `effect1`, `effect_implicit_target_a1`, `effect_trigger_spell1`, `effect_misc_value1`, `attributes`, `script_name` FROM `spell_template` WHERE `entry` IN (16350, 17153, 21919, 5256, 28131, 27737, 24085, 25297, 27637, 15207, 10432, 10463, 20678, 20294, 23462, 26350, 12169, 128, 10293, 17284, 10308, 25292, 24239, 12686, 11596, 19626, 19627, 15087, 6434, 12292, 11581, 19813, 11556, 11976, 46266, 46267, 9912);
   ```
   Expected: as `st`; the cast times give 5.1's widened windows; 46266's cast time decides MO3; 24239 'spell_paladin_hammer_of_wrath'.
4. M-0L1Y's spell list (MO8, D5):
   ```sql
   SELECT * FROM `creature_spells` WHERE `entry` = 180181;
   ```
   Expected: Shock 12553 (initial 0, repeat 10 s), Frostbolt Volley 8398 (initial 3 s, repeat 16 s).
5. R1's id block free on each world (8.2):
   ```sql
   SELECT 'events', COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 5503701 AND 5503799 OR `creature_id` IN (49001, 49002, 49004, 49005, 49006, 49007, 49008, 49009, 49010, 49011, 61498, 80269)
   UNION ALL SELECT 'scripts', COUNT(*) FROM `creature_ai_scripts` WHERE `id` BETWEEN 5503701 AND 5503799
   UNION ALL SELECT 'conditions', COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 5503701 AND 5503799
   UNION ALL SELECT 'texts', COUNT(*) FROM `broadcast_text` WHERE `entry` BETWEEN 5503701 AND 5503799
   UNION ALL SELECT 'generic', COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 5503701 AND 5503799;
   ```
   Expected: 0 everywhere.
6. The equipment (S5):
   ```sql
   SELECT * FROM `creature_equip_template` WHERE `entry` IN (10196, 55066, 55031, 20063, 20043, 20062, 1061);
   ```
7. The module and the log, per world: `mod-wboss-rares.Enable` in the world's conf (W5); the startup line `ldr:21` or `ldr:17`
   in the last start's log (W1); and every "call SetInCombatWithZone for map (id: 0" or "(id: 1" line naming 49001-49011 or
   80269 in the last week (C1, item 3: their count tells how often the rares are pulled).
8. The totem (GT3, GT4):
   ```sql
   SELECT `entry`, `name`, `faction`, `script_name`, `ai_name` FROM `creature_template` WHERE `entry` = 3909;
   ```
9. What else stands near each spot (the Pull's forbid, `trash`; 1.2):
   ```sql
   SELECT c.`guid`, c.`id`, t.`name`, t.`faction`, c.`map`, ROUND(SQRT(POW(c.`position_x` - s.`position_x`, 2) + POW(c.`position_y` - s.`position_y`, 2)), 1) AS `yd`, s.`guid` AS `spot` FROM `creature` c JOIN `creature` s ON s.`map` = c.`map` AND s.`guid` IN (2563284, 2565066, 2563304, 2563305, 2565702, 2565697, 2565698, 2568713, 2565699, 2565701, 2565700, 2576992) JOIN `creature_template` t ON t.`entry` = c.`id` WHERE c.`guid` <> s.`guid` AND POW(c.`position_x` - s.`position_x`, 2) + POW(c.`position_y` - s.`position_y`, 2) < 3600 ORDER BY s.`guid`, `yd`;
   ```
   Also the zone of each spot (`AreaTable` by the map's grid, or a `.gps` record, 7.1), Ashbeard's and M-0L1Y's above all.
   Seen by the runs: at Tarangos (2563284) the Draconic Mageweaver 6131, guid 36421 (movement_type 2: its spawn row stands 70 yd off, so this
   SELECT misses it, but its path passes 10 yd from the spawn), joined the pull 2 s after the walk in (w2-20261123-011113); the card's
   Setup kills it (one `.die`, respawn 600 s).
10. The world events on each world's clock (`game_event` 152's hours): whether any other map-0 event writes console errors in
    the run hours.

## 7. Notes for the first runs, lab questions

1. `.gps` at every spot (the zone and area lines): Ashbeard's (Searing Gorge is likely) and M-0L1Y's (a far-north spot of map 1,
   x 13977) are unknown; the card titles take the recorded zone.
2. benilla texts: the `.npc info` lines (health, "Display ID"), the `.list auras` lines and the `.npc aiinfo` class names are
   recorded on the first C++ run; the quotes follow the record. Whether `.npc info` prints the current display (ML4, ML7); if not,
   ML4 and ML7 read the `.npc info` model line the record shows, or a wire `display` line.
3. Mallon's two 27737 casts: whether the wire's spell line shows the target (the caster for the Moonfire, One for the "Wrath"); if
   so, ML1 and ML2 split by target; if not, they stay the count and gap reads of 1.7.
4. Larsarius's self-cast Hammer of Wrath (LA6): pushed below 20 % **before** a+5 (one extra lab run, not a card), record what the
   wire shows every 6 s: a failed cast with no line, a `spell 24239 by 49008` on himself, or a hit. The record goes into item 1's
   fix note.
5. Zareth's Fire Shield: whether 19627 shows on the wire and hits One in melee (ZA2); recorded.
6. M-0L1Y's Overclock (MO3): whether two 46266 lines show 0.1-0.5 s apart at a+3; recorded for item 4.
7. The stand 30 yd off each spot on the open side, and the walk-in path: a lab point per spot (Mallon at z 842 and Ashbeard at
   z 275 on high ground).
8. Grey units (Kin'Tozo, Grug'thok, M-0L1Y, Ashbeard, Jal'akar): whether they pull a level 60 on their own (the Pull does not rely
   on it: One attacks).
9. Tarangos's Freeze and Larsarius's Hammer of Justice stun One: confirm the `.list auras` reads off those stuns' windows.

## 8. Coverage check (Opus)

Independent inventory of the module (12 names, 12 structs, 1114 + 22 lines of C++, the README and the conf) against the world rows
on fork/1181dev 7bfc8d402 and the core's AI, cast and combat code.

### 8.1 Every row to its card

Read by a card: W2, C4 (every card); C1 (every card but ra-molly); TG1, TG2 (ra-tarangos); KG1, KG2, KG3 (ra-kargron); ML1, ML2,
ML3, ML4, ML5, ML6, ML7 (ra-mallon); GT1, GT2, GT3 (ra-grugthok); CR1, CR2, CR3 (ra-crendus); KN1, KN2, KN3, KN4, KN5 (ra-knight);
LA1, LA2, LA3, LA4, LA5, LA7 (ra-larsarius); KT1, KT2, KT3, KT4 (ra-kintozo); ZA1, ZA3, ZA4, ZA5, ZA6, ZA8 (ra-zareth); JA1, JA2,
JA3, JA4, JA5 (ra-jalakar); AB1, AB2, AB3 (ra-ashbeard); MO1, MO2, MO4, MO8 (ra-molly). 54 of 54 M.

No card: E: W1, W4, W5, C2, C3, C5, C6, TG3, KG4, ML8, ML9, GT4, CR4, KT5, ZA2, MO5, MO6, MO7, S1-S6; U: W3, LA6, ZA7, MO3.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/ra-module`); no task names in its code or comments.

1. **High.** `br:626-636`: Larsarius's Hammer of Wrath is cast at **himself** (`DoCastSpellIfCan(m_creature, SPELL_HAMMER_OF_WRATH)`,
   `br:630`), though `GetTargetHammerOfWrath()` found the target; 24239 is an enemy-target spell, and `DoCastSpellIfCan` answers
   `CAST_OK` whatever the spell's own check does (`CAI:168-169`), so the 6 s repeat runs on a cast that cannot hit a player. And
   when no player is below 20 % at the look, the `case` neither casts nor calls `Repeat`: the event is gone for the fight, so at
   the first look (5 s after the pull, everyone healthy) the ability dies. Fix: cast at `target`; with no target, `Repeat(1 s)`.
   LA5's clause and LA6 change with it (LA6 becomes M: a `spell 24239 by 49008` on One within 1.5 s of One dropping below 20 %,
   then every 6 s).
2. **Medium.** `br:20-21`: `SPELL_WRATH = 27737`, the Moonfire's id: Mallon's first form casts its area Moonfire at the victim
   every 20 s besides its own Moonfire every 50 s, and has no Wrath. Fix: a Wrath id (DECISIONS 2: default 9912, Wrath rank 8,
   `st:8000`); ML2's clause changes with it.
3. **Medium.** `br:121`, `:180`, `:248`, `:340`, `:407`, `:476`, `:553`, `:663`, `:730`, `:813`, `:891`: `SetInCombatWithZone()` on
   maps 0 and 1 only logs "isn't an instance" (`Cre:2934`), one `[err]` per pull per rare on every C++ world, and reddens every
   card's `forbid_err`. Fix: drop the eleven calls (the open world has no zone to put in combat). Until it lands, the cards need a
   `world_noise` row in trt (`crates/trt/src/testrun/world_noise.toml` has none for this line), DECISIONS 3.
4. **Low.** `br:1023-1031`: M-0L1Y's first Overclock leaves `m_spell2Timer` below `diff`, so the `else` branch casts 46266 again
   on the next update before setting 24 s. Fix: set `m_spell2Timer = 24000` with `m_spell2FirstCast = false`.
5. **Low.** `br:1013-1017`, `br:1024-1026`, `br:1033-1036`: M-0L1Y ignores every cast result, so a cast lost to a stun or a
   cast in progress waits a whole period. Fix: re-arm only on `CAST_OK`, else 100 ms, like the other eleven.
6. **Low.** `br:776-787`: Zareth's Immolate with no eligible attacker neither casts nor re-arms: the event is gone for the
   fight (a group of pets and totems only, or a moment with no attacker). Fix: `Repeat(100)` (or 1 s) in the `else`.
7. **Trivial.** `br:194-196`, `br:492`, `br:678`, `br:829`, `br:905`: the enrage flag is set whatever the cast result; with
   `CF_FORCE_CAST` and no `CF_TRIGGERED` (Knight, Kin'Tozo, Jal'akar, Ashbeard) a cast in progress (`CAST_FAIL_IS_CASTING`)
   loses the enrage for the fight.
8. **Trivial.** Dead code and redundancy: `br:7` (a stray comment), `br:29-30`, `br:53`, `br:77-78` (unused spells and events),
   `br:576` (`advance(itr, 0)`), `br:548` and `br:725` (`Reset` removes auras `RemoveAurasAtReset` already removed, `SAI:88-106`).
9. **Trivial.** Names that mislead: `SPELL_ICE_BREATH` is 'Freeze', `SPELL_PARRY` is 'Claw Cover', `SPELL_RAGE` is a second
   'Enrage'; display 18750 is a bare number at `br:314`.
10. **Doc.** `readme:3`: a task token. Fix: drop it.
11. **Medium.** `br:706`, `br:776`, `br:848`, `br:866`, `br:924`: Sunder Armor 11596, Sweeping Strikes 12292, Thunder Clap 11581 and Demoralizing
   Shout 11556 cost rage (`powerType` 1, 100-200), and the units have none: `CanCastSpell` answers `CAST_FAIL_POWER` (`CAI:68-69`), so the
   event retries every 100 ms and the spell never comes (Kin'Tozo cast no 11596 in 95 s, Ashbeard no 11556, w2-20261122); 12292's
   `CF_FORCE_CAST` skips `CanCastSpell` but the spell's own power check fails it. Fix: `CF_TRIGGERED` on the four casts (KT2, JA1, JA3,
   AB1, ZA5 turn green with it; the zero-cost warrior spells, Shield Block, Cleave, Slice and Dice, Evasion, are cast).

Rows defects:
- **R1 (high): no rows.** On a rows world the eleven bosses are plain melee elites under AggressorAI and M-0L1Y casts its spell
  list instead of its own fight (D1-D5). The package `ra-rows` (a dated world update on fork/1181dev, like the Dark Reaver's
  rk-rows; **do not build now**):
  - Ids: **5503701-5503799** (99 ids, free: Sources; again by `scripts/package_gate.py` before its hand-off).
  - `creature_template.ai_name` 'EventAI' on the twelve entries; `spell_list_id` 0 on 61498 (folds the spell-list difference:
    today 180181 runs on a rows world only).
  - Per unit, `creature_ai_events` / `creature_ai_scripts`: one `TIMER_IN_COMBAT` 0 per timed spell with `EFLAG_REPEATABLE`,
    `EFLAG_PRECISE` and `EFLAG_CHECK_RESULT` (initial `lo..hi`, repeat `R..R`), the target as the C++ (`TARGET_T_HOSTILE` 1 for
    the victim, self for the self casts, `TARGET_T_HOSTILE_RANDOM` 4 with the no-totem, no-pet select flags for Zareth's
    Immolate); `AGGRO` 4 for 10293 (`CAST_SPELL` 15, triggered) and 19626 (`ADD_AURA` 74); one health event per mark, once,
    built strict (the builder proves x0 silent and x1 firing on a lab world: D11); `EVADE` 7 where a flag, phase, form or aura
    must go (`REMOVE_AURA` 14, `MORPH_TO_ENTRY_OR_MODEL` 23 back, `SET_PHASE` 44 0).
  - Mallon: phase 0 (the first form: Moonfire, the fixed Wrath), the 50 % event (`CAST_SPELL` 24085, `SET_PHASE` 44 1, a 250 ms
    step to `MORPH` 23 model 18750), phase 1 (Moonfire first at 15 s after the mark, then 50 s; Healing Touch 30-70 s, then 70 s;
    Regrowth below 10 %, once, triggered).
  - Larsarius: the fixed Hammer of Wrath (a 1 s repeating look; `TARGET_T_UNIT_PASSING_CONDITION` 36 with a health-percent
    condition below 20 % on a player of the threat list; a 6 s repeat after a cast), so the rows follow item 1's fix.
  - M-0L1Y: Strike at 0 s, then 8 s; Overclock at 3 s, then 24 s (item 4's fixed form).
  - About 50 event rows and as many script rows: the block holds them per table.
  - **What rows may not express here**: nothing known; the builder confirms each form against `SMh` / `EAI` first (a health
    event's strict edge and target type 36 above all). A form rows cannot say goes as a core request, not a divergence.
  - Post-check: on a rows world every card turns green but Mode C++.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every timer read on no line, a first line out of its window or a gap out of its range; C1 on an "isn't an instance" line; C4 on a spell after the evade or an aura left; KG2, KN4, KT3, JA4, AB2, ML3, ML6 on a buff at x0/y0 or none at x1/y1; KG3, KN5, KT4, JA5, AB3 on no buff after the re-pull; ML4, ML7 on another display; LA1, ZA1 on a missing aura; LA5 on any 24239 line; GT3 on no `seen 3909`; MO8 on any 12553 / 8398 line |
| 2. GM-set vs played | (the character: 4.1) played: the walk in, the pull, the attack, the fight, the re-pull; GM-set: the hop, god mode, the health pool, the reads, the evade (`.gm on`), the HP pushes (`.damage`), LA5's low One, the Restore |
| 3. places a player cannot reach | none known: every spot is open ground (the high spots of Mallon and Ashbeard a lab point, 7.7) |
| 4. which world | W2: `.npc aiinfo` names the unit's struct on a C++ world and CreatureEventAI on a rows world |
| 5. shortcut kills | none: no card kills; `.damage` on the unit alone for the marks |
| 6. anchored windows | the fight on `a` (the unit's own attack line), the pushes on `x0..y1`, the evade on `e`, the re-pull on `p`; clock windows only, no `wait_for` but the pulls' |
| 7. scaled | none (the real timers; the HP pushes stand for the fight's damage, they scale nothing) |
| 8. what the cards do not see | the E and U rows (section 3); the self-cast Hammer of Wrath, the double Overclock, Zareth's dropped Immolate; items 5-9 off the path |
| 9. console errors | `forbid_err` from Setup; item 3's line on C++ until its fix (DECISIONS 3); on rows "Script not found" is the start's, before the run |
| 10. staleness | `depends` = the module, `trt:crates/trt/`, R1's update once it exists |
| 11. Setup does only its subject | one hop, the premises, `.god on`, the health pool, a stand 30 yd off; no clear, no kill |
| 12. the lead's faction | One (Alliance): every unit is hostile to both factions on contested or neutral ground (4.1) |

## DECISIONS (for the reviewer; the default first)

1. Cards per unit.
   - Default: **one card per unit** (twelve cards, each under 5 min).
   - Alternative: cut ra-mallon (HP push 2, Evade and Re-pull into ra-mallon-regrowth).
2. Mallon's Wrath id (item 2).
   - Default: 9912 (Wrath rank 8, a level 58 caster's rank), fixed on `fix/ra-module`; R1 and ML2 follow.
   - Alternative: drop the Wrath event (Mallon's first form keeps its Moonfire only); ML2 then reads no 27737 at the 20 s cadence.
3. The pull's error line (item 3, C1).
   - Default: drop the eleven `SetInCombatWithZone()` calls on `fix/ra-module` before the first C++ run.
   - Alternative: a `world_noise` row in trt for "call SetInCombatWithZone for map (id: 0|1) that isn't an instance" naming the
     eleven entries (a trt need), and C1 becomes E.
4. Larsarius's Hammer of Wrath (item 1).
   - Default: fix it (cast at the target; a 1 s look while nobody is low); the fix, R1's form and LA5/LA6's clauses land together.
   - Alternative: keep the C++ as it is (LA5 judged as is) and build R1 to the same no-cast behaviour.
5. Re-pull on every health-mark card.
   - Default: yes (each struct resets its own flag: KG3, KN5, KT4, JA5, AB3, ML7).
   - Alternative: only ra-kargron and ra-mallon; the others' flag resets become E (reading).
6. Module defects 1-10.
   - Default: items 1-6 (high, medium, low) fixed on `fix/ra-module`, R1 copies the fixed forms; items 7-9 notes; 10 in the same
     fix.
   - Alternative: fix all; each behaviour change copied into R1 in the same package.

## Counts

82 mechanic rows: M 54, E 24, U 4. All 54 M are read by a card.

| Class | Rows |
|---|---|
| M (54) | W2, C1, C4, TG1, TG2, KG1, KG2, KG3, ML1, ML2, ML3, ML4, ML5, ML6, ML7, GT1, GT2, GT3, CR1, CR2, CR3, KN1, KN2, KN3, KN4, KN5, LA1, LA2, LA3, LA4, LA5, LA7, KT1, KT2, KT3, KT4, ZA1, ZA3, ZA4, ZA5, ZA6, ZA8, JA1, JA2, JA3, JA4, JA5, AB1, AB2, AB3, MO1, MO2, MO4, MO8 |
| E (24) | W1, W4, W5, C2, C3, C5, C6, TG3, KG4, ML8, ML9, GT4, CR4, KT5, ZA2, MO5, MO6, MO7, S1, S2, S3, S4, S5, S6 |
| U (4) | W3, LA6, ZA7, MO3 |

D: 20:

| Class | Count | D |
|---|---|---|
| rows wrong | 5 | D1, D2, D3, D4, D5 |
| module wrong | 6 | D6, D7, D8, D9, D13, D18 |
| open | 0 | none |
| accepted | 1 | D10 |
| rows equal | 8 | D11, D12, D14, D15, D16, D17, D19, D20 |

Module defects: 11 items: high 1 (item 1, Hammer of Wrath at himself and dropped), medium 3 (items 2-3, 11), low 3 (items 4-6),
trivial 3 (items 7-9), doc 1 (item 10). Rows defects: 1 (R1 high, with 61498's spell list folded in). Rows wip: **needed** (R1,
one package `ra-rows`, ids 5503701-5503799, not built). Core needs: none known; one trt need only on DECISIONS 3's alternative.

Old cards: none of the module's; the number hits keep; bp-grark, bp-grark-lost, sg-suntara and sg-suntara-lost keep with a "not
with" note (section 2).

Open checks: 10 (6.1-6.10).

New cards: 12, each led by One (Alliance), each title starting with `Rares:`:

| Folder | Cards |
|---|---|
| `Tarangos` | ra-tarangos |
| `Kargron` | ra-kargron |
| `Mallon` | ra-mallon |
| `Grugthok` | ra-grugthok |
| `Crendus` | ra-crendus |
| `Wandering-Knight` | ra-knight |
| `Larsarius` | ra-larsarius |
| `Kintozo` | ra-kintozo |
| `Zareth` | ra-zareth |
| `Jalakar` | ra-jalakar |
| `Ashbeard` | ra-ashbeard |
| `Molly` | ra-molly |
