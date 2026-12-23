# The Black Morass (map 269): the audit sheet

Opus 5.5, 2026-11-07 (board BM1, EPIC10.22). The `rows:` cites are on 1181dev 49144f1b9; they shift by 2 lines from `rows:343` once bm-rows (trt f1e469f2) is merged. Same structure as `test-cases/Blackrock-Spire/SHEET.md` and
`test-cases/Scholomance/SHEET.md`. the owner’s rule of 2026-11-01: a dungeon is covered by its module, every boss, event, scripted
NPC and object; measure the C++ first, then make the rows identical. Row ids (IN3, RO4, GE6 ...) are cited in the quotes of the
cards to be generated; D-numbers are the parity differences of section 1.27. It covers the whole module `modules/mod-black-morass`
(20 registered names from 5 `AddSC`): the instance (An Unknown Entity, the music, the fall out of the map); the trash of the Infinite
(the Frostbitten Bronze Soldier, the Dragonspawn, the Riftguard, the Riftweaver, the Whelp, the Timeripper and its guards, the
Rift-Lord), the Aqir and the swamp beasts; Chronar; the Harbinger of Death; Time-Lord Epochronos and his three shades; Rotmaw;
Mossheart; Antnormi; Chronormu; Commander Gerastrasz and his echo; Neto the Time Weaver on both of his maps (his show at the Caverns
of Time gate on map 1, his gossip on map 269); with them the base data those lean on (the base units, the way in, the GOs).

**Count:** 144 mechanic rows: M 125, E 13, U 6 (121 M read by a card, NE2 and CH1 recorded). **Cards: 18** (bm-instance, bm-soldier,
bm-dragonspawn, bm-riftweaver, bm-whelp, bm-timeripper, bm-aqir, bm-swamp, bm-chronar, bm-harbinger, bm-epochronos, bm-shades,
bm-rotmaw, bm-mossheart, bm-antnormi, bm-chronormu, bm-gerastrasz, bm-neto), none built. **Rows:** the whole module **exists** as
rows on fork/1181dev (`sql/d6/black_morass_as_rows.sql`, 591 lines, and `sql/d6/black_morass_neto_as_rows.sql`, 241 lines) for all
20 names; they need the core of 1181dev (SET_HEALTH on mana b6dc7775b, `instance_data_slot`, `map_player_script`, conditions 62 / 63),
all in 1181dev; whether i3 / w1 carry both files is a SELECT (6.5). **D: 25** (rows defect 1: low; module wrong 5; open 2; accepted 7;
none 10). **Module defects (BM2): 19 items** (high 1, medium 3, low 13, trivial 1, doc 1).

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (literal, for the lab) and lab questions (for the lab). Sources:

- **C++** = `modules/mod-black-morass/` on fork/1181dev 49144f1b9 (read by `git show fork/1181dev:<path>`; this worktree is
  tc/bm1-sheet off fork tc/cards-new-way 155257117, whose `src` differs; the module's last change is 408206133), 3113 lines of C++:
  `ldr` = `src/mod_black_morass_loader.cpp` (30 lines: conf `mod-black-morass.Enable`, default true (`ldr:19`); the "disabled ... no
  script registered" line (`ldr:21`); the five `AddSC` `ldr:24-28`: trash, chronormu, gerastrasz, instance, neto); `h` =
  `src/black_morass.h` (47); `inst` = `src/instance_black_morass.cpp` (73: `Initialize` `inst:22-33`, the guarded summon of 66003 at
  -1591.57 7106.07 23.73, CORPSE_DESPAWN; `OnPlayerEnter` `inst:35-41`, music 30274; `Update` `inst:43-55`, a player below z -281
  back to 269 -2002.5 6575.3 -154.938 o 5.7; the registration `inst:65-68`); `tra` = `src/black_morass_trash.cpp` (2130: the soldier
  `tra:17-106`, the dragonspawn `tra:108-192`, the riftguard `tra:194-288`, the riftweaver `tra:290-404`, the whelp `tra:406-487`, the
  timeripper `tra:489-580`, the rift-lord `tra:582-673`, the aqir `tra:675-851`, the swamp beasts `tra:853-944`, Chronar
  `tra:946-1056`, the Harbinger `tra:1058-1217`, Epochronos `tra:1219-1385`, the shades `tra:1387-1632`, Rotmaw `tra:1633-1764`,
  Mossheart `tra:1766-1923`, Antnormi `tra:1925-2045`, the registrations `tra:2046-2130`) with `src/black_morass_trash.hpp` (219: the
  spell ids; `hpp:188-218` two unused namespaces); `chr` = `src/boss_chronormu.cpp` (147, ids in `boss_chronormu.hpp`); `ger` =
  `src/boss_gerastrasz.cpp` (222, ids in `boss_gerastrasz.hpp`); `neto` = `src/black_morass_neto.cpp` (541: the ids `neto:20-38`,
  `Reset` `neto:81-104`, `UpdateAI` `neto:106-475` (map 269 `neto:108-118`; map 1 phases ONE `neto:125-141`, TWO `neto:143-211`,
  THREE `neto:213-268`, FOUR `neto:270-318`, FIVE `neto:320-385`, SIX `neto:387-422`, SEVEN `neto:424-470`), the gossip
  `neto:486-527`, the registration `neto:529-538`); README, `conf/mod-black-morass.conf.dist`.
- **rows** = fork/1181dev 49144f1b9: `rows` = `sql/d6/black_morass_as_rows.sql` (591 lines, written by the trt repo's
  `scripts/tier2/black_morass.py`; header `rows:1-29`, its deliberate differences `rows:15-29`; `ai_name` updates `rows:31-56`;
  conditions `rows:58-82`; broadcast 269001-269066 `rows:85-153`; `creature_ai_events` `rows:156-288`; `creature_ai_scripts`
  `rows:290-526`; `generic_scripts` `rows:527-565`; `map_player_script` 269001-269003 `rows:567-583`; `instance_data_slot` (269, 0,
  flags 4) `rows:585-590`) and `nrows` = `sql/d6/black_morass_neto_as_rows.sql` (241 lines, `scripts/tier2/black_morass_neto.py`;
  header `nrows:1-23` with its deviations (1)-(6); conditions `nrows:27-47`; events `nrows:79-89`; scripts `nrows:90-97`;
  `generic_scripts` `nrows:98-223`; `gossip_scripts` `nrows:224-228`; `gossip_menu` `nrows:230-234`; `gossip_menu_option`
  `nrows:236-241`). The restores are `sql/d6/black_morass_restore.sql` (55) and `sql/d6/black_morass_neto_restore.sql` (24), both "On
  a lab world (t1_*) only".
- **Core** (fork/1181dev): `CreatureAISelector.cpp` (a script found by name first, then `ai_name`); `ObjectMgr.h:674-683` (the
  `instance_data_slot` flags: 0x1 reset in progress, 0x2 encounter, 0x4 transient: back to 0 at load, 0x8 encounter special, 0x10
  save on done) and `InstanceData.cpp:85-96` (the load); b6dc7775b (SET_HEALTH on mana, the whelp's 1 %).
- **Same on both sides** (`sql/base` on fork/1181dev, parsed offline): `map_template` 269 (script `instance_black_morass`);
  `areatrigger_teleport` 1632 "Black Morass - Entrance" (level 58) at map 1 -8799.19 -4115.16 -200.0 r 70 to 269 -2002.5 6575.3
  -154.9, and 1629 the way out at 269 -2061.12 6635.97 -144.6 to map 1 -8756.8 -4191.3 -209.4; `creature_template` and `creature` of
  the module's entries and of the base units (1.1); `gameobject` of map 269 and of Neto's show on map 1 (1.2).
- **Old cards** = the 8 `card.toml` under `test-cases/The-Black-Morass/` (read; section 2).

World convention: ONE card per boss or event, the same file run on a C++ world (i1 / i2 / w2: mod-black-morass loaded)
and on a rows world (i3 / w1: the module not loaded, `rows` and `nrows` applied, the 1181dev core). The world picks the mode; the card
neither cleans nor switches it: no `module load/unload`, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` / `i3` twin,
no `.event`. The C++ is the reference unless proven wrong (A16); a red rows run beside a green C++ run is a rows defect (section 8.2).
Where the C++ is proven wrong the card is written to the meant behaviour and the expected reds are listed (section 5). A premise
failure is "nelze posoudit", not red. Every card lists both of its runs (green once on a C++ world and once on a rows world).
Both rows headers still say "mod-black-morass is the switch ... `module unload mod-black-morass`" (`rows:5-8`, `nrows:5-8`): stale
since (a doc defect, 8.2); no card unloads.

**World proof.** One read in every Setup, W2: `.npc aiinfo` at the card's module unit, its `AIName: ` reply waited for. A C++ world
shows the module's class (`npc_frostbitten_bronze_soldierAI`, `npc_infinite_dragonspawnAI`, `npc_infinite_riftguardAI`,
`npc_infinite_riftweaverAI`, `npc_infinite_whelpAI`, `npc_infinite_timeripperAI`, `npc_infinite_riftlordAI`, `npc_aqir_addAI`,
`npc_swamp_mobAI`, `boss_chronarAI`, `boss_harbingerAI`, `boss_epochronosAI`, `npc_shadeAI`, `npc_rotmawAI`, `npc_mossheartAI`,
`npc_antnormiAI`, `boss_chronormuAI`, `boss_gerastraszAI`, `npc_logistical_officerAI`; the spelling read from the class names of the
source, the last one confirmed by a46c), a rows world `CreatureEventAI`. Every card reads W2 at its own unit: the spawned one where it
stands, the summoned one right after its summon (GM on). bm-instance reads it at the Swamp Python 2562798, the module unit nearest the
Entity's spot (72 yd). W3 (the AI name) is recorded in the same reply.

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes or an event / a chance, **U** unobservable
(the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.
Marks: `a` the pull (One's first swing), `h1`, `h2` ... the health pushes, `e` an evade (GM on), `d` a death, `s` the crossing of 1632,
`x` the way out, `r` the way back in, `f` the fall, `n` a summon, `c` Rotmaw's consume, `g` a gossip pick; others named in 5.1. The
lab facts the windows lean on: i2 / i3 `Instance.UnloadDelay` 20000 ms; wire.log omits melee; the host caps a walk at 150 yd.

## 1. Inventory

### 1.1 Units (map 269 unless said, `sql/base`)

| Entry | Name | Script / AI on a C++ world | On a rows world | Spawns | Notes |
|---|---|---|---|---|---|
| 66003 | An Unknown Entity | base (no AI), summoned by `inst:22-33` | summoned by 269003 (`rows:533-534`) | summoned once | 9999 hp, not selectable |
| 50109 | Frostbitten Bronze Soldier | `npc_frostbitten_bronze_soldier` (`tra:17-106`) | EventAI 5010901-5010904 | **none** | summoned by the card |
| 65100 | Infinite Dragonspawn | `npc_infinite_dragonspawn` (`tra:108-192`) | EventAI 6510001-6510003 | 21 | |
| 65127 | Infinite Dragonspawn | the same | EventAI 6512701-6512703 | **none** | summoned by the card |
| 65123 | Infinite Dragonspawn | base (the Timeripper's guard) | base | summoned by 65104 | |
| 65101 | Infinite Riftguard | `npc_infinite_riftguard` (`tra:194-288`) | EventAI 6510101-6510104 | 8 | |
| 65102 | Infinite Riftweaver | `npc_infinite_riftweaver` (`tra:290-404`) | EventAI 6510201-6510206 | 5 | |
| 65103 | Infinite Whelp | `npc_infinite_whelp` (`tra:406-487`) | EventAI 6510301-6510305 | 8 | |
| 65104 | Infinite Timeripper | `npc_infinite_timeripper` (`tra:489-580`) | EventAI 6510401-6510404 | **none** | summoned by the card |
| 65105 | Infinite Rift-Lord | `npc_infinite_riftlord` (`tra:582-673`) | EventAI 6510501-6510505 | 2 (2562920 at -1513.3 6885.6 -232.6, 2562921 at -1394.5 7084.9 -165.0) | |
| 65107-65109 | Aqir Cleric, Warrior, Drone | `npc_aqir_add` (`tra:675-851`) | EventAI 65107xx-65109xx | **none** | summoned by the card |
| 65115 | Aqir Larva | base | base | the Harbinger's | |
| 65120 | Poison Cloud | base | base | the Drone's | |
| 65110-65112 | Swamp Python, Crocolisk, Tarantula | `npc_swamp_mob` (`tra:853-944`) | EventAI 6511001, 6511101, 6511201 | 68, 65, 42 | |
| 65113 | Chronar | `boss_chronar` (`tra:946-1056`) | EventAI 6511301-6511307 | 1 (2562926 at -1446.78 6979.49 -230.21) | 44104 hp |
| 65114 | Harbinger of Death | `boss_harbinger` (`tra:1058-1217`) | EventAI 6511401-6511412 | **none** | 55987 hp, summoned by the card |
| 65116 | Time-Lord Epochronos | `boss_epochronos` (`tra:1219-1385`) | EventAI 6511601-6511607 | 1 (2562922 at -1441.63 6984.11 -14.32) | 50187 hp |
| 65117-65119 | Echo of the Lich King, of Kael'thas Sunstrider, of Lady Vashj | `npc_shade` (`tra:1387-1632`) | EventAI 65117xx-65119xx | summoned by 65116 | 10684 hp each |
| 65122 | Rotmaw | `npc_rotmaw` (`tra:1633-1764`) | EventAI 6512201-6512205 | 1 (2577960 at -2095.36 7410.7 24.6) | 46912 hp |
| 65124 | Mossheart | `npc_mossheart` (`tra:1766-1923`) | EventAI 6512401-6512412 | 1 (2577961 at -1880.32 6904.04 26.2, a waypoint walker) | 53951 hp |
| 65125 | Antnormi | `npc_antnormi` (`tra:1925-2045`) | EventAI 6512501-6512508 | 1 (2563178 at -2026.86 7121.71 22.6) | 60465 hp |
| 50117 | Chronormu | `boss_chronormu` (`chr`) | EventAI 5011701-5011707 | **none** | 102621-102641 hp, summoned by the card |
| 50080 | Commander Gerastrasz | `boss_gerastrasz` (`ger`) | EventAI 5008001-5008007 | **none** | 52437 hp, summoned by the card |
| 50088 | Echo of Gerastrasz | base (driven by `ger`) | EventAI 5008801 (under 43001 since bm-rows) | the Commander's | 10632 hp |
| 65130 | Neto the Time Weaver | `npc_logistical_officer` (`neto`) | EventAI 6513002-6513004, gossip menu 65130 | 2 (2569315 on 269 at -1532.3 7114.52 24.44; 2567870 on map 1 at -8472.01 -4218.49 -214.44) | |
| 65131-65137 | Neto's guests (Go'el 65131 and five more) | base, driven by `neto` | base, driven by `nrows` | summoned on map 1 | Go'el: unit_flags 768, faction 29 |
| base | Snake 2914 x28, Medivh 50105, Time Anomaly 50106 x49, Drifting Avatar 61316, Temporal Dust 61317 x16, Echo of Time 61318 x5, Epidamu 61575, Bronze Defender 65126 x3, Injured Bronze Defender 65128 | base | base | | T1 |

Nine of the module's entries (50109, 65127, 65104, 65107-65109, 65114, 50117, 50080) have **no spawn** in `sql/base`: the cards summon
them with GM on (setup, said); SELECT 6.1 confirms on the world. BM2 item 19.

### 1.2 Objects

| GO | Where | Role | Read by |
|---|---|---|---|
| 2010865 sand wall | guid 4013209 at -1432.9 7002.1 -14.36 (about 20 yd from Epochronos, 150 yd from Neto) | removed at Epochronos's death (EP9); Neto seen on 269 within 50 yd of one (NE4, NE5) | EP9, NE5 |
| 3000513 force field | **no spawn on 269** | the Harbinger removes one within 100 yd every update | HB3 (U) |
| 180322 Ghost Gate | **no spawn on 269** | Epochronos removes one within 75 yd at his death | EP10 (U) |
| 1000027 x2, 2003311 x8, 2004322, 2004323 | map 269 | base | T3 |
| 3000205 "Portal to Goldshire" | map 1, guids 5000101 (-8480.5 -4221.2), 5000102 (-8464.5 -4223.1) | the spot a guest walks to and leaves from | NE1 |
| 2010853 | map 1, guid 5000099 (-8473.5 -4227.9) | the blue portal Neto faces | NE1 |
| 2002582 / 2002585 / 2002588 / 2002583 / 2002587 | summoned on map 1 | the guest's portal per pick | NE1 |

### 1.3 The way in

`areatrigger_teleport` 1632 puts a player of level 58+ at -2002.5 6575.3 -154.9 (map 269), the entrance. Map 269 has no door: every
place is reachable by walking. The host caps one walk at 150 yd, so a card reaches a far spot by `.go xyz` hops of at most the
remaining way (GM setup, said; FALLBACK none needed: no shut door is skipped). Neto's show is on map 1 at the gate, 330 yd from the
trigger.

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the startup line names the module's state | `ldr:21` / the registered line | no line (the module is not loaded) | none: a log read for the lab (6.7) | M | = by design | none |
| W2 | the module at the card's unit | `.npc aiinfo`: the class (world proof) | `(...CreatureEventAI)` | pick the unit by name, `.npc aiinfo`, `wait_for` the reply 20 s; either class is the premise, the class names the world | M | by world | all 18 |
| W3 | the AI name the same reply records | `AIName:  - ` on a restored world, `EventAI` where `rows` rides along | `AIName: EventAI` | the same reply, recorded | M | = / by world | all 18 |

### 1.5 The instance, "IN", and the sounds, "SN"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| IN1 | the first player in: one An Unknown Entity 66003 at -1591.57 7106.07 23.73 | `inst:22-33` (Initialize, guarded) | 269003 under 10026909 (`rows:533-534`, `rows:579-583`), slot 0 set to 1 | a hop to the spot after s; `.npc near 30` lists exactly one 66003; wire `seen 66003` `mn 1 mx 1` s..s+40 | M | D1 | bm-instance |
| IN2 | out and back in to the same instance within the unload delay: still one | the map keeps its instance script | slot 0 is 1: 10026909 false | the way out (x, X2), back in at x+8 (r); `.npc near 30` exactly one 66003 at the spot | M | = | bm-instance |
| IN3 | the instance unloaded (no player for longer than `Instance.UnloadDelay` 20 s) and loaded again: one Entity again | a new map, `Initialize` again | slot 0 transient (flags 4, `ObjectMgr.h:674-683`, `InstanceData.cpp:85-96`): back to 0 at load, re-summoned by the next player | out (x2), 45 s on map 1, back in (r2); `.npc near 30` exactly one 66003 | M | = | bm-instance |
| IN4 | a player below the map (z below -250 in zone 2366): the core's undermap rule lands him alive at the zone's graveyard, Caverns of Time -8453.4 -4690.7 -202.9 on map 1 (`game_graveyard_zone` 945 in sql/base, 145 since `20260803161618_world.sql`), with half his health | the core (`Player.cpp:8214-8222` ZFelldownLimit -250, `MovementHandler.cpp:1143-1170` health / 2, RepopAtGraveyard); BM2 item 21 (ecc873f73) drops `inst:43-55`, the -281 check it shadowed | the same core rule; 269001 and condition 26902 dropped by trt bm-rows-r2 | GM off, health full (`h0=100`, fh); `.go xyz -1591.6 7106.1 -290 269` (said: the fall's premise) (f0); after the landing `.gps`, said again until it answers (gf, REVIEW-bm-in4 C2): `Map: 1 (`, the lua read (fr) within 10 yd of the graveyard, the lowest UnitHealth since the landing at most 60 % of UnitHealthMax (about half, REVIEW-bm-in4 C3), alive; console `[UNDERMAP/Teleport]` f0..f0+12 (recorded beside the landing: it is logged before the repop, REVIEW-bm2 C3) | M | = | bm-instance |
| IN5 | a server restart: one Entity in the restored instance | `Initialize` at load | slot 0 transient | none: a restart (b120b's leg) | U | = | none |
| SN1 | the music and sounds: 30274 to a player entering (`inst:35-41` / 269002 `rows:531`), Antnormi's 30246 / 30247 / 30248, the soldier's 7 / 6931, Chronormu's 8698 | as listed | as listed | none: wire.log logs no music or sound packet (lab question 7.1); recorded where the packet shows | E | = | none |

### 1.6 The Frostbitten Bronze Soldier (50109), "SO"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SO1 | he lies as dead at 1 hp, rooted, no melee | `tra:28-34` (Reset) | 5010901 (`rows:159`, scripts `rows:294-298`) | after n: `.npc info` health 1 (the reply recorded), `UnitHealth('target')` ≤ 1 % (r217: the soldier picked again before the read) | M | = | bm-soldier |
| SO2 | a player within 12 yd: one of his five pleas, once | `tra:48-88` (no LOS check, once per Reset) | 5010904 (`rows:162`, `rows:307-308`, generic 269004 / 269005) | One walks from 20 yd to 8 yd (p): `say by 50109` `mn 1 mx 1` p..p+5; away to 20 yd and back (p2): none p2..p2+5. r217: he is summoned with GM invisible (the C++ plea went off at a visible GM's feet, BM2 item 22) | M | = | bm-soldier |
| SO3 | touched: the shatter emote and his death | `tra:40-45` (Aggro) | 5010903 (`rows:161`, `rows:304-306`) | One's swing: the emote and `hp- 50109 0` p..ae `mn 1` (r217: he dies at the swing, before the mark a) | M | = | bm-soldier |
| SO4 | an evade: lying again | Reset | 5010902 | none: he dies at his first aggro, no evade to see | U | = | none |

### 1.7 The Infinite Dragonspawn (65100, 65127) and Riftguard (65101), "DS", "RG"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DS1 | aggro: one of two lines, two times in three | `tra:128-140` | 6510001 / 6512701 (ch 67) | recorded: `say by 65100` a..a+2 `mx 1` | E | = | bm-dragonspawn (recorded) |
| DS2 | death: his yell half the time | `tra:149-152` | 6510002 / 6512702 (ch 50) | recorded d..de (r243: the window runs to the end mark, after the kill's `.gps` barrier reply, so the chat log has a line in it) | E | = | bm-dragonspawn (recorded) |
| DS3 | at 1 s, then every 10 s: Rend 16509 on a victim without it, else Cleave 19642 | `tra:160-180` | 6510003 (`rows:165`, `rows:311-312`, condition 26910) | `start 16509 by 65100` a..a+3 `mn 1`; `start 19642 by 65100` `aura+ player 16509`+9..+12 `mn 1` (r241: counted from the first Rend that lands; hold 25 s, heals at 7 and 17) | M | = | bm-dragonspawn |
| DS4 | 65127 the same AI (no spawn) | the same | 6512701-6512703 (`rows:166-168`) | n2 (summoned at the spot), the same two windows from a2 (r241: the Cleave from the first landed Rend, +9..+12 s); r223: 65127 reads dead to the client (`dynamic_flags` 32, item 19), so every pick of him is gated on his name and `UnitHealthMax` 16524 (the 65100 corpse has 14220), and Dragon2Death picks him by the attacker acquire (ClearTarget, his next swing) and says one flagged `.die` (premise `dlpick2=yes`; `dead=` recorded) | M | = | bm-dragonspawn |
| RG1 | aggro: one of two lines, two times in three | `tra:216-228` | 6510101 (ch 67) | recorded, `mx 2` (r227: the pair aggroes together, one line per Riftguard, two in the same ms) | E | = | bm-dragonspawn (recorded) |
| RG2 | death: his yell half the time | `tra:237-240` | 6510102 (ch 50) | recorded | E | = | bm-dragonspawn (recorded) |
| RG3 | Echoing Roar 10967 at 5 s, then 30 s | `tra:210`, `tra:268-274` | 6510104 (`rows:172`) | `start 10967 by 65101` a+4..a+7 `mn 1` | M | = | bm-dragonspawn |
| RG4 | Rushing Charge 22911 at a caster from 5 s, then 15 s, with "Your pathetic magic means nothing!" | `tra:211`, `tra:245-262`: any player casting within 50 yd | 6510103 (`rows:171`): his victim casting | One (the victim) starts a cast-time spell at a+6 (k), 24 yd back from the pair (west) by a marked GM `.go xyz` (r227: Charge has an 8-25 yd range, a combat distance, so 13.1-30.1 yd centre to centre with the Riftguard's 3.6 reach, `CreatureAI.cpp:116-119` refuses it in melee; review bm-pali-r227: 18 yd left 0.6 s of chase under a 500 ms EventAI tick; -1469.6 6968.4 -187.64, one floor within 2 yd, a clear line from the pair, `vmapfloor`): `start 22911 by 65101` k..k+3 `mn 1` and the line; `when` the cast's class read is Paladin (r217: n/a on a Warrior) | M | D3 | bm-dragonspawn |

### 1.8 The Infinite Riftweaver (65102) and Rift-Lord (65105), "RW", "RL"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RW1 | aggro: one of two lines, two times in three | `tra:318-328` | 6510201 (ch 67) | recorded | E | = | bm-riftweaver (recorded) |
| RW2 | death: his yell half the time | `tra:337-340` | 6510202 (ch 50) | recorded | E | = | bm-riftweaver (recorded) |
| RW3 | Time Stop 23171 on his victim at 20 s, then 20 s, with "The timeways are ours to command!" | `tra:308`, `tra:346-356` | 6510203 (`rows:175`, `rows:324-325`) | `aura+ <One> 23171` a+19..a+22 `mn 1` and the line | M | = | bm-riftweaver |
| RW4 | Shadow Shock 20603 at 12 s, then 12 s | `tra:309`, `tra:360-366` | 6510204 | `start 20603 by 65102` a+11..a+14 `mn 1` | M | = | bm-riftweaver |
| RW5 | Darken Vision 5514 at 10 s, then 24 s | `tra:310`, `tra:372-378`: a victim within 10 yd | 6510205: his victim | a+9..a+12 `mn 1` (One in melee) | M | D4 | bm-riftweaver |
| RW6 | Mind Blast 10947 at 12 s, then 12 s | `tra:311`, `tra:384-390` | 6510206 | a+11..a+14 `mn 1`, a+23..a+26 `mn 1` | M | = | bm-riftweaver |
| RL1 | aggro: Demoralizing Shout 19778; taken, his line half the time | `tra:604-613` | 6510501 (`rows:188`, `rows:356-357`) | `start 19778 by 65105` a..a+2 `mn 1`; the line recorded | M | = | bm-riftweaver |
| RL2 | death: "Impossible..." half the time | `tra:617-620` | 6510502 (ch 50) | recorded | E | = | bm-riftweaver (recorded) |
| RL3 | Whirlwind 24236 at 6 s, then 6 s | `tra:599`, `tra:628-634` | 6510503 | a+5..a+8 `mn 1`, a+11..a+14 `mn 1` | M | = | bm-riftweaver |
| RL4 | Demoralizing Shout at 16.5 s, then 16.5 s, with "Your courage fails!" | `tra:600`, `tra:640-647` | 6510504 | a+15..a+18.5 `mn 1` and the yell | M | = | bm-riftweaver |
| RL5 | Thunderclap 8732 at 15 s, then 15 s | `tra:601`, `tra:653-659` | 6510505 | a+14..a+17 `mn 1` | M | = | bm-riftweaver |

### 1.9 The Infinite Whelp (65103), "WH"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| WH1 | it starts at 1 % mana | `tra:421-425` (Reset) | 6510301 (`rows:179`, SET_HEALTH on mana b6dc7775b) | `UnitMana('target') / UnitManaMax('target')` ≤ 2 % before a | M | = | bm-whelp |
| WH2 | in combat, every 3 s: 150 mana for it | `tra:452-474` | 6510303 (`rows:181`, `rows:332`) | the ratio read at a+1 and a+10: up by 3 x 150 ± 150 | M | = | bm-whelp |
| WH3 | the same tick: 5 % mana to every player within 20 yd | `tra:458-470` | 6510303 → 269006 (`rows:333`, `rows:535`) | One (a Paladin, 4.) spent to half mana before a; `UnitMana('player')` up by 5 % of max per 3 s, a+1..a+10: 2-4 ticks of floor(5 % of max), half a tick out (r292: 2 ticks read 228 on a 2282 max, under the old 10 % bound of 228.2; rows 6510303 ran on the 500 ms grid, period 3.0-3.6 s, bm-rows-r3 makes it precise); `when` the read says the spend is set (`spend=set`: a mana class at half mana, its regen read; r217: n/a on a Warrior; Opus review: a failed spend is the Mana step's premise, never a WH3 red; r227: m2 is held at m1's own time + 9 s, so the window is always 9 s; the read logs its length `dt`: a 4th tick in a window over 9 s can put q just over 20 %) | M | = | bm-whelp |
| WH4 | over 75 % mana: its warning emote, once a cycle | `tra:435-439` | 6510304 (`rows:182`, phase 1) | the emote `mn 1 mx 1` in a..a+T (T from its max mana, 6.3) | M | = | bm-whelp |
| WH5 | full: Arcane Explosion 26643, its mana gone, half its health | `tra:441-450` | 6510305 (`rows:183`, `rows:336-339`) | `start 26643 by 65103` `mn 1` in a..a+T+5; its health ratio about half and mana ≤ 2 % at +2 | M | = | bm-whelp |
| WH6 | an evade: 1 % mana again | Reset | 6510302 (`rows:180`) | GM on at a+20 (e), the mana ratio ≤ 2 % at e+10 | M | = | bm-whelp |

### 1.10 The Infinite Timeripper (65104), "TR"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TR1 | Shadowguard 19312 kept on him, in and out of combat | `tra:541-546` | 6510401, 6510403, 6510404 (`rows:184-187`) | `.list auras` at n+3 and a+5 shows 19312 | M | = | bm-timeripper |
| TR2 | at his first update: two Infinite Dragonspawn 65123 at -1422.32 6910.95 -138.01 and -1414.38 6896.57 -138.07, immune to creatures, he too | `tra:548-566` | 6510401 (`rows:340-345`, generic 269007) | wire `seen 65123` `mn 2 mx 2` n..n+5 | M | = | bm-timeripper |
| TR3 | no melee | `tra:575-577` (commented out) | command 42 (`rows:342`) | none: wire.log omits melee | E | = | none |
| TR4 | in combat he follows his victim | no combat-movement switch: the core's chase | no command 43 (bm-rows; was "no combat movement", `rows:343`, `rows:351`: he stood) | `.gps` on him, then One backs off to 15 yd (b); `.gps` on him at b+6: moved ≥ 5 yd (r217: he follows during the step back, so the first read is before it) | M | = (once bm-rows is applied; D5) | bm-timeripper |
| TR5 | an evade: his guards gone and two summoned again | `tra:508-535`: the list holds `GetGUIDLow()` as an ObjectGuid, never found: the old guards stay | 6510402 (`rows:185`, `rows:346-353`) | GM on at a+10 (e): the evade itself (`move 65104 run to -1418.0 6903.0`, the run home; Opus review: no `aura- 65104 19312` alternative, Shadowguard's charges run out in the fight) e0..e0+12; back at e+20: `.npc near 30` lists exactly two 65123. r217: on C++ he never evades (`tra:575-577`, BM2 item 20), so D6 is not reached there | M | D6 | bm-timeripper |

### 1.11 The Aqir (65107 Cleric, 65108 Warrior, 65109 Drone), "AQ"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AQ1 | the Cleric: no melee, Shadowform 15473 kept | `tra:714-717` | 6510701, 6510702 (`rows:193-194`) | `.list auras` at the Cleric shows 15473 at a+3 | M | = | bm-aqir |
| AQ2 | the Cleric: Mind Blast 26048 at 1 s, then 8 s | `tra:696`, `tra:719-725` | 6510703 | `start 26048 by 65107` a..a+3, a+8..a+11 `mn 1` each | M | = | bm-aqir |
| AQ3 | the Cleric: Heal 11642 on a friend under 75 % within 15 yd, from 15 s, then 15 s | `tra:697`, `tra:729-741` | 6510704 | the Warrior pushed to 70 % at a+12 (h1); `start 11642 by 65107` a+14..a+18 `mn 1` | M | = | bm-aqir |
| AQ4 | the Cleric: Power Word: Shield 10901 on the most hurt friend within 15 yd at 1 s, then 7.5 s | `tra:698`, `tra:745-757` | 6510705 | the Warrior pushed to 70 % (h1): `start 10901 by 65107` h1..h1x `mn 1` (r217: with no friend hurt there is no target) | M | = | bm-aqir |
| AQ5 | the Warrior: Shadow Strike 22574 at 1 s, then 10 s | `tra:699`, `tra:768-774` | 6510801 | a..a+3, a+10..a+13 `mn 1` each | M | = | bm-aqir |
| AQ6 | the Warrior: Piercing Shadow 16429 at every player within 35 yd at 5 s, then 15 s | `tra:700`, `tra:780-797` | 6510802 → 269009 | `aura+ <One> 16429` a+4..a+9 `mn 1` (the aura after the 2 s cast, r217) | M | = | bm-aqir |
| AQ7 | the Drone: Poison Bolt Volley 24099 at 5 s, then 12 s | `tra:701`, `tra:810-816` | 6510901 | a+4..a+7 `mn 1` | M | = | bm-aqir |
| AQ8 | the Drone: a Poison Cloud 65120 at its victim casting Plague Cloud 23861, at 2 s, then 10 s | `tra:702`, `tra:820-833` | 6510902 → 269010 | `aura+ <One> 23861` a+1..a+5 `mn 1` (r217: the cloud unit is not sent to the client, no `seen 65120`) | M | = | bm-aqir |

### 1.12 The swamp beasts (65110 Python, 65111 Crocolisk, 65112 Tarantula), "SW"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SW1 | the Python: Poison 24097 at 21 s, then 21 s | `tra:870`, `tra:884-890` | 6511001 (`rows:202`) | a1+20..a1+23 `mn 1` | M | = | bm-swamp |
| SW2 | the Crocolisk: Wound 16549 at 10 s, then 10 s | `tra:871`, `tra:900-906` | 6511101 | a2+9..a2+12, a2+19..a2+22 `mn 1` each | M | = | bm-swamp |
| SW3 | the Tarantula: Paralyzing Poison 3609 at 35 s | `tra:872`, `tra:916-922` | 6511201 | a3+34..a3+37 `mn 1` | M | = | bm-swamp |

### 1.13 Chronar (65113), "CR"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CR1 | aggro: his yell | `tra:975-978` | 6511301 (`rows:205`) | the yell a..a+2 `mn 1 mx 1` | M | = | bm-chronar |
| CR2 | death: "Too soon..." | `tra:980-983` | 6511302 | the say d..d+2 `mn 1` | M | = | bm-chronar |
| CR3 | Battle Shout 18328 at 5 s, then 60 s | `tra:969`, `tra:990-996` | 6511303 | a+4..a+7 `mn 1`; none a+8..a+60 | M | = | bm-chronar |
| CR4 | Mortal Strike 13737 at 18 s, then 18 s | `tra:970`, `tra:1002-1008` | 6511304 | a+17..a+20 `mn 1` | M | = | bm-chronar |
| CR5 | Sweeping Slam 12887 at 25 s, then 25 s, with his yell | `tra:971`, `tra:1014-1022` | 6511305 | a+24..a+27 `mn 1` and the yell | M | = | bm-chronar |
| CR6 | Spell Reflection 22067 at 17 s, then 10-17 s, with "Your magic turns against you!" | `tra:972`, `tra:1029-1037` | 6511306 | a+16..a+19 `mn 1` and the yell | M | = | bm-chronar |
| CR7 | under 35 %: Enrage 28131 and "Enough playing around, this ends now!", once | `tra:1040-1046` | 6511307 (`rows:211`) | push to 33 % (h1): `aura+ 65113 28131` h1..h1+3 `mn 1`, the yell `mx 1` to d | M | = | bm-chronar |

### 1.14 The Harbinger of Death (65114), "HB"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HB1 | aggro: his yell and a whisper to every player | `tra:1090-1100` | 6511401 (`rows:212`, `rows:385-386`) | the yell and the whisper a..a+2 `mn 1` each | M | = | bm-harbinger |
| HB2 | death: "Hul bala miz rilakich..." and a whisper to every player | `tra:1104-1116` | 6511402 | d..d+2 `mn 1` each | M | = | bm-harbinger |
| HB3 | a force field 3000513 within 100 yd removed, every update | `tra:1120-1123` | 6511403, 6511404 (1 s) | none: no 3000513 spawn on 269 (1.2) | U | = | none |
| HB4 | Veil of Shadow 28440 at 5 s, then 15 s | `tra:1086`, `tra:1128-1136` | 6511405 | a+4..a+7 `mn 1`, a+19..a+22 `mn 1` | M | = | bm-harbinger |
| HB5 | Shadow Bolt Volley 25586 per 20 % lost | `tra:1140-1149`: every 20 % lost since the last | 6511406-6511409 at 80 / 60 / 40 / 20 % | pushes to 79 / 57 / 35.5 / 13 % (h1-h4, Opus review 218ebd567: the C++ volleys only more than 20 below the last volley's float, so 59/39/19 made h2/h4 a coin toss): `start 25586 by 65114` `mn 1 mx 1` in each h..h+4 | M | D7 | bm-harbinger |
| HB6 | under 50 %: five Aqir Larvae 65115 around his victim, on him with 100 threat; his yell and a whisper | `tra:1151-1176` | 6511410 (`rows:396-402`) | at h2 (59 → 49 %, its own push h2b): `seen 65115` `mn 5 mx 5` h2b..h2b+4, the yell and whisper; the five kills are their own step LarvaeKill (r243: by the attacker acquire, so a failed clean-up cannot cut HB6); the pushes are plain (no crit) | M | = | bm-harbinger |
| HB7 | under 35 %: Shadowform 16592, Shadow Burst 28447 and his yell, once | `tra:1180-1196` | 6511411 | push to 34 % (h3b): `aura+ 65114 16592`, `start 28447` read from the 35.5 % push (h4) to the end of the 34 % push (h5x, r243: one Burst step with Volley3); no Shadowform in h1..h1x, h2..h2x, h3..h3x, the larva kills and lo4..h4 (r292: a forbid up to h4e raced Two's melee, 35.33 % to 34.85 % 0.35 s after the landing, before the 1 s poll) | M | = | bm-harbinger |
| HB8 | under 10 %: Cause Insanity 26079, once | `tra:1201-1210` | 6511412 | push to 9 % (h7): `start 26079 by 65114` `mn 1 mx 1` h7..h7x, `when` Two is in One's party, alive and in combat (`hb8two=yes`, read in the window; review r241); bm-harbinger-pali: Two is pinned at the entrance with `.bot stay Two` (premises `twoin=yes` before it and `will stay.`, r241), One is moved 39 yd from him before the summon, premises `two30=far` and no `attack start by player-` between the summon and the pull (r227); after `a` `.bot follow Two` + `.bot attack Two` (r241; the `now following` reply recorded); n/a alone (r217: `CreatureAI.cpp:83` refuses a charm while one unit is on the caster's threat list; Opus review: no longer a recorded `mn 0`, which showed green with no cast) | M | = | bm-harbinger |

### 1.15 Time-Lord Epochronos (65116), "EP"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| EP1 | aggro: his yell | `tra:1253-1256` | 6511601 (`rows:224`) | a..a+2 `mn 1` | M | = | bm-epochronos |
| EP2 | Sand Breath 20717 at 3 s, then 15 s | `tra:1245`, `tra:1278-1284` | 6511603 | a+2..a+5, a+17..a+20 `mn 1` each | M | = | bm-epochronos |
| EP3 | Swoop 23919 at 12 s, then 12 s | `tra:1246`, `tra:1290-1296` | 6511604 | a+11..a+14 `mn 1` | M | = | bm-epochronos |
| EP4 | Arcane Blast 24857 at a random attacker at 10 s, then 10 s | `tra:1247`, `tra:1300-1310` | 6511605 | a+9..a+12 `mn 1` | M | = | bm-epochronos |
| EP5 | under 50 %: his yell, Banish 18647 on himself, one of the three shades at his spot | `tra:1318-1352` | 6511606 (`rows:229`, `rows:415-417`, generic 269017-269019) | push to 49 % (h1): the yell, `aura+ 65116 18647` h1..h1+3; `seen 65117`/`65118`/`65119` `mn 1` in total, the one recorded | M | = | bm-epochronos |
| EP6 | Banish kept on him while the shade lives within 100 yd | `tra:1354-1366` | 6511701-6511902 (the shade's 1 s rules) | `.list auras` at him at h1+15 shows 18647; the shade killed (gated, k): Banish ends (`aura- 65116 18647`) and his target is One again (`target 65116 -> player`) by k+35 (r217: no new `attack start` comes); no `aura+ 65116 18647` k..k+35 (Opus review: not banished again once the shade is dead) | M | = | bm-epochronos |
| EP7 | under 25 %: "Time for a change of pace!" | `tra:1369-1375` | 6511607 | push to 24 % (h2): the yell `mn 1 mx 1` | M | = | bm-epochronos |
| EP8 | under 25 %: his casts 25 % faster | `tra:1371` `ApplyCastTimePercentMod(25.f, true)` | no row (`rows:18-19`) | none: a cast's length is not in the log | E | D8 | none |
| EP9 | death: "We are infinite..." and the sand wall 2010865 within 75 yd removed | `tra:1258-1271` | 6511602 (`rows:225`, `rows:409-411`) | One walks back to his spawn spot (-1441.6 6984.1, 20 yd from the wall), he follows; his `.gps` within 70 yd of the wall before d (premise); `.gobject near 100` before d lists 2010865 (guid 4013209); at d+3 not; the yell (r217: the fight took him 79 yd (C++ i2) and about 150 yd (rows w1) from the wall, out of the script's 75 yd; Opus review: the walk back and the premise) | M | = | bm-epochronos |
| EP10 | death: a Ghost Gate 180322 within 75 yd removed | `tra:1267-1270` | 6511602 | none: no 180322 spawn on 269 (1.2) | U | = | none |

### 1.16 Epochronos's shades (65117-65119), "SH"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SH1 | the Lich King: Plague 19280 on up to two players without it, every 15 s | `tra:1452-1476`: both in one update, the second refused | 6511703 + 6511710 1 s later at a new pick (`rows:237`, `rows:425-426`, `rows:27-29`) | One alone: `aura+ <One> 19280` a1+29..a1+33 `mn 1` (r217: the 15 s cast falls in the Death and Decay channel, a1+10..a1+20, and is lost on both modes; the next is at 30 s) | M | D10 | bm-shades |
| SH2 | the Lich King: Death and Decay 11433 at 8 s, then 25 s | `tra:1414`, `tra:1481-1487` | 6511704 | a1+7..a1+10 `mn 1` | M | = | bm-shades |
| SH3 | the Lich King: Death Coil 28412 at 5 s, then 10 s | `tra:1415`, `tra:1493-1499` | 6511705 | a1+4..a1+7 `mn 1` | M | = | bm-shades |
| SH4 | the Lich King: Dark Strike 19777 at 6 s, then 6 s | `tra:1416`, `tra:1505-1511` | 6511706 | a1+5..a1+8 `mn 1` | M | = | bm-shades |
| SH5 | Screams 7074 on every player every 13 s | none since BM2 item 10 (ec4bfdf69: the Screams and their timer dropped; before, `tra:1431-1446`'s else set the timer to 1000, so it fired only on an update longer than 1 s) | no row (`rows:18`) | forbid `aura+ <One> 7074` a1..a3+30 | M | D19 | bm-shades |
| SH6 | Kael'thas: Cone of Fire 19630 at 8 s, then 8 s | `tra:1417`, `tra:1523-1529` | 6511803 | a2+7..a2+10 `mn 1` | M | = | bm-shades |
| SH7 | Kael'thas: Amplify Flames 9482 at 0.5 s, then 30 s, on his victim and every player within 10 yd | `tra:1418`, `tra:1535-1552` | 6511804 → 269020 | `aura+ <One> 9482` a2..a2+3 `mn 1` | M | D9 | bm-shades |
| SH8 | Kael'thas: Pyroblast 20228 at 10 s, then 10 s | `tra:1419`, `tra:1559-1565` | 6511805 | a2+9..a2+12 `mn 1` | M | = | bm-shades |
| SH9 | Lady Vashj: no melee, Lightning Shield 20545 kept | `tra:1577-1580` | 6511903, 6511904 | `.list auras` at her at a3+3 shows 20545 | M | = | bm-shades |
| SH10 | Lady Vashj: Chain Lightning 23106 at 8 s, then 8 s | `tra:1420`, `tra:1582-1588` | 6511905 | a3+7..a3+10 `mn 1` | M | = | bm-shades |
| SH11 | Lady Vashj: Lightning Cloud 26550 at a random attacker at 18 s, then 18 s | `tra:1421`, `tra:1594-1600` | 6511906 | a3+17..a3+23 `mn 1` (r217: rows w1 at a3+20.95) | M | = | bm-shades |
| SH12 | Lady Vashj: Lightning Bolt 15234 at 1 s, then every 1 s | `tra:1422`, `tra:1606-1612` | 6511907 | `start 15234 by 65119` a3..a3+6 `mn 2` | M | = | bm-shades |

### 1.17 Rotmaw (65122), "RO"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RO1 | Contagion of Rot 7102 on a victim without it, at 1 s, then 15 s | `tra:1655`, `tra:1670-1681` | 6512202 (`rows:250`) | `start 7102 by 65122` a..a+3 `mn 1` | M | D25 | bm-rotmaw |
| RO2 | Consume 25371 at 10 s, then 25 s: he is rooted and passive, his victim moved into him and shrunk, his emote | `tra:1683-1728` | 6512203 (`rows:251`, `rows:442-449`) | `start 25371 by 65122` a+9..a+12 `mn 1` (c); the emote naming One; One's `.gps` within 2 yd of him at c+2 | M | = | bm-rotmaw |
| RO3 | the meal let out: Knockback 10689 on it, its scale back, he free and aggressive | `tra:1696-1712` (15.5 s) | 269021 (16 s, `rows:540-544`) | `start 10689 by 65122` c+14..c+18 `mn 1`; `scale player 0.50 -> 1.00` a+24..a+28 and `move 65122 run to` within 3 s of it (r217: by c+19 he had run back into melee) | M | D11 | bm-rotmaw |
| RO4 | Mortal Wound 28467 at 14 s, then 14 s, not while consuming | `tra:1730-1740`: during the consume the timer wraps (the `else` subtracts below 0): never again | 6512205 (`rows:253`, phase mask 2): after the consume | `start 28467 by 65122` c+16..c+30 `mn 1` | M | D12 | bm-rotmaw |
| RO5 | Sunder Armor 25051 at 5 s, then 18 s | `tra:1658`, `tra:1742-1750` | 6512204 | a+4..a+7 `mn 1` | M | = | bm-rotmaw |
| RO6 | an evade: not rooted, aggressive | `tra:1651-1663` (Reset) | 6512201 (`rows:249`) | a second pull after GM on at c+20 (e) and off at e+15: `start 25371` again a2+9..a2+12 | M | = | bm-rotmaw |
| RO7 | the meal's scale: shrunk to nothing, back to its native scale (C++) / full size (rows) | `tra:1693`, `tra:1708` | `rows:447`, 269021 | none: no Lua read of a unit's scale | E | D11 | none |
| RO8 | the meal logs out within 15.5 s | `tra:1696` the lambda holds a raw `Player*`: a dangling pointer | the meal's own rows end with him | none: a crash risk (BM2 item 2) | U | = | none |

### 1.18 Mossheart (65124), "MO"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MO1 | stealthed out of combat (Stealth 1787 at spawn, after an evade, kept) | `tra:1833-1836` | 6512401-6512403 (`rows:254-256`) | `.list auras` at her before a shows 1787 | M | = | bm-mossheart |
| MO2 | aggro: "Who dares defile the sanctity of the morass..." | `tra:1796-1800` | 6512404 | a..a+2 `mn 1` | M | = | bm-mossheart |
| MO3 | Thorns 8148 kept in combat | `tra:1841-1844` | 6512407 | `.list auras` at a+3 shows 8148 (r217: green on C++, red on rows w1, no 8148 in the whole wire: a suspected rows defect, lab question 7.12) | M | = | bm-mossheart |
| MO4 | under 75 %: Rejuvenation 20664, then 20 s | `tra:1789`, `tra:1846-1855` | 6512408 (`rows:261`) | push to 70 % (h1): `start 20664 by 65124` h1..h1+3 `mn 1` | M | = | bm-mossheart |
| MO5 | under 50 %: Dredge Sickness 14535 on every player within 10 yd | `tra:1813-1827`, `tra:1861-1866` | 6512409 → 269022 | push to 49 % (h2): `aura+ <One> 14535` h2..h2+3 `mn 1` | M | = | bm-mossheart |
| MO6 | under 25 %: the same again | `tra:1868-1873` | 6512410 | push to 24 % (h3): the same `mn 1` | M | = | bm-mossheart |
| MO7 | Tangle Roots 20699 at 25 s, then 25 s, with her yell | `tra:1790`, `tra:1875-1884` | 6512411 | a+24..a+27 `mn 1` and the yell | M | = | bm-mossheart |
| MO8 | at 18 s, then 18 s: Moss Covered Hands 6866 on her victim, or (hands covered) Feet 6870; her emote | `tra:1791`, `tra:1886-1910` | 6512412 (conditions 26918 / 26919) | `start 6866` a+17..a+20 `mn 1`, `start 6870` a+35..a+38 `mn 1` (6866 still on One: its duration, 6.6), the emote each | M | = | bm-mossheart |
| MO9 | a kill: "You belong to the bog now..." | `tra:1803-1806` | 6512405 | none: One's death ends the card | E | = | none |
| MO10 | death: "I failed..." | `tra:1808-1811` | 6512406 | d..d+2 `mn 1` | M | = | bm-mossheart |

### 1.19 Antnormi (65125), "AN"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AN1 | aggro: her music and two yells | `tra:1961-1967` | 6512501 (`rows:266`, `rows:467-469`) | both yells a..a+2 `mn 1` each | M | = | bm-antnormi |
| AN2 | Thrash 21919 at 12 s, then 12 s | `tra:1947`, `tra:1973-1981` | 6512503 | a+11..a+14 `mn 1` | M | = | bm-antnormi |
| AN3 | at 20 s, then 25 s: her warning emote; 5 s later Cowering Roar 16096 | `tra:1983-1995` | 6512504 → 269023 (`rows:269`, `rows:550`) | the emote a+19..a+22 (w); `start 16096 by 65125` w+4..w+7 `mn 1` | M | = | bm-antnormi |
| AN4 | Shadow Shock 17234 at a caster within 30 yd, at 15 s, then 10 s | `tra:1949`, `tra:2000-2006` | 6512505 | One starts a cast-time spell at a+14 (k): `start 17234 by 65125` k..k+4 `mn 1`; on the -pali twin no Shadow Shock a+20..a+30 while One casts nothing and has no Divine Favor (`shock-free=yes`: the C++ target is GetHostileCasterInRange(0, 30), REVIEW-bm-antnormi-pali Fix 1); `when` the cast's class read is Paladin (r217: a Warrior is never a caster, `Unit::IsCaster`) | M | = | bm-antnormi |
| AN5 | under 20 %: Enrage 28131, her yell and music, once | `tra:2027-2033` | 6512507 (`rows:272`, phase 1) | push to 19 % (h1): `aura+ 65125 28131` h1..h1+3 `mn 1`, the yell `mx 1` to d | M | = | bm-antnormi |
| AN6 | at 5 min: the same, once | `tra:2010-2021`: cast at her victim | 6512506: on herself | none: a 5-minute fight | E | D13 | none |
| AN7 | death: her music and "My death changes nothing, YOU HEAR ME? NOTHING!" | `tra:1955-1959` | 6512502 | d..d+2 `mn 1` | M | = | bm-antnormi |

### 1.20 Chronormu (50117), "CH"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CH1 | at spawn: asleep, three quarters his size, Spirit Particles 18951 and Sleep Visual 25148 | only in `EnterEvadeMode` (`chr:54-64`), unless his template / addon carries them (6.2) | 5011701 at spawn (`rows:274`, `rows:485-488`) | wire `auras: 25148` on his `seen` n..n+6 `mn 1` (b119's read), recorded | M | D17 | bm-chronormu (recorded) |
| CH2 | aggro: awake (25148 gone), standing; the zone into the fight | `chr:46-52`, `chr:70-74` (on the first update with a victim) | 5011703 (`rows:276`, `rows:493-495`) | `aura- 50117 25148` a..a+3 `mn 1` | M | = | bm-chronormu |
| CH3 | Cleave 15284 at 5 s, then 6-8 s | `chr:37`, `chr:76-82` | 5011704 (`rows:277`) | a+4..a+7 `mn 1`, a+10..a+16 `mn 1` | M | = | bm-chronormu |
| CH4 | Sand Breath 20717 at 30 s, then 30 s | `chr:38`, `chr:88-94` | 5011705 | a+29..a+32 `mn 1` | M | = | bm-chronormu |
| CH5 | Time Lapse 23310 at 40 s, then 40 s (sound 8698) | `chr:39`, `chr:100-107` | 5011706 (`rows:498-499`) | a+39..a+42 `mn 1` | M | = | bm-chronormu |
| CH6 | at 120 s, then 120 s: Enrage 12686 and "%s goes into a frenzy!" | `chr:40`, `chr:114-120`: `DoScriptText(-1000001)`, a text not in the script texts: an error line, no emote | 5011707: script text -1000005 (`rows:280`, `rows:500-501`, `rows:23-24`) | `start 12686 by 50117` a+119..a+128 `mn 1` (r218: a cast running at 120 s delays it, a+124.0 C++ / a+124.9 rows); the emote `mn 1`; FERR a..a+130 | M | D15 | bm-chronormu |
| CH7 | an evade: he leaves the fight, his health whole, asleep again | `chr:54-64`: no base call: he never leaves combat, his health stays | 5011702 (`rows:275`): the core's evade, then asleep | push to 80 % after the fight's a+130 hold (h1; r218: a+125 before), GM on (e): `aura+ 50117 25148` e..e+10 `mn 1`; his health ratio 100 % at e+15 (r217: One under god mode, 4.) | M | D14 | bm-chronormu |

### 1.21 Commander Gerastrasz (50080) and his echo (50088), "GE"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GE1 | aggro: his yell, the zone into the fight (on map 269 only) | `ger:54-62` (with an instance) | 5008001 under 26904 (map 269, `rows:282`) | a..a+2 `mn 1` | M | = | bm-gerastrasz |
| GE2 | Cleave 20691 at 3-6 s, then 6-8 s | `ger:46`, `ger:193-199` | 5008007 (`rows:288`) | a+2..a+7 `mn 1` | M | = | bm-gerastrasz |
| GE3 | Rain of Fire 19717 at a random attacker at 10-12 s, then 16-24 s, with his yell | `ger:45`, `ger:178-188` | 5008006 | a+9..a+13 `mn 1` and the yell | M | = | bm-gerastrasz |
| GE4 | under 75 %: "I am eternal!", an echo 50088 at a random attacker's spot (Twin Teleport 26638, its emote) | `ger:91-112`, `ger:119-130`; the echo attacks the attacker it is summoned at (BM2 item 4, 73b39ffa0; before, `Attack(nullptr)` from its empty threat list) | 5008003 → 269025 (`rows:284`, `rows:509`, generic 269024 / 269025) | push to 74 % (h1): `seen 50088` `mn 1 mx 1` h1..h1+4, the yell and the emote | M | = | bm-gerastrasz |
| GE5 | the echo, from 20 s, every 10.35 s: rooted, its emote, Blood Funnel 24617 on the Commander | `ger:157-175` | 5008801 under 43001 (bm-rows; `rows:281`, `rows:502-504`) | `start 24617 by 50088` h1+19..h1+23 `mn 1 mx 1`, h1+29..h1+34 `mn 1 mx 1` | M | = | bm-gerastrasz |
| GE6 | under 50 %: his echo set alight: Fire Nova 18432, "BAH! USELESS MINION!", the emote, the echo dead; once | `ger:77-89`, `ger:132-141`: the guid is never cleared, so `IgniteEcho` runs every update from then: Fire Nova and the yell again whenever castable | 5008004 (`rows:285`, `rows:515-518`): once | push to 49 % (h2, the echo alive): `hp- 50088 0` h2..h2+3 `mn 1`; `start 18432 by 50080` `mn 1 mx 1` h2..h2+15; the yell `mx 1` h2..h2+15 | M | D18 | bm-gerastrasz |
| GE7 | under 25 %: no echo alive, so a new one | `ger:143-153`: the guid still set: no echo, Fire Nova again | 5008005: summoned | push to 24 % (h3): `seen 50088` `mn 1` h3..h3+4, "I am eternal!" | M | D18 | bm-gerastrasz |
| GE8 | home: his echo gone, "Already? So soon..." | `ger:64-75` | 5008002 under 26904 (`rows:283`) | GM on at h3+8 (e), One at the Commander's summon spot: `hp- 50088 0` or its `gone`, and the say, e..e+15 (r217: the say is heard about 25 yd off; he ran home from 108 yd) | M | = | bm-gerastrasz |

### 1.22 Neto the Time Weaver (65130), "NE"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| NE1 | map 1: his show, a cycle about 31 s: Arcane Channeling 23017, "Next up ... ", facing the blue portal 2010853; 5 s later Arcane Subtlety 28398 and a guest at -8473.43 -4226.01 -214.74 (Twin Teleport); its line; Neto's line; a portal; the guest to the 3000205 spot and gone | `neto:125-470` | 6513004 every 31 s (`nrows:89`) → 6513020 / 6513021 → 6513031-6513046 (`nrows:98-223`) | two cycles from his spawn: "Next up" `mn 2` in 70 s, `seen 6513x` guests `mn 2`, each guest's line and Neto's line; a46's reads | M | D20 | bm-neto |
| NE2 | the guest never the same twice in a row | `neto:147-150` (do/while) | the pick may repeat (`nrows:21`) | the two guests' entries recorded | M | D21 | bm-neto (recorded) |
| NE3 | map 1: his gossip, text 91978, no option | `neto:488-501` | menu 65130 has one row, text 91976 under 269207 (map 269, `nrows:230-234`): on map 1 no row (6.4) | One talks to him (g1): `GetNumGossipOptions() == 0`; `GetGossipText()` recorded | M | D24 | bm-neto |
| NE4 | map 269: unseen to a player unless a sand wall 2010865 is within 50 yd (the d6 wall stands 150 yd off) | `neto:108-118` (VISIBILITY_OFF) | 6513003: Super Invis 8149 (`nrows:82-89`) | GM off, One at 10 yd of his spot: `TargetByName('Neto')` finds nobody (a46's `neto=nil`) | M | D22 | bm-neto |
| NE5 | a sand wall within 50 yd: seen | the same | 6513002: 8149 off | `.gobject tmpadd 2010865 600` beside him (GM setup, said: the wall's premise, ar01); after 3 s GM off: `TargetByName('Neto')` finds him | M | = | bm-neto |
| NE6 | map 269: "I will make this right.": the whisper "Good luck with the challenges ahead." and the player at -1557.80 7102.30 23.86 | `neto:503-527` | gossip option 65130/0 → gossip_scripts 6513001 (`nrows:224-241`) | the option picked (g2): the whisper g2..g2+3 `mn 1`; `.gps` within 3 yd of -1557.8 7102.3 at g2+3 | M | = | bm-neto |
| NE7 | a guest gone before phase FIVE: the portal pointer null (first cycle) or stale | `neto:415`, `neto:465-468`: dereferenced unchecked: a world crash | the guest's own rows end | none: never provoked (BM2 item 1) | U | = | none |

### 1.23 Base data, places ("T", "X")

| # | What | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|
| T1 | the base units of 269 with no script (1.1, last line) | none: base | M | = | none |
| T2 | Neto's guests 65131-65137: base templates (Go'el unit_flags 768, faction 29) | none: base; their show through NE1 | M | = | none |
| T3 | the base GOs of 269 (1.2) | none: base; 2010865 through EP9 / NE5 | M | = | none |
| T4 | Neto's map-1 GOs 3000205 x2, 2010853 | through NE1 | M | = | bm-neto |
| X1 | the way in by the trigger 1632 | `.gps` map 269 within 3 yd of -2002.5 6575.3 -154.9 after the walk from -8780 -4125 -200 (map 1) | M | = | all 18 |
| X2 | the way out by the trigger 1629 | `.gps` map 1 within 3 yd of -8756.8 -4191.3 -209.4 after the walk (r217: the chat prints X -8756.799805) | M | = | bm-instance |

### 1.24-1.26 (none)

The module has no doors, no runes and no encounter slots of its own: the instance's only data is the Entity's slot 0 (IN1-IN3).

### 1.27 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | the Entity's summoner | the map (`inst:22-33`) | the first player (269003, `rows:12-14`); it does not go with him | none | IN1 |
| D2 | the fall check | every update | a 1 s loop per player; a player out and in within that second runs two for a while (`rows:12-13`) | none | IN4 |
| D3 | the Riftguard's charge | any player casting within 50 yd from 5 s | his victim casting (`rows:15`) | accepted | RG4 (One the victim) |
| D4 | the Riftweaver's Darken Vision | a victim within 10 yd | his victim, the spell's range (`rows:16`) | none: One in melee | RW5 |
| D5 | the Timeripper in combat | follows his victim (no combat-movement switch) | stands (command 43, `rows:343`, `rows:351`) | **rows defect, low, fixed by bm-rows** (trt f1e469f2): the command-43 lines are gone from 6510401 / 6510402; parity "=" once applied | bm-timeripper TR4: red on a rows world before the apply, green after |
| D6 | the Timeripper's guards after an evade | stay, two more come (`tra:508-535`: `GetGUIDLow()` kept as an ObjectGuid) | two gone, two come | **module wrong, low** (BM2 item 7); the rows carry the meant behaviour | bm-timeripper TR5: red on C++ |
| D7 | the Harbinger's volleys | every 20 % lost since the last | at 80 / 60 / 40 / 20 % (`rows:19`) | C++ float rule vs rows thresholds differ at 59 / 39 / 19; none under the pushes 79 / 57 / 35.5 / 13 (review 218ebd567) | HB5 |
| D8 | Epochronos under 25 % | casts 25 % faster, never reverted | no row (`rows:17-18`) | accepted | nobody (EP8 E) |
| D9 | the shades' spells | Amplify Flames etc. at the victim, some at random | at the victim, the spell's range (`rows:16`) | none: One alone | SH7 |
| D10 | the Lich King's second Plague | the same update, refused | 1 s later at a new pick (`rows:25-29`, B65) | none: One alone gets one | SH1 |
| D11 | Rotmaw's meal | out after 15.5 s at its native scale | after 16 s at full size (`rows:20-21`) | none | RO3 |
| D12 | Rotmaw's Mortal Wound | never: the timer wraps during the first consume (`tra:1730-1740`) | after the consume, then every 14 s (phase mask 2) | **module wrong, low** (BM2 item 6) | bm-rotmaw RO4: red on C++ |
| D13 | Antnormi's timed enrage | cast at her victim | on herself (`rows:17`) | accepted | nobody (AN6 E) |
| D14 | Chronormu's evade | never leaves combat, health kept (`chr:54-64`, no base call) | the core's evade, then asleep (`rows:22-23`) | **module wrong, medium** (BM2 item 8) | bm-chronormu CH7: red on C++ |
| D15 | Chronormu's frenzy emote | `DoScriptText(-1000001)`: not in the script texts, an error line, no emote | script text -1000005 "%s goes into a frenzy!" (`rows:23-24`) | **module wrong, low** (BM2 item 9) | bm-chronormu CH6: red on C++ (no emote, FERR) |
| D16 | Chronormu's active-object state | set in Reset (`chr:43`) | no row (`rows:23`) | accepted | nobody |
| D17 | Chronormu asleep at spawn | only after an evade, unless his template / addon carries the auras | at spawn (5011701; b119 read it on rows) | **open**: 6.2 and the first C++ run | CH1 records it |
| D18 | Gerastrasz's echoes | the first at 75 %; at 50 % it is set alight, then Fire Nova and the yell every update while castable; no second or third echo (`ger:119-153`) | one per threshold: summoned, or the living one set alight (`rows:19-20`) | **module wrong, medium** (BM2 item 3) | bm-gerastrasz GE6, GE7: red on C++ |
| D19 | the shades' Screams | none (BM2 item 10, ec4bfdf69: dropped; before, effectively never, `tra:1431-1446`) | no row (`rows:18`) | none: silent on both | SH5 |
| D20 | Neto's portal and timing | the portal stands until the guest is gone; 15.5 / 16.5 / 20.5 s; the guest walks to the summoned portal | the portal per guest (travel + 5 s); 16 / 17 / 21 s; the guest walks to the 3000205 spot (`nrows:15-20`, (2)-(3)) | accepted | NE1 |
| D21 | Neto's pick | never the same twice in a row | may repeat (`nrows:21`, (4)) | accepted | NE2 recorded |
| D22 | Neto unseen on 269 | VISIBILITY_OFF | the aura 8149 (`nrows:21-22`, (5)); a GM sees both | none to a player | NE4 |
| D23 | Neto's guests | summoned without a target, no despawn timer | no target, a 40 s timed despawn (`nrows:22-23`, (6)) | none | NE1 |
| D24 | Neto's map-1 gossip | text 91978, no option | menu 65130 has no map-1 row (6.4): the core's default text | **open**: 6.4 | NE3 records the text |
| D25 | Rotmaw's Contagion of Rot | retried every update while the victim has it, so recast the moment it falls off | the next 15 s tick on a victim without it | accepted | RO1 (the first cast only) |

### 1.28 Under the loaded module

On a C++ world the module's units find their script by name first (`CreatureAISelector.cpp`): where `rows` / `nrows` are applied
beside the module (`ai_name` EventAI, W3) their rules never run, so nothing runs twice (this held for every row but 50088: its 5008801 had no script name and ran beside the C++ funnel, a double Blood Funnel 24617 and aura 17507, GE5; since bm-rows, trt f1e469f2, it waits for 43001 like the map rows; on C++ worlds the echo's template ai_name still makes it CreatureEventAI, `.npc aiinfo` shows it). The map's instance script is
`instance_black_morass`: the three `map_player_script` rows run only under condition 43001 (type 63 reversed: the generic store), so
they idle under the C++ instance; Neto's rows all name 230121 (type 62 reversed: the module's script name not loaded); Gerastrasz's
26904 is only "map 269". The `gossip_menu_id` 65130 `nrows` sets on Neto's template is not read while the C++ gossip script runs. Since
bm-rows no row of either file changes a C++ world.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| b119 (`Chronormu`, 78 lines) | Chronormu's SPAWNED rule as a summon (B119): Krok 1 a `module unload`, Krok 8 `.npc summon 50117` with GM on, wire `auras: 25148` at the summon, `aura- 50117 25148` at the wake, Cleave / Sand Breath / Time Lapse in 48 s | the reads are sound; the module switch breaks the convention | **rewritten** as bm-chronormu (CH1, CH2) |
| a46 (`Neto`, 142 lines, rows on i1) | the map-1 show (Next up ≥ 2, guests seen ≥ 2, their lines), map-1 gossip opts = 0, Neto unseen on 269 (`neto=nil`), the GM gossip "I will make this right." with the whisper and the teleport to -1557.8 7102.29 | yes | **rewritten** as bm-neto (NE1, NE3, NE4, NE6) |
| a46c (`Neto`, 142 lines, C++ on i2) | the same on C++ | the same | **removed**: bm-neto runs on both worlds |
| ar01 (`Neto`, 93 lines) | the gossip on both maps; on 269 `.gobject tmpadd 2010865 600` beside him: seen by a non-GM, the gossip, the whisper, `.gps` | yes | **rewritten** as bm-neto (NE5, NE6) |
| a20 (`_dungeon`, 376 lines, i2) | Krok 1 a `module unload`, Krok 10 a `load`; the music and the Entity, the fall to the entrance, the whelp, the aqir, the Harbinger, Epochronos with a shade and the wall's removal, Rotmaw, Chronormu, Gerastrasz | the reads are sound; one card for nine events, the module switch | **rewritten** as bm-instance, bm-whelp, bm-aqir, bm-harbinger, bm-epochronos, bm-rotmaw, bm-chronormu, bm-gerastrasz |
| a20i3 (`_dungeon`) | a20 for i3 | the same | **removed** |
| b120 (`_events`, C++) | exactly one `seen 66003` per entry, a re-entry still one | yes (IN1, IN2) | **rewritten** as bm-instance |
| b120b (`_events`) | the server-restart leg of b120 | a restart, not a card's act | **removed**: the restart is U (IN5); the instance reload (IN3) replaces it |

Kept 0, rewritten 5 (b119, a46, ar01, a20, b120), removed 3 (a46c, a20i3, b120b), new 18. `retire` in `bm_cards.py` removes the 8 old
folders with their `MAP.tsv` entries (lines 655-662) and `INDEX.md` entries (lines 56, 57, 307, 308, 317, 355-357), and the flat
`Claude outputs/karty/test/<id>.toml` of each on trt main (memory: retire removes the flat), once the dungeon is green on both modes.
**Retired 2026-11-08** (decided; every bm-* green once on rows and
once on C++, r292-r298): all 8 by `retire` (tc/bm-flat-retire), their flats removed on trt main.

## 3. Gap classes (every E and U line)

- **E** (13): SN1 (no music / sound packet in wire.log, 7.1); DS1, DS2, RG1, RG2, RW1, RW2, RL2 (chance lines, recorded); TR3 and
  the no-melee half of AQ1 / SH9 (wire.log omits melee); EP8 (a cast's length); RO7 (a unit's scale); MO9 (needs One's death); AN6
  (a 5-minute fight).
- **U** (6): IN5 (a server restart); SO4 (he dies at his first aggro); HB3, EP10 (no spawn to remove); RO8, NE7 (crashes, never
  provoked).

## 4. Party spec

One, Alliance, **Paladin**, level 60 (`.levelup`, read by `UnitLevel('player')` and `UnitClass('player')`) against units of 60-63.
The class gives One mana (WH3) and a cast-time spell (Holy Light, `CastSpellByName('Holy Light')` on himself: RG4, AN4) while he holds
by melee. The profile's god mode keeps One alive and `.modify hp` heals between reads (it sets max too: fine on One, never on a boss)
keep a 500000 buffer for the reads; a boss's health only by `.damage` pushes. In this core god is a 1 HP floor
(`SetInvincibilityHpThreshold(1)`, Commands.cpp:14380; Unit.cpp:882-913): every hit still lands and is read, only the kill is skipped, so
the ratio reads and IN4's halving are unchanged. `.god off` and its premise come only on a card that judges One's death
(`head(god_off=True)`); no Black Morass card does (MO9 has no card). All 18 cards are One alone; no group. If the lab account's One is not a Paladin, RG4, AN4 and WH3 are cannot-judge
on that run (lab question 7.2). r217: the lab's One was a Warrior on all four worlds; the class is recorded in Setup and only RG4, AN4
and WH3 are guarded by `when` (RG4, AN4: class=Paladin, read in their own window; WH3: `spend=set`, One at half mana), so the rest of each card is judged. **The lab must give One a
Paladin** for those three. bm-chronormu and bm-mossheart say `.god on` once more in Setup (r217, under the old `.god off`: Time Lapse
23310 and Dredge Sickness 14535 / the moss make the core recompute One's maximum health, the `.modify hp` maximum is gone, One died and
the boss evaded).

## 5. Card plan (18 cards)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| bm-instance | `_events` | i2 (or i1 / w2) | i3 (or w1) | Setup; WalkIn; Entity; OutIn; Reload; Fall | W2, W3, X1, X2, IN1-IN4 | 240 s |
| bm-soldier | `_dungeon` | i2 | i3 | Setup; Summon; Plea; Again; Touch | W2, W3, X1, SO1-SO3 | 120 s |
| bm-dragonspawn | `_dungeon` | i2 | i3 | Setup; Dragon (65100); Dragon2 (65127, summoned); Riftguard | W2, W3, X1, DS3, DS4, RG3, RG4 (DS1, DS2, RG1, RG2 recorded) | 240 s |
| bm-riftweaver | `_dungeon` | i2 | i3 | Setup; Weaver; RiftLord | W2, W3, X1, RW3-RW6, RL1, RL3-RL5 (RW1, RW2, RL2 recorded) | 200 s |
| bm-whelp | `_dungeon` | i2 | i3 | Setup; Mana; Pull; Explosion; Evade | W2, W3, X1, WH1-WH6 | 180 s |
| bm-timeripper | `_dungeon` | i2 | i3 | Setup; Summon; Pull; Chase; Evade | W2, W3, X1, TR1, TR2, TR4, TR5 | 150 s |
| bm-aqir | `_dungeon` | i2 | i3 | Setup; Summon; Pull; Hurt; Kill | W2, W3, X1, AQ1-AQ8 | 150 s |
| bm-swamp | `_dungeon` | i2 | i3 | Setup; Python; Croc; Tarantula | W2, W3, X1, SW1-SW3 | 200 s |
| bm-chronar | `Chronar` | i2 | i3 | Setup; Pull; Timers; Enrage; Death | W2, W3, X1, CR1-CR7 | 150 s |
| bm-harbinger | `Harbinger` | i2 | i3 | Setup; Summon; Pull; Volleys; Larvae; Burst; Insanity; Death | W2, W3, X1, HB1, HB2, HB4-HB8 | 180 s |
| bm-epochronos | `Epochronos` | i2 | i3 | Setup; Pull; Timers; Shade; Banish; Quarter; Death | W2, W3, X1, EP1-EP7, EP9 | 250 s |
| bm-shades | `Epochronos` | i2 | i3 | Setup; LichKing; Kaelthas; Vashj | W2, W3, X1, SH1-SH12 | 200 s |
| bm-rotmaw | `Rotmaw` | i2 | i3 | Setup; Pull; Consume; Meal; Wound; Evade | W2, W3, X1, RO1-RO6 | 150 s |
| bm-mossheart | `Mossheart` | i2 | i3 | Setup; Stealth; Pull; Timers; Pushes; Death | W2, W3, X1, MO1-MO8, MO10 | 180 s |
| bm-antnormi | `Antnormi` | i2 | i3 | Setup; Pull; Timers; Enrage; Death | W2, W3, X1, AN1-AN5, AN7 | 150 s |
| bm-chronormu | `Chronormu` | i2 | i3 | Setup; Summon; Wake; Timers; Frenzy; Evade | W2, W3, X1, CH1-CH7 | 240 s |
| bm-gerastrasz | `Gerastrasz` | i2 | i3 | Setup; Summon; Pull; Echo; Funnel; Ignite; Third; Home | W2, W3, X1, GE1-GE8 | 180 s |
| bm-neto | `Neto` | i2 | i3 | Setup (map 1); Show; Gossip1; In; Unseen; Wall; Gossip269 | W2, W3, X1, NE1-NE6, T4 | 240 s |

Expected reds: **C++ TR5** (D6: the old guards stay), **C++ RO4** (D12: no Mortal Wound), **C++ CH6** (D15: no frenzy emote, an
error line), **C++ CH7** (D14: no evade), **C++ GE6, GE7** (D18: Fire Nova again and again, no third echo); rows TR4 (D5) is green once bm-rows is applied. Open for the lab: CH1 (D17), NE3 (D24), recorded. D3, D8, D13, D16 are not seen by any card.

### 5.1 Card spec

A generator `test-cases/The-Black-Morass/bm_cards.py` on the pattern of `Blackrock-Spire/bs_cards.py` (`render`, `write_card`,
`update_map`, `retire`, `pick`, `pick_alive`, `gm_kill`, `hp_to`, `lab_proof`, `trash_clear`, `engage_at_spawn`, `back_off`,
`gps_probe`, `trtheard`, `FERR`). Each card's `[card]`: `dungeon = "The-Black-Morass"`, `suites = ["The-Black-Morass"]`, `covers =
["modules/mod-black-morass/"]`, `depends` = the module, `rows:The-Black-Morass`, `trt:crates/trt/`; a header comment naming its C++
run and its rows run, and its ROWS_PENDING list (empty for all 18; the rows exist). Quotes cite the row ids. English text.

Rules every card keeps:
- **Setup premises, said, with room.** On map 1 at -8780 -4125 -200 (20 yd before the trigger), `.instance unbind 269`, a fresh
  instance by walking into 1632 (s, X1); W2 waits for its reply (`wait_for` 20 s) in a 22 s window; `lab_proof` puts a `.gps` round
  trip between the pick and `.npc aiinfo`; the unit's `seen <entry>` at the hop; One's level and class set and read. A premise failure
  is "nelze posoudit". FERR from Setup.
- **The hops.** Map 269 has no door: a card reaches its spot by `.go xyz` hops (GM on, setup, said), each ending 30-40 yd short of the
  spot, then walks the rest by `walk_to` (≤ 150 yd, the host's cap).
- **The summons (GM setup, said).** The nine unspawned entries are summoned by `.npc summon <entry>` with GM on, at a cleared spot:
  the entrance (-2002.5 6575.3 -154.9, nothing within 40 yd) for 50109, 65107-65109, 65114, 50117, 50080; 43 yd further in
  (-1964 6556, walked to; r218 rows w1: the Lich King shade's fight at the entrance drifted into the way out 1629, 14 yd off) for
  65117-65119; the
  Timeripper's own spot (-1418 6903 -138, where his guards stand) for 65104; beside the picked 65100 for 65127. GM off before the pull
  (b119: a summon with GM off pulls at once). If `.npc summon` brings no unit, the card is a premise failure.
- **A card tests only its own thing.** The Setup sets only the state the subject needs, read from the module and the rows and cited (the C++ line, the row id). It does not start with walks: it first clears the interfering trash by AoE, then reaches the subject with one teleport (`.go creature` / `.go xyz`) next to him, on his level, within pull reach, followed by a `.gps` same-level premise (|dz| < 3, distance <= 15 yd); a walk stays only when the walk is the subject, and then the card states `setup_reason`. No per-spawn hops, no kill of a unit the subject does not need dead.
- **The trash clear (the SM rule of hop-and-kill per spawn is withdrawn).** Clear only the trash that interferes with the subject (it would join the fight, stand on the walk, or is a unit the card reads), by the server-side clear action or by `.aoedamage`, as far as possible from outside, where a hop in would aggro. Then one teleport next to the subject, on his level, within pull reach, followed by a `.gps` same-level premise (|dz| < 3, distance <= 15 yd). A walk-in to a unit uses navmesh `walk_to` legs, never a straight `until CheckInteractDistance` hold, unless the same-level premise came first. "Hop" means a GM `.go` teleport. No per-spawn hops, no hop-again retry, no name pick per spawn, except for a unit the server's clear cannot take: a creature_linking master or FLAG_TO_ slave (DoClear's K_LINK keeps it, the reply says `link N`; r308: the slaves 2562837 / 2562914 / 2565188 joined the pull 1 s in), a unit not hostile to players (DoClear passes it over uncounted; r309: the Time Anomalies 50106 lived and took Epochronos's Arcane Blast), or one too near a unit the card fights for a circle; such a unit dies by its own `.go creature` hop and a name-gated `.die`, read back by `hp-`, and past lint setup-size the card states `setup_reason` (bm_cards.py `apart`). Marks `tc0` / `tce`. A walk stays only when the walk is the subject, and then the card states `setup_reason`. The premise stays a wire read of the deaths: `hp- <entry> 0/` per entry after `tce`, with min counts of the listed spawns that interfere.   The lists (candidates for the clear, not hops): the base spawns of the hostile entries within 40 yd in 3D of the card's fight
  spots by their route (the spawn and every waypoint of its own or its formation leader's `creature_movement` path; r218: the
  walker 65100 2567942 passes 18 yd from the Dragonspawn pick), the farthest first; never a unit the card reads. The read-back
  `hp- <entry> 0/` per unit after `tce`; in the fight windows a premise forbid of `attack start by <entry> on ` for the clear's
  entries, the pulled unit's own lines left out by its guid when it shares an entry with them (r218: 65100 2562835 tripped its own
  forbid). A missing spawn on a world is a cannot-judge, never a red.
- **Played, not set.** The pulls by One's swing (`engage_at_spawn`), the walks by `walk_to`, the triggers by walking, the gossip by
  clicks, the casts (Holy Light) by One. GM only for the setup (unbind, level, the hops, the summons, the trash clear, the wall's
  `tmpadd`, the fall's `.go`), the health pushes (`hp_to`), the gated kills after the read windows (`gm_kill`, FALLBACK), the evades by
  GM on, and the reads (`.gps`, `.npc info`, `.npc near`, `.list auras`, `.gobject near`).
- **Anchored windows.** Every window starts at its mark and ends inside its step; the 500 ms tick of the rows timers is in each
  window's slack (+-1.5 s around a cast time, more for a range). No cumulative windows.
- **Never kill or delete Neto's guest, nor Neto, on a C++ world** (NE7: a world crash).

| card | fight spot | hops | entries cleared (the generator lists the guids from `sql/base`) |
|---|---|---|---|
| bm-instance | the Entity's spot -1591.6 7106.1 23.7 | 0 | none: the Time Anomalies 50106 x2 within 40 yd are read-only bystanders (base, no script); the W2 pick 2562798 is 72 yd off |
| bm-soldier, bm-aqir, bm-harbinger, bm-chronormu, bm-gerastrasz; bm-shades 43 yd further in (-1964 6556) | the entrance | 0 | none: nothing within 40 yd (the nearest 65128 / 65126 at 173 yd) |
| bm-dragonspawn | the 65100 2562835 at -1688.4 6704.9 -211.0 (r217: the old pick 2563141 is spawned dead, spawn_flags 128; 2562835 is the living still one with the fewest spawns within 40 yd, two more 65100); the Riftguard pair 2562893 / 2562894 at -1445 6968 -191 | about 6 + 4 | the spot's trash (never the picked 65100 / 65101), with the walkers 65100 2567942 and 65101 2567944 by their paths (r218); the forbid in both Dragonspawn fights |
| bm-riftweaver | 2562899 beside the Dragonspawn 2565188 at -1484 6925 -232.6; the Rift-Lord 2562920 at -1513.3 6885.6 -232.6 | about 8 | 2565188 and the spots' trash (never 2562899 / 2562920) |
| bm-whelp | 2562907 at -1791.7 6681.4 -191.8 | about 5 | the Dragonspawn 2562834 / 2562836 and the second whelp 2562914 |
| bm-timeripper | -1418 6903 -138 | 2 | 50106 2563121 (33 yd); the Echo of Time 61318 2574804 at 4 yd (it wanders 8 yd: hopped twice; r217: the Echo of Time is hostile, `attack start by 61318`, cleared like any trash) |
| bm-swamp | the generator picks one 65110, 65111 and 65112 with no other hostile unit within 30 yd | about 3 each | the spot's trash |
| bm-chronar | 2562926 | 1 | the Riftguard 2562893 (40 yd) |
| bm-epochronos | 2562922 | 3 | 50106 x3 within 40 yd if hostile (6.8) |
| bm-rotmaw | 2577960 | 1 | the Snake 2562786 (21 yd) |
| bm-mossheart | a fixed point of her path near 2577961 | 2 | the Python 2562960 (25 yd), the Crocolisk 2562964 (35 yd) |
| bm-antnormi | 2563178 | 2 | the Crocolisk 2562992 (32 yd), the Snake 2562766 (32 yd) |
| bm-neto | map 1 at his spawn; map 269 at his spawn -1532.3 7114.5 24.4 | 0 | none (on 269: 50106 x3 and the Entity within 30 yd, read-only) |

The cards, step by step:
- **bm-instance.** Setup: unbind, on map 1 before the trigger. WalkIn: into 1632 (s), X1. Entity: hop to the Entity's spot, IN1 (and W2
  at 2562798 by a hop, back). OutIn: hop to the entrance, walk out by 1629 (x, X2), back in at x+8 (r): IN2. Reload: out again (x2),
  45 s on map 1 (the 20 s unload delay with room), in (r2): IN3. Fall: GM off, `.go xyz -1591.6 7106.1 -290 269` (f0), the landing on map 1 (gf, fr): IN4.
- **bm-soldier.** Summon: 50109 at the entrance (n), W2, SO1. Plea: GM off, from 20 yd to 8 yd (p): SO2. Again: to 20 yd, back (p2):
  no second. Touch: One's swing (a): SO3.
- **bm-dragonspawn.** Dragon: pull the 65100 (a): DS3, DS1 recorded; killed (gated). Dragon2: `.npc summon 65127` (n2), W2 at it,
  pull (a2): DS4; killed by the attacker acquire and one flagged `.die` (r223: he reads dead to the client, item 19). Riftguard: pull 2562893 (a3; 2562894 joins): RG3; Holy Light at a3+6 (k): RG4; RG1, RG2 recorded; both killed.
- **bm-riftweaver.** Weaver: pull 2562899 (a): RW3-RW6 to a+27; killed. RiftLord: pull 2562920 (a2): RL1, RL3-RL5 to a2+19.
- **bm-whelp.** Mana: One spends mana to half (`.modify mana` half, GM setup, said); WH1 at the whelp. Pull (a): WH2, WH3. Explosion:
  WH4, WH5 (T from 6.3). Evade: GM on (e), WH6.
- **bm-timeripper.** Summon (n): W2, TR1, TR2. Pull (a): TR1 again. Chase: back_off 15 yd (b), TR4. Evade: GM on (e), TR5.
- **bm-aqir.** Summon the three (n): W2 at the Cleric. Pull the Warrior (a; the others join): AQ1, AQ2, AQ4-AQ8. Hurt: the Warrior to
  70 % (h1): AQ3. Kill: the three (gated).
- **bm-swamp.** Python (a1): SW1; killed. Croc (a2): SW2; killed. Tarantula (a3): SW3; killed.
- **bm-chronar.** Pull (a): CR1; Timers to a+27: CR3-CR6. Enrage: push to 33 % (h1): CR7. Death (gated): CR2.
- **bm-harbinger.** Summon (n), W2, GM off. Pull (a): HB1, HB4. Volleys: h1 79 %, h2 57 %: HB5. Larvae: h2b 49 %: HB6; LarvaeKill (the larvae
  killed, gated, by the attacker acquire and the name pick; at least four, one stray allowed, r299). Burst (35.5 % and 34 %, one step): HB5, HB7. Insanity: h4 13 %, h5 9 %: HB5, HB8. Death (gated): HB2.
- **bm-epochronos.** Pull (a): EP1; Timers to a+20: EP2-EP4. Shade: push to 49 % (h1): EP5. Banish: EP6 at h1+15; the shade killed
  (gated, k), the Banish's end by k+35. Quarter: push to 24 % (h2): EP7. Death: a walk back to his spawn spot, his distance to the wall (premise), gated kill (d): EP9.
- **bm-shades.** LichKing: `.npc summon 65117` (n1), W2, pull (a1): SH1-SH5 to a1+17; killed. Kaelthas: 65118 (a2): SH6-SH8; killed.
  Vashj: 65119 (a3): SH9-SH12; killed; SH5's forbid ends at a3+30.
- **bm-rotmaw.** Pull (a): RO1, RO5. Consume (c): RO2. Meal: RO3. Wound: RO4 to c+30. Evade: GM on (e), off at e+15, pull again (a2):
  RO6. Killed (gated).
- **bm-mossheart.** Stealth: MO1 before the pull. Pull (a): MO2, MO3; Timers to a+38: MO7, MO8. Pushes: h1 70 % MO4, h2 49 % MO5, h3
  24 % MO6. Death (gated): MO10.
- **bm-antnormi.** Pull (a): AN1; Timers: AN2, AN3, Holy Light at a+14 (k): AN4. Enrage: push to 19 % (h1): AN5. Death (gated): AN7.
- **bm-chronormu.** Summon (n), W2: CH1 recorded. Wake: GM off, pull (a): CH2. Timers: CH3-CH5 to a+42. Frenzy: CH6 at a+120 (One
  healed between). Evade: push to 80 % (h1), GM on (e): CH7. Killed afterwards by `.die` (GM, said).
- **bm-gerastrasz.** Summon (n), W2. Pull (a): GE1-GE3. Echo: push to 74 % (h1): GE4. Funnel: GE5 to h1+34. Ignite: push to 49 % (h2):
  GE6. Third: push to 24 % (h3): GE7. Home: GM on (e): GE8.
- **bm-neto.** Setup on map 1 at his spawn, W2 at him. Show: NE1, NE2 over 70 s. Gossip1: talk (g1): NE3. In: walk into 1632, X1. Unseen:
  hop to 10 yd of his 269 spot, GM off: NE4. Wall: GM on, `.gobject tmpadd 2010865 600`, GM off: NE5. Gossip269: talk, pick the option
  (g2): NE6.

## 6. Open SELECTs (the lab, read-only)

Literal, for the lab on d6_world (or 1181dev's world) and on i3 / w1 when a first run needs them:

```sql
-- 6.1 the module's units with no spawn in sql/base
SELECT id, map, COUNT(*) FROM creature WHERE id IN (50080, 50088, 50109, 50117, 65104, 65107, 65108, 65109, 65114, 65123, 65127) GROUP BY id, map;
-- 6.2 Chronormu's look at spawn (CH1, D17)
SELECT * FROM creature_template WHERE entry = 50117;
SELECT * FROM creature_template_addon WHERE entry = 50117;
-- 6.3 the whelp's mana (WH4, WH5 windows)
SELECT * FROM creature_template WHERE entry = 65103;
-- 6.4 Neto's gossip (NE3, D24)
SELECT entry, gossip_menu_id, ai_name, script_name, flags_extra FROM creature_template WHERE entry = 65130;
SELECT * FROM gossip_menu WHERE entry IN (65130) OR text_id IN (91976, 91978);
SELECT ID FROM npc_text WHERE ID IN (91976, 91978);
-- 6.5 the rows applied on i3 / w1 (and riding along on i1 / i2 / w2)
SELECT entry, ai_name, script_name FROM creature_template WHERE entry IN (50080, 50088, 50109, 50117, 65100, 65101, 65102, 65103, 65104, 65105, 65107, 65108, 65109, 65110, 65111, 65112, 65113, 65114, 65116, 65117, 65118, 65119, 65122, 65124, 65125, 65127, 65130);
SELECT creature_id, COUNT(*) FROM creature_ai_events WHERE creature_id IN (50080, 50088, 50109, 50117, 65100, 65101, 65102, 65103, 65104, 65105, 65107, 65108, 65109, 65110, 65111, 65112, 65113, 65114, 65116, 65117, 65118, 65119, 65122, 65124, 65125, 65127, 65130) GROUP BY creature_id;
SELECT * FROM instance_data_slot WHERE map = 269;
SELECT * FROM map_player_script WHERE map_id = 269;
-- 6.6 the spell durations the windows lean on (Rot, Banish, Moss Covered Hands, the enrages)
SELECT entry, durationIndex, effectImplicitTargetA1 FROM spell_template WHERE entry IN (7102, 18647, 6866, 28131, 12686, 23171);
-- 6.7 the startup line (W1): grep the world's last start log for "[mod-black-morass]"
-- 6.8 the base units near the fight spots: hostile or not (the clear lists)
SELECT entry, name, faction, unit_flags FROM creature_template WHERE entry IN (2914, 50105, 50106, 61316, 61317, 61318, 61575, 65126, 65128);
-- 6.9 Chronormu's frenzy texts (D15)
SELECT entry, content_default FROM script_texts WHERE entry IN (-1000001, -1000005);
```

## 7. Notes for the first runs (guesses, said)

- 7.1 Whether wire.log shows SMSG_PLAY_MUSIC / PLAY_SOUND: if it does, SN1 becomes M (IN-entry music read in bm-instance).
- 7.2 One's class on the lab account: a Paladin (4.); otherwise RG4, AN4, WH3 are cannot-judge on that run.
- 7.3 `.npc summon` in an instance on a C++ world: whether the summon's AI gets the instance data (Chronormu's and Gerastrasz's
  Aggro return without it: no zone combat, no yell). b119 summoned 50117 on rows only.
- 7.4 Cause Insanity 26079 on One alone (HB8): a charm with no ally to attack; the card waits it out (10 s) before the kill.
- 7.5 `.go xyz` to z -290 on 269 (IN4): accepted by the host or refused; a refusal is a premise failure.
- 7.6 Rotmaw on rows: a20's 2026-10-04 rows run found no victim in the consume's steps 4-7 (B64); the first rows run records RO2 /
  RO3 with that in mind.
- 7.7 The Gerastrasz C++ run: below 50 % he casts Fire Nova whenever he can; One is healed between the reads; the card ends with GM
  on (GE8) so the spam stops.
- 7.8 The C++ class names of W2 come from the source's struct names (a46c confirmed `npc_logistical_officerAI`); the first C++ run
  records the others, the generator pins them.
- 7.9 **Never kill or delete Neto's guest on a C++ world** (NE7, BM2 item 1): the server crashes.

Answers from r217 (C++ i1 / i2, rows i3 / w1, 2026-11-07; `Claude outputs/bm-r217-20261107.md` on trt main):

- 7.2: One is a Warrior on every world (lua `class=Warrior`). The lab must give One a Paladin; the cards guard RG4, AN4, WH3 by `when`.
- 7.3: yes. The summoned Gerastrasz yelled GE1 on C++ i2 and summoned his echo: a `.npc summon` in the instance gets the instance data.
- 7.4: no Cause Insanity at 9 % on either mode: `CreatureAI.cpp:83` refuses a charm while the caster's threat list holds one unit. HB8 is
  asserted only when Two is grouped with One (a second threat-list member, `hb8two=yes`); alone it is n/a.
- 7.5: the `.go xyz` to z -290 is accepted, and the core's undermap rule (z below -250 in zone 2366) repops One to his graveyard 0.08 s
  later (console `[UNDERMAP/Teleport]`, r217). BM2 item 21 drops the module's check, so IN4 now reads the core's landing and the half.
- 7.10 (EP6) Banish ends 4.8 s (C++) / 10.8 s (rows) after the shade's death, with `aura- 65116 18647` and `target 65116 -> player`; he
  sends no second `attack start`. Rows re-applied Banish once while the shade lived. Opus review: EP9's wall read was out of the
  script's 75 yd on both worlds (he died 79 yd and about 150 yd from it); the card walks him back to his spawn spot before the kill.
- 7.11 (X1) every way in and out of bm-instance was walked (`in=walked`, `out=walked` on all four legs of i1 and i3); no hop fallback.
- 7.12 (the lab, rows) Mossheart's Thorns 8148 by 6512407 (command 74, condition 26917) never lands on rows w1, while the same-shaped
  Shadowform 6510702 and Lightning Shield 6511904 do: on a rows world, `.npc aiinfo` on her in combat and `.list auras` at a+3 and a+10.
- 7.13 The pushes land 1.03-1.07 s after their marks (bm-harbinger h1-h7, both worlds), not in [t, t+1): a window opened at the mark holds them.
- 7.14 Mossheart's pick found her on both worlds (no FALLBACK hit); the reds after Push49 were One's death (4.).

## 8. Coverage check (Opus, 2026-11-07)

Board task BM1. An independent inventory of the module (20 registered names, 3113 lines of C++) against `sql/base`: every entry naming
one of the scripts, the instance's summon (66003), the summons (65123, 65115, 65120, the shades, the echo, Neto's guests) and the
objects the scripts touch (2010865, 3000513, 180322, 2010853, 3000205, the guest portals); against `rows` and `nrows` on fork/1181dev.

### 8.1 Every row to its card

Read by a card: W2, W3, IN1-IN4, SO1-SO3, DS3, DS4, RG3, RG4, RW3-RW6, RL1, RL3-RL5, WH1-WH6, TR1, TR2, TR4, TR5, AQ1-AQ8, SW1-SW3,
CR1-CR7, HB1, HB2, HB4-HB8, EP1-EP7, EP9, SH1-SH12, RO1-RO6, MO1-MO8, MO10, AN1-AN5, AN7, CH1 (recorded), CH2-CH7, GE1-GE8, NE1, NE2
(recorded), NE3-NE6, T4, X1, X2. No card: W1 (a log read for the lab), T1-T3 (base); E: SN1, DS1, DS2, RG1, RG2, RW1, RW2, RL2 (the chance
lines recorded), TR3, EP8, RO7, MO9, AN6; U: IN5, SO4, HB3, EP10, RO8, NE7.

### 8.2 Rows defects and module defects

Rows defects (2, both fixed by bm-rows, trt f1e469f2): D5 low (the Timeripper stands in combat: command 43 in 6510401 / 6510402, `rows:343`, `rows:351`; the C++ lets the
core chase; fixed: those two lines dropped in `black_morass.py`); GE5 (the echo's 5008801 ran on C++ worlds too, beside the C++ funnel:
a double Blood Funnel 24617 and aura 17507; found by the re-walk, fixed: 5008801 under 43001, card read `mx 1`). Rows doc defect, also fixed by
bm-rows: both headers' "mod-black-morass is the switch ... `module unload`" (`rows:5-8`, `nrows:5-8`) was stale since. The rows carry the meant behaviour where the C++ is wrong (D6,
D12, D14, D15, D18); they must stay so when BM2 fixes the C++.

Module defects, the **BM2 list** (a fix on a branch off fork/1181dev 49144f1b9):
1. `neto:415`, `neto:465-468`: phase SIX faces `pPortal` and phase SEVEN's else removes it without a check; a guest gone before FIVE
   leaves it null (first cycle) or stale (later): a world crash, reachable by a GM killing or deleting a guest. **High**. Fix: keep the
   portal's ObjectGuid, look it up, clear it after the removal.
2. `tra:1690-1712`: Rotmaw's `DoAfterTime` lambda captures a raw `Player*` (and `this`): the meal logging out, or Rotmaw gone, within
   15.5 s leaves a dangling pointer. Medium. Fix: capture the ObjectGuid and look it up.
3. `ger:119-153`: the echo's guid is never cleared outside Reset: no second or third echo; from 50 % Fire Nova and "BAH! USELESS
   MINION!" whenever castable (D18). Medium. Fix: clear the guid in `IgniteEcho` and when the echo dies, set the threshold's flag in both
   branches.
4. `ger:101-112`: `JustSummoned` calls `Attack(SelectAttackingTarget(...))` with a possible null. Low. **Done** (73b39ffa0, in fork/1181dev):
   the echo's threat list is empty at its summon, so the call was `Attack(nullptr)`, a no-op; `SummonEcho` keeps its random attacker and
   the echo's AI attacks it, as the rows do (generic 269025: the random hostile the summon stands on). GE4's C++ cite.
5. `ger:178-188`: Rain of Fire's timer stays expired while the cast fails, so `InterruptNonMeleeSpells` runs every update (Cleave and
   Fire Nova cut). Low.
6. `tra:1730-1740`: Rotmaw's Mortal Wound timer wraps during the consume (the `else` subtracts below zero): never cast (D12). Low.
   Fix: `else if (!m_bIsConsuming)`.
7. `tra:508-566`: the Timeripper keeps `GetGUIDLow()` in a `std::list<ObjectGuid>`: its guards are never found to unsummon, two more
   at each reset (D6). Low. Fix: store `GetObjectGuid()`.
8. `chr:54-64`: `EnterEvadeMode` without the base call: Chronormu never leaves combat, never heals (D14). Medium. Fix: call
   `ScriptedAI::EnterEvadeMode()` first.
9. `chr:114-120`, `boss_chronormu.hpp`: `EMOTE_FRENZY` -1000001 is not in the script texts (an error line, no emote) (D15). Low. Fix:
   -1000005.
10. `tra:1431-1446`: the shade's Screams timer is set to 1000 in the else instead of decremented: Screams fires only on an update over
    1 s. Low. Fix: `else m_uiScream_Timer -= uiDiff;` (or drop Screams: the rows have none, D19). **Dropped** (ec4bfdf69, in fork/1181dev):
    the timer and SPELL_SCREAMS leave, so the C++ is what it measured and what the rows are (SH5 forbids 7074, D19 none). The author's
    intent, Screams of the Past 7074 on every player every 13 s (the decrement fix, then a rows twin and SH5 turned into an expect), is
    left for the owner.
11. `tra:1369-1375`: Epochronos's `ApplyCastTimePercentMod(25.f, true)` is never reverted (a reset keeps the faster casts). Low.
12. `tra:1120-1123`: the Harbinger searches for a force field 3000513 every update ("TODO: Stop spam"); none spawns on 269. Low.
13. `tra:1151-1158`: the Larvae's z is the map height at the Harbinger's spot, not at the victim's. Low.
14. `tra:2010-2014`: Antnormi's timed enrage is cast at her victim; `tra:2002` and `tra:374` call `DoCastSpellIfCan` with a possibly
    null target (no caster within 30 yd; no victim within 10 yd). Low.
15. `neto:29-38`: `GOB_PORTAL_UC` is 2002588, the same id as `GOB_PORTAL_NAXX_ZIG`; `GOB_PORTAL_GROUND_LEFT` / `RIGHT` (5000099 /
    5000101) are spawn guids named as entries. Low.
16. Dead code: `hpp:188-218` (`nsInjuredDefender`, `nsTemporalBronzeDisc` with a static `cotData`), the unused `SPELL_TELEPORT` of
    Chronar and Epochronos, Rotmaw's Tail Sweep 15847, the soldier's sound TODOs (`tra:42`, `tra:87`). Trivial.
17. README "Module off" and both rows headers (`rows:5-8`, `nrows:5-8`) describe the switch as a module unload. Doc.
18. `neto:108-118`: Neto on 269 searches for a sand wall every update to set his visibility. Low.
19. Data: nine of the module's entries (50109, 65127, 65104, 65107-65109, 65114, 50117, 50080) have no spawn in `sql/base`: a player
    never meets them (1.1). 65127 also has `dynamic_flags` 32 (UNIT_DYNFLAG_DEAD, `Creature.cpp:726-728`). Summoned, it fights while every
    client reads it dead: UnitIsDead is true, no TAB pick, and the player's swing is refused. Fix: if 65127 is ever spawned as a fighter, set
    `dynamic_flags` 0 (r223 i1 bm-dragonspawn Dragon2Pull / Dragon2Death, trt.log 22:17:55-22:18:36 UTC). Low (data; 6.1 confirms).
    **Left as it is** (BM2, 2026-11-08): world data from Turtle's creature_template dump, not the module's; no spawn, so no player meets
    it. A `dynamic_flags` 0 update goes with the first spawn of 65127 as a fighter.
20. `tra:575-577`: the Timeripper's UpdateAI has SelectHostileTarget commented out (with DoMeleeAttackIfReady, which is meant: no melee):
    he never leaves combat or evades, no Reset, so item 7 / D6 is unreachable (r217 C++ i1: GM on, no run home, no aura wipe, the same
    guards 8001149 / 8001150 at the read; rows i3 ran home at once). Medium. Fix: `if (!m_creature->SelectHostileTarget() ||
    !m_creature->GetVictim()) return;` at the top of UpdateAI, the melee left out.
21. `inst:43-55` (rows 269001, `rows:529-530`): the -281 fall check is shadowed by the core's undermap rule, `ZFelldownLimit` -250 in zone
    2366 (`Player.cpp:8213-8222` UpdateZone, `MovementHandler.cpp:1142-1170`): a player below -250 is sent to his graveyard first (r217: console
    `[UNDERMAP/Teleport]` 0.08 s after the hop, on both modes; i1 to map 1). Low. Fix: raise the check above -250 (the lowest floor is
    about -233) or drop it; the rows the same.
22. `tra:48-50`: the C++ soldier never pleads. His faction 7 has no hostile mask and no search flags, so the core gives him
    UNIT_STAT_NO_SEARCH_FOR_OTHERS (`Unit.cpp:5514-5541`), CallAIMoveLOS skips him (`GridNotifiersImpl.h:63`) and his
    MoveInLineOfSight is never called; the AI never calls EnableMoveInLosEvent (`Creature.h:958-966`), which the rows' OOC LOS event
    5010904 gets from CreatureEventAI (`CreatureEventAI.cpp:85-86`). r218 C++ i1: no plea at all, from the summon to the card's end (r217's
    "a visible GM spends it" was wrong: no plea came then either). Low. Fix: `m_creature->EnableMoveInLosEvent()` in the AI's constructor.

Rows defect, suspected (r217, not proven offline): Mossheart's Thorns 8148 (6512407, `rows:260`, script `rows:456` command 74 under
condition 26917) never lands on rows w1 (no 8148 on the whole wire), while C++ i2 keeps it (`auras 65124: 8148 20664`) and the
same-shaped Shadowform 6510702 (`rows:194`, `rows:362`) and Lightning Shield 6511904 (`rows:245`, `rows:433`) work. Lab question 7.12.
Rows defect, r292 (low, bm-rows-r3): the whelp's 3 s tick 6510303 (`rows:184`) had no PRECISE flag, so it ran on CreatureEventAI's 500 ms grid
(a period of 3.0-3.6 s, `CreatureEventAI.cpp:1740-1810`) where the C++ counts it down exactly (`tra:452-474`): 2 ticks in WH3's 9 s on i3
where C++ i1 had 3. Fix: event_flags 1 to 129 (0x80 EFLAG_PRECISE), generator `black_morass.py`.
Rows note (not a red): the Cleric's Shield 6510705 (`rows:197`, `rows:365`) retries every 7.5 s and let One's first hit (0.3 %) pass,
where the C++ asks every update.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every once-only line `mn 1 mx 1`; the summons `seen` with exact counts (66003 once, 65123 two, 65115 five, 50088 one); every forbid has its window; the wall read before and after; TR5, RO4, CH6, CH7, GE6, GE7 (C++) read red today (TR4 on rows only until bm-rows is applied); GE5 has `mx 1` |
| 2. GM-set vs played | played: the walks, the triggers (1632, 1629), the pulls, the gossip clicks, Holy Light, the back-off. GM-set: unbind, level, mana, the hops, the nine summons, the trash clear, the wall's `tmpadd`, the fall's `.go`, the health pushes, the gated kills, the evades by GM on |
| 3. places a player cannot reach | none: map 269 has no door; the hops are setup; the fall's `.go` below the map is the premise of IN4, said |
| 4. which world | W2 in every Setup, W3 recorded; the header names each card's C++ and rows run |
| 5. shortcut kills | the trash clear and the gated kills are GM-set and said; the death reads (SO3, CR2, HB2, EP9, MO10, AN7) read the death itself |
| 6. anchored windows | `a`, `a1`..`a3`, `h1`..`h5`, `e`, `d`, `s`, `x`, `x2`, `r`, `r2`, `f`, `n`, `c`, `k`, `w`, `b`, `p`, `p2`, `g1`, `g2`, each set by the act and ending inside its step |
| 7. scaled | nothing scaled; Chronormu's 120 s frenzy runs at full length; Antnormi's 5 min enrage is E |
| 8. what the card does not see | the E and U rows (section 3); D3, D8, D13, D16; a restart |
| 9. console errors | FERR from Setup in every card (CH6 red on C++ by design: the missing text) |
| 10. staleness | `depends` = the module, `rows:The-Black-Morass`, `trt:crates/trt/` |

## Counts

144 mechanic rows: M 125, E 13 (SN1, DS1, DS2, RG1, RG2, RW1, RW2, RL2, TR3, EP8, RO7, MO9, AN6), U 6 (IN5, SO4, HB3, EP10, RO8, NE7)
(W1-W3, IN1-IN5, SN1, SO1-SO4, DS1-DS4, RG1-RG4, RW1-RW6, RL1-RL5, WH1-WH6, TR1-TR5, AQ1-AQ8, SW1-SW3, CR1-CR7, HB1-HB8, EP1-EP10,
SH1-SH12, RO1-RO8, MO1-MO10, AN1-AN7, CH1-CH7, GE1-GE8, NE1-NE7, T1-T4, X1, X2). 121 M read by a card (CH1 and NE2 recorded, not
asserted; HB8 n/a with One alone; IN4 reads the core's undermap landing since BM2 item 21), 4 M with no card (W1, T1-T3).
D: 25 (D1-D25; rows defects 2 fixed by bm-rows: D5 low, GE5; module wrong 5: D6, D12, D14, D15, D18; open 2: D17, D24; accepted 7: D3, D8, D13, D16, D20,
D21, D25; none 10: D1, D2, D4, D7, D9, D10, D11, D19, D22, D23).
BM2: 22 items (high 1: item 1; medium 4: items 2, 3, 8, 20; low 15; trivial 1: item 16; doc 1: item 17). Rows: one suspected defect (r217, MO3, 7.12).
Old cards: 8; kept 0; rewritten 5 (b119, a46, ar01, a20, b120); removed 3 (a46c, a20i3, b120b); all 8 retired by `bm_cards.py`
(2026-11-08, the dungeon green on both modes).
New cards planned: 18 (bm-instance, bm-soldier, bm-dragonspawn, bm-riftweaver, bm-whelp, bm-timeripper, bm-aqir, bm-swamp, bm-chronar,
bm-harbinger, bm-epochronos, bm-shades, bm-rotmaw, bm-mossheart, bm-antnormi, bm-chronormu, bm-gerastrasz, bm-neto), none built.
Expected reds: TR5, RO4, CH6, CH7, GE6, GE7 on C++ (TR4 on rows only until bm-rows is applied). Open for the lab: CH1, NE3 (recorded).
Rows: `rows` and `nrows` exist on fork/1181dev for all 20 names; applied on i3 / w1 unknown (6.5).
