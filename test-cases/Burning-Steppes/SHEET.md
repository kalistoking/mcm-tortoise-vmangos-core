# Burning Steppes (map 0, zone 46): the audit sheet

Opus 5.5, 2026-11-14 (the coverage check of the zone module). Same structure as `test-cases/Westfall/SHEET.md`,
`test-cases/Loch-Modan/SHEET.md` and `test-cases/Wetlands/SHEET.md`. The escort model is Westfall's Daphne and Searing Gorge's
Dorius: an `npc_escortAI` started by a quest accept, with summoned ambushes. The Klinfran model is Winterspring's Artorius:
the sibling script of the same hunter quest 7636, with the same gossip, the same transform and the same Cleaner. The cards'
reviews `test-cases/Westfall/REVIEW-cards.md`, `test-cases/Searing-Gorge/REVIEW-cards.md` and
`test-cases/Winterspring/REVIEW-cards.md` apply here.

the owner’s rule of 2026-11-02 holds: a zone is done like a dungeon, by its module and not by the flat cards. Measure the
C++ first, then make the rows identical. Rows that differ from the C++ are a rows defect unless the C++ is proven wrong
(A16). Row ids (GL4, KL7 ...) are cited in the quotes of the cards to be generated. D-numbers are the parity differences of
section 1.8.

It covers the whole module `modules/mod-zone-burning-steppes`. It registers **two names**, both legacy named scripts
(`bs:641-658`):
- `npc_grark_lorkrub` (Grark Lorkrub 9520). It has three hooks:
  - An `npc_escortAI` (`bs:96-378`).
  - The quest accept hook (`bs:385-396`). The accept of 4121 "Precarious Predicament" (Horde) starts a walk over the 46
    points of `script_waypoint` 9520, from Blackrock Stronghold up to the cliff above it.
  - The dummy effect of Capture Grark 14250 (`bs:398-417`), the Thorium Shackles 11286.
- The walk:
  - Three ambushes, each of which the player must kill:
    - at point 12, 2 Blackrock Ambushers 9522 and 2 Blackrock Raiders 9605;
    - at point 24, 2 Ambushers and 2 Flamescale Dragonspawn 7042;
    - at point 30, 3 Searscale Drakes 7046 that he called at point 28.
  - He says a line at each ambush's start and end, and laughs at point 36.
  - At point 45 High Executioner Nuzrak 9538 and the Shadow of Lexlort 9539 appear. A 23 s dialogue follows. Grark kneels and
    "dies" (a fake death). The escort's group gets 4121's credit, and Grark really dies.
- The capture: below 25 % health he submits, turns faction 85 and evades.
- `npc_klinfran` (Franklin the Friendly 14529, who becomes Klinfran the Crazed 14534). It is a `ScriptedAI` (`bs:441-617`)
  with a gossip hook (`bs:619-634`). While the hunter quest 7636 "Stave of the Ancients" is incomplete, Franklin offers
  "Show me your real face, demon.". The select stops him, and he turns into Klinfran 10 s later. A non-hunter in the fight
  makes him call The Cleaner 14503 and vanish. A hunter fights him for the head 18953: Demonic Frenzy, the Scorpid Sting
  answer, a 20 min despawn.
- The header claims "Quest support: 4224, 4866" and lists `npc_ragged_john` (`bs:17-26`). No such code exists, and Ragged John
  9563 has no `script_name`: a doc defect.

The sheet also covers the base data those hooks lean on:
- the templates, spawns and factions;
- the path;
- the 18 texts;
- Grark's own EventAI rows;
- the capture's spell rows;
- Franklin's path and his Scorpid Sting rows;
- the quest chains 4122 -> 4121 and 7636;
- the escort base `ScriptedEscortAI.cpp`: the 100 yd lost check, the fail, the end, no assist.

**Count:** 61 mechanic rows: M 26, E 13, U 22. 25 of the 26 M are read by a card; W1 is a log read for the lab.
- **Cards: 3 new** (`bp-` prefix, none exist): bp-grark, bp-grark-lost and bp-klinfran.
- **One existing green card covers the capture:** `_general/_world/zone-quest-dummy-spells` Krok 2 (CA2). It stays as it is.
- **No flat card** touches the module.

**The rows today** (fork/1181dev **3f14b1d81**: the base world and every dated update):
- **Grark:**
  - he runs his EventAI (952001 / 952002, the 25 % faction change);
  - the capture runs as rows (`spell_scripts` 14250, green on both modes);
  - nothing starts an escort at the accept of 4121, and quest 4121 has no `StartScript`.
- **On a rows world:**
  - the accept is silent and Grark stays where he stands;
  - **4121 can never be completed**: it is an event quest (`SpecialFlags` 2), and the chain's next quest 4132 has 4121 as its
    previous.
- **Franklin:** he runs EventAI with only the Scorpid Sting answer (`sh:58`). He has no option, no transform and no Klinfran,
  so the head 18953 never drops and 7636 cannot be finished on a rows world.

**A rows wip package is needed:** `bp-rows`. Its plan is in section 8.2:
- free ids **4600001-4600099**, the block reserved for Burning Steppes;
- map event 4600020;
- quest start script 4121.

**D: 16:**

| Kind | Count |
|---|---|
| rows wrong | 10 |
| open | 2 |
| module wrong | 1 |
| equal on both | 3 |

**Defects:**
- **Module defects: 12 items:** low 5, trivial 6, doc 1 (and one core note, not counted).
- **Rows defects: 3:**
  - R1 (high): 4121 has no rows;
  - R2 (high): Franklin and Klinfran have no rows;
  - R3 (trivial): the capture's 25 % edge.

**Lead faction (4.1):**
- **bp-grark and bp-grark-lost play Orko alone,** the level 60 Horde lead:
  - 4122 and 4121 are Horde only (`RequiredRaces` 434);
  - Grark is faction 29 (Orgrimmar), friendly to the Horde;
  - each card needs one player only.
- **bp-klinfran plays One** (neutral content, One by default):
  - Franklin is faction 1194, of no side;
  - 7636 has no race mask, only the Hunter class;
  - the card plays the non-hunter's path, as ws-artorius does.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions are in
section 7.

Sources:

- **C++** = `modules/mod-zone-burning-steppes/` on fork/1181dev **3f14b1d81**, read by `git show`.
  - The module's last commit is **bfc12d0a1** (2026-11-10).
  - This worktree is tc/bp-sheet, off fork tc/cards-new-way 1c5c5e40e.
  - `src/game` last changed in 016b1e47a.
  - It has 660 + 22 lines of C++, the README and the conf:
  - `bs` = `src/burning_steppes.cpp` (660). The parts:
    - The header `bs:17-26`: "Quest support: 4224, 4866", `npc_ragged_john`.
    - Grark's enum `bs:39-75`:
      - the texts -1000873 to -1000890;
      - `SPELL_CAPTURE_GRARK` 14250;
      - the NPCs 9522, 9605, 7042, 7046, 9520, 9538, 9539;
      - `FACTION_FRIENDLY` 35 (never used);
      - `QUEST_ID_PRECARIOUS_PREDICAMENT` 4121.
    - `aOutroDialogue` `bs:83-94`, nine entries {text, speaker, timer}:
      - {-1000882 Grark, 5000};
      - {-1000883 9539, 3000};
      - {-1000884 9539, 5000};
      - {-1000885 9538, 4000};
      - {-1000886 9539, 3000};
      - {-1000887 9539, 3000};
      - {9520 (the fake death), none, 5000};
      - {-1000888 9539, 0};
      - {0}.
    - `struct npc_grark_lorkrubAI : public npc_escortAI` `bs:96-378`:
      - `Reset` `bs:113-126`, only when not escorting:
        - the stall timer to 400000;
        - the kill count to 0;
        - the dialogue off;
        - the drake list cleared;
        - `UNIT_FLAG_NOT_SELECTABLE` removed.
      - `Aggro` `bs:128-132`: -1000890 when not escorting.
      - `MoveInLineOfSight` `bs:134-141`: returns while escorting, so no assist and no aggro on sight.
      - `WaypointReached` `bs:143-206`:
        - point 1: -1000873;
        - point 7: -1000874;
        - point 12: -1000875, a pause, and 2 x 9522 and 2 x 9605 at (-7844 ... -7860, -1507 ... -1521), each
          `TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT` 200 s (`bs:154-162`);
        - point 24: -1000877, a pause, and 2 x 9522 and 2 x 7042 at (-8035 ... -8007, -1216 ... -1222) (`bs:163-171`);
        - point 28: 3 x 7046 at (-7900.1, -1133.1), (-7898.8, -1125.1) and (-7895.6, -1119.5), at z 194, 1-7 yd from
          point 30, with no attack order (`bs:172-176`);
        - point 30: a pause if fewer than 11 summons have died, -1000879, and the listed drakes `AttackStart` the escort's
          player (`bs:177-195`);
        - point 36: emote -1000881 (`bs:196-198`);
        - point 45: the dialogue starts, a pause, and Nuzrak 9538 at (-7532.3, -1029.4, 258.0) and Lexlort 9539 at
          (-7532.8, -1032.9, 258.2) appear, `TEMPSUMMON_TIMED_DESPAWN` 40 s (`bs:199-205`).
      - `StartNextDialogueText` / `DialogueUpdate` `bs:210-246`. After step i, the timer is set from entry i+1 (`bs:238-239`).
        So the real offsets from the start are:
        - 0 s -1000882;
        - 3 s -1000883;
        - 8 s -1000884;
        - 12 s -1000885;
        - 15 s -1000886;
        - 18 s -1000887;
        - 23 s the fake death;
        - the next tick -1000888.
        The loop bound 9 is hardcoded (`bs:212`).
      - `JustDidDialogueStep` `bs:248-283`:
        - at -1000883 Grark kneels;
        - at -1000887 Nuzrak plays emote `ATTACK2HTIGHT`;
        - at 9520 the fake death: health 1, `NOT_SELECTABLE`, idle, stand state dead (`bs:260-274`);
        - at -1000888 the escort's player gets `GroupEventHappens(4121)`, then Grark `DealDamage`s himself to death
          (`bs:275-281`).
      - `JustSummoned` `bs:285-318`: it keeps the guids of Nuzrak and Lexlort and lists the drakes. `m_bIsFirstSearScale` is
        dead code. Every other summon `AttackStart`s the escort's player (`bs:312-316`).
      - `SummonedCreatureJustDied` `bs:320-342`: any summon's death counts. At 4, 8 and 11 kills Grark says -1000876,
        -1000878 or -1000880, resets the stall timer to 400 s and unpauses.
      - `UpdateEscortAI` `bs:360-377`:
        - the dialogue;
        - while paused and escorting, the 400 s stall timer ends in `DisappearAndDie()` (`bs:363-371`);
        - melee only.
        It does not call the base, so he has no spell list.
    - `QuestAccept_npc_grark_lorkrub` `bs:385-396`: for 4121, `Start(false /*walk*/, player, quest)`. There is no instant
      respawn. It returns true only for 4121.
    - `EffectDummyCreature_spell_capture_grark` `bs:398-417`, effect 0 of 14250:
      - above 25.0 % health, nothing;
      - otherwise -1000889 "%s submits.", `SetFactionTemporary(85, TEMPFACTION_RESTORE_RESPAWN)` (the comment says
        `FACTION_FRIENDLY`) and `EnterEvadeMode`.
    - Klinfran's enum `bs:419-435`:
      - `SPELL_FOOLS_PLIGHT` 23504 (never used);
      - `SPELL_DEMONIC_FRENZY` 23257;
      - `SPELL_ENTROPIC_STING` 23260;
      - `EMOTE_FRENZY` 7797 (a broadcast id);
      - `NPC_NELSON_THE_NICE` 14529 (misnamed: 14529 is Franklin the Friendly, and Nelson the Nice is 14536);
      - `NPC_KLINFRAN_THE_CRAZED` 14534;
      - `NPC_THE_CLEANER` 14503;
      - `QUEST_STAVE_OF_THE_ANCIENTS` 7636;
      - the option "Show me your real face, demon.".
    - `struct npc_klinfranAI : public ScriptedAI` `bs:441-617`:
      - `Reset` `bs:458-486`:
        - as 14529: the home and a teleport to his spawn (-8318.19, -993.662, 176.956, 5.65024), waypoint motion, npc flags
          gossip only, the transform timers 10 s and 5 s;
        - as 14534: a 20 min despawn timer if none is set, the hunter guid cleared, Frenzy at 5 s.
      - `Transform` `bs:489-496`: `UpdateEntry(14534)`, home where he stands, idle, `Reset`.
      - `BeginEvent` `bs:498-505`: the hunter guid set, idle, npc flags 0, the transform on.
      - `Aggro` `bs:508-516`. A hunter whose guid is empty or matches claims him; the quest check is commented out. Anyone
        else calls `DemonDespawn`. It is not gated by entry.
      - `JustDied` `bs:518-521`: the home reset to the spawn.
      - `DemonDespawn` `bs:523-550`: The Cleaner 14503 at his spot attacks every living unit on his threat list, then
        `ForcedDespawn`.
      - `SpellHit` `bs:552-559`: on 14277 (Scorpid Sting rank 4) the Frenzy is removed and Entropic Sting 23260 cast on
        himself.
      - `UpdateAI` `bs:561-616`:
        - the point emote at 5 s and the transform at 10 s (`bs:564-584`);
        - the 20 min despawn, alive and out of combat, with no Cleaner (`bs:587-596`);
        - a threat list above 1 calls `DemonDespawn` (`bs:601-602`);
        - Frenzy, then 7797, every 15 s (`bs:604-613`);
        - melee.
    - `GossipHello_npc_klinfran` `bs:619-627`:
      - the option shows if 7636 is `INCOMPLETE`, or for a level 60+ Hunter holding item 51636;
      - the menu text is `GetGossipTextId`.
    - `GossipSelect_npc_klinfran` `bs:629-634`: it closes the menu and calls `BeginEvent`, with no check of the sender or the
      action.
  - `ldr` = `src/mod_zone_burning_steppes_loader.cpp` (22):
    - `ldr:15` reads `mod-zone-burning-steppes.Enable` (default true);
    - `ldr:17` logs "[mod-zone-burning-steppes] disabled by mod-zone-burning-steppes.Enable -- no script registered";
    - `ldr:21` logs "[mod-zone-burning-steppes] Burning Steppes's scripts registered from the module".
  - `conf` = `conf/mod-zone-burning-steppes.conf.dist`: `Enable = 1`.
  - `readme` = `README.md`: taken from the core's `src/scripts/world/burning_steppes.cpp`. It says that unloaded, "the core
    gives the creatures their `ai_name`".
- **Core** (fork/1181dev): `ScriptedEscortAI.cpp` = `esc`:
  - `:30` 2500 ms before the first waypoint;
  - `:136-166` the base `MoveInLineOfSight` (assist), which Grark overrides;
  - `:168-178` `JustDied`: `GroupEventFailHappens`, the escorting guid cleared;
  - `:180-195` `JustRespawned`: faction back to the template's;
  - `:248` waypoints advance only out of combat;
  - `:252-283` the path's end;
  - `:307-327` the lost check every 5 s, while escorting, out of combat and without the quest giver flag: player or group
    dead or beyond 100 yd -> `JustDied(nullptr)` + `ResetEscort`;
  - `:332-349` `ResetEscort`: the quest giver flag back, a teleport to the respawn point, `DisappearAndDie`, a respawn only
    if instant;
  - `:468-527` `Start`: refused in combat (`:470`) or while escorting (`:476`); npc flags 0 (`:513`); walk unless run.

  Other core files:
  - `Player.cpp`:
    - `AddQuest` `:14932`, the accept hook `:14993`, `GiveQuestSourceItemIfNeed` `:15028`;
    - `RewardQuest` `:15194`, which destroys only the `ReqItem`s, so the Shackles stay after 4122;
    - `GroupEventHappens` `:15977` (completes only if `CanCompleteQuest`, the item 11286 included);
    - `GroupEventFailHappens` `:15994` (fails only `INCOMPLETE`);
    - the escorting guid at `:3018`.
  - `Commands.cpp`:
    - `.quest add` `:4110`;
    - `.quest status` `:4228` (the line at `:4276`);
    - `.aoedamage` `:2954` (`AnyAoETargetUnitInObjectRangeCheck`: the player's valid targets);
    - `.respawn` `:4979` (a selected corpse, or with no selection every dead unit in the grid);
    - `.gps` `:6883`.
  - `CreatureAISelector.cpp:44-46`: the script AI comes first.
  - `GameObject.cpp:1278-1284`: a GM is sent what a player is not.
- **Rows**: `sql/` on fork/1181dev. Updates:
  - `w0510` = `database_updates/world/20260510092659_world.sql`, the templates:
    - 9520 `:8232`: 56 elite, 25196 hp, faction 29, npc flags 2, walk 1.1, `unit_flags` 32832, `ai_name` 'EventAI',
      'npc_grark_lorkrub';
    - 9522 `:8234`: 54-55 elite, faction 40;
    - 9605 `:8282`: 59, faction 40, EventAI 960503 (Enrage at 50 %), spell list 96050;
    - 7042 `:7197`: 56-57 elite, faction 103;
    - 7046 `:7201`: 56-58 elite, faction 103;
    - 9538 `:8244`: 60, faction 29;
    - 9539 `:8245`: 58, faction 83;
    - 9563 `:8268`: faction 35, npc flags 3, gossip menu 2061, no script;
    - 14503 `:10206`: 63 elite, faction 14, 'npc_the_cleaner';
    - 14529 `:10232`: 60 elite, 26858 hp, faction 1194, npc flags 1, `gossip_menu_id` 0, 'npc_klinfran';
    - 14534 `:10237`: faction 90, loot 14534, 'npc_klinfran';
    - 14536 `:10239`: 'npc_solenor'.
  - `w0507` = `20260507165648_world.sql`, the quests:
    - 4121 `:3059`: races 434, level 58, min 52, `SpecialFlags` 2, `ReqItemId1` 11286 x 1, reward rep Orgrimmar;
    - 4122 `:3060`: races 434, `SrcItemId` 11286, no objectives;
    - 4224 `:3094`;
    - 4866 `:3275`;
    - 7636 `:4028`: class 4 (Hunter), level 60, the four heads 18952-18955, `SrcItemId` 18708.
    - None has a `StartScript` or `CompleteScript`.
  - `w0516` = `20260516210743_world.sql:2831-2840`: 4121 has `PrevQuestId` 4122, and 4132 has 4121; `:6813`: 7636 has 7633.
  - `rel` = `20260507184157_world.sql`:
    - the enders: (9080, 4121) `:2533`, (9520, 4122) `:2606`, (9563, 4866) `:2646`, (14524, 7636) `:3401`;
    - the givers: (9080, 4122) `:8673`, (9520, 4121) `:8739`, (9563, 4866) `:8778`, (14524, 7636) `:9480`.
    - So Lexlort 9080 (Kargath, Badlands) gives 4122 and Grark ends it; Grark gives 4121 and Lexlort ends it.
  - `sh` = `20261020143700_world.sql` (the spellhit census):
    - `:21-23` the rows sit on the friendly entries, because the AI is made once, at creation;
    - `:35` 14529 gets 'EventAI';
    - `:38` 14534 loses it;
    - `:58` `creature_ai_events` 9026015: 14529, SPELLHIT 8, 14277, repeatable;
    - `:122-123` its scripts: remove 23257, cast 23260 on himself.
  - `qd` = `20261020190500_world.sql` (the zone-quest dummies):
    - `:51` `spell_template` 14250 gains effect 2 = SCRIPT_EFFECT 77, target 38;
    - `:75` condition 9420005;
    - `:84` condition 9420013 (health at most 25 %, type 41, 25, 2, AND the module off, 9420001);
    - `:107-111` `generic_scripts` 9420020: text 4918 "%s submits.", faction 85 until respawn, evade;
    - `:122-123` `spell_scripts` 14250 -> 9420020 under 9420013.
- **Base files** (`sql/base/tw_world_*.sql`):
  - `cre:59` Grark, guid 10, at (-7699.62, -1444.29, 139.871), o 4.2586, respawn 900;
  - `cre:61`:
    - Ragged John, guid 125, at (-7495.02, -2170.95, 165.536);
    - Franklin, guid 4602, at (-8318.19, -993.662, 176.956), respawn 900, `movement_type` 2;
    - Lexlort 9080, guid 6882, at (-6679.48, -2225.47, 278.598) in the Badlands.
    - No 9522, 9605, 9538, 9539, 14534 or 14503 is spawned.
  - `cae:52` / `cas:58` Grark's EventAI. Each event and its script share one id:
    - 952001: HP 25-0 %, once: faction 35, then evade;
    - 952002: TIMER_OOC 120 s, once: faction 29.
  - `swp:44` `script_waypoint` 9520:
    - points 1-46;
    - waits at 1 (4 s), 7 (5 s), 13 (3 s), 25 (3 s), 31 (3 s), 36 (5 s) and 45 (2 s);
    - 1249 yd in all;
    - no `script_escort_data`.
  - `cm` `creature_movement` 4602: Franklin's loop, 145 points, 1248 yd, closed, no waits.
  - `fac:51` the factions:
    - 29: friendly to the Horde, hostile to the Alliance;
    - 85: our 5, friendly 4, hostile 10;
    - 83: Horde-friendly;
    - 40, 103, 90 and 14: hostile to players;
    - 1194: all masks 0;
    - 35: friendly to all.
  - `st:52` the texts -1000873 to -1000890.
  - `bt` the broadcasts 4918 "%s submits." and 7797 "%s goes into a killing frenzy!".
  - `it:170-173` the items:
    - 11286 Thorium Shackles, which casts 14250;
    - 18708 Petrified Bark;
    - 51636 Chomper's Lost Tooth.
  - `ng` `npc_gossip` (4602, 7043): Franklin's menu text.
  - `cl` `creature_loot_template` (14534, 18953, -100): the head, a quest drop.
  - `misc` = `modules/mod-miscellaneous/src/random_scripts_0.cpp:1287-1353`, `npc_the_cleaner`: say -1289010, attack, leave
    on evade.

No `quest_start_scripts` or `quest_end_scripts` row exists for 4121, 4122, 7636, 4224 or 4866, in the base or any update.
Nothing else in `sql/` names 9520, 4121 or 14534's events. `sql/d6` and `sql/wip_updates` have no Burning Steppes file.

## 1. Inventory

### 1.1 Units, texts, quests (map 0)

| Entry | Name | Template | Spawn | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 9520 | Grark Lorkrub | 56 elite, faction 29, npc flags 2 (`w0510:8232`) | guid 10, Blackrock Stronghold, respawn 900 s (`cre:59`) | `npc_grark_lorkrub` (`bs`) | EventAI 952001 / 952002 (`cae:52`) |
| 9522 | Blackrock Ambusher | 54-55 elite, faction 40 | summoned only | none (`AggressorAI`) | the same |
| 9605 | Blackrock Raider | 59, faction 40, EventAI 960503 | summoned only | EventAI | the same |
| 7042 | Flamescale Dragonspawn | 56-57 elite, faction 103 | summoned (and wild spawns by points 22-23) | spell list 70420 | the same |
| 7046 | Searscale Drake | 56-58 elite, faction 103 | summoned (and wild) | spell list 70460 | the same |
| 9538 | High Executioner Nuzrak | 60, faction 29 | summoned only | none | the same |
| 9539 | Shadow of Lexlort | 58, faction 83 | summoned only | none | the same |
| 9080 | Lexlort | | guid 6882, Kargath (Badlands) | not this module's | the same |
| 14529 | Franklin the Friendly | 60 elite, faction 1194, npc flags 1 (`w0510:10232`) | guid 4602, a 145-point loop (`cre:61`, `cm`) | `npc_klinfran` | EventAI 9026015 (`sh:58`) |
| 14534 | Klinfran the Crazed | faction 90, loot 18953 (`w0510:10237`, `cl`) | by the transform only | `npc_klinfran` | the AI of 14529 if ever made (`sh:21-23`) |
| 14503 | The Cleaner | 63 elite, faction 14 (`w0510:10206`) | summoned | `npc_the_cleaner` (`misc`) | the same if `mod-miscellaneous` is loaded (D14) |
| 9563 | Ragged John | faction 35, npc flags 3, menu 2061 (`w0510:8268`) | guid 125 | none (no `script_name`) | the same |

Texts (`st:52`, benilla shows them; all unverified until a first run):

| Id | Speaker | Text | Where |
|---|---|---|---|
| -1000873 | Grark | "I know the way, insect. There is no need to prod me as if I were cattle." | point 1 |
| -1000874 | Grark | "Surely you do not think that you will get away with this incursion. ..." | point 7 |
| -1000875 | Grark | "RUN THEM THROUGH BROTHERS!" | point 12 |
| -1000876 | Grark | "I doubt you will be so lucky the next time you encounter my brethren." | 4 kills |
| -1000877 | Grark | "They come for you, fool!" | point 24 |
| -1000878 | Grark | "What do you think you accomplish from this, fool? Even now, the Blackrock ..." | 8 kills |
| -1000879 | Grark | "On darkest wing they fly. Prepare to meet your end!" | point 30 |
| -1000880 | Grark | "The worst is yet to come!" | 11 kills |
| -1000881 | Grark (emote) | "%s laughs." | point 36 |
| -1000882 | Grark | "Time to make your final stand, Insect." | point 45, f |
| -1000883 | Lexlort | "Kneel, Grark" | f+3 |
| -1000884 | Lexlort | "Grark Lorkrub, you have been charged and found guilty of treason against ..." | f+8 |
| -1000885 | Nuzrak (emote) | "%s raises his massive axe over Grark." | f+12 |
| -1000886 | Lexlort (emote) | "%s raises his hand and then lowers it." | f+15 |
| -1000887 | Lexlort | "End him..." | f+18 |
| -1000888 | Lexlort | "You, soldier, report back to Kargath at once!" | f+23, one tick after the fake death |
| -1000889 | Grark (emote) | "%s submits." | the capture |
| -1000890 | Grark | "You have come to play? Then let us play!" | his aggro out of escort |

Quests:
- **4122 "Grark Lorkrub"** (Horde): from Lexlort 9080 in Kargath. It gives the Shackles 11286, has no objectives and is ended
  at Grark.
- **4121 "Precarious Predicament"** (Horde):
  - from Grark, after 4122;
  - an event quest that needs the Shackles x 1;
  - ended at Lexlort;
  - the next quest, 4132, needs it.
- **7636 "Stave of the Ancients"** (Hunter, no race mask): from 14524 (Silithus, not this module's). It needs four demon
  heads; Klinfran's is 18953.
- **4224 "The True Masters"** and **4866 "Mother's Milk"**: Ragged John's quests, plain data, no code.

### 1.2 The way in and the way

- **Grark:**
  - `.go creature 10` lands at his live spot inside Blackrock Stronghold, among about 25 elites: Blackrock Battlemasters 7029,
    Warlocks 7028, Slayers 7027, Sorcerers 7026 and Gruklash 8979. They are level 55-59, faction 40, and stand 0-35 yd from
    the path's legs 1-11.
  - Their respawn is 500 s, except guids 2571606-2571609 at 300 s and Gruklash at 27000 s.
  - Faction 40 is hostile to players only, not to Grark (faction 29). So they attack Orko, never him.
  - Further along the path:
    - a Greater Obsidian Elemental 7032 (guid 5302) stands 6.5 yd from leg 15;
    - a Scalding Broodling 7048 (3291) is 13.6 yd from leg 21;
    - five Flamescale Dragonspawn 7042 (5556, 5555, 4582, 5484, 5251) are 2.7-22.5 yd from legs 22-23;
    - a Blackrock Drake 3344 is 34 yd from leg 40.
- **The path:**
  - It is 1249 yd. At walk 1.1 (2.75 yd/s) that is about 454 s of walking plus 25 s of waits, before the three fights and
    the 24 s finale.
  - The cumulative distance: point 7 at 93 yd, point 12 at 260, point 24 at 623, point 28 at 756, point 30 at 834,
    point 36 at 991, point 45 at 1249.
  - Point 45 (-7556.53, -1021.74, 253.21) is the cliff above the stronghold.
- **Nuzrak and Lexlort** appear about 25.6 yd east of point 45. That is at the edge of a monster say's 25 yd reach for a
  player standing on Grark (7.4).
- **Franklin:**
  - `.go creature 4602` lands at his live spot on his 145-point loop. The loop runs between x -8315 and -7974 and y -774
    and -1184, at about 2.5 yd/s, so a lap takes about 500 s.
  - Hostiles stand near it:
    - a Searscale Drake 7046 (3303) and a Flamescale Broodling 7049 (3323), 26 and 32 yd from his spawn;
    - a Giant Ember Worg 9697 (3322) 5 yd from point 13;
    - a Flamescale Broodling 7049 (3325) 1 yd from point 28;
    - Firetail Scorpids 9698 by points 17, 27 and 33;
    - dragonkin by point 75;
    - the read covered y > -1700 only; see 6.11.
  - `.aoedamage` must never fire near him: he is neutral (1194), and so a valid target. Any damage is an aggro, and a
    non-hunter's aggro calls The Cleaner (KL10).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader logs one line per start: registered (loaded) or disabled | `ldr:15-21` | none: on a rows world the module is unloaded or `Enable = 0` | none: a console read at world start (6.10) | M | = | none |
| W2 | the world is told apart by `.npc aiinfo` on the subject | `CreatureAISelector.cpp:44-46` | `ai_name` 'EventAI' on 9520 and 14529 | Setup: `.npc aiinfo` with Grark (or Franklin) selected; the class recorded and asserted against the run's world | M | = | bp-grark, bp-grark-lost, bp-klinfran |
| W3 | `module unload` on a running server | `readme` | n/a | none: a console command, not a client's | U | = | none |

### 1.4 Grark's escort, "GL" (quest 4121)

| # | Mechanic | C++ | Rows (today / after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GL1 | the accept of 4121 starts the escort: npc flags 0, walk, first move 2.5 s later | `bs:385-396`, `esc:30`, `esc:513` | none / the start script, MODIFY_FLAGS, START_WAYPOINTS | Start: `.npc info` at acc+1, Grark selected, "npcFlags: 0." | M | D1 | bp-grark, bp-grark-lost |
| GL2 | point 1 (his spawn): -1000873, then 4 s | `bs:147-149`, `swp` | none / point 1's event | Start: -1000873 in the monster-say record in acc+1..acc+9 | M | D2 | bp-grark, bp-grark-lost |
| GL3 | point 7: -1000874, then 5 s | `bs:151-153` | none / point 7's event | Start: -1000874 in acc+25..acc+70 (by reading about acc+41) | M | D2 | bp-grark |
| GL4 | point 12: -1000875, a pause, 2 Ambushers and 2 Raiders attack the player | `bs:154-162`, `bs:312-316` | none / point 12's summons | Ambush 1: -1000875 (mark w1); two `seen 9522` and two `seen 9605` in w1-2..w1+4; `attack start by 9522 on player` / `by 9605` in w1..w1+20 | M | D3 | bp-grark |
| GL5 | 4 deaths: -1000876, the walk resumes | `bs:320-330` | none / the count | Ambush 1: four "dies" lines of 9522 / 9605 (mark k1); -1000876 in k1..k1+3; his move away from point 12 read by `.gps` distance in k1+4..k1+15 | M | D3 | bp-grark |
| GL6 | point 24: -1000877, a pause, 2 Ambushers and 2 Dragonspawn attack | `bs:163-171` | none / point 24's summons | Ambush 2: -1000877 (mark w2) in k1+110..k1+200; two `seen 9522`, two `seen 7042` in w2-2..w2+4; attack starts on player | M | D3 | bp-grark |
| GL7 | 8 deaths: -1000878, the walk resumes | `bs:331-335` | none / the count | Ambush 2: four "dies" (mark k2); -1000878 in k2..k2+3 | M | D3 | bp-grark |
| GL8 | point 28: three Searscale Drakes stand 1-7 yd from point 30, no attack order | `bs:172-176`, `bs:295-309` | none / point 28's summons | Drakes: three `seen 7046` in k2+35..k2+80 (mark d); no `attack start by 7046` from the drakes in d..d+10 is recorded, not judged (the walk passes within 23 yd, 7.5) | M | D3 | bp-grark |
| GL9 | point 30: a pause while fewer than 11 deaths, -1000879, the drakes attack the player | `bs:177-195` | none / point 30's event | Drakes: -1000879 in d+15..d+50 (mark w3); `attack start by 7046 on player` in w3-5..w3+5 (three) | M | D3 | bp-grark |
| GL10 | 11 deaths: -1000880, the walk resumes | `bs:336-340` | none / the count | Drakes: three "dies" of 7046 (mark k3); -1000880 in k3..k3+3; the order of -1000879 and -1000880 recorded (item 2) | M | D3 | bp-grark |
| GL11 | point 36: "%s laughs." | `bs:196-198` | none / point 36's event | Climb: -1000881 in the monster-emote record in k3+40..k3+90 (mark l) | M | D2 | bp-grark |
| GL12 | point 45: -1000882, a pause, Nuzrak and Lexlort appear | `bs:199-205`, `bs:285-294` | none / point 45's summons | Finale: -1000882 in l+80..l+140 (mark f); `seen 9538` and `seen 9539` in f-1..f+3 | M | D4 | bp-grark |
| GL13 | the dialogue: -1000883, -1000884, -1000885, -1000886, -1000887 at f+3, +8, +12, +15, +18; Grark kneels at f+3; Nuzrak's attack emote at f+18 | `bs:83-94`, `bs:210-283` | none / a timed script | Finale: each text in its window (f+2..f+5, f+7..f+10, f+11..f+14, f+14..f+17, f+17..f+20); the stand state and the emote recorded (a shot at f+5) | M | D4 | bp-grark |
| GL14 | f+23: the fake death (health 1, not selectable, stand state dead) | `bs:260-274` | none / R1 | none judged: the wire's health line and the shot recorded | U | D4 | bp-grark (recorded) |
| GL15 | f+23: -1000888 and the escort's group gets 4121 complete | `bs:275-279`, `Player.cpp:15977` | none / QUEST_EXPLORED for the group | End: -1000888 in f+21..f+27 (mark h); the quest log's 4121 complete and `.quest status 4121` "[COMPLETE] - Rewarded: No" at h+2 | M | D4 | bp-grark |
| GL16 | then Grark dies by his own hand; 4121 stays complete | `bs:280`, `esc:168-178`, `Player.cpp:15994` | none / R1 | End: "Grark Lorkrub dies." in the combat log in h-1..h+3 (benilla, unverified for a friendly unit); `.quest status 4121` still "[COMPLETE]" at h+4 | M | D4 | bp-grark |
| GL17 | Nuzrak and Lexlort leave 40 s after they appear | `bs:203-204` | none / the summons' despawn | End: `gone 9538` and `gone 9539` in f+38..f+44 | M | D4 | bp-grark |
| GL18 | a summon out of combat for 200 s vanishes alive | `bs:158-175` | none / the summon's despawn type | none: every summon is fought | U | D3 | none |
| GL19 | paused 400 s without the kills: `DisappearAndDie`, no fail (item 1) | `bs:363-371` | none / R1 (DECISIONS 6) | none: the card kills every wave | U | D3 | none |
| GL20 | out of escort, his aggro line -1000890 | `bs:128-132` | none (R1: an AGGRO text) | none: no Horde can attack him; zone-quest-dummy-spells (One) does not read it | U | D16 | none |
| GL21 | while escorting he neither assists nor aggroes on sight | `bs:134-141` | R1 copies no assist | none judged: nothing on the path is hostile to faction 29 | E | = | none |
| GL22 | he fights back in melee only when struck, and the walk waits while he fights | `bs:373-376`, `esc:248` | the EventAI's plain melee | none: nothing strikes him | U | = | none |
| GL23 | the lost check: the player beyond 100 yd while Grark is out of combat fails 4121; he is put at his spawn and vanishes | `esc:307-327`, `esc:332-349` | none / R1's failure condition and script | Away: the quest log's 4121 failed and `.quest status 4121` "[FAILED]" in acc+15..l+20; `gone 9520` recorded (a real despawn) | M | D5 | bp-grark-lost |
| GL24 | his death during the escort fails 4121 | `esc:168-178` | none / R1 | none: a GM kill of a friendly NPC is a shortcut | U | D5 | none |
| GL25 | no instant respawn: after a fail or the end he returns only at his 900 s respawn | `bs:390`, `esc:345-348`, `cre:59` | the same respawn | none judged: the spacing of the cards (DECISIONS 7) | U | D5 | none |
| GL26 | a second accept while he escorts, or an accept while he fights, does not start | `esc:470-476` | R1: the start script ends while 4600020 runs | none: npc flags 0 hide the quest | U | = | none |
| GL27 | `ResetEscort`'s teleport (`esc:343` reads `NearTeleportTo(fRetX, fRetY, fRetZ, o)` on fork/1181dev: correct) | `esc:332-349` | R1's failure script | not judged; the brief's "X as Z" claim does not hold here, the slip is `esc:574` `GetPosition(fPosX, fPosY, fPosY)` (core note, 8.2) | E | = | none |
| GL28 | a respawn gives back faction 29 | `esc:180-195` | the template | read by zone-quest-dummy-spells Krok 2 (faction not 85 after `.die` / `.respawn`) | E | = | (zone-quest-dummy-spells) |

### 1.5 The capture, "CA" (spell 14250)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CA1 | the Shackles above 25 % do nothing | `bs:404-405` | `qd:84` (condition false) | none judged (zone-quest-dummy-spells notes it) | U | = | none |
| CA2 | at or under 25 %: "%s submits.", faction 85 until respawn, evade | `bs:407-411` | `qd:107-111`, `qd:122-123` (module off only) | zone-quest-dummy-spells Krok 2: the say, "Faction Template: 85." | M | D7 equal | zone-quest-dummy-spells (green both modes, r403 / r413 / r423) |
| CA3 | the edge 25.0-25.99 %: the C++ compares a float (`> 25.0f`), the rows a whole percent | `bs:404` | `qd:84` (type 41) | none ("NOT CHECKED" in zone-quest-dummy-spells) | U | D8 | none |
| CA4 | his own EventAI: at 25 % faction 35 and evade; 120 s out of combat later faction 29 | none on a C++ world (`CreatureAISelector.cpp:44-46`) | `cae:52`, `cas:58` | none judged (zone-quest-dummy-spells holds him at 20-22 % under GM) | U | D6 | none |
| CA5 | faction 29 is friendly to the Horde: no Horde player can bring him to 25 %, so the capture is out of the Horde's play | `w0510:8232`, `fac:51` | the same | none: a data fact (DECISIONS 2) | E | = | none |

### 1.6 Franklin and Klinfran, "KL" (quest 7636)

| # | Mechanic | C++ | Rows (today / after R2) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KL1 | the option while 7636 is incomplete | `bs:621-623` | none / the option under QUESTTAKEN 7636 | Hello: option count 1, "Show me your real face, demon." (benilla, unverified) | M | D9 | bp-klinfran |
| KL2 | the option for a level 60+ hunter holding 51636 | `bs:622` | none / LEVEL + CLASS + ITEM | none: no hunter seat (DECISIONS 1) | U | D9 | none |
| KL3 | no option otherwise | `bs:621-623` | none / the conditions | Without: option count 0 before `.quest add 7636` | M | = | bp-klinfran |
| KL4 | the menu text (npc_gossip 4602 -> 7043) | `bs:625` | the same today; R2's menu keeps 7043 | not judged | E | = | none |
| KL5 | the select: the menu closes, he stops, npc flags 0 | `bs:498-505`, `bs:629-634` | none / MODIFY_FLAGS, MOVEMENT idle | Unmask: a second click at s+3 opens no window; his distance from the select spot under 2 yd from s to s+8 | M | D9 | bp-klinfran |
| KL6 | the point emote at 5 s | `bs:566-575` | none / EMOTE at 5 s | none judged; a shot at s+5 | U | D9 | none (shot) |
| KL7 | the transform at 10 s: 14534, faction 90, home where he stands, idle | `bs:489-496`, `bs:577-583` | none / UPDATE_ENTRY, SET_HOME_POSITION, MOVEMENT idle | Unmask: at the clock mark t = s+8.5, `UnitName('target')` "Klinfran the Crazed" read until s+12 with him kept selected (Winterspring review F1) | M | D9 | bp-klinfran |
| KL8 | Franklin's `Reset`: home and a teleport to his spawn, the path again, the gossip flag | `bs:462-477` | his spawn's own path (`movement_type` 2) | not read: he resets only after a fight, and any non-hunter's fight ends in KL9 | E | D13 | none |
| KL9 | a non-hunter in Klinfran's fight: The Cleaner at his spot attacks every living unit on his list, and he is gone | `bs:508-516`, `bs:523-550` | none / AGGRO under a non-hunter condition: TEMP_SUMMON and DESPAWN | Cleaner: `attack start by 14534 on player` in t..t+4 (else `AttackTarget()` at t+4, `pull=fallback` recorded), then `gone 14534` and `seen 14503` within 2 s of it (mark x); `attack start by 14503 on player` in x..x+3 | M | D10 | bp-klinfran |
| KL10 | the same `Aggro` on Franklin before the transform (not gated by entry): a non-hunter who strikes Franklin calls The Cleaner | `bs:508-516` | none / R2 on 14529 (as the C++) | none: not played | U | D10 | none |
| KL11 | the hunter's claim (the select's guid is cleared by the transform's `Reset`; the quest check commented out) | `bs:482`, `bs:495`, `bs:510` | none / not expressible | none: no hunter seat | U | D11 | none |
| KL12 | a threat list above 1 calls The Cleaner (a hunter's pet counts) | `bs:601-602` | none / a count of fighting players | none: needs a hunter | U | D11 | none |
| KL13 | Demonic Frenzy 23257 at 5 s, then every 15 s, with 7797 | `bs:604-613` | none / a timer rule | none: no hunter fight | U | D11 | none |
| KL14 | Scorpid Sting 14277: Frenzy off, Entropic Sting 23260 on himself | `bs:552-559` | `sh:58`, `sh:122-123` | none: no hunter | U | D12 equal | none |
| KL15 | 20 min after the transform, alive and out of combat, he leaves with no Cleaner | `bs:479-480`, `bs:587-596` | none / an out-of-combat timer | none: 20 min | U | D11 | none |
| KL16 | his death: home reset to the spawn; the head 18953 drops | `bs:518-521`, `cl` | the loot only | none: no hunter | U | D11 | none |
| KL17 | a respawn brings Franklin back (entry 14529, his path, the option) | `Creature.cpp` respawn, `bs:458-477` | the same | Clean: after `.respawn`, `UnitName` "Franklin the Friendly" and option 1 again | M | = | bp-klinfran |
| KL18 | The Cleaner says -1289010, attacks, and leaves when the fight ends | `misc:1287-1353` | the same if `mod-miscellaneous` is loaded (D14) | recorded only (measured by ws-artorius AR17) | E | D14 | none |

### 1.7 The quests, "Q", and Ragged John, "RJ"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | 4122 gives the Shackles at its accept and has no objectives (complete at once) | `w0507:3060`, `Player.cpp:15028` | the same | Setup premise: `.quest status 4122` "[COMPLETE] - Rewarded: No", `GetItemCount(11286)` 1 | E | = | none (premise) |
| Q2 | 4121: Horde only, after 4122, needs the Shackles x 1, an event quest, ended at Lexlort | `w0507:3059`, `w0516:2831-2835`, `rel` | the same | not judged beyond GL15 | E | = | none |
| Q3 | Grark takes 4122 in and offers 4121; the Shackles stay | `rel:2606`, `rel:8739`, `Player.cpp:15194` | the same | Hand-in: `.quest status 4122` "Rewarded: Yes", `GetItemCount(11286)` 1 | E | = | bp-grark, bp-grark-lost (a step) |
| Q4 | 7636: Hunter only, the four heads, `SrcItemId` 18708 | `w0507:4028`, `w0516:6813` | the same | not judged (the card adds it by `.quest add`) | E | = | none |
| Q5 | the credit at -1000888 needs the Shackles in the bags; without them Grark's death right after fails 4121 | `Player.cpp:15977`, `esc:168-178` | the same after R1 | none: the card keeps the Shackles | U | = | none |
| RJ1 | the header's "Quest support: 4224, 4866" and `npc_ragged_john`: no code, no `script_name` | `bs:17-26` | the same | none: nothing to read | E | D15 equal | none |
| RJ2 | Ragged John's quests 4224, 4866 and menu 2061 are plain data on both modes | `w0510:8268`, `rel:2646`, `rel:8778` | the same | none | E | D15 | none |

### 1.8 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the accept of 4121 | npc flags 0, the escort starts | nothing; 4121 and the chain after it can never be done | **rows wrong** (R1) | GL1 |
| D2 | the path and its lines | 46 points, -1000873, -1000874, the laugh | he stands at his spawn | **rows wrong** (R1) | GL2, GL3, GL11 |
| D3 | the three ambushes and the count gate | 4 + 4 + 3 summons, the pauses, the lines at 4 / 8 / 11, the 400 s stall | nothing | **rows wrong** (R1) | GL4-GL10 (GL18, GL19 not played) |
| D4 | the finale | Nuzrak and Lexlort, the dialogue, the fake death, the credit, his death | nothing | **rows wrong** (R1) | GL12-GL17 |
| D5 | the lost check and the fail | the 100 yd rule, the fail, home, vanish, 900 s | nothing | **rows wrong** (R1) | GL23 (GL24, GL25 not played) |
| D6 | his 25 % EventAI | nothing at 25 % without the Shackles | faction 35 and evade at 25 %, faction 29 after 120 s | **open** (DECISIONS 3) | CA4 |
| D7 | the capture | the dummy: submit, 85, evade | 9420020: the same | **equal on both** | CA2 |
| D8 | the capture's edge | submits at 25.0 % and under | submits at a whole 25 (25.0-25.99 %) | **rows wrong** (R3, trivial) | CA3 |
| D9 | Franklin's option, the select, the transform | the option under 7636, the stop, the point, 14534 at 10 s | no option at all | **rows wrong** (R2) | KL1, KL5, KL7 (KL2, KL6 not judged) |
| D10 | the non-hunter's fight | The Cleaner, Klinfran gone | nothing (there is no Klinfran) | **rows wrong** (R2) | KL9 (KL10 not played) |
| D11 | the hunter's fight | the claim, the count, Frenzy, 20 min, the death | nothing | **rows wrong** (R2; the claim not expressible) | KL11-KL13, KL15, KL16 (none played) |
| D12 | the Scorpid Sting answer | Frenzy off, Entropic Sting | `sh:58`: the same | **equal on both** | KL14 |
| D13 | Franklin's reset | a teleport to his spawn and the path from its start, on every `Reset` | he walks back to his path | **module wrong** (trivial, item 11) | KL8 |
| D14 | The Cleaner's script lives in `mod-miscellaneous` | `misc` | the same while that module is loaded; unloaded, a plain faction-14 elite | **open** (the same question as Winterspring's D14, 6.10) | KL18 |
| D15 | Ragged John | no code | no code | **equal on both** | RJ1, RJ2 |
| D16 | his aggro line out of escort | -1000890 | none | **rows wrong** (R1, low) | GL20 |

### 1.9 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1 / R2) | Acts on a C++ world? | Why |
|---|---|---|
| `ai_name` 'EventAI' on 9520 and 14529, `cae:52` 952001 / 952002, `sh:58` 9026015 | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); `.npc aiinfo` prints the class |
| `spell_scripts` 14250 -> 9420020 | no | its condition 9420013 holds "the module is off" (9420001, `qd:75-84`); green on w2 |
| R1's `quest_template.StartScript` 4121 and `quest_start_scripts` 4121 | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` (`Player.cpp:14993` and after); R1's first step ends the script on the shared 230121, as the Loch Modan and Westfall packages |
| R1's `creature_movement_template` 9520 and its MOVEMENT_INFORM events | no | the C++ escort walks `script_waypoint`; the events sit on 9520's EventAI, never made on a C++ world |
| R1's events on the summons (9522, 9605, 7042, 7046: the deaths counted) | **yes, unless gated** | the summons have no module AI and the C++ summons them too; R1's DEATH events run only under MAP_EVENT_ACTIVE 4600020, which only R1's gated start script begins |
| R2's `gossip_menu_option` on 14529's menu | no | the C++ `GossipHello` builds the menu itself (`bs:619-627`) |
| R2's `gossip_scripts` and `creature_ai_events` on 14529 | no | reached only through R2's option and 14529's EventAI, neither present on a C++ world |

Verdict: nothing doubles once R1 carries its gates.

## 2. Existing cards (read)

Searched:
- trt's `Claude outputs/karty/test/*.toml` (492 flat cards);
- every `test-cases/**` card on fork/tc/cards-new-way.

The search terms:
- the place and NPC names: Burning Steppes, Grark, Lorkrub, Klinfran, Franklin, Ragged John, Lexlort, Nuzrak;
- the ids 9520, 9563, 14529, 14534, 14250, 11286, 4121, 4122, 7636, 4224 and 4866.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| `_general/_world/zone-quest-dummy-spells` (Krok 2) | the Shackles on Grark held at 20-22 % by One (Alliance, the only side that can strike him), C++ and rows | **keep** | green on both modes (w1 / w2 r403, r413, r423); it is the capture's card (CA2). Note: it leaves Grark at faction 85 until his respawn, and bp-grark leaves him dead or gone for 900 s; space them on one world (7.3) |
| flat `a27`, `a28`, `a28c`, `a28r`, `b123p`, `b293q5-rune-live-boss` and `test-cases/Blackwing-Lair/_dungeon/a28*` | Molten Core / Blackwing Lair / Blackrock Spire cards that hop to the Burning Steppes entrance of Blackrock Mountain | **keep**, not this module's | a coordinate only; no unit, quest or script of the module |
| `test-cases/Hateforge-Quarry/*` | the instance's exit lands in Burning Steppes | **keep**, not this module's | a landing spot only |
| `test-cases/Blackrock-Spire/**` (several) | "Burning Steppes" in a comment | **keep**, not this module's | text only |
| flat `ar22` | "3412228 hp" matched 4122 | not related | a number |

`test-cases/Grim-Reaches/SHEET.md:379` expects the old z6 pair to retire "when the Darkshore, Burning Steppes, Durotar and
Moonglade sheets carry Kroks 1-4". This sheet does not take over Krok 2: it is green and stays the capture's card. Nothing to
rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (13):
  - GL21 (reading);
  - GL27 (a core note);
  - GL28 (read by zone-quest-dummy-spells);
  - CA5 (a data fact);
  - KL4 (the text);
  - KL8 (never reached in play);
  - KL18 (another module's, measured by ws-artorius);
  - Q1-Q4 (base data; Q1 and Q3 are read as premises);
  - RJ1, RJ2 (no code on either mode).
- **U** (22):
  - W3: a console command.
  - GL14: the fake death is recorded (wire health, a shot), not judged.
  - GL18, GL19: every summon is fought, so no alive despawn and no stall.
  - GL20, GL22: no Horde player can strike him.
  - GL24: his death needs a GM kill of a friendly NPC.
  - GL25: the 900 s return is the cards' spacing.
  - GL26: npc flags 0 hide the quest.
  - CA1, CA3: the capture's card notes them.
  - CA4: the 25 % EventAI is held off by the capture card's GM hold.
  - KL2, KL11-KL16: no hunter seat in the lab.
  - KL6: a one-shot emote has no proven wire record (a shot).
  - KL10: a strike on Franklin is not played (it would end the card's subject).
  - Q5: the card keeps the Shackles.
- **M without a card** (1): W1, a log read for the lab (6.10).

## 4. Party

- **bp-grark and bp-grark-lost: Orko alone** (`party = ["Orko"]`, `group = false`, no `companion`). Orko is the level 60
  Horde lead. trt refuses a second Horde character today, and neither card needs one.
- **bp-klinfran: One alone** (`party = ["One"]`).
- `.god on` in each Setup (god mode is on in every card).
- GM is used only for:
  - the setup: `.gm on/off`, `.god on`, `.go creature`, `.go xyz` hops for the clear, `.quest add 4122` / `.quest add 7636`
    (FALLBACKs: the givers stand in Kargath and in Silithus);
  - the reads: `.npc aiinfo`, `.npc info`, `.quest status`, `.gps`;
  - the named FALLBACK `.aoedamage`;
  - the cleanup.
- These are a player's, with GM off:
  - the turn-in and the accept;
  - the follow;
  - the fights;
  - the run away;
  - the gossip clicks.

### 4.1 Character and faction

| Unit | Role | Faction (`fac`) | For Orko (Horde) | For One (Alliance) |
|---|---|---|---|---|
| Grark Lorkrub 9520 | the escort, 4122's ender, 4121's giver | 29 (Orgrimmar) | friendly; his quests are Horde only (434) | hostile; no quest at all |
| the summons 9522, 9605, 7042, 7046 | the ambushes | 40 / 103 | hostile | hostile |
| Nuzrak 9538 / Lexlort's shade 9539 | the finale | 29 / 83 | friendly | hostile |
| Blackrock Stronghold's elites | trash on the path | 40 | hostile | hostile |
| Franklin 14529 / Klinfran 14534 | the demon | 1194 / 90 | neutral / hostile | neutral / hostile |
| The Cleaner 14503 | the punisher | 14 | hostile | hostile |

Lead faction:
- **bp-grark and bp-grark-lost: Orko.** The quests are Horde only, Grark is an Orgrimmar-faction NPC, and he is hostile to
  the Alliance, so an Alliance lead is attacked and offered nothing.
- **bp-klinfran: One.** Franklin is of no side and 7636 has no race mask: neutral content, One by default. Neither lead is
  a hunter. The card plays the non-hunter's path; the hunter's rows stay U (DECISIONS 1).

## 5. Card plan (3 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| bp-grark | `Grark-Lorkrub` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Hand-in; Start; Ambush 1; Ambush 2; Drakes; Climb; Finale; End | W2, GL1-GL13, GL15-GL17, Q3 | about 13 min |
| bp-grark-lost | `Grark-Lorkrub` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Hand-in; Start; Away | W2, GL1, GL2, GL23, Q3 | about 2 min |
| bp-klinfran | `Klinfran` | One | i1 / i2 / w2 | i3 / w1 | Setup; Without; Hello; Unmask; Cleaner; Clean | W2, KL1, KL3, KL5, KL7, KL9, KL17 | about 1.5 min |

There is one card per subject for both modes: no `-cpp` twin.
- **Telling the modes apart:** W2 in Setup. `.npc aiinfo` with the subject selected; the class is asserted as a premise and
  recorded against the run's world.
- **Known rows fails:** the checks the rows do not meet today carry a per-world `expect_fail` on i3 / w1, naming R1 or R2.
  Each is lifted when its package is applied and its run is green.
- **Module defects:** no check reads one (8.2). They are recorded (the line order of item 2, the timing of item 3), not
  expect-failed.

Expected:
- **bp-grark:**
  - green on C++;
  - **red on rows** today at Start (GL1: "npcFlags: 2."; GL2: no -1000873), expect-failed on i3 / w1 by R1;
  - the later steps are "nelze posoudit" by their premise (no move away from his spawn; no `seen 9522`);
  - green after R1.
- **bp-grark-lost:**
  - green on C++;
  - **red on rows** at Start, expect-failed by R1;
  - Away is "nelze posoudit" by its premise (npc flags 0 at acc+1);
  - green after R1.
- **bp-klinfran:**
  - Without is green on both modes (KL3);
  - **red on rows** at Hello (no option), expect-failed on i3 / w1 by R2;
  - Unmask and Cleaner are "nelze posoudit" by their premise (the option taken);
  - Clean is green on both modes (KL17: Franklin stays Franklin);
  - green after R2.

**Split across worlds:** yes. Each card is one file, run on a C++ world and on a rows world. Map 0 is per world, so the runs
share nothing.

**Within one world:**
- Both Grark cards and zone-quest-dummy-spells use Grark.
- After bp-grark-lost he vanishes, and after bp-grark he lies dead and not selectable. He comes back only at his 900 s
  respawn, and `.respawn` cannot pick a unit that is gone (`Commands.cpp:4979`, Searing Gorge review).
- So per world, in this order (DECISIONS 7):
  1. bp-grark-lost first;
  2. bp-grark at least 900 s later;
  3. zone-quest-dummy-spells at least 900 s after that.
- bp-klinfran shares nothing with them.

**No cut into sub-cards:** an escort cannot start at a later point, and the ambushes come only from the path. The lost check
is cut out into its own short card.

### 5.1 Card spec

Build them with a generator `test-cases/Burning-Steppes/bp_cards.py`. It copies, as they stand:
- the helpers of `test-cases/Westfall/wf_cards.py` and `test-cases/Searing-Gorge/sg_cards.py`:
  - the `.npc aiinfo` read, waited for;
  - `trtwatch` for the monster-say and monster-emote record;
  - the quest accept `trtaccept` and the turn-in;
  - the quest log read;
  - the follow;
  - the marks;
  - the clock `until`s;
  - the combat-log death reads;
  - the named `.aoedamage` FALLBACK with its count;
- the Artorius steps of `test-cases/Winterspring/ws_cards.py`;
- the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py`: `TargetUnit('player')` first, then `.gps`, then a plain wait.

Each card's `[card]`:
- `dungeon = "Burning Steppes"`, `family = "bp"`, `suites = ["Burning-Steppes"]`, `covers = ["modules/mod-zone-burning-steppes/"]`.
- `depends`:
  - `core:modules/mod-zone-burning-steppes/`;
  - the rows update `rows:<stamp of bp-rows>`, once R1 / R2 have their dated update;
  - `trt:crates/trt/`;
  - for bp-klinfran also `core:modules/mod-miscellaneous/` (The Cleaner).
- `[setup]`:
  - the Grark cards: `quests_absent = [4121, 4122]`;
  - bp-klinfran: `quests_absent = [7636]`.
- A header comment naming:
  - the C++ run (i1 / i2 / w2) and the rows run (i3 / w1);
  - the world proof (W2);
  - the `expect_fail`s (R1 or R2 on i3 / w1);
  - the lead faction line. The Grark cards: `Lead faction: Orko (Horde): 4122 and 4121 are Horde only and Grark is an
    Orgrimmar-faction NPC`. bp-klinfran: `Lead faction: One (neutral): Franklin is of no side and 7636 has no race mask`.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject:**
  - `.gm on`, `.god on`, then one `.go creature` to the subject.
  - `TargetByName` (a frame late, then re-read).
  - The premises: alive, within 15 yd and |dz| < 3, not in combat.
  - The `.npc info` reads and `.npc aiinfo` (W2).
  - Then `.gm off`, and **2 s before any `seen` / `gone` check**: a GM is sent units and objects a player is not
    (`GameObject.cpp:1278-1284`), and they leave the client only at the next visibility pass.
- **Server-side quest premises by `.quest status <id>`** with the player selected (`TargetUnit('player')`):
  - the reads are "Quest ID: N - [COMPLETE]", "[INCOMPLETE]" or "[FAILED]" (`Commands.cpp:4276`);
  - never `.quest complete` as a premise;
  - 4122 reads "[COMPLETE] - Rewarded: No" at once, since it has no objective;
  - the quest log read is the player's view beside it.
- **benilla is the client:** the gossip, objective and speaker texts it shows are assumptions until a first run records them.
  Every quote of a text says "benilla, unverified" until then (7.6).
- **A chat forbid needs a chat line in its window:** every step with a chat forbid ends with a `gps_probe` before its last
  mark, so a silent window reads as silence and not as a dead log. Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce.** The rows say none of Grark's lines today, and none of Klinfran's
  happen. So every step uses clock windows from the act's mark (FALLBACK windows, widened from the first C++ run), and the
  later steps fall to "nelze posoudit" by their premise.
- **Places, not gone / seen, for a return of a living unit:** a reset or a `Respawn()` of a living creature sends no wire
  `gone` / `seen`. Read it as a place (a wire move or a `.gps` distance). A real despawn (`DisappearAndDie`,
  `ForcedDespawn`, a summon's timer) does send them.
- **Count "dies" lines only:** a kill by the player prints both "You have slain X!" and "X dies.".
- **A fight step holds melee:** `{ melee = true }` before every long wait in a fight (Loch Modan review F1).
- **Defend without a swing while a foe still runs in.** Swing only once it is in melee reach: CheckInteractDistance 3
  (9.9 yd) is outside melee reach, and the runner refuses the swing.
- **Restart `AttackTarget()`** until a combat-log blow names the target; one call is unreliable.
- **The client refuses `FollowUnit` on a hostile:** Orko follows Grark (friendly), never a summon.
- **Keep the escort's path clear:**
  - the Setup clears the stronghold and the dragonspawn camp first;
  - the waypoint clock runs only while Grark is out of combat (`esc:248`), and nothing on the path is hostile to him;
  - but Orko held in a fight more than 100 yd behind fails the escort (GL23).
- **The named FALLBACK `.aoedamage 20000 30`** (the player's valid targets only; Grark and Nuzrak are friendly to Orko and
  untouched):
  - in each ambush, once 20 s of Orko's own blows have passed with a summon alive, at most once in 5 s;
  - its count is recorded as `bp aoe=<n>`;
  - **never within 60 yd of Franklin** (neutral, a valid target: any damage calls The Cleaner).
- **Hop and walk only on open ground:**
  - a level 60 pulls a hostile from about 23 yd, and a spawn near a walk leg's end pulls within 5 yd;
  - the follow keeps Orko on Grark's own path;
  - Orko's own legs (Away, the finale's stand spot) are picked off the spawns (7.2, 7.4).
- **A rows spell-list tick is 1.25-1.35 s:** windows on summons' spells (none judged) allow for it.
- **Every window hangs on a mark set by the act and ends inside its step.**
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors).

Per card:

- **bp-grark** (Grark guid 10; the quests 4122 and 4121). Lead faction: Orko (Horde), because 4122 and 4121 are Horde only
  and Grark is an Orgrimmar-faction NPC.
  - **Setup.** `trash = "clear"`. The reason: the stronghold's ring of elites (faction 40, 0-35 yd from legs 1-11, respawn
    300-500 s) and the dragonspawn camp by legs 22-23 would hold Orko in fights while Grark walks on (GL23 fails him at
    100 yd).
    - `.gm on`, `.god on`.
    - The clear: `.go xyz` to each spot, then `.aoedamage 20000 55`:
      - S1 Grark's spawn (-7699.6, -1444.3, 139.9): covers legs 1-7 and Gruklash;
      - S2 point 10 (-7763.1, -1536.2, 131.9): legs 8-11;
      - S3 point 17 (-7900.5, -1427.0, 150.3): the elemental 5302 and the broodling 3291;
      - S4 point 22 (-7990.0, -1319.1, 133.7): the five dragonspawn.
      - The wire deaths and the count are recorded.
    - Then `.go creature 10`. Premises:
      - `TargetByName('Grark Lorkrub')`: alive, within 15 yd, |dz| < 3;
      - `.npc info` "npcFlags: 2." and "Faction Template: 29.";
      - if the faction is not 29 (an earlier zone-quest-dummy-spells run left 85), `.die` and `.respawn` with him selected
        (FALLBACK, recorded) and re-read.
    - `.npc aiinfo` (W2).
    - `TargetUnit('player')`; `.quest add 4122` (FALLBACK: its giver Lexlort stands in Kargath, Badlands). Premises:
      `.quest status 4122` "[COMPLETE] - Rewarded: No" (Q1) and `GetItemCount(11286)` 1.
    - `.gm off`, wait 2 s.
    - `forbid_err` from Setup.
  - **Hand-in.**
    - `trtwatch()` armed.
    - Orko opens Grark's dialog (within 4 yd, a click) and turns 4122 in. Read (premise): `.quest status 4122` "Rewarded:
      Yes" and `GetItemCount(11286)` 1 (Q3).
    - Orko accepts 4121 from the same dialog (`trtaccept`), mark acc.
  - **Start.** Checks:
    - `.npc info` at acc+1 with Grark selected: "npcFlags: 0." (GL1; the premise of every later step);
    - `.npc aiinfo` at acc+1: the EscortAI line recorded;
    - `.quest status 4121` "[INCOMPLETE]" (premise);
    - -1000873 in the monster-say record in acc+1..acc+9 (GL2).

    Then Orko follows him (`FollowUnit('Grark Lorkrub')`). Check: -1000874 in acc+25..acc+70 (GL3).
  - **Ambush 1.** Checks:
    - -1000875 in acc+80..acc+150, mark w1 (GL4; the premise of the rest);
    - two `seen 9522` and two `seen 9605` in w1-2..w1+4, and attack starts on the player in w1..w1+20 (GL4).

    Orko stops following, `{ melee = true }`, and waits without a swing until a summon is within melee reach. Then
    `TargetByName` on the nearest summon and `AttackTarget()`, restarted until a blow names it, until four deaths of
    9522 / 9605 are read from the "dies" lines (mark k1). The FALLBACK `.aoedamage` as the rules. Checks:
    - -1000876 in k1..k1+3 (GL5);
    - his `.gps` distance from point 12 more than 5 yd in k1+4..k1+15 (GL5: the walk resumes; he waits 3 s at point 13);
    - `gps_probe` before the step's end.

    Orko follows again.
  - **Ambush 2.** Checks:
    - -1000877 in k1+110..k1+200, mark w2 (GL6);
    - two `seen 9522` and two `seen 7042` in w2-2..w2+4 (GL6);
    - the fight as Ambush 1;
    - four deaths, mark k2;
    - -1000878 in k2..k2+3 (GL7).

    Orko follows again.
  - **Drakes.** Checks:
    - three `seen 7046` in k2+35..k2+80, mark d (GL8);
    - -1000879 in d+15..d+50, mark w3 (GL9);
    - three `attack start by 7046 on player` in w3-5..w3+5 (GL9);
    - Orko fights as before, until three 7046 deaths, mark k3;
    - -1000880 in k3..k3+3 (GL10);
    - any drake attack on Orko before w3 and the order of -1000879 / -1000880 recorded (item 2, not judged).

    Orko follows again.
  - **Climb.** Check: -1000881 in the monster-emote record in k3+40..k3+90, mark l (GL11).
  - **Finale.**
    - At l+5 Orko stops following and walks (trt walk) ahead to the stand spot P (-7544.5, -1025.5, about 255): between
      point 45 and the shades' spot, about 12 yd from each, so the shades' says reach him (7.4).
    - Checks:
      - -1000882 in l+80..l+140, mark f (GL12);
      - `seen 9538` and `seen 9539` in f-1..f+3 (GL12);
      - -1000883 in f+2..f+5, -1000884 in f+7..f+10, -1000885 in f+11..f+14, -1000886 in f+14..f+17, -1000887 in
        f+17..f+20 (GL13);
      - a shot at f+5 (his kneel, eyes).
  - **End.** Checks:
    - -1000888 in f+21..f+27, mark h (GL15);
    - the quest log's 4121 complete in h-1..h+3, and `.quest status 4121` "[COMPLETE] - Rewarded: No" at h+2 (GL15);
    - "Grark Lorkrub dies." in h-1..h+3 (GL16, benilla, unverified) and `.quest status 4121` still "[COMPLETE]" at h+4
      (GL16: the fail did not run);
    - the wire health of 9520 at f+23 recorded (GL14);
    - `gone 9538` and `gone 9539` in f+38..f+44 (GL17);
    - `gps_probe` before the step's end.

    Cleanup (not judged): `.quest remove 4121`; `.additem 11286 -1`.
- **bp-grark-lost** (Grark guid 10). Lead faction: Orko (Horde), the same reason.
  - **Setup.** As bp-grark's. Only S1 and S2 are cleared: Away leaves before point 7.
  - **Hand-in.** As bp-grark's.
  - **Start.** As bp-grark's: GL1, GL2, mark acc.
  - **Away** (premise: "npcFlags: 0." at acc+1).
    - At acc+10 Orko runs (trt walk, run mode) back north-east out of the stronghold to A (-7590.0, -1380.0, about 147). A is
      about 125 yd from point 2, off the stronghold's spawns (7.2, the spot checked against 6.11); mark l at arrival.
    - `.go xyz` to A is the FALLBACK if the walk fails, recorded.
    - Checks:
      - the quest log's 4121 failed in acc+15..l+20, mark x; `.quest status 4121` "[FAILED]" at x+1 (GL23);
      - `gone 9520` in acc+15..l+20, recorded (his `DisappearAndDie`, a real despawn);
      - a forbid of -1000874 in the monster-say record for the step (it needs the walk to point 7) and a `gps_probe` before
        the step's end.

    Cleanup (not judged): `.quest remove 4121`; `.additem 11286 -1`. Grark is back at his spawn only at his 900 s
    respawn (DECISIONS 7).
- **bp-klinfran** (Franklin guid 4602; quest 7636). Lead faction: One (neutral), because Franklin is of no side and 7636 has
  no race mask; the card plays the non-hunter's path.
  - **Setup.**
    - `trash = "none"`. The reason: Franklin walks his own loop, any hop is to his live spot, and `.aoedamage` near him is
      forbidden (he is neutral and any damage calls The Cleaner).
    - `.gm on`, `.god on`, `.go creature 4602`.
    - `TargetByName('Franklin the Friendly')`. Premises: alive, within 15 yd, |dz| < 3, and no hostile within 30 yd of his
      live spot by the base spawns (7.2). If one is, One follows him (he is neutral, so `FollowUnit` holds) until the
      stretch is clean; recorded.
    - `UnitName` "Franklin the Friendly"; `.npc aiinfo` (W2).
    - `TargetUnit('player')`; `.quest status 7636` "[NONE]".
  - **Without.**
    - `.gm off` (mark g). At g+2, `{ click = 4602 }`: a click stops him while the window is open.
    - KL3: option count 0. Close.
  - **Hello.**
    - `.gm on`, `.quest add 7636` (FALLBACK: a Hunter quest from Silithus); `.quest status 7636` "[INCOMPLETE]"; `.gm off`
      (mark g2).
    - At g2+2, `{ click = 4602 }`. KL1: option count 1, its title "Show me your real face, demon." (benilla, unverified).
  - **Unmask.**
    - `SelectGossipOption(1)` (mark s).
    - KL5: at s+3 a second `{ click }` opens no window, and the distance read (`.gps` and his position) moves less than
      2 yd from s to s+8.
    - A chat `forbid` of The Cleaner's say in s..s+8, with the `gps_probe` premise.
    - KL7: clock mark t at s+8.5, with him kept selected (no window on the client's name flip, Winterspring review F1);
      `UnitName('target')` "Klinfran the Crazed" read until s+12.
  - **Cleaner.** KL9:
    - wire `attack start by 14534 on player` in t..t+4. Else `AttackTarget()` at t+4 as the FALLBACK, restarted until a
      blow names him, with `pull=fallback` recorded.
    - Then `gone 14534` and `seen 14503` within 2 s of that (mark x), and `attack start by 14503 on player` in x..x+3.
    - KL18: The Cleaner's say in x..x+3, recorded (unverified text).
  - **Clean.**
    - `.gm on` (mark e). The Cleaner's `gone 14503` in e..e+4 is recorded (its evade).
    - No `gps_probe` from x to the respawn: it would select One, and `.respawn` then refuses. `.respawn` with the gone
      Klinfran as the last selection respawns the grid (`Commands.cpp:4979-5001`); wait 3 s.
    - KL17: `TargetByName('Franklin')`, `UnitName('target')` "Franklin the Friendly"; `.gm off`, a click, option count 1
      while 7636 is held.
    - `.quest remove 7636`, then "[NONE]"; `.additem 18708 -1` (7636's source item).

## 6. Open checks (the lab, read-only)

Eleven points: ten SELECT groups and one log read. Answer them per world in the port notes (maintainer
repo), then add a section 9.x here. Points 1, 2, 3, 4 and 7 decide whether a world can run the cards.

1. The templates as each world has them (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `faction`, `npc_flags`, `unit_flags`, `speed_walk`, `gossip_menu_id`, `loot_id`, `spell_list_id`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (9520, 9522, 9605, 7042, 7046, 9538, 9539, 9080, 9563, 14503, 14529, 14534, 14536);
   ```
   Expected: as `w0510`:
   - 9520: faction 29, npc flags 2, walk 1.1, 'EventAI', 'npc_grark_lorkrub';
   - 14529: faction 1194, npc flags 1, menu 0, 'EventAI', 'npc_klinfran';
   - 14534: faction 90, '', 'npc_klinfran';
   - 9563: no script;
   - 14503: 'npc_the_cleaner'.
2. The spawns, Franklin's loop and the gossip text (1.2, KL4, KL8):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `movement_type` FROM `creature` WHERE `id` IN (9520, 14529, 14534, 9563, 9080, 9522, 9605, 9538, 9539, 14503);
   SELECT COUNT(*), SUM(`waittime`) FROM `creature_movement` WHERE `id` = 4602;
   SELECT * FROM `npc_gossip` WHERE `npc_guid` = 4602;
   ```
   Expected:
   - guid 10 at (-7699.62, -1444.29, 139.871), respawn 900;
   - guid 4602 at (-8318.19, -993.662, 176.956), respawn 900, movement 2;
   - 125 and 6882 as `cre`;
   - no spawn of the summoned entries;
   - 145 points with 0 waits;
   - (4602, 7043).
3. The C++ path (GL1-GL12):
   ```sql
   SELECT COUNT(*), MIN(`pointid`), MAX(`pointid`), SUM(`waittime`) FROM `script_waypoint` WHERE `entry` = 9520;
   SELECT * FROM `script_escort_data` WHERE `creature_id` = 9520;
   ```
   Expected: 46 points, 1-46, 25000 ms of waits; no escort data row.
4. The quests (Q1-Q5, GL15, 4.1):
   ```sql
   SELECT `entry`, `RequiredRaces`, `RequiredClasses`, `MinLevel`, `QuestFlags`, `SpecialFlags`, `PrevQuestId`, `SrcItemId`, `ReqItemId1`, `ReqItemCount1`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (4121, 4122, 4132, 7636);
   SELECT * FROM `creature_questrelation` WHERE `quest` IN (4121, 4122, 7636);
   SELECT * FROM `creature_involvedrelation` WHERE `quest` IN (4121, 4122, 7636);
   ```
   Expected:
   - 4121: 434, `SpecialFlags` 2, prev 4122, `ReqItemId1` 11286 x 1, scripts 0;
   - 4122: 434, `SrcItemId` 11286;
   - 4132: prev 4121;
   - 7636: class 4, `SrcItemId` 18708;
   - the givers and enders as `rel`.
5. Grark's and Franklin's EventAI (CA4, KL14):
   ```sql
   SELECT * FROM `creature_ai_events` WHERE `creature_id` IN (9520, 14529, 14534, 9605);
   SELECT * FROM `creature_ai_scripts` WHERE `id` IN (952001, 952002, 9026015);
   ```
   Expected:
   - 952001 (HP 25-0, once) and 952002 (OOC 120 s, once);
   - 9026015 on 14529 (SPELLHIT 14277);
   - 960503 on 9605;
   - nothing on 14534.
6. The capture rows as applied (CA2, CA3):
   ```sql
   SELECT `entry`, `effect1`, `effect2`, `effectImplicitTargetA2` FROM `spell_template` WHERE `entry` = 14250;
   SELECT * FROM `spell_scripts` WHERE `id` = 14250;
   SELECT * FROM `conditions` WHERE `condition_entry` IN (9420001, 9420005, 9420013);
   SELECT * FROM `generic_scripts` WHERE `id` = 9420020;
   ```
   Expected: as `qd` (effect 2 = 77; 9420013 = health at most 25 AND 9420001; 9420020 = text 4918, faction 85, evade).
7. The id block and the quest script slot are free (8.2):
   ```sql
   SELECT 'gs', COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 4600001 AND 4600099
   UNION ALL SELECT 'cond', COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 4600001 AND 4600099
   UNION ALL SELECT 'cae', COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 4600001 AND 4600099
   UNION ALL SELECT 'cas', COUNT(*) FROM `creature_ai_scripts` WHERE `id` BETWEEN 4600001 AND 4600099
   UNION ALL SELECT 'gm', COUNT(*) FROM `gossip_menu` WHERE `entry` BETWEEN 4600001 AND 4600099
   UNION ALL SELECT 'gmo', COUNT(*) FROM `gossip_menu_option` WHERE `menu_id` BETWEEN 4600001 AND 4600099
   UNION ALL SELECT 'gsc', COUNT(*) FROM `gossip_scripts` WHERE `id` BETWEEN 4600001 AND 4600099
   UNION ALL SELECT 'qss', COUNT(*) FROM `quest_start_scripts` WHERE `id` IN (4121)
   UNION ALL SELECT 'qes', COUNT(*) FROM `quest_end_scripts` WHERE `id` IN (4121, 4122, 7636)
   UNION ALL SELECT 'cmt', COUNT(*) FROM `creature_movement_template` WHERE `entry` IN (9520, 14529);
   ```
   Expected: every count 0.
8. The texts (GL2-GL17, CA2, KL13, KL18):
   ```sql
   SELECT `entry`, `content_default`, `type` FROM `script_texts` WHERE `entry` BETWEEN -1000890 AND -1000873 OR `entry` = -1289010;
   SELECT `entry`, `male_text`, `chat_type` FROM `broadcast_text` WHERE `entry` IN (4918, 7797);
   ```
   Expected: 18 Grark rows as `st:52` (record each `type`: say, yell or emote; the cards read the matching record), and
   -1289010. 4918 "%s submits.", 7797 "%s goes into a killing frenzy!".
9. The loot and the items (KL16, Q1):
   ```sql
   SELECT * FROM `creature_loot_template` WHERE `entry` = 14534;
   SELECT `entry`, `name`, `spellid_1`, `spellcharges_1` FROM `item_template` WHERE `entry` IN (11286, 18708, 18953, 51636);
   ```
   Expected: (14534, 18953, -100). For 11286, record whether its charges consume it, in case Orko or zone-quest-dummy-spells
   uses it: GL15 needs one in the bags.
10. The log read (W1, D14): the world's startup lines, per world:
    - the C++ worlds (i1, i2, w2) print "[mod-zone-burning-steppes] Burning Steppes's scripts registered from the module";
    - the rows worlds (i3, w1) print the disabled line or no line;
    - and whether `mod-miscellaneous` is loaded on each rows world (The Cleaner's script, KL18).
11. The hostiles near the cards' spots: the 300 s guids 2571606-2571609, and anything hostile within 30 yd of:
    - the clear spots S1-S4;
    - the away spot A (-7590, -1380);
    - the stand spot P (-7544.5, -1025.5);
    - Franklin's loop (the base read here covered y > -1700 only).
    ```sql
    SELECT c.`guid`, c.`id`, t.`name`, t.`faction`, c.`position_x`, c.`position_y`, c.`position_z`, c.`spawntimesecsmin` FROM `creature` c JOIN `creature_template` t ON t.`entry` = c.`id` WHERE c.`map` = 0 AND c.`position_x` BETWEEN -8340 AND -7500 AND c.`position_y` BETWEEN -1600 AND -760 AND t.`faction` NOT IN (35, 31, 29, 1194);
    ```

Plus one history question (not a SELECT): zone-quest-dummy-spells' comment says Grark's EventAI 952001 fired "the same on both
worlds" (i1-20261020-180301, i2-20261020-181435). On a C++ world the script AI comes first, so 952001 cannot run there. Which
mode was each world that day? If i2 was a C++ world, something else turned him friendly at 25 %, and CA4 / D6 need a second
look.

## 7. Notes for the first runs, lab questions

1. **The escort's clock** (by reading):
   - from the accept, -1000873 at about acc+3 and -1000874 at about acc+41;
   - point 12 at about acc+107;
   - after each wave: point 24 about 135 s after k1, the drakes about 51 s after k2, point 30 about 29 s after them;
   - the laugh about 60 s after k3, and point 45 about 99 s after the laugh;
   - the finale takes 24 s.

   With three fights of 20-40 s that is about 11-13 min: `timeout = 1080`. The first C++ run records every mark, and the
   windows are narrowed from it.
2. **The clear and the spots.**
   - S1-S4 are waypoints or spawns of the path. The 20000 damage may leave an elite (Gruklash, level 59) alive: a second
     `.aoedamage` at the same spot, recorded.
   - The away spot A and the stand spot P are by reading only (6.11). If either holds a hostile within 30 yd, pick the
     nearest clean spot on the same open ground and note it.
3. **Grark is gone for 900 s** after each Grark card (vanished after bp-grark-lost; dead and not selectable after bp-grark).
   - Run bp-grark-lost, then bp-grark, then zone-quest-dummy-spells, each at least 900 s after the last.
   - A Setup that finds no Grark ("nelze posoudit" by its premise) is a spacing miss, not a red.
4. **The finale's reach.** The shades appear about 25.6 yd from point 45. A monster say reaches about 25 yd, so Orko stands at
   P, between them and Grark. If the first run still misses a shade's line at P, move P 3 yd towards the shades.
5. **The drakes may come early.** The leg 29-30 passes within 23 yd of the three drakes summoned at point 28. If they pull
   Orko before point 30 and he kills them, the count reaches 11 before point 30: -1000880 comes before -1000879, and there is
   no pause at 30 (item 2). The card records the order and does not judge it. Defend without a swing until Grark reaches
   point 30, to keep the C++ order.
6. **benilla texts:** Grark's lines, the gossip option and The Cleaner's say are unverified until the first run. A text that
   differs from `st:52` is recorded and the quote corrected, not judged red.
7. **The Cleaner** needs `mod-miscellaneous` on the rows worlds too (6.10). Unloaded, it is a plain elite: KL9's attack still
   reads, and KL18 is recorded only.
8. **The `.respawn` in bp-klinfran's Clean** relies on an empty or stale server selection (a gone unit). If a run shows
   "select a creature" instead, Franklin comes back only at his 900 s respawn. Then space bp-klinfran 900 s per world and drop
   KL17's read to recorded.
9. Do not run between 02:00 and 03:00 (event 152's map-0 console errors).

## 8. Coverage check (Opus, 2026-11-14)

Independent inventory of the module against the world rows on fork/1181dev 3f14b1d81 and the escort base: two names, five
hooks, 660 + 22 lines of C++, the README and the conf.

### 8.1 Every row to its card

Read by a card:
- W2: all three cards;
- GL1, GL2: bp-grark and bp-grark-lost;
- GL3-GL13, GL15-GL17, Q3: bp-grark;
- GL23: bp-grark-lost;
- KL1, KL3, KL5, KL7, KL9, KL17: bp-klinfran;
- CA2: zone-quest-dummy-spells (green).

No card:
- M: W1 (a log read, 6.10).
- E: GL21, GL27, GL28 (zone-quest-dummy-spells), CA5, KL4, KL8, KL18 (ws-artorius), Q1 (a premise), Q2, Q4, RJ1, RJ2.
- U: W3, GL14 (recorded), GL18, GL19, GL20, GL22, GL24, GL25, GL26, CA1, CA3, CA4, KL2, KL6 (shot), KL10-KL16, Q5.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/bp-module`). None changes what a card judges. Each is a
gameplay note or a clean-up that needs a decision before any change (A16: the C++ is the reference until proven wrong).

1. **Low.** `bs:363-371`: the stall timer. If the summons are not killed within 400 s of a pause, Grark calls
   `DisappearAndDie()`.
   - That is not `JustDied`: 4121 is not failed and the escort is not reset.
   - The player keeps an `INCOMPLETE` 4121 he cannot finish.
   - Grark is gone until his 900 s respawn, and the player's escorting guid stays set until logout (`Player.cpp:3018`).

   Fix: call `JustDied(nullptr)` and `ResetEscort()` as the base's lost check does.
2. **Low.** `bs:320-342`: the count is one shared counter of any summon's death.
   - The drakes summoned at point 28 stand within 23 yd of leg 29-30. If the player kills them before point 30, the count
     reaches 11 early: -1000880 comes before -1000879, and point 30 does not pause.
   - A summon that despawns alive (200 s out of combat, `bs:158-175`) is never counted. The escort stalls into item 1.

   Fix: count per wave, and count a summon's despawn (`SummonedCreatureDespawn`) too.
3. **Low.** `bs:224-246`: the dialogue is off by one. After step i the timer is entry i+1's (`bs:238-239`).
   - The texts come at 0, 3, 8, 12, 15 and 18 s.
   - The fake death comes at 23 s, and the last line, the credit and the death come at the very next tick.
   - Script Dev 2's table (5, 3, 5, 4, 3, 3, 5, 0) means 5 s on each step: about 28 s in all, with 5 s between the fake death
     and -1000888.
   - The loop bound 9 is hardcoded (`bs:212`).

   Fix: set the timer from the step just done, and loop to the table's end.
4. **Low.** `bs:508-516`: Klinfran's `Aggro` is not gated by entry.
   - A non-hunter who strikes Franklin (neutral, a valid target) before any gossip calls The Cleaner, and Franklin vanishes
     for 900 s.
   - The hunter's quest check is commented out, so any hunter, with or without 7636, can claim him.

   Fix: gate on 14534, and restore the 7636 check.
5. **Low.** `bs:601-602`: a threat list above 1 calls The Cleaner. A hunter's own pet in the fight makes it 2, so a hunter
   who plays fair with his pet is punished.

   Fix: count players only, or ignore the claimant's pet.
6. **Trivial.** `bs:409`: the capture sets faction 85 under a comment `FACTION_FRIENDLY` (35, `bs:73`, never used). 85 is
   friendly to the Horde and hostile to the Alliance: for the Alliance (the only side that can strike him) he stays hostile
   after he submits. The rows copied 85 (`qd:107-111`).

   Fix: decide the faction (DECISIONS 2), then one value in both.
7. **Trivial.** `bs:482`, `bs:495`, `bs:500`: `BeginEvent` stores the selecting player's guid, and the transform's `Reset`
   clears it. So the claim always goes to whoever aggroes first, and the stored guid is never used.

   Fix: keep the guid across the transform, or drop it.
8. **Trivial.** `bs:629-634`: `GossipSelect` checks neither the sender nor the action, and a second select re-runs
   `BeginEvent`. Only one option exists, so there is no effect today.

   Fix: check the action.
9. **Trivial.** `bs:295-309`: `m_bIsFirstSearScale` is set and never read. Also unused: `SPELL_FOOLS_PLIGHT` 23504
   (`bs:422`), `FACTION_FRIENDLY` (`bs:73`), and `QUEST_STAVE_OF_THE_ANCIENTS` (only in the commented check).

   Fix: drop them.
10. **Trivial.** `bs:426`: `NPC_NELSON_THE_NICE` = 14529 is Franklin the Friendly. Nelson the Nice is 14536 (`npc_solenor`).

    Fix: rename.
11. **Trivial.** `bs:462-469`: Franklin's `Reset` teleports him to his spawn and restarts his path on every reset: at
    creation, after an evade, after a hunter's fight on the unchanged entry. A player who evades him sees him blink across
    the zone (D13).

    Fix: teleport only after a transform.
12. **Doc.** `bs:17-26`: the header claims "Quest support: 4224, 4866" and `npc_ragged_john`; neither exists anywhere.
    `readme`: "the core gives the creatures their `ai_name`". Grark's 'EventAI' does not run the escort and Franklin's runs
    only the sting answer. So an unloaded module leaves 4121 (and 4132 after it) and Klinfran's head impossible.

    Fix: say so, and name the rows package once it exists.

Item 12 is the doc item. The counts: low 5 (items 1-5), trivial 6 (items 6-11), doc 1 (item 12). That is **12 items**.

A core note (not counted, not this module's). The brief says `ScriptedEscortAI.cpp:343` passes X as Z on `ResetEscort`'s
teleport. On fork/1181dev that line reads `NearTeleportTo(fRetX, fRetY, fRetZ, o)`, which is correct. The real slip is
`esc:574` `GetPosition(fPosX, fPosY, fPosY)`, already noted in the Loch Modan and Westfall sheets; only an error branch reaches
it. Grark's lost path (GL23) uses `ResetEscort`. Nothing here plans around either.

**Rows defects: 3**, in one rows wip package `bp-rows`:
- None exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`.
- **The ids: 4600001-4600099**, the block reserved for Burning Steppes. Checked:
  - no `\b460[0-9]{4}\b` id in `sql/`, `modules/` or `src/` on fork/1181dev. The only match is the proc mask 4601857 in
    `tw_world_spell_proc_event.sql:48`, a flag value, not an id, and outside the block anyway;
  - no `test-cases/*/SHEET.md` claims it. The nearest claims are Arathi Highlands' 4500001-4500099 below, and Blackwing
    Lair's scaled lab ids 4690227 / 4690231 above;
  - the other zones' blocks are all elsewhere: Loch Modan, Ashenvale, Winterspring, Teldrassil, Thunder Bluff, Undercity,
    Silverpine, Western Plaguelands, Westfall, Searing Gorge, Ironforge, Durotar, Moonwhisper Coast, Wetlands and Thousand
    Needles;
  - every id stays at or below 16777215 (`generic_scripts.id` / `condition_entry` are mediumint).
- **Inside the block:**
  - map event **4600020** (the escort) and its failure script **4600021**;
  - conditions 4600002-4600009 and 4600050-4600059;
  - generic scripts 4600010-4600019 and 4600022-4600029;
  - `creature_ai_events` / `creature_ai_scripts` 4600030-4600049 and 4600060-4600069;
  - Franklin's menu **4600001**, its option and `gossip_scripts` 4600070-4600079.
- **The quest start script is 4121**, the quest's own number: a `quest_start_scripts` id must be the quest's entry, or
  `ScriptMgr` logs an ERROR on every boot. No `quest_start_scripts` 4121 exists.
- **The update:**
  - one dated update in `sql/database_updates/world/` (the next free stamp at build time);
  - a copy in `sql/d6/burning_steppes_as_rows.sql` and its restore file;
  - each id deleted before it is inserted;
  - each statement guarded by `WHERE EXISTS (... entry 9520 AND script_name = 'npc_grark_lorkrub')` (R1) or `... entry 14529
    AND script_name = 'npc_klinfran'` (R2);
  - the template and quest updates by `StartScript = 0` / `gossip_menu_id = 0`;
  - the shared conditions by `INSERT IGNORE`.
- Described here in prose; the SQL is the wip step's. The models are `sql/d6/westfall_as_rows.sql` and
  `sql/d6/searing_gorge_as_rows.sql` (an escort started by a quest accept, its summons, their lines). For R2 the model is
  Winterspring's R1 for Artorius (its section 8.2).

- **R1 (high): 4121 has no rows** (D1-D5, D16; D6 per its decision). The package:
  1. Quest 4121 gets `StartScript` 4121. Its `quest_start_scripts` 4121:
     - first, end the script on the shared 230121 ("the C++ runs"), and while 4600020 already runs (condition 4600002 =
       MAP_EVENT_ACTIVE 36 4600020, GL26) or Grark is in combat;
     - then remove the quest giver flag (MODIFY_FLAGS, GL1);
     - START_MAP_EVENT 61 4600020, with no time limit;
     - the failure condition 4600004 = "Grark is dead, or the starter is dead or beyond 100 yd while Grark is out of combat"
       (an OR of 230130 and an AND of 230126 with 999, condition 4600003), and the failure script 4600021;
     - walk;
     - START_WAYPOINTS 60 on his own `creature_movement_template`, the first move after 2500 ms (GL1).
  2. `creature_movement_template` 9520: points 1-46 of `swp` with their waits (4 s at 1, 5 s at 7, 3 s at 13, 25 and 31, 5 s
     at 36, 2 s at 45).
  3. The points' events: EventAI MOVEMENT_INFORM 29 on 9520 under 4600002 (a wip check: the inform key is the point less
     one in the template's numbering):
     - point 1: -1000873;
     - point 7: -1000874;
     - point 12: -1000875, a stop (MOVEMENT idle, or a waypoint pause: a wip check), and generic script 4600011 (four
       TEMP_SUMMON_CREATURE 10 at `bs:158-161`'s spots, despawn type out-of-combat 200 s, attacking the starter);
     - point 24: -1000877, a stop, 4600012 (`bs:167-170`);
     - point 28: 4600013, the three drakes at `bs:173-175`, no attack;
     - point 30: a stop while the count is under 11 (condition on the map event data), -1000879, and the drakes attack the
       starter (a script on each drake by its MAP_EVENT target: a wip check);
     - point 36: -1000881;
     - point 45: a stop and generic script 4600014, the finale (item 5).
  4. The count: EventAI DEATH 6 on 9522, 9605, 7042 and 7046 under 4600002 (inert on a C++ world: 4600020 never starts
     there). Each adds 1 to map event data slot 0 (SET_MAP_EVENT_DATA 65, add). At 4, 8 and 11 (conditions 4600050-4600052
     on the slot) Grark says -1000876, -1000878 or -1000880 and the walk resumes (START_WAYPOINTS from the next point, or the
     pause cleared: the wip check of item 3). The wild 7042 / 7046 of the zone count too, as any summon does in the C++
     (DECISIONS 5).
  5. The finale 4600014, timed as the C++ really is (DECISIONS 4):
     - at 0, -1000882 and the two summons (9538, 9539; TIMED_DESPAWN 40 s);
     - at 3, -1000883 by 9539 and Grark kneels (SET_STAND_STATE);
     - at 8, -1000884;
     - at 12, -1000885 by 9538;
     - at 15, -1000886;
     - at 18, -1000887 and 9538's emote ATTACK2HTIGHT;
     - at 23, the fake death: health 1 (a wip check: a script command that sets health, or `.damage`-like DEAL_DAMAGE),
       `UNIT_FLAG_NOT_SELECTABLE` (MODIFY_FLAGS), MOVEMENT idle, stand state dead;
     - at 23.1, -1000888 by 9539, QUEST_EXPLORED 7 for 4121 with the group (`datalong3` 1, `GroupEventHappens`, GL15),
       END_MAP_EVENT 62 4600020 in success, and Grark killed (DEAL_DAMAGE to his health, or KILL; a wip check), keeping
       his 900 s respawn.
  6. The stall (DECISIONS 6): a map event timer of 400 s from each stop, restarted at each count step. At its end Grark
     disappears with no fail, as the C++ (item 1 copied), unless DECISIONS 6 takes the fix.
  7. The failure script 4600021 (GL23-GL25):
     - FAIL_QUEST 70 for 4121 (`GroupEventFailHappens`);
     - the quest giver flag back;
     - a teleport to his spawn;
     - he despawns with his normal 900 s respawn (no instant respawn, as `bs:390`).
     - When dead, he keeps his corpse.
  8. His aggro line (D16): EventAI AGGRO 4 on 9520 under "4600020 not active": -1000890.
  9. No assist (GL21): none written.
  10. Wip checks:
      - the inform key;
      - the stop and resume of a waypoint path;
      - the summon's despawn-type field;
      - the drakes' attack order;
      - the health-1 command;
      - on i1, that the accept of 4121 never starts 4600020.
  - Not copied: the item 2 order quirk beyond what the shared count already gives.
- **R2 (high): Franklin and Klinfran have no rows** (D9-D11). The package:
  1. `creature_template` 14529: `gossip_menu_id` 4600001. It keeps 'EventAI' and its `script_name`; the AI made for 14529 is
     the one Klinfran keeps (`sh:21-23`).
  2. `gossip_menu` 4600001 with text 7043 (KL4: the same text as `ng`).
  3. `gossip_menu_option` (4600001, 0): "Show me your real face, demon.", `option_id` 1, `npc_option_npcflag` 1,
     `action_menu_id` -1, `action_script_id` 4600070, and `condition_id` 4600053. 4600053 = QUESTTAKEN 9 7636 incomplete,
     OR (LEVEL >= 60 AND CLASS hunter AND ITEM 51636; 4600054-4600056).
  4. `gossip_scripts` 4600070 (source Franklin, target the player):
     - delay 0: MODIFY_FLAGS npc flags, remove gossip; MOVEMENT 20 idle;
     - delay 5: EMOTE 1, 25 (`EMOTE_ONESHOT_POINT`);
     - delay 10: UPDATE_ENTRY 27, 14534; SET_HOME_POSITION 34 (where he stands); MOVEMENT 20 idle.
  5. `creature_ai_events` on 14529. Each has its script of the same id:
     - 4600060: AGGRO 4, condition 4600057 (the attacker is not a hunter): TEMP_SUMMON 10 14503 at his position (20 min,
       attacking the invoker); SET_HOME_POSITION to the spawn; DESPAWN_CREATURE 18. On both entries, as the C++.
     - 4600061: TIMER_IN_COMBAT 5000, repeat 15000: CAST 23257 on himself, then text 7797, condition 4600058 (entry 14534).
     - 4600062: TIMER_IN_COMBAT 1000 / 1000: the script of 4600060 when two fighting players are within 40 yd (condition
       4600059). This is the closest rows form of "a threat list above 1".
     - 4600063: TIMER_OOC once, 1200000: DESPAWN_CREATURE, condition 4600058 (the C++ counts from the transform, the rows
       from the last time out of combat: part of D11).
     - 4600064: DEATH: SET_HOME_POSITION to the spawn (KL16).
  6. Not expressible: the hunter's claim by guid (KL11) and the pet rule (item 5). The rows' count of fighting players makes
     a pet harmless, which is item 5's fix: DECISIONS 9.
  7. Wip checks:
     - whether `gossip_menu` 4600001 with the text keeps Franklin's greeting on a rows world;
     - whether UPDATE_ENTRY keeps the AI made for 14529 (Winterspring's R1 proves the same pattern).
- **R3 (trivial): the capture's edge** (D8). Make 9420013's health test strictly under 25.0 % if type 41 can say so.
  Otherwise use 24 with a wip check that the edge is then 24.0-24.99 % against the C++'s 25.0. This changes one row of `qd`:
  it is the rows package's, and the zone-quest-dummy-spells card is rerun on both modes after it.
- **Post-check:**
  - on a rows world `.npc aiinfo` reads `CreatureEventAI` for Grark and Franklin;
  - bp-grark, bp-grark-lost and bp-klinfran turn green with the same windows, and their R1 / R2 `expect_fail`s are lifted;
  - zone-quest-dummy-spells stays green on both.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | GL1 on "npcFlags: 2." (rows today); GL2-GL13 and GL15-GL17 on a missing line, summon or credit (rows today; a broken count on C++); GL16 on a FAILED 4121; GL23 on no fail; KL1 on no option (rows today); KL3 on an option without the quest; KL5 on a second window or a move; KL7 on no name change; KL9 on no Cleaner; KL17 on Klinfran left |
| 2. GM-set vs played | (the characters: 4.1) played: the turn-in, the accept, the follow, the fights, the run away, the gossip clicks; GM-set: the hops, the clear, god mode, the reads, the `.quest add`s (givers far away), the named `.aoedamage`, the `.respawn` |
| 3. places a player cannot reach | none: the stronghold, the path and the cliff are Grark's own way; A and P are open ground (6.11) |
| 4. which world | `.npc aiinfo` class of Grark / Franklin (W2) in each card's Setup |
| 5. shortcut kills | the named `.aoedamage` FALLBACK in the ambushes, counted; the clear in Setup; no `.die` of a subject except the faction-85 FALLBACK |
| 6. anchored windows | acc, w1, k1, w2, k2, d, w3, k3, l, f, h, x (lost), g, g2, s, t, x, e: each set by the act and inside its step; clock windows only where a mode stays silent (no `wait_for`) |
| 7. scaled | none: the full path, waits, fights and finale are played |
| 8. what the card does not see | the E and U rows (section 3); the kneel and the fake death (a shot, the wire health); the line order (recorded); items 1-12 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("Script not found" on a rows world is the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-burning-steppes/`, `rows:<stamp of bp-rows>`, `trt:crates/trt/` (bp-klinfran also `core:modules/mod-miscellaneous/`) |
| 11. Setup does only its subject | the Grark cards: an AoE clear of the trash on the path (it holds the escort), then one hop to Grark; the quests by `.quest add 4122` and Grark's own dialog. bp-klinfran: one hop to Franklin, no clear (forbidden near him) |
| 12. the lead's faction | Orko (Horde) for the Grark cards: the quests are Horde only, Grark an Orgrimmar NPC hostile to the Alliance. One for bp-klinfran: Franklin of no side, 7636 without race mask (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead factions.
   - Default: **Orko** alone for bp-grark and bp-grark-lost; **One** for bp-klinfran (the non-hunter's path). The hunter
     rows (KL2, KL11-KL16) stay U.
   - Alternative: Rogo for the Grark cards (the same plan). A hunter seat for the lab would measure Klinfran's fight and
     head; none exists.
2. Grark's spawn faction 29 (CA5, item 6): it is friendly to the Horde, so the Horde never captures him, and the capture is
   only the Alliance's.
   - Default: record it. No data change in this zone's package; both modes are equal, and the capture card is green.
   - Alternative: a world-data fix (a Blackrock faction, so the Horde must beat him to 25 % before 4122's turn-in, as the
     quest text implies). It changes both modes, needs its own task, and reruns zone-quest-dummy-spells with Orko.
3. His 25 % EventAI 952001 / 952002 on rows (D6, CA4).
   - Default: keep them. They act only on rows and only when a non-Horde player strikes him; the capture card is green with
     them.
   - Alternative: R1 disables them (a condition never true), so the rows match the C++ at 25 % exactly.
4. The finale's timing (item 3, GL13).
   - Default: R1 copies the C++'s real timing (0 to 23 s, the last line one tick after the fake death); the cards' windows
     follow it.
   - Alternative: fix the module to Script Dev 2's 28 s, and R1 the same; the windows move by 5 s.
5. The kill count (item 2).
   - Default: R1 copies the C++ (one shared count of the summons' deaths; on rows, the zone's wild 7042 / 7046 deaths count
     too while the event runs).
   - Alternative: per-wave counts in both the module and R1.
6. The stall (item 1).
   - Default: R1 copies the 400 s disappear without a fail.
   - Alternative: fix both to fail and reset.
7. The spacing of the Grark cards (GL25).
   - Default: per world, bp-grark-lost first, bp-grark at least 900 s later, zone-quest-dummy-spells at least 900 s after
     that. A Setup without Grark is a spacing miss.
   - Alternative: drop bp-grark-lost (GL23 to U). The lost rule is the escort base's, already measured by the Loch Modan,
     Westfall and Searing Gorge cards; R1's failure script would then go unmeasured.
8. The ambush FALLBACK.
   - Default: `.aoedamage 20000 30` once 20 s of Orko's own blows have passed with a summon alive, counted.
   - Alternative: no FALLBACK. Orko kills each wave alone: slower, and the 200 s alive despawn can then stall the escort
     (item 2).
9. Klinfran's hunter rules on rows (KL11, KL12, item 5).
   - Default: R2 calls The Cleaner on any non-hunter's aggro and on two fighting players within 40 yd. The guid claim is
     not copied, and a pet never counts (item 5's fix, on rows only until the module takes it).
   - Alternative: a new core condition "the claimant by guid", shared with Winterspring's Artorius.
10. Module defects 1-12.
    - Default: notes. R1 copies items 1-3 as the C++ behaves (DECISIONS 4-6), and the cards never meet the others.
    - Alternative: fix the module (items 1-5 change behaviour) on `fix/bp-module`, and copy each fix to the rows in the same
      package.

## Counts

61 mechanic rows: M 26, E 13, U 22. 25 of the 26 M are read by a card (CA2 by the existing zone-quest-dummy-spells); W1 has
none (a log read). Q1 and Q3 (E) are read as premises too.

| Class | Rows |
|---|---|
| M (26) | W1, W2, GL1, GL2, GL3, GL4, GL5, GL6, GL7, GL8, GL9, GL10, GL11, GL12, GL13, GL15, GL16, GL17, GL23, CA2, KL1, KL3, KL5, KL7, KL9, KL17 |
| E (13) | GL21, GL27, GL28, CA5, KL4, KL8, KL18, Q1, Q2, Q3, Q4, RJ1, RJ2 |
| U (22) | W3, GL14, GL18, GL19, GL20, GL22, GL24, GL25, GL26, CA1, CA3, CA4, KL2, KL6, KL10, KL11, KL12, KL13, KL14, KL15, KL16, Q5 |

D: 16:

| Class | Count | D |
|---|---|---|
| open | 2 | D6, D14 |
| module wrong | 1 | D13 |
| rows wrong | 10 | D1, D2, D3, D4, D5, D8, D9, D10, D11, D16 |
| accepted | 0 | |
| equal on both | 3 | D7, D12, D15 |

Module defects: **12 items**: low 5 (items 1-5), trivial 6 (items 6-11), doc 1 (item 12). There is also one core note (not
counted).

Rows defects: **3**: R1 high, R2 high, R3 trivial.

Rows wip: **needed**. One package `bp-rows`:
- ids 4600001-4600099;
- map event 4600020;
- quest start script 4121;
- Franklin's menu 4600001.

Old cards: zone-quest-dummy-spells (Krok 2, the capture): keep. Six flat cards and the Blackwing Lair, Hateforge and Blackrock
Spire folders only name the zone: keep, not this module's (section 2).

Open checks: 11 (6.1-6.11), plus one history question.

New cards: 3:

| Folder | Cards | Lead |
|---|---|---|
| `Grark-Lorkrub` | bp-grark, bp-grark-lost | Orko |
| `Klinfran` | bp-klinfran | One |
