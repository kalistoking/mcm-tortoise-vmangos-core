# Sunken Temple (map 109): the audit sheet

Opus 5.5, 2026-11-01 (board ST1 box 1). Same structure as `test-cases/ZulFarrak/SHEET.md` and `test-cases/Uldaman/SHEET.md`.
The sheet behind `st_cards.py` (section 5.1 is its spec). Row ids (AT3, PR6, AV10 ...) are cited in the quotes of the generated cards;
D-numbers are the parity differences of section 1.12. It covers the whole dungeon: every boss (Atal'alarion, the six protectors Zolo,
Gasher, Loro, Hukku, Zul'Lor and Mijan, Jammal'an the Prophet, Ogom the Wretched, Dreamscythe, Weaver, Morphaz, Hazzas, the Shade of
Eranikus, the Avatar of Hakkar, the Spawn of Hakkar), every instance event (the six Atal'ai statues, the protectors' barrier,
Jammal'an's death and the dragons' rise, the Avatar of Hakkar's summoning and its failure, the state after a load), every scripted NPC
(Malfurion Stormrage, the Shade of Hakkar, the Hakkari Bloodkeepers and Minions, the Nightmare Suppressors), every scripted object (the
Atal'ai statues and their traps, the small and big lights, the Idol of Hakkar, the barrier, the two doors, the four Eternal Flames, the
summoning circles, the spell focus) and every areatrigger on map 109.

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (the port notes in the maintainer
repo; answers to the port notes). Sources:

- **C++** = `modules/mod-sunken-temple/src/` in `tortoise-wow_AIBot/tortoise-wow` (1181dev 512f01fe4, read only): `st` =
  `sunken_temple.cpp` (Malfurion, the trigger 4016, the statues), `inst` = `instance_sunken_temple.cpp` (646 lines: the statue order,
  Atal'alarion, the protectors, Jammal'an, Eranikus, the save, `Load`). Entry point `Addmod_sunken_templeScripts`
  (`mod_sunken_temple_loader.cpp`, gated by `mod-sunken-temple.Enable`) calls `AddSC_sunken_temple` and `AddSC_instance_sunken_temple`.
  Four names are registered: `npc_malfurion_stormrage` (`st:61-142`), `at_shade_of_eranikus` (`st:150-173`), `go_atalai_light`
  (`OnUse`, `st:182-193`) and `instance_sunken_temple`. The header's other enums are unused. Malfurion is the module's only creature AI;
  every other boss of the dungeon runs base EventAI or no AI on both worlds. The Avatar of Hakkar's event is not in the C++ at all
  (base rows; `TYPE_MALFURION` `inst:445` and `TYPE_AVATAR` `inst:448` only store).
- **Core** `src/game/Spells/SpellEffects.cpp:2006-2007`: a spell-opened goober runs its `OnUse` twice (D2). Fixed on the trt line
  only (core 73f015a8e, module aedfb20cc on `trt/a25-st-once` / `lab-aedfb20c`; d6 `trt/a25-st-once-d6` 14e33ede0), not on 1181dev.
  `src/game/Maps/ScriptCommands.cpp:40-88`: `SCRIPT_COMMAND_TALK` with `datalong` 0 speaks in the broadcast text's own chat type.
- **rows** = d6 69ebb79f8, `sql/d6/sunken_temple_as_rows.sql` (416 lines, cited `rows:<line>`, trt generator
  `scripts/tier2/sunken_temple.py`) with `sunken_temple_restore.sql` (83 lines). On a rows world map 109 runs `GenericInstanceData`
  with `instance_data_slot` 109 (`rows:397-415`): slots 4-9 flags 17 (`RESET_IN_PROGRESS | SAVE_ON_DONE`), slot 10 flags 20
  (`TRANSIENT | SAVE_ON_DONE`), slot 11 flags 4 (the statue counter, rows only). The file's history in d6: cbc9ea818, d8bc78aa4,
  37bd9cd53. Flags: `src/game/ObjectMgr.h:655-666`.
- **Same on both sides**: core `sql/base/tw_world_*.sql` plus `sql/database_updates/world` (cited `base:<table> <id>`): `creature`,
  `creature_template`, `creature_ai_events` / `_scripts`, `creature_spells`, `event_scripts` 8502 and the 8502xx `generic_scripts`,
  `gameobject`, `gameobject_template`, `gameobject_scripts` 47561-47564, `areatrigger_*`, `broadcast_text`, `script_texts`, `conditions`
  8502-8512.
- **Old cards** = `Sunken-Temple/Atalalarion/{a34e1,a34ed1}`, `Sunken-Temple/Jammalan/{a34e2,a34ed2,a34e3,a34ed3}`,
  `Sunken-Temple/Eranikus/{a34e4,a34ed4}`, `Sunken-Temple/_events/{a34e5,a34ed5}`, `Sunken-Temple/Malfurion/{a34,a34d,ar19}`,
  `Sunken-Temple/_dungeon/b221st` (all 14 read, 2106 lines; section 2).

World convention: ONE card per mechanic, the same file run twice by the lab, on a C++ world (mod-sunken-temple loaded; i1,
i2, w2) and on a rows world (the module not loaded, the as_rows applied; i3, w1). The world picks the mode; the card neither cleans nor
switches it: no `module load/unload` line, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `d` twin. The C++ is the reference:
both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect (section 8.4), never worked around in a card. A
premise failure is "nelze posoudit", not red.

**World proof.** The module owns one AI class, `npc_malfurionAI` (15362). On a rows world 15362 answers `CreatureEventAI` (`rows:71`
sets `ai_name`; the script name is kept). A card carries a GM `.npc summon 15362` and `.npc aiinfo` at him, premise
`npc_malfurionAI|CreatureEventAI`, read on the class token (`N17mod_sunken_temple15npc_malfurionAIE` on a C++ world), never on the
`ScriptName:` line (i3 prints `ScriptName: npc_malfurion_stormrage` too). The module is one switch: every card takes its proof at
Malfurion, summoned at the card's own spot. st-malfurion takes it at the trigger's own Malfurion instead: a summoned one within 50 yd of
4016 would block the trigger's summon (MF13).

**Slots a card may read.** The C++ `GetData` (`inst:544-565`) answers 4 (Atal'alarion's statues), 5 (the protectors), 6 (Jammal'an),
7 (Malfurion), 8 (the Avatar), 9 (Eranikus) and 10 (the flame counter). Slot 11 (the rows' statue counter) is rows-only: no card reads
it. Slot 7 is written by nobody (no card reads it). Slot 4 is never read right after the sixth statue: the C++ keeps 1 in memory
(`inst:355`, D5) while its save holds 3 and the rows hold 3; st-reload reads it after a load, where both give 3.

Classes: **M** measurable (wire / chat / trt.log / Lua / GM read, a value a clause can hold), **E** eyes (a shot a person judges),
**U** unobservable (the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or
"none" and why.

## 1. Inventory

### 1.1 Units (map 109)

| Unit | Entry | Spawn guid | Position | HP | AI |
|---|---|---|---|---|---|
| Atal'alarion | 8580 | 34521 | -473.2 96.5 -189.7 (wander 10) | 16612 | base 858001 (yell 4485 on spawn), list (12887, 6524); C++ `inst:230-238`, `:281-290` / rows 858002 (`rows:135`, `:148-151`), hook 1090034 |
| Zolo / Gasher / Loro | 5712 / 5713 / 5714 | 39843 / 39844 / 39845 | -528.6 130.2 / -528.0 59.5 / -467.2 26.3, z ~-67 | 9170 / 6876 / 6876 | base 5712xx-5714xx (channel 13540, death slot 5 = 3); lists (12058, 12506) / (15580) / (3639, 8242 + threat drop 571403) |
| Hukku / Zul'Lor / Mijan | 5715 / 5716 / 5717 | 39846 / 34522 / 39847 | -405.5 60.5 / -467.4 166.0 / -406.2 131.1, z ~-67 | 8300 / 17782 / 11382 | base 5715xx-5717xx; lists (12279, 12790, 12471, 9081) / (12530) / (8362, 11899; 8148 at aggro, 12492 571706) |
| Jammal'an the Prophet | 5710 | 39737 | -426.7 -85.7 -88.1 | 10130 | base 571001-571011, list (12468, 8376); C++ `inst:386-444` / rows 571012 (`rows:137`, `:153-155`), death hook 1090038 |
| Ogom the Wretched | 5711 | 39827 | -422.4 -90.3 -88.1 | 5886 | no AI, list (12493, 11639, 12471) |
| Dreamscythe | 5721 | 1177976 | -508.8 85.1 -90.9 (movement 2) | 12265 | base 572101 (LOS 80, 6220), 572102 (aggro 4364), list (12884, 12882); C++ `inst:250-271`, `:277-280` / rows 572103 (`rows:136`, `:152`), hook under 229237 |
| Weaver | 5720 | 1177977 | -425.1 105.8 -90.9 (movement 2) | 11460 | no AI, list (12884, 12882); C++ `inst:250-271` / rows hook under 229237 |
| Morphaz / Hazzas | 5719 / 5722 | 33657 / 33658 | -671.6 73.3 / -670.1 68.7 | 11855 / 12265 | no AI, list (12884, 12882) |
| Shade of Eranikus | 5709 | 39842 | -658.4 -35.8 -90.8 | 33982 | base 570901 (slot 9 = 1, 4703), 570902 (11876), list (3391 p10, 12890); flags_extra 3; C++ `inst:240-249`, `:291-297`, `:451-484` / rows 570903 (`rows:138`, `:156-160`), hook 1090035 |
| Nightmare Whelp | 8319 | 33660-33662 | ~-600 90 | | base (pulled by 570903 / `inst:451-484`) |
| Spawn of Hakkar | 5708 | 33621 / 34520 | -531.0 24.0 / -369.8 85.6, z -148.8 | 6876 | no AI, list (12280) |
| Malfurion Stormrage | 15362 | summoned by 4016 (spawn 2902657 outside, section 6) | -662.106 -11.169 -90.835 o 1.52 | 1332500 | C++ `npc_malfurionAI` (`st:61-142`) / rows 1536201-1536202 (`rows:133-134`, `:144-147`) + MAP_TIMER 1090046-1090052 (`rows:264-279`); npc_flags 3 |
| Shade of Hakkar | 8440 | summoned by event 8502 | -466.868 272.312 -90.744 (1200 s) | 5130-5316 | base EventAI 844001-844005, unit_flags 33554752 |
| Avatar of Hakkar | 8443 | the Shade, `UPDATE_ENTRY` (850219) | the circle | 10632 | no AI, list 84430 (6607, 12888) |
| Hakkari Bloodkeeper | 8438 | summoned by 844005 | a random circle | 5985-6202 | list 84380 (11671, 12471) |
| Hakkari Minion | 8437 | summoned by 850200 / the waves | each circle | 1848-1919 | `generic_spell_ai` |
| Nightmare Suppressor | 8497 | summoned by 844004 | event data points | 6840-7088 | base 849701 (point 8: 4547 + 12623), 849702 (death: event data reset under 8512), list 84970 (11672) |
| Mummified Atal'ai / Atal'ai Deathwalker / High Priest | 5263 / 5271 / 5273 | e.g. 39828 -492.8 -54.6, 39738, 39739 | around Jammal'an | | base (pulled by 571012 / `inst:430-444`) |

### 1.2 Objects and areatriggers

| What | Entry | Guid / position | Script |
|---|---|---|---|
| Atal'ai Statue (x6) | 148830-148835 (S, N, SW, SE, NW, NE) | 27898 -515.6 95.3 / 27899 -419.8 94.5 / 28111 -491.4 136.0 / 28112 -491.5 53.5 / 28113 -443.9 136.1 / 28114 -443.4 53.8, z -148.7; spell-opened lock (Opening 6477, 5 s) | C++ `go_atalai_light` (`st:182-193`) -> `inst:131-159`, `:303-356` / rows `gameobject_use_generic_script` 148830-148835 -> 1090040-1090045, flags 2, under 10109000 (`rows:287-321`) |
| Atal'ai Statue traps (type 6, x18) | 148837 / 177484 / 177485 | three at each statue, e.g. S: 315020 / 315021 / 315022 (315020-315037); spells 12354 / 18948 / 18949 | C++ `inst:337-352` (`urand(0,2)`, the closest, `Use(pAtalarion)`) / rows 1090003-1090008 -> cmd 39 among 1090015-1090032 |
| Atal'ai Light SMALL (DND) | 148883 | 315000-315005 at each statue, z -148.7 | C++ the closest 148883 respawned 1 h (`inst:320-335`) / rows 1090009-1090014 respawn by guid for 3600 s |
| Atal'ai Light BIG (DND) | 148937 | 315010-315015 at each statue, z -173 | C++ `DoSpawnAtalarionIfCan` (`inst:103-129`; index `inst:192-199`) / rows 1090033 p4-p9 |
| Idol of Hakkar | 148838 | 399337, -481.0 97.1 -189.7 | C++ `inst:103-129` / rows 1090033 p3 (1 h) |
| Altar of Hakkar | 148836 | 11922, -420.8 94.7 -174.2 | base (quest object) |
| forcefield (Jammal'an's barrier) | 149431 | 399323, -518.2 -85.8 -91.2, state 1 (92 yd from Jammal'an) | C++ `inst:161-203` (open at load if slot 5 DONE), `inst:376-381` / rows 1090037 p0 cmd 80 (`rows:252`), `gameobject_spawn_state` 399323 under 230211 (`rows:390-394`) |
| DOOR1 / DOOR2 | 149432 / 149433 | 399321 -518.2 276.0 / 399322 -415.8 276.0, z -91.2, state 0 | base 850200 (shut at +1 s), 850204 (open on a fail), 844002 (open on the Shade's death or evade) |
| Eternal Flame (x4) | 148418-148421 | 47561 -435.4 248.9 / 47562 -499.1 248.6 / 47563 -499.1 303.5 / 47564 -434.9 303.8 | base `gameobject_scripts` 47561-47564 -> 850220 under 8503 |
| Evil God Summoning Circle (x8) | 148998 | 399162-399188 around -467 274 -90.8 | base 850200 (respawn), 850201 / 850204 (despawn) |
| Evil God Spell Focus (DND) | 148422 | 99877, -467.1 276.6 -90.5; spell focus 424 | the Egg of Hakkar (item 10465) needs it |
| Essence Font | | 14724, -634.4 -51.9 | base (Eranikus's quest object) |
| Areatrigger 4016 | | -662.106 3.831 -90.835, r 20 | C++ `at_shade_of_eranikus` (`st:150-173`) / rows `areatrigger_generic_script` 4016 -> 1090001 under 10109010, flags 1 (`rows:281-285`) |
| Areatriggers 446 / 448 | | the entrance (map 0 -10162.7 -3998.65 -107.98, r 11, level 35) -> map 109 -315.903 100.197 -131.849 / the exit (map 109 -300 99 -127, r 13) -> map 0 -10176.6 -3995.35 -112.185 | base `areatrigger_teleport` |
| Areatriggers 1306 / 1326 | | -496.9 42.7 -91.1 r 25 / -467.5 95.3 -105 r 7 | no relation found (section 6) |

### 1.3 The way in and the outside point

`OUTSIDE = ".go xyz -10176.6 -3995.4 -112.2 0"` (448's exit target in the Swamp of Sorrows, 15 yd from 446's centre, out of its r 11),
`UNBIND = ".instance unbind 109"`, `ENTRANCE = ".go xyz -315.9 100.2 -131.8 109"` (446's target). The old cards' point
(-10190 -3960 -100 map 0) is dropped: it was a parking spot, not the temple's door. A load (st-reload) walks out through 448 and back
through 446.

## 1.4 Atal'alarion and the six statues, "AT"

C++: a statue's spell-opened lock calls `go_atalai_lightAI::OnUse` (`st:182-193`): no instance or slot 4 DONE -> false; else
`SetData64(entry, guid)` and `SetData(TYPE_ATALARION, IN_PROGRESS)` -> `ProcessStatueEvent` (`inst:131-159`): the right statue (the
order S, N, SW, SE, NW, NE = 148830-148835, `inst:36`) gets NO_INTERACT and the closest small light 148883 respawns for 1 h; a wrong one
picks one of 177484 / 177485 / 148837 by `urand(0,2)`, takes the closest of that entry within `INTERACTION_DISTANCE` and `Use`s it on
Atal'alarion (`inst:337-352`); a wrong statue does not reset the counter (a member). The sixth sets DONE and `DoSpawnAtalarionIfCan`
(`inst:103-129`): yell -1109014 (language Troll, sound 5859), visible, flags off, the Idol and the big lights for 1 h. Then `inst:355`
writes IN_PROGRESS over the nested DONE (D5). Rows: 1090040-1090045 (slot 4 = 1, then RIGHT_k 10109041-51 odd / WRONG_k even), wrong
1090003-1090008 (cmd 39: a random third of the trap scripts 1090015-1090032 by guid), right 1090009-1090014 (NO_INTERACT, the statue's
light 315000-315005 for 3600 s, slot 11 + 1), the sixth 1090033 (`rows:228-244`). Marks: `w0` a wrong click, `r1`..`r6` the right
clicks, `ban` the banishment yell, `p` the pull.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AT1 | Atal'alarion is hidden until the sixth statue (not visible, not selectable) | `inst:230-238` | hook 1090034 under 230064 reversed (`rows:323-327`) | F `seen 8580` from Setup to `ban`; Lua `trtpick('Atal\'alarion')` nil at Setup | M | = | st-statues |
| AT2 | a wrong statue springs one trap (one of 12354 / 18948 / 18949) at the player | `inst:337-352` | 1090003-1090008 -> 1090015-1090032 | E `spell 18948 by 177484 hit on player [\|spell 18949 by 177485 hit on player [\|spell 12354 by 148837 hit on player [` mn 1 mx 1 in w0..w0+10 | M | D1, D2 | st-statues |
| AT3 | a wrong statue lights nothing and stays usable: a second wrong click springs a trap again | `inst:337-352` (no flag) | WRONG_k sets no flag | at the GM toggle after w0: E the small light's `go-` line (unlit); the second click `w1`: E the trap lines mn 1 in w1..w1+10 | M | = | st-statues |
| AT4 | a right statue: its small light comes, no trap, the statue no longer interacts | `inst:320-335` | 1090009-1090014 | after each `rN`: F the trap lines in rN..rN+10; at the GM toggle F the statue's light `go-` line (lit); F a trap on a second click of the same statue | M | D2, D10 | st-statues |
| AT5 | a wrong statue between right ones does not reset the order | the counter is a member, not reset (`inst:131-159`) | slot 11 untouched by WRONG_k | S right, NE wrong (`w2`, a trap), then N right (`r2`: F trap, its light) | M | = | st-statues |
| AT6 | the first use sets slot 4 = 1 | `st:190` | 1090040-1090045 p0 | E `Instance data 4 = 1` at w0+8 | M | = | st-statues |
| AT7 | the sixth: "Atal'alarion yells: My banishment is ended! Let the blood flow!" (Troll) + sound 5859 | `inst:103-129` (-1109014) | 1090033 p0 (4485, chat type 1 by the broadcast) | chat E `Atal'alarion yells:` within r6..r6+12 (mark `ban`; the speaker prefix: Troll); E `sound 2d 5859` within r6..r6+12 | M | = | st-statues |
| AT8 | Atal'alarion visible and selectable | `inst:103-129` | 1090033 p1-p2 | E `seen 8580` within ban..ban+6; Lua `trtpick` name at ban+6 | M | = | st-statues |
| AT9 | the Idol of Hakkar 148838 appears for 1 h | `inst:103-129` | 1090033 p3 | E `go+ 148838` within ban..ban+6 | M | = | st-statues |
| AT10 | the six big lights 148937 come for 1 h | `inst:103-129`, index `inst:192-199` | 1090033 p4-p9 by guid | E `go+ 148937` mn 1 within ban..ban+6 | M | D10 | st-statues |
| AT11 | all six statues stop interacting | each right statue's NO_INTERACT | 1090033 p10-p15 | a click on statue S at ban+10 (`a1`): F the trap lines in a1..a1+10; F a second `ban` line | M | = | st-statues |
| AT12 | slot 4 right after the sixth | 1 in memory (`inst:355`), 3 saved | 3 (1090033 p16) | none | M | D5 | none (the C++ value is a defect, 8.4; st-reload reads 3 after a load on both) |
| AT13 | his aggro: "Atal'alarion yells: I'll feast on your bones!" (Troll) + sound 5860 | `inst:281-290` (-1109013) | 858002 under 43001 (`rows:148-149`, 6216 datalong 1) | chat E `Atal'alarion yells:` within p..p+4; E `sound 2d 5860` within p..p+4 | M | = | st-statues |
| AT14 | an aggro while hidden: evade and hidden again | `inst:290-295` | 858002 p2-p3 under 230064 (`rows:150-151`) | none | U | D9 | none (a hidden, unselectable unit is never pulled by a player) |
| AT15 | his fight: Sweeping Slam 12887, Ground Tremor 6524 | list | the same | E `start 12887 by 8580\|start 6524 by 8580\|12887 by 8580\|6524 by 8580` mn 1 in p..p+25 | M | = | st-statues |
| AT16 | his base spawn yell (858001, `EVENT_T_SPAWNED`, 4485) at the grid load, hidden | base | base | none | M | = | none (the same base row on both worlds, before every mark; section 7) |
| AT17 | Atal'alarion rising beside the Idol | | | shot `atalalarion` at ban+5 | E | = | st-statues |

## 1.5 The six protectors and Jammal'an's barrier, "PR"

C++: each protector's base death row sets slot 5 = 3 (`SetData(TYPE_PROTECTORS, DONE)`); `inst:357-385` stores DONE in
`m_auiEncounter[1]` first (`inst:358`, and the DONE save), then checks the six protector guids: all dead -> `DoUseDoorOrButton` on the
barrier and Jammal'an's zone yell -1109005 (sound 5861). Rows: the base row writes slot 5 = 3 the same; the death hooks 5712-5717 ->
1090037 under 109060 (all six dead within 300 yd, 109052-109060; `rows:323-387`): cmd 80 state 0 on 399323, talk 4490 datalong 6 (zone
yell), sound 5861 (`rows:252-254`). Marks: `k1`..`k6` the kills, `p1`..`p6` the pulls.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PR1 | the barrier is shut at the start | base state 1; `inst:161-203` opens it only if slot 5 is DONE | the same; spawn state under 230211 | `.gobject info` E `GO State: 1` in Setup | M | = | st-protectors |
| PR2 | the protectors channel Green Channeling 13540 out of combat, every 2 s | base 5712xx-5717xx | the same | E `13540 by 5716\|start 13540 by 5716` in Setup (Zul'Lor) | M | = | st-protectors |
| PR3 | a pull ends the channel | base (remove 13540 on aggro) | the same | F `13540 by 5716` in p5+3..p5+12 | M | = | st-protectors |
| PR4 | slot 5 = 3 at the sixth death only (ST2) | `inst:357-385` with module fix 8f390b983: DONE stored and saved only when no protector is alive | base death rows' slot 5 = 3 under 109060 (no protector alive) | F `Instance data 5 = 3` after k1 and k5; E `Instance data 5 = 3` after k6 | M | = | st-protectors |
| PR5 | five dead: the barrier still shut, no yell | `inst:360-375` | 109060 fails | F chat `The shield be down` in k1..k5+5; `.gobject info` E `GO State: 1` at k5+3 | M | = | st-protectors |
| PR6 | the sixth dead: "Jammal'an the Prophet yells: The shield be down! Rise up Atal'ai! Rise up!" (zone) + sound 5861 | `inst:376-383` (-1109005, type 6) | 1090037 p1-p2 (4490 datalong 6) | chat E `The shield be down! Rise up Atal'ai! Rise up!` mn 1 mx 1 within k6..k6+5; E `sound 2d 5861` within k6..k6+5 | M | = | st-protectors |
| PR7 | the barrier opens | `DoUseDoorOrButton` (`inst:376-379`) | 1090037 p0 (cmd 80 state 0) | `.gobject info` E `GO State: 0` at k6+4 | M | = | st-protectors |
| PR8 | Zolo: Chain Lightning 12058, 12506 | list | the same | E `start 12058 by 5712\|start 12506 by 5712` mn 1 in p1..p1+15 | M | = | st-protectors |
| PR9 | Gasher: 15580 | list | the same | E `start 15580 by 5713\|15580 by 5713` mn 1 in p2..p2+15 | M | = | st-protectors |
| PR10 | Loro: 3639, Shield Slam 8242 | list, 571403 | the same | E `3639 by 5714\|8242 by 5714` mn 1 in p3..p3+15 | M | = | st-protectors |
| PR11 | Hukku: 12279, 12790, 12471, 9081 | list | the same | E `start 12279 by 5715\|start 12790 by 5715\|start 12471 by 5715\|start 9081 by 5715` mn 1 in p4..p4+15 | M | = | st-protectors |
| PR12 | Zul'Lor: 12530 | list | the same | E `start 12530 by 5716\|12530 by 5716` mn 1 in p5..p5+15 | M | = | st-protectors |
| PR13 | Mijan: Thorns Aura 8148 at aggro, Healing Wave 12492, 8362, 11899 | 571702, 571706, list | the same | `.list auras` at Mijan E `id: 8148 eff: 0 type: ` at p6+3; E `start 12492 by 5717\|start 8362 by 5717\|start 11899 by 5717` mn 1 in p6..p6+15 | M | = | st-protectors |
| PR14 | Loro's threat drop | 571403 | the same | none | U | = | none (One is the only threat) |
| PR15 | a protector whose grid is not loaded counts as dead in the C++ check | `inst:362-369` (`GetCreature` null skipped) | 109052-109060 by range | none | U | = | none (the six stand in one loaded area while One fights them) |

## 1.6 Jammal'an the Prophet, "JM"

C++: Jammal'an's base aggro row sets slot 6 = 1 -> `SetData(TYPE_JAMMALAN, IN_PROGRESS)` (`inst:430-444`) pulls the DB-spawned
5263 / 5271 / 5273 within 150 yd; his base death row sets 3 -> `inst:386-429`: Eranikus selectable, Dreamscythe and Weaver shown,
selectable, on their waypoints, Dreamscythe's yell -1109011. Before: `OnCreatureCreate` (`inst:240-271`) hides Dreamscythe and Weaver
(flags, `MoveIdle`) and makes Eranikus unselectable and asleep while slot 6 is not DONE. Rows: hooks 5709 / 5721 / 5720 under 229237
(`rows:333-345`) -> 1090035 / 1090036; 571012 under 43001 (cmd 68 -> 1090039, `rows:153-155`); death hook 5710 -> 1090038
(`rows:256-263`). Marks: `jp` the pull, `h79`, `h14` the `hp_to` steps, `jd` the death.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| JM1 | before his death: Dreamscythe and Weaver hidden and idle, Eranikus not selectable and asleep | `inst:240-271` | 1090035, 1090036 (`rows:247-251`) | at their places (setup moves, `.gm off`): F `seen 5721` and F `seen 5720` for 6 s; Lua `trtpick('Shade of Eranikus')` nil | M | = | st-jammalan |
| JM2 | the pull: "Jammal'an the Prophet yells: The Soulflayer comes!" + sound 5862, slot 6 = 1 | base 571001 | the same | chat E within jp..jp+4; E `sound 2d 5862`; E `Instance data 6 = 1` at jp+3 | M | = | st-jammalan |
| JM3 | the trolls within 150 yd join the fight | `inst:430-444` (DB guids) | 571012 under 43001 (by entry) | E `attack start by 5263\|attack start by 5271\|attack start by 5273` mn 1 in jp..jp+8 | M | D3 | st-jammalan |
| JM4 | Hex of Jammal'an 12479 + "Join us!" (sound 5864) at 7-12 s, then every 20-25 s | base 571003 | the same | E `12479 by 5710` in jp+6..jp+14; chat E `Join us!` in jp+6..jp+14 | M | = | st-jammalan |
| JM5 | Healing Wave 12492 on himself below 80 % | base 571006 | the same | E `start 12492 by 5710` in h79..h79+16 | M | = | st-jammalan |
| JM6 | at 15 % "Hakkar shall live again!" + sound 5865 | base 571011 | the same | chat E within h14..h14+4 | M | = | st-jammalan |
| JM7 | his kill sound 5863 | base 571010 | the same | none | U | = | none (One never dies) |
| JM8 | his death: slot 6 = 3 | base 571002; `inst:386` | the same | E `Instance data 6 = 3` at jd+3 | M | = | st-jammalan |
| JM9 | "Dreamscythe yells: You know not what you do! We must destroy you for your own good." | `inst:386-429` (-1109011) | 1090038 p4 (4364, chat type 1) | chat E within jd..jd+5 | M | = | st-jammalan |
| JM10 | Dreamscythe and Weaver visible, selectable and on their waypoints | `inst:386-429` | 1090038 p1-p3, p5-p7 | E `seen 5721`, E `seen 5720` in jd..jd+5 (One GM off at the corpse; 9.2); at Dreamscythe's place E `move 5721` mn 2 in dg1..dg1+30 | M | = | st-jammalan |
| JM11 | Eranikus selectable | `inst:386-429` | 1090038 p0 | Lua `trtpick('Shade of Eranikus')` name at jd+8 | M | = | st-jammalan |
| JM12 | his spells 12468, 8376 | list | the same | E `start 12468 by 5710\|start 8376 by 5710` mn 1 in jp..jp+20 | M | = | st-jammalan |
| JM13 | the dragons over the ring after his death | | | shot `dragons` at Dreamscythe's place | E | = | st-jammalan |

## 1.7 Dreamscythe, Weaver and the Shade of Eranikus, "ER"

C++: `OnCreatureEnterCombat` (`inst:275-297`): Dreamscythe -1109012 "Turn back! Do not wake the dreamer!" (type 6, sound 5866);
Eranikus stands. His base aggro row sets slot 9 = 1 -> `SetData(TYPE_ERANIKUS, IN_PROGRESS)` (`inst:451-484`) pulls 5277 / 5280 / 8319 /
5283 within 300 yd. Rows: 572103 (6220 datalong 6, `rows:152`), 570903 (stand, cmd 68 x4, `rows:156-160`), both under 43001. Marks:
`dl` Dreamscythe's line of sight, `dp`, `wp`, `ep` the pulls.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ER1 | Dreamscythe sees the player within 80 yd: "Dreamscythe yells: Turn back! Do not wake the dreamer!" | base 572101 | the same | chat E within the approach (mark `dl` by `wait_for`, timeout 30) | M | = | st-eranikus |
| ER2 | his aggro: the instance's "Turn back! Do not wake the dreamer!" (zone) + sound 5866 | `inst:277-280` | 572103 under 43001 | chat E `Turn back! Do not wake the dreamer!` mn 1 within dp..dp+4; E `sound 2d 5866` within dp..dp+4 | M | = | st-eranikus |
| ER3 | his aggro: "You know not what you do! ..." | base 572102 (4364) | the same | chat E within dp..dp+4 | M | = | st-eranikus |
| ER4 | Dreamscythe's spells 12884, 12882 | list | the same | E `start 12884 by 5721\|start 12882 by 5721\|12884 by 5721\|12882 by 5721` mn 1 in dp..dp+20 | M | = | st-eranikus |
| ER5 | Weaver's spells 12884, 12882 | list | the same | E `12884 by 5720\|12882 by 5720` mn 1 in wp..wp+20 | M | = | st-eranikus |
| ER6 | Eranikus stands up at the pull | `inst:291-297` | 570903 p0 (`rows:156`) | shot `eranikus` at ep+3 | E | = | st-eranikus |
| ER7 | his aggro: slot 9 = 1, "Shade of Eranikus yells: This evil cannot be allowed to enter this world! Come my children!" | base 570901 | the same | E `Instance data 9 = 1` at ep+3; chat E within ep..ep+4 | M | = | st-eranikus |
| ER8 | the dragonkin within 300 yd join (the Nightmare Whelps) | `inst:451-484` (all within range) | 570903 p1-p4 under 43001 | E `attack start by 8319` mn 1 in ep..ep+10 | M | D3 | st-eranikus |
| ER9 | War Stomp 11876 | base 570902 | the same | E `start 11876 by 5709\|11876 by 5709` mn 1 in ep..ep+25 | M | = | st-eranikus |
| ER10 | Deep Slumber 12890, Thrash 3391 | list | the same | E `start 12890 by 5709\|12890 by 5709\|3391 by 5709` mn 1 in ep..ep+30 | M | = | st-eranikus |
| ER11 | his death leaves slot 9 at 1 (nobody writes 3) | no death row, no C++ | the same | none | M | = | none (the same on both; a design note, 8.4) |

## 1.8 Malfurion Stormrage and the trigger 4016, "MF"

C++: `at_shade_of_eranikus` (`st:150-173`): quest 8555 rewarded, 8733 status NONE and not rewarded; a Malfurion within 50 yd of the
player -> true; else `SummonCreature(15362, at.x, at.y - 15, at.z, 1.52, TEMPSUMMON_CORPSE_DESPAWN)`. `npc_malfurionAI` (`st:61-142`):
the constructor removes QUESTGIVER | GOSSIP; in a dungeon `VISIBILITY_OFF` and the text emote -1109000; 3 s visible, roar (emote 15),
cast 20761; 4.5 s bow (emote 2); 6.5 s -1109001 (say); 16.5 s -1109002; 26.5 s -1109003; 34.5 s -1109004; 39.5 s npc flags 3. Rows:
4016 -> 1090001 under 10109010 (45 = 8555 rewarded AND 109012 = 8733 none AND 109013 = no 15362 within 50 yd reversed); 1536201 /
1536202 (`rows:144-147`: flags off, `SET_VISIBILITY` 0, text emote 11191 datalong 2, -> 1090002); the MAP_TIMER chain 1090046-1090052
(`rows:264-279`): 11193-11196 at 6.5 / 16.5 / 26.5 / 34.5 s, flags 3 at 39.5 s. Marks: `t0` One onto 4016, `roar` his first
sighting, `bow`, `say1`.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MF1 | without 8555 rewarded the trigger summons nobody | `st:159-162` | 10109010 (45) | F `seen 15362` over One's walk across 4016 (mark `t4`, t4..t4+12) | M | = | st-eranikus |
| MF2 | with 8733 taken the trigger summons nobody | `st:160` | 109012 | F `seen 15362` in t1..t1+12 | M | = | st-malfurion |
| MF3 | 8555 rewarded, 8733 not taken: Malfurion comes at -662.1 -11.2 -90.8 | `st:168-170` | 1090001 (`rows:166`) | E `seen 15362 hp` within t0..t0+12 (mark `roar`) | M | D4 | st-malfurion |
| MF4 | "The walls of the chamber tremble. Something is happening..." (text emote) | ctor, -1109000 type 2 | 1536201 -> 11191 datalong 2 (`rows:146`) | chat E `The walls of the chamber tremble` within t0..t0+3 | M | = | st-malfurion |
| MF5 | hidden for 3 s | ctor `VISIBILITY_OFF` | `SET_VISIBILITY` 0 (`rows:145`) | F `seen 15362` in t0..t0+2.5 | M | = | st-malfurion |
| MF6 | visible at 3 s | `st` timer 3 s | 1090046 p0 | `roar` (the first `seen`) in t0+2.5..t0+5 (the `wait_for` mark itself) | M | D8 | st-malfurion |
| MF7 | the roar (emote 15) and the cast 20761 at 3 s | `st` timer 3 s | 1090046 p1-p2 | none | U | D8 | none (sent with the visibility change, before the create: the client drops both; i3-20261027-133518) |
| MF8 | the bow (emote 2) at 4.5 s | `st` timer 4.5 s | 1090047 | E `emote 2 by 15362` in roar+0.6..roar+1.8 | M | D8 | st-malfurion |
| MF9 | "Malfurion Stormrage says: Be steadfast, champion. ..." at 6.5 s | -1109001 | 1090048 (11193) | chat E in bow+0.75..bow+2.25 (mark `say1`) | M | D8 | st-malfurion |
| MF10 | his three other lines at 16.5 / 26.5 / 34.5 s | -1109002..-1109004 | 1090049-1090051 (11194-11196) | chat E `Tyrant of the Dream` in say1+8.5..say1+11.5; E `wants nothing more than` in say1+18.5..say1+21.5; E `bring him back into this world` in say1+26.5..say1+29.5; F `Malfurion Stormrage says:` in say1+1..say1+8 | M | D8 | st-malfurion |
| MF11 | his npc flags: 0, then 3 at 39.5 s | ctor, timer 39.5 s | `rows:144`, 1090052 | `.npc info` E `npcFlags: 0.` at say1+2; E `npcFlags: 3.` 7.5 s after his fourth line (9.2) | M | D8 | st-malfurion |
| MF12 | he offers quest 8733 (gossip, quest giver) | base npc_flags, quest relation | the same | click at 3 yd: Lua `GetGossipAvailableQuests()` pairs, `GetNumAvailableQuests()` or the quest title (9.2) | M | = | st-malfurion |
| MF13 | a second pass over 4016 with him within 50 yd summons none | `st:165-166` | 109013 reversed | One walks off 4016 and back (mark `t2`): F a second `seen 15362` in t2..t2+12 (he stays in sight, so no create line repeats) | M | D4 | st-malfurion |
| MF14 | his summon type (C++ corpse despawn) | `TEMPSUMMON_CORPSE_DESPAWN` | 1090001's summon type (section 6) | none | U | D4 | none (he never dies) |
| MF15 | the world proof: `.npc aiinfo` at Malfurion | `npc_malfurionAI` | `CreatureEventAI` (`rows:71`) | premise E `npc_malfurionAI\|CreatureEventAI` | M | = | every card |

## 1.9 The Avatar of Hakkar, "AV"

Base rows on both worlds (no C++; the slots 8 and 10 are the instance store's on either: `TYPE_AVATAR` stores, `TYPE_ETERNAL_FLAME`
is `m_uiFlameCounter`, both answered by `GetData`). The Egg of Hakkar (item 10465, spell focus 424 = 148422) at the focus starts event
8502 under condition 8502 (slot 8 == 0): the Shade of Hakkar 8440 at -466.868 272.312 -90.744 for 1200 s -> 850200 (map event 8502,
success 850201 / fail 850204; slot 8 = 1; the eight circles; +1 s DOOR1 / DOOR2 state 1 and the flames usable; +4 s a minion 8437 at
each circle). The Shade: 844005 a Bloodkeeper at 4-5 s, then every 60-110 s; 844004 at 60 s out of combat a Nightmare Suppressor
(8509-8511); 844001 every 3 s: the third Suppression 12623 hit -> "NOOOO!!" and the event fails; 844002 on death or evade opens the
doors. A flame (`gameobject_scripts` 47561-47564 -> 850220 under 8503, slot 8 == 1): slot 10 + 1, then 850213 / 850215 / 850217 /
850219 under 8504-8507 (slot 10 == 1..4), the flame state 2 at +2 s. Marks: `eg` the Egg, `f1`..`f4` the flames, `av` the Avatar, `ns`
the "NOOOO!!" line.

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| AV1 | the Egg at the focus summons the Shade of Hakkar | event 8502 (cond 8502) | E `seen 8440` within eg..eg+6 | M | = | st-avatar |
| AV2 | slot 8 = 1, the eight circles come | 850200 | E `Instance data 8 = 1` at eg+3; E `go+ 148998` mn 1 within eg..eg+3 | M | = | st-avatar |
| AV3 | at +1 s DOOR1 and DOOR2 shut, the flames usable | 850200 +1 s | `.gobject info` at DOOR1 E `GO State: 1` at eg+4 | M | = | st-avatar |
| AV4 | at +4 s a Hakkari Minion at each circle | 850200 +4 s | E `seen 8437` mn 4 in eg+3..eg+8 | M | = | st-avatar |
| AV5 | a Hakkari Bloodkeeper at 4-5 s (then every 60-110 s) | 844005 | E `seen 8438` in eg+3..eg+8 | M | = | st-avatar |
| AV6 | the Bloodkeeper's loot holds Hakkari Blood (10460) | base loot (section 6) | One walks in on a melee hold, the GM kill, the loot click; Lua bag count of 10460 > 0 after it (9.2) | M | = | st-avatar |
| AV7 | flame 1: slot 10 = 1, sound 5867, 12639, "Shade of Hakkar yells: I DRAW CLOSER TO THIS WORLD!", a minion wave | 850220 -> 850213 | E `Instance data 10 = 1` at f1+3; chat E within f1..f1+4; E `sound 2d 5867` | M | = | st-avatar |
| AV8 | flame 2: slot 10 = 2, sound 5868, "I TASTE THE BLOOD OF LIFE!" | 850215 | E `Instance data 10 = 2` at f2+3; chat E within f2..f2+4 | M | = | st-avatar |
| AV9 | flame 3: slot 10 = 3, sound 5869, "I AM NEAR!" | 850217 | E `Instance data 10 = 3` at f3+3; chat E within f3..f3+4 | M | = | st-avatar |
| AV10 | flame 4: 12639, the Shade becomes the Avatar 8443: "I AM HERE!", "HAKKAR LIVES!"; +1 s 12948; +3 s sound 5871 + "DIE, MORTALS!"; +6 s attackable | 850219 | chat E `I AM HERE!` and `HAKKAR LIVES!` within f4..f4+3; E `DIE, MORTALS!` in f4+2..f4+6; Lua `trtpick('Avatar of Hakkar')` name at f4+7 | M | = | st-avatar |
| AV11 | success: slot 8 = 3, the circles go | 850201 | E `Instance data 8 = 3` at f4+4; E `go- 148998` mn 1 in f4..f4+4 | M | = | st-avatar |
| AV12 | the doors after the success | 844002 on the Shade's death or evade, if 8440's EventAI outlives `UPDATE_ENTRY` | `.gobject info` at DOOR1 at ak+3: E `GO State: 0` | M | = | st-avatar |
| AV13 | the Avatar's fight: 6607, 12888 | list 84430 | E `start 6607 by 8443\|6607 by 8443\|start 12888 by 8443\|12888 by 8443` mn 1 in av..av+25 | M | = | st-avatar |
| AV14 | at 60 s a Nightmare Suppressor; at its point "%s begins casting a counterspell..." and Suppression 12623 at the Shade | 844004, 850214 / 850216 / 850218, 849701 | E `seen 8497` in eg+55..eg+75; chat E `begins casting a counterspell` mn 1 (`wait_for`, timeout 180, mark `cs`) | M | = | st-avatar-fail |
| AV15 | the third Suppression hit: "Shade of Hakkar yells: NOOOO!!", the event fails | 844001 | chat E `NOOOO!!` (`wait_for`, timeout 90 after `cs`, mark `ns`) | M | = | st-avatar-fail |
| AV16 | the fail: slot 8 = 2, slot 10 = 0, the doors open, the circles and the Shade go, the flames come back | 850204 | E `Instance data 8 = 2` and `Instance data 10 = 0` at ns+4; `.gobject info` DOOR1 E `GO State: 0` at ns+5; Lua `trtpick('Shade of Hakkar')` nil at ns+6 | M | = | st-avatar-fail |
| AV17 | a Suppressor's death resets the map event's data (8512) | 849702 | none | U | = | none (the map event's data have no read) |
| AV18 | after a fail the Egg does nothing until a load (slot 8 = 2 fails 8502) | cond 8502 | a second Egg use at ns+10 (`eg2`): F `seen 8440` in eg2..eg2+8 | M | = | st-avatar-fail |
| AV19 | the summoning (circles, Shade, minions) | | shot `summoning` at eg+6 | E | = | st-avatar |
| AV20 | the Egg needs the spell focus | the spell's focus 424 | none | M | = | none (a core spell rule, the same everywhere) |

## 1.10 The other bosses (base rows only; one card each, world any)

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| MO1 | Morphaz's spells 12884, 12882 | list (no AI) | E `12884 by 5719\|12882 by 5719` mn 1 in p..p+20 | M | = | st-morphaz |
| MO2 | Hazzas's spells 12884, 12882 | list (no AI) | E `12884 by 5722\|12882 by 5722` mn 1 in p2..p2+20 | M | = | st-morphaz |
| OG1 | Ogom the Wretched: 12493, 11639, 12471 | list (no AI) | E `start 12493 by 5711\|start 11639 by 5711\|start 12471 by 5711` mn 1 in p..p+20 | M | = | st-ogom |
| SH1 | the Spawn of Hakkar: 12280 | list (no AI) | E `12280 by 5708` mn 1 in p2..p2+20 | M | = | st-ogom |

## 1.11 The state after a load ("L")

C++: every DONE saves `GenSaveDataByType` (types 4-9, B221, `inst:490-502`); `Load` (`inst:592-628`) sets IN_PROGRESS to NOT_STARTED;
`OnObjectCreate` opens the barrier when slot 5 is DONE; `OnCreatureCreate` hides Atal'alarion when `m_auiEncounter[0] != SPECIAL`
(`inst:232`, D7) and hides Dreamscythe / Weaver and puts Eranikus to sleep unless slot 6 is DONE. Rows: slots 4-9 flags 17, slot 10
flags 20, slot 11 flags 4; the create hooks under 230064 / 229237; the barrier's `gameobject_spawn_state` under 230211 (43001 AND
33004). Mark `re` = One back in after the unload.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | the statues' DONE survives a load: slot 4 = 3 | the save at the nested DONE | flags 17 | E `Instance data 4 = 3` at re+4 | M | = | st-reload |
| L2 | Atal'alarion is visible after a load | hidden (`inst:232`) unless module aedfb20cc | shown (1090034 under 230064 reversed fails) | E `seen 8580` in re02..re02+20 (the re-entry walk, One a player; 9.2); Lua `trtpick` name at his floor | M | D7 | st-reload |
| L3 | the protectors' DONE survives: slot 5 = 3, the barrier spawns open | `inst:161-203` | spawn state under 230211 | E `Instance data 5 = 3` at re+4; `.gobject info` E `GO State: 0` at the barrier | M | D6 | st-reload |
| L4 | one protector killed, then a load: slot 5 is not 3, the barrier spawns shut; the other five then open it at the last kill | `inst:357-385` with module fix 8f390b983 (ST2) | the base death rows' slot 5 = 3 under 109060 (st-rows L4) | F `Instance data 5 = 3` and E `GO State: 1` after the first load; E the yell, `Instance data 5 = 3`, `GO State: 0` at the sixth kill | M | = | st-reload (fixed by ST2; 1181dev without 8f390b983 opens it, 8.4) |
| L5 | Jammal'an's DONE survives: slot 6 = 3, Eranikus selectable, Dreamscythe and Weaver shown | `inst:240-271` | the hooks under 229237 do not run | E `Instance data 6 = 3` at re+4; E `seen 5721` in re02..re02+20 (9.2); Lua `trtpick('Shade of Eranikus')` name | M | = | st-reload |
| L6 | a 1 goes back to 0; a FAIL 2 is kept only if a later DONE saved it | `inst:592-628` | flags 17 | none | M | = | none (st-reload has no slot in progress; the Avatar's 2 is AV18's) |
| L7 | the flame counter is never loaded | a member | flags 20 | none | M | = | none (st-reload lights no flame) |
| L8 | the unload itself (the marker: the instance id changes or the console's unload line) | | | the reload control step (bfd-reload, uld-reload, zf-reload) | M | = | st-reload |
| L9 | Malfurion comes again in a new instance life | `st:150-173` reads no slot | 10109010 reads no slot | none | M | = | none (st-malfurion reads the trigger; a load adds nothing) |

## 1.12 Trash, objects and areatriggers (no card)

The same base rows on both worlds, no module line: a card would compare a world with itself.

| # | What | Source | Class | Card |
|---|---|---|---|---|
| T1 | the trash's EventAI (the Atal'ai trolls, the dragonkin, the oozes, the Hakkari Minion's `generic_spell_ai`) | base | M | none (trash; JM3 and ER8 read only their joining) |
| T2 | the paths (the patrols; Dreamscythe and Weaver's waypoints are JM10's) | base `creature_movement` | U | none (a path) |
| T3 | the Altar of Hakkar 148836, the Essence Font, the chests | base | M | none (quest objects and loot) |
| T4 | quests 8555 / 8733 themselves (MF reads only the trigger's test) | base | M | none (quest text and rewards) |
| X1 | areatriggers 446 / 448: the way in and out | base `areatrigger_teleport` | M | st-reload (out and in; Lua `map=` premises) |
| X2 | areatriggers 1306 / 1326 | `areatrigger_template` only | U | none (no relation found locally; section 6 point 9) |

## 1.13 Parity differences (D)

C++ is the reference; a D is a rows detail the rows cannot say, or a defect for the rows package, never worked around in a card.

| D | What differs | C++ | Rows | Seen by |
|---|---|---|---|---|
| D1 | the trap a wrong statue springs | `urand(0,2)` picks an entry, the closest of it within `INTERACTION_DISTANCE`, `Use(pAtalarion)` | cmd 39: a random third of the three trap scripts, by guid | AT2: any of the three spells holds both |
| D2 | the double `OnUse` (core, not the rows) | 1181dev: `SpellEffects.cpp:2006-2007` runs `OnUse` twice: a right statue also springs a trap, a wrong one two; fixed on core 73f015a8e + module aedfb20cc | one generic script per use (K8, flags 2) | AT2 (mx 1), AT4 (F trap): red on a C++ world without the fix, a core defect (section 6 point 5) |
| D3 | who joins Jammal'an's and Eranikus's pulls | the DB-spawned entries within range (summons skipped) | cmd 68 by entry within range (summons too) | JM3, ER8: mn 1 holds both |
| D4 | Malfurion's guard and summon | `GetClosestCreatureWithEntry` 50 yd around the player; `TEMPSUMMON_CORPSE_DESPAWN` | condition 109013 (type 20, 50 yd, reversed); 1090001's summon type | MF3, MF13 hold both; MF14 U |
| D5 | slot 4 right after the sixth statue | 1 in memory (`inst:355`), 3 saved | 3 | AT12: no card reads it; L1 reads 3 after a load |
| D6 | the barrier at a load | `OnObjectCreate` `SetGoState(GO_STATE_ACTIVE)` (`inst:166-170`, only if slot 5 is DONE): state 0 | `gameobject_spawn_state` 399323 state 0 under 230211: state 0 | L3: `GO State: 0` either way (only the C++ event's `DoUseDoorOrButton` leaves the loot state `GO_ACTIVATED`; no read sees it) |
| D7 | Atal'alarion after a load | hidden (`inst:232`: `!= SPECIAL`) on 1181dev; shown with module aedfb20cc | shown | L2: red on a C++ world without aedfb20cc, a module defect |
| D8 | Malfurion's clock | the AI's update diff timer from the summon | MAP_TIMER steps in ms from the summon (1090046-1090052) | MF6, MF8-MF11: the windows hold both (a34e5 green on i2 / i3) |
| D9 | Atal'alarion pulled while hidden | `EnterEvadeMode` and hidden again | 858002 p2-p3 evade and flags under 230064 | AT14: U |
| D10 | which lights come | the closest small light to the statue; the big lights by a creation index (`inst:192-199`) | the statue's own light guid; the six big lights by guid | AT4, AT10: the light `go-` / `go+` reads hold both |
| D11 | the rows' "no C++ instance" guard 43001 | n/a | used at `rows:125`, `rows:135-138`; now written by the file (`INSERT IGNORE`, st-rows `as_rows:123`) | none: never a live defect, 43001 is on all five lab worlds (230 point 3); a file defect, fixed (8.4) |

Equal by construction (no D): the statue order S, N, SW, SE, NW, NE; the chat types: `SCRIPT_COMMAND_TALK` with `datalong` 0 speaks in
the broadcast's chat type (`ScriptCommands.cpp:40-88`), so 4485 and 4364 (chat type 1) are yells like -1109014 and -1109011, and
datalong 6 makes 4490 and 6220 zone yells like -1109005 and -1109012 (the same texts, the same sounds 5861 / 5866); the six-dead test
before the barrier; slots 4-9 saved on a DONE, an IN_PROGRESS back to 0 at a load; Malfurion's quest tests (8555, 8733); the whole
Avatar event and every boss fight but the four instance aggro rules (base rows on both).

## 1.14 Under the loaded module (what the as_rows state adds on a C++ world)

The as_rows keeps every `script_name` (AM1); a script found by name comes first.

| Rows the package writes | Acts on a C++ world that carries them? | Why |
|---|---|---|
| `ai_name` EventAI on 15362 and 1536201-1536202 (`rows:71`, `:133-134`) | no | `npc_malfurionAI` is taken by script name |
| `gameobject_use_generic_script` 148830-148835 (flags 2) | no | 10109000 needs 230121 (`CONDITION_SCRIPT_LOADED` reversed, on the statue): the statue's `go_atalai_light` is loaded, so the row is not handled and `OnUse` runs |
| `areatrigger_generic_script` 4016 (flags 1) | no (in effect) | `at_shade_of_eranikus` returns true when it summons or finds him; where it returns false the quest tests of 10109010 fail too, and after its summon 109013 sees him |
| `creature_ai_events` 858002, 572103, 571012, 570903 | no | 43001 ("no C++ instance on the map") fails on a C++ map |
| `instance_hook_script` 109 | no | the hooks run only on the generic instance (`rows:20`) |
| `gameobject_spawn_state` 399323 | no | 230211 needs 43001 |
| `instance_data_slot` 109 | no effect | read only by the generic store |
| conditions (`INSERT IGNORE`, `rows:108-125`) | as written by whichever package came first | open SELECT 3 |

Verdict: the package is inert on a C++ world.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Replaced by |
|---|---|---|---|
| a34e1 / a34ed1 (`Atalalarion`, 232 / 233) | Atal'alarion hidden (h1-h5), a wrong statue N: exactly one trap and no light; the six in order: the lights, no trap, `Atal'alarion yells:` + 5859 within 12 s of `ban`, targetable, the Idol, a click again springs no trap; the aggro yell + 5860; the world by `npc_malfurionAI` | yes; a C++ / rows twin pair | st-statues (AT1-AT4, AT7-AT9, AT11, AT13) |
| a34e2 / a34ed2 (`Jammalan`, 129 / 130) | the barrier `GO State: 1`; five protectors by `.damage 39999`: still shut, no "The shield be down"; the sixth: the yell and `GO State: 0` | yes; a twin pair; the protectors die to GM hits, not to a fight | st-protectors (PR1, PR5-PR7) |
| a34e3 / a34ed3 (`Jammalan`, 119 / 120) | the pull (a Deathwalker t1 `combat=yes`), the kill by `.damage 39999` `until`, "You know not what you do!" within 45 s, d1 / w1 / e1 targetable, Dreamscythe and Weaver moving | yes; a twin pair | st-jammalan (JM3, JM8-JM11) |
| a34e4 / a34ed4 (`Eranikus`, 112 / 113) | "Turn back! Do not wake the dreamer!" within 10 s of `dpull`; Eranikus stands; a Nightmare Whelp `combat=yes` | yes; a twin pair | st-eranikus (ER2, ER6, ER8) |
| a34e5 / a34ed5 (`_events`, 201 each) | a wrong statue N stays `GO State: 1`, one trap, twice; trigger 4016: `seen 15362 hp` within 12 and forbidden within 2.5, `emote 2 by 15362` at roar+0.6..1.8, "Malfurion Stormrage says: Be steadfast" at bow+1.5 within 0.75, `npcFlags: 3.`; six right statues keep `GO State: 1` and spring no trap | yes; a twin pair; the old outside point and `.go` into the trigger | st-statues (AT2-AT4), st-malfurion (MF3, MF5, MF6, MF8, MF9, MF11) |
| a34 (`Malfurion`, 155) | a module unload / load inside the card, the `.go creature 2902657` spot, the trigger's summon, a second pass gives none | a two-mode card, forbidden by the one-card rule | st-malfurion (MF3, MF13) |
| a34d (`Malfurion`, 122) | a34 for i3 | a world twin | the same |
| ar19 (`Malfurion`, 104) | `.npc summon 15362`; `npcFlags: 0.` then `3.`; the gossip and the quest by a click; the four lines, a forbid before each (s0+5 / +15 / +25 / +33) | yes, on both worlds; but a GM summon, not the trigger | st-malfurion (MF9-MF12) |
| b221st (`_dungeon`, 135) | slots 4 / 6 / 8 across a module unload / load (B221's save by type) | a two-mode card, forbidden; the module load is not the instance's own unload | st-reload (L1, L5, L8) |

All 14 are removed (section 8.2); none is kept as is. `MAP.tsv` (lines 505-518) and `INDEX.md` (lines 343-354, 409, 450) lose their
lines when the builder retires them. Run ids kept for section 7: i2-20261025-195610 / i3-20261025-195610 (a34e1 / a34ed1 green; on i2 a
wrong use wrote two trap lines in one ms), i2-20261025-085635 / i3-20261025-090659 (a34e2-4 / a34ed2-4 green), i2-20261025-070930 (the
traps land about 5 s after the click: Opening 6477), i3-20261027-133518 (Malfurion seen at t0+3.37, the bow 1.465 s later, no emote 15),
i3-20261029-032321 (Atal'alarion aggroes the moment GM drops).

## 3. Gap classes (every E and U line)

- **E** (eyes): AT17 (Atal'alarion rising), JM13 (the dragons), ER6 (Eranikus stands), AV19 (the summoning).
- **U** (unobservable), each with its reason in its row: AT14 (a hidden unit is never pulled), PR14 (One the only threat), PR15 (one
  loaded area), JM7 (One never dies), MF7 (the client drops the roar and the cast), MF14 (he never dies), AV17 (no read of the map
  event's data), T2 (a path), X2 (no relation).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), a level 60 warrior, `.god on` in the setup (the fights are read, not survived). GM only
for the setup and for reads (`.gm on/off`, `.god on`, `.instance unbind 109`, `.go creature|xyz`, `.damage`, `.die`, `.additem`,
`.quest add|remove`, `.debug instancedata`, `.gobject info`, `.list auras`, `.npc info`, `.npc aiinfo`, `.npc summon`, `.combatstop`),
each that stands in for a player act marked `# FALLBACK`. A pull is One at `.gm off` 2 yd from the unit; a click is One at `.gm off`
within 3 yd; no `.go` past the barrier the card has not opened (st-jammalan and st-eranikus open it by the protectors' deaths; st-malfurion's
`.go` to the trigger is a FALLBACK, its trigger reads no instance state). st-malfurion's `[setup]` has `quests_rewarded = [8555]`
(a34e5's); no other card gives 8555. No bot.

## 5. Card plan (10 cards, the whole of the Sunken Temple)

| Card | Group | World | Steps | Measures | Est |
|---|---|---|---|---|---|
| st-statues | `Atalalarion` | both | Setup; Wrong; Order; Sixth; Again; Fight | AT1-AT11, AT13, AT15, AT17 | 300 s |
| st-protectors | `Protectors` | both | Setup; Five; Sixth | PR1-PR13 | 260 s |
| st-jammalan | `Jammalan` | both | Setup; Before; Pull; Fight; Death; Dragons | JM1-JM6, JM8-JM13 | 300 s |
| st-eranikus | `Eranikus` | both | Setup; Walk; Dreamscythe; Weaver; Eranikus | MF1, ER1-ER10 | 320 s |
| st-malfurion | `Malfurion` | both | Setup; Quest taken; Summon; Lines; Quest; Again | MF2-MF6, MF8-MF13, MF15 | 180 s |
| st-avatar | `Avatar` | both | Setup; Egg; Bloodkeeper; Flames; Avatar | AV1-AV13, AV19 | 260 s |
| st-avatar-fail | `Avatar` | both | Setup; Egg; Suppressors; Fail; Egg again | AV14-AV16, AV18 | 360 s |
| st-reload | `_dungeon` | both, i2 or i3 only | Setup; One protector; Out; In; Shut; Rest; Statues; Jammal'an; Out; In; Reads; Control | L1-L5, L8, X1 | 560 s (+ the waits) |
| st-morphaz | `Morphaz` | any | Setup; Morphaz; Hazzas | MO1, MO2 | 120 s |
| st-ogom | `Ogom` | any | Setup; Ogom; Spawn of Hakkar | OG1, SH1 | 260 s (the six protectors and Jammal'an die in Setup) |

"both" = a card whose rows differ between the worlds (the statues, the module's units, the instance's slots and hooks) or that reads a
slot; "any" = no module line and no slot read. The lab runs every card on a C++ and a rows world either way. Known reds: AT2 / AT4 on a
C++ world without core 73f015a8e (D2), L2 on a C++ world without module aedfb20cc (D7); both fixes are on the lab's C++ worlds (230,
section 6 point 5), so neither is expected there. D11 is none: 43001 is on all five lab worlds. PR4 and L4 are ST2's (module
8f390b983, the st-rows L4 gate): red until the lab’s build and the rows apply land, not a known red to keep.

### 5.1 Card spec for `st_cards.py`

Write `test-cases/Sunken-Temple/st_cards.py` on the pattern of `Uldaman/uld_cards.py` (its helpers, `reload_steps` with
`RELOAD_UNLOAD_DELAY_MS` 20000, `GM_HIT = ".damage %d 1 585"`, `plain_boss`, `render`, `write_card`, `update_map`, `retire`) and
`Wailing-Caverns/wc_cards.py` (`gated_dmg`, `gm_kill`, `kill_nearby`, `gossip_read`, `EC`). `OUTSIDE`, `UNBIND`, `ENTRANCE` as in 1.3.
Each card's `[card]`: `dungeon = "Sunken Temple"`, `suites = ["Sunken Temple"]`, `covers = ["modules/mod-sunken-temple/"]`, `depends` =
core module, `rows:Sunken Temple`, `trt:crates/trt/`; `[env] party = ["One"]`, `group = false`. Quotes cite the row ids. Card text, step
names and comments in English. `retire` removes the 14 old cards and their `MAP.tsv` / `INDEX.md` lines.

Rules every card keeps:
- Every Setup opens with the lint's lab proof (`.npc summon 15362`, a pick loop until he is the target (up to 10 s; 9.2), `{mark="ai"}`,
  `.npc aiinfo` at him, `wait 2`), premise E
  `npc_malfurionAI|CreatureEventAI` on the class token; st-malfurion takes it at the trigger's Malfurion (after `say1`).
- Every NPC aura is a `.list auras` read in the form `id: <spell> eff: 0 type: `; a door is `.gobject info` `GO State: N` with One 3 yd
  from it; npc flags are `.npc info` `npcFlags: N.`.
- Every slot is `.debug instancedata N` -> `Instance data N = V`, read after a `.gps` chat line inside the window; only slots 4, 5, 6, 8,
  9, 10; slot 4 never after the sixth statue except in st-reload. No slot write.
- Every kill is an `until` on `UnitName('target')` first; a GM kill of a unit the card does not fight is marked FALLBACK; GM hits are
  `.damage N 1 585`, in steps small enough that an HP event fires at its mark (the client's percent rounds up: push to 78 / 13, not 80 /
  15).
- `.combatstop One` after every pack kill. Hidden units are read by Lua `trtpick` / `trtread` with GM off (the result is nil for a
  hidden unit) and by F `seen <entry>`.
- The player walks into reach (3 yd) before every click and every gossip. A statue click is a 5 s cast (Opening 6477): its windows run
  from the click to +10.
- The lights are read by the GM toggle (`.gm on`, `wait 2`, `.gm off`): an unlit light gets a `go- 148883` line with its guid, a lit one
  none (a34e1's read).
- Every window is bounded by marks inside its step; every chat forbid has a chat line inside its window (a `.gps`); yells that reach
  only chat take `anchor_log = "chat"`. Troll lines (Atal'alarion's 4485 and 6216, language 14) are read by the speaker prefix
  `Atal'alarion yells:` only.
- Triggered or self-cast spells (the traps 12354 / 18948 / 18949, 12479, 12280, 12890) are read as `X by Y`, not `start`.
- Premises are `premise=True`. The `.god on` One never dies: no kill yell or kill sound is read.

**st-statues** (AT1-AT11, AT13, AT15, AT17), timeout 480
- Setup: new instance, `ENTRANCE`, walk down to the statue floor (`.go xyz -467.0 95.0 -148.7 109`, a setup move; the trash within 40 yd
  dies, FALLBACK), lab proof, `.combatstop One`, Lua `trtpick('Atal\'alarion')` nil (AT1).
- "Wrong": `walk_to` statue N (-419.8 94.5), `.gm off`, click (mark `w0`); `.gps` and `.debug instancedata 4` at w0+8; the GM toggle at
  w0+10 (N's light unlit); click N again (mark `w1`). Checks: AT2, AT3, AT6.
- "Order": `walk_to` S (-515.6 95.3), click (mark `r1`), the GM toggle at r1+10; `walk_to` NE (-443.4 53.8), click (mark `w2`); N (mark
  `r2`), SW (`r3`), SE (`r4`), NW (`r5`), each with its F trap window and its light read. Checks: AT4, AT5.
- "Sixth": `walk_to` NE, click (mark `r6`); `wait_for` chat `Atal'alarion yells:` (timeout 14, mark `ban`); shot `atalalarion` at ban+5;
  Lua `trtpick` at ban+6. Checks: AT7-AT10, AT17; F `seen 8580` from Setup to `ban` (AT1).
- "Again": `walk_to` S, click (mark `a1`), `.gps` at a1+10. Check: AT11.
- "Fight": `walk_to` 2 yd from Atal'alarion, pull (mark `p`), hold in melee 25 s, gated kill (16612 HP). Checks: AT13, AT15; FERR from
  Setup.

**st-protectors** (PR1-PR13), timeout 420
- Setup: new instance, `.go xyz -467.0 95.0 -67.0 109` (the protectors' ring, a setup move; check the z in the first run), the trash
  within 40 yd of each protector dies (FALLBACK), lab proof; `.gobject info` at the barrier (`.go xyz -515.0 -80.0 -91.2 109` and back,
  setup moves). Checks: PR1, PR2 (in Setup).
- "Five": for Zolo, Gasher, Loro, Hukku, Zul'Lor in turn: `walk_to` it, pull (mark `pN`), hold in melee 15 s, gated kill (mark `kN`);
  `.debug instancedata 5` at k1+3 (PR3 reads the absence of Zul'Lor's channel in p5+3..p5+12). At k5+3 the barrier's `.gobject info`
  (setup move). Checks: PR3-PR5, PR8-PR12.
- "Sixth": Mijan (mark `p6`), `.list auras` at p6+3, hold 15 s, gated kill (mark `k6`); `.gobject info` at the barrier at k6+4 (setup
  move). Checks: PR6, PR7, PR13; FERR.

**st-jammalan** (JM1-JM6, JM8-JM13), timeout 480
- Setup: new instance, the six protectors die (FALLBACK, quoted "the protectors' fight is st-protectors'": `gm_kill` each at its
  spawn), the barrier's `GO State: 0` is a premise, lab proof.
- "Before": `.go xyz -505.0 85.0 -90.9 109` (Dreamscythe's place, a setup move), `.gm off`, hold 6 s; the same at Weaver's
  (-422.0 105.8); Lua `trtpick('Shade of Eranikus')` from 30 yd of him (setup move). Check: JM1.
- "Pull": walk up past the open barrier to 2 yd from Jammal'an, pull (mark `jp`), `.debug instancedata 6` at jp+3. Checks: JM2-JM4,
  JM12.
- "Fight": `hp_to` 78 % (mark `h79`), hold 16 s, `hp_to` 13 % (mark `h14`), hold 4 s. Checks: JM5, JM6.
- "Death": gated kill (10130 HP, mark `jd`), `.debug instancedata 6` at jd+3, Lua at jd+8. Checks: JM8, JM9, JM11.
- "Dragons": `.go` to Dreamscythe's place (setup move), `.gm off`, hold 10 s, shot `dragons`, the same at Weaver's. Checks: JM10, JM13;
  FERR.

**st-eranikus** (MF1, ER1-ER10), timeout 520
- Setup: new instance, the six protectors and Jammal'an die (FALLBACK, quoted "st-protectors' and st-jammalan's"), lab proof; One has no
  quest 8555.
- "Walk": from Jammal'an's place walk to Eranikus's room over 4016 (mark `t4`). Check: MF1.
- "Dreamscythe": `walk_to` 90 yd from Dreamscythe's path, then towards him; `wait_for` chat `Turn back!` (timeout 30, mark `dl`); pull
  (mark `dp`), hold 20 s, gated kill (12265 HP). Checks: ER1-ER4.
- "Weaver": pull (mark `wp`), hold 20 s, gated kill (11460). Check: ER5.
- "Eranikus": pull (mark `ep`), `.debug instancedata 9` at ep+3, shot `eranikus` at ep+3, hold 30 s in melee, gated kill (33982).
  Checks: ER6-ER10; FERR.

**st-malfurion** (MF2-MF6, MF8-MF13, MF15), timeout 300; `[setup] quests_rewarded = [8555]`
- Setup: new instance, `.go xyz -662.1 -40.0 -90.8 109` (FALLBACK: past the barrier; the trigger reads no instance state, `st:150-173`),
  GM on (areatriggers ignore a GM), `trtpick` helper.
- "Quest taken": `.quest add 8733` (FALLBACK), `.gm off`, walk onto 4016 (mark `t1`), hold 12 s, walk back out, `.gm on`, `.quest remove
  8733`. Check: MF2.
- "Summon": `.gm off`, walk onto 4016 (mark `t0`); `wait_for` wire `seen 15362 hp` (timeout 20, mark `roar`); `wait_for` wire `emote 2
  by 15362` (timeout 6, mark `bow`); `wait_for` chat `Malfurion Stormrage says: Be steadfast` (timeout 6, mark `say1`); `.gm on`, lab
  proof at him (MF15), `.npc info` at say1+2. Checks: MF3-MF6, MF8, MF9, MF11 (0).
- "Lines": hold to say1+35 with a `.gps` each 5 s, `.npc info` at say1+35. Checks: MF10, MF11 (3).
- "Quest": `.gm off`, walk to 3 yd, click (say1+37), the quest Lua. Check: MF12.
- "Again": walk off 4016 (25 yd north) and back on (mark `t2`), hold 12 s. Check: MF13; FERR.

**st-avatar** (AV1-AV13, AV19), timeout 420
- Setup: new instance, `.go xyz -467.0 265.0 -90.7 109` (the summoning room, a setup move; the trash within 40 yd dies, FALLBACK), lab
  proof, `.additem 10465` (FALLBACK: the Egg comes from a quest), `walk_to` 3 yd from the focus.
- "Egg": use the Egg (mark `eg`), `.debug instancedata 8` at eg+3, `.gobject info` at DOOR1 at eg+4 (a setup move and back), shot
  `summoning` at eg+6. Checks: AV1-AV4, AV19.
- "Bloodkeeper": pick the Bloodkeeper, gated kill, loot, the item Lua. Checks: AV5, AV6. `.additem 10460 3` (FALLBACK: three more
  Bloodkeepers would take minutes; the Suppressors come at 60 s).
- "Flames": `walk_to` each flame and click (marks `f1`..`f4`, 6 s apart), `.debug instancedata 10` at fN+3, the minions killed by
  `kill_nearby` (FALLBACK) between. Checks: AV7-AV11.
- "Avatar": pick the Avatar at f4+7 (mark `av`), hold 25 s, gated kill (10632, mark `ak`), `.gobject info` at DOOR1 at ak+3. Checks:
  AV12, AV13; FERR.

**st-avatar-fail** (AV14-AV16, AV18), timeout 600
- Setup as st-avatar. "Egg": use (mark `eg`), then a walk to -467.0 246.0 (30 yd south of the focus, inside condition 237's 50 yd);
  One stays a player (god on): a GM fails map event 8502 at once (9.2). "Suppressors": hold;
  `wait_for` chat `begins casting a counterspell` (timeout 180, mark `cs`). "Fail": `wait_for` chat `NOOOO!!` (timeout 90, mark `ns`),
  `.debug instancedata 8` and `10` at ns+4, `.gobject info` DOOR1 at ns+5, Lua at ns+6. "Egg again": a walk back to the focus, `.additem 10465`
  (FALLBACK), use (mark `eg2`), hold 8 s. Checks: AV14-AV16, AV18; FERR.

**st-reload** (L1-L3, L5, L8, X1), timeout 600 (+ the wait), i2 or i3 only (UnloadDelay 20000 there; 1800000 on i1 / w1 / w2)
- Setup: new instance, lab proof. "Statues": the six in order (clicks, as st-statues' "Order", no reads), the yell is a premise.
  "Protectors": the six die (FALLBACK). "Jammal'an": dies (FALLBACK); premises `Instance data 5 = 3`, `Instance data 6 = 3`.
- "Out": walk out through 448 (`ENTRANCE` then into it); `reload_steps` (the unload delay, the marker). "In": through 446 (mark `re`).
  "Reads": `.debug instancedata 4`, `5`, `6` at re+4; `.gobject info` at the barrier; at the statue floor E `seen 8580` and the Lua; at
  Dreamscythe's place E `seen 5721`; the Eranikus Lua. Checks: L1-L3, L5; the control step (L8).

**st-morphaz**, **st-ogom** (`plain_boss`): Setup at the spawn (`.go xyz` 3 yd off, the pack dies, FALLBACK), pull (mark `p`), hold 20 s,
gated kill (`health_max` from 1.1); then the second unit (Hazzas; the Spawn of Hakkar 33621 at -531.0 24.0 -148.8) the same (mark `p2`).
Ogom stands by Jammal'an behind the barrier: st-ogom's Setup kills the six protectors first (FALLBACK).

## 6. Open SELECTs (the lab, read-only)

The questions are in the port notes; the answers go to
the port notes and then to a section 6.1 here. Points, in short:

1. `creature_template` 15362, 8580, 5709, 5710, 5720, 5721, 5712-5717, 8440, 8443, 8497 on each world (`ai_name`, `script_name`,
   flags): which carry the package.
2. `instance_data_slot` WHERE `map` = 109 (the flags 17 / 20 / 4 the L rows rest on).
3. `conditions` 43001 (D11: does any package on the world write it?), 230121, 230064, 229237, 33003, 33004, 230211, 10109000,
   10109010, 109012, 109013, 109020, 109052-109060, 8502-8512.
4. `gameobject_spawn_state` WHERE `guid` = 399323, and `gameobject` 399323 / 399321 / 399322 (`state`).
5. The core and module build on each lab world: are core 73f015a8e and module aedfb20cc in (D2, D7)?
6. `spell_template` of the item 10465's spell (which event it sends: 8502?), 12639, 12948, 12623, 20761, 12354, 18948, 18949; `lock`
   520 (the flames) and the statues' lock.
7. `item_template` 10460 / 10465 and the loot of 8438 (AV6).
8. `creature_ai_events` / `_scripts` of 8440, 8443, 8497 (does 844002 outlive `UPDATE_ENTRY` to 8443: AV12).
9. `areatrigger_*` / `scripted_areatrigger` 1306 / 1326.
10. `health_max` of every boss of 1.1 on the worlds (the gated kills).
11. `map_template` 109 `script_name` per world.
12. `quest_template` 8555 / 8733 and Malfurion's quest relations and gossip (MF12).
13. `creature` 2902657 (the old cards' Malfurion spot) and `generic_scripts` 1090001's summon type (D4).
14. `creature_movement` of 1177976 / 1177977 (JM10's `move` read).

`Instance.UnloadDelay` is known (20000 on i2 / i3, 1800000 on i1 / w1 / w2): no SELECT.

## 7. Notes for the first runs (guesses, said)

- AT2 / AT4 (D2): i2-20261025-195610 wrote two trap lines in one ms on a wrong use and a34e1 still passed: the old count read them as one.
  With `mx 1`, a C++ world on 1181dev's core is red on AT2 and AT4: that red is the core's D2, not the rows. Section 6 point 5 names the
  core of each world before the run is judged.
- AT3 / AT4: the light read by the GM toggle is a34e1's; the `go-` line's guid form is the old card's. Traps land ~5 s after the click
  (i2-20261025-070930): every trap window is click..click+10.
- AT7: the base 858001 (AT16) yells 4485 at Atal'alarion's grid load, before any mark: the clause counts `Atal'alarion yells:` only from
  r6. If his grid loads with the first visit to the statue floor, a 4485 line may sit in Setup: no forbid on it.
- AT10: six `go+ 148937` lines are expected; the clause holds mn 1 (the big lights may already be in sight before the sixth).
- AT13: Atal'alarion aggroes the moment GM drops (i3-20261029-032321): st-statues stays `.gm off` from Setup on, so the pull is the walk.
- JM4: Hex of Jammal'an on the lone One may take control from the card for its duration; the hold steps press nothing in jp+6..jp+16.
- JM1 / JM10: Dreamscythe and Weaver are ~190 yd from Jammal'an: the reads need a setup move to their places; their yell (300 yd) reaches
  One at Jammal'an.
- ER1: the base LOS row fires on both worlds; on a rows world without 43001 (D11) ER2 still sees ER1's line if the windows overlap: ER2's
  window starts at `dp`, after `dl`'s line.
- ER8: if the whelps stand farther than visibility, `attack start by 8319` may not reach the client: the fallback read is `.npc info` at
  a whelp (a34e4's `combat=yes`).
- MF4: the text emote of a hidden Malfurion may not reach the client; if the C++ run misses it, MF4 becomes U.
- AV6: the Bloodkeeper's Hakkari Blood drop rate is section 6 point 7; if it is not 100 %, AV6 becomes "nelze posoudit" on a miss.
- AV12: whether 844002 survives `UPDATE_ENTRY` is a guess; if the doors stay shut after the Avatar on both worlds, it is a base defect
  (8.4), not parity.
- AV14: the first Suppressor comes at 60 s out of combat, then walks to its point: the 180 s timeout is generous.
- st-reload: 6 + 6 + 1 kills and the walk in and out: the 600 s timeout plus the unload wait.
- The 10 cards make 10 new instances: at most 5 an hour per account, so the lab spaces them.
- A `creature_ai_*` change on a lab world needs a world restart before the next run (trt `type5-skip-missing` README, 4966d01e).

## 8. Coverage check (Opus, 2026-11-01)

Board task ST1 box 1. An independent inventory of map 109 from the base SQL and the updates: every `creature` entry with a script name,
an EventAI, a spell list, a path or a summon; every `gameobject` with a script, lock, event or spawn state; `areatrigger_template`,
`areatrigger_teleport`, `scripted_areatrigger`, the generic areatrigger script, `event_scripts` 8502, `instance_data_slot`; against the
module C++ (4 names) and the d6 as_rows at 69ebb79f8.

### 8.1 Every row to its card

| Rows | Card |
|---|---|
| AT1-AT11, AT13, AT15, AT17 | st-statues |
| AT12, AT16 | none (M: D5 a C++ defect / the same base row on both) |
| AT14 | none (U) |
| PR1-PR13 | st-protectors |
| PR14, PR15 | none (U) |
| JM1-JM6, JM8-JM13 | st-jammalan |
| JM7 | none (U) |
| MF1, ER1-ER10 | st-eranikus |
| ER11 | none (M, the same on both; 8.4) |
| MF2-MF6, MF8-MF13 | st-malfurion |
| MF7, MF14 | none (U) |
| MF15 | every card (the world proof) |
| AV1-AV13, AV19 | st-avatar |
| AV14-AV16, AV18 | st-avatar-fail |
| AV17 | none (U) |
| AV20 | none (M, a core spell rule) |
| MO1, MO2 / OG1, SH1 | st-morphaz / st-ogom |
| L1-L3, L5, L8, X1 | st-reload |
| L4, L6, L7, L9 | none (M: the same on both / nothing a reload adds) |
| T1, T3, T4 | none (M: trash, objects, quests; the same rows on both worlds) |
| T2, X2 | none (U) |

### 8.2 Verdict per card

| Card | Verdict |
|---|---|
| a34e1, a34ed1 | remove (merge): a C++ / rows twin pair; one card st-statues keeps their reads |
| a34e2, a34ed2 | remove (merge): a twin pair; st-protectors keeps their reads and fights the six |
| a34e3, a34ed3 | remove (merge): a twin pair; st-jammalan |
| a34e4, a34ed4 | remove (merge): a twin pair; st-eranikus |
| a34e5, a34ed5 | remove (rewrite): a twin pair and two mechanics in one card; the statues to st-statues, Malfurion to st-malfurion |
| a34, a34d | remove: a two-mode card and its world twin; the trigger and the second pass to st-malfurion |
| ar19 | remove (rewrite): a GM summon in place of the trigger; its line windows and the flags to st-malfurion |
| b221st | remove (rewrite): a module unload and load; the save to st-reload (the instance's own unload) |
| st-statues, st-protectors, st-jammalan, st-eranikus, st-malfurion, st-reload | new (rewrites of the 14 under the one-card rule) |
| st-avatar, st-avatar-fail, st-morphaz, st-ogom | new (no old card covered them) |

### 8.3 Facts the check corrected

- The as_rows header (`rows:10-11`) says "the cards assert 'at least one' trap": stale; a34e1 / a34e5 assert exactly one, and AT2 keeps
  `mx 1` (the C++ reference with the core fix).
- 4485 and 4364 are yells on both worlds: `SCRIPT_COMMAND_TALK` with `datalong` 0 takes the broadcast's chat type 1
  (`ScriptCommands.cpp:40-88`); no chat-type difference to the C++ (-1109014 / -1109011 yells).
- Dreamscythe speaks twice at his aggro on both worlds: the instance's "Turn back!" (C++ -1109012 / rows 572103) and the base
  "You know not what you do!" (572102); and once more when Jammal'an dies (JM9). a34e3 read the death line, a34e4 only "Turn back!".
- Slot 9 is never set to 3 by anyone, slot 7 is never written: no card reads either after its fight.
- The old outside point (-10190 -3960 -100 map 0) is not the temple's door; 1.3 uses 448's target.
- Malfurion's world proof is read on the class token, not the `ScriptName:` line (i3 prints the name too).

### 8.4 Rows defects and open questions

- **D11** (rows file defect, fixed; never a live defect): 43001 is on all five lab worlds (230 point 3), and the st-rows package now
  writes it itself (`INSERT IGNORE`, `as_rows:123`). The finding as it was: condition 43001 (type 63, flags 1, "no C++ instance on the map") is used at `rows:125` (230211) and
  `rows:135-138` (858002, 572103, 571012, 570903) but never written by `sunken_temple_as_rows.sql` (its `INSERT IGNORE` block
  `rows:108-125` lacks it). The wip packages wrote it: `Claude outputs/d6-wip/b300-sunken-temple/sunken_temple_as_rows.sql:107` and
  `Claude outputs/d6-wip/a34-sunken-temple-second-pass/sunken_temple_as_rows.sql:106`, `(43001, 63, 0, 0, 0, 0, 1)`. In d6 only other
  dungeons' files write it (e.g. `black_morass_as_rows.sql:80`). On a rows world without one of them, Atal'alarion's aggro yell,
  Dreamscythe's instance "Turn back!", both zone pulls, Eranikus's stand and the barrier's state after a load are silently off. Fix: add
  `(43001, 63, 0, 0, 0, 0, 1)` to the `INSERT IGNORE` block. Section 6 point 3 asks whether the lab worlds already carry it (a34ed4 was
  green on i3, so i3 likely does).
- **Stale header** (rows): `rows:10-11` "at least one trap" (8.3).
- **D2** (core): `src/game/Spells/SpellEffects.cpp:2006-2007` runs a spell-opened goober's `OnUse` twice; on 1181dev a right statue
  springs a trap and a wrong one two. Fixed only on the trt line (core 73f015a8e, module aedfb20cc), not on 1181dev.
- **D7** (module): `inst:232` hides Atal'alarion after any load (`m_auiEncounter[0] != SPECIAL`, never SPECIAL after a load); fixed by
  aedfb20cc on the trt line only.
- **D5** (module): `inst:355` `m_auiEncounter[0] = uiData;` writes IN_PROGRESS over the nested DONE of the sixth statue: `GetData(4)`
  answers 1 for the rest of the instance life while the save holds 3; `go_atalai_lightAI::OnUse`'s DONE guard (`st:186`) never sees DONE
  (harmless while all six statues are NO_INTERACT).
- **L4** (module, copied by the rows: both worlds; fixed by ST2): `inst:358` stored DONE in `m_auiEncounter[1]` and saved before the
  six-dead test, so a load after one protector's death spawned the barrier open; the rows copied it through the base slot 5 = 3 and
  230211. ST2: module 8f390b983 writes DONE, opens the barrier and saves only when no protector is alive; the st-rows package gates the
  six base death rows' slot 5 = 3 on 109060 (no protector alive). st-protectors (PR4) and st-reload (L4) read the fixed behaviour; a
  world on 1181dev without the fix is red there.
- **ER11** (both): nobody sets slot 9 = 3 at Eranikus's death (no base death row, no C++); a load after his death keeps 0 / 1. A note.
- **AV12 / AV18** (base, both): after a fail slot 8 = 2 blocks a new Egg until a load (cond 8502); after a success only 844002 can open the
  doors, and only if 8440's EventAI outlives `UPDATE_ENTRY` (section 6 point 8).
- Module notes: `inst:192-199` the big lights' index shuffles on a re-creation (six lights only: harmless); `TYPE_MALFURION` /
  `TYPE_AVATAR` only store; the header's other enums are unused.
- D1, D3, D4, D6, D8-D10 are known differences with no failing read (the windows and `mn` clauses hold both; D9 is U). D6 is no
  difference of state: the C++ `OnObjectCreate` is `SetGoState(GO_STATE_ACTIVE)` (`inst:166-170`), the rows' spawn state 0: state 0
  either way.

### 8.5 Rules carried in from the BFD, RFK, WC, SFK, RFD, Uldaman and Zul'Farrak reviews

| Lesson (source) | In this spec |
|---|---|
| a card tests only its own mechanic (BFD 9.1, RFK review) | the barrier in st-jammalan / st-eranikus / st-reload is a premise; the protectors' fight is only st-protectors' |
| a world premise accepting either line (RFK 9.1) | every card: `npc_malfurionAI\|CreatureEventAI` on the class token |
| the lone level 60 warrior One (SFK 9) | `.god on`; JM7, PR14 U |
| NPC auras by `.list auras`, the form `id: S eff: 0 type: ` (RFK 9.1) | PR13 |
| walk into reach before a click (RFK round 2) | the statues, the flames, the focus, Malfurion |
| `.combatstop One` after packs (RFK round 2) | every pack kill |
| spell-form GM hits `.damage N 1 585`, small steps | every gated kill and `hp_to` |
| windows bounded by marks inside their step; chat-only lines take anchor_log chat (SFK 9) | `w0`, `rN`, `ban`, `p`, `kN`, `jp`, `jd`, `dl`, `dp`, `ep`, `t0`-`t4`, `roar`, `bow`, `say1`, `eg`, `fN`, `cs`, `ns` |
| triggered spells read as `X by Y`, not `start` (WC) | the traps, 12479, 12280, 12890 |
| `until` on `UnitName('target')` (a44, WC 9.1) | every kill |
| the lint's lab proof opens every Setup (SFK 8.5) | every card |
| at most 5 new instances an hour (BFD round 2) | section 7: 10 instances |
| a load inside a card through the unload delay, a marker and a control step (bfd-, sfk-, rfd-, uld-, zf-reload) | st-reload |
| only slots the C++ `GetData` answers (ZF) | 4, 5, 6, 8, 9, 10; never 7 or 11; slot 4 not after the sixth |
| no `.go` past a door the card has not opened (feedback "card plays like a player") | st-jammalan, st-eranikus, st-reload, st-ogom open the barrier by the protectors; st-malfurion's `.go` is a marked FALLBACK |
| Troll / Zandali lines read by the speaker prefix (ZF) | Atal'alarion's 4485 and 6216 |

### 8.6 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every M row names a read a wrong world or a broken script changes (a slot value, a line, a `seen`, a trap, a GO state); the F clauses (AT1, AT4, AT11, PR5, MF1, MF2, MF5, MF13, AV18) fall on a script that fires too eagerly |
| 2. GM-set vs played | played: the statues, the protectors' fights, Jammal'an, the dragons, the trigger, the Egg and the flames, the Suppressors' fail. GM-set: the protectors' and Jammal'an's deaths in the cards behind them, the Egg and the Hakkari Blood items, quest 8733, st-malfurion's `.go` |
| 3. places a player cannot reach | none: every `.go` is a setup move inside open ground or marked FALLBACK |
| 4. which world | the lab proof premise in every card |
| 5. shortcut kills | every boss to its thresholds by `hp_to`, then a gated kill; the behind-the-barrier cards' GM kills are FALLBACK |
| 6. anchored windows | every window hangs on a mark set by `wait_for` or the act itself (`ban`, `roar`, `bow`, `say1`, `cs`, `ns`), not on counted seconds from Setup |
| 7. scaled | nothing scaled |
| 8. what the card does not see | the four E shots (atalalarion, dragons, eranikus, summoning) |
| 9. console errors | FERR from Setup in every card |
| 10. staleness | `depends` = the module, `rows:Sunken Temple`, `trt:crates/trt/` |

## 9. Review

### 9.1 Opus review (ST1 box 2, 2026-11-01)

The builder's `st_cards.py` (2496cf30f: ten cards, MAP.tsv and INDEX.md, the 14 old cards removed) was read against these sources:
- sections 1.1-1.14, 5.1, 6 (the lab’s answers in the port notes), 7 and 8;
- the gaps checklist;
- mod-sunken-temple (`src/`, read only) and the ST2 L4 fix 8f390b983;
- the d6 rows (`Claude outputs/d6-wip/st-rows/sql_d6/`: the L4 gate on 109060, the uniform trap pick, 43001 written);
- the base dumps and the updates (quest 8733, items 10460 / 10465, `.gobject info` in `Commands.cpp:9723-9775`).

The fixes are in the generator, and the cards were regenerated from it (none is hand-made; `st_cards.py --check` covers all ten):
- lint-cards: 10 clean, 0 errors;
- `play --dry`: ok on all 10;
- `cases list --index`: clean.

**Findings fixed**

1. **st-ogom departed from 5.1.** It hopped past the shut barrier to Jammal'an and killed him, so no protector died and the way to
   Ogom was not one a player has. Now the Setup starts at Zolo: the six protectors die to GM hits (FALLBACK, st-protectors' fight),
   the barrier's `GO State: 0` is a premise (`gb0`), then Jammal'an dies to a GM hit (FALLBACK quoted: Ogom stands 5 yd from him, a
   pull of Ogom would pull him too; st-jammalan's fight) and the tidy keeps Ogom. The Spawn of Hakkar's hop was called "the pit
   floor": 33621 stands at -531.0 24.0 -148.8, the statue floor. Est 260 s, timeout 600.
2. **BARRIER_AT landed under the floor.** z -91.2 is below the floor at that point (about -90.8); now -90.3. The point is a GM read
   spot only (`.gobject info` reads by guid with no range check); which side of the barrier it lies on is a first-run look.
3. **Dreamscythe's approach (ER1).** The landing (-512 0) had z -91.0 (now -90.4), and Nightmare Whelps stand 4.7-10 yd from it:
   `.gm off` there would have pulled them onto One for the whole walk. Now the mark `dlm` is set before `.gm off` (Dreamscythe walks
   a path and may see One as GM drops), the tidy (GM off, keep Dreamscythe, 85 yd off and out of its 28 yd) runs before the walk,
   and the `wait_for` is 40 s, the ER1 window dlm..dlm+42.
4. **Hakkari Blood (AV6, AV7-AV10).** 10460 is max_count 1 and spent by its own spell (12253, effect 59, charges -1), so the
   builder's `.additem 10460 4` could give one Blood at most, and a Blood left by an earlier card would make the loot refuse the
   Bloodkeeper's (AV6 red on nothing). Now the Setup of both Avatar cards drops any 10460 (the Deadmines DROP idiom), the loot is
   read fresh, and before each flame one Blood is added only while the bag has none (FALLBACK: a Bloodkeeper comes every 60-110 s).
   The slot-10 read moved from f+1 to f+3 (the spec's), as the use may cast the Blood's spell first.
5. **The 75 s Avatar budget did not hold.** Counted from the Egg: about 18 s (the Egg step), 20 s (the Bloodkeeper), and four walks
   of 55-64 yd with a click and a read each (about 14 s): about 95 s to flame 4, past the first Suppressor at 60 s (844004). Before
   flames 2-4 a Suppressor in reach of the name now dies to GM hits (FALLBACK; in the event a player's part; a two-phase pick so the
   hit lands on the selection, `suppressor_sweep`).
6. **Quest 8733's premise guessed its title.** quest_template 8733 is "Eranikus, Tyrant of the Dream" (base; no update renames it).
   The quest-log Lua now finds exactly that title (a plain `string.find`), and the header says so.
7. **MF4 and MF6 had no read.** MF6 (visible at 3 s) was covered only by MF3's wide window; now E `seen 15362 hp` in
   t0+2.5..t0+6.5. MF4 (the text emote) was dropped by the builder, while section 7 plans to read it and turn it U if the C++ run
   misses it. Now E chat `The walls of the chamber tremble` in t0..t0+4 (the C++ says it in the AI constructor; the deliverer has no
   visibility test, `GridNotifiers.cpp:181-195`, so it may well arrive).
8. **SHEET text.** D6: the C++ `OnObjectCreate` is `SetGoState(GO_STATE_ACTIVE)` (`inst:166-170`, only with slot 5 DONE): state 0,
   and the rows' spawn state is 0: the same either way. D11: fixed in the rows file (`as_rows:123`), never a live defect (43001 is
   on all five worlds); the "(D11)" parity marks and its known reds are gone. PR4 and L4 now state the ST2 behaviour (slot 5 = 3 only
   at the sixth death, on both worlds; a load after 1-5 kills spawns the barrier at `GO State: 1`), and L4 is st-reload's.
9. **: the player looks at the event.** `FACE` (`{ face = "target" }`), `look(name)` and `zoom_out()` as
   in zf_cards.py e450cbd81. They add actions only; no clause, mark, step name or shot was changed by them:
   - st-statues: Atal'alarion after the banishment yell (then the zoom-out and the shot `atalalarion`), and at his pull;
   - st-protectors: each protector at the pull, Mijan again after his aura read;
   - st-jammalan: Jammal'an at the pull; Dreamscythe before the shot `dragons`;
   - st-eranikus: Dreamscythe after his "Turn back!", Dreamscythe and Weaver in the hold, the Shade of Eranikus before the shot
     `eranikus`;
   - st-malfurion: Malfurion after the world proof (through his lines) and before the click;
   - st-avatar: the Shade of Hakkar before the shot `summoning`, the Avatar after the `a10` read;
   - st-avatar-fail: the Shade of Hakkar before the long wait, the Suppressor before the fail;
   - st-ogom: Ogom and the Spawn of Hakkar at the pull.

**Per card**

| Card | Verdict |
|---|---|
| st-statues | faces only (9); no finding |
| st-protectors | the BARRIER_AT z (2); faces; PR4 read to ST2 (F after k1 and k5, E after k6), as built |
| st-jammalan | the BARRIER_AT z (2); faces |
| st-eranikus | fixed: 3; faces |
| st-malfurion | fixed: 6, 7; faces |
| st-avatar | fixed: 4, 5; faces |
| st-avatar-fail | fixed: 4 (the Setup drop); faces; the second Egg's FALLBACK comment names max_count 1 |
| st-reload | the BARRIER_AT z (2); L4 read to ST2, as built |
| st-morphaz | no finding |
| st-ogom | fixed: 1; faces |

**The builder's departures and guesses, judged**

| Departure or guess | Verdict |
|---|---|
| st-ogom's GM hop past the barrier and Jammal'an's GM kill | Fixed (finding 1): 5.1's order, the barrier read open as a premise, both kills FALLBACK with a reason |
| `kill_around(keep="A\|B")` (st-morphaz keeps Morphaz and Hazzas) | Right. The helper is local to `st_cards.py`; every other generator's `--check` output is unchanged (a "would change" in this worktree was git's autocrlf only: the regenerated files were byte-equal after normalisation) |
| The approach 85 yd south of Dreamscythe | Fixed (finding 3): z, the whelps, the mark |
| BARRIER_AT z | Fixed (finding 2) |
| The pit-floor hop by `.go creature` (34521, Atal'alarion) and the statue hops by `.go object` | Right as quoted setup moves (FLOOR_WHY): the old a34e1 hopped the same way and was green |
| The walk across 4016 (st-eranikus Walk, st-malfurion) | Right. -22.0 to 12.0 crosses the centre (y 3.8, r 20); Eranikus (flags_extra 3) does not pull. The world proof's Malfurion stands at Zolo, about 200 yd off (a first-run note) |
| `.gobject info` from a distance | Right. It takes a guid, finds the object in One's map and has no range check (`Commands.cpp:9723-9775`); the grid must be loaded, which a34e2 (green from about 260 yd) shows it is |
| The Egg by a Lua `UseContainerItem` scan | Right, the player's item use. 12346 is a 5 s cast at a spell focus (99877), no cursor expected; if a cursor stays, the card needs a `left_click` on the focus (first-run note) |
| The Bloodkeeper's corpse looted by name, `.additem 10460 4` as the fallback | The loot by name: right (one Bloodkeeper at 4-5 s). The fallback: fixed (finding 4) |
| st-avatar's 75 s budget | Fixed (finding 5) |
| Zolo stays dead after the first load in st-reload | Right by the code: a killed DB creature keeps its respawn time in the instance save and is not spawned, so its guid is empty and the six-dead test skips it (8f390b983's own reasoning). If he is there after the load, the Rest step never kills him and L4's sixth-kill reads are red: a first-run note |
| AV1 widened to 15 s | Right: the Egg is a 5 s cast, and no other unit writes `seen 8440` |
| The JM5 window b79..b79+40 | Right. 800 per 2 s takes Jammal'an (28999) from 100 % to 78 % in about 16 s; the event fires at the crossing of 80 %, inside the window, before `h79` |
| AT7-AT10 windows from `r6` | Right. The yells and the lights can come before the `wait_for` returns (the Opening is 5 s); `ban` would cut them |
| The HP numbers from 230 (x 1.3) | Right: `HP` is the lab’s table, `dmg_for` rounds 1.3 x up to the next 100 |
| All 10 cards from `st_cards.py` | Right: `--check` renders and compares all ten, the retired folders and MAP.tsv |

**First-run notes for the lab**

- st-ogom: the Setup now kills the six protectors and Jammal'an first; `gb0` must read `GO State: 0`. A `GO State: 1` there on a
  world with ST2 applied is st-protectors' red, not st-ogom's.
- BARRIER_AT (-515 -80 -90.3): report where One lands (which side of the barrier, standing or falling). The read works by guid
  either way.
- st-eranikus ER1: the walk from (-512 0) to (-510 40) after the tidy; report `blocked at` lines and whether "Turn back!" came
  during the walk or at `.gm off`.
- st-avatar: report the time from `eg` to `f4`, whether `suppressors` killed anything, and how many `.additem 10460 1` were said (one
  per flame after the first is expected: the Blood is spent). If the flame click casts 12253, the `i1`..`i4` reads at f+3 cover it.
- st-avatar / st-avatar-fail: if `egg used` comes but no `seen 8440`, look for a spell cursor in trt.log (the Egg wanting a target).
- st-reload: after the first load Zolo must be absent (no `seen 5712` at his place); the Rest step kills the other five only.
- st-malfurion MF4: on a C++ world the emote may not arrive (constructor time). A miss on the C++ world with a hit on the rows world
  is a D to file; a miss on both makes MF4 U (section 7).
- The world proof's Malfurion (`.npc summon 15362`) stays where it was summoned; in st-eranikus it stands at Zolo, about 200 yd from
  the trigger. A `seen 15362` in MF1's window would be that one coming into view: check its position before calling MF1 red.
- The ten cards open ten new instances, at most five an hour per account. st-reload runs on i2 / i3 only. PR4 and L4 wait on ST2's
  build and rows apply.
- This review made no DB read. Its facts come from the base dumps, the updates, the d6 rows, the module C++ and the lab’s answers.

### 9.2 Round 1 (2026-11-01)

the lab’s round 1 under `tortoise-runs/` (cards afeb3d4f8; `plans/wave1-log.md` fbed7812): rows w1-20261101-225343 and w1-20261101-231722
(st-avatar, st-malfurion again), C++ i2-20261101-225411, st-reload on i2 and i3-20261101-225645. Green on both worlds: st-protectors,
st-ogom, st-eranikus. "Rejudged" means `rejudge_a_new` on the old run with the new card (window moved or widened only); "round 2" means
the actions changed, so only a new run can judge it. Wire lines are in the card's `wire.log`, `st` / `inst` in mod-sunken-temple's
`src/`. No rows defect was found: every red is a card cause, and JM5 is open on both worlds.

| Card / check | Evidence | Cause | Fix | Status |
|---|---|---|---|---|
| Setup premise `npc_malfurionAI` (st-statues, st-morphaz, st-avatar, st-avatar-fail, st-reload; both worlds) | w1-225343 st-statues trt.log 3501 `.npc summon 15362` 21:54:21.875, 3503 the pick `NO MATCH` 21:54:24.895, 3510 `.npc aiinfo` 25.909 -> "You should select a creature." 25.975; wire 1308 `seen 15362` 22:54:25.059. The same in every red Setup; protectors, jammalan, eranikus, ogom (Setup without the tidy, One GM on) see him in 0.05 s | the five cards end their Setup GM off (`player()` + tidy); a summon reaches a player's client 3.0-3.2 s later, and the one-shot pick ran at +3.0 s | `lab_proof`: a pick loop (every 0.5 s, up to 10 s) until he is the target, then mark `ai`; a shared helper, so the three green cards regenerate too (actions only) | round 2, all ten |
| st-avatar-fail Egg premise (slot 8 = 1), AV14, then the Fail step | w1-225343: trt.log `.gm on` 21:54:40.271, "Instance data 8 = 2" 21:54:41.287; wire `go~ 149432 1->0` 22:54:40.788, `go- 148998` 42.738, `gone 8440` 43.121. i2: `.gm on` 21:57:09.080, DOOR1 22:57:09.924, "Instance data 8 = 2" 21:57:10.106. Control w1-231722 st-avatar (GM off): "Instance data 8 = 1" 23:18:24 | map event 8502 (base 850200, command 61) has failure condition 237 = CONDITION_NEARBY_PLAYER 50 yd, flags 1 (reversed). NearestAlivePlayerCheck skips a GM (`GridNotifiers.h:1332`, `Object.cpp:2855`), so the card's `.gm on` failed the event in a second and 850204 ran (slot 8 = 2, slot 10 = 0, the doors, the circles gone). `.gm visible off` is no way round: it sets GM on (`Player.cpp:3514`) | no `.gm on`: after the Egg One walks to -467.0 246.0 (30 yd from the focus, between the southern flames) and waits a player, god on; the reads are GM commands said GM off; a walk back to the focus before the second Egg | round 2, both worlds |
| st-statues forbid_err (w1 only, "Wrong") | w1-225343 console 104-111 at 22:54:41.073: `FindScriptTargets` 850200 `target_param1` 399188 / 399184 / ... | st-avatar-fail's failed event on the shared w1: 850200's delay-4 step spawns at the circle GOs (target type 12) after 850204 had despawned them. A base row, not in the rows package | none on st-statues; the avatar-fail fix removes the cause | not a card defect |
| st-avatar Bloodkeeper (abort, both worlds) | w1-231722 trt.log 2608 `click on 0xf1300020f67a1671 -> OutOfRange`, 2610 aborted "out of range: a `.go` to "Hakkari Bloodkeeper" first (step Bloodkeeper, line 144)"; i2-225411 trt.log 3854 / 3888 the same. The Bloodkeeper was seen at -455.8 289.0, One at the focus (19 yd) | the GM hit kills at any range; the loot click needs reach | a melee hold on the Bloodkeeper 5 s before the kill (One walks in) and off after it, then the click | round 2, both worlds |
| st-jammalan JM10 (`seen 5721` / `seen 5720` at dg1 / dg2) | i2 wire 5331-5334 `seen 5720` / `seen 5721` 23:08:26.034, mark `jd` 23:08:25.937; w1 wire 5494-5497 23:10:16.470, `jd` 23:10:16.353. Before the death a GM hop draws them (`seen` at `.gm on` 22:05:42, `gone` at `.gm off`) | hidden (`VISIBILITY_OFF`, `inst:251-272`) until the death, then shown to the player One at once (`inst:404-429`): they stay in view, so the later GM hops draw no new `seen` | E `seen 5721` and `seen 5720` in jd..jd+5, in the Death step; the dg2 `seen` dropped | rejudged green, both worlds |
| st-jammalan JM10 (`move 5721` mn 2) | w1 wire: moves 23:10:38.7, 41.0, 43.3, mark `dm1` 23:10:42.660 (one in the 11 s window); i2: 23:08:48.5, 50.7, then 23:09:15.2+, `dm1` 23:08:52.384 (none) | the patrol pauses at waypoints; the window opened after the hop's 6 s and a camera turn | E `move 5721` mn 2 in dg1..dg1+30 | rejudged green, both worlds |
| st-jammalan JM5 (w1 only) | w1: no `12492 by 5710` in the fight (HP 100 -> 13 %, 40 s window from `b79`). i2's green is 571005 (friendly-HP 1000 deficit) at 23:07:17.724, HP about 94 % (wire `hp- 27399` at 17.437); i2 has no 12492 after it, though HP falls to 13 %. Both worlds: Flamestrike 12468 stops after two casts (i2 23:06:48 / 23:07:05; w1 23:08:47 / 23:09:01), Earthgrab 8376 goes on | 571006 (HP <= 80 %, repeatable 5-15 s, 12492 on self) fired on neither world. Jammal'an is EventAI on both, and neither the rows nor the module touch 571005 / 571006 (only 571012), so no D. Mana (2041; 12492 costs 145, 12468 260) is unproven | a read only: Lua `jmana` (UnitMana / UnitManaMax, HP) before the HP step, at h79, every 8 s and at h14; the clause stays | open (shared), round 2 reads the mana |
| st-reload L2 / L5 (both worlds) | i2-225411 wire 5150 / 5420 `seen 5721` / `seen 8580` 23:03:47.483, mark `re02` 23:03:45.218; i3-225645 wire 5282 / 5552 23:15:19.228, `re02` 23:15:17.358 | One walks in again a player (trt.log `.gm off` 22:03:05.845): the client is sent both at the entry, so the later GM hops `la` / `ld` draw no new `seen` | E `seen 8580` and `seen 5721` in re02..re02+20 | rejudged green, i2 and i3 (Setup round 2) |
| st-malfurion MF12 (both worlds) | i2 trt.log 5879 22:09:14.906, w1-231722 trt.log 2775: a Lua error, `GetNumGossipAvailableQuests` a nil global; the click before it `Acted("Speak")` (i2 5822, w1 2769) | benilla's 1.12 Lua has no `GetNumGossipAvailableQuests`; `GetGossipAvailableQuests` returns (title, level) pairs (benilla-ui `script/gossip.rs:134-155`) | `table.getn({ GetGossipAvailableQuests() }) / 2`; the quest's own title (8733) accepted as well | round 2, both worlds |
| st-malfurion MF11 (w1 rows only) | w1-231722 chat: the fourth line 23:19:34.091, the read at `f3` 23:19:39.008 -> "npcFlags: 0." 39.075 (4.98 s after the line); i2: the line 23:08:59.919, `f3` 23:09:05.226 -> "npcFlags: 3." 05.334 | the rows set the flags 5000 ms after the fourth line (1090051 -> 1090052, nominally 39.5 s as the C++); the fixed `w(24)` read 20 ms early | `wait_for` his fourth line, then 6.5 s, then the `f3` read | round 2, both worlds |

**Not red.** st-morphaz and st-statues on i2 are red only by the Setup premise; their other steps are green. st-avatar on w1-225343 left
no verdict (the lab ran it again as w1-231722). On rows w1, Dreamscythe showed a short `move` at the entry (23:05:39.518): a note, no clause
reads it.

**The cards.** st-jammalan and st-reload are rejudged green on their window fixes, but they still go to round 2: st-reload because of
the Setup premise, st-jammalan because of the JM5 mana read. Round 2 (the actions changed): st-statues, st-morphaz, st-avatar,
st-avatar-fail, st-reload, st-malfurion, st-jammalan. st-protectors, st-ogom and st-eranikus changed only because the shared
`lab_proof` changed (the pick loop). They were green, and a rerun proves only the new pick. No mechanic moved to U.

### 9.3 Round 2 (2026-11-02)

the lab’s round 2 under `tortoise-runs/` (cards 99089a3d0; `plans/wave1-log.md`): rows w1-20261101-234255 and w1-20261101-235659
(st-malfurion again), C++ i2-20261101-234325, st-reload on i3-20261101-234317. Green now: the `npc_malfurionAI` premise, 850200, MF11,
JM10, L2 / L5; st-morphaz on both worlds; st-statues, st-avatar-fail and st-reload (i3) on rows. Three reds are the same on both worlds,
so none is a rows or module defect (D); the fourth is a base-data race. The lab rounds are used up: every card fix below changed the
actions, so no old run can rejudge it.

| Card / check | Evidence | Cause | Fix | Status |
|---|---|---|---|---|
| st-avatar Flames AV7-AV11, then the Avatar step (both worlds) | w1-234255 wire 1253-1254 `start 12253 by player` 23:50:50.433, `cast failed 12253 reason 0x23` 50.949 with `melee by 8437 on player` at 50.949; flame 2 wire 1389-1392 (23:51:07.590); flame 3 1539 `spell 12253 by player hit on 148420` (no hit near it); flame 4 1680-1683 (23:51:44.409); slot 10 reads 0, 0, 1, 1; trt.log 2996 the abort (no `attack start by 8443`). i2-234325 the same: wire 1564 / 1698 / 1993 failed with 8437 melee beside them, 1849 the one hit; "Instance data 10" 0, 0, 1, 1 (trt.log 5413-6773), abort 7515 | the eight Hakkari Minions (8437, 850200) follow One from the Egg; their melee interrupts the Blood's cast (0x23 = SPELL_FAILED_INTERRUPTED, `SpellDefines.h:284`), so only the flame with no hit at the cast lit. Slot 10 never reached 4: no yells, no `go- 148998`, no Avatar. Card | `minion_sweep`: before each flame, after the walk, what stands within 28 yd of One dies to GM hits (`kill_around`, the Shade kept; 24 ticks before flame 1, 10 before 2-4), FALLBACK, a party's part of the event | needs a lab run (actions changed) |
| st-malfurion MF12 (both worlds) | i2-234325 st-malfurion trt.log 6488 the click 22:55:10.146, 6539 `mq g=0 q=0 title=`; w1-235659 trt.log 2490 / 2491 the same. The click opened his gossip (no Lua error now) | quest_template 8733: RequiredMinRepFaction 910, RequiredMinRepValue 0. One stands at Brood of Nozdormu's base (faction 910 base_rep_value1 -42000, Hated), so `CanTakeQuest` -> `SatisfyQuestReputation` (`Player.cpp:14649`, `:15595`) keeps 8733 out of `PrepareQuestMenu` (`:14433`) on both worlds. Base quest data, the same on both: card premise | before the click, One selected: `.modify rep 910 0` (FALLBACK, setup; Neutral), premise E on "reputation of" (mangos_string 305) in rp..rp+3 | needs a lab run (actions changed) |
| st-jammalan JM5 (both worlds) | the jmana reads, w1-234255 trt.log 3478-3606: mana 50, 4, 11, 39, 21 of 2041 (HP 28998 -> 3332); i2-234325 trt.log 9835-11452: 29, 92, 11, 39, 28. No `12492 by 5710` on either wire (only by 5717). w1's casts by 5710: Flamestrike 12468 x2 (260 each), Earthgrab Totem 8376 x4 (95), Hex 12479 (0), Green Channeling 13540 (0, out of combat) | he reaches the HP step with less mana than Healing Wave 12492's 145 (spell_template), so 571006 (HP <= 80 %, self) cannot cast. Not rows (571005 / 571006 are base; the package touches 571012 only), not module (EventAI on both). Of the 2041, the seen casts spend 900; the rest of the drain is not on the wire (open, shared, does not change the fix) | a jmana read after the pull and at its end; in Fight, Jammal'an picked: `.modify mana 2041` (FALLBACK, setup), premise E "You changed MANA of <creature> to 2041/2041" in mm..mm+3, then the HP steps; JM5's clause unchanged | needs a lab run (actions changed) |
| console `FindScriptTargets` 844005 (`target_param1: 148998`) on i2: st-avatar-fail's Fail step, bleeding into the forbid_err of st-statues "Again", st-jammalan and st-reload "Statues" | i2-234325 console.log 5065 22:50:18.795 UTC. st-avatar-fail wire: `aura- 8440 12623` and DOOR1 / DOOR2 `go~ ... 1 -> 0` 23:50:18.368 (850204's delay 0), `gone 8440` 23:50:21.054 (delay 1); Bloodkeepers `seen 8438` 23:46:33, 23:47:58, 23:49:04 (wire 1358 / 1672 / 1836), so the next was due 23:50:04-54. Rows w1: the last Bloodkeeper 23:54:01, the fail 23:54:07, no due repeat in the gap | base data race: generic_scripts 850204 despawns the summoning circles 148998 at delay 0 and the Shade of Hakkar (command 18) at delay 1; the Shade's out-of-combat repeat 844005 (creature_ai_events, 60-110 s, condition 8440) fired inside that second and found no circle within 50 yd (creature_ai_scripts 844005 target_type 27). Shared base, not rows, not module, not card | d6 base (a dated update; not done here): 850204's Shade despawn to delay 0, or 844005 under a condition on slot 8 = 1 (in progress). On the card none: trt's `allow` takes only ui_script / loading_screen, and the parallel cards read the shared console | not a card defect; the d6 fix is named |

**The cards.** st-avatar, st-malfurion and st-jammalan changed (actions); the other seven are untouched. A lab run on each, both
worlds, judges them. No mechanic moved to U.

**Round 3 (fork 6ba09a883).** Green: st-malfurion and st-jammalan on w1 and i2 (the rep and mana fixes held), st-statues and st-reload
on i2. Red: st-avatar on w1-20261102-001634, where AV7-AV9 and AV11 are now green (the minion sweep held: flames 1-4 lit at 00:21:28,
00:21:57, 00:22:22, 00:22:49). The new card was rejudged on that run (`rejudge_a_new`): the same verdict, so no clause moved; AV10 and the
Avatar step need the new picks, a lab run.

| Card / check | Evidence | Cause | Fix | Status |
|---|---|---|---|---|
| st-avatar AV10 "the Avatar can be picked" (`a10 [nil]`), then the Avatar step's pull (abort, card line 271) | wire 1027 `seen 8440 ... [0xf1300020f87a1668]` (the Shade), 1732 `start 12639 by 8443 at 8443 [0xf1300020f87a1668 ...]` (the same guid as 8443 after 850219's UPDATE_ENTRY), 1764 / 1797 `move 8443`. trt.log 2557 `by-name: "Avatar of Hakkar" (AnyUnit) -> NO MATCH over 207 named candidates`, 2558 `a10 [nil]`, 2561-2567 the pull's picks the same; 2568 the tab fallback took 0xf1300020f67a1673 (entry 8438, a Bloodkeeper) and the GM hit went there, so no `attack start by 8443`. The run's name cache (benilla-home/cache/W1_lab.tsv) holds `C 8443 ... Avatar of Hakkar` | a benilla client defect (trt's benilla/client-embed, eb71828b2): TargetByName names its candidates by the guid's entry, not the descriptor's: `target/by_name.rs:272` and `ui_unit/held.rs:242` call `names.peek(guid)`, which with no store keys a creature off `guid::entry` (`names.rs:136-138`): the Avatar (guid entry 0x20f8 = 8440) is "Shade of Hakkar" to the pick, while UnitName reads the descriptor (`held.rs:265` `peek_unit(guid, Some(store))`) and says "Avatar of Hakkar". Not the sweep (it hits units by TargetNearestEnemy only), not the server: 850219's flags step ran (the pick at +9 s, the flags go at +6 s) | card WORKAROUND: `pick_alive`, `pull`, `kill` and `read_pick` take `also=`: when the pick by "Avatar of Hakkar" finds nobody, TargetByName("Shade of Hakkar") (AVATAR_SPAWN_NAME); UnitName must still read "Avatar of Hakkar", so AV10's clause is unchanged and a not-selectable unit still fails it. The real fix is benilla's: `scan_units` and the held candidates name by `peek_unit(guid, store)` (and ask by the descriptor's entry on a miss) | needs a lab run (the picks changed) |
| st-avatar forbid_err in Flames and Avatar (`FindScriptTargets` 850215 `399168` / `399165`, 850217 `399168` / `399165` / `399182`, target_type 12) | console.log 278 / 283 / 284 / 286 / 291, 00:22:59-00:23:27; flame 2 at 00:21:57 (+63 / +73 = 850215's two last circle rows), flame 3 at 00:22:22 (+49 / +54 / +65 = 850217's); flame 4 at 00:22:49 completes 8502 (850219 delay 1, command 62) and 850201 despawns the circles at delay 1 (wire 1752 `go- 148998` 00:22:53) | base data, both modes (sql/base `tw_world_generic_scripts.sql`; no rows package touches 8502xx): the brazier scripts 850213 / 850215 / 850217 run 72-75 s and keep circle anim rows (command 89, target_type 12, data_flags 2) after the success despawned the circles. `Map::ScriptsProcess` looks the target up before the step's condition (8508, CONDITION_MAP_EVENT_ACTIVE) can refuse it (`Map.cpp:2622-2625`, then `:2685`), so the dead step logs. Any party that lights flame 4 within 76 s of flame 3 hits it. Not the sweep: the circles are GOs, never a target of `.damage` | d6 base, a dated update (not done here): data_flags 2 -> 18 (+0x10 SF_GENERAL_SKIP_MISSING_TARGETS, `ScriptMgr.h:701`) on the 29 command-89 rows of 850213 / 850215 / 850217; or the core checks the condition before the lookup. A card-only way round would hold flame 4 until 77 s after flame 3 (with Suppressor sweeps in the wait): not done, it hides a world defect | not a card defect; the d6 fix is named |

**Round 4 (r46, cards a6b969721, ST4 in).** Rows w1-20261102-004321, C++ i2-20261102-004342. The 850215 console error is gone and flames
1-3 are green on both; flame 4 failed the same way on both, so AV10 / AV11 were not reached and the Avatar step aborted. The new card was
rejudged on both runs: its shield premises have no marks there (cannot judge), every old clause the same; the fix needs a lab run.

| Card / check | Evidence | Cause | Fix | Status |
|---|---|---|---|---|
| st-avatar flame 4 (AV10, AV11, then the Avatar step; both worlds) | w1 wire 1747 `start 12253 by player` 00:46:34.831, 1751 `cast failed 12253 reason 0x23` 00:46:35.631, with `melee by 8437 on player` at 00:46:30.843, 31.595, 33.563 and 35.631 (the abort's moment). i2 wire 2196 `start 12253` 00:48:47.459, 2201 the abort 00:48:48.129, with melee at 00:48:46.061, 46.294 and 48.129 (`hp- player 821/2699` at 46.355). Between flame 3 and flame 4, new `seen 8437` at the six circle points every 1-5 s (i2 00:48:23-00:48:48: 16 of them; w1 00:46:09-00:46:35: 16) | (1) where the minions come from: summons, not respawns: the brazier scripts summon 8437 at the six circles all through the event (generic_scripts command 10, despawn 300000: 850213 at +46..73 s after flame 1, 850215 at +0..74 s after flame 2, 850217 at +7..76 s after flame 3; 29 summons, base data). By flame 4 three of them overlap. (2) what interrupts: 12253 Dowse Eternal Flame has InterruptFlags 31, with 0x10 SPELL_INTERRUPT_FLAG_ABORT_ON_DMG, so any direct damage aborts the 1 s cast (`Unit.cpp:1004`; for a player even absorbed damage, `:795`). `.god on` cannot stop it: it only sets an HP floor of 1 (`SetInvincibilityHpThreshold`, `Commands.cpp:14365-14385`), and the hit still lands. (3) the card: the fixed 10-tick sweep, then the Blood's `.additem` wait, left 2-10 s for new minions to arrive. Card | per flame: the Blood first; then `minion_sweep` runs until no living hostile is within 28 yd (ClearTarget + TargetNearestEnemy, hit, again; up to 40 / 30 ticks); then Divine Shield 642 on One (`.aura 642`, FALLBACK: physical immunity, so an immune melee hit lands nothing and does not interrupt, `Unit.cpp:1565-1599` VICTIMSTATE_IS_IMMUNE); then the click at once; `.unaura 642` after the slot read. A premise E `aura+ player 642` in sh<n>..+3 per flame | needs a lab run (the actions changed) |

## Mechanic count

110 rows: M 97 (87 read by a card, the world proof MF15 among them, MF4 and L4 since the review; 10 with no card: AT12, AT16, ER11,
AV20, L6, L7, L9, T1, T3, T4), E 4 (AT17, JM13, ER6, AV19), U 9 (AT14, PR14, PR15, JM7, MF7, MF14, AV17, T2, X2). The 14 old cards
read 33 of the 110 (AT1-AT4, AT7-AT9, AT11, AT13, MF15; PR1, PR5-PR7; JM3, JM8-JM11; ER2, ER6, ER8; MF3, MF5, MF6, MF8-MF13; L1,
L5), three of them (MF13, L1, L5) only in a form does not take (a module unload inside the card). Nothing of the Avatar
event, the protectors' fights, Jammal'an's fight, Morphaz, Hazzas, Ogom or the Spawn of Hakkar had a card. 10 cards (st-statues,
st-protectors, st-jammalan, st-eranikus, st-malfurion, st-avatar, st-avatar-fail, st-reload, st-morphaz, st-ogom); the 14 old cards
removed, none kept. D1-D11: D11 a rows file defect, fixed (43001 written; on all five lab worlds, never live); D2 a core and D7 a
module defect, fixed on the trt line and on the lab's C++ worlds; the rest known differences with no failing read (D9 U). L4 a module
defect copied by the rows, fixed by ST2 (8f390b983, the 109060 gate).
