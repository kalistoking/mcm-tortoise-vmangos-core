# Dire Maul (map 429): the audit sheet

Opus 5.5, 2026-11-09 (EPIC10.25). Same structure as `test-cases/Stratholme/SHEET.md` and
`test-cases/The-Black-Morass/SHEET.md`. the owner’s rule of 2026-11-01: a dungeon is covered by its module, every boss,
event, scripted NPC and object; measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows
defect unless the C++ is proven wrong). Row ids (ZV2, CH4, DR7 ...) are cited in the quotes of the cards to be generated;
D-numbers are the parity differences of section 1.9.

It covers the whole module `modules/mod-dire-maul`: 33 registered names from 9 `AddSC` (`ldr:28-36`). East: Zevrim
Thornhoof, Old Ironbark / Ironbark the Redeemed and his door, Tendris Warpwood with the protectors, Alzzin the Wildshaper with
the crumble wall, the corrupt vine, the felvine shards and his minions, Pusillin's chase, the warpwood pods. West: the five
crystals and their rooms (Mana Remnants, Arcane Aberrations), the force field and Immol'thar with his guardians and eyes,
Prince Tortheldrin, Magister Kalendris, the Residual Monstrosities, the Dreadsteed ritual (pedestal, wheel, candle, bell,
waves, Lord Hel'nurath, the Xorothian Dreadsteed) and J'eevee. North (the Tribute run): Guards Mol'dar, Fengus, Slip'kik,
Stomper Kreeg (base), the broken / fixed trap and Knot Thimblejack, Captain Kromcrush and his walk, the Gordok Brutes, Ferra,
King Gordok, Cho'Rush the Observer's three sets, Mizzle the Crafty and the tribute chests. Also the instance's save, load and
data reads.

**Count:** 116 mechanic rows: M 95, E 10, U 11 (every M read by a card; W1, W2 as premises). **Cards: 17** new, built and reviewed
(`REVIEW-cards.md`), the 8 flat cards: 2 stay, 6 retired with their checks carried. **Rows:** the whole module **exists** as rows on fork/1181dev
(`sql/d6/dire_maul_as_rows.sql`, 1731 lines, written by trt `scripts/tier2/dire_maul.py`), for all 33 names; they need the
AC3 / AC7 core tables (`gameobject_spawn_state`, `instance_data_slot`) and B296's TARGET_T_SUMMONER and QUEST_EXPLORED mode 2
(`rows:15`). **D: 31** (open 15, module wrong 5, accepted 10, equal on both 1). **Module defects (DM2): 22 items** (high 1, medium 2, low 15,
trivial 2, doc 2). The high item is DM2 item 1: `inst:527` ASSERTs on any data type of 12 and up (13 excepted), and the core's
`.debug instancedata N` (`Commands.cpp:17908-17933` on 1181dev) reaches it, as does any unguarded type-34 condition on a slot of
12 and up: on a C++ world a read of a rows slot (15-24) aborts the world (`MANGOS_ASSERT` is `WPError` in release too,
`src/shared/Errors.h:59-64`).

Research only: no run, no MySQL, no lab. Live-only facts are open checks in section 6; lab questions in section 7. Sources:

- **C++** = `modules/mod-dire-maul/` on fork/1181dev **d675b7cd9**, read by `git show fork/1181dev:<path>` in
  `<wow>\source\tortoise-wow_AIBot\tortoise-wow`. The module's and the rows' last change is the merge 946f41087 of 2026-11-02.
  This worktree is tc/dm-sheet off fork tc/cards-new-way 5c6c36af4, whose `src` differs. About 5300 lines:
  - `ldr` = `src/mod_dire_maul_loader.cpp` (38): conf `mod-dire-maul.Enable`, default true (`ldr:23`); the lines
    "[mod-dire-maul] Dire Maul's scripts registered from the module" (`ldr:37`) or "... disabled by mod-dire-maul.Enable -- no
    script registered" (`ldr:25`).
  - `h` = `src/dire_maul.h` (189): the data types (`TYPE_CRISTAL_EVENT` 1, `TYPE_IMMOL_THAR` 2, `DATA_TENDRIS_AGGRO` 3,
    `TYPE_BOSS_ZEVRIM` 4, `TYPE_SPEAK_ECORCEFER` 5, `TYPE_GORDOK_TRIBUTE` 6, `TYPE_BROKEN_TRAP` 7, `TYPE_GORDOK_OGRE_SUIT` 8,
    `TYPE_CHORUSH_EQUIPMENT` 9, `TYPE_MOLDAR` 10, `TYPE_ALZZIN` 11, max 12; `DATA_TANNIN_LOOTED` 13,
    `DATA_DREADSTEED_RITUAL_PLAYER` 14) `h:14-31`; the ids `h:33-91`; Kromcrush's and Mizzle's hard-coded gossip lines `h:100-114`.
  - `inst` = `src/instance_dire_maul.cpp` (2530): `OnPlayerEnter` (the fixed trap again) `inst:67-81`; `OnPlayerLeave` (King of
    the Gordok removed) `inst:83-93`; `OnObjectCreate` `inst:95-169`; `OnCreatureDeath` `inst:171-208`; `OnCreatureCreate`
    `inst:210-257`; `SetData` `inst:259-450` (the save `inst:436-448`); `SetData64` (the crystal rooms) `inst:452-487`; `Load`
    `inst:489-520`; `GetData` with its ASSERT `inst:522-529`; `GetChoRushEquipment` `inst:558-567`; `DoSortCristalsEventMobs`
    `inst:569-595`; Mana Remnant `inst:609-667`; Arcane Aberration `inst:675-736`; Residual Monstrosity `inst:745-846`;
    `go_broken_trap` `inst:857-872`; Mizzle `inst:884-963`; Knot `inst:986-1108`; Gordok Brute `inst:1120-1229`; the guards
    `inst:1257-1447`; `go_fixed_trap` `inst:1453-1484`; Kromcrush `inst:1506-1708`; Tortheldrin `inst:1723-1820`; Alzzin and his
    minions `inst:1877-2198`; Ferra `inst:2206-2271`; Kalendris `inst:2287-2392`; `go_warpwood_pod` `inst:2398-2427`; the 17
    registrations `inst:2429-2528`.
  - `gk` = `src/boss_gordok_king.cpp` (527): King Gordok `gk:19-130`, Cho'Rush `gk:167-511`.
  - `im` = `src/boss_immol_thar.cpp` (160); `tw` = `src/boss_tendris_warpwood.cpp` (154); `zv` = `src/boss_zevrim.cpp` (87);
    `ec` = `src/npc_ecorcefer.cpp` (125); `pu` = `src/npc_pusillin.cpp` (213); `je` = `src/npc_j_eevee.cpp` (285) with `npc_j_eevee.h`;
    `dr` = `src/dreadsteed_ritual.cpp` (1017): the pedestal `dr:66-746`, the start event `dr:748-756`, the nodes `dr:758-828`,
    the second part `dr:830-851`, Hel'nurath `dr:853-914`, the Dreadsteed `dr:916-966`.
  - `eq` = `data/sql/world/2026_10_07_00_mod_dire_maul_chorush_equipment.sql`: equipment 12070-12072 (trt B112).
- **Rows** = `rows` = `sql/d6/dire_maul_as_rows.sql` on the same sha; `restore` = `sql/d6/dire_maul_restore.sql` (930). The
  header `rows:1-37` lists what the rows leave out; the AI events `rows:352-542`; the AI scripts `rows:545-888`; generic scripts
  `rows:890-1227`; gameobject scripts `rows:1229-1301`; gossip scripts `rows:1303-1341`; event scripts 8420 / 8428
  `rows:1343-1354`; quest_end 1193 / 5525 / 7429 `rows:1356-1393`; the gossip menus `rows:1394-1655`; spawn states
  `rows:1656-1682`; the slots `rows:1683-1731` (slots 1-11 are the C++ types; 13, 15-24 are rows-only).
- **Base** = `sql/base/tw_world_creature.sql` on the same sha (spawns on map 429 counted: Zevrim, Ironbark, Tendris, Alzzin,
  Immol'thar, Tortheldrin, Ferra, Kalendris, Pusillin, the King, Cho'Rush, Mol'dar, Fengus, Slip'kik, Kromcrush, Kreeg, Knot 1
  each; Ironbark Protector 8; Immol'thar's guardians 11466 16; Mana Remnant 20; Residual Monstrosity 18; Gordok Brute 47;
  Gordok Reaver 13; Pusillin's imps 13276 23; Arcane Aberration 11480, Mizzle 14353, the eye 14396, J'eevee 14500: no static
  spawn, summoned). Cho'Rush 56945 at 835.36 480.86 37.32; the King 128489 at 829.70 481.33 37.40; Kromcrush 56944 at 627.59
  481.72 29.46; Slip'kik 84378; Fengus 84379; Mol'dar 198729; Kreeg 84380.

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes or a chance, **U** unobservable (the
reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

Marks: `a` the pull, `h1`.. the health pushes, `e` an evade, `d` a death, `g` a gossip pick, `s` a use / a quest turn-in, `x`
the instance entry, `k1`.. chain kills, `w1`.. the ritual waves.

## 1. Inventory

### 1.1 Which world, "W", and the instance, "IN"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:25`, `ldr:37` | none (switch) | the world log line | M | n/a | every card's Setup (premise) |
| W2 | the AI name of a scripted unit (EventAI on rows) | names `inst:2433-2525`, `gk:517-522` ... | `ai_name` `rows:38-62` | `.npc aiinfo` on the card's first unit | M | n/a | every card |
| IN1 | the save holds types 1-4, 6-11; type 5 left out | `inst:436-448` | slots 1-11 flags 1, slot 5 flags 4 (`rows:1707-1717`) | none: an instance reload | U | = | none |
| IN2 | a read of a data type of 12 and up (13 excepted) | `inst:527` ASSERT (DM2 item 1) | the generic store answers every slot | `.debug instancedata 21` on rows only (premise W2 = EventAI) | M | D27 | dim-ritual (rows); never on C++ |
| IN3 | `Load` turns IN_PROGRESS into NOT_STARTED | `inst:515-517` | the generic store (AC7) | none: a reload | U | = | none |
| IN4 | the crystal-room death and the ritual start do not reach the ASSERT with the module loaded | `inst:457-482`, `dr:748-756` (returns true: the DB's event 8420 never runs on C++) | 1148360 / 1148060 under 43001 (`rows:403-404`), 8420 under 429102 (`rows:1345`) | the world stays up after a Mana Remnant's death and the ritual's start on a C++ world | M | = | dim-crystals (C++), dim-ritual (C++) |

### 1.2 Zevrim Thornhoof and Old Ironbark, "ZV", "IB"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ZV1 | Intense Pain 22478 on himself at 5-9 s, then 20-26 s | `zv:40`, `zv:49-52` | 1149010 `rows:355` | `start 22478 by 11490` a+4.5..a+9.5 `mn 1` | M | = | dim-zevrim |
| ZV2 | Sacrifice 22651 on a random non-pet at 9-12 s, then 15-18 s | `zv:41`, `zv:57-63` | 1149011 `rows:356` | `start 22651 by 11490` a+8.5..a+12.5 `mn 1` | M | = | dim-zevrim |
| ZV3 | his death: type 4 DONE | `zv:32-35` | 1149012 `rows:357` | `.debug instancedata 4` = 3 at d+2 | M | = | dim-zevrim |
| IB1 | Old Ironbark (11491) has no menu while Zevrim lives | `ec:94-101` | gossip 1424100 only on 14241 | One's click: no door option (the default frame opens, review r324) | M | = | dim-zevrim |
| IB2 | Zevrim dead: he becomes 14241 Ironbark the Redeemed and yells "At last... Freed from his cursed grasp!" (broadcast 9104) | `ec:37-47` (polled) | 1149101 `rows:358` (1 s, cond 429004) | the yell in the Death step `mn 1 mx 1`; the entry from the wire at the pick, `move 14241 walk to` g..g+4 (r336: a click does not move the server selection, so `.npc info` read nothing three times; the wire names him by his live entry) | M | = | dim-zevrim |
| IB3 | the pick "Thank you, Ironbark...": he says 66104, walks to 123.706 -278.828 -55.868; type 5 DONE | `ec:79-91`, `inst:344-354` | gossip_scripts 1424100 `rows:1306-1308` | the say g..g+2; `.debug instancedata 5` = 3 | M | = | dim-zevrim |
| IB4 | at the door 176907 (10 s after the pick): the door opens (state 2), "My strength wanes, mortal. I have done as promised, the way is clear. I now return to whence I came." (broadcast 9100, ends with a period) and he dies | `ec:51-67` | 1149102 at point 1 `rows:359` | the say g+8..g+16; the GO state of 176907; his death | M | = | dim-zevrim |
| IB5 | the inner door 181496 is used at type 5 | `inst:351` | none (no spawn, `rows:24`) | none: no spawn | U | = | none |

### 1.3 Tendris Warpwood, "TW"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TW1 | aggro: every living Ironbark Protector (8) within 1800 yd joins; his yell -1900168 | `tw:64-80` | 1148910 `rows:360` | the yell a..a+2 `mn 1 mx 1`; 8 protectors in combat by a+3 (`.npc near` / wire) | M | = | dim-tendris |
| TW2 | Trample 5-9 s, then 9-14 s | `tw:86`, `tw:104` | 1148911 `rows:361` | `start 5568 by 11489` a+4.5..a+9.5 | M | = | dim-tendris |
| TW3 | Uppercut 22916 2-4 s, then 12-15 s | `tw:87`, `tw:107` | 1148912 `rows:362` | `start 22916` a+1.5..a+4.5 | M | = | dim-tendris |
| TW4 | Grasping Vines 22924 9-12 s, then 17-22 s | `tw:88`, `tw:110` | 1148913 `rows:363` | `start 22924` a+8.5..a+12.5 | M | = | dim-tendris |
| TW5 | under 30 %: Enrage 8269 (again if lost) | `tw:113-114` | 1148914 `rows:364` | GM push to 25 % (h1); `aura 8269` h1..h1+2 | M | = | dim-tendris |
| TW6 | a victim farther than 7 yd is pulled in front of him and Entangled 22994; then 10-15 s | `tw:117-131` (timer 0 at pull) | 1148915 `rows:365` (cond 429005, 10-15 s) | One meets him from 15 yd (a GM step back, then the walk-in): `start 22994` by him or `aura+ player 22994` in the pull (the timer is 0 at the pull and waits for a victim farther than 7 yd, `tw:85`) | M | D6 (the visual) | dim-tendris |
| TW7 | his death: the Ancient Equine Spirit 14566 at the killer, 60 s | `tw:54-62` | 1148916 `rows:366` | `seen 14566` d..d+3 within 5 yd of One | M | = | dim-tendris |
| TW8 | the Mana Fiend visual 25681 of the pull-in | `tw:126` | left out (`rows:18`) | none | E | D6 | none |

### 1.4 Alzzin the Wildshaper, "AL"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AL1 | out of combat he walks between two spots; at the first Dark Channeling 21157, a stay of 10-30 s | `inst:1984-2041` | 1149280-1149283 `rows:507-510` | `start 21157 by 11492` within 50 s of `x` near spot 1; the next move 10-30 s later | M | = | dim-alzzin |
| AL2 | Thorns 22128 on himself, again when it falls, not in a form | `inst:1925`, `inst:2008-2022` | 1149266 / 1149267 `rows:493-494` | `aura 22128` on him before `a` | M | = | dim-alzzin |
| AL3 | every 12-15 s a form change, 50 % each way (normal, wolf 22660, tree 22688) | `inst:1943-1970`, `inst:2071-2077` | 1149260-1149265 `rows:490-492` | `aura 22660` or `22688` a+11.5..a+15.5, three changes by a+48 | M | = | dim-alzzin |
| AL4 | normal: Wither 22662 (2-5 s), Enervate 22661 at a random player | `inst:2084-2099` | 1149268 / 1149269 `rows:495-496` | `start 22662` in a normal stretch | M | = | dim-alzzin |
| AL5 | wolf: Mangle 22689, Vicious Bite 19319 | `inst:2105-2120` | 1149270 / 1149271 `rows:497-498` | `start 22689` or `19319` in a wolf stretch | M | = | dim-alzzin |
| AL6 | tree: Knock Away 10101, Disarm 22691, Wild Regeneration 7948 under 50 % | `inst:2126-2153` | 1149272-1149274 `rows:499-501` | `start 22691` or `10101` in a tree stretch | M | = | dim-alzzin |
| AL7 | under 45 %: type 11 SPECIAL (the crumble wall 177220 opens), call for help, 15 minions 11460 for 20 s | `inst:2046-2055`, `inst:1928-1941`, `inst:412-416` | 1149278 `rows:505`, slot 11 = 4 | GM push to 40 % (h1): `seen 11460` count 15 h1..h1+3; 177220 state 0; `.debug instancedata 11` = 5 (C++) / 4 (rows) | M | D17 (minions' follow) | dim-alzzin |
| AL8 | farther than 40 yd (3D) from his lair: evade | `inst:2058-2066` | 1149275 cond 429093 `rows:502` | One leads him out (walk 45 yd): `e` within 4 s | M | D17 | dim-alzzin |
| AL9 | his death: type 11 DONE, the corrupt vine 179502 opens, the felvine shards 179559 respawn | `inst:175-176`, `inst:417-425` | 1149279 `rows:506` | 179502 state 0 at d+2; `go+ 179559` with the kill GM off (review r324) | M | = | dim-alzzin |
| AL10 | at load with type 11 DONE the wall and the vine stay open | `inst:100-109` | spawn state (`rows:1656-1682`) | none: a reload | U | = | none |

### 1.5 Pusillin and the pods, "PU", "PD"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PU1 | friendly (35), scale 0.5; five menus in a row, each pick a line and a run to the next spot | `pu:26-30`, `pu:84-135` | gossip 1435400-1435404 `rows:1309-1334`, menus `rows:1406-1460` | five picks; after each a say and a move (`.gps` delta > 10 yd) | M | D7 (the npc_texts) | dim-pusillin |
| PU2 | the fifth pick "Prepare to meet your maker.": faction 14, scale 0.7, Spirit of Runn Tum 22735, attack | `pu:133-141` | 1435404 scripts | `start 22735 by 14354` g5..g5+2; `UnitIsEnemy` (B108's target frame) | M | = | dim-pusillin |
| PU3 | five imps 13276 summoned; aggro: the imps within 100 yd join | `pu:142-175`, Aggro | 1435401 `rows:374` | `seen 13276` count 5 g5..g5+3; the imps in combat | M | = | dim-pusillin |
| PU4 | in combat one of Fireball / Fire Blast / Blast Wave by chance | `pu:62-75` | 1435402 `rows:375` (three actions) | one of the three `start` by a+10 | M (chance of which) | = | dim-pusillin |
| PD1 | a warpwood pod's use casts its linked trap's spell on the user, the pod spent | `inst:2398-2427` | gameobject_scripts (`rows:1229-1301`) | One uses the pod 325546 (179526): `aura+ player 22800` (Root, trap 179527) | M | = | dim-zevrim (the pods stand in the East wing) |

### 1.6 The crystals, Immol'thar, Tortheldrin, "CR", "IM", "TO"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CR1 | the first death of a Mana Remnant / Aberration sorts the living ones within 20 yd of each crystal; type 1 IN_PROGRESS | `inst:457-458`, `inst:569-595` | slots 16-20 (`rows:1724-1728`) | `.debug instancedata 1` = 1 after k1 (C++) | M | D26 | dim-crystals |
| CR2 | a room emptied: its crystal (177257-177259, 179504-179505) is used | `inst:460-480` | 1148360 / 1148060 `rows:403-404` | the crystal GO state after the room's last kill | M | = | dim-crystals |
| CR3 | all five: type 1 DONE, the force field 179503 and the vortex 179506 open, Immol'thar selectable, his guardians within 100 yd hostile (100) and on him, one yells 9364 | `inst:263-308` | generic 4295002 `rows:928-929` (cond 429045) | 179503 state 0; Immol'thar's flag; the yell `mn 1 mx 1` | M | = | dim-crystals |
| CR4 | a room whose mobs stood farther than 20 yd from its rune is empty at the sort: its crystal turns at once | `inst:584` | per-room slots | none: spawn geometry | U | D26 | none (6.1) |
| CR5 | the closed force field stops a plain player | base GO | base GO | b53 (retired 2026-11-09, owner) | M | = | none |
| CR6 | Arcane Aberration: Arcane Bolt 0-0.4 s then 2.4-3.8 s; Mana Burn at 5 % once; arcane immune | `inst:687-729` | 1148061 / 1148062 `rows:410-411` | `start 15979` a..a+1; GM push to 4 %: `start 22936` | U | = | none: no spawn (base) and no summon in the module or the rows |
| CR7 | Mana Remnant: Blink 14514 12-23 s, Chain Lightning 15659 2-6 s, both 6 s; arcane immune | `inst:621-660` | 1148361 / 1148362 `rows:408-409` | `start 15659` a+1.5..a+6.5 | M | = | dim-crystals |
| IM1 | before type 1 DONE he is not selectable | `inst:214-218` | 1149660 cond 349003 `rows:405` | `UnitCanAttack` false before CR3 | M | = | dim-immolthar |
| IM2 | Trample 5-9 s, Infected Bite 16128 2-4 s | `im:59-60`, `im:100-104` | 1149610 / 1149611 `rows:367-368` | the two `start` in their windows | M | = | dim-immolthar |
| IM3 | an Eye of Immol'thar 14396 at 7-12 s, then 15-22 s, on his victim | `im:106-118` | 1149612 `rows:369` | `seen 14396` a+6.5..a+12.5 | M | D6 | dim-immolthar |
| IM4 | at 10-14 s a random target is ported in front of him, threat wiped | `im:120-132` | 1149613 `rows:370` | Two (group) ported: `.gps` jump; threat read `.list threat` | M | = | dim-immolthar |
| IM5 | Enrage 8269 at 50 s | `im:134-138` | 1149614 `rows:371` | `aura 8269` a+49..a+52 | M | = | dim-immolthar |
| IM6 | evade: the eyes go by their own 5 s out-of-combat despawn (`im:108-113` TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT 5000; the evade's RemoveGuardians clears only guardian pets, Unit.cpp:5622-5633, so it is dead code for the eyes on both modes, r336); 5 s with no target: evade and full health | `im:67-72`, `im:85-95`, `im:108-113` | 1149615 command 56 `rows:372` (the same no-op), 1149612 command 10 14396 5000 ms `rows:369`; the 5 s reset left out (`rows:17`) | One a GM (e): `gone 14396` e+3..e+12 (r336: +7.0 s on both) | M (eyes gone); the 5 s reset U | D5 | dim-immolthar |
| IM7 | his death: type 2 DONE; Tortheldrin yells 9407, becomes attackable (faction 14 until respawn) | `im:50-54`, `inst:178-181`, `inst:311-327` | 1149616 / 1149661 `rows:373`, `rows:406` | the yell d..d+3; `UnitCanAttack` Tortheldrin true; slot 2 = 3 | M | = | dim-immolthar |
| TO1 | Thrash 8876 on himself at reset | `inst:1745-1746` | 1148661 / 1148662 `rows:472-473` | `aura 8876` before `a` | M | = | dim-tortheldrin |
| TO2 | Summon 22995 on his victim 0-3 s, then 13-20 s | `inst:1742`, `inst:1755-1761` | 1148663 `rows:474` | `start 22995` a..a+3.5 | M | = | dim-tortheldrin |
| TO3 | Whirlwind 15589 at 14-22 s when a melee is within 7 yd | `inst:1764-1784` | 1148664 cond 429091 `rows:475` | `start 15589` a+13.5..a+22.5 | M | = | dim-tortheldrin |
| TO4 | Arcane Blast 22920 at 15-20 s, then a threat reset | `inst:1787-1796` | 1148665 `rows:476` | `start 22920`; One's threat back down (One alone on his list) | M | = | dim-tortheldrin |
| TO5 | Counterspell 20537 on a random casting mana user | `inst:1799-1811` | 1148666 `rows:477` (on any target) | none: E since r325 (Mago, a bot Mage, never cast at the Prince in r322-r325: no casting target, so no Counterspell; a bot's casting is not the card's to control) | E | D16 | none (eyes) |
| TO6 | at load with type 2 DONE he is attackable | none: `inst:219-221` keeps the guid only | 1148660 cond 3704 `rows:407` | none: a reload | U | D26 | none (DM2 item 2) |

### 1.7 The Dreadsteed ritual and J'eevee, "DR", "JE"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DR1 | event 8420 at the pedestal starts it once (phase 0 only); the ritual player kept | `dr:120-145`, `dr:748-756` | event_scripts 8420 `rows:1345-1351` (slot 21) | J'eevee's yell `mn 1 mx 1`; a second start refused | M | D19 | dim-ritual |
| JE1 | J'eevee: "Ah freedom!", walks to three spots placing the bell, wheel, candle, back, thanks the player, teleports | `je:60-123` | 1450060-1450068 `rows:517-525` | the four says in order; three GOs `seen` | M | D1-D4 (J'eevee) | b296j (kept), dim-ritual |
| DR2 | the nodes: used, each goes up and its aura comes | `dr:758-813` | gameobject_scripts, slots 22-24 | not read: which node breaks is chance and a use of an up node stops the run (r322, review r324) | E | = | dim-ritual (not read) |
| DR3 | the first node breaks 15-30 s into the waves (C++ `dr:84` urand; rows 16, 22 or 29 s, 4295067-4295069), the later ones 35-45 s apart, then 41 s or 70 s by chance and a 390 s tracker | `dr:85`, `dr:663-689` | generic 4295039-4295046 `rows:1015-1070` (no tracker) | the first break 15-30 s after the waves begin (the plan's 35-45 s was the later breaks' pace) | M | D21 | dim-ritual |
| DR4 | the waves: imps 14482 and Dread Guards 14483, 18 per ring | `dr:425-560` | generic 4295030 `rows:1158-1215` | `seen 14482` count by w1+3 | M | = | dim-ritual |
| DR5 | the first ring is 63 yd from the pedestal | `dr:438-441` (the coordinates accumulate: DM2 item 9) | a true ring (`rows:29`) | `.gps` of three imps of w1: 60-66 yd from the pedestal | M | D20 | dim-ritual |
| DR6 | nobody mends: the ritual fails, everything goes | `dr` fail path | `rows:30-34` | the GOs gone; slot 21 = 0 | M | D23 | dim-ritual |
| DR7 | event 8428 (the item at the circle): the second part, the circle gone, Xorothian Dreadsteed 14502 and Lord Hel'nurath 14506 | `dr:830-851` | event_scripts 8428 `rows:1352-1353` | `seen 14502`, `seen 14506` | E | = | none: event 8428 comes from spell 23152 and the C++ acts on it only in pedestal phase 3 (`dr:156-158`), which only the whole run with every node mended reaches (DR11's class); dim-ritual-second summons the two units for DR8, DR9 |
| DR8 | the Dreadsteed: Berserker Charge 16636 8 s, Flame Buffet 22713 10 s | `dr:916-966` | 1450260 / 1450261 `rows:515-516` | the two `start` | M | = | dim-ritual-second |
| DR9 | Hel'nurath: Shadow Word: Pain 28 s, Veil of Shadow 16 s, Sleep 21 s, Knock Away 20 s | `dr:853-914` | 1450660-1450663 `rows:511-514` | the four `start` in windows | M | = | dim-ritual-second |
| DR10 | the node auras go to the ritual player (C++) / the nearest player within 100 yd (rows) | `dr` NodeUpped | `rows:28` | Two nearer than One: whose aura | E | D19 | none: the receiver differs by design (D19, accepted), and the read needs an aura line the bell's 23117 never writes (no duration) while which node breaks is chance |
| DR11 | a restart before the old timeline ran out meets its old steps | n/a | `rows:31-32` | none: an 8-minute wait | E | D22 | none |
| DR12 | the nodes, runes and flames stay a day at most on rows | until a fail | RESPAWN_GO 86400 `rows:1143-1151` | none: a day | U | D23 | none |

### 1.8 Gordok: the guards, the trap, Kromcrush, the Brutes, Ferra, the King, Cho'Rush, Mizzle

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GD1 | a guard's menu: Mol'dar / Fengus / Slip'kik give Moxie 22818 / Ferocity 22817 / Savvy 22820 | `inst:1395-1442` | gossip 1432600 / 1432100 / 1432300 | the pick: the aura on One | M | = | dim-guards |
| GD2 | Shield Charge 15749 at 0.5 s, then 12-16 s, at the farthest player | `inst:1278`, `inst:1325-1335` | 1432x60 `rows:415`, `:423`, `:431` (the victim) no clause since r336 (dropped): the pull's melee hold walks One in under 8 yd before the 0.5 s first try (Shield Charge's range is 8-25 yd, SpellRange 95, refused in melee), red three times on that cause (r325, r334, r336); rows = C++ by source (500 ms until it takes, T_HOSTILE_FARTHEST, SEL_PLAYER, SEL_IN_LOS, 8-25 yd) | U (victim E) | D13 | none (section 3; dim-guards keeps the 20 yd stand-off, no GD2 clause) |
| GD3 | Shield Bash 11972 8-15 s, on a casting victim | `inst:1281`, `inst:1338-1347` | 1432x61 / 1432x66 / 1432x67 `rows:416`, `:421-422` | One casts Slam (learned in the Setup, a 1.5 s cast) from a+15.5: `start 11972` | M | = | dim-guards |
| GD4 | Strike 14516 10-20 s; Knock Away 10101 20-30 s, the victim's threat halved | `inst:1279-1280`, `inst:1297-1301`, `:1350-1365` | 1432x62-1432x64 | `start 14516`, `start 10101` | M | = | dim-guards |
| GD5 | under 50 %: Enrage 8269, the emote -1900040, call for help 50 yd | `inst:1368-1374` | 1432x65 `rows:420` | GM push to 45 %: aura + emote | M | = | dim-guards |
| GD6 | a guard's death before the tribute: the count down, type 6 IN_PROGRESS; Mol'dar: type 10 DONE | `inst:182-193`, `inst:356-363` | 1432x68 `rows:440-450`, 1432670 `rows:452` (slot 15) | slot 6 = 4 (both modes: C++ SPECIAL, the rows write 4 since dim-rows, D31); slot 15 +1 (rows) | M | D31 | dim-tribute |
| GD7 | a guard dead after the tribute: line 66103, no loot | `inst:1287-1295`, `inst:1569-1577` | 1432x69 `rows:441` ... (the loot recipient left, `rows:23`) | the say; no loot on the corpse: its Dynamic Flags without LOOTABLE 1 (`.npc info`; a player's click on a lootless corpse stops the run, r327) (both modes since dim-rows) | M | D12 | dim-tribute |
| TR1 | quest 1193 "A Broken Trap": type 7 DONE, the fixed trap 179512 in its place | `inst:857-872` | quest_end 1193 `rows:1359-1360` | `seen` 179512 at s+2; slot 7 = 3 | M | = | dim-trap |
| TR2 | Slip'kik within 2 yd of the fixed trap: out of combat, immune, Ice Lock 22856, the trap gone | `inst:1462-1478` | 1432371 / 1432372 `rows:463-464` | Slip'kik's own patrol over it, One a still GM: `aura+ 14323 22856`; Ice Lock once (`spell 22856 by 14323 hit` 1x); the trap gone (`go- 179512`, no second `go+`) -- r325 w1: 238 Ice Locks, the trap kept (command 81), fixed by r325-rows-fix (command 41); out of combat and immune not read | M | = | dim-trap |
| TR3 | Slip'kik's combat-bug watch 3 s after his Shield Charge | `inst:1305-1319`, `:1330-1331` | 1432368 `rows:439` (on landing) | none: a charge through the trap | E | D24 | none |
| TR4 | at the entry with type 7 DONE the fixed trap again (12 h) | `inst:72-80` | none (a rows GO state) | none: a reload | U | = | none |
| TR5 | Knot: quest 5525 / 7429: his chain 179511 gone, no talk, he walks out (13 points) and despawns | `inst:1089-1107`, `inst:998-1045` | quest_end 5525 / 7429 `rows:1361-1393` | the chain gone at s+2; Knot's walk; gone by s+60 | M | = | dim-trap |
| TR6 | Knot's menu: "Please teach me..." after 5518 with Leatherworking / Tailoring 275 | `inst:1053-1086` | conditions 429084-429090 `rows:113-119` | the option shown / not shown; 5518 turned in at Knot as a player, `.quest status` `Rewarded: Yes` (review r324) | M | = | dim-trap |
| KR1 | Kromcrush's two picks before the tribute: type 8 DONE, his line, Enrage, unselectable, a walk of five legs to 383.887 258.610 11.440, his second line; only with the Gordok Ogre Suit (D28): the card's step "No suit" reads `n1 opt=0` for a King holder | `inst:1530-1567`, `inst:1675-1703` | gossip 1432500 / 1432511 `rows:1524-1554`, generic 4295007, 1432562 `rows:453` | slot 8 = 3; the lines; `.gps` at the end within 5 yd | M | = | dim-kromcrush |
| KR2 | after an evade with type 8 DONE: only the fifth leg | `inst:1579-1588` | 1432568 `rows:459` | `e` then `.gps` at the end, no second walk | M | = | dim-kromcrush |
| KR3 | in a fight: Mortal Cleave 22859 7-13 s, Intimidating Shout 19134 10 s, Retaliation 22857 under 25 % | `inst:1524-1525`, `:1619-1642` | 1432563-1432566 `rows:454-457` | the `start` lines; GM push to 20 % | M | = | dim-kromcrush |
| KR4 | under 50 %: his call, two Reavers 11450 by where he stands, on a random target | `inst:1596-1611`, `:1645-1650` | 1432567 `rows:458` | the roar at his walk's end (dim-kromcrush); `seen 11450` and their `attack start` count 2 at his spawn, the gate 6 yd off (dim-kromcrush-reavers; at the walk's end the far gate is about 250 yd off and they never arrive, r327 / r329) | M | = | dim-kromcrush, dim-kromcrush-reavers |
| KR5 | after the tribute: the pick gives his quest | `inst:1691-1694` | 14325120 `rows:1336` | the quest frame | M | = | dim-tribute |
| BR1 | Gordok Brute: aggro line by chance (60 %); Bruising Blow above 30 %; Pummel a caster; Uppercut | `inst:1146-1220` | 1144160-1144166 `rows:465-469` | the `start` lines (Uppercut, Bruising Blow); One's Slam from a+5.5: Pummel `start 15615`; the line recorded | M (line E) | = | dim-brute |
| BR2 | under 30 %: the club away (emote), Enrage 15716, then Backhand 6253 | `inst:1192-1211` | 1144167 `rows:470` | GM push to 25 %: the emote, aura, `start 6253` | M | = | dim-brute |
| BR3 | evade: his club back | `inst:1136-1138` | 1144168 `rows:471` | the equipment read after `e` | E | = | none (eyes) |
| FE1 | Ferra: aggro at 80 yd in sight (not from 10 yd below); no call for assistance; Charge 22911 0 s then 6-10 s; Maul 17156 | `inst:2219-2264` | 1430860-1430862 `rows:478-480` | One meets her from 15 yd (Charge's range is 8-25 yd): `start 22911` a..a+1.5; Maul `start 17156` in 5-11 s | M | D15 | dim-brute |
| KA1 | Kalendris: SW:P, Mind Flay, Mind Blast, Shadowform under 50 % | `inst:2306-2385` | 1148760-1148768 `rows:481-489` | the `start` lines in windows | M | D18 | dim-west-trash |
| KA2 | Kalendris: Dominate Mind on the second on threat | `inst:2306-2385` | 1148760-1148768 `rows:481-489` | none: E since r325 (a grouped bot beside the subject was in the fight before the pull or died, r322-r325; a second player on threat is not reachable by the card as a player) | E | D18 | none (eyes) |
| RM1 | Residual Monstrosity: Arcane Bolt, Arcane Blast; death: Summon Manabursts 22939; formation speed | `inst:757-841` | 1148460-1148462 `rows:412-414` (speed left out) | 4 × `seen 14397` at d (a triggered 22939 sends no spell start) | M; the speed E | D14 | dim-west-trash |
| KG1 | King Gordok: aggro line -1900045 | `gk:50-53` | 1150110 `rows:376` | the yell a..a+2 | M | = | dim-king |
| KG2 | Sunder 15572 4-8 s, then 5-15 s, 15-25 s on five stacks; Mortal Strike 15-25 s; War Stomp 7-8 s | `gk:41-106` | 1150111-1150114 `rows:377-380` | the `start` lines in windows | M | D11 | dim-king |
| KG5 | Berserker Charge 22886 9-12 s at the second on threat | `gk:41-106` | 1150111-1150114 `rows:377-380` | none: E since r325 (Two summoned beside the King died or was in the fight before the pull, r322-r325) | E | D11 | none (eyes) |
| KG3 | every 2.5 s Cho'Rush, if alive and idle, joins | `gk:112-121` | 1150115 `rows:381`, `:587` | Cho'Rush in combat by a+3 | M | = | dim-king |
| KG4 | his death: Mizzle 14353 summoned at 693.44 480.81 28.18; Cho'Rush friendly, 9472 after 5 s | `inst:194-206` | 1150160 `rows:460` | `seen 14353` d..d+2; the say d+4.5..d+6 | M | = | dim-king |
| CH1 | Cho'Rush's set: drawn once per instance, `urand(1,3)` | `inst:558-566` (`inst:563`), read in `gk:190-213` | 1432402 `rows:383`, scripts `rows:589-592`, generic 1432451-1432453 `rows:903-908`, weights 33 / 33 / 34 | `.debug instancedata 9` after his spawn: 1, 2 or 3 | M | D27 | dim-chorush |
| CH2 | the set forced: `.debug instancedata 9 N` then a fresh Cho'Rush (C++ reads it at Reset; rows at spawn, conds 229241-229243 `rows:151-153`) | `inst:406-408`, `Commands.cpp:17926` | slot 9 | the casts of set N | M | = | dim-chorush |
| CH3 | the mage: Fireball 17290, Bloodlust 16170 on himself or the King within 30 yd, Arcane Explosion 13745 and Frost Nova 15331 with a melee within 8 yd | `gk:256-347` | 1432410-1432417 `rows:387-393` | the `start` lines, set 1 | M | = | dim-chorush |
| CH4 | the shaman: Lightning Bolt 15234, Chain Lightning 15305, Earthgrab Totem 8376 (melee within 6 yd), Healing Wave 15982 | `gk:350-426` | 1432418-1432421 `rows:394-397` | the `start` lines, set 2 | M | D8 | dim-chorush |
| CH5 | the priest: Mind Blast 17194, Heal 22883, Power Word: Shield 17139, Psychic Scream 22884 (melee within 8 yd) | `gk:429-506` | 1432422-1432426 `rows:398-402` | the `start` lines, set 3 | M | D8 | dim-chorush |
| CH6 | range and melee: he stands at range, closes in out of sight, under 5 % mana, or within 5 yd | `gk:325-345` ... | 1432403-1432405 `rows:384-386` (3D) | One at 20 yd: no move; at 40 yd: he closes | M | D9 | dim-chorush |
| CH7 | his weapon by set (12070-12072) | `gk:203-210`, `eq` | none (`rows:20-21`) | the equipment read | E | D10 | none (eyes; DECISIONS) |
| CH8 | every 2.5 s the King joins Cho'Rush's fight | `gk:240-249` | 1432401 `rows:382`, `:588` | the King in combat by a+3 | M | = | dim-chorush |
| CH9 | at spawn with type 6 DONE: friendly, sitting | `inst:247-254` | 1432462 `rows:451` | none: a reload | U | = | none |
| MZ1 | Mizzle: his first line, home to 816.30 481.80 37.30, the second line, the gossip flag | `inst:884-908` | 1435360 / 1435361 `rows:461-462` | the two says; the gossip flag after home | M | = | dim-king |
| MZ2 | picks 1-2: King of the Gordok 22799 on the player (not in combat) | `inst:921-962` | gossip 1435300 ... | `aura 22799` on One | M | = | dim-tribute |
| MZ3 | picks 3-4 with 22799: type 6 DONE, the tribute chest by the living guards (0-6) | `inst:364-396`, `:950-957` | generic 4295011 `rows:954` and on | the chest id (`go+ <entry> state`): six dead = 179564 or 300400-300405 by count | M | = | dim-tribute |
| MZ4 | the tribute once: a second pick shows nothing | `inst:366-367` | 229237 `rows:161` | no second chest | M | = | dim-tribute |
| MZ5 | leaving the instance removes 22799 | `inst:88` | map_player_script? (none found) | `aura 22799` gone after the port out | M | D25 | dim-tribute |
| MZ6 | Stomper Kreeg's death counts as a guard's | base world rule 1432206 (6 = SPECIAL) | 1432260 `rows:450` | slot 15 / chest after Kreeg | M | D25 | dim-tribute |
| MZ7 | a guard count across a reload | `inst:36` not saved (DM2 item 3) | slot 15 kept | none: a reload | U | D26 | none |

### 1.9 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1-D4 | J'eevee's waits, step delays, pauses, her last move | `je` | `rows:12-14` | **open** (A25, none accepted) | none (b296j retired 2026-11-09, owner) |
| D5 | Immol'thar's 5 s no-target reset with a full heal | `im:85-95` | left out `rows:17` | open | none (U) |
| D6 | the Mana Fiend visual 25681 of Immol'thar's eye / port and Tendris's pull | `im:115`, `im:129`, `tw:126` | left out `rows:18` | accepted (a visual) | E |
| D7 | Pusillin's menus | sends npc_texts 14354-14358 (`pu:90-106`), which the world lacks | his own 6877-6881 `rows:19` | **module wrong, low** (DM2 item 11); fixed on 1181dev by fix/dm2 4a47520ac (the worlds get it after the lab’s build) | dim-pusillin PU1 (text read): green on C++ after the fix |
| D8 | Cho'Rush's heals | a friend missing 15000 health (`gk:375`, `gk:435`) | a friend missing 40 % `rows:20` | accepted | CH4, CH5 (the self-heal under 50 % reads the same) |
| D9 | Cho'Rush's range | 2D | 3D `rows:20` | accepted (flat floor) | CH6 |
| D10 | Cho'Rush's weapon by set | 12070-12072 since `eq` (B112) | not loaded `rows:20-21` | **open** (the rows header predates `eq`) | E (DECISIONS 1) |
| D11 | the King's Sunder on five stacks | 15-25 s `gk:69-70` | 15-25 s at five stacks since dim-rows (1150111 p1) | closed by dim-rows | KG2: green on both modes (dim-king's Stacks step, no `expect_fail`) |
| D12 | the loot recipient cleared after the tribute | `inst:1293`, `:1575` | no loot left after the tribute since dim-rows | closed by dim-rows | GD7: green on both modes (dim-tribute's Loot step, no `expect_fail`) |
| D13 | Shield Charge at the farthest player | `inst:1327` | the victim `rows:24`; dim-rows picks the farthest in 8-25 yd, none charges when the farthest is beyond 25 yd | open (follow-up D13b: the beyond-25-yd case) | GD2 with One alone is green; Two farther stays E |
| D14 | the Monstrosities' formation speed | `inst:769-807` | left out `rows:24` | accepted | E |
| D15 | Ferra's no-call-for-assistance and z guard | `inst:2224`, `:2235` | left out `rows:25` | accepted (the guard is wrong anyway, DM2 item 7) | none |
| D16 | Tortheldrin's Counterspell only on a casting target | `inst:1801-1806` | a casting target only since dim-rows | closed by dim-rows | TO5 |
| D17 | Alzzin's minions follow him; 30 yd sight aggro; his evade by 3D distance | `inst:2168-2187`, `:2060` | the lair distance `rows:26-27` | accepted | AL7, AL8 |
| D18 | Kalendris's melee / range intent | `m_bInMeele` never set (DM2 item 6) | a definite rule | **module wrong, low**; fixed on 1181dev by fix/dm2 4a47520ac | KA1: green on C++ after the fix |
| D19 | the node auras' receiver | the ritual player | the nearest within 100 yd `rows:28` | accepted | DR10 |
| D20 | the first wave's ring | accumulating offsets (`dr:440-441`) | a true 63 yd ring `rows:29` | **module wrong, low** (DM2 item 9); fixed on 1181dev by fix/dm2 4a47520ac | DR5: green on C++ after the fix |
| D21 | the nodes' breaking | with a 390 s tracker `dr:85`, `dr:676-689` | without `rows:30-31` | accepted | DR3 |
| D22 | a restart within 8 minutes | n/a | meets the old timeline `rows:31-32` | open | none (E) |
| D23 | the ritual objects' life | until a fail | a day at most `rows:33-34` | accepted | none (U) |
| D24 | Slip'kik's combat-bug watch | from the cast `inst:1330` | from the landing `rows:35` | accepted | none (E) |
| D25 | Kreeg on a rows map; 22799 at leaving | world rule 1432206 needs the C++ instance; `inst:88` | counts as a guard (`rows:35-37`); no leave rule found | open (MZ5 to read) | MZ5, MZ6 |
| D26 | reload state: the crystals and force field, Tortheldrin, the guard count | not restored (DM2 items 2, 3) | slots and spawn states persist | **module wrong, medium / low** | none (U) |
| D27 | a data read of 12 and up; Cho'Rush's set saved | ASSERT `inst:527`; type 9 saved only when it is 3 (= DONE, `inst:436`) | answered; slot 9 flags 1 | **module wrong, high / low** (DM2 items 1, 4) | IN2 (rows), CH1 |
| D28 | Kromcrush and the Ogre Suit | HasAura(22736, effect 0) guards the walk's option and `goToFengus()` (DM2b `fix/dm2b-kromcrush-suit`) | gossip options (1432500, 0) under 429061 and (1432511, 0) under 429060 (d6-wip dim-rows-2) | Kromcrush's picks are offered and he walks only for a player with the Gordok Ogre Suit aura 22736 (effect 0). This is our own implementation by the owner’s decision, after the wiki's retail description; it is not a copy of any core (vmangos has no such check). Without the suit he is hostile by data (faction 1374 / 829) and cannot be talked to. A King of the Gordok holder sees his text with no option; so does a GM on C++. On rows a GM with `.gm on` sees the option marked "(GM on)" and can send him (the core's GM condition skip, `Player.cpp:14076-14079`), lab only; the No suit step plays with `.gm off` | KR1 |
| D29 | door 176907 (Ironbark's door): its open state over a reload | kept by the C++ (`ec:51-67`, `inst:344-354`) | kept since dim-rows (slot 5 flags 1 and the spawn state of guid 363231) | closed by dim-rows | none: dim-zevrim has no reload (`.instance unload` is a lab command); a lab read is open |
| D30 | the Conservatory door when Ironbark's path fails | a 30 s fallback opens it (`ec:58`, DM2 item 15) | a 30 s fallback since dim-rows (gossip 1424100 p3-p6); the rows' arrival is the point-1 inform | fixed in part by dim-rows (the C++ reads "within 10 yd" from 10 s on; they agree unless his path ends short) | none (no card clause beyond what ZV / IB already read) |
| D31 | GD6: slot 6 after a guard dies | reads 4 (SPECIAL); the C++ intent looks like 1 (`inst:182-193`, `inst:356-363`) | 4 since dim-rows (`rows:440-450`) | closed by dim-rows | GD6: slot 6 = 4 on both modes |

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| b53 (`Immolthar`, 105 lines, 2 steps) | the closed force field stops a plain player | yes (CR5): a walk, no GM | **retired 2026-11-09 (owner)** |
| b108 (`Pusillin`, 110, 1 step) | Pusillin's five picks and his target frame red (B108) | yes for PU1, PU2 | **retired**: its frame check goes to dim-pusillin PU2 |
| a26 (`_dungeon`, 598, 9 steps, i2) | crystals and Immol'thar; the tribute slots; Kromcrush after an evade; the guards' timers; Mizzle and Kreeg; Alzzin's channel; the ritual to the end; two module steps (no double yells; no ASSERT) | partly: GM chains past doors, one card for six subjects | **retired**: split into dim-crystals, dim-immolthar, dim-tribute, dim-kromcrush, dim-guards, dim-alzzin, dim-ritual; the ASSERT step to IN4 |
| a26c (`_dungeon`, 555, 7, C++) | the same on C++ | the same | **retired** (the C++ twin is each new card's C++ run) |
| a26i3 (`_dungeon`, 543, 7, rows on i3) | a26's steps 1-7 without the module | the same | **retired** |
| a26r (`_dungeon`, 371, 7) | the same, rows | the same | **retired** |
| ar05 (`_dungeon`, 591, 7) | Pusillin; Ironbark; the ritual; Kromcrush; the Brute; Knot; Cho'Rush and Mizzle | partly | **retired**: to dim-pusillin, dim-zevrim, dim-ritual, dim-kromcrush, dim-brute, dim-trap, dim-chorush, dim-king |
| b296j (`_events`, 147, 2) | J'eevee with the module off (B296 D1-D4) | yes for JE1 | **retired 2026-11-09 (owner)** (the open J'eevee D1-D4 lose their card) |

## 3. Gap classes (every E and U line)

- **E** (8): TW8 (the 25681 visual, D6), TR3 (a charge through the trap, D24), BR3 (the club, eyes), CH7 (the weapon, D10),
  DR11 (an 8-minute restart, D22), DR2 (which node breaks is chance; a use of an up node stops the run, review r324), DR7 (event 8428 acts only in pedestal phase 3, which only the whole mended run reaches: DR11's
  class), DR10 (the receiver differs by design, D19, and the bell's aura 23117 writes no aura line while which node breaks is
  chance). Partly E inside M rows: PU4 (which spell, a chance), BR1 (the 60 % line), RM1 (the formation speed, D14); inside the U row GD2, GD2's
  victim (D13: the read needs a second player held 8-25 yd from the guard and farther than One; trt cannot place a bot, and a
  missing charge on rows could not be told from a bot out of range).
- **U** (12): IN1, IN3, AL10, TO6, TR4, CH9, MZ7 (an instance reload), IB5 and CR6 (no spawn in base, no summon in the module or
  the rows), CR4 (spawn geometry, 6.1), DR12 (a day), GD2 (r336: the 8-25 yd gate of Shield Charge is shut while One is held in
  melee; the hold walks him under 8 yd before the 0.5 s first try, three reds on that cause; rows = C++ by source). IM6's 5 s no-target reset is U as well (D5).

## 4. Party spec

One is a Warrior, level 60, god mode and `.modify hp 500000` (sets max: on One only, never a boss). Where a check needs a casting
victim (GD3, BR1 Pummel) One learns Slam 11605 in the Setup and casts it (a Warrior's own 1.5 s cast). Since r325 no Dire Maul card
brings a bot: the second-on-threat mechanics (KG5 Berserker Charge, KA2 Dominate Mind) and TO5 Counterspell on a casting mana user
are E rows (a bot beside the subject fought before the pull, died, or never cast, r322-r325).

## 5. Card plan (17 cards)

| Card | Folder | Steps | Measures | Est |
|---|---|---|---|---|
| dim-zevrim | `_dungeon` | Setup; NoMenu; Pull; Death; Redeemed; PickDoor; Pod | W1, W2, ZV1-ZV3, IB1-IB4, PD1 | 270 s |
| dim-tendris | `_dungeon` | Setup; Pull (from 15 yd: the pull-in); Enrage; Death | TW1-TW7 | 300 s |
| dim-alzzin | `_dungeon` | Setup; Channel; Pull; Minions; Lead; Death | AL1-AL9 | 450 s |
| dim-pusillin | `Pusillin` | Setup; Picks 1-5; Death | PU1-PU4 | 300 s |
| dim-crystals | `Immolthar` | Setup; Pull; Rooms 1-5 (the last of each played); Field | IN4, CR1-CR3, CR7 | 480 s |
| dim-immolthar | `Immolthar` | Setup; NotSelectable; Free; Pull; Evade; Death | IM1-IM7 | 420 s |
| dim-tortheldrin | `_dungeon` | Setup; Wake (IM7 by GM kill, said); Pull; Death | TO1-TO4 | 330 s |
| dim-west-trash | `_dungeon` | Setup; Pull; Shadowform; Death; Monstrosity | KA1, RM1 | 280 s |
| dim-ritual | `_events` | Setup; Start; Ring; Objects; Break; Mend; Fail | IN2 (rows), IN4 (C++), DR1-DR6, JE1 | 480 s |
| dim-ritual-second | `_events` | Setup; Pull and Death (Hel'nurath); Pull and Death (the Dreadsteed) | DR8, DR9 | 300 s |
| dim-guards | `_dungeon` | Setup (Slam learned); Menus 1-3; Pull (from 20 yd, Slam); Enrage | GD1, GD3-GD5 (GD2 dropped, r336) | 320 s |
| dim-trap | `_events` | Setup; Menu; MenuShown; Trap (1193 and the lock); Free (5525, Knot walks) | TR1, TR2, TR5, TR6 | 450 s |
| dim-kromcrush | `_dungeon` | Setup; No suit; Picks; Walk; Pull; Reavers; Retaliation; Evade | KR1-KR4 | 390 s |
| dim-brute | `_dungeon` | Setup (Slam learned); Pull (Slam); Enrage; Death; Ferra (from 15 yd) | BR1, BR2, FE1 | 260 s |
| dim-king | `Gordok` | Setup; Pull; Stacks; Death | KG1-KG4, MZ1 | 360 s |
| dim-chorush | `Gordok` | Setup; Set; Set 1; Range; Set 2; Set 3 (respawn each) | CH1-CH6, CH8 | 570 s |
| dim-tribute | `_events` | Setup; Guards (chain, the last played); Kreeg; King (GM); Picks12; Tribute; Second; AfterGuard; Loot; Quest; Leave | GD6, GD7, KR5, MZ2-MZ6 | 480 s |

Each card runs twice: C++ (i2, module loaded) and rows (i3, `dire_maul_as_rows.sql` applied, module off). **Every card that
reads a slot by `.debug instancedata N` reads only 1-11 on the C++ run** (IN2): slots 12 and up abort a C++ world.

**Expected reds:**
- on C++: none since fix/dm2 4a47520ac (on 1181dev; the worlds get it after the lab’s build): PU1 (D7), DR5 (D20) and KA1 (D18) are expected green;
- on rows: none since dim-rows (GD7 D12, KG2 on five stacks D11 and GD6 D31 are green on both modes; their `expect_fail` is gone);
  D13 (GD2's victim) is E (follow-up D13b) and TO5 is E since r325 (D16 closed);
- open for the lab: MZ5 / MZ6 (D25: whether rows remove 22799 at leaving and count Kreeg).

## 6. Open checks (the lab, read-only)

1. CR4: the Mana Remnants' distance to their crystals in base (`creature` vs `gameobject` 177257-177259, 179504-179505): a
   room whose mobs stand farther than 20 yd turns at the sort.
2. TO6: Prince Tortheldrin's base `unit_flags` / faction (is he unattackable at spawn?), the rows' condition 3704.
3. MZ5: a rows rule that removes 22799 when a player leaves map 429 (none found in `rows`).
4. Whether a ritual node's gameobject_scripts (guids 325544 and on, `rows:1228`) can start on a C++ world: their first steps
   read slots 22-24 without the 43001 guard (`rows:971`, `:984`, `:997`), which would reach DM2 item 1.

## 7. Notes for the first runs

- IN2 / DM2 item 1: never send `.debug instancedata` with a type of 12 and up on a C++ world; a26's own step "no ASSERT" proved
  only the death and the ritual start paths.
- CH2: after `.debug instancedata 9 N`, Cho'Rush must reset (C++, `gk:195-196`) or respawn (rows, spawn event 1432402): `.respawn`
  after a GM kill.
- The card review (`REVIEW-cards.md`) lists what the first runs settle: the 15 yd step backs (Tendris, Mol'dar, Ferra) and
  Cho'Rush's two 20 yd ones are a player's walk that a wall can cut; One's Slam needs 15 rage (the fight gives it); no bot comes
  into a Dire Maul card since r325; the ritual's Mend holds to 105 s after the start for the Dread Guards; Alzzin's lead walks 49 yd
  in a straight line.

## 8. Coverage check (Opus, 2026-11-09)

Independent inventory of the module (33 registered names, about 5300 lines) against `sql/base` and `rows` on fork/1181dev
d675b7cd9.

### 8.1 Every row to its card

Read by a card: W1, W2, IN2, IN4; ZV1-ZV3; IB1-IB4; TW1-TW7; AL1-AL9; PU1-PU4; PD1; CR1-CR3, CR5, CR7; IM1-IM7; TO1-TO5;
DR1-DR6, DR8, DR9; JE1; GD1-GD7 (GD2's victim E); TR1, TR2, TR5, TR6; KR1-KR5; BR1, BR2; FE1; KA1; RM1; KG1-KG4; CH1-CH6, CH8;
MZ1-MZ6. Checked against the 17 built cards by the review (`REVIEW-cards.md`).

No card: E: TW8, TR3, BR3, CH7, DR7, DR10, DR11; U: IN1, IN3, IB5, AL10, CR4, CR6, TO6, TR4, CH9, MZ7, DR12.

### 8.2 Module defects, the DM2 list

A fix on a branch off fork/1181dev d675b7cd9. What the cards cannot see is said per item.

1. **High, a world abort.** `inst:527`: `GetData` ASSERTs `uiType < 12`; 13 is answered before it, every other type of 12 and up
   aborts (`MANGOS_ASSERT` = `WPError` in release, `Errors.h:59-64`). Reached by `.debug instancedata N` (`Commands.cpp:17923`)
   and by any type-34 condition on a slot of 12 and up evaluated on a C++ world (the rows guard theirs with 43001 first; 6.4 is
   the one open path). Cards cannot see it except by aborting the world. Fix: return 0 for an unknown type.
2. **Medium.** `inst:117-136`, `inst:219-221`: at load with type 1 DONE the crystals, the force field and the vortex are not used
   again, and with type 2 DONE Tortheldrin is not enabled; after a reload West can be locked (D26). U (a reload). Fix: apply the
   saved states in `OnObjectCreate` / `OnCreatureCreate`, as Alzzin's wall does (`inst:100-109`).
3. **Medium.** `inst:36`, `inst:361`: the guard count and `m_bIsGordokTributeRespawned` (`inst:54`) are not saved; after a
   reload the count is six again and the tribute is the six-alive chest whatever was killed. U. Fix: save the count.
4. Low. `inst:436`: the save runs only when `uiData == DONE`; Cho'Rush's set 3 equals DONE and saves at once, 1 and 2 wait for
   the next DONE and are re-rolled by a reload before it. Fix: save on type 9 always.
5. Low. `inst:442-445`: type 5 (Ironbark's door) is left out of the save; after a reload he offers the door again and the door
   176907 is shut (no GO state kept). Fix: save type 5, open the door at load.
6. Low. `inst:2304`, `:2343`, `:2366`, `:2376`: Kalendris's `m_bInMeele` is never initialised (D18).
7. Low. `inst:2235`: Ferra's "never through the floor" guard is signed: a player 10 yd below is refused, a player above aggroes
   her through a ceiling. Fix: `fabs`.
8. Low. `inst:340-342`: `DATA_TENDRIS_AGGRO` stores nothing; `tw:92-97` sets it on every AttackStart. Dead.
9. Low. `dr:438-441`: the first wave's coordinates accumulate (`x +=`, `y +=` from the pedestal each step), so the ring spirals
   away (D20). Fix: from the pedestal each time.
10. Low. `inst:202`: a 5 s lambda captures Cho'Rush's raw pointer; a despawn inside it dangles. Fix: capture the guid.
11. Low. `pu:90-106`: Pusillin's menus send npc_texts 14354-14358, which the world lacks (D7).
12. Low. `gk:270-280`: the mage's Bloodlust passes a null target when he has it and the King is not picked (the core's
    `DoCastSpellIfCan(nullptr)` not read).
13. Low. Instance pointers used unchecked: `inst:1290` (guards' death), `inst:1464` (the fixed trap), `inst:1532`, `:1572`,
    `:1583` (Kromcrush), `gk:114` (the King's link), `gk:242` (Cho'Rush's link).
14. Low. `tw:56-60`: Tendris's death uses `pKiller` unchecked (a death without a killer).
15. Low. `ec:58`: Ironbark opens the door only if he stands within 10 yd of it 10 s after the pick; a failed path leaves it shut.
16. Low. `inst:1656-1703`: Kromcrush's menu has no Ogre Suit check (D28; DECISIONS 2).
17. Low. `inst:1287-1295`: the guards' "no loot after the tribute" clears the recipient in `JustDied`; the rows leave no loot since dim-rows (D12 closed).
18. Low. `im:85-95`: Immol'thar's no-target timer heals him to full after 5 s without a target, a reset rows leave out (D5).
19. Trivial. `inst:1978-1982`: Alzzin's `SummonedCreatureJustDied` despawn is dead (`m_bSummoned` is set in the same tick).
20. Trivial. Hard-coded texts: the Brute (`inst:1159`, `:1195`), Ironbark (`ec:45`, `ec:61`, `ec:109`), Knot (`inst:1058-1066`),
    Pusillin's items (`pu:90-106`), Kromcrush's and Mizzle's (`h:100-114`). Fix: broadcast texts.
21. Doc. `docs/a15-dire-maul-core-copy-out.md` "Kept: J'eevee stays in the core" is stale since B296 moved her into the module
    (README:17).
22. Doc. README "the switch" still says `module unload`; the rows header says the same (`rows:5-8`).

Core / raid notes (not planned here): the core's `.debug instancedata` passes any type to a script's `GetData`; a core guard
(read through the generic store or refuse types the script does not own) would close DM2 item 1 for every module. A core matter
for the reviewer.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | once-only lines `mn 1 mx 1`; the summons `seen` with exact counts (15 minions, 5 imps, 8 protectors, 2 Reavers, 18 per ring); GO states read before and after; GD7 (rows) reads red today (PU1, DR5, KA1 are green on C++ since fix/dm2 4a47520ac); the card set's answers are in `REVIEW-cards.md` |
| 2. GM-set vs played | played: the walks, the picks (Ironbark, Pusillin, the guards, Kromcrush, Mizzle, Knot), 1193 / 5525, the trap lure, the pulls, the ritual's start and mends; GM-set: unbind, level, items, quests, the chains' kills (crystal rooms, guards) with the last kill played, the health pushes, the ritual to phase 3 in dim-ritual-second, Cho'Rush's set by `.debug instancedata 9 N` |
| 3. places a player cannot reach | no `.go` past a shut door: the force field (b53), Ironbark's door, Alzzin's wall; each card reaches its boss by the open way or says the GM hop |
| 4. which world | W1, W2 in every Setup; the header names the C++ and rows run |
| 5. shortcut kills | boss deaths are gated kills after the read windows; ZV3, IM7, KG4, AL9 read the death itself |
| 6. anchored windows | `a`, `h1`, `e`, `d`, `g1`..`g5`, `s`, `k1`.., `w1`, each set by the act and inside its step |
| 7. scaled | none (the ritual's breaks, the first 15-30 s into the waves, and the 50 s Enrage fit a card) |
| 8. what the card does not see | the E and U rows (section 3); a reload (IN1, IN3, AL10, TO6, MZ7, CH9, TR4); DM2 items 1-3 |
| 9. console errors | FERR from Setup; IN2 forbids `.debug instancedata` 12+ on C++ |
| 10. staleness | `depends` = `modules/mod-dire-maul/`, `rows:Dire-Maul`, `trt:crates/trt/` |
| 11. Setup does only its subject | each Setup: AoE clear, one teleport, `.gps` same-level premise; chains said in the card (crystals, guards, the ritual) |

## DECISIONS candidates

1. Cho'Rush's weapon on rows: load 12070-12072 by set (as `eq` gives the C++) or accept the template staff (D10).
2. Kromcrush's walk without the Gordok Ogre Suit: both worlds send him for any player; require the suit aura (retail) or keep (D28).
3. GD6 slot 6 = 4 on C++ (SPECIAL), the C++ intent looks like 1; settled: the rows write 4 too, the clause reads 4 on both (D31, closed by dim-rows).

## Counts

114 mechanic rows: M 94, E 8, U 12. All 94 M are read by a card (W1, W2 as premises in every card); the 20 E and U rows have
no card (8.1; GD2 moved M -> U in r336, its clause dropped). The card review moved DR7, DR10 to E and CR6 to U, and GD2's victim inside its M row (`REVIEW-cards.md`); the r324
reds review moved DR2 to E (`../Blackrock-Depths/REVIEW-reds-r324.md`).

D: 31 (D1-D4 one block of four):

| Class | Count | D |
|---|---|---|
| open | 10 | D1-D4, D5, D10, D13 (follow-up D13b), D22, D25, D30 (fixed in part) |
| closed by dim-rows | 5 | D11, D12, D16, D29, D31 |
| module wrong | 5 | D7, D18, D20, D26, D27 |
| accepted | 10 | D6, D8, D9, D14, D15, D17, D19, D21, D23, D24 |
| equal on both, a design question | 1 | D28 |

DM2: 22 items: high 1 (item 1), medium 2 (items 2, 3), low 15, trivial 2 (items 19, 20), doc 2 (items 21, 22).

Old cards: 8: 2 stayed (b53, b296j; both retired 2026-11-09 on the owner’s word), 6 retired (b108, a26, a26c, a26i3, a26r, ar05), removed by the builder (ea3ab73cd).

New cards: 17, built (e2cc4edb0) and reviewed (`REVIEW-cards.md`):

| Folder | Cards |
|---|---|
| `_dungeon` | dim-zevrim, dim-tendris, dim-alzzin, dim-tortheldrin, dim-west-trash, dim-guards, dim-kromcrush, dim-brute |
| `Pusillin` | dim-pusillin |
| `Immolthar` | dim-crystals, dim-immolthar |
| `_events` | dim-ritual, dim-ritual-second, dim-trap, dim-tribute |
| `Gordok` | dim-king, dim-chorush |
