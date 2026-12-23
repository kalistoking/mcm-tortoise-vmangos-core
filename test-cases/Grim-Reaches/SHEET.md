# Grim Reaches (map 0, zone 5602): the audit sheet

Opus 5.5, 2026-11-09 (EPIC10 zone sheet; no board id in the brief, GR1 suggested, GR2 = the module defect list of 8.2). Same
structure as `test-cases/Windhorn-Canyon/SHEET.md`; the zone precedents are `test-cases/Feralas/SHEET.md` and
`test-cases/Azshara/SHEET.md`. the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the flat
cards; measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven
wrong, A16). Row ids (TH4, Q1 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of
section 1.6.

It covers the whole module `modules/mod-zone-grim-reaches`: **one** registered name, `npc_thromrar_darkflame` (`gr:24-30`), which
binds no AI, only a `pEffectDummyCreature` hook: Dragonfire Bomb 52713 at Thromrar Darkflame 62725 takes off his Skardyn Darkshield
52712 (`gr:14-22`). With it the base data that hook leans on: Thromrar's template, spawn, shield aura and spell list, the bomb item
41909 and the quests 41808 / 41809 that hand it out and ask for his death.

**Count:** 17 mechanic rows: M 12, E 2, U 3 (11 M read by a new card; W1 is a log read for the lab). **Cards: 2** new (`gr-` prefix,
none exist yet): gr-thromrar-bomb, gr-thromrar-reset. The old flat card pair z6 / z6c is **rewritten** (done 2026-11-09, fork tc/z6-krok5, trt z6-krok5 762a0105: its Krok 5, Thromrar, moved
to gr-thromrar-bomb; Kroks 1-4 stay for the other four zone modules). **Rows:** **exist** on fork/1181dev:
`sql/database_updates/world/20261020190500_world.sql` (census card 6, five zone-quest dummy spells in one plain world update: effect 2
= SCRIPT_EFFECT beside the DUMMY effect, `spell_scripts` 52713 `REMOVE_AURA 52712` behind condition 9420011). Not a `sql/d6/*_as_rows`
pair, no restore file. **D: 5** (open 0, module wrong 0, accepted 1, equal on both 4). **Module defects (GR2): 3 items** (doc 1,
trivial 2). **Rows defects: 2** (R1, R2, both doc).

Research only: no run, no MySQL, no lab. Live-only facts are open checks in section 6; lab questions in section 7. Sources:

- **C++** = `modules/mod-zone-grim-reaches/` on fork/1181dev **04ee40fdb**, read in this worktree (tc/gr-sheet off fork
  tc/cards-new-way 1d85542ca; `git diff HEAD fork/1181dev -- modules/mod-zone-grim-reaches` is empty; the module's last change is
  795198132, AM1). 83 lines in all:
  - `gr` = `src/grim_reaches.cpp` (32): ids `gr:9-11` (62725, 52713, 52712); the hook `gr:14-22` (entry, spell and effect index 0
    tested `gr:16-18`, `RemoveAurasDueToSpell(52712)` `gr:20`, `return true` `gr:21`); `AddSC_grim_reaches` `gr:24-30` (name
    `gr:27`, hook `gr:28`, legacy `RegisterSelf` `gr:29`).
  - `ldr` = `src/mod_zone_grim_reaches_loader.cpp` (22): conf `mod-zone-grim-reaches.Enable`, default true (`ldr:15`); the lines
    "[mod-zone-grim-reaches] disabled by mod-zone-grim-reaches.Enable -- no script registered" (`ldr:17`) or
    "[mod-zone-grim-reaches] Grim Reaches's scripts registered from the module" (`ldr:21`).
  - `conf` = `conf/mod-zone-grim-reaches.conf.dist` (12, `Enable = 1` at `conf:12`); `readme` = `README.md` (17).
- **Rows** = `r190` = `sql/database_updates/world/20261020190500_world.sql` on fork/1181dev (137 lines, read by `git show`; not in
  this worktree's line): header `r190:1-44`; `spell_template` 52713 `effect2` 77, `effectImplicitTargetA2` 6 (`r190:53`); conditions
  9420001 = (62 SCRIPT_LOADED, flags 7: reversed, swapped, source owner) (`r190:67`), 9420002 = (16, 62725) "the step's source is
  Thromrar" (`r190:69`), 9420011 = AND(9420002, 9420001) (`r190:81`); `spell_scripts` 52713: command 14 REMOVE_AURA 52712,
  `data_flags` 1 (swap: the hit creature is the source), condition 9420011 (`r190:129`). `r213` =
  `20261020213000_world.sql` (fixes 25813 only; nothing of Grim Reaches). Spec: `docs/zone-quest-dummies-card6.md` at 23a8c60b3
  (`spec`, not on fork/1181dev, R1); review: `docs/cloud-the port notes on fork/1181dev (`s27`; K5 = 52713, "row right,
  THEORY", `s27:84-90`).
- **World** (all in `sql/database_updates/world/`, identical in this worktree and on fork/1181dev):
  - `w0510` = `20260510092659_world.sql`: template 62725 (`w0510:1828`: level 44 elite, 17802 hp, 6253 mana, faction 14, detection
    18 yd, `ai_name` 'EventAI', `equipment_id` 62725, `script_name` ''); Sarthyss Scaleheart 62421 (`w0510:1543`, faction 35).
  - `w0513` = `20260513233443_world.sql`: the first spawn 2591622 at -5706.69 -4733.18 336.53 (`w0513:2698`).
  - `w0530` = `20260530203924_world.sql`: 2591622 renumbered to 3591622 (`w0530:10585-10587`).
  - `w0614` = `20260614120836_world.sql`, the Grim Reaches set: deletes 3590000-3591718 (`w0614:5-6`, so 3591622 is gone); addon of
    2592070 (stand 0, sheath 1, emote state 2, auras NULL, `w0614:280`); equipment 62725 (`w0614:443`); a Toad 1420 takes guid 2591622
    at -4889.47 -5316.76 (`w0614:1847`); **Thromrar 2592070, map 0, -5705.26 -4733.07 198.032, o 4.64, respawn 300 s, no wander,
    movement 0** (`w0614:1956`); Sarthyss 2588288 at -5965.32 -5275.4 228.62 (`w0614:1637`); the template update: `unit_flags` 32768,
    `type` 7, `auras` 52712, `script_name` 'npc_thromrar_darkflame' (`w0614:5467-5481`). The zone's own EventAI: 5 rules
    (`w0614:286-310`, scripts `:315-346`), not of Thromrar.
  - `w0711` = `20260711131631_world.sql`: the zone's spell lists rewritten (`w0711:5-12`, 36 lists); Thromrar's list (`w0711:477`):
    Curse of Agony 6217 at 0-1 s then 29-31 s, Shadow Word: Pain 2767 at 1-2 s then 23-24 s, Shadow Bolt Volley 20741 at 5-6 s then
    17-18 s, each at his victim; `spell_list_id` = entry and his damage (`w0711:1621-1632`).
  - `w0505` = `20260505222630_world.sql`: item 41909 "Dragonfire Bomb" (`w0505:17211`: class 12 quest, bonding 4, `spellid_1` 52713,
    `spelltrigger_1` 0 on use, `spellcharges_1` 0, no cooldown).
  - `w0507` = `20260507165648_world.sql`: quest 41808 "The Destroyer of Skardyn" (`w0507:563`: SrcItem 41909, ReqItem 41909, "Return
    to Sarthyss Scaleheart with the bomb") and 41809 "Smell of Dragonfire" (`w0507:564`: SrcItem 41909, ReqItem 41909 x1,
    ReqCreatureOrGO 62725 x1, "Use the Dragonfire Bomb to weaken Skardyn's shield, then defeat the Skardyn sorcerer"); `w0604` =
    `20260604214927_world.sql:120` (PrevQuestId of 41809 = 41808); `w0507b` = `20260507184157_world.sql` (Sarthyss 62421 gives
    his chain with 41808 and 41809, `:5627-5633`, and ends it, `:11586-11591`).
  - `spl` = `sql/base/tw_world_spell_template.sql`: 52712 Skardyn Darkshield (`spl:27169`: aura 87 MOD_DAMAGE_PERCENT_TAKEN, misc 127
    all schools, base points -100 + 1 = **-99 %**, target caster, duration index 21 (until cancelled)); 52713 Dragonfire Bomb
    (`spl:27170`: effect 1 DUMMY (3) at target type 6 (an enemy), castingTimeIndex 4, rangeIndex 36, speed 25 (a missile), dmgClass 1
    (magic), "Throw the bomb to shatter the Skardyn defenses.").
- **Core** on fork/1181dev 04ee40fdb (read by `git show`; this worktree's core differs): `CreatureAISelector.cpp:45` (a script's
  `GetAI` first; this script has none) and `:73` (then `ai_name`); `ScriptMgr.cpp:187` (`IsScriptLoaded`), `:5141-5150`
  (`OnEffectDummy` for a creature: the target's script id), `:5916-5921` (`Script::RegisterSelf` fills `m_NPC_scripts[id]`, the slot
  `IsScriptLoaded` reads); `SpellEffects.cpp:1281` (`Spell::EffectDummy` calls the hook for a creature target, return value unused),
  `:4250` (`EffectScriptEffect` -> `ScriptsStart(sSpellScripts, ...)`); `Spell.cpp:1066` (one hit roll per target, before both
  effects), `:5256-5260` (an item's charges: 0 = not used up); `Map.cpp:2796-2833` (`ScriptsStart` schedules), `:1260` / `:3147`
  (`ScriptsProcess` in the map update), `:3042` (a step's condition, trace result "skip_condition"); `Conditions.cpp:963`
  (`CONDITION_SCRIPT_LOADED`); `ScriptCommands.cpp:893-910` (REMOVE_AURA -> `RemoveAurasDueToSpell`); `Creature.cpp:2782-2799`
  (`LoadDefaultAuras`, skips an aura already on), `:2801-2835` (`LoadCreatureAddon`: addon auras NULL -> the template's), `:2225`
  (`SetDeathState` ALIVE -> `LoadCreatureAddon(true)`, the respawn); `HomeMovementGenerator.cpp:90-91` (home reached ->
  `LoadCreatureAddon(true)`, `JustReachedHome`); `CreatureAI.cpp:448-470` (`EnterEvadeMode`, `RemoveAurasAtReset` `:463`);
  `CreatureEventAI.cpp:1703` (the spell list in `UpdateAI`); `Commands.cpp:10715-10735` (`.npc aiinfo`: AIName, class, ScriptName);
  `Chat.cpp:857` (`module unload`, SEC_CONSOLE); `ServerTrace.cpp:160` (the trace covers dungeon maps only).

World convention: ONE card per subject, the same file run on a C++ world (i2: the module loaded) and on a rows world
(i3: the module not loaded, `r190` applied). The world picks the mode; the card neither cleans nor switches it. The C++ is the
reference unless proven wrong (A16). A premise failure is "nelze posoudit", not red. Every card lists both of its runs.

**World proof: none in game.** Thromrar is the module's only unit and the module gives him no AI: `.npc aiinfo` prints `AIName:
EventAI`, class `CreatureEventAI` and ScriptName `npc_thromrar_darkflame` on **both** worlds (`CreatureAISelector.cpp:45`, `:73`;
`Commands.cpp:10715-10735`; the DB name is printed whether or not a script holds it). The one server-side fact that differs, the rows
step's "skip_condition" on a C++ world (`Map.cpp:3042`), is not traced on map 0 (`ServerTrace.cpp:160`). So the cards record W2 and
rely on the run's world (i2 / i3) and on the lab’s startup-line read (W1, open check 9). DECISIONS candidate 1. z6 Krok 5 had the same
gap and said so (`z6:18-19`).

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes or a chance, **U** unobservable (the
reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

Marks: `s` the Setup hop, `a` the pull (One's first swing), `b` the bomb (One's use), `o` the open read after the bomb, `d` the death,
`e` the evade (`.gm on`), `b2` the second bomb, `r` the respawn.

## 1. Inventory

### 1.1 Units, items, quests (map 0)

| Entry | Name | Facts | Spawn | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 62725 | Thromrar Darkflame <Skardyn> | level 44 elite, 17802 hp, 6253 mana, faction 14, detection 18 yd, humanoid, `auras` 52712, spell list 62725 (`w0510:1828`, `w0614:5467-5481`, `w0711:477`, `:1621-1632`) | 2592070, -5705.26 -4733.07 198.032 o 4.64, 300 s (`w0614:1956`); 138 yd under the first spawn's z, in the place the quest calls "below" | `CreatureEventAI` (no `GetAI` in the script) | `CreatureEventAI` |
| 62421 | Sarthyss Scaleheart | level 52, faction 35, gives / ends 41808, 41809 (`w0510:1543`, `w0507b:5632-5633`) | 2588288, -5965.32 -5275.4 228.62 (`w0614:1637`), 600 yd from Thromrar | default | default |
| 41909 (item) | Dragonfire Bomb | quest item, use: 52713, charges 0, no cooldown (`w0505:17211`) | from 41808 / 41809 (SrcItem) | | |
| 41809 (quest) | Smell of Dragonfire | prev 41808; kill 62725 x1, bring 41909 x1 (`w0507:564`, `w0604:120`) | Sarthyss | | |

No gameobject, areatrigger, event or gossip of the zone is named by the module. The zone's base AI (5 EventAI rules, 36 spell lists)
belongs to no module: section 3, DECISIONS candidate 2.

### 1.2 The way in

No `game_tele` row names Grim Reaches (the base set has `GrimBatol` 38 only; no later update adds one). The Setup goes by `.go creature
2592070` (the guid's live spot). The old guid 2591622 is a Toad at -4889 -5316 since `w0614:1847`: z6's first live run landed there
(`Claude outputs/run-180301-181435-triage.md:178-184` in trt).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0) | the world log at start: a log read for the lab (6.9) | M | n/a | none (the card's run starts after the world's start) |
| W2 | the AI of the module's unit | `AIName: EventAI`, `CreatureEventAI`, ScriptName `npc_thromrar_darkflame` (`CreatureAISelector.cpp:45`, `:73`) | the same | `.npc aiinfo` on Thromrar, reply waited for: recorded, `EventAI` and `npc_thromrar_darkflame` expected; **not** a world proof | M | = (by construction) | both cards (Setup) |
| W3 | the module unloaded while running | the hook leaves `m_NPC_scripts` | the rows act from the next throw (`IsScriptLoaded` false, `ScriptMgr.cpp:187`) | none: `module unload` is a console command (`Chat.cpp:857`), not a player's act | U | D4 | none |

### 1.4 Thromrar Darkflame (62725) and the bomb (52713), "TH"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TH1 | one Thromrar at the live spot, alive | base (`w0614:1956`, addon `:280`) | base | `seen 62725` s..s+8 `mn 1`; Lua premise "target = Thromrar Darkflame, not dead" (TargetByName also picks corpses) | M | = | gr-thromrar-bomb, gr-thromrar-reset |
| TH2 | Skardyn Darkshield 52712 on him at spawn | template `auras` 52712 (`w0614:5479`), addon auras NULL -> the template's (`Creature.cpp:2801-2835`, `:2782-2799`) | the same | `.list auras` with him selected: `52712` in the reply (premise) | M | = | both |
| TH3 | the shield takes 99 % off every hit, all schools | `spl:27169` (aura 87, misc 127, -99) | the same | Lua: after 8 s of One's melee from a, his health >= 97 % (`gr1 shield=held`); combat lines "You hit Thromrar Darkflame" a..a+8 `mn 1` (premise: One did hit) | M | = | gr-thromrar-bomb |
| TH4 | the bomb takes the shield off | `gr:14-22`: entry 62725, spell 52713, effect 0 -> `RemoveAurasDueToSpell(52712)` (`SpellEffects.cpp:1281`, `ScriptMgr.cpp:5141-5150`) | effect 2 SCRIPT_EFFECT (`r190:53`) -> `spell_scripts` 52713 REMOVE_AURA 52712 on the swapped source, condition 9420011 (`r190:129`, `:81`, `:69`, `:67`; `SpellEffects.cpp:4250`, `ScriptCommands.cpp:893-910`) | wire `spell 52713 by player hit on 62725` b..b+5 (premise); `aura- 62725 52712` b..b+5 `mn 1`; `.list auras` after: forbid `52712`, expect the reply line | M | D1 | gr-thromrar-bomb, gr-thromrar-reset |
| TH5 | only Thromrar, only the bomb, only effect 0 | `gr:16-18` (and only 62725 carries the name, `w0614:5480`) | 9420002 (entry 62725); the spell id is the `spell_scripts` id | none: a bomb at another creature changes nothing on either world, no positive read | U | D5 | none |
| TH6 | on a C++ world the rows stand down | the hook runs | 9420001 (SCRIPT_LOADED reversed) false while the script is held (`Conditions.cpp:963`, `ScriptMgr.cpp:5916-5921`); the step is skipped (`Map.cpp:3042`) | none: the skip is not traced on map 0 (`ServerTrace.cpp:160`); both worlds show the same removal | U | D3 | none |
| TH7 | a missed, resisted or evaded bomb does nothing | one hit roll for both effects (`Spell.cpp:1066`) | the same | none as a mechanic (a chance); the cards take the `hit on 62725` line as a premise | E | D2 | none (premise only) |
| TH8 | the shield comes back when he reaches home after an evade | `HomeMovementGenerator.cpp:90-91` -> `LoadCreatureAddon(true)` -> 52712 (`Creature.cpp:2782-2799`); `RemoveAurasAtReset` at the evade (`CreatureAI.cpp:463`) | the same | `aura+ 62725 52712` e..e+20 `mn 1`; `.list auras` at e+20: `52712` | M | = | gr-thromrar-reset |
| TH9 | the shield is back after a respawn | `SetDeathState` ALIVE -> `LoadCreatureAddon(true)` (`Creature.cpp:2225`) | the same | after the kill and `.respawn`: `.list auras` `52712` r..r+5 | M | = | gr-thromrar-reset |
| TH10 | his spell list: Curse of Agony 6217 at 0-1 s then 29-31 s, Shadow Word: Pain 2767 at 1-2 s then 23-24 s, Shadow Bolt Volley 20741 at 5-6 s then 17-18 s | `w0711:477`, `:1632`, run by `CreatureEventAI::UpdateAI` (`CreatureEventAI.cpp:1703`) | the same AI, the same list | `start 6217 by 62725` c..c+2.5, `start 2767 by 62725` c..c+3.5, `start 20741 by 62725` c..c+7.5, each `mn 1`, none c..c+4.5; c = his wire `attack start by 62725` (r349: no walk-in pull at `.gm off`, the fight starts at One's swing) | M | = | gr-thromrar-bomb |
| TH11 | he says nothing (no EventAI event of his own; no text in the module) | no `creature_ai_events` row for 62725 (none in `sql/`) | the same | forbid "Thromrar Darkflame says" / "yells" a..d+3 | M | = | gr-thromrar-bomb |

### 1.5 The bomb item and the quest, "Q"

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| Q1 | the bomb is used from the bag and is not used up (charges 0, no cooldown): it can be thrown again | `w0505:17211`; `Spell.cpp:5256-5260` | Lua bag count of 41909 = 1 at b+3; gr-thromrar-reset throws it a second time at b2 | M | = | gr-thromrar-bomb, gr-thromrar-reset |
| Q2 | 41809 credits his death (62725 x1) | `w0507:564` | Lua quest log "Smell of Dragonfire" 1/1 at d+3 (FALLBACK `.quest add 41809` in Setup) | M | = | gr-thromrar-bomb |
| Q3 | the chain hands out the bomb: Oglethorpe's 41806-41807, then 41808 (SrcItem 41909, back to Sarthyss) and 41809 (prev 41808, SrcItem 41909, the bomb asked back at turn-in) | `w0507:563-564`, `w0604:120`, `w0507b:5627-5633` | none: the chain is base data and not the module's prerequisite; the Setup gives the bomb by FALLBACK `.additem 41909` | E | = | none |

### 1.6 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | when the shield goes | inside the hit, in effect 0 (`SpellEffects.cpp:1281`) | the step is scheduled at the hit (`Map.cpp:2796-2833`) and runs in the map's next `ScriptsProcess` (`Map.cpp:1260`, `:3147`): one map update later | **accepted** (one update; the windows give 5 s) | TH4 |
| D2 | which effect carries it | effect index 0 (DUMMY), `gr:17` | effect index 1 (SCRIPT_EFFECT 77, target type 6 like effect 0, `r190:53`) | **equal on both**: one hit roll for the target before both effects (`Spell.cpp:1066`), both effects on the one enemy unit | TH4, TH7 |
| D3 | the rows on a C++ world | the hook removes the shield | `r190` is a plain world update on the pooled DB: effect 2 also runs there, schedules the step, and 9420001 skips it (`Map.cpp:3042`) | **equal on both** (one inert scheduled step per throw); not observable on map 0 (TH6) | none (U) |
| D4 | the module unloaded at run time, or `Enable = 0` at start | no hook | `IsScriptLoaded` false (`ScriptMgr.cpp:187`): the rows act from the next throw | **equal on both** by design; `UnloadModuleWhileRunning` keeps a name only if a core script held it before, none does (`s27:26-27`) | none (W3) |
| D5 | the guard | entry 62725 + spell 52713 + effect 0 (`gr:16-17`) | entry 62725 (9420002); the spell is the `spell_scripts` id | **equal on both** | none (TH5) |

### 1.7 Under the loaded module (what the rows add on a C++ world)

| Rows `r190` writes | Acts on a C++ world? | Why |
|---|---|---|
| `spell_template` 52713 `effect2` 77, A2 6 (`r190:53`) | yes, inert | effect 2 starts `spell_scripts` 52713, whose one step 9420001 skips (D3) |
| conditions 9420001, 9420002, 9420011 (`r190:67-81`) | read only by that step | |
| `spell_scripts` 52713 (`r190:129`) | skipped | 9420001 false while the module's script holds the name |
| the other four spells' rows (9439, 14250, 19938, 25813) | other modules | not this sheet |

Verdict: nothing doubles; the shield goes once on either world.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| z6 (`_general/_world/z6`, 223 lines, i1, five zone modules off; flat `Claude outputs/karty/test/z6.toml` on trt main, same text plus the `card_meta.py` lines) | Krok 5 (`z6:188-214`): `.go creature 2592070`, `.additem 41909`, `.list auras` before (`52712`), `.gm off`, the bomb from the bag (UseContainerItem), `spell 52713 by player` on the wire, `.list auras` after (forbid `52712`); Kroks 1-4 are Darkshore, Burning Steppes, Durotar, Moonglade | Krok 5: yes for TH2 and TH4, after its guid fix (the 2026-10-20 run hopped to the Toad: "No target", `run-180301-181435-triage.md:178-184`); the fixed Krok 5 has not had a live green run. No W2, no TH3 / TH8-TH11 / Q1 / Q2, no hit premise (a miss would read as red), no aura- wire read; its world read is the Darkshore bear (`z6:216-223`), Krok 5 says it has none (`z6:18-19`) | **rewritten**, done 2026-11-09 (fork tc/z6-krok5, trt z6-krok5 762a0105): Krok 5 to gr-thromrar-bomb (with the hit premise and the wire `aura-`); z6 keeps Kroks 1-4 and drops `mod-zone-grim-reaches` from `covers` / `depends` |
| z6c (`_general/_world/z6c`, 218 lines, i2, modules on) | the same Kroks; differs in its header, id, world premises (`z6c:121`, `:153`, `:177`, `:217`) | the same | **rewritten** as z6 (Krok 5 out), done 2026-11-09 (fork tc/z6-krok5, trt z6-krok5 762a0105); the C++ run of Krok 5 is gr-thromrar-bomb's i2 run |

Kept from z6 Krok 5: `.go creature 2592070` (the live spot), the bomb used from the bag with Thromrar selected (`z6:202`), the
`.list auras` reads before and after with a reply-line expect so a forbid has a line (`z6:211-212`), the target premise (`z6:207`).
When the other four zones' sheets carry Kroks 1-4, z6 / z6c retire: `git rm` of both folders, their `MAP.tsv` (`:822-823`) and
`INDEX.md` (`:809-810`) lines and the two flat tomls on trt main. No other card in `test-cases/` or in trt `Claude outputs/karty/test/`
names 62725, 52712, 52713, 41909 or Grim Reaches (`test-cases/Dragonmaw-Retreat/SHEET.md:46` matches a date only).

## 3. Gap classes (every E and U line)

- **E** (2): TH7 (a miss / resist / evade is a chance; premise only), Q3 (the quest chain is not played; the bomb is a FALLBACK
  `.additem`).
- **U** (3): W3 (`module unload` is a console command), TH5 (a bomb at another creature has no positive read), TH6 (the C++ world's
  skipped rows step is not traced on map 0).
- **M without a card** (1): W1, a log read for the lab (6.9).
- **Out of the module** (DECISIONS candidate 2): the zone's own base AI, 5 EventAI rules (`w0614:286-310`) and 36 spell lists
  (`w0711`), which no module or rows touch.

## 4. Party

One alone (`party = ["One"]`, `group = false`), a level 60 Warrior, `.god on` in the Setup (Thromrar's three shadow spells and his
melee; no read is on One's health). GM only for the setup and the reads (`.gm on/off`, `.god on`, `.go creature 2592070`,
`.additem 41909`, `.quest add 41809`, `.npc aiinfo`, `.list auras`, `.damage` for the kill after the reads, `.respawn`). No bots.

## 5. Card plan (2 cards)

| Card | Folder | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| gr-thromrar-bomb | `Thromrar` | i2 | i3 | Setup; Shielded; Bomb; Open; Death | W2, TH1-TH4, TH10, TH11, Q1, Q2 | 150 s |
| gr-thromrar-reset | `Thromrar` | i2 | i3 | Setup; Bomb; Evade; Home; Again; Respawn | W2, TH1, TH2, TH4, TH8, TH9, Q1 | 200 s |

Both expected green on both worlds (no open D). A rows world needs `r190` and a restart after it (`spell_template` has no reload);
open checks 3 and 4 say whether each world has it.

**Split across worlds:** yes, each card is one file run on i2 and on i3; map 0 is per world, so the two runs share nothing. Within
one world the two gr cards and z6 / z6c (until trt z6-krok5, Krok 5 out, is merged) all use guid 2592070: run them one after another, not in parallel. No
cut into sub-cards: each is one unit, one place, under 200 s.

### 5.1 Card spec

Each card's `[card]`: `dungeon = "Grim Reaches"`, `suites = ["Grim-Reaches"]`, `covers = ["modules/mod-zone-grim-reaches/"]`,
`depends` = the module, `rows:20261020190500` (the update), `trt:crates/trt/`; a header comment naming the C++ run (i2) and the rows
run (i3) and saying there is no in-game world proof (the world section above). Quotes cite the row ids. English text.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, `.additem 41909` (FALLBACK: the bomb comes from 41808 /
  41809, Q3), `.go creature 2592070`, wait 8 s; pick him with `until TargetByName('Thromrar Darkflame', true)`; a Lua premise
  `target=Thromrar Darkflame dead=nil` (TargetByName also picks a corpse: if dead, `.respawn` and pick again); `.npc aiinfo` (W2, reply
  waited for); `.list auras` (TH2 premise). FERR from Setup.
- **Played where a player can**: the pull is One's own swing (`.gm off`, `AttackTarget()`, then `{ melee = true }` before any long
  wait, B271); the bomb is used from the bag with Thromrar selected (`UseContainerItem` over the bags for `item:41909:`), the way z6
  does it. Card Lua cannot move One: any step back is a trt walk. GM only for the reads, the gated kill and `.respawn`.
- **Every window hangs on a mark set by the act and ends inside its step** (`a` the first swing, `b` the use, `o` the open read, `d`
  the kill, `e` the `.gm on`, `b2` the second use, `r` the `.respawn`).

Per card:
- **gr-thromrar-bomb.** Setup as above, plus `.quest add 41809` (FALLBACK, for Q2) and a Lua quest-log read "0/1". Shielded: `.gm
  off`, `AttackTarget()`, mark a, melee hold, wait 8 s; Lua `gr1 shield=held` if his health >= 97 % (TH3); combat "You hit Thromrar
  Darkflame" a..a+8 `mn 1` (premise); `start 6217 by 62725` a..a+2.5, `start 2767 by 62725` a..a+3.5, `start 20741 by 62725`
  a+4.5..a+7.5 (TH10). Bomb: mark b, use the bomb (`gr bomb=used`); `spell 52713 by player hit on 62725` b..b+5 (premise: a miss or
  resist is "nelze posoudit"; lab point 1); `aura- 62725 52712` b..b+5 `mn 1` (TH4); `.list auras` at b+5: forbid `52712`, expect the
  reply line; Lua bag count 41909 = 1 (Q1). Open: mark o, 8 s more melee; Lua health dropped by >= 3 points from o (`gr2 open=yes`,
  the shield is really off). Death: `.damage 3000` until dead (FALLBACK, a known clock: 17802 hp, 6-7 blows), mark d; `death 62725`
  (or his `gone`/corpse read) d..d+3; Lua quest log "Smell of Dragonfire" 1/1 at d+3 (Q2); forbid "Thromrar Darkflame says" / "yells"
  a..d+3 (TH11); an eyes shot of the corpse.
- **gr-thromrar-reset.** Setup as above (no quest). Bomb: `.gm off`, `AttackTarget()`, mark a, use the bomb at b; the hit premise and
  `aura- 62725 52712` b..b+5 `mn 1` (TH4). Evade: trt walk 12 yd back from him (he follows), `.gm on`, mark e; he evades and walks
  home: `aura+ 62725 52712` e..e+20 `mn 1` (TH8); `.list auras` at e+20 (him selected): `52712`. Home: wait until his `.gps` is within
  2 yd of the spawn (or e+20, lab point 4). Again: `.gm off`, mark b2, use the bomb again (no new `.additem`; Q1); `aura-
  62725 52712` b2..b2+5 `mn 1`. Respawn: `.damage` until dead (FALLBACK), `.respawn` with his corpse selected, mark r; `seen 62725`
  r..r+5; `.list auras` at r+3: `52712` (TH9).

## 6. Open checks (the lab, read-only)

Nine points (eight SELECT groups and one log read). Run each on the world DB of i2 (C++) and i3 (rows), and w1 / w2 if they are to run
these cards, and answer per world in the port notes, then a section 9.x here. Points 3, 4 and 9
decide whether a world can run the cards at all.

1. Thromrar and Sarthyss as each world has them (TH1, TH2, TH10):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `health_max`, `faction`, `unit_flags`, `rank`, `detection_range`, `ai_name`, `script_name`, `auras`, `spell_list_id`, `equipment_id`, `flags_extra` FROM `creature_template` WHERE `entry` IN (62725, 62421);
   ```
   Expected 62725: 44 / 44, 17802, 14, 32768, 1, 18, `EventAI`, `npc_thromrar_darkflame`, `52712`, 62725, 62725, 0.
2. The spawns and the addon (TH1; the old guid is the Toad):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (62725, 62421) OR `guid` IN (2591622, 3591622);
   SELECT `guid`, `stand_state`, `emote_state`, `auras` FROM `creature_addon` WHERE `guid` = 2592070;
   ```
   Expected: one 62725 row, 2592070 at -5705.26 -4733.07 198.032 map 0; 2591622 = id 1420; no 3591622; addon auras NULL.
3. The two spells as each world has them (`r190` applied or not; a world started before it has `effect2` 0 in memory):
   ```sql
   SELECT `entry`, `name`, `effect1`, `effect2`, `effectImplicitTargetA1`, `effectImplicitTargetA2`, `effectApplyAuraName1`, `effectBasePoints1`, `effectMiscValue1`, `castingTimeIndex`, `rangeIndex`, `speed`, `durationIndex`, `dmgClass` FROM `spell_template` WHERE `entry` IN (52712, 52713);
   ```
   Expected 52713: 3 / 77, 6 / 6, castingTimeIndex 4, rangeIndex 36, speed 25, dmgClass 1; 52712: aura 87, -100, misc 127.
4. The rows (TH4):
   ```sql
   SELECT `id`, `delay`, `priority`, `command`, `datalong`, `data_flags`, `condition_id` FROM `spell_scripts` WHERE `id` IN (52712, 52713);
   SELECT `condition_entry`, `type`, `value1`, `value2`, `value3`, `value4`, `flags` FROM `conditions` WHERE `condition_entry` IN (9420001, 9420002, 9420011);
   ```
   Expected: one step 52713 / 0 / 0 / 14 / 52712 / 1 / 9420011; conditions (62, 0, 0, 0, 0, 7), (16, 62725, 0, 0, 0, 0), (-1, 9420002,
   9420001, 0, 0, 0).
5. The name binds one entry only (TH5, D5):
   ```sql
   SELECT `entry`, `name` FROM `creature_template` WHERE `script_name` = 'npc_thromrar_darkflame';
   ```
6. His AI is the list only (TH10, TH11):
   ```sql
   SELECT `id`, `event_type`, `action1_script` FROM `creature_ai_events` WHERE `creature_id` = 62725;
   SELECT `entry`, `spellId_1`, `delayInitialMin_1`, `delayInitialMax_1`, `delayRepeatMin_1`, `delayRepeatMax_1`, `spellId_2`, `delayInitialMin_2`, `delayInitialMax_2`, `delayRepeatMin_2`, `delayRepeatMax_2`, `spellId_3`, `delayInitialMin_3`, `delayInitialMax_3`, `delayRepeatMin_3`, `delayRepeatMax_3` FROM `creature_spells` WHERE `entry` = 62725;
   ```
   Expected: no event row; 6217 0 / 1 / 29 / 31, 2767 1 / 2 / 23 / 24, 20741 5 / 6 / 17 / 18.
7. The item and the quests (Q1-Q3):
   ```sql
   SELECT `entry`, `name`, `spellid_1`, `spelltrigger_1`, `spellcharges_1`, `spellcooldown_1`, `spellcategory_1`, `bonding` FROM `item_template` WHERE `entry` = 41909;
   SELECT `entry`, `Title`, `PrevQuestId`, `SrcItemId`, `SrcItemCount`, `ReqItemId1`, `ReqItemCount1`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOCount1` FROM `quest_template` WHERE `entry` IN (41808, 41809);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (41808, 41809);
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (41808, 41809);
   ```
8. Nothing else scripts the two spells or the unit (D3, TH6):
   ```sql
   SELECT `id`, `command`, `datalong` FROM `generic_scripts` WHERE `datalong` IN (52712, 52713);
   SELECT `id`, `creature_id` FROM `creature_ai_events` WHERE `action1_script` IN (SELECT `id` FROM `creature_ai_scripts` WHERE `command` = 14 AND `datalong` = 52712);
   ```
9. The log read (W1): in each world's last startup log, the module line (`ldr:21` on a C++ world; `ldr:17` or no line on a rows world)
   and any error naming the rows: `grep -n -E "mod-zone-grim-reaches|9420001|9420002|9420011|52713|52712|npc_thromrar" Server.log`.

## 7. Notes for the first runs, lab questions

1. The throw: rangeIndex 36 and castingTimeIndex 4 are DBC values the DB does not spell out. z6 threw point-blank (its red was the
   wrong unit, not "too close"). If the client says "Target too close" or "Out of range", trt walk to 15 yd and throw again; the hit
   comes cast time + distance / 25 yd/s after the use: widen b..b+5 if the run shows more.
2. The place: z 198 is 138 yd under the first spawn; whether `.go creature 2592070` lands One on his floor (not inside rock) and in his
   line of sight is the first run's `.gps` and shot.
3. TH3's numbers: a level 60 Warrior's 8 s of melee at -99 % should take well under 1 % of 17802 hp; after the bomb the same 8 s
   should take several percent. Record both drops; set the clause numbers from the first green run if 97 % / 3 points are off.
4. TH8: does a stationary unit that evades in place still run the home movement and `LoadCreatureAddon(true)`? The card walks One
   12 yd so he follows and has a way home; if `aura+` comes at e+0 (no walk), say so in 9.x.
5. `.damage` is used only after the bomb (whether it skips the -99 % does not matter then); never before b.
6. A rerun inside his 300 s respawn finds a corpse: the Setup's dead premise plus `.respawn` covers it.
7. Until trt z6-krok5 (Krok 5 out) is merged, do not run z6 / z6c on the same world at the same time as a gr card (one unit).
8. The world proof gap (section 1.3, W2): the review records which world each run used from its header; a green pair is one i2 and
   one i3 run.

## 8. Coverage check (Opus, 2026-11-09)

Independent inventory of the module (1 name, 54 lines of C++, the README and the conf) against `r190` and the world rows on
fork/1181dev 04ee40fdb.

### 8.1 Every row to its card

Read by a card: W2; TH1-TH4; TH8-TH11; Q1; Q2.

No card: M: W1 (log read, 6.9); E: TH7 (premise only), Q3; U: W3, TH5, TH6.

### 8.2 Module defects (the GR2 list) and rows defects

GR2, a fix on a branch off fork/1181dev 04ee40fdb. What the cards cannot see is said per item.

1. **Doc.** `readme:13-15`: unloading "gives the creatures their `ai_name`"; for this module the creature has `EventAI` loaded or not
   (`w0510:1828`), and what moves is the bomb's effect, which then comes from the rows `20261020190500`. Neither the README nor the
   conf names that update. Not read by a card.
2. **Trivial.** `gr:16`: the entry test repeats the binding (only 62725 carries `npc_thromrar_darkflame`, `w0614:5480`). Harmless;
   keep as a guard.
3. **Trivial.** `gr:21`: `return true` whether or not the shield was there; `Spell::EffectDummy` ignores the value
   (`SpellEffects.cpp:1281`). No effect.

Rows defects:

- **R1** (doc, low): `r190:5` names the spec `docs/zone-quest-dummies-card6.md` and `r190:49` "Undo: spec, Rollback": the spec is not on
  fork/1181dev (only at 23a8c60b3), so the line carries no undo for the five spells and no restore file. Fix: put the spec (or a
  `*_restore.sql`) on the line, or point the header at the commit.
- **R2** (doc): the spec's Thromrar test (`spec:205`) names guid 2591622 at -5706.69 -4733.18 336.53; since `w0530` / `w0614` that guid is
  a Toad (1420) and Thromrar is 2592070 at z 198.03 (z6's run went there). Fix where the spec lives.

Data note, no defect: the shield is -99 %, not immunity; Thromrar can be killed without the bomb, slowly. The quest text holds as design.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | TH2 / TH4 read the aura itself (`.list auras` and the wire `aura-`), not the bomb's start; the hit premise keeps a miss from reading as red; TH3 and the Open read fall if the shield does not hold or does not go; Q1 falls if the bomb is used up |
| 2. GM-set vs played | played: the pull, the swings, the bomb from the bag, the walk away for the evade; GM-set: `.additem`, `.quest add`, `.damage` for the kill, `.respawn`, the reads |
| 3. places a player cannot reach | z 198 under the surface: lab point 2 |
| 4. which world | no in-game proof (W2 equal by construction, the trace dungeon-only): the run header plus the lab’s W1 read; DECISIONS 1 |
| 5. shortcut kills | the kills are gated `.damage` after every read; TH9 needs the death only to respawn (gr-thromrar-reset's Respawn kill is a gated `.die`: One is a GM there and a GM's `.damage` only resets the evading Thromrar to full, r349) |
| 6. anchored windows | `a`, `b`, `o`, `d`, `e`, `b2`, `r`, each set by the act and inside its step |
| 7. scaled | none (his respawn is 300 s and `.respawn` replaces it) |
| 8. what the card does not see | the E and U rows (section 3); GR2 items 1-3; R1, R2 |
| 9. console errors | FERR from Setup; a world without `r190` gives no error, only a red TH4 on i3 (open checks 3, 4) |
| 10. staleness | `depends` = `modules/mod-zone-grim-reaches/`, `rows:20261020190500`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, the bomb, the quest (bomb card only), `.god on` |

## DECISIONS candidates

1. The world proof for this module: no in-game read tells i2 from i3 (W2 equal by construction; the rows' skip is not traced on map 0,
   `ServerTrace.cpp:160`). Default: accept the run's world plus the lab’s startup-line read per world (W1, 6.9). Alternative: a core change
   (trace script steps on continents, or a GM read of `IsScriptLoaded` for the selected creature), useful to every zone module
   whose units have no module AI.
2. The zone's own base AI (5 EventAI rules `w0614:286-310`, 36 spell lists `w0711`), which no module touches: default, leave it to the
   EPIC10 zones sweep; alternative, a gr-trash card.
3. z6 / z6c: default, take Krok 5 and `mod-zone-grim-reaches` out of them once gr-thromrar-bomb is green on both worlds (done
   2026-11-09, fork tc/z6-krok5, trt z6-krok5 762a0105), and retire the
   pair when the Darkshore, Burning Steppes, Durotar and Moonglade sheets carry Kroks 1-4.

## Counts

17 mechanic rows: M 12, E 2, U 3. 11 of the 12 M are read by a card (W2 as a recorded premise in both); W1 has none (a log read).

| Class | Rows |
|---|---|
| M (12) | W1, W2, TH1, TH2, TH3, TH4, TH8, TH9, TH10, TH11, Q1, Q2 |
| E (2) | TH7, Q3 |
| U (3) | W3, TH5, TH6 |

D: 5:

| Class | Count | D |
|---|---|---|
| open | 0 | none |
| module wrong | 0 | none |
| accepted | 1 | D1 |
| equal on both | 4 | D2, D3, D4, D5 |

GR2: 3 items: doc 1 (item 1), trivial 2 (items 2, 3). Rows defects: R1, R2 (doc).

Old cards: 2 (z6, z6c), both rewritten (Krok 5 out to gr-thromrar-bomb; done 2026-11-09, fork tc/z6-krok5, trt z6-krok5 762a0105), retired later with their other four Kroks.

New cards: 2:

| Folder | Cards |
|---|---|
| `Thromrar` | gr-thromrar-bomb, gr-thromrar-reset |
