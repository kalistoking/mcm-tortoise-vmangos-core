# Uldaman (map 70): the audit sheet

Opus 5.5, 2026-11-01 (board UL1 box 1). Same structure as the Shadowfang Keep sheet (`tc/sfk-cards`), the Razorfen Downs sheet
(`tc/rfd-cards`), `test-cases/Blackfathom-Deeps/SHEET.md`, `test-cases/Razorfen-Kraul/SHEET.md` and the Wailing Caverns sheet. The sheet
behind `uld_cards.py` (section 5.1 is its spec; section 6.1 holds the lab’s answers, section 7.1 what the builder chose where the spec was open). Row ids (IR3, SK9, AR12 ...) are cited in the quotes of the generated
cards; D-numbers are the parity differences of section 1.13. It covers the whole dungeon: every boss (Revelosh, the Lost Dwarves, Ironaya,
the Obsidian Sentinel, the Ancient Stone Keeper, Galgann Firehammer, Grimlok, Archaedas), every instance event (the Keystone and
Ironaya's Seal, the Stone Keepers and their altar, Archaedas's altar, his wall of minions and the Vault Warders, the Ancient Vault, the
state after a load), every scripted NPC (Annora, the Jadespine Basilisk, the Lore Keeper of Norgannon), object and areatrigger on map 70.

Research only, no run. SELECTs on the local test DB (d6_world, t1_world, w1_world) answered what they could; what only a lab world can
answer is an open SELECT in section 6. Sources, all read in this worktree (core `tc/uld-cards` 812d8e70c):

- **C++** = `modules/mod-uldaman/src/`: `inst` = `instance_uldaman.cpp` (the three encounters in `m_auiEncounter`: 0 the Keystone and
  Ironaya, 1 the Stone Keepers, 2 Archaedas; the freeze, the respawns, the doors, `Load`), `arch` = `boss_archaedas.cpp`
  (`boss_archaedasAI`, `mob_archaedas_minionsAI`, `event_awaken_archaedas`), `iron` = `boss_ironaya.cpp`, `uld` = `uldaman.cpp`
  (`go_keystone_chamber`, `event_awaken_stone_keeper`, `spell_uldaman_awaken_vault_warder`), `cre` = `uldaman_creatures.cpp` (the
  basilisk, Annora, the Lore Keeper). Eleven scripts are registered. `selectAI` asks the script by name first: on a C++ world the
  EventAI rows of the module's creatures never run, base rows included.
- **rows** = d6 e8bab9a62 (`trt/d6-freeze-closed`), `sql/d6/uldaman_as_rows.sql` (758 lines, cited `rows:<line>`, trt generator
  `scripts/tier2/uldaman.py`, A11 + B283 box 2) and `sql/d6/uldaman_restore.sql` (107 lines). On a rows world map 70 runs
  `GenericInstanceData` (A15 / B283: `instance_uldaman` finds no script) with `instance_data_slot` 70 slots 0-2, flags 3 each
  (`rows:752-757`).
- **Same on both sides**: core `sql/base/tw_world_*.sql` plus `sql/database_updates/world`, read through the local d6_world (cited
  `base:<table> <id>`): `creature`, `creature_template` (HP, factions, `auras` 10255 on 4857, 7076, 7077, 7309, 10120),
  `creature_ai_events` / `_scripts` (the Stone Keepers', the trash's and five base bosses'), `creature_spells`, `creature_movement`,
  `creature_groups`, `gameobject`, `gameobject_template`, `areatrigger_*`, `broadcast_text`, `quest_template`. No pool, no
  `game_event_creature`, no `scripted_areatrigger` and no `instance_hook_script` row on map 70.
- **Old cards** = `Uldaman/_dungeon/{a11,a11-d6}` and `Uldaman/Lore-Keeper/ar21` (read; section 2).

World convention: ONE card per mechanic, the same file run twice by the lab, on a
C++ world (mod-uldaman loaded; i1, i2) and on a rows world (the module not loaded, the as_rows applied; i3, w1). The world picks the mode;
the card neither cleans nor switches it: no `module load/unload` line, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` twin.
The C++ is the reference: both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect (section 8.4), never
worked around in a card. A premise failure is "nelze posoudit", not red.

**World proof.** The module owns five AI classes: `boss_ironayaAI` (7228), `boss_archaedasAI` (2748), `mob_archaedas_minionsAI` (Earthen
Guardian 7076, Earthen Hallshaper 7077, Earthen Custodian 7309, Vault Warder 10120), `mob_jadespine_basiliskAI` (4863) and `AnnoraAI`
(11073). On a rows world the same units answer `CreatureEventAI` (the as_rows sets `ai_name`). A card that reads one of them carries a GM
`.npc aiinfo` at that unit and a premise that accepts either line (RFK 9.1: the premise names the world, it does not choose it):
uld-ironaya and uld-reload at Ironaya, uld-archaedas and uld-archaedas-reset at Archaedas and at a Custodian, uld-basilisk at the
basilisk, uld-annora at Annora once she shows. The Stone Keepers (4857) run base EventAI on both worlds; their card reads the C++
instance or the generic store through `.debug instancedata 1`, which the premise cannot name: uld-keepers carries the lab proof only.
The Lore Keeper has a gossip script only (no AI class): uld-lorekeeper has no world proof. The other bosses run base rows on both worlds:
their cards are "any".

Classes: **M** measurable (wire / chat / trt.log / Lua / GM read, a value a clause can hold), **E** eyes (a shot a person judges),
**U** unobservable (the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or
"none" and why.

## 1. Inventory

### 1.1 Units (map 70)

| Unit | Entry | Spawn guid | Position | HP | AI |
|---|---|---|---|---|---|
| Archaedas | 2748 | 33537 | 104.3 272.3 -51.7 | 32835 | C++ `boss_archaedasAI` / rows 274801-274811; faction 35, aura 10255 |
| Ironaya | 7228 | 54080 | -235.7 309.6 -47.6 | 23802 | C++ `boss_ironayaAI` / rows 722801-722805; template faction 415 |
| Stone Keeper | 4857 | 27554, 27555, 27794, 28368 | 117.8 267.9, 99.7 259.3, 109.4 286.1, 91.4 277.5 (z -26.4) | 6333 | base 485701 / 485702 (+ rows 485703, generic 7000101 / 7000102); list 48570 |
| Earthen Custodian / Hallshaper | 7309 / 7077 | 32 / 12 guids (the wall), respawn 18000 | the walls of Archaedas's room | | C++ `mob_archaedas_minionsAI` / rows 730904-730906, 707704-707705 |
| Earthen Guardian | 7076 | 33542, 33551, 33560, 33586, 46995, 47441 | Archaedas's room | | C++ minion / rows 707605-707606 |
| Vault Warder (fighters) | 10120 | 33544 (117.5 244.5), 33549 (91.0 301.7) | inside 35 yd of 104 272 | 8131 | C++ minion / rows 1012003-1012005 |
| Vault Warder (furniture) | 10120 | 33504 (48.5 251.1), 33535 (52.0 243.8) | outside 35 yd | 8131 | despawned at 33 % |
| Jadespine Basilisk | 4863 | 27529 (Grimlok's group), 30084 (-179.0 321.7 -52.7, wander 3), 30089, 33520 (wander 5) | | 5545 | C++ `mob_jadespine_basiliskAI` / rows 486301; list 48630 (3636, 9906) |
| Annora | 11073 | 52882 | -159.8 196.2 -49.6 | 3621 | C++ `AnnoraAI` / rows 1107301-1107302; faction 35, trainer (npc_flags 16, type 2) |
| Cleft Scorpid | 7078 | 27461-27470 (10) | 4.7-21.2 yd from Annora; 27464 the farthest | | base |
| Lore Keeper of Norgannon | 7172 | 1246087 | 147.6 311.1 -52.2 | | C++ gossip / rows menus 717200-717215; npc_flags 3, no quest relation |
| Revelosh | 6910 | 27532 | -225.6 161.2 -44.5 | 11944 | base list 69100; faction 59 |
| Ancient Stone Keeper | 7206 | 27553 | -38.4 221.3 -48.4 | 16912 | base list 72060 |
| Galgann Firehammer | 7291 | 27491 | -10.4 414.7 -46.9 | 19444 | base 729101 / 729102, list 72910 |
| Grimlok | 4854 | 27528 | 56.7 455.3 -41.0 | 14973 | base 485401-485403, list 48540; group (flags 14) with 27529, 27530, 27531 |
| Obsidian Sentinel | 7023 | 29650 | -163.8 388.0 -36.4 | 10203 | base 702301-702305 |
| Baelog / Eric "The Swift" / Olaf | 6906 / 6907 / 6908 | 18715 / 27449 / 27450 | -353.0 117.2 -44.4 / -358.3 118.9 / -357.0 132.1 -47.7 | 5231 / 5029 / 5867 | base 690601, list 69060 / 690701 / 690801; faction 122, questgivers |
| Remains of a Paladin | 6912 | 29590 | -176.0 169.2 | | quests only |
| World Trigger | 15384 | 33536 | 150.3 306.3 | | none |

### 1.2 Objects and areatriggers

| What | Entry | Guid / position | Script |
|---|---|---|---|
| Keystone | 124371 | 14393, -234.7 239.6 -50.9; lock 359 (Staff of Prehistoria 7733, spell 9577, 5 s cast) | C++ `go_keystone_chamber` / rows `gameobject_scripts` 14393 (`rows:469-472`) |
| Ironaya's Seal | 124372 | 14394, -234.6 294.8 -47.6 | opened by the instance / rows 7000110; spawn state under 10070024 |
| Altar of the Keepers | 130511 | 40696, 104.8 272.5 -26.5; type 18 ritual, `data0` 3 | spell 11568 -> event 2228: C++ `event_awaken_stone_keeper` / rows `event_scripts` 2228 |
| Temple Door (keepers) | 124367 | 14411, 137.7 288.1 -26.4; lock 85 | opened on slot 1 = 3; spawn state under 10070025 |
| Altar of Archaedas | 133234 | 40698, 96.5 269.1 -52.1; type 18 ritual, `data0` 3 | spell 10340 -> event 2268: C++ `event_awaken_archaedas` / rows `event_scripts` 2268 |
| Archaedas's Temple Door | 141869 | 14441, 70.7 256.9 -52.1; lock 86 | shut on the start, opened on a fail or his death; spawn state under 70026 |
| Ancient Vault Door | 124369 | 14422, 137.7 288.1 -52.1; flags 34, lock 85 | opened on his death; spawn state ord 0 / 1 |
| Temple Door / Echomok Door | 124368 / 124370 | 14412 (50.0 247.2 -26.5) / 33223 (-185.4 389.6 -36.4); lock 86 | none |
| Discs of Norgannon | 131474 | 33221, 161.8 298.3 -51.4 | quests 2278-2280 (base) |
| Holograms, Magenta Cap Clusters trap (type 6), Shadowforge Cache, Conspicuous Urn, Tablet of Will, Ancient Treasure Chest, Baelog's Chest and Journal | 142488, 170353, 128196, 113757, 125477, 142088, 2010828, 123329, 123463 | | base |
| Areatrigger 286 / 288 | | entrance map 0 -6053.73 -2954.63 213.69 r 10 -> map 70 -228.859 46.1018 -46.0186; exit map 70 -228.193 34.1602 -39.2339 r 10 -> -6066.25 -2954.56 209.772 | teleport |
| Areatrigger 902 / 882 | | back entrance map 0 -6606.48 -3762.19 266.91 -> map 70 -212.95 382.43 -38.75; back exit map 70 -213.72 370.61 -35.39 | teleport |
| Areatrigger 822 | | map 70 -234.444 319.127 -47.5885 r 20 | quest 2240 "The Hidden Chamber" (explored) |

Every door spawns closed (state 1). `map_template` 70 names `instance_uldaman`.

### 1.3 The way in and the outside point

`OUTSIDE = ".go xyz -6066.2 -2954.6 209.8 0"` (areatrigger 288's target, 12.5 yd from 286), `UNBIND = ".instance unbind 70"`,
`ENTRANCE = ".go xyz -228.9 46.1 -46.0 70"` (286's landing). A fresh instance: OUTSIDE, UNBIND, `walk_to` into 286, the arrival on map 70
read by a Lua `map=` line (FALLBACK: ENTRANCE). The setup ports past the dungeon's trash to each boss (player setup); doors are crossed
by a click where the card's mechanic needs them, never by a port past a door the card reads.

## 1.4 The Keystone and Ironaya (7228), "IR"

C++: the Keystone's `GOHello` (`uld:39-56`) stores the user (`SetData64(0)`), sets `GO_FLAG_INTERACT_COND` and saves slot 0 DONE; the
instance's timer (27000 ms, `inst:74`, `inst:541-552`) unfreezes Ironaya and opens the Seal; `boss_ironayaAI` attacks `GetData64(0)`.
Rows: `gameobject_scripts` 14393 (`rows:469-472`): p0 flags 4, p1 generic 7000110 at +27 (`rows:460-463`: faction 14, Stoned gone, not
spawning, the Seal open), p2 at +28 ATTACK_START at the user, p3 slot 0 = 3. The marks: `ks` = One's click (the staff's 5 s cast
starts), so the use is at ks+5 and the wake at ks+32.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| IR1 | without the staff a click does nothing | lock 359 | the same | `.debug instancedata 0` -> `Instance data 0 = 0` after the click; F `go~ 124371` | M | = | uld-ironaya |
| IR2 | Ironaya is stone at spawn | `SetFrozenState` (`inst:118-123`) | 722805, gated 349002 | `.list auras` `id: 10255 eff: 0 type: `; `.npc info` `Faction: 35` | M | = (D2) | uld-ironaya |
| IR3 | the staff click uses the Keystone and saves slot 0 | `uld:39-56` | p3 | E `go~ 124371 state 1 -> 0` in ks..ks+8; E `Instance data 0 = 3` after ks+7 | M | = | uld-ironaya |
| IR4 | the used Keystone is not usable again | `GO_FLAG_INTERACT_COND` | p0: flags set 4 | `.gobject info` flags line after ks+8 (a guess on its form, section 7) | M | = | uld-ironaya |
| IR5 | she wakes about 27 s after the use | the timer, `SetUnFrozenState` | 7000110 at +27 | `.list auras` without `id: 10255` and `Faction: 14` in ks+33..ks+38 | M | D3 | uld-ironaya |
| IR6 | the Seal opens with her wake | `DoOpenDoor` | 7000110 OPEN 14394 | E `go~ 124372 state 1 -> 0` in ks+30..ks+36 | M | D3 | uld-ironaya |
| IR7 | she attacks the one who used the Keystone | `AttackStart(GetData64(0))` | p2 at +28 | E `attack start by 7228 on player` in ks+30..ks+38 | M | D3 | uld-ironaya |
| IR8 | her aggro yell, once | `SAY_AGGRO` 3261 | 722801 | chat `None may steal the secrets of the Makers!` mn 1 mx 1 in the fight | M | = | uld-ironaya |
| IR9 | the whole zone in combat with her | `SetInCombatWithZone` | 722801 command 49 | none | U | = | none (One is the zone) |
| IR10 | Knock Away 10101 below 50 %, once | `hasCastedKnockaway` | 722802 HP 49, -100 % threat | E `start 10101 by 7228` within 4 of `h48`, mx 1 to the kill | M | D5 | uld-ironaya |
| IR11 | Arcing Smash 8374 | `Arcing_Timer`, never initialised | 722803 at 3 s, then 13 s (B1) | E `start 8374 by 7228` mn 2 in s3..s3+30 (9.4) | M | D4 (UL2) | uld-ironaya |
| IR12 | War Stomp 11876 below 25 %, once | `hasCastedWstomp` | 722804 HP 24 | E `start 11876 by 7228` within 4 of `h23`, mx 1 to the kill | M | D5 | uld-ironaya |
| IR13 | her melee | | | none | U | = | none (wire.log omits melee) |
| IR14 | the wake looks like a statue coming to life | | | shot `ironaya` at ks+34 | E | = | uld-ironaya |

## 1.5 The Stone Keepers (4857) and their altar, "SK"

C++: event 2228 (`uld:59-71`, a player source only) sets slot 1 IN_PROGRESS; `inst:299-337` wakes the first stone keeper in creation
order (none awake), `SelectNearestTarget(80)`, else FAIL; none left alive gives DONE and the door. FAIL (`inst:339-361`) respawns the
awake and the dead in stone. The keepers' base rows on both worlds: 485701 evade -> `SetData(1, 2)`, 485702 death -> 9874 and
`SetData(1, 1)` (the next keeper). Rows: `event_scripts` 2228 (`rows:484-485`: 7000101 on the nearest stone keeper within 60, gated
10070032; slot 1 = 1 under 10070021), 485703 freeze at spawn (10070022), generic 7000101 / 7000102 (`rows:184-197`), 485702's added
steps (OPEN 14411 and 1 = 3 under 10070038). The altar is a 3-player ritual (`data0` 3, `GameObject.cpp:1877-1944`): the card starts the
event with One's GM cast of 11568 (FALLBACK, 5 s cast; the C++ needs a player source, which One's cast is).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SK1 | the keepers are stone at spawn | template aura 10255, faction 35 | 485703 freeze | `.list auras` `id: 10255 eff: 0 type: `, `Faction: 35` at one keeper | M | = (D2) | uld-keepers |
| SK2 | a lone click on the altar starts nothing | ritual, 3 needed | the same | `Instance data 1 = 0` after the click; F `attack start by 4857` in c0..c0+8 | M | = | uld-keepers |
| SK3 | three players start the ritual | | | none | U | = | none (one player; the cards use SK4's cast) |
| SK4 | the start: slot 1 = 1 and one keeper attacks | `inst:299-330` | 2228 p0 / p1 | E `Instance data 1 = 1` after c1+6; E `attack start by 4857 on player` mn 1 mx 1 in c1..c1+10 | M | = (D1) | uld-keepers |
| SK5 | a second start while one is awake wakes nobody | "one awake" break | 70017 gate | F a second `attack start by 4857` in c1b..c1b+8 | M | = | uld-keepers |
| SK6 | the keeper's Trample 5568 | list 48570 (base) | the same | E `start 5568 by 4857` mn 1 in c2..c2+16 | M | = | uld-keepers |
| SK7 | Self Destruct 9874 at each death | 485702 (base) | the same | E `9874 by 4857` within 3 of `k1` | M | = | uld-keepers |
| SK8 | a death wakes the next | 485702 `SetData(1, 1)` | + 7000101 | E `attack start by 4857 on player` within 6 of `k1`, `k2`, `k3` | M | = (D1) | uld-keepers |
| SK9 | the 4th death: slot 1 = 3 and the Temple Door opens | `encounterDone`, `DoOpenDoor` | 485702 under 10070038 | E `Instance data 1 = 3` after `k4`+3; E `go~ 124367 state 1 -> 0` within 6 of `k4` | M | = | uld-keepers |
| SK10 | an evade fails the event: slot 1 = 2, the keepers stone again | 485701 -> FAIL -> respawn, freeze | 485701 + 7000102 | E `Instance data 1 = 2` in g..g+25; `.list auras` `id: 10255` at the keeper after g+25 | M | = | uld-keepers |
| SK11 | after a fail the cast starts it again | `inst:299` | 70017 passes on 2 | E `Instance data 1 = 1` after c2+6; E `attack start by 4857 on player` in c2..c2+10 | M | = | uld-keepers |
| SK12 | no target within 80 yd fails it | `SelectNearestTarget(80)` else FAIL | 7000101's else: 7000102 | none | U | = | none (the cast is One's: One is always within 80) |
| SK13 | `DATA_KEEPERS_ALTAR` / `DATA_ARCHAEDAS_ALTAR` (10 / 12) | dead code | none | none | U | = | none (no caller) |
| SK14 | a cast after DONE leaves slot 1 = 3 and wakes nobody | IN_PROGRESS then DONE again | 70017 / 349003 gates | `Instance data 1 = 3` after c3+6; F `attack start by 4857` in c3..c3+8 | M | = | uld-keepers |

## 1.6 Archaedas (2748), his wall and the Vault Warders, "AR"

C++: event 2268 (`arch:48-57`, a player source) shuts door 141869, slot 2 IN_PROGRESS and Archaedas casts 10347 on himself;
`boss_archaedasAI::UpdateAI` waits for slot 2 = 1, the awaken timer 4 s, `AttackStart(SelectNearestTarget(80))`, then: the room check
every 500 ms (`arch:164`: him or his victim beyond 38 yd 2D of his spawn -> `EnterEvadeMode`: the nearest in the room, else FAIL,
`arch:227-239`); the wall every 10 s (`SetData(2, IN_PROGRESS)`: the next stone minion gets 10259 and faction 14); <= 66 % 10252 and
6536; <= 33 % the furniture warders despawn, the fighters wake (faction 14, 10254), then 10258 and 6537 (10258 capped at 2 targets,
`uld:80-86`); Ground Tremor 6524 (60 s, then 45 s); `KilledUnit` 6215. Rows: 274801-274811 (`rows:82-92`, `rows:130-164`), the minions'
707605 / 707704 / 730904 / 1012003 and generic 7000103-7000109 (`rows:293-297`). The altar is a 3-player ritual like SK: the card casts
10340 (FALLBACK). The marks: `a` = the cast's end (One's cast + 5 s).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AR1 | Archaedas is stone at spawn | template faction 35, aura 10255 | 274801 freeze (230090) | `.list auras` `id: 10255`, `Faction: 35` | M | = (D2) | uld-archaedas |
| AR2 | the wall and the guardians stone | template aura 10255; `RespawnMinion` | 707601 / 707701 / 730901 base (rows world only, D12) and the freeze | `.list auras` `id: 10255` at a Custodian and a Guardian | M | = (D2) | uld-archaedas |
| AR3 | a lone click on his altar starts nothing | ritual, 3 needed | the same | `Instance data 2 = 0` after the click | M | = | uld-archaedas |
| AR4 | three players start the ritual | | | none | U | = | none (one player) |
| AR5 | the start: slot 2 = 1, his door shuts | event 2268 | 2268 p0-p3 (10070023) | E `Instance data 2 = 1` after a+1; `.gobject info` near 141869 `GO State: 1` | M | = | uld-archaedas |
| AR6 | the awaken spell 10347 on him | `CastSpell(10347)` | 2268 p2 -> 7000103 | E `10347 by` in a-5..a+2 (a guess on the caster, section 7) | M | = | uld-archaedas |
| AR7 | his awaken yell, once | `SAY_AGGRO` 3400 | 274802 | chat `Who dares awaken Archaedas` mn 1 mx 1 | M | = | uld-archaedas |
| AR8 | he attacks 4 s after the awaken | `SelectNearestTarget(80)` | 7000107 nearest player within 80 | E `attack start by 2748 on player` in a+2..a+8 | M | D6 | uld-archaedas |
| AR9 | the wall: a minion wakes every 10 s | `SetData(2, 1)` every 10 s | 274803 -> 7000104 | E `10259 by 2748` mn 2 in a+8..a+32 | M | D1 | uld-archaedas |
| AR10 | a woken minion attacks | 10254, AttackStart | 7000106 at +4 | E `attack start by 7309\|attack start by 7077` mn 1 in a+8..a+36 | M | = | uld-archaedas |
| AR11 | <= 66 %: the Earthen Guardians and 6536 | 10252, `SAY_SUMMON` | 274804 HP 65 | E `start 10252 by 2748` and chat `Awake, ye servants! Defend the Disks!` within 4 of `h64` | M | D5 | uld-archaedas |
| AR12 | <= 33 %: the furniture warders go, the fighters wake, 10258 and 6537 | `arch` 33 % block | 274805 HP 32 | E `gone 10120` mn 2, chat `To my side, brothers! For the Makers!`, `start 10258 by 2748` within 6 of `h31`; E `attack start by 10120 on player` mn 1 in h31..h31+12 | M | D5, D9 | uld-archaedas |
| AR13 | Ground Tremor 6524 at 60 s, then every 45 s | `uiTremorTimer` | 274806 | E `start 6524 by 2748` in a+56..a+66 | M | = | uld-archaedas |
| AR14 | a Custodian's Reconstruct 10260 on him below 50 % | the minion's heal | 730906 under 70043 (HP < 49) | E `start 10260 by 7309` in h48..h48+14 (a guess, section 7) | M | D5 | uld-archaedas |
| AR15 | the warders' Trample 5568 | the minion AI | 1012001 (base) | E `start 5568 by 10120` in h31..h31+14 (a guess) | M | = | uld-archaedas |
| AR16 | his death: slot 2 = 3, the vault and his door open, the minions go | `JustDied`, `inst:465-490` | 274811 -> 7000109 | E `Instance data 2 = 3` after d+3; E `go~ 124369 state 1 -> 0` and `go~ 141869 state 1 -> 0` within 6 of `d`; E `gone 7309` mn 1 | M | = | uld-archaedas |
| AR17 | his kill yell 6215 | `KilledUnit` | 274807 | none | U | = | none (One never dies: `.god on`) |
| AR18 | One out of the room: he evades and the event fails, his door opens | room check, FAIL | 274808 room check, 274809 2 = 2, door open | E `Instance data 2 = 2` in o..o+12; E `go~ 141869 state 1 -> 0` in o..o+12 | M | D8 | uld-archaedas-reset |
| AR19 | home: back to stone, slot 2 = 0, the wall reset | `JustReachedHome` -> `SetData(2, NOT_STARTED)` | 274810 -> 7000108 | E `Instance data 2 = 0` after o+30; `.list auras` `id: 10255` at him | M | = | uld-archaedas-reset |
| AR20 | after a reset the cast starts him again | event 2268 | 230090 passes on 0 | E `Instance data 2 = 1` after a2+1; E `attack start by 2748 on player` in a2+2..a2+8 | M | = | uld-archaedas-reset |
| AR21 | the minions' evade with him | the nearest hostile / their victim | 707606 etc.: THREAT_COPY from 33537 | none | U | D7 | none (no clean read of whom an evading minion picks) |
| AR22 | the minions' base EventAI: 10666 at death, Stoned on reaching home | never (the C++ AI by name) | runs (EventAI) | none | M | D12 | none (a maintainer call, section 8.4) |
| AR23 | 10258 reaches at most 2 warders | `unMaxTargets = 2` | uncapped | none | U | D9 | none (two warders stand in range after the 33 % despawn) |
| AR24 | his melee | | | none | U | = | none (wire.log omits melee) |
| AR25 | the wall waking and the stone look gone | | | shot `wall` at a+24 | E | = | uld-archaedas |

## 1.7 The Jadespine Basilisk (4863), "JB"

C++: `mob_jadespine_basiliskAI` (`cre`): Crystalline Slumber 3636 on the victim at 2 s, then every 28 s, -100 % threat and a retarget;
its `UpdateAI` never calls the spell list. Rows: 486301 (`rows:77`, `rows:114-115`) and `spell_list_id` 0.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| JB1 | Crystalline Slumber 3636 at 2 s, then every 28 s | `Cslumber` | 486301 | E `start 3636 by 4863` in p..p+4; mn 2 in p..p+33 | M | = | uld-basilisk |
| JB2 | the slumber drops the sleeper's threat and he takes another target | -100 %, retarget | 486301 p1 | none | U | = | none (one player: no other target) |
| JB3 | list 48630 (3636 at 5-9 s, 9906) never runs | `UpdateAI` override | `spell_list_id` 0 | F `start 9906 by 4863` in p..p+33 | M | = | uld-basilisk |

## 1.8 Annora (11073), "AN"

C++: `AnnoraAI` (`cre`): `VISIBILITY_OFF` and faction 35 at creation; once no Cleft Scorpid 7078 is alive within 30 yd, `VISIBILITY_ON`
and `MovePoint(-164.3657, 210.7687, -49.572)`. Rows: 1107301 (model 11686 and NOT_SELECTABLE at spawn), 1107302 (condition 70003, out of
combat every 1 s: the model back, selectable, the move, phase 1), `rows:78-79`, `rows:116-121`. The marks: `s10` = the last scorpid's
death.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AN1 | hidden while a scorpid lives | `VISIBILITY_OFF` | model 11686, not selectable | Lua `an=` after `TargetByName('Annora', true)` at gm off before the kills: E `an=nil` | M | D10 | uld-annora |
| AN2 | she shows and walks out after the last scorpid | `VISIBILITY_ON`, `MovePoint` | 1107302 | E `seen 11073` in k10..k10+6; Lua `an=Annora` at its read; `.gps` on her x -164 y 210 (9.3) | M | = | uld-annora |
| AN3 | her trainer window on a click | npc_flags 16 (base) | the same | Lua `tr=<n>` from `GetNumTrainerServices()` after the click: E `tr=[1-9]` (a guess, section 7) | M | = | uld-annora |
| AN4 | her melee | | | none | U | = | none (wire.log omits melee) |
| AN5 | whether the client is sent her before the kills | no (not visible) | yes (an invisible model) | State: wire `seen 11073` before `s10` | M | D10 | uld-annora (a State line, not judged) |
| AN6 | her walk to the point | | | shot `annora` at s10+3 | E | = | uld-annora |

## 1.9 The Lore Keeper of Norgannon (7172), "LK"

C++: `GossipHello` (`cre:74-86`): option "Who are the Earthen?" only with 2278 incomplete, text 1079; 16 options, texts 1080-1094, the
last closes and calls `AreaExploredOrEventHappens(2278)`. Rows: `gossip_menu_id` 717200, menus 717200-717215 (option 0 of 717200 under
70005 = 2278 taken), `gossip_scripts` 717215 (`rows:478`, QUEST_EXPLORED 2278). He is flagged a questgiver (npc_flags 3) and has no quest
relation on d6_world, t1_world or w1_world: neither greeting lists a quest.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LK1 | without 2278 the greeting has no option | `cre:76` | 70005 | Lua `g1 text=Salutations. My function is to offer`, E `g1 n=0` | M | = | uld-lorekeeper |
| LK2 | with 2278 taken: "Who are the Earthen?" | `cre:78` | option 0 | E `g2 n=1 o1=Who are the Earthen?` | M | = | uld-lorekeeper |
| LK3 | the chain: each option leads to the next | `cre:88-160` | 717201-717215 | E `lk2`-`lk16` option texts in order (a11's reads) | M | = | uld-lorekeeper |
| LK4 | the last option closes the gossip and completes 2278 | `AreaExploredOrEventHappens` | 717215 | E `q done=1` (`GetQuestLogTitle` isComplete); E `open=0` | M | = | uld-lorekeeper |
| LK5 | no quest listed in either greeting | no `prepareQuestMenu` | no relation | E `nq=0` (`GetNumGossipAvailableQuests()` + `GetNumGossipActiveQuests()`) | M | = | uld-lorekeeper |

## 1.10 The other bosses (base rows only; one card each, world any)

| # | Mechanic | Base row | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| RV1 | Revelosh: Chain Lightning 16006 (8-13 s, then 18-25 s) | list 69100 | E `start 16006 by 6910` in p+7..p+14 | M | = | uld-revelosh |
| RV2 | Revelosh: Lightning Bolt 15801 (at once, then 2 s) | list 69100 | E `start 15801 by 6910` mn 2 in p..p+8 | M | = | uld-revelosh |
| AK1 | Ancient Stone Keeper: Sand Storms 10132 (4-7 s, then 30-45 s) | list 72060 | E `start 10132 by 7206` in p+3..p+8 | M | = | uld-ancient-keeper |
| GF1 | Galgann: aggro yell 6212 | 729101 | chat `By Thaurissan's beard! Slay them!` within 3 of `p` | M | = | uld-galgann |
| GF2 | Galgann: Amplify Flames 9482 on the victim | 729102 | E `start 9482 by 7291` in p..p+3 | M | = | uld-galgann |
| GF3 | Galgann: Flame Lash 3356 (13-14 s) | list 72910 | E `start 3356 by 7291` in p+12..p+16 | M | = | uld-galgann |
| GF4 | Galgann: Flame Shock 8053 (9 s, then 9 s) | list 72910 | E `start 8053 by 7291` in p+8..p+11 | M | = | uld-galgann |
| GF5 | Galgann: Fire Nova 11969 (17 s) | list 72910 | E `start 11969 by 7291` in p+16..p+20 | M | = | uld-galgann |
| GR1 | Grimlok: Bloodlust 6742 at 30 % | 485401 | E `start 6742 by 4854` within 4 of `h29` | M | = | uld-grimlok |
| GR2 | Grimlok: aggro yell 6213 | 485402 | chat `Me Grimlok, king!` within 3 of `p` | M | = | uld-grimlok |
| GR3 | Grimlok: kill yell 6214 | 485403 | none | U | = | none (One never dies) |
| GR4 | Grimlok: Shrink 11892 (18-25 s) | list 48540 | E `start 11892 by 4854` in p+17..p+26 | M | = | uld-grimlok |
| GR5 | Grimlok: Chain Bolt 8292 (8 s) | list 48540 | E `start 8292 by 4854` in p+7..p+10 | M | = | uld-grimlok |
| GR6 | Grimlok: Tremor Totem 8143 (5 s) | list 48540 | E `start 8143 by 4854` in p+4..p+7 | M | = | uld-grimlok |
| GR7 | Grimlok: Lightning Bolt 9532 (at once, then 2 s) | list 48540 | E `start 9532 by 4854` in p..p+4 | M | = | uld-grimlok |
| OS1 | Obsidian Sentinel: the 80 / 60 / 40 / 20 % steps' emote | 702301-702304 | chat `chips and splinters` within 4 of `h79`, `h59`, `h39`, `h19` | M | = | uld-obsidian |
| OS2 | Splintered Obsidian 10072 at each step | 702301-702304 | E `10072 by 7023` within 4 of each step mark | M | = | uld-obsidian |
| OS3 | Summon Obsidian Shard 10061 at each step | 702301-702304 | E `seen 7209` mn 1 within 6 of `h79` | M | = | uld-obsidian |
| OS4 | Spell Reflection 9941 kept up (event 27, missing aura) | 702305 | `.list auras` `id: 9941 eff: 0 type: ` at p+3 | M | = | uld-obsidian |
| LD1 | Baelog flees at 15 % | 690601 | E `move 6906` within 4 of `h14` | M | = | uld-lost-dwarves |
| LD2 | Baelog: Strike 14516 (4-7 s), Shoot 15620 | list 69060 | E `start 14516 by 6906\|start 15620 by 6906` in p..p+10 | M | = | uld-lost-dwarves |
| LD3 | Eric: Rushing Charge 6268 at aggro | 690701 | E `start 6268 by 6907` from the step's start to `ej` (he joins Baelog by assistance) | M | = | uld-lost-dwarves |
| LD4 | Olaf: Shield Slam 8242 (0-5 s, then 6-16 s) | 690801 | E `start 8242 by 6908` in po..po+6 | M | = | uld-lost-dwarves |

## 1.11 The state after a load ("L")

C++: `Load` (`inst:509-530`) reads the three encounters and sets every one that is not DONE to NOT_STARTED; `OnCreatureCreate` /
`OnObjectCreate` (`inst:96-180`) skip the freeze and open the doors of a DONE encounter. Rows: the slots carry flags 3
(`ENCOUNTER | RESET_IN_PROGRESS`, `src/game/ObjectMgr.h:659-664`): `GenericInstanceData::Load` turns 1 into 0 and keeps 2 and 3; the
freezes (349002, 349003, 230090) and `gameobject_spawn_state` (10070024, 10070025, 70026, 14422 ord 1) read the kept slots.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | three DONE slots survive a load | `strInstData` | flags 3 keep 3 | `.debug instancedata 0` / `1` / `2` -> `Instance data N = 3` after `re` | M | = | uld-reload |
| L2 | the Seal comes open | `inst:170-174` | 14394 state 0 under 10070024 | E `go+ 124372 state 0` | M | = | uld-reload |
| L3 | the Keystone comes used | `inst:175-178` | 14393 flags set 4 | `.gobject info` flags line (IR4's form) | M | = | uld-reload |
| L4 | the keepers' Temple Door comes open | `inst:153-157` | 14411 state 0 under 10070025 | E `go+ 124367 state 0` | M | = | uld-reload |
| L5 | Archaedas's door comes open | `inst:158-162` | 14441 state 0 under 70026 | E `go+ 141869 state 0` | M | = | uld-reload |
| L6 | the Ancient Vault comes open | `inst:163-169` | 14422 ord 1 under 70026 | E `go+ 124369 state 0` | M | = | uld-reload |
| L7 | Ironaya comes awake (no freeze) | `inst:118-123` | 722805 gated 349002 | `.npc info` `Faction: 415`; `.list auras` without `id: 10255` | M | = | uld-reload |
| L8 | a FAIL slot after a load | NOT_STARTED (0) | kept (2) | none | M | D11 | none (no gate reads 2 differently from 0; section 8.4) |
| L9 | an IN_PROGRESS slot after a load | 0 | 0 (`RESET_IN_PROGRESS`) | none | U | = | none (the unload needs an empty instance, and an empty instance evades every fight first) |

## 1.12 Trash, objects and areatriggers (no card)

The same base rows on both worlds, no module line: a card would compare a world with itself (the module-parity rule asks no trash card,
WC 1.11, RFK X1, BFD T1-T5, SFK 1.12, RFD 1.12). The class says what a card could read; "none" says why there is none.

| # | What | Source | Class | Card |
|---|---|---|---|---|
| T1 | the trash's EventAI (Stonevault, Earthen, Shadowforge, Dark Iron, Venomlash, Cleft Scorpids) | base | M | none (trash) |
| T2 | the paths of 27471, 27472, 27473, 27505, 28365, 30110, 33512 (entries 4860, 4855, 4851) | base `creature_movement` | U | none (a path) |
| T3 | the creature groups (leaders 27489, 27486, 27488; Galgann's and Grimlok's packs) | base `creature_groups` | M | none (trash; the boss cards kill the packs as setup) |
| T4 | the holograms 142488 / 170353 and the Magenta Cap Clusters trap 128196 (type 6) | base | M | none (objects) |
| T5 | the chests, the urn, the Tablet of Will, Baelog's Chest and Journal | base | M | none (loot, quests) |
| T6 | the Discs of Norgannon 131474: quests 2278-2280 | base | M | none (quest data; LK4 reads 2278's credit) |
| T7 | the Remains of a Paladin 6912: quests 2200 / 2284 -> 2201 / 2318 | base | M | none (quests) |
| T8 | the World Trigger 15384 by the Discs | base | U | none (no script, no row) |
| T9 | the Temple Door 124368 and the Echomok Door 124370 (lock 86) | base | M | none (doors with no script) |
| X1 | areatrigger 822: quest 2240 "The Hidden Chamber" | base `areatrigger_involvedrelation` | M | none (a quest) |
| X2 | areatriggers 286 / 288: the front way in and out | base `areatrigger_teleport` | M | uld-reload (the way out and in; read by Lua `map=` premises) |
| X3 | areatriggers 902 / 882: the back way in and out | base | M | none (teleports) |
| X4 | no `scripted_areatrigger`, no `instance_hook_script`, no pool, no `game_event_creature` on map 70 | | U | none (nothing bound) |

## 1.13 Parity differences (D)

C++ is the reference; a D is a rows detail the rows cannot say or a defect for the rows package, never worked around in a card. All
twelve are this sheet's; no step-by-step rows check of the Uldaman package has reported yet.

| D | What differs | C++ | Rows | Seen by |
|---|---|---|---|---|
| D1 | the wake order (the keepers, the wall) | the creation order (`vStoneKeeper`, `vArchaedasWallMinions`) | the nearest stone keeper within 60 yd of the source (2228 p0); the wall in guid order (7000104, 10070035) | no read: SK4, SK8 and AR9 hold for any order |
| D2 | the stone state's `UNIT_FLAG_SPAWNING` | only after `SetFrozenState` (Ironaya, a FAIL respawn); a spawn keeps the template's aura 10255 and faction 35 without the flag | every freeze row sets it (485703, 274801, 722805, 1012005, the minions') | no clause (the cards read the aura and the faction) |
| D3 | Ironaya's wake and attack | 27 s timer, then `AttackStart` | 7000110 at +27, ATTACK_START at +28 | IR5-IR7: the ks+30..ks+38 windows hold both |
| D4 | Ironaya's first Arcing Smash | `Arcing_Timer` never initialised (`boss_ironaya.cpp:47`, `Reset` 52-56): whatever the memory held | at 3 s, then 13 s (722803, B1) | IR11 (mn 2 in 30 s). Red on a C++ world is the module defect, filed as UL2 (round 2: i1 none in 75 s, i2 / w2 at the pull) |
| D5 | the HP thresholds | Ironaya < 50 / < 25 %, Archaedas <= 66 / <= 33 %, Reconstruct < 50 % | 49 / 24, 65 / 32, 49 (`EVENT_T_HP` n - 1, d6 a93dd40ab) | IR10, IR12, AR11, AR12, AR14: the `hp_to` steps (48, 23, 64, 31) sit below both |
| D6 | whom Archaedas attacks at the wake | `SelectNearestTarget(80)` (any hostile unit) | the nearest player within 80 (7000107) | AR8: One alone, the same |
| D7 | the minions' evade | the nearest hostile, else their victim | THREAT_COPY from Archaedas (707606 etc.) | AR21: U |
| D8 | the room evade | the nearest unit in the room, else FAIL | the threat dropped and an evade; 274809 FAIL on the evade | AR18: One alone, both FAIL |
| D9 | Awaken Vault Warder 10258's targets | at most 2 (`spell_uldaman_awaken_vault_warder`) | uncapped | AR23: U (two in range) |
| D10 | Annora hidden | `VISIBILITY_OFF` | model 11686 and NOT_SELECTABLE | AN1 (both nil, a guess, section 7), AN5 (a State line) |
| D11 | a load's reset of slots not DONE | every one to 0 | 1 to 0; 2 kept | L8: no card |
| D12 | the minions' base EventAI (10666 at death, Stoned on reaching home: 707601-707604, 707701-707703, 730901-730903, 1012001-1012002) | never runs (the C++ AI by name) | runs (`ai_name` EventAI since d6 2c55d56fa) | AR22: no clause, a maintainer call |

Equal by construction (no D): the keepers' base rows (485701, 485702, list 48570) run on both worlds; the Keystone's flag (4 =
`GO_FLAG_INTERACT_COND` on both); the 10 s wall clock; the tremor's 60 s / 45 s; the warders' wake (faction 14, 10254); the death's despawns
and doors; the Lore Keeper's 16 texts and the 2278 credit; Annora's 30 yd scorpid check and her point; the basilisk's 2 s / 28 s; a
second start while a keeper is awake (C++ "one awake" break, rows 70017); a cast after DONE (C++ passes through IN_PROGRESS back to DONE
inside one call, rows gated): slot 1 = 3 either way; the instance store's DONE slots after a load.

## 1.14 Under the loaded module (what the as_rows state adds on a C++ world)

The as_rows keeps every `script_name` (AM1); a script found by name comes first. Every added script step is gated by condition 43001
(`CONDITION_INSTANCE_SCRIPTED` reversed): on a C++ world map 70 has its instance script and the step is skipped.

| Rows the package writes | Acts on a C++ world that carries them? | Why |
|---|---|---|
| `ai_name` EventAI on 2748, 4863, 7076, 7077, 7228, 7309, 10120, 11073 and their `creature_ai_*` rows (the minions' base rows included) | no | the C++ AI takes the creature by its script name |
| 4863 `spell_list_id` 0 | no effect | the C++ basilisk never calls its list |
| the keepers' added rows 485703, 7000101 / 7000102 steps | no | every step under 43001 (10070022, 10070033, 10070038; 485701's 7000102 under 43001) |
| `event_scripts` 2228 / 2268 | no | the C++ `ProcessEventId` returns true; the steps are gated by 43001 too |
| `gameobject_scripts` 14393 | runs, every step skipped | `GOHello_go_keystone_chamber` returns false, so the DB script starts; p0, p1, p3 under 10070020, p2 under 43001 |
| generic 7000101-7000110 | no | started only by the rows above |
| 7172 `gossip_menu_id` 717200, menus 717200-717215, `gossip_scripts` 717215 | no | `GossipHello` returns true: the C++ menu is sent, the DB menu never |
| `gameobject_spawn_state` 14393, 14394, 14411, 14441, 14422 | no effect | every row under 43001 (10070024, 10070025, 70026) |
| `instance_data_slot` 70 / 0-2 | no effect | read only by the generic store; a C++ map has the C++ instance |
| conditions (`INSERT IGNORE`, `rows:56`) | as written by whichever package came first | open SELECT 5 |

Verdict: a C++ world may carry the package; nothing in it acts there.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Replaced by |
|---|---|---|---|
| a11 (`_dungeon`) | Annora (DisplayID 11686 / 10609, per-scorpid kills), the Lore Keeper's 16-option chain under the unloaded module, Ironaya (`.additem 7733`, the Keystone click, `GO State: 0`, the yell, "Ironaya hits you", Knock Away), then the module loaded and `Instance data 0 = 3` | a two-mode card (`module unload/load mod-uldaman` inside it), which the one-card rule forbids; its header's "World: i2 only" names one world; the DisplayID reads measure the rows' model, not the C++ visibility (D10) | uld-annora (AN1-AN6), uld-lorekeeper (keeps lk1-lk16), uld-ironaya (IR1-IR14) |
| a11-d6 (`_dungeon`) | a11 without the module lines, for i3 | for the rows world only: a world twin | the same three |
| ar21 (`Lore-Keeper`) | the Lore Keeper's chain with the module loaded, the greeting `Salutations. My function is to offer`, the 2278 credit | yes on a C++ world; "World: i2 only" makes it the C++ twin of a11-d6's chain | uld-lorekeeper (LK1-LK5 with its reads) |

All three are removed (section 8.2). Their run ids i3-20261025-024107 (no staff, no use) and i3-20261025-025802 (9577 starts, `go~
124371 state 1 -> 0` 5 s later; at 29 s Ironaya still stone) are kept as section 7's notes. `MAP.tsv` and `INDEX.md` lose their three
lines.

## 3. Gap classes (every E and U line)

- **E** (eyes): IR14 (Ironaya's wake), AR25 (the wall waking), AN6 (Annora's walk).
- **U** (unobservable), each with its reason in its row: IR9 (One is the zone), IR13, AR24, AN4 (wire.log omits melee), SK3, AR4 (the
  3-player rituals), SK12 (One is always within 80), SK13 (no caller), AR17, GR3 (One never dies), AR21 / D7 (no clean read), AR23 / D9
  (two warders in range), JB2 (no other target), L9 (never reached), T2 (a path), T8, X4 (nothing bound).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), a level 60 warrior, `.god on` in the setup (the fights are read, not survived). GM only
for the setup and for reads (`.gm on/off`, `.god on`, `.instance unbind 70`, `.go creature|xyz`, `.damage`, `.die`, `.cast self`,
`.additem`, `.quest add`, `.debug instancedata`, `.gobject info`, `.list auras`, `.npc info`, `.npc aiinfo`, `.npc summon`, `.modify
faction`, `.combatstop`), each that stands in for a player act marked `# FALLBACK`. A pull is One at `.gm off` 2 yd from the unit; a
click is One at `.gm off` within 3 yd. The rituals' starts are One's GM casts (11568, 10340; FALLBACK for the 3-player click). No bot.

**Lead faction:** the lead follows the faction of the content (Uldaman is neutral; the cards play One unless an NPC is faction-gated).
- `uld-lost-dwarves`: Orko (Horde, alone, no bots). Baelog, Eric and Olaf (6906-6908) are faction 122 (Ironforge), hostile to the Horde only, so no `.modify faction` is needed.
  All three are hostile to Orko, so the setup's clean-up keeps all three, and Eric (5.6 yd from Baelog, the same faction template) joins
  Baelog's fight by `Creature::CallAssistance` (10 yd, 1.5 s): Baelog and Eric are read in one step. `.god on` stays: the fights are
  read, not survived, Orko meets two dwarves at once, and the HP steps are GM hits.

## 5. Card plan (14 cards, the whole of Uldaman)

| Card | Group | World | Steps | Measures | Est |
|---|---|---|---|---|---|
| uld-ironaya | `Ironaya` | both | Setup; No staff; Keystone; Wake; Fight | IR1-IR8, IR10-IR12, IR14 | 200 s |
| uld-keepers | `Stone-Keepers` | both | Setup; Lone click; Start; Fail; Restart; Four; After | SK1, SK2, SK4-SK11, SK14 | 330 s |
| uld-archaedas | `Archaedas` | both | Setup; Lone click; Start; Wall; 66; 50; 33; Death | AR1-AR3, AR5-AR16, AR25 | 400 s |
| uld-archaedas-reset | `Archaedas` | both | Setup; Start; Out; Home; Again | AR18-AR20 | 220 s |
| uld-reload | `_dungeon` | both, i2 or i3 only | Setup; Keystone; Keepers; Archaedas; Out; In; Reads; Control | L1-L7, X2 | 330 s (+ the wait) |
| uld-lorekeeper | `Lore-Keeper` | both | Setup; No quest; Chain | LK1-LK5 | 120 s |
| uld-annora | `Annora` | both | Setup; Hidden; Scorpids; Out; Trainer | AN1-AN3, AN5, AN6 | 160 s |
| uld-basilisk | `Jadespine-Basilisk` | both | Setup; Fight | JB1, JB3 | 80 s |
| uld-revelosh | `Revelosh` | any | Setup; Fight | RV1, RV2 | 70 s |
| uld-ancient-keeper | `Ancient-Stone-Keeper` | any | Setup; Fight | AK1 | 70 s |
| uld-galgann | `Galgann` | any | Setup; Fight | GF1-GF5 | 90 s |
| uld-grimlok | `Grimlok` | any | Setup; Fight | GR1, GR2, GR4-GR7 | 110 s |
| uld-obsidian | `Obsidian-Sentinel` | any | Setup; Fight | OS1-OS4 | 110 s |
| uld-lost-dwarves | `Lost-Dwarves` | any | Setup; Baelog and Eric; Olaf | LD1-LD4 | 150 s |

"both" = a card whose rows differ between the worlds (the module's units, the instance's slots, the Lore Keeper's menu); "any" = no
module line and no slot read. The lab runs every card on a C++ and a rows world either way. No card is expected red on a rows world by a
known defect (D12 has no clause, section 8.4); IR11 may be red on a C++ world (D4, a C++ defect).

### 5.1 Card spec for `uld_cards.py`

Write `test-cases/Uldaman/uld_cards.py` on the pattern of `Shadowfang-Keep/sfk_cards.py` (its `say`, `w`, `lua`, `mark`, `shot`,
`wait_for`, `until`, `click`, `click_obj`, `walk_to`, `pick`, `pick_alive`, `clear_target`, `gm_pick`, `E` / `F` / `EYES` / `FERR`,
`state`, `kill`, `pull`, `hp_to`, `kill_adds`, `new_instance`, `lab_proof`, `setup_step`, `finish`, `add`, `reload_steps` with
`RELOAD_UNLOAD_DELAY_MS` 20000, `RELOAD_WAIT` 30 and `RELOAD_CONF`, `plain_boss`, `render`, `write_card`, `update_map`, `retire`,
`GM_HIT = ".damage %d 1 585"`) and `Wailing-Caverns/wc_cards.py` (its `gated_dmg`, `gm_kill`, `kill_nearby`, `gossip_read`, `EC(spell,
entry, quote)`). `OUTSIDE = ".go xyz -6066.2 -2954.6 209.8 0"`, `UNBIND = ".instance unbind 70"`, `ENTRANCE = ".go xyz -228.9 46.1
-46.0 70"`. Each card's `[card]`: `dungeon = "Uldaman"`, `suites = ["Uldaman"]`, `covers = ["modules/mod-uldaman/"]`, `depends` = core
module, `rows:Uldaman`, `trt:crates/trt/`; `[env] party = ["One"]`, `group = false`. Quotes cite the row ids (`IR3: ...`). Card text,
step names and comments in English.

Rules every card keeps:
- Every Setup opens with the lint's lab proof (`{mark="ai"}`, `.npc aiinfo` at the card's unit, `wait 2`); the world proof's premise
  accepts `<C++ class>|CreatureEventAI` (the classes in the header).
- Every NPC aura is a `.list auras` read in the form `id: <spell> eff: 0 type: `; a faction is `.npc info` `Faction: N`.
- Every slot is `.debug instancedata N` -> `Instance data N = V`, read after a `.gps` chat line inside the window.
- Every kill is an `until` on `UnitName('target')` first (a Lua `.damage` hits the old selection); a GM kill of a unit the card does
  not fight is marked FALLBACK; GM hits are `.damage N 1 585`, in steps small enough that an HP event fires at its mark.
- `pick_alive` tabs past corpses; `.combatstop One` after every pack kill.
- The player walks into reach (3 yd) before every click; the basilisk 30084 (a wanderer) is reached by `.go xyz` and `pick`.
- The ritual starts are `clear_target()` and `.cast self 11568` / `.cast self 10340` (FALLBACK, quoted "the altar is a 3-player ritual
  (data0 3): One's cast of the altar's spell stands in for it"), One at `.gm off` 3 yd from the altar; the mark is the cast's start,
  the event fires 5 s later.
- Every window is bounded by marks inside its step; every chat forbid has a chat line inside its window (a `.gps`); yells that only
  reach chat take `anchor_log = "chat"`. Every Uldaman line is language 0: no Orcish or Dwarvish handling.
- Triggered or self-cast spells (10347, 10259, 9874, 10072) are read as `X by Y` (start or hit), not `start`.
- Premises are `premise=True` ("nelze posoudit" when they fail).
- The `.god on` One never dies: no kill yell is read (AR17, GR3).

**uld-ironaya** (IR1-IR8, IR10-IR12, IR14), timeout 320
- Setup: new instance, `.go xyz -232.0 242.0 -50.9 70` (3 yd from the Keystone), the trash within 30 yd of the Keystone and of the Seal
  dies (FALLBACK), `.combatstop One`. She stands behind the Seal, out of a pick's reach from the Keystone: `.go creature 54080`,
  `gm_pick('Ironaya')`, lab proof with world proof (premise E `boss_ironayaAI|CreatureEventAI`), `.list auras` and `.npc info` (IR2: E
  `id: 10255 eff: 0 type: `, E `Faction: 35`), `clear_target()`, back to the Keystone (setup moves). `.debug instancedata 0`: premise E
  `Instance data 0 = 0`.
- "No staff": `.gm off`, click 14393 (mark `c0`), `.gps` at c0+6, `.debug instancedata 0` at c0+6. Checks: E `Instance data 0 = 0`
  after c0 (IR1); F `go~ 124371` in c0..c0+6 (IR1).
- "Keystone": `.additem 7733` (FALLBACK: the staff is a quest reward), `.gm off`, click 14393 (mark `ks`), `.debug instancedata 0` at
  ks+7, `.gobject info` at ks+8 (One stands at the Keystone, the nearest object). Checks: E `go~ 124371 state 1 -> 0` in ks..ks+8 (IR3);
  E `Instance data 0 = 3` after ks+7 within 3 (IR3); E the flags line holds 4 (IR4, the form in section 7).
- "Wake": `walk_to(-234.6, 290.0)` (in front of the Seal, through no door), hold; shot `ironaya` at ks+34 (IR14); `.list auras` and
  `.npc info` at Ironaya at ks+36 (`gm_pick`; then `clear_target()`). Checks: E `go~ 124372 state 1 -> 0` in ks+30..ks+36 (IR6); E `attack
  start by 7228 on player` in ks+30..ks+38 (IR7); E `Faction: 14` and F `id: 10255` in ks+35..ks+38 (IR5); chat E `None may steal the
  secrets of the Makers!` in ks+30..ks+40 (IR8).
- "Fight": `pick('Ironaya')`, hold in melee to ks+64; `hp_to` 48 % (mark `h48`), hold 6 s, `hp_to` 23 % (mark `h23`), hold 6 s, gated
  kill (23802 HP). Checks: E `start 8374 by 7228` mn 2 in ks+32..ks+64 (IR11; red on a C++ world is D4, quoted so); E `start 10101 by
  7228` within 4 of `h48`, mx 1 in h48..kill (IR10); E `start 11876 by 7228` within 4 of `h23`, mx 1 (IR12); chat `None may steal` mx 1
  over the card (IR8); FERR from Setup.

**uld-keepers** (SK1, SK2, SK4-SK11, SK14), timeout 480
- Setup: new instance, `.go xyz 104.8 268.5 -26.5 70` (4 yd from the altar 40696), the Earthen trash within 40 yd dies (FALLBACK),
  `.combatstop One`, lab proof at the nearest Stone Keeper (premise E `CreatureEventAI`, both worlds), `.list auras` and `.npc info`
  there (SK1). `.debug instancedata 1`: premise E `Instance data 1 = 0`.
- "Lone click": `.gm off`, click 40696 (mark `c0`), `.gps` and `.debug instancedata 1` at c0+6. Checks: E `Instance data 1 = 0` (SK2);
  F `attack start by 4857` in c0..c0+8 (SK2).
- "Start": `clear_target()`, `.cast self 11568` (mark `c1`), hold to c1+10; a second `.cast self 11568` at c1+10 (mark `c1b`), hold
  8 s; `.debug instancedata 1` at c1+7. Checks: E `Instance data 1 = 1` (SK4); E `attack start by 4857 on player` mn 1 mx 1 in
  c1..c1+10 (SK4); F `attack start by 4857` in c1b..c1b+8 (SK5).
- "Fail": `.gm on` (mark `g`: One is no longer a target, the keeper evades), hold 25 s, `.debug instancedata 1` at g+8, `gm_pick('Stone
  Keeper')` at g+25 and `.list auras`. Checks: E `Instance data 1 = 2` in g..g+25 (SK10); E `id: 10255 eff: 0 type: ` after g+25
  (SK10).
- "Restart": `.gm off`, `.cast self 11568` (mark `c2`), `.debug instancedata 1` at c2+7, hold in melee 16 s at the keeper
  (`pick_alive('Stone Keeper')`). Checks: E `Instance data 1 = 1` (SK11); E `attack start by 4857 on player` in c2..c2+10 (SK11); E
  `start 5568 by 4857` mn 1 in c2..c2+16 (SK6).
- "Four": four gated kills (`.damage 6400 1 585`, `pick_alive('Stone Keeper')` before each; marks `k1`..`k4`), 6 s between, the next
  keeper's attack read; `.debug instancedata 1` at k4+3, `.gps`. Checks: E `9874 by 4857` within 3 of `k1` (SK7); E `attack start by
  4857 on player` within 6 of `k1`, `k2`, `k3` (SK8); E `Instance data 1 = 3` after k4+3 (SK9); E `go~ 124367 state 1 -> 0` within 6 of
  `k4` (SK9).
- "After": `.cast self 11568` (mark `c3`), `.debug instancedata 1` at c3+7, `.gps` at c3+8. Checks: E `Instance data 1 = 3` (SK14); F
  `attack start by 4857` in c3..c3+8 (SK14); FERR from Setup.

**uld-archaedas** (AR1-AR3, AR5-AR16, AR25), timeout 560
- Setup: new instance, `.go xyz 66.0 254.0 -52.1 70` (outside his door, 42 yd from his spawn), `.gobject info` (State: his door),
  `.gm off`, click 14441 (One's door; FALLBACK `.go xyz 92.5 267.5 -52.1 70` if `GO State: 0` does not follow, quoted), walk to
  `walk_to(93.5, 268.0)` (3 yd from the altar 40698). Lab proof at Archaedas (premise E `boss_archaedasAI|CreatureEventAI`) and at the
  nearest Earthen Custodian (premise E `mob_archaedas_minionsAI|CreatureEventAI`). `.list auras` and `.npc info` at him (AR1), `.list
  auras` at the Custodian and at an Earthen Guardian (AR2). `.debug instancedata 2`: premise E `Instance data 2 = 0`.
- "Lone click": click 40698 (mark `c0`), `.debug instancedata 2` at c0+6. Check: E `Instance data 2 = 0` (AR3).
- "Start": `clear_target()`, `.cast self 10340` (mark `c`), mark `a` at c+5, `.debug instancedata 2` at a+2, `.gobject info` at the
  door by `.go xyz 72.5 258.0 -52.1 70` and back at a+3 (a setup move inside the room, quoted). Checks: E `Instance data 2 = 1` (AR5);
  E `GO State: 1` (AR5); E `10347 by` in c..a+2 (AR6); chat E `Who dares awaken Archaedas` mn 1 mx 1 in c..a+10 (AR7); E `attack start
  by 2748 on player` in a+2..a+8 (AR8).
- "Wall": `pick('Archaedas')`, hold in melee to a+36; shot `wall` at a+24. Checks: E `10259 by 2748` mn 2 in a+8..a+32 (AR9); E `attack
  start by 7309|attack start by 7077` mn 1 in a+8..a+36 (AR10).
- "66": `hp_to` 64 % (mark `h64`), hold to a+66 in melee. Checks: E `start 10252 by 2748` within 4 of `h64` (AR11); chat E `Awake, ye
  servants! Defend the Disks!` within 4 of `h64` (AR11); E `start 6524 by 2748` in a+56..a+66 (AR13).
- "50": `hp_to` 48 % (mark `h48`), hold 14 s. Check: E `start 10260 by 7309` in h48..h48+14 (AR14, a guess: the Custodian woken by the
  wall must still live; `kill_nearby` is not used on the minions).
- "33": `hp_to` 31 % (mark `h31`), hold 14 s. Checks: E `gone 10120` mn 2 within 6 of `h31`; chat E `To my side, brothers! For the
  Makers!` within 4; E `start 10258 by 2748` within 6; E `attack start by 10120 on player` mn 1 in h31..h31+12 (AR12); E `start 5568 by
  10120` in h31..h31+14 (AR15, a guess).
- "Death": gated kill (32835 HP; mark `d`), `.debug instancedata 2` at d+3, `.gps` at d+4, hold to d+8. Checks: E `Instance data 2 = 3`
  (AR16); E `go~ 124369 state 1 -> 0` and E `go~ 141869 state 1 -> 0` within 6 of `d` (AR16); E `gone 7309` mn 1 in d..d+8 (AR16);
  FERR from Setup.

**uld-archaedas-reset** (AR18-AR20), timeout 360
- Setup: uld-archaedas's Setup to the altar (lab proof at him only).
- "Start": `.cast self 10340` (mark `c`, `a` at c+5), `pick('Archaedas')`, hold to a+8. Premise E `attack start by 2748 on player` in
  a+2..a+8.
- "Out": `.go xyz 50.0 247.2 -26.5 70` (mark `o`: 60 yd 2D from his spawn, beyond the 38 yd room; FALLBACK, quoted "his door is shut
  during the fight; a wipe is the player's way out and One is god"), `.gps`, `.debug instancedata 2` at o+8 and o+12. Checks: E
  `Instance data 2 = 2` in o..o+12 (AR18); E `go~ 141869 state 1 -> 0` in o..o+12 (AR18).
- "Home": hold to o+30, `.go xyz 93.5 268.0 -52.1 70` (back to the altar, a setup move), `.debug instancedata 2`, `gm_pick('Archaedas')`,
  `.list auras`. Checks: E `Instance data 2 = 0` after o+30 (AR19); E `id: 10255 eff: 0 type: ` (AR19).
- "Again": `clear_target()`, `.gm off`, `.cast self 10340` (mark `c2`, `a2` at c2+5), `.debug instancedata 2` at a2+2, hold to a2+8,
  then `.gm on` and out by the same port (the card leaves him to reset). Checks: E `Instance data 2 = 1` (AR20); E `attack start by 2748
  on player` in a2+2..a2+8 (AR20); FERR from Setup.

**uld-reload** (L1-L7, X2), on sfk-reload's pattern and its `RELOAD_CONF` text: `NEEDS Instance.UnloadDelay <= 20000` on the world (i2
and i3 have 20000); no `.instance unload`.
- Setup: new instance through areatrigger 286 (One `walk_to` from OUTSIDE; Lua `map=70` premise, X2), lab proof at Ironaya by `.go
  creature 54080` (premise E `boss_ironayaAI|CreatureEventAI`); `.npc summon 721` (a Rabbit, absent from map 70: the load marker, a
  summon is not saved) at the landing -228.9 46.1, Lua `marker=<present|none>`. Premise E `marker=present`.
- "Keystone": uld-ironaya's Keystone step (the staff, the click, mark `ks`), `.gm on` at ks+6 (she wakes at a GM and finds no target),
  `.debug instancedata 0` at ks+7. Premise E `Instance data 0 = 3`.
- "Keepers": `.go xyz 104.8 268.5 -26.5 70`, the Earthen trash within 40 yd dies (FALLBACK), `.gm off`, `.cast self 11568`, four gated
  kills (`pick_alive('Stone Keeper')`), `.debug instancedata 1`. Premise E `Instance data 1 = 3`.
- "Archaedas": `.go xyz 93.5 268.0 -52.1 70` (FALLBACK past his door, quoted: his fight is uld-archaedas's), `gm_pick('Archaedas')`,
  `.die` (FALLBACK: a stone kill, so slot 2 = 3 without a fight), `.debug instancedata 2`. Premise E `Instance data 2 = 3`.
- "Out": ENTRANCE (a marked setup move), `walk_to` into areatrigger 288 (-228.193 34.1602, r 10); a marked OUTSIDE only if still
  inside; Lua `map=0` (X2); wait `RELOAD_WAIT` (30 s) outside.
- "In": `walk_to` into areatrigger 286 (-6053.73 -2954.63, r 10), mark `re` at the arrival (Lua `map=70`, FALLBACK ENTRANCE only if not
  through); hold 10 s.
- "Reads": `.debug instancedata 0`, `1`, `2`; `.go xyz -232.0 242.0 -50.9 70` and `.gobject info` (the Keystone); `.go xyz -234.6 290.0
  -47.6 70`, `gm_pick('Ironaya')`, `.npc info`, `.list auras`; `.go xyz 120.0 280.0 -26.4 70` (the keepers' door streams in); `.go xyz
  93.5 268.0 -52.1 70` (his door and the vault stream in). Checks: E `Instance data 0 = 3`, `Instance data 1 = 3`, `Instance data 2 = 3`
  after `re` (L1); E `go+ 124372 state 0` (L2); E the Keystone's flags line holds 4 (L3); E `go+ 124367 state 0` (L4); E `go+ 141869
  state 0` (L5); E `go+ 124369 state 0` (L6); E `Faction: 415` and F `id: 10255` at Ironaya (L7).
- "Control" (a `state()` step): ENTRANCE, Lua `marker=` again. Check: E `marker=none` ("State: new map; otherwise cannot judge",
  sfk-reload's quote).

**uld-lorekeeper** (LK1-LK5), timeout 200
- `[setup] quests_absent = [2278]`. Setup: new instance, `.go xyz 145.0 309.0 -52.2 70` (FALLBACK past the vault door, quoted: the
  vault opens on Archaedas's death, which is uld-archaedas's), lab proof at him (no world proof: a gossip script).
- "No quest": `.gm off`, click 1246087 (mark `g1`), `gossip_read('g1')` (the greeting text and the option count), Lua `nq=<n>` (the
  available plus active gossip quests), close. Checks: E `g1 text=Salutations. My function is to offer` (LK1); E `g1 n=0` (LK1); E
  `nq=0` (LK5).
- "Chain": `.quest add 2278` (FALLBACK: normally the Discs 131474's quest), click (mark `g2`), `gossip_read('g2')`, Lua `nq=` again;
  then 16 rounds of `SelectGossipOption(1)` and a read `lk<i> o1=<text>` (a11's lk1-lk16 texts, section 1.9's C++ strings); after the
  16th, Lua `open=<0|1>` (`GossipFrame:IsVisible()`), `q done=<0|1>` (`GetQuestLogTitle` of "The Platinum Discs"). Checks: E `g2 n=1
  o1=Who are the Earthen?` (LK2); E `nq=0` (LK5); E each `lkN o1=` text in order (LK3); E `open=0` and E `q done=1` (LK4); FERR.

**uld-annora** (AN1-AN3, AN5, AN6), timeout 280
- Setup: new instance, `.go xyz -150.0 196.0 -49.6 70` (10 yd from her spot, the scorpids' edge), the Rockchewer 27542 and the Oracle
  27539 die (FALLBACK, outside the 30 yd check), `.combatstop One`. No lab proof at Annora yet (unseen on a C++ world): the lint's lab
  proof at the nearest Cleft Scorpid (premise E `CreatureEventAI`).
- "Hidden": `.gm off`, Lua `TargetByName('Annora', true)` and `an=<UnitName or nil>`, `clear_target()`. Checks: E `an=nil` (AN1); State:
  wire `seen 11073` before this step's end (AN5, "C++: none; rows: seen (D10)").
- "Scorpids": ten `pick_alive('Cleft Scorpid')` kills by `.damage` at `.gm off` (One fights them; marks `s1`..`s10`, `s10` on the last),
  `.combatstop One`.
- "Out": shot `annora` at s10+3 (AN6), Lua `an=` at s10+6 after `TargetByName('Annora', true)`. Then the world proof: `.npc aiinfo` at
  her (premise E `AnnoraAI|CreatureEventAI`). Checks: E `move 11073` in s10..s10+4 (AN2); E `an=Annora` (AN2).
- "Trainer": `walk_to(-164.0, 208.0)`, click 52882, Lua `tr=` from `GetNumTrainerServices()` at +2, close. Check: E `tr=[1-9]` (AN3, a
  guess on the read, section 7); FERR from Setup.

**uld-basilisk** (JB1, JB3): out, unbind, new instance, `.go xyz -176.0 321.7 -52.7 70`, the Venomlash Scorpid 30086 dies (FALLBACK),
`pick('Jadespine Basilisk')` (the nearest is 30084: Grimlok's 27529 is far), lab proof with world proof (premise E
`mob_jadespine_basiliskAI|CreatureEventAI`), `.gm off`, pull at 2 yd (mark `p`), hold 34 s in melee, gated kill (5545 HP). Checks: E
`start 3636 by 4863` in p..p+4 (JB1); mn 2 in p..p+33 (JB1); F `start 9906 by 4863` in p..p+33 (JB3).

**uld-revelosh** (RV1, RV2): `plain_boss` at 27532 (-225.6 161.2 -44.5); the Oracle 27534 and the Rockchewers 27533, 30113 die first
(FALLBACK). Pull (mark `p`), hold 16 s, gated kill (11944 HP). Checks: RV1, RV2 as in 1.10.

**uld-ancient-keeper** (AK1): `plain_boss` at 27553 (-38.4 221.3 -48.4); the Rocksmashers 28546, 28547, 28795 die first. Pull (mark
`p`), hold 10 s, gated kill (16912 HP). Check: AK1.

**uld-galgann** (GF1-GF5): `plain_boss` at 27491 (-10.4 414.7 -46.9); the Geologists 27492, 27494 (his group), the Archaeologist 27486
and the Darkcaster 27485 die first. Pull (mark `p`), hold 22 s, gated kill (19444 HP). Checks: GF1-GF5 as in 1.10.

**uld-grimlok** (GR1, GR2, GR4-GR7): `plain_boss` at 27528 (56.7 455.3 -41.0); his group 27529, 27530, 27531 and the Brawler 30100 die
first (FALLBACK), `.combatstop One`. Pull (mark `p`), hold 27 s, `hp_to` 29 % (mark `h29`), hold 6 s, gated kill (14973 HP). Checks:
GR1-GR7 as in 1.10 (GR3 none).

**uld-obsidian** (OS1-OS4): `plain_boss` at 29650 (-163.8 388.0 -36.4); the Relic Hunters 29651, 29649, 29591 die first. Pull (mark
`p`), `.list auras` at p+3 (OS4), `hp_to` 79 / 59 / 39 / 19 % (marks `h79`, `h59`, `h39`, `h19`), 6 s between, the shards die after each
step (`kill_nearby`), gated kill (10203 HP). Checks: OS1-OS4 as in 1.10.

**uld-lost-dwarves** (LD1-LD4): `.go xyz -350.0 120.0 -44.4 70`; the Oracles 30074, 30080 and the Cave Lurkers 30078, 30076 die first.
The clean-up keeps the three dwarves (all hostile to Orko). Lab proof at Baelog. The player is Orko (faction 122 is hostile to the
Horde: no faction change). "Baelog and Eric": walk (GM on) to -343.5 121.0 (10 yd from Baelog, 15 from Eric, 17.5 from Olaf),
`.gm off`, Baelog's pull (mark `p`); Eric joins by assistance (a 1-point GM pull only if he is not in combat 6 s later, Lua
`eric joined=assist|pulled`), mark `ej` 4 s later; hold, `hp_to` 14 % (mark `h14`), hold 5 s, gated kills of Baelog (5231 HP) and
Eric (5029 HP). Olaf (mark `po`), hold 8 s, gated kill (5867 HP). Checks: LD1-LD4 as in 1.10.

## 6. Open SELECTs (the lab, read-only)

Answered by the lab on 2026-11-01 (section 6.1). Each point ends in **Answered** (point 9 **Answered in part**).

1. `creature_template` 2748, 4863, 7076, 7077, 7172, 7228, 7309, 10120, 11073 (`ai_name`, `script_name`, `gossip_menu_id`,
   `spell_list_id`, `faction`, `health_max`) on i1, i2, i3 and w1: which worlds carry the as_rows (EventAI, 717200, list 0) and which
   the restore. **Answered, 6.1.**
2. `gameobject_template` 130511 and 133234 `data0` on each world (the rituals' 3 participants: d6_world, t1_world, w1_world have 3).
   **Answered, 6.1.**
3. `instance_data_slot` WHERE `map` = 70 on every world (L1 and D11 rest on flags 3; t1_world has no such table). **Answered, 6.1.**
4. `gameobject_spawn_state` WHERE `guid` IN (14393, 14394, 14411, 14422, 14441) on every world. **Answered, 6.1.**
5. `conditions` 43001, 70003, 70005, 70017, 70026, 70028, 70037, 70043, 230090, 349002, 349003, 532000, 532001, 10070020-10070025,
   10070032-10070040 on every world: `INSERT IGNORE` entries; another package's values would change the gates. **Answered, 6.1.**
6. `event_scripts` 2228 / 2268, `gameobject_scripts` 14393 and `gossip_scripts` 717215 on each rows world (SK4, AR5, IR3, LK4).
   **Answered, 6.1.**
7. `Instance.UnloadDelay` in i1 / w1's mangosd.conf (uld-reload; 20000 on i2 / i3 from SFK). **Answered, 6.1.**
8. `creature_template` `health_max` of 7228, 2748, 4857, 10120, 4863, 6910, 7206, 7291, 4854, 7023, 6906, 6907, 6908 on the worlds
   (the gated kills rest on them). **Answered, 6.1.**
9. `gameobject_template` 141869 (`data0` lock 86, `flags`) and `lock` 86: can a player open Archaedas's door by a click (uld-archaedas's
   Setup)? And the line `.gobject info` prints for a GO's flags (IR4, L3). **Answered in part, 6.1.**
10. `creature_template` 7078 on each world and the Cleft Scorpids' guids within 30 yd of 52882 (AN2 needs all ten dead). **Answered, 6.1.**

### 6.1 Answers (the lab, 2026-11-01)

From the port notes: read-only SELECTs on i1, i2, i3, w1, w2. The three i-worlds returned identical rows for every
point; w1 and w2 identical to them, with the exceptions named below. What each answer changes in the cards:

1. **`creature_template`**: 2748, 4863, 7076, 7077, 7309, 10120, 7228 and 11073 carry `ai_name` EventAI and their `script_name`
   (`boss_archaedas`, `mob_jadespine_basilisk`, `mob_archaedas_minions`, `boss_ironaya`, `mob_annora`) on **every** world, i1 and i2
   included; 7172 has `script_name` `npc_lore_keeper_of_norgannon`, `gossip_menu_id` 717200 and no `ai_name`; `spell_list_id` is 0 and
   the factions are 35 (2748, 7076, 7077, 7172, 7309, 10120, 11073), 49 (4863) and 415 (7228) everywhere. So the as_rows
   `creature_template` part is on all five worlds and the template tells nothing of the mode: the world is told apart only by the reply of
   `.npc aiinfo` (the C++ class where the module is loaded, `CreatureEventAI` where it is not). Every world proof in the cards accepts either
   line. Health: 2748 32835, 4863 5545, 7076 508, 7077 355, 7172 4532, 7228 23802, 7309 508, 10120 8131, 11073 3621.
2. **Altars**: `data0` 3 on 130511 and 133234 on every world: the lone click starts nothing (SK2, AR3), the ritual needs three players.
3. **`instance_data_slot`** map 70: slots 0, 1, 2 with `flags` 3 on every world (L1 holds; the names say 0 = the keystone used, 1 and 2
   = 1 under way, 2 failed, 3 dead).
4. **`gameobject_spawn_state`**: 14393 state -1 / flags_set 4 under 10070024; 14394 state 0 under 10070024; 14411 state 0 under 10070025;
   14422 ord 0 (43001: state 1, flags_set 1, flags_clear 2) and ord 1 (70026: state 0); 14441 state 0 under 70026. As the sheet reads
   (IR4, L2-L6). The template flags of the Ancient Vault are 34, the spawn's 33.
5. **`conditions`**: 43001, 70003 (type 20: 7078 within 30 yd), 70005 (type 9: quest 2278 taken), 70017, 70026, 70028, 70037, 70043,
   230090, 349002, 349003, 532000, 532001, 10070020-10070025, 10070032-10070035, 10070038, 10070040 are present and the same on every world.
6. **Scripts**: `event_scripts` 2228 (priority 0: command 39 -> 7000101 under 10070032, priority 1: command 37 slot 1 = 1 under 10070021) and
   2268 (80 the door shut, 4 the door not usable, 39 -> 7000103 under 10070034, 37 slot 2 = 1; all under 10070023); `gameobject_scripts`
   14393 (4 flags 4, 39 -> 7000110 at 0 s, 37 slot 0 = 3, ATTACK_START on Ironaya 54080 at 28 s under 43001); `gossip_scripts` 717215
   (7, quest 2278). As the sheet reads (SK4, AR5, IR3, IR7, LK4).
7. **`Instance.UnloadDelay`**: 20000 on i2 and i3, 1800000 on i1, w1 and w2. uld-reload runs on i2 and i3 only.
8. **`health_max`**: 2748 32835, 4854 14973, 4857 6333, 4863 5545, 6906 5231, 6907 5029, 6908 5867, 6910 11944, 7023 10203, 7206 16912,
   7228 23802, 7291 19444, 10120 8131. The gated kills are the next hundred above these (section 7.1).
9. **Archaedas's door**: 141869 is type 0, `flags` 32, `data0` 0. **Answered in part**: `lock` 86 has **no row** on i1, i2 and i3, and
   w1 / w2 have no `lock` table at all (error 1146), so whether a player's click opens the door is not answered by the data; uld-archaedas
   uses the door and then a marked hop (FALLBACK). 230 had no `.gobject info` output: **the flags line of that command is not known**, so
   IR4 and L3 are read as a second click (section 7.1) and the first run reads the line for the next round.
10. **Annora's scorpids**: 7078 is EventAI, no script, faction 413, 1139 HP. Ten rows (27461-27470) lie within 30 yd of Annora (52882 at
    -159.803 196.172 -49.585), at 4.8 to 21.3 yd; the next rows are 60 yd off. AN2 needs exactly those ten dead (uld-annora kills them one
    by one).

## 7. Notes for the first runs (guesses, said)

- IR3: a11's runs i3-20261025-024107 (no staff, no use: IR1 holds) and i3-20261025-025802 (9577 starts, `go~ 124371 state 1 -> 0` 5 s
  later; at 29 s Ironaya still stone, the old ks+27 window was too early) set the ks+30..ks+38 windows.
- IR4 / L3: `.gobject info`'s flags line is not known here (open SELECT 9); the builder reads one C++ run and writes the clause on the
  line it prints. If no flags line exists, IR4 and L3 become a second click: F `go~ 124371` after it.
- IR11 (D4): an uninitialised `uint32` in a freshly built AI is often 0 (a cast at once) but may hold anything; a red C++ run is the
  C++ defect, not the card's. The rows' first cast falls in ks+35..ks+45.
- AR6: who casts 10347 is not proven: the C++ makes Archaedas cast it on himself, the rows' 7000103 casts it at him from the source.
  The `X by Y` form without a caster entry (`10347 by`) holds both.
- AR14: Reconstruct needs a living woken Custodian at 48 %; the wall wakes about one minion every 10 s, so by h48 (a+80 or so) several
  stand. AR15: whether a warder casts Trample inside 14 s is a guess (1012001's timers on the rows world; the C++ minion AI's own).
- AR18: the port is 2D 60 yd from his spawn; both the C++ room check (38 yd) and the rows' 274808 fire. If the C++ evade picks a
  minion's victim inside the room first, the FAIL comes later: the 12 s window is a guess.
- AN1 (D10): whether the benilla client's `TargetByName` selects a NOT_SELECTABLE unit is not known; if the rows run answers
  `an=Annora`, the clause is wrong for a rows world (the D10 difference shown), not the rows.
- AN3: Annora trains (npc_flags 16, trainer_type 2); `GetNumTrainerServices()` after `TRAINER_SHOW` is the guess; the fallback read is
  `ClassTrainerFrame:IsVisible()`.
- `.aoedamage` is not used: its check (`AnyAoETargetUnitInObjectRangeCheck`) skips the faction 35 units (the stone keepers, Annora, the
  minions), so a sweep would pass over exactly the units the cards read.
- The uld-* cards make 14 new instances: at most 5 an hour per account, so the lab spaces them.
- A `creature_ai_*` change on a lab world needs a world restart before the next run (trt `type5-skip-missing` README, 4966d01e).

### 7.1 The builder's choices and guesses (UL1 box 2)

What `uld_cards.py` chose where the spec was open. Each is a first-run note: a red clause on one of these is first a question to the card.

- **Steps merged.** A window counted from a mark of another step is cut at that step's end (the judge), so the steps whose clauses share a
  mark are one step: uld-ironaya "Keystone" and "Wake" are "Keystone and wake"; uld-archaedas "Start", "Wall" and "66" are "Awaken and
  wall"; uld-annora "Scorpids" and "Out" are "Scorpids". The sheet's floating mark `a` (after a bare wait) is the cast's mark `c` plus 5
  (`c+N` windows); Annora's marks `s1`..`s10` are `k1`..`k10` (`s<N>` belongs to the step marks).
- **Trash** is not listed by guid: a 28 yd sweep (`kill_around`, `TargetNearestEnemy` plus `.damage 50000 1 585`, then `.combatstop One`)
  kills what is hostile around the landing, the boss and the units the card reads excepted. A sleeping Stone Keeper is faction 35, so
  the awake one is picked with `UnitCanAttack` (`pick_foe`). Units beyond 28 yd that join are a first-run finding.
- **GM kills** are `.damage N 1 585` with N the next hundred over the lab’s `health_max` (6.1 point 8): Ironaya 24000, a Stone Keeper
  6400, the basilisk 5700, Revelosh 12100, the Ancient Stone Keeper 17000, Galgann 19600, Grimlok 15100, the Obsidian Sentinel 10300,
  Baelog 5300, Eric 5100, Olaf 5950, a Cleft Scorpid 1200; Archaedas dies to 33000. His steps: 9200 to about 72 %, then 490 / 660 per 2 s.
- **Any-boss windows** (Revelosh, Ancient Stone Keeper, Galgann, Grimlok, the basilisk) are counted from the boss's first `attack start by
  <entry> on player` (anchor), not from the pull mark `p`: the card lands on the boss with `.go creature` and `.gm off` aggroes him a
  few seconds before the pull mark. The offsets are the sheet's. The Obsidian Sentinel's steps are read from the mark before the HP loop
  to the mark before the next one; Baelog's flee from before the HP loop.
- **IR4 / L3**: no flags line of `.gobject info` is known (6.1 point 9), so both are read as a second click on the used Keystone with a
  forbid on `go~ 124371`. The Wake step also says `.gobject info` once, for the first run to read.
- **IR11**: the Arcing Smash window starts at the Fight step's start; a red C++ run is D4.
- **AR5**: `.gobject info` near the door must say `GO State: 1`; the form `GO State: N` is a guess (the sheet's). The door is tried by a
  `use` (the lock row is missing, 6.1 point 9) and then, unconditionally, by a marked hop inside (FALLBACK).
- **AR6** (`10347 by`, no caster), **AR14** (a Custodian must still live at 48 %), **AR15** (a warder's Trample inside 36 s), **AR18** (the
  12 s of the fail) are the sheet's guesses; the 33 % step's windows run 36 s from the mark before it.
- **Altars**: `.cast self 11568` and `.cast self 10340` are One's stand-in for the 3-player ritual (FALLBACK, quoted).
- **uld-reload**: the client has no map id, so the map is read as `IsInInstance()` and `GetRealZoneText()` equal to "Uldaman" (inside)
  or outside. The marker is a Rabbit (`.npc summon 721`). The control step reads both after the load. Every card makes one new instance
  (uld-reload one more for its load): the lab spaces them (5 an hour).
- **uld-lorekeeper**: the options are read as `{ GetGossipOptions() }` pairs (`n`, first text) and `GetGossipText()` (its first 40
  characters); the quest by `GetQuestLogTitle` (`done=nil` incomplete, `done=1` complete). The chain is fifteen reads after the first
  frame, then the sixteenth select closes it. The hop is past the vault door (FALLBACK, quoted).
- **uld-annora**: AN5 (the client sent her before the kills: C++ no, rows yes) is not a clause, only a `wire.log` line (`seen 11073`) for a
  person. AN1 can be red on a rows world: whether the client picks a not-selectable model by name is not known (D10). AN3 is read as
  `tr=open` when `GetNumTrainerServices()` is above 0 or the trainer frame shows; a gossip frame that opens first is answered with option 1.
- **uld-obsidian**: the shards are left alone (One is god); each of the four steps is a 1500 hit and then 150 per 2 s until under 79 /
  59 / 39 / 19 %. **uld-lost-dwarves**: the dwarves are hostile to Orko by faction; Eric joins Baelog by assistance and his charge is read
  from a point about 15 yd off (`walk_to -343.5 121.0`, geometry not checked).
- **Lab proof**: no knob boss in Uldaman, `lab = false`; the proof is a `.npc aiinfo` at the card's own unit.

## 8. Coverage check (Opus, 2026-11-01)

Board task UL1 box 1. An independent inventory of map 70 from the local d6_world, t1_world and w1_world: every `creature` entry with a
script name, an EventAI, a spell list, a path, a group or an aura; every `gameobject` entry with a type, script, lock or spawn state;
`areatrigger_template`, `areatrigger_teleport`, `areatrigger_involvedrelation`, `scripted_areatrigger`, `instance_hook_script`,
`map_template`, `game_event_creature`, `pool_*`, `instance_data_slot`; against the module C++ and the d6 as_rows at e8bab9a62.

### 8.1 Every row to its card

| Rows | Card |
|---|---|
| IR1-IR8, IR10-IR12, IR14 | uld-ironaya |
| IR9, IR13 | none (U) |
| SK1, SK2, SK4-SK11, SK14 | uld-keepers |
| SK3, SK12, SK13 | none (U) |
| AR1-AR3, AR5-AR16, AR25 | uld-archaedas |
| AR18-AR20 | uld-archaedas-reset |
| AR4, AR17, AR21, AR23, AR24 | none (U) |
| AR22 | none (D12, a maintainer call) |
| JB1, JB3 | uld-basilisk |
| JB2 | none (U) |
| AN1-AN3, AN5, AN6 | uld-annora |
| AN4 | none (U) |
| LK1-LK5 | uld-lorekeeper |
| RV1, RV2 / AK1 / GF1-GF5 / GR1, GR2, GR4-GR7 / OS1-OS4 / LD1-LD4 | uld-revelosh / uld-ancient-keeper / uld-galgann / uld-grimlok / uld-obsidian / uld-lost-dwarves |
| GR3 | none (U) |
| L1-L7, X2 | uld-reload |
| L8 | none (D11, no failing read) |
| L9 | none (U) |
| T1-T9, X1, X3, X4 | none (trash, objects and areatriggers: the same rows on both worlds; section 1.12) |

### 8.2 Verdict per card

| Card | Verdict |
|---|---|
| a11 | remove: a two-mode card (module unload and load inside it); its Annora, Lore Keeper and Ironaya reads move to uld-annora, uld-lorekeeper, uld-ironaya |
| a11-d6 | remove: the rows-world twin of a11 |
| ar21 | remove: the C++-world twin of the Lore Keeper chain; its reads move to uld-lorekeeper |
| uld-ironaya, uld-annora, uld-lorekeeper | new (rewrites of a11 / a11-d6 / ar21 under the one-card rule, plus the fight, the Seal, the world proof) |
| uld-keepers, uld-archaedas, uld-archaedas-reset, uld-reload, uld-basilisk, uld-revelosh, uld-ancient-keeper, uld-galgann, uld-grimlok, uld-obsidian, uld-lost-dwarves | new (no old card covered them) |

### 8.3 Facts the check corrected

- B283's spec says the minions' base EventAI rows (Stoned on spawn and home, 10666 at death) run under the C++ too: they do not.
  `selectAI` asks the script by name first (`FactorySelector`), so on a C++ world no EventAI row of a scripted creature runs; the stone
  look there is the template aura 10255 (`creature_template.auras` of 4857, 7076, 7077, 7309, 10120). D12.
- The as_rows header (`rows:10`) says "Map 70 keeps instance_uldaman and Archaedas (the core)": stale since A15 / B283 (the whole C++ is
  in mod-uldaman; on a rows world map 70 runs `GenericInstanceData` and Archaedas his rows).
- The as_rows header (`rows:13`) says the Lore Keeper's rows greeting "lists his quests too": he has no quest relation on any local
  world, so neither greeting lists one (LK5).
- 274807's comment (`rows:151`) reads `"Awaken, my children!..."`; its text 6215 is "Reckless mortal!" (the kill yell). A comment only.
- a11's and ar21's headers name one world ("World: i2 only"); a11 measured Annora's rows model (DisplayID 11686 / 10609), not her C++
  visibility.
- C++ Ironaya's `Arcing_Timer` is never initialised (neither the constructor nor `Reset` sets it): the rows' 3-13 s is a choice, D4.
- The C++ `DATA_KEEPERS_ALTAR` / `DATA_ARCHAEDAS_ALTAR` (10 / 12) paths have no caller (SK13).
- Both altars are 3-player rituals (`data0` 3): a lone click never starts the keepers or Archaedas on either world; a11 never started
  them, and no old card covered them.

### 8.4 Rows defects

- **D12** (this sheet): on a rows world the minions' base EventAI runs beside the as_rows (10666 at death, Stoned on reaching home); on
  a C++ world it never does. No card turns red on it. Open work for the maintainer: either the as_rows drops (or gates under 43001's
  reverse) the base rows 707601-707604, 707701-707703, 730901-730903, 1012001-1012002 to match the C++, or the maintainer rules the base
  data right and the C++ reference does not stand here.
- **D4** is the C++'s, not the rows': if IR11 is red on a C++ world, the module's `Arcing_Timer` needs an initial value (a module fix,
  not a card change).
- D1-D3, D5-D11 are known differences with no failing read (the windows and the `hp_to` steps hold both; D7, D9 are U; D10's AN5 is a
  State line; D11 changes no gate).

### 8.5 Rules carried in from the BFD, RFK, WC, SFK and RFD reviews

| Lesson (source) | In this spec |
|---|---|
| a card tests only its own mechanic (BFD 9.1, RFK review) | every card's checks cite its own rows; the keystone, the keepers and Archaedas's stone kill in uld-reload are premises |
| a world premise accepting either line (RFK 9.1) | uld-ironaya, uld-archaedas(-reset), uld-basilisk, uld-annora, uld-reload: `<C++ class>\|CreatureEventAI` |
| the lone level 60 warrior One (SFK 9) | the rituals by One's cast (FALLBACK); SK3, AR4 U |
| NPC auras by `.list auras`, the form `id: S eff: 0 type: ` (RFK 9.1) | IR2, IR5, SK1, SK10, AR1, AR2, AR19, OS4, L7 |
| walk into reach before a click (RFK round 2) | the Keystone, the altars, his door, the Lore Keeper, Annora |
| `.go xyz` for wanderers (WC) | uld-basilisk |
| `.combatstop One` after sweeps (RFK round 2) | every pack kill; no `.aoedamage` (section 7) |
| spell-form GM hits `.damage N 1 585`, small steps | every gated kill and `hp_to` |
| windows bounded by marks inside their step; chat-only lines take anchor_log chat (SFK 9) | `ks`, `c1`, `g`, `a`, `o`, `re`, `s10` |
| triggered spells read as `X by Y`, not `start` (WC) | 10347, 10259, 9874, 10072 |
| `pick_alive` past corpses; `until` on `UnitName('target')` before a Lua kill (a44, WC 9.1) | the keepers, the scorpids |
| the lint's lab proof opens every Setup (SFK 8.5) | every card |
| at most 5 new instances an hour (BFD round 2) | section 7: 14 instances, spaced by the lab |
| a load inside a card through the unload delay, a marker and a control step (bfd-reload, sfk-reload, rfd-reload) | uld-reload |
| the old cards' reads kept where they measure the C++ (RFD 2) | lk1-lk16, the greeting, the 2278 check, the Keystone `go~` line |

## 9. Review

### 9.1 Opus review (UL1 box 2, 2026-11-01)

The builder's `uld_cards.py` (8261d692d) read against 5.1, 6.1, 7.1, 8.5, the gaps checklist, mod-uldaman and the core. Fixed in
the generator, regenerated; lint 0 errors, `play --dry` ok on all 14.

**Findings fixed**

1. **The altar FALLBACK started nothing on a C++ world** (uld-keepers, uld-archaedas, uld-archaedas-reset, uld-reload). `.cast self
   11568` / `10340` (effect 61 SEND_EVENT 2228 / 2268, 5 s) casts with no GO target: the ritual sets the altar as the target
   (`GameObject.cpp:2151-2161`), `.cast self` cannot (`Commands.cpp:5194-5223`), and `EffectSendEvent` passes the event script no
   target (`SpellEffects.cpp:1579-1582`). `event_awaken_stone_keeper` and `event_awaken_archaedas` then return true at `if (!target)`
   (`uld:64`, `arch:54`) before their `SetData`, which blocks the db event too. A rows world runs 2228 / 2268 from the cast: their
   steps use the source (One) and no target. Fix: `altar_start` casts, then 7 s after the cast's start says `.debug instancedata
   <slot> 1`, the script's own body (`SetData(slot, IN_PROGRESS)`). The C++ starts there. On a rows world the event wrote the same
   value 2 s before, so the write is a no-op (`InstanceData.cpp:112`). A rows world cannot be faked by the write: no rows unit wakes
   from a slot write.
2. **The caster was the last GM pick.** `ClearTarget()` is client-only and the server keeps its selection; `.cast self` casts from
   that selection. Every cast came after a GM pick: the Stone Keeper (`aura_info` in the keepers' Setup, `gm_pick` in Fail), Archaedas
   (`aura_info` in his Setup, `gm_pick` in the reset's Home), the last trash unit of the sweep (uld-reload). So the boss cast its own
   altar spell. Fix: `TargetUnit('player')` before every cast, and a premise `start <spell> by player` within 3 s of `c`.
3. **The windows were retimed** to a C++ start at c+7 and a rows start at c+5. SK4 attack: c..c+11. SK5 forbid: c1b..c1b+12 (the
   second write included). SK11: c2..c2+11. SK6: c2..c2+26. AR6: c..c+12. AR7: c..c+16. AR8 and the reset premise / AR20: c+8..c+18.
   AR9 / AR10: c+13..c+41. AR13: c+64..c+78; his timers run only from his attack (`arch` UpdateAI returns until then), which is about
   c+12.5 on a C++ world. The Restart hold is 18 s, the reset's holds 8 s.
4. **SK14 casts only.** A write after DONE would turn a rows world's slot 1 from 3 back to 1. On a C++ world SK14 therefore holds by
   construction: the cast reaches no script. The quote says so. The C++ path (IN_PROGRESS back to DONE in one call, `inst:299-337`)
   is not played.
5. **AN5 was no clause** though 8.1 gives it to uld-annora. It is read now at `.gm off`. A GM is sent every unit (`Unit.cpp:7047`;
   premise `gm=Annora`), a player is not sent a VISIBILITY_OFF unit (`Unit.cpp:7057`), and `SetGameMaster` updates the visibility, so
   the client loses her: E `gone 11073` within 5 s of `g0`. AN1 and AN5 are marked "expected red on rows until uld-rows is applied"
   (D10, fixed by uld-rows D6). This changes the INDEX title.
6. **uld-lost-dwarves: Eric and Olaf had no pull.** A faction change starts no fight, and a level-60 One stands outside a level-40s
   dwarf's aggro radius (`Creature::GetAttackDistance`, about 1 yd less per level above). Each now gets `.damage 1 1 585` 0.5 s after
   `.modify faction 14`, as Baelog's `pull` does.

**Per card**

| Card | Verdict |
|---|---|
| uld-keepers, uld-archaedas, uld-archaedas-reset | fixed: 1-4 |
| uld-reload | fixed: 1, 2 (the keepers' start); L3 as IR4 below |
| uld-annora | fixed: 5 |
| uld-lost-dwarves | fixed: 6 |
| uld-ironaya | no change; IR4 kept, weak (below) |
| uld-lorekeeper, uld-basilisk, uld-revelosh, uld-ancient-keeper, uld-galgann, uld-grimlok, uld-obsidian | no finding |

**The builder's 7.1 guesses, judged**

| Guess | Verdict |
|---|---|
| steps merged where windows share a mark | right: the judge clips a window at its step's end |
| the 28 yd sweep | right: `CheckInteractDistance(4)` is 28 yd; `TargetNearestEnemy` skips the faction 35 units the cards read; `.combatstop One` follows |
| any-boss windows on the first `attack start` | right: `.gm off` aggroes the boss before the pull mark |
| `GetRealZoneText()` for uld-reload | right; it is a premise, never a red |
| the Lua gossip, quest-log and trainer reads | kept: 1.12 forms; the first run reads them |
| the door try plus a marked hop | right: FALLBACK quoted, the door is not the mechanic; AR5 reads it shut after the start |
| IR4 / L3: a second click, F `go~ 124371` | kept, weak. The server never checks `GO_FLAG_INTERACT_COND` (`Spell.cpp:5945`): it is a client gate. A Keystone left at state 0 shows no `go~` either way, so the forbid is red only if the GO resets and is used again. First run: read the `.gobject info` at `gi` and whether `start 9577 by player` follows `c2`. If a flags line prints, IR4 / L3 move onto it |
| `.modify faction 14` for the lost dwarves | dropped: the card plays Orko, to whom faction 122 is hostile; Eric and Olaf get a pull (6) |
| AR6 `10347 by` | right: the C++ caster is Archaedas at c+7, the rows' is 7000103 at c+5 |
| AR14 | holds: Reconstruct needs a woken Custodian and Archaedas below 50 %, every 10 s, first after 4-10 s; 34 s from `b48` |
| AR15 | holds: a warder's Trample comes 4-10 s after it has a victim, then every 10 s; 36 s from `b31` |
| AR18 | holds on both worlds: the C++ FAILs at the next 0.5 s room check (nobody hostile inside); the line rows' 3D check also fires (z -26.5 against -52.1) |
| AN5 not a clause | overturned (5) |
| the altar casts as FALLBACK | not enough on a C++ world (1, 2) |

**First-run notes for the lab**

- Both module modes. On a rows world before uld-rows only AN1 and AN5 are expected red (D10). SK4 / SK8 / AR9 read any order (D1,
  D2). IR5-IR7 hold both D8 timings. AR18 holds both D4 forms.
- At each altar start: `start 11568|10340 by player` (premise); on a C++ world the wake follows `Instance data N set to 1` at `cw`, on
  a rows world it comes about 2 s before it. A rows world whose event did not run shows the slot at 1 (the write) but no wake: the
  wake clauses (SK4, SK11, AR6-AR8, AR20) are the rows' proof, not the slot reads.
- SK5: the awake keeper hits One during the second cast; a pushed-back or broken cast leaves the forbid true on both worlds.
- The instance budget: 14 new instances (uld-reload's re-entry is the same instance), at most 5 an hour per account: three hours on
  one account, or the cards spread over the lab's accounts.
- The review's `mysql` SELECT was refused by the tool's classifier and not retried; the facts here come from the base dumps, the
  uld-rows SQL and the C++.

### 9.2 Round 1 (fork 2e47e3fe6, C++ i1/i2)

the lab ran the 14 cards on the C++ worlds: batches i1-20261101-181603 (ironaya, archaedas, archaedas-reset, keepers, basilisk, annora,
lorekeeper) and i2-20261101-181603 (reload, obsidian, lost-dwarves, grimlok, galgann, revelosh, ancient-keeper). Run ids below
are the card runs' times. Green: uld-keepers, uld-basilisk, uld-lost-dwarves, uld-galgann, uld-revelosh, uld-ancient-keeper.
Every red is a card cause. There is no C++ or core defect. D4 (IR11) was not reached: uld-ironaya aborted before its fight.

| Card, clause | Run | Cause | Class | Fix in `uld_cards.py` |
|---|---|---|---|---|
| uld-ironaya, No staff aborted ("gameobject 14393 not streamed") | 181733 (i1) | `KEYSTONE_AT` (-232 242 -50.9, the Keystone's own z) is under the WMO floor (about -48 there). One fell through and the anti-undermap check (`MovementHandler.cpp:1140-1170`, `[UNDERMAP/Teleport]`) sent him to the Badlands graveyard 9-10 s after each hop (18:18:40, 18:19:43). The Keystone was streamed (`go+ 124371` at the entry) | card | `KEYSTONE_AT` hops onto lurker 29653's spawn (-242.07 241.26 -47.5, 7.6 yd off), then `walk_to` `KEYSTONE_NEAR` (2.3 yd) before the clicks |
| uld-ironaya IR4 (not reached) | 181733 (i1) | `.gobject info` with no guid reads the selection and answers "Game Object (GUID: 50) not found" | card | `.gobject info 14393`; IR4 expects "Interact Condition" (flag 4, `SharedDefines.h:311`; template flags 32) beside the second-click forbid |
| uld-reload, Keystone aborted | 181720 (i2) | The same `KEYSTONE_AT` undermap | card | The same hop and walk |
| uld-reload L2, L4-L6 (not reached) | 181720 (i2) | The doors are sent once, at the entry (`go+ <guid> state <s>`, all five at 18:18:11.243); a later hop does not send them again, so the windows after the hops h1-h3 would see nothing. The Seal-front hop (-234.6 290 -47.6) had no proven floor | card | L2, L4-L6 anchored on the walk back in (`re0`, 60 s); the h2 / h3 hops dropped; the Ironaya read hops by `.go creature 54080`; L3 reads `.gobject info 14393` "Interact Condition" beside the click forbid |
| uld-annora, every clause after Setup (gm=nil, no CreatureEventAI, no `gone 11073`, scorpids never die), aborted | 182049 (i1) | The setup hop (-150 196 -49.6) fell under the floor; the undermap check ported One out 10 s later (18:21:54), and the card ran in the Badlands | card | `.go creature 52882` (her spawn, on the floor; the old a11's hop) |
| uld-archaedas, uld-archaedas-reset Setup: the door premise | 181719, 181728 (i1) | `.gobject info` with no guid: "not found" | card | `.gobject info 14441`; the Awaken step's door read too, from the altar (the hop to the door and back dropped, its 7.5 s kept as a wait) |
| uld-archaedas, uld-archaedas-reset Setup: AR1, AR2, the world proof | 181719, 181728 (i1) | The stone reads ran GM off: Archaedas and his minions carry UNIT_FLAG_NOT_SELECTABLE, which a GM is sent without; benilla's `is_selectable` refused the pick (`target=nil`), so `.npc aiinfo` read the last selection (4860, AggressorAI) and `.list auras` / `.npc info` an Earthen Rocksmasher (7396, faction 415) | card | `.gm on` after the walk to the altar, the reads, then `.gm off` (GM_OFF) before the Lone click |
| uld-archaedas-reset AR18 (slot 2 = 2) | 181728 (i1) | FAIL is real (his door opened 0.2 s after the port) but brief: he fought at his spawn, so `JustReachedHome` set NOT_STARTED (`arch:122-126`) about 1.3 s later; the reads at o+8 and o+12 saw 0 | card (the sheet assumed 2 holds until home) | `.debug instancedata 2` every 0.3 s from the port (16 reads); "Instance data 2 = 2" within 7 s of `o` |
| uld-archaedas-reset AR19 (Stoned) | 181728 (i1) | `gm_pick("Archaedas")` under GM off: the stone unit is not selectable | card | `.gm on` at the Home step's start (the Again step starts with GM_OFF) |
| uld-lorekeeper LK5 (g1 / g2 nq) | 182152 (i1) | `GetNumGossipAvailableQuests` does not exist in benilla: a Lua error | card | `GetGossipAvailableQuests()` + `GetGossipActiveQuests()` counted as (title, level) pairs |
| uld-lorekeeper LK3 (lk2-lk16) | 182152 (i1) | The clauses expected `lkN o1=`; the read prints `lkN n=1 o1=` (every text was right) | card | The clause text `lkN n=1 o1=<text>` |
| uld-grimlok GR5, GR6 | 181734 (i2) | Both fire, late: the 3 s Lightning Bolts (recast every 2 s) queue the list; Tremor Totem at p+7.5, Chain Bolt at p+10 | card | GR6 window p+4..p+13, GR5 p+7..p+17 |
| uld-obsidian OS2 (x4) | 181725 (i2) | Splintered Obsidian 10072 has no cast line on the wire; each step shows as the aura (`aura+ 7023 10072 x1`, then `aura~ ... x2..x4`) | card | `aura+ 7023 10072` or `aura~ 7023 10072` in each step's window |

**Rerun:** uld-ironaya, uld-archaedas, uld-archaedas-reset, uld-annora and uld-lorekeeper on i1; uld-reload, uld-grimlok and
uld-obsidian on i2 (eight new instances: two hours at five an hour on one account). The undermap kick shows only in the world's
console (`[UNDERMAP/Teleport]`) and as a worldport to map 0 in trt.log; a hop is safe on a creature's spawn z, not on an object's.

### 9.3 Round 1 (fork 934bc6bde / de9b8f437, all five worlds)

Batches i1-20261101-185724, i2-20261101-185724, i3-20261101-185722, w1/w2-20261101-185659, the reruns w1/w2-20261101-192859
(revelosh) and w1/w2-20261101-193946 (ironaya, grimlok). No rows defect, no C++ or core defect; every red is a card cause.

| Card, clause | Runs | Cause | Fix in `uld_cards.py` |
|---|---|---|---|
| uld-ironaya IR4 (and IR5-IR8, IR10-IR12 unreached), uld-reload L3 (L7 unreached): abort "no service on gameobject 14393" | all five / i2, i3 | The used Keystone carries IN_USE \| INTERACT_COND (`.gobject info`: "In Use, Interact Condition"; after a load "Interact Condition, No Despawn"; `GOHello` sets flags 4, `uld:50`). The 1.12 client's highlight gate refuses an object with IN_USE, or INTERACT_COND without the per-player activate bit (benilla `cursor_mode.rs:298-302`, `0x5f2f80`): a player gets the plain pointer and sends nothing, trt.log `click on 0xf11001e5d3003839 -> NoAction`, and trt stops a click with no service (`timeline.rs:4632-4636`). Intended behaviour, not a defect; a GM `use` would bypass the client and the server never checks the flag (`SpellHandler.cpp:311`, only NO_INTERACT), so it would test nothing a player can do | The second click and its forbid are dropped (uld-reload also drops the GM-off walk around it); IR4 / L3 rest on the flags line, already green on every world |
| uld-annora AN2 `move 11073` | all five | `SetVisibility(VISIBILITY_ON)` is deferred to the next visibility update (`Unit.cpp:7162-7173`); `MovePoint` (C++) and MOVE_TO (rows 1107302, same tick) start the spline at once, so One gets her create block with the spline inside (`Object.cpp:448`) and never an SMSG_MONSTER_MOVE: `seen 11073` 0.04-0.3 s after the last kill, no `move` line. She does walk: the Trainer step's click from (-164, 208), 12.5 yd from her spawn, got `Acted("Trainer")` | E `seen 11073` in k10..k10+6; `.gps` on her at about k10+13: x -164 (any -163 / -165), y 210 (any 209 / 211) |
| uld-annora AN2 `an=Annora` | all five | The read ran at k10+3.5-4.1 (`an=Annora` in lua.log on every world), the window was k10+6..k10+12 | Mark `h2` on the read, the clause after `h2` within 4 |
| uld-revelosh RV1 | i1, i2, w2 (red), i3, w1 (green) | Not the mode: Revelosh is base list 69100 on every world. Chain Lightning is due 8-13 s, but the always-ready 3 s Lightning Bolts hold it to a bolt's end every 3.8-3.9 s: 11.4, 11.7 (green) or 15.0, 15.2, 15.6 (red at the 14 s end); i2-20261101-181603 11.3 | Window p+7..p+18 (latest 13 + 3.9 = 16.9); the hold 16 -> 19 s so the kill comes after the window |
| uld-grimlok GR4 | i2 | List 48540: Shrink initial 18-25 s, repeat 25-35; a 3 s Lightning Bolt in flight holds it: i2 27.6 s (red at the 26 s end), i1 21.4, w2 19.6, w1 23.4, i3 23.8 | Window p+17..p+30 (latest 25 + 3 + 0.9) |

**Rerun:** uld-ironaya on all five; uld-reload on i2, i3; uld-annora on all five; uld-revelosh on all five; uld-grimlok on all five.

### 9.4 Round 2 (fork c8a862ec9, all five worlds)

Batches i1 / i2-20261101-200209, i3-20261101-200208, w1 / w2-20261101-200146 and the reruns w1 / w2-20261101-202457,
w2-20261101-202918 (annora). Green: uld-revelosh 5/5, uld-grimlok 5/5 (w2's GR7 red at 200146 a roll, green at 202457, not
changed), uld-reload i2 i3, uld-annora i3 w1 w2. No rows defect. One module defect, already filed: UL2 (D4).

| Card, clause | Runs | Cause | Fix in `uld_cards.py` |
|---|---|---|---|
| uld-ironaya IR11 (0 Arcing Smash) | i2, i3, w1, w2 | Off by one: the window was `after = "s2"`, the Keystone step's start, 34-37 s before the pull, so its 30 s ended before the fight. The casts were there: i3 rows pull+3, +16, +29; w1 the same; i2 / w2 at the pull and every 13 s | `after = "s3"` (the Fight step, 6-9 s after the pull), 30 s, min 2: a 13 s repeat puts two casts in any 30 s. Not anchored on her attack line: it lies in the Keystone step, and a window is cut at the end of the step that owns its `after` mark (`judge.rs` `owner_span`) |
| uld-ironaya IR11 | i1 | **UL2, the module's**: `Arcing_Timer` is never set (`boss_ironaya.cpp:47`; `Reset` 52-56 sets only the two flags), so the first cast falls on whatever the field held: none in i1's 75 s fight, at the pull on i2 / w2 | none: the clause stays and its quote says red on a C++ world while UL2 is open (the wc-vangros D15 form) |
| uld-ironaya IR10, IR12 (2 casts, expected exactly 1) | all five | `EC` counted `start N` and `any = spell N`: each cast writes its start and then its result (`spell 10101 ... hit on player`, `spell 11876 ... no targets` / `Resist`), so one cast read as two. Every round-2 run had one `start 10101` and one `start 11876` | `EC` with a `max` counts the start alone (no other card uses `EC` with `max`) |
| uld-annora Scorpids aborted at the 9th (i1) / 8th (i2) kill: no `hp- 7078 0/` in 8 s | i1, i2 | `TargetByName` takes the nearest unit of the name, a corpse too (benilla `by_name.rs:10`, filter mode 0, no liveness test): the corpse of a scorpid that had come to fight One lay at 0.8-1 yd. The pick's TAB fallback takes only on-screen units while any is on screen (`scan.rs:112-114`); the two left alive wandered 18-22 yd behind the camera, so the ticks cycled the corpse, Stonevault Oracle 4852 and Rockchewer 4851 (35 yd), and the `.damage` hit the Oracle (i1 20:16:01) | Each kill starts with `.go creature 2746N` (FALLBACK) onto that scorpid's live spot (`.go creature` reads the unit's position, `Commands.cpp:9278-9279`; guids 27461-27470, the lab’s 6.1 point 10): on it, it is the nearest of the name (0 yd) |

Rejudged offline (aada0077, `rejudge_a_new_card_over_a_recorded_run`) over every recorded run of both cards. uld-ironaya Fight:
i1-200209 Failed -> Failed (IR11 only: UL2; IR10, IR12 Failed -> Passed), i2-200209, i3-200208, w1 / w2-202457 Failed -> Passed;
the round-1 runs (181603, 185724, w1 / w2-193946) never reached the Fight: unchanged. uld-annora: no clause changed (the fix is in
the actions; its proof is the rerun).

**Rerun:** uld-ironaya on all five (green expected on i2, i3, w1, w2; i1 / i2 / w2 IR11 may be red while UL2 is open); uld-annora
on all five (i1, i2 the reds; i3, w1, w2 because the hops change the step on every world).

## Mechanic count

112 rows: M 92 (81 read by a card; AR22, L8, T1, T3-T7, T9, X1 and X3 are M rows with no card: a maintainer call, a difference with no
failing read, trash, objects and areatriggers), E 3 (IR14, AR25, AN6), U 17 (IR9, IR13, SK3, SK12, SK13, AR4, AR17, AR21, AR23, AR24,
JB2, AN4, GR3, L9, T2, T8, X4). 14 cards (uld-ironaya, uld-keepers, uld-archaedas, uld-archaedas-reset, uld-reload, uld-lorekeeper,
uld-annora, uld-basilisk, uld-revelosh, uld-ancient-keeper, uld-galgann, uld-grimlok, uld-obsidian, uld-lost-dwarves); the 3 old cards
(a11, a11-d6, ar21) removed, none kept. D1-D12: D12 an open rows question for the maintainer; D4 a possible C++ defect; D1-D3, D5-D11 known
differences with no failing read (D7, D9 U).
