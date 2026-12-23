# Stormwind Rendezvous (map 0 Stormwind City): the audit sheet

Opus 5.5 (the coverage check of the event module). Same structure as `test-cases/Mirage-Raceway/SHEET.md`,
`test-cases/Scourge-Invasion/SHEET.md` and `test-cases/Elemental-Invasions/SHEET.md` (the newest event sheets),
`test-cases/Bloody-Coins/SHEET.md`, `test-cases/Nerubian-Overseer/SHEET.md`, `test-cases/Snowball/SHEET.md`,
`test-cases/Lord-Kazzak/SHEET.md` and the zone sheets `test-cases/Moonglade/SHEET.md` and `test-cases/Silithus/SHEET.md`. The
owner’s rule: an event is done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows
identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong). This is an EVENT (board decision),
not a world boss module. Row ids (P1, J4, K9 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity
differences of section 1.13.

It covers the whole module `modules/mod-event-stormwind-rendezvous` (one C++ file of 1062 lines, a 233-line header and a 22-line
loader): **four registered names** (`rv:1033-1061`):
- `npc_squire_rowe` on Squire Rowe 17804 at the city gate: his gossip sends the signal; he runs to the bridge, kneels, lights the
  Flare of Justice 181987 and summons Reginald Windsor 12580 (`rv:846-993`).
- `npc_reginald_windsor` on Windsor 12580 (never spawned by a row: only Rowe's summon makes him): he rides in, dismisses his horse
  Mercutio, greets the player, ends 6402 "Stormwind Rendezvous" and gives 6403 "The Great Masquerade"; the accept starts **the
  escort**: a 78-tick script that talks with General Marcus Jonathan 466 at the gate, summons six city guards, walks 24 points to the
  keep, waits there for the player's word, unmasks Lady Katrana Prestor 1749 as Lady Onyxia 12756, turns the nine Royal Guards of the
  throne room into Onyxia's Elite Guards 12739 who fight Bolvar 1748, credits 6403 to the player's group and dies (`rv:8-835`).
- `npc_mercutio` on the horse 12581 (summoned by Windsor's spell 20000): it walks back and despawns (`rv:1011-1031`).
- `at_stormwind_gates` on area trigger 2786: **dead**, it returns false at once (`rv:1002-1005`).

**The event is started by gossip only.** The module never reads `game_event`; no `game_event_*` row touches any entry, spawn or
quest of this sheet (V1). **No card sends a world-wide command**, so every card runs on all five worlds. No struct keeps a creature
or player pointer across updates: every link is a guid looked up in the map (`GetPlayer`, `GetGuard`, `GetMap()->GetCreature`) or a
`FindNearestCreature` by entry each tick; the three AI casts (`rv:69`, `rv:810`, `rv:916`) are unchecked `static_cast`s of another
creature's AI (dangling-pointer notes, 8.2).

**The sources.** Read as files on `fork/1181dev` (95737e76c; the module's last commit bfc12d0a1); no database was opened.
- `rv` = `modules/mod-event-stormwind-rendezvous/src/quest_stormwind_rendezvous.cpp`: Windsor's constructor and `GetPlayer` /
  `GetGuard` `rv:8-22`, `ResetCreature` `rv:24-55` (despawn timer 5 min, Timer 3000, Begin), `JustDied` `rv:57-61`, `PokeRowe`
  `rv:63-77`, `CompleteQuest` `rv:79-97`, `EndScene` `rv:99-131`, `UpdateAI_corpse` `rv:133-175`, `GetRandomGuardText` `rv:177-197`,
  `MoveInLineOfSight` `rv:199-229`, `SpellHit` `rv:231-235`, `UpdateAI` `rv:237-765` (the despawn timer `rv:239-246`, the guards'
  kneel `rv:248-264`, the unmount `rv:266-279`, Begin `rv:281-298`, the greet `rv:300-318`, the tick switch `rv:320-711` with the
  cases at `rv:331` (0) ... `rv:704` (78), the guard move `rv:712-724`, the walks `rv:725-743`, the finale poll `rv:744-760`),
  `MovementInform` `rv:767-787`, `QuestAccept` `rv:789-804`, Windsor's gossip `rv:806-835`, Rowe `rv:846-944`, Rowe's gossip
  `rv:946-993`, `globalWindsorLastSpawnTime` `rv:1000`, the area trigger `rv:1002-1005`, Mercutio `rv:1011-1031`, `AddSC`
  `rv:1033-1061`.
- `h` = `src/quest_stormwind_rendezvous.h`: `RoweWaypoints` `h:16-20` (point 0 -9058.07 441.32, point 1 -9084.88 419.23),
  `WindsorWaypoints` `h:22-48` (wp0 -9050.41 443.97 93.06 at the gate ... wp18 -8548.40 466.68 ... wp23 -8446.39 339.60 121.33 in the
  throne room), `WindsorEventMove` `h:50-68` (EM0 -8964.97 512.19 Marcus's spot, EM1-6 the summoned guards, EM7-12 their kneel spots,
  EM13 -8976.55 514.41 Marcus's kneel, EM14 -8506.34 338.36 Anduin's flight, EM15 -8449.01 337.69 Bolvar's run), `WindsorSummon`
  -9148.40 371.32 91.0 `h:70`, the unused `MasqueradeDialogSteps` `h:72-77`, the enum `h:79-164`, the structs `h:166-230`.
- `ldr` = `src/mod_event_stormwind_rendezvous_loader.cpp` (option `mod-event-stormwind-rendezvous.Enable`; false logs "disabled ... no
  script registered" and returns; else calls `AddSC_quest_stormwind_rendezvous()` and logs); `cnf` = `conf/...conf.dist`
  (`Enable = 1`); `rdm` = the README (the code came from the core's `src/scripts/events/quest_stormwind_rendezvous.{cpp,h}`).
- `ct` = `creature_template` (`sql/base/tw_world_creature_template.sql`, refreshed by `20260510092659_world.sql`): 17804 Rowe level
  52, faction 12, `npc_flags` 1, `gossip_menu_id` 0, `movement_type` 1 (random), run 1.14286, `npc_squire_rowe`; 12580 Windsor level
  63, faction 534, `npc_flags` 2, walk 1 (2.5 yd/s, the leg timers' speed), run 1.38571, `flags_extra` 1572866,
  `npc_reginald_windsor`; 12581 Mercutio display 2410, faction 35, `npc_mercutio`; 1748 Bolvar level 63, 799500 hp, faction 12,
  `npc_flags` 3, `gossip_menu_id` 61482, EventAI, `npc_bolvar` (a quest-reward hook of mod-zone-alahthalas, no AI); 1749 Katrana
  `npc_flags` 3, `npc_lady_katrana_prestor` (gossip only, mod-zone-stormwind-city); 12756 Lady Onyxia `npc_flags` 0, faction 12,
  no script; 1756 Royal Guard level 60, faction 11, EventAI; 12739 Onyxia's Elite Guard level 60, 33572 hp, faction 40, EventAI,
  spell list 127390, loot 12739; 466 Marcus `npc_flags` 2, mounted 2410, EventAI emotes; 1747 Anduin `npc_flags` 2; 68 City Guard,
  1976 City Patroller.
- `cr` = `sql/base/tw_world_creature.sql` (map 0): Rowe 1184053 (-9041.34 432.94, respawn 420 s), Marcus 79677 (-8953.95 521.02,
  180 s), Anduin 10494 (-8439.71 331.02, 180 s), Bolvar 10495 (-8439.98 329.39 122.58, **86400 s**), Katrana 10497 (-8437.96 331.03
  122.76, 600 s); the Royal Guards within 25 yd of Katrana: 51984 and 10513-10520 (**nine**, respawn 430 s; 10511, 10512, 10521,
  10522 at about 40 yd). No spawn of 12580, 12581 or 12756.
- `ai` = `creature_ai_events` / `creature_ai_scripts` (base): Bolvar 174801 Shield Wall at 90 %, 174802 Lay on Hands at 20 %,
  **174803 EVADE -> `RESPAWN_CREATURE` 71 on guid 10497** (Katrana; target type 9, data flags 2); 12739 127392 Enrage 8599 at 30 %
  and text 7798; 466 and 1756 receive-emote rows.
- `st` = `spell_template`: 20000 "Windsor Dismisses Horse DND" (effect 41 summons 12581 at 2 yd, 55 s); 20358 "Reading Tablets"
  (dummy, target 38, 10 s cast, 40 yd; `spell_script_target` 1749); 20465 "Windsor Death" (dummy, target 38, 1.5 s cast, 25 yd;
  target 12580); 20466 "Lady Prestor Despawns" (dummy, self, visual); 16380 Greater Invisibility (15 s); 23452 Invisibility (90 s);
  5 Death Touch (instakill). Durations and casts from the client DBCs (`SpellCastTimes` 7 = 10 s, 16 = 1.5 s; `SpellDuration` 265 =
  55 s).
- `qt` / `qr` = `quest_template` (`20260507165648_world.sql`) and relations (`20260507184157_world.sql`): 6402 "Stormwind
  Rendezvous" (races 589 Alliance, PrevQuestId 4322, QuestFlags 72, no objectives: complete at once), starts at 9560, ends at
  12580; 6403 "The Great Masquerade" (QuestFlags 66 = party accept, `SpecialFlags` 2 event, NextQuestInChain 6501, rep 72 +200,
  XP 9950), starts at 12580, ends at Bolvar 1748. `qs` = `quest_start_scripts` / `quest_end_scripts`: no row for 6402 or 6403 (base
  and every update).
- `nt` / `bt` = `npc_text` / `broadcast_text`: 5633 -> 8255 (Windsor's page), 9064 -> 14386 (Rowe busy). **9063, 9065, 9066 are
  missing** although the broadcasts exist (14385 "Greetings, citizen...", 14387 "You made it! ... signal him now?", 14390 "Hail,
  champion..."); 14388 the option text, 14389 Rowe's signal line (language 7). Chat types of the module's lines: 8119 a zone yell;
  8109, 8129, 8248 yells; 8124, 8214, 8226, 8228, 8236, 8238, 8245, 8251 ("%s dies."), 8266 emotes; the rest says; 8090 uses `$n`.
  The client is benilla: **every text, page and speaker below is unverified** until a first run reads it.
- `go` = `gameobject_template` 181987 "Flare of Justice" (type 5); `at` = `scripted_areatrigger` (2786, `at_stormwind_gates`) and
  `areatrigger_tavern` 2786 "Stormwind backup rest" at wp0.
- `ge` = `game_event*`: no row on any guid, entry or quest of this sheet.
- Core: `QH` = `QueryHandler.cpp:336-342` (a missing `npc_text` sends "Greetings $N"); `Cmd` = `Commands.cpp:4146` (`.quest add`:
  `AddQuest(nullptr)` then `CompleteQuest` when it can: 6402 completes at once, 6403 stays incomplete); `QH2` =
  `QuestHandler.cpp:581` (a party-accept confirmation adds the quest with no giver: no `QuestAccept` hook); `Pl` =
  `Player.cpp:15371-15375` (a rewarded non-repeatable quest reads `QUEST_STATUS_COMPLETE`); `MH` = `MiscHandler.cpp:799-819` (an
  area trigger script returning false falls through to the tavern handling); `SC` = `src/game/Maps/ScriptCommands.cpp`
  (`UPDATE_ENTRY` 27 changes the entry and **does not call `AIM_Initialize`**); `SM` / `CM` / `EA` = `ScriptMgr.h` /
  `Conditions.h` / `CreatureEventAI.h` (the rows vocabulary of 8.2).

## 1. Inventory

### 1.1 Units, objects, texts (map 0)

| Entry | Name | Role | Spawn |
|---|---|---|---|
| 17804 | Squire Rowe | the signal (gossip), the flare, Windsor's summon | 1184053, the gate |
| 12580 | Reginald Windsor | the escort and the scene; ender of 6402, giver of 6403 | summoned by Rowe only (`TEMPSUMMON_MANUAL_DESPAWN`, active object) |
| 12581 | Mercutio | Windsor's horse | summoned by spell 20000 (55 s) |
| 181987 | Flare of Justice | the signal's visual | summoned by Rowe for 10 s |
| 466 | General Marcus Jonathan | the gate's dialog, kneels, respawned at tick 29 | 79677 |
| 68 | Stormwind City Guard | six summoned at the gate (240 s); also the salute's subjects | summoned; world spawns |
| 1756 / 1976 | Royal Guard / City Patroller | the salute's subjects; the nine Royal Guards become 12739 | world spawns |
| 1749 / 12756 | Lady Katrana Prestor / Lady Onyxia | the unmasked one (entry swap); an invisible 1749 summon yells at tick 2 | 10497 |
| 1748 | Highlord Bolvar Fordragon | the scene, the fight, ender of 6403 | 10495 |
| 1747 | Anduin Wrynn | runs away and back | 10494 |
| 12739 | Onyxia's Elite Guard | the converted Royal Guards | none: `UpdateEntry` only |

### 1.2 The way in

The Stormwind gate (Rowe at -9041 433) and the keep's throne room (-8446 340, 121 yd up). Every card hops by `.go xyz` (the
shortest legal way; Alliance content in an Alliance city, nothing hostile until the scene's tick 68). The premises are the quests:
Rowe's option needs 6402 complete or rewarded and 6403 not complete (`rv:948-949`, `Pl`); `.quest add 6402` gives exactly that
(`Cmd`: no objectives, complete at once).

### 1.3 Which world, "W", and the event, "V"

| # | Mechanic | C++ | Rows | Card reads | Class | Card |
|---|---|---|---|---|---|---|
| W1 | The loader registers only with `Enable` true; it logs "registered" or why not | `ldr` | none (rows need no loader) | nothing (a log read at the world's start) | E | - |
| W2 | Four names registered; Rowe runs `npc_squire_roweAI`, Windsor `npc_reginald_windsorAI` | `rv:1033-1061`, `ct` | rows world: no script: Rowe the core's default AI | `.npc aiinfo` on Rowe in Setup (recorded) | M | both |
| V1 | No `game_event`: the event is the quest chain, started by Rowe's gossip, ended by Windsor's death or despawn | `ge` | the same rows | the Setup finds Rowe ready | E | - |
| V2 | All state in the two AIs: a restart removes Windsor (a temp summon) and resets Rowe; nothing is saved | `h:166-230` | R1's state is object data on Rowe and Windsor, lost the same way | none | E | - |

### 1.4 Rowe's pages, "P"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| P1 | 6402 not complete: page 9063 ("nothing"), no option; **9063 has no `npc_text`: the client shows "Greetings $N"** (defect 8) | `rv:965-968`, `nt`, `QH` | no menu: the same fallback text, no option | Rowe's page text and option count before `.quest add 6402` | M | - | rv-signal |
| P2 | 6402 complete or rewarded, 6403 not complete, no Windsor up: page 9065 (missing: fallback) and the literal option "Let Marshal Windsor know that I am ready." | `rv:948-957` | none (D1) | the option's text after the premise | M | D1 | both |
| P3 | A Windsor is up: page 9064 (text 14386), no option | `rv:958-960` | none | Rowe's page after the signal | M | D1 | rv-signal |
| P4 | 6403 complete: page 9066 (missing: fallback) | `rv:962-963` | none | Rowe's page after the credit | M | D1 | rv-masquerade |
| P5 | The select checks 6402 only, not `m_bWindsorUp`: a page opened by a second player before the first's click sends a second Windsor (defect 10) | `rv:972-993` | none | not driven (two pages open at once) | U | - | - |

### 1.5 The signal, "F" (Rowe)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| F1 | The option: Rowe stores the player, runs (rate 1.1, about 8.8 yd/s), loses his gossip flag; 2 s later to point 0, then point 1 | `rv:972-993`, `rv:893-898`, `rv:869-871` | none (D1) | a `.gps` of Rowe (picked) at `g+7`: within 4 yd of (-9084.88, 419.23) | M | D1 | both |
| F2 | At point 1 he kneels for 5 s | `rv:872-876` | none | recorded (the emote) | M | D1 | rv-signal |
| F3 | The Flare of Justice 181987 at (-9095.84, 411.18, 92.24) for 10 s | `rv:899-904`, `go` | none | the wire create in `g+10..g+16` within 2 yd of the point, its `gone` 10 s later (`.gm off`: a GM sees unspawned objects) | M | D1 | rv-signal |
| F4 | 1.5 s later Windsor is summoned at (-9148.40, 371.32) (manual despawn, active object), his player and Rowe's guid set, mounted 2410, quest giver flag removed; Rowe's `m_bWindsorUp` | `rv:905-930`, `h:70` | none | the wire create of 12580 within 3 yd of the point in `g+11..g+18` | M | D1 | both |
| F5 | Step 4 runs in the next update (step 3 sets no timer): Rowe goes home at once (the move to point 3 is overridden); at home the gossip flag and 14389 | `rv:931-937`, `rv:877-881` | none | 14389 in `g+15..g+30` (said by Rowe); P3 right after | M | D1 | rv-signal |

### 1.6 The arrival, "A"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| A1 | Windsor rides with pathfinding to wp0 (about 122 yd at about 9.7 yd/s) | `rv:924` | none | a `.gps` of Windsor in `g+35..g+40` within 2 yd of wp0 | M | D2 | both |
| A2 | At wp0: dismount, spell 20000 (Mercutio 12581 at 2 yd), face Mercutio | `rv:767-787`, `st` | none | the wire create of 12581 near wp0 | M | D2 | rv-signal |
| A3 | 8091, then Mercutio walks to the summon point and despawns there (about 49 s; the spell's 55 s also ends him). The unmount and Begin branches subtract from one `Timer`: 8091 about 1 s after the arrival, not 2 (defect 7) | `rv:266-279`, `rv:1011-1031` | none | 8091 (recorded time); the `gone` of 12581 in `A3+44..A3+58` | M | D2, D6 | rv-signal |
| A4 | About 2.5 s after 8091 Rowe salutes (Begin) | `rv:281-298` | none | recorded (the emote) | M | D2 | rv-signal |
| A5 | About 2 s later: Windsor faces the stored player, becomes a quest giver, says 8090 with `$n` (the code means 5 s and 2 s; the shared timer halves the first) | `rv:300-318` | none | 8090 naming One in `A3+3..A3+7` (recorded time) | M | D2, D6 | both |

### 1.7 The quests, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | 6402 is turned in at Windsor (its only ender, `qr`) and 6403 offered | `qr`, `rv:806-818` | the same rows, but no Windsor exists (D2) | the quest frame: complete 6402, then 6403's title offered | M | D2 | both |
| Q2 | The accept of 6403: the acceptor becomes the escort's player, Begin quest, despawn 30 min, quest giver flag removed | `rv:789-804` | none | 8107 in `a+0..a+3` (the march starts) | M | D3 | both |
| Q3 | 6403 is a party-accept quest: the group's members get the confirmation; their accept has no giver and no hook | `qt`, `QH2` | the same | none | E | - | - |
| Q4 | 6403 is turned in at Bolvar; 6501 is offered | `qr`, `qt` | the same rows | the quest frame at Bolvar; 6501's title | M | - | rv-masquerade |
| Q5 | Windsor's page 5633 shows the option 8256 to the escort's player while `QuestAccepted` | `rv:806-818` | none | the page and option at wp18 | M | D3 | rv-masquerade |
| Q6 | Any other player: page 5633, the quest menu while he is a quest giver | `rv:812-815` | none | none (a bot seat picks only `gossip_menu` rows) | E | - | - |

### 1.8 The march, "J" (ticks 0-43, times from the accept `a`, walk 2.5 yd/s)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| J1 | Tick 0: despawn 20 min, 8107 | `rv:331-335` | none | 8107 in `a+0..a+3` | M | D3 | both |
| J2 | Tick 1 (+5 s): face 0.659, yell 8109 | `rv:336-340` | none | 8109 in `a+4..a+8` | M | D3 | both |
| J3 | Tick 2 (+10 s): six City Guards 68 at EM1-6 (240 s, gossip flag off) | `rv:341-356` | none | six wire creates of 68 within 2 yd of EM1-6 in `a+9..a+14`; their six `gone` in `a+248..a+256` | M | D3 | rv-signal |
| J4 | Tick 2: an invisible 1749 summoned at (-9075.6, 466.11, 120.38) for 10 s yells 8119 to the zone | `rv:357-362` | none | 8119 in `a+9..a+14` (zone yell); the wire create of a second 1749 | M | D3 | both |
| J5 | Tick 2: Marcus (nearest 466 within 150 yd) walks to EM0 and dismounts | `rv:363-367` | none | a `.gps` of Marcus at `a+20`: within 2 yd of EM0 | M | D3 | both |
| J6 | Every leg: `MovePoint` and a timer of 1000 + the 2D distance / walk speed | `rv:368-371`, `rv:725-743` | none | the `.gps` reads of Windsor (hop_to) at wp1, wp7, wp18 | M | D3 | both |
| J7 | Ticks 3-10 (+53 s): Marcus 8121, Windsor 8123, 8133, Marcus 8124 (emote), 8125, 8132, Windsor 8126, 8134 (5 s apart, 10 s after 8132) | `rv:372-407` | none | the eight lines in their windows | M | D3 | rv-masquerade |
| J8 | Ticks 11-18 (+98 s): Marcus 8127, guards 0-2 walk to EM7-9, 8128, guards 3-5 to EM10-12; each kneels facing out on arrival (case 14 / 18's 5 s are overwritten to 1 s) | `rv:408-443`, `rv:712-724`, `rv:248-264` | none | 8127, 8128; a `.gps` of one summoned guard at `a+115` (on EM7-12) | M | D3 | rv-masquerade |
| J9 | Ticks 19-21 (+104 s): Marcus yells 8129, salutes, says 8130 | `rv:444-461` | none | 8129, 8130 | M | D3 | rv-masquerade |
| J10 | Ticks 22-24 (+119 s): Marcus walks to EM13 and kneels; Windsor 8205, 10 s later 8206 | `rv:462-487` | none | 8205, 8206 | M | D3 | rv-masquerade |
| J11 | Ticks 27-43 (+140 s): the walk wp2-wp18, about 280 s | `rv:725-733`, `h:22-48` | none | hop_to reads at wp7 and wp18 | M | D3 | rv-masquerade |
| J12 | Tick 29 (+160 s): Marcus `ForcedDespawn` + `Respawn`: back at his spawn, mounted | `rv:491-497` | none | a `.gps` of Marcus at `a+175`: within 3 yd of his spawn (a respawn of a living creature shows as a new place only) | M | D3 | rv-masquerade |
| J13 | Tick 43 (about +412 s): despawn 10 min, gossip flag only, 8207, the march stops at wp18 | `rv:498-503` | none | 8207 in `a+395..a+430`; Windsor within 2 yd of wp18 at `a+435` | M | D3 | rv-masquerade |

### 1.9 The salutes, "L"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | From tick 28 (+148 s) until Windsor's y drops below 360 (on the stairs before wp22): each living 68, 1756 or 1976 within 8 yd (2D) faces him, salutes and says one of 8167, 8170, 8172, 8175, 8177, 8180, 8183, 8184, once per guard | `rv:177-229`, `rv:488-490` | none | the count of those lines in `a+148..w+60`, each from a guard entry (recorded count, at least one) | M | D3, D5 | rv-masquerade |
| L2 | The guard list holds 30 guids; past 29 no more salutes | `rv:214-226`, `h:166-230` | none | none | E | - | - |
| L3 | `MoveInLineOfSight` never calls the base: Windsor never aggroes (faction 534) | `rv:199-229` | none | none | E | - | - |

### 1.10 The keep, "K" (times from the word `w`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| K1 | The word (option 8256): Begin quest, 8208 "Onward!", `npc_flags` 0; the despawn timer is **not** reset (defect 2) | `rv:820-835` | none | 8208 in `w..w+2` | M | D3 | rv-masquerade |
| K2 | Ticks 45-49: the walk wp19-wp23 (163 yd, about 70 s) | `rv:734-743` | none | a `.gps` of Windsor at `w+72`: within 2 yd of wp23 | M | D3 | rv-masquerade |
| K3 | Tick 50 (+70 s): 8210; Bolvar's and Katrana's quest giver and gossip flags removed | `rv:504-511` | none | 8210; a click on Bolvar at `w+73`: no gossip and no quest frame | M | D3 | rv-masquerade |
| K4 | Ticks 51-52 (+74 s): Bolvar 8212; Anduin runs to EM14 | `rv:512-524` | none | 8212; a `.gps` of Anduin at `w+80` (recorded) | M | D3 | rv-masquerade |
| K5 | Ticks 53-61 (+79 s): Windsor 8211, Katrana 8214, 8215, 8216, Windsor 8218, 8226, 8227, 8219, 8228 (5, 4, 10, 5, 5, 5, 4, 5, 2 s) | `rv:525-567` | none | the nine lines in their windows | M | D3 | rv-masquerade |
| K6 | Tick 62 (+124 s): Windsor casts 20358 Reading Tablets on Katrana (10 s) | `rv:568-572`, `st` | none | the cast's start on the wire (or the combat log line) | M | D3 | rv-masquerade |
| K7 | Tick 63 (+134 s): Katrana becomes 12756 Lady Onyxia (`UpdateEntry`), flags SPAWNING and IMMUNE_TO_NPC | `rv:573-580` | none | `TargetByName("Lady Onyxia")` finds her at `w+136` | M | D3 | rv-masquerade |
| K8 | Ticks 64-67 (+135 s): Bolvar 8236, runs to EM15, Onyxia 8235, Bolvar 8237, Onyxia 8238 | `rv:581-608` | none | the four lines; a `.gps` of Bolvar at `w+143` within 2 yd of EM15 | M | D3 | rv-masquerade |
| K9 | Tick 68 (+145 s): Onyxia 8239; every 1756 within 25 yd of her (alive or not) becomes 12739, AI re-made, SPAWNING; each hisses 8245 at one in three | `rv:609-627` | none; after R1 the AI stays 1756's (D4) | 8239; nine `UnitName` "Onyxia's Elite Guard" by `TargetNearestEnemy` cycling (recorded count); the hiss count (recorded) | M | D3, D4 | rv-masquerade |
| K10 | Ticks 69-70 (+149 s): Onyxia casts 20465 on Windsor (1.5 s): feign death; Bolvar readies; Windsor 8247 | `rv:628-638`, `rv:231-235` | none | 8247; Windsor's `UnitIsDead` false and feigning (recorded) | M | D3 | rv-masquerade |
| K11 | Tick 71 (+151.5 s): Onyxia 8246; Bolvar faction 11 until combat stop; the stored guards (at most nine) lose SPAWNING, 5000 threat on Bolvar, in combat both ways | `rv:639-663` | none | 8246 (the fight mark `k`) | M | D3 | rv-masquerade |
| K12 | Ticks 72-73 (+156.5 s): Onyxia yells 8248, casts 20466; 1 s later `ForcedDespawn` and flags set on the corpse | `rv:664-679` | none | 8248; the `gone` of Onyxia in `w+157..w+160` | M | D3 | rv-masquerade |
| K13 | Tick 74 (+172.5 s): Bolvar 8266 (emote), then the poll (tick 75) | `rv:680-686` | none | 8266 | M | D3 | rv-masquerade |

### 1.11 The fight, "B"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| B1 | The nine elite guards attack Bolvar | `rv:639-663` | none | Bolvar's health below his maximum at `k+10` and `k+20` (recorded values) | M | D3 | rv-masquerade |
| B2 | Their and Bolvar's abilities (Enrage at 30 %, Shield Wall at 90 %, Lay on Hands at 20 %) are world EventAI rows | `ai` | the same rows; after R1 the guards keep 1756's AI (D4) | none (the guards are killed by GM) | E | D4 | - |
| B3 | The poll: every update while Bolvar is alive and in combat; out of combat he walks to (-8447.39, 335.35), loses the temporary faction, and 5 s later tick 76 | `rv:744-760` | none | a `.gps` of Bolvar at `d+5` within 3 yd of the point | M | D3 | rv-masquerade |
| B4 | Bolvar's evade row respawns Katrana (10497) as 1749 at her spawn | `ai` 174803 | the same row | the wire create of 1749 at her spawn in `d..d+5` | M | - | rv-masquerade |
| B5 | Bolvar dies: the poll finds no living Bolvar and waits for the despawn timer (defect 3) | `rv:744-760` | none | not driven (a one-day respawn) | U | - | - |

### 1.12 The end, "Z", the timers, "T", and the dead code, "X"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Z1 | Tick 76: Bolvar stands, says 8249, walk mode, **quest giver only** (no gossip: defect 1), kneels | `rv:687-698` | none | 8249 in `d+5..d+9`; after the turn-in, a click on Bolvar opens the quest frame, not his gossip 61482 (recorded) | M | D3 | rv-masquerade |
| Z2 | Tick 77 (+1 s): every group member with 6403 incomplete is credited (no distance check: defect 9), else the player; 8250 | `rv:79-97`, `rv:699-703` | none | 8250; One's `.quest status 6403` complete; Pali's (far, at the gate) complete (recorded) | M | D3 | rv-masquerade |
| Z3 | Tick 78 (+8 s): 8251 "%s dies.", spell 5 kills Windsor; `EndScene`: Bolvar and Anduin walk home, a living 12756 made invisible | `rv:704-709`, `rv:99-131` | none | 8251; Windsor `UnitIsDead`; `.gps` of Bolvar and Anduin at `z+20` near their spawns | M | D3 | rv-masquerade |
| Z4 | Death: `PokeRowe` resets Rowe; the corpse unsummons 7 min later | `rv:57-77` | none | Rowe's page 9065 with the option for One once 6403 is removed (Restore) | M | D3 | rv-masquerade |
| Z5 | The corpse's update repeats every 5 s for 7 min (`PhaseFinale` never cleared): Bolvar and Anduin face their spawn orientation, a 12756 nearby becomes 1749 (defect 5) | `rv:133-175` | none | none | E | D7 | - |
| T1 | The idle despawn: 5 min from the summon (`ResetCreature`) -> `PokeRowe` + unsummon | `rv:24-32`, `rv:239-246` | none | the `gone` of 12580 in `s+298..s+304`; P2 again at `s+306` | M | D2 | rv-signal |
| T2 | The other despawn values (30 min at the accept, 20 at tick 0, 10 at tick 43) run the same code as T1 | `rv:333`, `rv:499`, `rv:798` | none | none (same code as T1) | E | D3 | - |
| T3 | Windsor's death at any tick: `PokeRowe`, the corpse unsummons in 7 min; an aborted march leaves Marcus at EM0 and the six guards (defect 11) | `rv:57-61` | none | `.die` on Windsor at `a+25`; P2 at `x+3`; Marcus still at EM0 at `x+5` (recorded) | M | D3 | rv-signal |
| X1 | `at_stormwind_gates` returns false: area trigger 2786 falls through to the tavern rest | `rv:1002-1005`, `at`, `MH` | no script: the same tavern handling | none | E | - | - |
| X2 | Dead code: `globalWindsorLastSpawnTime`, `MasqueradeDialogSteps`, `FACTION_BOLVAR_NORMAL` | `rv:1000`, `h:72-77` | - | none | U | - | - |
| X3 | Rowe's move to point 3 has no inform and step 1 no case (the kneel's inform drives it) | `rv:862-883`, `rv:885-944` | - | none | E | - | - |
| X4 | Ten or more Royal Guards within 25 yd: the tenth stays SPAWNING, the eleventh writes past `DragsGUIDs[10]` (defect 6) | `rv:615-627`, `rv:647` | - | not reachable (nine spawns) | U | - | - |
| X5 | Windsor removed by another path (a GM delete): Rowe stays busy until his own respawn (defect 4) | `rv:63-77` | - | not driven | U | - | - |

**The event in the lab.** No card starts or stops a `game_event` (none exists). A card's "event" is the escort: it starts by the
card's own gossip at Rowe and ends in the card (Windsor's death at tick 78, or the card's `.die` on him). **Already running:** another
Windsor up (a player on w1 / w2, or a leftover) shows Rowe's page 9064 with no option: the Setup's P2 read fails, named "world busy"
in the verdict. **Stops in the middle:** only by Windsor's despawn timers (5 min idle, 10 min after tick 43) or a restart; no time
window starts or stops anything. **Left after the Restore:** Rowe ready (P2 read), Marcus at his spawn, the nine Royal Guards back as
1756, Bolvar's flags whole (rv-masquerade's Restore respawns him); Windsor's corpse unsummons itself 7 min after his death (the
Restore names it); no saved variable, no world state.

### 1.13 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | Rowe has no option on a rows world (`gossip_menu_id` 0, no script) | P2-P4, F1-F5 | the fallback page, nothing starts | missing rows | P2, F1, F4 |
| D2 | No Windsor: no ride, horse, greet; 6402 cannot be turned in (its only ender is the summon) | A1-A5, Q1, T1 | nothing | missing rows | A1, A5, Q1 |
| D3 | No march, salutes, scene, fight, credit or death | J, L1, K, B1, B3, Z1-Z4, T3 | nothing | missing rows | every J, K, Z row |
| D4 | The elite guards' AI | `AIM_Initialize` after the entry: 12739's EventAI (Enrage) | R1: `UPDATE_ENTRY` keeps 1756's EventAI | core gap (C1) | K9, B2 |
| D5 | The salute's stop and its once-per-guard | y below 360; a guid list per Windsor | R1: a z or 2D-position condition (z above 118, between wp21 and wp22) and the guard's object data reset by the end script | form (C2 optional) | L1 |
| D6 | The arrival's timing | the shared `Timer`: 8091 at about 1 s, the greet about 4.5 s later | R1: the fixed module's 2 s and 5 s | module defect 7 | A3, A5 |
| D7 | The corpse repeat | every 5 s for 7 min | R1: once | module defect 5 | Z5 |

### 1.14 Other Stormwind content (not this module: out of scope)

| What | Where | Why out |
|---|---|---|
| Katrana's own gossip and 4185 "The True Masters" chain, Bolvar's 4185 / 4186 | mod-zone-stormwind-city (`npc_lady_katrana_prestor`), world rows; `test-cases/Stormwind-City/The-True-Masters` (sc-katrana) | another module; Katrana's rows menu 5501101 comes from the Stormwind City rows (update 20261118300000) |
| Bolvar's script `npc_bolvar` (a quest-reward hook) | mod-zone-alahthalas | another module; no AI |
| The Attack (Lescovar, Marzon, the garden's Royal Guards 10523-10526) | mod-zone-stormwind-city; sc-the-attack cards | other guards, another module |
| 6402's giver 9560 and 4322's chain (BRD's Reginald 9682, Windsor 9023, `brd-jail` cards, the `d6-a12-reginald` package) | Blackrock-Depths module and rows | other entries and maps |
| 6501 "Dragonkin Menace" and the rest of the Onyxia attunement | world rows | offered only (Q4) |
| Bolvar's, the Royal Guards' and the elite guards' EventAI rows, their loot | `ai`, loot tables | world rows on both modes (B2) |

### 1.15 Under the loaded module (what R1's rows do on a C++ world)

The C++ world keeps every `script_name`: Rowe's and Windsor's gossip hooks answer first, so R1's gossip menus and option scripts are
never read; the script AIs of 17804, 12580 and 12581 are chosen before `ai_name`, so R1's EventAI rows on them are inert. Two R1
pieces act on both modes and must stay inert or equal there: **Bolvar's new EVADE / LEAVE_COMBAT event** (his AI is EventAI on both
modes) is conditioned on Windsor's object data, which only R1's scripts set (false on a C++ world); **the `npc_text` pages 9063,
9065 and 9066** (DECISIONS 2) change the C++ pages too, on purpose (defect 8 fixed for both). R1 writes **no**
`quest_start_scripts` 6403: the core runs it on both modes and would double the module's accept (the accept is an EventAI
QUEST_ACCEPT event on 12580 instead, inert under the module).

## 2. Existing cards (read)

No flat card (`Claude outputs/karty/test/*.toml`) and no `test-cases/**` card covers the module. Every hit of the grep (entries 17804,
12580, 12581, 12756, 12739, 466, 1747, 1748, 1749, quests 6402 / 6403, "Windsor", "Rowe", "Rendezvous", "Masquerade", "Onyxia") is
another subject:

| Hit | What it is | Verdict |
|---|---|---|
| `b321s.toml`, `b321w1.toml`, `b321w2.toml`, `_general/_tool/b321*` | BRD's Marshal Windsor 9023 (g47622) | keep: not this module |
| `a33*.toml`, `a47*.toml`, `ar11.toml` | Onyxia's Lair | keep: not this module |
| `a40.toml`, `a40c.toml`, `ar06.toml`, `ar25.toml`, `b294p5.toml`, `b295p4.toml` | the numbers 466 / 1748 / 1749 in another sense | keep: a number |
| `test-cases/Blackrock-Depths/.../brd-jail`, `brd-jail-fail` | Windsor 9023 and Reginald 9682 in BRD | keep: not this module |
| `test-cases/Stormwind-City/The-True-Masters/sc-katrana` | Katrana's gossip and 4185 at Bolvar | keep: not this module ("not with" both cards) |

Nothing to rewrite or delete. **Prefix:** `rv-` is free in `test-cases/` (MAP.tsv, INDEX.md, every card folder and generator) and in
the flat cards (`sr-`, `sw-`, `sv-` are taken). The generator is `test-cases/Stormwind-Rendezvous/rv_cards.py`.

## 3. Gap classes (every E and U line)

| Class | Rows |
|---|---|
| E, reading of rows that act on both modes | V1, V2, Q3, B2, X1 |
| E, the same code shape measured elsewhere | T2 (T1's code), Q6 (Q5's branch), X3 (F1-F5 run through it) |
| E, a log read | W1 |
| E, code-only bound or quirk with no player effect | L2, L3, Z5 |
| U, dead code | X2 |
| U, not reachable or not driven on purpose | P5 (two pages at once), B5 (a one-day respawn), X4 (nine spawns), X5 (a GM delete) |

## 4. Party

| Card | Lead | Second | Why |
|---|---|---|---|
| rv-signal | One | - | Alliance content (6402 / 6403 races 589, Stormwind): One |
| rv-masquerade | One | Pali | the group credit (Z2): Pali, the Alliance second seat, grouped, with 6403 by `.quest add`, left at the gate |

### 4.1 Character and faction

One and Pali at level 60, Alliance (the quests' race mask). `.gm off` for every judged read (a GM is sent unspawned objects: F3).
**Survival:** nothing is hostile until tick 68; One turns `.gm on` right after 8238 (tick 67), before the guards become 12739 (faction
40, 60 elite, about 650 per 1.18 s each) and stays GM through the fight, `.gm off` after the ninth guard's death line. A level 60 pulls
an idle hostile from about 23 yd, but these are in combat with Bolvar from tick 71 and One is GM in that window anyway. No `.god`. Pali
stays at the gate (about 640 yd from the keep), never in reach of the fight. One never melees (no face-before-swing step).

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| rv-signal | `Stormwind-Rendezvous` | One | i1 / i2 / w2 | i3 / w1 | Setup; Signal; Arrival; Hand; March; Abort; Again; Idle; Restore | W2, P1, P2, P3, F1-F5, A1-A5, Q1, Q2, J1-J6, T1, T3 | about 9 min |
| rv-masquerade | `Stormwind-Rendezvous` | One | i1 / i2 / w2 | i3 / w1 | Setup; Signal; Accept; Gate; Walk; Word; Keep; Reveal; Fight; End; Turn-in; Rowe; Restore | W2, P2, P4, F1, F4, A1, A5, Q1, Q2, Q4, Q5, J1-J13, L1, K1-K13, B1, B3, B4, Z1-Z4 | about 15 min |

One card per subject for both modes: no `-cpp` twin; every clause expects the C++ value. **Why two:** rv-signal holds everything a
Windsor does before and without the march (the flare, the horse, the 5-minute idle despawn, the death mid-march and Rowe's reset);
rv-masquerade is the one full escort. **Why rv-masquerade is not cut:** the keep part runs only from a Windsor that marched (the
state is the AI's tick, no GM command sets it); a keep card would need the 7-minute march as its Setup and save nothing.

Expected:
- Green on C++, except the clauses that read a module defect, which are **recorded**, not expect-failed (8.2): P1 / P4's fallback
  text (defect 8), A3 / A5's times (defect 7), T3's Marcus left at EM0 (defect 11), Z1's missing gossip on Bolvar (defect 1), Z2's
  far credit (defect 9).
- **Red on rows today** from Signal on: Rowe has no option (D1). Every clause from Signal on carries a per-world `expect_fail` on
  i3 / w1 naming R1; K9's AI (D4) needs nothing (the card does not read the enrage). W2's recorded `.npc aiinfo`, P1 (the same
  fallback page on both) and the Setup are green on both. The rows run keeps its full length: every later step waits by clock
  (FALLBACK plain waits) and fails its clauses by name (DECISIONS 6).

**Split across worlds:** yes; each card is one file run on a C++ world and on a rows world. **Within one world:** Rowe is unique, so
rv-signal and rv-masquerade are "not with" each other; rv-masquerade also "not with sc-katrana" and "not with sc-the-attack,
sc-the-attack-idle, sc-the-attack-lost" (Katrana, Bolvar and the keep's guards); rv-signal also "not with sc-katrana" (none of its
steps reach the keep, but Katrana's tick-2 double would be seen there). None is "alone on its world": no global state (no event
clock, no restart, no world-wide command). **No cut into sub-cards** (above).

### 5.1 Card spec

Build them with `test-cases/Stormwind-Rendezvous/rv_cards.py`, copying as they stand `hop_to` and `pick_unit` of
`test-cases/Darkshore/ds_cards.py` (an escort read: pick the unit, `.gps`, `.go xyz` onto it), the `gps_probe` of
`test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait), the gossip click, the
quest accept and turn-in of the newest zone generator (Silithus), and the second-seat login and grouped login of the newest
two-player card generator (Mirage-Raceway once built).

Each card's `[card]`:
- `dungeon = "Stormwind-Rendezvous"`, `family = "rv"`, `suites = ["Stormwind-Rendezvous"]`, `covers =
  ["modules/mod-event-stormwind-rendezvous/", "sql:world.creature_template:17804,12580,12581,1748,1749,12756,12739",
  "sql:world.quest_template:6402,6403", "sql:world.npc_text:9063,9064,9065,9066", "sql:world.creature_ai_events:174803"]`;
- `depends` = `core:modules/mod-event-stormwind-rendezvous/`, `rows:<stamp of rv-rows>` (once R1 has its dated update),
  `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2, recorded), the `expect_fail`s,
  "no world-wide command: runs on all five worlds", the "not with" list, and the `Lead faction:` line.

The marks: `g` the signal (the option's click), `s` Windsor's summon (the wire create of 12580), `a` the accept of 6403, `x` the
abort (`.die` on Windsor), `w` the word (the option 8256's click), `k` the fight (`w+151.5` by clock), `d` the ninth guard's death
line, `z` Windsor's death. Every mark is the card's own act or a wire create it reads; windows are clock windows from them (they
widen by 1 s per minute: the leg timers are rounded per update). **No `wait_for` on a module line:** a rows world before R1 never
says them; the steps wait by clock with a FALLBACK plain wait. Chat lines are read by text id where the watcher has it, else by the
speaker's name and the window (texts unverified).

#### rv-signal (One)

`Lead faction: One (Alliance content).` Not with rv-masquerade, sc-katrana.

1. **Setup.** `.gm off`; `.quest remove 6403`, `.quest remove 6402`; `.quest status 6402` = none. `.go xyz -9046.0 436.0 93.1 0`
   (about 6 yd from Rowe's spawn), a `gps_probe`. `.npc aiinfo` on Rowe (W2, recorded). Click Rowe: the page text (recorded, the
   fallback "Greetings" expected: P1) and **no** option. `.quest add 6402`; `.quest status 6402` = complete. Click Rowe: the option
   "Let Marshal Windsor know that I am ready." (P2); its absence with a page 9064 text fails the step "world busy".
2. **Signal** (F1-F5, P3). Choose the option: mark `g`. `pick_unit` Rowe and `.gps` at `g+7`: within 4 yd of (-9084.88, 419.23)
   (F1). Kneel recorded (F2). The wire create of 181987 within 2 yd of (-9095.84, 411.18) in `g+10..g+16` and its `gone` 10 s later
   (F3). The wire create of 12580 within 3 yd of (-9148.40, 371.32) in `g+11..g+18`: mark `s` (F4). 14389 by Rowe in `g+15..g+30`
   (F5); click Rowe in `g+31..g+35`: page 9064's text, no option (P3).
3. **Arrival** (A1-A5). One stands at wp0 + 6 yd (-9046.0 448.0). `pick_unit` Windsor, `.gps` in `s+15..s+20`: within 2 yd of wp0
   (A1). The wire create of 12581 near wp0 (A2); 8091 (recorded time from the arrival, A3); Rowe's salute (recorded, A4); 8090
   naming One in `8091+3..8091+7` (A5, the time recorded). The `gone` of 12581 in `8091+44..8091+58`.
4. **Hand** (Q1, Q2). Click Windsor: the quest frame offers 6402's completion; complete it; 6403 "The Great Masquerade" offered;
   accept: mark `a`. 8107 in `a+0..a+3` (Q2, J1).
5. **March** (J1-J6). 8109 in `a+4..a+8` (J2). In `a+9..a+14`: six wire creates of 68 within 2 yd of EM1-6, recorded with their
   guids (J3); 8119 to the zone (J4). `pick_unit` Marcus and `.gps` at `a+20`: within 2 yd of EM0 (J5). `pick_unit` Windsor, `.gps`
   at `a+22`: on the line wp0 -> wp1, more than 20 yd from wp0 (J6).
6. **Abort** (T3). At `a+25` select Windsor, `.die`: mark `x`. **Forbid** 8121 (Marcus's next line, due at `a+53`) in `x..x+30`,
   with a `gps_probe` at `x+29` in the window. Click Rowe at `x+3`: the option again (P2, T3). `pick_unit` Marcus, `.gps` at `x+5`:
   still at EM0, dismounted (recorded: defect 11).
7. **Again** (P2, F4, A5). Choose Rowe's option: mark `g2`; the create of 12580 in `g2+11..g2+18`: mark `s2`; 8090 naming One in
   `s2+15..s2+30`. Do not accept anything (6403 is in the log: nothing is offered; recorded).
8. **Idle** (T1, J3). Stand at wp0 + 6 yd. The six guards' `gone` in `a+248..a+256` (J3's 240 s). Windsor's `gone` in
   `s2+298..s2+304` (T1); a `gps_probe` at `s2+303`. Click Rowe at `s2+306`: the option again (P2: `PokeRowe` reset him).
9. **Restore.** `.quest remove 6403`, `.quest remove 6402`. `.go xyz -8953.9 524.0 96.4 0` (3 yd from Marcus's spawn), select
   Marcus, `.die`, `.respawn`; `.gps` on Marcus: within 3 yd of (-8953.95, 521.02), mounted (recorded). Back at Rowe: the page
   with no option (6402 removed). The first Windsor's corpse unsummons itself 7 min after `x` (named, not waited); nothing else
   running.

#### rv-masquerade (One + Pali)

`Lead faction: One (Alliance content); Pali the second seat (the group credit).` Not with rv-signal, sc-katrana, sc-the-attack,
sc-the-attack-idle, sc-the-attack-lost.

1. **Setup.** One and Pali grouped (the grouped-login recipe). Both `.gm off`; One: `.quest remove 6403`, `.quest remove 6402`,
   `.quest remove 6501`, `.quest add 6402` (complete). Pali: `.quest remove 6403`, `.quest add 6403`, `.quest status 6403` =
   incomplete (no hook: `QH2`); Pali `.go xyz -9046.0 448.0 93.1 0` and stays. One `.go xyz -8446.4 339.6 121.4 0` (the throne
   room), a `gps_probe`: Bolvar's page (click: his gossip, recorded text) as the premise (a broken Bolvar from an earlier run fails
   the step named "defect 1 left over"); the wire creates of 1756 within 25 yd of (-8437.96, 331.03): nine (recorded, K9's premise).
   One `.go xyz -9046.0 436.0 93.1 0`; `.npc aiinfo` on Rowe (W2); Rowe's option present (P2; else "world busy").
2. **Signal** (F1, F4). As rv-signal step 2 without F2 / F3 / P3: mark `g`, `s`; F1's `.gps`.
3. **Accept** (A1, A5, Q1, Q2). As rv-signal steps 3-4: A1's `.gps`, 8090 naming One, turn in 6402, accept 6403: mark `a`; 8107.
4. **Gate** (J1-J10). 8109, 8119 and the six 68 creates in their windows; Marcus at EM0 at `a+20` (J5); hop_to Windsor at
   `a+50`: within 2 yd of wp1 (J6). The eight lines of J7 at `a+53`, `+58`, `+63`, `+68` (emote), `+73`, `+78`, `+88`, `+93`
   (each window -2..+4 s); 8127 at `a+98`, 8128 at `a+101` (J8); `pick_unit` the guard of EM7 and `.gps` at `a+115` (within 2 yd
   of EM7, kneeling recorded); 8129 at `a+104`, 8130 at `a+114` (J9); 8205 at `a+125`, 8206 at `a+135` (J10).
5. **Walk** (J11-J13, L1). Marcus at his spawn at `a+175` (J12: hop and `.gps`, within 3 yd of (-8953.95, 521.02)). hop_to
   Windsor at `a+250` (within 3 yd of the line wp6 -> wp8, recorded leg). Count the salute lines (the eight ids, a guard entry
   as speaker) from `a+148` (L1, recorded). 8207 in `a+395..a+430` (J13); hop_to Windsor at `a+435`: within 2 yd of wp18.
6. **Word** (Q5, K1). At `a+440` click Windsor: page 5633's text and the option 8256 (Q5). Choose it: mark `w`; 8208 in `w..w+2`
   (K1).
7. **Keep** (K2-K5). One `.go xyz -8450.0 345.0 121.4 0` at `w+60` (beside wp23). `.gps` of Windsor at `w+72` within 2 yd of wp23
   (K2); 8210 at `w+70`; click Bolvar at `w+73`: no gossip frame and no quest frame (K3); 8212 at `w+74`; Anduin's `.gps` at
   `w+80` (recorded, K4); the nine lines of K5 at `w+79`, `+84`, `+88`, `+98`, `+103`, `+108`, `+113`, `+117`, `+122` (each
   window -2..+5 s).
8. **Reveal** (K6-K10). 20358's cast start in `w+123..w+128` (K6); `TargetByName("Lady Onyxia")` at `w+136` (K7); 8236, 8235,
   8237, 8238 in `w+134..w+148`, Bolvar's `.gps` at `w+143` within 2 yd of EM15 (K8). **`.gm on` right after 8238** (by clock at
   `w+144`). 8239 at `w+145`; at `w+147` count "Onyxia's Elite Guard" by `TargetNearestEnemy` cycling (nine, recorded) and the
   hisses (K9, recorded); 8247 at `w+150.5` (K10).
9. **Fight** (K11-K13, B1). 8246 at `w+151.5`: mark `k` (K11). 8248 and the `gone` of Onyxia in `k+5..k+9` (K12); Bolvar's health
   at `k+10` and `k+20` below his maximum (recorded, B1); 8266 at `k+21` (K13). From `k+22`: `TargetByName("Onyxia's Elite Guard")`,
   `.die`, nine times 2 s apart; count the nine "Onyxia's Elite Guard dies." lines (not Windsor's own "%s dies." which comes later):
   mark `d` at the ninth. `.gm off`.
10. **End** (B3, B4, Z1-Z3). The create of 1749 at her spawn in `d..d+5` (B4); Bolvar's `.gps` at `d+5` within 3 yd of (-8447.39,
    335.35) (B3); 8249 in `d+5..d+9` (Z1); 8250 one second later; One's `.quest status 6403` = complete (Z2); Pali's `.quest status
    6403` (his seat) = complete (recorded: defect 9); 8251 eight seconds later and Windsor dead: mark `z` (Z3); Bolvar's and
    Anduin's `.gps` at `z+20` within 3 yd of their spawns.
11. **Turn-in** (Q4, Z1). Click Bolvar: the quest frame (not his gossip page: Z1 recorded); turn in 6403; 6501 offered, not taken.
12. **Rowe** (P4). `.go xyz -9046.0 436.0 93.1 0`; click Rowe: page 9066's text (the fallback, recorded: defect 8), no option.
13. **Restore** (Z4). `.quest remove 6403`; click Rowe: the option back (Z4: `PokeRowe` at the death). `.quest remove 6402`,
    `.quest remove 6501`; Pali `.quest remove 6403`. `.go xyz -8446.4 339.6 121.4 0`: `.respawn` (the nine guards come back as
    1756 at their spawns: nine creates, counted); select Bolvar, `.die`, `.respawn`: his create at his spawn, and a click opens his
    gossip 61482 again (his flags whole). Windsor's corpse unsummons itself 7 min after `z` (named; open check 4). The Stormwind
    reputation (+200) stays (named).

## 6. Open checks (the lab, read-only)

1. The count of 68 / 1756 / 1976 spawns within 8 yd of the route wp2 -> wp21 (L1's expected number of salutes; a `creature` read).
2. The nine Royal Guards (51984, 10513-10520) within 25 yd of Katrana on every world, and none of them dead or moved by another
   package (K9).
3. Bolvar's and Katrana's live `npc_flags` on w1 / w2 now: a scene broken by a player before leaves defect 1 (an `.npc info` or a
   `creature` read).
4. Whether `.respawn` brings back a dead temporary summon (Windsor's corpse) on this core; if it does, the revived Windsor
   unsummons himself after his 5-minute idle timer (T1) and the Restore says so.
5. Whether the watcher tells Windsor's emote "Reginald Windsor dies." (8251, a monster emote) apart from the combat log's death
   lines (the guard count of step 9).
6. The lab's `Visibility.Distance.Continents` on every world (the reads at wp0 of a summon 122 yd away).

## 7. Notes for the first runs, lab questions

- Pick a time with no player at Rowe (w1 / w2): one Windsor at a time; a busy Rowe fails the Setup, named.
- The fight: by the template numbers the nine guards deal about 3500 per second to Bolvar and he kills one in about 45 s: alone the
  fight would take about 7 minutes and Bolvar lives only by his Lay on Hands. The card kills the guards (DECISIONS 1); never leave a
  run in the fight unattended (defect 3).
- Count the guards' "dies" lines, not "You have slain".
- The windows of the keep are from `w`; if the first C++ run shows a steady offset, move the windows by it once (the leg timers are
  per-update).

## 8. Coverage check (Opus)

### 8.1 Every row to its card

| Row | Card |
|---|---|
| W2, P2, F1, F4, A1, A5, Q1, Q2, J1-J6 | both |
| P1, P3, F2, F3, F5, A2, A3, A4, T1, T3 | rv-signal |
| P4, Q4, Q5, J7-J13, L1, K1-K13, B1, B3, B4, Z1-Z4 | rv-masquerade |

### 8.2 Module defects and rows defects

**Module defects** (numbered; the fix is for the module, R1 copies the fixed behaviour once it lands):
1. **Bolvar left without his gossip** (high): tick 50 removes Bolvar's and Katrana's quest giver and gossip flags (`rv:507-510`);
   tick 76 gives Bolvar back the quest giver flag only (`rv:693`). After every scene Bolvar has no gossip until his respawn (one
   day); a scene broken between ticks 50 and 76 (Windsor's despawn, a crafted abort) leaves Bolvar with neither flag (no 4185, no
   6403 turn-in) and Katrana with neither between 50 and 73. Fix: restore both from the template (`npc_flags` 3) at tick 76, and in
   `JustDied` / the despawn when the tick is between 50 and 75.
2. **The word does not reset the despawn timer** (medium): tick 43 sets 10 min (`rv:499`); a word after about 6 minutes, or a long
   fight, despawns Windsor in the scene: no credit, defect 1's flags, the elite guards left. Fix: 30 min at the word, and no despawn
   while `PhaseFinale`.
3. **No fail path when Bolvar dies** (high): the poll looks only for a living Bolvar (`rv:746`); dead, it waits for the despawn
   timer; the elite guards (faction 40) stay hostile in the throne room until killed or a restart; Bolvar is gone for a day. Fix:
   on a dead Bolvar, turn the living guards back (`UpdateEntry` 1756, evade), respawn Bolvar, and end the scene without credit.
4. **Rowe busy for good** (low): only `JustDied` and the despawn timer poke Rowe; a Windsor removed by any other path leaves
   `m_bWindsorUp` set until Rowe's own respawn. Fix: Rowe checks for a living summoned Windsor (his stored guid) in his gossip.
5. **The corpse repeats** (low): `PhaseFinale` is never cleared in `UpdateAI_corpse`: every 5 s for 7 min Bolvar and Anduin are
   turned to their spawn facing (also while walking home or with a player), and a 12756 within 150 yd becomes 1749. Fix: clear it
   after the first pass.
6. **`DragsGUIDs` unbounded** (low today, undefined behaviour past ten): case 68 stores every 1756 within 25 yd, dead ones too, with
   no bound (`rv:615-627`); case 71 releases at most nine (`rv:647`). Fix: bound by the array, skip the dead, release all stored.
7. **The shared timer** (low): the unmount, Begin and greet branches subtract from one `Timer` in the same update (`rv:266-318`):
   8091 comes about 1 s after the arrival (the code says 2), the greet about 2 s after the salute (says 5 and 2 in sequence).
   Fix: one timer per branch.
8. **Rowe's pages have no text** (medium): `npc_text` 9063, 9065, 9066 do not exist; the client shows "Greetings $N" (`QH`) instead
   of 14385, 14387, 14390. Fix: the three `npc_text` rows (world rows, R1 ships them: DECISIONS 2).
9. **Credit at any distance** (low): `CompleteQuest` credits every group member with 6403 incomplete wherever he is (`rv:83-90`).
   Fix: the group reward distance (`IsAtGroupRewardDistance`).
10. **Unchecked gossip selects** (low): Windsor's select does not check the player (`rv:820-835`; reachable only by a crafted
    packet, the option is the escort player's); Rowe's select does not check `m_bWindsorUp` (P5). Fix: check both.
11. **An aborted march leaves its props** (low): a death or despawn between ticks 2 and 29 leaves Marcus dismounted at EM0 (15 yd
    from his spawn) until his next respawn, and the six summoned guards for the rest of their 240 s. Fix: in `JustDied` / the
    despawn before tick 29, respawn Marcus as tick 29 does.
12. **Dead code** (low): `at_stormwind_gates` (always false), `globalWindsorLastSpawnTime`, `MasqueradeDialogSteps`,
    `FACTION_BOLVAR_NORMAL`. Fix: delete them with the `scripted_areatrigger` row 2786.

**Dangling-pointer notes:** no raw pointer is kept across updates (guids and `FindNearestCreature` only). Three unchecked
`static_cast`s of another creature's AI: `PokeRowe` on Rowe (`rv:69`), Windsor's gossip on himself (`rv:810`, `rv:826`) and Rowe's
step 3 on the summoned Windsor (`rv:916`). They are safe while both script names stay; a partial as-rows change (one of 17804 / 12580
without the other) turns them into undefined behaviour: R1's as-rows and restore change both together, and the fix uses
`dynamic_cast` (as `QuestAccept` already does).

**Core notes:** 1. `UPDATE_ENTRY` 27 does not re-make the AI (`SC`): the C++ calls `AIM_Initialize` (C1). 2. A missing `npc_text`
falls back silently (`QH`); no load-time warning names a script's page id.

**Rows defects:** none written yet (no rows exist). The rows world today has no event at all (D1-D3).

**The rows package plan R1** (`rv-rows`, id block **5503001-5503099**):
- **The block is free:** `git grep` of `55030[0-9][0-9]` on `fork/1181dev` (95737e76c) in `sql/`, `modules/` and `src/`: no hit; no
  `test-cases/*/SHEET.md` on `fork/tc/cards-new-way` or any `fork/tc/*` branch uses it (the nearest are Mirage Raceway's
  5502901-5502999 and Fireworks Show's 5502801-5502899; the only higher `550xxxx` number in them is 5505024, a spell attribute
  value); no package under `Claude outputs/d6-wip/` uses it (the only `5503`-`5509` number there is 5509991); 5503099 is below
  16777215. **Quest scripts:** `quest_start_scripts` / `quest_end_scripts` id 6403 and 6402 are free (base and every update), but R1
  writes none (1.15).
- **Pages:** `npc_text` 9063, 9065, 9066 on the broadcasts 14385, 14387, 14390 (the module's own ids, free; defect 8, both modes).
- **Rowe:** `gossip_menu` 5503001 (page 9063 default; 9065 under "6402 taken complete (QUESTTAKEN 9 value 2) or rewarded (8), 6403
  not complete, Rowe's object data 0 = 0"; 9064 under object data 0 = 1; 9066 under 6403 complete), the option (broadcast 14388)
  with the P2 condition; `creature_template.gossip_menu_id` 17804 -> 5503001. The option's script: `REMEMBER_UNIT` 107 the player,
  object data 0 = 1, `MODIFY_FLAGS` 4 gossip off, `SET_RUN` 25, `SET_SPEED_RATE` 108 1.1, `MOVE_TO` 3 point 0 then point 1, `EMOTE`
  kneel, 5 s, `SUMMON_OBJECT` 76 181987 (10 s), 1.5 s, `TEMP_SUMMON_CREATURE` 10 12580 (manual despawn, 1.5 h) with its own script:
  `SET_ACTIVEOBJECT` 21, `MOUNT_TO_ENTRY_OR_MODEL` 24 2410, `MODIFY_FLAGS` quest giver off, `MOVE_TO` wp0 with pathfinding; then
  Rowe `MOVE_TO` home, gossip on, `TALK` 14389.
- **Windsor (EventAI on 12580, inert under the module):** MOVEMENT_INFORM 29 at wp0 -> dismount, `CAST_SPELL` 15 20000 (triggered),
  2 s, `TALK` 8091, Mercutio's walk (`MOVE_TO` on the nearest 12581; EventAI on 12581: MOVEMENT_INFORM -> `DESPAWN_CREATURE` 18),
  5 s, Rowe's salute, 2 s, quest giver on, `TALK` 8090 at the remembered player (the fixed timing, D6); QUEST_ACCEPT 19 6403 ->
  `REMEMBER_UNIT` the acceptor, quest giver off, object data 1 = the phase, and the march as one `generic_scripts` chain with
  millisecond delays (`SF_GENERAL_DELAY_MS`): the 78 ticks' `TALK`, `TEMP_SUMMON_CREATURE` 68 ×6 (240 s) and the invisible 1749
  (`MORPH` 11686, 10 s, zone yell 8119), Marcus's `MOVE_TO` / dismount / `STAND_STATE` / `RESPAWN_CREATURE` 71 even-if-alive, the
  legs' `MOVE_TO` with their computed constants (the C++'s 1000 + distance / 2.5 per leg); the stop at wp18 with gossip on.
- **The salutes:** OOC_LOS 10 on 12580 (8 yd) under "entry 68 / 1756 / 1976 alive, Windsor's phase marching, Windsor's z above
  118 false (D5), the guard's object data 3 = 0": the guard faces, salutes, says one of the eight (two `TALK` steps of four ids
  behind `CHANCE_FRACTION` 108 1 in 2), object data 3 = 1, `UNIT_LIST` 188 add to Windsor's list 1; the end and the despawn scripts
  clear the list's object data (`START_SCRIPT_FOR_ALL` 68 type 7).
- **The word:** Windsor's `gossip_menu` 5503002 (page 5633) with option 8256 under `IS_MAP_EVENT_TARGET` 107 / the remembered
  player and phase "waiting"; its script: `TALK` 8208, flags 0, despawn timer reset (fixed defect 2), the keep chain.
- **The scene:** `MODIFY_FLAGS` on Bolvar and Katrana, the dialog, `CAST_SPELL` 20358, `UPDATE_ENTRY` 27 Katrana -> 12756 with
  `MODIFY_FLAGS` SPAWNING | IMMUNE_TO_NPC, `START_SCRIPT_FOR_ALL` over 1756 within 25 yd of her: `UPDATE_ENTRY` 12739, SPAWNING,
  the hiss at 1 in 3, `UNIT_LIST` add; `CAST_SPELL` 20465 at Windsor (HIT_BY_SPELL 8 20465 on Windsor -> `UNIT_STATE` 95 feign
  death); `SET_FACTION` 22 11 with restore at combat stop on Bolvar; over the list: SPAWNING off, `ADD_THREAT` 75 5000 direct,
  `ATTACK_START` 26 forced on Bolvar; Onyxia's yell, 20466, `DESPAWN_CREATURE`.
- **The end:** a new EVADE event on Bolvar (beside 174803) under "Windsor's phase fighting" (inert on a C++ world: 1.15): Windsor's
  end chain: Bolvar's walk, faction cleared, 5 s, 8249, both flags back (fixed defect 1), kneel, 1 s, `START_SCRIPT_ON_GROUP` 90
  on the remembered player -> `QUEST_EXPLORED` 7 6403 under QUESTTAKEN 9 value 1 (at the group distance once defect 9 is fixed),
  8250, 8 s, 8251, `CAST_SPELL` 5 on himself, the home walks, once (D7); a DEATH event -> Rowe's object data 0 = 0 (Rowe by DB guid
  1184053, target type 9).
- **The timers:** TIMER_OOC 1 on Windsor per phase (5 min idle, 10 min waiting, 30 min marching) -> Rowe reset + `DESPAWN_CREATURE`.
- Every generic script, condition, gossip menu and EventAI id in 5503001-5503099 (the march chain is one script id with many
  steps); `areatrigger` 2786 untouched; the package passes `scripts/package_gate.py`.

**Core requests (named):**
- **C1** `UPDATE_ENTRY` 27 datalong2 = 1: re-make the AI after the entry (`AIM_Initialize`), for K9's elite guards (else D4: they
  keep 1756's EventAI, no Enrage).
- **C2** (optional) a condition "the target is in the source's unit list N": the salute's once-per-guard without writing the
  guards' object data (D5).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | P2 on a missing option; F3 / F4 / J3 on a missing create or one away from its point; A1 / J5 / J12 / K2 / B3 on a `.gps` away from the point; every line on its absence in its window; K3 / Z1 on a frame that opens; Z2 on 6403 not complete; T1 on Windsor still there at `s2+304`; T3's forbid on 8121 after the death |
| 2. GM-set vs played | played: Rowe's option, the quest turn-in and accepts, the word, the turn-in at Bolvar; GM-set: the hops, `.quest add` / `.quest remove`, `.die` on Windsor (the abort) and on the nine guards, `.respawn`, the grouped login |
| 3. places a player cannot reach | none: the gate, the streets and the throne room are open |
| 4. which world | in-card: `.npc aiinfo` on Rowe (W2, recorded) |
| 5. shortcut kills | the nine elite guards by `.die` after 20 s of the real fight (B1 recorded); the fight's own abilities are world rows (B2) |
| 6. anchored windows | `g`, `s`, `a`, `x`, `w`, `d`, `z` set by the card's acts or a wire create; `k` by clock from `w`; no `wait_for` on a module line |
| 7. scaled | none: the real constants (5 / 10 / 20 / 30 min, 240 s, 10 s, the leg timers) |
| 8. what the card does not see | the E and U rows (section 3); the texts (benilla); the emotes (recorded); the guards' and Bolvar's abilities |
| 9. console errors | `forbid_err` from Setup |
| 10. staleness | `depends` = `core:modules/mod-event-stormwind-rendezvous/`, `rows:<stamp of rv-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | the hops, the quest premises, `.gm off`, the reads of Rowe, Bolvar and the nine guards; no event start (none exists) |
| 12. the lead's faction | One: Alliance content (race mask 589, Stormwind); Pali the second seat only |

## DECISIONS (for the reviewer; the default first)

1. The fight (B1, defect 3).
   - Default: 20 s of the real fight recorded, then GM `.die` on the nine guards; B2 not judged.
   - Alternative: let the fight run to its end (about 7 minutes by the templates, Bolvar's death possible).
2. Rowe's missing pages (defect 8).
   - Default: R1 ships `npc_text` 9063, 9065, 9066 on 14385, 14387, 14390 (both modes; P1 / P4 then judged on the texts).
   - Alternative: R1 makes new pages in its block equal to the fallback "Greetings $N" (parity with today's C++, texts still missing).
3. The module fixes before R1 (defects 1, 2, 3, 5, 6, 7, 9, 10, 11).
   - Default: fix the module first; R1 copies the fixed module; the cards' recorded clauses become judged.
   - Alternative: R1 copies the module as it is (Bolvar's lost gossip, the corpse repeat and the far credit in rows too).
4. The elite guards' AI (C1, D4).
   - Default: R1 ships `UPDATE_ENTRY` now and records D4; the cards never read the enrage.
   - Alternative: wait for C1 before R1.
5. rv-masquerade's 15 minutes.
   - Default: one card (the keep cannot start without the march).
   - Alternative: cut at the word with the march as an unjudged Setup (no time saved).
6. The rows run before R1.
   - Default: the full length with per-world `expect_fail`s (every clause named).
   - Alternative: stop the rows run after the Signal step's failed premise (needs a runner stop).
7. The accept on the rows world.
   - Default: an EventAI QUEST_ACCEPT event on 12580 (inert under the module); no `quest_start_scripts` 6403.
   - Alternative: `quest_start_scripts` 6403 with the module's `QuestAccept` hook removed in the same fix.
8. The dead code (X2, defect 12).
   - Default: delete it and the `scripted_areatrigger` row 2786 in the fix; R1 writes nothing for it.
   - Alternative: keep it (it never runs).

## Counts

72 mechanic rows: M 55, E 12, U 5. The out-of-scope table 1.14 is not counted.

| Class | Rows |
|---|---|
| M (55) | W2, P1, P2, P3, P4, F1, F2, F3, F4, F5, A1, A2, A3, A4, A5, Q1, Q2, Q4, Q5, J1, J2, J3, J4, J5, J6, J7, J8, J9, J10, J11, J12, J13, L1, K1, K2, K3, K4, K5, K6, K7, K8, K9, K10, K11, K12, K13, B1, B3, B4, Z1, Z2, Z3, Z4, T1, T3 |
| E (12) | W1, V1, V2, Q3, Q6, L2, L3, B2, Z5, T2, X1, X3 |
| U (5) | P5, B5, X2, X4, X5 |

D: 7 (D1-D7). Cards: 2 (rv-signal, rv-masquerade). Module defects: 12; core notes: 2; rows defects: 0; core requests: 2 (C1, C2).
