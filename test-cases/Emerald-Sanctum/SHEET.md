# Emerald Sanctum (map 807): the audit sheet

Opus 5.5, 2026-11-25 (board ES1, EPIC15.2). Same structure as `test-cases/Onyxias-Lair/SHEET.md`. The rule: a raid is covered
by its module, every boss, scripted NPC and object; measure the C++ first, then make the rows identical (rows that differ from
the C++ are a rows defect unless the C++ is proven wrong). Row ids (E4, P6, Y7 ...) are cited in the quotes of the cards to be
generated; D-numbers are the parity differences of 1.16.

It covers the whole module `modules/mod-emerald-sanctum` (`ld:23-26`): **Solnius 60748** (`boss_solnius`: a gossip start, a
human phase, the dragon at 90 %, the sleep at 60 % with portals and adds, the wake, the hard mode while Erennius lives),
**Erennius 60747** (`boss_erennius`, a patrolling boss that helps Solnius), the six trash AIs (Dreamer 60742, Dragonkin 60743,
Wyrm 60744, Wyrmkin 60745, Scalebane 60746, Supressor 61212), the dispel counterpart aura script (`sp:9-44`) and the instance
script `instance_emerald_sanctum` (slots 1 and 8, the trash list). The rest of the raid is data: the creature links, 71 critters,
three Ghost Gates, the Demon Portal template the boss summons, the chest Favor of Erennius 2020042, the loot and its quests.

The rows today (`ra`, `rs`, plus the dispel rows of `u1020` / `u1021`) copy every unit. They differ from the C++ in the timer
gates of Erennius's Solnius-only and under-50 % spells, the kill-yell gate, the random picks, the Dreamer timing and the summon
type, the sleep re-check, the timers on the walk home, the late Rot and the sleep root (1.16). No timer of the module calls `LabScaled` (the lab timer scale, `LabScale.h:20`; only
mod-stratholme calls it) and the EventAI never calls it, so every card here runs on the real clock: **lab = false**.

The PC MariaDB was not read (no credentials on this side): every fact below is from the files at the line sha. the lab read the five
lab worlds for section 6 (raw output `<wow>\scratch\es627\<world>.txt`); section 6 carries the answers and 1.15
the state each mode's worlds must be in.

## Sources

All C++ and SQL at **fork/1181dev 10fcd26b8** (`<wow>\source\tortoise-wow_AIBot\tortoise-wow`, read by `git show`; the last
commit touching the module or these rows is bfc12d0a1, comments only). Abbreviations:

| Tag | File | Lines |
|---|---|---|
| `bs` | `modules/mod-emerald-sanctum/src/boss_solnius.cpp` | 598 |
| `sc` | `modules/mod-emerald-sanctum/src/sanctum_creatures.cpp` (trash, Erennius) | 477 |
| `in` | `modules/mod-emerald-sanctum/src/instance_emerald_sanctum.cpp` | 110 |
| `eh` | `modules/mod-emerald-sanctum/src/emerald_sanctum.h` | 100 |
| `sp` | `modules/mod-emerald-sanctum/src/emerald_sanctum_spells.cpp` | 46 |
| `ld` | `modules/mod-emerald-sanctum/src/mod_emerald_sanctum_loader.cpp` | 28 |
| `rd` | `modules/mod-emerald-sanctum/README.md` | 31 |
| `cf` | `modules/mod-emerald-sanctum/conf/mod-emerald-sanctum.conf.dist` | 12 |
| `ra` | `sql/d6/emerald_sanctum_as_rows.sql` (trash, Erennius) | 102 |
| `rr` | `sql/d6/emerald_sanctum_restore.sql` | 9 |
| `rs` | `sql/d6/emerald_sanctum_solnius_as_rows.sql` (Solnius) | 242 |
| `rq` | `sql/d6/emerald_sanctum_solnius_restore.sql` | 26 |
| `u0505` | `sql/database_updates/world/20260505222630_world.sql` (items) | |
| `u0507` | `sql/database_updates/world/20260507165648_world.sql` (quests) | |
| `u0508` | `sql/database_updates/world/20260508192404_world.sql` (the chest) | |
| `u0510` | `sql/database_updates/world/20260510092659_world.sql` (creature_template) | |
| `u0511` | `sql/database_updates/world/20260511053220_world.sql` | |
| `u0721` | `sql/database_updates/world/20260721013813_world.sql` (script_name, line 210) | |
| `u1020` | `sql/database_updates/world/20261020183000_world.sql` (the dispel rows) | |
| `u1021` | `sql/database_updates/world/20261021064822_world.sql` (56516 row removed) | |
| `b:<table>` | the base world dump of that table | |
| core | `src/game/...` at the same sha (`ceai.h` = `AI/CreatureEventAI.h`, `smgr.h` = `ScriptMgr.h`, `cond.h` = `Conditions.h`, `sai.cpp` = `ScriptedAI.cpp`) | |

## 1. Inventory

### 1.1 Units, objects, texts (map 807)

| Entry | Name | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|
| 60748 | Solnius the Awakener | guid 2570721 at 3320.08 3042.30 25.27, respawn 604800 (`b:creature:57-62`) | `boss_solnius` (`bs:586-595`, `u0721:210`) | EventAI (`rs:54-76`) |
| 60747 | Erennius | guid 2570746 at 3293.46 3130.04 24.51, movement 2 on 32 points | `boss_erennius` (`sc:293-430`) | EventAI (`ra:47-58`) |
| 60742 | Sanctum Dreamer | 59 spawns, also summoned by Solnius (`bs:316`, `bs:340`) | `sc:9-49` | EventAI (`ra:32-33`) |
| 60743 | Sanctum Dragonkin | 7, also a summoned major | `sc:51-88` | `ra:34-35` |
| 60744 | Sanctum Wyrm | 2 (2570738 on 15 points, 2570777) | `sc:90-137` | `ra:36-38` |
| 60745 | Sanctum Wyrmkin | 7, also a summoned major | `sc:182-242` | `ra:41-42`, `ra:46` |
| 60746 | Sanctum Scalebane | 7 (2570819, 2570821 patrol), also a summoned major | `sc:244-291` | `ra:43-45` |
| 61212 | Sanctum Supressor | 3, also a summoned major | `sc:139-180` | `ra:39-40` |
| 1420, 883 | toad, deer | 27 and 44 critters | default | default |
| 177243 | Demon Portal | summoned only, three at `bs:31-36` | n/a | `rs:196-204` |
| 2020042 | Favor of Erennius | summoned only, at the hard-mode end (`bs:206`) | n/a | `rs:103` |
| 2010866, 180322 | Ghost Gate - LARGE, Ghost Gate | guids 5015601, 5015592, 5015590 (`b:gameobject:58`), type 5 | decor | decor |

Every creature_template row of the eight entries has ai_name EventAI and a script_name (`u0510:12549-12555`, `u0510:12972`):
the script found by name wins (1.15). Texts: Solnius 30169 (gossip), 30170 (sleep), 30171 (death); Erennius a literal aggro
string (`sc:331`; rows broadcast 6074750, `ra:26`), 30172 (kill), 30173 (death), 30174 (the hard-mode end, `bs:199`).

### 1.2 The way in

Area trigger 5017 (raid group, level 60, item 50545 Gemstone of Ysera by condition 30003) to 2762.25 2972.77 26.90; 5016 is the
exit to map 1 at 4819.06 -1746.33 1156.99 (`b:areatrigger_teleport:48`). `map_template` 807: raid, 40 players, 7-day reset,
`instance_emerald_sanctum` (`b:map_template:49`). No doors. The cards enter by "unbind" (section 5) and `.go creature` /
`.go xyz` inside a fresh instance.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader: "registered" or the disabled line | `ld:18-26` | the disabled path `ld:18-21` | none: a console log at start | E | n/a | none |
| W2 | which AI the creature runs | `bs:586-595`, `sc:293-430` | `ra:32-58`, `rs:54-76` | `.npc aiinfo` on the subject (script name vs EventAI), a premise per world | M | n/a | every card |
| W3 | the switch `mod-emerald-sanctum.Enable`, default 1 | `cf:12` | n/a | none | E | n/a | none |

### 1.4 Erennius 60747, "E"

Times from mark `e`, his attack start on One.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| E1 | aggro: the literal yell plus sound 60376; slot 8 = 1 | `sc:327-339` | 6074701 `ra:47` (broadcast 6074750 `ra:26`) | the yell e..e+3 `mn 1 mx 1`; `.debug instancedata 8` = 1 | M | = (D24) | es-erennius |
| E2 | Call of Nightmare 46079 at 7 s, then 7 s on a random attacker | `sc:316`, `sc:373-380` | 6074707 `ra:53` | `start 46079 by 60747` count over e..e+60: 7-9 | M | = | es-erennius |
| E3 | Poison Bolt Volley 24099 at 9-13 s, then 9-13 s | `sc:314`, `sc:382-388` | 6074708 `ra:54` | count over e..e+60: 4-7 | M | = | es-erennius |
| E4 | Howl of Erennius 56506 at 37 s, then 30-33 s | `sc:315`, `sc:390-396` | 6074709 `ra:55` | first in e+36..e+38.5, second 30-34.5 s later | M | = | es-erennius |
| E5 | Summon Player 26229 when he cannot path to his victim | `sc:346-347` (every update) | 6074706 `ra:52`, condition 84 (`cond.h:95`), every 1 s | none: no unreachable spot proven on the map | U | = (D17) | none |
| E6 | Wall of Erennius 46080 ("Wail of Erennius" in the client) at 35 s, then 35 s, counting only while Solnius lives and fights | `sc:349-358` | 6074710 `ra:56`, condition 129001 (slot 1 = 1), counts from his aggro | none in s..s+33, then one in s+34..s+36.5 from Solnius's pull `a` | M | D1 | es-erennius-first, es-solnius-hard |
| E7 | Green Dragon Binding 46082 on Solnius at 70 s, then 70 s, under the same gate | `sc:360-365` | 6074711 `ra:57`, `ra:94` (guid 2570721) | `start 46082 by 60747` in a+69..a+71.5 | M | D1 | es-solnius-hard |
| E8 | no Wall and no Binding while Solnius is out of the fight | `sc:351` | condition 129001 | forbid 46080, 46082 over e..e+90 | M | = | es-erennius |
| E9 | Curse of Erennius 56505 once, at 81-92 s counted only below 50 % | `sc:319`, `sc:398-406` | 6074712 `ra:58`, condition 807003 (HP 49 or less), counts from aggro | pushed under 50 % at p: one 56505 in p+80..p+93.5, none before; none after the first | M | D2 | es-erennius-curse |
| E10 | the kill yell 30172, not twice inside 3 s, not in his first 3 s | `sc:321`, `sc:371`, `sc:413-421` | 6074704 `ra:50` (3000 / 3000 cooldown, the first kill at once) | One's death: the yell once | M | D3 for the gate (U) | es-erennius-kill |
| E11 | death: yell 30173, slot 8 = 3 | `sc:423-429` | 6074705 `ra:51` | the yell once at his death; `.debug instancedata 8` = 3 | M | = | es-erennius-curse |
| E12 | evade: slot 8 = 0 | `sc:312-325` | 6074703 `ra:49` | after One's death and his evade: `.debug instancedata 8` = 0 | M | = | es-erennius-kill |
| E13 | spawn: slot 8 = 0 | `in:13-19` | 6074702 `ra:48` | none: the initial value | E | = | none |
| E14 | his patrol, 32 waypoints | `b:creature_movement` | the same | none: data, `.go creature` lands at the live spot | E | = | none |

### 1.5 Solnius: the gossip and the human phase, "S"

Times from mark `a`, his attack start on One after the gossip.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| S1 | before the gossip: faction 7, not attackable | `bs:112-113` | `rs:22` (faction 7, unit_flags 65536) | premise `UnitCanAttack("player","target")` nil | M | = | es-gossip |
| S2 | the gossip: one option inside the instance, menu 92950 | `bs:553-563` | `gossip_menu_option` 41394 `rs:224-228`, text 60748 (`b:gossip_menu:41`) | `GetGossipOptions()` returns one option; the text is the same broadcast 60748 (`b:npc_text`) | M | = (D19) | es-gossip |
| S3 | the select: yell 30169 plus sound, attackable, faction 14, the window closed | `bs:570-580` | gossip_scripts 6074890 `rs:219-222` | the yell once within 2 s of the click; `UnitCanAttack` 1 after | M | = | es-gossip |
| S4 | aggro: slot 1 = 1, the transform check scheduled at 12 s | `bs:154`, `bs:181-184` | 6074802 `rs:55`, `rs:83-93` | `.debug instancedata 1` = 1 after `a` | M | = | es-gossip |
| S5 | aggro: every living trash creature attacks the puller | `bs:159-169`, the list `in:21-40`, `in:67-80` | `rs:83-93` (by entry, 2000 yd) | `attack start by 60742 on One` in a..a+5 `mn 1` | M | = (D20) | es-gossip |
| S6 | Corrosive Bolt 56507 at 6 s, then 6 s after a cast, human phase only | `bs:102`, `bs:441-448` | 6074805 `rs:58` (phase mask 14) | `start 56507 by 60748` count over a..a+40: 5-7 | M | = (D25) | es-solnius-p1 |
| S7 | Emerald Rot 56508 at 15 s, then 15 s, on up to 8 random players | `bs:103`, `bs:450-462` | 6074806 `rs:59`, `rs:119-126` | aura 56508 on One at a+14..a+16.5; the second at a+29..a+31.5 by its cast line `spell 56508 by 60748 ` (it refreshes the first Rot, still on: no `aura+`, w2-20261127-110737) | M | = (D4 for the pick) | es-solnius-p1 |
| S8 | Call of Nightmare 46079 at 6 s, then 6 s, both phases | `bs:106`, `bs:364-371` | 6074807 `rs:60` (mask 4) | `start 46079 by 60748` count over a..a+40: 5-7 | M | = | es-solnius-p1 |
| S9 | no Expulsion of Corruption without the hard mode | `bs:373-381` | 6074808 `rs:61`, condition 807022 | forbid 46081 over a..a+40 | M | = | es-solnius-p1 |
| S10 | melee | `bs:467` | default | none | E | = | none |

### 1.6 The hard mode, "H"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| H1 | Erennius alive at the pull: the hard mode; he enters the fight with the zone and attacks the puller | `bs:171-180` | `rs:83-93` under 807016 (slot 8 not done) | `attack start by 60747 on One` in a..a+3 | M | = (D20) | es-solnius-hard |
| H2 | Expulsion of Corruption 46081 at 17 s, then 17 s after a cast | `bs:107`, `bs:373-381` | 6074808 `rs:61` (229241: slot 9 = 1) | count over a..a+75: 4 | M | = | es-solnius-hard |
| H3 | Erennius's Wall and Binding (E6, E7) | `sc:349-365` | `ra:56-57` | E6 / E7 windows from `a` | M | D1 | es-solnius-hard |
| H4 | Solnius dies while Erennius lives and fights: Erennius yells 30174, drops threat and combat, passive, not attackable, faction 7, gone in 20 s; the chest 2020042 at 3276.22 3043.95 27.12; with Erennius dead first, neither (`bs:197`) | `bs:195-207` | 6074803 `rs:56`, `rs:94-104` under 8503, chest `rs:103` | yell 30174 once; Erennius's `UnitCanAttack` nil; his destroy line in d+19..d+21.5; the chest's create line. The negative (a40 step 1): in an easy kill no 30174 and no create line of 2020042 over d..d+25 | M | = (D22) | es-hard-end, es-late |
| H5 | slot 8 after the hard-mode end | 1 (no `SetData` for Erennius; the despawn is no death) | 3 (`rs:104`) | `.debug instancedata 8` = 3; `expect_fail` on C++ worlds naming module defect 1 | M | D8 | es-hard-end |
| H6 | Solnius's death: yell 30171 plus sound, slot 1 = 3 | `bs:187-193` | 6074803 `rs:56`, `rs:94-104` | the yell once; `.debug instancedata 1` = 3 | M | = (D21) | es-hard-end, es-late |

### 1.7 The transform and the dragon phase, "T"

Mark `t` = a+12: the check is scheduled at the pull (`bs:184`), the card's push to 89 % lands before it.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| T1 | at 12 s, if under 90 %: display 15364, phase 2, the sleep check 12 s later; else re-checked every 100 ms | `bs:218-243` | 6074809 `rs:62` (12000, then every 500 ms, condition 807023), `rs:129-133` | `.npc info` display line 15364 after t; human before | M | = (D14) | es-dragon |
| T2 | the taunt and attack-me immunity | `bs:222-223` | aura 26602 "Immune Effect: Taunt & AttackMe" `rs:130` | none: no taunt in the One-alone party | U | D11 | none |
| T3 | the threat wiped, one random map player gets 10 threat | `bs:224-235` | `rs:129-133` | none: with one player the target stays One | E | D4 | none |
| T4 | Acid Breath 24839 at 15 s, then 15 s, phase 2 | `bs:104`, `bs:387-394` | 6074810 `rs:63` (mask 5) | `start 24839 by 60748` in t+14..t+16.5 | M | = | es-dragon |
| T5 | the four curses at 27 s, then 27 s, cast triggered on 2 random players each: 56510 Bane of Eranikus, 56512 Sanctum Mind Decay, 56514 Dreamfever, 56516 Emerald Instability | `bs:105`, `bs:396-417` | 6074811 `rs:64`, `rs:135-142` | triggered: no start line; 56510, 56512, 56514 by their auras on One in t+26..t+28.5; 56516 by its wire hit line `spell 56516 by 60748 hit on player` in the same window (its one proc charge goes on the next Nature hit before the client shows the aura: a40, i3-20261027-103119) | M | = (D4 for the pick) | es-dragon |
| T6 | the phase switch both ways: no Acid Breath and no curses before the transform; no Corrosive Bolt and no 8-player Rot after it | `bs:385-464` (the phase switch) | masks 14 on 6074805 / 6074806, mask 5 on 6074810 | es-solnius-p1: forbid `start 24839 by 60748` over a..a+40 (a40 step 2; a pulled Wyrm breathes 24839 too, so by entry); es-dragon: forbid `start 56507 by 60748` and aura 56508 applied over t+1..t+30 (the phase-1 Corrosive stack ticks about 15 s past t: start lines only, ar06-20261004-151308) | M | = | es-dragon, es-solnius-p1 |

### 1.8 The sleep, the portals, the wake, "P"

Mark `s` = his yell 30170; mark `w` = aura 25148 removed.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| P1 | the sleep check 12 s after the transform, then every 12 s until under 60 %: no combat movement, passive, not attackable | `bs:244-249`, `bs:263-266` | 6074812 `rs:65` (12000 once, condition 807024 retried every tick) | pushed to 59 % from t+1 (a+13), done before the check at t+12: yell 30170 in t+12..t+16 (the walk home) | M | D7 | es-sleep |
| P2 | within 50 yd of home: a walk home, the sleep on arrival | `bs:260-261`, `bs:483-496` | `rs:151` under 807021, 6074813 `rs:66` | forbid 26638 by 60748; the yell after the walk | M | = | es-sleep |
| P3 | beyond 50 yd: Twin Teleport Visual 26638 on himself, a teleport home, the sleep at once | `bs:254-258` | `rs:148-150` under 807014 | `start 26638 by 60748` once; yell 30170 within 1 s of it | M | = | es-sleep-far |
| P4 | the sleep: attack stop, attackers removed, yell 30170 plus sound, aura 25148, stand state sleep, rooted; the wake at 45 s, the portals at 5 s | `bs:470-481` | generic 6074852 delay 0 `rs:190-195` (root by aura 17507 `rs:195`) | the yell once; aura 25148 on Solnius; `UnitCanAttack` nil | M | D12 | es-sleep |
| P5 | his casts and melee during the sleep | none in s..w: GoSleep's `AttackStop` and `RemoveAllAttackers` (`bs:472-473`) leave no victim, and its `AddUnitState(UNIT_STAT_CAN_NOT_MOVE)` (`bs:478`) is ROOT, STUNNED and FEIGN_DEATH (`UnitDefines.h:360`); `SelectHostileTarget` starts no attack while STUNNED but returns true (`Unit.cpp:8215-8219`), so the victim stays empty and `bs:361` returns before every timer (Call `bs:364-372`, Expulsion, Acid Breath and the curses `bs:387-421`, the Bolt) and before the melee (`bs:467`). The timers stand still (they count only past that gate); the events (the wake 45 s, the portals 5 s, the Dreamer waves) run before it and fire. On the walk home (P2's MovePoint, before GoSleep) he keeps his victim, his timers and his melee | the sleep: masked (6074807 mask 4, 6074810 / 6074811 by phase), melee off from the sleep check: equal; the walk home: the same masks and melee off, where the C++ fights on (D9) | forbids over s+8.5..s+33.5 and s+37..s+44: no `start` 46079 / 46081 / 24839 / 56507 `by 60748`, no `aura+ player` 56510 / 56512 / 56514 / 56508, no `melee by 60748 on player` (One stands beside his home, in reach); the walk home is not read (from beside his home it lasts a few yards) | M | D9 | es-sleep |
| P6 | s+5: three Demon Portals 177243, at each a random major (60743, 60745, 60746, 61212) and a Dreamer, each attacking a random player; repeat 30 s | `bs:289-325` | generic 6074852 delay 5 `rs:196-204` | three create lines of 177243 in s+4..s+6.5; three majors and three 60742; `attack start ... on One` from each | M | = | es-sleep |
| P7 | every 30 s while a major lives: a Dreamer at the first and the third portal | `bs:326-352` | 6074815 `rs:68` (35 then 30 s from the phase start), `rs:157-158` (summon type 4) | two 60742 creates in s+34..s+36.5 | M | D5, D6 | es-sleep |
| P8 | the last major dead: the portals deleted, no more Dreamers | `bs:524-543` | 6074816-6074823 `rs:69-76`, `rs:159-170` | three destroy lines of 177243 within 1.5 s of the third major's death; no 60742 create after it (the pull brings the sanctum's placed trash too, `bs:154-168`, majors of the same entries: the card kills every major and Dreamer in reach) | M | = | es-portals-close |
| P9 | the wake at s+45: aura off, stand, attackable, aggressive, combat movement, attack on a random player, the Rot timer 30 s | `bs:268-288` | generic 6074852 delay 45 `rs:205-213` | aura 25148 removed in s+44..s+46.5; `attack start by 60748 on One` after `w` | M | = | es-sleep |
| P10 | under 40 %: Emerald Rot on 4 random players every 30 s, the timer counting only under 40 % | `bs:423-438` | 6074814 `rs:67` (mask 7: after the wake only), `rs:153-156` | pushed just above 40 % from w+1, then one hit under 40 % (x): the cast `spell 56508 by 60748 ` in x+29..x+32.5, the next 30 s later (the wake sets the timer to 30 s, `bs:286`, and it counts only under 40 %; read by the cast, a refresh shows no `aura+`) | M | D10 | es-late |

### 1.9 The evade and the edges, "B"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| B1 | Solnius's evade: faction 7, not attackable, human, immunities off, the adds gone in 5 s, the portals deleted, auras off, slot 1 = 0 | `bs:100-126`, `bs:70-98` | 6074804 `rs:57`, `rs:105-117` | after One's death in the sleep: the portals' destroy lines, the adds' destroy lines in 4-7 s, `.debug instancedata 1` = 0, `UnitCanAttack` nil | M | = | es-solnius-evade |
| B2 | after an evade in the sleep: combat movement and react state not restored by Reset, so on a second pull he fights in place and never chases | `bs:100-126` vs `bs:247-248` (the wake restores both, `bs:272-273`); `CreatureAI::OnCombatStop` would restore combat movement (`CreatureAI.cpp:438-446`) but only `CreatureEventAI.cpp:1277-1279` calls it; nothing resets the react state | the rows restore by the evade script `rs:105-117` | a second gossip and pull, One walks 20 yd off: Solnius's move line toward One within 3 s (`expect_fail` on C++ worlds naming module defect 5) | M | D13 | es-solnius-evade |
| B3 | entry refused while an encounter is in progress and the group fights | `in:59-65`, `Map.cpp:2573-2578` | the same core check | none: needs a second grouped player outside | U | = | none |
| B4 | a restart mid-lockout: no Save / Load, the slots start at 0 | `in:13-19` (no Save / Load) | `instance_data_slot` `rs:230-241` | none: a restart is refused under the lab lease | U | D23 | none |

### 1.10 The dispel counterparts, "X"

The handler runs on map 807 only (`sp:14`) and adds the counterpart to the cleansed target if it is not there. It is bound by
`spell_template.script_name = spell_hateforge_dispel_counterpart` on 56508, 56510, 56512, 56514 and 56516 (`u0721:210`, on all
five worlds, 6.8). The `aura_event_script` rows of `u1020` run only for a holder with no aura script bound (`u1020:8-9`), so they
are inert while the module is loaded and act only on a rows world, where the module is off (W1). One's debuffs come from S7 and
T5; Pali casts Cleanse (poison, disease, magic) on One.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| X1 | 56508 Emerald Rot (disease) dispelled: 56509 on the target | `sp:9-31`, `sp:38-44` | aura_event_script `u1020:35-39`, conditions `u1020:60-80`, generic ADD_AURA `u1020:116-120` | aura 56509 on One within 1.5 s of Pali's Cleanse | M | = (D18) | es-dispel |
| X2 | 56512 Sanctum Mind Decay (disease): 56513 | the same | the same | aura 56513 on One | M | = | es-dispel |
| X3 | 56514 Dreamfever (poison): 56515 Fever Dream (a stun) | the same | the same | aura 56515 on One | M | = | es-dispel |
| X4 | 56516 Emerald Instability (magic): 56517 has no aura, nothing | the same (`AddAura` of a no-aura spell) | the row and its script deleted (`u1021:70-72`, `u1021:122-124`) | premise: aura 56516 on One right before the Cleanse (its one charge goes on a Nature hit, T5), else not judged; then 56516 gone, no new aura on One within 3 s | M | = | es-dispel |
| X5 | 56510 Bane of Eranikus (curse): 56511 | the same | the same | none: no curse dispel (mage, druid) in the party | U | = | none |
| X6 | outside map 807 nothing | `sp:14` | `u1020:60-80` (map 807) | none: the spells exist only here | E | = | none |

### 1.11 The trash, "Y"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Y1 | all six: Summon Player 26229 when they cannot path | `sc:28-29`, `sc:70-71`, `sc:111-112`, `sc:159-160`, `sc:203-204`, `sc:265-266` | the 01 events `ra:32-45`, condition 84, every 1 s | none: no unreachable spot | U | = (D17) | none |
| Y2 | Dreamer: Dreamstate 56500 on a random attacking player at 10 s, then 10 s | `sc:20`, `sc:31-40` | 6074202 `ra:33` | aura 56500 on One in a+9..a+11.5, again 10 s later | M | = (D15) | es-trash-dragonkin |
| Y3 | Dragonkin: Reflection 27564 on itself at 10 s, then 10 s | `sc:62`, `sc:73-78` | 6074302 `ra:35` | `start 27564 by 60743` count over a..a+30: 2-3 | M | = | es-trash-dragonkin |
| Y4 | Wyrm: Acid Breath 24839 at 20 s then 20 s; Poison Bolt Volley 24099 at 15 s then 15 s | `sc:102-128` | 6074402, 6074403 `ra:37-38` | 24839 in a+19..a+21.5 and 20 s later; 24099 count over a..a+50: 3 | M | = | es-trash-wyrm |
| Y5 | Supressor: Emerald Supression 56501 on a random player at 15 s, then 14 s | `sc:150`, `sc:162-169` | 6121202 `ra:40` | `start 56501 by 61212` in a+14..a+16.5 and 14 s later | M | = | es-trash-scalebane |
| Y6 | Wyrmkin: Acid Spit 26050 at 7 s, then 7 s | `sc:194`, `sc:206-212` | 6074502 `ra:42` | count over a..a+50: 6-8 | M | = | es-trash-wyrmkin |
| Y7 | Wyrmkin: Wyrmkins Venom 56503 on every map player within 5 yd, at 25 s, then 21 s | `sc:195`, `sc:214-233` | 6074505 `ra:46`, `ra:78-79` | One in melee: aura 56503 applied in a+24..a+26.5 and refreshed 21 s later (the a05i3 lesson: a refresh shows as a late fade, read the fade time) | M | = (D16) | es-trash-wyrmkin |
| Y8 | Scalebane: Cleave 19983 at 6 s then 6 s; Scalebane Intimidation 56504 at 25 s then 25 s | `sc:256-281` | 6074602, 6074603 `ra:44-45` | 19983 count over a..a+50: 7-9; 56504 in a+24..a+26.5 | M | = | es-trash-scalebane |
| Y9 | the packs: 72 links to 10 masters, flag 3 (they aggro together; 72 on all five worlds, 6.11) | `b:creature_linking:40` | the same data | pulling 2570733: `attack start ... on One` from its master 2570730 and the master's other four (four 60742) in a..a+3 | M | = | es-trash-dragonkin |
| Y10 | 71 critters (1420, 883) | `b:creature` | the same | none: no script | E | = | none |
| Y11 | the patrols of 2570738, 2570746, 2570819, 2570821 | `b:creature_movement` | the same | none: data | E | = | none |

### 1.12 The instance state, "I"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| I1 | slot 1 (Solnius): 0, 1, 3 | `in:42-54`, `bs:125`, `bs:182`, `bs:193` | `rs:230-241`, the slot writes of `rs:83-117` | S4, H6, B1 | M | = (D21) | es-gossip, es-late, es-solnius-evade |
| I2 | slot 8 (Erennius): 0, 1, 3 | `sc:324`, `sc:338`, `sc:428` | `rs:230-241`, `ra:47-51` | E1, E11, E12, H5 | M | = (D21), D8 | es-erennius, es-erennius-curse, es-erennius-kill, es-hard-end |
| I3 | slots 2-7 (the trash DATA ids) | declared `eh:9-17`, never written | none | none | E | = | none |
| I4 | the rows' own slots 9 (hard mode) and 10 (majors alive) | none (C++ members) | `rs:159-170`, `rs:230-241` | none: internal, seen through H2 and P8 | E | = | none |
| I5 | `GetData64` for slots 1 and 8 | `in:82-93` | none needed | none | E | = | none |

### 1.13 Loot, quests, the chest, "L"

No `creature_questrelation`, `gameobject_questrelation`, `item_required_target` or `spell_script_target` row names a unit of the
raid; no spell of the raid triggers, summons, creates an item or despawns outside the scripts above (`b:spell_template`: the dummy
effects of 56508, 56510, 56512, 56514 and 56516 have no core handler; 26602 is two auras, state immunity 11 and effect immunity
114). The quests of the drops start from the items and end at Keeper Remulos 11832 (41340, 41341), 61326 (40963, 41038) and
61512 (40905); 42005 runs between the objects 2020330 and 2020331 (`20260507184157_world.sql:3055-12591`). Every loot cite is
`u0511`, which replaces both loot tables after the base dump.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | Erennius's loot: 61652 Claw of Erennius 100 % (starts quest 41038), 61198 Small Dream Shard 100 % x5-12, 20381 Dreamscale 80 %, 61197 48 % | `u0511:192727-192730` (60747; 61652 group 0, 20381 group 1, 61197 group 2, 61198 group 3) | the same data | `GetItemCount(61652)` = 1, `GetItemCount(61198)` 5-12; using the Claw opens the quest detail, `GetTitleText()` "The Claw of Erennius" | M | = | es-loot-erennius |
| L2 | Solnius's sure loot: 61215 Head of Solnius (starts 40963), 20381, 61197 | `u0511:192731-192779` (60748, groups 6, 9, 10) | the same | the three counts +1; using the Head opens "Head of Solnius" | M | = | es-loot-solnius |
| L3 | Solnius's quest drops: 41388 Jade Scale of the Dreamer (quest 41341, race 1024, after 41340), 42298 Splinter of Aln (quest 42005, warlocks) | the same, chance -100 in group 0: dropped only to a looter with the quest incomplete and not in a raid group (`Player.cpp:16485`) | the same | `.quest add` takes both for One: it refuses only item-started quests (`Commands.cpp:4138-4182`) and `CanAddQuest` checks only the log slot and the source item (`Player.cpp:14776`), not race, class or the previous quest; then `GetItemCount` 41388 = 1 and 42298 = 1 | M | = | es-loot-solnius |
| L4 | the chance loot: 61444 35 % (starts 40905), 61196 25 %, 30018 1.5 %; groups 1-5 each give one item for sure (ten at 10 %, three groups of six at 16.67 %, five sacks at 20 %), which one is chance | the same | the same | none: chance | E | = | none |
| L5 | the chest 2020042 (type 3, lock 43, restock 30, consumable): one of 61522-61527, 42165 Wail of Ysera 60 %, 61196 100 %, 61197 100 %. Lock 43 is `LOCK_KEY_SKILL` with lock type 13 `LOCKTYPE_OPEN_KNEELING` and skill 0 (`Lock.dbc` of `server\data\dbc`, `DBCStructure.h:439-446`, `SharedDefines.h:924`, `SharedDefines.h:942`): anyone opens it, no key and no skill | `u0508` (template), `u0511:430873-430881` (loot) | the same | One opens it (autoLootDefault=1 plus LootSlot): `GetItemCount` 61196 and 61197 +1, one of 61522-61527 = 1 | M | = | es-hard-end |
| L6 | the chest's looters: the players on the map at its spawn | `GameObject.cpp:149-158`, `GameObject.cpp:201-210`, `GameObject.cpp:2404-2409` | the same core | none: a late looter needs a second player entering after the end | U | = | none |

### 1.14 Objects, the way in, data and leftovers, "O"

| # | Mechanic | Where | Class |
|---|---|---|---|
| O1 | the entrance trigger 5017: raid group, level 60, the Gemstone 50545 | `b:areatrigger_teleport:48`, `b:conditions:45` | U: a raid group; the One-led party enters by `.go xyz` |
| O2 | the exit trigger 5016 to Hyjal | `b:areatrigger_teleport:48` | E: the unbind spot |
| O3 | `map_template` 807: raid, 40, 7 days | `b:map_template:49` | E |
| O4 | the Ghost Gates (type 5) | `b:gameobject:58` | E: decor |
| O5 | the Demon Portal 177243 is the Desolace quest goober (type 10, lock 1239 = key item 14547 Hand of Iruxos, quest 5581 "Portals of the Legion"; the key casts 18762 OPEN_LOCK_ITEM) | `u0508:7372`, `Lock.dbc` | E, DECISION 6 settled: only a player with 14547 and 5581 could use a raid portal, and the use does nothing (no event, data2 0; no script name; 5581's credit is creature 11937, not the object) |
| O6 | no doors, no instance hook rows for 807 | `b:gameobject:58`, `b:instance_hook_script` | E |
| O7 | npc_text 92950 (C++) and 60748 (rows) both show broadcast 60748 | `b:npc_text`, `b:gossip_menu:41` | E (D19) |
| O8 | dead declarations: `SAY_PHASE_1`, `DoAfterTime`, 56502 Emerald Aura | `eh:18`, `eh:64-68`, `eh:27` | E: module defect 6 |
| O9 | the client spell names "Wyrmkins Venom", "Wail of Erennius" (46080), "Emerald Supression" | `b:spell_template` | E: the cards read by id |

### 1.15 Under the loaded module (the rows on a C++ world)

A C++ script found by name wins: the EventAI of `ra` and `rs` never runs on a C++ world, and slots 1 and 8 are the module's
`instance_emerald_sanctum` (the `instance_data_slot` rows `rs:230-241` are read only by the generic store). The dispel rows of
`u1020` run only for a holder with no aura script bound (`u1020:8-9`), and the five dispel spells carry the module's script name
(`u0721:210`, 6.8), so on a C++ world they are inert and the module's handler alone adds the counterpart. Every check here
therefore reads the C++ on i1 / i2 / w2 whether or not the rows were applied there. The creature links (Y9), the loot (L1-L5) and
the chest template are the same on both worlds.

The state each mode's worlds must be in (the lab’s read, 6.1-6.12; 230 is aligning them):
- **C++ worlds (i1, i2, w2)**: the restore state of `rq` / `rr` (Solnius faction 35, unit_flags 0, no `rs` events, slots, gossip
  row or conditions), as i2 and w2 are today. The `ra` trash and Erennius rows may stay (27 events on i2 / w2): the script
  found by name wins. i1 holds the `rs` set today (faction 7, 50 events, 4 slots, the gossip row); 230 runs the restore there.
  That difference does not change the C++: Reset itself sets faction 7 and `UNIT_FLAG_NON_ATTACKABLE_2` (`bs:112-113`).
- **Rows worlds (i3, w1)**: `ra` plus `rs` as on the line, and the dispel rows as `u1020` less `u1021`: 4 `aura_event_script`
  rows (56508, 56510, 56512, 56514) and 4 `generic_scripts` rows (9322001-9322004). Strays deleted: event 6074824 ("below 40 %:
  Emerald Rot", in no file on the line) on i3; the 56516 row and 9322005 (deleted by `u1021:70-72`, `u1021:122-124`) on w1.
- **The es-rows README** carries the C++ restore step (`rq`, `rr`, then the package's own restore), so a C++ world is put back
  by one documented order.

### 1.16 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | Wall and Binding timers | count only while Solnius lives and fights (`sc:349-365`) | count from Erennius's aggro, the condition read at expiry (`ra:56-57`, flags 9, no 0x4000 `ceai.h:123-140`) | **rows wrong**, medium (R1) | E6, E7 |
| D2 | the Curse timer | counts only under 50 % (`sc:398-406`) | counts from aggro (`ra:58`) | **rows wrong**, medium (R1) | E9 |
| D3 | the kill-yell gate | not in his first 3 s of combat, then at most every 3 s, for any victim (`sc:321`, `sc:371`, `sc:413-421`) | the first kill at once, players only (`ra:50`: flags 1, no EFLAG_KILL_ANY_VICTIM 0x100, `ceai.h:123-141`) | **rows wrong**, trivial (R2) | E10 (U) |
| D4 | the random players | every map player (dead and GM too) shuffled, without repeat (`bs:128-152`) | random picks with repeat, aura not present | **rows wrong**, low (R3); equal with one player | S7, T3, T5 (U) |
| D5 | every summon (majors and Dreamers) | TEMPSUMMON_DEAD_DESPAWN (`bs:305`, `bs:316`, `bs:340`) | type 4, timed out of combat (majors `rs:178-189`, Dreamers `rs:157-158`): an out-of-combat despawn is no death, so slot 10 keeps the major and the portals and waves stay | **rows wrong**, low (R4) | P7, P8 |
| D6 | the Dreamer waves | 30 s after the portals (`bs:326-352`) | 35 then 30 s from the phase-2 start (`rs:68`) | **rows wrong**, low (R5) | P7 |
| D7 | the sleep check | every 12 s (`bs:265`) | one event retried every tick (`rs:65`, flags 0) | **rows wrong**, low (R6) | P1 |
| D8 | slot 8 after the hard-mode end | stays 1: `IsEncounterInProgress` true for the lockout (`bs:195-207`, `in:59-65`, `Map.cpp:2573-2578`) | 3 (`rs:104`) | **module wrong**, low (module defect 1) | H5 |
| D9 | casts and melee on the walk home and in the sleep | the walk home (P2's MovePoint) fights on: victim, timers and melee kept; the sleep stops all three (P5: `bs:478`, `UnitDefines.h:360`, `Unit.cpp:8215-8219`, `bs:361`) | masked from the sleep check on (`rs:60`, the phase masks), the walk home included, and melee off at the check: equal in the sleep, not on the walk | **rows wrong**, low: the walk home only (R11 as the `es-rows` README has it; DECISION 7) | P5 (the sleep; the walk not read) |
| D10 | the under-40 % Rot | in phase 2 also before the sleep, timer only under 40 % (`bs:423-438`) | phase 3 only (`rs:67`, mask 7) | **rows wrong**, low (R7) | P10 |
| D11 | the taunt / attack-me immunity | `ApplySpellImmune` (`bs:222-223`) | aura 26602 (`rs:130`) | **rows cannot** until K1 (SPELL_IMMUNITY 101's loader takes only types 2-5, `smgr.h:477-480`, `ScriptMgr.cpp:1743-1765`; the template flag `CREATURE_IMMUNITY_TAUNT`, `Creature.h:88`, is no route: it holds in the human phase too), low; equal in effect (26602 is state immunity 11 plus effect immunity 114), the aura shows in his aura list | T2 (U) |
| D12 | the sleep root | `UNIT_STAT_CAN_NOT_MOVE` (`bs:478`) | aura 17507 Passive Root (`rs:195`) | **rows wrong**, low (R8: SET_ROOTED 155, `smgr.h:710-711`) | P4 |
| D13 | combat movement and react state after an evade in the sleep | not restored (B2: `bs:100-126`, `CreatureAI.cpp:438-446` uncalled); the wake restores both (`bs:272-273`), so the Reset is the defect | restored by the evade script | **module wrong**, low (module defect 5) | B2 |
| D14 | the transform retry | 100 ms (`bs:241`) | 500 ms (`rs:62`) | equal on both within a tick | T1 |
| D15 | the trash timers | `sc` | `ra:32-46` | equal on both | Y2-Y8 |
| D16 | the venom | every player within 5 yd (`sc:214-233`) | `ra:46`, `ra:78-79` | equal on both | Y7 |
| D17 | Summon Player | every update | every 1 s | equal on both | E5, Y1 (U) |
| D18 | the dispel counterparts | `sp:9-31` | `u1020`, `u1021:70-72`, `u1021:122-124` (4 rows each) | equal on both | X1-X5 |
| D19 | the gossip text | 92950 | 60748, the same broadcast | equal on both | S2 |
| D20 | the hard-mode start and the trash join | `bs:159-180` | `rs:83-93` | equal on both | S5, H1 |
| D21 | slots 1 and 8 values | `in:42-54` | `rs:230-241` | equal on both | I1, I2 |
| D22 | the hard-mode end with Erennius and the chest | `bs:195-207` | `rs:94-104` | equal on both | H4 |
| D23 | no Save / Load | `in` | `rs:230-241` | **module wrong**, low (module defect 2) | B4 (U) |
| D24 | the aggro yell | a literal string (`sc:331`) | broadcast 6074750 (`ra:26`) | equal on both (the same text) | E1 |
| D25 | a Rot cycle while Corrosive Bolt is casting | `DoCastSpellIfCan` fails, the timer re-set regardless (`bs:450-462`) | `rs:59` flags 1 | equal on both | S7 |

## 2. Existing cards (read)

Retired 2026-11-28, after the 21 es- cards were green on C++ (w2) and on rows (w1); all seven sat in `test-cases/Emerald-Sanctum/` (`MAP.tsv:147-153`, `INDEX.md:7-8`, `INDEX.md:248-249`, `INDEX.md:254`,
`INDEX.md:562-563`), with flat copies in trt's `Claude outputs/karty/test/`. None is a single mode-agnostic card.

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| es1 (103 lines, rows, i3) | Erennius alone: aggro yell, Call, Volley, Howl, no Wall, death yell, slot 8 | partly: no kill yell, curse or Summon Player (its own header, line 14); a twin | **drop**, covered by es-erennius, es-erennius-curse, es-erennius-kill |
| es1c (102, C++, i2) | es1's clauses on a C++ world | the same | **drop**, the same |
| ar06 (177) | step 1 easy (Erennius `.damage 600000`, gossip, slot 1, Corrosive, Call, no Expulsion, death yell, slot 1 = 3); step 2 hard (Expulsion, Rot, Acid, the four curses, sleep yell, Dreamers, majors, aura 25148, death yells) | partly: eyes clauses (the dragon, the portals, the adds gone, the chest, Erennius gone), `.aoedamage`, no timing windows | **drop**, covered by es-gossip, es-solnius-p1, es-solnius-hard, es-dragon, es-sleep, es-hard-end, es-late |
| a40 (236, rows, i1) | ar06 generated for a rows world | as ar06 | **drop**, the same |
| a40c (234, C++, i2) | ar06 generated for a C++ world | as ar06 | **drop**, the same |
| a05 (82) | the Wyrmkin venom, two steps with a module toggle | partly: the toggle is gone from the line | **drop**, covered by es-trash-wyrmkin |
| a05i3 (66, rows, i3) | the venom on a rows world | yes for Y7 (afflicted 24.6 s, faded 70.6 s) | **drop**, covered by es-trash-wyrmkin |

Clause mapping: ar06 / a40 / a40c step 1 to S1-S9, E11, H6; step 2 to H1-H4, S7, T4-T6, P4, P6, P9, H6; their eyes clauses to
the wire reads of T1 (display), P6 / P8 (GO create and destroy), B1, H4 (Erennius's destroy, the chest's create). Their
negatives: a40 step 1's forbids (no 30174, no Favor of Erennius in an easy kill) to H4's negative in es-late; a40 step 2's
forbid of Solnius's Acid Breath before the transform to T6 in es-solnius-p1; a40's wire read of 56516 to T5. es1 / es1c to
E1-E4, E8, E11. a05 / a05i3 to Y7.

## 3. Gap classes (every E and U line)

- **E** (21): W1, W3 (start-up only); E13, E14 (initial value, data); S10 (melee); T3 (one player); X6 (map-only); Y10, Y11
  (data); I3, I4, I5 (internal); L4 (chance); O2-O9 (data and leftovers).
- **U** (8): E5, Y1 (no unreachable spot); T2 (no taunter); X5 (no curse dispeller); B3 (a second player outside); B4 (a restart,
  refused under the lab lease); L6 (a late looter); O1 (a raid group for the trigger); the 3-s gate of E10 (D3) is a U part of an
  M row (a kill in his first 3 s needs a second victim), and so is X4 when no 56516 is left on One at the Cleanse.

## 4. Party

One, Alliance, level 60, `.god on` for every fight; heals by `.modify hp` (it sets max too: on One only, never on a boss); the
bosses' health only by `.damage` pushes (`.damage 30000` every 1 s until `trtpct()` passes the gate). One dies only in
es-erennius-kill and es-solnius-evade (`.god off`). 20 cards are One alone. **es-dispel** needs One and Pali grouped (t1_char
`group` / `group_member` rows: One 1, Pali 4) so both enter the same instance; Pali casts Cleanse on One.

### 4.1 Character and faction

Lead: One (Alliance) on every card. The green dragonflight is hostile to both factions and the raid is entered from Hyjal by
both: neutral content, so One leads.

## 5. Card plan (21 cards)

Prefix `es-` (free: no hit in the test-case folders, `MAP.tsv`, `INDEX.md`, the flat cards). Every card: one file for both
modes, C++ run on i1 / i2 / w2, rows run on i3 / w1, lab = false. Checks the rows miss today carry a per-world `expect_fail` on
i3 / w1 naming the R item; it is lifted when that R is applied and its run is green. H5 and B2 carry `expect_fail` on the C++
worlds naming module defects 1 and 5. The worlds are in the state of 1.15 before a run.

| Card | Folder | Lead | Rows covered | Setup (one line) | Lab need | Est |
|---|---|---|---|---|---|---|
| es-erennius | `Erennius` | One | W2, E1-E4, E8 | unbind, `.go creature 2570746`, face and walk legs into melee | none | 100 s |
| es-erennius-curse | `Erennius` | One | E9, E11 | es-erennius's entry, a push to 49 % at e+5, hold to e+100, then `.damage` to death | none | 130 s |
| es-erennius-kill | `Erennius` | One | E10, E12 | es-erennius's entry, `.god off` at e+5, One dies | none | 70 s |
| es-erennius-first | `Erennius` | One | E6 (D1) | es-erennius's entry, hold 40 s, then face and walk legs to Solnius (he follows), the gossip | none | 130 s |
| es-gossip | `Solnius` | One | S1-S5, I1 | unbind, `.go creature 2570746`, `.damage` him dead, `.go xyz 3305 3042 25.3 807`, the gossip | none | 70 s |
| es-solnius-p1 | `Solnius` | One | S6-S9, T6 (no Acid Breath before the transform) | es-gossip's entry, melee hold to a+40, no push | none | 80 s |
| es-solnius-hard | `Solnius` | One | H1-H3, E7 | unbind, `.go xyz 3305 3042 25.3 807` (Erennius alive, not pulled), the gossip, melee hold to a+75 | none | 110 s |
| es-hard-end | `Solnius` | One | H4-H6, L5 | es-solnius-hard's entry, `.damage` Solnius dead at a+10, loot the chest | none | 90 s |
| es-dragon | `Solnius` | One | T1, T4-T6 | es-gossip's entry, a push to 89 % at a+3, hold to t+30 | none | 80 s |
| es-sleep | `Solnius` | One | P1, P2, P4-P7, P9 | es-dragon's entry, a push to 59 % at t+1, hold to w+5 | none | 130 s |
| es-sleep-far | `Solnius` | One | P3 | es-gossip's entry, walk legs 60 yd west from his home (he follows), pushes to 89 % then 59 % | none | 90 s |
| es-portals-close | `Solnius` | One | P8 | es-sleep's entry to s+6, `.damage` the three majors dead one by one, hold to s+40 | none | 110 s |
| es-late | `Solnius` | One | P10, H6, I1, H4's negative (the easy kill) | es-sleep's entry to `w`, a push to 39 % at w+1, hold to w+65, `.damage` to death, hold to d+25 | none | 175 s |
| es-solnius-evade | `Solnius` | One | B1, B2 | es-sleep's entry to s+8, `.god off`, One dies; `.revive`, a second gossip | none | 120 s |
| es-dispel | `Solnius` | One | X1-X4 | One and Pali grouped, es-gossip's entry for both; Pali cleanses One after S7's Rot and after T5 | none | 130 s |
| es-trash-wyrmkin | `_trash` | One | Y6, Y7 | unbind, `.go creature 2570739`, melee hold 50 s, `.damage` the pack dead one by one. The pack (master 2570744) is two Wyrmkins (2570739, 2570740), one Dragonkin and three Dreamers: Y6's count by 60745 doubles (12-16), Y7 reads the first application | none | 80 s |
| es-trash-scalebane | `_trash` | One | Y5, Y8 | unbind, `.go creature 2570778` (the master; 2577557, 2570776, 2570780, 2570782 linked: one Supressor, one Wyrmkin, two Dragonkins), melee hold 50 s | none | 80 s |
| es-trash-wyrm | `_trash` | One | Y4 | unbind, `.go creature 2570738`, melee hold 50 s | none | 80 s |
| es-trash-dragonkin | `_trash` | One | Y2, Y3, Y9 | unbind, `.go creature 2570733` (linked to the master 2570730 with four Dreamers), melee hold 30 s. Two Dragonkins: Y3's count by 60743 doubles (4-6); four Dreamers: Y2 reads the first 56500 on One | none | 60 s |
| es-loot-erennius | `Erennius` | One | L1 | es-erennius's entry, `.damage` to death, loot | none | 70 s |
| es-loot-solnius | `Solnius` | One | L2, L3 | `.quest add 41341`, `.quest add 42005`, es-gossip's entry, `.damage` Solnius dead, loot | none | 90 s |

"Unbind" means `.go xyz 4819.1 -1746.3 1157.0 1` and `.instance unbind 807`. "`.go creature <guid>`" / "`.go xyz ... 807`" then
lands in a fresh instance. Every pull is played (One walks in or swings), every read is `.npc aiinfo` (W2) first. A walk to a
creature is face plus walk legs: FollowUnit refuses creatures. No `.aoedamage`; kills one by one.

**Parts.** One part: **part 1 of 1 (Erennius, Solnius)**. The C++ runs wait on nothing but H5 and B2 (module defects 1 and 5,
both `expect_fail` there). The rows side waits on the rows package `es-rows` (R1-R9, R11) and on core item **K1** for R10 (D11,
no card reads it).

**Within one world.** Each card needs a fresh instance: one character's unbind gives his own, so with the One-led party the cards
on one world run one after another (all es- cards "not with" one another under One; es-dispel also holds Pali). Nothing is global
state: no card needs a world alone.

**Split.** Already cut: one mechanic group per card; no card is longer than about 3 min (es-late).

### 5.1 Card spec (the builder's notes)

- Marks: `e` (Erennius's attack start on One), `g` (yell 30169), `a` (Solnius's attack start on One), `t` = a+12 (1.7), `s` (yell
  30170), `w` (aura 25148 removed from Solnius), `d` (yell 30171), `x` (yell 30173).
- Windows: the C++ timer plus 1.5 s on the upper edge and minus 1 s on the lower; spell reads are `start <id> by <entry>`.
- A triggered spell has no start line: T5 and the counterparts X1-X4 are judged by the auras on One, and 56516 (which a Nature
  hit takes before the client shows it) by its wire hit line `spell 56516 by 60748 hit on player` (a40).
- A timer that waits while the boss casts or chases (S6, S8, E2, E3, H2) is judged as a count over a window, never as a gap.
- A premise is a yes/no Lua test (`UnitCanAttack`, `GetGossipOptions`, `GetItemCount`), printed as 1 / nil.
- Loot: `autoLootDefault=1` plus `LootSlot` for each slot; read by `GetItemCount` before and after.
- Every Solnius pull brings all the living trash (S5): One is god, the reads are by entry, the run ends by leaving the instance.
- `expect_fail` on i3 / w1, per check, naming R1 (E6, E7, E9), R5 (P7's 60742 window), R6 (P1's yell window if the tick retry
  moves it), R7 (P10), R8 (none read), R11 (none read: the walk home; P5's sleep is equal). On i1 / i2 / w2: module defect 1 (H5), module defect 5 (B2).
- No eyes clauses: the dragon is the `.npc info` display line, the portals and adds are create / destroy lines, Erennius's leave
  is his destroy line.
- `depends`: `core:modules/mod-emerald-sanctum/`, `rows:<stamp of es-rows>`, `trt:crates/trt/`.

## 6. Open checks (the lab, read-only)

One DB read per line, per world (i1, i2, i3, w1, w2). the lab ran 6.1-6.12 as written on 2026-11-25 (raw output
`<wow>\scratch\es627\<world>.txt`); the answers are folded in below and into 1.15.

1. `SELECT entry, ai_name, script_name, faction, unit_flags FROM creature_template WHERE entry IN (60742,60743,60744,60745,60746,60747,60748,61212)`.
   Read: all EventAI plus the script names; 60748 faction 7 / unit_flags 65536 on i1, i3, w1, faction 35 / 0 on i2, w2 (i1 is
   restored, 1.15).
2. `SELECT id, creature_id FROM creature_ai_events WHERE creature_id IN (60742,60743,60744,60745,60746,60747,60748,61212)`: only `ra` / `rs` ids on rows worlds.
   Read: 50 on i1 and w1, 51 on i3 (the stray 6074824), 27 (`ra` only) on i2 and w2.
3. `SELECT * FROM instance_data_slot WHERE map = 807`: the `rs:230-241` rows on rows worlds. Read: 4 on i1, i3, w1; 0 on i2, w2.
4. `SELECT * FROM aura_event_script WHERE spell_id BETWEEN 56508 AND 56516`: the four `u1020` rows (56516 gone). Read: 4 on i1,
   i2, i3, w2; 5 on w1 (56516 still there, deleted by `u1021:70-72`).
5. `SELECT id, command, datalong FROM generic_scripts WHERE id BETWEEN 9322001 AND 9322005`: 4 (9322001-9322004). Read: 4, and 5
   on w1 (9322005, deleted by `u1021:122-124`).
6. `SELECT * FROM conditions WHERE condition_entry IN (84,8503,30003,43001,129001,229241,329042,807003,807011,807013,807014,807015,807016,807019,807020,807021,807022,807023,807024,807025,807026)`.
   Read: all 21 on i1, i3, w1; 10 on i2, w2.
7. `SELECT * FROM gossip_menu_option WHERE menu_id = 41394`. Read: one row (action 6074890, condition 43001) on i1, i3, w1; none
   on i2, w2.
8. `SELECT entry, script_name FROM spell_template WHERE entry BETWEEN 56508 AND 56517`: `spell_hateforge_dispel_counterpart` on
   56508, 56510, 56512, 56514, 56516 (`u0721:210`), empty on the five counterparts. Read: so on all five worlds.
9. The free range 8070101-8070299: `SELECT COUNT(*)` on `creature_ai_events`, `creature_ai_scripts`, `generic_scripts`, `conditions`, `broadcast_text`: 0.
   Read: 0 on all five.
10. `SELECT entry, type, data0, data1 FROM gameobject_template WHERE entry IN (177243, 2020042)`. Read: 177243 type 10, 1239,
    5581; 2020042 type 3, 43, 2020042, on all five.
11. `SELECT COUNT(*) FROM creature_linking l JOIN creature c ON c.guid = l.guid WHERE c.map = 807`: 72. Read: 72 on all five.
12. `SELECT guid, position_x, position_y, position_z FROM creature WHERE guid IN (2570721, 2570746, 2570733, 2570738, 2570739, 2570778)`.
    Read: all six, the same on all five (2570733 at 2865.23 3000.86 24.25, 2570738 at 2847.07 3039.03 21.62, 2570739 at
    2918.95 3021.00 25.55, 2570778 at 3053.29 3164.31 25.73).
13. After the lab’s alignment, 6.1-6.7 again on i1, i3 and w1: i1 as i2 / w2; i3 50 events; w1 4 and 4 in 6.4 / 6.5.

## 7. Notes for the first runs, lab questions

- The trash flood: the farthest trash is about 470 yd from Solnius; the first run notes when it arrives (no check depends on it).
- es-dispel: Pali's Cleanse removes one poison, one disease and one magic effect per cast; the curse (X5) stays U. 56516 may be
  gone before the Cleanse (X4's premise).
- Y7: One must stay within 5 yd of the Wyrmkin's centre (`GetDistance3dToCenter`); the melee hold does it.
- The chest's lock 43 needs no key and no skill (L5): One's use is the generic open, a short kneeling cast; loot as 5.1.
- `.quest add 41341` and `.quest add 42005` work for One (L3): neither the previous quest 41340 nor race or class is checked.
- The `.npc info` reply's display wording is taken from the first run's chat and fixed in the card.
- The client names "Wyrmkins Venom", "Wail of Erennius", "Emerald Supression" differ from the module's constants: read by id.
- Quest 5581 on the Demon Portal (O5) needs no run.
- No LabScale: no module timer calls `LabScaled` and the EventAI does not, so `.debug timescale` changes nothing here; every
  card runs on the real clock.

## 8. Coverage check (Opus)

### 8.1 Every row to its card

M rows and their card: W2 every card; E1-E4, E8 es-erennius; E9, E11 es-erennius-curse; E10, E12 es-erennius-kill; E6
es-erennius-first and es-solnius-hard; E7, H1-H3 es-solnius-hard; S1-S5 es-gossip; S6-S9 es-solnius-p1; H4-H6, L5 es-hard-end
(H4's negative and H6 also es-late); T1, T4-T6 es-dragon (T6 also es-solnius-p1); P1, P2, P4-P7, P9 es-sleep; P3 es-sleep-far; P8 es-portals-close; P10 es-late; B1, B2 es-solnius-evade;
X1-X4 es-dispel; Y6, Y7 es-trash-wyrmkin; Y5, Y8 es-trash-scalebane; Y4 es-trash-wyrm; Y2, Y3, Y9 es-trash-dragonkin; I1 es-gossip,
es-late, es-solnius-evade; I2 the Erennius cards and es-hard-end; L1 es-loot-erennius; L2, L3 es-loot-solnius.

### 8.2 Module defects, rows defects, the rows package

Module defects (a fix on a branch off fork/1181dev; each behaviour change copied into the rows in the same package):
1. Slot 8 left at 1 after the hard-mode end (`bs:195-207`): the instance reports an encounter in progress for the lockout (D8).
   Low.
2. No Save / Load in the instance script (`in`): slots 1 and 8 are not kept across a restart (D23). Low.
3. `m_pInstance` dereferenced unchecked (`sc:349`, `bs:170`, `bs:195`). Low.
4. `GetRandomPlayers` takes every map player, dead and GM included (`bs:128-152`); the resize when fewer players is a no-op. Low.
5. Reset does not restore combat movement or the react state (`bs:100-126` vs `bs:247-248`; the wake does, `bs:272-273`): after
   an evade in the sleep he never chases on the next pull (D13, B2). Low.
6. Dead declarations: `SAY_PHASE_1`, `DoAfterTime`, 56502 (`eh`). Trivial.
7. The aggro yell is a literal string (`sc:331`), not a broadcast text. Trivial.
8. `rd:3`, `rd:11` carry task tokens; `rd:22-23` ("Solnius keeps faction 35 and no events") is stale since `rs`. Doc.

Rows defects: D1, D2, D3, D4, D5, D6, D7, D9, D10, D12 (rows wrong); D11 (rows cannot until K1); `ra:10` ("Map 807 keeps
instance_emerald_sanctum and Solnius (the core)") is stale; the `rs` header says the dispel counterpart is not written, stale
since `u1020`; the headers `ra:1-12`, `rs:1-20` and every `rs` comment carry task tokens (the rule: no task names in code). Data
note, no defect: O5 (the raid portal is the Desolace quest goober; its use does nothing in the raid).

**Rows package `es-rows`**, ids **8070101-8070299** (free in fork/1181dev `sql/` and `modules/`, in fork/tc/cards-new-way and in
trt; 6.9 confirms per world; under the mediumint cap 16777215), with a restore:
- R1 flag 0x4000 TIMER_COUNT_COND on 6074710, 6074711, 6074712 (`ceai.h:123-140`): the timers count only while the condition
  holds (D1, D2).
- R2 the kill-yell gate (D3), a row form today: his aggro event also sets a phase (SET_PHASE 44), a new 3000 ms non-repeat timer
  in that phase sets it back, and 6074704 masks that phase (the inverse phase mask) and gains EFLAG_KILL_ANY_VICTIM 0x100, as the
  C++ yells for any victim.
- R3 the random picks without repeat over every map player (D4), a row form today: each pick a step with target type 36
  TARGET_T_UNIT_PASSING_CONDITION, param1 0 (the whole map), param2 0x11 (players, random; no 0x8, as the C++ takes GMs too), the
  step's condition "the aura not on the target" (Rot, the four curses), one step per pick (8, 2 per curse, 4); the one-pick
  steps (the threat at the transform, the wake's attack, each add's attack) take 36 without the aura condition.
- R4 every summon as type 7, dead despawn: the twelve majors `rs:178-189` and the Dreamers `rs:157-158` and of the portals (D5).
- R5 the Dreamer waves timed from the portals, 30 s (D6).
- R6 the sleep check as a repeatable 12 / 12 event with the condition on its steps (D7).
- R7 the under-40 % Rot in phase 2 as in the C++, with 0x4000 (D10).
- R8 SET_ROOTED 155 in place of aura 17507 (D12).
- R9 the comments: strip the task tokens (`ra`, `rs`, the README), fix `ra:10`, the `rs` dispel line and `rd:22-23`.
- R10 D11 after core item K1.
- R11 the walk home and the sleep (D9), as the `es-rows` README has it: the walk home (phase 2) fights on as the C++ does (no
  melee off at the sleep check; Call, Expulsion, Acid Breath, the curses and the Rot count in it); the sleep (6074852 delay 0,
  GoSleep) is a phase 4 with COMBAT_HOLD 106 1 and CLEAR_TRACKING 8 and every Solnius timer masked in it (6074805-6074814), and
  the wake releases the hold (106 0) before its random attack (DECISION 7).

Core item:
- **K1** SPELL_IMMUNITY 101 gains `IMMUNITY_EFFECT` (0) and `IMMUNITY_STATE` (1), datalong2 then one effect or aura type (114,
  11) rather than a mask: the loader (`ScriptMgr.cpp:1743-1765`) and the command (`ScriptCommands.cpp:4407-4432`) take only types
  2-5 today. Generic, no raid ids; it lets the rows apply the taunt and attack-me immunity as `ApplySpellImmune` does.

To the owner: nothing (R2 and R3 have row forms); the reviewer rules DECISION 7.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | the yells on no line or a second one; every spell read on a late first line or a count off its range; E6 on a Wall before s+34 (D1 on rows); E9 on a Curse before p+80; H5 on 1; P5 on any cast or swing of his in s+8.5..s+33.5 or s+37..s+44 (the old reading of the C++); B2 on no chase (C++ today); P7 on Dreamers outside s+34..s+36.5; P8 on a Dreamer after the last major; X1-X3 on no counterpart aura; H4's negative on a 30174 or a chest in an easy kill |
| 2. GM-set vs played | played: the walks, the pulls, the gossip, One's melee, Pali's Cleanse, the loot; GM-set: the hops, the unbind, god mode, `.damage`, `.quest add`, `.revive` |
| 3. places a player cannot reach | none: the halls and Solnius's room |
| 4. which world | W2 on every card (`.npc aiinfo` on the subject) |
| 5. shortcut kills | `.damage` over the health (JustDied runs as at a real kill); the trash one by one |
| 6. anchored windows | every window hangs on a mark of 5.1, never on the clock alone |
| 7. scaled | none: no `LabScaled` timer in the module or the EventAI |
| 8. what the cards do not see | the E and U rows (section 3); the multi-player picks (D4); the taunt immunity (D11) |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on rows worlds the script-not-found lines are the start's |
| 10. staleness | `depends` as 5.1 |
| 11. Setup does only its subject | one unbind, one hop, the premises, `.god on`; the pushes that reach a phase are judged steps |
| 12. the lead's faction | One (Alliance): neutral content (4.1) |

## DECISIONS (for the reviewer; the default first)

1. Old cards: default **drop all seven** (es1, es1c, ar06, a40, a40c, a05, a05i3, with their flat copies) once the es- cards are
   green on both modes; alternative keep ar06 until es-hard-end is green.
2. D8: default fix the module (slot 8 = 3 at the hard-mode end), the rows already do it; alternative change the rows to 1.
3. Module defects 1-5: default one branch off fork/1181dev, the rows following in es-rows; alternative only 1 and 3.
4. D11: default file K1 and keep the aura 26602 bridge; alternative accept the aura as equal in effect.
5. R2 / R3: settled, both have the row forms of 8.2; nothing goes to the owner.
6. O5 (the Desolace quest goober as the raid portal): settled, leave it (its use does nothing in the raid, O5); alternative a
   copy template without the quest.
7. D9: settled from the code, nothing to rule: the rows follow the C++ (R11): the walk home fights on, the sleep neither casts
   nor swings. (2026-11-25: the old default "keep the timers in the sleep" and its alternative "rule the C++ wrong, a sleeping
   boss that casts" both rested on the wrong reading of P5; see the correction below.)

## Counts

90 mechanic rows: M 61, E 21, U 8.

| Class | Rows |
|---|---|
| M (61) | W2, E1-E4, E6-E12, S1-S9, H1-H6, T1, T4-T6, P1-P10, B1, B2, X1-X4, Y2-Y9, I1, I2, L1-L3, L5 |
| E (21) | W1, W3, E13, E14, S10, T3, X6, Y10, Y11, I3-I5, L4, O2-O9 |
| U (8) | E5, T2, X5, Y1, B3, B4, L6, O1 |

D: 25:

| Kind | Count | D |
|---|---|---|
| rows wrong | 10 | D1-D7, D9, D10, D12 |
| rows cannot (until core item K1) | 1 | D11 |
| module wrong | 3 | D8, D13, D23 |
| open | 0 | |
| equal on both | 11 | D14-D22, D24, D25 |

Cards: 21 new, 0 rewritten, 7 removed (es1, es1c, ar06, a40, a40c, a05, a05i3), 0 kept. Parts: 1 (part 1 of 1). Module defects:
8 (low 5, trivial 2, doc 1). Rows package: needed (`es-rows`, R1-R11, ids 8070101-8070299; core item K1 for R10). Open
checks: 13 (6.1-6.12 read by the lab on 2026-11-25; 6.13, the re-read after the alignment, open).

## Review (Opus, 2026-11-25)

**Verdict: GO.** Read against fork/1181dev 10fcd26b8 (the module, `ra` / `rs` / `rq` / `rr`, `u0505`-`u0511`, `u0721`, `u1020` /
`u1021`, the base rows, `ScriptMgr.h`, `ScriptMgr.cpp`, `ScriptCommands.cpp`, `CreatureEventAI.h`, `Unit.cpp`, `ScriptedAI.cpp`,
`CreatureAI.cpp`, `Player.cpp`, `Commands.cpp`, `Lock.dbc`) and the lab’s read of the five worlds. Coverage is whole
(every AI class, timer, phase, spell, yell, summon, slot, loot group, quest and object has a row; no raid spell summons or
creates outside the scripts); 44 cites spot-checked, the wrong ones fixed below; `es-` and 8070101-8070299 are free (the folders,
`MAP.tsv`, `INDEX.md`, the flat cards, `git grep` on the line, 6.9). Nothing blocks the cards; the rows side waits on `es-rows`
and K1 as 8.2 says, the C++ side on module defects 1 and 5 (`expect_fail`). Changes:

1. X1-X5, 1.15, 6.8: the dispel rows are inert under the module because the five spells carry the script name (`u0721:210`) and
   the core skips a holder with a bound aura script (`u1020:8-9`), not because of "no counterpart" conditions.
2. 1.15: the state each mode's worlds must be in (C++ worlds the `rq` / `rr` restore, rows worlds `ra` + `rs` with 4 + 4 dispel
   rows, the strays 6074824 on i3 and 56516 / 9322005 on w1); i1's faction 7 is harmless (`bs:112-113`); the es-rows README
   carries the C++ restore step.
3. Y9, 6.11: 72 links to 10 masters, not 78 / 15 (`b:creature_linking:40`, all five worlds).
4. X4, D18, 6.4, 6.5: `u1021:70-72` and `u1021:122-124`; 4 rows each, w1 drifted.
5. Section 6: the lab’s answers folded in; 6.13 added (the re-read after the alignment).
6. D3: the rows also yell for players only (no EFLAG_KILL_ANY_VICTIM 0x100); R2 gets a row form (a 3 s phase on aggro).
7. D4 / R3: a row form today (target type 36 over the map's players, random, "aura not present"); nothing to the owner.
8. D5 / R4: the majors are type 4 too (`rs:178-189`); an out-of-combat despawn keeps slot 10 and the portals.
9. D9 settled from the code (open → rows wrong, R11, DECISION 7): the C++ fights on during the walk home and neither casts nor
   swings in the sleep (`bs:478`, `UnitDefines.h:360`, `Unit.cpp:8215-8219`, `bs:361`); P5 is a judged forbid. Corrected
   2026-11-25, see below.
10. D13 settled (open → module wrong, defect 5): nothing calls `CreatureAI::OnCombatStop` for a ScriptedAI and nothing resets the
    react state; B2 judged, `expect_fail` on C++.
11. D11 kept rows cannot: 26602 is exactly state immunity 11 plus effect immunity 114; the template flag is no route; K1 named
    as types 0 / 1 in command 101 (`ScriptMgr.cpp:1743-1765`).
12. T5 / 5.1: 56516 is read by its wire hit line (its charge goes on a Nature hit, a40); X4 gets a premise.
13. T6 / H4: the old cards' negatives (no Acid Breath before the transform; no 30174 or chest in an easy kill) to es-solnius-p1
    and es-late.
14. L1-L5: cites to `u0511` (it replaces the base loot); the sure group items; the quest givers.
15. L3 / note 7: `.quest add` takes 41341 without 41340 and 42005 for any class (`Commands.cpp:4138-4182`, `Player.cpp:14776`).
16. L5 / note 7: lock 43 is a skill-0 kneeling open, no key, no skill (`Lock.dbc`); L5 stays M.
17. O5 / DECISION 6: settled, the portal's use does nothing in the raid (no event, no script, 5581 credits creature 11937).
18. The trash cards: the packs of 2570739 and 2570733 hold two Wyrmkins and two Dragonkins, so those counts double.
19. Cites: S1 `bs:112-113`, S2 `bs:553-563`, S10 `bs:467`, P2 `bs:260-261`, `bs:483-496`, P3 `bs:254-258`, T5 `bs:396-417`,
    O8 in its own order.

Counts now: M 61 / E 21 / U 8; D 25: rows wrong 10, rows cannot 1 (K1), module wrong 3, open 0, equal 11. Cards: 21 new, 0
rewritten, 7 removed, 0 kept; 1 part. Module defects 8. Left for the lab: the alignment (the restore on i1, the strays on i3 and
w1), then 6.13.

## Correction (2026-11-25, P5 / D9 / R11 / DECISION 7)

The review's first reading of P5 ("the C++ keeps casting and meleeing in the sleep: `bs:361` re-acquires its top",
`Unit.cpp:8206-8219`, `sai.cpp:47-60`) was wrong. GoSleep's `AddUnitState(UNIT_STAT_CAN_NOT_MOVE)` (`bs:478`) carries the
STUNNED bit (`UnitDefines.h:360`), and `SelectHostileTarget` skips `AttackStart` while STUNNED (`Unit.cpp:8215-8219`); after
`AttackStop` the victim stays empty, so `bs:361` returns before every timer and the melee. Found by the `es-rows` review (its
GO-review "Fixed in this review" item 2). P5, D9, R11, 5.1, 8.3 and DECISION 7 now say: the walk home fights on, the sleep
holds still. D9 stays rows wrong (the old rows mask the walk home too), low; the counts do not change. es-sleep's Calls step
(a count of Call in the sleep, `expect_fail` on rows) became two forbids, Asleep and Still asleep, judged on both modes.
