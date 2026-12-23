# Northwind (mod-zone-northwind): coverage sheet

Module `mod-zone-northwind` (fork/1181dev b3a0eb938; the module last changed in bfc12d0a1). Map 0, the zone Northwind (5581).
Two things live in it, and nothing else:
- **The jousting show** of Duke Sherwood 62162 (`npc_duke_sherwood`, a named legacy script): every 90 minutes two of ten
  jousters are summoned in one of five pairings, ride at each other, and one is slain. The spectator 62452 (guid 2589385) comments.
  Nothing a player does starts it: the GM gossip that could is commented out.
- **The Dark Iron Gunpowder Keg** 2020173 of quest 41677 "Darker than Iron" (an `AllGameObjectScript` hook, no script name): a click
  with the quest incomplete opens a gossip, its option credits 60070 and blows the keg up (the flame 2000838, the helper 8662 casting
  27745), and the keg comes back after 300 s.

Neither has a single row on a rows world. There the show never happens and 41677 cannot be completed.

Counts at the end. 47 mechanic rows (M 24, E 11, U 12), 14 D (none accepted), 10 module defects, 2 rows defects in one package R1
(ids from the free block **4800001-4800099**), 3 open items the rows cannot say (1.9), 2 new cards, both led by One. No old card
touches the module.

R1 is planned so the rows do what the module does, step for step (the rule of 2026-11-14: "the same as in C++"). Where the rows
cannot say a thing, 1.9 names it with its class, the cheapest fix and, where the core is needed, the smallest generic command. No
divergence is planned as accepted.

Sources (read as files with `git show`; no database, no lab, no client):
- **Module** (fork/1181dev):
  - `nw` = `modules/mod-zone-northwind/src/northwind.cpp` (690):
    - `nw:8-56` the show's enum: the spectator 62452 `:10`; the jousters 62691 Reginald, 62692 Rudolf, 62693 Estanor, 62694 the
      Black Knight, 62695 Halfar, 62696 Ferdinand, 62702 Barnabas, 62703 Lumiere, 62704 Fritz, 62705 Lorenz `:12-21`; Jousting
      Slam 42035 `:22`; the interval of 90 minutes `:24`, the summons' lifetime 60 s, the charge at 24500 ms lasting 4251 ms, the slam
      500 ms before the end of the charge, a pause of 3000 ms after it; the GM gossip actions and its security 5; the yells
      6216210-6216226 and the spectator's says 6269001-6269003 `:30-56`.
    - `nw:58-71` the keg's enum: quest 41677, keg 2020173, flame 2000838, helper 8662, credit 60070, spell 27745, text 30589, option
      action 1001, the explosion after 5 s, the flame's 6 s, the keg's respawn of 300 s.
    - `nw:73-74` the page text "<A single spark could obliterate everything around.>" and the option "Blow up the keg".
    - `nw:76` the spectator's guid 2589385.
    - `nw:108-123` the paths: the winner spawns at (-7554.15, 1074.20, 50.00), readies at (-7534.89, 1064.02, 49.95) and charges to
      (-7534.83, 1030.02, 49.19); the defeated spawns at (-7519.59, 985.34, 47.42), readies at (-7540.11, 996.85, 48.82) and charges
      to (-7540.23, 1029.89, 49.33); the winner's victory point (-7534.55, 996.19, 48.70) and exit (-7519.59, 985.34, 48.40).
    - `nw:125-192` the five pairings (winner first): Lorenz over Fritz, Lumiere over Barnabas, Reginald over Rudolf, the Black Knight
      over Halfar, Ferdinand over Estanor. Each has its own intro, victory and glory yell; the determine and onward yells and the three
      spectator lines are shared.
    - `npc_duke_sherwoodAI` `nw:194-435`:
      - the constructor `nw:196-208`: the timer at 90 min, `SetActiveObjectState(true)`, the gossip flag line commented out, `Reset`;
      - `Reset` `nw:218-230`: an active show's summons despawned, the timer back to 90 min;
      - `AttackStart` empty `nw:232`; `UpdateAI` `nw:234-252` runs the show's due steps, else counts the timer down and starts a
        random pairing (`nw:266-269`, `urand` over five). It never melees;
      - `RunDueStep` `nw:279-299`: the steps at 4500, 16000, 24500, 28251, 28751, 31751, 34000, 36500 and 43000 ms;
      - `StartEvent` `nw:301-328`: both jousters summoned `TEMPSUMMON_MANUAL_DESPAWN` (the 60 s lifetime is passed but means nothing
        to that type), made passive and invulnerable, the intro yell; if a summon fails, both go and the next try is in 30 s;
      - `RunStep` `nw:330-379`: 0 both to their ready points and the spectator's dust line; 1 the determine yell; 2 the onward yell,
        the spectator's charge line, both charge; 3 the winner casts 42035 (triggered) on the defeated; 4 the winner kills him;
        5 the victory yell, the winner to the victory point; 6 the spectator's praise; 7 the glory yell, the winner to the exit;
        8 `FinishEvent`;
      - `FinishEvent` `nw:381-391`: the summons despawned, the timer back to 90 min;
      - `MoveCreature` `nw:393-401` (run, straight, forced destination); `MakePassiveAndInvulnerable` `nw:403-407`
        (`REACT_PASSIVE`, `IMMUNE_TO_PLAYER | IMMUNE_TO_NPC | NON_ATTACKABLE_2 | PACIFIED`); `GetSpectator` by the fixed guid
        `nw:409-412`; `Despawn` = `DespawnOrUnsummon` `nw:424-434`.
    - `go_dark_iron_gunpowder_kegAI` `nw:442-591`:
      - the constructor `nw:444-450`: `SetActiveObjectState(true)`;
      - `OnUse` `nw:455-472`: a non-player returns false; a pending explosion, or 41677 not `INCOMPLETE`, returns true and nothing
        else; otherwise the text packet, then `ADD_GOSSIP_ITEM(GOSSIP_ICON_TALK, "Blow up the keg", MAIN, 1001)` and
        `SEND_GOSSIP_MENU(30589, the keg)`, and true;
      - `SendKegNpcText` `nw:474-505`: a hand-built `SMSG_NPC_TEXT_UPDATE` for 30589 (slot 0 the text, slots 1-7 "Greetings $N");
      - `StartExplosion` `nw:507-520`: the quest re-checked, the gossip closed, `KilledMonsterCredit(60070)`, the flame, the keg made
        `GO_FLAG_NO_INTERACT`, a 5 s timer;
      - `UpdateAI` `nw:522-534` and `FinishExplosion` `nw:536-547`: the helper, `SetRespawnDelay(300)`,
        `SetLootState(GO_JUST_DEACTIVATED)`;
      - `SummonKegFlame` `nw:549-568`: 2000838 at the keg's z + 0.6, respawn time 6 s, flags `IN_USE | INTERACT_COND`, active;
      - `TriggerHelperFlame` `nw:570-590`: 8662 at z + 0.6, `TEMPSUMMON_TIMED_DESPAWN` 2 s; it casts 27745 on itself (not
        triggered), takes scale 0.5 and moves 1.5 yd to a random side at speed 2.
    - `northwind_gameobject_script : AllGameObjectScript` `nw:593-618`: `GetGameObjectAI` for entry 2020173 (any spawn); the gossip
      select hook for sender `MAIN` and action 1001 calls `StartExplosion` and returns true.
    - `nw:620-675` the commented debug gossip of the duke (security 5: a random pairing or a chosen one).
    - `AddSC_northwind` `nw:677-688`: the GO hook, and the legacy `Script` "npc_duke_sherwood" with `GetAI` only.
  - `ldr` = `src/mod_zone_northwind_loader.cpp` (22): the conf read `ldr:15`; "[mod-zone-northwind] disabled by
    mod-zone-northwind.Enable -- no script registered" `ldr:17`; "[mod-zone-northwind] Northwind's scripts registered from the
    module" `ldr:21`.
  - `readme` = `README.md` (17); `conf` = `conf/mod-zone-northwind.conf.dist` (`mod-zone-northwind.Enable = 1`).
- **Core** (fork/1181dev, `git show`):
  - `GameObject.cpp`:
    - `:1541-1640` `Use`: the AI's `OnUse` first `:1549`; the `gameobject_use_generic_script` rows `:1552-1571`; the BUTTON case
      `:1603-1617` (`UseDoorOrButton`, `gameobject_scripts` by guid); the QUESTGIVER gossip `:1618-1631`; the GOOBER gossip
      `:1736-1741`;
    - `:691-786` `GO_JUST_DEACTIVATED`: an object with `animprogress` above 0 sends the despawn animation and gets its template flags
      back `:751-763`; then, with a respawn delay, the respawn time and the visibility update `:768-781`;
    - `:480-540` `GO_READY`: the respawn when the time is up (a summoned object, not spawned by default, is deactivated instead);
    - `:1079-1117` `LoadFromDB`: an object that cannot despawn (a BUTTON with `noDamageImmune` 0) gets `GO_FLAG_NODESPAWN` and no
      respawn delay `:1111-1117`;
    - `:1246-1290` visibility: a despawned object is not sent to a player, but is sent to a GM `:1278-1284`.
  - `GameObject.h`: `:494-502` `GetGossipMenuId` (QUESTGIVER `data3`, GOOBER `gossipID`, a BUTTON none); `:543-562`
    `GetInteractionDistance` (QUESTGIVER 5.56 yd, a BUTTON the default); `:738-753` `SetRespawnTime` / `isSpawned`.
  - `Object.cpp:2274-2310` `SummonGameObject`: a summoner that is no unit gives no owner; the object is "not spawned by default".
  - `ScriptMgr.cpp`: `:4469` the creature's AI by script id; `:4495-4515` `GetGameObjectAI` (a named script first, then the
    `AllGameObjectScript` hooks); `:4766-4782` the GO gossip select hook; `:252-302` `NoteScriptOfModule` /
    `UnloadModuleWhileRunning` (named scripts only).
  - `CreatureAISelector.cpp:44-46` the scripted AI first; `:52-105` then `ai_name`, then the best permit, else `NullCreatureAI`.
  - `ScriptedAI.cpp:88-106` `EnterEvadeMode` ends in `Reset`. `Creature.cpp:3499-3515` `OnLeaveCombat` calls the AI's
    `EnterEvadeMode`. `CreatureEventAI.cpp:1110-1140` `Reset` re-arms the out-of-combat timers; `:1156` its `EnterEvadeMode`.
  - What R1 is built from (fork/1181dev): `CreatureEventAI.h:77` `EVENT_T_TIMER_ALIVE` (counts in and out of combat;
    `CreatureEventAI.cpp:213-219`), `:45-46` death and evade, `:50` spawned; `ScriptMgr.h:513-527` `SET_EVENT_TIMER`, `:456-466`
    `COMBAT_HOLD`, `:507-512` `SET_OBJECT_DATA`, `:199-206` `TERMINATE_SCRIPT` / `TERMINATE_CONDITION`, `:174` `SET_ACTIVEOBJECT`
    (a creature only, `ScriptCommands.cpp:1633-1641`), `:385` `SET_GOSSIP_MENU` (a creature only, `ScriptCommands.cpp:3442-3453`),
    the positions `:1095-1110`; `Conditions.h:117` `NEARBY_CREATURE`, `:316-321` `OBJECT_DATA`, `:38-44` `OR` / `AND`, `:496-497`
    the reverse and swap flags; `ObjectMgr.h:659-660` and `GameObject.cpp:1552-1571` the use rows ("handled if met" ends the use
    when the condition passes); `Player.cpp:14045-14080` the gossip's options (a GM sees every option), `:14236-14280` "Gameobjects
    should not greet players", `:14282-14404` the select (no condition re-check; -1 closes before the script starts);
    `GameObject.cpp:1142` and `Map.cpp:483-505` `SPAWN_FLAG_ACTIVE` (the grid loaded when the map is made).
  - `Commands.cpp`: `:10698-10712` `.npc evade` (`OnLeaveCombat` on the selection; `SEC_DEVELOPER`, `Chat.cpp:488`); `:2954-2984`
    `.aoedamage [damage=1000] [range=10]` (every valid AoE target around the GM); `:4228-4277` `.quest status` ("Quest ID: N - [..]
    - Rewarded: ..").
  - `ScriptMgr.h`: `:79-561` the script commands, among them `TEMP_SUMMON_CREATURE` 10 with a generic script for the summon
    (`:122-131`), `START_SCRIPT` 39 (four ids, chances) `:225-227` with `SF_GENERAL_UNIFORM_PICK` `:1273`, `DEAL_DAMAGE` 48 `:247`,
    `SET_REACT_STATE` 59, `SUMMON_OBJECT` 76 `:358`, `DESPAWN_GAMEOBJECT` 81 `:378`, `SET_SCALE` 125 `:566`, `SET_ACTIVEOBJECT` 21
    `:174`; the positions `:825-842`.
  - `ScriptCommands.cpp`: `:308-338` `MODIFY_FLAGS`; `:476` `KILL_CREDIT`; `:3243-3283` `SUMMON_OBJECT`; `:3362-3393`
    `DESPAWN_GAMEOBJECT` (the delay set after the state, as `nw:545-546`).
  - `Spell.cpp:7857` keeps 27745 off players, for positive casts only (27745 is a damage spell, so the line does not apply).
- **Rows** (fork/1181dev b3a0eb938, read as files):
  - `st` = `sql/base/tw_world_spell_template.sql`: `:24111` 42035 'Slam' (effect 3 dummy on the target, cast time index 3, visual
    1165; no handler in `src`, so a visual only); `:21263` 27745 'Explosion' (instant, fire damage 35-45 to enemies around the
    caster, radius index 8, visual 7537).
  - `w0510` = `sql/database_updates/world/20260510092659_world.sql` (the `creature_template` rebuild): `:1288` 62162 Duke Sherwood
    (50, rank 1, faction 12, npc_flags 3); `:1574` 62452 Jousting Spectator (29, faction 12, EventAI); `:1795-1809` the jousters
    (50, faction 35, npc_flags 2, EventAI; 62701 Bruford in that range is not the module's); `:1147` 60070
    'quest_41677_dummy_triger' (faction 35, never spawned); `:7953` 8662 Idol Oven Fire Target (faction 35); `:1602` 62484 Colonel
    Driscol (46, faction 12, npc_flags 3).
  - `w0709` = `20260709071006_world.sql`: `:21-40` `broadcast_text` 6216210-6216226 (yells) and 6269001-6269003 (says); `:46-49`
    62162 `ai_name` '' and `script_name` 'npc_duke_sherwood'.
  - `w0605` = `20260605181338_world.sql`: `:687` the one duke 2584375 at (-7565.32, 1030.85, 56.69); `:267` his addon (stand state
    5); `:2045` the spectator 2589385 at (-7565.03, 1053.99, 50.53); `:384` her addon; `:6685-6688` the keg's faction 0 and flags 32;
    `:6179-6184` and `:6413-6431` the 25 keg spawns (map 0, 300 s, `animprogress` 100, state 1).
  - `w0530` = `20260530203924_world.sql:13772`: the old duke 2600699 renumbered to 3600699, which `w0605` purges with its range.
  - `w0508` = `20260508192404_world.sql`: `:20823` 2020173 'Dark Iron Gunpowder Keg' (type 1 BUTTON, display 33, all data 0,
    `script_name` 0 as every row of that file); `:10478` 2000838 (type 5, display 21702, the yellow flame).
  - `w0507` = `20260507165648_world.sql:432` quest 41677: zone 5581, MinLevel 29, QuestLevel 32, **RequiredRaces 589** (Alliance),
    one objective 60070 x **15** "Gunpowder kegs exploded", rewards 58031 / 58032 by choice, Stormwind +100, no start or complete
    script. `w0511` = `20260511154529_world.sql:29554` its offer and request texts.
  - `rel` = `20260507184157_world.sql`: `:11643` Colonel Driscol 62484 gives 41677, `:5693` he ends it. He stands at 2589263
    (-7908.47, 205.92), about 1165 yd from the quarry.
  - `w0906` = `20260906081248_world.sql`: `:49-55` deletes the static 8662 spawns 2599290-2600061; `:57-58` deletes every static
    2000838. The module's summons are the only flames and helpers left.
  - `w0624` = `20260624094237_world.sql`: `:398-402` `gossip_menu_id` = entry for 62162; `:633` his menu 6216201; `:47` / `:971` its
    text. Base data, not the module's.
  - `ft` = `sql/base/tw_world_faction_template.sql`: 12 Stormwind (friendly to the Alliance); 35 friendly to all; 54 hostile to
    players (the Dark Iron); 25 hostile to nobody (the Bristlewhisker Slaves).
  - The hostiles at the quarry come from the spawn table (`w0605` and later). The positions in 1.2 were computed from it.

## 1. Inventory

### 1.1 Units, objects, texts, quests (map 0)

| Entry | Name | Facts | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 62162 | Duke Sherwood | 50 elite, faction 12, npc_flags 3, `ai_name` '' (`w0510:1288`, `w0709:46-49`) | 2584375 (`w0605:687`), seated | `npc_duke_sherwoodAI` | the core's best permit (no `ai_name`): no show (R1) |
| 62452 | Jousting Spectator | 29, faction 12, EventAI with no events (`w0510:1574`) | 2589385 speaks (`w0605:2045`); 12 more of the entry stand silent | EventAI | the same |
| 62691-62696, 62702-62705 | the ten jousters | 50, faction 35, npc_flags 2 with no quest (`w0510:1795-1809`) | none: summoned by the show | EventAI, driven by the duke | never summoned (R1) |
| 2020173 (GO) | Dark Iron Gunpowder Keg | BUTTON, display 33, flags 32 (`w0508:20823`, `w0605:6685-6688`) | 25 at Sherwood Quarry and one at -6852 -324 (`w0605:6179-6184`, `:6413-6431`) | `go_dark_iron_gunpowder_kegAI` | a plain BUTTON: a click toggles its state, nothing else (R1) |
| 2000838 (GO) | the yellow flame | GENERIC (`w0508:10478`) | none (`w0906:57-58`) | summoned for 6 s | never (R1) |
| 8662 | Idol Oven Fire Target | 1, faction 35 (`w0510:7953`) | none (`w0906:49-55`) | summoned for 2 s, casts 27745 | never (R1) |
| 60070 | quest_41677_dummy_triger | the credit, faction 35 (`w0510:1147`) | none | credited by entry | the same, once R1 credits it |
| 30589 (text) | "<A single spark could obliterate everything around.>" | C++ only (`nw:73`, `nw:474-505`); no `npc_text` row | | sent in the packet | none (R1) |
| (option) | "Blow up the keg", icon talk | C++ only (`nw:74`, `nw:468`) | | the one option | none (R1) |
| 41677 (quest) | Darker than Iron | Alliance, 15 kegs, from and to Colonel Driscol 62484 (`w0507:432`, `rel`) | | creditable | **cannot be completed** (R1) |
| 6216210-6216226, 6269001-6269003 | the show's yells and says | `broadcast_text` (`w0709:21-40`) | | spoken by the AI | never spoken (R1) |
| 42035 / 27745 | Slam / Explosion | a visual dummy / fire damage to the caster's enemies (`st:24111`, `st:21263`) | | cast by the winner / the helper | never cast (R1) |

The duke's own gossip (menu 6216201) and quests (he gives 41664, 41665, 41687 and ends 41663, 41664, 41687), Colonel Driscol and
the quest chain around him are base data that the cards meet only as premises.

### 1.2 The way in

- **The show** is on the tilting ground south-east of the duke's seat. The lane runs north-south at x -7535 to -7540, y 985 to
  1074. The two riders meet near y 1030, level with the duke (-7565.32, 1030.85, on a raised seat at z 56.7). The speaking spectator
  2589385 sits at (-7565.03, 1053.99).
  - The watch spot is about (-7552, 1040), on open ground west of the lane. From there the lane is 12-18 yd away and the spectator
    19 yd, inside say range, so all of her three lines reach One. Its floor z is lab point 7.1.
  - Every unit within 45 yd of it is faction 12 (spectators 62451 / 62452 / 62685-62690, Northwind Guards 62166) and friendly to
    One. No trash.
- **The kegs** stand at Sherwood Quarry (x -6966 to -7061, y -540 to -718, z 163-191), with Dark Iron of faction 54 (levels 32-33)
  around most of them. The Bristlewhisker Slaves 62491 are faction 25 and hostile to nobody. A level 60 pulls a faction-54 spawn from
  about 23 yd (lesson f). The card uses the kegs with the fewest Dark Iron:
  - **Keg A** 5025734 (-7011.81, -540.19, 172.1): the Golem 2585899 at 15.5 yd (it wanders 10 yd), the Supervisor 2585873 at 25.7,
    the Slave Driver 2585874 at 30.2 and the Firecaller 2585868 at 30.5. The Setup clears them by a named FALLBACK `.aoedamage
    100000 35` and records the count.
  - **Keg B** 5025733 (-7019.70, -566.80, 176.5), 27.8 yd south of A: the Demolisher 2585875 at 21.6 yd, plus the four above at
    22-26 yd if they survived. A FALLBACK `.aoedamage 100000 25` there, count recorded.
  - **Keg C** 5025732 (-7016.40, -567.50, 184.4), 3.4 yd from B on the ledge above it (z +8): the "complete" click.
  - **The wait spot W** about (-7058, -510), 55 yd north-west of A, at least 44 yd from every faction-54 spawn of the quarry: the
    card waits there for A's respawn while the cleared Dark Iron respawn at 300 s. Its floor z is lab point 7.1.
- **The quest:** Colonel Driscol is about 1165 yd from the quarry. The quest's giver and ender are base data, not the module's, so the
  card takes it by FALLBACK `.quest add 41677`, as the Balor card does. The kegs are played: a right-click, the gossip, its option.
  The turn-in is not played (DECISIONS 6).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:21` / `ldr:17` | none (not loaded) or `ldr:17` (Enable 0) | the world log at start: a log read for the lab (6.10) | M | n/a | none |
| W2 | the duke's AI tells the worlds apart | `.npc aiinfo` names the scripted AI of `npc_duke_sherwood` (`CreatureAISelector.cpp:44-46`) | today the core's permit AI (no `ai_name`); after R1 `EventAI` | `.npc aiinfo` on the duke in the Setup of nw-joust, judged per world (expect_fail R1 on i3 / w1). For the keg no in-game read shows a GO's AI: `.gobject info 5025734` is recorded, and the run's world names the mode | M | D3 | nw-joust (Setup) |
| W3 | the module unloaded while running | `module unload mod-zone-northwind` drops the named duke script; the keg hook stays (`ScriptMgr.cpp:252-302`) | n/a | none: a console command, not a player's act | U | D10 | none |

### 1.4 The jousting show, "J"

The step times are from the show's start s, the intro yell (`nw:279-299`).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| J1 | the show starts only on a timer: 90 min after the AI is made or reset, then 90 min after each show ends; nothing a player does starts it | `nw:196-230`, `nw:234-252`, `nw:381-391`; the GM gossip `nw:620-675` is commented out | none (R1: a timer while alive, set at spawn, evade and the show's end) | the intro yell at t0 + S (t0 the `.npc evade` mark, S the interval, DECISIONS 1) | M | D3 | nw-joust |
| J2 | a reset during a show despawns both jousters at once | `nw:218-221` | R1: the evade and spawn events despawn them (manual despawn, as the C++) | none: only a GM evade or a fight with the duke resets him mid-show | U | D9 | none |
| J3 | five pairings, one picked at random each time | `nw:125-192`, `nw:266-269` | R1: 20 % one pairing, else one of four at random | the run records which intro came; the five share every code path | E | = (after R1) | nw-joust (recorded) |
| J4 | both jousters appear at their spawn points | `nw:301-306` | none (R1) | two `seen` lines of jouster entries within s..s+3 | M | D3 | nw-joust |
| J5 | the jousters are passive, immune to players and NPCs, not attackable, pacified | `nw:319-320`, `nw:403-407` | none (R1: the same flags) | none: a watch card does not attack them | E | = (after R1) | none |
| J6 | the duke yells his intro (one of 6216210-6216214) | `nw:327` | none (R1) | one "Duke Sherwood yells" line in s-1..s+3 | M | D3 | nw-joust |
| J7 | at s+4.5 both run to their ready points; the spectator says "Hopefully I don't get too much dust tossed my way." | `nw:338-343` | none (R1) | the two `run to` points in s+3..s+8; the say in s+3..s+8 | M | D3 | nw-joust |
| J8 | at s+16 "Now, let us determine which knight will bring glory to its homeland!" | `nw:345-346` | none (R1) | the yell in s+14..s+19 | M | D3 | nw-joust |
| J9 | at s+24.5 "Onwards, to victory!", the spectator's "Here it comes!", both charge | `nw:348-354` | none (R1) | the yell and the say in s+23..s+28; the two charge points in s+23..s+28 | M | D3 | nw-joust |
| J10 | at s+28.25 the winner casts Jousting Slam 42035 on the defeated (a visual) | `nw:356-358`, `st:24111` | none (R1) | one `spell 42035 by` in s+26..s+31 | M | D3 | nw-joust |
| J11 | at s+28.75 the winner kills the defeated | `nw:360-362` | none (R1: `DEAL_DAMAGE` 100 %) | exactly one "dies." line in s+26..s+33 | M | D3 | nw-joust |
| J12 | at s+31.75 the victory yell (one of 6216217-6216221); the winner runs to the victory point | `nw:364-366` | none (R1) | a yell in s+30..s+34; `run to -7534.5 996.2` (or the wire's rounding) in s+30..s+34 | M | D3 | nw-joust |
| J13 | at s+34 the spectator: "What a masterful display. A bliss to behold time and time again." | `nw:368-370` | none (R1) | the say in s+32..s+37 | M | D3 | nw-joust |
| J14 | at s+36.5 the glory yell (one of 6216222-6216226, each ending "knightly joust!"); the winner runs to the exit | `nw:372-374` | none (R1) | "knightly joust!" in s+35..s+39; the exit point in s+35..s+39 | M | D3 | nw-joust |
| J15 | at s+43 both despawn; no new show before the interval | `nw:376-391` | none (R1: despawned at s+43) | two `gone` lines of jouster entries in s+41..s+47; no "Duke Sherwood yells" in s+47..s+60 | M | D3 | nw-joust |
| J16 | a summon that fails: both go, the next try in 30 s | `nw:308-314` | R1: a row on a missing summon sets the timer to 30 s and ends the show | none: a summon failure cannot be provoked | U | = (after R1) | none |
| J17 | the duke never fights back (`AttackStart` empty, no melee) and has no death handling | `nw:232`, `nw:234-252` | today the permit AI fights; R1 holds him at aggro (`COMBAT_HOLD`, no self-evade) | none: he is friendly to One; only a Horde player can attack him | U | D4 | none |
| J18 | the duke is an active object: his grid stays loaded, so the 90 min run on with no player near | `nw:204` | today not active; R1 sets it at spawn | none: not visible to a player | U | D5 | none |
| J19 | the spectator who speaks is found by the fixed guid 2589385 | `nw:76`, `nw:409-412` | R1: the same guid as the buddy | the premise of J7 / J9 / J13 (her says come) | E | = | nw-joust (premise) |
| J20 | the debug GM gossip (a pairing on demand) is dead code | `nw:205-206`, `nw:620-675` | n/a | none | U | = | none |
| J21 | the duke's own gossip, quests and seat are base data | `w0624:633`, `w0605:267` | the same | none | E | = | none |

### 1.5 The keg, "KG" (quest 41677)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| KG1 | 26 kegs stand, usable, respawn 300 s | `w0605:6179-6184`, `:6413-6431`, `:6685-6688` | the same rows | Setup premise: the click reaches keg A (no "too far" error) | E | = | nw-keg |
| KG2 | a click with 41677 incomplete opens the gossip: the text and one option "Blow up the keg" | `nw:455-472`, `nw:474-505` | none: a BUTTON has no gossip (R1) | `trtgt('single spark could obliterate')` 'ok' and `trtgo()` = `[Blow up the keg]` within c..c+2 | M | D1 | nw-keg |
| KG3 | a click without the quest shows nothing | `nw:465-466` | nothing today; R1's use row ends the click | Setup: no gossip frame 2 s after a click without the quest | M | = | nw-keg |
| KG4 | the option closes the gossip and credits 60070: "Gunpowder kegs exploded: 1/15" | `nw:507-517`, `nw:605-615` | none (R1) | the frame closed and `trtq('Darker than Iron')` shows 1/15 by p+2 | M | D2 | nw-keg |
| KG5 | the flame 2000838 appears on the keg for 6 s | `nw:518`, `nw:549-568` | none (R1) | `go+ 2000838` in p..p+2; `go- 2000838` in p+5..p+9 | M | D2 | nw-keg |
| KG6 | during the 5 s the keg takes no click | `nw:461-462`, `nw:519` (`GO_FLAG_NO_INTERACT`) | R1: the same flag, and the use row on the pending mark | a click at p+2: no gossip frame by p+4 | M | = (after R1) | nw-keg |
| KG7 | at p+5 the helper 8662 appears, casts 27745 and drifts 1.5 yd, gone at 2 s | `nw:522-547`, `nw:570-590` | none (R1) | `seen 8662` and `spell 27745 by 8662` in p+4..p+7; `gone 8662` in p+6..p+9; its `move` recorded | M | D2 | nw-keg |
| KG8 | at p+5 the keg despawns (its despawn animation, then gone for a non-GM) | `nw:545-546`, `GameObject.cpp:751-781` | none (R1) | `go- 2020173` in p+4..p+8, GM off | M | D2 | nw-keg |
| KG9 | a second keg credits again: 2/15 | the same | none (R1) | B's pick: `trtq` 2/15 by p2+2 | M | D2 | nw-keg |
| KG10 | a click with the quest complete shows nothing | `nw:465-466` | R1's use row ends the click | `.quest status 41677` "[COMPLETE]" (premise), then C's click: no frame 2 s later | M | = | nw-keg |
| KG11 | 300 s after its explosion the keg is back and usable: the despawn reset its flags (`animprogress` 100) | `nw:546`, `GameObject.cpp:751-763`, `:480-540` | R1: `DESPAWN_GAMEOBJECT` with 300 s | `go+ 2020173` in p1+300..p1+312 at W; then a click on A opens the gossip again | M | D2 | nw-keg |
| KG12 | the explosion hurts nobody: 27745 hits the caster's enemies, and 8662 is faction 35 | `st:21263`, `ft` | the same after R1 | none judged: no hit line expected after `spell 27745 by 8662` (recorded) | E | = | nw-keg (recorded) |
| KG13 | a GM in GM mode still sees the despawned keg | `GameObject.cpp:1278-1284` | the same | none: the reads are taken GM off (lesson a) | U | = | none |
| KG14 | a non-player user takes the core's BUTTON path | `nw:457-459` | the same | none: nothing but players uses the keg | U | = | none |
| KG15 | in a raid group the pick gives no credit | `KilledMonsterCredit` | the same (`KILL_CREDIT`) | none: the card plays alone | U | = | none |
| KG16 | a second player's pick while the explosion is pending does nothing and leaves his gossip open | `nw:509-510`, `nw:605-615` | R1: his script ends at its pending check; his gossip closes (O2) | none: needs two players at one keg | U | D8 | none |
| KG17 | the client asks for text 30589 by id | "Greetings $N": no `npc_text` 30589 | the same; R1 adds 30589 on both worlds | none: the client's cache is not a player's act | U | D7 (= after R1) | none |
| KG18 | each keg is an active object and keeps the quarry's grids loaded | `nw:449`, `nw:512` | not active; no row can make a gameobject active (O3) | none: not visible to a player | U | D14 | none |
| KG19 | 15 credits needed, 25 kegs at the quarry, each back after 300 s | `w0507:432`, `w0605` | the same | none: the card plays two | E | = | none |

### 1.6 The quest, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | Colonel Driscol 62484 gives and ends 41677, Alliance only (races 589), level 29 | `w0507:432`, `rel:11643`, `:5693` | the same | none: FALLBACK `.quest add 41677` | E | = | none |
| Q2 | one objective, the credit 60070 x 15, never spawned, so only the kegs credit it | `w0507:432`, `w0510:1147` | the same | the premise of KG4: the log shows 0/15 after `.quest add` | E | = | nw-keg |
| Q3 | the rewards (58031 / 58032, Stormwind +100) | `w0507:432` | the same | none: base data | E | = | none |
| Q4 | the old static helpers and flames are gone; only the module summons them | `w0906:49-58` | the same | none | E | = | none |

### 1.7 Parity differences (D)

Every D is either fixed by R1 (the rows then do what the C++ does), a module defect with no rows side, equal on both, or an open item
of 1.9. None is accepted.

| D | What differs | C++ | Rows today | Kind | Where it is closed | Seen by |
|---|---|---|---|---|---|---|
| D1 | the keg's gossip | the text and the option while 41677 is incomplete | nothing | **rows wrong** | R1 part A | KG2 |
| D2 | the credit and the explosion | credit, flame, helper, despawn, back at 300 s | nothing: 41677 cannot be completed | **rows wrong** | R1 part A | KG4-KG9, KG11 |
| D3 | the jousting show | every 90 min | never | **rows wrong** | R1 part B | W2, J1, J4, J6-J15 |
| D4 | the duke attacked | never turns, swings or chases, and never evades by himself (`nw:232`, `nw:234-252`) | the permit AI fights back | **rows wrong** | R1 part B: `COMBAT_HOLD` at aggro | J17 |
| D5 | the duke an active object | from his creation (`nw:204`) | no | **rows wrong** | R1 part B: `SET_ACTIVEOBJECT` at spawn | J18 |
| D6 | the show's timer through a fight | counts on while he lives (`nw:234-252`) | no timer | **rows wrong** | R1 part B: a timer while alive (`EVENT_T_TIMER_ALIVE`), not an out-of-combat one | J1 |
| D7 | text 30589 asked by id | no `npc_text` 30589 on any world: "Greetings $N" | the same | **rows wrong on both** | R1 part A adds `npc_text` 30589 (the module's own id) | KG17 |
| D8 | a second picker during the 5 s | no credit (`nw:509-510`) | no credit (no gossip at all) | **rows wrong** once R1 opens a gossip | R1 part A: the script's first row ends it on the keg's pending mark; the close of his gossip is O2 | KG16 |
| D9 | a show cut by the duke's death | the steps stop; the jousters stand until he respawns (manual despawn, `nw:304-307`) | no show | **equal on both** after R1 | R1 part B mirrors it (module defect 2 on both) | J2 |
| D10 | `module unload` | the duke's script goes, the keg hook stays | n/a | **module wrong** | 8.2 item 5 | W3 |
| D11 | R1 on a C++ world | unreached | | **equal on both** | 1.8 | |
| D12 | the keg's type | a BUTTON with a gossip from its AI | a BUTTON | **open** | O1 (R1 makes it a QUESTGIVER on every world alike) | KG1 |
| D13 | a GM in GM mode clicks | nothing unless 41677 is incomplete (the AI checks the quest for a GM too) | nothing | **rows wrong** once R1 opens a gossip (a GM sees every option, `Player.cpp:14075-14080`) | R1 part A: the use row decides before the gossip | KG13 |
| D14 | the keg and its flame as active objects | yes (`nw:449`, `nw:512`, `nw:549-568`) | no | **open** | O3 | KG18 |

### 1.8 Under the loaded module (what R1 does on a C++ world)

| Rows (R1) | Acts on a C++ world? | Why |
|---|---|---|
| 2020173 as QUESTGIVER with `data3` 4800040, its menu, option, `gossip_scripts`, and its `gameobject_use_generic_script` row | **no** | `GameObject::Use` asks the AI first (`GameObject.cpp:1549`); `OnUse` returns true for every player (`nw:461-471`), so neither the use rows (`:1552-1571`) nor the QUESTGIVER gossip (`:1618-1631`) is reached |
| `npc_text` 30589 with `broadcast_text` 4800041 | yes, as a fix | a client asking for 30589 by id now gets the page text on both worlds (D7) |
| 62162 `ai_name` 'EventAI', its `creature_ai_events` / `creature_ai_scripts` and the show's `generic_scripts` | **no** | the scripted AI is chosen first (`CreatureAISelector.cpp:44-46`); `ai_name` is read only when no script answers |
| the type change BUTTON -> QUESTGIVER | yes, alike on both worlds | the reach (5 -> 5.56 yd, `GameObject.h:543-562`) and the client's cursor (O1); the AI still decides every player's click |

Verdict: nothing doubles, and no `SCRIPT_LOADED` gate is needed. The duke's rows hide behind his script name. The keg's rows hide
behind `OnUse`, which must keep returning **true** for an inert click: a later module fix that returns false would let R1's use row
and gossip run on a C++ world.

### 1.9 Open items: what the rows cannot say

R1 says everything else the module does (8.2). Three things are left. Each has a class, the cheapest fix and, where the core is
needed, the smallest generic command. No zone C++ goes into the core.

- **O1. A gossip on a BUTTON** (D12; KG2).
  - What differs: the C++ opens its gossip from the AI of a BUTTON (type 1). No row can: a BUTTON has no gossip id
    (`GameObject.h:494-502`); the only menu command, `SET_GOSSIP_MENU` 84, takes a creature (`ScriptCommands.cpp:3442-3453`); no
    script command sends a gossip.
  - Class: **rows-only fix, with a residue on both worlds alike.** R1 makes 2020173 a QUESTGIVER with `data3` 4800040. The rows
    world then equals the C++ world, but on both the reach grows from 5 to 5.56 yd and the client shows the questgiver cursor.
  - Exact keep, core needed: `SCRIPT_COMMAND_SEND_GOSSIP_MENU` (source WorldObject, target Player; datalong the gossip menu id;
    `PrepareGossipMenu(source, id)` then `SendPreparedGossip(source)`). Started from the `gameobject_use_generic_script` row of a
    BUTTON, it lets the type stay 1. DECISIONS 2.
- **O2. The close of a losing picker's gossip** (D8; KG16).
  - What differs: the C++ closes the gossip only when the pick wins (`nw:513`); a pick that loses the race returns first and leaves
    the gossip open (`nw:509-510`, module defect 8). On rows the option's `action_menu_id` -1 closes the gossip on every pick before
    its script runs (`Player.cpp:14306-14322`, `:14396-14402`), and no script command closes a gossip; `action_menu_id` 0 would leave
    the winner's open too.
  - Class: **module fix first** (8.2 item 8, one line). After it, R1's -1 is exact.
  - Without it, core needed: `SCRIPT_COMMAND_CLOSE_GOSSIP` (target Player), with `action_menu_id` 0 and the close as the script's
    row after its pending check. DECISIONS 8.
- **O3. Active game objects** (D14; KG18).
  - What differs: the C++ makes each keg active from its creation and again at a pick (`nw:449`, `nw:512`), and each flame for its
    6 s (`nw:549-568`). `SET_ACTIVEOBJECT` takes a creature only (`ScriptCommands.cpp:1633-1641`). The spawn flag `SPAWN_FLAG_ACTIVE`
    works on a gameobject spawn (`GameObject.cpp:1142`), but it makes the map load that grid when the map is made
    (`Map.cpp:483-494`), not at the first visit, and the spawn table is shared by both worlds. A summoned flame has no spawn row.
  - Class: **module fix first** (8.2 item 7: drop the active state of the keg and the flame). Then R1 sets nothing and is exact.
  - Without it: the 26 keg spawns take `spawn_flags` 1 (rows-only, but the quarry's grids are loaded from the map's start on both
    worlds), and the flame needs the core: `SET_ACTIVEOBJECT` taking a GameObject source as well. DECISIONS 7.

## 2. Existing cards (read)

None touches the module, so **none is removed or rewritten**.
- The flat cards: all 492 of trt `Claude outputs/karty/test/*.toml` were searched for Northwind, Sherwood, joust, "Darker than
  Iron", "Gunpowder Keg", Driscol, the ids 41677, 62162, 62452, 62484, 62691-62705, 2020173, 2000838, 60070, 8662, 2584375, 2589385,
  42035, 27745 and the jousters' names. No hit.
- `test-cases/` (this worktree): the same terms. The hits are other modules' and are **kept, untouched**:
  - `test-cases/Gnomeregan/` (gn-kernobee, gn-kernobee-fuse, gn-kernobee-timer, `gn_cards.py`, SHEET): Kernobee's bomb casts 27745
    in `mod-gnomeregan`. Only the spell is shared. nw-keg names its caster (`spell 27745 by 8662`), so the reads cannot cross.
  - `test-cases/Razorfen-Downs/` (rfd-belnistrasz, SHEET) and `test-cases/Shadowfang-Keep/SHEET.md`: the Idol Oven Fire Target
    8662 as another spell's target. Only the entry is shared.
  - `test-cases/Balor/SHEET.md` names `northwind.cpp` as the other `AllGameObjectScript`. Its card does not touch the kegs.

## 3. Gap classes (every E and U line)

- **E** (11):
  - J3: five pairings over one code path; the run records which came.
  - J5: the jousters' flags, read from the code; a watch card does not attack them.
  - J19: one spawn holds the guid; her lines are J7 / J9 / J13's premise.
  - J21, Q1-Q4: base data around the module.
  - KG1, KG19: the spawns, the 15 needed; KG1 is every click's premise.
  - KG12: the explosion's targets, read from the spell and the factions; the run records whether any hit line comes.
- **U** (12):
  - W3: a console command.
  - J2: a mid-show reset needs a GM evade or a fight with the duke.
  - J16: a summon failure cannot be provoked.
  - J17: only a Horde player can attack the duke.
  - J18, KG18: active objects are not visible to a player.
  - J20: dead code.
  - KG13: the cards play GM off.
  - KG14: nothing but players uses the keg.
  - KG15: the card plays alone.
  - KG16: needs two players at one keg.
  - KG17: the client's text cache is not a player's act.
- **M without a card** (1): W1, a log read for the lab (6.10).

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`) for both cards: the level 60 Human Paladin, Alliance (4.1).
- `.god on` in every Setup.
- GM only for the setup and the hops: `.gm on/off`, `.god on`, `.go xyz`, `.aoedamage` at kegs A and B, `.gobject info`, `.npc
  aiinfo` and `.npc evade` on the duke, and `.quest remove / add / complete / status`. The kegs are played: a right-click, the
  gossip, its option, GM off. The show is watched, GM off.

### 4.1 Character and faction

| Unit | Role | Faction | For One (Alliance) | For Orko (Horde) |
|---|---|---|---|---|
| Duke Sherwood 62162, the spectators, Northwind Guards 62166 | the host and the crowd | 12 (Stormwind) | friendly | hostile: the guards attack |
| the jousters | the show | 35 | friendly, and immune anyway | the same |
| the kegs, the flame | the subjects | GO, faction 0 | usable | usable, but Orko cannot hold 41677 (races 589) |
| Colonel Driscol 62484 | giver and ender | 12 | friendly | hostile |
| Dark Iron 62169-62173 | around the kegs | 54 | hostile (32-33) | hostile |
| Bristlewhisker Slaves 62491 | around the kegs | 25 | not hostile | not hostile |
| the helper 8662, the credit 60070 | summoned / never spawned | 35 | n/a | n/a |

Lead faction:
- **nw-keg: One** (Alliance). 41677 is Alliance only, and its giver is the Stormwind garrison of Northwind. Pali would read the same.
- **nw-joust: One** (neutral content, One by default). The show favours no faction, but it plays in an Alliance town whose guards
  attack a Horde watcher, so Orko could not stand at the watch spot. trt's refusal of a second Horde character does not matter
  here: both cards need one player.

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| nw-keg | `Darker-than-Iron` | One | i1 / i2 / w2 | i3 / w1 | Setup; Keg A; Keg B; Complete; Respawn; Cleanup | KG1-KG11, Q2 (KG12 read from the spell, not run) | about 7 min |
| nw-joust | `Jousting-Show` | One | i1 / i2 / w2 | i3 / w1 | Setup; Wait; Show; After | W2, J1, J4, J6-J15 (J3, J19 recorded / premise) | S + 2 min (DECISIONS 1) |

Each is one card for both modes, with no `-cpp` twin. How a card tells the modes apart:
- nw-joust reads `.npc aiinfo` on the duke (W2).
- nw-keg has no in-game read of a GO hook, so the run's world is the mode (i1 / i2 / w2 C++, i3 / w1 rows), and `.gobject info` is
  recorded.

`expect_fail` per world, on i3 / w1 only, naming R1. They are lifted when R1 is applied and its run is green.
- nw-keg: KG2, KG4, KG5, KG7, KG8, KG9 and KG11's click (part A). The steps after a failed gossip are "nelze posoudit" by their
  premise. KG3, KG6 and KG10 ("nothing shown") are green on both today and after R1.
- nw-joust: W2's EventAI line and J1, J4, J6-J15 (part B). On a rows world today the Show step is silent. No `wait_for` hangs on any
  show line (lesson e), so a silent rows run ends normally, red only where expect-failed.

Module defects that the SHEET only notes (8.2) are recorded, not expect-failed.

Expected:
- **C++:** green (nw-joust at the scaled interval once DECISIONS 1 is in the lab, else at 90 min).
- **Rows today:** nw-keg red from Keg A (no gossip), expect-failed; nw-joust red at W2 and every show read, expect-failed; the
  "nothing" checks green.
- **Rows after R1:** green.

**No cut into sub-cards:**
- nw-keg: KG9 needs KG4's credit in the same quest log, and KG11 needs KG4's explosion 300 s earlier.
- nw-joust: one show is one indivisible 43 s run.

**Split across worlds:** yes. Each card is one file, run on a C++ world and on a rows world.

### 5.1 Card specs

Build both with a generator `test-cases/Northwind/nw_cards.py`. It copies the helpers as they stand:
- the quest log reads `trtq` / `trtqc` and the gossip reads `trtgo` / `trtgt` / `trtgsel` (`test-cases/Azshara/az_cards.py:567-587`);
- the GO click `{ click = { object = <guid> } }` (as `test-cases/Crescent-Grove/_dungeon/cg-strongbox`);
- `gps_probe(mark)` (`test-cases/Blackrock-Spire/bs_cards.py:543-549`): it selects One himself (`TargetUnit('player')`) before
  `.gps`, so the reply always lands in chat;
- the hops' z from a floor table `nw_floor.tsv` (vmapfloor, lab point 7.1).

Each card's `[card]`:
- `dungeon = "Northwind"`, `family = "nw"`, `suites = ["Northwind"]`, `covers = ["modules/mod-zone-northwind/"]`;
- `depends` = `core:modules/mod-zone-northwind/`, the rows update `rows:<stamp of nw-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2) and the rows run (i3 / w1), the world line, the `expect_fail`s, and the
  `Lead faction:` line.

Quotes cite the row ids. English text. No task ids in code comments.

Rules both cards keep:
- **The Setup is the shortest legal way to the subject.** `.gm on`, `.god on`, one hop, wait 8 s, the premises, `.gm off`.
  `forbid_err` from the Setup.
- **Played where a player can.** The keg is right-clicked from within 3 yd and its option picked, GM off. The show is watched, GM
  off.
- **Every window hangs on a mark set by an act** (c a click, p a pick, t0 the evade, j a probe) **and ends inside its step.** A
  window closes on its end mark (lesson d).
- **No `wait_for` on a line one mode may never produce** (lesson e). Every long wait is plain, with `gps_probe`s, so a chat forbid
  always has a chat line in its window (lesson d).
- **GM off for every despawn read.** A GM is sent despawned objects (lesson a), so no `.gm on` falls inside a `go-` / `gone` / `go+`
  window. The first read after a `.gm off` waits 3 s, so an object sent under GM has left by then.
- Texts are assumptions until the first run records them (lesson c: the client is benilla). The SHEET's quotes come from the rows
  and the C++. Section 7 asks the lab to record the client's forms.
- No escort, follow or melee is played, so the escort lessons do not apply. If trash reaches One anyway, One does not swing (god
  mode on), and the FALLBACK `.aoedamage` count is recorded.

#### nw-keg (folder `Darker-than-Iron`)

Lead faction: One (Alliance), because 41677 is Alliance only (races 589) and is given by the Stormwind garrison.
`trash = "the Dark Iron around kegs A and B"`, because a level 60 pulls them from about 23 yd (1.2).

- **Setup:**
  - `.gm on`, `.god on`, the hop to 3 yd off keg A 5025734 (floor table), wait 8 s.
  - FALLBACK `.aoedamage 100000 35` (the Golem 2585899, Supervisor 2585873, Slave Driver 2585874, Firecaller 2585868 and any slave
    in reach), count recorded. `.gobject info 5025734` recorded (W2).
  - `.quest remove 41677` (FALLBACK, a leftover of an aborted run). `.gm off`, wait 3 s.
  - One clicks A, mark c0. Check: no gossip frame at c0+2 (KG3; KG1 premise: no "too far" error).
  - `.gm on`, `.quest add 41677` (FALLBACK, Q1), `.quest status 41677` (premise: "[INCOMPLETE]"), `.gm off`, wait 3 s. Check:
    `trtq('Darker than Iron')` shows "Gunpowder kegs exploded: 0/15" (Q2).
- **Keg A:**
  - One clicks A, mark c1. Checks: `trtgt('single spark could obliterate')` 'ok' and `trtgo()` = `[Blow up the keg]` within
    c1..c1+2 (KG2).
  - `trtgsel('Blow up the keg')`, mark p1. Checks by p1+2: the gossip frame closed and the log at 1/15 (KG4); `go+ 2000838` in
    p1..p1+2 (KG5).
  - One clicks A again at p1+2, mark c2. Check: no gossip frame by c2+2 (KG6).
  - Wire reads: `seen 8662` and `spell 27745 by 8662` in p1+4..p1+7 (KG7); `go- 2020173` in p1+4..p1+8 (KG8); `gone 8662` in
    p1+6..p1+9 (KG7); `go- 2000838` in p1+5..p1+9 (KG5). Recorded: the helper's `move` line (KG12 is no longer recorded: a min-0 line judges nothing).
  - `gps_probe` at p1+9, end mark e1 = p1+10. The step's chat forbids (any "Darker than Iron" line above 1/15) close on e1.
- **Keg B:**
  - `.gm on` (A is sent again under GM, and leaves after `.gm off`), the hop to 3 yd off B 5025733, FALLBACK `.aoedamage 100000 25`
    (the Demolisher 2585875 and any survivor), count recorded, `.gm off`, wait 3 s.
  - One clicks B, mark c3: the same reads as KG2. The pick, mark p3: the log at 2/15 by p3+2 (KG9). `go- 2020173` in p3+4..p3+8.
- **Complete:**
  - `.gm on`, `.quest complete 41677` (FALLBACK: 13 more kegs are KG9 again), `.quest status 41677`. Premise: "Quest ID: 41677 -
    [COMPLETE]" (lesson b: the server's status, not the client's flag). `.gm off`, wait 3 s.
  - One clicks C 5025732 (3.4 yd off B), mark c4. Check: no gossip frame at c4+2 (KG10).
- **Respawn:**
  - `.gm on`, `.quest remove 41677`, `.quest add 41677` (the quest incomplete again), the hop to W (1.2), `.gm off`. All of this
    ends before p1+250.
  - Wait at W with a `gps_probe` every 30 s. No GM command in p1+250..p1+312.
  - Check: `go+ 2020173` in p1+300..p1+312 (KG11: A is back). B's respawn falls at p3+305, later than this window's end, because
    p3 is at least 15 s after p1.
  - `.gm on`, the hop to A, FALLBACK `.aoedamage 100000 35` (the Dark Iron are back too), count recorded, `.gm off`, wait 3 s.
  - One clicks A, mark c5. Check: the gossip opens again within c5..c5+2 (KG11: the no-interact flag was reset by the despawn).
    `CloseGossip()` without a pick.
- **Cleanup (not judged):** `.gm on`, `.quest remove 41677`, `.gm off`.

#### nw-joust (folder `Jousting-Show`)

Lead faction: One (neutral content, the default). The show favours no faction, but it plays in an Alliance town, so a Horde watcher
would be attacked by its guards.
`trash = "none"`, because every unit within 45 yd of the watch spot is faction 12 (1.2).

S is the show's interval on the world that runs the card: 5400 s live, or the lab's scaled value (DECISIONS 1, flag
`tested-scaled`).
- **Setup:**
  - `.gm on`, `.god on`, the hop to the watch spot (1.2), wait 8 s.
  - The duke selected (`TargetByName('Duke Sherwood')`, a frame's wait, FALLBACK), then `.npc aiinfo`. Check per world (W2): the
    script `npc_duke_sherwood` on i1 / i2 / w2; `EventAI` on i3 / w1 (expect_fail R1 today).
  - `.npc evade` on the duke, mark t0 (FALLBACK: no player can start the show. The evade's `Reset` sets the timer to S on both
    modes: `ScriptedAI.cpp:88-106`, `nw:218-230`; for R1 its evade event's `SET_EVENT_TIMER`).
  - `.gm off`.
- **Wait:** a plain wait to t0+S-10, with a `gps_probe` every 60 s (a 90 min wait is 90 probes).
  - Check: no "Duke Sherwood yells" before t0+S-10 (the evade restarted the timer: an earlier show would mean it did not).
  - `gps_probe`, mark j = t0+S-8.
- **Show:** s = t0+S, so j+8. Every window below is on j, and the step ends at j+60.
  - J6: one "Duke Sherwood yells" in j+7..j+11. The run records the line's text, which names the pairing (J3).
  - J4: two `seen` lines of jouster entries (62691-62696, 62702-62705) in j+7..j+11.
  - J7: `run to` the two ready points (-7534.9 1064.0, -7540.1 996.9) in j+11..j+16; the say "Hopefully I don't get too much dust
    tossed my way." in j+11..j+16.
  - J8: the yell "Now, let us determine which knight will bring glory to its homeland!" in j+22..j+27.
  - J9: "Onwards, to victory!" and the say "Here it comes!" in j+31..j+36; the two charge points (-7534.8 1030.0, -7540.2 1029.9)
    in j+31..j+36.
  - J10: exactly one `spell 42035 by` in j+34..j+39. Recorded: its target, and whether a hit or "Immune" follows (the defeated is
    `IMMUNE_TO_NPC`, lab point 7.8).
  - J11: exactly one "dies." line in j+34..j+41 (only "dies." lines are counted).
  - J12: one more duke yell and `run to -7534.5 996.2` in j+38..j+42.
  - J13: the say "What a masterful display. A bliss to behold time and time again." in j+40..j+45.
  - J14: "knightly joust!" in j+43..j+47; `run to -7519.6 985.3` in j+43..j+47.
  - J15: two `gone` lines of jouster entries in j+49..j+55.
  - Chat forbids from j to j+60: a second "dies." line, and a sixth duke yell. `gps_probe` at j+58, end mark j+60.
- **After:** wait 15 s, with a `gps_probe` at j+73 and an end mark at j+75. Check: no "Duke Sherwood yells" in j+60..j+75 (J15: no
  new show before S).

The jousters' entries vary by pairing. A check that takes any of the ten entries is a trt question (7.9). Without it, the generator
emits J4 and J15 as recorded reads, and the subject is carried by the fixed points (J7, J9, J12, J14), the shared lines and the
"dies." count.

## 6. Open checks (the lab, read-only)

Ten points: nine SELECT groups and one log read. Answer per world in the port notes, then add a
section 9.x here. Points 1, 3, 4 and 5 decide whether a world can run the cards.

1. The duke, the spectator and the jousters (W2, J1, J19):
   ```sql
   SELECT `entry`, `name`, `faction`, `npc_flags`, `unit_flags`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (62162, 62452, 62691, 62692, 62693, 62694, 62695, 62696, 62702, 62703, 62704, 62705, 8662, 60070, 62484);
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z` FROM `creature` WHERE `id` IN (62162, 62691, 62692, 62693, 62694, 62695, 62696, 62702, 62703, 62704, 62705, 8662, 60070) OR `guid` = 2589385;
   SELECT COUNT(*) FROM `creature_ai_events` WHERE `creature_id` IN (62162, 62452, 62691, 62692, 62693, 62694, 62695, 62696, 62702, 62703, 62704, 62705);
   ```
   Expected: as `w0510` / `w0709`. 62162 `ai_name` '' with `script_name` 'npc_duke_sherwood'. Exactly one duke (2584375) and the
   spectator 2589385 (62452). No jouster, helper or credit spawned. 0 events.
2. The show's texts (J6-J14):
   ```sql
   SELECT `entry`, `chat_type`, LEFT(`male_text`, 60) FROM `broadcast_text` WHERE `entry` BETWEEN 6216210 AND 6216226 OR `entry` BETWEEN 6269001 AND 6269003;
   ```
   Expected: 20 rows as `w0709:21-40`; chat_type 1 for the yells, 0 for the says.
3. The keg and the flame (KG1, R1):
   ```sql
   SELECT `entry`, `type`, `displayId`, `name`, `faction`, `flags`, `data0`, `data1`, `data3`, `script_name` FROM `gameobject_template` WHERE `entry` IN (2020173, 2000838);
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `animprogress`, `state`, `spawn_flags` FROM `gameobject` WHERE `id` IN (2020173, 2000838);
   ```
   Expected: 2020173 type 1, flags 32, data 0; 2000838 type 5. 25 + 1 keg rows as `w0605` (300 s, `animprogress` 100); no 2000838.
   Record `script_name` exactly ('0' or '').
4. The quest (Q1-Q3, R1):
   ```sql
   SELECT `entry`, `RequiredRaces`, `MinLevel`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOCount1`, `ObjectiveText1`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` = 41677;
   SELECT * FROM `creature_questrelation` WHERE `quest` = 41677;
   SELECT * FROM `creature_involvedrelation` WHERE `quest` = 41677;
   SELECT COUNT(*) FROM `quest_start_scripts` WHERE `id` = 41677;
   SELECT COUNT(*) FROM `quest_end_scripts` WHERE `id` = 41677;
   ```
   Expected: races 589, 60070 x 15, scripts 0; giver and ender 62484; 0 and 0.
5. Nothing scripts either today, and R1's block is free (D1-D5, 1.8):
   ```sql
   SELECT COUNT(*) FROM `npc_text` WHERE `ID` = 30589 OR `ID` BETWEEN 4800001 AND 4800099;
   SELECT COUNT(*) FROM `broadcast_text` WHERE `entry` BETWEEN 4800001 AND 4800099;
   SELECT COUNT(*) FROM `gossip_menu` WHERE `entry` BETWEEN 4800001 AND 4800099;
   SELECT COUNT(*) FROM `gossip_menu_option` WHERE `menu_id` BETWEEN 4800001 AND 4800099;
   SELECT COUNT(*) FROM `gossip_scripts` WHERE `id` BETWEEN 4800001 AND 4800099;
   SELECT COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 4800001 AND 4800099;
   SELECT COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 4800001 AND 4800099;
   SELECT COUNT(*) FROM `creature_ai_scripts` WHERE `id` BETWEEN 4800001 AND 4800099;
   SELECT COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 4800001 AND 4800099;
   SELECT * FROM `gameobject_use_generic_script` WHERE `entry` = 2020173;
   SELECT `id` FROM `gameobject_scripts` WHERE `id` IN (SELECT `guid` FROM `gameobject` WHERE `id` = 2020173);
   ```
   Expected: 0 / empty everywhere. If a table is named otherwise on a world, record that name.
6. The hostiles at kegs A and B (1.2):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `wander_distance`, `movement_type` FROM `creature` WHERE `guid` IN (2585899, 2585873, 2585874, 2585868, 2585875, 2585898);
   ```
   Expected: as 1.2, 300 s respawn; the Golem and the Supervisors wander 10 yd.
7. The factions (4.1):
   ```sql
   SELECT `id`, `faction_id`, `our_mask`, `friendly_mask`, `hostile_mask` FROM `faction_template` WHERE `id` IN (12, 25, 35, 54);
   ```
   Expected: as `ft`; 54 `hostile_mask` 1; 25 and 35 not hostile to players.
8. The spells (J10, KG7, KG12):
   ```sql
   SELECT `entry`, `name`, `castingTimeIndex`, `effect1`, `effectImplicitTargetA1`, `effectImplicitTargetB1`, `effectRadiusIndex1`, `spellVisual1` FROM `spell_template` WHERE `entry` IN (42035, 27745);
   ```
   Expected: as `st` (42035 dummy, 27745 instant area damage).
9. The column types R1 relies on (8.2):
   ```sql
   SELECT `TABLE_NAME`, `COLUMN_NAME`, `COLUMN_TYPE` FROM `information_schema`.`COLUMNS` WHERE `TABLE_SCHEMA` = DATABASE() AND (`TABLE_NAME`, `COLUMN_NAME`) IN (('gossip_menu','entry'), ('gossip_menu_option','menu_id'), ('npc_text','ID'), ('broadcast_text','entry'), ('gossip_scripts','id'), ('generic_scripts','id'), ('creature_ai_events','id'), ('creature_ai_scripts','id'), ('conditions','condition_entry'), ('gameobject_template','type'), ('gameobject_template','data3'));
   ```
   Expected: mediumint (or wider) for every id; 4800099 fits even a signed mediumint (8388607).
10. The log read (W1): each world's start log holds `ldr:21` on i1 / i2 / w2. On i3 / w1 it holds no module line, or `ldr:17`.

## 7. Notes for the first runs, lab questions

1. The floors: z at 3 yd off kegs A, B and C, at W (-7058, -510) and at the watch spot (-7552, 1040). Check that One lands in sight
   of the object (C is on a ledge 8 yd above B), and that no click gets a "too far away" error.
2. The keg's gossip on the client: the exact strings of `trtgt` / `trtgo` for the hand-built text and its option. Record "Gunpowder
   kegs exploded: N/15" as the log shows it (lesson c).
3. The click at p+2 on a keg flagged `GO_FLAG_NO_INTERACT` (KG6): does benilla send the use at all? Record; the check is only "no
   gossip".
4. The wire at the explosion: `go+ 2000838` / `go- 2000838`, `seen 8662`, `spell 27745 by 8662` (any hit line?), the helper's
   `move`, `gone 8662`, `go- 2020173` and A's `go+ 2020173` at p1+300..p1+312, all GM off.
5. The `.aoedamage` counts at A (35 yd) and B (25 yd), and any `attack start` line at A, B, C or W. Does a respawned Dark Iron reach
   W (44 yd from the nearest spawn)?
6. `.quest status 41677` after `.quest add` and after `.quest complete`: record both lines.
7. The duke: `.npc aiinfo` on each world (the exact class string), and `.npc evade` with him seated (does his stand state stay 5?).
   On a rows world after R1: does the evade event's `SET_EVENT_TIMER` land at the evade itself?
8. The show on the wire: the `move` line's format for the run-to points (decimals), `seen` / `gone` of the two jousters, `spell 42035
   by` and its result on an `IMMUNE_TO_NPC` target, the "dies." line's form, and the yells' and says' forms. Record which pairing
   came.
9. For trt: can one check take alternatives (any of the ten jouster entries)? If not, J4 and J15 stay recorded (5.1).
10. An idle wait of S at the watch spot: with S = 5400 s, does the session stay connected for 90 min with only `.gps` probes?

## 8. Coverage check (Opus, 2026-11-14)

An independent inventory of the module (one named creature script, one global GO hook, 690 + 22 lines of C++, the README and the
conf). It is checked against the world rows on fork/1181dev b3a0eb938, and against the core's GO use, gossip, despawn, summon,
evade and AI-selection paths.

### 8.1 Every row to its card

Read by a card:
- nw-keg: KG1, KG2, KG3, KG4, KG5, KG6, KG7, KG8, KG9, KG10, KG11, Q2 (KG12 read from the spell, not run);
- nw-joust: W2, J1, J4, J6, J7, J8, J9, J10, J11, J12, J13, J14, J15 (J3 recorded, J19 a premise).

No card:
- M: W1 (a log read, 6.10);
- E: J5, J21, KG19, Q1, Q3, Q4;
- U: W3, J2, J16, J17, J18, J20, KG13, KG14, KG15, KG16, KG17, KG18.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev. Nothing here changes what a card reads, except item 1, which DECISIONS 1
needs for a scaled run. A16: the C++ is the reference until it is proven wrong, so items 1-4 and 7 need a decision before a change.

1. **Low.** The show cannot be started, and its timing cannot be changed (`nw:24`, `nw:196-252`, `nw:620-675`).
   - The only trigger is a fixed 90 min timer from the AI's creation or reset. The GM gossip that started a pairing is commented out.
   - No GM and no test can see a show without waiting 90 min, and the timer's phase is unknown unless the duke is reset.
   - Fix: a conf knob `mod-zone-northwind.JoustIntervalSecs` (default 5400) read in the constructor and `FinishEvent`. Or restore
     the GM option behind its security check.
2. **Low.** The jousters are summoned `TEMPSUMMON_MANUAL_DESPAWN` (`nw:304-307`). The 60 s lifetime passed with them means nothing
   to that type.
   - If the duke dies mid-show, his `UpdateAI` stops and the jousters stand until he respawns and resets.
   - If his AI is replaced (a module unload, then a reload), the new AI does not know the old guids, and the jousters stand for good.
   - Fix: `TEMPSUMMON_TIMED_DESPAWN` with the 60 s the constant names (the show ends at 43 s). R1 mirrors the manual despawn
     today (D9) and changes with the module.
3. **Low.** The duke never fights back and has no death handling (`nw:232`; `UpdateAI` has no melee).
   - A Horde player can kill an elite 50 who only stands; the guards defend him. A death mid-show leaves the jousters (item 2).
   - Fix: a decision (DECISIONS 3). The default keeps it: he is a host, and R1 mirrors it with `COMBAT_HOLD`.
4. **Low.** The speaking spectator is found by the fixed guid 2589385 (`nw:76`, `nw:409-412`). A renumbering (this zone's spawns
   were renumbered and purged before, `w0530:13772`, `w0605`) silently mutes her three lines. Fix: the nearest living 62452 within
   30 yd of the duke, or a start-up log line when the guid has no spawn.
5. **Low.** `module unload` cannot switch the keg off (`nw:593-618`, `ScriptMgr.cpp:252-302`). The hook registry has no module
   ownership, so the keg AI is still made and the gossip hook still answers; only `Enable = 0` at the next start turns it off. A parity
   run made by `module unload` would still be C++ for the keg. Fix: a named script `go_dark_iron_gunpowder_keg` with `script_name`
   on 2020173 (a rows change on every world), as Balor's item 1.
6. **Low.** The keg's text lives only in C++ (`nw:73`, `nw:474-505`).
   - No `npc_text` 30589 exists, so a client that asks for it by id gets the core's "Greetings $N" (KG17).
   - The hand-built `SMSG_NPC_TEXT_UPDATE` repeats the core's gossip code, and the text has no translation row.
   - Fix: R1 adds `npc_text` 30589 (on both worlds); the module then drops the packet and keeps `SEND_GOSSIP_MENU(30589, ...)`.
7. **Low (cost).** Every keg is an active object (`nw:449`, again `nw:512`), and so is the duke (`nw:204`).
   - Once loaded, the quarry's grids never unload. Their Dark Iron and slaves keep updating with no player near.
   - The flame each explosion summons is not owned (`Object.cpp:2298-2301`: a GO summoner gives no owner). After its 6 s it is only
     deactivated, not deleted (`GameObject.cpp:768-781`), so each explosion leaves an invisible object on a map whose grids never
     unload. This is by reading; there is no lab proof.
   - Fix (also closes O3): drop `SetActiveObjectState` from the keg and the flame (the 5 s timer runs while its player stands by); `Delete()` the flame in
     `FinishExplosion` + 1 s, or summon it from the helper.
8. **Trivial.** A second player's pick during the 5 s does nothing, and his gossip stays open with no message (`nw:509-510`). Fix:
   `CLOSE_GOSSIP_MENU` before the early return (closes O2).
9. **Trivial.** Dead code: the commented gossip block (`nw:620-675`), the commented flag (`nw:205-206`), `GetVariationName` and
   `IsEventActive` (used by the dead block only), and `SUMMON_EVENT_LIFETIME` (item 2). Fix: delete, or revive with item 1.
10. **Doc.** `readme:14-15`: "the names find no script, and the core gives the creatures their `ai_name`". The duke's `ai_name` is
    '' (`w0709:46-49`), so off he gets the core's permit AI and no show. The keg has no rows at all, and its hook cannot be unloaded
    (item 5). Fix: "Enable = 0 at start only; off, there is no jousting show and quest 41677 cannot be completed until the rows
    package is applied".

Rows defects: **2**, both in one rows wip package `nw-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`).

The ids come from the free block **4800001-4800099**. It was checked three ways:
- `git grep -E "\b48000[0-9]{2}\b"` over `sql/`, `modules/` and `src/` on fork/1181dev b3a0eb938 finds nothing;
- every id is at most 4800099, far under 16777215 (and under a signed mediumint's 8388607);
- `git grep` over `test-cases/*/SHEET.md` on fork/tc/cards-new-way 08238f20c finds no other SHEET naming it. The claimed blocks
  (Loch Modan 38, Ashenvale 331, Winterspring 618, Arathi 45, Teldrassil 3568, Thunder Bluff 3057, Undercity 10181, Western
  Plaguelands 28, Westfall 54, Searing Gorge 51, Ironforge 52, Durotar 14, Moonwhisper 63, Wetlands 115, Thousand Needles 40,
  Burning Steppes 46, Balor 41698) all lie apart.

No quest script is planned. 41677 has `StartScript` and `CompleteScript` 0, the C++ has no quest hook, and no `quest_start_scripts` /
`quest_end_scripts` row 41677 exists on fork/1181dev (open check 4 confirms it per world). So nothing goes under the quest's own id.

The package is one dated update in `sql/database_updates/world/` (a stamp after 20261115020000 at build time), a copy in
`sql/d6/northwind_as_rows.sql`, and its restore file. Each id is deleted before it is inserted. It is described here in prose; the
SQL is the wip step's. Every row below mirrors a C++ line, cited; what no row can say is 1.9.

Ids used: `creature_ai_events` and `creature_ai_scripts` 4800001-4800005; `generic_scripts` 4800009-4800016, 4800020, 4800051,
4800052; `conditions` 4800030-4800036 and 4800061-4800075; `gossip_menu` 4800040; `broadcast_text` 4800041-4800042;
`gossip_scripts` 4800050. Outside the block only `npc_text` 30589, the module's own text id, which no row holds today (open check 5).

- **R1 part A (high): the keg has no rows** (D1, D2, D7, D8, D13). In `gossip_scripts` on a GO the source is the player and the target
  the keg (`Player.cpp:14396-14402`), so the steps on the keg swap them (as Balor's R1).
  1. `broadcast_text` 4800041: "<A single spark could obliterate everything around.>" (`nw:73`). `broadcast_text` 4800042: "Blow up
     the keg" (`nw:74`).
  2. `npc_text` 30589: `BroadcastTextID0` 4800041, `Probability0` 1, the other slots empty. The packet's slot 0 has probability 1
     and slots 1-7 ("Greetings $N") probability 0, so the client shows the same page (`nw:474-505`).
  3. `conditions`:
     - 4800030: `QUESTTAKEN` 9, value1 41677, value2 1 (incomplete);
     - 4800031: the same, with the reverse flag (41677 not incomplete);
     - 4800032: `OBJECT_DATA` 71, index 0, value 1, equal, with the swap flag (the keg is pending);
     - 4800033: the same with swap and reverse (the keg is not pending);
     - 4800034: `OR` of 4800031 and 4800032 (an inert click);
     - 4800035: `AND` of 4800030 and 4800033 (a pick that may explode).
  4. `gameobject_use_generic_script` (2020173, script 4800052, condition 4800034, flags 0x2 "handled if met"): an inert click ends
     there, as `OnUse` returning true (`nw:461-466`). It runs before the gossip and is not skipped for a GM (D13;
     `GameObject.cpp:1552-1571`).
  5. `generic_scripts` 4800052: one `TERMINATE_CONDITION` row on 4800034, which holds whenever the row ran, so it only ends.
  6. `gossip_menu` 4800040: `text_id` 30589, `condition_id` 4800030.
  7. `gossip_menu_option` (4800040, 0): the talk icon as `nw:468`, the text and `option_broadcast_text` 4800042, `option_id` 1,
     npcflag 1, `action_menu_id` -1 (O2), `action_script_id` 4800050, `condition_id` 4800030.
  8. `gossip_scripts` 4800050:
     - delay 0, in this order: `TERMINATE_CONDITION` on 4800035 when false, swapped (the re-check of `nw:509-510`; a losing or late
       pick gets nothing); `SET_OBJECT_DATA` index 0 = 1 on the keg (the pending mark); `KILL_CREDIT` 60070 to the player (`nw:514`);
       `SUMMON_OBJECT` 2000838 from the keg, `OFFSET_SOURCE` z 0.6, respawn time 6, facing 0 (`nw:549-568`); `MODIFY_FLAGS`
       `GAMEOBJECT_FLAGS` set `IN_USE | INTERACT_COND` on the nearest 2000838 within 1 yd of the keg (the flame's flags; its
       template is shared with mod-miscellaneous, so it is not changed); `MODIFY_FLAGS` set `GO_FLAG_NO_INTERACT` on the keg
       (`nw:516-519`);
     - delay 5000 (`nw:522-547`): `TEMP_SUMMON_CREATURE` 8662 from the keg, `OFFSET_SOURCE` z 0.6, timed despawn 2000 ms, its
       script 4800051; `DESPAWN_GAMEOBJECT` the keg with a respawn delay of 300; `SET_OBJECT_DATA` index 0 = 0 on the keg.
  9. `generic_scripts` 4800051 (the helper itself, `nw:570-590`): `CAST_SPELL` 27745 on itself, not triggered; `SET_SCALE` 0.5;
     `MOVE_TO` `DISTANCE_SOURCE` 1.5 yd at a random angle, over 750 ms (speed 2).
  10. `gameobject_template` 2020173: `type` 1 -> 2 (QUESTGIVER) and `data3` 0 -> 4800040 (O1, DECISIONS 2). The restore file sets them
      back.
  11. No gate: the AI's `OnUse` keeps these rows unreached on a C++ world (1.8).
  - Wip checks:
    - the QUESTGIVER keg keeps `GO_FLAG_NODESPAWN` and no respawn delay at load (`GameObject.cpp:1111-1117`; `noDamageImmune` 0 as
      the BUTTON's), so only the script's 300 s despawns it;
    - the despawn resets the template flags (`animprogress` 100, `GameObject.cpp:751-763`), as KG11 needs;
    - each condition's side: the use row and the option read the player as target and the keg as source; the terminate row is
      swapped to read the same way (`ScriptCommands.cpp:1932-1951`);
    - the flame's `MODIFY_FLAGS` finds the flame summoned by the row before it;
    - -1's `TalkedToCreature(2020173)` credits nothing (no quest speaks to that entry);
    - "should not greet" (`Player.cpp:14262-14266`) is never reached for an inert click, because the use row ends it first.
- **R1 part B (medium): the show has no rows** (D3, D4, D5, D6, D9).
  1. `creature_template` 62162: `ai_name` '' -> 'EventAI' (`script_name` stays, so the C++ still wins on a module world). The
     restore sets ''.
  2. `creature_ai_events` and their `creature_ai_scripts` (the duke):
     - 4800001: `EVENT_T_TIMER_ALIVE` (38), precise, one-shot, disarmed at creation. It counts in and out of combat, as `UpdateAI`
       does (`nw:234-252`). Script: `START_SCRIPT` 4800010.
     - 4800002: spawned, mode 0 (creation and respawn). Script: `SET_ACTIVEOBJECT` 1 (`nw:204`); `SET_EVENT_TIMER` 4800001 to
       5400000; `START_SCRIPT` 4800009. This is the constructor and the `Reset` at a respawn (`nw:196-230`).
     - 4800003: evade. Script: `SET_EVENT_TIMER` 4800001 to 5400000; `START_SCRIPT` 4800009. This is `Reset` at an evade
       (`ScriptedAI.cpp:88-106`, `nw:218-230`), and what the card's `.npc evade` anchors on.
     - 4800004: death. Script: `SET_OBJECT_DATA` index 0 = 0 on the duke. The show's next step then ends it, and the jousters stand
       until his respawn, as the C++ leaves them (D9).
     - 4800005: aggro. Script: `COMBAT_HOLD` 1 with flag 0x4: no target, no swing, no chase, no self-evade, while the timers run on.
       This is the empty `AttackStart` and the `UpdateAI` with no melee (`nw:232`, `nw:234-252`).
  3. `generic_scripts` 4800009 (the end of a show, the duke as source): `DESPAWN_CREATURE` on each of the ten jouster entries within
     100 yd, missing ones skipped; `SET_OBJECT_DATA` index 0 = 0 on the duke (`nw:218-221`, `nw:424-434`).
  4. `generic_scripts` 4800010: `START_SCRIPT` 4800011 at 20 % and 4800016 at 80 %. `generic_scripts` 4800016: `START_SCRIPT` with
     `SF_GENERAL_UNIFORM_PICK` over 4800012-4800015. Each pairing gets 20 %, as `urand` over five (`nw:266-269`).
  5. `conditions` 4800036: `OBJECT_DATA` index 0 = 1 with the swap flag (the duke's show is running).
     4800061-4800075, three per pairing k = 0-4 in `nw:125-192`'s order: 4800061 + 3k `NEARBY_CREATURE` the winner within 80 yd;
     4800062 + 3k the same for the defeated; 4800063 + 3k `AND` of the two with the reverse flag (a summon is missing).
  6. `generic_scripts` 4800011-4800015, one per pairing, the duke as source (`nw:279-391`):
     - delay 0, in this order: `SET_OBJECT_DATA` index 0 = 1 on the duke; `TEMP_SUMMON_CREATURE` the winner at his spawn point and
       the defeated at his, each manual despawn (as `nw:304-307`) with script 4800020; then, with condition 4800063 + 3k (a summon
       failed, `nw:308-314`): `SET_EVENT_TIMER` 4800001 to 30000, `START_SCRIPT` 4800009, `TERMINATE_CONDITION` on 4800063 + 3k;
       then `TALK` the pairing's intro (`nw:327`).
     - Every later delay starts with `TERMINATE_CONDITION` on 4800036 when false (the duke died or was reset: the steps stop).
     - 4500: `MOVE_TO` the winner and the defeated (each by entry, swapped to the source) to their ready points, run;
       `TALK` 6269001 by the spectator (buddy guid 2589385, `nw:409-412`).
     - 16000: `TALK` 6216215.
     - 24500: `TALK` 6216216; `TALK` 6269002 by the spectator; `MOVE_TO` both to their charge points, run.
     - 28251: `CAST_SPELL` 42035, triggered, the winner on the defeated.
     - 28751: the winner kills the defeated (`DEAL_DAMAGE` 100 %, the winner as dealer).
     - 31751: `TALK` the pairing's victory yell; `MOVE_TO` the winner to the victory point, run.
     - 34000: `TALK` 6269003 by the spectator.
     - 36500: `TALK` the pairing's glory yell; `MOVE_TO` the winner to the exit, run.
     - 43000: `DESPAWN_CREATURE` both (the defeated's corpse too); `SET_OBJECT_DATA` index 0 = 0; `SET_EVENT_TIMER` 4800001 to
       5400000 (`FinishEvent`, `nw:381-391`).
  7. `generic_scripts` 4800020 (each jouster itself, at its summon; `nw:319-320`, `nw:403-407`): `SET_REACT_STATE` passive;
     `MODIFY_FLAGS` `UNIT_FIELD_FLAGS` set `IMMUNE_TO_PLAYER | IMMUNE_TO_NPC | NON_ATTACKABLE_2 | PACIFIED`.
  8. No gate: the scripted AI is chosen before `ai_name` (1.8).
  - Wip checks:
    - the moves as `MoveCreature` (`nw:393-401`): run, straight path, forced destination;
    - `DEAL_DAMAGE` kills a target flagged `IMMUNE_TO_NPC`, as `Unit::Kill` does;
    - the 43000 despawn finds the defeated's corpse by entry;
    - a `TALK` by a buddy guid in another cell of the same grid;
    - `NEARBY_CREATURE` sees a summon made by an earlier row of the same delay, and same-delay rows run in row order;
    - the `SET_EVENT_TIMER` values sit on a lab overlay for the scaled run (DECISIONS 1).
- Post-check: on a rows world nw-keg and nw-joust turn green with the same windows, and their R1 `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | KG2 when no gossip opens or its text or option differs (rows today); KG4 / KG9 when the count does not move; KG5 / KG7 / KG8 when no flame, helper, cast or despawn comes; KG11 when A does not come back, or comes back unusable (the flag left set); KG3 / KG6 / KG10 when a gossip opens. W2 when the AI is the other mode's; J1 when the evade did not restart the timer (an early yell) or no show comes at S; J6-J15 when a line, point, cast or death is missing or doubled |
| 2. GM-set vs played | (the character: 4.1) played: every keg click and pick, GM off; the show watched, GM off. GM-set: the hops, god mode, the trash clears at A and B, the quest by FALLBACK, its completion (13 kegs short), `.quest status`, `.gobject info`, `.npc aiinfo`, and `.npc evade` (no player can start the show) |
| 3. places a player cannot reach | none: the quarry and the tilting ground are walkable; the hops replace the walks |
| 4. which world | nw-joust: `.npc aiinfo` (W2). nw-keg: the run's world; no in-game read of a GO hook; `.gobject info` recorded |
| 5. shortcut kills | `.aoedamage` at A (twice) and B: trash, not a subject, counts recorded |
| 6. anchored windows | nw-keg: c0-c5 and p1, p3, every despawn read on its pick; nw-joust: t0 (the evade) and j (a probe at t0+S-8); every window ends inside its step |
| 7. scaled | nw-joust's S (DECISIONS 1): a lab knob proves the show on a short interval; the live 5400 s is proven by reading the conf / the rows back after the run (`tested-scaled`), or by one unscaled run |
| 8. what the card does not see | the E and U lines (section 3); the flame's and the slam's look; J3's other four pairings (one per run); the defects in 8.2 |
| 9. console errors | `forbid_err` from the Setup; none expected. A "too far away" line would mean a bad hop spot (7.1) |
| 10. staleness | `depends` = `core:modules/mod-zone-northwind/`, `rows:<stamp of nw-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | nw-keg: one hop and one clear to A, the quest by FALLBACK; B's hop and clear and the wait spot sit in their own steps. nw-joust: one hop, the AI read and the evade |
| 12. the lead's faction | One for both: Alliance quest and Alliance town (4.1) |

## DECISIONS (for the reviewer; the default first)

None plans a rows divergence as accepted (the rule of 2026-11-14). Where the rows cannot say a thing, the choice is between a module
fix and a generic core command (1.9).

1. How nw-joust waits for the show (8.2 item 1).
   - Default: the conf knob `mod-zone-northwind.JoustIntervalSecs` (5400) in the module fix, set to 120 on a lab overlay. R1's
     `SET_EVENT_TIMER` values get the same 120 s on the rows lab overlay. Restore and proof per the scaled-constant rule; the card is
     `tested-scaled`.
   - Alternative: no code change. One unscaled run per mode, 92 min each (lab point 7.10).
   - Alternative: J1 and J4-J15 stay U (eyes only).
2. The keg's gossip carrier (O1, D12).
   - Default: R1 makes 2020173 a QUESTGIVER with `data3` 4800040 now (rows only). Both worlds then behave alike, and the residue
     (5.56 yd reach, the cursor) is the same on both. The generic core command `SCRIPT_COMMAND_SEND_GOSSIP_MENU` is filed as a
     follow-up; once it is in, the keg goes back to a BUTTON with a use row.
   - Alternative: hold R1 part A until the core command exists, so the type never changes.
3. The duke attacked (8.2 item 3, D4).
   - Default: keep the C++ (he never fights back); R1 mirrors it with `COMBAT_HOLD`.
   - Alternative: a module fix gives him melee, and R1 then drops the hold.
4. The lead faction.
   - Default: **One** for both.
   - Alternative: Pali (the same reads). Orko cannot hold 41677 and would be attacked at the watch spot.
5. The quest's way in.
   - Default: FALLBACK `.quest add 41677` (the giver is about 1165 yd away and is base data).
   - Alternative: a step that walks to Colonel Driscol and accepts it.
6. The turn-in and the other 13 kegs.
   - Default: `.quest complete 41677` after two played kegs; the turn-in is not played (base data).
   - Alternative: 15 played kegs and a turn-in (about 15 more minutes, more trash).
7. The active keg and flame (O3, 8.2 item 7).
   - Default: the module fix drops the active state of the keg and the flame, and deletes the flame. R1 then sets nothing and is
     exact.
   - Alternative: keep the C++. R1 gives the 26 keg spawns `spawn_flags` 1 (the quarry's grids load at the map's start on both
     worlds), and the flame waits for a core `SET_ACTIVEOBJECT` on a GameObject.
8. The losing picker's gossip (O2, 8.2 item 8).
   - Default: the one-line module fix closes the gossip before the early return. R1's `action_menu_id` -1 is then exact.
   - Alternative: keep the C++, and add a generic core command `SCRIPT_COMMAND_CLOSE_GOSSIP`; R1 then uses `action_menu_id` 0 and
     closes from the script.
9. `module unload` (8.2 items 5 and 10).
   - Default: fix the README now (Enable 0 at start only), and keep the global hook.
   - Alternative: the named script `go_dark_iron_gunpowder_keg`, with `script_name` on 2020173 on every world.

## Counts

47 mechanic rows: M 24, E 11, U 12. 23 of the 24 M are read by a card; W1 has none (a log read). KG1, Q2 and J19 (E) are read as
premises, and J3 / KG12 are recorded.

| Class | Rows |
|---|---|
| M (24) | W1, W2, J1, J4, J6, J7, J8, J9, J10, J11, J12, J13, J14, J15, KG2, KG3, KG4, KG5, KG6, KG7, KG8, KG9, KG10, KG11 |
| E (11) | J3, J5, J19, J21, KG1, KG12, KG19, Q1, Q2, Q3, Q4 |
| U (12) | W3, J2, J16, J17, J18, J20, KG13, KG14, KG15, KG16, KG17, KG18 |

D: 14:

| Class | Count | D |
|---|---|---|
| rows wrong (closed by R1) | 9 | D1, D2, D3, D4, D5, D6, D7, D8, D13 |
| module wrong | 1 | D10 |
| equal on both | 2 | D9, D11 |
| open (1.9) | 2 | D12 (O1), D14 (O3) |
| accepted | 0 | |

Open items the rows cannot say: 3. O1 the gossip on a BUTTON (rows-only now, with the same residue on both worlds; exact with a core
`SEND_GOSSIP_MENU`); O2 the losing picker's gossip (module fix; else a core `CLOSE_GOSSIP`); O3 the active keg and flame (module fix;
else `spawn_flags` plus a core `SET_ACTIVEOBJECT` on a GameObject).

Module defects: 10 items: low 7 (items 1-7), trivial 2 (items 8, 9), doc 1 (item 10). Rows defects: 2 (R1 part A high, part B
medium), one package `nw-rows`, ids 4800001-4800075 from the free block 4800001-4800099, plus `npc_text` 30589. Rows wip:
**needed**.

Old cards: none touches the module, so none is removed or rewritten. The Gnomeregan, Razorfen Downs, Shadowfang Keep and Balor hits
are other modules' and are kept.

Open checks: 10 (6.1-6.10).

New cards: 2, both led by One (Alliance; the show is neutral content in an Alliance town):

| Folder | Cards |
|---|---|
| `Darker-than-Iron` | nw-keg |
| `Jousting-Show` | nw-joust |
