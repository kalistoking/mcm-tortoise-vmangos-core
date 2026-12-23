# Stormwrought Ruins (map 818): the audit sheet

Opus 5.5, 2026-11-02 (board SR1 box 1, EPIC10.17). Same structure as `test-cases/Hateforge-Quarry/SHEET.md` and
`test-cases/Dragonmaw-Retreat/SHEET.md`. The sheet behind `sr_cards.py` (section 5.1 is its spec). Row ids (IG9, LV4, DZ4 ...) are
cited in the quotes of the generated cards; D-numbers are the parity differences of section 1.19. It covers the whole dungeon: the
eleven bosses (Dagar the Glutton, Oronok Torn-Heart, Duke Balor the IV, Deathlord Tidebane, Chieftain Stormsong, Librarian Theodorus,
Subjugator Halthas Shadecrest, Eldermaw the Primordial, Mycellakos, Lady Drazare, Ighal'for with Mergothid), their summons (Rifttorn
Nether Imps, Eldermaw Crocolisks, Growths of Mycellekos, Theodorus's Sea Elemental), the four Chamber Levers and the secret door (the
instance script), the Bloodstone altar, the Volatile Fungus, the script-less rares and trash (Remains of the Innocent, Arthur Vandris,
the prisoners), the four areatriggers, the objects, the quests that count in the dungeon and the state after a load.

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (literal, for the lab). Sources:

- **C++** = `modules/mod-stormwrought-ruins/src/` (this worktree, tc/sr-sheet at e73fef4a7; the module tree is identical to
  fork/1181dev 85921a006), 1671 lines: `dag` = `boss_dagar_the_glutton.cpp` (64), `oro` = `boss_oronok_torn_heart.cpp` (87), `bal` =
  `boss_duke_balor_iv.cpp` (94), `tid` = `boss_deathlord_tidebane.cpp` (98), `sto` = `boss_chieftain_stormsong.cpp` (95), `the` =
  `boss_librarian_theodorus.cpp` (101), `hal` = `boss_subjugator_halthas_shadecrest.cpp` (87), `eld` =
  `boss_eldermaw_the_primordial.cpp` (80), `dra` = `boss_lady_drazare.cpp` (86), `myc` = `boss_mycellakos.cpp` (105), `igh` =
  `boss_ighalfor.cpp` (442: Ighal'for `:52-386`, Mergothid `:388-420`), `inst` = `instance_stormwrought_ruins.cpp` (143: the map script
  and `go_stormwrought_secret_door`), `spl` = `stormwrought_ruins_spells.cpp` (38: `spell_drazares_embrace`), `hdr` =
  `stormwrought_ruins.h` (105: entries, spells, texts `:74-100`), `ldr` = `mod_stormwrought_ruins_loader.cpp` (46; conf
  `mod-stormwrought-ruins.Enable`, default 1; startup line "[mod-stormwrought-ruins] Stormwrought Ruins's scripts registered from the
  module" (`ldr:45`) or "[mod-stormwrought-ruins] disabled by mod-stormwrought-ruins.Enable -- no script registered" (`ldr:27-29`)).
  Fourteen names: the twelve `boss_*` (one per boss and `boss_mergothid`), `instance_stormwrought_ruins` (map_template 818,
  `u0602:1709`) and `go_stormwrought_secret_door` (the four levers and the door), plus the spell script `spell_drazares_embrace`.
- **rows** = d6 3d7998c15, `sql/d6/stormwrought_ruins_as_rows.sql` (303 lines, cited `rows:<line>`; trt generator
  `scripts/tier2/stormwrought_ruins.py`, 343 lines, cited `gen:<line>`) with `stormwrought_ruins_restore.sql` (34 lines). `ai_name`
  EventAI on the twelve boss entries (`rows:19-30`; **the base has `ai_name` '' on ten of them, 'EventAI' on Ighal'for 62671 and
  Mergothid 62673**), the helper 62731 made faction 40, level 36, `flags_extra | 2` (`rows:31`); conditions 818014 = AND(298, 9938,
  818012, 818013) and 818015 = type 20 (a live 62664 within 100 yd, flags 2) (`rows:33-38`), 818012 / 818013 = type 34 (slots 6 / 7
  = 1) by `INSERT IGNORE` (`rows:40-45`) (the rows package of SR1 box 3, 7037cdef, replaces both by its own 818006 / 818007 = type
  34 (6 / 7, 1, 1) and 818014 = AND(298, 9938, 818006, 818007): D8 closed); 298 = type 34 (4, 1), 9938 = type 34 (5, 1), 8503 = type 34 (8, 1) are base rows
  (`tw_world_conditions.sql:45`); 27 broadcast texts 818062-818088 (`rows:47-77`); 50 EventAI rules (`rows:79-140`) and their steps
  (`rows:142-237`); generic scripts 6266430 (the fungus helper), 6267130 (the channel timeline), 6267131 (an imp's threat copy),
  6267132 (an imp's despawn) (`rows:239-274`); `gameobject_scripts` on the four levers (`rows:276-287`); `instance_data_slot` 818
  slots 4-7 (flags 4, transient) and 8 (flags 1) (`rows:289-302`). On a C++ world the map script, the levers' `GOHello` and all twelve
  boss scripts are found by name, so no rule, generic script or lever script of the package runs there (1.20).
- **Core** (this worktree): `Map.cpp:2003-2006` (a map whose script is not registered runs `GenericInstanceData`),
  `GameObject.cpp:1521-1575` (`GameObject::Use`: `sScriptMgr.OnGameObjectUse` returning true returns before `UseDoorOrButton()` and
  before the `gameobject_scripts`), `GameObject.cpp:1493` (`UseDoorOrButton` returns at once unless the loot state is READY;
  `SwitchDoorOrButton`: closed to ACTIVE 0, or to ALTERNATIVE 2 when `alternative`), `CreatureEventAI.cpp` (HP events truncate the
  percent; OOC_LOS `:789-807`: reaction hostile needs `IsHostileTo` and LOS), `GridNotifiersImpl.h:61-72` (`CallAIMoveLOS` only for a
  unit `IsVisibleForOrDetect`), `Unit.cpp:11649` (`DoResetThreat` = `modifyThreatPercent(-100)`: threat 0, the reference kept),
  `ScriptCommands.cpp:1491` (MODIFY_THREAT 29 with x -100: the same; only x < -100 removes), script `data_flags` 4 (target self), 8
  (abort the script when the cast fails), 16 (skip a missing target); event flags 1 repeat, 8 no cooldown on a failed action,
  `Commands.cpp:17901` (`.debug instancedata`: "Instance data %u set to %u" / "Instance data %u = %u"), `Commands.cpp:10708` (`.npc
  aiinfo`), `Commands.cpp:9749` (`.gobject info`: "GO State: %u"), `Commands.cpp:1380` (`.list threat`: "Threat list for %s:", then
  "%g - <guid string>" per entry), `Spell.cpp:4636-4647` (SMSG_SPELL_START for a non-triggered cast: the wire's `start X by Y`).
- **Same on both sides** (`sql/base` and the core updates `u0513` = 20260513084003, `u0513b` = 20260513233443, `u0517` =
  20260517121832, `u0530` = 20260530203924, `u0602` = 20260602180159, `u0701` = 20260701010422): `creature` (564 spawns on 818, all
  respawn 86400 s; 386 still, 110 random, 68 on paths; no `creature_linking`, no `creature_groups`), `creature_template`,
  `creature_spells`, `script_texts` -1999962..-1999988 (`u0602:1776-1802`, sounds 60586-60636), `gameobject` (26 on 818),
  `gameobject_template`, `areatrigger_teleport` / `_template` 5347, 5348, 5605, 5606 (`u0517:6`, `u0513:31`), `quest_template`
  41787, 41821, 41824, 41833, 41843, `spell_template` (`tw_world_spell_template.sql`).
- **Old cards** = `Stormwrought-Ruins/{_dungeon/a19, _dungeon/a19i3, Drazare/a19h, Drazare/a19hc, _events/a19levers}` (read; section 2; all five retired by `sr_cards.py`; a19levers' flat copy in trt, the last one the Lab cards view showed, removed 2026-11-02 (B351, covered by sr-levers)).

World convention: ONE card per boss or event, the same file run on a C++ world (i1 / i2 / w2: mod-stormwrought-ruins
loaded) and on a rows world (i3 / w1: the module not loaded, the as_rows applied). The world picks the mode; the card neither cleans
nor switches it: no `module load/unload`, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` / `i3` twin. The C++ is the
reference unless proven wrong (A16); a red rows run beside a green C++ run is a rows defect (section 8.2). A premise failure is "nelze
posoudit", not red. Every card lists both of its runs (green once on a C++ world and once on a rows world); every red names the
C++ world and the rows world it came from.

**World proof.** Map 818 has an instance script, so the store read W1 **does** tell the worlds apart here (unlike Hateforge Quarry):
`.debug instancedata 0 1`, then `.debug instancedata 0`. The C++ `SetData` takes only `DATA_SECRET_DOOR_ACTIVATED` (`inst:49-51`) and
`GetData` answers 0 for any other type (`inst:78-84`): `Instance data 0 = 0`. A rows world finds no `instance_stormwrought_ruins`,
runs `GenericInstanceData` (`Map.cpp:2003-2006`), stores the write: `Instance data 0 = 1`. W1 is the rows-only condition the lab
facts ask for. W2 (`.npc aiinfo` at the card's unit) names the class: the module's `boss_<name>AI` on a C++ world, `CreatureEventAI` on
a rows world. W3 rides in the same reply: `AIName: EventAI` where the package is applied, `AIName:  - ` where it is not, at the ten
bosses whose base `ai_name` is ''; at Ighal'for and Mergothid (base 'EventAI') it says nothing.

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes (a shot a person judges), **U** unobservable
(the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

## 1. Inventory

### 1.1 Units (map 818)

| Entry | Name | Lvl, hp (base) | Spawn guid (position) | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 62547 | Dagar the Glutton | 34, 16832 | 2589867 (-5792.15 -4365.89 234.95) | `boss_dagar_the_glutton` | EventAI `rows:83-85` |
| 62548 | Oronok Torn-Heart | 34, 16521 | 2589955 (-5787.08 -4260.17 235.33) | `boss_oronok_torn_heart` | EventAI `rows:86-90` |
| 62549 | Duke Balor the IV | 36, 16302 | 2589868 (-5993.23 -4362.97 237.97), faction 16, aura 22650 | `boss_duke_balor_iv` | EventAI `rows:91-96` |
| 62550 | Deathlord Tidebane | 38, 21438 | 2589870 (-6323.81 -4007.03 223.44) | `boss_deathlord_tidebane` | EventAI `rows:97-101` |
| 62551 | Chieftain Stormsong | 36, 17479 | 2589869 (-6067.96 -4153.16 217.63) | `boss_chieftain_stormsong` | EventAI `rows:102-107` |
| 62552 | Librarian Theodorus | 35, 16432 | 2589993 (-5909.86 -4303.52 249.80), aura 22650 | `boss_librarian_theodorus` | EventAI `rows:108-113` |
| 62652 | Subjugator Halthas Shadecrest | 37, 17809 | 2590842 (-6646.05 -4009.89 283.26) | `boss_subjugator_halthas_shadecrest` | EventAI `rows:114-118` |
| 62661 | Eldermaw the Primordial | 37, 18571 | 2590843 (-5798.46 -3742.97 201.24), a path of 14 points | `boss_eldermaw_the_primordial` | EventAI `rows:119-120` |
| 62664 | Mycellakos | 36, 19703 | 2590841 (-5966.38 -3835.88 211.96), a path of 43 points | `boss_mycellakos` | EventAI `rows:124-125` |
| 62665 | Lady Drazare | 38, 18382 | 2590844 (-5642.78 -3968.76 252.99), a path of 30 points | `boss_lady_drazare` | EventAI `rows:126-129` |
| 62671 | Ighal'for | 38, 11981 | 2590846 (-5494.00 -3968.64 257.97) | `boss_ighalfor` | EventAI `rows:130-137` |
| 62673 | Mergothid | 40, 17514 | none: summoned at the altar at 40 s of the channel | `boss_mergothid` | EventAI `rows:138-140` |
| 62672 | Rifttorn Nether Imp | 38, 1764 | none: three per wave at the altar, TIMED_OR_CORPSE 120 s | EventAI, no rule (C++ steers it) | EventAI `rows:123` (zone pull) |
| 62674 | Eldermaw Crocolisk | 35-36, 3199 | none: two at Eldermaw's half, 60 s | EventAI, no rule (C++ zone pull) | EventAI `rows:121` |
| 62675 | Growth of Mycellekos | 36, 658, unit_flags 33280 | none: two per detonation, 60 s | EventAI, no rule (C++ zone pull) | EventAI `rows:122` |
| 62742 | Enraged Sea Elemental (Theodorus's) | 35, 3732 | none: summoned by 44100 | EventAI, no rule (spell summon) | the same |
| 62731 | the fungus helper | 1, 60 (base); 36 under the package | none: summoned by the rows only (`rows:195`), 20 s | not used | EventAI, generic 6266430 |
| 62670 | Remains of the Innocent | 38, 17393 | 2590845 (-5561.23 -3868.79 251.08) | no script; list 62670 | the same |
| 62730 | Arthur Vandris | 35, 1476, faction 35, aura 22650 | 2591839 | EventAI, no rule | the same |

Trash (all EventAI, no rule in the core): 62532-62546 and 62645-62669 (the largest: Lasher x38, Sorcerer x31, Researcher x30,
Battlemaster x25), the prisoners 62735 Stormreaver Prisoner / 62736 Stormreaver Captive (level 25, faction 35). No `creature_linking` and no `creature_groups` row on 818. The lab worlds
may carry other health than the base: section 6 point 1 reads it per world; every push is in % of `health_max` (`.modify hp` sets
health and max).

### 1.2 Objects and areatriggers

The 26 objects on 818 are:

| Object | Guid (position) | What | Script |
|---|---|---|---|
| 2006138 the secret door | 5025428 (-5561.22 -3933.33 255.59) | type 0 door, flags 48 (NO_INTERACT, NODESPAWN) | `go_stormwrought_secret_door` (returns true: nothing) |
| 2020236 Chamber Lever x4 | 5025429 (-5825.59 -3903.06 260.21), 5025430 (-5779.64 -3882.40 260.06), 5025431 (-5809.67 -3979.68 255.07), 5025432 (-5644.01 -3939.66 253.43) | type 1 button, flags 32, data all 0 (no autoclose) | `go_stormwrought_secret_door` (C++); `gameobject_scripts` 5025429-32 (rows) |
| 223364 Bloodstone (the Nether altar) | 5032815 (-5479.79 -3968.80 259.67) | type 5 | none; the C++ finds it by guid (`inst:36-46`) |
| 2020233 Stormwrought Castle Gate x2 | 5025419 (-6068.09 -4098.55), 5026069 (-6386.89 -3829.02) | type 0, flags 34 (LOCKED, NODESPAWN), lock 1656 | none |
| 2020249 Stormwrought Crystal | 5025895 (-5751.73 -3768.60) | chest, flags 4, lock 43 | none |
| 75296 / 75299 / 75300 chests | 5025514, 5025515, 5025521, 5025522 | chests | none |
| 180322 Ghost Gate x4, 2002563 instance portal x2, 2002676 / 2006627 portcullis doodads (type 5), campfires, a skeleton, braziers | | decoration | section 6 point 7 asks the portals' script |
| 300420 Volatile Fungus | none: summoned for 3 s under Mycellakos | type 6 trap, faction 14, data1 63, data3 44048, data5 1 | none |

| Trigger | Where | Goes to |
|---|---|---|
| 5347 Front Entrance (level 35) | map 0, -8823.1 2903.17 135.49 r3 | 818, -5632.67 -4393.33 249.98 |
| 5348 Front Exit | 818, -5628.88 -4393.19 249.98 r3 | map 0, -8821.21 2900.45 135.49 |
| 5605 Back Entrance | map 0, -9278.35 2995.44 147.0 | 818, -6391.73 -3836.82 218.57 |
| 5606 Back Exit | 818, -6391.57 -3841.45 | map 0, -9283.12 2994.62 147.0 |

### 1.3 The way in and the outside point

`OUTSIDE` = `.go xyz -8821.2 2900.4 135.5 0` (the front exit's landing, Swamp of Sorrows; the old cards' point). `UNBIND` = `.instance
unbind 818` there, answered. `ENTRANCE` = walk into 5347 (trt walk to -8823.1 2903.2 135.5; FALLBACK `.go xyz -5632.7 -4393.3 250.0
818`), mark `in` on the first `seen` of a map-818 unit, and a `.gps` read: premise `Map: 818 (`. `OUTSIDE_BACK` = `.go xyz -9283.1
2994.6 147.0 0`, `ENTRANCE_BACK` = walk into 5605 (-9278.4 2995.4 147.0). The bosses are reached by `.go creature <guid>` (GM on; it
follows a patrol's live spot), then `back_off` (a pick and `{ step_back = 4 }`: One stands about 3.5 yd in front of the spawn, never
on it). The secret door 5025428 is a door: no card hops past it; a card that needs the far side opens it by its four levers (clicks)
and walks through (sr-levers, sr-ighalfor). The two Castle Gates are locked (lock 1656): no card opens them; whether a boss stands
behind one is taken from the first runs' `.gps` (section 7).

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the instance store answers a write | `SetData` only for `DATA_SECRET_DOOR_ACTIVATED`, `GetData(0)` = 0 (`inst:49-51`, `inst:78-84`) | `GenericInstanceData` stores slot 0 | `.debug instancedata 0 1`, the reply waited for, `.debug instancedata 0` waited for (`wait_for` 20 s): premise E `Instance data 0 = 0\|Instance data 0 = 1` in w..w+22 (records the world: 0 C++, 1 rows) | M | world proof | every card |
| W2 | the module at the card's unit | `AIName: <...> (...boss_dagar_the_gluttonAI) ScriptName: boss_dagar_the_glutton` (and the eleven others) | `AIName: EventAI (...CreatureEventAI) ScriptName: boss_...` | `.go creature <guid>`, pick by name, a `.gps` round trip, `.npc aiinfo`, the `AIName: ` reply waited for: premise E `<class>AI\|CreatureEventAI` in w2..w2+22 | M | world proof | every card |
| W3 | whether the world carries the as_rows | `AIName: EventAI` with it, `AIName:  - ` without (ten bosses; 1.20) | `AIName: EventAI` | the same reply: E `AIName: EventAI` in w2..w2+22, recorded, not a premise; not read at Ighal'for (base 'EventAI') | M | world proof | the ten boss cards |
| W4 | the startup line | `ldr:45` "... scripts registered from the module" | `ldr:27-29` "... disabled ..." or no line (module not built in) | none: before any card; section 6 point 3 (the lab reads the log) | M | world proof | none |

## 1.5 Dagar the Glutton (62547), "DG"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DG1 | aggro: "More meat to devour!" | `dag:22-24` | `rows:83`, `rows:146` | E `More meat to devour!` (chat) in p..a+5, mn 1 mx 1 | M | = | sr-dagar |
| DG2 | Consume Flesh 3393 on the victim at 6-8 s, then every 12-16 s (re-timed on CAST_OK) | `dag:17-19`, `dag:39-40` | `rows:85` (flags 9), `rows:148` | E `start 3393 by 62547` in a+5..a+10, mn 1 mx 1; the same in a+17..a+26, mn 1 | M | = | sr-dagar |
| DG3 | death: "The hunger... never ends..." | `dag:27-29` | `rows:84`, `rows:147` | E `The hunger... never ends` (chat) in d..d+4, mn 1 mx 1, with `trtheard` | M | = | sr-dagar |

## 1.6 Oronok Torn-Heart (62548), "OR"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| OR1 | aggro: "Let me tear your heart asunder!" | `oro:26-28` | `rows:86`, `rows:149` | E `Let me tear your heart asunder!` in p..a+5, mn 1 mx 1 | M | = | sr-oronok |
| OR2 | Death and Decay 11433 (2 s cast, a channel) at 1 s, then 22-30 s | `oro:19-23`, `oro:51-52` | `rows:89`, `rows:152` | E `start 11433 by 62548` in p..a+5, mn 1 mx 1; the same in a+22..a+44, mn 1 | M | = | sr-oronok |
| OR3 | Knock Away 10101 on the victim at 8-12 s, then 16-22 s | `oro:43-44` | `rows:88`, `rows:151` | E `start 10101 by 62548` in a+7..a+24, mn 1 (the D&D channel can hold it) | M | = | sr-oronok |
| OR4 | Shadow Bolt 11660 on a random target at 5-8 s, then 7-10 s | `oro:61-62` | `rows:90`, `rows:153` (target 4, 257) | E `start 11660 by 62548` in a+4..a+20, mn 1 | M | = | sr-oronok |
| OR5 | death: "Gul'dan...! Your legacy..." | `oro:31-33` | `rows:87`, `rows:150` | E `Your legacy` in d..d+4, mn 1 mx 1, `trtheard` | M | = | sr-oronok |

## 1.7 Duke Balor the IV (62549), "BA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BA1 | aggro: "Yet again do the forces of darkness seek to lay claim to my throne. Stormwrought will not fall into your hands, fiends!" | `bal:28-30` | `rows:91`, `rows:154` | E `Yet again do the forces of darkness` in p..a+5, mn 1 mx 1 | M | = | sr-balor |
| BA2 | Mind Flay 47386 (a channel) on the victim at 5 s, then 25-30 s | `bal:20-25`, `bal:45-46` | `rows:93`, `rows:156` | E `start 47386 by 62549` in a+4..a+9, mn 1 mx 1 | M | = | sr-balor |
| BA3 | Dark Strike 22574 on the victim at 7-10 s, then 16-22 s | `bal:69-70` | `rows:96`, `rows:159` | E `start 22574 by 62549` in a+6..a+16, mn 1 | M | = | sr-balor |
| BA4 | Wailing Dead 7713 (self) at 10-15 s, then 10-15 s | `bal:61-62` | `rows:95`, `rows:158` | E `start 7713 by 62549` in a+9..a+20, mn 1 | M | = | sr-balor |
| BA5 | Psychic Scream 13704 (self) at 15-20 s, then 15-20 s | `bal:53-54` | `rows:94`, `rows:157` | E `start 13704 by 62549` in a+14..a+27, mn 1 | M | = | sr-balor |
| BA6 | death: "Olivert... Philmore... Old friends..." | `bal:33-35` | `rows:92`, `rows:155` | E `Old friends` in d..d+4, mn 1 mx 1, `trtheard` | M | = | sr-balor |

## 1.8 Deathlord Tidebane (62550), "TB"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TB1 | aggro: "Step forth. Accept the cold embrace of death and drown in its bleakness!" | `tid:26-28` | `rows:97`, `rows:160` | E `Accept the cold embrace of death` in p..a+5, mn 1 mx 1 | M | = | sr-tidebane |
| TB2 | Dark Plague 18270 on a random target at 4-7 s, then 10-14 s | `tid:61-62` | `rows:100`, `rows:163` | E `start 18270 by 62550` in a+3..a+12, mn 1 | M | = | sr-tidebane |
| TB3 | Rain of Fire 11990 (a channel) on a random target at 9-13 s, then 18-24 s | `tid:50-51` | `rows:99`, `rows:162` | E `start 11990 by 62550` in a+8..a+20, mn 1 | M | = | sr-tidebane |
| TB4 | Wail of Souls 17631 (self) at 16-22 s, then 22-30 s, and on CAST_OK "Darkness shall come, and consume you all!" | `tid:70-73` | `rows:101`, `rows:164-165` (data_flags 12: the line only after a cast that took) | E `start 17631 by 62550` in a+15..a+32, mn 1; E `Darkness shall come` in the same window, mn 1 mx 1 | M | = | sr-tidebane |
| TB5 | death: "The waves... they beckon me..." | `tid:31-33` | `rows:98`, `rows:161` | E `they beckon me` in d..d+4, mn 1 mx 1, `trtheard` | M | = | sr-tidebane |

## 1.9 Chieftain Stormsong (62551), "SS"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SS1 | aggro: "The dark sea will swallow your souls!" | `sto:28-30` | `rows:102`, `rows:166` | E `The dark sea will swallow your souls!` in p..a+5, mn 1 mx 1 | M | = | sr-stormsong |
| SS2 | Forked Lightning 20299 (2 s cast) on the victim at 5-8 s, then 11-15 s | `sto:51-52` | `rows:104`, `rows:168` | E `start 20299 by 62551` in a+4..a+12, mn 1 | M | = | sr-stormsong |
| SS3 | Lightning Strike 52422 on the victim at 12-16 s, then 14-20 s | `sto:70-71` | `rows:106`, `rows:170` | E `start 52422 by 62551` in a+11..a+22, mn 1 | M | = | sr-stormsong |
| SS4 | Stun Bomb 16497 (2 s cast) on a random target at 25-30 s, then 25-30 s | `sto:61-62` | `rows:105`, `rows:169` | E `start 16497 by 62551` in a+24..a+34, mn 1 mx 1 | M | = | sr-stormsong |
| SS5 | at half health, once, every threat on his list set to 0 (the units stay on it) | `sto:43-45` (`<= 50.0`, `DoResetThreat`) | `rows:107` (HP 49, flags 0), `rows:171` (command 29, x -100) | `.list threat` at t0 (before the push) and t1 (push+3), a Lua chat hook prints `thr=pos\|zero` from the number on the first entry line: premise E `thr=pos` at t0, E `thr=zero` in t1..t1+4, mn 1 | M | = (D1) | sr-stormsong |
| SS6 | death: "You know so little, whelps..." | `sto:33-35` | `rows:103`, `rows:167` | E `You know so little, whelps` in d..d+4, mn 1 mx 1, `trtheard` | M | = | sr-stormsong |

## 1.10 Librarian Theodorus (62552), "TH"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TH1 | aggro (yell): "I must kindly ask you to leave, the archives are not ready for public viewing!" | `the:28-30` | `rows:108`, `rows:172` | E `the archives are not ready for public viewing` in p..a+5, mn 1 mx 1 | M | = | sr-theodorus |
| TH2 | Cone of Cold 10159 at 1 s, then 15-22 s | `the:54-55` | `rows:110`, `rows:174` | E `start 10159 by 62552` in p..a+5, mn 1 mx 1 | M | = | sr-theodorus |
| TH3 | Frostbolt 8406 (3 s cast) on a random target at 4-6 s, then 6-9 s | `the:64-65` | `rows:111`, `rows:175` | E `start 8406 by 62552` in a+3..a+12, mn 1 | M | = | sr-theodorus |
| TH4 | Blizzard 30093 (a channel) on a random target at 10-14 s, then 16-22 s | `the:75-76` | `rows:112`, `rows:176` | E `start 30093 by 62552` in a+9..a+24, mn 1 | M | = | sr-theodorus |
| TH5 | at half health, once (until it takes): 44100 triggered, then the yell "Behold, my signature attack! The great waves of Balor shall destroy you, once and for all!" | `the:43-47` (`<= 50.0`, line on CAST_OK) | `rows:113` (HP 49, flags 8), `rows:177-178` (data_flags 12) | E `Behold, my signature attack!` in h..h+4, mn 1 mx 1; no `start 44100` (triggered) | M | = (D1) | sr-theodorus |
| TH6 | the Sea Elemental 62742 comes (44100 summons it) and fights | spell data | the same | E `seen 62742 hp` in h..h+4, mn 1; E `attack start by 62742` in h..h+8, mn 1 | M | = | sr-theodorus |
| TH7 | death (yell): "These pages were mine to organize... Such great effort, gone to waste!" | `the:33-35` | `rows:109`, `rows:173` | E `These pages were mine to organize` in d..d+4, mn 1 mx 1, `trtheard` | M | = | sr-theodorus |

## 1.11 Subjugator Halthas Shadecrest (62652), "HS"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HS1 | aggro: "You shall be brought under heel intruder..." | `hal:26-28` | `rows:114`, `rows:179` | E `You shall be brought under heel` in p..a+5, mn 1 mx 1 | M | = | sr-halthas |
| HS2 | Flamestrike 11829 on the victim at 0 s, then 12-16 s | `hal:54-55` | `rows:117`, `rows:183` | E `start 11829 by 62652` in p..a+6, mn 1 mx 1 | M | = | sr-halthas |
| HS3 | Dominate Mind 15859 (2 s cast) on the victim at 12-16 s, then 26-34 s, and on CAST_OK "My will is unbreakable, you shall bend your knee." The charm aura (effect 1, aura 6, base points 24) caps the target level at 25: `Spell::CheckCast` refuses a level-60 victim (SPELL_FAILED_HIGHLEVEL), so it never starts on One or Two (C++ round 1, 9.5) | `hal:43-46` (`DoCastSpellIfCan` answers CAST_OK before `prepare`'s CheckCast: the line comes on the attempt) | `rows:116`, `rows:181-182` (data_flags 8: `TryToCast` returns `prepare`'s result, the line only on a cast that took) | forbid `15859 by 62652` in p..pe; E `My will is unbreakable` in a+11..a+22, mn 1 mx 1 | M | D15 | sr-halthas |
| HS4 | Fear 27641 (self) at 18-24 s, then 24-32 s | `hal:62-63` | `rows:118`, `rows:184` | E `start 27641 by 62652` in a+17..a+30, mn 1 | M | = | sr-halthas |
| HS5 | death: "This cannot be! I was going to change the world!" | `hal:31-33` | `rows:115`, `rows:180` | E `I was going to change the world` in d..d+4, mn 1 mx 1, `trtheard` | M | = | sr-halthas |

## 1.12 Eldermaw the Primordial (62661), "EM"

No lines on either side.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| EM1 | Tail Slap 44041 on a random attacker in melee and LOS at 4-6 s, then 10-12 s (1 s on a failed cast) | `eld:18-20`, `eld:46-56` | `rows:119` (flags 9: at once on a failure), `rows:185` (target 4, 321) | E `start 44041 by 62661` in a+3..a+8, mn 1; the same in a+13..a+20, mn 1 | M | = (D14) | sr-eldermaw |
| EM2 | at half health, once: Call of the Primordial 44043 and Primordial Regeneration 44042, both triggered | `eld:29-44` (`<= 50`) | `rows:120` (HP 49), `rows:186-187` | E `spell 44043 by 62661` in h..h+4, mn 1 mx 1; E `aura+ 62661 44042` in h..h+4, mn 1 | M | = (D1) | sr-eldermaw |
| EM3 | two Eldermaw Crocolisks 62674, 2 yd off at +1 / -1 rad (44043's own summon may add one: section 6 point 8) | `eld:29-44` | `rows:188-189` | E `seen 62674 hp` in h..h+4, mn 2 (no mx) | M | = | sr-eldermaw |
| EM4 | the crocolisks join the fight (zone pull) | `SetInCombatWithZone` | SPAWNED rule `rows:121`, `rows:190` (command 49) | E `attack start by 62674` in h..h+8, mn 1 | M | = | sr-eldermaw |
| EM5 | the crocolisks last 60 s (TIMED_OR_CORPSE) | `eld:29-44` | `rows:188-189` (60000) | none: the card kills them by `gm_kill` before Eldermaw dies; 60 s outlasts the Call window | M | = | none |

## 1.13 Mycellakos (62664), "MY"

No lines on either side. The C++ re-times the fungus at its spawn (`myc:68-77`), the rows' repeat runs from the same event.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MY1 | the Volatile Fungus 300420 at his spot for 3 s, at 8 s | `myc:23-30`, `myc:68-77` | `rows:125` (8 s, then 15-20 s, flags 1), `rows:194` (command 76, 3 s) | E `go+ 300420` in a+7..a+10, mn 1 mx 1 | M | = | sr-mycellakos |
| MY2 | 3 s later the blast 44048 at the kept spot | `myc:43-48` (cast by Mycellakos at x, y, z, triggered) | `rows:195` (the helper 62731, 20 s), `rows:246` (cast by the helper under 818015) | E `spell 44048 by` in a+10..a+14, mn 1 (the caster is not pinned: D4) | M | D4 | sr-mycellakos |
| MY3 | with the blast two Growths 62675 at x+1 / x-1, 60 s | `myc:32-40` | `rows:244-245` | E `seen 62675 hp` in a+10..a+14, mn 2 | M | = | sr-mycellakos |
| MY4 | the Growths join the fight (zone pull) | `myc:38` | `rows:122`, `rows:191` | E `attack start by 62675` in a+10..a+16, mn 1 | M | = | sr-mycellakos |
| MY5 | the fungus again 15-20 s after the first | `myc:76` | `rows:125` | E `go+ 300420` in a+22..a+31, mn 1 | M | = | sr-mycellakos |
| MY6 | Decaying Mold 44050 (self) at 25-30 s, then 25-30 s | `myc:79-84` | `rows:124`, `rows:193` | E `start 44050 by 62664` in a+24..a+32, mn 1 | M | = | sr-mycellakos |
| MY7 | no blast and no Growths when he dies inside the 3 s | his AI stops (`myc:50-52`) | 818015 (a live 62664 within 100 yd) skips `rows:244-246` | the kill at the second `go+ 300420` + 1 (mark `d`): forbid `spell 44048 by` in d..d+6, forbid `seen 62675 hp` in d..d+6 (a `gps_probe` in the window) | M | = (D4) | sr-mycellakos |

## 1.14 Lady Drazare (62665), "DZ"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DZ1 | aggro: "New toys, let's hope you will not break so easily..." | `dra:24-26` | `rows:126`, `rows:196` | E `New toys` in p..a+5, mn 1 mx 1 | M | = | sr-drazare |
| DZ2 | Drazare's Embrace 44053 on a random player at 12-24 s, then 12-24 s | `dra:34-37`, `dra:59-62` | `rows:129`, `rows:200` (target 4, 259) | E `start 44053 by 62665` in a+11..a+26, mn 1 | M | = | sr-drazare |
| DZ3 | Dark Seduction 44051 on a random player at 19-20 s, then 39-58 s, and on success "Share your darkest secrets with me!" | `dra:47-52` | `rows:128`, `rows:198-199` (data_flags 24) | E `start 44051 by 62665` in a+18..a+24, mn 1 mx 1; E `Share your darkest secrets` in the same window, mn 1 mx 1 | M | = | sr-drazare |
| DZ4 | when the Embrace expires, its target casts 44052 (damage, knockback) on itself | `spl:23-31` (`spell_drazares_embrace`, AURA_REMOVE_BY_EXPIRE) | B263's update 20261020152226: `aura_event_script` (44053, EXPIRE) -> generic 9263001 (15 CAST 44052, triggered, TARGET_SELF); `SpellAuras.cpp` runs it only with no aura script, so no double blast on C++ (the first SHEET said **nothing**: a miss, GO-review D2) | `.aura 44053` on One (FALLBACK: a level-60 One resists the boss's, B271), mark `emb`: forbid `spell 44052 by` in emb..emb+6 (a `gps_probe`), E `spell 44052 by player` in emb+6..emb+13, mn 1 | M | = (D2) | sr-drazare |
| DZ5 | death: "Impossible... You... vile..." | `dra:29-31` | `rows:127`, `rows:197` | E `Impossible... You... vile` in d..d+4, mn 1 mx 1, `trtheard` | M | = | sr-drazare |
| DZ6 | the Embrace and the Seduction pick a random player | `CastRandomPlayerSpell` | target 4 with the player flag | none: with One alone the pick cannot be seen | U | = | none |

## 1.15 Ighal'for (62671) and Mergothid (62673), "IG" / "MG"

Ighal'for stands at his altar, the Bloodstone 5032815 (14 yd east of him). Under 25 % he goes home and channels 48 s: imps at 5, 20
and 35 s, his yell at 38 s, Mergothid at 40 s, the release at 48 s. The C++ keeps the timeline in `UpdateChannel` (`igh:319-354`)
and returns before `SelectHostileTarget` while it runs (`igh:356-380`); the rows run it as generic script 6267130 (`rows:247-272`),
every step under 8503 (slot 8 = 1), slot 8 cleared by the evade and death rules.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| IG1 | out of combat, the first player in 80 yd and LOS: "My master prepared me for this moment. Those ignorant to his truth will perish by my hands." (yell), once per reset | `igh:106-115` (`MoveInLineOfSight`, no GM check) | `rows:130` (OOC_LOS hostile, 80 yd, flags 0), `rows:201` | E `My master prepared me for this moment` in dw..su, mn 1 mx 1, with `trtheard` (One walks the door not GM) | M | = (D10) | sr-ighalfor |
| IG2 | aggro (yell): "Your intrusion ends here!" | `igh:101-104` | `rows:131`, `rows:202` | E `Your intrusion ends here!` in p..a+5, mn 1 mx 1 | M | = | sr-ighalfor |
| IG3 | Flamestrike 8423 (a cast) on a random target at 7 s, then 24 s | `igh:79-99`, `igh:356-380` | `rows:133` (inverse phase 2), `rows:204` | E `start 8423 by 62671` in a+6..a+12, mn 1 mx 1 | M | = | sr-ighalfor |
| IG4 | Death Coil 6789 on a random target at 12 s, then 22 s | the same | `rows:132`, `rows:203` | E `start 6789 by 62671` in a+11..a+17, mn 1 mx 1 | M | = | sr-ighalfor |
| IG5 | Curse of Agony 11712 on a random target at 18 s, then 26 s | the same | `rows:134`, `rows:205` | E `start 11712 by 62671` in a+17..a+25, mn 1 mx 1 | M | = | sr-ighalfor |
| IG6 | under 25 %, once: unattackable, the yell "Enough! The Bloodstone is ready; savor the last fleeting moments of your life!" | `igh:187-199` (`HealthBelowPct(25)`) | `rows:135` (HP 24), `rows:206-210` | E `The Bloodstone is ready` in h..h+4, mn 1 mx 1 (mark `chan` by `wait_for`); Lua at chan+2 `att=0\|1` from `UnitCanAttack('player','target')`: E `att=0` | M | = (D1) | sr-ighalfor |
| IG7 | he channels Blackfathom Channeling 8734 (triggered, self), facing the altar | `igh:201-221` | `rows:212-213` (phase 1) | E `spell 8734 by 62671` in h..h+4, mn 1 | M | = | sr-ighalfor |
| IG8 | he goes home first (a near teleport to his spawn) | `igh:187-199` (`NearTeleportTo` home) | `rows:211` (command 6 to -5494.0 -3968.64 257.97) | One drags him 15 yd west before the push (mark `mv`, premise `near=yes`); Lua at chan+2: E `near=no` (`CheckInteractDistance('target', 3)`, 10 yd) | M | = | sr-ighalfor |
| IG9 | three Rifttorn Nether Imps at 5, 20 and 35 s at the altar, each with his threat list, then at his top threat | `igh:237-258` (needs the altar, `igh:229-235`), `igh:10-30` (threat <= 0 becomes 1) | `rows:247-255` (fixed points, 120 s), `rows:273` (command 99), `rows:123` (zone pull) | E `seen 62672 hp` in chan+4..chan+9, mn 3; in chan+19..chan+24, mn 6; in chan+34..chan+39, mn 9 (counted from chan); E `attack start by 62672` in chan+5..chan+10, mn 1 | M | = (D5, D13) | sr-ighalfor |
| IG10 | at 38 s the yell "Great Mergothid, lay your eyes upon this feast of souls!" | `igh:319-354` | `rows:256` | E `Great Mergothid, lay your eyes upon this feast of souls` in chan+36..chan+41, mn 1 mx 1 | M | = | sr-ighalfor |
| IG11 | at 40 s Mergothid at the altar, unattackable and passive | `igh:260-272` (`GetMap()->SummonCreature`, DEAD_DESPAWN) | `rows:257` (type 7), `rows:138`, `rows:232-235` | E `seen 62673 hp` in chan+38..chan+43, mn 1 mx 1; forbid `attack start by 62673` in chan+39..chan+46 (a `gps_probe`) | M | = (D11) | sr-ighalfor |
| IG12 | at 48 s the release: Ighal'for attackable, at his top threat; Mergothid: "Too soon, incessant weakling. Your pathetic soul will be the compensation for your failure." (yell), attackable, Ighal'for's threat list, attacks | `igh:274-290` | `rows:258-272` (with zone pulls, D5) | E `Too soon, incessant weakling` in chan+46..chan+52, mn 1 mx 1 (mark `rel`); E `attack start by 62673` in rel..rel+6, mn 1; E `attack start by 62671` in rel..rel+6, mn 1 | M | = (D5) | sr-ighalfor |
| IG13 | his spells wait through the channel and come again after it | `igh:356-380` (no spell while channelling; the timers paused) | inverse phase 2 on `rows:132-134` (the timers run; one due fires at the release) | forbid `start 8423 by 62671\|start 6789 by 62671\|start 11712 by 62671` in chan+1..chan+46 (a `gps_probe`); E the same in rel..rel+27, mn 1 | M | = (D6) | sr-ighalfor |
| IG14 | the channel goes on to its end through a wipe | `igh:356-380` (no `SelectHostileTarget` in the channel: no evade) | the core may evade him (empty list); the evade rule clears slot 8 and every later step is skipped | One `.gm on` at chan+42 (mark `w`); Lua at w+3 `ihp=low\|full` (his health): E `ihp=low`; E `Too soon, incessant weakling` in chan+46..chan+52, mn 1 | M | D3 | sr-ighalfor-wipe |
| IG15 | his evade ends the channel and despawns the imps | `igh:138-143`, `igh:304-317` | `rows:136`, `rows:216-223` (imps within 100 yd) | Lua at chan+58: E `ihp=full`; a fresh view (`.go xyz` 70 yd off and back, SETUP, mark `v`): forbid `seen 62672 hp` without `hp 0/` in v..v+5 | M | = | sr-ighalfor-wipe |
| IG16 | his death despawns the imps | `igh:133-136` | `rows:137`, `rows:224-231` | after his kill (`d2`), a fresh view (mark `v`): forbid `seen 62672 hp` without `hp 0/` in v..v+5 | M | = | sr-ighalfor |
| IG17 | Mergothid is not his: an evade or a death leaves him (and a re-pull makes a second) | `igh:260-272` (not in `m_vSummons`), `igh:304-317` | the evade / death steps despawn imps only; before 48 s he stays unattackable and passive | after the evade, Lua (TargetByName 'Mergothid', alive?) `merg=alive\|none`: E `merg=none` in v..v+6 (red on both until SR2 item 1) | M | = | sr-ighalfor-wipe |
| IG18 | no imps and no Mergothid when the altar is not found | `igh:229-272` | fixed points, no altar needed | none: the altar always spawns; a card cannot remove it | U | D13 | none |
| MG1 | Mergothid under 50 %, once: "More souls to feast upon!" (yell) | `igh:388-420` (`HealthBelowPct(50)` before `SelectHostileTarget`) | `rows:139` (HP 49), `rows:236` | E `More souls to feast upon!` in mh..mh+4, mn 1 mx 1 | M | = (D1) | sr-ighalfor |
| MG2 | Mergothid's death: "The nether, calls yet again!" (yell) | `igh:388-420` | `rows:140`, `rows:237` | E `The nether, calls yet again!` in md..md+4, mn 1 mx 1, `trtheard` | M | = | sr-ighalfor |
| MG3 | Mergothid casts nothing (melee only) | `igh:388-420` | no cast rule | none: a forbid on any `start X by 62673` adds nothing the IG12 attack read misses | M | = | none |

## 1.16 The Chamber Levers and the secret door, "LV"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LV1 | a lever clicked moves | `inst:105-126` (`UseDoorOrButton(0, true)` unless ACTIVE, then `SetData`, return true) | `GameObject::Use` default (`UseDoorOrButton()`), then `rows:280-287` (slot 4-7 = 1) | `{ click = { object = <guid> } }` (One not GM), `.gobject info <guid>` (mark `liN`): forbid `GO State: 1` in liN..liN+3 (a `gps_probe`) | M | = | sr-levers |
| LV2 | the lever's own state | 2 (ALTERNATIVE) | 0 (ACTIVE): no SET_GO_STATE on the lever | E `GO State: 2` in liN..liN+3, mn 1 (written to the C++; red on the rows) | M | D7 | sr-levers |
| LV3 | three levers leave the door shut | `inst:69-74` (all four needed) | 818014 (slots 4-7) on `rows:281-287` | `.gobject info 5025428` (mark `dg3`): E `GO State: 1` in dg3..dg3+3, mn 1 | M | = | sr-levers |
| LV4 | the fourth lever opens the door (ALTERNATIVE 2), in any order | `inst:69-74` (`pDoor->UseDoorOrButton(0, true)`) | `rows:281-287` (SET_GO_STATE 2 on 5025428 under 818014) | baseline `dg0`: premise E `GO State: 1`; `dg4`: E `GO State: 2`, mn 1; forbid `GO State: 1` in dg4..dg4+3 | M | = | sr-levers |
| LV5 | a player walks through the open door | GO state 2: no collision | the same | walk_to a point 8 yd past the door from 8 yd before it (points from the first run, section 7), `reached` premise-free: E `reached` (trt.log) in t..t+15, mn 1, then `.gps` | M | = | sr-levers |
| LV6 | a lever clicked again changes nothing | `UseDoorOrButton` returns (not READY); `SetData` again | the scripts run again (slot 1 again, door 2 again) | a second click on 5025432 (mark `rc`), `.gobject info` of the lever and the door: forbid `GO State: 1` in rc..rc+6 | M | = | sr-levers |
| LV7 | the door itself cannot be clicked | flags 48 (NO_INTERACT); `GOHello` returns true | NO_INTERACT | none: the client offers no click | M | = | none |

## 1.17 The zone pull, "ZP", and the state after a load, "L"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ZP1 | a boss pulled does not pull the instance's players | no `SetInCombatWithZone` on any boss (only on the summons) | no zone rule on any boss (only the summons, and D5) | none: neither side has one | M | = | none |
| L1 | the state after a load | no `Save` / `Load` (`inst:1-131`): the levers and the door are forgotten | slots 4-7 transient (flags 4); slot 8 flags 1 | none: an instance reload is not part of a run; the levers and the door come back closed on both (GO states are not saved) | M | = | none |

## 1.18 Quests, trash, areatriggers and objects ("Q", "T", "X")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | Ighal'for's and Mergothid's kills count for 41787 "Heart of Darkness" (62671 x1, 62673 x1, races 0) | base | the same | `.quest add 41787` after a self pick (FALLBACK; the giver in section 6 point 13), Lua `GetQuestLogLeaderBoard` after both kills, waited for: E `slain: 1/1` (lua) in d2..d2+10, mn 2 | M | = | sr-ighalfor |
| Q2 | 41821 Innocence Lost (62670), 41824 Mycellakos, 41833 It Can't Rain All the Time (62547, 62548, 62671), 41843 Assassin In Training (62548, 62551) | base | the same | none: the same core path as Q1 | M | = | none |
| Q3 | the bosses' and chests' loot | base, `loot_id` per template | the same | none: data; a `loot_id` with no rows writes a console red on a kill (B348 / B349), FERR shows it, section 6 point 5 lists it | M | = | none |
| T1 | Remains of the Innocent 62670: list 62670 (21070 Noxious Cloud every 18-20 s, 6907 Diseased Slime on a random target from 3 s), no script | base | the same | none: base, the same on both worlds | M | = | none |
| T2 | Arthur Vandris 62730 and the prisoners 62735 / 62736 (faction 35, no rule) | base | the same | none: base | M | = | none |
| T3 | the trash: EventAI with no rule, spell lists (section 6 point 14) | base | the same | none: base | M | = | none |
| T4 | 68 spawns on paths (Mycellakos 43 points, Drazare 30, Eldermaw 14, and trash), 110 random | base | the same | none: `.go creature` follows the live spot, `back_off` after it | M | = | none |
| T5 | the lab worlds' template health | data per world | the same | none: section 6 point 1; the pushes are in % of `health_max` | M | = | none |
| T6 | the helper 62731's template under the package (faction 40, level 36, `flags_extra` 2) | unchanged on a world without the package | changed for every user of the entry | none: section 6 point 16 (D12) | M | D12 | none |
| X1 | the front entrance 5347 takes a level-35 player into 818 | base (1.2) | the same | `ENTRANCE` walked in every Setup but sr-tidebane's: premise `seen` of a map-818 unit within 15 s, the `.gps` premise `Map: 818 (` | M | = | every card |
| X2 | the front exit 5348 takes him out to Swamp of Sorrows | base | the same | sr-dagar walks into it (mark `out`): E `Map: 0 (` (`.gps`) in out..out+15 | M | = | sr-dagar |
| X3 | the back entrance 5605 | base | the same | sr-tidebane's Setup: `OUTSIDE_BACK`, `ENTRANCE_BACK`: premise `Map: 818 (` | M | = | sr-tidebane |
| X4 | the back exit 5606 | base | the same | sr-tidebane walks into it (mark `out`): E `Map: 0 (` in out..out+15 | M | = | sr-tidebane |
| X5 | the two Castle Gates are locked (lock 1656) | base | the same | none: no script; the key is not known (section 7) | M | = | none |
| X6 | the chests, the Crystal, the portals, the Ghost Gates, the doodads | base | the same | none: nothing scripted by this module; section 6 point 7 lists them per world | M | = | none |
| X7 | the Bloodstone altar 5032815 the C++ looks up | `inst:36-46`, `igh:229-235` | not needed | none beyond IG9 (the imps come at the altar on both) | M | = | none |

## 1.19 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | the half and quarter boundaries | `GetHealthPercent() <= 50.0` (Stormsong, Theodorus, Eldermaw), `HealthBelowPct(25)` / `(50)` (Ighal'for, Mergothid) | HP param1 49 / 24 on the truncated percent | none: they differ only at exactly 50.0 %; the cards push to 45 % and 22 % | nobody |
| D2 | Drazare's Embrace expiring | the target casts 44052 on itself (`spl:23-31`) | the same through B263's `aura_event_script` (44053, EXPIRE) -> generic 9263001 (update 20261020152226); this SHEET first read "no rows equivalent", a miss: 230 did not read `aura_event_script`, a19h passed on i3 (i3-20261021-145315) | none (SR2 item 6 withdrawn; GO-review of sr-rows) | sr-drazare DZ4 (green on both) |
| D3 | a wipe in the 48 s channel | no evade until the release (`igh:356-380`); imps, Mergothid and the release still come | the core may evade him; 6267107 clears slot 8 and the rest of 6267130 is skipped (`rows:13` says so) | **rows difference, low** (SR2 items 2 and 8: decide the side) | sr-ighalfor-wipe IG14 (red on the rows world) |
| D4 | the Mycellakos blast's caster, and a blast after his evade in the 3 s | Mycellakos (`myc:43-48`); his `Reset` drops a pending blast | the helper 62731 (`by 62731` on the wire); after an evade in the 3 s the blast still goes (`rows:15-16`) | none / low: no matcher pins the caster; an evade in the 3 s is not played | nobody |
| D5 | zone pulls on the imps and at the release | the imps take his threat list only; at the release `AttackStart` and a threat copy | the imps (`rows:123`), Ighal'for and Mergothid at the release (`rows:264`, `rows:270`) pull every player of the map | low: a player outside the fight (at the entrance) is pulled on the rows; with One alone the same | nobody |
| D6 | his timers in the channel | paused | they run; one due fires at the release | none: IG13 reads any of the three in rel..rel+27 | IG13 |
| D7 | the lever's own state | 2 (`UseDoorOrButton(0, true)`) | 0 (default use) | **rows defect, low** (SR2 item 7): add SET_GO_STATE 2 on the lever | sr-levers LV2 (red on the rows world) |
| D8 | the condition entries | none | the line's 818014 read base 298 / 9938 and 818012 / 818013 written by `INSERT IGNORE` ("whichever comes first", `rows:40`); the rows package (7037cdef) writes its own 818006 / 818007 = (34, 6 / 7, 1, 1) and 818014 = AND(298, 9938, 818006, 818007); 8503 is a base row | **closed** by the rows package (SR2 item 11): SR no longer reads 818012 / 818013, their other readers keep them | sr-levers LV4 |
| D9 | the restore writes `script_name` and `flags_extra` | | `stormwrought_ruins_restore.sql` sets them on the twelve entries, though the as_rows changed only `ai_name` (base `flags_extra` 0 on all) | **restore note** (as HQ D11): put back `ai_name` only | nobody |
| D10 | the temple line toward a GM | `MoveInLineOfSight` with no GM check, only the core's visibility gate | OOC_LOS hostile reaction and the same visibility gate | possible, low: the card takes the line with One not GM | IG1 |
| D11 | Mergothid's summoner and his despawn | the map (`GetMap()->SummonCreature`); SR2 item 1 (2aae0af51) keeps his guid and despawns it in `DespawnSummons` on evade, and on death before the release | Ighal'for (generic 6267130, type 7); 6267107 / 6267108 start generic 6267133 (DESPAWN of every 62673 within 100 yd; 7037cdef), 8503 on death | low: the rows despawn every 62673 within 100 yd of Ighal'for, the C++ its tracked guid at any distance; the altar spawn is well inside 100 yd (GO-review of sr-rows) | IG17 |
| D12 | the helper 62731's template | unchanged on a world without the package | faction 40, level 36, `flags_extra` 2 for every user of 62731 | data risk: section 6 point 16 (a C++ world that carries the package changes it too) | nobody |
| D13 | where the imps and Mergothid come | at the altar GO's offsets (no altar, none) | fixed points at the altar | none while the altar spawns | IG9 |
| D14 | Tail Slap's retry after a failed cast | 1 s (`eld:46-56`) | at once (event flags 8) | none | EM1 |
| D15 | Halthas's Dominate Mind line on a failed cast | `DoCastSpellIfCan` answers CAST_OK after `CastSpell` whatever `prepare`'s CheckCast says: "My will is unbreakable..." comes on every attempt, also on SPELL_FAILED_HIGHLEVEL (`hal:43-46`) | `TryToCast` returns `prepare`'s result; data_flags 8 aborts the line (`rows:181-182`): no line on a failed cast | **module defect, low** (SR2 item 12): the line belongs to a cast that took; at level 60 none ever takes (HS3) | sr-halthas HS3 (red on the rows world) |

Equal by construction: every line (the C++ `DoScriptText` of a `script_texts` row -1999962..-1999988, the rows' broadcast text with the
same text, chat type and sound), every timer and spell of the eleven bosses (cast steps with data_flags 8 abort the line after a failed
cast, the C++ CAST_OK; but D15: `DoCastSpellIfCan`'s CAST_OK comes before CheckCast), Stormsong's threat wipe (both set 0 and keep the reference), Theodorus's elemental, Eldermaw's call, the
fungus, its blast and Growths (but D4), Drazare's casts, Ighal'for's temple line, aggro, channel, imps, Mergothid, release and evade,
the door's condition on all four levers, the quests, the areatriggers and the script-less units.

## 1.20 Under the loaded module (what the as_rows state adds on a C++ world)

Nothing of the package runs but three rules. All twelve entries carry a `script_name` the module registers, so they run their C++ and never their
rules (`rows:79-140`). The three script-less adds 62672 (imp), 62674 (crocolisk), 62675 (Growth) carry EventAI and no `script_name`:
their SPAWNED rules 6267201 / 6267401 / 6267501 (step 49 SET_IN_COMBAT_WITH_ZONE) run on a C++ world too. For the crocolisks and the
Growths that repeats the C++'s own `SetInCombatWithZone()` (`eld:42`, `myc:39`); for the imps it is D5 on a C++ world (SR2 copies only
the threat, `igh:276`). The restore of SR1 box 3 (GO-review finding 1) deletes the three rules; until it is applied on i1 / i2 / w2,
an imp card there does not read C++ parity. The C++ round 1 reds (9.5) do not come from them. Of the rest, the broadcast texts, the conditions and the generic scripts are reached only from those rules. The map runs
`instance_stormwrought_ruins`, so slots 4-8 are never written. The levers' `GOHello` returns true, so `GameObject::Use` returns before
`gameobject_scripts` (`GameObject.cpp:1521-1575`): `rows:276-287` never run. The traces are W3 (`AIName: EventAI` at the ten bosses)
and D12 (62731's template).

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a19 (124 lines, `_dungeon`; module unload, rows legs, module load, C++ legs) | Krok 2: Ighal'for's channel under 24 % by `.damage` 7000 then 400 steps (mark `chan`), the imps hit, Ighal'for and Mergothid attack after chan+50; Krok 3: Eldermaw by `.cometome`, `.damage 9500` under half, the crocolisks attack; Krok 4: loaded, the same plus "The Bloodstone is ready" mn 1 mx 1 and `seen 62673 hp` mx 1; Krok 1 / 5 (levers) left out; TC43 control | partly: `module unload/load` (no longer allowed), no world proof, the hop onto the spawn, `.cometome` (a GM pull), the lines and the release not read on the rows leg | **rewritten** into sr-ighalfor (IG6-IG12, IG16, MG1, MG2) and sr-eldermaw (EM1-EM4) |
| a19i3 (97 lines, the rows twin on i3) | a19's legs without the module lines | yes for its world; the twin form is gone | **removed**: sr-ighalfor and sr-eldermaw run on both worlds |
| a19h (92 lines, `Drazare`, rows) | Krok 1: `spell 44053 by 62665` (a level-60 One resists 44053 / 44051, B271); Krok 2: FALLBACK `.aura 44053` on One, forbid 44052 in emb2..+6, E `spell 44052 by player` in emb2+6..+13 | yes: the cleanest read of D2 | **rewritten** into sr-drazare (DZ4 kept, with a world proof and the boss's own fight) |
| a19hc (91 lines, the C++ twin; control `mod_stormwrought_ruins` in aiinfo) | the same | the same | **removed**: sr-drazare runs on both worlds |
| a19levers (130 lines, `_events`; Krok 1 unloaded, Krok 5 loaded) | `.gobject info` GO State: the door 1 at the start and after three levers, 2 after four; the levers not 1; a shot by eyes | yes for the states; the module switch is gone, the levers' own 2 vs 0 (D7) only forbidden, the walk through by eyes | **rewritten** into sr-levers (LV1-LV6; the eyes shot replaced by a walk and `reached`); its flat copy in trt removed 2026-11-02 (B351, covered by sr-levers) |

Rewritten 3 (a19 into sr-ighalfor and sr-eldermaw, a19h into sr-drazare, a19levers into sr-levers), removed 2 (the twins a19i3 and
a19hc), none kept and none outside the plan. `sr_cards.py`'s `retire()` deletes `Stormwrought-Ruins/_dungeon/a19`,
`Stormwrought-Ruins/_dungeon/a19i3`, `Stormwrought-Ruins/Drazare/a19h`, `Stormwrought-Ruins/Drazare/a19hc` and
`Stormwrought-Ruins/_events/a19levers`, and their entries in `test-cases/MAP.tsv` (today lines 519-523: a19h, a19hc, a19, a19i3,
a19levers) and `test-cases/INDEX.md` (today lines 67-71: a19, a19h, a19hc, a19i3, a19levers), matched by id, not by line number; the
empty `_dungeon`, `_events` and `Drazare` folders go with them.

## 3. Gap classes (every E and U line)

- **E** (0): none. a19levers' eyes shot of the door is a walk and `reached` (LV5) here.
- **U** (2): DZ6 (the random player pick with one player), IG18 (an absent altar cannot be made).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), a level 60 warrior, `.god on` in the Setup, for every card but sr-halthas. The bosses are
level 34-40: after the pull One stops attacking (`StopAttack()` in Lua) and stands in melee, so the windows are not cut short by his
swing; with One the only unit on its list the boss keeps him and casts at him. The spells are read on the wire (`start X by Y`, sent
for a non-triggered cast whether it lands or not); what a spell does to One is not read, except Drazare's Embrace (DZ4). Fears (Balor's
Psychic Scream, Halthas's Fear) move One: no distance read sits in their windows.

sr-halthas: `party = ["One", "Two"]`, `group = true`, `companion = [{ name = "Two", role = "tank" }]`, Two the immortal bot on the
list as the second unit (Dominate Mind on the only unit of a list empties it, B61). Dragonmaw Retreat's bot recipe (R4 / R7 / R8): Two
stays offline in Stormwind until the pull (`.bot add` makes the bot follow One, and an online bot pulls the boss early); `.bot add Two`
is the first action after mark `p`, then the pull, the invite, revive, `.bot role Two tank`, a near wait, and the group premise in the
Fight step. One drops GM out of Two's reach (a bot is frozen while its master is GM).

GM only for the setup and the reads (`.gm on/off`, `.god on`, `.instance unbind 818`, `.go creature|object|xyz`, `.damage`, `.aura`,
`.quest add`, `.npc aiinfo`, `.gobject info`, `.list threat`, `.debug instancedata`, `.gps`), each that stands in for a player act
marked `# FALLBACK`.

## 5. Card plan (13 cards)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| sr-dagar | `Dagar` | i2 (or i1 / w2) | i3 (or w1) | Setup; Fight; Death; Out | W1-W3, DG1-DG3, X1, X2 | 130 s |
| sr-oronok | `Oronok` | i2 | i3 | Setup; Fight; Death | W1-W3, OR1-OR5, X1 | 130 s |
| sr-balor | `Balor` | i2 | i3 | Setup; Fight; Death | W1-W3, BA1-BA6, X1 | 110 s |
| sr-tidebane | `Tidebane` | i2 | i3 | Setup (back entrance); Fight; Death; Out (back exit) | W1-W3, TB1-TB5, X3, X4 | 140 s |
| sr-stormsong | `Stormsong` | i2 | i3 | Setup; Fight; Wipe; Death | W1-W3, SS1-SS6, X1 | 140 s |
| sr-theodorus | `Theodorus` | i2 | i3 | Setup; Fight; Wave; Death | W1-W3, TH1-TH7, X1 | 130 s |
| sr-halthas | `Halthas` | i2 | i3 | Setup; Fight; Death | W1-W3, HS1-HS5, X1 | 160 s |
| sr-eldermaw | `Eldermaw` | i2 | i3 | Setup; Fight; Call; Death | W1-W3, EM1-EM4, X1 | 110 s |
| sr-mycellakos | `Mycellakos` | i2 | i3 | Setup; Fight; Death | W1-W3, MY1-MY7, X1 | 120 s |
| sr-drazare | `Drazare` | i2 | i3 | Setup; Fight; Embrace; Death | W1-W3, DZ1-DZ5, X1 | 140 s |
| sr-levers | `_events` | i2 | i3 | Setup; Levers; Through | W1, W2 (Drazare), LV1-LV6, X1 | 160 s |
| sr-ighalfor | `Ighalfor` | i2 | i3 | Setup (levers, door); Fight; Channel; Release; Mergothid; Death | W1, W2, IG1-IG13, IG16, MG1, MG2, Q1, X1 | 320 s |
| sr-ighalfor-wipe | `Ighalfor` | i2 | i3 | Setup (levers, door); Fight; Channel; Wipe | W1, W2, IG14, IG15, IG17, X1 | 220 s |

Thirteen cards, none built. Every card runs on both worlds and is written to the C++. Expected reds: on the rows world sr-halthas HS3's line
(D15; sr-drazare DZ4 is not: D2 was a SHEET miss), sr-levers LV2 (D7) and sr-ighalfor-wipe IG14 (D3: `ihp=low` and the release line); on both worlds sr-ighalfor-wipe IG17
(`merg=none`, SR2 item 1: the card reads today's behaviour against the intent and flips with the fix; its quote says so). On any world
a kill can write a loot console red into FERR (B348 / B349, section 6 point 5): that red names the `loot_id`, not the card's mechanic.

### 5.1 Card spec for `sr_cards.py`

Write `test-cases/Stormwrought-Ruins/sr_cards.py` on the pattern of `Dragonmaw-Retreat/dr_cards.py` and `Hateforge-Quarry/hq_cards.py`
(`jstr` ... `render`, `write_card`, `update_map`, `pick`, `pick_alive`, `gm_kill`, `hp_to`, `new_instance`, `lab_proof`, `pull_loops`,
`engage_at_spawn`, `back_off`, `gps_probe`, `esc`, `trtq`, `trtal`, `trtheard`, `FERR`, `retire`). `OUTSIDE`, `UNBIND`, `ENTRANCE`,
`OUTSIDE_BACK`, `ENTRANCE_BACK` as in 1.3, and `LEVERS` (below). Each card's `[card]`: `dungeon = "Stormwrought Ruins"`, `suites =
["Stormwrought Ruins"]`, `covers = ["modules/mod-stormwrought-ruins/"]`, `depends` = the module, `rows:StormwroughtRuins`,
`trt:crates/trt/`; a header comment naming its C++ run and its rows run (5). Quotes cite the row ids. English text. `retire()` removes
the five old cards and their MAP / INDEX lines (section 2).

Rules every card keeps (Dragonmaw Retreat's 5.1 and its 9.1 / 9.2 findings folded in):
- **Setup premises, said, with room.** Every Setup states its premises as `premise=True` checks: the unbind answered from outside (a
  new instance), `Map: 818 (` after the walk in, W1 (either value), W2 (either class), the boss's `seen <entry> hp` at the hop. W1 and
  W2 wait for their replies (`wait_for` 20 s) in 22 s windows; the `seen` premises run to the Setup's end mark `su`. `lab_proof` puts
  a `.gps` round trip between the pick and `.npc aiinfo`. A premise failure is "nelze posoudit".
- **Matchers fit both modes.** A chat clause holds the literal text both the C++ (`script_texts`) and the rows' broadcast carry (1.5
  to 1.15 quote them); a non-triggered spell is `start X by Y` (a once-only one counted `mx 1`); a triggered one (44043, 44048, 44052,
  8734) is `spell X by Y` or its aura, never `start`; an aura line is unit first, `aura+ <entry> <spell>`; the `.gps` matcher is `Map:
  818 (` / `Map: 0 (`. The W2 matchers are class substrings: `typeid` names differ between MSVC and gcc around them. A unit gone after a
  despawn is read on a fresh view with `without = "hp 0/"`: a corpse also matches `seen X hp 0/`.
- **Windows inside their step.** The judge cuts a check's window at the end of the step that owns its `after` mark: every hold is sized
  so the window ends inside the step (Fight holds to a+N+2 for a read to a+N). A forbid (chat, combat or wire) gets a `gps_probe`
  before its window's end, so its window holds a chat line and the silence is readable. After a channel (Oronok's Death and Decay,
  Balor's Mind Flay, Tidebane's Rain of Fire, Theodorus's Blizzard) the next cast can slip: the windows in 1.5-1.15 carry that slack.
- **A line that can come before its window opens** (a death line racing the kill's mark, an aggro line racing `a`, the temple line
  racing the walk) is read from chat memory too: `trtheard('<text>')` at the step's end, E `heard=1`. Every aggro window starts at `p`.
- **The pull near the spawn, never on it.** One hops `.go creature <guid>` (GM on), `back_off` (a pick and `{ step_back = 4 }`: about
  3.5 yd in front of the spawn), `.gm off`, targets the boss and holds melee (`engage_at_spawn`: mark `p` before, `a` on the first
  `attack start by <entry>` by `wait_for`; `pull_loops` with the GM hit `.damage 1 1 585` after 10 s as the FALLBACK), then
  `StopAttack()`. A GM is off threat lists: nothing is pulled or read for combat while GM is on.
- **Pushes and kills.** `hp_to <n>` (FALLBACK, a GM `.damage` to n % of `health_max`; the template health from section 6 point 1)
  after the windows before it, mark on its reply. A boss's death is a gated kill (`until` on `UnitName('target')`, `.damage
  <health_max> 1 585`, FALLBACK) after its windows, mark `d`. Summons the card does not read die by `gm_kill` (FALLBACK). Trash near a
  hop dies by `gm_kill` in the Setup. `.respawn` is never used.
- **Names.** trt replaces the whole words One / Two / Three in every card string; no Stormwrought unit name carries one, but every
  by-name pick goes through `esc` all the same (Ighal'for's apostrophe included).
- **The door.** No `.go` past the secret door. `LEVERS` = for each lever 5025429, 5025430, 5025431, 5025432: `.go object <guid>`
  (SETUP, GM on), `.gm off`, `{ click = { object = <guid> } }`, wait 3; then `.go object 5025428` short of the door (the near side,
  SETUP) and a walk through it (mark `dw`). sr-levers reads the states; sr-ighalfor and sr-ighalfor-wipe only click, with a premise
  `.gobject info 5025428` E `GO State: 2` before the walk.
- FERR from Setup in every card; `.god on`: One never dies. Thirteen cards make thirteen new instances: at most 5 an hour per account.

**sr-dagar** (W1-W3, DG1-DG3, X1, X2), timeout 260.
- Setup: `OUTSIDE`, `UNBIND`, `ENTRANCE` (mark `in`), W1, `.go creature 2589867` (SETUP), W2 at Dagar, `seen 62547 hp` premise,
  `trtheard` armed, `back_off`, mark `su`.
- "Fight": `engage_at_spawn` (marks `p`, `a`), `StopAttack()`, hold to a+28. Checks: DG1, DG2.
- "Death": a gated kill (mark `d`), `trtheard('The hunger... never ends')`. Check: DG3.
- "Out": `.go xyz -5634.9 -4393.3 250.0 818` (SETUP, 6 yd short of the exit), walk into 5348 (mark `out`), `gps_probe`. Check: X2.

**sr-oronok** (W1-W3, OR1-OR5, X1), timeout 260. Setup (hop 2589955, `back_off`), "Fight" (engage, `StopAttack()`, hold to a+46:
OR1-OR4), "Death" (gated kill, OR5).

**sr-balor** (W1-W3, BA1-BA6, X1), timeout 240. Setup (hop 2589868, `back_off`), "Fight" (hold to a+29: BA1-BA5; Psychic Scream moves
One, he walks back by `{ walk_to = target }` after a fear, no read in between), "Death" (BA6).

**sr-tidebane** (W1-W3, TB1-TB5, X3, X4), timeout 280. Setup: `OUTSIDE_BACK`, `UNBIND`, `ENTRANCE_BACK` (premise `Map: 818 (`, X3),
W1, hop 2589870, W2, `back_off`. "Fight" (hold to a+34: TB1-TB4). "Death" (TB5). "Out": `.go xyz -6391.6 -3835.5 218.6 818` (SETUP,
6 yd short of 5606), walk into it (mark `out`): X4.

**sr-stormsong** (W1-W3, SS1-SS6, X1), timeout 280.
- Setup (hop 2589869, `back_off`); a Lua chat hook armed: on the system line after "Threat list for", it prints `thr=zero` if the
  first entry's number is 0, else `thr=pos`.
- "Fight": engage, `StopAttack()`, hold to a+36. Checks: SS1-SS4.
- "Wipe": `.list threat` (target Stormsong, mark `t0`), premise E `thr=pos` in t0..t0+4; `hp_to 45` (mark `h`), wait 3, `.list threat`
  (mark `t1`). Check: SS5.
- "Death": gated kill. Check: SS6.

**sr-theodorus** (W1-W3, TH1-TH7, X1), timeout 260. Setup (hop 2589993, `back_off`), "Fight" (hold to a+26: TH1-TH4), "Wave"
(`hp_to 45`, mark `h`, hold to h+10: TH5, TH6; then `gm_kill` of the Sea Elemental), "Death" (TH7).

**sr-halthas** (W1-W3, HS1-HS5, X1), timeout 320. Setup (hop 2590842, `back_off`; Two offline), "Fight" (mark `p`, `.bot add Two`,
the pull, invite, `.bot role Two tank`, near wait, group premise; hold to a+32: HS1-HS4), "Death" (HS5).

**sr-eldermaw** (W1-W3, EM1-EM4, X1), timeout 240. Setup (hop 2590843: his live spot on the path, `back_off`), "Fight" (hold to a+21:
EM1), "Call" (`hp_to 45`, mark `h`, hold to h+10: EM2-EM4; then `gm_kill` of the crocolisks), "Death" (gated kill, no line).

**sr-mycellakos** (W1-W3, MY1-MY7, X1), timeout 260. Setup (hop 2590841, his live spot, `back_off`), "Fight" (hold to a+33: MY1-MY6;
the Growths die by `gm_kill` after a+16), "Death" (`wait_for` the next `go+ 300420`, the gated kill at once after it, mark `d`, hold to
d+7 with a `gps_probe`: MY7).

**sr-drazare** (W1-W3, DZ1-DZ5, X1), timeout 280. Setup (hop 2590844, her live spot, `back_off`), "Fight" (hold to a+27: DZ1-DZ3),
"Embrace" (self pick, `.aura 44053` FALLBACK, mark `emb`, hold to emb+14 with a `gps_probe` at emb+5: DZ4), "Death" (DZ5).

**sr-levers** (W1, W2, LV1-LV6, X1), timeout 320.
- Setup: `OUTSIDE`, `UNBIND`, `ENTRANCE`, W1, W2 at Drazare 2590844 (29 yd from lever 4), `.go object 5025428` (the near side, SETUP),
  `.gobject info 5025428` (mark `dg0`): premise E `GO State: 1`.
- "Levers": levers 1-3 clicked (One not GM), each followed by its `.gobject info` (marks `li1`-`li3`: LV1, LV2); the door (mark `dg3`:
  LV3); lever 4 (mark `li4`); the door (mark `dg4`: LV4); lever 4 clicked again and both read (mark `rc`: LV6).
- "Through": from 8 yd before the door, walk_to 8 yd past it (mark `t`), `.gps`: LV5.

**sr-ighalfor** (W1, W2, IG1-IG13, IG16, MG1, MG2, Q1, X1), timeout 480.
- Setup: `OUTSIDE`, `UNBIND`, `ENTRANCE`, W1, `.quest add 41787` (FALLBACK), `LEVERS`, the walk through the door with One not GM (mark
  `dw`), `.go creature 2590846` (SETUP), W2 at Ighal'for, `seen 62671 hp` premise, `trtheard` armed, `back_off`, mark `su`. Check: IG1.
- "Fight": engage (marks `p`, `a`), `StopAttack()`, hold to a+26 (IG2-IG5); One walks 15 yd west, the boss following (mark `mv`; Lua
  premise `near=yes`).
- "Channel": `hp_to 22` (mark `h`), `wait_for` the Bloodstone yell (mark `chan`), Lua `att=` and `near=` at chan+2, hold to chan+46
  with `gps_probe`s at chan+20 and chan+45. Checks: IG6-IG11, IG13 (forbid part).
- "Release": `wait_for` the Too-soon yell (mark `rel`), hold to rel+28. Checks: IG12, IG13.
- "Mergothid": pick 'Mergothid', `hp_to 45` (mark `mh`), hold 5; gated kill (mark `md`). Checks: MG1, MG2.
- "Death": pick 'Ighal''for', gated kill (mark `d2`), Lua quest read; `.go xyz` 70 yd west and back (SETUP, mark `v`), hold to v+6.
  Checks: IG16, Q1. The kill comes before chan+110 (the imps' 120 s would hide IG16).

**sr-ighalfor-wipe** (W1, W2, IG14, IG15, IG17, X1), timeout 360. Setup as sr-ighalfor (no quest). "Fight" (engage, `StopAttack()`,
hold 5). "Channel": `hp_to 22` (mark `h`), `wait_for` the Bloodstone yell (mark `chan`), hold to chan+41. "Wipe": at chan+42 `.gm on`
(mark `w`); pick 'Ighal''for', Lua `ihp=` at w+3; hold to chan+58, Lua `ihp=` again; `.go xyz` 70 yd west and back (mark `v`), pick
'Mergothid', Lua `merg=`; hold to v+7. Checks: IG14, IG15, IG17.

## 6. Open SELECTs (the lab, read-only)

Sixteen points, one per open question. Run each on the world DB of i1, i2, w2, i3 and w1 and answer per world in
the port notes, then a section 9.x here. Points 1, 3, 5 and 2 matter first.

1. Which worlds carry the as_rows (W3) and the templates the cards rely on. Expected: `ai_name` 'EventAI' on the twelve bosses on i3 /
   w1 (and on a C++ world that carries the package), '' on the ten elsewhere; `script_name` the twelve C++ names on every world;
   `as_rows_texts` 27 where applied, 0 elsewhere; `health_max` as 1.1 unless the lab raised them; 62731 faction 40 / level 36 where
   applied, 35 / 1 elsewhere; 62742's AI:
   ```sql
   SELECT `entry`, `name`, `ai_name`, `script_name`, `flags_extra`, `unit_flags`, `faction`, `rank`, `level_min`, `level_max`, `spell_list_id`, `auras`, `health_min`, `health_max`, `loot_id`, `detection_range`, `call_for_help_range`, `leash_range` FROM `creature_template` WHERE `entry` IN (62547, 62548, 62549, 62550, 62551, 62552, 62652, 62661, 62664, 62665, 62670, 62671, 62672, 62673, 62674, 62675, 62730, 62731, 62742) ORDER BY `entry`;
   SELECT COUNT(*) AS `as_rows_texts` FROM `broadcast_text` WHERE `entry` BETWEEN 818062 AND 818088;
   ```
2. The conditions the rows read. Expected after the rows package (7037cdef): 298 = type 34 (4, 1), 9938 = type 34 (5, 1), 8503 =
   type 34 (8, 1), 818006 = type 34 (6, 1, 1), 818007 = type 34 (7, 1, 1), 818014 = type -1 (298, 9938, 818006, 818007), 818015 =
   type 20 (62664, 100) flags 2 (the line's 818014 read 818012 / 818013; SR reads them no more, D8 closed); and who else reads
   818012 / 818013:
   ```sql
   SELECT * FROM `conditions` WHERE `condition_entry` IN (298, 8503, 9938, 818006, 818007, 818012, 818013, 818014, 818015) ORDER BY `condition_entry`;
   SELECT `condition_entry`, `type`, `value1`, `value2`, `value3`, `value4` FROM `conditions` WHERE `type` = -1 AND (818012 IN (`value1`, `value2`, `value3`, `value4`) OR 818013 IN (`value1`, `value2`, `value3`, `value4`));
   ```
3. The map's script and its slots per world (expected `instance_stormwrought_ruins` everywhere; slots 4-8 where applied); with it the
   latest startup log's `[mod-stormwrought-ruins]` line (W4) and any `Script not found` line naming 818 or 625xx / 626xx / 2020236:
   ```sql
   SELECT `entry`, `script_name` FROM `map_template` WHERE `entry` = 818;
   SELECT * FROM `instance_data_slot` WHERE `map` = 818 ORDER BY `slot`;
   ```
4. The rules, steps and scripts as applied (expected `rows:79-287` as written; none on a world without the package):
   ```sql
   SELECT * FROM `creature_ai_events` WHERE `creature_id` IN (62547, 62548, 62549, 62550, 62551, 62552, 62652, 62661, 62664, 62665, 62671, 62672, 62673, 62674, 62675, 62730, 62731) ORDER BY `creature_id`, `id`;
   SELECT * FROM `creature_ai_scripts` WHERE `id` IN (SELECT `id` FROM `creature_ai_events` WHERE `creature_id` IN (62547, 62548, 62549, 62550, 62551, 62552, 62652, 62661, 62664, 62665, 62671, 62672, 62673, 62674, 62675)) ORDER BY `id`, `delay`, `priority`;
   SELECT * FROM `generic_scripts` WHERE `id` IN (6266430, 6267130, 6267131, 6267132) ORDER BY `id`, `delay`, `priority`;
   SELECT * FROM `gameobject_scripts` WHERE `id` IN (5025428, 5025429, 5025430, 5025431, 5025432) ORDER BY `id`, `delay`, `priority`;
   ```
5. The loot ids with no rows (B348 / B349: a kill writes "loot id #N used but it doesn't have records"). Expected: an empty list; any
   row is a console red waiting in FERR on that kill:
   ```sql
   SELECT t.`entry`, t.`name`, t.`loot_id` FROM `creature_template` t WHERE t.`entry` IN (SELECT DISTINCT `id` FROM `creature` WHERE `map` = 818) OR t.`entry` IN (62672, 62673, 62674, 62675, 62742) HAVING t.`loot_id` <> 0 AND t.`loot_id` NOT IN (SELECT DISTINCT `entry` FROM `creature_loot_template`);
   ```
6. The lines both sides speak (expected `u0602:1776-1802` and `rows:51-77`, the same text, type and sound per pair):
   ```sql
   SELECT * FROM `script_texts` WHERE `entry` BETWEEN -1999988 AND -1999962 ORDER BY `entry` DESC;
   SELECT `entry`, `male_text`, `chat_type`, `sound_id` FROM `broadcast_text` WHERE `entry` BETWEEN 818062 AND 818088 ORDER BY `entry`;
   ```
7. The objects (expected 1.2: the door type 0 flags 48, the levers type 1 flags 32 data 0, the altar, the gates' lock 1656, the
   fungus trap's data; the portals' script):
   ```sql
   SELECT g.`guid`, g.`id`, g.`state`, g.`spawn_flags`, g.`position_x`, g.`position_y`, g.`position_z`, t.`type`, t.`name`, t.`faction`, t.`flags`, t.`data0`, t.`data1`, t.`data2`, t.`data3`, t.`data4`, t.`data5`, t.`script_name` FROM `gameobject` g JOIN `gameobject_template` t ON t.`entry` = g.`id` WHERE g.`map` = 818 ORDER BY g.`guid`;
   SELECT `entry`, `type`, `name`, `faction`, `flags`, `data0`, `data1`, `data2`, `data3`, `data4`, `data5`, `script_name` FROM `gameobject_template` WHERE `entry` = 300420;
   ```
8. The spells (44043's own summon count, 44053's duration, 15859's target-level limit, the channels' lengths, 44100's summon):
   ```sql
   SELECT `entry`, `name`, `castingTimeIndex`, `rangeIndex`, `durationIndex`, `maxTargetLevel`, `attributes`, `attributesEx`, `channelInterruptFlags`, `effect1`, `effectBasePoints1`, `effectMiscValue1`, `effectApplyAuraName1`, `effectImplicitTargetA1`, `effect2`, `effectApplyAuraName2` FROM `spell_template` WHERE `entry` IN (3393, 6789, 7713, 8406, 8423, 8734, 10101, 10159, 11433, 11660, 11712, 11829, 11990, 13704, 15859, 16497, 17631, 18270, 20299, 22574, 27641, 30093, 44041, 44042, 44043, 44048, 44049, 44050, 44051, 44052, 44053, 44100, 47386, 52422) ORDER BY `entry`;
   ```
9. The spawns (expected 564; the card's guids at 1.1's positions):
   ```sql
   SELECT COUNT(*) FROM `creature` WHERE `map` = 818;
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `movement_type`, `wander_distance` FROM `creature` WHERE `guid` IN (2589867, 2589868, 2589869, 2589870, 2589955, 2589993, 2590841, 2590842, 2590843, 2590844, 2590845, 2590846, 2591839) ORDER BY `guid`;
   ```
10. The paths of Mycellakos, Eldermaw and Drazare (expected 43, 14 and 30 points):
    ```sql
    SELECT `id`, COUNT(*) AS `points`, MIN(`position_x`), MAX(`position_x`), MIN(`position_y`), MAX(`position_y`), MIN(`position_z`), MAX(`position_z`) FROM `creature_movement` WHERE `id` IN (2590841, 2590843, 2590844) GROUP BY `id`;
    ```
11. Linking and groups (expected none):
    ```sql
    SELECT * FROM `creature_linking` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 818) OR `master_guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 818);
    SELECT * FROM `creature_groups` WHERE `leader_guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 818) OR `member_guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 818);
    ```
12. The areatriggers (expected 1.2):
    ```sql
    SELECT * FROM `areatrigger_teleport` WHERE `id` IN (5347, 5348, 5605, 5606) ORDER BY `id`;
    SELECT * FROM `areatrigger_template` WHERE `id` IN (5347, 5348, 5605, 5606) ORDER BY `id`;
    ```
13. The quests and their givers (41787 for Q1's `.quest add`):
    ```sql
    SELECT `entry`, `Title`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOCount1`, `ReqCreatureOrGOId2`, `ReqCreatureOrGOCount2`, `ReqCreatureOrGOId3`, `ReqCreatureOrGOCount3`, `ObjectiveText1` FROM `quest_template` WHERE `entry` IN (41787, 41821, 41824, 41833, 41843) ORDER BY `entry`;
    SELECT * FROM `creature_questrelation` WHERE `quest` IN (41787, 41821, 41824, 41833, 41843);
    SELECT * FROM `gameobject_questrelation` WHERE `quest` IN (41787, 41821, 41824, 41833, 41843);
    ```
14. The spell lists of the map's entries (expected 62670's list with 21070 and 6907; the trash lists base):
    ```sql
    SELECT * FROM `creature_spells` WHERE `entry` IN (SELECT DISTINCT t.`spell_list_id` FROM `creature_template` t WHERE t.`entry` IN (SELECT DISTINCT `id` FROM `creature` WHERE `map` = 818)) ORDER BY `entry`;
    ```
15. Any other script name on the map's entries (expected the twelve bosses only):
    ```sql
    SELECT `entry`, `name`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (SELECT DISTINCT `id` FROM `creature` WHERE `map` = 818) AND `script_name` <> '' ORDER BY `entry`;
    ```
16. Whether 62731 has another user (D12; expected none: no spawn, no other script summons it):
    ```sql
    SELECT `guid`, `map` FROM `creature` WHERE `id` = 62731;
    SELECT 'ai' AS `t`, `id` FROM `creature_ai_scripts` WHERE `command` = 10 AND `datalong` = 62731 UNION ALL SELECT 'generic', `id` FROM `generic_scripts` WHERE `command` = 10 AND `datalong` = 62731 UNION ALL SELECT 'event', `id` FROM `event_scripts` WHERE `command` = 10 AND `datalong` = 62731;
    ```

## 7. Notes for the first runs (guesses, said)

- W1 on the rows world: if the generic store refuses a slot 818 does not declare (only 4-8 are), the rows reply is `Instance data 0 =
  0` too; the premise accepts either value, W2 still tells the worlds apart, and the builder writes which W1 showed.
- The template health (section 6 point 1) sizes every `hp_to` and kill; `.modify hp` sets health and max, so a FALLBACK raise of a boss's
  health for a long window is `.modify hp <n>` once.
- HS3: if Dominate Mind has a target-level limit under 60 (`maxTargetLevel`, section 6 point 8) the cast never starts on One and HS3
  is red on both worlds: then Two (a lower bot) is the victim, or HS3 goes to "nelze posoudit" with the reason. Settled by C++ round 1
  (9.5): the limit is not `maxTargetLevel` (0) but the charm aura's base points (24 + 1 = level 25); Two is level 60 too, so HS3 now
  forbids the start and reads only the line (D15).
- DZ2 / DZ3: B271's resists do not stop the `start` line; if both worlds lack `start 44053 by 62665`, the random-player pick found no
  target (One in GM, or out of range) and the builder looks at the hop.
- EM3: 44043 is a summon spell itself (effect 42, 62674); the count is `mn 2` with no `mx`. If three crocolisks come on both worlds the
  sheet says so in 9.x.
- MY2: the fungus trap 300420 can cast 44048 itself on One standing in it; the count is `mn 1`. Mycellakos walks a path: the hop
  follows his live spot.
- IG1: the temple line can fire during the walk through the door (80 yd, LOS) or at the hop. The window runs from `dw` to `su` and
  `trtheard` catches an early one. Remains of the Innocent (62670) stands 64 yd north of the door: if the walk pulls it, `gm_kill`
  (FALLBACK) and say so.
- IG6: if `UnitCanAttack` answers 1 for a NOT_ATTACKABLE unit, the builder reads the unit flags by `.npc info` (GM read) instead.
- IG9: the imps' count windows count from `chan`: `seen` lines of earlier waves stay in the window, hence mn 3 / 6 / 9.
- IG14: `.gm on` at chan+42 comes after Mergothid (chan+40) and before the release (chan+48) on both worlds, so IG17 reads him on both;
  a re-pull's second Mergothid is not played (one more 48 s channel).
- sr-levers / `LEVERS`: the points 8 yd either side of the door come from the first run's `.gps` at `.go object 5025428`; until then
  the builder takes the door's normal (o) from section 6 point 7. If the door does not stand between the levers' hall and Ighal'for,
  sr-ighalfor keeps `LEVERS` anyway (cheap) and says so.
- X3 / X4: the back entrance lands 9 yd from the locked Castle Gate 5026069. If the gate shuts the landing off from Tidebane, the
  card walks in and out by the back triggers and reaches Tidebane by a hop (not past a door: the gate is not opened by any card).
- Stormsong: the Lua hook reads only the first entry line after "Threat list for"; with One alone that is One.
- Thirteen cards make thirteen new instances: at most 5 an hour per account, so the lab spaces them.

## 8. Coverage check (Opus, 2026-11-02)

Board task SR1 box 1. An independent inventory of map 818 from `sql/base` and the core updates: every `creature` entry on 818 (564
spawns), its `ai_name`, `script_name`, spell list and path; every summoned entry the C++ or the rows name (62672, 62673, 62674, 62675,
62731, 62742); every `gameobject` on 818 (26) by template type and script; the areatriggers 5347, 5348, 5605, 5606; the quests that
count a map-818 unit (41787, 41821, 41824, 41833, 41843); against the module C++ (1671 lines, fourteen names and the spell script) and
the d6 as_rows at 3d7998c15.

### 8.1 Every row to its card

Read by a card: W1-W3, DG1-DG3, OR1-OR5, BA1-BA6, TB1-TB5, SS1-SS6, TH1-TH7, HS1-HS5, EM1-EM4, MY1-MY7, DZ1-DZ5, IG1-IG17,
MG1, MG2, LV1-LV6, Q1, X1-X4. No card: W4, EM5, MG3, LV7, ZP1, L1, Q2, Q3, T1-T6, X5-X7 (each with its reason); U: DZ6, IG18.

### 8.2 Rows defects and module defects: the SR2 list

Module defects (a fix on a branch off fork/1181dev):
1. Mergothid is not tracked (`igh:260-272`, not in `m_vSummons`; `igh:304-317`): Ighal'for's evade or death leaves him, and a re-pull
   under 25 % summons a second. The rows copy it (6267107 / 6267108 despawn imps only; before 48 s he stays unattackable and passive
   for good). **Medium.** Fix: keep his guid, despawn him in `DespawnSummons`; the rows add a despawn of 62673 within 100 yd to both
   rules. IG17 reads it (red on both worlds). Done: SR2 2aae0af51 (live on c7f44d0f), rows 7037cdef (generic 6267133); low difference
   left, D11: the rows despawn every 62673 within 100 yd, the C++ its tracked guid at any distance.
2. No evade check in the 48 s channel (`igh:356-380` returns before `SelectHostileTarget`): a wiped group still gets the imps, Mergothid
   and the release. **Low.** Decide the side with D3 / item 8: either the C++ checks for a live player on his list in the channel, or
   the rows keep the channel through an empty list.
3. The imps and Mergothid need the altar from the instance (`igh:229-272`): with no altar the channel runs 48 s and releases with
   nothing. **Low** (the altar always spawns); fall back to the fixed points the rows use.
4. Dead code and types: `SPELL_SUMMON_VOLATILE_FUNGUS` 44049 and `NPC_THEODORUS_SEA_ELEMENTAL` unused, `GetData64(DATA_IGHALFOR_GUID)`
   never asked, `uint64` guids, the door check `!= GO_STATE_ACTIVE` (`inst:71`) while the door opens to ALTERNATIVE. **Low.**
5. Mergothid's half line is checked before `SelectHostileTarget` (`igh:388-420`): a Mergothid left behind (item 1) and damaged out of
   combat yells. **Low.**

Rows defects (trt, `stormwrought_ruins.py` and the restore):
6. ~~D2: Drazare's Embrace has no explosion on the rows.~~ **Withdrawn** (GO-review of sr-rows): B263's `aura_event_script` (44053,
   EXPIRE) -> generic 9263001 casts 44052 on the target; the SHEET missed it. a19h passed on i3; DZ4 expects green on both.
7. D7: the levers stay at 0. **Low.** Fix: a SET_GO_STATE 2 step on the lever itself in `rows:280-287` (`gen:314-328`); LV2 reads it.
8. D3: the channel may evade on the rows (`rows:13` says so). **Low**, paired with item 2.
9. D9: the restore writes `script_name` and `flags_extra`. **Note**: put back `ai_name` only.
10. D12: the helper 62731's template is changed for every user of the entry. **Low** unless section 6 point 16 finds another user;
    then a new entry for the helper.
11. D8: 818012 / 818013 by `INSERT IGNORE` beside the base 298 / 9938. **Closed** by the rows package (7037cdef): SR's own 818006 /
    818007 and 818014 = AND(298, 9938, 818006, 818007).
12. D15 (module, C++ round 1): Halthas says "My will is unbreakable, you shall bend your knee." on a Dominate Mind that failed.
    `hal:43-46` says it when `DoCastSpellIfCan` answers CAST_OK, which it does after `CastSpell` whatever `Spell::prepare`'s CheckCast
    says (`CreatureAI.cpp:127-168`). Evidence: sr-halthas i2-20261102-133807, chat 13:42:26.087 the line, the wire has no `15859` line in
    the whole fight (the charm caps the target at level 25: SPELL_FAILED_HIGHLEVEL on One and Two). **Low.** Fix: say the line only when
    the spell is cast (check `m_creature->IsNonMeleeSpellCasted(false)` after the call, or move it into `SpellHit` on the target), as
    the rows do. Data note, not a defect of either side: Dominate Mind never takes on a level-60 player, so the encounter's mind
    control does nothing at the zone's intended level-60 audience.
    **Closed** for the C++ by fork commit b8bcc358 (lab core): the line comes only with 15859 in his spell slot after the call; sr-halthas
    HS3 forbids the line on both modes since 9.7.

Not a defect: Halthas's Dominate Mind empties a one-unit list (B61): a party fact, sr-halthas brings Two.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every line has `mn 1 mx 1` (falls on silence and on a double); the once casts (Stun Bomb's first, Mind Flay's first, Theodorus's yell, the channel yell, Mergothid's arrival) count `mx 1`; the forbids (IG11, IG13, LV1, LV4, LV6, MY7, DZ4) carry a `gps_probe`; SS5 falls on a threat that stays positive, IG8 on a boss that stays near, IG14 / IG15 on the wrong health, IG17 on a Mergothid alive, LV3 / LV4 on the wrong state |
| 2. GM-set vs played | played: every pull (an engage beside the spawn), the walks in and out through 5347 / 5348 / 5605 / 5606, the lever clicks, the walk through the door, the drag of Ighal'for, Two's tanking. GM-set: the health pushes and the kills (gated, after their windows), the Embrace aura (FALLBACK, B271), the quest add, the wipe by `.gm on`, the fresh views |
| 3. places a player cannot reach | every hop is to a spawn followed by `back_off`, to a lever, to the near side of the door, or to a trigger's landing; nothing hops past the secret door or a locked gate |
| 4. which world | W1 (the store: 0 C++, 1 rows) and W2 (the class) in every Setup, W3 in the same reply; the header names each card's C++ and rows run |
| 5. shortcut kills | every boss is fought to the end of its read windows, then a gated kill; summons the card reads are read before they die |
| 6. anchored windows | every window hangs on `p`, `a`, `h`, `t0`, `t1`, `emb`, `dw`, `su`, `mv`, `chan`, `rel`, `mh`, `md`, `d`, `d2`, `w`, `v`, `dg0`, `dg3`, `dg4`, `liN`, `rc`, `t`, `out`, set by the act or a `wait_for`, and ends inside the step that sets it |
| 7. scaled | nothing scaled; the 120 s imps and the 86400 s respawns are not waited on |
| 8. what the card does not see | the U rows (section 3); what a spell does to One (but DZ4); D4's caster and D5's zone pulls (no second player); a re-pull's second Mergothid |
| 9. console errors | FERR from Setup in every card; loot reds named by section 6 point 5 |
| 10. staleness | `depends` = the module, `rows:StormwroughtRuins`, `trt:crates/trt/` |

## Mechanic count

105 rows: M 103, E 0, U 2 (DZ6, IG18) (W1-W4, DG1-DG3, OR1-OR5, BA1-BA6, TB1-TB5, SS1-SS6, TH1-TH7, HS1-HS5, EM1-EM5, MY1-MY7,
DZ1-DZ6, IG1-IG18, MG1-MG3, LV1-LV7, ZP1, L1, Q1-Q3, T1-T6, X1-X7). 86 M read by a card, 17 M with no card (W4, EM5, MG3, LV7, ZP1, L1,
Q2, Q3, T1-T6, X5-X7). D: 15 (D1-D15; rows defect D7; module defect D15; rows difference D3; low D5, D11; data risk D12; restore note D9;
closed D8; none D1, D2 (a SHEET miss), D4, D6, D10, D13, D14). SR2: 13 items (7 module, 6 rows; item 6 withdrawn, item 11 closed). Cards: 13 (sr-dagar, sr-oronok, sr-balor, sr-tidebane, sr-stormsong,
sr-theodorus, sr-halthas, sr-eldermaw, sr-mycellakos, sr-drazare, sr-levers, sr-ighalfor, sr-ighalfor-wipe), none built. Old cards:
a19, a19h, a19levers rewritten (into sr-ighalfor + sr-eldermaw, sr-drazare, sr-levers); a19i3, a19hc removed; none kept.

## 9. Review

The Opus review (SR1 box 2) is done (9.3). the lab’s section 6 answers are in (9.2); the first runs settle the guesses of 9.1 and the open points of 9.3.

### 9.1 Build notes (Sonnet, 2026-11-02)

`sr_cards.py` writes the 13 cards, retires a19, a19i3, a19h, a19hc, a19levers (their MAP.tsv and INDEX.md rows go with them) and adds
the 13 new rows to both files. Choices where the spec left it open, and what could not be done:

- W1 is a two-command read: `.debug instancedata 0 1`, a 2 s gap, `.debug instancedata 0`; the premise accepts either value, the
  mode is whatever the world says. W2 is the `.npc aiinfo` class at the card's own unit; W3 is recorded as a non-premise E (green on
  all five worlds, 230).
- The "fresh view" of IG15 / IG16 is a hop to Drazare's spawn (2590844, about 148 yd) and back, not the 70 yd xyz of the plan: the
  instance visibility distance is 250 yd (`Visibility.Distance.Instances`), so 70 yd would not take the imps out of view.
- The secret door 5025428 faces +y (o 1.58757); the walk through it (LV5, the Ighal'for Setup) is assumed north-south, 8 yd before
  `-5561.2 -3925.3` and 8 yd past `-5561.2 -3941.3`. A guess until the first run's `.gps`; both are FALLBACK hops.
- Balor's Psychic Scream and Mind Flay move or hold One; `walk_to` takes a point, not a unit, so the card does not walk him back.
- No card clears trash. Remains of the Innocent (64 yd north of the door) is not handled; the party is god and the Setup windows
  would show a pull.
- sr-halthas: Two joins after the mark `p` (R8). The marks a5 / a6 / pe are placed by the card's clock after the bot actions, so
  a5 / a6 fall a few seconds late (the windows that use them are once-checks or hang on the attack line). `.bot attack Two` goes
  as early as the group allows; Dominate Mind (a+11) needs Two on the list (B61).
- sr-stormsong: a 4 s melee burst as a player before t0 gives the threat above 0 that SS5 reads; the hook reads only the first
  entry after `Threat list for` (One alone).
- sr-mycellakos: the death step first takes him to 15 % and waits for the next `go+ 300420`, then kills at once (MY7 needs the
  3 s window of a fungus). MY2 is `mn 1` because the trap 300420 can cast 44048 itself.
- sr-eldermaw: the crocolisks are counted `mn 2` (44043's own summon may add a third); EM5 (60 s) is not read, the card kills them.
- sr-levers: lever 4 gets LV1 / LV2 as well as levers 1-3; the `.gobject info` reply is the chat line that makes each forbid's window
  readable. sr-ighalfor: Q1 reads the quest twice (`trtqe` 1, 2); IG1's mark `dw` is set right after lever 4 and ends at `su`; the
  kill comes before chan+110 so the imps' 120 s do not hide IG16.
- sr-ighalfor-wipe: IG17 (Mergothid still there after the evade) is red on both worlds on purpose (SR2 item 1) and flips with the fix.
- Expected red per run: rows world, DZ4 (sr-drazare), LV2 (sr-levers), IG14 (sr-ighalfor-wipe); both worlds, IG17. Since C++ round
  1 (9.5): DZ4 is not expected red (D2 a SHEET miss); the rows world adds sr-halthas HS3's line (D15).

### 9.2 the lab’s answers (2026-11-02, maintainer 09cc5a2f)

From the port notes. The as_rows package is on ALL five worlds (i1, i2, w2 run the C++; i3, w1 run the rows),
so only W1 and W2 tell the mode.

| Point | Answer | What it changes |
|---|---|---|
| 1, 3 (W3, template values) | AIName EventAI and the template values are identical on all five worlds | W3 is recorded, not a premise; the mode comes from W1 (`.debug instancedata`) and W2 (`.npc aiinfo` class); the headers say so |
| 2 (conditions 298 / 8503 / 9938 / 818012-15) | identical; 818012 / 818013 have other readers that differ by world (other packages) | nothing in a card; D8 stays a data risk (closed since by the rows package 7037cdef: 818006 / 818007) |
| 4 (rules 6267201 / 301 / 401 / 501) | event_flags 0 on i1 / i2 / w2, 1 on i3 / w1 | nothing (no card effect); the only C++ / rows difference in the data. Later (GO-review finding 1): 62672 / 62674 / 62675 have no `script_name`, so 6267201 / 6267401 / 6267501 (SET_IN_COMBAT_WITH_ZONE) run on the C++ worlds too (1.20); the SR1 box 3 restore deletes them |
| 5 (loot) | lists empty everywhere, B349 holds | no loot console red expected; the cards' notes say so |
| 7-15 (spawns, paths 43 / 14 / 30 points, texts, objects, spells, areatriggers, quests) | identical on all five worlds | nothing |
| 8 (spell facts) | 44053 durationIndex 31 (= 8 s, same index as Flamestrike's DoT); Dominate Mind 15859 maxTargetLevel 0; 44043 summon effect 42 entry 62674 | DZ4 keeps its 6 s forbid window and 6.5 s expiry window; HS3 stays on One (no level limit; wrong: the limit is the charm's base points, level 25, 9.5); EM3 is `mn 2` (44043's summon may add one) |
| 16 (62731) | no spawn, one user (creature_ai_scripts 6266402) | nothing; D12 stays low |
| startup logs | modules registered on i1 / i2 / w2 | nothing |

### 9.3 Opus card review (2026-11-02)

Read against: this SHEET (1.x rows, D1-D14, 5.1, 8.1-8.3), `agent-wiki/gaps-checklist.md`, the module C++ and the rows
(`<wow>/scratch/gc-3d7998c15`; spell ids, timers, yells and health lines match the C++ on every card; the rows' EventAI timers 6254701..6267303 match
too), `dr_cards.py`, `hq_cards.py` and the Hateforge SHEET 9.5 lessons (fork 5d091209f), and the SR2 fixes on fork
trt/sr2-stormwrought-ruins 2aae0af51 (not built yet). Every fix is in `sr_cards.py`; the 13 cards were regenerated (`--check` up to date, CRLF),
each one plays `--dry` clean on trt-0.2.0-4fc6502c-beb71828b2, and `lint-cards test-cases/Stormwrought-Ruins` reads 13 clean, 0 errors.

Verdict per card:

| card | verdict | expected reds (header) |
|---|---|---|
| sr-dagar | reviewed | none |
| sr-oronok | reviewed | none |
| sr-balor | reviewed | none |
| sr-tidebane | reviewed | none |
| sr-stormsong | reviewed (F1, F2 fixed) | none (D1: 45 %) |
| sr-theodorus | reviewed (F3 fixed) | none (D1) |
| sr-halthas | reviewed with open point (F5 fixed; Two's arrival time) | none (since 9.5: rows, HS3's line, D15; since 9.7: none, the line a forbid, D15 closed by b8bcc358) |
| sr-eldermaw | reviewed (F3 fixed) | none (D1, D14) |
| sr-mycellakos | reviewed with open point (F3 fixed; the MY7 kill in the 3 s) | none (D4) |
| sr-drazare | reviewed with open point (the boss's own Embrace in the DZ4 window) | rows: DZ4 (D2) (since 9.5: none, D2 a SHEET miss) |
| sr-levers | reviewed with open point (the LV5 points; LV6 under SR2 item 4) | rows: LV2 (D7); D8 a data risk on LV4 |
| sr-ighalfor | reviewed with open point (F3, F4 fixed; IG6, the IG16 timing) | none |
| sr-ighalfor-wipe | reviewed (F4, F7 fixed) | C++ before SR2: IG14, IG17; C++ with SR2: none; rows: IG17 until the SR rows wip |

Findings and fixes:
- F1 (every card): the pull ended in `StopAttack()`, a nil global in benilla (Hateforge round 1): the Lua call failed and stopped nothing.
  Removed from `engage_here` and the Stormsong Wipe; `{ melee = false }` is the end of the hold. `CARDS_NOTE` says so.
- F2 (sr-stormsong SS5): the "4 s melee burst" was `melee = true`, which starts no swing, so `thr=pos` (a premise) rested on the walk-in aggro
  alone. The card's Lua now keeps One's auto-attack state (`trtSwing` by PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT, `trtswing()` casts Attack:
  the ZF / HQ shape); the Wipe starts the swing with a plain `.damage 1`, holds it 4 s and ends it. Two new premises: `sw on=true` and
  `sw off=false` (a swing still running after the push would put threat back on the list and turn SS5's `thr=zero` red falsely).
- F3 (summons: TH6, EM4, MY4, IG9; IG11 and IG12 widened): a summon's AttackStart writes `target X -> player`, not `attack start` (Hateforge
  round 1). The checks now expect `target X -> player` with `any` `attack start by X on player` / `melee by X on player`; IG11's forbid on
  Mergothid takes the `target` form too, IG12 accepts it.
- F4 (IG15, IG16, IG17: the fresh view): the hop went to Drazare (148 yd from the altar, the imps about 163 yd), inside the 250 yd instance
  view (Visibility.Distance.Instances, conf.dist), and the mark `v` came after the hop back: nothing was created again and the forbids could
  not fail. `fresh_view()` now hops to Dagar's spawn (about 505 yd), sets `v` before the hop back, and a premise reads `seen 62671` in v..ve
  (Ighal'for is created again, so the window can see imps).
- F5 (sr-halthas): after `.bot remove` / `.bot add` Two is mortal (Hateforge round 1) and a dead Two empties the list for Dominate Mind (B61).
  Two is now selected and made god (premise `god pick=Two`), the boss is picked again before `.bot attack`, and Two is waited for in the fight
  (premise `party=Two fight=yes`). The marks a5 / a6 were set by the clock only after 10-25 s of bot actions, so HS1 read a longer window
  than it said and HS2's "once" could take the second Flamestrike: HS1 now reads p..pe once, HS2 is anchored on the pull line
  (a+0..a+6 once, a+11..a+19 again).
- F6 (headers): every card header names its expected reds per mode (`no_reds()` for the cards no D row lands on).
- F7 (SR2, the coordinator's input on 2aae0af51):
  - item 2: the channel goes on only while a live unit is on Ighal'for's list, else he evades (dead or `.gm on` players drop off): the rows'
    behaviour, so D3 is gone once SR2 is built. IG14 is rewritten: a forbid on "Too soon, incessant weakling" in w..c53 (a `.gps` read at
    chan+50 is the window's chat line) and full health at chan+58 (shared with IG15); the w+3 health read stays as a record. IG14 is red on
    the C++ before SR2 (the release still comes at 48 s), green on SR2 and on the rows.
  - item 1: Mergothid despawns on Ighal'for's evade or Reset, and on his death only while not released (a released Mergothid stays for quest
    41787). IG17 (`merg=none` after the evade): red on the C++ before SR2, green on SR2, red on the rows until the SR rows wip. sr-ighalfor
    is untouched by it: the card kills the released Mergothid before Ighal'for.
  - item 4: the lever and door checks become `== GO_STATE_READY`. sr-levers still holds: LV1 / LV2 (a click takes a lever from 1 to 2), LV3
    (three levers leave the door at 1), LV4 (the fourth takes the door from 1 to 2), LV6 (a re-click finds lever 4 at 2 and does nothing;
    the door at 2 is not used again). LV6 is what the change pins: a red LV6 on the C++ before SR2 is the old `!= GO_STATE_ACTIVE`.
    `levers_setup`'s premise (door GO State 2) stands.

Open (for the first runs, none blocks the cards):
- IG6 `att=0`: whether benilla's `UnitCanAttack` answers 0 for a NOT_ATTACKABLE unit is unproven; a red IG6 with the channel lines green is
  the client read, not the boss.
- IG16 timing: in sr-ighalfor the fresh view ends near chan+116, the first imps' timed despawn is chan+125; a slow Mergothid kill can make
  IG16 green for the wrong reason (the imps gone by their own timer). The premise `seen 62671` proves the view, not the time.
- LV5: the points 8 yd either side of the door are guesses until the first `.gps`; sr-ighalfor's walk through the door has no `reached`
  premise and rests on the door's GO State 2 premise.
- DZ4: the boss's own Embrace on One (a resist is likely, B271) could expire inside emb..emb+6 and write a 44052 there.
- MY7: the kill must land within the 3 s after the fungus; a slow GM kill turns MY7 red with no defect.
- sr-halthas: Two comes from Stormwind after `p`; if he is not in the fight by a+11, HS3 (Dominate Mind) can empty a one-unit list (B61).
  The premise `party=Two fight=yes` records when he joined.
- LV6 on the rows: the lever stays at 0 there (D7); what a second click does to a lever at 0 is unread.
- Not done (optional): a Setup forbid on a Drazare / Remains of the Innocent pull in sr-levers, sr-ighalfor and sr-ighalfor-wipe (Drazare
  paths 29 yd from lever 4; Remains stands 64 yd north of the door).

### 9.4 Hateforge round 2 lessons, ported (trt, 2026-11-02)

- sr-stormsong SS5: trtswing() asks AttackTarget() (benilla 740c38c87, CMSG_ATTACKSWING); the Attack spell 6603 starts no swing (EffectUnused)
  and a plain `.damage 1` starts melee only while One has no victim yet, so the `.damage 1` is gone (Hateforge SHEET 9.6, HG6: no swing in
  either round with the old shape).
- sr-halthas: the god pick comes after the wait for Two beside One and is retried until the target is Two (Hateforge 9.6: a pick before
  Two is in sight finds nobody and `.god on` falls back to One; Two died in the void on both worlds).

### 9.5 C++ round 1: Eldermaw, Halthas, Stormsong (Opus, 2026-11-02)

Offline, from the recorded runs (no lab run). Rejudge: `rejudge_a_new_card_over_a_recorded_run` (trt `crates/trt/src/testrun/judge/tests.rs`),
`Two=Twon`. None of the three reds comes from the script-less adds' zone pulls (1.20): the crocolisks there are 44043's own and the C++'s.

- **sr-eldermaw** (i2-20261102-133807): Death premise `hp- 62661 0/` red, 15 `.damage 37200 1 585` in 13:41:48.6-13:42:02.9 took nothing.
  - Evidence (wire): 13:41:39.563 `spell 44041 by 62661 hit on player` (Tail Slap, effect 2 KNOCK_BACK) throws One to about
    -5822 -3740 198; 13:41:43.056 / 43.563 `move 62661 run to -5817.9 -3742.5 192.0`, then `-5824.0 -3741.9 198.6`, and no melee by
    62661 after it; 13:41:46.618 `hp+ 62661 18297/18571 (+6190)` (= max / 3: out-of-combat regeneration, not 44042's +750 every 2 s),
    48.649 full; no `hp- 62661` after 13:41:27; 13:42:07.417 `attack stop by 62661 on player` and `move 62661 run to -5803.4 -3814.4
    201.2`, 24 s after the chase began.
  - Cause: the core's unreachable-target evade (`Creature.cpp` ~916-992): the chase had no path to One's landing, after 3 s
    `IsEvadeBecauseTargetNotReachable()` makes `IsInEvadeMode()` true, `RegenerateAll` runs at the out-of-combat rate, and after
    24 s `EnterEvadeMode()`. The spell form `.damage` goes through `DealSpellDamage` (`Object.cpp` ~5290), which returns on
    `IsInEvadeMode()`: every hit was dropped. Not a leash (none set), not GM (`.gm off` in the Fight; One was god at 1/2699), not an
    empty list. **Card defect** (the card leaves One where a knockback put him).
  - Fix: `rejoin()` in `sr_cards.py`: before the crocolisks' kills and before the gated kill a FALLBACK `.go creature 2590843` (his
    live spot), 3 s, a pick and a player's step back. Rejudge on the old run: 19 passed, 1 red (the same Death premise: the fix is an
    action, the old run cannot show it). Needs a rerun. Oronok's Knock Away 10101 has the same exposure (green this round).
- **sr-halthas** (i2-20261102-133807): HS3 `start 15859 by 62652` red.
  - Evidence: chat 13:42:26.087 "Subjugator Halthas Shadecrest says: My will is unbreakable, you shall bend your knee."; the wire has no
    `15859` line in the whole fight (victim Two from 13:42:24.421).
  - Cause: Dominate Mind's charm aura (effect 1, aura 6, base points 24) caps the target level at 25: `Spell::CheckCast` answers
    SPELL_FAILED_HIGHLEVEL for One and Two (both 60) before any `start` (`Spell.cpp` ~6627). the lab’s `maxTargetLevel` 0 was the wrong
    field (9.2, 7). The C++ still says the line: `DoCastSpellIfCan` answers CAST_OK after `CastSpell` whatever `prepare` returns
    (D15, SR2 item 12, a module defect). The rows say it only on a cast that took (data_flags 8): red there.
  - Fix (card): HS3 forbids `15859 by 62652` in p..pe; the line clause stays (a+11..a+22, mn 1 mx 1), quoted as D15, expected red on
    the rows world. Rejudge: 28 passed, 0 red (Fight was red, now green).
- **sr-stormsong** (i1-20261102-134556): SS5 premise `sw off=false` and SS5 `thr=zero` red, though both reads came.
  - Evidence: lua.log 13:49:15.216 `sw off=false` against the mark sw1 13:49:15.215; 13:49:21.849 `thr=zero` against t1e 13:49:21.848
    (the Wipe step ended 13:49:21.848 too); `thr=pos` 16.514 against t0e 16.514 passed only by the equal stamp.
  - Cause: trt stamps a mark with the frame's start time (`timeline.rs` ~4515), the lua read's line with the time after its eval
    (`session.rs` ~1192): a mark right after a read in one frame comes about 1 ms before it. **Card defect** (a window closed by such
    a mark); trt note for its owner, not changed here.
  - Fix: the windows end at `sw1+0.5`, `t0e+0.5`, `t1e+0.5`; t1e also ends the step, so a 0.5 s wait comes before it (a window
    cannot outrun its step). Rejudge: 23 passed, 0 red, 1 "nelze posoudit" (`thr=zero`: the old step ended before its own read).
    Needs a rerun. sr-ighalfor-wipe's `w3e` / `ihe` close windows the same way (a lua read, then the mark): for its owner.
- **sr-drazare** (D2 follow-up only): header and DZ4 quote without the rows red; rejudge over i1-20261102-133807: 22 passed, DZ4 green.

### 9.6 C++ round 1: Ighal'for and the levers (Opus, 2026-11-02)

Runs on 231, C++ worlds (lab core c7f44d0f, SR2 2aae0af51 live), cards at fork 625f96b29: sr-ighalfor i2-20261102-134558, sr-ighalfor-wipe
i2-20261102-135549, sr-levers i1-20261102-140340. Three card defects, no tool defect; one new SR2 item (13). Every fix is in `sr_cards.py`; the
three cards are regenerated (`--check` up to date, CRLF), `lint-cards test-cases/Stormwrought-Ruins` reads 13 clean, 0 errors, and each new card
was rejudged over its recorded run (`rejudge_a_new_card_over_a_recorded_run`): no green clause went red.

- **sr-ighalfor, IG1 red (card defect).** The core calls `MoveInLineOfSight` only for a player within MaxCreaturesAttackRadius x
  Rate.Creature.Aggro of the creature (35 yd on conf.dist, `Unit.cpp` RelocationNotifyEvent, `GridNotifiersImpl.h` CallAIMoveLOS), so the
  C++'s 80 yd test (`igh:106-115`) and the rows' OOC_LOS 80 yd are never asked beyond 35 yd. The walk through the door ended at -5561.2 -3941.3
  (trt.log 12:51:45 "walked 16.1 yd, reached"), 72 yd from Ighal'for: no call, no line. The line came with the pull, One in reach as a player
  (chat 13:52:01.153 "Ighal'for yells: My master prepared me for this moment..." in the same millisecond as "Your intrusion ends here!"). IG1 sat
  in the control Setup, so its red made every step nelze posoudit. Fix: IG1 has its own step **Temple** after the Setup: GM, a hop back to the
  end of the Setup's walk (8 yd past the door, the far side: no door between him and Ighal'for), GM off, a player's walk to 25 yd west of him
  (`TEMPLE_POINT` -5519.0 -3968.6: inside the 35 yd, outside his aggro, level 38 against 60), marks `tl`..`tle`; premise `, reached` (trt.log),
  E the line once, the monster-say read (mark `ht`); then GM, the hop to his spawn and the step back, so the Fight starts as before. IG1's row in
  1.15 says 80 yd: read 35 yd, the core's reach, on both modes (the row is not edited here); parity holds. Rejudge: Setup, Fight, Channel, Release, Mergothid green
  (41 clauses, all nelze posoudit before); Temple nelze posoudit (marks the run never set); Death not judged (the record has six steps, the card
  seven; its four clauses were green in the run).
- **sr-ighalfor-wipe, IG14 / IG15 nelze posoudit (card defect).** The marks `ih` and `ihe` fell in the same millisecond (timeline.json
  14:00:14.324 both): `ihe` came right after the Lua action was sent, and the reply landed 1 ms later (lua 14:00:14.325 "ihp=full"). The same for
  `w3` / `w3e` (14:00:01.195 both, "ihp=full" at .196; no clause reads it). Fix: `w(1)` between each Lua read and its end mark (the `heard`
  shape). The run itself shows SR2's evade: "ihp=full" already at w+3 (lua 14:00:01.196), no "Too soon, incessant weakling" in w..c53 (IG14's forbid
  green), no imp in the fresh view (IG15 green), "merg=none" (lua 14:00:26, IG17 green). IG14 expects SR2's evade (no release line, full health
  at chan+58); IG17 expects `merg=none` on both modes (SR2 item 1 on the C++, the SR rows package trt 7037cdef on the rows); the header names no
  reds on either world. Rejudge: Setup, Fight, Channel green; Wipe: IG14's forbid, IG15, IG17 and the view premise green, IG14 / IG15's
  `ihp=full` still nelze posoudit over this record (its marks are the old zero-length pair; the reply sits 1 ms after them).
- **sr-levers, abort "nothing to do: no service on gameobject 5025432" (card defect, not trt).** The step Levers clicked lever 4 (li4, chat
  14:06:37 "GO State: 2, Loot State: 2" / "Flags: In Use, No Despawn"), then LV6 right-clicked it again. `SwitchDoorOrButton(true)`
  (`GameObject.cpp:1508-1519`) sets GO_FLAG_IN_USE, and the 1.12 client shows no interact cursor on an In Use or No Interact object (0x5f2f80;
  benilla `crates/benilla-app/src/target/cursor_mode.rs` `highlightable_flags`, flags & 0x11), so the right-click is the plain pointer:
  `host_click.rs` answers `HostClickOutcome::NoAction`, trt `session.rs:1950` maps it to `ClickVerdict::NoAction`, and `timeline.rs:4632-4636`
  stops the run with that text. A real player gets the same pointer: the tool is right. Not a persisted state (the lab’s question): a new instance
  (unbind 0 from outside, instance 109), the door read 1 at dg0 (14:05:52), each lever went 1 to 2 by its own click; lever 4 was at 2 because the
  card had clicked it 3 s before. The server still takes a CMSG_GAMEOBJ_USE on an In Use lever (`SpellHandler.cpp:286-323` checks NO_INTERACT,
  not IN_USE), which is the path SR2 item 4's `== GO_STATE_READY` guards. Fix: LV6's second use is `{ use = { object = 5025432 } }` (the packet,
  FALLBACK), and a new clause records the ground: E `Flags: In Use` in li4..li4e. Rejudge: Setup 10 and Levers 12 green (the new clause among
  them), LV6 and the step's console clause nelze posoudit (the run stopped before `rc`), Through not started.

New SR2 item (module, a branch off fork/1181dev; no C++ touched here):

13. The temple line has no GM or hostility test (`igh:106-115`; D10 seen). In sr-ighalfor-wipe One went GM at chan+42 (13:59:58.146), SR2's evade
    reset the boss, and he yelled the temple line at the GM within the next second (chat 13:59:59.194 "Ighal'for yells: My master prepared me for
    this moment..."). The rows' OOC_LOS is hostile-only, and a GM has faction 35, so the rows stay silent: a C++ / rows difference. **Low.** Fix:
    `!pWho->ToPlayer()->IsGameMaster()` (or `m_creature->IsHostileTo(pWho)`) in the test. No card reads it (the Setup's GM hop to his spawn did
    not draw the line in either run; were it to, Temple's IG1 goes red with the earlier line in chat).

For the next round (lab): sr-ighalfor's Temple walk (from 8 yd past the door to -5519.0 -3968.6) is unwalked; a `blocked` in trt.log turns
the premise red and the step nelze posoudit, not IG1. sr-levers is to be rerun whole (LV5 and LV6 never played).

### 9.7 Round 2: Ighal'for's Temple, Eldermaw on the rows, Halthas's line (Opus, 2026-11-02)

Offline, from the recorded runs (no lab run). Every fix is in `sr_cards.py`; four cards regenerated (`--check` up to date, CRLF),
`lint-cards test-cases/Stormwrought-Ruins` 13 clean, 0 errors. Rejudge: `rejudge_a_new_card_over_a_recorded_run` (trt
`crates/trt/src/testrun/judge/tests.rs`, `One=<run's One>`, `Two=<run's Two>`). No green clause went red (no `->` line in any job); the
only new reds are the new forbids over runs on a core before b8bcc358, as expected.

- **sr-ighalfor, Temple premise red on both modes (card defect: the walk's line, not the server).**
  - Evidence: trt.log 13:51:29.473 (i1-20261102-144309) "walk 50.3 yd -> walked 24.8 yd, blocked at X -5538.5 Y -3951.3", the same on
    i3-20261102-145536 (13:58:27.034): a stop at the same spot on both worlds, 47.7 yd from Ighal'for (-5494.0 -3968.6), outside the core's
    35 yd; no hop, no teleport, no root in the wire (One's auras 2457 and Mortal Strike 16856 only; the trash 62666 / 62659 hit him from
    the GM off at the door's far side, god). The walk verb goes straight on the facing through the world's collision (`card.rs` Walk) and
    stops on a stall.
  - Cause: map 818's navmesh (`mmaps/8184239.mmtile`, read offline, z 250-262): a wall 6-9 yd thick (x -5541..-5532) stands between the
    door room and the temple, walkable only at y -3971..-3966 (the opening on his spawn's y); a block lies across the door room at y
    -3945..-3949 from x -5563 to -5552. The straight line from -5561.2 -3941.3 to -5519.0 -3968.6 leaves the mesh from 6.5 yd on and meets
    the wall at x -5540, y -3955; One slid along it to -5538.5 -3951.3 and stalled. 9.6's TEMPLE_POINT was chosen without the room's shape.
  - Fix: `TEMPLE_LEGS`, three straight legs, each on the navmesh at every 0.25 yd (offline check): -5548.0 -3943.0 (13.3 yd, east along
    the north part, 59.8 yd from him), -5546.0 -3968.6 (25.6 yd, south past the block's east end, 52.0 yd), -5519.0 -3968.6 (27.0 yd,
    east through the opening along his y; he comes within 35 yd only on this leg, in line of sight down the opening). The premise reads
    `, reached` 3 times in tl..tle. SR2 item 13 (b8bcc358) holds for IG1: One is not GM, alive, selectable and hostile.
  - Rejudge: i1-20261102-144309 46 passed, 3 red (the Temple premise, IG1, heard: marks set, a one-leg record), i3-20261102-145536
    the same; Setup, Fight, Channel, Release, Mergothid, Death unchanged green. Needs a rerun (the fix is an action).
- **sr-eldermaw, Call red on the rows (card defect, the same exposure as 9.5's Death premise; not a rows defect).**
  - Evidence (i3-20261102-144306 wire): 14:50:30.198 `spell 44041 by 62661 hit on player` (Tail Slap, knockback); 14:50:32.007-34.024
    `move 62661 run to -5833.3 -3754.7 201.3` again and again (a chase that ends short of One); 14:50:36.512 `hp- 62661 8357/18571
    (-10213)`: the push landed, 45 %; 14:50:37.975 `hp+ 62661 14547/18571 (+6190)` (max / 3: the out-of-combat rate, not 44042's +750),
    39.961 full. On the C++ (i1-20261102-143634) the Tail Slap at 14:39:57.429 left One in reach (14:40:02.029 `move 62661 run to -5826.0
    -3773.2`, melee at 02.823), the push at 03.043 and the call in the same packet: the two runs differ in where the slap threw One.
  - Cause: `Creature::Update` (`Creature.cpp` ~916-985) calls `AI()->UpdateAI` only while `!IsEvadeBecauseTargetNotReachable()` (the
    unreachable timer past 3 s) and regenerates at the out-of-combat rate then. The chase ended short from 14:50:33.529 (the same end point
    again and again); 3 s later is about 36.53. The hit at 36.512 still landed (`DealSpellDamage` drops a hit only while `IsInEvadeMode()`),
    so it came in the last tick or two before the evade, and the rows' HP event is polled only every 500 ms (`EVENT_UPDATE_TIME`,
    `CreatureEventAI.cpp` UpdateEventsOn_UpdateAI; the C++ test `eld:29` every tick); the regeneration at 37.975 shows the evade on. From
    then on no AI ran, and he was full (39.961) before it could run again. The rows' rule is right: 6266102 is
    event_type 2 (HP) 49..0 %, chance 100, no condition, no phase, not repeatable, once per Reset as the C++'s `m_bCalledPrimordial`; its
    script casts 44043 and 44042 triggered (datalong2 2) on himself (data_flags 4 SF_GENERAL_TARGET_SELF) and summons the two crocolisks.
    45 % meets it. No rows delta. The poll's 500 ms against the C++'s every tick is a parity note (a call can come up to 0.5 s later on
    the rows), not a defect; it only showed because the evade cut the AI off.
  - Fix: the Call step starts with `rejoin()` (the hop to his live spot, 3 s, a pick and a player's step back), as the kills do; the push
    follows at once. Rejudge: i3-20261102-144306 16 passed, 4 red (EM2 x2, EM3, EM4: the old record has One where the slap left him),
    i1-20261102-143634 20 passed, 0 red. Needs a rerun.
- **sr-halthas, HS3's line (planned, SR2 item 12 in lab core b8bcc358).** The C++ says the line only with 15859 in his spell slot, which a
  level-60 victim never allows; the rows say it only on a cast that took. HS3's line clause is now a forbid in p..pe on both modes; the
  header names no reds. Rejudge: i3-20261102-144306 (rows) 28 passed, 0 red (Fight red before, green now); i2-20261102-143632 (C++, a core
  before b8bcc358: chat 14:40:52 the line) 27 passed, 1 red, the new forbid, as expected there.
- **SR2 item 13 in b8bcc358 against the Ighal'for cards.** sr-ighalfor: IG1 is read with One not GM (Temple), which the new test passes.
  sr-ighalfor-wipe: a new forbid in w..ve, no temple line after the evade with One GM (Reset clears the C++'s flag; the rows' OOC_LOS is
  hostile-only). Rejudge: i3-20261102-150220 (rows) 20 passed, 0 red; i1-20261102-145536 (C++ before b8bcc358) 19 passed, 1 red, the new
  forbid (chat 14:59:40.096 the line 1 s after w), as expected there. Nothing else in either card reads the line.

No rows delta is needed from this round.
