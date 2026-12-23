# Arathi Highlands (map 0, zone 45): the audit sheet

Opus 5.5, 2026-11-14 (the coverage check of the zone module). Same structure as `test-cases/Loch-Modan/SHEET.md`,
`test-cases/Searing-Gorge/SHEET.md`, `test-cases/Silverpine-Forest/SHEET.md`, `test-cases/Thunder-Bluff/SHEET.md`,
`test-cases/Durotar/SHEET.md` and `test-cases/Ironforge/SHEET.md`; the escort model is Loch Modan's (Miran, an `npc_escortAI`
started at a quest accept) and its generator `test-cases/Loch-Modan/lm_cards.py`. the owner’s rule of 2026-11-02: a zone is
done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that
differ from the C++ are a rows defect unless the C++ is proven wrong). Row ids (PH8, SH6 ...) are cited in the quotes of the
cards to be generated; D-numbers are the parity differences of section 1.7.

It covers the whole module `modules/mod-zone-arathi-highlands`: **three registered names**, all legacy named scripts
(`ah:458-479`), each an `npc_escortAI` started by a quest accept hook:
- `npc_professor_phizzlethorpe` (Professor Phizzlethorpe 2768, Faldir's Cove; `ah:34-131`), quest 665 "Sunken Treasure". The
  accept gives him the escort faction 113 and starts a walk on `script_waypoint` 2768 (points 0-20, 170 yd): up to a cave, where
  he works on the goggles while two Vengeful Surges 2776 appear and attack him, then he runs back and hands the goggles to Doctor
  Draxlegauge. At point 20 the escort's player (and his group) has 665 complete. He respawns at once at the end (instant
  respawn). A lost player or his death fails 665.
- `npc_shakes_o_breen` (Shakes O'Breen 2610, Faldir's Cove; `ah:133-318`), quest 667 "Death From Below". Not a walk: the
  escort has one point and is paused at the accept, so he stays where he stands. Three waves of Daggerspine naga (2595 raiders,
  2596 sorceresses) appear 90 yd away every 20 s and run at him; when the third wave is dead the escort's player (and his group)
  has 667 complete. A lost player fails 667; a player beyond 150 yd, or gone from the map, makes him vanish without a fail.
- `npc_kinelory` (Kinelory 2713, south of Hammerfall; `ah:320-456`), quest 660 "Hints of a New Plague?". The accept drops her
  IMMUNE_TO_NPC flag and starts a walk on `script_waypoint` 2713 (points 0-34, 630 yd) into Hammerfall to Apothecary Jorell's
  house and back to Quae. The Horde units on the way attack her; Jorell speaks when he does. At point 34 the escort's player (and
  his group) has 660 complete. She fights in bear form and heals herself. A lost player or her death fails 660.

With them, the base data those hooks lean on: the units' templates and spawns, the two paths, the twenty texts, the factions 35 /
41 / 74 / 83 / 113 / 123 / 231 / 390, the quest chains 665 -> 666 -> 668 -> 669 -> 670 -> 667 and 659 -> 658 -> 657 -> 660 ->
661, the units' own rows (the naga's and Jorell's EventAI, Kinelory's spell list 27130 and EventAI 271302) and the escort base
`ScriptedEscortAI.cpp`.

**Count:** 61 mechanic rows: M 28, E 16, U 17 (27 M read by a new card; W1 is a log read for the lab, W2 is every card's world
proof). **Cards: 6** new (`ah-` prefix, none exist): ah-sunken-treasure, ah-sunken-treasure-lost, ah-death-from-below,
ah-death-from-below-lost, ah-new-plague and ah-new-plague-lost. No old card covers the module. **Rows today** (fork/1181dev
**ad8d142a7**, the base world and every dated update): Phizzlethorpe and Shakes have `ai_name` '', Kinelory 'EventAI' (immune to
NPCs); none of the three quests has a `StartScript`; nothing names 2768, 2610, 2713, 2776, 660, 665 or 667 in
`creature_movement_template`, `creature_movement`, `quest_start_scripts`, `quest_end_scripts`, `generic_scripts`, `sql/d6` or
`sql/wip_updates`. On a rows world every accept is silent and **665, 667 and 660 can never be completed** (all three are event
quests): the 665 chain stops at its first step (666-670 and 667 out of reach) and the 660 chain at its fourth (661 out of reach).
**A rows wip package is needed** (R1, section 8.2; free ids **4500001-4500099**, Arathi Highlands's block, the zone id 45 times
100000 plus n; map events 4500020, 4500040 and 4500060; quest start scripts 665, 667 and 660). **D: 22** (module wrong 4, rows
wrong 12, open 3, accepted 1, equal on both 2). **Module defects: 10 items** (medium 1, low 2, trivial 5, doc 2). **Rows defects:
1** (R1 high: none of the three quests has rows). **Lead faction (4.1):** the Faldir's Cove cards play **Orko** alone (neutral
content: both quests open to all races, the Blackwater Raiders friendly to both factions; DECISIONS 1), the Kinelory cards play
**One** alone (660 is Alliance only, Quae and Kinelory are Alliance, the path runs into the Horde's Hammerfall).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-arathi-highlands/` on fork/1181dev **ad8d142a7** (the module's last commit **bfc12d0a1**), read by
  `git show`. This worktree is tc/ah-sheet off fork tc/cards-new-way 3678e1b49. 481 + 22 lines of C++, the README and the conf:
  - `ah` = `src/arathi_highlands.cpp` (481):
    - header `ah:17-22` (`SDComment: Quest support: 665`); ContentData `ah:24-26` lists only `npc_professor_phizzlethorpe`.
    - Phizzlethorpe: the enum `ah:38-53` (texts -1000264..-1000273, `QUEST_SUNKEN_TREASURE` 665, `ENTRY_VENGEFUL_SURGE` 2776);
      `struct npc_professor_phizzlethorpeAI : public npc_escortAI` `ah:55-113`:
      - `Reset` empty (`ah:62`).
      - `WaypointReached` `ah:64-102`: returns at once when `GetPlayerForEscort()` finds no player (`ah:66-69`); 4 ->
        `SAY_PROGRESS_2` to the player; 5 -> `SAY_PROGRESS_3`; 8 -> `EMOTE_PROGRESS_4`; 9 -> two `SummonCreature(2776, ...,
        TEMPSUMMON_TIMED_OR_CORPSE_DESPAWN, 600000)` at (-2056.41, -2144.01, 20.59, o 5.70) and (-2050.17, -2140.02, 19.54, o
        5.17) (`ah:82-85`); 10 -> `SAY_PROGRESS_5`; 11 -> `SAY_PROGRESS_6` and `SetRun()`; 19 -> `SAY_PROGRESS_7`; 20 ->
        `EMOTE_PROGRESS_8`, `SAY_PROGRESS_9` and `pPlayer->GroupEventHappens(665, m_creature)` (`ah:96-100`).
      - `Aggro` `ah:104-107`: `SAY_AGGRO` -1000268 at every aggro.
      - `JustSummoned` `ah:109-112`: the summon's `AttackStart(m_creature)`.
      - No `UpdateEscortAI` override: the base runs (`ScriptedEscortAI.cpp:351-369`).
    - `QuestAccept_npc_professor_phizzlethorpe` `ah:115-126`: for 665, `SetFactionTemplateId(FACTION_ESCORT_N_NEUTRAL_PASSIVE)`
      (113, `ScriptMgr.h:2451`), `SAY_PROGRESS_1` to the player, then `Start(false, guid, quest, true)` (walk, instant respawn).
    - Shakes: the enum `ah:137-143` (667, 2595, 2596); three hard-coded English strings `ah:145-147` (`BREEN_YELL_1` "All hands
      to battle stations! Naga incoming!", `NAGA_YELL_1` "You've plundered our treasures too long. Prepare to meet your watery
      grave!", `BREEN_SAY_2` "If we can just hold them now, I am sure we will be in the clear."); the coordinates `ah:149-155`
      (three summon spots (-2154.05, -1969.74, 15.37), (-2157.61, -1972.53, 15.55), (-2157.53, -1968.90, 15.41), o 5.54, and the
      target (-2109.84, -2017.03, 6.01)); `struct npc_shakes_o_breenAI : npc_escortAI` `ah:157-297`:
      - `Reset` `ah:171-181`: the wave timer to 20000 always; the wave id, the naga count and the QUESTGIVER flag only when not
        escorting. `Reset` runs at every evade (`ScriptedEscortAI.cpp:197-211`).
      - `DoSummon` `ah:185-192`: `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN`, 60000 ms.
      - `DoWaveSummon` `ah:194-214`: waves 1 and 3 two raiders (spots 0, 1) and a sorceress (spot 2); wave 2 two raiders;
        `MonsterSay(BREEN_SAY_2)` at wave 3.
      - `FinishEvent` `ah:216-231`: success -> `GroupEventHappens(667)`, remove ESCORTING | PAUSED, `Reset` (no `Stop()`);
        failure -> `DisappearAndDie()` only (no quest fail).
      - `JustSummoned` `ah:233-244`: wave 1's first raider yells `NAGA_YELL_1`; count + 1; `SetNoXP`; run `MovePoint(0, target,
        MOVE_PATHFINDING)`.
      - `SummonedCreatureJustDied` `ah:246-250`: count - 1, `loot.clear()`. No `SummonedCreatureDespawn` override.
      - `SummonedMovementInform` `ah:252-259`: at point 0, threat 10 both ways between Shakes and the naga.
      - `UpdateEscortAI` `ah:261-296`: while escorting, every 3 s: no escort player or beyond 150 yd -> `FinishEvent(false)`;
        after the wave timer: a wave and 20 s while fewer than three waves, else a 1 s recheck until the count is 0 ->
        `FinishEvent(true)`; then the base (`ScriptedEscortAI.cpp:351-369`).
    - `QuestAccept_npc_shakes_o_breen` `ah:299-313`: for 667, `MonsterYell(BREEN_YELL_1)`, `Start(false, guid, quest)`,
      `SetEscortPaused(true)`, `SetOrientation(2.67)`.
    - Kinelory: the enum `ah:324-344` (texts -1000948..-1000957, `SPELL_REJUVENATION` 3627, `SPELL_BEAR_FORM` 4948,
      `NPC_JORELL` 2733, `NPC_QUAE` 2712, `QUEST_HINTS_NEW_PLAGUE` 660); `struct npc_kineloryAI : public npc_escortAI`
      `ah:346-437`:
      - `Reset` `ah:356-360`: Bear Form timer 5-7 s, heal timer 2-5 s.
      - `JustRespawned` `ah:362-366`: sets IMMUNE_TO_NPC, then the base.
      - `WaypointReached` `ah:368-401`: 9 `SAY_REACH_BOTTOM`; 16 `SAY_WATCH_BACK` and `EMOTE_BELONGINGS`; 17 `SAY_DATA_FOUND`;
        18 `SAY_ESCAPE`, faces the player, `SetRun()`; 33 `SAY_FINISH`, then `EMOTE_HAND_PACK` at the nearest Quae within 10 yd
        and faces her (`ah:388-395`); 34 `GroupEventHappens(660)` (`ah:396-399`).
      - `Aggro` `ah:403-409`: an aggressor Jorell says -1000951 (at her); otherwise 10 % `SAY_AGGRO_KINELORY` -1000950.
      - `UpdateEscortAI` `ah:411-436`: replaces the base: Bear Form (re-armed 25-30 s on a cast), Rejuvenation on herself below
        80 % (re-armed 15-25 s on a cast), melee. Her spell list is never run and the base's "nearby hostiles attack a passive
        escort" step is dropped.
    - `QuestAccept_npc_kinelory` `ah:444-456`: for 660, `SAY_START`, remove IMMUNE_TO_NPC, `Start(false, guid, quest)`.
    - `AddSC_arathi_highlands` `ah:458-479`: three `Script`s, each `GetAI` + `pQuestAcceptNPC`.
  - `ldr` = `src/mod_zone_arathi_highlands_loader.cpp` (22): `ldr:15` reads `mod-zone-arathi-highlands.Enable` (default true);
    `ldr:17` the "disabled" line; `ldr:21` "[mod-zone-arathi-highlands] Arathi Highlands's scripts registered from the module".
  - `conf` = `conf/mod-zone-arathi-highlands.conf.dist` (`Enable = 1`); `readme` = `README.md` ("the core gives the creatures
    their `ai_name`").
- **Core** (fork/1181dev ad8d142a7): `ScriptedEscortAI.cpp` (`:95-134` `AssistPlayerInCombat` (CAN_ASSIST, 40 yd), `:136-165`
  `MoveInLineOfSight`, `:168-178` `JustDied` (fails the quest by `GroupEventFailHappens`), `:180-195` `JustRespawned` (the
  template faction back, `Reset`, `ResetCreature`), `:197-211` `EnterEvadeMode` (`Reset`, back to the combat start), `:214-243`
  `IsPlayerOrGroupDeadOrAway`, `:245-305` the waypoint walk (the waits run only out of combat; `:252-283` the end of the path:
  `ResetCreature`, QUESTGIVER flag, `DisappearAndDie`, `Respawn` when instant), `:307-327` the lost check (every 5 s, out of
  combat, only without the QUESTGIVER flag: `JustDied` then `ResetEscort`), `:330-349` `ResetEscort` (`:343` teleports home,
  then `DisappearAndDie`, then `Respawn` when instant), `:351-369` the base `UpdateEscortAI`, `:468-523` `Start` (`:470-480`
  refuses in combat or while escorting; `:513` npc flags to 0), `:538-548` `SetEscortPaused`, `:550-555` `GetAIInformation`
  ("EscortAI. Player %u [maxDist=%f]. State=0x%x"), `ScriptedEscortAI.h:32-35` (state bits: escorting 0x1, returning 0x2,
  paused 0x4), `:17` (100 yd)); `TemporarySummon.cpp` (`:101-122` TIMED_OR_CORPSE: gone once dead or at the timer out of combat;
  `:124-145` TIMED_OR_DEAD: gone with the corpse, or at the timer while alive and out of combat; `:245-277` `UnSummon` informs
  the summoner by `SummonedCreatureDespawn`, not `SummonedCreatureJustDied`); `Creature.cpp:3435-3449` (`DisappearAndDie`:
  `SetDeathState(JUST_DIED)` and `RemoveCorpse`, no AI `JustDied`, so no quest fail); `CreatureAISelector.cpp:44-46` (a script's
  `GetAI` comes before `ai_name`); `GameObject.cpp:1278-1284` (a GM is sent unspawned objects); `Player.cpp` (`:14651-14678`
  `CanSeeStartQuest` / `CanTakeQuest`, `:14932-15005` `AddQuest`, then the accept hook (value ignored), then the `StartScript`
  (`:15003`), `:15977` `GroupEventHappens`, `:15994-16008` `GroupEventFailHappens` (INCOMPLETE only)); `ScriptMgr.cpp:5687-5727`
  (`DoScriptText`: negative ids from `script_texts`); `Commands.cpp` (`:4228-4280` `.quest status`, "Quest ID: %u - [%s] -
  Rewarded: %s", `:3409` `.npc info`, `:6883` `.gps`, `:10715` `.npc aiinfo`); `Creature.h:52-81` (`flags_extra`: NO_AGGRO 0x2,
  PVP 0x80000, CAN_ASSIST 0x100000); `UnitDefines.h:406-414` (IMMUNE_TO_PLAYER 0x100, IMMUNE_TO_NPC 0x200, PVP 0x1000).
- **Rows** = fork/1181dev ad8d142a7, read as files only:
  - `w0510` = `sql/database_updates/world/20260510092659_world.sql` (the full `creature_template`): `:4330` 2768 Professor
    Phizzlethorpe ("Blackwater Raiders", 38, 1764 hp, faction 35, `npc_flags` 2, `unit_flags` 0, walk 1.05, `ai_name` '',
    `flags_extra` 1048578 = CAN_ASSIST + NO_AGGRO, 'npc_professor_phizzlethorpe'); `:4338` 2776 Vengeful Surge (40, 2125 hp,
    faction 41, spell list 27760, `ai_name` '', `flags_extra` 32); `:4200` 2610 Shakes O'Breen (40, 2125 hp, faction 390,
    `npc_flags` 2, `unit_flags` 0, `ai_name` '', `flags_extra` 1048578, 'npc_shakes_o_breen'); `:4185` 2595 Daggerspine Raider
    (38-39, faction 74, spell list 25950, 'EventAI', loot 2595); `:4186` 2596 Daggerspine Sorceress (39-40, faction 74, spell
    list 25960, 'EventAI', loot 2596); `:4283` 2713 Kinelory (38, 1436 hp, 1189 mana, faction 231, `npc_flags` 2, `unit_flags`
    4608 = PVP + IMMUNE_TO_NPC, walk 1, spell list 27130, 'EventAI', `flags_extra` 1572864 = PVP + CAN_ASSIST, 'npc_kinelory');
    `:4282` 2712 Quae (faction 123, `npc_flags` 2, `unit_flags` 4608, `ai_name` ''); `:4301` 2733 Apothecary Jorell (36, faction
    83, 'EventAI'); `:4336` 2774 Doctor Draxlegauge (faction 120); `:4328` 2766 Lolo the Lookout (390), `:4329` 2767 First Mate
    Nilzlix (120), `:4331` 2769 Captain Steelgut (120), `:4082` 2487 Fleet Master Seahorn, `:4281` 2711 Phin Odelic; the
    Hammerfall units `:4204` 2618 Hammerfall Peon (33-34, faction 83, `ai_name` ''), `:4205` 2619 Hammerfall Grunt (34-35, 83,
    'EventAI'), `:4291` 2721 Forsaken Bodyguard (35, 83), `:4284` 2714 Forsaken Courier (35, 83). No later update touches them.
  - `w0507` = `.../20260507165648_world.sql` (`quest_template`): `:1634` 665 "Sunken Treasure" (min 35, level 40, races 0,
    `QuestFlags` 2 party accept, `SpecialFlags` 2 event, next in chain 666); `:1636` 667 "Death From Below" (min 35, level 44,
    races 0, flags 2, special 2); `:1629` 660 "Hints of a New Plague?" (zone 267, min 30, level 37, races 589, flags 2, special
    2, next in chain 661). Start and complete scripts 0 for all three; 670's complete script is 670. 666 (prev 665), 668 (prev
    666), 669 (prev 668), 670 (prev 669); 659 (no prev), 658 (prev 659), 657 (prev 658), 661 (prev 660).
  - `w0516` = `.../20260516210743_world.sql:557-573`: 660 `PrevQuestId` = 657; 667 `PrevQuestId` = 670.
  - `w0511` = `.../20260511154529_world.sql`: the offer and request texts of 659-670 (no script).
  - `rel` = `.../20260507184157_world.sql`: questrelation `:7038` (2768, 665), `:7006` (2610, 667), `:7035` (2713, 660);
    involvedrelation `:888` (2774, 665), `:844` (2610, 667), `:879` (2712, 660). So Draxlegauge ends 665, Shakes ends his own
    667, Quae ends 660. Further: 2774 gives 666 and 668, 2610 gives 669 and ends 663, 668, 670, 2487 ends 669 and gives 670;
    2711 gives 659, 2712 ends 658, 659 and gives 657, 658, 661, 2713 ends 657.
  - `cre` = `sql/base/tw_world_creature.sql:57`: Phizzlethorpe 11348 (-2066.46 -2085.97 9.08, o 0.097, respawn 400 s),
    Draxlegauge 11221 (2.4 yd from him), Shakes 11311 (-2086.35 -2028.79 3.19, o 2.67, 400 s; 61 yd north of Phizzlethorpe),
    Kinelory 14653 (-1427.4 -3035.18 32.27, o 3.14, 60 s), Quae 14650 (2.5 yd from her, 30 s), Jorell 12006 (-1556.97 -3029.93
    13.73, 400 s). All `movement_type` 0, no `creature_addon` rows. 2776 has no spawn; 2595 / 2596 spawn only offshore (x -2145
    .. -2327, y -1478 .. -1785, the nearest about 250 yd from Shakes).
  - `swp` = `sql/base/tw_world_script_waypoint.sql:44`: 2768, points 0-20 (170 yd): 0 (-2077.73 -2091.17 9.49); 4 and 5 at
    (-2073.51 -2123.46 18.42), waits 2000 / 4000; 8-11 at the cave (-2043.49 -2153.73 20.2), waits 10000 / 20000 / 10000 / 2000;
    12-18 the same way back; 19 and 20 at (-2066.41 -2086.21 8.97), waits 6000 / 2000. 2713, points 0-34 (630 yd): 9 (-1450.48
    -3065.16, wait 5000, 142 yd along); 16-18 at (-1555.69 -3028.02 13.64), 2.3 yd from Jorell, waits 3000 / 5000 / 2000, 276 yd
    along; 33 (-1427.58 -3032.53, wait 5000, 2 yd from Quae); 34 (-1427.4 -3035.17), her spawn. 2610: one point 0 at
    (-2157.61 -1972.53 15.55), the second naga spot. No `script_escort_data` and no `creature_movement_template` for any of them.
  - `stx` = `sql/base/tw_world_script_texts.sql:52`: all twenty texts exist. -1000264 "Ok, $N. Follow me to the cave ...",
    -1000265, -1000266, -1000269, -1000270, -1000271, -1000273 says with emote 1; -1000267 "%s begins tinkering with the goggles
    before the stone." and -1000272 "%s hands one glowing goggles over to Doctor Draxlegauge." emotes; -1000268 "Help!!! Get
    these things off me so I can get my work done!"; -1000948 "Well then, let's get this started. ...", -1000949 "All right,
    this is where we really have to be on our paws. Be ready!", -1000950 "Attack me if you will, but you won't stop me from
    getting back to Quae.", -1000951 "You have my word that I shall find a use for your body after I've killed you, Kinelory.",
    -1000952 "Watch my rear! ...", -1000953 "%s begins rummaging through the apothecary's belongings." (emote), -1000954 "I bet
    Quae'll think this is important. ...", -1000955 "Okay, let's get out of here quick quick! ...", -1000956 "We made it! Quae,
    we made it!", -1000957 "%s hands her pack to Quae." (emote). Says in language 0.
  - `bt` = `sql/base/tw_world_broadcast_text.sql:49` (the rows' texts): Phizzlethorpe 845-851 (progress 1-7, 848 the tinkering
    emote), 859 (aggro), 889 "%s hands the glowing goggles over to Doctor Draxlegauge." (emote), 890 (progress 9); Kinelory 816
    (start), 817 (bottom), 818 (watch my rear), 819 (rummaging, emote), 821 (data found), 822 (escape), 892 (finish), 891 (hands
    her pack, emote), 897 (aggro), all language 7 (Common); Jorell 895 "You will never stop the Forsaken, $r. ...", 896 "... after
    I've killed you, $r." (language 7); Shakes 6372 "All hands to battle stations! Naga incoming!", 854 (the naga line), 863 (his
    wave 3 line), all `chat_type` 0.
  - `aie` / `ais` / `csp` = `sql/base/tw_world_creature_ai_events.sql:52`, `..._ai_scripts.sql:58`, `..._creature_spells.sql:127`:
    259502 (2595, below 15 % flee), 259602 (2596, flee), 259601 (2596, below 50 % Lightning Shield 8134), 271302 (2713,
    FRIENDLY_HP 800 within 40 yd, Rejuvenation 3627), 273301 (2733, aggro, random say 895 / 896); spell lists 25950 (2595: 6533,
    first 12-15 s, then 17-34 s), 25960 (2596: 20824 every 3-4 s), 27130 (2713: Bear Form 4948, first 1-3 s, then 30-38 s), 27760
    (2776: 14907, first 1-7 s, then 25-32 s). Nothing for 2768, 2610, 2712 or 2774.
  - `fac` = `sql/base/tw_world_faction_template.sql:51`: 35 (friendly to all), 41 (hostile 1: hostile to players and to 113),
    74 (hostile 1, enemies 289 and 1010; the naga), 83 (our 4, friendly 4, hostile 2: Horde, hostile to Alliance and to 231),
    113 (our 1, friendly 1, hostile 0: the escortee), 120 (neutral to all), 123 (our 2, friendly 2, hostile 4: Alliance, hostile
    to Horde), 231 (our 3, friendly 2, hostile 8), 390 (Blackwater Raiders, enemy 60 = the naga's faction).
  - `near` (spawns read from `cre`, distances by script, 30 yd of each path point): Phizzlethorpe's path has only a toad and
    Captain Steelgut (both harmless) near it, the cave is empty; Shakes's spot has Lolo, Nilzlix and a Blackwater Deckhand
    (friendly); Kinelory's path passes twenty Horde units of Hammerfall at points 5-20 and 29-30 (Hammerfall Grunts and Peons,
    four Forsaken Bodyguards and a Forsaken Courier 2.4-3.5 yd from points 15 and 19, respawn 300-400 s, the grunts and peons
    wandering), all faction 83.

## 1. Inventory

### 1.1 Units, objects, texts, quests (map 0)

| Entry | Name | Facts | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 2768 | Professor Phizzlethorpe | 38, faction 35, quest giver, NO_AGGRO, CAN_ASSIST (`w0510:4330`) | 11348 (`cre:57`, 400 s) | `npc_professor_phizzlethorpeAI` (`ah:55-113`) | the default (`ai_name` '') |
| 2776 | Vengeful Surge | 40, faction 41, spell list 27760 (`w0510:4338`) | none: summoned at point 9 | the default + its spell list | (never summoned today) |
| 2610 | Shakes O'Breen | 40, faction 390, quest giver, NO_AGGRO, CAN_ASSIST (`w0510:4200`) | 11311 (`cre:57`, 400 s) | `npc_shakes_o_breenAI` (`ah:157-297`) | the default (`ai_name` '') |
| 2595 / 2596 | Daggerspine Raider / Sorceress | 38-40, faction 74, EventAI, spell lists (`w0510:4185-4186`) | offshore only; summoned by the waves | `CreatureEventAI` (their own rows) | (never summoned today) |
| 2713 | Kinelory | 38, faction 231, quest giver, PVP + IMMUNE_TO_NPC, CAN_ASSIST, spell list 27130 (`w0510:4283`) | 14653 (`cre:57`, 60 s) | `npc_kineloryAI` (`ah:346-437`) | `CreatureEventAI` (271302, `csp` 27130), immune to NPCs |
| 2712 | Quae | faction 123, quest giver (`w0510:4282`) | 14650 (30 s) | the default | the default |
| 2733 | Apothecary Jorell | 36, faction 83, EventAI 273301 (`w0510:4301`) | 12006 (400 s) | `CreatureEventAI` | `CreatureEventAI` |
| 2774 | Doctor Draxlegauge | faction 120, ends 665 | 11221 | the default | the default |
| -1000264..-1000273 | Phizzlethorpe's lines | `stx:52` | | said by the C++ | never; `bt` 845-851, 859, 889, 890 exist |
| -1000948..-1000957 | Kinelory's and Jorell's lines | `stx:52` | | said by the C++ | never; `bt` 816-822, 891, 892, 895-897 exist |
| (hard-coded) | Shakes's and the naga's lines | `ah:145-147` | | `MonsterYell` / `MonsterSay` | never; `bt` 6372, 854, 863 exist |
| 665, 667, 660 (quests) | the three escorts | event quests (`w0507`) | | completed by the C++ | none can be completed |

No game object, area trigger, map event, gossip or spell of the zone is named by the module.

### 1.2 The way in and the way

- **Faldir's Cove** (west coast): Phizzlethorpe stands 2.4 yd from Draxlegauge, Shakes 61 yd north of them on the beach. Nothing
  hostile stands within 30 yd of Phizzlethorpe's path or of Shakes (`near`); the cave of points 8-11 is empty. Open ground for a
  level 60 (lesson (f)): the only hostiles are the event's own summons.
- **Phizzlethorpe's path** (`swp`, 170 yd): south up into the cave and back. At walk speed (about 2.6 yd/s) with the waits:
  point 4 about 14 s after the accept, point 8 about 37 s, point 9 (the surges) about 47 s; with no fight point 10 about 67 s,
  point 11 77 s (then he runs, about 8 yd/s), point 19 about 90 s, point 20 (the credit) about 96 s, gone and back at about 98 s.
  The waits do not run while he fights (`ScriptedEscortAI.cpp:245-251`): every fight adds its length.
- **Shakes's event**: the naga appear at the three spots 90 yd north-west of him, 9-12 yd above the beach, and run 65 yd to the
  target 26 yd from him. Waves at about acc+20, acc+40 and acc+60; every evade of Shakes restarts the 20 s (SH5).
- **Kinelory's path** (`swp`, 630 yd): from her camp south and down to the valley floor (point 9), west into Hammerfall to
  Jorell's house (points 15-18, 276 yd along), then running back north-east over the hill to Quae. At walk speed (2.5 yd/s):
  point 9 about 57 s, point 16 about 115 s, then 10 s of waits, point 33 about 170 s, the credit about 176 s, each plus every
  fight. The Horde units of Hammerfall (faction 83) attack her once her IMMUNE_TO_NPC flag is off; she stops while fighting
  (lesson (h)).
- **Quest 665** needs nothing before it; **667** needs 670 rewarded (`w0516:569-573`), so its cards take `[setup]
  quests_rewarded = [665, 666, 668, 669, 670]`; **660** needs 657 rewarded (`w0516:557-561`), so its cards take
  `quests_rewarded = [659, 658, 657]`. Every accept is the player's, by the giver's dialog.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:15-21` | none (not loaded) or the "disabled" line | the world log at start: a log read for the lab (6.12) | M | n/a | none |
| W2 | the three units' AI | `npc_professor_phizzlethorpeAI`, `npc_shakes_o_breenAI`, `npc_kineloryAI` (`CreatureAISelector.cpp:44-46`) | the default AI (Phizzlethorpe, Shakes), `CreatureEventAI` (Kinelory) | `.npc aiinfo` on the card's subject in Setup, reply waited for | M | n/a (the proof) | all |
| W3 | the module unloaded while running | a spawned unit keeps the C++ AI; the hooks go at once | the rows from the next accept and respawn | none: `module unload` is a console command | U | D22 | none |

### 1.4 Phizzlethorpe's escort, "PH" (quest 665)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PH1 | before the accept: a quest giver on faction 35, NO_AGGRO, CAN_ASSIST | `w0510:4330` | the same | Setup premise: `.npc info` "Faction: 35." and "npcFlags: 2." | E | = | none (premise) |
| PH2 | the accept: faction 113 until his respawn, -1000264 said to the player, npc flags 0 | `ah:115-126`, `ScriptedEscortAI.cpp:513` | none: faction 35, npc flags 2, silent (R1) | Accept: -1000264 "Ok, <name>. Follow me to the cave ..." by "Professor Phizzlethorpe" in acc..acc+2 (benilla, unverified); `.npc info` at acc+1 "Faction: 113." and "npcFlags: 0." | M | D1 | ah-sunken-treasure, ah-sunken-treasure-lost |
| PH3 | he walks the 21 points of `script_waypoint` 2768 | `ah:124`, `swp` | none (R1) | Accept: his first wire move in acc+1..acc+6 (the premise of every later step) | M | D1 | ah-sunken-treasure, ah-sunken-treasure-lost |
| PH4 | point 4 says -1000265, point 5 says -1000266 (both to the player), point 8 emotes -1000267 | `ah:72-80` | none (R1) | Walk: each text in its window from acc (acc+18..acc+25, acc+20..acc+27, acc+40..acc+48: the path's points give 20.8, 23.0 and 43.6 s, round 1 measured 20.9, 22.2-23.2 and 42.8-43.7 s) | M | D3 | ah-sunken-treasure |
| PH5 | point 9: two Vengeful Surges 2776 appear 15-16 yd from him at fixed spots and attack him; each is gone once dead, or after 600 s out of combat | `ah:81-85`, `ah:109-112`, `TemporarySummon.cpp:101-122` | none (R1) | Cave: an `until` on the client's unit scan for "Vengeful Surge" (or acc+60), mark s; two wire `seen 2776` in s-1..s+2; two surges with `target 2776 -> 2768` (one per surge) in s..s+4: their `attack start` falls in the summon's tick, before the client has them, so the wire carries only the target field of the create block (i2-20261114-221310) | M | D2 | ah-sunken-treasure |
| PH6 | his aggro line -1000268 at every aggro (no chance) | `ah:104-107` | none (R1) | Cave: -1000268 "Help!!! Get these things off me ..." in s..s+4 | M | D3 | ah-sunken-treasure |
| PH7 | the waits do not run while he fights; after the surges die he finishes the cave: point 10 says -1000269, point 11 says -1000270 and he runs | `ah:87-93`, `ScriptedEscortAI.cpp:245-251`, `swp` | none (R1) | Cave: Orko kills both surges, mark k at the second death; -1000269 in k+2..k+25; -1000270 9-12 s after it; his wire run speed after it recorded | M | D2 | ah-sunken-treasure |
| PH8 | point 19 says -1000271; point 20 emotes -1000272, says -1000273 and gives 665 complete to the escort's player and his group | `ah:94-100`, `Player.cpp:15977` | **never**: nothing completes the event quest (R1) | Back: -1000271 in the window from the -1000270 mark (+12..+25); the quest log's 665 complete 5-9 s after it, mark h; -1000272 and -1000273 in h-1..h+2; `.quest status 665` "[COMPLETE] - Rewarded: No" at h+2 | M | D3, D18 | ah-sunken-treasure |
| PH9 | the end of the path, 2 s after point 20: the quest giver flag, he is gone and back at once at his spawn on faction 35 (instant respawn) | `ScriptedEscortAI.cpp:252-283`, `:180-195`, `ah:124` | none (R1) | End: the lead still follows him, so trt.log `follow: the followee is gone` in h..h+5, and the next pick by name finds him within 8 s of it; `.npc info` at h+6 "Faction: 35." and "npcFlags: 2.". The wire tap writes no `gone 2768` / `seen 2768` for this despawn: the same guid is created again inside the client's 2 s fade (w1-20261114-221307, i2-20261114-221310) | M | D3 | ah-sunken-treasure |
| PH10 | Draxlegauge ends 665 and gives 666 | `rel:888` | the same (once 665 can complete) | Turn-in: Orko turns 665 in at Draxlegauge; `.quest status 665` "Rewarded: Yes" | E | = | ah-sunken-treasure |
| PH11 | the lost escort: his player dead or beyond 100 yd, checked every 5 s out of combat: 665 fails, he is put home, gone and back at once (instant respawn) | `ScriptedEscortAI.cpp:307-327`, `:168-178`, `:330-349` | none (R1) | Away: Orko runs about 120 yd off, mark l; the quest log's 665 failed in l..l+15, mark f; `.quest status 665` "[FAILED]"; Back: on his return, `.npc info` "Faction: 35." and "npcFlags: 2.", and `.gps` with Phizzlethorpe selected within 3 yd of his spawn | M | D4 | ah-sunken-treasure-lost |
| PH12 | his death on the way fails 665 | `ScriptedEscortAI.cpp:168-178` | none (R1) | none: the cards defend him (his death is a premise, not a subject) | U | D4 | none |
| PH13 | the surges outlive a failed or abandoned escort: hostile to players, up to 600 s out of combat in the cave; a quick new escort meets four | `ah:82-85`, `TemporarySummon.cpp:101-122` | R1 copies the summon | none: no card leaves a surge alive (the lost card fails before point 9) | U | = | none |
| PH14 | while escorting he attacks a non-friendly unit that fights a player within 40 yd (CAN_ASSIST) | `ScriptedEscortAI.cpp:95-134` | none (R1 assists the escort's player only, D20) | none: the surges go for him first; Orko never fights alone near him | U | D20 | none |
| PH15 | the group: credit to members at reward distance; fail only when every online member is lost | `ScriptedEscortAI.cpp:214-243`, `Player.cpp:15977-16008` | R1 sketch (D19) | none: Orko plays alone | U | D19 | none |
| PH16 | no escort player on the map (logged out): `WaypointReached` returns, so no line and no credit, while the walk goes on | `ah:66-69` | R1: the map event's failure | none: a logout is not a card step | U | = | none |
| PH17 | the base `UpdateEscortAI`: nearby hostiles attack him while he is passive, melee (no spell list) | `ScriptedEscortAI.cpp:351-369` | n/a | none: the surges attack him by their own `AttackStart` (PH5) | E | = | none |
| PH18 | the accept sets faction 113 and says -1000264 before `Start`, which refuses in combat: then no walk, faction 113 until his respawn, the quest held (item 5) | `ah:119-124`, `ScriptedEscortAI.cpp:470-480` | R1's script ends in combat before any change | none: needs a fight at the accept | U | = | none |

### 1.5 Shakes O'Breen's event, "SH" (quest 667)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SH1 | before the accept: a quest giver on faction 390, NO_AGGRO, CAN_ASSIST | `w0510:4200` | the same | Setup premise: `.npc info` "Faction: 390." and "npcFlags: 2." | E | = | none (premise) |
| SH2 | the accept: he yells "All hands to battle stations! Naga incoming!", an escort on one point starts and is paused at once, npc flags 0 | `ah:299-313`, `ScriptedEscortAI.cpp:513`, `:538-548` | none: npc flags 2, silent (R1) | Accept: the yell by "Shakes O'Breen" in acc..acc+2 (the chat type recorded: a yell expected; benilla, unverified); `.npc info` at acc+1 "npcFlags: 0."; `.npc aiinfo` at acc+2 "State=0x5" | M | D5 | ah-death-from-below, ah-death-from-below-lost |
| SH3 | he never walks: one point, paused from the start | `ah:307-308`, `swp` (2610: one point) | n/a (he stands either way) | Accept: no wire move of 2610 in acc..acc+18 | M | = | ah-death-from-below |
| SH4 | wave 1, 20 s after the accept: two raiders and a sorceress at the three spots 90 yd north-west; the first raider yells "You've plundered our treasures too long. ..."; each runs to the target 26 yd from Shakes, then he and it hold threat on each other; no XP; each is gone 60 s after leaving combat alive | `ah:194-214`, `ah:233-244`, `ah:252-259`, `TemporarySummon.cpp:124-145` | none (R1) | Wave 1: an `until` on the client's unit scan for "Daggerspine Raider" (or acc+30), mark w1; wire `seen 2595` twice and `seen 2596` once in w1-1..w1+2, w1 in acc+18..acc+25; the naga yell in w1..w1+2 (the speaker "Daggerspine Raider"; benilla, unverified); `attack start by 2595 on ` in w1+5..w1+20, the target recorded (Shakes expected) | M | D5 | ah-death-from-below |
| SH5 | wave 2 (two raiders) and wave 3 (two raiders and a sorceress, with Shakes's say "If we can just hold them now, ..."): each 20 s after the last, the 20 s restarted at every evade of Shakes | `ah:194-214`, `ah:171-174`, `ah:279-284` | none (R1, D11) | Wave 2: `seen 2595` twice in w1+19..w1+45, mark w2; Wave 3: `seen 2595` twice and `seen 2596` once in w2+19..w2+45, mark w3; Shakes's say in w3..w3+2; the gaps w2-w1 and w3-w2 recorded with Shakes's combat ends | M | D5, D11 | ah-death-from-below |
| SH6 | after wave 3, every 1 s: when every summoned naga has died, 667 complete for the escort's player and his group; the escort state off; the quest giver flag back | `ah:216-231`, `ah:285-291`, `ah:246-250` | **never** (R1) | Credit: Orko kills every naga (the wire deaths), mark d at the eighth; the quest log's 667 complete in d..d+22 (the check first runs when the 20 s wave timer ends after wave 3 or after Shakes's last evade, `ah:171-181`, `ah:276-291`), mark h; `.quest status 667` "[COMPLETE] - Rewarded: No" at h+1; `.npc info` "npcFlags: 2." and `.npc aiinfo` "State=0x0" at h+2 | M | D6 | ah-death-from-below |
| SH7 | the naga give no XP and their corpses are emptied | `ah:238`, `ah:249` | R1 cannot clear the loot (D10) | none judged: a level 60 gets no XP from them anyway; one naga corpse's loot window recorded | U | D10 | ah-death-from-below (recorded) |
| SH8 | the naga keep their own rows: flee at 15 %, the sorceress's Lightning Shield at 50 %, spell lists 25950 / 25960 | `aie`, `ais`, `csp` | the same | none judged: their casts recorded | E | = | none |
| SH9 | the lost event: his player dead or beyond 100 yd, checked every 5 s while Shakes is out of combat: 667 fails; he is put home and gone for 400 s | `ScriptedEscortAI.cpp:307-327`, `:168-178`, `:330-349` | none (R1) | Away: Orko runs 110-140 yd off, mark l; the quest log's 667 failed in l..l+15, mark f; `.quest status 667` "[FAILED]"; Back: no `seen 2610` in b..b+10 at his spot | M | D7 | ah-death-from-below-lost |
| SH10 | his own check every 3 s, also in combat: no escort player on the map, or beyond 150 yd: he is gone **without failing 667**; the player holds an event quest with no event until he abandons it (item 2) | `ah:265-274`, `ah:224-228`, `Creature.cpp:3435-3449` | R1 per DECISIONS 2 | none: out of combat it races SH9 (whichever check runs first); in combat it needs a 150 yd run during a fight | U | D8 | none |
| SH11 | a naga that leaves alive (60 s out of combat, as after a flee or a lost path) is never counted off: after wave 3 the event never ends until the player is lost (item 1) | `ah:246-250`, `TemporarySummon.cpp:124-145`, `:245-277` | R1 per DECISIONS 2 | none: needs a naga left alone for 60 s; a module defect path | U | D9 | none |
| SH12 | while escorting he attacks a non-friendly unit that fights a player within 40 yd (CAN_ASSIST) | `ScriptedEscortAI.cpp:95-134` | none (D20) | none: the naga go for him (threat) | U | D20 | none |
| SH13 | his death during the event fails 667 | `ScriptedEscortAI.cpp:168-178` | none (R1) | none: Orko defends him | U | D7 | none |
| SH14 | the group: credit at reward distance; fail only when every online member is lost | `ScriptedEscortAI.cpp:214-243` | R1 sketch (D19) | none: Orko plays alone | U | D19 | none |
| SH15 | he ends 667 (his own quest) once the credit is in | `rel:844` | the same | Turn-in: Orko turns 667 in at Shakes; `.quest status 667` "Rewarded: Yes" | E | = | ah-death-from-below |
| SH16 | the respawn after a fail: 400 s, quest giver, faction 390 | `cre:57`, `ScriptedEscortAI.cpp:180-195`, `ah:171-181` | the same template | none: a 400 s wait (DECISIONS 8) | U | = | none |
| SH17 | his and the naga's lines are hard-coded English (not localised), while `bt` 6372, 854 and 863 hold the same texts (item 6) | `ah:145-147` | R1 uses the `bt` rows | none judged: the texts are read in SH2, SH4, SH5 | E | = | none |

### 1.6 Kinelory's escort, "KI" (quest 660), and the quests, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KI1 | before the accept: a quest giver on faction 231, IMMUNE_TO_NPC and PVP, CAN_ASSIST | `w0510:4283`, `ah:362-366` | the same | Setup premise: `.npc info` "Faction: 231." and "npcFlags: 2."; "Unit Flags:" recorded (4608 expected) | E | = | none (premise) |
| KI2 | the accept: she says -1000948, drops IMMUNE_TO_NPC, npc flags 0 | `ah:444-456`, `ScriptedEscortAI.cpp:513` | none: immune, npc flags 2, silent (R1) | Accept: -1000948 "Well then, let's get this started. ..." by "Kinelory" in acc..acc+2 (benilla, unverified); `.npc info` at acc+1 "npcFlags: 0.", "Unit Flags:" recorded (4096 expected) | M | D12 | ah-new-plague, ah-new-plague-lost |
| KI3 | she walks the 35 points of `script_waypoint` 2713 | `ah:453`, `swp` | none (R1) | Accept: her first wire move in acc+1..acc+6 (the premise of every later step) | M | D12 | ah-new-plague, ah-new-plague-lost |
| KI4 | the Horde units of Hammerfall attack her by sight once she is not immune; she stops while fighting and walks on after | `fac`, `near`, `ScriptedEscortAI.cpp:245-305` | none (R1) | Hammerfall: every wire `attack start by <entry> on ` against her recorded; her move again within 8 s of each fight's end; the arrival at point 16 (KI9) proves she walked on | M | D12 | ah-new-plague |
| KI5 | her fight: Bear Form 4948 5-7 s into her first fight, then every 25-30 s; Rejuvenation 3627 on herself below 80 % every 15-25 s; melee; her spell list 27130 and EventAI 271302 unused | `ah:411-436` | `csp` 27130 (Bear Form first 1-3 s, then 30-38 s) and `aie` 271302 (Rejuvenation on any friendly missing 800 hp within 40 yd), once she fights (R1, D15) | Hammerfall: her first wire cast of 4948 in c+4..c+9 after her first `attack start` mark c; every 3627 cast recorded with its target | M | D15 | ah-new-plague |
| KI6 | her aggro line -1000950 at 10 % of her aggros (none when the aggressor is Jorell) | `ah:403-409` | R1 copies (10 %) | Hammerfall: the count of -1000950 recorded (a chance line, not judged) | E | = | ah-new-plague (recorded) |
| KI7 | point 9 says -1000949 | `ah:372-374` | none (R1) | Bottom: -1000949 "All right, this is where we really have to be on our paws. ..." in acc+50..acc+120 (FALLBACK window, lab point 6), mark p9 | M | D13 | ah-new-plague |
| KI8 | Jorell 2.3 yd from points 16-18 attacks her; when he is her aggressor the C++ makes him say -1000951 ("..., Kinelory."), and his own EventAI says 895 or 896 at the same aggro: two lines on C++ (item 3) | `ah:403-409`, `aie` 273301, `bt` | Jorell's EventAI line only | Jorell: wire `attack start by 2733 on ` in p9..p9+120, the target recorded (Kinelory expected), mark j; Jorell's lines in j..j+2 recorded (two on C++, one on rows) | M | D13, D16 | ah-new-plague |
| KI9 | point 16 says -1000952 and emotes -1000953; point 17 says -1000954; point 18 says -1000955, faces the player and runs | `ah:375-386` | none (R1) | Escape: -1000952 and -1000953 within 2 s of each other, mark r16; -1000954 3-5 s after; -1000955 5-8 s after that; her wire run speed after it recorded | M | D13 | ah-new-plague |
| KI10 | point 33 says -1000956, emotes -1000957 at Quae within 10 yd and faces her | `ah:387-395` | none (R1) | Finish: -1000956 "We made it! Quae, we made it!" in r16+40..r16+150, mark q; -1000957 in q..q+1 | M | D13 | ah-new-plague |
| KI11 | point 34, 5 s later: 660 complete for the escort's player and his group | `ah:396-399`, `Player.cpp:15977` | **never** (R1) | Finish: the quest log's 660 complete in q+4..q+9, mark h; `.quest status 660` "[COMPLETE] - Rewarded: No" at h+1 | M | D13 | ah-new-plague |
| KI12 | the end of the path at point 34 (no wait): the quest giver flag, she is gone; back after 60 s at her spawn with IMMUNE_TO_NPC | `ScriptedEscortAI.cpp:252-283`, `ah:362-366`, `cre:57` | none (R1) | Gone: wire `gone 2713` in h..h+3 (ah-new-plague); Return: `seen 2713` 55-70 s after her `gone`, `.npc info` "npcFlags: 2." and "Unit Flags:" recorded (4608 expected) (ah-new-plague-lost) | M | D13 | ah-new-plague, ah-new-plague-lost |
| KI13 | the lost escort: her player dead or beyond 100 yd, checked every 5 s out of combat: 660 fails, she is put home and gone for 60 s | `ScriptedEscortAI.cpp:307-327`, `:168-178`, `:330-349` | none (R1) | Away: One runs about 120 yd off, mark l; the quest log's 660 failed in l..l+15, mark f; `.quest status 660` "[FAILED]" | M | D14 | ah-new-plague-lost |
| KI14 | her death on the way fails 660 | `ScriptedEscortAI.cpp:168-178` | none (R1) | none: One defends her (a premise) | U | D14 | none |
| KI15 | her `UpdateEscortAI` drops the base's "nearby hostiles attack a passive escort" step and her spell list (item 7) | `ah:411-436`, `ScriptedEscortAI.cpp:351-369` | n/a | none: the Hammerfall units attack her by sight anyway (KI4) | E | = | none |
| KI16 | while escorting she attacks a non-friendly unit that fights a player within 40 yd (CAN_ASSIST) | `ScriptedEscortAI.cpp:95-134` | none (D20) | none: in Hammerfall the units go for her or for One at random; not separable | U | D20 | none |
| KI17 | the group: credit at reward distance; fail only when every online member is lost | `ScriptedEscortAI.cpp:214-243` | R1 sketch (D19) | none: One plays alone | U | D19 | none |
| KI18 | Quae ends 660 and gives 661 | `rel:879` | the same (once 660 can complete) | Turn-in: One turns 660 in at Quae; `.quest status 660` "Rewarded: Yes" | E | = | ah-new-plague |
| KI19 | her lines: `script_texts` in language 0 (all hear them); the `bt` rows the rows will use are language 7 (Common) | `stx`, `bt` | R1 uses `bt` | none judged: One (Alliance) reads Common either way | E | D17 | none |
| Q1 | the 665 chain: 665 (Phizzlethorpe; Draxlegauge ends it) -> 666 -> 668 -> 669 (Seahorn, Booty Bay) -> 670 (Seahorn; Shakes ends it) -> 667 (Shakes) | `rel`, `w0507`, `w0516` | the same | none judged: the Setups take it by `quests_rewarded` | E | = | none |
| Q2 | the 660 chain: 659 (Phin Odelic, Hillsbrad) -> 658 -> 657 (Quae, Kinelory) -> 660 (Kinelory; Quae ends it) -> 661 | `rel`, `w0507`, `w0516` | the same | none judged | E | = | none |
| Q3 | 665, 667 and 660 are event quests (`SpecialFlags` 2, party accept): only their scripts complete them | `w0507:1629-1636` | the same | none: base data; PH8, SH6, KI11 show it | E | = | none |
| Q4 | 665 and 667 are open to every race; 660 is Alliance only (`RequiredRaces` 589) | `w0507` | the same | none: the lead faction (4.1) | E | = | none |

### 1.7 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the accept of 665 | faction 113, the line, npc flags 0, the walk | nothing: 665 held and never completed | **rows wrong** (R1) | PH2, PH3 |
| D2 | the cave | two surges on him; the waits hold through the fight; the run back | nothing | **rows wrong** (R1) | PH5, PH7 |
| D3 | 665's lines, credit and end | nine lines, 665 complete at point 20, gone and back at once | nothing: 665, and with it 666-670 and 667, out of reach | **rows wrong** (R1) | PH4, PH6, PH8, PH9 |
| D4 | the fail of 665 | the lost check and his death fail 665; home, gone, back at once | nothing | **rows wrong** (R1) | PH11, PH12 |
| D5 | the accept of 667 and the waves | the yell, the paused escort, three waves of naga with their yell and say | nothing | **rows wrong** (R1; the yells by `bt` 6372 / 854 as yells) | SH2, SH4, SH5 |
| D6 | 667's credit | 667 complete when every naga has died after wave 3; the flag back | nothing: 667 out of reach | **rows wrong** (R1) | SH6 |
| D7 | the fail of 667 | the lost check and his death fail 667; gone for 400 s | nothing | **rows wrong** (R1) | SH9, SH13 |
| D8 | his own 150 yd / no-player check | gone without a fail; the quest stays held | R1 per DECISIONS 2 | **module wrong** (item 2) | none (SH10 U) |
| D9 | a naga leaving alive | the event never ends | R1 per DECISIONS 2 | **module wrong** (item 1) | none (SH11 U) |
| D10 | the naga's XP and loot | no XP, emptied corpses | R1: XP (grey to a level 60 anyway) and their loot tables | **open** (DECISIONS 4) | SH7 (recorded) |
| D11 | the wave pacing | 20 s after the last wave, restarted at every evade of Shakes | R1: fixed 20 s steps from the accept | **open** (DECISIONS 3) | SH5 (the gaps recorded) |
| D12 | the accept of 660 and the walk | the line, IMMUNE_TO_NPC off, npc flags 0, the walk through Hammerfall and its fights | nothing: she stands, immune; 660 never completes | **rows wrong** (R1) | KI2, KI3, KI4 |
| D13 | 660's lines, Jorell, credit and end | eight lines and two emotes, Jorell's attack, 660 complete at point 34, gone for 60 s | nothing: 660 and 661 out of reach | **rows wrong** (R1) | KI7-KI12 |
| D14 | the fail of 660 | the lost check and her death fail 660; home, gone for 60 s | nothing | **rows wrong** (R1) | KI13, KI14 |
| D15 | her spells in a fight | Bear Form first 5-7 s then 25-30 s; Rejuvenation on herself below 80 % every 15-25 s | Bear Form first 1-3 s then 30-38 s; Rejuvenation on any friendly missing 800 hp within 40 yd | **rows wrong** (R1 rewrites the two rows, DECISIONS 5) | KI5 |
| D16 | Jorell's aggro on her | two lines (the C++ -1000951 and his EventAI's 895 / 896) | one line (his EventAI) | **module wrong** (item 3; R1 keeps one, DECISIONS 6) | KI8 (recorded) |
| D17 | the language of Kinelory's lines | 0 (`script_texts`) | 7, Common (`bt`) | **accepted** (One and every Alliance listener read Common; a Horde listener cannot take 660) | KI19 |
| D18 | the goggles emote | "%s hands one glowing goggles over ..." (`stx`) | "%s hands the glowing goggles over ..." (`bt` 889) | **module wrong** (item 8, the text row) | PH8 |
| D19 | the lost check's shape | every 5 s, out of combat, the group's online members | the map event's failure condition on the starter alone | **open** (DECISIONS 9) | PH15, SH14, KI17 |
| D20 | the escort joins any player's fight within 40 yd | `AssistPlayerInCombat` (CAN_ASSIST) | `CreatureEventAI` does not assist | **rows wrong** (R1: the escort's player only, DECISIONS 10) | none (PH14, SH12, KI16 U) |
| D21 | the rows on a C++ world | the module's AIs and hooks | R1's rows inert or ended at once (1.8) | **equal on both** by design | 1.8 |
| D22 | the module unloaded at run time | units already spawned keep the C++ AI | the rows from the next accept / respawn | **equal on both** by design | W3 |

### 1.8 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 2768 and 2610 ('' today, 'EventAI' after R1) and 2713 ('EventAI') | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); `.npc aiinfo` prints the class |
| Kinelory's spell list 27130 and EventAI 271302 (today, and as R1 rewrites them) | no | `npc_kineloryAI::UpdateEscortAI` never runs a spell list (the evade only sets it, `ScriptedEscortAI.cpp:206-207`) and no `CreatureEventAI` exists for her (KI5) |
| R1's `creature_ai_events` for 2768, 2610 and 2713 (waypoint informs, aggro) | no | no `CreatureEventAI` is made for them |
| R1's `creature_movement_template` 2768 and 2713 | no | the C++ escorts walk `script_waypoint`; both spawns have `movement_type` 0 (`cre:57`) |
| the naga 2595 / 2596, the surges 2776, Jorell 2733 | no change | their own rows run on both worlds; the C++ only summons and points them |
| R1's `quest_template.StartScript` 665, 667, 660 and their `quest_start_scripts` | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` whatever the hook returned (`Player.cpp:14985-15004`); R1's first step ends each script on the shared condition 230121 ("the C++ runs", SCRIPT_LOADED on the giver), as Loch Modan's and Searing Gorge's R1 |

Verdict: nothing doubles once R1 carries the gate.

## 2. Existing cards (read)

None touches the module. Searched `test-cases/` (this worktree) and the 492 trt flats `Claude outputs/karty/test/*.toml` for
Arathi, Refuge Pointe, Hammerfall, Stromgarde, Thoradin, Faldir, Witherbark, Drywhisker, Go'Shek, Phizzlethorpe, Draxlegauge,
Shakes, O'Breen, Daggerspine, Vengeful Surge, Kinelory, Quae, Jorell, and the ids 2768, 2776, 2610, 2595, 2596, 2713, 2712, 2733,
660, 665, 667 and the spawn guids 11348, 11311, 14653. The only hits are other things: "gone 11348" in the Zul'Gurub flats a25e5
and a25ed5 (an id of Zath, not Phizzlethorpe's guid); `timeout = 660` in a28*, ar09 and a30p6fw* (seconds); "raz:657-660" in
b292* (line numbers of Razorgore's script); "2596" in `Blackrock-Spire/bm_cards.py` (a wire number); 2707-2712 in
`Windhorn-Canyon/wh_cards.py` (line numbers). No green card of another zone names a unit of this module; `Hillsbrad-Foothills/`
does not touch Phin Odelic's 659.

Nothing to keep, rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (16): PH1, SH1, KI1 (the before-states, read as Setup premises); PH10, SH15, KI18 (the turn-ins, read by their cards as
  base data); PH17, SH8, KI15 (proven from the code); SH17 (the texts read in SH2-SH5); KI6 (a 10 % line, recorded); KI19 (the
  language, accepted); Q1, Q2, Q3, Q4 (base data).
- **U** (17):
  - W3: `module unload` is a console command.
  - PH12, SH13, KI14: the escort's death is a premise the cards defend against.
  - PH13: no card leaves a surge alive.
  - PH14, SH12, KI16: the hostiles go for the escort first; no fight of the lead's alone happens near it.
  - PH15, SH14, KI17: the leads play alone.
  - PH16: a logout is not a card step.
  - PH18: needs a fight at the accept (item 5).
  - SH7: XP is invisible at level 60; the loot window is recorded, not judged.
  - SH10: races SH9 out of combat; in combat it needs a 150 yd run during a fight (item 2).
  - SH11: needs a naga left alone for 60 s (item 1).
  - SH16: a 400 s wait (DECISIONS 8).
- **M without a card** (1): W1, a log read for the lab (6.12).

## 4. Party

- **One lead per card, alone** (`group = false`, no `companion`): **Orko** (`party = ["Orko"]`, the level 60 Horde lead) for
  the four Faldir's Cove cards, **One** (`party = ["One"]`, the level 60 Human Paladin, Alliance) for the two Kinelory cards
  (4.1). No card needs a second player, so trt's refusal of a second Horde character does not bite.
- `.god on` in each Setup.
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature`, `.go xyz` (the marked FALLBACKs), `.respawn` (a
  FALLBACK when a subject is gone from an earlier card), `.npc aiinfo`, `.npc info`, `.quest status`, `.gps`. The accepts, the
  follows, the fights, the run away, the walks back and the turn-ins are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac`) | For One (Alliance) | For Orko (Horde) |
|---|---|---|---|---|
| Phizzlethorpe 2768 | the escortee, gives 665 | 35, then 113 | friendly; gives 665 | friendly; gives 665 (races 0) |
| Shakes O'Breen 2610, Draxlegauge 2774 | 667's giver and ender; 665's ender | 390, 120 | friendly by reputation / neutral | the same |
| Vengeful Surge 2776, the naga 2595 / 2596 | the foes | 41, 74 | hostile, grey | hostile, grey |
| Kinelory 2713, Quae 2712 | the escortee and her partner, give and end 660 | 231, 123 | friendly; give 660 (races 589) | not friendly (Quae hostile); no quest |
| Jorell 2733, the Hammerfall units | the foes on her path | 83 | hostile, grey | friendly |

Lead faction:
- **Faldir's Cove (ah-sunken-treasure, ah-sunken-treasure-lost, ah-death-from-below, ah-death-from-below-lost): Orko alone.**
  The content is neutral: both quests are open to every race, the Blackwater Raiders are a neutral goblin crew friendly to both
  factions, the chain runs through Booty Bay. Orko is the default so the Faldir's Cove pair can run on a world at the same time as
  One's Kinelory pair (DECISIONS 1); One would play them the same.
- **Kinelory (ah-new-plague, ah-new-plague-lost): One alone.** 660 is Alliance only, Kinelory and Quae are Alliance (Quae hostile
  to the Horde), and the escort is a raid into the Horde's Hammerfall: a Horde lead could not take the quest and would be friendly
  to her foes.

## 5. Card plan (6 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| ah-sunken-treasure | `Sunken-Treasure` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Walk; Cave; Back; End; Turn-in | W2, PH2-PH9, PH10 | about 3 min |
| ah-sunken-treasure-lost | `Sunken-Treasure` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Back | W2, PH2, PH3, PH11 | about 1.5 min |
| ah-death-from-below | `Death-From-Below` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Wave 1; Wave 2; Wave 3; Credit; Turn-in | W2, SH2-SH6, SH15; SH7 recorded | about 3 min |
| ah-death-from-below-lost | `Death-From-Below` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Back | W2, SH2, SH9 | about 1.5 min |
| ah-new-plague | `Hints-of-a-New-Plague` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Bottom; Hammerfall; Jorell; Escape; Finish; Gone; Turn-in | W2, KI2-KI5, KI7-KI12, KI18; KI6 recorded | about 5-6 min (the fights, lab point 6) |
| ah-new-plague-lost | `Hints-of-a-New-Plague` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Back; Return | W2, KI2, KI3, KI12, KI13 | about 2.5 min |

One card per subject for both modes: no `-cpp` twin. Each Setup tells the modes apart by W2 (`.npc aiinfo` on the card's
subject), asserted as a premise and recorded against the run's world. The checks the rows do not meet today carry a per-world
`expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is green). Module defects of 8.2 are recorded, not
expect-failed: Jorell's double line (KI8) and the naga's loot (SH7) are recorded; no judged check rests on an item.

Expected:
- ah-sunken-treasure: green on C++. **Red on rows** today at Accept (PH2: no line, "Faction: 35."; PH3: no move),
  expect-failed on i3 / w1 by R1; Walk to End cannot_judge by their premise (Phizzlethorpe walking); the Turn-in by its premise
  (665 complete). Green after R1.
- ah-sunken-treasure-lost: green on C++. **Red on rows** today at Accept, expect-failed by R1; Away and Back cannot_judge by
  their premise. Green after R1.
- ah-death-from-below: green on C++. **Red on rows** today at Accept (SH2: no yell, "npcFlags: 2."), expect-failed by R1;
  Wave 1 to the Turn-in cannot_judge by their premise (no wave). Green after R1.
- ah-death-from-below-lost: green on C++. Red on rows at Accept (expect_fail R1); the rest cannot_judge. Green after R1.
- ah-new-plague: green on C++ (if she survives Hammerfall, lab point 6). **Red on rows** today at Accept (KI2, KI3), expect-failed
  by R1; the rest cannot_judge by their premise (Kinelory walking). Green after R1.
- ah-new-plague-lost: green on C++. Red on rows at Accept (expect_fail R1); the rest cannot_judge. Green after R1.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 0 is per world, so the runs share
nothing. **Within one world:** the two Sunken Treasure cards share Phizzlethorpe, the two Death From Below cards share Shakes and
the two Plague cards share Kinelory. Order per pair: the lost card first (Phizzlethorpe is back at once; Shakes is gone 400 s, so
ah-death-from-below's Setup brings him back by `.respawn`, a FALLBACK; Kinelory is back after 60 s, read by its Return step).
The Faldir's Cove pairs share Orko and run one after the other (Phizzlethorpe and Shakes are 61 yd apart: Shakes's waves come
within 30 yd of Phizzlethorpe's first points, so never both events at once); the Plague pair on One runs beside them (Kinelory's
camp is 1100 yd away). **No cut into sub-cards:** an escort cannot start at a later point, and Shakes's waves are one 80-120 s
sequence; each lost check is cut out into its own short card.

### 5.1 Card spec

Build them with a generator `test-cases/Arathi-Highlands/ah_cards.py` that copies the helpers of `test-cases/Loch-Modan/lm_cards.py`
as they stand (`trtwatch` for the monster-say record, `trtaccept`, the quest log read, `trtkm` (the follow with the assist),
`status_read`, `npc_info`, `aiinfo_read`, `unit_premise`, the marks and the clock `until`s, the escortee-alive premise renamed
per card) and the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a
plain wait).

Each card's `[card]`:
- `dungeon = "Arathi Highlands"`, `family = "ah"`, `suites = ["Arathi Highlands"]`, `covers =
  ["modules/mod-zone-arathi-highlands/"]`;
- `depends` = `core:modules/mod-zone-arathi-highlands/`, the rows update `rows:<stamp of ah-rows>` (once R1 has its dated
  update), and `trt:crates/trt/`;
- `[setup]`: the Sunken Treasure cards `quests_absent = [665]`; the Death From Below cards `quests_rewarded = [665, 666, 668, 669,
  670]`, `quests_absent = [667]`; the Plague cards `quests_rewarded = [659, 658, 657]`, `quests_absent = [660]`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on i3 /
  w1), the recorded module defects and the lead faction line (`Lead faction: Orko (Horde): neutral Blackwater Raiders content,
  665 and 667 open to every race` for the Faldir's Cove cards; `Lead faction: One (Alliance): 660 is Alliance only; Kinelory and
  Quae are Alliance, her foes are Hammerfall's Horde` for the Plague cards);
- `trash`: the Faldir's Cove cards `trash = "none"` with the reason (nothing hostile within 30 yd of either subject or of
  Phizzlethorpe's path; the foes are the event's own summons); the Plague cards `trash = "played"` with the reason (the Hammerfall
  units are the quest's content and attack Kinelory on her path; One fights them, DECISIONS 7).

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature` (Phizzlethorpe 11348, Shakes 11311
  or Kinelory 14653), wait 8 s; `TargetByName` (a frame late, then re-read); premises: the subject alive (else `.respawn` once
  as a FALLBACK, recorded, and wait 3 s), within 25 yd, not in combat; `.npc info` and `.npc aiinfo` (W2); `ClearTarget()`; `.gm
  off`, then **2 s before any `seen` / `gone` check** (lesson (a): a GM is sent things a player is not, `GameObject.cpp:1278-1284`,
  and they leave the client only at the next visibility pass).
- **Server-side quest premises by `.quest status <id>`** with the lead selected (`TargetUnit('player')`): "Quest ID: N -
  [COMPLETE]", "[INCOMPLETE]" or "[FAILED]" (`Commands.cpp:4228-4280`); never `.quest complete` as a premise (lesson (b)). The
  quest log read is the player's view beside it.
- **benilla is the client** (lesson (c)): the dialog frames, quest titles, objective and speaker texts and the chat type of a
  monster line (say or yell) it shows are assumptions until a first run records them; every quote of a text says "benilla,
  unverified" until then (lab point 4).
- **A chat forbid needs a chat line in its window** (lesson (d)): every step with a chat forbid ends with `gps_probe` before its
  end mark, and every window closes on that end mark.
- **No `wait_for` on a line one mode may never produce** (lesson (e)): every escort line, the surges, the naga, the credits and
  the fails never come on a rows world today, so their steps use `until`s with clock FALLBACKs from the act's mark (narrowed from
  the first C++ run) and the later steps fall to cannot_judge by their premise.
- **Open ground** (lesson (f)): the hop spots are the subjects' own spots; Faldir's Cove has nothing hostile near the paths; the
  run-away spots (lab point 5) are chosen on open ground away from spawns, and the Plague one away from Hammerfall.
- **Rows timing** (lesson (g)): a rows spell list ticks every 1.25-1.35 s, so KI5's Bear Form window on a rows world (after R1)
  is one tick wider than the C++ 100 ms timers need: c+4..c+9, not c+4.5..c+7.5.
- **Keep the escort's path clear** (lesson (h)): an escort does not walk (and its waits do not run) while anything fights it; the
  lead assists at once (`trtkm`) and kills the surges, every naga and every Hammerfall attacker.
- **A melee hold before every fight loop** (`{ melee = true }`, the Loch Modan and Thunder Bluff reviews): `wait_for` cannot face.
- **Console**: `forbid_err` from Setup. No module error line is expected (all twenty texts exist).
- **Played where a player can**: the accepts and turn-ins by the dialogs, the follow by `FollowUnit`, the fights by `AssistUnit` +
  `AttackTarget()`, the run away and back by trt walk.
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors).

Per card:
- **ah-sunken-treasure** (Phizzlethorpe 11348). Lead faction: Orko (Horde), because 665 is open to every race and the Blackwater
  Raiders are neutral (DECISIONS 1).
  - Setup: `.gm on`, `.god on`, `.go creature 11348`, wait 8 s; `TargetByName('Professor Phizzlethorpe')`: premises alive and
    within 10 yd, `.npc info` "Faction: 35." and "npcFlags: 2." (PH1); `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, 2 s.
  - Accept: Orko opens his dialog and accepts 665 (`trtaccept`), mark acc. Checks: -1000264 in acc..acc+2 (PH2); `.npc info` at
    acc+1 with him selected "Faction: 113." and "npcFlags: 0." (PH2); his first wire move in acc+1..acc+6 (PH3, the premise of
    every later step).
  - Walk (premise: Phizzlethorpe moving): `FollowUnit('Professor Phizzlethorpe')` with `trtkm(true)`, the melee hold first.
    Checks: -1000265 in acc+18..acc+25, -1000266 in acc+20..acc+27, -1000267 in acc+40..acc+48 (PH4). Forbid "665 failed" for
    the step; `gps_probe` before the end mark.
  - Cave: an `until` on the unit scan for "Vengeful Surge" (or acc+60), mark s. Checks: two wire `seen 2776` in s-1..s+2 (PH5);
    two surges' `target 2776 -> 2768` in s..s+4, one per surge (PH5); -1000268 in s..s+4 (PH6). Orko kills both (`trtkm`), mark
    k at the second death; Phizzlethorpe alive at k (premise). Checks: -1000269 in k+2..k+25, mark p10; -1000270 in
    p10+9..p10+12, mark p11 (PH7).
  - Back: Orko follows (he runs now). Checks: -1000271 in p11+12..p11+25, mark p19 (PH8); the quest log's 665 complete in
    p19+5..p19+9, mark h; -1000272 and -1000273 in h-1..h+2; `.quest status 665` "[COMPLETE] - Rewarded: No" at h+2 (PH8).
  - End: checks trt.log `follow: the followee is gone` in h..h+5 and the next by-name pick of him within 8 s of it; `TargetByName`
    and `.npc info` at h+6 "Faction: 35." and "npcFlags: 2." (PH9). His last wire position before the despawn recorded (the core note in 8.2).
  - Turn-in: Orko opens Draxlegauge's dialog and turns 665 in, mark r. Checks: `.quest status 665` "Rewarded: Yes" at r+2 (PH10).
    Cleanup (not judged): none (666 not taken).
- **ah-sunken-treasure-lost** (Phizzlethorpe 11348). Lead faction: Orko (Horde), the same reason.
  - Setup and Accept: as ah-sunken-treasure's (PH2, PH3; mark acc).
  - Away (premise: Phizzlethorpe moving): at acc+3 Orko runs (trt walk, run mode) north along the beach past Shakes to a spot
    about 120 yd from Phizzlethorpe's path (candidate -2095 -1975, the z from the map; lab point 5; `.go xyz` to it as the
    FALLBACK if the walk fails), mark l at arrival. Checks: the quest log's 665 failed in l..l+15, mark f; `.quest status 665`
    "[FAILED]" at f+1 (PH11). Forbid "665 complete" and wire `seen 2776` for the step; `gps_probe` before the end mark.
  - Back: Orko walks back to Draxlegauge (trt walk; `.go xyz` FALLBACK), mark b within 10 yd of Phizzlethorpe's spawn. Checks:
    `TargetByName('Professor Phizzlethorpe')` found at b+1; `.npc info` "Faction: 35." and "npcFlags: 2."; `.gps` with him
    selected within 3 yd of (-2066.46, -2085.97) (PH11: home and back at once). Cleanup (not judged): Orko abandons the failed 665.
- **ah-death-from-below** (Shakes 11311). Lead faction: Orko (Horde), because 667 is open to every race and the Blackwater Raiders
  are neutral.
  - Setup: `.gm on`, `.god on`, `.go creature 11311`, wait 8 s; `TargetByName('Shakes O''Breen')`: premises alive (else
    `.respawn`, the FALLBACK after the lost card) and within 10 yd, `.npc info` "Faction: 390." and "npcFlags: 2." (SH1); `.npc
    aiinfo` (W2); `ClearTarget()`; `.gm off`, 2 s. Orko stands 3 yd north-west of Shakes, facing the naga's side.
  - Accept: Orko accepts 667 (`trtaccept`), mark acc. Checks: the yell in acc..acc+2, its chat type recorded (SH2); `.npc info`
    at acc+1 "npcFlags: 0." (SH2); `.npc aiinfo` at acc+2 recorded (its "State=0x5" is the C++ escort's own, none on rows); no wire move of 2610 in acc..acc+18 (SH3).
  - Wave 1: an `until` on the unit scan for "Daggerspine Raider" (or acc+30), mark w1. Checks: wire `seen 2595` twice and `seen
    2596` once in w1-1..w1+2, and w1 in acc+18..acc+25 (SH4); the naga yell in w1..w1+2 (SH4); `attack start by 2595 on ` in
    w1+5..w1+20, the target recorded (SH4). Orko kills the three as they come (`AssistUnit('Shakes O''Breen')` +
    `AttackTarget()`, the melee hold first); Shakes alive (premise); every naga death on the wire recorded.
  - Wave 2: an `until` on two new `seen 2595` (or w1+50), mark w2. Checks: w2 in w1+19..w1+45 (SH5). Orko kills both.
  - Wave 3: the same, mark w3. Checks: `seen 2595` twice and `seen 2596` once in w3-1..w3+2, w3 in w2+19..w2+45; Shakes's say "If
    we can just hold them now, ..." in w3..w3+2 (SH5). The gaps and Shakes's combat ends recorded (D11). Orko kills the three,
    mark d at the eighth naga death; one naga corpse's loot window recorded (SH7).
  - Credit: checks the quest log's 667 complete in d..d+22 (the check first runs when the 20 s wave timer ends after wave 3 or after Shakes's last evade, `ah:171-181`, `ah:276-291`), mark h; `.quest status 667` "[COMPLETE] - Rewarded: No" at h+1;
    `.npc info` "npcFlags: 2." at h+2 (SH6), `.npc aiinfo` recorded ("State=0x0" on C++); `gps_probe` before the end mark.
  - Turn-in: Orko turns 667 in at Shakes, mark r. Checks: `.quest status 667` "Rewarded: Yes" at r+2 (SH15).
- **ah-death-from-below-lost** (Shakes 11311). Lead faction: Orko (Horde), the same reason.
  - Setup and Accept: as ah-death-from-below's (SH2; mark acc).
  - Away: at acc+2 Orko runs (trt walk, run mode) inland to a spot 110-140 yd from Shakes (inside his own 150 yd check, so only
    the base check can end it; candidate -2005 -1955, the z from the map; lab point 5; `.go xyz` FALLBACK), mark l at arrival.
    Checks: the quest log's 667 failed in l..l+15, mark f; `.quest status 667` "[FAILED]" at f+1 (SH9). Forbid "667 complete";
    wave 1's `seen 2595` recorded (it may come before the fail); `gps_probe` before the end mark.
  - Back: Orko walks back (trt walk; `.go xyz` FALLBACK), mark b within 20 yd of Shakes's spot. Checks: forbid wire `seen 2610`
    in b..b+10 (SH9: gone for 400 s). Cleanup (not judged): Orko abandons the failed 667. The next card's Setup brings Shakes back
    by `.respawn`.
- **ah-new-plague** (Kinelory 14653). Lead faction: One (Alliance), because 660 is Alliance only and Kinelory and Quae are
  Alliance; her foes are Hammerfall's Horde.
  - Setup: `.gm on`, `.god on`, `.go creature 14653`, wait 8 s; `TargetByName('Kinelory')`: premises alive and within 10 yd,
    `.npc info` "Faction: 231." and "npcFlags: 2." (KI1), "Unit Flags:" recorded; `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`,
    2 s.
  - Accept: One accepts 660 (`trtaccept`), mark acc. Checks: -1000948 in acc..acc+2 (KI2); `.npc info` at acc+1 "npcFlags: 0.",
    "Unit Flags:" recorded (KI2); her first wire move in acc+1..acc+6 (KI3, the premise of every later step).
  - Bottom (premise: Kinelory moving): `FollowUnit('Kinelory')` with `trtkm(true)`, the melee hold first. Checks: -1000949 in
    acc+50..acc+120, mark p9 (KI7). Forbid "660 failed" for this and every later step; Kinelory alive at every quest log read
    (every 5 s; premise of the later steps).
  - Hammerfall: One follows and fights every attacker (`trtkm`). Recorded: every wire `attack start by <entry> on ` against her
    and against One, each fight's end and her next move (KI4), the count of -1000950 (KI6). Checks: her first wire cast of 4948
    in c+4..c+9 after her first `attack start` mark c (KI5); every 3627 cast and its target recorded (KI5).
  - Jorell: an `until` on wire `attack start by 2733 on ` (or p9+120), mark j. Checks: the target recorded (Kinelory expected,
    KI8); Jorell's lines in j..j+2 recorded (KI8, two on C++, one on rows). One kills Jorell.
  - Escape: an `until` on -1000952 (or j+40), mark r16. Checks: -1000953 within 2 s of r16; -1000954 in r16+2..r16+6, mark r17;
    -1000955 in r17+4..r17+8 (KI9). One follows her run (`trtkm`).
  - Finish: an `until` on -1000956 (or r16+150), mark q. Checks: q in r16+40..r16+150; -1000957 in q..q+1 (KI10); the quest log's
    660 complete in q+4..q+9, mark h; `.quest status 660` "[COMPLETE] - Rewarded: No" at h+1 (KI11).
  - Gone: checks wire `gone 2713` in h..h+3 (KI12); `gps_probe` before the end mark.
  - Turn-in: One turns 660 in at Quae, mark r. Checks: `.quest status 660` "Rewarded: Yes" at r+2 (KI18).
- **ah-new-plague-lost** (Kinelory 14653). Lead faction: One (Alliance), the same reason.
  - Setup and Accept: as ah-new-plague's (KI2, KI3; mark acc).
  - Away (premise: Kinelory moving): at acc+3 One runs (trt walk, run mode) north-east from her camp, away from Hammerfall, to a
    spot about 120 yd from her (candidate -1380 -2925, the z from the map; lab point 5; `.go xyz` FALLBACK), mark l at arrival.
    Checks: the quest log's 660 failed in l..l+15, mark f; `.quest status 660` "[FAILED]" at f+1 (KI13). Forbid "660 complete";
    `gps_probe` before the end mark.
  - Back: One walks back to Quae (trt walk; `.go xyz` FALLBACK), mark b within 10 yd of Kinelory's spawn. Checks: forbid wire
    `seen 2713` in b..b+5 (KI13: gone).
  - Return: an `until` on wire `seen 2713` (or f+80). Checks: `seen 2713` in f+55..f+75 (KI12: back after 60 s);
    `TargetByName('Kinelory')`, `.npc info` "npcFlags: 2." and "Unit Flags:" recorded (4608 expected, KI12). Cleanup (not
    judged): One abandons the failed 660.

## 6. Open checks (the lab, read-only)

Twelve points (eleven SELECT groups and one log read). Answer per world in the port notes,
then a section 9.x here. Points 1, 2, 3, 5 and 6 decide whether a world can run the cards.

1. The templates as each world has them (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_min`, `faction`, `npc_flags`, `unit_flags`, `speed_walk`, `speed_run`, `spell_list_id`, `loot_id`, `ai_name`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (2768, 2776, 2610, 2595, 2596, 2713, 2712, 2733, 2774);
   ```
   Expected: as `w0510` (sources list): 2768 faction 35, `npc_flags` 2, '', 1048578, 'npc_professor_phizzlethorpe'; 2610 faction
   390, '', 1048578, 'npc_shakes_o_breen'; 2713 faction 231, `unit_flags` 4608, spell list 27130, 'EventAI', 1572864,
   'npc_kinelory'; 2776 faction 41; 2595 / 2596 faction 74, 'EventAI'.
2. The spawns (1.2, PH9, SH16, KI12):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (2768, 2610, 2713, 2712, 2733, 2774, 2776);
   SELECT * FROM `creature_addon` WHERE `guid` IN (11348, 11311, 14653, 14650, 12006);
   SELECT COUNT(*) FROM `creature` WHERE `map` = 0 AND `id` IN (2595, 2596) AND SQRT(POW(`position_x` + 2086.35, 2) + POW(`position_y` + 2028.79, 2)) < 200;
   ```
   Expected: as `cre:57`: 11348 and 11311 respawn 400, 14653 60, 14650 30, 12006 400; all `movement_type` 0; no 2776 spawn; no
   addon rows; no naga within 200 yd of Shakes (0).
3. The C++ paths (PH3-PH9, SH3, KI3-KI12):
   ```sql
   SELECT `entry`, COUNT(*), MIN(`pointid`), MAX(`pointid`), SUM(`waittime`) FROM `script_waypoint` WHERE `entry` IN (2768, 2610, 2713) GROUP BY `entry`;
   SELECT `entry`, `pointid`, `location_x`, `location_y`, `location_z`, `waittime` FROM `script_waypoint` WHERE `entry` IN (2768, 2713) AND `waittime` > 0;
   SELECT * FROM `script_escort_data` WHERE `creature_id` IN (2768, 2610, 2713);
   SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` IN (2768, 2610, 2713);
   ```
   Expected: 2768 21 points 0-20, 56000 ms; 2610 one point; 2713 35 points 0-34, 20000 ms; the waits as `swp`; no escort data
   row; no movement template (0).
4. The texts (PH2-PH9, SH2-SH5, KI2-KI10, D17, D18):
   ```sql
   SELECT `entry`, `content_default`, `type`, `language`, `emote` FROM `script_texts` WHERE `entry` BETWEEN -1000273 AND -1000264 OR `entry` BETWEEN -1000957 AND -1000948;
   SELECT `entry`, `male_text`, `female_text`, `chat_type`, `language_id` FROM `broadcast_text` WHERE `entry` IN (816, 817, 818, 819, 821, 822, 845, 846, 847, 848, 849, 850, 851, 854, 859, 863, 889, 890, 891, 892, 895, 896, 897, 6372);
   ```
   Expected: twenty `script_texts` rows as `stx` (four emotes, language 0); the `bt` rows as `bt:49` (Kinelory's and Jorell's in
   language 7).
5. The quests (Q1-Q4, the Setups):
   ```sql
   SELECT `entry`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `PrevQuestId`, `NextQuestInChain`, `QuestFlags`, `SpecialFlags`, `StartScript`, `CompleteScript`, `RequiredCondition` FROM `quest_template` WHERE `entry` BETWEEN 657 AND 670;
   SELECT * FROM `creature_questrelation` WHERE `quest` IN (657, 658, 659, 660, 661, 665, 666, 667, 668, 669, 670);
   SELECT * FROM `creature_involvedrelation` WHERE `quest` IN (657, 658, 659, 660, 661, 665, 666, 667, 668, 669, 670);
   ```
   Expected: as `w0507` / `w0516` (660 prev 657, 667 prev 670; 660, 665, 667 special 2, start script 0); the relations as `rel`.
6. R1's ids free on each world (8.2):
   ```sql
   SELECT 'qss', COUNT(*) FROM `quest_start_scripts` WHERE `id` IN (660, 665, 667)
   UNION ALL SELECT 'qes', COUNT(*) FROM `quest_end_scripts` WHERE `id` IN (660, 665, 667)
   UNION ALL SELECT 'gs', COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 4500001 AND 4500099
   UNION ALL SELECT 'cond', COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 4500001 AND 4500099
   UNION ALL SELECT 'aie', COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 4500001 AND 4500099
   UNION ALL SELECT 'ais', COUNT(*) FROM `creature_ai_scripts` WHERE `id` BETWEEN 4500001 AND 4500099;
   SELECT * FROM `conditions` WHERE `condition_entry` IN (230121, 230126, 230130, 999);
   ```
   Expected: all 0; the four shared conditions present (SCRIPT_LOADED reversed, beyond 100 yd, dead, not in combat).
7. The units' own rows (KI5, KI8, SH8, PH5):
   ```sql
   SELECT * FROM `creature_ai_events` WHERE `creature_id` IN (2595, 2596, 2713, 2733, 2768, 2610, 2776);
   SELECT * FROM `creature_spells` WHERE `entry` IN (25950, 25960, 27130, 27760);
   ```
   Expected: as `aie` / `csp` (259502, 259601, 259602, 271302, 273301; nothing for 2768, 2610, 2776).
8. The factions (4.1, KI4):
   ```sql
   SELECT * FROM `faction_template` WHERE `id` IN (35, 41, 74, 83, 113, 120, 123, 231, 390);
   ```
   Expected: as `fac:51`.
9. Kinelory's path through Hammerfall (KI4, lab point 6):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `wander_distance`, `movement_type` FROM `creature` WHERE `map` = 0 AND `position_x` BETWEEN -1620 AND -1395 AND `position_y` BETWEEN -3110 AND -2955 AND `id` NOT IN (2712, 2713);
   ```
   Expected: about twenty faction 83 units (2618, 2619, 2714, 2721, Jorell 2733), the grunts and peons wandering.
10. Faldir's Cove around the paths (1.2, lesson (f)):
    ```sql
    SELECT `guid`, `id`, `position_x`, `position_y`, `position_z` FROM `creature` WHERE `map` = 0 AND `position_x` BETWEEN -2180 AND -1990 AND `position_y` BETWEEN -2170 AND -1940;
    ```
    Expected: the cove's crew (2766, 2767, 2769, 2774, 2636, 2768, 2610) and toads; nothing hostile.
11. The core under each world: whether the world's build contains the core commit "npc_escortAI::ResetEscort teleports the
    escort to its respawn Z" (04b0c6e94; on fork/1181dev, not on tc/cards-new-way): `git merge-base --is-ancestor` against the
    world's build commit. Recorded only (8.2 core note).
12. The world log at start: on a C++ world ldr:21's "registered from the module" line; on a rows world (`Enable = 0`) ldr:17's
    "disabled" line, no "registered" line; on both, no ERROR naming `quest_start_scripts` 660 / 665 / 667 (before R1, none
    exist; after R1, the ids are the quests' own). W1.

## 7. Notes for the first runs, lab questions

1. Phizzlethorpe's timing: his walk speed on the wire, acc to points 4, 8 and 9 (about 14, 37, 47 s), the cave fight's length
   and k to point 10 (the rest of the 20 s wait after he returns); narrow the FALLBACK windows and set the card's timeout (about
   240 s).
2. The surges: their spots and first target (Phizzlethorpe expected), their spell 14907 on Orko, the kill time with god mode on.
3. Shakes's waves: the naga's way from the summon spots (9-12 yd above the beach) to the target with pathfinding, the arrival
   time (about 10-15 s), whether Shakes enters combat at each arrival (the evade restarts the 20 s: the gaps w2-w1, w3-w2), the
   kill time per wave; whether any naga flees out of reach (the flee row at 15 %: then SH11 would stall the credit; Orko finishes
   a fleeing naga).
4. The monster-say record: the texts as the leads hear them, the speakers, the chat type of Shakes's two yells and the naga's
   (yell on C++; after R1 per the TALK's chat type); Kinelory's lines in Common on rows after R1. Set the quotes from the first
   runs and drop "unverified".
5. The run-away spots: whether -2095 -1975 (the Sunken Treasure lost card) and -2005 -1955 (the Death From Below one) are on
   foot, open ground, more than 100 yd and (for Shakes) less than 150 yd from the escort when the lead gets there; whether -1380
   -2925 is open ground away from Hammerfall and 100 yd past Kinelory; the delay from arrival to the fail (the 5 s check).
6. Kinelory in Hammerfall: which units attack her and One (the grunts' and peons' wander positions), how long each fight holds
   her (lesson (h)), whether she survives with One's help (1436 hp; her heals); the card's timeout (about 360 s). If she dies on a
   C++ run, DECISIONS 7's alternative.
7. Jorell: whether he attacks Kinelory or One first (the C++ line -1000951 needs her as his first target), how many of his lines
   come on each world.
8. `.npc aiinfo`'s class strings per world (namespace `mod_zone_arathi_highlands`, MSVC `struct ` prefix) and the EscortAI lines
   ("State=0x5" for Shakes after the accept, "State=0x0" after the credit, his "Player" guid kept); the exact "Unit Flags:" values
   of Kinelory before, during and after (4608, 4096, 4608).
9. The console: no module error expected; any "EscortAI attempt to Start ..." line means a refused accept (PH18).
10. The failed escort's last wire position before `gone`: on a world built before the core fix of 8.2's core note, the escort
    is teleported to its spawn x, y with z equal to its spawn x (about -2066, -2086 or -1427) just before it disappears; record it
    in the lost cards (recorded only, not judged).
11. The respawns, if anyone waits: Shakes about 400 s after a fail; Phizzlethorpe at once; Kinelory 60 s with IMMUNE_TO_NPC.
12. The naga corpse's loot window on C++ (empty expected) and, after R1, on rows (D10).

## 8. Coverage check (Opus, 2026-11-14)

Independent inventory of the module (3 names, 6 hooks, 481 + 22 lines of C++, the README and the conf) against the world rows on
fork/1181dev ad8d142a7 and the escort base.

### 8.1 Every row to its card

Read by a card: W2 (all); PH2, PH3 (both Sunken Treasure cards); PH4, PH5, PH6, PH7, PH8, PH9, PH10 (ah-sunken-treasure); PH11
(ah-sunken-treasure-lost); SH2 (both Death From Below cards); SH3, SH4, SH5, SH6, SH15 (ah-death-from-below); SH9
(ah-death-from-below-lost); KI2, KI3, KI12 (both Plague cards); KI4, KI5, KI7, KI8, KI9, KI10, KI11, KI18 (ah-new-plague); KI13
(ah-new-plague-lost).

Recorded only: SH7 (ah-death-from-below), KI6 (ah-new-plague).

No card: M: W1 (log read, 6.12); E: PH1, SH1, KI1 (premises), PH17, SH8, SH17, KI15, KI19, Q1, Q2, Q3, Q4; U: W3, PH12, PH13,
PH14, PH15, PH16, PH18, SH10, SH11, SH12, SH13, SH14, SH16, KI14, KI16, KI17.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/ah-module`). None breaks a quest for a player who plays it
through; item 1 can leave 667 stuck, item 2 leaves it held with no event. The rest are notes or clean-ups that need a decision
before any change.

1. **Medium.** `ah:246-250`, `ah:285-291`: the naga count goes down only in `SummonedCreatureJustDied`. A naga that leaves alive
   (60 s alive out of combat, `TemporarySummon.cpp:124-145`; after a flee at 15 %, a lost path or an evade) is unsummoned, which
   calls `SummonedCreatureDespawn` (`TemporarySummon.cpp:245-277`), not overridden here. After wave 3 the 1 s recheck then never
   sees 0 and the event never ends: no credit, the escort stays on until the player is lost (SH9 fails 667). Fix: override
   `SummonedCreatureDespawn` to count off a naga that did not die, or count living summons at each recheck.
2. **Low.** `ah:265-274`, `ah:224-228`: his own 3 s check (no escort player on the map, or beyond 150 yd, in or out of combat)
   calls `FinishEvent(false)`, which is only `DisappearAndDie()` (no AI `JustDied`, `Creature.cpp:3435-3449`): 667 is not failed.
   The player holds an event quest that cannot start again (the event starts only at the accept) until he abandons it. Out of
   combat it races the base 100 yd check (SH9), which does fail the quest. Fix: fail the quest (`JustDied` or
   `GroupEventFailHappens`) before the despawn, or drop the own check and keep the base one.
3. **Low.** `ah:403-407`: when Jorell is her aggressor, the C++ makes him say -1000951 while his own EventAI 273301 says 895 or 896
   at the same aggro: two aggro lines from Jorell at once on C++, one on rows. Fix: drop the C++ branch (his EventAI has the
   line; 896 is the same text with `$r`), or drop the EventAI row.
4. **Trivial.** Shakes: `FinishEvent(true)` removes the escort state but never calls `Stop()` (`ah:229-230`), so the player's
   escorting guid and the AI's player guid stay set; `QuestAccept` yells even when `Start` refuses (`ah:305-307`); `SetOrientation`
   (`ah:308`) changes the server's facing without a move packet. Fix: `Stop()` on success; yell after a successful `Start`;
   `SetFacingTo`.
5. **Trivial.** `ah:119-124`: Phizzlethorpe's accept sets faction 113 and says -1000264 before `Start`, which refuses in combat or
   while escorting (`ScriptedEscortAI.cpp:470-480`): then he stands on faction 113 until his respawn and the player holds 665 with
   no escort. Fix: `Start` first, then the faction and the line if it took.
6. **Trivial.** `ah:145-147`: Shakes's and the naga's lines are hard-coded English (`MonsterYell` / `MonsterSay`): not
   localised, while `bt` 6372, 854 and 863 hold the same texts. Fix: say them by their broadcast texts.
7. **Trivial.** `ah:411-436`: Kinelory's `UpdateEscortAI` replaces the base without calling it: the base's "nearby hostiles attack
   a passive escort" step and her spell list 27130 never run. No visible effect (the Hammerfall units attack her by sight). Fix:
   call the base, or a comment.
8. **Trivial (data).** `stx` -1000272 "%s hands one glowing goggles over to Doctor Draxlegauge." reads "one" for "the" (`bt` 889
   has "the"). Fix: the text row.
9. **Doc.** `ah:17-26`: the SDComment ("Quest support: 665") and the ContentData (Phizzlethorpe only) miss Shakes (667) and
   Kinelory (660). Fix: rewrite the header.
10. **Doc.** `readme`: "the core gives the creatures their `ai_name`". Phizzlethorpe and Shakes have `ai_name` '' and Kinelory
    'EventAI' (immune to NPCs), and nothing starts any of the three quests' scripts, so an unloaded module leaves 665, 667 and 660
    impossible. Fix: say so, and name R1 once it exists.

A core note (not counted, not this module's): the escort base's `ResetEscort` (`ScriptedEscortAI.cpp:343`) teleports a failed
escort home before it disappears. On fork/1181dev it reads `NearTeleportTo(fRetX, fRetY, fRetZ, o)`, fixed by core commit
04b0c6e94 ("npc_escortAI::ResetEscort teleports the escort to its respawn Z, not to Z = X"); on tc/cards-new-way (this worktree's
base, which does not contain the commit) and on any world built before that commit, `:343` reads `NearTeleportTo(fRetX, fRetY, fRetX,
o)`: z = x, so about -2066 (Phizzlethorpe), -2086 (Shakes) or -1427 (Kinelory). All three escorts reach it: Phizzlethorpe and
Kinelory by the lost check, Shakes by the lost check too. `DisappearAndDie` follows at once and `RemoveCorpse` puts the unit back
at its spawn (`Creature.cpp:3435-3449`, `:483-484`), and Phizzlethorpe's instant respawn shows him there, so a player sees no
effect; the wire may log the bad move before `gone` (lab point 10). Not planned around. `ScriptedEscortAI.cpp:574` still reads
`GetPosition(fPosX, fPosY, fPosY)` (only the error branch for a combat start more than 1000 yd away).

Rows defects: **1**, in one rows wip package `ah-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). The
ids: **4500001-4500099**, Arathi Highlands's block (the zone id 45 times 100000 plus n): no `\b4500[01][0-9]{2}\b` in `sql/`,
`modules/` or `src/` on fork/1181dev, and no range in any `test-cases/*/SHEET.md` on fork/tc/cards-new-way overlaps it (the nearest claimed ids are 4295067-4295069 below and
5008001 and up above). The map events **4500020** (Phizzlethorpe), **4500040** (Shakes) and **4500060** (Kinelory); the quest
start scripts **665**, **667** and **660** (no `quest_start_scripts` or `quest_end_scripts` row exists for any of them; only
670 has an end script); every id stays at or below 16777215 (`generic_scripts.id` / `condition_entry` are mediumint). One dated
update in `sql/database_updates/world/` (the next free stamp at build time), a copy in `sql/d6/arathi_highlands_as_rows.sql` and
its restore file (which also puts back Kinelory's two old rows); each id deleted before it is inserted, each statement guarded by
`WHERE EXISTS (... entry 2768 AND script_name = 'npc_professor_phizzlethorpe')` (or 2610 / 'npc_shakes_o_breen', 2713 /
'npc_kinelory'), the shared conditions by `INSERT IGNORE`. Described here in prose; the SQL is the wip step's. The models are
`sql/d6/loch_modan_as_rows.sql` and `sql/d6/searing_gorge_as_rows.sql` (escorts started by a quest accept, ids in one block).

- **R1 (high): none of the three quests has rows** (D1-D7, D12-D15, D20; D8, D9, D10, D11 per their decisions). The package:
  1. Phizzlethorpe 2768 and Shakes 2610 get `ai_name` 'EventAI' (Kinelory has it already; inert on a C++ world, 1.8).
  2. Shared conditions in the block: 4500001-4500003 = MAP_EVENT_ACTIVE 36 of 4500020 / 4500040 / 4500060; 4500004 = the lost
     check "the starter dead, or beyond 100 yd while the escort is out of combat" (an OR of 230130 and an AND of 230126 with 999,
     as Loch Modan's); 4500005 = the starter beyond 150 yd (Shakes's own check, DECISIONS 2); 4500006 = no living 2595 / 2596
     within 80 yd of Shakes (the credit).
  3. **665.** `StartScript` 665; its `quest_start_scripts` 665: end the script on 230121 ("the C++ runs"), while 4500020 already
     runs, and while Phizzlethorpe is in combat (`Start`'s refusals, before any change: item 5 fixed); SET_FACTION 22 113,
     restored at respawn; TALK 845 to the player; the npc flags to 0; START_MAP_EVENT 61 4500020 (no time limit, failure condition
     4500004 OR Phizzlethorpe dead, failure script 4500021); START_WAYPOINTS 60 on his own `creature_movement_template` (walk).
  4. `creature_movement_template` 2768: the 21 points of `swp` as points 1-21 with their waits (2000 at 5, 4000 at 6, 10000 /
     20000 / 10000 / 2000 at 9-12, 6000 at 20, 2000 at 21). The points' events (EventAI MOVEMENT_INFORM 29 under 4500001; the
     inform key is the point less one, a wip check): point 5 TALK 846; point 6 TALK 847; point 9 TALK 848 (emote); point 10 two
     TEMP_SUMMON_CREATURE 10 of 2776 at the C++ spots, timed-or-corpse despawn 600 s, each ATTACK_START 26 on him; point 11 TALK
     849; point 12 TALK 850 and SET_RUN 25 1; point 20 TALK 851; point 21 TALK 889 (emote), TALK 890, QUEST_EXPLORED 7 for 665
     with the group flag, END_MAP_EVENT 62 4500020 in success; after the 2 s wait the quest giver flag, DESPAWN_CREATURE 18 and the
     respawn at once (the C++ instant respawn; the command form a wip check). EMOTE 1 with each progress say (the `stx` rows'
     emote). An AGGRO event under 4500001: TALK 859 (no chance).
  5. The failure script 4500021: FAIL_QUEST 70 for 665 (the group's incomplete holders), the quest giver flag back, he disappears
     and is back at once (PH11).
  6. **667.** `StartScript` 667; its `quest_start_scripts` 667: end on 230121, while 4500040 runs, and while Shakes is in combat;
     TALK 6372 as a yell; the npc flags to 0; START_MAP_EVENT 61 4500040 (failure condition 4500004 OR 4500005 OR Shakes dead,
     failure script 4500041, success condition 4500006 checked only after wave 3, success script 4500045); then the waves by
     delays from the accept: 20 s wave 1 (TEMP_SUMMON_CREATURE of 2595 at spots 0 and 1 and 2596 at spot 2, timed-or-dead despawn
     60 s, each MOVE_TO 3 the target at run with pathfinding, then ATTACK_START on Shakes; the first raider TALK 854 as a yell),
     40 s wave 2 (two raiders), 60 s wave 3 (three; Shakes TALK 863), then the success check armed (DECISIONS 3 for the pacing).
  7. The success script 4500045: QUEST_EXPLORED 7 for 667 with the group flag; the quest giver flag back; END_MAP_EVENT. The
     failure script 4500041: FAIL_QUEST 70 for 667; he disappears (back after 400 s). Both per DECISIONS 2: every loss fails 667
     and a naga gone alive does not hold the credit (items 1 and 2 fixed in the rows).
  8. **660.** `StartScript` 660; its `quest_start_scripts` 660: end on 230121, while 4500060 runs, and while Kinelory is in combat;
     TALK 816; MODIFY_FLAGS 4 remove IMMUNE_TO_NPC; the npc flags to 0; START_MAP_EVENT 61 4500060 (failure condition 4500004 OR
     Kinelory dead, failure script 4500061); START_WAYPOINTS 60 on her own `creature_movement_template` (walk).
  9. `creature_movement_template` 2713: the 35 points of `swp` as points 1-35 (5000 at 10, 3000 / 5000 / 2000 at 17-19, 5000 at
     34). The points' events under 4500003: point 10 TALK 817; point 17 TALK 818 and TALK 819 (emote); point 18 TALK 821; point 19
     TALK 822, face the player, SET_RUN 1; point 34 TALK 892, TALK 891 (emote) at the nearest Quae within 10 yd, face her; point
     35 QUEST_EXPLORED 7 for 660 with the group flag, END_MAP_EVENT in success, the quest giver flag, DESPAWN_CREATURE (back after
     60 s); at her respawn IMMUNE_TO_NPC is back from the template (`unit_flags` 4608). An AGGRO event under 4500003 at 10 %:
     TALK 897. No Jorell line from her (DECISIONS 6).
  10. The failure script 4500061: FAIL_QUEST 70 for 660; she disappears (back after 60 s, immune from the template).
  11. Kinelory's spells (D15, DECISIONS 5): `creature_spells` 27130 to Bear Form first 5-7 s, repeat 25-30 s; `creature_ai_events`
     271302 to an in-combat HP event on herself (below 80 %, repeat 15-25 s) casting 3627 on herself.
  12. The assist (D20, DECISIONS 10): a repeating timer event on 2768, 2610 and 2713 under their map events, out of combat, every
     1 s: ASSIST_UNIT 72 with the escort's player as target (as Loch Modan's).
  13. Wip checks: the inform key; the 2 s wait after the last point before the despawn; the instant respawn's command form; the
     summons' move-then-attack against the command's options; that the success condition 4500006 is read only after wave 3; on
     i1, that the accepts never start 4500020 / 4500040 / 4500060.
  - Not copied: items 1-5 where they are defects (the rows write the fixed behaviour, DECISIONS 2), item 3's second Jorell line
    (DECISIONS 6), the naga's no-XP and emptied loot (no command; D10, DECISIONS 4), the group-wide "all lost" rule (D19).
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for Phizzlethorpe, Shakes and Kinelory; the six cards turn
  green with the same windows and their R1 `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | PH2 on no line or "Faction: 35." (rows today); PH3 / KI3 on no move; PH5 on fewer than two surges or idle ones; PH6-PH8 on a missing or late line; PH8 / SH6 / KI11 on the quest not complete; PH9 on no `gone` / `seen` or the wrong faction; PH11 / SH9 / KI13 on a quest not failed, or the escort not home / still there; SH2 on no yell or "npcFlags: 2."; SH3 on a move; SH4 / SH5 on a missing or late wave; KI2 on no line or "npcFlags: 2."; KI5 on no Bear Form in its window; KI8 on no attack by Jorell; KI9 / KI10 on a missing or late line; KI12 on no `gone` or no return after 60 s |
| 2. GM-set vs played | played: the accepts, the follows and their fights (the surges, every naga, Hammerfall, Jorell), the runs away, the walks back, the turn-ins, the abandons. GM-set: the hops, god mode, the `.respawn` FALLBACKs, the reads |
| 3. places a player cannot reach | none: the cove, the cave, the beach and Kinelory's valley and hill are open ground; the hops replace the ride |
| 4. which world | `.npc aiinfo` of the card's subject (W2) in each Setup |
| 5. shortcut kills | none: every foe dies to the lead's hits |
| 6. anchored windows | `acc`, `s`, `k`, `p10`, `p11`, `p19`, `h`, `r`, `l`, `f`, `b`, `w1`, `w2`, `w3`, `d`, `p9`, `c`, `j`, `r16`, `r17`, `q`, each set by the act and inside its step; FALLBACK clock windows only where a mode may stay silent (no `wait_for`) |
| 7. scaled | none (the full walks, the full waves and the full fights are played) |
| 8. what the card does not see | the E and U rows (section 3); the naga's XP; Jorell's second line (recorded); items 1, 2, 4, 5 |
| 9. console errors | `forbid_err` from Setup in every card; none expected |
| 10. staleness | `depends` = `core:modules/mod-zone-arathi-highlands/`, `rows:<stamp of ah-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, `.god on`, the W2 reads; the quests by their dialogs or `quests_rewarded`; no clear (DECISIONS 7) |
| 12. the lead's faction | Orko (Horde) at Faldir's Cove, neutral content (DECISIONS 1); One (Alliance) for 660, Alliance only (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead at Faldir's Cove (665, 667: neutral content).
   - Default: **Orko** alone for the four Faldir's Cove cards, so they run beside One's two Plague cards on one world.
   - Alternative: One for all six (one lead, the cards run one after another).
2. Shakes's stall and his fail-less despawn on rows (items 1 and 2, D8, D9).
   - Default: R1 writes the fixed behaviour (every loss fails 667; a naga gone alive does not hold the credit); the module fix on
     `fix/ah-module` follows, so both modes agree.
   - Alternative: copy both defects into the rows (the 150 yd despawn without a fail; the credit held by a naga that left).
3. The wave pacing on rows (D11).
   - Default: R1 sends the waves at fixed 20 s steps from the accept; the card's 19-45 s windows cover both modes; D11 becomes
     accepted after the first runs if the gaps stay inside them.
   - Alternative: R1 restarts the 20 s at each end of Shakes's fights (an EVADE event that re-arms the next wave), the C++ shape.
4. The naga's XP and loot on rows (D10).
   - Default: accept (a level 60 gets no XP from them; the loot recorded, not judged).
   - Alternative: two event-only copies of 2595 / 2596 in the block with no loot and no XP, summoned by R1 instead.
5. Kinelory's spells on rows (D15).
   - Default: R1 rewrites spell list 27130 and EventAI 271302 to the C++ timers (Bear Form 5-7 s then 25-30 s; Rejuvenation on
     herself below 80 % every 15-25 s).
   - Alternative: keep the rows' timers and the 800 hp friendly heal; D15 stays open and KI5 gets per-mode windows.
6. Jorell's double line (item 3, D16).
   - Default: R1 keeps his one EventAI line; the module fix drops the C++ branch.
   - Alternative: R1 adds the -1000951 line (a Kinelory-named text) at his aggro on her, for parity with today's C++.
7. The Hammerfall fights in ah-new-plague.
   - Default: played: One follows and kills every attacker; no clear (they are the quest's content).
   - Alternative: a GM clear of the path's Hammerfall units by `.aoedamage` from two hops before the accept, sparing Jorell (his
     attack is KI8's subject); only if a C++ run loses Kinelory there.
8. The respawns (SH16; Phizzlethorpe's at once and Kinelory's 60 s are read).
   - Default: Shakes's 400 s not read (U row); the next card's Setup uses `.respawn` as a FALLBACK.
   - Alternative: a Back step of about 7 min in ah-death-from-below-lost (Shakes back, "npcFlags: 2.").
9. The lost check's shape on rows (D19).
   - Default: the map event's failure condition on the starter alone, out of combat by condition 999, as Loch Modan and Searing
     Gorge; the group case is a U row, D19 open with no card.
   - Alternative: a new core condition "every online group member of the starter dead or beyond N yd" (shared with the other
     escort zones).
10. The rows' assist breadth (D20).
    - Default: R1 assists only the escort's player (as Loch Modan); recorded in R1's header.
    - Alternative: no assist row (D20 open).
11. Module defects 3-10.
    - Default: notes, except the doc items 9 and 10, the text row of item 8 and item 6 (the broadcast texts), which ride with
      items 1 and 2's fix.
    - Alternative: fix items 3-7 too and copy each fix to the rows in the same package.

## Counts

61 mechanic rows: M 28, E 16, U 17. 27 of the 28 M are read by a card (W2 in every Setup); W1 has none (a log read). PH10, SH15
and KI18 (E) are read too; SH7 (U) and KI6 (E) are recorded.

| Class | Rows |
|---|---|
| M (28) | W1, W2, PH2, PH3, PH4, PH5, PH6, PH7, PH8, PH9, PH11, SH2, SH3, SH4, SH5, SH6, SH9, KI2, KI3, KI4, KI5, KI7, KI8, KI9, KI10, KI11, KI12, KI13 |
| E (16) | PH1, PH10, PH17, SH1, SH8, SH15, SH17, KI1, KI6, KI15, KI18, KI19, Q1, Q2, Q3, Q4 |
| U (17) | W3, PH12, PH13, PH14, PH15, PH16, PH18, SH7, SH10, SH11, SH12, SH13, SH14, SH16, KI14, KI16, KI17 |

D: 22:

| Class | Count | D |
|---|---|---|
| open | 3 | D10, D11, D19 |
| module wrong | 4 | D8, D9, D16, D18 |
| rows wrong | 12 | D1, D2, D3, D4, D5, D6, D7, D12, D13, D14, D15, D20 |
| accepted | 1 | D17 |
| equal on both | 2 | D21, D22 |

Module defects: 10 items: medium 1 (item 1), low 2 (items 2, 3), trivial 5 (items 4, 5, 6, 7, 8), doc 2 (items 9, 10); plus one
core note (not counted). Rows defects: 1 (R1 high). Rows wip: **needed** (R1, one package `ah-rows`, ids 4500001-4500099, map
events 4500020, 4500040 and 4500060, quest start scripts 665, 667 and 660).

Old cards: none touch the module (the hits are other things; section 2).

Open checks: 12 (6.1-6.12).

New cards: 6:

| Folder | Cards | Lead |
|---|---|---|
| `Sunken-Treasure` | ah-sunken-treasure, ah-sunken-treasure-lost | Orko |
| `Death-From-Below` | ah-death-from-below, ah-death-from-below-lost | Orko |
| `Hints-of-a-New-Plague` | ah-new-plague, ah-new-plague-lost | One |
