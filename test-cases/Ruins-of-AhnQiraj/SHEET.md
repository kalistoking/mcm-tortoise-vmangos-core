# Ruins of Ahn'Qiraj (map 509) - coverage SHEET

The raid's coverage check (EPIC15.5, RA1). One row per mechanic of every boss, the Rajaxx event, the trash, the
instance and the objects, cited from the C++ of `modules/mod-ruins-of-ahnqiraj` on fork 1181dev (9b7e15a06) and from
the rows in `sql/d6/ruins_of_ahnqiraj_as_rows.sql`. Classes: **M** a card measures it, **E** excluded (data the
module does not own, start-up, restart, a defect with no consumer, a wait no run affords), **U** unmeasurable with the
party. Parity column: `=` equal, or a D id (section "Parity D").

Mode: module on (w2) = the C++ scripts found by `script_name` win; module off (w1) = EventAI runs the rows. The
spell scripts `spell_aq20_drain_mana` and `spell_rajaxx_thundercrash` go with the module; the rows carry them as
`spell_mod` / `spell_target_condition` 25676, 25754 and `spell_effect_health_damage` 25599 (as_rows header line 41).

## Sources

| Tag | File | Lines |
|---|---|---|
| h | src/ruins_of_ahnqiraj.h | 202 |
| in | src/instance_ruins_of_ahnqiraj.cpp | 782 |
| bk | src/boss_kurinnaxx.cpp | 183 |
| bm | src/boss_moam.cpp | 238 |
| bb | src/boss_buru.cpp | 394 |
| ba | src/boss_ayamiss.cpp | 454 |
| bo | src/boss_ossirian.cpp | 380 |
| ra | src/ruins_of_ahnqiraj.cpp | 272 |
| tr | src/ruins_of_ahnqiraj_trash.cpp | 748 |
| gt | src/ruins_of_ahnqiraj_guardian_tornado.cpp | 246 |
| ss | src/npc_sandstalker.cpp | 82 |
| ld | src/mod_ruins_of_ahnqiraj_loader.cpp | 38 |
| rd | README.md | 41 |
| rows | sql/d6/ruins_of_ahnqiraj_as_rows.sql | 1782 |
| base | sql/base/tw_world_creature_template / _ai_events / _ai_scripts / _spells / generic_scripts | - |

## 1. Inventory

### 1.1 Units

| Entry | Name | AI (base) | Module | Notes |
|---|---|---|---|---|
| 15348 | Kurinnaxx | boss_kurinnaxx | bk | part 1 |
| 15341 | General Rajaxx | EventAI, spells 153410 | none (instance hooks only) | part 1; base events 1534101-07 both modes, rows add 1534131-33 |
| 15385, 15386, 15388-15391 | Zerran, Yeggeth, Pakkon, Drenn, Xurrem, Qeez | EventAI / generic_spell_ai / spell list 153850 | none (instance hooks only) | the waves; 15387 is the Qiraji Warrior (tr) |
| 15392 | Captain Tuubid | boss_tuubid | tr:381-451 | wave with Warriors 15387 and Needlers 15344 |
| 15387 / 15344 | Qiraji Warrior / Swarmguard Needler | mob_qiraji_warrior / mob_swarmguard_needler | tr:461-649 | |
| 15471 / 15473 | Andorov / Kaldorei Elite | EventAI, spells 154710 / 154730 | instance only | gossip 6629/7048/7047, guid 1242569, start generic 154710 |
| 15340 | Moam | boss_moam | bm | part 1 |
| 15527 | Mana Fiend | spells 155270 | summoned by bm | |
| 15370 / 15514 / 15521 | Buru / Buru Egg / Hatchling | boss_buru / mob_buru_egg / none | bb | part 2; 15964 Egg Trigger is base EventAI |
| 15369 / 15555 / 15546 / 15934 | Ayamiss / Larva / Swarmer / Hornet | boss_ayamiss / mob_zara_larva / none / none | ba | part 2 |
| 15339 / 15428 / 15590 | Ossirian / Sand Vortex / Crystal Trigger | boss_ossirian / mob_tornado_ossirian / none | bo, gt:173-216 | part 2 |
| 15338 | Obsidian Destroyer | mob_obsidian_destroyer (+ EventAI 1533801-02) | tr:37-90 | |
| 15320 / 15327 / 15333 / 15343 / 15324 | Soldier / Stinger / Silicate Feeder / Swarmguard / Gladiator | script names | tr | |
| 15335 | Flesh Hunter | mob_flesh_hunter (+ EventAI 1533501-09, removed by the rows) | ra:69-205 | |
| 15355 / 15537 / 15538 | Anubisath Guardian / its Warrior / Swarmguard | mob_anubisath_guardian / EventAI / spells | gt:30-171 | |
| 15318, 15319, 15325, 15336 | Drone, Collector, Wasp, Tail Lasher | EventAI | none | E (not module) |
| - | Sandstalker | npc_sandstalker | ss | never registered (rd:21-22) |

### 1.2 The way in

Silithus, the entrance trigger 4008 at -8425 1509 32; the old cards' standing spot `.go xyz -8370 1500 40 1` is a guess
that ran; `.instance unbind all` before each part. The arrival fall at Moam's spot (b72) is covered by aq20-moam
(its Setup worldport and its first `.go`) and the probe is removed.

### 1.3 The W rows (rows package, as_rows header lines 26-41)

Instance slots 0-6 (+ 9-14 transient), generic scripts 5090001-5090047, event script 509001 (crystal use, ends at once
with the module on), conditions 509000-509252, broadcast_text 509101-509106, gameobject guid 5090001 (the door).

## Kurinnaxx (K) - part 1

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| K1 | Aggro: the zone into combat, slot 0 in progress | bk:79-84 | 1534801-38 | `.npc aiinfo`, in combat | M | = | aq20-kurinnaxx |
| K2 | Mortal Wound 25646 on the victim, 8-10 s | bk:124-130 | yes | combat log | M | = | aq20-kurinnaxx |
| K3 | Sand Trap: GO 180647 at a random attacker's spot, 5.1-7 s (first 7 s), owner set | bk:134-145 | 1534814 | `.gobject near` 180647 | M | = | aq20-kurinnaxx |
| K4 | The trap deleted 5 s later (nearest 180647) | bk:98-108 | 5090001 | 180647 gone after 6 s; not readable: One's melee spot uses the trap's charge before the 5 s clean (a later `go-` is not trap 1's) | U | = | - |
| K5 | Wide Slash 25814, 10-15 s first, then 12-15 s | bk:148-154 | yes | combat log | M | = | aq20-kurinnaxx |
| K6 | Thrash 3391, 1-5 s then 12-17 s | bk:157-163 | yes | no log line tells it from a swing (a24 runs) | U | = | - |
| K7 | Enrage 8269 at <= 30 % once, emote 10645 | bk:114-121 | HP event 29 | aura + emote after `.damage` to 25 % | M | D1 | aq20-kurinnaxx |
| K8 | Death: text 11720 as Ossirian over the map, slot 0 done | bk:86-94 | yes | yell in chat | M | = | aq20-kurinnaxx |
| K9 | JustRespawned: not started | bk:73-77 | - | - | E | = | - |
| K10 | Melee | bk:165 | - | - | E | = | - |

## Rajaxx event (R) - part 1

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| R1 | Andorov + his group loaded with waypoints once Kurinnaxx is done, Rajaxx not, no Andorov | in:498-505 | instance tick 5090035-47 (to cite in the rows wip) | `.npc near` Andorov after K8 | M | = (check) | aq20-andorov |
| R2 | Andorov not started / fail: gossip 6629 | in:341-433 | 1547131 | gossip text/options | M | = | aq20-andorov |
| R3 | Gossip start: generic 154710 (slot 1 in progress, shout, say, waypoints) | base generic 154710 | same | his say, he walks | M | = | aq20-andorov |
| R4 | A wave member's aggro starts Andorov (respawn, 154710, slot 1) if Rajaxx not done and Andorov not started/fail; clears the Rajaxx reset; the Rajaxx pull is the whole army by design (base `creature_linking_template`, flag 1, range 130), so the slot reads 1 after it and the card has no wave forbid; the aq20-rajaxx pull counts his two start yells once each (the rows' x31 events started him once per aggroing unit before the claim step); Zerran's and Yeggeth's own rows (in:142/144) are not isolable, their soldiers start him in the same update | in:132-173 | 1538831.. (7 entries), 1538537, 1538637 | Andorov's say, slot | M | = | aq20-waves, aq20-rajaxx |
| R5 | In progress: immunity off, gossip 7048, vendor off | in:341-433 | 5090035 | gossip, `.npc info` flags | M | = | aq20-andorov |
| R6 | Andorov/Elite death: respawn 4 days if Kurinnaxx not done or Rajaxx in progress, else 15 min | in:284-319 | 1547131, 1547331 | - | E | = | - |
| R7 | Rajaxx not started with Kurinnaxx done: squad respawn 15 min | in:341-433 | 1534132 | - | E | = | - |
| R8 | A wave member evading resets Rajaxx 2 s later | in:175-205, 507-517 | (check) | Rajaxx out of combat after the wave's evade; after his death a wave evade leaves his corpse silent (Corpse step) | M | = (check) | aq20-rajaxx |
| R9 | An evading Elite takes Andorov's threat while he fights | in:175-205 | 1547332 | needs an Elite to evade mid-fight | U | = | - |
| R10 | Rajaxx aggro (slot 2, zone), death (slot 2 done, text 11434), enrage 30 %, slay text - base EventAI, not module | base 1534101-07 | + 1534131-33 | death text, slot | M | = | aq20-rajaxx |
| R11 | Thundercrash 25599 damage = max(200, health/2) | ra:242-256 | spell_effect_health_damage 25599 | damage line vs One's health | M | = | aq20-rajaxx |
| R12 | Rajaxx death: Cenarion Circle (609) +3x50 +45 per living helper (Andorov counts) to the loot owner's group, rank <= 7 | in:588-658 | 1534133 | GetFactionInfo before/after | M | = | aq20-rajaxx |
| R13 | Rajaxx death: Elites in 400 yd despawned (4 days) if Andorov is dead | in:588-658 | 1534133 | needs Andorov dead | U | = | - |
| R14 | Rajaxx done: Andorov vendor, gossip 7047, 4-day respawn, squad immune to NPCs | in:341-433 | 1534133 | gossip/vendor | M | = | aq20-rajaxx |
| R15 | Andorov base EventAI: immune 5 s, despawn 130 s after Rajaxx | base 1547104-05 | same | - | E | = | - |
| R16 | Andorov death: gossip flag off | in:284-319 | 1547132 | - | E | = | - |
| R17 | Needler / Warrior death: despawn 3 s (respawn 4 days) | in:284-319 | (check) | gone from `.npc near` after 4 s | M | = (check) | aq20-waves |
| R18 | Yeggeth shield list and GetData64(16) | in:113-125, 146-148 | - | no consumer | E | = | - |
| R19 | Load: in progress -> not started, Andorov done -> not started; save on done | in:440-463 | - (D8) | restart | E | D8 | - |
| R20 | Tuubid: Attack Order 25471 on a random player every 9 s (first 5 s), SAY -1900117, old mark off | tr:381-451 | 1539231.. | "Kill <name>!" + aura | M | = | aq20-waves |
| R21 | Tuubid: Cleave 26350, 8 s then 10 s | tr:381-451 | yes | combat log | M | = | aq20-waves |
| R22 | Tuubid: Sunder Armor 24317 cast on himself | tr:442 | at his victim | Sunder on One | M | D2 | aq20-waves |
| R23 | Warrior / Needler follow Tuubid's mark every 1.4 s, only in his group and while he lives | tr:461-649 | 5090002 + cond 509001 | the soldier's target = the marked one (One + Pali) | M | D3 | aq20-waves |
| R24 | Warrior: Enrage 8599 at <= 20 % | tr:461-564 | HP 20 | aura | M | = | aq20-waves |
| R25 | Warrior: Thunderclap 15588, 6-12 s then 6 s (range check always true) | tr:545 | (check) | combat log | M | = (check) | aq20-waves |
| R26 | Warrior: Uppercut 10966, 10-15 s then 10 s | tr:461-564 | yes | combat log | M | = | aq20-waves |
| R27 | Needler: Cleave 20684, 4-16 s | tr:571-649 | yes | combat log | M | = | aq20-waves |
| R28 | The lieutenants' base EventAI (Sunder phases, Cleave, Frightening Shout, Lightning Cloud, Shockwave, Sweeping Slam, Yeggeth generic_spell_ai, Zerran list) | base | same | - | E | = | - |
| R29 | The wave hooks also count the lieutenants as "a boss in combat" for the door | in:533-548 | 1538831.. door up | covered by I1 | E | D9 | - |

## Moam (M) - part 1

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| M1 | Aggro on a player in 60 yd (not feigning, attackable) | bm:93-105 | pull event | in combat when One walks in | M | D7 | aq20-moam |
| M2 | Aggro: zone, emote -1509000, mana 0 at every aggro, slot 4 in progress | bm:79-91 | 15340xx | UnitMana('target') 0 on both pulls; the emote is a text emote heard within 40 yd while Moam pulls One at 50-60 yd: not read | M | D4 | aq20-moam |
| M3 | Trample 15550, 6 s then 15 s | bm:204-210 | yes | combat log | M | = | aq20-moam |
| M4 | Drain Mana 25676 every 7 s (first 5 s): at most 6 targets, mana users with >= 1 % | bm:213-219, ra:229-240 | 1534012 + spell_mod / target cond | Pali drained, One (no mana) not | M | = | aq20-moam |
| M5 | Full mana out of stone: Arcane Eruption 25672 + emote -1509001 | bm:170-174 | 100/99 | emote + log | M | = | aq20-moam |
| M6 | Every 90 s: Energize 25685, three Mana Fiends at x+2 (out-of-combat despawn 10 s), victim kept, AttackStop, emote -1509028 | bm:177-201 | yes (stone as a phase) | emote, 3 x 15527 near | M | D5 | aq20-moam |
| M7 | A fiend attacks the top-aggro target, visual 25681 | bm:116-138 | yes | fiend's target | M | = | aq20-moam |
| M8 | Stone ends at full mana (or the 90 s timer): attacks the kept victim, Arcane Eruption + emote | bm:146-167 | yes | emote, Moam back on One | M | D5 | aq20-moam |
| M9 | No Trample / Drain Mana in the stone | bm:146-167 | phase mask | forbid window in the stone | M | = | aq20-moam |
| M10 | Death: GO 181069 (respawn 4 days), slot done | bm:107-114 | 1534003 | `.gobject near` 181069 | M | = | aq20-moam |
| M11 | Reset: timers, not started | bm:64-77 | - | - | E | = | - |
| M12 | Mana Fiend's spell list 155270 | base | same | - | E | = | - |

## Trash (T) - parts 1 and 2

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| T1 | Obsidian Destroyer: mana 0 at reset and aggro | tr:37-90 | 1533801 | UnitMana 0 | M | = | aq20-obsidian |
| T2 | Obsidian Destroyer: Drain Mana 25754 every 7 s (6 targets, mana users) | tr:37-90 | 1533813 + spell_mod | Pali drained | M | = | aq20-obsidian |
| T3 | Obsidian Destroyer: Purge 25756 at full mana | tr:37-90 | 1533802 | needs its mana full from drains | U | = | - |
| T4 | Obsidian Destroyer: GO 181068 at death (4 days) | tr:37-90 | yes | `.gobject near` | M | = | aq20-obsidian |
| T5 | Hive'Zara Soldier: Venom Spit 25497 at random, 5 s then 5-10 s | tr:99-148 | 15320xx | combat log | M | = | aq20-hive |
| T6 | Hive'Zara Soldier: Retaliation 22857 under 20 % | tr:99-148 | HP 19 | aura | M | = | aq20-hive |
| T7 | Silicate Feeder: faction 7 at reset, 14 + zone when fighting | tr:156-191 | 15333xx | `.npc info` faction | M | = | aq20-silicate |
| T8 | Silicate Feeder: Cloud of Disease 17742 on death | tr:156-191 | 1533311-13 | combat log | M | = | aq20-silicate |
| T9 | Qiraji Swarmguard: runs; Sundering Cleave 25174, 2 s then 8-12 s | tr:199-236 | yes | combat log | M | = | aq20-gladiators |
| T10 | Qiraji Gladiator: Trample 5568 4 s then 4-6 s; Uppercut 10966 9 s then 10-15 s | tr:247-311 | 15324xx | combat log | M | = | aq20-gladiators |
| T11 | Qiraji Gladiator: Vengeance 25164 once another gladiator died (counter 8) | tr:247-311, in counter | 1532411-17 | aura on the second | M | = | aq20-gladiators |
| T12 | Hive'Zara Stinger: Charge 25190 at random, 3 s then 5 s, chase after 0.5 s | tr:319-370 | 1532711 | combat log | M | = | aq20-hive |
| T13 | Flesh Hunter: Poison Bolt 25424 at random every 3 s | ra:69-205 | 15335xx (1533501-09 removed) | combat log | M | = | aq20-flesh-hunter |
| T14 | Flesh Hunter: Consume 25371 at top aggro (3 s, then 30 s); 25373 each 1 s, threat -100 %, stops, loses 10 % max HP a tick | ra:156-181 | yes | aura + damage + its HP | M | = | aq20-flesh-hunter |
| T15 | Flesh Hunter: Consume ends, victim alive: Split 25383 | ra:184-191 | yes | combat log | M | = | aq20-flesh-hunter |
| T16 | Flesh Hunter: the victim dies: Consume Heal 25378, back to full | ra:119-123, 156-181 | yes | needs a dying victim (god on) | U | = | - |
| T17 | Flesh Hunter: Thrash 3391, 5-7 s | ra:69-205 | yes | as K6 | U | = | - |
| T18 | Drones, Collectors, Wasps, Tail Lashers, Hornets, Hatchlings, Swarmers: base data | base | same | - | E | = | - |
| T19 | Anubisath Guardian: Meteor 24340 or Plague 22997 (drawn at reset) at random, 10 s then 15 s, visual | gt:126-139 | 15355xx | combat log | M | = | aq20-anubisath |
| T20 | Anubisath Guardian: Shadow Storm 26546 or Thunder Clap 26554 on the victim, 20 s then 15 s | gt:141-147 | yes | combat log | M | = | aq20-anubisath |
| T21 | Anubisath Guardian: Reflect 13022 or 19595 at aggro | gt:78-81 | yes | aura, held to the push under 10 % | M | = | aq20-anubisath |
| T22 | Anubisath Guardian: under 10 % Enrage 8269 + emote 10677, or Init Explode 25698 then Explode 25699 at 6 s and every 15 s; the Init Explode branch's Explode 25699 kills the Guardian itself, so "every 15 s" cannot happen on that draw | gt:94-124 | 1535504, 5090009-10 | aura / emote / log | M | = | aq20-anubisath |
| T23 | Anubisath Guardian: a Warrior 15537 or Swarmguard 15538 every 15 s from 10 s, at most 4, 60 s life | gt:149-167 | yes | `.npc near` count | M | = | aq20-anubisath |
| T24 | Anubisath Guardian: death GO 181068, despawn 8 s | gt:72-76 | yes | `.gobject near`, gone at 9 s | M | = | aq20-anubisath |
| T25 | Sandstalker: never registered | ss, rd:21-22 | - | dead code | E | = | - |

## Buru (B) - part 2

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| B1 | Reset: display 15654, run speed 0.5, six eggs re-summoned, not started | bb:62-93 | 1537032 | 6 x 15514 near after a wipe | M | = | aq20-buru-eggs |
| B2 | Aggro: zone, Thorns 25640, target locked on the puller (emote 11074 with the name, threat +1e6), in progress | bb:95-104, 155-168 | 1537033 | emote, aura | M | = | aq20-buru |
| B3 | Damage to an egg pulls Buru into combat | bb:307-368 | 15514xx | Buru in combat | M | = | aq20-buru-eggs |
| B4 | An egg's death: Explode 19593, Hatchling 15521 into the zone | bb:307-368 | yes | log, `.npc near` 15521 | M | = | aq20-buru-eggs |
| B5 | An egg dies within 5 yd (2D) of Buru above 20 %: speed auras off, speed 0.5, rooted, 7155, new random target after 6 s | bb:117-134, 240-255 | yes | Gain Speed gone, his target after 6 s | M | = | aq20-buru-eggs |
| B6 | The egg does no damage to Buru (the SetHealthPercent line is commented out) | bb:307-368 | (check) | his HP unchanged | M | = (check) | aq20-buru-eggs |
| B7 | Dismember 96 every 6 s (first 1 s) | bb:178-304 | yes | combat log | M | = | aq20-buru |
| B8 | Gain Speed 1834 every 9 s | bb:178-304 | yes | aura | M | = | aq20-buru |
| B9 | Eggs back 120 s after death, or re-summoned if missing | bb:178-304 | yes | 6 x 15514 at 125 s | M | = | aq20-buru-eggs |
| B10 | Under 20 %: Thorns off, rooted, Transform 24721; 6 s later free, threat wiped, zone, speed 1.0, eggs killed | bb:178-304 | HP 19 | aura, eggs gone | M | = | aq20-buru |
| B11 | Phase 2: Creeping Plague 20512 every 6 s | bb:178-304 | yes | combat log | M | = | aq20-buru |
| B12 | Death: Creeping Plague off every player, done | bb:106-115 | 1537034 | no aura on One | M | = | aq20-buru |
| B13 | Hatchling (no AI), Egg Trigger 15964 base | base | same | - | E | = | - |

## Ayamiss (A) - part 2

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| A1 | Reset: flying, no combat movement, hornets/swarmers in 300 yd removed, not started | ba:102-145 | 1536932 | - | E | = | - |
| A2 | Aggro on a player in 40 yd, in progress | ba:178-190 | 1536933 | in combat | M | D7 | aq20-ayamiss-air |
| A3 | 5 s after the pull she rises 20 yd | ba:192-344 | yes | `.gps` on her, z +20 | M | = | aq20-ayamiss-air |
| A4 | Phase 1: Poison Stinger 25748 every 2-3 s (first 5 s), Stinger Spray 25749 15-20 s (first 10 s), no melee | ba:192-344 | yes | combat log | M | = | aq20-ayamiss-air |
| A5 | Paralyze 25725 at random every 15 s (first 10 s) + a Larva at one of 2 points | ba:192-344 | yes | aura, 15555 near, its first look at one of the two points | M | = | aq20-ayamiss-air |
| A6 | Paralyzed player's threat saved, set -100 %, restored 10 s later in phase 1 | ba:159-171, 192-344 | yes | `.list threat` (One + Pali) | M | = | aq20-ayamiss-air |
| A7 | The Larva walks to the paralyzed player and casts Feed 25721 | ba:347-427 | 1555531 | Feed in the log | M | = (MD7) | aq20-ayamiss-air |
| A8 | 20 Swarmers every 60 s, out-of-combat despawn 15 s | ba:192-344 | yes | 15546 count, one attacks the player | M | = | aq20-ayamiss-air |
| A9 | <= 70 %: lands, combat movement, chases, all players' threat wiped | ba:192-344 | HP 69 | she melees One | M | D1 | aq20-ayamiss-ground |
| A10 | Phase 2: Spray 6-12 s, Lash 25852 8-15 s, Thrash 5-7 s, melee | ba:192-344 | yes | combat log (Lash, Spray) | M | = | aq20-ayamiss-ground |
| A11 | <= 20 %: Frenzy 8269 once + emote 10645 | ba:192-344 | HP 19 | aura + emote | M | D1 | aq20-ayamiss-ground |
| A12 | Death: done | ba:153-157 | 1536934 | slot | M | = | aq20-ayamiss-ground |
| A13 | Hornets 15934: not summoned by this C++ | - | - | - | E | = | - |

## Ossirian (O) - part 2

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| O1 | Removed when there is no instance | bo:70-75 | - | - | E | = | - |
| O2 | Reset: Strength 25176, speed 1.0, vortices gone, weather fine, slot fail (crystals removed) | bo:95-133, in:341-433 | 1533903-04 | after a wipe: no 15428, no 180619 | M | = | aq20-ossirian |
| O3 | Aggro on a player in 45 yd | bo:164-176 | 509072 | in combat, his attack on One | M | D7 | aq20-ossirian |
| O4 | Aggro: yell -1509025, zone, Strength, two Sand Vortices at fixed points (Sand Storm, not selectable, attack), the first crystals, storm, in progress | bo:178-212 | 1533902, 5090011 | yell, 2 x 15428, crystals | M | = | aq20-ossirian |
| O5 | Curse of Tongues 25195, 30 s then 20-30 s | bo:237-302 | yes | combat log | M | = | aq20-ossirian |
| O6 | Speed ramps to 2.0 over 10 s | bo:237-302 | yes | `.npc info` speed | M | = | aq20-ossirian |
| O7 | War Stomp 25188, 25 s then 30 s | bo:237-302 | yes | combat log | M | = | aq20-ossirian |
| O8 | Enveloping Winds 25189, 20 s then 20 s; threat snapshot then -100 % | bo:135-143, 237-302 | yes | aura on One | M | = | aq20-ossirian |
| O9 | A crystal used (Ossirian within 300 yd and fighting, no trigger within 5 yd): trigger 15590 (8 s) casts one of five weaknesses | bo:310-357 | event script 509001 | aura on Ossirian | M | = | aq20-ossirian-crystals |
| O10 | A weakness on him: Strength off, back 45 s later | bo:145-162, 237-302 | yes | Strength gone, back at 46 s | M | = | aq20-ossirian-crystals |
| O11 | Two new crystals within 80 yd of the used one, history of 3, wider after 5 tries | in:676-766 | 5090014-24 | 180619 count and spots, five uses with the previous use's spots | M | = | aq20-ossirian-crystals |
| O12 | Crystal life: never (C++) vs 86400 s; used crystal | in:676-766 | 86400 / 6 s | - | E | D6 | - |
| O13 | Strength back after 45 s with no weakness | bo:237-302 | yes | aura | M | = | aq20-ossirian |
| O14 | Slay yell -1509026 | bo:231-235 | yes | needs a player death | U | = | - |
| O15 | Death: yell -1509027, vortices despawned, done, crystals removed | bo:214-229, in:341-433 | 1533904 | yell, none near | M | = | aq20-ossirian |
| O16 | Sand Vortex: Sand Storm 25160 at spawn, 10092 one second later, wanders 55 yd, zone, melee | gt:173-216 | 5090011 | aura on the vortex | M | = | aq20-ossirian |
| O17 | Weather storm / fine | bo:95-133, 178-212 | yes | no client read | E | = | - |
| O18 | Threat restored once Winds dropped (the loop skips entries) | bo:237-302 | yes | needs two players' threat | U | = | - |

## Instance (I)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| I1 | Door GO 176149 at -8526 1507.4 49 while any boss (incl. Andorov in progress and the lieutenants) fights, deleted after | in:476-496, 533-548 | per boss aggro/evade/death, guid 5090001 | `.gobject near` during K1, gone after K8 | M | D9 | aq20-kurinnaxx |
| I2 | Initialize never zeroes the encounter array | in:39-65 | - | defect MD1 (patch H4 in docs/patches/audit-20e) | E | = | - |
| I3 | Crystals 180619 hidden at create, except guid 399461 | in:261-282 | (check) | one crystal before the pull | M | = (check) | aq20-ossirian-crystals |
| I4 | IsEncounterInProgress | in:67-73 | - | - | E | = | - |
| I5 | The Enable switch and the module-off path | ld:23-36, rd:30-38 | - | the mode itself | E | = | - |
| I6 | Crystal index cleanup on Update | in:465-529 | - | - | E | = | - |

## Parity D

| D | Rows | Kind | What | Fix |
|---|---|---|---|---|
| D1 | K7, A9, A11 | rows wrong | HP events 29 / 69 / 19 vs C++ <= 30 / <= 70 / <= 20 (an off-by-one at the exact percent) | R1 in the part's rows wip |
| D2 | R22 | module wrong | Tuubid's Sunder goes on himself in the C++; the rows aim it at his victim | MF1 in the module (rows stay) |
| D3 | R23 | rows wrong | the rows' soldiers follow the mark whoever leads them; the C++ only in Tuubid's group | R2: accepted by the owner 2026-11-30 as a known difference until one core round after AQ20 (generic fixate hold mode; then rows: group gate, 1.4 s timers, release on Tuubid's death); the waves card marks its Tuubid step expect_fail on w1; CLOSED by the core round: the hold command gets a fixate bit (0x40), the rows fix the in-group soldier at its aggro and re-aim it every 1.4 s at the remembered mark, released at Tuubid's death; expect_fail removed |
| D4 | M2 | WITHDRAWN | the C++ also empties his mana at every aggro (`m_bIsInCombat` is reset by Reset(), bm:71, on every evade; Aggro runs once per combat): no difference, R3 is not needed | none (Opus review of aq20-moam, 2026-11-30) |
| D10 | M6, M8 | rows parity | both stop at the stone; C++ re-takes the top-aggro target one tick later (SelectHostileTarget, `bm:131`), the rows hold no target until the release; neither swings in the stone; both end on the same victim | low priority, rows wip (the target field during the stone only: C++ Two, rows none; no clause reads it) |
| D5 | M6, M8 | rows cannot / equal on both | the stone is a phase in the rows; the C++ timer underflowed so "90 s" never ended it (MF2) - CLOSED by the core round: the timer is clamped and the rows get a 90 s timeout | the card measures the full-mana end (Fight) and the 90 s end (Stone timeout) |
| D6 | O12 | decided | crystals live 86400 s in the rows (never in the C++); a used one gone after 6 s | none; no card waits a day |
| D7 | M1, A2, O3 | rows cannot | the rows' pull (509072) cannot leave out a player feigning death | ACCEPTED by the owner 2026-11-30: known rows/C++ difference, no core change now; later: a target condition 'not feigning death' in the core; cards do not claim the C++ behaviour |
| D8 | R19 | rows cannot | Andorov's slot is not set back at load | ACCEPTED by the owner 2026-11-30: known rows/C++ difference, no core change now; later: an instance-load script command; cards do not claim the C++ behaviour |
| D9 | I1, R29 | rows wrong | the rows raise/drop the door per boss; the C++ keeps it while any boss fights - two fights at once drop it early | R4 |
| D11 | B11 | rows wrong | Buru's first Creeping Plague: the C++ counts the plague timer only after the 6 s transform (first plague at completion + 6 s); the rows' timer counts in its phase from the 20 % crossing, so it fires 6 s earlier, at the completion (EventAI timers do not run outside their phase, `CreatureEventAI.cpp:2096-2098`) | rows delta: the event's first timer 12 s (rows wip; the card claims the C++) |
| D12 | A4, A10 | rows wrong or cannot | Ayamiss's Stinger Spray: one timer in the C++, the landing does not restart it (the first ground Spray is the carried-over air timer); the rows' ground event starts fresh at 6-12 s | rows wip (expressible with phases, else documented as not expressible; the card claims the C++ and the window holds both) |
| D13 | T8 | module wrong | Silicate Feeder's JustDied casts Cloud of Disease 17742 untriggered on a dead caster (ruins_of_ahnqiraj_trash.cpp:172-175; Spell.cpp:5632-5637 CASTER_DEAD), so no Cloud on the C++; the rows cast it triggered | module fix `DoCastSpellIfCan(m_creature, SPELL_CLOUD_OF_DISEASE, CF_TRIGGERED)` after AQ20 (core request); the card claims the Cloud, red on w2 is the finding; CLOSED by the core round: the module casts it CF_TRIGGERED |
| D14 | T14, T15 | rows wrong | Flesh Hunter's Consume tick: the C++ gates each 25373 tick on its cast result (Poison Bolt casting blocks it: about one tick per 3 s); the rows tick every 1 s, so the victim can die (no Split) | rows: gate or slow the tick like the C++ (rows round after the cards; the card stays on the C++) |

## Objects

| GO | What | Rows | Card |
|---|---|---|---|
| 176149 | the door | I1 | aq20-kurinnaxx |
| 180647 | Sand Trap | K3, K4 | aq20-kurinnaxx |
| 181069 | Moam's spoils | M10 | aq20-moam |
| 181068 | Small Obsidian Chunk | T4, T24 | aq20-obsidian, aq20-anubisath |
| 180619 | Ossirian Crystal | I3, O9-O12 | aq20-ossirian-crystals |

## 2. Existing cards

All 16 mechanic cards are the old way (C++ / rows twins, `eyes` clauses 1-6 each, `.aoedamage` setups, module-toggle
steps); none is converted (cards single, mode-agnostic). The old b72 arrival probe is covered by aq20-moam and removed.

| Old card | Covers | Measures? | Fate |
|---|---|---|---|
| a24e1 / a24ed1 | K1-K8, I1, R1 | partly (2 eyes) | removed -> aq20-kurinnaxx, aq20-andorov |
| a24e2 / a24ed2 | R4, I1, R12 | partly (1 eye) | removed -> aq20-waves, aq20-rajaxx |
| a24e3 / a24ed3 | A2-A8 | partly (3 eyes) | removed -> aq20-ayamiss-air, aq20-ayamiss-ground |
| a24e4 / a24ed4 | B1-B10 | partly (5 eyes) | removed -> aq20-buru-eggs, aq20-buru |
| a24e5 / a24ed5 | O4-O11 | partly (4 eyes) | removed -> aq20-ossirian, aq20-ossirian-crystals |
| a24e6 / a24ed6 | T13-T15, R11, M4/T2 | partly (2 eyes) | removed -> aq20-flesh-hunter, aq20-rajaxx, aq20-moam, aq20-obsidian |
| a24, a24p | K, M (reduced), R20, T19-T23 | partly (5-6 eyes) | removed (whole-raid cards) |
| a24b, a24bp | T10-T12, O16 | partly (4 eyes) | removed -> aq20-gladiators, aq20-hive, aq20-ossirian |
| b72 | arrival at Moam's spot (engine) | yes | covered by aq20-moam (both arrival forms), removed |

Removed 16, rewritten 0, kept 1, new 17.

## 3. Gap classes

E (24): K9, K10, R6, R7, R15, R16, R18, R19, R28, R29, M11, M12, T18, T25, B13, A1, A13, O1, O12, O17, I2, I4, I5, I6.
U (8): K6, R9, R13, T3, T16, T17, O14, O18.

## 4. Party

Alliance content (lead One). One alone for most cards; One + Pali grouped (grouped-login rows) where a mana user or a
second threat holder is needed: aq20-moam (M4), aq20-obsidian (T2), aq20-waves (R23), aq20-ayamiss-air (A6). GM + god
for the setup only; `.damage` on the boss stands in for the raid; no `.aoedamage` (kill one by one).

## 5. Card plan

### Part 1 - Kurinnaxx, Rajaxx, Moam (+ their trash)

| Card | Folder | Lead | Rows covered | Setup | Lab need | Est |
|---|---|---|---|---|---|---|
| aq20-kurinnaxx | Kurinnaxx | One | K1-K3, K5, K7, K8, I1 | unbind, entrance, `.go creature` Kurinnaxx | any world | m |
| aq20-andorov | Rajaxx | One | R1, R2, R3, R5 | Kurinnaxx dead by `.damage` (prerequisite) | any world | m |
| aq20-waves | Rajaxx | One | R4, R17, R20-R27 | Kurinnaxx dead; Tuubid's own pull starts Andorov (R4) | One + the bot Two (tank), never Pali (a lead base) | l; R22 red on both worlds by design (D2; the rows' first Sunder at 15 s), R21 red on rows (first Cleave 10 s vs 8 s), D3 read as in-group stickiness |
| aq20-rajaxx | Rajaxx | One | R8, R10, R11, R12, R14 | Kurinnaxx dead, no pick (Andorov's chain starts a wave that a GM at Rajaxx would leave out of combat: the event would fail), pull from 4 yd south of his spot (Thundercrash knocks back about 26 yd) | any world | l; R10 and R14 partly measured (immunity and despawn timers need the pick) |
| aq20-moam | Moam | One | M1-M10 | `.go` near Moam (b72 seat) | One + Pali | l (90 s stone) |
| aq20-gladiators | _trash | One | T9, T10, T11 | `.go` to a gladiator pair | any world | m |
| aq20-hive | _trash | One | T5, T6, T12 | `.go` to a Soldier / Stinger | any world | m; T12's chase after 0.5 s not measured; the Soldier's Retaliation is < 20.0 % after the hit (rows <= 19: same) |
| aq20-obsidian | _trash | One | T1, T2, T4 | `.go` to a Destroyer pair, Mago (a mana user) joins | One + the bot Mago (ranged), never Pali | m; T2's 6-target cap not read |

### Part 2 - Buru, Ayamiss, Ossirian (+ their trash)

| Card | Folder | Lead | Rows covered | Setup | Lab need | Est |
|---|---|---|---|---|---|---|
| aq20-buru-eggs | Buru | One | B1, B3, B4, B5, B6, B9 | `.go` Buru's room | any world | l (120 s) |
| aq20-buru | Buru | One | B2, B7, B8, B10, B11, B12 | as above | any world | m |
| aq20-ayamiss-air | Ayamiss | One | A2-A8 | `.go` Ayamiss | One + Pali | l |
| aq20-ayamiss-ground | Ayamiss | One | A9-A12 | `.damage` to 69 / 19 % | any world | m |
| aq20-ossirian | Ossirian | One | O2-O8, O13, O15, O16 | `.go` Ossirian | any world | l |
| aq20-ossirian-crystals | Ossirian | One | O9, O10, O11, I3 | as above, crystal used by a GO click | any world | l |
| aq20-flesh-hunter | _trash | One | T13, T14, T15 | `.go` a Flesh Hunter | any world | m |
| aq20-silicate | _trash | One | T7, T8 | `.go` a Feeder | any world | s |
| aq20-anubisath | _trash | One | T19-T24 | `.go` a Guardian | any world | l |

The backlog split stands: the C++ ties no part-2 boss to a part-1 boss (Kurinnaxx's death only feeds Andorov, R1;
Ossirian's crystals and the door are per boss). Trash goes with the part whose area it stands in.

### 5.1 Card spec (every card)

Single card for both modes (w2 = C++, w1 = rows); `.npc aiinfo` class names the mode; no `eyes` clauses (chat, combat
log, `.npc near` / `.gobject near`, `.list threat`, UnitMana / UnitBuff reads only); a forbid has its chat line and a
window inside its step; a "lead faction" line; card-stages "reviewed" by the Opus review.

- Rows defect found by the aq20-rajaxx review: rows 5090043 and 5090035 set npc flag 128 (innkeeper) instead of the vendor bit 4; the 7047 vendor option is missing on w1 (fix in the rows wip, no expect_fail).

## 6. Open checks (read-only SELECTs for the lab, w1 and w2)

1. `SELECT guid,id,position_x,position_y,position_z FROM creature WHERE map=509 AND id IN (15348,15341,15340,15370,15369,15339,15392,15391,15471,15355,15338,15335,15324);` - the `.go creature` guids (old cards used 90805, 90871, 1178461, 1242569).
2. `SELECT guid,id FROM gameobject WHERE map=509 AND id IN (180619,176149);` - is guid 399461 the only standing crystal (I3)?
3. `SELECT * FROM gossip_menu_option WHERE menu_id IN (6629,7048,7047);` - the option a card clicks (R3) and the vendor (R14).
4. `SELECT id,event_type,event_param1 FROM creature_ai_events WHERE creature_id IN (15341,15348,15340,15369,15370,15320,15387);` on w1 - the rows' HP thresholds as applied (D1).
5. `SELECT * FROM spell_effect_health_damage WHERE spell_id=25599; SELECT * FROM spell_mod WHERE id IN (25676,25754);` on w1 - the spell-script rows exist (R11, M4).
6. `SELECT mana FROM creature_template WHERE entry IN (15340,15338);` - Moam / Destroyer mana pools (M5, T3 timing).

## 7. Notes for the lab

- Kill one by one with `.damage`; the old cards' `.aoedamage` sweeps on Andorov's path are gone.
- Moam's spot needs a release with the arrival seat (b72); without it One may fall on arrival.
- aq20-waves and aq20-rajaxx need Kurinnaxx dead in the same instance: run them after aq20-andorov or kill him in Setup.
- The door (I1) spans fights: do not run two boss cards of one instance at once.

## 8. Coverage check

### 8.1 Row -> card

Every M row names one card in its table; every card covers at least two M rows. 93 M rows, 17 cards.

### 8.2 Defects

Module defects (fork C++, no task tokens in the fix):
- MD1 `in:39-65` the encounter array is never zeroed (patch H4 exists).
- MD2 `in:113-125` GetData64(16): `urand(0,size)` inclusive and `||` in the loop - past the end; no caller.
- MD3 `bm:146-167` the stone timer underflows (`==0` almost never), `SelectAttackingTarget` result unused (MF2). The timer underflow is CLOSED by the core round (clamped; the rows get a 90 s timeout event; aq20-moam's Stone timeout step); MF2 stays open.
- MD4 `tr:442` Tuubid's Sunder on himself (MF1).
- MD5 `tr:545` Warrior Thunderclap range check is distance to itself (always 0).
- MD6 `tr:134-144` Soldier Retaliation block duplicated (harmless).
- MD7 `ba:347-427` Larva compares float positions exactly; may never pass waypoint 0 (A7 may be red on C++) (MF3).
- MD8 `bo:237-302` threat restore erases while `++i` - skips entries.
- MD9 `bb:62-93` Reset uses m_pInstance before its null check.
- MD10 `ss` Sandstalker never registered; `rd:3,14` and the as_rows header carry task tokens.
- MD11 `ra:36-55` a dead Anubisath enum.

Rows package R-items: R1 HP thresholds (D1); R2 the mark-follow group check (D3); R3 withdrawn (D4); R4 the door while any boss fights (D9); R5 check R1/R8/R17/R25/B6/I3 in the rows (marked "check").

Core / module fixes needed before a red is a rows defect: MF1 (Tuubid Sunder), MF2 (Moam stone), MF3 (Larva). Part 1
waits on MF1 and MF2 only if aq20-waves / aq20-moam go red on C++; part 2 on MF3 for A7.

### 8.3 Gaps checklist

1. Every boss has a row per C++ timer: yes. 2. Every summon counted: yes (fiends, eggs, larva, swarmers, vortices,
Anubisath adds). 3. Every GO: yes (Objects). 4. Every text: aggro/death/slay/emotes, slay U. 5. Every HP threshold:
yes (D1). 6. Every phase change: Moam stone, Buru 20 %, Ayamiss 70 %. 7. Reset/evade state: B1, O2, R8. 8. Instance
slots: K1, K8, R2-R14. 9. Door: I1. 10. Reputation: R12. 11. Spell scripts: R11, M4, T2. 12. Module-off path: rows
cited per row; D lists the divergences.

The row-by-row matrix (every SHEET row against the card steps and clauses that cite it, with the latest run per world) is `COVERAGE.md`, written by `coverage_matrix.py`.

## DECISIONS

- Card prefix `aq20-` (free on 1181dev).
- Part split as the backlog: part 1 Kurinnaxx, Rajaxx, Moam; part 2 Buru, Ayamiss, Ossirian. No change.
- Rajaxx and his lieutenants have no module C++; their base EventAI is E, only the instance hooks and rows 1534131-33 are carded.
- b72's clauses live in aq20-moam; the probe is removed.

## Counts

126 mechanic rows: M 93, E 24, U 9. Part 1: 51 rows (K 10, R 29, M 12) + trash T1-T12 (12). Part 2: 44 rows (B 13, A
13, O 18) + trash T13-T25 (13). Instance 6. Cards: 17 new (part 1: 8, part 2: 9), 16 removed, 0 rewritten, 1 kept.

## Review

Opus, 2026-11-30: **GO with changes** - the cards may be built from this SHEET; before the part's rows wip gets its GO,
R1-R4 fixed and the "check" rows read in the rows; MF1-MF3 to the reviewer/the owner as module fixes (the C++ is
the truth unless proven wrong - MD4 and MD7 are proven wrong); section 6 answered by the lab before the builder sets guids.
