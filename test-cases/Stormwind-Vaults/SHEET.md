# Stormwind Vaults (map 35): the audit sheet

Opus 5.5, 2026-11-03 (board SV1, EPIC10). Same structure as `test-cases/Scarlet-Monastery/SHEET.md` and `test-cases/Feralas/SHEET.md`.
the owner’s rule of 2026-11-01: a dungeon is covered by its module, every boss, event, scripted NPC and object; measure the C++
first, then make the rows identical. Row ids (AR11, RT6, DA7 ...) are cited in the quotes of the cards to be generated; D-numbers are
the parity differences of section 1.16. It covers the whole module `modules/mod-stormwind-vaults` (nine registered names): Arc'tiras
behind the Vault Door with his Frigid Guardians, the obstructions and the armory; the Vault Door itself and the instance's boss
flags; the rat trap with its portcullises and the Hungry Vault Rats; the Maddened Vault Guards' lines; the bosses Black Bride,
Aszosh Grimflame, Tham'Grarr, Damian the Ripper and Volkan Cruelblade; and Nazorna, who has a script and no spawn; with them the base
data those lean on (the trash of the map, the quest "Ending Arc'Tiras", the doors and the way in).

**Count:** 94 mechanic rows: M 87, E 4, U 3 (78 M read by a card, two of them recorded and not asserted). **Cards: 10** (reviewed: section 9)
(sv-arctiras, sv-black-bride, sv-aszosh, sv-thamgrarr, sv-damian, sv-volkan, sv-nazorna, sv-rat-trap, sv-vault-door, sv-guards), none
built. **Rows:** the whole module **exists** as rows on fork/1181dev (`sql/d6/stormwind_vaults_as_rows.sql`, 483 lines, and its
restore), for all nine names; they need the b284 core (G3-G11, `instance_data_slot`, `gameobject_spawn_state`). **D: 15** (rows
defects 3, all low and open in the rows spec; module wrong 4; open 2; accepted 2; none 4). **Module defects (SV2): 15 items** (item 14 from lab round 1, item 15 from lab round 2, section 9.4).

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (literal, for the lab) and lab questions (for the lab). Sources:

- **C++** = `modules/mod-stormwind-vaults/` on fork/1181dev 1b94a55c2 (this worktree, tc/sv1-sheet off fork tc/cards-new-way
  ded8ffdd8, carries the same tree), 2312 lines of C++: `ldr` = `src/mod_stormwind_vaults_loader.cpp` (37 lines: conf
  `mod-stormwind-vaults.Enable`, default true (`ldr:23`); startup line "[mod-stormwind-vaults] Stormwind Vaults's scripts registered
  from the module" (`ldr:36`) or "[mod-stormwind-vaults] disabled by mod-stormwind-vaults.Enable -- no script registered"
  (`ldr:25`)); `inst` = `src/instance_stormwind_vaults.cpp` (227 lines: the enum `inst:14-30`, the guards' lines `inst:33-37`, the
  boss flags `inst:46-49`, Initialize `inst:52-58`, the door's guid `inst:60-68`, `OnCreatureEnterCombat` `inst:70-92`,
  `OnCreatureEvade` `inst:94-104`, `OnCreatureDeath` `inst:106-127`, the rat trap's GameObjectAI `inst:132-208`, registration
  `inst:212-225`); `arc` = `src/boss_arctiras.cpp` (178, a GenericSpellMob); `asz` = `src/boss_aszosh_grimflame.cpp` (362, struct
  `boss_aszosh_grimbladeAI`, sic); `bb` = `src/boss_black_bride.cpp` (185); `dam` = `src/boss_damian_the_ripper.cpp` (420); `naz` =
  `src/boss_nazorna.cpp` (321); `tg` = `src/boss_thamgrarr.cpp` (314); `vk` = `src/boss_volkan_cruelblade.cpp` (268); the README (43
  lines) and `conf/mod-stormwind-vaults.conf.dist`. Nine names: `instance_stormwind_vault`, `stormwind_vault_rat_trap`,
  `boss_arctiras`, `boss_black_bride`, `boss_aszosh_grimflame`, `boss_thamgrarr`, `boss_damian_the_ripper`,
  `boss_volkan_cruelblade`, `boss_nazorna`.
- **rows** = fork/1181dev 1b94a55c2, `rows` = `sql/d6/stormwind_vaults_as_rows.sql` (483 lines, written by trt
  `scripts/tier2/stormwind_vaults.py`; header `rows:1-17`; `ai_name` EventAI on the seven bosses with mana 50000 for 80852 /
  80853 `rows:19-25`; conditions `rows:27-65`; `broadcast_text` `rows:67-120`; `creature_ai_events` `rows:129-209`;
  `creature_ai_scripts` `rows:211-371`; `generic_scripts` `rows:373-454` (the whisper 377, the guardians' fight 378, Aszosh 379-382,
  Damian's Backstab 390-394, Volkan's Blink 395-400, the rat trap 401-454); the speakers Tham 93109 and Grarr 93110 `rows:456-466`; the
  trap's `gameobject_spawn_state` `rows:467-473`; `instance_data_slot` map 35 slots 0 / 1 `rows:475-482`), `rst` =
  `sql/d6/stormwind_vaults_restore.sql` (54 lines, lab worlds only). `spec` = trt `Claude outputs/b284-stormwind-vaults-rows-spec.md`
  (section 12, lines 315-345: the rows fix closed Backstab 39, the solo whisper gate 35040, the whisper's reach, the guardians' random
  point; D1-D9 open with their defaults; Volkan's phase-two Blink and Tham'Grarr's death lines not ported, dead in the C++; any one of
  the five deaths opening the door kept as parity on purpose).
- **Core** (fork/1181dev): `CreatureAISelector.cpp` (a script found by name first, then `ai_name`), `ScriptedAI.cpp:231-256`
  (`GetRandomPlayerInRange`: the exclude list is applied only when it is not null), `GridNotifiers.h:1310` (`NearestAlivePlayerCheck`
  skips a GM, used by `FindNearestPlayer`) and `:1318-1329` (`AnyPlayerInObjectRangeCheck`: alive, 3D, no GM skip),
  `Creature.cpp:3517-3545` (`OnEnterCombat` sets the combat state, `:3533`, before the zone script's `OnCreatureEnterCombat`,
  `:3537`).
- **Same on both sides** (`sql/base` on fork/1181dev, parsed offline): `map_template` 35 "Stormwind Vault" (script
  `instance_stormwind_vault`, 5 players); `areatrigger_teleport` 107 / 5002 / 5003 to -0.91 40.57 -24.23 (level 58); area 5087;
  `creature_template` of the eight script entries (`ai_name` '' and their `script_name`), of the adds 93106, 60612, 10482 and of the
  nine trash entries; `creature` (137 trash spawns and six boss spawns on map 35; none of 80830 or 93106); `gameobject` (5001499,
  5000697, 5000698, 5000746, 5001265, 5001289, 4006746); quests 40427 / 41139. The dated updates touch none of it (the nine hits
  re-insert the trap and portcullis templates with the base values, add area 5087, its graveyard links and lore texts).
- **Old cards** = `Stormwind-Vaults/Arctiras/a16` (132 lines), `Arctiras/a16i3` (102), `_events/ar17` (101), `_dungeon/b88` (54)
  (read; section 2); `docs/b88-in-map-go-falls.md` (trt).

World convention: ONE card per boss or event, the same file run on a C++ world (i1 / i2 / w2: mod-stormwind-vaults
loaded) and on a rows world (i3 / w1: the module not loaded, `rows` applied, the b284 core). The world picks the mode; the card
neither cleans nor switches it: no `module load/unload`, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` / `i3` twin, no
`.event`. The C++ is the reference unless proven wrong (A16); a red rows run beside a green C++ run is a rows defect (section 8.2).
Where the C++ is proven wrong the card is written to the meant behaviour and the expected reds are listed (section 5). A premise
failure is "nelze posoudit", not red. Every card lists both of its runs (green once on a C++ world and once on a rows world).

**World proof.** One read in every Setup, W2: `.npc aiinfo` at the card's module unit, its `AIName: ` reply waited for. A C++ world
shows the module's class (`boss_ArctirasAI`, `boss_black_brideAI`, `boss_aszosh_grimbladeAI`, `boss_thamgrarrAI`,
`boss_damian_the_ripperAI`, `boss_volkan_cruelbladeAI`, `boss_nazornaAI`), a rows world `CreatureEventAI`. The two event cards and
sv-guards read W2 at a boss (sv-rat-trap and sv-vault-door at Damian, sv-guards at Volkan): the trap and the guards cannot show the
world themselves. W3 (the AI name) is recorded in the same reply.

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes or an event / a long wait / a chance, **U**
unobservable (the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or
"none" and why. Marks: `a` the pull (One's first swing), `h1`, `h2` ... the health pushes, `e` an evade, `p2` a second pull, `d` a
death, `v1` / `v2` / `v3` the vanishes, `t` One onto the trap, `g` the GM step, `k` the last rat's kill; others named in 5.1.

## 1. Inventory

### 1.1 Units (map 35, `sql/base`)

| Entry | Name | Spawn (guid, x y z) | Level, rank, faction | Script, AI | Health | Notes |
|---|---|---|---|---|---|---|
| 93107 | Arc'tiras | 2568954, -100.1 150.5 -40.4 | 62, 1, 370 | `boss_arctiras` | 45851 | unit_flags 4; behind the Vault Door |
| 80850 | Black Bride | 2568627, 73.0 116.2 -40.1 | 62, 1, 21 | `boss_black_bride` | 39116 | |
| 80851 | Volkan Cruelblade | 2568628, -12.6 52.2 -39.1 | 62, 1, 90 | `boss_volkan_cruelblade` | 35247 | 22 yd from the way in |
| 80852 | Tham'Grarr | 2568817, -131.3 71.3 -31.6 | 62, 1, 1374 | `boss_thamgrarr` | | mana 0 in the template (50000 by Reset / `rows:22`) |
| 80853 | Aszosh Grimflame | 2568630, -1.4 191.1 -27.6 | 62, 1 | `boss_aszosh_grimflame` | 40119 | mana 50000 by Reset / `rows:23` |
| 80854 | Damian the Ripper | 2569245, -12.7 150.2 -40.4 | 62, 1, 233 | `boss_damian_the_ripper` | 41064 | unit_flags 32832; 35.6 yd from the trap |
| 80830 | Nazorna | none on map 35 | 63, 90 | `boss_nazorna` | 61030 | NZ1 |
| 93106 | Hungry Vault Rat | none (the trap's summon) | 60, 16 | AggressorAI | 1682 | |
| 60612 | Frigid Guardian | none (Arc'tiras' summon) | 61, 16 | EventAI with no events, spell list 180016 | | |
| 10482 | Risen Lackey | none (Aszosh's 17618) | 233 | | | flags_extra 536870912 |
| 93109 / 93110 | Tham / Grarr | none (rows speakers, `rows:456-466`) | 62, 1374 | | | rows worlds only |

All seven bosses respawn in 604800 s. The trash (137 spawns, every one EventAI with no base events, except 60604 and 93105 with
`ai_name` ''; spell lists 180006-180017, 201085, 201088; no pools, linking, groups or two-id spawns; paths on 2568930, 2568897,
2568957, 2569040, 2568789; wander 5 yd on 2568781, 2568783, 2568803): Runic Construct 60596 (10), Maddened Vault Guard 60597 (21),
Black Blood of the Demented 60598 (9), Soulless Husk 60599 (15), Grellkin Sorcerer 60601 (17), Grellkin Scorcher 60602 (19),
Manacrazed Grell 60603 (15), Wicked Skitterer 60604 (13), Shadow Creeper 93105 (12). Only 60597 has a module line (GD).

### 1.2 Objects, quests

| Guid | Entry, name | Where | Base state | Script |
|---|---|---|---|---|
| 5001499 | 4000509 Vault Door (type 0, flags 54, respawn 300) | -63.14 149.8 -39.13 | 1, shut | `inst:60-68` stores it; VD |
| 5000697 / 5000698 | 3000275 / 3000276 portcullises (flags 36) | -6.77 116.11 / 4.11 116.11 -40.05 | 0, open | the trap shuts them (RT5) |
| 5000746 | 3000273 rat trap (type 5) | -1.697 116.335 -40.05 | | `stormwind_vault_rat_trap`; rows `rows:467-473` |
| 5001265 | 2004982 obstruction (respawn 900) | -46.14 155.5 -40.77 | | despawned by Arc'tiras' death (AR15) |
| 5001289 | 2010591 obstruction decoration (respawn 300) | -46.37 144.13 | | the same |
| none | 2010867 Vault Armory Equipment (type 3) | summoned at -46.262 179.477 -40.0506 | | AR16 |
| 4006746 | exit portal | -1.34 32.83 | | not scripted |

The other ice blocks (5000754, 5000532) and the books 5008781 / 5008782 are untouched by the module. Quests: 40427 "Ending Arc'Tiras"
(Alliance, races 589, giver 80450) and 41139 (Horde, races 434, giver 80451), both a kill of 93107 (Q1).

### 1.3 The way in

The area triggers 107 / 5002 / 5003 put a player at -0.91 40.57 -24.23 on map 35 (X1). Each card's Setup leaves the map
(`.go xyz -8679.1 639.3 95.8 0`, Stormwind), unbinds One (`.instance unbind 35`), and enters a fresh instance at the trigger's own
target (`.go xyz -0.91 40.57 -24.23 35`, FALLBACK for the walk into the trigger; on a floor, unlike b88's in-map points). In the map
every move is a played walk or, for the setup only, a `.go creature <guid>` hop with GM on (the hop takes the live spot). No `.go`
past a shut door: Arc'tiras' room is entered by a walk through the open Vault Door (X2); the trap room by a walk.

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the startup line names the module's state | `ldr:25` / `ldr:36` | no line (the module is not loaded) | none: a log read for the lab (6.7) | M | = by design | none |
| W2 | the module at the card's unit | `.npc aiinfo`: `(...boss_damian_the_ripperAI) ScriptName: boss_damian_the_ripper` and the like (1.1) | `(...CreatureEventAI)` (`rows:19-25`) | pick the unit by name, `.npc aiinfo`, `wait_for` the reply 20 s; either class is the premise, the class names the world | M | differs by design | all ten |
| W3 | the AI name the same reply records | `AIName:  - ` on a restored world, `EventAI` where `rows` was applied beside the module | `AIName: EventAI` | the same reply, recorded; 6.2 tells which worlds carry `rows` | M | = / by world | all ten |

### 1.5 Arc'tiras (93107), "AR"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AR1 | rooted: never moves | `arc:52-58` (unit state ROOT) | 9310701 / 9310702, Passive Root 17507 (`rows:132-133`, `rows:211-218`) | `.gps` at him at a+3 and at h2+3, moved < 1 yd | M | D15 | sv-arctiras |
| AR2 | never turns: his orientation stays the spawn's (a16 read 4.71) | `arc:52-58` (CANT_ROTATE) | the same rules (flag 536870912) | the same `.gps` reads, `Orientation` within 0.1 of the first | M | = | sv-arctiras |
| AR3 | no melee | `arc:40` (`bCanFightInMelee=false`) | 9310703 (`rows:134`, `rows:219-220`) | forbid `melee by 93107` over a..d | M | = | sv-arctiras |
| AR4 | at the pull, if the puller is grouped, a whisper to every member: "They brought me here in greed, and now they have me locked in absolute terror. This prison will be your frozen tomb." | `arc:140-155` | `rows:221` (35040), generic 9310730 `rows:377` | One's whisper from Arc'tiras a..a+2 `mn 1 mx 1` (One and Two grouped) | M | D3 | sv-arctiras |
| AR5 | at his pull the Vault Door shuts | `inst:85-89` (READY) | `rows:222` (43001) | door 5001499 `GO State` 0 before a, 1 at a+2 | M | = | sv-arctiras |
| AR6 | Frostbolt 17503 at his victim every 3.5 s, triggered, through walls | `arc:42-45` | 9310704 `rows:135`, `rows:223` | `start 17503 by 93107` a..a+12 `mn 3` | M | = | sv-arctiras |
| AR7 | Cause Insanity 12888 every 16 s at a random target not on top of his threat list | `arc:47-48` | 9310705 `rows:136`, `rows:224` | Two on his threat list from a+1; `start 12888 by 93107` 15-18 s after his aggro (`target 93107 -> player`: the timer runs from it, not from the first hit) `mn 1`, its aura on Two recorded | M | = | sv-arctiras |
| AR8 | at 60 % the emote "Arc'tiras vocalizes a chilling chime." | `arc:72-82` (`<= 60.0`) | 9310706 (HP 59) `rows:137`, `rows:225` | `.damage` to 55 % at h1; the emote h1..h1+2 `mn 1 mx 1` | M | D10 | sv-arctiras |
| AR9 | with it two Frigid Guardians 60612 within 5 yd, in combat at once, gone 2 s out of combat | `arc:84-93` | `rows:226-227` (NEAR_SOURCE 5 yd), generic 9310731 `rows:378` | `seen 60612` per_unit `mn 2 mx 2` h1..h1+3; a swing `melee by 60612`, a Frost Shock 12548 of theirs or an `attack start by 60612` h1..h1+4 `mn 1` (summoned into combat, they send no `attack start` the client sees) | M | D4 | sv-arctiras |
| AR10 | at 35 % the emote "Arc'tiras is destabilizing!" | `arc:94-104` | 9310707 (HP 34) `rows:138`, `rows:228-229` | `.damage` to 30 % at h2; the emote h2..h2+2 `mn 1 mx 1` | M | D10 | sv-arctiras |
| AR11 | from then on Frost Nova 30094 every 6.5 s, none before | `arc:106-110` (AddSpell, self, triggered) | 9310708, phase 1 `rows:139`, `rows:230` | forbid `start 30094 by 93107` a..h2; `start 30094 by 93107` h2..h2+14 `mn 2 mx 3` | M | = | sv-arctiras |
| AR12 | after an evade, no Frost Nova before 35 % again | at 1b94a55c2 the AddSpell was never removed (`arc:52-58`, `arc:106-110`); since e2406b3f2 (SV2 item 4) the reset takes it off | 9310709 sets phase 0 (`rows:140`, `rows:231`) | second pull at p2 (full health): forbid `start 30094 by 93107` p2..p2+14 | M | D8 | sv-arctiras (green on both) |
| AR13 | at an evade the Vault Door opens if the boss flags are set | `inst:94-104` | 9310709, `rows:232` (10035004: 43001 and slot 0 = 1) | One and Two leave the fight at e; door 0 at e+3 | M | = | sv-arctiras |
| AR14 | at his death the emote "You hear something shatter behind you!" | `arc:121` | 9310710 `rows:141`, `rows:233` | the emote d..d+2 `mn 1 mx 1` | M | = | sv-arctiras |
| AR15 | at his death the obstructions 5001265 and 5001289 despawn | `arc:123-133` | `rows:234-235` | both `go-` within 6 s of the death's `hp- 93107 0/` (since SV2 item 16, 0c698110c, JustDied pushes the visibility update at once; before it a still client saw the `go-` only when One moved, rounds 2 / 3 d+12.8 / d+14.8 s); premise: One's GM mode off at the kill (a GM client keeps a despawned object, `GameObject.cpp:1279`); a shot from the door as fallback | M | = | sv-arctiras |
| AR16 | at his death the Vault Armory Equipment 2010867 appears at -46.262 179.477 -40.0506 for 86400 s | `arc:136` | `rows:236` | the `go+ 2010867` near that point from d to the shot | M | = | sv-arctiras |
| AR17 | his death opens the Vault Door | `inst:106-127` (case 93107) | `rows:237-238` (slot 0 = 1, door, 43001) | door 0 at d+3 (shut since p2) | M | = | sv-arctiras |
| AR18 | the obstructions stay gone after his death | 7 days (respawn 604800) since 8e6812843 (SV2 item 11); at 1b94a55c2 the base respawn of 5001265 / 5001289 (900 / 300 s) | the base respawn until sv-rows carries 604800 | none: recorded only (9 F10): an absence past 900 s is a 15-minute wait | E | = after sv-rows | none |

### 1.6 The Vault Door and the instance, "VD"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| VD1 | a fresh instance has the Vault Door shut | base `gameobject` 5001499 state 1; `inst:60-68` | the same base | door `GO State` 1 at the Setup's end | M | = | sv-vault-door |
| VD2 | Volkan's death does not count for the door | `inst:106-127` has no case 80851 | 8085109 has no door line (`rows:208`, `rows:370`) | `.die` Volkan at d1; door 1 at d1+3 | M | = | sv-vault-door |
| VD3 | the door opens when Black Bride, Tham'Grarr, Aszosh and Damian are all dead (Arc'tiras' own death opens his exit), not at the first of them | since 3f3f4185d (SV2 item 1) one flag per entry, the door opens at the fourth (`inst:169-198` at 21ec9f264); at 1b94a55c2 `inst:116-119` set every flag on any death | still the first death opens it (`rows:238`, `rows:243`, `rows:255`, `rows:293`, `rows:350`) until sv-rows | `.die` Damian at d3: door still 1 at d3+3; `.die` Black Bride and Aszosh: door still 1 at d5+3 | M | rows wrong until sv-rows | sv-vault-door (red on rows until sv-rows) |
| VD4 | all four dead: the door open | `inst:106-127` | the death rows | `.die` Black Bride, Aszosh, Tham'Grarr; door 0 at d6+3 | M | = | sv-vault-door |
| VD5 | a boss's pull puts the whole map in combat | deleted in 91fab7c39 (SV2 item 2; it was dead: `inst:72-73` asked `!IsInCombat()` after the core had set it, `Creature.cpp:3533-3537`) | no row | none: nothing happens on either world; SV2 item 2 | M | = | none |
| VD6 | the door and the boss flags after an instance reload | Save / Load since c14b4e89e (SV2 item 10, `inst:74-121`): the flags come back and a reload opens the door again | the slots are flag 4 = TRANSIENT (`rows:480-481`): they read 0 after a load, so the rows lose them until sv-rows | none: no reload under the lab lease | U | rows wrong until sv-rows | none |

### 1.7 The rat trap (3000273, guid 5000746), "RT"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RT1 | off map 35 the trap yells "Object spawned on wrong map!" | `inst:147-151` | no row: the spawn state is keyed by the guid on map 35 (`rows:467-473`) | forbid the line over the whole card | M | = by construction | sv-rat-trap |
| RT2 | a GM on the trap springs nothing | `FindNearestPlayer` skips a GM (`src/game/Maps/GridNotifiers.h:1355-1365`, NearestAlivePlayerCheck) | condition type 56, player within 5 (35008): whether it skips a GM is open | One `.gm on` on the trap at g for 8 s; forbid portcullis 1 and `seen 93106` g..g+8 | M | D11 | sv-rat-trap |
| RT3 | a player within 5 yd is pulled onto the trap's centre | `inst:155-160` (`NearTeleportTo`, polled every 300 ms) | 9310610 `rows:406` (35013) | One walks onto it at t (GM off); `teleport: snapped to [-1.69` in trt.log t..t+2 and `.gps` X within 0.3 of -1.69 | M | = | sv-rat-trap |
| RT4 | the music 8740 for him | `inst:157` (`PlayDirectMusic`) | `rows:405` | none: no reader logs the music | U | = | none |
| RT5 | both portcullises within 20 yd shut | `inst:161-168` | `rows:407-408` | 5000697 and 5000698 `GO State` 1 at t+2 | M | = | sv-rat-trap |
| RT6 | after 1 s, 15 Hungry Vault Rats 93106 at 1-4 yd, attacking him, gone 350 s after | `inst:174-187` | 9310620, `rows:412-428`, the summons `rows:434-454` | `seen 93106` per_unit `mn 15 mx 15` t..t+4; `attack start by 93106` t..t+4 `mn 1` | M | = | sv-rat-trap |
| RT7 | once no rat is within 5 yd (or no player), the portcullises open | `inst:188-202` | 9310630 `rows:429-430` (35011) | the rats killed by a `.die` loop (FALLBACK) ending at k; both `GO State` 0 k..k+3 | M | = | sv-rat-trap |
| RT8 | the trap re-arms only after 60 min | `inst:197` | `rows:431-432` (3600000) | One walks off and back onto it at t2; forbid the pull, portcullis 1 and a new `seen 93106` t2..t2+6 | M | = | sv-rat-trap |
| RT9 | the walk-away release: rats alive, the player gone from 5 yd | `inst:189` (`!FindNearestPlayer(5)`) | 35011 / 35012 | none: one release per hour per instance; RT7 takes it | M | = | none |

### 1.8 The Maddened Vault Guards (60597), "GD"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GD1 | the chance of a line at a guard's pull: 30 in 101 | `inst:78-81` (`urand(0, 100) > 70`) | 6059701 chance 30 (`rows:209`) | recorded: lines over pulls | E | D7 | sv-guards (recorded) |
| GD2 | the line is one of "Do you hear them?! In the walls... They're always watching!", "What even are you?! The watchers sent you, you're going to rip us apart!", "There is no leaving, not for any of us, they block our escape..." (say) | `inst:33-37`, `inst:76-83` | `rows:118-120`, `rows:371` (43001) | over at least ten guard pulls: chat by Maddened Vault Guard of those texts `mn 1`, and lines <= pulls (`attack start by 60597`) | M | = | sv-guards |

### 1.9 Black Bride (80850), "BB"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BB1 | the pull yell "Come and meet your end." | `bb:17-26` | 8085001 `rows:142`, `rows:239-240` | chat by Black Bride a..a+2 `mn 1 mx 1` | M | = | sv-black-bride |
| BB2 | Screams of the Past 7074 at 6 s, then every 20 s, with "I would've done anything for your love." | `bb:23`, `bb:150-154` | 8085004 `rows:145` | forbid `start 7074 by 80850` a..a+5; `start 7074` a+5.5..a+8.5 `mn 1 mx 1` and a+25.5..a+29.5; the line with each | M | = | sv-black-bride |
| BB3 | Shadow Bolt Volley 17228 at 10 s, then every 15 s, with "Infidels!" | `bb:24`, `bb:168-172` | 8085005 `rows:146` | `start 17228 by 80850` a+9.5..a+12.5 `mn 1 mx 1` and a+24.5..a+27.5; the line with each | M | = | sv-black-bride |
| BB4 | Lich Slap 28873 at her victim at 16-18 s, then every 16-18 s, with "Your touch defiles me, I am only his!" | `bb:22`, `bb:132-136` | 8085003 `rows:144` | `start 28873 by 80850` a+15.5..a+20.5 `mn 1`; the line | M | = | sv-black-bride |
| BB5 | at least 2 s between two of her spells | `bb:99` (min 2000) | `rows:239` (command 102, 2000) | recorded: the gaps between her starts over a..a+40 (the windows above already allow the push) | M | = | sv-black-bride (recorded) |
| BB6 | the death say "D-Damien, my.. my love." | `bb:28-30` | 8085002 `rows:143`, `rows:241` | the line d..d+2 `mn 1 mx 1` | M | = | sv-black-bride |

### 1.10 Aszosh Grimflame (80853), "AS"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AS1 | mana 50000 | `asz:19-21` (Reset) | `rows:23` (template) | `UnitManaMax('target')` 50000 in Setup | M | = | sv-aszosh |
| AS2 | the pull yell "I was amongst the first, and I will claim vengeance for Gul'dan!" | `asz:31-46` | 8085301 `rows:147`, `rows:250-252` | chat by Aszosh a..a+2 `mn 1 mx 1` | M | = | sv-aszosh |
| AS3 | Risen Lackey 17618 on himself whenever no living 10482 is within 500 yd | `asz:312-347` (polled every 0.4 s) | 8085326 (35001) `rows:154` | `start 17618 by 80853` a..a+2, `seen 10482` a..a+4 `mn 1`; the lackey `.die` at l (FALLBACK); `start 17618` l..l+3 | M | = | sv-aszosh |
| AS4 | the lackey line "Rise bones of misery and serve your new master!" at 1 in 2 | `asz:316-320` | generic `rows:379-382` | recorded | E | = | none (a chance) |
| AS5 | Corruption 18656 at 15 s, then every 30 s, at the nearest within 40 yd (a retry each 0.4 s if none) | `asz:280-307` | 8085303 `rows:149` | `start 18656 by 80853` a+14.5..a+17.5 `mn 1 mx 1`, on One | M | = | sv-aszosh |
| AS6 | Drain Life 11700 at 80 / 40 / 20 %, each with its yell: "Your strength becomes my own!" / "I will take everything you have!" / "You will serve me soon!" | `asz:186-243` | 8085304-8085306 (HP 79 / 39 / 19) `rows:150-152` | `.damage` to 75 / 35 / 15 % at h1 / h2 / h3; `start 11700` and the yell hN..hN+6.5 (a 5 s Drain channel holds Mind Blast back, 9 F5) `mn 1 mx 1` each | M | D10 | sv-aszosh |
| AS7 | Mind Blast 10947 when more than 5 % of his health is lost since the last | `asz:248-275` | 8085307 (35020, type 65) `rows:153` | `start 10947 by 80853` h1..h1+6.5 `mn 1` (each push is over 5 %) | M | = | sv-aszosh |
| AS8 | the lines "Your own mind shall become your enemy." and "Feel your blood boil." at 1 in 2 | `asz:252-256`, `asz:291-295` | generic `rows:379-382` | recorded | E | = | none (a chance) |
| AS9 | the death say "Your will is not your... *cough* ...own..." | `asz:48-51` | 8085302 `rows:148`, `rows:253` | the line d..d+2 `mn 1 mx 1` | M | = | sv-aszosh |
| AS10 | an evade removes every lackey within 500 yd | `asz:23-28` (`RemoveFromWorld`, unsafe) | 8085327 `rows:155`, `rows:269` | none: an evade costs a second pull for a cleanup; `DespawnOrUnsummon` since b36ef339f (SV2 item 9) | M | = | none |

### 1.11 Tham'Grarr (80852), "TG"

The lines go out by `MonsterSendTextToZone` from Tham'Grarr with the speaker names Tham and Grarr; the rows say them through the
speakers 93109 / 93110 (D13). A clause reads chat by the name.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TG1 | at the pull Tham says "Finally, something to amuse me.", then Grarr yells "Kill them, kill them all!", at least 1.25 s apart | `tg:20-34`, `tg:89-94`, `tg:163` | 8085201 `rows:164`, 8085270 / 8085271 `rows:156-157` | chat by Tham a..a+2, by Grarr a+1.2..a+4 `mn 1 mx 1` each | M | D13 | sv-thamgrarr |
| TG2 | Rain of Fire 19717 at his victim at 6 s, then every 18-20 s, with "Death comes from above." (Tham) and "Grarr sees puny people dance! Dance more for Grarr!" (Grarr) | `tg:218-223`, `tg:95-100` | 8085202 `rows:165`, 8085272 / 8085273 | `start 19717 by 80852` a+11.5..a+14.5 `mn 1 mx 1` (cast at a+12 (spaced queue, 9 F1)); both lines within 4 s of it | M | = | sv-thamgrarr |
| TG3 | Fireball 25306 at a random player within 30 yd at 10 s, then every 10 s | `tg:237-246` | 8085203 `rows:166` | `start 25306 by 80852` a+19.5..a+22.5 `mn 1` (cast at a+20 (spaced queue, 9 F1)) | M | = | sv-thamgrarr |
| TG4 | Knock Away 18670 at 12-14 s (4 s after his last spell at least), then every 12-14 s, with "You're making me angry!" (Tham) and "Back, stay back!" (Grarr) | `tg:260-265`, `tg:101-106`, `tg:162` | 8085204 `rows:167`, 8085274 / 8085275 | `start 18670 by 80852` a+23.5..a+27 `mn 1` (cast at a+24 (spaced queue, 9 F1)); both lines within 4.5 s of it | M | = | sv-thamgrarr |
| TG5 | Ice Block 11958 at 10 %, once, with "I will not fail!" (Tham, yell) and "Grarr starting to feel cold..." (Grarr, say) | `tg:272-300`, `tg:107-112` | 8085205 (HP 9) `rows:168`, `rows:289`, 8085276 / 8085277 | `.damage` to 8 % at h1; `start 11958` from h1 to 3 s after Tham's yell (the hold waits up to 20 s for it: the poll pops up to ~12 s late (spaced queue, 9 F1)) `mn 1 mx 1`, both lines; re-armed at every pull since 88c349866; a second push to 5 % at h2: no second 11958 h2..h2+5 | M | D10 | sv-thamgrarr |
| TG6 | mana 50000 | `tg:14-18` (Reset) | `rows:22` | `UnitManaMax('target')` 50000 in Setup | M | = | sv-thamgrarr |
| TG7 | the death lines "Defeated by mongrels..." (Tham) / "Tham, Grarr not feel so good..." (Grarr) | said in JustDied since 643617311 (SV2 item 6, `tg:38-42`), before the instance hook (Unit.cpp:1429) | broadcast_text 8085268 / 8085269 by 93109 / 93110 in sv-rows | gated kill at d; both lines d..d+5 `mn 1 mx 1` | M | rows missing until sv-rows | sv-thamgrarr (red on rows until sv-rows) |

### 1.12 Damian the Ripper (80854), "DA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DA1 | the pull yell "What's this, victims fighting their way to me? How thrilling!" | `dam:17-33` | 8085401 `rows:183`, `rows:319-320` | chat by Damian a..a+2 `mn 1 mx 1` | M | = | sv-damian |
| DA2 | Sinister Strike 11294 at 10 s, then every 10 s, at his victim within 4.5 yd, with "My blade craves your blood!" | `dam:192`, `dam:300-315` | 8085414 (35017) `rows:196` | `start 11294 by 80854` a+15.5..a+18.5 `mn 1` (cast at a+16 (spaced queue, 9 F1)); the yell | M | D1 | sv-damian |
| DA3 | Gouge 11286 at 15 s, then every 15 s, at a player within 4.5 yd who faces him, with "You should stay quiet for a while!" | `dam:191`, `dam:272-293` | 8085413 (35016 facing, a 5 yd pick) `rows:195`, `rows:341` | One faces him in melee; `start 11286 by 80854` a+23.5..a+27 `mn 1` (cast at a+24 (spaced queue, 9 F1)); the yell | M | D1, D2 | sv-damian |
| DA4 | Vanish 24222 at 70 / 40 / 10 %, each with its yell: "The shadow's veil embraces me!" / "Now you see me, now you don't!" / "Think fast, where am I now?" | `dam:353-407` | 8085402-8085404 (HP 69 / 39 / 9) `rows:184-186`, `rows:322-334` | `.damage` to 65 / 35 / 8 % at v1 / v2 / v3; `start 24222 by 80854` and the yell `mn 1 mx 1` each, the step held until the yell (up to 20 s: the vanish pops up to ~10 s late (spaced queue, 9 F1)) | M | D10 | sv-damian |
| DA5 | invisible 0.8 s after the vanish, back 3 s after it 2.5 yd behind a random living player within 80 yd, threat reset, +300 on him | `dam:43-91` | 8085406-8085411 `rows:188-193`, generic `rows:383-389` | `gone 80854` guarded by `when` `seen 80854` (9 F4); `.gps` at Damian 4.5 s after the yell within 4 yd of One (the behind point is collision-checked on both, 9 F9) | M | D6 | sv-damian |
| DA6 | Backstab 46320 on that player for half his health if he is above 40 % | `dam:78-90` | 8085432 (35019) `rows:391`, `rows:394` | One above 40 % at v1; 46320 launched at One vN+2.5..vN+4.5 (`hit` or a melee roll's miss word), on each `hit` One's health ratio about half of the one before (+- 10 %; a missed one is n/a, the other vanishes judge it) | M | = | sv-damian |
| DA7 | at 40 % or under, a Backstab for his whole health, with "Another one bites the dust." | `dam:78-90` | 8085431 (35018, 39) `rows:390`, `rows:392-393` | second pull p2: One brought to 35 % by self `.damage` (FALLBACK), push to 65 % at v4; the yell and One dead v4+2.5..v4+5 (the kill on a `hit`; a missed Backstab: cannot judge) | M | = | sv-damian |
| DA8 | Dark Mending 16588 at 5 %, once, with "In pain I find salvation, and so shall you!" | `dam:233-265` | 8085412 (35030) `rows:194`, `rows:339` | `.damage` to 4 % at h4 (after v3+5); `start 16588` and the yell h4..h4+11 `mn 1 mx 1` (spaced queue, 9 F1) | M | D10 | sv-damian |
| DA9 | Ripper's Madness at 1 %: his victim killed, "The Shadow demands justice!" | `dam:322-346` (`DoKillUnit`) | 8085415 (35014) `rows:197` | `.damage` to 0.5 % at h5; the yell and One dead h5..h5+11 (spaced queue, 9 F1) | M | = | sv-damian |
| DA10 | at death: shown, the say "Rip, RIP, I will rip you apart!" | `dam:35-38` | 8085416 `rows:198`, `rows:347-350` | third pull, gated kill at d; the line d..d+2 `mn 1 mx 1` | M | = | sv-damian |
| DA11 | an evade, or no living player within 80 yd, in the middle of a vanish | since 695868d51 (SV2 item 3) the evade runs and Reset shows him again (`dam:13-18`, `dam:56-63` at 21ec9f264) | 8085417 shows him again at the evade (`rows:199`, `rows:351-353`) | none: it needs One dead inside 3 s of a vanish and a fourth pull | M | = | none |

DA6 and DA7 are armor-blind on both modes since SV2 item 15: the module casts a copy of 46320 with `SPELL_CUSTOM_IGNORE_ARMOR` (4ee0ee07b), the rows world sets spell_template 46320 customFlags 32 (sv-rows-r1). Damage-taken modifiers, crit, absorb, resist and shield block still apply (sv-rows-r1 GO review M1, trt b11eff67): DA6 and DA7 carry combat-log premises (no absorb, no block on One, and for DA6 no crit, which now kills), so one of them gives cannot judge, not a red.

### 1.13 Volkan Cruelblade (80851), "VK"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| VK1 | the pull yell "I will be a prisoner no longer!" | `vk:16-28` | 8085101 `rows:200`, `rows:354-355` | chat by Volkan a..a+2 `mn 1 mx 1` | M | = | sv-volkan |
| VK2 | Blink at 10 s, then every 30 s: the visual 7141, "Behind you!", 2.5 yd behind a random living player within 40 yd who is not his victim, threat reset, +300 on him; a retry in 2 s if none | `vk:140-175` | 8085102 `rows:201`, generic 8085130 `rows:395-400` | Two within 30 yd from a+1; `start 7141 by 80851` and the yell a+13.5..a+16.5 `mn 1 mx 1` (at a+14 (spaced queue, 9 F1)); `.gps` at Volkan within 4 yd of Two at a+17; Volkan's target Two (`target 80851 -> `) a+13.5..a+17.5 | M | D6 | sv-volkan |
| VK3 | Bloodlust 23951 at 70 / 40 / 10 %, 15 s apart at least, with "Feel the heat of the Burning Blade!" / "I will see you fall! Trk'hsk!" / "Lok'tar Ogar!" | `vk:182-222` | 8085103-8085105 `rows:202-204`, `rows:358-363` | `.damage` to 65 / 35 / 8 % at h1 / h2 >= h1+16 / h3 >= h2+16; `start 23951` and the yell `mn 1 mx 1` each, the step held until the yell (the poll pops up to ~7 s late (spaced queue, 9 F1)) | M | D10 | sv-volkan |
| VK4 | Thunder Clap 23931 at 15-40 s, then every 90-120 s | `vk:227-230` | 8085106 `rows:205`, `rows:364` | `start 23931 by 80851` a+14.5..a+46.5 `mn 1 mx 1` (up to 4 s behind the polls (spaced queue, 9 F1)) | M | = | sv-volkan |
| VK5 | Bladestorm 9632 at 5 %: the queue reset, "Feel the wrath of the Cruelblade!" once, recast every 0.4 s | `vk:237-255` | 8085107 / 8085108 `rows:206-207`, `rows:366-369` | `.damage` to 4 % at h4; the yell `mn 1 mx 1`, the step held until it; `start 9632 by 80851` from h4 to 6 s after the yell `mn 2` (9632 is a channel: 9 F14) | M | D10 | sv-volkan |
| VK6 | the death say "Lok'tar... *whimper* ...O-Ogar..." | `vk:30-32` | 8085109 `rows:208` | gated kill at d; the line d..d+2 `mn 1 mx 1` | M | = | sv-volkan |
| VK7 | alone he never blinks (the victim is excluded; the phase-two branch is dead) | `vk:147-153` | 8085102 picks "not his victim" (the same) | none: the card is grouped; a solo wait proves an absence of 30 s; the null pointer and the dead branch went in a0686ec8e (SV2 item 7), alone he still never blinks (the design) | M | = | none |

### 1.14 Nazorna (80830), "NZ"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| NZ1 | no spawn on map 35: she exists only as a script and a template | base `creature` (none) | the same | Setup: no `seen 80830` before the summon; `.npc summon 80830` (FALLBACK, said) | M | D9 | sv-nazorna |
| NZ2 | the pull yell "Bow before the might of the Legion!" | `naz:17-29` | 8083001 `rows:170` | chat by Nazorna a..a+2 `mn 1 mx 1` | M | = | sv-nazorna |
| NZ3 | Inferno 19695 at 85 / 70 / 55 / 40 / 35 / 20 / 5 %, with "My will burns yours!" | `naz:209-287` | 8083006-8083012 `rows:175-181` | pushes to 80 / 67 / 52 / 38 / 33 / 18 / 4 % (h1, h2, h3, h5, h6, h7, h8); `start 19695 by 80830` and the line hN..hN+7.5 (hN+13.5 where a Volley comes with it) `mn 1 mx 1` each (spaced queue, 9 F1) | M | D10 | sv-nazorna |
| NZ4 | Shadow Bolt Volley 15245 at 70 / 50 / 20 %, with "Perish!" | `naz:152-202` | 8083003-8083005 `rows:172-174` | at h2, h4 (47 %), h7: `start 15245 by 80830` and the line hN..hN+7.5 (hN+13.5 at h2, h7) `mn 1 mx 1` each (spaced queue, 9 F1) | M | D10 | sv-nazorna |
| NZ5 | Armageddon 20478 at 3 %, once, with "The flames will eat you all alive!" | `naz:294-308` | 8083013 (35031, HP 2) `rows:182`, `rows:317` | push to 1.5 % at h9; `start 20478` and the yell h9..h9+7.5 `mn 1 mx 1` (spaced queue, 9 F1) | M | D10 | sv-nazorna |
| NZ6 | the death say "Lord Archimonde, forgive m-me." | `naz:31-33` | 8083002 `rows:171` | gated kill at d; the line d..d+2 `mn 1 mx 1` | M | = | sv-nazorna |
| NZ7 | her death does not open the Vault Door | `inst:106-127` has no case 80830 | 8083002 has no door line | summoned and `.die` at d2 before any of the four; door 1 at d2+3 | M | = | sv-vault-door |
| NZ8 | Inferno deals no damage (the FIXME) | `naz:89-90` | the same spell | recorded: `hit 19695` on One over h1..h8+5 | M | = | sv-nazorna (recorded) |
| NZ9 | the Banish and Portal events | empty (`naz:72-75`) | not ported | none: nothing runs; SV2 item 8 | U | = | none |

### 1.15 Base data, quests, places ("T", "Q", "X")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| T1 | the trash of map 35 (1.1): spell lists, no module script but the guards' lines | base | the same | none: not this module; the cards clear it (5.1) | M | = | none |
| T2 | the Frigid Guardian 60612 template (EventAI with no events, spell list 180016) | base | the same | none: AR9 reads the summon and its attack | M | = | none |
| T3 | the Hungry Vault Rat 93106 template (AggressorAI, faction 16) | base | the same | none: RT6 reads the summon and its attack | M | = | none |
| Q1 | Arc'tiras' kill completes "Ending Arc'Tiras" 40427 (41139 for the Horde) | base quest | the same | `.quest add 40427` in Setup; the objective 1/1 in the quest log at d+3 (Lua) | M | = | sv-arctiras |
| X1 | the way in: the triggers to -0.91 40.57 -24.23 | base | the same | every Setup: `.gps` map 35 at the entrance spot | M | = | all ten |
| X2 | Arc'tiras' room behind the Vault Door, entered when it is open | base | the same | sv-arctiras walks through the open door (no `.go` past it) | M | = | sv-arctiras |

### 1.16 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | Damian's reach | 4.5 yd for the Gouge gate, the Gouge pick and Sinister Strike (`dam:272-315`) | whole yards: 5 (35017 type 38, the Gouge pick) | **rows defect, low**, open in the spec (default: a core tenths option) | nobody: One stands in melee (< 2 yd) |
| D2 | Gouge's gate | a unit of his threat list within 4.5 yd, then any facing player within 4.5 yd | the facing pick only | **rows defect, low**, open in the spec (default: a probe step) | nobody solo (One is both) |
| D3 | Arc'tiras' whisper to a member off map 35 | `MonsterWhisper` reaches him anywhere | the member's copy finds no unit off the map | accepted (spec default keep) | nobody: Two is on the map |
| D4 | the Frigid Guardians' point and facing | a walkable random point in 5 yd, facing away (`ScriptedAI.cpp:162-168`) | NEAR_SOURCE 5 yd, the first collision, no facing | **rows defect, low**, open in the spec (default: a core option) | AR9 reads only the count and the attack |
| D5 | Damian's evade mid-vanish | shown again since 695868d51 (SV2 item 3) | shown again (8085417) | none since the fix (it was **module wrong, low-medium**) | nobody (DA11 none) |
| D6 | the teleport behind a player (Damian, Volkan) | collision-checked: `GetPointBehindObject` calls `GetLosHitPosition` (`src/game/Objects/Object.cpp:1817`, `:1834-1842`; `src/game/Maps/Map.cpp:3741-3769`, static vmaps then dynamic objects, 0.5 yd short) | POLAR_TARGET stops at the first collision | none: both stop at the first collision (SV2 item 5 was wrong, 9 F9) | DA5, VK2 read only the distance |
| D7 | the guards' line chance | 30 in 101 (29.70 %) | 30 % | accepted | nobody (GD1 recorded) |
| D8 | Arc'tiras' Frost Nova after an evade | taken off at the reset since e2406b3f2 (SV2 item 4) | phase 0 again (9310709) | none since the fix (it was **module wrong, medium**) | sv-arctiras AR12: green on both |
| D9 | Nazorna has no spawn | no spawn | no spawn | none (SV2 item 8 asks for a spawn or a delete) | sv-nazorna summons her |
| D10 | the health thresholds | `<= N.0 %` floats | EventAI HP rules on integer percent, one below (59, 34, 79, 39, 19, 69, 9, 84, 54, 4, 2) | none: they differ only at exactly N %; every push goes at least one point past | nobody |
| D11 | the trap and a GM | `FindNearestPlayer` skips a GM | condition 56: open | **open** | sv-rat-trap RT2 on both worlds |
| D12 | the random player picks and a GM (Damian's vanish, Volkan's Blink) | a GM is a candidate (`GridNotifiers.h:1318-1329`, no GM skip) | target type 30: open | **open**, low | nobody: no GM stands near a fight |
| D13 | Tham'Grarr's speakers | Tham'Grarr himself with the names Tham / Grarr, zone-wide | the speakers 93109 Tham / 93110 Grarr, say / yell range | none: the name and the text are the same; One stands in the room | sv-thamgrarr reads chat by name |
| D14 | Aszosh's lackeys at an evade | `DespawnOrUnsummon` since b36ef339f (SV2 item 9) | despawn (`rows:269`) | none since the fix (it was **module wrong, low**) | nobody (AS10 none) |
| D15 | Arc'tiras' root | unit state ROOT | Passive Root 17507 | none: AR1 reads the position | nobody |

Equal by construction: every pull yell and death say, every spell timer with one cast per period (AR6, AR7, BB2-BB4, AS5, TG2-TG4,
DA2, DA3, VK2, VK4; each boss's spaced queue, a failed poll taking a pop too, is the same on both: b284 G7, 9 F1), the once-only flags
(TG5, DA8, VK5, NZ5), the trap's three steps and its hour (RT3-RT8), the death rows of the door (VD2, VD4, NZ7; VD3 differs until
sv-rows).

### 1.17 Under the loaded module

On a C++ world the eight script entries find their script by name first (`CreatureAISelector.cpp`): where `rows` is applied beside
the module (`ai_name` EventAI, W3) their rules never run, so nothing runs twice. The map's instance script is
`instance_stormwind_vault`: condition 43001 (type 63, not instance-scripted) is false, so the door rows, the slot writes, the guards'
rule 6059701 (60597 is EventAI on every world) and the trap's spawn state 5000746 are idle; the trap runs its GameObjectAI. The rows'
mana 50000 on 80852 / 80853 (`rows:22-23`) is what the C++ Reset sets anyway. The speakers 93109 / 93110 exist as templates and are
never summoned.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a16 (132 lines, i2) | Arc'tiras 2568954: a module unload / load around the fight (Krok 3), `.go creature 2568954` past the shut door; the chime, two guardians (`seen 60612` 2), Orientation 4.71, destabilizing, Frost Nova 2-3 hits in 14 s, the Nova's root | partly: the fight reads are sound, but it switches the module, jumps past the door, and its TC40 control expects the whisper solo, which the C++ never sends (`arc:140-155`) | **rewritten** as sv-arctiras |
| a16i3 (102 lines, i3) | a16 without the module steps | the same | **removed**: the new card runs on both worlds |
| ar17 (101 lines) | the rat trap: `.go xyz -4.0 116.3 -40.05 35`, GM on no trigger, GM off: X -1.69, `GO State` 1 x2, rats; release by `.aoedamage` (GM on), `GO State` 0; a second step-on nothing; the wrong-map forbid; eyes shots | yes for the trap's steps; the release kills by an area GM command and the in-map `.go xyz` is a b88 risk | **rewritten** as sv-rat-trap |
| b88 (54 lines) | a probe of in-map `.go xyz` onto floor spots (9.0 116.3 -40.05, -12.0 116.3 -39.13) | a tool probe, not a mechanic; its finding is `docs/b88-in-map-go-falls.md` | **removed**; its lesson (an in-map `.go xyz` needs a measured floor) is kept: sv-rat-trap walks |

Rewritten 2 (a16, ar17), new 8, removed 2 (a16i3, b88). `retire` in `sv_cards.py` removes the four old folders with their `MAP.tsv`
entries (lines 510-513) and `INDEX.md` entries (lines 21, 22, 347, 541), and the flat `Claude outputs/karty/test/a16.toml`,
`a16i3.toml`, `ar17.toml` and `b88.toml` on trt main (memory: retire removes the flat).

## 3. Gap classes (every E and U line)

- **E** (4): AR18 (a 15-minute wait for a cosmetic respawn); GD1, AS4, AS8 (a chance: the rate is recorded, the text read where it
  comes).
- **U** (3): RT4 (no reader logs the music); VD6 (an instance reload is refused under the lab lease); NZ9 (empty events: nothing runs).

## 4. Party spec

One, Alliance, level 60 (`.levelup`, read by `UnitLevel('player')`) against the level-62 bosses. One holds a boss by melee and keeps
alive by `.modify hp` heals between reads (it sets max too: fine on One, never on a boss); the boss's health only by `.damage` pushes.
Two is used in sv-arctiras (AR4's whisper needs a group, AR7's Cause Insanity a second unit on the threat list) and sv-volkan (VK2's
Blink needs a player who is not the victim): a grouped login (the memory recipe: One 1, Two 4), Two engaging by its own swing. The
other eight cards are One alone. A charmed Two (AR7) is recorded, not fought.

## 5. Card plan (10 cards)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| sv-arctiras | `Arctiras` | i2 (or i1 / w2) | i3 (or w1) | Setup; Pull; Chime; Destabilize; Evade; Again; Death | W2, W3, X1, X2, AR1-AR17, Q1 | 420 s |
| sv-black-bride | `Black-Bride` | i2 | i3 | Setup; Pull; Timers; Death | W2, W3, X1, BB1-BB6 | 240 s |
| sv-aszosh | `Aszosh` | i2 | i3 | Setup; Pull; Lackey; Drain; Death | W2, W3, X1, AS1-AS3, AS5-AS7, AS9 | 260 s |
| sv-thamgrarr | `Thamgrarr` | i2 | i3 | Setup; Pull; Spells; Ice; Death | W2, W3, X1, TG1-TG6 | 220 s |
| sv-damian | `Damian` | i2 | i3 | Setup; Pull; Strikes; Vanish70; Vanish40; Vanish10; Mending; Madness; Again; Death | W2, W3, X1, DA1-DA10 | 480 s |
| sv-volkan | `Volkan` | i2 | i3 | Setup; Pull; Blink; Bloodlust; Bladestorm; Death | W2, W3, X1, VK1-VK6 | 460 s |
| sv-nazorna | `Nazorna` | i2 | i3 | Setup; Pull; Ladder; Armageddon; Death | W2, W3, X1, NZ1-NZ6, NZ8 | 260 s |
| sv-rat-trap | `_events` | i2 | i3 | Setup; GM; Sprung; Rats; Release; Again | W2, W3, X1, RT1-RT3, RT5-RT8 | 520 s |
| sv-vault-door | `_events` | i2 | i3 | Setup; Volkan; Nazorna; First; All | W2, W3, X1, VD1-VD4, NZ7 | 100 s |
| sv-guards | `_events` | i2 | i3 | Setup; Pulls | W2, W3, X1, GD1, GD2 | 200 s |

Ten cards, none built. Every card runs on both worlds and is written to the C++, except where the C++ is proven wrong (A16).
**Expected reds** (after the SV2 fixes, fork/1181dev 21ec9f264; section 9). Both worlds: none (SV2 items 14-16 closed on fork/1181dev
and trt/sv2-items-15-16; DA7 on rows needs sv-rows-r1 applied). Rows worlds until sv-rows: sv-vault-door VD3 (First and All) and sv-thamgrarr TG7 (Death). Recorded only, never red: BB5, NZ8, GD1.

### 5.1 Card spec

A generator `test-cases/Stormwind-Vaults/sv_cards.py` on the pattern of `Scarlet-Monastery/sm_cards.py` (`render`, `write_card`,
`update_map`, `retire`, `pick`, `pick_alive`, `gm_kill`, `hp_to`, `lab_proof`, `trash_clear`, `engage_at_spawn`, `back_off`,
`gps_probe`, `trtheard`, `FERR`). Each card's `[card]`: `dungeon = "Stormwind-Vaults"`, `suites = ["Stormwind-Vaults"]`, `covers =
["modules/mod-stormwind-vaults/"]`, `depends` = the module, `rows:Stormwind-Vaults`, `trt:crates/trt/`; a header comment naming its
C++ run and its rows run, and its ROWS_PENDING list (empty for all ten; the rows exist). Quotes cite the row ids. English text.

Rules every card keeps:
- **Setup premises, said, with room.** Out of the map, `.instance unbind 35`, a fresh instance by the trigger's target (1.3); W2 waits
  for its reply (`wait_for` 20 s) in a 22 s window; `lab_proof` puts a `.gps` round trip between the pick and `.npc aiinfo`; the
  unit's `seen <entry>` at the hop; One's level set and read. A premise failure is "nelze posoudit". FERR from Setup.
- **A card tests only its own thing.** The Setup sets only the state the subject needs, read from the module and the rows and cited (the C++ line, the row id). It does not start with walks: it first clears the interfering trash by AoE, then reaches the subject with one teleport (`.go creature` / `.go xyz`) next to him, on his level, within pull reach, followed by a `.gps` same-level premise (|dz| < 3, distance <= 15 yd); a walk stays only when the walk is the subject, and then the card states `setup_reason`. No per-spawn hops, no kill of a unit the subject does not need dead.
- **The trash clear (the SM rule of hop-and-kill per spawn is withdrawn).** Clear only the trash that interferes with the subject (it would join the fight, stand on the walk, or is a unit the card reads), by the server-side clear action or by `.aoedamage`, as far as possible from outside, where a hop in would aggro. Then one teleport next to the subject, on his level, within pull reach, followed by a `.gps` same-level premise (|dz| < 3, distance <= 15 yd). A walk-in to a unit uses navmesh `walk_to` legs, never a straight `until CheckInteractDistance` hold, unless the same-level premise came first. "Hop" means a GM `.go` teleport. No per-spawn hops, no hop-again retry, no name pick per spawn. Marks `tc0` / `tce`. A walk stays only when the walk is the subject, and then the card states `setup_reason`. The premise stays a wire read of the deaths: `hp- <entry> 0/` per entry after `tce`, with min counts of the listed spawns that interfere.   The lists (candidates for the clear, not hops): the base spawns of the nine trash entries within 60 yd in 3D of the card's
  fight and walk spots, the wander radius and every `creature_movement` point included, the farthest first so the last hop leaves One
  near the fight; never a boss. Never the 16 corpse decorations (60597 x8, 60596 x8, spawned dead: they never answer `hp- 0/` and
  made sv-aszosh's 60597 premise unjudgeable in round 1). The read-back: `hp- <entry> 0/` per unit, after `s0` before `tce`, min the number of listed spawns; in
  the fight windows a premise forbid of `attack start by <entry> on ` for the clear's entries. A missing spawn on a world is a
  cannot-judge, never a red.

| card | where | spawns (cleared; hops before) | entries |
|---|---|---|---|
| sv-arctiras | his spawn and the Vault Door (-63.14 149.8 -39.13) | 20 (25) | 60596, 60598, 60599, 60602, 60603 |
| sv-black-bride | her spawn | 24 (28) | 60598, 60599, 60604, 93105 |
| sv-aszosh | his spawn | 19 (23) | 60598, 60599 |
| sv-thamgrarr, sv-nazorna | Tham'Grarr's spawn | 20 (21) | 60601, 60602, 60603 |
| sv-damian | his spawn | 39 (46) | 60596, 60597, 60598, 60599, 60602, 60603, 60604, 93105 |
| sv-volkan | his spawn | 44 (47) | 60596, 60597, 60599, 60601, 60602, 60603, 60604, 93105 |
| sv-rat-trap | the trap | 63 (71) | all nine |
| sv-vault-door | none: GM on throughout, no fight | 0 | |
| sv-guards | none: the guards are the subject; the pulls are made by hops | 0 | |

- **Played where a player can.** One walks to the boss and pulls it by a swing (`AttackTarget()`), walks onto the trap, walks through
  the open Vault Door. GM only for the setup (`.instance unbind`, `.levelup`, `.quest add`, `.npc summon 80830`, the trash clear, the
  boss kills that open the door in sv-arctiras), the reads (`.npc aiinfo`, `.gps`, the `GO State` read), the health pushes
  (`.damage`) and the gated kills, each FALLBACK marked. No `.go` past a shut door. No `.event`.
- **Every window hangs on a mark** set by the act and ends inside its step; the server clock of the act, not the heard moment.
- **Health is a ratio.** `UnitHealth('target')` of an enemy is raw: a percent is `UnitHealth / UnitHealthMax`.
- **Shots:** face, then `CameraZoomOut(10)`, then the shot, no step back.

Per card:
- **sv-arctiras.** Setup: Two offline (uninvite, `.bot remove`) from before the way in to the end of the clear; the way in, `.quest add 40427` (Q1); GM on: `.go creature` and `.die` Damian
  2569245, Aszosh 2568630, Black Bride 2568627, Tham'Grarr 2568817 (FALLBACK: the door's premise, not a read); door 5001499 `GO
  State` 0 (premise); the trash clear (20); `.gm off`, the walk through the door (X2) to 5 yd south of him (-100.1 145.5), a walk to
  a spot 30 yd off (-70.1 150.4), Two added, grouped, summoned there and told to stay; W2 / W3 at 2568954. Pull: One's swing at a,
  Two's (`.bot attack Two`) at a+1; AR3 (forbid over a..d), AR4, AR5, AR6, AR7, the first `.gps` (AR1, AR2). Chime:
  `.damage` to 55 % at h1; AR8, AR9. Destabilize: `.damage` to 30 % at h2; AR10, AR11, the second `.gps`. Evade: One and Two dead at e
  (One's `.god off` in the Setup, Two's by a pick before his `.die`; Two first: `.revive` (a Pull can leave him a corpse, which `.die`
  skips), `.die`, then self `.die`, FALLBACK, marked: he is rooted and his Frostbolt ignores line of sight), a capped poll for both
  deaths, a premise "dead one=1 two=1", `.revive`; AR13. Again: the second pull at p2; AR5 again (door 1 at p2+2), AR12. Death:
  `.damage` to 0 at d (One's damage, the quest credit); AR14-AR17, Q1.
- **sv-black-bride.** Setup: the way in, the trash clear (24), the walk to 2568627, W2 / W3. Pull at a: BB1. Timers: BB2, BB3, BB4,
  BB5 recorded over a..a+40, One healed. Death: gated kill at d; BB6.
- **sv-aszosh.** Setup: the way in, the trash clear (19), the walk to 2568630, W2 / W3, AS1. Pull at a: AS2, AS3 (the first lackey),
  AS5. Lackey: the lackey `.die` at l (FALLBACK); AS3 again. Drain: `.damage` to 75 / 35 / 15 % at h1 / h2 / h3 (3 s apart at least);
  AS6, AS7. Death: gated kill at d; AS9.
- **sv-thamgrarr.** Setup: the way in, the trash clear (20), the walk to 2568817, W2 / W3, TG6. Pull at a: TG1. Spells: TG2, TG3, TG4
  over a..a+36 (round 1 under lab load: a+11.4, a+23.3, a+32.4), the lines anchored on their own cast, One healed. Ice: `.damage` to 8 % at h1, to 5 % at h2; TG5. Death: gated kill at d (TG7 not read).
- **sv-damian.** Setup: the way in, the trash clear (39), the walk to 2569245, W2 / W3. Pull at a: DA1. Strikes: One faces him in
  melee; DA2, DA3. Vanish70: One above 40 %; `.damage` to 65 % at v1; DA4, DA5, DA6; One faces him again. Vanish40, Vanish10: the
  same at v2 (35 %) and v3 (8 %), One healed above 40 % before each. Mending: `.damage` to 4 % at h4; DA8. Madness: `.damage` to 0.5 %
  at h5; DA9 (One dead), `.revive` (he evades). Again: the second pull at p2; One brought to 35 % by self `.damage` (FALLBACK; Lua
  `.damage` hits the old selection, so One selects himself first); `.damage` Damian to 65 % at v4; DA7 (One dead), `.revive`. Death:
  the third pull, gated kill at d; DA10.
- **sv-volkan.** Setup: Two offline before the way in, the trash clear (44), Two added and grouped at the entrance (about 22 yd from
  Volkan, `+stay`), the walk to 2568628, W2 / W3. Pull: One's swing at a; Two never told to attack (round 1: `.bot attack` ran him
  55 yd off and no blink came); VK1, VK4 (over a..a+42). Blink: VK2 at b, Two healed. Bloodlust:
  pushes to 65 / 35 / 8 % at h1 / h2 / h3, 16 s apart; VK3. Bladestorm: `.damage` to 4 % at h4; VK5. Death: gated kill at d; VK6.
- **sv-nazorna.** Setup: the way in, the trash clear (20), GM on: `.die` Tham'Grarr (his room is the summon spot), NZ1 (no `seen
  80830`), `.npc summon 80830` at -131.3 71.3 -31.6 (FALLBACK, NZ1), W2 / W3 at her, `.gm off`. Pull at a: NZ2. Ladder:
  pushes to 80, 67, 52, 47, 38, 33, 18, 4 % (h1-h8), each step held until its line(s) are heard (up to 25 s); NZ3, NZ4, NZ8 recorded. Armageddon: push to 1.5 % at h9; NZ5. Death:
  gated kill at d; NZ6.
- **sv-rat-trap.** Setup: the way in, W2 / W3 at Damian 2569245 by a GM read hop, the trash clear (74, the last hop nearest the
  trap); portcullises 0 (premise). No in-map `.go xyz` (b88). Every walk onto the trap has two legs (via 6.85 116.2, the corridor's
  axis; round 1: the straight walk was blocked after 1.3 yd) and a `.gps` premise "within 5 yd". GM: still GM on, One walks onto the trap at g and stands 8 s, then
  walks 8 yd off; RT2. Sprung: `.gm off`, One walks onto the trap at t; RT3,
  RT5. Rats: RT6, One healed. Release: `.die` on each rat by pick (FALLBACK, a loop to `seen` 0 alive), k at the last; RT7. Again:
  One walks 8 yd off and back onto the trap at t2; RT8. RT1 forbidden over the whole card.
- **sv-vault-door.** Setup: the way in, GM on throughout, W2 / W3 at Damian 2569245; VD1. Volkan: `.go creature 2568628`, `.die` at
  d1; VD2. Nazorna: `.npc summon 80830` at Volkan's spot, `.die` at d2; NZ7. First: `.go creature 2569245`, `.die` Damian at d3; VD3
  (expected red on both worlds). All: `.die` Black Bride, Aszosh, Tham'Grarr (d4, d5, d6); VD4. Each `GO State` read at the door by a
  read hop (`.go creature` of the nearest trash spawn to it, or the door read from range if 6.9 allows).
- **sv-guards.** Setup: the way in, W2 / W3 at Volkan 2568628 by a GM read hop. Pulls: for each of the 11 living guards within 60 yd of
  Volkan (and more from the 21 if needed, until ten pulls): GM on hop, `.gm off`, `.damage 1` at the guard (its pull, mark gN), wait
  3 s, `.die` it, `.gm on`. GD2 over the step (`mn 1`; the premise counts ten distinct attackers, `per_caster`; `mx` 14: a pull wakes
  its neighbours, round 1 had 21 attack starts from 13 guards); GD1 recorded. A guard already in
  combat or dead is passed. Ten pulls give a false red of 0.7^10 = 2.8 %; fourteen give 0.7 %: said in the card.

## 6. Open SELECTs (the lab, read-only)

Ten points (eight SELECT groups and two log reads), then the lab questions for the lab. Run each on the world DB of i1, i2, w2, i3 and
w1 and answer per world in the port notes, then a section 9.x here. Points 1, 2, 3 and 7 matter
first.

1. The templates per world (W3, T2, T3, AS1, TG6, 1.1):
   ```sql
   SELECT `entry`, `name`, `ai_name`, `script_name`, `faction`, `unit_flags`, `flags_extra`, `spell_list_id`, `health_max`, `mana_max` FROM `creature_template` WHERE `entry` IN (80830, 80850, 80851, 80852, 80853, 80854, 93107, 93106, 93109, 93110, 60612, 10482, 60597);
   ```
2. Which worlds carry `rows` (expected on a rows world: 93107 10, 80850 5, 80851 9, 80852 14, 80853 9, 80854 17, 80830 13, 60597 1;
   on a C++ world the counts tell whether `rows` rides along idle):
   ```sql
   SELECT `creature_id`, COUNT(*) FROM `creature_ai_events` WHERE `creature_id` IN (93107, 80850, 80851, 80852, 80853, 80854, 80830, 60597) GROUP BY `creature_id`;
   SELECT `condition_entry`, `type`, `value1`, `value2`, `value3`, `value4`, `flags` FROM `conditions` WHERE `condition_entry` IN (35001, 35008, 35009, 35010, 35011, 35012, 35013, 35014, 35016, 35017, 35018, 35019, 35020, 35021, 35023, 35024, 35025, 35027, 35028, 35029, 35030, 35031, 35040, 43001, 822002, 10035004, 209001, 129001, 807013, 807003, 738, 1112);
   SELECT * FROM `gameobject_spawn_state` WHERE `guid` = 5000746;
   SELECT * FROM `instance_data_slot` WHERE `map` = 35;
   ```
3. The boss and Nazorna spawns (expected: the six of 1.1, none of 80830 or 93106):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin` FROM `creature` WHERE `map` = 35 AND `id` IN (80830, 80850, 80851, 80852, 80853, 80854, 93106, 93107);
   ```
4. The trash per world against the base (expected 10, 21, 9, 15, 17, 19, 15, 13, 12):
   ```sql
   SELECT `id`, COUNT(*) FROM `creature` WHERE `map` = 35 AND `id` IN (60596, 60597, 60598, 60599, 60601, 60602, 60603, 60604, 93105) GROUP BY `id`;
   ```
5. The objects (VD1, RT5, AR15, AR16):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `state`, `spawntimesecsmin` FROM `gameobject` WHERE `guid` IN (5001499, 5000697, 5000698, 5000746, 5001265, 5001289, 4006746);
   SELECT `entry`, `name`, `type`, `flags`, `script_name` FROM `gameobject_template` WHERE `entry` IN (4000509, 3000273, 3000275, 3000276, 2004982, 2010591, 2010867);
   ```
6. The quest (Q1):
   ```sql
   SELECT * FROM `quest_template` WHERE `entry` IN (40427, 41139);
   SELECT * FROM `creature_questrelation` WHERE `quest` IN (40427, 41139);
   ```
7. The b284 core on the rows worlds: `SHOW TABLES LIKE 'instance_data_slot';` and `SHOW TABLES LIKE 'gameobject_spawn_state';`, and
   the core commit each world runs (G3-G11 present).
8. The texts the rows say (spot check):
   ```sql
   SELECT `entry`, `male_text` FROM `broadcast_text` WHERE `entry` IN (6059751, 6059752, 6059753, 8085051, 8085052, 9310751);
   ```
9. A log read: the W1 startup line (`ldr:25` or `ldr:36`) in each world's last console log.
10. A log read: any `Object spawned on wrong map!` in a console log (RT1 on a live world).

For 231 (the lab answers, before the first runs):
- whether condition type 56 (35008) skips a GM (D11; RT2 reads it either way);
- which read shows a despawned GO (5001265, 5001289) and a summoned one (2010867): `.gobject near`, the wire, or a shot (AR15, AR16);
- whether `gone 80854` shows Damian's invisibility at vN+1, or another read (DA5);
- whether `.npc summon 80830` runs `boss_nazornaAI` on a C++ world and EventAI on a rows world (NZ1, W2);
- the grouped login for One and Two on the card's world, and how Two swings and backs off (sv-arctiras, sv-volkan).

## 7. Notes for the first runs (guesses, said)

- The walk to the Vault Door: the obstruction 5001265 stands 18 yd east of the door (-46.14 155.5) and comes down only at Arc'tiras'
  death ("behind you"). The walkable way to the door from the clear's last hop is not proven offline; if the walk is blocked, the
  Setup's last hop is the spawn nearest the door on the room's side, with the door open (FALLBACK, said), never past it while shut.
- One at level 60 against level-62 bosses: their spells may miss or be resisted; the cards read `start <spell> by <entry>` (the
  cast), never the aura on One, except Backstab's hit (DA6) and NZ8's record.
- Arc'tiras' Frostbolt is triggered and ignores line of sight: One takes it every 3.5 s; heal between reads. His Cause Insanity charms
  Two: Two may hit One for 10 s.
- Damian's vanish: One must face him again after each return (Gouge needs facing); the `gone` read is guarded by `when` (9 F4) and
  the `.gps` behind One reads only the distance.
- Volkan's Blink teleports him to Two: he then fights Two (+300 threat); One pulls him back by damage, or Two holds him to the next
  push. Two's health by `.modify hp`.
- The rat trap: every listed trash spawn within 60 yd is killed (63 spawns, 71 hops); if 231 shows the rats alone fight One, a narrower list is
  a later choice. The release by `.die` per rat keeps One alive; `.aoedamage` (ar17's) is not used.
- sv-guards: a guard's pull by `.damage 1` from a GM-off One may pull its neighbours (trash of other entries); the step reads only
  chat by the guard and `attack start by 60597`; One is healed.
- Nazorna: her Armageddon 20478 is untested on this map; if it kills One before the death step, the Death step re-pulls (said).

## 8. Coverage check (Opus, 2026-11-03)

Board task SV1. An independent inventory of the module (nine registered names, 2312 lines of C++) against `sql/base`: every entry
naming one of the scripts (the seven bosses and Nazorna), the instance's entries (the guards, the rats, the door, the portcullises,
the trap), the summons (the guardians, the lackeys, the rats, the armory) and the objects Arc'tiras touches; against `rows` on
fork/1181dev and the rows spec's section 12.

### 8.1 Every row to its card

Read by a card: W2, W3, AR1-AR17, VD1-VD4, RT1-RT3, RT5-RT8, GD2, BB1-BB6, AS1-AS3, AS5-AS7, AS9, TG1-TG7, DA1-DA10, VK1-VK6,
NZ1-NZ8, Q1, X1, X2 (BB5 and NZ8 recorded, not asserted); TG7 since the review (9). No card: W1, VD5, RT9, AS10, DA11, VK7, T1, T2, T3 (each with its
reason); E: AR18, GD1 (recorded by sv-guards), AS4, AS8; U: VD6, RT4, NZ9.

### 8.2 Rows defects and module defects

Rows defects: D1, D2 and D4, all low, open in the rows spec with their defaults (a core tenths option, a probe step, a core option);
no card sees them. The rows carry the meant behaviour where the C++ is wrong (D5, D6, D8, D14) and copy one C++ bug on purpose (VD3,
the door at the first death: spec section 12); they must follow SV2 item 1 when it is fixed. D11 and D12 wait on 231. Status after
SV2 (21ec9f264): see section 9; the rows follow in sv-rows.

Module defects, the **SV2 list** (a fix on a branch off fork/1181dev 1b94a55c2):
1. `inst:116-119`: `if (NPC_BLACK_BRIDE) bride_killed = true;` and the three like it test constants, so any one of the five deaths
   sets every flag and opens the Vault Door. High. The rows copy it (`rows:238`, `rows:243`, `rows:255`, `rows:293`, `rows:350`).
   Fix: test the dying entry; the rows then open the door only when four slots (or a counter) say so.
2. `inst:72-73`: `if (!IsInCombat()) SetInCombatWithZone()` runs after the core set the combat state (`Creature.cpp:3533-3537`): dead
   code. Low. Fix: delete it, or call `SetInCombatWithZone` unconditionally if the zone pull is meant (a design choice).
3. `dam:13-15`, `dam:43-60`: an evade, or no living player in 80 yd, in a vanish leaves Damian invisible at home until he dies.
   Low-medium. The rows do not copy it (8085417). Fix: Reset sets VISIBILITY_ON and clears the vanish.
4. `arc:52-58`, `arc:106-110`: Frost Nova is added to the spell list at 35 % and never removed: after an evade it fires from the pull
   and a second copy comes at the next 35 %. Medium. The rows do not copy it (9310709). Fix: remove the spell in Reset.
5. **Withdrawn (wrong, section 9 F9).** `dam:61-73`, `vk:166-170` teleport to `GetPointBehindObject`, and that point is
   collision-checked: `src/game/Objects/Object.cpp:1834-1842` calls `GetMap()->GetLosHitPosition(...)` with -0.5 yd, which stops at
   static vmaps and dynamic objects (`src/game/Maps/Map.cpp:3741-3769`). The same lines at 1b94a55c2. Nothing to fix; D6 is none.
6. `tg:113-118`: the death lines are declared and never queued (no JustDied). Cosmetic. Not ported. Fix: a JustDied that says them;
   then the rows and a TG7 clause follow.
7. `vk:147-153`: `list<Player*> targets{1}` holds a null pointer and the bladestorm phase-two branch never runs (Blink is never
   queued after the bladestorm's queue reset); alone, Volkan never blinks. Low. The rows copy the meant part. Fix: an empty list, and
   a decision on phase two.
8. `naz:72-75`, `naz:89-90`: Nazorna has no spawn, her Banish and Portal events are empty, Inferno does no damage (FIXME). Low; a
   design question (spawn her or delete the script).
9. `asz:19-21`, `tg:14-18`: "debug" mana 50000 set in Reset; `asz:23-28`: the lackeys removed by `RemoveFromWorld` (unsafe, no
   despawn). Low. The rows set the mana in the template and despawn the lackeys. Fix: the mana in the template, `DespawnOrUnsummon`.
10. `inst` has no Load / Save: the door and the boss flags are lost when the instance reloads. Medium. The rows' slots are flag 4 =
    TRANSIENT (`rows:480-481`): they are lost on a reload too (corrected in section 9, F15). Fix: save the flags.
11. `arc:123-133`: the obstructions are despawned, not deleted: they respawn after 900 / 300 s and shut the way back. Low. The same
    on both. Fix: despawn for the instance's life.
12. `README.md:30-37`: "Module off" says Damian's and Volkan's fights are lost with no rows; the rows exist for all nine names.
    Doc. Fix: the paragraph.
13. `inst:18`: the unused enum `NPC_HUNGRY_RAT = 93105` names the Shadow Creeper. Cosmetic. Fix: delete it.
14. (Lab round 1, 2026-11-03.) `arc:52-58` sets UNIT_FLAG2 / CANT_ROTATE (flag 536870912) so Arc'tiras never turns, but the core
    turns any non-player caster to its target at a cast: `src/game/Spells/Spell.cpp:3827-3832` calls `SetInFront` and the CANT_ROTATE
    test there covers only the charmed branch. Round 1 read his orientation change (AR2 `turned=yes`). Medium (the design is a
    rooted, unturning boss). The rows have the same flag and the same core, so both worlds. Fix: in the core (honour CANT_ROTATE
    for every caster) or in the module (re-set the orientation after each cast); not fixed here.

Not module defects, said: Arc'tiras' whisper only to a group (`arc:140-155`) is the original's choice (the rows match, 35040); the
Hungry Vault Rats' 350 s despawn and the 60-minute re-arm are the design.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every once-only line `mn 1 mx 1`; the summons `mn 2 mx 2` and `mn 15 mx 15`; every forbid has its window; the doors read before and after; VD3 and TG7 read red on rows today (they can fall); the wire guesses (AR15, AR16, DA5) apply only under `when`, the door reads only under their reply premise (9) |
| 2. GM-set vs played | played: the walks, the pulls, the trap step-ons, the walk through the Vault Door. GM-set: unbind, level, quest, Nazorna's summon, the trash clear, sv-arctiras' four boss kills, the health pushes, the gated kills, One's self `.damage` (DA7), the rats' release, sv-vault-door throughout (FALLBACK marked) |
| 3. places a player cannot reach | no `.go` past a shut door; Arc'tiras' room by the open door (7: a hop on the room's side if the walk is blocked, said) |
| 4. which world | W2 in every Setup (Damian for the trap and the door, Volkan for the guards), W3 recorded; the header names each card's C++ and rows run |
| 5. shortcut kills | gated kills only after the read windows; the death reads (AR14-AR17, BB6, AS9, DA10, VK6, NZ6, VD2-VD4, NZ7) read the death itself |
| 6. anchored windows | `a`, `h1`..`h9`, `e`, `p2`, `d`, `v1`..`v4`, `b`, `l`, `g`, `t`, `t2`, `k`, `d1`..`d6`, `gN`, each set by the act and ending inside its step |
| 7. scaled | nothing scaled; the trap's hour is read as an absence over 6 s (RT8), not waited out |
| 8. what the card does not see | the E and U rows (section 3); the chance lines; the obstructions' respawn; an instance reload |
| 9. console errors | FERR from Setup in every card |
| 10. staleness | `depends` = the module, `rows:Stormwind-Vaults`, `trt:crates/trt/` |

## 9. Review (Opus, SV1 box 2, 2026-11-03)

Read against the rows above, `agent-wiki/gaps-checklist.md`, play like a player, the SV2 fixes on fork/1181dev (1b94a55c2..21ec9f264)
and the sv-rows GO review (`Claude outputs/d6-wip/sv-rows/GO-review.md`, its F1-F3 folded in as F6, F3, F10). Every finding is fixed
in `sv_cards.py` (the cards regenerated) or explained.

### 9.1 Findings

| # | Finding | Status |
|---|---|---|
| F1 | The timed windows (TG2-TG5, DA2-DA4, DA8, DA9, VK2-VK5, NZ3-NZ5) were drawn on the bare timers. Every boss with polls runs a spaced queue (b284 G7, the same on both worlds by construction): one pop per gap, the first one gap after aggro, the earliest-due event first, and a poll whose predicate fails takes the pop too and goes back with Repeat(400). Simulated: Tham'Grarr (gap 4 s) Rain a+12, Fireball a+20, Knock a+24, Ice Block up to ~12 s after its push; Damian (gap 2 s, three polls) Sinister Strike a+16, Gouge a+24, a vanish / Mending / Madness up to ~10 s late; Volkan Blink a+14, Thunder Clap 15-40 s + up to 4 s, Bloodlust up to ~7 s late; Nazorna a single threshold within 6 s, a double within 12 s. | fixed: windows moved; the poll steps hold until the boss's yell (`until trtheard(...)`, up to 20 s) and read from the push to the yell plus a margin; Pull holds 28 / 28 / 48 s |
| F2 | AR12 (no Frost Nova after an evade) was an expected red on C++. | fixed: green on both since e2406b3f2 (SV2 item 4); quote, header and D8 |
| F3 | VD3 said "expected red on both" and read only after the first death, while the text said "shut after three deaths" (GO F2). | fixed: green on C++ since 3f3f4185d, red on rows until sv-rows; a second read k5 after Black Bride and Aszosh die (three of four, still shut), then Tham'Grarr and k6 |
| F4 | The guesses a wrong answer would turn red: every door read (`.gobject info` from where One stands answers only while the grid is loaded, `Chat.cpp:3056-3064`), AR15 / AR16 (the wire's `go-` / `go+`), DA5's `gone 80854`. | fixed: `guard_reads` gives each door read its reply premise (no reply = cannot judge; 10 in sv-rat-trap, 6 in sv-vault-door, 5 in sv-arctiras); AR15 / AR16 each apply only `when` the wire shows another of the death's object changes; DA5's `gone` only `when` `seen 80854` |
| F5 | Aszosh: Drain Life 11700 is a 5 s channel and Mind Blast (1.5 s cast) waits for it; the 3 s windows after a push were short. | fixed: 6.5 s windows (AS6, AS7) |
| F6 | TG7 (the death lines, 643617311, SV2 item 6) had no clause (GO F1). | fixed: Death step, "Defeated by mongrels..." and "Tham, Grarr not feel so good..." d..d+5 `mn 1 mx 1` (broadcast_text 8085268 / 8085269 by 93109 / 93110 on rows; said in JustDied, before the hook, Unit.cpp:1429); red on rows until sv-rows |
| F7 | Damian's vanish read Damian's `.gps` at a fixed time after the push, before the vanish could have popped (F1). | fixed: the step waits for the yell, then `trthp0`, a 4.5 s hold, then `.gps` |
| F8 | Builder note: the AR12 "(death)" label. | explained: not found; AR12 sits in the Again step, labelled so |
| F9 | D6 and SV2 item 5: "the teleport behind a player has no collision check" is wrong. `GetPointBehindObject` calls `GetMap()->GetLosHitPosition(...)` with -0.5 yd (`src/game/Objects/Object.cpp:1834-1842`), static vmaps then dynamic objects (`src/game/Maps/Map.cpp:3741-3769`); the same at 1b94a55c2. | fixed: D6 none, item 5 withdrawn; DA5 / VK2 read the distance only |
| F10 | AR18 (the obstructions stay gone, 604800 since 8e6812843, SV2 item 11) has no read (GO F3): an absence past the old 900 s respawn is a 15-minute wait under the lease. | explained: recorded only (row, card header); the rows carry it in sv-rows |
| F11 | RT2 cited `GridNotifiers.h:1310`. | fixed: `src/game/Maps/GridNotifiers.h:1355-1365` (NearestAlivePlayerCheck) |
| F12 | VD5 (the dead `!IsInCombat()`) was deleted in 91fab7c39; VD6 (Save / Load) came in c14b4e89e. | fixed: VD5 row says deleted; VD6 has no card (no reload under the lease); sv-vault-door title and header |
| F13 | The estimates were short after F1 and F3. | fixed: sv-aszosh 270, sv-thamgrarr 250, sv-damian 540, sv-volkan 500, sv-nazorna 310, sv-vault-door 110 s |
| F14 | Bladestorm 9632 is a channel (attrEx 0x40, durationIndex 105, length not read): VK5's `start 9632 mn 2` in the 6 s after the yell may see one start only. | explained: left as built; the first run settles it (231 note) |
| F15 | VD6 / SV2 item 10 said the rows' slots "carry flag 4": flag 4 is TRANSIENT, the slots are lost on a reload. | fixed: VD6 row and item 10 |

Play like a player (`feedback`: walk, follow, use, click; GM only for player setup or reads): the Setups kill the other bosses by a GM
hop and `.die` (player setup, said in each header), the fights are walked and meleed, the trap is stepped on, the door is walked
through; no `.go` past a shut door. Gaps checklist: 8.3 stands, with question 1 now "VD3 and TG7 on rows" and the guards of F4.

### 9.2 SV2 status (fork/1181dev 21ec9f264)

| Item | Commit | Status | Rows / card |
|---|---|---|---|
| 1 door at the fourth death | 3f3f4185d | fixed | VD3 green on C++, red on rows until sv-rows |
| 2 dead `!IsInCombat()` | 91fab7c39 | fixed (deleted) | VD5 no card |
| 3 Damian's evade mid-vanish | 695868d51 | fixed | DA11 / D5 none |
| 4 Frost Nova after an evade | e2406b3f2 | fixed | AR12 green on both |
| 5 teleport collision | none | withdrawn: wrong (F9) | D6 none |
| 6 Tham'Grarr's death lines | 643617311 | fixed | TG7 green on C++, red on rows until sv-rows |
| 7 Volkan's null target / phase two | a0686ec8e | fixed | VK7 no card (grouped card) |
| 8 Nazorna has no spawn | none | open (a design question) | NZ cards summon her |
| 9 debug mana, `RemoveFromWorld` | b36ef339f | fixed | AS10 / D14 none |
| 10 no Load / Save | c14b4e89e | fixed | VD6 no card; rows TRANSIENT until sv-rows (F15) |
| 11 obstructions respawn | 8e6812843 | fixed (604800) | AR18 recorded only (F10) |
| 12 README "Module off" | 21ec9f264 | fixed | none |
| 13 unused `NPC_HUNGRY_RAT` | 91fab7c39 | fixed | none |
| 14 CANT_ROTATE ignored at a cast (Spell.cpp:3827-3832) | 967e43514 | fixed (SetInFront skipped for CANT_ROTATE; taunt and root still turn him: the card forbids them) | AR2 |
| 15 the killing Backstab does not kill: `dam:88-91` casts the physical 46320 with One's whole health as base points, and armor mitigates it (round 2: 165832 of 174077, One lived on 8245); rows 8085431 the same | 4ee0ee07b (module), sv-rows-r1 (rows customFlags 32) | fixed (armor-blind; crit, absorb, block still apply) | DA6, DA7 (premises) |
| 16 the obstructions' `go-` reaches a still client only when it moves (`despawnForInstance` sends no visibility update) | 0c698110c | fixed (`UpdateObjectVisibility` in JustDied) | AR15, AR16 |
| also | 88c349866 | Ice Block re-armed at every pull | TG5 |
| spaced queue | none | not a defect: the same on both worlds (b284 G7) | F1 |

### 9.3 Expected reds per card

| Card | C++ | Rows before sv-rows | Rows after sv-rows |
|---|---|---|---|
| sv-arctiras | none | none | none |
| sv-vault-door | none | VD3 (k3, k5: the door open after one and three deaths) | none |
| sv-rat-trap | none | none | none |
| sv-guards | none | none | none |
| sv-black-bride | none | none | none |
| sv-aszosh | none | none | none |
| sv-thamgrarr | none | TG7 (the death lines missing) | none |
| sv-damian | none | DA7 (SV2 item 15 rows half, until sv-rows-r1) | none |
| sv-volkan | none | none | none |
| sv-nazorna | none | none | none |

A guarded clause (F4) gives n/a, and a step whose every guarded clause is n/a gives cannot judge; neither is a red.

### 9.4 Lab round 1 (C++, build 21ec9f26, runs i1- / i2-20261103-091939; Opus, 2026-11-03)

| Card | Cause | Class | Fix in the cards |
|---|---|---|---|
| all fights | 16 corpse decorations in the clear lists (never `hp- 0/`; sv-aszosh's 60597 premise all corpses); walkers left alive joined fights | card | corpses out (5.1), walkers last and twice |
| sv-arctiras | Two online through the way in fought the entrance trash and drew two packs; Arc'tiras attacked Two in the Setup; the Evade `.die` left god-mode One at 1 HP; the Two pick never matched (an escaped name past the slot renamer) | card | Two offline until a 30 yd spot after the clear, `.god off` for both, an unescaped pick, premises on each |
| sv-arctiras | AR2 `turned=yes` | module / core (SV2 14) | none: an expected red |
| sv-volkan | `.bot attack Two` ran Two 55 yd off: no player within 40 yd, no blink; the Two pick; VK5's push never landed | card | Two stays at the entrance, never told to attack; pick; push tolerance |
| sv-thamgrarr | Rain of Fire / Fireball / Knock Away at a+11.4 / 23.3 / 32.4 under the lab's 2-4 s client stalls; TG5's second push | lab load + card | wider windows, lines anchored on their cast, push tolerance |
| sv-damian | the 12 yd 3D hop tolerance took the balcony; DA3 Gouge is triggered (no SPELL_START); DA8's push; One's god blocks DA7 / DA9 | card | tolerance 5 yd, the launch read too, push tolerance, `.god off` |
| sv-nazorna | fixed waits too short under lag; the heal's `.modify hp` hit Nazorna (the reply not waited); NZ5's push | card | heard-holds per step, the heal waits for its reply, push tolerance |
| sv-guards | `per_unit` grouped by the attacked (One): 13 guards read as one | card | `per_caster`, `mx` 14 |
| sv-rat-trap | the straight walk onto the trap was blocked after 1.3 yd | card | two legs, a distance premise |
| sv-black-bride, sv-vault-door | passed / as expected | none | regenerated only |

A health push now ends within a quarter of its target (at most 1 point) instead of 5 points above it: round 1's pushes to 4 % and
below stopped at 5-9 % and the threshold never came.

**Lab round 2** (C++, build 91d08a1d, cards 0d896e7c1, runs i1- / i2-20261107-055746; Opus, 2026-11-07). sv-nazorna, sv-aszosh, sv-thamgrarr,
sv-guards passed (not touched); the four reds:

| Card, clause | Cause (evidence) | Class | Fix in the cards |
|---|---|---|---|
| sv-arctiras Setup `far=yes` 0x, `attack start by 93107` at s0+200 | the straight walk east to Two's spot stopped at the Crystallized Human statue 2002049 on his axis (trt.log 05:03:54Z `walk 30.0 yd -> walked 17.0 yd, blocked at X -83.1 Y 150.6`; wire `go+ 2002049 ... at -82.1 150.1`, a passive doodad with a hull): lua `twospot d=17 far=no`, Two summoned there (`go+ 179944 at -83.1 150.6` 06:04:03) and pulled Arc'tiras 3 s later (06:04:06) | card | `ARC_EAST_LEGS`: two legs round the statue's north side (5 yd off it), then the walk to the spot with a marked `.go xyz` fallback past 3 yd (`two_legs` / `two_hop` of `boss_setup`) |
| sv-arctiras Pull AR4 whisper 0x | the whisper is in `Aggro`: it came at the Setup's pull (WoWChatLog 06:04:06.313), not at One's (Arc'tiras in combat with Two since 06:04:06; One's pull at 06:04:34 was no new aggro) | card (from the Setup) | a step premise of its own: `fresh=yes` (he is out of combat at `pf`, before `p`), so a Setup pull leaves the Pull cannot judge, never red |
| sv-arctiras Destabilize AR2 `turned=no` 0x | `pose2 moved=no turned=yes` (lua 06:05:30) | module / core (SV2 item 14) | none: an expected red |
| sv-arctiras Death eyes (fog) | the walk east for the shot stopped at the same statue (trt.log 05:06:26Z `walk 45.2 yd -> walked 14.1 yd, blocked at X -83.1 Y 150.6`): the shot is 37 yd from the passage, in the ShadowfangFog emitter 2004361 | card | the same two legs before the walk to -52 150 |
| sv-damian Again DA7 `dead=1` 0x | the Backstab landed (wire 06:05:59.388 `spell 46320 by 80854 hit on player`) and took 165832 of 174077 (95.3 %): One lived on 8245. `dam:88-91` casts 46320 with the target's whole health as base points; 46320 is physical and armor mitigates it. Rows 8085431 cast the same spell for 100 % of the health | module (SV2 item 15), both worlds | the Backstab's landing is a clause of its own (green); `dead=1` keeps the SHEET's "kills" as an expected red on both worlds |
| sv-volkan Bladestorm VK5 `start 9632` 1x of 2 | 9632 is a 9 s channel (attrEx 0x40, durationIndex 105 = 9000 ms in SpellDuration.dbc): one start 06:07:03.298, the aura on him (9633 every 3 s) until the kill 06:07:11.154, so the 0.4 s recast comes 9.0-9.4 s after the start, past the window's yell+6 (F14 settled) | card | a start to yell+6 (`mn 1`), the recast `mn 2` to yell+12 (`h4r`), and a premise that he lives to it |
| sv-rat-trap Release RT7 `hp- 93106 0/` 0x, no `GO State: 0` | the `.die` loop said no `.die` (lua `rats` 06:06:41, the reads 06:06:48): its free tick picked by TargetNearestEnemy, and the rat is a Critter (creature_template 93106 type 8), which TAB never picks; its one pick was Damian (trt.log 05:06:41Z `target: guid ... rank 1`, 0xf130013bd627341d). The rats lived to 06:07:40; the portcullises read open only in Again, when One stood 8 yd off (`inst:268`: no player within 5 yd opens them too) | card | the free tick picks by name (`TargetByName('Hungry Vault Rat', true)`; a dead rat leaves no corpse, TEMPSUMMON_TIMED_OR_CORPSE_DESPAWN `inst:258`), 60 ticks |

**Rejudge** (no new run): the recorded runs judged by the fixed cards with trt's `rejudge_a_recorded_run_into_a_new_verdict_md` (trt
b8b12494, `TRT_REJUDGE_MD`, run folders copied, the run's slot names put into the card copy as trt's renamer does; the old cards
reproduce the lab’s verdicts exactly). sv-arctiras: PASSED 4 / FAILED 1 (Destabilize: AR2, red-expected) / cannot judge 3 (Setup: `far=yes`;
Pull: the mark `pf` is not in the run, and the evidence says he was pulled in the Setup; Death: the eyes, the shot in the fog). sv-damian:
FAILED 1 (Again: DA7 `dead=1`, red-expected, SV2 item 15; the new Backstab clause green). sv-volkan: PASSED 5 / cannot judge 1 (VK5's
start green; the recast and its premise not judged: the mark `h4r` is not in the run, which killed him 7.9 s into the 9 s channel).
sv-rat-trap: cannot judge 1 (Release: no rat died in the run; the fixed loop has no evidence until a run). A third round needs
sv-arctiras, sv-volkan and sv-rat-trap (sv-damian only for DA7, which stays red until SV2 item 15 is decided).

**Lab round 3** (C++, build 677e44c2, cards 9d5e360f9, runs i1-20261107-070738; Opus, 2026-11-07). The last C++ round; four reds:

| Card, clause | Cause (evidence) | Class | Fix in the cards |
|---|---|---|---|
| sv-arctiras Pull AR7 `start 12888 by 93107` 0x in a+15..a+18 | `GenericSpellMob` counts the 16 s timer only while he has a victim, so it runs from his aggro, not from the first hit (`a`, the first `hp- 93107`): wire `target 93107 -> player` 07:14:51.100, `start 12888 by 93107` 07:15:07.120 (aggro + 16.0 s), the first hit 07:14:54.162 (the cast at a+13.0). Rows 9310705 is the same 16 s in-combat timer | card | anchored on `target 93107 -> player` (sent on both worlds; the rows script turns melee off, so no `attack start` there), +15..+18 |
| sv-arctiras Chime AR9 `attack start by 60612` 0x | the guardians are summoned straight into combat (`arc:93-98`, `SetInCombatWithZone`): the `attack start` goes before the client has the unit; the wire shows `seen` + `target 60612 -> player` 07:15:19.005, `start 12548 by 60612` 07:15:20.220, a swing 07:15:20.998. Rounds 1-2 had an `attack start` only at a change of target | card | any of a swing, a Frost Shock 12548 or an `attack start`, h1..h1x |
| sv-arctiras Death AR15 `go- 2004982` 0x within d+14 | `JustDied` despawns the right guids (wire 0x4c5031 = 5001265), but `GameObject::Despawn` (`GameObject.cpp:2603-2627`) sends no visibility update: the `go-` came at 07:16:43.771 = d+14.8 s, on One's walk east (round 2: d+12.8 s, at the walk's end) | card (core trait, SV2 note) | AR15 / AR16 read from d to the shot (`obstructions_gone`) |
| sv-rat-trap Setup premise 9 distinct `hp- 93105 0/` (8) | the missing creeper is 2568933 (22.85 68.03). A lab stall (wire silent 07:10:19.17-26.71) and trt.log 06:10:23.464 `the teleport said 3.6 s ago never began`: One stayed at 2568926 (52.96 122.08), the name pick took creeper 2568925 10.4 yd off (inside the 11.1 yd gate), `.die` killed it 07:10:26.792; its own hop later found it dead, 2568933 lived. Round 2 killed 2568933 by a normal hop; rounds 1-2 saw all 9 | flaky (lab stall) + card | the clear's arrival read (5.1): `.gps` after each still spawn's hop, a second hop past 3 yd; `KILL_SEC` 6 -> 7 for the est. |

**Rejudge** (no new run, trt 9e9e54a2, the round-3 run folders copied): sv-arctiras PASSED 7 / FAILED 0 / cannot judge 1 (Death:
the eyes); it was PASSED 5 / FAILED 3. sv-rat-trap PASSED 4 / cannot judge 1, unchanged: the arrival read is new actions and needs a
run (the rows round). The clear change touches all eight cards with a clear (about 1-2 s more per still spawn).

## Mechanic count

94 rows: M 87, E 4 (AR18, GD1, AS4, AS8), U 3 (VD6, RT4, NZ9) (W1-W3, AR1-AR18, VD1-VD6, RT1-RT9, GD1-GD2, BB1-BB6, AS1-AS10,
TG1-TG7, DA1-DA11, VK1-VK7, NZ1-NZ9, T1-T3, Q1, X1-X2). 78 M read by a card (two recorded, not asserted: BB5, NZ8), 10 M with no card
(W1, VD5, RT9, AS10, DA11, VK7, T1, T2, T3). D: 15 (D1-D15; rows defects D1, D2, D4; module wrong at 1b94a55c2 D5, D8, D14, all
fixed in SV2; open D11, D12; accepted D3, D7; none D6 (9 F9), D9, D10, D13, D15). SV2: 15 items (12 fixed or withdrawn, 3 open; 9). Rows: `rows` and `rst` exist on fork/1181dev. Cards: 10 (sv-arctiras,
sv-black-bride, sv-aszosh, sv-thamgrarr, sv-damian, sv-volkan, sv-nazorna, sv-rat-trap, sv-vault-door, sv-guards), none built.
Expected reds (section 9): AR2 on both worlds (SV2 item 14); DA7 `dead=1` on both worlds (SV2 item 15); VD3 and TG7 on rows until sv-rows. Old cards a16, ar17 rewritten; a16i3, b88 removed; all four retired by `sv_cards.py`.
