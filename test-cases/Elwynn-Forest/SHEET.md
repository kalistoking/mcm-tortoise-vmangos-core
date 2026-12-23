# Elwynn Forest (map 0, zone 12): the audit sheet

Opus 5.5, 2026-11-10 (EPIC10.32, board task EL1 step 1; EL2 = the module defect list of 8.2). Same structure as
`test-cases/Dun-Morogh/SHEET.md` (its twin: the same AI shape, the same rows) and `test-cases/Tirisfal-Glades/SHEET.md`. The
owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards; measure the C++ first, then
make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (HF5, Q1 ...)
are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.6.

It covers the whole module `modules/mod-zone-elwynn-forest`: **one** registered name, `npc_henze_faulk` (`el:95-103`), a
`ScriptedAI` for Henze Faulk 6172, the human who lies dead on Heroes' Vigil (the island in Stone Cairn Lake) until a player uses the
Symbol of Life 6866 (spell 8593) on him (`el:40-88`). With it the base data that AI leans on: Henze's template (unlike Narm's, **immune
to players and to creatures**, `unit_flags` 4864) and his one spawn (dead by default), the Symbol item, the spell and its corpse-only
target row, his `script_texts` line and the human Paladin quests 1781 / 1786 / 1787 around him.

The C++ is Narm Faulk's of Dun Morogh line for line (`el:40-88` = `dm:17-64` at 0c037d8b1, before DO2), and the rows are Narm's
rows: Henze's three rules run Narm's three scripts. Everything the Dun Morogh sheet, its cards and its r357 / r364-r368 runs proved
about those rows applies to Henze; this sheet cites it and adds only what is Henze's own: his flags, his spot, his quests, and the
Dun Morogh module fixes (DO2) that his module **does not have yet**.

**Count:** 20 mechanic rows: M 14, E 1, U 5 (13 M read by a new card; W1 is a log read for the lab). **Cards: 3** new (`el-` prefix,
none exist): el-henze-rescue, el-henze-hostile, el-henze-return. No old card touches the module. **Rows: exist and are applied on all
five worlds**: `20261020150500` (the Faulk rows), `20261109220000` (Dun Morogh R1: no sight aggro, no melee) and `20261110000000`
(Dun Morogh R3: phase 0 at every respawn), each already written for both Faulks. **No rows wip is needed.** **D: 8** (open 0,
module wrong 2, accepted 1, equal on both 5). **Module defects (EL2): 5 items** (low 1, trivial 3, doc 1). **Rows defects: 0 new**
(Dun Morogh R1 / R3 closed for Henze by the same updates; R2 trivial, inherited).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-elwynn-forest/` on fork/1181dev **71173b2be**, read by `git show` (this worktree is tc/el-sheet off
  fork tc/cards-new-way a2c333ce2; the module's last change is 0c037d8b1, comment cleanup; 795198132 made it, AM1). 149 lines in all:
  - `el` = `src/elwynn_forest.cpp` (105): header `el:17-22` (`SDComment: Quest support: 1786` `el:20`); ContentData `el:24-26`;
    `SAY_HEAL` -1000187 (`el:38`); `npc_henze_faulkAI : public ScriptedAI` (`el:40-88`); the constructor calls an unqualified
    `Reset()` (`el:45-48`, `el:47`); `Reset` (`el:50-56`: `lifeTimer` 120000 `el:52`, `UNIT_DYNAMIC_FLAGS` = `UNIT_DYNFLAG_DEAD`
    `el:53`, stand state dead `el:54`, `spellHit` false `el:55`); an empty `MoveInLineOfSight` (`el:58`); `UpdateAI` (`el:60-69`:
    while he stands (`el:62`), 120 s, then `EnterEvadeMode()` `el:65`; no `DoMeleeAttackIfReady`); `SpellHit` (`el:71-86`: a unit
    caster `el:73-75`, spell 8593 and not `spellHit` (`el:77`) -> `DoCastSpellIfCan(self, 32343)` `el:79`, stand `el:80`, dynamic
    flags 0 `el:81`, a commented-out `RemoveAllAuras` `el:82`, `DoScriptText(SAY_HEAL, self, caster)` `el:83`, `spellHit` true
    `el:84`); no `JustDied`; `GetAI` (`el:90-93`); `AddSC_elwynn_forest` (`el:95-103`: name `el:100`, `GetAI` `el:101`,
    `RegisterSelf` `el:102`).
  - `ldr` = `src/mod_zone_elwynn_forest_loader.cpp` (22): conf `mod-zone-elwynn-forest.Enable`, default true (`ldr:15`); the lines
    "[mod-zone-elwynn-forest] disabled by mod-zone-elwynn-forest.Enable -- no script registered" (`ldr:17`) or
    "[mod-zone-elwynn-forest] Elwynn Forest's scripts registered from the module" (`ldr:21`), `AddSC` at `ldr:20`.
  - `conf` = `conf/mod-zone-elwynn-forest.conf.dist` (12, `Enable = 1` at `conf:12`); `readme` = `README.md` (17; the switch
    `readme:11-15`).
  - For comparison `dm` = `modules/mod-zone-dun-morogh/src/dun_morogh.cpp` on 71173b2be, i.e. **with** DO2 (fix/do2 113d23715,
    merged in 0b7feae51): no 32343 cast, no stand / flag lines in `SpellHit`, a `JustDied` that clears `spellHit` and `lifeTimer`,
    the README naming the rows update.
- **Rows** (all on fork/1181dev 71173b2be, read by `git show`; all three applied on i1 i2 i3 w1 w2):
  - `r150` = `sql/database_updates/world/20261020150500_world.sql` (77 lines): header `r150:1-16` (the gate: a loaded module's AI
    comes first, no row is read); `broadcast_text` 9026901 'Thank you, dear $C, you just saved my life.', say, Common (`r150:32`);
    Henze's rules: 9026102 SPAWNED (type 11, mask 0, flags 1) -> script 9026101 (`r150:40`), 9026104 SPELLHIT 8593 (type 8,
    inverse phase mask 2 = phase 0 only) -> script 9026103 (`r150:42`), 9026106 TIMER_OOC 120000 (type 1, inverse phase mask 1 =
    phase 1 only) -> script 9026105 (`r150:44`); Narm's twins 9026101 / 9026103 / 9026105 (`r150:39`, `:41`, `:43`); scripts 9026101
    (stand 7, field 143 = 32, `r150:52-53`), 9026103 (stand 0, field 143 = 0, TALK 9026901, SET_PHASE 1, `r150:54-57`), 9026105
    (SET_PHASE 0, stand 7, field 143 = 32, `r150:58-60`); `ai_name` 'EventAI' where empty for 2530, 6172, 6177 (`r150:77`).
  - `r220` = `.../20261109220000_world.sql` (Dun Morogh R1, package `Claude outputs/d6-wip/do-rows/` in trt, Opus GO): event
    9026108 (6172, LEAVE_COMBAT 30, flags 0 -> script 9026107, `r220:16-18`; Narm's 9026107 at `r220:12-14`); steps 9026101 p2
    SET_DETECTION 112 0/3/1 and p3 SET_MELEE_ATTACK 42 0 (`r220:31`, `:35`), 9026103 p4 / p5 the same (`r220:39`, `:43`), 9026107 p0
    SET_MELEE_ATTACK 0 (`r220:47`). Its README "Henze 6172: shared scripts kept" gives the `dm` / `el` line table this sheet confirms.
  - `r100` = `.../20261110000000_world.sql` (Dun Morogh R3, package `d6-wip/do-rows2/`, Opus GO, condition C1 closed): step 9026101
    p4 SET_PHASE 44 `datalong` 0 (`r100:12-14`). Henze's spawn rule 9026102 runs script 9026101, so he has it with no copy.
  - Applied: the port notes (r220) and the port notes (r100: post-check (5,
    698cc7db...) on all five, no boot error naming 9026101).
- **World** (`sql/` on fork/1181dev):
  - `w0510` = `database_updates/world/20260510092659_world.sql:6877`: template 6172: level 10, 205 hp, faction 123, `npc_flags` 2
    (quest giver), **`unit_flags` 4864** = 0x1000 PVP | 0x200 `IMMUNE_TO_NPC` | 0x100 `IMMUNE_TO_PLAYER` (`UnitDefines.h:412-414`),
    detection 18 yd, `ai_name` '', `equipment_id` 6172, `flags_extra` 524288, `script_name` 'npc_henze_faulk'. (Narm 6177, `:6882`:
    `unit_flags` 4096, PVP only.) The base row `base/tw_world_creature_template.sql:118` has 186 hp; `w0510` supersedes it.
  - `cre` = `base/tw_world_creature.sql:59`: **guid 81163, map 0, -9129.59 -984.313 76.1811, o 2.05949, respawn 270 s,
    `spawn_flags` 128 (dead by default)**; no `creature_addon` row for 81163; no base `creature_ai_events` row for 6172. Neighbours
    (same file): seven Defias Rogue Wizards 474 (level 9, faction 17) at 33-55 yd (guids 81160, 81162, 81164, 81166-81169).
  - `fac` = `base/tw_world_faction_template.sql:51`: 123 = faction 72, flags 33, our 2, friendly 2, `hostile_mask` 4 (hostile to the
    Horde only), the shape of Narm's 122.
  - `txt` = `base/tw_world_script_texts.sql:52`: -1000187, the same English line, type 0 (say), language 7 (Common), comment 'faulk
    SAY_HEAL' (shared by both Faulks).
  - `spl` = `base/tw_world_spell_template.sql:7160`: 8593 Symbol of Life (DUMMY, `castingTimeIndex` 7 = 10 s, `rangeIndex` 5,
    `interruptFlags` 15). Spell 32343 is in no file under `sql/` and in no world (the port notes).
  - `sst` = `base/tw_world_spell_script_target.sql:42`: 8593, type 2 (a dead creature) -> 6172, 6177.
  - `w0505` = `database_updates/world/20260505222630_world.sql:6234`: item 6866 Symbol of Life (`spellid_1` 8593, on use,
    `spellcharges_1` -1, `required_level` 12, any class, `max_count` 1).
  - `w0507` = `database_updates/world/20260507165648_world.sql`: 1781 "The Tome of Divinity" (`w0507:2424`: Paladin, races 589,
    prev 1780, next 1786, **SrcItem 6866**), 1786 (`:2429`: prev 1781, next 1787, no SrcItem, no objective: "Henze and I had made it
    to Heroes' Vigil ..."), 1787 (`:2430`), 1789 "The Symbol of Life" (`:2432`, the replacement Symbol). `w0507b` =
    `20260507184157_world.sql`: Henze ends 1786 (`w0507b:1925`) and gives 1787 (`w0507b:8125`); Gazin Tenorm 6173 ends 1781 and 1787
    (`:1926`, `:1927`) and gives 1786 (`:8126`); Duthorian Rall 6171 gives 1781 (`:8121`). The base relation files agree
    (`base/tw_world_creature_involvedrelation.sql:39`, `..._questrelation.sql:39`).
- **Core** on fork/1181dev 71173b2be (read by `git show`): `CreatureAISelector.cpp:45-47` (a script's `GetAI` first) and `:52-73`
  (then `ai_name`); `SpellEffects.cpp:724-729` (8593's DUMMY: `SetDeathState(JUST_ALIVED)`); `Spell.cpp:691-735`, `:785-797`
  (type 2 needs a corpse); `Creature.cpp:2144-2162` (an alive dead-by-default unit gets the corpse decay `m_corpseDelay`, `:1361`
  `Corpse.Decay.NORMAL`), `:2202-2232` (JUST_ALIVED: full health, dynamic flags 0, addon, `npc_flags` from the template; **`unit_flags`
  untouched**), `:998-1015` (ALIVE dead-by-default: removed when `m_corpseDecayTimer <= update_diff`, real time), `:881-945` (DEAD:
  respawn), `:1105` (`AI()->UpdateAI(diff)`: "AI not react good at real update delays (while freeze in non-active part of map)"),
  **`:2533-2551` (`CanInitiateAttack`: false while `IsPassiveToHostile()` = `IMMUNE_TO_NPC`, `:2541`; `Unit.h:1379`)**;
  **`Unit.cpp:6825-6862` (`IsTargetable`: a unit with `IMMUNE_TO_PLAYER` is no attack target for a player, `:6851`, with
  `IMMUNE_TO_NPC` none for a creature, `:6854`), used by `Object.cpp:6076-6088` (`IsValidAttackTarget`)**; `Unit.cpp:421-439`
  (`CanAutoAttackTarget`) and `CombatHandler.cpp:30-64` (`HandleAttackSwingOpcode`: refuses friendly, unselectable, dead; **no
  immune-flag check** on the server's melee path, lab point 6); `ScriptedAI.cpp:88-105` (`EnterEvadeMode` -> `Reset`), `:108-110`
  (`JustRespawned` -> `Reset`); `CreatureAI.cpp:172` (a cast of an unknown spell -> an `outErrorDb` line), `:438-445` (melee on
  again at a combat stop); `CreatureEventAI.cpp:1087-1107` (`JustRespawned`: `Reset`, then the SPAWNED rules), `:1110` (`Reset`
  keeps `m_Phase`), `:1209-1228` (JustDied: phase 0), `:1382-1440` (`MoveInLineOfSight`: `HasNoSightAggro` `:1417`, then
  `CanInitiateAttack` `:1427`); `Commands.cpp:2862` (`.die`), `:3409-3447` (`.npc info`: "Unit Flags: %u. / Dynamic Flags: %u. /
  Faction Template: %u."), `:7263-7320` (`.modify faction`: flags default to the current ones), `:10715-10735` (`.npc aiinfo`:
  AIName, the AI class by `typeid`, ScriptName, and "melee attack on / off"); `mangosd.conf.dist.in:154` (`GridUnload = 0`), `:162`
  (`GridCleanUpDelay` 300000).
- **Dun Morogh precedents** (fork tc/cards-new-way = this worktree): `dsh` = `test-cases/Dun-Morogh/SHEET.md`; `drc` =
  `test-cases/Dun-Morogh/REVIEW-cards.md` (F1-F8: the dead read, the 10 s cast, the corpse return as an `hp-` diff, NF6 on the
  console, ...); `dr357` = `test-cases/Dun-Morogh/REVIEW-r357.md` (the phase-1 corpse, R3; the swing read needs a fight);
  `do_cards.py` (the generator); the lab’s the port notes: do-narm-hostile rows w1 PASSED
  after r100, "DO is green on both modes now".

World convention: ONE card per subject, the same file run on a C++ world (i2 / w2: the module loaded) and on a rows
world (i3 / w1: the module not loaded; w1 logs "ERROR:Script not found: npc_henze_faulk.",
the port notes). The rows are in the database of all five worlds
(`230-do-sheet-section6.txt:5-8`: `ai_name` EventAI on the C++ worlds too), so their presence is not the mode read. The world picks
the mode; the card neither cleans nor switches it. The C++ is the reference unless proven wrong (A16). A premise failure is "nelze
posoudit", not red. Every card lists both of its runs.

**World proof: in game, yes.** `.npc aiinfo` on Henze prints the class `npc_henze_faulkAI` (in namespace `mod_zone_elwynn_forest`)
on a C++ world and `CreatureEventAI` on a rows world, with AIName `EventAI` and ScriptName `npc_henze_faulk` on both
(`CreatureAISelector.cpp:45-47`, `:52-73`; `Commands.cpp:10715-10735`). Every card records it in its Setup and asserts the class its
run's world needs (W2). Its "melee attack" line differs by design (C++ on: the flag is never used, `el:60-69` has no swing; rows off:
`r220`): not asserted.

Classes: **M** measurable (wire / chat / combat log / console / Lua / GM read), **E** eyes or a chance, **U** unobservable (the
reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

Marks: `s` the Setup hop, `h` the Symbol's hit (the rescue), `l` the lie-down read, `h2` / `h3` a later Symbol hit, `c` the
corpse's return, `x` the faction change, `a` the attack, `w` One leaves, `r` One is back.

## 1. Inventory

### 1.1 Units, items, quests (map 0)

| Entry | Name | Facts | Spawn | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 6172 | Henze Faulk | level 10, 205 hp, faction 123 (hostile to the Horde only), quest giver, **immune to players and creatures** (`unit_flags` 4864), detection 18 yd (`w0510:6877`, `fac:51`) | 81163, -9129.59 -984.313 76.1811 o 2.05949, 270 s, **dead by default** (`cre:59`) | `npc_henze_faulkAI` | `CreatureEventAI` (`r150:77`) |
| 6866 (item) | Symbol of Life | use: 8593, one charge, used up; level 12; any class; one at a time (`w0505:6234`) | from 1781 (SrcItem), 1789 | | |
| 8593 (spell) | Symbol of Life | DUMMY, 10 s cast; target only a dead 6172 / 6177 (`spl:7160`, `sst:42`) | | | |
| 1786 (quest) | The Tome of Divinity | Paladin; from Gazin Tenorm 6173, ends at Henze, no objective (`w0507:2429`, `w0507b:1925`, `:8126`); Henze gives 1787 (`w0507b:8125`) | | | |

Narm Faulk 6177 (Dun Morogh) has the same C++ in `mod-zone-dun-morogh` and shares every row script; he belongs to `dsh`. No
gameobject, areatrigger, event, gossip or other creature of the zone is named by the module.

### 1.2 The way in

`.go creature 81163` (the guid's live spot, `reference_card_click_and_leash`). The spot is on the island, z 76.2; a player swims
there. One is Alliance (the thanks are in Common, `txt:52`, `r150:32`). No `game_tele` row is needed. Trash: seven Defias Rogue
Wizards (level 9) at 33-55 yd (`cre:59`); a level 60's aggro radius against them is the 5 yd floor (`drc` F8), so the hop pulls
nothing, and they cannot attack Henze (his `IMMUNE_TO_NPC`, `Unit.cpp:6854`). Turtle's Ralthas 62635 (card `y6-ralthas`, guid
2590698) stands 114 yd south: not a module unit, but a run there keeps Henze's grid awake (lab point 8).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); w1 logs "Script not found: npc_henze_faulk" | the world log at start: a log read for the lab (6.8) | M | n/a | none (the run starts after the world's start) |
| W2 | the AI of the module's unit | class `npc_henze_faulkAI` (`el:90-93`, `CreatureAISelector.cpp:45-47`) | class `CreatureEventAI` (`ai_name` from `r150:77`, `:52-73`) | `.npc aiinfo` on Henze, reply waited for: `npc_henze_faulkAI` on i2 / w2, `CreatureEventAI` on i3 / w1 (a wrong class is "nelze posoudit") | M | differs by design (the proof) | all three (Setup) |
| W3 | the module unloaded while running | the AI already made stays until he is made again | the rows act from his next creation | none: `module unload` is a console command | U | D7 | none |

### 1.4 Henze Faulk (6172) and the Symbol (8593), "HF"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HF1 | one Henze at the live spot, a corpse at spawn | base (`cre:59`, `spawn_flags` 128); `Reset` also sets dynamic flags dead and stand dead (`el:53-54`) | base; 9026102 -> script 9026101 at spawn does the same (`r150:40`, `:52-53`) | Setup premise: Lua dead read = true and `.npc info` "Dynamic Flags: 32." (a living Henze: wait for his corpse, `drc` F5) | M | = | all three |
| HF2 | the Symbol takes only a corpse | `sst:42` type 2 (`Spell.cpp:691-735`, `:785-797`) | the same | after the lie-down (HF8, alive with the dead flag): a second use at h2: forbid `spell 8593 by player hit on 6172` and the thanks h2..h2x, bag count 6866 = 1 after it | M | = | el-henze-rescue |
| HF3 | the Symbol brings him back to life | `SpellEffects.cpp:724-729` -> JUST_ALIVED (`Creature.cpp:2202-2232`) | the same (core) | wire `spell 8593 by player hit on 6172` after the 10 s cast (premise); Lua dead read = false at hx | M | = | all three |
| HF4 | he stands up, the dead flag goes | `el:80-81` (after the core already did it) | 9026103 stand 0, field 143 = 0 (`r150:54-55`) | `.npc info` "Dynamic Flags: 0." at hx; an eyes shot of him standing | M | D3 | el-henze-rescue |
| HF5 | the thanks, said to the caster | `DoScriptText(-1000187, self, caster)` (`el:83`, `txt:52`) | 9026103 TALK 9026901 (`r150:56`, `:32`) | chat "Henze Faulk says: Thank you, dear Warrior, you just saved my life." h..hx `mn 1` | M | D2 | el-henze-rescue, el-henze-return (and a premise in el-henze-hostile) |
| HF6 | the C++ casts 32343 on himself | `DoCastSpellIfCan(self, 32343)` (`el:79`): no such spell, an error line at every rescue (`CreatureAI.cpp:172`) | none | console forbid `attempt to cast spell 32343` h..hx (`drc` F4: not on the wire, the spell does not exist) | M | D1 | el-henze-rescue |
| HF7 | thanks only once per life (the guard) | `spellHit` (`el:77`, `:84`), cleared by `Reset` (`el:55`) | phase gate: 9026104 only in phase 0, 9026103 sets phase 1 (`r150:42`, `:57`) | none: a second Symbol needs a corpse, and he is none between the rescue and his removal (HF2) | U | = | none |
| HF8 | 120 s on his feet, then he lies down alive | `el:60-69` -> `EnterEvadeMode` -> `Reset` (`ScriptedAI.cpp:88-105`; `el:53-54`) | 9026106 TIMER_OOC 120 s in phase 1 -> script 9026105: phase 0, stand 7, field 143 = 32 (`r150:44`, `:58-60`) | `.npc info` "Dynamic Flags: 0." at h+108, "Dynamic Flags: 32." at h+123 (`drc` F2: the clock starts at the hit); eyes shot of him lying | M | D3 | el-henze-rescue |
| HF9 | about 300 s after the rescue he is removed and comes back as a corpse | core (`Creature.cpp:2144-2162`, `:998-1015`, `Corpse.Decay.NORMAL` 300 s on all five, `drc` "Lab facts") | the same (core) | clock to h+270, then by h+335 wire `hp- 6172 0/` or `seen 6172 hp 0/` (`drc` F3: the client sees a health diff, not gone / seen); Lua dead read = true and "Dynamic Flags: 32." on the new Henze | M | = | el-henze-rescue |
| HF10 | he never aggroes by sight and never swings | empty `MoveInLineOfSight` (`el:58`); `UpdateAI` has no melee (`el:60-69`) | `r220`: SET_DETECTION sight off and SET_MELEE_ATTACK off in 9026101 / 9026103, 9026108 -> 9026107 at every combat stop; and on both worlds his `IMMUNE_TO_NPC` alone keeps him from starting a fight (`CreatureEventAI.cpp:1427`, `Creature.cpp:2541`) | made hostile at x (`.modify faction 14`, his flags kept, `Commands.cpp:7263-7320`): forbid `attack start by 6172 on ` x..x10 (sight); One attacks him at a (premise: the card's `el swing=nil` / `=false`, One's `AttackTarget()` asked), and he never swings back: forbid `attack start by 6172 on ` / `melee by 6172 on ` on the wire and "Henze Faulk hits / misses / crits you", "Henze Faulk attacks." in chat a..a10 (swing; the combat log stays silent there, so no clause reads it; lab point 6) | M | D4 | el-henze-hostile |
| HF11 | a fight ended by an evade | `EnterEvadeMode` -> `Reset` at once | phase 1 kept; lies down at 120 s | none: no fight can start (HF14: no player or creature can attack him, he attacks no one) | U | D5 | none |
| HF12 | killed after the rescue, then rescued again | no `JustDied` (`dm` has one since DO2): `spellHit` and `lifeTimer` survive the death: **no** thanks, an early lie-down | JustDied sets phase 0 (`CreatureEventAI.cpp:1209-1228`): the thanks again | none: no player and no creature can kill him (HF14; `Unit.cpp:6851`, `:6854`, AoE included, `GridNotifiersImpl.h:144`); only a GM `.die` does, which is no player's act (`feedback_card_plays_like_player`) | U | D6 | none |
| HF13 | on a C++ world the rows stand down | the module's AI | no `CreatureEventAI` is made, no row is read (`CreatureAISelector.cpp:45-47`) | none beyond W2 | U | = (D7) | none |
| HF14 | immune to players and creatures | template `unit_flags` 4864 (`w0510:6877`; all five worlds, `230-do-sheet-section6.txt:7`), untouched by the rescue (`Creature.cpp:2202-2232`) and by `.modify faction` with one argument | the same (no row writes field 46) | `.npc info` "Unit Flags: 37632." (4864 with the swim bit) after the rescue and after the faction change (premise and check); the Defias at 33 yd never attack him; Attacked, the player-visible check: One attacks the hostile Henze for 10 s (premise `el swing=`) and his health does not move (forbid `hp- 6172 ` / `hp+ 6172 ` on the wire a..a10, against the raised "(max): 100000."), One's swing never lands nor starts (forbid `melee by player on 6172 ` / `attack start by player on 6172 ` on the wire, "You hit / crit Henze Faulk" in chat) | M | = | el-henze-hostile |
| HF15 | rescued, left alone, removed by his corpse delay at the next visit, rescued again: the thanks again | `ScriptedAI::JustRespawned` -> `Reset` (`ScriptedAI.cpp:108-110`): `spellHit` false at every respawn | `r100`: 9026101 p4 SET_PHASE 0 at every respawn (`CreatureEventAI.cpp:1087-1107`); without it the phase-1 corpse stays silent (`dr357` 1) | rescue at h, One leaves at w (before 120 s of AI time), comes back at r > h+300: premise wire `seen 6172 hp 205/` then `hp- 6172 0/` (he was removed on One's return, the path of D8); dead read true; rescue h3: thanks h3..h3x `mn 1` | M | D8 | el-henze-return |

### 1.5 The Symbol item and the quests, "Q"

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| Q1 | the Symbol is used from the bag and used up (charges -1) | `w0505:6234` | Lua bag count of 6866 = 0 at hx | M | = | el-henze-rescue |
| Q2 | the human Paladin chain: Duthorian Rall 6171 gives 1781 (SrcItem 6866), Gazin Tenorm 6173 ends it and gives 1786, which ends at the risen Henze (no objective); he gives 1787; 1789 hands out a new Symbol | `w0507:2424`, `:2429-2432`, `w0507b:1925-1927`, `:8121`, `:8125-8126` | none: base data, not the module; One is a Warrior; the Setup gives the Symbol by FALLBACK `.additem 6866` | E | = | none |

### 1.6 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the self-cast 32343 at the rescue | `el:79`: an unknown spell, an error line per rescue (`CreatureAI.cpp:172`) | nothing | **module wrong** (EL2 item 1; DO2 item 1 fixed Narm's, not Henze's) | HF6 |
| D2 | where the thanks come from | `script_texts` -1000187 (`txt:52`) | `broadcast_text` 9026901 (`r150:32`) | **equal on both**: same text, say, Common, to the caster | HF5 |
| D3 | who stands him up and clears the flag; the 120 s | `el:80-81` after the core's JUST_ALIVED; `Reset` at 120 s of AI time (`el:60-69`) | 9026103 (`r150:54-55`); 9026105 at 120 s (`r150:58-60`) | **equal on both** (`dsh` D3; both clocks are AI time) | HF4, HF8 |
| D4 | aggro by sight and melee | none (`el:58`, `el:60-69`) | off by `r220`; and `CanInitiateAttack` is false for him on either world (`IMMUNE_TO_NPC`) | **equal on both** (for Narm it was open until `r220`; for Henze his flags already made it so) | HF10 |
| D5 | an evade out of a fight | `Reset` at once | phase 1 kept, lies down at 120 s | **accepted**: unreachable, no fight can start (HF14) | HF11 |
| D6 | the guard after a death | no `JustDied`: `spellHit` / `lifeTimer` survive it, the next rescue is silent | phase 0 at JustDied: the thanks again | **module wrong** (EL2 item 2), reachable only by a GM kill (HF14): trivial, fixed for one shape with Narm (`dm` JustDied) | none (HF12, U) |
| D7 | the rows on a C++ world; the module unloaded at run time | the module's AI | not made (gate, `r150:9-11`); after an unload the rows act from his next creation | **equal on both** by design | W3, HF13 |
| D8 | the guard after a corpse-delay removal | `JustRespawned` -> `Reset`: thanks again | `r150` alone: phase 1 survives the respawn, the next rescue is silent (`dsh` D8, `dr357` 1); `r100` adds SET_PHASE 0 at spawn | **equal on both** since `r100` (applied on all five, `230-do-ti-rows2-done.md`); never read on Henze yet, nor on Narm by this exact path | HF15 |

### 1.7 Under the loaded module (what the rows add on a C++ world)

| Rows write | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` 'EventAI' for 6172 (`r150:77`) | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:45-47`); `.npc aiinfo` prints the name only |
| `creature_ai_events` 9026102 / 9026104 / 9026106 (`r150:40-44`), 9026108 (`r220:16`) | no | no `CreatureEventAI` is made |
| `creature_ai_scripts` 9026101 / 9026103 / 9026105 / 9026107 (`r150:52-60`, `r220:31-47`, `r100:12`) | no | read only by those events; shared with Narm 6177 |
| `broadcast_text` 9026901 (`r150:32`) | no | read only by 9026103 |

Verdict: nothing doubles; Henze thanks once on either world.

### 1.8 What the Dun Morogh runs already proved for these rows

The rows Henze runs are the rows Narm runs, so the Dun Morogh greens carry over **for the rows themselves** (not for Henze's spot,
flags or module): do-narm-rescue and do-narm-again green on both modes (r357), do-narm-hostile green on C++ (r362) and on rows (r368,
after `r100`; the port notes). What none of them read: Henze's own spawn, flags and text speaker; the
Elwynn C++ (which still has the four DO2 defects, 8.2); and D8 by its own path (a Faulk removed on a player's return before his
120 s ran, then rescued). el-henze-return is that card.

## 2. Existing cards (read)

None touches the module. Searched `test-cases/` (this worktree) and trt `Claude outputs/karty/` (with `karty/test/`) for 6172,
81163, 8593, 6866, 6171, 6173, Henze, `npc_henze_faulk`, Faulk and Elwynn:
- `test-cases/Dun-Morogh/*` (do_cards.py, the three Narm cards, the reviews): Narm only; do_cards.py's header leaves Henze to this
  sheet.
- `_general/_recording/y6-ralthas` (= `karty/test/y6-ralthas.toml`): Turtle's Ralthas 62635 in Elwynn, 114 yd from Henze; a
  recording card, no module unit. Kept as is (lab point 8: do not run it beside el-henze-return).
- `_general/_client/b212` (= `karty/test/b212.toml`): One walks from Stormwind's gate through Elwynn to Goldshire (ADT borders); no
  module unit. Kept as is.
- The other hits are ids of other things: 6172 / 6171 / 6173 in `Blackfathom-Deeps` (broadcast texts), 6866 in `The-Black-Morass`
  (a spell), "Elwynn" in `Stormwind-Vaults` (a graveyard in a comment) and in `sv-arctiras` (none of the module).

Nothing to rewrite or retire.

## 3. Gap classes (every E and U line)

- **E** (1): Q2 (the Paladin chain is not played; the Symbol is a FALLBACK `.additem`).
- **U** (5): W3 (`module unload` is a console command), HF7 (no second rescue is possible while he is alive), HF11 and HF12 (no
  player and no creature can fight or kill him: `unit_flags` 4864; D5 accepted, D6 a module fix without a card), HF13 (the rows'
  absence on i2 has no event; W2 is the proof).
- **M without a card** (1): W1, a log read for the lab (6.8).

## 4. Party

One alone (`party = ["One"]`, `group = false`), a level 60 Alliance Warrior (the Symbol has no class limit, `w0505:6234`; the thanks
read "dear Warrior"). `.god on` in the Setup. GM only for the setup and the reads (`.gm on/off`, `.god on`, `.go creature 81163`,
`.additem 6866`, `.npc aiinfo`, `.npc info`, `.modify faction`, `.modify hp`, and in el-henze-return the FALLBACK hop away and back
for a player who walks off). No bots. No `.die` anywhere (HF12).

## 5. Card plan (3 cards)

| Card | Folder | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| el-henze-rescue | `Henze-Faulk` | i2 / w2 | i3 / w1 | Setup; Rescue; Standing; Lie-down; Refused; Corpse | W2, HF1-HF6, HF8, HF9, Q1 | 385 s |
| el-henze-hostile | `Henze-Faulk` | i2 / w2 | i3 / w1 | Setup; Rescue; Hostile; Attacked (the player-visible immunity check); Restore | W2, HF1, HF3, HF5 (premise), HF10, HF14 | 80 s (+ his 300 s tail) |
| el-henze-return | `Henze-Faulk` | i2 / w2 | i3 / w1 | Setup; Rescue; Away; Back; Again | W2, HF1, HF3, HF5, HF15 | 400 s (+ his 300 s tail) |

How each card tells the modes apart: W2 in every Setup, `.npc aiinfo` with Henze selected, the class `npc_henze_faulkAI` (C++) or
`CreatureEventAI` (rows) asserted as a premise and recorded against the run's world (`drc` N1). Nothing else in the card switches on
the mode; the expected results differ only where a D says so.

Expected:
- el-henze-rescue: **red on the C++ world for HF6** (the console line of `el:79`) until EL2 item 1 is installed, otherwise green;
  green on rows.
- el-henze-hostile: green on both (HF10 by the C++'s empty hooks and by `r220`; HF14 by the template). Attacked reads that One's
  attack does not land on the immune Henze (lab point 6, answered by the first runs on 2026-11-10; DECISIONS 3).
- el-henze-return: green on both (C++ by `ScriptedAI.cpp:108-110`, rows by `r100`); a rows world without `r100` is red at Again.

**Split across worlds:** yes, each card is one file run on the C++ world and on the rows world; map 0 is per world, so the two runs
share nothing. **Within one world** all three use the one guid 81163: each starts on his corpse (Setup premise), and each but
rescue leaves him alive. Order per world: el-henze-rescue (ends on his corpse, about 7 min) -> el-henze-return (starts at once on
that corpse) -> wait 300 s after return's last hit -> el-henze-hostile. Since `r100` a rows world needs no "watch his lie-down"
rule (that was Dun Morogh's R3 workaround, `dr357` "Run notes"). The Narm cards can run on the same world at the same time (another
grid, 3000 yd away), but not y6-ralthas while el-henze-return is Away (lab point 8). No cut into sub-cards: each card is one unit
at one place.

### 5.1 Card spec

Build them with a generator `test-cases/Elwynn-Forest/el_cards.py` that copies `do_cards.py`'s helpers as they stand after
`drc` F1-F8 and r357 (`dead_read` with the name, `use_and_hit` waiting on the hit's own wire line and closing 3 s after it, the
`trtH` clock set at the hit, the two clock `until`s and the `hp-` / `seen hp 0/` read for the corpse, the console forbid for
32343, the `trtswing` / settle pattern and `.combatstop One`), with Henze's numbers: entry 6172, guid 81163, name "Henze Faulk", 205 hp,
the class `npc_henze_faulkAI`. Each card's `[card]`: `dungeon = "Elwynn Forest"`, `family = "el"`, `suites = ["Elwynn-Forest"]`,
`covers = ["modules/mod-zone-elwynn-forest/"]`, `depends` = the module, `rows:20261020150500`, `rows:20261109220000`,
`rows:20261110000000`, `trt:crates/trt/`; a header comment naming the C++ run (i2 / w2), the rows run (i3 / w1) and the world proof
(W2); `trash = "keep"` (the Defias at 33 yd are out of reach and cannot touch Henze). Quotes cite the row ids. English text. No task
ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, `.go creature 81163`, wait 8 s; pick him with `until
  TargetByName('Henze Faulk', true)`; `.npc aiinfo` (W2, reply waited for, the class asserted); the corpse premise (HF1: dead read =
  true and `.npc info` "Dynamic Flags: 32."; a living Henze is "nelze posoudit": wait 300 s after the last hit); `.additem 6866`
  (FALLBACK, Q2); `.gm off`. `forbid_err` from Setup.
- **Played where a player can**: the Symbol is used from the bag with Henze selected (`UseContainerItem` over the bags for
  `item:6866:`); every read of him is with him selected (a fresh `TargetByName` before each GM read). Card Lua cannot move One.
- **Every window hangs on a mark set by the act and ends inside its step**; every use's window is its hit's line plus 3 s.
- **The rescue premise**: wire `spell 8593 by player hit on 6172` within 15 s of the use; a missing hit is "nelze posoudit".

Per card:
- **el-henze-rescue** (the shape of do-narm-rescue). Setup. Rescue: use (`h` at the hit); thanks "Henze Faulk says: Thank you, dear
  Warrior, you just saved my life." h..hx `mn 1` (HF5); console forbid `attempt to cast spell 32343` h..hx (HF6; quote: red on C++
  until EL2 item 1, D1). Standing: dead read = false (HF3), `.npc info` "Dynamic Flags: 0." (HF4), bag count 6866 = 0 (Q1), eyes
  shot. Lie-down: clock to h+108, "Dynamic Flags: 0."; clock to h+123, mark l, "Dynamic Flags: 32." (HF8); eyes shot. Refused:
  `.additem 6866`, use at h2; forbid the hit and "Henze Faulk says" h2..h2+13, then a `.gps` barrier, bag count 6866 = 1 (HF2).
  Corpse: clocks to h+270 and h+335, expect `hp- 6172 0/` with `any seen 6172 hp 0/` in between, mark c; dead read = true and
  "Dynamic Flags: 32." (HF9). Clean the bag: `.additem 6866 -1`.
- **el-henze-hostile** (the shape of do-narm-hostile after r357). Setup. Rescue: use; the hit premise; the thanks (premise). Hostile:
  `.gm on`, `.modify faction 14` with him selected (one argument: flags kept), `.npc info` "Faction Template: 14." (premise) and
  "Unit Flags: 4864." (HF14: the immunity survived the rescue and the faction change), `.gm off`, mark x; One stands on the hop's
  spot inside his 5 yd floor and does not attack; forbid `attack start by 6172 on ` x..x10 (HF10, sight). Attacked: `.gm on`,
  `.modify hp 100000` with him selected, "(max): 100000." (premise), `.gm off`; One holds melee (`melee = true`) and swings
  (`AttackTarget()`, guarded by `PLAYER_ENTER_COMBAT`), mark a, 10 s, `.gps` barrier, mark a10; premise the card's `el swing=nil`
  (or `=false`) fhe..a10 (One tried) and him alive at a10; forbid `hp- 6172 ` / `hp+ 6172 `, `melee by player on 6172 ` / `attack
  start by player on 6172 ` on the wire and "You hit / crit Henze Faulk" in chat a..a10 (HF14, the player-visible immunity); forbid
  `attack start by 6172 on ` / `melee by 6172 on ` on the wire and "Henze Faulk hits you" / "misses you" / "crits you" / "Henze Faulk
  attacks." in chat a..a10 (HF10, swing). No clause reads the combat log: it has no line in that window, and a silent combat log
  judges nothing. Restore: `.gm on`, `.modify faction 123`, `.modify hp 205`, "Faction Template:
  123." and "(max): 205.", `.combatstop One`.
- **el-henze-return** (new; the D8 path of `dr357` 1, the test the do-rows2 README step 3 asks for). Setup. Rescue: use (h); the hit
  premise; thanks h..hx `mn 1` (HF5, premise: the first rescue is normal); dead read = false. Away: at once (before h+20, far below
  his 120 s of AI time), mark w, `.go xyz` to Stormwind's Trade District on map 0 (FALLBACK for a player who walks off; about 1500 yd,
  three grids away, so Henze's grid stops updating: `Creature.cpp:1105`); clock to h+320 (his 300 s corpse delay runs in real time,
  `:998-1015`; `GridUnload = 0` keeps him in memory). Back: mark r, `.go creature 81163`; premise wire `seen 6172 hp 205/` r..r+8
  **then** `hp- 6172 0/` r..r+10 (he was still the living, standing Henze of h, phase 1 on rows, and the first update after One's
  return removed him: the D8 path; a first sighting at `hp 0/` means his AI clock ran while One was away, and the card cannot judge
  HF15); wait 3 s, `TargetByName`, dead read = true and "Dynamic Flags: 32." (premise). Again: `.additem 6866`, use (h3); the hit
  premise; thanks "Henze Faulk says: Thank you, dear Warrior" h3..h3x `mn 1` (HF15; quote: rows red without `r100`, D8); "Dynamic
  Flags: 0.". He is left alive; the world's next el- card waits 300 s.

## 6. Open checks (the lab, read-only)

Eight points (seven SELECT groups and one log read). Points 1-6 were read on all five worlds for Dun Morogh
(the port notes, which already lists Henze's template, the 8593 targets and the shared rows); repeat only what is
Henze's or changed since. Answer per world in the port notes, then a section 9.x here. Points 2,
4 and 8 decide whether a world can run the cards.

1. Henze as each world has him (HF1, HF10, HF14):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `detection_range`, `ai_name`, `script_name`, `equipment_id`, `flags_extra` FROM `creature_template` WHERE `entry` = 6172;
   ```
   Expected: 10 / 10, 205, 123, 2, **4864**, 18, `EventAI`, `npc_henze_faulk`, 6172, 524288 (as `230-do-sheet-section6.txt:7`).
2. The spawn and the addon (HF1):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `spawn_flags` FROM `creature` WHERE `id` = 6172;
   SELECT * FROM `creature_addon` WHERE `guid` = 81163;
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `MovementType` FROM `creature` WHERE `map` = 0 AND `position_x` BETWEEN -9190 AND -9070 AND `position_y` BETWEEN -1045 AND -925;
   ```
   Expected: one row, 81163 at -9129.59 -984.313 76.1811 map 0, 270 / 270, `spawn_flags` 128; no addon row; the neighbours of 1.2
   (Henze and the seven Defias Rogue Wizards 474), none with a movement that brings it within 10 yd of him.
3. The faction (HF10):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask` FROM `faction_template` WHERE `id` IN (123, 14);
   ```
   Expected 123: 72, 33, 2, 2, 4.
4. Henze's rows as each world has them (HF4, HF5, HF8, HF10, HF15):
   ```sql
   SELECT `id`, `creature_id`, `event_type`, `event_inverse_phase_mask`, `event_flags`, `event_param1`, `event_param2`, `action1_script` FROM `creature_ai_events` WHERE `creature_id` = 6172 ORDER BY `id`;
   SELECT `id`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `dataint` FROM `creature_ai_scripts` WHERE `id` IN (9026101, 9026103, 9026105, 9026107) ORDER BY `id`, `priority`;
   ```
   Expected: 9026102 (11, 0, 1, -> 9026101), 9026104 (8, 2, 1, 8593 / -1, -> 9026103), 9026106 (1, 1, 1, 120000 / 120000, ->
   9026105), 9026108 (30, 0, 0, -> 9026107), nothing else; scripts: 9026101 p0 28/7, p1 2/143/32, p2 112/0/3/1, p3 42/0, p4 44/0;
   9026103 p0 28/0, p1 2/143/0, p2 TALK 9026901, p3 44/1, p4 112/0/3/1, p5 42/0; 9026105 p0 44/0, p1 28/7, p2 2/143/32; 9026107 p0
   42/0 (15 steps: the `r100` post-check (5, ...) plus `r220`'s).
5. Nothing else scripts him or names him (HF1-HF15):
   ```sql
   SELECT `id`, `command`, `datalong` FROM `generic_scripts` WHERE `datalong` = 6172 OR `datalong2` = 6172;
   SELECT `id`, `command`, `datalong` FROM `creature_ai_scripts` WHERE `datalong` = 6172 AND `id` NOT BETWEEN 9026100 AND 9026119;
   SELECT `entry`, `type`, `targetEntry` FROM `spell_script_target` WHERE `targetEntry` = 6172;
   SELECT `id`, `command`, `datalong` FROM `spell_scripts` WHERE `id` = 8593;
   ```
   Expected: none, none, (8593, 2, 6172) only, none.
6. The texts (HF5, D2): as `230-do-sheet-section6.txt:14` (9026901 and -1000187, say, Common, on all five); no new read unless
   either row changed since 2026-11-09:
   ```sql
   SELECT `entry`, `male_text`, `chat_type`, `language_id` FROM `broadcast_text` WHERE `entry` = 9026901;
   SELECT `entry`, `content_default`, `type`, `language` FROM `script_texts` WHERE `entry` = -1000187;
   ```
7. The quests (Q2):
   ```sql
   SELECT `entry`, `Title`, `RequiredClasses`, `RequiredRaces`, `PrevQuestId`, `NextQuestId`, `SrcItemId`, `ReqItemId1`, `ReqCreatureOrGOId1`, `ReqSpellCast1` FROM `quest_template` WHERE `entry` IN (1781, 1786, 1787, 1789);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (1781, 1786, 1787);
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (1781, 1786, 1787);
   ```
8. Config and log (HF9, HF15, W1, HF6): each world's `Corpse.Decay.NORMAL` (300 on all five per `drc`), **`GridUnload`** (expected 0,
   `mangosd.conf.dist.in:154`; with 1 a grid away 300 s could unload, `GridCleanUpDelay` 300000, and Henze would come back as a fresh
   corpse, so el-henze-return could not judge) and `GridCleanUpDelay`; in each world's last startup log the module line (`ldr:21` on a
   C++ world; `ldr:17` or none on a rows world) and any line naming the rows or the cast: `grep -n -E
   "mod-zone-elwynn-forest|npc_henze_faulk|32343|90261|9026901" Server.log DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. The Symbol's 10 s cast and range: as do-narm (`drc` F2); if the hit comes after 15 s or the client says "Out of range", record it.
2. HF6 on the C++ world: the console line `attempt to cast spell 32343` is expected at every Henze rescue until EL2 item 1 is
   installed; it reddens el-henze-rescue there (and `forbid_err` in the other two). Record it; do not add an allow-line (DECISIONS 2).
3. The refused second Symbol (HF2): which client error shows; the clause asserts only the absent hit and the bag count.
4. HF9's window rests on `Corpse.Decay.NORMAL` 300 (open check 8).
5. `.npc aiinfo`'s class string per world (namespace, MSVC `struct ` prefix): set the expect from the first runs, as for Narm.
6. el-henze-hostile, Attacked: answered by the first runs (rows w1-20261110-065603, C++ w2-20261110-071712). One's swing on a
   faction-14 Henze with `IMMUNE_TO_PLAYER` (unit_flags 37632) does not land on either world: after the card's `hp+ 6172
   100000/100000` the wire shows no health change of his, no `attack start by player`, no `melee by player`, no `swing refused`, and
   no combat line until the Restore's `hp- 6172 205/205`; the Lua answered `el swing=nil` (One's `AttackTarget()` was asked). So
   Attacked is the player-visible immunity check (HF14): One really tries (premise `el swing=`), his health does not move, no swing
   of One's lands, and he never swings at One (HF10). Both runs re-judge green on every step with that card.
7. el-henze-hostile, Hostile: his sight radius against a level 60 is the 5 yd floor; the hop puts One on his spot. With
   `IMMUNE_TO_NPC` neither AI starts a fight, so this half is expected green on both; it falls only on a world whose template lost the
   flag and whose rows lack `r220`.
8. el-henze-return, Away: no other player or bot may stand within about 200 yd of Heroes' Vigil while One is away (it keeps his grid
   updating and his AI clock running; the Back premise then reads `seen 6172 hp 0/` and the card cannot judge). Do not run
   y6-ralthas (114 yd south) or another el- card on that world meanwhile. If the premise fails with no one near, record the `.gps`
   of the Away spot and widen it (another continent is not needed: map 0 stays loaded, the grid is what stops).
9. el-henze-return, Back: the `seen` then `hp-` pair comes within about 0.2 s (Narm on w1 in r357: `22:14:54.378 seen 6177 hp
   163/163`, `22:14:54.493 hp- 6177 0/163`); if a run sees only the `hp-`, record the wire and say so in 9.x.

## 8. Coverage check (Opus, 2026-11-10)

Independent inventory of the module (1 name, 105 + 22 lines of C++, the README and the conf) against `r150` / `r220` / `r100` and
the world rows on fork/1181dev 71173b2be.

### 8.1 Every row to its card

Read by a card: W2; HF1-HF6; HF8-HF10; HF14; HF15; Q1.

No card: M: W1 (log read, 6.8); E: Q2; U: W3, HF7, HF11, HF12, HF13.

### 8.2 Module defects (the EL2 list) and rows defects

EL2, a fix on a branch off fork/1181dev 71173b2be (`fix/el2`), the port of DO2 (113d23715) to `el`, so both Faulk files read alike.
What the cards cannot see is said per item.

1. **Low.** `el:79`: `DoCastSpellIfCan(m_creature, 32343)` names a spell in no world: every rescue fails the cast and writes an
   error line. Fix: drop the line (the rows have no counterpart). Seen by el-henze-rescue (HF6, console).
2. **Trivial.** `el:52`, `el:55`, `el:84`: `spellHit` and `lifeTimer` are reset only in `Reset`, which neither a death nor the
   core's JUST_ALIVED calls (D6). For Narm a Horde player's kill reached it (DO2 item 2); Henze can only be killed by a GM (HF14), so
   no player meets it. Fix all the same, as `dm`'s `JustDied` (sets `spellHit = false`, `lifeTimer = 120000`), so the two files keep
   one shape and the rows stay the reference. Not read by a card (HF12, U).
3. **Doc.** `readme:13-15`: "the core gives the creatures their `ai_name`": that `ai_name` is 'EventAI' only after the rows
   `20261020150500` (`r150:77`; '' in `w0510:6877`); neither the README nor the conf names it. Fix: the paragraph `dm`'s README got
   in DO2, with Henze's name. Not read by a card.
4. **Trivial.** `el:80-82`: stand and dynamic flags 0 repeat the core's JUST_ALIVED (`Creature.cpp:2202-2232`), and a
   commented-out `RemoveAllAuras` is left. Fix: as DO2 item 4 (keep only the thanks and the guard). Harmless; not read.
5. **Trivial.** `el:47` calls a bare `Reset()` in the constructor and `el:71` spells the parameter `const SpellEntry *`; `dm` has
   `npc_narm_faulkAI::Reset()` and `SpellEntry const*`. Same behaviour (a constructor's virtual call reaches the class's own); style
   only, to keep the two files alike. Not read.

Rows defects: **none new.**
- Dun Morogh **R1** (sight aggro, melee): closed for Henze by `r220` (9026108 is his own LEAVE_COMBAT rule); for him also moot (HF14).
- Dun Morogh **R3** (phase 1 survives a decay respawn, D8): closed for Henze by `r100` (his spawn rule 9026102 runs script 9026101);
  el-henze-return is the first card to read that path on either Faulk.
- Dun Morogh **R2** (trivial): 9026101's stand 7 on a corpse is a no-op; kept as the C++ `Reset`'s twin.
- Note, no defect: 9026108 / 9026107 never fire for Henze (no fight can start); harmless.

**A rows wip is not needed.** Every Henze mechanic of `el` has its row (HF1 9026102 -> 9026101; HF4 / HF5 / HF7 9026104 -> 9026103;
HF8 9026106 -> 9026105; HF10 `r220`; HF15 `r100`); D1 and D6 are C++ faults the rows already avoid.

Data note, no defect: 1786 has no objective; the Symbol's use is the player's only proof, and the turn-in needs Henze risen (quest
giver only while alive). Henze's immunity makes him safe from the Defias around him, which is why the quest can be done on that
island at all.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | HF3 / HF4 / HF8 / HF9 read his state, not the Symbol's start; the hit premise keeps a miss from reading red; HF5 / HF15 fall without the line; HF6 falls on the console line (it will on C++ until EL2); HF2 falls if a living Henze takes the Symbol; HF10 falls on a sight pull or a swing; HF14 falls on other flags; HF15's premise keeps a grid that never slept from passing as a proof |
| 2. GM-set vs played | played: the Symbol from the bag (five uses), the waits, standing in his sight, One's swing; GM-set: `.additem`, the reads, `.modify faction` / `.modify hp` (a Horde passer-by, a fight long enough), the Away / Back hops (a player walking off and back) |
| 3. places a player cannot reach | none: the island is reached by swimming; the Away spot is Stormwind's Trade District |
| 4. which world | in game: `.npc aiinfo` class (W2) in every Setup; `depends` names the three rows updates |
| 5. shortcut kills | none; no `.die` at all (HF12 is U for that reason) |
| 6. anchored windows | `h`, `l`, `h2`, `h3`, `c`, `x`, `a`, `w`, `r`, each set by the act and inside its step; the clocks start at the hit |
| 7. scaled | none: the 120 s and the 300 s run in full |
| 8. what the card does not see | the E and U rows (section 3); EL2 items 2-5; the Paladin chain |
| 9. console errors | `forbid_err` from Setup; the C++'s 32343 line is the expected red of HF6 until EL2 (lab point 2) |
| 10. staleness | `depends` = `modules/mod-zone-elwynn-forest/`, `rows:20261020150500`, `rows:20261109220000`, `rows:20261110000000`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, the Symbol, `.god on`, the world read, the corpse premise; no trash clear (out of reach, cannot touch him) |

## DECISIONS candidates

1. EL2 item 2 (D6, unreachable in play): default, fix it anyway with DO2's `JustDied` so the two Faulk files keep one shape and A16's
   "rows are the reference" holds; alternative, leave the C++ as it is and record D6 as accepted for Henze.
2. HF6's error line on the C++ world: default, install EL2 before the first C++ run of el-henze-rescue; alternative, run it now and
   take the red as the proof of D1.
3. HF10's swing half if One cannot swing at an immune Henze (lab point 6): default, keep the Attacked step, record the first runs,
   and if no swing is possible drop the step and move the swing half to U ("no player can fight him"); alternative, drop Attacked
   now and read only the sight half. Decided 2026-11-10 after the first runs: neither; Attacked stays and becomes the
   player-visible immunity check (HF14), with the same actions (section 7 point 6).

## Counts

20 mechanic rows: M 14, E 1, U 5. 13 of the 14 M are read by a card (W2 as the world proof in all three); W1 has none (a log read).

| Class | Rows |
|---|---|
| M (14) | W1, W2, HF1, HF2, HF3, HF4, HF5, HF6, HF8, HF9, HF10, HF14, HF15, Q1 |
| E (1) | Q2 |
| U (5) | W3, HF7, HF11, HF12, HF13 |

D: 8:

| Class | Count | D |
|---|---|---|
| open | 0 | |
| module wrong | 2 | D1, D6 |
| accepted | 1 | D5 |
| equal on both | 5 | D2, D3, D4, D7, D8 |

EL2: 5 items: low 1 (item 1), trivial 3 (items 2, 4, 5), doc 1 (item 3). Rows defects: 0 new (Dun Morogh R1 and R3 closed for Henze
by `r220` / `r100`, R2 trivial inherited). Rows wip: not needed.

Old cards: none touch the module (y6-ralthas and b212 pass through Elwynn; kept).

New cards: 3:

| Folder | Cards |
|---|---|
| `Henze-Faulk` | el-henze-rescue, el-henze-hostile, el-henze-return |
