# Searing Gorge (map 0, zone 51): the audit sheet

Opus 5.5, 2026-11-14 (the coverage check of the zone module). Same structure as `test-cases/Loch-Modan/SHEET.md`,
`test-cases/Silverpine-Forest/SHEET.md` and `test-cases/Thunder-Bluff/SHEET.md`; the escort model is Loch Modan's (Miran, an
`npc_escortAI` started at a quest accept) and its generator `test-cases/Loch-Modan/lm_cards.py`. the owner’s rule of 2026-11-02: a
zone is done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows
that differ from the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (DO8, OB6 ...) are cited in the quotes of
the cards to be generated; D-numbers are the parity differences of section 1.7.

It covers the whole module `modules/mod-zone-searing-gorge`: **three registered names**, all legacy named scripts (`sg:341-361`):
- `npc_dorius_stonetender` (Dorius Stonetender 8284): an `npc_escortAI` (`sg:49-118`) and the accept hook of quest 3367 "Suntara
  Stones" (`sg:125-140`). Dorius lies at his camp south-west of the Cauldron, immune. The accept stands him up, gives him the
  escort faction 10 and starts a walking escort on `script_waypoint` 8284 (points 0-33, 715 yd). At point 20 four Dark Iron
  Steelshifters 8337 appear around him and attack him; at point 33 the escort's player (and his group) has 3367 complete, Dorius
  lies down as dead and a "Signed Letter" game object 175704 appears beside him: the letter ends 3367 and gives 3368. After a 30 s
  wait he is gone. A lost player or his death fails 3367.
- `npc_obsidion` (Obsidion 8400): a `ScriptedAI` (`sg:169-299`) that runs the event of quest 3566 "Rise, Obsidion!": a summoned
  Dorius 8421 speaks six lines, becomes Lathoric the Black 8391, says one more, and he and the golem Obsidion attack the player.
  The fight casts Ground Smash every 8 s and Knock Away every 12 s. An evade puts Obsidion back to sleep and removes Lathoric.
- `npc_dying_archaeologist` (Dying Archaeologist 8417): a gossip hook that hides 3566 when no living Obsidion is within 166 yd
  (`sg:301-309`), and the accept hook of 3566 that starts Obsidion's event (`sg:311-334`).

With them, the base data those hooks lean on: the six units' templates and three spawns, the path, the texts, the factions 10 /
14 / 54 / 120 / 231, the quest chain 3367 -> 3368 -> 3371 -> 3372 -> 3566, the letter's template and quest relations, Obsidion's
own rows (spell list 84000, EventAI 840001), and the escort base `ScriptedEscortAI.cpp`.

**Count:** 44 mechanic rows: M 19, E 13, U 12 (18 M read by a new card; W1 is a log read for the lab, W2 is every card's world proof).
**Cards: 5** new (`sg-` prefix, none exist): sg-suntara, sg-suntara-lost, sg-obsidion, sg-obsidion-reset and sg-archaeologist. No
old card covers the module. **Rows today** (fork/1181dev **cd020242e**, the base world and every dated update): Dorius and the
archaeologist have `ai_name` '', Obsidion has 'EventAI' with flags 768 and lies; neither quest has a `StartScript`; nothing names
8284, 8400, 8417, 8421, 8391, 3367 or 3566 in `creature_movement_template`, `quest_start_scripts`, `generic_scripts`, `sql/d6` or
`sql/wip_updates`. On a rows world the accept of 3367 is silent and **3367 can never be completed**, so the chain stops there
(3368, 3371, 3372 and 3566 are out of reach); were 3566 held, its accept would be silent too and **3566 could never be completed**
(Obsidion stays immune, Lathoric never exists). **On a C++ world the chain stops at 3367 too**: the letter that ends it is
summoned despawned for about 33 hours (module item 1, high; a GM sees it, a player does not). **A rows wip package is needed** (R1,
section 8.2; free ids **5100001-5100099**, Searing Gorge's reserved block, the zone id 51 times 100000 plus n; map events 5100020
and 5100040; quest start scripts 3367 and 3566). **D: 18** (module wrong 5, rows wrong 10, open 1, accepted 0, equal on both 2).
**Module defects: 9 items** (high 1, low 5, trivial 1, doc 2). **Rows defects: 1** (R1 high: neither quest has rows). **Lead faction
(4.1):** every card plays **One**, the level 60 Human Paladin (Alliance, alone): both quests are Alliance only (`RequiredRaces`
589), Dorius is an Ironforge dwarf on the Escortee faction (the lab, friendly to Alliance players only), and the archaeologist is
neutral to all; Thorium Point and the Thorium Brotherhood are not touched by this module.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-searing-gorge/` on fork/1181dev **cd020242e** (read at 8cec8323d; 8cec8323d..cd020242e touches only
  `test-cases/`; the module's last commit **bfc12d0a1**), read by `git show`. This worktree is tc/sg-sheet off fork
  tc/cards-new-way b9f670059. 363 + 22 lines of C++, the README and the conf:
  - `sg` = `src/searing_gorge.cpp` (363):
    - header `sg:17-22` (`SDComment: Quest support: Lothos Riftwaker teleport to Molten Core.`, stale); ContentData `sg:24-26`
      lists `npc_zamael_lunthistle` (stale: no such name anywhere in `src/` or `modules/`).
    - the first enum `sg:38-47`: `SAY_DORIUS_AGGRO_1` -1000993, `SAY_DORIUS_AGGRO_2` -1000994, `NPC_DARK_IRON_STEELSHIFTER` 8337,
      `MAX_STEELSHIFTERS` 4, `QUEST_ID_SUNTARA_STONES` 3367.
    - `struct npc_dorius_stonetenderAI : public npc_escortAI` `sg:49-118`:
      - `Reset` empty (`sg:56`).
      - `ResetCreature` `sg:58-66`: sets SPAWNING, IMMUNE_TO_PLAYER, IMMUNE_TO_NPC; removes the dynamic flags DEAD | TAPPED and
        NOT_SELECTABLE.
      - `JustStartedEscort` `sg:68-73`: removes SPAWNING, IMMUNE_TO_PLAYER, IMMUNE_TO_NPC.
      - `Aggro` `sg:75-78`: `DoScriptText(urand(0, 1) ? -1000993 : -1000994, Dorius, who)`.
      - `WaypointReached` `sg:80-103`: 20 -> four `SummonCreature(8337, ..., TEMPSUMMON_TIMED_OR_DEAD_DESPAWN, 60000)` at 15 yd and
        the absolute angles 0, 90, 180 and 270 degrees (`sg:87-91`); 33 -> `GroupEventHappens(3367, Dorius)` for the escort's player
        (`sg:95-96`), the dynamic flags DEAD | TAPPED, NOT_SELECTABLE, stand state DEAD (`sg:97-99`),
        `SummonGameObject(175704, -6386.89, -1984.05, 246.73, 0, 0, 0, 0, 0, 120000, true)` (`sg:100`).
      - `JustSummoned` `sg:105-109`: an 8337 `AttackStart(Dorius)`.
      - `UpdateEscortAI` `sg:111-117`: melee only. It replaces the base (`ScriptedEscortAI.cpp:351-369`), so the base's "nearby
        hostiles attack a passive escort" step is gone.
    - `QuestAccept_npc_dorius_stonetender` `sg:125-140`: for 3367, stand state STAND (`sg:132`),
      `SetFactionTemporary(10, TEMPFACTION_RESTORE_RESPAWN)` (`sg:133`), `Start(false, player, quest)` (walk, `sg:134`); `return
      true` for 3367, `false` otherwise.
    - the second enum `sg:147-167`: `QUEST_RISE_OBSIDION` 3566; `SAY_DORIUS1`-`6` 4393-4398; `EMOTE_DORIUS7` 4399;
      `SAY_LATHORIC1` 4391; `SAY_LATHORIC2` 4392; `NPC_DORIUS` 8421, `NPC_LATHORIC_THE_BLACK` 8391, `NPC_OBSIDION` 8400;
      `SPELL_GROUND_SMASH` 12734, `SPELL_KNOCK_AWAY` 10101.
    - `struct npc_obsidionAI : public ScriptedAI` `sg:169-299`:
      - `Reset` `sg:181-193`: Ground Smash timer 8000, Knock Away 12000, the player list cleared, the event off, stand state
        DEAD, IMMUNE_TO_PLAYER | IMMUNE_TO_NPC set, the summoned Dorius / Lathoric `DeleteLater` (`sg:190-192`).
      - `Aggro` `sg:195-200`: removes both immune flags.
      - `StartEvent` `sg:202-210`: talk timer 5000, next text 4393, the event on, `SummonCreature(8421, -6460.25, -1244.86,
        180.36, o 3.04, TEMPSUMMON_TIMED_OR_DEAD_DESPAWN, 180000)`.
      - `SummonedCreatureDespawn` `sg:213-217`: an 8391 gone while Obsidion is dead or out of combat -> `Reset`.
      - `JustRespawned` `sg:219-222`: `Reset`.
      - `UpdateAI` `sg:224-298`, only while the event runs; out of combat (`sg:230`): when the next text is 4391 the summon becomes
        8391 (`UpdateEntry`, `sg:232-237`); a text in 4391..4398 is said by the summon when the timer runs out (`sg:239-254`), then
        the next is +1, after 4398 it is 4391, after 4392 it is 4403 (`sg:246-249`), the timer 6000; when the next text is 4392
        (`sg:256-274`) the first listed player still on the map is attacked: Obsidion stands, drops IMMUNE_TO_NPC,
        `AttackStart(player)`; the summon drops IMMUNE_TO_PLAYER and attacks him too; `break`. In combat (`sg:277-297`): Ground
        Smash at the victim when its timer runs out (8000 again only on CAST_OK), Knock Away the same (12000), melee.
    - `GossipHello_npc_dying_archaeologist` `sg:301-309`: a living Obsidion within `VISIBLE_RANGE` (166 yd, `ScriptMgr.h:2233`) ->
      `return false` (the core's default dialog); else `PrepareQuestMenu(guid, 3566)` (the second argument is the quest left
      out, `Player.cpp:14452-14521`) and `SEND_GOSSIP_MENU(DEFAULT_GOSSIP_MESSAGE)`, `return true`.
    - `QuestAccept_npc_dying_archaeologist` `sg:311-334`: for 3566 with a living Obsidion within 166 yd: event running or
      `!IsAlive()` -> `return false` (`sg:319-320`; `!IsAlive()` is dead code, the search returns living creatures only);
      else `StartEvent`, the player pushed into the list, and every group member too (the player again) (`sg:321-327`); with
      none: `return true // If Obsidion dead --> Dont start quest "Rise Obsidion"` (`sg:331`).
    - `GetAI_npc_dorius` `sg:336-339` returns `npc_obsidionAI` (a misleading name).
    - `AddSC_searing_gorge` `sg:341-361`: `npc_dorius_stonetender` (`GetAI`, `pQuestAcceptNPC`), `npc_obsidion` (`GetAI`),
      `npc_dying_archaeologist` (`pQuestAcceptNPC`, `pGossipHello`).
  - `ldr` = `src/mod_zone_searing_gorge_loader.cpp` (22): reads `mod-zone-searing-gorge.Enable` (default true); "...
    disabled by mod-zone-searing-gorge.Enable -- no script registered" or "[mod-zone-searing-gorge] Searing Gorge's scripts
    registered from the module".
  - `conf` = `conf/mod-zone-searing-gorge.conf.dist`: `mod-zone-searing-gorge.Enable = 1`.
  - `readme` = `README.md`: "the names find no script, and the core gives the creatures their `ai_name`".
- **Core** (fork/1181dev, `git show`), cited by file:line: `CreatureAISelector.cpp:44-46` (a script's AI first);
  `ScriptedEscortAI.cpp` (`:95-134` the assist, `:136-166` `MoveInLineOfSight`, `:168-178` the fail at his death, `:180-195`
  `JustRespawned` (the template faction back, `Reset`, `ResetCreature`), `:197-212` `EnterEvadeMode`, `:214-243` the lost rules
  (solo: dead or beyond 100 yd; a group: every online member dead, away or no longer INCOMPLETE), `:252-283` the end of the path
  (`ResetCreature`, the quest giver flag, `DisappearAndDie`), `:307-327` the 5 s lost check (out of combat, no quest giver flag),
  `:332-349` `ResetEscort` (home, `DisappearAndDie`), `:351-369` the base `UpdateEscortAI`, `:468-527` `Start` (`:470-480` its
  refusals, `:513` npc flags to 0), `:550-555` the EscortAI line of `.npc aiinfo`, `:557-591` a fight's return);
  `ScriptedAI.cpp:88-106` (`EnterEvadeMode`: the addon, home, `Reset`); `CreatureEventAI.cpp:1382-1446` (sight aggro: an EventAI
  creature attacks any hostile unit in its attack distance, NPCs included); `Unit.cpp:6825-6855` (`IsTargetable`: SPAWNING and
  the immune flags refuse an attacker), `:5104-5150` (`Attack` refuses a GM or dead victim, `:5124-5129`); `Creature.cpp:634-760`
  (`UpdateEntry`: faction, flags and name from the new template, the AI kept), `:2533-2551` (`CanInitiateAttack`), `:3435-3449`
  (`DisappearAndDie`: the corpse removed, the unit stays in the world); `TemporarySummon.cpp:124-145` (TIMED_OR_DEAD_DESPAWN);
  `Object.cpp:2274-2310` (`SummonGameObject`: `SetRespawnTime(respawnTime)` in **seconds**; `attach` skips
  `SetSpawnedByDefault(false)`); `GameObject.cpp:95` (spawned by default unless told otherwise), `GameObject.h:738-753`
  (`SetRespawnTime`, `isSpawned`: a spawned-by-default object with a running respawn timer is **despawned**), `GameObject.cpp:480-530`
  (it appears when the timer runs out), `:1278-1284` (a GM is sent despawned objects, a player is not), `:1323-1358`
  (`ActivateToQuest` for a quest giver object); `Unit.cpp:4737-4749`, `:8966` (attached objects removed only when the unit leaves the
  world); `ScriptCommands.cpp:3261` (SUMMON_OBJECT 76 summons unattached: visible, gone at its timer); `Player.cpp` (`:14651-14678`
  `CanSeeStartQuest` / `CanTakeQuest`, `:14932-15005` `AddQuest`, then the accept hook (value ignored), then the `StartScript`,
  `:15398-15420` `FailQuest`, `:15452-15463` `SatisfyQuestCondition` (`RequiredCondition`, take and see only), `:15994-16008`
  `GroupEventFailHappens` (INCOMPLETE only)); `QuestHandler.cpp:100-113` (the quest giver hello: the gossip hook, else the default
  dialog); `ScriptMgr.cpp:5240-5262` (`script_texts`), `:5687-5727` (`DoScriptText`: a missing negative id logs "DoScriptText
  with source entry %u (TypeId=%u, guid=%u) could not find text entry %i." by `sLog.outError`); `ScriptMgr.h:2449`
  (`FACTION_ESCORT_A_NEUTRAL_PASSIVE` 10); `Conditions.h:117-122`, `Conditions.cpp:395-398` (NEARBY_CREATURE 20, value3 = dead);
  `Commands.cpp` (`:2862-2898` `.die`, `:2954-2983` `.aoedamage` (default 1000 damage, 10 yd, valid attack targets of the player
  only, `GridNotifiers.h:1018-1045`), `:3409` `.npc info` ("Faction: ", "npcFlags: ", "Unit Flags: ", "Dynamic Flags: ",
  "Entry: "), `:4228-4280` `.quest status`, `:4979-5003` `.respawn`, `:6883` `.gps`, `:10715` `.npc aiinfo`).
- **Rows** = fork/1181dev cd020242e, read as files only:
  - `w0510` = `sql/database_updates/world/20260510092659_world.sql` (the full `creature_template`): `:7771` 8284 Dorius
    Stonetender (45, 2439 hp, faction 231, `npc_flags` 2, `unit_flags` 4866 = SPAWNING 0x2 + IMMUNE_TO_PLAYER 0x100 +
    IMMUNE_TO_NPC 0x200 + PVP 0x1000, walk 1, run 0.714, `flags_extra` 1572864 = PVP + CAN_ASSIST, `ai_name` '',
    'npc_dorius_stonetender'); `:7794` 8337 Dark Iron Steelshifter (42-45, 1474 hp, faction 54, `ai_name` ''); `:7819` 8391
    Lathoric the Black (52 elite, 14652 hp, faction 54, `unit_flags` 768, `ai_name` '', no script); `:7828` 8400 Obsidion (52
    elite, 20514 hp, faction 14, `unit_flags` 768, spell list 84000, `ai_name` 'EventAI', `flags_extra` 2 = NO_AGGRO,
    'npc_obsidion'); `:7837` 8417 Dying Archaeologist (46-47, faction 120, `npc_flags` 2, `unit_flags` 512, `gossip_menu_id` 0,
    `ai_name` '', 'npc_dying_archaeologist'); `:7841` 8421 Dorius (50, 8059 hp, faction 120, `unit_flags` 768, `flags_extra` 2,
    `ai_name` ''); `:6653` 5839 Dark Iron Geologist (43-44, faction 54, EventAI), `:6666` 5853 Tempered War Golem (45-47, 54),
    `:6669` 5856 Glassweb Spider (43-45, 575, EventAI). No later update touches these.
  - `w0507` = `.../20260507165648_world.sql` (`quest_template`): `:2851` 3367 "Suntara Stones" (zone 51, min 40, level 48, races
    589, `QuestFlags` 2 party accept, `SpecialFlags` 2 event, next in chain 3368, "Help Dorius get back to Ironforge.");
    `:2852` 3368 (prev 3367, source and required item 10443 Singed Letter); `:2855` 3371 "Dwarven Justice" (prev 3368); `:2856`
    3372 "Release Them" (prev 3371); `:2923` 3566 "Rise, Obsidion!" (level 52, elite, races 589, required 10447 Head of Lathoric
    and 10446 Heart of Obsidion, `RequiredCondition` 0). Start and complete scripts 0 for all.
  - `w0516` = `.../20260516210743_world.sql:2603-2607`: 3566 `PrevQuestId` = 3372.
  - `rel` = `.../20260507184157_world.sql`: questrelation `:8557` (8284, 3367), `:8589` (8417, 3372), `:8590` (8417, 3566),
    `:8555` (8256 Thorius, 3371); involvedrelation `:2404` (8256, 3368), `:2405` (8256, 3566), `:2442` (8417, 3371); object
    questrelation `:12478` (175704, 3368), object involvedrelation `:12200` (175704, 3367). So the letter alone ends 3367 and
    gives 3368; Thorius in Ironforge ends 3368 and 3566.
  - `cre` = `sql/base/tw_world_creature.sql:58`: Dorius 6823 (-7007.21 -1749.16 234.182, o 1.379, respawn 500 s), Obsidion 5799
    (-6461.91 -1254.6 180.578, o 3.543, 500 s), the archaeologist 5569 (-6480.21 -1240.93 180.21, 30 s; 22.8 yd from Obsidion).
    8337, 8391 and 8421 have no spawn; 175704 has no `gameobject` row. `addon` = `.../tw_world_creature_addon.sql:45`: 5569, 5799
    and 6823 stand state 7 (lying).
  - `swp` = `sql/base/tw_world_script_waypoint.sql:44`: 8284, points 0-33: 0 at the spawn (wait 3000, 'stand up'), 19
    (-6753.47 -1876.91 244.17, wait 10000, 'stop', 329 yd along), 20 the same spot ('ambush'), 33 (-6389.78 -1986.54 246.771, wait
    30000, 'quest complete', 715 yd along); every other wait 0. No `script_escort_data`, no `creature_movement_template` 8284.
  - `aie` / `ais` / `csp` = `sql/base/tw_world_creature_ai_events.sql:52` (840001: 8400, RANGE 9 within 0-5 yd, repeat 15-21 s,
    script 840001), `..._ai_scripts.sql:58` (840001: CAST_SPELL 15, 10101 at the victim), `..._creature_spells.sql:127` (84000
    "Searing Gorge - Obsidion": 12734, first 7-11 s, repeat 12-16 s). Nothing for 8284, 8417, 8421, 8391 or 8337.
  - `bt` = `sql/base/tw_world_broadcast_text.sql:49`: 4391 "Your task is complete. Prepare to meet your doom.", 4392 "Obsidion
    rise and serve your master!", 4393 "Bravo! Bravo! Good show. What? You thought I was dead?", 4394 "Fools, I knew that if I
    played upon my brother's feeble emotions, he would send 'rescuers.'", 4395 "How easy it was to manipulate you into recovering
    the last Suntara stone from those imbeciles of the Twilight's Hammer.", 4396 "When I stumbled upon the Suntara stones at the
    Grimesilt Digsite, the power of Ragnaros surged through my being. ...", 4397 "It was the will of Ragnaros that Obsidion be
    built. ...", 4398 "And ultimately, it was Ragnaros that named me when I was reborn as an acolyte of fire: Lathoric...
    Lathoric the Black." (all say, language 0), 4399 "%s's laughter trails off..." (emote). `stx` = `script_texts`: **no row
    -1000993 or -1000994** anywhere in `sql/`.
  - `fac` = `sql/base/tw_world_faction_template.sql:51`: 10 (Escortee 40, our 3, friendly 2, hostile 0), 14 (our 8, hostile 1),
    54 (our 8, hostile 1), 120 (all masks 0: neutral to all), 231 (Escortee 40, our 3, friendly 2, hostile 8), 575 (our 8,
    hostile 1). So 54 and 575 are hostile to Dorius on faction 10 (our mask 3 holds the player bit).
  - `got` = `sql/base/tw_world_gameobject_template.sql:72` and `.../20260508192404_world.sql:6486`: 175704 "Signed Letter", type 2
    (quest giver), faction 1, flags 4, lock 43, quest list 2720.
  - `loot` = `.../20260511053220_world.sql:249878`, `:249908`: 8400 drops 10446, 8391 drops 10447 (quest drops, -100).
  - `near` (spawns read from `cre`, distances by script): around Dorius's spawn within 55 yd, thirteen Dark Iron Geologists and
    Tempered War Golems (guids 6788, 6793, 6795, 6798, 6799, 6802, 6804, 6805, 6806, 6808, 6810, 6812, 6813; nearest 6804 at 8.9 yd,
    respawn 500 s); further along the path a Glassweb Spider 5696 4.3 yd from leg 12 and 5698 20 yd from leg 17 (16 yd higher);
    nothing hostile within 35 yd of point 33. Around Obsidion: Enslaved Archaeologists 8402 (neutral), Dark Iron Slavers 6774 and
    6778 (19 and 35 yd from the line archaeologist-Obsidion), Slave Master Blackheart 86603 (level 50, 24 yd), Slave Worker 5677
    (33 yd).

## 1. Inventory

### 1.1 Units, objects, texts, quests (map 0)

| Entry | Name | Facts | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 8284 | Dorius Stonetender | 45, 2439 hp, faction 231, quest giver, immune, CAN_ASSIST (`w0510:7771`) | 6823 (`cre:58`, respawn 500 s), lying (`addon`) | `npc_dorius_stonetenderAI` (`sg:49-123`) | `AggressorAI` (`ai_name` '') |
| 8337 | Dark Iron Steelshifter | 42-45, faction 54 (`w0510:7794`) | none: summoned at point 20 | `AggressorAI` | (never summoned today) |
| 8400 | Obsidion | 52 elite, faction 14, flags 768, NO_AGGRO, spell list 84000 (`w0510:7828`) | 5799 (`cre:58`, 500 s), lying | `npc_obsidionAI` (`sg:169-299`, `sg:336-339`) | `CreatureEventAI` (840001, `csp` 84000), immune |
| 8417 | Dying Archaeologist | 46-47, faction 120, quest giver (`w0510:7837`) | 5569 (`cre:58`, 30 s), lying | the default (the script has no AI); gossip and accept hooks | the default |
| 8421 / 8391 | Dorius / Lathoric the Black | 50, faction 120 / 52 elite, faction 54; both flags 768 (`w0510:7841`, `:7819`) | none: summoned by Obsidion's event | the default, kept through `UpdateEntry` | (never summoned today) |
| 175704 (object) | Signed Letter | quest giver object (`got`) | none: summoned at point 33 | ends 3367, gives 3368 (`rel`) | (never summoned today) |
| 4391-4399 (texts) | the event's lines | `bt:49` | | said by `npc_obsidionAI` (4392, 4399 never, item 3) | never |
| -1000993, -1000994 | Dorius's aggro lines | **no row** (`stx`) | | a console error, no line (item 2) | none |
| 3367, 3566 (quests) | the escort and the event | Alliance only (`w0507`) | | 3367 at point 33; 3566 by its drops | neither can be completed |

No other creature, game object, area trigger, event or spell of the zone is named by the module.

### 1.2 The way in and the way

- **Dorius's camp** (south-west of the Cauldron): he lies inside a ring of thirteen Dark Iron Geologists and Tempered War Golems
  (level 43-47, faction 54, 9 to 51 yd away, respawn 500 s). Faction 54 is hostile to Dorius on the escort faction 10 and an
  EventAI or aggressor creature attacks a hostile NPC by sight (`CreatureEventAI.cpp:1427-1436`). So **the accept would start a
  fight at once**, and an escort that is fighting does not walk (`ScriptedEscortAI.cpp:245-305`; lesson (h)). The card clears the
  ring in Setup with `.aoedamage 20000 55` from Dorius's spot (the player's valid targets only: Dorius is friendly to One and
  immune to players, `GridNotifiers.h:1018-1045`, so he is untouched), then defends the rest of the way (the spider by leg 12).
- **The path** (`swp`, points 0-33): east then north-east along the canyon floor, 715 yd. At walk speed (2.5 yd/s), with 3 s at
  point 0 and 10 s at point 19: point 20 (the ambush) about 145 s after the accept, point 33 about 300 s, plus every fight.
- **The letter** lands 3.8 yd from point 33 on open ground (nothing hostile within 35 yd).
- **Obsidion's spot**: the archaeologist lies 22.8 yd from Obsidion; the summoned Dorius appears 9.9 yd from Obsidion and 20.3 yd
  from the archaeologist. The slavers and Blackheart stand 19-35 yd off; a level 60 draws aggro from a level 45-50 only at a few
  yards, but Knock Away throws One back several yards (lab point 7).
- **Quest 3367** needs nothing before it (`w0507:2851`); **3566** needs 3372 rewarded (`w0516:2603-2607`), so its cards take
  `[setup] quests_rewarded = [3367, 3368, 3371, 3372]`. Every accept is the player's, by the giver's dialog.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr` | none (not loaded) or the "disabled" line; "Script not found" lines for the three names | the world log at start: a log read for the lab (6.11) | M | n/a | none |
| W2 | Dorius's and Obsidion's AI | `npc_dorius_stonetenderAI`, `npc_obsidionAI` (`CreatureAISelector.cpp:44-46`) | `AggressorAI` (Dorius), `CreatureEventAI` (Obsidion) | `.npc aiinfo` on Dorius (the Suntara cards) or Obsidion (the Obsidion cards) in Setup, reply waited for | M | n/a (the proof) | all |
| W3 | the module unloaded while running | a spawned Dorius or Obsidion keeps the C++ AI; the hooks go at once | the rows from the next accept and respawn | none: `module unload` is a console command | U | D18 | none |

### 1.4 Dorius's escort, "DO" (quest 3367)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DO1 | before the accept he lies, immune to players and NPCs, a quest giver on faction 231 | `addon`, `w0510:7771`, `sg:58-66` | the same (template and addon) | Setup premise: `.npc info` "Faction: 231." and "npcFlags: 2." (recorded "Unit Flags:") | E | = | none (premise) |
| DO2 | the accept: he stands, takes faction 10 until his respawn, drops SPAWNING and both immune flags, npc flags 0 | `sg:132-134`, `sg:68-73`, `ScriptedEscortAI.cpp:513` | none: still lying, faction 231, npc flags 2 (R1) | Accept: `.npc info` at acc+1 "Faction: 10.", "npcFlags: 0.", "Unit Flags:" recorded (expected 4096) | M | D1 | sg-suntara, sg-suntara-lost |
| DO3 | he walks (not runs) the 34 points of `script_waypoint` 8284: 3 s at point 0, 10 s at point 19 | `sg:134` (`Start(false, ...)`), `swp` | none (R1) | Accept: his first wire move in acc+2..acc+8 (the premise of every later step) | M | D1 | sg-suntara, sg-suntara-lost |
| DO4 | a hostile on the way attacks him by sight; he fights back and then walks back to the fight's start and on | `CreatureEventAI.cpp:1427-1436`, `ScriptedEscortAI.cpp:557-591` | none (R1: the waypoint movement resumes after a fight, a wip check) | Walk: every wire `attack start by <entry> on ` against him recorded; his move again within 8 s of each fight's end; the arrival at point 20 (DO8) proves he walked on | M | D2 | sg-suntara |
| DO5 | his aggro line: no text exists; each aggro logs one console error and says nothing | `sg:75-78`, `stx`, `ScriptMgr.cpp:5726` | none | Walk: the console count of "could not find text entry -100099" recorded (C++ only; item 2) | E | D6 | sg-suntara (recorded) |
| DO6 | the base "nearby hostiles attack a passive escort" step is replaced by melee only | `sg:111-117`, `ScriptedEscortAI.cpp:353-359` | n/a | none: the hostiles' own sight aggro does the same here (DO4); item 6 | E | = | none |
| DO7 | while escorting he attacks a non-friendly unit that fights a player within 40 yd (CAN_ASSIST) | `ScriptedEscortAI.cpp:95-134`, `w0510:7771` | none (R1 assists the escort's player only, D9) | none: every hostile on the way goes for Dorius first; One never fights alone (lab point 3) | U | D9 | none |
| DO8 | at point 20 four Dark Iron Steelshifters 8337 appear 15 yd from him at the four compass points and attack him; each goes 60 s after leaving combat alive, or with its corpse | `sg:84-92`, `sg:105-109`, `TemporarySummon.cpp:124-145` | none (R1) | Ambush: four wire `seen 8337` within 2 s, mark amb (a FALLBACK clock window acc+120..acc+260, lab point 2); four `attack start by 8337 on ` in amb..amb+4, the target recorded (Dorius expected) | M | D3 | sg-suntara |
| DO9 | at point 33 the escort's player (and his group at reward distance) has 3367 complete | `sg:95-96`, `Player.cpp:15977` | **never**: nothing completes the event quest (R1) | End: the quest log's 3367 complete, mark h (a clock window k+130..k+260); `.quest status 3367` "[COMPLETE] - Rewarded: No" at h+2 | M | D4 | sg-suntara |
| DO10 | at point 33 he lies as dead (stand DEAD, dynamic DEAD and TAPPED, NOT_SELECTABLE) | `sg:97-99` | none (R1) | End: a shot at h+2 (eyes); `TargetByName('Dorius Stonetender')` at h+2 recorded (not selectable expected) | M | D4 | sg-suntara |
| DO11 | at point 33 the Signed Letter 175704 is summoned 3.8 yd away; **on C++ it is summoned despawned** (a spawned-by-default object with a 120000 s respawn timer): a player does not see it for about 33 h, a GM does (item 1) | `sg:100`, `Object.cpp:2274-2310`, `GameObject.h:738-753`, `GameObject.cpp:1278-1284` | none (R1: SUMMON_OBJECT, visible, gone after 120 s) | Letter: with GM off for at least 2 s, wire `go+ 175704` in h-1..h+4 | M | D4, D5 | sg-suntara |
| DO12 | the letter's life: 120 s meant; on C++ about 33 h, and it stays attached to Dorius (who never leaves the world), one more per escort | `sg:100`, `Unit.cpp:4737-4749` | R1: 120 s | none: a 33 h or 120 s wait (item 1) | U | D5 | none |
| DO13 | the letter ends 3367 and gives 3368, which hands over the Singed Letter 10443 | `rel:12200`, `rel:12478`, `w0507:2852`, `GameObject.cpp:1323-1358` | the same (once a letter exists) | Letter: One clicks it, turns 3367 in and takes 3368; `.quest status 3367` "Rewarded: Yes"; the bag scan's count of 10443 is 1 | E | = | sg-suntara |
| DO14 | after 30 s at point 33 the path ends: his flags back, the quest giver flag, he is gone; back after 500 s lying on faction 231 | `swp` (30000 at 33), `ScriptedEscortAI.cpp:252-283`, `:180-195` | none (R1) | Gone: wire `gone 8284` in h+28..h+42 | M | D4 | sg-suntara |
| DO15 | the lost escort: his player dead or beyond 100 yd, checked every 5 s out of combat: 3367 fails, he goes home and is gone | `ScriptedEscortAI.cpp:307-327`, `:168-178`, `:332-349` | none (R1) | Away: One runs 150 yd off, mark l; the quest log's 3367 failed in l..l+15, mark f; `.quest status 3367` "[FAILED]"; Back: no `seen 8284` in b..b+10 at his spawn | M | D7 | sg-suntara-lost |
| DO16 | his death on the way fails 3367 | `ScriptedEscortAI.cpp:168-178` | none (R1) | none: One defends him (his death is the cards' premise, not a subject); a GM kill of a friendly NPC is a shortcut | U | D7 | none |
| DO17 | the respawn after the end or the fail: 500 s, lying, faction 231, immune | `cre:58`, `addon`, `ScriptedEscortAI.cpp:180-195` | the same template and addon | none: a 500 s wait (DECISIONS 4) | U | = | none |
| DO18 | the group: credit at point 33 to members at reward distance; fail only when every online member is lost; a group whose quest is complete counts as lost, so the 5 s check sends him home within the 30 s wait (item 7) | `ScriptedEscortAI.cpp:214-243`, `Player.cpp:15994-16008` | R1 sketch (D8) | none: One plays alone | U | D8 | none |

### 1.5 Obsidion's event, "OB" (quest 3566)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| OB1 | before the accept Obsidion lies, immune to players and NPCs, faction 14 | `addon`, `w0510:7828`, `sg:181-193` | the same | Setup premise: `.npc info` "Faction: 14." ("Unit Flags:" recorded, 768 expected) | E | = | none (premise) |
| OB2 | the accept near a living, idle Obsidion summons Dorius 8421 by him for 180 s | `sg:311-327`, `sg:202-210` | none (R1) | Accept: wire `seen 8421` in acc..acc+2 | M | D10 | sg-obsidion, sg-obsidion-reset |
| OB3 | Dorius says 4393 at +5 s, then 4394-4398 every 6 s | `sg:239-254`, `bt:49` | none (R1) | Talk: each text in the monster-say record in its window (acc+4..acc+7, then +6 s each, ±1.5 s), speaker recorded (benilla, unverified) | M | D10 | sg-obsidion |
| OB4 | the laughter 4399 and Lathoric's 4392 are never said (item 3) | `sg:239-256` | R1 copies (DECISIONS 6) | Talk and Start: the counts of 4399 and 4392 recorded (0 expected) | E | D15 | sg-obsidion (recorded) |
| OB5 | after 4398 the summon becomes Lathoric the Black 8391 (faction 54, 14652 hp, flags 768, the new name) | `sg:232-237`, `Creature.cpp:634-760` | none (R1) | Talk: at acc+38 `TargetByName('Lathoric the Black')` found, `.npc info` "Entry: 8391." and "Faction: 54." | M | D10 | sg-obsidion |
| OB6 | at +41 s Lathoric says 4391 and in the same tick both attack the first listed player: Obsidion stands and drops IMMUNE_TO_NPC, then IMMUNE_TO_PLAYER at his aggro; Lathoric drops IMMUNE_TO_PLAYER | `sg:256-274`, `sg:195-200` | none (R1) | Start: 4391 in acc+40..acc+44, mark f; wire `attack start by 8400 on ` and `attack start by 8391 on ` in f-1..f+3 (One expected); `.npc info` on Obsidion at f+2 "Unit Flags:" recorded (no 768 bits expected) | M | D10 | sg-obsidion, sg-obsidion-reset |
| OB7 | a GM or dead first player: nobody is attacked, 4392 comes 6 s later and the event stalls until Lathoric's 180 s despawn (item 4) | `sg:256-274`, `sg:246-249`, `Unit.cpp:5124-5129` | R1 per DECISIONS 7 | none: a module defect path; no card plays a GM through the start | U | D14 | none |
| OB8 | the fight: Ground Smash 12734 at f+8 and every 8 s, Knock Away 10101 at f+12 and every 12 s (each re-armed only on a cast), melee | `sg:277-297` | `csp` 84000 (first 7-11 s, repeat 12-16 s) and `aie` 840001 (within 5 yd, every 15-21 s), once he fights (R1, D11) | Fight: the first wire cast of 12734 by 8400 in f+7..f+11 and the second 8 s later; the first 10101 in f+11..f+15; the counts over 30 s recorded | M | D11 | sg-obsidion |
| OB9 | Obsidion's own rows (spell list 84000, EventAI 840001) stay idle under the C++ AI | `sg:224-298` (no spell list call), `CreatureAISelector.cpp:44-46` | they are his rows | none: proven from the code (1.8) | E | D17 | none |
| OB10 | Lathoric fights with the default AI (melee only) | `w0510:7841`, `:7819` (no script, no EventAI) | the same | none judged: his hits recorded | E | = | none |
| OB11 | the evade: Obsidion with no target goes home and resets: lies, both immune flags, Lathoric removed, the event off; a new accept starts it again | `ScriptedAI.cpp:88-106`, `sg:181-193` | none (R1) | Evade: `.gm on` at f+5, mark e; wire `gone 8391` in e..e+3; `.npc info` on Obsidion at e+3 "Unit Flags:" recorded (768 expected); Again: after an abandon and a new accept, `seen 8421` in acc2..acc2+2 | M | D12 | sg-obsidion-reset |
| OB12 | Lathoric gone (his corpse removed, or his 180 s timer out of combat) while Obsidion is dead or idle resets Obsidion | `sg:213-217`, `TemporarySummon.cpp:124-145` | R1 (the map event's end) | none: on a dead Obsidion it shows nothing; on a living idle one it is OB7's stall | U | D12 | none |
| OB13 | Obsidion's death: nothing scripted; back after 500 s, lying and immune (`JustRespawned` -> `Reset`) | `sg:219-222`, `cre:58` | the same template and addon | none: a 500 s wait (DECISIONS 4) | U | = | none |
| OB14 | the drops: Heart of Obsidion 10446 and Head of Lathoric 10447 (quest drops), so 3566 complete | `loot`, `w0507:2923` | the same (once both can die) | Loot: One loots both; the quest log's 3566 complete; `.quest status 3566` "[COMPLETE] - Rewarded: No" | E | = | sg-obsidion |
| OB15 | a second player accepting while the event runs gets the quest and is not in the list (item 5) | `sg:319-320`, `Player.cpp:14932-15005` | R1: the start script ends while 5100040 runs | none: needs a second Alliance player | U | = | none |
| OB16 | a group: every member pushed into the list (the accepting player twice); only the first found is attacked | `sg:322-327`, `sg:258-272` | R1: the attack on the starter only | none: One plays alone | U | = | none |

### 1.6 The archaeologist, "AR", and the quests, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AR1 | his dialog with a living Obsidion within 166 yd is the default: 3566 offered (with 3372 / 3371 where due) | `sg:301-304`, `QuestHandler.cpp:100-113` | the same (default) | Alive: One opens his dialog; 3566 listed (benilla's frame and text recorded, unverified) | M | = | sg-archaeologist |
| AR2 | with no living Obsidion within 166 yd: the quest menu without 3566, under the default greeting | `sg:306-308`, `Player.cpp:14452-14521` | **3566 still offered** (R1: `RequiredCondition`) | Dead: after Obsidion's death, One opens his dialog; 3566 **not** listed | M | D13 | sg-archaeologist |
| AR3 | an accept with no living Obsidion (a dialog opened before he died): the quest is taken and no event runs, against the code's comment (item 5) | `sg:330-331`, `Player.cpp:14932-15005` | R1's condition refuses the take | none: needs a death between the dialog and the accept | U | D16 | none |
| AR4 | he ends 3371 and gives 3372 | `rel:2442`, `rel:8589` | the same | none judged: the cards take them by `quests_rewarded` | E | = | none |
| Q1 | the chain: 3367 (Dorius) -> 3368 (the letter) -> 3371 (Thorius, Ironforge) -> 3372 (the archaeologist) -> 3566 (the archaeologist; Thorius ends it) | `rel`, `w0507`, `w0516` | the same | none judged: the Setups take it by `quests_rewarded` | E | = | none |
| Q2 | 3367 is an event quest (`SpecialFlags` 2, party accept): only the escort completes it, only the letter ends it | `w0507:2851`, `rel:12200` | the same | none: base data; DO9 and DO13 show it | E | = | none |
| Q3 | 3566 ends at Thorius in Ironforge (no hook) | `rel:2405` | the same | none: outside the module | E | = | none |

### 1.7 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the accept of 3367 | he stands, faction 10, flags off, npc flags 0, the walk starts | nothing: he lies, 3367 is held and never completes | **rows wrong** (R1) | DO2, DO3 |
| D2 | the walk and its fights | 34 points at walk speed; fights pause and resume the walk | he lies | **rows wrong** (R1) | DO3, DO4 |
| D3 | the ambush at point 20 | four steelshifters on him | nothing | **rows wrong** (R1) | DO8 |
| D4 | the end | 3367 complete, he lies as dead, the letter, gone after 30 s | nothing: 3367, and with it 3368, 3371, 3372 and 3566, out of reach | **rows wrong** (R1) | DO9-DO11, DO14 |
| D5 | the letter's spawn state and life | summoned despawned for about 33 h (a player cannot see it) | R1: visible for 120 s | **module wrong** (item 1; R1 writes the intent, DECISIONS 1) | DO11, DO12 |
| D6 | Dorius's aggro line | a console error, no line | nothing | **module wrong** (item 2; R1 says nothing) | DO5 |
| D7 | the fail | the lost check and his death fail 3367; home and gone | nothing | **rows wrong** (R1) | DO15, DO16 |
| D8 | the lost check's shape | every 5 s, out of combat, the group's online members | a map event's failure condition on the starter alone | **open** (DECISIONS 10) | DO15, DO18 |
| D9 | he joins any player's fight within 40 yd | `AssistPlayerInCombat` (CAN_ASSIST) | `CreatureEventAI` does not assist | **rows wrong** (R1: the escort's player only, DECISIONS 9) | none (DO7 U) |
| D10 | Obsidion's event | 8421 summoned, six lines, the change to 8391, 4391, both attack | nothing: 3566 can never be completed | **rows wrong** (R1) | OB2, OB3, OB5, OB6 |
| D11 | Obsidion's spells | Ground Smash every 8 s from f+8, Knock Away every 12 s from f+12, at any range | Ground Smash 7-11 s then 12-16 s; Knock Away only within 5 yd, every 15-21 s | **rows wrong** (R1 rewrites the two rows, DECISIONS 2) | OB8 |
| D12 | the evade and Lathoric's despawn | Obsidion resets: lies, immune, Lathoric removed, event off | nothing | **rows wrong** (R1) | OB11, OB12 |
| D13 | the archaeologist's gate | 3566 hidden with no living Obsidion within 166 yd | always offered | **rows wrong** (R1: `RequiredCondition`, DECISIONS 8) | AR2 |
| D14 | a GM or dead first player at the fight start | no attack, 4392, a stall until 180 s | R1 per DECISIONS 7 | **module wrong** (item 4) | none (OB7 U) |
| D15 | the lines 4399 and 4392 | never said | R1 copies (DECISIONS 6) | **module wrong** (item 3) | OB4 (recorded) |
| D16 | an accept with no living Obsidion | the quest taken, no event | R1's condition refuses the take, on both worlds (1.8) | **module wrong** (item 5) | none (AR3 U) |
| D17 | the rows on a C++ world | the module's AIs and hooks | R1's rows inert or never started, except the shared `RequiredCondition` (1.8) | **equal on both** by design | 1.8, OB9 |
| D18 | the module unloaded at run time | units already spawned keep the C++ AI | the rows from the next accept / respawn | **equal on both** by design | W3 |

### 1.8 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 8284 ('' today, 'EventAI' after R1) and 8400 ('EventAI') | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); `.npc aiinfo` prints the class |
| Obsidion's spell list 84000 and EventAI 840001 (today, and as R1 rewrites them) | no | `npc_obsidionAI::UpdateAI` never runs a spell list and no `CreatureEventAI` exists for him (OB9) |
| R1's `creature_ai_events` for 8284 and 8400 (waypoint informs, evade) | no | no `CreatureEventAI` is made for them |
| R1's `creature_movement_template` 8284 | no | the C++ escort walks `script_waypoint`; Dorius's `movement_type` is 0 |
| Lathoric 8421 / 8391 | no change | R1 gives them no `ai_name` and no EventAI: the map event's scripts drive them as buddies, so the C++ summon keeps the default AI |
| R1's `quest_template.StartScript` 3367 and 3566 and their `quest_start_scripts` | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` whatever the hook returned (`Player.cpp:14985-15004`); R1's first step ends each script on the shared 230121 ("the C++ runs", SCRIPT_LOADED on the giver: Dorius, the archaeologist), as Loch Modan's R1 |
| R1's `quest_template.RequiredCondition` of 3566 (a living Obsidion within 166 yd) | **yes, deliberately** | `CanSeeStartQuest` / `CanTakeQuest` read it on every world (`Player.cpp:14651-14678`). Same outcome as the C++ gate in the dialog; it also drops the "!" over the archaeologist while Obsidion is dead and refuses the take of AR3 (item 5) on the C++ world too. Turn-ins do not read it |

Verdict: nothing doubles once R1 carries the gates; one shared condition, by design.

## 2. Existing cards (read)

None touches the module. Searched `test-cases/` (this worktree) and the 433 trt flats `Claude outputs/karty/test/*.toml` for Searing
Gorge, Thorium Point, Thorium Brotherhood, Dark Iron, Cauldron, Dorius, Obsidion, Lathoric, Dying Archaeologist and the ids 8284,
8400, 8417, 8421, 8391, 8337, 175704, 3367, 3566: no flat matches. The only `test-cases/` hits are other things: the line number
`Creature.cpp:3367` in `Crescent-Grove/SHEET.md`, a coordinate `135.3367` in `Stratholme/st_floor.tsv`, the map-0 thorium vein
pools in `Blackrock-Spire/bs_cards.py` and `REVIEW-bs-bm-r223.md`, and Grark Lorkrub's Thorium Shackles (Burning Steppes, a core
spell) in `_general/_world/zone-quest-dummy-spells/card.toml`. No green card of another zone names a unit of this module.

Nothing to keep, rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (13): DO1 and OB1 (the before-state, read as Setup premises), DO5 and OB4 (module defects, recorded only), DO6 and OB9
  (proven from the code), OB10 (Lathoric's plain melee), DO13 and OB14 (the letter's turn-in and the drops, read by their cards as
  base data), AR4, Q1, Q2, Q3 (base data).
- **U** (12):
  - W3: `module unload` is a console command.
  - DO7: every hostile on the way goes for Dorius first, so no fight of One's alone happens near him.
  - DO12: a 33 h (or 120 s) wait for the letter to go.
  - DO16, DO17, OB13: his death is a premise the cards defend against; the 500 s respawns (DECISIONS 4).
  - DO18, OB15, OB16: One plays alone.
  - OB7: the GM / dead start is a module defect path (item 4).
  - OB12: shows nothing on a dead Obsidion; on a living one it is OB7.
  - AR3: needs Obsidion's death between the dialog and the accept.
- **M without a card** (1): W1, a log read for the lab (6.11).

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Paladin, Alliance (4.1).
- `.god on` in each Setup.
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature`, `.go xyz` (the marked FALLBACKs), `.aoedamage`
  (the clear of Dorius's camp), `.die` (Obsidion in sg-archaeologist, its premise), `.respawn` (a FALLBACK when a subject is dead
  from an earlier card), `.npc aiinfo`, `.npc info`, `.quest status`, `.gps`, and `.gm on` as the evade of sg-obsidion-reset. The
  accepts, the follow, the fights, the run away, the clicks, the loot and the turn-ins are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac`) | For One (Alliance) | For a Horde lead |
|---|---|---|---|---|
| Dorius Stonetender 8284 | the escortee, gives 3367 | 231, then 10 (Escortee) | friendly; gives the quest (`RequiredRaces` 589) | neutral; no quest |
| Signed Letter 175704 | ends 3367, gives 3368 | object | usable with 3367 complete | no quest |
| Dying Archaeologist 8417, Dorius 8421 | gives 3566; the event's speaker | 120 (neutral to all) | neutral; gives the quest | neutral; no quest |
| Obsidion 8400, Lathoric 8391, Steelshifters 8337, the camp's geologists and golems | the foes | 14, 54 | hostile, grey (level 42-52) | the same |

Lead faction: **One** (Alliance) for all five cards. Searing Gorge is contested and Thorium Point is neutral, but this module
touches neither the Thorium Brotherhood nor a Horde NPC: both quests are Alliance only, Dorius is an Ironforge dwarf on the
Escortee faction friendly to Alliance players, and the chain runs through Thorius in Ironforge. A Horde lead could take neither
quest. Pali would do the same as One; One is the default Alliance lead.

## 5. Card plan (5 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| sg-suntara | `Suntara-Stones` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Walk; Ambush; End; Letter; Gone | W2, DO2, DO3, DO4, DO8, DO9, DO10, DO11, DO14, DO13; DO5 recorded | about 7 min |
| sg-suntara-lost | `Suntara-Stones` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Back | W2, DO2, DO3, DO15 | about 2 min |
| sg-obsidion | `Rise-Obsidion` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Talk; Start; Fight; Kill; Loot | W2, OB2, OB3, OB5, OB6, OB8, OB14; OB4 recorded | about 5-8 min (the kill, lab point 9) |
| sg-obsidion-reset | `Rise-Obsidion` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Start; Evade; Again; Clean | W2, OB2, OB6, OB11 | about 3 min |
| sg-archaeologist | `Rise-Obsidion` | One | i1 / i2 / w2 | i3 / w1 | Setup; Alive; Dead | W2, AR1, AR2 | about 1 min |

One card per subject for both modes: no `-cpp` twin. Each Setup tells the modes apart by W2 (`.npc aiinfo` on Dorius or
Obsidion), asserted as a premise and recorded against the run's world. The checks the rows do not meet today carry a per-world
`expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is green). Module defects of 8.2 are recorded, not
expect-failed: DO5 and OB4 are counts, and the Letter step's red on the C++ worlds (item 1) is not declared (DECISIONS 1: the
module fix lands before the first C++ run).

Expected:
- sg-suntara: on C++ green through Gone except **Letter** (item 1: `go+ 175704` absent for a player; the turn-in cannot_judge
  by its premise) until the module fix; then green. **Red on rows** today at Accept (DO2 "Faction: 231.", DO3 no move),
  expect-failed on i3 / w1 by R1; Walk to Gone cannot_judge by their premise (Dorius walking). Green after R1.
- sg-suntara-lost: green on C++. **Red on rows** today at Accept, expect-failed by R1; Away and Back cannot_judge by their
  premise. Green after R1.
- sg-obsidion: green on C++. **Red on rows** today at Accept (OB2 no 8421), expect-failed by R1; Talk to Loot cannot_judge by
  their premise (no event; Obsidion immune). Green after R1.
- sg-obsidion-reset: green on C++. Red on rows at Accept (expect_fail R1); the rest cannot_judge. Green after R1.
- sg-archaeologist: Alive green on both; Dead green on C++, **red on rows** (AR2: 3566 still offered), expect-failed on i3 / w1
  by R1. Green after R1.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 0 is per world, so the runs share
nothing. **Within one world:** the Suntara cards share Dorius and the Obsidion cards share Obsidion. Order: sg-suntara-lost, then
sg-suntara (each ends with Dorius gone for 500 s; the next Setup brings him back by `.respawn`); sg-archaeologist, then
sg-obsidion-reset, then sg-obsidion (sg-archaeologist leaves Obsidion dead and sg-obsidion kills him; the next Setup's `.respawn`
FALLBACK covers both). The Suntara pair and the Obsidion trio are 700 yd apart and can run side by side on one world only with two
leads; with One alone they run one after the other. **No cut into sub-cards:** an escort cannot start at a later point, and the
event is one 41 s sequence; the lost check, the evade and the gate are cut out into their own short cards.

### 5.1 Card spec

Build them with a generator `test-cases/Searing-Gorge/sg_cards.py` that copies the helpers of `test-cases/Loch-Modan/lm_cards.py`
as they stand (`trtwatch` for the monster-say record, `trtaccept`, the quest log read, `trtkm` (the follow with the assist),
`status_read`, `npc_info`, `aiinfo_read`, `unit_premise`, `click`, the marks and the clock `until`s, the escortee-alive premise
`MIRAN_ALIVE` renamed) and the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`,
then a plain wait).

Each card's `[card]`:
- `dungeon = "Searing Gorge"`, `family = "sg"`, `suites = ["Searing Gorge"]`, `covers = ["modules/mod-zone-searing-gorge/"]`;
- `depends` = `core:modules/mod-zone-searing-gorge/`, the rows update `rows:<stamp of sg-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`;
- `[setup]`: the Suntara cards `quests_absent = [3367, 3368]`; the Obsidion cards `quests_rewarded = [3367, 3368, 3371, 3372]`,
  `quests_absent = [3566]`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on i3 /
  w1), the recorded module defects and the lead faction line (`Lead faction: One (Alliance): both quests are Alliance only;
  Dorius is an Ironforge dwarf on the Escortee faction, the archaeologist neutral`);
- `trash`: sg-suntara and sg-suntara-lost `trash = "cleared"` with the reason (the camp's thirteen geologists and golems by one
  `.aoedamage` in Setup; the spider by leg 12 is fought on the way); the Obsidion cards `trash = "none"` with the reason (nothing
  hostile within a level 60's aggro of the archaeologist; the slavers and Blackheart 19-35 yd off are recorded if they join).

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature` (Dorius 6823 or the archaeologist
  5569), wait 8 s; the clear where needed; `TargetByName` (a frame late, then re-read); premises: the subject alive (else
  `.respawn` once as a FALLBACK, recorded, and wait 3 s), within 25 yd, not in combat; `.npc info` and `.npc aiinfo` (W2);
  `ClearTarget()`; `.gm off`, then **2 s before any `seen` / `gone` / `go+` check** (lesson (a): a GM is sent objects a player is
  not, `GameObject.cpp:1278-1284`, and they leave the client only at the next visibility pass).
- **Server-side quest premises by `.quest status <id>`** with One selected (`TargetUnit('player')`): "Quest ID: N - [COMPLETE]",
  "[INCOMPLETE]" or "[FAILED]" (`Commands.cpp:4228-4280`); never `.quest complete` as a premise (lesson (b)). The quest log read is
  the player's view beside it.
- **benilla is the client** (lesson (c)): the dialog frames, quest titles, objective and speaker texts it shows are assumptions
  until a first run records them; every quote of a text says "benilla, unverified" until then (lab point 5).
- **A chat forbid needs a chat line in its window** (lesson (d)): every step with a chat forbid ends with `gps_probe` before its
  end mark, and every window closes on that end mark.
- **No `wait_for` on a line one mode may never produce** (lesson (e)): 4393-4398, 4391, the steelshifters and the quest's
  completion never come on a rows world today, so their steps use clock windows from the act's mark (FALLBACK windows, narrowed
  from the first C++ run) and the later steps fall to cannot_judge by their premise.
- **Open ground** (lesson (f)): the hop spots are the subjects' own spots (Dorius's camp after the clear, the archaeologist); the
  run-away spot is south of the camp, away from the spider by the western slope (lab point 10).
- **Rows timing** (lesson (g)): a rows spell list ticks every 1.25-1.35 s, so OB8's windows on a rows world (after R1) are one
  tick wider than the C++ 100 ms timers need: f+7..f+11, not f+7.5..f+8.5.
- **Keep the escort's path clear** (lesson (h)): Dorius does not walk while anything fights him; One assists him at once
  (`trtkm`), and the Setup's clear removes the camp's ring.
- **A melee hold before every fight loop** (`{ melee = true }`, the Loch Modan and Thunder Bluff reviews): `wait_for` cannot face.
- **Console**: `forbid_err` from Setup, with `new_only` in the Suntara cards from the step after Dorius's first aggro (the
  DoScriptText line of item 2 is a module defect, counted, not judged; see lab point 12 for the second random text).
- **Played where a player can**: the accepts and turn-ins by the dialogs, the letter by its click (`{ click = { object_entry =
  175704 } }`), the follow by `FollowUnit`, the fights by `AssistUnit` + `AttackTarget()`, the run away by trt walk, the loot by
  the corpse's loot window.
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors).

Per card (played by One, 4.1):
- **sg-suntara** (Dorius 6823). Lead faction: One (Alliance), because 3367 is Alliance only and Dorius an Ironforge dwarf.
  - Setup: `.gm on`, `.god on`, `.go creature 6823`, wait 8 s; `.aoedamage 20000 55` (the ring of geologists and golems; recorded:
    the wire deaths), wait 3 s; `TargetByName('Dorius Stonetender')`: premises alive and within 10 yd, `.npc info` "Faction: 231."
    and "npcFlags: 2." (DO1), "Unit Flags:" recorded; `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, 2 s.
  - Accept: One opens Dorius's dialog and accepts 3367 (`trtaccept`), mark acc. Checks: `.npc info` at acc+1 with him selected
    "Faction: 10." and "npcFlags: 0." (DO2), "Unit Flags:" recorded (DO2, 4096 expected); his first wire move in acc+2..acc+8
    (DO3, the premise of every later step); a shot at acc+2 (he stands).
  - Walk (premise: Dorius moving): `FollowUnit('Dorius Stonetender')` with `trtkm(true)` (assist him whenever he is in combat),
    the melee hold first. Read the quest log every 5 s: forbid "3367 failed" for the step; Dorius alive at every read (premise of
    the later steps). Recorded: every wire `attack start by <entry> on ` (DO4), the console count of "could not find text entry
    -100099" (DO5, C++ only). The step ends at the Ambush mark.
  - Ambush: an `until` on the client's unit scan for "Dark Iron Steelshifter" (or acc+260), mark amb. Checks: four wire `seen
    8337` in amb-1..amb+2 (DO8); four `attack start by 8337 on ` in amb..amb+4, the target recorded (DO8). One kills them
    (`trtkm`), mark k at the fourth death; Dorius alive at k (premise); his wire move again in k..k+8 (DO4).
  - End: One follows on (`trtkm`); an `until` on "3367 complete" in the quest log (or k+260), mark h. Checks: the quest log's 3367
    complete in k+130..k+260 (DO9); `.quest status 3367` "[COMPLETE] - Rewarded: No" at h+2 (DO9); `TargetByName('Dorius
    Stonetender')` at h+2 recorded (DO10, not selectable expected); a shot at h+2 (DO10, lying).
  - Letter (GM off since Setup): wire `go+ 175704` in h-1..h+4 (DO11; red on C++ until item 1 is fixed). Premise: the letter
    seen. One clicks it (`{ click = { object_entry = 175704 } }`), turns 3367 in, accepts 3368 (`trtaccept`), mark r. Checks:
    `.quest status 3367` "Rewarded: Yes" at r+2; `.quest status 3368` "[INCOMPLETE]" or "[COMPLETE]" recorded; the bag scan's
    count of 10443 is 1 (DO13).
  - Gone: One waits by point 33. Checks: wire `gone 8284` in h+28..h+42 (DO14); `gps_probe` before the end mark.
- **sg-suntara-lost** (Dorius 6823). Lead faction: One (Alliance), the same reason.
  - Setup: as sg-suntara's.
  - Accept: as sg-suntara's (DO2, DO3, mark acc).
  - Away (premise: Dorius moving): at acc+4 One runs (trt walk, run mode) south from the camp to a spot about 150 yd off
    (candidate -7020 -1900, the z from the map; lab point 10; `.go xyz` to it as the FALLBACK if the walk fails), mark l at
    arrival. Checks: the quest log's 3367 failed in l..l+15, mark f; `.quest status 3367` "[FAILED]" at f+1 (DO15). Forbid
    "3367 complete" for the step; `gps_probe` before the end mark.
  - Back: One walks back to the camp (trt walk; `.go xyz` FALLBACK), mark b within 20 yd of the spawn. Checks: forbid wire `seen
    8284` in b..b+10 (DO15: home and gone at the fail). Cleanup (not judged): One abandons the failed 3367.
- **sg-obsidion** (Obsidion 5799, the archaeologist 5569). Lead faction: One (Alliance), because 3566 is Alliance only; the
  archaeologist is neutral to all.
  - Setup: `.gm on`, `.god on`, `.go creature 5569`, wait 8 s; `TargetByName('Obsidion')`: alive (else the `.respawn` FALLBACK),
    not in combat, `.npc info` "Faction: 14." (OB1), "Unit Flags:" recorded; `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, 2 s.
  - Accept: One opens the archaeologist's dialog and accepts 3566 (`trtaccept`), mark acc; `trtwatch()` armed. Checks: wire
    `seen 8421` in acc..acc+2 (OB2, the premise of the later steps).
  - Talk: clock `until` acc+38. Checks: 4393 in acc+4..acc+7, 4394 in acc+10..acc+13, 4395 in acc+16..acc+19, 4396 in
    acc+22..acc+25, 4397 in acc+28..acc+31, 4398 in acc+34..acc+37 (OB3, monster-say record, speaker recorded); the count of
    4399 recorded (OB4). At acc+38: `TargetByName('Lathoric the Black')` found; `.npc info` "Entry: 8391." and "Faction: 54."
    (OB5); `ClearTarget()`.
  - Start: clock `until` 4391 heard or acc+46, mark f. Checks: 4391 in acc+40..acc+44 (OB6); wire `attack start by 8400 on ` and
    `attack start by 8391 on ` in f-1..f+3, the targets recorded (One expected, OB6); `.npc info` on Obsidion at f+2 "Unit
    Flags:" recorded (OB6); the count of 4392 in f..f+8 recorded (OB4); `gps_probe` before the end mark.
  - Fight: the melee hold, `TargetByName('Obsidion')`, `AttackTarget()`, an `until` f+32 re-engaging after each knock. Checks:
    the first wire cast of 12734 by 8400 in f+7..f+11 and the second in f+15..f+19; the first 10101 by 8400 in f+11..f+15
    (OB8); the counts in f..f+32 recorded.
  - Kill: One kills Lathoric, then Obsidion (`AssistUnit` off, `AttackTarget()` on each), marks k1, k2 at the deaths (premise of
    Loot; the time recorded, lab point 9). Any other attacker (slaver, Blackheart) recorded.
  - Loot: One loots both corpses. Checks: the quest log's 3566 complete; `.quest status 3566` "[COMPLETE] - Rewarded: No"
    (OB14).
- **sg-obsidion-reset** (Obsidion 5799, the archaeologist 5569). Lead faction: One (Alliance), the same reason.
  - Setup: as sg-obsidion's.
  - Accept: as sg-obsidion's (OB2, mark acc).
  - Start: as sg-obsidion's (OB6, mark f), without the text checks.
  - Evade: at f+5, `.gm on` (One untargetable: Obsidion and Lathoric lose their target), mark e. Checks: wire `gone 8391` in
    e..e+3 (OB11); at e+3 `TargetByName('Obsidion')`, `.npc info` "Unit Flags:" recorded (768 expected, OB11) and not in combat.
    `.gm off`, 2 s.
  - Again: One abandons 3566 (the quest log), opens the archaeologist's dialog and accepts 3566 again, mark acc2. Checks: wire
    `seen 8421` in acc2..acc2+2 (OB11: the event can start again).
  - Clean (not judged): clock `until` the second start (acc2+46, the attack seen), then `.gm on` (the evade), wait 3 s, `.gm
    off`; One abandons 3566.
- **sg-archaeologist** (the archaeologist 5569, Obsidion 5799). Lead faction: One (Alliance), the same reason.
  - Setup: as sg-obsidion's.
  - Alive: One opens the archaeologist's dialog (premise: Obsidion alive). Checks: 3566 listed (AR1; benilla's frame recorded:
    the quest details or a list); the dialog closed.
  - Dead: `.gm on`, `TargetByName('Obsidion')`, `.die` (the premise, recorded `died=gm`), `ClearTarget()`, `.gm off`, 2 s;
    premise: Obsidion dead. One opens the archaeologist's dialog. Checks: 3566 **not** listed (AR2; expect_fail on i3 / w1 by
    R1); the frame and the greeting recorded. Cleanup (not judged): none (Obsidion back after 500 s; the next card's FALLBACK).

## 6. Open checks (the lab, read-only)

Eleven points (ten SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2, 3, 5 and 6 decide whether a world can run the cards.

1. The templates as each world has them (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_min`, `faction`, `npc_flags`, `unit_flags`, `speed_walk`, `rank`, `spell_list_id`, `gossip_menu_id`, `ai_name`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (8284, 8337, 8391, 8400, 8417, 8421, 8256);
   ```
   Expected: as `w0510` (sources list): 8284 faction 231, `npc_flags` 2, `unit_flags` 4866, `flags_extra` 1572864, '',
   'npc_dorius_stonetender'; 8400 faction 14, 768, spell list 84000, 'EventAI', `flags_extra` 2, 'npc_obsidion'; 8417 faction
   120, 'npc_dying_archaeologist'; 8421 and 8391 768, no script.
2. The spawns (1.2, DO14, OB13):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (8284, 8337, 8391, 8400, 8417, 8421);
   SELECT * FROM `creature_addon` WHERE `guid` IN (6823, 5799, 5569);
   SELECT COUNT(*) FROM `gameobject` WHERE `id` = 175704;
   ```
   Expected: as `cre:58`: 6823 and 5799 respawn 500, 5569 30; no 8337, 8391 or 8421 spawn; addon stand state 7 for all three; no
   175704 spawn.
3. The C++ path (DO3-DO14):
   ```sql
   SELECT COUNT(*), MIN(`pointid`), MAX(`pointid`), SUM(`waittime`) FROM `script_waypoint` WHERE `entry` = 8284;
   SELECT `pointid`, `location_x`, `location_y`, `location_z`, `waittime`, `point_comment` FROM `script_waypoint` WHERE `entry` = 8284 AND (`waittime` > 0 OR `pointid` IN (1, 20, 33));
   SELECT * FROM `script_escort_data` WHERE `creature_id` = 8284;
   ```
   Expected: 34, 0, 33, 43000; 0 (3000, 'stand up'), 19 (10000, 'stop'), 20 ('ambush'), 33 (-6389.78 -1986.54, 30000); no escort
   data row.
4. The texts (DO5, OB3-OB6):
   ```sql
   SELECT `entry`, `male_text`, `chat_type`, `language_id` FROM `broadcast_text` WHERE `entry` BETWEEN 4391 AND 4399;
   SELECT * FROM `script_texts` WHERE `entry` IN (-1000993, -1000994);
   ```
   Expected: as `bt:49` (says, language 0; 4399 an emote); no `script_texts` row (item 2).
5. Nothing else moves or scripts them, and R1's range is free (D1-D16, 1.8):
   ```sql
   SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` IN (8284, 8400, 8421, 8391);
   SELECT COUNT(*) FROM `creature_movement` WHERE `id` IN (6823, 5799, 5569);
   SELECT `id`, `creature_id`, `event_type`, `event_param1`, `event_param2`, `event_param3`, `event_param4`, `action1_script` FROM `creature_ai_events` WHERE `creature_id` IN (8284, 8337, 8391, 8400, 8417, 8421);
   SELECT `id`, `command`, `datalong`, `target_type` FROM `creature_ai_scripts` WHERE `id` = 840001;
   SELECT * FROM `creature_spells` WHERE `entry` = 84000;
   SELECT `id`, `command` FROM `quest_start_scripts` WHERE `id` IN (3367, 3566);
   SELECT `id`, `command` FROM `quest_end_scripts` WHERE `id` IN (3367, 3368, 3566);
   SELECT COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 5100001 AND 5100099;
   SELECT COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 5100001 AND 5100099;
   SELECT COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 5100001 AND 5100099;
   SELECT `condition_entry`, `type`, `value1`, `value2`, `flags` FROM `conditions` WHERE `condition_entry` IN (230121, 230126, 230130, 999);
   ```
   Expected: 0, 0; 840001 only (8400, RANGE 9, 0-5 yd, 15000-21000); 840001 = CAST_SPELL 15, 10101, target 1; 84000 = 12734,
   7-11 / 12-16 s; none; none; 0, 0, 0 (the R1 range free); 230121 = (62, flags 3), 230126 = (25, 2, 100), 230130 = (25, 1, 0)
   where a shared package is applied, 999 = the source not in combat.
6. The quests and their givers (Q1-Q3, AR1, AR2):
   ```sql
   SELECT `entry`, `Title`, `MinLevel`, `QuestLevel`, `Type`, `RequiredRaces`, `QuestFlags`, `SpecialFlags`, `PrevQuestId`, `NextQuestInChain`, `LimitTime`, `SrcItemId`, `ReqItemId1`, `ReqItemId2`, `RequiredCondition`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (3367, 3368, 3371, 3372, 3566);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (3367, 3368, 3371, 3372, 3566);
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (3367, 3368, 3371, 3372, 3566);
   SELECT `id`, `quest` FROM `gameobject_questrelation` WHERE `quest` IN (3367, 3368);
   SELECT `id`, `quest` FROM `gameobject_involvedrelation` WHERE `quest` IN (3367, 3368);
   ```
   Expected: as `w0507`, `w0516` (3367 flags 2, special 2; 3566 prev 3372, `RequiredCondition` 0; start scripts 0); the givers and
   enders of `rel` (the letter 175704 ends 3367 and gives 3368).
7. The letter (DO11, DO13):
   ```sql
   SELECT `entry`, `type`, `displayId`, `name`, `faction`, `flags`, `data0`, `data1`, `data2` FROM `gameobject_template` WHERE `entry` = 175704;
   ```
   Expected: as `got`: type 2, faction 1, flags 4, `data0` 43, `data1` 2720.
8. The factions (DO2, DO4, OB6, 4.1):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask`, `enemy_faction1`, `friend_faction1` FROM `faction_template` WHERE `id` IN (10, 14, 54, 120, 231, 575);
   ```
   Expected: as `fac`: 54 and 575 hostile to mask 1, so to 10 (our mask 3).
9. The drops (OB14):
   ```sql
   SELECT `entry`, `item`, `ChanceOrQuestChance` FROM `creature_loot_template` WHERE `entry` IN (8400, 8391) AND `item` IN (10446, 10447);
   ```
   Expected: (8400, 10446, -100), (8391, 10447, -100).
10. The hostiles around the camp and Obsidion (1.2, the clear, lab points 3 and 7):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `wander_distance` FROM `creature` WHERE `map` = 0 AND `position_x` BETWEEN -7070 AND -6940 AND `position_y` BETWEEN -1810 AND -1690;
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `wander_distance` FROM `creature` WHERE `map` = 0 AND `position_x` BETWEEN -6520 AND -6420 AND `position_y` BETWEEN -1300 AND -1200;
   ```
   Expected: the camp's thirteen geologists and golems (`near`), respawn 500 s; at Obsidion the slaves, slavers 6774 / 6778,
   Blackheart 86603 and the worker 5677.
11. Config and log (W1, DO5): in each world's last startup log the module line (`ldr`) and any line naming the scripts or the path:
   `grep -n -E "mod-zone-searing-gorge|npc_dorius_stonetender|npc_obsidion|npc_dying_archaeologist|script_waypoint|-100099" Server.log DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. The clear: what `.aoedamage 20000 55` from Dorius's spot kills (the wire deaths), that Dorius is untouched ("Faction: 231."
   after it), and whether any camp unit survives (out of range by height).
2. The escort's timing: Dorius's walk speed on the wire, acc to the steelshifters (about 145 s plus fights) and k to point 33
   (about 155 s); narrow the FALLBACK windows from the first C++ run and set the card's timeout (about 480 s).
3. The fights on the way: which hostiles attack Dorius after the clear (the spider 5696 by leg 12 expected) and how long each holds
   the walk (lesson (h)); whether One is ever attacked alone (DO7).
4. The letter: with GM off, whether `go+ 175704` comes at all on a C++ world (item 1 says no), and whether `.gm on` shows it (it
   should). After the module fix: the letter seen, clickable, the quest frame offers the turn-in.
5. The monster-say record: the texts as One hears them (4393-4398 by "Dorius", 4391 by "Lathoric the Black"), the speaker names;
   the archaeologist's dialog frames on both paths (AR1, AR2). Set the quotes from the first runs and drop "unverified".
6. The entry change on the client: whether benilla names the summon "Lathoric the Black" after `UpdateEntry` (OB5's
   `TargetByName`), and whether the wire logs a new `seen 8391` at the change.
7. The fight: the wire forms of the casts of 12734 and 10101; Knock Away's throw distance; whether a slaver, Blackheart or a worker
   joins.
8. `.npc aiinfo`'s class strings per world (namespace `mod_zone_searing_gorge`, MSVC `struct ` prefix) and the EscortAI line
   (`ScriptedEscortAI.cpp:550-555`): set the expects from the first runs. The exact "Unit Flags:" values before, during and
   after (DO1, DO2, OB1, OB6, OB11).
9. The kill time of Lathoric and Obsidion by One with god mode on (14652 + 20514 hp of elites); if over 6 min, DECISIONS 3.
10. The way away: whether -7020 -1900 is reachable on foot, open ground, and 100 yd past Dorius when One gets there; the delay
    from arrival to the fail (the 5 s check).
11. The respawns, if anyone waits: Dorius and Obsidion about 500 s, both lying.
12. The console: how many "DoScriptText with source entry 8284 ... could not find text entry -1000993." / "-1000994." lines a run
    writes (one per Dorius aggro, the text chosen at random), and whether both texts appear before the `new_only` windows open; if
    not, the card's first `new_only` step moves after the ambush.

## 8. Coverage check (Opus, 2026-11-14)

Independent inventory of the module (3 names, 5 hooks, 363 + 22 lines of C++, the README and the conf) against the world rows on
fork/1181dev cd020242e and the escort base.

### 8.1 Every row to its card

Read by a card: W2 (all); DO2, DO3 (both Suntara cards); DO4, DO8, DO9, DO10, DO11, DO14, DO13 (sg-suntara); DO15
(sg-suntara-lost); OB2, OB6 (sg-obsidion, sg-obsidion-reset); OB3, OB5, OB8, OB14 (sg-obsidion); OB11 (sg-obsidion-reset); AR1, AR2
(sg-archaeologist).

Recorded only: DO5 (sg-suntara), OB4 (sg-obsidion).

No card: M: W1 (log read, 6.11); E: DO1, OB1 (premises), DO6, OB9, OB10, AR4, Q1, Q2, Q3; U: W3, DO7, DO12, DO16, DO17, DO18,
OB7, OB12, OB13, OB15, OB16, AR3.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/sg-module`). Item 1 breaks the quest chain for every player on a
C++ world and is proven from the code (A16: the C++ is wrong); the rest are notes or clean-ups that need a decision before any
change.

1. **High.** `sg:100`: `SummonGameObject(175704, ..., 120000, true)`. The respawn time is in seconds (`GameObject.h:738-742`), and
   `attach` skips `SetSpawnedByDefault(false)` (`Object.cpp:2297-2300`), so the letter is a spawned-by-default object with a
   running 120000 s timer: **despawned** (`GameObject.h:748-753`) until the timer runs out about 33.3 h later
   (`GameObject.cpp:480-530`). A player is not sent it (`GameObject.cpp:1278-1284`): 3367's only ender is invisible, 3367 cannot
   be turned in, and 3368, 3371, 3372 and 3566 are out of reach. A GM sees it, so a GM test passes (lesson (a)). It stays attached
   to Dorius, who never leaves the world (`DisappearAndDie` keeps the unit, `Creature.cpp:3435-3449`; attached objects go only
   with the unit, `Unit.cpp:4737-4749`), so every escort adds one more, each appearing 33 h later. Fix: `SummonGameObject(175704,
   ..., 120, false)`: visible at once, gone after 120 s (`GameObject.cpp:517-521`), the evident intent.
2. **Low.** `sg:75-78`: Dorius's `Aggro` says -1000993 or -1000994, which exist in no `script_texts` (`stx`). Every aggro writes
   "DoScriptText with source entry 8284 (TypeId=3, guid=6823) could not find text entry -100099x." to the console
   (`ScriptMgr.cpp:5726`) and says nothing; with the camp's ring and the spider that is several red lines per escort. Fix: drop the
   override (no line), or add two texts from a known source (none in the repo).
3. **Low.** `sg:239-256`: the talk covers 4391..4398 only, so the emote 4399 ("%s's laughter trails off...") is never said, and
   4392 ("Obsidion rise and serve your master!") is never said either: the fight starts in the tick that makes 4392 the next text.
   Fix: an explicit sequence (4393-4398, 4399, the change to 8391, 4391, 4392, then the attack), each 6 s apart.
4. **Low.** `sg:256-274`, `sg:246-249`: at the start the first listed player found on the map is attacked; a GM or dead player is
   refused (`Unit.cpp:5124-5129`), the loop has already broken, 4392 comes 6 s later, the next text goes to 4403 and nothing more
   happens: Obsidion stands, IMMUNE_TO_NPC off, until Lathoric's 180 s timer removes him and `SummonedCreatureDespawn` resets the
   event (`sg:213-217`). Fix: try every listed player that `Attack` accepts; if none, `Reset` at once.
5. **Low.** `sg:311-334`: the accept hook cannot refuse a quest (the core adds it before the hook and ignores the value,
   `Player.cpp:14932-15005`), so with no living Obsidion the player holds 3566 with no event, against the comment `sg:331`; with
   the event running for another player, the quest is taken and he is not in the list; `!Obsidion->IsAlive()` (`sg:319`) is dead
   code; a grouped player is pushed twice (`sg:322-327`). Fix: gate the take by data (R1's `RequiredCondition`, which also
   hides the "!"), drop the dead test and the double push, correct the comment.
6. **Trivial.** `sg:111-117`: Dorius replaces `UpdateEscortAI` with melee only, dropping the base's "nearby hostiles attack a
   passive escort" (`ScriptedEscortAI.cpp:353-359`); his `Reset` is empty (`sg:56`). No visible effect: on faction 10 the hostiles
   attack him by sight anyway. Fix: call the base, or a comment.
7. **Low, group only.** `sg:95-96` then `swp` (30000 at point 33): the credit completes 3367 for the group, and then every member
   counts as lost (`ScriptedEscortAI.cpp:226-229`); within the 30 s wait the 5 s check calls `JustDied` (no effect: only
   INCOMPLETE fails, `Player.cpp:15994-16008`) and `ResetEscort`: Dorius is teleported home and gone at once. The letter is
   already out. Solo is clean (the cards play solo). Fix: as Loch Modan's item 3 (the credit at the path's end, or keep the
   escort once the quest is complete).
8. **Doc.** `sg:17-26`: the SDComment ("Lothos Riftwaker teleport to Molten Core") and the ContentData (`npc_zamael_lunthistle`)
   name nothing in this file; the three real names are missing. `sg:336-339`: `GetAI_npc_dorius` builds Obsidion's AI. Fix:
   rewrite the header, rename the function.
9. **Doc.** `readme`: "the core gives the creatures their `ai_name`". Dorius and the archaeologist have `ai_name` '', Obsidion
   'EventAI' and stays immune, and nothing starts either quest's script, so an unloaded module leaves 3367 and 3566 impossible.
   Fix: say so, and name R1 once it exists.

A core note (not counted, not this module's): `ScriptedEscortAI.cpp:574` reads `GetPosition(fPosX, fPosY, fPosY)` (Loch Modan's
note; only the error branch for a combat start more than 1000 yd away).

Rows defects: **1**, in one rows wip package `sg-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). The ids:
**5100001-5100099**, Searing Gorge's reserved block (the zone id 51 times 100000 plus n): no `\b510[0-9]{4}\b` in `sql/`,
`modules/` or `src/` on fork/1181dev, and no range in any `test-cases/*/SHEET.md` on fork/tc/cards-new-way overlaps it (Loch Modan
3800001-3800099, Teldrassil 3568001-3568099, Thunder Bluff 3057001-3057099, Undercity 1018101-1018199, Western Plaguelands
2800001-2800099, Silverpine's and the reserved Ironforge 5200001-5200099 and Westfall 5400001-5400099 all lie elsewhere). The map
events **5100020** (the escort) and **5100040** (Obsidion's event); the quest start scripts **3367** and **3566** (no
`quest_start_scripts` row exists for either); every id stays at or below 16777215 (`generic_scripts.id` / `condition_entry` are
mediumint). One dated update in `sql/database_updates/world/` (the next free stamp at build time, after 20261111220000), a copy in
`sql/d6/searing_gorge_as_rows.sql` and its restore file (which also puts back Obsidion's two old rows); each id deleted before it
is inserted, each statement guarded by `WHERE EXISTS (... entry 8284 AND script_name = 'npc_dorius_stonetender')` (or 8400 /
'npc_obsidion' for Obsidion's rows), the shared conditions by `INSERT IGNORE`. Described here in prose; the SQL is the wip step's.
The model is `sql/d6/loch_modan_as_rows.sql` (an escort started by a quest accept, ids in one block).

- **R1 (high): neither quest has rows** (D1-D4, D7, D9-D13; D5, D14-D16 per their decisions). The package:
  1. Dorius 8284 and Obsidion 8400 get `ai_name` 'EventAI' (Obsidion has it already; inert on a C++ world, 1.8).
  2. Quest 3367 gets `StartScript` 3367. Its `quest_start_scripts` 3367: end the script on the shared 230121 ("the C++ runs"),
     while 5100020 already runs, and while Dorius is in combat (`Start`'s refusals); STAND_STATE 28 stand; SET_FACTION 22 10,
     restored at respawn; MODIFY_FLAGS 4: remove SPAWNING | IMMUNE_TO_PLAYER | IMMUNE_TO_NPC (0x302) and the npc flags to 0;
     START_MAP_EVENT 61 5100020 (no time limit) with the failure condition "Dorius dead, or the starter dead or beyond 100 yd while
     Dorius is out of combat" (an OR of 230130 and an AND of 230126 with 999, as Loch Modan's) and the failure script 5100021;
     SET_RUN 25 0 (walk); START_WAYPOINTS 60 on his own `creature_movement_template` (DO2, DO3).
  3. `creature_movement_template` 8284: the 34 points of `swp` as points 1-34, waits 3000 at 1, 10000 at 20, 30000 at 34.
  4. The points' events (EventAI MOVEMENT_INFORM 29 under condition 5100004 = MAP_EVENT_ACTIVE 36 5100020; the inform key is the
     point less one, a wip check): point 21 (the C++ point 20): four TEMP_SUMMON_CREATURE 10 of 8337 at 15 yd at the four compass
     points, timed-or-dead despawn 60 s, each ATTACK_START 26 on Dorius (DO8). Point 34 (the C++ point 33): QUEST_EXPLORED 7 for
     3367 with the group flag (DO9); MODIFY_FLAGS: dynamic DEAD | TAPPED and NOT_SELECTABLE on; STAND_STATE 28 dead (DO10);
     SUMMON_OBJECT 76 175704 at (-6386.89, -1984.05, 246.73) with respawn time 120 (unattached: visible, gone after 120 s,
     `ScriptCommands.cpp:3261`; DO11, DECISIONS 1). After the 30 s wait: the flags back (ResetCreature's set), the quest giver flag,
     END_MAP_EVENT 62 5100020 in success, DESPAWN_CREATURE 18 (back after 500 s, DO14).
  5. The failure script 5100021: FAIL_QUEST 70 for 3367 (the group's incomplete holders), the quest giver flag back, he
     disappears (the C++ puts him home first; a despawn and the respawn at his spawn give the same, DO15).
  6. No aggro line (D6: the C++ says nothing).
  7. The assist (D9): a repeating timer event on 8284 under 5100004, out of combat, every 1 s: ASSIST_UNIT 72 with the escort's
     player as target (as Loch Modan's item 9).
  8. Quest 3566 gets `StartScript` 3566 and `RequiredCondition` 5100002 = NEARBY_CREATURE 20 (8400, 166 yd, alive) on the player
     (AR2, AR3; D13, D16; 1.8). Its `quest_start_scripts` 3566: end on 230121 (the archaeologist's script runs); end while 5100040
     runs (OB15); then START_MAP_EVENT 61 5100040 on Obsidion (no time limit; the failure condition "no 8391 or 8421 within 60 yd
     of Obsidion while he is out of combat" and the failure script 5100042, the reset of OB12); TEMP_SUMMON_CREATURE 10 of 8421 at
     (-6460.25, -1244.86, 180.36, o 3.04), timed-or-dead despawn 180 s (OB2); then the talk by the summon as a buddy, by delays
     from the accept: 4393 at 5 s, 4394 at 11, 4395 at 17, 4396 at 23, 4397 at 29, 4398 at 35 (OB3); UPDATE_ENTRY 27 to 8391 at 35
     (OB5); 4391 at 41; then in the same second the start (OB6): Obsidion STAND_STATE 28 stand, MODIFY_FLAGS remove 768,
     ATTACK_START 26 on the player; Lathoric MODIFY_FLAGS remove IMMUNE_TO_PLAYER, ATTACK_START 26 on the player. No 4399 and no
     4392 (DECISIONS 6). If the player cannot be attacked (a GM, dead): per DECISIONS 7.
  9. Obsidion's spells (D11, DECISIONS 2): `creature_spells` 84000 to Ground Smash first 8 s, repeat 8 s; `creature_ai_events`
     840001 to an in-combat timer (first 12 s, repeat 12 s, no range) casting 10101 at the victim.
  10. The evade (OB11): EventAI EVADE on 8400 under condition 5100005 = MAP_EVENT_ACTIVE 5100040: STAND_STATE dead, MODIFY_FLAGS
     set 768, DESPAWN_CREATURE of the nearest 8391 / 8421 (buddy, 60 yd), END_MAP_EVENT 62 5100040. Failure script 5100042 the
     same steps (OB12).
  11. Wip checks: the inform key; the summon's absolute compass points (`GetNearPoint` with an absolute angle) against the
     command's position modes; that a buddy found by entry 8421 is still found after UPDATE_ENTRY (search 8391 after 35 s); the
     waypoint movement resuming after a fight (DO4); `RequiredCondition` read with the player as target; on i1, that the accepts
     never start 5100020 / 5100040.
  - Not copied: the module's defects 2-7 where the rows cannot or should not (the console error; the 33 h letter, DECISIONS 1);
    the group-wide "all lost" rule (D8).
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for Dorius and Obsidion; the five cards turn green with the
  same windows and their R1 `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | DO2 on "Faction: 231." / "npcFlags: 2." (rows today); DO3 on no move; DO8 on fewer than four steelshifters or idle ones; DO9 on 3367 not complete; DO10 on Dorius still selectable; DO11 on no letter (the C++ today, item 1); DO14 on no `gone`; DO15 on a quest not failed or Dorius still there; OB2 on no 8421; OB3 on a missing or late text; OB5 on no "Lathoric the Black" or "Entry: 8421."; OB6 on no attack or a late one; OB8 on a cast outside its window; OB11 on Lathoric left or no restart; AR2 on 3566 listed (rows today); AR1 on 3566 missing |
| 2. GM-set vs played | played: the accepts, the follow and its fights, the ambush, the run away, the walks back, the letter's click and turn-in, the Obsidion fight and kill, the loot, the abandon and re-accept, the dialogs. GM-set: the hops, god mode, the camp clear (`.aoedamage`), Obsidion's death in sg-archaeologist (`.die`, its premise, not its subject), the evade's `.gm on` (its trigger; the subject is the reset), the `.respawn` FALLBACKs, the reads |
| 3. places a player cannot reach | none: the camp, the canyon path, Obsidion's dig and the south run are open ground; the hops replace the ride |
| 4. which world | `.npc aiinfo` of Dorius or Obsidion (W2) in each card's Setup |
| 5. shortcut kills | the camp's ring (trash, not a subject) and Obsidion in sg-archaeologist (the gate's premise); the steelshifters, the spider, Lathoric and Obsidion in sg-obsidion die to One's hits |
| 6. anchored windows | `acc`, `amb`, `k`, `h`, `r`, `l`, `f`, `b`, `e`, `acc2`, each set by the act and inside its step; FALLBACK clock windows only where a mode may stay silent (no `wait_for`) |
| 7. scaled | none (the full walk, the full talk, the full fight are played) |
| 8. what the card does not see | the E and U rows (section 3); the stand states (shots at acc+2 and h+2); Lathoric's melee; items 2-7 |
| 9. console errors | `forbid_err` from Setup; the Suntara cards with `new_only` after Dorius's first aggro (item 2's line counted, lab point 12); none expected in the Obsidion cards |
| 10. staleness | `depends` = `core:modules/mod-zone-searing-gorge/`, `rows:<stamp of sg-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, the camp's AoE clear first in the Suntara cards (the ring would hold the escort at its first step), `.god on`, the W2 reads; the quests by their dialogs or `quests_rewarded` |
| 12. the lead's faction | One (Alliance): both quests Alliance only, Dorius an Ironforge dwarf on the Escortee faction (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The letter (item 1, D5).
   - Default: fix the module on `fix/sg-module` before the first C++ run (`120, false`: visible, gone after 120 s), and R1 writes
     the same 120 s visible letter; sg-suntara judges the letter with no `expect_fail`.
   - Alternative: run before the fix; the Letter step is red on i1 / i2 / w2 (item 1's evidence) and the turn-in cannot_judge;
     R1 still writes the 120 s letter (the rows cannot copy an invisible one usefully).
2. Obsidion's spells on rows (D11).
   - Default: R1 rewrites spell list 84000 and EventAI 840001 to the C++ timers (8 s and 12 s, no range limit), A16.
   - Alternative: keep the rows' random timers and the 5 yd Knock Away; D11 stays open and OB8 gets per-mode windows.
3. The end of the Obsidion fight in sg-obsidion.
   - Default: a played kill of both (god mode on; the time recorded, lab point 9).
   - Alternative: 32 s of spell reads, then `.die` on both (recorded `died=gm`), the loot and 3566 complete still read.
4. The 500 s respawns (DO17, OB13).
   - Default: not read (U rows); the next card's Setup uses `.respawn` as a FALLBACK.
   - Alternative: a Back step of about 9 min in sg-suntara-lost (Dorius lying, "Faction: 231.") and one in sg-obsidion.
5. The lead faction.
   - Default: **One** (Alliance) for all five cards.
   - Alternative: Pali, the same plan; no Horde lead can take the quests.
6. The lines 4399 and 4392 on rows (item 3, D15).
   - Default: R1 copies today's C++ (neither said); the fix lands in the module and the rows together later.
   - Alternative: fix item 3 now in both (4399 after 4398, 4392 after 4391), and OB3 / OB6 windows move by 12 s.
7. The GM or dead start (item 4, D14).
   - Default: R1 attacks the starter only, and when he cannot be attacked ends the map event at once (the reset), i.e. the fixed
     behaviour; the module fix follows.
   - Alternative: copy the stall (4392 after 6 s, the reset at Lathoric's 180 s).
8. The archaeologist's gate on rows (D13, D16).
   - Default: `RequiredCondition` 5100002 on 3566 (a living Obsidion within 166 yd); it acts on both worlds (1.8), also hides the
     "!" and closes AR3.
   - Alternative: no gate on rows; D13 stays open.
9. The rows' assist breadth (D9).
   - Default: R1 assists only the escort's player (as Loch Modan); recorded in R1's header.
   - Alternative: no assist row (D9 open).
10. The lost check's shape on rows (D8).
   - Default: the map event's failure condition on the starter alone, out of combat by condition 999, as Loch Modan; the group
     case is a U row (DO18), D8 open with no card.
   - Alternative: a new core condition "every online group member of the starter dead or beyond N yd" (shared with Loch Modan,
     Redridge and Swamp of Sorrows).
11. Module defects 2-9.
   - Default: notes, except the doc items 8 and 9 and the one-line item 2 (drop the aggro call), which ride with item 1's fix.
   - Alternative: fix items 3-7 too and copy each fix to the rows in the same package.
12. The camp clear in the Suntara Setups.
   - Default: one `.aoedamage 20000 55` from Dorius's spot (the ring of thirteen); the spider by leg 12 is fought on the way.
   - Alternative: also a hop to the spider with a second clear (two hops; the walk then has no fight before the ambush).

## Counts

44 mechanic rows: M 19, E 13, U 12. 18 of the 19 M are read by a card (W2 in every Setup); W1 has none (a log read). DO13 and OB14
(E) are read too; DO5 and OB4 (E) are recorded.

| Class | Rows |
|---|---|
| M (19) | W1, W2, DO2, DO3, DO4, DO8, DO9, DO10, DO11, DO14, DO15, OB2, OB3, OB5, OB6, OB8, OB11, AR1, AR2 |
| E (13) | DO1, DO5, DO6, DO13, OB1, OB4, OB9, OB10, OB14, AR4, Q1, Q2, Q3 |
| U (12) | W3, DO7, DO12, DO16, DO17, DO18, OB7, OB12, OB13, OB15, OB16, AR3 |

D: 18:

| Class | Count | D |
|---|---|---|
| open | 1 | D8 |
| module wrong | 5 | D5, D6, D14, D15, D16 |
| rows wrong | 10 | D1, D2, D3, D4, D7, D9, D10, D11, D12, D13 |
| accepted | 0 | |
| equal on both | 2 | D17, D18 |

Module defects: 9 items: high 1 (item 1), low 5 (items 2, 3, 4, 5, 7), trivial 1 (item 6), doc 2 (items 8, 9); plus one core note
(not counted). Rows defects: 1 (R1 high). Rows wip: **needed** (R1, one package `sg-rows`, ids 5100001-5100099, map events 5100020
and 5100040, quest start scripts 3367 and 3566).

Old cards: none touch the module (the hits are other things; section 2).

Open checks: 11 (6.1-6.11).

New cards: 5, all led by One (Alliance):

| Folder | Cards |
|---|---|
| `Suntara-Stones` | sg-suntara, sg-suntara-lost |
| `Rise-Obsidion` | sg-obsidion, sg-obsidion-reset, sg-archaeologist |
