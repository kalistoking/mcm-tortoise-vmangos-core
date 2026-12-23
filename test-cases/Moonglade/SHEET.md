# Moonglade (map 1, zone 493): the audit sheet

Opus 5.5, 2026-11-16 (the coverage check of the zone module). Same structure as `test-cases/Loch-Modan/SHEET.md`,
`test-cases/Silverpine-Forest/SHEET.md`, `test-cases/Thunder-Bluff/SHEET.md`, `test-cases/Westfall/SHEET.md` and
`test-cases/Wetlands/SHEET.md`; the escort model is Westfall's Daphne and Loch Modan's Miran (an `npc_escortAI` started at a quest
accept) with the review lessons of `test-cases/Loch-Modan/REVIEW-cards.md` and the Searing Gorge escort rounds. the owner’s rule
of 2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows
identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong). Row ids (GB3, NM10, ER7 ...) are cited
in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.9.

It covers the whole module `modules/mod-zone-moonglade`: **three registered names** (`mg:1477-1499`), all legacy named scripts,
and no dead code (every struct and hook in the file is registered):
- `npc_great_bear_spirit` (Great Bear Spirit 11956): a gossip (`mg:48-89`). A druid on 5929 (Alliance) or 5930 (Horde) "Great Bear
  Spirit" gets one option and a chain of four pages; the last page gives the quest's event credit. Anyone else gets the bear's quest
  list on page 4718.
- `npc_keeper_remulos` (Keeper Remulos 11832): an `npc_escortAI` (`mg:233-1019`), a quest accept hook (`mg:1026-1048`), a quest
  rewarded hook (`mg:1464-1475`) and a dummy-effect hook for 25813 Conjure Rift (`mg:1050-1062`). Two events start at a quest
  accept:
  - 8736 "The Nightmare Manifests": Remulos walks the 33 points of `script_waypoint` 11832 from his shrine to a stand over the
    lake, conjures the rift (Eranikus, Tyrant of the Dream 15491 appears and taunts), walks to the house south of Nighthaven, and
    holds it against ten waves of Nightmare Phantasms 15629 (44 in all) with Nighthaven Defenders 15495 (18) joining from wave 2.
    Eranikus then lands and fights.
  - 8447 "Waking Legends": Remulos walks to the lake shore, throws a nightmare object, Malfurion Stormrage 15362 appears and a
    twelve-line dialog runs; Remulos walks home and the escort's player (with his group) has 8447 complete.
  - The rewarded hook: 41342 "The White Stag" makes Remulos yell 30226.
- `boss_eranikus` (Eranikus 15491, `mg:1084-1457`): the fight. At 85 % Tyrande 15633 comes, at 83 % seven Priestesses of the Moon
  15634; lines at 75, 35, 31, 27, 25 %; at 20 % he stops fighting, every living player within 200 yd gets 8736's credit, and the
  redemption plays (Tyrande kneels, he is redeemed, speaks four lines, bows and leaves; Remulos says his outro and leaves).

With them, the base data those hooks lean on: the templates and spawns of Remulos, the bear, the Nighthaven wardens; the path; the
texts; the quest chain 8735 -> 8736, 8446 -> 8447, 41341 -> 41342, 5921 -> 5929 and 5922 -> 5930; the zone dummy-spell rows of
25813; the escort base `ScriptedEscortAI.cpp` (the lost check, the fail, the reset); and the scripts of two other modules that the
event summons (Malfurion's `npc_malfurion_stormrage` in `mod-sunken-temple`, the priestesses' `npc_priestess` in
`mod-event-war-effort`).

**Count:** 70 mechanic rows: M 38, E 17, U 15 (37 M read by a new card; W1 is a log read for the lab). **Cards: 4** new (`mg-` prefix,
none exist): mg-bear, mg-legends, mg-nightmare and mg-remulos-fail. No old card covers the module beyond the 25813 step of the zone
dummy-spell card (section 2). **Rows today** (fork/1181dev **2f235bcb9**, the base world and every dated update): Remulos, the
bear and Eranikus have `ai_name` '' and no rows name them in `creature_movement_template`, `creature_ai_events`, `gossip_menu`,
`quest_start_scripts` or `quest_end_scripts`; the bear's `gossip_menu_id` is 0; only 25813 has module-off rows (a spell script that
summons Eranikus). On a rows world the bear shows the core's fallback page, so **5929 and 5930 can never be completed** (the druid's
Bear Form chain stops at level 10); **8736 and 8447 can never be completed** (event quests, `SpecialFlags` 2); and 41342 gives no
yell. **A rows wip package is needed** (R1, section 8.2; free ids **5501201-5501299**, the block planned for Moonglade; map events
5501220 and 5501280; quest start scripts 8447 and 8736; quest end script 41342). **D: 17** (rows wrong 7, module wrong 4, open 3,
equal on both 3). **Module defects: 12 items** (medium 1, low 5, trivial 5, doc 1). **Rows defects: 1** (R1 high). **Lead faction
(4.1):** every card plays **One**, the level 60 Human Paladin: Moonglade is neutral (Cenarion Circle), 8447, 8736 and 41342 have
`RequiredRaces` 0, 5929 is the Alliance half; the Horde half 5930 is played on One by GM (no Horde card needed, DECISIONS 1).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-moonglade/` on fork/1181dev **2f235bcb9** (the module's last commit **bfc12d0a1**, 2026-11-10),
  read by `git show`. This worktree is tc/mg-sheet off fork tc/cards-new-way 55c7c2c7b. 1501 + 22 lines of C++, the README and the
  conf:
  - `mg` = `src/moonglade.cpp` (1501):
    - the header `mg:17-28` names quests 30, 272, 5929, 5930, 8736 and "Special Flight Paths for Druid class"; ContentData lists
      `npc_bunthen_plainswind` and `npc_silva_filnaveth`, which have no code here (stale).
    - the bear `mg:40-89`: options `GOSSIP_BEAR1-4` = broadcast 7439, 7442, 7444, 7446; pages npc_text 4719 (option shown, no
      quest list), 4718 (quest list), 4721, 4733, 4734, 4735; the credit `AreaExploredOrEventHappens` 5929 / 5930 on the last page
      for whichever is incomplete (`mg:81-85`).
    - the Remulos enum `mg:95-180`: spells 25813, 23381 Healing Touch, 20665 Regrowth, 20664 Rejuvenation, 21668 Starfire, 25846
      Eranikus Redeemed, 25004 Throw Nightmare Object, 25839 Mass Healing; the NPCs; quests 8736 and 8447; texts (intro 11282,
      11283, 11290-11292; taunts 11030, 11293-11298; defend 11300-11302, 11299; attack 11304-11306; kill 11027; Tyrande 11309-11312,
      11317, 11319, 11320; defeat 11314-11316; redeem emote 11313; redeemed 11323, 11324, 11326, 11327; outro 11303, 11329;
      Waking Legends Remulos 10866, 10867, 10868, 10870, 10872, 10874, 10877, 10879 and Malfurion 10869, 10871, 10873, 10876,
      10878); `ZONE_MOONGLADE` 493; `MAX_SHADOWS` 4; `MAX_SUMMON_TURNS` 10.
    - the spots `mg:186-230`: `aRemulosLocations` (Waking Legends: 7828.18 -2246.51, 7817.91 -2303.47, 7772.03 -2325.16, 7753.64
      -2305.02, the lake 7749.48 -2304.86 455.89, home 7848.30 -2216.35 470.89); `aEranikusLocations` (spawn 7881.72 -2651.23
      493.29, flight 7929.86 -2574.88 505.35, combat 7912.98 -2568.99 488.71, redeemed 7906.57 -2565.63 488.39);
      `aTyrandeLocations` (seven; spawn 7955.83 -2369.38 486.54, heal 7888.32 -2566.25, absolution 7901.83 -2565.24);
      `aShadowsLocations` (0-2 by the house 7832.78 -2604.57, 7826.68 -2538.46, 7811.48 -2573.20; 3 = 7888.32 -2566.25; 4 =
      7946.12 -2577.10; 5 = 7963.00 -2492.03).
    - `mg:232` `uint32 m_idQuestActive;` a file-scope global shared by every Remulos (module defect 1).
    - `struct npc_keeper_remulosAI : public npc_escortAI` `mg:233-1019`: `Reset` `mg:267-303` (only when not escorting);
      `EnterEvadeMode` `mg:306-319` (follow the escort player during 8736 after the first wave); `JustSummoned` `mg:321-356`;
      `SummonedMovementInform` `mg:358-380` (Eranikus's flight point: face Remulos; his combat point: land, 11305, the
      transition timer 1 s); `JustDied` `mg:382-411` (8736: `FailQuest` for the escort player, Eranikus evades, the summons
      despawn, faction 996; 8447: `FailQuest`; no base call); `WaypointReached` `mg:413-504` (8736 only); `DoHandleOutro`
      `mg:506-522`; `UpdateEscortAI` `mg:524-711` (out of zone 493: `DoKillUnit`; the outro; the waves; the transition; the heals
      and Starfire); `UpdateAI` `mg:714-1018` (base first, then the Waking Legends sequence; the duplicated timer block
      `mg:906-931`).
    - `QuestAccept_npc_keeper_remulos` `mg:1026-1048`; `EffectDummyCreature_conjure_rift` `mg:1050-1062` (Eranikus at his spawn,
      `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN` 600 s).
    - `struct boss_eranikusAI` `mg:1084-1457`: `Reset` (Acid Breath 10 s, Noxious Breath 3 s, Volley 5 s, health check 85, no
      combat movement); `EnterEvadeMode` `mg:1123-1167` (below 20 %: the redemption start and the credit `mg:1143-1147`; else he,
      Tyrande and the priestesses despawn); `KilledUnit` (11027); `DoSummonHealers` `mg:1176-1185`; `JustSummoned`,
      `SummonedMovementInform` `mg:1187-1260`; `MovementInform` (the redeemed point: 11323); the redemption phases
      `mg:1290-1346` (the world text `mg:1300`, the cast on Remulos's AI `mg:1341`); the health steps `mg:1381-1427`; the combat
      spells `mg:1429-1455`.
    - `QuestRewarded_npc_keeper_remulos` `mg:1464-1475` (41342: `MonsterYell(30226)`, talk emote, returns false).
    - `AddSC_moonglade` `mg:1477-1499`.
  - `ldr` = `src/mod_zone_moonglade_loader.cpp` (22): `mod-zone-moonglade.Enable` (default true, `ldr:15`); "[mod-zone-moonglade]
    disabled by mod-zone-moonglade.Enable -- no script registered" (`ldr:17`) or "[mod-zone-moonglade] Moonglade's scripts
    registered from the module" (`ldr:21`).
  - `readme` = `README.md`: taken from `src/scripts/world/moonglade.cpp`; unloaded, "the core gives the creatures their
    `ai_name`" (`readme:15`).
  - `conf` = `conf/mod-zone-moonglade.conf.dist`.
- **Core** at fork/1181dev 2f235bcb9:
  - `esc` = `src/game/AI/ScriptedEscortAI.cpp`: `DEFAULT_MAX_PLAYER_DISTANCE` 100; base `JustDied` `esc:168-180`
    (`GroupEventFailHappens`, the escorting guid cleared); `JustRespawned` `esc:182-197`; `IsPlayerOrGroupDeadOrAway`
    `esc:216-247`; `UpdateAI` `esc:249-334` (the lost check every 5 s, skipped while the quest giver flag is set, while the max
    distance is 0, or in combat; it calls `JustDied(nullptr)` and `ResetEscort`); `ResetEscort` `esc:336-353` (quest giver flag,
    home, `DisappearAndDie`); `MovementInform` `esc:375-437` (a point arrival within 10 yd of the next waypoint with another id
    logs "Waypoint out of order", `esc:419-424`); `Start` `esc:472-534`.
  - `ts` = `src/game/Objects/TemporarySummon.cpp`: `TIMED_DESPAWN_OUT_OF_COMBAT` `ts:50-66`, `CORPSE_DESPAWN` `ts:81-91`,
    `DEAD_DESPAWN` `ts:92-100`, `TIMED_OR_DEAD_DESPAWN` `ts:124-146` (the timer runs only out of combat).
  - `pl` = `src/game/Objects/Player.cpp`: the accept hooks and `StartScript` `pl:15003-15021`; `CompleteScript` only when the hook
    returns false `pl:15337-15338`; `FailQuest` `pl:15415`; `AreaExploredOrEventHappens` `pl:15969`; `GroupEventHappens` `pl:15994`;
    `CanAddQuest` `pl:14718` (no class or race check: `.quest add` bypasses both).
  - `cmd` = `src/game/Commands/Commands.cpp`: `.quest add` `cmd:4110-4152`; `.quest status` `cmd:4228-4276`; `.aoedamage <damage>
    [range, default 10]` `cmd:2954-2984` (valid attack targets of the player only); `.damage <int32>` `cmd:3009`.
  - `World.cpp:3032` `SendWorldText` -> `GetMangosString` (`ObjectMgr.cpp:7923`: "<error>" when the id is missing).
  - `cond` = `src/game/Conditions.cpp:993-1000`: `CONDITION_SCRIPT_LOADED` 62.
  - `smgr` = `src/game/ScriptMgr.cpp:3766-3775` (`quest_start_scripts` ids must be quests).
- **Rows** at fork/1181dev 2f235bcb9 (`sql/base/tw_world_*.sql` and `sql/database_updates/world/*.sql`, read as files):
  - `w0510` = `20260510092659_world.sql` (the full `creature_template` replace): 11832 Keeper Remulos (L62, 90650 hp, faction 635,
    `npc_flags` 2, `ai_name` '', 'npc_keeper_remulos'); 11956 Great Bear Spirit (faction 635, `npc_flags` 3, `gossip_menu_id` 0,
    'npc_great_bear_spirit'); 15491 Eranikus, Tyrant of the Dream (L63, 2552390 hp, faction 16, rank 3, 'boss_eranikus', `ai_name`
    ''); 15629 Nightmare Phantasm (L62 elite, 58266 hp, faction 16, EventAI, spell list 156290); 15633 Tyrande (faction 35, no
    script); 15634 Priestess of the Moon (faction 777, EventAI, 'npc_priestess'); 15362 Malfurion Stormrage (`npc_flags` 3,
    'npc_malfurion_stormrage'); 15495 Nighthaven Defender (faction 1254, `ai_name` ''); 11822 Moonglade Warden (GuardAI, faction
    1254, spell list 118220); 11802 Dendrite Starblaze (gossip 3901); 11957 Great Cat Spirit ('npc_great_cat_spirit', another
    module).
  - `cre` = `tw_world_creature.sql`: Remulos guid **42340** at (7848.3, -2216.35, 470.888) o 3.91, respawn 600 s; the bear guid
    **42356** at (8068.29, -2284.12, 497.074), respawn 300 s; Dendrite 42334 at (8020.0, -2678.74); 25 Moonglade Wardens, among them
    42370 (7888.12, -2575.61), 42388 (7868.76, -2557.35), 42394 (7810.99, -2567.44), 42410 (7812.21, -2579.67), 42418 (7955.89,
    -2600.95), 42430 (7954.49, -2569.43), 42391 / 42411 by the shrine (7843 -2230; 7837 -2225), 42417 (7889.49, -2213.62); no spawn
    of 15491, 15629, 15633, 15495 or 15362 anywhere; 15634 only in Silithus.
  - `swp` = `tw_world_script_waypoint.sql`, entry 11832, points 0-32: 0 and 1 at the shrine (waits 15000, 5000); 2-12 the way
    south to (7948.27, -2610.06); 13-24 at the stand (7928.52, -2625.95, 492.448), waits 14000, 12000, 5000, 13000, 11000, 5000,
    3000, 10000, 12000, 6000, 7000, 0; 25-27 the way to (7913.99, -2567); 28-30 at the house (7835.45, -2571.1, 489.289), waits
    6000, 4000, 0; 31-32 at (7897.28, -2560.65).
  - `w0507` = `20260507165648_world.sql` (quests): 5929 (classes 1024, races 589, prev 5921, special 2), 5930 (classes 1024, races
    434, prev 5922), 8447 (races 0, flags 66, special 2, prev 8446, **`StartScript` 8447** with no row behind it), 8736 (races 0,
    type 62, flags 66, special 2), 41341 / 41342 (classes 0, races 0, type 62; 41342 prev 41341). `w0516` =
    `20260516210743_world.sql` sets 8736's prev back to 8735.
  - `rel` = `20260507184157_world.sql`: 5929 / 5930 given and ended by Dendrite 11802; Remulos gives 8447, 8735, 8736, 8741, 41341,
    41342, 41396-41398 and ends 7066, 8446, 8447, 8734, 8736, 41340, 41342; the bear ends 41010 and 41937; Malfurion gives 8733.
  - `nt` = `tw_world_npc_text.sql`: 4718 (broadcast 7437, probability 0), 4719 (7438), 4721 (7441), 4733 (7443), 4734 (7445), 4735
    (7447). No `gossip_menu` row names them.
  - `bt` = `tw_world_broadcast_text.sql`: every text above exists; 11313 is "Eranikus, Tyrant of the Dream, is wholly consumed by
    the Light of Elune. Tranquility sets ..."; 30226 "Your deeds and commitment to this world's balance are exceptional. ...".
    `mangos_string` has no 11313.
  - `zqd` = `20261020190500_world.sql` (the zone quest dummy spells): 25813 gets effect 2 = SCRIPT_EFFECT 77 on the caster;
    `spell_scripts` 25813 summons 15491 at his spawn for 600 s under condition 9420015 (the caster is Remulos AND not
    `SCRIPT_LOADED` 9420001). Ids 9420001-9420099 are that package's.
  - `mal` = `20261101220320_world.sql`: Malfurion's module-off rows (event 1536201 removes his quest and gossip flags).
  - `cae` = `tw_world_creature_ai_events.sql`: 1562901 (the phantasm: Swell of Souls on killing a player), 1562911 (the priestess:
    Mass Healing).
  - `st` = `modules/mod-sunken-temple/src/sunken_temple.cpp:61-142`: Malfurion's AI removes his quest and gossip flags and does
    nothing outside a dungeon.

## 1. Inventory

### 1.1 Units and objects

| Entry | Name | Template (w0510) | Spawn (cre) | Script |
|---|---|---|---|---|
| 11832 | Keeper Remulos | L62, 90650 hp, faction 635, `npc_flags` 2 | 42340 at the shrine, 600 s | `npc_keeper_remulos` |
| 11956 | Great Bear Spirit | faction 635, `npc_flags` 3, menu 0 | 42356 north-east of Nighthaven, 300 s | `npc_great_bear_spirit` |
| 15491 | Eranikus, Tyrant of the Dream | L63, 2552390 hp, faction 16, rank 3 | none (summoned by 25813) | `boss_eranikus` |
| 15629 | Nightmare Phantasm | L62 elite, 58266 hp, faction 16, EventAI | none (summoned) | none |
| 15495 | Nighthaven Defender | faction 1254, 17428 hp | none (summoned) | none |
| 15633 | Tyrande | faction 35, 937 hp | none (summoned at 85 %) | none |
| 15634 | Priestess of the Moon | faction 777, EventAI | Silithus only | `npc_priestess` (mod-event-war-effort) |
| 15362 | Malfurion Stormrage | `npc_flags` 3 | none here (summoned) | `npc_malfurion_stormrage` (mod-sunken-temple) |
| 11822 | Moonglade Warden | GuardAI, faction 1254 | 25 in the zone | none |

No game object and no area trigger is scripted by the module.

### 1.2 The way in

Map 1, zone 493. One reaches each subject by `.go creature <guid>`: the shrine (42340), the bear (42356). Moonglade's ground has
no hostile spawn near the event: the hostile-looking spawns in the box x 7550-8250, y -2850 to -2100 are deer (faction 31, neutral),
the Lunar Festival revelers and spotlights in the west (event spawns), and 23 Minions of Omen 15466 (faction 14) at the south lake
shore y -2780 to -2940 (Lunar Festival event spawns, more than 140 yd from every event spot; open check 6.9). The event spots sit
among Nighthaven's wardens and townsfolk (1.8).

### 1.3 W: which world

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the startup log line | `ldr:21` | `ldr:17` or none | the lab’s log read (6.10) | M | per world | none (log) |
| W2 | `.npc aiinfo` of Remulos and the bear | the module's struct names | the core's AI for `ai_name` '' (EventAI after R1) | Setup of every card | M | per world | all |
| W3 | `mod-zone-moonglade.Enable` = 0 | `ldr:15-18` | no module | none: a restart; the rows worlds cover it | U | n/a | none |

### 1.4 GB: the Great Bear Spirit (`mg:40-89`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GB1 | Hello while 5929 or 5930 is incomplete: one option (7439) on page 4719, **no quest list** | `mg:50-55` | menu 0: the quest list and the core's fallback page, no option | the dialog's option count 1, no quest | M | D1 | mg-bear |
| GB2 | Hello otherwise: the quest list and page 4718 | `mg:56-60` | the fallback page | no option; the page text recorded | M | D3 | mg-bear |
| GB3 | the chain: option 7439 -> page 4721 + option 7442 -> page 4733 + 7444 -> page 4734 + 7446 -> page 4735 | `mg:66-80` | none | one option on each of three pages, none on the last | M | D2 | mg-bear |
| GB4 | the last page gives 5929 its event credit | `mg:81-83` | none | `.quest status 5929` "[COMPLETE]" | M | D2 | mg-bear |
| GB5 | the same for 5930 (the Horde half of the OR, "ally or horde quest" `mg:50`) | `mg:84-85` | none | `.quest status 5930` "[COMPLETE]" (on One by GM) | M | D2 | mg-bear |
| GB6 | the last page leaves the dialog open; a held stale menu re-sends pages and gives no second credit | `mg:79-86` | none | none | E | n/a | none |

### 1.5 RM: Remulos's frame (`mg:232-411`, `mg:1026-1048`, `mg:1464-1475`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RM1 | the accept of **any** Remulos quest by **any** player sets the shared quest id (it also breaks a running event) | `mg:232`, `mg:1028` | none | none: needs a second player mid-event; module defect 1 | U | D10 | none |
| RM2 | Remulos outside zone 493 dies (`DoKillUnit`) | `mg:526-529` | none | none: no path leaves the zone | U | n/a | none |
| RM3 | his evade during 8736 after wave 1: follow the escort player within 200 yd | `mg:306-319` | none | none: needs him to lose all foes mid-wave | U | n/a | none |
| RM4 | `Reset` only when not escorting | `mg:267-303` | n/a | none | E | n/a | none |
| QR1 | 41342 rewarded: Remulos yells 30226 and plays the talk emote | `mg:1464-1475` | none (`CompleteScript` 0) | 30226 in the monster-yell record | M | D8 | mg-legends |

### 1.6 NM: The Nightmare Manifests, the escort and the waves (`mg:413-711`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| NM1 | the accept: quest giver flag off, the escort starts with no lost check (`SetMaxPlayerDistance(0)`); point 0: 11282 to the player, walk rate 2.2 | `mg:1030-1038`, `mg:417-421` | none | "npcFlags: 0." at acc+1; 11282 | M | D4 | mg-nightmare |
| NM2 | point 1: faction 1254 (he stops healing shades), 11283 | `mg:422-426` | none | 11283; `.npc info` "Faction: 1254." | M | D4 | mg-nightmare, mg-remulos-fail |
| NM3 | points 2-13: the walk to the stand over the lake | `swp` | none | `.gps` within 5 yd of (7928.52, -2625.95), time recorded | M | D4, D17 | mg-nightmare |
| NM4 | points 13-15: 11290, 11291, 11292 | `mg:427-438` | none | the three lines | M | D4 | mg-nightmare |
| NM5 | point 16: he casts 25813 Conjure Rift; Eranikus appears at his spawn (600 s, out of combat only) | `mg:439-441`, `mg:1050-1062` | `zqd` summons on a rows world only when cast | the cast line; wire `seen 15491` | M | D5 | mg-nightmare |
| NM6 | Eranikus on summon: hover aura 17131, flying, `UNIT_FLAG_SPAWNING`, a day's respawn delay | `mg:325-333` | none | none: recorded (`.npc info` flags) | U | D6 | none |
| NM7 | points 17-23: 11030 (Eranikus), 11293, 11296 (his laugh emote), 11294, 11295, 11297, 11298 (his emote) | `mg:442-470` | none | the seven lines | M | D4 | mg-nightmare |
| NM8 | point 24: 11300; Eranikus flies to the flight point and faces Remulos | `mg:471-480`, `mg:362-366` | none | 11300; a wire move of 15491 recorded | M | D4 | mg-nightmare |
| NM9 | points 25-30: the walk to the house; 28: 11301; 29: 11299 (Eranikus); 30: 11302, pause | `mg:481-503` | none | the three lines; `.gps` near (7835.45, -2571.1) | M | D4 | mg-nightmare |
| NM10 | wave 1 (5 s after point 30): four phantasms at shade spots 0-3 (dead despawn), Eranikus yells 11304, they attack Remulos | `mg:556-575`, `mg:335-339` | none | 11304; four wire `seen 15629`; `attack start by 15629` | M | D4 | mg-nightmare |
| NM11 | waves 2-10 (15 s, then 25-35 s apart): odd turns four phantasms at a random spot 3-5, even turns two within 20 yd of the player and three at a random spot (out-of-combat despawn 30 / 50 s); two defenders 15495 per wave at the last spot (60 s) | `mg:576-640` | none | 40 more `seen 15629`, 18 `seen 15495`; "Nightmare Phantasm dies." counted | M | D4, D16 | mg-nightmare |
| NM13 | a phantasm or defender left out of combat vanishes alive | `ts:50-66` | none | none: recorded (`gone` without a death line) | U | n/a | none |
| NM14 | after wave 10: Eranikus to the combat point, lands (11305), 1 s later attackable and attacks Remulos; Remulos goes on to point 31 | `mg:641-668`, `mg:367-378` | none | 11305; `attack start by 15491 on ` | M | D6 | mg-nightmare |
| NM15 | Remulos fights: the lowest-health friend healed every 10 s, Starfire on a random foe every 20 s | `mg:670-710` | none | his heal and Starfire lines in the combat log | M | D4 | mg-nightmare |
| NM16 | the phantasm's own EventAI (Swell of Souls on a player kill) | none | `cae` 1562901 on both | none | E | n/a | none |

### 1.7 ER: Eranikus's fight and redemption (`mg:1084-1457`), OT: the outro, NF: the fails

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ER1 | his spells: Acid Breath 24839 (15 s), Noxious Breath 24818 (30 s), Shadow Bolt Volley 25586 (25 s), no combat movement, extra threat on reachable attackers | `mg:1429-1455`, `mg:1350-1365` | none | each spell's name in the combat log within 20 s of the landing | M | D6 | mg-nightmare |
| ER2 | he kills a player: 11027 | `mg:1169-1173` | none | none: One has god mode | U | D6 | none |
| ER3 | below 85 %: 11306; Tyrande summoned at her spawn; Tyrande 11309; she runs her points | `mg:1386-1392`, `mg:1190-1195` | none | 11306; wire `seen 15633`; 11309 | M | D6 | mg-nightmare |
| ER4 | below 83 %: seven priestesses at Tyrande's spawn (faction 495), they run to her and attack him above 20 % | `mg:1393-1397`, `mg:1176-1185`, `mg:1255-1260` | none | seven wire `seen 15634` | M | D6 | mg-nightmare |
| ER5 | Tyrande at the heal spot: 11317, dismount, Mass Healing 25839 | `mg:1244-1252` | none | 11317; the cast line | M | D6 | mg-nightmare |
| ER6 | the lines at 75 % (11306), 35 % (11314), 31 % (Tyrande 11311), 27 % (Tyrande 11312), 25 % (11315), one step per tick | `mg:1398-1419` | none | the five lines in this order | M | D6 | mg-nightmare |
| ER7 | below 20 %: 11316; he stops fighting, Remulos too; **every living player within 200 yd** gets 8736's credit; the priestesses vanish; faction 35, unattackable | `mg:1420-1425`, `mg:1123-1156` | none | 11316; `.quest status 8736` "[COMPLETE]" | M | D6 | mg-nightmare |
| ER8 | the redemption: Tyrande kneels (11319), he lies down, 11320, he casts 25846, stands, walks to the redeemed point (11323), 11324, 11326, 11327, Tyrande leaves (9 s), he bows and leaves (2 s) | `mg:1290-1346`, `mg:1262-1270` | none | the lines; wire `gone 15491`, `gone 15633` | M | D6 | mg-nightmare |
| ER9 | the redeem emote sent as a world text from `mangos_string` 11313, which does not exist: every player online gets "<error>" | `mg:1300` | none | none: recorded (the system line); module defect 3 | U | D9 | none |
| ER10 | he evades above 20 %: he, Tyrande and the priestesses despawn; Remulos stays paused with no quest giver flag | `mg:1157-1166` | none | none: no lab way to empty his threat list while Remulos lives; module defect 6 | U | n/a | none |
| ER11 | Tyrande moves next to him: 23017, 11310 | `mg:1368-1378`, `mg:1253-1254` | none | 11310 | M | D6 | mg-nightmare |
| ER12 | he dies outright (from 20 % or more to dead in one tick): no credit, no redemption | no `JustDied` | none | none: 2.55 M hp; module defect 10 | U | n/a | none |
| OT1 | the outro: credit again for players within 200 yd, the summons despawn, faction 996, 11303, 3 s, 11329, Remulos home and **despawned for his 600 s respawn** | `mg:506-522`, `mg:534-551` | none | 11303, 11329; wire `gone 11832` | M | D4, D13 | mg-nightmare |
| NF1 | Remulos dies during 8736: 8736 failed for the escort player, Eranikus evades, the summons despawn | `mg:384-403` | none | `.quest status 8736` "[FAILED]" | M | D4 | mg-remulos-fail |
| NF2 | a group: only the escort player fails (the base `JustDied` and its group fail are skipped) | `mg:382-411`, `esc:168-180` | none | none: needs a group; module defect 5 | U | D15 | none |
| NF3 | 8736 has no lost check: the player may leave and the event goes on | `mg:1037`, `esc:290` | none | none | E | D14 | none |

### 1.8 WL: Waking Legends (`mg:714-1012`)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| WL1 | the accept: quest giver flag off, the escort starts (100 yd lost check) and is paused at once; 10866 to the player | `mg:1040-1045`, `mg:718-729` | `StartScript` 8447 with no row | "npcFlags: 0."; 10866 | M | D7 | mg-legends |
| WL2 | after 3 s he walks (pathfinding) to point 0, then 1-4 on timers 7, 9, 8, 5 s, to the lake shore | `mg:731-800` | none | `.gps` of Remulos within 5 yd of (7749.48, -2304.86) | M | D7 | mg-legends |
| WL3 | 4 s later 10867; 7 s later he casts 25004; 8 s later Malfurion appears at (7734.58, -2312.12) for 96 s | `mg:801-835` | none | 10867; the cast; wire `seen 15362` | M | D7 | mg-legends |
| WL4 | the dialog: 10868, 10869 (Malfurion), 10870, 10871 (M), 10872, one of 10873 (M) / 10874, 10876 (M), 10878 (M), 10877 | `mg:836-975` | none | the lines in order (10873 or 10874) | M | D7 | mg-legends |
| WL5 | the duplicated timer block: only one of 10873 and 10874 is said, about 5 s after 10872 | `mg:906-931` | none | none: recorded which; module defect 2 | U | D11 | none |
| WL6 | 10879; he walks back; at home 11 s later: home, 8447 complete for the escort player's group, quest giver flag, despawn and respawn | `mg:976-1011` | none | 10879; the quest log; `.quest status 8447` "[COMPLETE]"; wire `gone 11832` then `seen 11832`; "npcFlags: 2." | M | D7 | mg-legends |
| WL7 | Malfurion leaves 96 s after he came | `mg:832` | none | wire `gone 15362` in seen+90..seen+102 | M | D7 | mg-legends |
| WL8 | the lost check (dead, beyond 100 yd or quest dropped, out of combat, every 5 s): 8447 failed for the escort player only; Remulos home and `DisappearAndDie` (600 s respawn) | `esc:249-353`, `mg:404-410` | none | `.quest status 8447` "[FAILED]"; wire `gone 11832` | M | D7 | mg-remulos-fail |
| WL9 | a step gated on Malfurion stalls if he is gone | `mg:836-975` | none | none: he lives 96 s, the last step needs him at about 84 s; module defect 7 | U | n/a | none |
| WL10 | the walk home ends within 10 yd of escort waypoint 0 with point id 5: "Waypoint out of order ... <5> instead of <0>" in the error log on every success | `mg:992`, `esc:419-424` | none | none: recorded; the cards' `forbid_err` allows this one line (7.4); module defect 8 | U | D12 | none |

### 1.9 Q, SP, N: quests, helper spells, base data (by reading)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | 5929 / 5930: druid only, Alliance / Horde, given and ended by Dendrite (neutral), prev 5921 / 5922 | none | `w0507`, `rel` | none | E | n/a | none |
| Q2 | 8447: no gate, prev 8446, `StartScript` 8447 with no `quest_start_scripts` row (a silent no-op, `pl:15018-15020`) | none | `w0507` | none | E | n/a | none |
| Q3 | 8736: no gate, raid type 62 (solo is fine), prev 8735 | none | `w0507`, `w0516` | none | E | n/a | none |
| Q4 | 41342: no gate in the current rows (the base had races 1024), prev 41341 | none | `w0507` | none | E | n/a | none |
| Q5 | 8736 cannot be turned in for 600 s after the outro (Remulos is gone) | `mg:546-548` | n/a | none: recorded | U | D13 | none |
| SP1 | 25813 Conjure Rift summons Eranikus: the module's dummy hook on a C++ world, `zqd`'s spell script on a rows world | `mg:1050-1062` | `zqd` | the cast and `seen 15491` (NM5) | M | D5 | mg-nightmare |
| SP2 | 25004, 25846, 25839, 23017 and Remulos's heals are plain casts (no hook) | `mg:95-110` | spell data | none | E | n/a | none |
| N1 | Remulos: template, spawn, 600 s respawn | none | `w0510`, `cre` | none | E | n/a | none |
| N2 | Eranikus: template, no spawn | none | `w0510` | none | E | n/a | none |
| N3 | the phantasm: EventAI, spell list 156290 | none | `w0510`, `cae` | none | E | n/a | none |
| N4 | the defender: `ai_name` '', faction 1254 | none | `w0510` | none | E | n/a | none |
| N5 | Tyrande (no script) and the priestess (`npc_priestess` of mod-event-war-effort: moves to Silithus only while a war effort event runs; its EventAI 1562911) | none | `w0510`, `cae` | none | E | n/a | none |
| N6 | Malfurion: `npc_malfurion_stormrage` (mod-sunken-temple) removes his flags and is silent outside a dungeon; `mal` does the same module-off | `st:61-142` | `mal` | none | E | n/a | none |
| N7 | the Great Cat Spirit 11957 is `mod-miscellaneous`'s, not this module's | none | `w0510` | none | E | n/a | none |
| N8 | the header's quests 30, 272, the druid flight paths, `npc_bunthen_plainswind`, `npc_silva_filnaveth`: no code | `mg:17-31` | n/a | none (doc, module defect 12) | E | n/a | none |

### 1.10 D: where the rows differ from the C++

| D | Subject | C++ (module loaded) | Rows (module off, today) | Class |
|---|---|---|---|---|
| D1 | the bear's Hello on the quest | one option on 4719, no quest list | the quest list and the fallback page | rows wrong |
| D2 | the bear's chain and credit | four pages, 5929 / 5930 complete | none: **5929 / 5930 impossible** (Bear Form chain) | rows wrong (high) |
| D3 | the bear's Hello otherwise | page 4718 ("The bear looks at you calmy ...") | the fallback page | rows wrong (low) |
| D4 | 8736's escort, waves, outro, fail | the event | nothing: **8736 impossible** | rows wrong (high) |
| D5 | 25813 | the module's dummy summons Eranikus | `zqd` summons him | equal on both |
| D6 | Eranikus's fight and redemption | the boss script | melee only, no flight, no steps, no credit | rows wrong (high) |
| D7 | 8447 | the walk, Malfurion, the dialog, the group credit, the lost check | nothing: **8447 impossible** | rows wrong (high) |
| D8 | 41342's reward yell | 30226 | none | rows wrong (low) |
| D9 | the redeem world text | "<error>" to every player | n/a | module wrong |
| D10 | the shared quest id | another player's accept breaks a running event | n/a | module wrong |
| D11 | 10873 / 10874 | only one, 5 s | n/a | module wrong |
| D12 | the "Waypoint out of order" error line | on every 8447 success | n/a | module wrong |
| D13 | Remulos away 600 s after 8736 | yes | R1 copies it | equal on both (after R1) |
| D14 | no lost check on 8736 | yes | R1 copies it | equal on both (after R1) |
| D15 | the fails reach the escort player only | yes | R1: DECISIONS 4 | open |
| D16 | the wave intervals 25-35 s and the random spot | random | R1: a random pick among three delays and three spots (wip check) | open |
| D17 | Remulos's walk rate 2.2 | `SetSpeedRate` | R1: a script command for the rate, or a recorded difference (wip check) | open |

### 1.11 Under the loaded module (a C++ world today)

A druid gets the bear's four pages and 5929 / 5930. A level 60 who has 8735 rewarded accepts 8736: Remulos walks about 7-8 minutes
of path and dialog, conjures Eranikus over the lake (who cannot be attacked while he hovers), and holds the house against ten waves;
44 level 62 elite phantasms (58266 hp each) are far beyond one player, so the event is a raid's in practice. The Moonglade Wardens
stand on the shade spots (42370 is 9 yd from spot 3, 42394 6 yd from spot 2, 42430 11 yd from spot 4) and Nighthaven townsfolk stand
by the house (Meliri 42392 at 8 yd from point 30, Loganaar 42415, Narianna 42429): whether the wardens fight the phantasms and
Eranikus is a lab question (7.3), and their deaths print "dies" lines with their own names. Eranikus lands next to warden 42370 (25
yd) and fights Remulos; at 20 % every living player within 200 yd is credited; at the redemption every player on the **server** gets
a "<error>" system line (D9). Remulos then leaves for 600 s, so 8736 cannot be turned in at once. A second player who accepts any
Remulos quest while the event runs silently ends its waves or outro (D10). 8447 is a solo-friendly three-minute walk and dialog; a
player who leaves 100 yd fails it and Remulos vanishes for 600 s. Every 8447 success logs one error line (D12).

**Dangling pointers:** none. Every stored reference is an `ObjectGuid` (`m_uiTyrandeGUID`, `m_uiRemulosGUID`, `m_uiMalfurionGUID`,
the escort player's guid) looked up again on each tick; `pPlayer` is fetched each tick by `GetPlayerForEscort`. The rows keep no
pointer either: R1 finds Eranikus, Tyrande and Malfurion by entry and range (buddy searches) at each step.

## 2. Existing cards

| Card | What | Verdict | Why |
|---|---|---|---|
| `test-cases/_general/_world/zone-quest-dummy-spells/card.toml` step 4 (z6) | 25813 cast by `.cast self` on Remulos (FALLBACK), one `seen 15491`, the watch at the stand | **keep until mg-nightmare is green on both modes, then retire step 4** (DECISIONS 6) | mg-nightmare reads the same summon from Remulos's own cast at point 16 (NM5, SP1); the Grim Reaches (`SHEET.md:379`) and Burning Steppes (`SHEET.md:553`) sheets expect the z6 pair to retire when this sheet carries step 4. Its comment says Waking Legends casts 25813; it is 8736: fix the comment when the step is retired. Lessons kept: the rift point is over the lake, the eyes go on Remulos's stand, a leftover Eranikus is cleared by `.die` + `.respawn`, the cast takes 10 s (`LEAD-FACTION-REVIEW.md:95-145`) |
| flat `a40`, `a40c`, `ar06` (`Claude outputs/karty/test/`) | Emerald Sanctum | keep, not this module's | false hits on spell and NPC names |
| `test-cases/Sunken-Temple` st-malfurion | Malfurion in the temple (`mod-sunken-temple`) | keep, overlap noted | the same entry 15362; mg-legends reads only the summon and its lines in the open world |
| Duskwood `SHEET.md:289-293`, Maraudon `SHEET.md:290,362` | Remulos's quests 8735 and 7066 as base data | no card change | not this module's hooks |

## 3. Gap classes

- **E (17):** GB6, RM4, NM16, NF3, Q1-Q4, SP2, N1-N8: base data or a path with nothing to judge.
- **U (15):** W3 (a restart); RM1, NF2 (need a second player or a group); RM2, RM3, ER10, ER12, WL9 (no legal way to reach the
  state in the lab); NM6, NM13, ER9, WL5, WL10, Q5 (recorded, not judged); ER2 (One has god mode).

## 4. Party

### 4.1 Character and faction

**One** (level 60 Human Paladin, Alliance, alone) plays every card:
- 8447, 8736 and 41342 have `RequiredRaces` 0 and Remulos is neutral (faction 635): One by default.
- 5929 is the Alliance half (races 589) and druid only; 5930 the Horde half (races 434). One is no druid, so both are put on him by
  `.quest add` (`pl:14718` checks neither class nor race), the Barrens precedent for druid quests. The C++ branch "ally or horde
  quest" (`mg:50`) is an OR on the player's quest status, not on his faction: one character can drive both halves, so **no Horde
  card is needed** (DECISIONS 1).
- The Nighthaven wardens and townsfolk are friendly to both factions; nothing in the zone attacks One on the way.

## 5. Card plan

Four cards, all One:

| Card | Subject | Rows covered | Length |
|---|---|---|---|
| mg-bear | the bear's dialog for 5929 and 5930 | GB1-GB5 | ~1 min |
| mg-legends | 41342's reward yell, then Waking Legends | QR1, WL1-WL4, WL6, WL7 | ~5 min |
| mg-nightmare | The Nightmare Manifests to the outro | NM1-NM5, NM7-NM11, NM14, NM15, ER1, ER3-ER8, ER11, OT1, SP1 | ~12 min |
| mg-remulos-fail | Remulos's death fails 8736; the lost check fails 8447 | NM2, NF1, WL8 | ~2 min |

**Split across worlds:** yes. Each card is one file run on a C++ world (i1, i2, w2) and on a rows world (i3, w1); map 1 is per
world. **Within one world:** three cards use Remulos, so they run one after the other: mg-legends (ends with him respawned at home),
then mg-nightmare (ends with him despawned for 600 s), then mg-remulos-fail (its Setup respawns him by `.respawn`, recorded).
mg-bear is free. **No cut into sub-cards:** an escort cannot start at a later point; the fails are their own short card.

**What a single lab character can and cannot do in the event:** he can accept, follow, hear every line, stand at the house, clear
each wave by the named FALLBACK `.aoedamage`, bring Eranikus down by the named FALLBACK `.damage`, stay alive by `.god on`, and read
his own credit. He cannot kill 44 elite phantasms or 2.55 M hp by play, cannot test the group fail and the group credit, cannot test
another player's accept breaking the event (RM1), and should not die (ER2). **Lab knob:** none by default; the event's waits come
from `script_waypoint` rows, so a lab overlay could scale them on both modes, but the full event fits a 15-minute card (DECISIONS 5).

### 5.1 Card spec

Build them with a generator `test-cases/Moonglade/mg_cards.py` that copies the helpers of `test-cases/Westfall/wf_cards.py` and
`test-cases/Loch-Modan/lm_cards.py` as they stand (the `.npc aiinfo` read waited for, `trtwatch` for the monster-say record,
`trtaccept`, the quest log read, the follow, the marks, the clock `until`s, the combat-log death reads) and the `gps_probe` of
`test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait).

Each card's `[card]`:
- `dungeon = "Moonglade"`, `family = "mg"`, `suites = ["Moonglade"]`, `covers = ["modules/mod-zone-moonglade/"]`;
- `depends` = `core:modules/mod-zone-moonglade/`, the rows update `rows:<stamp of mg-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on i3 /
  w1 for every judged step until R1 is applied; the module defects are recorded, never expect-failed) and the line `Lead faction:
  One (Alliance): Moonglade is neutral, the quests have no race gate (5929 / 5930 put on him by GM)`;
- `trash = "none"`: no hostile spawn stands within 140 yd of the shrine, the stand, the house, the lake shore or the bear (1.2);
  every hostile the cards meet (phantasms, Eranikus) is a subject.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature <guid>`, wait 8 s; `TargetByName` (a
  frame late, then re-read); premises: alive, within 15 yd and |dz| < 3, not in combat; `.npc info` "npcFlags: N." and "Faction:
  N."; `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, then **2 s before any `seen` / `gone` check** (a GM is sent units and
  objects a player is not, `GameObject.cpp:1278-1284`; they leave at the next visibility pass).
- **Server-side quest premises by `.quest status <id>`** with One selected (`TargetUnit('player')`): "[COMPLETE]", "[INCOMPLETE]",
  "[FAILED]" (`cmd:4276`); never `.quest complete` as a premise. An objective-less quest reads "[COMPLETE] - Rewarded: No" right
  after its accept; 5929, 5930, 8447 and 8736 have an event objective (special flag 2), so they read "[INCOMPLETE]".
- **benilla is the client**: every gossip, objective and speaker text is "benilla, unverified" until a first run records it (7.6).
- **A chat forbid needs a chat line in its window**: every step with a forbid ends with `gps_probe` before its end mark; windows
  close on the end mark.
- **No `wait_for` on a line one mode may never produce**: every Remulos, Eranikus, Tyrande and Malfurion line is absent on a rows
  world until R1, so the steps use clock windows from the act's mark (FALLBACK windows, widened from the first C++ run) and the later
  steps fall to "nelze posoudit" by their premise.
- **Kill counts by "X dies." lines only** (a player's kill also prints "You have slain X!"); the defenders' and wardens' deaths are
  recorded by name, not counted.
- **Defend without a swing while foes run in**: One never swings at phantasms or Eranikus; the waves are cleared by the named
  FALLBACK only, after each wave's reads, so Remulos (whose waypoints run only out of combat) is never held in a fight.
- **A place read for a return home**: a respawn or reset of a living creature sends no `gone` / `seen`; read `.gps` or a wire move.
  A real despawn (`ForcedDespawn`, `DisappearAndDie`) does send `gone`.
- **Played where a player can**: the accepts and the turn-ins by the dialogs, the bear by its options, the follow by `FollowUnit`
  (Remulos is friendly), the walks by trt walk.
- `forbid_err` from Setup, with one allowed line on a C++ world in mg-legends (WL10, 7.4).

Per card (all played by One, 4.1):

- **mg-bear** (the Great Bear Spirit 42356). Lead faction: One (Alliance), because 5929 is the Alliance half; the Horde half 5930 is
  put on One by GM (4.1).
  - Setup: as the rules, `.go creature 42356`; `[setup]` `quests_absent = [5929, 5930]`. Premise "npcFlags: 3.".
  - Quest on: `TargetUnit('player')`, `.quest add 5929` (GM: One is no druid), mark q1; `.quest status 5929` "[INCOMPLETE]".
  - Hello: One opens the bear's dialog (`{ click = guid }`), mark h1. Checks: one option (`GetGossipOptions`) and no available or
    active quest (GB1); the page text recorded (4719, benilla unverified).
  - Chain: `SelectGossipOption(1)` three times, a read after each: one option each time (GB3); the fourth select, mark c4: no option
    (GB3); `.quest status 5929` "[COMPLETE]" at c4+1 (GB4); the quest log's 5929 complete.
  - Again: close and reopen the dialog: no option, the page text recorded (4718) (GB2). Cleanup: `.quest remove 5929`.
  - Horde half: `.quest add 5930`, the same Hello and chain; `.quest status 5930` "[COMPLETE]" (GB5). Cleanup: `.quest remove 5930`.
- **mg-legends** (Remulos 42340, Malfurion 15362). Lead faction: One (Alliance), because 41342 and 8447 have no race gate and
  Remulos is neutral.
  - Setup: as the rules, `.go creature 42340`; `[setup]` `quests_rewarded = [8446, 41340, 41341]`, `quests_absent = [8447, 41342]`.
    Premise "npcFlags: 2." (if he is gone, `.respawn` with the FALLBACK recorded).
  - Stag: `.quest add 41342` then `.quest complete 41342` (the turn-in's premise only; `.quest status` "[COMPLETE]" read); One turns
    41342 in by Remulos's dialog, mark r. Checks: 30226 in the monster-yell record in r..r+3 (QR1); `.quest status 41342`
    "Rewarded: Yes".
  - Accept: `trtwatch()` armed; One accepts 8447 by the dialog (`trtaccept`), mark acc. Checks: 10866 in acc..acc+3 (WL1); `.npc
    info` "npcFlags: 0." at acc+1 (WL1, the premise of the rest).
  - Lake: One follows him (`FollowUnit('Keeper Remulos')`). Checks: `.gps` with him selected within 5 yd of (7749.48, -2304.86) in
    acc+20..acc+60, mark p4 (WL2); 10867 in p4..p4+10, mark t (WL3); the 25004 cast line in t+5..t+10; wire `seen 15362` in
    t+13..t+20, mark m (WL3).
  - Dialog: Checks in m..m+95 in this order: 10868, 10869, 10870, 10871, 10872, then 10873 or 10874 (which, recorded: WL5), 10876,
    10878, 10877 (WL4); wire `gone 15362` in m+90..m+102 (WL7). `gps_probe` before the step's end.
  - Home: One follows him. Checks: 10879 in m+95..m+120, mark b; the quest log's 8447 complete in b+10..b+60, mark k; `.quest status
    8447` "[COMPLETE]" at k+1; wire `gone 11832` then `seen 11832` in k-1..k+4; at k+3 `.gps` with him selected within 5 yd of
    (7848.3, -2216.35) and `.npc info` "npcFlags: 2." (WL6). Turn-in (not judged): One turns 8447 in.
- **mg-nightmare** (Remulos 42340, Eranikus 15491, the phantasms 15629, Tyrande 15633, the priestesses 15634). Lead faction: One
  (Alliance), because 8736 has no race gate and Remulos is neutral.
  - Setup: as the rules, `.go creature 42340`; `[setup]` `quests_rewarded = [8735]`, `quests_absent = [8736]`; premise
    "npcFlags: 2." and "Faction: 635."; no 15491 within 200 yd (if one is left from an earlier run: `.die` on it, recorded). A
    forbid wire `seen 15491` over the Setup with a `gps_probe`.
  - Accept: `trtwatch()`; One accepts 8736 (`trtaccept`), mark acc. Checks: "npcFlags: 0." at acc+1 (NM1); 11282 in acc..acc+5
    (NM1); 11283 in acc+15..acc+25, mark p1, and "Faction: 1254." at p1+1 (NM2).
  - Stand: One follows Remulos. Checks: `.gps` with him selected within 5 yd of (7928.52, -2625.95) in p1+20..p1+150, mark s (NM3,
    the time recorded); 11290, 11291, 11292 in s..s+35 (NM4).
  - Rift: Checks: the 25813 cast line in s+25..s+50 and wire `seen 15491` within 12 s of it, mark e (NM5, SP1); 11030, 11293, 11296,
    11294, 11295, 11297, 11298 in e..e+75 (NM7); 11300 in e+60..e+90, mark f, and a wire move of 15491 in f..f+15 (NM8, recorded).
    The eyes: a shot of Eranikus over the lake at e+5.
  - House: One follows him. Checks: 11301, 11299, 11302 in f+20..f+80, mark h at 11302 (NM9); `.gps` within 5 yd of (7835.45,
    -2571.1) at h+1. One then stands at (7850.0, -2570.0) (open ground between the house and warden 42388, 15 yd from Remulos).
  - Waves: Checks: 11304 and four wire `seen 15629` in h+3..h+10, mark w1 (NM10); `attack start by 15629 on ` in w1..w1+10. FALLBACK
    "shade-clear": at w1+8, `.aoedamage 60000 45`; then, for each later wave, at every new `seen 15629` group (read in a 1 s poll) wait
    5 s and `.aoedamage 60000 45` again; if a phantasm is still alive 10 s later, `.go xyz` to its spot (3, 4 or 5) and repeat. Count
    "Nightmare Phantasm dies." lines and the FALLBACK's uses (both recorded). Checks: 44 `seen 15629` and 18 `seen 15495` in
    w1..w1+330, the tenth wave's mark w10 (NM11); deaths equal sightings, less any `gone` without a death (NM13, recorded). `gps_probe`
    before the step's end.
  - Landing: Checks: 11305 in w10+5..w10+60, mark l; `attack start by 15491 on ` in l..l+5 (NM14); in l..l+20 the combat log names
    Acid Breath, Noxious Breath and Shadow Bolt Volley (ER1); Remulos's heal or Starfire line in w1..l+20 (NM15). One does not swing.
  - Fight: at l+6, `TargetByName('Eranikus, Tyrant of the Dream')` and the FALLBACK "rift-damage" `.damage 470000` (to about 81.6 %),
    mark d1. Checks: 11306 and wire `seen 15633` and 11309 in d1..d1+3 (ER3); seven wire `seen 15634` in d1..d1+4 (ER4); 11317 and
    the Mass Healing line in d1+10..d1+70, mark ty (ER5); 11310 in ty..ty+20 (ER11). At ty+21 `.damage 1600000` (to about 18.9 %),
    mark d2. Checks: 11306, 11314, 11311, 11312, 11315, 11316 in this order in d2..d2+10 (ER6, ER7), mark rd at 11316; `.quest
    status 8736` "[COMPLETE]" at rd+2 and the quest log's 8736 complete (ER7). Remulos's health at d1 and d2 recorded (`.npc
    info`).
  - Redemption: Checks: 11319, 11320, 11323, 11324, 11326, 11327 in rd+3..rd+90 in order; the 25846 cast line; wire `gone 15633` and
    `gone 15491` in rd+30..rd+100, mark g (ER8); any "<error>" system line recorded (ER9).
  - Outro: Checks: 11303 and 11329 in g-5..g+10; wire `gone 11832` in g..g+12 (OT1). `gps_probe` before the step's end. Cleanup (not
    judged): `.respawn` near the shrine; One abandons 8736 (or turns it in after the respawn).
- **mg-remulos-fail** (Remulos 42340). Lead faction: One (Alliance), the same reason.
  - Setup: as mg-nightmare's; `quests_rewarded = [8735, 8446]`, `quests_absent = [8736, 8447]`; if Remulos is gone, `.respawn`
    (recorded).
  - Death: One accepts 8736, mark acc; 11283 in acc+15..acc+25, mark p1 (NM2); at p1+2, with Remulos selected, `.die` (GM: the stand-in
    for a killing blow; the subject is the fail path), mark k. Checks: `.quest status 8736` "[FAILED]" at k+2 and the quest log's 8736
    failed (NF1); a forbid wire `seen 15491` in acc..k+10 with a `gps_probe`. Then `.respawn` with him dead (recorded) and the premise
    "npcFlags: 2." at k+15. Cleanup: One abandons 8736.
  - Lost: One accepts 8447, mark a2; 10866 in a2..a2+3; at a2+2 One runs (trt walk, run mode) to the Great Bear Spirit (8060.0,
    -2290.0), about 220 yd east, mark l at arrival (`.go creature 42356` as the FALLBACK, recorded). Checks: `.quest status 8447`
    "[FAILED]" in l..l+20, mark f (WL8); wire `gone 11832` in a2+5..f+5 (WL8, `DisappearAndDie`). Forbid 10867 in a2..f (he never
    reaches the lake call); `gps_probe` before the step's end. Cleanup: `.go creature 42340`, `.respawn`, One abandons 8447.

## 6. Open checks (the lab, read-only)

Ten points (nine SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 3, 4 and 5 decide whether a world can run the cards.

1. The templates (W2, 1.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_min`, `faction`, `npc_flags`, `unit_flags`, `speed_walk`, `speed_run`, `gossip_menu_id`, `spell_list_id`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (11832, 11956, 15491, 15629, 15633, 15634, 15362, 15495, 11822, 11802);
   ```
   Expected: as `w0510`.
2. The spawns (1.2, 1.11):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `movement_type` FROM `creature` WHERE `id` IN (11832, 11956, 15491, 15629, 15633, 15634, 15362, 15495);
   SELECT `guid`, `position_x`, `position_y` FROM `creature` WHERE `id` = 11822 AND `map` = 1 AND `position_x` BETWEEN 7780 AND 7980 AND `position_y` BETWEEN -2640 AND -2480;
   ```
   Expected: 42340, 42356 and the Silithus priestesses only; the six wardens of `cre` by the house.
3. The path (NM1-NM9):
   ```sql
   SELECT COUNT(*), SUM(`waittime`) FROM `script_waypoint` WHERE `entry` = 11832;
   SELECT `pointid`, `location_x`, `location_y`, `location_z`, `waittime` FROM `script_waypoint` WHERE `entry` = 11832 AND (`waittime` > 0 OR `pointid` IN (0, 12, 13, 25, 28, 31, 32));
   ```
   Expected: 33 points, the waits of `swp`.
4. The quests (Q1-Q4, 4.1):
   ```sql
   SELECT `entry`, `Title`, `RequiredClasses`, `RequiredRaces`, `Type`, `QuestFlags`, `SpecialFlags`, `PrevQuestId`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (5921, 5929, 5930, 8446, 8447, 8735, 8736, 41340, 41341, 41342);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (5929, 5930, 8447, 8736, 41342);
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (5929, 5930, 8447, 8736, 41342);
   ```
   Expected: as `w0507`, `w0516`, `rel` (8447 `StartScript` 8447; the rest 0).
5. Nothing else scripts them, and R1's ids are free (D1-D8):
   ```sql
   SELECT `id` FROM `quest_start_scripts` WHERE `id` IN (8447, 8736);
   SELECT `id` FROM `quest_end_scripts` WHERE `id` = 41342;
   SELECT `entry`, `text_id` FROM `gossip_menu` WHERE `text_id` IN (4718, 4719, 4721, 4733, 4734, 4735) OR `entry` BETWEEN 5501201 AND 5501299;
   SELECT COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 5501201 AND 5501299;
   SELECT COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 5501201 AND 5501299;
   SELECT COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 5501201 AND 5501299 OR `creature_id` IN (11832, 11956, 15491, 15633, 15495);
   SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` IN (11832, 15633);
   SELECT `condition_entry`, `type`, `value1`, `value2`, `flags` FROM `conditions` WHERE `condition_entry` IN (230121, 9420001, 9420015);
   ```
   Expected: none; none; none; 0; 0; 0; 0; 230121 and 9420001 = `SCRIPT_LOADED` (62), 9420015 = the AND of `zqd`.
6. The texts (every line the cards read):
   ```sql
   SELECT `entry`, `chat_type`, `language_id`, LEFT(`male_text`, 40) FROM `broadcast_text` WHERE `entry` IN (7437, 7438, 7439, 7441, 7442, 7443, 7444, 7445, 7446, 7447, 10866, 10867, 10868, 10869, 10870, 10871, 10872, 10873, 10874, 10876, 10877, 10878, 10879, 11030, 11282, 11283, 11290, 11291, 11292, 11293, 11294, 11295, 11296, 11297, 11298, 11299, 11300, 11301, 11302, 11303, 11304, 11305, 11306, 11309, 11310, 11311, 11312, 11313, 11314, 11315, 11316, 11317, 11319, 11320, 11323, 11324, 11326, 11327, 11329, 30226);
   SELECT `entry` FROM `mangos_string` WHERE `entry` = 11313;
   ```
   Expected: all present (say, yell or emote as their names); no `mangos_string` 11313 (D9).
7. The pages (GB1-GB3, R1's gossip rule):
   ```sql
   SELECT `ID`, `BroadcastTextID0`, `Probability0` FROM `npc_text` WHERE `ID` IN (4718, 4719, 4721, 4733, 4734, 4735);
   ```
   Expected: as `nt`.
8. 25813 (NM5, SP1, D5):
   ```sql
   SELECT `entry`, `effect1`, `effect2`, `effectImplicitTargetA2`, `castingTimeIndex` FROM `spell_template` WHERE `entry` = 25813;
   SELECT `id`, `command`, `datalong`, `condition_id` FROM `spell_scripts` WHERE `id` = 25813;
   ```
   Expected: as `zqd`.
9. The fighters' own rows and the event's neighbours (NM11, ER4, 1.2):
   ```sql
   SELECT `id`, `creature_id`, `event_type`, `action1_script` FROM `creature_ai_events` WHERE `creature_id` IN (15629, 15634, 11822);
   SELECT * FROM `creature_spells` WHERE `entry` IN (156290, 118220);
   SELECT `guid`, `id` FROM `game_event_creature` gec JOIN `creature` c USING (`guid`) WHERE c.`id` = 15466;
   SELECT `entry`, `start_time`, `occurence`, `length` FROM `game_event` WHERE `entry` IN (SELECT `event` FROM `game_event_creature` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `id` = 15466));
   ```
   Expected: 1562901, 1562911 and the warden's; the Minions of Omen in the Lunar Festival only (inactive in November).
10. Config and log (W1, D9, D12): in each world's last startup log the module line (`ldr:21` on a C++ world; `ldr:17` or none on a
   rows world) and any line naming the scripts: `grep -n -E "mod-zone-moonglade|npc_keeper_remulos|boss_eranikus|npc_great_bear_spirit|Waypoint out of order|11313" Server.log DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. **The timeline:** the times of 11283, the arrival at the stand, 25813, 11300, 11302, each wave, 11305; set the windows from the
   first C++ run (by reading about 7.5 minutes from the accept to the landing) and the card's timeout (about 900 s).
2. **The FALLBACKs:** whether `.aoedamage 60000 45` reaches every phantasm of a wave from One's spot (the random spots 4 and 5 are 95
   and 130 yd from the house), whether it leaves Remulos, the defenders and the hovering Eranikus untouched (friendly or
   unattackable), and whether `.damage 470000` / `.damage 1600000` land as one blow each. Record each FALLBACK's count.
3. **The wardens:** whether the Moonglade Wardens by the shade spots fight the phantasms and Eranikus, and their deaths.
4. **The error log:** on a C++ world, the "Waypoint out of order for <#11832 - Keeper Remulos>: <5> instead of <0>." line at the
   end of 8447 (WL10): confirm it and allow exactly that line in mg-legends's `forbid_err`; the DB error for `mangos_string` 11313.
5. **Remulos's health:** at the landing, d1 and d2 (Eranikus hits about 2 k a swing plus breaths); if he risks death before rd,
   move d1 earlier.
6. **The texts:** the monster-say and monster-yell records as One hears them (speaker names, the emotes 11296, 11298, 11319), the
   bear's pages and options; drop "unverified".
7. **The waves:** the composition per wave (4 / 5), the defenders' spots, any phantasm `gone` alive (NM13).
8. **Tyrande:** her run from (7955.83, -2369.38) to the heal spot (about 200 yd), the 11317 time, the absolution 11310.
9. **The "<error>" line:** whether the benilla client shows the world text as a system line (ER9).
10. `.npc aiinfo`'s class strings per world (namespace `mod_zone_moonglade`) and the EscortAI lines before, during and after each
    escort.

## 8. Coverage check (Opus, 2026-11-16)

Independent inventory of the module (3 names, 7 hooks, 1501 + 22 lines of C++, the README and the conf) against the world rows on
fork/1181dev 2f235bcb9 and the escort base.

### 8.1 Every row to its card

Read by a card: W2 (all); GB1-GB5 (mg-bear); QR1, WL1, WL2, WL3, WL4, WL6, WL7 (mg-legends); NM1, NM3, NM4, NM5, NM7, NM8, NM9,
NM10, NM11, NM14, NM15, ER1, ER3, ER4, ER5, ER6, ER7, ER8, ER11, OT1, SP1 (mg-nightmare); NM2 (mg-nightmare, mg-remulos-fail); NF1,
WL8 (mg-remulos-fail).

No card: M: W1 (log read, 6.10); E: GB6, RM4, NM16, NF3, Q1-Q4, SP2, N1-N8; U: W3, RM1, RM2, RM3, NM6, NM13, ER2, ER9, ER10, ER12,
NF2, WL5, WL9, WL10, Q5.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/mg-module`); none changes what a card judges, and each needs a
decision before any change (the C++ is the reference until proven wrong).

1. **Medium.** `mg:232`, `mg:1028`: `m_idQuestActive` is a file-scope global, set by the accept of **any** quest Remulos gives
   (8735, 8741, 41341, the druid quests ...) by any player. While 8736 runs, such an accept turns off the waves, the transition and
   the outro (`mg:532`) and Eranikus's credit path stays; while 8447 runs, it freezes the walk and dialog (`mg:718`) until the lost
   check. Fix: a member of the AI, set only for 8447 / 8736 and only when `Start` took.
2. **Low.** `mg:906-931`: the timer-5 block is written twice, so the timer runs down twice per tick and whichever block crosses
   zero first fires: Malfurion's 10873 or Remulos's 10874, never both, about 5 s after 10872. Fix: one block per line (10873 at 10 s,
   then 10874, then 10876).
3. **Low.** `mg:1300`: `sWorld.SendWorldText(11313, ...)` reads `mangos_string` 11313, which does not exist: every player on the
   server gets "<error>" and a DB error is logged. Fix: send broadcast 11313 as a zone-wide emote (`DoScriptText` to the zone) or
   add the string.
4. **Low.** `mg:1341`: a C-style cast of Remulos's AI to `npc_keeper_remulosAI*`; if he runs another AI it is undefined behaviour.
   Fix: `dynamic_cast` and a null check.
5. **Low.** `mg:382-411`: Remulos's `JustDied` skips `npc_escortAI::JustDied`: no `GroupEventFailHappens` (group members keep 8736
   / 8447 open), the escorting guid stays set; the 8736 outro never calls `Stop`. Fix: call the base and fail the group.
6. **Low.** `mg:1157-1166`: if Eranikus evades above 20 % (his threat list empties while Remulos lives, e.g. an unreachable spot),
   he, Tyrande and the priestesses vanish but Remulos stays paused at point 31 with no quest giver flag and no lost check (8736's
   max distance is 0): nobody can take any Remulos quest until he dies or the server restarts. Fix: on that branch fail 8736 and
   reset Remulos.
7. **Trivial.** `mg:836-975`: each Malfurion line is gated on his existence; if he is gone the sequence stalls until the lost check.
   He lives 96 s and the last step needs him at about 84 s, so only a lag of 12 s or more reaches it. Fix: skip a missing speaker.
8. **Trivial.** `mg:992`, `esc:419-424`: 8447 uses the escort only for its lost check, so the walk home with point id 5 ends within
   10 yd of escort waypoint 0 and logs "Waypoint out of order" on every success. Fix: a point id outside the path, or `Stop()`
   before the walk home.
9. **Trivial.** `mg:400`, `mg:520`: the faction is restored to 996, not the template's 635; he despawns 3 s later (outro) or is dead
   (fail), so nothing sees it. Fix: restore the template faction.
10. **Trivial.** `boss_eranikusAI` has no `JustDied`: killed from 20 % or more in one tick he gives no credit and no redemption, and
    Remulos stays paused as in item 6. Fix: treat a death like the 20 % step.
11. **Trivial.** `mg:556-575`, `mg:625-635`: the comment says three shades inside the house, `MAX_SHADOWS` 4 puts the fourth at spot
    3 outside; the defenders appear at the last random shade spot; `m_idQuestActive` is never cleared after an 8736 success. No
    effect. Fix: comments and a reset.
12. **Doc.** `mg:17-31`, `readme:15`: the header names quests 30, 272, druid flight paths and two NPC scripts with no code here; the
    README's "the core gives the creatures their `ai_name`" leaves out that Remulos, the bear and Eranikus have `ai_name` '', so an
    unloaded module makes 5929, 5930, 8447 and 8736 impossible. Fix: say so, and name R1 once it exists.

Rows defects: **1**, in one rows wip package `mg-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). The ids:
**5501201-5501299**, the block planned for Moonglade. Checked: `git grep -E "\b55012[0-9]{2}\b"` finds nothing in `sql/`,
`modules/` or `src/` on fork/1181dev; no `test-cases/*/SHEET.md` on tc/cards-new-way claims it (the nearest claims are Stormwind City's
5501101-5501199 below and nothing above); every id stays below 16777215 (`generic_scripts.id`, `condition_entry` and
`gossip_menu.entry` are mediumint). The quest scripts use the quests' own numbers: `quest_start_scripts` **8447** and **8736**,
`quest_end_scripts` **41342**; none of 8447, 8736, 41342, 5929 or 5930 has a row in either table on fork/1181dev. Inside the block:
conditions 5501201-5501219; gossip menus 5501201-5501204 and gossip script 5501205; the 8736 map event **5501220**, its failure script
5501221 and generic scripts 5501222-5501249; `creature_ai_events` / `creature_ai_scripts` 5501250-5501279; the 8447 map event
**5501280**, its failure script 5501281 and generic scripts 5501282-5501299. One dated update in `sql/database_updates/world/` (the
next free stamp at build time), a copy in `sql/d6/moonglade_as_rows.sql` and its restore file; each id deleted before it is inserted,
each statement guarded by `WHERE EXISTS` on the template's `script_name`, the template updates by `ai_name = ''` / `gossip_menu_id =
0`, the quest updates by `StartScript` / `CompleteScript`, the shared conditions by `INSERT IGNORE`. Every script ends first on the
shared 230121 (`SCRIPT_LOADED` on the source: "the C++ runs"), so it is inert on a C++ world. Described in prose; the SQL is the wip
step's. Models: `sql/d6/loch_modan_as_rows.sql` and the Westfall plan (an escort started at a quest accept, its summons, its lines).

- **R1 (high): the module has no rows** (D1-D4, D6-D8; D15-D17 per their decisions). The package:
  1. **The bear**: 11956 gets `gossip_menu_id` 5501201 (inert on a C++ world: the C++ hello answers first). Menu 5501201 has two page
     rows, both with existing pages (`nt`): 4719 under condition 5501203 (5929 or 5930 taken and incomplete: an OR of 5501201 =
     `QUESTTAKEN` 9 for 5929 and 5501202 for 5930, a wip check of the incomplete-only value) and 4718 under its negation 5501204.
     Option 0 (broadcast 7439) under 5501203 opens menu 5501202 (page 4721, option 7442) -> 5501203 (4733, 7444) -> 5501204 (4734,
     7446), whose option ends on page 4735 with gossip script 5501205: QUEST_EXPLORED 7 for 5929 and for 5930, each under its own
     condition. The quest list shows on the 4718 page as the C++ (`PrepareQuestMenu`); on the 4719 page the core may also list the
     bear's quests (a wip check; the C++ shows none). `scripts/rows_lint.py` checks the pages.
  2. **41342**: `CompleteScript` 41342; `quest_end_scripts` 41342: end on 230121; YELL broadcast 30226; emote talk (QR1).
  3. **8736's start** (`StartScript` 8736): end on 230121; end while 5501220 runs; remove the quest giver flag; START_MAP_EVENT 61
     5501220 (no time limit) with the failure condition "Remulos dead" and failure script 5501221 (no distance rule: NF3, D14);
     walk; the walk rate (D17, a wip check); START_WAYPOINTS 60 on `creature_movement_template` 11832 = `swp` points 0-32 copied
     with their waits, the first move after 2500 ms.
  4. **The path events** (EventAI MOVEMENT_INFORM on 11832 under "5501220 runs"): point 0 text 11282 to the starter; point 1 faction
     1254 and 11283; 13-15 the intro lines; 16 CAST 25813 on himself (the `zqd` spell script summons Eranikus on a rows world: no
     second summon row); 17-23 the lines, Eranikus's by a buddy search for 15491 within 100 yd; 24 11300 and Eranikus MOVE_TO the
     flight point facing Remulos; 28 11301, 29 11299, 30 11302 and the wave script.
  5. **Eranikus on summon** (EventAI JUST_SPAWNED / summoned on 15491, `ai_name` 'EventAI'): the hover aura 17131, fly, the
     unattackable flag, MOVE_TO his spawn.
  6. **The waves** (5501222-5501240): wave 1 at +5 s: four 15629 at spots 0-3 (dead despawn), 11304 by Eranikus, each attacks
     Remulos; waves 2-10 by delays 15 s, then a random pick among 25, 30 and 35 s (START_SCRIPT 39 with chances, D16), the odd /
     even compositions of `mg:576-620` at a random spot 3-5 (three spot scripts) or near the starter, with their despawn timers, and
     two 15495 per wave (60 s out of combat).
  7. **The landing** (after wave 10): Eranikus MOVE_TO the combat point, remove 17131; at arrival land (fly off, emote, 11305);
     1 s later the unattackable flag off and ATTACK_START on Remulos; Remulos goes on to point 31 (his waypoints resume).
  8. **Remulos's fight** (EventAI on 11832 under 5501220, in combat): a friendly-missing-health event every 10 s casting Healing
     Touch, Regrowth or Rejuvenation; Starfire on a random foe every 20 s.
  9. **Eranikus's fight** (EventAI on 15491): Acid Breath every 15 s, Noxious Breath every 30 s, Volley every 25 s, no combat
     movement; KILLED_UNIT player 11027; health events 85 (11306, summon Tyrande 15633 at her spawn, corpse despawn, her 11309 and
     her run by `creature_movement_template` 15633 or MOVE_TO steps), 83 (seven 15634 near her spawn, faction 495, run and attack
     him), 75, 35, 31 (Tyrande 11311), 27 (Tyrande 11312), 25, 20 (11316 and the redemption script); Tyrande at the heal spot
     11317, dismount, Mass Healing; her absolution 23017 and 11310.
  10. **The redemption** (a generic script from the 20 % event): combat stop for him and Remulos; START_SCRIPT_FOR_ALL 68 within
      200 yd running QUEST_EXPLORED 7 for 8736 on each living player (ER7); despawn the priestesses; faction 35, unattackable; then
      by delays: Tyrande kneels and 11319; the redeem emote as broadcast 11313 to the zone (DECISIONS 3, not the "<error>"); he lies
      down; 11320; CAST 25846; stand and MOVE_TO the redeemed point; 11323, 11324, 11326, 11327; Tyrande despawns in 9 s; he bows
      and despawns in 2 s; the outro.
  11. **The outro**: QUEST_EXPLORED again within 200 yd; the summons despawned; 11303; 3 s; 11329; Remulos home and despawned with
      his spawn's respawn (D13); END_MAP_EVENT 62 5501220 in success.
  12. **The failure script 5501221**: FAIL_QUEST 70 for 8736 on the starter (DECISIONS 4); Eranikus despawned (he was above 20 %)
      with Tyrande and the priestesses; the phantasms and defenders despawned.
  13. **8447's start** (`StartScript` 8447, already set): end on 230121; end while 5501280 runs; remove the quest giver flag;
      10866 to the starter; START_MAP_EVENT 5501280 with the failure condition "the starter dead, or beyond 100 yd while Remulos is
      out of combat, or without 8447" (the Westfall shape with a quest-held term) and failure script 5501281; then the walk (MOVE_TO
      points 0-4 by delays 3, 7, 9, 8, 5 s), 10867, CAST 25004, SUMMON 15362 at the lake for 96 s, the dialog by delays with
      Malfurion's lines by a buddy search (10873 and 10874 both, per DECISIONS 2), 10879, the walk home, and 11 s later
      QUEST_EXPLORED 7 for 8447 with the group (`datalong3` 1), the quest giver flag, despawn and respawn, END_MAP_EVENT 62 in
      success.
  14. **The failure script 5501281**: FAIL_QUEST 70 for 8447 (DECISIONS 4); Malfurion despawned; Remulos despawned with his spawn's
      respawn (the C++ `DisappearAndDie`).
  15. **Wip checks**: the inform keys; the `QUESTTAKEN` value for "incomplete"; whether a rows gossip on the 4719 page lists quests;
      the walk-rate command; START_SCRIPT_FOR_ALL's range and target; that on i1 none of the scripts runs (230121 ends them all) and
      the zone-dummy 25813 rows stay off there.
  - Not copied: module defects 1, 3 (as the C++; DECISIONS 3), 5, 6, 8, 10 and 11 (R1's map events give each event its own state,
    and a rows death ends the map event); item 2 per DECISIONS 2.
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for Remulos and Eranikus; the four cards turn green with the
  same windows and their R1 `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | GB1 on a quest list or no option; GB3 on a missing page; GB4 / GB5 on no credit; QR1 on no 30226; WL1 / NM1 on "npcFlags: 2." (rows today); WL2 / NM3 on no arrival; WL3 / NM5 on no summon; WL4 / NM7 / NM9 on a missing line; WL6 on no credit or no blink; WL8 / NF1 on no fail; NM10 / NM11 on fewer phantasms; NM14 on no landing; ER1 on a missing spell; ER3-ER8 on a missing summon, line or credit; OT1 on Remulos staying |
| 2. GM-set vs played | played: the accepts, the turn-ins, the bear's options, the follows, the run away; GM-set: the hops, god mode, the reads, `.quest add` 5929 / 5930 / 41342, `.quest complete` 41342, the FALLBACKs (`.aoedamage`, `.damage`, `.die`, `.respawn`, `.go`) |
| 3. places a player cannot reach | none: the shrine, the stand, the house, the lake shore and the bear are open ground |
| 4. which world | `.npc aiinfo` of Remulos or the bear (W2) in each card's Setup |
| 5. shortcut kills | `.aoedamage` on the phantasms (shade-clear) and `.damage` on Eranikus (rift-damage): named FALLBACKs, counted; `.die` on Remulos in mg-remulos-fail (the subject is the fail, not the kill) |
| 6. anchored windows | `q1`, `h1`, `c4`, `r`, `acc`, `p1`, `p4`, `t`, `m`, `b`, `k`, `s`, `e`, `f`, `h`, `w1`, `w10`, `l`, `d1`, `ty`, `d2`, `rd`, `g`, `a2`, `f`; each set by the act and inside its step; clock windows where a mode may stay silent |
| 7. scaled | none (the full path, the waits and the waves are played) |
| 8. what the card does not see | the E and U rows (section 3); Eranikus's hover and flags (recorded); the "<error>" line (recorded) |
| 9. console errors | `forbid_err` from Setup; on C++ the one WL10 line in mg-legends allowed; the 11313 DB error in mg-nightmare recorded |
| 10. staleness | `depends` = `core:modules/mod-zone-moonglade/`, `rows:<stamp of mg-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop, the premises, `.god on`, the W2 reads, the quests by `[setup]`; no clear (nothing hostile near) |
| 12. the lead's faction | One (Alliance): neutral zone, no race gate on 8447 / 8736 / 41342, 5929 / 5930 by GM (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The bear's Horde half (GB5).
   - Default: One plays 5930 too, put on him by `.quest add` (the branch reads the quest status, not the faction); no Horde card.
   - Alternative: a second card mg-bear-horde played by Orko (Horde content by faction), the same steps.
2. 10873 / 10874 (module defect 2, WL5, D11).
   - Default: fix the module (one block per line: 10873, then 10874, then 10876) and R1 says both; WL4 then reads both.
   - Alternative: keep the C++ (one of the two, about 5 s) and R1 picks one at random the same way.
3. The redeem world text (module defect 3, ER9, D9).
   - Default: fix the module to send broadcast 11313 as a zone emote, and R1 the same.
   - Alternative: add `mangos_string` 11313 with the text (world-wide as before WotLK) and R1 a world text too.
4. The fails and the group (module defect 5, NF2, D15).
   - Default: R1 copies the C++: only the escort player fails; the group stays a U row.
   - Alternative: fix the module (call the base `JustDied`) and R1 fails the group (`GroupEventFailHappens`).
5. A lab knob for mg-nightmare.
   - Default: none; the card runs the full ~12 minutes with a 900 s timeout.
   - Alternative: a lab overlay that scales `script_waypoint` 11832's waits (and R1's copy) by one half on every lab world,
     flagged tested-scaled.
6. The z6 step 4 (25813).
   - Default: retire it when mg-nightmare is green once on each mode (NM5 / SP1 read the same summon from Remulos's own cast).
   - Alternative: keep it as the short GM check of the rows spell script.
7. Module defects 1, 4, 6-12.
   - Default: notes; R1 does not copy them (its map events keep each event's own state); the cards play solo and never meet them.
   - Alternative: fix the module on `fix/mg-module` and re-run the four cards on the C++ worlds.

## Counts

70 mechanic rows: M 38, E 17, U 15. 37 of the 38 M are read by a card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (38) | W1, W2, GB1, GB2, GB3, GB4, GB5, QR1, NM1, NM2, NM3, NM4, NM5, NM7, NM8, NM9, NM10, NM11, NM14, NM15, ER1, ER3, ER4, ER5, ER6, ER7, ER8, ER11, OT1, NF1, WL1, WL2, WL3, WL4, WL6, WL7, WL8, SP1 |
| E (17) | GB6, RM4, NM16, NF3, Q1, Q2, Q3, Q4, SP2, N1, N2, N3, N4, N5, N6, N7, N8 |
| U (15) | W3, RM1, RM2, RM3, NM6, NM13, ER2, ER9, ER10, ER12, NF2, WL5, WL9, WL10, Q5 |

D: 17:

| Class | Count | D |
|---|---|---|
| rows wrong | 7 | D1, D2, D3, D4, D6, D7, D8 |
| module wrong | 4 | D9, D10, D11, D12 |
| open | 3 | D15, D16, D17 |
| equal on both | 3 | D5, D13, D14 |

Module defects: 12 items: medium 1 (item 1), low 5 (items 2-6), trivial 5 (items 7-11), doc 1 (item 12). Rows defects: 1 (R1 high).
Rows wip: **needed** (R1, one package `mg-rows`, ids 5501201-5501299, map events 5501220 and 5501280, quest start scripts 8447 and
8736, quest end script 41342).

Old cards: the z6 step 4 (25813): keep, retire when mg-nightmare is green (DECISIONS 6); the flat a40, a40c, ar06: keep, not this
module's; st-malfurion: keep, overlap noted.

Open checks: 10 (6.1-6.10).

New cards: 4, all led by One (Alliance):

| Folder | Cards |
|---|---|
| `Great-Bear-Spirit` | mg-bear |
| `Keeper-Remulos` | mg-legends, mg-nightmare, mg-remulos-fail |
