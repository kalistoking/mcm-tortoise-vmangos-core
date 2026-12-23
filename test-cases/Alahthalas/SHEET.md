# Alah'thalas (maps 0 and 1, the high elf content): the audit sheet

Opus 5.5, 2026-11-15 (the coverage check of the zone module). Same structure as `test-cases/Westfall/SHEET.md` and
`test-cases/Tanaris/SHEET.md`; the summon models are the Westfall waves and the Tanaris landmark, the GO gossip model is the
Tanaris panels. the owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards;
measure the C++ first, then make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven
wrong). Row ids (SV4, FS6 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of
section 1.8.

It covers the whole module `modules/mod-zone-alahthalas`: **seven registered names** (`al:709-752`), a helper and two dead bits:
- `go_sacred_water` (GO 2010815 Bowl of Sacred Water outside Dire Maul, quest 40382 "Sacred Waters of Eldre'thalas", the only
  live quest of the module): a gossip hook and a select hook (`al:21-143`). The select summons an invisible controller and a
  Vestia Moonspear 60666 who walks to the bowl and channels for 103 s while three Furious Ogres 60430 (at 15, 30 and 45 s) and
  Tu'whak 60431 (at 60 s) come at the player; at 103 s she kneels, says her last line, and the player (and every member of his
  group, anywhere) gets the kill credit 60318 that completes 40382.
- `DoAfterTime` (`al:7-11`): the helper that runs the 103 s credit on the **player's own** event queue.
- `go_felstone` (GO 2010883 Corrupted Felstone in north Ashenvale, quest 40377 "[DEPRECATED] Breaking the Felstar"),
  `npc_triggerQuest40377` (the trigger 604250 beside it) and `npc_dralox_felstar` (60425): a gossip starts three waves (two
  Felstone Guardians, two more, then the satyr Dra'lox Felstar); while Dra'lox is between 75 and 50 % health three Summoned
  Guardians 60429 come to help; his death line, his horn 60148 for the quest, the helpers' farewell.
- `npc_bolvar` (Bolvar 1748, Stormwind), `npc_tyrande` (Tyrande 7999, Darnassus) and `npc_alunasha` (Moon Priestess Alunasha
  60435, Alah'thalas): quest-rewarded hooks for 40379, 40383 and 40384 that play timed shows (4, 16 and 3 lines, summoned
  Vereesa Windrunner 60667, Vestia 60666 and a Tyrande copy 60669, moonwell objects). **All three quests and 40377 have no giver
  and no ender** (the deprecated-quest patch `dep` deleted their relations): the shows and the Felstone are dead content today.
- Dead: the comment header `npc_triggerQuest5321` (`al:178-180`, a copy-paste leftover above the 40377 trigger; the real
  `npc_triggerQuest5321` is registered by `mod-zone-darkshore`), and the enum values `GO_IVENT_TRIGGER_1/2` 2010698 / 2010699
  (`al:152-153`), never used. No struct lacks its registered name.

With them, the base data those hooks lean on: the templates, spawns, quests, relations, the horn's loot, the ogres' own AI and
spell lists, and the two Vestias (7878 gives and ends 40382 at Feathermoon; 60666 is the summon).

**Count:** 54 mechanic rows: M 23, E 13, U 18 (22 M read by a new card; W1 is a log read for the lab). **Cards: 2** new (`at-`
prefix, none exist): at-sacred-water and at-felstone. No old card covers the module. **Rows today** (fork/1181dev
**639ae9371**, the base world and every dated update; the module unchanged since bfc12d0a1): the two GOs have `data3` 0 and no
`gameobject_use_generic_script`; no quest of the module has a `StartScript` or `CompleteScript`; nothing names 2010815, 2010883,
60425-60431, 60666, 604250, 40377-40384 in `creature_ai_events`, `gossip_menu`, `generic_scripts` or any script table, `sql/d6`
or the wip folders; none of the module's 41 literal strings is a `broadcast_text`; npc text 100304 (both gossips) does not exist.
On a rows world **40382 can never be completed** and the Felstone does nothing. **A rows wip package is needed** (R1, section
8.2; free ids **5500101-5500199**, the block for Alah'thalas; map event 5500195; quest end scripts 40379, 40383 and 40384 under
the quests' own ids only if DECISIONS 1 copies the shows). **D: 12** (rows wrong 2, open 3, module wrong 3, accepted 0, equal
on both 4). **Module defects: 14 items** (low 7, trivial 6, doc 1). **Rows defects: 1** (R1 high). **Lead faction (4.1):** both
cards play **One** (every quest of the module is races 589, Alliance only; the NPCs are Darnassus, Stormwind and Silvermoon
remnant factions).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-alahthalas/` on fork/1181dev **639ae9371**, read by `git show`. This worktree is tc/at-sheet off
  fork/tc/cards-new-way. 752 + 22 lines of C++, the README and the conf:
  - `al` = `src/alahthalas.cpp` (752):
    - `al:7-11` `DoAfterTime(Player*, ms, f)`: `player->m_Events.AddEvent(new LambdaBasicEvent ...)`. The event sits on the
      player's own queue; `Unit::CleanupsBeforeDelete` kills that queue at logout (`unit:8986`), so the captured `Player*`
      never dangles, but the credit is lost.
    - `al:13-19` the enum: Vestia 60666, Furious Ogre 60430, Tu'whak 60431, the controller 10.
    - `al:21-35` `GOHello_go_sacred_water`: for 2010815, `return false` when `FindNearestCreature(10, 10.0f, false)` finds
      one (alive = false matches **corpses only**, `gn:1232`: a living controller never matches); with 40382 incomplete and no
      living entry 10 within 40 yd **of the player**, the option "Use Bowl of Sacred Water." (`GOSSIP_ICON_DOT`, `INFO_DEF+1`)
      and `SEND_GOSSIP_MENU(100304)`; always `return true`.
    - `al:37-143` `GOSelect_go_sacred_water` (`INFO_DEF+1`): the same corpse check; the controller 10 at the GO with
      `TEMPSUMMON_TIMED_COMBAT_OR_CORPSE_DESPAWN` 60 s (`al:46`); Vestia 60666 at (-4496.34, 1281.63, 127.91, o 4.25),
      `TEMPSUMMON_TIMED_DESPAWN` 180 s, else the nearest 60666 within 30 yd of the player, else `return false` (`al:48-52`);
      then on Vestia's queue: 5 s `MovePoint` (-4505.66, 1265.37, 127.57) (`al:54-60`); 13 s cast 23017 Arcane Channeling on
      herself and say "This is it, keep me safe!" (`al:62-68`); 31 s and 46 s the same cast with the second and third lines
      (`al:82-86`, `al:93-99`); 100 s cast 1449 Arcane Explosion on herself (`al:110-113`); on the bowl's queue: 15, 30 and
      45 s a Furious Ogre at Vestia's summon point, `TEMPSUMMON_TIMED_OR_CORPSE_DESPAWN` 120 s, `AttackStart` on the ogre's
      `FindNearestHostilePlayer(50)` (`al:70-92`); 60 s Tu'whak the same, his yell "Tu'whak smack tiny people! Leave Tu'whak
      toilet alone!" and the attack (`al:101-109`); on the player's queue (`DoAfterTime`) 103 s: the nearest living 60666 within
      30 yd **of the player** kneels and says "It is done. Please go back to Feathermoon Stronghold. I shall meet you there.";
      `KilledMonster(60318)` for the player and every other group member, **no distance or map check** (`al:114-139`);
      `CLOSE_GOSSIP_MENU`, `return false` (`al:141-142`).
    - `al:145-157` the Felstone enum (60426, 60427, 60425, 40377, 2010883, the unused 2010698 / 2010699, 604250, 60429);
      `al:159-177` the points: wave 1 60426 at (3549.72, -1560.13, 169.80), 60427 at (3558.34, -1567.86, 172.00); wave 2 the
      same points swapped; the last wave three 60429 at (3515.17, -1600.66, 169.37), (3533.07, -1603.13, 172.10), (3526.66,
      -1601.96, 170.83).
    - `npc_triggerQuest40377AI` `al:182-403`: `JustSummoned` `al:250-268` (lists 60426 / 60427 / 60429 by the current wave);
      `SummonedCreatureDespawn` `al:271-298` (wave 1 or 2: the guid out, the next wave when the list is empty; the last wave:
      the guid out; Dra'lox's despawn: `Reset`); `StartEvent` `al:300-312` (in progress, wave 1 with
      `TEMPSUMMON_CORPSE_DESPAWN`, `AttackStart` on the user); `StartSecondWave` `al:314-328` (`FindNearestPlayer(100)` from the
      trigger; the attack only when that player has 40377 incomplete); `StartThirdWave` `al:329-346` (Dra'lox at (3553.80,
      -1561.09, 170.19, 4.09), `TEMPSUMMON_CORPSE_TIMED_DESPAWN` 9 s (0.15 min); with the nearest player within 100 yd and
      40377 incomplete: `AttackStart` and `MonsterSayToPlayer` "Get away from that Felstone! It is crucial to my plans!");
      `StartLastWave` `al:348-370` (three 60429, `TEMPSUMMON_TIMED_OR_CORPSE_DESPAWN` 120 s, attack Dra'lox; the first says "You
      do not stand alone friend! Let's take this creature down!"); `DespawnHelper` `al:372-389` (the first helper says "We will
      warn the Sentinels about the Felstone, go now!"; each `DespawnOrUnsummon(5000)`); `Reset` `al:391-403` (the flags and lists
      cleared, `DespawnHelper`).
    - `al:410-421` `GOHello_go_felstone` (40377 incomplete: "Inspect Felstone." and `SEND_GOSSIP_MENU(100304)`; `return true`);
      `al:423-448` `GOSelect_go_felstone` (the trigger 604250 within 100 yd of the player, its AI by `dynamic_cast`; in
      progress: `SendNotification("Event in progress!")` and `return false` with the gossip left open; else `StartEvent`;
      `CLOSE_GOSSIP_MENU`, `return false`).
    - `npc_dralox_felstarAI` `al:450-485`: `UpdateAI` (with a victim, health above 50 and below 75 %, the trigger in progress
      and in the third wave: `StartLastWave`, once, since it clears the third wave flag; melee); `JustDied` "NO! Thousands of
      years of planning!"; empty `Reset`.
    - `al:487-528` `QuestRewarded_npc_bolvar`: for 40379 and no 60667 within 30 yd of the player: Anduin 1747 within 30 yd of
      Bolvar or `return false`; Vereesa 60667 at (-8443.82, 336.08, 122.16, 5.40) for 50 s or `return false`; Bolvar's
      questgiver flag off; Anduin at 2 s (talk), Vereesa at 15 s (kneel), Anduin at 30 s (applaud), Vereesa at 45 s (talk); the
      flag back at 50 s; `return true` for every quest.
    - `al:530-589` `QuestRewarded_npc_alunasha`: for 40384 and no entry 10 within 50 yd of the player: the controller, Vereesa
      60667 at (4272.49, -2815.05, 82.31) and Tyrande 60669 at (4273.26, -2807.21, 82.31), each 44 s; **then** the citizen 60436
      within 50 yd or `return false`; 4 s her yell, 5 s cast 13236 Nature Channeling, 10 s GOs 2010879 (4 s) and 1000233 (8 s)
      at her +6.05 / -0.31, 14 s GO 2010880 (30 s), 18 s cast 5906 (Shadow Affinity, a passive rank spell), 25 s the citizen's
      say (three lines glued into one), 30 s Vereesa's say; `return true` for every quest.
    - `al:591-707` `QuestRewarded_npc_tyrande`: for 40383 and no entry 10 within 50 yd of the player: **first** her gossip and
      questgiver flags off, then the controller, Vestia 60666 at (9667.24, 2527.82, 1360.00) and Vereesa 60667 at (9671.61,
      2524.67, 1360.00), each 160 s, each failing summon a `return false`; 16 lines at 1, 15, 30, 35, 40, 45, 55, 60, 75, 90,
      100, 115, 125, 130, 145 and 155 s (talk, bow and kneel emotes); the flags back at 155 s; `return true` for every quest.
    - `al:709-752` `AddSC_alahthalas`: `npc_tyrande`, `npc_alunasha`, `npc_bolvar` (`pQuestRewardedNPC`), `go_sacred_water`
      (`pGOHello`, `pGOGossipSelect`), `npc_dralox_felstar` (`GetAI`), `go_felstone` (`pGOHello`, `pGOGossipSelect`),
      `npc_triggerQuest40377` (`GetAI`).
  - `ldr` = `src/mod_zone_alahthalas_loader.cpp` (22): `ldr:15` reads `mod-zone-alahthalas.Enable` (default true); `ldr:17`
    "[mod-zone-alahthalas] disabled by mod-zone-alahthalas.Enable -- no script registered"; `ldr:20` `AddSC_alahthalas()`;
    `ldr:21` "[mod-zone-alahthalas] Alahthalas's scripts registered from the module".
  - the conf: `mod-zone-alahthalas.Enable = 1`. The README says "the core gives the creatures their `ai_name`": true here
    (Dra'lox, the guardians, Vestia 60666, Tyrande, Bolvar and Alunasha are 'EventAI', the trigger 'NullAI').
- **Core** (fork/1181dev 639ae9371):
  - `go` = `src/game/Objects/GameObject.cpp`: `go:1555-1603` `Use` (the `gameobject_use_generic_script` rows from `go:1566`,
    then `go:1601` `if (OnGameObjectUse(...)) return;`, which is `pGOHello`); `go:1641-1650` the questgiver case
    (`OnGossipHello`, i.e. `pGOGossipHello`, not registered here, else `PrepareGossipMenu(questgiver.gossipID)` = `data3`);
    `go:1278-1284` the GM visibility of unspawned objects.
  - `pl` = `src/game/Objects/Player.cpp`: `pl:15211` `RewardQuest`; `pl:15330` `handled = OnQuestRewarded(...)`; `pl:15337` the
    `CompleteScript` only when not handled.
  - `sm` = `src/game/ScriptMgr.cpp`: `sm:4857` `OnGossipHello(GO)`; `sm:4938-4975` `OnGossipSelect(GO)`; `sm:5136-5150`
    `OnQuestRewarded`; `sm:5245-5266` `OnGameObjectUse`.
  - `sc` = `src/game/Maps/ScriptCommands.cpp`: `sc:479-499` `KILL_CREDIT` 8 (the group form is `RewardPlayerAndGroupAtEvent`,
    inside the reward distance; the plain form `KilledMonsterCredit` for the one player).
  - `gn` = `src/game/Maps/GridNotifiers.h`: `gn:1232` `alive = false` matches `IsCorpse()` only; `obj` = `Object.h:1102`
    `FindNearestCreature(entry, range, alive = true)`; `unit:10340` `FindNearestHostilePlayer`; `unit:8986` `KillAllEvents` in
    `CleanupsBeforeDelete`; `cre:2408-2414` (`Creature.cpp`) the `phase_quest_id` visibility (only players with that quest
    rewarded see the creature; a GM in GM mode sees all).
  - `esc` = `src/game/AI/ScriptedEscortAI.cpp`: no escort in this module; `ResetEscort` (`esc:343`, the X-as-Z teleport noted as
    a core defect) is not reached.
- **Rows** (base `sql/base/tw_world_*.sql` and `sql/database_updates/world/`, on 639ae9371):
  - `qt:166-170` (`tw_world_quest_template.sql`), `qr:39` / `ir:39` (the base relations), `cre:57-62`, `gob:58-60` (the base
    spawns), `aie` (`creature_ai_events`), `cs` (`creature_spells`), `ft` (`faction_template`), `bt` (`broadcast_text`), `nt`
    (`npc_text`), `lt` (`creature_loot_template`).
  - `w0510` = `20260510092659_world.sql` (templates: 60425 `:12258`, 60426 / 60427 `:12259-12260`, 60429 `:12262`, 60430
    `:12263`, 60431 `:12264`, 60435 `:12268`, 60436 `:12269`, 60666 `:12492`, 60667 `:12493`, 60669 `:12495`, 604250 `:14648`,
    60318 `:12173`, 10 `:2334`, 1747 `:3516`, 1748 `:3517`, 7878 `:7621`, 7999 `:7674`); `w0508` = `20260508192404_world.sql`
    (GO templates: 2010815 `:20356`, 2010883 `:20423`, 2010698 / 2010699 `:20333-20334`, 2010879 / 2010880 `:20420-20421`,
    1000233 `:9460`); `rel` = `20260507184157_world.sql` (7878 gives and ends 40382: `rel:2324`, `rel:8487`); `dep` =
    `20260507191316_world.sql` (the deprecated-quest patch: deletes every creature and GO relation of 40376-40381, 40383 and
    40384); `lt0511` = `20260511053220_world.sql` (loot).

## 1. Inventory

### 1.1 Units, objects, quests

| Id | What | Rows |
|---|---|---|
| GO 2010815 Bowl of Sacred Water | type 2 (questgiver), flags 32 (no despawn), `data3` 0, 'go_sacred_water'; spawn 4013821 on map 1 at (-4506.33, 1263.66, 128.45), outside Dire Maul; a Moonwell 177281 7.2 yd away | `w0508:20356`, `gob:58-60` |
| 7878 Vestia Moonspear | faction 80, npc flags 3, 'EventAI' (flee event 787801); gives and ends 40382; spawn 51257 at Feathermoon (-4454.42, 3351.35, 14.94) | `w0510:7621`, `rel:2324`, `rel:8487`, `aie` |
| 60666 Vestia Moonspear (the summon) | level 55, faction 80, npc flags 3, unit flags 33554432 (not selectable), 'EventAI' with no events, gossip 61001; no spawn | `w0510:12492` |
| 10 invisible_npc-controller | faction 35, unit flags 33554434; the module's lock; no spawn within 60 yd of any site | `w0510:2334` |
| 60430 Furious Ogre | level 40, 1940 hp, faction 45 (hostile to players), spell list 52380 (13730 Demoralizing Shout), `ai_name` '' (AggressorAI), movement 1 | `w0510:12263`, `cs` |
| 60431 Tu'whak | level 45, 2638 hp, faction 45, spell list 52410 (10967), 'EventAI' with no events | `w0510:12264`, `cs` |
| 60318 quest_40060_dummy_triger | the kill credit of 40382 | `w0510:12173` |
| GO 2010883 Corrupted Felstone | type 2, `data3` 0, 'go_felstone'; spawn 5005464 on map 1 at (3536.35, -1570.49, 170.42); an Undead Fire Aura 181174 on the same spot | `w0508:20423`, `gob:58-60` |
| 604250 Area Trigger for quest 40377 | faction 35, 'NullAI', 'npc_triggerQuest40377'; spawn 2574751 at (3541.63, -1571.37, 171.21), 5.4 yd from the stone, respawn 120 | `w0510:14648`, `cre:57-62` |
| 60426 / 60427 Felstone Guardian | level 24-25, 791-847 hp, faction 90 (hostile to players), 'EventAI' with no events, **no script name** | `w0510:12259-12260` |
| 60425 Dra'lox Felstar | level 25 elite, 4997 hp, faction 90, detection 30, leash 150, spells 7164 / 8258 / 15572, 'EventAI', 'npc_dralox_felstar'; loot 60425: the horn 60148 at -100 (quest drop) | `w0510:12258`, `lt0511` |
| 60429 Summoned Guardian | level 27-28, faction 10, `ai_name` '', `flags_extra` 32 | `w0510:12262` |
| 1748 Bolvar / 1747 Anduin | Bolvar faction 12, npc flags 3, 'EventAI' (174801-174803), 'npc_bolvar'; spawns 10495 and 10494, 1.6 yd apart, in the Stormwind keep | `w0510:3516-3517`, `cre:57-62` |
| 7999 Tyrande | faction 124, 'EventAI' (aggro 799901), 'npc_tyrande'; spawn 46242 at (9662.52, 2524.57, 1360.08), respawn 7200 | `w0510:7674`, `cre:57-62` |
| 60435 Moon Priestess Alunasha | level 60, faction 80, npc flags 2, `phase_quest_id` 40383, 'EventAI', 'npc_alunasha'; spawn 2567616 on map 0 at (4274.04, -2811.09, 82.31) | `w0510:12268` |
| 60436 Alah'Thalas Citizen | faction 371, `phase_quest_id` 40060; spawn 2567617 8.9 yd from Alunasha, wander 3 | `w0510:12269` |
| 60667 Vereesa / 60669 Tyrande (copy) | not selectable, faction 371 / 124, `ai_name` '' / 'EventAI'; summons only | `w0510:12493`, `:12495` |
| GOs 2010879, 2010880, 1000233 | Moonwell Water Splash, Moonwell (Event), Wisps: Alunasha's show | `w0508:20420-20421`, `:9460` |
| 40382 Sacred Waters of Eldre'thalas | level 46, min level 44, races 589 (Alliance), previous 40381 (deprecated), next 40383; objective 60318 x1 "The well has been cleaned" | `qt:170` |
| 40377 [DEPRECATED] Breaking the Felstar | level 26, races 589, previous 40376; objective the horn 60148 x1; **no giver, no ender** | `qt:166`, `dep` |
| 40379, 40383, 40384 | [DEPRECATED] Darnassian Endorsement, Vestia's Missive, A People Restored; races 589; **no giver, no ender** | `qt`, `dep` |

Quests ended by Bolvar 1748: 4184, 4185, 6186, 6187, 6403, 7495, 7781, 39988; by Tyrande 7999: 1081, 2972, 40810, 42091. None
has a `CompleteScript`, so the hooks' `return true` (defect 9) changes nothing today (6.5).

Texts: none of the module's literal strings is in `broadcast_text` (every one goes out by `MonsterSay` / `MonsterYell` /
`MonsterSayToPlayer`); the client is benilla, so every line is unverified until a run quotes it (7.5).

### 1.2 The way in and the way

- Vestia 7878 at Feathermoon Stronghold, Feralas (an island town, friendly). The bowl is about 2090 yd south-east by the Dire
  Maul ruins: the card hops, the accept and the turn-in are played at her.
- The bowl: Vestia 60666 is summoned 20.6 yd north-east of it, where the ogres come from; her walk ends 1.8 yd from the bowl.
  Two **Bonfire Damage traps 2066** stand 17.8 yd (-4517.77, 1277.2) and 23.4 yd (-4486.48, 1251.33) from it; Gordok Enforcers
  11440 (level 53-54 elites) at 66-81 yd. One stands 4 yd south-east of the bowl, about (-4502.5, 1261.0) (7.1): 19 yd from the
  nearer trap, beyond the 23 yd pull of every spawn.
- The Felstone: the trigger 5.4 yd east of it; wave points 17 and 22 yd east; Dra'lox 18 yd north-east; the helpers 30 yd
  south-west. Elder Shadowhorn Stags 3818 (neutral) at 13-57 yd, a Crazed Ancient 3834 at 78 yd, a Felpaw Wolf 8959 at 84 yd.
  One stands 4 yd west of the stone, about (3532.5, -1570.5) (7.2).
- Bolvar's and Tyrande's places (the keep, the Temple of the Moon) and Alunasha's are not walked by any card (section 3).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); "Script not found" lines for the seven names | the world log at start: a log read for the lab (6.10) | M | n/a | none |
| W2 | the AI of Dra'lox | `npc_dralox_felstarAI` | 'EventAI' (`CreatureEventAI`) | `.npc aiinfo` on Dra'lox right after his `seen`, the reply waited for: the module class on i1 / i2 / w2, `CreatureEventAI` on i3 / w1 | M | n/a (the proof) | at-felstone |
| W3 | the module unloaded while running | a creature already spawned keeps the C++ AI; the GO and quest hooks go at once | the rows from the next use or spawn | none: `module unload` is a console command | U | D11 | none |

at-sacred-water has no creature of the module to read: Vestia 7878, the ogres and Tu'whak have no script name. It takes the mode
from the run's world, recorded in its header, plus a lab question (7.7): whether `.gobject info` / `.gobject target` prints the
GO's script name.

### 1.4 The Bowl of Sacred Water, "SV" (quest 40382)

Times from the select, mark s.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SV1 | with 40382 incomplete and no living entry 10 within 40 yd of the player, the bowl offers "Use Bowl of Sacred Water." | `al:21-35` | none: `data3` 0, the empty questgiver menu (`go:1641-1650`); 40382 can never be completed (R1) | Use: the gossip frame with one option within c+0..c+3 of the click; its text recorded (unverified) | M | D1 | at-sacred-water |
| SV2 | a living controller within 40 yd of the player: no option | `al:28` | none (R1: the same condition) | Again: a click at s+8 opens no option (no frame, or a frame with no option) in s+8..s+11 | M | D1 | at-sacred-water |
| SV3 | 40382 not incomplete: no option | `al:28` | none (R1 the same) | End: a click after the credit opens no option | M | D1 | at-sacred-water |
| SV4 | the "corpse within 10 yd" guard (`alive = false`) | `al:25`, `al:43`, `gn:1232` | R1 copies nothing (the guard never fires) | none: a controller never dies | E | D8 | none |
| SV5 | the select summons the controller 10 at the bowl for 60 s | `al:46` | none (R1) | Select: `seen 10` in s+0..s+2; `gone 10` in s+59..s+63 | M | D1 | at-sacred-water |
| SV6 | Vestia 60666 summoned at (-4496.34, 1281.63) for 180 s | `al:48-52` | none (R1) | Select: `seen 60666` in s+0..s+2 | M | D1 | at-sacred-water |
| SV7 | at 5 s she walks to the bowl | `al:54-60` | none (R1) | Walk: a wire move of 60666 in s+4..s+8 ending within 3 yd of (-4505.66, 1265.37) | M | D1 | at-sacred-water |
| SV8 | at 13 s Arcane Channeling 23017 and "This is it, keep me safe!" | `al:62-68` | none (R1) | Channel: the cast record of 23017 by 60666 and the monster-say record "This is it" in s+12..s+15 | M | D1 | at-sacred-water |
| SV9 | at 15, 30, 45 s a Furious Ogre at her summon point attacks the nearest hostile player within 50 yd | `al:70-92` | none (R1: the user, D5) | Ogres: `seen 60430` in s+14..s+17, s+29..s+32, s+44..s+47, each followed by `attack start by 60430 on` One within 3 s; three "Furious Ogre dies." lines by s+99 | M | D1 | at-sacred-water |
| SV10 | at 31 and 46 s the cast again and the second and third lines | `al:82-86`, `al:93-99` | none (R1) | Channel: 23017 and "Mother moon, I call upon you" in s+30..s+33; 23017 and "Bless us with the light of the moon" in s+45..s+48 | M | D1 | at-sacred-water |
| SV11 | at 60 s Tu'whak, his yell, his attack | `al:101-109` | none (R1) | Tu'whak: `seen 60431` and the monster-yell record "Tu'whak smack tiny people!" in s+59..s+62; `attack start by 60431 on` One within 3 s; "Tu'whak dies." by s+99 | M | D1 | at-sacred-water |
| SV12 | at 100 s Arcane Explosion 1449 on herself | `al:110-113` | none (R1) | Blast: the cast record of 1449 by 60666 in s+99..s+102; any damage it deals recorded | M | D1 | at-sacred-water |
| SV13 | at 103 s, the player within 30 yd of her: kneel and "It is done. Please go back to Feathermoon Stronghold. ..." | `al:116-121` | none (R1) | Done: the monster-say record "It is done" in s+102..s+106; the kneel recorded (a shot, no wire read) | M | D1 | at-sacred-water |
| SV14 | at 103 s the credit 60318 completes 40382, not before | `al:122-125` | none: 40382 can never be completed (R1) | Done: `.quest status 40382` "[INCOMPLETE]" at s+97; "[COMPLETE]" in s+104..s+108 | M | D1 | at-sacred-water |
| SV15 | the credit comes whatever happened to the ogres (Vestia cannot be hurt: not selectable, the ogres go for the player) | `al:114-139` | R1 the same | recorded: a FALLBACK `.aoedamage` kill does not change the credit | U | = | at-sacred-water (recorded) |
| SV16 | every other group member gets the credit, at any distance and on any map | `al:127-136` | R1 per DECISIONS 4 (`KILL_CREDIT` group form: reward distance) | none: no group card | U | D4 | none |
| SV17 | a logout before 103 s loses the credit (the player's queue is killed) | `al:7-11`, `unit:8986` | R1: the map script skips a step whose target is gone | none: the card does not log out | U | = | none |
| SV18 | a second use from s+60 (the controller gone) to s+103 starts a second event (a second Vestia, ogres, credit timer) | `al:28`, `al:46` | R1 per DECISIONS 5 | none: not played (it would double the fight); a defect | U | D7 | none |
| SV19 | the summon fallback: an existing 60666 within 30 yd, else nothing | `al:48-52` | R1: the summon only | none: the summon does not fail | U | = | none |
| SV20 | the despawns: Vestia after 180 s, the ogres and Tu'whak 120 s or as corpses | `al:48`, `al:72-103` | R1 the same summon types | none: the card leaves after the credit | E | = | none |
| SV21 | the ogres' and Tu'whak's own AI and spell lists (52380, 52410) | AggressorAI / EventAI (rows on both) | the same | none: no check reads a spell-list cast (a rows tick is 1.25-1.35 s, so no window is timed on one) | E | D12 | none |
| SV22 | the accept and the turn-in at Vestia 7878 | `rel:2324`, `rel:8487` | the same | Accept / Turn-in: the dialogs, `.quest status 40382` "[INCOMPLETE]" then rewarded | E | D12 | at-sacred-water (steps) |
| SV23 | npc text 100304 did not exist: the gossip shows the core's fallback text "Greetings $N" (`QueryHandler.cpp:336-342`) | `al:31`, `nt` | R1 the same text id; the row 100304 equal to the fallback, which the menus need to load (update 20261118060100, DECISIONS 6) | recorded: the frame's text | E | = | at-sacred-water (recorded) |

### 1.5 The Corrupted Felstone, "FS" (quest 40377, deprecated)

Times from the select, mark f; k1 / k2 = the second "dies." line of wave 1 / wave 2; d = "Dra'lox Felstar dies.".

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| FS1 | with 40377 incomplete the stone offers "Inspect Felstone." | `al:410-421` | none: `data3` 0 (R1) | Use: the gossip frame with one option within c+0..c+3; its text recorded | M | D2 | at-felstone |
| FS2 | the select (the trigger within 100 yd): wave 1, 60426 and 60427 at their points, attack the user | `al:300-312`, `al:423-448` | none (R1) | Wave 1: `seen 60426` and `seen 60427` in f+0..f+2; `attack start by 6042x on` One in f+0..f+4 | M | D2 | at-felstone |
| FS3 | a select while the event runs: "Event in progress!" (a notification, the gossip left open) | `al:431-437` | R1: no notification command (D3) | recorded: a second select at f+3; the client's error frame text if the client has a read (7.6) | U | D3 | at-felstone (recorded) |
| FS4 | wave 1 dead (corpse despawn at death): wave 2 at the swapped points, attacking the nearest player within 100 yd if his 40377 is incomplete | `al:271-298`, `al:314-328` | none (R1; the user, D5) | Wave 2: two `seen` of 60426 / 60427 in k1+0..k1+3; their attack on One within 3 s; four "Felstone Guardian dies." lines in all | M | D2 | at-felstone |
| FS5 | wave 2 dead: Dra'lox, "Get away from that Felstone! ..." to that player only, the attack | `al:329-346` | none (R1; a say to all, D6) | Dra'lox: `seen 60425` in k2+0..k2+3; the monster-say record "Get away from that Felstone!" in k2+0..k2+4; `attack start by 60425 on` One | M | D2 | at-felstone |
| FS6 | his health above 50 and below 75 % with the event in its third wave: three Summoned Guardians attack him, the first says "You do not stand alone friend! ..." | `al:348-370`, `al:456-476` | none (R1: an EventAI health event) | Helpers: three `seen 60429` within 3 s of the first health read below 75 %; the line; `attack start by 60429 on` Dra'lox | M | D2 | at-felstone |
| FS7 | his death line "NO! Thousands of years of planning!" | `al:478-481` | none (R1) | Death: the monster-say record in d+0..d+2; "Dra'lox Felstar dies." | M | D2 | at-felstone |
| FS8 | his horn 60148 completes 40377 | `lt0511` (rows on both) | the same | Loot: `GetItemCount(60148)` 1 after his loot (in d+1..d+8: the corpse lasts 9 s); `.quest status 40377` "[COMPLETE]" | M | D12 | at-felstone |
| FS9 | his corpse goes at 9 s: `Reset`, the helpers' "We will warn the Sentinels about the Felstone, go now!", gone 5 s later | `al:271-298`, `al:372-403` | none (R1) | End: `gone 60425` in d+8..d+12; the helper line in d+8..d+12; three `gone 60429` in d+13..d+18 | M | D2 | at-felstone |
| FS10 | the reset frees the stone for the next event | `al:391-403` | R1: the map event ended | none in the run (40377 is complete by then); the next run's FS2 in the same world proves it | U | D2 | none (the next run) |
| FS11 | one blow through the 75-50 % window: no helpers | `al:460` | R1 copies the window (DECISIONS 7) | recorded: the health reads around FS6 | U | = | at-felstone (recorded) |
| FS12 | a wave unit that lives on (evade, a player who leaves or dies) keeps the event "in progress" until a restart | `al:271-298` | R1 per DECISIONS 7 | none: a defect; the lab recovery is 7.2 | U | = | none |
| FS13 | waves 2 and 3 pick the nearest player within 100 yd of the trigger, not the starter | `al:318`, `al:337` | R1: the starter (D5) | none: solo | U | D5 | none |
| FS14 | the helpers' 120 s timed despawn | `al:356` | R1 the same | none: the reset removes them first | E | = | none |
| FS15 | the trigger: faction 35, no combat, the C++ AI only holds the state | `w0510:14648` | 'NullAI' | none | E | = | none |
| FS16 | 40377 has no giver and no ender (only the horn's loot is reachable) | `dep` | the same | none: the card's `.quest add 40377` premise (DECISIONS 2) | U | = | none |
| FS17 | the 100 yd lookups of the trigger from the player and from Dra'lox | `al:427`, `al:462` | R1 by the map event | none: the card stands within 6 yd | E | = | none |

### 1.6 The reward shows, "RW" (quests 40379, 40383, 40384: no relations)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RW1 | Bolvar, 40379 rewarded, Anduin within 30 yd of him and no Vereesa within 30 yd of the player: Vereesa for 50 s, four lines with emotes at 2, 15, 30, 45 s | `al:487-528` | none (DECISIONS 1) | none: 40379 can be neither taken nor turned in | U | D9 | none |
| RW2 | his questgiver flag off during the show, back at 50 s; no Anduin: `return false`, nothing | `al:493-524` | none | none (the same) | U | D9 | none |
| RW3 | Tyrande, 40383 rewarded: her flags off, the controller, Vestia and Vereesa for 160 s, 16 lines, the flags back at 155 s | `al:591-707` | none (DECISIONS 1) | none: 40383 cannot be turned in | U | D9 | none |
| RW4 | Tyrande: a failed summon returns with her flags already off (until her respawn, 7200 s) | `al:597-607` | none | none: a defect | U | D9 | none |
| RW5 | Alunasha, 40384 rewarded: the controller, Vereesa and a Tyrande copy for 44 s; her yell, two casts, three moonwell objects, the citizen's and Vereesa's lines | `al:530-589` | none (DECISIONS 1) | none: 40384 cannot be turned in | U | D9 | none |
| RW6 | Alunasha: no citizen within 50 yd returns after the three summons stand | `al:545-547` | none | none: a defect | U | D9 | none |
| RW7 | Alunasha is visible only to players with 40383 rewarded | `cre:2408-2414` (core) | the same | none | E | = | none |
| RW8 | the three hooks return true for every quest: any `CompleteScript` of another quest they end is skipped | `al:527`, `al:588`, `al:706`, `pl:15330-15337` | the rows have no such hook | none: none of their other quests has a `CompleteScript` (6.5) | E | = | none |

Where a card plays Bolvar's and Tyrande's guards: **nowhere**. Their branches need 40379 / 40383 turned in at them, and no
relation lets a player (or a GM) do that; a turn-in of any of their live quests runs the hook, which does nothing but `return
true`, and that loses nothing today (RW8). If DECISIONS 1 restores the quests, a watch card per show is planned then: One turns
the quest in at Bolvar in the keep (with Anduin present) or at Tyrande in the Temple of the Moon, and reads the summons, the lines
by a fixed window from the reward, the flag off and back, and a second turn-in inside the window giving nothing.

### 1.7 The rest, "X"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| X1 | the comment header `npc_triggerQuest5321` above the 40377 trigger | `al:178-180` | n/a | none: a comment (the real one is `mod-zone-darkshore`'s) | E | = | none |
| X2 | the unused enum values 2010698 / 2010699 ("ivent_trigger" GOs) | `al:152-153` | n/a | none | E | = | none |
| X3 | `DoAfterTime` keeps a `Player*` in a lambda | `al:7-11` | R1: the map script keeps the player's guid | none: the event is on the player's own queue and dies with him (`unit:8986`), so no dangling pointer; the cost is SV17 | E | = | none |

### 1.8 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the bowl | the option, the summons, the show, the waves, the credit | nothing: 40382 can never be completed | **rows wrong** (R1) | SV1-SV14 |
| D2 | the Felstone | the option, three waves, the helpers, the reset | nothing | **rows wrong** (R1) | FS1-FS9 |
| D3 | "Event in progress!" | a client notification | no script command sends one | **open** (DECISIONS 3) | FS3 (recorded) |
| D4 | the bowl's group credit | every member, any distance, any map | `KILL_CREDIT` group form: members within the reward distance (`sc:479-499`) | **module wrong** (item 2, DECISIONS 4) | none (SV16 U) |
| D5 | whom the summons attack | the ogre's nearest hostile player within 50 yd; the trigger's nearest player within 100 yd | R1: the script's target, the user | **open** (equal for a solo player; a wip check whether a nearest-player target exists) | SV9, FS4 (solo) |
| D6 | Dra'lox's first line | `MonsterSayToPlayer`: only that player hears it | R1: a say to all in range | **open** (equal for a solo player) | FS5 (solo) |
| D7 | the bowl's stacking window | a second event from s+60 to s+103 | R1 per DECISIONS 5 | **module wrong** (item 1, DECISIONS 5) | none (SV18 U) |
| D8 | the corpse-only guard | never fires | R1 none | **module wrong** (item 8; equal in effect) | none (SV4 E) |
| D9 | the reward shows | coded, but unreachable (no relations) | nothing | **equal on both** (dead content; DECISIONS 1) | RW1-RW6 |
| D10 | the rows on a C++ world | the module's hooks and AI | R1's rows inert or ended at once (1.9) | **equal on both** by design | 1.9 |
| D11 | the module unloaded at run time | a spawned creature keeps the C++ AI | the rows from the next use / spawn | **equal on both** by design | W3 |
| D12 | the shared rows | the templates, the ogres' AI and spell lists, 40382's relations, the horn's loot | the same rows | **equal on both** | SV21, SV22, FS8 |

### 1.9 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| R1's `data3` = gossip menus 5500190 / 5500191 on 2010815 / 2010883 | no | `go:1601` runs `OnGameObjectUse` (`pGOHello`) first, the C++ returns true and `Use` returns before the questgiver case |
| R1's gossip option scripts 5500121 / 5500127 | no | only that gossip menu runs them |
| R1's `creature_ai_events` on 60426 / 60427 (the guardians' deaths) | **yes, unless gated**: the guardians have no script name, so their EventAI runs on both worlds | every event carries the condition MAP_EVENT_ACTIVE 36 on 5500195; only the rows option starts that map event, so on a C++ world they never fire |
| R1's `creature_ai_events` on 60425 (the health window, the death line) | no | Dra'lox's `GetAI` is the C++ class; gated by the map event as well |
| R1's map event 5500195 and the broadcast texts | no | started only by the rows option; a text row alone does nothing |
| R1's `quest_end_scripts` 40379 / 40383 / 40384 (only under DECISIONS 1, alternative) | no | the C++ hooks return true, so the `CompleteScript` is skipped (`pl:15337`) |
| the existing EventAI of Bolvar, Tyrande, Alunasha, Vestia 7878, Tu'whak | no on the scripted three (the C++ AI), yes on 7878 and Tu'whak | the same rows on both worlds (D12) |

Verdict: nothing doubles once R1 carries the gates.

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` and every `test-cases/**` card on fork/tc/cards-new-way for Alah'thalas,
Alahthalas, Dra'lox, Dralox Felstar, Felstone, Sacred Water, Alunasha, Vestia, Vereesa, Tu'whak, Furious Ogre, Tyrande, Bolvar
and the ids 40377-40384, 5321, 2010815, 2010883, 604250, 60425-60431, 60435, 60436, 60666, 60667, 60669.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| `a14`, `a14c`, `a14i3`, `a14ra` (flat) | Lower Karazhan Halls cards citing broadcast 532104 / 532101 | **keep**, not this module's | "5321" is part of a text id |
| `test-cases/Western-Plaguelands/` (SHEET, REVIEW-cards, `wp-cauldrons-alliance`, `wp-focuser-arbington`, `wp-focuser-dithers`) | the Felstone Field cauldron and its key | **keep**, not this module's | another Felstone (the field in the Plaguelands) |

No card names Tyrande, Bolvar or Vestia for this module. No card covers it. Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (13): SV4 (a guard that never fires), SV20 (summon types), SV21 (shared AI), SV22 (the accept and turn-in, read as steps),
  SV23 (a missing text, recorded), FS14, FS15, FS17 (core or no behaviour), RW7 (core phase), RW8 (latent: no `CompleteScript`),
  X1, X2 (comments, dead values), X3 (no dangling pointer by reading).
- **U** (18):
  - W3: `module unload` is a console command.
  - SV15: the card fights; a FALLBACK kill is recorded. SV16: needs a group (no group card, DECISIONS 4). SV17: a logout in a
    card. SV18: would double the fight (a defect, not played). SV19: the summon does not fail.
  - FS3: no known client read of a notification (7.6); recorded. FS10: proven by the next run in the same world. FS11: recorded.
    FS12: a defect; playing it leaves the stone locked until a restart. FS13: needs two players. FS16: no relation (the premise
    is GM-set).
  - RW1-RW6: 40379, 40383 and 40384 can be neither taken nor turned in (DECISIONS 1).
- **M without a card** (1): W1, a log read for the lab (6.10).

## 4. Party

- **One alone** for both cards (`group = false`, no `companion`).
- `.god on` in each Setup (the bonfire traps, the elite satyr).
- GM only for the Setup and the reads: `.gm on/off`, `.god on`, `.go creature`, `.go xyz`, `.quest add` (40377 only: its
  accept is not the subject and has no giver), `.npc aiinfo`, `.quest status`, `.gps`, and the named FALLBACKs (`.aoedamage`,
  `.go xyz`). The accept of 40382, the clicks, the gossips, the fights, the loot and the turn-in are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction | For One (Alliance) | For Orko (Horde) |
|---|---|---|---|---|
| Vestia 7878 | 40382 giver and ender | 80 (Darnassus) | friendly; gives 40382 (races 589) | hostile; no quest |
| Vestia 60666 | the bowl's channeler | 80, not selectable | friendly | hostile but not selectable |
| the ogres 60430, Tu'whak 60431 | the bowl's waves | 45 | hostile | hostile |
| the guardians 60426 / 60427, Dra'lox 60425 | the Felstone's waves | 90 | hostile | hostile |
| the helpers 60429 | Dra'lox's foes | 10 | friendly | as faction 10 (6.8) |
| Bolvar, Anduin / Tyrande / Alunasha, the citizen | the reward hooks' NPCs | 12 / 124 / 80, 371 | friendly | hostile (city guards) |

Lead faction: **One** (Alliance) for both cards: 40382 and 40377 are races 589 (Alliance only), the quest NPCs are Darnassus
factions, and a Horde lead could not accept 40382 (and would be attacked at Feathermoon). Pali is not needed (no group card).

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| at-sacred-water | `Sacred-Waters` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Bowl; Use; Select; Again; Waves; Blast; Done; End; Turn-in | SV1-SV3, SV5-SV14 (SV15, SV23 recorded; SV22 steps) | about 4 min |
| at-felstone | `Breaking-the-Felstar` | One | i1 / i2 / w2 | i3 / w1 | Setup; Use; Wave 1; Wave 2; Dra'lox; Helpers; Death; Loot; End | W2, FS1, FS2, FS4-FS9 (FS3, FS11 recorded) | about 3 min |

One card per subject for both modes: no `-cpp` twin. at-felstone tells the modes apart by W2; at-sacred-water by the run's world
(1.3). The checks the rows do not meet today carry a per-world `expect_fail` on i3 / w1 naming R1. No check reads a module defect
of 8.2: those are recorded (SV15, SV23, FS3, FS11), not expect-failed.

Expected:
- both cards green on C++.
- **Red on rows** today at the first subject check: at-sacred-water at Use (SV1: no option), at-felstone at Use (FS1: no
  option); each expect-failed on i3 / w1 by R1; the later steps "nelze posoudit" by their premise (no select). SV22 (the accept)
  and the turn-in premise are green on both, but the turn-in needs SV14.
- Green after R1. FS3 stays recorded on rows until DECISIONS 3 is settled.

**Split across worlds:** yes; maps 0 and 1 are per world, so the cards of two worlds share nothing. **Within one world:** at-sacred-
water at most once per 180 s (Vestia 60666 and the controller must be gone; `quests_absent = [40382]` takes the quest back);
at-felstone again only after its End step (the reset). A run of at-felstone that stops mid-event leaves the stone "in progress"
(FS12): the next run on that world is red at Wave 1 until the recovery of 7.2. **No cut into sub-cards:** the waves cannot start
mid-way.

### 5.1 Card spec

Build them with a generator `test-cases/Alahthalas/at_cards.py` that copies the helpers of `test-cases/Westfall/wf_cards.py` as
they stand (the `.npc aiinfo` read waited for, `trtwatch` for the monster-say and monster-yell records, the quest dialog accept,
the marks, the clock `until`s, the combat-log reads, the defend-then-swing fight helper), the `gps_probe` of
`test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait), the object click
`{ click = { object_entry = N } }` and the gossip select of `bs_cards.py` / `az_cards.py`, and the loot helper of the Tanaris
cards. Rules for both cards:
- After every hop with GM on: `.gm off`, then **wait 2 s** before any `seen` / `gone` read or forbid (an unspawned object a GM
  was sent leaves the client only at the next visibility pass).
- Premises by `.quest status <id>` ("Quest ID: N - [COMPLETE]" or "[INCOMPLETE]"), never `.quest complete`.
- Every gossip, objective and speaker text is benilla's and unverified: match on a short stem ("It is done", "Get away from that
  Felstone"), record the full line.
- **No `wait_for` on a module line or summon**: the rows world produces none today, and a timeout stops the run. Every window is
  a clock window from the act's mark (c, s, f) or from a "dies." line, closed on the step's end mark.
- A chat `forbid` gets a `gps_probe` before its window ends (a silent window is cannot_judge otherwise).
- Kills are counted by "X dies." lines only (a kill by One also prints "You have slain X!").
- Fights: defend without a swing while a foe runs in; swing only once it is in melee reach (a `.gps` distance under 5 yd, not
  `CheckInteractDistance 3`, which is 9.9 yd); start `AttackTarget` again until a combat-log blow names the target. A named
  FALLBACK `.aoedamage` (the player's valid targets only; a friendly summon is untouched) with its count recorded.
- No check is timed on a spell-list cast (a rows tick is 1.25-1.35 s): the ogres' Demoralizing Shout and Tu'whak's 10967 are
  recorded only.

**at-sacred-water** (`Sacred-Waters/at-sacred-water/card.toml`). Lead faction: One (Alliance): 40382 is races 589.
`[setup]`: `quests_rewarded = [40381]`, `quests_absent = [40382]`. `trash = "none"`: no hostile within 60 yd of the bowl
(the Gordok Enforcers stand 66-81 yd away); the ogres are the subject.
1. Setup: `.gm on`, `.god on`, `.go creature` Vestia 7878 (guid 51257); `.gm off`, wait 2 s.
2. Accept: talk to Vestia 7878, accept 40382 from her dialog (FALLBACK `.quest add 40382`, recorded: a red of the step);
   `.quest status 40382` "[INCOMPLETE]".
3. Bowl: `.gm on`, `.go xyz` to the spot 4 yd south-east of the bowl (7.1); `.gm off`, wait 2 s; a forbid `seen 60666 / 60430 /
   60431` from here to the select (nothing before it), with a `gps_probe` before its end.
4. Use: `{ click = { object_entry = 2010815 } }`, mark c; SV1 (the option, its text and the frame's text recorded: SV23).
5. Select: select the option, mark s; SV5 (`seen 10`), SV6.
6. Again: at s+8 click the bowl again; SV2 (no option); close any frame.
7. Waves: SV7, SV8; One holds near the bowl and defends; SV9 (each ogre: `seen`, the attack, One swings once it is in reach,
   kills it); SV10; SV11; by s+95 any foe still alive gets the FALLBACK `.aoedamage` (count recorded); four "dies." lines in all
   (three "Furious Ogre dies.", one "Tu'whak dies."); SV5's `gone 10` in s+59..s+63; `.quest status 40382` "[INCOMPLETE]" at
   s+97 (the credit not early, SV14).
8. Blast: SV12.
9. Done: SV13 (One stays within 10 yd of the bowl, so within 30 yd of her); SV14 "[COMPLETE]" in s+104..s+108.
10. End: click the bowl at s+110; SV3 (no option).
11. Turn-in: `.gm on`, `.go creature` Vestia 7878; `.gm off`, wait 2 s; talk to her, the reward dialog, the reward; `.quest
    status 40382` reads rewarded (SV22).

**at-felstone** (`Breaking-the-Felstar/at-felstone/card.toml`). Lead faction: One (Alliance): 40377 is races 589, the helpers
and the quest's people are Kaldorei allies.
`[setup]`: `quests_absent = [40377]`. `trash = "none"`: the stags nearby are neutral and do not pull; the guardians and Dra'lox
are the subject.
1. Setup: `.gm on`, `.god on`, `.go xyz` to the spot 4 yd west of the stone (7.2); `.quest add 40377` (premise: the quest has
   no giver, FS16; DECISIONS 2); `.quest status 40377` "[INCOMPLETE]"; `.gm off`, wait 2 s; a forbid `seen 60426 / 60427 /
   60425` to the select, with a `gps_probe` before its end.
2. Use: `{ click = { object_entry = 2010883 } }`, mark c; FS1.
3. Wave 1: select the option, mark f; FS2; at f+3 click and select again: FS3 recorded (the notification, 7.6); One defends,
   then kills both; a chat forbid "Get away from that Felstone" from f to k1 with a `gps_probe` before k1 (no Dra'lox early).
4. Wave 2: FS4 from k1; One kills both (FALLBACK `.aoedamage` at k1+40, count recorded); k2.
5. Dra'lox: FS5 from k2; `TargetByName` Dra'lox, a frame's wait, `.npc aiinfo` (W2, the reply waited for).
6. Helpers: One fights him with white swings only; a health read (`UnitHealth` / `UnitHealthMax` of the target) each second;
   FS6 within 3 s of the first read under 75 %; if a read jumps from at least 75 % to at most 50 %, FS11 recorded and FS6
   "nelze posoudit" (FALLBACK none: a GM damage would set the window, not play it).
7. Death: One and the helpers kill him; FS7, mark d.
8. Loot: loot his corpse at once (the loot helper; the corpse lasts 9 s); FS8.
9. End: FS9.

## 6. Open checks (the lab, read-only)

Ten points (nine SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1-4 decide whether a world can run the cards.

1. The templates (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `health_min`, `faction`, `npc_flags`, `unit_flags`, `spell_list_id`, `ai_name`, `flags_extra`, `phase_quest_id`, `script_name` FROM `creature_template` WHERE `entry` IN (10, 1747, 1748, 7878, 7999, 60318, 60425, 60426, 60427, 60429, 60430, 60431, 60435, 60436, 60666, 60667, 60669, 604250);
   ```
   Expected: as `w0510`; Dra'lox 'EventAI' with 'npc_dralox_felstar', the trigger 'NullAI' with 'npc_triggerQuest40377', the
   guardians 'EventAI' with no script name, the ogre `ai_name` ''.
2. The spawns:
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin` FROM `creature` WHERE `id` IN (7878, 1747, 1748, 7999, 60435, 60436, 604250, 10);
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin` FROM `gameobject` WHERE `id` IN (2010815, 2010883, 177281, 181174, 2066) AND `map` = 1 AND `position_x` BETWEEN -4560 AND 3600;
   ```
   Expected: as 1.1; no entry 10 spawned within 60 yd of the bowl, the stone, Tyrande or Alunasha; the two traps 2066 by the
   bowl at 17.8 and 23.4 yd.
3. The GO templates:
   ```sql
   SELECT `entry`, `type`, `name`, `flags`, `data0`, `data1`, `data2`, `data3`, `script_name` FROM `gameobject_template` WHERE `entry` IN (2010815, 2010883, 2010698, 2010699, 2010879, 2010880, 1000233, 181174, 2066);
   ```
   Expected: 2010815 / 2010883 type 2, `data3` 0; 181174's type (a damaging trap or a visual, 7.2).
4. The quests and their relations:
   ```sql
   SELECT `entry`, `Title`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `PrevQuestId`, `NextQuestInChain`, `ReqItemId1`, `ReqCreatureOrGOId1`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` BETWEEN 40376 AND 40384;
   SELECT 'cq', `id`, `quest` FROM `creature_questrelation` WHERE `quest` BETWEEN 40376 AND 40384 UNION ALL SELECT 'ci', `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` BETWEEN 40376 AND 40384 UNION ALL SELECT 'gq', `id`, `quest` FROM `gameobject_questrelation` WHERE `quest` BETWEEN 40376 AND 40384 UNION ALL SELECT 'gi', `id`, `quest` FROM `gameobject_involvedrelation` WHERE `quest` BETWEEN 40376 AND 40384;
   ```
   Expected: only 7878 for 40382, both ways; no script on any.
5. The other quests the hooks end (RW8):
   ```sql
   SELECT r.`id`, q.`entry`, q.`Title`, q.`CompleteScript` FROM `creature_involvedrelation` r JOIN `quest_template` q ON q.`entry` = r.`quest` WHERE r.`id` IN (1748, 7999, 60435);
   SELECT `id` FROM `quest_end_scripts` WHERE `id` IN (40377, 40379, 40382, 40383, 40384, 4184, 4185, 6186, 6187, 6403, 7495, 7781, 39988, 1081, 2972, 40810, 42091);
   ```
   Expected: `CompleteScript` 0 everywhere; no end script.
6. The module's rows and texts:
   ```sql
   SELECT `id`, `creature_id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` IN (60425, 60426, 60427, 60429, 60430, 60431, 60666, 604250);
   SELECT `ID` FROM `npc_text` WHERE `ID` = 100304;
   SELECT `entry` FROM `gossip_menu` WHERE `entry` IN (61001, 5500190, 5500191);
   ```
   Expected: no event; no npc text 100304; 61001 only as Vestia 60666's template gossip, if at all.
7. The id block is free:
   ```sql
   SELECT 'gs', COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 5500101 AND 5500199 UNION ALL SELECT 'co', COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 5500101 AND 5500199 UNION ALL SELECT 'bt', COUNT(*) FROM `broadcast_text` WHERE `entry` BETWEEN 5500101 AND 5500199 UNION ALL SELECT 'ae', COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 5500101 AND 5500199 UNION ALL SELECT 'as', COUNT(*) FROM `creature_ai_scripts` WHERE `id` BETWEEN 5500101 AND 5500199 UNION ALL SELECT 'gm', COUNT(*) FROM `gossip_menu` WHERE `entry` BETWEEN 5500101 AND 5500199;
   ```
   Expected: 0 each.
8. The factions (4.1):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask`, `enemy_faction1`, `friend_faction1` FROM `faction_template` WHERE `id` IN (10, 12, 35, 45, 80, 90, 124, 371);
   ```
   Expected: 45 and 90 hostile to players; 10 friendly to the Alliance; whether 80 (Vestia) and 45 (the ogres) are hostile to
   each other (SV12's blast on the ogres, recorded).
9. The horn:
   ```sql
   SELECT `entry`, `item`, `ChanceOrQuestChance`, `mincountOrRef`, `maxcount` FROM `creature_loot_template` WHERE `entry` = 60425;
   ```
   Expected: 60148 at -100.
10. The world log at start (W1): "[mod-zone-alahthalas] Alahthalas's scripts registered from the module" on i1 / i2 / w2;
    absent or the disabled line on i3 / w1, with "Script not found" lines for the seven names.

## 7. Notes for the first runs, lab questions

1. **The bowl's spot:** a place about 4 yd south-east of the bowl on its flat ground, at least 15 yd from both bonfire traps
   2066 and in click reach of the bowl; its z; whether the ogres' run from their summon point (20.6 yd) passes a trap; the
   Gordok Enforcers' distance from that spot (above 23 yd).
2. **The Felstone's spot:** 4 yd west of the stone on open ground; whether 181174 (Undead Fire Aura) on the stone's spot is a
   damaging trap; the stags' distance. **Recovery of a stuck stone** (FS12, a run that stopped mid-event): kill the leftover
   guardians or Dra'lox with `.aoedamage` from the spot (a wave's last death starts the next one; Dra'lox's corpse resets it 9 s
   after his death), or restart the world; write which one worked.
3. **The fight:** how long One needs per ogre and for Tu'whak, and whether the 15 s spacing lets One meet each alone; the ogres'
   run-in time; whether Vestia's Arcane Explosion hits them.
4. **Dra'lox's health window:** One's white swings against him (per-blow damage against the 1249 hp window); how often a single
   blow skips it.
5. **The texts:** every line as One hears it, with the speaker names; both gossips' option texts and the frame's text (npc text
   100304 missing); set the quotes and drop "unverified".
6. **The notification:** whether benilla shows `SMSG_NOTIFICATION` ("Event in progress!") in a frame a card can read
   (`UIErrorsFrame` or the chat), and whether a select while the gossip is still open is sent at all.
7. **The world proof of the bowl card:** whether `.gobject info` / `.gobject target` prints the script name and answers; if
   yes, the card reads it in its Setup as W2.
8. `.npc aiinfo`'s class string for Dra'lox per world (namespace `mod_zone_alahthalas`, the MSVC `struct ` prefix).
9. The controller 10 on the wire: whether its create reaches the client (`seen 10`) though it is invisible; if not, SV5 reads
   the 40 yd lock by SV2 only.
10. Anything else that comes in: every `attack start by <entry> on ` that is not a subject's.

## 8. Coverage check (Opus, 2026-11-15)

Independent inventory of the module (7 names, a helper and two dead bits, 752 + 22 lines of C++, the README and the conf)
against the world rows on fork/1181dev 639ae9371 and the core's GO use, quest reward and script command code.

### 8.1 Every row to its card

Read by a card: SV1-SV3, SV5-SV14 (at-sacred-water); W2, FS1, FS2, FS4-FS9 (at-felstone). SV22 is read as steps.

No card: M: W1 (log read, 6.10); E: SV4, SV20, SV21, SV22, SV23 (recorded), FS14, FS15, FS17, RW7, RW8, X1, X2, X3; U: W3, SV15
(recorded), SV16, SV17, SV18, SV19, FS3 (recorded), FS10 (the next run), FS11 (recorded), FS12, FS13, FS16, RW1-RW6.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/at-module`); none changes what a card judges. Each needs a
decision before any change (the C++ is the reference until proven wrong).

1. **Low.** `al:28`, `al:46`: the bowl's lock is a controller that lives 60 s, against a 103 s event, and is looked for within
   40 yd of the player; from s+60 to the credit a second select starts a second Vestia, three more ogres, a second Tu'whak and a
   second credit timer. Fix: the controller's time to 110 s, or look for a living 60666 within 40 yd of the bowl (DECISIONS 5).
2. **Low.** `al:7-11`, `al:114-139`: the credit runs on the player's own event queue. It cannot dangle (the queue is killed at
   logout, `unit:8986`), but a logout before 103 s loses the credit, and every group member is credited at any distance, on any
   map, dead or alive. Fix: run the step from the bowl's queue with the player's guid, and credit the group inside the reward
   distance (`RewardPlayerAndGroupAtEvent`). The rows copy: a map script that keeps the player's guid, and `KILL_CREDIT` 8 in
   its group form (DECISIONS 4).
3. **Low.** `al:271-298`, `al:300-346`: the Felstone event resets only on Dra'lox's despawn. A wave unit that evades or outlives
   its player (`TEMPSUMMON_CORPSE_DESPAWN` never despawns a living unit) keeps it "in progress" until a restart. Fix: timed
   summons and a reset when no player with 40377 is within 100 yd (DECISIONS 7).
4. **Low.** `al:460`: the last wave needs a health sample strictly between 50 and 75 %; one blow through it skips the helpers.
   Fix: "below 75 %" once, with a flag (DECISIONS 7).
5. **Low.** `al:318`, `al:337`: waves 2 and 3 go for the nearest player within 100 yd of the trigger, not the starter, and only if
   that player has 40377 incomplete; otherwise they stand idle (and FS12 follows). Fix: keep the starter's guid.
6. **Low.** `al:597-607`: Tyrande's flags are taken away before the summons; a failed summon returns with them off until her
   respawn (7200 s). Fix: take them after the summons (dead content today, RW4).
7. **Low.** `al:536-547`: Alunasha summons the controller, Vereesa and the Tyrande copy before she looks for the citizen; no
   citizen returns with the three standing for 44 s and no show. Fix: look first (dead content today, RW6).
8. **Trivial.** `al:25`, `al:43`: `FindNearestCreature(10, 10.0f, false)` finds corpses only (`gn:1232`), and the controller
   never dies: the guard never fires. Fix: drop it, or `alive = true` (equal in effect, D8).
9. **Trivial.** `al:527`, `al:588`, `al:706`: the three reward hooks return true for every quest, so a `CompleteScript` of any
   other quest Bolvar, Tyrande or Alunasha ends would be skipped (none has one today, RW8). Fix: return true only for 40379 /
   40384 / 40383.
10. **Trivial.** The texts: the citizen's say is three lines glued into one with commas (`al:578`, meant as a random pick);
    Vereesa's "$N's aid" in a `MonsterSay` (`al:695`) is likely printed as a literal "$N" (unverified); Tyrande's last line ends
    with a stray "Great. " (`al:701`); "giveness" for "forgiveness" (`al:85`); "Well spoken. Well-spoken." (`al:514`); Vestia's
    "they only seek." is cut short (`al:623`); a line assumes the player is male ("he only asks"). Fix: a text edit (the shows
    are dead content; the bowl's line `al:85` is live).
11. **Trivial.** `al:31`, `al:417`: npc text 100304 does not exist, so both gossips show the client's default text. Fix: an npc
    text row, shared by both modes (DECISIONS 6).
12. **Trivial.** `al:573`: Alunasha casts 5906 Shadow Affinity (Rank 4), a passive skill spell with no visual; likely a wrong id.
    Fix: the intended visual, or drop it (dead content today).
13. **Trivial.** `al:145-180`: the `npc_triggerQuest5321` comment header, the unused `GO_IVENT_TRIGGER_1/2`, the `//60429`
    comment; `al:48-52`: the summon fallback to an existing 60666. Fix: clean-up.
14. **Doc.** The module serves four deprecated quests (40377, 40379, 40383, 40384) that no player can take or turn in since the
    deprecated-quest patch (`dep`): the Felstone and the three shows are dead content, and nothing in the module or its README
    says so. Fix: a README note, or a retirement per DECISIONS 1.

Core notes (not counted): no escort in this module, so the `ResetEscort` X-as-Z teleport (`esc:343`) is not reached; `KILL_CREDIT`
8's group form uses the reward distance (D4); no script command sends a client notification (D3).

**R1, the rows package `at-rows`.** The free block **5500101-5500199** for Alah'thalas: no `55001xx` id in `sql`, `modules` or
`src` on fork/1181dev 639ae9371 (the only `550xxxx` is 5505024, a spell attribute value, above it); no SHEET on any fork/tc/*
branch claims a `55001xx` id (Tanaris holds 5500001-5500099; the others claim 1018101, 1150001, 1400001, 1728001, 1767001,
2800001, 3057001, 3310001, 3568001, 3800001, 4000001, 4169800, 4500001, 4600001, 4800001, 4900001, 5100001, 5200001, 5391001,
5400001, 6180001, 6300001, 6497001); every id stays below 16777215 (`generic_scripts.id` / `condition_entry` are mediumint).
Inside it:
- conditions **5500101-5500120**: 01 QUESTTAKEN 9 40382 incomplete, 02 NEARBY_CREATURE 20 entry 10 alive within 40 yd (of the
  player), 03 not 02, 04 and(01, 03) (the bowl's option), 05 QUESTTAKEN 9 40377 incomplete, 06 MAP_EVENT_ACTIVE 36 5500195, 07
  not 06, 08 and(05, 07) (the stone's option when idle; see D3 for the busy case), 09 UNIT_COUNT 76 of 60426 + 60427 alive within
  40 yd of the trigger is 0 (a wave cleared; nested where a count takes one entry), 10 HEALTH_PERCENT 41 at most 75 (Dra'lox),
  11 not HEALTH_PERCENT at most 50, 12 and(10, 11, 06) (the helpers' window; DECISIONS 7 may drop 11), 13 the map event's wave
  data 1, 14 the wave data 2, 15 the wave data 3; 16-20 spare;
- generic scripts **5500121-5500140**; broadcast texts **5500141-5500179**; `creature_ai_events` / `creature_ai_scripts`
  **5500180-5500189**; gossip menus **5500190** (the bowl) and **5500191** (the stone); map event **5500195**; 5500192-5500194
  and 5500196-5500199 spare;
- the quest end scripts **40379, 40383, 40384** under the quests' own ids, only under DECISIONS 1's alternative (none of
  `quest_start_scripts` / `quest_end_scripts` 40377-40384 exists, each checked free in the base and every update).

One dated update in `sql/database_updates/world/` (the next free stamp at build time) and its restore file, as the Westfall and
Tanaris packages; each id deleted before it is inserted, the GO updates guarded by `script_name` and `data3 = 0`, the EventAI
rows by the template's `ai_name`. Described here in prose; the SQL is the wip step's.

- **R1 (high): 40382 can never be completed on rows, and the Felstone does nothing** (D1, D2). The package:
  1. **The bowl's gossip.** `gameobject_template.data3` = 5500190 on 2010815 (inert on C++, 1.9). `gossip_menu` 5500190 over npc
     text 100304 (a wip check: the loader's view of a missing text; DECISIONS 6); option 0 "Use Bowl of Sacred Water."
     (broadcast 5500141) under 5500104, closing the gossip, running 5500121.
  2. **The bowl's event**, generic 5500121 (source the bowl, target the user; the map's script queue keeps both guids):
     TEMP_SUMMON 10 the controller at the bowl, 60 s timed (as the C++, or 110 s per DECISIONS 5); TEMP_SUMMON 10 Vestia 60666 at
     (-4496.34, 1281.63, 127.91, 4.25), 180 s timed; then delayed steps on the nearest 60666 within 40 yd of the bowl (a wip
     check of the buddy form): 5 s MOVEMENT 20 to (-4505.66, 1265.37, 127.57); 13 s CAST_SPELL 15 23017 on herself and TALK 5500142;
     15 s, 30 s, 45 s TEMP_SUMMON 10 60430 at her summon point, 120 s timed or corpse, with the attack on the target (D5); 31 s
     and 46 s CAST_SPELL 23017 and TALK 5500143 / 5500144; 60 s TEMP_SUMMON 60431 the same, TALK 5500146 as a yell, the attack;
     100 s CAST_SPELL 1449 on herself; 103 s EMOTE kneel and TALK 5500145 on the nearest 60666 within 30 yd of the user (as the
     C++'s player-centred lookup), and KILL_CREDIT 8 60318 on the user (the group form per DECISIONS 4). A logout skips the
     credit (the target is gone), as the C++ (SV17).
  3. **The stone's gossip.** `data3` = 5500191 on 2010883; `gossip_menu` 5500191 over 100304; option 0 "Inspect Felstone."
     (5500147) under 5500105, running 5500122: end on 5500106 (busy: the C++'s notification has no rows form, D3, DECISIONS 3);
     START_MAP_EVENT 61 5500195 on the trigger 604250 (the nearest within 100 yd of the user) with the user as its target,
     SET_MAP_EVENT_DATA 65 wave 1; TEMP_SUMMON 60426 and 60427 at their wave 1 points, despawn at death, attacking the user.
  4. **The waves.** EventAI DEATH on 60426 and on 60427 under 5500106 (so never on a C++ world, 1.9), each START_SCRIPT 39
     5500123: under 5500109 and 5500113, wave data 2 and the two at the swapped points attacking the event's target under
     5500105 (as the C++'s incomplete check); under 5500109 and 5500114, wave data 3, TEMP_SUMMON 60425 at (3553.80, -1561.09,
     170.19, 4.09), despawn 9 s after death, TALK 5500148 to the target and the attack.
  5. **Dra'lox.** EventAI on 60425 (its `ai_name` is already 'EventAI'): a health event under 5500112 and 5500115, once: wave
     data 4, three TEMP_SUMMON 60429 at their points (120 s timed or corpse) attacking him, TALK 5500149 by the first (a wip check:
     the summoner as the talk's source or a buddy); DEATH: TALK 5500151, and a 9 s delayed generic 5500124: END_MAP_EVENT 62
     5500195, TALK 5500150 by the nearest 60429, DESPAWN 18 of every 60429 within 60 yd after 5 s.
  6. **The texts:** 5500141 "Use Bowl of Sacred Water.", 5500142-5500145 Vestia's four lines, 5500146 Tu'whak's yell, 5500147
     "Inspect Felstone.", 5500148-5500151 Dra'lox's first line, the helpers' two, Dra'lox's death line; as the C++ prints them
     ("giveness" kept until item 10 is decided). Under DECISIONS 1's alternative: 5500152-5500155 Bolvar's show, 5500156-5500160
     Alunasha's (the citizen's three as three, or one per item 10), 5500161-5500176 Tyrande's; 5500177-5500179 spare.
  7. Wip checks: the buddy forms on the summoned Vestia and helpers; the summon's attack on the target; UNIT_COUNT 76 with two
     entries; whether a script target can be "the nearest hostile player" (D5); on i1, that a bowl use, a stone use, a guardian's
     death and Dra'lox's health event never start a rows path.
  - Not copied: items 3-14 beyond what the C++ does (no behaviour, or dead content).
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for Dra'lox; both cards turn green with the same windows and
  their R1 `expect_fail`s are lifted; FS3 stays recorded until DECISIONS 3.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | SV1 on no option (rows today); SV2 on an option at s+8; SV3 on an option after the credit; SV5 / SV6 on no summon; SV7 on no move; SV8 / SV10 / SV12 on no cast or line; SV9 / SV11 on fewer summons, no attack, fewer "dies." lines; SV13 on no line; SV14 on an early or no credit; FS1 on no option; FS2 / FS4 / FS5 on no wave or no attack; FS6 on no helper inside the window; FS7 on no line; FS8 on no horn; FS9 on no despawn |
| 2. GM-set vs played | (the character: 4.1) played: the accept, the clicks, the gossips, the fights, the loot, the turn-in; GM-set: the hops, god mode, the reads, `.quest add 40377` (no giver), the `.aoedamage` FALLBACKs |
| 3. places a player cannot reach | none: Feathermoon, the bowl and the stone are open ground; the hops stand in for long rides (7.1, 7.2) |
| 4. which world | `.npc aiinfo` of Dra'lox (W2) in at-felstone; the run's world in at-sacred-water (7.7) |
| 5. shortcut kills | none by plan: One kills the ogres, Tu'whak, the guardians, and Dra'lox with the helpers; `.aoedamage` only as a named FALLBACK with its count recorded; no GM damage inside Dra'lox's window |
| 6. anchored windows | c, s, f, k1, k2, d, each set by the act or a "dies." line and inside its step; clock windows with FALLBACKs where a mode may stay silent (no `wait_for`) |
| 7. scaled | none (the full 103 s, the full waves) |
| 8. what the card does not see | the E and U rows (section 3); the kneel, the emotes, the moonwell visuals (shots); the notification (7.6); items 1-14 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("Script not found" on a rows world is the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-alahthalas/`, `rows:<stamp of at-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop to the subject, the same-level premise, `.god on`, the quest premises by `quests_rewarded` / `quests_absent` / `.quest add` and the subject's own dialog; no clear needed |
| 12. the lead's faction | One (Alliance) for both: every quest is races 589 (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The reward shows of Bolvar, Tyrande and Alunasha (40379, 40383, 40384 have no relations).
   - Default: dead content on both modes, equal (D9); not copied to R1, no card; the module keeps them as they are.
   - Alternative: copy them into R1 (`quest_end_scripts` 40379 / 40383 / 40384, texts 5500152-5500176) and restore the quests'
     relations, then one watch card per show (1.6).
   - **Decided 2026-11-15: the default; not a defect, nothing is added.** The four quests are retired upstream, not missing
     data. The fork's own rows title them `[DEPRECATED]`: 40377 "Breaking the Felstar", 40379 "Darnassian Endorsement", 40383
     "Vestia's Missive", 40384 "A People Restored" (`sql/base/tw_world_quest_template.sql`, `tw_world_locales_quest.sql`, and
     the full rewrite in `world/20260507165648_world.sql:5695-5702`). The Turtle WoW community database (the public JSON API
     behind the xian55 viewer, read 2026-11-15) says the same. Quest 40382's chain lists 40377, 40379, 40383 and 40384 as
     `[DEPRECATED]`, and 40382 is the only live quest of it. The four have no quest page of their own there. Bolvar 1748 and
     Tyrande 7999 start and end none of them: Bolvar ends 39988, 4184, 4185, 6186, 6187, 6403, 7495 and 7781; Tyrande ends
     1081, 40810, 2972 and 42091; Moon Priestess Alunasha 60435 starts and ends none. No source names a giver or an ender to restore, so the shows stay dead code on both modes (D9).
2. The Felstone card's premise (40377 has no giver).
   - Default: one card with `.quest add 40377` in its Setup: the stone and the trigger are spawned and the C++ is live for any
     player holding the quest; R1 copies it.
   - Alternative: U, no card; R1 still copies it.
3. "Event in progress!" on rows (D3).
   - Default: a core change, a client notification as a script command (or a TALK chat type), filed as a core batch candidate;
     FS3 recorded until it is in.
   - Alternative: drop the notification from the module (a developer string); both modes then end the busy select silently.
4. The bowl's group credit (item 2, D4).
   - Default: fix the module to credit the group inside the reward distance; R1 with `KILL_CREDIT` 8's group form.
   - Alternative: keep any distance and add a core form of `KILL_CREDIT` that credits every member (no rows form today).
5. The bowl's stacking window (item 1, D7).
   - Default: fix the module (the controller 110 s) and R1 the same.
   - Alternative: copy the 60 s controller as it is.
6. npc text 100304 (item 11).
   - Default: add an npc text 100304 to the shared rows (its words from the owner), used by both modes.
   - Alternative: leave it missing in both.
   - **Decided 2026-11-15: the alternative; not a defect, no row.** The core answers a query for a missing npc text with
     "Greetings $N" in every slot (`src/game/Handlers/QueryHandler.cpp:336-342`, `HandleNpcTextQueryOpcode`). That is what the
     owner’s in-game video shows at the bowl: "Greetings, <name>." and the one option "Use Bowl of Sacred Water.". Both modes
     send the same text, and another gameobject in mod-miscellaneous uses the same id.
   - **Reopened 2026-11-15, after the apply of update 20261118060000: the default, a row equal to the fallback.** The
     fallback answers only the client's query for the page. The loader needs the row: `ObjectMgr::LoadGossipMenu` drops a
     `gossip_menu` row whose `text_id` has no `npc_text` (`if (!GetNpcText(gMenu.text_id)) { ...; continue; }`), and with it
     the menu's options and gossip scripts. On i3 the menus 5500190 and 5500191 were dropped, and the boot log had six new
     errors. Update 20261118060100 adds `npc_text` 100304 (all eight slots `broadcast_text` 5500192 "Greetings $N" at
     probability 0). That is the packet the fallback sends, byte for byte, so both modes and the other scripts that send page
     100304 show the same page as before, and the rows menus load.
7. The Felstone's resets and health window (items 3, 4).
   - Default: fix the module (timed wave summons, a reset when no player with the quest is near, "below 75 %" once) and R1 the
     same.
   - Alternative: copy the C++ as it is (the window and the stuck state).
8. Module items 5, 8-10, 12-14.
   - Default: notes and clean-ups on `fix/at-module`; nothing changes what a card judges.
   - Alternative: leave the module as it is.
9. A group card for SV16 / FS13.
   - Default: none (One alone).
   - Alternative: One with Pali (the bowl's group credit, the nearest-player waves).

## Counts

54 mechanic rows: M 23, E 13, U 18. 22 of the 23 M are read by a card; W1 has none (a log read). SV22 (E) is read as steps.

| Class | Rows |
|---|---|
| M (23) | W1, W2, SV1, SV2, SV3, SV5, SV6, SV7, SV8, SV9, SV10, SV11, SV12, SV13, SV14, FS1, FS2, FS4, FS5, FS6, FS7, FS8, FS9 |
| E (13) | SV4, SV20, SV21, SV22, SV23, FS14, FS15, FS17, RW7, RW8, X1, X2, X3 |
| U (18) | W3, SV15, SV16, SV17, SV18, SV19, FS3, FS10, FS11, FS12, FS13, FS16, RW1, RW2, RW3, RW4, RW5, RW6 |

D: 12:

| Class | Count | D |
|---|---|---|
| rows wrong | 2 | D1, D2 |
| open | 3 | D3, D5, D6 |
| module wrong | 3 | D4, D7, D8 |
| accepted | 0 | |
| equal on both | 4 | D9, D10, D11, D12 |

Module defects: 14 items: low 7 (items 1-7), trivial 6 (items 8-13), doc 1 (item 14); plus three core notes (not counted). Rows
defects: 1 (R1 high). Rows wip: **needed** (R1, one package `at-rows`, ids 5500101-5500199, map event 5500195; quest end scripts
40379, 40383, 40384 only under DECISIONS 1's alternative).

Old cards: none of this module's; two groups of hits kept as other content (section 2).

Open checks: 10 (6.1-6.10).

New cards: 2, both led by One (Alliance):

| Folder | Cards |
|---|---|
| `Sacred-Waters` | at-sacred-water |
| `Breaking-the-Felstar` | at-felstone |
