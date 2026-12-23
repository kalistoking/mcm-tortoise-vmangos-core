# Desolace (map 1, zone 405): the audit sheet

Opus 5.5, 2026-11-15 (the coverage check of the zone module). Same structure as `test-cases/Westfall/SHEET.md`,
`test-cases/Loch-Modan/SHEET.md` and `test-cases/Thunder-Bluff/SHEET.md`; the escort model is Loch Modan's Miran and Westfall's
Daphne (an `npc_escortAI` started at a quest accept, reviewed in `test-cases/Loch-Modan/REVIEW-cards.md`). the owner’s rule of
2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows
identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong, A16; no divergence accepted).
Row ids (ME4, GZ6 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.10.

It covers the whole module `modules/mod-zone-desolace`: **nine registered names** (`de:1160-1212`), all legacy named scripts:
- `npc_melizza_brimbuzzle` (Melizza Brimbuzzle 12277): an `npc_escortAI` started by the accept of 6132 "Get Me Out of Here!"; she
  opens her cage, walks out of the Maraudine camp, calls two ambushes, gives the credit by the wranglers' spot, runs to Hornizz
  and talks with him.
- `npc_dalinda_malem` (Dalinda Malem 5644): an `npc_escortAI` started by the accept of 1440 "Return to Vahlarriel" (Alliance),
  the credit at point 18 of 19.
- `go_hand_of_iruxos_crystal` (176581): the use (with the Demon Pick) summons a Demon Spirit 11876 that attacks the user; it
  drops the Demon Box of 5381 "Hand of Iruxos" (Horde).
- `go_serpent_statue` (177673): the use (with the Gem of the Serpent) summons Lord Kragaru 12369 for 6027 "Book of the Ancients",
  with a 120 s lockout.
- `go_ghost_magnet` (177746) and `npc_magrami_spetre` (11560): the magnet placed by the Crate of Ghost Magnets draws up to eight
  Magrami Spectres in 120 s; they turn hostile at the magnet; their Ghost-o-plasm is 6134 "Ghost-o-plasm Round Up".
- `npc_cork_gizelton`, `npc_rigger_gizelton` and `npc_caravan_vendor`: the Gizelton Caravan, a 282-point loop across the
  south of the zone with two kodos and Rigger in formation, two camps (the vendors shown only while it camps), two quest
  stops (5943 "Gizelton Caravan" from Rigger, 5821 "Bodyguard for Hire" from Cork), three ambushes after each, the credit, and a
  despawn at the end of the loop.

With them, the base data those hooks lean on: the templates, spawns, paths (`script_waypoint` 12277, 5644, 11625), the texts
(`script_texts`, `broadcast_text`), the summons' own EventAI, the quests and their relations, the items and their spells, the
factions, and the core: `ScriptedEscortAI.cpp`, `GameObject::Use`, `TemporarySummon.cpp`.

**Count:** 79 mechanic rows: M 43, E 11, U 25 (42 M read by a new card; W1 is a log read for the lab). **Cards: 8** new (`de-`
prefix, none exist). No old card covers the module. **Rows today** (fork/1181dev **a19509941**, the base world and every dated
update): every creature of the module has `ai_name` '' and no rows name 12277, 5644, 11560, 11625, 11626, 176581, 177746 or the
quests in `creature_movement_template`, `creature_ai_events`, `gameobject_use_generic_script`, any script table, `sql/d6` or
`sql/wip_updates`; the only rows hook is the old `gameobject_scripts` 12609 (the statue summons Kragaru). On a rows world **six
quests can never be completed**: 6132, 1440, 5943 and 5821 (event quests, `SpecialFlags` 2), 5381 (no Demon Spirit, so no Demon
Box) and 6134 (no spectre); 5943 cannot even be taken (Rigger is never spawned); 6027 works by the old row, with differences
(D6). **A rows wip package is needed** (R1, section 8.2; free ids **5501001-5501099**, the block reserved for Desolace; quest
start scripts 6132, 1440, 5943 and 5821). **D: 15** (rows wrong 8, open 1, module wrong 2, accepted 0, equal on both 4).
**Module defects: 8 items** (medium 1, low 3, trivial 3, doc 1). **Rows defects: 1** (R1 high). **Lead faction (4.1):** every
card plays **One** (the level 60 Human Paladin) except de-iruxos, which plays **Orko alone** (5381 is Horde only).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-desolace/` on fork/1181dev **a19509941** (the module's last commit **bfc12d0a1**), read by `git
  show`. This worktree is tc/de-sheet off fork tc/cards-new-way. 1214 + 22 lines of C++, the README and the conf:
  - `de` = `src/desolace.cpp` (1214):
    - the header `de:17-27`: SDComment "Quest support: 5381", ContentData names only `go_hand_of_iruxos_crystal` (item 8).
    - the crystal `de:45-54`: `GOHello_go_hand_of_iruxos_crystal`: for a GOOBER, the user summons Demon Spirit 11876 at
      (-346.84, 1765.13, 138.39, o 5.91), `TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT` 15000, and it `AttackStart`s the user; `return
      true` (no quest check, no state change).
    - Melizza `de:59-248`: the enum `de:59-83` (quest 6132, cage 177706, texts -1000784 START, -1000785 FINISH, -1000786/-787/-788
      SAY_1-3, Marauder 4659, Bonepaw 4660, Wrangler 4655, Hornizz 6019; `POINT_ID_QUEST_COMPLETE` and `EVENT_COMPLETE` unused);
      the marauder spots (-1291.492, 2644.650, 111.556) and (-1306.730, 2675.163, 111.561), the wrangler spot (-1393.194,
      2429.465, 88.689); `npc_melizza_brimbuzzleAI` `de:98-232`: `JustStartedEscort` opens the cage within
      `INTERACTION_DISTANCE` (`de:117`); `WaypointReached`: 1 -> START to the player, `SetFactionTemporary(113,
      TEMPFACTION_RESTORE_RESPAWN)`; 4 -> two Marauders at each spot (random within 7 yd), `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN`
      25000, no attack order; 8 -> three times Bonepaw + Wrangler by the wrangler spot (random within 10 yd), the same despawn,
      each `AttackStart(player)`; 12 -> pause, `SetMaxPlayerDistance(100)`, face the player, dialogue step 6 in 200 ms; 19 ->
      pause, dialogue step 0. The dialogue `de:174-221`: 0 face Hornizz (30 yd), SAY_1, 4 s; 1 SAY_2, 5 s; 2 SAY_3, 4 s; 3
      unpause; 6 FINISH to the player, `GroupEventHappens(6132)`, 2 s, `ClearTemporaryFaction`, `SetRun(true)` (`de:214`),
      unpause. `UpdateAI` runs the dialogue, the base `UpdateAI` and its own `DoMeleeAttackIfReady` (a second melee call).
      `QuestAccept` `de:239-248`: `Start(false, player, quest)`, no instant respawn, `return true`.
    - Dalinda `de:259-306`: `JustRespawned` sets `UNIT_FLAG_IMMUNE_TO_NPC`, then the base; `JustStartedEscort` stands her up;
      point 18 -> `GroupEventHappens(1440)`. `QuestAccept`: `SetFactionTemporary(10, RESTORE_RESPAWN)`, `IMMUNE_TO_NPC` removed,
      `Start(false, player, quest)`.
    - the statue `de:307-378`: Kragaru 12369, quest 6027; `go_serpent_statueAI` (state, a 120 s timer that sets the GO ready
      and clears `IN_USE`; `CheckCanStartEvent` = no state and the last Kragaru's guid not found on the map; `SetInUse`: GO
      active, `IN_USE`, 120 s); `GOHello` `de:358-378`: for a BUTTON, with the AI allowing and 6027 INCOMPLETE:
      `pGo->SummonCreature(12369, 0, 0, 0, 0, TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT, 310000)` (0, 0, 0 = the GO's own place at
      contact distance, `Object.cpp:2240-2241`), `SetRespawnDelay(350000)`, `SetInUse`; `return true` in every case.
    - the magnet `de:379-467`: the enum (spectre 11560, magnet 177746, aura 177749, curse 18159, place 19588, destroy 19571
      unused, blue 17327, green 18951, `FACTION_NEUTRAL` 634 unused, `FACTION_ENNEMY` 16); `go_ghost_magnetAI`: the constructor
      (a big timer 120 s, the first spectre in 5 s, eight to send; a spawned 177749 within 30 yd -> state 0, no spectre; else
      state 1 and `SummonGameObject(177749)` at itself for 120 s); `UpdateAI`: while state 1, a spectre every 3-8 s up to eight,
      state 0 after 120 s; `spawnSpetre`: a random point within 40 yd, `TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT` 120000,
      `SetRespawnDelay(425000)`, `DefineMagramiMagnet` (the magnet's guid); `MagramiSpectreDied`: another spectre while state 1.
    - the spectre `de:472-570`: `Reset` puts the blue or the green aura, the curse timer 5-9 s; `MovementInform` point 2 or
      `JustReachedHome` -> green: blue off, green on, faction 16; `UpdateAI`: Curse of the Fallen Magram 18159 on the victim
      unless it has it (retry 5 s, else 15-21 s), melee; `UpdateAI_corpse` (`CreatureAI.h:258`, called `Creature.cpp:992`): 20 s
      after death -> the magnet's `MagramiSpectreDied`; `DefineMagramiMagnet` `de:570`: home = the magnet's contact point,
      `MovePoint(2, ..., MOVE_PATHFINDING)`.
    - the caravan `de:578-1130`: `CaravanTalk` (bottom: leave 7506, announce 7475, ambush 7330/7331/7332, complete 7333; top:
      7505, 7474, 7310/7311/7312, 7334); the points (bottom: camp 279, announce 14, ambush 28/34/40, complete 42; top: camp 141,
      announce 164, ambush 173/181/188, complete 195; end 281); `QUEST_BOTTOM` 5943, `QUEST_TOP` 5821; the ambushers
      `de:636-662` (bottom: Doomwarder 4677, Nether Sorceress 4684, Lesser Infernal 4676 at each of 28/34/40; top: Kolkar
      Ambusher 12977 and Waylayer 12976 at 173/181/188); the members `de:666-671` (kodo at 26 yd, Rigger at 18 yd, kodo at 8 yd,
      angle 3.14; Cork's own formation 32 yd / 6.28); `npc_cork_gizeltonAI` `de:673-1130`: the guids (`de:682-684`: the
      module's own player guid, not the base escort's); `SummonCaravan` (`TEMPSUMMON_DEAD_DESPAWN` 30000, active; a failed
      summon -> `DespawnCaravan`); `JustDied` -> `FailEscort` (`DespawnCaravan`, then the held player's
      `GroupEventFailHappens(m_bRigger ? 5943 : 5821)`); `DespawnCaravan` (`de:760-771`: `DespawnOrUnsummon` of the others, Cork
      `ForcedDespawn`); `CaravanFaction` (`de:773-800`: 495 and `IMMUNE_TO_NPC` off, or back); `SummonAmbusher`
      (`GetWalkRandomPosition` 20 yd, five tries, `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN` 30000, `de:815-819`); `Ambush`
      (`de:832-862`: bottom 3 per wave with Rigger's line, top 4 per wave with Cork's); `AddToFormation` (`de:868-872`:
      `JoinCreatureGroup`, formation move, aggro together); `JustSummoned` (Rigger: guid kept, quest giver flag off, then as a
      kodo: formation; any other: one more enemy, `AttackStart` on a random caravan member, Cork included);
      `SummonedCreatureJustDied` (`de:897`: Rigger or a kodo -> `FailEscort`; any other -> one less, at 0 unpause; no
      `SummonedCreatureDespawn`, item 1); `ResumePath` (the module's player guid, quest giver off, wait for the depart);
      `GiveQuest` (`de:936-947`: Rigger's flag if `m_bRigger`, else Cork's); `CaravanWalk` (`de:949-952`); `DoVendor`
      (`FindNearestCreature` Super-Seller if `m_bRigger` else Vendor-Tron, 100 yd, `SetVisibility`); `WaypointReached`: camp ->
      pause, walk (`de:972`), 10 min, the vendor shown; announce -> pause, quest flag on (`de:982`), the yell at once, a 10 s
      depart once a player takes it; ambush (only with a held player) -> pause + `Ambush`; complete -> with the player found: the
      line, `GroupEventHappens` within 100 yd; the guid cleared, `CaravanFaction(false)`, run (`de:1015`), `m_bRigger` flipped;
      end -> `DespawnCaravan`. `UpdateEscortAI`: init after 2 s (`SummonCaravan`, `Start()` with no player and no quest); camp
      over -> leave line, vendor hidden, unpause; waiting -> a zone yell every 3 min, after more than 5 `ResumePath(nullptr)`;
      depart after 10 s -> `CaravanFaction(true)`, unpause.
    - `QuestAccept_npc_cork_gizelton` (5821 -> `ResumePath`), `QuestAccept_npc_rigger_gizelton` (5943 -> the nearest Cork
      within 100 yd, `ResumePath`); `npc_caravan_vendorAI` `de:1136-1149` (`VISIBILITY_OFF` in the constructor).
    - `AddSC_desolace` `de:1160-1212`: the nine names. Every struct is registered (no dead code); every timer reads its unit by
      guid (`GetMap()->GetCreature(guid)`); no raw unit pointer is held across updates (`de:404` is a local list).
  - `ldr` = `src/mod_zone_desolace_loader.cpp` (22): reads `mod-zone-desolace.Enable` (default true); logs
    "[mod-zone-desolace] disabled by mod-zone-desolace.Enable -- no script registered", or calls `AddSC_desolace()` and logs
    "[mod-zone-desolace] Desolace's scripts registered from the module".
  - `conf` = `conf/mod-zone-desolace.conf.dist`: `mod-zone-desolace.Enable = 1`.
  - `readme` = `README.md`: taken from `src/scripts/world/desolace.cpp` (gone from `src/` on fork/1181dev); "the core gives the
    creatures their `ai_name`" (item 8).
- **Core** at fork/1181dev, read by `git show`:
  - `esc` = `ScriptedEscortAI.cpp`: `:17-18` max player distance 100, assist 40; `:30` the first move 2500 ms after the start;
    `:95-134` `AssistPlayerInCombat` (CAN_ASSIST, 40 yd, line of sight); `:136-166` `MoveInLineOfSight`; `:168-180` the base
    `JustDied` (`GroupEventFailHappens`, the escorting guid cleared); `:182-197` `JustRespawned`; `:199-214` `EnterEvadeMode`
    (`ReturnToCombatStartPosition` while escorting); `:216-247` `IsPlayerOrGroupDeadOrAway` (the group: every online member
    dead, beyond 100 yd or `!IsCurrentQuest(quest)`; alone: dead or beyond 100 yd; no player -> false); `:249-334` `UpdateAI`
    (waypoints only out of combat and not returning; the end of the path `:256-287`: `ResetCreature`, quest giver flag,
    `DisappearAndDie`, a respawn only if instant; the lost check `:311-331`: no quest giver flag, out of combat, every 5 s ->
    `JustDied(nullptr)` + `ResetEscort`); `:336-353` `ResetEscort` (quest giver flag, `GetRespawnCoord(fRetX, fRetY, fRetZ, &o)`,
    `NearTeleportTo(fRetX, fRetY, fRetZ, o)`, `DisappearAndDie`); `:375-437` `MovementInform` (a point counts within 10 yd);
    `:472-534` `Start` (refused in combat `:474` or while escorting `:480`; npc flags 0 `:517`; walk unless run); `:557-562`
    `GetAIInformation` ("EscortAI. Player %u [maxDist=%f]. State=0x%x", "CurrentWaypoint: %u/%u ..."); `:564-598`
    `ReturnToCombatStartPosition` (`:575` `GetCombatStartPosition(fPosX, fPosY, fPosZ)`).
  - `GameObject.cpp`: `:1278-1284` a GM is sent objects a player is not; `:1323` `ActivateToQuest`; `:1555-1590` `Use` (the
    AI's `OnUse`, then `gameobject_use_generic_script` with `GO_USE_HANDLED`); `:1601` `OnGameObjectUse` (a true return ends
    the use); `:1626-1641` BUTTON (`UseDoorOrButton`, `gameobject_scripts` by guid, the user as source); `:1742-1800` GOOBER.
  - `SpellEffects.cpp`: `:1887` `SendLoot` (door, button, goober -> `Use`); `:1947` `EffectOpenLock`; `:3519`
    `EffectSummonObjectWild`.
  - `Object.cpp:2206-2272` `SummonCreature` (0, 0, 0 -> the summoner's place at contact distance); `Object.h:87-94` the summon
    types (1 `TIMED_OR_DEAD`, 4 `TIMED_DESPAWN_OUT_OF_COMBAT`, 8 `MANUAL`); `TemporarySummon.cpp:50-66` (out of combat only,
    dead counts as out of combat), `:124-146` (`TIMED_OR_DEAD`: the clock runs alive and out of combat, reset by combat; gone
    with the corpse), `:245`, `:275` `SummonedCreatureDespawn` on the summoner's AI.
  - `ScriptCommands.cpp:708-805` `SCRIPT_COMMAND_TEMP_SUMMON_CREATURE` (the position, the unique flags, `dataint3` the attack
    target, `dataint4` the despawn type); `ScriptMgr.h:2512-2521` the escort factions 10, 113, 495.
  - `Player.cpp`: `:15969` `AreaExploredOrEventHappens`; `:15994` `GroupEventHappens` (members at reward distance; alone, no
    distance); `:16011` `GroupEventFailHappens` (members with the quest incomplete).
  - `Commands.cpp`: `:4228` `.quest status` (the status line `:4276`); `:4979` `.respawn` (a selected dead creature, or every
    dead one in sight); `:6883` `.gps`; `:10715` `.npc aiinfo`. `Chat.cpp:919` `.die`, `:972` `.aoedamage`.
- **Rows** (`sql/base/tw_world_*.sql` and `sql/database_updates/world/*.sql` at a19509941, read as files):
  - `ct` = `tw_world_creature_template.sql:117-118`, and `w0510` = `20260510092659_world.sql:2243` (a REPLACE of the same
    rows): 12277 Melizza (39, faction 474, quest giver, `flags_extra` 1048576 CAN_ASSIST, walk 1, run 1.14286); 5644 Dalinda
    (35, faction 10, quest giver, `unit_flags` 4610 = non-attackable + immune to NPCs + PvP, `flags_extra` 1572864); 11560
    Magrami Spectre (38-39, faction 634 in the base, **7 after w0510**, spell list 115600, loot 11560); 11625 Cork (38, faction
    35, quest giver, `unit_flags` 512, walk 1, run 0.857143); 11626 Rigger (36, faction 35, quest giver); 12245 Vendor-Tron 1000
    (38, 35, `npc_flags` 5); 12246 Super-Seller 680 (36, 35, `npc_flags` 4); 11564 caravan kodo (35, faction 35). All `ai_name`
    '' with the module's `script_name`. The summons: 4655 Wrangler (37-38, faction 134, EventAI), 4659 Marauder (39-40, 134,
    EventAI), 4660 Bonepaw (37-38, 134), 4676 Lesser Infernal (36-37, 90), 4677 Doomwarder (37-38, 90), 4684 Nether Sorceress
    (39-40, 90, EventAI), 12976 Kolkar Waylayer (33-34, 130, EventAI), 12977 Kolkar Ambusher (34-35, 130, EventAI), 11876 Demon
    Spirit (37, faction 954, EventAI 1187601 "Cast Summoned Demon on Spawn", loot 11876), 12369 Lord Kragaru (38, faction 74,
    EventAI 1236901 cleave, spell list 123690). 6019 Hornizz (30, faction 69, quest giver); 5642 Vahlarriel (37, faction 124,
    EventAI flee); 5643 Tyranis (36, faction 16).
  - `cre` = `tw_world_creature.sql:57-58`: Melizza 29197 (-1151.77, 2707.09, 111.197), respawn 300; Dalinda 2562736 (-330.445,
    1768.92, 139.565), respawn 25, `creature_addon` stand state 8 (kneel); Cork 28714 (-1888.72, 2458.89, 59.8224), respawn
    1800, `spawn_flags` 1 (active); Super-Seller 29119 (-1926.6, 2412.79); Vendor-Tron 29117 (-711.45, 1444.69); Hornizz 29066
    (-1401.4, 2082.97); Vahlarriel 26954 (97.81, 1246.16); Taiga Wisemane 11624 guid 28522 (-1592.93, 3072.68); Azore Aldamort
    11863 guid 28131 (-362.255, 2485.14); Smeed Scrabblescrew 11596 guid 27923 (-1402.43, 1497.07). No spawn of Rigger,
    Kragaru, the spectres or the Demon Spirit.
  - `got` = `tw_world_gameobject_template.sql` (and `20260508192404_world.sql:47`): 176581 Hand of Iruxos Crystal (goober,
    lock 1219, quest 5381); 177673 Serpent Statue (button, lock 1299); 177706 Melizza's Cage (door); 177746 Ghost Magnet
    (generic, aura 177749); 177749 Ghost Magnet Aura; 177748 Ghost Magnet Spell Focus (focus 1023, 30 yd). Spawns: crystal
    32541 (-347.299, 1762.85, 138.371); cage 30188 (-1152.08, 2707.2); statue 12609 (252.513, 2963.7, 1.642); the focus 99892
    (-2294.54, 1378.29, 63.6). No magnet spawn.
  - `gos` = `tw_world_gameobject_scripts.sql:58`: id 12609, delay 2, command 10 (summon) 12369, 300000 ms, `dataint3` -1 (no
    attack), `dataint4` 1 (`TIMED_OR_DEAD`), at (251.381, 2962.47, 2.76527, o 0.860446). Nothing for 32541 or 30188; nothing in
    `gameobject_use_generic_script` for 176581, 177673, 177706, 177746.
  - `qt` = `tw_world_quest_template.sql:167-168` and `20260507165648_world.sql:866`: 1440 (33, min 30, races 589, flags 2,
    special 2, prev 1439 by `20260516210743_world.sql:1409`); 5381 (38, min 32, races 434, source item 14523, needs 13542 and
    14523); 5821 (35, min 30, special 2); 5943 (38, min 32, special 2); 6027 (38, min 30, prev 5741, source 15766, needs 15803);
    6132 (39, min 34, special 2); 6134 (39, min 34, source 15848, needs 15848 x1 and 15849 x8). `StartScript` and
    `CompleteScript` 0 for all.
  - `rel` = `20260507184157_world.sql`: Dalinda gives 1439 (ender) and 1440, Vahlarriel ends 1440; Taiga gives and ends 5381;
    Cork gives 5821, Rigger 5943, Smeed ends both; Azore gives and ends 6027; Hornizz gives 6134 and ends 6132 and 6134; Melizza
    gives 6132.
  - loot: 11560 -> 15849 (quest, 80 %); 12369 -> 15803 (100 %); 11876 -> 13542 (100 %). Items: 14523 Demon Pick (spell
    18559, open lock), 15766 Gem of the Serpent (19470, open lock), 15848 Crate of Ghost Magnets (19588, Place Ghost Magnet:
    summon object 177746, focus 1023); all bound quest items, charges 0.
  - `st` = `tw_world_script_texts.sql:52`: -1000784 "Thanks $N. Now let's get out of here!", -1000785 "We made it! Thanks
    again! I'm going to run ahead!", -1000786 "Hey Hornizz! I'm back! ...", -1000787 "We're going to have to scratch the
    Maraudines off our list. ...", -1000788 "Well, I'm off to the Gelkis. ...", all says.
  - `bt` = `tw_world_broadcast_text.sql:49`: 7310-7312, 7330-7334 (says), 7474 (Cork's zone yell, "... on the road east of
    Kormek's Hut ..."), 7475 (Rigger's zone yell, "... on the road east of Shadowprey village"), 7505, 7506 (the leave lines).
  - `swp` = `tw_world_script_waypoint.sql:44`: 12277 points 1-24 (1 wait 1000; 4 at 100 yd of path, 8 at 267, 12 at 408 by the
    wrangler spot, 19 at 761 by Hornizz, 24 at 886); 5644 points 1-19 (18 at 252 yd, 19 at 278; no waits); 11625 points 0-281
    (14 at 278 yd, 28 at 510, 42 at 759, 141 at 2883, 164 at 3380, 195 at 3976, 279 at 5712, 281 at 5740; no waits). No
    `script_escort_data`.
  - `fac` = `tw_world_faction_template.sql`: 7 neutral (no masks); 10 (friendly 2, flags 2056); 16 (hostile 1); 35 (friendly
    1); 69 and 474 neutral; 74, 90, 130, 134, 554, 954 hostile; 113 (our 1, friendly 1); 124 (friendly 2, hostile 4); 495 (our
    1, friendly 1, hostile 8); 634 (our 8, no hostile).
  - conditions in use: 230121 (type 62, "the C++ runs"), 230126 (25 escort, 2, 100 yd), 230130 (25 escort, 1), 999 (43, out of
    combat), by `20261101141500_world.sql:74`.
  - No `quest_start_scripts` or `quest_end_scripts` for 1440, 5381, 5821, 5943, 6027, 6132, 6134. Nothing in `sql/d6`,
    `sql/wip_updates` or any dated update after 20260510092659 names a Desolace creature, object or quest (the hits of 11625,
    11626 and 11876 there are text and spell ids of other packages). No rows package exists.

## 1. Inventory

### 1.1 Units, objects, quests (map 1)

| Entry | Name | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|
| 12277 | Melizza Brimbuzzle | 29197 in her cage | `npc_melizza_brimbuzzleAI` (EscortAI) | `AggressorAI` / default (`ai_name` '') |
| 5644 | Dalinda Malem | 2562736, kneeling | `npc_dalinda_malemAI` (EscortAI) | default |
| 11625 | Cork Gizelton | 28714, active | `npc_cork_gizeltonAI` (EscortAI) | default; stands at his spawn |
| 11626, 11564 | Rigger, the kodos | summoned by Cork | formation members (no script AI for the kodos; Rigger only `QuestAccept`) | never summoned |
| 12245, 12246 | the vendors | 29117, 29119 | `npc_caravan_vendorAI` (hidden) | default, always shown |
| 11560 | Magrami Spectre | summoned by the magnet | `npc_magrami_spetreAI` | never summoned |
| 11876, 12369 | Demon Spirit, Lord Kragaru | summoned | `CreatureEventAI` (their rows) | 12369 by `gos` (EventAI); 11876 never |
| 4655, 4659, 4660, 4676, 4677, 4684, 12976, 12977 | the ambushers | summoned | their EventAI / default | never summoned |
| 176581, 177673, 177746 | crystal, statue, magnet | 32541, 12609, placed by 19588 | the module's GO scripts | the default use (crystal: nothing; statue: `gos`; magnet: nothing) |
| 6132, 1440, 5381, 6027, 6134, 5943, 5821 | the quests | | completed by the module | 6027 only |

### 1.2 The way in and the way

- **Melizza** is in her cage in the Maraudine camp north of Hornizz (the cage 0.3 yd from her). Hostile near the cage: a
  Maraudine Mauler at 15 yd and two Scouts at 31 yd; a Scout 7 yd from point 4 and two 16-19 yd from point 8; Ambereye
  basilisks and reavers 18-40 yd from the marauder spots and point 8 (level 38-42). A level 60 pulls from about 23 yd at the
  most (lesson f) and these are grey to One: they attack only what comes close. Her path: walk (2.5 yd/s) 408 yd to point 12 (about
  165 s plus the fights), then run (about 8 yd/s) 353 yd to point 19 by Hornizz (about 44 s), 13 s of talk, then 125 yd to 24.
  Marauder spot 1 lies 0.6 yd off the path between points 6 and 7 (about 56 s after point 4); spot 2 is 32 yd off. The
  wrangler spot is 3.5 yd from point 12, 136 yd from point 8.
- **Dalinda** kneels in Thunder Axe Fortress; nine Burning Blade (faction 554, 32-33) stand within 33 yd. She is
  non-attackable (`unit_flags` 0x2), so nothing can kill her. Her path: 278 yd walked (about 101 s plus 2.5 s), the credit at
  point 18, the end 26 yd later. The ender Vahlarriel stands 670 yd east of the end.
- **The crystal** is 18 yd from Dalinda, in the same courtyard: fourteen Burning Blade within 33 yd. Taiga Wisemane (5381)
  stands 1800 yd away in the north-west.
- **The statue** is on the Slitherblade shore in the north-east: naga at 8, 15, 21, 32 and 36 yd.
- **The magnet** works only within 30 yd of the focus 99892 in the Magram burial ground: five Undead Ravagers at 21-31 yd, an
  Outcast Necromancer at 38 yd.
- **The caravan** starts at Cork's spawn east of Kormek's hut. Its loop (no player): walk 278 yd to point 14 (about 111 s
  after the init), wait for a taker (a zone yell every 3 min, leaves after the sixth: about 15-18 min), walk 481 yd to point 42
  (three ambush stops only with a taker), run 2124 yd to the camp at 141 (about 6 min), camp 10 min, walk 497 yd to 164, wait
  again, walk 596 yd to 195, run 1736 yd to the camp at 279, camp 10 min, walk 28 yd to 281 and despawn; Cork comes back 1800 s
  later (spawn respawn) and starts again. One loop with no taker is about 1.8 h. A Raging Thunder Lizard stands 39 yd from the
  start, a Whirlwind Ripper 33 yd from point 14, a Nether Maiden and a Lesser Infernal 28-38 yd from point 42; the caravan's
  faction while escorting (495) is hostile to monsters, so it may fight them (lab 7.9).
- **The hops:** `.go creature 29197`, `.go creature 2562736`, `.go creature 28714` (the live spot), `.go object 32541`, `.go
  object 12609`, `.go object 99892`, and the enders by guid.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr` | none (not loaded), or the disabled line; "Script not found" lines for the nine names | the world log at start: a log read for the lab (6.9) | M | n/a | none |
| W2 | the subject's AI class | the module class (`.npc aiinfo`, the EscortAI lines `esc:557-562` for Melizza, Dalinda and Cork) | `AggressorAI` or the default today; `CreatureEventAI` after R1 | `.npc aiinfo` on the card's subject (or on a nearby module NPC for the GO cards: Dalinda for de-iruxos, Hornizz has none, so the magnet and statue cards read the W proof from the run's world name and the summon's class), the reply waited for | M | n/a (the proof) | all |
| W3 | the module unloaded while running | units already spawned keep the C++ AI | the rows from the next respawn | none: a console command | U | D11 | none |

### 1.4 Melizza's escort, "ME" (quest 6132)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ME1 | the accept starts the escort: npc flags 0, walk, the first move 2.5 s later | `de:239-248`, `esc:30`, `esc:517` | none: "npcFlags: 2." stays (R1) | Accept: `.npc info` at acc+1 "npcFlags: 0."; `.gps` on her at acc+6 more than 2 yd from her spawn | M | D1 | de-melizza |
| ME2 | the cage opens at the start | `de:117` | none (R1: open the door) | judged by the wire: `go~ 177706 state 1 -> 0` in acc .. acc+3 (no client call reads a door's state; the wire log does) | U | D1 | de-melizza |
| ME3 | point 1: "Thanks $N. Now let's get out of here!" to the player, faction 113 | `de:WaypointReached 1`, `st` | none (R1) | Accept: -1000784 (benilla, unverified) in acc..acc+8, mark p1; `.npc info` "Faction: 113." at p1+1 | M | D1 | de-melizza |
| ME4 | point 4: four Marauders 4659 at two spots, `TIMED_OR_DEAD` 25 s, no attack order | `de:WaypointReached 4` | none (R1) | Out: four wire `seen 4659` in p1+30..p1+60, mark m4 | M | D2 | de-melizza |
| ME5 | the marauders vanish alive 25 s out of combat, usually before she reaches spot 1 about 56 s later (item 2) | `TemporarySummon.cpp:124-146`, `swp` | R1 the same | none judged: `gone 4659` with no "dies." line recorded (lab 7.1) | U | D14 | de-melizza (recorded) |
| ME6 | point 8: three Bonepaws 4660 and three Wranglers 4655 by the wrangler spot, each attacks the player | `de:WaypointReached 8` | none (R1) | Wranglers: three `seen 4660` and three `seen 4655` in m4+15..m4+90, mark w; a wire attack start of 4655 or 4660 on One in w..w+40; then six "X dies." lines (4655, 4660 only) by One's blows in w..w+120, mark k; FALLBACK `.aoedamage` at w+100 with the count of deaths recorded | M | D2 | de-melizza |
| ME7 | she joins the player's fights within 40 yd (CAN_ASSIST) and pauses the path while she fights | `esc:95-134`, `esc:249-334` | none (R1: the assist rows) | none judged: her melee lines in the combat log recorded | U | D1 | de-melizza (recorded) |
| ME8 | point 12: "We made it! ..." to the player and the credit of 6132 for the group | `de:174-221`, `Player.cpp:15994` | **never** (R1) | Credit: -1000785 in k..k+60, mark c; the quest log's 6132 complete in c-2..c+5; `.quest status 6132` "[COMPLETE]" at c+3 | M | D1 | de-melizza |
| ME9 | 2 s later: the faction cleared, she runs | `de:214` | none (R1) | none judged: `.npc info` "Faction: 474." and her wire speed recorded | U | D1 | de-melizza (recorded) |
| ME10 | point 19: she faces Hornizz and says SAY_1, SAY_2, SAY_3, 4 s and 5 s apart | `de:174-221`, `swp` | none (R1) | Hornizz: -1000786, -1000787, -1000788 in order in c+30..c+90 (One follows her) | M | D1 | de-melizza |
| ME11 | point 24: the end of the path: she disappears (respawn 300 s, not instant) | `esc:256-287`, `cre` | none (R1) | End: wire `gone 12277` in h3..h3+40 (h3 = the third line) | M | D1 | de-melizza |
| ME12 | the lost check: the player (or the whole group) dead or beyond 100 yd while she is out of combat: 6132 fails before point 12, nothing after it but the reset | `esc:216-247`, `esc:311-353` | none (R1, D4) | none here: the same base code is read by de-dalinda-lost (DA7) | U | D4 | none |
| ME13 | the group: a member not on 6132 counts as lost (`IsCurrentQuest`); the credit for members at reward distance | `esc:216-247` | R1 per DECISIONS 6 | none: one player | U | D4 | none |
| ME14 | `SetMaxPlayerDistance(100)` at point 12: the default already | `de:WaypointReached 12`, `esc:17` | nothing to copy | none: no effect | E | = | none |
| ME15 | the turn-in of 6132 at Hornizz | `rel` | the same rows | Turn-in: Hornizz's dialog, 6132 rewarded (`.quest status` "Rewarded: Yes") | M | = | de-melizza |
| ME16 | the second melee call in `UpdateAI` | `de:UpdateAI` | nothing to copy | none: no visible effect | E | = | none |
| ME17 | an accept while she fights: `Start` refused, the accept silent | `esc:474` | R1 ends its start script | none: nothing fights her in the cage | U | = | none |

### 1.5 Dalinda's escort, "DA" (quest 1440)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DA1 | she kneels at her spawn, immune to NPCs after each respawn | `cre` (addon stand 8), `de:259-287` | the addon on both; the immune flag is the template's | none: base data | E | = | none |
| DA2 | the accept: faction 10 (no change), immune to NPCs off, the escort starts walking, npc flags 0 | `de:294-306`, `esc:517` | none (R1) | Accept: `.npc info` at acc+1 "npcFlags: 0." and "Faction: 10." | M | D3 | de-dalinda, de-dalinda-lost |
| DA3 | she stands up at the start | `de:JustStartedEscort` | none (R1) | not judged: a shot at acc+3, recorded (no client call and no wire line reads a stand state) | U | D3 | de-dalinda (record) |
| DA4 | the 19 points, walked, the first move 2.5 s after the accept | `swp`, `esc:30` | none (R1) | Walk: `.gps` on her at acc+50 more than 80 yd from her spawn and within 30 yd of the path's point 10 (lab 7.2 widens it) | M | D3 | de-dalinda |
| DA5 | point 18: 1440 complete for the group | `de:WaypointReached 18` | **never** (R1) | Credit: the quest log's 1440 complete in acc+95..acc+140, mark c; `.quest status 1440` "[COMPLETE]" at c+2 | M | D3 | de-dalinda |
| DA6 | point 19: the end: she disappears and is back at her spawn 25 s later, kneeling, the quest giver flag back | `esc:256-287`, `cre` | none (R1) | End: wire `gone 5644` in c..c+20; One hops back, `seen 5644` in c+25..c+60; `.npc info` "npcFlags: 2." | M | D3 | de-dalinda |
| DA7 | the lost check: One beyond 100 yd out of combat: 1440 fails, she is put home, disappears and comes back | `esc:216-247`, `esc:311-353` | none (R1) | Away: One runs 140 yd off, mark l; the quest log's 1440 failed in l..l+20, mark f; `.quest status 1440` "[FAILED]" at f+1; back: `seen 5644` at her spawn in f..f+60, "npcFlags: 2." | M | D4 | de-dalinda-lost |
| DA8 | her death fails 1440 | `esc:168-180` | R1's failure condition | none: she is non-attackable | U | D4 | none |
| DA9 | the group's lost rule (`IsCurrentQuest`) and the return to the fight's start point | `esc:216-247`, `esc:564-598` | R1 per DECISIONS 6 (the return by START_MAP_EVENT `datalong4` 6) | none: one player, no fight (she cannot be attacked) | U | D4 | none |
| DA10 | the turn-in of 1440 at Vahlarriel | `rel` | the same rows | Turn-in: `.go creature 26954` (FALLBACK hop, 670 yd), the dialog, 1440 rewarded | M | = | de-dalinda |

### 1.6 The Hand of Iruxos crystal, "IR" (quest 5381)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| IR1 | the Demon Pick on the crystal: a Demon Spirit 11876 at (-346.84, 1765.13) attacks the user | `de:45-54`, `SpellEffects.cpp:1887`, `GameObject.cpp:1601` | none: the default GOOBER use (no event, no `gos` row) (R1) | Use: Orko uses the pick on the crystal (the item's spell on the object), mark u; wire `seen 11876` in u..u+10; a wire attack start of 11876 on Orko in u..u+14 (19470 and 18559 cast 5 s, castingTimeIndex 6) | M | D5 | de-iruxos |
| IR2 | the spirit goes 15 s after its last fight | `de:45-54`, `TemporarySummon.cpp:50-66` | R1 the same | none judged: Orko kills it | U | D5 | none |
| IR3 | no quest check, no cooldown: every use another spirit (item 3) | `de:45-54` | R1 per DECISIONS 7 | none judged: one use; the Demon Box is unique (max 1) | U | D5 | none |
| IR4 | the spirit's own EventAI (Summoned Demon on spawn) | `aie` 1187601 | the same rows | none judged: recorded | E | D12 | none |
| IR5 | its death drops the Demon Box: 5381's objectives done | loot 11876, `qt` | the same rows (once the spirit comes) | Kill: "Demon Spirit dies." in u..u+60, mark k; loot; the quest log's 5381 complete in k..k+20 | M | D5 | de-iruxos |
| IR6 | the crystal is usable only by holders of 5381 | `GameObject.cpp:1323`, `got` | the same | none: base data | E | = | none |
| IR7 | the turn-in at Taiga Wisemane | `rel` | the same | Turn-in: `.go creature 28522` (FALLBACK hop, 1800 yd), the dialog, 5381 rewarded | M | = | de-iruxos |

### 1.7 The Serpent Statue, "KR" (quest 6027)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KR1 | the Gem of the Serpent on the statue: Lord Kragaru 12369 at the statue | `de:358-378`: at once, at contact distance, `TIMED_DESPAWN_OUT_OF_COMBAT` 310 s | `gos` 12609: after 2 s at (251.381, 2962.47), `TIMED_OR_DEAD` 300 s, no attack | Use: One uses the gem, mark u; wire `seen 12369` in u..u+14 (a 5 s cast, castingTimeIndex 6); `.gps` on him at u+12 within 6 yd of the statue | M | D6 | de-kragaru |
| KR2 | C++ only with 6027 INCOMPLETE; nothing otherwise | `de:358-378` | `gos` summons for anyone who can open the lock (R1, DECISIONS 5) | none: the gem is a quest item; a player without the quest cannot hold it (a GM `.additem` is not a player) | U | D6 | none |
| KR3 | C++: no second Kragaru while one is on the map, and a 120 s lockout | `de:314-353` | none: each use summons (R1) | none: a second use while he lives is not played (on C++ his blows abort the 5 s cast; on the rows the cast lands and a second Kragaru breaks the Kill) | U | D6 | none |
| KR4 | the despawn: out of combat 310 s (corpse included) vs `TIMED_OR_DEAD` 300 s | `de:368`, `gos` | R1 per DECISIONS 5 | none: longer than the card | U | D6 | none |
| KR5 | his death drops the Book of the Ancients: 6027 complete | loot 12369 | the same rows | Kill: "Lord Kragaru dies." in u..u+90 by One's blows, mark k; the quest log's 6027 complete in k..k+20 | M | = | de-kragaru |
| KR6 | his own EventAI (cleave) and spell list | `aie` 1236901, `creature_spells` 123690 | the same rows | none judged: recorded | E | D12 | none |
| KR7 | `SetRespawnDelay(350000)` on a summon (no effect) | `de:368` | nothing to copy | none | E | = | none |
| KR8 | the turn-in at Azore Aldamort | `rel` | the same | Turn-in: `.go creature 28131` (FALLBACK hop), 6027 rewarded | M | = | de-kragaru |

### 1.8 The Ghost Magnet, "GM" (quest 6134)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GM1 | the crate within 30 yd of the focus places the magnet 177746 (a core spell) | spell 19588, `SpellEffects.cpp:3519` | the same | Place: One uses the crate, mark p; wire `seen` GO 177746 in p..p+8 | M | = | de-magnet |
| GM2 | the magnet sets its aura 177749, unless an aura stands within 30 yd | `de:395-467` | none (R1, DECISIONS 6) | Place: wire `seen` GO 177749 in p..p+10 | M | D7 | de-magnet |
| GM3 | a spectre every 3-8 s, up to eight, within 40 yd, walking to the magnet | `de:395-467` | none (R1) | Spectres: at least four `seen 11560` in p+3..p+60, mark s1 at the first | M | D7 | de-magnet |
| GM4 | at the magnet a spectre turns green and hostile (faction 16) | `de:472-564` | none (R1) | Spectres: a wire attack start of 11560 on One in s1..s1+60 (One stands by the magnet, does not swing first) | M | D7 | de-magnet |
| GM5 | it casts Curse of the Fallen Magram on its victim | `de:UpdateAI`, `creature_spells` 115600 | R1 by the spell list (tick 1.25-1.35 s, lesson g) | Fight: a "Curse of the Fallen Magram" combat log line on One in s1..s1+90 | M | D7 | de-magnet |
| GM6 | 20 s after a death a new spectre while the magnet runs | `de:UpdateAI_corpse` | R1 | none judged: the count of `seen 11560` recorded | U | D7 | de-magnet (recorded) |
| GM7 | the loot: Ghost-o-plasm 80 %; eight complete 6134 | loot 11560, `qt` | the same rows | Fight: "Magrami Spectre dies." lines, loot by `trtloot`; the quest log's 6134 complete in s1..s1+300 (more magnets placed when the first stops, up to three) | M | D7 | de-magnet |
| GM8 | the magnet's spectres stop after 120 s; each spectre goes 120 s out of combat | `de:395-467` | R1 | none judged: recorded | U | D7 | none |
| GM9 | a second magnet within 30 yd of a live aura draws nothing | `de:395-467` | R1 | none: the card waits out the aura (120 s) before the next | U | D7 | none |
| GM10 | the spectre's template faction 7 (neutral) until green | `w0510` | the same | none: base data | E | D13 | none |
| GM11 | the turn-in at Hornizz | `rel` | the same | Turn-in: `.go creature 29066` (FALLBACK hop), 6134 rewarded | M | = | de-magnet |

### 1.9 The Gizelton Caravan, "GZ" (quests 5943, 5821)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GZ1 | 2 s after Cork spawns: two kodos and Rigger in formation, the path started with no player | `de:UpdateEscortAI`, `de:868-872` | none: Cork stands (R1) | Setup: after the reset (DECISIONS 2), mark r; wire `seen 11626` and two `seen 11564` in r..r+8 | M | D8 | de-caravan-bottom |
| GZ2 | the start clears Cork's quest flag; Rigger's is off at his summon | `esc:517`, `de:JustSummoned` | Cork keeps flag 2 (R1) | Setup: `.npc info` on Cork at r+5 "npcFlags: 0." | M | D8 | de-caravan-bottom |
| GZ3 | point 14: the stop, Rigger's quest flag on, Rigger's zone yell 7475 at once and every 3 min | `de:WaypointReached`, `bt` | none (R1) | Stop: 7475 (benilla, unverified) in r+90..r+150, mark a; `.npc info` on Rigger "npcFlags: 2." | M | D8 | de-caravan-bottom |
| GZ4 | no taker after more than five yells: he goes on alone | `de:UpdateEscortAI` | R1 | none: about 18 min | U | D8 | none |
| GZ5 | the accept of 5943 from Rigger: 10 s later faction 495, immune to NPCs off, the caravan moves | `de:QuestAccept_npc_rigger_gizelton`, `de:773-800` | none (R1) | Accept: One takes 5943, mark acc; `.npc info` on Cork at acc+12 "Faction: 495."; `.gps` on Cork at acc+20 more than 10 yd from point 14 | M | D8 | de-caravan-bottom |
| GZ6 | points 28, 34, 40: three demons each (4677, 4684, 4676) within 20 yd, each on a random caravan member; Rigger's lines 7330, 7331, 7332; the caravan waits until they die | `de:832-862`, `de:897` | none (R1) | Ambush 1-3: three `seen` of 4677/4684/4676 per stop; the stop's line; three "X dies." lines (these entries only) by One's blows, then `.gps` on Cork moving on in the next 20 s; a named FALLBACK `.aoedamage` 15 s into the stop's fight (a kodo fell 25 s into one, w2-20261116-105413, and a kodo's death fails the caravan) with its count recorded | M | D8 | de-caravan-bottom |
| GZ7 | an ambusher gone alive (30 s out of combat) leaves the count above 0: the caravan stops for good (item 1) | `de:815-819`, `de:897`, `TemporarySummon.cpp:124-146` | R1 per DECISIONS 4 | none judged: One fights every ambusher; a stall shows as Cork not moving after the stop (recorded) | U | D15 | none |
| GZ8 | Cork's, Rigger's or a kodo's death fails the quest of the held player and despawns the caravan | `de:FailEscort`, `de:760-771` | R1 | none: a kill of a friendly NPC; god mode keeps One fighting first | U | D8 | none |
| GZ9 | point 42: Rigger's 7333, 5943 complete for the group within 100 yd, the faction back, the caravan runs on | `de:WaypointReached`, `Player.cpp:15994` | **never** (R1) | Credit: 7333 after the third ambush, mark c; the quest log's 5943 complete in c-2..c+5; `.npc info` on Cork at c+5 "Faction: 35." | M | D8 | de-caravan-bottom |
| GZ10 | point 141: the camp, 10 min; Vendor-Tron shown | `de:972`, `de:DoVendor` | the vendor always shown (R1) | Camp: `seen 12245` in cp..cp+12, mark cp at Cork within 11 yd of One at the camp's point (the hop made with GM off) | M | D9 | de-caravan-top |
| GZ11 | the camp's end: Cork's 7505, Vendor-Tron hidden, the path on | `de:UpdateEscortAI` | R1 | Camp: 7505 in cp+590..cp+620, mark lv; `gone 12245` in lv..lv+5 | M | D9 | de-caravan-top |
| GZ12 | point 164: Cork's quest flag on, his zone yell 7474 | `de:WaypointReached` | Cork offers 5821 at his spawn all the time; the accept is silent (R1) | Stop: 7474 in lv+70..lv+120, mark a2; `.npc info` on Cork "npcFlags: 2." | M | D8 | de-caravan-top |
| GZ13 | the accept of 5821: the depart 10 s later | `de:QuestAccept_npc_cork_gizelton` | none (R1) | Accept: as GZ5 with 5821 | M | D8 | de-caravan-top |
| GZ14 | points 173, 181, 188: two Kolkar Ambushers and two Waylayers each; Cork's lines 7310, 7311, 7312 | `de:832-862` | none (R1) | Ambush 1-3: four `seen` per stop, the line, four "X dies." lines, the FALLBACK as GZ6 | M | D8 | de-caravan-top |
| GZ15 | point 195: Cork's 7334 and 5821 complete | `de:WaypointReached` | **never** (R1) | Credit: as GZ9 with 7334 and 5821 | M | D8 | de-caravan-top |
| GZ16 | point 279: the second camp, Super-Seller shown, 10 min, Rigger's leave line 7506 | `de:WaypointReached`, `de:DoVendor` | R1 | none: 15 min after the last judged step | U | D9 | none |
| GZ17 | point 281: the caravan despawns; Cork back after 1800 s | `de:760-771`, `cre` | R1 | none: 40 min after | U | D8 | none |
| GZ18 | the vendors start hidden (constructor) | `de:1136-1149` | always shown (R1) | Setup of de-caravan-top: a forbid `seen 12245` over the hop to the camp before the caravan comes, with a `gps_probe` (GM off, 2 s after) | M | D9 | de-caravan-top |
| GZ19 | the base lost check never arms (`Start()` with no player): a taker who leaves keeps the quest open; only a member's death fails it | `de:UpdateEscortAI`, `esc:311-331` | R1 copies it | none judged: a run-away is item 7's note | U | = | none |
| GZ20 | Rigger's accept finds the nearest Cork within 100 yd | `de:QuestAccept_npc_rigger_gizelton` | R1 | none: one caravan | E | = | none |
| GZ21 | on a rows world Cork stands with flag 2 and 5821's accept is silent | `ct`, `cre` | today | none judged: the W2 premise names the world; the step premises fall to "nelze posoudit" | E | D8 | none |
| GZ22 | the members' faction 35, active summons (grids stay loaded) | `ct`, `de:SummonCaravan` | the same | none: base data | E | = | none |
| GZ23 | the turn-ins at Smeed Scrabblescrew | `rel` | the same | Turn-in: `.go creature 27923` (FALLBACK hop), 5943 or 5821 rewarded | M | = | de-caravan-bottom, de-caravan-top |

### 1.10 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | Melizza's escort | the accept, the cage, the lines, the path, the credit, the talk | nothing: 6132 can never be done | **rows wrong** (R1) | ME1, ME3, ME8, ME10, ME11 |
| D2 | Melizza's two ambushes | marauders at 4, wranglers at 8 | nothing | **rows wrong** (R1) | ME4, ME6 |
| D3 | Dalinda's escort | the accept, the walk, the credit, the end | nothing: 1440 can never be done | **rows wrong** (R1) | DA2, DA4-DA6 |
| D4 | the escorts' lost checks | every 5 s, out of combat, the group's online members | nothing | **rows wrong** (R1) | DA7 |
| D5 | the crystal | the Demon Spirit | nothing: 5381 can never be done | **rows wrong** (R1) | IR1, IR5 |
| D6 | the statue | at once, at the statue, quest gate, one at a time, 120 s lockout, 310 s out of combat | `gos`: 2 s, a fixed point 1.6 yd off, no gate, no lockout, `TIMED_OR_DEAD` 300 s | **rows wrong** (R1, DECISIONS 5) | KR1 (KR3 recorded) |
| D7 | the magnet | the aura and up to eight spectres in 120 s | nothing: 6134 can never be done | **open**: R1 needs a hook for a spell-summoned object (DECISIONS 6) | GM2-GM7 |
| D8 | the caravan | the loop, the stops, the ambushes, the credits | Cork stands; 5821 offered and silent; 5943 never | **rows wrong** (R1) | GZ1-GZ3, GZ5, GZ6, GZ9, GZ12-GZ15 |
| D9 | the vendors | shown only while the caravan camps | always shown | **rows wrong** (R1) | GZ10, GZ11, GZ18 |
| D10 | the rows on a C++ world | the module first | `gos` 12609 never reached (the GO script returns first); R1 gated | **equal on both** by design | 1.11 |
| D11 | the module unloaded at run time | units already spawned keep the C++ | the rows from the next respawn | **equal on both** by design | W3 |
| D12 | the summons' own rows (ambushers, spirit, Kragaru) | their EventAI | the same rows | **equal on both** | IR4, KR6 |
| D13 | the spectre's template faction 7 | neutral until green | the same template | **equal on both** | GM10 |
| D14 | Melizza's point-4 marauders gone before she arrives | 25 s `TIMED_OR_DEAD`, no attack order, 56 s away | R1 copies | **module wrong** (item 2), to be confirmed by the first C++ run (7.1) | ME5 |
| D15 | the caravan stall | an ambusher gone alive keeps the count above 0 | R1 copies or the fix (DECISIONS 4) | **module wrong** (item 1) | GZ7 |

### 1.11 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `ai_name` '' today, 'EventAI' after R1, for 12277, 5644, 11560, 11625, 11626, 12245, 12246 | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); `.npc aiinfo` prints the class (W2) |
| `gos` 12609 (Kragaru) | no | the statue's `OnGameObjectUse` returns true before the BUTTON branch (`GameObject.cpp:1601`) |
| R1's `gameobject_use_generic_script` for 176581 and 177673 | **yes, unless gated** | the use rows run before the script's hook (`GameObject.cpp:1555-1590`): each row needs condition 230121 negated ("the C++ does not run") and `GO_USE_HANDLED` only under it |
| R1's quest start scripts 6132, 1440, 5943, 5821 | **yes, unless gated** | the accept runs the hook and then the `StartScript` (`Player.cpp` `AddQuest`); each script ends first on 230121 |
| R1's `creature_ai_events` on the summons (ambushers, spectres) | **yes, unless gated** | the summons have rows on both worlds; R1's events run only under its map events (never started on a C++ world) |
| R1's `creature_movement_template` 12277, 5644, 11625 | no | read only by START_WAYPOINTS from R1's gated scripts |

Verdict: nothing doubles once R1 carries the gates.

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (492 flat cards) and every `test-cases/**` card on tc/cards-new-way for
Desolace, Melizza, Dalinda, Gizelton, Kragaru, Serpent Statue, Iruxos, Ghost Magnet, Magrami, Vahlarriel, Hornizz and the ids
12277, 5644, 11625, 11626, 177673, 176581, 177746, 6132, 5943, 5821, 6027, 6134, 5381 (word-bounded).

| Card | What it is | Verdict | Why |
|---|---|---|---|
| `test-cases/Azshara/Loramus/az-loramus/card.toml:141` | a comment naming the town "Gizelton" by the FALLBACK `.quest add 2744` | **keep**, not this module's | another zone's quest chain; it names no unit of this module |

No flat card and no other card names a unit, object or quest of the module. Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (11): ME14, ME16 (no effect); DA1, IR6, GM10, GZ22 (base data); IR4, KR6 (the summons' own rows); KR7 (no effect);
  GZ20 (one caravan); GZ21 (read through W2).
- **U** (25):
  - W3: a console command.
  - ME2: the wire log's `go~` line reads the cage door's state. DA3: nothing reads a stand state; a shot, recorded, not judged.
  - ME5, ME7, ME9, GM6: recorded, not judged (ME5 is item 2's measure, 7.1); KR3 is not played.
  - ME12, ME13, DA8, DA9: the lost rules: DA7 reads the shared base once; the group needs a second player on the quest; Dalinda
    cannot be attacked.
  - ME17: nothing fights Melizza in her cage.
  - IR2, IR3: Orko kills the spirit; a second use is not a player's path (the box is unique).
  - KR2, KR4: the gem is a quest item; the despawn is longer than the card.
  - GM8, GM9: timers beyond the card's need.
  - GZ4, GZ16, GZ17: 15-40 min of waiting beyond the judged steps.
  - GZ7, GZ8: a stall needs an ambusher to escape; a member's death needs a friendly kill (item 1's measure is recorded).
  - GZ19: the run-away is a design note (item 7).
- **M without a card** (1): W1, a log read for the lab (6.9).

## 4. Party

- **One alone** for seven cards, **Orko alone** for de-iruxos (`party = ["One"]` / `["Orko"]`, `group = false`, no companion).
- `.god on` in each Setup.
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature` / `.go object`, the named `.aoedamage` clears,
  the caravan reset (`.die` + `.respawn`, DECISIONS 2), `.npc aiinfo`, `.npc info`, `.quest status`, `.gps`, the FALLBACK hops
  to the enders. The accepts, the follows, the item uses, the fights, the loot, the run away and the turn-ins are a player's, GM
  off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac`) | For One (Alliance) | For Orko (Horde) |
|---|---|---|---|---|
| Melizza 12277, Hornizz 6019 | escort, giver / ender | 474, 69 (neutral) | gives 6132 (any race) | the same |
| Dalinda 5644, Vahlarriel 5642 | escort, ender | 10, 124 (Alliance) | gives 1440 (races 589) | no quest |
| Taiga Wisemane 11624 | 5381 giver and ender | Horde | no quest (races 434) | gives 5381 |
| Azore Aldamort 11863 | 6027 giver and ender | neutral | gives 6027 (any race) | the same |
| Cork, Rigger, the kodos, Smeed | the caravan | 35 (friendly to all), 495 while escorting | any race | any race |
| Burning Blade, Slitherblade, Maraudine, Kolkar, demons, Kragaru, spectres (green) | foes | 554, 74, 134, 130, 90, 16 | hostile, grey | hostile, grey |

Lead faction per card (Desolace is contested; decided by each quest's faction gate):
- de-melizza, de-kragaru, de-magnet, de-caravan-bottom, de-caravan-top: **One** (Alliance): neutral quests (any race), neutral or
  friendly-to-all NPCs; One is the default lead for neutral content.
- de-dalinda, de-dalinda-lost: **One** (Alliance): 1440 is Alliance only (races 589); Dalinda and Vahlarriel are Alliance NPCs.
- de-iruxos: **Orko alone** (Horde): 5381 is Horde only (races 434), Taiga Wisemane a Horde NPC. A Horde card with two players
  cannot be judged, so it is planned solo; nothing in it needs a second player (the spirit attacks the user).

## 5. Card plan (8 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| de-melizza | `Get-Me-Out-of-Here` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Out; Wranglers; Credit; Hornizz; End; Turn-in | W2, ME1, ME3, ME4, ME6, ME8, ME10, ME11, ME15 | about 7 min |
| de-dalinda | `Return-to-Vahlarriel` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Walk; Credit; End; Turn-in | W2, DA2, DA4-DA6, DA10 | about 4 min |
| de-dalinda-lost | `Return-to-Vahlarriel` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Back | W2, DA2, DA7 | about 2 min |
| de-iruxos | `Hand-of-Iruxos` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Use; Kill; Turn-in | W2, IR1, IR5, IR7 | about 3 min |
| de-kragaru | `Book-of-the-Ancients` | One | i1 / i2 / w2 | i3 / w1 | Setup; Use; Kill; Turn-in | KR1, KR5, KR8 | about 3 min |
| de-magnet | `Ghost-o-plasm-Round-Up` | One | i1 / i2 / w2 | i3 / w1 | Setup; Place; Spectres; Fight; Turn-in | GM1-GM5, GM7, GM11 | about 6 min |
| de-caravan-bottom | `Gizelton-Caravan` | One | i1 / i2 / w2 | i3 / w1 | Setup (reset); Stop; Accept; Ambush 1-3; Credit; Turn-in | W2, GZ1-GZ3, GZ5, GZ6, GZ9, GZ23 | about 10 min |
| de-caravan-top | `Gizelton-Caravan` | One | i1 / i2 / w2 | i3 / w1 | Setup (reset, 5943 played through as a player, not judged); Camp; Stop; Accept; Ambush 1-3; Credit; Turn-in | W2, GZ10-GZ15, GZ18, GZ23 | about 30 min (DECISIONS 3) |

One card per subject for both modes: no `-cpp` twin. Each card tells the modes apart by W2 in Setup, asserted as a premise and
recorded against the run's world. The checks the rows do not meet today carry a per-world `expect_fail` on i3 / w1 naming R1
(lifted when R1 is applied and its run is green). No check reads a module defect of 8.2: those are recorded (ME5, GZ7), not
expect-failed.

Expected:
- de-melizza, de-dalinda, de-dalinda-lost, de-caravan-bottom, de-caravan-top: green on C++ (ME4 may see the marauders vanish:
  only `seen` is judged). **Red on rows** today at the Accept (no "npcFlags: 0.", no line; the caravan's GZ1 in Setup),
  expect-failed on i3 / w1 by R1; the later steps "nelze posoudit" by their premise. Green after R1.
- de-iruxos: green on C++; **red on rows** at Use (no `seen 11876`), expect-failed by R1; Kill and Turn-in "nelze posoudit".
- de-kragaru: green on C++; **green on rows today** within its windows (the `gos` summon comes after 2 s at 1.6 yd); the Again step
  (item 4) is green on the rows (no lockout), red on C++ until the module fix.
- de-magnet: green on C++ up to Place (GM1 green on both); **red on rows** at GM2 and later, expect-failed by R1.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 1 is per world, so the runs
share nothing. **Within one world:** de-dalinda-lost then de-dalinda (the same NPC: the lost card ends with her back at her
spawn, 1440 failed and abandoned); de-iruxos also stands in Dalinda's courtyard (its Burning Blade clear is the same): run it
after de-dalinda; de-caravan-bottom and de-caravan-top each reset the caravan: one after the other; the others in parallel.
**No further cut:** an escort cannot start at a later point; the lost check is cut out into its own short card; the caravan's
top half needs its bottom half (DECISIONS 3).

### 5.1 Card spec

Build them with a generator `test-cases/Desolace/de_cards.py` that copies the helpers of `test-cases/Westfall/wf_cards.py` /
`test-cases/Loch-Modan/lm_cards.py` as they stand (the `.npc aiinfo` read waited for, `trtwatch` for the monster-say and yell
records, the quest accept, the quest log read, the follow, the assist, the marks, the clock `until`s, the combat-log death reads,
the loot) and the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a
plain wait).

Each card's `[card]`:
- `dungeon = "Desolace"`, `family = "de"`, `suites = ["Desolace"]`, `covers = ["modules/mod-zone-desolace/"]`;
- `depends` = `core:modules/mod-zone-desolace/`, the rows update `rows:<stamp of de-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`;
- `[setup]`: de-melizza `quests_absent = [6132]`; de-dalinda / -lost `quests_rewarded = [1439]` (and its chain, 6.3),
  `quests_absent = [1440]`; de-iruxos the quest by `.quest add 5381` (FALLBACK: the giver is 1800 yd away and not what is
  tested) and the Demon Pick checked (`.additem 14523` as the FALLBACK if the add did not give it, 6.10); de-kragaru
  `quests_rewarded = [5741]` and the accept from Azore after a `.go creature 28131` hop, the gem checked (source item); de-magnet
  the accept from Hornizz after a `.go creature 29066` hop, the crate checked; the caravan cards `quests_absent = [5943, 5821]`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on
  i3 / w1) and the lead faction line;
- `trash` named per card: the Mauler and Scouts at the cage, point 4 and point 8 (de-melizza); the Burning Blade within 35 yd
  (de-dalinda, de-iruxos); the Slitherblade within 40 yd (de-kragaru); the Undead Ravagers and the Necromancer within 40 yd
  (de-magnet); none for the caravan (its fights are its subject; road trash recorded, 7.9).

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one hop, the named trash cleared by `.aoedamage` with
  its count (lab 7.3: it must spare the subject), wait 8 s; the subject selected (a frame late, then re-read); premises: alive,
  within 15 yd and |dz| < 3, not in combat; `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, then **2 s before any `seen` /
  `gone` check** (a GM is sent units and objects a player is not, `GameObject.cpp:1278-1284`).
- **Server-side quest premises by `.quest status <id>`** with the player selected (`TargetUnit('player')`), never `.quest
  complete` (`Commands.cpp:4276`). An event quest's status right after the accept reads "[INCOMPLETE]"; a quest with no
  objective reads "[COMPLETE] - Rewarded: No" at once (none of these).
- **benilla is the client**: every text quote says "benilla, unverified" until a first run records it (7.5).
- **A chat forbid needs a chat line in its window**: every step with a chat forbid ends with `gps_probe` before its last mark.
  Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce**: none of the module's lines come on a rows world today; their steps use
  clock windows from the act's mark (widened from the first C++ run), the later steps fall to "nelze posoudit" by their premise.
- **A fight step holds melee**: `{ melee = true }` before every long wait in a fight; `AttackTarget()` repeated until a
  combat-log blow names the target; no swing from 9.9 yd (refused); the client refuses `FollowUnit` on a hostile unit.
- **Defend without swinging while a foe is still running in** (ME6's wranglers run 136 yd to One; GM4's spectres turn hostile at
  the magnet): One stands by the escort or the magnet, swings only once the foe is in reach.
- **Count "X dies." lines only** for the waves (ME6: 4655 and 4660; GZ6: 4676, 4677, 4684; GZ14: 12976, 12977); each wave has a
  named FALLBACK `.aoedamage` with its count recorded (lesson: a wave planned by its deaths).
- **A Respawn of a living creature sends no gone/seen**: the caravan reset and Dalinda's return are read as places (`.gps`
  distance) besides the wire.
- **Keep the escort's path clear** (an escort whose waypoint clock runs only out of combat stalls while anything fights it):
  the Setup clears the named trash on the path; One pulls nothing else.
- **Played where a player can**: accepts and turn-ins by the dialogs, follows by `FollowUnit`, item uses by the item on the
  object, fights by `TargetByName` + `AttackTarget()`, the run away by trt walk.
- **Every window hangs on a mark set by the act and ends inside its step.**

Per card:
- **de-melizza** (Melizza 29197). Lead faction: One (Alliance): 6132 is open to any race and Melizza is neutral.
  - Setup: `.go xyz` to point 4 and point 8 with an `.aoedamage` each (the Scouts, count 1 and 2), then `.go creature 29197`
    and an `.aoedamage` (the Mauler and two Scouts, count 3); W2 (EscortAI); "npcFlags: 2."; a forbid `seen 4659` over the
    Setup with a `gps_probe`.
  - Accept: One opens her dialog and accepts 6132, mark acc; ME1, ME3 (shot at acc+3 for ME2).
  - Out: One follows her (`FollowUnit`); ME4; ME5 recorded.
  - Wranglers: ME6 (One stands by her, defends; six deaths counted, FALLBACK `.aoedamage` at w+100).
  - Credit: ME8. Hornizz: One follows (she runs; trt walk to point 19 as the FALLBACK); ME10. End: ME11.
  - Turn-in: Hornizz's dialog (ME15).
- **de-dalinda** (Dalinda 2562736). Lead faction: One (Alliance): 1440 is Alliance only.
  - Setup: `.go creature 2562736`, `.aoedamage` (the Burning Blade, count recorded, about nine); W2; "npcFlags: 2.".
  - Accept (DA2), Walk (DA4, One follows), Credit (DA5), End (DA6), Turn-in (DA10).
- **de-dalinda-lost**: Setup as de-dalinda; Accept (DA2); Away: One runs 140 yd south-east by trt walk (FALLBACK `.go xyz`),
  mark l; DA7; Back: the hop back and the reads; abandon 1440 at the end.
- **de-iruxos** (crystal 32541). Lead faction: Orko alone (Horde): 5381 is Horde only.
  - Setup: `.go object 32541`, `.aoedamage` (the Burning Blade, about fourteen); `.quest add 5381` (FALLBACK) and the pick; W2
    read on Dalinda (`.npc aiinfo`, the module's class names the world); a forbid `seen 11876` over the Setup with a
    `gps_probe`.
  - Use (IR1), Kill (IR5, loot; a named FALLBACK `.npc summon 11876` where no spirit came), Again (item 3: a use with 5381
    complete brings no spirit), Turn-in (IR7).
- **de-kragaru** (statue 12609). Lead faction: One (Alliance): 6027 is open to any race.
  - Setup: the 6027 accept at Azore (hop), then `.go object 12609`, `.aoedamage` (the naga, count recorded); a forbid `seen
    12369` over the Setup with a `gps_probe`. W2: the run's world is named by the header; the summon's class is read by `.npc
    aiinfo` on Kragaru after KR1 (`CreatureEventAI` on both: recorded).
  - Use (KR1), Kill (KR5), Again (item 4: the book destroyed, a second use 125 s after the kill with his corpse on the map),
    Book (the second Kragaru fought; the book back by a named FALLBACK `.additem 15803`), Turn-in (KR8).
- **de-magnet** (focus 99892). Lead faction: One (Alliance): 6134 is open to any race.
  - Setup: the 6134 accept at Hornizz (hop), `.go object 99892`, `.aoedamage` (the Ravagers and the Necromancer, count 6).
  - Place (GM1, GM2), Spectres (GM3, GM4), Fight (GM5, GM7: up to three magnets, each placed after the previous aura's 120 s,
    GM9), Turn-in (GM11).
- **de-caravan-bottom** (Cork 28714). Lead faction: One (Alliance): 5943 is open to any race; the caravan is friendly to all.
  - Setup: `.go creature 28714`; the reset (DECISIONS 2): `.die` on Cork, then `.respawn` with nothing selected near his spawn,
    mark r (recorded as a GM reset, not judged); GZ1, GZ2; W2 on Cork (EscortAI).
  - Stop (GZ3: One walks along to point 14), Accept (GZ5), Ambush 1-3 (GZ6), Credit (GZ9), Turn-in (GZ23).
- **de-caravan-top**: Setup as de-caravan-bottom, then 5943 accepted at point 14 and the three ambushes fought as a player (not
  judged; their FALLBACKs as GZ6), One rides along to the camp (`FollowUnit` on Cork; a `.go xyz` to point 141 as the FALLBACK
  before the arrival, made with GM off, the GZ18 forbid over it); Camp (GZ10, GZ11), Stop (GZ12), Accept (GZ13), Ambush 1-3
  (GZ14), Credit (GZ15), Turn-in (GZ23).

## 6. Open checks (the lab, read-only)

1. The templates: `SELECT entry, ai_name, script_name, faction, npc_flags, unit_flags FROM creature_template WHERE entry IN
   (12277, 5644, 11560, 11625, 11626, 12245, 12246, 11564)`. Expect `ai_name` '' and the module names; 11560 faction 7.
2. The objects: `SELECT entry, type, data0, data1, script_name FROM gameobject_template WHERE entry IN (176581, 177673, 177706,
   177746, 177748, 177749)`; `SELECT * FROM gameobject_scripts WHERE id IN (32541, 12609, 30188)`: one row for 12609 (command
   10, 12369); `SELECT * FROM gameobject_use_generic_script WHERE entry IN (176581, 177673, 177746)`: none.
3. The quests: `SELECT entry, PrevQuestId, NextQuestInChain, RequiredRaces, SpecialFlags, StartScript, CompleteScript, SrcItemId
   FROM quest_template WHERE entry IN (1438, 1439, 1440, 5381, 5741, 5821, 5943, 6027, 6132, 6134)`: the chains for the
   `quests_rewarded` premises (1440 prev 1439; 5381's prev, if any; 6027 prev 5741). Read from the base dump in the card
   review: 1437 -> 1465 -> 1438 -> 1439 -> 1440 (each PrevQuestId the one before); 5381 prev 0; 6027 prev 5741.
4. R1's quest scripts are free: `SELECT id FROM quest_start_scripts WHERE id IN (6132, 1440, 5943, 5821)` and the same on
   `quest_end_scripts`: none.
5. R1's block is free: `SELECT id FROM generic_scripts WHERE id BETWEEN 5501001 AND 5501099` and the same on `conditions`
   (`condition_entry`), `creature_ai_events`, `creature_ai_scripts`, `creature_movement_template` (entry 12277, 5644, 11625):
   none.
6. The spawns: `SELECT guid, id, position_x, position_y, position_z, spawntimesecsmin, spawn_flags FROM creature WHERE guid IN
   (29197, 2562736, 28714, 29117, 29119, 29066, 26954, 28522, 28131, 27923)`; and no row `WHERE id IN (11626, 12369, 11560,
   11876)`.
7. The trash counts for the FALLBACK clears: `SELECT id, COUNT(*) FROM creature WHERE map = 1 AND POW(position_x - X, 2) +
   POW(position_y - Y, 2) < 35*35 GROUP BY id` at the cage, points 4 and 8, Dalinda, the statue and the focus (this sheet's
   read of the base: 3, 1, 2, 9, 5, 6).
8. The magnet's lifetime: `SELECT DurationIndex FROM spell_template WHERE ID = 19588` (25) and the duration it names.
9. The world log at start (W1): on i1 / i2 / w2 "[mod-zone-desolace] Desolace's scripts registered from the module"; on i3 /
   w1 no such line (or the disabled line) and "Script not found" for the nine names.
10. What `.quest add 5381` gives: whether the source item 14523 comes with it (the FALLBACK `.additem`).

## 7. Notes for the first runs, lab questions

1. Melizza's point-4 marauders: record `seen` and `gone` of each 4659 and whether any fights (item 2, D14).
2. Dalinda's walk: her place at acc+50 (DA4's window).
3. `.aoedamage` must spare the subject: Melizza (474, neutral), Dalinda (non-attackable), Cork and the kodos (35) and Rigger;
   record the units it hit.
4. The yells 7474 / 7475 are zone yells (`MonsterYellToZone`): check trt's chat record catches them.
5. benilla texts: record every line's exact text on the first C++ run.
6. The vendors: read only with GM off and 2 s after (a GM may see a hidden unit); record what a GM sees.
7. The spectres: the time from `seen` to the attack and the curse; the rows spell list ticks 1.25-1.35 s (lesson g).
8. Kragaru's place and delay on both modes (D6); the button's own reset after the use on a rows world.
9. The caravan on the road: record any fight with road trash (faction 495 hostile to monsters); a fight pauses the path.
10. The reset: after `.die` on Cork, his corpse goes at once (`DespawnCaravan` ends with his `ForcedDespawn`); check that `.respawn`
    with nothing selected brings him back in place and the caravan is summoned within 5 s (GZ1); if not, the live cycle
    (DECISIONS 2 alternative).
11. Do not run the caravan cards while another player rides it (one caravan per world).

## 8. Coverage check (Opus, 2026-11-15)

### 8.1 Every row to its card

| Card | Rows read |
|---|---|
| de-melizza | W2, ME1, ME3, ME4, ME6, ME8, ME10, ME11, ME15 (recorded: ME2, ME5, ME7, ME9) |
| de-dalinda | W2, DA2, DA4, DA5, DA6, DA10 (shot: DA3) |
| de-dalinda-lost | W2, DA2, DA7 |
| de-iruxos | W2, IR1, IR5, IR7; item 3 (Again) |
| de-kragaru | KR1, KR5, KR8; item 4 (Again) |
| de-magnet | GM1, GM2, GM3, GM4, GM5, GM7, GM11 (recorded: GM6) |
| de-caravan-bottom | W2, GZ1, GZ2, GZ3, GZ5, GZ6, GZ9, GZ23 |
| de-caravan-top | W2, GZ10, GZ11, GZ12, GZ13, GZ14, GZ15, GZ18, GZ23 |

Every M row but W1 (a log read, 6.9) has a card.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/de-module`), and none changes what a card judges; each needs a
decision before any change (A16: the C++ is the reference until proven wrong).

1. **Medium.** The caravan stall: an ambusher is a `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN` 30 s summon (`de:815-819`) and the count
   of living ambushers drops only in `SummonedCreatureJustDied` (`de:897`). An ambusher that lives 30 s out of combat (it lost
   its target, evaded, or its random point was unreachable) despawns without a death (`TemporarySummon.cpp:124-146`, `:275`):
   the count never reaches 0, the caravan stays paused at the ambush point for good, and nobody on the server can take 5943 or
   5821 until a member dies or the server restarts. Fix: override `SummonedCreatureDespawn` to drop the count (and unpause at
   0), or summon the ambushers `TEMPSUMMON_MANUAL_DESPAWN` and despawn them at the complete point.
2. **Low (to be confirmed by the first C++ run, 7.1).** Melizza's point-4 marauders are summoned 56-62 yd ahead with a 25 s
   alive-and-out-of-combat clock and no attack order; she walks there in about 56 s, so they vanish before she arrives unless they
   aggro on their own. Fix: an attack order on the player, or a longer clock.
3. **Low.** The crystal (`de:45-54`): no quest check and no use state: each use with the pick summons another spirit, and the
   GOOBER's own path (`GameObject.cpp:1742-1800`: in use, auto close, the quest credit) never runs. Fix: check 5381 incomplete and
   set the object in use until the spirit dies or despawns.
4. **Low.** The statue: `CheckCanStartEvent` waits for the last Kragaru to leave the map; his corpse counts and a dead summon
   of `TIMED_DESPAWN_OUT_OF_COMBAT` 310 s keeps it up to 310 s, so the next player waits up to five minutes after a kill beyond the
   120 s lockout. Fix: test `IsAlive()` of the guid.
5. **Trivial.** After Melizza's credit at point 12 the lost check still runs: a player who turns in at once and walks off resets
   her (`esc:311-353`) and the talk with Hornizz is skipped; no quest effect. Fix: none needed (or `SetEscortPaused` off the
   check after the credit).
6. **Trivial.** No-ops and dead values: Dalinda's `SetFactionTemporary(10)` (already 10), Melizza's `SetMaxPlayerDistance(100)`
   (the default), the unused `POINT_ID_QUEST_COMPLETE`, `EVENT_COMPLETE`, 19571 and 634, Melizza's second melee call,
   `SetRespawnDelay` on summons (spectres 425000, Kragaru 350000). Fix: drop them.
7. **Trivial.** The caravan holds its own player guid and calls `Start()` with none (`de:682-684`), so the base lost check never
   arms: a taker who leaves or dies keeps 5943 / 5821 open, the ambushes still come, and the next taker waits for the next loop.
   Fix: a comment (it is the original design), or `Start` with the taker.
8. **Doc.** `readme`: "the core gives the creatures their `ai_name`": every creature here has `ai_name` '' and six quests become
   impossible unloaded; the header's SDComment names only 5381 and ContentData only the crystal. Fix: say so, list the nine
   names, and name R1 once it exists.

Core notes (not counted, not this module's): the brief's `ResetEscort` "X passed as Z" is not in the code at fork/1181dev
(`esc:336-353` reads `GetRespawnCoord(fRetX, fRetY, fRetZ, &o)` and `NearTeleportTo(fRetX, fRetY, fRetZ, o)`); the module never
calls `ResetEscort` itself (only the base lost check does). The `GetPosition(fPosX, fPosY, fPosY)` of the Westfall sheet now
reads `GetCombatStartPosition(fPosX, fPosY, fPosZ)` (`esc:575`).

Rows defects: **1**, in one rows wip package `de-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). The
ids: **5501001-5501099**, the block reserved for Desolace. Checked three ways: no `\b55010[0-9]{2}\b` in `sql/`, `modules/` or
`src/` on fork/1181dev a19509941; no `test-cases/*/SHEET.md` on any local or fork branch claims it or anything in 5500900-5501099
(the nearest claims are Un'Goro Crater's 5500801-5500899 and Eastern Plaguelands' 5500701-5500799, below it); every id is at or
below 16777215 (`generic_scripts.id` / `condition_entry` are mediumint). Inside it: conditions 5501001-5501009; Melizza's map event
**5501010** and its scripts 5501011-5501029; Dalinda's map event **5501030** and 5501031-5501039; the magnet 5501040-5501049; the
caravan's map event **5501050** and 5501051-5501079; the crystal 5501080-5501084; the statue 5501085-5501089; the summons'
`creature_ai_events` / `creature_ai_scripts` 5501090-5501099 (the escorts' own events take the creature-keyed ids of the core's
pattern, a wip check). The quest start scripts **6132, 1440, 5943 and 5821** are the quests' numbers (no `quest_start_scripts` or
`quest_end_scripts` row with these ids exists in the base or any update). **No gossip menu**: every hook is a quest accept or
an object use, so R1 writes no `gossip_menu` and needs no `npc_text` page. One dated update in `sql/database_updates/world/` (the
next free stamp after the line's last at build time), a copy in `sql/d6/desolace_as_rows.sql` and its restore file; each id
deleted before it is inserted, each statement guarded by the module's `script_name` on the entry, the template and quest
updates by `ai_name = ''` / `StartScript = 0`. Described here in prose; the SQL is the wip step's. The models are
`sql/d6/loch_modan_as_rows.sql` and the Westfall package (an escort started by a quest accept, its summons and their lines).

- **R1 (high): the module has no rows** (D1-D9). The package:
  1. `ai_name` 'EventAI' for 12277, 5644, 11625, 11626, 11560, 12245, 12246 (inert on a C++ world, 1.11).
  2. Melizza: `StartScript` 6132; its script ends on 230121 and while 5501010 runs; npc flags 0; open the cage (door 30188);
     START_MAP_EVENT 5501010 with the failure condition (the starter or his group lost, 230126 / 230130 with 999, per
     DECISIONS 6) and the return to the fight's start (`datalong4` 6); START_WAYPOINTS on `creature_movement_template` 12277
     (the 24 points, the 1 s wait at 1); the point events: 1 the line and faction 113; 4 the four marauders (`dataint4` 1, 25 s,
     no attack); 8 the six attackers (attack the player); 12 the line, QUEST_EXPLORED 6132 with the group, 2 s, faction back,
     run; 19 the three lines 4 s / 5 s apart facing Hornizz; the end at 24 (respawn 300 s); the assist of the starter's foe.
  3. Dalinda: `StartScript` 1440; ends on 230121; immune-to-NPC off; stand up; START_MAP_EVENT 5501030 (lost check as above);
     the 19 points; point 18 QUEST_EXPLORED 1440 with the group; the end.
  4. The crystal: `gameobject_use_generic_script` 176581 under NOT 230121 with `GO_USE_HANDLED`: summon 11876 at (-346.84,
     1765.13, 138.39, o 5.91), `dataint4` 4 (out of combat) 15 s, attack the user (DECISIONS 7).
  5. The statue: `gameobject_use_generic_script` 177673 under NOT 230121 with `GO_USE_HANDLED`: when the user has 6027
     incomplete and no living 12369 is within 60 yd and the object's lockout map event is not running: summon 12369 at the
     statue, `dataint4` 4, 310 s; the object in use 120 s (DECISIONS 5). The old `gos` 12609 row is then never reached.
  6. The magnet: a hook for a spell-summoned object's spawn (a wip check: a GO spawn script or an object AI rows table on the
     fork; if none, a core gap to A22). With it: the aura unless one is within 30 yd; up to eight spectres in 120 s at random
     points within 40 yd (summon position type random), each moved to the magnet; the spectre's EventAI (the blue aura on spawn,
     at the point the green aura and faction 16, the death counted for a replacement while the map event 5501040 runs); its
     spell list 115600 stays.
  7. The caravan: `creature_movement_template` 11625 (282 points); Cork's EventAI under 5501050: the init summons (two kodos and
     Rigger in formation, active), the camps (10 min, the vendor shown and hidden by a visibility command: a wip check), the
     stops (the quest flag on the giver, the zone yell every 3 min, five then go), `StartScript` 5943 / 5821 (end on 230121; the
     10 s depart, faction 495), the ambushes (3 or 4 summons, attack a random member, the line, the count in a map event data
     slot, unpause at 0), the complete points (the line, QUEST_EXPLORED with the group within 100 yd, faction back, run, the
     giver flipped), the end (despawn all), the fail on a member's death (FAIL_QUEST for the taker); the vendors' `ai_name`
     with a hide-on-spawn event. Item 1 per DECISIONS 4.
  8. Wip checks: the inform keys of the three paths; the visibility command; the GO spawn hook (6); that on i1 no accept or use
     starts an R1 map event.
  - Not copied: items 5-7 (no behaviour, or the design as it is); items 1-4 per DECISIONS 4, 5 and 7.
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for Melizza, Dalinda and Cork; the R1 `expect_fail`s are
  lifted card by card as each turns green with the same windows.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | ME1 / DA2 / GZ2 on "npcFlags: 2." (rows today); ME3, ME8, ME10, GZ3, GZ6, GZ9, GZ11-GZ15 on a missing line; ME4, ME6, GZ1, GZ6, GZ14, IR1, KR1, GM2, GM3 on a missing `seen`; ME8, DA5, GZ9, GZ15, IR5, KR5, GM7 on the quest not complete; DA7 on 1440 not failed; GZ10 / GZ18 on the vendor's visibility; KR1 on a spot away from the statue; GM4 on no attack; GM5 on no curse |
| 2. GM-set vs played | (the character: 4.1) played: accepts, follows, item uses, fights, loot, the run away, turn-ins; GM-set: hops, god mode, the clears, the caravan reset, the reads, the FALLBACK hops to the enders and `.quest add 5381` |
| 3. places a player cannot reach | none: open ground and roads; the cage is the escort's own door |
| 4. which world | W2 in each Setup (EscortAI class on Melizza, Dalinda, Cork; Dalinda for de-iruxos); de-kragaru and de-magnet by the run's world (their subjects are objects) |
| 5. shortcut kills | the named `.aoedamage` clears of trash in Setup and the waves' named FALLBACKs with counts; the `.die` of Cork as the caravan reset (Setup only, DECISIONS 2); no subject killed by GM in a judged step |
| 6. anchored windows | `acc`, `p1`, `m4`, `w`, `k`, `c`, `h3`, `l`, `f`, `u`, `p`, `s1`, `r`, `a`, `cp`, `lv`, `a2`, each set by the act and inside its step; clock windows only where a mode may stay silent |
| 7. scaled | none; de-caravan-top plays the full 10 min camp (DECISIONS 3) |
| 8. what the card does not see | the E and U rows (section 3); the cage and the stand state (shots); the gait and the marauders' fate (recorded); items 1-8 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("Script not found" on a rows world is the start's) |
| 10. staleness | `depends` = `core:modules/mod-zone-desolace/`, `rows:<stamp of de-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, the named clear, the quest premise, `.god on`, W2; the caravan's reset; nothing else |
| 12. the lead's faction | One for the neutral and Alliance content; Orko alone for 5381 (Horde only) (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead faction.
   - Default: **One** for seven cards; **Orko alone** for de-iruxos.
   - Alternative: Pali for the Alliance cards, Rogo for de-iruxos; the neutral cards could play Orko too.
2. The caravan reset in Setup.
   - Default: `.die` on Cork and `.respawn` near his spawn (a GM reset, Setup only, recorded), so the bottom stop comes about
     2 min later; checked on the first run (7.10).
   - Alternative: the live loop: hop to Cork, read `.npc aiinfo` CurrentWaypoint, wait for the stop (up to about 1.8 h).
3. The top caravan card.
   - Default: one long card (about 30 min) that plays the bottom half as a player in its Setup and the 10 min camp in full.
   - Alternative: no top card (GZ10-GZ15 U) until a module conf knob shortens the camp and the wait for a lab overlay (the
     scaled-constant rule).
4. The caravan stall (item 1, D15).
   - Default: fix the module (`SummonedCreatureDespawn` drops the count) on `fix/de-module`, and R1 counts the same way.
   - Alternative: keep the stall as the reference (A16); R1 copies it.
5. The statue on rows (D6).
   - Default: R1 replaces the old `gos` path by a gated use script that matches the C++ (quest gate, one Kragaru, the 120 s
     lockout, at the statue, 310 s out of combat); the old row stays but is never reached.
   - Alternative: delete the old `gos` 12609 row in R1 as well (cleaner; the restore file brings it back).
6. The magnet on rows and the escorts' lost rule (D7, D4).
   - Default: a wip check for a spell-summoned object hook; if the fork has none, the magnet part goes to A22 as a core gap and
     de-magnet keeps its R1 `expect_fail` from GM2 on. The lost rule as the Westfall package has it (the group condition, the
     5 s out-of-combat check as close as the rows allow).
   - Alternative: a creature trigger summoned by the crate's spell instead of the object (a rows-only shape, a divergence to
     record).
7. The crystal on rows (item 3).
   - Default: R1 copies the C++ (no quest check, no state); item 3 stays a note.
   - Alternative: fix the module (quest check, in use until the spirit goes) and copy the fix.
8. Module defects 2 and 5-8.
   - Default: notes; the cards play solo and never meet them (2 is recorded).
   - Alternative: fix the module and copy each fix to the rows in the same package.

## Counts

79 mechanic rows: M 43, E 11, U 25. 42 of the 43 M are read by a card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (43) | W1, W2, ME1, ME3, ME4, ME6, ME8, ME10, ME11, ME15, DA2, DA4, DA5, DA6, DA7, DA10, IR1, IR5, IR7, KR1, KR5, KR8, GM1, GM2, GM3, GM4, GM5, GM7, GM11, GZ1, GZ2, GZ3, GZ5, GZ6, GZ9, GZ10, GZ11, GZ12, GZ13, GZ14, GZ15, GZ18, GZ23 |
| E (11) | ME14, ME16, DA1, IR4, IR6, KR6, KR7, GM10, GZ20, GZ21, GZ22 |
| U (25) | W3, ME2, ME5, ME7, ME9, ME12, ME13, ME17, DA3, DA8, DA9, IR2, IR3, KR2, KR3, KR4, GM6, GM8, GM9, GZ4, GZ7, GZ8, GZ16, GZ17, GZ19 |

D: 15:

| Class | Count | D |
|---|---|---|
| open | 1 | D7 |
| module wrong | 2 | D14, D15 |
| rows wrong | 8 | D1, D2, D3, D4, D5, D6, D8, D9 |
| accepted | 0 | |
| equal on both | 4 | D10, D11, D12, D13 |

Module defects: 8 items: medium 1 (item 1), low 3 (items 2-4), trivial 3 (items 5-7), doc 1 (item 8); plus two core notes (not
counted). Rows defects: 1 (R1 high). Rows wip: **needed** (R1, one package `de-rows`, ids 5501001-5501099, map events 5501010,
5501030, 5501040, 5501050, quest start scripts 6132, 1440, 5943, 5821).

Old cards: none of this module's; one hit elsewhere (az-loramus, a comment): keep (section 2).

Open checks: 10 (6.1-6.10).

New cards: 8, seven led by One (Alliance), one by Orko alone (Horde):

| Folder | Cards |
|---|---|
| `Get-Me-Out-of-Here` | de-melizza |
| `Return-to-Vahlarriel` | de-dalinda, de-dalinda-lost |
| `Hand-of-Iruxos` | de-iruxos |
| `Book-of-the-Ancients` | de-kragaru |
| `Ghost-o-plasm-Round-Up` | de-magnet |
| `Gizelton-Caravan` | de-caravan-bottom, de-caravan-top |
