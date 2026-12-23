# Ashenvale (map 1, zone 331): the audit sheet

Opus 5.5, 2026-11-14 (the coverage check of the zone module). Same structure as `test-cases/Loch-Modan/SHEET.md`; the escort model
is Loch Modan's and `test-cases/Swamp-of-Sorrows/SHEET.md` (an `npc_escortAI` started at a quest accept), and the lessons of
`test-cases/Loch-Modan/REVIEW-cards.md` and `test-cases/Thunder-Bluff/REVIEW-cards.md` are built into 5.1. the owner’s rule of
2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows
identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (FE4, MU12 ...) are cited
in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.10.

It covers the whole module `modules/mod-zone-ashenvale`: **eight registered names** (`av:1062-1110`), all legacy named scripts:
- `npc_feero_ironhand` (Feero Ironhand 4484, quest 976 "Supplies to Auberdine", Alliance): an `npc_escortAI` that runs 33 points
  from Maestra's Post with three ambushes (four Dark Strand Assassins, three Forsaken Scouts, then Balizar, Aligar and Caedakar),
  credits 976 at point 30 and is gone at the path's end.
- `npc_muglash` (Muglash 12717, quest 6641 "Vorsha the Lasher", Horde) and `go_naga_brazier` (the Naga Brazier 178247): Muglash
  walks from Zoram'gar to the brazier, waits for the player to put it out, then holds off two naga waves and Vorsha the Lasher,
  credits 6641, and is gone. If the player never touches the brazier he loses patience and the quest fails.
- `npc_ruul_snowhoof` (Ruul Snowhoof 12818, quest 6482 "Freedom to Ruul", Horde): a walking escort in bear form out of Thistlefur
  Village with two furbolg ambushes; credit at point 25.
- `npc_torek` (Torek 12858, quest 6544 "Torek's Assault", Horde): a running escort into Silverwing Outpost; Duriel Moonfire and two
  defenders at point 19; credit at point 20.
- `event_king_of_the_foulweald`, `go_foulweald_totem_mound`, `npc_enraged_foulweald` (quest 6621 "King of the Foulweald", Horde):
  Karang's Banner planted at the Foulweald Totem Mound 178206 starts a 480 s event: Enraged Foulwealds 12921 come for the banner
  (each killed in the first 170 s is replaced), Chief Murgut 12918 comes at 180 s, his death drops the totem the quest needs.

With them, the base data those hooks lean on: the templates and spawns, the four `script_waypoint` paths, the texts, the escort
factions 10 / 33 / 1174, the quests and their chains (973 -> 976, 216 -> 6621), the summons' own EventAI rows, the brazier and the
banner objects and spells, the rows' own `event_scripts` 6721 and `quest_start_scripts` 6482, and the escort base
`ScriptedEscortAI.cpp` (the 100 yd lost check, the fail, the assist, the end of the path, `ResetEscort`).

**Count:** 79 mechanic rows: M 48, E 18, U 13 (47 M read by a new card; W1 is a log read for the lab). **Cards: 7** new (`av-` prefix,
none exist): av-feero, av-feero-lost, av-vorsha, av-vorsha-lost, av-ruul, av-torek, av-foulweald. No old card covers the module.
**Rows today** (fork/1181dev **31a4683e1**, the base world and every dated update): Feero, Muglash, Ruul and Torek have `ai_name`
'' (so `AggressorAI`), no `creature_movement_template`, no EventAI rows; quests 976, 6544 and 6641 have no `StartScript`; 6482's
`StartScript` only opens Ruul's cage for 30 s; the brazier 178247 is NO_INTERACT and nothing clears the flag; nothing names these
ids in `sql/d6` or `sql/wip_updates`. On a rows world **the four escort quests can never be completed** (all four are event quests,
`SpecialFlags` 2). The Foulweald event runs on rows, but as a **different event** (`event_scripts` 6721: waves of ordinary
Foulwealds, no Enraged Foulweald, no fight for the banner, Murgut at another spot); 6621 is completable on both modes. **A rows wip
package is needed** (R1 and R2, section 8.2; free ids **3310001-3310099**, the zone id 331 times 10000 plus n; map events 3310010,
3310030, 3310050, 3310070, 3310090; quest start scripts 976, 6544, 6641 new and 6482 extended; `event_scripts` 6721 replaced).
**D: 12** (module wrong 0, rows wrong 5, open 3, accepted 0, equal on both 4). **Module defects: 11 items** (low 5, trivial 4,
doc 2). **Rows defects: 2** (R1 high, R2 medium). **Lead faction (4.1):** Ashenvale is contested, so per quest: **One** (Alliance)
for the two Feero cards (976 is Alliance only, Feero and Delgren stand at Maestra's Post); **Orko** (Horde) alone for the other five
(6641, 6482, 6544 and 6621 are Horde only, their NPCs stand in Zoram'gar, Splintertree and the Horde camps).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-ashenvale/` on fork/1181dev **31a4683e1** (the module's last commit **bfc12d0a1**; the reads were
  made at a79880096, and a79880096..31a4683e1 touches only Durotar's rows). This worktree is tc/av-sheet off fork tc/cards-new-way
  89976140a. 1112 + 22 lines of C++, the README and the conf:
  - `av` = `src/ashenvale.cpp` (1112):
    - header `av:17-22` (`SD%Complete: 70`, `SDComment: Quest support: 976, 6482, 6544, 6641`); ContentData `av:24-29` lists the
      four escort NPCs only.
    - Muglash: the enum `av:41-70` (texts 8566, 8555, 8556, 8410, 8412, 8413, 8569, 8558, 8564, 8565, script texts -1780221 and
      -1780222; quest 6641; brazier 178247; naga 3713, 3717, 3712, 3944, 3711, 3715; Vorsha 12940); the wave spots `av:72-86`.
      `struct npc_muglashAI : public npc_escortAI` `av:88-282`: `Reset` `av:105-116` (event timer 10 s, impatience 30 s, count 0;
      the wave and the brazier flag only when not escorting); `Aggro` `av:118-127` (8412 half the time, while paused);
      `JustRespawned` `av:129-133` (IMMUNE_TO_NPC); `WaypointReached` `av:135-169` (0: 8555; 24: 8556, the brazier within 10 yd made
      usable and the escort paused; 25: 8558 and `GroupEventHappens(6641)`; 26: 8564; 27: 8565); `DoWaveSummon` `av:171-208`
      (1: 3713, 3717, 3712; 2: 3944, 3711, 3715; 3: Vorsha; all `TIMED_OR_DEAD` 60 s; 4: 8569 and the cheer; 5: unpause);
      `JustSummoned` `av:210-213` (each summon attacks Muglash); `UpdateEscortAI` `av:215-281` (out of combat and paused: the waves
      on the timer, 9 s apart, Vorsha at once after wave 2, the end 2 s after Vorsha; without the brazier out: -1780221 at 30 s,
      -1780222 and the brazier back to NO_INTERACT at 60 s, then 3 s later `JustDied(nullptr)` + `ResetEscort()`).
      `QuestAccept_npc_muglash` `av:284-306` (8566; IMMUNE_TO_NPC off; faction 33; `Start(false, ...)` walk; the closest brazier in
      1000 yd reset and READY; `return true` for every quest). `GOHello_go_naga_brazier` `av:313-327` (Muglash within 10 yd: 8410,
      the flag set, `return false` so the default use goes on; otherwise `return true`, nothing).
    - Ruul: the enum `av:333-342` (quest 6482; 3921, 3922, 3926; text 8265; aura 20514; faction 33). `npc_ruul_snowhoofAI`
      `av:344-389`: `Reset` adds 20514 (`av:353`); points 13 and 19 summon a Totemic, an Ursa and a Pathfinder at fixed spots,
      `TIMED_OR_DEAD` 60 s (`av:360-372`); 25: 20514 off, 8265, `GroupEventHappens(6482)` (`av:374-380`); `JustSummoned` attacks
      Ruul (`av:387`). `QuestAccept_npc_ruul_snowhoof` `av:391-402` (faction 33, stand, `Start(false)` walk).
    - Torek: the enum `av:414-428` (texts 8284, 8278, 8282, 8280, 8281; Rend 11977, Thunderclap 8078; faction 1174; 12859, 12860,
      12896, 12897; quest 6544). `npc_torekAI` `av:435-523`: `JustDied` `av:451-461` (raiders within 40 yd `DisappearAndDie`, then
      the base); points 1: 8278, 8: 8282, 19: Duriel, a Sentinel, a Warrior at the gate (`TIMED_OR_DEAD` 25 s), 20: 8280 and
      `GroupEventHappens(6544)`, 21: 8281, 22: raiders within 40 yd gone (`av:466-498`); `JustSummoned` attacks Torek (`av:502`);
      `UpdateEscortAI` `av:505-522` (Rend every 20 s, Thunderclap every 30 s, melee; no call to the base).
      `QuestAccept_npc_torek` `av:530-549` (the TODO "companions don't follow" `av:534`; 8284; `SetFactionTemporary(1174,
      RESTORE_RESPAWN)` on Torek and on every raider within 40 yd; `Start(true)` run).
    - Feero: the enum `av:560-579` (texts 1292, 1372, 1294, 1373, 1309, 1310, 1374, 1313, 1499, 1315; quest 976; 3879, 3893, 3898,
      3899, 3900); the comment "summon coords and event sequence are guesswork" `av:581-584`; the spots `av:586-600`.
      `npc_feero_ironhandAI` `av:602-722`: `Reset` `av:613-620`; points 14: 1372 and four assassins at 30 yd, 20: 1373 and three
      scouts at 15 yd, 29: 1374 and the three elites at fixed spots, 30: `GroupEventHappens(976)` (`av:622-657`); `AttackedBy`
      `av:660-671` (1499 at Balizar's first attack; no base call); `DoSpawnMob` `av:674-680` (`TIMED_OR_DEAD` 20 s);
      `SummonedCreatureJustDied` `av:682-702` (count less one; at 0: 1294 / 1310 / 1315 by entry); `JustSummoned` `av:704-720` (a
      scout says 1309 when the count is 1; Balizar says 1313; count plus one; every summon attacks the escort's **player**).
      `QuestAccept_npc_feero_ironhand` `av:728-742` (1292; faction 10; IMMUNE_TO_NPC off; `Start(true)` run).
    - Foulweald: the enum and spots `av:745-772` (12921, 12918; 178205 banner, 178207 banner aura, 178206 mound; 6821, 20786,
      20783; text 8398; spots 0-3). `go_foulweald_totem_moundAI` `av:776-920`: `Reset` (phase 1, 170 s); `EventStart` `av:795-823`
      (refused while running; two 12921 at spots 0 and 1, `TIMED_OR_DEAD` 120 s, sent to the mound, home there, respawn delay 900);
      `EventEnded` `av:825-835` (the nearest banner in 100 yd removed, Reset); `EnragedFoulwealdJustDied` `av:837-862` (phase 1
      only: a replacement at a random spot of four); `UpdateAI` `av:864-918` (phase 2: 10 s; phase 3: Murgut at spot 3,
      `TIMED_OR_DEAD` 300 s, sent to the mound, and the banner aura 178207 at the banner for 120 s if a banner is within 100 yd;
      300 s; phase 4: `EventEnded`). `npc_enraged_foulwealdAI` `av:927-1038`: `Reset` adds 6821; `JustDied` tells the mound;
      `MovementInform` point 2 -> `HitBanner`; no `AttackStart` while channeling; `HitBanner` `av:970-983` (a banner within contact
      + 1 yd: channel 20786 at it, 8398, 10 s); `UpdateAI` `av:985-1019` (out of combat every 10 s: hit the banner or walk to it, 100
      yd search); `SpellHit` `av:1021-1031` (20783 with the mound within **3 yd**: `EventEnded`).
      `ProcessEventId_event_king_of_the_foulweald` `av:1046-1054` (an unchecked cast of the target to `GameObject`, `EventStart`,
      `return true` always).
  - `ldr` = `src/mod_zone_ashenvale_loader.cpp` (22): `ldr:15-17` the Enable gate and its line, `ldr:20-21` `AddSC_ashenvale` and
    "[mod-zone-ashenvale] Ashenvale's scripts registered from the module".
  - `readme` = `README.md` (`readme:14-15`: "the names find no script, and the core gives the creatures their `ai_name`"); `conf` =
    `conf/mod-zone-ashenvale.conf.dist` (`conf:12` Enable = 1).
- **Core** (fork/1181dev, `git show`):
  - `esc` = `src/game/AI/ScriptedEscortAI.cpp` (591): `esc:95-134` `AssistPlayerInCombat` (CAN_ASSIST, 40 yd); `esc:136-166`
    `MoveInLineOfSight`; `esc:168-178` `JustDied` (`GroupEventFailHappens`); `esc:180-195` `JustRespawned` (template faction back,
    Reset); `esc:197-211` `EnterEvadeMode`; `esc:214-243` the group's lost rules; `esc:245-305` the waypoints, `esc:252-283` the
    path's end (quest giver flag back, `DisappearAndDie`); `esc:307-327` the 5 s lost check (out of combat; 100 yd; calls `JustDied`
    and `ResetEscort`); `esc:332-349` `ResetEscort`; `esc:351-369` the default `UpdateEscortAI` (makes hostiles in aggro range
    attack the escort); `esc:371-433` `MovementInform`; `esc:468-527` `Start` (refused in combat or already escorting; npc flags to
    0 at `esc:513`; first point after 2.5 s); `esc:550-555` the `.npc aiinfo` EscortAI lines; `esc:557-591` the return to the
    fight's start.
  - **`ResetEscort` and the X-as-Z teleport**: at 31a4683e1 `esc:343` reads `NearTeleportTo(fRetX, fRetY, fRetZ, o)`; the old
    X-as-Z defect was fixed by **04b0c6e94** (2026-11-02, "npc_escortAI::ResetEscort teleports the escort to its respawn Z, not to
    Z = X"). All four escorts reach `ResetEscort` through the lost check, Muglash also directly (`av:268`). Noted, not planned
    around; the cards read the respawn, not the teleport.
  - `esc:574` still reads `GetPosition(fPosX, fPosY, fPosY)`, in the >1000 yd error branch only (a core note, as Loch Modan's).
  - `sel` = `src/game/AI/CreatureAISelector.cpp:44-46` (the script's AI first); `sm` = `src/game/ScriptMgr.cpp` (`sm:5116-5135`
    `OnProcessEvent`: rows `event_scripts` only when no script returns true; `sm:5687` `DoScriptText`: ids >= 0 from
    broadcast_text, negative from script_texts); `se` = `src/game/Spells/SpellEffects.cpp:1586-1600` (`EffectSendEvent`: the
    target is the spell focus object or the GO target); `ts` = `src/game/Objects/TemporarySummon.cpp:124-145` (`TIMED_OR_DEAD`:
    the timer runs only out of combat); `cmd` = `src/game/Commands/Commands.cpp` (`:2954-2982` `.aoedamage <damage> <range>`,
    default range 10; `:4276` `.quest status`; `:4306` `.quest complete`); `ScriptMgr.h:2449-2450` FACTION_ESCORT_A 10 / H 33;
    `UnitDefines.h:412-417` (0x100 IMMUNE_TO_PLAYER, 0x200 IMMUNE_TO_NPC, 0x1000 PVP, 0x8000 swim animation); `CreatureAI.cpp:45-49`
    the default `AttackedBy`.
- **Rows** (fork/1181dev 31a4683e1, read as files; `base` = `sql/base/tw_world_*.sql`, `w` = `sql/database_updates/world/`):
  - `w0510` = `w/20260510092659_world.sql` (the whole creature_template; columns 16 faction, 17 npc_flags, 34 unit_flags, 59
    spell_list_id, 62 auras, 65 ai_name, 77 flags_extra, 79 script_name):
    - `w0510:5745` Feero 4484: level 20, 532 hp, faction 123, npc 2, walk 1, run 1, unit_flags 4608 (PVP, IMMUNE_TO_NPC), ai '',
      flags_extra 1572864 (CAN_ASSIST and the PVP bit), 'npc_feero_ironhand'.
    - `w0510:9610` Muglash 12717: level 25, 847 hp, faction 29, npc 2, walk 1, unit_flags 33280 (IMMUNE_TO_NPC, swim), ai '',
      1572864, 'npc_muglash'.
    - `w0510:9658` Ruul 12818: level 26, 1238 hp, faction 714, npc 2, walk 1.2, unit_flags 4352 (PVP, IMMUNE_TO_PLAYER), auras
      '20514', ai '', 524288, 'npc_ruul_snowhoof'.
    - `w0510:9663` Torek 12858: level 24, 1432 hp, faction 83, npc 2, run 1.14286, unit_flags 4096, spells 11977 / 8078, spell list
      0, ai '', 1572864, 'npc_torek'. `w0510:9664` Splintertree Raider 12859: faction 83, ai '' (AggressorAI), no script.
      `w0510:9665` Duriel 12860 faction 124, spell list 128600; `w0510:9675-9676` Silverwing Sentinel 12896 / Warrior 12897,
      faction 124, EventAI.
    - `w0510:9686` Enraged Foulweald 12921: level 23-24, faction 82, 'EventAI', 'npc_enraged_foulweald'. `w0510:9683` Chief
      Murgut 12918: level 26, EventAI. `w0510:9695` Vorsha 12940: level 22, 1338 hp, faction 74, spell list 129400, EventAI.
    - the naga `w0510:5147-5151`, `:5312` (faction 74, EventAI); the Thistlefur `w0510:5292-5297` (faction 82, EventAI); Dark
      Strand / Forsaken / the elites `w0510:5255-5274` (faction 16, EventAI); Foulweald Warrior / Ursa / Totemic 3743 / 3749 /
      3750 `w0510:5167-5172` (faction 82, EventAI).
    - the givers and enders: Delgren 3663 `w0510:5109` (faction 123), Karang 12757 `w0510:9624` (faction 29, npc 3, gossip
      4401), Warsong Runner 12863 `w0510:9668` (faction 29, npc 3, gossip 4981), Yama Snowhoof 12837 `w0510:9661` (faction 104),
      Ertog Ragetusk 12877 `w0510:9674` (faction 29).
    - No later update changes these templates (the later hits are loot, quest texts and item rows).
  - `cre` = `base/tw_world_creature.sql:57` (map 1): Feero 32783 (3176.71, 188.245, 3.62), respawn 10, spawn_flags 1 (active);
    Delgren 32431 8.8 yd from him, respawn 10; Muglash 33115 (3341.65, 1004.38, 3.898), respawn 300; Karang 34184 10.3 yd and the
    Warsong Runner 32383 18.5 yd from him; Ruul 32333 (3347.35, -694.70, 159.93), respawn 300, spawn_flags 1; Torek 32373
    (1778.68, -2241.09, 107.94), respawn 300, with the raiders 32378-32380 within 4.2 yd, respawn 900; Yama 32342 (2331.42,
    -2573.9); Ertog 32394 (2271.91, -2511.46). No spawn of 12921, 12918, 12940 or 12860.
  - `gob` = `base/tw_world_gameobject.sql:58`: the mound 178206 guid 99996 (2232.68, -1550.47, 90), the brazier 178247 guid 47873
    (3611.72, 1144.3, 9.75), Ruul's cage 178147 guid 48166 (3347.26, -694.84). `got` = `base/tw_world_gameobject_template.sql:72`
    and `w/20260508192404_world.sql:7675-7688`: the mound type 8 (spell focus 1063, radius 7), 'go_foulweald_totem_mound'; the
    brazier type 1 (button), flags 16 (NO_INTERACT), lock 93, trap 178248, 'go_naga_brazier'; the banner 178205 type 6 (trap),
    faction 114, spell 20746; 178207 'Karang's Banner Aura' type 5; the basket 178227 type 3, loot 15160.
  - `spl` = `base/tw_world_spell_template.sql`: 20737 "Summon Karang's Banner" (`spl:16393`: focus 1063; summon object 178205,
    send event 6721); 20746 (`spl:16402`, summons 178207); 20786 (`spl:16442`, a channel with a 10 s periodic 20783); 20783
    (`spl:16439`, a dummy on self); 20818 (`spl:16473`, summons the basket 178227); 20514 (`spl:16203`, Ruul's bear form); 6821
    (`spl:5803`, Corrupted Strength).
  - `sev` = `base/tw_world_scripted_event_id.sql:39`: (6721, 'event_king_of_the_foulweald'). `evs` =
    `base/tw_world_event_scripts.sql:58`: event 6721 = SUMMON_CREATURE of 3743 / 3749 / 3750 at the four C++ spots at 5, 25, 55,
    75, 105, 125 and 155 s, each with a 180 s despawn, and Chief Murgut 12918 at 180 s at (2208.93, -1567.59, 87.23).
  - `qss` = `base/tw_world_quest_start_scripts.sql:58`: (6482, delay 0, command 11, guid 48166, 30 s): Ruul's cage opens. No
    `quest_start_scripts` for 976, 6544, 6641 or 6621; no `quest_end_scripts` for any of them.
  - `swp` = `base/tw_world_script_waypoint.sql:44`: 4484 points 0-32 (14 and 20 wait 5 s, 15 and 21 wait 20 s, 29 waits 5 s, 30
    waits 10 s; 1249 yd); 12717 points 0-29 (24 waits 5 s 'SAY_MUG_BRAZIER', 26 waits 3 s; 328 yd to point 24); 12818 points 0-25
    (1 waits 4 s, 13 'Ambush 1' and 19 'Ambush 2' wait 1 s, 21 waits 4 s, 25 'end' waits 10 s; 604 yd); 12858 points 0-22 (0
    waits 5 s, 20 'win', 21 waits 60 s 'stay'; 272 yd).
  - `w0507` = `w/20260507165648_world.sql`: 976 `:1928` (level 24, races 589, `SpecialFlags` 2); 6482 `:3776` (races 434,
    `SpecialFlags` 2, `StartScript` 6482); 6544 `:3787` (434, 2); 6621 `:3820` (434, `SrcItemId` 16972, `ReqItemId1` 16976);
    6641 `:3829` (434, 2). `w0516` = `w/20260516210743_world.sql`: `:965-969` 976 `PrevQuestId` 973, `:3665-3669` 6621
    `PrevQuestId` 216. 973 and 216 have no prerequisite.
  - `rel` = `w/20260507184157_world.sql`: Delgren gives 973 and ends 973 and 976 (`rel:1315-1318`); Feero gives 976; Muglash
    gives 6641, the Warsong Runner ends it; Ruul gives 6482, Yama ends it (`rel:3150`); Torek gives 6544, Ertog ends it; Karang
    gives and ends 216 and 6621 (`rel:3147-3148`).
  - `bt` = `base/tw_world_broadcast_text.sql:49` (all positive text ids; 8398 is an emote, chat type 2); `st` =
    `base/tw_world_script_texts.sql:52` (-1780221 "Vorsha must fall. Are you going to douse the flame or not?", -1780222 "You have
    tested my patience. I will return to the Outpost ...").
  - `aie` / `ais` = `base/tw_world_creature_ai_events.sql:52` / `_ai_scripts.sql:58`: 12921 1292101 (spawn: aura 6821), 1292102
    (hit by 20746: channel 20786, 8398); Murgut 1291801 (aggro: 8350), 1291802 (death: 20818 the basket, 8351); Vorsha (Lash);
    the naga, Thistlefur, Silverwing, Dark Strand, Forsaken and the elites (flee at 15 %, casts; Balizar an imp at spawn,
    Caedakar Lightning Shield). No EventAI rows for 4484, 12717, 12818, 12858, 12859 or 12860.
  - `gl` = `base/tw_world_gameobject_loot_template.sql:44` (15160 -> 16976 at 100 %) and `w/20260511053220_world.sql` (178227 ->
    16976).

## 1. Inventory

### 1.1 Units, texts, quests (map 1)

| Unit | Entry | Spawn | Faction | Role |
|---|---|---|---|---|
| Feero Ironhand | 4484 | 32783, Maestra's Post, respawn 10 | 123, 10 on the escort | 976's giver and escort |
| Delgren the Purifier | 3663 | 32431, 8.8 yd from Feero | 123 | gives 973, ends 973 and 976 |
| Muglash | 12717 | 33115, Zoram'gar, respawn 300 | 29, 33 on the escort | 6641's giver and escort |
| Warsong Runner | 12863 | 32383, 18.5 yd from Muglash | 29 | ends 6641 |
| Karang Amakkar | 12757 | 34184, 10.3 yd from Muglash | 29 | gives and ends 216 and 6621 |
| Ruul Snowhoof | 12818 | 32333, in the cage 48166, respawn 300 | 714, 33 on the escort | 6482's giver and escort |
| Yama Snowhoof | 12837 | 32342, Splintertree | 104 | ends 6482 |
| Torek | 12858 | 32373, respawn 300 | 83, 1174 on the escort | 6544's giver and escort |
| Splintertree Raider | 12859 | 32378-32380, 4 yd from Torek, respawn 900 | 83, 1174 on the escort | the companions that stay |
| Ertog Ragetusk | 12877 | 32394, Splintertree | 29 | ends 6544 |
| Duriel Moonfire, Silverwing Sentinel / Warrior | 12860, 12896, 12897 | the outpost's defenders; summoned at point 19 | 124 | Torek's foes |
| Dark Strand Assassin, Forsaken Scout, Aligar, Balizar, Caedakar | 3879, 3893, 3898-3900 | summoned | 16 | Feero's ambushes |
| Wrathtail naga, Vorsha the Lasher | 3711-3717, 3944, 12940 | summoned | 74 | Muglash's waves |
| Thistlefur Ursa / Totemic / Pathfinder | 3921, 3922, 3926 | summoned (and static ones by the path) | 82 | Ruul's ambushes |
| Enraged Foulweald, Chief Murgut | 12921, 12918 | summoned | 82 | the Foulweald event |

Texts (from `bt` and `st`; benilla shows them as it does, so every quote is **benilla, unverified** until a first run records it):
Feero 1292 "We must move quickly ...", 1372 "It looks like we're in trouble ...", 1294 "Assassins from that cult ...", 1373
"Hold! I sense an evil presence... Undead!", 1309 (a scout) "A paladin! ...", 1310 "They're coming out of the woodwork ...", 1374
"These three again?", 1313 (Balizar) "Not quite so sure of yourself without the Purifier, hm?", 1499 "I'll finish you off ...",
1315 "Well done! ..."; Muglash 8566 "Are you sure that you are ready? ...", 8555 "This will be a tough fight ...", 8556 "This is
the brazier ...", 8410 "Now we must wait ...", 8412 "Be on your guard ...", 8569 "We have done it ...", 8558 "You have my deepest
gratitude ...", 8564 "I am going to patrol the area ...", 8565 "Please return to Zoram'gar ...", -1780221, -1780222; Ruul 8265
"Thank you for freeing me ..."; Torek 8284 "Everyone ready?", 8278 "Ok, let's move out!", 8282 "Prepare yourselves ...", 8280
"Silverwing is ours!", 8281 "Go report that the outpost is taken ..."; Enraged Foulweald 8398 "%s attacks Karang's Banner!"
(emote); Murgut 8350, 8351.

### 1.2 The ways in and the ways

- **Feero** stands at Maestra's Post, open ground, with Delgren and Orendil Broadleaf (friendly). His path runs 1249 yd north; the
  only spawns within 20 yd of it are friendly or a GM-only trigger NPC (112180). He runs (run 1, about 7 yd/s, as a player).
- **Muglash** stands in Zoram'gar among Splintertree Guards (12903, friendly to the Horde, hostile to One). His path walks 328 yd
  to the brazier on the shore (about 2.5 yd/s, point 24 at about acc+134 s). Hostiles within 20 yd of the path: a Wrathtail Sea
  Witch 3715 (5 yd from the leg to point 5), a Myrmidon 3711 (12 yd, point 7), two Razortails 3712 (17 yd, points 14-15), a
  Clattering Crawler 3812 (8 yd, point 2) and a Spined Crawler 3814 (16 yd, point 6). None within 45 yd of the brazier.
- **Ruul** is in his cage in Thistlefur Village; the path walks 604 yd (3 yd/s) through the village: twelve static furbolgs within
  20 yd of it (3921 x6, 3922 x5, 3926, 3925, 3924 x2), a Thistlefur Totemic 3922 2.7 yd from the second ambush spot and one 10.7
  yd from the first, a Wildthorn Stalker 3819 (point 22), and an **Ashenvale Bear 3809 2.8 yd from the path's last point**.
- **Torek** stands with three raiders south of Silverwing Outpost; he runs 272 yd (8 yd/s, faster than a player's 7) into the
  outpost: seven Sentinels and three Warriors stand within 7 yd of the path's points 13-20 (the assault's content).
- **The mound** is in the Foulweald; within 45 yd: Oakpaw 10640 (a rare, 35 yd) and a Foulweald Warrior 3743 (44 yd).
- Every hop is a `.go creature` (the giver) or a `.go xyz` on open ground with the z from the floor tool (`av_floor.tsv`, as
  `lm_floor.tsv`); every spot at least 25 yd from a hostile spawn, off branches and tent flaps.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); "Script not found" lines for the eight names | the world log at start: a log read for the lab (6.9) | M | n/a | none |
| W2 | the escorts' AI | `npc_feero_ironhandAI`, `npc_muglashAI`, `npc_ruul_snowhoofAI`, `npc_torekAI`, `npc_enraged_foulwealdAI` (`sel:44-46`) | `AggressorAI` today (`ai_name` ''); `CreatureEventAI` after R1 | `.npc aiinfo` on the card's escort in Setup (av-foulweald: none to select before the event; it reads the first 12921's class after the use), reply waited for: the module class on i1 / i2 / w2, `AggressorAI` or `CreatureEventAI` on i3 / w1 | M | n/a (the proof) | all |
| W3 | the module unloaded while running | units already spawned keep the C++ AI; the accept and event hooks go at once | the rows from the next accept, event and respawn | none: `module unload` is a console command | U | D9 | none |

### 1.4 Feero's escort, "FE" (quest 976)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| FE1 | at the accept he says 1292 | `av:732` | none (R1) | Accept: 1292 in the monster-say record in acc..acc+3 | M | D1 | av-feero, av-feero-lost |
| FE2 | at the accept: faction 10, IMMUNE_TO_NPC off, npc flags 0 | `av:733-734`, `esc:513` | none: "Faction: 123.", "npcFlags: 2." (R1) | Accept: `.npc info` at acc+1 "Faction: 10." and "npcFlags: 0." | M | D1 | av-feero, av-feero-lost |
| FE3 | he runs the 33 points of `script_waypoint` 4484 | `av:736` (`Start(true)`), `swp` | none: he stands (R1) | Accept: his first wire move in acc+1..acc+6 (the premise of every later step) | M | D1 | av-feero, av-feero-lost |
| FE4 | at point 14 he says 1372 and four Dark Strand Assassins 3879 appear 30 yd off and attack the player | `av:625-631`, `av:674-680`, `av:719` | none (R1) | Ambush 1: 1372 in acc+45..acc+90 (FALLBACK window), mark a1; four wire `seen 3879` in a1-1..a1+3; four `attack start by 3879 on ` in a1..a1+6, the targets recorded (expected One) | M | D1 | av-feero |
| FE5 | the four dead: 1294 | `av:682-692` | none (R1) | Ambush 1: One kills them (played), mark k1 at the last death; 1294 in k1..k1+3 | M | D1 | av-feero |
| FE6 | at point 20 he says 1373 and three Forsaken Scouts 3893 appear 15 yd off and attack the player; the second one summoned says 1309 (the count is 1 at its `JustSummoned`) | `av:633-639`, `av:704-712` | none (R1) | Ambush 2: 1373 in k1+20..k1+75, mark a2; three `seen 3893` in a2-1..a2+3; 1309 said by a Forsaken Scout in a2..a2+3 (only if FE5's 1294 came: the count's premise, item 3) | M | D1 | av-feero |
| FE7 | the three dead: 1310 | `av:693-695` | none (R1) | Ambush 2: mark k2 at the last death; 1310 in k2..k2+3 | M | D1 | av-feero |
| FE8 | at point 29 he says 1374; Balizar 3899, Aligar 3898 and Caedakar 3900 appear at fixed spots; Balizar says 1313; all attack the player | `av:641-649`, `av:713-719` | none (R1) | Final: 1374 in k2+80..k2+150, mark a3; `seen 3899`, `seen 3898`, `seen 3900` in a3-1..a3+3; 1313 said by Balizar in a3..a3+3 | M | D1 | av-feero |
| FE9 | Balizar's first attack on Feero: 1499 | `av:660-671` | none (R1) | none judged: the summons attack the player (`av:719`), so Balizar hits Feero only if he switches; recorded if seen (item 2) | U | D1 | none |
| FE10 | at point 30 the escort's player (and his group at reward distance) has 976 complete | `av:650-655` | **never**: nothing completes the event quest (R1) | Final: the quest log's 976 complete by the end of the step; `.quest status 976` "[COMPLETE] - Rewarded: No" (mark c) | M | D1 | av-feero |
| FE11 | the three elites dead: 1315 | `av:696-700` | none (R1) | Final: mark k3 at the last death; 1315 in k3..k3+3 | M | D1 | av-feero |
| FE12 | the path's end (point 32): the quest giver flag back, he is gone; back at his spawn after 10 s | `esc:252-283`, `cre` | none (R1) | End: wire `gone 4484` in c+5..c+60 (his last 52 yd and the 10 s wait at point 30) | M | D1 | av-feero |
| FE13 | the lost escort: his player dead or beyond 100 yd, checked every 5 s out of combat: 976 fails, he is put home and is gone; back after 10 s with faction 123 and the quest giver flag | `esc:307-327`, `esc:168-178`, `esc:332-349`, `esc:180-195` | none (R1; D6) | av-feero-lost: Away: One runs 150 yd off, mark l; the quest log's 976 failed in l..l+15, mark f; `.quest status 976` "[FAILED]"; Back: wire `seen 4484` in f+5..f+40 at Maestra's Post; `.npc info` "Faction: 123." and "npcFlags: 2." | M | D1 | av-feero-lost |
| FE14 | while escorting he joins any fight of a player within 40 yd (CAN_ASSIST) | `esc:95-134`, `w0510:5745` | none (R1 item: the escort's player only, D7) | recorded: any `attack start by 4484 on ` in the ambush windows | E | D7 | av-feero (recorded) |
| FE15 | the summons' own rows: flee at 15 %, Balizar's imp, Caedakar's Lightning Shield | `aie` / `ais` (both modes) | the same once summoned | none judged; recorded if seen | E | D11 | none |
| FE16 | a summon that stays alive out of combat for 20 s is gone and never counted: 1294 / 1310 / 1315 never come, the 1309 speaker shifts (item 3) | `av:679`, `ts:124-145`, `av:682-720` | R1 the same (the C++ is the reference) | none: One kills every summon within seconds | U | = | none |
| FE17 | his death fails 976 | `esc:168-178` | none (R1) | none: a 532 hp level 20 that the summons do not attack; a kill would be a GM shortcut | U | D1 | none |

### 1.5 Muglash's escort and the brazier, "MU" (quest 6641)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MU1 | at the accept: 8566, IMMUNE_TO_NPC off, faction 33, npc flags 0, a walk starts; the brazier is reset and READY | `av:284-306`, `esc:513` | none: "Faction: 29.", "npcFlags: 2.", he stands (R1) | Accept: 8566 in acc..acc+3; `.npc info` at acc+1 "Faction: 33." and "npcFlags: 0."; his first wire move in acc+1..acc+6 | M | D2 | av-vorsha, av-vorsha-lost |
| MU2 | point 0: 8555 | `av:139-142` | none (R1) | Accept: 8555 in acc+1..acc+8 | M | D2 | av-vorsha, av-vorsha-lost |
| MU3 | point 24: 8556; the brazier (within 10 yd) loses NO_INTERACT; the escort pauses | `av:143-154`, `got` (flags 16) | none: the brazier keeps NO_INTERACT for ever (R1) | Brazier: 8556 in acc+110..acc+170 (FALLBACK window), mark b; `.gobject info 47873` in b+1..b+3: the flags without NO_INTERACT (the form a lab point) | M | D2 | av-vorsha, av-vorsha-lost |
| MU4 | the brazier used with Muglash within 10 yd: 8410; the default use goes on (the brazier is put out) | `av:313-327` | none (R1) | Brazier: One clicks the brazier (played), mark u; 8410 in u..u+3; `.gobject info 47873` "GO State: 0" (active, the lab sets the expected state) | M | D2 | av-vorsha |
| MU5 | the brazier used with Muglash farther than 10 yd: nothing | `av:315`, `av:326` | none (the flag forbids any use) | none: before point 24 the flag forbids the use on both modes; after it Muglash stands by it | U | = | none |
| MU6 | wave 1 (about 10 s after the use, out of combat): a Wave Rider 3713, a Sorceress 3717 and a Razortail 3712, each attacking Muglash | `av:175-181`, `av:210-213`, `av:221-238` | none (R1) | Waves: `seen 3713`, `seen 3717`, `seen 3712` in u+5..u+16, mark w1; three `attack start by 37.. on ` in w1..w1+4, the targets recorded (expected Muglash) | M | D2 | av-vorsha |
| MU7 | wave 2, 10 s after wave 1's fight ends (the evade's Reset sets the timer to 10 s over the 9 s, MU16): a Priestess 3944, a Myrmidon 3711, a Sea Witch 3715 | `av:182-188`, `av:107` | none (R1) | Waves: One kills wave 1 (played), mark k1; `seen 3944`, `seen 3711`, `seen 3715` in k1+7..k1+14, mark w2 | M | D2 | av-vorsha |
| MU8 | Vorsha 12940 10 s after wave 2's fight ends (not at once: the evade's Reset sets the timer to 10 s over the 0 s, MU16), attacking Muglash | `av:189-193`, `av:230-232`, `av:107` | none (R1) | Waves: mark k2 at wave 2's last death; `seen 12940` in k2+6..k2+14; `attack start by 12940 on ` in k2+6..k2+16 | M | D2 | av-vorsha |
| MU9 | Vorsha's fight ends: 10 s later (the evade's Reset, MU16) 8569 and the cheer; 2 s later the walk goes on | `av:194-207`, `av:233-235`, `av:107` | none (R1) | Waves: mark kv at Vorsha's death; 8569 in kv+8..kv+15, mark y8 when heard; his wire move again in y8+1..y8+6 | M | D2 | av-vorsha |
| MU10 | point 25: 8558 and the escort's player (and group) has 6641 complete | `av:155-160` | **never** (R1) | End: 8558 3..9 s after 8569 (2 s, then 8 yd at a walk to point 25), mark h; the quest log's 6641 complete by h+3; `.quest status 6641` "[COMPLETE] - Rewarded: No" | M | D2 | av-vorsha |
| MU11 | point 26: 8564; point 27: 8565; the path's end (29): gone; back at Zoram'gar after 300 s | `av:162-167`, `esc:252-283`, `cre` | none (R1) | End: 8564 in h+1..h+6, 8565 in h+4..h+12; wire `gone 12717` in h+6..h+20 | M | D2 | av-vorsha |
| MU12 | paused at the brazier, the brazier not used: -1780221 after 30 s | `av:244-253` | none (R1) | av-vorsha-lost Wait: One stands by the brazier and does nothing; -1780221 in b+27..b+36 | M | D2 | av-vorsha-lost |
| MU13 | 30 s later: -1780222 and the brazier NO_INTERACT again | `av:254-261` | none (R1) | Wait: -1780222 in b+57..b+66, mark i; `.gobject info 47873` in i+1..i+3: the flags with NO_INTERACT | M | D2 | av-vorsha-lost |
| MU14 | 3 s later: 6641 fails (`JustDied`), he is put home and is gone (`ResetEscort`); back after 300 s with faction 29 and the quest giver flag | `av:263-269`, `esc:168-178`, `esc:332-349`, `esc:180-195`, `av:129-133` | none (R1) | Fail: the quest log's 6641 failed in i+2..i+8, mark f; `.quest status 6641` "[FAILED]"; wire `gone 12717` in i+2..i+8; Back: One hops to Zoram'gar; wire `seen 12717` in f+290..f+330; `.npc info` "Faction: 29." and "npcFlags: 2." | M | D2 | av-vorsha-lost |
| MU15 | a fight while paused: 8412 half the time | `av:118-127` | none (R1, the same random half) | none judged: random; the count of 8412 lines recorded in Waves | E | D2 | av-vorsha (recorded) |
| MU16 | every fight's end is an evade, whose Reset (at once, `esc:197-211`) sets the wave timer back to 10 s and the impatience count to 0 (item 7): wave 2, Vorsha and 8569 each come 10 s after the fight before them | `av:105-116`, `esc:197-211` | R1 re-arms the timer (TIMER_OOC) at the home reach (`JustReachedHome` -> Reset), not at the evade: each gap is longer by the walk home (round 2 i3: +2.5 s, +2.4 s), a rows defect (ROUND-2.md) | Waves: the 10 s gaps of MU7-MU9 | M | D2 | av-vorsha |
| MU17 | at respawn IMMUNE_TO_NPC is set again (the template has it already) | `av:129-133`, `w0510:9610` | the template's flags | none: no change to read | U | = | none |
| MU18 | the 100 yd lost check and his death fail 6641 | `esc:307-327`, `esc:168-178` | none (R1) | none: the same base path is read on Feero (FE13); a third lost card adds 5 min for no new C++ path | E | D6 | none |
| MU19 | the base pull of hostiles onto the escort is dropped by the override (item 5) | `av:215-281` against `esc:351-359` | R1 adds no pull (as the C++) | none: Setup clears the path (1.2) | U | D8 | none |
| MU20 | the naga's and Vorsha's own rows (Lash, flee at 15 %) | `aie` (both modes) | the same once summoned | none judged; recorded if seen | E | D11 | none |

### 1.6 Ruul's escort, "RU" (quest 6482)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RU1 | at the accept: faction 33, he stands, a walk starts (npc flags 0) | `av:391-402`, `esc:513` | none: "Faction: 714.", "npcFlags: 2.", he stands (R1) | Accept: `.npc info` at acc+1 "Faction: 33." and "npcFlags: 0."; his first wire move in acc+3..acc+10 | M | D3 | av-ruul |
| RU2 | the cage opens for 30 s at the accept | `qss` (rows, after the hook, on **both** modes) | the same | recorded: `.gobject info 48166` "GO State: 0" at acc+1; a shot at acc+2 | E | D12 | av-ruul (recorded) |
| RU3 | he walks in bear form (20514 at every Reset, and in the template) | `av:353`, `w0510:9658` | the template's aura | recorded: a shot at acc+5 | E | = | av-ruul (recorded) |
| RU4 | point 13: a Totemic 3922, an Ursa 3921 and a Pathfinder 3926 at (3449, -588), attacking Ruul, gone 60 s out of combat | `av:360-366`, `av:387` | none (R1) | Ambush 1: three new `seen 39..` (3922, 3921, 3926) in acc+45..acc+95 (FALLBACK window), mark a1; three `attack start by 39.. on ` in a1..a1+6, the targets recorded (expected Ruul) | M | D3 | av-ruul |
| RU5 | point 19: three more at (3506, -491) | `av:367-372` | none (R1) | Ambush 2: One kills ambush 1 (played), mark k1; three new `seen 39..` in k1+30..k1+70, mark a2; three `attack start by` in a2..a2+6 | M | D3 | av-ruul |
| RU6 | point 25: the bear form off, 8265, and the escort's player (and group) has 6482 complete | `av:374-380` | **never** (R1) | End: One kills ambush 2, mark k2; 8265 in k2+100..k2+160 (FALLBACK window), mark h; the quest log's 6482 complete by h+3; `.quest status 6482` "[COMPLETE] - Rewarded: No" | M | D3 | av-ruul |
| RU7 | the path's end: gone after the 10 s wait; back at his cage after 300 s | `swp`, `esc:252-283`, `cre` | none (R1) | End: wire `gone 12818` in h+8..h+20 | M | D3 | av-ruul |
| RU8 | while escorting the base pulls a hostile in aggro range onto him (the village's furbolgs) | `esc:351-359` | R1 adds no pull (D8) | none: Setup clears the village by the path (1.2, lesson h) | U | D8 | none |
| RU9 | the lost check and his death fail 6482 | `esc:307-327`, `esc:168-178` | none (R1) | none: the same base path is read on Feero (FE13) | E | D6 | none |
| RU10 | the furbolgs' own rows (flee, casts, Thistlefur Death) | `aie` (both modes) | the same | none judged; recorded if seen | E | D11 | none |

### 1.7 Torek's assault, "TO" (quest 6544)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TO1 | at the accept: 8284; faction 1174 until his respawn; npc flags 0; he runs | `av:530-549`, `esc:513` | none: "Faction: 83.", "npcFlags: 2.", he stands (R1) | Accept: 8284 in acc..acc+3; `.npc info` at acc+1 "Faction: 1174." and "npcFlags: 0."; his first wire move in acc+2..acc+9 | M | D4 | av-torek |
| TO2 | every raider within 40 yd gets faction 1174 until its respawn | `av:539-542` | none (R1) | Accept: `.npc info` on the nearest raider at acc+2 "Faction: 1174." | M | D4 | av-torek |
| TO3 | point 1: 8278; point 8: 8282 | `av:472-477` | none (R1) | Path: 8278 in acc+5..acc+15; 8282 in acc+15..acc+35 (FALLBACK windows) | M | D4 | av-torek |
| TO4 | in a fight: Rend 11977 every 20 s, Thunderclap 8078 every 30 s, melee | `av:505-522` | R1: a spell list (ticks of 1.25-1.35 s) | recorded: the wire `spell 11977 by 12858` and `spell 8078 by 12858` lines in Outpost (the cast form a lab point) | E | D4 | av-torek (recorded) |
| TO5 | point 19: Duriel 12860, a Sentinel 12896 and a Warrior 12897 at the gate, attacking Torek, gone 25 s out of combat | `av:478-483`, `av:502` | none (R1) | Gate: `seen 12860` in acc+30..acc+150 (FALLBACK window), mark g; a new `seen 12896` and `seen 12897` in g-1..g+3; `attack start by 12860 on ` in g..g+6 | M | D4 | av-torek |
| TO6 | point 20: 8280 and the escort's player (and group) has 6544 complete | `av:484-487` | **never** (R1) | Gate: Orko kills the three (played), mark k; 8280 in k..k+15, mark h; the quest log's 6544 complete by h+3; `.quest status 6544` "[COMPLETE] - Rewarded: No" | M | D4 | av-torek |
| TO7 | point 21: 8281, a 60 s stay; point 22: the path's end, gone; back after 300 s | `av:488-497`, `swp`, `esc:252-283` | none (R1) | End: 8281 in h+1..h+6; wire `gone 12858` in h+60..h+75 | M | D4 | av-torek |
| TO8 | the raiders never follow; at point 22 and at his death the 40 yd search finds none (they stand 217 yd back) and they keep 1174 until their respawn (item 1) | `av:534`, `av:451-461`, `av:491-497` | R1 the same (the C++ is the reference) | recorded: `.npc info` on a raider after `gone 12858` (faction, place); not judged (a module defect, 8.2) | E | = | av-torek (recorded) |
| TO9 | the outpost's static defenders fight Torek and Orko on the way | `cre`, `aie` (both modes) | the same | recorded: the `attack start by 1289. on ` lines and their targets | E | D11 | av-torek (recorded) |
| TO10 | his death fails 6544 and removes the raiders within 40 yd | `av:451-461`, `esc:168-178` | none (R1) | none: Orko keeps him alive; a death would be a GM shortcut | U | D4 | none |
| TO11 | the base pull of hostiles onto the escort is dropped by the override (item 5) | `av:505-522` against `esc:351-359` | R1 adds no pull | none: the defenders aggro by their own sight anyway | U | D8 | none |
| TO12 | the lost check fails 6544 | `esc:307-327` | none (R1) | none: the same base path is read on Feero (FE13); Torek outruns a player by 1 yd/s and stays within 40 yd of Orko | E | D6 | none |

### 1.8 The Foulweald event, "FW" (quest 6621)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| FW1 | Karang's Banner (16972, from the accept) used at the mound: the banner 178205 is planted and event 6721 is sent with the mound as the target | `spl:16393`, `se:1586-1600`, `sev`, `av:1046-1054` | the same spell; the event runs `evs` instead (no script returns true) | Use: One uses the item by the mound (played, `UseItemByName`), mark u; `.gobject near 15` in u+1..u+3 lists 178205 (the reply's form a lab point) | M | = | av-foulweald |
| FW2 | two Enraged Foulwealds 12921 at spots 0 and 1, sent to the mound, gone 120 s out of combat | `av:795-823` | **instead**: Foulweald Warrior 3743 and Ursa 3749 at u+5 (`evs`), then more every 20-30 s (R2) | Use: two `seen 12921` in u..u+3; `.npc aiinfo` on the first (W2) | M | D5 | av-foulweald |
| FW3 | each has Corrupted Strength 6821 | `av:938`; `aie` 1292101 | none on rows (no 12921) | none judged; a shot | E | D5 | none |
| FW4 | out of combat each walks to the banner and channels 20786 at it, with the emote 8398, every 10 s | `av:970-1019` | none (R2) | Banner: Orko stands off (no swing) until the first 8398 in u+5..u+40, mark e; `start 20786 by 12921` in e-1..e+2 (the cast form a lab point) | M | D5 | av-foulweald |
| FW5 | a 12921 killed in the first 170 s is replaced at a random spot of four | `av:837-862` | none (R2) | Banner: Orko kills one (played), mark d; a new `seen 12921` in d..d+3 | M | D5 | av-foulweald |
| FW6 | a channel tick (20783) on a Foulweald within 3 yd of the mound ends the event: the banner removed, no Murgut (item 4) | `av:1021-1031`, `av:825-835` | none (R2 per DECISIONS 2) | none: whether a channel ever lands within 3 yd depends on where the banner stands; a lab point (7.4) | U | D5 | none |
| FW7 | at 180 s Chief Murgut 12918 at spot 3, sent to the mound, gone 300 s out of combat | `av:880-897` | Murgut at 180 s at (2208.93, -1567.59), a 180 s despawn (`evs`) | Murgut: `seen 12918` in u+175..u+190 (both modes; the spot recorded), mark m | M | D5 | av-foulweald |
| FW8 | with it the banner aura 178207 at the banner for 120 s | `av:890-895`, `got` | none (R2) | Murgut: `.gobject near 15` from the banner in m+1..m+4 lists 178207 | M | D5 | av-foulweald |
| FW9 | Murgut's death: the basket 178227 (20818) and 8351 | `aie` 1291802 (both modes) | the same | Murgut: Orko kills him (played), mark km; 8351 in km..km+3; `.gobject near 10` lists 178227 in km+1..km+4 | M | = | av-foulweald |
| FW10 | the basket holds Murgut's Totem 16976 (100 %): 6621 complete | `gl` (both modes), `w0507:3820` | the same | Loot: One opens the basket (played), mark lt; `.quest status 6621` "[COMPLETE] - Rewarded: No" at lt+3; the bag scan's count of 16976 is 1 | M | = | av-foulweald |
| FW11 | at 480 s the event ends: the banner removed, a new use allowed | `av:908-911`, `av:825-835` | no end: the banner lasts its own duration (R2) | End: `.gobject near 15` from the banner spot in u+478..u+490 without 178205 | M | D5 | av-foulweald |
| FW12 | a second use during the event: refused, but a second banner stands (item 6) | `av:797-798`, `spl:16393` | the rows run a second wave set | none: a second item use needs a second item (max 1) | U | = | none |
| FW13 | Murgut's aggro line 8350 | `aie` 1291801 (both modes) | the same | recorded: 8350 in Murgut's window | E | D11 | av-foulweald (recorded) |
| FW14 | 12921's own EventAI 1292102 (hit by 20746: channel, 8398) | inert: the script AI comes first (`sel:44-46`) | inert: nothing summons 12921 | none: no world runs it | U | = | none |

### 1.9 The quests, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | the chains 973 -> 976 and 216 -> 6621; 6641, 6482 and 6544 stand alone | `w0516`, `rel` | the same | none judged: the Setups take them by `quests_rewarded` | E | = | none |
| Q2 | 976, 6482, 6544 and 6641 are event quests (`SpecialFlags` 2): only a script completes them | `w0507` | the same | none: base data; FE10, MU10, RU6 and TO6 show the scripts completing them | E | = | none |
| Q3 | the enders stand far from the escorts' ends (Delgren 1090 yd, the Runner 300 yd, Yama and Ertog in Splintertree); Karang ends 6621 | `rel` | the same | none: the turn-ins are the base's quest relations, not the module; the cards end at the credit | E | = | none |

### 1.10 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | Feero's escort | the accept, the run, three ambushes and their lines, the credit, the end, the fail | nothing: 976 can never be completed | **rows wrong** (R1) | FE1-FE8, FE10-FE13 |
| D2 | Muglash's escort and the brazier | the walk, the brazier, two waves and Vorsha, the credit, the end, the impatience fail | nothing; the brazier can never be used | **rows wrong** (R1) | MU1-MU4, MU6-MU14 |
| D3 | Ruul's escort | faction 33, the walk, two ambushes, the credit, the end | the cage opens; he stands | **rows wrong** (R1) | RU1, RU4-RU7 |
| D4 | Torek's assault | 1174 on him and the raiders, the run, the lines, the gate, the credit, the end | nothing | **rows wrong** (R1) | TO1-TO3, TO5-TO7 |
| D5 | the Foulweald event | two Enraged Foulwealds, replaced while phase 1 lasts, the fight for the banner, Murgut at spot 3, the aura, the end at 480 s | ordinary Foulweald waves every 20-30 s for 155 s, Murgut at another spot, no aura, no end | **rows wrong** (R2) | FW2, FW4, FW5, FW7, FW8, FW11 |
| D6 | the lost check's shape | every 5 s, out of combat only, the group's online members | a map event's failure condition on the starter alone | **open** (DECISIONS 6) | FE13 |
| D7 | the assist breadth (CAN_ASSIST) | any player's fight within 40 yd | R1 assists the escort's player only | **open** (DECISIONS 7) | FE14 (recorded) |
| D8 | the base pull of hostiles onto Feero and Ruul (dropped by Muglash's and Torek's overrides) | `esc:351-359` | no row pulls a hostile onto another unit | **open** (DECISIONS 7) | none (MU19, RU8, TO11 U) |
| D9 | the module unloaded at run time | units already spawned keep the C++ AI | the rows from the next accept / event / respawn | **equal on both** by design | W3 |
| D10 | the rows on a C++ world | the module's AIs and hooks | the rows inert or never started (1.11) | **equal on both** by design | 1.11 |
| D11 | the summons' and defenders' own rows | `aie` | the same rows | **equal on both** | FE15, MU20, RU10, TO9, FW13 |
| D12 | Ruul's cage | `qss` runs after the hook | the same | **equal on both** | RU2 |

### 1.11 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1 / R2) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 4484, 12717, 12818, 12858 ('' today, 'EventAI' after R1) | no | the script's `GetAI` comes first (`sel:44-46`); `.npc aiinfo` prints the class |
| R1's `creature_ai_events` and `creature_movement_template` for the four escorts | no | no `CreatureEventAI` is made for them; the C++ escorts walk `script_waypoint` |
| `quest_start_scripts` 6482 (the cage) | **yes, as intended** | the accept runs the C++ hook and then the `StartScript` whatever the hook returned; the C++ never opens the cage itself, so the row is the cage's only opener on both modes (D12) |
| R1's `StartScript` 976, 6544, 6641 and its steps after the cage in 6482 | **yes, unless gated** | the same order; R1's first step after the cage ends the script on the shared 230121 ("the C++ runs": SCRIPT_LOADED on the giver), as the Loch Modan and Swamp of Sorrows packages |
| R1's EventAI on the summons (the naga, the furbolgs, the Dark Strand, the defenders) | **yes, unless gated** | those entries have `EventAI` on every world; each R1 event runs only under its escort's MAP_EVENT_ACTIVE, which only R1's gated start scripts begin |
| `event_scripts` 6721 (today's waves; R2's event) | no | `sm:5116-5135`: the C++ `ProcessEvent` returns true (`av:1053`), so the rows are skipped; no gate needed |
| 12921's EventAI 1292101 / 1292102 | no | the script AI comes first (12921 has `script_name`) |
| Murgut's EventAI 1291801 / 1291802 | **yes, as intended** | Murgut has no script; his rows drop the totem on both modes (FW9) |
| R1's brazier rows (the use script) | **gated** | the C++ `GOHello` returns false and the default use goes on, so a rows use script would run too; R1's script ends on 230121 first |

Verdict: nothing doubles once R1 carries the gates; R2 needs none.

## 2. Existing cards (read)

- The flat cards in `tortoise-restoration-tool/Claude outputs/karty/test/*.toml`, grepped for Ashenvale, Astranaar, Splintertree,
  Zoram, Raynewood, Forest Song, Silverwing, Warsong Lumber, Mystral, Maestra, Fallen Sky, the NPC names (Muglash, Ruul, Torek,
  Feero, Foulweald, Murgut, Vorsha, Karang) and the ids (12717, 12818, 12858, 4484, 12921, 976, 6641, 6482, 6544, 6621): 17 files
  hit (a17*, b294p7, b294pc7, b308*, b92), **every hit a false one**: "Kruul" (Upper Karazhan) matches "ruul", and "976" is part
  of a coordinate or an id elsewhere. None touches Ashenvale.
- `test-cases/**` on tc/cards-new-way: no card, SHEET or generator names Ashenvale, its NPCs or its quests.
- Verdict: **no old card to keep, rewrite or delete**; no overlap with another zone's green card.

## 3. Gap classes (every E and U line)

- **Base data, not the module** (Q1-Q3): the chains, the event flags, the turn-ins. The Setups take the chains by `quests_rewarded`;
  the credits show the event flag at work.
- **The same rows on both modes** (FE15, MU20, RU10, TO9, FW13, D11): the summons' and defenders' own EventAI; recorded when seen.
- **Recorded, not judged** (FE14, MU15, RU2, RU3, TO4, TO8): the assist, a random line, the cage, the bear form, Torek's spells (the
  wire's cast form unproven), the raiders left behind (a module defect).
- **Base paths read once** (MU18, RU9, TO12): the lost check is the same `esc:307-327` for every escort; it is read on Feero
  (FE13, a 10 s respawn) and through Muglash's own impatience fail (MU12-MU14).
- **Cannot be played without a shortcut** (FE17, TO10): an escort's death needs a GM kill or a deliberate wipe.
- **Branches no solo run meets** (FE9, FE16, MU5, MU17, FW6, FW12, FW14, W3): the summons never switch, never idle 20 s;
  the brazier's flag forbids the early use; a second banner needs a second item; the 3 yd end is a lab question.
- **Dropped by Setup** (MU19, RU8, TO11): the base pull is a C++ path only when hostiles stand by the path; Setup clears them
  (Feero has none; Torek's are the content).

## 4. Party

- **One alone** for the Feero cards, **Orko alone** for the other five (`party = ["One"]` or `["Orko"]`, `group = false`, no
  `companion`). trt refuses a second Horde character, and no Horde card needs one: Orko (level 60) kills every summon in one or two
  swings.
- `.god on` in each Setup (god mode is on in every card).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature`, `.go xyz` (the hops and the marked FALLBACKs),
  `.aoedamage` (the Setup clears of 1.2), `.npc aiinfo`, `.npc info`, `.gobject info`, `.gobject near`, `.quest status`, `.gps`. The
  accepts, the follows, the fights, the clicks, the item use, the loot and the run away are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction | For One (Alliance) | For Orko (Horde) |
|---|---|---|---|---|
| Feero 4484, Delgren 3663 | 976's giver, escort and ender | 123 (Alliance) | friendly; gives 976 (`RequiredRaces` 589) | hostile; no quest |
| Muglash 12717, Karang 12757, the Runner 12863, the Splintertree Guards | 6641's and 6621's givers and enders, Zoram'gar | 29 / 85 (Horde) | hostile; guards attack | friendly; give 6641 and 6621 (434) |
| Ruul 12818, Yama 12837 | 6482's giver and ender | 714, 104 | not a giver (434) | friendly; gives 6482 |
| Torek 12858, the raiders, Ertog 12877 | 6544's giver, escort and ender | 83 / 29 | hostile | friendly; gives 6544 |
| the outpost's defenders 12860, 12896, 12897 | Torek's foes | 124 (Silverwing) | friendly | hostile |
| the naga, furbolgs, Dark Strand, Forsaken, Foulwealds | the ambushes and the event | 74 / 82 / 16 | hostile | hostile |

Lead faction by content, per card: **One** (Alliance) for av-feero and av-feero-lost: 976 is Alliance only and Feero and Delgren
are Maestra's Post's (an Alliance camp); Pali would do the same. **Orko** (Horde) alone for av-vorsha, av-vorsha-lost, av-ruul,
av-torek and av-foulweald: the quests are Horde only, the givers stand in Zoram'gar and by Splintertree, and One would be attacked
by Zoram'gar's guards and could take none of them.

## 5. Card plan (7 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| av-feero-lost | `Supplies-to-Auberdine` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Back | W2, FE1-FE3, FE13 | about 2 min |
| av-feero | `Supplies-to-Auberdine` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Ambush 1; Ambush 2; Final; End | W2, FE1-FE8, FE10-FE12 (FE14 recorded) | about 5 min |
| av-vorsha-lost | `Vorsha-the-Lasher` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Brazier; Wait; Fail; Back | W2, MU1-MU3, MU12-MU14 | about 9 min (5 of them his respawn) |
| av-vorsha | `Vorsha-the-Lasher` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Brazier; Waves; End | W2, MU1-MU4, MU6-MU11 (MU15 recorded) | about 4 min |
| av-ruul | `Freedom-to-Ruul` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Ambush 1; Ambush 2; End | W2, RU1, RU4-RU7 (RU2, RU3 recorded) | about 5 min |
| av-torek | `Toreks-Assault` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Path; Gate; End | W2, TO1-TO3, TO5-TO7 (TO4, TO8, TO9 recorded) | about 3 min |
| av-foulweald | `King-of-the-Foulweald` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Use; Banner; Murgut; Loot; End | W2, FW1, FW2, FW4, FW5, FW7-FW11 (FW13 recorded) | about 9 min (the event's 480 s) |

One card per subject for both modes: no `-cpp` twin. Each card tells the modes apart by W2 in Setup (`.npc aiinfo` with the escort
selected; av-foulweald reads it on the first Enraged Foulweald after the use, and on a rows world, where none comes, records the
absence). The checks the rows do not meet today carry a per-world `expect_fail` on i3 / w1 naming R1 (the escorts) or R2 (the
Foulweald), lifted when the package is applied and its run is green. No check reads a module defect of 8.2: those are recorded, not
expect-failed.

Expected:
- av-feero-lost, av-feero: green on C++. **Red on rows** today at Accept (FE1 no 1292; FE2 "Faction: 123." / "npcFlags: 2."; FE3
  no move), expect-failed on i3 / w1 by R1; every later step "nelze posoudit" by its premise (Feero moving). Green after R1.
- av-vorsha-lost, av-vorsha: green on C++. **Red on rows** at Accept (MU1, MU2), expect-failed by R1; the later steps "nelze
  posoudit" by their premise. Green after R1.
- av-ruul: green on C++. **Red on rows** at Accept (RU1), expect-failed by R1 (the cage, recorded, opens on both); the later steps
  "nelze posoudit". Green after R1.
- av-torek: green on C++. **Red on rows** at Accept (TO1, TO2), expect-failed by R1. Green after R1.
- av-foulweald: green on C++. **On rows** today: FW1 green (the spell is the same); FW2, FW4, FW5, FW8, FW11 red, expect-failed by
  R2; FW7 green at the window (Murgut comes at 180 s on both; his spot recorded); FW9 and FW10 green (the same rows). Green after
  R2.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 1 is per world, so the runs share
nothing. **Within one world:** av-feero-lost first, then av-feero (Feero is back 10 s after the fail and the failed 976 is dropped in
av-feero-lost's cleanup); av-vorsha-lost first (it ends with Muglash read back after 300 s), then av-vorsha; av-ruul, av-torek and
av-foulweald share nothing with the others and may run in parallel with them on one world (different NPCs, 300-1500 yd apart; the
Karang accept stands 10 yd from Muglash, so av-foulweald's Setup must not run while an av-vorsha card is in its Accept step).
**No cut into sub-cards:** an escort cannot start at a later point, and the Foulweald event is one 480 s timeline; the two lost
paths are cut out into their own cards.

### 5.1 Card spec

Build them with a generator `test-cases/Ashenvale/av_cards.py` that copies the helpers of `test-cases/Loch-Modan/lm_cards.py` as they
stand (`E` / `F` / `FERR`, the `.npc aiinfo` read waited for, `trtwatch` for the monster-say record, `trtaccept`, the quest log
read, the follow, the marks and the clock `until`s, the floor table `av_floor.tsv` through `test-cases/_common/floor.py`), the
`gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait) and the
`door_check` form (`.gobject info <guid>`, "GO State: N") of `bs_cards.py` / `brd_cards.py`.

Each card's `[card]`:
- `dungeon = "Ashenvale"`, `family = "av"`, `suites = ["Ashenvale"]`, `covers = ["modules/mod-zone-ashenvale/"]`;
- `depends` = `core:modules/mod-zone-ashenvale/`, the rows update `rows:<stamp of av-rows>` (once R1 / R2 have their dated
  update), and `trt:crates/trt/`;
- `[setup]`: av-feero and av-feero-lost `quests_rewarded = [973]`, `quests_absent = [976]`; av-foulweald `quests_rewarded = [216]`,
  `quests_absent = [6621]`; av-vorsha and av-vorsha-lost `quests_absent = [6641]`; av-ruul `quests_absent = [6482]`; av-torek
  `quests_absent = [6544]`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 or R2
  on i3 / w1) and the lead faction line (`Lead faction: One (Alliance): 976 is Alliance only, Feero and Delgren are Maestra's
  Post's` / `Lead faction: Orko (Horde): <quest> is Horde only, the giver stands in <camp>`);
- `trash` per card: av-feero "none" (no hostile by the path); av-vorsha and av-vorsha-lost, av-ruul and av-foulweald "cleared in
  Setup" with the spots (1.2); av-torek "none: the defenders are the content".

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps (the lessons of the Loch Modan and Thunder Bluff reviews and of the brief):
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`; the AoE clears first where 1.2 lists hostiles (`.go xyz`
  to each clear spot, `.aoedamage 5000 25`, wait 2 s; the spots below), then one `.go creature` to the giver, wait 8 s;
  `TargetByName` (a frame late, then re-read); premises: the unit alive, within 10 yd, not in combat; `.npc info` and `.npc
  aiinfo` (W2); `ClearTarget()`; `.gm off`, then **2 s before any `seen` / `gone` check**: under `.gm on` the server sends a GM
  even unspawned objects (`GameObject.cpp:1278-1284`) and units a player is not sent; after `.gm off` they leave the client only at
  the next visibility pass.
- **Server-side quest premises by `.quest status <id>`** with the lead selected (`TargetUnit('player')`): "Quest ID: N -
  [COMPLETE]", "[INCOMPLETE]" or "[FAILED]" (`cmd:4276`); never `.quest complete` as a premise (it leaves spell-cast counters at 0,
  so the client's isComplete stays nil). The quest log read is the player's view beside it.
- **benilla is the client**: the gossip, objective and speaker texts it shows are assumptions until a first run records them;
  every quote of a text says "benilla, unverified" until then (lab point 7.6).
- **A chat forbid needs a chat line in its window**: every step with a chat forbid (no 1294 before the assassins die, no 8569
  before Vorsha dies, no "976 failed" while following) ends with `gps_probe` before its end mark, and every window closes on the
  step's end mark.
- **No `wait_for` on a line one mode may never produce**: every escort line and every Enraged Foulweald line never comes on a rows
  world today, so their steps use clock windows from the act's mark (FALLBACK windows, widened from the first C++ run) and the later
  steps fall to "nelze posoudit" by their premise. `wait_for` only on GM read replies (`.npc aiinfo`, `.quest status`).
- **Spots and walk legs on open ground**: a level 60 pulls a hostile from about 23 yd, and a spawn near a walk leg's end pulls
  within 5 yd; every `.go` / walk spot of 5.1 stands at least 25 yd from a hostile spawn that Setup did not clear, off branches and
  tent flaps. A Charge-like spell (8-25 yd) needs line of sight: no spot behind a tree from a Silverwing Warrior.
- **Rows timing**: a rows spell-list tick is 1.25-1.35 s; any window on a rows-cast spell (Torek's Rend / Thunderclap after R1) is
  at least 2 s wide.
- **Keep the escort's path clear** (an escort is gated on having no target and stalls while anything fights it): the Setup clears of
  1.2, the lead follows within 15 yd and attacks only what attacks the escort or him.
- **The swing gate**: the fight loop starts a swing only when none runs (`IsCurrentAction` / the swing state read), after reaching
  melee range and facing; never `AttackTarget()` every few seconds (it toggles the swing off). A melee hold (`{ melee = true }`)
  before a fight's long wait.
- **Item and object cooldowns**: Karang's Banner is single (max 1) and its spell's cooldown unread (lab point 7.4); the brazier is
  used once per card. No repeated use within 120 s of the last.
- **Played where a player can**: the accepts by the dialogs (`trtaccept`), the follows by `FollowUnit`, the fights by `AssistUnit` +
  the swing gate, the click by `InteractUnit` on the brazier (the object click form of `test-cases/Stormwind-Vaults`), the item by
  `UseItemByName`, the loot by the basket's click, the run away by trt walk.
- **Every window hangs on a mark set by the act and ends inside its step.**

Per card:
- **av-feero-lost** (Feero 32783). Lead faction: One (Alliance), because 976 is Alliance only and Feero and Delgren are Maestra's
  Post's.
  - Setup: `.gm on`, `.god on`, `.go creature 32783`, wait 8 s; `TargetByName('Feero Ironhand')`; premises: alive, within 10 yd,
    not in combat; `.npc info` "Faction: 123." and "npcFlags: 2."; `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, 2 s.
  - Accept: `trtwatch()` armed; One opens Feero's dialog and accepts 976 (`trtaccept`), mark acc. Checks: 1292 in acc..acc+3
    (FE1); `.npc info` at acc+1 with him selected "Faction: 10." and "npcFlags: 0." (FE2); his first wire move in acc+1..acc+6 (FE3;
    the premise of the later steps).
  - Away (premise: Feero moving): at acc+3 One runs (trt walk) south-west, away from his path, to a spot 150 yd from Maestra's Post
    (candidate 3060.0 90.0, open ground; lab point 7.1; `.go xyz` to it as the FALLBACK, recorded), mark l at arrival. Checks: the
    quest log's 976 failed in l..l+15, mark f; `.quest status 976` "[FAILED]" at f+1 (FE13). Forbid 1372 for the step;
    `gps_probe` before the step's end.
  - Back: One walks back (trt walk; `.go creature 32431` Delgren as the FALLBACK). Checks: wire `seen 4484` in f+5..f+40 at his
    spawn (FE13: gone at the fail, back after 10 s); `.npc info` with him selected "Faction: 123." and "npcFlags: 2." (FE13).
    Cleanup (not judged): One abandons the failed 976 (`AbandonQuest`, the quest log), so av-feero can take it.
- **av-feero** (Feero 32783). Lead faction: One (Alliance), the same reason.
  - Setup: as av-feero-lost's.
  - Accept: as av-feero-lost's (FE1-FE3, mark acc).
  - Ambush 1: `FollowUnit('Feero Ironhand')` (One runs as fast as he does). Checks: 1372 in acc+45..acc+90 (FALLBACK window), mark
    a1 (FE4); four wire `seen 3879` in a1-1..a1+3; four `attack start by 3879 on ` in a1..a1+6, the targets recorded (FE4). One
    fights (the swing gate) until no Dark Strand Assassin is left, mark k1 at the last death. Checks: 1294 in k1..k1+3 (FE5); any
    `attack start by 4484 on ` recorded (FE14). Forbid 1294 in a1..k1-1; `gps_probe` at k1.
  - Ambush 2: follow again. Checks: 1373 in k1+20..k1+75, mark a2 (FE6); three `seen 3893` in a2-1..a2+3; 1309 said by a Forsaken
    Scout in a2..a2+3 (FE6, premise FE5). One kills the three, mark k2. Checks: 1310 in k2..k2+3 (FE7).
  - Final: follow again. Checks: 1374 in k2+80..k2+150, mark a3 (FE8); `seen 3899`, `seen 3898`, `seen 3900` in a3-1..a3+3; 1313
    said by Balizar in a3..a3+3 (FE8); 1499 recorded if seen (FE9). One kills the three, mark k3. Checks: 1315 in k3..k3+3 (FE11);
    the quest log's 976 complete by k3+15 and `.quest status 976` "[COMPLETE] - Rewarded: No" (FE10), mark c.
  - End: One stands. Checks: wire `gone 4484` in c+5..c+60 (FE12); a shot at c+1. No turn-in (Q3).
- **av-vorsha-lost** (Muglash 33115, the brazier 47873). Lead faction: Orko (Horde): 6641 is Horde only, Muglash stands in Zoram'gar.
  - Setup: `.gm on`, `.god on`; clears: `.go xyz` to about (3417, 1088) (the path's point 5 area) and to about (3510, 1100) (points
    14-15), `.aoedamage 5000 25` at each (lab point 7.2 sets the spots); `.go creature 33115`, wait 8 s;
    `TargetByName('Muglash')`; premises: alive, within 10 yd, not in combat; `.npc info` "Faction: 29.", "npcFlags: 2."; `.npc
    aiinfo` (W2); `.gobject info 47873` "GO State: 1" (premise: the brazier lit); `ClearTarget()`; `.gm off`, 2 s.
  - Accept: `trtwatch()` armed; Orko accepts 6641 (`trtaccept`), mark acc. Checks: 8566 in acc..acc+3; `.npc info` at acc+1
    "Faction: 33." and "npcFlags: 0."; his first wire move in acc+1..acc+6 (MU1); 8555 in acc+1..acc+8 (MU2).
  - Brazier: `FollowUnit('Muglash')`. Checks: 8556 in acc+110..acc+170 (FALLBACK window), mark b (MU3); `.gobject info 47873` in
    b+1..b+3, the flags without NO_INTERACT (MU3). Forbid "6641 failed" for the step; `gps_probe` before b.
  - Wait: Orko stands 5 yd from the brazier and does nothing. Checks: -1780221 in b+27..b+36 (MU12); -1780222 in b+57..b+66, mark i
    (MU13); `.gobject info 47873` in i+1..i+3 with NO_INTERACT (MU13). Forbid a `seen 3713` for the step (no wave without the
    brazier); `gps_probe` at i+4.
  - Fail: Checks: the quest log's 6641 failed in i+2..i+8, mark f; `.quest status 6641` "[FAILED]"; wire `gone 12717` in i+2..i+8
    (MU14).
  - Back: `.gm on`, `.go creature 34184` (Karang, 10 yd from Muglash's spawn), `.gm off`, 2 s; Orko waits. Checks: wire `seen
    12717` in f+290..f+330; `.npc info` with him selected "Faction: 29." and "npcFlags: 2." (MU14). Cleanup (not judged): Orko
    abandons the failed 6641.
- **av-vorsha** (Muglash 33115, the brazier 47873). Lead faction: Orko (Horde), the same reason.
  - Setup, Accept, Brazier: as av-vorsha-lost's (MU1-MU3, marks acc, b).
  - Brazier (go on): at b+3 Orko clicks the brazier (played; within 5 yd), mark u. Checks: 8410 in u..u+3 (MU4); `.gobject info
    47873` "GO State: 0" in u+1..u+3 (MU4).
  - Waves: Orko stays within 5 yd of Muglash. Checks: `seen 3713`, `seen 3717`, `seen 3712` in u+5..u+16, mark w1; three `attack
    start by 371. on ` in w1..w1+4, the targets recorded (MU6). Orko fights (`AssistUnit('Muglash')`, the swing gate) until wave 1
    is dead, mark k1. Checks: `seen 3944`, `seen 3711`, `seen 3715` in k1+7..k1+14 (MU7). Orko kills wave 2, mark k2, and
    defends Muglash until Vorsha attacks him. Checks: `seen 12940` in k2+6..k2+14 and `attack start by 12940 on ` in k2+6..k2+16
    (MU8; every gap is 10 s from the fight's end, MU16). Orko kills Vorsha, mark kv, and follows until 8569 is heard, mark y8.
    Checks: 8569 in kv+8..kv+15 and his wire move again in y8+1..y8+6 (MU9); the 8412 count recorded (MU15). Forbid 8569 before kv-1.
  - End: follow. Checks: 8558 3..9 s after 8569, mark h; the quest log's 6641 complete by h+3 and `.quest status 6641` "[COMPLETE] -
    Rewarded: No" (MU10); 8564 in h+1..h+6, 8565 in h+4..h+12, wire `gone 12717` in h+6..h+20 (MU11). No turn-in (Q3).
- **av-ruul** (Ruul 32333, the cage 48166). Lead faction: Orko (Horde): 6482 is Horde only, Ruul is a Tauren of the Splintertree
  camp's kin.
  - Setup: `.gm on`, `.god on`; clears at the village by the path (lab point 7.2 sets the spots): about (3360, -680) (not within 10
    yd of Ruul's cage: `.aoedamage` would reach Ruul only if he were a valid AoE target; IMMUNE_TO_PLAYER keeps him out, lab point
    7.3), the first ambush spot (3449, -588), the leg of points 14-17, the second ambush spot (3506, -491) and the path's end (3233,
    -518, the bear 3809); `.aoedamage 5000 25` at each; then `.go creature 32333`, wait 8 s; `TargetByName('Ruul Snowhoof')`;
    premises; `.npc info` "Faction: 714.", "npcFlags: 2."; `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, 2 s. The clears'
    respawns are 300 s: Setup to the end runs within about 250 s (lab point 7.2).
  - Accept: `trtwatch()` armed; Orko accepts 6482 (`trtaccept`), mark acc. Checks: `.npc info` at acc+1 "Faction: 33." and
    "npcFlags: 0."; his first wire move in acc+3..acc+10 (RU1); `.gobject info 48166` "GO State: 0" at acc+1 and a shot at acc+5
    recorded (RU2, RU3).
  - Ambush 1: `FollowUnit('Ruul Snowhoof')`. Checks: three new `seen` of 3922, 3921, 3926 in acc+45..acc+95 (FALLBACK window), mark
    a1; three `attack start by 392. on ` in a1..a1+6, the targets recorded (RU4). Orko kills the three, mark k1.
  - Ambush 2: follow. Checks: three new `seen` in k1+30..k1+70, mark a2; three `attack start by` in a2..a2+6 (RU5). Orko kills them,
    mark k2.
  - End: follow. Checks: 8265 in k2+100..k2+160 (FALLBACK window), mark h; the quest log's 6482 complete by h+3 and `.quest status
    6482` "[COMPLETE] - Rewarded: No" (RU6); wire `gone 12818` in h+8..h+20 (RU7). No turn-in (Q3).
- **av-torek** (Torek 32373, the raiders 32378-32380). Lead faction: Orko (Horde): 6544 is Horde only, Torek's camp is
  Splintertree's.
  - Setup: `.gm on`, `.god on`, `.go creature 32373`, wait 8 s; `TargetByName('Torek')`; premises; `.npc info` "Faction: 83.",
    "npcFlags: 2."; `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, 2 s. No clear: the outpost's defenders are the assault.
  - Accept: `trtwatch()` armed; Orko accepts 6544, mark acc. Checks: 8284 in acc..acc+3; `.npc info` at acc+1 "Faction: 1174." and
    "npcFlags: 0."; his first wire move in acc+2..acc+9 (TO1); `TargetByName('Splintertree Raider')`, `.npc info` at acc+2
    "Faction: 1174." (TO2).
  - Path: `FollowUnit('Torek')` (he outruns Orko by about 1 yd/s; 272 yd keep Orko within 40 yd). Checks: 8278 in acc+5..acc+15;
    8282 in acc+15..acc+35 (TO3). Orko selects whatever attacks Torek but starts no swing (a follow of a hostile is refused, so a
    swing would be out of reach); a defence of 8 s ends by a FALLBACK `.aoedamage 5000 30` (TO9 recorded; TO4's spell lines recorded).
  - Gate: Checks: `seen 12860` in acc+30..acc+200 (FALLBACK window), mark g; a new `seen 12896` and `seen 12897` in g-1..g+3;
    `attack start by 12860 on ` in g..g+6 (TO5). Orko kills the three, mark k. Checks: 8280 in k..k+15, mark h; the quest log's 6544
    complete by h+3 and `.quest status 6544` "[COMPLETE] - Rewarded: No" (TO6).
  - End: Orko stands by Torek (no swing). Checks: 8281 in h+1..h+6; wire `gone 12858` in h+60..h+75 (TO7). Then recorded:
    `.gm on`, `.go creature 32378`, `.npc info` on a raider (faction, alive, place; TO8).
- **av-foulweald** (Karang 34184, the mound 99996). Lead faction: Orko (Horde): 6621 is Horde only, Karang stands in Zoram'gar.
  - Setup: `.gm on`, `.god on`, `.go creature 34184`, wait 8 s; `.gm off`, 2 s; Orko opens Karang's dialog and accepts 6621
    (`trtaccept`); the quest log holds 6621 and the bag holds 16972 (premises). `.gm on`; the clear: `.go xyz` to about (2250, -1530)
    (Oakpaw and the Foulweald Warrior, 1.2), `.aoedamage 5000 25`; `.go xyz` to a spot 6 yd from the mound on open ground (candidate
    2238.0 -1548.0, z from `av_floor.tsv`; within the focus's 7 yd radius; lab point 7.4); wait 8 s; `.gm off`, 2 s.
  - Use: `trtwatch()` armed; Orko uses Karang's Banner (`UseItemByName`), mark u. Checks: `.gobject near 15` in u+1..u+3 lists
    178205 (FW1); two `seen 12921` in u..u+3 (FW2); `TargetByName('Enraged Foulweald')`, `.npc aiinfo` (W2; on rows recorded as no
    target), `ClearTarget()`.
  - Banner: Orko stands by the banner with no swing. Checks: the first 8398 in u+5..u+40, mark e; `start 20786 by 12921` in
    e-1..e+2 (FW4). Then Orko kills one Foulweald (the swing gate), mark d. Checks: a new `seen 12921` in d..d+3 (FW5). Orko then
    kills every 12921 that comes until u+170 (each a FW5 replacement, recorded) and stops fighting by u+172 (a melee hold).
  - Murgut: Checks: `seen 12918` in u+175..u+190, mark m (FW7; the spot recorded); `.gobject near 15` in m+1..m+4 lists 178207
    (FW8); 8350 recorded (FW13). Orko kills Murgut (the swing gate), mark km. Checks: 8351 in km..km+3; `.gobject near 10` lists
    178227 in km+1..km+4 (FW9).
  - Loot: Orko walks to the basket and opens it (played) with 1.12's auto-loot on (benilla's LootSlot only confirms a
    bind-on-pickup row), loots the totem, mark lt. Checks: `.quest status 6621` "[COMPLETE] -
    Rewarded: No" at lt+3; the bag scan's count of 16976 is 1 (FW10).
  - End: Orko walks back to the banner spot and waits. Checks: `.gobject near 15` in u+478..u+490 without 178205 (FW11). Forbid any
    `seen 12921` after u+180 (the phase-1 replacements end; recorded on rows); `gps_probe` at u+490.

## 6. Open checks (the lab, read-only)

Nine points (eight SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2, 4 and 5 decide whether a world can run the cards.

1. The templates as each world has them (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_min`, `faction`, `npc_flags`, `unit_flags`, `speed_walk`, `speed_run`, `auras`, `ai_name`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (4484, 12717, 12818, 12858, 12859, 12860, 12921, 12918, 12940, 3663, 12757, 12863, 12837, 12877);
   ```
   Expected: as `w0510` (sources): 4484 faction 123, '', 'npc_feero_ironhand'; 12717 faction 29, unit_flags 33280; 12818 faction
   714, auras '20514'; 12858 faction 83; 12859 '' with no script; 12921 'EventAI', 'npc_enraged_foulweald'; 12918 and 12940
   'EventAI'.
2. The spawns (1.2, FE12, FE13, MU14, RU7, TO7):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type`, `spawn_flags` FROM `creature` WHERE `id` IN (4484, 3663, 12717, 12757, 12863, 12818, 12837, 12858, 12859, 12877, 12921, 12918, 12940, 12860);
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `state` FROM `gameobject` WHERE `id` IN (178206, 178247, 178147, 178205, 178207, 178227);
   ```
   Expected: as `cre` / `gob`: Feero respawn 10, Muglash, Ruul and Torek 300, the raiders 900; no 12921, 12918, 12940, 12860
   spawn; the mound 99996, the brazier 47873, the cage 48166; no static 178205 / 178207 / 178227.
3. The quests and their chains (Q1, Q2, the Setups):
   ```sql
   SELECT `entry`, `Title`, `MinLevel`, `RequiredRaces`, `PrevQuestId`, `SpecialFlags`, `LimitTime`, `StartScript`, `CompleteScript`, `SrcItemId`, `ReqItemId1` FROM `quest_template` WHERE `entry` IN (973, 976, 216, 6621, 6641, 6482, 6544);
   SELECT * FROM `creature_questrelation` WHERE `quest` IN (973, 976, 216, 6621, 6641, 6482, 6544);
   SELECT * FROM `creature_involvedrelation` WHERE `quest` IN (973, 976, 216, 6621, 6641, 6482, 6544);
   ```
   Expected: as `w0507` / `w0516` / `rel`: 976 prev 973, 6621 prev 216, the escorts `SpecialFlags` 2, only 6482 with a
   `StartScript`.
4. The rows that act today (1.11, D5, D12):
   ```sql
   SELECT * FROM `quest_start_scripts` WHERE `id` IN (976, 6482, 6544, 6641, 6621);
   SELECT * FROM `quest_end_scripts` WHERE `id` IN (976, 6482, 6544, 6641, 6621);
   SELECT * FROM `event_scripts` WHERE `id` = 6721 ORDER BY `delay`;
   SELECT * FROM `scripted_event_id` WHERE `id` = 6721;
   ```
   Expected: as `qss` / `evs` / `sev`: one cage row under 6482; 19 rows under 6721 (18 waves, Murgut at 180 s); the scripted
   event row. Anything else is a world drift to note before a rows run.
5. The paths and the movement (FE3, MU1, RU1, TO1; R1's base):
   ```sql
   SELECT `entry`, COUNT(*), MIN(`pointid`), MAX(`pointid`), SUM(`waittime`) FROM `script_waypoint` WHERE `entry` IN (4484, 12717, 12818, 12858) GROUP BY `entry`;
   SELECT `id`, COUNT(*) FROM `creature_movement_template` WHERE `entry` IN (4484, 12717, 12818, 12858) GROUP BY `id`;
   ```
   Expected: 4484 33 points (0-32, waits 65000), 12717 30 (0-29, 8000), 12818 26 (0-25, 20000), 12858 23 (0-22, 65000); no
   `creature_movement_template` rows.
6. The objects and spells the event and the brazier lean on (FW1, FW8, FW9, MU3):
   ```sql
   SELECT `entry`, `type`, `name`, `faction`, `flags`, `data0`, `data1`, `data2`, `data3`, `script_name` FROM `gameobject_template` WHERE `entry` IN (178205, 178206, 178207, 178227, 178247, 178248, 178147);
   SELECT `entry`, `name`, `durationIndex`, `recoveryTime`, `categoryRecoveryTime`, `requiresSpellFocus`, `effect1`, `effectMiscValue1`, `effect2`, `effectMiscValue2` FROM `spell_template` WHERE `entry` IN (20737, 20746, 20786, 20783, 20818);
   SELECT `entry`, `spellid_1`, `spellcooldown_1`, `spellcategorycooldown_1`, `maxcount` FROM `item_template` WHERE `entry` IN (16972, 16976);
   ```
   Expected: as `got` / `spl`; the banner's lifetime (20737's duration) and the item's cooldown are read here for the first time
   (lab point 7.4).
7. The EventAI that acts on both modes (FW9, D11):
   ```sql
   SELECT * FROM `creature_ai_events` WHERE `creature_id` IN (12921, 12918, 12940, 3879, 3893, 3898, 3899, 3900, 3921, 3922, 3926, 12896, 12897, 12860);
   SELECT * FROM `creature_ai_scripts` WHERE `id` IN (1292101, 1292102, 1291801, 1291802);
   SELECT * FROM `gameobject_loot_template` WHERE `entry` IN (15160, 178227);
   ```
   Expected: as `aie` / `ais` / `gl`.
8. R1 / R2's ids still free on the world (8.2):
   ```sql
   SELECT 'generic' AS t, COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 3310001 AND 3310099
   UNION ALL SELECT 'conditions', COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 3310001 AND 3310099
   UNION ALL SELECT 'ai_events', COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 3310001 AND 3310099 OR `creature_id` IN (4484, 12717, 12818, 12858);
   ```
   Expected: 0, 0, 0.
9. The world log at start (W1): the line "[mod-zone-ashenvale] Ashenvale's scripts registered from the module" on i1 / i2 / w2;
   on i3 / w1 the "disabled" line or none, and the "Script not found" lines for the eight names.

## 7. Notes for the first runs, lab questions

1. Feero's away spot: whether (3060.0, 90.0) is open ground 150 yd from Maestra's Post and off his path; the delay from arrival to
   the fail (the 5 s check); his return 10 s after the fail at his spawn.
2. The clear spots and their reach: the Muglash and Ruul clear spots (1.2) and the mound's; that `.aoedamage 5000 25` kills the
   level 19-24 hostiles there and nothing friendly; that the clears' 300 s respawns do not come back onto the path before the
   escort passes (Ruul's path is about 250 s from Setup).
3. Whether `.aoedamage` near Ruul's cage touches Ruul (IMMUNE_TO_PLAYER, faction 714): keep every clear spot 25 yd from him until
   proven.
4. The banner: where the item puts it (the focus radius 7, the caster's spot), its lifetime (20737's duration) against the event's
   480 s, the item's cooldown, and whether a channeling Enraged Foulweald ever stands within 3 yd of the mound (FW6, item 4).
5. The escorts' timing: Feero's run (acc to 1372, the waits at points 15 and 21, the final ambush), Muglash's walk (acc to 8556),
   Ruul's walk (acc to the ambushes, the 1 s and 4 s waits), Torek's run with the outpost's fights. The windows are set from the
   paths (`swp`, the lengths of 1.2) and the speeds; narrow them from the first C++ run, and set each card's timeout the same way.
6. The monster-say record: the texts as the lead hears them (Feero's lines in Common for One; Muglash's, Ruul's and Torek's in
   Orcish / Taurahe for Orko: benilla's view); the speaker names; the emote form of 8398. Set the quotes from the first runs and
   drop "unverified".
7. The wire forms: `seen` / `gone` of the escorts; the GO reads (`.gobject info` flags and state of the brazier, `.gobject near`
   reply listing entries); the cast lines (`start 20786 by 12921`, `spell 11977 by 12858`); set the expects from the first runs.
8. `.npc aiinfo`'s class strings per world (namespace `mod_zone_ashenvale`, MSVC `struct ` prefix) and the EscortAI lines
   (`esc:550-555`).
9. Anything else that comes in: every `attack start by <entry> on ` that is not a subject's (wildlife by the paths); any hostile by
   Feero's path that could test FE14.
10. Event 152 (Southshore Assassins, 02:00-03:00) reddens map-0 consoles only; map 1 cards may run then, but `forbid_err` reads the
    whole console: avoid the hour.

## 8. Coverage check (Opus, 2026-11-14)

Independent inventory of the module (8 names, 9 hooks, 1112 + 22 lines of C++, the README and the conf) against the world rows on
fork/1181dev 31a4683e1 and the escort base.

### 8.1 Every row to its card

Read by a card: W2 (all); FE1, FE2, FE3, FE13 (av-feero-lost); FE1-FE8, FE10, FE11, FE12 (av-feero); MU1, MU2, MU3, MU12, MU13,
MU14 (av-vorsha-lost); MU1-MU4, MU6-MU11 (av-vorsha); RU1, RU4-RU7 (av-ruul); TO1, TO2, TO3, TO5, TO6, TO7 (av-torek); FW1, FW2,
FW4, FW5, FW7, FW8, FW9, FW10, FW11 (av-foulweald). W1 is a log read (6.9). Every M row has a card or the log read.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/av-module`), and none changes what a card reads; each is a gameplay
note or a clean-up that needs a decision before any change (A16: the C++ is the reference until proven wrong).

1. **Low.** `av:530-549` (the TODO at `av:534`), `av:451-461`, `av:491-497`: Torek's raiders never follow him (AggressorAI, no
   follow), so the assault is Torek's alone; the 40 yd searches at point 22 and at his death find none (they stand 217 yd back),
   so they are never removed and keep faction 1174 until their own respawn (900 s). Fix: make them follow (`MoveFollow` on the
   accept, as the TODO says) or drop the faction change and the dead searches.
2. **Low.** `av:719`, `av:660-671`: every Feero summon attacks the escort's player, not Feero; so Balizar's line 1499 (his attack on
   Feero) almost never comes, and the escort is never in danger from the ambushes. The file says the sequence is "guesswork"
   (`av:581-584`). Fix: `AttackStart(m_creature)` for the summons, or keep and drop 1499.
3. **Low.** `av:679`, `av:682-720`: the summon count is decreased only at a death. A summon `TIMED_OR_DEAD` 20 s that stays out of
   combat (one that cannot reach the player) is removed alive and never counted out, so 1294 / 1310 / 1315 never come and the 1309
   speaker (the count must be 1 at the scout's summon) shifts or is lost. Fix: decrease in `SummonedCreatureDespawn` too, or one
   counter per wave.
4. **Low.** `av:1021-1031`: the banner counts as destroyed only when the channel's tick (20783, on the Foulweald itself) finds the
   mound within 3 yd; the Foulweald channels from the banner's contact point, and the banner stands where the player stood (up to
   7 yd from the mound), so in most events the channel never ends the event: the Foulwealds channel every 10 s with no effect, and
   the "defend the banner" fail is rare. Fix: test the distance to the banner (or count the ticks), once the intended rule is
   decided (DECISIONS 2).
5. **Low.** `av:215-281`, `av:505-522` against `esc:351-359`: Muglash's and Torek's `UpdateEscortAI` overrides do not call the base,
   so the escort no longer pulls hostiles in aggro range onto itself (Feero and Ruul keep it). Fix: call
   `npc_escortAI::UpdateEscortAI`'s pull, or note it as intended.
6. **Trivial.** `av:787`, `av:795-823`, `av:1046-1054`: the replacement guid list is never cleared (it grows each event);
   `EventStart` ignores the player's guid; the event hook casts the target to `GameObject` without a type check (safe today: the
   spell's focus is always a GameObject); a second banner use during the event is refused by `EventStart` but the spell still
   plants a second banner, and `EventEnded` removes only the nearest. Fix: clear the list in `Reset`, use `ToGameObject()` and test
   it, remove every banner in 100 yd.
7. **Trivial.** `av:41-86`, `av:105-116`, `av:129-133`: `SAY_MUG_REST` 8413 is never said; the wave spots' comments name the wrong
   naga; an evade during the waves puts the wave timer back to 10 s and the impatience count to 0; `JustRespawned` sets a flag the
   template already has. Fix: drop or use 8413, correct the comments.
8. **Trivial.** `av:650-655`, `av:660-671`: Feero's credit at point 30 does not wait for the final ambush's death (a player may run on
   past the elites); his `AttackedBy` override never calls `CreatureAI::AttackedBy` (the threat list still starts his fight). Fix:
   none needed; a comment.
9. **Trivial.** `av:305`, `av:401`, `av:548`, `av:741`: every `QuestAccept` returns true for every quest. The core ignores the value,
   but `sm` then skips a `CreatureScript` hook on the same creature. No effect today. Fix: return true only for the own quest.
10. **Doc.** `av:17-29`: the header's quest list misses 6621 and ContentData lists only the four escorts (not `go_naga_brazier`,
    `event_king_of_the_foulweald`, `npc_enraged_foulweald`, `go_foulweald_totem_mound`). Fix: list all eight.
11. **Doc.** `readme:14-15`, `conf:10`: "the core gives the creatures their `ai_name`". The four escorts' `ai_name` is '' (`AggressorAI`)
    and nothing else scripts their quests, so an unloaded module leaves 976, 6482, 6544 and 6641 impossible; and the Foulweald event
    falls to a different rows event. Fix: say so, and name R1 / R2 once they exist.

Core notes (not counted, not this module's): `esc:343` `ResetEscort` now teleports to the respawn Z (fixed by 04b0c6e94);
`esc:574` still reads `GetPosition(fPosX, fPosY, fPosY)` in the >1000 yd error branch only.

Rows defects: **2**, in one rows wip package `av-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). The ids:
**3310001-3310099** (the zone id 331 times 10000 plus n, as 331 times 100000 would pass the mediumint limit): `git grep -E
'(^|[^0-9])33100[0-9]{2}([^0-9]|$)'` finds nothing in `sql/`, `modules/` or `src/` on fork/1181dev 31a4683e1 (the only `331[0-9]{4}`
hits are item prices in `item_template`), and nothing in any `test-cases/*/SHEET.md` on tc/cards-new-way; the block overlaps no
claimed block (Loch Modan 3800001-3800099, Teldrassil 3568001-3568099, Thunder Bluff 3057001-3057099, Undercity 1018101-1018199,
Silverpine Forest 6497001-6497099, Western Plaguelands 2800001-2800099, Westfall 5400001-5400099, Searing Gorge 5100001-5100099,
Ironforge 5200001-5200099, Durotar 1400001-1400099, Stonetalon 4276001-4276099, Swamp of Sorrows 5391001-5391099, Hillsbrad
1728001-1728099 and 1767001-1767099, Redridge 1978001-1978099, Balor 4169800-4169899). Every id stays at or below 16777215
(`generic_scripts.id` / `condition_entry` are mediumint). The map events **3310010** (Feero), **3310030** (Ruul), **3310050**
(Torek), **3310070** (Muglash), **3310090** (the Foulweald). The quest start scripts use the quests' own ids (else
`ScriptMgr.cpp` LoadQuestStartScripts logs an ERROR on every boot): **976, 6544, 6641** are free in `quest_start_scripts`; **6482**
holds the cage row, which stays first. EventAI ids follow the entries (448401.., 1271701.., 1281801.., 1285801..), all free. One dated
update in `sql/database_updates/world/` (the next free stamp at build time, after 20261114190000), a copy in
`sql/d6/ashenvale_as_rows.sql` and its restore file; each id deleted before it is inserted, each statement guarded by `WHERE EXISTS
(... entry <n> AND script_name = '<name>')`, the shared conditions by `INSERT IGNORE`. Described here in prose; the SQL is the wip
step's. The models are the Loch Modan R1 (`test-cases/Loch-Modan/SHEET.md` 8.2), `sql/d6/redridge_mountains_as_rows.sql` and the
Swamp of Sorrows R1 (escorts started by a quest accept).

- **R1 (high): none of the four escort quests has rows** (D1-D4; D6-D8 per their decisions). The package, per escort:
  1. `ai_name` 'EventAI' for 4484, 12717, 12818 and 12858 (inert on a C++ world, 1.11).
  2. `creature_movement_template` for each: the `swp` points copied as points 1..n with their waits.
  3. The accept: `StartScript` = the quest id (6482 keeps its cage row first). The script: end it on the shared 230121 ("the C++
     runs"), while the escort's map event runs, and while the escort is in combat (`Start`'s refusals); then the accept's own text
     (1292 / 8566 / 8284; Ruul none); the faction (SET_FACTION: 10 Feero, 33 Muglash and Ruul, 1174 Torek restored at respawn,
     and 1174 on each raider within 40 yd); remove the quest giver flag (MODIFY_FLAGS); IMMUNE_TO_NPC off for Feero and Muglash;
     Ruul stands; START_MAP_EVENT (3310010 / 3310030 / 3310050 / 3310070) with the failure condition "the escort dead, or the
     starter dead or beyond 100 yd while the escort is out of combat" (as Loch Modan's and Redridge's) and a failure script; walk
     or run (SET_RUN: Feero and Torek run); START_WAYPOINTS on the escort's own `creature_movement_template`. Muglash's script also
     resets the brazier 47873 (READY, NO_INTERACT kept until point 24).
  4. The points' events (EventAI MOVEMENT_INFORM, waypoint motion, each under its MAP_EVENT_ACTIVE; the inform key is the point
     less one, a wip check): Feero 14 (1372, four 3879 at 30 yd from him, timed-or-dead 20 s, ATTACK_START on the player), 20
     (1373, three 3893 at 15 yd, the second says 1309), 29 (1374, the three elites at their spots, Balizar's 1313), 30
     (QUEST_EXPLORED 976 for the group); Muglash 0 (8555), 24 (8556, the brazier's NO_INTERACT off, the waypoints paused), 25 (8558,
     QUEST_EXPLORED 6641), 26 (8564), 27 (8565); Ruul 13 and 19 (the three furbolgs at their spots, timed-or-dead 60 s, attack
     Ruul), 25 (the aura 20514 off, 8265, QUEST_EXPLORED 6482); Torek 1 (8278), 8 (8282), 19 (Duriel, a Sentinel, a Warrior at
     their spots, timed-or-dead 25 s, attack Torek), 20 (8280, QUEST_EXPLORED 6544), 21 (8281). At each path's end: the quest giver
     flag back, END_MAP_EVENT in success, DESPAWN (the respawn brings them home).
  5. The ambush-end lines: EventAI DEATH on 3879 / 3893 / the elites under 3310010 (and on the naga and Vorsha under 3310070): end
     when a living one of the wave is within 60 yd of the escort, else the line (1294 / 1310 / 1315; Muglash's next wave on a
     timer). Wip check: the dying unit is not counted as living at its own DEATH event.
  6. Muglash's brazier: the brazier's use script (`gameobject_scripts` by guid 47873, gated on 230121): end unless Muglash is within
     10 yd and 3310070 runs; 8410; then wave 1 after 10 s, each next wave 9 s after the last dies (the DEATH events of 5), Vorsha
     after wave 2, 8569 and the cheer after Vorsha, the waypoints resumed 2 s later. The impatience: a map event timer from point 24
     without the use: -1780221 at 30 s, -1780222 and NO_INTERACT at 60 s, the failure script at 63 s.
  7. The failure scripts: FAIL_QUEST for the group (`GroupEventFailHappens`), the quest giver flag back, the escort despawns (the
     C++ `ResetEscort` puts him home first; a despawn and a respawn at the spawn give the same: FE13, MU14).
  8. The assist (D7): a repeating timer event on each escort under its map event, out of combat, every 1 s: ASSIST_UNIT with the
     escort's player as the target (as the Swamp of Sorrows R1).
  9. Torek's fight spells: a spell list (Rend every 20 s, Thunderclap every 30 s) active under 3310050 (TO4).
  10. Wip checks: the inform keys; the summons' despawn-type field; whether the waypoint movement resumes after each ambush; the
     buddy forms (60 yd from the escort); on i1, that no accept starts a map event (230121 ends each script) and that the brazier's
     rows script ends at once.
  - Not copied: the group-wide "all lost" rule (D6), the base pull (D8), items 1-3 and 5-8 (the rows keep the C++ behaviour where it
    is defined: the summons attack the player, the raiders stay, the credit at point 30).
- **R2 (medium): the Foulweald event's rows are a different event** (D5). Replace `event_scripts` 6721 (inert on a C++ world: the
  C++ returns true, `sm:5116-5135`, no gate needed):
  1. At 0 s: START_MAP_EVENT 3310090 (no failure), two Enraged Foulweald 12921 at spots 0 and 1 (timed-or-dead 120 s), each sent to
     the mound (MOVE_TO).
  2. The replacement: EventAI DEATH on 12921 under 3310090 and "phase 1" (a map event variable or a time condition: the first 170
     s): summon one 12921 at a random spot of four (a random START_SCRIPT of four, each one summon).
  3. The banner fight: 12921's existing 1292102 (hit by the banner trap's 20746: channel 20786, 8398) stays; add an out-of-combat
     timer event every 10 s: walk to the nearest 178205 within 100 yd and channel 20786 at it with 8398 (the C++'s `HitBanner`); the 3
     yd end per DECISIONS 2.
  4. At 180 s: Chief Murgut 12918 at spot 3 (2260.9, -1547.91, 89.17) instead of (2208.93, -1567.59), timed-or-dead 300 s, sent to
     the mound; 178207 at the banner for 120 s if a banner is within 100 yd.
  5. At 480 s: the banner removed (DESPAWN_GAMEOBJECT on the nearest 178205), END_MAP_EVENT 3310090.
  6. 12921's 1292101 (aura 6821) stays.
  7. The old 18 wave rows of 3743 / 3749 / 3750 are deleted (their restore file keeps them).
  8. Wip checks: whether the event's script source can address the mound (the event's target) for the spots; the random summon form;
     the banner's own lifetime against 480 s.
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for the four escorts and for the Enraged Foulwealds; the seven
  cards turn green with the same windows and their R1 / R2 `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | FE1-FE3, MU1, MU2, RU1, TO1, TO2 on a missing line, an unchanged faction or flag, no move (rows today); the ambush checks on no `seen` or an idle summon; FE5, FE7, FE11, MU9 on a missing end line; the credits on a quest not complete; FE13, MU14 on no fail or no respawn; MU3, MU13 on the brazier's flag; FW2, FW4, FW5, FW8, FW11 on today's rows (no 12921, no channel, no aura, no end); FW7 on no Murgut at 180 s; FW9, FW10 on no basket or no totem |
| 2. GM-set vs played | (4.1) played: the accepts, the follows, the fights, the brazier click, the banner use, the loot, the run away; GM-set: the hops, the Setup clears (`.aoedamage`), god mode, the reads, the `.go xyz` FALLBACKs |
| 3. places a player cannot reach | none: Maestra's Post, Zoram'gar, the shore, Thistlefur Village, the outpost and the mound are open ground; the hops replace rides |
| 4. which world | `.npc aiinfo` class of the escort (W2) in each Setup; av-foulweald on the first Enraged Foulweald (none on rows today, recorded) |
| 5. shortcut kills | only the Setup clears of trash that is not the subject (1.2, Q11); every summon, Vorsha and Murgut die to the lead's hits; no `.die` |
| 6. anchored windows | `acc`, `a1`-`a3`, `k1`-`k3`, `kv`, `b`, `u`, `i`, `g`, `e`, `d`, `m`, `km`, `lt`, `h`, `l`, `f`, `c`, each set by the act and inside its step; FALLBACK clock windows only where a mode may stay silent (no `wait_for`) |
| 7. scaled | none (the full walks, the 60 s impatience, the 480 s event and the 300 s respawn are played) |
| 8. what the card does not see | the E and U rows (section 3); the bear form and the cage (shots); the summons' flights; items 1-9 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("Script not found" lines on a rows world are the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-ashenvale/`, `rows:<stamp of av-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | the AoE clears of the trash by Muglash's and Ruul's paths and by the mound, then one hop to the giver (two in av-foulweald: Karang for the accept, then the mound); `.god on`; the W2 reads; the quests by their dialogs or `quests_rewarded` |
| 12. the lead's faction | One for 976 (Alliance only, Maestra's Post); Orko for 6641, 6482, 6544, 6621 (Horde only, Zoram'gar and Splintertree) (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead faction per card.
   - Default: **One** for av-feero and av-feero-lost; **Orko** alone for the other five (4.1).
   - Alternative: Pali for the Feero cards (the same plan); no other Horde seat (trt refuses a second Horde character).
2. The Foulweald's 3 yd end rule (item 4) in R2.
   - Default: R2 copies the C++ as it stands (the mound within 3 yd of the channeling Foulweald), so both modes end the event as
     rarely; FW6 stays U.
   - Alternative: fix the C++ to the banner's distance first (the "defend the banner" fail becomes real), then copy; FW6 becomes an
     M row of a new card.
3. R2 at all.
   - Default: **replace** `event_scripts` 6721 with a copy of the C++ event (A16; A25 forbids calling a difference "accepted").
   - Alternative: keep today's rows waves and record D5 as open; 6621 stays completable on both modes either way.
4. Feero's summons (item 2).
   - Default: keep the C++ (they attack the player); R1 copies it; FE9 stays U.
   - Alternative: send them at Feero (`AttackStart(m_creature)`), then FE9 becomes an M row of av-feero.
5. Torek's raiders (item 1).
   - Default: no change; the cards record their faction and place (TO8).
   - Alternative: make them follow (the TODO), then R1 copies the follow and a new row reads it.
6. The lost check's shape on rows (D6).
   - Default: the map event's failure condition on the starter alone, out of combat, as the Loch Modan, Redridge and Swamp of
     Sorrows packages; the group case stays open with no card.
   - Alternative: a new core condition "every online group member of the starter dead or beyond N yd" (shared with those zones).
7. The rows' assist and pull breadth (D7, D8).
   - Default: R1 assists only the escort's player and adds no pull; recorded in R1's header.
   - Alternative: no assist row at all (D7 open, as Redridge's).
8. The lost cards.
   - Default: two (av-feero-lost for the base path, av-vorsha-lost for Muglash's own impatience fail); Ruul's and Torek's lost
     paths are E rows (the same base code).
   - Alternative: one lost card per escort (two more, about 6 min each with the 300 s respawns).
9. The turn-ins.
   - Default: no card turns a quest in (the enders stand 300-1300 yd from the escorts' ends, and the turn-in is the base's).
   - Alternative: a turn-in step per card (the walk or a FALLBACK hop to the ender).
10. Module defects 1-9.
    - Default: notes; the cards play solo and never meet them, except items 1 and 2, which they record.
    - Alternative: fix the module (items 1-5 change behaviour) and copy each fix to the rows in the same package.

## Counts

79 mechanic rows: M 48, E 18, U 13. 47 of the 48 M are read by a card; W1 has none (a log read). Ten E rows are recorded by a card.

| Class | Rows |
|---|---|
| M (48) | W1, W2, FE1, FE2, FE3, FE4, FE5, FE6, FE7, FE8, FE10, FE11, FE12, FE13, MU1, MU2, MU3, MU4, MU6, MU7, MU8, MU9, MU10, MU11, MU12, MU13, MU14, MU16, RU1, RU4, RU5, RU6, RU7, TO1, TO2, TO3, TO5, TO6, TO7, FW1, FW2, FW4, FW5, FW7, FW8, FW9, FW10, FW11 |
| E (18) | FE14, FE15, MU15, MU18, MU20, RU2, RU3, RU9, RU10, TO4, TO8, TO9, TO12, FW3, FW13, Q1, Q2, Q3 |
| U (13) | W3, FE9, FE16, FE17, MU5, MU17, MU19, RU8, TO10, TO11, FW6, FW12, FW14 |

D: 12:

| Class | Count | D |
|---|---|---|
| open | 3 | D6, D7, D8 |
| module wrong | 0 | |
| rows wrong | 5 | D1, D2, D3, D4, D5 |
| accepted | 0 | |
| equal on both | 4 | D9, D10, D11, D12 |

Module defects: 11 items: low 5 (items 1-5), trivial 4 (items 6-9), doc 2 (items 10, 11); plus two core notes (not counted).
Rows defects: 2 (R1 high, R2 medium). Rows wip: **needed** (one package `av-rows`, ids 3310001-3310099, map events 3310010,
3310030, 3310050, 3310070, 3310090, quest start scripts 976, 6544, 6641 and 6482 extended, `event_scripts` 6721 replaced).

Old cards: none touch the module (the hits are false; section 2).

Open checks: 9 (6.1-6.9).

New cards: 7:

| Folder | Cards | Lead |
|---|---|---|
| `Supplies-to-Auberdine` | av-feero-lost, av-feero | One (Alliance) |
| `Vorsha-the-Lasher` | av-vorsha-lost, av-vorsha | Orko (Horde) |
| `Freedom-to-Ruul` | av-ruul | Orko (Horde) |
| `Toreks-Assault` | av-torek | Orko (Horde) |
| `King-of-the-Foulweald` | av-foulweald | Orko (Horde) |
