# Scholomance (map 289): the audit sheet

Opus 5.5, 2026-11-03 (board SO1 box 1, EPIC10.20). Same structure as `test-cases/Stormwind-Vaults/SHEET.md` and
`test-cases/Feralas/SHEET.md`. the owner’s rule of 2026-11-01: a dungeon is covered by its module, every boss, event, scripted
NPC and object; measure the C++ first, then make the rows identical. Row ids (GA7, RG5, JA5 ...) are cited in the quotes of the cards
to be generated; D-numbers are the parity differences of section 1.21. It covers the whole module `modules/mod-scholomance` (19
registered names): Darkmaster Gandling with his Shadow Portal, the six rooms, their gates and the Risen Guards; the six room bosses
(Theolen, Malicia, Illucia, Alexei, Polkelt, Ravenian); Ras Frostwhisper; Jandice Barov and her illusions; the Brazier of the Herald
with Kirtonos's gate; Lord Blackwood; Vectus, Marduk and the students of Dawn's Gambit; the Viewing Room door; the Unstable and
Reanimated Corpses and the Spectral Projection; and the dead `boss_kormok.cpp`; with them the base data those lean on (the trash, the
quest "Dawn's Gambit", the gates and the way in).

**Count:** 111 mechanic rows: M 100, E 3, U 8 (90 M read by a card, one of them recorded and not asserted: JA6). **Cards: 14**
(so-gandling, so-gandling-rooms, so-kirtonos, so-theolen, so-malicia, so-illucia, so-alexei, so-polkelt, so-ravenian, so-ras,
so-jandice, so-blackwood, so-vectus, so-corpses), none built. **Rows:** the whole module **exists** as rows on fork/1181dev
(`sql/d6/scholomance_as_rows.sql`, 873 lines) for all 19 names; they need the b284 core (`instance_data_slot`,
`gameobject_spawn_state`, conditions 62 / 63). **D: 19** (rows defects 5: medium 1, low 4; module wrong 4; open 1; accepted 2; none
7). **Module defects (SO2): 13 items.**

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (literal, for the lab) and lab questions (for the lab). Sources:

- **C++** = `modules/mod-scholomance/` on fork/1181dev 21ec9f264 (read by `git show fork/1181dev:<path>`; this worktree is
  tc/so1-sheet off fork tc/cards-new-way e1e8e6764, whose `src` differs), 2741 lines of C++: `ldr` =
  `src/mod_scholomance_loader.cpp` (47 lines: conf `mod-scholomance.Enable`, default true (`ldr:28`); startup line
  "[mod-scholomance] Scholomance's scripts registered from the module" (`ldr:46`) or "[mod-scholomance] disabled by
  mod-scholomance.Enable -- no script registered" (`ldr:30`)); `inst` = `src/instance_scholomance.cpp` (392: Initialize `inst:60-81`,
  the gates `inst:94-130`, `GetData` with the SPECIAL rule `inst:132-143`, Kirtonos's death `inst:156-166`, `SetData` `inst:168-345`
  (Gandling `:170-195`, Kirtonos `:196-211`, the plain slots `:213-220`, the six bone-minion counters `:222-330`, the save on DONE
  `:334-342`, `SummonGandlingIfPossible` `:344`), `Load` `inst:352-364` (IN_PROGRESS to NOT_STARTED `:361`),
  `SummonGandlingIfPossible` `inst:367-374`); `h` = `src/scholomance.h` (60); `gan` = `src/boss_darkmaster_gandling.cpp` (330);
  `the` = `src/boss_doctor_theolen_krastinov.cpp` (121); `ill` = `src/boss_illucia_barov.cpp` (119); `mal` =
  `src/boss_instructor_malicia.cpp` (156); `jan` = `src/boss_jandice_barov.cpp` (239); `ale` = `src/boss_lord_alexei_barov.cpp` (99);
  `pol` = `src/boss_lorekeeper_polkelt.cpp` (112); `ras` = `src/boss_ras_frostwhisper.cpp` (136); `rav` = `src/boss_the_ravenian.cpp`
  (119); `vec` = `src/boss_vectus.cpp` (330); `tra` = `src/scholo_trash.cpp` (201); `hbd` =
  `src/scholomance_herald_blackwood_door.cpp` (151); `kor` = `src/boss_kormok.cpp` (129, not in the loader); README (53 lines),
  `conf/mod-scholomance.conf.dist`. The 19 names: `instance_scholomance`, `boss_darkmaster_gandling`,
  `boss_doctor_theolen_krastinov`, `boss_illucia_barov`, `boss_instructor_malicia`, `boss_lord_alexei_barov`,
  `boss_lorekeeper_polkelt`, `boss_the_ravenian`, `boss_boss_ras_frostwhisper` (sic), `boss_jandice_barov`,
  `mob_illusionofjandicebarov`, `go_brazier_herald`, `boss_lord_blackwood`, `go_viewing_room_door`, `boss_vectus`,
  `npc_scholomance_student`, `npc_unstable_corpse`, `npc_reanimated_corpse`, `npc_spectral_projection`.
- **rows** = fork/1181dev 21ec9f264, `rows` = `sql/d6/scholomance_as_rows.sql` (873 lines; header `rows:1-30`, its deliberate
  differences `rows:18-24`; conditions `rows:50-199` (the shared ones `INSERT IGNORE` `rows:166-193`, broadcast 289101 `rows:195-199`);
  `creature_ai_events` `rows:210-279`; `creature_ai_scripts` `rows:286-536`; `generic_scripts` `rows:542-629` (Malicia's heals
  542-544, the six rooms 545-588, the room pick 589-593, the corpse's rise 594-599, the illusions 600, Jandice's return 601-606,
  Gandling's summon 607-609, Dawn's Gambit 610-629); `gameobject_scripts` brazier 43208 `rows:635-639`, door 43192 `rows:640`;
  Blackwood's template path `rows:642-664`; the Risen Guards' death steps `rows:667-737`; Kirtonos's fail `rows:739-749`;
  `creature` 2353 movement 0 `rows:751`; `gameobject_spawn_state` 43192 / 43201 `rows:753-759`; `instance_data_slot` map 289 slots
  0-53 `rows:762-872`).
- **Core** (fork/1181dev): `CreatureAISelector.cpp` (a script found by name first, then `ai_name`); `CreatureEventAI.h:50` (event 11
  modes), `:106-114` (event flags: 0x01 repeatable, 0x08 check result, 0x80 precise; the rows timers are not precise and tick at
  500 ms); `CreatureEventAI.cpp:1104` (Reset re-arms only the out-of-combat timers), `:1273-1316` (EnterCombat re-arms the rest),
  `:1506` (event 37 fires before the hit is cut from health); `ScriptedAI.cpp:88-106` (EnterEvadeMode: auras off, home, then
  `Reset()`); `ScriptMgr.h:452` (SET_HEALTH_MARK 104), `:741-753` (SET_HEALTH modes, 6 = set max), `:1271` (SF_GENERAL_UNIFORM_PICK
  0x400); `ObjectMgr.h:671-684` and `InstanceData.cpp:84-96` (slot flags at load: 0x1 IN_PROGRESS to 0, 0x4 transient to 0);
  `GameObject.cpp:1542-1620` (GameObject::Use order).
- **Same on both sides** (`sql/base` on fork/1181dev, parsed offline): `map_template` 289 (script `instance_scholomance`);
  `areatrigger_teleport` 2567 "Scholomance - Entrance" to 190.819 126.329 137.227 (level 45); `creature_template` of the module's
  entries and of the base EventAI units (Kirtonos 10506, Marduk 10433, Spectral Tutor 10498, the Risen Guards 30000-30005, Kormok
  16118 and its trigger 16047, Rattlegore 11622, Blood Steward 14861); `creature` (the boss spawns; Blackwood's 2353 belongs to game
  event 81, never active); the gates (1.2); quest 4771. J'eevee (14500, `npc_j_eevee`) lives in mod-dire-maul, not here.
- **Old cards** = `Scholomance/Vectus/a23v` (126 lines), `Vectus/a23vc` (125), `_dungeon/a23` (208), `_dungeon/a23-d6` (216),
  `_dungeon/a23-i3` (193), `_dungeon/ar16` (144) (read; section 2).

World convention: ONE card per boss or event, the same file run on a C++ world (i1 / i2 / w2: mod-scholomance loaded)
and on a rows world (i3 / w1: the module not loaded, `rows` applied, the b284 core). The world picks the mode; the card neither
cleans nor switches it: no `module load/unload`, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` / `i3` twin, no
`.event`. The C++ is the reference unless proven wrong (A16); a red rows run beside a green C++ run is a rows defect (section 8.2).
Where the C++ is proven wrong the card is written to the meant behaviour and the expected reds are listed (section 5). A premise
failure is "nelze posoudit", not red. Every card lists both of its runs (green once on a C++ world and once on a rows world).

**World proof.** One read in every Setup, W2: `.npc aiinfo` at the card's module unit, its `AIName: ` reply waited for. A C++ world
shows the module's class (`boss_darkmaster_gandlingAI`, `boss_theolenkrastinovAI`, `boss_instructormaliciaAI`,
`boss_illuciabarovAI`, `boss_lordalexeibarovAI`, `boss_lorekeeperpolkeltAI`, `boss_theravenianAI`, `boss_rasfrostAI`,
`boss_jandicebarovAI`, `mob_illusionofjandicebarovAI`, `boss_lordblackwoodAI`, `boss_vectusAI`, `npc_scholomance_studentAI`,
`npc_unstable_corpseAI`, `npc_reanimated_corpseAI`, `npc_spectral_projectionAI`), a rows world `CreatureEventAI`. so-gandling and
so-gandling-rooms read W2 at Theolen before his kill (Gandling does not exist yet); so-kirtonos at a Reanimated Corpse of its trash
list before its `.die` (Kirtonos is base EventAI on both worlds, the brazier cannot answer `.npc aiinfo`). W3 (the AI name) is
recorded in the same reply.

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes or an event / a chance, **U** unobservable
(the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.
Marks: `a` the pull (One's first swing), `h1`, `h2` ... the health pushes, `e` an evade, `p2` a second pull, `d` a death, `s` the
summon / use, `k1`..`k6` the six room kills, `t1`, `t2` the portals, `g1`..`g4` the guard kills, `j1` the hide, `r1` the return, `x`
the Gambit used; others named in 5.1.

## 1. Inventory

### 1.1 Units (map 289, `sql/base`)

| Entry | Name | Script / AI on a C++ world | On a rows world | Spawns | Notes |
|---|---|---|---|---|---|
| 1853 | Darkmaster Gandling | `boss_darkmaster_gandling` | EventAI `rows:240-242`, `rows:249-252` | none: summoned at 180.73 -9.44 75.51 (`inst:371`, `rows:608`) | faction 21, level 61, 50300 hp |
| 11261 | Doctor Theolen Krastinov | `boss_doctor_theolen_krastinov` | `rows:210-211`, `rows:243-244` | one | slot 1 |
| 10505 | Instructor Malicia | `boss_instructor_malicia` | `rows:217-221`, `rows:245` | one | slot 2 |
| 10502 | Lady Illucia Barov | `boss_illucia_barov` | `rows:212-216` | one | slot 3 |
| 10504 | Lord Alexei Barov | `boss_lord_alexei_barov` | `rows:222-224` | one | slot 4 |
| 10901 | Lorekeeper Polkelt | `boss_lorekeeper_polkelt` | `rows:225-228`, `rows:246` | one | slot 5 |
| 10507 | The Ravenian | `boss_the_ravenian` | `rows:235-239` | one | slot 6 |
| 10508 | Ras Frostwhisper | `boss_boss_ras_frostwhisper` | `rows:229-234`, `rows:247-248` | one | level 62; no slot |
| 10503 | Jandice Barov | `boss_jandice_barov` | `rows:259-263` | one | level 61, 30180 hp |
| 11439 | Illusion of Jandice Barov | `mob_illusionofjandicebarov` | `rows:264` | none: ten summoned (`jan:148`, `rows:368-377`) | |
| 10506 | Kirtonos the Herald | EventAI on both (base 1050601-1050604) | the same, plus 1050620 `rows:268` | none: summoned by the brazier (`hbd:24`, `rows:635-639`) | spell list 105060 |
| 14695 | Lord Blackwood | `boss_lord_blackwood` | `rows:265-267` | 2353, game event 81 (never active); faction 14, unit_flags 1 | `rows:751` sets 2353 movement 0 |
| 10432 | Vectus | `boss_vectus` | `rows:269-274` | 48805, movement 2 with a path (scripts 4880502 / 4880503), group leader | faction 15, 24420 hp |
| 10433 | Marduk Blackpool | EventAI on both (1043301 / 1043302), spell list 104330 | the same | one, in Vectus's group (48806) | |
| 10475 | Scholomance Student | `npc_scholomance_student` | `rows:275-279` | 32 (48949: movement 2 wander 5, respawn 18000) | faction 15, 17226 hp |
| 10480 | Unstable Corpse | `npc_unstable_corpse` | `rows:253-254` | several (48939 at 270.1 2.3 85.3) | faction 233, 3875 hp |
| 10481 | Reanimated Corpse | `npc_reanimated_corpse` | `rows:255-257` | several (48363 at 267.6 8.5 85.3) | faction 233, 1435 hp |
| 11263 | Spectral Projection | `npc_spectral_projection` | `rows:258` (base 1126301 deleted) | none: summoned by the Spectral Tutor (17653) | |
| 10498 | Spectral Tutor | EventAI on both (1049803 / 1049804) | the same | several (48960 at 171.0 132.7 109.7) | |
| 30000-30005 | Risen Guard (one entry per room) | EventAI on both: 3000001 (and kin) sets slot 8+N to DONE at death | the same, plus the count steps `rows:667-737` | none: summoned (`gan:161-298`, `rows:545-588`) | faction 14, level 57, 1573 hp |
| 16118 / 16047 | Kormok / his trigger | EventAI on both (1611801-1611808, 1604701 / 1604702) | the same | per event | `kor` is not registered |
| 10489, 10469-10478, 10486, 10491, 10495, 11258, 11551, 11582, 11622, 14861 | the trash, Rattlegore, Blood Steward | base, the same on both | the same | many | the trash clears (5.1) |

### 1.2 Objects, quests

| Guid | Object | Where | State | C++ | Rows |
|---|---|---|---|---|---|
| 43201 | Gandling's gate (the hall) | 179.14 29.04 88.85 | 0 open | `inst:101` | spawn state 43201 runs 2890101 (`rows:753-759`) |
| 43196 | Polkelt's gate | 209.06 0.01 88.91 | 0 | room 0 (`inst:222-239`) | `rows:545-551` |
| 43203 | Theolen's gate | 181.24 -29.11 88.91 | 0 | room 1 | `rows:552-559` |
| 43184 | Malicia's gate | 151.77 -0.6 88.9 | 0 | room 2 | `rows:560-566` |
| 35798 | Illucia's gate | 204.33 0.01 76.17 | 0 | room 3 | `rows:567-573` |
| 43188 | Barov's gate | 181.05 -21.35 76.13 | 0 | room 4 | `rows:574-581` |
| 43187 | Ravenian's gate | 159.75 -0.77 76.17 | 0 | room 5 | `rows:582-588` |
| 18892 | Kirtonos's gate | 288.44 92.96 109.97 | 0 | `inst:196-211`, `inst:156-166` | `rows:635-639`, `rows:739-749`, `rows:395` |
| 43208 | Brazier of the Herald | 325.12 93.64 101.64 | 1 | `go_brazier_herald` `hbd:10-27` | `rows:635-639` |
| 43192 | Viewing Room door | 174.38 77.94 104.8 | 1, flags 34 (locked), lock 1199 | `go_viewing_room_door` `hbd:112-123`, reopen `inst:125-128` | `rows:640`, spawn state `rows:753-759` |
| (entry 177304) | Dawn's Gambit (the placed object) | at the Viewing Room's focus 176111 (133.7 91.7) | | `vec:106-122` | `rows:610` |

Quest 4771 "Dawn's Gambit": item 12368 (its use places 177304 at spell focus 823 within 10 yd); objective required creature 10432 x 1
(Vectus's kill). The brazier 175564 carries lock 1179, whose key is 13523 Blood of Innocents (`Lock.dbc` 1179: type 1, index 13523; one
charge); the Viewing Room door 175167 carries lock 1199, key 13873 Viewing Room Key (`Lock.dbc` 1199) (section 9, F5 / F8).

### 1.3 The way in

Areatrigger 2567 "Scholomance - Entrance" to 190.819 126.329 137.227 on map 289 (level 45). The old cards stood One at 1282 -2600 95
(a23's spot, a guess); round 1 showed the walk from there stuck after 15 yd (`blocked at X 1282.2 Y -2584.9`, all 14 cards). Since
round 1 One stands at the exit landing of area trigger 2568 (1273.91 -2553.09 91.84, `areatrigger_teleport`), 9 yd from 2567's
centre 1282.05 -2548.73. Every Setup: out of the map, `.instance unbind 289`, a fresh instance by walking into the trigger (X1).

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the startup line names the module's state | `ldr:30` / `ldr:46` | no line (the module is not loaded) | none: a log read for the lab (6.8) | M | = by design | none |
| W2 | the module at the card's unit | `.npc aiinfo`: the class (1.1, world proof) | `(...CreatureEventAI)` | pick the unit by name, `.npc aiinfo`, `wait_for` the reply 20 s; either class is the premise, the class names the world | M | by world | all 14 |
| W3 | the AI name the same reply records | `AIName:  - ` on a restored world, `EventAI` where `rows` rides along | `AIName: EventAI` | the same reply, recorded | M | = / by world | all 14 |

### 1.5 Darkmaster Gandling (1853), "GA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GA1 | the sixth room boss's death summons him in the hall (180.73 -9.44 75.51), slot 0 IN_PROGRESS | `inst:136-138` (SPECIAL when all six DONE), `inst:344`, `inst:367-374` | each boss's death step 39 2890101 (`rows:287` and kin) under 10289332 (`rows:73`), `rows:607-609` | `seen 1853` 0 before k6, 1 within k6..k6+5; `.gps` at him within 2 yd of the spot | M | = | so-gandling |
| GA2 | his spawn yell "School is in session!" | `gan:64` (constructor) | 185321 `rows:249`, `rows:332` (broadcast 7145) | yell text k6..k6+5 `mn 1 mx 1` | M | = (guess: the C++ says it from the constructor, maybe before he is in the map) | so-gandling |
| GA3 | Winter Veil look 15732 while event 2 runs | `gan:66-67` | none | none: a card never runs `.event` | E | D5 | none |
| GA4 | Curse 18702 at 2 s, then 15-27 s | `gan:83`, `gan:128` | 185303 `rows:242`, `rows:323` | `start 18702 by 1853` a+1..a+4 `mn 1` | M | = | so-gandling |
| GA5 | Arcane Missiles 15790 at 4.5 s, then 10-16 s | `gan:81`, `gan:112` | 185301 `rows:240`, `rows:321` | `start 15790 by 1853` a+3.5..a+6.5 `mn 1` | M | = | so-gandling |
| GA6 | Shadow Shield 22417 on himself at 12 s, then 10-12 s | `gan:82`, `gan:120` | 185302 `rows:241`, `rows:322` | `start 22417 by 1853` a+11..a+14 `mn 1` | M | = | so-gandling |
| GA7 | Shadow Portal 17950 at a random player at 16 s, then every 20-35 s, while above 3 % | `gan:84`, `gan:134-148`, `gan:307` | 185324 under 289000 (41, >= 4 %) `rows:252`, `rows:348`, 2890010 `rows:591` | `start 17950 by 1853` a+15..a+18 `mn 1` (the C++ CastSpell `gan:148` casts it inside Arcane Missiles 15790 too, breaking the channel, i1-20261107-082144; rows 2890010 step 0 goes through TryToCast, which refuses it there: a rows defect, w1-20261107-121349); the next, t1 = the wave, t1+20..t1+37 | M | D3 | so-gandling-rooms |
| GA8 | 2 s after the portal: his threat on the target cut by 100 %, the target to one of six rooms | `gan:150-161` (`urand(0,5)`) | 2890010 +2 s `rows:592-593`, the pick 2890008 / 2890009 `rows:589-590` | `.gps` at One t1+2..t1+4: inside one of the six room boxes (5.1) | M | D1 | so-gandling-rooms |
| GA9 | the portal's target gone from the map within the 2 s: the C++ never portals again | `gan:151` (`else if` fails, `bShadowPortalCasted` stays true) | the step skips (`rows:22`) | none: needs a second player leaving in a 2 s window | M | D2 | none |
| GA10 | no portal at or below 3 % | `gan:134` | 289000 (>= 4 %) | push to 2 % (h1), no `start 17950` h1..h1+40 | M | D3 | so-gandling |
| GA11 | home after an evade: slot 0 FAIL, all six gates open | `gan:97-100`, `inst:172-195` | 185323 `rows:251`, `rows:341-347` | the six gates' `GO State` 0 at e+15 (one shut before e) | M | = | so-gandling-rooms |
| GA12 | his death yell "Class...dismissed." | `gan:94` | 185322 `rows:250`, `rows:334` (289101) | yell text d..d+3 `mn 1 mx 1` | M | = | so-gandling |
| GA13 | his death: slot 0 DONE, all six gates open | `gan:92`, `inst:172-195` | 185322 `rows:333-340` | the gates' `GO State` 0 at d+3 (one shut before d); the kill's premise is his `hp- 1853 0/` or a room gate's `go~ <entry> state 1 -> 0` in d..de (r220: from a room 64-68 yd off no health update reached One), with One alive dg..de (his evade's FAIL opens the gates too, `gan:100-104`) | M | = | so-gandling-rooms |
| GA14 | after a FAIL saved by a later DONE, a reload never summons him again | `inst:341`, `inst:361` (only IN_PROGRESS reset), `inst:136` | slot 0 flag 1 keeps 2 (FAIL); the gate's spawn state runs 2890101 under 10289330 (0 or 2): summoned | none: an instance reload | U | D4 | none |
| GA15 | a reload while he is IN_PROGRESS summons him again | `inst:361`, `inst:363` | slot 0 flag 1 (to 0 at load), spawn state 43201 | none: an instance reload | U | = | none |

### 1.6 The six rooms and the Risen Guards, "RG"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RG1 | the port shuts that room's gate and starts its count | `gan:163` and kin (BONEMINIONn IN_PROGRESS), `inst:222-230` and kin | 2890002-2890007 (slot 8+N 1, slot 15+N 0, gate shut) `rows:545-588` | the room's gate `GO State` 1 at t1+3 (0 before t1) | M | = | so-gandling-rooms |
| RG2 | 3 guards (Polkelt, Malicia, Illucia, Ravenian) or 4 (Theolen, Alexei) of entry 30000+N at the room's points, on the ported player | `gan:164-298` (`addThreatDirectly` 100000, `MoveChase`) | the same summons, attacking through the summon `rows:545-588` | `seen 3000N` = 3 or 4 at t1+3; `attack start by 3000N on One` t1..t1+6 `mn 1` | M | D6 | so-gandling-rooms |
| RG3 | the guards despawn 15 s out of combat (10 s for Ravenian's) | `gan:164` (TIMED_DESPAWN_OUT_OF_COMBAT 15000 / 10000) | the same despawn times | at t2 GM on: `seen 3000N` 0 at t2+18 | M | = | so-gandling-rooms |
| RG4 | each guard's death counts the room | `inst:231-239` and kin (`++m_uiBoneMinionCountN`) | 3000N01 prio 1 under 43001 `rows:667-737` | read through RG5 | M | = | so-gandling-rooms |
| RG5 | the gate opens at the last guard's death (count > 2 / > 3), not before | `inst:231-239` and kin | prio 2 under 289306-289317 (>= 3 / 4) `rows:56-67` | `GO State` 1 after g(N-1), 0 at gN+2; the wave is killed before the next portal (a second port starts a new count, `inst` IN_PROGRESS resets it) | M | = | so-gandling-rooms |
| RG6 | a second port to the same room restarts the count | `inst:222-230` (separate counters, never reset: a guess that they only grow) | slot 15+N set to 0 at each port | recorded if t2 lands in t1's room (1 in 6) | E | open | so-gandling-rooms (recorded) |

### 1.7 Kirtonos the Herald and the brazier, "KI"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KI1 | the brazier's use summons Kirtonos (315.03 70.54 102.15), slot 7 IN_PROGRESS | `hbd:10-27` | `rows:635-639` (slot 7 1, summon 10506) | `seen 10506` 0 before s, 1 at s+3 | M | = | so-kirtonos |
| KI2 | his gate shuts | `inst:196-203` | `rows:639` (18892 shut under 230000 AND 43001) | 18892 `GO State` 0 before s, 1 at s+3 | M | = | so-kirtonos |
| KI3 | the screech sound 557 | `hbd:22` | `rows:637` | none: no reader logs a sound | U | = | none |
| KI4 | a second use while he lives does nothing | `hbd:14-18` | terminate under 10289301 (slot 7 1 or 3) `rows:635` | use again s2: `seen 10506` stays 1 | M | = | so-kirtonos |
| KI5 | his intro emote "%s lets out a shrill cry." (base 1050601) | base | base | emote text s..s+10 `mn 1`; his intro flight: base 1050601 adds unit flags 33554434 (NOT_SELECTABLE \| NON_ATTACKABLE); 1050618 at waypoint 18 removes them with emote 15, ~34 s after the summon; a pick or a hit before `emote 15 by 10506` cannot land | M | = | so-kirtonos |
| KI6 | his death opens the gate | `inst:156-166` | 1050620 `rows:268`, `rows:395` | 18892 `GO State` 0 at d+3 | M | = | so-kirtonos |
| KI7 | his evade: slot 7 FAIL (base 1050602), the gate opens, the brazier resets, a new use summons again | `inst:204-210` | `rows:739-749` | at e: `seen 10506` 0 by e+10, 18892 `GO State` 0, brazier `GO State` 1; use at s3: `seen 10506` 1 | M | = | so-kirtonos |
| KI8 | slot 7 is never DONE: after a reload the brazier works again | `inst:361` (IN_PROGRESS to NOT_STARTED), no DONE anywhere | slot 7 flag 1 | none: an instance reload | U | = (SO2 item 5) | none |

### 1.8 Doctor Theolen Krastinov (11261), "TH"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TH1 | Rend 16509 at 8 s, then 10 s | `the:53`, `the:73` | 1126101 `rows:210`, `rows:285` | `start 16509 by 11261` a+7..a+10 `mn 1`, a+17..a+20 `mn 1` | M | = | so-theolen |
| TH2 | Backhand 18103 at 9 s, then 10 s; his victim's threat cut | `the:54`, `the:79-83` | 1126111 `rows:243`, `rows:324-325` | `start 18103 by 11261` a+8..a+11 `mn 1` (the threat cut recorded: One is alone) | M | = | so-theolen |
| TH3 | below 26 %: Frenzy 8269 and "%s goes into a killing frenzy!", again every 120 s | `the:55`, `the:89-96` (< 26.0) | 1126112 (<= 25) `rows:244`, `rows:326-327` | push to 24 % (h1): `start 8269 by 11261` h1..h1+3 `mn 1 mx 1`, the emote text `mn 1 mx 1` | M | D7 | so-theolen |
| TH4 | his death: slot 1 DONE | `the:57-61` | 1126120 `rows:211`, `rows:286-287` | read through GA1 (one of the six) | M | = | so-gandling |

### 1.9 Instructor Malicia (10505), "MA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MA1 | Call of the Grave 17831 at 4 s, then 65 s | `mal:54`, `mal:75-78` | 1050501 `rows:217`, `rows:294` (precise, flags 129, so-rows-r2) | `start 17831 by 10505` a+3..a+6 `mn 1` | M | = | so-malicia |
| MA2 | Corruption 11672 at 8 s, then 24 s | `mal:55`, `mal:83-89` | 1050502 `rows:218`, `rows:295` (precise, flags 129, so-rows-r2) | `start 11672 by 10505` a+7..a+10, a+31..a+34 | M | = | so-malicia |
| MA3 | Renew 10929 on herself at 15 s, then 10 s | `mal:57`, `mal:94-97` | 1050503 `rows:219`, `rows:296` | `start 10929 by 10505` a+14..a+17 `mn 1` | M | = | so-malicia |
| MA4 | three Flash Heals 10917, 5 s apart, at 22 s and 40 s later | `mal:56`, `mal:102-118` (22, 27, 32, then 30 s) | 1050511 every 40 s `rows:245`, `rows:328`, 2890001 `rows:542-544` | `start 10917 by 10505` a+21..a+34 `mn 3 mx 3`; again a+61..a+74 `mn 3` | M | = (D17 is Healing Touch) | so-malicia |
| MA5 | Healing Touch 9889 at 25 s, then 30 s | `mal:58`, `mal:121-136` (tests `HealingTouch_Timer < 2`: effectively 30 s) | 1050504 `rows:220`, `rows:297` (precise, flags 129, so-rows-r2: round 2 lost it to Renew's tick) | `start 9889 by 10505` a+24..a+27 `mn 1`, a+54..a+57 `mn 1` | M | D17 | so-malicia |
| MA6 | her death: slot 2 DONE | `mal:66` | 1050520 `rows:221`, `rows:298-299` | read through GA1 | M | = | so-gandling |

### 1.10 Lady Illucia Barov (10502), "IL"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| IL1 | Curse of Agony 18671 at 18 s, then 30 s | `ill:50`, `ill:68-71` | 1050201 `rows:212`, `rows:288` | `start 18671 by 10502` a+17..a+20 `mn 1` | M | = | so-illucia |
| IL2 | Shadow Shock 20603 at 9 s, then 12 s | `ill:51`, `ill:76-82` | 1050202 `rows:213`, `rows:289` | `start 20603 by 10502` a+8..a+11, a+20..a+23 | M | = | so-illucia |
| IL3 | Silence 15487 at 5 s, then 14 s | `ill:52`, `ill:87-90` | 1050203 `rows:214`, `rows:290` | `start 15487 by 10502` a+4..a+7, a+18..a+21 | M | = | so-illucia |
| IL4 | Fear 6215 at 30 s, then 30 s | `ill:53`, `ill:95-98` | 1050204 `rows:215`, `rows:291` | `start 6215 by 10502` a+29..a+32 `mn 1` | M | = | so-illucia |
| IL5 | her death: slot 3 DONE | `ill:59` | 1050220 `rows:216`, `rows:292-293` | read through GA1 | M | = | so-gandling |

### 1.11 Lord Alexei Barov (10504), "AL"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AL1 | Immolate 15570 at 7 s, then 12 s | `ale:46`, `ale:64-70` | 1050401 `rows:222`, `rows:300` | `start 15570 by 10504` a+6..a+9, a+18..a+21 | M | = | so-alexei |
| AL2 | Veil of Shadow 17820 at 15 s, then 20 s | `ale:47`, `ale:75-78` | 1050402 `rows:223`, `rows:301` | `start 17820 by 10504` a+14..a+17 `mn 1` | M | = | so-alexei |
| AL3 | his death: slot 4 DONE | `ale:55` | 1050420 `rows:224`, `rows:302-303` | read through GA1 | M | = | so-gandling |

### 1.12 Lorekeeper Polkelt (10901), "PO"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PO1 | at the pull his disease aura 12038 on himself | `pol:55-58` | 1090111 `rows:246`, `rows:329` | `start 12038 by 10901` a..a+2 `mn 1` (or his `.list auras`) | M | = | so-polkelt |
| PO2 | Volatile Infection 24928 at 38 s, then 32 s | `pol:50`, `pol:72-75` | 1090101 `rows:225`, `rows:304` | `start 24928 by 10901` a+37..a+40 `mn 1` | M | = | so-polkelt |
| PO3 | Corrosive Acid 8245 at 45 s, then 25 s | `pol:51`, `pol:80-83` | 1090102 `rows:226`, `rows:305` | `start 8245 by 10901` a+44..a+47 `mn 1` | M | = | so-polkelt |
| PO4 | Noxious Catalyst 18151 at 35 s, then 38 s | `pol:52`, `pol:88-91` | 1090103 `rows:227`, `rows:306` | `start 18151 by 10901` a+34..a+37 `mn 1` | M | = | so-polkelt |
| PO5 | his death: slot 5 DONE | `pol:63` | 1090120 `rows:228`, `rows:307-308` | read through GA1 | M | = | so-gandling |

### 1.13 The Ravenian (10507), "RA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RA1 | Trample 15550 at 24 s, then 10 s | `rav:51`, `rav:70-73` | 1050701 `rows:235`, `rows:315` | `start 15550 by 10507` a+23..a+26 `mn 1` | M | = | so-ravenian |
| RA2 | Cleave 20691 at 15 s, then 7 s | `rav:52`, `rav:78-81` | 1050702 `rows:236`, `rows:316` | `start 20691 by 10507` a+14..a+17, a+21..a+24 | M | = | so-ravenian |
| RA3 | Sundering Cleave 25174 at 40 s, then 20 s | `rav:53`, `rav:86-89` | 1050703 `rows:237`, `rows:317` | `start 25174 by 10507` a+39..a+42 `mn 1` | M | = | so-ravenian |
| RA4 | Knock Away 10101 at 32 s, then 12 s | `rav:54`, `rav:94-97` | 1050704 `rows:238`, `rows:318` | `start 10101 by 10507` a+31..a+34 `mn 1` | M | = | so-ravenian |
| RA5 | his death: slot 6 DONE | `rav:61` | 1050720 `rows:239`, `rows:319-320` | read through GA1 | M | = | so-gandling |

### 1.14 Ras Frostwhisper (10508), "RF"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RF1 | Ice Armor 18100 on himself out of combat | `ras:60` (Reset) | 1050811 spawned `rows:247`, `rows:330` | `.list auras` at him before a: 18100 | M | = | so-ras |
| RF2 | Ice Armor 18100 at 2 s in combat, then 180 s | `ras:53`, `ras:69-72` | 1050801 `rows:229`, `rows:309` | `start 18100 by 10508` a+1..a+4 `mn 1` | M | = | so-ras |
| RF3 | Frostbolt 21369 at 8 s, then 8 s | `ras:54`, `ras:77-83` | 1050802 `rows:230`, `rows:310` | `start 21369 by 10508` a+7..a+10, a+15..a+18 | M | = | so-ras |
| RF4 | Freeze 18763 at 18 s, then 24 s | `ras:56`, `ras:88-91` | 1050803 `rows:231`, `rows:311` | `start 18763 by 10508` a+17..a+20 `mn 1` | M | = | so-ras |
| RF5 | Fear 26070 at 45 s, then 30 s | `ras:58`, `ras:96-99` | 1050804 `rows:232`, `rows:312` | `start 26070 by 10508` a+44..a+47 `mn 1` | M | = | so-ras |
| RF6 | Chill Nova 18099 at 12 s, then 14 s | `ras:55`, `ras:104-107` | 1050805 `rows:233`, `rows:313` | `start 18099 by 10508` a+11..a+14 `mn 1` | M | = | so-ras |
| RF7 | Frost Volley 8398 at 24 s, then 15 s | `ras:57`, `ras:112-115` | 1050806 `rows:234`, `rows:314` | `start 8398 by 10508` a+23..a+26 `mn 1` | M | = | so-ras |
| RF8 | Ice Armor again after an evade | `ras:60` via `ScriptedAI.cpp:88-106` (at the evade's start) | none since so-rows-r2 (1050812 deleted): the core's home `LoadCreatureAddon` recasts the template aura (`HomeMovementGenerator.cpp:82-91`); round 2 had it twice | `.list auras` at him at e+15 (home): 18100 | M | D14 | so-ras |

### 1.15 Jandice Barov (10503) and her illusions (11439), "JA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| JA1 | Curse of Blood 16098 at 10 s, then 30 s | `jan` UpdateAI | 1050311 `rows:259`, `rows:360` | `start 16098 by 10503` a+9..a+12 `mn 1` | M | = | so-jandice |
| JA2 | at 15 s she hides, back 3 s later | `jan:117-152` | 1050312 `rows:260`, `rows:361-378`, 2890013 +3 s `rows:601-606` | j1 = `seen 11439` > 0; r1 = TargetByName Jandice succeeds again; r1 - j1 in 2.5..4.5 s | M | = | so-jandice |
| JA3 | ten illusions summoned around her (60 s) | `jan:148` | `rows:368-377` (ten summons 11439, 60000) | `seen 11439` = 10 at j1+1 | M | = | so-jandice |
| JA4 | back: hostile, selectable, fighting | `jan:117-126` (faction 14) | 2890013 `rows:601-606` | at r1+1: TargetByName "Jandice Barov" and `UnitCanAttack('player','target')` true | M | = | so-jandice |
| JA5 | the illusions go once she has taken more than 500 damage after her return | `jan:101-113` | a health mark at her return, condition 289437 at 1 % = 404 of 40388 (so-rows-r2; r1 had 2 %) | r1+1: `.damage 100` at her (h1): `seen 11439` still 10 at h1+2; `.damage 600` (h2): `seen 11439` 0 at h2+2 | M | D9 | so-jandice (red on rows at h1) |
| JA6 | how she hides | faction 35, unselectable, invisible (`jan:148-152`) | unselectable, model 11686, stays hostile, threat -99 `rows:361-367` | at j1+1 recorded: TargetByName result, `.npc info` faction (FALLBACK read) | M | D8 | so-jandice (recorded) |
| JA7 | an evade while hidden leaves her as she was | Reset only clears `Invisible` (`jan:59-67`): faction 35, unselectable for good | 1050314 reached home `rows:262`, `rows:381-385` (selectable, model back, phase 0) | j2: `.gm on` (a GM gets her flags without NOT_SELECTABLE and keeps her in sight, `Player.cpp:3489-3500`), a pick, `.npc evade` inside the 3 s hide (two premises), GM off; at e+5 past her own return: TargetByName succeeds as a player, faction not 35. No eyes clause: her illusions (60 s) stand around her (round 2) | M | D10 | so-jandice |
| JA8 | her death: the illusions go, Drop Journal 26096 | `jan:93-99` | 1050315 `rows:263`, `rows:386-389` | `seen 11439` 0 at d+2 (killed while hidden would hold them: the kill comes after r1); `start 26096 by 10503` d..d+2 `mn 1` | M | = | so-jandice |
| JA9 | an illusion's Cleave 15584 | `jan` (illusion struct, `SPELL_CLEAVE` `jan:40`) | 1143911 `rows:264`, `rows:390` | `start 15584 by 11439` j1..j1+12 `mn 1` | M | = | so-jandice |
| JA10 | her immunity to magic | a guess: `jan:59-67` (Reset) or the template | the template | none: One fights in melee | M | = | none |
| JA11 | while hidden she keeps chasing her victim | `jan:126-143` returns at once, `jan:158-181` calls no SetCombatMovement / MoveIdle / StopMoving: the chase generator runs on and she reappears next to him | 1050312 priority 5 (`43 0`, combat movement off) froze her where she hid: **rows defect** (A16), fixed by sc-st-chase (priority 5 deleted) | One's spot read before the hide (`ja0`), a step back of 12 yd from an illusion while she is hidden, her `.gps` at r1 against One's own: `ja11 near=yes` (6 yd or less) in r1..r1+6; premise `ja11 stepped=yes` (One moved 10 yd or more), and the wire forbid `move 10503 run to` for 2.5 s after her return (no re-chase) | M | = (rows red before sc-st-chase: the forbid hit and/or `near=no`) | so-jandice |

### 1.16 Lord Blackwood (14695), "BW"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BW1 | his round of four points | `hbd:42-46`, `hbd:60-79` (MovePoint, MovementInform) | 1469513 spawned: waypoints of the template path `rows:265`, `rows:391-392`, `rows:642-664` | summoned (FALLBACK: event 81 is never active); GM on, `.gps` at him every 2 s for 60 s: the four points' squares visited in order | M | = | so-blackwood |
| BW2 | Multi-Shot 20735 at his victim out of melee | `hbd:86-95` (`!CanReachWithMeleeAutoAttack`) | 1469511 (range 5-30 yd) `rows:266`, `rows:393` | One at 15 yd: `start 20735 by 14695` a..a+4 `mn 1`; in melee: none a+6..a+12 | M | D15 | so-blackwood |
| BW3 | Shield Bash 11972 at 8 s, then 8 s | `hbd:63`, `hbd:96-102` | 1469512 `rows:267`, `rows:394` | `start 11972 by 14695` a+7..a+10 `mn 1` (in melee) | M | = | so-blackwood |
| BW4 | after an evade he resumes his round | `hbd:60-79` (from the last point) | the waypoint movement resumes | at e+15 `.gps` every 2 s for 30 s: on a round point's square | M | D16 | so-blackwood |

### 1.17 Vectus (10432), Marduk (10433) and the students (10475), "VE"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| VE1 | a player within 32 yd in his sight starts his path | `vec:81-101` | 1043211 under 289335 `rows:269`, `rows:396` | none: he walks his path from spawn anyway (movement 2), the start cannot be told apart | E | = | none |
| VE2 | Dawn's Gambit placed (x): 2 s later the object 177304 is gone | `vec:106-122` | 1043212 / 1043213 under 10289338 `rows:270-271`, 2890103 +2 s `rows:610` | One uses item 12368 at the focus; `.gobject near` every 0.5 s at x+1.8..x+2.8 lists 177304 (placed when the 1.5 s cast 17045 ends, x+1.55), not at x+5.5 (deleted 2 s after placing; the wire's `go-` comes ~2 s late, a visibility pass) | M | = | so-vectus |
| VE3 | 14 s on: every student transformed 18115, Marduk and the students hostile, Vectus yells "What is this?! How dare you!", his max health 888 | `vec:106-164` (`MonsterYell(6883)`, `SetMaxHealth(888)` `vec:156`) | 2890103 +14 s `rows:611-616`, 2890104 / 2890105 `rows:617-622` | `spell 18115` on wire x+13..x+17 `mn 16`; yell text `mn 1 mx 1`; `.npc info` at Vectus max health 888 (FALLBACK read) | M | = | so-vectus |
| VE4 | the student 48949 respawned for it | `vec:240-282` | 1047501 `rows:275`, `rows:404-437` | `.npc near 30` lists `GuidLow 48949` at x+20 | M | = | so-vectus |
| VE5 | a transformed student keeps 18115 after an evade and after its respawn | `vec:240-282` | 1047504 spawned, 1047505 home `rows:278-279`, `rows:473-536` | `.list auras` at a living student after e (home) and 20 s after a student's kill: 18115; 48949 respawned by the transform's hit (`vec:231-235`, `vec:284-288`; a killed student is despawned, `vec:280`, spawntime 18000 s): its `aura+ 10475 18115` line in x+13..x+18 | M | = | so-vectus |
| VE6 | Vectus's pull sets every student on his victim | `vec` Aggro | 1043214 `rows:272`, `rows:401` | `attack start by 10475 on One` a..a+4 `mn 3` | M | = | so-vectus |
| VE7 | a student's pull turns every student, Marduk and Vectus hostile | `vec:240-253` | 1047502 `rows:276`, `rows:438-440` | none: the card pulls Vectus (VE6) | M | = | none |
| VE8 | a transformed student's death: its corpse gone; Vectus and Marduk leave their group when none lives | `vec:255-282` | 1047503 `rows:277`, `rows:441-472`, 2890108 / 2890109 `rows:626-629` | none: the corpse's despawn is recorded only (`seen` count at d+2 in VE5's kill) | M | = | none |
| VE9 | Flamestrike 18399 at 2 s, then 30 s | `vec:73`, `vec:183-189` | 1043215 `rows:273`, `rows:402` | `start 18399 by 10432` a+1..a+4 `mn 1` | M | = | so-vectus |
| VE10 | Blast Wave 16046 at 14 s, then 12 s | `vec:74`, `vec:192-198` | 1043216 `rows:274`, `rows:403` | `start 16046 by 10432` a+13..a+16 `mn 1` | M | = | so-vectus |
| VE11 | the Gambit runs once per instance | `vec:106-122` (`m_uiGambitEvent_Timer`) | 10289338 (slot 21 = 0) `rows:77` | a second 12368 use at x2: no `spell 18115` x2..x2+20 | M | = | so-vectus |

### 1.18 The Viewing Room door (43192), "VD"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| VD1 | opened with its key | the core's lock 1199 | the same | `GO State` 1 before, 0 after One's use | M | = | so-vectus |
| VD2 | its opening sets slot 14 DONE | `hbd:112-123` | `rows:640` (slot 14 3 under 230000) | none: a slot is not readable in play (read through VD3) | U | = | none |
| VD3 | it stays open after a reload | `inst:125-128` | spawn state 43192 under 289319 `rows:753-759` | none: an instance reload | U | = | none |

### 1.19 The corpses and the Spectral Projection, "CO"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CO1 | the Unstable Corpse's disease aura 12038 at its pull | `tra:9`, `tra` Aggro | 1048001 `rows:253`, `rows:349` | `start 12038 by 10480` a..a+2 `mn 1` | M | = | so-corpses |
| CO2 | its Explosion 17689 at its death | `tra:10`, `tra` JustDied | 1048002 `rows:254`, `rows:350` | `start 17689 by 10480` d..d+2 `mn 1` | M | = | so-corpses |
| CO3 | the Reanimated Corpse's disease aura 12038 at its pull | `tra` Aggro | 1048102 `rows:256`, `rows:352` | `start 12038 by 10481` a..a+2 `mn 1` | M | = | so-corpses |
| CO4 | at its last health it lies dead 10 s, then rises whole, once | `tra:~60-132` (health 0, `m_bHasRessed`) | 1048101 (floor 1 hp at spawn), 1048103 at 1 % `rows:255-257`, `rows:351-357`, 2890011 `rows:594-599` | push to 1 % (h1), One's swings to its last health (fl), then the swing stops: UnitHealth 0 or 1 at fl+2..fl+8, `hp+ 10481` (the rise) h1..fl+11.5, UnitHealth = max at fl+11.5 (C++ lies at 0 with an `hp- 10481 0/` wire line: SetHealth(0), not a death) | M | D11 | so-corpses |
| CO5 | after an evade it fakes death again | Reset clears `m_bHasRessed` (`tra`) | the floor is set only at spawn (1048101): a second 1 % has no floor | e, p2, push to 1 % (h2): lies again (as CO4) | M | D12 | so-corpses (red on rows) |
| CO6 | the Spectral Tutor's projection (base 1049803 / 1049804) hit by 17652: the Tutor healed 1000, the projection gone | `tra:160-173` (`RemoveFromWorld`) | 1126311 `rows:258`, `rows:358-359` | **U:** the 1000 heal amount per projection is not verified: the Tutor returns from Image Projection at full health (i1-20261107-112318: 758/7580 → 7580/7580; round 4: 8059/8059), so the heals cannot be read; the card verifies the 5 projections seen and gone and the Tutor's return: `start 17651 by 10498` (1049803; 17652 comes 5.5 s later from 1049804, triggered and while he is invisible: no wire line, round 4); `seen 11263` 5, no projection swing from the Tutor's return to `tze`, then `.gm on` (the C++ removes a projection by a bare `RemoveFromWorld`, so a standing client is never told: the GM toggle refreshes One's view) and `gone 11263` 5 by `tzg` (review a4feaec3f); his health before and at the return is recorded, not asserted. SO2 item 13 | U | D13 | so-corpses (seen, gone, return) |
| CO7 | the base 1126301 is gone (no double heal) | the C++ never reads it | deleted `rows:24` | **U:** no double heal is not verified, for the same reason (the Tutor returns at full health, so no heal can be counted) | U | = | none |

### 1.20 Base data, quests, places ("T", "Q", "X")

| # | What | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|
| T1 | the trash (10469-10478, 10486, 10489, 10491, 10495, 11258, 11551, 11582): base EventAI, the same on both | none: base | M | = | none |
| T2 | Rattlegore 11622 (spell list 116220), Blood Steward 14861 | none: base | M | = | none |
| T3 | Marduk 10433 (1043301 / 1043302, spell list 104330) | none: he fights beside Vectus (VE6 recorded) | M | = | none |
| T4 | Kormok 16118 and its trigger 16047 (EventAI; `kor` dead, SO2 item 10) | none: an event summon | M | = | none |
| T5 | the Spectral Tutor's own casts (1049803 / 1049804) | none: CO6 leans on them | M | = | none |
| T6 | the Risen Guards' death row (3000001 and kin) feeding the instance on a C++ world | read through RG5 | M | = | so-gandling-rooms |
| Q1 | Vectus's kill completes quest 4771 | `IsQuestComplete` index of 4771 true at d+2 | M | = | so-vectus |
| X1 | the way in by the trigger 2567 | `.gps` map 289 within 3 yd of 190.8 126.3 137.2 after the walk | M | = | all 14 |

### 1.21 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | Gandling's room pick | `urand(0,5)`: 1/6 each (`gan:159`) | 50/50, then 33/33/34: 16.5 / 16.5 / 17 % (`rows:589-593`) | **rows defect, low**; fix: one START_SCRIPT with six ids and SF_GENERAL_UNIFORM_PICK 0x400 (`ScriptMgr.h:1271`) | nobody: two ports cannot tell the rate |
| D2 | the portal's target gone in the 2 s | stuck: no portal for the rest of the fight (`gan:151`) | the step skips, the next portal comes (`rows:22`) | **module wrong, medium** (SO2 item 1); the rows carry the meant behaviour | nobody solo |
| D3 | the portal's health gate | > 3.0 % (`gan:134`) | >= 4 % whole percent (289000) | none: 3.0-3.99 % lasts one hit on 50300 hp | GA10 reads 2 % |
| D4 | a reload after a saved FAIL | never summoned again (`inst:136`, `inst:361`) | summoned (spawn state 43201, 10289330) | **module wrong, medium** (SO2 item 2); the rows carry the meant behaviour | nobody (GA14 U) |
| D5 | Gandling's Winter Veil look 15732 | while event 2 runs (`gan:66-67`) | none | **rows defect, low**; fix: a spawned row under a game-event condition | nobody (GA3 E) |
| D6 | the guards' attack | 100000 threat on the ported player, chase (`gan:166-168`) | the summon's attack on the player | accepted (`rows:21`); open for a group (another member near could draw them) | nobody solo |
| D7 | Theolen's frenzy gate | < 26.0 % | <= 25 % | none: 25.0-25.99 % is one hit | TH3 pushes to 24 % |
| D8 | Jandice hidden | faction 35, unselectable, invisible | unselectable, model 11686, hostile, threat -99 (`rows:18`) | **rows defect, low** (accepted in the rows header; visible to a player: the model stays) | JA6 records it |
| D9 | the end of the illusions | after more than 500 damage (`jan:101-113`) | more than 1 % of max health (404 of 40388) below the mark set at her return (condition 289437, so-rows-r2) | accepted: condition 65 takes whole percents only, so 404-500 hp lost ends them on rows, not on C++; the card's 100 and 600 hits split the same on both | so-jandice JA5: red on rows |
| D10 | Jandice evading while hidden | stays faction 35 and unselectable for good (`jan:59-67`) | shown and hostile again (1050314) | **module wrong, medium**, fixed by SO2 item 3 in 1181dev; the rows carry the meant behaviour | so-jandice JA7: green on both (review F6) |
| D11 | the Reanimated Corpse lying | health 0 | health 1 (floor) | none: both read as down; C++ writes `hp- 10481 0/` for the lie | CO4 accepts 0 or 1 |
| D12 | the Reanimated Corpse after an evade | fakes death again (Reset) | no floor after the first rise (1048101 runs only at spawn) | **rows defect, low**; fix: event 11 mode 0 plus a reached-home row (event 21) re-setting the floor and re-arming 1048103 | so-corpses CO5: red on rows |
| D13 | the projection's end | `RemoveFromWorld` (`tra:160-173`) | despawn (command 18) | **module wrong, low** (SO2 item 7) | nobody: both are gone |
| D14 | Ras's Ice Armor after an evade | at the evade's start (Reset in EnterEvadeMode) | at home (the core's `LoadCreatureAddon`, 1050812 deleted in so-rows-r2) | none: both have it once at home | RF8 reads at home |
| D15 | Blackwood's Multi-Shot gate | out of melee reach | 5-30 yd (`rows:20`) | accepted: the gap is 0-5 yd outside melee reach | BW2 reads 15 yd and melee |
| D16 | Blackwood's round after an evade | from the last point reached (`hbd:67-79`) | the waypoint movement's own resume | **open**: the rows may restart at point 1 | BW4 reads the squares only |
| D17 | Malicia's Healing Touch | `< 2` test (`mal:126`): every 30 s in effect | 25 s, then 30 s | none (SO2 item 4 for the code) | MA5 |
| D18 | the students' per-guid slots | per student in the C++ | 289340+ DB_GUID per base guid | none for the 32 base guids | VE3 counts 16 |
| D19 | Kirtonos's slot | never DONE | never DONE | none: the same on both (SO2 item 5) | nobody (KI8 U) |

### 1.22 Under the loaded module

On a C++ world the module's units find their script by name first (`CreatureAISelector.cpp`): where `rows` is applied beside the
module (`ai_name` EventAI, W3) their rules never run, so nothing runs twice. The map's instance script is `instance_scholomance`:
condition 43001 (type 63, not instance-scripted) is false and 230000 (type 62, script not loaded) is false, so the gate rows, the slot
writes, the brazier's and the door's `gameobject_scripts`, the guards' count steps (`rows:667-737`) and the spawn states are idle.
The base rows run on both worlds and feed whichever instance is there: Kirtonos's 1050602 (slot 7 FAIL) and the Risen Guards'
3000001 and kin (slot 8+N DONE) call `SetData` of `instance_scholomance` on a C++ world, the slot rows on a rows world. `rows:751`
(2353 movement 0) holds on both worlds and is idle on both while event 81 is off. The rows header says "Map 289 keeps
instance_scholomance ... Jandice, Vectus and the students (the core)" (`rows:25-26`): stale since AM2 (a doc defect, 8.2).

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a23v (126 lines, i3) | Vectus and the students on rows: `.additem 12368`, `.go creature 48949` past the Viewing Room door, `walk_to [128.5, 92.0]`, the use; `spell 18115` on wire `mn 16`, `GuidLow 48949` in `.npc near 30`, `.list auras` 18115; Krok 2 leash / evade keeps 18115 (FALLBACK `.damage 100 3 403`); Krok 3 a killed and respawned student transformed again | yes for VE3-VE5; the hop past the shut door breaks the door rule | **rewritten** as so-vectus |
| a23vc (125 lines, i2) | the same on C++ | the same | **removed**: the new card runs on both worlds |
| a23 (208 lines) | Ras's aura before the pull, his evade aura, Malicia's Call of the Grave / Corruption and heals, Polkelt's spells, Jandice's illusions gone at the first hit, the C++ Ras aura with no double; with `console module unload/load` | partly: the reads are sound, the module switch breaks the convention; the Jandice read assumes the rows' first hit (D9) | **rewritten** as so-ras, so-malicia, so-polkelt, so-jandice |
| a23-d6 (216 lines) | a23 plus a B175 forbid | the same | **removed** |
| a23-i3 (193 lines) | a23-d6 without the module lines, for i3 | the same | **removed** |
| ar16 (144 lines) | Gandling by `.npc summon 1853`, the six gates by `.gobject info`, `.gps` every second after the portal, GM-on evade and the gates reopening; Blackwood by `.npc summon 14695`, his square by `.gps` prefixes | the portal and gate reads are sound; the summon skips GA1 / GA2 | **rewritten** as so-gandling-rooms and so-blackwood (Gandling now by the six kills) |

Rewritten 3 (a23v, a23, ar16), new 9, removed 3 (a23vc, a23-d6, a23-i3). `retire` in `so_cards.py` removes the six old folders with
their `MAP.tsv` entries (lines 491-496) and `INDEX.md` entries (lines 85-89, 346), and the flat `Claude outputs/karty/test/a23v.toml`,
`a23vc.toml`, `a23.toml`, `a23-d6.toml`, `a23-i3.toml` and `ar16.toml` on trt main (all six exist today; memory: retire removes the
flat). This sheet touches none of them.

## 3. Gap classes (every E and U line)

- **E** (3): GA3 (Winter Veil: needs game event 2, a card never runs `.event`); RG6 (a chance: the second port lands in the first's
  room 1 in 6; recorded); VE1 (his path runs from spawn anyway).
- **U** (8): GA14, GA15, KI8, VD3 (an instance reload is refused under the lab lease); VD2 (a slot is not readable in play); KI3 (no
  reader logs a sound); CO6's heal amount and CO7 (the Tutor returns from Image Projection at full health, C++ rounds 4 and 5, so no heal
  can be read; CO6's projections seen and gone and his return are still read by so-corpses; SO2 item 13).

## 4. Party spec

One, Alliance, level 60 (`.levelup`, read by `UnitLevel('player')`) against bosses of 60-62. One holds a boss by melee and keeps
alive by `.modify hp` heals between reads (it sets max too: fine on One, never on a boss); a boss's health only by `.damage` pushes.
All 14 cards are One alone. Guess, said: Gandling may evade when his only target is ported (his threat on One is cut by 100 % at
GA8); if 231 sees that, so-gandling-rooms takes a grouped Two (the memory recipe: One 1, Two 4) who holds him in the hall while One is
ported, Two engaging by its own swing.

## 5. Card plan (14 cards)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| so-gandling | `Gandling` | i2 (or i1 / w2) | i3 (or w1) | Setup; Call; Pull; Timers; Low; Death | W2, W3, X1, GA1, GA2, GA4-GA6, GA10, GA12, TH4, MA6, IL5, AL3, PO5, RA5 | 420 s |
| so-gandling-rooms | `Gandling` | i2 | i3 | Setup; Pull; Portal; Guards; Portal2; Evade; Again; Death | W2, W3, X1, GA7, GA8, GA11, GA13, RG1-RG5, RG6 (recorded), T6 | 900 s |
| so-kirtonos | `Kirtonos` | i2 | i3 | Setup; Use; Second; Evade; Reuse; Death | W2, W3, X1, KI1, KI2, KI4-KI7 | 420 s |
| so-theolen | `Theolen` | i2 | i3 | Setup; Pull; Timers; Frenzy; Death | W2, W3, X1, TH1-TH3 | 260 s |
| so-malicia | `Malicia` | i2 | i3 | Setup; Pull; Timers; Heals; Death | W2, W3, X1, MA1-MA5 | 330 s |
| so-illucia | `Illucia` | i2 | i3 | Setup; Pull; Timers; Death | W2, W3, X1, IL1-IL4 | 330 s |
| so-alexei | `Alexei` | i2 | i3 | Setup; Pull; Timers; Death | W2, W3, X1, AL1, AL2 | 200 s |
| so-polkelt | `Polkelt` | i2 | i3 | Setup; Pull; Timers; Death | W2, W3, X1, PO1-PO4 | 300 s |
| so-ravenian | `Ravenian` | i2 | i3 | Setup; Pull; Timers; Death | W2, W3, X1, RA1-RA4 | 260 s |
| so-ras | `Ras` | i2 | i3 | Setup; Before; Pull; Timers; Evade; Death | W2, W3, X1, RF1-RF8 | 344 s (r220: + the clear) |
| so-jandice | `Jandice` | i2 | i3 | Setup; Pull; Hide; Return; Hits; Evade-hidden; Death | W2, W3, X1, JA1-JA9, JA11 (JA6 recorded) | 360 s |
| so-blackwood | `Blackwood` | i2 | i3 | Setup; Round; Range; Melee; Evade; Death | W2, W3, X1, BW1-BW4 | 600 s |
| so-vectus | `Vectus` | i2 | i3 | Setup; Door; Gambit; Reads; Evade; Respawn; Pull; Death; Again | W2, W3, X1, VE2-VE6, VE9-VE11, VD1, Q1 | 480 s |
| so-corpses | `_dungeon` | i2 | i3 | Setup; Unstable; Reanimated; Evade; Again; Tutor | W2, W3, X1, CO1-CO7 | 300 s |

Expected reds: **rows JA5** (D9: the illusions go at the first hit), **rows CO5** (D12: no second fake death). C++ JA7 (D10) is off
the list: SO2 item 3 restores her in Reset (section 9, F6). Possible, a guess for the lab: C++ GA2 (the spawn yell from the
constructor may never reach the client). D1, D2, D5 are not seen by any card.

### 5.1 Card spec

A generator `test-cases/Scholomance/so_cards.py` on the pattern of `Scarlet-Monastery/sm_cards.py` and `Stormwind-Vaults/sv_cards.py`
(`render`, `write_card`, `update_map`, `retire`, `pick`, `pick_alive`, `gm_kill`, `hp_to`, `lab_proof`, `trash_clear`,
`engage_at_spawn`, `back_off`, `gps_probe`, `trtheard`, `FERR`). Each card's `[card]`: `dungeon = "Scholomance"`, `suites =
["Scholomance"]`, `covers = ["modules/mod-scholomance/"]`, `depends` = the module, `rows:Scholomance`, `trt:crates/trt/`; a header
comment naming its C++ run and its rows run, and its ROWS_PENDING list (empty for all 14; the rows exist). Quotes cite the row ids.
English text.

Rules every card keeps:
- **Setup premises, said, with room.** Out of the map, `.instance unbind 289`, a fresh instance by the trigger (1.3, X1); W2 waits for
  its reply (`wait_for` 20 s) in a 22 s window; `lab_proof` puts a `.gps` round trip between the pick and `.npc aiinfo`; the unit's
  `seen <entry>` at the hop; One's level set and read. A premise failure is "nelze posoudit". FERR from Setup.
- **A card tests only its own thing.** The Setup sets only the state the subject needs, read from the module and the rows and cited (the C++ line, the row id). It does not start with walks: it first clears the interfering trash by AoE, then reaches the subject with one teleport (`.go creature` / `.go xyz`) next to him, on his level, within pull reach, followed by a `.gps` same-level premise (|dz| < 3, distance <= 15 yd); a walk stays only when the walk is the subject, and then the card states `setup_reason`. No per-spawn hops, no kill of a unit the subject does not need dead.
- **The trash clear (the SM rule of hop-and-kill per spawn is withdrawn).** Clear only the trash that interferes with the subject (it would join the fight, stand on the walk, or is a unit the card reads), by the server-side clear action or by `.aoedamage`, as far as possible from outside, where a hop in would aggro. Then one teleport next to the subject, on his level, within pull reach, followed by a `.gps` same-level premise (|dz| < 3, distance <= 15 yd). A walk-in to a unit uses navmesh `walk_to` legs, never a straight `until CheckInteractDistance` hold, unless the same-level premise came first. "Hop" means a GM `.go` teleport. No per-spawn hops, no hop-again retry, no name pick per spawn. Marks `tc0` / `tce`. A walk stays only when the walk is the subject, and then the card states `setup_reason`. The premise stays a wire read of the deaths: `hp- <entry> 0/` per entry after `tce`, with min counts of the listed spawns that interfere.   The lists (candidates for the clear, not hops): the base spawns of the trash entries within 40 yd in 3D of the card's fight and walk
  spots (30 yd around the three corpse spawns), the farthest first so the last hop leaves One near the fight; never a boss, never a
  unit the card reads. The read-back `hp- <entry> 0/` per unit after `tce`; in the fight windows a premise forbid of `attack start by
  <entry> on ` for the clear's entries. The Reanimated Corpses (10481) are killed first and again from `tcf`; their read-back is a
  `faker down <guid>` per corpse at the second pass (no living one within 11.1 yd as a player's client sees it). On rows the floor
  1048101 holds against `.die`, so the second pass (only it: 9.2) despawns a standing corpse by `.trace clear r=12`, then `.gm off`
  until the client drops it, the read, `.gm on` (all gated on a corpse that still reads alive: never said on C++). A missing spawn on a world is a cannot-judge, never a red.
- **Played, not set.** The pulls by One's swing (`engage_at_spawn`), the walks by `walk_to`, the uses by `use`. GM only for the
  setup (unbind, level, items, the trash clear, the six room kills of the two Gandling cards, Blackwood's summon), the health pushes
  (`hp_to`), the gated kills after the read windows (`gm_kill`, FALLBACK) and the reads (`.gps`, `.npc info`, `.list auras`,
  `.gobject near`, `.npc near`). No `.go` past a shut gate or door.
- **Anchored windows.** Every window starts at its mark and ends inside its step; the 500 ms tick of the rows timers is in each
  window's slack (+-1.5 s around a cast time, more for a range).

| card | where | hops | entries |
|---|---|---|---|
| so-gandling | the hall at 180.73 -9.44 75.51 | 0 (the six room bosses are `.die`d in Setup, not cleared) | none |
| so-gandling-rooms | the hall and the six rooms | 55 | 10469, 10470, 10471, 10472, 10477, 10478, 10480, 10481, 10486, 10489, 10491, 10495 |
| so-kirtonos | the brazier's room | 27 | 10476, 10481, 10485, 10489, 10495, 11258, 11582 |
| so-theolen | his room | 9 | 10486, 10489, 10495 |
| so-malicia | her room | 9 | 10469, 10472, 10477, 10478 |
| so-illucia | her room | 30 | 10480, 10481, 10491 |
| so-alexei | his room | 9 | the room's trash |
| so-polkelt | his room | 23 | the room's trash |
| so-ravenian | his room | 13 | the room's trash |
| so-ras | the pack east of his study (48900, 48901, 48904, 48907; r220: Chill Nova's knockback throws One into it at a+12) | 4 | 10471, 10477, 10500 |
| so-jandice | her room | 32 | 10470, 10476, 10481, 10485, 10489, 10495, 11258, 11551, 11582 |
| so-blackwood | the pull spot 221.36 133.58 109.64 | 51 | the hall's trash |
| so-vectus | the Viewing Room and the way to its door | 42 | the hall's trash (never 10475 / 10433) |
| so-corpses | 48939 / 48363 at 270 5 85; 48960 at 171.0 132.7 109.7 | 17 + 11 | 10480, 10481, 10491 (never the three read spawns) |

The cards, step by step:

- **so-gandling.** Setup: W2 at Theolen (`boss_theolenkrastinovAI` / `CreatureEventAI`), then One near the hall; the six room bosses
  killed by `.go creature` + `.die` (FALLBACK, setup; marks `k1`..`k6`, the last one with One in the hall: GA1 is GM-set, said). Call:
  `seen 1853` 0 before k6, 1 at k6+5, `.gps` within 2 yd (GA1); the yell `mn 1 mx 1` k6..k6+5 (GA2). Pull: `engage_at_spawn`, mark
  `a`. Timers: GA4-GA6 windows a..a+14; the portal is not read here (One may be ported: the card ends its reads at a+15 and, if One is
  ported, walks back by the opened gate, said). Low: `hp_to` 2 % (h1), no `start 17950` h1..h1+40 (GA10). Death: One's swings, `gm_kill`
  at h1+41 (FALLBACK), the death yell (GA12).
- **so-gandling-rooms.** Setup as so-gandling (W2 at Theolen, the six kills). Pull at `a`. Portal: `start 17950 by 1853`
  a+15..a+18 (t1); `.gps` at One t1+2..t1+4: in one of the six room boxes (GA8; boxes from the C++ teleport points `gan:162-298`, 15
  yd); the room's gate `GO State` 1 at t1+3 (RG1); `seen 3000N` 3 or 4 (RG2). Guards: the wave dies to GM hits said at once (FALLBACK; the next portal moves One 20-35 s after the teleport and swing kills took 60-150 s, round 2);
  marks `g1`..`gN` by the combat log's death count ("Risen Guard dies."; round 4: a dead target is replaced by its attacker at once, so a selection-based count missed two of three); the gate stays 1 after g(N-1) and is 0 at gN+2 (RG4, RG5, T6), each read a premise on its count (`dead=N`); no new wave (`seen 3000`) before the reads end (premise). One stays in the room to t1+40: the second portal's hit on One (or its new wave) in t1+21..t1+39 (GA7); if it lands in t1's room, RG6 recorded. Evade: at t1+40 `.gm on`, One out of
  his reach; RG3 (`seen 3000N` 0 at t2+18); GA11 (all six gates 0 at e+15). Again: GM off, a second pull (p2). Death: with a room gate
  shut by a third portal, `hp_to` 5 % and `gm_kill` (FALLBACK): all six gates 0 at d+3 (GA13).
- **so-kirtonos.** Setup: the brazier's needs from 6.4 (`.additem` if it takes an item); W2 at a Reanimated Corpse of the clear list.
  Use: One walks to the brazier and uses it (s): KI1, KI2, KI5. Second: use again (s2), KI4. Evade: `.gm on`, out of reach (e): KI7's
  despawn, gate and brazier reads. Reuse: GM off, use at s3: `seen 10506` 1. Evade and Death each wait for his landing first (`emote 15 by 10506`). Death: pull, `hp_to` 5 %, `gm_kill`: KI6.
- **so-theolen, so-illucia, so-alexei, so-polkelt, so-ravenian.** Setup; Pull at `a`; the timer windows of their tables (the
  longest first cast is Polkelt's Acid at 45 s: his Timers step runs to a+50); so-theolen's Frenzy: `hp_to` 24 % (h1), TH3; Death:
  `gm_kill` after the windows.
- **so-malicia.** Setup; Pull; Timers MA1-MA3, MA5 to a+58; Heals MA4 a+21..a+74 (her health pushed to 60 % at a+20 so the heals
  have work; guess: a cast on a full-health self may be refused); Death.
- **so-ras.** Setup (r220: the pack east of the study cleared); Before: `.list auras` at Ras, 18100 (RF1); Pull (no clear trash attacks,
  the hold is the keep-alive); Timers RF2-RF7 to a+48; Evade: `.gm on`, out of reach, at e+15
  `.list auras` 18100 and a forbid of a double aura line (RF8); Death after a second pull.
- **so-jandice.** Setup; Pull at `a`; JA1 a+9..a+12; Hide: j1 = the first `seen 11439` > 0 (a+14..a+17): JA2, JA3, JA6 (recorded),
  JA9 j1..j1+12; Return: r1 (JA2, JA4); Hits: `.damage 100` at r1+1 (h1), `seen 11439` 10 at h1+2 (JA5, red on rows), `.damage 600`
  (h2), `seen 11439` 0 at h2+2; Evade-hidden: at her next hide (j2 = a second `seen 11439` rise, 25 s on), `.gm on` and back off 60
  yd; at e+20 GM off: TargetByName and faction (JA7); Death: a new pull, `gm_kill` after r of that pull (JA8). As built (round 2): the evade is `.gm on`, a pick and `.npc evade` at j2, proven inside the hide (a non-GM client drops her selection at the hide); the Death's pick of her return waits 0.5 s after its ClearTarget.
- **so-blackwood.** Setup: `.npc summon 14695` at 200.29 151.79 109.80 (FALLBACK, setup: spawn 2353 belongs to the never-active event
  81); W2 at him. Round: GM on, `.gps` at him every 2 s for 60 s: the four points of `hbd:42-46` (rows `rows:642-664`) in order (BW1).
  Range: GM off, One at 15 yd, swing-less: BW2. Melee: One in melee, BW3, no Multi-Shot a+6..a+12. Evade: GM on, out of reach, BW4.
  Death: `gm_kill`.
- **so-vectus.** Setup: `.additem 12368`, the door's key (6.4; FALLBACK if lock 1199 has no key item: `.go creature 48949` as a23v did,
  said, and VD1 cannot be judged); W2 at Vectus. Door: One uses 43192 (VD1). Gambit: `walk_to [128.5, 92.0]` (within 10 yd of the
  focus), uses 12368 (x): VE2, VE3, VE4. Reads: VE5 on 48949. Evade: a student pulled and lost by GM on; VE5 at home. Respawn (GM still on: One stands by the hostile Vectus and GM off here pulled him, round 2): the
  student killed by `gm_kill`, 20 s, VE5 again at a living student (and 48949's respawn aura at the transform, round 3). Pull: Vectus at `a`: VE6, VE9, VE10. Death: `hp_to` 5 %, `gm_kill`, Q1. Again: a second
  12368 (VE11).
- **so-corpses.** Setup: W2 at 48939 (`npc_unstable_corpseAI`). Unstable: pull 48939, CO1; `gm_kill`, CO2. Reanimated: pull 48363,
  CO3; `hp_to` 1 % (h1), One's swings, CO4. Evade: GM on, out of reach, back home. Again: p2, `hp_to` 1 % (h2), CO5 (red on rows).
  Tutor: pull 48960, `hp_to` 10 % at a+1, CO6 from his Image Projection 17651 to his return 6 s later: the five projections seen and gone and
  his return (the heal 17652 is invisible on the wire, and he returns whole, so the heal amount and CO7 are U; round 5).

## 6. Open SELECTs (the lab, read-only)

Ten points (eight SELECT groups and two log reads), then the lab questions for the lab. Run each on the world DB of i1, i2, w2, i3 and
w1 and answer per world in the port notes, then a section 9.x here. Points 1, 2, 4 and 6 matter
first. Column names as in the Vaults sheet's section 6; where a column name differs on a world, `SELECT *` with the same `WHERE`.

1. The templates per world (W3, 1.1):
   ```sql
   SELECT `entry`, `name`, `ai_name`, `script_name`, `faction`, `unit_flags`, `flags_extra`, `spell_list_id`, `health_max` FROM `creature_template` WHERE `entry` IN (1853, 10432, 10433, 10475, 10480, 10481, 10498, 10502, 10503, 10504, 10505, 10506, 10507, 10508, 10901, 11261, 11263, 11439, 14695, 16118, 16047, 30000, 30001, 30002, 30003, 30004, 30005);
   ```
2. Which worlds carry `rows` (expected on a rows world: 1853 7, 11261 4, 10505 6, 10502 5, 10504 3, 10901 5, 10508 8, 10507 5,
   10503 5, 11439 1, 14695 3, 10432 6, 10475 5, 10480 2, 10481 3, 11263 1 and no 1126301; on a C++ world the counts tell whether `rows`
   rides along idle):
   ```sql
   SELECT `creature_id`, COUNT(*) FROM `creature_ai_events` WHERE `creature_id` IN (1853, 11261, 10505, 10502, 10504, 10901, 10508, 10507, 10503, 11439, 14695, 10432, 10475, 10480, 10481, 11263, 10506) GROUP BY `creature_id`;
   SELECT COUNT(*) FROM `instance_data_slot` WHERE `map` = 289;
   SELECT * FROM `gameobject_spawn_state` WHERE `guid` IN (43192, 43201);
   SELECT COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 289000 AND 289436 OR `condition_entry` BETWEEN 10289301 AND 10289338;
   ```
3. The boss and read spawns (positions, respawn, movement):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `movement_type`, `wander_distance` FROM `creature` WHERE `map` = 289 AND (`id` IN (10432, 10433, 10502, 10503, 10504, 10505, 10507, 10508, 10901, 11261, 14695) OR `guid` IN (48949, 48939, 48363, 48960));
   ```
4. The objects and their locks (the brazier's needs, the Viewing Room door's key; lock 1199 itself is in `Lock.dbc`, read from the
   client data if the DB has no copy):
   ```sql
   SELECT g.`guid`, g.`id`, g.`state`, t.`type`, t.`name`, t.`flags`, t.`data0`, t.`data1`, t.`data2` FROM `gameobject` g JOIN `gameobject_template` t ON t.`entry` = g.`id` WHERE g.`guid` IN (43208, 43192, 43201, 43196, 43203, 43184, 35798, 43188, 43187, 18892);
   SELECT `entry`, `type`, `name`, `data0`, `data1` FROM `gameobject_template` WHERE `entry` IN (177304, 176111);
   ```
5. Game event 81 and Blackwood's spawn:
   ```sql
   SELECT * FROM `game_event` WHERE `entry` IN (2, 81);
   SELECT * FROM `game_event_creature` WHERE `guid` = 2353;
   ```
6. Quest 4771 and the Gambit's item:
   ```sql
   SELECT * FROM `quest_template` WHERE `entry` = 4771;
   SELECT `entry`, `name`, `spellid_1` FROM `item_template` WHERE `entry` = 12368;
   ```
7. Vectus's path and its scripts:
   ```sql
   SELECT * FROM `creature_movement` WHERE `id` = 48805 ORDER BY `point`;
   SELECT * FROM `creature_movement_scripts` WHERE `id` IN (4880502, 4880503);
   ```
8. The trash per entry (the clear lists' totals):
   ```sql
   SELECT `id`, COUNT(*) FROM `creature` WHERE `map` = 289 GROUP BY `id`;
   ```
9. The startup log of each world: the `[mod-scholomance]` line (W1): "registered from the module" on i1 / i2 / w2, none or
   "disabled" on i3 / w1.
10. The world's console after a fresh instance of 289: any error naming 1853, 10503, 14695 or a 2890xxx script (the FERR baseline).

For 231 (the lab, one question each, before the first runs):
- Does Gandling evade when One is his only target and is ported (threat cut 100 %)? If yes, so-gandling-rooms takes Two (section 4).
- Is the C++ spawn yell (`gan:64`, said from the constructor) heard by a player in the hall (GA2)?
- Does `.damage` reach Jandice's `DamageTaken` (C++) and event 37 (rows)? JA5 leans on it.
- Does TargetByName find a unit flagged unselectable (Jandice hidden, JA6)? The card reads by `.npc info` if not.
- Does GM on keep Vectus's sight event from firing (VE1; the card's GM hops pass him)?
- Where does Blackwood resume after an evade on each world (D16)?
- Which item opens the Viewing Room door (lock 1199), and does the brazier need Blood of Innocents?
- Does Malicia cast her heals at full health (MA4)?

## 7. Notes for the first runs (guesses, said)

- The six room kills in the Gandling cards are GM-set (`.die`): their death handlers run on both worlds (the slot / `SetData` writes
  are in the death paths: `the:57-61` and kin, `rows:287` and kin). If a world refuses the summon after six `.die`, the premise is
  "nelze posoudit" and GA1 goes to 231.
- Gandling's portal targets "a random player" on his threat list; solo it is always One. After the port his threat on One is zero:
  he may evade (section 4).
- The room boxes for GA8 are 15 yd around the C++ teleport points (`gan:162` and kin, the rows use the same points `rows:545-588`).
- Jandice's hide window is 3 s; the card anchors on `seen 11439` and never on a counted second.
- One at level 60 against level 61-62 bosses: their spells may miss or be resisted; the cards read `start <spell> by <entry>` (the
  cast), never the aura on One.
- Blackwood's round needs GM on (he is faction 14 and would pull One off it); the round read is GM-set, said.
- The Viewing Room door is locked (flags 34); its key is 13873 (`Lock.dbc` 1199, section 9 F8): so-vectus adds it, and a door that
  stays shut is a red VD1 (the FALLBACK hop to 48949 only lets the card go on).
- The a23 outside spot 1282 -2600 95 is carried over unmeasured; the first run checks it lands One in front of the trigger.

## 8. Coverage check (Opus, 2026-11-03)

Board task SO1. An independent inventory of the module (19 registered names, 2741 lines of C++) against `sql/base`: every entry
naming one of the scripts, the instance's entries (the gates, the brazier, the door, the Risen Guards), the summons (Gandling,
Kirtonos, the illusions, the guards, the projection) and the objects the scripts touch; against `rows` on fork/1181dev.

### 8.1 Every row to its card

Read by a card: W2, W3, GA1, GA2, GA4-GA8, GA10-GA13, RG1-RG5, RG6 (recorded), KI1, KI2, KI4-KI7, TH1-TH4, MA1-MA6, IL1-IL5,
AL1-AL3, PO1-PO5, RA1-RA5, RF1-RF8, JA1-JA9 (JA6 recorded), BW1-BW4, VE2-VE6, VE9-VE11, VD1, CO1-CO5, CO6 (U: its projections and the return, not the heal), T6, Q1, X1 (TH4, MA6, IL5,
AL3, PO5, RA5 through GA1; T6 through RG5). No card: W1 (a log read for the lab), GA9 (needs a second player leaving in 2 s), JA10 (One
is melee), VE7 (the card pulls Vectus), VE8 (recorded only), T1-T5 (base, the same on both); E: GA3, RG6 (recorded), VE1; U: GA14,
GA15, KI3, KI8, VD2, VD3, CO6 (the heal), CO7.

### 8.2 Rows defects and module defects

Rows defects (5): D9 medium (the illusions at the first hit; fix with SET_HEALTH_MARK 104 and a damage-taken row against the mark;
so-jandice JA5 red on rows); D12 low (no second fake death after an evade; fix: re-arm 1048101 / 1048103 at home; so-corpses CO5 red
on rows); D1 low (room pick 16.5 / 16.5 / 17 %; fix: SF_GENERAL_UNIFORM_PICK 0x400); D5 low (Gandling's Winter Veil look missing;
fix: a spawned row under a game-event condition); D8 low (Jandice's hidden look; accepted in the rows header, recorded by JA6). Rows
doc defects: the header's "Map 289 keeps instance_scholomance ... Jandice, Vectus and the students (the core)" (`rows:25-26`) is
stale. The rows carry the meant behaviour where the C++ is wrong (D2, D4, D10, D13); they must stay so when SO2 fixes the C++.

Module defects, the **SO2 list** (a fix on a branch off fork/1181dev 21ec9f264):
1. `gan:151`: the portal's target gone from the map in the 2 s leaves `bShadowPortalCasted` true and the timer spent: no portal for
   the rest of the fight. Medium. Fix: reset the flag and the timer when `GetUnit` fails.
2. `inst:341`, `inst:361`, `inst:136`: a FAIL saved by a later DONE (a guard's death, the door) survives `Load` (only IN_PROGRESS
   is reset) and `GetData` never returns SPECIAL again: no Gandling for that instance. Medium. Fix: reset FAIL to NOT_STARTED in
   `Load` too.
3. `jan:59-67`: Reset clears only `Invisible`; an evade while hidden leaves her faction 35 and unselectable for good. Medium. Fix:
   restore faction, flags and visibility in Reset (or JustReachedHome).
4. `mal:126`: `HealingTouch_Timer < 2` tests the wrong value (the others test `< diff`); the cast comes about every 30 s by luck of
   the reset. Low. Fix: `< diff`.
5. Kirtonos's slot 7 is never set DONE (`hbd:10-27`, `inst:156-166`, `inst:196-211`): after a reload the brazier summons a second
   Kirtonos. Low (the same on both worlds). Fix: DONE at his death in `OnCreatureDeath`, and the rows' 1050620 with it.
6. `vec:114-122`: the Gambit's GameObject pointer kept 2 s across updates; `inst:60-81`: the Vectus / Marduk guids not initialized.
   Low. Fix: keep the guid, look it up at use; initialize the guids.
7. `tra:160-173`: the projection removes itself by `RemoveFromWorld` inside its own spell hit. Low. Fix: `DespawnOrUnsummon`.
8. `gan:163` and kin: `m_pInstance` used without a null check in the room switch. Low.
9. Unused fields: Ravenian `HasYelled`, Polkelt `Darkplague_Timer`, Vectus `m_uiFrenzy_Timer`, the J'eevee enum in `h`. Trivial.
10. `kor` (129 lines) is compiled but never registered (`ldr:8-46` has no Kormok); Kormok runs as EventAI. Low (cleanup: remove it).
11. README "Module off" (README:39-48) lists Gandling's summon, the room gates, Kirtonos's gate, the door after a reload and Vectus as
    lost with the module; the rows carry all of them now. Low (doc).
12. `gan:64`: the spawn yell said from the constructor, possibly before he is in the map (a guess, 231). Low.
13. SO2: is the Tutor's full restore on return right (evade while invisible?). C++ round 5 (i1-20261107-112318): pushed to 758/7580,
    he was seen again after Image Projection 17651 at 7580/7580 (round 4: 8059/8059), so CO6's heal amount and CO7 are U. Open (a read).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every once-only line `mn 1 mx 1`; the summons `seen` with exact counts (1, 3 / 4, 10, 16); every forbid has its window; the gates read before and after; JA5 (rows), CO5 (rows) read red today; JA7 (C++) green since SO2 item 3 |
| 2. GM-set vs played | played: the walks, the pulls, the brazier and door uses, the Gambit's use, the guard kills, the walk back through a gate. GM-set: unbind, level, items, the trash clear, the six room kills (GA1's premise), Blackwood's summon and his GM-on round, the health pushes, the gated kills, the evades by GM on |
| 3. places a player cannot reach | no `.go` past a shut gate or door; so-vectus's hop past the locked door only as a FALLBACK when the key fails (VD1 red then) |
| 4. which world | W2 in every Setup (Theolen for the Gandling cards, a corpse for so-kirtonos), W3 recorded; the header names each card's C++ and rows run |
| 5. shortcut kills | the six room kills are GM-set and said; the boss deaths are gated kills after the read windows; the death reads (GA12, GA13, KI6, JA8, CO2, Q1) read the death itself |
| 6. anchored windows | `a`, `h1`, `h2`, `e`, `p2`, `d`, `s`..`s3`, `k1`..`k6`, `t1`, `t2`, `g1`..`gN`, `j1`, `j2`, `r1`, `x`, `x2`, each set by the act and ending inside its step |
| 7. scaled | nothing scaled; Ras's 180 s armour repeat and Malicia's 65 s call are read only at their first casts |
| 8. what the card does not see | the E and U rows (section 3); the room pick's rate (D1); a group's portal (D2, D6); an instance reload; sounds and looks |
| 9. console errors | FERR from Setup in every card |
| 10. staleness | `depends` = the module, `rows:Scholomance`, `trt:crates/trt/` |

## 9. Review (Opus, SO1 box 2, 2026-11-07)

Read against `agent-wiki/gaps-checklist.md`, this SHEET and the ten SV round-1 defects (Stormwind-Vaults SHEET 9.4); the data checks
use fork/1181dev `sql/base` (creature, creature_addon, creature_movement, creature_template, gameobject, item_template, areatrigger)
and the client's `Lock.dbc`. Cards regenerated by `so_cards.py`; `--check`, `trt lint-cards` (14 clean) and `trt play --dry` for all
14 pass. Nothing was run in a lab.

| # | Finding | Cards | State |
|---|---|---|---|
| F1 | A Reanimated Corpse (10481) fakes its death at any lethal hit, `.die` too (`scholo_trash.cpp` DamageTaken: health 0, 10 s, up whole; rows 1048101 the same): the clear's one `.die` left every listed corpse alive, and the fight's no-trash premise left 10481 out (SV defect 1) | every card with a clear | fixed: the corpses are killed first and again 12 s after the last of them lay down; 10481 is back in the no-trash premise. Round 1 (9.1): `.die` is a real death on C++, so the read-back spans both passes. Rows (9.2): the despawn by `.trace clear` only in the second pass, the `faker` read after `.gm off` |
| F2 | Every Setup said `.god on` (section 4 says One lives by heals; SV defect 5: god blocks a kill and holds One at 1 HP) | all 14 | fixed: `.modify hp 500000` read back by UnitHealthMax, `.god off` with its reply as a premise; `heal()` (self-pick, `.modify hp`, the hold for `You changed HP`, SV defect 4) before every Out, the guards, Gandling's second pull, the corpses' Again and Tutor, and Jandice's Death |
| F3 | The health push stopped under target + 5 %: Gandling's 2 % push could end at 7 % (GA10's window then reads a boss above the 3 % gate), the corpses' 1 % at 6 % (CO4 / CO5 never reach the last health) (SV defect 3) | so-gandling, so-corpses, so-vectus, so-theolen, so-malicia | fixed: target + min(1, target / 4) |
| F4 | Patrols: five walkers whose path comes within 30 yd of a fight were missing (48975 Risen Guard 14 yd of Jandice; 48812 Diseased Ghoul, 48789 Risen Guard 17 / 20 yd of Blackwood's round; 91327 Necrofiend, 91332 Risen Protector 20 / 28 yd of the Spectral Tutor), and no list hopped its walkers last (SV defect 2). Dead decorations: none in the data (health_percent 100 for all; 91422 Frail Skeleton lies with stand state 7 but is alive and dies to `.die`) | so-jandice, so-blackwood, so-corpses; all clears | fixed: added; the 11 listed walkers (movement 2) are hopped after the rest, twice, with a 1 s wait |
| F5 | The brazier 43208 (175564) carries lock 1179, key 13523 Blood of Innocents. The C++ summon is `GOOpen`, which only the open-lock spell calls (`EffectOpenLock` -> `OnGameObjectOpen`); the card's bare `use` (CMSG_GAMEOBJ_USE) runs the rows' `gameobject_scripts` but never `GOOpen`: KI1, KI2, KI5, KI7 would have been red on C++ for the card's own reason | so-kirtonos | fixed: `.additem 13523` (FALLBACK) before each of the three uses and a right-click on the brazier (the client opens a key lock with the key's spell); the spent key is each use's premise; holds on `seen 10506` instead of fixed waits |
| F6 | JA7 could not fall: the port 120 yd out never makes her evade while hidden (leash_range 0, so `Creature::Update`'s leash never runs; no threat-area evade in a dungeon; the unreachable evade needs 24 s; her UpdateAI returns before SelectHostileTarget while hidden), so the card read her own return 3 s later | so-jandice | fixed: `.npc evade` (OnLeaveCombat -> EnterEvadeMode -> Reset, FALLBACK) said at once on the second hide, her selection kept from the hits; premises: no "You should select a creature.", and the `.gps` barrier answered within 2.8 s of the hide's first illusion; the read is 5 s after her own return would be. Guarded guess for the lab: the server's selection holds while she is unselectable (else cannot judge, never a false green). Death now pulls her again (the evade ended the fight) |
| F7 | The boss walk counted as reached within 30 yd in 3D (the hall 10, the brazier and Blackwood 8, the door 6): Theolen's and Alexei's rooms, Polkelt's and Illucia's stand on the same x, y 14 and 10 yd apart (SV defect 8) | all but so-ras | fixed: 5 yd in 3D (`BOSS_TOL`); the Viewing Room door spot 4 yd, so One stays east of the door's plane |
| F8 | The guesses: the Viewing Room key 13873 is the data's (`Lock.dbc` 1199 type 1 index 13873; item_template "Viewing Room Key"), so VD1 is judged (a shut door is red, not n/a); the door's outer side is east (the door at 174.38 77.94, Vectus and the Gambit spot west); the guards 30000-30005 are all named "Risen Guard"; the brazier item is F5. Left a guess: the outside spot 1282 -2600 95 is 51 yd south of trigger 2567's centre (1282.05 -2548.73 85.40) and 9.6 yd above it | so-vectus, so-gandling-rooms, so-kirtonos; X1 in all 14 | fixed; the outside spot guarded (X1 reads the walk-in, the landing hop is the FALLBACK, the rest of the card goes on) |
| F9 | Fixed waits that a lagging client outruns (SV defect 9): JA2 measured r1 - j1 from a mark the hold sets late; the brazier read its gate 3.5 s after the use; the door 3 s after the click | so-jandice, so-kirtonos, so-vectus | fixed: JA2 anchored on the wire's first illusion (back 2.5..5 s after it); the Kirtonos and door reads hold for `seen 10506` and `GO State: 0` |
| F10 | `per_unit` vs `per_caster` (SV defect 10): VE6 counts attackers with `per_caster`; every other count is of units (`seen`, `gone`, `hp-`) | all | no change needed |
| F11 | Two (SV defects 6, 7): no card has a Two | all | n/a |
| F12 | SO2 item 5 (his death sets slot 7 DONE on C++): so-kirtonos ends at his death and KI6 reads the gate only | so-kirtonos | no clause affected |

Expected reds now: on rows JA5 (D9) and CO5 (D12); on C++ possibly GA2 (the spawn yell from the constructor, a guess). JA7 is
expected green on both (SO2 item 3; rows 1050314). Guarded guesses left for the lab: the outside spot (X1), Jandice's selection while
hidden (JA7 premise), Gandling's evade after the port (section 4), Malicia's Flash Heal at 60 % (MA4), GA2's yell.

### 9.1 Round 1 (C++, i1-20261107-063853 and i2-20261107-063853, build 677e44c2, cards 94fc337ad)

The first lab round, read offline (Opus, 2026-11-07) from each run's trt.log, wire.log, lua.log, chat log and timeline. Every card's
Setup control failed on X1, so every verdict was "cannot judge"; the clauses below are each check's own result. Class: card (fixed
here), module (an SO2 item, the card kept), tool (trt, for the reviewer), recorded (only a new run changes it).

Shared causes:

| # | Cause, with its evidence | Cards | Class | Fix |
|---|---|---|---|---|
| R1 | X1: the outside spot 1282 -2600 95 (a23's guess) is not in front of the trigger: `walk 51.2 yd -> walked 15.1 yd, blocked at X 1282.2 Y -2584.9`, then the landing hop; `x1=hop`, the Setup control red | all 14 | card | One stands at 2568's exit landing 1273.91 -2553.09 91.84 (9 yd from 2567's centre); `.go xyz` with `%g` (1.3) |
| R2 | F1's read-back: `.die` is a real death on C++ (the damage passes the AI's DamageTaken; so-illucia `hp- 10481 0/1628` 06:41:35 in the first pass, no corpse rose), so the second pass's window held no `hp- 10481 0/` and the premise failed | 8 cards with a corpse in the clear | card | the 10481 read-back spans `tc0..tce` (distinct units); both passes kept (a faked death is still killed again) |
| R3 | trtA was stamped after the reach and swing, also when the aggro came at `.gm off` (so-jandice: `attack start` 06:45:11.2, `stamp trtA` 06:45:14.3): every hold ran 3 s late, Jandice's Pull swallowed her first hide | every engage | card | `PLAYER_REGEN_DISABLED` sets trtCS, armed at the pull mark; trtA = trtCS (else now), the lag logged |
| R4 | One's maximum health reset by a stat update: Gandling's Curse 18702 hit at 06:42:37.021 `hp- player 2199/2199 (-496744)`, then 591 a second, dead 06:42:41.8 (a+9); no later spell came (GA6 0x, GA10 vacuous); so-gandling-rooms died 06:47:26 / 06:47:31 | so-gandling, so-gandling-rooms | card | `trtkeep`: a hold tick that reads UnitHealthMax under 100000 selects One, says `.modify hp 500000`, waits for the reply and picks the unit back; in the holds, the push gate, the guard tick and the Death step; premise "One lives through the step" |
| R5 | Disease aura 12038 is passive, hidden and not logged (attributes 464): no `start 12038` line ever comes; its proc 18270 shows (`spell 18270 by 10901 hit on player` 06:49:31, `by 10480` 06:44:54) | so-polkelt (PO1), so-corpses (CO1, CO3) | card | read `spell 18270 by <entry> hit` |

Per card:

| Card | Red or not judged in round 1 (beyond R1-R5) | Class | Fix | Rejudge (fixed card on the recording; X1 aside) |
|---|---|---|---|---|
| so-alexei | none | | | 21 green |
| so-theolen | none | | | 24 green |
| so-ravenian | none | | | 25 green |
| so-polkelt | PO1 (R5) | card | R5 | 22 green |
| so-illucia | Pull: `swing refused: facing` 06:45:16.584, 50 ms after Fear 6215 ended (`aura- 6215` 06:45:16.534, broken by Shadow Shock 20603; the Fear hit 06:45:14.902): the judge's MECHANICS list lacks 6215, so the fear grace missed | tool | the reviewer: add 6215 (and 26070, 18099) to `judge.rs` MECHANICS | 24 green, the swing red |
| so-malicia | MA4: the first series has one Flash Heal (06:51:53.4, a+22); the a+27 heal was swallowed by Healing Touch 9889 (cast a+25, 3.5 s) and the a+32 one by Corruption 11672 (06:52:03.5, 1.5 s): `DoCastSpellIfCan` fails while casting and the counter still counts. The second series is whole (a+62, 67, 72) | module | SO2 item: the Flash Heal series must not count a swallowed cast; the card kept | 26 green, MA4 red |
| so-ras | RF5: Freeze 18763 at a+42 casts 3.5 s (start 06:49:56.354, hit 06:49:59.914); the Fear due at a+45 is swallowed (`DoCastSpellIfCan` IS_CASTING, Fear_Timer reset anyway, `ras:56-62`), the first Fear at 75 s. RF8: the aura held through the evade, no `aura+`; the recast's hit came at e+0.1. Pull: `swing refused: range` 06:49:29.054, 2.6 s after Chill Nova 18099 rooted One (06:49:26.424) while Ras ran (06:49:27) | RF5 module, RF8 card, swing tool | RF5 SO2 item, card kept; RF8 reads `spell 18100 by 10508 hit on 10508` once; the swing: 18099 into MECHANICS | 25 green, RF5 and the swing red |
| so-gandling | R4; GA1: `.gps` read him at 181.73 -6.58 (06:42:25) after his first walk, while the wire saw him spawn at 180.7 -9.4 (06:42:12) | card | R4; GA1 reads the wire's first sight within 0.3 yd of 180.73 -9.44 | 30 green; the alive premise red (Pull cannot judge, GA6 with it) |
| so-gandling-rooms | R4; GA7 0x (One dead before the portal); exit 3 | card | R4: a keep-alive hold to a+14 before each portal wait | 35 green; Pull cannot judge (the run ended there) |
| so-kirtonos | `GetItemCount` is a nil global in benilla (lua [err]): both blood premises failed though the use worked (`spell 3366 by player hit on 175564` 06:44:33.8, `go~ 175564 state 1 -> 0`); the second click `-> NoAction` (05:44:46Z) and exit 3: the used brazier stays in state 0 while he lives | card | `trtcount` (bag scan) records the count; the premise is the 3366 hit; Second reads the brazier's state 0 (no use for a player) and forbids a second Kirtonos and a reset (KI4) | 23 green; Second cannot judge (the run ended there) |
| so-jandice | R3: her first hide (06:45:26.233, ten illusions) fell in Pull, so JA3 0x and JA2 caught the second hide; the evade premise then failed. JA8: Drop Journal 26096 is triggered and not logged (attributes 8388864); its object `go+ 180794` came at d+0.9 | card | R3, Pull held to a+13; JA8 reads `go+ 180794` after d | 37 green; JA2, JA3 and the evade premise red as recorded (R3 needs a run) |
| so-blackwood | the hop to his live spot and `.gm off` there drew him at once (`attack start` 06:49:05.3, 4.5 s before `rp`): the wait after `rp` timed out, exit 3. The C++ was right: Multi-Shot `start 20735 by 14695` 06:49:08.1 with One 11.1 yd off, Shield Bash 11972 06:49:13.2 (a+7.9) | card | step back 15 yd still GM on, mark `rp` and arm trtCS, then `.gm off`, a walk-in grace (8 s), the GM-hit fallback, the wait | 26 green; Fight cannot judge (its marks are the old run's: BW2 0x after `rp`); hand-read above |
| so-vectus | the walk to the Gambit spot `blocked at X 173.9 Y 78.5` after 4.7 yd (the door's frame; the door was open, `go~ 175167 state 1 -> 0` 06:45:09), then `cast failed 17045 reason 0x5e` (no spell focus): no object, no transform, `vmax=26862`, no 48949, VE5 red; One stayed stuck through Pull (`walk in stopped after 0.0 yd`), so no Blast Wave (VE10); Q1 `q1=nil` (the quest's event half is 17045's effect 16). The Again walk from 173.4 77.2 went through (47.2 yd) and the Gambit worked (06:48:16.6, `go+ 177304` at 127.0 87.4) | card | the walk goes through the doorway along y 77.2 (176.5, then 168), then to the spot with a FALLBACK hop; premises: `start 17045 by player` in Gambit, `spell 17045 by player hit` in Evade, Respawn and Death | 37 green; Gambit, Evade, Respawn, Death cannot judge (the premises, as meant); VE10 red as recorded |
| so-corpses | Polkelt (4.9 yd) and the Reanimated Corpse (6.7 yd) joined the Unstable Corpse's pull (`attack start by 10901`, `by 10480`, `by 10481` all 06:44:52.215); the Reanimated step's wait after `rp` never saw a new line, exit 3. CO2: Explosion 17689 is instant, no `start` (`spell 17689 by 10480 hit on player` 06:45:00.316, d+0.9) | card | Polkelt (48946) joins the clear; the Reanimated wait reads from the Unstable's `p` (`engage_here(since=)`), its premise is a Lua read (selected and in combat); CO2 reads the hit; R5 | 25 green; Reanimated cannot judge (the run ended there); the Polkelt read-back red (the recorded clear had no Polkelt) |

New SO2 items: Ras's Fear swallowed by his own Freeze at 45 s (RF5); Malicia's first Flash Heal series swallowed by her own casts
(MA4). Tool item (the reviewer): Fear 6215, Fear 26070 and Chill Nova 18099 into the judge's MECHANICS (the swing grace). Guesses left for
round 2: the Gambit hop's z 105.5; a walk-in aggro of Blackwood at 15 yd (else the GM hit).

Rejudge: the 14 recorded runs copied to `tortoise-runs/so1-r1-rejudge-20261107`, the fixed card in each copy with the run's slot name
(`Onei`..`Onep`) as trt's renamer puts it, judged by trt's ignored `rejudge_a_recorded_run_into_a_new_verdict_md` (trt cc196540;
the old card reproduces the lab’s so-alexei verdict, every step and clause); `verdict-rejudge.md` beside each. Round 2 is needed for all 14: X1
is every Setup's control and only a run can show the new spot.

### 9.2 Rows trash clear (w1, 2026-11-07, cards 96611b642 and 3c16904cd)

Read offline from w1-20261107-111300/so-kirtonos (`.trace clear r=4`) and w1-20261107-113233/so-illucia (r=12), against i1 / i3
so-illucia of 2026-11-07 and the core's `ServerTraceTest.cpp` (`DoClear`: `DespawnOrUnsummon(0, 7200)` of every free living hostile
within r in 3D, credit=none, reported as "N creatures cleared").

| # | Cause, with its evidence | Fix |
|---|---|---|
| S1 | The first pass's `.trace clear r=12` at each corpse despawned the Unstable Corpses (10480) around it before their own `.die`: the trace's `died 10480` x2 at the first clear (13150 ms), x5 at the second (23686 ms); their `.die` then hit a despawned unit (no reply, no line; `trash 48458` picked 0x...bd4a, despawned at 13150 ms). A despawn is no death: `hp- 10480 0/` 1 of 20 (the one a `.die` reached, its burst 11:35:27). The 19 others' `gone 10480` came 2 s after the Pull's `.gm off`. On i3 (rows, no clear in the first pass) `.die` killed all 20 | the `.trace clear` moved to the second pass, where every listed spawn has had its `.die` (`Gate` passes the dead) |
| S2 | `faker down` 0x is not a missing line: the second pass printed `faker up` for all 6 (illucia) and all 4 (kirtonos). The trace had despawned every one (`died 10481` 0x...bf2c, 0x...bd34 at 13150 ms; kirtonos 4 of 4 with r=4), but a GM client keeps a despawned unit drawn (`Creature::IsVisibleInGridForPlayer` returns true for a GM; no `gone`), so the gate read a stale living unit. Their `gone 10481` came 2.0-2.1 s after `.gm off` (illucia x6 11:37:48.4, kirtonos x4 11:17:17.7). So r=4 had worked; "0 cleared" was the stale view | after the second pass's clear, `.gm off` (only while the corpse still reads alive), a hold up to 5 s for the destroy, the `faker` read, `.gm on` (only if it was said) |

C++ is unchanged in what it judges: `.die` kills the corpse in the first pass, so every gated `say` of the second pass reads a dead or
absent corpse and is not said; the premises' windows and counts are the same (the faker quote is reworded).

## Mechanic count

111 rows: M 100, E 3 (GA3, RG6, VE1), U 8 (GA14, GA15, KI3, KI8, VD2, VD3, CO6, CO7) (W1-W3, GA1-GA15, RG1-RG6, KI1-KI8, TH1-TH4, MA1-MA6,
IL1-IL5, AL1-AL3, PO1-PO5, RA1-RA5, RF1-RF8, JA1-JA10, BW1-BW4, VE1-VE11, VD1-VD3, CO1-CO7, T1-T6, Q1, X1). 90 M read by a card
(one recorded, not asserted: JA6; RG6 is E and recorded), 10 M with no card (W1, GA9, JA10, VE7, VE8, T1-T5). D:
19 (D1-D19; rows defects D1, D5, D8, D9, D12; module wrong D2, D4, D10, D13; open D16; accepted D6, D15; none D3, D7, D11, D14, D17,
D18, D19). SO2: 13 items. Rows: `rows` exists on fork/1181dev. Cards: 14 (so-gandling, so-gandling-rooms, so-kirtonos, so-theolen,
so-malicia, so-illucia, so-alexei, so-polkelt, so-ravenian, so-ras, so-jandice, so-blackwood, so-vectus, so-corpses), none built.
Expected reds: JA5 and CO5 on rows; possibly GA2 on C++ (section 9). Old cards a23v, a23, ar16 rewritten; a23vc, a23-d6, a23-i3 removed; all six retired
by `so_cards.py`.
