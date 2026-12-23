# Redridge Mountains (map 0, zone 44): the audit sheet

Opus 5.5, 2026-11-10 (board task RR1 step 1; RR2 = the module defect list of 8.2). Same structure as
`test-cases/Blasted-Lands/SHEET.md`, `test-cases/Mulgore/SHEET.md` and `test-cases/Orgrimmar/SHEET.md`; the escort precedents are
`test-cases/Maraudon/SHEET.md` (Celebras the Redeemed, an `npc_escortAI` started at a quest accept, and its rows
`sql/d6/maraudon_celebras_as_rows.sql`) and `test-cases/Feralas/SHEET.md` (fe-shay-lost: the lost escort). the owner’s rule of
2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows
identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (KE5, Q2 ...) are cited in
the quotes of the cards to be generated; D-numbers are the parity differences of section 1.6.

It covers the whole module `modules/mod-zone-redridge-mountains`: **one** registered name (`rr:148-157`), `npc_corporal_keeshan`,
with two hooks:
- `GetAI` (`rr:129-132`): `npc_corporal_keeshan_escortAI`, an `npc_escortAI` for Corporal Keeshan 349 (`rr:54-127`). Its path is
  the core's `script_waypoint` 349 (54 points). It sits and talks at the "break outside" (WP26 / WP27), reports to Marshal Marris
  and credits quest 219 at WP53, says goodbye at WP54 and is gone. In a fight it melees and casts Mocking Blow 21008 every 5 s and
  Shield Bash 11972 every 8 s (`rr:103-126`).
- `pQuestAcceptNPC` (`rr:134-146`): at the accept of 219 "Missing In Action" it says text 25 to the player, takes the escortee
  faction 10 until his respawn and starts the escort (walking, the player tied, the quest given).

With them, the base data those hooks lean on: Keeshan's template and spawn, the 54 waypoints, the texts 25-30, the factions 10 / 12,
the two spells and his shield, quest 219 and its ender Marshal Marris 382, and the escort base `ScriptedEscortAI.cpp` (the 100 yd
lost check, the fail, the end of the path).

**Count:** 25 mechanic rows: M 16, E 3, U 6 (15 M read by a new card; W1 is a log read for the lab). **Cards: 2** new (`rr-` prefix,
none exist): rr-keeshan-escort and rr-keeshan-lost. No old card covers the module. **Rows today** (fork/1181dev **016b1e47a**, the
base world and every dated update): Keeshan has `ai_name` '' (so `AggressorAI`), quest 219 has no `StartScript`, and nothing names
349 in `creature_movement_template`, `creature_ai_events` or any script table. On a rows world the accept is silent, Keeshan stands
in the cave, and **quest 219 can never be completed** (it is an event quest, `SpecialFlags` 2: only an escort's event completes it).
There is no `sql/d6/redridge*` and nothing in `sql/wip_updates`. **A rows wip package is needed** (R1, R2; section 8.2). **D: 10**
(open 2, rows wrong 6, accepted 0, equal on both 2, module wrong 0). **Module defects (RR2): 4 items** (low 1, trivial 1, doc 2).
**Rows defects: 2** (R1 high: the escort has no rows; R2 medium: his fight has no spells).
**Lead faction (4.1):** both cards play **One**, the level 60 Human Warrior (Alliance, alone). The content is Alliance: quest 219 is
for the Alliance races only (`RequiredRaces` 589), Keeshan and Marris are Stormwind (faction 12), Lakeshire is an Alliance town, and
the texts are in Common (language 7). A Horde lead could not take the quest.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-redridge-mountains/` on fork/1181dev **016b1e47a** (the module's last commit **bfc12d0a1**), read by
  `git show`. This worktree is tc/rr-sheet off fork tc/cards-new-way 4883c9247; its copy of `src/redridge_mountains.cpp` is the same,
  and its loader and README differ in comments only. 159 + 22 lines of C++, the README and the conf:
  - `rr` = `src/redridge_mountains.cpp` (159):
    - header `rr:17-22` (`SD%Complete: 100%`, `SDComment: Quest support: 219`); ContentData `rr:24-25` (`npc_corporal_keeshan`).
    - the comment `rr:33-35` and the enum name `rr:37` say "Leehsan". The enum `rr:37-52`: `FACTION_ESCORTEE` 10, `FACTION_STORMWIND`
      12 (unused), `QUEST_MISSING_IN_ACTION` 219, `SPELL_MOCKING_BLOW` 21008, `SPELL_SHIELD_BASH` 11972, the texts 25, 26, 27, 29, 30
      (28 is skipped).
    - `struct npc_corporal_keeshan_escortAI : npc_escortAI` `rr:54-127`: `Reset` `rr:64-68` (Mocking Blow 5000 ms, Shield Bash 8000
      ms).
      - `WaypointStart` `rr:70-84`: 27 -> text 27 to the player, stand up; 54 -> text 30 to the player.
      - `WaypointReached` `rr:86-101`: 26 -> sit, text 26 to the player; 53 -> text 29 (no target), then
        `GroupEventHappens(219, m_creature)` on the escort's player.
      - `UpdateEscortAI` `rr:103-126`: `if (!SelectHostileTarget() || !GetVictim()) return;`, then the two timers on the victim
        (`DoCastSpellIfCan`), then `DoMeleeAttackIfReady`. It overrides the base's `UpdateEscortAI` and does not call it.
    - `GetAI_npc_corporal_keeshan` `rr:129-132`.
    - `QuestAccept_npc_corporal_keeshan` `rr:134-146`: for 219, if the AI is the escort class: text 25 to the player,
      `SetFactionTemporary(10, TEMPFACTION_RESTORE_RESPAWN)`, `Start(false, player guid, quest)`; `return true` always.
    - `AddSC_redridge_mountains` `rr:148-157` (`GetAI` and `pQuestAcceptNPC`, legacy `RegisterSelf`).
  - `ldr` = `src/mod_zone_redridge_mountains_loader.cpp` (22): conf `mod-zone-redridge-mountains.Enable`, default true (`ldr:15`).
    The lines are "[mod-zone-redridge-mountains] disabled by mod-zone-redridge-mountains.Enable -- no script registered" (`ldr:17`) or
    "[mod-zone-redridge-mountains] Redridge Mountains's scripts registered from the module" (`ldr:21`); `AddSC_redridge_mountains` at
    `ldr:20`.
  - `conf` = `conf/mod-zone-redridge-mountains.conf.dist` (12, `Enable = 1` at `conf:12`); `readme` = `README.md` (17; `readme:13-15`:
    unloaded, "the core gives the creatures their `ai_name`").
- **Core** (fork/1181dev):
  - the escort base `ScriptedEscortAI.cpp`: the constructor `:26-46` (first waypoint after 2500 ms, `SetEscortable`); assist
    `:95-134` (needs `CanAssistPlayers`, 40 yd), called from `MoveInLineOfSight` `:136-166` while escorting; `JustDied` `:168-178`
    (`GroupEventFailHappens(219)`); `JustRespawned` `:180-195` (the template faction back); `EnterEvadeMode` `:197-212` (`Reset`,
    back to the combat start point); the lost check `IsPlayerOrGroupDeadOrAway` `:214-243` (the player, or every online member,
    dead or beyond 100 yd, or the member's quest not incomplete) and its call `:307-327` (every 5 s, only out of combat and not
    while a quest giver); the end of the path `:252-283` (the quest giver flag back, `DisappearAndDie`); `ResetEscort` `:332-349`
    (home, `DisappearAndDie`); the base `UpdateEscortAI` `:351-369`; `MovementInform` `:371-433` (the point's wait); `Start`
    `:468-527` (refused in combat `:470-474`; the points from `script_waypoint` `:435-447`; npc flags 0 `:513`; walk `:519`);
    `GetAIInformation` `:550-555`; `ReturnToCombatStartPosition` `:557-591`.
  - `CreatureAISelector.cpp:44-46` (the script's `GetAI` first), `:81-99` (the permit loop); `AggressorAI.cpp:25-32` (no NO_AGGRO
    flag -> `AggressorAI`).
  - `Player.cpp:14987-15004` (the accept: the C++ hook, then the quest's `StartScript` whatever the hook returned);
    `ScriptMgr.cpp:4785-4810` (`OnQuestAccept`); `Player.cpp:15977-15992` (`GroupEventHappens`: members at reward distance, not
    ghosts), `:15994-16008` (`GroupEventFailHappens`: every incomplete member, any distance); `Creature.cpp:2215`
    (TEMPFACTION_RESTORE_RESPAWN); `Creature.h:1115` (`CanAssistPlayers` = flags_extra 0x100000); `ScriptMgr.cpp:5292-5321`
    (`script_waypoint` loaded).
  - Rows tools: `ScriptMgr.h:110` and `:1343-1348` (QUEST_EXPLORED 7, `datalong3` 2 = `GroupEventHappens`), `:283` (START_WAYPOINTS
    60), `:290` (START_MAP_EVENT 61), `:340` (FAIL_QUEST 70; `ScriptCommands.cpp:3058-3064` fails the group);
    `Conditions.h:139`, `:546-547` (CONDITION_ESCORT 25: the source or the target dead, or apart beyond a distance).
  - GM commands in `Commands.cpp`: `.aoedamage` `:2954-2985` (damage to every attackable unit within the range), `.npc info`
    `:3409-3433` (prints "Faction: %u." and "npcFlags: %u.", `mangos_string` 539), `.quest add` `:4110`, `.quest remove` `:4158`,
    `.respawn` `:4979`, `.npc aiinfo` `:10715`.
- **Rows and world** (all in `sql/`, fork/1181dev):
  - `w0510` = `database_updates/world/20260510092659_world.sql` (`creature_template` replaced whole):
    - Corporal Keeshan 349 (`w0510:2487`): level 25, 1538 hp, armor 1026, faction 12, `npc_flags` 2 (quest giver), rank 1 (elite),
      damage 111-143, `unit_flags` 36928, type 7, `ai_name` '', `equipment_id` 349, `flags_extra` 1572864 (0x80000 PVP, 0x100000
      CAN_ASSIST), `speed_walk` 1, `spell_list_id` 0, `script_name` 'npc_corporal_keeshan'.
    - Marshal Marris 382 (`w0510:2501`): level 35, faction 12, `npc_flags` 2, no script.
  - `cre` = `base/tw_world_creature.sql`: Keeshan 17874 at -8756.77 -2187.12 139.975 o 2.967, respawn 30 s, no wander (`cre:59`);
    Marris 6720 at -9284.03 -2298.16 67.58 (`cre:57`). No `creature_addon` row for 17874.
  - `swp` = `base/tw_world_script_waypoint.sql:44`: 349 points 1-54; waits 16000 at 26 ("Corp. Keeshan - Short Break Outside"),
    4000 at 53 ("quest-finish") and 4000 at 54 ("Say Goodbye", the same spot as 53). No dated update touches it.
  - `bt` = `base/tw_world_broadcast_text.sql:49`, all say (chat type 0), language 7 (Common):
    - 25 "$n, my wounds are grave. Forgive my slow pace but my injuries won't allow me to walk any faster."
    - 26 "Ah, fresh air at last! I need a moment to rest, $N."
    - 27 "The Blackrock infestation is thick in these parts. I will do my best to keep the pace, $N. Let's go!"
    - 28 "So close to blessed Lakeshire. By the Light, let my legs carry me a bit further!" (never said by the module)
    - 29 "Marshal Marris, sir. Corporal Keeshan of the 12th Sabre Regiment returned from battle and reporting for duty!"
    - 30 "Brave $c, thank you for rescuing me! I am sure Marshal Marris will reward your kind deed, $N."
  - `ceq` = `base/tw_world_creature_equip_template.sql:41`: 349 = 1897 (a sword), 2052 ("Monster - Shield, Small Metal Damaged").
  - `spl` = `base/tw_world_spell_template.sql`: Shield Bash 11972 (`spl:9463`), Mocking Blow 21008 (`spl:16615`).
  - `qt` = `base/tw_world_quest_template.sql:166`, replaced by `w0507` = `database_updates/world/20260507165648_world.sql:1207`:
    219 "Missing In Action", method 2, zone 44, min level 19, level 25, `RequiredRaces` 589 (the Alliance races), `QuestFlags` 2
    (party accept), `SpecialFlags` 2 (exploration or event), `PrevQuestId` 0, `LimitTime` 0, `StartScript` 0; objectives "Protect
    Corporal Keeshan on the journey back to Redridge."; end text "Escort Corporal Keeshan back to Redridge"; rewards a choice of
    3555 / 1275 / 3431, 2550 XP, reputation 72 +150.
  - Givers: `w0507b` = `database_updates/world/20260507184157_world.sql`: Keeshan 349 gives 219 (`w0507b:6326`, base
    `creature_questrelation.sql:39`), Marshal Marris 382 ends it (`w0507b:203`, base `creature_involvedrelation.sql:39`).
  - `fac` = `base/tw_world_faction_template.sql:51`: 10 (escortee) = faction 40, our 3, friendly 2, hostile 0; 12 (Stormwind) =
    faction 72, our 2, friendly 2, hostile 4.
  - The Blackrock orcs: `cre` holds the cave's Blackrock Champions 435, Summoners 4463, Trackers 615 and Outrunners 485 (levels
    19-25, faction 40); 10 of them stand within 40 yd of Keeshan's spawn (17574 at 18.4, 17576 at 20.2, 17878 at 20.3, 17573 at
    25.8, 10173 at 26.2, 10171 at 30.4, 17876 at 31.8, 17575 at 34.2, 10193 at 35.2, 10158 at 37.6), and one or more stands within
    15 yd of 23 of the first 47 waypoints.
  - Nothing names 349, 219, 21008 or 11972 in `creature_movement_template`, `creature_ai_events`, `creature_ai_scripts`,
    `quest_start_scripts`, `generic_scripts`, `conditions`, `sql/d6` or `sql/wip_updates`.

## 1. Inventory

### 1.1 Units, texts, spells, quests (map 0)

| Entry | Name | Facts | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 349 | Corporal Keeshan | 25 elite, 1538 hp, faction 12, quest giver, CAN_ASSIST (`w0510:2487`) | 17874 (`cre:59`, respawn 30 s) | `npc_corporal_keeshan_escortAI` (`rr:54-132`) | `AggressorAI` (`ai_name` '', `AggressorAI.cpp:25-32`) |
| 382 | Marshal Marris | ends 219, faction 12 (`w0510:2501`) | 6720 (`cre:57`), 6.9 yd from WP53 | default | default |
| 25-30 (texts) | Keeshan's lines | say, Common (`bt:49`); 28 unused | | said by the hooks | none |
| 21008 (spell) | Mocking Blow | (`spl:16615`) | | every 5 s in a fight | none |
| 11972 (spell) | Shield Bash | (`spl:9463`); he carries a shield (`ceq:41`) | | every 8 s in a fight | none |
| 219 (quest) | Missing In Action | Alliance only, event quest, party accept (`w0507:1207`) | | started by the hook, completed at WP53 | taken, never completed |

No other creature, gameobject, areatrigger, event or spell of the zone is named by the module.

### 1.2 The way in and the way

- **The hop:** `.go creature 17874` puts One on Keeshan in the Blackrock cave (no `game_tele` row is needed). Ten orcs stand within
  40 yd of the spot (sources list); one `.aoedamage 5000 40` at Keeshan's side clears them before the accept (the Setup's trash
  clear; the C++ refuses to start the escort while Keeshan is in combat, RR2 item 3). Keeshan is friendly to One, so the clear does
  not hit him (premise: his health stays full, lab point 2).
- The quest is taken the player's way: One talks to Keeshan and accepts 219 (no prerequisite, `PrevQuestId` 0). Its absence before
  the run is the harness's `quests_absent = [219]`.
- **The path** (`swp:44`, 54 points, 1260 yd from the spawn): WP1-25 run through the cave (the orcs), WP26 is "outside" (341 yd of
  path, 141 yd in a line from the spawn), WP27-52 go down the valley to Lakeshire, WP53 / WP54 stand 6.9 yd from Marris. At the walk
  speed (`speed_walk` 1) the walk alone is about 504 s, plus 24 s of waits and the fights (lab point 1).
- The orcs are grey to One: they attack Keeshan, not him (Keeshan's faction 10 is in the Alliance mask). One follows Keeshan and
  joins Keeshan's fights as a player escort does.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); a "Script not found" line for `npc_corporal_keeshan` | the world log at start: a log read for the lab (6.9) | M | n/a | none (the run starts after the world's start) |
| W2 | Keeshan's AI | class `npc_corporal_keeshan_escortAI` (`rr:129-132`, `CreatureAISelector.cpp:44-46`) | class `AggressorAI` today (`ai_name` '', the permit loop `:81-99`); `CreatureEventAI` after R1 | `.npc aiinfo` on Keeshan in Setup, reply waited for: the escort class on i2 / w2, `AggressorAI` or `CreatureEventAI` on i3 / w1 | M | n/a (the proof) | both |
| W3 | the module unloaded while running | a Keeshan already spawned keeps the escort AI (an escort under way walks on); the accept hook goes at once | the rows from the next accept and respawn | none: `module unload` is a console command | U | D10 | none |

### 1.4 The escort, "KE"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KE1 | at the accept of 219 he says 25 to the player | `rr:134-140` | **none** (no hook, `StartScript` 0; R1) | the client's monster-say record holds text 25 ("my wounds are grave") within 3 s of the accept, mark acc | M | D1 | both |
| KE2 | he takes faction 10 until his respawn | `rr:141`, `Creature.cpp:2215` | none: faction 12 stays | `.npc info` at acc+3: "Faction: 10." | M | D1 | both |
| KE3 | his npc flags go to 0 (no second accept while he walks) | `Start` `ScriptedEscortAI.cpp:513` | none: "npcFlags: 2." stays | the same `.npc info`: "npcFlags: 0." | M | D1 | both |
| KE4 | he walks (not runs) the 54 points of `script_waypoint` 349, the first 2.5 s after the accept | `rr:142` (`Start(false, ...)`), `ScriptedEscortAI.cpp:26-46`, `:292-297`, `:519`, `swp:44` | none (no `creature_movement_template` 349; he stands) | wire move of 349 within 6 s of acc; `.gps` distance of One following him grows from the spawn (the walk premise of the later steps) | M | D2 | both |
| KE5 | at WP26 ("outside") he sits and says 26 to the player, then waits 16 s | `rr:90-94`, `swp:44` (16000), `ScriptedEscortAI.cpp:427-429` | none | the monster-say record holds text 26 ("fresh air at last") with One following, mark b; a shot of him sitting at b+3 | M | D3 | rr-keeshan-escort |
| KE6 | leaving WP26 for WP27 he says 27 and stands up | `rr:74-78` (`WaypointStart(27)`) | none | text 27 ("Blackrock infestation") in b+14..b+20; his wire move resumes after it | M | D3 | rr-keeshan-escort |
| KE7 | at WP53 he says 29 (no target) and the escort's player (with his group at reward distance) gets 219 complete | `rr:95-99`, `Player.cpp:15977-15992` | **never**: nothing completes an event quest (R1) | text 29 ("Marshal Marris, sir"), mark h; the quest log's 219 complete (`GetQuestLogTitle` isComplete 1) by h+3 | M | D4 | rr-keeshan-escort |
| KE8 | leaving WP53 for WP54 (4 s later) he says 30 to the player | `rr:79-82` (`WaypointStart(54)`), `swp:44` | none | text 30 ("Brave $c, thank you") in h+3..h+7 | M | D4 | rr-keeshan-escort |
| KE9 | after WP54's 4 s the path ends: the quest giver flag back, he disappears | `ScriptedEscortAI.cpp:252-283` | none | wire `gone 349` in h+7..h+12 (One stands at Marris) | M | D4 | rr-keeshan-escort |
| KE10 | 30 s after he is gone he is back at his spawn, faction 12 and quest giver again | spawn respawn 30 (`cre:59`), `ScriptedEscortAI.cpp:180-195`, `Creature.cpp:2215` | the same once R1 restores on respawn (today he never leaves) | rr-keeshan-lost: back at the spawn, `seen 349` on the wire after the fail, then `.npc info` "Faction: 12." and "npcFlags: 2." | M | = | rr-keeshan-lost |
| KE11 | in a fight he casts Mocking Blow 21008 on his victim 5 s in, then every 5 s | `rr:109-115`, `Reset` `rr:64-68` | **none**: `AggressorAI` melee only, no spell list (R2) | the first fight on the path: anchor wire `attack start by 349 on `; `start 21008 by 349` within 7 s of it (One holds his attack for 10 s) | M | D6 | rr-keeshan-escort |
| KE12 | in a fight he casts Shield Bash 11972 on his victim 8 s in, then every 8 s | `rr:117-123` | **none** (R2) | the same anchor; `start 11972 by 349` within 10 s | M | D6 | rr-keeshan-escort |
| KE13 | the timers start again at each evade | `Reset` via `ScriptedEscortAI.cpp:211` | (R2: an in-combat timer starts at each combat) | none: read only through KE11 / KE12 of one fight | U | = | none |
| KE14 | after a fight he walks back to where it began and walks on | `ScriptedEscortAI.cpp:557-591`, `:376-390` | (R1: the waypoint movement resumes after combat) | the walk premise after the cave fights; KE5 at WP26 proves he walked on past them | M | D2 | rr-keeshan-escort |
| KE15 | while escorting he joins a fight of his player within 40 yd (CAN_ASSIST) | `ScriptedEscortAI.cpp:95-134`, `:140`, `Creature.h:1115`, `w0510:2487` (0x100000) | unknown for `CreatureEventAI` (D8) | none: the orcs are grey to One and attack Keeshan, not him | U | D8 | none |
| KE16 | the lost escort: his player (or every online member) dead or beyond 100 yd, checked every 5 s out of combat: 219 fails for every incomplete member, he goes home and disappears | `ScriptedEscortAI.cpp:214-243`, `:307-327`, `:168-178`, `:332-349`, `Player.cpp:15994-16008` | none (R1; D5, D7) | rr-keeshan-lost: One away 150 yd at mark l; the quest log's 219 failed (isComplete -1) in l..l+10 | M | D5 | rr-keeshan-lost |
| KE17 | his death on the way fails 219 | `ScriptedEscortAI.cpp:168-178` | none (R1) | none: he is friendly to One; a GM kill would be a shortcut | U | D5 | none |
| KE18 | an accept while he is in combat: text 25 and faction 10, but no escort | `rr:138-142`, `ScriptedEscortAI.cpp:470-474` (RR2 item 3) | n/a | none: the Setup clears the cave so the accept comes out of combat | U | = | none |
| KE19 | the group: credit to members at reward distance; the fail only when every online member is lost, and then for all | `Player.cpp:15977-16008`, `ScriptedEscortAI.cpp:218-235` | R1 sketch (D7) | none: One plays alone | U | D7 | none |

### 1.5 The quest, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | Keeshan offers 219 to the Alliance races from level 19, no prerequisite | `w0507:1207`, `w0507b:6326` | the same | none judged: the accept is the act of KE1 | E | = | none |
| Q2 | Marshal Marris ends 219 and gives the reward | `w0507b:203` | the same | none judged: rr-keeshan-escort turns it in as its Cleanup | E | = | none |
| Q3 | 219 is an event quest (`SpecialFlags` 2) with party accept (`QuestFlags` 2) | `w0507:1207` | the same | none: base data; KE7 shows the event completing it | E | = | none |

Data note, no defect: text 28 ("So close to blessed Lakeshire") exists in `bt:49` and is said by nothing (the enum skips it). The C++ is
the reference (A16); the rows do not add it (DECISIONS 4).

### 1.6 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the accept | text 25, faction 10, npc flags 0 | nothing | **rows wrong** (R1) | KE1-KE3 |
| D2 | the walk | the 54 points at walk speed, 2.5 s after the accept, resumed after each fight | he stands | **rows wrong** (R1) | KE4, KE14 |
| D3 | the break outside | WP26: sit, text 26, 16 s; WP27: text 27, stand | none | **rows wrong** (R1) | KE5, KE6 |
| D4 | the end | WP53: text 29, 219 complete for the group; WP54: text 30; gone with the quest giver flag back | none: 219 can never be completed | **rows wrong** (R1) | KE7-KE9 |
| D5 | the fail | the lost check and his death fail 219; he goes home and disappears | none | **rows wrong** (R1) | KE16, KE17 |
| D6 | his fight | Mocking Blow every 5 s, Shield Bash every 8 s | melee only | **rows wrong** (R2) | KE11, KE12 |
| D7 | the lost check's shape | every 5 s, out of combat only, the group's online members (all lost -> fail) | a map event's failure condition (CONDITION_ESCORT) on the starter alone, evaluated in combat too | **open**: no condition reads a group (DECISIONS 2) | KE16, KE19 |
| D8 | he joins his player's fights | `AssistPlayerInCombat` (CAN_ASSIST) | whether `CreatureEventAI` assists is a wip check | **open** (R1 check, 8.2) | KE15 |
| D9 | the rows on a C++ world | the module's AI and hook | the EventAI rows inert; R1's `StartScript` gated off (1.7) | **equal on both** by design | 1.7 |
| D10 | the module unloaded at run time | an escort under way keeps the C++ AI | the rows from the next accept / respawn | **equal on both** by design | W3 |

### 1.7 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1 / R2) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 349 ('' today, 'EventAI' after R1) | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); `.npc aiinfo` prints the class |
| R1 / R2's `creature_ai_events` / `creature_ai_scripts` for 349, and the waypoint scripts | no | no `CreatureEventAI` is made; the C++ escort walks `script_waypoint`, not `creature_movement_template` |
| R1's `quest_template.StartScript` 219 and its `quest_start_scripts` | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` whatever the hook returned (`Player.cpp:14987-15004`); ungated, a second text 25, a map event and a second path would start. R1's first step ends the script on the shared condition 230121 (SCRIPT_LOADED, "the C++ runs"), as `quest_start_scripts` 7046 in `sql/d6/maraudon_celebras_as_rows.sql` |

Verdict: nothing doubles once R1 carries the gate.

## 2. Existing cards (read)

None touches the module. Searched `test-cases/` (this worktree) and trt `Claude outputs/karty/` for Keeshan, Corporal, Redridge,
Marris, "Missing In Action" and the ids 349, 17874, 219, 382, 6720, 21008, 11972: the only hits are other things (map 349 in the
Maraudon cards, `vic:349` and `inst:219` as file lines, Shield Bash 11972 of the Dire Maul guards in dim-guards).

Nothing to rewrite or retire.

## 3. Gap classes (every E and U line)

- **E** (3): Q1 (the offer, base data), Q2 (the turn-in, base; done as a Cleanup, not judged), Q3 (the quest's flags, base data).
- **U** (6):
  - W3: `module unload` is a console command.
  - KE13: the timers' restart shows only across two fights; one fight is read.
  - KE15: the orcs attack Keeshan, not One, so there is no fight of One's for him to join (D8 open).
  - KE17: Keeshan is friendly to One; his death needs a GM kill, a shortcut.
  - KE18: the Setup's clear keeps the accept out of combat; RR2 item 3 is proven from the code.
  - KE19: One plays alone (D7 open).
- **M without a card** (1): W1, a log read for the lab (6.9).

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Warrior, Alliance (4.1).
- `.god on` in each Setup (god mode is on in every card).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature 17874`, `.aoedamage 5000 40` (the trash clear),
  `.npc aiinfo`, `.npc info`, `.gps`, and in rr-keeshan-lost the port away (`.go xyz`, FALLBACK, DECISIONS 3). The accept, the follow,
  the fights, the walk back and the turn-in are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac:51`) | For One (Alliance) |
|---|---|---|---|
| Corporal Keeshan 349 (17874) | the subject, quest giver | 12, then 10 during the escort | friendly in both; gives 219 to the Alliance races only |
| Marshal Marris 382 (6720) | the quest's ender | 12 | friendly; Lakeshire is an Alliance town |
| Blackrock orcs 435, 4463, 615, 485 | the escort's enemies | 40 (monsters) | hostile, grey (19-25): they attack Keeshan, One joins those fights |

Lead faction: **One** (Alliance) for both cards, by the content: 219 has `RequiredRaces` 589 (Alliance only), Keeshan and Marris
are Stormwind, and the texts are in Common. Pali would do the same; One is the default Alliance lead. No card touches the Horde.

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| rr-keeshan-escort | `Missing-In-Action` | One | i2 / w2 | i3 / w1 | Setup; Accept; Cave; Outside; Home; Cleanup | W2, KE1-KE9, KE11, KE12, KE14 | about 13 min |
| rr-keeshan-lost | `Missing-In-Action` | One | i2 / w2 | i3 / w1 | Setup; Accept; Away; Back | W2, KE1-KE4, KE16, KE10 | about 2 min |

How each card tells the modes apart: W2 in Setup, `.npc aiinfo` with Keeshan selected, the class asserted as a premise and recorded
against the run's world. Nothing else switches on the mode; the expected results differ only where a D says so.

Expected:
- rr-keeshan-escort: green on C++. **Red on rows** today at Accept (KE1-KE3: no text 25, "Faction: 12.", "npcFlags: 2.") and at
  KE4 (no move); the later steps are "nelze posoudit" by their premise (Keeshan walking), not further reds. Green on rows after R1 +
  R2; after R1 alone, red at Cave only (KE11, KE12).
- rr-keeshan-lost: green on C++. **Red on rows** today at Accept; Away and Back "nelze posoudit" by their premise. Green after R1.

**Split across worlds:** yes. Each card is one file run on the C++ world and on the rows world; map 0 is per world, so the two runs
share nothing. **Within one world:** the two cards use the same Keeshan, so they run one after the other (rr-keeshan-lost first,
then rr-keeshan-escort once he is back, 30 s). **No cut into sub-cards:** an escort cannot start at a later point; rr-keeshan-escort
is one walk, and its long middle is the subject. The fail is cut out into its own short card.

### 5.1 Card spec

Build them with a generator `test-cases/Redridge-Mountains/rr_cards.py` that copies the helpers of `test-cases/Blasted-Lands/bl_cards.py`
and `test-cases/Maraudon/ma_cards.py` as they stand (the `.npc aiinfo` read waited for, `trtwatch` for the monster-say record, the
quest accept `trtaccept`, the quest log read, the `.gps` barrier, the marks and the clock `until`s, the follow).

Each card's `[card]`:
- `dungeon = "Redridge Mountains"`, `family = "rr"`, `suites = ["Redridge Mountains"]`, `covers =
  ["modules/mod-zone-redridge-mountains/"]`;
- `depends` = `core:modules/mod-zone-redridge-mountains/`, the rows update `rows:20261110170000` (the dated update of rr-rows), and `trt:crates/trt/`;
- `[setup] quests_absent = [219]`;
- a header comment naming the C++ run (i2 / w2), the rows run (i3 / w1), the world proof (W2) and the lead (One, Alliance: the
  quest's races and the NPCs' faction);
- `trash = "clear"` with the reason: one `.aoedamage` at Keeshan's spawn so the accept is out of combat; the orcs on the path are
  the escort's and stay.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, `.go creature 17874`, wait 8 s; `.aoedamage 5000 40`
  (the trash clear); `TargetByName('Corporal Keeshan')` (a frame late, then re-read); premises: he is alive, within 10 yd, his
  health full (the clear did not hit him), not in combat; `.npc info`: "npcFlags: 2." (he offers the quest; premise); `.npc aiinfo`,
  the class as the W2 premise; `ClearTarget()`; `.gm off`. `forbid_err` from Setup.
- **Played where a player can**: the accept by the quest dialog, the follow by `FollowUnit`, the fights by `AssistUnit` +
  `AttackTarget()`, the walk back by trt walk, the turn-in by Marris's dialog.
- **Every window hangs on a mark set by the act and ends inside its step.**
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors).

Per card (played by One, 4.1):
- **rr-keeshan-escort** (Keeshan 17874, Marris 6720). Lead faction: One (Alliance), because 219 is an Alliance-only quest from a
  Stormwind NPC; nothing of the Horde is judged.
  - Setup: as above.
  - Accept: `trtwatch()` armed; One opens Keeshan's dialog (target, interact) and accepts 219 (`trtaccept`), mark acc. Checks: text
    25 in the monster-say record within 3 s of acc (KE1); `.gm on`, `.npc info` at acc+3 with him selected: "Faction: 10." (KE2) and
    "npcFlags: 0." (KE3); `.gm off`; wire move of 349 within 6 s of acc (KE4; the premise of every later step). Then
    `FollowUnit('target')`.
  - Cave: One follows. `wait_for` wire `attack start by 349 on ` (within 120 s of acc), mark f; One does not attack for 10 s
    (he only follows). Checks: `start 21008 by 349` within 7 s of f (KE11, D6); `start 11972 by
    349` within 10 s of f (KE12, D6). Then, until Keeshan's wire move reaches WP26's spot: each time Keeshan has a victim,
    `AssistUnit('Corporal Keeshan')`, `AttackTarget()`; out of combat, `FollowUnit` again. Forbid "219 failed" in the quest log for
    the whole step (One stays within 100 yd).
  - Outside: the monster-say record holds text 26 within 360 s of acc (FALLBACK window, lab point 1), mark b (KE5, KE14); a shot at
    b+3 of him sitting; text 27 in b+14..b+20 (KE6); wire move of 349 after b+16.
  - Home: One keeps following and assisting. Text 29 within 600 s of b, mark h (KE7); the quest log's 219 complete by h+3 (KE7, D4);
    text 30 in h+3..h+7 (KE8); wire `gone 349` in h+7..h+12 (KE9).
  - Cleanup (not judged): One turns 219 in at Marris (dialog, the first reward), Q2.
- **rr-keeshan-lost** (Keeshan 17874). Lead faction: One (Alliance), the same reason.
  - Setup and Accept: as rr-keeshan-escort's (KE1-KE4 read the same way, mark acc).
  - Away (premise: Keeshan moving): at acc+4, `.gm on`, `.go xyz` to a point 150 yd from the spawn (FALLBACK, DECISIONS 3; a player's
    hearth or run out of the cave does the same), `.gm off`, mark l. Checks: the quest log's 219 failed (isComplete -1) in l..l+10
    (KE16, D5). Forbid 219 complete.
  - Back: One walks back to the spawn (trt walk, `.go creature 17874` impossible while he is gone; the spawn's xyz as the walk's
    goal, `.go xyz` FALLBACK if the walk fails), mark r. Checks: wire `seen 349` within 40 s of l (KE10: back 30 s after he went);
    `.npc info` with him selected: "Faction: 12." and "npcFlags: 2." (KE10). Cleanup (not judged): One abandons the failed 219.

## 6. Open checks (the lab, read-only)

Ten points (nine SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2, 3, 5 and 10 decide whether a world can run the cards.

1. The templates as each world has them (W2, 1.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `health_min`, `health_max`, `faction`, `npc_flags`, `unit_flags`, `rank`, `speed_walk`, `speed_run`, `ai_name`, `movement_type`, `equipment_id`, `spell_list_id`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (349, 382);
   ```
   Expected: as `w0510:2487`, `:2501` (sources list): 349 faction 12, `npc_flags` 2, `ai_name` '', `spell_list_id` 0, `flags_extra`
   1572864, `script_name` 'npc_corporal_keeshan'; 382 faction 12, no script.
2. The spawns, the addon and the shield (1.2, KE10):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (349, 382);
   SELECT * FROM `creature_addon` WHERE `guid` = 17874;
   SELECT * FROM `creature_equip_template` WHERE `entry` = 349;
   ```
   Expected: 17874 at -8756.77 -2187.12 139.975, respawn 30, wander 0; 6720 at -9284.03 -2298.16 67.58; no addon; 1897 / 2052.
3. The C++ path (KE4-KE9):
   ```sql
   SELECT COUNT(*), MIN(`pointid`), MAX(`pointid`), SUM(`waittime`) FROM `script_waypoint` WHERE `entry` = 349;
   SELECT `pointid`, `location_x`, `location_y`, `location_z`, `waittime`, `point_comment` FROM `script_waypoint` WHERE `entry` = 349 AND `waittime` > 0;
   ```
   Expected: 54, 1, 54, 24000; 26 (16000), 53 (4000), 54 (4000) at the spots of `swp:44`.
4. Nothing else moves or scripts him (D1-D6, 1.7):
   ```sql
   SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` = 349;
   SELECT COUNT(*) FROM `creature_movement` WHERE `id` = 17874;
   SELECT `id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` = 349;
   SELECT `id`, `command` FROM `quest_start_scripts` WHERE `id` = 219;
   SELECT `id`, `command`, `datalong` FROM `generic_scripts` WHERE `command` = 15 AND `datalong` IN (21008, 11972) AND `comments` LIKE '%Keeshan%';
   SELECT `condition_entry`, `type`, `value1`, `value2`, `flags` FROM `conditions` WHERE `condition_entry` IN (230121, 230126, 230130);
   ```
   Expected: 0, 0, none, none, none; 230121 = (62, flags 3), 230126 = (25, 2, 100), 230130 = (25, 1, 0) where the shared packages
   are applied (R1 reuses them), else none.
5. The quest and its givers (Q1-Q3, KE7):
   ```sql
   SELECT `entry`, `Title`, `Method`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `QuestFlags`, `SpecialFlags`, `PrevQuestId`, `LimitTime`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` = 219;
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` = 219;
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` = 219;
   ```
   Expected: as `w0507:1207` (589, flags 2, special flags 2, prev 0, limit 0, start script 0); 349 gives, 382 ends.
6. The texts (KE1, KE5-KE8):
   ```sql
   SELECT `entry`, `male_text`, `chat_type`, `language_id` FROM `broadcast_text` WHERE `entry` BETWEEN 25 AND 30;
   ```
   Expected: as `bt:49`, chat type 0, language 7.
7. The factions (KE2, 4.1):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask`, `enemy_faction1`, `friend_faction1` FROM `faction_template` WHERE `id` IN (10, 12, 40);
   ```
   Expected: 10 and 12 as `fac:51`; 40 hostile to the Alliance mask (the orcs fight Keeshan at faction 10).
8. The spells (KE11, KE12):
   ```sql
   SELECT `entry`, `name`, `castingTimeIndex`, `recoveryTime`, `rangeIndex`, `equippedItemClass`, `effect1`, `effectImplicitTargetA1` FROM `spell_template` WHERE `entry` IN (21008, 11972);
   ```
   Expected: as `spl:16615`, `spl:9463`; whether Shield Bash asks for a shield (`equippedItemClass` 4) and Keeshan's 2052 satisfies it.
9. The orcs of the cave (1.2, the trash clear):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `wander_distance` FROM `creature` WHERE `map` = 0 AND `id` IN (435, 437, 440, 485, 584, 615, 4463) AND `position_x` BETWEEN -8800 AND -8710 AND `position_y` BETWEEN -2230 AND -2145;
   ```
   Expected: the ten of the sources list within 40 yd of 17874.
10. Config and log (W1): in each world's last startup log the module line (`ldr:21` on a C++ world; `ldr:17` or none on a rows
   world) and any line naming the script or the path: `grep -n -E "mod-zone-redridge-mountains|npc_corporal_keeshan|script_waypoint"
   Server.log DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. The walk: Keeshan's walk speed on the wire, the time from acc to text 26 and from b to text 29, and the number of fights. The
   windows of Outside (360 s) and Home (600 s) are set from the path length (341 yd and 919 yd at about 2.5 yd/s) with the fights'
   margin; widen them from the first C++ run, and set the card's timeout (about 1100 s) the same way.
2. `.aoedamage 5000 40` at the spawn: which orcs it kills, that Keeshan is not hit (friendly), and whether any orc wanders in before
   the accept (the C++ start is refused in combat, RR2 item 3: the run would show text 25 and "Faction: 10." with no move).
3. The first fight: Keeshan's victim must live at least 10 s while One holds (an orc of 1000+ hp against his 111-143 per 2 s). If
   the anchor fight is short, record it; the checks of KE11 / KE12 move to the first fight that lasts.
4. The wire form of Keeshan's casts (`start 21008 by 349`, `start 11972 by 349`); whether Shield Bash needs a casting victim to be
   cast at all (the orcs' Summoners cast).
5. The monster-say record: the five texts in Common, as One (Human) hears them; whether text 29, said with no target, shows the same.
6. The quest log's states: complete (isComplete 1) after WP53, failed (isComplete -1) after the lost check.
7. `.npc aiinfo`'s class string per world (namespace `mod_zone_redridge_mountains`, MSVC `struct ` prefix) and the EscortAI line
   ("EscortAI. Player ... State=0x...") the C++ prints: set the expect from the first runs.
8. The lost check's delay: the port at l, the fail within 5 s on C++ (the check's timer) unless Keeshan is in combat (the check
   waits); record the delay. The respawn: `seen 349` about 30 s after he went.
9. Wandering orcs and anything else that comes in: record every `attack start by <entry> on player` that is not One's own fight.

## 8. Coverage check (Opus, 2026-11-10)

Independent inventory of the module (1 name, 2 hooks, 159 + 22 lines of C++, the README and the conf) against the world rows on
fork/1181dev 016b1e47a and the escort base.

### 8.1 Every row to its card

Read by a card: W2, KE1, KE2, KE3, KE4 (both); KE5-KE9, KE11, KE12, KE14 (rr-keeshan-escort); KE10, KE16 (rr-keeshan-lost).

No card: M: W1 (log read, 6.10); E: Q1, Q2, Q3; U: W3, KE13, KE15, KE17, KE18, KE19.

### 8.2 Module defects (the RR2 list) and rows defects

RR2 is a fix on a branch off fork/1181dev 016b1e47a (`fix/rr2`). Items 1, 2 and 4 change no behaviour a card reads; item 3 is a
gameplay note that needs a decision before any change (A16: the C++ is the reference until proven wrong).

1. **Doc.** `rr:33-35`, `rr:37`: the comment `npc_corporal_leehsan` and the enum `CorporalLeehsanData` misspell Keeshan. Fix: the
   name.
2. **Doc.** `readme:13-15`: "the core gives the creatures their `ai_name`". Keeshan's `ai_name` is '' (`AggressorAI`) and nothing
   else scripts 219, so an unloaded module leaves quest 219 impossible. Fix: say so, and name R1 / R2 once they exist.
3. **Low.** `rr:134-145`: the hook says text 25 and sets faction 10 before `Start`, which refuses while Keeshan is in combat
   (`ScriptedEscortAI.cpp:470-474`; an orc of the cave walks in). The player then holds 219 with no escort; Keeshan keeps his quest
   flag and faction 10 until his respawn; only abandoning and taking 219 again helps. Fix: check `IsInCombat()` first (and refuse
   the text), or start the escort when the fight ends. Proven from the code; whether to change it is DECISIONS 5.
4. **Trivial.** `rr:103-126`: `UpdateEscortAI` overrides the base and does not call it (`ScriptedEscortAI.cpp:351-369`), so the
   base's pull of the nearest hostile onto a passive escortee and the spell list never run. No effect for Keeshan (the orcs are
   aggressive, `spell_list_id` 0). Fix: none needed; a comment.
5. **Low, group only (found by the rr-rows GO, 2026-11-10).** The credit at point 53 (`GroupEventHappens`) completes 219 for
   the group; `ScriptedEscortAI.cpp:231-232` then fails the escort for a group whose players no longer hold the quest
   incomplete, so Keeshan resets before point 54 and text 30 can be lost. Solo is clean (the cards play solo). Fix: give the
   credit after text 30, or keep the escort alive once the quest is complete. The rows copy the C++ order, so they share it
   until the module changes (A16).

Data note, no defect: text 28 is never said (1.5).

Rows defects: **2**, both in one rows wip package `rr-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). The
ids come from a free block noted in the update's header; every id stays at or below 16777215 (`generic_scripts.id` /
`condition_entry` are mediumint). Each update is idempotent with an undo (a restore file). Described here in prose; the SQL is the
wip step's. The model is `sql/d6/maraudon_celebras_as_rows.sql` (an escort started by a quest accept: `quest_start_scripts` 7046,
a map event, `creature_movement_template`, waypoint events).

- **R1 (high): the escort has no rows** (D1-D5; D7, D8 per their decisions). The package:
  1. Keeshan 349 gets `ai_name` 'EventAI' (inert on a C++ world, 1.7).
  2. Quest 219 gets `StartScript` 219. Its `quest_start_scripts` 219: first, end the script on the shared 230121 ("the C++ runs",
     as 7046's priority 0) and if the escort's map event already runs; then text 25 to the player; faction 10 with the restore at
     respawn (SET_FACTION 22); npc flags: remove the quest giver flag (MODIFY_FLAGS 4); START_MAP_EVENT 61 for the escort (no time
     limit, as `LimitTime` is 0) with a failure condition "Keeshan dead, or the starter dead or beyond 100 yd" (CONDITION_ESCORT 25,
     an OR (condition type -2) of 230130 and 230126, as Feralas 777433 ORs 230126 with a second condition) and a failure script; START_WAYPOINTS 60 on his own
     `creature_movement_template`, walking, 2.5 s initial delay.
  3. `creature_movement_template` 349: the 54 points of `swp:44` copied, waits 16000 at 26, 4000 at 53 and 54.
  4. The points' events (EventAI WAYPOINT_REACHED under the map event, as Celebras's 1371601-1371614): WP26: sit (STAND_STATE 28),
     text 26 to the player; 16 s later (the C++ says it when he leaves 26): text 27, stand. WP53: text 29 (no target),
     QUEST_EXPLORED 7 for 219 with `datalong3` 2 (`GroupEventHappens`, the C++'s group credit, KE7); 4 s later text 30 to the player.
     WP54 + 4 s: the quest giver flag back, the map event ended in success, he disappears (back after his 30 s respawn, the faction
     restored, KE10).
  5. The failure script: FAIL_QUEST 70 for 219 (`GroupEventFailHappens`, the group as the C++), the quest giver flag back, he
     disappears (the C++ `ResetEscort` puts him home first; a despawn and respawn at the spawn give the same).
  6. Wip checks: whether `CreatureEventAI` assists its player as `AssistPlayerInCombat` does (D8; if not, an event that attacks
     the player's attacker within 40 yd while the map event runs); whether the waypoint movement resumes from the combat start point
     after a fight (KE14).
  - Not copied: the in-combat pause of the lost check (D7, DECISIONS 2), the group-wide "all lost" rule (D7), text 28 (1.5).
- **R2 (medium): his fight has no spells** (D6). In the same package: two in-combat timer events on 349: Mocking Blow 21008 on the
  victim first at 5 s, then every 5 s; Shield Bash 11972 on the victim first at 8 s, then every 8 s (the timers start again at each
  combat, KE13). They run whether or not he escorts, as the C++ (`UpdateEscortAI` runs always).
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI`; rr-keeshan-escort and rr-keeshan-lost turn green with the same
  windows.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | KE1 on no text 25 (rows today); KE2 / KE3 on "Faction: 12." / "npcFlags: 2." (rows today); KE4 on no move; KE5-KE8 on a missing text; KE7 on a quest not complete (rows today: never); KE9 on no `gone`; KE11 / KE12 on no cast (rows until R2); KE16 on a quest not failed; KE10 on no respawn or the wrong faction / flags |
| 2. GM-set vs played | (the character: 4.1) played: the accept, the follow, the fights, the walk back, the turn-in; GM-set: the hop, god mode, the trash clear, the reads, the port away in rr-keeshan-lost (FALLBACK, DECISIONS 3) |
| 3. places a player cannot reach | none: the cave and the valley are open; the hop replaces a ride to the cave |
| 4. which world | `.npc aiinfo` class of Keeshan (W2) in each card's Setup |
| 5. shortcut kills | none judged: the orcs on the path die to One's and Keeshan's hits; the Setup's `.aoedamage` only clears the accept spot |
| 6. anchored windows | `acc`, `f` (the wire's attack line), `b`, `h`, `l`, `r`, each set by the act and inside its step |
| 7. scaled | none (the full walk is played, DECISIONS 1) |
| 8. what the card does not see | the E and U rows (section 3); his sitting (a shot); RR2 items 1-4 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ (a "Script not found" line on a rows world is the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-redridge-mountains/`, `rows:20261110170000`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, one trash clear at the accept spot, `.god on`, the W2 read; the quest by its own dialog |
| 12. the lead's faction | One (Alliance): 219 is Alliance only, Keeshan and Marris are Stormwind (4.1) |

## DECISIONS (taken 2026-11-10 by trt: every default below)

Taken: 1 one long escort card, no scaling; 2 the rows' lost check on the starter alone, in combat too (D7 stays open, recorded); 3
the port away in rr-keeshan-lost by `.go xyz` (FALLBACK, recorded); 4 text 28 not added; 5 RR2 item 3 stays a note; 6 one rows
package R1 + R2.

1. The escort card's length (about 13 min).
   - Default: one card plays the whole walk at full speed; the long windows come from lab point 1.
   - Alternative: a lab-only scaled walk speed for Keeshan (A39 scaled-constant testing), with the full speed proven once.
2. The lost check's shape on rows (D7).
   - Default: the map event's failure condition on the starter alone, evaluated in combat too, as the Celebras and Belnistrasz
     packages; the group case is a U row (KE19), and D7 stays open with no card.
   - Alternative: a new core condition "every online group member of the starter dead or beyond N yd" and an out-of-combat gate.
3. The way away in rr-keeshan-lost.
   - Default: `.go xyz` 150 yd off at acc+4 (as fe-shay-lost), recorded; deterministic, before Keeshan reaches the first orc.
   - Alternative: One runs ahead out of the cave (played); Keeshan then fights the cave's orcs alone, the check waits for each fight
     and he may die (a fail by KE17 instead of KE16).
4. Text 28.
   - Default: not said on either world (the C++ is the reference, A16).
   - Alternative: add it to the module and the rows at a waypoint near Lakeshire.
5. RR2 item 3 (the accept in combat).
   - Default: a note; the cards keep the accept out of combat with the Setup's clear.
   - Alternative: fix the module (check combat first) and copy it to the rows (the start script ends while he is in combat).
6. The rows wip shape.
   - Default: one package `rr-rows` with R1 and R2.
   - Alternative: R1 first (the quest works), R2 later; rr-keeshan-escort would stay red at Cave on rows until R2.

## Counts

25 mechanic rows: M 16, E 3, U 6. 15 of the 16 M are read by a card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (16) | W1, W2, KE1, KE2, KE3, KE4, KE5, KE6, KE7, KE8, KE9, KE10, KE11, KE12, KE14, KE16 |
| E (3) | Q1, Q2, Q3 |
| U (6) | W3, KE13, KE15, KE17, KE18, KE19 |

D: 10:

| Class | Count | D |
|---|---|---|
| open | 2 | D7, D8 |
| module wrong | 0 | |
| rows wrong | 6 | D1, D2, D3, D4, D5, D6 |
| accepted | 0 | |
| equal on both | 2 | D9, D10 |

RR2: 4 items: low 1 (item 3), trivial 1 (item 4), doc 2 (items 1, 2). Rows defects: 2 (R1 high, R2 medium). Rows wip: **needed**
(R1 + R2, one package `rr-rows`).

Old cards: none touch the module (the hits are other ids; section 2).

Open checks: 10 (6.1-6.10).

New cards: 2, both led by One (Alliance):

| Folder | Cards |
|---|---|
| `Missing-In-Action` | rr-keeshan-escort, rr-keeshan-lost |
