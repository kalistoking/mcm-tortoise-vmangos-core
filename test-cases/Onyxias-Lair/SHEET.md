# Onyxia's Lair (map 249): the audit sheet

Opus 5.5, 2026-11-24 (board ON1, EPIC15.1). Same structure as `test-cases/Lord-Kazzak/SHEET.md` and
`test-cases/Blackrock-Spire/SHEET.md`. The rule: a raid is covered by its module, every boss, scripted NPC and object; measure
the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong).
Row ids (OW3, T2, X8 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of 1.18.

It covers the whole module `modules/mod-onyxias-lair` (four `AddSC`, `ld:22-25`): **Onyxia 10184** (`boss_onyxia`, three phases,
whelps, Deep Breath, the leash and pull-backs), **Cindarion 50143** (the drake that circles above her and lands at her phase 2),
**Broodcommander Axelus 49018** (`broodcommander_axelus`, his Warders 40068 and the Searing Chains spell scripts), the whelp AI 11262
(`npc_onyxian_whelp`) and the instance script `instance_onyxia_lair` (slot 0, the egg spawner). The rest of the raid is data:
the Onyxian Warders 12129 (a spell list), the Onyxian Hatchers 50144 (a spell list, summoned by her), the Inciters 49016 and
Flamespawns 49017 (no spells), 95 Onyxia Eggs 176511 and 51 Lava Fissures, and the Roar-driven eruption.

The rows today (`ra`, `ro`) copy Onyxia's three phases, the whelps, the leash and pull-backs and slot 0. They lack Thrash,
the Hatchers, Cindarion, Axelus and his Warders, the egg whelps and the timer re-arm at her landing (1.18). No timer of the
module calls `LabScaled` (the lab timer scale, `TW_LAB_TESTS`), so every card here runs on the real clock: **lab = false**.

## Sources

All C++ and SQL at **fork/1181dev 0cc988a3a** (`<wow>\source\tortoise-wow_AIBot\tortoise-wow`, read by `git show`; the seven
commits after 883deb7a6 touch neither the module nor these rows). Abbreviations:

| Tag | File | Lines |
|---|---|---|
| `bo` | `modules/mod-onyxias-lair/src/boss_onyxia.cpp` | 1213 |
| `ba` | `modules/mod-onyxias-lair/src/boss_axelus.cpp` | 529 |
| `in` | `modules/mod-onyxias-lair/src/instance_onyxia_lair.cpp` | 81 |
| `ih` | `modules/mod-onyxias-lair/src/instance_onyxia_lair.h` | 11 |
| `wh` | `modules/mod-onyxias-lair/src/onyxian_whelp.cpp` | 51 |
| `ld` | `modules/mod-onyxias-lair/src/mod_onyxias_lair_loader.cpp` | 27 |
| `rd` | `modules/mod-onyxias-lair/README.md` | 34 |
| `cf` | `modules/mod-onyxias-lair/conf/mod-onyxias-lair.conf.dist` | 12 |
| `ra` | `sql/d6/onyxias_lair_as_rows.sql` (the whelp, slot 0) | 32 |
| `rr` | `sql/d6/onyxias_lair_restore.sql` | 7 |
| `ro` | `sql/d6/onyxias_lair_onyxia_as_rows.sql` (Onyxia) | 351 |
| `rq` | `sql/d6/onyxias_lair_onyxia_restore.sql` | 18 |
| `u05` | `sql/database_updates/world/20260510092659_world.sql` | |
| `u0508` | `sql/database_updates/world/20260508192404_world.sql` | |
| `u0517` | `sql/database_updates/world/20260517045535_world.sql` | |
| `u10` | `sql/database_updates/world/20261020084359_world.sql` | 6 |
| `u11` | `sql/database_updates/world/20261108142635_world.sql` | 410 |
| `b:<t>` | `sql/base/tw_world_<t>.sql` | |
| core | `src/game/...` (named in full where cited) | |

Docs read: `docs/b265-onyxia-p2-melee.md` (fork, the P2 melee and its card ideas `:58-64`), trt `docs/b268` (the double
lift-off, fixed by `u10:5`) and trt `docs/b269` (the home facing is client-side). Old cards: `test-cases/Onyxias-Lair/Onyxia/`
(section 2). Gaps checklist: `agent-wiki/gaps-checklist.md`.

## 1. Inventory

### 1.1 Units, objects, texts (map 249)

| Entry | Name | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|
| 10184 | Onyxia | guid 47572 at 0.70 -211.97 -86.08, respawn 604800 (`b:creature:59`), stand state 3 (`b:creature_addon:45`) | `boss_onyxia` (`u05:2243`, `bo:1072-1084`) | EventAI (`ro:22`) |
| 50143 | Cindarion | guid 473281 at -16.17 -191.93 -51.08, mv 2 on 21 points (`u11:127-166`, `u11:65-85`), 26 yd 2D / 44 yd 3D from her | `boss_cindarion` (`u11:341-348`, unit_flags 33554496) | ai '' (`u11:341-348`): default AI, D5 |
| 49018 | Broodcommander Axelus | guid 2593506 at -189.65 -94.28 -67.80 (`u11:127-166`), 224 yd from her | `broodcommander_axelus` (`u11:328-330`, `ba:514`) | ai '': default AI, D17 |
| 40068 | Axelus's Warder | summoned only (`ba:125-141`) | EventAI + spell list 40068 (`u05:677`, `u11:285-286`, `u11:172`) | the same, never summoned |
| 50144 | Onyxian Hatcher | summoned only (`bo:752-753`) | EventAI + spell list 50144 (`u11:351-354`, `u11:172`) | the same, never summoned (D4) |
| 11262 | Onyxian Whelp | summoned only (her P2 / P3, the egg spawner) | `npc_onyxian_whelp` (`u05:2243`, `wh`) | EventAI 1126201 (`ra:12-24`) |
| 12129 | Onyxian Warder | 52048, 52049, 52050, 52052, 52053 (`b:creature:59`); 2593522, 2593524, 2593525 (`u11:127-166`) | spell list 121290 (`u05:2243`, `b:creature_spells:127`) | the same |
| 49016 | Inciter | 8 (`u11:127-166`) | EventAI, no events, no spell list (`u05:677`, `u11:289-300`) | the same |
| 49017 | Flamespawn | 5 (`u11:127-166`) | EventAI, no events, no spell list (`u05:677`, `u11:303-314`) | the same |
| 176511 | Onyxia Egg | 95, guids 317774-317962, respawn 25 s, the two side caves (`b:gameobject:58-60`) | trap: spell 17647, charges 1, start delay 10 (`b:gameobject_template:72-73`) | the same |
| 176510 | Onyxia Spawner | summoned by 17647 (type 5) | `in:55-63` casts 17646 (summons 11262) | no hook (D16) |
| 176513-176515, 176809-176842, 176908-176922 | Lava Fissures (51) | respawn 180 (`b:gameobject:58-60`) | trap 17731 Eruption, cooldown 10; activated by Bellowing Roar (`b:spell_script_target:42`) | the same |
| 177984, 177985 | lava traps | guids 82053, 82054 (`b:gameobject:58-60`) | type 6 with no spell; declared, unused (`bo:90-91`) | the same |
| 2002565 | portal | guid 5026239 at 32.45 -49.55 -2.24 (`u11:360`, template `u0508`) | data | the same |

All `u11` spawns respawn 86400. Texts: -1249000..-1249004 (`b:script_texts:52`; emote 0 for -1249002/-1249003 by `u10:5`),
Cindarion 5014301-5014304 and Axelus 4901801-4901806 (`u11:5-32`), the rows' broadcast rows `ro:37-45`. No
`creature_ai_events` exist for 10184 (outside `ro`), 11262 (outside `ra`), 12129, 40068, 49016, 49017, 49018, 50143, 50144
in base, `u05` or `u11` (6.1 confirms per world).

### 1.2 The way in

Area trigger 2848 to 30.89 -54.08 -5.03 (`b:areatrigger_teleport:48`); `map_template` 249: raid, 40 players, 5-day reset,
`instance_onyxia_lair` (`b:map_template:49`). No doors. The cards enter as a47 does: `.instance unbind 249` from Dustwallow,
then `.go creature` / `.go xyz` into a fresh lair (a fallback for the portal and the walk, said in each card).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader: "registered" or the disabled line | `ld:16-26` | the disabled path `ld:19` | none: a console log at start | E | n/a | none |
| W2 | which AI the creature runs | `bo:1072-1084`, `ba:510-527` | `ro:22`, `ra:12` | `.npc aiinfo` on the subject (script name vs EventAI), a premise per world | M | n/a | every card |
| W3 | the switch `mod-onyxias-lair.Enable`, default 1 | `cf:12` | n/a | none | E | n/a | none |

### 1.4 Her wake, "OW"

Times from mark `w`, One's first step inside 58 yd of her spawn.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| OW1 | every 1 s the first targetable player within 58 yd is attacked; zone pull | `bo:269-297` | 1018401 `ro:51`, `ro:94-96` | `attack start by 10184 on One` w..w+3 `mn 1`; none before w | M | = | ol-wake |
| OW2 | that player loses his stealth | `bo:289` | every player within 58 yd (`ro:51`, `ro:94-96`) | none: no stealth class in the party | U | D7 | none |
| OW3 | aggro: stands, yells -1249000, zone pull, slot 0 = 1 | `bo:339-351` | 1018402 `ro:52`, `ro:97-102` | the yell w..w+3 `mn 1 mx 1`; `.debug instancedata 0` = 1 | M | = | ol-wake |
| OW4 | aggro: Cindarion within 200 yd attacks if not in combat | `bo:344-346` | none | his target line `target 50143 -> player` w..w+3 `mn 1` (airborne he attacks with melee off: no ATTACKSTART) | M | D5 | ol-cindarion |
| OW5 | aggro: dead Warders 12129 within 200 yd respawn | `bo:353-357` | by guid 52048, 52049, 52050, 52052, 52053 (`ro:103-107`) | the killed 2593522 and 52049 alive again after w | M | D6 | ol-warders |
| OW6 | a player killed: yell -1249001 | `bo:425-428` | 1018403 `ro:53` | the yell within 3 s of One's death `mn 1` | M | = | ol-p1 |

### 1.5 Phase 1, "F"

Times from mark `a`, her attack start on One (OW1). The P1 casts go through `DoCastSpellIfCan` and re-arm on `CAST_OK`.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| F1 | Flame Breath 18435 on the victim, first 10-20 s, then 10-20 s | `bo:186`, `bo:456-465` | 1018410 `ro:60` | `start 18435 by 10184` a+9..a+21.5 `mn 1` | M | = | ol-p1 |
| F2 | Cleave 19983, 2-5 s | `bo:187`, `bo:467-473` | 1018411 `ro:61` | `start 19983` a+1..a+6.5 `mn 1`; `mn 3` in a+1..a+27 (a count, not a gap: a throw, her chase and a breath hold a Cleave up to 9 s, w2-20261125-091355) | M | = | ol-p1 |
| F3 | Tail Sweep 15847 on herself, 5 s, then 3.5 s | `bo:190`, `bo:506-512` | 1018412 `ro:62` | `start 15847` a+4..a+6.5 `mn 1` | M | = | ol-p1 |
| F4 | Wing Buffet 18500 on a victim in melee, first 10-20 s, then 15-30 s | `bo:188`, `bo:475-487` | 1018413 `ro:63` | `start 18500` a+9..a+21.5 `mn 1` | M | = | ol-p1 |
| F5 | Knock Away 19633 on a victim in melee, first 15-25 s, then 15-30 s | `bo:189`, `bo:489-504` | 1018414 `ro:64` | `start 19633` a+14..a+26.5 `mn 1` | M | = | ol-p1 |
| F6 | Thrash 21919 on herself, first 10-15 s, then 10-15 s (5-7 s in P3) | `bo:191`, `bo:514-520` | none | `start 21919 by 10184` a+9..a+16.5 `mn 1` | M | D1 | ol-p1 |
| F7 | The Quel'Serrar blade (quest 7509): Flame Breath 18435's effect 2 triggers 22904 "Heated Blade DND" on herself, which needs spell focus 1223 within 10 yd of her (GO 179561 "Ancient Unfired Sword", placed by item 18489's spell 22905), summons the chest 179562 at it (loot 16592: 18488 Heated Ancient Blade) and despawns 179561 (`spell_script_target` 22904 -> 179561); 18488's spell 22906 on her corpse (`spell_script_target` 22906 type 2 -> 10184) makes 18492 | spell data only (no script) | the same 18435 (1018410 `ro:60`) | after a breath with the blade within 10 yd of her: the chest 179562, its loot 18488, then 18492 from her corpse | M | = | ol-blade (added 2026-11-25, built after the 20 are green) |

### 1.6 The takeoff, "T"

Mark `p2`, the `.damage` push that takes her under 65 %; `t`, her emote 254.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| T1 | under 65 % in P1: Cindarion's descent, yell -1249002, combat movement off, a walk to -57.75 -215.61 -85.09 | `bo:844-849`, `bo:678-694` | 1018415 `ro:65` (HP 64) | the yell p2..p2+3 `mn 1 mx 1`; none before p2 | M | D14 | ol-takeoff |
| T2 | at the departure point: fly, levitate, melee off (one ATTACKSTOP), emote 254 once | `bo:792-800` | 1018416 `ro:66`, 1018501 `ro:188-197`; melee off already at the HP gate (`ro:135`) | `emote 254` `mn 1 mx 1` p2..p2+20; ATTACKSTOP t-1..t+1 `mn 1` | M | D12 (levitate), D28 | ol-takeoff |
| T3 | 1 s later a fly-mode hop to -57.20 -215.59 (`bo:695-703`); 2 s after it (about t+3): Hover 17131, bounding radius 21, combat reach 22, the first move point | `bo:705-717` | 1018501 `ro:188-197` | aura 17131 on her t+1..t+6; none before t | M | = | ol-takeoff |
| T4 | no melee while airborne (`AttackStart` keeps it off) | `bo:228-251`, `bo:798` | 1018501 (melee off) | no ATTACKSTART by 10184 and no melee hit from her t..l (`docs/b265:58-64`) | M | = | ol-takeoff |
| T5 | her target cleared while she moves, breathes or transitions | `bo:822-823` | none (`ro:20` says cannot; COMBAT_HOLD 106 can, D11) | none | E | D11 | none |

### 1.7 The flight, "V"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| V1 | a move every 15-25 s (20-25 s after a breath): clockwise 35 %, counter-clockwise 35 %, breath 30 % | `bo:527-539`, `bo:605-638` | 1018425-1018432 `ro:75-82`, `ro:228-339` (15-25 s from the arrival) | her move lines on the wire: `mn 3` in t..t+90 | M | D9 | ol-flight |
| V2 | Deep Breath: emote -1249004, the cross-room breath spell, a hop at speed 3.0, Heated Ground 22191 + 22197 5 s later | `bo:543-554`, `bo:617-627` | in `ro:228-339` | the emote, then `start 22191` and `start 22197` within 6 s `mn 1` (in a 180 s window: no breath in 9 moves has 4 %) | M | D13 | ol-flight |
| V3 | Fireball 18392 on the victim every 3 s if no move is due within 3.5 s, she is stopped and not breathing; then -100 % threat; the Fireball timer is set to 5 s after each move and 10 s after a breath | `bo:557-573`, `bo:530`, `bo:535` | 1018433 `ro:83`, `ro:155-156` (while hovering only) | `start 18392 by 10184` `mn 3` in t..t+60; none while she moves | M | D10 | ol-flight |
| V4 | the eight hover points, fly mode, the move data | `bo:605-638` and its table | `ro:228-339` | none | E | = | none |

### 1.8 The whelps, "H"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| H1 | the first wave: 16 in pairs every 1 s at the two spots; the first pair at the hover + about 6 s (the 5 s wave timer, then the 1 s whelp timer of Reset), the last at the hover + 13 | `bo:200-201` (Reset), `bo:575-588` | 1018503 `ro:198-213` (delays 5-12 s from the hover step) | `seen 11262` `mn 16 mx 16` in t..t+20, the first near t+9; a `seen` at each spot (y about -254 and -177) | M | D19 | ol-whelps |
| H2 | later waves of 5-7, summoned in pairs (6 or 8), 30 s after a wave ends | `bo:589-602` (the first at the hover + 44 s, then every 33 s or 34 s) | 1018434 `ro:84` (33-34 s from 43 s), `ro:214-227` | a second burst `mn 6 mx 8` in t+45..t+60 | M | D21 | ol-whelps |
| H3 | each whelp: TIMED_OR_CORPSE 300 s, attacks a random target, zone pull | `bo:396-408`, `wh:24-27` | `ro:198-227`, 1126201 `ra:14-24` | `attack start by 11262` within 2 s of its `seen` | M | = | ol-whelps |
| H4 | the whelp is melee only | `wh:29-35` | `ra:12` (no spells) | none | E | = | none |

### 1.9 The landing, "L"

Mark `p3`, the push under 40 % while she hovers; `l`, her emote 293.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | under 40 % in P2, not moving, not breathing | `bo:836-841` | 1018435 `ro:85` (HP 39, hovering) | the yell -1249003 p3..p3+25 `mn 1 mx 1`; none before p3 | M | D14 | ol-landing |
| L2 | threat reset, yell, the landing side by x (< -40: -59.90 -214.88, else -8.86 -212.75), Hover off, bounding 15 / reach 16 | `bo:723-738` | `ro:158-166` | the yell; aura 17131 gone by l+2 | M | = | ol-landing |
| L3 | at the spot: fly off, emote 293 once, Bellowing Roar 18431 at once, the Roar timer 15-30 s | `bo:802-809` | 1018436 `ro:86`, 1018502 `ro:340-344` | `emote 293` `mn 1 mx 1`, none before p3; `start 18431` l..l+2 `mn 1` | M | = | ol-landing |
| L4 | 1 s: a walk in to -8.86 -212.75; 2 s later combat movement, melee and chase | `bo:740-762` | `ro:345-348` | ATTACKSTART by 10184 l..l+6 `mn 1`; none before l; after l her move lines walk or run, none with the fly flag (a47's B270 clause) | M | = | ol-landing |
| L5 | two Hatchers 50144 at -31.45 -257.36 -89.64 and -31.70 -172.12 -89.61, TIMED_OR_CORPSE 300 s | `bo:752-753` | none | `seen 50144` `mn 2` l..l+6 | M | D4 | ol-hatchers |
| L6 | the P1 timers re-armed: FB 10-15, TS 5, Cleave 2-5, WB 10-20, KA 10-20, Thrash 5-7 | `bo:765-770` | none (`ro:20` says rows cannot; SET_EVENT_TIMER 115 can, `CreatureEventAI.cpp:629-650`) | none: only Thrash would tell, and it is D1 | E | D2 | none |

### 1.10 Phase 3, "P"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| P1 | Bellowing Roar every 15-30 s | `bo:642-653`, `bo:809` | 1018437 `ro:87` | `start 18431` gaps 14..31.5 s `mn 2` in l..l+70 | M | = | ol-p3 |
| P2 | the eruption: Roar's effect 2 (86) activates the 51 fissures, which cast 17731 | `b:spell_script_target:42`, `b:gameobject_template:73` | the same data | `spell 17731 by ` within 1 s of the step's first Roar go line `mn 1` (a trap's cast has no start line; 7.3) | M | = | ol-p3 |
| P3 | a single whelp every 1-6 s at one of the two spots, TIMED_OR_CORPSE 120 s | `bo:655-665` | 1018438 `ro:88` (1-10 s), `ro:349-350` | `seen 11262` gaps `mx 7 s` over l+10..l+70 | M | D3 | ol-p3 |
| P4 | the P3 whelp timer is not reset at the landing (it carries P2's value) | `bo:655-665`, `bo:670-776` | the rows timer starts at the phase | none | E | module item 4 | none |
| P5 | Thrash 21919 every 5-7 s in P3 (P1 kit runs on) | `bo:516-517`, `bo:770` | none for Thrash; the P1 events resume with their paused timers (`CreatureEventAI.cpp:2053`) | `start 21919` `mn 3` in l+5..l+30; `start 19983 by 10184` l+3..l+10 `mn 1` (ar11's resume clause); no -1249002 after l | M | D1 | ol-p3 |

### 1.11 Cindarion 50143, "C"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| C1 | at rest: flying, levitating, NOT_SELECTABLE, timers volley 15-18 s, Claw Rend 8 s, FB 8 s, Thrash 12-14 s | `bo:897-913` | none (`u11:341-348` keeps the flag) | `TargetByName` finds no target (unselectable) before p2 | M | D5 | ol-cindarion |
| C2 | his aggro: airborne, yell 5014301, zone pull | `bo:950-956` | none | the yell w..w+3 `mn 1` | M | D5 | ol-cindarion |
| C3 | airborne: only Fireball Volley 33437 every 15-18 s, a 40 % yell 5014302 | `bo:1016-1033` | none | `start 33437 by 50143` w+14..w+19.5 `mn 1` | M | D5 | ol-cindarion |
| C4 | at her P2: descends to -8.86 -212.752 -88.542 at speed 2.5 | `bo:681`, `bo:958-969` | none | his move line after T1's yell `mn 1` | M | D5 | ol-cindarion |
| C5 | landed: ground, selectable, melee, yell 5014303 | `bo:971-991` | none | the yell; `TargetByName` succeeds | M | D5 | ol-cindarion |
| C6 | on the ground: Claw Rend 33438 every 8 s, Flame Breath 33439 every 15-16 s, Thrash 21919 every 12-14 s | `bo:1039-1063` | none | `start 33438` and `start 33439` by 50143 `mn 1` each in g..g+20; `start 21919 by 50143` g+11..g+15.5 `mn 1` | M | D5 | ol-cindarion |
| C7 | Enrage 33446 at 50 % and at 20 % on the ground, not on the killing blow | `bo:993-1009` | none | `start 33446` after each push `mn 1` | M | D5 | ol-cindarion |
| C8 | his death: yell 5014304 | `bo:1011-1014` | none | the yell at his death | M | D5 | ol-cindarion |
| C9 | he sees players only on the ground | `bo:923-927` | none | none | E | D5 | none |
| C10 | her evade: a dead Cindarion respawns, a living one in combat evades | `bo:368-394` | none | `seen 50143` alive after the wipe | M | D5 | ol-wipe |
| C11 | her death: a living Cindarion in combat evades (back to C1, unselectable) | `bo:360-366`, `bo:380-394` | none | his evade line within 3 s of her death | M | D5, module item 6 | ol-death |

### 1.12 The edges, the wipe and the end, "B"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| B1 | leash: every 3.5 s, her x < -95 means evade | `bo:299-311` | 1018407 `ro:57`, `ro:120-121` | her evade within 5 s of One's walk past x -95 | M | = | ol-leash |
| B2 | in the air, not moving: a victim at x < -105 is put at -12.87 -216.63 -88.06 | `bo:313-329` | 1018408 `ro:58`, `ro:122-123` | One's `.gps` x > -20 within 4 s of his walk past -105 | M | = | ol-pullback |
| B3 | on the ground: a victim beyond 90 yd (2D) is put at the same spot | `bo:330-336` | 1018409 `ro:59` (3D, condition 249004) | One's `.gps` within 4 s of his walk past 90 yd | M | D8 | ol-pullback |
| B4 | evade: her whelps within 200 yd despawn; Reset despawns the Hatchers and writes slot 0 = 0 | `bo:368-378`, `bo:179`, `bo:213` | 1018405 `ro:55`, `ro:110-118` | no `seen 11262` / 50144 after e+3; `.debug instancedata 0` = 0 | M | = (Hatchers D4) | ol-wipe |
| B5 | home: asleep again at the spawn facing 3.20 (`b:creature:59`); what the client draws is its own (trt `docs/b269`) | Reset `bo:177-226` | 1018406 `ro:56` | `.gps` on her after the evade: orientation 3.0-3.4 (a server read, a47's home clause) | M | = | ol-leash |
| B6 | death: slot 0 = 3 | `bo:360-366` | 1018404 `ro:54` | `.debug instancedata 0` = 3 | M | = | ol-death |
| B7 | slot 0 across a restart: the C++ has no Save/Load; the generic store saves (`InstanceData.cpp:66`, `:107`) | `in:24-53` | `ra:26-31` (flags 3) | none: a restart under the lab lease | U | D15 | none |
| B8 | `IsEncounterInProgress` while slot 0 = 1 | `in:26-33` | the generic store (slot flag ENCOUNTER, `ObjectMgr.h:675-687`) | none | E | = | none |
| B9 | `m_auiEncounter` is never initialized (`Initialize()` empty) | `in:22`, `in:24` | n/a | none | E | module item 1 | none |

### 1.13 The eggs, "G"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| G1 | a player near an egg: 17647 makes the spawner 176510; the instance casts 17646 at it; a whelp 11262 | `b:gameobject_template:72-73`, `in:55-63` | none: `instance_hook_script` has no GO-create event (`ScriptMgr.h:3080-3083`; four events fill the key's 2 bits, `ScriptMgr.h:3086-3087`) | `seen 11262` within 13 s of One's step next to an egg `mn 1` | M | D16 | ol-eggs |
| G2 | the egg's whelp pulls the zone and attacks | `wh:24-27` | 1126201 `ra:14-24` | `attack start by 11262 on One` | M | = | ol-eggs |
| G3 | whether Heated Ground (V2) hatches the eggs | `bo:548-549` and the spells | the same | none | E | open | none |
| G4 | the egg's 25 s respawn | `b:gameobject:58-60` | the same | none | E | = | none |

### 1.14 Broodcommander Axelus 49018, "X"

Mark `x`, his attack start on One.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| X1 | aggro yell 4901801 | `ba:326-329` | none | the yell x..x+3 | M | D17 | ol-axelus |
| X2 | Commanding Shout 47404 at 12-14 s, then 12-14 s | `ba:321`, `ba:478-487` | none | `start 47404` x+11..x+15.5 `mn 1` | M | D17 | ol-axelus |
| X3 | Throw Glaive 47403 on the victim at 21-23 s, then 21-23 s, yell 4901804 | `ba:320`, `ba:489-499` | none | `start 47403` x+20..x+24.5 `mn 1`, the yell | M | D17 | ol-axelus |
| X4 | a Warder 40068 at 15 s, then every 45 s, at a spot in the polygon, zone pull | `ba:63-141`, `ba:322`, `ba:446-452` | none | `seen 40068` x+14..x+17 `mn 1`; a second at x+59..x+62 | M | D17 | ol-axelus |
| X5 | the Warder's spells 12097, 18958, 19983, 20203 | `u11:172` (spell list 40068) | the same data, never summoned | `start 19983 by 40068` within 13 s of its `seen` `mn 1` | M | = | ol-axelus |
| X6 | home / death: his Warders despawn; death yell 4901806 | `ba:331-340`, `ba:366-375` | none | no `seen 40068` after x-death+3; the yell | M | D17 | ol-axelus-banner |
| X7 | Banner of Command 47408 once: a hit leaving 5 % or less becomes 0, a Warder, full heal, his Warders healed, yell 4901805 | `ba:342-352`, `ba:377-396` | none | `start 47408` after the push to 4 %; his health back to 100 %; `seen 40068` | M | D17, D18 | ol-axelus-banner |
| X8 | Searing Chains 41537 every 15 s: up to 2 hostile players within 60 yd in LOS, not the victim, without the aura; the aura 47406, a mutual visual 47405; yell 4901803 | `ba:174-221`, `ba:318`, `ba:466-476` | none | `start 41537`; aura 47406 on Two and Three | M | D17 | ol-axelus-chains |
| X9 | the chain aura: on expiry Conflagrate 47409; on a tick with him between the pair, Seared Scales 47407 on him and all chains gone; with him dead or missing, the chains go on the next tick without 47407 (`ba:267`) | `ba:228-292`, `ba:143-172` | none | with Two and Three on his two sides: `start 47407` / aura on him, 47406 gone; after his kill: 47406 gone within one tick, no 47407 | M | D17, D18 | ol-axelus-chains |
| X10 | Quaking Stomp 36883: every 6 s a check; cast only when 4 players in melee reach stand pairwise within 1 yd (2D); yell 4901802 | `ba:398-439`, `ba:454-464` | none | four characters stacked: `start 36883` within 7 s `mn 1`; none while spread | M | D17, D18 | ol-axelus-stomp |

### 1.15 The trash, "Y"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Y1 | Onyxian Warder 12129: Fire Nova 20203 every 12 s, Flame Lash 18958, Cleave 19983, Pierce Armor 12097 | `b:creature_spells:127` | the same data | `start 20203 by 12129` `mn 2` in 30 s | M | = | ol-trash |
| Y2 | Inciters 49016 and Flamespawns 49017 fight in plain melee | `u05:677`, `u11:289-314` | the same | none: no ability to read (open, 6.2) | E | = | none |
| Y3 | Onyxian Hatcher 50144: Rain of Fire 19717 (3-5 s, then 9-11 s), Flaming Cleave 33441 (10-12 s) | `u11:172` | the same data, never summoned (D4) | `start 19717 by 50144` l+3..l+9 `mn 1` | M | = | ol-hatchers |
| Y4 | the Warders' respawn times 6300 / 1201 / 86400 | `b:creature:59`, `u11:127-166` | the same | none | E | = | none |

### 1.16 Data and leftovers, "S"

| # | Mechanic | Where | Class |
|---|---|---|---|
| S1 | the way in (1.2) and the portal 2002565 | `b:areatrigger_teleport:48`, `u11:360` | E |
| S2 | the 5-day raid reset | `b:map_template:49` | E |
| S3 | orphan `creature_movement` 2598890 and 2598903: no spawn has these guids | `u11:112-121` | E |
| S4 | lava traps 177984 / 177985 with no spell, at the spots of fissures 176809 / 176810 | `b:gameobject:58-60` | E |
| S5 | Cindarion's 21-point flight and Warder 2593525's path | `u11:65-111` | E |
| S6 | `spell_target_position` for the breath spells: already in base (the comment block `bo:1086-1211`) | `b:spell_target_position:43` | E |
| S7 | the core keeps only generic Onyxia bits: the Fireball visual and a skin log | `Spell.cpp:3105`, `Spell.cpp:6309` | E |
| S8 | dead declarations: Deep Breath 23461, the eruption trigger 20009, `GO_LAVATRAP_*`, `m_bEruptPhase` | `bo:39-100` | E |

### 1.17 Under the loaded module (the rows on a C++ world)

A C++ script found by name wins: the EventAI of `ro:22` and `ra:12` never runs on a C++ world, and slot 0 is the module's
`instance_onyxia_lair` (the `instance_data_slot` row `ra:26-31` is read only by the generic store). Every check here therefore
reads the C++ on i1 / i2 / w2 whether or not the rows were applied there. The spell lists (Y1, Y3, X5) and the fissure data (P2)
are the same on both worlds.

### 1.18 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | Thrash | 21919 every 10-15 s, 5-7 s in P3 (`bo:514-520`) | none | **rows wrong**, medium (R3) | F6, P5 |
| D2 | the P1 timers re-armed at the landing | `bo:765-770` | none; SET_EVENT_TIMER 115 exists (`CreatureEventAI.cpp:619-671`) | **rows wrong**, low (R3) | L6 (E) |
| D3 | the P3 whelp pace | 1-6 s (`bo:662`) | 1-10 s (`ro:88`) | **rows wrong**, low (R4) | P3 |
| D4 | the Hatchers | two at the landing (`bo:752-753`) | none | **rows wrong**, high (R2) | L5, Y3 |
| D5 | Cindarion | `bo:874-1065` | ai '': default AI; his unselectable flag stays (`u11:341-348`) | **rows wrong**, high (R1) | OW4, C1-C11 |
| D6 | the Warders respawned at her aggro | every dead 12129 in the grid search of 200 yd (`bo:353-357`); the search is 2D plus both bounding radii (`GridNotifiers.h:1477`, `Object.cpp:1388-1397`), so with her radius 15 it reaches about 215 yd: 52053 (199.8 yd 2D) and 2593524 (215.0 yd 2D) are in, the patrolling 2593525 (205-219 yd) by its position | guids 52048, 52049, 52050, 52052, 52053 (`ro:103-107`): misses 2593522 (114 yd), 2593524 and at times 2593525 | **rows wrong**, low (R5) | OW5 |
| D7 | stealth | the first player found loses it (`bo:289`) | every player within 58 yd (`ro:51`, `ro:94-96`) | **rows wrong**, low (R9) | OW2 (U) |
| D8 | the ground pull-back distance | 90 yd 2D (`bo:330-336`) | 90 yd 3D (`ro:59`) | **rows wrong**, trivial (R9) | B3 |
| D9 | the move timer | 15-25 s from a move's start, 20-25 s after a breath (`bo:527-539`) | 15-25 s from the arrival (`ro:75-82`) | **rows wrong**, low (R9) | V1 |
| D10 | the Fireball gate | no move due within 3.5 s, stopped, not breathing (`bo:557-559`) | hovering only (`ro:83`) | **rows wrong**, low (R9) | V3 |
| D11 | her target cleared while she moves / breathes | `bo:822-823` | none (`ro:20` says cannot); COMBAT_HOLD 106 does AttackStop + ClearTarget (`ScriptCommands.cpp:4524`) and EventAI keeps the target clear under the hold (`CreatureEventAI.cpp:1926-1933`); SET_TARGET_GUID 120 cannot clear (`ScriptCommands.cpp:4885-4900`) | **rows wrong**, low (R10) | T5 (E) |
| D12 | Levitate | `bo:796-797`, `bo:805-806`: `Unit::SetLevitate` (`Unit.cpp:7938`), a server move flag read by the spline's fly flag and the walk home (`MoveSplineInit.cpp:210`, `HomeMovementGenerator.cpp:95`) | SET_FLY 77 knows only fly / hover (`ScriptMgr.h:390-393`, `ScriptCommands.cpp:3816-3832`; `ro:20`) | **rows cannot** until core item **K2** (R11) | T2 |
| D13 | the breath hop speed | speed rate 3.0 (`bo:545-546`) | MOVE_TO with a time at 21 yd/s (`ro:14-15`) | open (7.4) | V2 |
| D14 | the HP gates | < 65 %, < 40 % (`bo:836`, `bo:844`) | HP 64, 39 (`ro:65`, `ro:85`) | **rows wrong**, trivial (R9) | T1, L1 |
| D15 | slot 0 across a restart | no Save/Load (`in:24-53`) | saved (`InstanceData.cpp:107`) | **module wrong**, low (item 2) | B7 (U) |
| D16 | the egg whelp | `in:55-63` | no GO-create hook (`ScriptMgr.h:3080-3083`) | **rows wrong**, medium (R7, waits on core item K1 unless the data route works) | G1 |
| D17 | Axelus, his Warders, his chains | `ba` whole | ai '': a melee mob (`u11:328-330`) | **rows wrong**, high (R6) | X1-X4, X6-X10 |
| D18 | Axelus's damage nulling at 5 %, the "between" test, the stomp cluster | `ba:377-396`, `ba:143-172`, `ba:398-439` | no EventAI action or condition found for any of the three | open: rows cannot, suspected; to the owner with R6 | X7, X9, X10 |
| D19 | the first wave's start | the first pair at the hover + 6 s, the last at + 13 s; the next wave at + 44 s (`bo:200-201`, `bo:579-602`) | 1018503 at delays 5-12 s from the hover step (`ro:198-213`), 1018434 first at 43 s (`ro:84`): 1 s early throughout | **rows wrong**, trivial (R9) | H1, H2 |
| D20 | the P2 / P3 yell emotes | 0 (`u10:5`) | 0 (`ro:43`, `ro:45`) | equal | T2 (one 254) |
| D21 | the later waves (6 or 8, 33 s or 34 s apart) | `bo:589-602` | `ro:84`, `ro:214-227` | equal (the start shifted by D19's second) | H2 |
| D22 | the whelp's zone pull | `wh:24-27` | `ra:14-24` | equal | H3, G2 |
| D23 | slot 0 values 1 / 3 / 0 | `bo:351`, `bo:365`, `bo:213` | `ro:97-118` | equal | OW3, B4, B6 |
| D24 | the trash spell lists | data | data | equal | Y1, Y3, X5 |
| D25 | the eruption | Roar + `b:spell_script_target:42` | the same | equal | P2 |
| D26 | the landing Roar and its 15-30 s timer | `bo:808-809` | `ro:342`, `ro:87` | equal | L3, P1 |
| D27 | the P1 cast spacing | after Flame Breath (2 s), Wing Buffet and Knock Away (1.5 s) and Roar (2 s) every other P1 timer is pushed to at least the delay + 150 ms (`bo:253-267`, `bo:460`, `bo:481`, `bo:498`, `bo:649`) | none | **rows wrong**, low (R3: SET_EVENT_SPACING 102 or the NOT_CASTING flag 0x04 the nearest; the form is the builder's) | none (the F windows hold either way) |
| D28 | the ATTACKSTOP moment | at the departure point, with the fly flags (`bo:792-800`); during the walk the C++ only skips melee | melee off in 1018415 at the HP gate (`ro:135`): the stop comes at p2 | **rows wrong**, low (R9; if no row keeps the swing off during the walk without the stop, to the owner) | T2 |

## 2. Existing cards (read)

All six sit in `test-cases/Onyxias-Lair/Onyxia/` (listed by `MAP.tsv:424-429`, `INDEX.md:248-253`). None is a single
mode-agnostic card; every one carries an eyes clause or a module toggle.

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a33 (83 lines) | the P2 whelps attack at once and keep coming; two steps with `module unload` / `load` console toggles | partly: the toggles are gone from the line, an eyes clause | **drop**, covered by ol-whelps and ol-takeoff |
| a33c (67) | a33's step on a C++ world (i2) | yes for H1-H3, an old twin | **drop**, covered by ol-whelps |
| a33i3 (62) | the same on a rows world (i3) | yes for H1-H3, an old twin | **drop**, covered by ol-whelps |
| a47 (317, rows i1) | six steps: wake / slot 1 / FB + Cleave; P2 (yell, whelps, Fireball, one 254, no melee, ATTACKSTOP); P3 (yell, Roar, one 293, ATTACKSTART, whelps); death / slot 3; leash / slot 0 / home facing; evade in P2 / whelps gone | mostly; eyes clauses; the home facing is client-side (trt `docs/b269`) | **drop**, an old twin; its clauses move to ol-wake, ol-p1, ol-takeoff, ol-flight, ol-whelps, ol-landing, ol-death, ol-leash, ol-wipe |
| a47c (317, C++ i2) | a47 on a C++ world | as a47 | **drop**, the same cards as a47 |
| ar11 (161) | test mode, the P1 spells, the takeoff (`.gps` z, Hover), the first wave of 16, Deep Breath by its emote, the landing | partly: eyes clauses; its premise "boss_onyxiaAI is core" is stale since the module | **drop**, covered by ol-p1, ol-takeoff, ol-flight, ol-landing, ol-p3 |

Retired 2026-11-25, with the flat files on trt main, once the 20 ol- cards were green on both modes (round 3: C++ w2 / i1 / i2, rows w1 / i3).

Every clause of the six has a home (the Opus review's mapping; nothing dropped but the a47 player's AoE on the whelps, which is
the party's survival, not a mechanic):
- a33 / a33c / a33i3: whelps within 40 s of p2 and again after p2 + 40 (H1, H2); the eyes clause "no double count" becomes
  H1's `mx 16` and H2's `mx 8`.
- a47 / a47c: `.npc aiinfo` (W2); the wake yell and slot 1 (OW3); FB and Cleave (F1, F2); the P2 yell (T1), whelps (H1),
  Fireball (V3), one 254 (T2), no ATTACKSTART or melee in the air (T4), the ATTACKSTOP (T2); the P3 yell (L1), Roar and one
  293, none before p3 (L3), ATTACKSTART and no fly flag after landing (L4), whelps (P3); death and slot 3 (B6); the leash,
  slot 0 and the home facing by `.gps` (B1, B4, B5); whelps gone after the evade (B4); "no heal of 10184" (`hp+ 10184`) as a
  forbid from p2 to the card's end in ol-takeoff, ol-landing and ol-death.
- ar11: the P1 spells (F1-F5); both whelp spots (H1); the takeoff by Hover (T3) and no Hover, P2 yell or evade during P1
  (forbids in ol-p1); no -1249002 before p2 (T1), no -1249003 before p3 (L1); the P1 kit resuming in P3 and no -1249002
  after l (P5); the aggro yell once (OW3 `mx 1`); Deep Breath by its emote (V2). Its `.gps` z of the takeoff is replaced by
  aura 17131 (T3).

## 3. Gap classes (every E and U line)

- **E** (22): W1, W3 (start-up only); T5 (a target field, the client keeps its own); V4 (the table); H4 (nothing to cast);
  L6 (only Thrash would show it, and it is D1); P4 (a module item); C9 (not separable from C5); B8, B9
  (internal); G3, G4 (open / data); Y2, Y4 (no ability, data); S1-S8 (data and leftovers).
- **U** (2): OW2 (no stealth class in the party); B7 (a server restart mid-lockout, refused under the lab lease).

## 4. Party

One, Alliance, level 60, `.god on` for every fight; heals by `.modify hp` (it sets max too: on One only, never on a boss); her
health only by `.damage` pushes (a33 / a47's idiom: `.damage 30000` every 1 s until `trtpct()` passes the gate). One dies only
in ol-p1's last step (OW6, `.god off`). 18 cards are One alone. **ol-axelus-chains** needs One, Two, Three grouped (t1_char
`group` / `group_member` rows: One 1, Two 4, Three 4): One tanks, Two and Three take the chains. **ol-axelus-stomp** needs four
characters stacked in his melee reach (One, Two, Three and a fourth; the name is open, 7.5).

### 4.1 Character and faction

Lead: One (Alliance) on every card. Onyxia's faction 103, Axelus and the trash are hostile to both factions, and the lair is
entered from Dustwallow Marsh by both: neutral content, so One leads.

## 5. Card plan (20 cards)

Prefix `ol-` (free: no hit in the test-case folders, `MAP.tsv`, `INDEX.md`, the flat cards). Every card: one file for both
modes, C++ run on i1 / i2 / w2, rows run on i3 / w1, lab = false. Checks the rows miss today carry a per-world `expect_fail` on
i3 / w1 naming the R item; it is lifted when that R is applied and its run is green.

| Card | Folder | Lead | Rows covered | Setup (one line) | Lab need | Est |
|---|---|---|---|---|---|---|
| ol-wake | `Onyxia` | One | W2, OW1, OW3 | unbind, `.go xyz` 70 yd east of her, walk in | none | 90 s |
| ol-warders | `Onyxia` | One | OW5 | unbind, `.go creature 2593522`, kill it and 52049 one by one, `.go creature 47572` | none | 150 s |
| ol-p1 | `Onyxia` | One | F1-F6, OW6 (forbids until One's death: aura 17131, -1249002, her evade) | unbind, `.go creature 47572`, melee hold, then `.god off` | none | 120 s |
| ol-takeoff | `Onyxia` | One | T1-T4 | ol-p1's entry, pushes to 64 % | none | 90 s |
| ol-flight | `Onyxia` | One | V1-V3 | ol-takeoff's entry, then 180 s in P2 | none | 240 s |
| ol-whelps | `Onyxia` | One | H1-H3 | ol-takeoff's entry, then 70 s in P2 | none | 150 s |
| ol-landing | `Onyxia` | One | L1-L4 | ol-takeoff's entry, pushes to 39 % | none | 150 s |
| ol-p3 | `Onyxia` | One | P1-P3, P5 | ol-landing's entry, then 70 s in P3 | none | 210 s |
| ol-hatchers | `Onyxia` | One | L5, Y3 | ol-landing's entry | none | 150 s |
| ol-cindarion | `Onyxia` | One | OW4, C1-C8 | unbind, `.go creature 47572`, pushes to 64 %, then fight him | none | 240 s |
| ol-pullback | `Onyxia` | One | B2, B3 | ol-p1's entry; a ground walk past 90 yd, then (in P2) past x -105 | none | 180 s |
| ol-leash | `Onyxia` | One | B1, B5 | ol-p1's entry; a walk west past x -95 with her on him | none | 90 s |
| ol-wipe | `Onyxia` | One | B4, C10 | ol-landing's entry (whelps and Hatchers up, Cindarion dead), One leaves the instance | none | 180 s |
| ol-death | `Onyxia` | One | B6, C11 | unbind, `.go creature 47572`, Cindarion pulled, `.damage` over her health | none | 90 s |
| ol-eggs | `_dungeon` | One | G1, G2 | unbind, `.go xyz` beside an egg in a side cave | none | 60 s |
| ol-axelus | `Axelus` | One | X1-X5 | unbind, `.go creature 2593506` from 30 yd, walk in, 70 s fight | none | 120 s |
| ol-axelus-banner | `Axelus` | One | X6, X7 | ol-axelus's entry, push to 4 %, then kill | none | 120 s |
| ol-axelus-chains | `Axelus` | One | X8, X9 | ol-axelus's entry with Two and Three, then placed on his two sides, then his kill | One, Two, Three grouped | 150 s |
| ol-axelus-stomp | `Axelus` | One | X10 | ol-axelus's entry, four characters stacked in his reach, then spread | four characters grouped | 120 s |
| ol-trash | `_dungeon` | One | Y1 | unbind, `.go creature 52050`, pull it | none | 60 s |
| ol-blade | `Onyxia` | One | F7 | unbind, `.go creature 47572`, `.additem 18489`, the anchor; One places the blade at the anchor, holds melee there 70 s (her breaths), her GM kill, loots 179562, then 22906 on her corpse | none | 170 s |

ol-blade is card 21: added on 2026-11-25 after the owner’s question on Quel'Serrar, and built once round 3 was in (19 of the 20 cards green on both modes, ol-pullback's last red a premise string).

"Unbind" means `.go xyz -4708 -3727 54 1` and `.instance unbind 249` (a47's lines). "`.go creature 47572`" lands in a fresh lair
at her (a47's fallback, said in each card). Every pull is played (One walks in; her 58 yd look or a melee hit), every read is
`.npc aiinfo` (W2) first. No `.aoedamage`; kills one by one.

**Parts.** One part: **part 1 of 1 (Onyxia, Cindarion, Axelus)**. The C++ runs wait on nothing. The rows side waits on the rows
package `ol-rows` (R1-R11), on core item **K1** for R7 (ol-eggs), **K2** for R11 (T2's levitate) and on the owner for
D18 (section 8.2).

**Within one world.** The cards on Onyxia, Cindarion and Axelus each need a fresh lair: one character's unbind gives his own
instance, so two cards run side by side on one world only under different characters; with the One-led party, the cards on
one world run one after another (Onyxia's cards "not with" one another; the Axelus cards "not with" one another). Nothing is
global state: no card needs a world alone.

**Split.** Already cut: one mechanic group per card; no card is longer than about 4 min.

### 5.1 Card spec (the builder's notes)

- Marks: `w` (One's first step inside 58 yd), `a` (her attack start), `p2` / `t` (the push under 65 %, her emote 254), `p3` /
  `l` (the push under 40 %, her emote 293), `e` (her evade), `d` (her death), `x` (Axelus's attack start), `g` (Cindarion's
  landing yell).
- Windows: the C++ timer plus 1.5 s on the upper edge and minus 1 s on the lower; spell reads are `start <id> by <entry>`.
- `expect_fail` on i3 / w1, per check, naming R1 (Cindarion), R2 (Hatchers), R3 (Thrash), R4 (P3 pace), R5 (Warder 2593522),
  R6 (Axelus), R7 (eggs), R9 (D7-D10, D14, D19, D28). The yells, landing and slot checks expect a pass on both modes; H1 /
  H2 carry R9 on i3 / w1 only if the 1 s of D19 falls out of their windows (it does not today).
- No eyes clauses: the flight is read by the wire (move lines, aura 17131), the landing by emote 293 and ATTACKSTART.
- `depends`: `core:modules/mod-onyxias-lair/`, `rows:<stamp of ol-rows>`, `trt:crates/trt/`.

## 6. Open checks (the lab, read-only)

One DB read per line, per world (i1, i2, i3, w1, w2). Answer in a maintainer handoff file; a section 9.x here.

1. `SELECT id, creature_id FROM creature_ai_events WHERE creature_id IN (10184,11262,12129,40068,49016,49017,49018,50143,50144)`: only `ro` / `ra` ids on rows worlds.
2. `SELECT entry, ai_name, script_name, unit_flags, spell_list_id FROM creature_template WHERE entry IN (10184,11262,12129,40068,49016,49017,49018,50143,50144)`.
3. `SELECT entry, emote FROM script_texts WHERE entry BETWEEN -1249004 AND -1249000`: emote 0 for -1249002, -1249003.
4. `SELECT * FROM instance_data_slot WHERE map = 249`: one row (249, 0, flags 3) on rows worlds.
5. `SELECT * FROM instance_hook_script WHERE map = 249`.
6. `SELECT id, guid FROM creature WHERE guid IN (2598890, 2598903)`: none expected (S3).
7. `SELECT COUNT(*) FROM gameobject WHERE id = 176510`: 0 (no static spawner).
8. `SELECT COUNT(*) FROM gameobject WHERE id = 176511 AND map = 249`: 95.
9. `SELECT COUNT(*) FROM creature_ai_events WHERE id BETWEEN 2490101 AND 2490299` (and the same on `creature_ai_scripts`, `generic_scripts`, `conditions`, `broadcast_text`): 0 each.
10. `SELECT Id, EffectBasePoints1, EffectAmplitude1 FROM spell_template WHERE Id = 47406` (the chain tick period, for X9's window).
11. `SELECT COUNT(*) FROM spell_target_position WHERE id IN (17086,18351,18564,18576,18584,18596,18609,18617)`: 8.
12. `SELECT entry, data FROM creature_spells WHERE entry IN (40068, 50144, 121290)` (the spell lists of X5, Y3, Y1).

## 7. Notes for the first runs, lab questions

1. The 58 yd walk-in spot for ol-wake: the builder fixes it from the navmesh (70 yd east of 0.70 -211.97, on the floor).
2. OW5's read: the Warders' guids alive again; the builder picks `.npc near` from a spot within its range or a `TargetByName`.
3. P2's read: settled by the first runs (w2 20261125-033728, w1 20261125-033521): no `start 17731`; each erupting fissure's cast is `spell 17731 by <fissure entry> hit|Immune on ...` at the same ms as the Roar's go line `spell 18431 by 10184`. Only a Roar with unused fissures in reach erupts (the landing Roar and the next one did; later ones hit the player alone), so P2 reads the step's first Roar.
4. D13: her breath hop speed on both worlds, read from two move lines (distance / time).
5. The fourth character for ol-axelus-stomp: the name is open (One, Two, Three are known).
6. Whether a stealthed character exists in the lab party (OW2 / D7 turn M if so).

No LabScale line: the longest waits are ol-flight (240 s) and ol-p3 (210 s), and `.debug timescale` scales only timers read
through `LabScaled` (`Chat.cpp:180-184`, `LabScale.h:20`), which the module never calls; a scale would need a module change
for four minutes saved.

## 8. Coverage check (Opus)

### 8.1 Every row to its card

M rows and their card: W2 every card; OW1, OW3 ol-wake; OW4 ol-cindarion; OW5 ol-warders; OW6, F1-F6 ol-p1; T1-T4
ol-takeoff; V1-V3 ol-flight; H1-H3 ol-whelps; L1-L4 ol-landing; L5, Y3 ol-hatchers; P1-P3, P5 ol-p3; C1-C8 ol-cindarion; C10,
B4 ol-wipe; C11, B6 ol-death; B1, B5 ol-leash; B2, B3 ol-pullback; G1, G2 ol-eggs; X1-X5 ol-axelus; X6, X7 ol-axelus-banner; X8, X9
ol-axelus-chains; X10 ol-axelus-stomp; Y1 ol-trash; F7 ol-blade (card 21).

### 8.2 Module defects, rows defects, the rows package

Module defects (a fix on a branch off fork/1181dev; each behaviour change copied into the rows in the same package):
1. `m_auiEncounter` is never initialized (`in:22`, `in:24`); `GetData` / `IsEncounterInProgress` (`in:26-43`) can read garbage
   before the first `SetData`. Low.
2. No Save/Load in the instance script (`in:24-53`): slot 0 is not kept across a restart (D15). Low.
3. Dead declarations: 23461, 20009, 177984 / 177985, `m_bEruptPhase` (`bo:39-100`). Trivial.
4. The P3 whelp timer carries P2's value into P3 (`bo:655-665`, not set in `bo:670-776`). Low.
5. The waves summon in pairs, so 5-7 becomes 6 or 8 (`bo:589-602`); the rows copy it (`ro:84`). Note.
6. Her death sends a living Cindarion back to his unselectable airborne reset (`bo:360-366`, `bo:380-394`, `bo:897-913`):
   design or defect is open.
7. `rd:24-26` ("Module off ... a plain melee mob with no spells, and nothing writes slot 0") is stale: `ro` and `ra` exist. Doc.

Rows defects: D1-D11, D14, D16, D17, D19, D27, D28 (rows wrong); D12 (rows cannot until K2); `ro:20` lists the P1 re-arm
and the target clearing as inexpressible though SET_EVENT_TIMER 115 and COMBAT_HOLD 106 exist; `ra:10` ("Map 249 keeps
Onyxia (the core)") is stale since the module holds her; the headers `ro:5-8` and `ra:5-8` still describe the `module
unload` toggle and carry a maintainer handoff token; a trt task token in the comment of 290 `ro` rows (the rule: no task names
in code). Data defects: S3 (orphan movement rows), S4 (unused lava traps); Y2 open (do the
Inciters and Flamespawns lack content?).

**Rows package `ol-rows`**, ids **2490101-2490299** (free in fork/1181dev `sql/` and `modules/`, and in trt; 6.9 confirms per
world; under the mediumint cap), with a restore:
- R1 Cindarion 50143: EventAI rows for C1-C11 (the descent triggered from her 1018415 script).
- R2 the two Hatchers in her landing script 1018502.
- R3 Thrash (P1 and P3 paces) and the landing re-arm by SET_EVENT_TIMER.
- R4 the P3 whelp every 1-6 s.
- R5 the aggro respawn as a search, not a guid list: START_SCRIPT_FOR_ALL 68 (type 2, entry 12129, radius 200) with RESPAWN
  71, as 1018405 does for the whelps; the builder proves that the search finds corpses and measures as the C++ (D6: 2593522,
  2593524, 2593525 by position).
- R6 Axelus 49018: aggro yell, shout, glaive, Warders, death; D18's three parts to the owner.
- R7 the egg whelp: first rule out the data route (176510 as a trap casting 17646; it must not double the C++ world's whelp);
  else core item **K1**.
- R8 the comments: strip the task tokens (the rows' comments and the `ro` / `ra` headers), fix `ra:10` and the stale
  `module unload` headers.
- R9 the small ones: D7, D8, D9, D10, D14, D19 (delays 6-13 s, the first later wave at 44 s), D28.
- R10 the target clearing (D11): COMBAT_HOLD 106 at each move, breath and transition start (her MOVE_TO after it), the
  release at the arrival or the landing; the builder proves the side effects (the victim dropped, the Fireball idle);
  `datalong2` 0, not a flag 0x4: a wipe under the hold evades, as in the C++. Fallback: a FIELD_SET 2 clear and SET_TARGET_GUID 120 at the arrival.
- R11 Levitate (D12) in 1018416 / 1018502: after core item **K2**.

Core items:
- **K1** an `instance_hook_script` event for a GO created in the map (the spawner 176510). The key holds the event in 2 bits
  and the four events fill them (`ScriptMgr.h:3080-3087`, the `static_assert`): K1 also widens the key (3 bits, the map id
  shifted one more).
- **K2** SET_FLY 77 `datalong2` = 2, a levitate mode calling `Unit::SetLevitate` (`ScriptMgr.h:390-393`,
  `ScriptCommands.cpp:3816-3832`); Cindarion's R1 needs it too (`bo:897-913`).

To the owner: D18 (Axelus's damage nulling, the between test, the stomp cluster); D28 only if no row keeps her swing off
during the walk without the stop.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | the yells on no line or a second one; every spell read on a late first line or a gap off its range; T2 on two 254 emotes (the b268 double lift-off); T4 on any ATTACKSTART in the air; H1 on fewer than 16; P3 on a gap over 7 s; L5 on no Hatcher; the slot reads on the wrong value; every rows check today |
| 2. GM-set vs played | played: the walks, the pulls, One's melee, his walks past the leash and pull-back lines, the chains positions, the stack; GM-set: the hops, the unbind, god mode, `.damage`, `.modify hp`, the reads |
| 3. places a player cannot reach | none: the lair's floor and side caves |
| 4. which world | W2 on every card (`.npc aiinfo` on the subject) |
| 5. shortcut kills | `.damage` over her or his health (JustDied runs as at a real kill); the Warders in ol-warders one by one |
| 6. anchored windows | every window hangs on a mark of 5.1, never on the clock alone |
| 7. scaled | none: no `LabScaled` timer in the module |
| 8. what the cards do not see | the E and U rows (section 3); stealth (OW2); the restart (B7); the cast spacing (D27) |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on rows worlds the script-not-found lines are the start's |
| 10. staleness | `depends` as 5.1 |
| 11. Setup does only its subject | one unbind, one hop, the premises, `.god on`; the pushes that reach a phase are judged steps |
| 12. the lead's faction | One (Alliance): neutral content (4.1) |

## DECISIONS (for the reviewer; the default first)

1. Old cards: default **drop all six** once the ol- cards are green on both modes; alternative keep a47 / a47c until then.
2. Axelus's inexpressible parts (D18): default to the owner with R6 built without them (expect_fail stays); alternative a
   core request for a damage-floor action and a between condition.
3. Module item 6 (Cindarion reset at her death): default keep (design), ol-death records it; alternative fix the module.
4. The egg whelp (D16): default rule out the data route, then file core item K1; alternative accept the gap (the rule says
   no: D16 stays rows wrong).
5. Module items 1-4: default fix 1, 2 and 4 on one branch with the rows following; 3 and 5 notes.
6. Levitate (D12): default file core item K2 (small, also serves Cindarion); alternative accept the gap (the rule says no).

## Counts

86 mechanic rows: M 62, E 22, U 2.

| Class | Rows |
|---|---|
| M (62) | W2, OW1, OW3-OW6, F1-F7, T1-T4, V1-V3, H1-H3, L1-L5, P1-P3, P5, C1-C8, C10, C11, B1-B6, G1, G2, X1-X10, Y1, Y3 |
| E (22) | W1, W3, T5, V4, H4, L6, P4, C9, B8, B9, G3, G4, Y2, Y4, S1-S8 |
| U (2) | OW2, B7 |

D: 28:

| Kind | Count | D |
|---|---|---|
| rows wrong | 17 | D1-D11, D14, D16, D17, D19, D27, D28 |
| rows cannot (until core item K2) | 1 | D12 |
| module wrong | 1 | D15 |
| open | 2 | D13, D18 |
| equal on both | 7 | D20-D26 |

Cards: 21 new (ol-blade, card 21, added 2026-11-25), 0 rewritten, 6 removed (a33, a33c, a33i3, a47, a47c, ar11), 0 kept. Parts: 1 (part 1 of 1). Module defects: 7
(low 3, trivial 1, note 1, open 1, doc 1). Rows package: needed (`ol-rows`, R1-R11, ids 2490101-2490299; core items K1 for R7, K2 for R11).
Open checks: 12 (6.1-6.12).

## Review (Opus, 2026-11-24)

**Verdict: GO.** Read against fork/1181dev 0cc988a3a (the module, `ro` / `ra`, `u10` / `u11`, the base rows, `ScriptMgr.h`,
`ScriptCommands.cpp`, `CreatureEventAI.cpp`, the grid search). Coverage is whole (every AI class, timer, phase, spell, yell,
summon, slot and GO hook has a row); 40 cites spot-checked, the wrong ones fixed below; `ol-` and 2490101-2490299 are free.
Nothing blocks the cards; the rows side waits on `ol-rows`, K1, K2 and D18 as 8.2 says. Changes:

1. Axelus's script name is `broodcommander_axelus` (`u11:328-330`, `ba:514`), not `boss_axelus` (intro, 1.1).
2. The lava trap declarations are `bo:90-91` (1.1).
3. T1 / L1 / L3 / L4 / T3 get the old cards' negatives (no yell, 293 or Hover before its mark; no fly flag after landing): a33,
   a47 and ar11 clauses had no home.
4. T3: the hover comes after a 1 s fly hop and 2 s more (`bo:695-717`), about t+3, not "2 s later".
5. V3: the 5 s / 10 s Fireball wait after a move / breath (`bo:530`, `bo:535`).
6. H1: `mx 16`, both spots, the first pair near t+9 (the 5 s wave + 1 s whelp timer); H2 `mn 6 mx 8` (a33's eyes clause).
7. P5: Cleave resumes in P3 and no P2 yell after l (ar11); the P1 events resume with paused timers (`CreatureEventAI.cpp:2053`).
8. C6: cite `bo:1039-1063`, Thrash 21919 by 50143 added to the read.
9. X2-X4, X8, X10: the UpdateAI cites were 2 lines short; X9 adds the chains' removal at his death (`ba:267`).
10. B5 turns M: `.gps` on her prints the server orientation (spawn 3.20); a47's home clause keeps its home in ol-leash.
11. D6: the grid search is 2D plus both radii, so 52053 and 2593524 are in and 2593525 by position; R5 becomes a search
    (68 + 71). Open check 7.5 settled and removed.
12. D11 rows cannot → rows wrong (R10): COMBAT_HOLD 106 clears the target and EventAI keeps it clear.
13. D12 stays rows cannot, now naming the smallest core addition, K2 (SET_FLY levitate mode); R11 after it.
14. D13 cite `bo:545-546`; D19 settled: rows 1 s early (R9); D21 note.
15. New D27 (the P1 cast spacing, `bo:253-267`, R3) and D28 (rows send the ATTACKSTOP at p2, not at t; T2 fails on rows today, R9).
16. K1: the hook key has 2 bits for 4 events, so K1 widens it; R7 first rules out a data route.
17. R8 also covers the stale `module unload` headers and the handoff token in `ro:5-8` / `ra:5-8`.
18. Y2's open check is 6.2, not 6.6; 7.x renumbered; a no-LabScale note (the module never calls `LabScaled`).

Counts now: M 61 / E 22 / U 2; D 28: rows wrong 17, rows cannot 1 (K2), module wrong 1, open 2, equal 7. Cards: 20 new, 0
rewritten, 6 removed, 0 kept; 1 part. Left for the lab: 6.1-6.12, 7.3 (17731 on the wire), 7.4 (the hop speed), 7.5 (the fourth
character), 7.6 (stealth).
