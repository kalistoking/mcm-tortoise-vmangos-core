# Dustwallow Marsh (map 1, zone 15): the audit sheet

Opus 5.5, 2026-11-15 (the coverage check of the zone module). Same structure as `test-cases/Westfall/SHEET.md`,
`test-cases/The-Barrens/SHEET.md`, `test-cases/Loch-Modan/SHEET.md` and `test-cases/Thunder-Bluff/SHEET.md`; the escort model
is Westfall's Daphne and the Barrens' Gilthares (an `npc_escortAI` started at a quest accept), with the escort lessons of
Searing Gorge and Westfall. the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the flat
cards; measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is
proven wrong). Row ids (TV5, ST9 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity
differences of section 1.12.

It covers the whole module `modules/mod-zone-dustwallow-marsh`: **8 registered names** (`dm:942-990`) and one dead script:
- `at_sentry_point` (area trigger 1667) with `npc_archmage_tervosh` (Archmage Tervosh 4967): walking into Sentry Point with
  "The Missing Diplomat" 1265 in the log completes it and summons Tervosh, who arrives with a spell, is saluted by the guards,
  waits 60 s and teleports away; turning 1265 in to any Tervosh gives a line and Proudmoore's Defense 7120 (`dm:36-271`).
- `npc_lady_jaina_proudmoore` (Lady Jaina Proudmoore 4968): three gossip pages by the 1324 / 1267 progress, the "Jaina's
  Autograph" option for 558, and a caster fight (Fireball, Fire Blast, Blizzard, Teleport, Water Elemental) (`dm:273-408`).
- `npc_stinky_ignatz` ("Stinky" Ignatz 4880): an `npc_escortAI` started by the accept of 1222 (Alliance) or 1270 (Horde)
  "Stinky's Escape", 25 points, a Bogbean Plant picked at point 18, the quest complete at point 24 (`dm:441-576`).
- `npc_tabetha` (Tabetha 6546): every 60 s her gossip and quest flags and immunity are set; the accept of 1957 "Mana Surges"
  (Mage only) starts a 10 min event: the Mana Rift and waves of Mana Surges 6550 (`dm:578-762`).
- `npc_emberstrife` (Emberstrife 10321): Cleave, Flame Breath, and a frenzy with an emote below 60 % (`dm:764-842`).
- `go_unforged_seal` (Unforged Seal GO 175321): deleted on use or after 3 min (`dm:844-876`).
- `npc_balos_jacken` (Balos Jacken 5089): hostile (faction 54) until 20 % health, then surrenders, walks home, and after 90 s
  vanishes and respawns hostile (`dm:878-940`).
- `npc_cassa_crimsonwing` (`dm:410-439`, quest 11142, spell 42295, "<Ride the gryphons...>"): **dead code**, no `Name` is
  registered for it in `AddSC_dustwallow_marsh` and no row names it.

**Count:** 76 mechanic rows: M 37, E 15, U 24 (section 8.1). **Cards: 9** new (`dt-` prefix: `dm-` is Deadmines; none exist): dt-sentry,
dt-jaina-talk, dt-jaina-fight, dt-stinky, dt-stinky-horde, dt-stinky-lost, dt-tabetha, dt-emberstrife and dt-balos. No old
card covers the module (section 2). **Rows today** (fork/1181dev, the base world and every dated update): Jaina, Stinky,
Tabetha and Emberstrife have `ai_name` '' (`AggressorAI`), Balos has `EventAI` with no event, nothing scripts trigger 1667
(no `areatrigger_involvedrelation`, no `areatrigger_generic_script`), quests 1222, 1265 and 1270 have no `StartScript` /
`CompleteScript` and no script rows, no spawn of 6550 exists. On a rows world **1265, 1222, 1270, 1957 and 558 can never be
completed** (event quests with nothing to complete them, a kill of a never-summoned unit, an item only the C++ option gives),
and Balos is friendly (84) and never fights. **A rows wip package is needed** (R1, section 8.2; free ids **5500901-5500999**,
the block for Dustwallow Marsh; quest scripts under 1222, 1270, 1265 and 1957). **D: 16** (rows wrong 12, open 2, equal on
both 2). **Module defects: 11 items** (medium 1, low 5, trivial 4, doc 1). **Rows defects: 1** (R1, high). **Lead faction
(4.1):** One for the Alliance content (Sentry Point, Jaina's talk, Stinky 1222, Balos) and the neutral Tabetha; Orko alone
for the Horde content (Jaina's fight, Stinky 1270, Emberstrife).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-dustwallow-marsh/` on fork/1181dev 212fa94f8 (re-checked at a19509941: no later commit touches
  the module or `ScriptedEscortAI.cpp`, and the only newer world update, 20261118210000, names none of the entries below; the
  module's last commit is **bfc12d0a1**, 2026-11-10), read by `git show`. This worktree is tc/dm-sheet off fork
  tc/cards-new-way 65e73b7a3.
  - `dm:NN` = `src/dustwallow_marsh.cpp` (992 lines); `ld:NN` = `src/mod_zone_dustwallow_marsh_loader.cpp` (22 lines); `conf`
    = `conf/mod-zone-dustwallow-marsh.conf.dist` (`mod-zone-dustwallow-marsh.Enable = 1`); `readme` = `README.md` (taken from
    `src/scripts/world/dustwallow_marsh.cpp`; unloaded, "the core gives the creatures their `ai_name`").
  - `esc:NN` = `src/game/AI/ScriptedEscortAI.cpp` (598 lines; changed by 0dba43358, e80644c09 and fbd771513; ResetEscort fixed
    by 04b0c6e94: it teleports to the respawn X, Y, Z, `esc:336-353`, so the X-as-Z note is stale on this line). `sai:77-83` =
    `src/game/AI/ScriptedAI.cpp` (ScriptedAI::UpdateAI runs the template's spell list).
  - `pl:NN` = `src/game/Objects/Player.cpp`: `:14949-15021` AddQuest (the accept hook and the `StartScript` run only with a
    quest giver; `.quest add` passes none), `:15325-15338` the reward hook (a hook returning true skips the `CompleteScript`).
  - `misc:770-815` = `src/game/Handlers/MiscHandler.cpp` HandleAreaTriggerOpcode (the C++ first; only if it returns false the
    `areatrigger_generic_script` rows, then the quest explore); `smgr:4075-4089` = `src/game/ScriptMgr.cpp`
    StartAreaTriggerGenericScripts (flags 1 alive only, 2 not for a GM, then the condition); `cmd:4110-4157` = `.quest add`,
    `cmd:4158` `.quest remove`, `cmd:4276` `.quest status` (`src/game/Commands.cpp`); `se:4450` =
    `src/game/Spells/SpellEffects.cpp` EffectActivateObject; `go:1278-1284` = `src/game/Objects/GameObject.cpp` (a GM is sent
    unspawned objects).
- **Rows** = `sql/base/tw_world_*.sql` and `sql/database_updates/world/*.sql` at the same commit, read as files:
  - `w0510` = 20260510092659 (creature_template REPLACE, `w0510:2243`); `w0507` = 20260507165648 (quest_template REPLACE,
    `w0507:866`); `rel` = 20260507184157 (quest relations); `w0508` = 20260508192404 (gameobject_template); `w0513` =
    20260513084003 (areatrigger_template 1667 re-inserted); `w0516` = 20260516210743 (1267's previous quest 1324).
  - The base tables by short name: `cre`, `go`, `swp` (script_waypoint), `st` (script_texts `:52`), `bt` (broadcast_text),
    `nt` (npc_text `:54`), `gm` (gossip_menu `:41`), `qss` / `qes` (quest_start_scripts / quest_end_scripts `:58`), `aie`
    (creature_ai_events `:52`), `cs` (creature_spells `:127`), `sat` (scripted_areatrigger `:39`), `stp` (spell_target_position
    `:43`), `cnd` (conditions), `ca` (creature_addon). No dated update changes these templates, spawns or scripts (the only hits
    are quest texts in 20260511154529).

## 1. Inventory

### 1.1 Units, objects, texts, quests (map 1)

| Unit / object | Entry | Spawn (guid, place) | Template (faction, flags, AI) | Source |
|---|---|---|---|---|
| Archmage Tervosh | 4967 | 30640 (-3757.5, -4462.3, 65.1), the Foothold Citadel, respawn 30 s; summoned at Sentry Point (-3476.86, -4106.74, 17.11, o 5.42) | level 38, faction 1077, npc_flags 3, gossip 5301, spell list 49670 (7120), `EventAI` 496702 (flee at 15 %), `npc_archmage_tervosh` | `w0510`, `cre`, `cs`, `aie` |
| Sentry Point Guard | 5085 | 15 spawns around the trigger (31137, 30814, 30723, 23512, 8458 within 13 yd of it) | level 32-33, faction 150, spell list 50850, `EventAI` 508502 (flee 15 %) | `w0510`, `cre` |
| area trigger 1667 | | (-3464.71, -4120.93, 17.10), radius 9 (the server allows 5 yd more, `misc:793`); 18.7 yd from Tervosh's summon point | `sat`: 'at_sentry_point'; no quest relation, no generic script | `w0513`, `sat` |
| Samaul (1265's giver) | 4964 | 30648 (-3738.2, -4546.3, 27.1), Theramore | | `cre`, `rel` |
| Lady Jaina Proudmoore | 4968 | 7895 (-3749.69, -4454.15, 64.99), the Citadel's top, respawn 86400 s | level 63, 466400 hp, faction 1096 (friendly to the Alliance, hostile to the Horde), npc_flags 3, unit_flags 4160, `gossip_menu_id` 0, `ai_name` '' | `w0510`, `cre` |
| Summoned Water Elemental | 10955 | none (spell 20681) | faction 67, `ai_name` '' | `w0510` |
| Jaina's pages | npc_text 3157 / 3158 / 7012 | | broadcast 5505 "I welcome you to Theramore..." / 5506 "Hendel is in our custody now..." / 9665 "Why... that is very sweet of you..." | `nt`, `bt` |
| "Stinky" Ignatz | 4880 | 68946 (-2646.43, -3436.07, 35.37), respawn 180 s, kneels (`ca` stand state 8) | level 35, faction 35, npc_flags 2, walk 1.0, `ai_name` '' | `w0510`, `cre`, `ca` |
| Stinky's path | `swp` 4880 | points 0-24, 436 yd; waits 3000 at 4, 5000 at 8, 3000 at 16 and 18 | | `swp` |
| Bogbean Plant | GO 20939 | 11757 (-2820.73, -3596.14, 31.30), spawned, respawn 900 s; 1.4 yd from point 18, 29.7 yd from point 16 | type 5 | `go` |
| Stinky's texts | `st` -1780190..-1780195 | | "Ok, let's get started." / "Nope, not here." / "Ah! There's one!" / "Come, $N! Let's go over there and collect it!" / "Ok, now let's get out of here!" / "I can make it from here. Thanks $N! And talk to my employer about a reward!" | `st` |
| Tabetha | 6546 | 2562738 (-4032.28, -3391.92, 39.0), respawn 25 s | level 62, faction 35, npc_flags 2, unit_flags 768, `ai_name` '' | `w0510`, `cre` |
| Mana Rift | GO 103680 | 28294 (-4013.3, -3385.15), spawntime -600 (despawned) | | `go` |
| Mana Surge | 6550 | none (summoned at -4019.22, -3383.91, 38.23 within 3 yd) | level 40, faction 14, run 0.571, spell list 65500, `ai_name` '' | `w0510` |
| Emberstrife | 10321 | 31041 (-5103.36, -3949.53, 41.49), the Wyrmbog, respawn 1200 s; nothing else within 60 yd | level 61, 34584 hp, faction 103 (hostile to both), npc_flags 2, `ai_name` '' | `w0510`, `cre` |
| Unforged Seal | GO 175321 | none (spell 16057 of item 12323, TRANS_DOOR, duration index 4) | type 8 spell focus 683 radius 10, faction 6, flags 64 | `w0508` |
| Forged Seal chest | GO 175322 | none (spell 16054, effect 2) | loot 12731 | `w0508` |
| Balos Jacken | 5089 | 2562734 (-3919.62, -2834.91, 43.15), respawn 25 s; Theramore Deserters 5057 within 4-25 yd | level 38, faction 84 (friendly to the Alliance, hostile to the Horde), npc_flags 2, `EventAI` with no event | `w0510`, `cre` |

| Quest | Title | Gate | Giver -> ender | Kind | Hook |
|---|---|---|---|---|---|
| 1265 | The Missing Diplomat | Alliance (589), prev 1264 | Samaul 4964 -> Tervosh 4967 | event (SpecialFlags 2) | trigger 1667, reward hook |
| 1324 | The Missing Diplomat | Alliance | 4966 -> Tervosh 4967 | kill; `StartScript` 1324 (`qss`: map event 1324, Private Hendel) | reward hook (returns true) |
| 1267 | The Missing Diplomat | Alliance, prev 1324 (`w0516`) | Jaina 4968 -> Jaina 4968 | | Jaina's gossip |
| 558 | Jaina's Autograph | Alliance, level 60, prev 4822 (Children's Week) | orphan 14305 -> 14305 | item 18642 | Jaina's option |
| 1222 / 1270 | Stinky's Escape | Alliance (589) / Horde (434) | Stinky 4880 -> Morgan Stern 4794 (Theramore) / Mebok Mizzyrix 3446 (Ratchet) | event (SpecialFlags 2) | escort |
| 1957 | Mana Surges | Mage only (RequiredClasses 128), no race gate, prev 1956, 600 s | Tabetha 6546 -> Tabetha | kill 12 of 6550; `StartScript` / `CompleteScript` 1957 (`qss`, `qes`) | accept hook |
| 6582-6585, 6601 | Emberstrife's quests | Horde (434) | Emberstrife 10321 | | none |
| 1286 / 1287 | The Deserters | Alliance | ends 1286 / gives 1287 at Balos 5089 | 1287 has no objective | none |

### 1.2 The way in and the way

All places are open ground on map 1. Sentry Point is the guard tower north of Theramore: the trigger is on the tower's ground
floor terrace (z 17.1), reached from the south-east along the guards' path (30813 at z 11.2, 30812 at z 11.1). Jaina and the
Theramore Tervosh stand at the top of the Foothold Citadel (z 65), Samaul in Theramore below. Stinky kneels in the Bloodfen
Burrow north-west of Theramore; his path runs west and south through raptor, screecher and crocolisk ground (section 1.6).
Tabetha's hut is in the south-west marsh; the Mana Rift beside it. Emberstrife lies in the Wyrmbog's cave (south), alone.
Balos stands at the deserters' camp (The Lost Point) with friendly Theramore Deserters.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader registers the scripts or not by `mod-zone-dustwallow-marsh.Enable` | `ld:8-20`: "[mod-zone-dustwallow-marsh] Dustwallow Marsh's scripts registered from the module" / "... disabled by mod-zone-dustwallow-marsh.Enable -- no script registered" | n/a | none: a server log read, 230 (6.1) | U | n/a | none |
| W2 | which AI the subject runs | the module's class (`npc_archmage_tervoshAI`, `npc_lady_jaina_proudmooreAI`, the escort prints "EscortAI. Player %u [maxDist=%f]. State=0x%x", `esc:557-562`, ...) | `AggressorAI` / `CreatureEventAI` | `.npc aiinfo` with the subject selected, in every card's Setup, the reply waited for | M | n/a (the proof) | all |
| W3 | the module unloaded at run time | a creature already spawned keeps its C++ AI until it is re-created | rows from the next spawn | none: no card toggles the module | U | = | none |

### 1.4 Sentry Point and Tervosh, "TV" (quest 1265)

Timeline of the C++ after the trigger at time x (no Tervosh within 15 yd of the player): x summon (PREPARE, timer 1000 from
`Reset`, `dm:85-91`); x+1 visible, ARRIVE (`dm:99-111`); x+2 cast 7141 (`dm:112-121`); x+4 the salute, WAITING (`dm:122-150`);
x+64 cast 7077, TELEPORT_BACK (`dm:151-163`); x+66 UnSummon (`dm:164-176`).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TV1 | a living non-GM player with 1265 INCOMPLETE in the trigger: 1265 complete (`CompleteQuest`, `SendQuestCompleteEvent`) | `dm:211-221`, `misc:808` | nothing (no relation, no generic script; R1) | In: `.quest status 1265` "[COMPLETE]" in x..x+5 | M | D1 | dt-sentry |
| TV2 | a GM, a dead player, or 1265 not INCOMPLETE: the C++ returns false, nothing happens | `dm:213-216` | nothing (R1: flags 3 and the 1265 condition) | GM: after a GM walk through the trigger `.quest status 1265` "[INCOMPLETE]" and no `seen 4967` in g..g+8 | M | = | dt-sentry |
| TV3 | Tervosh summoned at the fixed point, manual despawn, cell kept active | `dm:223-238` | nothing (R1) | In: wire `seen 4967` in x..x+3 (after `.gm off` + 2 s, lesson a) | M | D2 | dt-sentry |
| TV4 | the summon is NOT_ATTACKABLE_1 and IMMUNE_TO_NPC | `dm:234` | nothing (R1) | none: an Alliance lead cannot attack him anyway | E | D2 | none |
| TV5 | the arrival: cast 7141 on himself about 2 s after the summon | `dm:112-121` | nothing (R1) | In: a cast of 7141 by 4967 in x+1..x+5 | M | D2 | dt-sentry |
| TV6 | the salute: each living Sentry Point Guard 5085 out of combat within 10 yd stops, faces him and salutes | `dm:122-150` | nothing (R1) | none judged: an emote is not in the wire log; a shot at x+5 for eyes | U | D2 | dt-sentry (shot) |
| TV7 | after 60 s waiting: cast 7077 | `dm:151-163` | nothing (R1) | Wait: a cast of 7077 by 4967 in x+60..x+70 | M | D2 | dt-sentry |
| TV8 | 2 s later he is unsummoned | `dm:164-176` | nothing (R1) | Wait: wire `gone 4967` in x+62..x+72 | M | D2 | dt-sentry |
| TV9 | another player entering while he waits restarts the 60 s | `dm:239-243` | nothing (R1) | none: needs a second player with 1265 INCOMPLETE (the first one's 1265 is COMPLETE, so his re-entry returns false at `dm:213-216`) | U | D2 | none (DECISIONS 3) |
| TV10 | another player entering during the 2 s teleport: a new invisible Tervosh, visible after 3 s | `dm:244-266` | nothing (R1) | none: a second player in a 2 s window | U | D2 | none (DECISIONS 3) |
| TV11 | the "already here" search is 15 yd around the player, not around the summon point: a player entering at the far side (up to 32 yd from the point) summons a second Tervosh (item 1) | `dm:223` | R1 searches around the point | none: needs a second player | U | D2 | none (DECISIONS 3) |
| TV12 | 1265 turned in to any Tervosh with this AI: line -1999914 "Go with grace, and may the Lady's magic protect you." | `dm:185-204`, `pl:15325-15338` | nothing (no `CompleteScript`, R1) | Reward: the say of 4967 in r..r+5 (text: benilla, unverified) | M | D3 | dt-sentry |
| TV13 | ... and a triggered cast of 7120 Proudmoore's Defense on the player | `dm:199` | nothing (R1) | Reward: aura 7120 on One in r..r+5 | M | D3 | dt-sentry |
| TV14 | the reward hook returns true for every quest, so no `CompleteScript` of a quest Tervosh ends runs on a C++ world (1265, 1324, 7070: all 0 today) | `dm:203`, `pl:15337` | n/a | none: reading (item 8) | E | = | none |
| TV15 | Tervosh's own fight: ScriptedAI keeps his spell list 49670 (`sai:83`) but drops his `EventAI` flee at 15 % (496702) | `dm:64-183` | `EventAI` 496702 runs | none: only the Horde can fight him; not planned | U | D4 | none |
| TV16 | the Theramore Tervosh (30640) has the same AI and hook (template script name) | `w0510:2243` | n/a | none: reading (dt-sentry turns in to the summoned one) | E | = | none |

### 1.5 Jaina, "JA" (quests 1267, 558)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| JA1 | gossip with 1324 not complete: page 3157 ("I welcome you to Theramore...") and her quests | `dm:381-398` | the core's default page (menu 0) with the quest list | Hello1: the gossip text read (benilla, unverified) names 5505's opening | M | D5 | dt-jaina-talk |
| JA2 | 1324 complete (or rewarded), 1267 not: the prepared quest window (1267 offered) | `dm:392-393` | the default page with the quest list | Hello2: the quest window of 1267 opens (the client's quest frame, not a gossip page; 1267 is auto-complete, so it is the reward or progress frame) | M | D5 | dt-jaina-talk |
| JA3 | 1267 complete or rewarded: page 3158 ("Hendel is in our custody now...") | `dm:390-391` | the default page | Hello3: the gossip text read names 5506's opening | M | D5 | dt-jaina-talk |
| JA4 | 558 INCOMPLETE adds the option "I know this is rather silly but i have a young ward who is a bit shy and would like your autograph." | `dm:386-387` | no option | Hello3 (558 in the log): one gossip option; Hello1 without 558: none | M | D6 | dt-jaina-talk |
| JA5 | the option: page 7012 and a cast of 23122 Jaina's Autograph by the player on himself (item 18642) | `dm:400-408` | n/a | Sign: item 18642 in the bags in s..s+5 and the gossip text names 9665's opening | M | D6 | dt-jaina-talk |
| JA6 | on the prepared-quest branch the option is built but never shown (item 4) | `dm:386-393` | n/a | none: reading | E | D6 | none |
| JA7 | the fight: every 3-10 s Fireball 20678 or Fire Blast 20679 on the victim (4 in 5 of the picks) | `dm:341-369` | `AggressorAI` melee | Fight: a cast of 20678 or 20679 by 4968 in f..f+20 | M | D7 | dt-jaina-fight |
| JA8 | 1 in 5: Blizzard 20680 on a random foe within 25 yd (then 1-3 s) | `dm:362-366` | none | recorded, not judged (chance) | U | D7 | dt-jaina-fight (recorded) |
| JA9 | after 15 s, then every 10-30 s: Teleport 20682 on the victim (to -4018.1, -4525.24, 12, `stp:43`) when the elemental branch is not picked | `dm:320-336` | none | Fight: the lead's place within 15 yd of the docks point (`gps_probe`) in f+14..f+75 | M | D7 | dt-jaina-fight |
| JA10 | after a teleport she drops the victim from her threat list when she is beyond 40 yd of the docks point (always, from her spawn about 277 yd away) | `dm:326-333` | n/a | none: reading (the fight ends for a lone lead) | E | D7 | none |
| JA11 | 1 in 5 of the special picks, with no elemental of hers: Summon Water Elementals 20681 (10955) | `dm:315-319` | none | recorded, not judged (chance) | U | D7 | dt-jaina-fight (recorded) |
| JA12 | melee | `dm:372` | melee | none: equal | E | = | none |
| JA13 | 1267 and 558 accept and reward are the core's | `rel`, `w0507` | the same | none: reading | E | = | none |

### 1.6 Stinky's escort, "ST" (quests 1222, 1270)

Timeline at walk 2.5 yd/s, from the accept a: point 0 at a+2.5 (the spawn spot); point 8 (173.6 yd) at about a+75; point 16
(303.9 yd) at about a+132; point 18 (332.3 yd) at about a+146; point 24 (436.1 yd) at about a+191, if no fight pauses him.
Hostiles within 30 yd of the path (all wander, respawn 360 s): Bloodfen Raptor 33779 (35) at point 0, Bloodfen Screechers
73694 and 31624 (36) at points 1 and 3, Drywallow Vicejaw 31675 (36) at point 10, Drywallow Crocolisks 31679 and 73230 (35) at
point 16, Darkfang Lurker 31674 (36) at point 19; the rest are toads and a snake.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ST1 | the accept of 1222 or 1270: faction 113, stands up, `Start(walk)` | `dm:561-571`, `esc:472-534` | nothing (R1) | Acc: `.npc info` "Faction" 113 in a..a+5 | M | D8 | dt-stinky |
| ST2 | the escort sets his npc flags to 0 | `esc:513` | nothing (R1) | Acc: `.npc info` npc flags 0 | M | D8 | dt-stinky |
| ST3 | point 0: "Ok, let's get started." | `dm:486-487` | nothing (R1) | P0: the say of 4880 in a..a+8 | M | D8 | dt-stinky |
| ST4 | point 8: "Nope, not here." | `dm:489-490` | nothing (R1) | P8: the say in a+50..a+110 | M | D8 | dt-stinky |
| ST5 | point 16: the Bogbean Plant within 40 yd respawned if it is not spawned | `dm:492-498` | nothing (R1) | none: the plant is spawned by default (open check 6.5) | U | D8 | none |
| ST6 | point 16: "Ah! There's one!" about 3 s later, then "Come, $N! Let's go over there and collect it!" to the player, out of combat | `dm:514-535` | nothing (R1) | P16: both says in a+100..a+170, in that order | M | D8 | dt-stinky |
| ST7 | point 18: kneels; about 1 s later the plant within 10 yd despawns and he stands | `dm:536-545` | nothing (R1) | P18: wire `gone 20939` in a+110..a+190 | M | D8 | dt-stinky |
| ST8 | point 18: "Ok, now let's get out of here!" about 2 s after | `dm:538-540` | nothing (R1) | P18: the say after the `gone` | M | D8 | dt-stinky |
| ST9 | point 24: "I can make it from here. Thanks $N! ..." and `GroupEventHappens(1222)` when 1222 is INCOMPLETE | `dm:500-508` | nothing (R1) | End: the say and `.quest status 1222` "[COMPLETE]" in a+150..a+300 | M | D8 | dt-stinky |
| ST10 | ... else `GroupEventHappens(1270)` | `dm:508-509` | nothing (R1) | End: `.quest status 1270` "[COMPLETE]" | M | D8 | dt-stinky-horde |
| ST11 | the end of the path: DisappearAndDie (no instant respawn), the escorting guid cleared | `esc:270-283` | nothing (R1) | End: wire `gone 4880` in e..e+10 | M | D8 | dt-stinky |
| ST12 | the respawn after 180 s, faction and npc flags back (JustRespawned) | `dm:470-478`, `esc:182-197` | the core's respawn | none: the lead ends 269 yd from the spawn, out of sight | U | = | none |
| ST13 | the lost check: every 5 s out of combat, the player dead, beyond 100 yd or without the quest in the log: the quest failed (`GroupEventFailHappens`), ResetEscort (teleport home, DisappearAndDie) | `esc:216-247`, `esc:312-331`, `esc:336-353`, `esc:168-180` | nothing (R1) | Lost: `.quest status 1222` "[FAILED]" and wire `gone 4880` in l..l+15 | M | D9 | dt-stinky-lost |
| ST14 | the group test of the lost check (online members only, `IsCurrentQuest`) | `esc:225-240` | R1: the group condition | none: needs a grouped second Alliance character with and without the quest | U | D9 | none (DECISIONS 3) |
| ST15 | a fight pauses the path; after it he runs back to where it began (ReturnToCombatStartPosition) | `esc:199-213`, `esc:252`, `esc:564-598` | R1: START_MAP_EVENT datalong4 6 | none judged: the point times widen by the fights; recorded | U | D8 | dt-stinky (recorded) |
| ST16 | nearby hostiles are made to attack the passive escort; he melees | `esc:355-369` | nothing (R1) | recorded, not judged (who attacks is chance) | U | D8 | dt-stinky (recorded) |
| ST17 | a start refused (in combat) still leaves faction 113 and standing (item 5) | `dm:565-568`, `esc:472-480` | n/a | none: he is never in combat at an accept in the cards | U | n/a | none |

### 1.7 Tabetha, "TB" (quest 1957)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TB1 | every 60 s: npc flags GOSSIP + QUESTGIVER (3), unit flags IMMUNE_TO_PLAYER + IMMUNE_TO_NPC (already 768 in the template, so only the npc flags change) | `dm:667-680` | npc flags 2 (`w0510`) | Read: `.npc info` "npcFlags: 3." at t+62 (rows: 2) | M | D10 | dt-tabetha |
| TB2 | at the 60 s tick, in combat: evade | `dm:670-672` | n/a | none: she is friendly to all, nothing fights her | E | D10 | none |
| TB3 | the accept of 1957 starts the event once (a second accept during it does nothing) | `dm:622-628`, `dm:751-762` | nothing (R1) | none: Mage only and no lab Mage; `.quest add` fires no accept hook (`pl:15005-15021`) | U | D11 | none (DECISIONS 2) |
| TB4 | the Mana Rift 103680 within 50 yd made ready for 10 min | `dm:682-697` | nothing (R1) | none: as TB3 | U | D11 | none |
| TB5 | waves of Mana Surge 6550 at the rift, 2, 2, 3, 3, 4, 4, then 5 each, the next 1-5 s after the last one dies, 10 min timed despawn | `dm:636-650`, `dm:700-728` | nothing (R1) | none: as TB3 | U | D11 | none |
| TB6 | 12 kills of 6550 complete 1957 (the core's kill credit) | `w0507` | the same once 6550 exists | none: as TB3 | U | D11 | none |
| TB7 | at 10 min + 100 ms: living surges within 75 yd despawn, Reset | `dm:652-666`, `dm:731-736` | nothing (R1) | none: as TB3 | U | D11 | none |
| TB8 | 1957's start script (say 2624, Create Rift 9079) and end script (flags off, says 2663 / 2664, Create Mage's Orb 9156, flags back) | n/a | `qss:58`, `qes:58` on both worlds | none: the same rows act on both | E | = | none |

### 1.8 Emberstrife, "EM"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| EM1 | Cleave 19983 on the victim every 6-8 s | `dm:803-810` | `AggressorAI` melee | Fight: a cast of 19983 by 10321 in f..f+15 | M | D12 | dt-emberstrife |
| EM2 | Flame Breath 9573 on the victim every 8-12 s | `dm:812-819` | none | Fight: a cast of 9573 in f..f+20 | M | D12 | dt-emberstrife |
| EM3 | below 60 %: Frenzy 8269 and the emote 7797 "%s goes into a killing frenzy!" | `dm:821-830` | none | Low: the cast of 8269 or aura 8269 on 10321, and the emote line, in h..h+5 | M | D12 | dt-emberstrife |
| EM4 | the frenzy again 120.5 s later | `dm:828` | none | none: a 2 min wait at low health, not played | U | D12 | none |
| EM5 | melee | `dm:834` | melee | none: equal | E | = | none |

### 1.9 The Unforged Seal, "US"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| US1 | on use the seal is deleted | `dm:855-861` | n/a | none: a type 8 spell focus is not usable from the client (item 9) | U | = | none |
| US2 | the seal deletes itself after 3 min | `dm:850-870` | the spell's own duration only | none: the summon's duration (index 4) likely ends it first (open check 6.7) | U | D13 | none |
| US3 | Flames of the Black Flight 16054 despawns the seal (ACTIVATE_OBJECT, misc 15) and summons the Forged Seal 175322 | `se:4450` (no `OnActivateBySpell` override) | the same core | none: the core on both | E | = | none |

### 1.10 Balos Jacken, "BJ" (quests 1286, 1287)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BJ1 | at spawn, reset and respawn: faction 54 (hostile to players) and the 90 s timer | `dm:892-906` | faction 84 (friendly to the Alliance) | Setup: `.npc info` "Faction" 54 | M | D14 | dt-balos |
| BJ2 | melee only while faction 54 | `dm:932-933` | melee | none: equal while hostile | E | = | none |
| BJ3 | at 20 % or less while not faction 35: says 1756 "Alright! Alright! We surrender... Just put your weapons down, I'll cooperate!" (Common) | `dm:917-919` | nothing | Low: the say of 5089 in h..h+5 | M | D14 | dt-balos |
| BJ4 | ... faction 35, combat stopped on both sides | `dm:920-924` | nothing | Low: `.npc info` "Faction" 35 and no blow by or on 5089 after h+3 | M | D14 | dt-balos |
| BJ5 | ... walks back to his spawn | `dm:925-928` | nothing | Low: his place within 3 yd of the spawn in h..h+20 (wire move, or `.gps` distance) | M | D14 | dt-balos |
| BJ6 | 90 s after: DisappearAndDie and Respawn (faction 54 again) | `dm:909-915`, `dm:903-906` | nothing | Back: wire `gone 5089` in h+85..h+100, then `.npc info` "Faction" 54 | M | D14 | dt-balos |
| BJ7 | 1287 can be taken only in the friendly window (faction 54 cannot be spoken to) | `dm:892-925` | any time (84) | Talk: 1287 accepted from him in h+20..h+80 | M | D14 | dt-balos |
| BJ8 | the timer subtracts before it compares: it can wrap and never fire (item 2) | `dm:910-912` | n/a | none: reading | E | n/a | none |
| BJ9 | no target selection: no evade, no switch to another attacker (item 3) | `dm:908-935` | `EventAI` | none: reading | U | n/a | none |

### 1.11 Dead code, "DC"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DC1 | `npc_cassa_crimsonwing` (quest 11142, spell 42295) is not registered | `dm:410-439`, `dm:942-990` | no row names it | none | E | n/a | none |
| DC2 | unused: `EMOTE_GENERIC_IS_WEAKENED` -1531011, `MDQP_GUARDS_RESTORE_MOVEMENT`; the header names "npc_balon_jacken" and "Quest support: 558, 1324. Vendor Nat Pagle" | `dm:771`, `dm:36-62`, `dm:18-28` | n/a | none | E | n/a | none |

### 1.12 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | 1265 at Sentry Point | complete for a living non-GM with it INCOMPLETE | nothing: 1265 can never be completed | **rows wrong** (R1) | TV1 |
| D2 | Tervosh's arrival show | summon, 7141, the salute, 60 s, 7077, gone; restart and re-summon for later players | nothing | **rows wrong** (R1) | TV3, TV5, TV7, TV8 |
| D3 | 1265's turn-in | the line -1999914 and 7120 on the player | nothing | **rows wrong** (R1) | TV12, TV13 |
| D4 | Tervosh's own fight | ScriptedAI: his spell list, no flee | `EventAI` 496702 flees at 15 % | **open** (DECISIONS 5) | TV15 |
| D5 | Jaina's pages | 3157, the prepared quest, 3158 by the 1324 / 1267 progress | the core's default page and the quest list | **rows wrong** (R1; the prepared-quest window shape per DECISIONS 4) | JA1, JA2, JA3 |
| D6 | the autograph | the option for 558, page 7012, item 18642 | no option: 558 can never be completed | **rows wrong** (R1) | JA4, JA5 |
| D7 | Jaina's fight | Fireball, Fire Blast, Blizzard, Teleport and the threat drop, Water Elemental | melee | **rows wrong** (R1) | JA7, JA9 |
| D8 | Stinky's escort | faction 113, the 25 points, six says, the plant, 1222 / 1270 complete, gone | nothing: 1222 and 1270 can never be completed | **rows wrong** (R1) | ST1-ST11 |
| D9 | the escort's fail | the lost check, ResetEscort | nothing | **rows wrong** (R1) | ST13 |
| D10 | Tabetha's flags | npc flags 3 (gossip added) every 60 s | npc flags 2 | **rows wrong** (R1) | TB1 |
| D11 | Mana Surges | the rift, the waves, the 10 min end | nothing: 1957 can never be completed | **rows wrong** (R1) | none judged (TB3-TB7 U) |
| D12 | Emberstrife's fight | Cleave, Flame Breath, Frenzy and its emote | melee | **rows wrong** (R1) | EM1, EM2, EM3 |
| D13 | the seal's end | a 3 min delete on top of the spell's duration | the spell's duration only | **open** (open check 6.7; equal if the duration is 180 s or less) | none (US2 U) |
| D14 | Balos | hostile 54, the surrender at 20 %, the walk home, the 90 s reset, 1287 only in the window | friendly 84, no fight, 1287 at any time | **rows wrong** (R1) | BJ1, BJ3-BJ7 |
| D15 | the rows on a C++ world | the module's AI and hooks | R1's rows inert or ended at once (1.13) | **equal on both** by design | 1.13 |
| D16 | the module unloaded at run time | a creature already spawned keeps the C++ AI | the rows from the next spawn | **equal on both** by design | W3 |

### 1.13 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 4968, 4880, 6546, 10321 ('' today, 'EventAI' after R1) and their R1 `creature_ai_events` | no | the script's `GetAI` comes first; no `CreatureEventAI` is made for them; `.npc aiinfo` prints the class |
| Tervosh's `EventAI` 496702 (today) | no | his C++ AI replaces it (D4) |
| the Sentry Point Guards' `EventAI` 508502 (today) | **yes**, on both | they have no script; the same rows act on both |
| R1's `areatrigger_generic_script` 1667 | no | it runs only when the C++ returned false (`misc:799-803`): a GM or a dead player (R1's flags 3 skip both) or 1265 not INCOMPLETE (R1's condition skips it) |
| R1's `quest_template.CompleteScript` 1265 and `quest_end_scripts` 1265 | no | Tervosh's reward hook returns true, so the core skips the `CompleteScript` (`pl:15330-15338`); R1 still ends on 230121 first |
| R1's `quest_template.StartScript` 1222 / 1270 and their `quest_start_scripts` | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` whatever the hook returned (`pl:15005-15021`); R1's first step ends on the shared 230121 ("the C++ runs", SCRIPT_LOADED on the giver), as the Westfall and Barrens packages |
| `quest_start_scripts` / `quest_end_scripts` 1957 (today) | **yes**, on both | the same rows act on both (TB8); R1's added step that starts the surge event ends on 230121 |
| R1's `gossip_menu` rows for Jaina (her `gossip_menu_id` set) | no | her `GossipHello` / `GossipSelect` come first and send their own pages |
| R1's `creature_template.faction` 54 for Balos (DECISIONS 6) | no effect | the C++ sets 54 at every reset and respawn anyway (`dm:892-906`) |
| R1's `creature_movement_template` 4880 | no | read only by START_WAYPOINTS from R1's gated start script; the C++ walks `swp` |

Verdict: nothing doubles once R1 carries the gates.

## 2. Existing cards (read)

Grep of the 433 flat cards (`Claude outputs/karty/test/*.toml`) and every `test-cases/**` card on fork/tc/cards-new-way for
the module's entries (4967, 4968, 4880, 6546, 10321, 5089, 175321, 1667), its quests (1265, 1222, 1270, 1957, 558) and the
names ("Dustwallow", "Theramore", "Jaina", "Tervosh", "Sentry Point", "Ignatz", "Stinky", "Tabetha", "Emberstrife", "Unforged
Seal", "Balos", "Jacken", "Mana Surge"):
- **a33, a33c, a33i3, a47, a47c, ar11** (Onyxia's Lair, flat and `test-cases/Onyxias-Lair/Onyxia/`): they name Dustwallow only
  as the hop in front of the instance portal (`.go xyz -4708 -3727 54 1`). **Keep**, no overlap.
- **b297** (`test-cases/_general/_events/b297`, the Holiday Cache): the same Dustwallow point as open ground. Retired 2026-11-23 with the Easter cards (its four successors green on both modes); no
  overlap.
- **a30p6ng / a30p6ngc** (Naxxramas, Noth): 6546 is a spell id in an aura list there, not Tabetha. **Keep**, no overlap.
- No card names any of the module's NPCs, objects, the trigger or its quests. **Nothing to rewrite or delete.**

## 3. Gap classes (every E and U line)

- **No lab Mage (U):** TB3-TB7: 1957 is Mage only, no lab character is a Mage, and `.quest add` fires no accept hook
  (`pl:15005-15021`, `cmd:4110-4157`), so the C++ event cannot be started by a card (DECISIONS 2).
- **A second player (U):** TV9, TV10, TV11 (a second Alliance player with 1265 INCOMPLETE in the trigger), ST14 (a grouped
  second Alliance character): possible with Pali, not planned (DECISIONS 3).
- **Random or crowd effects (U, recorded):** JA8, JA11, ST15, ST16: recorded in the cards, not judged.
- **Time (U):** ST12 (180 s respawn, out of sight), EM4 (120.5 s at low health): not played.
- **Not in a log (U):** TV6 (an emote; a shot for eyes).
- **Unreachable or dead in practice (U):** US1 (a spell focus is not usable), US2 (open check 6.7), ST17 (never in combat at
  an accept), BJ9 (item 3; a card that leaves him mid fight would only see "nothing"), TV15 (only the Horde fights Tervosh).
- **Server log or no toggle (U):** W1 (the lab, 6.1); W3 (no card toggles the module).
- **Equal by reading (E):** TV4, TV14, TV16, JA6, JA10, JA12, JA13, TB2, TB8, EM5, US3, BJ2, BJ8, DC1, DC2.

## 4. Party

### 4.1 Character and faction

| Card | Lead | Why |
|---|---|---|
| dt-sentry | **One**, the level 60 Human Paladin (Alliance, alone) | 1265 is Alliance only (589); Samaul and Tervosh are Theramore NPCs |
| dt-jaina-talk | **One** | 1267 and 558 are Alliance; Jaina is friendly to the Alliance (1096) |
| dt-jaina-fight | **Orko**, the level 60 Orc Warrior (Horde, alone) | only the Horde can fight her (1096 is hostile to the Horde); the Theramore guards are the fight's crowd |
| dt-stinky, dt-stinky-lost | **One** | 1222 is Alliance; the escort is played alone |
| dt-stinky-horde | **Orko** (alone) | 1270 is Horde; one player suffices, so trt's refusal of a second Horde character does not bite |
| dt-tabetha | **One** | neutral (faction 35, 1957 has no race gate); the card only reads her flags |
| dt-emberstrife | **Orko** (alone) | his quests (6582-6585, 6601) are Horde only; he is hostile to both, so the fight needs no quest |
| dt-balos | **One** | 1286 / 1287 are Alliance; the Theramore Deserters around him (1077) are friendly to One and would attack a Horde lead |

No card needs two players.

## 5. Card plan (9 cards)

| Card | Lead | Subject | Rows covered | expect_fail (i3, w1) until R1 |
|---|---|---|---|---|
| dt-sentry | One | 1265 at the trigger, Tervosh's show, the turn-in | W2, TV1, TV2, TV3, TV5, TV7, TV8, TV12, TV13 (TV6 shot) | TV1, TV3, TV5, TV7, TV8, TV12, TV13 |
| dt-jaina-talk | One | the three pages, the autograph | W2, JA1, JA2, JA3, JA4, JA5 | JA1, JA2 (the window shape), JA3, JA4, JA5 |
| dt-jaina-fight | Orko | her spells and the teleport | W2, JA7, JA9 (JA8, JA11 recorded) | JA7, JA9 |
| dt-stinky | One | the 1222 escort to the end | W2, ST1-ST4, ST6-ST9, ST11 (ST15, ST16 recorded) | all its ST checks |
| dt-stinky-horde | Orko | the 1270 escort to the end (the Horde branch) | W2, ST1, ST10, ST11 | all its ST checks |
| dt-stinky-lost | One | the lost check | W2, ST1, ST13 | ST1, ST13 |
| dt-tabetha | One | the 60 s flags | W2, TB1 | TB1 |
| dt-emberstrife | Orko | his fight | W2, EM1, EM2, EM3 | EM1, EM2, EM3 |
| dt-balos | One | the surrender, the window, the reset | W2, BJ1, BJ3-BJ7 | BJ1, BJ3, BJ4, BJ5, BJ6 (BJ7 passes on rows: 1287 can be taken any time) |

**No cut into sub-cards** beyond the lost card and the Horde escort: an escort cannot start at a later point, and the Horde
branch (ST10) can be read only by a Horde player completing the whole path. Each card plays on all five worlds: the C++ on i1,
i2 and w2, the rows on i3 and w1; the `expect_fail`s on i3 and w1 are lifted when R1 lands (section 8.2). A module defect this
SHEET only notes (section 8.2) is recorded, never expect-failed.

### 5.1 Card spec

Build them with a generator `test-cases/Dustwallow-Marsh/dm_cards.py` that copies the helpers of
`test-cases/Westfall/wf_cards.py` / `test-cases/The-Barrens/br_cards.py` as they stand (the `.npc aiinfo` read waited for,
`trtwatch` for the monster-say record, the quest accept `trtaccept`, the quest log read, the follow, the assist, the marks,
the clock `until`s, the combat-log death reads) and the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py`
(`TargetUnit('player')` first, then `.gps`, then a plain wait).

Each card's `[card]`:
- `dungeon = "Dustwallow Marsh"`, `family = "dm"`, `suites = ["Dustwallow-Marsh"]`, `covers =
  ["modules/mod-zone-dustwallow-marsh/"]`;
- `depends` = `core:modules/mod-zone-dustwallow-marsh/`, `core:src/game/AI/ScriptedEscortAI.cpp` (the three Stinky cards), the
  rows update `rows:<stamp of dm-rows>` (once R1 has its dated update), and `trt:crates/trt/`;
- `[setup]` the quest premises by `quests_rewarded` / `quests_absent` per card;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s and
  the lead faction line (`Lead faction: One (Alliance): ...` or `Lead faction: Orko (Horde): ...` per 4.1);
- `trash` with the reason per card (the Theramore guards in dt-jaina-fight; the path's wanderers in the Stinky cards are the
  escort's fights, not trash).

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature <guid>` (or `.go xyz` on open
  ground beside the subject), wait 8 s; `TargetByName(...)` (a frame late, then re-read); premises: alive, within 15 yd and
  |dz| < 3, not in combat; `.npc aiinfo` (W2) and the `.npc info` reads; `ClearTarget()`; `.gm off`, then **2 s before any
  `seen` / `gone` check** (a GM is sent units and objects a player is not, `go:1278-1284`, and they leave the client only at
  the next visibility pass).
- **Server-side quest premises by `.quest status <id>`** with the lead selected (`TargetUnit('player')`): "Quest ID: N -
  [COMPLETE]", "[INCOMPLETE]" or "[FAILED]" (`cmd:4276`); never `.quest complete` as a premise of a spell-cast objective.
  1265, 1222 and 1270 have no objective count: their accept reads "[INCOMPLETE]" until the event (open check 6.8); 1267 and 1287
  have no objective and read "[COMPLETE] - Rewarded: No" right after the accept.
- **benilla is the client**: gossip, objective and speaker texts are assumptions until a first run records them; every quote
  says "benilla, unverified" until then.
- **A chat forbid needs a chat line in its window**: every step with a chat forbid ends with `gps_probe` before its last mark.
  Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce**: every module line (-1999914, -1780190..-1780195, 1756, 7797) and every
  module act (`seen 4967`, `gone 20939`, `gone 4880`, the casts) never comes on a rows world today, so their steps use clock
  windows from the act's mark (the walk's `reached`, the accept, the first blow, the `.damage`) and later steps fall to "cannot
  judge" by their premise.
- **Aggro (f)**: a level 60 pulls a hostile from about 23 yd and within 5 yd of a walk leg's end; every `.go` / walk spot is on
  open ground away from spawns (open check 6.10 lists the spots). A Charge-like spell needs line of sight (none in this module).
- **Rows ticks (g)**: a rows spell-list tick is 1.25-1.35 s; the R1 fights (Jaina, Emberstrife) have windows of 15 s or more.
- **Escorts (h and the Searing Gorge / Westfall lessons)**: keep the escort's path clear (the waypoint clock runs only out of
  combat); `FollowUnit` only on a friendly escort (the client refuses it on a hostile; Stinky's 113 is friendly); a swing from
  CheckInteractDistance 3 (9.9 yd) is out of reach, so close to melee first; re-issue `AttackTarget()` until a combat-log blow
  names the target; defend without a swing until the foe is in melee reach; a named FALLBACK `.aoedamage 2000` (the lead's
  valid targets only, the friendly escort is untouched) when a foe has fought the escort for 8 s, with its count recorded.
- **Deaths**: count only "X dies." lines (a kill by the lead prints "You have slain X!" too).
- **Returns**: a `Respawn()` or reset of a living creature sends no `gone` / `seen`: read it as a place (a wire move near the
  spawn or a `.gps` distance). DisappearAndDie, a corpse removal or ForcedDespawn does send `gone`.

#### dt-sentry (One)

Lead faction: One (Alliance): 1265 is Alliance only (589). `[setup] quests_rewarded = [1264]`, `quests_absent = [1265]`.
1. **Setup.** `.go creature 30640` (the Theramore Tervosh), TargetByName("Archmage Tervosh"), premises, `.npc aiinfo` (W2: the
   module's class on i1 / i2 / w2, `CreatureEventAI` on i3 / w1). `.go creature 30648` (Samaul), TargetByName("Samaul"),
   premises; `.gm off`, wait 2 s.
2. **Accept** (played). Open Samaul's dialog by his guid, accept 1265 (mark acc); `.quest status 1265` "[INCOMPLETE]".
3. **GM** (TV2). `.gm on`; `.go xyz -3445.0 -4150.0 11.2 1` (spot A, 35 yd south-east of the trigger on the guards' path, open
   check 6.10), wait 8 s; `walk_to -3462.0 -4124.0` (spot B, 3.6 yd from the trigger's centre, 22.8 yd from the summon point),
   `reached` (mark g); wait 8 s; `.quest status 1265` "[INCOMPLETE]"; forbid wire `seen 4967` in g-3..g+8. `walk_to` A,
   `reached`; `.gm off`; wait 2 s.
4. **In** (TV1, TV3, TV5, TV6). `walk_to` B, `reached` (mark x; the trigger fires when the radius is crossed, about 1 s
   before): `.quest status 1265` "[COMPLETE]" in x-3..x+5; wire `seen 4967` in x-3..x+3; a cast of 7141 by 4967 in x-2..x+5;
   shot at x+5 (eyes: the guards' salute, TV6). TargetByName("Archmage Tervosh") (the summoned one, within 25 yd);
   `.npc aiinfo` recorded.
5. **Reward** (TV12, TV13). `walk_to -3472.0 -4110.0` (beside the summon point), `reached`; open his dialog by guid; turn in
   1265 (mark r, before x+50): the say of 4967 "Go with grace, and may the Lady's magic protect you." in r..r+5 (benilla,
   unverified); aura 7120 on One in r..r+5; `.quest status 1265` "Rewarded: Yes".
6. **Wait** (TV7, TV8). A cast of 7077 by 4967 in x+60..x+70; wire `gone 4967` in x+62..x+72; `gps_probe` at x+73; end mark
   x+75.
- `expect_fail` on i3 and w1 until R1: steps 4-6 (TV1, TV3, TV5, TV7, TV8, TV12, TV13); step 5 falls to "cannot judge" by
  its premise (1265 not complete).

#### dt-jaina-talk (One)

Lead faction: One (Alliance): 1267 and 558 are Alliance; Jaina is friendly to the Alliance. `[setup] quests_rewarded =
[1324]`, `quests_absent = [1267, 558]`, item 18642 absent (lab question 7.3).
1. **Setup.** `.go creature 7895`, TargetByName("Lady Jaina Proudmoore"), premises, `.npc aiinfo` (W2); `.gm off`, wait 2 s.
2. **Hello2** (JA2). Open her dialog by guid (mark h2): the quest frame offers 1267 (1267 is auto-complete, Method 0: the
   turn-in's reward or progress frame, not the detail frame and not a gossip frame) in h2..h2+3. The card takes 1267 in Hello2b
   (played); `.quest status 1267` "[COMPLETE]" (rewarded after the reward frame, not after an accept).
3. **Hello3** (JA3, JA4 negative). Close, open again (mark h3): the gossip frame's text starts "Hendel is in our custody now"
   (benilla, unverified); no gossip option.
4. **Hello3b** (JA4). FALLBACK `.quest add 558` (558 needs Children's Week: its giver is the orphan 14305 of the event only;
   named, recorded); `.quest status 558` "[INCOMPLETE]". Open her dialog (mark h4): one gossip option whose text starts "I know
   this is rather silly".
5. **Sign** (JA5). Select the option (mark s): item 18642 in the bags in s..s+5 (the cast 23122 has a cast time, index 4);
   the gossip text starts "Why... that is very sweet of you" (benilla, unverified); `.quest status 558` "[COMPLETE]".
6. **Hello1** (JA1). `.quest remove 1267`, `.quest remove 1324` (`cmd:4158`: status none, rewarded cleared); open her dialog
   (mark h1): the gossip text starts "I welcome you to Theramore"; no gossip option (558 is complete now). `gps_probe`.
- `expect_fail` on i3 and w1 until R1: JA1, JA3 (the default page), JA4, JA5 (no option); JA2 per DECISIONS 4.

#### dt-jaina-fight (Orko)

Lead faction: Orko (Horde): only a Horde player can fight her (1096 is hostile to the Horde). `trash`: the Citadel's
Theramore guards (they join the fight; god mode holds). No premise quest.
1. **Setup.** `.go creature 7895`, TargetByName("Lady Jaina Proudmoore"), premises, `.npc aiinfo` (W2); `.gm off`, wait 2 s.
2. **Fight** (JA7, JA9). `AttackTarget()` re-issued until a combat-log blow names her (mark f). A cast of 20678 or 20679 by
   4968 in f..f+20 (JA7); a cast of 20682 on Orko in f+14..f+75 (JA9); `gps_probe` at f+76: Orko within 15 yd of
   (-4018.1, -4525.24) (the docks, `stp:43`). Recorded, not judged: casts of 20680 and 20681, wire `seen 10955` (JA8, JA11).
3. **End.** `.gm on`; end mark at f+80.
- `expect_fail` on i3 and w1 until R1: JA7, JA9.

#### dt-stinky (One)

Lead faction: One (Alliance): 1222 is Alliance only. `[setup] quests_absent = [1222, 1270]`.
1. **Setup.** `.go creature 68946`, TargetByName("\"Stinky\" Ignatz") (open check 6.6 for the name the client prints),
   premises, `.npc aiinfo` (W2: the EscortAI line on C++); the Setup clear: `.aoedamage 2000` from the spawn for the Raptor
   33779 and the Screecher 73694 near point 0-1 (named, count recorded); `.gm off`, wait 2 s.
2. **Accept** (ST1, ST2, ST3). Open his dialog by guid, accept 1222 (mark a); `.npc info` "Faction" 113 and "npcFlags: 0." in
   a..a+5; the say "Ok, let's get started." in a..a+8. `FollowUnit` him.
3. **Walk** (ST4, ST6). Follow; defend (the escort rule above). The say "Nope, not here." in a+50..a+110; "Ah! There's one!"
   and then "Come, One! Let's go over there and collect it!" in a+100..a+170, in that order.
4. **Plant** (ST7, ST8). Wire `gone 20939` in a+110..a+190, then "Ok, now let's get out of here!" in a+110..a+195, after the
   `gone`.
5. **End** (ST9, ST11). The say "I can make it from here. Thanks One! ..." in a+150..a+300; `.quest status 1222`
   "[COMPLETE]" at a+305; wire `gone 4880` in a+150..a+310; `gps_probe`; end mark a+312.
- Recorded, not judged: the point times, the fights and their "dies." lines, the FALLBACK count (ST15, ST16).
- `expect_fail` on i3 and w1 until R1: every check of steps 2-5 (on rows the accept starts nothing; steps 3-5 fall by their
  premise).

#### dt-stinky-horde (Orko)

Lead faction: Orko (Horde): 1270 is Horde only; played alone. As dt-stinky with 1270: `[setup] quests_absent = [1222,
1270]`; step 2 reads faction 113 (ST1); steps 3-4 record the says (judged in dt-stinky); step 5 judges `.quest status 1270`
"[COMPLETE]" at a+305 (ST10) and wire `gone 4880` (ST11). `expect_fail` on i3 and w1 until R1: ST1, ST10, ST11.

#### dt-stinky-lost (One)

Lead faction: One (Alliance). `[setup] quests_absent = [1222, 1270]`.
1. **Setup** as dt-stinky (no clear needed: the lead leaves at a+10).
2. **Accept** (ST1). Accept 1222 (mark a); `.npc info` "Faction" 113.
3. **Away** (ST13). At a+10 `.go xyz` to spot L, 150 yd east of the spawn on open ground (open check 6.10; GM hop, DECISIONS
   7), `.gm off` (mark l); `.quest status 1222` "[FAILED]" in l..l+15 (polled every 3 s, no `wait_for`).
4. **Back** (ST13). At l+20 `.go creature 68946` (his spawn), `.gm off`, wait 2 s: forbid wire `seen 4880` in l+24..l+32 (C++:
   ResetEscort left him dead and gone until his 180 s respawn; a missing lost check would show him on the path within 60 yd);
   `gps_probe`; end mark l+33.
- `expect_fail` on i3 and w1 until R1: ST1, ST13 (on rows 1222 stays INCOMPLETE; he never left, so `seen 4880` comes).

#### dt-tabetha (One)

Lead faction: One (neutral content: Tabetha is friendly to all and 1957 has no race gate).
1. **Setup.** `.go creature 2562738`, TargetByName("Tabetha"), premises, `.npc aiinfo` (W2), `.npc info` recorded (mark t).
2. **Read** (TB1). Wait 62 s (one full 60 s tick from any start); `.npc info` "npcFlags: 3." at t+62. `gps_probe`.
- `expect_fail` on i3 and w1 until R1: TB1 (rows read "npcFlags: 2.").

#### dt-emberstrife (Orko)

Lead faction: Orko (Horde): Emberstrife's quests are Horde only; he is hostile to both, so no quest is needed.
1. **Setup.** `.go creature 31041` (open check 6.10 for a spot 10 yd off him on the cave floor), TargetByName("Emberstrife"),
   premises, `.npc aiinfo` (W2); `.gm off`, wait 2 s.
2. **Fight** (EM1, EM2). `AttackTarget()` re-issued until a blow names him (mark f): a cast of 19983 by 10321 in f..f+15; a
   cast of 9573 in f..f+20.
3. **Low** (EM3). At f+25, with him selected, FALLBACK `.damage 14500` (34584 hp: below 60 % with Orko's own hits; named,
   recorded; `UnitHealth` / `UnitHealthMax` printed to prove the hit) (mark h): a cast or aura 8269 on 10321 and the emote "%s
   goes into a killing frenzy!" in h..h+5. `gps_probe`.
4. **End.** `.gm on`, `.die` on him (cleanup, named); end mark h+10.
- `expect_fail` on i3 and w1 until R1: EM1, EM2, EM3.

#### dt-balos (One)

Lead faction: One (Alliance): 1286 / 1287 are Alliance; the deserters around him are friendly to the Alliance. `[setup]
quests_rewarded = [1286]`, `quests_absent = [1287]`.
1. **Setup.** `.go creature 2562734`, TargetByName("Balos Jacken"), premises, `.npc aiinfo` (W2), `.npc info` "Faction" 54
   (BJ1); print `UnitHealthMax('target')`; `.gm off`, wait 2 s.
2. **Fight.** `AttackTarget()` re-issued until a blow names him (mark f).
3. **Low** (BJ3, BJ4, BJ5). At f+5, FALLBACK `.damage` of 81 % of his max health (one hit to below 20 %; named, recorded)
   (mark d): his say "Alright! Alright! We surrender..." in d..d+3; at d+3 `.npc info` "Faction" 35; forbid a combat-log blow by
   or on 5089 in d+4..d+15; his place within 3 yd of his spawn in d..d+20 (wire move or `gps_probe` distance).
4. **Talk** (BJ7). At d+22 open his dialog by guid and accept 1287 (played); `.quest status 1287` "[COMPLETE] - Rewarded: No".
5. **Back** (BJ6). Wire `gone 5089` in d+85..d+100; at d+105 TargetByName("Balos Jacken"), `.npc info` "Faction" 54;
   `gps_probe`; end mark d+107.
- `expect_fail` on i3 and w1 until R1: BJ1, BJ3, BJ4, BJ5, BJ6 (on rows he is friendly: step 2 cannot start, step 4 passes).

## 6. Open checks (the lab, read-only)

1. The loader line on each world's boot log: "[mod-zone-dustwallow-marsh] Dustwallow Marsh's scripts registered from the
   module" on i1 / i2 / w2, the "disabled" line or none on i3 / w1 (W1).
2. The templates:
   `SELECT entry, name, level_min, faction, npc_flags, unit_flags, speed_walk, gossip_menu_id, spell_list_id, ai_name,
   script_name FROM creature_template WHERE entry IN (4967, 4968, 4880, 6546, 10321, 5089, 6550, 5085, 10955);`
   Expected as 1.1 (`w0510:2243`); script names 'npc_archmage_tervosh', 'npc_lady_jaina_proudmoore', 'npc_stinky_ignatz',
   'npc_tabetha', 'npc_emberstrife', 'npc_balos_jacken'.
3. The trigger: `SELECT * FROM areatrigger_template WHERE id = 1667;` (-3464.71, -4120.93, 17.0987, radius 9, map 1);
   `SELECT * FROM scripted_areatrigger WHERE entry = 1667;` ('at_sentry_point'); `SELECT * FROM areatrigger_involvedrelation
   WHERE id = 1667;` and `SELECT * FROM areatrigger_generic_script WHERE trigger_id = 1667;` (no row today).
4. The quests: `SELECT entry, RequiredRaces, RequiredClasses, SpecialFlags, PrevQuestId, LimitTime, StartScript,
   CompleteScript FROM quest_template WHERE entry IN (558, 1222, 1265, 1267, 1270, 1287, 1324, 1957);` (as 1.1);
   `SELECT id, delay, command FROM quest_start_scripts WHERE id IN (558, 1222, 1265, 1270, 1957);` and the same on
   `quest_end_scripts` (rows only for 1957, `qss:58`, `qes:58`).
5. The objects: `SELECT guid, id, position_x, position_y, spawntimesecsmin FROM gameobject WHERE id IN (20939, 103680);` (11757
   spawned, 900 s; 28294 at -600); live: is 11757 spawned before a Stinky run (a run within 15 min leaves it picked; the C++
   respawns it at point 16, ST5).
6. The texts: `SELECT entry, content_default FROM script_texts WHERE entry IN (-1999914, -1780190, -1780191, -1780192, -1780193,
   -1780194, -1780195);`, `SELECT ID, BroadcastTextID0 FROM npc_text WHERE ID IN (3157, 3158, 7012);` (5505, 5506, 9665),
   broadcast_text 1756 and 7797; and whether a broadcast_text equal to each script text exists (R1's TALK ids). Live: the name
   the client prints for 4880 (with its quotes).
7. The DBC: the duration of index 4 for spell 16057 (the Unforged Seal's summon) against the module's 180 s (US2, D13); the
   cast time of 23122 (index 4); the target position of 20682 (`stp:43`: -4018.1, -4525.24, 12).
8. Live, i1: `.quest status 1265` right after the accept reads "[INCOMPLETE]" (an event quest without objective count); the
   same for 1222.
9. Live, i1: the benilla client sends the area trigger for 1667 on a walk-in (the Barrens' Affray trigger is the first proof).
10. The spots, by `.gps` on a first run: A (-3445.0, -4150.0, 11.2) and B (-3462.0, -4124.0) at Sentry Point (open ground on
    the guards' path); L, 150 yd east of Stinky's spawn; a cave-floor spot 10 yd off Emberstrife; nothing hostile within 25 yd
    of A, B, Samaul, Jaina's top, Tabetha or Balos.
11. Before R1 is built: `git grep -wE "55009[0-9]{2}"` on the line again (section 8.2).

## 7. Notes for the first runs, lab questions

1. dt-sentry's GM step relies on the server skipping a GM (`dm:213`); if the GM walk completes 1265, the C++ is not the one
   running (W2 says which).
2. The summoned Tervosh stays 66 s; a rerun within that time finds him and takes the "found" branch (no new summon): leave
   80 s between dt-sentry runs on one world.
3. Lab: how a card makes item 18642 absent before dt-jaina-talk (a `[setup]` item rule or a GM delete), so a second run starts
   clean.
4. dt-jaina-fight leaves Orko at the Theramore docks among hostile guards: the card ends with `.gm on`; the next card's Setup
   hops away.
5. The Stinky cards walk about 3 min 10 s plus fights; a run within 15 min of another finds the plant picked (the C++ point 16
   respawns it; R1 copies that).
6. dt-balos: after the 90 s reset he is hostile again beside the lead (faction 54): the card ends at d+107 with `.gm on`
   before the next step.
7. W2 strings: the module's classes print their names in `.npc aiinfo`; the escort prints "EscortAI. Player %u [maxDist=%f].
   State=0x%x" (`esc:557-562`); record the exact replies on the first C++ run.

## 8. Coverage check (Opus, 2026-11-15)

### 8.1 Every row to its card

| Card | M rows |
|---|---|
| all | W2 |
| dt-sentry | TV1, TV2, TV3, TV5, TV7, TV8, TV12, TV13 |
| dt-jaina-talk | JA1, JA2, JA3, JA4, JA5 |
| dt-jaina-fight | JA7, JA9 |
| dt-stinky | ST1, ST2, ST3, ST4, ST6, ST7, ST8, ST9, ST11 |
| dt-stinky-horde | ST10 (and ST1, ST11 again) |
| dt-stinky-lost | ST13 (and ST1 again) |
| dt-tabetha | TB1 |
| dt-emberstrife | EM1, EM2, EM3 |
| dt-balos | BJ1, BJ3, BJ4, BJ5, BJ6, BJ7 |

Every M row has a card; no E or U row is judged (recorded ones: TV6 shot, JA8, JA11, ST15, ST16).

### 8.2 Module defects and rows defects

Module defects: **11** (medium 1, low 5, trivial 4, doc 1). No timer of the module captures a creature or player pointer:
Tervosh's phases keep no pointer, the trigger holds its `tervosh` only inside the call, Stinky reads the player through the
escort's guid at each use (`GetPlayerForEscort`), Tabetha looks the rift and the surges up each time, and the seal and Balos
act on themselves.

1. **Medium.** `dm:223`: the "already here" search looks for Tervosh within 15 yd of the **player**, but the trigger's radius
   is 9 yd (14 with the server's tolerance) around a centre 18.7 yd from the summon point: a second player entering at the far
   side (up to about 32 yd from the point) while Tervosh waits finds none and summons a second Tervosh, with its own 60 s and
   its own salute. Fix: search around `tervoshSpawnPoint` (`GetClosestCreatureWithEntry` from a point, or 40 yd).
2. **Low.** `dm:910-912`: Balos' timer subtracts before it compares (`timer -= diff; if (timer < diff)`): a tick longer than
   the remainder wraps the unsigned timer and he never returns (friendly, faction 35, until a restart or his death). Fix: `if
   (timer <= diff) { ... } else timer -= diff;`.
3. **Low.** `dm:908-935`: Balos never calls `SelectHostileTarget`: while hostile he swings at a stale victim, never switches to
   another attacker and never evades when the player leaves or dies. Fix: return when `!SelectHostileTarget() ||
   !GetVictim()` in the hostile branch.
4. **Low.** `dm:386-393`: the autograph option is added before the branch, but the prepared-quest branch (1324 complete, 1267
   not) sends the quest window, so the option for 558 is never shown there. Fix: send page 3157 with the quest menu on that
   branch when 558 is INCOMPLETE.
5. **Low.** `dm:565-568`: Stinky's accept sets faction 113 and stands him before `Start`, which is refused in combat
   (`esc:472-480`): a refused start leaves him escort-coloured and standing until his respawn, and the quest cannot complete.
   Fix: set the faction and stand only when the escort state is escorting after `Start`.
6. **Low.** `dm:622-628`, `dm:751-762`: the surge event is one per Tabetha and tied to no player: a second Mage accepting
   during it starts nothing (his 600 s timer may outlive the event), and the event runs its 10 min after the Mage dies, leaves
   or fails. Fix: restart the event clock on each accept, and end it when no player with 1957 INCOMPLETE is within 75 yd.
7. **Trivial.** `dm:313-338`: a failed special cast leaves the timer at 0, so it retries every update; the 40 yd test after the
   teleport is always true from her spawn. Fix: set the timer on any result; comment the test.
8. **Trivial.** `dm:203`: Tervosh's reward hook returns true for every quest, so a `CompleteScript` on 1324 or 7070 would never
   run (both 0 today). Fix: return true only for 1265.
9. **Trivial.** `dm:844-876`: the seal's `OnUse` is unreachable (a type 8 spell focus is not usable), and its 3 min delete
   likely comes after the spell's own end (open check 6.7). Fix: drop the AI, or keep only the timer if 6.7 shows a longer
   duration.
10. **Trivial (dead code).** `dm:410-439`: `npc_cassa_crimsonwing` is not registered; `dm:771` `EMOTE_GENERIC_IS_WEAKENED` and
    `MDQP_GUARDS_RESTORE_MOVEMENT` are unused; the header (`dm:18-28`) names "npc_balon_jacken" and "Vendor Nat Pagle". Fix:
    delete them.
11. **Doc.** `readme`: "the core gives the creatures their `ai_name`". Jaina, Stinky, Tabetha and Emberstrife have `ai_name`
    '', Balos has no event and nothing scripts trigger 1667, so an unloaded module leaves 1265, 1222, 1270, 558 and 1957
    impossible and Balos friendly. Fix: say so, and name R1 once it exists.

A core note (not counted, not this module's): `esc:574` reads `GetPosition(fPosX, fPosY, fPosY)`, already noted in the Loch
Modan and Westfall sheets; only its error branch passes there.

Rows defects: **1**, in one rows wip package `dm-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`).
The ids: **5500901-5500999**, the block reserved for Dustwallow Marsh. Checked: `git grep -ow "55009[0-9][0-9]"` in `sql/`,
`modules/` and `src/` on fork/1181dev a19509941 finds nothing (the `550xxxx` in use there are 5500001-5500499, 5500601-5500799
and 5505024, a spell attribute value); no `test-cases/*/SHEET.md` on fork/tc/cards-new-way 65e73b7a3 or on any other fork/tc/*
branch claims it (the claims end at Un'Goro Crater's 5500801-5500899); every id stays at or below 16777215 (`generic_scripts.id`
/ `condition_entry` are mediumint). Quest scripts under the quests' own ids, each checked in the files: no
`quest_start_scripts` row for 1222 or 1270, no `quest_end_scripts` row for 1265; 1957 has both today (`qss:58`, `qes:58`) and
R1 adds one gated step to its start script. Gossip pages: R1's new menus use the existing npc_text 3157, 3158 and 7012 (`nt:54`);
the one fallback page (DECISIONS 4) is a new npc_text in the block with all 8 slots on the 'Greetings $N' broadcast at
probability 0. One dated update in `sql/database_updates/world/` (the next free stamp after 20261118200000 at build time), a
copy in `sql/d6/dustwallow_marsh_as_rows.sql` and its restore file; each id deleted before it is inserted, each statement
guarded by `WHERE EXISTS (... entry N AND script_name = '...')` on its subject, the template and quest updates by their
current values (`ai_name = ''`, `StartScript = 0`, `CompleteScript = 0`, `faction = 84`), the shared conditions by
`INSERT IGNORE`. Described here in prose; the SQL is the wip step's. Inside the block: conditions 5500901-5500909, the Sentry
Point scripts 5500910-5500919 and its map event 5500920, Jaina 5500930-5500949 (menus, the fallback page, the spell list and
events), Stinky 5500950-5500959 (map event 5500950, its failure script 5500951), Tabetha 5500960-5500969 (map event 5500960),
Emberstrife 5500970-5500974, Balos 5500975-5500979, new broadcast texts (where no equal one exists) 5500980-5500999.

- **R1 (high): the module has no rows** (D1-D3, D5-D12, D14). The package:
  1. **Sentry Point (1265):** `areatrigger_generic_script` 1667, flags 3 (alive, not a GM), condition 5500901 (1265
     INCOMPLETE, QUESTTAKEN 9), script 5500910: QUEST_EXPLORED 7 for 1265 (the player only, as `CompleteQuest`); then, when no
     4967 is within 15 yd of the **summon point** (item 1 not copied, DECISIONS 8) or map event 5500920 is not running, a
     TEMP_SUMMON_CREATURE 10 of 4967 at (-3476.86, -4106.74, 17.11, 5.42), manual despawn, with generic script 5500911 on it:
     MODIFY_FLAGS NOT_ATTACKABLE_1 + IMMUNE_TO_NPC; START_MAP_EVENT 61 5500920 with a 60 s limit and the failure script 5500912
     (cast 7077, despawn 2 s later); at +2 s cast 7141; at +4 s the salute of each living out-of-combat 5085 within 10 yd
     (EMOTE 1, wip check: one step per guard found); a re-entry while 5500920 runs: END_MAP_EVENT 62 (no script) and
     START_MAP_EVENT again (the C++ restart, TV9); the 3 s invisible arrival of TV10 is a wip check. On a C++ world nothing of
     this runs (1.13).
  2. **The turn-in (1265):** `quest_template.CompleteScript` 1265 and `quest_end_scripts` 1265: end on 230121; TALK of a
     broadcast equal to -1999914 (language 7); CAST_SPELL 15 7120 on the player, triggered.
  3. **Jaina's gossip (1324, 1267, 558):** `gossip_menu_id` 5500930 on 4968: page 3157 by default, the fallback page
     5500933 with her quest list when 1324 is complete and 1267 not (condition 5500908 and not 5500907; DECISIONS 4), page 3158
     when 1267 is complete or rewarded (5500907); the option "I know this is rather silly..." under 5500906 (558 INCOMPLETE,
     on every page, item 4 not copied: DECISIONS 8) with gossip script 5500931 (the player casts 23122 on himself) and the
     action menu 5500932 (page 7012).
  4. **Jaina's fight:** `ai_name` 'EventAI', spell list 5500940: every 3-10 s Fireball 20678 or Fire Blast 20679 on the victim
     (2 in 5 each), Blizzard 20680 on a random foe within 25 yd (1 in 5), after 15 s then 10-30 s Teleport 20682 on the victim
     with the threat drop (MODIFY_THREAT, wip check) or, 1 in 5 with no elemental, 20681.
  5. **Stinky (1222, 1270):** `quest_template.StartScript` 1222 / 1270 and `quest_start_scripts` 1222 / 1270 (free): end on
     230121, while 5500950 runs and while he is in combat (`Start`'s refusal, before the faction: item 5 not copied); faction
     113 (temporary, reset at respawn), stand, npc flags 0, START_MAP_EVENT 61 5500950 (no time limit; datalong4 6 for the run
     back to a fight's start) with the failure condition 5500905 (the escort's group condition, as the Barrens package: every
     online member dead, beyond 100 yd or without the quest, out of combat) and the failure script 5500951 (FAIL_QUEST 70 for
     the group, teleport home and despawn, the normal 180 s respawn); START_WAYPOINTS 60 on `creature_movement_template` 4880
     (the 25 points of `swp` with their waits), walk, the first move after 2500 ms. The points (EventAI MOVEMENT_INFORM 29 under
     5500902-style MAP_EVENT_ACTIVE 5500950): 0 TALK 1; 8 TALK 2; 16 RESPAWN_GAMEOBJECT 9 of 11757 if unspawned, TALK 3 at
     +3 s, TALK 4 to the player at +4 s, out of combat; 18 stand state kneel, at +1 s the plant despawned (wip check: a GO
     despawn command or a 900 s respawn delay) and stand, at +2 s TALK 5; 24 TALK 6 to the player, QUEST_EXPLORED 7 with the
     group (`datalong3` 1) for 1222 when the starter has it INCOMPLETE, else 1270, END_MAP_EVENT 62 in success, despawn (the
     normal 180 s respawn). The assist (ST16) as the Barrens package.
  6. **Tabetha:** `ai_name` 'EventAI'; a repeating 60 s timer event: npc flags 3 set, and evade when in combat. 1957: one step
     appended to `quest_start_scripts` 1957 (end on 230121 first in a sub-script, so the existing say and cast stay on both):
     START_MAP_EVENT 61 5500960 with a 600.1 s limit (no second start while it runs), RESPAWN_GAMEOBJECT 9 of 28294 for 600 s,
     a map event data slot for the wave number and one for the living count; EventAI DEATH on 6550 under MAP_EVENT_ACTIVE
     5500960 lowers the count, and when it reaches 0 a script 1-5 s later summons the next wave (2, 2, 3, 3, 4, 4, then 5 of
     6550 within 3 yd of the rift point, 10 min timed or dead despawn); the end script despawns living 6550 within 75 yd.
  7. **Emberstrife:** `ai_name` 'EventAI', events 5500970-5500972: in combat every 6-8 s Cleave 19983, every 8-12 s Flame
     Breath 9573 on the victim; HP below 60 % (repeat 120.5 s): Frenzy 8269 and TALK 7797.
  8. **Balos:** `creature_template.faction` 54 (DECISIONS 6; the respawn restores it), events 5500975-5500977: HP 20 % or less
     in phase 0: TALK 1756 (Common), SET_FACTION 22 35, COMBAT_STOP 73, MOVE_TO 3 his spawn, phase 1; in phase 1 a 90 s timer:
     despawn and respawn at once (the C++ DisappearAndDie and Respawn); item 2 not copied.
  9. **Wip checks:** each script text has an equal broadcast_text (else a new one in the block); the summon's script field;
     the salute of several guards; a GO despawn by script; on i1, that none of the accepts, the trigger or the turn-in runs a
     rows step twice.
  - Not copied: items 3, 4, 6 and 7 (DECISIONS 8: the rows copy the C++ as it stands; items 1, 2 and 5 are copied fixed, since
    there the copy itself would be the defect), item 9 (the seal: no rows, D13 per open check 6.7).
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for 4968, 4880, 6546, 10321 and 5089; the nine cards turn
  green on i3 / w1 with the same windows and their R1 `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | TV1 on "[INCOMPLETE]" (rows today); TV2 on a completion as GM; TV3 / TV8 on no `seen` / `gone 4967`; TV5 / TV7 on no cast; TV12 / TV13 on no say or aura; JA1-JA5 on the default page, no option, no item; JA7 / JA9 on melee only and Orko still in the Citadel; ST1 on "Faction 35"; ST2 on "npcFlags: 2."; ST3-ST9 on no say, no `gone 20939`, 1222 not complete; ST13 on no "[FAILED]" or Stinky seen on the path; TB1 on "npcFlags: 2."; EM1-EM3 on no cast or emote; BJ1 on faction 84; BJ3-BJ6 on no say, faction unchanged, no walk home, no `gone`; BJ7 on a refused accept while hostile |
| 2. GM-set vs played | played: the accepts, the walk into the trigger, the turn-in, the dialogs and the option, the escorts and their fights, the fights with Jaina, Emberstrife and Balos, 1287's accept; GM-set: the hops, god mode, the reads, `.quest add 558` and the two `.quest remove`s (named), `.damage` on Emberstrife and Balos (named), `.go xyz` to L (named), the Setup `.aoedamage` and the escort FALLBACK (named, counted) |
| 3. places a player cannot reach | none: Sentry Point, the Citadel's top, the Burrow, Tabetha's hut, the Wyrmbog cave and the deserters' camp are open ground; the trigger is walked into (`walk_to` + `reached`) |
| 4. which world | `.npc aiinfo` class of the subject (W2) in each card's Setup |
| 5. shortcut kills | none of a subject: Jaina is not killed; Emberstrife's `.damage` stops at 58 % and his `.die` is cleanup after the judged steps; Balos' `.damage` sets the surrender; the escort FALLBACK hits only foes |
| 6. anchored windows | `acc`, `g`, `x`, `r`, `h1`-`h4`, `s`, `f`, `a`, `l`, `t`, `h`, `d`, each set by the act and inside its step; no `wait_for` on a module line |
| 7. scaled | none (the full 60 s wait, the full escort, the full 90 s reset) |
| 8. what the card does not see | the E and U rows (section 3); the salute (a shot at x+5); the gossip texts (benilla, unverified); items 1-11 |
| 9. console errors | `forbid_err` from Setup; none expected on C++; on a rows world the scripts' names on the templates and trigger 1667 may log at boot, before the run |
| 10. staleness | `depends` = `core:modules/mod-zone-dustwallow-marsh/`, `core:src/game/AI/ScriptedEscortAI.cpp` (Stinky), `rows:<stamp of dm-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop to the subject (two in dt-sentry: Tervosh for W2, then Samaul), the same-level premise, `.god on`, the W2 reads; the quests by `[setup]`; one AoE clear only in dt-stinky (point 0's two wanderers) |
| 12. the lead's faction | One for Alliance and neutral content, Orko alone for Horde content (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead factions (4.1).
   - Default: One for dt-sentry, dt-jaina-talk, dt-stinky, dt-stinky-lost, dt-tabetha and dt-balos; Orko alone for
     dt-jaina-fight, dt-stinky-horde and dt-emberstrife.
   - Alternative: Pali for the Alliance cards and Rogo for the Horde ones, the same plan.
2. Mana Surges (TB3-TB7: no lab Mage, `.quest add` fires no accept hook).
   - Default: the rows U; R1 still copies the event (rows equal the C++); dt-tabetha reads only the flags.
   - Alternative: a lab Mage seat (the owner’s call) and a card dt-mana-surges (accept from Tabetha, the waves counted by
     "Mana Surge dies." lines, a named FALLBACK `.aoedamage 2000` per wave with its count, the 12 kills, the 10 min end).
3. The second-player paths (TV9, TV10, TV11 / item 1, ST14).
   - Default: U; the cards play one lead.
   - Alternative: Pali joins dt-sentry (walks in at x+30 with 1265 INCOMPLETE: the 60 s restart; from the far side: the second
     Tervosh) and a grouped dt-stinky-group (Pali without the quest).
4. Jaina's prepared-quest branch on rows (JA2, D5).
   - Default: R1 shows the fallback page with her quest list on that branch (the nearest the rows can do); JA2 stays
     `expect_fail` on i3 / w1 if the client shows a gossip frame instead of the quest frame, and D5 stays open for that shape.
   - Alternative: a core change (a gossip menu flag that sends the prepared quest) shared with other zones, then JA2 equal.
5. Tervosh's flee (TV15, D4).
   - Default: fix the module (his AI keeps the template's flee at 15 %, as `EventAI` 496702), so both worlds flee; no rows
     change.
   - Alternative: accept the C++ (no flee) as the reference and gate 496702 off on the rows (rows equal the C++).
6. Balos' hostile faction in R1.
   - Default: `creature_template.faction` 54 (equal on both: the C++ sets 54 anyway), the surrender by events.
   - Alternative: keep 84 in the template and set 54 by a spawn event (the template untouched for other tools).
7. The way away in dt-stinky-lost.
   - Default: `.go xyz` to L at a+10 (deterministic, named FALLBACK).
   - Alternative: One runs east on foot to L, `.go xyz` as the FALLBACK, recorded.
8. Module defects 1-7.
   - Default: notes; R1 copies the C++ as it stands except where the copy itself would be the defect (item 1: R1 searches
     around the summon point; item 2: R1 has no wrapping timer; item 5: R1 ends before the faction); the cards never meet them.
   - Alternative: fix the module (items 1-6 on a fix branch) and copy each fix to the rows in the same package.

## Counts

76 mechanic rows: M 37, E 15, U 24. All 37 M are read by a card.

| Class | Rows |
|---|---|
| M (37) | W2, TV1, TV2, TV3, TV5, TV7, TV8, TV12, TV13, JA1, JA2, JA3, JA4, JA5, JA7, JA9, ST1, ST2, ST3, ST4, ST6, ST7, ST8, ST9, ST10, ST11, ST13, TB1, EM1, EM2, EM3, BJ1, BJ3, BJ4, BJ5, BJ6, BJ7 |
| E (15) | TV4, TV14, TV16, JA6, JA10, JA12, JA13, TB2, TB8, EM5, US3, BJ2, BJ8, DC1, DC2 |
| U (24) | W1, W3, TV6, TV9, TV10, TV11, TV15, JA8, JA11, ST5, ST12, ST14, ST15, ST16, ST17, TB3, TB4, TB5, TB6, TB7, EM4, US1, US2, BJ9 |

Cards: 9 (dt-sentry, dt-jaina-talk, dt-jaina-fight, dt-stinky, dt-stinky-horde, dt-stinky-lost, dt-tabetha, dt-emberstrife,
dt-balos).

D: 16:

| Class | Count | D |
|---|---|---|
| rows wrong | 12 | D1, D2, D3, D5, D6, D7, D8, D9, D10, D11, D12, D14 |
| open | 2 | D4, D13 |
| equal on both | 2 | D15, D16 |
| module wrong | 0 | |

Defects: module 11 (medium 1, low 5, trivial 4, doc 1); rows 1 (R1, high).
