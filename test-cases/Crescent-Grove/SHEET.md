# Crescent Grove (map 802): the audit sheet

Opus 5.5, 2026-11-02 (board CG1 box 1, EPIC10.11). Same structure as `test-cases/Maraudon/SHEET.md` and `test-cases/Gnomeregan/SHEET.md`.
The sheet behind `cg_cards.py` (section 5.1 is its spec). Row ids (EN3, KR9, ZP1 ...) are cited in the quotes of the generated cards;
D-numbers are the parity differences of section 1.16. It covers the whole dungeon: every boss (Grovetender Engryss, High Priestess
A'lathea, Keeper Ranathos, Fenektis the Deceiver, Master Raxxieth), the two Elders and the two Wardens, the one instance event (every
creature pulling the zone into its fight), the scripted pulls (the creature linking of the Elders and of the Deranged Ancients), the
friendly NPCs (Swordsman Daelus, Inuvias Brightlance, Speaker Gnarr), every object on map 802 (Kalanar's Strongbox, the exit portal and
its collision, the herbs), the three areatriggers, the quests that count in the dungeon, and the state after a load.

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (to be copied by the maintainer to
the port notes; answers to the port notes). Sources:

- **C++** = `modules/mod-crescent-grove/src/` (this worktree, tc/cg-sheet off 75dfbcaf5): `inst` = `instance_crescent_grove.cpp` (89
  lines). Entry point `mod_crescent_grove_loader.cpp`: `Addmod_crescent_groveScripts` calls `AddSC_instance_crescent_grove` only; one
  name is registered, `instance_crescent_grove` (`inst:79-87`). The module has no creature or object script: `OnCreatureEnterCombat`
  (`inst:27-51`: the zone pull at `inst:29-30`, the four aggro yells at `inst:34-49`) and `OnCreatureDeath` (`inst:53-75`, the four death
  yells). Each yell is `MonsterYell` + `PlayDirectSound`. No `Load`, `Save`, `GetData` or `SetData`: the instance keeps no state.
  Conf `mod-crescent-grove.Enable` (default 1).
- **rows** = d6 4c06638cf, `sql/d6/crescent_grove_as_rows.sql` (161 lines, cited `rows:<line>`; trt generator `scripts/tier1_rows.py`
  `:270-345`) with `crescent_grove_restore.sql` (39 lines). `ai_name` EventAI on 30 entries (`rows:22-51`; 92107, 92109, 92110 and 92132
  have it in the base); condition 802001 = type 33 map 802 (`rows:53-57`); broadcast texts 9210701-9211102, chat type 1, the C++ sounds
  (`rows:59-70`); one aggro rule per entry 92100-92133 under 802001 (`rows:72-113`, id entry*100+1) whose step is command 49
  `SCRIPT_COMMAND_ZONE_COMBAT_PULSE` datalong 1 (`rows:119-160`), the four bosses' rules a second step TALK (`rows:127`, `:131`, `:134`,
  `:137`); four death rules, condition 0 (`rows:84`, `:87`, `:89`, `:91`; steps `:128`, `:132`, `:135`, `:138`). 883 Deer is left out
  (`rows:16-17`). **No rule carries an instance-script gate** (no type 62 / 63 condition; D2). cg-rows (trt 6cf382c7, `Claude
  outputs/d6-wip/cg-rows/README.md`) changes this: the 35 aggro rules run under 802002 = AND(43001, 802001), the 4 death rules under
  43001 (CONDITION_INSTANCE_SCRIPTED, type 63, reversed), the summoned Imp 12922 gets rule 1292290, and the restore puts back `ai_name`
  only (D2, D3 for the summons and D6 closed; D7 new). On a rows world map 802 keeps
  `script_name` `instance_crescent_grove`, finds no script and runs `GenericInstanceData` (`Map.cpp:2003-2006`).
- **Core**: `Unit::SetInCombatState` (`Unit.cpp:6570-6630`: `UNIT_FLAG_IN_COMBAT` set at `:6595`, `OnEnterCombat` at `:6620`),
  `Creature::OnEnterCombat` (`Creature.cpp:3367-3390`, the zone script's hook after `UpdateCombatState(true)`),
  `Creature::SetInCombatWithZone` (`Creature.cpp:2707-2770`; the 3 s re-pulse `:930`), `ScriptCommands.cpp:2049-2066` (command 49),
  `ScriptMgr.cpp:3850-3905` (`DoScriptText`: the broadcast sound by `PlayDirectSound` to the set), `CreatureAISelector.cpp:37-110`
  (`selectAI`), `CreatureAI.cpp:230` (a spell list's target: type 0 = the caster itself), `Unit.cpp:10167` (`FindLowestHpFriendlyUnit`:
  the units on the victim's hostile list, the caster included, missing more than 50 % by default), `Commands.cpp:17901-17927`
  (`.debug instancedata`).
- **Same on both sides**: core `sql/base/tw_world_*.sql` plus `sql/database_updates/world` (cited `base:<table> <id>`): `creature`
  (35 entries spawned on 802: 92100-92133 but 92131, and 883), `creature_template` (final values after 20260510092659, a DROP + REPLACE), `creature_ai_events` /
  `_scripts` 2200008-2200010, `creature_spells` 201055-201079 and 25970, `creature_linking_template`, `gameobject`,
  `gameobject_template`, `gameobject_loot_template` 2010860, `areatrigger_teleport` / `_template` 5004, 5005, 5012 (20260513084003),
  `quest_template` 40089-40091, 40147, 40326, `map_template` 802 (20260511211643:4624, `script_name` `instance_crescent_grove`).
  No `creature_groups`, pool, game event, `creature_linking`, quest relation or `creature_movement_template` names a map-802 unit.
- **Old cards** = `Crescent-Grove/Engryss/{a01c,a01i3}` (read; section 2) and their flat copies `Claude outputs/karty/test/a01c.toml`,
  `a01i3.toml` (older header, same checks).

World convention: ONE card per mechanic, the same file run on a C++ world (i1 / i2 / w2: mod-crescent-grove loaded) and on a
rows world (i3 / w1: the module not loaded or cut, the as_rows applied). The world picks the mode; the card neither cleans nor switches
it: no `module load/unload`, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` twin. The C++ is the reference unless proven
wrong (A16); a red rows run beside a green C++ run is a rows defect (section 8.4). A premise failure is "nelze posoudit", not red.
Every card lists both of its runs (green once on a C++ world and once on a rows world).

**World proof.** The module owns no AI class: `.npc aiinfo` at a boss cannot tell the worlds apart (Engryss, Ranathos and Raxxieth carry
EventAI in the base on both). The proof is the instance's store: `.debug instancedata 0 1`, then `.debug instancedata 0`. The C++
`instance_crescent_grove` has no `SetData` / `GetData` (the `InstanceData` defaults: the write does nothing, the read is 0): `Instance
data 0 = 0`. A rows world's `GenericInstanceData` stores it: `Instance data 0 = 1`. The premise accepts either and records the world
(W1). A second read says whether the as_rows is on the world: `.npc aiinfo` at a unit without a base AI name (a Groveweald Warrior
92100, or Fenektis 92111) answers `AIName: EventAI` with the as_rows and an empty AI name without (W2). A C++ world carrying the as_rows
ran both before cg-rows (D2); with cg-rows every rule is gated off where the C++ instance script runs, so it plays once.

Classes: **M** measurable (wire / chat / trt.log / Lua / GM read), **E** eyes (a shot a person judges), **U** unobservable (the reason
given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

## 1. Inventory

### 1.1 Units (map 802)

| Unit | Entry | Spawn guid | Position | HP | AI |
|---|---|---|---|---|---|
| Grovetender Engryss | 92107 | 2565832 (respawn 604800) | 261.576 -148.21 276.333 | 11198 | base EventAI 2200008 (50 %), list 201058; C++ yells `inst:34-37`, `:57-60`; rows `rows:83-84` |
| Elder 'One Eye' | 92105 | 2565833 | 266.3 -158.4 276.3 | 3820 | list 201069; linked to Engryss, flag 2 |
| Elder Blackmaw | 92106 | 2565834 | 262.7 -137.3 276.6 | 4224 | list 201069; linked to Engryss, flag 2 |
| High Priestess A'lathea | 92108 | 2565836 | -308.9 -307.7 295.9 | 13120 | list 201059; no C++ line; rows aggro rule only |
| Keeper Ranathos | 92109 | 2565835 | 122.6 67.9 230.4 | 12825 | base EventAI 2200009, list 201060, npc flags 2; C++ `inst:38-41`, `:61-64`; rows `rows:86-87` |
| Deranged Ancient | 92117 | 6 spawns (85,3; 214,77; 149,-7; 182,1; 159,160; 50,69) | | | list 201068; linked to Ranathos, flag 1, search range 0 (map-wide) |
| Fenektis the Deceiver | 92111 | 2566182 | -510.1 62.3 328.7 | 13713 | no base AI name, list 201062, faction 90; C++ `inst:42-45`, `:65-68`; rows `rows:90-91` |
| Master Raxxieth | 92110 | 2566312 | -659.3 -390.5 352.4 | 18839 | base EventAI 2200010, list 201061, faction 90; C++ `inst:46-49`, `:69-72`; rows `rows:88-89` |
| Warden Liferoot | 92128 | 2566098 | -6.2 -96.0 293.1 | | list 201079 |
| Warden Treeshade | 92129 | 2566099 | -50.7 27.3 297.4 | | list 201079 |
| Speaker Gnarr | 92130 | 2567112 | 367.0 -83.7 263.1 | | faction 82, npc flags 2, flags_extra 524298 (NO_AGGRO + SUMMON_GUARD + PVP); no quest relation |
| Speaker Ragnaf | 92131 | no spawn | | | template only |
| Swordsman Daelus | 92132 | 2567388 | -525.4 -396.5 312.7 | | faction 35, base EventAI with no events, gossip 60180, npc flags 3, flags_extra 524298 |
| Inuvias Brightlance | 92133 | 2567387 | -523.2 -400.6 312.5 | | faction 35, list 25970 (Battle Shout 9128, Disarm 6713), gossip 60181, npc flags 3 |
| Groveweald Warrior | 92100 | 24 (2566322 at 500.9 80.7 261.9) | | 3592 | no list; also lives on map 1 |
| trash | 92101-92104, 92112-92116, 92118-92127 | 403 spawns (T1) | | | lists 201055-201078 (1.15 T1) |
| Deer | 883 | 14 | | | world critter, left out of the rows |

### 1.2 Objects and areatriggers

| What | Entry | Guid / position | Script |
|---|---|---|---|
| Kalanar's Strongbox | 2010860 | 5001319 at 454.7 144.6 264.6 (type 3, lock 43, respawn 5 s) | loot 60472 at -100 (quest 40326), base |
| Crescent Grove (Exit) | 112912 | 4013419 at 585 97 276 (type 5) | `script_name` `custom_dungeon_portal`: registered nowhere in `src/` or `modules/` (no script on either world) |
| Crescent Grove (Collision) | 112913 | 4013418, 4013422 | none |
| Briarthorn / Liferoot | 1621 x3, 2041 x7 | respawn 10800 | herbs, base |
| areatrigger 5004 "Entrance" | | map 1 at 1689.78 -1272.15 161.678, r 3, level 32 | teleport in to 802 579.13 90.7 276.11 o 3.4 |
| areatrigger 5005 "Exit" | | 802 at 585.62 96.658 275.854, r 3 | out to map 1 1722 -1272.6 163.26 o 5.8 |
| areatrigger 5012 "Exit" | | 802 at 585 97 276, r 3 | the same target (two triggers on one door) |

### 1.3 The way in and the outside point

`OUTSIDE = ".go xyz 1722 -1272.6 163.26 1"` (5005 / 5012's target; a01's point), `UNBIND = ".instance unbind 802"`,
`ENTRANCE = ".go xyz 579.1 90.7 276.1 802"` (5004's target). Crescent Grove has no door object: a setup hop to a boss passes no closed
door and is marked `# SETUP`. A load (cg-reload) walks out through 5005 / 5012 (6.5 yd from the landing) and back in through 5004 (32
yd west of the outside point).

`STAND(x, y, z) = ".go xyz <x+8> <y> <z> 802"`: the pull stand point, 8 yd east of a spawn (a level 60 One is outside a level 32-38
unit's aggro radius, which floors at 5 yd). Computed, not walked: section 7. Round 1 (9.4): A'lathea's and Fenektis's stand points are
off their floors; those two pulls are at the spawn itself (`.go creature`, `engage_at_spawn`).

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the instance store answers a write | no `SetData` / `GetData` (`inst`): the read is 0 | `GenericInstanceData` stores it | `.debug instancedata 0 1`, `.gps`, `.debug instancedata 0` at w+2: premise E `Instance data 0 = 0\|Instance data 0 = 1` (records the world) | M | world proof | every card |
| W2 | the as_rows is on the world | `ai_name` '' on 92100 / 92111 (the base) without it | `rows:22`, `:30` | `.npc aiinfo` at the unit (mark `ai`): premise E `AIName: EventAI\|AIName:  (` (records it; the lint's lab proof) | M | world proof | every card |

## 1.5 Grovetender Engryss (92107) and the Elders (92105, 92106), "EN", "EL"

Engryss stands between the two Elders (One Eye 11 yd south, Blackmaw 11 yd north). Linking `base:creature_linking_template` 92105 /
92106 -> master 92107, flag 2 (`FLAG_TO_AGGRO_ON_AGGRO`): an Elder's aggro pulls Engryss; no flag 1, so his aggro does not pull them.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| EN1 | the aggro yell "I am the leader of the tribes, me! The Groveweald shall destroy everyone that gets in the way!" | `inst:34-37` | `rows:63`, `:83`, `:127` | E `I am the leader of the tribes` (chat) in p..a+4, mn 1 mx 1 | M | D2 | cg-engryss |
| EN2 | its sound 30268 | `inst:36` `PlayDirectSound` | broadcast 9210701 via `DoScriptText` | E `sound 2d 30268` in p..a+4, mn 1 mx 1 | M | D2 | cg-engryss |
| EN3 | the death yell "I.. I can see clearly now.. The madness... It's... Over..." | `inst:57-60` | `rows:64`, `:84`, `:128` | E `I.. I can see clearly now` (chat) in d..d+4, mn 1 mx 1 | M | D2 | cg-engryss |
| EN4 | its sound 30270 | `inst:59` | broadcast 9210702 | E `sound 2d 30270` in d..d+4, mn 1 mx 1 | M | D2 | cg-engryss |
| EN5 | at 50 % he says once "The Furbolg must survive! I will do anything to ensure it!" | base 2200008 (event 2, once; text 30005, say) | the same | E `The Furbolg must survive!` (chat) in h..h+3, mn 1 mx 1 | M | = | cg-engryss |
| EN6 | Strike 12057 on the victim at 4 s, every 8 s | base list 201058 | the same | E `12057 by 92107` in a+3..a+6 | M | = | cg-engryss |
| EN7 | Knock Away 10101 at 8 s, every 10-12 s | base list 201058 | the same | E `10101 by 92107` in a+7..a+10 | M | = | cg-engryss |
| EN8 | Rejuvenation 9839 on the friend missing most (> 50 %), himself included, from 14 s, every 24 s | base list 201058 (target 15) | the same | after the push under 50 % (mark `h`): E `9839 by 92107` in h..h+26 | M | = | cg-engryss |
| EL1 | an Elder's pull brings Engryss | base linking flag 2 | the same | One pulls One Eye (mark `p`): E `attack start by 92107` in p..p+5 (mark `a` on it) | M | = | cg-engryss |
| EL2 | the Elders' Chain Heal 14900 on the friend missing more than 50 % | base list 201069 (target 15, 12 s, then 12-20 s) | the same | E `14900 by 92105\|14900 by 92106` in h..h+22 | M | = | cg-engryss |
| EL3 | their loot: 60177 / 60178 (40090 "The Unwise Elders"), 60176 (40089) | base loot | the same | none: loot, outside both module and rows | M | = | none |

## 1.6 High Priestess A'lathea (92108), "AL"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AL1 | Moonfire 23380 at 5 s, every 14 s | base list 201059 | the same | E `23380 by 92108` in a+4..a+7 | M | = | cg-alathea |
| AL2 | Starfire 25298 from 1 s, every 5 s (main ranged, a cast) | base list 201059 | the same | E `25298 by 92108` in a..a+7 | M | = | cg-alathea |
| AL3 | she says and plays nothing at the pull (no C++ case, no rows TALK) | `inst:32-50` (no case) | `rows:79` (the pull only) | F `sound 2d ` in p..a+10 (a `.gps` chat line closes the window) | M | = | cg-alathea |

## 1.7 Keeper Ranathos (92109) and the Deranged Ancients (92117), "KR"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KR1 | the aggro yell "What? Who..Who are you? They wouldn't send you! Ancients, to my side!" | `inst:38-41` | `rows:65`, `:86`, `:131` | E `What? Who..Who are you?` (chat) in p..a+4, mn 1 mx 1 | M | D2 | cg-ranathos |
| KR2 | its sound 30256 | `inst:40` | broadcast 9210901 | E `sound 2d 30256` in p..a+4, mn 1 mx 1 | M | D2 | cg-ranathos |
| KR3 | the death yell "We must.. Stop.. The shadow..." | `inst:61-64` | `rows:66`, `:87`, `:132` | E `We must.. Stop.. The shadow` (chat) in d..d+4, mn 1 mx 1 | M | D2 | cg-ranathos |
| KR4 | its sound 30258 | `inst:63` | broadcast 9210902 | E `sound 2d 30258` in d..d+4, mn 1 mx 1 | M | D2 | cg-ranathos |
| KR5 | at 50 % he says once "The Grove must be protected! You won't stop me!" | base 2200009 (text 30006) | the same | E `The Grove must be protected!` (chat) in h..h+3, mn 1 mx 1 | M | = | cg-ranathos |
| KR6 | Wrath 6780 from 1 s, every 2 s (main ranged) | base list 201060 | the same | E `6780 by 92109` in a..a+5 | M | = | cg-ranathos |
| KR7 | Entangling Roots 11922 at 1 s, every 15-20 s (triggered) | base list 201060 | the same | E `11922 by 92109` in a..a+4 | M | = | cg-ranathos |
| KR8 | Regrowth 8941 on himself at 16 s, every 28 s | base list 201060 (target 0 = the caster, `CreatureAI.cpp:230`) | the same | none: with One alone Wrath (slot 1, a 2 s cast every 2 s) takes every 1.2 s tick and the non-triggered Regrowth is skipped while he casts (`DoSpellsListCasts`); 0 casts in 37 s on both worlds (9.4) | U | = | none |
| KR9 | his pull brings the six Deranged Ancients from the whole map | base linking 92117 -> 92109, flag 1, range 0 | the same | E `attack start by 92117` in p..y (a+4), mn 6; Setup premise `seen 92117 hp` mn 6 (all six streamed, 77-96 yd off the stand point) | M | = | cg-ranathos |
| KR10 | his npc flags 2 (quest giver) with no quest | base template | the same | none: no quest relation names 92109 | M | = | none |

## 1.8 Fenektis the Deceiver (92111), "FK"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| FK1 | the aggro yell "We will serve at the Master's will!" | `inst:42-45` | `rows:69`, `:90`, `:137` | E `We will serve at the Master's will!` (chat) in p..a+4, mn 1 mx 1 | M | D2 | cg-fenektis |
| FK2 | its sound 30252 | `inst:44` | broadcast 9211101 | E `sound 2d 30252` in p..a+4, mn 1 mx 1 | M | D2 | cg-fenektis |
| FK3 | the death yell "You think.. This.... Is the end?" | `inst:65-68` | `rows:70`, `:91`, `:138` | E `You think.. This.... Is the end?` (chat) in d..d+4, mn 1 mx 1 | M | D2 | cg-fenektis |
| FK4 | its sound 30253 | `inst:67` | broadcast 9211102 | E `sound 2d 30253` in d..d+4, mn 1 mx 1 | M | D2 | cg-fenektis |
| FK5 | Sinister Strike 15667 at 4 s, every 6-8 s | base list 201062 | the same | E `15667 by 92111` in a+3..a+6 | M | = | cg-fenektis |
| FK6 | Poisonous Stab 7357 at 8 s, every 18 s | base list 201062 | the same | E `7357 by 92111` in a+7..a+10 | M | = | cg-fenektis |
| FK7 | Blade Flurry 13877 at 28 s, every 15 s | base list 201062 | the same | E `13877 by 92111` in a+27..a+30 | M | = | cg-fenektis |

His AI is the default (`AggressorAI`) on a C++ world without the as_rows and EventAI with it (D5); both run the spell list the same
(`AggressorAI.cpp:66`, `CreatureEventAI.cpp:969`). W2 is read at him.

## 1.9 Master Raxxieth (92110), "RX"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RX1 | the aggro yell "Do you think you can withstand the might of the Burning Legion?" | `inst:46-49` | `rows:67`, `:88`, `:134` | E `Do you think you can withstand the might` (chat) in p..a+4, mn 1 mx 1 | M | D2 | cg-raxxieth |
| RX2 | its sound 30271 | `inst:48` | broadcast 9211001 | E `sound 2d 30271` in p..a+4, mn 1 mx 1 | M | D2 | cg-raxxieth |
| RX3 | the death yell "My death.. Means little in the grand scheme, mortals..." | `inst:69-72` | `rows:68`, `:89`, `:135` | E `My death.. Means little in the grand scheme` (chat) in d..d+4, mn 1 mx 1 | M | D2 | cg-raxxieth |
| RX4 | its sound 30273 | `inst:71` | broadcast 9211002 | E `sound 2d 30273` in d..d+4, mn 1 mx 1 | M | D2 | cg-raxxieth |
| RX5 | at 50 % he says once "Your interference will not stop us!" | base 2200010 (text 30007) | the same | E `Your interference will not stop us!` (chat) in h..h+3, mn 1 mx 1 | M | = | cg-raxxieth |
| RX6 | Cleave 15579 at 4 s, every 8 s | base list 201061 | the same | E `15579 by 92110` in a+3..a+6 | M | = | cg-raxxieth |
| RX7 | Shadow Bolt 12471 at 10 s, every 12 s (triggered) | base list 201061 | the same | E `12471 by 92110` in a+9..a+12 | M | = | cg-raxxieth |
| RX8 | Flamestrike 12468 on a random target not on top, at 14 s | base list 201061 (target 5) | the same | none: with One alone there is no second target, the spell never fires | U | = | none |
| RX9 | his death counts for 40091 "The Crescent Grove" (Alliance) / 40147 "Rooting Out Evil" (Horde) | base `quest_template` (kill 92110 x1) | the same | the quest by `.quest add` per `UnitFactionGroup('player')` (FALLBACK: the givers stand outside); `trtq` waited for up to 10 s after the kill: E `qlog done=1`; `.quest status` by a self pick: E `Quest ID: 40147 - [COMPLETE]` or `40091` (9.4) | M | = | cg-raxxieth |

## 1.10 The Wardens (92128, 92129), "WD"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| WD1 | Wrath 6780 from 1 s, every 3 s (each Warden) | base list 201079 | the same | E `6780 by 92128` in a1..a1+5; E `6780 by 92129` in a2..a2+5 | M | = | cg-wardens |
| WD2 | Entangling Roots 20654 at 6 s, every 26-30 s (each Warden) | base list 201079 | the same | E `20654 by 92128` in a1+5..a1+8; E `20654 by 92129` in a2+5..a2+8 | M | = | cg-wardens |

## 1.11 The zone pull, "ZP"

The module's intent (its README, the C++ `inst:29-30`): every creature of the dungeon that enters combat pulls every player in the
instance into its fight. `SetInCombatState` flags the creature in combat (`Unit.cpp:6595`) before `OnEnterCombat` calls the hook
(`:6620`), so `if (IsAlive() && !IsInCombat())` was false on every ordinary aggro: on a C++ world without the as_rows nothing was
pulled (D1). CG2 (core e293b0bd1) drops `!pCreature->IsInCombat()`: since then the C++ pulls on every aggro, as the rows do (D1 equal;
a C++ world must carry CG2). The rows pull on every aggro (command 49, initial pulse: the creature enters combat with every valid player and pet in the map
and re-pulses every 3 s while it fights). With One alone there is nothing to see: One is the victim already.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ZP1 | a trash unit's pull puts a far player of the group in combat | `inst:29-30` (every aggro since CG2 e293b0bd1) | `rows:76`, `:119` | Two parked about 71 yd away at the entrance; One's Lua on Two's party unit found by name: premises `two=calm` and `vis=1 far=1` at `pk`; polled from `a` up to 6 s, then E `two=combat` with the premise `vis=1 far=1` at `z1` | M | = (D1, CG2) | cg-zone-pull |
| ZP2 | the same for every one of the 34 entries (bosses included) | the same | `rows:76-113` | none: one command on every rule; ZP1 stands for all | M | = (D1, CG2) | none |
| ZP3 | the far player stays in combat while the fight lasts (the 3 s re-pulse) | `Creature.cpp:930` after the pull | `Creature.cpp:930` | E `two=combat` with the premise `vis=1 far=1` at about a+12 | M | = (D1, CG2) | cg-zone-pull |
| ZP4 | who pulls: any creature on map 802 (C++) or 92100-92133 and the summoned Imp 12922 (rows: rule 1292290 under 802002, cg-rows; not 883 Deer) | `inst:29` | `rows:72-113`, cg-rows 1292290 | none: a later card pulls a Deer (the one difference left) | M | D3 (the Deer) | none |

## 1.12 The friendly NPCs, "FR"

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| FR1 | Swordsman Daelus opens gossip 60180 | base template, `gossip_menu` 60180 | walk into reach (3 yd), `gossip_read('daelus')`: E `gossip=` with text (the exact line after section 6 point 12) | M | = | cg-friends |
| FR2 | Inuvias Brightlance opens gossip 60181 | base 60181 | the same: E `gossip=` | M | = | cg-friends |
| FR3 | Speaker Gnarr never aggroes (NO_AGGRO) and has the quest flag with no quest | base flags_extra 524298, npc flags 2 | none: a NO_AGGRO unit's lack of a pull is no read a world changes | M | = | none |
| FR4 | Speaker Ragnaf has no spawn | base `creature` | none: nothing stands | M | = | none |
| FR5 | Inuvias' Battle Shout / Disarm when attacked | base list 25970 | none: a friendly unit; One does not attack it | M | = | none |

## 1.13 Kalanar's Strongbox, "SB"

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| SB1 | the strongbox (lock 43) gives 60472 with 40326 "Kalanar's Mallet" in the log | base `gameobject` 5001319, loot 2010860 (-100) | `.quest add 40326`, a player 3 yd off, click 5001319, auto-loot, bag scan: E `bag 60472=1 end` | M | = | cg-strongbox |

## 1.14 The state after a load ("L")

C++: no `Save` / `Load`; the instance remembers nothing; a dead boss stays dead by the core's saved respawn time (Engryss 604800 s).
Rows: `GenericInstanceData` saves what is written (W1's slot 0); nothing in Crescent Grove writes a slot. Read on i2 / i3 only (unload
delay 20000 ms; 1800000 on i1, w1, w2). Marks: `out`, `in`.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | Engryss stays dead after a load | core respawn save | the same | `.go creature 2565832` (SETUP hop), `TargetByName('Grovetender Engryss')`: E `engryss=dead\|none` at in+12 | M | = | cg-reload |
| L2 | the store across a load: 0 (C++) or W1's 1 (rows, if `instance_data_slot` types slot 0) | none | generic save | none: no mechanic of the dungeon reads a slot; the value is the card's own write (section 6 point 13) | M | = | none |

## 1.15 Trash, objects and areatriggers ("T", "X")

| # | What | Source | Class | Card |
|---|---|---|---|---|
| T1 | trash spell lists: 201055 Lightning Bolt / Healing Wave (92101), 201056 Strike / Hooked Net (92102), 201057 Strike / Demoralizing Shout (92103, 92104), 201063 (92112), 201064 Corruption (92113), 201065 Faerie Fire / Mana Burn (92114), 201066 (92115), 201067 (92116), 201068 (92117, 92127), 201070-201072 (92118-92120), 201073 (92121), 201074 (92122), 201075 (92123), 201076 Shadow Bolt / Summon Imp (92124), 201077 Fire Shield / Immolate / Fireball (92125), 201078 Corruption / Curse of Weakness / Fireball (92126) | base `creature_spells` | M | none: base, the same rows on both worlds; the AI class differs (D5), the list runs the same |
| T2 | two Roaming Felguard paths: 2566199 (12 points), 2566320 (16 points), movement type 2, no waits, no scripts | base `creature_movement` | M | none: base; no wait to zero in an evade |
| T3 | the Felsworn's Summon Imp 11939 makes 12922 | base list 201076 | M | none: base; the Imp pulls the zone on both worlds (C++ hook; rows rule 1292290 under 802002, cg-rows; D3 closed for summons) |
| T4 | herbs (Briarthorn x3, Liferoot x7) | base `gameobject` | M | none |
| T5 | 883 Deer x14 | base | M | none: a critter, left out of the rows (`rows:17`) |
| T6 | the drop quests 40089 (60176 from the furbolgs), 40090 (60177 / 60178, the Elders) | base loot / `quest_template` | M | none: loot |
| T7 | the Blacktalon Trickster's equipment 5760 (2566211, 2566221) | base `creature_addon` | M | none: looks only |
| X1 | 5004 in: lands at 579.13 90.7 | base `areatrigger_teleport` | M | cg-reload (`.gps` at in+2: E `X: 579`) |
| X2 | 5005 / 5012 out: lands at 1722 -1272.6 on map 1 | base | M | cg-reload (`.gps` at out+3: E `Map: 1 (Kalimdor)`, E `Y: -1272.6`; the X is ground-snapped, 1721.965) |
| X3 | 5004's level 32 | base | M | none: One is 60; a level probe is no player act here |
| X4 | the exit portal 112912 with an unregistered `custom_dungeon_portal` | base `gameobject_template` | M | none: type 5 is not usable, the triggers carry the exit; the load-time log line is section 6 point 9 |
| X5 | the two collision objects 112913 | base | M | none: walls only |

## 1.16 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | the zone pull | was dead code on the ordinary aggro (`inst:29-30` after `Unit.cpp:6595`); CG2 e293b0bd1 drops `!pCreature->IsInCombat()`: every aggro pulls | every aggro pulls (`rows:119-160`) | **equal since CG2** (was a C++ defect, high for the module); seen only with two players | ZP1 / ZP3: `two=combat` on both worlds; a C++ world without CG2 goes red |
| D2 | the boss yells and sounds on a C++ world carrying the as_rows | once (`inst`) | before cg-rows the rules fired as well (no instance-script gate); cg-rows: the 35 aggro rules under 802002 = AND(43001, 802001), the 4 death rules under 43001 (type 63 reversed: false where the C++ instance script runs) | **fixed by cg-rows** (was a rows defect, medium: every yell and sound twice) | EN1-EN4, KR1-KR4, FK1-FK4, RX1-RX4 (`mx 1`): green on a C++ world with the gated as_rows; red only where the as_rows from before cg-rows is still applied |
| D3 | who pulls the zone | every creature on 802 (Deer, the summoned Imps) | 92100-92133 and, by cg-rows, the summoned Imp 12922 (rule 1292290 under 802002; its base rule 1292201 kept) | **fixed for the summons by cg-rows**; 883 Deer stays out (a critter living in other zones: EventAI on its template would replace CritterAI everywhere) | nobody (ZP4) |
| D4 | 92100 / 92101 on map 1 | default AI | EventAI (`rows:22-23`); the aggro rule is held to 802, nothing fires there | rows side effect, none | nobody |
| D5 | the AI class of an entry without a base AI name | `AggressorAI` (no as_rows) | EventAI | none: the spell lists run the same | W2 reads it |
| D6 | the restore writes `flags_extra` | | before cg-rows `crescent_grove_restore.sql` set 0 / 524298, a column the as_rows never changed | **fixed by cg-rows**: the restore puts back `ai_name` only (`Dungeon.template_columns`) | nobody |
| D7 | a player's pet or totem in a map-802 fight | the hook calls `SetInCombatWithZone(true)` for every creature entering combat, a pet too: it only logs "Creature entry %u call SetInCombatWithZone but creature cannot have threat list." and returns (`Creature.cpp:2856-2858`) | no rule runs for a pet | none: the same game, one console line more on C++ (cg-rows README) | nobody: no card brings a pet (One is a warrior); a pet in a C++ run would redden FERR with that line |

Equal by construction: the yell texts and sounds per emission (`DoScriptText` plays the broadcast sound by `PlayDirectSound`, the
C++ by `PlayDirectSound`; both to the set), the death rules (condition 0, but the four bosses live only on 802), the base 50 % says, every
spell list, the linking, the quests, the strongbox and the triggers.

## 1.17 Under the loaded module (what the as_rows state adds on a C++ world)

| Rows the package writes | Acts on a C++ world? | Why |
|---|---|---|
| `ai_name` EventAI on 30 entries (`rows:22-51`) | yes | no creature script exists: `selectAI` takes the AI name |
| the aggro rules with command 49 (`rows:72-113`) and the Imp's 1292290 | no, since cg-rows | under 802002 = AND(43001, 802001): 43001 is false while map 802 runs the C++ instance data (before cg-rows they pulled there too) |
| the four bosses' TALK steps and death rules | no, since cg-rows | under 802002 / 43001 (before cg-rows: the yell and the sound twice, D2) |
| condition 802001 | yes | the map check is true on 802 either way; it only gates together with 43001 |

Verdict (cg-rows, trt 6cf382c7): under the loaded module no rule of the package fires; only the template `ai_name` EventAI acts (D5),
and the spell lists run the same. The bosses' 50 % lines (2200008-2200010) are base rows on both worlds. The cards hold `mx 1` and the
C++ behaviour; a red `mx 1` on a C++ world means it carries the as_rows from before cg-rows. Section 6 point 1 asks which worlds carry it.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a01c (103 lines, C++ on i2) | Engryss's aggro yell + sound 30268, death yell + sound 30270 | partly: `min 1` with no `max` (a doubled yell passes, D2); the control `AIName:` cannot tell the worlds (EventAI in the base); the pull and the kill are GM `.damage` | removed: rewritten into cg-engryss |
| a01i3 (99 lines, rows on i3) | the same with `max 1` | yes for the yells; the twin form is gone; its control the same weak one | removed: rewritten into cg-engryss |

Both cards said openly that the zone pull was not checked; cg-zone-pull does it. Rewritten 1 (cg-engryss), new 8, removed 2 (none
kept). The flat copies in `Claude outputs/karty/test/` are not in `MAP.tsv` and stay as history.

## 3. Gap classes (every E and U line)

- **E** (0): every row is a chat line, a wire line, a Lua read or a GM read.
- **U** (1): RX8 (Flamestrike needs a second target not on top of the threat list; One alone). The two-player card does not fight
  Raxxieth: Two would have to stand beside One (the zone pull alone puts him on the list with 0 threat, behind One).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), a level 60 warrior, `.god on` in the setup, for every card except cg-zone-pull.
cg-zone-pull: `party = ["One", "Two"]`, `group = true` (the grouped login recipe: `t1_char` `groups` / `group_member` rows, One 1,
Two 4), Two a player (not GM) parked at the entrance landing for the whole card. GM only for the setup and the reads (`.gm on/off`,
`.god on`, `.instance unbind 802`, `.go creature|xyz`, `.damage`, `.quest add`, `.debug instancedata`, `.npc aiinfo`, `.gps`), each
that stands in for a player act marked `# FALLBACK`. No bot commands.

## 5. Card plan (10 cards: 9 built, 1 held)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| cg-engryss | `Engryss` | i2 (or i1 / w2) | i3 (or w1) | Setup; Pull; Half; Death | W1, W2, EL1, EL2, EN1-EN8 | 150 s |
| cg-alathea | `Alathea` | i2 | i3 | Setup; Fight; Death | W1, W2, AL1-AL3 | 80 s |
| cg-ranathos | `Ranathos` | i2 | i3 | Setup; Pull; Half; Death | W1, W2, KR1-KR7, KR9 | 120 s |
| cg-fenektis | `Fenektis` | i2 | i3 | Setup; Fight; Death | W1, W2 (at him), FK1-FK7 | 100 s |
| cg-raxxieth | `Raxxieth` | i2 | i3 | Setup; Pull; Half; Death | W1, W2, RX1-RX7, RX9 | 120 s |
| cg-wardens | `Wardens` | i2 | i3 | Setup; Liferoot; Treeshade | W1, W2, WD1, WD2 | 90 s |
| cg-zone-pull | `_events` | i2 | i3 | Setup; Park; Pull; Held | W1, W2, ZP1, ZP3 | 100 s |
| cg-friends | `_dungeon` | i2 | i3 | Setup; Daelus; Inuvias | W1, W2, FR1, FR2 | 60 s |
| cg-reload | `_dungeon` | i2 only | i3 only | Setup; Done; Out; In; Reads | W1, W2, L1, X1, X2 | 150 s (+ the wait) |
| cg-strongbox | `_dungeon` | i2 | i3 | Setup; Open | W1, W2, SB1 | 60 s |

Every card runs on both worlds. Expected reds: none once the worlds are current. The C++ worlds need CG2 (core e293b0bd1, D1: without
it cg-zone-pull's C++ run is red); a C++ world carrying the as_rows needs the gated cg-rows package (D2: the pre-gate as_rows doubles
every `mx 1` yell and sound); the rows worlds need cg-rows applied.

### 5.1 Card spec for `cg_cards.py`

Write `test-cases/Crescent-Grove/cg_cards.py` on the pattern of `Maraudon/ma_cards.py` (`jstr` ... `render`, `write_card`,
`update_map`, `pick_alive`, `gm_kill`, `kill_around`, `tidy`, `hp_to`, `new_instance`, `lab_proof`, `slot_read`, `gossip_read`,
`EC`, `FERR`) and `Gnomeregan/gn_cards.py`. `OUTSIDE`, `UNBIND`, `ENTRANCE`, `STAND` as in 1.3. Each card's `[card]`: `dungeon =
"Crescent Grove"`, `suites = ["Crescent Grove"]`, `covers = ["modules/mod-crescent-grove/"]`, `depends` = the module, `rows:CrescentGrove`,
`trt:crates/trt/`; a header comment naming its C++ run and its rows run (5). Quotes cite the row ids. English text. `retire` removes
`Engryss/a01c`, `Engryss/a01i3` and their `MAP.tsv` (lines 103-104) / `INDEX.md` (lines 7-8) entries.

Rules every card keeps:
- **Setup premises, said.** Every Setup states its premises as `premise=True` checks: the unbind answered from outside (a new
  instance), W1 (either value), W2 (either line), the unit's `seen <entry> hp` at the hop. A premise failure is "nelze posoudit".
- **Matchers fit both modes.** A chat clause holds the literal text both the C++ `MonsterYell` and the broadcast text carry (the same
  string, `rows:63-70`); a sound is `sound 2d N` on both; a spell is `X by Y` (triggered ones never `start`).
- **The pull is an engage, not a GM-off pull.** One hops to `STAND(spawn)` with GM on, `.gm off` there (out of the aggro radius), then
  targets the unit and walks in by the runner's melee hold (`{ melee = true }`: trt's own walk; Lua movement is ignored; the hold
  presses no Attack, so no swing is refused at 8 yd); the unit's 5 yd aggro radius pulls him on the walk. The mark `p` is set before
  the walk, `a` on the first `attack start by <entry>` (`wait_for`). A GM hit `.damage 1 1 585` after 10 s without the pull is the
  FALLBACK (`pull_loops`: a silent `until` in combat, 0.5 s x 20, then the GM-hit `until`, 1 s x 4; review F1). A GM sees hidden units and is off threat lists: nothing is pulled or read for combat while GM is on.
- **Positions.** One is placed by `.go xyz` / `.go creature` (GM on) or by walking; never by Lua movement. Ranged reads (Wrath,
  Starfire, Moonfire, Shadow Bolt) come at any range 5-30 yd; One stays in melee. `CheckInteractDistance(u, 4)` = 30 yd, `2` = 11.1 yd.
- **Windows.** Every window opens and closes on marks inside its step; a chat forbid has a `.gps` chat line inside its window; yells
  are read with `anchor_log = "chat"`.
- **Kills.** `hp_to` pushes to 48 % for a 50 % rule (the client rounds up); the boss's death is a gated kill (`until` on
  `UnitName('target')`, `.damage <health_max> 1 585`, FALLBACK). Units the card does not fight die by `gm_kill` (FALLBACK). `.respawn`
  is never used (it needs the corpse selected). An object is read by the wire's `go+` / `go-`, never by `.gobject near` (it lists
  unspawned objects).
- **Timers.** No `creature_movement` wait is read (a waypoint wait counts during a fight and is zeroed by an evade `Reset`). A summon's
  spawn rule fires before `Map::Add`: no summon's spawn line is read.
- **Objects.** Should a later rows fix give an object a use script, it goes in `gameobject_use_generic_script`; no card here reads one.
- FERR from Setup in every card; `.god on` One never dies: no kill line of a boss is read.

**cg-engryss** (W1, W2, EL1, EL2, EN1-EN8), timeout 300. C++ run i2, rows run i3.
- Setup: `OUTSIDE`, `UNBIND`, `ENTRANCE` (new instance, mark `in`), W1 (mark `w`), `.go creature 2565832` (SETUP hop, GM on), lab proof
  at a Groveweald unit near the entrance or Engryss (W2; at Engryss the premise is `AIName: EventAI` on both, so the lint's proof is
  taken at 2566322 before the hop), `seen 92107 hp` premise.
- "Pull": `STAND(266.3, -158.4, 276.3)` = 274.3 -158.4 (One Eye's east side, 16.3 yd from Engryss), `.gm off`, engage One Eye (mark
  `p`), `wait_for` `attack start by 92105` (mark `a`; review F2: Engryss's own line is EL1, a clause, not the wait), hold to a+14. Checks: EL1, EN1, EN2, EN6, EN7.
- "Half": `hp_to('Grovetender Engryss', 48, 'h0', 'h')`, hold to h+26 (Engryss and the Elders heal). Checks: EN5, EN8, EL2.
- "Death": the two Elders by `gm_kill` (FALLBACK: their fight is not the card's), the gated kill of Engryss (mark `d`), `.gps` at d+5.
  Checks: EN3, EN4.

**cg-alathea** (W1, W2, AL1-AL3), timeout 200.
- Setup: new instance, W1, `.go creature 2565836` (SETUP), lab proof at her (W2), `seen 92108 hp` premise.
- "Fight": `.go creature 2565836` (her spawn; round 1: `STAND(-308.9, -307.7, 295.9)` is off her floor), mark `p`, `.gm off`, engage
  (mark `a`), hold to a+10, `.gps` at a+10. Checks: AL1-AL3.
- "Death": gated kill.

**cg-ranathos** (W1, W2, KR1-KR7, KR9), timeout 300.
- Setup: new instance, W1, `.go creature 2565835` (SETUP), lab proof at 2566322 before the hop (W2), `seen 92109 hp` premise,
  `seen 92117 hp` mn 6 premise (KR9).
- "Pull": `STAND(122.6, 67.9, 230.4)`, `.gm off`, engage (marks `p`, `a`), hold to a+22. Checks: KR1, KR2, KR6, KR7, KR9 (KR8 unobservable, 9.4).
- "Half": `hp_to` 48 (mark `h`), `.gps` at h+4. Check: KR5.
- "Death": gated kill (mark `d`); the Ancients are left (they do not die with him). Checks: KR3, KR4.

**cg-fenektis** (W1, W2, FK1-FK7), timeout 250.
- Setup: new instance, W1, `.go creature 2566182` (SETUP), lab proof at Fenektis (W2: `AIName: EventAI` with the as_rows, empty
  without), `seen 92111 hp` premise.
- "Fight": `.go creature 2566182` (his spawn; round 1: `STAND(-510.1, 62.3, 328.7)` falls through his floor), mark `p`, `.gm off`,
  engage (mark `a`), hold to a+31. Checks: FK1, FK2, FK5-FK7.
- "Death": gated kill (mark `d`). Checks: FK3, FK4.

**cg-raxxieth** (W1, W2, RX1-RX7, RX9), timeout 300.
- Setup: new instance, W1, `.quest add 40091` or `40147` by `UnitFactionGroup('player')` (FALLBACK: the givers stand outside), `trtq`
  premise `qlog done=nil`, `.go creature 2566312` (SETUP), lab proof at 2566322 before the hop (W2), `seen 92110 hp` premise.
- "Pull": `STAND(-659.3, -390.5, 352.4)`, `.gm off`, engage (marks `p`, `a`), hold to a+13. Checks: RX1, RX2, RX6, RX7.
- "Half": `hp_to` 48 (mark `h`). Check: RX5.
- "Death": gated kill (mark `d`), `trtq` waited for (1 s x 10), the whole log dumped, `.quest status` by a self pick. Checks: RX3,
  RX4, RX9.

**cg-wardens** (W1, W2, WD1, WD2), timeout 250.
- Setup: new instance, W1, lab proof at 2566322 (W2).
- "Liferoot": `.go creature 2566098` (SETUP), `STAND(-6.2, -96.0, 293.1)`, `.gm off`, engage (marks `p1`, `a1`), hold to a1+9, gated kill.
- "Treeshade": `.gm on`, `.go creature 2566099` (SETUP), `STAND(-50.7, 27.3, 297.4)`, `.gm off`, engage (`p2`, `a2`), hold to a2+9,
  gated kill. Checks: WD1, WD2 (both Wardens). Both `seen` premises count from `h1`: Treeshade, 131 yd from Liferoot, is streamed at
  Liferoot's hop, so his own hop shows no new look (review F4).

**cg-zone-pull** (W1, W2, ZP1, ZP3), timeout 250. `party = ["One", "Two"]`, `group = true`.
- Setup: new instance for the group (One unbinds from outside; Parta groups in Stormwind, so the fresh group has no 802 bind), W1,
  lab proof at 2566322 (W2). Two by `.summon Two`, `.combatstop Two`, `.bot strategy +stay Two` (FALLBACK, a18p's way); premise
  `roster two=party` (Two's party unit found by name, `trttwo`).
- "Park": Two stays at the entrance landing 579.1 90.7 (about 71 yd from One's stand point); One hops `STAND(500.9, 80.7, 261.9)`
  (2566322's east side). Lua at One (mark `pk`): `two=calm|combat vis=0|1 far=0|1` (`UnitAffectingCombat`, `UnitIsVisible`,
  `CheckInteractDistance(u, 4)`): premises `two=calm`, `vis=1 far=1`.
- "Pull": `.gm off`, engage 2566322 (marks `p`, `a`, `pull_loops`); an `until` on Two's flag from `a` (0.5 s x 12), then the read at
  `z1`. Check: ZP1; premise `vis=1 far=1`.
- "Held": wait 9 s (about a+12), the read again; gated kill; `.combatstop Two`, `.bot strategy -stay Two`. Check: ZP3; premise
  `vis=1 far=1`. The expected value on both worlds is `two=combat` (D1 equal since CG2 e293b0bd1).

**cg-friends** (W1, W2, FR1, FR2), timeout 150, world any.
- Setup: new instance, W1, lab proof at 2566322 (W2), `.go xyz -523.0 -393.0 312.6 802` (SETUP, between the two), `.gm off`.
- "Daelus": walk into reach of 2567388, `gossip_read('daelus')`. Check: FR1.
- "Inuvias": walk into reach of 2567387, `gossip_read('inuvias')`. Check: FR2.

**cg-reload** (W1, W2, L1, X1, X2), timeout 420, i2 / i3 only.
- Setup: new instance, W1, lab proof at 2566322 (W2).
- "Done": `.go creature 2565832` (SETUP), the Elders and Engryss by `gm_kill` (FALLBACK: their fight is cg-engryss's), `engryss=dead`
  premise.
- "Out": `ENTRANCE` (SETUP hop back), `.gm off`, `walk_to` 585.6 96.7 (5005 / 5012), `until` not `IsInInstance()` (mark `out`), `.gps`
  at out+3. Check: X2.
- "In": wait 25 s outside (the 20 s unload), `walk_to` 1689.8 -1272.2 (5004), `until` `IsInInstance()` (mark `in`), `.gps` at in+2.
  Check: X1.
- "Reads": `.go creature 2565832` (SETUP), `TargetByName('Grovetender Engryss')`: `engryss=dead|none` at in+12. Check: L1.

**cg-strongbox** (W1, W2, SB1): lock 43 is 'Open Kneeling' (section 6 point 9: no key, no skill), so the player's click opens it.
Setup: new instance, W1, W2, a mallet left in the bag dropped, a self pick, `.quest remove` / `.quest add 40326` (premise `qlog done=nil`),
`.go xyz 452.0 144.6 264.6 802` (SETUP, 3 yd off), `.gm off`. "Open": auto-loot on, out of combat, click 5001319, a bag scan
until 60472 is there (14 s): E `bag 60472=1 end`.

## 6. Open SELECTs (the lab, read-only)

Thirteen points, for the port notes; answers to the port notes, then a
section 6.1 here.

1. `creature_template` (`ai_name`, `script_name`, `spell_list_id`, `faction`, `npc_flags`, `flags_extra`, `gossip_menu_id`,
   `health_max`) of 92100-92133 on i1, i2, w2, i3, w1: which worlds carry `crescent_grove_as_rows.sql` (D2's reach).
2. `map_template` 802 `script_name` per world, and whether i3's core has `instance_crescent_grove` cut (a01's header) or the module unloaded.
3. `conditions` 802001 per world; any type 62 / 63 condition another package wrote that names map 802.
4. `creature_ai_events` / `_scripts` WHERE the creature is 92100-92133, per world (2200008-2200010 and the 38 as_rows rules).
5. `broadcast_text` 30005-30007 and 9210701-9211102 (text, chat type, sound) per world.
6. `creature_linking_template` WHERE `entry` IN (92105, 92106, 92117) (flag, `search_range`).
7. `creature` 2565832-2565836, 2566098, 2566099, 2566182, 2566312, 2566322, 2567387, 2567388, 2567112 (position, spawn times) per world,
   and the six 92117 spawns.
8. `creature_spells` 201058-201062, 201069, 201079, 25970 (`targetParam2` of 9839 and 14900; any lab change of a timer).
9. `gameobject` 5001319 / `gameobject_template` 2010860 (`data0` lock 43, its key or skill if a lock table exists), 112912
   (`script_name`), and whether the world's startup log names `custom_dungeon_portal` as not found.
10. `quest_template` 40089, 40090, 40091, 40147, 40326 (`RequiredRaces`, `ReqCreatureOrGOId*`, `ReqItemId*`, `RequiredMinRepFaction`)
    and their quest relations.
11. `areatrigger_teleport` / `areatrigger_template` 5004, 5005, 5012 per world.
12. `gossip_menu` 60180, 60181 and their `npc_text` (the lines cg-friends reads).
13. `instance_data_slot` WHERE `map` = 802 (L2: whether the generic store types slot 0).

`Instance.UnloadDelay` is known (20000 on i2 / i3, 1800000 on i1 / w1 / w2): no SELECT.

## 7. Notes for the first runs (guesses, said)

- STAND points are the spawn + 8 yd east at the spawn's z, not walked: if one lands in a wall or under the floor, the first run's
  `.gps` at the hop shows it; the builder then moves it along another axis.
- EL1: One Eye stands 11 yd from Engryss; a level 60 One at One Eye's east side is 16.3 yd from Engryss (Blackmaw 24.1 yd), outside
  his 5 yd radius, so his `attack start` comes from the link (or One Eye's call for assistance, the same line), not from proximity. If both Elders and Engryss come at once, the link is still the only path
  that brings Engryss (no flag 1 on the Elders' side).
- EN8 / EL2: target 15 takes the friend on the victim's hostile list missing more than 50 % (`Unit.cpp:10167`; `targetParam2` 0 means
  the default 50). Whether a list spell whose target is missing waits for one or skips its turn is not read: the window h..h+26 holds
  either (Rejuvenation's 24 s repeat).
- KR9: the six Ancients stand 77-96 yd from the stand point, inside the 250 yd instance view: the Setup's premise `seen 92117 hp` mn 6
  proves them streamed, and `attack start by 92117` (not distance-filtered on the wire) is read mn 6 in p..y.
- KR6 / AL2: the casters are main-ranged (flag 8); in melee they cast anyway. If a run shows them backing off, the reads still hold.
- ZP1: `UnitAffectingCombat(u)` reads the unit's own flags; One's client holds Two (`UnitIsVisible`, about 71 yd, inside the 250 yd
  view), so the flag is fresh, and the `vis=1` premise says so at each read. The wire has no line for a player's combat flag. A run
  stopped inside the card leaves Two's `+stay` saved with the bot: `.bot strategy -stay Two` by hand.
- D1: equal since CG2 e293b0bd1 (the hook pulls on every aggro). A C++ world without CG2 shows ZP1 / ZP3 red: that red is the
  world's build, not the card's.
- D2: closed by cg-rows (the gate). On a C++ world still carrying the pre-gate as_rows the `mx 1` clauses go red with two lines in the
  window: that red is the world's data, not the module's.
- Ten cards make ten new instances: at most 5 an hour per account, so the lab spaces them.

## 8. Coverage check (Opus, 2026-11-02)

Board task CG1 box 1. An independent inventory of map 802 from the base SQL and the updates: every `creature` entry spawned on 802
(33 entries of 92100-92133 and 883), its `ai_name`, `script_name`, spell list, linking, group, pool, path; every `gameobject` on 802 with a script, lock,
loot or trap; `areatrigger_teleport` to or from 802; the quests that count a map-802 unit or item; `gossip_menu` 60180 / 60181; against
the module C++ (one name) and the d6 as_rows at 4c06638cf.

### 8.1 Every row to its card

Read by a card: W1, W2, EN1-EN8, EL1, EL2, AL1-AL3, KR1-KR7, KR9, FK1-FK7, RX1-RX7, RX9, WD1, WD2, ZP1, ZP3, FR1, FR2, L1, X1, X2, SB1 (48).
No card: EL3, KR10, ZP2, ZP4, FR3-FR5, L2, T1-T7, X3-X5 (each with its reason), RX8 (U), KR8 (U, round 1).

### 8.2 Rows defects and module defects

- C++ (module) defect 1, D1: the zone pull never runs on an ordinary aggro. A one-line fix (drop `!pCreature->IsInCombat()`, or test
  `CSTATE_COMBAT_WITH_ZONE` instead) for the module task; the maintainer decides.
- Rows defect 1, D2: the as_rows' rules lack an instance-script gate; `tier1_rows.py` adds a type 63 reversed condition (AND with
  802001 for the aggro rules; alone for the death rules).
- Rows defect 2, D3: the pull set leaves out 883 and summons; low, after D1.
- Restore note, D6.
- Status (review, 2026-11-02): D1 closed by CG2 (core e293b0bd1, drops `!pCreature->IsInCombat()`); D2 closed by cg-rows (trt 6cf382c7:
  802002 = AND(43001, 802001) on the 35 aggro rules, 43001 on the 4 death rules); D3 closed for the summons (Imp 12922, rule 1292290),
  the Deer stays out by design; D6 closed (the restore writes `ai_name` only); D7 new, no game difference.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every yell and sound has `mn 1 mx 1` (falls on silence and on a double); the spell reads fall when a list stops; ZP1 falls on a C++ world without CG2; AL3 falls when a yell is added to her; L1 falls if the respawn save breaks |
| 2. GM-set vs played | played: every pull (an engage), the walk out through 5005 / 5012 and in through 5004, the gossips, the strongbox's click. GM-set: the 48 % pushes, the kills, the Elders' and Engryss's deaths in cg-reload, the quests by `.quest add` |
| 3. places a player cannot reach | the STAND points are computed (section 7); every other hop is to a spawn in a door-less dungeon |
| 4. which world | W1 (the store) and W2 (the as_rows) in every Setup; the header names each card's C++ and rows run |
| 5. shortcut kills | every boss is fought to the end of its windows (the Half step included), then a gated kill |
| 6. anchored windows | every window hangs on `p`, `a`, `h`, `d`, `out`, `in` set by the act or a `wait_for` |
| 7. scaled | nothing scaled |
| 8. what the card does not see | RX8 (U); no shot is needed: every row has a line |
| 9. console errors | FERR from Setup in every card; X4's load-time line falls before any card |
| 10. staleness | `depends` = the module, `rows:CrescentGrove`, `trt:crates/trt/` |

## 9. Review

### 9.1 Opus review (CG1 box 2, 2026-11-02)

The builder's `cg_cards.py` at 94b5ba72c, read against section 5.1, the gaps checklist and the Maraudon / Gnomeregan 9.x lessons; the
SHEET brought in line with cg-rows (trt 6cf382c7) and CG2 (core e293b0bd1). Fixed in place:

| # | Finding | Fix |
|---|---|---|
| F1 | the pull: one `until` with the GM hit said on its first tick, before the 8 yd walk-in, so every pull was the FALLBACK (5.1 says after 10 s) | `pull_loops`: a silent `until` in combat (0.5 s x 20), then the GM-hit `until` (1 s x 4); the pull premise window 14 -> 24 s. No `CastSpellByName('Attack')` at 8 yd (a refused swing fails a fight step) |
| F2 | cg-engryss waited for Engryss's attack start: a missing link (EL1) stopped the timeline instead of going red; "19 yd" was 16.3 | waits for One Eye 92105 (the unit One pulls); EL1 stays a clause; hold to a+14; 16.3 yd in the texts |
| F3 | KR9 `mn 1` while all six Ancients (77-96 yd, inside the 250 yd view) are streamed; its window from his own line could miss slaves written the same tick before it | `mn 6` in p..y; Setup premise `seen 92117 hp` mn 6 |
| F4 | cg-wardens: Treeshade's `seen` premise after a fresh `h2`; he is streamed at Liferoot's hop (131 yd), so the premise could never hold | both `seen` premises count from `h1` |
| F5 | cg-zone-pull: a fixed `party1` slot, no proof the flag is fresh, a fixed a+3 read, its own copy of the old pull; the header still called D1 a defect | `trttwo` finds Two by name; each read prints `vis` (`UnitIsVisible`) and `far` (beyond 30 yd) as premises; ZP1 polls from `a` (6 s); the shared `pull_loops`; texts per CG2; the `+stay` leftover named |
| F6 | cg-alathea's kill check quoted "AL3" (no SHEET row) | a premise in a control step, no row id |
| F7 | 26 dead helpers copied from Maraudon, a "Maraudon has no knob boss" comment | removed / corrected |
| F8 | D1 / D2 / D3 / D6 texts, ZP1-ZP4, T3, 1.17, sections 5, 7, 8.2 | updated per cg-rows and CG2; D7 added |

Checked and kept: no clause is starved after the melee stops (the casters have no minimum range and cast in melee; the 50 % lines come
from `hp_to`; Blade Flurry at 28 s and Regrowth at 16 s fall inside their holds; a hold that does not swing kills nothing early);
matchers fit both modes (literal yell text, `sound 2d N`, `X by Y`); no Lua movement; no `.respawn`, no `.gobject near`; an end mark in
every step; FERR from Setup. Lint clean, all 9 dry runs resolve (release trt-0.2.0-aada0077-beb71828b2).

For the first lab round (i2 = C++ with CG2, i3 = rows with cg-rows):
- the STAND points are computed, not walked: the `.gps` after each hop shows a wall or a floor miss;
- the walk-in pull vs the FALLBACK: `trt.log` shows whether the GM-hit `until` said anything; a GM hit on every card means the hold
  stops outside the 5 yd radius;
- KR9 `mn 6` and its premise: if fewer than six are seen, the premise says so (cannot judge), not KR9;
- cg-zone-pull: the `vis=1` premise is the guess that the client keeps a 71 yd party member's flags; Two's `+stay` must be cleared
  if a run stops inside the card;
- cg-reload on i2 / i3 only (the unload delay).

### 9.2 Section 6 answered (the lab, maintainer 1d1d0d40, 2026-11-02)

- Point 1: crescent_grove_as_rows is on all five worlds (34 templates EventAI, 41 events, 45 script rows), the C++ ones too: D2's reach was
  every world. cg-rows (d6 485854dd6, update 20261102050950) gates every rule on 43001, which is (63, flags 1) on all five; on i3 and w1 now,
  the C++ worlds take the same dated update (no restore).
- Point 2: i3 and w1 log 'Script not found: instance_crescent_grove' (the module is not in the rows line); i1, i2, w2 load it.
- Point 9: lock 43 = one slot, lock type 13 'Open Kneeling', no key, no skill. 2010860 has flags 4 (interact condition) and data3 1
  (consumable): usable while its loot holds 60472 for a player with 40326 in the log. cg-strongbox is built (SB1). The startup log of all five
  worlds says 'Script not found: custom_dungeon_portal.' (X4: the triggers carry the exit; no card).
- Points 3-8, 10-13 agree with sections 1-5 (links 92105/92106 -> 92107 flag 2, 92117 -> 92109 flag 1; the quest starters; triggers 5004,
  5005, 5012; menus 60180/60181; no instance_data_slot rows).

### 9.3 Opus review of cg-strongbox (2026-11-02)

The card at 7df88da10, read against the core and the release trt-0.2.0-aada0077-beb71828b2. Fixed in place:

| # | Finding | Fix |
|---|---|---|
| S1 | `{ click = 5001319 }` is a creature's guid (trt `card.rs` `ClickTarget::Creature`; an object is `{ click = { object = N } }`, as dm_cards.py `click`): the runner looks for creature 5001319 and stops "not streamed within 5 s" | `click_object`: `{ click = { object = 5001319 } }` |
| S2 | `.quest remove` / `.quest add` with no name take the server's selection (`ExtractPlayerTarget` Chat.cpp:3512, `GetSelectedPlayer` Chat.cpp:2346); a creature there answers "player not found" and adds nothing. The release's `ClearTarget()` sends a zero selection (benilla `target/click.rs` `clear`), so it held; the card no longer leans on it | a self pick (`TargetUnit('player')`) before them, a clear after, as cg-raxxieth |
| S3 | the premise `qlog done=` also passed a complete 40326: a COMPLETE quest is not INCOMPLETE, so no activate bit and no drop (`HasQuestForItem` Player.cpp:16405), and SB1 would go red on a premise that held | `qlog done=nil` |
| S4 | the default `trash_why` spoke of a pull | the card's own: three Groveweald Warriors 8.4 / 10.7 / 19.2 yd off (level 30-31: the 5 yd minimum radius, Creature.cpp:1984), nothing cleared |

Checked and kept: `.quest add` checks no race (`CanAddQuest` Player.cpp:14682: the log and the source item only), and neither does
the loot (`LootItem::AllowedForPlayer` LootMgr.cpp:408, `HasQuestForItem`): a Horde One gets 40326 and the mallet. Flags 4 is the
client's gate only: the server sets the activate bit while 40326 is INCOMPLETE (`ActivateToQuest` GameObject.cpp:1345, Object.cpp:532),
benilla's cursor needs it (`target/cursor_mode.rs` `highlightable_flags`) and a missing bit is the click's "nothing to do" stop.
The click goes the mouse's route: lock 43 resolves to the client's Opening cast (`resolve_go_action` -> `OpenLock`; benilla's
chest probe uses the same lock 43 'Open Kneeling' on the Worn Wooden Chest); the server checks no interact condition and skips LOS for
flags 4 (Spell.cpp:5945). `.god on` sets no UNIT_FLAG_IMMUNE (Commands.cpp:14365), so `CannotBeUsedUnderImmunity` does not refuse the
chest. `.aoedamage 50000 30` is Commands.cpp:2952, said only while One is in combat. The 14 s bag `until` gives up and goes on
(timeline.rs), so a miss reads `bag 60472=0 end` inside o..oe: red, not a stop. Lint clean, the dry run resolves.

### 9.4 Round 1 (2026-11-02: C++ i2-20261102-052845, rows i3-20261102-052843; cards e6cecf202)

Green on both: cg-zone-pull. Green on C++: cg-wardens, cg-friends. cg-wardens on i3 was refused by trt (slot 5 still held by Onen:
lab), so it has no rows run yet; cg-strongbox was in neither round. No rows defect: every red has a card or lab cause, and each red
seen on both worlds has the same cause on both.

| Card / red | World | Cause and evidence | Class | Fix |
|---|---|---|---|---|
| cg-engryss: no pick (6x) | both | trt's slot renamer (`slot.rs` `map_text`) turns the whole word `One` of every card string into the slot's name: trt.log by-name `Elder 'Onem Eye'` NO MATCH (9x); the client's name is `Elder 'One Eye'` | card | `esc` splits a base name inside a unit's name into two Lua literals (`'Elder \'On' .. 'e Eye\''`); cg-reload's Done had the same silent miss (`Onel`) |
| cg-ranathos KR8 | both | 0 Regrowth 8941 in 37 s, above and under 50 %: Wrath (slot 1, cf 12, a 2 s cast every 2 s) takes every 1.2 s tick of `DoSpellsListCasts`, which skips the non-triggered Regrowth (slot 3, cf 4) while he casts; the C++ casts the same list the same way | card / SHEET | KR8 is U (unobservable with one target); its clause is gone |
| cg-fenektis FK5 / FK6 | both | `STAND(-510.1, 62.3, 328.7)` falls 120 yd: console `[UNDERMAP]` -502.1 62.3 z 207.2 (i3), z 205.9 (i2); he fights One out of reach: no swing, no Sinister Strike or Poisonous Stab, only the self-cast Blade Flurry | card | the pull at his spawn (`engage_at_spawn`, `.go creature 2566182`) |
| cg-fenektis W2 | i3 | a world stall 05:33:43.8-52.9: `.npc aiinfo` (PACKET_PROCESS_WORLD) ran before the selection (CMSG_SET_SELECTION, the map's update) and answered `You should select a creature.` 7 s late | lab, card fragile | `lab_proof`: a `.gps` round trip after the pick (the barrier), the `AIName: ` reply waited for, the premise window 4 -> 22 s |
| cg-friends W1 | i3 | the stall 05:35:02-09: `Instance data 0 = 1` came 6.0 s after the mark `w` (window 5 s) | lab | W1's reply waited for (`wait_for` 20 s), the window 5 -> 22 s |
| cg-raxxieth RX9 | both | `qlog absent` 4.7 s after the kill, though the Setup's premise read `qlog done=nil`; the quest rows are plain (kill 92110 x1), no module or rows hook, the same `trtq` holds in Maraudon: the cause is not proven | card (open) | the read waits up to 10 s for `qlog done=1` (rfd's way), dumps the whole log (`qdump`) and asks the server: E `Quest ID: 40147 - [COMPLETE]` or `40091` by `.quest status` (Commands.cpp:4269); round 2 shows client or server |
| cg-reload X2 | both | the `.gps` reply is ground-snapped: `X: 1721.965210 Y: -1272.607422` on map 1, so `X: 1722` never matched; One landed right | card | E `Map: 1 (Kalimdor)` and `Y: -1272.6` |
| cg-alathea AL1, AL2, Death premise | both | from `STAND(-308.9, -307.7, 295.9)` One drops off her level (1.8 yd in the air, then below); she does not aggro at 2.6 yd, the GM-hit pull brings her, she evades about 4.6 s later (the Smites absorbed, 9617 cast again) and casts nothing; `hp- 92108 0/` never comes | card | the pull at her spawn (`engage_at_spawn`, `.go creature 2565836`) |

Not red, said: cg-zone-pull's `STAND(500.9, 80.7, 261.9)` is `[UNDERMAP]` on both worlds (z about 138) and Treeshade's
`STAND(-50.7, 27.3, 297.4)` on i2 (z 172); both cards passed (the walk-in or the GM-hit pull reached), so they stay; a later red there
moves them to the spawn too.

Rerun: cg-engryss, cg-alathea, cg-ranathos, cg-fenektis, cg-raxxieth, cg-reload on both i2 and i3; cg-friends, cg-wardens on i3
(their Setup changed with `lab_proof` / W1). cg-zone-pull and cg-strongbox take the same Setup change only.

## Mechanic count

67 rows: M 65 (48 read by a card, 17 with no card: EL3, KR10, ZP2, ZP4, FR3-FR5, L2, T1-T7, X3-X5), E 0, U 2 (RX8, KR8). The two old
cards read 4 of the 67 (EN1-EN4), with a01c's yells unbounded above. 10 cards (cg-engryss, cg-alathea, cg-ranathos, cg-fenektis,
cg-raxxieth, cg-wardens, cg-zone-pull, cg-friends, cg-reload, cg-strongbox): 1 rewritten (cg-engryss from a01c / a01i3), 9 new;
the 2 old cards removed. D1 (equal since CG2) and D2 (closed by cg-rows) are read by ZP1 / ZP3 and the `mx 1` clauses; a red there
means a world without CG2 or with the pre-gate as_rows. D3-D7 have no failing read.

### 9.5 Round 2: cg-raxxieth (2026-11-02, rows i3-20261102-055623, cards 5fc85547d)

- Death red, RX9 both clauses: a card fault, not a rows one. The setup picks the quest with GM on, when `UnitFactionGroup('player')` is nil (faction template 35, Player.cpp:3452), so the Alliance One got the Horde quest 40147. After `.gm off` the read asked for the Alliance title and `.quest status 40091`, so it saw `qlog absent` and `[NONE]`. The log dump proves the kill counted: `2=Rooting Out Evil/37/nil/1` (done = 1).
- Fix: the side by One's race (`trtal`, sfk's ALLY_LUA), the same in the setup's add, the title read and the status read. The C++ twin on i2 carries the same fault; both go again.
