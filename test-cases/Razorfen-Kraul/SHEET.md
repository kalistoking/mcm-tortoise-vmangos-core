# Razorfen Kraul (map 47): the audit sheet

The sheet behind `rfk_cards.py`: every mechanic of the dungeon, where the C++ and the rows implement it, what a card can read, and
where the two worlds differ. Same structure as `test-cases/Deadmines/SHEET.md`. Row ids (F1, K2, W5, G3, R2 ...) are cited in the
quotes of the generated cards; D-numbers are the parity differences of section 1.9.

Sources, all read in this worktree (core `fork/tc/cards-new-way` f8ffc8030):

- C++: `modules/mod-razorfen-kraul/src/razorfen_kraul.cpp` (Defender), `instance_razorfen_kraul.cpp` + `razorfen_kraul.h` (the ward),
  `razorfen_kraul_quests.cpp` (Willix, the gopher), `mod_razorfen_kraul_loader.cpp` (registration).
- Rows: `sql/d6/razorfen_kraul_as_rows.sql` (Defender, ward), `razorfen_kraul_quests_as_rows.sql` (Willix, gopher), and the restore files
  `razorfen_kraul_restore.sql`, `razorfen_kraul_quests_restore.sql` (lab worlds only, error 1146 on d6_world/tw_world).
- Base data: the `tw_world` dumps in this worktree (they may lag the live worlds, so every position below is an open SELECT, section 6).

World convention: ONE card per mechanic, the same file run twice by the lab, on a C++
world (mod-razorfen-kraul loaded; i1, i2) and on a rows world (the module not loaded, the as_rows SQL applied; i3, w1). The world picks the
mode; the card neither cleans nor switches it: no clean/restore SQL, no `.reload`, no `[env] d6` pin. What the as_rows state adds on a C++ world is
read in section 7 (it adds nothing). A boss or event the module does not touch is ONE card for both worlds as before (`world = any`).

The module has no per-creature console line (its only lines are the start-up ones, `mod_razorfen_kraul_loader.cpp`), so the world proof is
`.npc aiinfo`: the C++ world shows the class (`RazorfenDefenderAI`, `npc_willix_the_importerAI`, `npc_snufflenose_gopherAI`), the rows world
`CreatureEventAI`. The Setup premise of each Defender / Willix / gopher card accepts either line (`expect` with `any`), so it names the mode the run played
(and fails if the unit runs neither); there is no per-world premise and no console forbid.

Classes: **M** measurable (wire / chat / trt.log / Lua read, a number a clause can hold), **E** eyes (a shot a person judges), **U** unobservable
(with the reason). Parity: `=` same on both worlds, or a D-number.

## 1. Inventory

### 1.1 Units (map 47, base dump)

| Unit | Entry | Guid | Position | L / HP | AI |
|---|---|---|---|---|---|
| Overlord Ramtusk | 4420 | 87386 | 2203.13 1640.05 85.90 | 32 / 7399 | EventAI 442001-442004, list 44200 |
| Charlga Razorflank | 4421 | 87487 | 2189.11 1860.55 79.06 | 33 / 9280 | EventAI 442101-442106, list 44210 |
| Agathelos the Raging | 4422 | 87486 | 1994.40 1976.44 63.29 | 33 / 8880 | EventAI 442201-442205, list 44220, waypoints |
| Aggem Thorncurse | 4424 | 87357 | 2082.31 1463.54 73.18 | 30 / 4055 | EventAI 442403, list 44240 |
| Blind Hunter | 4425 | 87485 | 2200.76 1978.19 56.72 | 32 / 5285, rank 2 | none |
| Death Speaker Jargba | 4428 | 87400 | 2146.43 1411.24 73.95 | 30 | no ai_name, list 44280 |
| Earthcaller Halmgar | 4842 | 590008 | 2118.58 1695.32 80.33 | 32 / 3108 | EventAI 484201-484202, list 48420 |
| Roogug | 6168 | 87346 | 2142.99 1581.57 80.38 | 28 | EventAI 616801, list 61680 |
| Death's Head Ward Keeper | 4625 | 87481, 87482 | 2069.23 2015.30 64.04; 2063.81 2008.77 64.21 | 15 / 328 | EventAI 462501 (death -> SET_INSTANCE_DATA) |
| Ward Guardian | 4427 | 87478, 87480 | 2067.27 1999.35 64.93; 2076.73 2009.28 62.52 | | EventAI 442701 (Healing Wave, flee 15 %) |
| Razorfen Defender | 4442 | 17 spawns: 87294 (2020.4 1493.4 74.5), 87351 (2030.6 1498.1 73.0), **87359 (2036.8 1475.8 67.6)**, 87316, 87323, 87334, 87345, 87354, 87355, 87362, 87374, 87375, 87377, 87380, 87396, 87397, 87398 | | | C++ `RazorfenDefenderAI` / EventAI 444201-444206 |
| Willix the Importer | 4508 | 87445 | 2197.13 1783.80 65.57 | | C++ `npc_willix_the_importerAI` / EventAI 450801-450809 |
| Snufflenose Gopher | 4781 | summoned by item 5880 (spell 6918) | at the player | | C++ `npc_snufflenose_gopherAI` / EventAI 478101-478104 |
| Raging Agam'ar | 4514 | summoned by Willix at WP14 and WP44 | see W5, W8 | | plain |
| Rotthorn | 62503 | 2589523 | 1974.23 1830.85 82.71 | 32 / 9812, rank 1 | ai_name EventAI with no events, list 62503 (Turtle-custom, core `sql/database_updates/world/20260620152800_world.sql:154`; not in the base dump) |
| Stone Rumbler | 4528 | no static spawn: summoned by Halmgar and Roogug at spawn (8270, SUMMON_PET) | beside its summoner | | plain |
| Heralath Fallowbrook | 4510 | | | | quest giver, no script |
| the trash | 27 more entries (41 spawned entries on map 47: 36 EventAI, 22 with a spell list, 2 with a script name) | | | | the same rows on both worlds (section 1.8b) |

Defender 87359 is the card unit: its nearest 4442 neighbours are 87351 (23.1 yd) and 87294 (24.0 yd), the next non-Defender 32 yd away. The cards
kill the two neighbours with GM hits (marked FALLBACK, setup) so the spell counts of the entry are one unit's.

### 1.2 Objects

| Object | Entry | Guid | Position | Note |
|---|---|---|---|---|
| Agathelos's ward | 21099 (type 0 door) | 35698 | 2060.41 2015.70 62.38 | spawn state 1 (shut); the only door in the map. Wire guid `0xf110` `<<48` `\|` entry `<<24` `\|` guid = `go_guid(21099, 35698)` in the generator |
| Blueleaf Tuber | 20920 (15) | 632448 (nearest to 2079 1674), 632450 (32 yd on), 632456 (20 yd above), 632457 | | hidden at start (not spawned, Interact Condition) |
| Tuber Node | 20919 (17) | 3998440, 3998428 (6-7 yd from 2079 1674) | | the crate (spell 6918) needs one within 50 yd (spell focus 23) |
| Ghost Gate | 180322 | | | not used |

### 1.3 The way in

The instance is entered by `.go creature <guid>` from outside, as the old cards (`.instance unbind 47` from the Barrens point
`-4708 -3727 54.86` on map 1 first, a35's point at the floor + 0.25, FD2). No door stands between the entrance and any boss except the ward in front of Agathelos, so
the other bosses are reached by the hop. Agathelos too (a card tests only what it is for): his card ports past the shut ward
(`.go creature 87486`, FALLBACK); the keepers and the ward are rfk-ward's mechanic, not a walk-in of his.

## 1.4 Razorfen Defender (F)

| # | Mechanic | C++ (file:line) | Rows (file:line) | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|---|
| F1 | Defensive Stance 7164 on himself at spawn | razorfen_kraul.cpp:52-57 (Reset, runs in the constructor) | as_rows:25, 34 (444201, type 11 spawn, cast 7164, datalong2 2) | once at creation | `.list auras` on the picked unit: `id: 7164 eff: 0 type: ` in chat (round 1: the client's UnitBuff on an NPC is empty), shot | M | = |
| F2 | the stance again after an evade | :52-57 (Reset on evade) | as_rows:26, 35 (444206, type 7 evade) | at evade | nothing: an evade needs a hook (a GM drop is unproven) | U | = (D1 flag) |
| F3 | `SetInCombatWithZone` on aggro | :59-62 | as_rows:27, 36 (444203, type 4 aggro, command 49) | at aggro | nothing: with a party of one it changes nothing a clause can see | U | = |
| F4 | Improved Blocking 3248 on himself, first | :77-83 (timer 1000 at Reset) | as_rows:28, 37 (444205, type 0, 1000/1000/6000/9000, flags 9) | 1.0 s after the aggro | `spell 3248 by 4442` inside 2.5 s of the attack start; none inside 0.5 s | M | D2 |
| F5 | Improved Blocking repeat | :77-83 (`urand(6000, 9000)` after CAST_OK) | as_rows:28 | 6-9 s | `spell 3248 by 4442` at least 2 in 12 s | M | = |
| F6 | Shield Bash 11972 on the victim, first | :69-75 (timer 6600 at Reset) | as_rows:64 (444202 turned to type 0, 6600/6600/8100/8100, flags 13) | 6.6 s into the fight | `spell 11972 by 4442` inside 9 s; none inside 6 s | M | D2 |
| F7 | Shield Bash repeat | :69-75 (8100 after CAST_OK, a failed cast is retried every tick) | as_rows:64 (repeat 8100) | 8.1 s | at least 2 in 17 s | M | D3 |
| F8 | cast flag of 7164 / 3248 | :56, :80 `true` = flag 1 (interrupt previous, not triggered) | as_rows:34, 35, 37 `datalong2` 2 (triggered) | | nothing: a Defender has no mana, no cast to interrupt | U | D1 |
| F9 | the world class | `RazorfenDefenderAI` (script_name `razorfen_defender`) | `CreatureEventAI` (ai_name) | | `.npc aiinfo` | M | = (the proof) |

Before the migration the rows had Shield Bash as a 0-5 yd range event at 12-17 s (`razorfen_kraul_restore.sql:10`, 444202): the as_rows file turns it
into the C++ timer, so F6 and F7 are the clauses that would go red on an unmigrated world.

## 1.5 Agathelos's ward and the keepers (K)

| # | Mechanic | C++ | Rows | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|---|
| K1 | one keeper dead: the ward stays shut | instance_razorfen_kraul.cpp:68-98 (`SetData(TYPE_AGATHELOS)`: `--remaining`, nothing at 1) | as_rows:44 (462501 step 1, command 37 slot 2 +1), :50 (open door, condition 47001 = slot 2 reached 2) | | no `go~ 21099` and no `move 4422` inside 8 s of the death | M | = |
| K2 | the second keeper opens the ward | :68-98 (`remaining == 0`: encounter data, `DoUseDoorOrButton(ward)`) | as_rows:50 (step 2, command 11 on guid 35698, condition 47001) | at the second death | `go~ 21099 state 1 -> 0 [guid]` inside 8 s | M | = |
| K3 | Agathelos runs off along his path | :77-83 (`SetWalk(false)`, `WAYPOINT_MOTION_TYPE`, `MoveWaypoint()`) | as_rows:56 (command 25 run), :62 (command 20 type 2) on guid 87486, condition 47001 | at the opening | `move 4422 run to` inside 14 s; none with `walk to` | M | = (D7 path) |
| K4 | the ward open again after a re-entry | :42-53 (`OnObjectCreate`: ACTIVE if the encounter is DONE), :88-96 (Save on DONE) | as_rows:66-70 (`gameobject_spawn_state`, state 0, condition 47001) | on load | nothing: needs a saved instance and a second run | U | D6 |
| K5 | the keeper count | :55-66 (`OnCreatureCreate` counts the keepers created) | condition 47001 = a fixed 2 deaths | | nothing: the map has exactly two keepers; a keeper respawn is not played | U | D5 |
| K6 | the death rule itself | DB event 462501 (type 6) -> command 37 (1, 3) | the same event, extra steps added | | covered by K1/K2 | M | = |

## 1.6 Willix the Importer (W)

| # | Mechanic | C++ | Rows | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|---|
| W1 | accept: ready line, faction 113, no immunity, no npc flags | razorfen_kraul_quests.cpp:136-147 (`QuestAccept`: `Start`, SAY_WILLIX_READY) | quests_as_rows:149-156 (quest start script 1144 steps 2-6; condition 230121 = C++ loaded -> over) | at the accept | chat "Finally getting out of here"; `.npc info` "Faction Template: 113." and "npcFlags: 0." (3 before); quest in the log, not done | M | = |
| W2 | WP2 line "Up there is where Charlga Razorflank resides" | :92-94 | :80 (450801 type 29, point 2) -> 450871 | WP2, about +26 s | chat; Lua `trtheard` | M | = |
| W3 | WP6 "There's blueleaf tuber in this trench!" | :95-97 | :81 (450802) | about +84 s | chat | M | = |
| W4 | WP9 "There could be danger around every corner here." | :98-100 | :82 (450803) | about +117 s | chat | M | = |
| W5 | WP14 "I don't see how these foul animals live in this place..." + 2 Raging Agam'ar at (2151.420 1733.18 52.10), (2144.463 1726.89 51.93), 25 s out-of-combat despawn | :101-106, `JustSummoned` AttackStart(Willix) | :83, :102-103 (450804, command 10) | about +160 s | chat; wire `at 2151.4 1733.2` and `at 2144.5 1726.9` once each; the combat log of a boar and Willix inside 16 s of the line (no GM pulse for 10 s); shot; then the boars die to the GM's `.aoedamage 50000 35` | M (+E) | = |
| W6 | WP25 "I think I see a way for us to get out of this big twisted mess of a bramble." | :107-109 | :84 (450805) | about +267 s | chat | M | = |
| W7 | WP33 "Glad to be out of that wretched trench..." | :110-112 | :85 (450806) | about +306 s | chat | M | = |
| W8 | WP44 "Finally! I'll be glad to get out of this place." + 2 boars at (1956.433 1597.97 81.75), (1958.971 1599.01 81.44) | :113-118 | :86 (450807) | about +352 s | chat; wire `at 1956.4 1598.0` and `at 1959.0 1599.0`; the boar-Willix combat log inside 12 s; shot | M (+E) | = |
| W9 | WP45 "I think I'll rest a moment and catch my breath..." | :119-125 | :87 (450808) | about +364 s | chat | M | = |
| W10 | the end: quest credited to the group, npc flags 2 (questgiver only), Willix stands | :119-125 (`GroupEventHappens(1144)`, QUESTGIVER flag, pause for good) | :111 (450808 credit), set flags 2, home on the spot | WP45 waits 30 s (script_waypoint), WP46 is never walked | `qlog done=1`; `.npc info` "npcFlags: 2."; no `move 4508` from the step start to the turn-in click (WP45's 30 s wait ends inside it) | M | = |
| W11 | the turn-in | quest 1144 | quest 1144 | | `qlog absent` after the reward click, shot | M | = |
| W12 | his aggro line to the attacker, 4 chances in 7 | :64-82 (`urand(0, 6)`, cases 0-3) | :88 (450809, command 39 random of 4 lines, 4 in 7, condition 230121) | random | nothing: random, and a line needs him hit | U | D11 |
| W13 | the failure (he dies / the whole group is away or off the quest) | npc_escortAI fail | :130 (450821 generic script, command 70) | | nothing: not played, the rows' FAIL script is unit-tested only | U | D12 |
| W14 | immune to NPCs after a respawn | :57-61 (`JustRespawned`) | the template flags (`flags_extra` 1048579); the start script removes it | | nothing readable on the client | U | = |
| W15 | he walks the path | :143 (`Start(false, ...)`: walk) | quests_as_rows:149-156 (1144 step 9, command 60: the template walk) | | `move 4508 walk to` and no `move 4508 run to` between the accept and WP9 (round 1: his chase of the WP14 boars is a combat run) | M | = |
| W16 | the credit goes to every group member (`GroupEventHappens`) | :124 | 450808 (command 7, the group) | | nothing: a card's party is One alone, a second member's quest log is not read | U | = |

## 1.7 The Snufflenose gopher (G)

| # | Mechanic | C++ | Rows | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|---|
| G1 | the crate (item 5880, spell 6918) summons the gopher, "nervously crawls from the crate" | :168-175 (constructor: SAY_GOPHER_SPAWN, follows the owner) | quests_as_rows:89, 116 (478101, type 11, line 478140) | at the summon | Lua `gopher=Snufflenose Gopher` selectable, `trtheard('nervously crawls from the crate')`, shot | M | = |
| G2 | the Command (item 6684, spell 8283) with the gopher NOT selected does nothing | :294-310 (`EffectDummyCreature`: no gopher target -> `SendPetCastFail(8283, 0x0A)` after the cast) | spell_script_target (8283, 1, 4781) with condition 10478151 (quests_as_rows:43-45): CheckCast refuses | at the use | no "wiggles its whiskers", no "sniffs at the ground" (also 8 s on), the tuber stays "Not spawned" | M | D9 |
| G3 | the Command with the gopher selected: "wiggles its whiskers", "sniffs at the ground" | :311-326 (SAY_GOPHER_COMMAND, `DoFindNewTuber`, SAY_GOPHER_FOUND) | :90-91, 117-119 (478102 / 478103), :137 (478120, line 478142) | at the use | `trtheard` of both lines | M | = |
| G4 | it walks to the nearest hidden, covered tuber in 60 yd and digs it up: the tuber is spawned for 3 minutes and no longer covered | :196-217 (`MovementInform`: `SetRespawnTime(3 min)`, `Refresh`, clear INTERACT_COND), :219-249 (`DoFindNewTuber`: nearest 20920 within 60 yd, not spawned, INTERACT_COND, LOS from the owner, \|dz\| <= 15, not already found) | :92, 122, 140-141 (478104 / 478121: uncovered, 180 s), :118 (478102 command 39, target type 28, condition 47018) | about 12 s | wire `go+ 20920`; `.gobject info 632448` "Object is spawned." and no "Interact Condition"; shot | M (+E) | D10 |
| G5 | a second Command goes to the next tuber (632450), the first stays up | :219-249 (the found list) | :118 + condition 47018 (a dug tuber is no longer hidden) | about 16 s | `.gobject info 632450` / `632448` | M | D10 |
| G6 | a tuber 20 yd above the owner is not taken (\|dz\| <= 15) | :219-249 | condition 47018 (B260: the owner's height) | | "wiggles its whiskers" yes, "sniffs" no, 632456 "Not spawned" 12 s on | M | = |
| G7a | the 3 s follow hold after the spawn: a Command in it only un-pauses (whiskers, no search) | :170-194 (constructor `SetFollowPaused(true)`, Reset timer 3000), :274-285, :317-322 | 478101 (phase 2, timer 478105 3000 ms); in phase 2 a Command runs 478103 (whiskers, follow, phase 0), not 478102 | 3 s from the spawn | `rfk-gopher-hold`: the stick fired by an OnUpdate the frame the gopher is selectable (premise: the wire's `spell 8283 by player` inside 2.5 s of the gopher's create block `seen 4781`); `wig=true`, `sniff=false` (and 8 s on), 632448 "Not spawned", no `go+ 20920`; a second Command after the hold digs (premise) | M | = in the rfk-rows wip (D8); the shipped d6 line has no hold |
| G7b | the 5 s hold after a dig: a Command in it only un-pauses | :196-217 (`m_followPausedTimer = 5000`), :317-322 | 478104 (phase 2, timer 5000) | 5 s from the arrival | nothing: the "no search" is only visible with a second valid tuber in the owner's sight, and neither spot has one (from 2079 1674 the search after the dig finds nothing: a42g i1-20261019-212720, i2-20261019-212744) | U | = |
| G7c | a Command during the walk to a tuber cancels it | :317-322 (`m_bIsMovementActive` false, target cleared) | 478103 (follow) | | nothing: the walk to 632448 is about 4 yd, shorter than the 1.5 s cast plus the 1 s cooldown | U | D8 residual |
| G8 | the client's cast-fail text on the refusal | :309 | CheckCast `SPELL_FAILED_BAD_TARGETS` | | nothing: `SendPetCastFail` has no rows command (README D9 residual), the client text differs by design | U | D9 |
| G9 | the gopher is faction 35 | :189-194 (Reset over the owner's faction that `EffectSummonGuardian` set) | 478101 SET_FACTION 35 (rfk-rows D13) | at the spawn | `.npc info` "Faction Template: 35." on the selected gopher | M | = in the rfk-rows wip (D13); the shipped d6 line has none |

## 1.8 The bosses (R, C, A, M, J, H, O, B, T)

All of them run the same rows on both worlds (the module binds no script to them): one card each.

| # | Mechanic | Rows (events / list) | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|
| R1 | Ramtusk: Battle Stance 7165 at spawn | 442001 (type 11) | once, no duration | `.list auras` on the picked Ramtusk: `id: 7165 eff: 0 type: ` in chat, as F1 | M | = |
| R2 | aggro yell "Victory! For Agamaggan!" (6178) and call for help | 442002 (type 4, say 6178, command 50) | at aggro | chat anchored on the attack start; the call for help is nothing a clause reads (U) | M | = |
| R3 | Thunderclap 15548 | 442004 (type 9, 0-10 yd, 8000-14000) | a range event: time 0 at EnterCombat (CreatureEventAI.cpp:703-711), so the first fires on the first 500 ms tick in range (:1022-1027); 8-14 s repeat | `spell 15548 by 4420` inside 3 s; at most 1 inside 7.5 s; 2 in 16 s | M | = |
| R4 | Battle Shout 9128 | list 44200 (init 1-3 s, repeat 30-45) | | `spell 9128 by 4420` inside 5 s | M | = |
| C1 | Charlga: aggro yell "Troublesome whelps. I'll teach you to interfere!" (6179) | 442102 | at aggro | chat | M | = |
| C2 | the yell at 60..41 %: "You outsiders will pay for encroaching on our land!" (6181) | 442103 (type 2, 60/41) | | chat after the 60 % mark (hp_to), none before | M | = |
| C3 | the yell below 40 %: "Bah! My power rules here!" (6182) | 442104 (type 2, 40/1) | | chat after the 40 % mark, none before | M | = |
| C4 | death yell "Our new allies will avenge us!" (6183) | 442105 (type 6) | | chat anchored on `hp- 4421 0/` | M | = |
| C5a | Purity 8361 on herself | list 44210 (self, initial 9-13 s, repeat 9-15) | | `spell 8361 by 4421` inside 16 s of the attack start | M | = |
| C5b | Chain Bolt 8292 | list 44210 (50 % only in melee + 100 % not in melee, repeat 2-4 s) | One in melee | `start 8292 by 4421` inside 20 s | M | = |
| C5c | Renew 6077 on a friend missing more than 10 % (target_param2 10; ScriptMgr.cpp:4179-4183, Unit.cpp:10167 ff.) | list 44210 (castTarget 15 friendly injured, initial 0-5, repeat 15-21; a cast with no target is retried each update, CreatureAI.cpp:224-276) | she is the only injured friend | none in the pull and 4 s of melee before the HP steps (`charlga hp=` printed there); `spell 6077 by 4421` after it, inside 45 s | M | = |
| C6 | "Who's next?" (6180) on killing a player | 442106 (type 5) | | nothing: One is god and cannot die | U | = |
| C7 | Mana Spike 8358 at 10 % mana | 442101 (type 3) | | nothing: her mana cannot be driven to 10 % by a GM | U | = |
| A1 | Agathelos: Rushing Charge 8260 and call for help on aggro | 442201 (type 4) | at aggro | `start 8260 by 4422` inside 3 s. 8260 is a self-aura (implicit target 1, auras 31/13), not a charge: no gap is needed | M | = |
| A2 | Left for Dead 8555 on the target in melee range | 442203 (type 9, 0-5 yd, 21000-35000) | castTarget 5: a random hostile NOT the top one (script 442203 target_type 5) | nothing: a party of one has no second hostile, the cast never finds a target (round 1); as J1 | U | = |
| A3 | Enrage 8269 at 60 % and again at 40 % | 442204, 442205 (type 2) | | none before the 60 % mark; exactly one between the 60 % and the 40 % marks; one after the 40 % mark | M | = |
| A4 | Rampage 8285 | list 44220 (init 8-14, repeat 25-31) | | `spell 8285 by 4422` inside 16 s | M | = |
| M1 | Aggem: Battle Shout 6192 | list 44240 (init 1-3, repeat 40-60) | | inside 5 s | M | = |
| M2 | Summon Boar Spirit 8286 | list 44240 (init 9-15, repeat 30-45) | | `start 8286 by 4424` inside 18 s; shot | M | = |
| M3 | Chain Heal 14900 below 75 % | 442403 (type 2, 75, flags 1, 13000-18000) | | none above 75 %, one after the 75 % mark | M | = |
| J1 | Jargba: Dominate Mind 14515 | list 44280 (init 7-10, repeat 10-15; a spell list with no ai_name) | castTarget 5: a random hostile NOT the top one | nothing: a party of one has no second hostile, the cast never finds a target | U | = |
| J2 | Shadow Bolt 9613 | list 44280 | | inside 25 s | M | = |
| H1 | Halmgar: Summon Earth Rumbler 8270 at spawn | 484202 (type 1, 1000 ms, once) | once, before the card | the Stone Rumbler (4528, SUMMON_PET, no static spawn on map 47) stands within 28 yd of One at Halmgar: Lua `rumbler near=1` | M | = |
| H2 | Earthbind Totem 2484 | list 48420 (init 0-2, repeat 50-60) | | inside 5 s | M | = |
| H3 | flees at 15 % | 484201 (type 2, 15, flags 4, command 47) | | the flee emote "attempts to run away in fear" (text 1150, Creature.cpp:1128/:1159) after the 15 % mark, none before; `move 4842 run to` after it; shot | M (+E) | = |
| H4 | Lightning Bolt 9532 | list 48420 | | inside 20 s | M | = |
| O1 | Roogug: Summon Earth Rumbler 8270 at spawn | 616801 (type 1, 1000 ms, once) | once, before the card | as H1 (Halmgar is 116 yd away, out of the 28 yd) | M | = |
| O2 | Lightning Bolt 9532 (50 %, every 2-4 s) | list 61680 (50 % only in melee + 100 % not in melee) | | `start 9532 by 6168` inside 24 s (a 10 s window missed in about 6-12 % of runs) | M | = |
| B1 | Blind Hunter: no script, plain melee | none | | nothing: no mechanic, every clause would pass whatever he does (the card was retired by the review) | U | = |
| T1 | Rotthorn: Contagion of Rot 7102 on the victim | list 62503 (initial 0, repeat 31-34) | | `start 7102 by 62503` inside 4 s | U (X1) | = |
| T2 | Mind Tremor 8272 on a random hostile | list 62503 (castTarget 4, initial 1-2, repeat 21-24, a 2 s cast) | One alone | inside 8 s | U (X1) | = |
| T3 | Corruption 25311 on the victim | list 62503 (initial 4-5, repeat 15-18, a 1.5 s cast) | | inside 12 s | U (X1) | = |
| T4 | Thorn Volley 21748 | list 62503 (initial 6-7, repeat 15-18) | | inside 14 s; 2 inside 32 s | U (X1) | = |

## 1.8b Trash, objects and areatriggers (no card)

| # | What | Why no card | Class |
|---|---|---|---|
| X1 | Ward Guardian 4427 (Healing Wave 442701, flee 442702), Bramblehide Rootshaper 62501 (list 62501), Gnarled Bramblehide 62502 (enrage at 20 %, 6250201), Rotthorn 62503 (list 62503, T1-T4; the same pack, respawn 86400; the Opus review 2026-11-01) and the other 25 trash entries | the same rows on both worlds, no module touches them: a card would compare a world with itself; the module-parity rule asks no trash card | U |
| X2 | Quillboar Cache 2020134 (type 3, lock 43), herbs, ore, campfires, Mesa Elevators | loot and transport only, no script, the same rows on both worlds | U |
| X3 | areatriggers 242 (the exit), 262, 462, 463 | no `areatrigger_scripts`, no quest relation: nothing happens there | U |
| X4 | map 47 `map_player_script`, `instance_hook_script` (d6), `creature_linking`, `gameobject_scripts` | none on d6 (the wip adds an instance hook for D5, read by K1/K2) | U |

## 1.9 Parity differences (D)

| D | What differs | C++ | Rows | Seen by |
|---|---|---|---|---|
| D1 | cast flags of the Defender's self-casts | `DoCastSpellIfCan(self, spell, true)`: flag 1 = interrupt previous, not triggered (razorfen_kraul.cpp:56, :80) | `datalong2` 2 = triggered (as_rows:34, 35, 37) | nothing (U): a Defender has no mana cost, no cast bar on an instant self-cast |
| D2 | timer resolution | per-frame countdown from the aggro (1000 ms, 6600 ms) | EventAI ticks of 500 ms, so the first Improved Blocking / Shield Bash land up to 0.5 s later | F4, F6: the windows (2.5 s, 9 s) hold both |
| D3 | a failed Shield Bash | retried every tick until CAST_OK, then 8100 ms | the event repeat of 8100 ms runs regardless of the cast result | nothing (U): needs a cast that fails (victim out of range) |
| D4 | (none: the Improved Blocking repeat is `urand(6000, 9000)` on both) | | | |
| D5 | the keeper count | counts the keepers created (`OnCreatureCreate`) | a fixed 2 deaths (condition 47001) | nothing (U): the map has two keepers; a respawn is not played |
| D6 | the ward after a re-entry | Save on DONE, `OnObjectCreate` sets the ward ACTIVE | `gameobject_spawn_state` row with condition 47001 over the generic instance store | nothing (U): needs a saved instance and a second run |
| D7 | Agathelos's start | `SetWalk(false)`, `WAYPOINT_MOTION_TYPE`, `MoveWaypoint()` on his creature path | SET_RUN + command 20 type 2 on guid 87486 | K3 reads the run; the path rows are open SELECT S6 |
| D8 | the gopher's follow holds and the found list | 3 s after the spawn, 5 s after a dig, `m_vFoundTubers` | none in the shipped as_rows; the rfk-rows wip adds phases + timer 478105 (README D8) | G7a (`rfk-gopher-hold`); G7b, G7c U |
| D9 | the refusal with the gopher not selected | the cast finishes, then `SendPetCastFail(8283, 0x0A)` | `CheckCast` refuses (spell_script_target condition 10478151): no cast bar, no cooldown | G2 sees the same nothing; the error text (G8) is U |
| D10 | the tuber search | `DoFindNewTuber` | target type 28 + condition 47018 (needs core 1181dev 948049aa / d9b02824 and the PetEventAI point-motion fix; a rows world without them fails G4-G6, the rows' defect) | G4, G5 |
| D11 | Willix's aggro line | `urand(0, 6)` < 4 | event 450809, command 39 random of 4 lines, 4 in 7 | nothing (U): random |
| D12 | Willix's failure | npc_escortAI fail | generic script 450821 command 70 | nothing (U) |
| D13 | the gopher's faction | Reset sets 35 over the summoner's faction | the summoner's faction; the rfk-rows wip adds SET_FACTION 35 to 478101 | G9 (`rfk-gopher`) |

## 2. Existing cards

Removed by the Opus coverage check (2026-11-01, RK1; `RETIRED` in the generator): each mechanic is judged by one rfk card that runs on both worlds,
and the old cards are rows/C++ twins (`c`), clean/restore SQL legs or a two-mode toggle the one-card rule forbids.

| Card | Covers | Replaced by |
|---|---|---|
| a08 (`_trash`) | a Defender pulled from 32 yd runs at the player and fights, rows then C++ in one card (the zone pulse on aggro) | `rfk-defender` (F1, F4-F7, the world proof). The pull from 32 yd is not kept: F3 is U with a party of one |
| a42, a42c (`Willix`) | Willix, the whole escort, rows on i1 / C++ on i2, a group of two | `rfk-willix` (W1-W11, W15), party One alone; the boar spawn spots and the boar-Willix combat log (from ar13) carried over |
| a42g, a42gc (`_events`) | the crate, the Command, the second and third tuber | `rfk-gopher` (G1, G3-G6, G9) |
| b305g, b305gc (`_events`) | the refusal with the gopher not selected | `rfk-gopher`, step "Refusal" (G2) |
| ar13 (`_dungeon`) | Willix and the gopher in one card with the module loaded | `rfk-willix` (with its WP45 stay, W10) and `rfk-gopher`, run on a C++ world |

Their lint findings before the removal: no `[preconditions]` and no `trash` (16 errors); a42 and a42c had 7 `window-bound` errors each; b305g, b305gc and the a42g
pair carried 34 `premise-flag` warnings.

## 3. Card plan

12 cards, one per mechanic: each file is run on a C++ world (i1/i2) and on a rows world (w1); there are no `c` cards.
The Opus review retired rfk-blindhunter (B1: nothing to measure) and cut the Agathelos walk-in; the Opus coverage
check (2026-11-01) added rfk-gopher-hold and rfk-rotthorn and dropped the Agathelos gap walk.

| Card | Group | Lines it measures | Walk-in |
|---|---|---|---|
| rfk-defender | `_trash` | F1, F4, F5, F6, F7, F9 | hop to 87359, GM kills 87294 and 87351 |
| rfk-ward | `_events` | K1, K2, K3, K6, F9 (proof at a Defender) | hop to the keepers |
| rfk-willix | `Willix` | W1-W11, W15 | hop to Willix, GM sweep of 16 spots |
| rfk-gopher | `_events` | G1-G6, G9 | hop to Willix (world proof), `.go xyz 2079 1674 61.5 47` |
| rfk-gopher-hold | `_events` | G7a | as rfk-gopher |
| rfk-ramtusk | `Ramtusk` | R1-R4 | hop |
| rfk-charlga | `Charlga` | C1-C4, C5a-C5c | hop |
| rfk-agathelos | `Agathelos` | A1, A3, A4 | hop to Agathelos past the shut ward (FALLBACK) |
| rfk-aggem | `Aggem` | M1-M3 | hop |
| rfk-jargba | `Jargba` | J2 | hop |
| rfk-halmgar | `Halmgar` | H1-H4 | hop |
| rfk-roogug | `Roogug` | O1, O2 | hop |

U lines (no card reads them): F2, F3, F8, K4, K5, W12-W14, W16, G7b, G7c, G8, R2's call for help, C6, C7, J1, B1, T1-T4 (X1), X1-X4.

## 4. Where a rows run waits

| Row | Waits for |
|---|---|
| G3-G6 (`rfk-gopher`) | core target type 28 and the PetEventAI point-motion fix on the rows world (D10) |
| F6, F7 (`rfk-defender`) | the as_rows Shield Bash turned to the C++ timer (done in `razorfen_kraul_as_rows.sql:64`; an unmigrated rows world is red) |

## 5. Open SELECTs (the lab, read-only)

1. `creature` map 47: guid, id, position, spawntimesecsmin for 87294, 87351, 87359, 87481, 87482, 87486, 87445, 87386, 87487, 87357, 87400, 590008, 87346, 87485
   (the cards' `.go creature` and the Defender neighbours; the dump may lag the live world).
2. `creature_template` 4442, 4508, 4781, 4625, 4422, 4425, 4428: `ai_name`, `script_name`, `spell_list_id`, `flags_extra`, rank, `movement_type` of the Willix spawn 87445, on d6, i1, i2, i3 (the as_rows state keeps the script names; section 7 rests on it).
3. `creature_ai_events` and `creature_ai_scripts` ids 444201-444206, 462501 on i1/i2 and on i3 (the same rows should stand on every lab world).
4. `creature_spells` 44200, 44210, 44220, 44240, 44280, 48420, 61680, 62503 on i1/i2/i3/w1 (read on the PC's d6_world 2026-11-01: the values in section 1.8; the lab worlds should match).
5. `gameobject` 35698 and `gameobject_spawn_state` guid 35698 on i1/i2/i3 (1 row each, condition 47001); `conditions` 47001.
6. `creature_movement` for guid 87486 (Agathelos's path): points, and that it exists on both worlds (D7).
7. `gameobject` 632448, 632450, 632456 and the Tuber Nodes 3998440, 3998428: positions (the working spot 2079 1674 61.5 is from a42g).
8. `creature_movement_template` entry 4508 points 1-46, `quest_template` 1144 `StartScript` on i1/i2/i3 (1144 on every world that carries the package), `spell_script_target` 8283 `conditionId`.
9. Whether i3/w1 has the core features of D10 (target type 28, PetEventAI fix): the commit of the running core.
10. The content of spell list 44420 (the Defender's list before the migration): a C++ world WITHOUT the as_rows state would run it beside `RazorfenDefenderAI` (ScriptedAI.cpp:103 reads `spell_list_id`); with it `spell_list_id` is 0.
11. The three streaming facts the premises rely on: Agathelos (76 yd behind the ward) is in the wire's sight from the keepers' room; the ward `go+` is seen at the keepers; the Defenders 87294/87351 are seen from 87359.
12. `creature` guid 2589523 (Rotthorn, 62503) and `creature_template` 62503 on i1/i2/i3/w1: he comes from the core update `20260620152800_world.sql:154`; locally he stands on d6/t1/w1/w2/tw_world. No card reads him any more (X1), so this SELECT is for the record only.

## 6. Built-card notes and what is unsure

- Every position is from the base dumps and the old cards; none was walked by this task (no lab).
- The Defender evade (F2) and the zone pulse (F3) are U. The Defensive Stance read (F1) is a Lua `UnitBuff` texture match ("DefensiveStance") on the GM-picked unit; unproven on the client.
- Wire forms for instant and triggered casts are unproven: the Defender clauses use the prefix `spell <id> by 4442`, casters use `start ...` with `spell ...` as the alternative.
- Aggro-on-landing: One lands on the unit at `.gm off`, so the attack start is read from the step's mark and the cadence clauses anchor on it (as dm-vancleef).
- A1 (Rushing Charge 8260) is a self-aura (implicit target 1, auras 31/13), not a charge: the 12 yd gap walk is gone (coverage check 2026-11-01).
- J1 (Dominate Mind) is U: castTarget 5 (random, not the top) has no target with a party of one.
- R1 reads the texture "OffensiveStance" (Ability_Warrior_OffensiveStance, Battle Stance) as F1 reads "DefensiveStance"; unproven on the client.
- H1/O1 read a Stone Rumbler within 28 yd (`CheckInteractDistance(target, 4)`); 4528 has no static spawn on map 47, so one standing there was summoned.
- rfk-gopher-hold fires the stick from a Lua OnUpdate on the first frame the gopher is the target (TargetByName is a frame late). The timing premise
  is read off the wire: the player's SpellGo 8283 inside 2.5 s of the gopher's create block (the hold ends 3 s after the spawn; both lines take the
  same server-to-client path). A slow client lands it later and the step is "nelze posoudit", never red. The old Lua `inside=yes` premise measured
  nothing (GetTime is one value per frame, both stamps came from the same frame). 1.12 has no protected item use, so OnUpdate may use an item (unproven here).
- Willix: the boars are no longer pulsed for 10 s (WP14) and 6 s (WP44) so the combat log shows them on him; an assisting pack killed Willix once (a42c), the sweep stays.
- The Agathelos card hops (`.go creature 87486`) to him with the ward shut: he stands at his spawn (his path starts only when the ward opens).
- The gopher card needs the Tuber Node spot 2079 1674 61.5 and the working second spot 2081.0 1699.5 57.6 from a42g; both are carried over unchanged.
- Willix's card is the old a42c in the new form (about 10 minutes); its sweep is 16 GM spots of `.aoedamage 50000 50`.

## 7. Under the loaded module (the A72 read; core a26fddbb4 tree, read 2026-11-01)

Question: does a row of the as_rows package act IN ADDITION to the C++ on a C++ world that carries the package (the one-card way)?
Answer: no row doubles a behaviour. Row by row:

- **creature_template ai_name 'EventAI' (4442, 4508, 4781), spell_list_id 0 (4442)** (as_rows:13, quests_as_rows:25-26). The script name is kept; a script found by name comes
  first: `CreatureAISelector.cpp:44-47` (`sScriptMgr.GetCreatureAI` is returned before `ai_name` is read). EventAI is never instantiated, so every creature_ai_events /
  creature_ai_scripts row on these three units is dead under the module: the Defender's 444201-444206 and the retimed 444202 (as_rows:25-28, 34-37, 64), Willix's
  450801-450809 and the gopher's 478101-478104 (quests_as_rows:80-92, 116-123). `spell_list_id` 0 takes the Defender's list OFF the C++ (ScriptedAI.cpp:103), so the C++
  Defender casts only its own timers (razorfen_kraul.cpp:52-86).
- **Keepers' death rule 462501** (not a script-AI unit, the keepers run EventAI on both worlds). Step 1 (base): the instance `SetData`, the C++ counter
  (instance_razorfen_kraul.cpp:68-76). The added step "slot 2 +1" (as_rows:44, command 37, `ScriptCommands.cpp:1701-1727`) calls the module's own `SetData(2, 1)`: no `case`
  matches slot 2 and 1 != DONE, so the only effect is nothing (instance_razorfen_kraul.cpp:68-98). The module's `GetData(2)` returns 0 (:130-138), so condition 47001
  (`CONDITION_INSTANCE_DATA`, slot 2 >= 2, Conditions.cpp:436-450) never holds: the steps that open the ward (command 11 on 35698), run Agathelos (25) and move him on his
  path (20) (as_rows:50-62) never run. The C++ opens the ward and starts his path once (SetData, :74-81).
- **gameobject_spawn_state 35698** (as_rows:66-70). Evaluated at the spawn, `GameObject.cpp:1069-1075`; condition 47001 is false under the module (above), so the row is
  skipped. The module's `OnObjectCreate` (:42-53) keeps the ward's saved-open rule.
- **Quest 1144 StartScript** (quests_as_rows:147-156). Step 0 is `command 32` on condition 230121 (CONDITION_SCRIPT_LOADED, Conditions.cpp:716-723, run by
  `ScriptCommands.cpp:1574-1584`): it ends the script when Willix's C++ is loaded, so none of its steps (faction, flags, the `61` escort start, the `60` template walk) runs
  beside `npc_willix_the_importerAI::Start` (razorfen_kraul_quests.cpp:136-147). Which script runs first on an accept is unproven; the guard makes it moot.
- **generic_scripts 450820-450825, 478120, 478121** are reached only from the dead EventAI events and from the StartScript's `90`: unreachable under the module.
- **creature_movement_template 4508 points 1-46** (quests_as_rows:158-433): read only by a path generator started with the entry as its key (`WaypointManager.cpp:167-192`,
  `WaypointMovementGenerator.cpp:34-43`); the C++ escort walks `script_waypoint` through `npc_escortAI` and never starts one (no WAYPOINT_MOTION in razorfen_kraul_quests.cpp).
  The only starter is the StartScript's `60`, which step 0 cuts. Open SELECT 2 (the Willix spawn's `movement_type`) closes the other way in.
- **conditions 47003, 47007-47018, 478150, 478152** are read by the rows above only. **10478151 on spell_script_target (8283, 1, 4781)** (quests_as_rows:435) is read by CheckCast:
  it is `478152 OR 478150`, and 478152 (script loaded) is true for the C++ gopher, so under the module the cast is allowed whether or not the gopher is selected, which is the
  C++'s own behaviour (it lets the cast finish and refuses with `SendPetCastFail`, razorfen_kraul_quests.cpp:294-310, D9). No second refusal.
- **broadcast_text 450870-450882, 478140-478142** are texts, read by the dead rows only.

So no card of this task sees a doubled behaviour on a C++ world that carries the package. What WOULD show: a C++ world WITHOUT the as_rows state still has spell list 44420 on the
Defender (open SELECT 10) - rfk-defender would then count extra Shield Bash casts in F6/F7. Lines whose clauses would catch a double if one existed: F4-F7 (`spell ... by 4442`,
timing windows), K1/K2 (`go~ 21099`, `move 4422`), G2 (no whiskers / no sniff). The Willix lines (W1-W11) carry `min` only, so a second escort would show as repeated lines in the chat, not as a red clause.

## 8. Coverage check (Opus, 2026-11-01)

Board task RK1 (EPIC10.3). An independent inventory of map 47 on d6_world (every `creature` and `gameobject` entry with a script, an
EventAI, a spell list or a quest relation; `areatrigger_*`, `instance_hook_script`, `map_player_script`, `creature_linking`, movement and
gameobject scripts) against the module C++ and the rfk-rows wip. New rows from it: R1, H1, O1 (M now), C5a-c, J1 (U now), G7a-c, G9, W15, W16,
T1-T4 (Rotthorn, missing from the sheet), X1-X4.

### 8.1 Every row and its card

| Rows | Card |
|---|---|
| F1, F4, F5, F6, F7, F9 | rfk-defender |
| F2, F3, F8 | none (U) |
| K1, K2, K3, K6 | rfk-ward |
| K4, K5 | none (U) |
| W1-W11, W15 | rfk-willix |
| W12, W13, W14, W16 | none (U) |
| G1-G6, G9 | rfk-gopher |
| G7a | rfk-gopher-hold |
| G7b, G7c, G8 | none (U) |
| R1-R4 (R2's call for help: none) | rfk-ramtusk |
| C1-C4, C5a, C5b, C5c | rfk-charlga |
| C6, C7 | none (U) |
| A1, A3, A4 | rfk-agathelos |
| A2 | none (U) |
| M1-M3 | rfk-aggem |
| J2 | rfk-jargba |
| J1 | none (U) |
| H1-H4 | rfk-halmgar |
| O1, O2 | rfk-roogug |
| T1-T4 | none (U, X1: trash of the Bramblehide pack) |
| B1, X1-X4 | none (U) |

### 8.2 Verdict per card

| Card | Verdict |
|---|---|
| rfk-defender | keep |
| rfk-ward | keep |
| rfk-willix | rewrite: W5/W8 read the boar spawn spots on the wire and the boar-Willix combat log (the Lua `trtboar` matched any living boar in combat); W10 adds the stay at WP45 (no `move 4508` until the turn-in click); new W15 (walk, not run) |
| rfk-gopher | rewrite: G9, the gopher's faction 35 (the D13 fix had no reader) |
| rfk-gopher-hold | new: G7a, the 3 s spawn hold |
| rfk-ramtusk | rewrite: R1 Battle Stance read (was U) |
| rfk-charlga | rewrite: C5 split into Purity, Chain Bolt and Renew, each in its own window (one "any of two" clause in 70 s proved little) |
| rfk-agathelos | rewrite: the 12 yd gap walk dropped (8260 is a self-aura); the 60 % Enrage bounded by the 40 % mark, exactly one (the 40 % Enrage satisfied it before) |
| rfk-aggem | keep |
| rfk-jargba | rewrite: J1 dropped (castTarget 5 never fires for a party of one; the clause could only go red) |
| rfk-halmgar | rewrite: H1 the Stone Rumbler read (was U) |
| rfk-roogug | rewrite: O1 the Stone Rumbler read; the Lightning Bolt window 10 s -> 24 s (50 % every 2-4 s missed 10 s in about 6-12 % of runs) |
| rfk-rotthorn | new, then removed by the Opus review (section 9): trash of the Bramblehide pack, the same rows on both worlds (X1) |
| a08, a42, a42c, a42g, a42gc, b305g, b305gc, ar13 | remove (section 2): twins and two-mode cards, every mechanic judged by one rfk card |

No new rows defect: the wip's gopher holds (D8), faction (D13), the owner's LoS and height (47015 / 47017 with SOURCE_OWNER), the Willix walk, boars,
end and credit match the C++ read here.

## 9. Review (Opus, 2026-11-01)

RK1 box 2. Each new or changed card read against the module C++, the shipped d6 line and the rfk-rows wip; spell rows by SELECT on d6_world
(the same on t1/w1/w2/tw_world). 12 cards stay.

| Card | Review (Opus, 2026-11-01) |
|---|---|
| rfk-gopher-hold | fixed: the `inside=yes` premise was vacuous (`trtHs` and `trtHu` were stamped in the same OnUpdate frame, GetTime is one value per frame, so `dt` was always 0). Now a wire premise: `spell 8283 by player` inside 2.5 s of `seen 4781 hp` (the hold is 3 s from the spawn); later is "nelze posoudit", which is right: a late Command did not exercise the hold. ROWS FIX note: the shipped d6 line has no hold (D8), only the wip. |
| rfk-gopher | kept; ROWS FIX note for G9: the shipped d6 478101 has no SET_FACTION 35 (D13), only the wip. The C++ gopher is 35: `EffectSummonGuardian` (SpellEffects.cpp:2614 ff.) sets owner and faction before AIM_Initialize, Reset (quests.cpp:189-194) sets 35 after. |
| rfk-willix | fixed: the W10 forbid `move 4508` ran 34 s from the step start, i.e. up to the click, where a questgiver hello may turn him; now it ends at the click (`before = "t1"`). The 10 s / 6 s no-pulse waits are survivable: two Raging Agam'ar (level 25-26, 128-165 per 2.0 s) on Willix (2856 HP, armor 1097) take about 30 % in 10 s; the WP14 boar spot lies 29.5 yd from a sweep spot. W15's `run to` forbid can go red if a straggler the sweep missed fights him on the way: run-only. |
| rfk-ramtusk | kept: Battle Stance 7165 has icon 279, the player's Battle Stance 2457 icon (Ability_Warrior_OffensiveStance), as 7164 has 276 (DefensiveStance) for F1. The texture read itself is unproven on the client. |
| rfk-halmgar | kept: 8270 is SUMMON_PET with an infinite duration; Halmgar stands (movement 0), a pet follows its owner, so the Rumbler is inside 28 yd at the read. |
| rfk-roogug | kept: as Halmgar for O1; the 24 s Lightning Bolt window stands (50 % in melee, every 2-4 s). |
| rfk-charlga | fixed: C5c's quote said "half down"; target_param2 10 of castTarget 15 is "more than 10 % missing" (ScriptMgr.cpp:4179-4183, Unit.cpp:10167 ff.). The forbid window (pull + 4 s of melee) holds only while One does not take 10 % (1449 HP) in it; a Lua line prints her HP at the window's end so a red there reads as One's damage, not Renew. |
| rfk-jargba | kept: J1 dropped (castTarget 5, a party of one); J2 alone. |
| rfk-agathelos | kept: 442204 (60 %) and 442205 (40 %) do not repeat, so exactly one Enrage between the 60 and 40 % marks is sound; the 700 steps move about 8 % a hit. Run-only: One's melee during the 12 s wait could take him under 60 % before the mark. |
| rfk-rotthorn | removed: Rotthorn 62503 is the Bramblehide pack's (62501-62503, core update 20260620152800_world.sql), respawn 86400 like the trash (bosses 604800), an EventAI spell list and no module code: the same rows on both worlds, a world compared with itself. X1 drops the rest of that pack for the same reason. He stands on all local worlds; the lab worlds only a lab SELECT can tell (section 5, 12). |
| Improved Blocking 444205 | no conflict: README D3 is the Shield Bash retry (444202); 444205 is D1/D2 (flags 137, cast datalong2 1). The F4 row's "flags 9" is the old line's. |

## 9.1 Round 1 fix (2026-11-01)

Lab round 1 (i1-20261101-120825 C++, i2-20261101-120825 rows, i3-20261101-120824) read against the run folders. Round 1 fix per red:

| Item | Round 1 fix |
|---|---|
| E2 forbid_err (aggem, willix, gopher, agathelos) | not a card fault: `FindScriptTargets: Failed to find target for script with id 442203 (target_type: 5)` every 500 ms while One stands in Agathelos's 0-5 yd. Base data `sql/base/tw_world_creature_ai_scripts.sql:58`: 442203 casts 8555 on castTarget 5 with data_flags 8; event 442203 has flags 13 (CHECK_RESULT: a failed cast is not put on cooldown, it retries every tick, CreatureEventAI.cpp:1022-1027). A party of one has no second hostile, so it cannot be timed away (unlike BFD 483203). The neighbours read it off the shared world console. Fix outside the cards: data_flags 8 -> 24 (0x10 SKIP_MISSING_TARGETS) on 442203 in the d6 world data, or a world-noise row. Not in the rows wip (442203 is base data on both worlds). |
| A2 (rfk-agathelos) | dropped to U, as J1: Left for Dead's castTarget 5 never finds a target with a party of one (the cause of the E2 line above). The card keeps its console check: it reads red until the line is silenced or listed. |
| F1 (rfk-defender), R1 (rfk-ramtusk) | the client's UnitBuff on an NPC returned nothing (`stance=no`) while the wire showed `aura+ 4442 7164` and Ramtusk's `auras: 7165`. Now a `.list auras` GM read: `id: 7164 eff: 0 type: ` / `id: 7165 eff: 0 type: ` in chat. |
| G1 (rfk-gopher) | `trtwatch()` was first called in the Refusal step, so the crate's emote was never heard though WoWChatLog has it on both worlds. `trtwatch()` now opens before the crate; the emote is also read in the chat log. |
| ai2 premise (rfk-gopher) | the rows gopher answers `AIName: EventAI (10PetEventAI)` (a summoned pet): the premise takes `PetEventAI` beside `CreatureEventAI`. |
| K2 (rfk-ward) | `pick_alive` by name took the nearest Keeper, the first one's corpse 4.9 yd off; the living 87482 stood 12 yd away, so `.damage` hit the corpse. Both keepers are now clicked by spawn guid (87481, 87482), a player's right-click. |
| W2-W9, W15 (rfk-willix) | the escort ran whole on both worlds (accept to WP44 in 6 min 20 s), but the `within = 200/300/500/900` windows held step "Lines 1-5" 628.6 s and the card hit its 1170 s timeout. Every line's window now runs between the marks of the follow (new mark `w9`), no hold. The W15 run forbid ends at WP9: his chase of the WP14 boars is a combat run at the WP14 line's ms (round 1 both worlds), not the path. W8 was not a world fault: the boars hit Willix at WP14 and WP44 on both worlds. |
| Halmgar absent (rfk-halmgar, i3-20261101-124304, -124653) | not a rows defect (bd6da482d touches neither 590008 nor pool 4702): base pool 4702 (max 1) holds Halmgar 590008 at 30 % and the Razorfen Earthbreaker 87327 (4525, 2 yd off) at 70 %, on both worlds alike. The Setup now makes sure of him: if he is not there, the Earthbreaker dies to a GM hit and `.npc summon 4842` puts him on the spot (a TemporarySummon runs AIM_Initialize -> selectAI like a spawned one: not a pet, not charmed, the template's AI); a Lua `halmgar=pooled|summoned` line tells which. Other pooled bosses: RFK Blind Hunter 87485 (pool 4701, 30 %, no card), BFD Lorgus Jett (pool 12902, 3 spots of the same entry, bfd-lorgus looks for each). |
| Round 2: K2 swing (rfk-ward, w1-20261101-130353, w2-20261101-125846) | the click on 87482 came from the ward view, 12 yd off: `swing refused: range` (the `.damage` killed him and K2/K3 passed). One now walks to 2.5 yd short of him (2065.9 2010.2) first. |
| Round 2: Setup premise oc (rfk-willix, w1-20261101-130353) | not a rows defect: the chasers that kept One in combat were the Bramblehide pack (62501/62502), Quilguard Champions 4623, 4440 and a Defender 4442 pulled at the far sweep spots and left alive (no rows touch them; the Defender's zone pulse is the same SetInCombatWithZone(true) in the C++ and in command 49). They evaded only at 13:09:02. w2 drew fewer. The Setup now sends `.combatstop One` at Willix before the out-of-combat loop. |
| H3 forbid (rfk-halmgar) | the chat forbid before the 15 % mark had no chat line in its window ("nelze posoudit"): a `.gps` read now lands inside it. |

Round 2 reruns: rfk-defender, rfk-ramtusk, rfk-gopher, rfk-ward, rfk-willix, rfk-halmgar, rfk-agathelos (alone on its world, so its 442203 line does not reach a neighbour), rfk-aggem (its E2 was Agathelos's line); rfk-roogug is i3's pending rerun.
