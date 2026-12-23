# Un'Goro Crater (map 1, zone 490): the audit sheet

Opus 5.5, 2026-11-15 (EPIC10 zone sheet). Same structure as `test-cases/Moonwhisper-Coast/SHEET.md`, `test-cases/Darkshore/SHEET.md`
(the follower and escort model), `test-cases/Westfall/SHEET.md` and `test-cases/Loch-Modan/SHEET.md`. the owner’s rule of
2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards. Measure the C++ first, then make the rows
identical. Rows that differ from the C++ are a rows defect unless the C++ is proven wrong (A16). Row ids (AM3, RG6 ...) are
cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.9.

It covers the whole module `modules/mod-zone-ungoro-crater`: **seven** registrations (`uc:932-974`), none of them dead:
- `npc_ame01`: the AI and quest-accept hook of A-Me 01 9623, an escort (`npc_escortAI`) for quest 4245 "Chasing A-Me 01"
  (`uc:34-127`). She walks 40 points to Karna Remtravel and says three lines on the way, plus a random line when a creature
  attacks her.
- `npc_ringo`: the AI and quest-accept hook of Ringo 9999, a follower (`FollowerAI`) for quest 4491 "A Little Help From My
  Friends" (`uc:129-373`). He faints on the way and wakes from Spraggle's Canteen. At Spraggle Frock 9997 he completes the quest,
  then plays an 8-line end show and vanishes.
- `at_scent_larkorwi`: an `AreaTriggerScript` on 16 triggers (1726-1740, 1766) for quest 4291 "The Scent of Lar'korwi"
  (`uc:375-401`). It summons a Lar'korwi Mate 9683 at the trigger, with a 60 s cooldown per trigger. It always returns false.
- `mob_captured_felwood_ooze`: the AI of the Captured Felwood Ooze 10290, released by Horde quest 4642 "Melding of Influences"
  (`uc:403-454`). It walks to the nearest Primal Ooze and casts Merging Oozes 16032; the core then summons a Gargantuan Ooze.
- `npc_simone_the_inconspicuous` (AI and gossip), `npc_simone_seductress` and `npc_precious_the_devourer` (AIs)
  (`uc:456-930`). This is Simone's part of the Hunter quest 7636 "Stave of the Ancients": a gossip option, a transform into a
  demon, a one-on-one fight for a Hunter, and The Cleaner for anyone else.

The sheet also covers the base data the scripts lean on:
- the quests 4243-4245, 4492 / 4491, 4290-4292, 4642 and 7636;
- the texts -1000416..-1000451 and -1000652 and their broadcast twins;
- `script_waypoint` 9623; the 16 trigger rows;
- spells 15591, 16031, 16032 and 23205-23207 / 23504;
- the Seductress's EventAI row of update 20261020143700;
- Simone's gossip page.

**Count:** 68 mechanic rows: M 33, E 11, U 24 (32 of the 33 M are read by the seven new cards; W1 is a log read for the lab).
**Cards: 7** new (`ug-` prefix, none exist): ug-ame, ug-ame-lost, ug-ringo, ug-ringo-lost, ug-larkorwi, ug-ooze, ug-simone. No
old card touches the module.

**Rows today.** On a rows world every scripted unit falls to a core default AI (`ai_name` '' on 9623, 9999, 10290, 14527;
'EventAI' on 14533 since 20261020143700):
- 4245 and 4491 can never be completed. Both are event quests (`SpecialFlags` 2) that only a script credits, and accepting them
  does nothing. 4491 then fails at its 1500 s limit;
- the 16 triggers summon nothing. 4291 can still be done on the one static mate 216907 (respawn 25 s);
- the captured ooze stands where it was released. No Gargantuan Ooze is ever spawned (none is placed), so 12291 never drops
  and 4642 cannot be completed;
- Simone has no gossip option and walks without Precious (14528 has no spawn; the C++ summons it). 7636's head 18952 cannot
  drop.

**D: 15** (rows wrong 8, open 1, module wrong 1, accepted 1, equal on both 4).
**Module defects: 13 items** (medium 3, low 5, trivial 3, doc 2).
**Rows defects: 3** (R1 high: the whole module, a rows package specified in 8.2 in the free id block **5500801-5500899**; R2
low: three end-show emotes and four C++ lines have no matching broadcast text; R3 trivial: the header of 20261020143700).

**Lead faction (4.1).** Five cards play **One** alone (Alliance): 4245, 4491 and 4291 are neutral quests from faction-35 givers,
and 7636 is a class quest any faction can hold. **ug-ooze plays Orko alone** (Horde): 4642 is Horde only (`RequiredRaces` 434).
No card needs a second player.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.

Sources:

- **C++** = `modules/mod-zone-ungoro-crater/` on fork/1181dev **82869d30e**, read by `git show`. This worktree is tc/ug-sheet off
  fork tc/cards-new-way e8d3febdc. The module's last change is bfc12d0a1 (2026-11-10).
  - `uc` = `src/ungoro_crater.cpp` (976 lines), namespace `mod_zone_ungoro_crater`:
    - header `uc:17-26`: `SDComment` "Quest support: 4245, 4491"; `ContentData` lists `npc_ringo` only (doc defect 12);
    - A-Me: enum `uc:38-48` (texts -1000446..-1000451, quest 4245); `npc_ame01AI : npc_escortAI` `uc:50-107` (`JustRespawned`
      `uc:59-63`, `WaypointReached` `uc:65-81`, `Aggro` `uc:83-106`); `QuestAccept_npc_ame01` `uc:109-122`;
    - Ringo: enum `uc:133-160` (texts -1000416..-1000433, spell 15591, quest 4491, Spraggle 9997); `npc_ringoAI : FollowerAI`
      `uc:162-353` (`Reset` `uc:175-182`, `MoveInLineOfSight` `uc:190-208`, `SpellHit` `uc:210-214`, `SetFaint` `uc:216-242`,
      `ClearFaint` `uc:244-269`, `UpdateFollowerAI` `uc:271-352`); `QuestAccept_npc_ringo` `uc:360-373`;
    - the trigger `uc:375-401`; the captured ooze `uc:403-454`;
    - Simone: enum `uc:456-474`; Precious the Devourer `uc:480-552`; the Seductress `uc:558-782`; the Inconspicuous
      `uc:788-905`; her gossip `uc:907-925`;
    - registrations `uc:932-974`.
  - `ldr` = `src/mod_zone_ungoro_crater_loader.cpp` (22 lines): `ldr:15` reads `mod-zone-ungoro-crater.Enable` (default true);
    `ldr:17` "[mod-zone-ungoro-crater] disabled by mod-zone-ungoro-crater.Enable -- no script registered"; `ldr:20`
    `AddSC_ungoro_crater()`; `ldr:21` "[mod-zone-ungoro-crater] Ungoro Crater's scripts registered from the module".
  - `conf/mod-zone-ungoro-crater.conf.dist`: `Enable = 1`. `README.md` (17 lines): it says the unloaded module leaves "the
    creatures their `ai_name`", but every subject but the Seductress has `ai_name` '' (doc defect 13).
- **Core** (fork/1181dev 82869d30e):
  - `esc` = `src/game/AI/ScriptedEscortAI.cpp` (598 lines):
    - `JustDied` `esc:168-180` fails the quest for the group (`GroupEventFailHappens`);
    - `JustRespawned` `esc:182-197` restores the template faction;
    - `IsPlayerOrGroupDeadOrAway` `esc:216-247`: solo, dead or beyond 100 yd; in a group, every online member dead, beyond
      100 yd or without the quest in the log (`IsCurrentQuest`, `esc:235-236`, core batch 2);
    - the end of the path `esc:258-288`: questgiver flag back, `DisappearAndDie`, respawn only with instant respawn;
    - the lost check `esc:304-330`: every 5 s out of combat, then `JustDied(nullptr)` and `ResetEscort`;
    - `ResetEscort` `esc:336-353`: teleport to the respawn point, `DisappearAndDie`. The Z-as-X teleport is fixed on this line
      (04b0c6e94, 2026-11-02); the module never calls it directly, only through the lost check;
    - `Start` `esc:472-534`: refuses in combat; npc flags 0; walk unless run; no instant respawn by default;
    - `ReturnToCombatStartPosition` `esc:564-598`.
  - `fol` = `src/game/AI/ScriptedFollowerAI.cpp`:
    - `MAX_PLAYER_DISTANCE` 100;
    - `JustDied` `fol:119-145`: the quest fails for the members who hold it INCOMPLETE;
    - `JustRespawned` `fol:147-158`: faction back to the template's;
    - `EnterEvadeMode` `fol:160-207`: back to the leader, not to a combat start;
    - the follow check `fol:209-278`: every 300 ms out of combat. With COMPLETE and no POSTEVENT he vanishes
      (`DisappearAndDie`). If the leader and the whole group are beyond 100 yd, or the quest is no longer INCOMPLETE before
      COMPLETE (`fol:254-255`), he vanishes **with no quest fail** (`OnEscortFailed(false)`);
    - `StartFollow` `fol:314-351`: refuses in combat or when following; npc flags 0; follow at `PET_FOLLOW_DIST` 2 yd,
      `PET_FOLLOW_ANGLE` pi/2 (`Pet.h:138-139`);
    - `SetFollowComplete` `fol:380-398`; `SetFollowPaused` `fol:400-424` does nothing once COMPLETE.
  - `mh` = `src/game/Handlers/MiscHandler.cpp:799-804`: `OnAreaTrigger` first; **when it returns false**,
    `StartAreaTriggerGenericScripts`, then the explore, tavern and teleport handling.
  - `pl` = `src/game/Objects/Player.cpp:15010-15020`: the accept runs the C++ `OnQuestAccept` hook, then the quest's
    `StartScript` whatever the hook returned.
  - `se` = `src/game/Spells/SpellEffects.cpp:1221-1230`: dummy 16032 with a creature caster and a creature target summons
    Gargantuan Ooze 9621 at the caster (`TEMPSUMMON_TIMED_OR_DEAD_DESPAWN` 420 s) and despawns both.
  - `CanCastResult` `CAST_OK = 0` (`CreatureAI.h:49`); `INTERACTION_DISTANCE` 5 (`Object.h:50`);
    `GetClosestCreatureWithEntry` searches living creatures only (`GridSearchers.cpp:22-33`).
  - `.quest add` (`Commands.cpp:4110-4151`): `CanAddQuest` tests the log space and the source item only, no class or race.
    It refuses a quest started from an item.
  - Factions (`faction_template`): 35 friendly to players; 113 (Ringo's follow) friendly, hostile to none; 250 (A-Me's
    escort) hostile to monsters; 1194 (Simone, Precious) neutral; 90, 14, 48, 72, 16 hostile to players.
- **Rows**: fork/1181dev `sql/base` and `sql/database_updates/world`, read from an archive of 82869d30e. Base tables carry no
  column names; read against their `CREATE TABLE`.
  - `cre:118` = base `creature_template`:
    - 9623 A-Me 01: level 48, faction 35, npc flags 2, walk 2, unit flags 512 (immune to NPCs), `script_name` 'npc_ame01';
    - 9999 Ringo: level 54, faction 35, npc flags 2, unit flags 33280, 'npc_ringo';
    - 9997 Spraggle Frock and 9618 Karna Remtravel: faction 35, npc flags 3; 9619 Torwa Pathfinder: faction 35;
    - 9683 Lar'korwi Mate: 49-50, faction 48, detection 18, spell list 96830 (13443 Rend at 8 s then every 20 s, 3604 Tendon
      Rip at 4 s then every 20 s);
    - 10290 Captured Felwood Ooze: level 30, faction 35, unit flags 768, 'mob_captured_felwood_ooze';
    - 6557 Primal Ooze: 50-52, faction 14, EventAI 655701 (a clone at 20 % health); 9621 Gargantuan Ooze: faction 14;
    - 14527 Simone the Inconspicuous: 60, faction 1194, npc flags 1, rank 1, gossip menu 0;
    - 14528 Precious: faction 1194, npc flags 1, gossip menu 500 (page 7042 "*GRRRR* *RUFF* *RUFF*"), no script;
    - 14533 Simone the Seductress and 14538 Precious the Devourer: faction 90, level 60;
    - 14503 The Cleaner: 63, faction 14, 'npc_the_cleaner', which belongs to mod-miscellaneous (`random_scripts_0.cpp:1288-1352`,
      rows package 1450301-1450399, update 20261115150000);
    - `w0510` = update 20260510092659 raised the health of 9623, 9999 and others; 20260517045535 gave 9683 `type_flags` 1 and
      beast family 11.
  - Spawns (base `creature`, map 1):
    - A-Me 24268 (-6380.13, -1970.00, -257.195), 300 s, addon stand state 7 (sitting on the ground? read 6.6);
    - Ringo 23708 (-7196.18, -1387.11, -231.449), 300 s, the same addon;
    - Spraggle 23706 (-6176.27, -1080.49, -203.81); Karna 24252 (-6298.29, -1182.65, -269.101);
      Torwa 24253 (-7840.34, -2117.32, -254.269);
    - Simone 24439 (-7134.78, -630.745, -267.845), 900 s, a 138-point path (`creature_movement` 24439);
    - the one Lar'korwi Mate 216907 (-7543.8, -1920.1, -273.414), 25 s, wander 5;
    - 27 Primal Oozes 24352-24378.
    - No spawn of 9621, 10290, 14528, 14533, 14538 or 14503.
  - Quests (`quest_template`):
    - 4245: min level 48, `QuestFlags` 2, `SpecialFlags` 2, prev 4244, no limit; ends at Karna 9618;
    - 4491: min 50, `LimitTime` 1500, `QuestFlags` 2, `SpecialFlags` 2, prev 4492, source item 11804 Spraggle's Canteen
      (15591, cooldown 45 s); ends at Spraggle;
    - 4291: min 48, `QuestFlags` 8, prev 4290, 2 x 11509 Ravasaur Pheromone Gland (9683's loot, quest drop -100); Torwa gives
      and ends 4290-4292;
    - 4642: Horde only (434), source item 12288 Encased Corrupt Ooze (16031, one charge, cooldown 180 s), needs 12291 Merged
      Ooze Sample (9621's loot, -100); Chemist Fuely 10136 (Undercity, faction 68) gives and ends;
    - 7636: Hunter only (`RequiredClasses` 4), min 60, prev 7633, source item 18708, needs 18952-18955 (18952 is the
      Seductress's loot, -100);
    - none of them has a `StartScript` or `CompleteScript`; no `quest_start_scripts` / `quest_end_scripts` row with id 4245,
      4491, 4291, 4642 or 7636 in base or updates.
  - `st:52` = base `script_texts` and `bt:49` / `bt:50` = base `broadcast_text`:

    | Script text | Line | Broadcast twin |
    |---|---|---|
    | -1000416 / -1000417 | Ringo's start lines (unused, defect 6) | 5391 / 5392 |
    | -1000418..-1000421 | the faint says ("The heat... I can't take it...") | 5396, 5397, 5394, 5395 |
    | -1000422..-1000425 | the wake says ("Where... Where am I?") | 5400, 5399, 5398, 5401 |
    | -1000426 / -1000427 / -1000428 | RIN_END_1 "Spraggle! I didn't think I'd make it back!", Spraggle's SPR_END_2, RIN_END_3 | 5402, 5405, 5403 |
    | -1000429 / -1000430 | emotes "%s collapses onto the ground." / "%s stands up after a short pause." | **none** |
    | -1000431 / -1000432 | RIN_END_6 "Ugh." / Spraggle's SPR_END_7 | 5404 / 5406 |
    | -1000433 | emote "%s fades away after a long pause." | **none** |
    | -1000446 / -1000447 | A-Me's start / progress | 5062 / 5063 |
    | -1000448 | "A-Me home! A-Me good! Good A-Me. Home. Home. Home." | 5156 (one comma more) |
    | -1000449..-1000451 | the aggro lines with `$c` | 5158, 5159, 5157 with `$n` |
    | -1000652 | "%s is silenced by the venemous sting." | 9762 ("venomous") |

  - `swp` = base `script_waypoint` 9623: points 0-39, 945 yd. Point 0 (-6383.07, -1964.37); point 19 (-6388.11, -1676.33) wait
    5 s; point 37 (-6303.02, -1180.25) the end line; 38 wait 1 s; 39 (-6297.58, -1186.41) wait 5 s. No `creature_movement_template`
    or `script_escort_data` for 9623.
  - `at:47` = base `areatrigger_template` 1726-1740 and 1766, map 1, radius 12. `sat:39` = base `scripted_areatrigger`, all 16
    to 'at_scent_larkorwi'. None is in `areatrigger_generic_script` or `areatrigger_involvedrelation`.
  - `u1020` = update 20261020143700 (the spell-hit census): 14533 `ai_name` 'EventAI'; `creature_ai_events` 9026009 (hit by
    14280 Viper Sting) -> script 9026009: cast 23207 on herself, and the emote broadcast 9762. Its header says "Simone 14533 is a
    spawn of its own"; there is no 14533 spawn (rows defect R3).
  - Gossip: `npc_gossip` 24439 -> npc_text 7041 (broadcast 9744), the C++ page (`GetGossipTextId`); gossip menu 500 -> 7042
    for Precious.
- **Hostiles near the subjects** (base spawns, 2D distance; level 60 pulls from about 23 yd):
  - A-Me's spawn: Un'Goro Stomper 24081 (6513, faction 72, L51-52) at **3.6 yd**, 24066 at 14.4 yd (wander 5), 24072 at 26.8
    yd. Along her path within 25 yd: 13 Stompers (24062-24066, 24074-24076, 24081, 24088-24090) and two Tar Lurkers 24108 /
    24134 (faction 16). Bloodpetal Flayers (faction 7) are neutral and do not attack her.
  - Ringo: a Scorching Elemental 24155 at 19.2 yd but 47 yd up the ridge. Spraggle: a level 40 Bloodpetal Pest at 23.6 yd.
    Karna and Torwa: nothing within 30 yd.
  - The triggers: **1729, 1730 and 1737 have nothing within 30 yd**. The other triggers have Ravasaurs or Ravasaur Hunters
    (faction 48) at 2-29 yd, and the Ravasaur Matriarch 24433 stands 2 yd from 1734. The static mate 216907 is 213 yd from
    1730, 237 yd from 1729 and 70 yd from 1737.
  - Primal Ooze 24373 (-7353.6, -1682.4, -274.4, wander 5) and 24359 (-6609.2, -1221.3, wander 5) have nothing within 35 yd.
  - Simone's path passes Frenzied Pterrordaxes, Glutinous Oozes and Elder Diemetradons (faction 14) within 20 yd.
- **Free ids:** `git grep -E '\b55008[0-9]{2}\b' fork/1181dev -- sql/ modules/ src/` finds nothing; the same over
  `test-cases/*/SHEET.md` on fork/tc/cards-new-way (6dc0727e7) finds nothing. The highest block claimed there is 5500701-5500799
  (8.2).

## 1. Inventory

### 1.1 Units, quests, texts

| Unit / quest | Role | C++ | Rows today |
|---|---|---|---|
| A-Me 01 9623 (24268) | escort for 4245 | `npc_ame01AI` | AggressorAI; the accept does nothing |
| Karna Remtravel 9618 | gives 4243, ends 4245 | none | the same |
| Ringo 9999 (23708) | follower for 4491, ends 4492 | `npc_ringoAI` | AggressorAI |
| Spraggle Frock 9997 | gives 4492, ends 4491, speaks two end lines | none (Ringo makes him speak) | the same |
| Torwa Pathfinder 9619 | gives and ends 4290-4292 | none | the same |
| Lar'korwi Mate 9683 | 4291's glands | summoned by the trigger | static 216907 only |
| Captured Felwood Ooze 10290 | 4642's carrier | `mob_captured_felwood_oozeAI` | AggressorAI, stands |
| Primal Ooze 6557, Gargantuan Ooze 9621 | the merge, 12291 | the core's spell 16032 | no merge, so no 9621 |
| Simone the Inconspicuous 14527, Precious 14528 | 7636's gossip and transform | `npc_simone_the_inconspicuousAI` | AggressorAI; no option, no Precious |
| Simone the Seductress 14533, Precious the Devourer 14538 | the demon fight | `npc_simone_seductressAI`, `npc_precious_the_devourerAI` | never summoned; 14533 has EventAI 9026009 |
| The Cleaner 14503 | punishes a wrong attacker | mod-miscellaneous | its own package |

### 1.2 The way in

- A-Me sits on a ledge in the north-east (-6380, -1970). Karna is at Marshal's Refuge's foot (-6298, -1183). The path climbs
  north for 945 yd (`swp`), at her walk speed of about 5 yd/s: about 3.5 min plus 11 s of waits.
- Ringo lies at Fire Plume Ridge's south foot (-7196, -1387). Spraggle stands in Marshal's Refuge (-6176, -1080, z -204), 1065
  yd away in a straight line. The follower must stay within 100 yd of One the whole way, so **no hop is possible after the
  accept**: One walks the legs (7.2).
- Torwa stands in the south-west (-7840, -2117). Trigger 1730 is 390 yd east of him, 1729 is 380 yd north of 1730, 1737 is 230
  yd north-east of Torwa.
- The Primal Oozes are scattered over the crater floor; 24373 stands alone 330 yd west of Ringo.
- Simone walks a long loop in the north (start -7135, -631).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader's log line | `ldr:21` on a C++ world | none or `ldr:17` | the world's start log (6.1) | M | n/a | none: a 230 log read |
| W2 | the subject's AI | `.npc aiinfo` names the module's AI class (`npc_ame01AI`, `npc_ringoAI`, `mob_captured_felwood_oozeAI`, `npc_simone_the_inconspicuousAI`), as fw-oozes reads `npc_cursed_oozeAI` | AggressorAI (EventAI on 14533) | `.npc aiinfo` on the subject, asserted as a premise and recorded against the run's world | M | n/a | every card except ug-larkorwi, which reads the world by its name (the trigger has no AI) |
| W3 | `Enable = 0` | `ldr:15-18`: nothing registered | the same as rows | | U | n/a | none: no world runs it |

### 1.4 A-Me's escort, "AM" (quest 4245)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AM1 | the accept | she stands; faction 250, restored at respawn; `IMMUNE_TO_NPC` off; `Start` walking with the player and the quest; npc flags 0 (`uc:109-122`, `esc:472-534`) | nothing: no `quest_start_scripts` 4245 | `.npc info` on her: "Faction: 250" and npc flags 0, a FALLBACK read under GM within 5 s of the accept | M | D1 | ug-ame, ug-ame-lost |
| AM2 | the start line | point 0: -1000446 (`uc:69-70`) | nothing | monster-say "A-Me good. Good, A-Me. Follow... follow A-Me." (text unverified, c) within 10 s of the accept | M | D1 | ug-ame |
| AM3 | the walk | 40 points (`swp`), walking; she waits 5 s at 19, 1 s at 38, 5 s at 39 | nothing | wire moves of 9623, or her `.gps` distance to Karna shrinking between two reads | M | D1 | ug-ame |
| AM4 | the progress line | point 19: -1000447 (`uc:72-73`) | nothing | monster-say "Good... good, A-Me." about 65 s after the start line (window from the first C++ run, 7.1) | M | D1 | ug-ame |
| AM5 | the aggro lines | a creature attacks her: one of -1000449..-1000451 at random. Not for a player, nor when the attacker is the escort player's own victim (`uc:83-106`) | nothing | recorded when seen; not judged (it depends on a wandering Stomper) | U | D1, D7 | none: random |
| AM6 | the end and the credit | point 37: -1000448 and `GroupEventHappens(4245)` for the escort player (`uc:75-79`) | nothing: 4245 stays INCOMPLETE | monster-say "A-Me home!"; `.quest status 4245` "[COMPLETE]" after it | M | D1 | ug-ame |
| AM7 | she leaves | after point 39: questgiver flag back, `DisappearAndDie`, no instant respawn; back at her spawn after 300 s (`esc:258-288`) | n/a | wire `gone` for her within 15 s of the end line (a real despawn sends it) | M | D1 | ug-ame |
| AM8 | lost, solo | One dead or beyond 100 yd for one 5 s check: 4245 failed (`GroupEventFailHappens`), she teleports home and vanishes; respawn after 300 s (`esc:168-180`, `esc:304-353`) | nothing (nothing started) | `.quest status 4245` "failed" (the reply's exact word read in 6.4); wire `gone` for her | M | D1 | ug-ame-lost |
| AM9 | lost, group | every online member dead, beyond 100 yd or without 4245 in the log (`esc:235-236`) | nothing | | E | D1 | none: the core base, measured by Westfall's wf-tome-group; R1 copies it (START_MAP_EVENT) |
| AM10 | her death | 4245 fails for the group (`esc:168-180`) | nothing | | U | D1 | none: god mode keeps her up; a forced kill is a shortcut |
| AM11 | back to the fight's start | she runs back to where a fight began (`esc:564-598`) | nothing | | E | D1 | none: the core base; R1 uses START_MAP_EVENT `datalong4` 6 |
| AM12 | her respawn | `JustRespawned` sets `IMMUNE_TO_NPC` (`uc:59-63`); the template has it too (unit flags 512) | the template's flag | | E | equal | none |
| AM13 | the turn-in | Karna takes 4245 | the same once complete | `.quest status 4245` "Rewarded: Yes" after the reward | M | D1 (premise) | ug-ame |
| AM14 | a stray accept | `QuestAccept` returns true for every quest she offers (4244 included), but starts only on 4245 (`uc:111-121`) | the core | | U | equal | none: no visible effect |

### 1.5 Ringo, "RG" (quest 4491)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RG1 | the accept | he stands; `IMMUNE_TO_NPC` off; follows at faction 113, 2 yd, npc flags 0 (`uc:360-373`, `fol:314-351`) | nothing | `.npc info` "Faction: 113" and npc flags 0 (FALLBACK read); he follows (his distance to One stays under 10 yd while One walks 30 yd) | M | D2 | ug-ringo, ug-ringo-lost |
| RG2 | the faint | first after 30-60 s, then every 60-120 s, while following, not paused, out of combat. Follow paused; one of four says (-1000418..-1000421); sleep stand state; faction 35 (`uc:216-242`, `uc:340-349`) | nothing | monster-say, one of the four (any-of set, texts unverified); he stops following (distance grows while One walks) | M | D2 | ug-ringo |
| RG3 | the canteen | 15591 (from 11804) hits him while following or paused: stand, one of four wake says (-1000422..-1000425), follow again, faction 113 (`uc:210-214`, `uc:244-269`) | the spell hits, nothing happens | monster-say, one of the four, within 3 s of the use; he follows again | M | D2 | ug-ringo |
| RG4 | asleep until woken | while paused the sleep stand state is forced every update (`uc:273-274`) | n/a | covered by RG2's distance read | E | D2 | none |
| RG5 | the arrival | Spraggle within 5 yd, Ringo with no victim: 4491 credited to the group (`GroupEventHappens`); follow complete with the post-event (`uc:190-208`) | nothing | `.quest status 4491` "[COMPLETE]" within 5 s of One stopping beside Spraggle | M | D2 | ug-ringo |
| RG6 | the end show | every step: RIN_END_1 (3 s), Spraggle's SPR_END_2 (5 s), RIN_END_3 (1 s), emote "collapses" + faint (9 s), emote "stands up" + stand (1 s), RIN_END_6 "Ugh." (3 s), SPR_END_7 (10 s), emote "fades away" (5 s), then he vanishes (`uc:278-337`, `fol:215-219`). About 38 s | nothing | the eight lines in order, by speaker (Ringo / Spraggle) and chat type; wire `gone` for Ringo after the last | M | D2, D8 | ug-ringo |
| RG7 | the start lines | -1000416 / -1000417 are defined and never said (`uc:135-136`) | n/a | | U | equal | none: module defect 6 |
| RG8 | lost | One and the group beyond 100 yd, or 4491 no longer INCOMPLETE before the arrival: he vanishes, **no quest fail** (`fol:241-268`) | nothing | wire `gone` for Ringo within 5 s of One passing 100 yd; `.quest status 4491` still not failed | M | D2 | ug-ringo-lost |
| RG9 | his death | 4491 fails for the group (`fol:119-145`) | nothing | | U | D2 | none: god mode; a forced kill is a shortcut |
| RG10 | the time limit | the core fails 4491 at 1500 s | the same | | E | equal | none |
| RG11 | the assist | he fights what fights One within 100 yd, if he may assist (`fol:49-91`) | nothing | | U | D2 | none: recorded if seen |
| RG12 | the turn-in | Spraggle takes 4491 | the same once complete | `.quest status 4491` "Rewarded: Yes" | M | D2 (premise) | ug-ringo |
| RG13 | his faction after the collapse | the show's faint sets 35; the stand-up returns before 113 in the post-event (`uc:244-250`); he vanishes 18 s later | n/a | | U | equal | none: module defect 9, no effect seen |
| RG14 | Spraggle as a raw pointer | `pSpraggle` is a `Unit*` kept over the 38 s show (`uc:170`, `uc:205`) | n/a | | U | n/a | none: module defect 2 |
| RG15 | back to the leader after a fight | `fol:160-185`, `fol:226-233` | nothing | | E | D2 | none: the core base |

### 1.6 The scent of Lar'korwi, "LK" (quest 4291)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LK1 | the summon | a living, non-GM player with 4291 INCOMPLETE enters one of the 16 triggers, with no living 9683 within 25 yd **of the player**: a Lar'korwi Mate at the trigger's centre, facing 3.3, summoned by the player, timed-or-dead 120 s (`uc:385-398`) | nothing (`mh:799-804`: no generic row) | wire `seen` of 9683 within 3 s of the entry (`.trigger active` premise); the mate attacks | M | D3 | ug-larkorwi |
| LK2 | the 60 s cooldown | per trigger id, one `static` map for every player (`uc:392-397`) | nothing | the same trigger entered again within 60 s of the summon, the first mate dead: no `seen` 9683 in 8 s | M | D3, D9 | ug-larkorwi |
| LK3 | a GM | no summon (`uc:387`) | nothing | trigger 1730 entered under `.gm on`: no `seen` 9683 in 8 s | M | D3 | ug-larkorwi |
| LK4 | 4291 complete | no summon | nothing | trigger 1737 entered with 4291 complete: no `seen` 9683 in 8 s | M | D3 | ug-larkorwi |
| LK5 | the mate fights | faction 48; Rend, Tendon Rip (spell list 96830) | the same | | E | equal | none: data |
| LK6 | the gland | 11509 drops at -100 while 4291 needs it | the same | two "Lar'korwi Mate dies." lines; the quest log board 2/2 and `.quest status 4291` "[COMPLETE]" | M | D3 (premise) | ug-larkorwi |
| LK7 | the 120 s vanish | an unkilled mate vanishes after 120 s | n/a | | U | D3 | none: timing only |
| LK8 | the static mate | 216907, respawn 25 s, lets 4291 finish without a trigger | the same | | E | equal | none: data; it is 213 yd from the card's triggers |
| LK9 | the explore after the C++ | the hook returns false, so the core runs the generic rows and the explore check too (`mh:799-804`) | n/a | | U | D9 | none: see 1.10 |
| LK10 | the turn-in | Torwa takes 4291 | the same | `.quest status 4291` "Rewarded: Yes" | M | D3 (premise) | ug-larkorwi |

### 1.7 The captured ooze, "OZ" (quest 4642)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| OZ1 | the release | 12288's spell 16031 on a hostile target: effect 2 summons 10290 in front of the caster (core spell) | the same | wire `seen` of 10290 within 3 s of the use | M | equal | ug-ooze |
| OZ2 | it seeks a Primal Ooze | 1 s after its spawn, then every 2 s: follow the nearest living 6557 within 30 yd at 2 yd; with none, it vanishes (`uc:420-434`) | it stands (AggressorAI, faction 35) | wire moves of 10290 toward the Primal Ooze | M | D4 | ug-ooze |
| OZ3 | the merge | on its follow arrival, the nearest 6557 within 5 yd gets 16032; the core summons 9621 at the caster and despawns both (`uc:437-444`, `se`) | nothing | wire `gone` for 10290 and the Primal Ooze, `seen` 9621, within 15 s of the release | M | D4 | ug-ooze |
| OZ4 | no Primal Ooze near | it vanishes at its first update | it stands | | U | D4 | none: the play always targets a Primal Ooze |
| OZ5 | the sample | 9621 drops 12291 at -100: 4642 complete | never (no 9621) | "Gargantuan Ooze dies."; `.quest status 4642` "[COMPLETE]" | M | D4 | ug-ooze |
| OZ6 | a failed merge cast | `if (DoCastSpellIfCan(...))` is true on a failure (`CAST_OK` is 0): the first failure sets `mergeDone` and it never tries again, while a success leaves `mergeDone` false (the merge despawns it anyway) (`uc:442-443`) | n/a | | U | n/a | none: module defect 1; needs a failed cast |
| OZ7 | the turn-in | Chemist Fuely, Undercity | the same | | U | equal | none: far away; the card reads OZ5 |
| OZ8 | Felwood's oozes | `test-cases/Felwood/Oozes/fw-oozes` plays the Cursed / Tainted Ooze jars (4512), not this chain | n/a | | E | n/a | none: no overlap with ug-ooze, nothing to change there |

### 1.8 Simone, "SM" (quest 7636)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SM1 | Precious with her | `Reset`: Precious 14528 within 100 yd follows her, else one is summoned (dead-despawn) and follows (`uc:800-822`) | **no Precious**: 14528 has no spawn | after the hop, "Precious" found by `TargetByName` within 15 yd (Lua `trtunit`) | M | D6 | ug-simone |
| SM2 | the option | 7636 INCOMPLETE, or a level 60 Hunter with Chomper's Lost Tooth 51636: "Show me your real face, demon." (`uc:909-913`) | no option | the gossip shows the option (`trtgo`, text unverified, c) | M | D5 | ug-simone |
| SM3 | the Hunter way to the option | the 51636 branch | no option | | U | D5 | none: no Hunter seat |
| SM4 | the page | `GetGossipTextId` -> `npc_gossip` 24439 -> npc_text 7041 | the same page (menu 0) | the gossip window opens (page text unverified) | M | equal | ug-simone |
| SM5 | the choice | the gossip closes, she laughs, stops, npc flags 0; a shout animation at 5 s (`uc:919-925`, `uc:862-883`) | n/a | `.npc info` npc flags 0 within 3 s (FALLBACK read); she stops (two `.gps` distances) | M | D5 | ug-simone |
| SM6 | the transform | at 10 s, if the chooser is on the map: the Seductress 14533 summoned at her spot (dead-despawn); she hides and despawns; the Devourer 14538 summoned at Precious's spot, Precious hides and despawns (`uc:824-860`) | n/a | wire `seen` 14533 and 14538, `gone` 14527 and 14528, all within 9-14 s of the choice | M | D5 | ug-simone |
| SM7 | the wrong attacker | her `Aggro` on a non-Hunter (or a second Hunter): The Cleaner 14503 summoned (20 min) and put in combat with every living unit on both threat lists; she and the Devourer hide, despawn and leave the world (`uc:624-686`) | n/a | wire `seen` 14503 and `gone` 14533 / 14538 within 5 s of her first blow or of One's; the Cleaner's yell (-1289010, mod-miscellaneous, recorded) | M | D5 | ug-simone |
| SM8 | The Cleaner's own AI | Immune All, its yell, despawn when its threat list is empty (mod-miscellaneous) | its own rows package | | E | n/a | none: the mod-miscellaneous sheet; ug-simone records the yell |
| SM9 | two attackers | threat list > 1 on her, or > 1 on the Devourer every 2 s: the same despawn (`uc:741-753`) | n/a | | U | D5 | none: a non-Hunter already triggers SM7 |
| SM10 | the Hunter's fight | Temptress' Kiss 23205 every 45 s, Chain Lightning 23206 every 8-12 s, melee; the Devourer joins (`uc:487-494`, `uc:755-772`) | n/a | | U | D5 | none: no Hunter seat |
| SM11 | Viper Sting | 14280 hits her: 23207 on herself and emote -1000652 (`uc:700-710`) | `u1020` 9026009 on 14533 (only once she exists) | | U | D5, D10 | none: Hunter only |
| SM12 | her head | 18952 at -100 for 7636 | the same once she exists | | U | D5 | none: Hunter only |
| SM13 | 20 min unfought | she and the Devourer vanish, no Cleaner (`uc:716-723`) | n/a | | U | D5 | none: timing only |
| SM14 | the split | out of combat, every 2.5 s, the Devourer or she is sent to evade when the other is in combat (`uc:510-520`, `uc:725-737`) | n/a | | U | D5 | none: needs a Hunter fight |
| SM15 | home after an evade | `JustReachedHome` replaces a dead Devourer or summons one (`uc:584-622`) | n/a | | U | D5 | none: needs a Hunter fight |
| SM16 | the chooser left | the transform needs the chooser on the map; if he left, nothing happens and she stays with npc flags 0 and no transform until a reset (`uc:824-830`) | n/a | | U | n/a | none: module defect 4 |
| SM17 | Fool's Plight | the Inconspicuous attacked: 23504 on her victim every 5-10 s (`uc:893-902`) | AggressorAI melee | | U | D5 | none: attacking her is not the play |
| SM18 | her return | 900 s after the transform (spawn 24439) | the same | | E | equal | none: data (7.5) |

### 1.9 Parity differences (D)

| D | What differs | C++ | Rows today | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | A-Me's escort | the whole escort and 4245's credit | nothing: 4245 cannot complete | **rows wrong**, R1 | AM1-AM4, AM6-AM8, AM13 |
| D2 | Ringo | follow, faints, canteen, arrival, show | nothing: 4491 cannot complete and times out | **rows wrong**, R1 | RG1-RG3, RG5, RG6, RG8, RG12 |
| D3 | the 16 triggers | a mate per entry, gates and cooldown | nothing; 4291 still possible on 216907 | **rows wrong**, R1 | LK1-LK4, LK6, LK10 |
| D4 | the captured ooze | follow and merge | it stands; no 9621, no 12291: 4642 cannot complete | **rows wrong**, R1 | OZ2, OZ3, OZ5 |
| D5 | Simone's event | option, transform, Cleaner, Hunter fight | no option, no transform; 18952 cannot drop | **rows wrong**, R1 | SM2, SM5-SM7 |
| D6 | Precious beside Simone | summoned and following | absent | **rows wrong**, R1 | SM1 |
| D7 | A-Me's aggro and end texts | -1000448..-1000451 (`$c`) | the twins 5156-5159 differ (a comma; `$n`) | **rows wrong** once R1 speaks them, R2: R1 adds broadcast rows equal to the C++ text (DECISIONS 5) | AM5, AM6 |
| D8 | Ringo's three end emotes | -1000429, -1000430, -1000433 | no broadcast twin | **rows wrong**, R2: R1 adds them | RG6 |
| D9 | R1's trigger rows on a C++ world | the hook always returns false, so the generic rows run after it (`mh:799-804`) | R1's own mate test sees the C++'s fresh summon and stops, but inside the C++'s 60 s cooldown with the mate dead R1 would summon again | **open**: R1 needs a gate (8.2, DECISIONS 3) | LK2 |
| D10 | the silence emote | -1000652 "venemous" | 9762 "venomous" | **module wrong** (spelling, module defect 11); rows keep 9762 | SM11 |
| D11 | the merge's arrival | `MovementInform` of the follow | R1: a 1 s check for a Primal Ooze within 5 yd | **accepted**: up to 1 s later, read in a 15 s window | OZ3 |
| D12 | R1's quest start scripts 4245 / 4491 on a C++ world | the core runs them after the hook (`pl:15010-15020`) | every row gated on the reversed SCRIPT_LOADED of the giver | **equal on both** by R1's spec | AM1, RG1 |
| D13 | R1's `creature_ai_events` and gossip menu on a C++ world | the module's `GetAI` and `GossipHello` come first | they never run there | **equal on both** | W2 |
| D14 | the core's merge, release and loot | `se`, 16031, the loot tables | the same | **equal on both** | OZ1, LK6 |
| D15 | the module unloaded at run time | the module's AI and hooks | the rows act from the next spawn, accept or trigger | **equal on both** by design | W3 |

### 1.10 Under the loaded module (what the R1 rows do on a C++ world)

| R1 writes (8.2) | Acts on a C++ world? | Why |
|---|---|---|
| `quest_start_scripts` 4245 / 4491 | **yes, unless gated** | `pl:15010-15020`: the start script runs after the C++ hook. Its first row ends the script on the shared reversed SCRIPT_LOADED test of the giver (the 230121 shape) |
| `creature_ai_events` and `ai_name` 'EventAI' on 9623, 9999, 10290, 14527, 14533, 14538 | no | the script's `GetAI` comes first (`CreatureAISelector`) |
| gossip menu on 14527 | no | the module's `GossipHello` sends its own menu |
| `creature_movement_template` 9623 | no | only R1's accept starts it |
| START_MAP_EVENT for A-Me and Ringo | no | only R1's accepts start them |
| `areatrigger_generic_script` 1726-1740, 1766 | **yes** | the C++ always returns false (`uc:400`). SCRIPT_LOADED cannot gate it: the condition's target is the player, and no scripted creature stands near the triggers. R1's mate test stops its second summon after the C++'s own (the summon is in the same call), but not inside the C++'s 60 s cooldown (D9, DECISIONS 3) |

Verdict: one gate shape (230121) for the accepts; the triggers need DECISIONS 3. R1 changes no AI class on a C++ world, so W2
stays the proof after it.

## 2. Existing cards (read)

None touches the module.
- I searched trt `Claude outputs/karty/test/*.toml` (433 files) for Un'Goro, Ungoro, Marshal's Refuge, Ringo, A-Me 01, AME01,
  Precious, Simone, Larion, Muigin, Felwood ooze, Larkorwi, Lar'korwi and the entries and quests above. The only hits are the
  number 9999 inside Blackwing Lair's b292 threat reads (b292, b292c5, b292c5p, b292r5): not this zone.
- I searched `test-cases/**` on fork/tc/cards-new-way: no hit. Felwood's fw-oozes plays a different ooze chain (OZ8): keep, not
  this module, nothing to change.

Nothing to keep, rewrite or delete. The zone has no folder under `test-cases/` yet.

## 3. Gap classes (every E and U line)

| Class | Rows | Why not a card |
|---|---|---|
| shared base, measured elsewhere | AM9, AM11, RG15 | the escort and follower bases; Westfall's wf-tome-group measures the group rule; R1 copies it |
| equal by data | AM12, RG4, RG10, LK5, LK8, OZ8, SM18 | the same rows on both modes, or read by another row |
| other module | SM8 | mod-miscellaneous's Cleaner |
| random | AM5, RG11 | recorded when seen |
| god mode keeps it away | AM10, RG9 | a death needs a forced kill: a shortcut |
| no Hunter seat | SM3, SM9, SM10, SM11, SM12, SM14, SM15 | the class gate is hard (`GetClass()`); no lab character is a Hunter (Felwood's AT1 the same) |
| timing only | LK7, SM13 | 120 s and 20 min waits for a vanish |
| path the play never takes | AM14, OZ4, OZ7, SM17, LK9 | the play takes the other branch, or the effect is not visible |
| defect, not observable | RG7, RG13, RG14, OZ6, SM16 | module defects 1, 2, 4, 6, 9 |
| config | W3 | no world runs `Enable = 0` |

## 4. Party

- Every card plays one lead alone (`group = false`). No group card: the group rules are the core bases' (AM9) and are measured
  by Westfall's wf-tome-group; R1's map events copy them.
- `.god on` in every Setup. GM is used only for the hops, the reads, the trash clears and the GM pass (LK3). Every quest
  read that judges a credit, every dialog read and every trigger entry that should summon is made with **GM off**: the module
  skips a GM in the trigger, and the escort and the follower lead a non-GM.

### 4.1 Character and faction

The rule: the lead is of the content's faction.

| Unit / quest | Gate | For One (Alliance) | For Orko (Horde) | Cite |
|---|---|---|---|---|
| A-Me, Ringo, Karna, Spraggle, Torwa (35) | friendly to every player | quests given | the same | `cre:118` |
| 4245, 4491, 4291 | no `RequiredRaces` | taken | taken | `quest_template` |
| 4642 | `RequiredRaces` 434 (Horde) | refused | taken | `quest_template` |
| Chemist Fuely 10136 (68, Undercity) | Horde city | hostile | friendly | `cre:118` |
| 7636 | `RequiredClasses` 4 (Hunter) | `.quest add` only (no class test, `Commands.cpp:4110-4151`) | the same | `quest_template` |
| Simone, Precious (1194) | neutral | gossip | gossip | `faction_template` |

Per card:
- **ug-ame, ug-ame-lost. Lead faction: One** (neutral content, One by default). Karna and A-Me serve both factions.
- **ug-ringo, ug-ringo-lost. Lead faction: One** (neutral content). Marshal's Refuge serves both.
- **ug-larkorwi. Lead faction: One** (neutral content). Torwa is faction 35.
- **ug-ooze. Lead faction: Orko** (Horde). 4642 is Horde only. Orko alone: the card needs no second player, so trt's refusal of
  a second Horde character does not touch it.
- **ug-simone. Lead faction: One** (neutral content). The real lead would be a level 60 Hunter of either faction; the lab has
  none. One plays the wrong-class branch (SM7), which every non-Hunter meets, with 7636 added by `.quest add` (FALLBACK).

Pali would do the same as One; Rogo the same as Orko. One and Orko are the defaults.

## 5. Card plan (7 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| ug-ame | `Chasing-A-Me-01` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Start; Walk; Home; Turn-in | W2, AM1-AM4, AM6, AM7, AM13 | about 6 min |
| ug-ame-lost | `Chasing-A-Me-01` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Failed | W2, AM1, AM8 | about 2 min |
| ug-ringo | `A-Little-Help-From-My-Friends` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Faint; Walk; Arrival; Show; Turn-in | W2, RG1-RG3, RG5, RG6, RG12 | about 10 min |
| ug-ringo-lost | `A-Little-Help-From-My-Friends` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Clean | W2, RG1, RG8 | about 2 min |
| ug-larkorwi | `The-Scent-of-Larkorwi` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; GM-pass; Mate1; Cooldown; Mate2; Done-pass; Turn-in | the world by name, LK1-LK4, LK6, LK10 | about 7 min |
| ug-ooze | `Melding-of-Influences` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Release; Merge; Kill; Clean | W2, OZ1-OZ3, OZ5 | about 3 min |
| ug-simone | `Stave-of-the-Ancients` | One | i1 / i2 / w2 | i3 / w1 | Setup; Gossip; Choice; Transform; Wrong-class; Clean | W2, SM1, SM2, SM4-SM7 | about 3 min |

One card per subject for both modes, and no `-cpp` twin. Each card tells the modes apart by W2 in its Setup (ug-larkorwi by the
run's world name).

`expect_fail` per world. Each one names its defect and is lifted when R1 is applied and its run is green. A module defect is
recorded, not expect-failed:

| Card | i1 / i2 / w2 (C++) | i3 / w1 (rows) |
|---|---|---|
| ug-ame | none | `["Accept", "Start", "Walk", "Home"]` (R1: AM1-AM4, AM6, AM7). Turn-in cannot be judged by its premise (4245 not complete) |
| ug-ame-lost | none | `["Accept", "Away", "Failed"]` (R1: AM1, AM8) |
| ug-ringo | none | `["Accept", "Faint", "Walk", "Arrival", "Show"]` (R1: RG1-RG3, RG5, RG6). Turn-in cannot be judged by its premise |
| ug-ringo-lost | none | `["Accept", "Away"]` (R1: RG1, RG8) |
| ug-larkorwi | none | `["Mate1", "Cooldown", "Mate2"]` (R1: LK1, LK2). The kills then have no subject; GM-pass and Done-pass are green on rows today, a "no mate" that proves nothing there. Their verdict on rows is recorded, not counted (7.6) |
| ug-ooze | none | `["Merge", "Kill"]` (R1: OZ2, OZ3, OZ5). Release is green on both (core) |
| ug-simone | none | `["Setup", "Gossip", "Choice", "Transform", "Wrong-class"]` (R1: SM1 in Setup, SM2, SM5-SM7) |

ug-simone's Setup check SM1 (Precious near) is a judged check, not a premise, so the Setup itself carries the rows
`expect_fail`. Its premises (W2, 7636 INCOMPLETE, Simone within 15 yd) stay separate.

Expected:
- **C++ today:** green on every judged step.
- **Rows today:** red where listed; the rest cannot be judged by its premise.
- **After R1:** green on both.

No `expect_fail` sits on a step that cannot be judged by its premise. No step waits (`wait_for`) on a line one mode may never
produce: every line read is a window check after a mark, never a wait.

**Split across worlds:** yes. Each card is one file, run on a C++ world and on a rows world; map 1 is per world, so the runs
share nothing.

**Within one world:**
- ug-ame-lost before ug-ame. The lost run leaves A-Me gone for 300 s: ug-ame starts at least 5 min later, or its Setup waits
  for her `seen` (premise).
- ug-ringo-lost before ug-ringo, with the same 300 s.
- ug-simone: Simone returns 900 s after a run; one run per world per 15 min.
- ug-larkorwi: the trigger cooldown is per world process; nothing else shares 1729 / 1730 / 1737.
- ug-ooze uses Orko, the rest One, so ug-ooze can run beside any of them.

**Cut into sub-cards:**
- ug-ame and ug-ringo are one card each: an escort or follower cannot start at a later point, and the credit needs the whole
  way. The lost cards are separate because they end the escort.
- ug-larkorwi is one card: the two glands and the gates need one accept.
- ug-simone is one card: every window counts from one choice.

### 5.1 Card spec

Build them with a generator `test-cases/Ungoro-Crater/ug_cards.py`, in the style of `test-cases/Darkshore/ds_cards.py` (or
`test-cases/Westfall/wf_cards.py` / `test-cases/Loch-Modan/lm_cards.py`). The reused helpers:
- the `.npc aiinfo` read waited for;
- the marks and the `within` windows; `trtwatch` for the monster-say record;
- the quest accept `trtaccept`, the quest-log board read `trtq` and the gossip reads `trtgt` / `trtgo` (`az_cards.py`);
- `trtuse(item)` (fw-oozes) for the canteen and the encased ooze;
- the follow tick `trtkm(true)` as in Searing Gorge's sg-suntara and the Loch Modan escort;
- the combat-log death reads (count "X dies." lines only);
- `trt walk` with a floor table (`lm_floor.tsv`'s form, a new `ug_floor.tsv`);
- the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py`.

Each card's `[card]`:
- `dungeon = "Un'Goro Crater"`, `family = "ug"`, `suites = ["Un'Goro Crater"]`, `covers = ["modules/mod-zone-ungoro-crater/"]`;
- `depends` = `core:modules/mod-zone-ungoro-crater/`, the rows update `rows:<stamp of ug-rows>` (once R1 has its dated update),
  and `trt:crates/trt/`; ug-simone also `rows:20261020143700` and `core:modules/mod-miscellaneous/` (the Cleaner);
- the setup lists:
  - ug-ame and ug-ame-lost: `[setup] quests_rewarded = [4244]`, `quests_absent = [4245]`;
  - ug-ringo and ug-ringo-lost: `quests_rewarded = [4492]`, `quests_absent = [4491]`;
  - ug-larkorwi: `quests_rewarded = [4290]`, `quests_absent = [4291]`;
  - ug-ooze: `quests_absent = [4642]`;
  - ug-simone: `quests_absent = [7636]`;
- a header comment that names:
  - the C++ run (i1 / i2 / w2) and the rows run (i3 / w1);
  - the world proof (W2);
  - the `expect_fail`s with their defects;
  - the lead faction line;
- `trash`:
  - ug-ame `clear`: Stompers 24081, 24066, 24090 by one `.aoedamage` of r 30 from A-Me's spawn under GM. The rest of the path
    is left: a Stomper on the way is the aggro line's chance (AM5, recorded), and god mode holds;
  - ug-ringo `n/a` with a `trash_why`: the legs keep 25 yd off every camp (7.2); a fight on the way is defended, not cleared;
  - ug-larkorwi `n/a` with a `trash_why`: 1729, 1730 and 1737 have nothing within 30 yd;
  - ug-ooze `n/a` with a `trash_why`: Primal Ooze 24373 has nothing within 35 yd, and a `.aoedamage` would kill the subject;
  - ug-simone `n/a` with a `trash_why`: a `.aoedamage` near her would hit Simone and Precious (open check 6.7); a passing
    hostile only makes SM7 sooner.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject:**
  - `.gm on`, `.god on`, one `.go creature <guid>`, wait 8 s;
  - `.gps` and the same-level premise (|dz| < 3, within 15 yd of the subject);
  - `TargetByName` (a frame late, then read again), then `.npc aiinfo` with the class as the W2 premise;
  - the quest premises by `.quest status`, then `ClearTarget()` and `.gm off`. Under `.gm on` the server shows unspawned
    objects (`GameObject.cpp:1278-1284`) and they leave about 2 s after `.gm off`: no object read in the first 3 s after it;
  - `forbid_err` from Setup, with `new_only` from the first step after it.
- **A hop that lands near a hostile pulls it.** A level 60 pulls from about 23 yd, and a spawn near a walk leg's end within 5 yd.
  Every leg ends on open ground (7.2).
- **A server-side premise is read by `.quest status <id>`** ("Quest ID: N - [COMPLETE]", `Commands.cpp:4276`), never by
  `.quest complete`, which leaves the counters at 0. A quest with no objective reads "[COMPLETE] - Rewarded: No" right after its
  accept: 4245 and 4491 have none in the log until their event credit, so their accept premise is "not failed, not rewarded".
- **Texts are unverified** (benilla client): the gossip option, the page and every say are read by speaker, chat type and a
  short stable prefix, and the quote marks them unverified.
- **A chat forbid needs a chat line in its window:** a `gps_probe` (`TargetUnit('player')`, `.gps`) right before each window
  closes, and every window closes on the step's end mark.
- **A living creature's reset or respawn sends no gone / seen to benilla:** read it as a place (wire move or `.gps` distance).
  A real despawn (AM7, AM8, RG6, RG8, SM6, SM7, OZ3) does send `gone`.
- **Defend, don't swing at a runner:** the lead swings only in melee reach. `AttackTarget()` is repeated until a combat-log
  blow names the target (a swing from 9.9 yd is refused for range). The client refuses `FollowUnit` on a hostile. Every fight
  has a named FALLBACK `.aoedamage` with its recorded count.
- **An escort or follower that holds back while anything fights it** needs its path clear: the lead fights whatever attacks it
  at once (the follow tick `trtkm(true)`).

#### ug-ame (lead faction: One)

- **Setup.**
  - `.go creature 24268`, with the premises above. W2 on A-Me: the C++ answers `npc_ame01AI`.
  - Under GM, `.aoedamage 10000 30` from her spawn: Stompers 24081 (3.6 yd), 24066, 24072 (a named clear, count recorded).
  - `.gm off`; `.quest status 4245`: not taken (premise).
- **Accept.** Mark `acc`. `trtaccept(4245)` from A-Me's quest window. Then a GM read: `.npc info` on her within 5 s ("Faction:
  250", npc flags 0) (AM1), and `.gm off` again.
- **Start.** The monster-say from A-Me (prefix "A-Me good. Good, A-Me.") in `acc+0..acc+12` (AM2).
- **Walk.** One follows at 5-10 yd by trt walk legs along `swp` (the floor table from the points), the follow tick defending her.
  - AM3: wire moves of 9623, or her `.gps` distance to Karna shrinking by at least 100 yd between two reads 30 s apart.
  - AM4: the monster-say "Good... good, A-Me." in a window of `acc+40..acc+120` (FALLBACK window; the first C++ run narrows
    it, 7.1).
  - AM5 recorded: any of the three aggro lines.
- **Home.** Mark `end` at the end line "A-Me home!" (AM6), in a window `acc+150..acc+330`. Then `.quest status 4245` "[COMPLETE]"
  after `end` (AM6), and wire `gone` 9623 in `end..end+15` (AM7).
- **Turn-in.** One walks to Karna (within 25 yd of point 39) and turns in 4245 (premise: "[COMPLETE]"). `.quest status 4245`
  "Rewarded: Yes" (AM13).
- No clean: 4245 rewarded. `[setup]` removes it next run.

#### ug-ame-lost (lead faction: One)

- **Setup and Accept** as ug-ame (AM1).
- **Away.** One walks west from her, without waiting for her, 130 yd in one leg on open ground (7.2). Mark `out` when One's
  `.gps` distance to her spawn passes 105 yd.
- **Failed.** `.quest status 4245` reads failed within `out..out+12` (one 5 s check plus margin; the reply's exact word, 6.4)
  (AM8). Wire `gone` 9623 in the same window. A chat forbid on the end line "A-Me home!" from `acc` to the step's end, with a
  `gps_probe` before it closes.
- No clean: `[setup]` removes the failed quest next run.

#### ug-ringo (lead faction: One)

- **Setup.** `.go creature 23708`, the premises. W2 on Ringo: the C++ answers `npc_ringoAI`. `.quest status 4491`: not taken.
- **Accept.** Mark `acc`. `trtaccept(4491)` from Ringo. 11804 in the bags (`GetItemCount`). `.npc info` "Faction: 113", npc
  flags 0 (FALLBACK read under GM, then `.gm off`) (RG1). He follows: after a 30 yd walk leg his `.gps` distance to One is under
  10 yd.
- **Faint.** One stands still near him. A faint say (any of four, RG2) in `acc+30..acc+65`, mark `f1`. A second walk leg of 20 yd:
  his distance to One grows past 15 yd (he stays down, RG2 / RG4). One walks back, targets him and uses the canteen
  (`trtuse(11804)`), mark `w1`. A wake say (any of four, RG3) in `w1..w1+3`. He follows again within 10 s.
- **Walk.** The legs to Marshal's Refuge (7.2), with the follow tick. Every faint on the way gets the canteen at once (the 45 s
  item cooldown is shorter than the 60 s faint interval). Every faint and wake is counted and recorded. The legs never take One
  beyond 60 yd of him.
- **Arrival.** One stops 2 yd from Spraggle 23706, Ringo behind. Mark `arr` when his `.gps` distance to Spraggle is under 5 yd.
  `.quest status 4491` "[COMPLETE]" in `arr..arr+5` (RG5).
- **Show.** The eight lines in order, by speaker and chat type, in `arr..arr+50` (RG6): Ringo say "Spraggle! I didn't think",
  Spraggle say, Ringo say, Ringo emote "collapses", Ringo emote "stands up", Ringo say "Ugh.", Spraggle say, Ringo emote "fades
  away". Wire `gone` 9999 after the last line, within 8 s.
- **Turn-in.** 4491 to Spraggle. `.quest status 4491` "Rewarded: Yes" (RG12).

#### ug-ringo-lost (lead faction: One)

- **Setup and Accept** as ug-ringo (RG1).
- **Away.** One hops: `.go xyz` 150 yd south of Ringo on open ground (7.2), GM off, then a 3 s wait. Mark `out`.
- Checks in `out..out+8` (RG8):
  - wire `gone` 9999;
  - `.quest status 4491` not failed (incomplete; the reply word read as in 6.4).
- **Clean.** `.quest remove 4491`.

#### ug-larkorwi (lead faction: One)

- **Setup.** `.go creature 24253` (Torwa), the premises. The world is told by its name (i1 / i2 / w2 C++, i3 / w1 rows).
- **Accept.** `trtaccept(4291)` from Torwa; `.quest status 4291` incomplete.
- **GM-pass.** `.go xyz` to 20 yd west of trigger 1730 under GM; walk into its centre under GM; `.trigger active` names 1730
  (premise). No `seen` 9683 in 8 s (LK3). Walk 20 yd out.
- **Mate1.** `.gm off`, walk into 1730's centre, mark `t1`. Wire `seen` 9683 within 3 s (LK1). One defends and kills it (the
  follow tick, FALLBACK `.aoedamage` with its count after 60 s). One "Lar'korwi Mate dies." line; loot the corpse; 1/2 on the
  board (LK6).
- **Cooldown.** Walk 20 yd out and back into 1730 within `t1+60` (the kill takes about 15 s). No `seen` 9683 in 8 s (LK2). The
  step ends before `t1+60`.
- **Mate2.** `.gm on`, `.go xyz` 20 yd south of trigger 1729, `.gm off`, walk into its centre. Wire `seen` 9683 within 3 s
  (LK1). Kill and loot; `.quest status 4291` "[COMPLETE]" (LK6).
- **Done-pass.** `.gm on`, `.go xyz` 20 yd from 1737, `.gm off`, walk in. No `seen` 9683 in 8 s (LK4).
- **Turn-in.** `.go creature 24253`, turn in 4291; "Rewarded: Yes" (LK10).

#### ug-ooze (lead faction: Orko)

- **Setup.** `.quest add 4642` (FALLBACK: the chain starts in Undercity; the run's subject is the release). `.quest status 4642`
  incomplete, and 12288 in the bags (`.additem 12288` FALLBACK if the add gave none, 6.5). `.go creature 24373` (Primal Ooze).
  W2 is read on the captured ooze in Release (it does not exist yet).
- **Release.** Still under GM, Orko steps back to 25 yd from the ooze (one walk leg), `.gm off`, targets it and uses 12288
  (`trtuse(12288)`), mark `rel`. Wire `seen` 10290 in `rel..rel+3` (OZ1). `.gm on`, `.npc aiinfo` on the Captured Felwood Ooze:
  the C++ answers `mob_captured_felwood_oozeAI` (W2, premise), `.gm off`. The Primal Ooze attacks Orko: he defends, no swing
  until it is in reach.
- **Merge.** Wire moves of 10290 (OZ2); wire `gone` 10290 and 24373 with `seen` 9621 in `rel..rel+15` (OZ3).
- **Kill.** Orko kills the Gargantuan Ooze (FALLBACK `.aoedamage` with its count after 60 s), one "Gargantuan Ooze dies.",
  loots it; `.quest status 4642` "[COMPLETE]" (OZ5).
- **Clean.** `.quest remove 4642`; `.delitem 12291`.

#### ug-simone (lead faction: One)

- **Setup.** `.quest add 7636` (FALLBACK: the Hunter chain; `.quest add` has no class test). `.quest status 7636` incomplete
  (premise). `.go creature 24439` (it follows her live spot). W2 on Simone: the C++ answers `npc_simone_the_inconspicuousAI`.
  Precious within 15 yd (SM1, judged).
- **Gossip.** `.gm off`; One opens her gossip (`trtgt`). The window opens (SM4) and shows the option (SM2, prefix "Show me your
  real face", unverified).
- **Choice.** One picks it (`trtgo`), mark `ch`. Within `ch..ch+3`: the gossip is closed, and a GM read of `.npc info` npc flags
  0 (FALLBACK). Two `.gps` reads of her 3 s apart give the same place (SM5).
- **Transform.** `.gm off` stays from before `ch+8`. Wire `seen` 14533 and 14538, `gone` 14527 and 14528 in `ch+8..ch+14` (SM6).
- **Wrong-class.** The Seductress (faction 90) attacks One or One attacks her (one `AttackTarget()`), mark `ag`. Wire `seen`
  14503 and `gone` 14533 / 14538 in `ag..ag+5` (SM7). The Cleaner's yell is recorded.
- **Clean.** `.gm on`: The Cleaner loses its only target and despawns (recorded). `.quest remove 7636`; `.delitem 18708`.

## 6. Open checks (the lab, read-only)

1. The start log of each C++ world has "[mod-zone-ungoro-crater] Ungoro Crater's scripts registered from the module" (W1); a
   rows world has the disabled line or none.
2. The R1 ids are free on every world:
   `SELECT 'gs', COUNT(*) FROM generic_scripts WHERE id BETWEEN 5500801 AND 5500899 UNION ALL SELECT 'co', COUNT(*) FROM
   conditions WHERE condition_entry BETWEEN 5500801 AND 5500899 UNION ALL SELECT 'ae', COUNT(*) FROM creature_ai_events WHERE id
   BETWEEN 5500801 AND 5500899 UNION ALL SELECT 'gm', COUNT(*) FROM gossip_menu WHERE entry BETWEEN 5500801 AND 5500899 UNION
   ALL SELECT 'bt', COUNT(*) FROM broadcast_text WHERE entry BETWEEN 5500801 AND 5500899;` all 0.
   `SELECT id, COUNT(*) FROM quest_start_scripts WHERE id IN (4245, 4491) GROUP BY id;` none.
   `SELECT entry, COUNT(*) FROM creature_movement_template WHERE entry = 9623 GROUP BY entry;` none.
   `SELECT * FROM areatrigger_generic_script WHERE trigger_id IN (1726,1727,1728,1729,1730,1731,1732,1733,1734,1735,1736,1737,
   1738,1739,1740,1766);` none.
3. The live subjects: `SELECT guid, id, position_x, position_y, position_z, spawntimesecsmin FROM creature WHERE id IN (9623,
   9999, 9997, 9618, 9619, 9683, 14527, 14528, 14533, 14538, 9621, 10290);`: one each of the givers and subjects as in Sources,
   216907 the only 9683, none of 14528 / 14533 / 14538 / 9621 / 10290.
4. The reply of `.quest status` for a failed quest on these worlds (the word the cards read for AM8 and RG8).
5. Whether `.quest add 4642` gives 12288 (a quest source item) on these worlds, or the card needs `.additem 12288`.
6. A-Me's and Ringo's addon (stand state 7, emote 1) on the live rows: `SELECT * FROM creature_addon WHERE guid IN (24268,
   23708);`.
7. Whether `.aoedamage` hits a neutral (faction 1194) creature; if it does not, ug-simone may clear around her.
8. The silence row: `SELECT * FROM creature_ai_events WHERE id = 9026009; SELECT * FROM generic_scripts WHERE id = 9026009;`
   (the `u1020` rows, kept by R1).
9. The rows world's start log: any "script not found" lines for the seven names (expected with the module absent; the cards'
   `forbid_err` starts after it).

## 7. Notes for the first runs, lab questions

1. The first C++ run of ug-ame and ug-ringo records the timelines (A-Me's says, the arrival, Ringo's faints). The windows are
   widened or narrowed from it; until then every window is a FALLBACK window.
2. **The walk legs.**
   - ug-ame: from A-Me's ledge north along `swp` to Karna, One 5-10 yd behind her.
   - ug-ringo: from Ringo north-east across the crater floor to Marshal's Refuge, about 1100 yd. Plan the legs from the C++
     run's track, 25 yd off every camp (Stompers, Thunderers, Diemetradons); end every leg on open ground (a level 60 pulls
     from about 5 yd at a leg's end). The ramp up to the Refuge (z -270 to -204) needs its own legs. Never hop: Ringo must stay
     within 100 yd.
   - ug-ame-lost: the 130 yd leg west of A-Me's ledge; ug-ringo-lost: the 150 yd hop south of Ringo. Both on open ground.
3. Ringo's faint while One is in a fight: `SetFaint` runs only out of combat. If a faint comes during a walk leg, the leg stops
   and the canteen is used first.
4. The canteen's range (spell 15591, range index 12): confirm One wakes him from 5 yd.
5. Simone's 900 s respawn: after a run, wait for `seen` 14527 at her path before the next run on that world.
6. ug-larkorwi on rows: GM-pass and Done-pass are green there today and prove nothing (no summon anywhere). Their rows verdict is
   recorded; the card's rows verdict is read from Mate1 / Cooldown / Mate2.
7. ug-ooze: if the first 16032 cast fails (out of reach, a moving target), module defect 1 leaves the captured ooze following the
   Primal Ooze forever. Record it ("merge stuck") and re-run with a fresh Primal Ooze. The item has one charge: `.additem 12288`.

## 8. Coverage check (Opus, 2026-11-15)

### 8.1 Every row to its card

| Card | Rows |
|---|---|
| ug-ame | W2, AM1, AM2, AM3, AM4, AM6, AM7, AM13 |
| ug-ame-lost | W2, AM1, AM8 |
| ug-ringo | W2, RG1, RG2, RG3, RG5, RG6, RG12 |
| ug-ringo-lost | W2, RG1, RG8 |
| ug-larkorwi | LK1, LK2, LK3, LK4, LK6, LK10 |
| ug-ooze | W2, OZ1, OZ2, OZ3, OZ5 |
| ug-simone | W2, SM1, SM2, SM4, SM5, SM6, SM7 |
| the lab’s log read | W1 |

All 33 M rows are covered; every E and U row is in section 3.

### 8.2 Module defects and rows defects

The module defects are fixed on a branch off fork/1181dev (`fix/ug-module`). None changes what a card judges, except item 1
when it fires (7.7).

1. **Medium.** `uc:442-443`: `if (DoCastSpellIfCan(primalOoze, SPELL_MERGING_OOZES))` reads a `CanCastResult` as a bool.
   `CAST_OK` is 0, so `mergeDone` is set only on a **failed** cast. After one failure the ooze never tries again and follows the
   Primal Ooze until it is unsummoned; the quest item is spent. Fix: `== CAST_OK`. The rows retry each tick by construction.
2. **Medium.** `uc:170`, `uc:205`, `uc:280-337`: Ringo keeps Spraggle as a raw `Unit*` over the 38 s show and calls it each
   step. If Spraggle leaves the map in that time (a grid unload, a GM despawn), the pointer dangles. Fix: keep the guid and look
   it up per step. The rows say Spraggle's lines with a buddy search per row, with no pointer.
3. **Medium.** `uc:791`, `uc:812-821`, `uc:844-857`: the Inconspicuous keeps Precious as a raw `Creature*` from `Reset` to the
   transform (any length of time). A despawned or unloaded Precious leaves it dangling. Fix: a guid. The rows find Precious by
   a search at the transform.
4. **Low.** `uc:824-830`: if the chooser left the map in the 10 s, `Transform` does nothing, and she stays with npc flags 0 and
   no event until her next reset (SM16). Fix: transform anyway, or restore her gossip flag.
5. **Low.** `uc:919-925`: `GossipSelect` C-casts the AI with no type or action test. Fix: `dynamic_cast` and test the action.
6. **Low.** `uc:135-136`: Ringo's start lines -1000416 / -1000417 (5391 "I'm feeling kind of faint...", 5392 "Remember, if I
   faint again, the water that Spraggle gave you will revive me.") are never said (RG7). The accept should say them: the second
   is the only hint to use the canteen. Fix: say -1000416 at the accept (DECISIONS 6). R1 copies the module as it stands until
   then.
7. **Low.** `uc:635-641`: the Seductress's quest test is commented out. Any Hunter, with or without 7636, gets the fight and the
   head drop does not care. Fix: restore the 7636 test, or keep it on purpose (DECISIONS 7).
8. **Low.** `uc:390-397`: the trigger's cooldown is a function-level `static` map keyed by trigger id and shared by every player
   (and every map, though all 16 are on map 1). One player's mate blocks another's for 60 s even when the first mate is dead.
   Keep or key it by player (DECISIONS 3).
9. **Trivial.** `uc:244-250`: in the end show, `ClearFaint` returns before restoring faction 113, so Ringo keeps 35 for his last
   18 s (RG13). No visible effect. Fix: restore the faction before the post-event return.
10. **Trivial.** `uc:676-686`: `ForcedDespawn()` and then `RemoveFromWorld()` on herself and the Devourer, inside her own
    update. The core removes a forced-despawned creature itself. Fix: drop `RemoveFromWorld`.
11. **Trivial.** -1000652 "venemous" (D10); the twin 9762 is right. Fix: say 9762 (a broadcast id).
12. **Doc.** `uc:17-26`: `SDComment` names only 4245 and 4491; `ContentData` lists only `npc_ringo`.
13. **Doc.** `README.md`: the unloaded module leaves `ai_name` '' (AggressorAI), not the creatures' `ai_name`.

Rows defects:

- **R1 (high).** No rows for any subject: 4245, 4491, 4642 and 7636's head cannot be completed on a rows world; 4291 only on the
  static mate (D1-D6).
- **R2 (low).** The C++ lines -1000429, -1000430, -1000433 have no broadcast twin, and -1000448..-1000451 differ from theirs
  (D7, D8). R1 adds broadcast rows equal to the C++ text.
- **R3 (trivial).** `u1020`'s header claims a 14533 spawn that does not exist. Its rows are right and kept.

**R1, the rows package `ug-rows`.** The free block **5500801-5500899** for Un'Goro Crater:
- no `55008xx` id in `sql`, `modules` or `src` on fork/1181dev 82869d30e;
- no SHEET on fork/tc/cards-new-way 6dc0727e7 claims a `55008xx` id (the claimed blocks run up to 5500701-5500799);
- every id is under 16777215.

Quest script ids are the quests' own (`ScriptMgr` logs an error otherwise): `quest_start_scripts` 4245 and 4491 are free in base
and every update. No `quest_end_scripts` is written. The stamp comes after 20261118200000.

Layout:
- **conditions 5500801-5500819.** Each start row carries the module-not-loaded test (the shared reversed SCRIPT_LOADED, 230121's
  shape) on the giver, joined with its own test:
  - 4245 / 4491 INCOMPLETE on the leader;
  - Spraggle 9997 within 5 yd of Ringo;
  - no living 9683 within 25 yd of the player; 4291 INCOMPLETE; the trigger's cooldown (DECISIONS 3);
  - a living Primal Ooze within 30 yd / 5 yd of the captured ooze;
  - the option: 7636 INCOMPLETE, or level 60 and class Hunter and item 51636;
  - the Seductress's attacker a Hunter; her threat list above one.
- **generic_scripts 5500820-5500859:**
  - A-Me's accept: stand, faction 250 with a restore at respawn, `IMMUNE_TO_NPC` off, npc flags 0, the path walking;
  - A-Me's point scripts: say at 0, wait 5 s and say at 19, say and the group credit at 37, waits at 38 and 39, then despawn
    with questgiver flag back;
  - Ringo's accept: stand, `IMMUNE_TO_NPC` off, faction 113, npc flags 0, follow at 2 yd, pi/2;
  - Ringo's faint (one of four says, follow paused, sleep, faction 35) and wake (one of four says, stand, follow, faction 113);
  - the arrival credit and the eight-line show with Spraggle as a buddy, then the vanish;
  - the mate's summon (by the player, at the trigger's centre, facing 3.3, timed-or-dead 120 s);
  - the captured ooze's follow and its 16032 cast;
  - Simone: the choice (close gossip, laugh, stop, npc flags 0, the shout at 5 s); the transform at 10 s (the Seductress at her
    spot, the Devourer at Precious's, both hidden and despawned); the Precious summon and follow at her spawn; the Cleaner's
    summon with the same despawn for both.
- **map events 5500860-5500861.** A-Me's escort and Ringo's follow, started by their accepts.
  - A-Me: the lost check every 5 s out of combat. A member is lost when dead, beyond 100 yd or no longer holding 4245 (the
    1181dev `IsCurrentQuest` rule, `esc:235-236`). On loss: the fail for the group, home and despawn. A fight's end returns her
    to where it began (START_MAP_EVENT `datalong4` 6 = `ReturnToCombatStartPosition`).
  - Ringo: the check every 300 ms; the vanish **without** a fail (`fol:241-268`).
- **gossip menu 5500862** on 14527 (`gossip_menu_id` 5500862). **Its page row is npc_text 7041**, which exists (the C++ page
  through `npc_gossip` 24439), so `LoadGossipMenus` keeps it. One option "Show me your real face, demon." under the option's
  condition, its action the choice script. `scripts/rows_lint.py` checks the page.
- **creature_ai_events 5500863-5500889**, with `ai_name` 'EventAI' on 9623, 9999, 10290, 14527 and 14538 (14533 already has it):
  - A-Me's three aggro lines (not for a player, nor the escort player's victim);
  - Ringo's faint timer (30-60 s, then 60-120 s, following and out of combat), the 15591 hit, and the Spraggle check;
  - the captured ooze's 1 s / 2 s seek and the 5 yd merge check;
  - Simone's spawn (Precious) and Fool's Plight;
  - the Seductress's aggro (Hunter or the Cleaner), her two-attacker check, Kiss and Chain Lightning, the 20 min vanish; the
    Devourer's assist and evade.
  - 9026009 (the silence, `u1020`) is kept as it is.
- **broadcast_text 5500890-5500896:** the three emotes with no twin and the four A-Me lines as the C++ says them (R2, DECISIONS
  5).
- **paths:** `script_waypoint` 9623 copied to `creature_movement_template` 9623 (none exists today), started only by the accept;
  the point actions as movement scripts.
- **quest start scripts** 4245 and 4491 (`StartScript` set to their own id), every row gated.
- **the triggers:** `areatrigger_generic_script` 1726-1740 and 1766 (flags 0x3: alive only, not a GM), one script, with the gate
  of DECISIONS 3.
- **the restore** deletes every R1 row and puts back the old `StartScript` / `ai_name` / `gossip_menu_id` values.
- Wip checks:
  - the inform key numbering of `creature_movement_template` against `swp`;
  - the follow command's distance and angle fields;
  - that on i1 none of the accepts runs a row twice;
  - the trigger gate (D9).
- Not copied: the defects 4, 5 and 10 (no behaviour). Item 1's stuck state is not copied: the rows retry.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer |
|---|---|
| 1. can each check fall? | AM1 on "Faction: 35"; AM2 / AM4 / AM6 on no say; AM7 on no `gone`; AM8 on 4245 still incomplete; RG2 on no faint; RG3 on no wake; RG5 on no "[COMPLETE]"; RG6 on a missing line; RG8 on no `gone` or a failed 4491; LK1 on no `seen`; LK2 / LK3 / LK4 on a `seen`; OZ2 / OZ3 on no move / merge; SM1 on no Precious; SM2 on no option; SM6 / SM7 on no `seen` / `gone` |
| 2. GM-set vs played | played: the accepts, the walks, the canteen, the triggers, the fights, the loot, the gossip, the turn-ins. GM-set: the hops, the reads, `.quest add` 4642 and 7636 (named FALLBACKs), the `.aoedamage` clear at A-Me, the fights' FALLBACK `.aoedamage` with counts |
| 3. places a player cannot reach | none: the crater floor, A-Me's ledge path and the Refuge ramp are open ground |
| 4. which world | `.npc aiinfo` of the subject (W2) in Setup; ug-ooze in Release; ug-larkorwi by the world's name |
| 5. shortcut kills | only the named FALLBACK `.aoedamage` with counts; the Stompers at A-Me (not subjects) |
| 6. anchored windows | every window hangs on its act's mark (accept, faint, use, arrival, trigger entry, release, choice, aggro) and ends inside its step; chat forbids end with a `gps_probe` |
| 7. scaled | none (full paths, full faints, the real 60 s cooldown) |
| 8. what the card does not see | the E and U rows (section 3); the emotes as text only; the shout and laugh animations; the gait |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("script not found" on a rows world is the start's, before the run, 6.9) |
| 10. staleness | `depends` = `core:modules/mod-zone-ungoro-crater/`, `rows:<stamp of ug-rows>`, `trt:crates/trt/` (ug-simone also `rows:20261020143700` and `core:modules/mod-miscellaneous/`) |
| 11. Setup does only its subject | one hop to the subject, the premises, W2; ug-ame clears the three Stompers at A-Me (named) |
| 12. the lead's faction | One for the neutral content, Orko for Horde-only 4642 (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead faction.
   - Default: **One** for six cards, **Orko** for ug-ooze.
   - Alternative: Pali / Rogo, the same plan.
2. Simone with no Hunter seat.
   - Default: ug-simone plays the wrong-class branch with One and `.quest add 7636`; SM3 and SM9-SM15 stay U.
   - Alternative: a level 60 Hunter lab character (any faction) and a second card for the Hunter fight, the silence and the head.
3. The trigger gate on a C++ world (D9, defect 8).
   - Default: a small core change on the core line. `areatrigger_generic_script` gets a flag "skip when a C++ trigger script
     answers this trigger" (`StartAreaTriggerGenericScripts` tests `sScriptMgr` for the trigger's script). R1's rows carry it;
     R1 copies the cooldown with an invisible 60 s marker at the trigger's centre.
   - Alternative: no core change. R1 relies on its mate test (it stops after the C++'s same-call summon) and accepts that inside
     the C++'s 60 s cooldown with the mate dead a second mate can come on a C++ world.
4. Ringo's long walk.
   - Default: one card for the whole way (about 10 min), played; no scaling.
   - Alternative: none useful: the follower cannot start later on the way.
5. The four A-Me lines and the three emotes (D7, D8, R2).
   - Default: R1 adds broadcast rows equal to the C++ text (`$c` kept), so the rows equal the C++.
   - Alternative: R1 uses the old twins 5156-5159 and the C++ moves to them too (one text on both).
6. Ringo's unused start lines (defect 6).
   - Default: fix the module (say -1000416 at the accept) and R1 does the same once fixed; until then both are silent.
   - Alternative: leave them unused on both.
7. The Seductress's missing quest test (defect 7).
   - Default: restore it on `fix/ug-module` (a Hunter without 7636 gets the Cleaner); R1 copies the result.
   - Alternative: keep it open to every Hunter on both.
8. The captured ooze's merge test (defect 1).
   - Default: fix to `== CAST_OK` on `fix/ug-module`; the rows retry anyway.
   - Alternative: none (the bool reading is plainly wrong).

## Counts

68 mechanic rows (W 3, AM 14, RG 15, LK 10, OZ 8, SM 18): M 33, E 11, U 24. 32 of the 33 M are read by a new card; W1 has none (a log read, 6.1).

| Class | Rows |
|---|---|
| M (33) | W1, W2, AM1, AM2, AM3, AM4, AM6, AM7, AM8, AM13, RG1, RG2, RG3, RG5, RG6, RG8, RG12, LK1, LK2, LK3, LK4, LK6, LK10, OZ1, OZ2, OZ3, OZ5, SM1, SM2, SM4, SM5, SM6, SM7 |
| E (11) | AM9, AM11, AM12, RG4, RG10, RG15, LK5, LK8, OZ8, SM8, SM18 |
| U (24) | W3, AM5, AM10, AM14, RG7, RG9, RG11, RG13, RG14, LK7, LK9, OZ4, OZ6, OZ7, SM3, SM9, SM10, SM11, SM12, SM13, SM14, SM15, SM16, SM17 |

D: 15:

| Class | Count | D |
|---|---|---|
| rows wrong | 8 | D1, D2, D3, D4, D5, D6, D7, D8 |
| open | 1 | D9 |
| module wrong | 1 | D10 |
| accepted | 1 | D11 |
| equal on both | 4 | D12, D13, D14, D15 |

Module defects: 13 items: medium 3 (items 1-3), low 5 (items 4-8), trivial 3 (items 9-11), doc 2 (items 12, 13).
Rows defects: 3 (R1 high, R2 low, R3 trivial). Rows wip: **needed** (R1, one package `ug-rows`, ids 5500801-5500899, quest
start scripts 4245 and 4491).

Cards: 7 (ug-ame, ug-ame-lost, ug-ringo, ug-ringo-lost, ug-larkorwi, ug-ooze, ug-simone). Old cards: none.
