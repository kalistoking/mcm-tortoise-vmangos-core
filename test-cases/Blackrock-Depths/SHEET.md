# Blackrock Depths (map 230): the audit sheet

Opus 5.5, 2026-11-09 (EPIC10.26). Same structure as `test-cases/Dire-Maul/SHEET.md` (ed1589374),
`test-cases/Stratholme/SHEET.md` and `test-cases/The-Black-Morass/SHEET.md`. the owner’s rule of 2026-11-01: a dungeon is
covered by its module, every boss, event, scripted NPC and object; measure the C++ first, then make the rows identical (rows
that differ from the C++ are a rows defect unless the C++ is proven wrong). Row ids (RL4, RK2, TS7 ...) are cited in the
quotes of the cards to be generated; D-numbers are the parity differences of section 1.15.

It covers the whole module `modules/mod-blackrock-depths`: 12 `AddSC` (`ldr:31-42`). The Ring of Law (High Justice
Grimstone, the waves, the six ring bosses, the crowd, Theldren's challenge with the Banner of Provocation), the Grim Guzzler
(Rocknot and his ales, Nagmara and the Potion of Love, Plugger Spazzring, the ale mugs, the patrons, General Phalanx, the bar
patrol), the Tomb of Seven (Gloomrel, Doomrel and the seven, the chest, the doors), the Lyceum (braziers, golem doors,
Magmus, the Iron Hall), the Emperor and Princess Moira (the swap to 10076), the senators, the Vault (the Dark Keeper
portrait, the relic coffers, Doomgrip and the Warbringer Constructs, the secret door), Hurley Blackbreath and the kegs,
Golem Lord Argelmach and his protectors, Ribbly's cronies, Lord Incendius' neighbour Ambassador Flamelash and the runes, the
Shadowforge bridge guards, Kharan Mighthammer, the jail break (Windsor, Dughal, Tobias, Reginald, the cells),
General Angerforge, High Interrogator Gerstahn, and the base-only bosses (no module C++; the same EventAI on both worlds).

**Count:** 153 mechanic rows: M 136, E 11, U 6 (every M read by a card; W1, W2 as premises). **Cards: 29** new (none
built); the 37 old cards: 0 stay, 34 rewritten into the new ones, 3 removed with their checks carried. **Rows:** the whole
module **exists** as rows on fork/1181dev (`sql/d6/blackrock_depths_as_rows.sql`, 2438 lines, written by trt
`scripts/tier2/blackrock_depths.py`; the instance and Grimstone since B289 box 2, c11176d8a); they need the AC3 / AC7
core tables (`gameobject_spawn_state`, `instance_data_slot`), `instance_hook_script`, `areatrigger_generic_script` and
condition 43001 (the C++-not-loaded guard). **D: 42** (open 11, module wrong 2, accepted 17, equal on both 2, closed 10; section 1.15). **Module
defects (BRD2): 33 items** (high 0, medium 3, low 22, trivial 4, doc 4).

Research only: no run, no MySQL, no lab. Live-only facts are open checks in section 6; lab questions in section 7. Sources:

- **C++** = `modules/mod-blackrock-depths/` on fork/1181dev **d675b7cd9**, read by `git show fork/1181dev:<path>` in
  `<wow>\source\tortoise-wow_AIBot\tortoise-wow`. The module's and the rows' last change is the merge 946f41087 of
  2026-11-02. This worktree is tc/brd-sheet off fork tc/cards-new-way 5c6c36af4, whose `src` differs. About 6800 lines:
  - `ldr` = `src/mod_blackrock_depths_loader.cpp` (44): conf `mod-blackrock-depths.Enable`, default true (`ldr:26`); the lines
    "... disabled ..." (`ldr:28`) or "... registered from the module" (`ldr:43`); 12 `AddSC` `ldr:31-42`.
  - `h` = `src/blackrock_depths.h` (208): the data types 0-43 (`h:10-61`), `MAX_ENCOUNTER` 21, `EVENT_BAR_PATRONS` 100, the
    ids, the crowd's cylinder `h:206` (595.78 -188.65 -38.63, r 69, h 10).
  - `inst` = `src/instance_blackrock_depths.cpp` (1291): the saved types `inst:40-46`; `OnCreatureCreate` `inst:248-364`;
    `OnObjectCreate` `inst:366-477`; `OnCreatureDeath` `inst:479-514`; `HandleBarPatrons` `inst:516-600`; `HandleBarPatrol`
    `inst:602-669`; `CustomSpellCasted` `inst:671-693`; the unused `DoSummonCreatureAndAttack` `inst:695-725`;
    `BeginTheldrenEvent` `inst:727-732`; `ReplacePrincessIfPossible` `inst:734-757`; `SetData` `inst:759-1000` (the save
    `inst:986-998`); `GetData` `inst:1016-1073`; `GetData64` `inst:1075-1161`; `Update` `inst:1163-1234`; `Load`
    `inst:1241-1275`.
  - `bd` = `src/blackrock_depths.cpp` (2021): Grimstone and the Ring `bd:80-526`; Phalanx `bd:532-649`; Nagmara `bd:655-821`;
    Rocknot `bd:827-1077`; Plugger `bd:1083-1279`; the ale mug `bd:1285-1311`; the jail break `bd:1317-1943` (Dughal
    `bd:1364-1442`, Reginald `bd:1445-1660`, Windsor `bd:1663-1826`, Tobias `bd:1829-1906`, the cells `bd:1912-1939`).
  - `obj` = `src/blackrock_depths_objects.cpp` (617): braziers `obj:17-27`; Kharan `obj:33-113`; the portrait `obj:119-180`;
    the kegs `obj:197-235`; Hurley `obj:244-314`; the relic coffer `obj:325-351`; Doomgrip `obj:361-436`; Argelmach
    `obj:442-520`; the bridge `obj:526-564`.
  - `t7` = `src/boss_tomb_of_seven.cpp` (361); `et` = `src/boss_emperor_dagran_thaurissan.cpp` (255); `mg` =
    `src/boss_magmus.cpp` (121); `an` = `src/boss_anubshiah.cpp`; `ag` = `src/boss_general_angerforge.cpp`; `go` =
    `src/boss_gorosh_the_dervish.cpp`; `gz` = `src/boss_grizzle.cpp`; `ge` = `src/boss_high_interrogator_gerstahn.cpp`;
    `ac` = `src/arena_challenge_ai.cpp` (549; Theldren's group).
  - `README` (42): "the switch: `module unload`" and the bar patrons' event 100 refused past the 64 slots.
- **Rows** = `rows` = `sql/d6/blackrock_depths_as_rows.sql` on the same sha; `restore` = `sql/d6/blackrock_depths_restore.sql`
  (440). The header `rows:1-56` lists the approximations (they are D items below). `creature_template` `rows:99-130`;
  conditions `rows:132-328`; broadcast texts `rows:329-402`; AI events `rows:403-601`; AI scripts `rows:602-896`; generic
  scripts `rows:897-1327`; gameobject scripts `rows:1328-1372`; gossip scripts `rows:1373-1392`; quest_start 4322
  `rows:1397`; quest_end 4201 / 4295 `rows:1405-1418`; gossip menus `rows:1419-1592`; areatrigger 1786 `rows:1593-1598`;
  movement `rows:1599-2000`; `instance_hook_script` from `rows:2001`; base-script steps from `rows:2121`; spawn states
  `rows:2347-2364`; slots `rows:2366-2438` (0-10, 30-34, 38-41 the C++ types; 42-55 rows-only).
- **Base** = `sql/base` on the same sha (spawns on map 230 counted: Anvilrage Reservist 8901 232, Warbringer Construct 8905
  12, Ragereaver 8906 4, Wrath Hammer 8907 3, Shadowforge Senator 8904 34, Anvilrage Medic 8894 31, Grim patrons 9545 28 /
  9547 28 / 9554 12; Rocknot 9503, Nagmara 9500, Plugger 9499, Phalanx 9502, Ribbly 9543, Flamelash 9156, Gerstahn 9018,
  Angerforge 9033, the seven dwarves, Kharan 9021, Windsor 9023, Dughal 9022, Tobias 9679, Bael'Gar 9016, Incendius 9017,
  Panzor 8923, Argelmach 8983: 1 each; Grimstone 10096, Doomgrip 9476, Hurley 9537, the ring bosses and Theldren's group:
  no spawn, summoned). Objects on map 230 1 each: the arena gates, the bar door 170571, the keg 170607, the trap 171941,
  the chalice 164869, the tomb chest 169243, the spoils 181074, the secret door 174553; the coffer 164911 has 3 rows
  (open check 6.4).

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes or a chance, **U** unobservable
(the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or
"none" and why.

Marks: `a` the pull, `h1`.. the health pushes, `e` an evade, `d` a death, `g` a gossip pick, `s` a use / a quest turn-in,
`x` the instance entry, `k1`.. chain kills, `w1`.. the ring waves.

## 1. Inventory

### 1.1 Which world, "W", and the instance, "IN"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:28`, `ldr:43` | none (switch) | the world log line | M | n/a | every card's Setup (premise) |
| W2 | the AI name of a scripted unit (EventAI on rows) | names `ldr:31-42` | `ai_name` `rows:99-130` | `.npc aiinfo` on the card's first unit | M | n/a | every card |
| IN1 | the save holds types 0-10 and 30-34, 38-41 (the order `inst:40-46`); Flamelash (43) is not saved | `inst:40-46`, `inst:986-998` | slots `rows:2366-2438` (43 rows-only) | none: an instance reload | U | = | none |
| IN2 | the Thunderbrew (6) and Relic coffer (7) counts over a reload: on d675b7cd9 the save ran only on DONE and the counters were never saved (BRD2 item 1); on 1181dev 8df04cdb1 every Thunderbrew / Relic write saves, the tail carries both counts and Load reads them back | `inst:849-864`, `inst:986` (d675b7cd9); `inst:826-832`, `inst:966-977`, `inst:1240-1246` (8df04cdb1) | counters are slots 42 / 46 (rows-only, flags 0 since brd-rows, `rows:2466` at 8df04cdb1: saved and read back) | the third keg after a reload still makes Thunderbrew DONE and Hurley once (lab: `.instance unload`) | M | D1 | brd-rows-reads (lab) |
| IN3 | `Load` turns IN_PROGRESS into NOT_STARTED | `inst:1241-1275` | the generic store (AC7) | none: a reload | U | = | none |
| IN4 | an unknown data type reads 0 (no ASSERT) | `inst:1016-1073` | the store answers every slot | `.debug instancedata 50` = 0 on a C++ world (the world stays up) | M | = | brd-load (C++) |
| IN5 | load-time object states: arena gate 3 open if Ring DONE; bar door 170571 2 if Rocknot DONE, 0 if Nagmara or Plugger DONE; tomb exit, golem doors, throne door open by their encounter | `inst:379-435` | `gameobject_spawn_state` `rows:2347-2364` | the GO states after a 4-minute absence (grid unload) | M | = | brd-load |
| IN6 | load-time creatures: the crowd neutral if Ring DONE; the patrons hostile if Plugger DONE | `inst:299-304`, `inst:332-336` | `instance_hook_script` from `rows:2001` (patrons 2300059) | `UnitReaction` of a crowd member and a patron after the reload | M | = | brd-load |

### 1.2 The Ring of Law, "RL"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RL1 | the arena trigger: Ring IN_PROGRESS, Grimstone 10096 at 625.559 -205.618 -52.735 | `bd:508-526` | `areatrigger_generic_script` (Ring `rows:1269-1326`) | `.debug instancedata 0` = 1 at x+2; Grimstone's spawn | M | = | brd-ring |
| RL2 | Grimstone says -1000010, gate 4 shuts, he walks | `bd:357-434` | `rows:1269-1326` | the say; gate 4 state 1 | M | = | brd-ring |
| RL3 | phase 3 opens gate 1; 8 mobs of one random kind of 8925-8933 at 608.96 -235.32 | `bd:85`, `bd:141-159`, `bd:357-434` | `rows:1269-1326` | gate 1 state 0; 8 spawns of one entry within 20 s | M | = | brd-ring |
| RL4 | the kind re-rolled at phase 7 | `bd:393` | `rows:1269-1326` | none: the same entry may come again | E | = | none (chance) |
| RL5 | -1000013 at phase 8, -1000014 at phase 9 | `bd:357-434` | `rows:1269-1326` | the says after k8 | M | = | brd-ring |
| RL6 | gate 1 shuts, gate 2 opens, one boss of 9027-9032 | `bd:234`, `bd:357-434` | `rows:1269-1326` | gate states; one spawn of 9027-9032 | M | = | brd-ring |
| RL7 | the boss dead: gates 2 shut, 3 and 4 open; Grimstone walks out with -1000011/12/15; WP5 sets Ring DONE (and Theldren DONE) | `bd:247-283`, `bd:357-434` | `rows:1269-1326`; Grimstone despawned at path end (`rows:52`) | gate states; `.debug instancedata 0` = 3 | M | D2 | brd-ring |
| RL8 | Ring DONE: the crowd (in the cylinder `h:206`) faction 15 | `inst:765-778` | `rows:1269-1326` | `UnitReaction` of a crowd member, before and after | M | = | brd-ring |
| RL9 | the death poll every 2.5 s; while the boss lives the adds are not counted, after his death live adds don't block the end | `bd:290-351` (BRD2 item 9) | slot 55 the poll; cleared on k8 and the boss (`rows:51-53`) | none: a card kills every add | U | D3 | none |
| RL10 | the wipe: no player within 80 yd in combat: gates 1, 2 shut, 4 open; no boss yet: Ring NOT_STARTED, Grimstone gone | `bd:443-481` | slot 55 poll `rows:1269-1326` | gate states; `.debug instancedata 0` = 0; Grimstone gone | M | = | brd-ring-wipe |
| RL11 | re-entry after a wipe with the boss alive: the boss is set on the player | `bd:483-499` | ATTACK_START (Q6, `rows:47-49`) | the boss's target = One within 5 s of x | M | D4 | brd-ring-wipe |
| RL12 | a ring boss that despawns instead of dying: on d675b7cd9 the event stalls (BRD2 item 10); on 1181dev 8df04cdb1 the poll's `!boss` ends it | `bd:299` (d675b7cd9); `bd:296-310` (8df04cdb1) | SUMMONED_JUST_DESPAWN rules 1009641-1009647 (`rows:607-613` at 8df04cdb1) start 2300130 and set 51 = 2; the death rules set 51 = 2 too, so the end comes once | the living boss `.npc delete`d: the Ring ends once (slot 0 = 3, the gates, Grimstone walks once, slot 51 = 2 on rows) | M | D42 | brd-rows-reads (lab) |

### 1.3 The ring bosses, "GO", "GZ", "AN", and Theldren's group, "TH"

The ring boss is one random of six (RL6). Gorosh 9027, Grizzle 9028, Anub'shiah 9031 have module C++; Eviscerator 9029,
Ok'thor 9030, Hedrum 9032 are base (section 1.14). A card reads whichever came (a variant clause on `UnitName`), and
brd-ring-bosses spawns each one for its own fight (section 7.2).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GO1 | Gorosh: Whirlwind 15589 at 12 s, then 15 s | `go` | `rows:412-413`, `rows:437` | `start 15589 by 9027` a+11.5..a+12.5 | M | = | brd-ring-bosses |
| GO2 | Mortal Strike 15708 at 22 s, then 15 s | `go` | `rows:412-413`, `rows:437` | `go 15708 by 9027` a+21.5..a+22.5 | M | = | brd-ring-bosses |
| GO3 | Bloodlust 21049 under 51 %, every 45 s | `go` | `rows:412-413`, `rows:437` | `go 21049` h1(50 %)..h1+2 | M | = | brd-ring-bosses |
| GZ1 | Grizzle: Ground Tremor 6524 at 12 s, then 8 s | `gz` | `rows:414`, `rows:438` | `go 6524 by 9028` a+11.5..a+12.5, `mn 2` in 21 s | M | = | brd-ring-bosses |
| GZ2 | Frenzy 8269 under 51 % with emote 7797, every 15 s | `gz` | `rows:414`, `rows:438` | `go 8269` and the emote h1..h1+2 | M | = | brd-ring-bosses |
| AN1 | Anub'shiah: Shadow Bolt 15472 at 7 s | `an` | `rows:407-411` | `start 15472 by 9031` a+6.5..a+7.5 | M | = | brd-ring-bosses |
| AN2 | Curse of Tongues 15470 at 24 s, then 18 s | `an` | `rows:407-411` | `go 15470` a+23.5..a+43.5 (the 24 s one meets the 21 s Shadow Bolt and fails, the timer resets either way: 42 s, `an:72-80`; r325) | M | = | brd-ring-bosses |
| AN3 | Curse of Weakness 12493 at 12 s, then 45 s | `an` | `rows:407-411` | `go 12493` a+11.5..a+12.5 | M | = | brd-ring-bosses |
| AN4 | Demon Armor at 3 s | `an` | `rows:407-411` | `go` on himself a+2.5..a+3.5 | M | = | brd-ring-bosses |
| AN5 | Enveloping Web 15471 at 16 s, then 12 s | `an` | `rows:407-411` | `go 15471` a+15.5..a+29.5 (the 16 s one meets the 14 s Shadow Bolt and fails, the timer resets either way: 28 s, `an:98-106`; r325) | M | = | brd-ring-bosses |
| TH1 | the Banner of Provocation 27517 used in the Ring: once per instance, Theldren mode (a healer of 16053 / 16055, three of 16049-16052, 16054, 16058, Theldren 16059) in place of the boss | `inst:671-693`, `inst:727-732`, `bd:177-232` | hook event 2 `rows:2119`; the group `rows:1218-1268`; the caster-is-a-player check unwritable (Q4) | 5 spawns of the group after the 8th kill; no ring boss | M | D5 | brd-theldren |
| TH2 | the banner used a second time (or after a wipe): nothing | `inst:680` (never reset, BRD2 item 11) | `rows:2119` | no second group | M | D6 | brd-theldren |
| TH3 | Theldren: Charge 22911 on a player at 8 yd or more at 10 s, then 20-30 s; Mortal Strike 17547 at 10 s; Intimidating Shout 19134 at 30 s, then 30-40 s | `ac:57-110` | `rows:422-424` | `go 22911 by 16059` a+9.5..a+35, on One (Two joins after the pull and holds him, One steps 12 yd off; the timer waits for a player 8 yd off, `ac:80-88`, r325/r327); `go 17547`; `go 19134` a+29.5..a+30.5 | M | = | brd-theldren |
| TH4 | Va'jashni 16055: Flash Heal 17138 10 s, Shield 20697 20 s, Renew 23895 30 s, on a hurt ally, in or out of combat | `ac:115-165` | `rows:477-482` | `go 17138 by 16055` after h1 on Theldren | M | D7 | brd-theldren |
| TH5 | Korv 16053: Frost Shock 21401 10 s; Earthbind 15786 and Fire Nova 11314 totems every 20 s | `ac:179-230` | `rows:425-427` | `go 21401` a+9.5..a+12, `go 15786` / `go 11314` a+19.5..a+22 (r336: -0.5..+2 s around the due time, the tick-late rule of r334) | M | = | brd-theldren (variant) |
| TH6 | Lefty: Five Fat Finger 27673 at 2 s | `ac:238-265` | `rows:428` | `go 27673` a+1.5..a+2.5 | M | = | brd-theldren (variant) |
| TH7 | Snokh: Pyroblast 17273 15 s, Scorch 13878 4 s, Flamestrike 18399 20 s, Polymorph 13323 30 s | `ac:274-338` | `rows:429-432` | the four `go` lines | M | = | brd-theldren (variant) |
| TH8 | Volida: Blizzard 27618 4 s, Cone of Cold 12557 20 s | `ac:344-385` | `rows:433-434` | `go 27618` a+3.5..a+4.5 | M | = | brd-theldren (variant) |
| TH9 | Malgen: pet Gnashjaw 16095 (19561), Aimed Shot 20902 8 s, Multi-Shot 20735 15 s, Feign Death 5384 then Frost Trap 13809 1 s later | `ac:392-470` | `rows:435-436`, `rows:483-485`; Gnashjaw fights as a summon (`rows:20`) | the pet's spawn; `go 5384` once in a 34 s fight (C++ every 50-60 s), then `go 13809`; Aimed Shot on One 12 yd off while Two holds Malgen (r327) | M | D8 | brd-theldren (variant) |
| TH10 | Theldren's death: Theldren DONE, the spoils 181074 respawn | `inst:906-913` (`OnCreatureDeath` `inst:510-512` commented out) | `rows:861` (one minute) | 181074 spawned d..d+60; `.debug instancedata 30` = 3 | M | D9 | brd-theldren |

### 1.4 The Grim Guzzler: Rocknot "RK", Nagmara "NG", Plugger "PL", the mugs "MU", the patrons "PT", Phalanx "PX", the patrol "PA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RK1 | quest 4295 turned in: Rocknot says -1230060, emotes 1.5 s on; the ale count +1 (Rocknot SPECIAL) | `bd:1050-1077`, `inst:782-791` | quest_end 4295 `rows:1405-1418`; count slot 44 (`rows:29-30`) | the say s..s+1; the emote s+1..s+2.5 | M | D10 | brd-guzzler |
| RK2 | the third ale: SAY_MORE_BEER and his walk | `bd:1050-1077`, `inst:1016-1073` (exactly 3) | slot 44 read as at least 3 (`rows:29-30`) | the say and his move at s3..s3+3 | M | D11 | brd-guzzler |
| RK3 | WP0 jumps to WP9 when Nagmara is IN_PROGRESS; WP2-5 says -1230062 / -1230063 | `bd:878-946` | `rows:504-536`, `rows:1021-1036`; WP1 skipped (`rows:25-26`) | the says on his path | M | D12 | brd-guzzler |
| RK4 | WP6 Drunken Rage 14872 (retried until it takes) | `bd:878-946` | `rows:504-536` (tried once, `rows:21-22`) | `go 14872 by 9503` | M | D13 | brd-guzzler |
| RK5 | the keg 170607 active 2 s later; the bar door ACTIVE_ALTERNATIVE and -1230064 1 s later; the trap 171941 | `bd:948-1043` | `rows:1021-1036` (2 s for 1.5 s, `rows:21`) | the GO states of 170607, 170571, 171941; the say | M | D13 | brd-guzzler |
| RK6 | 5 s on: Phalanx woken, Rocknot DONE, the patrons PISSED | `bd:948-1043`, `inst:782-791` | `rows:1001-1009`, `rows:1021-1036` | `.debug instancedata 2` = 3; Phalanx's yell (PX1) | M | = | brd-guzzler |
| RK7 | WP16 the bar door, WP33 under the stair | `bd:878-946` | paths `rows:1599-2000` | his position at the stair | E | = | none (eyes) |
| NG1 | Nagmara: gossip 5040 with menus 2727 / 2729 after quest 4201; Nagmara IN_PROGRESS | `bd:655-821` | menus `rows:1419-1592`; quest_end 4201 `rows:1405-1418` | the menu ids; `.debug instancedata 32` = 1 | M | D14 | brd-guzzler |
| NG2 | she walks to Rocknot; within 5 yd (2D) -1230071, 5 s later -1230072, 4 s later Potion of Love 14928; Nagmara SPECIAL | `bd:655-821` | `rows:537-538`, `rows:1040-1058` (3D 5 yd, every second; slot 32 timing, `rows:22-25`) | the two says; `go 14928 by 9500` | M | D14 | brd-guzzler |
| NG3 | Nagmara DONE; under the stair she kisses every 12 s with -1230073 / -1230074 and 15064 | `bd:655-821` | `rows:1040-1058` (within 3 yd of the stair spot) | `go 15064` twice, 12 s apart | M | D15 | brd-guzzler |
| PL1 | Plugger: an out-of-combat say every 30-35 s; Demon Armor 13787 every 5 min | `bd:1083-1279` | `rows:496-503` | the say twice in 70 s | M | = | brd-plugger |
| PL2 | Banish 8994 at 9-15 s, then 26-28 s, on a random non-top target | `bd:1083-1279` | `rows:496-503` | `go 8994 by 9499` on One (the non-top player: Two the warrior holds Plugger after the join) a+8.5..a+30, none on Two (reset only on CAST_OK, r325; r327/r328) | M | = | brd-plugger |
| PL3 | Immolate 12742 at 5-8 s, then 25 s | `bd:1083-1279` | `rows:496-503` | `start 12742` a+4.5..a+8.5 | M | = | brd-plugger |
| PL4 | Shadow Bolt 12739 at 1 s, then 3.6-6.3 s | `bd:1083-1279` | `rows:496-503` | `start 12739` a+0.5..a+1.5 | M | = | brd-plugger |
| PL5 | Curse of Tongues 13338 at 14 s, then 19-31 s, on a mana user | `bd:1083-1279` | `rows:496-503` | no `go 13338` in the 54 s fight: One and Two are warriors, no mana user to pick (SELECT_FLAG_POWER_MANA; r327/r328); the cast on a mana user is not asserted (unverified) | M | = | brd-plugger |
| PL6 | picked (921): 5 s on he yells -1230059 and turns faction 54 | `bd:1083-1279` | `rows:496-503` (only out of combat, `rows:26-27`) | none: Pick Pocket 921 needs a rogue in Stealth (One is a warrior) and `.cast 921 triggered` does not reach SpellHit (a12g, a17) | E | D16 | none (brd-plugger names it unasserted) |
| PL7 | his death: Plugger IN_PROGRESS, the patrons hostile, Phalanx woken | `bd:1149-1163`, `inst:567-598` | `rows:496-503`, `rows:572-574` (within 150 yd, `rows:30-32`) | `UnitReaction` of three patrons d..d+2; PX1 | M | D17 | brd-plugger |
| MU1 | an ale mug taken: warnings -1230054..56 on the first two thefts | `bd:1285-1311` | `rows:1010-1020`; gameobject_scripts 43109-43115 | the say per theft | M | = | brd-plugger |
| MU2 | the third theft: -1230057 / -1230058 and Plugger attacks the thief (exactly 3) | `bd:1285-1311`, `inst:920-931` | `rows:1010-1020` (slot 45 at least 3) | the yell; Plugger's target = One | M | D11 | brd-plugger |
| PT1 | a patron emotes, 4 % every 1.25 s | `inst:521-538`, `inst:1173-1182` | `rows:572-574` | none: a chance per patron | E | = | none (chance) |
| PT2 | PISSED: patrons within 18 yd of the keg trap say one of 3 lines | `inst:540-565` | `rows:572-574` | one of the 3 lines after RK6 | M | = | brd-guzzler |
| PT3 | HOSTILE once: faction 54, wander 3; Rocknot despawns with -1230045 unless he has 15064; Nagmara Vanish 15341 and despawn | `inst:567-598` | `rows:572-574`, hook 2300059 (wander set, not default, `rows:31-32`) | `UnitReaction`; the say; `go 15341 by 9500` | M | D17 | brd-plugger |
| PX1 | Phalanx woken (with Plugger DONE / IN_PROGRESS: the patrol in 10 s and Plugger DONE): yell -1230041, walks to the keep door, faction 14 | `bd:570-585` | `rows:492-495`, `rows:1001-1009` (woken once, points 1 and 2, `rows:27-28`) | the yell; `UnitReaction` | M | D18 | brd-guzzler, brd-plugger |
| PX2 | Thunderclap 15588 at 12 s, then 10 s | `bd:532-649` | `rows:492-495` | `go 15588 by 9502` a+11.5..a+12.5 | M | = | brd-phalanx |
| PX3 | Fireball Volley 15285 under 51 %, every 15 s | `bd:532-649` | `rows:492-495` | `start 15285` h1..h1+2 | M | = | brd-phalanx |
| PX4 | Mighty Blow 14099 at 15 s, then 10 s | `bd:532-649` | `rows:492-495` | `go 14099` a+14.5..a+15.5 | M | = | brd-phalanx |
| PA1 | the patrol: the door opens, Fireguard Destroyer and 2 Anvilrage Officers walk in; -1230046 5 s on, -1230047 3 s later; Patrol SPECIAL then DONE | `inst:602-669`, `inst:901-905` | `rows:1108-1116` (only if Phalanx lives, `rows:28`) | 3 spawns; the two yells 5 s / 8 s after | M | D18 | brd-phalanx |

### 1.5 The Tomb of Seven, "TS"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TS1 | Gloomrel's gossip: teach Smelt Dark Iron 14894 (4083 rewarded, mining 230) | `t7:46-99` | gossip `rows:1373-1392`, menus `rows:1419-1592` (903700) | the spell learnt | M | = | brd-tomb-teach (brd-tomb-gloomrel reads the line absent without 4083) |
| TS2 | the tribute: the chalice 164869 for 5 min | `t7:46-99` | `rows:1373-1392` | the tribute line and its second page; the chalice not read: the base spawn 252540 stands (spawntimesecs 25) and the respawn skips a spawned GO on both worlds (review r324) | M (part E) | = | brd-tomb-gloomrel |
| TS3 | Doomrel's gossip -1230003: Tomb IN_PROGRESS, the enter door used | `t7:315-341`, `inst:792-809` | menus (903900), `rows:902-929` | `.debug instancedata 3` = 1; the door state | M | = | brd-tomb |
| TS4 | the calls: Anger, Seeth, Dope, Gloom, Vile, Hate, Doom every 30 s | `t7:165-186`, `t7:212-224` | 2300002 `rows:902-929` | each dwarf turns hostile 30 s after the last | M | = | brd-tomb |
| TS5 | the wipe check only on the last dwarf called and only before round 7 | `t7:226-242` (BRD2 item 12) | a dwarf fails the Tomb as it reaches home (`rows:12-16`) | none in a card (a wipe after Doom is called) | U | D19 | none |
| TS6 | FAIL: all seven respawn neutral (734), IMMUNE_TO_PLAYER not restored; then NOT_STARTED | `t7:198-204`, `inst:792-809` | the seven IMMUNE_TO_PLAYER again (`rows:13-14`) | `UnitReaction`; the flag by `.npc info` | M | D20 | brd-tomb |
| TS7 | a call still due when the Tomb is started again within 30 s | `t7:165-186` | runs with the new one (`rows:14-15`) | none: a restart within 30 s | U | D21 | none |
| TS8 | the dwarves' reached-home scripts 903401 ... 904008 (base, `command 37` data 4 value 2): on a C++ world a dwarf home sets the Lyceum (4) to FAIL | base `creature_ai_scripts` (core note 1) | `rows:2332` (data 3 under 4623, `rows:12-13`) | `.debug instancedata 4` after a dwarf's evade | M | D22 | brd-tomb |
| TS9 | Doomrel: Shadow Bolt Volley 15245 10 s then 12 s; Immolate 12742 18 s then 25 s; Curse of Weakness 12493 5 s then 45 s; Demon Armor 16 s; Voidwalkers 15092 at 50 % | `t7:116-313` | `rows:459-467` (voidwalkers fight as summons, `rows:20`) | the `go` lines; 15092 at h1 | M | D23 | brd-tomb |
| TS10 | the other six's spells (base EventAI 9034-9040) | base | base (unchanged) | one `go` per dwarf | M | = | brd-tomb |
| TS11 | DONE: the chest 169243 for 1 h, the exit and enter doors open | `inst:792-809` | chest 3600 s (Q2, `rows:47`) | 169243 spawned; the door states | M | D24 | brd-tomb |

### 1.6 The Lyceum, Magmus and the Iron Hall, "LY", "MA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LY1 | a brazier used: Lyceum IN_PROGRESS; a second use (even the same brazier) DONE | `obj:17-27`, `inst:810-828` (BRD2 item 13) | gameobject_scripts 15229 / 15544 `rows:1328-1372` | `.debug instancedata 4` = 1, then 3 | M | D25 | brd-lyceum |
| LY2 | Lyceum DONE: the golem doors open, Magmus yells -1230052 | `inst:810-828` | `rows:1328-1372` (no repeat yell, `rows:17`) | the door states; the yell once | M | D25 | brd-lyceum |
| LY3 | Lyceum DONE: Anvilrage 8901 within 400 yd respawn in 345600 s | `inst:810-828` | `rows:1117` | a Reservist killed after LY2 stays dead 5 min | E | = | none (four days) |
| MA1 | Magmus' pull: Iron Hall IN_PROGRESS, the doors reset | `mg`, `inst:829-848` | `rows:420`, `rows:439-443` | `.debug instancedata 5` = 1 | M | = | brd-magmus |
| MA2 | Fiery Burst 13900 at 5 s, then 6 s | `mg` | `rows:420`, `rows:439-443` | `go 13900 by 9938` a+4.5..a+5.5 | M | = | brd-magmus |
| MA3 | War Stomp 24375 under 51 %, every 8 s | `mg` | `rows:420`, `rows:439-443` | `go 24375` h1..h1+2 | M | = | brd-magmus |
| MA4 | Reset while engaged: Iron Hall FAIL, the doors open | `mg:57-58` (unchecked, BRD2 item 7) | `rows:439-443` | `.debug instancedata 5` = 2 after e | M | = | brd-magmus |
| MA5 | his death: Iron Hall DONE: N / S doors and the throne door open; the princess swap (EM6) | `inst:829-848` | `rows:439-443`, spawn states `rows:2347-2364` | the door states; `.debug instancedata 5` = 3 | M | = | brd-magmus |

### 1.7 The Emperor, Moira and the senators, "EM", "MO", "SE"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| EM1 | the pull: -1230001 and CallForHelp, again every 20 s | `et` | `rows:421`, `rows:444-448` | the yell a..a+1; the guards join | M | = | brd-emperor |
| EM2 | a slay: -1230002 | `et` | `rows:444-448` | none: needs a player's death | E | = | none (a death) |
| EM3 | Hand of Thaurissan 17492 needs a second player on threat, but is cast at the victim | `et:96-101` (BRD2 item 8) | target 5 / SELECT_FLAG_PLAYER, = the C++ (901913, brd-rows) | `go 17492`: none solo on both modes; with Two on threat (he joins after the pull, r325) a+4.5..a+24 on both | M | D26 | brd-emperor |
| EM4 | Avatar of Flame 15636 every 18 s | `et` | `rows:444-448` | `go 15636` a+17.5..a+18.5 | M | = | brd-emperor |
| EM5 | his death: Moira faction 35 and evade | `et:71-84` | `rows:444-448` | `UnitReaction` of Moira d..d+2 | M | = | brd-emperor |
| EM6 | the swap: Moira becomes 10076 if every player has 4362 (Alliance) or 4003 (Horde) rewarded; only at Iron Hall DONE | `inst:734-757` | `rows:454-458` (10076) | the princess' entry after MA5 | M | = | brd-emperor |
| MO1 | Moira: Heal 15586 on the Emperor at 12 s, then 10 s | `et:136-238` (`et:220` unchecked) | `rows:449-453` | `go 15586 by 8929` a+11.5..a+12.5 | M | = | brd-emperor |
| MO2 | Mind Blast 15587, Shadow Word: Pain 15654, Smite 10934 | `et:136-238` | `rows:449-453` | one `go` each in 30 s | M | = | brd-emperor |
| MO3 | home with the Emperor dead: Open Portal 13912 | `et:136-238` | `rows:449-453` | `go 13912 by 8929` after EM5 | M | = | brd-emperor |
| SE1 | a senator's death: one random Emperor yell -1230048..51, at most once in 45 s | `inst:486-509` | `rows:1134`, hook `rows:2023` | a yell after k1, none after k2 inside 45 s, one after k3 past 45 s | M | = | brd-senators |
| SE2 | which of the four yells | `inst:486-509` | the same | none: a chance | E | = | none (chance) |

### 1.8 The Vault: the portrait "VA", the relic coffers "CO", Doomgrip "DG"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| VA1 | the Dark Keeper portrait used, Vault not DONE: one of six keepers 9437-9443 and its GO 164820-164825; Vault DONE | `obj:119-180` | gameobject_scripts 43130, `rows:975-994` | one keeper spawned; `.debug instancedata 1` = 3 | M | = | brd-vault |
| VA2 | the portrait used again | `obj:119-180` (can summon more) | once (`rows:17-18`) | no second keeper | M | D27 | brd-vault |
| VA3 | which keeper | `obj:119-180` | the same | none: a chance | E | = | none (chance) |
| CO1 | a relic coffer door opened: the count +1 (Relic IN_PROGRESS) | `obj:325-351` (tautology `obj:332`, BRD2 item 14), `inst:857-864` | `rows:970-974`, gameobject_scripts `rows:1335-1346`; slot 46 (Q5) | `.debug instancedata 7` after each | M | D11 | brd-vault |
| CO2 | the 12th: Doomgrip 9476 with the hard-coded "Don't let them take the moutain hearth!" | `obj:343` (BRD2 item 26) | `rows:970-974` (once, `rows:18`) | 9476 spawned; the yell text | M | D28 | brd-vault |
| DG1 | Doomgrip's pull: the Warbringer Constructs 8905 within 20 yd lose 10255 and their flags and attack | `obj:361-436` | `rows:468-471` | the constructs' target = One a..a+2 | M | = | brd-vault |
| DG2 | his potion 15504 under 51 %, every 15 s (cast on himself) | `obj:415` (BRD2 item 17) | `rows:468-471`; 947612 target 6 (self) since brd-rows | `go 15504 by 9476` h1..h1+2 | M | = | brd-vault |
| DG3 | Sunder Armor 11971 at 1 s, then 10 s | `obj:361-436` | `rows:468-471` | `go 11971` a+0.5..a+1.5 | M | = | brd-vault |
| DG4 | his death: Doomgrip DONE, the secret door 174553 opens | `inst:865-869` | `rows:468-471`, spawn states | 174553 state 0; `.debug instancedata 8` = 3 | M | = | brd-vault |

### 1.9 Hurley Blackbreath and the kegs, "HU"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HU1 | a Thunderbrew keg used: the count +1; the third summons Hurley 9537 with -1230069, a three-point walk, 4 cronies 9541 | `obj:197-235`, `inst:849-856` | kegs 43097-43099 `rows:1328-1372`, `rows:959-967`; slot 42 at least 3; once (`rows:18`) | 9537 and four 9541 spawned; the yell | M | D29 | brd-hurley |
| HU2 | his pull: -1230070 | `obj:244-314` | `rows:486-491` | the yell a..a+1 | M | = | brd-hurley |
| HU3 | Flame Breath 9573 at 5 s, then 8-12 s | `obj:244-314` | `rows:486-491` | `go 9573 by 9537` a+4.5..a+5.5 | M | = | brd-hurley |
| HU4 | Drunken Rage 14872 once at 30 % | `obj:244-314` | `rows:486-491` | `go 14872` h1(30 %)..h1+2, `mx 1` | M | = | brd-hurley |
| HU5 | the walk, then home by MoveTargetedHome; a click on him after 5.5 min idle (B101) | `obj:244-314` | `rows:486-491`, paths | the click opens nothing and the server stays up | M | = | brd-hurley |

### 1.10 Argelmach "AR", Ribbly "RI", Flamelash "FL", the bridge "BR", Kharan "KH"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AR1 | Argelmach's pull: he runs to 846.8 16.28; Argelmach IN_PROGRESS: the protectors within 80 yd attack | `obj:442-520`, `inst:889-900` | `rows:472-476` | `.debug instancedata 10` = 1; three protectors' target = One | M | = | brd-argelmach |
| AR2 | Lightning Shield 15507; Chain Lightning 15305 5 s then 14 s; Shock 15605 2 s then 6 s | `obj:442-520` | `rows:472-476` | the three `go` lines | M | = | brd-argelmach |
| AR3 | his death: DONE | `obj:442-520` | `rows:472-476` | `.debug instancedata 10` = 3 | M | = | brd-argelmach |
| RI1 | Ribbly DONE (type 9, set only by his base EventAI): his cronies faction 14 and attack his victim (possibly none) | `inst:870-888` (BRD2 item 16) | `rows:2158-2170` (46616-46618) | the cronies' `UnitReaction` and target | M | D33 | brd-ribbly |
| FL1 | Flamelash's pull (base EventAI 915601, data 43 = 1): the runes used | `inst:953-983` | `rows:2198-2266`, `rows:575-581` | the rune GO states | M | = | brd-flamelash |
| FL2 | a spirit per rune every 15-30 s, cap 30; they walk to him; a 60 s timed despawn | `inst:1205-1233` (`<` for `<=`, BRD2 item 28) | `rows:575-581`, `rows:2198-2266` (retry differs, Q7) | spirits spawned per rune 15-30 s apart; their move to him | M | D32 | brd-flamelash |
| FL3 | the spirits reaching him (base 915604 / 915605) | base | base | his buff count | E | = | none (eyes) |
| FL4 | his evade / death (data 43 = 0 / 3): runes reset; spirits gone (those in combat stay on DONE) | `inst:953-983` | `rows:2198-2266` | rune states; spirit count after d+2 | M | = | brd-flamelash |
| BR1 | the bridge trigger: two guards 8891, yell -1230043, Bridge DONE; the second follows the first | `obj:526-564` | areatrigger 1786 `rows:1593-1598`, `rows:995-998` (the second charges, `rows:18-19`) | 2 spawns; the yell; both targets | M | D30 | brd-bridge |
| KH1 | Kharan: menus 2473-2482 (quests 4001 / 4342) | `obj:33-113` | menus 902100 `rows:1419-1592` | each menu text id | M | = | brd-kharan |
| KH2 | the last pick: the credit goes by team, not by the quest held | `obj:106-109` (BRD2 item 15) | `rows:1419-1592` | the quest's credit with one of 4001 / 4342 | M | D40 | brd-kharan |

### 1.11 Angerforge "AG" and Gerstahn "GE"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AG1 | Angerforge: Sunder Armor 15572 at 5-10 s, then 5-15 s | `ag` | `rows:419`, `rows:440` | `go 15572 by 9033` a+4.5..a+10.5 | M | = | brd-angerforge |
| AG2 | under 30 %: the alarm emote 5286, 8 Reservists 8901 and 2 Medics 8894, every 3 min | `ag:99-109` | `rows:440`, 2300001 | ten spawns h1..h1+3 | M | = | brd-angerforge |
| AG3 | the adds follow (no attack) | `ag:78-81` (BRD2 item 18) | follow the nearest general within 100 yd (`rows:19`) | the adds' target | M | D31 | brd-angerforge |
| GE1 | Gerstahn: Shadow Word: Pain 14032 at 4 s, then 7 s (random) | `ge` | `rows:415-418` | `go 14032 by 9018` a+3.5..a+4.5 | M | = | brd-gerstahn |
| GE2 | Mana Burn 14033 at 14 s, then 10 s (random) | `ge` | `rows:415-418` | no `start 14033` off the 14 / 24 / 34 s grid, none at One (no mana); the cast itself recorded `mn 0 mx 3` (the pick is One or Two: chance, review r324) | M (part E) | = | brd-gerstahn |
| GE3 | Psychic Scream 13704 at 32 s, then 30 s | `ge` | `rows:415-418` | `go 13704` a+31.5..a+32.5 | M | = | brd-gerstahn |
| GE4 | Shadow Shield 12040 at 8 s, then 25 s | `ge` | `rows:415-418` | `go 12040` a+7.5..a+8.5 | M | = | brd-gerstahn |

### 1.12 The jail break (quest 4322), "JB"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| JB1 | Windsor gives 4322 only while the jail break is NOT_STARTED | `bd:1803-1821` (BRD2 item 2) | quest_start `rows:1397` | the quest accepted; after a fail the escort does not start again (`.debug instancedata 38` stays 2, no Windsor line): neither mode gates the offer itself (C++ gates the escort start `bd:1804-1821`, rows quest_start terminates `rows:1397`) | M | D34 | brd-jail, brd-jail-fail |
| JB2 | Windsor's walk: WP1, WP7 at Dughal, WP12 the supply room, WP13 / 14 the door, WP16-18 the crate | `bd:1663-1826` | `rows:539-548`, `rows:552`, `rows:1059-1217`, paths | his says at each stop | M | D35 | brd-jail |
| JB3 | WP19: Windsor invisible, Reginald 9682 (faction 11) summoned; supply room DONE | `bd:1663-1826` | despawn a week, not invisible (`rows:37-38`) | 9682 spawned; `.debug instancedata 40` = 3 | M | D35 | brd-jail |
| JB4 | Dughal / Tobias gossip after their cell: data 39 / 41 DONE and they leave | `bd:1364-1442`, `bd:1829-1906` (`bd:1416`, `bd:1893` unchecked) | `rows:549-551`, `rows:569-570` | `.debug instancedata 39` / `41` = 3 | M | D35 | brd-jail |
| JB5 | the cells: a door used sets its data; Crest says -1230036 | `bd:1912-1939` | gameobject_scripts `rows:1359-1362` (a door used again reads as shut) | the say; the door state | M | D36 | brd-jail |
| JB6 | Reginald's stops: Jaz and Ograbisi turn 54 with -1230038; Shill -1230035; Crest; Tobias | `bd:1585-1655` | `rows:553-568`, `rows:571` (guards set on arrival) | the says and the turns | M | D36 | brd-jail |
| JB7 | Reginald in combat: Frenzy 15167 and a line by the attacker | `bd:1553-1569` | `rows:553-568` | `go 15167 by 9682` | M | = | brd-jail |
| JB8 | WP32: the credit and the jail break DONE | `bd:1445-1660` | credit to members within 74 yd (`rows:43-44`) | the quest objective; `.debug instancedata 38` = 3 | M | D37 | brd-jail |
| JB9 | a fail: Windsor dead, Reginald dead, or the group lost | `bd:1577-1583`, `bd:1663-1826` | map events 230038 / 230039 (`rows:34-37`) | `.debug instancedata 38` = 2; the quest failed | M | D38 | brd-jail-fail |
| JB10 | Windsor's aggro lines | `bd:1663-1826` | all name the player (`rows:45`) | an Anvilrage Guardsman 8891 summoned beside the escort: one of the three lines (-1230011 / -1230012 / the third) within 20 s | M | D39 | brd-jail-fail (brd-jail sweeps the path clear and does not read it) |
| JB11 | Dughal's and Tobias' FAIL / DONE visibility branch | `bd:1398-1408`, `bd:1865-1871` (partly live, BRD2 item 6) | none | none: partly live, out of every card's path | U | = | none |

### 1.13 The base-only bosses, "BA" (no module C++; the same rows on both worlds)

Each runs its base EventAI or spell list (`sql/base` `tw_world_creature_template.sql` on d675b7cd9); the module and the rows
do not touch them. A card reads each spell once in its fight, on both worlds (the module unloaded must not change them).

| # | Boss | AI in base | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| BA1 | Eviscerator 9029, Ok'thor 9030, Hedrum 9032 (ring bosses) | EventAI / spell lists | each spell once; the castTarget 5 slots (Ok'thor 13323, Hedrum 3609) never on One alone (r327); the 80 % chance slots (Ok'thor 13747 r334, Eviscerator 15245 r336: none in one rows hold, three on C++, the same base list 90290) recorded, not asserted | M | = | brd-ring-bosses |
| BA2 | Lord Roccor 9025 | EventAI | each spell once | M | = | brd-base-fire |
| BA3 | Pyromancer Loregrain 9024 | EventAI, spell list | each spell once | M | = | brd-base-fire |
| BA4 | Bael'Gar 9016 | EventAI, spell list 90160 | each spell once | M | = | brd-base-fire |
| BA5 | Lord Incendius 9017 | EventAI, spell list 90170 | each spell once | M | = | brd-base-fire |
| BA6 | Pyron 9026 (the Lyceum's guard) | EventAI | each spell once | M | = | brd-base-fire |
| BA7 | Fineous Darkvire 9056 | EventAI | each spell once but Kick (BA13); r336: met at the fixed open point 963.5 -394.4 -60.2 of his patrol (at his ledge end he evades, his chase path drops to z -110), no evade from the pull to the first push (premise), 15493 read by its start | M | = | brd-base-rest |
| BA8 | Warder Stilgiss 9041 and Verek 9042 | EventAI | each spell once; Verek's 15042 when he joins Stilgiss' fight (the curse stays on One, r327) | M | = | brd-base-rest |
| BA9 | Grebmar 9319 | generic_spell_ai | each spell once | M | = | brd-base-rest |
| BA10 | Panzor the Invincible 8923 (rare) | EventAI | none: a rare spawn | E | = | none (rare) |
| BA11 | Ribbly Screwspigot 9543 (his own fight; RI1 is the module side) | EventAI | each spell once; data 9 = 3 at d | M | = | brd-ribbly |
| BA12 | the seven dwarves' own fights 9034-9040 | EventAI | TS10 | M | = | brd-tomb |
| BA13 | Fineous Darkvire's Kick 11978 (an interrupt: it needs a casting victim) | EventAI | none: One is a Warrior who casts nothing in the pull (r325 red on both worlds) | E | = | none (eyes) |

### 1.14 Unobservable by design

The poll's add count (RL9), the Tomb's
wipe check after round 7 (TS5), a pending call (TS7), partly live code (JB11, `inst:695-725`, the Ironfoe timer `et:61`, Moira's
unused Renew / Shield / Shadow Bolt) and a reload (IN1, IN3): no card. Eyes / chance: RL4, RK7, PT1, LY3, EM2, SE2, VA3,
FL3, BA10. IN2 (the counter over a reload) and RL12 (the despawn) are read by the lab card brd-rows-reads, not here.

### 1.15 Parity differences (D)

Kinds: **open** (a run on both worlds settles it, or a DECISION), **module wrong** (the C++ is the defect; the rows are
right; a BRD2 item), **closed** (settled: a card reads the settled behaviour, 2026-11-09), **accepted** (a rows approximation of the header, harmless to a player), **equal** (looks different,
behaves the same).

| D | Rows | C++ | Rows side | Kind |
|---|---|---|---|---|
| D1 | IN2 | Thunderbrew / Relic DONE and the counters unsaved on d675b7cd9; saved and read back on 1181dev 8df04cdb1 (`inst:966-977`, `inst:1240-1246`) | the store saves slots 42 / 46 | closed by brd-rows (flags 4 -> 0: the counters are saved and read back; IN2 is read by the lab card brd-rows-reads) |
| D2 | RL7 | Grimstone DisappearAndDie | despawned at the end of his path | equal |
| D3 | RL9 | adds uncounted while the boss lives | slot 55 cleared on k8 and the boss | open |
| D4 | RL11 | re-entry: the boss attacks the player | ATTACK_START (Q6) | accepted |
| D5 | TH1 | 27517 cast by a player | the hook cannot check the caster (Q4) | open |
| D6 | TH2 | the banner works once per instance, never again | the group comes whatever the Ring does (Q3), mode ends on Theldren's death | module wrong |
| D7 | TH4 | Va'jashni heals out of combat too | read on rows (`rows:477-482`) | open |
| D8 | TH9 | Gnashjaw a pet | fights as a summon | accepted |
| D9 | TH10 | the spoils respawn at Theldren DONE | one minute (`rows:861`) | accepted |
| D10 | RK1 | 1.5 s pauses | 2 s | accepted |
| D11 | RK2, MU2, CO1, HU1 | counters exactly 3 / 12 | at least 3 / 12, slots 42-46 | open |
| D12 | RK3 | WP1 walked | WP1 skipped; he stops when Nagmara is gone on the stair path | accepted |
| D13 | RK4, RK5 | casts retried until they take | tried once | accepted |
| D14 | NG1, NG2 | 2D 5 yd; slot 32 set after her cast, Rocknot sets IN_PROGRESS | 3D every second; slot 32 SPECIAL on arrival, IN_PROGRESS 9 s on | open |
| D15 | NG3 | kisses anywhere | within 3 yd of the stair spot | accepted |
| D16 | PL6 | the pick-pocket yell always | only out of combat | accepted |
| D17 | PL7, PT3 | patrons in the instance list | within 150 yd; wander set, not default | open |
| D18 | PX1, PA1 | Phalanx woken each time; the patrol regardless | woken once; the patrol only if he lives | open |
| D19 | TS5 | wipe check on the last dwarf before round 7 | any dwarf home fails the Tomb | module wrong |
| D20 | TS6 | IMMUNE_TO_PLAYER not restored | restored | closed (brd-tomb: after a fail the seven are neutral on both modes; the IMMUNE_TO_PLAYER flag half is not read, no `.npc info` line) |
| D21 | TS7 | a pending call | runs with the new start | open |
| D22 | TS8 | base home step writes the Lyceum (4) FAIL on C++ | writes 3 under 4623 (rows world only, if 4623 holds 43001: open check 6.3) | closed (brd-tomb `Fail run`: `.debug instancedata 4` unchanged on both modes) |
| D23 | TS9 | voidwalkers as Doomrel's summons | fight as summons | accepted |
| D24 | TS11 | the chest 1 h | 3600 s | equal |
| D25 | LY1, LY2 | the yell repeats on every brazier after DONE | once | closed (brd-lyceum: the yell once, a brazier after DONE writes nothing, both modes) |
| D26 | EM3 | Hand needs a second player, goes at the victim | target 5 / SELECT_FLAG_PLAYER, = the C++ (901913) | closed by brd-rows |
| D27 | VA2 | the portrait can summon again | once | closed (brd-vault: the portrait summons once on both modes) |
| D28 | CO2 | the coffers can summon Doomgrip again | once | closed (brd-vault: a 13th door gives no second Doomgrip on both modes) |
| D29 | HU1 | the kegs can summon Hurley again | once | closed (brd-hurley: the kegs summon Hurley once on both modes) |
| D30 | BR1 | the second guard follows the first | charges the player | accepted |
| D31 | AG3 | adds follow Angerforge | follow the nearest general within 100 yd | accepted |
| D32 | FL2 | spirit retry | differs (Q7) | open |
| D33 | RI1 | AttackStart on a possibly-null victim | attack by the rows' target | open |
| D34 | JB1 | no restart after a fail | read on rows (quest_start condition) | open (DECISION 1) |
| D35 | JB2-JB4 | invisible; crate deleted; judged every 5 s | despawn a week; crate despawned; every second; members fixed at start; 4 h | accepted |
| D36 | JB5, JB6 | the doors' bools | the doors read; a reused door reads shut; guards set on arrival | accepted |
| D37 | JB8 | credit to the group | members alive within 74 yd of Reginald | accepted |
| D38 | JB9 | a fail: the solo test ignores the quest | a solo starter who abandons fails; a logged-out starter no longer blocks | accepted |
| D39 | JB10 | only the third line names the player | all name the player | accepted |
| D40 | KH2 | credit by team | read on rows (menus) | closed (brd-kharan: the credit goes to the quest the player holds on both modes) |
| D41 | IN1 | the C++ save layout | not read by the rows (Q1): a module swap mid-instance loses state | accepted |
| D42 | RL12 | a ring boss that despawns instead of dying stalls the event on d675b7cd9 (BRD2 item 10); on 1181dev 8df04cdb1 the poll ends it (`bd:296-310`) | SUMMONED_JUST_DESPAWN rules 1009641-1009647 end the Ring once (`rows:607-613` at 8df04cdb1; slot 51 = 2) | closed by brd-rows (read by the lab card brd-rows-reads) |

## 2. Existing cards (read)

37 cards under `test-cases/Blackrock-Depths/` (the b289 pairs: the plain id is the rows run, `c` the C++ run). The new way
runs one card twice (module on, module off with the rows applied), so every pair collapses into one card.

| Old card(s) | Subject | Fate | New card | Checks carried |
|---|---|---|---|---|
| b289o, b289oc | load-time object states after a 4-minute absence | rewritten | brd-load | IN5, IN6 |
| b289r, b289rc | the waves and the boss | rewritten | brd-ring | RL1-RL8 |
| b289rw, b289rwc | the wipe and the re-entry | rewritten | brd-ring-wipe | RL10, RL11 |
| b289rt, b289rtc | the banner 27517 and Theldren's group | rewritten | brd-theldren | TH1, TH2, TH10 (+ TH3-TH9 new) |
| a12g | Rocknot's ales, Nagmara with and without 4201, Plugger's thefts and death | rewritten (split) | brd-guzzler, brd-plugger | RK1-RK6, NG1-NG3, MU1, MU2, PL7 |
| b289p, b289pc | the patrons hostile once, the grid reload | rewritten | brd-plugger | PT3, IN6 |
| b289t, b289tc | the Tomb's doors and chest | rewritten | brd-tomb | TS3, TS11 |
| a12 | Gloomrel's tribute, the portrait once, Doomrel's challenge, Kharan without the quest, a fresh instance | rewritten (split) | brd-tomb-gloomrel, brd-tomb, brd-vault, brd-kharan | TS2, TS3-TS6, VA1, VA2, KH1 |
| b289l, b289lc | the Lyceum braziers | rewritten | brd-lyceum | LY1, LY2 |
| b289i, b289ic | the Iron Hall and its doors | rewritten | brd-magmus | MA1, MA4, MA5 |
| b289q, b289qc | the princess swap | rewritten | brd-emperor | EM6 |
| b289s, b289sc | the senator yell once in 45 s | rewritten | brd-senators | SE1 |
| b289d, b289dc | the relic coffers and Doomgrip | rewritten | brd-vault | CO1, CO2, DG1, DG4 |
| ar02k8, ar02k8b101 | Hurley; the B101 click after 5.5 min idle | rewritten | brd-hurley | HU1, HU5 |
| b289x, b289xc | Ribbly's cronies and Argelmach's protectors | rewritten (split) | brd-ribbly, brd-argelmach | RI1, AR1 |
| b289f, b289fc | the runes and the spirits | rewritten | brd-flamelash | FL1, FL2, FL4 |
| a12j, a12jp | the jail break, 6 steps (a12jp `fresh = true`) | rewritten | brd-jail | JB1-JB8 |
| a12j5, a12j6 | the fails (c, a; b with Reginald killed, slot 38 = 2) | rewritten | brd-jail-fail | JB1, JB9 (+ JB10 new) |
| a12j1 | the jail steps 1-4 | removed | (brd-jail) | a subset of a12j |
| ar02, ar02b101 | the 8-step tour (Kharan, Gloomrel, Doomrel, Rocknot, Nagmara, Ring, Hurley; B101 variant) | removed | (the subject cards) | every step is a subject card's; a tour violates question 11 |

Count: 37 = 0 stay, 34 rewritten, 3 removed. The 34 rewritten folders were removed after the review carried them clause by clause
(REVIEW-cards.md, the carry table); the generator inlines the data it replays (a12g, a12j, b289r, b289rw). None of the old cards covered Phalanx's fight, Angerforge, Gerstahn, the ring
bosses' or Theldren's group's spells, the Emperor's and Moira's spells, the bar patrol, the bridge, Kharan's credit or the
base-only bosses.

## 3. Gap classes (every E and U line)

- Chance (E): RL4, PT1, SE2, VA3: the card reads the outcome whatever it is (a variant clause), never a given pick. Partly E inside
  an M row: GE2's cast (a random pick of One or Two, and One has no mana: the cast is recorded; its grid and its absence on One
  are judged), TS2's chalice (the base spawn 252540 stands, see TS2; review r324).
- Eyes (E): RK7, FL3: the shots of brd-guzzler and brd-flamelash.
- Class (E): PL6: the pick needs a stealthed rogue; the party is a warrior and a mana user.
- Real time (E): LY3 (four days); a lab with a scaled respawn may read it (scaled-constant rule), not planned.
- A death (E): EM2: Two's death is not a card subject.
- Rare (E): BA10 Panzor.
- U: IN1, IN3 (a reload; the save is read only by the generic store's tests), RL9, TS5, TS7, JB11 (partly live or
  out-of-card paths). IN2 and RL12 left U with the lab card brd-rows-reads. They stay as BRD2 items and D items.

## 4. Party spec

One (the GM player, level 60) and Two (a second player, a mana user, in One's group; the grouped-login recipe). Two is needed
for EM3 (the Hand on a second player on threat), PL2 (Banish on a non-top target), PL5 (Curse of Tongues on a mana user),
TH3 (Charge on a player at 8 yd or more), TH9, GE2 and the jail break's group (D37). Since r325 Two logs out before the
Setup of brd-gerstahn, brd-emperor, brd-plugger and brd-theldren and joins after One's pull (`two_join`): an online bot follows
One into every scene and, no GM, took the boss before the pull (r325, all four). Quests and items set by Setup: 4295 and the ales
(RK), 4201 (NG), 4322 (JB), 4083 rewarded and Mining 230 (TS1), 4362 or 4003 rewarded for EM6 (and one run without), the
Banner of Provocation for TH1. Every card starts in a fresh instance (`fresh = true`): the counters (D11) and the
once-only summons (D27-D29) carry state.

Lead faction: One (Human, Alliance) leads every card of this sheet except brd-kharan-horde. The instance is neutral (Kharan 9021 is
faction 35); the Alliance quests (4362, 4342) match One. brd-emperor: `quests_rewarded = [4362]`, `quests_absent = [4003]` (4003 is Horde only, RequiredRaces 434; One's earlier
runs had it rewarded, which alone would swap the princess in the step `No swap`).
brd-kharan: Lead faction: One, because quest 4342 is Alliance and is the only quest it holds (`quests_absent = [4342, 4001]`: One's
earlier runs held 4001, and KH1's `Without the quest` needs neither). brd-kharan-horde: Lead faction: Orko (Orc
Warrior, Horde, alone: the bots are Alliance), because quest 4001 (Commander Gor'shak to Thrall) is Horde only.

## 5. Card plan (30 cards)

Each card runs on both worlds: module on (C++, W1 "registered") and module off with the rows applied (W2 = EventAI).

| Card | Rows read | Replaces |
|---|---|---|
| brd-load | IN4, IN5, IN6 | b289o, b289oc |
| brd-rows-reads (lab) | IN2, RL12 | new (GO-review C6 of brd-rows; `lab = true`, `.instance unload`) |
| brd-ring | RL1-RL3, RL5-RL8 | b289r, b289rc |
| brd-ring-wipe | RL10, RL11 | b289rw, b289rwc |
| brd-ring-bosses | GO1-GO3, GZ1, GZ2, AN1-AN5, BA1 | new |
| brd-theldren | TH1-TH10 | b289rt, b289rtc |
| brd-guzzler | RK1-RK6, NG1-NG3, PT2, PX1 | a12g (part) |
| brd-plugger | PL1-PL5, PL7, MU1, MU2, PT3, PX1 | a12g (part), b289p, b289pc |
| brd-phalanx | PX2-PX4, PA1 | new |
| brd-tomb | TS3, TS4, TS6, TS8-TS11, BA12 | b289t, b289tc, a12 (part) |
| brd-tomb-gloomrel | TS2 | a12 (part) |
| brd-tomb-teach | TS1 | a12 (part); a second card because [setup] writes quests for One only (4083 rewarded) |
| brd-lyceum | LY1, LY2 | b289l, b289lc |
| brd-magmus | MA1-MA5 | b289i, b289ic |
| brd-emperor | EM1, EM3-EM6, MO1-MO3 | b289q, b289qc |
| brd-senators | SE1 | b289s, b289sc |
| brd-vault | VA1, VA2, CO1, CO2, DG1-DG4 | b289d, b289dc, a12 (part) |
| brd-hurley | HU1-HU5 | ar02k8, ar02k8b101 |
| brd-argelmach | AR1-AR3 | b289x, b289xc (part) |
| brd-ribbly | RI1, BA11 | b289x, b289xc (part) |
| brd-flamelash | FL1, FL2, FL4 | b289f, b289fc |
| brd-bridge | BR1 | new |
| brd-kharan | KH1, KH2 (quest 4342, One) | a12 (part) |
| brd-kharan-horde | KH1, KH2 (quest 4001, Orko) | a12 (part) |
| brd-angerforge | AG1-AG3 | new |
| brd-gerstahn | GE1-GE4 | new |
| brd-jail | JB1-JB8 | a12j, a12jp |
| brd-jail-fail | JB1, JB9, JB10 | a12j5, a12j6 |
| brd-base-fire | BA2-BA6 | new |
| brd-base-rest | BA7-BA9 | new |

## 6. Open checks (the lab, read-only)

- 6.1 The texts -1000010..-1000015 and -1230001..-1230074 present in `script_texts` on the world the cards run on (the
  cards quote their text; this sheet cites ids only).
- 6.2 Condition 4623's content (`rows:2332`); 6.3 whether it holds 43001, so a C++ world keeps the base data 4 (D22) or
  gets 3.
- 6.4 The relic coffer 164911 has 3 spawn rows on map 230 in `sql/base`, the C++ counts 12 doors (CO2): which GO entries
  are the twelve doors (`rows:1335-1346` lists the gameobject_scripts ids).
- 6.5 The base-only bosses' spell lists and EventAI (BA1-BA11): the card's spell ids come from them.
- 6.6 Quest 4322's start condition on the rows world (D34) and Kharan's credit rows (D40).
- 6.7 Ribbly's base EventAI sets data 9 on his death (RI1, the module never does).
- 6.8 Va'jashni's rows events out of combat (D7, `rows:477-482`).

## 7. Notes for the first runs

- 7.1 The ring boss is random (RL6): brd-ring reads whichever came. brd-ring-bosses needs each of the six on demand: a
  temporary summon on the ring floor, never `.npc add` (it writes the DB). If no such command fits, the card becomes a
  variant card run until each boss came once.
- 7.2 brd-tomb runs 7 x 30 s of calls plus the fights: about 6 minutes; a wipe path (TS6) is a second step after a fresh
  instance.
- 7.3 brd-emperor: Two on the Emperor's threat for EM3; one run with 4362 / 4003 rewarded on every player, one without.
- 7.4 brd-guzzler and brd-plugger share the bar: run them in separate instances (`fresh = true`), the patrons' state is
  once only.
- 7.5 brd-jail is a long escort (up to 4 h on rows, D35); the card stops at JB8.
- 7.6 TS8 on a C++ world: a dwarf's evade can set the Lyceum to FAIL; brd-lyceum must not follow brd-tomb in one instance.
- 7.7 `.gobject info <guid>` finds only a loaded object: every door read stands where the grid is loaded; a reply
  "not found" is a premise red (the card's place), not the door's state.
- 7.8 JB10 (brd-jail-fail): the guardsman is a `.npc summon` beside Windsor under `.gm on`; whether he goes for
  Windsor or One first is the first run's to see; the clause reads any of the three lines.
- 7.9 brd-load IN4 reads slot 50: undefined on C++ (reads 0), a store slot on rows (also 0); both pass on 0.

## 8. Coverage check (Opus, 2026-11-09)

### 8.1 Every row to its card

Every M row of section 1 names its card in the column "Card" and appears in the table of section 5; every E and U row is in
section 3 with its reason. W1 and W2 are every card's premises. No M row is without a card.

### 8.2 Module defects, the BRD2 list

| # | Where | Severity | What | What the cards can't see |
|---|---|---|---|---|
| 1 | `inst:849-864`, `inst:986` | medium | the save runs only when the value set is DONE; Thunderbrew (6) and Relic (7) reach DONE through an IN_PROGRESS call, so their DONE and their counters are not saved: a crash or reload between kegs / coffers or after them can bring Hurley or Doomgrip back | fixed on 1181dev 8df04cdb1 (`inst:966-977`); read over a reload by the lab card brd-rows-reads |
| 2 | `bd:1803-1821` | medium | Windsor offers 4322 only while the jail break is NOT_STARTED: after a fail (Windsor or Reginald dead) the quest cannot be restarted in that instance | seen by brd-jail-fail (C++) |
| 3 | base `creature_ai_scripts` 903401, 903508, 903601, 903705, 903803, 904008 | medium | the dwarves' reached-home step `command 37` writes data 4 (the Lyceum) = 2 on a C++ world: a Tomb evade fails the Lyceum (the rows write 3) | seen by brd-tomb (TS8) |
| 4 | `t7:198-204` | low | a failed Tomb leaves the seven without IMMUNE_TO_PLAYER | seen (TS6) |
| 5 | `et:61` | low | the Ironfoe timer is set and never used | dead code |
| 6 | `bd:1398-1408`, `bd:1865-1871` | low | Dughal's and Tobias' FAIL / DONE visibility branch: `UpdateEscortAI` returns early unless IN_PROGRESS | dead code |
| 7 | `bd:1416`, `bd:1893`, `et:220`, `mg:58` | low | the instance pointer used unchecked | a null instance (never in a dungeon) |
| 8 | `et:96-101` | low | Hand of Thaurissan picks a second player but is cast at the victim | seen (EM3); rows: fixed by brd-rows |
| 9 | `bd:296-307` | low | the ring's death poll does not count the adds while the boss lives; live adds don't block the end | a card kills them all |
| 10 | `bd:299` | low | a ring boss that despawns instead of dying stalls the event | fixed on 1181dev 8df04cdb1 (`bd:296-310`); read by the lab card brd-rows-reads (`.npc delete`) |
| 11 | `inst:680` | low | `m_bIsTheldrenInvocated` is never reset: a wipe in Theldren mode loses the banner for the instance | seen (TH2) |
| 12 | `t7:226-242` | low | the Tomb's wipe check reads only the last dwarf called and only before round 7 | a wipe after Doom |
| 13 | `obj:17-27` | low | the same brazier used twice completes the Lyceum; the yell repeats on every use after DONE | seen (LY1) |
| 14 | `obj:332` | low | the relic coffer's condition is a tautology | none |
| 15 | `obj:106-109` | low | Kharan's last credit goes by team, not by the quest held | seen (KH2) |
| 16 | `inst:880-882` | low | Ribbly DONE: the cronies' AttackStart on a possibly null victim | a Ribbly killed by a non-unit |
| 17 | `obj:415` | low | Doomgrip's potion is cast at his victim, not himself | seen (DG2, the target); rows: 947612 now casts on self (brd-rows) |
| 18 | `ag:78-81` | low | Angerforge's adds follow him and never attack | seen (AG3) |
| 19 | `inst:673` | low | every custom spell cast logs a line by `sLog.outString` | the world log (forbid_err does not read it) |
| 20 | `inst:695-725` | low | `DoSummonCreatureAndAttack` is never called | dead code |
| 21 | `inst:944-949` | low | GO entry ids used as data types (door bools) | unreachable on the generic store |
| 22 | `et:136-238` | low | Moira's Renew, Shield and Shadow Bolt are defined and never cast | none |
| 23 | `obj:119-180` | low | the portrait can summon another keeper after Vault DONE | seen (VA2) |
| 24 | `obj:325-351` | low | the coffers can summon Doomgrip again | a 13th door |
| 25 | `obj:197-235` | low | the kegs can summon Hurley again | a 4th keg |
| 26 | `obj:343` | trivial | Doomgrip's yell hard-coded ("moutain") | seen (CO2) |
| 27 | `t7:82`, `obj:33-113`, `bd:1364-1442`, `bd:1829-1906` | trivial | "[PH] Continue..." and other hard-coded gossip lines | seen (TS1, KH1, JB4) |
| 28 | `inst:1205-1233` | trivial | the spirit timer compares `<` where `<=` is meant | 1 ms |
| 29 | `inst:510-512` | trivial | Theldren's death handler commented out (DONE comes from Grimstone's WP5) | none |
| 30 | `README` | doc | "the switch: `module unload`": the conf `Enable` (`ldr:26`) is the switch; unload is the runtime way | none |
| 31 | `README` | doc | the bar patrons' event 100 "refused past the 64 slots": the rows do the patrons by a hook (2300059) | none |
| 32 | `rows:10` | doc | "Map 230 keeps instance_blackrock_depths and Grimstone": stale since B289 box 2 (`rows:46-53`) | none |
| 33 | `rows:10-12` | doc | "the objects' rows wait for their C++ to go (CONDITION_SCRIPT_LOADED reversed)": unclear which objects; the GO rows run under conditions (`rows:1328-1372`) | none |

Size: 33 (high 0, medium 3, low 22, trivial 4, doc 4). No ASSERT in `GetData` (an unknown type reads 0, IN4), unlike DM2
item 1.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the eleven questions

1. Can a check fall? Every M row reads a value that differs on a broken world (a state, a spawn, a cast in a window); the
   D rows read the side that differs. Pure decoration: none planned.
2. GM-set mechanics: the quests' rewards (4083, 4362 / 4003) and the banner are given by Setup; the ales, the thefts, the
   kegs, the coffers, the braziers, the gossip and the escort are played. brd-ring-bosses' summon (7.1) is GM-set.
3. Teleports: Setup lands at the subject (the bar, the Tomb, the Ring's trigger is walked); the Ring trigger, the bridge
   trigger and the jail break walk legs need `walk_to` + `reached`.
4. Which world: W1 (the startup line) and W2 (`.npc aiinfo`) on every card's first unit; the rows package and the d6
   version in the verdict.
5. Shortcut kills: the fights read their timed spells before any `.damage`; health pushes only for the under-x % rows
   (GO3, GZ2, PX3, MA3, DG2, HU4, AG2, TS9).
6. Anchors: every window is anchored on a mark (a, h1, d, g, s, x, k); no hand-counted second.
7. Scaled: none; LY3 is left as E rather than scaled.
8. What the card does not see: RK7, FL3 (eyes), the doors' looks (the states are read), the crowd's cheering.
9. Console: `forbid_err` on every card; BRD2 item 19 prints a line per custom spell on the C++ world (an `allow` with
   its reason on brd-theldren only).
10. Staleness: every card `depends` on the module and the rows file at d675b7cd9; the verdict names both.
11. Setup work: an AoE clear and one teleport per subject; the tour cards (ar02, ar02b101) are removed for this reason;
    each step cites the module and the rows.

## DECISIONS candidates

1. The jail break after a fail: restore a restart (BRD2 item 2), or keep "one try per instance" as the rows must then copy.
2. Moira's swap: every player must have 4362 / 4003 (the C++), or any player.
3. Hand of Thaurissan with one player on threat: none (the C++'s intent) or at the victim (both worlds today, D26). **Settled:** none; brd-emperor's `Pull, solo (Hand)` is green on both modes since brd-rows changed 901913 (D26 closed).
4. The portrait, the coffers and the kegs: summon once (the rows) or again (the C++), D27-D29. **Settled:** once, on both modes (brd-vault, brd-hurley read it).
5. Kharan's credit: by team (the C++) or by the quest held (D40). **Settled:** by the quest held (brd-kharan).
6. The base dwarves' reached-home step (BRD2 item 3): fix the base rows to write 3 on both worlds (a d6 update), or keep
   the rows-only fix.

## Core / raid notes

- Core note 1: the base `creature_ai_scripts` of the Tomb dwarves write the Lyceum's slot (BRD2 item 3); a base-data
  matter, not the module's. No core C++ finding.

## For 230

The open checks 6.1-6.8, read-only.

## Counts

- Rows: 152 (M 136, E 10, U 6; the D lines not counted).
- D: 42 (open 11, module wrong 2, accepted 17, equal 2, closed 10: D1, D20, D22, D25, D26, D27, D28, D29, D40, D42).
- Old cards: 37 (0 stay, 34 rewritten, 3 removed). New cards: 29 (28 written + the lab card brd-rows-reads, `test-cases/Blackrock-Depths/brd_cards.py`).
- BRD2: 33 (high 0, medium 3, low 22, trivial 4, doc 4).
