# Moonwhisper Coast (map 1, zone 5642): the audit sheet

Opus 5.5, 2026-11-14 (EPIC10 zone sheet). Same structure as `test-cases/Ironforge/SHEET.md`, `test-cases/Durotar/SHEET.md`,
`test-cases/Thunder-Bluff/SHEET.md`, `test-cases/Loch-Modan/SHEET.md` and `test-cases/Silverpine-Forest/SHEET.md`. The
owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards; measure the C++ first,
then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids
(CV3, CE11 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.6.

It covers the whole module `modules/mod-zone-moonwhisper-coast`: **three** registrations (`mw:489-499`).
- `player_moonwhisper_missing_caravans`, a `PlayerScript` on every player update (`mw:438-460`). It gives the first caravan's
  credit 51691 to a living, non-GM, non-stealthed player on Kalimdor who has quest 41970 "The Missing Caravans" incomplete and
  stands within 5 yd (2D) and 5 yd of height of a fixed point on the beach. The first caravan has no area trigger.
- `at_moonwhisper_missing_caravans`, an `AreaTriggerScript` (`mw:462-487`) on triggers 5660 and 5661: the same gate, then the
  second caravan's credit 51692 (5660) or the third's 51693 (5661), and it returns true.
- `npc_elder_starstrider`, the AI and quest-accept hook of Elder Starstrider 63083 (`mw:77-436`). Accepting 42085 "The
  Moonhoof Celebration" starts a scripted event of 138-153 s:
  - he yells, drops his npc flags and turns passive and invulnerable;
  - eight Moonhoof Celebrators 63093 appear over 0-15 s, then he emotes;
  - the Embodiment of Ancestors 63202 appears and he channels 51187 on it;
  - three celebrator says, ten ancestor lines, the ancestor's bow;
  - everything despawns and he is restored.

  Out of the event he never fights (`AttackStart` is empty, `mw:125`).

The sheet also covers the base data the script leans on: the three credit templates 51691-51693, the quests 41970 and
42081-42085, the two trigger rows, the texts 2593100-2593114, Starstrider's gossip, Torgan the Wise (41970's giver and ender) and
the Fallen Ones that stand on the caravan sites.

**Count:** 40 mechanic rows: M 23, E 9, U 8 (22 M read by the two new cards; W1 is a log read for the lab).
**Cards: 2** new (`mw-` prefix, none exist): mw-caravans, mw-celebration. No old card touches the module.
**Rows today.** On a rows world:
- 41970 can never be completed. Triggers 5660 / 5661 find no script, no `areatrigger_generic_script` and no
  `areatrigger_involvedrelation`, and nothing at all watches the first caravan's spot;
- accepting 42085 does nothing visible. Its `StartScript` 42085 names a `quest_start_scripts` id that has no row anywhere
  (`w0507:838`), and `ScriptsStart` returns silently. 42085 has no objectives, so it is complete at once and can be turned in at
  once (D9);
- Starstrider is a core default AI that fights back (D10).

**D: 14** (rows wrong 4, module wrong 1, accepted 5, equal on both 4). **Module defects: 7 items** (medium 1, low 4, trivial 1,
doc 1). **Rows defects: 1** (R1, high: the three caravan credits and the whole celebration; a rows wip package specified in
8.2, free id block **6300001-6300099**).

**Lead faction (4.1):** both cards play **Orko** alone (Horde). 41970 and 42085 are Horde quests (`RequiredRaces` 434), and
Torgan and Starstrider are Thunder Bluff's (faction 104, hostile to the Alliance). Neither card needs a second player.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.

Sources:

- **C++** = `modules/mod-zone-moonwhisper-coast/` on fork/1181dev **ad8d142a7**, read by `git show`. This worktree is
  tc/mw-sheet off fork tc/cards-new-way 4c46b6748. The module's last change is bfc12d0a1. 523 lines of C++ in all:
  - `mw` = `src/moonwhisper_coast.cpp` (501), namespace `mod_zone_moonwhisper_coast` (`mw:7`):
    - enum `mw:11-29`: `QUEST_MOONHOOF_CELEBRATION` 42085; `NPC_ELDER_STARSTRIDER` 63083, `NPC_MOONHOOF_CELEBRATOR` 63093,
      `NPC_EMBODIMENT_OF_ANCESTORS` 63202; `SPELL_TARGETED_ARCANE_CHANNELING` 51187; texts 2593100 (the gather yell), 2593101
      (the prepare emote), 2593102-2593104 (the celebrators), 2593105-2593114 (the ancestor); `SUMMON_EVENT_LIFETIME` 3 min;
    - enum `mw:31-45`: `QUEST_THE_MISSING_CARAVANS` 41970; `MAP_KALIMDOR` 1; triggers 5660 / 5661; credits 51691 / 51692 /
      51693; `FIRST_CARAVAN_CHECK_RADIUS` 5;
    - `firstCaravanPosition` `mw:55` (8495.277, -5853.271, 0.196963);
    - `aCelebratorPositions` `mw:63-73`: eight points 8307-8322, -5285 to -5309, z 46.6-49.0, 9.9-20.0 yd from the ancestor's
      point;
    - `ancestorPosition` `mw:75` (8327.3, -5299.56, 46.6297, o 2.854), 7.1 yd from Starstrider;
    - `npc_elder_starstriderAI` (`ScriptedAI`) `mw:77-420`:
      - `Reset` `mw:105-123`: restores him if an event was running, despawns the summons, clears the state and stores his npc
        flags and react state;
      - `AttackStart` empty `mw:125`;
      - `StartEvent` `mw:127-163`: returns if an event runs; npc flags 0 (`mw:140`), `MakePassiveAndInvulnerable` on himself,
        `MonsterYell(2593100)` (`mw:142`); eight pending spawns at `urand(0, 15000)` ms each (`mw:146`), sorted and turned
        into relative delays;
      - `UpdateAI` `mw:165-208`: returns when no event runs (so no melee ever); the phases 1-10 on one timer;
      - `SpawnCelebrators` `mw:210-236`: `SummonCreature(63093, ..., TEMPSUMMON_MANUAL_DESPAWN, SUMMON_EVENT_LIFETIME)`, each
        made passive and invulnerable; after the eighth `MonsterTextEmote(2593101)` (`mw:229`), then 8 s;
      - `SpawnAncestor` `mw:238-248`: 63202 at `ancestorPosition`, the same summon type, passive and invulnerable, then 1 s;
      - `StartChanneling` `mw:250-257`: `CastSpell(ancestor, 51187, false)`, then 1 s;
      - `SayRandomCelebratorLine` `mw:259-266`: phases 4-6, a random one of his own summons says `urand(2593102, 2593104)`,
        1 s apart;
      - `SayAncestorLine` `mw:268-301`: 2593105 first, then 10 s; then 2593105 + index, 2593107 as a text emote
        (`mw:286-287`), the rest as says, with `aLineDelays[] = {10000, 10000, 5000, 15000, 10000, 15000, 10000, 15000, 8000}`
        (`mw:293`; index 0 is never read); after 2593114, 8 s;
      - `BowAncestor` `mw:303-310`: the ancestor's `EMOTE_ONESHOT_BOW`, then 10 s;
      - `EndAncestor` `mw:312-323`: the ancestor despawns, the channel is interrupted, the celebrators are shuffled, then 1 s;
      - `DespawnNextCelebrator` `mw:325-341`: one celebrator a second, then `FinishEvent`;
      - `FinishEvent` `mw:343-363`: the accepting player, found anywhere on the map, gets `CompleteQuest(42085)` only if it is
        INCOMPLETE (`mw:346-349`); restore; despawn;
      - `MakePassiveAndInvulnerable` `mw:365-370`: `REACT_PASSIVE`, npc flags 0, `IMMUNE_TO_PLAYER | IMMUNE_TO_NPC |
        NON_ATTACKABLE_2 | PACIFIED`;
      - `RestoreStarstrider` `mw:372-378`; `GetAncestor` `mw:380-383`; `GetRandomCelebrator` `mw:385-398`;
        `RandomizeCelebratorDespawnOrder` `mw:400-407`; `DespawnSummons` `mw:409-419`;
    - `GetAI_npc_elder_starstrider` `mw:422-425`;
    - `QuestAccept_npc_elder_starstrider` `mw:427-436`: only for 42085, `StartEvent`, returns true;
    - `player_moonwhisper_missing_caravans` `mw:438-460`: returns unless map 1, alive, not GM and not stealthed (`mw:445`);
      unless 41970 is INCOMPLETE (`mw:448`); unless `|z - 0.197| <= 5` (`mw:451-453`) and `GetDistance2d <= 5` (`mw:455`);
      then `KilledMonsterCredit(51691)` (`mw:458`) on every update while inside;
    - `at_moonwhisper_missing_caravans` `mw:462-487`: false unless alive, not GM and not stealthed (`mw:469-470`) and 41970
      INCOMPLETE (`mw:473`); 5660 gives 51692 and returns true (`mw:477-479`); 5661 gives 51693 and returns true
      (`mw:480-482`); any other id returns false;
    - `AddSC_moonwhisper_coast` `mw:489-499`: the two script objects and the legacy `Script` "npc_elder_starstrider" with
      `GetAI` and `pQuestAcceptNPC`.
  - `ldr` = `src/mod_zone_moonwhisper_coast_loader.cpp` (22): `mod-zone-moonwhisper-coast.Enable`, default true (`ldr:15`);
    off logs "[mod-zone-moonwhisper-coast] disabled by mod-zone-moonwhisper-coast.Enable -- no script registered" (`ldr:17`);
    on logs "[mod-zone-moonwhisper-coast] Moonwhisper Coast's scripts registered from the module" (`ldr:21`).
  - `conf` = `conf/mod-zone-moonwhisper-coast.conf.dist`: `Enable = 1` (`conf:12`).
  - `readme` = `README.md`: "the names find no script, and the core gives the creatures their `ai_name`" (`readme:15`).
- **Core** (fork/1181dev ad8d142a7):
  - `MiscHandler.cpp:770-830` (the trigger handler): dropped while taxi-flying or for an id not in `areatrigger_template`;
    `IsPointInAreaTriggerZone` with 5 yd of slop; `sScriptMgr.OnAreaTrigger` (true ends it); else
    `StartAreaTriggerGenericScripts`; then the quest explore, tavern and teleport rows.
  - `ScriptMgr.cpp`:
    - `:3555-3565` `LoadQuestStartScripts` (an id that is no quest logs an error);
    - `:3784-3811` `LoadAreaTriggerScripts` (a trigger not in `areatrigger_template` is skipped);
    - `:3901-4060` `map_player_script`: events 0 enter, 1 leave, 2 tick (`interval` ms, above 0); flags 0x1 alive only, 0x2 not
      GM, 0x4 first only; the condition with the player as source and target.
  - `ScriptMgr.h`:
    - `:79-160` the commands: TALK 0 (dataint-dataint4 random texts), EMOTE 1, MODIFY_FLAGS 4, INTERRUPT_CASTS 5,
      QUEST_EXPLORED 7, KILL_CREDIT 8, TEMP_SUMMON_CREATURE 10, CAST_SPELL 15, DESPAWN_CREATURE 18, SET_REACT_STATE 59;
    - `:1264-1273` the data flags;
    - `:2267-2340` the target types: NEAREST_CREATURE_WITH_ENTRY 8, RANDOM_CREATURE_WITH_ENTRY 26.
  - `Player.cpp`:
    - `:1949-1952` (the `PlayerScript` update hook);
    - `:14701-14710` `CanAddQuest` (no previous-quest check);
    - `:14712-14783` `CanCompleteQuest` (no objectives and no `SpecialFlags` 2: complete at once);
    - `:14989-15003` `AddQuest`: `OnQuestAccept`, then always the quest's `StartScript` with the giver as source and the
      player as target;
    - `:15048` `FullQuestComplete`.
  - `QuestHandler.cpp:161-190`: the accept, then `CanCompleteQuest` -> `CompleteQuest` (`:189-190`).
  - `Map.cpp`: `:2849-2854` (`ScriptsStart` returns silently for a missing id); `:2881` (steps scheduled at game time +
    `delay`, whole seconds).
  - `Conditions.h`:
    - QUESTTAKEN 9 (`:80-83`, value2 1 = incomplete);
    - DISTANCE_TO_POSITION 54 (`:243-248`);
    - SCRIPT_LOADED 62 (`:273-276`);
    - DISTANCE_2D_TO_POSITION 66 (`:285-291`, `IsWithinDist2d` with the bounding radius, as `GetDistance2d`);
    - POSITION_Z 68 (`:299-304`);
    - HAS_AURA_TYPE 77 (`:345-348`);
    - AND -1. `HasStealthAura` is `HasAuraType(SPELL_AURA_MOD_STEALTH)`, aura type 16 (`Unit.h:673`).
  - `CreatureAISelector.cpp:37-95`: the script's `GetAI` first, then `ai_name`, then the permit.
  - `Commands.cpp`:
    - `:2954-2984` `.aoedamage <damage> <range>`;
    - `:4110-4157` `.quest add` (no giver, so no hook and no `StartScript`);
    - `:4228-4300` `.quest status` ("Quest ID: %u - [%s] - Rewarded: %s (%s)"; no objective counts);
    - `:4306-4330` `.quest complete`;
    - `:8942-8966` `.trigger active` (`Chat.cpp:734`).
  - `QuestDef.h:160` (`QuestFlags` 512 = hidden rewards).
  - `GameObject.cpp:1278-1284` (a GM is sent what a player is not; it leaves the client at the next visibility pass).
  - `ScriptedEscortAI.cpp:343` (`ResetEscort` passes X as Z on its teleport, a known core defect). **This module has no escort
    and no follower**, so the defect and lesson (h) do not apply.
- **World** (`sql/database_updates/world/` on fork/1181dev):
  - `w0507` = `20260507165648_world.sql` (`quest_template` REPLACE):
    - `:724` 41970 "The Missing Caravans": `MinLevel` 50, level 55, `RequiredRaces` 434, the objectives "First / Second /
      Third Caravan Investigated", `ReqCreatureOrGOId` 51691 / 51692 / 51693 x1, rep 81 +200, XP 3350, no start or complete
      script;
    - `:838` 42085 "The Moonhoof Celebration": level 57, races 434, **`QuestFlags` 512, `SpecialFlags` 0, no objectives,
      `StartScript` 42085**, `CompleteScript` 0;
    - 42081-42084 (the chain before it; 42084 "A Tale of Scales" wants 3 x 42390).
  - `q0604` = `20260604214927_world.sql`: `:185` 41972 `PrevQuestId` 41970; `:234` 42085 `PrevQuestId` 42084 (and 42082-42084
    each after the one before). 41970 has no previous quest.
  - `q0604b` = `20260604222044_world.sql:1726-1743`: 42085's choice rewards 42391 / 42392 / 42393.
  - `q0511` = `20260511154529_world.sql`: the offer-reward texts of 41970 (`:31017`) and 42085 (`:31587`).
  - `w0510` = `20260510092659_world.sql` (`creature_template`):
    - `:1099-1101` 51691-51693 "quest_41970_caravan1/2/3", level 1, faction 35, display 328;
    - `:2088` 63083 Elder Starstrider "Moonhoof Ritual Master": level 60, 9156 hp, rank 1, faction 104, npc flags 3;
    - `:2092` 63087 Torgan the Wise: level 56, faction 104, npc flags 3;
    - `:2185` 63202 Embodiment of Ancestors: level 63, 1389000 hp, faction 35.
  - `w0618` = `20260618114919_world.sql`:
    - `:5-6` deletes creature guids 2700000-2702528 (the earlier spawns);
    - `:151` 63093 Moonhoof Celebrator: level 55, 4007 hp, faction 104, scale 1.3, `unit_flags` 32768, `ai_name` 'EventAI'
      (no `creature_ai_events` rows anywhere);
    - `:10495-10513` 63083: scale 1.45, npc flags 3, `unit_flags` 32768; `:11555-11573` 63202: npc flags 0, scale 4, auras
      '9617 51187';
    - `:13626-13630` 63083 `ai_name` '' and `script_name` 'npc_elder_starstrider';
    - spawns: Starstrider **2596022** (8333.8, -5302.28, 46.6567, o 2.745, 300 s) `:2300`; Torgan **2596005** (8315.52,
      -5445.09, 3.874) `:2292`; static celebrators 2596023-2596026 (`:2301-2304`) and 2596029-2596033 (`:3342-3346`), 21-48 yd
      from the ancestor's point; the Fallen Ones of the sites (all 300 s);
    - broadcast texts `:14432-14446`: 2593100 "Gather Moonhoof! We are about to begin!" (chat type 1, yell); 2593101 "%s
      prepares for the celebration..." (2, emote); 2593102 "Oh blessed ancestors...", 2593103 "The Blue Moon shows its
      power...", 2593104 "The Prophecy is true!"; 2593105 "We have returned, at long last, and on the coming of the Blue
      Moon..."; 2593106-2593113 (2593107 "%s begins to shed a tear in longing.", emote); 2593114 "May our blessing grant you
      the wisdom, and strength to guide us to the next coming.".
  - `w0624` = `20260624094237_world.sql`: `gossip_menu_id` = entry for 63083 and 63087 (`:398-433`); `gossip_menu` (63083,
    6308301) `:897`; broadcast 6308301 "Why hello there young one, I am Elder Starstrider..." `:364`; `npc_text` 6308301
    `:1249`.
  - `rel` = `20260507184157_world.sql`: enders (`creature_involvedrelation`) 63083 ends 42081-42085 (`:5827-5831`), 63087 ends
    41970 (`:5833`); givers (`creature_questrelation`) 63083 gives 42082-42085 (`:11776-11779`), 63087 gives 41970, 41972 and
    42081 (`:11781-11783`). The pairs (4606, 5660) / (4606, 5661) at `:1534-1535` and (3706, 5660) at `:7517` are other
    numbers (quest 4606 / 3706 with an npc), not the triggers.
  - `at` = `20260513084003_world.sql:347-348` (`areatrigger_template`): 5660 map 1 (8293.25, -5914.31, 3.97) radius 5; 5661
    map 1 (8366.79, -5804.49, 1.23) radius 5. Neither is in the base table.
  - `sat` = `20260915075403_world.sql:1440-1444`: `scripted_areatrigger` (5660 / 5661, 'at_moonwhisper_missing_caravans').
  - No `quest_start_scripts` row with id 42085, no `quest_end_scripts` for 41970 or 42085, no `areatrigger_involvedrelation`
    and no `areatrigger_generic_script` for 5660 / 5661, no `creature_ai_events` for 63083, 63087, 63093 or 63202 anywhere in
    `sql/` (git grep).
  - Spell 51187 "Targeted Arcane Channeling" (base `spell_template`): channeled, duration index 21 (until stopped), range
    index 6, a dummy aura. Spell 9617 is "Ghost Visual".
- **Hostiles at the sites** (`w0618` spawns, 2D distance, all faction 51 = hostile to every player, detection 18, EventAI, 300 s):
  - the first caravan: Fallen One Stalker 2595941 (62929, level 55-56, up to 4252 hp) at 7.3 yd; Harbingers 2595942 (wanders 5)
    at 31.4 yd and 2595939 at 32.0 yd (62931, level 54-55, up to 3966 hp);
  - trigger 5660: Harbingers 2595937 at 5.8 yd, 2595935 (wanders 5) at 22.8 yd, 2595936 at 24.1 yd; a Moonwhisper Elekk
    2594957 (faction 7) at 40.8 yd;
  - trigger 5661: Harbinger 2593963 (wanders 5) at 2.0 yd; **Tama'an the Ruthless** 2596004 (63088, level 56 elite, 9448 hp)
    at 14.6 yd; Seers 2593957 / 2593959 / 2593964 / 2593962 (62930) at 16.4 / 27.4 / 36.2 / 41.3 yd; Harbingers 2593966 /
    2593961 / 2593958 at 38.1 / 38.8 / 43.2 yd.
  - Torgan and Starstrider stand in friendly villages (celebrators, Ortak, Erna, Moonhoof Defenders, all faction 104 / 105).
- **Free ids:** `git grep -E '\b63000[0-9][0-9]\b' fork/1181dev -- sql/ modules/ src/` finds nothing; the same over
  `test-cases/` on fork/tc/cards-new-way (1cb4fac85) finds nothing (8.2).

## 1. Inventory

### 1.1 Units, quests, texts

| Entry | Name | Facts | Spawn | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 63083 | Elder Starstrider | level 60, 9156 hp, rank 1, faction 104, npc flags 3, menu 63083 (`w0510:2088`, `w0618:13626-13630`) | 2596022 on the hill over Moonhoof Retreat, 300 s | `npc_elder_starstriderAI` | the core default by permit (`ai_name` '') |
| 63087 | Torgan the Wise | level 56, faction 104, npc flags 3 (`w0510:2092`) | 2596005 in Moonhoof Village, 144 yd south of Starstrider | core | core |
| 63093 | Moonhoof Celebrator | level 55, 4007 hp, faction 104, EventAI with no rules (`w0618:151`) | nine static spawns; eight summoned by the event | EventAI | EventAI |
| 63202 | Embodiment of Ancestors | level 63, faction 35, auras 9617 and 51187 (`w0510:2185`, `w0618:11555-11573`) | summoned by the event only | core | (not summoned today) |
| 51691-51693 | the caravan credits | level 1, faction 35 (`w0510:1099-1101`) | no spawn: kill credit only | n/a | n/a |
| 41970 (quest) | The Missing Caravans | Horde, three credits, given and ended by Torgan (`w0507:724`, `rel:5833`, `rel:11781`) | | credited by the module | **never completed** (R1) |
| 42085 (quest) | The Moonhoof Celebration | Horde, after 42084, no objectives, `StartScript` 42085 (`w0507:838`, `q0604:234`) | | the event at accept | complete at once, no event (R1) |
| 42081-42084 | the chain before 42085 | given and ended at Starstrider (42081 at Torgan) | | the hook returns false | the same |
| 5660 / 5661 (triggers) | the second and third caravan | map 1, radius 5 (`at:347-348`), `scripted_areatrigger` (`sat`) | | the module's trigger script | nothing (R1) |
| 2593100-2593114 | the event's texts | `w0618:14432-14446` | | sent by the C++ | none |

Out of scope: Torgan's other quests (41972, 42081) and the rest of the zone's quest givers, vendors and wildlife; no gameobject,
event or other trigger of the zone is named by the module.

### 1.2 The way in

Moonwhisper Coast is a Turtle zone on map 1 (Kalimdor), at about x 8300-8500, y -5300 to -5920. A seat hops in with
`.go creature <guid>` or `.go xyz`.
- **Starstrider** stands on the hill over Moonhoof Retreat (z 46.7); the celebration happens round him, inside 27 yd.
- **Torgan** stands in Moonhoof Village, 144 yd to the south and 43 yd lower.
- **The caravan sites** lie on the beach road 360-470 yd south-east of Torgan, 132-211 yd apart, each among Fallen Ones (1.1).
  The first caravan is a point on the beach (z 0.2) polled by the server; the other two are DBC triggers.
- **A trigger is walked into, never teleported into.** benilla sends `CMSG_AREATRIGGER` on entering a volume of its
  `AreaTrigger.dbc`, once per entry, and re-arms only after leaving (benilla `crates/benilla-app/src/area_trigger.rs`). A GM
  teleport straight into the volume may be tested against the old position and lost. So each trigger walk starts 20 yd from
  the centre, outside the 5 yd radius and the server's 5 yd slop. **Whether the client's DBC holds 5660 and 5661 at all is lab
  point 2.**
- **Quest 41970** has no previous quest and is taken the player's way at Torgan.
- **Quest 42085** needs 42084 rewarded (`q0604:234`), which needs 42083, 42082 and 42081 before it. The harness gives the
  premise: `[setup] quests_rewarded = [42084]`. `CanAddQuest` and the offer read only the direct previous quest
  (`Player.cpp:14701-14710`). The accept itself is the subject, so it is the player's dialog, never `.quest add`: `.quest add`
  calls `AddQuest` with no giver, so neither the hook nor the `StartScript` would run (`Commands.cpp:4110-4157`,
  `Player.cpp:14989-15003`).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:21` / `ldr:17` | none (not loaded) or `ldr:17` (Enable 0) | the world log at start: a log read for the lab (6.8) | M | n/a | none |
| W2 | Starstrider's AI class tells the worlds apart | `npc_elder_starstriderAI` (`mw:422-425`, `CreatureAISelector.cpp:37-95`) | the core default by permit (`ai_name` '', `w0618:13626-13630`), today and after R1 | `.npc aiinfo` with Starstrider selected, the reply waited for; the class is the premise of every C++ / rows expectation and is recorded (the rows class name is lab point 7) | M | differs by design (the proof) | both (Setup) |
| W3 | the module unloaded while running | the made AI stays until he is made again; the player and trigger scripts stop at once | the rows act from the next update, trigger or accept | none: `module unload` is a console command | U | D14 | none |

All three registrations come from one `AddSC` (`mw:489-499`), so Starstrider's class also proves the player and trigger
scripts are loaded.

### 1.4 The Missing Caravans, "CV"

The marks: `w1`, `w2`, `w3` are the starts of the player's walks (GM off) into the three sites. "Board n" is the quest log's objective n (`GetQuestLogLeaderBoard(n, i)`, its finished flag; the text is unverified).

| # | Mechanic | C++ | Rows (today; after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CV1 | 41970 is taken at Torgan by his dialog | no hook (not the module) | the same | the accept by click is the card's premise: the quest is in the log, `.quest status 41970` "[INCOMPLETE]" | E | = | none (premise of mw-caravans) |
| CV2 | the first caravan: a living non-GM player with 41970 incomplete within 5 yd (2D) of (8495.28, -5853.27) and 5 yd of z 0.197 gets credit 51691 | `mw:438-460` | **none**; R1 `map_player_script` tick, script 6300001 under condition 6300007 | board 1 finished in w1..w1+8 (the walk from 20 yd ends on the point); `.quest status 41970` still "[INCOMPLETE]" | M | D1, D3, D4 | mw-caravans |
| CV3 | the same spot under `.gm on`: no credit | `mw:445` | none; R1 flag 0x2 | GM pass: board 1 not finished at the stop +3 s with GM on (the credit then comes by CV2's walk with GM off) | M | D1 | mw-caravans |
| CV4 | the credit is given on every update while inside; the objective caps it at 1 | `mw:458` | R1: every tick (250 ms), the same cap | none: the cap is the core's; a count above 1/1 is not possible on either world | E | = | none |
| CV5 | a stealthed player gets no credit, at the spot or at a trigger (a trigger then needs leaving and re-entering) | `mw:445`, `mw:469-470` | R1 condition 6300002 (HAS_AURA_TYPE 16 reversed) | none: Orko has no stealth of his own, and a GM-given stealth aura is not a player's path (DECISIONS 8) | U | = | none |
| CV6 | a dead player gets no credit | `mw:445`, `mw:469` | R1 flag 0x1 | none: a ghost walking in; the same gate on both by reading | E | = | none |
| CV7 | trigger 5660: credit 51692 | `mw:477-479` | **none**; R1 `areatrigger_generic_script` 5660 -> 6300002 | `.trigger active` lists 5660 at the stop (premise: the server sees Orko inside); board 2 finished w2..w2+8 | M | D2 | mw-caravans |
| CV8 | trigger 5661: credit 51693 | `mw:480-482` | **none**; R1 5661 -> 6300003 | `.trigger active` lists 5661 (premise); board 3 finished w3..w3+8 | M | D2 | mw-caravans |
| CV9 | a trigger under `.gm on`: nothing | `mw:469-470` | none; R1 flag 0x2 | GM pass at 5661: Orko walks in with GM on; board 3 not finished at the stop +3 s; he walks out again before the player's walk | M | D2 | mw-caravans |
| CV10 | a trigger with 41970 not taken or complete: false, nothing | `mw:473` | R1 condition 6300001 (QUESTTAKEN incomplete) | none: no objective to move, so a check of its absence cannot fall | E | = | none |
| CV11 | any other trigger id: false | `mw:483-484` | the same (R1 names only 5660 / 5661) | none: no other trigger names the script (`sat`) | E | = | none |
| CV12 | 41970 is complete after the third site | the three credits | never today; R1's three | `.quest status 41970` "[COMPLETE]" at w3+8; the quest log's complete flag | M | D1, D2 | mw-caravans |
| CV13 | the turn-in at Torgan | the core (`rel:5833`) | the core, once complete | Torgan's dialog by click, the turn-in; `.quest status 41970` "Rewarded: Yes" | M | D1, D2 (its premise) | mw-caravans |
| CV14 | the height band: no credit 5 yd above or below the spot | `mw:451-453` | R1 conditions 6300004 / 6300005 (whole yards) | none: nothing stands 5 yd above the beach to stand on | E | D3 | none |

### 1.5 The Moonhoof Celebration, "CE"

Times count from the accept (mark k). D is the event's random spawn spread, 0-15 s (on R1, a fixed 14 s). e = the prepare
emote (k+D), a1 = the ancestor's first say (e+13).

| # | Mechanic | C++ | Rows (today; after R1) | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CE1 | Starstrider's gossip text 6308301 and his quest list | not the module (`w0624:897`, `w0624:1249`, `rel`) | the same | recorded at the Accept click only (the text unverified) | E | = | none |
| CE2 | accepting 42085 starts the event: he yells 2593100 | `mw:427-436`, `mw:142` | **none** (the `StartScript` row is missing); R1 `quest_start_scripts` 42085 step 1 | a monster yell from "Elder Starstrider" k..k+2 (text "Gather Moonhoof", unverified) | M | D5 | mw-celebration |
| CE3 | his npc flags are 0 for the whole event: no dialog, no turn-in | `mw:140`, `mw:368` | **none: he talks and takes the turn-in at once**; R1 MODIFY_FLAGS at k | a click at k+3: no `GossipFrame` or `QuestFrame` shown by k+6 | M | D9 | mw-celebration |
| CE4 | he is passive and invulnerable during the event | `mw:365-370` | none; R1 SET_REACT_STATE and MODIFY_FLAGS at k | none: it needs an Alliance attacker during the event (the unit flags are not in a log) | U | D5 | none |
| CE5 | eight celebrators appear at the eight points over 0-15 s | `mw:146`, `mw:210-236` | none; R1 eight summons at k+0, +2 ... +14 | eight new `seen` of entry 63093 k..k+17 (the nine static ones are seen at the hop, before k) | M | D5, D6 | mw-celebration |
| CE6 | the summons are passive and invulnerable | `mw:225`, `mw:245` | none; R1 their own generic script 6300040 | none: as CE4 | U | D5 | none |
| CE7 | the prepare emote after the last spawn | `mw:229` | none; R1 at k+14 | a monster emote from "Elder Starstrider" k..k+17 (mark e; text "prepares for the celebration", unverified) | M | D5, D6 | mw-celebration |
| CE8 | the ancestor 8 s after the emote | `mw:238-248` | none; R1 at k+22 | `seen` of entry 63202 k+7..k+26; e+7..e+10 when e exists | M | D5 | mw-celebration |
| CE9 | he channels 51187 on the ancestor | `mw:250-257` | none; R1 CAST_SPELL at k+23 | wire `spell 51187 by 63083` or `start 51187 by 63083` k+8..k+27; e+8..e+11 when e exists | M | D5 | mw-celebration |
| CE10 | three celebrator says, 1 s apart, each a random one of 2593102-2593104 by a random summoned celebrator | `mw:259-266` | none; R1 at k+24..k+26, a random 63093 within 27 yd | at least 3 monster says from "Moonhoof Celebrator" k+9..k+30; e+9..e+14 when e exists | M | D5, D7 | mw-celebration |
| CE11 | the ancestor's ten lines: 2593105 at a1 (e+13), 2593106 +10, the emote 2593107 +20, 2593108 +25, +40, +50, +65, +75, +90, 2593114 +98 | `mw:268-301` | none; R1 the same offsets from k+27 | a monster say from "Embodiment of Ancestors" k+12..k+30 (mark a1); its emote ("shed a tear") a1+19..a1+22; the last say ("May our blessing") a1+97..a1+100; 9 says in a1-1..a1+100 | M | D5 | mw-celebration |
| CE12 | the ancestor bows | `mw:303-310` | none; R1 EMOTE 2 at k+133 | none judged: a one-shot emote; recorded if the wire log carries it (lab point 6) | U | D5 | none |
| CE13 | the ancestor despawns and the channel stops | `mw:312-323` | none; R1 timed despawn and INTERRUPT_CASTS at k+143 | `gone` of the ancestor a1+114..a1+118 | M | D5 | mw-celebration |
| CE14 | the eight celebrators despawn one a second, in random order | `mw:316-341` | none; R1 timed despawns at k+144..k+151, a fixed order | 8 `gone` of the summoned 63093 a1+115..a1+127 | M | D5, D8 | mw-celebration |
| CE15 | he is restored: npc flags, unit flags, react state | `mw:350-351`, `mw:372-378` | (never removed today); R1 at k+152 | a click at a1+130: `GossipFrame` shown | M | D9 | mw-celebration |
| CE16 | 42085 is complete at accept: no objectives and no `SpecialFlags` 2 | `QuestHandler.cpp:189-190`, `Player.cpp:14712-14783`, `w0507:838` | the same | recorded: `.quest status 42085` at k+1 (module defect 1; "[COMPLETE]" on both worlds today) | M | D13 | mw-celebration |
| CE17 | `FinishEvent` credits the accepting player if 42085 is still incomplete | `mw:346-349` | after DECISIONS 1, R1's QUEST_EXPLORED at k+152 | none today: dead code (CE16); carded once DECISIONS 1 lands (the k+1 read then says "[INCOMPLETE]" and the Turn-in's premise reads "[COMPLETE]") | U | D13 | none |
| CE18 | the turn-in after the event, with a choice reward | the core (`rel:5831`, `q0604b`) | the same | `SelectGossipActiveQuest`, `CompleteQuest()`, `GetQuestReward(1)`; `.quest status 42085` "Rewarded: Yes" | M | = | mw-celebration |
| CE19 | a second accept while an event runs is ignored | `mw:129-130` | R1: none needed (flags 0) | none: with his npc flags 0 no one can accept; one Horde seat only | E | = | none |
| CE20 | out of the event he never fights: `AttackStart` empty, `UpdateAI` returns | `mw:125`, `mw:167-168` | **the core default fights back** | none: an Alliance seat would have to attack the Horde elder (module defect 2) | U | D10 | none |
| CE21 | his AI remade mid-event (a GM `.respawn`, a reload): the summons are left behind for good | `mw:105-123`, `mw:221` (MANUAL_DESPAWN) | R1's summons are timed | none: a GM-only path (module defect 3) | U | = | none |
| CE22 | R1's `StartScript` adds nothing on a C++ world | the hook runs, then the core runs `StartScript` 42085 (`Player.cpp:14989-15003`) | R1 steps under condition 6300020 (SCRIPT_LOADED reversed on Starstrider) | forbid a second monster yell from "Elder Starstrider" in k+0.5..k+6, with a `.gps` probe in the window | M | D11 | mw-celebration |
| CE23 | his other quests (42082-42084): the hook returns false | `mw:429-430` | the same | none: no branch of the module | E | = | none |

### 1.6 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the first caravan's credit | `mw:438-460` | **none** | **rows wrong**, R1 (`map_player_script` tick) | CV2, CV3, CV12 |
| D2 | the two triggers' credits | `mw:462-487` | **none**: no script, no generic row, no involved relation (`MiscHandler.cpp:770-830`) | **rows wrong**, R1 (`areatrigger_generic_script`) | CV7-CV9, CV12 |
| D3 | the first caravan's height band | `|z - 0.197| <= 5`, -4.80 to 5.20 | R1 POSITION_Z in whole yards, -5 to 5 | **accepted** (0.2 yd on a beach where nothing stands 5 yd up) | CV14 |
| D4 | how often the first caravan is checked | every player update | R1: a 250 ms tick | **accepted**: a mount at 14 yd/s crosses the 10 yd circle in 0.7 s, three ticks | CV2 |
| D5 | the celebration | `mw:127-363` | **none**: `StartScript` 42085 has no row, so nothing happens | **rows wrong**, R1 (`quest_start_scripts` 42085) | CE2, CE4-CE14 |
| D6 | the spawn delays and their order | eight `urand(0, 15000)`, sorted (`mw:146`) | R1: fixed, every 2 s from k+0 to k+14 | **accepted** (DECISIONS 3): the card's windows hold 0-15 s | CE5, CE7 |
| D7 | who says the celebrator lines | a random one of his own summons | R1: a random 63093 within 27 yd of Starstrider, which may be a static one (2596029 / 2596030 stand 25-26 yd from him; the summons 14-27 yd) | **accepted** (DECISIONS 4): the card reads the speaker's name only | CE10 |
| D8 | the despawn order | shuffled (`mw:400-407`) | R1: fixed by each summon's own timer | **accepted** (DECISIONS 3) | CE14 |
| D9 | the turn-in during the event | blocked: npc flags 0 for 138-153 s | **today: allowed at once** (42085 is complete at accept); R1 removes the flags at k | **rows wrong**, R1 | CE3, CE15 |
| D10 | Starstrider attacked out of the event | he never fights back (`mw:125`, `mw:167-168`) | the core default fights | **module wrong**, module defect 2 | CE20 |
| D11 | R1's `StartScript` on a C++ world | the core runs it after the hook (`Player.cpp:14999-15002`) | every step carries condition 6300020 | **equal on both** by R1's spec; the gate's flags are a wip check | CE22 |
| D12 | R1's credits on a C++ world | the module credits first (the trigger script returns true, so the generic rows are skipped; the player script and R1's tick both run at the first caravan) | the tick's second credit finds the objective full | **equal on both**: no gate needed (1.7) | CV2, CV7, CV8 |
| D13 | 42085 complete at accept | `QuestHandler.cpp:189-190` | the same | **equal on both** (module defect 1; DECISIONS 1 changes both alike) | CE16, CE17 |
| D14 | the module unloaded at run time | the module's AI and hooks | the rows act from the next update, trigger or accept | **equal on both** by design | W3 |

### 1.7 Under the loaded module (what the R1 rows do on a C++ world)

| R1 writes (8.2) | Acts on a C++ world? | Why |
|---|---|---|
| `areatrigger_generic_script` 5660 / 5661 | no, by its own row | the trigger script returns true on every path that credits (`mw:477-482`), and `MiscHandler.cpp` then stops. It returns false only for a dead, GM or stealthed player or with 41970 not incomplete, and then the row's flags 0x3 and its condition 6300008 are false too. No gate is needed |
| `map_player_script` (map 1, tick) -> 6300001 | **yes, harmless** | both credit 51691 at the spot; whichever comes second finds the objective at 1/1 (`KilledMonsterCredit` caps it). The tick's cost (one condition per Kalimdor player each 250 ms) comes on top of the module's own update hook |
| `quest_start_scripts` 42085 | **yes, unless gated** | the core runs `StartScript` after the hook (`Player.cpp:14999-15002`): the yell, the summons and the lines would come twice. Each step carries condition 6300020, SCRIPT_LOADED reversed on Starstrider |
| `quest_template` 42085 `SpecialFlags` 2 (DECISIONS 1) | **yes, by intent** | it changes both worlds alike: the quest is no longer complete at accept, and `FinishEvent`'s credit (`mw:346-349`) or R1's QUEST_EXPLORED completes it |

Verdict: one gate, condition 6300020. R1 changes no AI class, so W2 stays the proof after it.

## 2. Existing cards (read)

None touches the module. I searched trt `Claude outputs/karty/test/*.toml` (492 files) and `test-cases/**` (this worktree and
fork/tc/cards-new-way 1cb4fac85). The search terms were Moonwhisper, Moonhoof, Starstrider, Torgan, caravan, celebrator,
`npc_elder_starstrider`, `at_moonwhisper`, `player_moonwhisper`, 41970, 42081-42085, 63083, 63087, 63093, 63202, 51691-51693,
5660, 5661, 2596022 and 2596005. No file matched.

Nothing to keep, rewrite or delete. The zone has no folder under `test-cases/` yet.

## 3. Gap classes (every E and U line)

- **E** (9):
  - CV1 (the accept has no hook; it is the card's premise);
  - CV4 (the cap is the core's);
  - CV6 (a ghost walking in; the same gate on both);
  - CV10, CV11 (a check of an absence that cannot fall);
  - CV14 (nothing to stand on 5 yd above the beach);
  - CE1 (base gossip, the same on both);
  - CE19 (unreachable: no one can accept while his flags are 0);
  - CE23 (no branch for the other quests).
- **U** (8): W3 (a console command), CV5 (no stealth on the seat), CE4 and CE6 (unit flags in no log, and an Alliance attacker
  needed), CE12 (a one-shot emote, lab point 6), CE17 (dead code until DECISIONS 1), CE20 (an Alliance attacker needed),
  CE21 (a GM-only path).
- **M without a card** (1): W1, a log read for the lab (6.8).

## 4. Party

- mw-caravans and mw-celebration: **Orko** alone (`group = false`).
- `.god on` in every Setup. GM is used only for the hops, the reads, the trash clears and the GM passes (CV3, CV9).
  Every quest read that judges a credit, and every dialog read, is made with **GM off**: the module and R1 both skip a GM.

### 4.1 Character and faction

The rule: the lead is of the content's faction. For a Horde player the masks of faction template 104 are friendly 4.

| Unit / quest | Gate | For Orko (Horde) | For One (Alliance) | Cite |
|---|---|---|---|---|
| Starstrider 63083 (104) | hostile 2 | friendly: gossip and quests | hostile: he would be attacked by the village | `w0510:2088` |
| Torgan 63087 (104) | hostile 2 | friendly | hostile | `w0510:2092` |
| Celebrators 63093 (104) | hostile 2 | friendly | hostile | `w0618:151` |
| Fallen Ones (51) | hostile to all | hostile | hostile | 1.1, Sources |
| 41970 / 42085 | `RequiredRaces` 434 (orc, undead, tauren, troll, goblin) | taken | refused | `w0507:724`, `w0507:838` |

Per card:
- **mw-caravans. Lead faction: Orko** (Horde). 41970 is a Horde quest from Thunder Bluff's Torgan, and the credits are the
  player's own.
- **mw-celebration. Lead faction: Orko** (Horde). 42085 is a Horde quest; Starstrider is Thunder Bluff's and offers it to the
  Horde only.

trt refuses a second Horde character today; neither card needs one. The two mechanics that would need a second player are an
Alliance attack on Starstrider (CE4, CE20) and a second accept (CE19), and they are left U / E (3).

Rogo would do the same as Orko; Orko is the default lead.

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| mw-caravans | `The-Missing-Caravans` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Site 1; Site 2; Site 3; Turn-in; Clean | W2, CV2, CV3, CV7-CV9, CV12, CV13 | about 3.5 min |
| mw-celebration | `The-Moonhoof-Celebration` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Gather; Ancestor; Farewell; Turn-in; Clean | W2, CE2, CE3, CE5, CE7-CE11, CE13-CE16, CE18, CE22 | about 4 min |

The plan follows the two quest chains: one card per quest, one card for both modes, and no `-cpp` twin. A card tells the
modes apart by W2's class, read in its Setup.

`expect_fail` per world. Each one names its defect and is lifted when the fix is applied and its run is green. A module
defect that the SHEET only notes is recorded, not expect-failed:

| Card | i1 / i2 / w2 (C++) | i3 / w1 (rows) |
|---|---|---|
| mw-caravans | none | `["Site 1", "Site 2", "Site 3"]` (R1: CV2, CV7, CV8, CV12). Turn-in is cannot_judge on rows by its premise (41970 not complete), not expect-failed |
| mw-celebration | none (CE16 is recorded only, module defect 1) | `["Accept", "Gather", "Ancestor", "Farewell"]` (R1: CE2, CE3, CE5, CE7-CE11, CE13, CE14) |

Expected:
- **C++ today:** green on every judged step.
- **Rows today:** red where listed; mw-celebration's Turn-in is green on rows too (the quest is complete at once, and his flags
  were never removed).
- **After R1:** green on both.

No `expect_fail` sits on a step that is cannot_judge by its premise. The premises (W2's class, the quest status before a read,
GM off, `.trigger active` at a trigger's stop) are separate checks.

**Split across worlds:** yes. Each card is one file, run on a C++ world and on a rows world; map 1 is per world, so the runs
share nothing. **Within one world:** both cards play Orko, so they run one after the other. They touch different quests,
so either order works. mw-caravans reads Starstrider under GM in its Setup and changes nothing on him.

**Cut into sub-cards:**
- mw-caravans is one card: the three credits fill one quest, and its completion (CV12) and turn-in need all three;
- mw-celebration is one card: every window counts from one accept, and the turn-in needs the event's end.

### 5.1 Card spec

Build them with a generator `test-cases/Moonwhisper-Coast/mw_cards.py`, in the style of `test-cases/Thunder-Bluff/tb_cards.py`
and `test-cases/Loch-Modan/lm_cards.py`. The reused helpers:
- the `.npc aiinfo` read waited for;
- the marks and the `within` windows;
- the gossip reads (`trtgt`, `trtgo` of `test-cases/Azshara/az_cards.py`);
- the quest-log board read (`trtq` of `az_cards.py`: `GetQuestLogLeaderBoard(j, i)` per objective);
- `trt walk` with the floor table (`lm_floor.tsv`'s form);
- the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py`.

Each card's `[card]`:
- `dungeon = "Moonwhisper Coast"`, `family = "mw"`, `suites = ["Moonwhisper Coast"]`,
  `covers = ["modules/mod-zone-moonwhisper-coast/"]`;
- `depends` = `core:modules/mod-zone-moonwhisper-coast/`, the rows update `rows:<stamp of mw-rows>` (once R1 has its dated
  update), and `trt:crates/trt/`;
- the setup lists:
  - mw-caravans: `[setup] quests_absent = [41970]`;
  - mw-celebration: `[setup] quests_rewarded = [42084]`, `quests_absent = [42085]`;
- a header comment that names:
  - the C++ run (i1 / i2 / w2) and the rows run (i3 / w1);
  - the world proof (W2);
  - the `expect_fail`s with their defects;
  - the lead faction line;
- `trash`:
  - mw-caravans `clear`: the Fallen Ones within 35 / 30 / 45 yd of the three sites, by one `.aoedamage` each;
  - mw-celebration `n/a`, with a `trash_why`: nothing hostile stands within 100 yd of Starstrider; the village and the
    summons are faction 104, friendly to Orko.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject:**
  - `.gm on`, `.god on`, one `.go creature <guid>`, wait 8 s;
  - `.gps` and the same-level premise (|dz| < 3, within 15 yd of the subject);
  - `TargetByName` (a frame late, then read again), then `.npc aiinfo` with the class as the W2 premise;
  - the quest premises by `.quest status`, then `ClearTarget()` and `.gm off`.
  - `forbid_err` from Setup, with `new_only` from the first step after it.
- **A hop that lands near a hostile pulls it.** A level 60 pulls from about 23 yd, and a spawn near a walk leg's end within
  5 yd. Each caravan site is cleared under `.gm on` by one `.aoedamage 10000 <r>` from the site's centre before Orko leaves GM:
  - the first caravan, r 35: 2595941, 2595942, 2595939;
  - 5660, r 30: 2595937, 2595935, 2595936; the elekk at 40.8 yd is left;
  - 5661, r 45: 2593963, Tama'an 2596004, the four Seers and the three Harbingers out to 43.2 yd.

  The premise is the combat log's deaths: at least 3, 3 and 8. They respawn after 300 s, longer than any site's stay. The
  walk-in spots (Site steps) are 20 yd from each centre, on open beach away from the spawns left. Their z comes from the floor
  table (lab point 3).
- **GM off before every credit and dialog read, and every wire `seen` / `gone` window starts at least 2 s after `.gm off`.** A
  GM in GM mode is sent what a player is not (`GameObject.cpp:1278-1284`), and it leaves the client only at the next
  visibility pass (about 2 s). The module and R1 both skip a GM's credit.
- **A quest's server state is read by `.quest status <id>` ("Quest ID: N - [COMPLETE] - Rewarded: No (...)",
  `Commands.cpp:4276`).** It prints no objective counts, so each credit is read from the quest log's board (the finished flag)
  beside it. `.quest complete` is never used: these quests are the subjects, and it would leave nothing to measure.
- **The client is benilla.** These are assumptions, each marked unverified until a first run records it (lab point 5):
  - the board texts "First / Second / Third Caravan Investigated";
  - the quest titles in the gossip lists;
  - the speakers "Elder Starstrider", "Moonhoof Celebrator", "Embodiment of Ancestors";
  - the substrings "Gather Moonhoof", "prepares for the celebration", "shed a tear", "May our blessing".

  The judged reads are the dialog kind, the board's finished flags, `.quest status`, `.trigger active`, the wire `seen` /
  `gone` / `spell` records by entry, and the chat type and speaker of each line. A text is judged only once lab point 5 has
  recorded it.
- **A chat `forbid` needs a chat line inside its window.** CE22's window carries a `.gps` reply as its own premise, with
  `TargetUnit('player')` first (`gps_probe`), so an empty chat log cannot pass as green. Windows close on the end mark, not on
  a read printed after it.
- **No `wait_for` on a line that one mode never produces.**
  - None of the event's lines, summons or spells comes on a rows world today, and the first caravan's credit neither. Their
    reads are windows hung on the seat's own act (k, t, w1-w3).
  - The marks e and a1 are set from a line when it comes. A window hung on them carries `when` = the mark exists: cannot_judge
    without it, and the k-hung presence reads in the same step are red.
  - The only `wait_for`s are on the `.npc aiinfo`, `.quest status`, `.trigger active` and `.gps` replies, which both modes
    print.
- **Timing.** The C++ event runs on one timer in ms; R1's script steps are scheduled at game time + whole seconds
  (`Map.cpp:2881`), so a step comes up to 1 s late. The relative windows are the C++ time -1..+3 s. There is no spell list
  here (lesson g does not apply).
- **Played where a player can:**
  - the accepts and turn-ins by `{ click = <guid> }`, then `SelectGossipAvailableQuest` / `SelectGossipActiveQuest` by title,
    `AcceptQuest()`, `CompleteQuest()`, `GetQuestReward(1)`;
  - the walks into the sites by `trt walk` from 20 yd out, GM off, alive;
  - the event is watched standing 10 yd from Starstrider. Nothing fights, so no melee hold is needed (lesson h does not apply).
- **Every window hangs on a mark set by the act and ends inside its step** (`k`, `t`, `w1`, `w2`, `w3`, `r`). Lua clocks
  are cleared per step, and each step has its own premise.
- Do not run between 02:00 and 03:00 (event 152's console errors redden `forbid_err`).

Per card:

- **mw-caravans** (Torgan 2596005; the sites). Lead faction: Orko (Horde). 41970 is Torgan's Horde quest.
  - **Setup.**
    - `.gm on`, `.god on`, `.go creature 2596022` (Starstrider), wait 8 s; `TargetByName('Elder Starstrider')`, `.npc aiinfo`
      (W2).
    - `.go creature 2596005` (Torgan; `setup_reason`: W2 is read on Starstrider, 144 yd north), wait 8 s; the same-level
      premise.
    - `.quest status 41970` "[NONE]" (the setup list gave it absent). `ClearTarget()`, `.gm off`, 2 s.
  - **Accept.** `{ click = 2596005 }`, `GossipFrame` shown (Torgan has a menu, `w0624`), select "The Missing Caravans"
    (available), `AcceptQuest()` (mark t). Read: the quest in the log with three objectives, none finished (`trtq`);
    `.quest status 41970` "[INCOMPLETE]" t..t+3 (CV1, premise of the Sites).
  - **Site 1** (the first caravan, CV2, CV3).
    - `.gm on`; `.go xyz` to S1, 20 yd west of the spot (about 8475.3, -5853.3; z from the floor table); `.aoedamage 10000 35`;
      the deaths premise.
    - GM pass (GM still on): Orko walks onto the spot (`trt walk` to 8495.28, -5853.27). At the stop +3 s, board 1 is not
      finished (CV3, first half).
    - Orko walks back to S1. `.gm off`, 2 s. He walks onto the spot again (mark w1). Board 1 finished w1..w1+8 (CV2);
      `.quest status 41970` "[INCOMPLETE]" at w1+8 (two objectives still open).
  - **Site 2** (trigger 5660, CV7).
    - `.gm on`; `.go xyz` to S2, 20 yd north-east of 5660's centre (about 8305.0, -5898.0); `.aoedamage 10000 30`; the deaths
      premise. `.gm off`, 2 s.
    - Orko walks to the centre (8293.25, -5914.31) (mark w2). Read: `.trigger active` lists 5660 at the stop (premise:
      `wait_for` the reply); board 2 finished w2..w2+8; board 1 still finished; `.quest status 41970` "[INCOMPLETE]".
  - **Site 3** (trigger 5661, CV8, CV9, CV12).
    - `.gm on`; `.go xyz` to S3, 20 yd north of 5661's centre (about 8366.8, -5784.5); `.aoedamage 10000 45`; the deaths
      premise.
    - GM pass (GM on): Orko walks to the centre. At the stop +3 s, board 3 is not finished (CV9). He walks back to S3, which
      re-arms the client's latch.
    - `.gm off`, 2 s. Orko walks to the centre (mark w3). Read: `.trigger active` lists 5661 (premise); board 3 finished
      w3..w3+8 (CV8); `.quest status 41970` "[COMPLETE]" at w3+8, and the log's complete flag (CV12).
  - **Turn-in** (CV13). Premise: `.quest status 41970` "[COMPLETE]" (else cannot_judge). `.gm on`, `.go creature 2596005`,
    `.gm off`, 2 s. `{ click = 2596005 }`, select the active quest, `CompleteQuest()`, `GetQuestReward(1)` (no choice items:
    lab point 1) (mark r). `.quest status 41970` "Rewarded: Yes" r..r+3.
  - **Clean.** `.gm on`. Nothing to undo: the setup list drops 41970 before the next run. The cleared Fallen Ones come back
    after 300 s by themselves.

- **mw-celebration** (Starstrider 2596022). Lead faction: Orko (Horde). 42085 is Starstrider's Horde quest.
  - **Setup.**
    - `.gm on`, `.god on`, `.go creature 2596022`, wait 8 s; `.go xyz` 10 yd south-east of him on the hilltop, outside the
      ring of summon points (about 8341.0, -5309.0; z from the floor table; `setup_reason`: watch the event from outside the
      summons). The same-level premise.
    - `TargetByName('Elder Starstrider')`, `.npc aiinfo` (W2). Premise: he is not in an event (no 63202 seen since the hop).
    - `.quest status 42084` "Rewarded: Yes" and `.quest status 42085` "[NONE]" (the setup lists).
    - `ClearTarget()`, `.gm off`, 2 s.
  - **Accept** (CE2, CE3, CE16, CE22).
    - `{ click = 2596022 }`. `GossipFrame` shown; its text recorded (CE1). Select "The Moonhoof Celebration" (available),
      `AcceptQuest()` (mark k).
    - Reads:
      - CE2: a monster yell from Elder Starstrider k..k+2;
      - CE16: `.quest status 42085` at k+1, recorded ("[COMPLETE]" on both today; module defect 1);
      - CE3: a click on him at k+3, no `GossipFrame` or `QuestFrame` by k+6. On a rows world today one opens (red);
        `CloseGossip()` follows either way;
      - CE22: no second yell from him k+0.5..k+6, with `gps_probe` at k+5.
  - **Gather** (CE5, CE7). Orko stands. Reads:
    - CE5: eight new `seen 63093` k..k+17;
    - CE7: a monster emote from Elder Starstrider k..k+17 (mark e).
  - **Ancestor** (CE8-CE10, CE11's start). Reads:
    - CE8: `seen 63202` k+7..k+26, and e+7..e+10 `when` e;
    - CE9: `spell 51187 by 63083` (or `start`) k+8..k+27, and e+8..e+11 `when` e;
    - CE10: at least 3 monster says from Moonhoof Celebrator k+9..k+30, and e+9..e+14 `when` e;
    - CE11: the ancestor's first monster say k+12..k+30 (mark a1), and e+12..e+15 `when` e.
  - **Farewell** (CE11, CE13, CE14). Orko stands. Reads:
    - CE11: the ancestor's emote a1+19..a1+22; the last say a1+97..a1+100; 9 says from him a1-1..a1+100;
    - CE13: `gone` of the ancestor a1+114..a1+118;
    - CE14: 8 `gone` of the summoned 63093 guids a1+115..a1+127.

    All three `when` a1; each step also reads the presence by k (the ancestor's last say by k+130), so a rows world today is
    red, not cannot_judge.
  - **Turn-in** (CE15, CE18). At k+160 (past the latest finish, k+153), and at least a1+130:
    - `{ click = 2596022 }`, `GossipFrame` shown by +2 (CE15);
    - select the active quest "The Moonhoof Celebration", `CompleteQuest()`, `GetQuestReward(1)` (mark r);
    - `.quest status 42085` "Rewarded: Yes" r..r+3 (CE18).
  - **Clean.** `.gm on`. If 42085 is still in the log (a red Turn-in), `.quest remove 42085`. Premise for the next run: no
    63202 in sight (the event is over).

## 6. Open checks (the lab, read-only)

Eight points: seven SELECT groups and one log read. Run each on the world DB of i2 (C++) and i3 (rows), and on w1 / w2 if
they are to run these cards. Answer per world in the port notes, then add a section 9.x
here. Points 1, 3 and 4 decide whether a world can run the cards at all.

1. The units as each world has them (W2, 1.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_max`, `rank`, `faction`, `npc_flags`, `unit_flags`, `gossip_menu_id`, `auras`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (63083, 63087, 63093, 63202, 51691, 51692, 51693, 62929, 62930, 62931, 63088);
   ```
   Expected: 63083 = 60, 9156, 1, 104, 3, 32768, 63083, **''**, `npc_elder_starstrider`; 63087 = 56, 104, 3, 63087; 63093 =
   55, 4007, 104, 'EventAI'; 63202 = 63, 1389000, 35, npc flags 0, auras '9617 51187'; 51691-51693 = 1, 35; the Fallen Ones
   faction 51. An `ai_name` 'EventAI' on 63083 means the `w0618` update is not applied (record it; W2's rows class changes).
2. The spawns, and what stands round the sites (1.2, the clears):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `wander_distance` FROM `creature` WHERE `id` IN (63083, 63087, 63093, 63202) AND `map` = 1;
   SELECT 'c1' AS `site`, `c`.`guid`, `c`.`id`, `t`.`faction`, ROUND(SQRT(POW(`c`.`position_x` - 8495.28, 2) + POW(`c`.`position_y` + 5853.27, 2)), 1) AS `yd` FROM `creature` `c` JOIN `creature_template` `t` ON `t`.`entry` = `c`.`id` WHERE `c`.`map` = 1 AND POW(`c`.`position_x` - 8495.28, 2) + POW(`c`.`position_y` + 5853.27, 2) < 2500
   UNION ALL SELECT '5660', `c`.`guid`, `c`.`id`, `t`.`faction`, ROUND(SQRT(POW(`c`.`position_x` - 8293.25, 2) + POW(`c`.`position_y` + 5914.31, 2)), 1) FROM `creature` `c` JOIN `creature_template` `t` ON `t`.`entry` = `c`.`id` WHERE `c`.`map` = 1 AND POW(`c`.`position_x` - 8293.25, 2) + POW(`c`.`position_y` + 5914.31, 2) < 2500
   UNION ALL SELECT '5661', `c`.`guid`, `c`.`id`, `t`.`faction`, ROUND(SQRT(POW(`c`.`position_x` - 8366.79, 2) + POW(`c`.`position_y` + 5804.49, 2)), 1) FROM `creature` `c` JOIN `creature_template` `t` ON `t`.`entry` = `c`.`id` WHERE `c`.`map` = 1 AND POW(`c`.`position_x` - 8366.79, 2) + POW(`c`.`position_y` + 5804.49, 2) < 2500 ORDER BY 1, 5;
   ```
   Expected: Starstrider 2596022 and Torgan 2596005 as Sources; no 63202 spawn; the hostiles of Sources' list and nothing else
   faction 51 within 45 yd of 5661, 30 yd of 5660 or 35 yd of the first caravan; nothing friendly to Orko inside those radii.
3. The quests and their relations (CV1, CV13, CE16-CE18):
   ```sql
   SELECT `entry`, `Title`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `PrevQuestId`, `QuestFlags`, `SpecialFlags`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOId2`, `ReqCreatureOrGOId3`, `ReqItemId1`, `RewChoiceItemId1`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (41970, 41972, 42081, 42082, 42083, 42084, 42085);
   SELECT 'giver', `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (41970, 42084, 42085) UNION ALL SELECT 'ender', `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (41970, 42084, 42085);
   ```
   Expected: 41970 = 50, 55, 434, prev 0, 51691 / 51692 / 51693, no scripts; 42085 = 57, 434, prev 42084, **QuestFlags 512,
   SpecialFlags 0, StartScript 42085**, choice 42391; 41970 given and ended by 63087; 42084 / 42085 by 63083.
4. The triggers (CV7-CV9, D2):
   ```sql
   SELECT * FROM `areatrigger_template` WHERE `id` IN (5660, 5661);
   SELECT * FROM `scripted_areatrigger` WHERE `entry` IN (5660, 5661);
   SELECT * FROM `areatrigger_involvedrelation` WHERE `id` IN (5660, 5661) OR `quest` = 41970;
   SELECT * FROM `areatrigger_generic_script` WHERE `trigger_id` IN (5660, 5661);
   ```
   Expected: as `at` and `sat`; no involved relation and no generic row. A world without the template rows drops the triggers
   before any script (`MiscHandler.cpp`), and CV7 / CV8 would be red on both modes.
5. The scripts the module stands in for (D5, D9, R1's base):
   ```sql
   SELECT * FROM `quest_start_scripts` WHERE `id` IN (41970, 42085);
   SELECT * FROM `quest_end_scripts` WHERE `id` IN (41970, 42085);
   SELECT * FROM `creature_ai_events` WHERE `creature_id` IN (63083, 63087, 63093, 63202);
   SELECT * FROM `map_player_script` WHERE `map_id` = 1;
   ```
   Expected: no row in the first three (the `StartScript` 42085 dangles). Record every map 1 row of `map_player_script` (R1 adds
   a tick beside them).
6. The texts and the gossip (CE1, CE2-CE11):
   ```sql
   SELECT `entry`, `chat_type`, LEFT(`male_text`, 80) FROM `broadcast_text` WHERE `entry` BETWEEN 2593100 AND 2593114 OR `entry` = 6308301;
   SELECT * FROM `gossip_menu` WHERE `entry` IN (63083, 63087);
   SELECT `ID`, `BroadcastTextID0` FROM `npc_text` WHERE `ID` = 6308301;
   ```
   Expected: as `w0618:14432-14446` and `w0624` (the column names follow the world's `broadcast_text`; adjust if they differ).
7. The free id block (R1):
   ```sql
   SELECT 'cond', `condition_entry` FROM `conditions` WHERE `condition_entry` BETWEEN 6300001 AND 6300099 UNION ALL SELECT 'gs', `id` FROM `generic_scripts` WHERE `id` BETWEEN 6300001 AND 6300099 UNION ALL SELECT 'mps', `script_id` FROM `map_player_script` WHERE `script_id` BETWEEN 6300001 AND 6300099 UNION ALL SELECT 'atgs', `script_id` FROM `areatrigger_generic_script` WHERE `script_id` BETWEEN 6300001 AND 6300099 UNION ALL SELECT 'qss', `id` FROM `quest_start_scripts` WHERE `id` = 42085;
   ```
   Expected: no row.
8. The log read: the world log of each world at its last start holds `ldr:21` ("Moonwhisper Coast's scripts registered from
   the module") on C++ worlds, and no such line (or `ldr:17`) on rows worlds (W1).

## 7. Notes for the first runs, lab questions

1. The seat: Orko's level (at least 50 for both quests), race and class (has he a stealth? CV5), and the 41970 / 42084 /
   42085 status before the setup lists act. Does 41970's turn-in need `GetQuestReward(1)` with no choice items, or another
   call?
2. benilla's `AreaTrigger.dbc`: does the client's data (Turtle's patch) hold 5660 and 5661, and where (centre, radius or box)?
   Does a `CMSG_AREATRIGGER` go out on the walk (wire log), and does `.trigger active` list the id at the stop? If the client
   has no such rows, CV7-CV9 are red on both modes (a client gap, not the module's); record it and stop the card at Site 2.
3. The walk-in spots S1-S3 and the watch spot: take the z from vmapfloor and record it (an `mw_floor.tsv` like
   `lm_floor.tsv`). Is the first caravan's point (z 0.197) dry beach or shallow water? Does `trt walk` reach it?
4. The clears: does `.aoedamage 10000 <r>` with GM on kill each site's list (the combat log's deaths), and nothing friendly?
   Does any Fallen One out of the radius come at the walk? At Site 1, record the second at which board 1 finishes after
   w1 (the server polls the spot; it should be under 1 s after the stop on the point).
5. benilla's texts: record the board lines of 41970, the quest titles in Torgan's and Starstrider's lists, Starstrider's
   gossip text, and each event line with its chat type and speaker (yell, emote, say). Until then every text clause is
   unverified.
6. Does the wire log carry the ancestor's bow (`SMSG_EMOTE`, CE12)? If it does, CE12 can be read as `emote 2 by 63202` at
   a1+105..a1+108.
7. The rows class of Starstrider in `.npc aiinfo` (the core default by permit, expected AggressorAI): record it on i3 / w1
   for W2.
8. Timing: record D (e - k) on each C++ run, and on a rows world after R1 every line's offset from k. If one falls outside
   its window by more than 1 s, widen the window and say so.

## 8. Coverage check (Opus, 2026-11-14)

This is an independent inventory of the module (3 registrations, 501 + 22 lines of C++, the README and the conf) against the
world rows on fork/1181dev ad8d142a7. No rows exist for any of the module's mechanics; the base holds only the templates,
spawns, quests, texts, gossip and the two trigger template rows.

### 8.1 Every row to its card

Read by the cards: W2; CV2, CV3, CV7, CV8, CV9, CV12, CV13; CE2, CE3, CE5, CE7-CE11, CE13-CE16, CE18, CE22.

No card:
- M: W1 (a log read, 6.8);
- E: CV1 (the card's premise), CV4, CV6, CV10, CV11, CV14, CE1 (recorded), CE19, CE23;
- U: W3, CV5, CE4, CE6, CE12, CE17, CE20, CE21.

### 8.2 Module defects and rows defects

Module defects, each fixed on a branch off fork/1181dev. What the cards cannot see is said per item.

1. **Medium.** The celebration is not the quest's credit. 42085 has no objectives and `SpecialFlags` 0 (`w0507:838`), so
   `CanCompleteQuest` is true at the accept and the accept handler completes it at once (`QuestHandler.cpp:189-190`,
   `Player.cpp:14712-14783`).
   - `FinishEvent`'s `CompleteQuest` (`mw:346-349`) is dead code.
   - The only thing that holds the turn-in back is his npc flags 0 for 138-153 s (`mw:140`). A player who walks away or logs
     out still turns it in afterwards.
   - Fix: `SpecialFlags` 2 (`QUEST_SPECIAL_FLAG_EXPLORATION_OR_EVENT`) on 42085, a data row that R1 carries (DECISIONS 1).
     Then `FinishEvent` completes it on C++, and R1's last step (QUEST_EXPLORED 42085) does the same on rows.
   - Seen by mw-celebration's Accept as a recorded read (CE16).
2. **Low.** `mw:125`, `mw:167-168`: `AttackStart` is empty and `UpdateAI` returns when no event runs. Elder Starstrider, a rank
   1 quest giver of five quests, never fights back, so an Alliance player kills him at leisure. Fix: call
   `ScriptedAI::AttackStart` and `DoMeleeAttackIfReady()` when no event runs. Not read (CE20, D10).
3. **Low.** `mw:221`, `mw:242`: the summons are `TEMPSUMMON_MANUAL_DESPAWN`, and `SUMMON_EVENT_LIFETIME` (`mw:28`) is ignored
   for that type. If his AI is made again mid-event (a GM `.respawn` or `.die`), the new AI has no guids, and the eight
   celebrators and the ancestor stay until the map unloads. Fix: `TEMPSUMMON_TIMED_DESPAWN` with a lifetime past the event's
   end (160 s). Not read (CE21).
4. **Low.** `mw:438-460`: a `PlayerScript` update hook polls every living player on Kalimdor on every update: a map, an alive,
   a GM and an aura check, then the quest status lookup. Inside the spot it calls `KilledMonsterCredit` every update. Fix:
   throttle to 250-500 ms per player, or check the zone first. Recorded only (CV4).
5. **Low.** `mw:345-349`: `FinishEvent` credits only the accepting player and finds him anywhere on map 1, with no distance
   check; after module defect 1 is fixed, a player who left the hill is still credited. Fix: credit him only within 40 yd of
   Starstrider. Not read (CE17).
6. **Trivial.** `mw:293`: `aLineDelays[0]` is never read (the first line's delay is the literal 10000 at `mw:273`), and
   `SUMMON_EVENT_LIFETIME` (`mw:28`) does nothing (item 3). Fix: drop the unused entry, or use the array for every line.
   Not read.
7. **Doc.** `readme:15`: "the core gives the creatures their `ai_name`". Starstrider's `ai_name` is '' (`w0618:13626-13630`),
   and nothing in the rows does the event or the credits. With the module off, 41970 can never be completed and 42085 is
   handed in with no celebration, until R1 exists. The README should say so and name R1's update once it lands. Not read.

Data note, no defect: 42085's `QuestFlags` 512 hides its rewards in the quest log (`QuestDef.h:160`); its three choice items
are shown at the turn-in (`q0604b`).

Rows defects:

- **R1** (high): D1, D2, D5, D9. On a rows world 41970 can never be completed, and 42085 is taken and handed in at once with
  no celebration. Fix: a rows wip package (`wip_updates/` per table) with ids from the free block **6300001-6300099**
  (Moonwhisper Coast's). The block was checked three ways:
  - `git grep -E '\b63000[0-9][0-9]\b'` over `sql/`, `modules/` and `src/` on fork/1181dev ad8d142a7: no hit; the same over
    `test-cases/` on fork/tc/cards-new-way 1cb4fac85: no hit;
  - every id is at most 6300099, below 16777215 (mediumint: `conditions.condition_entry`, `generic_scripts.id`);
  - no overlap with the blocks of the other zone SHEETs on fork/tc/cards-new-way: Undercity 1018101-1018199, Durotar
    1400001-1400099, Western Plaguelands 2800001-2800099, Thunder Bluff 3057001-3057099, Ashenvale 3310001-3310099,
    Teldrassil 3568001-3568099, Loch Modan 3800001-3800099, Balor 4169800-4169899, Stonetalon 4276001-4276099, Arathi
    Highlands 4500001-4500099, Searing Gorge 5100001-5100099, Ironforge 5200001-5200099, Westfall 5400001-5400099,
    Winterspring 6180001-6180099, Silverpine 6497001-6497099. The generator asserts the range.

  The quest script is planned under the quest's own id, not the block. `LoadQuestStartScripts` logs an error at every boot for
  an id that is no quest (`ScriptMgr.cpp:3555-3565`). 42085's `StartScript` is already 42085 (`w0507:838`), and no
  `quest_start_scripts` row with id 42085 exists in `sql/` (git grep; open check 6.5 and 6.7). R1 writes no
  `quest_end_scripts`.

  The rows:
  - `conditions`:
    - 6300001 QUESTTAKEN 9: 41970, 1 (incomplete);
    - 6300002 HAS_AURA_TYPE 77: 16 (`SPELL_AURA_MOD_STEALTH`), flags 0x1 (reversed: not stealthed);
    - 6300003 DISTANCE_2D_TO_POSITION 66: 849528, -585327, 5, 0 (hundredths of a yard; `IsWithinDist2d` with the bounding
      radius, as the module's `GetDistance2d`);
    - 6300004 POSITION_Z 68: -5, 0, 0, 0 (above -5); 6300005 POSITION_Z 68: 5, 1, 0, 0 (below 5) (D3);
    - 6300006 AND -1: 6300001, 6300002, 6300003, 6300004; 6300007 AND -1: 6300006, 6300005 (the first caravan);
    - 6300008 AND -1: 6300001, 6300002 (the triggers);
    - 6300020 SCRIPT_LOADED 62, flags reversed and swapped, so it is true only while no C++ script answers to Starstrider's
      script name (the step's source, Starstrider, as the condition's target). The flag bits are a wip check against
      `Conditions.h` and the Grim Reaches package's 9420001.
  - `generic_scripts`:
    - 6300001 KILL_CREDIT 8, datalong 51691, datalong2 0 (personal), the player as source;
    - 6300002 KILL_CREDIT 51692; 6300003 KILL_CREDIT 51693;
    - 6300040, the summons' own script (TEMP_SUMMON_CREATURE's dataint2): SET_REACT_STATE 59 passive, then MODIFY_FLAGS 4 on
      `UNIT_FIELD_FLAGS` adding `IMMUNE_TO_PLAYER | IMMUNE_TO_NPC | NON_ATTACKABLE_2 | PACIFIED` (`mw:365-370`).
  - `map_player_script`: (map 1, event 2 tick, script 6300001, condition 6300007, flags 0x3 alive only and not GM, interval
    250) (CV2, CV3; D4).
  - `areatrigger_generic_script`: (5660, 6300002, condition 6300008, flags 0x3) and (5661, 6300003, 6300008, 0x3) (CV7-CV9).
  - `quest_template` 42085: `SpecialFlags` 2 (DECISIONS 1; else left out, and the last step's QUEST_EXPLORED with it).
  - `quest_start_scripts` 42085: source Starstrider (the giver), target the player (`Player.cpp:14999-15002`). Every step has
    `condition_id` 6300020. Delays in whole seconds, D fixed at 14 (`mw:127-363`):
    - 0: MODIFY_FLAGS `UNIT_NPC_FLAGS` remove 3; SET_REACT_STATE passive; MODIFY_FLAGS `UNIT_FIELD_FLAGS` add the four flags;
      TALK 2593100 chat type yell;
    - 0, 2, 4, 6, 8, 10, 12, 14: TEMP_SUMMON_CREATURE 63093 at the eight points of `mw:63-73` in order, `TEMPSUMMON_TIMED_DESPAWN`,
      despawn delay (144 - i) s for point i (0-7), summoned at k+2i, so they go one a second from k+144 to k+151; dataint2 6300040;
    - 14: TALK 2593101 chat type text emote;
    - 22: TEMP_SUMMON_CREATURE 63202 at `mw:75`, timed despawn 121 s (gone at k+143), dataint2 6300040;
    - 23: CAST_SPELL 51187 on the nearest 63202 (target type 8, radius 30);
    - 24, 25, 26: TALK dataint 2593102, dataint2 2593103, dataint3 2593104 (random) by a random 63093 within 27 yd (target
      type 26, swapped so it speaks) (D7);
    - the ancestor, the nearest 63202 within 30 yd, swapped: 27 TALK 2593105; 37 TALK 2593106; 47 TALK 2593107 text emote;
      52 TALK 2593108; 67 TALK 2593109; 77 TALK 2593110; 92 TALK 2593111; 102 TALK 2593112; 117 TALK 2593113; 125 TALK
      2593114; 133 EMOTE 2 (bow);
    - 143: INTERRUPT_CASTS 51187 on Starstrider;
    - 152: MODIFY_FLAGS `UNIT_NPC_FLAGS` add 3; MODIFY_FLAGS `UNIT_FIELD_FLAGS` remove the four; SET_REACT_STATE back to the
      template's (aggressive); with DECISIONS 1, QUEST_EXPLORED 7, datalong 42085, datalong2 0 (no distance, as the C++).
  - Nothing for Torgan or the static celebrators: the rows already match.
  - Wip checks before the GO review:
    - the gate's flags (D11);
    - `map_player_script` with more than one map 1 tick row (6.5);
    - TARGET 26's radius column and whether the swap lets a buddy speak;
    - TEMP_SUMMON's despawn delay unit (ms or s) and its despawn type column;
    - MODIFY_FLAGS' set / remove option values;
    - that an `areatrigger_generic_script` row with flags 0x3 skips a GM;
    - `rows_lint` before compile.
  - Proof:
    - mw-caravans and mw-celebration green on i3 / w1, their R1 `expect_fail`s lifted;
    - on i1 / i2 / w2 still green, with no doubled yell (CE22) and nothing else doubled (1.7).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | CV2 / CV3 / CV7 / CV8 fall on a board objective not finished; CV3 / CV9 fall on a credit given to a GM; CV12 falls on a status other than COMPLETE; CV13 on a refused turn-in; CE2 / CE7 / CE10 / CE11 fall on a missing line; CE3 on a dialog opening during the event; CE5 / CE8 / CE13 / CE14 on missing or late units; CE9 on no channel; CE15 / CE18 on a closed dialog or refused turn-in; CE22 on a doubled yell. CV10, CV11 and CE19 could never fall, so they are not carded |
| 2. GM-set vs played | played: the clicks, the accepts, the turn-ins, the walks into the sites, the standing watch of the event. GM-set: the hops, the reads, the trash clears (`.aoedamage`), the GM passes, the setup lists (42084 rewarded, 41970 / 42085 absent) |
| 3. places a player cannot reach | none: the beach road and the hill are open ground; the first caravan's point may be shallow water (lab point 3) |
| 4. which world | in the game: Starstrider's `.npc aiinfo` class (W2) in both Setups; d6 / rows pinned by `depends` |
| 5. shortcut kills | the Fallen Ones by `.aoedamage` as trash only; nothing of the module is killed |
| 6. anchored windows | every window counts from a mark set by the act (`t`, `w1`, `w2`, `w3`, `k`, `r`); the line marks `e` and `a1` only narrow a window, under `when` |
| 7. scaled | none: the event is read at its full 138-153 s |
| 8. what the cards do not see | the E and U rows (3); module defects 2-7; D6-D8's randomness; the channel beam, the ghost visual and the bow (eyes: a shot at a1+50 and a1+106) |
| 9. console errors | `forbid_err` from Setup with `new_only`; no known line is allowed |
| 10. staleness | `depends` = `modules/mod-zone-moonwhisper-coast/`, the R1 update, `trt:crates/trt/` |
| 11. Setup does only its subject | mw-caravans: W2 on Starstrider, then Torgan (`setup_reason`); one hop per site with its clear (each site is a subject); mw-celebration: one hop and a 10 yd step to the watch spot (`setup_reason`), the premise quest by the setup list |
| 12. the seat | Orko (Horde) for both: Thunder Bluff's Horde quests and NPCs (4.1) |

## DECISIONS (for the reviewer; the default first)

1. Module defect 1, 42085 complete at accept. **Default:** R1 sets `SpecialFlags` 2 on 42085 and ends its script with
   QUEST_EXPLORED 42085. `FinishEvent`'s credit then works on C++, the quest means "watched the celebration" on both modes,
   and CE17 gets carded (CE16's read then says "[INCOMPLETE]"). Alternative: keep the data and record CE16. Both modes would
   still hand the quest in without watching, as long as the player waits out the 138-153 s.
2. R1's shape. **Default:** the package of 8.2: a `map_player_script` tick for the first caravan, two
   `areatrigger_generic_script` rows, and the gated `quest_start_scripts` 42085. Alternative for the first caravan: a new
   trigger row of the server's own. No: the client sends only the triggers of its own DBC, and the spot has none.
3. D6 and D8, the random spawn delays and despawn order. **Default:** accept R1's fixed schedule (every 2 s, D = 14 s; one
   despawn a second in point order). Alternative: two to four prepared orders, picked by START_SCRIPT with
   `SF_GENERAL_UNIFORM_PICK` (`ScriptMgr.h:1273`); more rows for a variation no card can judge.
4. D7, who says the celebrator lines. **Default:** a random 63093 within 27 yd of Starstrider; it may be one of the two static
   celebrators at 25-26 yd. Alternative: three fixed summons speak (points 3, 5 and 6, all under 23 yd), by giving those three
   their own generic script with a delayed TALK. The randomness is then lost instead.
5. Module defect 2, Starstrider never fights back. **Default:** fix the module (melee when no event runs); the rows already
   fight, so D10 closes with the fix. Alternative: keep him passive, and make R1 match (REACT_PASSIVE in his template, or a
   NullAI). That leaves a free kill of a quest giver on both modes.
6. Module defect 4, the update hook's cost. **Default:** keep it until the module is next touched; R1's tick runs at 250 ms.
   Alternative: throttle the hook now (500 ms); CV2's windows hold either.
7. The lead. **Default:** Orko alone on both cards, the content's faction. Alternative: none: an Alliance seat cannot take
   either quest.
8. CV5, the stealth gate. **Default:** uncarded (U): Orko has no stealth of his own. Alternative: a FALLBACK stealth aura by
   GM (`.aura`) before a walk-in, read as "no credit"; that tests a GM shortcut, not a player.

## Counts

40 mechanic rows: M 23, E 9, U 8. 22 of the 23 M are read by the cards (W2 as the world proof); W1 has none (a log read).

| Class | Rows |
|---|---|
| M (23) | W1, W2, CV2, CV3, CV7, CV8, CV9, CV12, CV13, CE2, CE3, CE5, CE7, CE8, CE9, CE10, CE11, CE13, CE14, CE15, CE16, CE18, CE22 |
| E (9) | CV1, CV4, CV6, CV10, CV11, CV14, CE1, CE19, CE23 |
| U (8) | W3, CV5, CE4, CE6, CE12, CE17, CE20, CE21 |

D: 14:

| Class | Count | D |
|---|---|---|
| rows wrong | 4 | D1, D2, D5, D9 |
| module wrong | 1 | D10 |
| accepted | 5 | D3, D4, D6, D7, D8 |
| equal on both | 4 | D11, D12, D13, D14 |

Module defects: 7 items: medium 1 (item 1), low 4 (items 2-5), trivial 1 (item 6), doc 1 (item 7). Rows defects: R1 (high, a
rows wip package, ids 6300001-6300099).

Escorts: none in the module, so `ResetEscort`'s X-as-Z defect (`ScriptedEscortAI.cpp:343`) does not touch it.

Old cards: none of the module's.

New cards: 2:

| Folder | Card | Lead |
|---|---|---|
| `The-Missing-Caravans` | mw-caravans | Orko (Horde) |
| `The-Moonhoof-Celebration` | mw-celebration | Orko (Horde) |
