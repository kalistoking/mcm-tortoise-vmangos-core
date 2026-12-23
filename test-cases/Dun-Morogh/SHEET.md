# Dun Morogh (map 0, zone 1): the audit sheet

Opus 5.5, 2026-11-09 (EPIC10 zone sheet, board DO1; DO2 = the module defect list of 8.2). Same structure as
`test-cases/Grim-Reaches/SHEET.md` and `test-cases/Windhorn-Canyon/SHEET.md`. the owner’s rule of 2026-11-02: a zone is done like a
dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that differ from the C++
are a rows defect unless the C++ is proven wrong, A16). Row ids (NF5, Q1 ...) are cited in the quotes of the cards to be generated;
D-numbers are the parity differences of section 1.6.

It covers the whole module `modules/mod-zone-dun-morogh`: **one** registered name, `npc_narm_faulk` (`dm:71-79`), a `ScriptedAI` for
Narm Faulk 6177, the dwarf who lies dead in Dun Morogh until a player uses the Symbol of Life 6866 (spell 8593) on him (`dm:17-64`).
With it the base data that AI leans on: Narm's template and his one spawn (dead by default), the Symbol item, the spell and its
corpse-only target row, his `script_texts` line and the Paladin quests 1779 / 1783 / 1784 around him.

**Count:** 18 mechanic rows: M 13, E 2, U 3 (12 M read by a new card; W1 is a log read for the lab). **Cards: 3** new (`do-` prefix,
none exist yet): do-narm-rescue, do-narm-again, do-narm-hostile. No old card touches the zone. **Rows:** **exist** on fork/1181dev:
`sql/database_updates/world/20261020150500_world.sql` (SpellHit census card 14, second file; shared with Henze Faulk 6172 of
mod-zone-elwynn-forest and Yenniku 2530). A plain world update, not a `sql/d6/*_as_rows` pair, no restore file. **D: 8** (open 1,
rows wrong 1, module wrong 2, accepted 1, equal on both 3). **Module defects (DO2): 4 items** (low 2, doc 1, trivial 1). **Rows defects: 3**
(R1 medium: a rows wip package, applied as update 20261109220000; R2 trivial; R3 low: found by the r357 runs, see 8.2).

Research only: no run, no MySQL, no lab. Live-only facts are open checks in section 6; lab questions in section 7. Sources:

- **C++** = `modules/mod-zone-dun-morogh/` on fork/1181dev **281bc15c7**, read in this worktree (tc/do-sheet off fork
  tc/cards-new-way 0dd2eeb8d; `git diff HEAD fork/1181dev -- modules/mod-zone-dun-morogh` is empty; the module's last change is
  795198132, AM1). 132 lines in all:
  - `dm` = `src/dun_morogh.cpp` (81): `SAY_HEAL` -1000187 (`dm:15`); `npc_narm_faulkAI : ScriptedAI` (`dm:17-64`); `Reset`
    (`dm:27-33`: `lifeTimer` 120000 `dm:29`, `UNIT_DYNAMIC_FLAGS` = `UNIT_DYNFLAG_DEAD` `dm:30`, stand state dead `dm:31`, `spellHit`
    false `dm:32`); an empty `MoveInLineOfSight` (`dm:35`); `UpdateAI` (`dm:37-46`: while he stands, 120 s, then
    `EnterEvadeMode()`; no `DoMeleeAttackIfReady`); `SpellHit` (`dm:48-63`: a unit caster, spell 8593 and not `spellHit` (`dm:54`) ->
    `DoCastSpellIfCan(self, 32343)` `dm:56`, stand `dm:57`, dynamic flags 0 `dm:58`, `DoScriptText(SAY_HEAL, self, caster)` `dm:60`,
    `spellHit` true `dm:61`); `GetAI` (`dm:66-69`); `AddSC_dun_morogh` (`dm:71-79`: name `dm:76`, `GetAI` `dm:77`, `RegisterSelf`
    `dm:78`).
  - `ldr` = `src/mod_zone_dun_morogh_loader.cpp` (22): conf `mod-zone-dun-morogh.Enable`, default true (`ldr:15`); the lines
    "[mod-zone-dun-morogh] disabled by mod-zone-dun-morogh.Enable -- no script registered" (`ldr:17`) or "[mod-zone-dun-morogh] Dun
    Morogh's scripts registered from the module" (`ldr:21`), `AddSC` at `ldr:20`.
  - `conf` = `conf/mod-zone-dun-morogh.conf.dist` (12, `Enable = 1` at `conf:12`); `readme` = `README.md` (17).
- **Rows** = `r150` = `sql/database_updates/world/20261020150500_world.sql` on fork/1181dev (77 lines, read by `git show`): header
  `r150:1-16` (the gate: a loaded module's AI comes first, so no row is read; undo `r150:15-16`); `broadcast_text` 9026901 'Thank you,
  dear $C, you just saved my life.', chat 0 (say), language 7 (`r150:32`); `creature_ai_events` for 6177: 9026101 SPAWNED (type 11,
  `r150:39`), 9026103 SPELLHIT 8593 (type 8, inverse phase mask 2 = phase 0 only, `r150:41`), 9026105 TIMER_OOC 120000 (type 1,
  inverse phase mask 1 = phase 1 only, `r150:43`), all `event_flags` 1 (repeatable); Henze 6172's twins 9026102 / 9026104 / 9026106
  run the same scripts (`r150:40`, `:42`, `:44`); `creature_ai_scripts` 9026101 (stand 7 dead, field 143 `UNIT_DYNAMIC_FLAGS` = 32,
  `r150:52-53`), 9026103 (stand 0, field 143 = 0, TALK 9026901, SET_PHASE 1, `r150:54-57`), 9026105 (SET_PHASE 0, stand 7, field 143
  = 32, `r150:58-60`); `ai_name` 'EventAI' where empty for 2530, 6172, 6177 (`r150:77`). Spec and review: `docs/spellhit-census-card14.md`
  on fork/1181dev (`cen`; Narm H06 `cen:114`: "32343 not in spell_template, the C++ cast fails"; the Faulks `cen:210-219`; the gate
  `cen:83-104`; its tests T1-T4 `cen:340-346` are proposals, not cards).
- **World** (all in `sql/`, identical in this worktree and on fork/1181dev):
  - `w0510` = `database_updates/world/20260510092659_world.sql`: template 6177 (`w0510:6882`: level 8, 163 hp, faction 122,
    `npc_flags` 2 (quest giver), `unit_flags` 4096, detection 18 yd, `ai_name` '', `equipment_id` 6177, `flags_extra` 524288,
    `script_name` 'npc_narm_faulk').
  - `cre` = `base/tw_world_creature.sql:57`: **guid 6129, map 0, -5784.32 -2055.22 408.232, o 0.05236, respawn 270 s,
    `spawn_flags` 128 (dead by default)**; no `creature_addon` row for 6129; no base `creature_ai_events` row for 6177.
  - `fac` = `base/tw_world_faction_template.sql:51`: 122, `hostile_mask` 4 (hostile to the Horde only).
  - `txt` = `base/tw_world_script_texts.sql:52`: -1000187, the same English line, type 0 (say), language 7 (Common).
  - `spl` = `base/tw_world_spell_template.sql:7160`: 8593 Symbol of Life (effect DUMMY, target type 38, `castingTimeIndex` 7,
    `rangeIndex` 5, `interruptFlags` 15). Spell 32343 is in no file under `sql/`.
  - `sst` = `base/tw_world_spell_script_target.sql:42`: 8593, type 2 (a dead creature) -> 6172, 6177.
  - `w0505` = `database_updates/world/20260505222630_world.sql:6234`: item 6866 Symbol of Life (class 12, `spellid_1` 8593,
    `spelltrigger_1` 0 on use, `spellcharges_1` -1 (used up), `required_level` 12, `allowable_class` -1, `max_count` 1, bonding 1).
  - `w0507` = `database_updates/world/20260507165648_world.sql`: quests 1779 (SrcItem 6866), 1783 "The Tome of Divinity"
    (`w0507:2426`: RequiredClasses 2 Paladin, RequiredRaces 589, "Take the Symbol of Life and resurrect Narm Faulk in Dun Morogh.",
    no ReqItem, no ReqCreatureOrGO, no ReqSpellCast), 1784 (ReqItem 6847), 1785; `w0507b` = `20260507184157_world.sql`: Narm ends 1783
    (`w0507b:1940`) and gives 1784 (`w0507b:8138`).
- **Core** on fork/1181dev 281bc15c7 (read by `git show`): `CreatureAISelector.cpp:41-47` (a script's `GetAI` first) and `:73` (then
  `ai_name`); `SpellEffects.cpp:724-731` (8593's DUMMY: `SetDeathState(JUST_ALIVED)` on a creature); `Spell.cpp:691-735`,
  `:785-797` (`spell_script_target` type 2 needs a corpse), `:1244`, `:1667-1673`; `Creature.cpp:2119-2232` (`SetDeathState`;
  `:2144` a dead-by-default unit made alive gets the corpse-decay and respawn timers; `:2202-2232` JUST_ALIVED: full health, dynamic
  flags 0, `LoadCreatureAddon(true)`, `npc_flags` from the template), `:1361` (`m_corpseDelay` = `Corpse.Decay.NORMAL`), `:422-428`,
  `:897-935`, `:957-960`, `:997-1015` (the alive dead-by-default unit is removed when that delay runs out and respawns as a corpse),
  `:1105` (`AI()->UpdateAI`); `World.cpp:1300` and `mangosd.conf.dist.in:959` (`Corpse.Decay.NORMAL`, default 300 s);
  `ScriptedAI.cpp:88-112` (`EnterEvadeMode` -> `Reset`); `CreatureAI.cpp:128`, `:172` (a cast of an unknown spell -> an `outErrorDb`
  line), `:448-470`; `CreatureEventAI.cpp:77-138`, `:161-211` (events read at creation), `:1087-1140` (JustDied: phase 0),
  `:1142`, `:1209-1229`, `:1382-1447` (`MoveInLineOfSight`: aggro by sight), `:1483-1505`, `:1735-1812` (`UpdateAI`:
  `DoMeleeAttackIfReady`); `ScriptCommands.cpp:50-121` (TALK), `:174-216` (FIELD_SET), `:1807-1831` (STAND_STATE, a no-op on a dead
  unit), `:2218-2235` (SET_MELEE_ATTACK 42), `:2256-2298` (SET_PHASE), `:4081-4100` (SET_DETECTION 112, `datalong3` 1 = sight aggro
  off, `ScriptMgr.h:924-926`); `UpdateFields.h:349` (field 143 = `UNIT_DYNAMIC_FLAGS`); `Commands.cpp:2862` (`.die`),
  `:3409-3447` (`.npc info`: "Unit Flags: %u. / Dynamic Flags: %u. / Faction Template: %u.", `mangos_string` 542),
  `:4979-5001` (`.respawn`), `:10715-10735` (`.npc aiinfo`: AIName, the AI class by `typeid`, ScriptName).

World convention: ONE card per subject, the same file run on a C++ world (i2 / w2: the module loaded) and on a rows
world (i3 / w1: the module not loaded, `r150` applied; the port notes: w1 logs
"Script not found: npc_narm_faulk", w2 has all 105 modules). The world picks the mode; the card neither cleans nor switches it. The
C++ is the reference unless proven wrong (A16). A premise failure is "nelze posoudit", not red. Every card lists both of its runs
.

**World proof: in game, yes.** Unlike Grim Reaches, the module gives Narm an AI of its own: `.npc aiinfo` prints the class
`npc_narm_faulkAI` (in its namespace) on a C++ world and `CreatureEventAI` on a rows world, with AIName `EventAI` (from `r150:77`) and
ScriptName `npc_narm_faulk` on both (`CreatureAISelector.cpp:41-47`, `:73`; `Commands.cpp:10715-10735`). Every card records it in
its Setup and asserts the class its run's world needs (W2).

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes or a chance, **U** unobservable (the
reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

Marks: `s` the Setup hop, `h` the Symbol use (the rescue), `l` the lie-down read, `h2` the second Symbol use, `c` the corpse's
return, `k` the kill, `x` the faction change.

## 1. Inventory

### 1.1 Units, items, quests (map 0)

| Entry | Name | Facts | Spawn | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 6177 | Narm Faulk | level 8, 163 hp, faction 122 (hostile to the Horde only), quest giver, detection 18 yd (`w0510:6882`, `fac:51`) | 6129, -5784.32 -2055.22 408.232 o 0.05236, 270 s, **dead by default** (`cre:57`) | `npc_narm_faulkAI` | `CreatureEventAI` (`r150:77`) |
| 6866 (item) | Symbol of Life | use: 8593, one charge, used up; level 12; any class; one at a time (`w0505:6234`) | from 1779 (SrcItem) | | |
| 8593 (spell) | Symbol of Life | DUMMY; target only a dead 6172 / 6177 (`spl:7160`, `sst:42`) | | | |
| 1783 (quest) | The Tome of Divinity | Paladin; ends at Narm, no objective (`w0507:2426`, `w0507b:1940`); Narm gives 1784 (`w0507b:8138`) | | | |

Henze Faulk 6172 (Elwynn Forest) has the same C++ shape in `mod-zone-elwynn-forest` (`elwynn_forest.cpp:71-79`) and shares every
`r150` script; he belongs to the Elwynn sheet. No gameobject, areatrigger, event or gossip of the zone is named by the module.

### 1.2 The way in

`.go creature 6129` (the guid's live spot). One is Alliance (the thanks are in Common, language 7, `txt:52`, `r150:32`; a Horde One
would read garbled text and would be his enemy, faction 122). No `game_tele` row is needed.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); w1 logs "Script not found: npc_narm_faulk" | the world log at start: a log read for the lab (6.9) | M | n/a | none (the card's run starts after the world's start) |
| W2 | the AI of the module's unit | class `npc_narm_faulkAI` (`dm:66-69`, `CreatureAISelector.cpp:41-47`) | class `CreatureEventAI` (`ai_name` 'EventAI' from `r150:77`, `CreatureAISelector.cpp:73`) | `.npc aiinfo` on Narm, reply waited for: `npc_narm_faulkAI` on i2 / w2, `CreatureEventAI` on i3 / w1 (premise: a wrong class is "nelze posoudit") | M | differs by design (the proof) | all three (Setup) |
| W3 | the module unloaded while running | the AI already made stays until he is made again | the rows act from his next creation | none: `module unload` is a console command, not a player's act | U | D7 | none |

### 1.4 Narm Faulk (6177) and the Symbol (8593), "NF"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| NF1 | one Narm at the live spot, a corpse at spawn | base (`cre:57`, `spawn_flags` 128); `Reset` also sets dynamic flags dead and stand dead (`dm:30-31`) | base; 9026101 at spawn does the same (`r150:39`, `:52-53`; stand is a no-op on a corpse, `ScriptCommands.cpp:1807-1831`) | `seen 6177` s..s+8 `mn 1`; Lua `UnitIsDead('target')` = 1 and `.npc info` "Dynamic Flags: 32." (premise; if not, `.respawn` and read again, lab point 5) | M | = | all three |
| NF2 | the Symbol takes only a corpse | `sst:42` type 2 (`Spell.cpp:691-735`, `:785-797`) | the same | after the lie-down (NF8, alive with dead flags): a second Symbol use at h2: forbid `spell 8593 by player hit on 6177` h2..h2+5, forbid the thanks h2..h2+5, Lua bag count 6866 = 1 at h2+5 (the refusal does not use the item up; lab point 3) | M | = | do-narm-rescue |
| NF3 | the Symbol brings him back to life | `SpellEffects.cpp:724-731` -> `SetDeathState(JUST_ALIVED)` (`Creature.cpp:2202-2232`: full health, dynamic flags 0, addon, quest-giver flag) | the same (core) | wire `spell 8593 by player hit on 6177` h..h+5 (premise); Lua `UnitIsDead('target')` = nil at h+5 | M | = | do-narm-rescue, do-narm-again, do-narm-hostile |
| NF4 | he stands up, the dead flag goes | `dm:57-58` (after the core already did it) | 9026103 stand 0, field 143 = 0 (`r150:54-55`) | `.npc info` "Dynamic Flags: 0." at h+5; an eyes shot of him standing | M | D3 | do-narm-rescue |
| NF5 | the thanks, said to the caster | `DoScriptText(-1000187, self, caster)` (`dm:60`, `txt:52`: say, Common) | 9026103 TALK 9026901 (`r150:56`, `:32`: say, Common, the same text) | chat "Narm Faulk says: Thank you, dear Warrior, you just saved my life." h..h+5 `mn 1` | M | D2 | do-narm-rescue, do-narm-again |
| NF6 | the C++ casts 32343 on himself | `DoCastSpellIfCan(self, 32343)` (`dm:56`): no such spell (`cen:114`), the cast fails with an error line (`CreatureAI.cpp:172`) at every rescue | none | forbid `32343` on the wire h..h+5 (both); the error line is a server-log read: whether the card's console read (FERR) sees it is lab point 2 | M | D1 | do-narm-rescue |
| NF7 | thanks only once per life (the guard) | `spellHit` (`dm:54`, `:61`), cleared by `Reset` (`dm:32`) | phase gate: 9026103 only in phase 0, sets phase 1 (`r150:41`, `:57`) | none: a second Symbol needs a corpse, and he is not one between the rescue and his removal (NF2) | U | = | none |
| NF8 | 120 s on his feet, then he lies down alive | `dm:39-45` -> `EnterEvadeMode` -> `Reset` (`ScriptedAI.cpp:88-112`; `dm:30-31`) | 9026105 TIMER_OOC 120 s in phase 1 -> phase 0, stand 7, field 143 = 32 (`r150:43`, `:58-60`) | `.npc info` "Dynamic Flags: 0." at h+110 (not early); "Dynamic Flags: 32." at h+125; an eyes shot of him lying | M | D3 | do-narm-rescue |
| NF9 | about 300 s after the rescue he is removed and comes back as a corpse | core: the alive dead-by-default unit gets the corpse-decay delay (`Creature.cpp:2144`, `:1361`, `:997-1015`; `Corpse.Decay.NORMAL` 300 s, `mangosd.conf.dist.in:959`) | the same (core) | wire `gone 6177` h+280..h+330 and `seen 6177` after it, `mn 1` each; Lua `UnitIsDead` = 1 on the new Narm at c+3 (lab point 4: the delay per world) | M | = | do-narm-rescue |
| NF10 | he never aggroes by sight and never swings | empty `MoveInLineOfSight` (`dm:35`); `UpdateAI` has no melee (`dm:37-46`) | `CreatureEventAI` aggroes by sight (`CreatureEventAI.cpp:1382-1447`) and swings (`:1735-1812`) at anyone hostile | made hostile at x (`.modify faction 14` with him selected; a Horde passer-by's case): forbid `attack start by 6177` x..x+10 (One stands on his spot, visible, not a GM, does not attack: the sight half); then One attacks him (`.modify hp 100000` first so the fight lasts) at a: premise "You hit Narm Faulk" a..a+10, forbid "Narm Faulk hits / misses / crits you" and "Narm Faulk attacks." a..a+10 (the swing half: a swing needs a fight, and the faction alone starts none, r357) | M | D4 | do-narm-hostile |
| NF11 | a fight ended by an evade | `EnterEvadeMode` -> `Reset`: he lies down at once, the guard cleared (`ScriptedAI.cpp:88-112`) | the evade keeps phase 1; the OOC timer runs on, lies down at 120 s from the rescue | none: needs a Horde attacker who then leaves; NF10 keeps the fight from starting on the C++ side | E | D5 | none |
| NF12 | killed after the rescue, then rescued again: the thanks again | `spellHit` stays true through the death (no `Reset` at death or at JUST_ALIVED): **no** thanks; `lifeTimer` is not reset either | JustDied sets phase 0 (`CreatureEventAI.cpp:1087-1140`): 9026103 fires again, thanks | `.die` at k (a Horde player's kill), `.additem 6866`, the second use at h2: premise hit h2..h2+5; chat thanks h2..h2+5 `mn 1` (rows green; C++ red until DO2 item 2) | M | D6 | do-narm-again |
| NF13 | on a C++ world the rows stand down | the module's AI | no `CreatureEventAI` is made, no row is read (`CreatureAISelector.cpp:41-47`) | none beyond W2: the rows' absence on i2 has no event of its own | U | = (D7) | none |

### 1.5 The Symbol item and the quests, "Q"

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| Q1 | the Symbol is used from the bag and used up (charges -1) | `w0505:6234` | Lua bag count of 6866 = 0 at h+5 | M | = | do-narm-rescue |
| Q2 | the Paladin chain: 1779 hands the Symbol out (SrcItem 6866), 1783 ends at the risen Narm (no objective), he then gives 1784 | `w0507:2426`, `w0507b:1940`, `:8138` | none: base data, not the module; One is a Warrior; the Setup gives the Symbol by FALLBACK `.additem 6866` | E | = | none |

### 1.6 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the self-cast 32343 at the rescue | `dm:56`: an unknown spell, the cast fails, an error line per rescue (`CreatureAI.cpp:172`) | nothing | **module wrong** (DO2 item 1): the rows already match what a player sees | NF6 |
| D2 | where the thanks come from | `script_texts` -1000187 (`txt:52`) | `broadcast_text` 9026901 (`r150:32`) | **equal on both**: same text, say, Common, to the caster | NF5 |
| D3 | who stands him up and clears the flag | `dm:57-58`, after the core's JUST_ALIVED already did both (`Creature.cpp:2202-2232`) | 9026103 (`r150:54-55`), the same moment; at 120 s `Reset` (`dm:30-31`) vs 9026105 (`r150:58-60`), both 120 s after the rescue (the C++ counts in `UpdateAI` while he stands, the rows' OOC timer from the event) | **equal on both** (the windows give 15 s) | NF4, NF8 |
| D4 | aggro by sight and melee | none (`dm:35`, `dm:37-46`) | `CreatureEventAI`'s own (`CreatureEventAI.cpp:1382-1447`, `:1735-1812`): with faction 122 any Horde player in 18 yd is attacked, a corpse-looking Narm included after NF8 | **open**, rows defect R1 | NF10 |
| D5 | an evade out of a fight | `Reset` at once (lies down, guard cleared) | phase 1 kept; lies down at 120 s | **accepted**: Horde-only, and gone once R1 keeps the rows out of fights | NF11 |
| D6 | the guard after a death | `spellHit` and `lifeTimer` survive the death: the next rescue is silent and lies down early | phase 0 at JustDied: the thanks again, a fresh 120 s | **module wrong** (DO2 item 2): a quest NPC that thanks once per life; the rows are right | NF12 |
| D7 | the rows on a C++ world; the module unloaded at run time | the module's AI | not made (gate, `r150:9-11`); after an unload the rows act from his next creation | **equal on both** by design | W3, NF13 |
| D8 | the guard after a corpse-delay removal | every respawn calls `ScriptedAI::JustRespawned` -> `Reset` (`ScriptedAI.cpp:108-112`): `spellHit` false, the next rescue thanks | `CreatureEventAI::JustRespawned` -> `Reset` (`CreatureEventAI.cpp:531-571`) re-arms the timers and keeps `m_Phase`; only JustDied (`:633`) and 9026105 set phase 0. An alive Narm removed by his decay timer (`Creature.cpp:878-889`, real time) before his AI's 120 s ran (`UpdateAI(diff)` `:977`, the AI clock stops while no player is near) respawns as a corpse in phase 1, and the next rescue is silent (9026103 is phase 0 only, `r150:41`) | **rows wrong**, rows defect R3 | NF5 (r357: do-narm-hostile on w1) |

### 1.7 Under the loaded module (what the rows add on a C++ world)

| Rows `r150` writes | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` 'EventAI' for 6177 (`r150:77`) | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:41-47`); `.npc aiinfo` prints the name only |
| `creature_ai_events` 9026101 / 9026103 / 9026105 (`r150:39-43`) | no | no `CreatureEventAI` is made |
| `creature_ai_scripts` 9026101 / 9026103 / 9026105 (`r150:52-60`) | no | read only by those events; shared with Henze 6172 (9026102 / 9026104 / 9026106) |
| `broadcast_text` 9026901 (`r150:32`) | no | read only by 9026103 |
| condition 9026801, generic 9026801, Yenniku 9026110 (`r150:20-25`, `:45`, `:61-75`) | other modules | not this sheet |

Verdict: nothing doubles; Narm thanks once on either world.

## 2. Existing cards (read)

None. No card in `test-cases/` or in trt `Claude outputs/karty/test/` names Narm, `npc_narm_faulk`, 6129, 6177, 8593 or the Symbol
(the hits on 6177 / 6866 in `test-cases/Gnomeregan/` and `test-cases/The-Black-Morass/` are a broadcast id and a spell id of other
units). The census tests T1-T4 (`cen:340-346`) were never cards. Nothing to rewrite or retire.

## 3. Gap classes (every E and U line)

- **E** (2): NF11 (an evade out of a Horde fight; R1 removes the fight on the rows side), Q2 (the Paladin chain is not played; the
  Symbol is a FALLBACK `.additem`).
- **U** (3): W3 (`module unload` is a console command), NF7 (no second rescue is possible while he is alive), NF13 (the rows' absence
  on i2 has no event; W2 is the proof).
- **M without a card** (1): W1, a log read for the lab (6.9).

## 4. Party

One alone (`party = ["One"]`, `group = false`), a level 60 Alliance Warrior (the Symbol has no class limit, `w0505:6234`; the
thanks read "dear Warrior"). `.god on` in the Setup (do-narm-hostile on a rows world before R1: Narm swings at One). GM only for the
setup and the reads (`.gm on/off`, `.god on`, `.go creature 6129`, `.additem 6866`, `.npc aiinfo`, `.npc info`, `.respawn`, the
gated `.die` and `.modify faction`). No bots.

## 5. Card plan (3 cards)

| Card | Folder | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| do-narm-rescue | `Narm-Faulk` | i2 / w2 | i3 / w1 | Setup; Rescue; Standing; Lie-down; Refused; Corpse | W2, NF1-NF6, NF8, NF9, Q1 | 345 s |
| do-narm-again | `Narm-Faulk` | i2 / w2 | i3 / w1 | Setup; Rescue; Kill; Again | W2, NF1, NF3, NF5, NF12 | 40 s (+ his 300 s tail) |
| do-narm-hostile | `Narm-Faulk` | i2 / w2 | i3 / w1 | Setup; Rescue; Hostile; Attacked; Restore | W2, NF1, NF3, NF10 | 75 s (+ his 300 s tail) |

Expected: do-narm-rescue green on both worlds (D1 is not seen by a player; lab point 2 for the error line). do-narm-again **red on
the C++ world** until DO2 item 2 (D6, module wrong), green on rows. do-narm-hostile **red on the rows world** until R1 (D4, open),
green on C++ (r357: R1 is applied, both expected green; its Rescue premise needs a rows Narm free of R3, see the run order below). A rows world needs `r150` applied before its start (open checks 4, 5).

**Split across worlds:** yes, each card is one file run on the C++ world and on the rows world; map 0 is per world, so the two runs
share nothing. **Within one world** all three use the one guid 6129 and leave him alive: run them one after another, rescue first,
again last, and start the next only when he is a corpse again (NF9: about 300 s after the last rescue; do-narm-rescue waits it out
itself). Until R3 is fixed, a rows world (w1 / i3) also needs his last lie-down watched: run hostile and again each right after
do-narm-rescue (or after a world restart), never one after the other with only the 300 s wait between them (r357). A kill must never precede a C++ rescue card (D6: a killed, then rescued Narm keeps `spellHit`), which is why again runs last
and the Setup never uses `.die`. No cut into sub-cards: each is one unit, one place.

**Built (2026-11-09):** the three cards are generated by `test-cases/Dun-Morogh/do_cards.py` into `test-cases/Dun-Morogh/Narm-Faulk/<card>/card.toml`
(do-narm-rescue 6 steps, do-narm-again 4, do-narm-hostile 4); the mode read is `.npc aiinfo` (W2) in every Setup.

**Reviewed (2026-11-09):** see `REVIEW-cards.md`. The Symbol's 10 s cast puts every use's window at its hit's own line plus 3 s, the
card's clock starts at the hit (lie-down reads at 108 s and 123 s, corpse window 270..335 s), NF9 is read as `hp- 6177 0/` or
`seen 6177 hp 0/`, and NF6 is read on the console (the "spell does not exist" line), not on the wire.

### 5.1 Card spec

Each card's `[card]`: `dungeon = "Dun Morogh"`, `suites = ["Dun-Morogh"]`, `covers = ["modules/mod-zone-dun-morogh/"]`, `depends` =
the module, `rows:20261020150500` (the update), `trt:crates/trt/`; a header comment naming the C++ run (i2 / w2) and the rows run
(i3 / w1) and the world proof (W2). Quotes cite the row ids. English text.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, `.go creature 6129`, wait 8 s; pick him with `until
  TargetByName('Narm Faulk', true)`; `.npc aiinfo` (W2, reply waited for, the world's class asserted); the corpse premise (NF1:
  `UnitIsDead('target')` = 1 and `.npc info` "Dynamic Flags: 32."; else `.respawn`, wait 3 s, read again, lab point 5); `.additem
  6866` (FALLBACK, Q2); `.gm off`. FERR from Setup.
- **Played where a player can**: the Symbol is used from the bag with Narm selected (`UseContainerItem` over the bags for
  `item:6866:`); every read of him is with him selected (a fresh `TargetByName` before each GM read; it lands a frame late). Card
  Lua cannot move One. GM only for the reads, the kill (again) and the faction (hostile).
- **Every window hangs on a mark set by the act and ends inside its step** (`h` the use, `l` the lie-down read, `h2` the second use,
  `c` the corpse's return, `k` the `.die`, `x` the `.modify faction`).
- **The rescue premise**: wire `spell 8593 by player hit on 6177` h..h+5; a missing hit is "nelze posoudit" (lab point 1: the cast
  time of index 7).

Per card:
- **do-narm-rescue.** Setup. Rescue: mark h, use the Symbol (`do symbol=used`); the hit premise; chat "Narm Faulk says: Thank you,
  dear Warrior, you just saved my life." h..h+5 `mn 1` (NF5); forbid `32343` on the wire h..h+5 (NF6). Standing: at h+5 Lua
  `UnitIsDead('target')` = nil (NF3), `.npc info` "Dynamic Flags: 0." (NF4), Lua bag count 6866 = 0 (Q1), eyes shot of him standing.
  Lie-down: wait to h+110, `.npc info` "Dynamic Flags: 0."; wait to h+125, mark l, `.npc info` "Dynamic Flags: 32." (NF8); eyes shot
  of him lying. Refused: `.additem 6866`, mark h2, use it with him selected; forbid `spell 8593 by player hit on 6177` h2..h2+5,
  forbid "Narm Faulk says" h2..h2+5, Lua bag count 6866 = 1 at h2+5 (NF2). Corpse: wait for wire `gone 6177` h+280..h+330 `mn 1`,
  then `seen 6177`, mark c; at c+3 `TargetByName`, Lua `UnitIsDead('target')` = 1, `.npc info` "Dynamic Flags: 32." (NF9). Clean the
  bag: `.additem 6866 -1`.
- **do-narm-again.** Setup. Rescue: mark h, use; the hit premise; the thanks h..h+5 `mn 1` (premise: the first rescue is normal).
  Kill: at h+8 `.gm on`, `.die` with him selected, mark k; Lua `UnitIsDead('target')` = 1 k..k+3 (premise). Again: `.gm off`,
  `.additem 6866`, mark h2, use; the hit premise h2..h2+5; chat "Narm Faulk says: Thank you, dear Warrior" h2..h2+5 `mn 1` (NF12;
  quote: the C++ fails here, D6, DO2 item 2); `.npc info` "Dynamic Flags: 0." at h2+5. He is left alive: the world's next do- card
  waits for his corpse.
- **do-narm-hostile.** Setup. Rescue: mark h, use; the hit premise; the thanks (premise). Hostile: `.gm on`, `.modify faction 14`
  with him selected (only the faction argument; lab point 6), `.npc info` "Faction Template: 14." (premise), `.gm off`, mark x; One
  stands where the hop put him (in 18 yd, in sight; lab point 7) and does not attack; forbid `attack start by 6177` x..x+10 (NF10,
  sight). Attacked (r357: the faction alone starts no fight, so a swing clause there has nothing to read): `.gm on`, `.modify hp
  100000` with him selected, `.npc info` "(max): 100000." (premise), `.gm off`; One holds melee and swings (AttackTarget), mark a;
  premise "You hit Narm Faulk" a..a+10 and him alive at a+10; forbid "Narm Faulk hits you" / "misses you" / "crits you" / "Narm
  Faulk attacks." a..a+10 (NF10, swing). Restore: `.gm on`, `.modify faction 122`, `.modify hp 163`, `.npc info` "Faction
  Template: 122." and "(max): 163.", `.combatstop One`.

## 6. Open checks (the lab, read-only)

Nine points (eight SELECT groups and one log read). Run each on the world DB of i2 (C++) and i3 (rows), and w1 / w2 if they are to
run these cards, and answer per world in the port notes, then a section 9.x here. Points 4, 5
and 9 decide whether a world can run the cards at all.

1. Narm as each world has him (NF1, NF10):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `detection_range`, `ai_name`, `script_name`, `equipment_id`, `flags_extra` FROM `creature_template` WHERE `entry` IN (6177, 6172);
   ```
   Expected 6177: 8 / 8, 163, 122, 2, 4096, 18, `EventAI` (with `r150`; '' without), `npc_narm_faulk`, 6177, 524288.
2. The spawn and the addon (NF1):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `spawn_flags` FROM `creature` WHERE `id` = 6177;
   SELECT * FROM `creature_addon` WHERE `guid` = 6129;
   ```
   Expected: one row, 6129 at -5784.32 -2055.22 408.232 map 0, 270 / 270, `spawn_flags` 128; no addon row.
3. The spell, its target row and the C++'s self-cast (NF2, NF3, NF6):
   ```sql
   SELECT `entry`, `name`, `effect1`, `effectImplicitTargetA1`, `castingTimeIndex`, `rangeIndex`, `interruptFlags` FROM `spell_template` WHERE `entry` IN (8593, 32343);
   SELECT `entry`, `type`, `targetEntry` FROM `spell_script_target` WHERE `entry` = 8593;
   ```
   Expected: 8593 = 3 / 38 / 7 / 5 / 15; **no 32343 row**; targets (2, 6172), (2, 6177).
4. The rows (NF4, NF5, NF8, NF12):
   ```sql
   SELECT `id`, `creature_id`, `event_type`, `event_inverse_phase_mask`, `event_flags`, `event_param1`, `event_param2`, `action1_script` FROM `creature_ai_events` WHERE `creature_id` IN (6177, 6172);
   SELECT `id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `dataint` FROM `creature_ai_scripts` WHERE `id` IN (9026101, 9026103, 9026105) ORDER BY `id`, `priority`;
   ```
   Expected: the six events of `r150:39-44` and nothing else for 6177 / 6172; the nine script steps of `r150:52-60`.
5. The texts (NF5, D2):
   ```sql
   SELECT `entry`, `male_text`, `chat_type`, `language_id` FROM `broadcast_text` WHERE `entry` = 9026901;
   SELECT `entry`, `content_default`, `type`, `language` FROM `script_texts` WHERE `entry` = -1000187;
   ```
   Expected: the same English line, say (0), Common (7), in both.
6. The faction (NF10, D4):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask` FROM `faction_template` WHERE `id` IN (122, 14);
   ```
   Expected 122: `hostile_mask` 4.
7. The item and the quests (Q1, Q2):
   ```sql
   SELECT `entry`, `name`, `spellid_1`, `spelltrigger_1`, `spellcharges_1`, `required_level`, `allowable_class`, `max_count` FROM `item_template` WHERE `entry` = 6866;
   SELECT `entry`, `Title`, `RequiredClasses`, `SrcItemId`, `ReqItemId1`, `ReqCreatureOrGOId1`, `ReqSpellCast1` FROM `quest_template` WHERE `entry` IN (1779, 1783, 1784, 1785);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `id` = 6177;
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `id` = 6177;
   ```
8. Nothing else scripts the unit or the spell, and the corpse delay (NF9):
   ```sql
   SELECT `id`, `command`, `datalong` FROM `spell_scripts` WHERE `id` = 8593;
   SELECT `id`, `command`, `datalong` FROM `generic_scripts` WHERE `datalong` IN (6177, 8593);
   ```
   And each world's `Corpse.Decay.NORMAL` in its `mangosd.conf` (default 300; NF9's window is built on it).
9. The log read (W1, NF6): in each world's last startup log, the module line (`ldr:21` on a C++ world; `ldr:17` or no line on a rows
   world) and any error naming the rows or the cast: `grep -n -E "mod-zone-dun-morogh|npc_narm_faulk|32343|90261|9026901" Server.log
   DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. The Symbol's cast: `castingTimeIndex` 7 and `rangeIndex` 5 are DBC values the DB does not spell out. If the hit comes later than
   h+5 or the client says "Out of range", widen the window or trt walk closer and say so in 9.x.
2. The C++'s 32343 cast at every rescue writes an error line (`CreatureAI.cpp:172`). Does the card's console read (FERR) see it on
   i2 / w2? If yes, the C++ run of do-narm-rescue and do-narm-again goes red for D1 alone: record the line, keep the run, and lean on
   DO2 item 1 (or an allow-line for exactly that text, DECISIONS 2).
3. The refused second Symbol (NF2): which client error shows ("Invalid target" or the like), and does the client refuse before the
   cast, so the item stays? Record the line; the clause asserts only the absent hit and the bag count.
4. NF9's timing: the removal comes `Corpse.Decay.NORMAL` after the rescue (open check 8); if a world has another value, move the
   window and say so.
5. `.respawn` on a corpse Narm: does it give a fresh AI (C++ `spellHit` false)? If a run finds him alive or with a used guard, the
   card is "nelze posoudit"; wait for his corpse (up to 330 s) and rerun.
6. `.modify faction` with only the faction id: check that it leaves his flags as they are (`.npc info` before and after).
7. do-narm-hostile: is One in his 18 yd and sight after the hop? The `.gps` and shot of the first run say so.
8. `UnitIsDead` on him lying alive with the dead flag (NF8): record its value; the clause uses `.npc info` only.
9. The world proof: the class names `.npc aiinfo` prints (with or without the namespace, MSVC's `struct ` prefix): set the expect
   from the first runs, one per world.

## 8. Coverage check (Opus, 2026-11-09)

Independent inventory of the module (1 name, 81 + 22 lines of C++, the README and the conf) against `r150` and the world rows on
fork/1181dev 281bc15c7.

### 8.1 Every row to its card

Read by a card: W2; NF1-NF6; NF8-NF10; NF12; Q1.

No card: M: W1 (log read, 6.9); E: NF11, Q2; U: W3, NF7, NF13.

### 8.2 Module defects (the DO2 list) and rows defects

DO2, a fix on a branch off fork/1181dev 281bc15c7. What the cards cannot see is said per item.

1. **Low.** `dm:56`: `DoCastSpellIfCan(m_creature, 32343)` names a spell in no world (`cen:114`): every rescue fails the cast and
   writes an error line. Fix: drop the line (the rows have no counterpart). Seen by NF6 only as the log line (lab point 2).
2. **Low.** `dm:32`, `dm:29`, `dm:61`: `spellHit` and `lifeTimer` are reset only in `Reset`, which neither the death nor the
   core's JUST_ALIVED calls: a Narm killed after a rescue (a Horde player) and rescued again is silent and lies down early. Fix: a
   `JustDied` override that sets `spellHit = false` and `lifeTimer = 120000`. Seen by do-narm-again (D6).
3. **Doc.** `readme:13-15`: "the core gives the creatures their `ai_name`": that `ai_name` is 'EventAI' only after the rows
   `20261020150500` (`r150:77`; '' in `w0510:6882`); neither the README nor the conf names that update. Not read by a card.
4. **Trivial.** `dm:57-58`: stand and dynamic flags 0 repeat what the core's JUST_ALIVED already did (`Creature.cpp:2202-2232`).
   Harmless; keep for a non-Symbol 8593 hit (none exists).

Rows defects:

- **R1** (medium): D4. On a rows world Narm is a `CreatureEventAI` with the core's sight aggro and melee: a Horde player within 18 yd
  is attacked, also while he lies "dead" alive (NF8); the C++ never aggroes and never swings (`dm:35`, `dm:37-46`). Fix (a rows wip
  package, `wip_updates/creature_ai_scripts.sql`): two steps at the head of 9026103 (he is surely alive there) and of 9026101: SET_DETECTION
  112 (`datalong` 0, `datalong2` 3 = keep call assistance and distance, `datalong3` 1 = sight aggro off; `ScriptCommands.cpp:4081-4100`)
  and SET_MELEE_ATTACK 42 (`datalong` 0; `:2218-2235`). The scripts are shared with Henze 6172, whose C++ has the same shape: the fix
  is right for both (the Elwynn sheet cites it). Seen by do-narm-hostile.
- **R2** (trivial): 9026101 at spawn sets stand 7 on a corpse, a no-op (`ScriptCommands.cpp:1807-1831`), and field 143 = 32 that the
  corpse already has. Harmless; keep it as the C++ `Reset`'s twin.
- **R3** (low, found by the r357 runs, `REVIEW-r357.md`): D8. The rows' phase survives a respawn: a rescued Narm whose 120 s lie-down
  (9026105, phase 0) has not run on his AI clock when his corpse delay removes him (the AI clock stops while nobody is near, the
  decay timer does not) comes back as a corpse in phase 1, and the next player's rescue gets no thanks (9026103 is phase 0 only). The
  C++ resets its guard at every respawn. Fix (a rows wip package): a SET_PHASE 44 step, `datalong` 0, in the spawn script 9026101 (its
  SPAWNED event has no phase mask and runs in `JustRespawned`, `CreatureEventAI.cpp:531-546`, also for a dead-by-default respawn,
  `Creature.cpp:791-808`). Shared with Henze 6172, whose C++ resets the same way: right for both. Seen by do-narm-hostile's (and
  do-narm-again's) Rescue premise on a rows world that ran another rescue card before without watching his lie-down.

Data note, no defect: 1783 has no objective; the Symbol's use is the player's only proof, and the turn-in needs Narm risen (quest giver
only while alive).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | NF3 / NF4 / NF8 read his state (`UnitIsDead`, `.npc info` dynamic flags), not the Symbol's start; the hit premise keeps a miss from reading as red; NF5 / NF12 fall without the line; NF2 falls if a living Narm takes the Symbol; NF10 falls on the first swing or sight pull |
| 2. GM-set vs played | played: the Symbol from the bag (three times), the wait for the lie-down and the corpse; GM-set: `.additem`, the reads, `.die` (again: a Horde player's kill), `.modify faction` (hostile: a Horde passer-by) |
| 3. places a player cannot reach | none (his spawn is on the ground of Dun Morogh) |
| 4. which world | in game: `.npc aiinfo` class (W2) in every Setup |
| 5. shortcut kills | one gated `.die` in do-narm-again, after the first rescue's reads; it is the subject (D6), not a shortcut |
| 6. anchored windows | `h`, `l`, `h2`, `c`, `k`, `x`, each set by the act and inside its step |
| 7. scaled | none (the 120 s and the decay are waited out; do-narm-rescue is 345 s) |
| 8. what the card does not see | the E and U rows (section 3); DO2 items 1 (log only), 3, 4; R2 |
| 9. console errors | FERR from Setup; the C++'s 32343 line is lab point 2 |
| 10. staleness | `depends` = `modules/mod-zone-dun-morogh/`, `rows:20261020150500`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, the Symbol, `.god on`, the corpse premise |

## DECISIONS candidates

1. D6 (the guard after a death): default, the C++ is wrong (a quest NPC must thank every rescuer), do-narm-again expects the thanks and
   is red on C++ until DO2 item 2; alternative, accept the C++ as the reference and change the rows to keep phase 1 through a death.
2. D1's error line on the C++ world: default, fix the module (DO2 item 1) before the first C++ run; alternative, an allow-line in the
   two cards for exactly that text until the fix.
3. D4 (R1): default, the rows wip package with the two steps; alternative, accept the rows' aggro as harmless (Horde players rarely
   reach Dun Morogh) and drop do-narm-hostile.

## Counts

18 mechanic rows: M 13, E 2, U 3. 12 of the 13 M are read by a card (W2 as the world proof in all three); W1 has none (a log read).

| Class | Rows |
|---|---|
| M (13) | W1, W2, NF1, NF2, NF3, NF4, NF5, NF6, NF8, NF9, NF10, NF12, Q1 |
| E (2) | NF11, Q2 |
| U (3) | W3, NF7, NF13 |

D: 8:

| Class | Count | D |
|---|---|---|
| open | 1 | D4 |
| rows wrong | 1 | D8 |
| module wrong | 2 | D1, D6 |
| accepted | 1 | D5 |
| equal on both | 3 | D2, D3, D7 |

DO2: 4 items: low 2 (items 1, 2), doc 1 (item 3), trivial 1 (item 4). Rows defects: R1 (medium, wip package), R2 (trivial), R3 (low, wip package needed).

Old cards: none.

New cards: 3:

| Folder | Cards |
|---|---|
| `Narm-Faulk` | do-narm-rescue, do-narm-again, do-narm-hostile |
