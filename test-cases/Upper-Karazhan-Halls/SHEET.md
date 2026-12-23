# Upper Karazhan Halls (map 814): the audit sheet

Opus 5.5, 2026-11-27 (board UK1, EPIC15.3). Same structure as `test-cases/Emerald-Sanctum/SHEET.md` and
`test-cases/Onyxias-Lair/SHEET.md`. The rule: a raid is covered by its module, every boss, scripted NPC and object; measure the
C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong). Row ids
(G4, N8, C13 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of 1.16.

It covers the whole module `modules/mod-upper-karazhan-halls` (`ld:9-35`, `rd`): **Keeper Gnarlmoon 61939** (moons, the two owl
intermissions, the Blood Ravens), **Anomalus 61951** (three health-scaled timers at the players who are not his victim, the
Unstable Magic Zone 59996), **Highlord Kruul 59991** (Remorseless Strikes as his melee, the Mark, the Nether Infernals, the
enrage at 25 %), **Echo of Medivh 61958** (the interrupt punishment, three health phases, the Shades), **the Kings Council**
(King 59967, Knight 59968, Rook 59970, Bishop 59971, the Pawns 59972 and the Ghastly Horsemen 59969), **Sanv Tas'dal 59981**
(four phases, the three Rift Portals 59973 and their draenei 59974-59979), **Incantagos 61946** (the four Ley-Seeker watchers,
the Affinities, phase 2 under 40 %) and the twelve spell and aura scripts of `sp`. **There is no instance script**: map 814 has
an empty script name (`b:map_template`, 1.2) and the module has no `instance_*` file; nothing keeps a boss state, a door or a
slot. The rest of the raid is data: the creature templates, the base EventAI of the unscripted adds (the owls, the Ley-Seeker,
the Nether Infernal), the loot and its quests, three quest books, doors and collision.

The rows today (`ra`, plus the spell rows of `u262`, the aura rows of `u263`, the Bomb falloff of `uab` and Kruul's Call of
`u264`) copy every unit. They differ from the C++ in the moon split, the Anomalus bands and pick, the Echo interrupt rule, the
King's Fury queue, Redemption's pick, the Bishop's bolt range, Kruul's enraged timers, the Echo's Gaze timer, two whole-second delays, the damage school
of Feedback and Hatred, and some trivial edges (1.16). No timer of the module calls `LabScaled` (`LabScale.h:20`; grep of the
module: no hit) and the EventAI never calls it, so every card here runs on the real clock: **lab = false**.

The PC MariaDB was not read (no credentials on this side, `reference_pc_db_password_closed`): the facts are from the files at
the line sha and from the lab’s reads of both lab worlds (w2, w1; Windows lab only) on 2026-11-27, section 6; 1.15 gives the
state each mode's world must be in. The Opus review (end of the file) checked every cite against the code.

## Sources

All C++ and SQL at **fork/1181dev 67a10ab57** (worktree `<wow>\scratch\wt-ukh-sheet`, branch `cards/ukh-sheet`). Abbreviations:

| Tag | File | Lines |
|---|---|---|
| `bg` | `modules/mod-upper-karazhan-halls/src/boss_keeper_gnarlmoon.cpp` (Gnarlmoon, Blood Raven) | 156 |
| `ba` | `modules/mod-upper-karazhan-halls/src/boss_anomalus.cpp` (Anomalus, Unstable Magic Zone) | 159 |
| `bu` | `modules/mod-upper-karazhan-halls/src/boss_kruul.cpp` | 171 |
| `be` | `modules/mod-upper-karazhan-halls/src/boss_echo_of_medivh.cpp` | 152 |
| `bk` | `modules/mod-upper-karazhan-halls/src/boss_kings_council.cpp` (Bishop 30-162, Rook 164-275, Knight 277-377, King 379-487) | 514 |
| `bs` | `modules/mod-upper-karazhan-halls/src/boss_sanv_tasdal.cpp` (Sanv 30-205, Rift Portal 207-286) | 303 |
| `bi` | `modules/mod-upper-karazhan-halls/src/boss_incantagos.cpp` | 295 |
| `sp` | `modules/mod-upper-karazhan-halls/src/upper_karazhan_halls_spells.cpp` | 308 |
| `ld` | `modules/mod-upper-karazhan-halls/src/mod_upper_karazhan_halls_loader.cpp` | 36 |
| `rd` | `modules/mod-upper-karazhan-halls/README.md` | 44 |
| `cf` | `modules/mod-upper-karazhan-halls/conf/mod-upper-karazhan-halls.conf.dist` | 13 |
| `ra` | `sql/d6/upper_karazhan_halls_as_rows.sql` (every scripted unit) | 561 |
| `rr` | `sql/d6/upper_karazhan_halls_restore.sql` | 59 |
| `u262` | `sql/database_updates/world/20261020114515_world.sql` (spell_scripts, conditions 9262001-9262009, generic 9262001-9262099, effect 77) | 147 |
| `u263` | `sql/database_updates/world/20261020152226_world.sql` (aura_event_script 51100, 51087, 51166; generic 9263001-9263006) | 128 |
| `uab` | `sql/database_updates/world/20261020120000_world.sql` (spell_damage_falloff 51099) | 33 |
| `u264` | `sql/database_updates/world/20261020131500_world.sql` (Kruul's Call, event 5999111) | 35 |
| `u0510` | `sql/database_updates/world/20260510092659_world.sql` (creature_template) | |
| `u0511` | `sql/database_updates/world/20260511053220_world.sql` (loot) | |
| `u0505`, `u0507` | `20260505222630_world.sql` (items), `20260507165648_world.sql` (quests) | |
| `u0721` | `sql/database_updates/world/20260721013813_world.sql` (spell script names) | |
| `b:` | the base dumps `tw_world_*.sql` (map_template, creature, gameobject, spell_template, creature_ai_events) | |
| `ceai` | `src/game/AI/CreatureEventAI.cpp` / `.h` | |
| `smgr` | `src/game/ScriptMgr.h` (data flags 1520-1535, cast flags 2595-2612) | |
| `obj` | `src/game/Objects/Object.cpp` / `.h` (`IsInRange` 1572-1596, SizeFactor `Object.h:956`) | |
| `sc` | `src/game/Maps/ScriptCommands.cpp` (CAST_SPELL with CF_SELF_FOR_TARGET 1175-1189) | |

## 1. Inventory

### 1.1 Units, objects, texts (map 814)

| Entry | Name | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|
| 61939 | Keeper Gnarlmoon | guid 2583091 at -11145.2 -1889.39 165.766 | `npc_keeper_gnarlmoon` (`bg:18-116`) | EventAI (`ra:32-45`), spell list 619390 kept |
| 59999 | Blood Raven | summoned by Flock of Ravens 51083 (`sp:132-163`) | `npc_blood_raven` (`bg:118-140`) | EventAI 5999901, spell list 599990 |
| 59997, 59998 | Red Owl, Blue Owl | summoned by Gnarlmoon (`bg:59-65`), 4 per intermission | base EventAI 5999701-03 / 5999801-03 (both modes) | the same |
| 61951 | Anomalus | guid 2583092 at -11318.7 -1898.1 240.47; auras 51098 51106 | `npc_anomalus` (`ba:20-92`) | EventAI 6195101-6195116 |
| 59996 | Unstable Magic Zone | summoned by Unstable Magic 51102; hp 8; unit_flags 33554432 | `npc_unstable_magic_zone` (`ba:100-140`) | EventAI 5999601-5999603 |
| 59991 | Highlord Kruul | guid 2583556 at -7189.86 -2878.26 13.23 (outdoor part of map 814) | `boss_kruul` (`bu:20-159`) | EventAI 5999101-5999111 |
| 59990 | Nether Infernal | summoned by Call 51170 | base EventAI 5999001 (Unstable Core at 10 %) + module hook `sp:227-234` | the same; its Root and Inferno come from Kruul's 5999111 (event 17, his summon 59990) |
| 61958 | Echo of Medivh | guid 2583093 at -11106.8 -1602.01 279.949; aura 9617 | `npc_echo_of_medivh` (`be:28-140`) | EventAI, 65 events: 6195801-6195857, 6195860-6195867 |
| 59994, 59995 | Shade of Medivh, Unstoppable Infernal | summoned; spell lists 599940, 599950 | default + list | the same |
| 59967 | the King | guid 2583557 at -11060 -1902.27 221.07; aura 51228 | `npc_kara_king` (`bk:379-487`) | EventAI 5996701-04, spell_list 599670 set 0 |
| 59968, 59970, 59971 | the Knight, the Rook, the Bishop | guids 2583560, 2583559, 2583558 | `npc_kara_knight` / `_rook` / `_bishop` | EventAI 59968xx / 59970xx / 59971xx |
| 59972 | Pawn | summoned only (Summon Pawn 51230); aura 51210, list 599720 | no AI name; aura script `sp:202-224` | aura event 9263101 |
| 59969 | Ghastly Horseman | summoned by the Knight (`bk:340`); aura 16713 | default | default |
| 59981 | Sanv Tas'dal | guid 383556 at -6451.91 -2731.28 22.13 (outdoor part) | `boss_sanv_tasdal` (`bs:30-205`) | EventAI 5998101-5998111 |
| 59973 | Rift Portal | three, summoned at fixed points (`bs:57-67`); unit_flags 768 (immune to players and NPCs: unkillable) | `npc_rift_portal` (`bs:207-286`) | EventAI 5997301-5997305 |
| 59974-59979 | Rift Elemental, Rift-Lost, Riftstalker, Riftwalker, Netherwalker, Shadow-Lost | summoned by the portals; lists 599740-599780 | default + list | the same |
| 61946 | Incantagos | guid 2583090 at -11334.2 -1782.57 179.734; unit_flags 134217728 | `boss_incantagos` (`bi:35-283`) | EventAI, 22 events: 6194601-6194616, 6194620-6194625 |
| 59989 | Manascale Ley-Seeker | summoned (the 4 watchers at spawn; 51178 summons guardians that are not watchers); list 599890 | base EventAI 5998901 | the same |
| 59982-59987 | the six Affinities | summoned by Ley-Line Disturbance; NullAI, faction 103 | NullAI | NullAI |
| 59955 | Manascale Whelp | summoned by 51179 | default | default |
| 2020098, 2020111, 2020112 | three books (type 2) | on map 814 | n/a | n/a |
| 3000297, 2008293, 3000282, 2008294 | doors, collision (type 5) | on map 814 | decor | decor |
| 179392 | Anvil | on map 814 | decor | decor |

Each boss also has a copy on the GM island (map 451), not in scope. Two base EventAI entries in the 5999x block are not raid
content: 59992 Minor Arcane Elemental (5999201) and 59993 The Lost (5999301-02, Soul Rot 51128, Soul Bolt 51127) have no spawn
on any map and are summoned by no spell and no module code (6.3). Every scripted creature_template row has ai_name EventAI and
keeps its script_name on a rows world (`ra:32-45`): the script found by name wins (1.15). The yells of Gnarlmoon and Sanv are
literal "DEBUG: ..." strings (`bg:38`, `bg:55`, `bg:72`, `bg:80`, `bs:88`, `bs:99`, `bs:108`); the real texts are Kruul 50877 /
50878, Incantagos 52133-52136.

### 1.2 The way in

No areatrigger leads to map 814 (`b:areatrigger_teleport`: no target 814; the a17 header says so too). `map_template` 814:
raid, 40 players, `(814,0,2,3457,40,5,0,0,-11104.3,-1999.42,'Karazhan (Upper)','')` in the base dump; on both lab worlds the
map_name reads "Tower of Karazhan" (6.12), map_type 2, 40 players, reset 5, an empty script name. The cards park One
at the Lower Karazhan street (-11118.5 -2010.8 47.1, map 0), unbind (`.instance unbind all`) and `.go creature <guid>` into a
fresh instance. No door is scripted; no key.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader: "registered" or the disabled line | `ld:22-35` | the disabled path | none: a console log at start | E | n/a | none |
| W2 | which AI the creature runs | the script names (1.1) | `ra:32-45` | `.npc aiinfo` on the subject (script name vs EventAI), a premise per world | M | n/a | every card |
| W3 | the switch `mod-upper-karazhan-halls.Enable`, default 1 | `cf:13` | n/a | none | E | n/a | none |

### 1.4 Keeper Gnarlmoon 61939, "G"

Times from mark `a`, his attack start on One.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| G1 | the moons on aggro: every living player within 100 yd (`bg:40-41`), the first `size/2 + 1` Red 51081, the rest Blue 51080 (`if (count++ > size/2) Blue else Red`): **one or two players all Red** | `bg:36-50` (AddAura) | 6193901 -> 8140021, a coin per player -> 8140019 / 8140020 (ADD_AURA 74) | aura 51081 on One at a..a+1, no 51080 (solo) | M | D1 | uk-gnarlmoon-moons |
| G2 | the moon ticks 51078 / 51079 every 3 s (spell data, dur 30) | spell_template | the same | none | E | = | none |
| G3 | his spell list 619390 (Blood Boil 51082, Flock 51083, Blood Siphon 51084, Lunar Shift 51086) | `bg:106-107` (UpdateSpellsList, after the intermission checks) | the list kept, EventAI runs it in combat (`ceai:2022`) | `start 51082/51084/51086 by 61939` counts over a..a+60 | M | = | uk-gnarlmoon-kit |
| G4 | Lunar Shift: the moon swaps, his threat on the player -100 %, 51085 on himself | `sp:105-130` | `u262:77-78`, 9262020 / 9262021 (`u262:122-130`) | One's moon aura flips within 1 s of the 51086 line; 51085 on him | M | = | uk-gnarlmoon-kit |
| G5 | Flock of Ravens: one Blood Raven per player, at most 12, within 5 yd, 30 s, threat 100000 | `sp:132-163` (count = bp 11, `count-- < 0`) | `u262:80-81`, 9262030 (`u262:134-137`, map event 9262001 caps at 12) | one 59999 create line per 51083, near One | M | = | uk-gnarlmoon-kit |
| G6 | the Blood Raven takes no damage unless the attacker has Blue Moon 51080 / its AI | `bg:118-140` (`bg:129-133`) | 5999901 (condition 814016), list 599990 | One (Red, solo) hits a raven with triggered Smites (`.cast 585 triggered`, a stun cannot hold them): two `spell 585 by player hit on 59999` lines (premise) and no `hp- 59999` line; the raven's swing line on One | M | = | uk-gnarlmoon-kit |
| G7 | the first intermission under 66.6 %: Worgen Dimension 51096 (triggered), 4 owls at fixed points, TIMED_OR_CORPSE 60000 | `bg:53-66`, `bg:92-97` | 6193902 at 66 (HP 66 floor = under 67 %), 8140022 zone combat | 51096 on him, four 59997/59998 creates after the push to 66 % | M | D2 | uk-gnarlmoon-intermission |
| G8 | the second intermission under 33.3 % | `bg:99-104` | 6193903 at 33 | the same after the push to 33 % | M | D2 | uk-gnarlmoon-intermission |
| G9 | the intermission ends after 4 owl deaths: 51096 off | `bg:68-74`, `bg:76-85` | 6193904 / 6193905: an owl dead and none alive (condition 814015) | 51096 removed within 1 s of the fourth owl's death (owls killed one by one) | M | D3 | uk-gnarlmoon-intermission |
| G10 | the owls: aura 23973, Owl Gaze 51087 every 3 s, enraged after 60 s | base EventAI 5999701-03, 5999801-03 | the same rows | `start 51087 by 59997` | M | = | uk-gnarlmoon-intermission |
| G11 | Owl Gaze on expiry swaps the target's moon | `sp:165-188` (expiry only) | `u263` aura 51087 -> 9263003-9263005 | One's moon flips at the Gaze's expiry | M | = | uk-gnarlmoon-intermission |
| G12 | the DEBUG yells (combat, intermission begin / end, owl died) | `bg:38`, `bg:55`, `bg:72`, `bg:80` | none | none (a module defect, not a behaviour to keep) | E | D26 | none |
| G13 | the moon split with three or more players (Red and Blue both) | `bg:36-50` | the coin | needs 3+ players | U | D1 | none |

### 1.5 Anomalus 61951, "A"

Times from `a`. Every pick takes a player on his threat list who is **not his victim** and has none of Overload, Dampening or
the third aura (`ba:39-55`; with none eligible the timer stays due and retries each update): One alone never gets a spell; Two (grouped) must be on the threat list.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| A1 | Arcane Overload 51100 at 7.5 s, then 15 s times `max(30, hp%) / 100` | `ba:29`, `ba:33-36`, `ba:62-67` (DoCastSpellIfCan) | 6195101 / 04 / 07 / 10: four bands (13.05, 9.3, 5.85, 4.5 s), flags 0, target 5 | `start 51100 by 61951` on Two at a+6.5..a+9; count over a band | M | D4, D5 | uk-anomalus |
| A2 | Unstable Magic 51102 at 14 s, then 24 s times the multiplier | `ba:30`, `ba:69-74` | 6195102 / 05 / 08 / 11 | `start 51102` a+13..a+15.5; a 59996 create | M | D4 | uk-anomalus-zone |
| A3 | Arcane Prison 51107 at 3 s, then 9 s times the multiplier (stun, aura 12) | `ba:31`, `ba:76-81` | 6195103 / 06 / 09 / 12 | `start 51107` on Two a+2..a+4.5; Two stunned | M | D4 | uk-anomalus |
| A4 | One alone (only the victim on the list): none of the three | `ba:39-55` | target 5 random-not-top: none | no 51100 / 51102 / 51107 line over a..a+12 | M | = | uk-anomalus |
| A5 | Overload's removal (any mode): Dampening 51101 and Arcane Bomb 51099 on the target, the Bomb with Anomalus as original caster | `sp:38-49` (`sp:47`), `sp:52-69` (falloff) | `u263` aura 51100 (three effects) -> 9263002 (51099 cast flags 2050 = triggered + CF_SELF_FOR_TARGET: the target casts with the aura's caster, Anomalus, as the original caster), `uab:32` falloff | 51101 on Two at the expiry; `spell 51099 hit` on One within 5 yd of Two | M | = (D6) | uk-anomalus |
| A6 | the zone: 51103 on itself at spawn, no melee, no move, takes no damage | `ba:103-115`, `ba:116-122` | 5999601 (51103 flags 2), 5999602 (absorb) | 51103 aura on 59996; One's hits on it deal 0 | M | = | uk-anomalus-zone |
| A7 | the zone dies at 8 s: 51104 on the nearest player within 8 yd, else on every living player within 200 yd | `ba:107`, `ba:124-136` | 8140002 (delay 8, DEAL_DAMAGE kill, df 20), 5999603 (51104 within 8, else 8140003 within 200) | the 59996 destroy at create+7.5..+8.5; 51104 hit on One (inside) / on One and Two (outside) | M | D7 | uk-anomalus-zone |
| A8 | the bands follow his health downward and back on evade | `ba:33-36` (read live) | 6195113-6195115 (74 / 49 / 29), 6195116 (evade: phase 0) | count of 51100 over 20 s at 90 % and at 25 % | M | D4 | uk-anomalus-bands |
| A9 | his auras 51098, 51106 (template) | template | the same | none | E | = | none |

### 1.6 Highlord Kruul 59991, "H"

Times from `a`. Kruul stands outdoors (-7189.86 -2878.26), far from the tower.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| H1 | the aggro text 50877 | `bu:42-45` | 5999103 | the yell a..a+2 `mn 1 mx 1` | M | = | uk-kruul |
| H2 | Remorseless Strikes 51164 at 2 s, then 4 s, at his victim, with a swing animation (SendAttackStateUpdate) | `bu:36`, `bu:141-150` | 5999110 then command 160 (attack state update) | `start 51164 by 59991` a+1..a+3.5, then 4 s gaps (9-13 in 52 s); `melee by 59991 on player` 9-13 in 52 s (the no-damage state-1 packet) | M | = | uk-kruul |
| H3 | no melee (`DoMeleeAttackIfReady` commented out) | `bu:152` | 5999101 / 5999102 (no melee) | no melee swing line of his | M | = | uk-kruul |
| H4 | Mark of the Highlord 51166 at 30 s on up to three random mana users, distinct, triggered | `bu:37`, `bu:47-73`, `bu:124-130` | 5999105: three casts, flags 2, target 4 param 6, df 48 (0x20 distinct + 0x10) | `aura 51166` on Mago a+29..a+31.5 | M | = (the `ra` header line "may pick twice" is stale) | uk-kruul |
| H5 | the Mark's tick end: Shadow Nova 51165 if the target has mana | `sp:236-246` (mana != 0, `sp:241`) | `u263` aura 51166 -> 9263006, condition 9263003 (mana >= 1 %) | `start/hit 51165` on Mago at the tick | M | D9 | uk-kruul |
| H6 | Call from the Twisting Nether 51170 at 25 s at his victim | `bu:38`, `bu:132-138` | 5999106 | `start 51170` a+24..a+26.5; a 59990 create | M | = | uk-kruul |
| H7 | the Nether Infernal: Root 22707 and Inferno Effect 51167 on itself, triggered | `sp:227-234` | 5999111 (`u264`), flags 6 | both auras on the 59990 | M | = | uk-kruul |
| H8 | the Infernal's Unstable Core at 10 % | base 5999001 | the same | none | E | = | none |
| H9 | under 25 %: Wings of Oblivion 51172 once, the text 50878, phase "enraged" | `bu:114-122` | 5999104 (HP 24, flags 8, once) | yell 50878 and `start 51172` after the push to 24 % | M | = | uk-kruul-enrage |
| H10 | enraged: Mark and Call every 15 s (the Call at a random player in sight, `bu:103`); the first ones carry the phase-0 countdown | `bu:90-108`, `bu:124-138` | 5999108 / 5999109: fresh 15 s timers from the phase change | `start 51170` within e+13.5..e+16.5 | M | D10 | uk-kruul-enrage |
| H11 | Void Bolt Volley 51174 every 10 s, enraged; the timer counts only while enraged, so the first comes at e+10 | `bu:39`, `bu:80-88` | 5999107 (phase 1: a phase-excluded timer does not count) | count over 40 s after `e`: 3-5 | M | = | uk-kruul-enrage |
| H12 | three distinct Marks (three mana users) | `bu:47-73` | df 0x20 | needs three mana users | U | = | none |

### 1.7 Echo of Medivh 61958, "E"

Times from `a`.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| E1 | Guardian's Ire 51109 (triggered) when a spell with an interrupt effect hits him | `be:51-63` (HasEffect) | 6195801-6195857: event 8 for an enumerated list (Kick, Pummel, Counterspell 2139 ...) | `aura 51109` stacks on him after One's Earth Shock 8042 (an effect-mechanic interrupt; Counterspell 2139 carries the interrupt mechanic on the whole spell, so he is immune to it and `SpellHit` never runs) | M | D11 | uk-echo-ire |
| E2 | Medivh's Fury 51110 at every interrupt with 4 or more stacks | `be:58-61` | 6195801-57: each interrupt event casts 51110 as its second step under condition 8140155 (4 stacks or more), R9 | `start/hit 51110` after the 4th and the 5th Earth Shock (5th within 15 s) | M | D12 | uk-echo-ire |
| E3 | Gaze of the Guardian 51111 at 20-25 s, its timer below the `IsNonMeleeSpellCasted()` return: it counts only the updates in which he is not casting, and all seven of E4 have a cast time (castingTimeIndex 130, 4, 14, 5), so the first Gaze comes far later than a+20 | `be:48`, `be:81-93` (DoCastSpellIfCan) | 6195865 (flags 13: the timer counts fight time; NOT_CASTING only defers the cast) | no `start 51111 by 61958` over a..a+30; the time of the first 51111 line printed, not judged | M | D34 | uk-echo |
| E4 | one of seven spells (Pyroblast, Flamestrike, Frost Nova, Arcane Blast, Frostbolt, Arcane Bolt 51120, Shadebolt / Shadow Bolt) every update when not casting | `be:120-135` (`be:129`) | 6195866: every 500 ms via 8140011 / 8140012 over 8140004-8140010, target 4 | a cast line of one of the seven at least every 4 s over a..a+30 | M | D13 | uk-echo |
| E5 | under 80 %: an Unstoppable Infernal 59995 (the gates also sit below the cast return, `be:95-117`: up to one cast late, trivial) | `be:95-100` | 6195861 (79) | a 59995 create after the push | M | = | uk-echo-phases |
| E6 | under 50 %: Shadowform 51125 (triggered) and an Infernal | `be:102-108` | 6195862 (49, phase 1) | aura 51125 on him; a 59995 create | M | = | uk-echo-phases |
| E7 | under 20 %: Enrage 8269, Medivh's Fury, an Infernal | `be:110-117` | 6195863 (19) | aura 8269; 51110; a 59995 create | M | = | uk-echo-phases |
| E8 | in Shadowform a Shade of Medivh 59994 every 10 s | `be:47`, `be:70-78` | 6195864 (phase 1, condition 814007) | 59994 creates 10 s apart (2-3 over 25 s) | M | = | uk-echo-phases |
| E9 | the evade clears the phases | `be:42-49` | 6195867 | none | E | = | none |
| E10 | the summons' kits (lists 599940, 599950), aura 9617 | template | the same | none | E | = | none |

### 1.8 The Kings Council, "C"

The four pieces are pulled together. "Alone" = `IsOnlyPiece`: no other living Bishop, Knight or Rook within 100 yd; the King is
not counted (`bk:55-60`, `bk:189-194`, `bk:301-306`, `bk:401-406`). Every piece's death casts the King's Fury through `KingsFury`
(`bk:473-482`). Every gated timer (a piece dead, alone) counts from the pull and, once due, retries every 1 s until its gate
opens: a piece's death at `d` lets a due spell go within 1 s, not a fresh full interval after `d` (rows: a failed condition
retries each 500 ms tick, equal in effect).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| C1 | the King's Invulnerability 51228 while a piece lives; off when alone | `bk:393-470` (`bk:466-467`) | aura 51228 (template), 5996704 (condition 814036) | `.damage` on the King deals 0 while a piece lives; 51228 removed when alone | M | = | uk-council-alone |
| C2 | the King's Fury 51229 at each piece's death: queued, a Fury in progress finishes, the next one after it | `bk:413-427`, `bk:473-482` | 5997101 / 5997001 / 5996801: 51229, flags 1 (interrupt previous) at the King | `start 51229 by 59967` within 1.5 s of each death | M | D14 | uk-council-rook-dead, uk-council-fury |
| C3 | Summon Pawn 51230 every 8-14 s | `bk:397`, `bk:444-453` | 5996702 | 59972 creates, 4-8 over 60 s | M | = | uk-council-pieces |
| C4 | Void Zone 28863 every 20 s at a random player | `bk:396`, `bk:429-442` | 5996701 | `start 28863` a+19..a+21.5 | M | = | uk-council-pieces |
| C5 | King's Curse 51231 every 40-50 s at his victim | `bk:398`, `bk:455-464` | 5996703 | `aura 51231` on One a+39..a+51.5 | M | = | uk-council-pieces |
| C6 | the Pawns' Advance 51210: each 1 s the Pawn's base damage = template times `size < 2 ? 1 : (size - 1) * 1.3` (living and dead Pawns within 100) | `sp:202-224` | aura event 9263101 (command 109) | `.npc info` damage of a Pawn with 1, 2, 3 Pawns | M | = | uk-council-pawns |
| C7 | the Pawn's En Passant 51211 every 8-9 s | list 599720 | the same | none | E | = | none |
| C8 | the Bishop's Heal 51214 for a Pawn under 75 % within 40 yd | `bk:44`, `bk:67-85` | 5997102 (target 26, condition 814029) | `start 51214 by 59971` after a push of a Pawn to 70 % | M | D35 | uk-council-pawns |
| C9 | the Bishop's Shadow Bolt Volley 51215 every 15 s | `bk:45`, `bk:87-96` | 5997103 | count over 60 s: 3-4 | M | = | uk-council-pieces |
| C10 | Redemption 51216 (the Knight dead): the **nearest** dead Pawn stands up where it lies | `bk:98-114` (the Knight dead within 100 yd, the nearest dead Pawn within 40; CF_INTERRUPT_PREVIOUS `bk:107`), `sp:191-200` | 5997104 -> 8140023: **every** dead Pawn within 40 yd, `u262:84` (RESPAWN in place) | Pawn live count after one Redemption with two dead Pawns: +1 | M | D15 | uk-council-knight-dead |
| C11 | the Bishop's Silence 51217 at a random mana user within 20 yd (the Rook dead) | `bk:118-134` | 5997105 (target 4, param 6) | no `start 51217 by 59971` while the Rook lives; two in the 27.5 s from 5 s after its death, with Mago (the one mana user) read beside One at the count's start (premise) | M | D35 | uk-council-rook-dead |
| C12 | Episcopacy 51218 on the last piece standing (Bishop, Rook, Knight) | `bk:139-140`, `bk:257-258`, `bk:359-360` | 5997106, 5997009, 5996808 (flags 34 / 2) | aura 51218 on the last piece | M | = | uk-council-alone |
| C13 | the Bishop's Shadow Bolt: 51212 when the victim is within 10 yd centre to centre, else 51213 | `bk:142-145` (GetDistance3dToCenter < 10) | 5997107 / 5997108: EVENT_T_RANGE 0-9 / 9-200 (centre distance plus both bounding radii, `obj:1572-1596`) | which bolt at a centre distance of 8 yd | M | D16 | uk-bishop-bolts |
| C14 | the Rook's Shield Bash 51219 every 11 s, 5.5 s when alone (stun) | `bk:178`, `bk:201-210` | 5997002 / 5997003 (conditions 814024 / 814023) | `start 51219` a+10..a+12.5; One stunned on a hit (a miss-list line on One, `spell 51219 by 59970 Miss on player`, stuns nobody and stands for it) | M | D17 | uk-council-pieces |
| C15 | the Rook's Advance 51220 at a random player out of melee, every 20 s (10 s alone); the pick uses SPELL_ADVANCE's own 40 yd (the 20 yd copy slip of SPELL_SILENCE was fixed in 28cc17028) | `bk:179`, `bk:212-225` | 5997004 / 5997005 (target 4 param 130, no range) | `start 51220` at Mago (god, 15 yd off One, out of melee; summoned after the pull) from a+19 to a+40: the timer retries each second | M | = (D18 fixed) | uk-council-pieces |
| C16 | the Rook's Fortify 51221 every 35 s (the Bishop dead) | `bk:180`, `bk:227-240` | 5997006 | `start 51221` within a+34..a+36.5 (the Bishop dead at a+5; the timer runs from the pull) | M | = | uk-council-bishop-dead |
| C17 | the Rook's Siege Equipment 51223 every 25 s (the Knight dead), 12.5 alone | `bk:242-255` | 5997007 / 5997008 | `start 51223` | M | = | uk-council-knight-dead |
| C18 | Knight's Glory 51224 (triggered) at spawn and evade | `bk:288-294` | 5996802 / 5996803 (flags 2) | aura 51224 on the Knight at the pull | M | = | uk-council-pieces |
| C19 | Glorious Cleave 51225 every 1.3 s | `bk:291`, `bk:348-357` | 5996807 | count over 20 s: 13-16 | M | = | uk-council-pieces |
| C20 | the Knight's Trample 51226 every 11 s (the Rook dead) | `bk:313-326` | 5996804 | `start 51226` at a+10..a+12.5 (the Rook dead at a+5) | M | = | uk-council-rook-dead |
| C21 | Ghastly Horsemen 51227 every 20-30 s (the Bishop dead), three and twice as often alone; 51227 is a DUMMY, the Horsemen come from the SummonCreature calls (TIMED_OR_CORPSE 30000) | `bk:328-346` | 5996805 / 5996806 (51227 plus summon steps) | 59969 creates: one per cast while another piece lives (`bk:338`) | M | = | uk-council-bishop-dead |
| C22 | the alone rates (Shield Bash 5.5, Advance 10, Siege 12.5, Horsemen 10-15) | the next interval chosen at cast time (`bk:201-210`, `bk:212-225`) | separate events, switched at once by the condition | gaps after the last-but-one piece dies | M | D17 | uk-council-alone |
| C23 | the King's spell list 599670 (set 0 by the rows; no `creature_spells` 599670 in `sql/`) | template | `ra:32` | none (6.6) | E | = | none |
| C24 | the Horseman's kit (aura 16713, TIMED_OR_CORPSE 30000) | `bk:328-346` | the same | none | E | = | none |

### 1.9 Sanv Tas'dal 59981, "S"

Times from `a`. Sanv stands outdoors (-6451.91 -2731.28). Phase 1 = 80-50 %, phase 2 = 50-20 %, phase 3 = under 20 %.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| S1 | Netherbolt 51198 at 1.5 s, then 5.5 s, at a random player (not in phase 1) | `bs:50`, `bs:153-160` | 5998107 (mask 242) | `start 51198` a+0.5..a+3 | M | = | uk-sanv |
| S2 | Nether Banishment 51195 at 3 s, then 11 s (stun, dur 165) | `bs:48`, `bs:128-140` | 5998105 | `start 51195` a+2..a+4.5; One stunned | M | = | uk-sanv |
| S3 | Rift Entanglement 51194 at 5 s, then 13 s | `bs:47`, `bs:114-126` | 5998104 | `start 51194` a+4..a+6.5 | M | = | uk-sanv |
| S4 | Curse of the Rift 51196 at 7 s, then 15 s | `bs:49`, `bs:142-151` | 5998106 | `start 51196` a+6..a+8.5 | M | = | uk-sanv |
| S5 | under 80 %: phase 1, three Rift Portals at fixed points, S1-S4 stop; his melee goes on (`DoMeleeAttackIfReady` runs in every phase) | `bs:57-67`, `bs:84-90`, `bs:112`, `bs:197` | 5998101 (79) | three 59973 creates; no S1-S4 line over 20 s; his swing lines on One go on | M | = | uk-sanv |
| S6 | Overflowing Hatred 51204 in phase 1: a 6 s cast and a 6 s channel, so the next one comes about 12 s after the first (the 8.5 s timer waits for the channel to end) | `bs:51`, `bs:168-180` | 5998108 (condition 9028005) | `start 51204` p+5..p+7.5, the second one right after `aura- 59981 51204` (the first's channel end) | M | = | uk-sanv |
| S7 | Hatred's effect 51203: 6000 fire damage (DOT, school mask fire) unless the target is a Rift Elemental | `sp:262-273` | `u262:89` DEAL_DAMAGE 6000 untyped, condition 9262007 | One's health line `/500000 (-6000) ` after `.modify hp 500000` (DealDamage sends no damage log on either world; the school is not seen) | M | D19 | uk-sanv-feedback |
| S8 | under 50 %: phase 2, his cast cut, Opening the Rift 51209; Hatred at 55 s then 30-37 s, Feedback at 60 s then 45 s | `bs:92-100`, `bs:168-190` | 5998102 (49), 5998109, 5998110 | `start 51209`; Feedback right after the `aura- 59981 51204` of the 55 s Hatred (its 6 s cast and 6 s channel hold the 60 s Feedback to about q+68), the next 44-47.5 s after it | M | = | uk-sanv-feedback |
| S9 | Rift Feedback 51205: 12000 arcane (DOT) unless the target has Curse of the Rift 51196 | `sp:249-260` | `u262:87` DEAL_DAMAGE 12000 untyped, condition 9262006 | none: not a card check (the Curse is recast on One every 15 s, and at each Feedback the draenei's swings land in the same update as the hit, so no health line can say 12000 or its absence) | M | D19 | none |
| S10 | under 20 %: Leader of the Tribe 51207 and Enrage 51206 (triggered) | `bs:103-109` | 5998103 (19) | both auras on him | M | = | uk-sanv-feedback |
| S11 | the DEBUG yells | `bs:88`, `bs:99`, `bs:108` | none | none | E | D26 | none |
| S12 | the evade (Reset): the portals despawn | `bs:44-55`, `bs:69-77` | 5998111 (portals within 300 yd, guardians) | three 59973 destroys after One leaves | M | = | uk-rift-portal |
| S13 | his death: JustDied despawns the three portals (module defect 8, fixed in 3e81cb551), so no draenei follow | `bs:69-82` (JustDied, DespawnRiftPortals) | 8140219: death event, command 68 despawns the 59973 within 300 yd | after his `.damage` death the three 59973 are gone in the same tick and no 5997x create follows | M | = | uk-sanv-feedback |

### 1.10 The Rift Portals and their draenei, "P"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| P1 | a lost draenei every 7 s (10 % Shadow-Lost 59979, 10 % Netherwalker 59978, 80 % Rift-Lost 59975), TIMED_OR_CORPSE 30000, attacking the nearest hostile player within 50 yd; in or out of combat (AttackStart empty, `bs:222-225`) | `bs:229-252` (before SelectHostileTarget) | 5997302 / 5997304 -> 8140025-8140028, 8140024 (target 24 param 50) | 59975/78/79 creates 7 s apart (3-5 over 30 s); each attacks One | M | = | uk-rift-portal |
| P2 | a Riftwalker 59977 or Riftstalker 59976 every 30-50 s | `bs:254-274` | 5997303 / 5997305 -> 8140029-8140031 | one 59976/59977 create within p+29..p+51.5 | M | = | uk-rift-portal |
| P3 | the portal has no melee and does not move | `bs:222-225`, `bs:279` (melee commented out) | 5997301 | none moved, no swing | M | = | uk-rift-portal |
| P4 | Form Rift Elemental 51199 (the Riftwalker's list 599770): landing on another Riftwalker, a Rift Elemental 59974 at the caster, the target and the caster die; landing on its own caster (no other Riftwalker in reach at its start), nothing | `sp:275-288` (returns when caster == target) | `u262:92-94` (condition 9262009: the target is not the caster), 9262040 (`u262:143-147`, plus a dead check on each) | phase 2 held 5 min after the push: a Form start 2-4.5 s after a 59977 create; where a Riftwalker dies from its full 21305 in one line (`hp- 59977 0/21305 (-21305)`: the Form's kill of its caster, the Hatred takes 6000 a tick), a 59974 create; two 59977 deaths in the update of the first 59974 create. The Form's hit line is not the guard: `[A -> A]` (on itself) creates nothing, and the judge cannot compare the two guids. A run with no Form on another Riftwalker (about 1-3 %, the portals' urand) leaves the step nelze posoudit | M | = | uk-rift-portal |
| P5 | the adds' kits (lists 599740-599780, auras 8203, 51125) | template | the same | none | E | = | none |

### 1.11 Incantagos 61946, "N"

Times from `a`. "Watchers" = the Ley-Seekers in `m_leyWatchers`: only the four of `SummonLeyWatchers` (`bi:103-137`). A Ley-Seeker
of Summon Ley-Seeker 51178 is a guardian and never a watcher (`JustSummoned`, `bi:157-173`, handles only the Affinities). His
damage taken is cut by Draconic Ley Charge 51176 (aura 87, -25 % per stack: four stacks = no damage); `.damage` bypasses that
modifier, so no card reads vulnerability by `.damage`.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| N1 | at spawn / home: four Ley-Seekers 20 yd N/S/E/W, a stack of Draconic Ley Charge 51176 per watcher (AddAura plus SetStackAmount) | `bi:37-41`, `bi:71-75`, `bi:103-137`, `bi:77-91` (AddAura, SetStackAmount `bi:89-90`) | 6194601 / 6194602: four summons, 51176 cast four times (flags 2) | four 59989 creates; `aura 51176` stacks 4 | M | = (D20) | uk-incantagos-watchers |
| N2 | each watcher channels Arcane Channeling 51187 at him | `bi:103-137` (CastSpell false) | 8140013: mark 22805, face, 51187 flags 0 | four 51187 holders in his aura list (`seen` / `auras` line; the channels start at the grid load, before One is in the map, so no start line reaches him) | M | D21 | uk-incantagos-watchers |
| N3 | a watcher's death: despawn in 10 s, the stacks recounted | `bi:139-150`, `bi:77-91` | 6194606 (phase 0) -> 8140014 | stacks 3 after the first kill | M | = | uk-incantagos-watchers |
| N4 | the last watcher's death: the text 52134 "becomes vulnerable", phase 1 | `bi:81-86` | 6194607 (condition 814010) -> 8140015 | the emote; no 51176 on him; One's swing hit line above 0 | M | = | uk-incantagos-watchers |
| N5 | the aggro yell 52135 | `bi:66-69` | 6194603 | the yell `mn 1 mx 1` | M | = | uk-incantagos-watchers |
| N6 | phase 1 and 2: Summon Ley-Seeker 51178 45-55 s, Whelps 51179 30-35 s, Ley-Line Disturbance 51185 30 s, Blizzard 51180 14-17 s | `bi:55-60`, `bi:186-230` | 6194610-6194613 (mask 249) | the four `start` lines in their windows from `v` (the vulnerable emote); the Whelps window runs to 52 s: a Whelps due after a free Ley-Line waits behind its 3 s cast and 15 s siphon | M | = | uk-incantagos-p1 |
| N7 | Ley-Line Disturbance: a random Affinity of six at his home, DEAD_DESPAWN 30000; he siphons it (52133, 51187 triggered) | `sp:72-102`, `bi:157-173` | `u262:74`, 9262001-9262009 (`u262:104-113`, Incantagos's spawn point), 6194620-6194625 | a 5998x create; the emote; `start 51187 by 61946` | M | = (D32) | uk-incantagos-p1 |
| N8 | 15 s on, if the Affinity lives: Berserk 26662 on the summoner, the emote 2384, a SPELL_GO 1449, the Affinity killed | `sp:84-97` (a 15000 ms lambda, SPELL_GO 1449 `sp:95`) | 9262010 at delay 15 (whole seconds, df 16/21/17/4, no 0x200), no 1449 | from the first Ley-Line's launch line: aura 26662 on him, the emote, the Affinity's death at +14..+16.5; the 1449 SPELL_GO (from the Affinity) at the next Ley-Line | M | D22, D23 | uk-incantagos-p1 |
| N9 | Gaze of Incantagos 51181 at 7 s, then 30-35 s (fear) | `bi:58`, `bi:250-258` | 6194615 | `start 51181` a+6..a+8.5; One feared | M | = | uk-incantagos-p1 |
| N10 | Arcane Missiles 51184 / Guided Ley-Beam 51182 every 8-12 s | `bi:57`, `bi:262-270` | 6194616 -> 8140017 / 8140018 (75 / 25) | count over 40 s: 3-5 | M | = | uk-incantagos-p1 |
| N11 | under 40 %: the yell 52136, phase 2, from any phase below 2 (watchers alive or not) | `bi:180-184` | 6194609 (39) | the yell after the push | M | = | uk-incantagos-p2 |
| N12 | Curse of Manascale 51186 every 13 s in phase 2 | `bi:61`, `bi:236-244` | 6194614 | `start 51186` q+12..q+14.5 | M | = | uk-incantagos-p2 |
| N13 | a watcher's death while he is under 40 % (pushed there with a watcher alive): the recount sets phase 0 (watchers left) or 1 (with the 52134 emote), and the next update's 40 % check yells 52136 again and sets phase 2 | `bi:77-91`, `bi:180-184` | 6194608 keeps phase 2 | one 52136 line only, after the push to 39 % with one watcher alive and that watcher's death | M | D24 | uk-incantagos-p2 |
| N14 | the Ley-Seeker's loot: 61944 (the Mageweaver's entry, no rows) | template | 2000291 (`ra:28-30`, `ra:44`) | none | E | D25 | none |
| N15 | the Affinities (NullAI, faction 103, auras 51188-51193) | template | the same | none | E | = | none |
| N16 | his death: the watchers gone; the evade: the guardians gone | `bi:152-156`, `bi:71-73` | 6194604, 6194605 | none | E | = | none |
| N17 | the Ley-Seeker's base EventAI (a text at 30 %, list 599890) | base 5998901 | the same | none | E | = | none |

### 1.12 The spell data shared by both modes, "X"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| X1 | effect 77 (SCRIPT_EFFECT) on 51185, 51086, 51083, 51216, 51199 and both effects of 51203, 51205 (`u262` sets it; the base dump has 3 DUMMY on 51083 and 51185; 6.5 reads effect1 77 on all seven; 51227 stays DUMMY) | the module's SpellScript returns false, so EffectScriptEffect stops (`u262:16-21`) | `u262:38-39`, the spell_scripts run | 6.5 | E | = | none |

### 1.13 The instance state, "I"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| I1 | no instance script: no boss state, no slots, no door logic; a boss's death is kept only by the creature's respawn timer and the lockout | `b:map_template` 814 (script name empty); no `instance_*` file | the same | none: 6.10 reads 120 / 120 s on every boss, so a killed boss stands again about 2 min later in the same instance (card order, 5) | E | = | none |
| I2 | the GM-island copies on map 451 | `b:creature` | the same | none | E | = | none |

### 1.14 Loot, quests, "L"

Bonding (`u0505`, 6.8): the gear, 69001, Draconic Focus 41373 and Enchanted Amethyst 41403 are **bonding 1 (BoP)**, one confirm
per item (lesson 4); the quest items 41412, 41414 bonding 4; 41485 bonding 0. Quest slot 1 (6.11): 41312 needs 41371, 41353
needs 41403, 41369 needs 61731, 41370 needs 41413, 41384 needs 61939 and 61759; which quest makes 41412 / 41414 drop is 6.14.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | Anomalus 61951: Cosmic Residue 41412 (-100, a quest drop; 41369 "The Scepter Rod of Medivh" has 61731 in slot 1, the quest is 6.14), Pristine Ley Crystal 41485 3.25 %, gear groups 2-3 | `u0511` loot 61951 | the same | `GetItemCount(41412)` +1 with the quest taken; one gear item looted | M | = | uk-loot-1 |
| L2 | Gnarlmoon 61939: eight gear items; quest 41384 "Pricolich Gnarlmoon" kill credit | loot 61939, `u0507` | the same | one gear item; the quest's objective done | M | = | uk-loot-1 |
| L3 | Echo 61958: loot 2000213 (Anima of the Guardian 41414, a quest drop; 41370 "Tirisfal's Vestige" has 41413 in slot 1, the quest is 6.14; 41485, gear) | loot 2000213 (`rr`) | the same | `GetItemCount(41414)` +1 with the quest | M | = | uk-loot-1 |
| L4 | Kruul 59991: 24 rows, 41485, 55482, tier 55489 / 55490 | loot 59991 | the same | one item looted | M | = | uk-loot-1 |
| L5 | Incantagos 61946: Draconic Focus 41373 (-100, BoP; quest 41312 "Restoration" has 41371 in slot 1), Enchanted Amethyst 41403 100 % (starts quest 41353 "Cold is the Night"), 41485, gear | loot 61946 | the same | `GetItemCount(41403)` +1 | M | = | uk-loot-2 |
| L6 | Sanv 59981: 21 rows, 41485 100 %, Tiny Warp Stalker 69001 100 % (group 6) | loot 59981 | the same | 41485 and 69001 +1 each | M | = | uk-loot-2 |
| L7 | the King: loot 2000205, 23 rows, 41485 100 % | loot 2000205 (`rr`) | the same | 41485 +1 | M | = | uk-loot-2 |
| L8 | the chance rows (3.25 %, the gear groups) | loot | the same | none | E | = | none |

### 1.15 Under the loaded module (the rows on a C++ world)

A C++ script found by name wins: `ra` sets ai_name EventAI but does not clear script_name, so on a C++ world the EventAI of `ra`
never runs, and on a rows world (module off) the name finds no script and the EventAI runs. The `spell_scripts` (`u262`) and
`aura_event_script` rows (`u263`) run only for a spell with no module script bound; with the module on, the module's
OnEffectExecute returns false and EffectScriptEffect stops (`u262:16-21`), so they are inert there: the spell script names
(spell_owl_gaze, spell_arcane_bomb, spell_arcane_overload, spell_mark_of_the_highlord, spell_kruul_call_from_twisting_nether,
spell_pawns_advance and the seven effect-77 spells, 6.5) bind the module's script first. The base EventAI of the
owls, the Ley-Seeker and the Nether Infernal, the spell lists, the loot and the templates are the same on both worlds.

The state each mode's world must be in (6.1-6.13 confirm):
- **C++ world (w2)**: the module loaded, `cf` Enable 1. `ra` is present there today (6.1: ai_name EventAI, 59967 spell_list 0;
  the script found by name wins); `rr` is the full C++ restore.
- **Rows world (w1)**: the module off, `ra`, `u262`, `u263`, `uab`, `u264` applied, the core with SCRIPT_COMMAND_RESPAWN in
  place (c04adc5c, an ancestor of the line) and SET_BASE_DAMAGE 109.

### 1.16 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | the moon split | the first `size/2 + 1` players Red, the rest Blue: one or two players all Red (`bg:36-50`) | a coin per player (8140021) | **rows wrong**, medium (R1) | G1, G13 |
| D2 | the intermission gates | under 66.6 % and 33.3 % (`bg:92`, `bg:99`) | HP 66 / 33: EventAI floors the percent (`ceai:223-235`), so under 67 % / 34 % | **rows wrong**, trivial (R2: 65 / 32 is the nearest from below; the integer percent cannot say 66.6) | G7, G8 |
| D3 | the intermission end | the fourth owl death; an owl that outlives its 60 s summon (TIMED_OR_CORPSE 60000, `bg:59-65`) never counts, so Worgen Dimension stays until the evade | the last owl's death with none alive (814015) | **module wrong**, low (module defect 2); the rows do the sane thing | G9 |
| D4 | the Anomalus timers | 15 / 24 / 9 s times `max(30, hp%) / 100`, read at each cast (`ba:33-36`) | four bands at the mid values (13.05 / 9.3 / 5.85 / 4.5 s for Overload) | **rows cannot** exactly (no multiplier in a row), low; R3 narrows the bands to 10 % steps | A1-A3, A8 |
| D5 | the Anomalus pick | the first eligible player in threat order (`ba:39-55`) | a random one, not the top (target 5) | **rows wrong**, low (R4); equal with two players | A1 |
| D6 | Arcane Bomb's caster | the target casts, Anomalus the original caster (`sp:47`) | the target casts, Anomalus the original caster: flags 2050 carry CF_SELF_FOR_TARGET, the aura's caster as the provided target (`sc:1175-1189`) | equal on both (the C++ also passes the aura as triggeredBy: no read sees it) | A5 |
| D7 | the zone's 8 s | an 8000 ms lambda (`ba:107`) | 8140002 delay 8 in whole seconds, df 20, no 0x200 / 0x4000: up to 1 s early (lesson 2) | **rows wrong**, low (R5) | A7 |
| D8 | Kruul's strike animation | SendAttackStateUpdate on each cast (`bu:141-150`) | 5999110's second step, command 160 (K2) | **closed** by the new core command 160 ATTACK_STATE_UPDATE (hitInfo 2, state 1, damage 0, after the cast that took) | H2 |
| D9 | the Mark's mana gate | mana != 0 (`sp:236-247`) | mana >= 1 % (9263003) | **rows wrong**, trivial (R6: a mana > 0 condition) | H5 |
| D10 | Kruul's enraged timers | each cast sets 15 s; the first enraged Mark / Call carry the phase-0 countdown (`bu:96`, `bu:106`) | fresh 15 s events from the phase change | **rows wrong**, low (R7) | H10 |
| D11 | the interrupt list | any spell with an interrupt effect (`be:51-57`) | an enumerated list of ids (6195801-6195857) | **rows wrong**, low (R8: a spell missing from the list is no Ire) | E1 |
| D12 | the Fury rule | Fury at every interrupt once 4 stacks hold (`be:58-61`) | once per 15 s while 4 stacks hold (6195860) | **rows wrong**, medium (R9) | E2 |
| D13 | the Echo cadence | a spell every update when free (`be:120-135`) | every 500 ms (6195866) | **rows wrong**, trivial (R10: 100 ms or accepted) | E4 |
| D14 | the King's Fury | queued: a Fury in progress finishes, the next follows (`bk:413-427`) | flags 1 interrupt any cast, a Fury in progress included | **rows wrong**, medium (R11) | C2 |
| D15 | Redemption | the nearest dead Pawn within 40 yd (`bk:98-114`) | every dead Pawn within 40 yd (8140023) | **rows wrong**, medium (R12) | C10 |
| D16 | the Bishop's bolt range | centre distance < 10 (`bk:142-145`) | EVENT_T_RANGE adds both bounding radii (`obj:1572-1596`): the near bolt ends at about 10 - radii (lesson 3) | **rows wrong**, low (R13) | C13 |
| D17 | the alone rates | the next interval chosen at cast time (`bk:201-210`, `bk:212-225`) | separate events switched by the condition at once | **rows wrong**, trivial (R14 or accepted) | C14, C22 |
| D18 | the Rook's Advance pick | was SPELL_SILENCE's range, 20 yd (a copy slip); fixed in 28cc17028: `bk:217` uses SPELL_ADVANCE, 40 yd | no range | equal since the fix (was module wrong, low, module defect 4) | C15 |
| D19 | Feedback and Hatred's school | DealDamage DOT with the school mask arcane / fire (`sp:249-273`) | DEAL_DAMAGE 48 has no school (`smgr:257-262`): no resistance, no school absorb | **rows cannot** until core item K1, low | S7, S9 |
| D20 | the Ley Charge stacks | AddAura plus SetStackAmount (`bi:89-90`) | four triggered casts (SPELL_GO lines on the wire, the same stacks) | equal on both (the read is the stack count, lesson 1) | N1 |
| D21 | the watcher list | a guid set of the four (`bi:103-137`) | a mark aura 22805 (8140013): a watcher that evades alone loses the mark | **rows wrong**, low (R15) | N2 |
| D22 | the Ley-Line follow-up | a 15000 ms lambda (`sp:84`) | 9262010 at delay 15 whole seconds, no 0x200 / 0x4000 (lesson 2) | **rows wrong**, low (R5) | N8 |
| D23 | the Ley-Line visual | SendSpellGo 1449 (`sp:95`) | dropped | **rows wrong**, trivial (R16: CF_SPELL_GO_ONLY 0x2000) | N8 |
| D24 | a watcher's death under 40 % | the recount drops the phase to 0 / 1 and the next update brings phase 2 back with a second 52136 (`bi:77-91`, `bi:180-184`) | phase 2 kept, one 52136 (6194608) | **module wrong**, low (module defect 3) | N13 |
| D25 | the Ley-Seeker loot | 61944 (no rows) | 2000291 (`ra:28-30`) | **decided** (B93): the C++ world takes 2000291 too, a data fix | N14 |
| D26 | the DEBUG yells | literal "DEBUG: ..." yells (1.1) | none | **module wrong**, trivial (module defect 1) | G12, S11 |
| D27 | the Mark's picks | distinct (`bu:60-75`) | distinct (df 0x20) | equal on both (the `ra` header is stale) | H4 |
| D28 | the Flock count | one per player, 12 at most (`sp:132-163`) | map event 9262001 caps at 12 | equal on both | G5 |
| D29 | the Pawns' Advance | `sp:202-224` | 9263101, command 109, 1.3 | equal on both | C6 |
| D30 | the portal timers out of combat | `bs:229-274` (before SelectHostileTarget) | OOC and IC events (5997302-5997305) | equal on both | P1, P2 |
| D31 | the draenei's first target | FindNearestHostilePlayer(50) | target 24 param 50 | equal on both | P1 |
| D32 | the Affinity's place | the caster's home position (`sp:80`) | Incantagos's spawn point (fixed) | equal on both while the home is the spawn | N7 |
| D33 | the summon types (shades, infernals, horsemen, draenei) | `be:98-116`, `bk:328-346`, `bs:229-274` | the same types and times | equal on both | E5-E8, C21, P1 |
| D34 | the Echo's Gaze timer | counts only the updates in which he is not casting (`be:81-93`, below the `IsNonMeleeSpellCasted()` return): with his casts back to back the first Gaze comes far later than 20-25 s | 6195865 counts fight time: a Gaze at a+20..a+25 | **rows wrong**, medium (R19), unless DECISION 7 rules the C++ wrong (module defect 7) | E3 |
| D35 | the Bishop's Heal and Silence | a due Heal or Silence retries each second (`bk:67-85`, `bk:118-134`) with no CF_INTERRUPT_PREVIOUS while his 2 s bolts chain back to back, so it lands only on a tick a bolt has just ended; the Redemption has the flag for this (`bk:101-102`) | 5997102 / 5997105 (flags 9: CHECK_RESULT) retry on every update and come before the bolt events 5997107 / 5997108 (NOT_CASTING), so they land as the first bolt ends | **module wrong**, low (module defect 9) | C8, C11 |

### 1.17 The four lessons of Emerald Sanctum, checked here

1. **Cast flags vs the C++ call** (a triggered cast sends no SPELL_START): every row's cast flags match the call: DoCastSpellIfCan
   / DoCast (flags 0): `ba:48`, `be:86`, `be:129`, `bi:191-267`, `bk:76-457`, `bu:84-143`, `bs:118-186`; triggered (flags 2):
   `ba:106`, `ba:128`, `ba:135`, `be:55`, `be:60`, `be:105-114`, `bi:169`, `bg:56`, `bk:290`, `bu:70`, `bs:106-107`,
   `sp:231-232` (flags 6); CastSpell false (flags 0): `bi:111-132`, `bk:143-145`, `bs:98`; CF_INTERRUPT_PREVIOUS (flags 1):
   `bk:107`; Episcopacy 34 = triggered + aura not present: `bk:140`, `bk:258`, `bk:360`. AddAura has no cast at all (`bg:47`,
   `bg:49`, rows ADD_AURA 74; `bi:89`, D20). So **triggered spells are judged by aura or hit lines, never by `start`**: G7, A6,
   A7, H4, H7, E1, E6, E7, C12, C18, N1, S10. One mismatch: the King's Fury (D14) is a queue, not a flag.
2. **Whole-second delays fire up to 1 s early**: two script delays here, 8140002 (8 s, A7) and 9262010 (15 s, N8); neither has
   0x200 (DELAY_MS) | 0x4000 (DELAY_FROM_PREVIOUS_UPDATE): D7, D22, R5. The EventAI timers are in milliseconds and safe.
3. **Pick and reach**: `GetDistance3dToCenter` in the C++ vs EVENT_T_RANGE's bounding radii: the Bishop's bolts (D16).
   The zone's 8 yd (`FindNearestPlayer(8)`, `ba:126`) vs 5999603's 8 yd pick (target type with a 8 yd radius, centre based):
   equal. Every "nearest hostile player" (P1) is target 24 (FindNearestHostilePlayer): equal.
4. **A stunned player cannot gossip or open; BoP loot needs one confirm per item**: no gossip NPC, no chest, no usable object in
   the raid. Three stuns land on players (Arcane Prison A3, Nether Banishment S2, Shield Bash C14) and one fear (Gaze of
   Incantagos N9): every loot step waits until One carries no 51107 / 51195 / 51219 / 51181 aura. Every boss drops BoP gear:
   `LootSlot` then `ConfirmLootSlot` per slot (5.1).

### 1.18 Objects, "O"

| # | Mechanic | Where | Class |
|---|---|---|---|
| O1 | three books, type 2 (questgiver): 2020098 "Khadgar'...", 2020111 "Recipes of Kezan", 2020112 "...of Ancients and Treants" | `b:gameobject` map 814 | E (6.11: they start quests 41310, 41373, 41375 and end none) |
| O2 | doors and collision, type 5: 3000297, 2008293 x2, 3000282 x3, 2008294 | `b:gameobject` | E (decor, unscripted) |
| O3 | the Anvil 179392 | `b:gameobject` | E |

## 2. Existing cards (read)

All eighteen sit in `test-cases/Upper-Karazhan-Halls/` (`MAP.tsv:683-700`, `INDEX.md:14-31`), each with a flat copy in trt's
`Claude outputs/karty/test/<id>.toml` (differing by CRLF and the card_meta lines only). No other flat card belongs to the raid
(a14 is Lower Karazhan; a27p, ar09, q3-probe are not UKH). None is a single mode-agnostic card: they are mode twins (`c` =
C++), the module-unload cards of the old way, or eyes cards.

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a17 (`_dungeon`, 458 lines, `console = "module unload"`, 8 steps, 4 eyes) | Echo, Anomalus with Two, the watchers, the moons and owls, the Kings, Kruul, the portals | partly: eyes clauses, module unload, one card for the raid | **drop**: every part has its uk- card |
| a17b (Anomalus, 135, module unload, 1 step) | the Unstable Magic Zone | partly: the old way | **drop**, uk-anomalus-zone |
| b206 (Anomalus, 105) | the same text as a17b | a copy | **drop**, uk-anomalus-zone |
| a17h1 / a17h1c (Anomalus, 125 / 124, 3 steps, 1 eye) | Overload -> Dampening and Bomb | yes, but a twin with an eye | **drop**, uk-anomalus |
| a17h4 / a17h4c (Gnarlmoon, 2 steps, 1 eye) | the moons, Flock, Lunar Shift, Owl Gaze | partly: no moon split read | **drop**, uk-gnarlmoon-moons, -kit, -intermission |
| a17h3 / a17h3c (Incantagos, 2 steps, 1 eye) | Ley-Line Disturbance | partly: the 15 s edge unread | **drop**, uk-incantagos-p1 |
| a17h5 / a17h5c (Kings, 3 steps, eyes, 2 expect_fail on a17h5) | Pawns' Advance and Redemption | partly | **drop**, uk-council-pawns, uk-council-knight-dead |
| a17p / a17pc (Kings, 3 steps) | Pawns' Advance via `.npc summon` (dead Pawns count) | yes, a twin; `.npc summon` is not the King's summon | **drop**, uk-council-pawns |
| a17h6 / a17h6c (Kruul, 2 steps, 2 eyes, the bot Mago) | Call and Mark | partly | **drop**, uk-kruul |
| a17h7 / a17h7c (Sanv, 141 / 142, 3 steps; a17h7c "i2 ONLY") | Hatred, Form Rift Elemental, Feedback | yes, a twin with a world restriction | **drop**, uk-sanv-feedback, uk-rift-portal |
| ar22 (`_dungeon`, 167, 2 steps, 8 eyes) | Incantagos's stacks and the Rift Portal | eyes only | **drop**, uk-incantagos-watchers, uk-rift-portal |

Keep 0, rewrite 0, drop 18 (with their 18 flat copies: `git rm` on trt main, `feedback_retire_removes_flat`), once the uk- cards
are green on both modes (DECISION 1).

Done 2026-11-29: the uk- cards are green 27/27 on w2 and w1, and the 18 folders and their flat copies are retired.

Clause mapping (old -> new rows): a17 Echo -> E1-E8; a17 Anomalus, a17h1 -> A1, A3, A5; a17b, b206 -> A6, A7; a17 watchers, ar22
-> N1-N4; a17h3 -> N7, N8; a17 moons, a17h4 -> G1, G3-G5, G10, G11; a17 Kings, a17h5, a17p -> C2, C6, C10; a17h6 -> H4-H7; a17
Sanv, a17h7 -> S5, S7, S9, P1-P4.

## 3. Gap classes (every E and U line)

- **E** (24): W1, W3 (start-up only); G2, A9, H8, E9, E10, C7, C23, C24, P5, N15, N17 (data or kits); G12, S11 (the DEBUG yells,
  a defect); N14 (decided data); N16 (teardown); X1 (spell data); I1, I2 (no instance script, map 451); L8 (chance); O1-O3
  (objects, 1.18); the zone's 200 yd branch of A7 when only One is in the raid (a part of an M row).
- **U** (2): G13 (three or more players for the Blue share); H12 (three mana users for three Marks).

## 4. Party

One, Alliance, level 60, `.god on` for every fight; heals by `.modify hp` (it sets max too: on One only, never on a boss); the
bosses' health only by `.damage` pushes until the gate; adds killed one by one (no `.aoedamage`). Four cards need more than One:
- **Two** (grouped by t1_char `group` / `group_member` rows, One 1, Two 4, `reference_grouped_login`): uk-anomalus,
  uk-anomalus-zone, uk-anomalus-bands (a second player on the threat list who is not the victim).
- **Mago** (the mage bot of a17h6, grouped): uk-kruul, uk-kruul-enrage (a mana user for the Mark), uk-echo-ire (Counterspell
  2139 as the interrupt), uk-council-pieces and uk-council-rook-dead (a ranged player for Advance, a mana user for Silence).
The bot drops GM out of reach first (`reference_bot_frozen_while_master_gm`).

### 4.1 Character and faction

Lead: One (Alliance) on every card. Karazhan lies in Deadwind Pass; every boss is hostile to both factions and the raid is
neutral content, so One leads (`feedback_lead_faction_by_content`).

## 5. Card plan (27 cards)

Prefix `uk-` (free: no hit in the test-case folders, `MAP.tsv`, `INDEX.md`, the flat cards). Every card: one file for both modes,
C++ run on w2, rows run on w1 (Windows lab only, WINLIMIT), lab = false. Checks the rows miss today carry a per-world
`expect_fail` on w1 naming the R item; it is lifted when that R is applied and its run is green. G9's 60 s edge (D3) and N13
(D24) carries `expect_fail` on w2 naming module defect 3; E3 (D34) carries one on w1 naming R19. The worlds are in the state of 1.15 before a run. New folder:
`Echo-of-Medivh`.

**Part 1 (Gnarlmoon, Anomalus, Kruul, Echo of Medivh; 12 cards).** Echo stands in the tower with Gnarlmoon and Anomalus, so he
rides in part 1; Kruul is outdoors but in part 1 by the owner’s split.

| Card | Folder | Lead | Rows covered | Setup (one line) | Lab need | Est |
|---|---|---|---|---|---|---|
| uk-gnarlmoon-moons | `Gnarlmoon` | One | W2, G1 (D1) | unbind, `.go creature 2583091`, walk into melee | none | 40 s |
| uk-gnarlmoon-kit | `Gnarlmoon` | One | G3-G6 | the moons' entry, melee hold to a+60 | none | 90 s |
| uk-gnarlmoon-intermission | `Gnarlmoon` | One | G7-G11 (D2, D3) | the moons' entry, push to 65 %, owls one by one, push to 32 %, owls one by one | none | 150 s |
| uk-anomalus | `Anomalus` | One | W2, A1, A3, A4, A5 (D5, D6) | unbind, `.go creature 2583092`, One alone to a+12, then Two attacks, One within 5 yd of Two | none | 70 s |
| uk-anomalus-zone | `Anomalus` | One | A2, A6, A7 (D7) | uk-anomalus's entry, hold to the 59996 create, One inside it, the next one outside | none | 90 s |
| uk-anomalus-bands | `Anomalus` | One | A8 (D4) | uk-anomalus's entry, 20 s at 90 %, push to 25 %, 20 s | none | 80 s |
| uk-kruul | `Kruul` | One | W2, H1-H7 (D8, D9) | unbind, `.go creature 2583556`, One and Mago into melee, hold to a+45 | none | 70 s |
| uk-kruul-enrage | `Kruul` | One | H9-H11 (D10) | uk-kruul's entry, push to 24 % at a+20, hold to e+40 | none | 80 s |
| uk-echo | `Echo-of-Medivh` | One | W2, E3, E4 (D13, D34) | unbind, `.go creature 2583093`, melee hold to a+30 | none | 50 s |
| uk-echo-ire | `Echo-of-Medivh` | One | E1, E2 (D11, D12) | uk-echo's entry, Mago counterspells at each cast, five times | none | 80 s |
| uk-echo-phases | `Echo-of-Medivh` | One | E5-E8 | uk-echo's entry, pushes to 79, 49 (hold 25 s), 19 | none | 80 s |
| uk-loot-1 | `_dungeon` | One | L1-L4 | `.quest add` of the quests 6.14 names for 41412 / 41414, each boss of part 1 `.damage` dead in turn, loot with confirms | none | 180 s |

**Part 2 (Kings Council, Sanv Tas'dal with the Rift Portals, Incantagos; 15 cards). Built: the 15 cards are generated by `uk_cards.py` (REVIEW-cards.md, "Part 2 build").**

| Card | Folder | Lead | Rows covered | Setup (one line) | Lab need | Est |
|---|---|---|---|---|---|---|
| uk-council-pieces | `Kings-Council` | One | W2, C3-C5, C9, C14, C15, C18, C19 (D18) | unbind, `.go creature 2583557`, One steps 15 yd west, Mago (god, `.bot stay`) is summoned there, One walks back to melee, hold to a+60 | none | 80 s |
| uk-council-pawns | `Kings-Council` | One | C6, C8 | the pieces' entry, wait for three Pawns, `.npc info` damage per count, push a Pawn to 70 % | none | 90 s |
| uk-council-rook-dead | `Kings-Council` | One | C2, C11, C20 | the pieces' entry, the Rook `.damage` dead at a+5 | none | 60 s |
| uk-council-knight-dead | `Kings-Council` | One | C10, C17 (D15) | the pieces' entry, two Pawns killed, the Knight dead | none | 80 s |
| uk-council-bishop-dead | `Kings-Council` | One | C16, C21 | the pieces' entry, the Bishop dead at a+5, hold 40 s | none | 60 s |
| uk-council-alone | `Kings-Council` | One | C1, C12, C22 (D17) | the pieces' entry, Bishop, Knight dead; the Rook alone 20 s, dead; the King alone | none | 90 s |
| uk-council-fury | `Kings-Council` | One | C2 (D14) | the pieces' entry, the Rook and the Knight dead 0.5 s apart | none | 40 s |
| uk-bishop-bolts | `Kings-Council` | One | C13 (D16) | the pieces' entry, One at 8 yd centre distance from the Bishop (his victim), then 12 | none | 50 s |
| uk-sanv | `Sanv-Tasdal` | One | W2, S1-S6 | unbind, `.go creature 383556`, melee hold to a+15, push to 79 %, hold 20 s | none | 70 s |
| uk-sanv-feedback | `Sanv-Tasdal` | One | S7-S10, S13 (D19) | uk-sanv's entry, push to 49 %, hold to q+65 with the curse, cleanse, again; push to 19 %; `.damage` dead, hold 10 s by a portal | none | 120 s |
| uk-rift-portal | `Sanv-Tasdal` | One | P1-P4, S12 | uk-sanv's entry, push to 79 %, hold 55 s by a portal, leave | none | 90 s |
| uk-incantagos-watchers | `Incantagos` | One | W2, N1-N5 (D20, D21) | unbind, `.go creature 2583090`, the four watchers killed one by one | none | 70 s |
| uk-incantagos-p1 | `Incantagos` | One | N6-N10 (D22, D23) | the watchers' entry, melee hold to v+60 | none | 90 s |
| uk-incantagos-p2 | `Incantagos` | One | N11-N13 (D24) | unbind, `.go creature 2583090`, three watchers killed, push to 39 %, the fourth killed, hold to q+15 | none | 120 s |
| uk-loot-2 | `_dungeon` | One | L5-L7 | `.quest add 41312`, each boss of part 2 `.damage` dead in turn, loot with confirms | none | 180 s |

Within one world: the cards of one boss share his instance and run one after another; two cards of different bosses may run
side by side (no global state; "not with <card>" for the same boss). A kill leaves the boss dead for 120 s (I1): the next card
of that boss unbinds first. Split: every card is already one boss and one or two
mechanics; the long ones (uk-gnarlmoon-intermission, uk-sanv-feedback) may be cut at the push.

### 5.1 Card spec (the builder's notes)

- Marks: `a` (the boss's attack start on One), `p` (a phase push passed), `q` (the 50 % push passed), `e` (Kruul's 50878),
  `v` (Incantagos's 52134), `c` (an Affinity create), `d` (a piece's death).
- Windows: the C++ timer plus 1.5 s on the upper edge and minus 1 s on the lower; spell reads are `start <id> by <entry>` for
  cast spells only, aura / hit lines for triggered ones (1.17 lesson 1).
- A timer that waits while the boss casts or chases (G3, E4, N10, C19) is judged as a count over a window, never as a gap.
- A premise is a yes/no Lua test (`UnitCanAttack`, `GetItemCount`, `UnitDebuff`), printed as 1 / nil.
- Loot: `autoLootDefault=1` plus `LootSlot` and `ConfirmLootSlot` for each slot (BoP); after any stun or fear (A3, S2, C14, N9)
  the loot step waits until One has none of 51107, 51195, 51219, 51181; read by `GetItemCount` before and after.
- No `expect_fail`: every rows item a card reads (R1, R2, R5, R7, R9, R11-R13, R16, R19, S13's 8140219) is in the rows package
  and every module defect a card reads (3, 8, 9) is fixed in the module, so a red on either world is a defect to name; G9's 60 s
  edge (module defect 2) is not read.
- No eyes clauses: the moons, stacks and stuns are aura lines, the summons are create / destroy lines, damage is the hit line.
- `depends`: `core:modules/mod-upper-karazhan-halls/`, `rows:<stamp of uk-rows>`, `trt:crates/trt/`.

## 6. Open checks (the lab, read-only)

Read by the lab on 2026-11-27 on w2 and w1 (the port notes, team notes; raw output `<wow>\scratch\uk1\w2.txt`, `w1.txt`). Three
queries are given as they ran (3, 6, 10) and one widened (13); the results are folded into the rows they touch.

1. `SELECT entry, ai_name, script_name, unit_flags, spell_list_id, loot_id FROM creature_template WHERE entry IN (59967,59968,59970,59971,59972,59973,59981,59989,59990,59991,59996,59997,59998,59999,61939,61946,61951,61958)`: EventAI on every entry but 59972 (empty ai_name), the script names kept, on both worlds (`ra` is on w2 too, 1.15); 59967 spell_list 0 on both; loot 2000205 (59967), 2000213 (61958), 2000291 (59989), 59981, 59991, 61939, 61946, 61951; unit_flags 59973 768, 59996 33554432, 61946 134217728.
2. `SELECT creature_id, COUNT(*) FROM creature_ai_events WHERE creature_id IN (<the list of 6.1>) GROUP BY creature_id`: 59967 4, 59968 8, 59970 9, 59971 8, 59973 5, 59981 11, 59989 1, 59990 1, 59991 11, 59996 3, 59997 3, 59998 3, 59999 1, 61939 5, 61946 22 (6194601-16, 6194620-25; 17-19 never written), 61951 16, 61958 65 (6195801-57, 6195860-67; 58-59 never written). 5999111 is Kruul's (event 17 for his summon 59990); 59990 has only its base 5999001.
3. `SELECT FLOOR(id/100) AS p, COUNT(*) FROM creature_ai_scripts WHERE FLOOR(id/100) IN (<the list of 6.1>) GROUP BY p`: 59967 4, 59968 12, 59970 9, 59971 8, 59973 6, 59981 20, 59989 1, 59990 2, 59991 19, 59996 8, 59997 5, 59998 5, 59999 1, 61939 13, 61946 53, 61951 16, 61958 69. The range form (`BETWEEN 5996701 AND 6195867`) also caught 59992 Minor Arcane Elemental (1) and 59993 The Lost (2), base EventAI of two entries with no spawn and no summoner (1.1); 60597 (1, w1 only), the Maddened Vault Guard's 6059701 of `sql/d6/stormwind_vaults_as_rows.sql` (the Vaults rows on w1); and other modules' prefixes. `SELECT id, COUNT(*) FROM generic_scripts WHERE id BETWEEN 8140001 AND 8140031 OR id BETWEEN 9262001 AND 9262099 OR id BETWEEN 9263001 AND 9263006 OR id = 9263101 GROUP BY id`: 8140001-8140031 all there (8140010, 8140023 two steps; 8140013, 8140014 three); 9262010 seven; 9262020, 9262021, 9262030 four; 9262040 five; 9263001-06 one, two, two, two, two, one; 9263101 one.
4. spell_scripts 51083 2, 51086 2, 51185 1, 51199 3, 51203 1, 51205 1, 51216 1. aura_event_script: 51087 event 2 -> 9263003; 51100 effects 0, 1, 2 event 1 -> 9263002; 51166 event 3 -> 9263006; 51210 event 3 -> 9263101. spell_damage_falloff 51099: 7000 / 1 / 69.697 / skip_caster 1.
5. effect1 77 on the seven of `u262` (X1); the script names bind the module (1.15).
6. `SELECT entry, COUNT(*) FROM creature_spells WHERE entry IN (599670,599720,599740,599760,599770,599780,599890,599940,599950,599990,619390) GROUP BY entry` (the table is keyed by `entry`): ten lists, one row each; 599670 absent (C23).
7. `SELECT entry, COUNT(*) FROM creature_loot_template WHERE entry IN (61951,61939,2000213,59991,61946,59981,2000205,2000291,61944) GROUP BY entry`: 59981 21, 59991 24, 61939 8, 61946 11, 61951 10, 2000205 23, 2000213 10, 2000291 646; 61944 none (N14, D25).
8. bonding: 41373 1, 41403 1, 41412 4, 41414 4, 41485 0, 55482 1, 55489 1, 55490 1, 69001 1 (1.14).
9. The free range 8140101-8140299: 0 in all four tables, both worlds.
10. `SELECT guid, id, position_x, position_y, position_z, spawntimesecsmin, spawntimesecsmax FROM creature WHERE map = 814 AND id IN (59967,59968,59970,59971,59981,59991,61939,61946,61951,61958)` (the columns are spawntimesecsmin / max): one spawn each at the 1.1 points (Sanv z 22.1349, Kruul z 13.2337), all 120 / 120 s (I1).
11. Slot 1 (ReqCreatureOrGOId1 / ReqItemId1): 41312 item 41371; 41353 item 41403; 41369 item 61731; 41370 item 41413; 41384 creature 61939 and item 61759. gameobject_questrelation: 2020098 starts 41310, 2020111 starts 41373, 2020112 starts 41375; no involvedrelation (O1).
12. map_template 814: map_name "Tower of Karazhan", map_type 2, 40 players, reset 5, script name empty; no areatrigger_teleport to 814 (1.2).
13. `SELECT condition_entry, type, value1, value2 FROM conditions WHERE condition_entry BETWEEN 814001 AND 814037 OR condition_entry = 10814003 OR condition_entry BETWEEN 9262001 AND 9262009 OR condition_entry BETWEEN 9263001 AND 9263003` on w1 (widened to 814037 and 10814003, which `ra` writes): as run (to 814036), 814004-814036 present and 814001-814003 absent (never written); 9262001-09 and 9263001-03 present (9263003 type 42, 1, 1: mana >= 1 %, D9). 814037 and 10814003 are 6.14.
14. **Read** (the lab, 2026-11-27, the same on w1 and w2): `SELECT entry, ReqItemId1, ReqItemId2, ReqItemId3, ReqItemId4 FROM quest_template WHERE 41412 IN (ReqItemId1, ReqItemId2, ReqItemId3, ReqItemId4) OR 41414 IN (ReqItemId1, ReqItemId2, ReqItemId3, ReqItemId4) OR entry IN (41369, 41370)`: the quests that make Cosmic Residue and the Anima drop (L1, L3, uk-loot-1's `.quest add`); and `SELECT * FROM conditions WHERE condition_entry IN (814037, 10814003)` on w1. Result: item 41412 (Cosmic Residue) is quest 41369's ReqItemId3 and item 41414 (Anima of the Guardian) is quest 41370's ReqItemId3; no other quest names them; the loot rows 61951 / 41412 and 2000213 / 41414 are at -100, so both are quest drops (uk-loot-1 adds 41369 and 41370 by `.quest add` and removes them again in its Restore). Conditions: 814037 is type 38 (20, 2, 0, 0); 10814003 is type -1, the AND of 814004 / 814005 / 814006; both are present on both worlds.

## 7. Notes for the first runs, lab questions

- Kruul and Sanv stand in the outdoor part of map 814, about 4000 yd from the tower: their cards hop by `.go creature` and never
  walk between bosses.
- uk-anomalus: Two must be on the threat list and not the victim (One holds aggro); Two stays within 5 yd of One for the Bomb.
- uk-echo-ire: SpellHit fires on any hit of a spell with an interrupt effect, a cast to cut or not (`be:51-63`); the Ire count is by
  the aura stacks (51109 stacks to 4).
- Every boss respawns 120 s after his death (6.10): a card that follows a kill of the same boss unbinds first or waits for the
  respawn; the loot cards loot within the 2 min.
- Sanv respawns with his guards: `creature_groups` flags 30 (0x8 OPTION_RESPAWN_TOGETHER) ties guids 383557 / 383558 (the 59980 guards, spawntimesecs 120) to
  him (leader 383556), so he stands again about 120 s after the guards die, 3.8 s after his own death in w2-20261128-212835. The guards die to his own
  Overflowing Hatred in phase 1, so in uk-sanv-feedback (S13) he is killed about 116 s after them: a read after his death that needs him dead must come
  at once (S13 is read in the death tick). No Sanv card kills guards on purpose; uk-sanv-feedback is the one whose kill falls close to the 120 s, and its
  clause is not hurt by it (no new creates after his death are read, nothing waits for his corpse).
- uk-bishop-bolts: One's centre distance is read with the trt pos line of both units before the clause; the Bishop must keep One
  as his victim (One holds aggro on him alone).
- uk-gnarlmoon-intermission: the owls enrage at 60 s; kill them inside it (D3's 60 s edge is not read).

## 8. Coverage check (Opus)

### 8.1 Every row to its card

M rows and their card: W2 every card; G1 uk-gnarlmoon-moons; G3-G6 uk-gnarlmoon-kit; G7-G11 uk-gnarlmoon-intermission; A1, A3,
A4, A5 uk-anomalus; A2, A6, A7 uk-anomalus-zone; A8 uk-anomalus-bands; H1-H7 uk-kruul; H9-H11 uk-kruul-enrage; E3, E4 uk-echo;
E1, E2 uk-echo-ire; E5-E8 uk-echo-phases; C3-C5, C9, C14, C15, C18, C19 uk-council-pieces; C6, C8 uk-council-pawns; C2, C11, C20
uk-council-rook-dead; C10, C17 uk-council-knight-dead; C16, C21 uk-council-bishop-dead; C1, C12, C22 uk-council-alone; C2
uk-council-fury; C13 uk-bishop-bolts; S1-S6 uk-sanv; S7, S8, S10, S13 uk-sanv-feedback (S9 not a card check, see its row); S12, P1-P4 uk-rift-portal; N1-N5
uk-incantagos-watchers; N6-N10 uk-incantagos-p1; N11-N13 uk-incantagos-p2; L1-L4 uk-loot-1; L5-L7 uk-loot-2.

### 8.2 Module defects, rows defects, the rows package

Module defects (a fix on a branch off fork/1181dev; each behaviour change copied into the rows in the same package):
1. The DEBUG yells (`bg:38`, `bg:55`, `bg:72`, `bg:80`, `bs:88`, `bs:99`, `bs:108`): remove (D26). Trivial.
2. Gnarlmoon's intermission end counts deaths: an owl that times out alive (60 s) leaves Worgen Dimension on (`bg:59-65`,
   `bg:76-85`); end it when no owl is left, as the rows do (D3). Low.
3. A summoned Ley-Seeker under 40 % drops Incantagos to phase 0 / 1 and back (`bi:75-90`); keep phase 2 (D24). Low.
4. The Rook's Advance picked with SPELL_SILENCE's range (`bk:215`); fixed in 28cc17028 (SPELL_ADVANCE, D18).
5. No instance script for map 814 (I1): no boss state, no lockout per boss. Low, design (a new instance script is a feature).
6. `rd:3`, `rd:15` carry task tokens (AM1, AM2); the README's module-off section (`rd:28-35`) is stale since `ra`; the conf
   text "The dungeon's spell and aura scripts are the core's either way" is stale since the scripts moved into the module. Doc.
7. Only on DECISION 7's alternative: the Echo's Gaze timer sits below the cast return (`be:81-93`), so it barely counts while
   he casts back to back; move it above the return as the Shade timer is (D34). Low.
8. Sanv had no JustDied: the three unkillable portals outlived him and kept sending draenei (S13). Fixed in the module (commit
   3e81cb551: JustDied despawns them as Reset does, `bs:69-82`); the rows have it too, death event 8140219 (command 68 on the 59973 within 300 yd). Low.
9. The Bishop's Heal (`bk:67-85`) and Silence (`bk:118-134`) retried each second without CF_INTERRUPT_PREVIOUS while his 2 s
   bolts chained, so they landed only by chance (D35). Fixed in the module (commit 212afcb92: both take the flag, as the Redemption
   has, `bk:101-102`); the rows cast them with flag 1 (5997102, 5997105). The cards carry no `expect_fail` for it.

Rows defects: D1, D2, D5, D7, D9-D17, D21-D23, D34 (rows wrong); D4 (rows cannot exactly); D19 (until K1); D8 (closed by core command 160); D3 is the module's
(the rows already end on no owl alive). Stale
comments: the `ra` header's Mark line ("may pick a player twice"; df 48 is distinct, D27), `u262:28-31` ("Redemption respawns at
the spawn point"; `u262:84` is in place, datalong2 1). Stale too: 8140009's comment names Arcane Missiles for 51120, which is
Arcane Bolt. Task tokens in comments: `ra:1-30` (EPIC10, AM1, R8, B263p, B93, a trt path) and the
aura_event_script comment at the end of `ra` (B263p), `u262` (B262, E22, B263, a spec path), `u263:5` (B263), `u264:5` (B264): the rule is no task names in
code. The rows live in the top-level `sql/d6/`, not in the module (`project_migration_ships_with_module`): move them into
`modules/mod-upper-karazhan-halls/sql/` with the package (DECISION 4).

**Rows package `uk-rows`**, ids **8140101-8140299** (free in fork/1181dev `sql/`, `modules/`, `src/`, in trt and in the
fork/tc, cards, es and rows branches; 6.9 confirms per world; under the mediumint cap 16777215), with a restore:
- R1 the moon split (D1): 6193901 runs 68 START_SCRIPT_FOR_ALL over the players with a map counter (as 9262030's map event):
  the first `floor(n/2) + 1` Red, the rest Blue (needs the player count first: a counting pass, then the assigning pass).
- R2 the intermission gates at HP 65 / 32 (D2), or accepted as equal in effect (DECISION 3).
- R3 the Anomalus bands in 10 % steps from 100 to 30 (seven bands, each at its mid value) (D4).
- R4 the first eligible pick in threat order (D5): target 36 with the threat order, if the core gives one; else accepted.
- R5 0x200 | 0x4000 on 8140002 (8000 ms) and 9262010 (15000 ms) (D7, D22).
- R6 the Mark's mana gate as mana > 0 (D9).
- R7 Kruul's enraged Mark and Call carry the phase-0 countdown (D10): the enraged events start at 0 and test the old timer's
  remaining time through a counter, or accepted (low).
- R8 the Echo interrupt list regenerated from spell_template (every spell with an interrupt effect), not hand-listed (D11).
- R9 Medivh's Fury at every interrupt with 4 stacks (D12): event 8 rows gain a second step, 51110 under a 4-stack condition.
- R10 the Echo cadence at 100 ms (D13), or accepted.
- R11 the King's Fury queue (D14): flags 0 plus a counter on the King; his own event casts the next Fury after the current one.
- R12 Redemption on the nearest dead Pawn only (D15): target 8 nearest dead, one step.
- R13 the Bishop's bolt range by centre distance (D16): the near / far split moved by the radii sum, or a condition on the
  centre distance.
- R14 the alone rates chosen at cast time (D17), or accepted.
- R15 the watcher list by guid (D21): a per-summon marker that survives an evade.
- R16 the Ley-Line visual by CF_SPELL_GO_ONLY 0x2000, spell 1449 (D23).
- R17 the rows follow module defects 1-4 and 8 when fixed (D3 already, D24, D18, D26 none, S13 a death event: 8140219).
- R18 the comments: strip the task tokens, fix the stale lines; move the files into the module.
- R19 the Echo's Gaze timer counts only while he is not casting (D34): 6195865 gains PRECISE 0x80 and TIMER_COUNT_COND 0x4000
  with a condition "not casting" on himself (CONDITION_IS_CASTING 104, flags 3 reversed); dropped if DECISION 7 takes the
  alternative.

Core item:
- **K1** SCRIPT_COMMAND_DEAL_DAMAGE 48 gains a school (a datalong or data field: the school mask; damage type DOT), so Feedback
  and Hatred take resistances and school absorbs as the C++ DealDamage does (D19). Generic, no raid ids.
- **K2** filed: command 160 ATTACK_STATE_UPDATE, an attacker state update from the source to the target (D8).

To the owner: nothing (every D has a row form or a default); the reviewer rules the DECISIONS.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | the yells on no line or a second one; every spell read on a late first line or a count off its range; G1 on a Blue moon solo (D1 on rows); E2 on no 5th Fury (D12); C2 on a cut Fury (D14); C10 on two risen Pawns (D15); C13 on the far bolt at 8 yd (D16); E3 on a Gaze inside a..a+30 (D34); A7 and N8 on the early edge (D7, D22) |
| 2. GM-set vs played | played: the walks, the pulls, One's melee, Mago's Counterspell, the kills of adds, the loot; GM-set: the hops, the unbind, god mode, `.damage`, `.quest add` |
| 3. places a player cannot reach | none: the tower rooms and the two outdoor spots |
| 4. which world | W2 on every card (`.npc aiinfo` on the subject) |
| 5. shortcut kills | `.damage` over the health (JustDied runs as at a real kill); the adds one by one |
| 6. anchored windows | every window hangs on a mark of 5.1, never on the clock alone |
| 7. scaled | none: no `LabScaled` timer in the module or the EventAI |
| 8. what the cards do not see | the E and U rows (section 3); D3's 60 s edge; D19's resistances (One has none) |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on w1 the script-not-found lines are the start's |
| 10. staleness | `depends` as 5.1 |
| 11. Setup does only its subject | one unbind, one hop, the premises, `.god on`; the pushes that reach a phase are judged steps |
| 12. the lead's faction | One (Alliance): neutral content (4.1) |

## DECISIONS (for the reviewer; the default first)

1. Old cards: default **drop all eighteen** (a17, a17b, b206, a17h1, a17h1c, a17h3, a17h3c, a17h4, a17h4c, a17h5, a17h5c,
   a17p, a17pc, a17h6, a17h6c, a17h7, a17h7c, ar22, with their flat copies) once the uk- cards are green on both modes;
   alternative keep a17p until uk-council-pawns is green.
2. D3 / D24 / D18 / D26 / S13 / D35: default fix the module (defects 1-4, 8 and 9) on one branch off fork/1181dev, the rows following
   in uk-rows; alternative only defects 1 and 4 (the two without a behaviour question).
3. D2, D13, D17: default make the rows the nearest (R2, R10, R14); alternative accept them as equal in effect.
4. The rows' home: default move `ra` / `rr` into `modules/mod-upper-karazhan-halls/sql/` with uk-rows; alternative leave
   them in `sql/d6/` as Emerald Sanctum's are.
5. D25: settled by B93: the Ley-Seeker loot 2000291; the C++ world takes it as data.
6. K1: default file it (generic DEAL_DAMAGE school); alternative accept D19 (One has no resistances; the hit numbers match).
7. D34, the Echo's Gaze: default the rows follow the C++ (R19; the C++ is not proven wrong, only odd); alternative rule the
   C++ wrong (its own reset says 20-25 s, the Shade timer above the return shows the pattern): module defect 7, R19 dropped,
   and E3 reads a Gaze at a+19..a+26.5 on both worlds.

## Counts

120 mechanic rows: M 94, E 24, U 2.

| Class | Rows |
|---|---|
| M (94) | W2, G1, G3-G11, A1-A8, H1-H7, H9-H11, E1-E8, C1-C6, C8-C22, S1-S10, S12, S13, P1-P4, N1-N13, L1-L7 |
| E (24) | W1, W3, G2, G12, A9, H8, E9, E10, C7, C23, C24, S11, P5, N14-N17, X1, I1, I2, L8, O1-O3 |
| U (2) | G13, H12 |

D: 35:

| Kind | Count | D |
|---|---|---|
| rows wrong | 17 | D1, D2, D5, D7, D9-D17, D21-D23, D34 |
| rows cannot (exactly, or until K1) | 2 | D4, D19 |
| closed by a core command | 1 | D8 |
| module wrong | 5 | D3, D18, D24, D26, D35 |
| decided | 1 | D25 |
| equal on both | 9 | D6, D20, D27-D33 |

Cards: 27 new, 0 rewritten, 18 dropped (with 18 flat copies), 0 kept. Parts: 2 (part 1: 12 cards, Gnarlmoon, Anomalus, Kruul,
Echo of Medivh, loot 1; part 2: 15 cards, Kings Council, Sanv Tas'dal and the Rift Portals, Incantagos, loot 2). Module defects:
9 (low 6, trivial 1, doc 1, and 7 only on DECISION 7's alternative). Rows package: needed (`uk-rows`, R1-R19, ids
8140101-8140299; core item K1 for D19). Open checks: 14; 6.1-6.13 read 2026-11-27, 6.14 open.

## Review (Opus, 2026-11-27)

**Verdict: GO.** Read against the module (`bg`, `ba`, `bu`, `be`, `bk`, `bs`, `bi`, `sp`, `ld`, `cf`, `rd` in full), `ra` in
full, `u263`, the core's CAST_SPELL path (`sc`) and the flag enums (`smgr`), and the lab’s reads of w2 and w1 (section 6). The
coverage holds: every boss, scripted NPC, trash AI, object and data table of map 814 has a row; the 27-card plan, the
two-part split, the 18 drops and the lead line (One, neutral content) stand. The must-fix items below are fixed in place;
none blocks building the cards, only the two items left open (DECISION 7, 6.14) touch a read.

1. **New D34 (rows wrong, medium, R19)**: the Echo's Gaze timer sits below the `IsNonMeleeSpellCasted()` return (`be:81-93`)
   and every one of his seven spells has a cast time, so the C++ Gaze comes far later than 20-25 s; 6195865 counts fight time.
   E3's read was a Gaze at a+19..a+26.5, which w2 would fail: now no Gaze over a..a+30, expect_fail on w1 naming R19.
   DECISION 7 offers ruling the C++ wrong instead (module defect 7).
2. **New S13 (M, module defect 8)**: Sanv has no JustDied; his unkillable portals outlive him and keep sending draenei, on
   both worlds. Read in uk-sanv-feedback; DECISION 2 takes it with defects 1-4.
3. **D6 settled, equal**: 9263002's flags 2050 carry CF_SELF_FOR_TARGET, so the Bomb's original caster is Anomalus as in
   `sp:47` (`sc:1175-1189`). Open D: 0.
4. **N13 / D24 rewritten**: a 51178 Ley-Seeker is a guardian, never a watcher (`bi:157-173`); the defect path is a watcher's
   death while he is under 40 % (the 40 % check runs from any phase below 2). uk-incantagos-p2's setup follows. N4 no longer
   reads vulnerability by `.damage` (it bypasses 51176's damage-taken modifier): the emote, no 51176, a swing hit above 0.
5. **Card reads that would have failed**: C16 Fortify and C20 Trample (and C11 Silence) count from the pull, not from the
   piece's death; S5 said Sanv's melee stops in phase 1 (it does not, `bs:197`); G6 read nothing of the raven's absorb (now
   One's hits deal 0 while Red, `bg:129-133`); Mago stood at 20 yd for Advance, the old C++ pick's edge (now 15 yd off One).
6. **Cites**: about forty line cites moved to the code at 67a10ab57 (Anomalus pick and the zone lambda, Kruul's Mark, Call,
   melee and enrage, every Council timer, `IsOnlyPiece` (which skips the King), the portal block, Incantagos's recount, the
   spell scripts); 1.1's event ranges carry the two gaps (61946 22 events, 61958 65) and 5999111 sits on Kruul.
7. **Section 6 folded in**: queries 3, 6 and 10 given as they ran (`creature_spells.entry`, `spawntimesecsmin/max`, a prefix
   group), 13 widened to 814037 and 10814003; 59992 and 59993 are unspawned base EventAI, 60597 is the Stormwind Vaults
   Maddened Vault Guard (w1 rows); 41373 is BoP, not bonding 4; the map name on the worlds is "Tower of Karazhan"; every boss
   respawns in 120 s (I1, card order); the books start 41310, 41373, 41375.
8. **Comments**: 8140009 calls 51120 Arcane Missiles (it is Arcane Bolt) and the aura_event_script comment at the end of `ra`
   carries B263p: both in R18. The conf text on the core's spell scripts is stale (module defect 6).

Counts now: 120 rows (M 94, E 24, U 2); D 34 (rows wrong 17, rows cannot 3, module wrong 4, open 0, decided 1, equal 9);
cards 27 new / 0 rewritten / 18 dropped; module defects 8; R1-R19; open checks 14 (13 read, 6.14 open).

Left for the lab: 6.14 (which quests need 41412 / 41414; conditions 814037 and 10814003 on w1). Left for the reviewer: DECISION 7 (D34)
and S13 under DECISION 2.
