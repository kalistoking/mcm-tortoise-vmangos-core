# Blackrock Spire (map 229): the audit sheet

Opus 5.5, 2026-11-07 (board BS1, EPIC10.21). Same structure as `test-cases/Stormwind-Vaults/SHEET.md` and
`test-cases/Scholomance/SHEET.md`. the owner’s rule of 2026-11-01: a dungeon is covered by its module, every boss, event, scripted
NPC and object; measure the C++ first, then make the rows identical. Row ids (RM3, EM14, ST10 ...) are cited in the quotes of the
cards to be generated; D-numbers are the parity differences of section 1.21. It covers the whole module
`modules/mod-blackrock-spire` (21 registered names from 12 `AddSC`): the seven rooms of the Blackhand Summoners and Veterans with their
runes and the Emberseer In door; the UBRS door with the Seal of Ascension and its six braziers; Pyroguard Emberseer, the Blackrock Altar
and the Blackhand Incarcerators; the stadium (Nefarius, Rend, the seven waves, the spectators, Gyth); the rookery (Father Flame, the
Hatchers, Solakar Flamewreath); the Rookery Egg against the Eggscilloscope; Urok Doomhowl's challenge (the Tribute Pile, the banner, the
ogres); Halycon with Gizrul; Highlord Omokk; Overlord Wyrmthalak; Quartermaster Zigris; Shadow Hunter Vosh'gajin; Warmaster Voone; The
Beast with its hall trigger; Bannok Grimaxe's roll; the dead `boss_mother_smolderweb.cpp`; and Lord Victor Nefarius's UBRS AI, which
lives in another module; with them the base data those lean on (the trash, the base bosses, the way in).

**Count:** 145 mechanic rows: M 123, E 13, U 9 (114 M read by a card, NE1 recorded). **Cards: 17** (bs-rooms, bs-ubrs-door, bs-emberseer,
bs-stadium, bs-stadium-fail, bs-stadium-gyth-fail, bs-rookery, bs-rookery-away, bs-rookery-egg, bs-urok, bs-halycon, bs-omokk, bs-wyrmthalak, bs-zigris,
bs-voshgajin, bs-voone, bs-beast), none built. **Rows:** the whole module **exists** as rows on fork/1181dev
(`sql/d6/blackrock_spire_as_rows.sql`, 933 lines) for all 21 names; they need the b284 core (`instance_data_slot`,
`gameobject_spawn_state`, conditions 62 / 63, `areatrigger_generic_script`). **D: 19** (rows defects 2: medium 1, low 1; module wrong
2; open 1; accepted 6; none 8). **Module defects (BS2): 21 items** (high 1, medium 3, low 15, trivial 1, doc 1).

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (literal, for the lab) and lab questions (for the lab). Sources:

- **C++** = `modules/mod-blackrock-spire/` on fork/1181dev 830e5344d (read by `git show fork/1181dev:<path>`; this worktree is
  tc/bs1-sheet off fork tc/cards-new-way 128be18ad, whose `src` differs; the module's last change is 946f41087 of 2026-11-02), 3438
  lines of C++: `ldr` = `src/mod_blackrock_spire_loader.cpp` (44 lines: conf `mod-blackrock-spire.Enable`, default true (`ldr:26`);
  startup line "[mod-blackrock-spire] Blackrock Spire's scripts registered from the module" (`ldr:43`) or "[mod-blackrock-spire]
  disabled by mod-blackrock-spire.Enable -- no script registered" (`ldr:28`); the twelve `AddSC` `ldr:31-42`); `h` =
  `src/blackrock_spire.h` (179: the data types `h:17-24`, the NPC ids `h:26-45`, the GO ids `h:46-84`); `inst` =
  `src/instance_blackrock_spire.cpp` (1012: the trigger ids `inst:36-37`, the spectators `inst:79-126`, the waves `inst:129-138`, the
  dialogue `inst:140-153`, the constructor `inst:155-204`, `OnObjectCreate` `inst:215-336`, `OnCreatureCreate` `inst:338-387`,
  `SetData` `inst:389-484`, `OnCreatureDeath` `inst:486-529`, `OnCreatureEvade` `inst:531-547`, `JustDidDialogueStep` `inst:562-616`,
  `DoSendNextStadiumWave` `inst:628-692`, `Update` `inst:699-795`, `SetData64` (the runes) `inst:797-819`, `Load` `inst:821-841`,
  `DoSortRoomEventMobs` `inst:885-911`, the trigger script `inst:918-953`, `go_father_flame` `inst:955-968`, `at_ubrs_the_beast`
  `inst:975-986`, the registrations `inst:988-1010`); `emb` = `src/boss_pyroguard_emberseer.cpp` (455); `tra` = `src/ubrs_trash.cpp`
  (227); `hal` = `src/boss_halycon.cpp` (104); `omo` = `src/boss_highlord_omokk.cpp` (151); `wyr` = `src/boss_overlord_wyrmthalak.cpp`
  (167); `zig` = `src/boss_quartermaster_zigris.cpp` (104); `vos` = `src/boss_shadow_hunter_voshgajin.cpp` (117); `bst` =
  `src/boss_the_beast.cpp` (172); `voo` = `src/boss_warmaster_voone.cpp` (163); `uro` = `src/boss_urok.cpp` (393); `egg` =
  `src/blackrock_spire_rookery_egg.cpp` (41); `smo` = `src/boss_mother_smolderweb.cpp` (109, compiled, not in the loader); README (42
  lines), `conf/mod-blackrock-spire.conf.dist` (12). Outside the module: `nef` =
  `modules/mod-blackwing-lair/src/boss_victor_nefarius.cpp` (`nef:631-638`: on map 469 the BWL AI, elsewhere UNIT_FLAG_NOT_SELECTABLE
  and `NullCreatureAI`). The patch `docs/patches/audit-20e/H3-blackrock-spire-emberseer-summoners.patch` (emb, the altar's users) is
  **not applied** on 1181dev.
- **rows** = fork/1181dev 830e5344d, `rows` = `sql/d6/blackrock_spire_as_rows.sql` (933 lines; header `rows:1-38`, its deliberate
  differences `rows:10-38`; `ai_name` updates `rows:39-52`; conditions `rows:57-173`; broadcast 229101-229103 `rows:175-181`;
  `creature_ai_events` `rows:203-293`; `creature_ai_scripts` `rows:296-444`; `generic_scripts` `rows:447-793` (Gizrul 450-451, the
  Summoner 452-459, the liberation 460-472, the rooms 476-526, the UBRS door 527-536, the Beast 537-539, the rookery 540-563, the
  stadium 564-735, Urok 736-792, the cage 793); `gameobject_scripts` Father Flame 399066 `rows:795-799`; `event_scripts` 4884 / 4777
  `rows:801-809`; `areatrigger_generic_script` `rows:811-833`; `spell_script_target` 16452 `rows:835-839`;
  `gameobject_use_generic_script` 175584 `rows:841-845`; `event_scripts` 4845 `rows:848-852`; `spell_template` 15748 / 16028
  `rows:854-855`; `gameobject_spawn_state` `rows:857-879`; `instance_data_slot` map 229 `rows:882-932`). The restore is
  `sql/d6/blackrock_spire_restore.sql`.
- **Core** (fork/1181dev): `CreatureAISelector.cpp` (a script found by name first, then `ai_name`); `CreatureEventAI.cpp:1110-1135`
  (Reset), `:1281-1324` (EnterCombat re-arms the non-repeatable events), `:1703` (the spell list runs under EventAI too);
  `Creature.cpp:790-791` (the spell list from the template's `spell_list_id`); `MiscHandler.cpp:799` (a trigger's C++ script) and
  `:804` (`StartAreaTriggerGenericScripts`); `ScriptMgr.cpp:3867-3881` and `ScriptMgr.h:2897-2898` (`areatrigger_generic_script`
  flags: 0x1 alive only, 0x2 not a GM); `WaypointManager.cpp:257-320` (`creature_movement_special`).
- **Same on both sides** (`sql/base` on fork/1181dev, parsed offline): `map_template` 229 (script `instance_blackrock_spire`);
  `areatrigger_teleport` 1468 "Blackrock Spire - Entrance" (level 45) to 78.3534 -226.841 49.7662, 1470 the way out; the triggers of
  map 229 (2026 at 153.76 -419.83 110.47 r 20, 2046 at 102.43 -319.17 65.46 r 10, 2066 at 75.26 -547.68 110.93 r 30, 3726 the BWL
  entrance); `creature_template` and `creature` of the module's entries and of the base units (1.1); `gameobject` of the doors, runes,
  braziers, the altar, Father Flame, the eggs, the Tribute Pile (1.2).
- **Old cards** = the 25 `card.toml` under `test-cases/Blackrock-Spire/` (read; section 2).

World convention: ONE card per boss or event, the same file run on a C++ world (i1 / i2 / w2: mod-blackrock-spire
loaded) and on a rows world (i3 / w1: the module not loaded, `rows` applied, the b284 core). The world picks the mode; the card neither
cleans nor switches it: no `module load/unload`, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` / `i3` twin, no
`.event`. The C++ is the reference unless proven wrong (A16); a red rows run beside a green C++ run is a rows defect (section 8.2).
Where the C++ is proven wrong the card is written to the meant behaviour and the expected reds are listed (section 5). A premise
failure is "nelze posoudit", not red. Every card lists both of its runs (green once on a C++ world and once on a rows world).
The rows header still says "mod-blackrock-spire is the switch ... `module unload`" (`rows:5-8`): stale since (a doc
defect, 8.2); no card unloads.

**World proof.** One read in every Setup, W2: `.npc aiinfo` at the card's module unit, its `AIName: ` reply waited for. A C++ world
shows the module's class (`boss_halyconAI`, `boss_highlordomokkAI`, `boss_overlordwyrmthalakAI`, `boss_quatermasterzigrisAI`,
`boss_shadowvoshAI`, `boss_thebeastAI`, `boss_warmastervooneAI`, `npc_blackhand_summonerAI`, `npc_blackhand_veteranAI`,
`boss_pyroguard_emberseerAI`, `npc_geolier_main_noireAI`, `npc_urok_enforcerAI`, `npc_urok_ogre_magusAI`; the exact spelling of each
recorded by the first C++ run, a guess here), a rows world `CreatureEventAI`. Cards whose module unit is summoned later read W2 at a
standing unit of the same module: bs-stadium, bs-stadium-fail and bs-stadium-gyth-fail at a Blackhand Veteran of the trash list before its `.die`;
bs-rookery, bs-rookery-away and bs-rookery-egg at the nearest Blackhand Summoner or Veteran; bs-urok at a Veteran on the way (the
ogres come only with the challenge); bs-ubrs-door and bs-rooms at a Summoner. W3 (the AI name) is recorded in
the same reply.

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes or an event / a chance, **U** unobservable
(the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.
Marks: `a` the pull (One's first swing), `h1`, `h2` ... the health pushes, `e` an evade, `p2` a second pull, `d` a death, `s` the use /
crossing, `r1`..`r7` the room kills, `w1`..`w7` the waves, `g` Gyth in, `k1`..`k8` the ogre deaths, `x` the logout / release; others
named in 5.1.

## 1. Inventory

### 1.1 Units (map 229, `sql/base`)

| Entry | Name | Script / AI on a C++ world | On a rows world | Spawns | Notes |
|---|---|---|---|---|---|
| 9816 | Pyroguard Emberseer | `boss_pyroguard_emberseer` (`emb`) | EventAI 981601-981605, 981611-981613 | 1 (40453 at 144.4 -258.0 96.4) | caged by the incarcerators |
| 10316 | Blackhand Incarcerator | `npc_geolier_main_noire` (`emb:339-429`) | EventAI 1031601-1031603, 1031611-1031614, 1031604 | 7 | flee below 15 % |
| 9818 | Blackhand Summoner | `npc_blackhand_summoner` (`tra`) | EventAI 981801-981803, 981811 | 14 | the rooms |
| 9819 | Blackhand Veteran | `npc_blackhand_veteran` (`tra`) | EventAI 981921-981924, 981911 | 34 | the rooms; the stadium's spectators |
| 10317 | Blackhand Elite | base | base | (spawns) | two of the twelve spectators (`inst:79-83`) |
| 10220 | Halycon | `boss_halycon` (`hal`) | EventAI 1022001-1022011 | 1 (40245 at -193.9 -338.1 64.5) | Gizrul at her death |
| 10268 | Gizrul the Slavener | base EventAI (Frenzy 1026801) | the same | summoned | |
| 9196 | Highlord Omokk | `boss_highlordomokk` (`omo`) | EventAI 919601-919606 | 1 | |
| 9568 | Overlord Wyrmthalak | `boss_overlordwyrmthalak` (`wyr`) | EventAI 956801-956811 | 1 | adds 9216, 9268 below half |
| 9736 | Quartermaster Zigris | `quartermaster_zigris` (`zig`) | EventAI 973601-973602 | 1 (45749, a walker) | |
| 9236 | Shadow Hunter Vosh'gajin | `boss_shadowvosh` (`vos`) | EventAI 923601-923603 | 1 | |
| 9237 | Warmaster Voone | `boss_warmastervoone` (`voo`) | EventAI 923701-923714 | 1 | his axes |
| 10430 | The Beast | `boss_thebeast` (`bst`) | EventAI 1043001-1043024 | 1 (42613 at 125.0 -570.1 107.0) | trigger 2066 |
| 10584 | Urok Doomhowl | base (Strike 1058401) | the same | summoned | the eighth death |
| 10601 | Urok Enforcer | `npc_urok_enforcer` (`uro:292-314`) | EventAI 1060111-1060114 | summoned | |
| 10602 | Urok Ogre Magus | `npc_urok_ogre_magus` (`uro:319-332`, spell list 106020) | EventAI 1060211-1060214, **spell list 0** (`rows:52`) | summoned | D16 |
| 10162 | Lord Victor Nefarius | `boss_victor_nefarius` of **mod-blackwing-lair** (`nef:631-638`) | the same (the rows leave 10162 alone) | 1 (41877 at 163.2 -444.2 122.1) | NE1 |
| 10429 | Warchief Rend Blackhand | base EventAI (1042901 enrage at 20 %, 1042902 Winter Veil) + the instance's dialogue | base + rows deaths 1042911 / 1042912 | 1 (41809 at 159.3 -443.6 122.1, unit_flags 832) | |
| 10339 | Gyth | base EventAI (1033901 50 %, 1033902 Rend below 20 %, 1033903, 1033904) | base, 1033901 rewritten (`rows:286`) + 1033911 / 1033912 | summoned | |
| 10442 / 10447 / 10742 | Chromatic Whelp / Chromatic Dragonspawn / Blackhand Dragon Handler | base (10742 Mend Dragon 1074201) | EventAI 1044211-14, 1044711-14, 1074211-14 | summoned | the waves |
| 10683 / 10258 / 10264 | Rookery Hatcher / Rookery Guardian / Solakar Flamewreath | base (10683 a spell list, 10258 Sunder 1025802, 10264 yell 1026402) | the same | summoned / spawned | the rookery |
| 10363 | General Drakkisath | base (spell list 103630) | the same | 1 (40153 at 34.8 -285.3 111.1) | Father Flame's premise |
| 9596 | Bannok Grimaxe | base `generic_spell_ai`; the instance picks his spawn (`inst:372-385`) | rows roll 925911 (`rows:269`) | 3 candidate guids (44020, 43764, 44327) | 5 % |
| 10596 | Mother Smolderweb | base EventAI (spell list 105960, 1059603) | the same | 1 | `smo` never registered |
| 9718, 10376, 10509, 10899, 9217-9219, 16042 / 16080 / 16044 / 16048, 10299, 10257, 10740, 10799, 15560, 10814, 10762, trash | the base bosses, Valthalak, Vaelan, the vendors, the trash | base | the same | | T1-T4 |

### 1.2 Objects, quests

| Guid | Object | Where | State | C++ | Rows |
|---|---|---|---|---|---|
| 260283 | Emberseer In 175244 | 216.0 -286.2 76.9 | 1 shut | opens at ROOM DONE (`inst:393-397`), at load (`inst:222-226`) | `rows:476-526`, spawn state `rows:857-879` |
| 200001-200007 | the room runes 175194-175200 (R7, R3, R6, R1, R5, R2, R4) | the seven rooms (192.7 -258.4 76.9 ... 124.7 -298.1) | 0 | toggled per room cleared (`inst:797-819`) | `rows:476-526` |
| 82597 | Dragonspine Door 164725 (the UBRS door) | 126.9 -319.1 70.9 | 1 | opens 11 s after the Seal (`inst:711-744`), at load (`inst:278-312`) | `rows:527-536`, spawn state |
| 397168-397174 | the braziers 175528-175533 | by the door | | lit in pairs at 2, 5, 8 s (`inst:711-744`) | `rows:527-536` |
| 232790 | Blackrock Altar 175706 | 143.0 -280.9 91.6 | type 18, 3 users, spell 16533 | the incarcerators at its users (`emb:141-164`) | event 4884 `rows:801-809` |
| 261637 | Emberseer Out 175153 | 113.8 -258.8 91.5 | 1 | opens at his death (`inst:398-414`) | spawn state, 981604 `rows:256` |
| 397203, 397208-397220 | Emberseer runes 175187, 175267-175272 | his hall | | toggled at the liberation and at his death (`emb:185-198`, `inst:405-411`) | `rows:460-472` |
| none | Emberseer combat door 175705 | no spawn | | toggled at IN_PROGRESS / FAIL (`inst:398-404`): nothing to see | none |
| none | Gyth entry door 164726 | no spawn | | toggled at every stadium change (`inst:418-449`): nothing to see | none |
| 258803 | Gyth combat door 175185 | 195.3 -420.2 110.9 | | toggled per wave (`inst:658`) | `rows:564-735` |
| 258805 | Gyth exit door 175186 | 108.1 -420.4 110.9 | | opens at DONE (`inst:418-449`), at load (`inst:241-245`) | spawn state |
| 399066 | Father Flame 175245 | 76.9 -330.6 91.5 | | `go_father_flame` (`inst:955-968`) | `gameobject_scripts` 399066 `rows:795-799` |
| (94 spawns) | Rookery Egg 175124 | the rookery | trap 16474 | frozen by 15748 / 16028 (`egg:10-26`) | `spell_template` `rows:854-855` |
| 99791, 324139 | Urok's Tribute Pile 175621 | -13.8 -394.2 48.6 | | the challenge's start (event 4777, `uro:338-360`) | event 4777 `rows:801-809` |
| summoned | Challenge to Urok 175584 (data3 trap 175589), the circles 175571 | the pile | | `go_urok_challenge` (`uro:31-196`) | `rows:736-792`, `rows:841-845` |
| item 12344 | Seal of Ascension | | | the door's key at 2046 (`inst:925-933`) | condition 229228 `rows:82` |
| item 12533 | Roughshod Pike | | | the reagent of 16447 | the same |
| item 12144 | Eggscilloscope | | | casts 15748 / 16028 | the same |

### 1.3 The way in

`areatrigger_teleport` 1468 puts a player of level 45+ at 78.35 -226.84 49.77 (map 229), the LBRS hall. UBRS lies behind the
Dragonspine Door 164725, opened by the trigger 2046 (102.43 -319.17 65.46, r 10) when a player holding the Seal of Ascension crosses
(UD1); Emberseer's hall behind the Emberseer In door (the rooms, RM3); the stadium behind Emberseer Out (EM12). A card that starts
behind a shut door uses `.go xyz` only up to the last open door and walks the rest (no `.go` past a shut door); where its Setup must
open a door it plays the opening (bs-emberseer, bs-stadium) or names a FALLBACK.

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the startup line names the module's state | `ldr:28` / `ldr:43` | no line (the module is not loaded) | none: a log read for the lab (6.8) | M | = by design | none |
| W2 | the module at the card's unit | `.npc aiinfo`: the class (world proof) | `(...CreatureEventAI)` | pick the unit by name, `.npc aiinfo`, `wait_for` the reply 20 s; either class is the premise, the class names the world | M | by world | all 17 |
| W3 | the AI name the same reply records | `AIName:  - ` on a restored world, `EventAI` where `rows` rides along | `AIName: EventAI` | the same reply, recorded | M | = / by world | all 17 |

### 1.5 The seven rooms, "RM"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RM1 | the first alive non-GM player across 2046 sorts the Summoners and Veterans within 10 yd of a rune into its room; ROOM IN_PROGRESS | `inst:918-923`, `inst:885-911` (only if NOT_STARTED) | 2046 → 2290081 (flags 3) `rows:811-815`, `rows:476-526`, slots 21-27 | read through RM2 / RM3 (the sort itself is not visible) | M | D9 | bs-rooms |
| RM2 | a room's last sorted mob dead: its rune toggles | `inst:797-819`, `tra:56-60`, `tra:151-155` | 981811 / 981911 `rows:267-268`, `rows:476-526` | the room's rune `GO State` before r1 and at rN+3 | M | = | bs-rooms |
| RM3 | all seven rooms cleared: ROOM DONE, Emberseer In 175244 opens | `inst:393-397` | `rows:476-526` (the door under the seven slots) | 175244 `GO State` 1 before r7, 0 at r7+3 | M | = | bs-rooms |
| RM4 | a room not cleared keeps the door shut (six of seven) | `inst:393-397` | the same | 175244 `GO State` 1 at r6+5 | M | = | bs-rooms |
| RM5 | a GM or a dead player crossing 2046 sorts nothing | `inst:920` | flags 3 (0x1 alive, 0x2 not GM, `ScriptMgr.h:2897-2898`) | GM-on crossing first, then a room killed: its rune stays (r1+3) | M | = | bs-rooms |
| RM6 | a mob pulled out of its 10 yd before the crossing is in no room | `inst:885-911` | slots per room (`rows:20-22`) | none: needs a pull before the crossing | E | D9 | none |
| RM7 | ROOM DONE saved: at load the door is open | `inst:222-226`, `inst:821-841` | slots 0-6 saved (`rows:22-23`), spawn state | none: an instance reload | U | = | none |

### 1.6 The UBRS door, "UD"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| UD1 | an alive non-GM player with the Seal of Ascension 12344 across 2046: the door event starts | `inst:925-933` | 2290017 under 229404 (12344 AND 3705, `rows:83`), flags 3 `rows:817-821` | `.additem 12344`; walk across at s | M | = | bs-ubrs-door |
| UD2 | braziers 1-2 at 2 s, 3-4 at 5 s, 5-6 at 8 s, the door 164725 at 11 s | `inst:453-457`, `inst:711-744` | `rows:527-536` | the wire's state changes: the first pair `go~ 175528 state 1 -> 0` (b), 175530 at b+2..b+4, 175532 at b+5..b+7, the door `go~ 164725 state 1 -> 0` at b+8..b+10 and not before b+7.5 (r201: b+3.0, b+6.1, b+9.1) | M | = | bs-ubrs-door |
| UD3 | without the Seal nothing opens | `inst:925` | 229404 false | crossing without 12344 (s0): 164725 `GO State` 1 at s0+14 | M | = | bs-ubrs-door |
| UD4 | a GM with the Seal opens nothing | `inst:920` | flags 0x2 | GM-on crossing with 12344 (s1): 164725 1 at s1+14 | M | = | bs-ubrs-door |
| UD5 | a second crossing after DONE does nothing | `inst:928` (only if not DONE) | 229404 (the door shut) | cross again at s2: no brazier change s2..s2+12 | M | = | bs-ubrs-door |
| UD6 | DONE saved: at load the door and braziers are open | `inst:278-312` | spawn state `rows:857-879` | none: an instance reload | U | = | none |

### 1.7 Blackhand Summoner (9818) and Veteran (9819), "BH"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BH1 | Summoner: Fireball at 7 s, then every 6 s at a random target | `tra:39-43`, `tra:94-95` | 981802 `rows:246` | `start <Fireball> by 9818` 6..9 s after the summon's hit (either summon: the self-hit `by 9818 hit on 9818`), then 8..11 s after the first Fireball's start (r2: his timers stop while he casts the 5 s summon and the 3 s Fireball, so a+7 / a+13 became a+12 / a+21) | M | = | bs-rooms |
| BH2 | Summoner: Frost Nova at 10 s when the victim is within 10 yd, then 6 s | `tra:104-105` | 981803 under 229010 `rows:61`, `rows:247` | `start <Frost Nova> by 9818` 5..8 s after the first Fireball's start (his timer: 7 s before it, 3 s after its 3 s cast; a resisted Fireball writes no hit; One in melee; r2: +5.97, a+18) | M | = | bs-rooms |
| BH3 | Summoner: at once, then every 15 s, a Dreadweaver or a Veteran (50/50) with its text | `tra:73-84` | 981801 `rows:245` (the timer re-arms whether the cast took, `rows:13-14`) | `seen` Veteran + Dreadweaver near him +1 at a..a+4, +1 at a+24..a+30 (r2: a+25.9, after the cast freeze); the say `mn 1` per summon | M | D8 | bs-rooms |
| BH4 | the Summoner's death counts his room | `tra:56-60` | 981811 `rows:267` | read through RM2 | M | = | bs-rooms |
| BH5 | Veteran: Shield Charge 8-14 s | `tra:174-175` | 981921 (at the pull) / 981922 `rows:248-249` | none solo (r2: Shield Charge 15749 has range index 95, 8-25 yd, and its timer starts at 0 then urand(8000, 14000); it never fires in melee, and the card's One is in melee; needs a One at 8-25 yd) | E | = | none |
| BH6 | Veteran: Shield Bash at a casting attacker every 10 s | `tra:186-187` | 981923, at his casting victim, one time in four (`rows:13`, `rows:250`) | none solo: One does not cast at him | E | D7 | none |
| BH7 | Veteran: Strike at 5 s, then 6 s | `tra:133-137`, `tra:196-197` | 981924 `rows:251` | `start <Strike> by 9819` a+4..a+7 `mn 1` | M | = | bs-rooms |
| BH8 | the Veteran's death counts his room | `tra:151-155` | 981911 `rows:268` | read through RM2 | M | = | bs-rooms |
| BH9 | the Veteran's base EventAI (981901-981904, flee at 15 %) never runs | the script name wins | taken away (`rows:10-12`) | push to 12 % (h1): no flee emote h1..h1x `mx 0`, with a GM `.gps` reply as the chat's liveness line, and `melee by 9819 on player` `mn 1` in the same window | M | = | bs-rooms |

### 1.8 Pyroguard Emberseer (9816), the altar and the incarcerators, "EM"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| EM1 | at reset the incarcerators within 35 yd channel 15281 at him (the cage) | `emb:88-106`, `emb:385-393` | 1031603 under 229100 `rows:62`, `rows:262`, the cage 2290079 `rows:793` | `.list auras` at 9816 in Setup: the cage aura present | M | = | bs-emberseer |
| EM2 | caged he cannot be attacked or pulled | `emb:216-232` | caged at spawn and evade, 981601 / 981602 `rows:252-253` | One's swing at him in Setup (p0): no `attack start by 9816` p0..p0+5 | M | = | bs-emberseer |
| EM3 | the altar's use (3 users, 16533): the incarcerators stop channelling and attack a random user (SPECIAL) | `emb:141-164`, event 4884 | event 4884 → 2290004 `rows:801-809` (K1, `rows:16-17`) | One, Two, Three use at s: `attack start by 10316 on ` s..s+5 `mn 1` | M | = | bs-emberseer |
| EM4 | an altar with no user list (empty `m_summoners`): `end()` dereferenced | `emb:156-159` | none if the altar has none (`rows:17`) | none: a crash on C++, never run on a lab (BS2 item 1) | U | D11 | none |
| EM5 | Incarcerator: Encage 5-40 s, then 20-40 s | `emb:353-358`, `emb:399-411` | 1031611 `rows:263` | `start <Encage> by 10316` s..s+42 `mn 1` | M | = | bs-emberseer |
| EM6 | Incarcerator: Strike 2-12.1 s, then 7.9-14 s | `emb:353-358`, `emb:413-419` | 1031612 `rows:264` | `start <Strike> by 10316` s+1..s+14 `mn 1` | M | = | bs-emberseer |
| EM7 | Incarcerator flees below 15 % | `emb:421-425` | 1031613 (<= 14 %) `rows:265` | a GM hit to 45 % on an Incarcerator first (One its top threat; r212 round 2: at s3 every add fought a bot), its target read as One (premise), then the push to 12 % (h1): the flee emote "attempts to run away in fear!" (Creature::DoFlee) `mn 1` h1..h1+3 | M | D14 | bs-emberseer |
| EM8 | the last incarcerator dead: 16047 + 16048, his say, his flags off, he attacks the players within 50 yd, zone combat, runes | `emb:166-200`, `emb:318-332` | 1031614 under 229101 `rows:63`, `rows:266`, 2290006 `rows:460-472` (K2) | at the last kill (l): `spell 16047 by 9816` l..l+5 (a triggered cast: no start line, r201), the say `mn 1 mx 1`, `attack start by 9816` l..l+8 `mn 1` | M | = | bs-emberseer |
| EM9 | the fight's start: EMBERSEER IN_PROGRESS toggles 175705 | `emb:234-238`, `inst:398-404` | 981603 `rows:255` | none: 175705 has no spawn | U | = | none |
| EM10 | Fire Nova at 6 s, then 6 s | `emb:203-214`, `emb:286-292` | 981611 `rows:257` | `start <Fire Nova> by 9816` l+5..l+8 `mn 1`, the next +6 | M | = | bs-emberseer |
| EM11 | Flame Buffet at 3 s, then 14 s | `emb:203-214`, `emb:295-301` | 981612 `rows:258` | the same, l+2..l+5 `mn 1` | M | = | bs-emberseer |
| EM12 | Pyroblast at 14 s at a random player, then +15 s | `emb:203-214`, `emb:304-311` | 981613 `rows:259` | the same, l+13..l+16 `mn 1` | M | = | bs-emberseer |
| EM13 | his death: DONE, Emberseer Out 175153 opens, the seven runes toggle | `emb:240-244`, `inst:398-414` | 981604 `rows:256`, spawn state | 175153 `GO State` 1 before d, 0 at d+3 | M | = | bs-emberseer |
| EM14 | a wipe after the liberation: FAIL, the incarcerators back, the cage again, the altar usable | `emb:246-254` | 981605 `rows:254`, 2290079 `rows:793` | GM-on evade (e): `hp+ 10316` 7 (the dead Incarcerators respawn in place on the same guids, `emb:76-86`: no new `seen`; r3 `hp+ ... 8142/8142` at e+3.7) in e..e+25, the cage aura at e+25 | M | = | bs-emberseer |
| EM15 | a wipe while the incarcerators fight (before the liberation) | stuck SPECIAL: the incarcerators never evade, channel nothing, the altar dead (`emb:385-393`) | the first incarcerator home fails the encounter (1031604, B123, `rows:34`, `rows:293`) | GM-on at e0 in the add phase, both bots `.die` (r212: a `.combatstop` alone let the Two bot re-engage): an incarcerator channels 15281 again by e0+30; the altar usable again (EM3 again) | M | D10 | bs-emberseer (C++ red expected) |
| EM16 | the altar's users kept as raw `Player*` (a user logging out mid-ritual) | `emb:68` | guids (`rows:16-17`) | none: a dangling pointer, not run (BS2 item 2) | U | = | none |
| EM17 | event 4884's base row (a second Emberseer at his place) never ran under the C++ | the script consumed the event | taken away (`rows:18-19`) | `seen 9816` 1 at s+5 | M | D11 | bs-emberseer |

### 1.9 The stadium: Nefarius, Rend, the waves, Gyth, "ST"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ST1 | an alive non-GM player in 2026, the stadium neither on nor done: Nefarius and Rend respawned, IN_PROGRESS, the dialogue starts | `inst:934-950`, `inst:418-449` | 2026 → 2290061 under 229416 flags 3 `rows:829-833` | walk in at s: Nefarius's first line s..s+4 `mn 1 mx 1` | M | = | bs-stadium |
| ST2 | the intro lines (Nefarius 1 s, 7 s, Rend 5 s) | `inst:140-153`, `inst:562-616` | `rows:564-735` | each line in its window, `mn 1 mx 1` | M | = | bs-stadium |
| ST3 | the handler step: 12 spectators (Veterans, two Elites) summoned by Nefarius, walking to the stands | `inst:79-126`, `inst:566-588` | `rows:564-735` (K4) | `seen 9819` +10 and `seen 10317` +2 at the step +5 | M | = | bs-stadium |
| ST4 | the spectators are not attackable by creatures and leave with Nefarius | not in the fight (no call for help) | the same, by flags (`rows:23-24`) | `attack start by 9819 on One` 0 during the waves | M | D13 | bs-stadium |
| ST5 | seven waves 60 s apart: W1-W2 3 whelps + a dragonspawn; W3-W4 2 whelps + a dragonspawn + a handler; W5 3 + 1 + 1; W6-W7 2 + 2 + 1 | `inst:129-138`, `inst:628-692` | `rows:564-735` | at each wave (a window opened by a mark set before it, pN..pN+5 s; p1 at LINE2): `seen 10442 / 10447 / 10742` +n; wN+1 at wN+58..wN+63; wave 1 comes 1 s after the spectators, inside In; each wave killed by `.aoedamage 20000 20` said at least 12 s, then while the tab finds a living wave unit | M | = | bs-stadium |
| ST6 | a wave starts from a random point of a 7-yd half disc, followers 3-5 yd | `inst:642-649` | the same (K5, K6) | none: a position, recorded | E | = | bs-stadium (recorded) |
| ST7 | the combat door 175185 toggles at each wave | `inst:658` | `rows:564-735` | opens (state 1 -> 0) with each wave and shuts 10-11 s later (0 -> 1, the GO's autoclose; r3 wire, all seven waves) | M | = | bs-stadium |
| ST8 | the entry door 164726 toggles at each change | `inst:418-449` | none | none: 164726 has no spawn | U | = | none |
| ST9 | a wave mob's death: a Nefarius taunt 5 %, a Rend taunt 5 % | `inst:486-529` | 1044212-1044213 and kin `rows:271-272`, `rows:275-276`, `rows:279-280` (one time in twenty) | none: a chance | E | = | none |
| ST10 | the seventh wave dead: Nefarius's lose line, Rend's attack and warchief lines; Rend leaves the balcony (despawn 5 s) | `inst:661-662`, `inst:589-598` | 1044211 / 1044711 / 1074211 `rows:270`, `rows:274`, `rows:278`, `rows:564-735` | at the last kill (l7): the lines in their windows; `seen 10429` on the balcony 0 at l7+12 | M | = | bs-stadium |
| ST11 | 30 s later Gyth through the gate with Rend on his back (two alive) | `inst:664-683` | `rows:564-735` | `seen 10339` 1 at l7+33..l7+40 | M | = | bs-stadium |
| ST12 | Gyth at 50 %: Nefarius casts 16337 on him and speaks | base 1033901 (Nefarius by entry search) | 1033901 rewritten: guid 41877 casts 16337, says 5726 (`rows:286`, `rows:414-415`) | push to 49 % (h1): `spell 16337 by 10162` (a triggered cast, no start line; r212) h1..h1+3 `mn 1`, the text `mn 1` | M | D18 | bs-stadium |
| ST13 | Gyth below 20 %: Rend leaps down and fights | base 1033902 | the same | push to 19 % (h2): `seen 10429` near Gyth 1 by h2+5 | M | = | bs-stadium |
| ST14 | Gyth and Rend dead: VICTORY, DONE, the spectators gone, the exit door 175186 opens | `inst:522-527`, `inst:604-606`, `inst:418-449` | 1033911 / 1042911 `rows:282-283` | 175186 `GO State` 0 at d+3; `seen 9819` of the stands 0 at d+10 (`gone 9819` in d2..d2+18, d2 the mark before Rend's kill) | M | = | bs-stadium |
| ST15 | the last step: Nefarius's line and his despawn 5 s later | `inst:607-614` | `rows:564-735` | the line `mn 1` in d2..d2+18; `seen 10162` 0 at d+12 | M | = | bs-stadium |
| ST16 | a summoned wave mob, Gyth or Rend evading: FAIL, Nefarius / Rend / Gyth / spectators despawned, counters 0 | `inst:531-547`, `inst:433-447` | 1044214 / 1044714 / 1074214 `rows:273`, `rows:277`, `rows:281`, 1033912 / 1042912 `rows:284-285` | GM-on at w2+20 (e): `seen 10162` 0 by e+10, `seen 10442` 0 | M | = | bs-stadium-fail |
| ST16b | the Gyth phase's FAIL with Gyth's Rend (16328 at 20 %) evading first: Nefarius, Gyth, the spectators and Gyth's Rend despawned | `inst:531-547` (SetData FAIL `inst:543`, the evader `inst:544`), `inst:433-447` (the summoned Rend is not on the list: he goes as the evader) | 1042912 → 2290047 p0 + DESPAWN 2000 p1 (dated update 20261108110000; at fork/1181dev 0005e6066 `rows:294`, `rows:431-432`); 2290047 p5-p6 (delay 0), p7-p12 (delay 1) `rows:687-694`, which find their source only while Gyth's Rend stays the 2 s | `.npc evade` at Gyth's Rend after Twenty, GM off (e): `gone 9819`, `gone 10162`, `gone 10339` in e..e+4; `gone 10429` in e..e+5; no first line e..e+12; the trace of 2290047 recorded | M | = (rows before the update: red) | bs-stadium-gyth-fail |
| ST17 | after a FAIL the trigger starts it again | `inst:934-950` | 229416 | walk out and in at s2: the first line s2..s2+4 `mn 1 mx 1`, the first wave at its time | M | = | bs-stadium-fail |
| ST18 | a FAIL does not stop the dialogue: a step queued at the FAIL still runs | `inst:433-447` (no dialogue stop) | the rows' timed steps | the stadium's lines after e `mx 0` until s2 (a guess that no step is queued after the handler) | M | open | bs-stadium-fail |
| ST19 | Gyth's and Rend's deaths count without checking the summon (a stray death) | `inst:522-527` (uint8) | 1033911 / 1042911 | none: needs a second Gyth (BS2 item 8) | E | = | none |
| ST20 | a server restart forgets a stadium half done | `inst:821-841` (IN_PROGRESS to NOT_STARTED) | slots 8 / 9 transient (`rows:21-22`) | none: a restart | U | = | none |

### 1.10 The rookery: Father Flame, the Hatchers, Solakar, "RK"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RK1 | Father Flame's use, Drakkisath alive: SOLAKAR IN_PROGRESS, the first summons 5 s later | `inst:955-968`, `inst:458-469` | 399066 under 229238 (Drakkisath within 80 yd) `rows:86`, `rows:795-799` | use at s (a 5 s cast 6477: it goes off at h = s+5): `seen 10683` 0 before, 2 at h+3..h+7 (r201: h+5.0) | M | D15 | bs-rookery |
| RK2 | the first two Hatchers at 55.23 -265.75 93.88 and 60.01 -263.91 94.02, with the yell | `inst:750-790` | `rows:540-563` | the yell h+3..h+7 `mn 1 mx 1` (h: the cast 6477's hit); `.gps` at each Hatcher within 3 yd of its spot | M | = | bs-rookery |
| RK3 | waves 2-5: one of three mixes every 30-40 s | `inst:750-790` | 2290082-2290087 `rows:540-563` (K7) | `seen 10683 / 10258` +n at each wN; wN+1 at wN+29..wN+42 | M | = | bs-rookery |
| RK4 | then Solakar Flamewreath at 43.77 -259.82 91.65, SOLAKAR DONE; his spawn yell | `inst:750-790` | `rows:540-563`, base 1026402 | `seen 10264` 1 at w5+29..w5+45; the yell `mn 1 mx 1` | M | = | bs-rookery |
| RK5 | a second use while on or done does nothing | `inst:958` | 229238 and the slot | use again at s2: `seen 10683` unchanged s2..s2+8 | M | = | bs-rookery |
| RK6 | Drakkisath dead: the use does nothing | `inst:960` | 229238 false | Setup `.die` Drakkisath, use at s: `seen 10683` 0 at s+10 | M | = | bs-rookery-egg |
| RK7 | a wipe never resets the rookery: FAIL is never set | `inst:458-469` (FAIL never called) | the slot's own rule | GM-on wipe at e: no new summon e..e+45; the use at s3 does nothing | M | open | bs-rookery |
| RK8 | the user logs out during the rookery: the waves go on, Solakar comes; at the login the event is still on | `inst:750-790` (the instance's clock, no player check) | the same | logout at x, login at x+10 (under i2 / i3's 20 s Instance.UnloadDelay, the login ~5 s; r2, r3 review): `seen 10683` grew, Solakar at his time | M | = | bs-rookery-away |
| RK9 | the user dies and releases during the rookery: the same | the same | the same | `.die` One at x, release, run back: the same reads | M | = | bs-rookery-away |
| RK10 | the summons despawn one hour after death | TEMPSUMMON_DEAD_DESPAWN 3600 s | the same | none: an hour | U | = | none |

### 1.11 The Rookery Egg against the Eggscilloscope, "EG"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| EG1 | 15748 / 16028 at an egg in READY state freezes it (UseDoorOrButton) | `egg:10-26`, `egg:33-39` | `spell_template` ACTIVATE_OBJECT 12 = Destroy (`rows:854-855`, B244), which is `UseDoorOrButton(0, true)` too (SpellEffects.cpp `EffectActivateObject`) | `.additem 12144`, use at an egg (s): its `GO State` 1 -> 2 (the alternative state of `UseDoorOrButton(0, true)`, `egg:21-22`) at s+2, on both modes (a rows 0 is a rows defect) | M | = | bs-rookery-egg |
| EG2 | a frozen egg does not hatch (its trap 16474 idle) | `egg:10-26` | the same | walk over it s+3..s+10: `seen 10442`-kin near it 0 | M | = | bs-rookery-egg |
| EG3 | a cast on a rows world logs one 'unhandled locktype' line | none | `rows:35-38` | the console line `mx 0` s..s+5 (FERR) | M | D17 | bs-rookery-egg (rows red expected) |

### 1.12 Urok Doomhowl's challenge, "UR"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| UR1 | 16447 (2 s, reagent Roughshod Pike 12533) at the Tribute Pile: the pile gone, the banner 175584 up (event 4777) | `uro:338-360` | event 4777 `rows:801-809`, `rows:736-792` | `.additem 12533`, cast within 3 yd of the pile (the spell focus 175621's radius; r201 at 4.2 yd: SPELL_FAILED_REQUIRES_SPELL_FOCUS 0x5e) (s, a played cast; `.cast` triggered only as FALLBACK): the banner in `.gobject near` at s+3 | M | = | bs-urok |
| UR2 | six circles 175571; 3 s later a Magus at circle 0 and Enforcers at 2 and 3 | `uro:31-106` | `rows:736-792` | `seen 10602` 1, `seen 10601` 2 at s+4..s+7 | M | = | bs-urok |
| UR3 | the ogres attack the players of the map | `uro:82-106` | CF 0x2000 (`rows:28-29`) | `attack start by 1060` on One s+3..s+8 `mn 1` | M | = | bs-urok |
| UR4 | the banner's use: Kill Urok Minion 16452 at the nearest ogre within 20 yd, the banner locked 30 s | `uro:148-162` | 175584 → 2290095 under 229605 `rows:841-845`, `spell_script_target` `rows:835-839` | use at u1: `start 16452` `mn 1`; use again at u1+5: no cast; at u1+31: a cast | M | = | bs-urok |
| UR5 | each death before the eighth: a new random ogre at the next circle in the order | `uro:172-195` | 1060111 / 1060211 `rows:287-290`, `rows:429-437` | at k1..k7: `seen` ogres +1 within 4 s | M | = | bs-urok |
| UR6 | the eighth death: Urok Doomhowl, the circles gone | `uro:189-195` | 2290078 `rows:437` | `seen 10584` 1 at k8+2..k8+6; circles in `.gobject near` 0 | M | = | bs-urok |
| UR7 | Enforcer: Strike at 1 s, then 10-18 s | `uro:292-314` | base 1060101 | `start <Strike> by 10601` a+0..a+3 `mn 1` | M | = | bs-urok |
| UR8 | Ogre Magus: his spell list 106020 (Bloodlust, Slow, Arcane Bolt) | `uro:319-332` (UpdateSpellsList) | `spell_list_id` 0 (`rows:52`): no casts | `start` by 10602 a..a+20 `mn 1` | M | D16 | bs-urok (rows red expected; C++ red where `rows` rides along) |
| UR9 | an ogre out of a fight walks to the banner and casts Destroy Spear 16557 / 16558 every 11 s | `uro:250-282` | 1060112-1060114, 1060212-1060214, 2290091-2290092 `rows:438-441` | One GM-on at 40 yd (o): `start 16557` o..o+15 `mn 1` | M | = | bs-urok |
| UR10 | the banner destroyed: the challenge over | `uro:164-171` | `rows:736-792` | after UR9 the banner gone by o+60; no new ogre at a kill | M | = | bs-urok |
| UR11 | an ogre 600 s out of a fight despawns uncounted: the challenge stuck | `uro:216-291` | none (`rows:30-33`) | none: ten minutes idle (BS2 item 13) | U | open | none |
| UR12 | Urok's Strike | base 1058401 | the same | none: base | M | = | none |

### 1.13 Halycon (10220), "HA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HA1 | Crowd Pummel 10887 at 8 s, then 14 s | `hal:45-48`, `hal:60-61` | 1022001 `rows:206` | `start 10887 by 10220` a+7..a+10 `mn 1`, a+21..a+24 `mn 1` | M | = | bs-halycon |
| HA2 | Mighty Blow 14099 at 14 s, then 10 s | `hal:45-48`, `hal:68-69` | 1022002 `rows:207` | `start 14099 by 10220` a+13..a+16 `mn 1` | M | = | bs-halycon |
| HA3 | her death: the emote "...gutteral growl..." | `hal:80` (hard-coded text) | 1022011 `rows:233`, 5548 `rows:326` | the emote d..d+3 `mn 1 mx 1` | M | = | bs-halycon |
| HA4 | her death: Gizrul 10268 at -167.58 -382.41 64.40, in the zone's fight | `hal:81-84` | 2290001 `rows:327`, `rows:450-451` | `seen 10268` 1 at d+3; `attack start by 10268 on One` d..d+15 `mn 1` | M | = | bs-halycon |
| HA5 | Gizrul once per AI, not per death | `hal:75-88` | every death (1022011) | none: Halycon does not die twice in one instance | E | D4 | none |
| HA6 | Gizrul's Frenzy | base 1026801 | the same | none: base | M | = | none |

### 1.14 Highlord Omokk (9196), "OM"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| OM1 | War Stomp 24375 at 15 s, then 14 s | `omo:56-63`, `omo:82-88` | 919601 `rows:208` | `start 24375 by 9196` a+14..a+17 `mn 1` | M | = | bs-omokk |
| OM2 | Strike 18368 at 10 s, then 10 s | `omo:56-63`, `omo:89-95` | 919602 `rows:209` | a+9..a+12 `mn 1`, a+19..a+22 `mn 1` | M | = | bs-omokk |
| OM3 | Rend 18106 at 14 s, then 18 s | `omo:56-63`, `omo:96-102` | 919603 `rows:210` | a+13..a+16 `mn 1` | M | = | bs-omokk |
| OM4 | Sunder Armor 24317 at 2 s, then 25 s | `omo:56-63`, `omo:103-109` | 919604 `rows:211` | a+1..a+4 `mn 1` | M | = | bs-omokk |
| OM5 | Knock Away 20686 at 18 s, then 12 s | `omo:56-63`, `omo:110-116` | 919605 `rows:212` | a+17..a+20 `mn 1` | M | = | bs-omokk |
| OM6 | Slow 22356 at 24 s, then 18 s | `omo:56-63`, `omo:117-128` | 919606 `rows:213` | a+23..a+26 `mn 1` | M | = | bs-omokk |
| OM7 | the height leash (evade off his floor, z 25-50) | `omo:73-75` | gone; the core's leash (`rows:11-12`) | none: a fight on another floor | E | D1 | none |

### 1.15 Overlord Wyrmthalak (9568), "WY"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| WY1 | Blast Wave 11130 at 20 s, then 20 s | `wyr:61-66`, `wyr:107-113` | 956801 `rows:214` | `start 11130 by 9568` a+19..a+22 `mn 1` | M | = | bs-wyrmthalak |
| WY2 | Shout 23511 at 2 s, then 10 s | `wyr:61-66`, `wyr:114-120` | 956802 `rows:215` | a+1..a+4 `mn 1`, a+11..a+14 `mn 1` | M | = | bs-wyrmthalak |
| WY3 | Cleave 20691 at 6 s, then 7 s | `wyr:61-66`, `wyr:121-127` | 956803 `rows:216` | a+5..a+8 `mn 1` | M | = | bs-wyrmthalak |
| WY4 | Knock Away at 12 s, then 14 s; the try at 12 s meets Shout's second cast (2 s, then 10 s): DoCastSpellIfCan fails and resets the 14 s timer, so the first lands at 26 s (r201: a+26.0) | `wyr:61-66`, `wyr:114-135` | 956804 `rows:217` | a+25..a+28 `mn 1`; the pull held 30 s, One walks back in after the knock | M | = | bs-wyrmthalak |
| WY5 | below 51 %, once: Spirestone Warlord 9216 and Smolderthorn Berserker 9268 summoned into the fight | `wyr:71-81`, `wyr:140-147` | 956811 (<= 50 %) `rows:234` | push to 49 % (h1): `seen 9216` +1, `seen 9268` +1 at h1+3; push to 30 % (h2): no new add | M | D3 | bs-wyrmthalak |
| WY6 | a pet's pull out of his line of sight evades him | `wyr:83-90` | gone (`rows:11-12`) | none: needs a pet | E | D2 | none |
| WY7 | the height leash (z 72-100) | `wyr:98-100` | gone | none: a fight on another floor | E | D1 | none |

### 1.16 Quartermaster Zigris (9736), "ZI"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ZI1 | Shoot 16496 at 1 s, then 1.75 s, at range | `zig:51`, `zig:71-72` | 973601 `rows:218` | he chases into melee, so the range is a kite: One at run speed x3 (`.modify speed 3`, said) runs a kite of two legs (ks..kse; r212: leg 2 north up the patrol path of 45490 / 45491 to (-165.5, -441); premise: leg 2 ends within 5 yd of it by `.gps`): `start 16496 by 9736` `mn 2` in ks..kse (r201: two steps back left him in melee, 0x). r223: the kite runs under `.god on` (player setup, said, off at kse): a rear daze resets `.modify speed` and kept him in melee (i2 222203), and the core's daze chance is 0 under god mode (`Unit.cpp:1919-1921`); premise: no `aura+ player 1604` in gk..kse and no `spell 1604 by 9736 hit on player` in p..kse (a refresh logs only the hit). God mode only floors One's health at 1; ZI1, ZI2, ZI4 count casts | M | = | bs-zigris |
| ZI2 | Stun Bomb 16497 at 16 s, then 14 s | `zig:52`, `zig:80-81` | 973602 `rows:219` | a+15..a+18 `mn 1` | M | = | bs-zigris |
| ZI3 | the height leash (z below 50) | `zig:62-64` | gone | none | E | D1 | none |
| ZI4 | the unused Healing Potion 15504 and Hooked Net 15609 | `zig:34-35` (never cast) | none | no `start 15504` / `15609` in the fight `mx 0` | M | = | bs-zigris |

### 1.17 Shadow Hunter Vosh'gajin (9236), "VG"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| VG1 | Curse of Blood 24673 at 2 s, then 45 s | `vos:51`, `vos:72-73` | 923601 `rows:220` | `start 24673 by 9236` a+1..a+4 `mn 1` | M | = | bs-voshgajin |
| VG2 | Hex 16708 at 8 s at a random target | `vos:52`, `vos:83` | 923602 `rows:221` | a+7..a+10 `mn 1` | M | = | bs-voshgajin |
| VG3 | Cleave 20691 at 14 s, then 7 s | `vos:53`, `vos:93-94` | 923603 `rows:222` | a+13..a+16 `mn 1`, a+20..a+23 `mn 1` | M | = | bs-voshgajin |
| VG4 | the height leash (z 0-30) | `vos:63-65` | gone | none | E | D1 | none |

### 1.18 Warmaster Voone (9237), "VN"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| VN1 | Snap Kick 15618 at 8 s, then 6 s | `voo:53-60`, `voo:97-103` | 923701 `rows:228` | `start 15618 by 9237` a+7..a+10 `mn 1` | M | = | bs-voone |
| VN2 | Cleave 15284 at 14 s, then 12 s | `voo:53-60`, `voo:104-110` | 923702 `rows:229` | a+13..a+16 `mn 1` | M | = | bs-voone |
| VN3 | Uppercut 10966 at 20 s, then 14 s | `voo:53-60`, `voo:111-117` | 923703 `rows:230` | a+19..a+22 `mn 1` | M | = | bs-voone |
| VN4 | Mortal Strike 15708 at 12 s, then 10 s | `voo:53-60`, `voo:118-123` | 923704 `rows:231` | a+11..a+14 `mn 1` | M | = | bs-voone |
| VN5 | Pummel 15615 at 32 s, then 16 s | `voo:53-60`, `voo:124-130` | 923705 `rows:232` | a+31..a+34 `mn 1` | M | = | bs-voone |
| VN6 | Throw Axe 16075 at 10-30 s, then 5-15 s | `voo:53-60`, `voo:139-140` | 923711 under 229000 `rows:60`, `rows:241` | `start 16075 by 9237` a+9..a+31 `mn 1` | M | = | bs-voone |
| VN7 | the first axe hit: the off-hand axe gone (main 22319, off hand 0) | `voo:64-73` | 923712 `rows:242` | the wire's virtual items line `items 9237 22319 0 0` in the pull (r201: 22319 22319 0 at the spawn, 22319 0 0 at the first throw) | M | = | bs-voone |
| VN8 | the second: both axes gone, 16076 on him | `voo:74-86` | 923713 `rows:243` | `.list auras` 16076 at t2+2; both slots 0: `items 9237 0 0 0` in the pull | M | = | bs-voone |
| VN9 | after an evade the axes come back | never: Reset does not restore the virtual items (`voo:53-62`) | restored, 923714 (`rows:15`, `rows:244`) | GM-on evade (e): both slots set again, `items 9237 22319 22319 0` in e..e+27 (r201: e+2, BS2 item 14) | M | D6 | bs-voone (C++ red expected without BS2) |

### 1.19 The Beast (10430), "BE"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BE1 | an alive non-GM player in 2066: the Beast at him if alive and out of a fight; a GM draws nothing (BS2 item 18) | `inst:975-986` (no GM check; BS2 item 18 adds it, `inst:992-996` on the overlay) | 2066 → 2290018 flags 1 `rows:823-827`, `rows:537-539` | a GM walk into 2066: no `attack start by 10430`; then from a stage outside 2066 a player's walk in at s: `attack start by 10430` s..s+16 `mn 1` | M | = | bs-beast |
| BE2 | his aura 15506 | `bst:77-78` | 1043011 `rows:235` | `.list auras` 15506 in Setup | M | = | bs-beast |
| BE3 | Flamebreak 16785 at 8-12 s, then every 14-20 s | `bst:55-61`, `bst:93-94` | 1043001 `rows:223` | `start 16785 by 10430` a+7..a+13 `mn 1`, again 13..21 s after it (r2: a+10.4, +17.7) | M | = | bs-beast |
| BE4 | Terrifying Roar 14100 at 13 s, then every 16-18 s | `bst:57`, `bst:114-115` | 1043002 `rows:224` | a+12..a+15 `mn 1`, again 15..19 s after it (r2: a+12.9) | M | = | bs-beast |
| BE5 | Berserker Charge 16636 at the pull, then every 15-20 s at an attacker but the top-threat one | `bst:121-127` | 1043003 `rows:225`, the pull 1043012 `rows:236` | a..a+3 `mn 1` (the pull; r2: a+2.0); the repeat is not read solo (`SelectAttackingTarget(RANDOM, 1)`: none with One alone, as BE6) | M | = | bs-beast |
| BE6 | Fireball 16788 at 10-12 s | `bst:137-138` | 1043004 `rows:226` | none solo (r2: `bst:133-136` casts at `SelectAttackingTarget(RANDOM, 1)`, which skips the top-threat player; with One alone on the threat list there is no Fireball, by design; needs a second player in the fight) | E | = | none |
| BE7 | Fire Blast 14144 at 8-11 s, then every 14-20 s | `bst:60`, `bst:148-149` | 1043005 `rows:227` | a+7..a+12 `mn 1`, again 13..21 s after it (r2: a+8.4, +17.5) | M | = | bs-beast |
| BE8 | skinning his corpse sends Finkle Einhorn 10776 (the summon spell 16710 on the skinner) | `bst:38`, `bst:63-70` (any skinning) | 1043021-1043024 (ranks 8613 / 8617 / 8618 / 10768) `rows:237-240`, `rows:332` | One with skinning 300 and a Skinning Knife 7005 (Skinning's tool; r2 without it: `cast failed 10768 reason 0x26`, ITEM_GONE, the totem check) right-clicks the corpse three times with auto-loot (benilla confirms one bind-on-pickup row per opening; two BoP rares always, a third, Fashion Coin 51217, 5 %): the third click is the skin on an emptied corpse or the third row's pass, no click after it; then the skin by the spell's name at k while no Finkle is near: `seen 10776` (or `spell 16710`) from the first loot click lt to ke | M | D5 | bs-beast |
| BE9 | the height leash (z 75-125) | `bst:84-86` | gone | none | E | D1 | none |

### 1.20 Bannok Grimaxe, Mother Smolderweb, Nefarius ("BN", "MS", "NE")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BN1 | Bannok appears at one of three guids, 5 % per candidate's creation, until one has | `inst:372-385` | 925911 (on the candidates' entry 9259, one time in twenty, once an instance) `rows:269`, `rows:393-396` | none: a chance | E | D12 | none |
| MS1 | `smo` is compiled and never registered: she runs her base EventAI on both worlds | `ldr:31-42` (no Smolderweb) | base | none: base | M | = | none |
| NE1 | Nefarius in UBRS: not selectable, `NullCreatureAI` | `nef:631-638` (mod-blackwing-lair) | the same if mod-blackwing-lair is loaded | `.npc aiinfo` at him in bs-stadium's Setup, recorded | M | D19 | bs-stadium (recorded) |
| NE2 | Rend on the balcony (unit_flags 832) does not fight before Gyth | base | base | none: base | M | = | none |

### 1.21 Base data, quests, places ("T", "Q", "X")

| # | What | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|
| T1 | the trash (Spirestone, Smolderthorn, Firebrand, Scarshield, Bloodaxe, Blackhand, Rage Talon, Chromatic): base EventAI or spell lists | none: base | M | = | none |
| T2 | the base bosses: Ghok Bashguud 9718, Crystal Fang 10376, Jed Runewatcher 10509, Goraluk Anvilcrack 10899, Spirestone Lord Magus / Battle Lord / Butcher 9217-9219, General Drakkisath 10363 and his Chromatic Elite Guards 10814 | none: base | M | = | none |
| T3 | Lord Valthalak 16042, Mor Grayhoof 16080 and their triggers; Vaelan 10299; the vendors | none: base | M | = | none |
| T4 | Gyth's base rows 1033902-1033904, Rend's enrage 1042901 and Winter Veil look 1042902, the Hatcher's list, the Guardian's Sunder, Solakar's yell | through ST12, ST13, RK2-RK4 | M | = | bs-stadium, bs-rookery |
| Q1 | the Seal of Ascension's own chain (quest 4742 and kin) | none: the card gives 12344 by `.additem` (GM setup, said) | M | = | none |
| X1 | the way in by the trigger 1468 | `.gps` map 229 within 3 yd of 78.35 -226.84 49.77 after the walk | M | = | all 17 |
| X2 | the way to UBRS through the door 164725 | walked through after UD2 | M | = | bs-ubrs-door |

### 1.22 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | the bosses' height leashes | Omokk z 25-50, Wyrmthalak 72-100, Zigris below 50, Vosh'gajin 0-30, the Beast 75-125 | gone; the core's leash stays (`rows:11-12`) | accepted | nobody (E rows) |
| D2 | Wyrmthalak's evade at a pet out of sight | `wyr:83-90` | gone | accepted | nobody |
| D3 | Wyrmthalak's adds | below 51 % | at or below 50 % | none: one hit | WY5 pushes to 49 % |
| D4 | Gizrul | once per AI (`hal:75-88`) | every Halycon death | none: she dies once | nobody |
| D5 | Finkle at the skinning | any skinning spell | the four ranks | none: a player has one of them | BE8 |
| D6 | Voone's axes after an evade | never back (`voo:53-62`) | back (`rows:15`) | **module wrong, low** (BS2 item 14); the rows carry the meant behaviour | bs-voone VN9: red on C++ |
| D7 | the Veteran's Shield Bash | any casting attacker, 10 s | his casting victim, one time in four (`rows:13`) | accepted | nobody solo |
| D8 | the Summoner's summon timer | re-armed when the summon was cast | re-armed whether the cast took (`rows:13-14`) | none | BH3 reads two summons |
| D9 | the room's members | sorted to the nearest rune within 10 yd at the crossing | counted per room in slots 21-27 (`rows:20-22`) | accepted | RM2 / RM3 |
| D10 | a wipe in the add phase | stuck SPECIAL, no cage, the altar dead (`emb:385-393`) | FAIL as the first incarcerator is home (B123, `rows:34`) | **module wrong, medium** (BS2 item 3); the rows carry the meant behaviour | bs-emberseer EM15: red on C++ |
| D11 | event 4884's base row and the empty altar | the script ate the event; an empty user list crashes (`emb:156-159`) | the row taken away; no user, no attack (`rows:16-19`) | none (EM17); the crash is BS2 item 1 | EM17 |
| D12 | Bannok's roll | at each candidate's creation until one has (`inst:372-385`) | at the first spawn only (`rows:23`) | accepted | nobody (BN1 E) |
| D13 | the spectators | not in the fight | not attackable by creatures, leave with Nefarius (`rows:23-24`) | accepted | ST4 |
| D14 | the incarcerators' flee | below 15 % | at or below 14 % | none | EM7 pushes to 12 % |
| D15 | Father Flame's premise | Drakkisath alive anywhere | Drakkisath within 80 yd (229238); he stands 65 yd off | none | RK1, RK6 |
| D16 | the Ogre Magus's spells | spell list 106020 (`uro:319-332`) | `spell_list_id` 0 (`rows:52`), no cast row | **rows defect, medium**; fix: drop `spell_list_id = 0` from `rows:52` (the list runs under EventAI too, `CreatureEventAI.cpp:1703`) | bs-urok UR8: red on rows and on a C++ world where `rows` rides along |
| D17 | the Eggscilloscope's cast | quiet | one 'unhandled locktype' line per cast (`rows:35-38`) | **rows defect, low**; fix: a spell_effect_mod or a script target on effect 0 | bs-rookery-egg EG3: red on rows (FERR) |
| D18 | Gyth's 50 % row | base: Nefarius by entry | guid 41877 (`rows:286`) | none: the same Nefarius | ST12 |
| D19 | Nefarius's UBRS AI | from mod-blackwing-lair | the same, only while that module is loaded | **open**: a world without mod-blackwing-lair has a selectable Nefarius in UBRS | NE1 records it |

### 1.23 Under the loaded module

On a C++ world the module's units find their script by name first (`CreatureAISelector.cpp`): where `rows` is applied beside the
module (`ai_name` EventAI, W3) their rules never run, so nothing runs twice. The map's instance script is `instance_blackrock_spire`:
the slot rows, the spawn states and the `generic_scripts` the triggers start are guarded by the instance conditions (type 62 230000,
`rows:164`) and idle. Two rows ride along on a C++ world and change it: `rows:52` zeroes the Ogre Magus's spell list, which the C++
`UpdateSpellsList` reads too (D16), and `rows:854-855` adds an effect to 15748 / 16028 that does nothing under the module (the egg
already frozen at effect 0, `rows:35-37`). The base rows (Gyth, Rend, the waves' base AI) run on both worlds and feed whichever
instance is there.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a18p (`_dungeon`, 414 lines, i3) | the rows passes K1-K15: the rooms (Krok1), the altar with Two / Three (Krok2), the spectators (Krok3), the waves (Krok4), the rookery (Krok5, windows cumulative), Urok (Krok6, `.additem 12533` + `.cast 16447 triggered`) | partly: the reads are sound; the windows are cumulative, the cast is GM-set, one card for six events | **rewritten** as bs-rooms, bs-emberseer, bs-stadium, bs-rookery, bs-urok |
| a18p1 (`_events`, i3) | Krok1 of a18p alone: the rooms | yes for RM2 / RM3 | **rewritten** as bs-rooms |
| a18p2 (`Emberseer`, i3) | Krok2: the altar, the incarcerators, the liberation | yes for EM3 / EM8 | **rewritten** as bs-emberseer |
| a18p3 (`Rend-Blackhand`, i3) | Krok3: the spectators | yes for ST3 / ST4 | **rewritten** as bs-stadium |
| a18p4 (`Rend-Blackhand`, i3) | Krok4: the waves | yes for ST5 | **rewritten** as bs-stadium and bs-stadium-fail |
| a18p5 (`Solakar`, i3) | Krok5: the rookery | partly (cumulative windows) | **rewritten** as bs-rookery |
| a18p6 (`Urok`, i3) | Krok6: the challenge | partly (the triggered cast) | **rewritten** as bs-urok |
| a18pc1-a18pc6 (i2) | the same six on C++ | the same | **removed**: the new cards run on both worlds (6) |
| a18 (`_dungeon`, 269 lines, i2) | Halycon / Gizrul, Voone's axes after a wipe, Emberseer's wipe and recage, the stadium's fail and return, the spectators, "no doubles" with the module loaded; with `module unload/load` | the reads are sound; the module switch breaks the convention | **rewritten** as bs-halycon, bs-voone, bs-emberseer, bs-stadium-fail |
| a18i3 (`_dungeon`, 236 lines) | a18 for i3 | the same | **removed** |
| a18k3 (`Emberseer`) | Emberseer's wipe alone | yes (EM14) | **removed**: folded into bs-emberseer |
| b123p (`Emberseer`) | the probe of slot 1 SPECIAL / FAIL after an add-phase wipe | a probe, not a card | **removed**: folded into bs-emberseer EM15 |
| a18k7 (`Solakar`) | Father Flame on rows | yes (RK1) | **removed**: folded into bs-rookery |
| a18k11 (`Solakar`) | the Rookery Egg's freeze (Krok 11 rows, 11c C++), Eggscilloscope 12144, `.gobject toggle` Emberseer Out as FALLBACK | yes for EG1; the toggle is a GM shortcut past a door | **rewritten** as bs-rookery-egg |
| b220a (`Solakar`, i3) | a logout during the rookery (B220) | yes (RK8) | **rewritten** as bs-rookery-away |
| b220b (`Solakar`, i3) | a release during the rookery | yes (RK9) | **rewritten** as bs-rookery-away |
| b220ac, b220bc (`Solakar`, i2) | the same on C++ | the same | **removed** (2) |
| a18k8 (`Urok`) | Urok with a module unload; RETIRED 2026-10-27 | no | **removed** |
| ar03 (`_dungeon`, 157 lines, i2) | Urok in full (8 deaths, Urok), Voone's spells and axes, the ogres destroying the banner with no player | yes for UR5 / UR6 / UR9 / VN6-VN8 | **rewritten** as bs-urok and bs-voone |

Kept 0, rewritten 12 (a18p, a18p1-a18p6, a18, a18k11, b220a, b220b, ar03), removed 13 (a18pc1-a18pc6, a18i3, a18k3, b123p, a18k7,
b220ac, b220bc, a18k8), new 16. `retire` in `bs_cards.py` removes the 25 old folders with their `MAP.tsv` entries (lines 56-80) and
`INDEX.md` entries (lines 37-55, 322, 358, 376-379), and the flat `Claude outputs/karty/test/<id>.toml` of each on trt main (memory:
retire removes the flat). This sheet touches none of them.

## 3. Gap classes (every E and U line)

- **E** (15): RM6 (a pull before the crossing); BH5 (One in melee, the charge needs 8-25 yd); BH6 (One does not cast); BE6 (needs a second attacker); ST6 (a random position, recorded); ST9 (5 % taunts);
  ST19 (needs a second Gyth); HA5 (she dies once); OM7, WY7, ZI3, VG4, BE9 (the height leashes: a fight on another floor); WY6
  (needs a pet); BN1 (5 %). RK7 and ST18 are M with an open parity, read and recorded.
- **U** (9): RM7, UD6 (an instance reload is refused under the lab lease); EM4 (a crash), EM16 (a dangling pointer), EM9, ST8 (no
  spawn to see); ST20 (a restart); RK10 (an hour); UR11 (ten idle minutes).

## 4. Party spec

One, Alliance, level 60 (`.levelup`, read by `UnitLevel('player')`) against bosses of 59-62. One holds a boss by melee and keeps
alive by `.modify hp` heals between reads (it sets max too: fine on One, never on a boss); a boss's health only by `.damage` pushes.
15 cards are One alone. **bs-emberseer** needs three users at the altar (type 18, 3 users): One, Two, Three grouped (the memory
recipe: `group` / `group_member` rows in t1_char, One 1, Two 4, Three 4), each using the altar by its own click; Two and Three hold no
reads. bs-beast's BE8 needs One with skinning 300 (`.learn` + `.setskill`) and a Skinning Knife (`.additem 7005`), GM setup, said.

## 5. Card plan (17 cards)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| bs-rooms | `_events` | i2 (or i1 / w2) | i3 (or w1) | Setup; GMCross; Cross; Room1 (played); Rooms2-6; Six; Room7 | W2, W3, X1, RM1-RM5, BH1-BH4, BH7-BH9 | 600 s |
| bs-ubrs-door | `_events` | i2 | i3 | Setup; NoSeal; GMSeal; Seal; Braziers; Through; Again | W2, W3, X1, UD1-UD5, X2 | 240 s |
| bs-emberseer | `Emberseer` | i2 | i3 | Setup (group); Cage; Altar; Adds; Flee; WipeAdds; Altar2; Liberation (with the Timers); WipeBoss; Again; Death | W2, W3, X1, EM1-EM3, EM5-EM8, EM10-EM15, EM17 | 900 s |
| bs-stadium | `Rend-Blackhand` | i2 | i3 | Setup; In; Intro; Spectators; Waves 1-7; Lose; Gyth; Fifty; Twenty; Victory | W2, W3, X1, ST1-ST5, ST6 (recorded), ST7, ST10-ST15, NE1 (recorded), T4 | 720 s |
| bs-stadium-fail | `Rend-Blackhand` | i2 | i3 | Setup; In; Wave2; Evade; Quiet; Again | W2, W3, X1, ST16-ST18 | 360 s |
| bs-stadium-gyth-fail | `Rend-Blackhand` | i2 | i3 | Setup; In; Wave1-7; Twenty; Evade | W2, W3, X1, ST16 (the Gyth phase), ST16b | 720 s |
| bs-rookery | `Solakar` | i2 | i3 | Setup; Use; First; Waves; Solakar; Second; Wipe | W2, W3, X1, RK1-RK5, RK7, T4 | 420 s |
| bs-rookery-away | `Solakar` | i2 | i3 | Setup; Use; Logout; Login; Release; Back | W2, W3, X1, RK8, RK9 | 420 s |
| bs-rookery-egg | `Solakar` | i2 | i3 | Setup; Egg; Walk; NoDrakkisath | W2, W3, X1, EG1-EG3, RK6 | 180 s |
| bs-urok | `Urok` | i2 | i3 | Setup; Pile; Ogres; Banner; Lock; Kills 1-7; Urok; Banner-alone | W2, W3, X1, UR1-UR10 | 600 s |
| bs-halycon | `_dungeon` | i2 | i3 | Setup; Pull; Timers; Death; Gizrul | W2, W3, X1, HA1-HA4 | 240 s |
| bs-omokk | `_dungeon` | i2 | i3 | Setup; Pull; Timers; Death | W2, W3, X1, OM1-OM6 | 200 s |
| bs-wyrmthalak | `_dungeon` | i2 | i3 | Setup; Pull; Timers; Half; Thirty; Death | W2, W3, X1, WY1-WY5 | 240 s |
| bs-zigris | `_dungeon` | i2 | i3 | Setup; Pull; Range; Timers; Death | W2, W3, X1, ZI1, ZI2, ZI4 | 200 s |
| bs-voshgajin | `_dungeon` | i2 | i3 | Setup; Pull; Timers; Death | W2, W3, X1, VG1-VG3 | 180 s |
| bs-voone | `_dungeon` | i2 | i3 | Setup; Pull; Timers; Axes; Evade; Death | W2, W3, X1, VN1-VN9 | 300 s |
| bs-beast | `_dungeon` | i2 | i3 | Setup; Aura; GMWalk; Stage; Trigger (with the timers); Death; Skin | W2, W3, X1, BE1-BE5, BE7, BE8 | 240 s |

Expected reds: **C++ EM15** (D10: the add-phase wipe leaves the encounter stuck), **C++ VN9** (D6: the axes never come back), **rows
UR8** (D16: the Magus casts nothing; also red on a C++ world where `rows` rides along), **rows EG3** (D17: the locktype line, FERR).
Open for the lab: ST18, RK7 (recorded, the parity unknown). D1, D2, D4, D7, D12 are not seen by any card.

### 5.1 Card spec

A generator `test-cases/Blackrock-Spire/bs_cards.py` on the pattern of `Scholomance/so_cards.py`, `Scarlet-Monastery/sm_cards.py`
and `Stormwind-Vaults/sv_cards.py` (`render`, `write_card`, `update_map`, `retire`, `pick`, `pick_alive`, `gm_kill`, `hp_to`,
`lab_proof`, `trash_clear`, `engage_at_spawn`, `back_off`, `gps_probe`, `trtheard`, `FERR`). Each card's `[card]`: `dungeon =
"Blackrock-Spire"`, `suites = ["Blackrock-Spire"]`, `covers = ["modules/mod-blackrock-spire/"]`, `depends` = the module,
`rows:Blackrock-Spire`, `trt:crates/trt/`; a header comment naming its C++ run and its rows run, and its ROWS_PENDING list (empty for
all 17; the rows exist). Quotes cite the row ids. English text.

Rules every card keeps:
- **Setup premises, said, with room.** Out of the map, `.instance unbind 229`, a fresh instance by the trigger 1468 (X1); W2 waits for
  its reply (`wait_for` 20 s) in a 22 s window; `lab_proof` puts a `.gps` round trip between the pick and `.npc aiinfo`; the unit's
  `seen <entry>` at the hop; One's level set and read. A premise failure is "nelze posoudit". FERR from Setup.
- **The doors.** A UBRS card (bs-emberseer, bs-stadium, bs-stadium-fail, bs-stadium-gyth-fail, bs-rookery, bs-rookery-away, bs-rookery-egg, bs-beast)
  opens the UBRS door by UD1 in its Setup (the Seal by `.additem 12344`, the crossing walked); bs-emberseer opens Emberseer In by the rooms (`.die` of the
  sorted mobs after the crossing, GM setup, said); bs-stadium opens Emberseer Out by Emberseer's `.die` after the liberation (a GM
  kill in Setup, said). FALLBACK only: `.gobject toggle` of a door that stayed shut, which makes the card's verdict a premise
  failure.
- **A card tests only its own thing.** The Setup sets only the state the subject needs, read from the module and the rows and cited (the C++ line, the row id). It does not start with walks: it first clears the interfering trash by AoE, then reaches the subject with one teleport (`.go creature` / `.go xyz`) next to him, on his level, within pull reach, followed by a `.gps` same-level premise (|dz| < 3, distance <= 15 yd); a walk stays only when the walk is the subject, and then the card states `setup_reason`. No per-spawn hops, no kill of a unit the subject does not need dead.
- **The trash clear (the SM rule of hop-and-kill per spawn is withdrawn).** Clear only the trash that interferes with the subject (it would join the fight, stand on the walk, or is a unit the card reads), by the server-side clear action or by `.aoedamage`, as far as possible from outside, where a hop in would aggro. Then one teleport next to the subject, on his level, within pull reach, followed by a `.gps` same-level premise (|dz| < 3, distance <= 15 yd). A walk-in to a unit uses navmesh `walk_to` legs, never a straight `until CheckInteractDistance` hold, unless the same-level premise came first. "Hop" means a GM `.go` teleport. No per-spawn hops, no hop-again retry, no name pick per spawn. Marks `tc0` / `tce`. A walk stays only when the walk is the subject, and then the card states `setup_reason`. The premise stays a wire read of the deaths: `hp- <entry> 0/` per entry after `tce`, with min counts of the listed spawns that interfere.   The lists (candidates for the clear, not hops): the base spawns of the trash entries within 40 yd in 3D of the card's fight and walk
  spots, the farthest first; never a boss, never a unit the card reads (never a Summoner / Veteran / Incarcerator the card counts).
  The read-back `hp- <entry> 0/` per unit after `tce`; in the fight windows a premise forbid of `attack start by <entry> on ` for the
  clear's entries. A missing spawn on a world is a cannot-judge, never a red. **Pooled spawns (r223):** a cleared spawn in a `sql/base`
  pool of max 1 (`pool_creature` + `pool_template`) takes its pool's other members' names in its pick and their `hp- <entry> 0/` in its
  read-back, as for Bannok (BN1): bs-urok 43509 (pool 22907, or the Spirestone Lord Magus 43521, 9217, 15 %), bs-voshgajin 44376 (pool
  22904, or the Crystal Fang 44422, 10376, 15 %). A spawn whose slot can stay empty is not counted in the read-back's minimum:
  bs-emberseer 40461 (alone in pool 5004 at 95 %: the pool's three map-0 game objects and the mother pool 5665's nine map-0 children are
  dropped at load, `PoolManager.cpp:627-641`, so 5665 rolls only 5004). The generator reads `pool_gameobject` and `pool_pool` as the core
  loads them, asserts that no map-229 game object shares a cleared spawn's pool, and asserts each other member stands within the 11.1 yd
  gate and is no spawn of the same clear; the bosses' NEVER keeps 9217 / 10376 out of the lists.
- **Played, not set.** The pulls by One's swing (`engage_at_spawn`), the walks by `walk_to`, the uses by `use`, the casts (16447,
  the Eggscilloscope) by the item. GM only for the setup (unbind, level, items, the trash clear, the door kills), the health pushes
  (`hp_to`), the gated kills after the read windows (`gm_kill`, FALLBACK), the evades by GM on, and the reads (`.gps`, `.npc info`,
  `.list auras`, `.gobject near`, `.npc near`). No `.go` past a shut door.
- **Anchored windows.** Every window starts at its mark and ends inside its step; the 500 ms tick of the rows timers is in each
  window's slack (+-1.5 s around a cast time, more for a range). No cumulative windows (a18p's Krok5 fault).

| card | where | hops | entries |
|---|---|---|---|
| bs-rooms | 2046 and the seven rooms | 15 (the 2046 spot) | the hall's trash (never 9818 / 9819) |
| bs-ubrs-door | 2046 | 15 | the same |
| bs-emberseer | his hall (144.4 -258.0 96.4) | 20 | the hall's trash (never 10316) |
| bs-stadium, bs-stadium-fail, bs-stadium-gyth-fail | 2026, the balcony | 3 | the balcony walker 42156 and its kin |
| bs-rookery, bs-rookery-away | Father Flame, the nest | 10 + 11 | the rookery's trash (never 10683 / 10258) |
| bs-rookery-egg | an egg near the nest; Drakkisath's hall (his `.die`) | 11 + 7 | the rookery's trash, Drakkisath's guards |
| bs-urok | the pile (-13.8 -394.2 48.6) and the circle 2 (-25.0 -369.9 49.66) | 13 | the trash within 40 yd of either (r3 review: two on screen 49-51 yd from the pile held the kills' tab) |
| bs-halycon | her spot (-193.9 -338.1 64.5) and Gizrul's | 14 | 10221 x10, 9583, 9693, 9716 x2 (walker 45491) |
| bs-omokk | -22.7 -299.8 31.7 | 6 | the spot's trash |
| bs-wyrmthalak | -22.6 -486.2 90.8 | 12 | the spot's trash (never 9216 / 9268) |
| bs-zigris | -199.1 -458.9 87.4 (he walks: the pull at a fixed point of his path) | 9 | the spot's trash |
| bs-voshgajin | -121.2 -482.2 24.7 | 14 | the spot's trash |
| bs-voone | -17.0 -459.1 -18.6 | 23 | the spot's trash (walkers 43528, 43527) |
| bs-beast | 2066, his hall | 0 | none |

The cards, step by step:
- **bs-rooms.** Setup: unbind, in, W2 at a Summoner, the clear around 2046. GMCross: GM on, cross 2046 (RM5's premise), GM off, back
  out of the trigger. Cross: walk across (s). Room1: pull the nearest room's Summoner by One's swing (a): BH1-BH3 windows; a Veteran
  of the room: BH7; push it to 12 % (BH9); kill both (r1): RM2. Rooms2-6: `.die` of each sorted mob (GM, said), the rune read per
  room; RM5: the GMCross room's rune unchanged until its own kills. Six: RM4. Room7: the last kills (r7), RM3.
- **bs-ubrs-door.** NoSeal: cross without 12344 (UD3). GMSeal: `.additem 12344`, GM on, cross (UD4). Seal: GM off, cross (s, UD1).
  Braziers: UD2. Through: walk through 164725 (X2). Again: back and across (UD5).
- **bs-emberseer.** Setup (group, the door by the rooms), the clear, W2 at an Incarcerator. Cage: EM1, EM2. Altar: three clicks (s):
  EM3, EM17. Adds: EM5, EM6. Flee: EM7. WipeAdds: GM on (e0), EM15. Altar2: the clicks again. Liberation: the incarcerators killed by
  One's party (pushes + gated kills), EM8, then in the same step Timers: EM10-EM12. WipeBoss: GM on (e), EM14. Again: the altar, the adds, the liberation.
  Death: EM13.
- **bs-stadium.** Setup: the doors, the clear, W2 at a Veteran of the list, NE1 at Nefarius (recorded). In: walk into 2026 (s), ST1.
  Intro: ST2. Spectators: ST3, ST4. Waves 1-7: each wave killed by pushes and gated kills after its reads (ST5, ST7). Lose: ST10.
  Gyth: ST11. Fifty: ST12. Twenty: ST13. Victory: ST14, ST15.
- **bs-stadium-fail.** In, two waves, GM on at w2+20 (ST16); out of 2026; Quiet: no stadium line until s2 (ST18); Again (ST17).
- **bs-stadium-gyth-fail.** In, the seven waves killed as bs-stadium kills them (premises), LOSE1 and Gyth, Twenty: one push to 19 %
  (the leap a premise); Evade (e): a name-gated `.npc evade` at Gyth's Rend with GM off, so he is the first and only evader on both
  modes and every despawn reaches One: ST16 (the stands) and ST16b (Nefarius, Gyth, Gyth's Rend), no restart until q. A `.trace mark`
  before e records 2290047's steps in verdict.md where the world traces (no clause reads the trace).
- **bs-rookery.** Use (s): RK1, RK2. Waves: RK3, each wave held by One and killed (gated). Solakar: RK4. Second: RK5. Wipe: after RK4,
  Solakar alive, GM on (e): RK7 (no new summon e..e+45; the use again at s3 does nothing).
- **bs-rookery-away.** Use, the first wave; Logout (x), login at x+10 (RK8); `.die` One (x2), release, run back (RK9).
- **bs-rookery-egg.** Egg: `.additem 12144`, use at the nearest READY egg (EG1, EG3). Walk: over it (EG2). NoDrakkisath: `.die`
  Drakkisath (GM, said), use Father Flame (RK6).
- **bs-urok.** Pile: `.additem 12533`, cast 16447 at the pile by the item (UR1). Ogres: UR2, UR3, UR7, UR8. Banner: UR4. Lock: the
  use again at u1+5 and u1+31. Kills 1-7 (One at the circle 2: every circle in the tab's 41 yd, no other living enemy): UR5. Urok: UR6. Banner-alone: a second challenge from
  the second pile 324139 (or a second instance after an unbind, 7), One GM on 40 yd away (o): UR9, UR10.
- **bs-halycon**, **bs-omokk**, **bs-wyrmthalak**, **bs-zigris**, **bs-voshgajin**: pull, the timer windows of their rows, the pushes
  (WY5 at 49 % and 30 %), the gated kill; bs-halycon reads HA3 / HA4 at d. bs-zigris holds One at 20 yd for ZI1 (back_off).
- **bs-voone.** Timers: VN1-VN5. Axes: VN6-VN8 (his virtual items read before the pull). Evade: GM on (e), VN9 at home. Death.
- **bs-beast.** Aura: BE2 from 40 yd. Trigger: walk into 2066 (s), BE1, and the timers to a+34: BE3-BE5, BE7. Death; Skin: One skins (BE8).

## 6. Open SELECTs (the lab, read-only)

Literal, for the lab on d6_world (or 1181dev's world) when a first run needs them:

```sql
-- 6.1 the room members: the Summoners and Veterans within 10 yd of each rune
SELECT c.guid, c.id, g.id AS rune, ROUND(SQRT(POW(c.position_x-g.position_x,2)+POW(c.position_y-g.position_y,2)+POW(c.position_z-g.position_z,2)),1) AS d
FROM creature c JOIN gameobject g ON g.map = 229 AND g.id BETWEEN 175194 AND 175200
WHERE c.map = 229 AND c.id IN (9818, 9819) HAVING d <= 10 ORDER BY rune, d;
-- 6.2 the Ogre Magus's list
SELECT entry, spell_list_id, ai_name, script_name FROM creature_template WHERE entry IN (10601, 10602);
SELECT * FROM creature_spells WHERE entry = 106020;
-- 6.3 Finkle's entry and the skinning ranks the rows wait for
SELECT entry, name FROM creature_template WHERE name LIKE 'Finkle%';
-- 6.4 the spectators' and the waves' units: flags and factions
SELECT entry, faction, unit_flags, ai_name, script_name FROM creature_template WHERE entry IN (9819, 10317, 10442, 10447, 10742, 10339, 10429, 10162);
-- 6.5 the Eggscilloscope's spells
SELECT entry, effect1, effect2, effect3, effectMiscValue1 FROM spell_template WHERE entry IN (15748, 16028);
-- 6.6 the Tribute Pile spawns and their respawn
SELECT guid, id, position_x, position_y, position_z, spawntimesecsmin FROM gameobject WHERE map = 229 AND id = 175621;
-- 6.7 the altar
SELECT entry, type, data0, data1, data2 FROM gameobject_template WHERE entry = 175706;
-- 6.8 the startup line (W1): grep the world's last start log for "[mod-blackrock-spire]"
```

## 7. Notes for the first runs (guesses, said)

- The C++ class names of W2 (section "World proof") are guesses from the struct names; the first C++ run records them, the generator
  then pins them.
- bs-emberseer: the altar is a ritual of three; if 231 finds that three bots cannot complete it in time, the card has no FALLBACK
  (a GM start of event 4884 would skip EM3's premise): a premise failure, and the lab says so. **Do not run bs-emberseer's Altar step on a C++ world with fewer than one user** (EM4: the end()
  dereference can crash the world; BS2 item 1 first).
- bs-stadium: about 7 x 60 s of waves plus the Gyth phase; the est is 720 s with the waves killed fast. A wave left alive past the
  next keeps `mobsAlive` up and the lose line waits: kill each wave before the next.
- bs-urok: whether the second Tribute Pile (324139) is in the same instance (6.6); if not, the banner-alone part runs on a second
  instance (unbind between).
- bs-beast: Finkle's entry (6.3); the skinning rank read by `GetSkillLineInfo`.
- RK7 / ST18: the rows' behaviour after a wipe is not proven; the first rows run records it.

## 8. Coverage check (Opus, 2026-11-07)

Board task BS1. An independent inventory of the module (21 registered names, 3438 lines of C++) against `sql/base`: every entry naming
one of the scripts, the instance's entries (the runes, the doors, the braziers, the altar, Father Flame, the eggs, the pile, the
banner), the summons (Gizrul, the adds, the waves, Gyth, the spectators, the Hatchers, Solakar, the ogres, Urok) and the objects the
scripts touch; against `rows` on fork/1181dev.

### 8.1 Every row to its card

Read by a card: W2, W3, RM1-RM5, UD1-UD5, BH1-BH4, BH7-BH9, EM1-EM3, EM5-EM8, EM10-EM15, EM17, ST1-ST5, ST7, ST10-ST18, ST16b, RK1-RK9,
EG1-EG3, UR1-UR10, HA1-HA4, OM1-OM6, WY1-WY5, ZI1, ZI2, ZI4, VG1-VG3, VN1-VN9, BE1-BE5, BE7, BE8, NE1 (recorded), T4, X1, X2 (ST6 recorded,
E). No card: W1 (a log read for the lab), UR12, HA6, MS1, NE2, T1-T3, Q1 (base or GM-given); E: RM6, BH5, BH6, BE6, ST6 (recorded), ST9, ST19,
HA5, OM7, WY6, WY7, ZI3, VG4, BE9, BN1; U: RM7, UD6, EM4, EM9, EM16, ST8, ST20, RK10, UR11.

### 8.2 Rows defects and module defects

Rows defects (2): D16 medium (the Ogre Magus's spell list zeroed by `rows:52`; it also strips the C++ Magus where `rows` rides along;
fix: leave `spell_list_id` alone); D17 low (one 'unhandled locktype' console line per Eggscilloscope cast on a rows world; fix: stop
effect 0's OPEN_LOCK reaching the engine on 175124, e.g. a spell_script_target / effect override, so FERR stays clean). Rows doc
defect: the header's "mod-blackrock-spire is the switch ... `module unload`" (`rows:5-8`) is stale since. The rows carry
the meant behaviour where the C++ is wrong (D6, D10, D11's empty altar); they must stay so when BS2 fixes the C++.

Module defects, the **BS2 list** (a fix on a branch off fork/1181dev 830e5344d):
1. `emb:156-159`: `StartWarlocksCombat` dereferences `m_summoners.end()` when the altar has no user: a crash. **High** (the H3
   patch exists, unapplied). Fix: return when the set is empty (apply H3).
2. `emb:68`: the altar's users kept as raw `Player*` in a `std::set`: a user logging out mid-ritual leaves a dangling pointer.
   Medium (H3). Fix: keep `ObjectGuid`s and look them up.
3. `emb:385-393`: a wipe in the add phase leaves the encounter SPECIAL; the incarcerators never evade, never cage again, the altar
   is dead for the instance (D10, B123). Medium. Fix: the incarcerators' JustReachedHome sets FAIL and recages (as the rows do).
4. `emb:124-132`: `RefreshAltar` dereferences the altar without a null check. Low.
5. `emb:146`: `m_pInstance` used without a check. Low.
6. `emb:88-99`, `emb:260-264`: an empty incarcerator list (none within 35 yd at reset) frees him at once. Low.
7. `inst:433-447`, `inst:562-616`: a stadium FAIL does not stop the dialogue or its timers; a step queued at the FAIL still runs
   (waves counted, the combat door toggled with Nefarius gone). Medium (ST18 records it). Fix: stop the dialogue in the FAIL branch.
8. `inst:522-527`: Gyth's and Rend's deaths decrement `mobsAlive` without the summon check of the waves; `uint8` wraps. Low.
9. `inst:155-204`: `m_uiBeastGUID` not initialized in the constructor (`at_ubrs_the_beast` reads it). Low.
10. `inst:405-411`, `emb:185-198`: the Emberseer runes toggled (not set) at both the liberation and the death: a state flip, not a
    state. Low.
11. `uro:99-103`, `uro:189-192`: the challenge stays active after Urok; the ogres `AttackStart` every player of the map. Low.
12. `uro:174`, `uro:216`: `guidCurrentUnderlings` / `guidMound` not initialized. Low.
13. `uro:216-291`: an ogre despawning after 600 s out of a fight is never counted: the challenge stuck (UR11). Low.
14. `voo:53-62`: Reset does not restore Voone's virtual items (D6). Low.
15. Dead fields: `m_bPulledByPet` (Omokk, Wyrmthalak, Zigris, Vosh'gajin, the Beast, Smolderweb), Zigris's unused Healing Potion
    and Hooked Net (`zig:34-35`), Omokk's enrage TODO (`omo:40`). Trivial.
16. `smo` (109 lines) compiled, never registered (`ldr:31-42`). Low (cleanup: remove it).
17. `hal:80`: the death emote hard-coded (and "gutteral"); a broadcast text belongs there. Low.
18. `inst:975-986`: `at_ubrs_the_beast` has no GM check (a GM walking in pulls the Beast); the rows copy it (flags 1). Low.
19. README "Module off" lists losses the rows now carry. Low (doc).
20. `inst:398-404`, `inst:418-449`: 175705 and 164726 toggled, never spawned (data): the combat door of Emberseer and Gyth's entry
    door do nothing on either world. Low.
21. `inst:458-469`: SOLAKAR FAIL never set: a wipe never resets the rookery (RK7). Low.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every once-only line `mn 1 mx 1`; the summons `seen` with exact counts (2, 7, 10 + 2, the wave sizes); every forbid has its window; the doors and runes read before and after; EM15, VN9 (C++), UR8, EG3 (rows) read red today |
| 2. GM-set vs played | played: the walks, the crossings (2046, 2026, 2066), the pulls, the altar's three clicks, Father Flame's use, the Eggscilloscope, the pile's cast, the banner's use, the skinning, the logout / release. GM-set: unbind, level, items (12344, 12533, 12144), the trash clear, the door kills of Setup, the room kills of Rooms2-6, Drakkisath's `.die`, the health pushes, the gated kills, the evades by GM on |
| 3. places a player cannot reach | no `.go` past a shut door; the UBRS cards open the door by UD1; a door toggled by GM only as FALLBACK, a premise failure then |
| 4. which world | W2 in every Setup, W3 recorded; the header names each card's C++ and rows run |
| 5. shortcut kills | the room and door kills are GM-set and said; the boss deaths are gated kills after the read windows; the death reads (RM2, RM3, EM13, ST14, UR6, HA3, HA4) read the death itself |
| 6. anchored windows | `a`, `h1`, `h2`, `e`, `e0`, `d`, `s`..`s3`, `r1`..`r7`, `w1`..`w7`, `l`, `l7`, `k1`..`k8`, `u1`, `o`, `x`, `x2`, each set by the act and ending inside its step |
| 7. scaled | nothing scaled; the stadium's 60 s waves and the rookery's 30-40 s run at full length |
| 8. what the card does not see | the E and U rows (section 3); the leashes (D1, D2); Bannok (D12); a group's Shield Bash (D7); an instance reload |
| 9. console errors | FERR from Setup in every card (EG3 red on rows by design) |
| 10. staleness | `depends` = the module, `rows:Blackrock-Spire`, `trt:crates/trt/` |

## Counts

145 mechanic rows: M 123, E 13 (RM6, BH6, ST6, ST9, ST19, HA5, OM7, WY6, WY7, ZI3, VG4, BE9, BN1), U 9 (RM7, UD6, EM4, EM9,
EM16, ST8, ST20, RK10, UR11) (W1-W3, RM1-RM7, UD1-UD6, BH1-BH9, EM1-EM17, ST1-ST20, ST16b, RK1-RK10, EG1-EG3, UR1-UR12, HA1-HA6, OM1-OM7,
WY1-WY7, ZI1-ZI4, VG1-VG4, VN1-VN9, BE1-BE9, BN1, MS1, NE1, NE2, T1-T4, Q1, X1, X2). 114 M read by a card (NE1 recorded, not
asserted; ST6 is E and recorded), 9 M with no card (W1, UR12, HA6, MS1, NE2, T1-T3, Q1).
D: 19 (D1-D19; rows defects 2: D16 medium, D17 low; module wrong 2: D6, D10; open 1: D19; accepted 6: D1, D2, D7, D9, D12, D13;
none 8: D3, D4, D5, D8, D11, D14, D15, D18).
BS2: 21 items (high 1: item 1; medium 3: items 2, 3, 7; low 15; trivial 1: item 15; doc 1: item 19).
Old cards: 25; kept 0; rewritten 12 (a18p, a18p1-a18p6, a18, a18k11, b220a, b220b, ar03); removed 13 (a18pc1-a18pc6, a18i3, a18k3,
b123p, a18k7, b220ac, b220bc, a18k8); all 25 retired by `bs_cards.py`.
New cards planned: 17 (bs-rooms, bs-ubrs-door, bs-emberseer, bs-stadium, bs-stadium-fail, bs-stadium-gyth-fail, bs-rookery, bs-rookery-away,
bs-rookery-egg, bs-urok, bs-halycon, bs-omokk, bs-wyrmthalak, bs-zigris, bs-voshgajin, bs-voone, bs-beast), none built.
Expected reds: EM15 and VN9 on C++; UR8 and EG3 on rows (UR8 also on a C++ world where `rows` rides along). Open for the lab: ST18, RK7.
Rows: `rows` exists on fork/1181dev for all 21 names.
