# Duskwood (map 0, zone 10): the audit sheet

Opus 5.5, 2026-11-15 (the coverage check of the zone module). Same structure as `test-cases/Westfall/SHEET.md`,
`test-cases/Loch-Modan/SHEET.md`, `test-cases/Silverpine-Forest/SHEET.md`, `test-cases/Thunder-Bluff/SHEET.md`,
`test-cases/Wetlands/SHEET.md` and `test-cases/Alahthalas/SHEET.md`. The escort lessons are those of Searing Gorge and Westfall,
and the review lessons those of `test-cases/Loch-Modan/REVIEW-cards.md` and `test-cases/Thunder-Bluff/REVIEW-cards.md`. The
owner’s rule of 2026-11-02 applies: a zone is done like a dungeon, by its module and not by the flat cards. Measure the C++
first, then make the rows identical. Rows that differ from the C++ are a rows defect unless the C++ is proven wrong. Row ids
(TC4, ST12 ...) are quoted in the cards to be generated. D-numbers are the parity differences of section 1.8.

It covers the whole module `modules/mod-zone-duskwood`: **seven registered names** (`dw:754-793`), none of them dead code:
- `at_twilight_grove`: area trigger 4017 (`dw:34-66`). A living player who walks in with "The Nightmare's Corruption" (8735)
  incomplete gets a Twilight Corrupter 15625 at a fixed spot in Twilight Grove, unless one is already within 350 yd. He also
  gets the whisper "Come, <name>. See what the Nightmare brings...", on every entry. The hook always returns false.
- `npc_twilight_corrupter` (`dw:68-197`): the level 63 boss's fight. It has an aggro text, Soul Corruption, and Creature of
  Nightmare on a random player with his threat put back afterwards. It also has a once-a-second "swallow the soul of a dead
  player" emote with Swell of Souls, which can never fire (item 1).
- `npc_lord_ello_ebonlocke` (`dw:352-401`, `dw:702-752`), Lord Ello Ebonlocke 263, with an AI and a quest reward hook. The
  turn-in of "Translation to Ello" (252) summons Stitches 412 at the old hermit's shack, if Stitches is not alive and summoning
  is allowed (3 s after Ello's reset, 10 min after Stitches' death). He then starts Stitches' walk. The hook returns false only
  when Stitches came, so only then does the core run the quest's end script (the rows' Watcher Cutford dialog).
- `npc_stitches` (`dw:454-691`), an `npc_escortAI` with no player. It walks the 66 points of `script_waypoint` 412 (2441 yd)
  from the shack to the middle of Darkshire. It yells to the zone at points 10, 29 and 61 and makes the Town Crier yell to the
  zone at points 30, 35 and 61. It summons the Night Watch on its way: Hutchins and Blomberg at 31, Cutford at 34, Selkin's
  group of four at 39, Sarys and Corwin at 61. It casts Aura of Rot every 3 s. At point 65 it stops and wanders. When it kills
  Selkin the crier yells 91. At its death the crier yells 93, the living watchers vanish and Ello's 10 min count starts.
- `watcher_blomberg` (`dw:204-271`): Blomberg 1000 runs, says 66163 3 s after his summon, and sends Watcher Dodds 888 and
  Watcher Paige 499 to the camp.
- `watcher_selkin` (`dw:273-295`), an `npc_escortAI`. Selkin 1100 runs his own 25-point `script_waypoint` path. Its point
  hook is empty.
- `commander_felstrom` (`dw:297-346`): Commander Felstrom 771 casts Felstrom Resurrection 3488 (it kills him and summons a
  copy) once, triggered, at or below 10 % health. His own body then gives no loot.

With them, the base data those hooks lean on:
- the templates, the spawns of Ello, the crier, Dodds, Paige and Felstrom;
- the two paths and the area trigger;
- quests 252 and 8735, and the end script of 252 (Cutford's dialog);
- the EventAI rows of 263, 771, 888 and 15625 (the last dormant today);
- spell list 4120, the loot of 15625;
- factions 93, 56, 53, 12, 21 and 14;
- the escort base `ScriptedEscortAI.cpp` at 95b2bf9c4 (the `IsCurrentQuest` group test), the same as on fork/1181dev.

**Count:**
- **Mechanic rows:** 60 (M 34, E 12, U 14). 33 of the M are read by a new card; W1 is a log read for the lab.
- **Cards:** 3 new (`dw-` prefix, none exist): dw-corrupter, dw-stitches and dw-felstrom. No old card covers the module
  (section 2).
- **Rows today** (fork/1181dev **639ae9371**, the base world and every dated update):
  - Stitches, Blomberg, Selkin and the Corrupter have `ai_name` ''.
  - Ello has 'EventAI' (one random say).
  - Area trigger 4017 has no `areatrigger_generic_script`, and nothing in `sql/d6` or `sql/wip_updates` names Duskwood, 412,
    15625 or 4017.
- **On a rows world:**
  - the trigger is silent, so the Corrupter never comes. Fragment 21149 drops only from him, so **8735 can never be
    completed**, and with it the Brood of Nozdormu step of the Nightmare chain;
  - the turn-in of 252 brings no Stitches. It runs Cutford's dialog every time, where the C++ runs it only with Stitches;
  - Felstrom's resurrection has a cast time, and his first body can be looted.
- **A rows wip package is needed:** R1 (section 8.3), free ids **5500201-5500299**, the block for Duskwood. It has map events
  5500280 and 5500281, an area trigger script for 4017, and the end script of 252 under its own id.
- **D:** 16 (module wrong 1, rows wrong 8, open 2, equal on both 5; D10 corrected to equal by the rows review).
- **Module defects:** 10 items (medium 1, low 5, trivial 3, doc 1).
- **Rows defects:** 3 (RD1 high: 8735 cannot be completed; RD2 medium: no Stitches event; RD3 low: Felstrom).
- **Lead faction (4.1):**
  - dw-stitches: **One**. Quest 252 is Alliance only (`RequiredRaces` 589), and Ello and the Night Watch are Alliance NPCs.
  - dw-felstrom: **One**. The Commander is a hostile monster in an Alliance zone.
  - dw-corrupter: **One with Pali**. Quest 8735 is neutral, so One by default. Pali is there so that Creature of Nightmare has a
    second player to charm and the threat put back can be watched.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions are in
section 7.

Sources:

- **C++** = `modules/mod-zone-duskwood/` on fork/1181dev **639ae9371** (the module's last commit **bfc12d0a1**, 2026-11-10),
  read by `git show`. The first reads were at 56e2da452; between the two only Gnomeregan's SQL changed. This worktree is
  tc/dw-sheet off fork tc/cards-new-way 78063aecd. 795 + 23 lines of C++, the README and the conf:
  - `dw` = `src/duskwood.cpp` (795):
    - The Corrupter's enum (`dw:23-32`): `SPELL_SOUL_CORRUPTION` 25805, `SPELL_CREATURE_OF_NIGHTMARE` 25806,
      `SPELL_SWELL_OF_SOULS` 21307, `NPC_TWILIGHT_CORRUPTER` 15625, `QUEST_NIGHTMARE_CORRUPTION` 8735.
    - `Handle_NightmareCorruption` (`dw:34-60`):
      - it returns at once if the player is dead or 8735 is not `QUEST_STATUS_INCOMPLETE` (`dw:36-39`);
      - `FindNearestCreature(15625, 350)` from the player (`dw:41`);
      - if none: `SummonCreature(15625, -10335.9, -489.051, 50.6233, 2.59373, TEMPSUMMON_DEAD_DESPAWN, 0)`, not active
        (`dw:43-53`), with an error log if it fails;
      - then `MonsterWhisper("Come, %s. See what the Nightmare brings...", player)` (`dw:56-59`), on every call.
    - `AreaTrigger_at_twilight_grove` (`dw:62-66`) calls it and returns false.
    - `npc_twilight_corrupterAI` (`dw:73-197`):
      - `Reset` (`dw:88-99`): Soul Corruption first at 6-18 s, Creature of Nightmare (CoN) first at 10-20 s, the check timer 1 s,
        the stored guid and threat 0, `bEngaged` false, 40 guid slots cleared.
      - `Aggro` (`dw:101-108`): text 11269 once per reset.
      - `FillPlayerList` (`dw:110-125`): for each player in the threat list, the inner loop writes him into **every** empty
        slot (no `break`), so the first player fills all 40 and the rest are never listed (item 1).
      - `UpdateAI` (`dw:127-196`):
        - it needs a victim (`dw:129`);
        - Soul Corruption on self, again after 20-30 s when cast (`dw:131-137`);
        - the CoN restore (`dw:139-157`): when the stored player no longer has the aura, his threat is cut by 100 % and the
          stored value added back;
        - CoN on a random attacker if he is a player (`dw:159-171`): the guid and his threat are stored before the cast, and
          35-40 s is set only on `CAST_OK` (item 6);
        - every 1 s (`dw:173-193`), for each slot whose player is dead: the hard-coded emote "Twilight Corrupter squeezes the last
          bit of life out of %s and swallows their soul.", Swell of Souls triggered on self, the slot cleared;
        - melee (`dw:195`).
    - `npc_watcher_blombergAI` (`dw:204-271`; `NPC_WATCHER_DODDS` 888, `NPC_WATCHER_PAIGE` 499):
      - `Reset` sets run (`SetWalk(false)`);
      - `ResetCreature`: not engaged, the say timer 3000;
      - `UpdateAI`, 3 s after the summon, once: `MonsterSay(66163)`. Dodds within 200 yd gets `MovePoint(-10903.04, -377.54,
        40.07)`, Paige gets `MovePoint(-10906.22, -375.96, 39.96)`, and only now are their guids stored (`dw:240-258`).
    - `npc_watcher_selkinAI : npc_escortAI` (`dw:273-295`): `Reset` sets run; `WaypointReached` is empty.
    - `npc_commander_felstromAI` (`dw:297-346`):
      - `Reset` (`dw:307-312`): the timer 1500, `b_suicide` false, `ForceValuesUpdateAtIndex(UNIT_DYNAMIC_FLAGS)`;
      - `JustDied` (`dw:314-318`): `if (Killer->GetEntry() == 771) SetLootRecipient(nullptr)`, with no null check (item 7);
      - `UpdateAI` (`dw:320-342`): with a victim, after the 1.5 s timer, at or below 10 % health, cast 3488 on self, triggered,
        once per AI; then melee.
    - `elloEbonlockeAI` (`dw:352-401`; `NPC_STITCHES` 412, `QUEST_TRANSLATION_TO_ELO` 252):
      - `Reset` is empty; `ResetCreature`: `m_bCanSummon` false, the timer 3000;
      - `StitchesDied` (`dw:378-382`): the timer 10 min, the guid cleared;
      - `UpdateAI` (`dw:389-399`): only with no guid and no permission does the count run, and then it allows the summon; then
        `ScriptedAI::UpdateAI` (melee only).
    - `StitchesData` (`dw:407-430`):
      - the watchers: Corwin 1204, Sarys 1203, Town Crier 468, Hutchins 1001, Blomberg 1000, Cutford 1436, Merant 1098, Gelwin
        1099, Selkin 1100, Thayer 1101;
      - the yells: Stitches 277 and 278, crier 89-93, Cutford 276;
      - `SPELL_AURA_OF_ROT` 3106.
    - `WatchmanCoords` (`dw:438-452`):

      | Slot | Watcher | Position |
      |---|---|---|
      | 0 | Hutchins | (-10912.09, -394.11, 41.11) |
      | 1 | Blomberg | (-10909.53, -397.48, 41.14) |
      | 2 | Cutford | (-10910.27, -519.03, 52.99) |
      | 3 | Selkin | (-10618.22, -1185.36, 28.58) |
      | 4-6 | Gelwin, Merant, Thayer | around Selkin |
      | 7 | Sarys | (-10574.31, -1179.06, 28.03) |
      | 8 | Corwin | (-10575.13, -1170.07, 28.25) |

    - `npc_stitchesAI : npc_escortAI` (`dw:454-691`):
      - `Reset`: the Aura of Rot timer 0, the launch timer 10000, the launch check false.
      - `JustDied` (`dw:474-493`):
        - the crier yells 93 to the zone if alive;
        - `DespawnWatcher` (`DisappearAndDie` on every living listed watcher);
        - Dodds and Paige get `MoveTargetedHome`, by guids that are always empty (item 3);
        - Ello's `StitchesDied`.
      - `AttackStart` (`dw:495-507`): a player beyond 50 yd is ignored, and so is a hardcore player not in combat.
      - `KilledUnit` (`dw:509-517`): if Selkin is killed, the crier yells 91 to the zone.
      - `SummonWatchman` (`dw:531-538`): `TEMPSUMMON_DEAD_DESPAWN`, delay 10000 (not read by that type), active.
      - `AddToFormation` (`dw:540-547`): `JoinCreatureGroup` behind Selkin at 4 yd, with move, aggro and evade together.
      - `JustSummoned` (`dw:549-589`), each summon listed:
        - Hutchins runs to (-10905.52, -374.1, 39.88), and that becomes his home and combat start;
        - Blomberg runs to (-10902.21, -375.49, 40.00), the same, and his Dodds and Paige guids are copied, still empty
          (`dw:567-571`);
        - Cutford, beyond 40 yd 2D of Stitches, runs to (-10904.63, -425.09, 42.19), his home; else he attacks Stitches. He
          yells 276 (a normal yell);
        - Selkin: `Start(true)` (run, no player).
      - `SummonedCreatureJustDied`: the guid is unlisted.
      - `WaypointReached` (`dw:596-651`):

        | Point | What happens |
        |---|---|
        | 10 | yell 277 to the zone |
        | 29 | yell 277 to the zone |
        | 30 | the crier yells 89 to the zone |
        | 31 | Hutchins and Blomberg summoned |
        | 34 | Cutford summoned |
        | 35 | the crier yells 90 to the zone |
        | 39 | Selkin summoned and running, Gelwin, Merant and Thayer summoned in his formation |
        | 61 | yell 277 to the zone, Sarys and Corwin summoned, the crier yells 92 to the zone |
        | 65 | `SetHomePosition(here, 1.64)`, `Stop()`, `MoveRandom()` |

      - `Aggro` (`dw:653-657`): yell 278 one time in four.
      - `UpdateEscortAI` (`dw:659-690`):
        - an emergency `Start()` at 10 s if not escorting, with "[Duskwood.Stitches] Emergency launch.";
        - with a victim, Aura of Rot on it when the timer is due, 3000 after `CAST_OK`;
        - melee only in the `else` branch (item 2);
        - it replaces the base `UpdateEscortAI` (`esc:355-373`), so spell list 4120 is never read on C++.
    - `SummonStitches` (`dw:702-718`):
      - false if the stored guid finds a creature, or if summoning is not allowed;
      - else `SummonCreature(412, -10277.63, 54.27, 42.2, 4.22, TEMPSUMMON_DEAD_DESPAWN, 0, true)` (active), then
        `SetObjectScale(2.0)` and `LaunchStitches`.
    - `LaunchStitches` (`dw:720-731`): the crier within 400 yd of Ello and Ello's guid are passed on, then `Start()` (walk, no
      player). If the AI cast fails: "[Duskwood.Stitches] Failed to cast AI.".
    - `QuestRewarded_npc_lord_ello_ebonlocke` (`dw:743-752`): for 252 it returns `!SummonStitches()`; else false.
    - `AddSC_duskwood` (`dw:754-793`) registers:
      - `commander_felstrom` (GetAI);
      - `watcher_selkin` (GetAI);
      - `watcher_blomberg` (GetAI);
      - `npc_stitches` (GetAI);
      - `npc_lord_ello_ebonlocke` (GetAI, pQuestRewardedNPC);
      - `at_twilight_grove` (pAreaTrigger);
      - `npc_twilight_corrupter` (GetAI).
  - `ldr` = `src/mod_zone_duskwood_loader.cpp` (23): it reads `mod-zone-duskwood.Enable` (default true). It logs either
    "[mod-zone-duskwood] disabled by mod-zone-duskwood.Enable -- no script registered", or `AddSC_duskwood()` and "[mod-zone-duskwood]
    Duskwood's scripts registered from the module".
  - `conf` = `conf/mod-zone-duskwood.conf.dist`: `mod-zone-duskwood.Enable = 1`.
  - `readme` = `README.md`: taken from `src/scripts/world/duskwood.cpp`. It says "the core gives the creatures their `ai_name`"
    when the module is off. For 412, 1000, 1100 and 15625 that `ai_name` is '' (item 9).
- **Core** at fork/1181dev 639ae9371, read by `git show`:
  - `esc` = `ScriptedEscortAI.cpp`. It is the same at 95b2bf9c4 (core batch 2, the `IsCurrentQuest` test) and on 1181dev.
    - `:17-18` the 100 yd lost distance and the 40 yd assist;
    - `:30` the first move 2500 ms after the start;
    - `:136-166` `MoveInLineOfSight`: while escorting, any hostile in his attack radius and in sight is attacked;
    - `:168-180` the base `JustDied`: it returns if not escorting or there is no player;
    - `:216-247` `IsPlayerOrGroupDeadOrAway`: the group's online members, each lost when dead, beyond 100 yd, or without the
      escort quest in the log (`:236`, the 95b2bf9c4 test). **With no player it returns false (`:246`).**
    - `:249-334` `UpdateAI`:
      - the waypoint clock only out of combat (`:252`);
      - the end of the path (`:257-287`): with no loop, `ResetCreature`, the quest giver flag, `DisappearAndDie`, and a respawn
        only if instant;
      - the lost check every 5 s (`:311-331`), only with a player guid.
    - `:336-353` `ResetEscort`: it now teleports to the respawn Z. The X-as-Z defect was fixed by 04b0c6e94 (2026-11-02), an
      ancestor of 1181dev. Neither escort here reaches it: no player, so no lost check, and Stitches calls `Stop()`.
    - `:355-373` the base `UpdateEscortAI` (spell list, melee);
    - `:472-534` `Start` (refused in combat `:474`, refused when already escorting `:480`, run or walk `:526`);
    - `:536-543` `Stop`;
    - `:557-562` `GetAIInformation`.
  - `Player.cpp:15324-15338` the reward: the hook first, then `if (!handled && GetQuestCompleteScript())` the end script, with the
    ender as source and the player as target. `Player.cpp:14718` `CanAddQuest` and `:15045` `GiveQuestSourceItemIfNeed`
    (`.quest add 252` gives the letter 1656).
  - `ScriptMgr.cpp`:
    - `:5136-5156` `OnQuestRewarded`: a registered `pQuestRewardedNPC` decides `handled`;
    - `:5310-5325` `OnAreaTrigger`;
    - `:4075-4089` `StartAreaTriggerGenericScripts`: flags 0x1 alive only and 0x2 not a GM; the row's condition is read on the
      player.
  - `MiscHandler.cpp:770-804` `HandleAreaTriggerOpcode`:
    - the point must be inside the trigger with a 5 yd slop (`:793`);
    - the C++ hook first (`:799`, and on true it returns);
    - then the generic scripts (`:804`);
    - **no GM test before either** (item 5).
  - `Unit.cpp:1355`: at a kill the victim's `GetHostileRefManager().deleteReferences()`, so a dead player is in no threat list.
    `Unit.cpp:7954-7967` `SetDeathState` also stops combat.
  - `TemporarySummon.cpp:92-100`: `TEMPSUMMON_DEAD_DESPAWN` unsummons once the corpse is gone (not at death).
  - `Commands.cpp`:
    - `:2954-2984` `.aoedamage <dmg> <range>` (default 1000, 10 yd): direct damage from the player to every valid attack target
      in range, so a friendly watcher is untouched;
    - `:4110-4150` `.quest add` (`CanAddQuest`, `AddQuest`, `CompleteQuest` when complete);
    - `:4276` `.quest status`.
  - `Conditions.h`: 9 QUESTTAKEN, 36 MAP_EVENT_ACTIVE, 62 SCRIPT_LOADED (on a Creature or GameObject target).
  - `ScriptMgr.h`: TALK `chatType` / `speakerEntry` / `simulateEntry` (`:1325-1333`), TEMP_SUMMON_CREATURE fields
    (`:1400-1411`), THREAT_STORE 98, SET_LOOT_BLOCK 110 (cleared at the EventAI reset, death included), SET_SCALE 125,
    START_WAYPOINTS 60, START_MAP_EVENT 61, JOIN_CREATURE_GROUP 78, SET_HOME_POSITION 34.
- **Rows** (`sql/base/tw_world_*.sql` and `sql/database_updates/world/*.sql` at 639ae9371, read as files):
  - `w0510` = `20260510092659_world.sql`. It drops and rebuilds `creature_template`, and no later update touches these
    entries:

    | Entry | Name | Level | HP | Faction | Other |
    |---|---|---|---|---|---|
    | 263 | Lord Ello Ebonlocke | 30 | 1102 | 12 | npc_flags 2, 'EventAI', 'npc_lord_ello_ebonlocke' |
    | 412 | Stitches | 35, elite (rank 1) | 14516 | 93 | damage 351-418, attack 3000 ms, walk 1.0, detection 20, spell list 4120, loot 412, `ai_name` '', 'npc_stitches' |
    | 468 | Town Crier | 35 | 1476 | 12 | |
    | 499 | Watcher Paige | 29 | 1153 | 56 | npc_flags 2 |
    | 888 | Watcher Dodds | 29 | 1153 | 53 | 'EventAI' |
    | 771 | Commander Felstrom | 32, rank 2 | 1382 | 21 | npc_flags 2, walk 0.89, 'EventAI', 'commander_felstrom' |
    | 1000 | Watcher Blomberg | 20 | 575 | 56 | '', 'watcher_blomberg' |
    | 1100 | Watcher Selkin | 20 | 575 | 56 | '', 'watcher_selkin' |
    | 1001, 1098, 1099, 1101 | Hutchins, Merant, Gelwin, Thayer | 20 | 575 | 56 | no script |
    | 1203 | Watcher Sarys | 35 | 4354 | 56 | |
    | 1204 | Watcher Corwin | 38 | 5172 | 56 | |
    | 1436 | Watcher Cutford | 37 | 1827 | 56 | |
    | 15625 | Twilight Corrupter | 63, boss (rank 3) | 1000616 | 14 | damage 2000-2100, `flags_extra` 32768, loot 15625, `ai_name` '', 'npc_twilight_corrupter' |

  - `cre` = `tw_world_creature.sql:57`, with no update for these entries:

    | Guid | Who | Position | Respawn | Other |
    |---|---|---|---|---|
    | 4186 | Ello 263 | (-10552.2, -1108.79, 31.51) | 30 s | |
    | 4185 | Town Crier 468 | (-10558.5, -1190.47, 28.16) | 300 s | wander 20 |
    | 5937 | Dodds 888 | (-10923.2, -384.93, 39.43) | 30 s | |
    | 5938 | Paige 499 | (-10934.5, -381.81, 40.20) | 300 s | |
    | 5126 | Felstrom 771 | (-10398.8, 347.0, 24.48) | 27000 s (7.5 h) | |

    **No spawn of 412, 1000, 1001, 1098-1101, 1203, 1204, 1436 or 15625.**
  - `swp` = `tw_world_script_waypoint.sql:44`. No `script_escort_data` for 412 or 1100, and no `creature_movement_template`
    for 412, 1100 or 15625.
    - 412 has points 0-65. Point 0 (-10277.6, 54.27, 42.2) waits 5000; point 65 is (-10560.3, -1187.79, 28.08). That is 2441 yd,
      about 976 s at 2.5 yd/s.
    - 412's cumulative yards: point 10 at 379, 29 at 1084, 30 at 1160, 31 at 1217, 34 at 1380, 35 at 1430, 39 at 1581, 48 at
      1889, 61 at 2336, 64 at 2423, 65 at 2441.
    - 1100 has points 0-24, 994 yd, from (-10618.2, -1185.35) to the camp (-10907.2, -374.86). Point 13 (-10828.9, -821.05),
      494 yd in, waits 300000. Point 13 is 7.7 yd from Stitches' point 48.
    - Distances:
      - Hutchins and Blomberg's run ends are Stitches' point 34 (4 yd);
      - Cutford's run end is point 35 (1.7 yd); he is summoned 145.7 yd from point 34, so he runs;
      - Selkin's spot is point 62 (2.8 yd), 689 yd from point 39;
      - Sarys is 85.7 yd from point 61;
      - point 65 is 3.2 yd from the crier's spawn and 79 yd from Ello;
      - Ello is 1195 yd from the shack, and the crier is 82 yd from Ello (inside the 400);
      - Dodds is 18.6 yd and Paige 29.5 yd from their move points.
  - `w0507` = `20260507165648_world.sql:866`:
    - 252 "Translation to Ello": Method 2, zone 10, `MinLevel` 20, `QuestLevel` 30, `RequiredRaces` 589 (Alliance), prev 401,
      `SrcItemId` 1656 = `ReqItemId1` 1656 x1, reward item 3248, StartScript 252, CompleteScript 252.
    - 8735 "The Nightmare's Corruption": Method 2, zone 493 (Moonglade), level 60, `RequiredRaces` 0 (neutral),
      `RequiredMinRepFaction` 910, prev 8734. It needs 21147, 21149, 21148 and 21146 one each, and rewards 250 with 910.
  - `rel` = `20260507184157_world.sql`:
    - quest relations `:6160`: Sirra Von'Indi 268 gives 252; Ello 263 gives 251 and 253; Remulos 11832 gives 8735;
    - involved relations `:13`: Ello ends 252 and 253; Remulos ends 8735.
  - `qss` = `tw_world_quest_start_scripts.sql:58`: 252 = TALK 564 "$n, the translation is finished!" by Sirra.
  - `qes` = `tw_world_quest_end_scripts.sql:58`: 252 = at delay 30, TEMP_SUMMON_CREATURE 1436 at (-10604.2, -1179.31,
    27.995, 0.16), 65000 ms, flags 1 (run), script 1436, no attack, despawn type 1 (timed or dead), "Spawn Watcher Cutford".
    No quest start or end script 8735 exists, in the base or any update.
  - `gs` = `tw_world_generic_scripts.sql:58`: 1436 = MOVEMENT 20 type 2 (waypoints) at delay 1.
  - `cmt` = `tw_world_creature_movement_template.sql:46`: 1436 has 20 points.
    - Point 1 (-10584.2, -1174.3) runs script 143601, "Make Way! Make Way!" (549).
    - Point 9 (-10553.4, -1106.6), at Ello, waits 22000 and runs script 17.
    - Point 17 waits 10000 and runs script 19 (Althea 264).
    - Point 20 (-10623.0, -1184.5) waits 60000.
  - `cms` = `tw_world_creature_movement_scripts.sql:58`:
    - script 17: Cutford's lines 265, 267 and 268, Ello's 270 and 271, Cutford's 269, with Ello facing him;
    - script 19: Cutford's 272, Althea's 273, Cutford's 275 with a salute;
    - scripts 18 and 20 turn them back.
  - `bt` = `tw_world_broadcast_text.sql:49-50`:
    - the crier's yells (language 7, Common):
      - 89 "Rouse and to arms, citizens of Darkshire! An abomination of the undead approaches along the road!";
      - 90 "The abomination has overrun the Night Watch camp! Quickly, we must intercept it before it reaches town!";
      - 91 "It isn't enough! Defenders, gather in the center of town. Together we will stand against the undead monster!";
      - 92 "The abomination has come! Forward!";
      - 93 "The beast is slain! All's well in Darkshire!";
    - Stitches and Cutford:
      - 276 "Beware! Beware! A threat lurks in the wild! Night Watchers, be on the alert!";
      - 277 "DARKSHIRE...I HUNGER!!";
      - 278 "ROARRRRR!!";
    - the Cutford dialog's says: 265, 267-275 and 549;
    - Ello's random say 63 "Undead are crawling all over the land. Where is the Stormwind Army?";
    - Blomberg's say 66163 "The abomination is coming! Dodds! Paige! Come here and help us!" (language 0);
    - the Corrupter:
      - 11269 "The Nightmare cannot be stopped!" (a yell);
      - 11270 "%s squeezes the last bit of life out of $n and swallows their soul." (an emote);
      - 11271 "Come, $n. See what the Nightmare brings..." (a yell; the C++ whispers its own copy).
  - `aie` = `tw_world_creature_ai_events.sql:52` and `ais` = `tw_world_creature_ai_scripts.sql:58`:
    - 26301 Ello: out of combat, first after 20-30 s, then every 120 s, TALK 63;
    - 77101 Felstrom: health at or below 10 %, once, CAST 3488 on self, **not triggered** (`datalong2` 0);
    - 88801 Dodds: flee at 15 %;
    - 15625 (dormant: `ai_name` ''):
      - 1562501: out of combat, a hostile in sight within 65 yd, TALK 11271, once;
      - 1562502: aggro, TALK 11269;
      - 1562503: Soul Corruption on self, first after 9-16 s, then every 5-9 s;
      - 1562504: CoN on a random target, first after 12-18 s, then every 35-45 s;
      - 1562505: on killing a player, TALK 11270 and Swell of Souls 21307.
  - `cs` = `tw_world_creature_spells.sql:127`: 4120 "Stitches" = Aura of Rot 3106 on the victim, first after 6-12 s, then every
    3-11 s.
  - `at` = `tw_world_areatrigger_template.sql:47` and `20260513084003_world.sql:174`: 4017 at (-10636.2, -391.307, 101.878),
    radius 10, map 0. `sat` = `tw_world_scripted_areatrigger.sql:39`: (4017, 'at_twilight_grove'). No
    `areatrigger_generic_script`, quest trigger, tavern or teleport row names 4017.
  - `loot` = `20260511053220_world.sql`: `:69157` 15625 drops 21149 at 100 %; `:143496` 412 drops 3360 at 100 % (with more).
  - `fac` = `tw_world_faction_template.sql:51`:
    - 93 (faction 14, flags 8, our mask 8, hostile mask 1): hostile to every player, Alliance or Horde;
    - 56 and 53 (faction 49, our mask 2, hostile mask 12): the Night Watch, hostile to the Horde and to monsters;
    - 12 (Stormwind, hostile mask 4): the crier and Ello, not hostile to 93 by mask;
    - 21 (faction 20, hostile mask 1): Felstrom, hostile to players;
    - 14 (Monster, hostile mask 1): the Corrupter.
  - `st` = `tw_world_spell_template.sql`:
    - 3106 Aura of Rot: instant, range index 2, school damage 35 to enemies around (target 18);
    - 3488 Felstrom Resurrection "Kills the caster to summon a copy of itself": cast time index 14, effect 41 summon 771 and an
      instakill of self;
    - 21307 Swell of Souls: self auras;
    - 25805 Soul Corruption: an area of shadow damage and stat loss on enemies;
    - 25806 Creature of Nightmare: a charm up to level 64, "Charmed and bent on destruction".

## 1. Inventory

### 1.1 Units, texts, quests (map 0)

| What | Rows | Module use |
|---|---|---|
| Lord Ello Ebonlocke 263, guid 4186 | `w0510`, `cre`, Darkshire town hall | AI, the 252 reward hook, the Stitches permission |
| Town Crier 468, guid 4185 | `w0510`, `cre`, Darkshire square, wander 20 | the zone yells 89-93; found within 400 yd of Ello at the launch |
| Stitches 412 | `w0510`, no spawn | summoned by Ello's hook, the escort walk |
| Watchers 1000, 1001, 1098-1101, 1203, 1204, 1436 | `w0510`, no spawn | summoned by Stitches; Cutford also by `qes` 252 |
| Watchers Dodds 888 (guid 5937) and Paige 499 (guid 5938) | `w0510`, `cre`, the Night Watch camp | sent to the camp by Blomberg |
| Twilight Corrupter 15625 | `w0510`, no spawn | summoned by the 4017 hook |
| Commander Felstrom 771, guid 5126 | `w0510`, `cre`, north-west Duskwood | the resurrection and the loot rule |
| Area trigger 4017 | `at`, `sat` | `at_twilight_grove` |
| Quest 252 (Alliance), quest 8735 (neutral) | `w0507`, `rel`, `qss`, `qes` | the reward hook; the trigger's quest gate |
| Texts 89-93, 276-278, 66163, 11269-11271 and the dialog's | `bt` | yells, says, the whisper copy |

### 1.2 The places

| Place | Where | Notes |
|---|---|---|
| Ello | (-10552.2, -1108.79, 31.51), the town hall | Cutford's dialog point 9 is 2.6 yd away |
| Darkshire square | p65 (-10560.3, -1187.8); Selkin's spot (-10618.2, -1185.4) = point 62 | One's watch spot about (-10600, -1210): 30.6 yd from Selkin's spot, 33 yd from point 62, 45 yd from p65 (7.2) |
| The Night Watch camp | p34 (-10901.5, -373.6), p35 (-10905.3, -423.6) | One's watch spot about (-10929, -405): 20.9 yd from Blomberg's summon, 26 yd from the road, 20.9 yd from Dodds (7.2) |
| The shack | (-10277.6, 54.27, 42.2) | Stitches' summon, 1195 yd from Ello |
| Trigger 4017 | (-10636.2, -391.3, 101.9), radius 10 (+5 slop) | One's start 20 yd west, the ground z unknown (7.3) |
| The Corrupter's spot | (-10335.9, -489.05, 50.62) | 316 yd from the trigger centre, inside the 350 search |
| Felstrom | (-10398.8, 347.0, 24.48) | respawn 7.5 h |

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr` | none (not loaded) or the disabled line; "Script not found" lines for the seven names | the world log at start: a log read for the lab (6.11) | M | n/a | none |
| W2 | the AI per mode | Ello, Felstrom and the Corrupter get the module's class | Ello and Felstrom `CreatureEventAI`; the Corrupter `CreatureEventAI` after R1 (`AggressorAI` today, and today he never exists) | `.npc aiinfo` with the unit selected, the reply waited for, the class recorded against the world | M | n/a (the proof) | all |
| W3 | the module unloaded while running | units already spawned keep the C++ AI | the rows from the next spawn | none: `module unload` is a console command | U | D14 | none |

### 1.4 The Twilight Corrupter, "TC" (quest 8735, trigger 4017)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TC1 | only a living player with 8735 incomplete triggers it | `dw:36-39`, `MiscHandler.cpp:799` | none (R1: flag 0x1, condition QUESTTAKEN 8735 incomplete) | Enter: the whisper comes with 8735 incomplete; Again: no whisper once 8735 is complete (forbid with `gps_probe`) | M | D1 | dw-corrupter |
| TC2 | a GM triggers it too (no GM test) | `MiscHandler.cpp:770-804` (item 5) | R1 copies it (no 0x2 flag, DECISIONS 5) | none: the card enters GM off (lesson a); a GM path is not a player's | U | D15 | none |
| TC3 | one Corrupter at (-10335.9, -489.05, 50.62), `TEMPSUMMON_DEAD_DESPAWN`, not active | `dw:41-53` | none (R1: TEMP_SUMMON_CREATURE, despawn type 7) | Grove: wire `seen 15625` within 4 s of the hop; `.gps` with him selected within 5 yd of the spot | M | D1 | dw-corrupter |
| TC4 | no second one while one lives within 350 yd | `dw:41` | R1: the summon's unique flag, 350 yd | Grove: exactly one 15625 guid seen after two entries | M | D1 | dw-corrupter |
| TC5 | the whisper "Come, One. See what the Nightmare brings..." on every entry | `dw:56-59` | none (R1: TALK 11271 as a whisper from the nearest 15625) | Enter / Again: one monster whisper per entry, two in all (benilla, unverified) | M | D1 | dw-corrupter |
| TC6 | a failed summon logs an error | `dw:47-52` | R1: the summon's own error | none: cannot be forced | U | = | none |
| TC7 | he is summoned out of sight, in a cell no player keeps loaded | `dw:43-44` | the same (R1, not active) | none: no effect on the fight | E | = | none |
| TC8 | the aggro text 11269 once per reset | `dw:101-108` | `aie` 1562502 (dormant today; R1 sets `ai_name`) | Fight: the yell in the monster record at the first blow | M | D1 | dw-corrupter |
| TC9 | Soul Corruption on self, first 6-18 s, then 20-30 s | `dw:131-137` | `aie` 1562503: 9-16 s, then 5-9 s (R1 retimes) | Fight: the first cast line in f+5..f+19, the next at least 19 s later | M | D2 | dw-corrupter |
| TC10 | CoN on a random attacking player, first 10-20 s, then 35-40 s | `dw:159-171` | `aie` 1562504: 12-18 s, then 35-45 s (R1 retimes) | Fight: the aura gained by One or Pali in f+9..f+21 | M | D2 | dw-corrupter |
| TC11 | the charmed player's threat put back when the charm ends | `dw:139-157` | none (R1: THREAT_STORE 98, wip check) | none judged: threat is not on the wire; the Corrupter's target 5 s after the charm ends is recorded | U | D5 | dw-corrupter (recorded) |
| TC12 | the soul swallow (emote and Swell of Souls) on a dead player | `dw:110-125`, `dw:173-193`: never fires (item 1, `Unit.cpp:1355`) | `aie` 1562505 on a player kill (R1 keeps it, DECISIONS 3) | none: god mode keeps both players alive, and the C++ cannot fire it | U | D4 | none |
| TC13 | melee | `dw:195` | EventAI melee | none: plain | E | = | none |
| TC14 | 21149 at 100 % completes 8735 with the other three fragments | `loot:69157`, `w0507` | the same | Loot: `.quest status 8735` "[COMPLETE]" after One loots | M | D1 (rows: no Corrupter) | dw-corrupter |
| TC15 | the corpse stays until it decays, then the summon is gone | `TemporarySummon.cpp:92-100` | the same (R1, type 7) | none: the decay time is long; recorded at the card's end | U | = | none |

### 1.5 Stitches, "ST" (quest 252 and the walk)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ST1 | the turn-in summons him at the shack (scale 2, active) and starts the walk | `dw:702-731`, `dw:743-752` | none (R1: map event 5500280) | Road: the first 277 zone yell (ST5) proves the summon and the start | M | D6 | dw-stitches |
| ST2 | the end script of 252 runs only when he came | `dw:750`, `Player.cpp:15337` | `qes` 252 at every turn-in (RD2; R1 conditions the Cutford step) | Turn-in: wire `seen 1436` near (-10604, -1179) in t0+28..t0+40; Again: no `seen 1436` in r2..r2+45 (forbid, `gps_probe`) | M | D7 | dw-stitches |
| ST3 | no second Stitches within 10 min of his death (and none in the first 3 s after Ello's reset) | `dw:371-399`, `dw:704-708` | none (R1: map event 5500281, 600 s) | Again: the second turn-in brings no Cutford (ST2's forbid; the hook said "handled") | M | D6 | dw-stitches |
| ST4 | he walks (no run) after a 5 s wait at point 0 | `dw:730` (`Start()`), `esc:30`, `esc:526`, `swp` | none (R1: walk, the waits copied) | Road: the first 277 in t0+120..t0+400 (a run would bring it before t0+70) | M | D6 | dw-stitches |
| ST5 | yell 277 to the zone at points 10, 29 and 61 | `dw:600-603`, `dw:634-638` | none (R1: TALK 277, zone yell) | Road / Darkshire: three 277 in the yell record, in order, by the arrival | M | D6 | dw-stitches |
| ST6 | the crier's zone yells 89 (point 30), 90 (35), 92 (61) | `dw:604-624`, `dw:639-643` | none (R1: TALK with the crier as speaker) | 89 before the camp hop, 90 at the camp, 92 in Darkshire, speaker "Town Crier" | M | D6 | dw-stitches |
| ST7 | Hutchins and Blomberg at point 31 run to the camp; that is their home | `dw:612-617`, `dw:553-572` | none (R1) | Camp: wire `seen 1001` and `seen 1000` in h..h+150, mark s31; their wire moves end within 5 yd of point 34 (recorded speed) | M | D6 | dw-stitches |
| ST8 | Blomberg says 66163 3 s after his summon; Dodds and Paige move to the camp spots | `dw:240-258` | none (R1: Blomberg's EventAI) | Camp: 66163 in the say record in s31+2..s31+8 (One within 25 yd); Dodds' wire move toward (-10903.0, -377.5) in s31+2..s31+15 | M | D6 | dw-stitches |
| ST9 | Cutford at point 34, beyond 40 yd, runs to point 35 and yells 276 | `dw:618-620`, `dw:573-583` | none (R1) | Camp: 276 in the yell record in s34-5..s34+20 | M | D6 | dw-stitches |
| ST10 | Selkin and three in formation at point 39 in Darkshire, the leader running his path | `dw:626-632`, `dw:540-547`, `dw:584-587`, `swp` 1100 | none (R1: JOIN_CREATURE_GROUP, START_WAYPOINTS 1100) | Darkshire: four wire `seen` (1100, 1098, 1099, 1101) in c2..c2+300, mark s39; their wire moves leave the square to the north-west together | M | D6 | dw-stitches |
| ST11 | Selkin waits 300 s at his point 13 (Stitches' point 48); at his path's end the survivors vanish | `swp` 1100, `esc:257-287` | R1 copies | none: One is not on the road; he dies first by reading | U | D6 | none |
| ST12 | the crier yells 91 when Stitches kills Selkin | `dw:509-517` | none (R1: Stitches' kill event, the victim's entry 1100) | Darkshire: 91 in the yell record after s39 | M | D6 | dw-stitches |
| ST13 | Sarys and Corwin at point 61 | `dw:634-643` | none (R1) | Darkshire: wire `seen 1203` and `seen 1204` near c3 (92) | M | D6 | dw-stitches |
| ST14 | at point 65 he stops, makes it home, and wanders | `dw:645-649` | none (R1: SET_HOME_POSITION, the path's end, random move) | none: the Night Watch (Sarys, Corwin, summoned at point 61) kill him by point 64, 31 yd short of p65, on both modes (i1-20261115-122752 `hp- 412 0/14516` 12:49:10 at -10588.7 -1174.9; w1-20261115-125331 13:08:20), so no player run reaches point 65 | M | D6 | none (unreachable) |
| ST15 | the waypoint clock runs only out of combat: every fight on the way delays him | `esc:252` | R1: the waypoint waits pause in combat (wip check) | none judged: the fight lengths are recorded as the marks' spacing | E | = | none |
| ST16 | Aura of Rot on the victim at once, then every 3 s | `dw:678-688` | spell list 4120: 6-12 s, then 3-11 s (R1 retimes) | Kill: at least 4 Aura of Rot lines on One in any 15 s of One's fight | M | D8 | dw-stitches |
| ST17 | a failing Aura of Rot stops his melee | `dw:679-688` (item 2) | R1 does not copy it | none: a defect, recorded | U | = | none |
| ST18 | yell 278 at aggro one time in four | `dw:653-657` | none (R1: aggro event at 25 %) | none judged: random; the count recorded | U | D6 | dw-stitches (recorded) |
| ST19 | he ignores a player beyond 50 yd and a hardcore player not in combat | `dw:495-507` | none: no hardcore condition (DECISIONS 6) | none: no hardcore character; 50 yd is out of any 1.12 attack range | U | D9 | none |
| ST20 | no emergency launch (`Start()` already ran) | `dw:661-673` | n/a | `forbid_err` from Setup catches "[Duskwood.Stitches] Emergency launch." and "Failed to cast AI." | M | n/a | dw-stitches |
| ST21 | at his death the crier yells 93 | `dw:476-478` | none (R1: death event) | Kill: 93 in the yell record in k..k+3 | M | D6 | dw-stitches |
| ST22 | at his death the living summoned watchers vanish | `dw:479`, `dw:519-529` | none (R1) | Kill: for each of Sarys and Corwin alive at k-1, wire `gone` in k..k+3 | M | D6 | dw-stitches |
| ST23 | at his death Dodds and Paige go home | `dw:480-483`: never (item 3) | R1 copies the C++ (nothing, DECISIONS 8) | none: the guids are empty | U | = | none |
| ST24 | the lost check and the group test of 95b2bf9c4 never apply (no player) | `esc:216-247` (`:246`), `esc:311-331` | n/a | none: equal by reading | E | = | none |
| ST25 | `ResetEscort` is never reached (X-as-Z fixed by 04b0c6e94) | `esc:336-353` | n/a | none | E | = | none |
| ST26 | any player may kill him (faction 93 hostile mask 1), and so may the Night Watch (56 / 53); not the crier (12) | `fac` | the same | Kill: One's blows, then the FALLBACK `.aoedamage 15000 10`: exactly one "Stitches dies." in k-60..k+5 | M | = | dw-stitches |
| ST27 | a Stitches removed without dying locks Ello's summon for good | `dw:389-396`, `dw:704` (item 4) | R1: the map event ends with him (wip check) | none: needs a GM removal | U | = | none |
| ST28 | while escorting he attacks any hostile in his radius (the watchers) | `esc:136-166` | EventAI aggro (R1) | none judged: the watchers' deaths are recorded | E | = | none |

### 1.6 Commander Felstrom, "FE"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| FE1 | at or below 10 % (after 1.5 s) he casts 3488 with its cast time, once (`true` is CF_INTERRUPT_PREVIOUS; `CreatureAI.cpp:168` casts triggered only with CF_TRIGGERED) | `dw:320-342` | `aie` 77101: the same health, once, not triggered (a cast time) | Down: the copy seen in d..d+5, after the 3 s cast, on both modes | M | D10 | dw-felstrom |
| FE2 | 3488 kills him and summons a copy | `st` 3488 | the same spell | Down: a second 771 guid `seen` and the first one dead | M | = | dw-felstrom |
| FE3 | his own body gives no loot (killer 771) | `dw:314-318` | none: the body is lootable (RD3; R1: SET_LOOT_BLOCK) | Body: no loot window in l..l+3 (forbid, `gps_probe`) | M | D11 | dw-felstrom |
| FE4 | the copy resurrects again at 10 % (a new AI) | `dw:307-312` | the same (a new EventAI) | none: equal by reading; the copy is killed from above 10 % | E | D16 | none |
| FE5 | `JustDied` reads a null killer | `dw:316` (item 7) | n/a | none | U | = | none |
| FE6 | the dynamic flags are re-sent at reset | `dw:311` | n/a | none: no effect a client shows | E | = | none |
| FE7 | the copy killed from above 10 % dies and gives loot | `dw:314-318` | the same | Copy: exactly one "Commander Felstrom dies." in k2..k2+3; the loot window opens | M | = | dw-felstrom |

### 1.7 Ello, the quests, "EL" and "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| EL1 | Ello's own random say 63 never runs on C++ (the script AI replaces EventAI) | `dw:357-401` | `aie` 26301: every 120 s out of combat | none judged: recorded over dw-stitches' first 400 s by Ello (DECISIONS 4) | U | D12 | dw-stitches (recorded) |
| EL2 | the first summon only 3 s after Ello's reset | `dw:368-372` | R1 n/a (the map events alone) | none: the card turns in long after | E | = | none |
| Q1 | 252: Alliance, `.quest add` gives 1656 and completes it | `w0507`, `Player.cpp:15045` | the same | Setup premise: `.quest status 252` "[COMPLETE] - Rewarded: No" | E | = | dw-stitches (premise) |
| Q2 | 252's start script (Sirra's say) | `qss` | the same | none: not the module's | E | = | none |
| Q3 | 252's end script: Cutford's dialog with Ello | `qes`, `gs`, `cmt`, `cms` | the same rows | Turn-in: 549 and 265 from "Watcher Cutford" in t0+30..t0+70 (benilla, unverified); the rest recorded | M | = | dw-stitches |
| Q4 | 8735: neutral, four fragments | `w0507` | the same | Setup premise: "[INCOMPLETE]" | E | = | dw-corrupter (premise) |
| Q5 | 21149 loot completes 8735 | `loot`, `w0507` | the same | read by TC14 | M | D1 | dw-corrupter |

### 1.8 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | trigger 4017 and the Corrupter | the summon, the whisper, the fight | nothing: no Corrupter, no 21149, 8735 never complete | **rows wrong** (RD1, R1) | TC1, TC3-TC5, TC8, TC14 |
| D2 | the Corrupter's timings | Soul Corruption 6-18 / 20-30 s; CoN 10-20 / 35-40 s | 9-16 / 5-9 s; 12-18 / 35-45 s (dormant) | **rows wrong** (R1 retimes) | TC9, TC10 |
| D3 | his greeting | the whisper on each trigger entry | a yell 11271 on sight within 65 yd (dormant) | **rows wrong** (R1 deletes 1562501, whispers from the trigger) | TC5 |
| D4 | the soul swallow | never (item 1) | 11270 and Swell of Souls on a player kill (dormant) | **module wrong** (item 1, DECISIONS 3) | TC12 (U) |
| D5 | the threat after the charm | put back | nothing | **rows wrong** (R1, wip check) | TC11 (U) |
| D6 | the turn-in of 252 | Stitches and the whole walk | nothing | **rows wrong** (RD2, R1) | ST1, ST3-ST10, ST12-ST14, ST21, ST22 |
| D7 | Cutford's dialog | only with Stitches | at every turn-in | **rows wrong** (RD2, R1) | ST2 |
| D8 | Aura of Rot | at once, then every 3 s | spell list 4120 6-12 / 3-11 s | **rows wrong** (R1 retimes 4120) | ST16 |
| D9 | Stitches' target rules | no player beyond 50 yd, no idle hardcore player | none | **open** (no hardcore condition, DECISIONS 6) | ST19 (U) |
| D10 | Felstrom's resurrection | cast with its cast time (index 14): `true` is CF_INTERRUPT_PREVIOUS, not CF_TRIGGERED (`CreatureAI.cpp:168`; corrected by the rows review, dw-rows GO-review section 5) | cast with its cast time (index 14) | equal on both | FE1 |
| D11 | Felstrom's own body | no loot | lootable | **rows wrong** (RD3, R1: SET_LOOT_BLOCK, wip check) | FE3 |
| D12 | Ello's say 63 | never | every 120 s | **open** (DECISIONS 4) | EL1 (U) |
| D13 | the rows on a C++ world | the module's AI and hooks | R1's rows inert or ended at once (1.9) | **equal on both** by design | 1.9 |
| D14 | the module unloaded at run time | units keep the C++ AI | the rows from the next spawn | **equal on both** by design | W3 |
| D15 | a GM in the trigger | fires | R1 fires too (no 0x2) | **equal on both** (DECISIONS 5) | TC2 (U) |
| D16 | Felstrom's copies resurrect again | yes | yes | **equal on both** | FE4 |

### 1.9 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `ai_name` of 412, 1000, 1100, 15625 ('EventAI' after R1); 263 and 771 'EventAI' today | no | the script's `GetAI` comes first; `.npc aiinfo` prints the class |
| `aie` 26301 (Ello), 77101 (Felstrom), 1562501-1562505 (the Corrupter), and R1's events on 412, 1000, 1100 | no | no `CreatureEventAI` is made for a unit with a script AI |
| spell list 4120 (R1 retimes it) | no | Stitches' `UpdateEscortAI` replaces the base that reads it (`dw:659`, `esc:355-373`) |
| R1's events on the unscripted watchers 1001, 1098, 1099, 1101, 1203, 1204, 1436 | **yes, unless gated** | the C++ summons them as plain EventAI units; R1 gates each event on map event 5500280, which only R1 starts |
| R1's `areatrigger_generic_script` 4017 | **yes, unless gated** | the generic scripts run after the C++ hook returns false (`MiscHandler.cpp:799-804`); R1's first step ends the script when the nearest 15625 within 350 yd has a loaded script (SCRIPT_LOADED, the C++ has just summoned or found him) |
| `qes` 252 and R1's added steps | **yes**, when the C++ returns false | the core runs the end script after an unhandled reward (`Player.cpp:15337`); the C++ returns false only when Stitches came, so Cutford's step is wanted there; R1's own Stitches start ends at once on 230121 (SCRIPT_LOADED on Ello, the script's source) |
| R1's `creature_movement_template` 412 and 1100 | no | read only by R1's START_WAYPOINTS; the C++ walks `script_waypoint` |

Verdict: nothing doubles once R1 carries the gates.

## 2. Existing cards (read)

What was searched:
- the trt flat cards `Claude outputs/karty/test/*.toml` and every `test-cases/**` card on fork/tc/cards-new-way;
- for Duskwood, Darkshire, Twilight Corrupter, Twilight Grove, Blomberg, Selkin, Felstrom, Ebonlocke, Stitches, Nightmare's
  Corruption and Translation to Ello;
- for the ids 263, 412, 468, 771, 1000, 1100, 1436, 4017, 8735, 15625, 252 with `.quest` / `.npc add`, and 21146-21149.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| `a14`, `a14c`, `a14i3` (flat) and `test-cases/Lower-Karazhan-Halls/_dungeon/a14*/card.toml` | Karazhan cards that hop to `.go xyz -11118.5 -2010.8 47.1`, commented "Duskwood/Deadwind side, outside Karazhan" | **keep**, not this module's | they name no unit, quest or trigger of the module; the spot is Deadwind Pass |

No other hit. The bare numbers hit unrelated rows (item ids, a 4017 sword), and no green card of another zone names a unit
of the module. Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (12):
  - TC7 and TC13: no effect, or plain;
  - ST15 and ST28: recorded through the marks;
  - ST24 and ST25: the escort base, read at 95b2bf9c4;
  - FE4: the same code on the copy;
  - FE6: nothing the client shows;
  - EL2: the 3 s;
  - Q1, Q2 and Q4: base data and premises.
- **U** (14):
  - W3: `module unload` is a console command.
  - TC2: a GM path; the card enters GM off.
  - TC6: a failed summon cannot be forced.
  - TC11: threat is not on the wire.
  - TC12: god mode keeps the players alive, and the C++ cannot fire it anyway (item 1).
  - TC15: the corpse decay time.
  - ST11: One is not on the road where Selkin waits.
  - ST17 and ST23: defects, recorded.
  - ST18: random.
  - ST19: no hardcore character; the 50 yd rule is out of every attack range.
  - ST27: needs a GM removal.
  - FE5: a null killer cannot be made.
  - EL1: recorded, not judged, until DECISIONS 4.
- **M without a card** (1): W1, a log read for the lab (6.11).

## 4. Party

- **dw-stitches:** One alone (`party = ["One"]`, `group = false`).
- **dw-felstrom:** One alone.
- **dw-corrupter:** One with Pali (`party = ["One", "Pali"]`, grouped). Only One holds 8735. Pali only fights, so that
  Creature of Nightmare has two players to choose from.
- `.god on` in each Setup for every character (god mode is on in every card).
- GM is used only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature`, `.go xyz` (each marked FALLBACK where
  a player would walk or ride), `.npc aiinfo`, `.quest add/remove/status`, `.additem`, `.gps`, `.respawn`, and the named
  FALLBACK kills `.damage` and `.aoedamage`. The turn-ins, the walks into the trigger, the fights and the loot are a player's,
  GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac`) | For One / Pali (Alliance) | For a Horde lead |
|---|---|---|---|---|
| Ello 263, Town Crier 468 | 252's ender; the yells | 12 (Stormwind) | friendly; Ello takes 252 | hostile (Stormwind hostile mask 4); 252 is not his (races 589) |
| Night Watch 1000-1436, 888, 499 | Stitches' foes | 56 / 53 (hostile to the Horde and monsters) | friendly | hostile |
| Stitches 412 | the subject | 93 (hostile to every player) | hostile | hostile |
| Twilight Corrupter 15625 | the subject | 14 (hostile to every player) | hostile | hostile |
| Felstrom 771 | the subject | 21 (hostile to every player) | hostile | hostile |

Lead faction per card:
- **dw-stitches: One.** 252 is Alliance only and Ello is a Stormwind lord in an Alliance town; a Horde lead could not take 252
  and Darkshire's watch would attack him.
- **dw-felstrom: One.** Felstrom is a hostile monster in Alliance Duskwood; neutral content, so One by default.
- **dw-corrupter: One with Pali.** 8735 has no race gate, so this is neutral content and One leads by default. Pali is added
  (Alliance) for CoN's random target. Orko alone could play it too: the trigger stands far from any Alliance guard. That is not
  planned, as One is the default for neutral content.

## 5. Card plan (3 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| dw-corrupter | `The-Nightmares-Corruption` | One with Pali | i1 / i2 / w2 | i3 / w1 | Setup; Enter; Again; Grove; Fight; Kill; Loot; After | W2, TC1, TC3-TC5, TC8-TC10, TC14, Q5 | about 4 min |
| dw-stitches | `Translation-to-Ello` | One | i1 / i2 / w2 | i3 / w1 | Setup; Turn-in; Road; Camp; Darkshire; Kill; Again | W2, ST1-ST10, ST12, ST13, ST16, ST20-ST22, ST26, Q3 | about 22 min |
| dw-felstrom | `Commander-Felstrom` | One | i1 / i2 / w2 | i3 / w1 | Setup; Down; Body; Copy | W2, FE1-FE3, FE7 | about 2 min |

There is one card per subject for both modes, with no `-cpp` twin. Each card tells the modes apart by W2 in its Setup:
`.npc aiinfo` with the subject's unit selected, the class recorded against the run's world. The checks the rows do not meet
today carry a per-world `expect_fail` on i3 / w1 naming R1, lifted when R1 is applied and its run is green. No check reads a
module defect of 8.2; those are recorded.

Expected:
- **dw-corrupter:**
  - green on C++;
  - **red on rows** today at Enter (TC1, TC5: no whisper), expect-failed on i3 / w1 by R1;
  - Grove, Fight, Kill, Loot and After fall to "nelze posoudit" by their premise (no 15625 seen);
  - green after R1.
- **dw-stitches:**
  - Turn-in (Q3, the first ST2 check) green on both;
  - **red on rows** today at Road (ST1, ST4, ST5: no 277), expect-failed on i3 / w1;
  - Camp to Kill "nelze posoudit" by their premise y1;
  - Again red on rows (Cutford comes again, ST2), expect-failed;
  - green after R1.
- **dw-felstrom:**
  - green on C++;
  - **red on rows** at Down (FE1: the copy only after the cast time) and Body (FE3: the loot window opens), expect-failed on
    i3 / w1 by R1;
  - Copy green on both.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world, and map 0 is per world.

**Within one world:**
- The three cards share no unit and may run in parallel.
- dw-stitches runs at most once per 10 min per world, after a clean end: a living Stitches blocks the next run (7.6).

**No cut into sub-cards:** Stitches cannot start at a later point, and the cooldown needs his death. The card's long waits
are watch windows with no action (DECISIONS 2).

### 5.1 Card spec

Build them with a generator `test-cases/Duskwood/dw_cards.py`. It copies, as they stand:
- from `test-cases/Loch-Modan/lm_cards.py`: the `.npc aiinfo` read waited for, `trtwatch` for the monster records, the quest
  dialogs, the marks, the clock `until`s and the combat-log death reads;
- from `test-cases/Westfall/wf_cards.py`, if it exists by then: the attack loop (restart `AttackTarget()` until a combat-log
  blow names the target);
- from `test-cases/Blackrock-Spire/bs_cards.py`: `gps_probe` (`TargetUnit('player')` first, then `.gps`, then a plain wait).

Each card's `[card]`:
- `dungeon = "Duskwood"`, `family = "dw"`, `suites = ["Duskwood"]`, `covers = ["modules/mod-zone-duskwood/"]`;
- `depends` = `core:modules/mod-zone-duskwood/`, the rows update `rows:<stamp of dw-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on
  i3 / w1) and the lead faction line;
- `trash = "none"`, with the reason per card. dw-stitches: the watch spots are in Darkshire and at the camp, with no hostile
  spawn (6.9). dw-corrupter: the Grove's own hostiles are checked in 6.9, and the hop lands 30 yd from the spot. dw-felstrom:
  6.9.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **The Setup is the shortest legal way to the subject.**
  - `.gm on`, `.god on`, one hop (`.go creature <guid>` or `.go xyz`), wait 8 s.
  - The premises: the subject within 15 yd and |dz| < 3, `.npc aiinfo` (W2).
  - Then `ClearTarget()` and `.gm off`, then **2 s before any `seen` / `gone` check**. A GM is sent units and objects a
    player is not (`GameObject.cpp:1278-1284`), and they leave the client only at the next visibility pass.
- **Server-side quest premises by `.quest status <id>`**, with the player selected (`TargetUnit('player')`): "Quest ID: N -
  [COMPLETE]" or "[INCOMPLETE]" (`Commands.cpp:4276`). Never `.quest complete` as a premise. 252 reads "[COMPLETE] -
  Rewarded: No" right after `.quest add`, since the added letter 1656 is its only objective.
- **benilla is the client:** the whisper, yell, say and speaker texts it shows are assumptions until a first run records them.
  Every quote says "benilla, unverified" until then (7.5).
- **A chat forbid needs a chat line in its window.** Every step with a chat or `seen` forbid ends with `gps_probe` before its
  last mark. Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce.** 277, 89-93, 276, 66163, the whisper and 11269 never come on a rows
  world today, so every wait on them is a Lua `until` with a deadline that ends its step and sets its mark only when the line
  came. The later steps fall to "nelze posoudit" by their premise.
- **Count deaths by "X dies." lines only.** A player's kill also prints "You have slain X!".
- **Attack like a player.** Restart `TargetByName(...)` and `AttackTarget()` until a combat-log blow names the target. Never
  swing from 9.9 yd (`swing refused: range`). The client refuses `FollowUnit` on a hostile. While a foe still runs in, defend
  without a swing; `{ melee = true }` before every long fight wait.
- **Keep the escort's path clear.** Stitches' waypoint clock stops while anything fights him (`esc:252`, lesson h). One stands
  at least 25 yd off his road and never attacks him before point 65.
- **A level 60 pulls a hostile spawn from about 23 yd**, and a spawn near a walk leg's end pulls within 5 yd: the hop and watch
  spots are open ground with no hostile spawn within 40 yd (6.9, 7.2).
- **Every window hangs on a mark set by the act and ends inside its step.**
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors).

Per card:
- **dw-corrupter** (trigger 4017, the Corrupter 15625, quest 8735). Lead faction: One with Pali (Alliance). 8735 is neutral
  (`RequiredRaces` 0), so One leads by default, and Pali gives Creature of Nightmare a second player.
  - **Setup:**
    - `.gm on`, `.god on` for One and Pali.
    - For One: `.quest add 8735`, then `.quest status 8735` "[INCOMPLETE]" (Q4, premise); `.additem 21146`, `.additem 21147`,
      `.additem 21148` (the other three fragments, so 21149 completes it).
    - Both hop with `.go xyz` to S = (-10656.2, -391.3, z from the map), 20 yd west of the trigger centre and outside its
      10 + 5 yd (7.3).
    - `.gm off`, 2 s.
    - A forbid on the monster whisper record over the Setup, with `gps_probe`.
    - `forbid_err` from Setup.
  - **Enter:** `trtwatch()` armed. One walks (trt walk) to the trigger centre; mark a1 at arrival. Checks: one monster whisper
    from "Twilight Corrupter", "Come, One. See what the Nightmare brings..." (benilla, unverified), in a1-2..a1+3 (TC1, TC5;
    the premise of the rest).
  - **Again:** One walks back to S and into the centre again; mark a2. Check: a second whisper in a2-2..a2+3 (TC5).
  - **Grove** (premise: a1 set):
    - Both hop with `.go xyz` to G = (-10365.0, -475.0, z from the map), about 32 yd from the summon spot. This is the marked
      FALLBACK for the 316 yd walk down; a trt walk is used once 7.3 finds the way. Mark g.
    - Checks: wire `seen 15625` in g..g+4, and exactly one 15625 guid over the step (TC3, TC4).
    - With him selected (`TargetByName('Twilight Corrupter')`, a frame late, re-read): `.gps` within 5 yd of (-10335.9,
      -489.05) (TC3), and `.npc aiinfo` with the class recorded (W2).
  - **Fight:**
    - Both attack (the attack loop), `{ melee = true }`; mark f at the first blow.
    - Check: 11269 "The Nightmare cannot be stopped!" in the monster yell record in f-2..f+3 (TC8).
    - Check: the first "Soul Corruption" cast or hit line in f+5..f+19, and the next at least 19 s later, if one comes before
      the step's end (TC9). The rows today (5-9 s) would fail it; R1 retimes.
    - Check: "One is afflicted by Creature of Nightmare" or the same for Pali in f+9..f+21; mark cn (TC10).
    - Recorded: the charm's end and the Corrupter's target 5 s after it (TC11).
    - The step ends at f+45.
  - **Kill:**
    - At f+45, by whichever of One and Pali is not charmed: the FALLBACK `.aoedamage 1100000 10` (he has 1000616 hp); mark k.
    - Check: exactly one "Twilight Corrupter dies." in k..k+3.
    - Premise of Loot: One's blows came first, so One holds the loot.
  - **Loot:** One loots the corpse (`InteractUnit`, take all); mark l. Check: `.quest status 8735` "[COMPLETE]" at l+2 (TC14, Q5).
  - **After** (premise: complete): One hops with `.go xyz` back to S and walks into the centre; mark a3. Check: forbid a monster
    whisper in a3..a3+5, with `gps_probe` (TC1).
  - Cleanup (not judged): `.quest remove 8735`, the four fragments deleted.
- **dw-stitches** (Ello 4186, Stitches 412, the Night Watch, the crier 4185). Lead faction: One (Alliance). 252 is Alliance
  only, and Ello and the watch are Alliance NPCs.
  - **Setup:**
    - `.gm on`, `.god on`, `.go creature 4186`.
    - `TargetByName('Lord Ello Ebonlocke')`: within 15 yd, |dz| < 3; `.npc aiinfo` (W2).
    - `.quest add 252`, then `.quest status 252` "[COMPLETE] - Rewarded: No" (Q1, premise).
    - `ClearTarget()`, `.gm off`, 2 s.
    - A forbid on wire `seen 412` over the Setup, with `gps_probe`.
    - `forbid_err` from Setup (ST20).
  - **Turn-in:**
    - `trtwatch()` armed. One opens Ello's dialog and turns 252 in; mark t0.
    - Check: `.quest status 252` "[COMPLETE] - Rewarded: Yes" at t0+2.
    - Check: wire `seen 1436` within 10 yd of (-10604.2, -1179.3) in t0+28..t0+40 (ST2: on C++ because the hook returned
      false; on rows because the end script always runs).
    - Check: 549 "Make Way! Make Way!" and 265 "Lord Mayor! Our scouts report strange activity to the west." from "Watcher
      Cutford" in the monster-say record in t0+30..t0+70 (Q3, benilla, unverified). 267-275 are recorded.
    - Recorded: any 63 by Ello in t0-60..t0+400 (EL1).
  - **Road:**
    - One stays by Ello.
    - `until` the first 277 "DARKSHIRE...I HUNGER!!" in the monster-yell record, or t0+400; mark y1 (ST1, ST4, ST5). y1 must be
      at or after t0+120 (ST4).
    - `until` the second 277 or y1+600; mark y2.
    - Check: 89 from "Town Crier" in y2..y2+120, if it came before the hop (ST6, recorded when not).
    - y1 is the premise of every later step.
  - **Camp** (premise: y2 set):
    - At y2+1, the marked FALLBACK `.go xyz` to C = (-10929, -405, z) (7.2), where a player would ride; mark h.
    - Check: wire `seen 1001` and `seen 1000` in h..h+150; mark s31 at the second (ST7).
    - Check: 66163 in the say record in s31+2..s31+8 (ST8, recorded if One is beyond 25 yd).
    - Check: a wire move of Dodds 5937 toward (-10903.0, -377.5) in s31+2..s31+15 (ST8).
    - Check: wire `seen 412` in s31..s31+150; mark s34 (ST7).
    - Check: 276 from "Watcher Cutford" in the yell record in s34-5..s34+20 (ST9).
    - `until` 90 from "Town Crier" or s34+400; mark c2 (ST6).
    - Recorded: every "X dies." line of a watcher.
  - **Darkshire** (premise: c2 set):
    - At c2+1, the FALLBACK `.go xyz` to D = (-10600, -1210, z) (7.2).
    - Check: wire `seen` of 1100, 1098, 1099 and 1101 in c2..c2+300; mark s39 (ST10).
    - Check: their wire moves leave the square north-west within s39..s39+20 (ST10).
    - `until` 91 from "Town Crier" or s39+700; mark k91 (ST12).
    - `until` 92 or s39+1000; mark c3 (ST6).
    - Check: the third 277 in c3-3..c3+3 (ST5); wire `seen 1203` and `seen 1204` in c3-3..c3+5 (ST13).
  - **Kill** (starts right after 92, mark k0):
    - One walks from D to (-10591.4, -1182.6), 8 yd short of where the Night Watch meet him by point 64 (they killed him there
      on both modes, 31 yd short of p65: i1-20261115-122752, w1-20261115-125331), `{ melee = true }`, and attacks (the attack loop); mark f.
    - Check: at least 4 Aura of Rot lines on One in some 15 s of f..f+60 (ST16). The rows today (3-11 s, the spell-list tick)
      would fail it; R1 retimes.
    - At f+60, if he is alive: the FALLBACK `.aoedamage 15000 10`; mark k at the death line.
    - Check: exactly one "Stitches dies." in f..k+5 (ST26).
    - Check: 93 "The beast is slain! All's well in Darkshire!" in k..k+3 (ST21).
    - Check: for each of Sarys and Corwin alive at k-1 (target read), wire `gone` in k..k+3 (ST22).
    - Recorded: 278 count (ST18).
  - **Again** (premise: k set and earlier than k+600):
    - `.quest remove 252`, `.quest add 252`, `.quest status 252` "[COMPLETE] - Rewarded: No" (premise).
    - One walks to Ello and turns 252 in; mark r2.
    - Check: forbid wire `seen 1436` in r2..r2+45, with `gps_probe` (ST2, ST3: the hook refused the summon and said handled).
  - Cleanup (not judged): none. The reward item 3248 stays.
- **dw-felstrom** (Felstrom 5126). Lead faction: One (Alliance). He is a hostile monster of Alliance Duskwood, neutral
  content.
  - **Setup:**
    - `.gm on`, `.god on`, `.go creature 5126`.
    - If he is dead: `.respawn`, recorded (his respawn is 7.5 h).
    - `TargetByName('Commander Felstrom')`: within 15 yd, |dz| < 3; `.npc aiinfo` (W2).
    - `ClearTarget()`, `.gm off`, 2 s.
    - `forbid_err` from Setup.
  - **Down:**
    - One attacks (the attack loop) until one blow lands, then stops attacking.
    - With him selected, the FALLBACK `.damage <n>`: n is computed from his health so that about 9 % is left (`UnitHealth`
      is points on benilla, 1306 of 1382 in i3-20261115-121930, so n = health - 9 % of `UnitHealthMax`); mark d.
    - Check (C++): a second 771 guid `seen` in d..d+2 (FE1, FE2). On rows the copy comes only after the cast time (index
      14), so this window is expect-failed on i3 / w1 (RD3).
    - Recorded: the cast line, the time from d to the copy, the first body's death.
  - **Body** (premise: the copy seen):
    - One targets the first body (its guid from the wire) and opens it (`InteractUnit`); mark l.
    - Check: forbid LOOT_OPENED in l..l+3, with `gps_probe` (FE3). Rows: it opens, expect-failed on i3 / w1 (RD3).
  - **Copy:**
    - One attacks the copy (the attack loop); at the first blow, the FALLBACK `.aoedamage 2000 10` from above 10 %, so no second
      resurrection; mark k2.
    - Check: exactly one "Commander Felstrom dies." in k2..k2+3 (FE7).
    - One opens the copy's corpse. Check: LOOT_OPENED in k2+1..k2+6 (FE7).
    - Cleanup (not judged): `.gm on`, `.respawn`.

## 6. Open checks (the lab, read-only)

Eleven points (ten SELECT groups and one log read). Answer them per world in the port notes (maintainer
repo), then add a section 9.x here. Points 1, 2, 5 and 7 decide whether a world can run the cards.

1. The templates as each world has them (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `rank`, `health_min`, `faction`, `npc_flags`, `speed_walk`, `speed_run`, `detection_range`, `spell_list_id`, `loot_id`, `ai_name`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (263, 412, 468, 499, 771, 888, 1000, 1001, 1098, 1099, 1100, 1101, 1203, 1204, 1436, 15625);
   ```
   Expected: as `w0510`. 412 faction 93, walk 1.0, spell list 4120, '' / 'npc_stitches'. 15625 level 63, 1000616 hp, faction 14,
   '' / 'npc_twilight_corrupter'. 771 'EventAI' / 'commander_felstrom'. 263 'EventAI' / 'npc_lord_ello_ebonlocke'. 1000 and
   1100 '' with their scripts.
2. The spawns (1.2, 4.1):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (263, 412, 468, 499, 771, 888, 1000, 1001, 1098, 1099, 1100, 1101, 1203, 1204, 1436, 15625);
   ```
   Expected: as `cre`: 4186, 4185, 5937, 5938 and 5126 only. No spawn of the summoned units.
3. The paths (ST4-ST14, ST11):
   ```sql
   SELECT `entry`, COUNT(*), MIN(`pointid`), MAX(`pointid`), SUM(`waittime`) FROM `script_waypoint` WHERE `entry` IN (412, 1100) GROUP BY `entry`;
   SELECT * FROM `script_escort_data` WHERE `creature_id` IN (412, 1100);
   SELECT `entry`, COUNT(*) FROM `creature_movement_template` WHERE `entry` IN (412, 1100, 1436, 15625) GROUP BY `entry`;
   ```
   Expected: 412: 66, 0, 65, 5000. 1100: 25, 0, 24, 300000. No escort data. 1436: 20 points only.
4. The quests, their givers and scripts (Q1-Q5, ST2):
   ```sql
   SELECT `entry`, `Title`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `RequiredMinRepFaction`, `RequiredMinRepValue`, `PrevQuestId`, `SrcItemId`, `ReqItemId1`, `ReqItemId2`, `ReqItemId3`, `ReqItemId4`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (252, 8735);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (252, 8735);
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (252, 8735);
   SELECT `id`, `delay`, `command`, `datalong`, `datalong2`, `dataint`, `dataint2`, `dataint4`, `x`, `y`, `z` FROM `quest_end_scripts` WHERE `id` IN (252, 8735);
   SELECT `id`, `command`, `dataint` FROM `quest_start_scripts` WHERE `id` IN (252, 8735);
   ```
   Expected: as `w0507` and `rel`. One end script row for 252 (delay 30, command 10, 1436, 65000, flags 1, script 1436,
   despawn type 1). One start script row for 252 (TALK 564). Nothing for 8735.
5. The trigger (TC1-TC5):
   ```sql
   SELECT * FROM `areatrigger_template` WHERE `id` = 4017;
   SELECT * FROM `scripted_areatrigger` WHERE `entry` = 4017;
   SELECT * FROM `areatrigger_generic_script` WHERE `id` = 4017;
   SELECT * FROM `areatrigger_involvedrelation` WHERE `id` = 4017;
   ```
   Expected: (-10636.2, -391.307, 101.878), radius 10; 'at_twilight_grove'; no generic row, no quest row.
6. The EventAI and spell rows (D2, D3, D8, D10, EL1):
   ```sql
   SELECT `id`, `creature_id`, `event_type`, `event_flags`, `event_param1`, `event_param2`, `event_param3`, `event_param4`, `action1_script` FROM `creature_ai_events` WHERE `creature_id` IN (263, 412, 771, 888, 1000, 1100, 15625);
   SELECT `id`, `command`, `datalong`, `datalong2`, `target_type`, `data_flags`, `dataint` FROM `creature_ai_scripts` WHERE `id` IN (26301, 77101, 88801, 1562501, 1562502, 1562503, 1562504, 1562505);
   SELECT * FROM `creature_spells` WHERE `entry` = 4120;
   SELECT `entry`, `castingTimeIndex`, `durationIndex`, `effect1`, `effectMiscValue1`, `effect2` FROM `spell_template` WHERE `entry` IN (3106, 3488, 21307, 25805, 25806);
   ```
   Expected: as `aie`, `ais`, `cs`, `st`. 77101's `datalong2` is 0 (not triggered). Also note 3488's cast time and
   duration, and the summon type of its effect 41 (whether the copy is timed): 7.4.
7. The loot (TC14, FE3, FE7):
   ```sql
   SELECT `entry`, `item`, `ChanceOrQuestChance`, `condition_id` FROM `creature_loot_template` WHERE `entry` = 15625;
   SELECT COUNT(*) FROM `creature_loot_template` WHERE `entry` = 771;
   ```
   Expected: 21149 at 100 %, no condition; 771 has loot.
8. The factions (ST26, 4.1):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask`, `enemy_faction1`, `enemy_faction2`, `friend_faction1` FROM `faction_template` WHERE `id` IN (12, 14, 21, 53, 56, 93);
   ```
   Expected: as `fac`, with no enemy factions. If 12 lists 14 as an enemy, the crier fights Stitches too (ST26).
9. Anything hostile at the spots (1.2, 7.2, 7.3):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z` FROM `creature` WHERE `map` = 0 AND ((`position_x` BETWEEN -10970 AND -10870 AND `position_y` BETWEEN -450 AND -340) OR (`position_x` BETWEEN -10650 AND -10550 AND `position_y` BETWEEN -1250 AND -1150) OR (`position_x` BETWEEN -10690 AND -10590 AND `position_y` BETWEEN -440 AND -340) OR (`position_x` BETWEEN -10400 AND -10300 AND `position_y` BETWEEN -530 AND -440) OR (`position_x` BETWEEN -10440 AND -10360 AND `position_y` BETWEEN 310 AND 390));
   ```
   Expected: the camp, Darkshire's people, and whatever stands in the Grove and by Felstrom. A hostile within 40 yd of a watch
   or hop spot is interference: move the spot.
10. R1's range is free, and the shared conditions exist (R1):
    ```sql
    SELECT COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 5500201 AND 5500299;
    SELECT COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 5500201 AND 5500299;
    SELECT COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 5500201 AND 5500299;
    SELECT COUNT(*) FROM `creature_ai_scripts` WHERE `id` BETWEEN 5500201 AND 5500299;
    SELECT `condition_entry`, `type`, `value1`, `value2`, `flags` FROM `conditions` WHERE `condition_entry` = 230121;
    ```
    Expected: 0, 0, 0, 0. 230121 = (62, flags 3) where a shared package is applied.
11. Config and log (W1, ST20): in each world's last startup log, the module line (the registered line on a C++ world; the
    disabled line or none on a rows world), and any line naming the scripts:
    `grep -n -E "mod-zone-duskwood|Duskwood.Stitches|Handle_NightmareCorruption|npc_stitches|at_twilight_grove" Server.log DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. **The Stitches timeline:**
   - What to record: every mark of dw-stitches (t0, y1, y2, s31, s34, c2, s39, k91, c3, e, k), each watcher's death, and
     Stitches' wire speed.
   - By reading, with no fights: y1 is about t0+160, y2 t0+441, 89 t0+472, s31 t0+494, s34 t0+560, 90 t0+580, s39 t0+640,
     Selkin met at about t0+763, 92 t0+942 and e t0+984. Every fight is added on top.
   - Narrow the `until` deadlines from this run, and set the card's timeout (about 1500 s).
   - **Measured, w1-20261115-160615 (rows; i1-20261115-161059 on C++ within 7 s):** t0 (the reward) 16:07:19.7. Cutford's 265
     at t0+47.4 (549 not heard). The first 277 at t0+160.1 (16:10:00). Ello's 63 four times by 16:13:59, the first gap 120 s.
     The second 277 (y2) at 16:14:45 (t0+446). The crier's 89 at y2+31.0 (C++ +30.8), Blomberg's 66163 once, Cutford's 276
     between 89 and 90. Dodds and Paige walk to the camp from 16:15:42. Stitches meets them at 16:16:42 and kills Dodds at
     16:16:54.5 and Paige at 16:17:00.0 (wire `hp- 888 0/1153`, `hp- 499 0/1153`; the same on i1). Dodds respawns at home 30 s
     later (spawn 5937). The crier's 90 at y2+161.2 (16:17:26; C++ +158.1). The gather call 91 at c2+204.8 (C++ +198.1). The
     call 92 and the third 277 together, about 16:24:07 (t0+1007). In the fight, One's first swing is at 16:24:41.0. Aura of
     Rot reaches One every 3 s from 16:24:41.2: ten `Resist`, then the first `hit` at 16:25:11.6 (i1: 16 on One, all
     `Resist`). Stitches dies at 16:25:37 (t0+1098), and the crier's 93 comes 0.4 s before the death line. `.aoedamage`: once
     on w1, never on i1 (he died within its 60 s).
   - **Item 3 is not met by a run:** in seven runs, the Camp read never found Dodds or Paige alive at the camp. Stitches kills
     both there before his own death, so no run shows them being sent home at it.
   - **252's reward 3248 is unique** (max_count 1). A second hand-in while One holds it is refused (`CanRewardQuest`): the
     reward panel comes and the quest stays "Rewarded: No". The Again step removes the letter first.
2. **The watch spots:**
   - C (-10929, -405) at the camp and D (-10600, -1210) in Darkshire: open ground, their z, and no hostile within 40 yd (6.9).
   - From C, whether Blomberg's say 66163 is heard (25 yd say range) and Cutford's 276 yell (about 140 yd).
   - From D, whether all four of Selkin's group are seen.
3. **Trigger 4017 and the Grove:**
   - The ground z at the trigger centre (z 101.9 may be a hillside) and at S.
   - Whether a trt walk enters the radius.
   - Whether G (-10365, -475) is open ground, and whether a walk from the trigger to G exists (to replace the hop).
4. **Felstrom:**
   - 3488's cast time on rows.
   - The copy's health at its summon, and whether it is a timed summon (6.6).
   - Whether the first body is lootable on rows: the loot recipient after a self-kill.
   - The benilla form of LOOT_OPENED and of an empty corpse.
   - **Measured (i2-20261115-155253 C++, i3-20261115-155251 rows):** the first body's `.npc info` gives Dynamic Flags 0 on C++
     and 5 (LOOTABLE | TAPPED) on rows. The C++ `SetLootRecipient(nullptr)` clears both the recipient and the flags. The
     rows' SET_LOOT_BLOCK only blocks the loot, so this is a rows divergence. A name pick of "Commander Felstrom" always
     takes the nearest unit, which is the first body. The card selects the copy with the enemy cycler and reads its corpse
     as the last target.
5. **The texts as One sees them:** the whisper (TC5), 11269, 277, 89-93, 276, 66163, 549, 265 and their speaker names.
   Set the quotes from the first runs and drop "unverified".
6. **One dw-stitches per world per 10 min.** A run that aborts leaves Stitches walking, and later wandering at Darkshire for
   good (a `TEMPSUMMON_DEAD_DESPAWN`, active). Until he dies, Ello summons no other. After an aborted run, kill him (hop to
   p65, the FALLBACK `.aoedamage 15000 10`) and wait 10 min, or restart the world. A Stitches removed by a GM without a death
   locks Ello until his reset and the world's restart (item 4).
7. **Creature of Nightmare on a god-mode player:** whether trt keeps control of a charmed One or Pali, whether the charmed one
   attacks the other, and the charm's length. If trt loses the charmed character, the Kill step uses the other.
   - **Measured:** one Soul Corruption 25805 cast hits both players at once. i3-20261115-155622 16:00:55.476 has
     `spell 25805 by 15625 hit on player-12` and `... on player`, then `aura+` 25805 on both. w2-20261115-155249 shows the
     same at 15:55:48.933 / 15:55:49.017 and again at 15:56:38.020. A god-mode bot's health stays at 1 under his blows
     (i3 16:00:49.078 `hp- player-12 1/2769`), so after `.god off` his next blow kills it at once.
8. **`.npc aiinfo`'s class strings per world:** namespace `mod_zone_duskwood`, the MSVC `struct ` prefix, and the EscortAI
   lines of Stitches if he is ever selected. Set the expects from the first runs.
9. **Anything else that comes in:** every `attack start by <entry> on One` that is not a subject's, and any creature at the
   watch spots.

## 8. Coverage check (Opus, 2026-11-15)

An independent inventory of the module against the world rows on fork/1181dev 639ae9371 and the escort base at 95b2bf9c4:
seven names, two hooks (a quest reward and an area trigger), 795 + 23 lines of C++, the README and the conf.

### 8.1 Every row to its card

Read by a card:
- W2: all three;
- TC1, TC3, TC4, TC5, TC8, TC9, TC10, TC14, Q5: dw-corrupter;
- ST1-ST10, ST12, ST13, ST16, ST20, ST21, ST22, ST26, Q3: dw-stitches (ST14 unreachable: the Night Watch kill him before point 65);
- FE1, FE2, FE3, FE7: dw-felstrom.

No card:
- M: W1 (a log read, 6.11);
- E: TC7, TC13, ST15, ST24, ST25, ST28, FE4, FE6, EL2, Q1, Q2, Q4;
- U: W3, TC2, TC6, TC11 (recorded), TC12, TC15, ST11, ST17, ST18 (recorded), ST19, ST23, ST27, FE5, EL1 (recorded).

### 8.2 Module defects

The module defects are a fix on a branch off fork/1181dev (`fix/dw-module`), and none changes what a card judges. Each is a
gameplay note or a clean-up that needs a decision before any change (the C++ is the reference until it is proven wrong).

1. **Medium: the soul swallow can never fire.**
   - Where: `dw:110-125` and `dw:173-193`.
   - The fault: `FillPlayerList` writes the first player of the threat list into all 40 slots (the inner loop has no
     `break`), so only one player is ever watched. And a player who dies leaves every threat list at once (`Unit.cpp:1355`),
     so the list rebuilt each second never holds a dead player. The emote and Swell of Souls never happen. If they did, they
     would happen 40 times, once per slot.
   - Fix: on `KilledUnit(player)`, TALK 11270 and Swell of Souls 21307 triggered, as the dormant row 1562505 does. Then
     drop `GUIDs`, `FillPlayerList` and the check timer (DECISIONS 3).
2. **Low: a failing Aura of Rot stops Stitches' melee.**
   - Where: `dw:679-688`.
   - The fault: the melee swing is only in the `else` branch. When the timer is due and the cast fails (out of range,
     silenced, casting), every tick retries and he never swings.
   - Fix: `DoMeleeAttackIfReady()` after the branch.
3. **Low: Dodds and Paige are never sent home.**
   - Where: `dw:567-571`, read at Blomberg's summon, before `dw:247-258` stores the guids 3 s later.
   - The fault: Stitches' copies of the guids are always empty, so his death sends no one home (`dw:480-483`). If they never
     fought, they stand at the camp spots until a reset.
   - Fix: at the death, read them from Blomberg's AI, or `FindNearestCreature(888 / 499)` (DECISIONS 8).
4. **Low: a Stitches gone without a death locks Ello for good.**
   - Where: `dw:389-396` and `dw:704`.
   - The fault: the guid stays set, so the count never runs and `m_bCanSummon` stays false, even across Ello's
     `ResetCreature`.
   - Fix: in `UpdateAI`, when the guid finds no creature, clear it and start the 10 min.
5. **Low: the trigger fires for a GM and whispers on every entry.**
   - Where: `dw:34-66`; `MiscHandler.cpp` has no GM test either.
   - The fault: a GM summons the Corrupter, and every walk across the grove's edge whispers again.
   - Fix: return for a GM, and whisper only when he is summoned (DECISIONS 5).
6. **Trivial: CoN may never set its next timer.**
   - Where: `dw:159-171`.
   - The fault: a failed or impossible cast (the random target is a pet, or the cast fails) retries every tick. The guid and
     threat are stored before the cast, so a failed cast's "restore" puts back the same threat. Harmless.
   - Fix: store them only on `CAST_OK`.
7. **Trivial: a possible null dereference.**
   - Where: `dw:316`.
   - The fault: `Killer->GetEntry()` with no null test.
   - Fix: `if (Killer && ...)`.
8. **Trivial: hard-coded English strings.**
   - Where: `dw:56-59` and `dw:184-186`.
   - The fault: the whisper and the emote are hard-coded strings where broadcast texts 11271 and 11270 exist, so there is no
     locale.
   - Fix: `DoScriptText` with the broadcast ids and the whisper chat type.
9. **Doc: the README is wrong about the fallback.**
   - The fault: it says the core gives the creatures their `ai_name` when the module is off. For Stitches, Blomberg, Selkin and
     the Corrupter that is '' (`w0510`), so they would be plain `AggressorAI` units, and they are never spawned anyway.
   - Fix: a sentence per unit.
10. **Low: Ello's ambient say 63 is lost on C++.**
    - Where: `dw:357-401`.
    - The fault: the C++ AI replaces the template's EventAI, and row 26301 says 63 every 120 s on a rows world.
    - Fix: the AI says 63 on the same timer (DECISIONS 4).

A core note, not counted: `esc:336-353` `ResetEscort` was the X-as-Z teleport; it is fixed on 1181dev by 04b0c6e94, and
neither escort here can reach it.

**Rows defects:**
- **RD1 (high):** trigger 4017 and the Corrupter have no rows, so 8735 can never be completed on a rows world (D1-D3, D5).
- **RD2 (medium):** the turn-in of 252 has no Stitches event (D6, D8), and Cutford's dialog runs at every turn-in (D7).
- **RD3 (low):** Felstrom's resurrection has a cast time, and his first body can be looted (D10, D11).

### 8.3 The rows package plan R1

**R1, the rows package `dw-rows`.** The free block is **5500201-5500299**, the block for Duskwood:
- no `55002xx` id is in `sql`, `modules` or `src` on fork/1181dev 639ae9371 (git grep; the only `550xxxx` there is 5505024, a
  spell attribute value);
- no SHEET on any fork/tc/* branch claims a `55002xx` id (Tanaris holds 5500001-5500099, Alah'thalas 5500101-5500199, the
  others are elsewhere);
- every id stays below 16777215 (`generic_scripts.id` and `condition_entry` are mediumint).

Inside it:
- **conditions 5500201-5500219:**

  | Id | Condition |
  |---|---|
  | 01 | QUESTTAKEN 9 8735, incomplete |
  | 02 | MAP_EVENT_ACTIVE 36 5500280 (Stitches walks) |
  | 03 | not 02 |
  | 04 | MAP_EVENT_ACTIVE 36 5500281 (the 10 min after his death) |
  | 05 | not 04 |
  | 06 | and(03, 05): a rows summon is allowed |
  | 07 | or(230121, 02): Cutford's step may run, either the C++ decided or the rows have just started Stitches |
  | 08 | the killed unit is entry 1100 (Selkin), for Stitches' kill event |
  | 09 | the killer is the creature itself, for Felstrom's death |
  | 10 | the Town Crier alive within 400 yd |
  | 11-19 | spare |

- **generic scripts 5500220-5500259:**

  | Id | Script |
  |---|---|
  | 20 | the trigger script |
  | 21 | the Stitches start |
  | 22-30 | Stitches' points 10, 29, 30, 31, 34, 35, 39, 61, 65 |
  | 31-35 | the watchers' runs: Hutchins, Blomberg, Cutford, Selkin's group, Sarys and Corwin |
  | 36 | Blomberg's call |
  | 37 | Stitches' death |
  | 38 | the end of the cooldown |
  | 39-59 | spare |

- **`creature_ai_events` / `creature_ai_scripts` 5500260-5500279.** The Corrupter's rows 1562502-1562505 and Felstrom's 77101
  are kept under their own ids and changed in place.
- **map events 5500280** (Stitches walks, no time limit) **and 5500281** (the cooldown, 600 s); 5500282-5500299 spare.
- **`creature_movement_template` 412 and 1100**, under the creature entries.
- **the quest end script 252**, under the quest's own id. It already holds Cutford's summon, so R1 adds steps to it.
  `quest_end_scripts` and `quest_start_scripts` 8735 are free (checked in the base and every update); R1 needs neither, since
  the trigger carries the Corrupter. `quest_start_scripts` 252 (Sirra's say) is untouched.

One dated update goes in `sql/database_updates/world/` (the next free stamp at build time, after the open packages), with a
copy in `sql/d6/duskwood_as_rows.sql` and its restore file. Each id is deleted before it is inserted, the template updates are
guarded by `script_name` and `ai_name = ''`, and the shared conditions use `INSERT IGNORE`. This is described here in prose;
the SQL is the wip step's. The models are the Westfall and Loch Modan packages (escorts and summons) and Alah'thalas' (an area
trigger with a quest gate).

1. **The trigger (RD1, D1, D3, TC1-TC5):**
   - `areatrigger_generic_script` (4017, 5500220), flags 0x1 (alive only; no 0x2, as the C++ fires for a GM: DECISIONS 5),
     condition 5500201.
   - Script 5500220, in order:
     - end when the nearest 15625 within 350 yd of the player has a loaded script (SCRIPT_LOADED on that buddy; on a C++ world
       the hook has just summoned or found him, so the rows step out);
     - TEMP_SUMMON_CREATURE 10 of 15625 at (-10335.9, -489.051, 50.6233, 2.59373), despawn type 7 (dead), not active, with the
       unique flag at 350 yd from the player (TC4);
     - TALK 11271 as a whisper from the nearest 15625 within 350 yd to the player (chat type whisper). The words equal the C++
       string; a wip check that the broadcast's yell type is overridden by `chatType`.
2. **The Corrupter (D2-D5):**
   - `ai_name` 'EventAI' (inert on C++).
   - 1562503 retimed to the first cast after 6-18 s, then 20-30 s, repeating only on a cast.
   - 1562504 retimed to 10-20 s, then 35-40 s, on a random player of the threat list.
   - 1562501 (the yell on sight) deleted, since the trigger's whisper replaces it.
   - 1562502 kept (aggro, 11269).
   - 1562505 kept (the soul swallow on a player kill: DECISIONS 3).
   - The threat put back (D5): before the CoN cast, THREAT_STORE 98 of the target; when the aura leaves him, the stored threat
     restored (a store mode, or a timed event under the stored guid: a wip check). If the store cannot be read back onto him,
     it is a core gap for the next batch.
3. **The Stitches event (RD2, D6-D8):**
   - **The end script 252.** Its Cutford step gets condition 5500207. A new step at delay 0 does START_SCRIPT 39 5500221.
   - **Script 5500221 starts Stitches:**
     - end on 230121 with Ello as source (a C++ world: the hook already decided);
     - end unless 5500206 (Stitches alive, or the cooldown running);
     - START_MAP_EVENT 61 5500280;
     - TEMP_SUMMON_CREATURE 10 of 412 at (-10277.63, 54.27, 42.2, 4.22), despawn type 7, active (0x2), walk;
     - SET_SCALE 125 to 2.0;
     - START_WAYPOINTS 60 on `creature_movement_template` 412: the 66 points of `swp` copied as points 1-66, with point 0's
       5000 wait;
     - the crier's guid is not needed: the TALK steps name the crier as speaker (`speakerEntry` 468) for the zone yells.
   - **The points' scripts 5500222-5500230:**
     - zone yells 277;
     - the crier's zone yells 89, 90 and 92, under condition 5500210;
     - the summons of the watchers: active, despawn type 7, each with its run script.
   - **The run scripts 5500231-5500235:**
     - Hutchins and Blomberg run to their camp spots, which become their homes (SET_HOME_POSITION 34);
     - Cutford runs to his spot when beyond 40 yd (always, by `swp`), then yells 276;
     - Selkin runs `creature_movement_template` 1100 (25 points, with 300000 at point 13), and the three others JOIN_CREATURE_GROUP
       78 behind him at 4 yd, moving, aggroing and evading together;
     - Sarys and Corwin are summoned and nothing more.
   - **Blomberg's call 5500236** (EventAI on 1000, under 5500202): 3 s after his summon, say 66163; Dodds within 200 yd and
     Paige get MOVE_TO to their spots. They are not sent home later (DECISIONS 8).
   - **Point 65 (5500230):** SET_HOME_POSITION here at o 1.64, the path's end, a random move around the spot (a wip check on
     the command and its radius).
   - **Stitches' fight** (EventAI on 412):
     - spell list 4120 retimed to the first cast at 0 s and then every 3 s (inert on C++: only the rows read it);
     - an aggro event at 25 % chance, yell 278;
     - a kill event under condition 5500208, the crier's zone yell 91.
   - **His death 5500237:**
     - the crier's zone yell 93 under 5500210;
     - every living summoned watcher of the list despawned (by entry and radius, a wip check);
     - END_MAP_EVENT 5500280;
     - START_MAP_EVENT 5500281 with a 600 s limit (ST3).
   - **Every event on the unscripted watchers** is under 5500202, so it stays inert on a C++ world (1.9).
   - **Wip checks:**
     - that the waypoint waits pause in combat (ST15);
     - that a summon despawn type 7 leaves the corpse as the C++;
     - that the map event 5500280 ends if he is removed without a death (item 4 is not copied);
     - on i1, that the end script's Cutford step still runs, and only when the C++ summoned him.
4. **Felstrom (RD3, D10, D11):**
   - 77101's `datalong2` gets CF_TRIGGERED 2 (instant, as the C++).
   - A DEATH event on 771 under condition 5500209: SET_LOOT_BLOCK 110 1.
   - A wip check: the loot block is cleared at the EventAI reset, death included, so the death event must run after that
     reset. If it cannot, ask for a core condition or command in the next batch.
5. **Not copied:**
   - item 1's fault (R1 keeps the intent, per DECISIONS 3);
   - items 2, 3 (DECISIONS 8), 4, 6, 7 and 8;
   - Stitches' 50 yd and hardcore rules (D9, DECISIONS 6);
   - Ello's say per DECISIONS 4.
- **Post-check:** on a rows world `.npc aiinfo` reads `CreatureEventAI` for Ello, Felstrom and the summoned Corrupter, and the
  three cards turn green with the same windows. Their R1 `expect_fail`s are then lifted.

### 8.4 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | TC1 / TC5 on no whisper (rows today) or one too many; TC3 on no 15625 or a wrong spot; TC4 on two guids; TC8 on no 11269; TC9 / TC10 on a wrong first time or spacing (rows' 5-9 s); TC14 on 8735 not complete; ST1 / ST4 / ST5 on no 277 or an early one (a run); ST2 on Cutford missing or coming at the second turn-in (rows today); ST6-ST13 on a missing line or summon; ST14 on no stop at p65; ST16 on too few Aura of Rot lines (rows' 3-11 s); ST21 / ST22 on no 93 or a watcher left; ST26 on no death or two; FE1 on a late copy (rows' cast time); FE3 on a loot window (rows today); FE7 on no loot |
| 2. GM-set vs played | played: the turn-ins, the walks into the trigger, the fights, the loot. GM-set: the hops (`.go creature`, the marked `.go xyz` FALLBACKs to the camp, Darkshire and the Grove), god mode, the reads, the quest premises by `.quest add`, the fragments by `.additem`, the FALLBACK kills (`.aoedamage` for Stitches, the Corrupter and the copy; `.damage` to bring Felstrom near 10 %) |
| 3. places a player cannot reach | none: the camp, Darkshire, the trigger and the Grove are open country; the hop to the Grove becomes a walk once 7.3 finds the way |
| 4. which world | `.npc aiinfo` class of Ello, the Corrupter and Felstrom (W2) |
| 5. shortcut kills | named: `.aoedamage 1100000 10` (the Corrupter, after the fight's casts were read), `.aoedamage 15000 10` (Stitches, after 60 s of One's fight), `.damage` to 9 % and `.aoedamage 2000 10` (Felstrom, the subject being his 10 % hook); each records its count of "dies" lines |
| 6. anchored windows | `a1`, `a2`, `g`, `f`, `k`, `l`, `a3`; `t0`, `y1`, `y2`, `h`, `s31`, `s34`, `c2`, `s39`, `k91`, `c3`, `e`, `k`, `r2`; `d`, `l`, `k2`, each set by an act and inside its step; every wait on a line one mode may not produce is an `until` with a deadline |
| 7. scaled | none: Stitches walks his full road (DECISIONS 2) |
| 8. what the card does not see | the E and U rows (section 3); the threat after the charm; the soul swallow; the camp fight's details (recorded); items 1-10 |
| 9. console errors | `forbid_err` from Setup; "[Duskwood.Stitches] ..." lines are judged (ST20); none expected on C++ |
| 10. staleness | `depends` = `core:modules/mod-zone-duskwood/`, `rows:<stamp of dw-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop to the subject, the same-level premise, god mode, the W2 read and the quest premise; no clear (6.9 to confirm no hostiles at the spots) |
| 12. the lead's faction | One for 252 (Alliance only) and Felstrom (Alliance zone); One with Pali for the neutral 8735 (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead faction.
   - Default: **One** for dw-stitches and dw-felstrom, **One with Pali** for dw-corrupter.
   - Alternative: One alone for dw-corrupter. Then Creature of Nightmare charms the only player, the Corrupter may lose his last
     foe and evade, and TC10 is read but TC11 is not even recorded.
2. The length of dw-stitches.
   - Default: one card, the full road (about 22 min), a watch card with two marked hops and no scaled constant.
   - Alternative: a lab-only scaled walk (Stitches' `speed_walk` raised on an overlay, flagged tested-scaled), or two cards (the
     turn-in, Cutford and the cooldown alone, and a watch card).
3. The soul swallow (D4, item 1).
   - Default: fix the module (`KilledUnit` says 11270 and casts 21307), and R1 keeps 1562505. The C++ is proven wrong by
     `Unit.cpp:1355`.
   - Alternative: the rows equal today's C++. R1 deletes 1562505, and item 1 stays a note.
4. Ello's say 63 (D12, item 10).
   - Default: fix the module: Ello's AI says 63 on the row's timer. R1 changes nothing.
   - Alternative: the rows equal the C++. R1 deletes 26301, and EL1 becomes a forbid on both.
5. The GM and the whisper at the trigger (D15, item 5).
   - Default: the rows copy the C++ (no GM gate, a whisper on each entry). Item 5 stays a note.
   - Alternative: both gate it. The module returns for a GM and whispers only at the summon; R1 sets flag 0x2 and whispers only
     after its summon.
6. Stitches' 50 yd and hardcore rules (D9).
   - Default: ask the next core batch for a hardcore condition, and R1 copies the rule once it exists. The 50 yd rule is not
     copied, as no 1.12 attack reaches 50 yd.
   - Alternative: drop the hardcore rule from the module, and D9 closes as equal.
7. Felstrom's first body on rows (D11).
   - Default: SET_LOOT_BLOCK in his death event, once the wip proves it runs after the death reset.
   - Alternative: a core command or condition in the next batch, if the order cannot be had.
8. Dodds and Paige after Stitches' death (item 3).
   - Default: a note. R1 copies the C++ (they are not sent home).
   - Alternative: fix both. The module finds them at the death, and R1 sends them home in the death script.
9. Module defects 2, 4, 6, 7 and 8.
   - Default: notes. The cards never meet them.
   - Alternative: fix the module (items 2 and 4 change behaviour) and copy each fix to the rows in the same package.

## Counts

60 mechanic rows: M 34, E 12, U 14. 33 of the 34 M are read by a card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (34) | W1, W2, TC1, TC3, TC4, TC5, TC8, TC9, TC10, TC14, ST1, ST2, ST3, ST4, ST5, ST6, ST7, ST8, ST9, ST10, ST12, ST13, ST14, ST16, ST20, ST21, ST22, ST26, FE1, FE2, FE3, FE7, Q3, Q5 |
| E (12) | TC7, TC13, ST15, ST24, ST25, ST28, FE4, FE6, EL2, Q1, Q2, Q4 |
| U (14) | W3, TC2, TC6, TC11, TC12, TC15, ST11, ST17, ST18, ST19, ST23, ST27, FE5, EL1 |

D: 16:

| Class | Count | D |
|---|---|---|
| open | 2 | D9, D12 |
| module wrong | 1 | D4 |
| rows wrong | 8 | D1, D2, D3, D5, D6, D7, D8, D11 |
| accepted | 0 | |
| equal on both | 5 | D10, D13, D14, D15, D16 |

- **Module defects:** 10 items: medium 1 (item 1), low 5 (items 2, 3, 4, 5, 10), trivial 3 (items 6, 7, 8), doc 1 (item 9).
  Plus one core note, not counted.
- **Rows defects:** 3 (RD1 high, RD2 medium, RD3 low).
- **Rows wip:** **needed**. R1 is one package `dw-rows`: ids 5500201-5500299, map events 5500280 and 5500281, the trigger
  script 5500220, and the quest end script 252 under its own id.
- **Old cards:** none of the module's. The Karazhan `a14` cards only pass through (section 2).
- **Open checks:** 11 (6.1-6.11).

New cards: 3:

| Folder | Cards | Lead |
|---|---|---|
| `The-Nightmares-Corruption` | dw-corrupter | One with Pali |
| `Translation-to-Ello` | dw-stitches | One |
| `Commander-Felstrom` | dw-felstrom | One |
