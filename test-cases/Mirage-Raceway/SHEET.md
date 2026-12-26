# Mirage Raceway (map 1 Shimmering Flats): the audit sheet

Opus 5.5 (the coverage check of the event module). Same structure as `test-cases/Scourge-Invasion/SHEET.md` and
`test-cases/Elemental-Invasions/SHEET.md` (the newest event sheets), `test-cases/Bloody-Coins/SHEET.md`,
`test-cases/Nerubian-Overseer/SHEET.md`, `test-cases/Snowball/SHEET.md`, `test-cases/Lord-Kazzak/SHEET.md` and the zone sheets
`test-cases/Moonglade/SHEET.md` and `test-cases/Silithus/SHEET.md`. the owner’s rule: an event is done like a dungeon, by its
module and not by the flat cards; measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows
defect unless the C++ is proven wrong). This is an EVENT (board decision), not a world boss module. Row ids (Q1, S3, K2 ...)
are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.10.

It covers the whole module `modules/mod-event-mirage-raceway` (one C++ file of 848 lines and a 22-line loader): **seven registered
names** (`mr:820-846`), in five AI structs and four hook functions:
- `npc_daisy` on Daisy 4507 "Race Starter Girl" and `npc_dolores` on Dolores 50533: both build a race manager
  `npc_race_manager` (`mr:164-477`; not registered by itself: the AI the two factories return, not dead code). Daisy runs the
  **real race** (race id 1, a 19-point loop of about 2061 yd, two players); Dolores runs the **test race** (race id 2, a straight
  line of 9 points and 466 yd, one player). Their gossip books a player into a queue; the manager starts the race when the queue is
  full, mounts and roots the racers at the start, summons the race's checkpoints, sheep and speed-ups, counts down, watches for a
  cancel, finds the winner and credits the quests (`mr:296-477`, `mr:492-608`, `mr:770-818`).
- `go_race_checkpoint` on the Purple Crystal 1000039 (the checkpoints, `mr:118-162`), `go_speed_up` on the Racetrack Speed Bonus
  1000051 (`mr:610-643`), `npc_race_sheep` on the Sheep 50513 "Definitely Non-Explosive" (`mr:647-689`).
- `npc_landing_site` on Kogram Redcrag 50537 (`mr:736-768`) and `npc_car_controller` on the Gnome and Goblin Car Controllers 50529
  and 50531 (`mr:691-734`): **both are dead code on every world**: no creature row spawns 50537, 50529 or 50531, nothing summons
  them, and nothing in the core or the module calls the controller's `InformGuid` (section 1.9).

**The race is started by gossip only.** The module never reads `game_event`. Event **161** "Mirage Race" exists (start 2017-01-02,
end 2030-12-31, `hardcoded` 1) but the core skips a hardcoded event in its pass and `HardcodedEvents.cpp` defines only the id
(`MIRACLERACEEVENT_ID 161`, no class): the event is inert and owns no creature, object or quest row (G1-G2). **No card sends a
world-wide command**, so every card runs on all five worlds. No struct holds a creature or player pointer across ticks: every link
is a player guid looked up in the map each tick (`GetMap()->GetPlayer`), the race state is three static maps keyed by guids
(`mr:88-96`): no dangling-pointer risk (the one global lookup, `sObjectMgr.GetPlayer` in the controller, is dead code).

**The sources.** Read as files on `fork/1181dev` (ae3f6ab08; the module's last commit bfc12d0a1); no database was opened.
- `mr` = `modules/mod-event-mirage-raceway/src/event_mirage_raceway.cpp`: the enum `mr:9-40` (quests 50310 goblin test, 50312 gnome
  test, 50311 goblin real, 50313 gnome real, 50316 Race Against Time; spells 6601 Slow, 6600 Speed, 50061 Gnome car, 50062 Goblin car,
  20548 Root Self, 5162 Self Explosion; **unused**: 7084 Damage Car, 4051, 4050, 5134, text 50212 "already registered"; GO 1000039;
  race ids 1 real, 2 test; music 30215), the unused `SheepAcceptanceRadius` 4.4 `mr:42-43`, `GetQuestsForRace` `mr:45-55`,
  `GetMountForRacer` `mr:57-65`, the race tables `mr:67-87`, the race state `mr:88-116`, the checkpoint `mr:118-162`, the manager
  `mr:164-477` (load `mr:176-258`, spawn `mr:266-294`, start `mr:296-322`, end `mr:324-346`, update `mr:348-477`), the gossip texts
  `mr:485-489`, Daisy's gossip `mr:492-561`, Dolores's gossip `mr:563-608`, the speed-up `mr:610-643`, `INVISIBLE_TRIGGER_ID` 14495
  `mr:645` (unused), the sheep `mr:647-689`, the controller `mr:691-734`, the landing site `mr:736-768`, the factories and the quest
  accept `mr:770-818`, `AddSC` `mr:820-846`.
- `ldr` = `src/mod_event_mirage_raceway_loader.cpp` (option `mod-event-mirage-raceway.Enable`, default true; returns with a log
  line when false, else calls `AddSC_mirage_raceway()` and logs it); `cnf` = `conf/mod-event-mirage-raceway.conf.dist`
  (`Enable = 1`); `rdm` = the README (the code came from the core's `src/scripts/events/event_mirage_raceway.cpp`).
- `ct` = `creature_template` (base, and the refresh `sql/database_updates/world/20260510092659_world.sql`, the same values): 4507
  Daisy faction 35, `npc_flags` 3 (gossip, quest giver), `unit_flags` 768, `script_name` `npc_daisy`; 50533 Dolores faction 35,
  `npc_flags` 1, `npc_dolores`; 50513 Sheep level 30, faction 35, `unit_flags` 2, `movement_type` 1 (random), `flags_extra` 10,
  `npc_race_sheep`; 50537 Kogram Redcrag "Air Traffic Controller", `npc_flags` 2, `npc_landing_site`; 50529 / 50531 Gnome / Goblin
  Car Controller faction 114, spells 15283, 22863, 1953, 4079, `npc_car_controller`; 65143 Gnome Racing Car (display 2490), 65144
  Goblin Racing Car (display 18320), 65145 Invisible Driver (the mount and transform models). `gossip_menu_id` 0 and `ai_name` ''
  on every one: **no gossip menu, no EventAI, no `creature_spells`, no `conditions` today.**
- `got` = `gameobject_template` (`20260508192404_world.sql`): 1000039 type 5 "Purple Crystal" `go_race_checkpoint`; 1000051 type 5
  "Racetrack Speed Bonus" `go_speed_up`. `go` = `gameobject`: **one world spawn of 1000039**, guid 4010615, map 1 -8302.27
  -4348.28 -207.968 (Tanaris, the Caverns of Time), `spawntimesecs` 0; no spawn of 1000051.
- `cr` = `sql/base/tw_world_creature.sql` (map 1): Daisy guid 2574946 (-6201.48 -3903.23 -60.29, respawn 120 s), Dolores guid
  2555593 (-6254.59 -4011.57 -58.75, respawn 260 s), Jizzle Grikbot 50521 guid 2555590 (-6218.1 -3954.83 -58.29), Gregor Fizzwuzz
  50522 guid 2555591 (-6228.78 -3869.77 -57.51); `spawn_flags` 0 (not active) on all. No spawn of 50513, 50537, 50529, 50531.
- `mrc` = `miraclerace_checkpoint` (base): race 1, 19 points (id 1 the start -6206.02 -3901.59 -60.37 beside Daisy, id 19 the
  finish -6192.59 -3901.66, the loop between x -6432..-5650 and y -3784..-4216); race 2, 9 points on y -4012..-4018 from -6252.26
  (the start, 2 yd from Dolores) to -5786.09 (the finish, 468 yd from Dolores). `mrp` = `miraclerace_creaturespool`: race 1 63 sheep
  rows (chance 10-96), race 2 21 (chance 12-95, from 55 yd to 442 yd from Dolores). `mrg` = `miraclerace_gameobject`: race 1 15
  speed-ups (chance 20-98), race 2 6 (20-96).
- `ge` = `game_event` 161 "Mirage Race" (start 2017-01-02, end 2030-12-31, `occurence` 1, `length` 9999999999, holiday 0,
  `hardcoded` 1, not disabled, `required_phase` 0). No `game_event_creature`, `game_event_gameobject` or `game_event_quest` row on
  161 or on any entry of this sheet; none of the race spawns is an event spawn. `HE` = `src/game/GameEvents/HardcodedEvents.cpp:15`.
- `qt` = `quest_template` (base, then `20260507165648_world.sql`: MinLevel 28): 50310 "Goblin Engineering At Its Finest!" and
  50312 "Gnomes Are Genuine Inventors" (QuestLevel 60, `SpecialFlags` 2 event, reward items 50522 / 50523, XP 833, NextQuestInChain
  50311 / 50313); 50311 "Mirage Raceway: Goblin's Team" and 50313 "...: Gnome's Team" (PrevQuestId 50310 / 50312, `SpecialFlags` 3
  repeatable + event, reward 51004 Goblin Prize Box / 51005, XP 4000); 50316 "Race Against Time!" (`LimitTime` 110 s, `SpecialFlags`
  3, reward 51009 Daisy's Gift Box, XP 0). No race or class mask, no `RequiredCondition`. `qr` / `qi` = the quest relations: Jizzle
  50521 gives and takes 50310 / 50311, Gregor 50522 50312 / 50313, Daisy 4507 50316. `qs` = `quest_start_scripts` /
  `quest_end_scripts`: no row for 50310-50316 (base and every update).
- `nt` / `bt` = `npc_text` 90250-90257 (each on the `broadcast_text` of its own id): 90250 Daisy's default "The winner ain't the one
  with the fastest car, it's the one who refuses to lose.", 90251 Dolores's default "There's no secret. You just press the
  accelerator to the floor and steer left.", 90255 / 90256 "We are currently waiting for somebody to join the Goblin / Gnome team.",
  90257 "A race is currently in progress. Please wait for it to finish."; `bt` 66113 "Go ahead and queue for a race!". The other
  strings (the whispers, yells, "THREE" ...) are literals in the C++. The client is benilla: **every text, page and speaker below
  is unverified** until a first run reads it. `gm` = `gossip_menu`: no row uses 90250-90257.
- `st` = `spell_template`: 50061 / 50062 Gnome / Goblin Racing Car (aura 78 MOUNTED, misc 65143 / 65144; aura 32 mounted speed +150
  %, base points 149; aura 56 TRANSFORM to 65145; duration index 4 = **120 s**; `AuraInterruptFlags` 0x481800 = USE, MELEE_ATTACK,
  CHANGE_MAP, TELEPORTED; buff text "You are participating in the race."); 20548 Root Self (aura 26, 3 s); 6600 Salt Flats Racer
  Speed (aura 130 mounted speed always +30 %, 5 s); 6601 Salt Flats Racer Slow (aura 33 -15 %, 5 s); 5162 Self Explosion (INSTAKILL
  self + SEND_EVENT 524, no `event_scripts` row for 524); 4079 Cloaking (invisibility, 10 s). Durations from `SpellDuration.dbc`
  (4 = 120 s, 27 = 3 s, 28 = 5 s).
- `GE` = `GameEventMgr.cpp` (`CheckOneGameEvent` `GE:40-45`, `Update` `GE:622-683`: a hardcoded or disabled event is skipped).
  `Pl` = `Player.cpp` (`TeleportTo`: a near teleport beyond the visibility distance and every far teleport remove the TELEPORTED
  auras `Pl:2694-2695`, `Pl:2789`; `PrepareQuestMenu` `Pl:14491`, it clears the menu first; `AreaExploredOrEventHappens`
  `Pl:16027`). `SH` = `SpellHandler.cpp:320` (a GO use removes the USE auras). `Cmd` = `Commands.cpp:6527` (`.dismount` refused on
  the mount displays 2490 and 10318, "Mirage Raceway cars"). `Mp` = `Map.cpp:524` (the grid activation distance =
  `Visibility.Distance.Continents`, 250 in `mangosd.conf.dist.in`; a creature's AI runs only in active cells). `Ob` = `Object.cpp:2274`
  (`SummonGameObject`: respawn 25000, attached to a unit owner). `CH` = `CharacterHandler.cpp:787` and `Player.h:403`
  (`PLAYER_SALT_FLATS_RACER`, cleared at login, set by nothing). `PH` = `PetHandler.cpp:140` (a charmed 50529 / 50531 casts its
  spells with a 20 s cooldown). `SM` / `CM` = `ScriptMgr.h` / `Conditions.h` (the rows vocabulary of 8.2).

## 1. Inventory

### 1.1 Units, objects, texts (map 1)

| Entry | Name | Role | Spawn |
|---|---|---|---|
| 4507 | Daisy | the real race's manager, gossip, giver and ender of 50316 | guid 2574946, beside the loop's start |
| 50533 | Dolores | the test race's manager, gossip | guid 2555593, 2 yd from the line's start |
| 50521 / 50522 | Jizzle Grikbot / Gregor Fizzwuzz | givers and enders of 50310 + 50311 / 50312 + 50313 (world rows) | 2555590 / 2555591 |
| 1000039 | Purple Crystal | a checkpoint (summoned per race), and one unrelated world spawn 4010615 in Tanaris | summoned by the manager |
| 1000051 | Racetrack Speed Bonus | a speed-up (summoned per race by chance) | summoned |
| 50513 | Sheep | the track's hazard (summoned per race by chance, active objects, 300 s) | summoned |
| 50537 | Kogram Redcrag | the landing site greeter | none: dead code |
| 50529 / 50531 | Car Controllers | a teleport-follow helper | none: dead code |
| 65143 / 65144 / 65145 | the car models | mount and transform models of 50061 / 50062 | none (models only) |

### 1.2 The way in

Shimmering Flats, the racetrack south of Thousand Needles' lake bed. Every card hops by `.go xyz` to the giver or the manager (the
shortest legal way; a level 60 meets no hostile on the flats near the start). The premises are the quests: a test race needs
50310 or 50312 taken and not rewarded; a real race needs 50310 (or 50312) rewarded and 50311 (or 50313) taken; 50316 is offered only
after a test quest is rewarded.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Card |
|---|---|---|---|---|---|---|
| W1 | The loader registers only with `Enable` true; it logs "registered" or why not | `ldr` | none (rows need no loader) | nothing (a log read at the world's start) | E | - |
| W2 | Seven names registered; Daisy and Dolores run `npc_race_manager` | `mr:820-846`, `ct` | rows world: no script, no `ai_name`: the core's default AI | `.npc aiinfo` on Daisy in Setup (recorded) | M | all three |
| W3 | Race data loaded per manager AI from the three `miraclerace_*` tables (cleared first); none found logs "Can't initialize race data" and no race can start | `mr:176-258`, `mrc`, `mrp`, `mrg` | the rows carry the points in their own scripts (R1) | the summons of S6 (their places are the table rows) | E | - |

### 1.4 Booking, "Q" (the gossip)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | Daisy's page: text 90250; when no race runs at Daisy, the player is in no queue and the real queue holds fewer than 2: "I'll join the Goblin's Team." if 50310 rewarded and 50311 incomplete (text 90255), "I'll join the Gnome's Team." if 50312 rewarded and 50313 incomplete (text 90256; both conditions: both options, text 90256) | `mr:492-517` | none today: no menu (D1) | the page's text and options (gossip read) | M | D1 | mr-real-race |
| Q2 | Real queue full (2) and no race at Daisy: text 90257, no join option | `mr:515-518` | none | not reachable by a card: the start comes in the same manager tick as the second join | E | D1 | - |
| Q3 | "I want to leave the race queue." while in the real queue and a test quest rewarded; it removes him, no whisper | `mr:521-526`, `mr:553-556` | none | Pali's page after his join, the option, his page again with the join option back | M | D1 | mr-real-race |
| Q4 | A join whispers "Get ready! Shimmering Flats race event is about to start! Make haste if you wish to attend!" and adds him to the real queue; the gossip closes | `mr:540-558` | none | the whisper (chat) | M | D1 | mr-real-race |
| Q5 | Daisy's quest menu (50316 to take or turn in) is sent only when a test quest is rewarded (the core clears the menu first, no double) | `mr:528-533`, `Pl:14491` | none: the core shows 50316 to everyone (D2) | the quest list on Daisy's page before and after the premise | M | D2 | mr-real-race |
| Q6 | Accepting 50316: Daisy says 66113 "Go ahead and queue for a race!" | `mr:794-800`, `bt` | none (`qs` empty) | the say (chat) | M | D3 | mr-real-race |
| Q7 | While a race runs at Daisy her page stays 90250 with no option (not 90257) | `mr:496`, `mr:535` | none | Pali's click on Daisy during the race | M | D1 | mr-real-race |
| Q8 | Dolores's page: text 90251; not queued and no race at her: "I want to test drive the Goblin team's racecar." if 50310 not rewarded and incomplete, "I want to test drive the Gnomish team's racecar.." (two dots) for 50312 the same; a race at her: text 90257 | `mr:563-588` | none today (D1) | the page's text and its one option | M | D1 | mr-test-race |
| Q9 | A test drive whispers "You are registered for a test race." and adds him to the test queue; no leave option exists | `mr:590-608` | none | the whisper | M | D1 | mr-test-race |
| Q10 | The team chosen does not pick the car: the car is the goblin one when the race's goblin quest is incomplete, else the gnome one | `mr:57-65` | - | the car aura of each racer (S2) | M | - | mr-test-race, mr-real-race |

### 1.5 The start, "S"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| S1 | Each manager tick with no race running: queued guids not on the map are pruned; the race starts when the queue holds its count (Daisy 2, Dolores 1) | `mr:354-372`, `mr:770-781` | none | the start within one tick of the last join (the car aura, S2) | M | D4 | all three |
| S2 | Each racer: `CombatStop`, mount and transform auras removed, the car cast (triggered), `NearLandTo` the race's start point (y + 2 / - 2 by order, facing pi times the race id), Root Self 20548 (3 s) | `mr:296-315`, `st` | none | `.list auras` (car, root), a `.gps` probe at the start point | M | D4 | all three |
| S3 | "THREE" as an area trigger message and the race music 30215 to each racer | `mr:316-317` | none; rows have no area trigger message (core request C2) | the message (client UI info event, unverified) and the music (recorded) | M | D5 | mr-test-race, mr-real-race |
| S4 | The countdown: "TWO" at 1 s, "ONE" at 2 s, "THE RACE HAS BEGUN" at 3 s; **its index is never reset**, so only the first race after the manager AI was made shows them (module defect 2) | `mr:400-442`, `mr:264` | none | the three messages after the first start, none after the second (recorded) | M | D5 | mr-test-race, mr-real-abandon |
| S5 | A queued racer far away is teleported from anywhere on map 1; he is not checked for life, a taxi or a fight. Beyond the visibility distance the teleport removes the car just cast (TELEPORTED), so the race is cancelled at once (module defect 5) | `mr:309-314`, `Pl:2694-2695` | none | Pali booked 400 yd away: his "cancelled" yell at once (recorded) | M | D4 | mr-real-abandon |
| S6 | The race's objects: the checkpoints 1..N-1 (race 1: 18, race 2: 8) as 1000039 attached to the manager; each sheep row by its chance as a 300 s timed summon, an active object; each speed-up row by its chance | `mr:266-294`, `Ob:2274` | none | the wire creates (`seen` 1000039 at each point, 50513 and 1000051 at their rows) | M | D6 | mr-test-race, mr-real-race |

### 1.6 The checkpoints, "K"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| K1 | A checkpoint marks its index for every racer of every running race within 15 yd, once, and is destroyed for him alone (the others still see it) | `mr:135-160` | none; rows keep no per-player bit mask (core request C1) and cannot hide an object for one player (D7) | the wire `gone` of each crystal within 15 yd, eight / eighteen in the drive | M | D7 | mr-test-race, mr-real-race |
| K2 | A checkpoint removes itself when no race runs anywhere (its own race may have ended while the other race runs: it stays and still counts) | `mr:126-132` | none | the crystals' `gone` within about 2 s of a cancel | M | D6 | mr-test-race |
| K3 | **The world spawn 4010615 of 1000039 in the Caverns of Time** runs the same script with index 0: it removes itself at its first update while no race runs (module defect 1) | `mr:126-132`, `go` | rows world: it stays | not a card's subject (Tanaris); recorded by a the lab read (open check 3) | U | D8 | - |
| K4 | Both races at once: a race-1 crystal (index up to 18) writes past a race-2 racer's 9-entry vector, and a race-2 crystal marks a race-1 racer's first indices (module defect 4) | `mr:135-150`, `mr:305` | - | not run: the cards keep the two races apart ("not with") | U | - | - |

### 1.7 The speed-ups "B" and the sheep "H"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| B1 | A speed-up casts 6600 (+30 %, 5 s) on every racer within 5 yd and is destroyed for him; it is cast again every tick he stays within 5 yd (nothing records who took it) | `mr:622-640` | none | `.list auras` 6600 after the pass, the `gone` of that speed-up | M | D9 | mr-test-race, mr-real-race |
| B2 | A speed-up removes itself when no race runs anywhere | `mr:616-621` | none | its `gone` after the finish | M | D6 | mr-test-race |
| H1 | A sheep within 3 yd of a racer without Cloaking 4079: Slow 6601 (-15 %, 5 s) on him, the sheep casts 5162 at its place (it dies), it despawns 1 s later | `mr:662-686` | none | "Sheep dies." (count the dies lines), 6601 on One | M | D10 | mr-test-race |
| H2 | A sheep despawns at its first tick with no race running | `mr:656-661` | none | the sheep's `gone` after the cancel | M | D6 | mr-test-race |
| H3 | The sheep walks at random (`movement_type` 1) and is an active object: it keeps the cells within 250 yd running, the only thing that keeps Dolores's AI running when the racer is far (S6, E5) | `ct`, `mr:280`, `Mp:524` | - | not apart (E5's read) | E | - | - |
| H4 | 4079 Cloaking spares a racer (the controller's spell; no racer can have it) | `mr:674` | - | none: unreachable | U | - | - |

### 1.8 The end, "E"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| E1 | A racer with no car aura (buff cancelled, expired after 120 s, removed by a GO use or a far teleport): the manager yells "$n cancelled the race!" and ends the race with no credit | `mr:386-392`, `st` | none | One cancels the car buff: the yell, then E3 | M | D4 | mr-test-race, mr-real-abandon |
| E2 | A racer missing from the map or dead: the race ends with no credit and no "cancelled" yell | `mr:380-385` | none | Pali `.die` in the race: only "The race has ended!" | M | D4 | mr-real-abandon |
| E3 | Every end: "The race has ended!" (yell, 300 yd), the cars and the root removed from every racer on the map, the queue and the marks cleared | `mr:324-346` | none | the yell, `.list auras` after it | M | D4 | all three |
| E4 | The winner: every racer with every mark set gets "$n has won the race!" (yell) and the 50316 credit; several in one tick all win (module defect 6) | `mr:444-470` | none | One's finish: the yell (race 1), `.quest status 50316` | M | D4 | mr-real-race |
| E5 | The finish is seen only while the manager's cell runs: the line's finish is 468 yd from Dolores (beyond the 250 yd activation), so the test race ends at the finish only while a living sheep (an active object) keeps her cell running; else the racer waits until his car expires, and then it is a cancel (module defect 7) | `mr:348-477`, `Mp:524`, `mrp` | none | the end within 2 s of the last crystal in mr-test-race (the card leaves the near sheep alive, 5.1) | M | D4 | mr-test-race |
| E6 | The win's yell from Dolores does not reach the racer at the line's finish (468 yd, yell range 300): the test racer hears neither "has won" nor "has ended" | `mr:327`, `mr:464` | - | recorded: no such line in the finish window | M | - | mr-test-race |
| E7 | The credit: on a win **every racer still in his car** gets both quests of the race's pair (the loser too; one race can complete both teams' quests; module defect 3) | `mr:332-342`, `mr:45-55` | none | `.quest status 50311` on One and `50313` on Pali (the loser) | M | D4 | mr-real-race, mr-test-race |
| E8 | The car lasts 120 s from the start, the root takes 3 of them; the loop's shortest legal line through the 15 yd crystals is about 1962 yd, 112 s at the car's 17.5 yd/s: a lap without speed-ups ends 5 s before the car does; 50316's limit (110 s from the accept) is shorter than a plain lap (module defect 8) | `st`, `mrc`, `qt` | - | the lap's time (recorded), 50316's status | M | - | mr-real-race |

### 1.9 Dead code, "X"

| # | Mechanic | C++ | Why dead | Class |
|---|---|---|---|---|
| X1 | `npc_landing_site`: a player within 200 yd on mount 18510 without 130: a say "Ugh, another one… Welcome to tha Mirage Raceway, $N!", a whisper naming Jizzle and Gregor, a salute; no cooldown (spam if it ever lived) | `mr:736-768` | 50537 has no spawn and nothing summons it; card mr-landing-site summons it | M |
| X2 | `npc_car_controller`: every 3 s teleports itself to its target player, 7 yd below | `mr:691-734`, `PH` | 50529 / 50531 have no spawn and nothing summons them; nothing calls `InformGuid`; card mr-landing-site reads the binding only | U |
| X3 | The unused enum values (7084, 4051, 4050, 5134, 50212, 14495), `SheepAcceptanceRadius` 4.4, two `printf` lines (one live at `mr:146`, to the server's stdout per crystal pass), the `&` for `&&` at `mr:576` (harmless with bools) | `mr:9-43`, `mr:130`, `mr:146`, `mr:576` | not called | E |
| X4 | `PLAYER_SALT_FLATS_RACER` (core) is cleared at login and set by nothing | `CH` | the module never sets it | E |

### 1.10 The events, "G"

| # | Mechanic | C++ | Rows | Card reads | Class | Card |
|---|---|---|---|---|---|---|
| G1 | Event 161 "Mirage Race" is hardcoded: the game-event pass skips it, `HardcodedEvents.cpp` has no class for it: it never starts or stops anything | `ge`, `GE:622-683`, `HE` | the same rows on both modes | none | E | - |
| G2 | No `game_event_*` row touches the race: Daisy, Dolores, the givers and the quests are always there | `ge` | the same | the Setup finds them | E | - |
| G3 | The race state is static in the module (three maps) and lost at a restart; nothing is saved | `mr:88-96` | the rows' state (R1) is on Daisy, Dolores and the players (object data, unit lists), lost at a respawn or logout | none | E | - |

**The event in the lab.** No card starts or stops `game_event` 161 (it does nothing). A card's "event" is the race: it starts by
the card's gossip and ends in the card (a win, a cancel or a death). **Already running:** a race at the same manager (another player
on w1 / w2) hides the join options (Q1, Q8): the card's Book step then fails with the page text 90257 / 90250 named, and the verdict
says the world was busy. **Stops in the middle:** the race ends by the car's 120 s at the latest. **Left after the Restore:** the
crystals, speed-ups and sheep remove themselves at their first tick with no race running anywhere (K2, B2, H2); no saved variable,
no world state. The Restore reads Dolores's / Daisy's page (no race text) to prove it.

### 1.11 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | No booking at all on a rows world: Daisy and Dolores have `gossip_menu_id` 0 | the gossip of Q1-Q9 | the core's empty greeting (no menu row) | missing rows | Q1, Q3, Q4, Q7, Q8, Q9 |
| D2 | 50316 offered to everyone at Daisy | hidden until a test quest is rewarded | always offered | missing rows (`quest_relation_condition`) | Q5 |
| D3 | No say at the 50316 accept | 66113 | none | missing rows (`quest_start_scripts` 50316) | Q6 |
| D4 | No race: no start, cars, end, win or credit | S1-S2, E1-E7 | nothing | missing rows | S1, S2, E1-E7 |
| D5 | The countdown messages | area trigger messages, TWO / ONE / BEGUN only after the first race | R1: a client notification (C2), every race | core gap + module defect | S3, S4 |
| D6 | The race's objects | S6, K2, B2, H2 | none; R1 summons them | missing rows | S6 |
| D7 | A passed crystal | vanishes for that racer only; marks in any order | R1: stays visible; marks only in order (C1) | core gap | K1 |
| D8 | The Tanaris crystal 4010615 | removed by the module | stays | module defect 1 (rows right) | K3 |
| D9 | A speed-up | recast every tick within 5 yd, vanishes for him | R1: cast at the trigger's tick (1.25-1.35 s) | tick | B1 |
| D10 | A sheep's touch | each AI tick | R1: an OOC LOS event (its own repeat) | tick | H1 |

### 1.12 Other Mirage Raceway content (not this module: out of scope)

| What | Where | Why out |
|---|---|---|
| The quest givers Jizzle 50521 and Gregor 50522, their quests' texts and rewards (items 50522, 50523, 51004, 51005, 51009) | world rows (`qt`, `qr`, `qi`, `item_template`) | world rows on both modes; the cards use them as premises and turn-ins only |
| The spectators 50523-50526, the drink vendors Greenix Oiljuices 50534 and Mek Sparkshake 50535, the training dummy 50515 | `cr`, `npc_vendor` | world rows, no script |
| 50315 "Gadgetzan Times: BREAKING NEWS!" (Fara 50530 / Tansy 50760) | `qt` | not called by the module |
| The old Blizzard Shimmering Flats race texts (1452, 1508, 1537, 1538, 2968-2971 ...) | `broadcast_text` | not used |
| The core's `.dismount` refusal for the car displays (`Cmd`) | core | core command, noted (core note 1) |

### 1.13 Under the loaded module (what R1's rows do on a C++ world)

The C++ world keeps `script_name`: Daisy's and Dolores's gossip hooks return true, so R1's gossip menus are never shown and its
option scripts never run; the sheep's script AI is chosen before `ai_name` (R1's EventAI on 50513 is inert there). R1's quest start
script on 50316 would add a second say on a C++ world: **R1 must not ship `quest_start_scripts` 50316 while the module is loaded**,
or the say is the module's alone (DECISIONS 4). R1's `quest_relation_condition` on Daisy-50316 acts on both modes (the module's
hook already hides the menu; the condition is the same rule): no double.

## 2. Existing cards (read)

No flat card (`Claude outputs/karty/test/*.toml`) and no `test-cases/**` card covers the module. Every hit of the grep (entries
4507, 50533, 50513, 50537, 50529, 50531, 1000039, 1000051, 50310-50316, "Mirage", "Raceway", "Daisy", "Dolores", "race",
"Shimmering") is another subject:

| Hit | What it is | Verdict |
|---|---|---|
| `b221.toml` | Venoxis's entry 14507 | keep: not this module |
| `test-cases/Darkshore/.../ds-therylune-lost`, `ds_cards.py`, `ds_floor.tsv` | the coordinate 4507.53 | keep: a number |
| `test-cases/Scholomance/.../so-malicia`, `so_cards.py` | the number 10505 / 14507 in another sense | keep: a number |

Nothing to rewrite or delete. **Prefix:** `mr-` is free in `test-cases/` (MAP.tsv, INDEX.md, every card folder), in the flat
cards and in the generators. The generator is `test-cases/Mirage-Raceway/mr_cards.py`.

## 3. Gap classes (every E and U line)

| Class | Rows |
|---|---|
| E, reading of rows that act on both modes | W3, G1, G2, G3, X3, X4 |
| E, the same code shape measured elsewhere | Q2 (Q1's branch), H3 (E5) |
| E, a log read | W1 |
| U, dead code | X2, H4 |
| U, not reachable or kept apart on purpose | K3 (Tanaris, a the lab read), K4 (both races at once, the cards forbid it) |

## 4. Party

| Card | Lead | Second | Why |
|---|---|---|---|
| mr-test-race | One | - | neutral content (a goblin and gnome event on the Shimmering Flats, faction 35 managers, no race mask): One |
| mr-real-race | One | Pali | the real race needs two players (`mr:777`): Pali, the Alliance second seat |
| mr-real-abandon | One | Pali | the same two-player start |

### 4.1 Character and faction

One and Pali at level 60, `.gm off` for the race (a GM is sent every object and `.gm on` changes nothing the race reads, but the
crystals' `gone` must be read as a player's; after a `.gm off` wait 2 s for the visibility pass). No fight: the sheep (faction 35,
`unit_flags` 2) never attack; Self Explosion kills only the sheep. No `.god`. The racers must not use any GameObject in a race (USE
removes the car, `SH`) and must not `.go` in a race (a far teleport removes it, S5).

## 5. Card plan (3 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| mr-test-race | `Mirage-Raceway` | One | i1 / i2 / w2 | i3 / w1 | Setup; Book; Start; Cancel; Rebook; Drive; Finish; Turn-in; Restore | W2, Q8, Q9, Q10, S1, S2, S3, S4, S6, K1, K2, B1, B2, H1, H2, E1, E3, E5, E6, E7 | about 5 min |
| mr-real-race | `Mirage-Raceway` | One | i1 / i2 / w2 | i3 / w1 | Setup; Pages; Book; Start; Lap; Finish; Turn-in; Restore | W2, Q1, Q3, Q4, Q5, Q6, Q7, Q10, S1, S2, S3, S6, K1, B1, E3, E4, E7, E8 | about 6 min |
| mr-real-abandon | `Mirage-Raceway` | One | i1 / i2 / w2 | i3 / w1 | Setup; Far; Rebook; Death; Restore | W2, S1, S2, S4, S5, E1, E2, E3 | about 4 min |

One card per subject for both modes: no `-cpp` twin; every clause expects the C++ value. **Why three:** the test race is one
player at Dolores (the line, the sheep, the cancel); the real race needs two players and holds 50316 and the lap's timing; the
abandon paths (a far racer, a death) would spoil the lap's card if folded in.

Expected:
- Green on C++, except the clauses that read a module defect (S4's missing countdown after the first race, S5's cancel at once,
  E6's silent finish, E7's loser credit, E8's lap time), which are **recorded**, not expect-failed (8.2).
- **Red on rows today** from Book on: no gossip option exists (D1). Every clause from Book on carries a per-world `expect_fail` on
  i3 / w1 naming R1; K1's per-player `gone` (D7) and S3 / S4's message form (D5) carry a second one naming C1 / C2, kept after R1
  until they land. W2's recorded `.npc aiinfo` and the Setup are green on both.
- Q5's quest list before the premise: on rows 50316 shows (D2) until R1.

**Split across worlds:** yes; each card is one file run on a C++ world and on a rows world. **Within one world:** the race state is
the manager's: mr-real-race and mr-real-abandon both use Daisy ("not with mr-real-abandon" / "not with mr-real-race"); mr-test-race
uses Dolores, and both races at once write past a vector (K4): every card says "not with" the other two. None is "alone on its
world": no global state (no event clock, no restart, no world-wide command). **No cut into sub-cards:** each card is one subject
under 10 min.

### 5.1 Card spec

Build them with `test-cases/Mirage-Raceway/mr_cards.py`, copying as they stand the bag scan `bag` of
`test-cases/Gnomeregan/gn_cards.py`, the `.list auras` read of `test-cases/Stratholme/st_cards.py`, the `gps_probe` of
`test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait), the gossip click and the
quest accept / turn-in of the newest zone generator (Silithus), and the second-seat login of the newest two-player card generator.

Each card's `[card]`:
- `dungeon = "Mirage-Raceway"`, `family = "mr"`, `suites = ["Mirage-Raceway"]`, `covers = ["modules/mod-event-mirage-raceway/",
  "sql:world.creature_template:4507,50533,50513", "sql:world.gameobject_template:1000039,1000051",
  "sql:world.quest_template:50310,50311,50312,50313,50316", "sql:world.miraclerace_checkpoint", "sql:world.miraclerace_creaturespool",
  "sql:world.miraclerace_gameobject"]`;
- `depends` = `core:modules/mod-event-mirage-raceway/`, `rows:<stamp of mr-rows>` (once R1 has its dated update), `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2, recorded), the `expect_fail`s,
  "no world-wide command: runs on all five worlds", the "not with" list, and the `Lead faction:` line.

The marks: `b` the booking whisper (or the gossip choice on rows), `s` the start (the car aura's arrival in the client, stamped
in the client by the watcher frame's `UNIT_AURA` on `player`, armed first), `c` the cancel, `f` the last crystal's pass (the
client's own position stamp when `trt walk` reaches the finish point), `e` the end, `q` a quest read. Windows close on the end mark
of their step. No `wait_for` on a line the rows world never sends (the whispers, yells and messages): the steps wait by clock from
their mark, with a FALLBACK plain wait.

#### mr-test-race (One; Dolores)

`Lead faction: One (neutral content).` Not with mr-real-race, mr-real-abandon.

1. **Setup.** `.gm off`; `.quest remove 50310`, `.quest remove 50312` (a clean slate), `.quest status 50310` = none (premise).
   `.go xyz -6215.0 -3952.0 -58.3 1` (3 yd from Jizzle). Click Jizzle, accept 50310 ("Goblin Engineering At Its Finest!"); `.quest status 50310` = incomplete.
2. **Book.** `trt walk` to Dolores (about 65 yd: -6250.0 -4010.0). `.npc aiinfo` on Dolores (W2, recorded). Click her: the page
   text 90251 and one option, the goblin test drive (Q8; the gnome option absent: 50312 not taken). Choose it: mark `b`; the
   whisper "You are registered for a test race." in `b..b+2` (Q9).
3. **Start** (S1, S2, S3, S6, Q10). In `b..b+2`: the aura 50062 (the goblin car, not 50061) and 20548 on One (`.list auras`), mark
   `s`; a `.gps` probe in `s..s+3`: within 3 yd of (-6252.26, -4011.71 ± 2) (the line's start); the message "THREE" (recorded: the
   client's UI info event, unverified); the wire creates of eight 1000039 within 2 yd of the eight points 2-9 in `s-1..s+3`; the
   sheep and speed-up creates recorded with their guids (their count is random). The countdown TWO / ONE / BEGUN at `s+1`, `s+2`,
   `s+3` (S4): **recorded** (it shows only if this is Dolores's first race since her AI was made).
4. **Cancel** (E1, E3, K2, B2, H2). At `s+4` (the root is over) cancel the car buff by `CancelPlayerBuff` on its index (a
   player's right-click): mark `c`. In `c..c+2`: Dolores yells "One cancelled the race!" then "The race has ended!" (One stands 2
   yd from her); 20548 and the car gone (`.list auras`); `.quest status 50310` = incomplete (no credit). In `c..c+4`: the wire
   `gone` of every crystal, speed-up and sheep guid of step 3 (the visibility pass: 2 s plus a tick).
5. **Rebook** (S4). Click Dolores, choose the goblin test drive: mark `b2`, the whisper, the car and the root in `b2..b2+2`, mark
   `s2`; the eight crystals again. **Recorded:** no "TWO", "ONE" or "THE RACE HAS BEGUN" in `s2..s2+5` (module defect 2).
6. **Drive** (K1, B1, H1). At `s2+3` `trt walk` along a line the generator computes and prints: within 12 yd of each crystal
   point 2-9 (inside the 15 yd), through the speed-ups at (-6070, -4015) (81 %) and (-5999, -4017) (96 %) and the sheep at (-5835,
   -4012) (89 %), and as far as the crystals allow (8 yd where they can) from every sheep row with x below -6004 (within 250 yd of
   Dolores: those sheep keep her cell running, E5); the generator asserts the crystal distances and prints the closest pass per
   sheep row. The sheep wander (`movement_type` 1), so a touch on the way is possible: the dies count says which. Judged: each crystal's `gone` (eight) in `s2..f`; the 6600 aura within 1 s of
   each speed-up pass where that speed-up's create was seen (else cannot_judge for that one); "Sheep dies." once and 6601 on One in
   the 1 s after it, if the 89 % sheep's create was seen. Count the dies lines: no other sheep dies.
7. **Finish** (E5, E6, E7). Mark `f` at the last point. In `f..f+2`: the car and the root gone (`.list auras`); `.quest status
   50310` = complete. **Recorded:** no "has won" or "has ended" line in `f..f+3` (E6: 468 yd from Dolores, beyond the yell). If the
   car is still on at `f+3` the clause names module defect 7 (Dolores's cell asleep); recorded: how many of the sheep with x below
   -6004 the wire still shows at `f`.
8. **Turn-in.** `.go xyz -6215.0 -3952.0 -58.3 1` (the race is over); click Jizzle, turn in 50310: item 50522 in the bags (bag
   scan), 50311 offered (not taken).
9. **Restore.** `.quest remove 50310`, `.quest remove 50311`; destroy 50522 (the bag scan's delete); `.go xyz -6250.0 -4010.0
   -58.7 1`, a `gps_probe`, then click Dolores: page 90251 with no option, and no 1000039 / 50513 create on the wire (nothing left
   running). Close the gossip.

#### mr-real-race (One + Pali; Daisy)

`Lead faction: One (neutral content); Pali the second seat.` Not with mr-real-abandon, mr-test-race.

1. **Setup.** Both `.gm off`; on both `.quest remove` 50310, 50311, 50312, 50313, 50316. One: `.go xyz -6215.0 -3952.0 -58.3 1`,
   click Jizzle, accept 50310, `.quest complete 50310` (an event objective, no counter), turn it in, accept 50311; `.quest status
   50311` = incomplete. Pali: `.go xyz -6226.0 -3869.0 -57.5 1`, click Gregor, accept 50312, `.quest complete 50312`, turn in,
   accept 50313; `.quest status 50313` = incomplete. Both `.go xyz -6204.0 -3905.0 -60.3 1` (3 yd from Daisy). `.npc aiinfo` on
   Daisy (W2, recorded).
2. **Pages** (Q1, Q3, Q5). Pali clicks Daisy: text 90256, the option "I'll join the Gnome's Team." and no goblin option; 50316 in
   the quest list. Choose the join: the whisper "Get ready! ..." (Q4). Pali clicks again: 90250, the option "I want to leave the
   race queue."; choose it (no whisper); clicks again: the join option back; joins again (the whisper). Close.
3. **Book** (Q6). One clicks Daisy: text 90255, the goblin option, 50316 in the list; accept 50316 ("Race Against Time!"): Daisy's
   say "Go ahead and queue for a race!" in 2 s; mark `a` (the accept). One clicks again and joins the goblin team: mark `b`.
4. **Start** (S1, S2, S3, S6). In `b..b+2`: One has 50062, Pali 50061 (the gnome car: 50311 not taken by him), both 20548; mark
   `s`; `.gps` probes: One and Pali within 3 yd of (-6206.02, -3901.59 ± 2); "THREE" (recorded); the wire creates of 18 crystals at
   the points 2-19; sheep and speed-ups recorded by guid.
5. **Lap** (K1, B1, Q7). At `s+3` One `trt walk`s the cut line the generator computes: each crystal's point moved toward the inside
   of its turn by 12 yd (inside the 15 yd), through the speed-ups of 98 %, 94 %, 93 % and 90 % when they lie within 25 yd of that line
   (the generator says which). Pali stays at the start; at `s+10` Pali clicks Daisy: page 90250, no option (Q7), closes. Judged:
   each crystal's `gone` (18) for One in `s..f`; 6600 on One after each speed-up pass (create seen). The walk must reach the finish
   by `s+116`.
6. **Finish** (E3, E4, E7, E8). Mark `f` at the last point. In `f..f+2`: Daisy yells "One has won the race!" then "The race has
   ended!"; both cars and roots gone; `.quest status 50311` on One = complete; **recorded:** `.quest status 50313` on Pali =
   complete (the loser's credit, module defect 3); the lap time `f - s` (E8). `.quest status 50316` on One: complete if `f - a` is
   under 110 s, else failed (DECISIONS 1).
7. **Turn-in.** One turns in 50316 at Daisy if complete (51009 in the bags); `.go` to Jizzle, turns in 50311 (51004). Pali's
   turn-in is the same path (not done).
8. **Restore.** On both `.quest remove` 50310-50313, 50316; destroy 50522, 50523, 51004, 51009 (bag scan); `.go` to Daisy, a
   `gps_probe`, One clicks Daisy: no race text, the join option absent (no quest premise), no crystal create on the wire.

#### mr-real-abandon (One + Pali; Daisy)

`Lead faction: One (neutral content); Pali the second seat.` Not with mr-real-race, mr-test-race.

1. **Setup.** As mr-real-race 1 (no 50316).
2. **Far** (S5, E1, E3). Pali joins at Daisy (the whisper), then `.go xyz -5800.0 -3600.0 -60.0 1` (about 500 yd away, on map 1)
   and a `gps_probe`. One joins: mark `b`. In `b..b+2`: Pali back at the start (`.gps`), Daisy yells "Pali cancelled the race!"
   and "The race has ended!"; no car on either at `b+3`. **Recorded** (module defect 5).
3. **Rebook** (S1, S4). Pali clicks Daisy (he stands at the start now) and joins; One joins: mark `s`. The cars, the root; **recorded:**
   no TWO / ONE / BEGUN in `s..s+5` (module defect 2: the countdown ran in the first race of this AI or not at all).
4. **Death** (E2, E3). At `s+5` Pali `.die` on himself (a GM premise: a racer who dies), mark `d`. In `d..d+2`: "The race has
   ended!", no "cancelled" line (a `.gps` probe in the window so it is not silent), One's car gone; `.quest status 50311` on One =
   incomplete.
5. **Restore.** `.revive` on Pali; on both `.quest remove` 50310-50313; destroy 50522, 50523 (bag scan); One clicks Daisy: no race
   text; no crystal create.

## 6. Open checks (the lab, read-only)

1. Is the Tanaris crystal 4010615 still in the map on i1 / i2 (`.go object` near -8302 -4348 -208, a `gameobject` read): module
   defect 1 removes it at its first update; on i3 / w1 it stays.
2. The lab's `Visibility.Distance.Continents` and `ListenRange.Yell` on every world (E5, E6 and S5 depend on 250 and 300).
3. Whether a player's `CancelPlayerBuff` removes the car on benilla (the aura is positive and cancellable by its template; a
   first run confirms).
4. Whether the area trigger message reaches benilla's UI as an info message the watcher can read (S3).
5. `mangosd` stdout on i1 / i2 during a race: the `printf` line per crystal (X3) goes to the console log, not the error log; the
   cards' `forbid_err` must not read it as an error.

## 7. Notes for the first runs, lab questions

- Pick a time when no other player races (w1 / w2): Daisy's queue is shared by the whole map. A busy page fails the Book step,
  named.
- The lap is tight (E8): if the first C++ run cancels at 120 s, rerun once with the cut line at 14 yd before changing anything.
- A sheep within 3 yd costs 15 % for 5 s (about 0.75 s on the lap): the lap's line keeps 6 yd off the sheep rows.
- Count "dies" lines for the sheep, not "You have slain".

## 8. Coverage check (Opus)

### 8.1 Every row to its card

| Row | Card |
|---|---|
| W2 | all three (recorded) |
| Q1, Q3, Q4, Q5, Q6, Q7 | mr-real-race |
| Q8, Q9 | mr-test-race |
| Q10, S2, S1, E3 | all (each) |
| S3, S6, K1, B1 | mr-test-race, mr-real-race |
| S4 | mr-test-race, mr-real-abandon |
| S5, E2 | mr-real-abandon |
| K2, B2, H1, H2, E5, E6 | mr-test-race |
| E1 | mr-test-race, mr-real-abandon |
| E4, E8 | mr-real-race |
| E7 | mr-real-race, mr-test-race |

### 8.2 Module defects and rows defects

**Module defects** (numbered; the fix is for the module, R1 copies the fixed behaviour once it lands):
1. **The Tanaris crystal is removed** (medium): the world spawn 4010615 of 1000039 runs `go_race_checkpoint` and removes itself
   while no race runs (K3). Fix: give the checkpoint its own entry, or remove only a crystal the manager summoned (owner check).
2. **The countdown shows once per AI** (low): `m_countdownCount` is set to 0 only at construction (`mr:264`). Fix: reset it in
   `StartRace`.
3. **The loser is credited** (medium): `EndRace(true)` credits both quests of the pair to every racer still in his car (`mr:332-342`);
   one race can complete both teams' quests, and 50311 / 50313 are repeatable. Fix: credit only the winners (pass the winners to
   `EndRace`), and only the quest of his team.
4. **Two races at once** (medium, undefined behaviour): every crystal marks every running race's racers by its own index
   (`mr:135-150`): an index past a 9-entry vector writes out of bounds; a race-2 crystal marks a race-1 racer's points 1-8 (a
   shortcut); a race's crystals outlive it while the other race runs. Fix: store the race id on the crystal and mark only that race.
5. **A booked player is pulled from anywhere** (medium): `StartRace` teleports every queued player on map 1 with no life, taxi or
   fight check and no null check (`mr:309`); the car is cast before the teleport, so a far racer loses it at once (TELEPORTED) and
   the race is cancelled. Fix: drop the far, dead or flying from the queue at the start; teleport before casting the car.
6. **Several winners** (low): every racer complete in the same tick wins and gets 50316 (`mr:444-470`). Fix: the first only, or
   accept it as design.
7. **The test finish sleeps** (medium): the manager's AI runs only in an active cell; the line's finish is 468 yd away, so the win
   is seen only while a sheep keeps her cell alive (E5). Fix: make the manager an active object for the race
   (`SetActiveObjectState(true)` in `StartRace`, false in `EndRace`).
8. **The timing** (low, design): the car's 120 s against a 115 s best lap and 50316's 110 s from the accept (E8). Fix: a longer car
   duration (a spell_template change) or a longer quest limit; or design (DECISIONS 1).
9. **Speed-up and noise** (low): a speed-up is recast every tick within 5 yd (B1); the live `printf` per crystal (X3); the dead
   structs (X1, X2) and constants. Fix: remember the takers; delete the `printf`s and the dead code.

**Core notes:** 1. `.dismount` refuses the gnome car's display 2490 but not the goblin car's 18320 (`Cmd`). 2. `PLAYER_SALT_FLATS_RACER`
is never set (`CH`). 3. Event 161 is a hardcoded event with no class (`HE`): harmless, could be deleted.

**Rows defects:** none written yet (no rows exist). The rows world today has no race at all (D1-D6).

**The rows package plan R1** (`mr-rows`, id block **5502901-5502999**):
- **The block is free:** `git grep` of `55029[0-9][0-9]` on `fork/1181dev` in `sql/`, `modules/` and `src/`: no hit; no
  `test-cases/*/SHEET.md` on `fork/tc/cards-new-way` uses it (the nearest is Scourge Invasion's 5502701-5502799; the only higher `550xxxx` number in them is 5505024, a spell attribute value); no package under
  `Claude outputs/d6-wip/` uses it; 5502999 is below 16777215.
- **Gossip:** `gossip_menu` 5502901 (Daisy: text 90250 default, 90255 / 90256 / 90257 by condition) and 5502902 (Dolores: 90251,
  90257), every text an existing `npc_text` page (no new page needed); `gossip_menu_option` rows for the two joins, the leave and the
  two test drives with the conditions of Q1, Q3, Q8 (QUESTREWARDED 8, QUESTTAKEN 9, a race-running map event 36, the queue count on
  object data 71); `creature_template.gossip_menu_id` 4507 → 5502901, 50533 → 5502902.
- **The queue:** Daisy's unit list 0 (`UNIT_LIST` 188 add / remove) and a count on her object data 0 (`SET_OBJECT_DATA` 114 add);
  Dolores the same; the start when the count reaches 2 / 1 (CONDITION_OBJECT_DATA 71 >=). The prune of a logged-out guid has no rows
  form: the count drifts (a known gap: the race's map event removes a missing target, the count is reset at every end).
- **The start:** `START_SCRIPT_FOR_ALL` 68 type 7 over the unit list: `TELEPORT_TO` 6 first, then `CAST_SPELL` 15 the car (by
  QUESTTAKEN of the goblin quest: 50062, else 50061), `ADD_AURA` 74 20548, `TALK` 0 "THREE" (C2), `PLAY_SOUND` 16 30215 with flag 0x8
  (music); a map event per race (`START_MAP_EVENT` 61, the racers as its targets, failure when a target is dead or has no car:
  CONDITION_MAP_EVENT_TARGETS 47) for E1 / E2; the countdown as three `MAP_TIMER` 113 steps (C2 for the message form).
- **The objects:** `SUMMON_OBJECT` 76 for the crystals and the speed-ups (each speed-up row behind CONDITION_CHANCE_FRACTION 108 at
  its chance); `TEMP_SUMMON_CREATURE` 10 for each sheep row (the same chance) and `SET_ACTIVE_OBJECT` 21 on it; their removal at the
  end (the summons despawn with the map event's end script).
- **The marks:** a trigger creature per crystal (14495 Invisible Trigger, the entry the C++ names but never uses) with an OOC timer
  that runs the mark script for the racers within 15 yd: `SET_OBJECT_DATA` 114 on the player, index 0 = k only when it is k - 1
  (CONDITION_OBJECT_DATA 71 equal): **in order only** (D7) until C1; the last mark runs the win.
- **The win and the end:** the yells as new `broadcast_text` rows in the block ("$n has won the race!", "$n cancelled the race!",
  "The race has ended!", "THREE", "TWO", "ONE", "THE RACE HAS BEGUN"); `QUEST_EXPLORED` 7 for 50316 and the race's quests;
  `REMOVE_AURA` 14 for 50061, 50062, 20548; the list and the counts cleared. R1 copies the **fixed** module (defects 2, 3, 6 and 7
  fixed: the countdown every race, the winner's own quest only), so the module fixes land first (DECISIONS 2).
- **The sheep:** EventAI on 50513 (`ai_name` EventAI): an OOC LOS event (EVENT_T_OOC_LOS 10, 3 yd) with the condition "a racer
  without 4079": `ADD_AURA` 6601 on him, cast 5162, despawn in 1 s; an OOC timer that despawns it when the race's map event is not
  active.
- **The speed-ups:** a trigger per speed-up that casts 6600 on the racers within 5 yd, once per racer (fixed defect 9).
- **The quest:** `quest_relation_condition` (0, 4507, 50316, a condition "50310 or 50312 rewarded") for Q5; the say 66113 as
  `quest_start_scripts` id 50316 (the quest's own entry, checked free in the base and every update) only on a world without the
  module (1.13, DECISIONS 4).
- Every generic script, condition and broadcast id in 5502901-5502999; the package passes `scripts/package_gate.py`.

**Core requests (named):**
- **C1** `CONDITION_OBJECT_DATA` 71 Value3 = 3 "all bits of Value2 set", and `SET_OBJECT_DATA` 114 datalong3 = 4 "bitwise or": the
  any-order mark of K1 as a bit mask on the player (else R1 marks in order, D7).
- **C2** a `TALK` chat type for `SMSG_AREA_TRIGGER_MESSAGE` to the target player (the race's "THREE" ... "THE RACE HAS BEGUN"), else
  a client notification (D5).
- **C3** (optional) a step that destroys an object for its target player only (`DestroyForPlayer`), for K1 and B1's vanish (else
  D7 stays as a cosmetic divergence).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | Q1 / Q8 on a missing or extra option; S2 on the wrong car or no root or a start away from the point; K1 on a crystal not gone or gone for nobody; E1 on no yell; E3 on a car left on; E4 / E7 on a quest status other than complete; E5 on a car still on after the finish |
| 2. GM-set vs played | played: the clicks, the accepts, the joins, the leave, the cancel by buff, the drive and the lap, the turn-ins; GM-set: the hops, the `.quest complete` premise, the `.quest remove` restore, Pali's `.die` and `.go` (premises of the abandon paths) |
| 3. places a player cannot reach | none: the flats are open ground |
| 4. which world | in-card: `.npc aiinfo` on Daisy / Dolores (W2, recorded) |
| 5. shortcut kills | none: no fight |
| 6. anchored windows | `b`, `s`, `c`, `f`, `a`, `d`, each set by the act inside its step; clock windows only, no `wait_for` on a line a rows world never sends |
| 7. scaled | none: the real constants (3 s root, 120 s car, 110 s quest) |
| 8. what the card does not see | the E and U rows (section 3); the texts and messages (benilla); the music (recorded) |
| 9. console errors | `forbid_err` from Setup; the `printf` lines are stdout (open check 5) |
| 10. staleness | `depends` = `core:modules/mod-event-mirage-raceway/`, `rows:<stamp of mr-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | the hops, the quest premises, `.gm off`; no event start (none exists) |
| 12. the lead's faction | One: neutral content (faction 35 managers, no race mask); Pali the second seat only |

## DECISIONS (for the reviewer; the default first)

1. 50316 on the loop (E8, defect 8).
   - Default: the card accepts 50316 just before the join and records its status; judged only if the first C++ lap ends inside
     110 s of the accept.
   - Alternative: a module fix (a longer limit or car) before the cards, then 50316 judged on both modes.
2. The module fixes before R1 (defects 1-7).
   - Default: fix the module (owner check, countdown reset, winner-only credit, race-scoped crystals, the start checks, the active
     manager) before the cards' second C++ run; R1 copies the fixed module; the cards' recorded clauses become judged.
   - Alternative: keep the module; R1 copies it as it is (the loser's credit and the once-only countdown in rows too).
3. The in-order marks (D7) until C1.
   - Default: R1 ships the in-order marks; K1's rows clause keeps an `expect_fail` naming C1 only for an out-of-order pass, which
     the cards never drive (so the clause is green on rows after R1).
   - Alternative: wait for C1 before R1.
4. The 50316 accept say on a C++ world (1.13).
   - Default: R1's `quest_start_scripts` 50316 ships, and the module's `QuestAccept` hook is removed in the same fix (one say on both
     modes).
   - Alternative: R1 leaves the say out; the say stays a C++ only line (D3 kept).
5. The dead code (X1, X2).
   - Default: delete `npc_landing_site` and `npc_car_controller` from the module in the fix; R1 writes nothing for them.
   - Alternative: keep them as they are (they never run).
   - Decided 2026-12-26: both stay, as Tortoise has them (full parity). They have no rows form, so they are bound in both
     modes. Card `mr-landing-site` summons them.

## Counts

44 mechanic rows: M 31, E 9, U 4. The out-of-scope table 1.12 is not counted.

| Class | Rows |
|---|---|
| M (31) | W2, Q1, Q3, Q4, Q5, Q6, Q7, Q8, Q9, Q10, S1, S2, S3, S4, S5, S6, K1, K2, B1, B2, H1, H2, E1, E2, E3, E4, E5, E6, E7, E8, X1 |
| E (9) | W1, W3, Q2, H3, X3, X4, G1, G2, G3 |
| U (4) | K3, K4, H4, X2 |

D: 10 (D1-D10). Cards: 3 (mr-test-race, mr-real-race, mr-real-abandon). Module defects: 9; core notes: 3; rows defects: 0; core
requests: 3 (C1, C2, C3).
