# Lower Karazhan Halls (map 532): the audit sheet

Opus 5.5, 2026-11-28 (board LK1, EPIC15.4). Same structure as `test-cases/Upper-Karazhan-Halls/SHEET.md` (786e2db37) and
`test-cases/Emerald-Sanctum/SHEET.md`. The rule: a raid is covered by its module, every boss, scripted NPC and object; measure the
C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong). Row ids
(Q4, M8, T19 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of 1.15.

It covers the whole module `modules/mod-lower-karazhan-halls`: **Brood Queen Araxxna 61221** (her volley, bite and the Skitterweb
Eggs 30008 that hatch into spiders), **Lord Blackwald II 61222** (summoned only, when the Dark Rider Champion dies; his boon pair and
call for help), **Clawlord Howlfang 61223** (Terrifying Presence each second, the 50 % line, Bloodfrenzy at 30 %), **Grizikil 61224**
(he pulls every Grellkin within 190 yd), **Moroes 61225** (friendly until the gossip challenge, which needs the four other bosses dead;
two phases split at 50 %), **the Dark Rider Champion 61204** and his two Apprentices 61203, **the instance script** (six slots,
Blackwald's return on an instance load) and **nineteen trash AIs** (Shadowbane, Grellkin, Shattercage, Phantom, Skitterweb). The rest of
the raid is data: the templates, the loot, the friendly gossip NPCs of the ballroom, doors, chests and two objects whose scripts live in
mod-miscellaneous.

The rows today (`ra`, A14's migration, `tasks/trt.md:10939`) copy every unit: nothing stays C++. They differ from
the C++ in the leaper's pick, Moroes's Agonizing Concussion and his kick timer across half, the summons left standing after an evade
(the queen's hatched spiders, Blackwald's helpers), the egg's whole-second delay, the Apprentices that are never re-followed,
and two trivial Moroes edges (1.16). No timer of the module calls `LabScaled` (grep of the module: no hit) and the EventAI never calls
it, so every card here runs on the real clock: **lab = false**.

The PC MariaDB was not read (no credentials on this side, `reference_pc_db_password_closed`): the facts are from the files at the
line sha (the base dumps and `u0510` for the templates and spawns). The live state of both lab worlds (w2, w1; Windows lab only)
is section 6's, open for the lab.

## Sources

All C++ and SQL at **fork/1181dev cf588ef5a** (worktree `<wow>\scratch\wt-lkh-sheet`, branch `cards/lkh-sheet`). Abbreviations:

| Tag | File | Lines |
|---|---|---|
| `bq` | `modules/mod-lower-karazhan-halls/src/boss_brood_queen_araxxna.cpp` (the queen 8-124, the egg 127-171) | 192 |
| `bb` | `modules/mod-lower-karazhan-halls/src/boss_blackwald_ii.cpp` | 155 |
| `bh` | `modules/mod-lower-karazhan-halls/src/boss_clawlord_howlfang.cpp` | 118 |
| `bz` | `modules/mod-lower-karazhan-halls/src/boss_grizikil.cpp` | 120 |
| `bm` | `modules/mod-lower-karazhan-halls/src/boss_moroes.cpp` (`MOROES_DIRECTORCUT` undefined at `bm:20`: only the `#else` paths are built) | 581 |
| `in` | `modules/mod-lower-karazhan-halls/src/instance_lower_karazhan_halls.cpp` (the instance 1-138, the trash 140-1185, registration 1192-1305) | 1306 |
| `h` | `modules/mod-lower-karazhan-halls/src/lower_karazhan_halls.h` (slots 0-5, stage 7, apprentice guids 8-9) | 61 |
| `ld` | `modules/mod-lower-karazhan-halls/src/mod_lower_karazhan_halls_loader.cpp` | 32 |
| `rd` | `modules/mod-lower-karazhan-halls/README.md` | 23 |
| `cf` | `modules/mod-lower-karazhan-halls/conf/mod-lower-karazhan-halls.conf.dist` | 12 |
| `ra` | `sql/d6/lower_karazhan_halls_as_rows.sql` (every scripted unit) | 372 |
| `rr` | `sql/d6/lower_karazhan_halls_restore.sql` | 48 |
| `u0510` | `sql/database_updates/world/20260510092659_world.sql` (creature_template, the last update of every unit here) | |
| `b:` | the base dumps `sql/base/tw_world_*.sql` (map_template, areatrigger_teleport, creature, gameobject, spell_template, conditions, creature_loot_template) | |
| `ceai` | `src/game/AI/CreatureEventAI.cpp` / `.h` (timers frozen outside their phase `ceai:2092`, flags `.h:123-141`) | |
| `smgr` | `src/game/ScriptMgr.h` (data flags 1520-1536, cast flags 2595-2612, target types 2619-2753) | |
| `sai` | `src/game/AI/ScriptedAI.cpp` (`EnterEvadeIfOutOfCombatArea` 294-342, the map-532 branch 311-319) | |
| `gid` | `src/game/Maps/InstanceData.cpp` (the generic store: Load 66-95, IsEncounterInProgress 97-105), slot flags `ObjectMgr.h:677-686` | |

No file under `sql/database_updates` after `u0510` touches a unit, a script or a condition of this raid (grep of the entries,
the event ids 3000801-6122514 and map 532).

## 1. Inventory

### 1.1 Units, objects, texts (map 532)

Templates from `u0510`; spawns from `b:creature` (Moroes, guid 2574705, respawns in 86400 s; the other 23 guids in 604800 s, seven days; leash 50 on 61221, 61223, 61224 and 61225, 0 on 61222: the lab’s answers).

| Entry | Name | Spawns | AI on C++ | AI on rows |
|---|---|---|---|---|
| 61221 | Brood Queen Araxxna (63, 240012 hp, faction 16, leash 50, loot 61221) | 1, guid 2574504 (-10899.4 -2081.48 49.47) | `boss_brood_queen_araxxna` | EventAI 6122101-06 |
| 30008 | Skitterweb Egg (8604 hp, faction 7) | summoned only (2 per lay) | `skitterweb_egg` (`bq:127-171`) | EventAI 3000801 |
| 61222 | Lord Blackwald II (282970 hp, leash 0, loot 61222) | none: summoned at -11088.2 -1995.74 76.18 (`in:8`) | `boss_blackwald_ii` | EventAI 6122201-07 |
| 61223 | Clawlord Howlfang (250981 hp, leash 50, loot 61223) | 1, guid 2574535 (-11021.7 -1970.93 93.83) | `boss_clawlord_howlfang` | EventAI 6122301-08 |
| 61224 | Grizikil (248901 hp, leash 50, loot 61224) | 1, guid 2574509 (-10946.2 -2104 92.71) | `boss_grizikil` | EventAI 6122401-07 |
| 61225 | Moroes, Castellan of Karazhan (301803 hp, faction 35, npc_flags 1, leash 50, aura 9617, loot 61226) | 1, guid 2574705 (-10897.8 -1805.8 91.56) | `boss_moroes` + its gossip | EventAI 6122501-14, gossip menu 6122500 |
| 61204 | Dark Rider Champion (85305 hp, patrols, movement_type 2) | 1, guid 2574092 (-11148.9 -1903.24 74.40) | `dark_rider_champion` | EventAI 6120401-11 |
| 61203 | Dark Rider Apprentice (24302 hp) | summoned only, 2 at the champion's creation (`in:33-41`) | `dark_rider_apprentice` | EventAI 6120301 |
| 61191-61211 | the nineteen trash entries (61191-61211 without 61203 / 61204; table in 1.11) | 3 to 43 each, 290 in all | the `in` AIs, one per entry | EventAI 6119101-6121102 |
| 61220 | Spectral Steed (summoned by 57070) | none | EventAI, no rows (base) | the same |
| 61319 | Master Blacksmith Rolfen (elite, faction 16, loot 61319) | 1, guid 2576995 | EventAI, no rows | the same |
| 61254-61256, 61320-61324, 61328, 61571 | Legalbrow, Lord Ebonlocke, Magistrate Burton, Duke Rothlen, Judge Carlisle, Councilman Kyleson, Countess Earlwake, 30 Spectral Nobles, The Cook, Doorman Montigue (faction 35, gossip) | 1 each (61324: 30) | EventAI, no module script (61255 / 61322 in mod-miscellaneous `random_scripts_3.cpp`) | the same |
| 4075, 14881, 14261, 40026 | Rat x38, Spider x61, Blue Drakonid x1, Arcane Elemental x1 | critters and decor | base | the same |

Texts: the C++ yells by `MonsterYell` + `PlayDirectSound`; the rows by broadcast_text 532101-532116 (`ra:77-96`, the same text and
sound ids; 532101, the arrival, has no sound in either).

### 1.2 The way in

`b:areatrigger_teleport` 5018 "Lower Karazhan Halls - Entrance": level 60, to map 532 at -11104.3 -1999.42 49.89. `b:map_template`
532: a raid (map_type 2), 10 players, reset 5 days, script `instance_lower_karazhan_halls`. Every card hops by `.go creature <guid>`
as the old cards did (a14 Krok 1-4); the walk through the trigger is not a card's subject (I3).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader: "registered from the module" or the disabled line | `ld:22-31` | the disabled path | none: a console log at start | E | n/a | none |
| W2 | which AI the creature runs | the script names (1.1) | `ra:27-53` | `.npc aiinfo` on the subject (script name vs EventAI), a premise per world | M | n/a | every card |
| W3 | the switch `mod-lower-karazhan-halls.Enable`, default 1 | `cf` | n/a | none | E | n/a | none |

### 1.4 Brood Queen Araxxna 61221, "Q"

Times from mark `a`, her attack start on One.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | aggro: yell "What goes there, new prey to be entangled?" (60421), slot 0 IN_PROGRESS | `bq:33-40` | 6122101 (`ra:142`, `ra:232-233`) | the yell line at a..a+1; `.debug instancedata 0` = 1 | M | = | lk-araxxna |
| Q2 | Brood Venom Volley 57063 on herself, 9-11 s, then 9-12 s (a cast, cast time index 16) | `bq:89-95` | 6122104 (`ra:145`, `ra:238`) | `start 57063 by 61221` at a+8..a+12.5, the next 8..13.5 s later | M | = | lk-araxxna |
| Q3 | Leeching Bite 57056 at a random player in melee, 11 s, then 12-15 s | `bq:97-106` | 6122105 (`ra:146`, `ra:239`; target 4, 66 = player in melee) | `start 57056 by 61221` at a+10..a+12.5; a hit line on One | M | = | lk-araxxna |
| Q4 | the eggs: yell "My minions shall consume you!" (60420) and two 30008 within 15 yd at a+30, then every 28-34 s | `bq:42-48`, `bq:108-114` | 6122106 (`ra:147`, `ra:240-242`) | the yell at a+29..a+31.5; two 30008 create lines within 1 s of it, each within 15 yd of her | M | = | lk-araxxna |
| Q5 | an egg left alone kills itself at 20 s; one of 61206 / 61207 / 61209 stands at the egg, zone combat, corpse 5 s | `bq:145-150`, `bq:155-169` | 3000801 -> 3000830 (delay 20 s, whole seconds) -> 3000831-33 -> 3000834 (`ra:148`, `ra:243-244`, `ra:310-315`) | the egg's destroy / death at e+19..e+21.5 (mark `e`, its create); one spider create at the egg within 1 s; its swing on One, read as `target <spider> -> player` (the spider's attack start goes out before its create packet, so the client logs no `attack start`) | M | D6 | lk-araxxna-eggs |
| Q6 | an egg killed by a player gives no spider (the spawn only on its own kill) | `bq:157` | condition 116 (the target alive: the egg itself, the START_SCRIPT target) on 3000830 (`ra:310-311`) | One kills the second egg before e+15: no spider create from it to e+25 | M | = | lk-araxxna-eggs |
| Q7 | her evade: the eggs and the hatched spiders despawn (her summon list), slot 0 back to 0 | `bq:50-68` (Reset `bq:22-31` right after the FAIL) | 6122103: slot 0 = 0, a 68 over 30008 within 200 yd -> 6122130 (`ra:144`, `ra:236-237`, `ra:309`): **the eggs only** | after One's wipe: destroy lines of the living egg and of the hatched spider within 2 s of her evade; `.debug instancedata 0` = 0 | M | D4, D19 | lk-araxxna-eggs |
| Q8 | death: yell "My Brood... Destroyed." (60419), slot 0 DONE | `bq:70-77` | 6122102 (`ra:143`, `ra:234-235`) | the yell at her death; `.debug instancedata 0` = 3 | M | = | lk-araxxna-eggs |
| Q9 | the leash: 50 yd from the pull (template), 120 yd from home on map 532 at level 63 | `bq:118`, `sai:311-319` | leash_range 50 (B107) | none: Z7 reads the same field and branch | E | D21 | none |

### 1.5 Lord Blackwald II 61222, "B"

Times from mark `a`, his attack start on One; mark `k`, the champion's death.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| B1 | the arrival: slot 5 DONE and slot 1 not, no Blackwald held: summoned at -11088.2 -1995.74 76.18, yell "I sense a disturbance here, who dares intrude?!" | `in:119-130` (the map's next update after `k`) | 6120411 -> 6120432 (`ra:140`, `ra:229-230`, `ra:307`) | one 61222 create at k..k+2 near the point; the yell at k..k+2 | M | D9 | lk-blackwald |
| B2 | aggro: yell "You dare disturb the Dark Rider Lord?" (60412), slot 1 IN_PROGRESS | `bb:36-43` | 6122201 (`ra:149`, `ra:245-246`) | the yell at a..a+1; `.debug instancedata 1` = 1 | M | = | lk-blackwald |
| B3 | Reaver Storm 57066 on himself, 6-11 s, then 6-12 s (a cast) | `bb:92-98` | 6122204 (`ra:152`, `ra:250`) | `start 57066 by 61222` at a+5..a+12.5 | M | = | lk-blackwald |
| B4 | the boon pair: Blackwalds Boon 57073 at a random player at a+20, then Blackwald's Blessing 57074 on himself (CF_TRIGGERED); 22 s only when both cast, else again | `bb:100-112` | 6122205, flags 9 (check result), 57073 then 57074 flags 2 (`ra:153`, `ra:251-252`) | `start 57073 by 61222` at a+19..a+21.5; aura 57074 on him within 3 s after it (no start: triggered); no second 57073 from the first's start +1 s to +21 s, and one in +21..+35.5 s (due at +22, cast at the first update free of the 10 s Empowered Soul channel and a 1.5 s Reaver Storm, which come first in UpdateAI, `bb:92-123`) | M | D17 | lk-blackwald |
| B5 | Empowered Soul 57075 at a random player, 27-40 s, then 26-42 s | `bb:114-123` | 6122206 (`ra:154`, `ra:253`) | `start 57075 by 61222` at a+26..a+41.5 | M | = | lk-blackwald |
| B6 | the call: yell "I call upon the Scythe of Elune, grant me your power!" (60413) at a+31, then 44-51 s; one of 61192 / 61193 / 61194 / 61211 within 15 yd, zone combat, corpse 5 s | `bb:79-85`, `bb:125-133` | 6122207 -> 39 of 6122230-33 -> 3000834 (`ra:155`, `ra:254-255`, `ra:316-319`) | the yell at a+30..a+32.5; one create of the four entries within 1 s, within 15 yd of him; its swing on One, read as `target <helper> -> player` (a summoned helper's attack start goes out before its create packet) | M | = | lk-blackwald |
| B7 | his evade: the helpers despawn (his summon list), slot 1 back to 0 | `bb:45-63` (Reset `bb:24-34`) | 6122203: slot 1 = 0 only (`ra:151`, `ra:249`) | after One's wipe: the helper's destroy line within 2 s of his evade; `.debug instancedata 1` = 0 | M | D5, D19 | lk-blackwald-wipe |
| B8 | death: yell "Master, this was not fortold, this was not supposed to be my fate..." (60414), slot 1 DONE | `bb:70-77` | 6122202 (`ra:150`, `ra:247-248`) | the yell; `.debug instancedata 1` = 3 | M | = | lk-blackwald-wipe |
| B9 | no leash at all: leash_range 0 and the area check commented out | `bb:137` | the same field | none | E | = | none |
| B10 | the return on an instance load (slot 5 DONE, slot 1 not): the C++ summons him at the map's first update; the rows from the dead champion's creation | `in:119-130`, Load `in:100-117` | the hook (532, 0, 61204) -> 6120433, condition 532007 (`ra:308`, `ra:332-336`; 532007 = 33004 AND NOT 349003, `ra:59`, `ra:69-70`) | after the restart: one 61222 create and the arrival yell within 5 s of One's entry; **no second 61222 create** to entry+30 | M | D9 | lk-blackwald-restart |
| B11 | no Blackwald in a fresh instance (slot 5 not DONE), none with slot 1 DONE | `in:121`, `in:46-55` | 532007 | the fresh instance: no 61222 create to entry+30 | M | D23 | lk-blackwald-restart |
| B12 | a TIMED_OR_DEAD summon of one day, respawn delay 7 days | `in:122-127` | 6120411 / 6120433: 86400000 ms, despawn type 1 | none (a day) | E | = | none |
| B13 | a grid of a live instance unloaded and loaded again: the C++ keeps the held guid (no new Blackwald), the rows' hook fires again (`ra:11-13`) | `in:121` | 6120433 | not playable (7.4) | U | D9 | none |

### 1.6 Clawlord Howlfang 61223, "H"

Times from mark `a`; marks `p` and `q`, the pushes to 49 % and 29 % passed.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| H1 | aggro: yell "So it was you I smelled! Such a foul taint." (60415), slot 2 IN_PROGRESS | `bh:35-42` | 6122301 (`ra:156`, `ra:256-257`) | the yell at a..a+1; slot 2 = 1 | M | = | lk-howlfang |
| H2 | Terrifying Presence 57083 on himself at a+2, then each second | `bh:71-77` | 6122306 (`ra:161`, `ra:263`) | `start 57083 by 61223` first at a+1..a+3.5, then 8 to 13 of them over a+10..a+20 | M | D15 | lk-howlfang |
| H3 | Slavering Bite 57076 at a random player in melee, 8-10 s, then 8-11 s | `bh:79-88` | 6122307 (`ra:162`, `ra:264`) | `start 57076 by 61223` at a+7..a+11.5 | M | = | lk-howlfang |
| H4 | Shadowbane Curse 57084 on himself at a+50, then every 48 s | `bh:90-96` | 6122308 (`ra:163`, `ra:265`) | `start 57084 by 61223` at a+49..a+51.5 | M | = | lk-howlfang |
| H5 | the 50 % line "My pack shall tear you apart, bone by bone!" (60416), once | `bh:58-63` (`<= 50.0f`) | 6122304, HP 49 (`ra:159`, `ra:261`) | the line within 1 s of `p`; none before `p` | M | D10 | lk-howlfang |
| H6 | Bloodfrenzy 57082 at 30 %, once (a cast, result unchecked) | `bh:65-69` | 6122305, HP 29 (`ra:160`, `ra:262`) | `start 57082 by 61223` and the aura on him within 1 s of `q`; one only to q+10 | M | D10 | lk-howlfang |
| H7 | death: yell "You vile, disgusting creatures, how could I lose to you?" (60417), slot 2 DONE | `bh:44-51` | 6122302 (`ra:157`, `ra:258-259`) | the yell; slot 2 = 3 | M | = | lk-howlfang |
| H8 | his evade: slot 2 back to 0 by Reset (no EnterEvadeMode override) | `bh:23-33` | 6122303 (`ra:158`, `ra:260`) | One walks 55 yd off: the evade within 8 s (the 3 s leash check), slot 2 = 0 | M | = | lk-howlfang |

### 1.7 Grizikil 61224, "Z"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Z1 | aggro: yell "Whats this? You're here for the orb?! ITS MINE, Grellkin, get them!" (60409), slot 3 IN_PROGRESS; every living 61195 / 61196 / 61197 within 190 yd into zone combat | `bz:34-50` | 6122401, three 68 over the entries within 190 yd -> 6122430 (zone combat, condition 116) (`ra:164`, `ra:266-267`, `ra:271-273`, `ra:320`) | the yell at a..a+1; Lua premise `UnitAffectingCombat` on a Grellkin of each entry 60+ yd away = 1 at a+3 | M | D18 | lk-grizikil |
| Z2 | Grellkin Fireball 57094 at his victim at a+2, then 4-6 s (a cast) | `bz:73-79` | 6122405 (`ra:168`, `ra:275`) | `start 57094 by 61224` at a+1..a+3.5, the next 3..7.5 s later | M | = | lk-grizikil |
| Z3 | Grellkin Rain of Fire 57093 at a random player at a+15, then 11-14 s | `bz:81-90` | 6122406 (`ra:169`, `ra:276`) | `start 57093 by 61224` at a+14..a+16.5 | M | = | lk-grizikil |
| Z4 | Flamewave 57091 on himself at a+30, then 25-34 s | `bz:92-98` | 6122407, condition 9028005 on the step (`ra:170`, `ra:277`) | `start 57091 by 61224` at a+29..a+35.5 (due at a+30, cast at the first update free of a 3 s Rain of Fire and a 1.5 s Fireball, `bz:73-98`) | M | D11 | lk-grizikil |
| Z5 | the 50 % line "You-you-you no defeat me, I am strong!" (60410), once | `bz:66-71` | 6122404, HP 49 (`ra:167`, `ra:274`) | the line within 1 s of `p` | M | D10 | lk-grizikil |
| Z6 | death: yell "Orb is mine, no take orb..." (60411), slot 3 DONE | `bz:52-59` | 6122402 (`ra:165`, `ra:268-269`) | the yell; slot 3 = 3 | M | = | lk-grizikil |
| Z7 | the leash: One 95 yd off at a Grellkin spawn (2574363, `.go xyz -10892.8 -2025.1 92.2`, a14 Krok 2; 63 yd was a14's failed first try): the evade, full health, slot 3 back to 0 | `bz:23-32`, `bz:102`, `sai:311-319` | 6122403 (`ra:166`, `ra:270`), leash_range 50 | slot 3 = 0 after the evade; One hops back beside him and reads the full health on the client, `gri=full` (UnitHealth = UnitHealthMax of the target; the wire writes no health line beyond 60 yd and he is not made again on the hop back) | M | D21 | lk-grizikil |
| Z8 | `frenzy` declared, never set nor read | `bz:21` | none | none (module defect 4) | E | = | none |

### 1.8 Moroes 61225, "M"

Marks: `g`, the challenge clicked; `a`, his attack start; `q`, the push to 49 % passed.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| M1 | the gate: unless slots 0-3 are all DONE, text 61225 and no option | `bm:534-563` | gossip_menu 6122500: 61225 (no condition), 61226 under 532004 (`ra:338-348`; 532004 = 532000 AND 532001 AND 3704 AND 532003, `ra:68`) | the click on him (`{ click = guid }`): `GetGossipOptions()` = nil with slots 0-2 at 3 and slot 3 at 0 | M | = | lk-moroes-gate |
| M2 | the option "I am here to challenge you." with text 61226 once all four are DONE | `bm:543-547` | the option, condition 532004 (`ra:350-354`) | `GetGossipOptions()` = "I am here to challenge you." after slot 3 = 3 | M | = | lk-moroes-gate |
| M3 | the challenge: gossip off, yell "New guests? It has been a while ..." (60402), faction 14 until combat stops, zone combat, his music 60418 | `bm:515-532`, `bm:171-185`, `bm:125-138` | gossip_scripts 6122530 (`ra:326-330`) | the yell at g..g+1; the music on the wire (as a14 Krok 3); `UnitCanAttack("player","target")` = 1 at g+2; One in combat | M | = | lk-moroes-gate |
| M4 | aggro: slot 4 IN_PROGRESS, zone combat, the battle timers | `bm:116-123`, timers `bm:96-104` | 6122501 (`ra:171`, `ra:278`, `ra:282`) | `.debug instancedata 4` = 1 | M | = | lk-moroes |
| M5 | Glittering Dust 57095 at his victim, 20-26 s; his victim's threat -100 %; he attacks the second on his threat list | `bm:465-480` | 6122504: the cast, 29 MODIFY_THREAT -100, 26 ATTACK_START at target 2 with skip-missing (`ra:176`, `ra:287-289`) | `start 57095 by 61225` at a+19..a+27.5, the stun aura on One; his swing on Two within 3 s | M | D16 | lk-moroes |
| M6 | Smoke Bomb 57096 at a random player, 15-18 s | `bm:451-463` | 6122505 (`ra:177`, `ra:290`) | `start 57096 by 61225` at a+14..a+19.5 | M | = | lk-moroes |
| M7 | Shuffle Kick 57097 at a random player in melee, 7-13 s | `bm:482-495` | 6122506, phase 0 (`ra:178`, `ra:291`) | `start 57097 by 61225` at a+6..a+14.5 | M | = | lk-moroes |
| M8 | Agonizing Concussion 57098 (CF_TRIGGERED) on the kick's target with each kick | `bm:490` (cast after the kick whatever the kick did) | 6122508: event 36, on the kick's hit only (`ra:180`, `ra:293`) | aura 57098 on One within 1 s of every kick start that hit him (no start: triggered) | M | D2, D14 | lk-moroes |
| M9 | Ghost Visual 9617 re-added at every update when missing | `bm:210-213` | 6122510 (spawn), 6122511 (home) (`ra:174-175`, `ra:283-286`), the template aura | `.unaura 9617` on Moroes mid-fight (a GM command on his selection) with a `.list auras` in the same Lua frame (no 9617 listed: the removal took, a premise); a second `.list auras` 1.2 s later names 9617. Not a wire read: the removal and the re-add land in one server update, so the client's fields never change (b292c6's lesson) | M | D13 | lk-moroes |
| M10 | the half: yell "Most impressive, it would appear your skills do match your bravery." (60403), once; phase 1 | `bm:382`, `bm:388-395` | 6122509, HP 49: the line, phase 1 (`ra:181`, `ra:294-295`) | the line within 1 s of `q` | M | D10 | lk-moroes-half |
| M11 | Shadow Blast 57099 at a random player, 10-16 s after the half, then 8-15 s | `bm:401-410` (the timer counts only past half) | 6122512, phase 1 (`ra:182`, `ra:296`; frozen outside its phase, `ceai:2092`) | `start 57099 by 61225` at q+9..q+17.5 | M | = | lk-moroes-half |
| M12 | Moroes Curse 57100 on himself, 35-48 s after the half, then 43-49 s | `bm:412-418` | 6122513 (`ra:183`, `ra:297`) | `start 57100 by 61225` at q+34..q+49.5 | M | = | lk-moroes-half |
| M13 | Reflection 27564 on himself, 25 s after the half, then 33-45 s | `bm:420-426` | 6122514 (`ra:184`, `ra:298`) | `start 27564 by 61225` at q+24..q+26.5 | M | = | lk-moroes-half |
| M14 | the kick past half: repeat 9-15 s, one timer through the half | `bm:399`, `bm:482-495` | 6122507, phase 1, its own 7-13 s from the half (`ra:179`, `ra:292`) | 3 to 6 `start 57097 by 61225` over q..q+45 (a count, the first gap not read) | M | D3 | lk-moroes-half |
| M15 | death: yell "Medivh, I have failed you..." (60408), slot 4 DONE | `bm:162-169` | 6122502 (`ra:172`, `ra:279-280`) | the yell; slot 4 = 3 | M | = | lk-moroes-end |
| M16 | his evade: slot 4 back to 0, timers and the half line reset, his faction back, the gossip flag again as soon as he is out of combat | `bm:48-73`, `bm:369-375`, `bm:125-128` | 6122503: slot 4 = 0, phase 0; the gossip flag at the evade (R8) and at home, 6122511 (`ra:173`, `ra:281`, `ra:299`) | after One's wipe: `UnitCanAttack` = nil, slot 4 = 0; the challenge option again once he stands at home | M | D12 | lk-moroes-end |
| M17 | the director's-cut paths: the stage (`h` 7), "I am ready to challenge you again.", "Gossip error. Please contact to developer.", the teleport, RestorePhaseOneHealth: never reached (the stage stays 0) | `bm:20`, `bm:140-160`, `bm:186-200`, `bm:497-512`, `bm:546-556` | none | none (module defect 3) | E | D24 | none |
| M18 | the leash 50 yd + 120 yd | `bm:380`, `sai:311-319` | leash_range 50 | none (as Z7) | E | D21 | none |
| M19 | the Concussion after a dodged, parried or missed kick (the C++ yes, the rows no) | `bm:488-491` | 6122508 | needs a kick that misses One (chance) | U | D2 | none |

### 1.9 The Dark Rider Champion 61204 and his Apprentices 61203, "R"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| R1 | at his creation two Apprentices, following him at 1.571 and 4.712 rad | `in:33-41` (OnCreatureCreate, TEMPSUMMON_DEAD_DESPAWN), the follow `in:1070-1098` | 6120410 (spawn) -> two 10 SUMMON with 6120430 / 6120431, 20 MOVEMENT follow guid 2574092 (`ra:139`, `ra:227-228`, `ra:305-306`) | Lua premise: two "Dark Rider Apprentice" within 6 yd of the champion while he patrols (two pos lines 10 s apart) | M | = | lk-champion |
| R2 | Reaver Storm 57066 on himself, 3-5 s, then 7 s | `in:1116-1122` | 6120401 (`ra:128`, `ra:216`) | `start 57066 by 61204` at a+2..a+6.5 | M | = | lk-champion |
| R3 | Scream of the Dark Rider 57067, 15-20 s, then 20-24 s | `in:1124-1130` | 6120402 (`ra:129`, `ra:217`) | `start 57067 by 61204` at a+14..a+21.5 | M | = | lk-champion |
| R4 | Hamstring 26211 at his victim, 8-12 s, then 11-14 s | `in:1132-1138` | 6120403 (`ra:130`, `ra:218`) | `start 26211 by 61204` at a+7..a+13.5 | M | = | lk-champion |
| R5 | an Apprentice's Soul Exchange 57065 at the champion, 7-14 s; the timer runs again whatever the cast did | `in:1165-1178` | 6120301, flags 1, target guid 2574092 (`ra:141`, `ra:231`) | `start 57065 by 61203` at a+6..a+15.5 | M | D20 | lk-champion |
| R6 | his death: slot 5 DONE (the trigger of B1) | `in:1064-1068` | 6120411 slot 5 = 3 (`ra:140`, `ra:229`) | `.debug instancedata 5` = 3 at k+2 | M | = | lk-champion |
| R7 | out of combat (5 s, then every second): a dead Apprentice is passed to `Respawn()`, which removes its corpse first (`Creature.cpp:2322`, `RemoveCorpse` sets DEAD) and so unsummons the dead-despawn temporary summon (`TemporarySummon.cpp:92-98`): it is gone at the first check and never raised (the code reads as a raise; it cannot be one); an Apprentice not following follows again; each Apprentice on its own (module defect 6: the C++ returned early while either was gone, and no longer does) | `in:1070-1111` (the early return `in:1075-1076`) | none (`ra:14`) | out of combat, one Apprentice killed by One (premise: no attack start of the champion or an Apprentice): `gone 61203` within 4 s of the kill (2.0-2.9 s seen on both worlds; a corpse left to its own decay in combat went at 4.6-4.8 s) and no `hp+ 61203` or `seen 61203 hp` within 7 s (no raise); after One's wipe and raise, an Apprentice beside the champion again (within 11 yd of One at his side) | M | D7 | lk-champion-wipe |
| R8 | an instance loaded with the champion dead: the C++ summons the two Apprentices at the dead champion's spot | `in:33-41` (no alive check) | 6120410: whether a creature loaded dead runs its spawn event is 7.1 | after the restart: no 61203 create to entry+30 | M | D8 | lk-blackwald-restart |
| R9 | his patrol (movement_type 2, waypoints) | `b:creature` | the same | none | E | = | none |

### 1.10 The instance state, "I"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| I1 | six slots (0 Araxxna, 1 Blackwald, 2 Howlfang, 3 Grizikil, 4 Moroes, 5 the champion); saved at each DONE; IN_PROGRESS back to 0 on a load | `in:57-117`, `h` | instance_data_slot 532 slots 0-5, flags 3 (reset-in-progress, encounter) (`ra:356-371`, `gid:66-95`) | after the restart: `.debug instancedata 5` = 3, `1` = 0 (a14rb's clauses) | M | D22 | lk-blackwald-restart |
| I2 | a boss IN_PROGRESS keeps a group member from zoning in while the group fights | `in:132-138`, `Map.cpp:2573` | flags 0x2 on every slot (`gid:97-105`) | needs a second member zoning in mid-fight | U | = | none |
| I3 | the entrance trigger 5018, level 60 | `b:areatrigger_teleport` | the same | none (the cards hop) | E | = | none |
| I4 | 10 players, reset 5 days, every spawn 7 days | `b:map_template`, `b:creature` | the same | none | E | = | none |

### 1.11 The trash, "T"

Every trash timer repeats only when its cast returns CAST_OK (rows: event flags 9, check result); first and repeat in seconds.
Guids are the first spawn of the entry in `b:creature` (6.6 confirms per world).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| T1 | Shadowbane Glutton 61211 (2574221): Slavering Bite 57076 at a random player in melee 12-15 / 12-15; Devouring Hunger 57077 at his victim 15-25 / 15-25 | `in:145-187` | 6121101-02 (`ra:102-103`, `ra:190-191`) | the two `start ... by 61211` in their windows | M | = | lk-trash-shadowbane |
| T2 | Shadowbane Alpha 61191 (2574250): Alpha Presence 57078 (an area aura, cast triggered at Reset when missing); Shadowbane Roar 57079 14-20 / 14-20 | `in:233-265`, `in:247` | 6119110 (spawn), 6119111 (home), flags 34; 6119101 (`ra:105`, `ra:131-132`, `ra:193`, `ra:219-220`) | aura 57078 on him before the pull (a premise, `UnitBuff`); `start 57079 by 61191` at a+13..a+21.5 | M | = | lk-trash-shadowbane |
| T3 | Shadowbane Darkcaster 61192 (2574249): Darkbolt 57080 at a random player 8 / 8 (a cast) | `in:272-304` | 6119201 (`ra:106`, `ra:194`) | `start 57080 by 61192` at its own attack start +7..+9.5 | M | = | lk-trash-shadowbane |
| T4 | Shadowbane Ragefang 61194 (2574248): Claw Flurry 57081 11-14 / 11-14; Bloodfrenzy 57082 at 30 % once | `in:311-348` | 6119401, 6119410 HP 29 (`ra:107`, `ra:135`, `ra:195`, `ra:223`) | the Flurry start at its own attack start +10..+15.5; the Bloodfrenzy aura within 1 s of the push to 29 % | M | D10 | lk-trash-shadowbane |
| T5 | Shadowbane Ambusher 61193 (2574251): Stealth 8216 out of combat (triggered, again after 2 s); Rend 18106 at a random player in melee 1 / 7-13 | `in:801-853` (`in:814`, `in:830`) | 6119310 OOC 2 s, flags 38; 6119301 (`ra:120`, `ra:134`, `ra:208`, `ra:222`) | aura 8216 on him before the pull; `start 18106 by 61193` at its own attack start +0..+5 (the 1 s timer, +1.5 s, 2 s to run in to melee), the Rend aura on One; the pack is pulled from a fixed spot as the Alpha starts his outbound leg, each member read from its own attack start and a member that did not join within 10 s is cannot judge | M | = | lk-trash-shadowbane |
| T6 | Grellkin Shadow Weaver 61195 (2574327): Drain Mana 17682 at a random mana player 6-9 / 8-11; Darkbolt 57080 2-4 / 5-7 | `in:860-905` | 6119501-02 (`ra:121-122`, `ra:209-210`) | `start 17682 by 61195` at Pali (the mana user) in its window; the Darkbolt start | M | = | lk-trash-grellkin |
| T7 | Grellkin Primalist 61196 (2574329): Earthshield 57087 on a friend lacking it within 50 yd 1-2 / 12-17 (retry at 500 ms); Frost Shock 23115 3-5 / 5-7; Lightning Storm 57088 25 / 28-36 | `in:912-975` | 6119601 (target 14, 50 yd, flags 32), 6119602-03 (`ra:123-125`, `ra:211-213`) | the three starts in their windows; aura 57087 on a Grellkin | M | = | lk-trash-grellkin |
| T8 | Grellkin Channeler 61197 (2574331): Grellkin Heal 57090 at the friend missing most (50 yd, 30 hp) 9-11; Grellfire 57089 1-3 / 8-14; Divine Shield 13874 at 50 % once | `in:982-1035` | 6119701 (target 15, 50 / 30), 6119702, 6119710 HP 49 with 9028005 (`ra:126-127`, `ra:136`, `ra:214-215`, `ra:224`) | the Grellfire start; the Heal start once a Grellkin is pushed to 60 %; aura 13874 on him within 2 s of his push to 49 %, pushed from 52 % by one 3000 hit right after a Grellfire of this Channeler (`0xf13000ef0d2747fb`) lands (a 6 s Grellfire or a Heal in progress refuses the cast while `shielded` is already set, `in:1016-1020`); premises: the crossing hits land on him, and no Grellfire or Heal start of his between that hit and the crossing | M | D10, D11 | lk-trash-grellkin |
| T9 | Shattercage Spearman 61198 (2574102): Shattercage Impale 57071 at a random player 10-12 / 10-12 | `in:484-516` | 6119801 (`ra:112`, `ra:200`) | `start 57071 by 61198` at a+9..a+13.5 | M | = | lk-trash-shattercage |
| T10 | Shattercage Magiskull 61199 (2574101): Arcane Explosion 25679 8-12 / 8-12 | `in:523-552` | 6119901 (`ra:113`, `ra:201`) | `start 25679 by 61199` at a+7..a+13.5 | M | = | lk-trash-shattercage |
| T11 | Phantom Guardsman 61200 (2574080): Shield Block 2565 on himself 5 / 5, Curse of Weakness 12493 at a random player 14-20 / 14-20, both CF_TRIGGERED \| CF_FORCE_CAST | `in:399-441` (`in:422`, `in:432`) | 6120001-02, flags 6 (`ra:109-110`, `ra:197-198`) | aura 2565 on him at a+4..a+6.5 (no start: triggered); aura 12493 on One at a+13..a+21.5 | M | = | lk-trash-phantoms-guard |
| T12 | Haunted Stable Tender 61201 (2574095): Call Spectral Steed 57070 (summons 61220) 14-18 / 14-18 | `in:448-477` | 6120101 (`ra:111`, `ra:199`) | `start 57070 by 61201` at a+13..a+19.5, with the Tender pulled itself (he stands 46 yd from the guards' pack and does not join it); one 61220 create | M | = | lk-trash-phantoms-guard |
| T13 | Haunted Blacksmith 61202 (2574078): Spectral Armor 57068 on a friend lacking it within 20 yd 6-9 / 6-9 (retry at 500 ms) | `in:355-392` | 6120201 (target 14, 20 yd, flags 32) (`ra:108`, `ra:196`) | `start 57068 by 61202` at a+5..a+10.5; the aura on a phantom | M | = | lk-trash-phantoms-guard |
| T14 | Phantom Servant 61205 (2574153): The Servant's Curse 57061 on himself once 25-35; Phantom Scream 57062 7-12 / 11 | `in:755-794` | 6120510 flags 8, 6120501 (`ra:119`, `ra:138`, `ra:207`, `ra:226`) | the Scream start at a+6..a+13.5; one Curse start at a+24..a+36.5 and no second from the same Servant (2574153) to a+60: each Servant of the pack casts it once | M | = | lk-trash-phantoms-hall |
| T15 | Phantom Cook 61210 (2574158): Fire Blast 20623 at a random player 15-30 / 15-30 | `in:194-226` | 6121001 (`ra:104`, `ra:192`) | `start 20623 by 61210` at a+14..a+31.5 | M | = | lk-trash-phantoms-hall |
| T16 | Skitterweb Crawler 61206 (2574162): Leeching Bite 57056 at his victim 2-5 / 15 | `in:559-588` | 6120601 (`ra:114`, `ra:202`) | `start 57056 by 61206` at a+1..a+6.5 | M | = | lk-trash-skitterweb |
| T17 | Skitterweb Darkfang 61207 (2574160): Stealth out of combat (as T5); Darkfang Venom 57058 1 / 5-7 (a cast); Venom Influx 57059 5 / 12-14 | `in:595-660` (`in:609`, `in:626`) | 6120710, 6120701-02 (`ra:115-116`, `ra:133`, `ra:203-204`, `ra:221`) | aura 8216 before the pull; the two starts in their windows | M | = | lk-trash-skitterweb |
| T18 | Skitterweb Venomfang 61208 (2574163): Brood Venom Volley 57063 14-18 / 23-26; Corrosive Bolt 56507 at a random player 2 / 6-8 (a cast) | `in:667-709` | 6120801-02 (`ra:117-118`, `ra:205-206`) | the two starts in their windows, with the Venomfang pulled itself (17 yd from the Crawler, beyond the 10 yd assist) | M | = | lk-trash-skitterweb |
| T19 | Skitterweb Leaper 61209 (2574164): Skitter Leap 57060 once, 15-22 s, at **the farthest player** on his threat list (retried until it casts) | `in:716-748` (`in:737`, ATTACKING_TARGET_FARTHEST) | 6120910 flags 8: target 4 with 130 = **a random player out of melee** (`ra:137`, `ra:225`) | One alone in melee: `start 57060 by 61209` at a+14..a+23.5 at One | M | D1 | lk-leaper |
| T20 | Spectral Steed 61220, Master Blacksmith Rolfen 61319: EventAI with no rows | `u0510` | the same | none | E | = | none |
| T21 | the friendly ballroom and council NPCs (1.1): gossip menus 41354-41499, no module script | `u0510`, mod-miscellaneous | the same | none | E | = | none |

### 1.12 The spell data shared by both modes, "X"

| # | Mechanic | Where | Class |
|---|---|---|---|
| X1 | the spells' own data (cast times, auras, radii: 57063 / 57066 / 57073 / 57094 cast index 16, 57080 / 56507 index 11, 57088 / 57093 index 14; the stun of 57095, the silence of 57096, the knock of 57097, 57098's mechanic 11) | `b:spell_template` | E |

### 1.13 Loot, "L"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | Araxxna: loot 61221, 30 rows | `b:creature_loot_template` | the same | `GetItemCount` +1 of an item looted from her | M | = | lk-loot |
| L2 | Blackwald: loot 61222, 31 rows | the same | the same | one item looted | M | = | lk-loot |
| L3 | Howlfang: loot 61223, 30 rows | the same | the same | one item looted | M | = | lk-loot |
| L4 | Grizikil: loot 61224, 29 rows | the same | the same | one item looted | M | = | lk-loot |
| L5 | Moroes: loot_id **2000244**, 38 rows | the same | the same | one item looted | M | = | lk-loot |
| L0 | Dark Rider Champion 61204: no creature_loot_template rows of its own; loot_id 2000242 (560 rows: 184 bonding 0, 12 BoP, 364 BoE); 61226 has none either | the same | the same | one item looted (plain, BoE and BoP rows alike) | M | = | lk-loot |
| L7 | the trash loot and the chance rows | the same | the same | none | E | = | none |

### 1.14 Under the loaded module (the rows on a C++ world)

A C++ script found by name wins: `ra` sets ai_name EventAI but does not clear script_name, so on a C++ world the EventAI of `ra`
never runs, and on a rows world (module off) the name finds no script and the EventAI runs. Moroes's gossip menu 6122500 is unused on
a C++ world (his OnGossipHello answers first). Two generic pieces are not tied to an AI: **the instance_hook_script row**
(532, create of 61204 -> 6120433) and **instance_data_slot** 532. Whether the hook fires on a map with a C++ instance script is 7.2;
if it does, B10's "no second 61222 create" is the clause that sees it. The templates, the loot and the base data are the same on both
worlds.

The state each mode's world must be in (6.1-6.10 confirm):
- **C++ world (w2)**: the module loaded, `cf` Enable 1, the core with the map-532 leash branch (`sai:317`, B107's fix, in the line).
  `ra` present or not (6.1); `rr` is the full C++ restore.
- **Rows world (w1)**: the module off, `ra` applied, the generic store (instance_data_slot, instance_hook_script) in the core.

### 1.15 Parity differences (D)

The Rows column is the line's rows (fork/1181dev). The rows package `lk-rows` and the module fix make D1-D8, D12-D15 and D25 equal
(R1-R13, and R14 for the Stealth on the walk home); the cards read the fixed rows and module.

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | the leaper's pick | the farthest player on the threat list (`in:737`): One alone in melee is leapt at | a random player out of melee (6120910, 130): alone in melee, never | **rows wrong**, medium (R1) | T19 |
| D2 | the Concussion's trigger | 57098 cast at the kick's target with every kick cast, landed or not (`bm:488-491`) | on the kick's hit only (6122508, event 36) | **rows wrong**, low (R2) | M8, M19 |
| D3 | the kick timer across half | one timer, the repeat 7-13 s above half, 9-15 s below (`bm:386`, `bm:399`) | two events by phase; the past-half one starts its 7-13 s at the half (6122506 / 6122507) | **rows wrong**, low (R3; DECISION 3) | M14 |
| D4 | the queen's evade | her summons despawn: the eggs and the hatched spiders (`bq:50-68`, `bq:163`) | the eggs only (6122103 -> 6122130) | **rows wrong**, low (R4) | Q7 |
| D5 | Blackwald's evade | his helpers despawn (`bb:45-63`, JustSummoned `bb:65-68`) | slot 1 only (6122203) | **rows wrong**, low (R5) | B7 |
| D6 | the egg's 20 s | 20000 ms, precise (`bq:140`, `bq:145-150`) | 3000830 delay 20, whole seconds: up to 1 s early (lesson 2) | **rows wrong**, low (R6) | Q5 |
| D7 | the Apprentices out of combat | re-followed after 5 s then every second, both only while both exist (`in:1070-1111`); a dead one is passed to `Respawn()`, which removes the dead temporary summon (never raised) | none: after a wipe they stand where they evaded to and the dead stay dead | **rows wrong**, medium (R7) | R7 |
| D8 | an instance loaded with the champion dead | two Apprentices summoned at the dead champion (`in:33-41`) | open: 6120410 if a creature loaded dead runs its spawn event (7.1) | **module wrong**, low (module defect 1; the rows follow, R10) | R8 |
| D9 | Blackwald's return path | the map's update while no Blackwald guid is held (`in:121`) | the champion's death (6120411) and the hook at the champion's creation (6120433, 532007) | equal on the restart (a14ra / a14rb green on both, `tasks/trt.md:17732`); B13's live grid reload differs (U); a second create on w2 if the hook fires there (7.2) | B1, B10, B13 |
| D10 | the health gates | `<= 50.0f`, `<= 30.0f` (exact) | EVENT_T_HP 49 / 29 on the floored percent | equal: they differ only at exactly 50.000 % / 30.000 % | H5, H6, Z5, M10, T4, T8 |
| D11 | the not-stunned gate | DoCastSpellIfCan refuses while the caster is stunned, confused or fleeing | 9028005 (alive and none of the three, `ra:71-75`) on Flamewave and Divine Shield only | equal on these two; whether an ungated rows cast fires from a stunned caster is 7.3 (the trash has mechanic_immune_mask 1 only) | Z4, T8 |
| D12 | Moroes's gossip after an evade | the flag again at once out of combat (`bm:369-375`) | at home (6122511) | **rows wrong**, trivial (R8: the flag now comes at the evade on both worlds) | M16 |
| D13 | Ghost Visual | re-added at every update (`bm:210-213`) | at spawn and home | **rows wrong**, trivial (R9: the rows re-add it too) | M9 |
| D14 | the Concussion while the kick cannot be cast | 57098 again at every update until the kick casts (`bm:486-491`: the timer stays due) | once per kick hit | **module wrong**, low (module defect 2) | M8 |
| D15 | the clock | each update (about 100 ms); a refused cast retries at the next update | the EventAI tick, 500 ms (no row carries EFLAG_PRECISE 0x80) | **rows wrong**, trivial (R12; DECISION 7): inside the windows (+1.5 / -1 s), but the core has the exact form (0x80, with 0x8000 on the check-result rows, `ceai.h:131`, `ceai.h:140`) | every timer |
| D16 | Glittering Dust's threat and second | threat -100 % on the victim, attack the second if any (`bm:470-475`) | 29, then 26 at target 2 with skip-missing (a14's run of 2026-10-08 fixed the alone case) | equal | M5 |
| D17 | the boon pair | 22 s only when both cast (`bm` n/a; `bb:105-108`) | flags 9: the step failing keeps the event due | equal | B4 |
| D18 | Grizikil's pull | a grid list of the living Grellkin within 190 yd (`bz:39-46`) | three 68 within 190 yd, condition 116 alive | equal | Z1 |
| D19 | the evade states | FAIL, then NOT_STARTED in the same call (Reset from ScriptedAI::EnterEvadeMode) | 0 | equal | Q7, B7 |
| D20 | Soul Exchange's timer | again whatever the cast did (`in:1170-1178`) | flags 1, no check result | equal | R5 |
| D21 | the leash | leash_range 50 on the four bosses, the 120 yd branch second (`sai:311-319`) | the same field | equal (B107, a14-20261008-115803) | Z7, Q9, M18 |
| D22 | the save | at each DONE, the six states | every change, IN_PROGRESS back to 0 on load (flags 1) | equal in effect | I1 |
| D23 | a DONE Blackwald respawning | removed (`in:46-55`) | none | equal: a summon never respawns (dead code) | B11 |
| D24 | the director's-cut code | built out (`bm:20`) | none | **module wrong**, trivial (module defect 3) | M17 |
| D25 | Alpha Presence after an evade | re-cast at the evade's start: Reset runs inside ScriptedAI::EnterEvadeMode after RemoveAurasAtReset (`in:242-248`, `sai:88-105`) | re-cast at home (6119111, event 21): no aura on the walk home | **rows wrong**, trivial (R13) | T2 (not read on the walk home) |

### 1.16 The four lessons of Emerald Sanctum, checked here

1. **Cast flags vs the C++ call** (a triggered cast sends no SPELL_START): every row's cast flags match the call. Triggered in the C++:
   57074 (`bb:106`), 57098 (`bm:490`), 57078 (`in:247`, CastSpell true), 2565 and 12493 (`in:422`, `in:432`, TRIGGERED | FORCE),
   8216 (`in:609`, `in:626`, `in:814`, `in:830`); the rows: 57074 flags 2, 57098 flags 2, 57078 flags 34, 2565 / 12493 flags 6,
   8216 flags 38; every other cast flags 0 or 32 (aura not present, the C++'s HasAura retry of 57068 / 57087). AddAura 9617 has no
   cast (rows ADD_AURA 74). So **B4's Blessing, M8, T2, T5, T11 and T17's Stealth are judged by aura lines, never by `start`**.
2. **Whole-second delays fire up to 1 s early**: one script delay, 3000830 (20 s, the egg), without 0x200 | 0x4000: D6, R6. The
   EventAI timers are in milliseconds, but counted on the 500 ms tick without EFLAG_PRECISE (D15, R12).
3. **Pick and reach**: SELECT_FLAG_IN_MELEE_RANGE vs target 4 with 66 (player, in melee): the same SelectAttackingTarget; the
   Channeler's FindLowestHpFriendlyUnit(50, 30) vs target 15 with 50 / 30: the same call; the random friendlies within 20 / 50 yd:
   target 14 with the radius. One mismatch: the leaper (D1).
4. **A stunned player cannot gossip or open; BoP loot needs one confirm per item**: Moroes's gossip comes before any stun (the fight
   starts with the click). Stuns and silences on players: Glittering Dust 57095 (stun), Smoke Bomb 57096 (silence), Shuffle Kick 57097
   (knock), Agonizing Concussion 57098: every loot step waits until One carries none of them. Bonding is 6.7: if BoP, `LootSlot` then
   `ConfirmLootSlot` per slot (5.1).

### 1.17 Objects, "O"

| # | Mechanic | Where | Class |
|---|---|---|---|
| O1 | doors and collision, type 5: 2008293 x3, 2008294, 3000282 x5, 3000297 | `b:gameobject` map 532 | E (decor, unscripted) |
| O2 | the Anvil 179395, crates 2003229 x4 | `b:gameobject` | E |
| O3 | the chests Medivh's Merlot 2011043 x2 and Medivh's Merlot Blue 2011044 x2, Lost and Found Box 2020040, Backup Servant Storage 2020050 x3 (type 3) | `b:gameobject`, `b:gameobject_loot_template` | E (data, 6.9) |
| O4 | Strange Marble Bust 2020051 (`go_strange_marble_bust`) and The Orb of Pyforos 2020052 (`go_the_orb_of_pyforos`) | mod-miscellaneous `random_scripts_3.cpp:7109`, `8246-8251` | E (another module's) |

## 2. Existing cards (read)

All five sit in `test-cases/Lower-Karazhan-Halls/` (`MAP.tsv:232-236`, `INDEX.md:7-11`), each with a flat copy in trt's
`Claude outputs/karty/test/<id>.toml`. None is a single mode-agnostic card: a14 is a module-unload card of the old way, a14c / a14i3
its mode twins, a14ra / a14rb a pair on one runner slot with a restart between.

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a14 (`_dungeon`, 160 lines, module unload, 4 Kroky + the TC45 control) | Araxxna's eggs and a spider, Grizikil's yell, Grellkin and leash, Moroes's gate, challenge, music, half line, no evade | partly: one card for the raid, the old way, the Moroes half by `.damage 160000`, no timer read | **drop**: every row has its lk- card |
| a14c (`_dungeon`, 141) | the C++ twin of a14 ("Differences: none") | a twin | **drop** |
| a14i3 (`_dungeon`, 134) | the rows twin for i3 | a twin on a retired world | **drop** |
| a14ra (`Lord-Blackwald`, 70) | the champion by `.die`, Blackwald's yell, slot 5 = 3 and slot 1 = 0, the bind kept | yes (green on both, `tasks/trt.md:17732`), but a pair card on one slot | **drop**, lk-blackwald-restart (one card: the kill, the restart, the reads) |
| a14rb (`Lord-Blackwald`, 87) | after a restart Blackwald is back; a fresh instance has none | yes, the same pair | **drop**, lk-blackwald-restart |

Keep 0, rewrite 0, drop 5 (with their 5 flat copies: `git rm` on trt main, `feedback_retire_removes_flat`), once the lk- cards are
green on both modes (DECISION 1).

Done 2026-11-30: the five folders and their flat copies are retired (every lk- card green on both modes).

Clause mapping (old -> new rows): a14 Krok 1 -> Q4, Q5; a14 Krok 2 and 4 -> Z1, Z7; a14 Krok 3 -> M1-M3, M10, and its no-evade clause -> lk-moroes-half's `.debug instancedata 4` = 1 at q+50 (the 120 yd branch, M18 / D21);
TC45 control -> Q1; a14ra -> R6, B1, I1; a14rb -> B10, B11, I1.

## 3. Gap classes (every E and U line)

- **E** (19): W1, W3 (start-up only); Q9, M18 (the leash, Z7's twin); B9, B12 (no leash, a day); Z8, M17 (dead code, defects 3-4);
  R9 (a patrol); T20, T21 (units with no rows); I3, I4 (data); L7 (chance); X1 (spell data); O1-O4 (objects, 1.17).
- **U** (3): B13 (a grid reload in a live instance); M19 (a kick that misses); I2 (a member zoning in mid-fight).

## 4. Party

One, Alliance, level 60, `.god on` for every fight; heals by `.modify hp` (it sets max too: on One only, never on a boss); the bosses'
health only by `.damage` pushes until the gate; adds killed one by one (no `.aoedamage`). A wipe is One's death (`.god off`, `.die` on
himself) and a `.revive` out of reach. Two cards need more than One:
- **Two** (grouped by t1_char `group` / `group_member` rows, One 1, Two 4, `reference_grouped_login`): lk-moroes (the second on the
  threat list for Glittering Dust, M5) and lk-leaper (step Ranged: Two holds the Leaper while One stands out of melee, T19 on both worlds).
- **Pali** (the paladin, a mana user, grouped): lk-trash-grellkin (Drain Mana picks a mana player, T6).

### 4.1 Character and faction

Lead: One (Alliance) on every card but lk-trash-grellkin, which Pali leads (Drain Mana needs a mana user). Karazhan lies in Deadwind Pass; every boss and trash is hostile to both factions, and the friendly
NPCs of the halls (Lord Ebonlocke, Magistrate Burton, Councilman Kyleson) are Darkshire's council, so the content leans Alliance and
One leads; Pali is the Alliance mana user (`feedback_lead_faction_by_content`).

## 5. Card plan (21 cards)

Prefix `lk-` (free: no hit in the test-case folders, `MAP.tsv`, `INDEX.md`, the flat cards in trt). Every card: one file for both modes,
C++ run on w2, rows run on w1 (Windows lab only, **WINLIMIT**), lab = false. Checks the rows miss today carry a per-world
`expect_fail` on w1 naming the R item while that R is open; R1, R4-R7, R10 and module defect 1 are fixed, so no lk- card carries one now. The worlds are in the state of 1.14 before a run. New folders: `Brood-Queen-Araxxna`, `Clawlord-Howlfang`,
`Grizikil`, `Moroes`; Blackwald and the champion in the existing `Lord-Blackwald`; the trash and the loot in `_dungeon`.

**Part 1 of 1 (Lord Blackwald and the halls: Araxxna, the Dark Rider Champion, Blackwald, Howlfang, Grizikil, Moroes, the trash, the
loot; 21 cards).** No card waits on the core: every R form uses commands in the line (`smgr`: 35 FARTHEST, 31 / 107 REMEMBER_UNIT,
32 SUMMONER, 71 RESPAWN_CREATURE, 114 SET_OBJECT_DATA, 115 SET_EVENT_TIMER; conditions 16 and 71; EVENT_T_MISSING_AURA 27,
EFLAG_PRECISE; 8.2).

| Card | Folder | Lead | Rows covered | Setup (one line) | Lab need | Est |
|---|---|---|---|---|---|---|
| lk-araxxna | `Brood-Queen-Araxxna` | One | W2, Q1-Q4 | unbind, `.go creature 2574504`, walk into melee, hold to a+45 | none | 60 s |
| lk-araxxna-eggs | `Brood-Queen-Araxxna` | One | Q5-Q8 (D4, D6, D19) | lk-araxxna's entry, hold to the first lay, kill the second egg, hold to the hatch, the wipe, the pull again, `.damage` dead | none | 120 s |
| lk-champion | `Lord-Blackwald` | One | W2, R1-R6 | unbind, `.go creature 2574092`, the premise on the patrol, the pull, hold to a+25, the Apprentices killed one by one, `.damage` dead | none | 70 s |
| lk-champion-wipe | `Lord-Blackwald` | One | R7 (D7) | lk-champion's entry, one Apprentice killed out of combat, its removal read within 4 s and no raise, the pull, the wipe, the raise of One, an Apprentice beside the champion again | none | 60 s |
| lk-blackwald | `Lord-Blackwald` | One | W2, B1-B6 | unbind, the champion and his Apprentices killed (B1's cited prerequisite), walk to Blackwald, hold to the second Boon (a+58) | none | 110 s |
| lk-blackwald-wipe | `Lord-Blackwald` | One | B7, B8 (D5, D19) | lk-blackwald's entry, hold to the helper's create, the wipe, the pull again, `.damage` dead | none | 90 s |
| lk-blackwald-restart | `Lord-Blackwald` | One | B10, B11, R8, I1 (D8, D9, D22) | a fresh instance read first (B11), the champion killed, a load marker set, One out for 60 s (the map unloads by `Instance.UnloadDelay` <= 20000 ms) and back: the reload, proven by the marker | none (no global state) | 270 s |
| lk-howlfang | `Clawlord-Howlfang` | One | W2, H1-H8 (D10) | unbind, `.go creature 2574535`, melee hold to a+52, push to 49 %, to 29 %, the leash walk, the pull again, `.damage` dead | none | 120 s |
| lk-grizikil | `Grizikil` | One | W2, Z1-Z7 (D11, D18, D21) | unbind, `.go creature 2574509`, melee hold to a+36, push to 49 %, the leash move (a14 Krok 2) and back beside him for the full-health read on the client, the pull again, `.damage` dead | none | 120 s |
| lk-moroes-gate | `Moroes` | One | W2, M1-M3 | unbind, `.go creature 2574705`, `.debug instancedata 0..2 3`, the click (no option), `.debug instancedata 3 3`, the click, the challenge | none | 50 s |
| lk-moroes | `Moroes` | One | M4-M9 (D2, D13, D14, D16) | lk-moroes-gate's entry (the four slots set, M1's cited prerequisite), the challenge with Two, hold to a+30 | none | 50 s |
| lk-moroes-half | `Moroes` | One | M10-M14 (D3, D10) | lk-moroes's entry without Two, push to 49 %, hold to q+50, slot 4 still 1 there (a14 Krok 3's no evade) | none | 80 s |
| lk-moroes-end | `Moroes` | One | M15, M16 (D12) | lk-moroes's entry without Two, the wipe, back at his home, the click, the challenge, `.damage` dead | none | 90 s |
| lk-trash-shadowbane | `_dungeon` | One | T1-T5 | unbind, the premises on the Alpha and the Ambusher, `.go creature 2574250`, One at a fixed spot, the pack pulled as the Alpha leaves his spawn end, hold to a+28, push the Ragefang to 29 % | none | 60 s |
| lk-trash-grellkin | `_dungeon` | One | T6-T8 (D10, D11) | unbind, `.go creature 2574387` (61195 at 320.6 yd from Grizikil, beyond his 190 yd; 2574329 stands 126.6 yd from him and is inside it), the pack pulled with Pali, hold to a+30, a Grellkin pushed to 60 %, the Channeler to 52 %, then after his own Grellfire's hit to 49 % | none | 70 s |
| lk-trash-shattercage | `_dungeon` | One | T9, T10 | unbind, `.go creature 2574102`, the pair pulled, hold to a+25 | none | 40 s |
| lk-trash-phantoms-guard | `_dungeon` | One | T11-T13 | unbind, `.go creature 2574080`, the guards' pack pulled, hold to a+26; the Stable Tender (2574095) pulled itself, hold to a+25 | none | 45 s |
| lk-trash-phantoms-hall | `_dungeon` | One | T14, T15 | unbind, `.go creature 2574153`, the Servant pulled, hold to a+60; the Cook (2574158) pulled, hold to a+32 | none | 100 s |
| lk-trash-skitterweb | `_dungeon` | One | T16-T18 | unbind, the Darkfang's premise, `.go creature 2574162`, the nest pulled, hold to a+30; the Venomfang (2574163) pulled itself, hold to a+25 | none | 50 s |
| lk-leaper | `_dungeon` | One | T19 (D1) | unbind, `.go creature 2574164`, One alone in melee, hold to a+24; then the second Leaper 2574376: Two summoned to hold it, One 14 yd off, hold to a+24 | Two | 150 s |
| lk-loot | `_dungeon` | One | L0-L5, M1-M2 by real kills | unbind; the champion, Blackwald, Araxxna, Howlfang, Grizikil each `.damage` dead in turn and looted with confirms; Moroes's option on the click, the challenge, `.damage` dead, looted | none | 300 s |

### 5.1 Card spec (the builder's notes)

- Marks: `a` (the subject's attack start on One), `e` (an egg's create), `k` (the champion's death), `p` / `q` (a push to 49 % / 29 %
  passed; Moroes's `q` is his 49 %), `g` (the challenge clicked), `w` (the champion's evade).
- Windows: the C++ timer plus 1.5 s on the upper edge and minus 1 s on the lower; spell reads are `start <id> by <entry>` for cast
  spells only, aura / hit lines for the triggered ones (1.16 lesson 1).
- A timer that waits while the caster casts (Q2, B3, Z2, R2: the cast-time spells) is judged as a count over a window after its first,
  never as an exact gap; H2 and M14 are counts.
- Slots: `.debug instancedata <n>` and its chat line "Instance data <n> = <v>" (a14ra's clause form).
- A premise is a yes/no Lua test (`UnitCanAttack`, `UnitAffectingCombat`, `UnitBuff`, `GetItemCount`, `GetGossipOptions`), printed as
  1 / nil. The gossip click is `{ click = guid }` (`reference_card_click_and_leash`).
- Loot: `autoLootDefault=1` plus `LootSlot` and `ConfirmLootSlot` for each slot if 6.7 says BoP; after any of 57095, 57096, 57097,
  57098 the loot step waits until One has none; read by `GetItemCount` before and after.
- No lk- card carries an `expect_fail`: R1 (lk-leaper), R4 (lk-araxxna-eggs, the spider's destroy), R5 (lk-blackwald-wipe, the helper's
  destroy), R6 (lk-araxxna-eggs, the hatch's lower edge), R7 (lk-champion-wipe, both clauses) and R10 / module defect 1
  (lk-blackwald-restart's Apprentices step, both worlds) are fixed. R2 is not read (M8's clause takes the hits only); R8 (lk-moroes-end:
  the flag at the evade) is not separated from the flag at home.
- No eyes clauses: the eggs, spiders, helpers and Apprentices are create / destroy lines and pos lines, the stuns are aura lines, the
  music is the wire line a14 Krok 3 reads, the slots are chat lines.
- No card holds a global state: lk-blackwald-restart reloads its own instance (`Instance.UnloadDelay`), no world restart; every card runs in parallel
  with any other on its world (`feedback_cards_run_in_parallel`), each in its own instance (unbind first), except lk-loot and lk-blackwald
  with lk-champion (the champion is unique per instance, so they are not on one instance; the unbind covers it).
- `depends`: `core:modules/mod-lower-karazhan-halls/`, `rows:<stamp of lk-rows>`, `trt:crates/trt/`.

## 6. Open checks (the lab, read-only)

For 230 on w2 and w1 (both answers per query; the results fold into the rows they touch):

1. `SELECT entry, ai_name, script_name, gossip_menu_id, leash_range, health_max, loot_id, flags_extra, mechanic_immune_mask FROM creature_template WHERE entry IN (30008,61191,61192,61193,61194,61195,61196,61197,61198,61199,61200,61201,61202,61203,61204,61205,61206,61207,61208,61209,61210,61211,61220,61221,61222,61223,61224,61225,61319)`: is `ra` on w2 too (1.14), the leash 50 / 0 (Q9, B9), the health of 1.1 on both.
2. `SELECT creature_id, COUNT(*) FROM creature_ai_events WHERE creature_id IN (<the list of 6.1>) GROUP BY creature_id` and `SELECT FLOOR(id/100) AS p, COUNT(*) FROM creature_ai_scripts WHERE FLOOR(id/100) IN (<the list of 6.1>) GROUP BY p`: `ra` complete on w1 (85 events, 112 script rows: 83 events and 110 script rows on the 29 entries, with 61212's 2 events), nothing else on these entries.
3. `SELECT id, COUNT(*) FROM generic_scripts WHERE id IN (6120430,6120431,6120432,6120433,6122130,3000830,3000831,3000832,3000833,3000834,6122230,6122231,6122232,6122233,6122430) GROUP BY id`; `SELECT * FROM gossip_scripts WHERE id = 6122530`; `SELECT * FROM gossip_menu WHERE entry = 6122500`; `SELECT * FROM gossip_menu_option WHERE menu_id = 6122500`.
4. `SELECT * FROM instance_hook_script WHERE map = 532` and `SELECT * FROM instance_data_slot WHERE map = 532` on both (1.14: is the hook row on w2 too).
5. `SELECT condition_entry, type, value1, value2, value3, value4, flags FROM conditions WHERE condition_entry IN (116,1000,3704,33004,349003,532000,532001,532003,532004,532007,9028001,9028002,9028003,9028004,9028005)`: `b:` reads 116 = the target alive (46), 1000 = the source alive (46, flags 2), 3704 = slot 2 done (34, 2, 3); the rest as `ra:59-75`.
6. `SELECT guid, id, position_x, position_y, position_z, spawntimesecsmin, spawntimesecsmax FROM creature WHERE map = 532 AND guid IN (2574504,2574535,2574509,2574705,2574092,2574221,2574250,2574249,2574248,2574251,2574327,2574329,2574331,2574102,2574101,2574080,2574095,2574078,2574153,2574158,2574162,2574160,2574163,2574164)`: the card guids and points (1.1, 1.11); and the distance of 2574329 to Grizikil (lk-trash-grellkin must stand beyond his 190 yd, or the card pulls him: then the card takes the Grellkin farthest from him).
7. `SELECT entry, COUNT(*) FROM creature_loot_template WHERE entry IN (61221,61222,61223,61224,61226,61204) GROUP BY entry` and the bonding of their items (`SELECT DISTINCT i.bonding FROM item_template i JOIN creature_loot_template l ON l.item = i.entry WHERE l.entry IN (...)`): BoP or not (5.1's confirms).
8. `SELECT * FROM map_template WHERE entry = 532` and `SELECT * FROM areatrigger_teleport WHERE id = 5018` (1.2).
9. `SELECT entry, type, data1 FROM gameobject_template WHERE entry IN (2011043,2011044,2020040,2020050)` (O3: their loot ids).
10. The free range 5320101-5320299: `SELECT COUNT(*)` in creature_ai_events (id), creature_ai_scripts (id), generic_scripts (id), conditions (condition_entry), broadcast_text (entry): 0 on both.
11. `SELECT ID FROM npc_text WHERE ID IN (61225, 61226)` (M1, M2: the two texts exist).

## 7. Notes for the first runs, lab questions

- **7.1** Does a creature loaded dead run its EventAI spawn event? lk-blackwald-restart's Apprentices step answers it on w1; the card has no
  `expect_fail` now, a run that shows a living Apprentice is red.
- **7.2** Does the instance_hook_script row fire on w2, where the map has its C++ instance script? lk-blackwald-restart's "no second
  61222 create" answers it. ANSWERED by the lab: the hook row (generic_scripts 6120433, the instance_hook_script row and condition 532007) exists only
  on w1, not on w2, so the check on w2 tests the C++ alone.
- **7.3** Does a rows CAST_SPELL fire from a stunned or feared caster (D11)? Not a card check; a note for the R-builder's review.
- **7.4** Can a grid of a live instance unload (B13)? If yes, the C++ loses a summoned Blackwald for the instance and the rows bring
  him back: then it becomes a module defect (the held guid).
- lk-grizikil pulls every Grellkin within 190 yd (40 spawns of 61195-61197): One under `.god on`; the leash move ends the fight; the
  card does not kill them.
- lk-blackwald-restart needs `Instance.UnloadDelay <= 20000` on its world (w1 and w2); a map that did not unload makes
  its control step, and so the card, cannot judge.
- Every spawn respawns in seven days and the instance resets in five: a card that kills a boss works in its own instance (unbind first).
- Moroes stays friendly (faction 35) until the challenge: no card attacks him first; his fight ends with his death or One's wipe.

## 8. Coverage check (Opus)

### 8.1 Every row to its card

M rows and their card: W2 every card; Q1-Q4 lk-araxxna; Q5-Q8 lk-araxxna-eggs; R1-R6 lk-champion; R7 lk-champion-wipe; B1-B6
lk-blackwald; B7, B8 lk-blackwald-wipe; B10, B11, R8, I1 lk-blackwald-restart; H1-H8 lk-howlfang; Z1-Z7 lk-grizikil; M1-M3
lk-moroes-gate (M1, M2 again in lk-loot by real kills); M4-M9 lk-moroes; M10-M14 lk-moroes-half; M15, M16 lk-moroes-end; T1-T5
lk-trash-shadowbane; T6-T8 lk-trash-grellkin; T9, T10 lk-trash-shattercage; T11-T13 lk-trash-phantoms-guard; T14, T15
lk-trash-phantoms-hall; T16-T18 lk-trash-skitterweb; T19 lk-leaper; L0-L5 lk-loot.

### 8.2 Module defects, rows defects, the rows package

Module defects (a fix on a branch off fork/1181dev; each behaviour change copied into the rows in the same package):
1. The Apprentices are summoned for a champion created dead (an instance loaded after his death): `in:33-41` has no alive check;
   summon them only for a living champion (D8). Low.
2. The Concussion repeats at every update while the kick cannot be cast (`bm:486-491`: the kick timer stays due, 57098 is cast
   triggered each time); cast it only when the kick returned CAST_OK (D14). Low. With the fix the C++ keeps D2's rule (a Concussion
   with every cast kick, landed or not).
3. the director's-cut code is built out and dead: `MOROES_DIRECTORCUT` (`bm:20`), the stage (`h` 7, never set in the live build), the
   "challenge again" and "Gossip error. Please contact to developer." options (`bm:546-556`), the teleport and RestorePhaseOneHealth
   (`bm:140-160`, `bm:186-200`, `bm:497-512`), and `SetFlag(UNIT_NPC_FLAGS, UNIT_NPC_FLAG_NONE)`, a no-op (`bm:127`, `bm:181`):
   remove (D24). Trivial.
4. Grizikil's `frenzy` is declared and never used (`bz:21`). Trivial.
5. `rd:3` carries a task token (AM1); `rd:23` names the split script. Doc.
6. The champion's out-of-combat check returns at once while either Apprentice is gone (`in:1075-1076`: a TEMPSUMMON_DEAD_DESPAWN
   Apprentice is unsummoned when its corpse despawns): from then on the other is neither raised nor made to follow again, and
   neither comes back until the champion is created again. Check each one on its own (D7's rule; R7 copies whichever is ruled). Low.
7. The Darkfang's and the Ambusher's Reset re-cast Stealth only when it is already there (`in:608-609`, `in:813-814`, an inverted
   `HasAura`): dead code, as Reset runs after the auras are gone; the 2 s re-stealth timer is the real one (T5, T17). Remove. Trivial.

Rows defects: D1-D7, D12, D13, D15, D25 (rows wrong); D8 and D14 are the module's (the rows follow
in R10 and R2). Task tokens in comments: `ra:1-15` (EPIC10, R8, AM1, the port notes, G31, the trt script path), `ra:355` (AC7),
`rr:1-3` (the trt script path): the rule is no task names in code. The rows live in the top-level `sql/d6/`, not in the module
(`project_migration_ships_with_module`): move them into `modules/mod-lower-karazhan-halls/sql/` with the package (DECISION 4).

**Rows package `lk-rows`**, ids **5320101-5320299** (free in fork/1181dev `sql/`, `modules/`, `src/`, in trt and in the fork's tc,
cards and rows branches, grep of 2026-11-28; 6.10 confirms per world; under the mediumint cap 16777215), with a restore:
- R1 the leaper at the farthest player (D1): 6120910's step to target 35 (TARGET_T_HOSTILE_FARTHEST) with the player flag, the
  event's check result kept.
- R2 the Concussion with every cast kick (D2, after module defect 2): 6122506 / 6122507's scripts remember the kick's target
  (REMEMBER_UNIT 107) and cast 57098 flags 2 at it (target 31) after the kick, abort on failure; 6122508 removed.
- R3 one kick timer across half (D3): the half event 6122509 carries the running kick wait over with SET_EVENT_TIMER (115): mode 1
  STORE 6122506's remaining ms into a free instance slot, then mode 2 ARM 6122507 from it, so the first kick past half comes when the
  C++ timer would (6122506 is frozen in phase 1, `ceai:2092`; 6122507 keeps its 9-15 s repeat); or accepted (DECISION 3).
- R4 the hatched spiders despawn at the queen's evade (D4): a hatched spider's summoner is its egg (30008, the C++'s DoSpawnCreature
  in the egg's JustDied, `bq:163`; the rows' 3000831-33), gone 2 s after it dies, so the summoner cannot mark it. 3000834 (run on every
  hatched spider) sets object data 0 = 1 (SET_OBJECT_DATA 114); 6122103 runs a 68 over 61206 / 61207 / 61209 within 200 yd to a
  script whose DESPAWN step is guarded by CONDITION_OBJECT_DATA (71) index 0 = 1, so the spawned spiders stay.
- R5 the same at Blackwald's evade (D5): 6122203 over 61192 / 61193 / 61194 / 61211; his helpers are his own summons (6122230-33),
  so either R4's mark (they run 3000834 too) or the summoner (32) under CONDITION_SOURCE_ENTRY (16) 61222 with
  CONDITION_FLAG_SWAP_TARGETS fits; the builder takes the mark, one form for both.
- R6 3000830's delay as 20000 ms with 0x200 | 0x4000 (D6).
- R7 the Apprentices out of combat (D7): an out-of-combat timer on the champion (5 s, then 1 s) with RESPAWN_CREATURE (71) at a dead
  Apprentice, and the Apprentices' reached-home (21) re-issuing the follow of 6120430 / 6120431; like the C++ it does nothing while
  either Apprentice is gone (both remembered, REMEMBER_UNIT 107 / target 31 slots 0 and 1, the script ends on a missing one), unless
  module defect 6 is fixed first.
- R8 6122503 sets the gossip flag at the evade (D12).
- R9 an EVENT_T_MISSING_AURA (27) row on Moroes re-adding 9617 (D13).
- R10 the rows follow module defects 1 and 2 when fixed: 6120410 only for a living champion if 7.1 says it runs for a dead one (D8);
  D14 through R2.
- R11 the comments: strip the task tokens, fix `ra:13-15` once R7 and R1 are in; move the files into the module.
- R12 the clock (D15): every timer row of `ra` gains EFLAG_PRECISE 0x80, and EFLAG_RETRY_KEEP_WAIT 0x8000 where it has 0x08, so a
  refused cast retries at the next update as the C++ does; or accepted within the windows (DECISION 7).
- R13 Alpha Presence at the evade (D25): an evade row (7) on 61191 casting 57078 (flags 34), as 6119111 does at home; CEAI runs the
  evade events after CreatureAI::EnterEvadeMode removed the auras, so the aura stays for the walk home.

Core items: none. Every R form above uses a command, target type, condition, event or flag of the line (`smgr`: 35 with param1 2
SELECT_FLAG_PLAYER, 31 / 107, 32, 71, 114, 115 modes 1 / 2; `Conditions.h`: 16 with CONDITION_FLAG_SWAP_TARGETS, 71; `ceai.h`:
EVENT_T_MISSING_AURA 27, EVENT_T_EVADE 7, EFLAG_PRECISE 0x80, EFLAG_RETRY_KEEP_WAIT 0x8000). No K item.

To the owner: nothing (every D has a row form or a default); the reviewer rules the DECISIONS.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | the yells on no line or a second one; every spell read on a late first line or a count off its range; T19 on no leap (D1 on rows); Q7 / B7 on a summon left standing (D4, D5); Q5 on an early hatch (D6); R7 on an Apprentice left dead or away (D7); B10 on a second Blackwald; R8 on Apprentices at a dead champion (D8); M1 on an option with three slots |
| 2. GM-set vs played | played: the walks, the pulls, One's melee, the gossip clicks, the challenge, the egg kill, the wipes, the loot; GM-set: the hops, the unbind, god mode, `.damage` pushes, `.debug instancedata` for Moroes's gate (lk-loot plays it by real kills), the restart |
| 3. places a player cannot reach | none: every point is a hall floor; Blackwald's point is on the champion's stair (z 76.2) |
| 4. which world | W2 on every card (`.npc aiinfo` on the subject) |
| 5. shortcut kills | `.damage` over the health (JustDied runs as at a real kill); the adds one by one; the champion's Apprentices before him |
| 6. anchored windows | every window hangs on a mark of 5.1, never on the clock alone |
| 7. scaled | none: no `LabScaled` timer in the module or the EventAI |
| 8. what the cards do not see | the E and U rows (section 3); D11's stunned caster (7.3); B13 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ (the map-532 leash branch is silent since B107); on w1 the script-not-found lines are the start's |
| 10. staleness | `depends` as 5.1 |
| 11. Setup does only its subject | one unbind, one hop, the premises, `.god on`; Blackwald's Setup kills the champion (his summon's cited prerequisite); Moroes's sets the four slots (M1's cited prerequisite); the pushes that reach a phase are judged steps |
| 12. the lead's faction | One (Alliance): Darkshire's council in the halls, hostile bosses (4.1) |

## DECISIONS (for the reviewer; the default first)

1. Old cards: default **drop all five** (a14, a14c, a14i3, a14ra, a14rb, with their flat copies) once the lk- cards are green on both
   modes; alternative keep a14ra / a14rb until lk-blackwald-restart is green.
2. D8 / D14 / D24 and module defect 6: default fix the module (defects 1-4, 6, 7) on one branch off fork/1181dev, the rows following
   in lk-rows; alternative only defects 3, 4 and 7 (the three without a behaviour question).
3. D3: default make the rows one timer (R3, SET_EVENT_TIMER STORE / ARM); alternative accept it as equal in effect (the first kick
   past half only).
4. The rows' home: default move `ra` / `rr` into `modules/mod-lower-karazhan-halls/sql/` with lk-rows; alternative leave them in
   `sql/d6/` as Emerald Sanctum's and Upper Karazhan's are.
5. D2: default the rows follow the C++ (R2: a Concussion with every cast kick; the C++ is not proven wrong); alternative rule the
   C++ wrong (a Concussion on a missed kick is odd): module defect 2 widened to "only on a hit", R2 dropped, and M8 stays as it is.
6. "fortold" in Blackwald's death line (`bb:73`, `ra:91`): default keep the text (content, the same on both); alternative fix it on
   both sides in the same package.
7. D15: default give the timer rows EFLAG_PRECISE (R12, as Upper Karazhan's R10 and the gaps checklist's timer layer); alternative
   accept the 500 ms tick, which every window of 5.1 already absorbs.

## Counts

106 mechanic rows: M 84, E 19, U 3.

| Class | Rows |
|---|---|
| M (84) | W2, Q1-Q8, B1-B8, B10, B11, H1-H8, Z1-Z7, M1-M16, R1-R8, I1, T1-T19, L0-L5 |
| E (19) | W1, W3, Q9, B9, B12, Z8, M17, M18, R9, I3, I4, T20, T21, L7, X1, O1-O4 |
| U (3) | B13, M19, I2 |

D: 25:

| Kind | Count | D |
|---|---|---|
| rows wrong | 11 | D1-D7, D12, D13, D15, D25 |
| rows cannot (exactly) | 0 | none |
| module wrong | 3 | D8, D14, D24 |
| equal on both | 11 | D9-D11, D16-D23 |

Cards: 21 new, 0 rewritten, 5 dropped (with 5 flat copies), 0 kept. Parts: 1 (part 1 of 1, Lord Blackwald and the halls: all six
bosses, the champion, the trash, the loot; no core item). Module defects: 7 (low 3, trivial 3, doc 1). Rows package: needed
(`lk-rows`, R1-R13, ids 5320101-5320299; no core item). Open checks: 11, all open for the lab.
