# Wailing Caverns (map 43): the audit sheet

Opus 5.5, 2026-11-01 (board WC1 box 1). Same structure as `test-cases/Blackfathom-Deeps/SHEET.md` and
`test-cases/Razorfen-Kraul/SHEET.md`. The sheet behind `wc_cards.py` (not written yet: section 5.1 is its spec). Row ids (I1, EC2, N7,
CO5 ...) are cited in the quotes of the generated cards; D-numbers are the parity differences of section 1.12. It covers the whole
dungeon: every boss, event, scripted NPC (C++, EventAI or rows), escort, gossip NPC, object and areatrigger on map 43, not only what the
old cards touched.

Read-only research: no run and no DB read (the lab and local DB could not be reached from here: a credential lookup was refused, so every
fact only a world can answer is an open SELECT in section 6). Sources, all read in this worktree (core `tc/wc-cards`, base 9292b4333):

- **C++** = `modules/mod-wailing-caverns/src/`: `inst` = `instance_wailing_caverns.cpp` (268 lines), `ecto` = `wailing_caverns.cpp`
  (133, the Evolving Ectoplasm), `disc` = `wailing_caverns_disciple.cpp` (625, the Disciple of Naralex's escort, an `npc_escortAI`),
  `h` = `def_wailing_caverns.h` (37), the loader `mod_wailing_caverns_loader.cpp` (26; one start-up line, "[mod-wailing-caverns] Wailing
  Caverns's scripts registered from the module", or "disabled ... no script registered"). Everything sits in `namespace mod_wailing_caverns`.
- **rows** = d6 `fork/trt/d6-dynamic-windows` head 0bb1ff29b, read with `git -C <wow>\source\tw-dm-284 show`:
  `sql/d6/wailing_caverns_as_rows.sql` (195 lines, cited `rows:<line>`; the instance, the Ectoplasm, the four lords' death steps, the
  Anacondra druid, the Mutanus despawn, the Darkmoon chest) and `sql/d6/wailing_caverns_disciple_as_rows.sql` (425 lines, cited
  `drows:<line>`; the escort). Restore files: `wailing_caverns_restore.sql` (3640 back to `npc_evolving_ectoplasm`),
  `wailing_caverns_disciple_restore.sql` (3678 back to `npc_disciple_of_naralex`, `flags_extra` 1048577). trt generator
  `scripts/tier2/wailing_caverns_disciple.py`, spec `docs/b247-b253-escorts-rows-spec.md` section 4,
  `docs/am2-last-eight-module-move-spec.md`, `docs/am2-last-eight-module-off-findings.md`.
- **Same on both sides** (no module line, no as_rows line): core `sql/base/tw_world_*.sql` (`creature`, `creature_template`,
  `creature_ai_events` / `_scripts`, `creature_spells`, `gameobject`, `pool_*`, `areatrigger_*`, `broadcast_text`) plus
  `sql/database_updates/world` (the `creature_template` refresh in `20260510092659_world.sql` sets the HP used below). The lab worlds may
  be ahead of the dump (section 6).
- **Old cards** = `Wailing-Caverns/_dungeon/a36`, `Naralex/{a36k4,a44,a44c,ar23}` (read; section 2).

World convention: ONE card per mechanic, the same file run twice by the lab, on a
C++ world (mod-wailing-caverns loaded; i1, i2) and on a rows world (the module not loaded, both as_rows files applied; i3, w1). The world
picks the mode; the card neither cleans nor switches it: no `module load/unload` line, no clean/restore SQL, no `.reload`, no `[env] d6`
pin, no `c` twin. The C++ is the reference: both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect
(section 8.4), never worked around in a card. A premise failure is "nelze posoudit", not red.

The module has no per-creature console line, so the world proof is `.npc aiinfo` at a unit the module owns: the Disciple of Naralex
(guid 18675; `npc_disciple_of_naralexAI` on a C++ world, `CreatureEventAI` on a rows world) or the Evolving Ectoplasm
(`EvolvingEctoplasmAI` / `CreatureEventAI`), read as an `expect` with `any = [...]` that accepts either line. Cards for units the module
does not touch need no world proof (`world = any` in the plan).

Classes: **M** measurable (wire / chat / trt.log / Lua / GM read, a value a clause can hold), **E** eyes (a shot a person judges),
**U** unobservable (the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or
"none" and why.

## 1. Inventory

### 1.1 Units (map 43, base dump: 384 spawns, 31 entries)

HP is the refreshed `creature_template.health_max` (update 20260510092659; open SELECT 2). AI: `EventAI` = `ai_name`, `C++` = a module
`script_name`, `list` = `spell_list_id`.

| Unit | Entry | Spawn guid | Position | Lvl / HP | AI |
|---|---|---|---|---|---|
| Kresh | 3653 | 27368 | -64.4 319.1 -106.7 | 20 elite / 3078 | none (movement 2, faction 7) |
| Lord Cobrahn | 3669 | 27380 | -151.1 414.4 -72.6 | 20 elite / 4389 | EventAI 366901-366908, list 36690 / 36691 |
| Lord Pythas | 3670 | 87107 | 36.8 -241.1 -79.5 | 21 elite / 5110 | EventAI 367001-367004, list 36700 |
| Lady Anacondra | 3671 | **pool 10004** (max 1, chance 0 each): 27366, 1177978, 1177979, 1177980 | 15.3 297.2 -87.7; -54.0 271.4 -92.8; -67.8 122.6 -89.9; 46.5 184.0 -89.2 | 20 elite / 4178 | EventAI 367101-367105, list 36710 |
| Lord Serpentis | 3673 | 38148 | -120.2 -24.6 -28.6 | 21 elite / 4289 | EventAI 367301-367304, list 36730 |
| Skum | 3674 | 87131 | -285.7 -313.7 -69.2 | 21 elite / 6944 | EventAI 367401-367402 |
| Verdan the Everliving | 5775 | 33974 | -81.9 32.3 -31.0 | 21 elite / 8099 | EventAI 577501 |
| Deviate Faerie Dragon | 5912 | 517 | 2.7 -67.5 -65.9 | 20 rare / 1727 | none, no list |
| Mutanus the Devourer | 3654 | none (summoned by the escort) | Position[3] 142.7 254.0 -102.2 | 22 elite / 7944 | EventAI 1720974-1720976, list 36540 |
| Disciple of Naralex | 3678 | 18675 | -135.0 125.4 -78.1 | 20 elite / 1429 | **C++** `npc_disciple_of_naralex`; rows: EventAI 367801-367819 |
| Naralex | 3679 | 33973 | 115.4 240.0 -94.0 | 25 / 783 | none (driven by the Disciple) |
| Evolving Ectoplasm | 3640 | 16 spawns, e.g. 38117 (-206.6 58.7 -49.4, movement 2) | | 17-18 elite / 1377-1488 | **C++** `npc_evolving_ectoplasm`; rows: EventAI 364001-364004 |
| Vangros (Turtle) | 61965 | 2582951 | -419.6 -218.1 -65.6 | 22 elite / 4079 | none, list 180303 |
| Zandara Windhoof (Turtle) | 61968 | 2582954 | 81.9 27.0 -66.8 | 23 elite / 3950 | EventAI 2200062-2200063, list 180306 |
| Druid of the Fang | 3840 | 70 spawns; the four next to Anacondra's spots: 1177981 (0.1 yd from 27366), 26252 (3.5 yd from 1177978), 18687 (3.9 yd from 1177979), 27350 (3.3 yd from 1177980); the next druid is 11.8 yd or more away | | 19-20 elite | EventAI 384001, list 38400 |
| Escort summons | 3636 Deviate Ravager (2), 5755 Deviate Viper (3), 5762 Deviate Moccasin (3), 5763 Nightmare Ectoplasm (7) | summoned | | | 3636 list 36360, 5755 list 57550, 5762 / 5763 none |
| Other trash | 3637, 3641, 3835, 5048, 5053, 5055, 5056, 5756, 5761, 8886, 2914, 61218, 61964, 61966, 61967 | | | | section 1.11 |

### 1.2 Objects and areatriggers

| What | Entry / id | Guid / position | Script |
|---|---|---|---|
| Mysterious Wailing Caverns Chest | 180055 (type 2 questgiver, the end of quest 7944 "Fortune Awaits You...") | 18926, about -105.4 166.9 -79.0 (a36's verified spot) | C++ `inst:89-109`; rows `rows:87-88,107-111,168-173` (I9) |
| Herbs, ore, Large Battered Chest 75293, campfires, cauldrons, bonfires (type 8 spell focus), Campfire 2061 (trap 7897), meat doodads | 1617-2041, 13891, 2061, 56818-60394, 59529-59530, 75293, 146088-146091, 2003386-2010382 | | none (X3) |
| Areatrigger 228 (entrance, level 10) / 226 (exit to map 1) | | 226 at -172.2 139.0 -66.6 r 12 | `areatrigger_teleport` only (X1) |
| Areatrigger 3766 | | -108.6 160.9 -79.8 r 9 | `areatrigger_template` only: nothing bound (X2) |
| `map_template` 43 | | | `script_name` `instance_wailing_caverns` (kept by the as_rows; loaded = the C++ instance, unloaded = the generic store) |

### 1.3 The way in and the outside point

Every card: `.go xyz -4708 -3727 54.86 1` (outside, a35/a36's point on map 1 at the floor + 0.25, FD2), `.instance unbind 43` from there, then `.go creature <guid>`
into a new instance (FALLBACK: the walk through the caves is not what any card tests). Landing guids: the unit's own spawn.

## 1.4 The four lords' warning and the offer (instance events, "I")

C++ `inst:111-201`: the lords' base EventAI writes their slot (0 Anacondra, 1 Cobrahn, 2 Pythas, 3 Serpentis); the C++ instance reacts in
`SetData`. Rows: steps added to the same base death scripts call generic scripts gated by condition 43001 (map without an instance
script, type 63 flags 1).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| I1 | the first death of Anacondra, Cobrahn or Pythas: Lord Serpentis (alive) yells 2102 "Intruders have assaulted our lair. Be on your guard!" (zone yell, chat type 6) | `inst:115-152` (DONE and not `Assaulted`, Serpentis `IsAlive`) | 367105 / 366907 / 367004 steps (`rows:114-148`) -> generic 367850 (`rows:82-83`), condition 10043022 (slot 6 = 0, 1000, 43001) | chat `assaulted our lair` within 8 s of the death mark, exactly one | M | = | wc-warning |
| I2 | it yells only once per instance | `Assaulted = true` (`inst:122,140,150`) | slot 6 = 1 (`rows:83`, cond 10043023) | chat forbid after the second lord's death (a `.gps` line inside the window) | M | D2 | wc-warning |
| I3 | Serpentis dead first: no warning at the next lord's death | `IsAlive` check (`inst:120`) | condition 1000 inside 10043022 (open SELECT 1: read as "Serpentis alive") | chat forbid after Pythas's death in a new instance where Serpentis died first | M | = (if 1000 is what it seems) | wc-warning |
| I4 | Serpentis's own death never warns | `case TYPE_SERPENTIS`: store only (`inst:169-172`) | 367304 calls only 367851 (`rows:150-154`) | the same forbid, after Serpentis's death | M | = | wc-warning |
| I5 | the fourth lord dead (slots 0-3 = 3, slot 4 = 0): slot 4 = 4 (SPECIAL) and the Disciple yells 2101 "At last! Naralex can be awakened! Come aid me, brave adventurers!" | `inst:177-186` | 367851 (`rows:84-85`), cond 10043021 = 532004 (slots 0, 1, 3 = 3 and 3704) AND 209022 (slot 4 = 0) AND 43001 | chat `Naralex can be awakened` within 10 s; `.debug instancedata 4` -> `Instance data 4 = 4` | M | = | wc-offer |
| I6 | not before all four | the same `if` | the same condition | forbid of both strings between the third death and the fourth | M | = | wc-offer |
| I7 | the Disciple's gossip before: text 698 ("...Only after his corrupted servants, the Fanglords, have been slain..."), no option | default menu 201, option hidden by condition 3678 (slot 4 = 4) | the same base menu 201 | Lua: `GetGossipText()` holds `Fanglords, have been slain`; `GetGossipOptions()` has no `Let the event begin` | M | = | wc-offer |
| I8 | after the offer: text 699 ("The Fanglords are dead!...") and the option "Let the event begin!" | `SetDefaultGossipMenuId(202)` (`inst:183`) | menu 201 text 699 under cond 3678 (`rows:95-99`), option 201/0 action_script 202 under cond 3678 (`rows:101-105`) | Lua: text holds `Fanglords are dead`, options hold `Let the event begin` | M | D3 (menu id, unseen) | wc-offer |
| I9a | the Darkmoon Faire chest 18926 is hidden in a new instance | `OnObjectCreate`: `SetVisible(false)` (`inst:89-96`) | `gameobject_spawn_state` despawn under 43027 (slot 7 = 0, `rows:168-173`) | forbid wire `go+ 180055` after the entry (the server sends no chest to a GM-off player), shot at the spot (E); a GM `.gobject info` answers differently on the two worlds (D6), so it is not read | E | D6 | wc-dmf-chest |
| I9b | a player with 7944 complete enters: the chest shows | `OnPlayerEnter` (`inst:98-109`) | `map_player_script` 43 -> 367853 under 43028 (7944 complete, slot 7 = 0, 43001; `rows:87-88,107-111`) | wire `go+ 180055` after the entry; then a click on object 18926 (lock 93: Opening 6477, a 5 s cast) opens its quest window (Lua `QuestFrame:IsVisible()` or `GossipFrame:IsVisible()`), shot | M | = | wc-dmf-chest |
| I10 | Mutanus dies (slot 5 = 3): every living creature of the nightmare despawns; the Disciple, Naralex (faction 35), Kresh and the critters stay | `inst:153-168` over `vNightmareMonsters` (`inst:66-87`: not a critter, not faction 35, not Kresh) | 1720976 step command 68 -> 367852 on creatures within 1000 yd (`rows:162-166`), cond 43026 (alive; not 3678, 3679, 3653, 2914, 3835; not a player's) (`rows:86`) | Lua at the read spots: a trash name no longer targetable; Kresh, the Disciple still targetable | M | D5 | wc-nightmare |
| I11 | the C++ also despawns corpses with empty loot | `inst:162` (`loot.empty()`) | living only (cond 43026) | needs a corpse's loot state | U (loot state unread; D5) | D5 | none |
| I12 | Anacondra out of combat (every 2 s, base 367104): slot 0 = 4 (SPECIAL), and the Druid of the Fang within 5 yd of her vanishes | `inst:124-131`: `GetClosestCreatureWithEntry(Anacondra, 3840, INTERACTION_DISTANCE)` -> `DisappearAndDie` | 367104 step command 18 on 3840 within 5 yd, cond 43001 (`rows:156-160`) | `.debug instancedata 0` -> `Instance data 0 = 4` before the pull; at the Fight's `.gm off` the wire's `gone 3840` for one of the four paired Druids' guids, and only one `gone 3840` (round 1: a GM is sent despawned creatures, so the old GM-on Lua reads proved nothing) | M | D4 | wc-anacondra |
| I13 | save and load: DONE saved, IN_PROGRESS loads as NOT_STARTED | `inst:188-200,233-251` | generic store, `instance_data_slot` flags 1 (slots 0-5), 4 (6-7) (`rows:175-194`) | needs a server restart or an instance load | U (a load inside a card: the bfd-reload precedent, not asked here) | D15 | none |

## 1.5 Evolving Ectoplasm (3640), "EC"

C++ `ecto:45-116` (`EvolvingEctoplasmAI`, a ScriptedAI). Rows: `rows:17` (`ai_name` EventAI), events 364001-364004 (`rows:52-59`, type 8
spell hit, school masks 16 frost / 4 fire / 8 nature / 32 shadow, inverse phase mask 2: not in phase 1), scripts (`rows:61-76`: phase 1,
cast the immunity with flags 32, generic 364050), generic 364050 (`rows:89-93`: 10 s later all four removed, phase 0).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| EC1 | the first frost hit: Immunity: Frost 7940 on himself | `ecto:66-71` | 364001 | `.list auras` at him: `id: 7940 eff: 0 type: `; wire `aura+ 3640 7940 ` | M | = | wc-ectoplasm |
| EC2 | a fire hit (no immunity on): Immunity: Fire 7942 | `ecto:73-78` | 364002 | `.list auras`: `id: 7942 eff: 0 type: `; wire `spell 7942 by 3640` (7942 takes no client aura slot, a36-20261005-182618) | M | = | wc-ectoplasm |
| EC3 | a nature hit: Immunity: Nature 7941 | `ecto:80-85` | 364003 | `.list auras`: `id: 7941 eff: 0 type: ` | M | = | wc-ectoplasm |
| EC4 | a shadow hit: Immunity: Shadow 7743 | `ecto:87-92` | 364004 | `.list auras`: `id: 7743 eff: 0 type: ` | M | = | wc-ectoplasm |
| EC5 | while one immunity holds, a hit of another school adds no second immunity; the immune school does nothing | `isImmune` (`ecto:64`) | phase 1 masks the events | after Frostbolt then Fireball inside 10 s: no `id: 7942` in `.list auras`; wire `spell 116 by player Immune on 3640`, no `hp- 3640 ` at the second Frostbolt | M | = | wc-ectoplasm |
| EC6 | the immunity ends about 10 s after the hit (also out of combat) | timer 10000 (`ecto:70,99-110`) | generic 364050 delay 10 (`rows:89-93`) | wire `aura- 3640 7940 ` between hit+8 and hit+14; `.list auras` at hit+16 has no 7940 | M | = | wc-ectoplasm |
| EC7 | a hit of another school (holy, arcane, physical) gives nothing | only four schools tested | only four masks | after Smite 585: no `id: 77` / `id: 79` immunity line | M | = | wc-ectoplasm |
| EC8 | Reset removes every aura | `ecto:55-60` | the evade's own aura reset; 364050 may still run | needs an evade | U (a card cannot leash) | D1 | none |

## 1.6 The Disciple of Naralex's escort ("N")

C++ `disc` (`npc_disciple_of_naralexAI : npc_escortAI`, `script_waypoint` 3678 points 0-31, texts -1614998..-1614982). Rows `drows`
(EventAI 367801-367819 `drows:70-88`, scripts `drows:90-149`, generic `drows:151-225`, `creature_movement_template` 3678 points 1-32
`drows:227-417`, broadcast 367901-367917 `drows:45-64`, the Mutanus hook `drows:419-424`). The escort starts from the gossip option
(`gossip_scripts` 202, command 85 -> C++ `OnScriptEventHappened`, rows event 367801 type 31 under 230121 = no C++ script).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| N1 | the option starts him only while slot 4 = 4: faction 250, no gossip, he walks | `disc:596-607` | 367801 (`drows:70,94-101`) | `.npc info` at him: `Faction: 250` (or the template line the a44 card read) and `NPC flags: 0`; wire his first move within 8 s | M | D7 | wc-disciple |
| N2 | WP0: "I must take the necessary preparations before the awakening ritual can begin. You must protect me!" | `disc:167-173` | 367802 (`drows:71,102-106`) | chat `necessary preparations` | M | = | wc-disciple |
| N3 | 5 s later Mark of the Wild 5232 on the living players within 30 yd | `disc:366-384` | 367854 / 367855 (`drows:156-158`) | `.list auras` on One: `id: 5232 eff: 0 type: ` (the client's UnitBuff said no, a44) | M | = | wc-disciple |
| N4 | WP7: "These caverns were once a temple of promise..." | `disc:174-181` | 367803 (`drows:72,107-111`) | chat `temple of promise` | M | = | wc-disciple |
| N5 | 6 s later two Deviate Ravagers at (-67.85 214.38 -93.50) and (-69.77 211.34 -93.45) attack him | `disc:385-400`, `341-355` | 367857 (`drows:159-162`) | wire `seen 3636 hp` twice inside 10 s of the WP7 line; the attack start of 3636 on him | M | D9 (they run at him in the C++) | wc-disciple |
| N6 | "Attacked! Help get this $N off of me!" (yell) once per fight, again after an evade, never at WP30 | `disc:316-330`, reset in `EnterEvadeMode` `disc:127-140` | 367817 aggro event, inverse phase mask 64 (`drows:86,147`) | chat `Help get this` once inside the raptor fight, once inside the viper fight; forbid it from the WP30 line to the Mutanus spawn | M | = | wc-disciple |
| N7 | Sleep 1090 after 5 s of combat, every 30 s: on a non-top attacker (C++), on a random attacker (rows) | `disc:582-593` (`SelectAttackingTarget(RANDOM, 1)`) | 367818 target_type 4 (`drows:87,148`) | wire `start 1090 by 3678` within the 9 s hold of the raptor fight (two attackers, so position 1 exists) | M | D10 (the target) | wc-disciple |
| N8 | both raptors dead: "Come. We must continue. There is still much to be done." and 5 s later on | `disc:400-410` | 367807 / 367808 / 367809 (`drows:73-75,112-114`), 367859 | chat `We must continue` after the second `hp- 3636 0/` | M | = | wc-disciple |
| N9 | WP15: "Within this circle of fire I must cast the spell to banish the spirits of the slain Fanglords." and 2 s later Serpentine Cleansing 6270, rooted | `disc:411-430` | 367804 -> 367860 (`drows:76,115-117,168-172`) | chat `circle of fire`; wire `start 6270 by 3678` | M | = | wc-disciple |
| N10 | 15 s later three Deviate Vipers at Position[0..2] | `disc:430-440` | 367860 +19 s (`drows:173-175`) | wire `seen 5755 hp` three times | M | = | wc-disciple |
| N11 | the cast over, he unroots; with him and the starter out of combat: "The caverns have been purified. To Naralex's chamber we go!" | `disc:440-458` | 367860 +20 s unroot, 367810 (`drows:77,118-121,176-177`) | chat `have been purified` after the third `hp- 5755 0/` | M | = | wc-disciple |
| N12 | WP26: turns to 6.24, "Beyond this corridor, Naralex lies in fitful sleep..." and points | `disc:188-195,459-462` | 367805 (`drows:78,122-127`) | chat `Beyond this corridor`; the turn and point: shot | M (line) / E (pose) | = | wc-disciple |
| N13 | WP30: faces Naralex, slot 4 = 1 (IN_PROGRESS) | `disc:196-207` | 367806 (`drows:79,128-133`) | `.debug instancedata 4` -> `Instance data 4 = 1` | M | = | wc-disciple |
| N14 | "Protect me brave souls as I delve into this Emerald Dream..." | phase 0 (`disc:467-472`) | 367863 +1 (`drows:180-181`) | chat `Protect me brave souls` | M | = | wc-disciple |
| N15 | Naralex's Awakening 6271 and the emote "begins to perform the awakening ritual on Naralex." | phase 1 | 367863 +3 (`drows:182-184`) | wire `start 6271 by 3678`; chat `perform the awakening ritual` | M | = | wc-disciple |
| N16 | Naralex: "tosses fitfully in troubled sleep." | phase 2 | 367863 +7 (`drows:185-186`) | chat `tosses fitfully` | M | = | wc-disciple |
| N17 | three Deviate Moccasins at Position[7..9] | phase 3 | 367863 +12 (`drows:187-189`) | wire `seen 5762 hp` three times | M | = | wc-disciple |
| N18 | 40 s later seven Nightmare Ectoplasms at Position[3..9] | phase 4 | 367863 +52 (`drows:190-196`) | wire `seen 5763 hp` seven times, 35..45 s after the moccasins | M | = | wc-disciple |
| N19 | 40 s later Naralex "writhes in agony. The Disciple seems to be breaking through." and the Disciple "This Mutanus the Devourer is a minion from Naralex's nightmare no doubt!" | phase 5 | 367863 +92 (`drows:197-200`) | chat `writhes in agony`, `Mutanus the Devourer is a minion` | M | = | wc-disciple |
| N20 | 10 s later Mutanus at Position[3] (142.7 254.0 -102.2) | phase 6 | 367863 +102 (`drows:201`) | wire `seen 3654 hp` 8..14 s after the minion line | M | = | wc-disciple |
| N21 | Mutanus dead (slot 5 = 3): Naralex sits, yells "I AM AWAKE, AT LAST!", the Awakening ends, slot 4 = 3 | phase 7, polled every 2 s (`disc:513-525`) | 1720976 step command 39 -> 367864 on 18675 under 230000 (`drows:419-424`), 367864 (`drows:202-207`) | chat `I AM AWAKE, AT LAST` within 4 s of `hp- 3654 0/`; `Instance data 4 = 3` | M | = (up to 2 s later in the C++) | wc-disciple |
| N22 | 2 s later the Disciple: "At last! Naralex awakes from the nightmare." | phase 8 (out of combat) | 367864 +2 (`drows:208-209`) | chat `Naralex awakes from the nightmare` | M | = | wc-disciple |
| N23 | 5 s later Naralex: "Ah, to be pulled from the dreaded nightmare! I thank you, my loyal Disciple, along with your brave companions." and he stands | phase 9 | 367864 +7 (`drows:210-212`) | chat `pulled from the dreaded nightmare`; the stand: shot | M / E | = | wc-disciple |
| N24 | 8 s later "We must go and gather with the other Disciples..." and Owl Form 8153 on both | phase 10 | 367864 +15 (`drows:213-216`) | chat `gather with the other Disciples`; wire `start 8153 by 3678` and `by 3679` | M | = | wc-disciple |
| N25 | 8 s later both fly off (points 33-38) and despawn for 12 h | phase 11, `MovementInform` `disc:212-262` (speed 35) | 367864 +23, 367811-367816 (`drows:80-85,134-146,217-220`) | the flight: shots; gone: wire `hp-`/out of view of 3678 and 3679, or Lua: `TargetByName('Naralex', true)` finds none 40 s after the line | M (gone) / E (flight) | D13 | wc-disciple |
| N26 | Druid's Potion 8141 when under 80 % | a 45 s sample (`disc:571-577`) | 367819 at 79 %, every 45 s (`drows:88,149`) | depends on the damage the adds deal | U (chance: the sweep keeps him above 80 % most runs) | D11 | none |
| N27 | pause on aggro off the cast and fight points, resume on evade | `disc:142-148,127-140` | none (`drows:1-23` header) | needs an attacker on the path; the sweep clears it | U | D8 | none |
| N28 | his death: the summons despawn, the escort fails | `disc:273-283` | TIMED_OOC 60 s, map event fail 367865 (`drows:221-225`) | killing the escort is not a player's play | U | D12 | none |
| N29 | the escort fails when the player leaves | none: `Start(false, 0)` drops the range check (`disc:603`) | map event 367801 fails with him or his group (cond 10043034, `drows:99`) | needs One to leave | U | D7 | none |

## 1.7 Mutanus the Devourer (3654), "MU"

Base EventAI on both worlds; his slot 5 is the instance's (C++ or generic store). Not spawned: the card summons him (FALLBACK).

| # | Mechanic | Source | Timer / target | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MU1 | aggro: slot 5 = 1 | 1720975 | | `Instance data 5 = 1` | M | = | wc-mutanus |
| MU2 | Thundercrack 8150 | list 36540, castTarget 0 | initial 8-10 s, repeat 10-12 s | wire `start 8150 by 3654` 6..12 s after the pull, again 9..14 s later | M | = | wc-mutanus |
| MU3 | Naralex's Nightmare 7967 | list 36540, castTarget 5 | 8-12 / 18-25 s | a party of One has no second target | U | = | none |
| MU4 | Terrify 7399 | list 36540, castTarget 5 | 10-15 / 12-18 s | the same | U | = | none |
| MU5 | death: slot 5 = 3 | 1720976 | | `hp- 3654 0/`; `Instance data 5 = 3` | M | = | wc-mutanus |
| MU6 | evade: slot 5 = 0 | 1720974 | | needs an evade | U | = | none |

## 1.8 The four lords: Cobrahn "CO", Pythas "PY", Anacondra "AN", Serpentis "SE"

Base EventAI and spell lists on both worlds; their slots are the instance's. A castTarget 15 spell (Healing Touch) needs a friendly fighting
the victim more than `targetParam2` % hurt, 0 meaning 50 % (`src/game/ScriptMgr.cpp:4179-4183`, `Objects/Unit.cpp:10167-10195`; the lord
himself counts), so the cards take the lord under 50 % first.

| # | Mechanic | Source | Timer / target | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CO1 | aggro yell 6094 "You will never wake the dreamer!" | 366902 | at aggro | chat within 3 s of the attack start | M | = | wc-cobrahn |
| CO2 | aggro: slot 1 = 1 | 366906 | | `Instance data 1 = 1` | M | = | wc-cobrahn |
| CO3 | Lightning Bolt 9532 | list 36690, castTarget 1, main spell | 0 / 2 s | wire `start 9532 by 3669` within 6 s | M | = | wc-cobrahn |
| CO4 | Druid's Slumber 8040 | list 36690, castTarget 4 (random, the top counts) | 10 / 13-20 s | wire `start 8040 by 3669` 9..14 s after the pull | M | = | wc-cobrahn |
| CO5 | at 30 %: Cobrahn Serpent Form 7965, list 36691, phase 1 | 366903 | once | wire `start 7965 by 3669` after the 30 % mark; `.list auras` at him: `id: 7965 eff: 0 type: ` | M | = | wc-cobrahn |
| CO6 | in the form: Poison 17330, no more Lightning Bolt | list 36691 | 2 / 2 s | wire `start 17330 by 3669` within 6 s of the form; forbid `start 9532 by 3669` from form+3 s | M | = | wc-cobrahn |
| CO7 | the form ends (5 min): list 36690 back | 366901 | | a 5 min wait under 30 % | U (cost; duration index 5) | = | none |
| CO8 | death: slot 1 = 3 | 366907 | | `Instance data 1 = 3` | M | = | wc-cobrahn |
| CO9 | evade: phase 0, slot 1 = 0 | 366904, 366905, 366908 | | needs an evade | U | = | none |
| PY1 | aggro yell 6095 "The coils of death will crush you!" | 367001 | | chat within 3 s | M | = | wc-pythas |
| PY2 | aggro: slot 2 = 1 | 367003 | | `Instance data 2 = 1` | M | = | wc-pythas |
| PY3 | Thunderclap 8147 | list 36700, castTarget 0 | 6-8 / 6-11 s | wire `start 8147 by 3670` 5..10 s after the pull | M | = | wc-pythas |
| PY4 | Lightning Bolt 9532 | list 36700, castTarget 1 | 0 / 2 s | wire `start 9532 by 3670` | M | = | wc-pythas |
| PY5 | Healing Touch 5187 on himself under 50 % | list 36700, castTarget 15 (radius 5) | 0 / 20-25 s | wire `start 5187 by 3670` within 8 s of the 50 % mark | M | = | wc-pythas |
| PY6 | Sleep 700 | list 36700, castTarget 5 | | a party of One | U | = | none |
| PY7 | death: slot 2 = 3 | 367004 | | `Instance data 2 = 3` | M | = | wc-pythas |
| PY8 | evade: slot 2 = 0 | 367002 | | | U | = | none |
| AN1 | one Anacondra per instance at one of four spots | pool 10004 | | the landing tries 27366, 1177978, 1177979, 1177980 until she is picked (bfd-lorgus) and prints `anacondra=<guid>` | M | = | wc-anacondra |
| AN2 | out of combat: Nature Channeling 13236 | 367102 (every 2 s, flags 32) | | `.list auras` at her out of combat: `id: 13236 eff: 0 type: ` (cast flag 32 = only when the aura is missing, and the aura has no end: the cast falls before the landing) | M | = | wc-anacondra |
| AN3 | aggro yell 6097 "None can stand against the Serpent Lords!" | 367101 | | chat within 3 s | M | = | wc-anacondra |
| AN4 | Thorns Aura 8148 | list 36710, castTarget 0 | 1 / 50 s | `.list auras` at her: `id: 8148 eff: 0 type: ` 4 s after the pull | M | = | wc-anacondra |
| AN5 | Lightning Bolt 9532 (90 %) | list 36710 | 0 / 2 s | wire `start 9532 by 3671` within 8 s | M | = | wc-anacondra |
| AN6 | Healing Touch 5187 on herself under 50 % | list 36710, castTarget 15 | 9-14 / 15-26 s | wire `start 5187 by 3671` within 16 s of the 50 % mark | M | = | wc-anacondra |
| AN7 | Sleep 700 | list 36710, castTarget 5 | | a party of One | U | = | none |
| AN8 | death: slot 0 = 3 | 367105 | | `Instance data 0 = 3` | M | = | wc-anacondra |
| AN9 | evade: slot 0 = 0 | 367103 | | | U | = | none |
| SE1 | aggro yell 6096 "I am the serpent king! I can do anything!" | 367301 | | chat within 3 s | M | = | wc-serpentis |
| SE2 | aggro: slot 3 = 1 | 367303 | | `Instance data 3 = 1` | M | = | wc-serpentis |
| SE3 | Lightning Bolt 9532 | list 36730 | 0 / 2 s | wire `start 9532 by 3673` | M | = | wc-serpentis |
| SE4 | Healing Touch 6778 on himself under 50 % | list 36730, castTarget 15 (radius 1) | 0 / 120 s | wire `start 6778 by 3673` within 8 s of the 50 % mark | M | = | wc-serpentis |
| SE5 | Sleep 700 | list 36730, castTarget 5 | | a party of One | U | = | none |
| SE6 | death: slot 3 = 3 | 367304 | | `Instance data 3 = 3` | M | = | wc-serpentis |
| SE7 | evade: slot 3 = 0 | 367302 | | | U | = | none |

## 1.9 Skum "SK", Verdan "VE", Kresh "KR", the Deviate Faerie Dragon "FD"

No module line, no as_rows line: one card each, `world = any`.

| # | Mechanic | Source | Timer / target | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SK1 | Chained Bolt 6254 | 367401, range 0-30, flags 13, target_type 4 | 4-7 s | wire `start 6254 by 3674` within 10 s of the pull, again 3..9 s later | M | = | wc-skum |
| SK2 | flees at 15 % | 367402 (command 47) | once | chat `attempts to run away in fear` within 4 s of the 15 % mark | M | = | wc-skum |
| VE1 | Grasping Vines 8142 when the victim is within 8 yd | 577501, range 0-8, flags 13 | 13-16 s | wire `start 8142 by 5775` within 18 s of the pull, again 12..18 s later | M | = | wc-verdan |
| KR1 | Kresh: plain melee, no EventAI, no list | template 3653 | | nothing his own (the rfk-blindhunter precedent); his survival of I10 is read by wc-nightmare | U (no mechanic) | = | none |
| FD1 | the Deviate Faerie Dragon: no EventAI, no list (rare, rank 4) | template 5912 | | nothing to read; the base data gives him no spells (open SELECT 8) | U (no mechanic) | = | none |

## 1.10 Turtle additions: Vangros "VA", Zandara Windhoof "ZA"

| # | Mechanic | Source | Timer / target | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| VA1 | Crush Armor 21055 | list 180303, castTarget 4 | 1 / 9 s | wire `start 21055 by 61965` within 4 s, again 8..11 s later (red on every world until the base-data defect in 8.4 is fixed) | M | = | wc-vangros |
| VA2 | Knock Away 18670 | list 180303, castTarget 1 | 4 / 8-15 s | wire `start 18670 by 61965` 3..7 s after the pull | M | = | wc-vangros |
| ZA1 | aggro: sound 60453 and say 30247 "This is our birthright, you have no place here!" | 2200062 | | chat `This is our birthright` within 3 s | M | = | wc-zandara |
| ZA2 | Chain Lightning 15659 | list 180306, castTarget 4 | 0 / 10 s | wire `start 15659 by 61968` within 4 s, again 9..12 s later | M | = | wc-zandara |
| ZA3 | Gust of Wind 6982 | list 180306, castTarget 4 | 4 / 11-14 s | wire `start 6982 by 61968` 3..7 s after the pull | M | = | wc-zandara |
| ZA4 | death: sound 60454 and say 30248 "I will never learn the secrets..." | 2200063 | | chat `never learn the secrets` within 3 s of `hp- 61968 0/` | M | = | wc-zandara |

## 1.11 Trash, objects and areatriggers (no card)

The same base rows on both worlds, no module line: a card would compare a world with itself (the module-parity rule asks no trash card,
RFK X1, BFD T1-T5). The class says what a card could read; "none" says why there is none.

| # | What | Source | Class | Card |
|---|---|---|---|---|
| T1 | Deviate Ravager 3636: Thrash 3391 (list 36360, 8-12 / 15-20 s) | base | M | none (trash; the escort summons are read as units by wc-disciple) |
| T2 | Druid of the Fang 3840: Serpent Form 8041, Healing Touch 5187, Druid's Slumber 8040, Lightning Bolt 9532 (list 38400); flees at 15 % (384001, 80 %) | base | M | none (trash) |
| T3 | Deviate Adder 5048: Poison Proc 3616 on spawn (504801, type 11) | base | M | none (trash) |
| T4 | Deviate Crocolisk 5053: Tendon Rip 3604 (505301, 9-12 s) | base | M | none (trash) |
| T5 | Deviate Lasher 5055: Wide Slash 7342 (505501, 7-10 s) | base | M | none (trash) |
| T6 | Deviate Dreadfang 5056: Terrify 7399 on target_type 5 (505601) | base; its console line silenced by SKIP_MISSING_TARGETS in d6 0bb1ff29b (trt wip 579c7956) | U (castTarget 5, a party of One) | none |
| T7 | Deviate Viper 5755: Localized Toxin 7947 (list 57550) | base | M | none (trash) |
| T8 | Deviate Venomwing 5756: Toxic Spit 7951 (list 57560) | base | M | none (trash) |
| T9 | Deviate Shambler 5761: Wild Regeneration 7948 at 50 % (576101) | base | M | none (trash) |
| T10 | Biletoad 3835: Biletoad Infection 10251 on death (383501, 75 %) | base | M | none (trash, a chance) |
| T11 | Deviate Coiler Hatchling 61218: `ai_name` EventAI, no events | base + updates | U (nothing runs) | none |
| T12 | Unnatural Overgrowth 61964: Poison Bolt 21971; Kolkar Truthseeker 61966: Lightning Bolt 943, Healing Wave 939; Kolkar Explorer 61967: Demoralizing Shout 23511 (lists 180302, 180304, 180305) | Turtle data | M | none (trash) |
| T13 | Deviate Guardian 3637, Deviate Lurker 3641, Deviate Python 8886, Deviate Moccasin 5762, Nightmare Ectoplasm 5763, Snake 2914: no AI, no list | base | U (no mechanic) | none |
| X1 | areatriggers 228 (entrance, level 10) and 226 (exit) | `areatrigger_teleport` | M | none (core teleport, the same on both worlds; every card's way in is a GM port) |
| X2 | areatrigger 3766 | `areatrigger_template` only | U (nothing bound) | none |
| X3 | herbs, ore, Large Battered Chest 75293, campfires, cauldrons, bonfires, the Campfire 2061 trap, doodads | base `gameobject` | U (no script) | none |
| X4 | map 43 `instance_hook_script`, `creature_linking`, `gameobject_scripts`, `areatrigger_scripts` | none in base; the as_rows adds only `map_player_script` (I9b) | U | none |

## 1.12 Parity differences (D)

C++ is the reference; a D is a rows detail the rows cannot say or a defect for the `wc-rows` package, never worked around in a card.

| D | What differs | C++ | Rows | Seen by |
|---|---|---|---|---|
| D1 | the Ectoplasm's evade inside an immunity | `Reset` drops every aura and the timer | the evade drops the aura, 364050 still runs and sets phase 0 later | nothing (U, EC8) |
| D2 | where "warned once" lives | `Assaulted`, in memory only (a reload forgets it) | slot 6, saved by the generic store (flags 4) | nothing (U) |
| D3 | the offer's menu | default menu 202 | menu 201 with text 699 and the option under cond 3678 | nothing: the client sees the same text and option (I8) |
| D4 | how the druid at Anacondra goes | `DisappearAndDie` (a death, the spawn's respawn timer) | command 18 despawn | I12 reads only that he is gone; the respawn is U |
| D5 | the nightmare despawn's reach | every listed creature alive or with empty loot, the whole map | living ones within 1000 yd of Mutanus | I10 reads the living; corpses U (I11) |
| D6 | the hidden chest | spawned, `SetVisible(false)`: `.gobject info 18926` says spawned | not spawned: `.gobject info` says not found | I9a reads the client view only (shot); a36 Krok 6 read the GM line and could only pass on rows |
| D7 | the escort's failure | none by distance (`Start(false, 0)`) | map event 367801 fails with the starter or his group (10043034) | nothing (U, N29) |
| D8 | pause on aggro / resume on evade | yes | no | nothing (U, N27) |
| D9 | the summons' approach | `AttackStart` on him at once; raptors and vipers run, the rest walk | their own aggro, walking | N5/N10 windows hold both (10 s) |
| D10 | Sleep's target | a random attacker but the top (position 1) | a random attacker | N7 reads the cast only |
| D11 | the potion | a 45 s sample under 80 % | at 79 %, every 45 s | nothing (U, N26) |
| D12 | the summons at his death | despawned at once | TIMED_OOC 60 s | nothing (U, N28) |
| D13 | the flight | speed 35, `MovementInform` chain | command 3 timed moves | N25: both gone (M), the flight is a shot |
| D14 | `.debug instancedata 6` / `7` | `GetData` default: 0 always | the generic store's values | a read difference, not a mechanic: no card reads slots 6 or 7 (a36 did) |
| D15 | save / load | IN_PROGRESS loads as NOT_STARTED | the generic store's flags | nothing (U, I13) |
| D16 | a summon's arrival after the Disciple died (defect, rows fix) | `disc:348` attacks only from its own update, nothing after his death | 367820 (and 367821/367822, same shape) MOVEMENT_INFORM (8, 43) -> ATTACK_START on the summoner (target 32, flags 16) with no alive guard: on the failure path it fires on his corpse and the console logs `SCRIPT_COMMAND_ATTACK_START (script id 367820) for an invalid attack target` (w1 round 1, 14:58:28.474, 60 ms after his death); the summons despawn 2 s later by 367865/367868, so play is the same | console only; no card plays the failure path, so no forbid_err allows it. Fix in wc-rows: a condition on 367820-367822 that the summoner is alive |

Equal by construction (no D): the warning and offer conditions (I1-I6), the escort's lines, spawn points and wave timings (N2-N24, the
rows copy the C++ coordinates and delays), the Ectoplasm's four schools and its 10 s (EC1-EC6), the chest's quest rule (I9b).

## 1.13 Under the loaded module (what the as_rows state adds on a C++ world)

The as_rows keeps every `script_name`; the AI selector asks the script registry first (`src/game/AI/CreatureAISelector.cpp:44-47`), so
the loaded module wins wherever it has a class, and the generic instance store exists only without an instance script.

| Rows the packages write | Acts on a C++ world that carries them? | Why |
|---|---|---|
| 3640 `ai_name` EventAI + events 364001-364004 + scripts (`rows:17,52-76`) | no | `npc_evolving_ectoplasm` found by name: `EvolvingEctoplasmAI`, no CreatureEventAI |
| 3678 `ai_name` EventAI + events 367801-367819 (`drows:25,66-88`) | no | `npc_disciple_of_naralex` found by name; besides 367801/367817-367819 carry 230121 (no C++ script) |
| generic 367850 / 367851 via the four lords' death steps (`rows:82-85,114-154`) | the steps run, every effect skipped | the lords stay on EventAI on both worlds, so their steps fire; 10043021/10043022/10043023 all hold 43001 (no instance script), false on a C++ world |
| 367104 druid despawn, 1720976 command 68 (`rows:156-166`) | skipped | condition 43001 |
| 1720976 command 39 -> 367864 on the Disciple (`drows:419-424`) | skipped | condition 230000 (type 62: the Disciple's C++ script not loaded) |
| `map_player_script` 367853, `gameobject_spawn_state` 18926 (`rows:107-111,168-173`) | no | 43028 and 43027 hold 43001: the chest spawns (the C++ hides it), no second spawn |
| gossip_menu 201 text 699 and option 201/0 under cond 3678 (`rows:95-105`) | no visible effect | on a C++ world the Disciple shows menu 202 once slot 4 = 4; 201 is shown only while slot 4 is not 4 |
| `creature_movement_template` 3678 (`drows:227-417`) | no | the escortAI walks `script_waypoint` 3678 (open SELECT 6: the movement type of guid 18675 is idle) |
| `instance_data_slot` map 43 (`rows:175-194`) | no | generic store only without an instance script |

Verdict: a C++ world may carry both packages; nothing they add acts there.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Replaced by |
|---|---|---|---|
| a36 (`_dungeon`) | Krok 1-3 the warning and the offer, Krok 5 the Ectoplasm (frost, fire), Krok 6 the chest, Krok 7 the warning with the module loaded | partly: it unloads and loads the module inside the card (a two-mode card the rule forbids); its premises read slot 6 = 0 and slot 7, rows-only values (D14: the C++ always answers 0, so the premise is vacuous there); Krok 6's `(GUID: 18926) not found` / `Not spawned` holds only on a rows world (D6) and would go red on a C++ world; Krok 4 (the gossip) left out | wc-warning (I1-I4), wc-offer (I5, I6), wc-ectoplasm (EC1-EC7, all four schools), wc-dmf-chest (I9) |
| a36k4 (`Naralex`) | the Disciple's gossip before and after the four lords, the choice | yes for the gossip (Lua text and options); the escort start is judged by any chat line naming "Disciple of Naralex" (weak); it unloads the module | wc-offer (I7, I8), wc-disciple (N1, N2) |
| a44 (`Naralex`) | the whole escort on i1 (rows), group One + bot Two | yes, but a world twin (`--modules-off` dispatch) and a two-member party; the Mark of the Wild on Two is not read | wc-disciple (one file, both worlds, One alone) |
| a44c (`Naralex`) | a44 on i2 (C++) | a `c` twin | wc-disciple |
| ar23 (`Naralex`) | the offer and the whole escort with the module loaded, more C++ logic (the second "Attacked!", the viper wait) | yes on a C++ world only; overlaps a44c | wc-offer, wc-disciple (its N6 second yell kept) |

All five are removed (section 8.2). The trt flat copies `Claude outputs/karty/test/{a36,a36k4,a44,a44c,ar23}.toml` and the generator
`wailing_caverns_disciple_split.py` become obsolete with them (the `*wc.toml` files there are other dungeons' "with C++" cards, not Wailing Caverns).

## 3. Gap classes (every E and U line)

- **E** (eyes): I9a (the hidden chest), N12's turn and point, N23's stand, N25's flight.
- **U** (unobservable), each with its reason in its row: I11 / D5 (loot state), I13 / D15 (a load), EC8 / D1 (an evade), N26 / D11
  (chance), N27 / D8 and N29 / D7 (need an attacker on the path or a player leaving), N28 / D12 (the escort killed), MU3, MU4, PY6, AN7,
  SE5, T6 (castTarget 5: a party of One), MU6, CO9, PY8, AN9, SE7 (an evade; a card cannot leash a boss), CO7 (a 5 min wait),
  KR1, FD1, T11, T13 (no mechanic), X2-X4 (nothing bound).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), `.god on` in the setup (the fights are read, not survived). GM only for the setup and
for reads (`.gm on/off`, `.god on`, `.instance unbind 43`, `.go creature|xyz`, `.damage`, `.aoedamage`, `.npc summon`, `.debug
instancedata`, `.list auras`, `.npc aiinfo`, `.npc info`, `.quest add/remove/complete`, `.additem`), each marked `# FALLBACK`. A pull is
One at `.gm off` 2 yd from the unit. The escort: One levelled to 30 as a44 did (`.levelup`), follows the Disciple (`FollowUnit`,
a44's `trtfollow`), the adds die to `.aoedamage 50000 35` every 3 s with GM off (a44's idiom: it hits what a non-GM may attack, not the
faction-250 Disciple, not Naralex). No bot: wc-disciple drops a44's Two (nothing it measured needed a second member).

## 5. Card plan (15 cards, the whole of Wailing Caverns)

| Card | Group | World | Steps | Measures | Est |
|---|---|---|---|---|---|
| wc-warning | `_events` | both | Setup; First lord; Second lord; Serpentis first | I1-I4 | 170 s |
| wc-offer | `_events` | both | Setup; Before; Three lords; The fourth; After | I5-I8 | 180 s |
| wc-disciple | `Naralex` | both | Setup; Start; Raptors; Circle; Chamber; Ritual; Awakening | N1-N25 (not N26-N29) | 1500 s |
| wc-nightmare | `_events` | both | Setup; Before; Mutanus dies; After | I10 | 140 s |
| wc-dmf-chest | `_events` | both | Setup; Without the quest; With the quest; Open | I9a, I9b | 130 s |
| wc-ectoplasm | `_trash` | both | Setup; Frost; Fire; Nature; Shadow; Other school | EC1-EC7 | 150 s |
| wc-anacondra | `Anacondra` | both | Setup (pool landing); Idle; Fight | AN1-AN6, AN8, I12 | 140 s |
| wc-cobrahn | `Cobrahn` | both | Fight | CO1-CO6, CO8 | 110 s |
| wc-pythas | `Pythas` | both | Fight | PY1-PY5, PY7 | 90 s |
| wc-serpentis | `Serpentis` | both | Fight | SE1-SE4, SE6 | 90 s |
| wc-mutanus | `Mutanus` | both | Setup (summon); Fight | MU1, MU2, MU5 | 110 s |
| wc-skum | `Skum` | any | Fight | SK1, SK2 | 90 s |
| wc-verdan | `Verdan` | any | Fight | VE1 | 80 s |
| wc-vangros | `Vangros` | any | Fight | VA1, VA2 | 70 s |
| wc-zandara | `Zandara` | any | Fight | ZA1-ZA4 | 80 s |

"both" = a card whose rows differ between the worlds (the module's units, the instance's slots or its reactions); "any" = no module line
and no slot read. The lab runs every card on a C++ and a rows world either way.

### 5.1 Card spec for `wc_cards.py`

Write `test-cases/Wailing-Caverns/wc_cards.py` on the pattern of `Razorfen-Kraul/rfk_cards.py` (its `setup_step`, `gm_pick`,
`pick_alive`, `E` / `F` clause helpers, `mark`, `say`, `w`, `until`, `shot`, `clear_target`) and `Blackfathom-Deeps/bfd_cards.py`
(`gated_dmg`, `click(guid)` = `{"click": {"object": guid}}`, the pooled landing of `lorgus_steps`). `OUTSIDE = ".go xyz -4708 -3727 54.86
1"`, the unbind `.instance unbind 43`. Each card's `[card]`: `dungeon = "Wailing Caverns"`, `suites = ["Wailing Caverns"]`,
`covers = ["modules/mod-wailing-caverns/"]`, `depends` = core module, `rows:Wailing Caverns`, `trt:crates/trt/`; `[env] party = ["One"]`,
`group = false`. Quotes cite the row ids (`I1: ...`). Czech `card_text` like the RFK cards. Every chat forbid has a chat line inside its
window (a `.gps`); every window is bounded by marks, not by long `within`s. Every NPC aura is a `.list auras` read in the form
`id: <spell> eff: 0 type: `. Premises are `premise=True` ("nelze posoudit" when they fail).

World proof (cards marked "both" that touch the Disciple or the Ectoplasm): in the Setup, `.go creature 18675`, `gm_pick('Disciple of
Naralex')`, `.npc aiinfo`: `E("npc_disciple_of_naralexAI", "chat", any_=["CreatureEventAI"], premise=True)`; for wc-ectoplasm the same
at 38117 with `EvolvingEctoplasmAI` / `CreatureEventAI`. The lord, Mutanus and Turtle cards need none (both worlds run the same EventAI on
those units; their slot reads expect the same values on both).

The lords die by a marked GM kill where a card needs them dead and not fought (`.damage 30000`, the a36 idiom, selection proven by an
`until` on `UnitName('target')` first: the a44 lesson, a Lua `.damage` goes to the old selection).

**wc-warning** (I1-I4)
- Setup: unbind, `.go creature 18675`, world proof at the Disciple, `.debug instancedata 6` is NOT read (D14).
- "First lord": the Anacondra landing (try 27366, 1177978, 1177979, 1177980 until she is picked, a Lua `anacondra=<guid>` line), mark
  `k1` at the `.damage 30000` that kills her (`until UnitIsDead`), hold 10 s. Checks: E `assaulted our lair` chat after `k1` within 8,
  min 1, max 1 (I1); E `hp- 3671 0/` wire after `k1` within 3, premise.
- "Second lord": `.go creature 27380`, kill Cobrahn, mark `k2`, hold 8 s, `.gps` at k2+6. Checks: F `assaulted our lair` chat after
  `k2` before the step end (I2).
- "Serpentis first": out, unbind, `.go creature 38148`, kill Serpentis (mark `s1`), hold 6 s, `.gps`; `.go creature 87107`, kill Pythas
  (mark `s2`), hold 8 s, `.gps`. Checks: F `assaulted our lair` after `s1` to the step end (I3, I4); E `hp- 3670 0/` after `s2` within 3
  (premise).

**wc-offer** (I5-I8)
- Setup: unbind, `.go creature 18675`, world proof, `trtwatch()` (a44's monster-chat watcher), mark `ld`.
- "Before": `.gm off`, `{ click = 18675 }` the Disciple (a44k4's gossip read: Lua prints `g0 text=<GetGossipText()> options=<GetGossipOptions()>`),
  close the gossip, `.gm on`. Checks: E `g0 options=` lua (premise); E `Fanglords, have been slain` lua (I7); F `Let the event begin` lua (I7).
- "Three lords": the Anacondra landing, kill her; Cobrahn 27380; Pythas 87107 (mark `t3` at the third death); `.debug instancedata 4`
  at t3+4; `.gps`. Checks: F `Naralex can be awakened` chat after the first death to the step end; E `Instance data 4 = 0` (I6).
- "The fourth": Serpentis 38148 (mark `t4`), hold 12 s, `.debug instancedata 4` at t4+6. Checks: E `Naralex can be awakened` chat after
  `t4` within 10, min 1, max 1 (I5); E `Instance data 4 = 4` after `t4` within 12 (I5).
- "After": `.go creature 18675`, `.gm off`, click him, Lua `g1 text=... options=...`, close it (do NOT choose). Checks: E `Fanglords are
  dead` lua, E `Let the event begin` lua (I8).

**wc-disciple** (N1-N25), timeout 1500
- Setup: as a44 Krok 1's setup: `.gm on`, `.god on`, `.levelup` to 30, out, unbind, `.go creature 18675`, world proof, `trtwatch()`, the
  four lords die (the wc-offer kills, FALLBACK), the path swept with `.aoedamage 50000 35` at a44's 11 spots (`.go xyz -134.9 125.4
  -77.1 43` ... `.go xyz 114.6 236.9 -95 43`, copy them from `Naralex/a44/card.toml`), back with `.go creature 18675`, `.gm off`.
  Premises: E `Naralex can be awakened` chat; E `Instance data 4 = 4`.
- "Start": click him, `SelectGossipOption` of "Let the event begin!" (mark `go`), `FollowUnit` him (`trtfollow`: re-select, hop `.go
  creature 18675` when 28 yd behind, FALLBACK), `.npc info` at him at go+3 with GM briefly on and off (or read faction from the wire if
  the builder has a tag). Checks: E `necessary preparations` chat after `go` within 8 (N2); E `Faction: 250` / the faction line chat
  within 6 (N1); `.list auras` on One (`TargetUnit('player')`) at go+9: E `id: 5232 eff: 0 type: ` (N3).
- "Raptors": follow until the line `temple of promise` (mark `w7`); hold 9 s after the first `seen 3636 hp` (no `.aoedamage` yet: the
  Sleep needs 5 s of combat with two attackers), then `.aoedamage 50000 35` every 3 s until `We must continue` is heard (until, max 40).
  Checks: E `temple of promise` (N4); E `seen 3636 hp` wire min 2 within 10 of `w7` (N5); E `Help get this` chat min 1 max 1 in the step
  (N6); E `start 1090 by 3678` wire within the hold (N7); E `We must continue` chat after the second `hp- 3636 0/` within 8 (N8).
- "Circle": follow to `circle of fire` (mark `w15`); hold 17 s; `.aoedamage` every 3 s until `have been purified` (max 60). Checks: E
  `circle of fire` (N9); E `start 6270 by 3678` wire within 5 of `w15` (N9); E `seen 5755 hp` min 3 within 20 of `w15` (N10); the second fight's yell is not judged (its `$N` target is not in view yet, the client holds the line); E `have been purified` chat after the last `hp- 5755 0/` within 15 (N11).
- "Chamber": follow to `Beyond this corridor` (mark `w26`), shot (the point), follow to `Protect me brave souls` (mark `w30`),
  `.debug instancedata 4` at w30+3 (GM on/off around it). Checks: E `Beyond this corridor` (N12); E `Instance data 4 = 1` (N13).
- "Ritual": stay at the chamber; `.aoedamage` every 3 s from w30+14 (the moccasins) on; marks at the lines. Checks: E `Protect me brave
  souls` (N14); E `start 6271 by 3678` wire and `perform the awakening ritual` chat within 5 of `w30` (N15); E `tosses fitfully` (N16); E
  `seen 5762 hp` min 3 within 18 of `w30` (N17); E `seen 5763 hp` min 7 within 60 of `w30`+40 (N18); E `writhes in agony` and `Mutanus
  the Devourer is a minion` (N19); E `seen 3654 hp` within 14 of the minion line (N20); F `Help get this` chat from `w30` to the Mutanus
  line (a `.gps` inside, N6).
- "Awakening": `.aoedamage` until `hp- 3654 0/` (mark `mu`); then no GM; shots at mu+22 (Owl Form) and mu+27 (the flight); at mu+60
  Lua `TargetByName('Naralex', true)` prints `naralex=<name or none>`. Checks: E `I AM AWAKE, AT LAST` chat within 5 of `mu` (N21); E
  `Instance data 4 = 3` (a read at mu+4, N21); E `Naralex awakes from the nightmare` within 6 (N22); E `pulled from the dreaded nightmare`
  within 11 (N23); E `gather with the other Disciples` within 20 and `start 8153 by 3678`, `start 8153 by 3679` (N24); E `naralex=none`
  lua (N25).

**wc-nightmare** (I10)
- Setup: unbind, `.go creature 38117` (the Ectoplasm's pack: a Deviate Venomwing 13 yd, Deviate Lashers 14-23 yd, Druids of the Fang 15
  and 25 yd), world proof at the Disciple first (`.go creature 18675`), back to 38117. GM on throughout (nothing aggroes).
- "Before": Lua per name `TargetByName('Deviate Lasher', true)`, `'Druid of the Fang'`, `'Deviate Venomwing'`: prints `pre <name>=alive|none`
  (alive = `UnitExists` and not `UnitIsDead` and `CheckInteractDistance('target', 4)`). Premise: E `pre Deviate Lasher=alive`.
- "Mutanus dies": `.npc summon 3654` (FALLBACK), `gm_pick('Mutanus the Devourer')`, `.damage 30000` until dead (mark `m`), hold 6 s.
  Premise: E `hp- 3654 0/` wire within 4 of `m`.
- "After": the same Lua reads at m+6 (`post ...`); then `.go creature 27368` and `post Kresh=`; `.go creature 18675` and `post Disciple
  of Naralex=`, `post Snake=` (the Snake 26201, 25.6 yd). Checks: E `post Deviate Lasher=none`, `post Druid of the Fang=none`, `post
  Deviate Venomwing=none` (I10); E `post Kresh=alive`, `post Disciple of Naralex=alive` (I10's exceptions).

**wc-dmf-chest** (I9a, I9b)
- Setup: world proof at the Disciple; `.quest remove 7944` with nothing selected (One keeps it from older runs, a36-20261004-103228).
- "Without the quest": `.gm off` (a GM is sent hidden objects), out, unbind, `.go xyz -105.4 166.9 -79.0 43` (mark `c0`), wait 10,
  shot `chest-absent`, Lua `inside=yes|no`. Checks: premise `inside=yes`; F wire `go+ 180055 ` within 12 of `c0` (I9a: the hidden C++
  chest and the unspawned rows chest are both never sent); eyes. No click here: trt's object click stops the run on an object that is
  not streamed (review 9).
- "With the quest": out, `.additem 19443`, use it from the bags and `AcceptQuest()` (a36 Krok 6's Lua), `.quest complete 7944`, unbind,
  `.go xyz -105.4 166.9 -79.0 43` (mark `c1`), wait 10, shot `chest-shown`. Checks: E wire `go+ 180055 ` within 14 of `c1` (I9b).
- "Open": click 18926, Lua `chest=`. Checks: E `chest=open` lua within 10 (I9b). A missing chest stops the run here, after "With the
  quest" is judged.

**wc-ectoplasm** (EC1-EC7)
- Setup: unbind, `.go creature 38117`, `gm_pick('Evolving Ectoplasm')`, `.npc aiinfo` (world proof, `EvolvingEctoplasmAI` / `CreatureEventAI`),
  `.gm off`, `.god on` (a GM gets no threat and the Ectoplasm evades at once, a36-20261004-042123).
- "Frost": `.cast 116 triggered` (mark `f1`), `.list auras` at f1+3; `.cast 116 triggered` (mark `f2`, f1+5), `.list auras` at f2+2;
  `.cast 133 triggered` (mark `f3`, f1+7), `.list auras` at f3+2; hold to f1+16, `.list auras` (mark `f4`). Checks: E `id: 7940 eff: 0
  type: ` after `f1` within 4 (EC1); E `spell 116 by player Immune on 3640` wire after `f2` within 3, F `hp- 3640 ` wire after `f2` within 3
  (EC5); F `id: 7942 ` chat after `f3` within 3 (EC5); E `aura- 3640 7940 ` wire after `f1`+8 before `f4` (EC6); F `id: 7940 ` after `f4`
  within 2 (EC6).
- "Fire", "Nature", "Shadow": each a fresh hit after the previous immunity ended (16 s apart): `.cast 133` / `.cast 403` / `.cast 686
  triggered`, `.list auras` 3 s later. Checks: E `id: 7942 eff: 0 type: ` (EC2), `id: 7941 eff: 0 type: ` (EC3), `id: 7743 eff: 0 type: `
  (EC4).
- "Other school": `.cast 585 triggered` (Smite, holy) 16 s after the shadow hit, `.list auras` 3 s later. Checks: F `id: 7940 `, `id:
  7941 `, `id: 7942 `, `id: 7743 ` after the mark within 4 (EC7). `.gm on` at the end.

**wc-anacondra** (AN1-AN6, AN8, I12)
- Setup: unbind, the pooled landing (the four `until`s of a36, `anacondra=<guid>` Lua line, AN1), then `.go creature` to the paired
  druid's spawn: 27366 -> 1177981, 1177978 -> 26252, 1177979 -> 18687, 1177980 -> 27350 (Lua picks by `anacondra=`; the builder can
  print the druid guid from a table in the Lua).
- "Idle" (GM on, 6 s after the landing): `.debug instancedata 0`; Lua `druid_near=yes|no` (`TargetByName('Druid of the Fang', true)`,
  alive and `CheckInteractDistance('target', 3)`); control: `.go creature` to one of the other three druids (not hers), the same Lua
  `control_druid=`. Checks: E `Instance data 0 = 4` (I12); E `druid_near=no` (I12); E `control_druid=yes` (premise: the read sees a druid
  where one stands); E `id: 13236 eff: 0 type: ` from a `.list auras` at her before the slot read (AN2; review 9: the cast itself falls
  before the landing).
- "Fight": back at her, `.gm off` (pull, mark `p`), hold 8 s, `.list auras` at her at p+4 (GM read), `.damage` to under 50 % (one hit
  of 2300 from 4178, mark `h50`), hold 18 s, kill (gated `.damage`, mark `d`), `.debug instancedata 0`. Checks: E `None can stand
  against the Serpent Lords` within 3 of `p` (AN3); E `id: 8148 eff: 0 type: ` (AN4); E `start 9532 by 3671` within 8 of `p` (AN5); E
  `start 5187 by 3671` within 16 of `h50` (AN6); E `Instance data 0 = 3` (AN8).

**wc-cobrahn** (CO1-CO6, CO8): `.go creature 27380`; the three Deviate Pythons 2.4-2.9 yd from him join the pull (no AI, melee only):
kill them first with GM hits (FALLBACK). Pull (mark `p`), `.debug instancedata 1` at p+2, hold 14 s; gated `.damage` to under 30 %
(4389 HP: one hit 2000, then 400-HP steps, `gated_dmg`), mark `h30`; hold 8 s; `.list auras` at him at h30+3; kill, `.debug
instancedata 1`. Checks: CO1 `You will never wake the dreamer` within 3 of `p`; CO2 `Instance data 1 = 1`; CO3 `start 9532 by 3669`
within 6 of `p`; CO4 `start 8040 by 3669` 9..15 s after `p` (window `p`+9 to `p`+15); CO5 `start 7965 by 3669` within 4 of `h30` and
`id: 7965 eff: 0 type: `; CO6 `start 17330 by 3669` within 6 of `h30`, F `start 9532 by 3669` from h30+3 to the kill; CO8 `Instance data
1 = 3`.

**wc-pythas** (PY1-PY5, PY7): `.go creature 87107` (the Druid of the Fang 87108 6 yd off joins: GM kill first, FALLBACK). Pull `p`,
`.debug instancedata 2` at p+2, hold 12 s, `.damage 2700` (5110 -> 47 %, mark `h50`), hold 10 s, kill. Checks: PY1 `The coils of death
will crush you` within 3; PY2 `Instance data 2 = 1`; PY3 `start 8147 by 3670` window p+5..p+10; PY4 `start 9532 by 3670` within 6 of `p`;
PY5 `start 5187 by 3670` within 8 of `h50`; PY7 `Instance data 2 = 3`.

**wc-serpentis** (SE1-SE4, SE6): `.go creature 38148`. Pull `p`, `.debug instancedata 3`, hold 8 s, `.damage 2400` (4289 -> 44 %, `h50`),
hold 10 s, kill. Checks: SE1 `I am the serpent king` within 3; SE2 `Instance data 3 = 1`; SE3 `start 9532 by 3673` within 6; SE4 `start
6778 by 3673` within 8 of `h50`; SE6 `Instance data 3 = 3`.

**wc-mutanus** (MU1, MU2, MU5): unbind, `.go xyz 142.7 254.0 -102.2 43` (Position[3], FALLBACK), `.npc summon 3654`, `gm_pick`, Lua
`mutanus=summoned` (the Halmgar precedent: a TemporarySummon runs the template's AI), `.gm off` (pull, mark `p`), `.debug instancedata 5`
at p+2, hold 24 s, kill (gated `.damage`), `.debug instancedata 5`. Checks: MU1 `Instance data 5 = 1`; MU2 `start 8150 by 3654` window
p+6..p+12 and a second one 9..14 s after the first; MU5 `hp- 3654 0/`, `Instance data 5 = 3`. Not read here: the nightmare despawn his
death starts (wc-nightmare).

**wc-skum** (SK1, SK2): `.go creature 87131`; pull `p`, hold 12 s; gated `.damage` to under 15 % (6944 HP: 5000, then 400-HP steps),
mark `h15`, hold 6 s, kill. Checks: SK1 `start 6254 by 3674` within 10 of `p`, min 2 before `h15`; SK2 `attempts to run away in fear`
within 4 of `h15`.

**wc-verdan** (VE1): `.go creature 33974`; pull `p` (One in melee: the 0-8 yd range), hold 34 s, kill. Checks: `start 8142 by 5775`
within 18 of `p`, min 2 within 34.

**wc-vangros** (VA1, VA2): `.go creature 2582951`; the pack within 17 yd (a Dreadfang, a Venomwing, two Crocolisks) dies to GM hits
first (FALLBACK); pull `p`, hold 20 s, kill. Checks: VA1 `start 21055 by 61965` within 4 of `p`, min 2 within 14; VA2 `start 18670 by
61965` window p+3..p+7.

**wc-zandara** (ZA1-ZA4): `.go creature 2582954`; the Kolkar Explorer (11.7 yd) and Truthseeker (19.6 yd) die to GM hits first; pull
`p`, hold 16 s, kill (mark `d`). Checks: ZA1 `This is our birthright` within 3 of `p`; ZA2 `start 15659 by 61968` within 4 of `p`, min 2
within 14; ZA3 `start 6982 by 61968` window p+3..p+7; ZA4 `never learn the secrets` within 3 of `d`.

## 6. Open SELECTs (the lab, read-only)

1. `conditions` 1000, 3704, 3678, 10043034, 116-type rows of 43026 (`type`, `value1-4`, `flags`): 1000 inside 10043022 is read here as
   "Serpentis alive"; I3 rests on it.
2. `creature_template` 3653, 3669, 3670, 3671, 3673, 3674, 5775, 5912, 3654, 3678, 3679, 3640, 61965, 61968: `health_max`, `ai_name`,
   `script_name`, `spell_list_id`, `flags_extra` on i1/i2/i3/w1 (the HP above is the 20260510092659 refresh; the gated damage rests on it).
3. `pool_creature` / `pool_template` 10004 (Anacondra, four spots, max 1) and any pool on 3640, 61965, 61968, 5912, 3840 1177981 / 26252 /
   18687 / 27350 (the paired druids must not be pooled).
4. `creature_ai_events` / `creature_ai_scripts` 366901-366908, 367001-367004, 367101-367105, 367301-367304, 367401-367402, 577501,
   1720974-1720976, 2200062-2200063 on the lab worlds (incl. the as_rows steps on i3/w1).
5. `gossip_menu` 201 / 202, `gossip_menu_option` 201 / 202, `npc_text` 698 / 699, `gossip_scripts` 202 (the text and option strings the
   wc-offer Lua reads).
6. `creature` 18675 `movement_type`; `script_waypoint` 3678 vs `creature_movement_template` 3678 (point count, last point).
7. `gameobject` 18926 position and `spawntimesecs`; `gameobject_spawn_state` 18926; `map_player_script` map 43 (i3/w1).
8. `creature_template` 5912 `spell_id1-4` and any `creature_spells` for 5912 (FD1: the classic dragon cast Sleep and Arcane Explosion).
9. `script_texts` -1614998..-1614982 on i1/i2 (the C++ lines the cards match against the rows' broadcast 367901-367917).

### 6.1 Answers (the lab, i2 and i3, 2026-11-01; the port notes)

Folded in by the card builder (the cards are sized from them). The two worlds answered alike unless said.

1. **Resolved.** Condition 1000 is type 46 (IS_ALIVE) with flags 2: I3 rests on "Serpentis alive", as read. 3678 is type 34 (instance
   data 4 = 4); 3704 is type 34 (data 2 = 3); 10043034 (i3) is an AND of 230130 and 43033. 43026 is one row, type -1 (AND) of 116 / 43012 /
   43025 (no type-116 row of its own); wc-rows D2 replaces it by 43044 for the despawn.
2. **Resolved.** Every HP, `ai_name`, `script_name`, `spell_list_id` and `flags_extra` value matches section 1.1 (3654 flags_extra 2097152,
   3678 1048577, 3679 1048578, 61965 2048; 3674 spell_id1 6254, 5775 spell_id1 8142); the gated damage in the cards rests on these.
3. **Resolved.** Pool 10004 holds exactly Anacondra's four spawns (27366, 1177978, 1177979, 1177980); there is no other pool on 3640,
   61965, 61968, 5912 or the four paired Druids (1177981, 26252, 18687, 27350).
4. **Resolved.** The EventAI and script rows are identical on i2 and i3 (the as_rows steps included); 367104 is a one-shot, as read.
5. **Resolved (strings open).** `gossip_menu` 201 holds (698, cond 201) and (699, cond 3678), menu 202 holds 699; the option "Let the event
   begin!" (action_script 202, cond 3678) is on 201 and 202; npc_text 698 / 699 point at broadcast 2660 / 2661; `gossip_scripts` 202 is
   command 85. **Still open:** the strings of broadcast_text 2660 / 2661 (the cards match `Fanglords, have been slain` and `Fanglords are
   dead` from the old a36k4 reads). wc-rows D1 deletes the 201 rows (699 and option 0) and sets menu 202 at the offer.
6. **Resolved.** The Disciple (guid 18675) has `movement_type` 0; `script_waypoint` 3678 has 32 points (last 114.6 236.9 -96); `creature_movement_template`
   3678 has 32 rows on i3 and none on i2.
7. **Resolved.** The chest 18926 (type 180055) stands at -105.449 166.904 -78.99 on both worlds; its `gameobject_spawn_state` row (cond 43027)
   and the `map_player_script` 367853 (cond 43028) are present on both.
8. **Resolved.** 5912 has no spell ids and no `creature_spells`: FD1 stays U (no mechanic).
9. **Resolved.** The script_texts -1614998..-1614982 are present on both worlds.

**Wc-rows D1-D4 (trt da18e76b) and this sheet.** The package's four fixes change what the rows world does, not what the cards expect:
its D1 retires this sheet's D3 and the I8 menu note (rows now set menu 202 like the C++; the client still sees only text and option), its
D2 widens D5's reach (a second search from GO 35611, the filter 43044) and wc-nightmare reads it with a far Druid, its D3 changes D9 and
D12 (the summons walk to 4 yd of him and attack; they despawn with him), and its D4 moves WP26's resume to 3 s. The cards read the C++
behaviour on both worlds; the package's Undecided points are in the card headers where a card touches them.

**First-run questions the answers do not settle:** the wire form of `move <entry> walk to` for an escort or summon (wc-disciple D3 / D4
clauses), whether trt's object click on a missing or invisible chest errors (wc-dmf-chest), and whether `aura+` / `Immune` wire lines read as in
the old a36 card (wc-ectoplasm).

## 7. Notes for the first runs (guesses, said)

- The escort card reads "seen <entry> hp" for summons; the attack-start tag on a creature victim (`attack start by 3636 on ...`) is not
  used: the creature form of that tag is unproven.
- `.npc info`'s faction line wording is from a44 (its Krok 1 read faction 250 and npcFlags 0); copy a44's clause strings.
- wc-dmf-chest's object click on a hidden C++ chest: if trt sends the use by guid and the server accepts an invisible object, the
  "without" forbid goes red on the C++ world only; then I9a stays the shot and the forbid goes.
- wc-nightmare: TargetByName may pick a far unit of the name; the "alive" read needs `CheckInteractDistance('target', 4)` (28 yd), so a far
  survivor reads `none` (a false green the "Before" premise cannot catch); the read spots are the pack around 38117 only.
- The lords' castTarget 5 Sleeps live in `creature_spells`, not EventAI: no "FindScriptTargets" console line is expected from them (the
  type-5 EventAI line of 505601 is silenced in d6 0bb1ff29b).
- wc-cobrahn's Druid's Slumber 8040 lands on One (castTarget 4 includes the top); under god mode One still sleeps: the step's later
  `.damage` lines are GM commands and need no movement.

## 8. Coverage check (Opus, 2026-11-01)

Board task WC1 box 1. An independent inventory of map 43 from the base dump and its updates: every `creature` entry with a
script name, an EventAI, a spell list or a pool; every `gameobject` entry with a type, script or spawn state; `areatrigger_template`,
`areatrigger_teleport`, `scripted_areatrigger`, `areatrigger_involvedrelation`; `map_template`; against the module C++ and both d6
as_rows files at 0bb1ff29b.

### 8.1 Every row to its card

| Rows | Card |
|---|---|
| I1-I4 | wc-warning |
| I5-I8 | wc-offer |
| I9a, I9b | wc-dmf-chest |
| I10 | wc-nightmare |
| I12 | wc-anacondra |
| I11, I13 | none (U) |
| EC1-EC7 | wc-ectoplasm |
| EC8 | none (U) |
| N1-N25 | wc-disciple |
| N26-N29 | none (U) |
| MU1, MU2, MU5 | wc-mutanus |
| MU3, MU4, MU6 | none (U) |
| CO1-CO6, CO8 | wc-cobrahn |
| CO7, CO9 | none (U) |
| PY1-PY5, PY7 | wc-pythas |
| PY6, PY8 | none (U) |
| AN1-AN6, AN8 | wc-anacondra |
| AN7, AN9 | none (U) |
| SE1-SE4, SE6 | wc-serpentis |
| SE5, SE7 | none (U) |
| SK1, SK2 | wc-skum |
| VE1 | wc-verdan |
| VA1, VA2 | wc-vangros |
| ZA1-ZA4 | wc-zandara |
| KR1, FD1 | none (U, no mechanic) |
| T1-T13, X1-X4 | none (trash, objects and areatriggers: the same rows on both worlds; section 1.11) |

**Built (2026-11-01, branch `tc/wc-cards`, generator `wc_cards.py`).** All 15 cards of section 5 are written, one folder each, and pass
`lint-cards` and `play --dry`. The five old cards (a36, a36k4, a44, a44c, ar23) are removed. Spec points not followed, with the reason:

- `card_text` and the headers are English, not Czech: the RFK and BFD cards and the repo rule (repo prose is English) were followed.
- Every boss card (lords, Mutanus, Skum, Verdan, Vangros, Zandara) reads `.npc aiinfo` at Setup although section 5.1 asks for a world proof only
  at the Disciple and the Ectoplasm: the `lab` precondition that `lint-cards` requires is judged on that reply (mark `ai`). Mutanus reads it at
  the Disciple, before the summon. No boss clause depends on the answer.
- wc-warning, wc-offer: the kill-and-wait windows are `within 14 / 20 / 25` of a mark set before the kill loop, not the section's `within 8 / 10`,
  because the GM kill loop and its hold run before the line is heard; every forbid window has a `.gps` inside.
- wc-dmf-chest, wc-disciple: `TargetUnit('player')` selects One before `.quest remove`, `.quest complete`, `.additem` and `.levelup`
  (`ClearTarget()` is client-only; section 5.1's "nothing selected" would leave the old server selection).
- wc-disciple: no `.bot summon Two` (party of One); N1 reads the faction and flags lines, not the first move on the wire; N5 counts
  `seen 3636 hp` (section 7); the setup sweeps the path at a44's 11 spots with `.aoedamage 50000 50`, the waves die to `.aoedamage 50000 35`; the
  Ritual adds wc-rows D3 (`move 5762 walk to`, `move 5763 walk to`) and the Chamber wc-rows D4 (no move in the first 2.4 s after the WP26 line,
  one within 7 s); the wire form of those moves is unproven. N26-N29 and the flight speed, the aggro pause, the re-sent summon are not played.
- wc-nightmare: the `post Snake=` read is dropped; a far Druid of the Fang (guid 38139, 546 yd from Mutanus's spot) is added for wc-rows D2.
- wc-cobrahn, wc-pythas, wc-serpentis, wc-skum: the HP steps use a plain `.damage` followed by `hp_to` loops with a mark at the crossing poll
  (the BFD gate lesson) instead of `gated_dmg`; the amounts are the section's (2550, 2700, 2400, 5450). CO5's aura read is taken after `h30`.
- wc-anacondra: Setup carries the pooled landing; the Idle step also hops to the next spawn's Druid as the control and back.
- Open at the first run: the clauses that rest on unproven wire forms (section 7 and 6.1 above; the review's list is 9.1).

### 8.2 Verdict per card

| Card | Verdict |
|---|---|
| a36 | remove: a two-mode card (module unload/load inside it); rows-only slot 6/7 reads (D14) and a rows-only chest read (D6) |
| a36k4 | remove: module unload inside the card; its gossip read moves to wc-offer, the start to wc-disciple |
| a44 | remove: a rows-world twin with a bot; replaced by wc-disciple (one file, both worlds, One alone) |
| a44c | remove: the C++ twin of a44 |
| ar23 | remove: a C++-only copy of the offer and the escort; its second "Attacked!" (N6) and the viper wait (N11) carried into wc-disciple |
| wc-warning, wc-offer, wc-disciple, wc-dmf-chest, wc-ectoplasm | new (rewrites of the old cards' mechanics under the one-card rule) |
| wc-nightmare, wc-anacondra, wc-cobrahn, wc-pythas, wc-serpentis, wc-mutanus, wc-skum, wc-verdan, wc-vangros, wc-zandara | new (no old card covered them) |

Obsolete in trt with the five: `Claude outputs/karty/test/a36.toml`, `a36k4.toml`, `a44.toml`, `a44c.toml`, `ar23.toml`, `wailing_caverns_disciple_split.py`.

### 8.3 Facts the check corrected

- Anacondra's druid (I12) is per spot: each of her four spots has its own Druid of the Fang within 3.5 yd (1177981, 26252, 18687, 27350);
  the next druid is 11.8 yd or more away. No old card read I12.
- The C++ chest is spawned and hidden, the rows chest is not spawned: a36 Krok 6's `.gobject info` read was a rows-only read (D6).
- `.debug instancedata 6` / `7` answer 0 on a C++ world (D14): a36's "slot 6 = 0" premise was vacuous there and its "slot 6 = 1" check
  red there.
- Healing Touch's castTarget 15 with `targetParam2` 0 means "more than 50 % missing" (`ScriptMgr.cpp:4179-4183`): a lord heals only
  under 50 %.
- The Disciple's Sleep is not U: his attackers are the summons, two raptors give him a position-1 target (N7).
- The nightmare despawn takes every trash unit of the map, not only the ritual's adds (I10); Kresh and the critters stay.

### 8.4 Rows defects

Round 1 (2026-11-01): D16, a rows defect for the wc-rows package (367820-367822 lack a summoner-alive guard; console noise on the
failure path only). A base-data defect outside the parity, the same on every world: Vangros 61965 has flags_extra 2048
(NO_THREAT_LIST) and his list 180303 casts Crush Armor 21055 at castTarget 4 (TARGET_T_HOSTILE_RANDOM, which needs a threat list),
so VA1 never casts on any world (round 1: no `21055` on i1-i3, w1, w2); the fix is data (castTarget 1, the victim, or the flag
dropped), not wc-rows; wc-vangros VA1 stays red until then. Before round 1: none found against the C++ read here. Open, not defects: condition 1000 (I3, open SELECT 1); D5 (corpses), D7 (failure by group), D8
(pause), D9 (approach), D10 (Sleep target), D11 (potion), D12 (summons at death), D13 (flight) are rows limits the header of
`wailing_caverns_disciple_as_rows.sql` names or the C++ has more than the rows; each is U or a timing the cards' windows hold.

### 8.5 Rules carried in from the BFD and RFK reviews

Written before the cards were built: the lessons of BFD 9.1 and RFK 9.1 that this spec already applies, so the builder does not meet
them again. Where each lesson lands in Wailing Caverns:

| Lesson (source) | In this spec |
|---|---|
| a card tests only its own mechanic (BFD 9.1, RFK review) | every card's checks cite its own rows; the lords' deaths in wc-offer and wc-disciple are setup, read only as premises; wc-mutanus does not read the despawn |
| a rows premise per mode, accepting either world's line (RFK 9.1: `PetEventAI` beside `CreatureEventAI`) | the Disciple and Ectoplasm world proofs: `any = ["CreatureEventAI"]` beside the C++ class |
| NPC auras by GM `.list auras`, the form `id: <spell> eff: 0 type: ` (RFK 9.1: the client's UnitBuff on an NPC returns nothing) | EC1-EC7, CO5, AN4, N3 (on One: a44 found UnitBuff empty there too) |
| pool-spawned NPCs made deterministic (RFK Halmgar pool 4702; BFD Lorgus pool 12902) | Anacondra pool 10004: the four-spot landing with `anacondra=<guid>`, and the paired druid from that guid; no other WC boss is pooled (open SELECT 3) |
| the type-5 EventAI console line (RFK 442203, BFD 483203) | the WC one, 505601 (Deviate Dreadfang), is silenced in d6 0bb1ff29b; the lords' and Mutanus's castTarget 5 spells are spell lists (no console line, section 7); the rows Disciple's Sleep is target_type 4 |
| a forbid's window holds a chat line (RFK 9.1, H3) | every chat forbid in 5.1 has a `.gps` inside it |
| windows bounded by marks, not long `within`s (RFK 9.1, Willix) | wc-disciple's checks run between the marks of the lines it follows |
| click units by spawn guid, not by name (RFK 9.1, keepers) | the Disciple `{ click = 18675 }`; the chest `{ click = 18926 }` object |
| a Lua `.damage` hits the old selection (a44, i1/i2-20261019-172457) | every kill is an `until` on `UnitName('target')` first; the escort's adds die to `.aoedamage`, never a pick |
| GM gets no threat: an NPC hit under GM evades (a36-20261004-042123) | wc-ectoplasm casts with GM off and god on |

## 9. Review (Opus, 2026-11-01)

The 15 cards from `wc_cards.py` (head 97b1914c4) read against `agent-wiki/gaps-checklist.md`, sections 1.12, 5.1, 6.1 and 8.1, the
rows at d6 bfe6e5d2b and `modules/mod-wailing-caverns`. Every fix is in the generator; the cards are regenerated, `lint-cards` is clean
and `play --dry` is ok for all 15. None is dropped: each measures its own rows and reads the same clauses on both worlds.

| Card | Verdict | Why |
|---|---|---|
| wc-warning | kept | I1-I4 as a36 read them green; the same clauses on both worlds |
| wc-offer | fixed | I7 was red on both worlds by the card: the gossip read cut the text at 400 characters, and broadcast 2660 names the Fanglords at 433-459 (of 500); the read now prints the first 200 and the last 240 characters, line breaks as spaces |
| wc-nightmare | kept | the near reads and the far Druid 38139 (D2) measure I10 alone |
| wc-dmf-chest | fixed | the "without" click could never run: trt's object click stops the run on an object that is not streamed (the C++ chest is hidden, the rows chest unspawned); I9a and I9b now read the wire `go+ 180055` with One GM-off before each entry (a GM is sent hidden objects); the click moves to its own last step "Open"; the `.gm on` before the second entry is gone |
| wc-ectoplasm | kept | header only: `aura+ 3640 7940`, `spell 116 by player Immune on 3640` and `aura- 3640 7940` are the forms a36 read green, not first-run; the rows 10 s (364050) sits in EC6's 8-14 s |
| wc-disciple | fixed | N5-N8 read from `w7` (the mark after the WP7 line), not from the step start: the swept trash Ravagers (26223 stands on the summon point) leave corpses that are seen again on the walk; N5 adds `attack start by 3636 on 3678`; D4's forbid reads 1-1.9 s after the line (the turn to Naralex, SetFacingTo / TURN_TO, is itself a move line at 0 s; the C++ unpauses at 2 s) and the move 2-7 s; D3 reads the walk only (the `run to` alternatives are gone) |
| wc-anacondra | fixed | AN2 read `start 13236` within 8 s of the slot read: base 367102 casts with flag 32 (only when the aura is missing) and 13236 has no end, so the cast falls before the landing; now `.list auras` at her out of combat, `id: 13236 eff: 0 type: ` |
| wc-cobrahn | fixed | the one `.damage 2550` after 14 s of melee could cross 30 % before `g40` (CO5's forbid red, its expect blind); now gated steps (500 to under 45 %, 300 to under 40 % `g40`, 350 to under 30 %), with 3 points left for One's melee |
| wc-pythas | kept | `h50` falls before the hit; the heal (castTarget 15) is read from it |
| wc-serpentis | kept | as wc-pythas |
| wc-mutanus | kept | the summoned Mutanus runs the same template EventAI on both worlds; MU1, MU2 and MU5 only |
| wc-skum | fixed | as wc-cobrahn: the one `.damage 5450` could cross 15 % before `g20`; now gated steps (2200 to under 50 %, 450 to under 25 % `g25`, 250 to under 15 %), the flight read from `g25` within 16 |
| wc-verdan | kept | VE1 with One in melee (the rule's 0-8 yd range) |
| wc-vangros | fixed | the premise was any `hp- ` (decoration); now the pack's deaths: `hp- 5056 0/`, `5756` or `5053` |
| wc-zandara | fixed | as wc-vangros: `hp- 61967 0/` or `hp- 61966 0/` |

### 9.1 Only a run can tell

- wc-disciple N5: `attack start by 3636 on 3678`, the creature-victim form of the attack start (the naming is the same `who()`, the
  form is unread so far).
- wc-disciple D4: that the 2-7 s move line is the walk on and not a late facing line.
- wc-disciple D3: that a Moccasin's and a Nightmare Ectoplasm's first walk falls within 4 s of its sighting (the walk form itself is
  proven, Chromaggus b292c4).
- wc-dmf-chest: that the C++ `SetVisible(false)` keeps `go+ 180055` off the wire for a GM-off player, and that `OnPlayerEnter`'s
  `SetVisible(true)` sends it within 14 s of the port.
- wc-anacondra AN2: that her 13236 (an aura-4 dummy with no end) shows in `.list auras` as `eff: 0`.
- Pythas, Serpentis, Anacondra: One's melee could cross 50 % before `h50` at a high level (the heal then falls before its window).
- Not read: a SELECT on the local DB (13236 on a live spawn) was refused by the tool classifier; the spell facts above are from the
  base dump.

### 9.2 Round 1 fixes (Opus, 2026-11-01; runs i1-i3 20261101-1445, w1/w2 20261101-144948)

One line per card: the cause from the run, the fix in `wc_cards.py`. No clause was loosened.

- wc-pythas PY5: not a skipped threshold; he cast five Lightning Bolts and two Thunderclaps in the 12 s hold, was out of mana at the
  47 % hit and went to melee, so Healing Touch (110 mana) never came. Fix: the hit 2 s after the slot read (hold 12 -> 2).
- wc-anacondra I12: the Druid reads ran with GM on and a GM is sent despawned creatures, so the 'yes'/'no' reads meant nothing; the
  paired Druid had gone server-side (i2 0x48ff, i3 0x6ad6 `gone` 2 s after `.gm off`). Fix: the GM-on Lua reads and the control are
  dropped; the Fight reads `gone 3840` for one of the four paired guids within 8 s of `.gm off`, and one such line only.
- wc-nightmare Before: setup's `.go creature 38117` followed the wandering Ectoplasm's live spot (-180.1 55.8 -46.2), One fell under
  the floor and was ported out to the Barrens 9 s later (w1, w2): the reads ran outside. Fix: both pack hops `.go xyz -206.6 58.7
  -49.4 43`, the spawn spot.
- wc-ectoplasm EC1, EC5: the aura read at +1.5 s came before the Frostbolt landed (+1.7 s, the bolt flies); EC5's 3 s no-damage
  window on i2 caught the Fireball's own damage (a card window, not the C++). Fix: aura read at +3.5 s, second bolt +5 s, fire +8 s
  (lands inside the immunity), EC5's window ends at the fire hit.
- wc-vangros premise, VA1: the pack within 17 yd is spawned dead (all at hp 0 on entry), so the GM kills had nothing to kill. Fix: no
  kills; the premise reads the Dreadfang's corpse on entry. VA1 is the base-data defect in 8.4 (castTarget 4 with NO_THREAT_LIST):
  kept as it is, red on every world until the data is fixed.
- wc-skum SK2: the no-flight chat forbid had no chat line in its window (cannot judge). Fix: a `.gps` between the 50 % and 25 % steps.
- wc-disciple N13, N14, `mu`: the card's own windows; `within 100/110` on the waypoint lines held each step to its end, so One stood
  idle 84-87 s in the Chamber, the ritual began, the Moccasins killed the unguarded Disciple and the Ritual step started after the
  yell (both worlds). The slot difference (rows 4, C++ 1) is the failure path's known re-offer (card header), not a new defect. Fix:
  those lines are read between the step's start and the follow loop's mark (before w7, w15, pu, w26, w30).
- wc-dmf-chest: w1 Open: the chest has lock 93, the click casts Opening (6477, 5 s) and the window was read at 3 s. w2: both GM-off
  entries were refused, TRANSFER_ABORT 3 (5 new instances an hour per account; a GM is exempt but counted). Fix: the read at 8 s
  with a premise on the Opening's hit; the quest entries re-enter the Setup's instance (out, no unbind), the quest removed before
  the Setup's entry.
- Console, script 367820 (rows only, w1 14:58:28): D16, a rows defect (no summoner-alive guard), on the failure path only; harmless
  to play, so no card's forbid_err allows it: with the windows fixed the Disciple is not left to die.
- Needs a live first run: all eight cards above; above all the anacondra `gone` read, the ectoplasm timing, the whole escort and
  the chest's re-entries.

### 9.3 Round 2 fixes (trt, 2026-11-01; runs w1/w2 20261101-152633 and -154119, i3 -152655, i1/i2 -152658)

Green on both twins in round 2: wc-anacondra, wc-nightmare, wc-ectoplasm, wc-dmf-chest; wc-skum green on i3. The w1 console line for 367820 did not show.

- wc-disciple: N22-N25 could not be judged because their anchor `AWAKE, AT LAST` was searched in the wire log, but the yell is in chat only. The awakening itself works on both twins. Fix: anchor_log = "chat" on every clause anchored on that yell (N21 already read it from chat).
- wc-pythas: PY3 Thunderclap came 10.4 s after the aggro, right after the 5187 heal, and the window ended at +10.0. Fix: the window is +5 to +12 s, which allows for the heal's cast delay.
- wc-vangros: VA1 stays red until wc-rows-2 (WC2, VA1 castTarget 4 -> 1) is applied; nothing else red.

### 9.4 SK2 from the wire (trt, 2026-11-01; owner via the reviewer, handoff trt-wc-skum-sk2-and-q1)

- wc-skum: on i2-20261101-144509 (round 1 card) SK2's chat forbid could not be judged because the chat had no line between s1 and g25. The wire shows the flee as `move 3674 run to` plus `target 3674 -> none` within 0.1 s, and neither appears before the flee in the i2 or i3 run. SK2 now forbids `target 3674 -> none` from s1 to g25, and expects it and `move 3674 run to` between g25 and kl. The chat emote expect stays, and so does the `.gps`.

## Mechanic count

118 rows: M 91 (of which 11 are trash or areatrigger rows without a card, T1-T5, T7-T10, T12, X1; N12, N23, N25 also have an E
part), E 1 (I9a), U 26. 15 cards (5 old removed).
