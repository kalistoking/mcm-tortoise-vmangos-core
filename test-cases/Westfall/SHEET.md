# Westfall (map 0, zone 40): the audit sheet

Opus 5.5, 2026-11-14 (the coverage check of the zone module). Same structure as `test-cases/Loch-Modan/SHEET.md`,
`test-cases/Silverpine-Forest/SHEET.md` and `test-cases/Thunder-Bluff/SHEET.md`; the escort model is Loch Modan's Miran (an
`npc_escortAI` started at a quest accept) and its review `test-cases/Loch-Modan/REVIEW-cards.md`. the owner’s rule of
2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows
identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (DA4, WV2 ...) are cited
in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.7.

It covers the whole module `modules/mod-zone-westfall`: **one registered name**, a legacy named script (`wf:410-419`):
- `npc_daphne_stilwell` (Daphne Stilwell 6182): an `npc_escortAI` (`wf:70-375`) and the quest accept hook (`wf:377-403`). The
  accept of 1651 "The Tome of Valor" (the Paladin's quest) makes her say 2360 and run the 19 points of `script_waypoint` 6182 from
  her farm to the hut: at point 4 she takes a rifle, at points 7, 8 and 9 (one spot by the hut, waits 15, 15 and 10 s out of
  combat) she calls three waves of Defias Raiders 6180 (3, 4 and 5) down the hill; each wave cleared gives a line (5269, 2369,
  2358). At point 10 she walks, at 11 she says 3090, at 13 she puts the rifle away, and at 17 the escort's player (with his group)
  has 1651 complete and she is put back at her spawn at once. She fights at range without chasing (Shoot 6660). A lost player
  (dead or beyond 100 yd) or her death fails 1651.
- The same hook, for the accept of 1652 (the next quest of the chain), makes her vanish and reappear at her spawn (`wf:394-400`).

With them, the base data those hooks lean on: her template, spawn and idle loop, the path, the five texts, the raiders' template
and own EventAI rows, the factions 17 and 231, the quest chain 1649 -> 1650 -> 1651 -> 1652, and the escort base
`ScriptedEscortAI.cpp` (the 100 yd lost check, the fail, the assist, the respawn).

**Count:** 42 mechanic rows: M 21, E 9, U 12 (20 M read by a new card; W1 is a log read for the lab). **Cards: 3** new (`wf-` prefix,
none exist): wf-tome, wf-tome-lost and wf-tome-group. No old card covers the module. **Rows today** (fork/1181dev **cd020242e**, the base world and
every dated update): Daphne has `ai_name` '' (so `AggressorAI`), quest 1651 has no `StartScript`, and nothing names 6182, 1651 or
1652 in `creature_movement_template`, `creature_ai_events`, any script table, `sql/d6` or `sql/wip_updates`; no 6180 is spawned
anywhere. On a rows world the accept is silent, she keeps walking her loop, and **quest 1651 can never be completed** (an event
quest, `SpecialFlags` 2), so 1652 and the rest of the Paladin's Tome of Valor chain can never be taken. **A rows wip package is
needed** (R1, section 8.2; free ids **5400001-5400099**, the block reserved for Westfall; map event 5400020; quest start scripts
1651 and 1652). **D: 14** (module wrong 1, rows wrong 9, open 1, accepted 0, equal on both 3). **Module defects: 9 items**
(medium 1, low 2, trivial 5, doc 1). **Rows defects: 1** (R1 high: 1651 has no rows). **Lead faction (4.1):** both cards play
**One**, the level 60 Human Paladin (Alliance, alone): the quests are Paladin only and Alliance only (`RequiredClasses` 2,
`RequiredRaces` 589), Daphne is an Alliance-friendly NPC, and Westfall is a Human zone.

**Reopened 2026-11-23 (section 9):** the core's two time-of-day schedulers of Westfall, Moonbrook (event 151, the Fleshrippers in
the Moonbrook graveyard by day) and Leprithus (event 150, the rare and the Rotten Ghouls by night), move into this module with a
rows twin (R2) and four new cards (`wf-moonbrook-day`, `wf-leprithus`, `wf-moonbrook-dusk`, `wf-moonbrook-dawn`). They add 27
mechanic rows (M 15, E 8, U 4), D15-D20, module items 10-13 and one core hook shared with the Darkmoon Faire move. The counts
above are the 2026-11-14 check's; the totals are in Counts.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-westfall/` on fork/1181dev **cd020242e** (the module's last commit **bfc12d0a1**, 2026-11-10), read by
  `git show`. This worktree is tc/wf-sheet off fork tc/cards-new-way b9f670059. `src/game` is unchanged from 32c6046b7 (the Loch
  Modan sheet's reads) to cd020242e, so the core lines below are cited as they stand on both. 421 + 22 lines of C++, the README
  and the conf:
  - `wf` = `src/westfall.cpp` (421):
    - the enum `wf:27-40`: `SAY_DS_START` 2360, `SAY_DS_DOWN_1` 5269, `SAY_DS_DOWN_2` 2369, `SAY_DS_DOWN_3` 2358,
      `SAY_DS_PROLOGUE` 3090, `SPELL_SHOOT` 6660, `QUEST_TOME_VALOR` 1651, `NPC_DEFIAS_RAIDER` 6180, `EQUIP_ID_RIFLE` 20728,
      `DAPHNE_SHOOT_CD` 2000 (never used); `enum Wave` `wf:42-47`.
    - `RaiderCoords` `wf:49-68`: Spawn1-5 on the hill (-11428.5 1612.8 72.2 ... -11427.1 1623.2 73.2), about 87 yd north-west of
      the hut; WP1a-5a halfway down (-11453.1 1554.4 53.1 ... -11452.1 1559.8 52.9), 24.6-29.6 yd from point 7; WP1b-5b around her
      (-11475.1 1534.3 50.2 ... -11467.4 1538.0 50.7), 1.5-7 yd from point 7.
    - `struct npc_daphne_stilwellAI : public npc_escortAI` `wf:70-375`:
      - the constructor `wf:72-76` (`Reset`, `ResetEvent`); the fields `wf:78-85` (`m_uiWPHolder` is written and never read).
      - `Reset` `wf:97` (empty); `Respawn()` `wf:99-103` (`ForcedDespawn()` then `Respawn()`).
      - `ResetEvent` `wf:105-122`: the wave flags and `eventInProgress` to false; every listed raider `DespawnOrUnsummon(2000)`;
        the list cleared; `m_uiShootTimer` 0.
      - `WaypointReached` `wf:124-198`: no escort player -> nothing (`wf:127-130`). 4 -> ranged display 20728, sheath ranged,
        the quest giver flag removed (`wf:136-142`); 7 -> wave FIRST (`wf:144-149`); 8 -> sheath ranged, wave SECOND
        (`wf:150-157`); 9 -> sheath ranged, wave THIRD (`wf:158-163`); 10 -> `SetRun(false)` (`wf:166-171`); 11 -> text 3090
        (`wf:172-177`); 13 -> default equipment, sheath unarmed, `HandleEmote(EMOTE_STATE_USESTANDING)` (`wf:178-185`); 17 ->
        `SetEscortPaused(true)`, the escort's player `GroupEventHappens(1651, Daphne)`, `Respawn()`, `ResetEvent()`
        (`wf:186-196`).
      - `AttackStart` `wf:200-207`: `Attack(who, false)` and `SetInCombatWith` both ways: no threat added, no chase.
      - `DoSendWave` `wf:209-258`: 3, 4 or 5 raiders at Spawn[0..n-1], each `SummonCreature(6180, ..., 0,
        TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT, 30000, false, true)` (`wf:220`, `wf:232`, `wf:244`), then `MovePoint(k, WPa[k])`.
      - `JustSummoned` `wf:260-268`: the raider's home is her position; `MoveChase(Daphne)` (replaced at once by the caller's
        `MovePoint`); the guid listed.
      - `SummonedCreatureJustDied` `wf:270-292`: the guid removed; when the list is empty, the first set flag of first / second /
        last is cleared and its text said (5269, 2369, 2358).
      - `SummonedMovementInform` `wf:294-334`: point k (0-4) -> `MovePoint(5, WPb[k])`; point 5 -> `MoveIdle()`. No attack order.
      - `SummonedCreatureDespawn` `wf:336-342`: a raider despawned alive leaves the list, with no text and no empty check.
      - `JustDied` `wf:344-348`: the base `JustDied` (the fail), then `ResetEvent`.
      - `UpdateEscortAI` `wf:350-374`: with a victim and the attack timer ready: beyond 5 yd (`ATTACK_DISTANCE`) Shoot 6660 (the
        `m_uiShootTimer` branch is dead: the timer is never set), within 5 yd sheath melee and a melee swing; then the attack
        timer reset.
    - `QuestAccept_npc_daphne_stilwell` `wf:377-403`: for 1651, if the AI is hers and `eventInProgress` is false: set it,
      `Start(true /*run*/, player, quest, true /*instant respawn*/)`, text 2360 (`wf:385-390`), whether `Start` took or not; for
      1652, `Respawn()` (`wf:394-400`); `return true` for every quest (`wf:402`).
    - `GetAI` `wf:405-408`; `AddSC_westfall` `wf:410-419` registers `npc_daphne_stilwell` (GetAI, pQuestAcceptNPC).
  - `ldr` = `src/mod_zone_westfall_loader.cpp` (22): `ldr:15` reads `mod-zone-westfall.Enable` (default true); `ldr:17` logs
    "[mod-zone-westfall] disabled by mod-zone-westfall.Enable -- no script registered"; `ldr:20` `AddSC_westfall()`; `ldr:21`
    logs "[mod-zone-westfall] Westfall's scripts registered from the module".
  - `conf` = `conf/mod-zone-westfall.conf.dist`: `mod-zone-westfall.Enable = 1`.
  - `readme` = `README.md` (17): taken from `src/scripts/world/westfall.cpp`; `readme:14-15` "the core gives the creatures their
    `ai_name`" (item 9).
- **Core** at fork/1181dev (unchanged since 32c6046b7), read by `git show`:
  - `ScriptedEscortAI.cpp`: `:30` the first move 2500 ms after the start; `:95-134` `AssistPlayerInCombat` (CAN_ASSIST, 40 yd,
    line of sight); `:136-166` `MoveInLineOfSight` (the assist while escorting; any hostile within her attack radius, 3D, in
    sight, is attacked); `:168-178` the base `JustDied` (`GroupEventFailHappens`, the escorting guid cleared); `:180-195`
    `JustRespawned` (state none, the waypoint timer 2500, faction reset, `Reset`); `:214-243` the group's lost rule; `:248` the
    waypoint timer counts only out of combat; `:252-283` the end of the path; `:307-327` the lost check (every 5 s, no quest giver
    flag, not returning, out of combat; the player dead or beyond 100 yd); `:332-349` `ResetEscort` (the quest giver flag back,
    `NearTeleport` home, `DisappearAndDie`, an instant respawn when asked); `:371-433` `MovementInform`; `:470` / `:476` `Start`
    refused in combat / already escorting; `:505-510` a waypoint-motion creature set to `MoveIdle`; `:513` npc flags 0;
    `:550-555` `GetAIInformation` ("EscortAI. Player %u [maxDist=%f]. State=0x%x" and "CurrentWaypoint: %u/%u ...").
  - `Object.h:1099` / `Object.cpp:2206-2260`: `SummonCreature(id, x, y, z, ang, spwtype, despwtime, bool asActiveObject, uint32
    pacifiedTimer, ...)`: the module's trailing `true` is `pacifiedTimer` 1 (1 ms), not a run flag (item 1).
  - `Creature.cpp`: `:1376` a new creature walks unless `CREATURE_FLAG_EXTRA_ALWAYS_RUN` (6180's `flags_extra` is 0);
    `:2085-2099` the aggro radius (detection less the level difference); `:2119-2235` `JUST_ALIVED` (npc flags from the template,
    the temporary faction cleared, walk); `:2286` `Respawn` (at the next tick when despawned); `:2316` `ForcedDespawn` (no
    `JustDied`); `:2564` the dynamic respawn reads a nearby player's escorting guid; `:3435` `DisappearAndDie`.
  - `TemporarySummon.cpp:50-66`: `TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT` counts down only out of combat (dead counts as out of
    combat) and starts again at every fight.
  - `Unit.cpp:8182-8250` `SelectHostileTarget` (her no-threat attack stays while an attacker targets her); `Unit.cpp:1429` (only
    `Kill` calls `JustDied`).
  - `Player.cpp`: `:14712` `CanCompleteQuest`; `:14932` / `:14985-15004` `AddQuest`, the accept hook and then the `StartScript`;
    `:15398` `FailQuest`; `:15952-15973` `AreaExploredOrEventHappens`; `:15977` `GroupEventHappens` (members at reward distance,
    not ghosts; alone, no distance); `:15994` `GroupEventFailHappens` (members with the quest incomplete, any distance); `:3018`
    the escorting guid cleared only at logout.
  - `QuestDef.h:151` `QUEST_FLAGS_STAY_ALIVE` "Not used currently"; `CreatureAISelector.cpp:44-46` a script's AI first;
    `Commands.cpp:4228-4280` `.quest status`, `:10715` `.npc aiinfo`, `:6883` `.gps`; `ScriptMgr.cpp:4785-4807` `OnQuestAccept`.
- **Rows** (`sql/base/tw_world_*.sql` and `sql/database_updates/world/*.sql` at cd020242e, read as files):
  - `w0510` = `20260510092659_world.sql`: `w0510:6887` 6182 Daphne Stilwell (20, 532 hp, faction 231, `npc_flags` 2, walk 0.95,
    run 1.14286, detection 18, `unit_flags` 4096, ranged damage 35-48, equipment 3024, `flags_extra` 1572864 = PVP + CAN_ASSIST,
    `ai_name` '', `script_name` 'npc_daphne_stilwell'); `w0510:6885` 6180 Defias Raider (17-18, 391-421 hp, faction 17, walk
    1.02, detection 18, loot 6180, spell list 61800, `ai_name` 'EventAI', equipment 6180, `flags_extra` 0, no script).
  - `w0507` = `20260507165648_world.sql`: quests 1649-1652, all "The Tome of Valor", `RequiredClasses` 2, `RequiredRaces` 589,
    `MinLevel` 20; 1651 `QuestLevel` 25, `QuestFlags` 3 (stay alive, unused, and party accept), `SpecialFlags` 2 (event),
    `LimitTime` 0, `StartScript` 0, the objective "Defend Daphne Stilwell from the Defias attack ..."; 1652 prev 1651, next 1653,
    reward item 9607.
  - `w0516` = `20260516210743_world.sql:1535-1539`: 1651 prev 1650, next in chain 1652.
  - `rel` = `20260507184157_world.sql`: involved `:1913` (6171, 1649), `:1914` (6171, 1652), `:1955` (6182, 1650), `:1956`
    (6182, 1651); quest relation `:8118` (6171, 1650), `:8148` (6182, 1651), `:8149` (6182, 1652). Duthorian Rall 6171
    (Stormwind) ends 1649, gives 1650, ends 1652; Daphne ends 1650, gives and ends 1651, gives 1652.
  - `cre` = `tw_world_creature.sql`: `cre:59` Daphne guid 66979 at (-11482.3, 1557.41, 48.7058), o 4.28651, respawn 45 s, wander
    5, `movement_type` 2; `cre:58` Rall guid 39536 in Stormwind (respawn 490). No 6180 spawn in the base or any update.
  - `cm` = `tw_world_creature_movement.sql:46`: guid 66979, 18 points, no waits: her idle loop around the farm, between
    (-11461, 1518) and (-11481, 1579).
  - `swp` = `tw_world_script_waypoint.sql:44`: entry 6182, points 0-18: 0 (-11480.7, 1545.09, 49.8986), 1, 2 'entrance hut', 3,
    4 (-11461.0, 1526.61, wait 5000, 'pick up rifle'), 5, 6, 7 (-11468.4, 1535.08, 50.4009, 15000, 'hold, prepare for wave1'),
    8 (the same spot, 15000, wave 2), 9 (the same spot, 10000, wave 3), 10 'we are done', 11, 12, 13 (-11461.0, 1526.61, 5000,
    'deliver rifle'), 14, 15, 16, 17 (-11475.6, 1548.68, 50.1844, 'complete quest'), 18 (-11482.3, 1557.41, never reached). No
    `script_escort_data` 6182, no `creature_movement_template` 6182.
  - `bt` = `tw_world_broadcast_text.sql:49`, female text, says, language 0, unchanged by any update: 2358 "We've done it! We
    won!", 2360 "To the house! Stay close to me, no matter what! I have my gun and ammo there!", 2369 "One more down!", 3090
    "Meet me down by the orchard--I just need to put my gun away.", 5269 "We showed that one!".
  - `aie` = `tw_world_creature_ai_events.sql:52`: 618001 (6180, out of combat, 1 s: Battle Stance), 618003 (6180, health 15 %:
    flee). Nothing for 6182.
  - `cs` = `tw_world_creature_spells.sql:127`: 61800 = Heroic Strike 25710 on the victim, first after 5-7 s, then every 12-15 s.
  - `fac` = `tw_world_faction_template.sql:51`: 17 (faction 15, our mask 8, hostile mask 1: hostile to players and to 231);
    231 (faction 40, flags 2120, our mask 3, friendly mask 2, hostile mask 8: friendly to the Alliance, hostile to monsters).
  - equipment 3024 = main hand 12801; 6180 = 1897. `tw_world_spell_template.sql:5669`: 6660 Shoot (range index 54, weapon
    damage, instant); creatures skip the ammo and item checks (`Spell.cpp:7336-7355`).
  - No `quest_start_scripts` or `quest_end_scripts` for 1649-1652; nothing in `sql/d6` or `sql/wip_updates` names Westfall,
    Daphne, 6182 or 1651. No rows package exists.

## 1. Inventory

### 1.1 Units, texts, quests (map 0)

| Entry | Name | Facts | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 6182 | Daphne Stilwell | 20, 532 hp, faction 231, quest giver, CAN_ASSIST, ranged 35-48 (`w0510:6887`) | 66979 (`cre:59`, respawn 45 s), walks an 18-point loop (`cm:46`) | `npc_daphne_stilwellAI` (`wf:70-408`) | `AggressorAI` (`ai_name` '') |
| 6180 | Defias Raider | 17-18, faction 17, `EventAI`, Heroic Strike list 61800 (`w0510:6885`, `aie`, `cs`) | none: summoned by Daphne at points 7, 8, 9 | `CreatureEventAI` | (never summoned today) |
| 6171 | Duthorian Rall | gives 1650, ends 1649 and 1652 (`rel`) | 39536 (Stormwind, `cre:58`) | default | default |
| 2358, 2360, 2369, 3090, 5269 (texts) | Daphne's lines | `bt:49` (says, Common) | | said by the hook and the AI | none |
| 1649, 1650, 1651, 1652 (quests) | The Tome of Valor | Paladin, Alliance (`w0507`, `w0516`) | | 1651 at point 17 | 1651 never completed |
| 6660 (spell) | Shoot | `tw_world_spell_template.sql:5669` | | cast by her AI | none |

No other creature, gameobject, area trigger, event or spell of the zone is named by the module. The five gameobjects at the
house (42646, 42647, 42648, 42649, 42735, 34-40 yd from her spawn) are scenery the module does not touch.

### 1.2 The way in and the way

- **The farm:** Daphne walks her loop around the farm house south of Moonbrook (`cm:46`, `movement_type` 2), within about
  45 yd of her spawn. Nothing hostile stands within 120 yd of the farm: the nearest are the undead of the north field (Skeletal
  Miners 623-626, 122-140 yd north of her spawn, respawn 900 s). The raiders' hill (about 87 yd north-west) and their path down are
  clear of spawns. A level 60 draws no aggro from anything near the farm.
- **The hop:** `.go creature 66979` (her guid); she walks, so the landing spot is a lab point (7.2). The accept is the player's: One
  walks to her (`FollowUnit`), opens her dialog and accepts.
- **Quest 1651** needs 1650 rewarded (`w0516`), which needs 1649: `[setup] quests_rewarded = [1649, 1650]`, `quests_absent =
  [1651, 1652]`. The accept hook has no other gate: a level 60 Paladin can take 1651 (level 25, grey).
- **The path** (`swp`, 18 points walked): she runs (run 1.14286, about 8 yd/s) from wherever she stands on her loop to point 0,
  into the hut (point 4, 5 s), out to the spot by the hut (points 7-9, 40 s of waits out of combat), then walks (0.95, about 2.4
  yd/s) back into the hut (13, 5 s) and out to point 17, 13 yd from her spawn. Without fights: point 4 about acc+6..acc+10, point 7
  about acc+12..acc+16, point 10 about 40 s later, point 17 about 25 s after that.
- **The raiders' way:** from the hill to WPa (63-68 yd), then WPb by her (28-30 yd). They are created walking (`Creature.cpp:1376`,
  `flags_extra` 0): at 1.02 walk (2.55 yd/s) a raider is within her attack radius (20-21 yd: detection 18 plus the level gap,
  `Creature.cpp:2085-2099`) about 27-31 s after the wave is sent, and its own 30 s out-of-combat clock runs out at 30 s
  (`TemporarySummon.cpp:50-66`). Item 1 and lab point 7.1.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); a "Script not found" line for `npc_daphne_stilwell` | the world log at start: a log read for the lab (6.10) | M | n/a | none |
| W2 | Daphne's AI | class `npc_daphne_stilwellAI` with the EscortAI lines (`CreatureAISelector.cpp:44-46`, `ScriptedEscortAI.cpp:550-555`) | `AggressorAI` today (`w0510:6887`, `ai_name` ''); `CreatureEventAI` after R1 | `.npc aiinfo` on her in every Setup, the reply waited for: the module class on i1 / i2 / w2, `AggressorAI` or `CreatureEventAI` on i3 / w1 | M | n/a (the proof) | all |
| W3 | the module unloaded while running | a Daphne already spawned keeps the C++ AI; the accept hook goes at once | the rows from the next accept and respawn | none: `module unload` is a console command | U | D12 | none |

### 1.4 Daphne's escort, "DA" (quest 1651)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DA1 | at the accept of 1651 she says 2360 | `wf:385-390`, `bt:49` | none (R1) | Accept: 2360 ("To the house! Stay close to me ...", benilla, unverified) in the monster-say record in acc..acc+3 | M | D1 | wf-tome, wf-tome-lost |
| DA2 | her npc flags go to 0 | `wf:388`, `ScriptedEscortAI.cpp:513` | none: "npcFlags: 2." stays (R1) | Accept: `.npc info` at acc+1 with her selected "npcFlags: 0." | M | D1 | wf-tome, wf-tome-lost |
| DA3 | the accept changes no faction (231 stays) | `wf:377-403` (no `SetFactionTemporary`) | the same (R1 sets none) | Accept: the same `.npc info` "Faction: 231." | M | = | wf-tome, wf-tome-lost |
| DA4 | she runs the points of `script_waypoint` 6182 from her place on the loop, the first move 2.5 s after the accept, and stands 5 s at point 4 | `wf:388` (`Start(true, ...)`), `ScriptedEscortAI.cpp:30`, `:505-510`, `swp` | none: no `creature_movement_template` 6182; she keeps her loop, which has no stops (R1) | Run: `.gps` on her every second in acc+3..acc+25: two reads 1 s apart within 2 yd of point 4 (-11461.0, 1526.6), mark p4 at the first; her speed from the wire recorded | M | D2 | wf-tome |
| DA5 | a second accept while the event runs does nothing (`eventInProgress`) | `wf:383-388` | R1: the start script ends while the map event runs | none: her npc flags 0 hide the quest while she escorts; a second Paladin would be needed | U | = | none |
| DA6 | an accept refused by `Start` (she is in combat) still says 2360 and keeps `eventInProgress` until her death (item 3) | `wf:385-390`, `ScriptedEscortAI.cpp:470` | R1 ends before the text (not copied, DECISIONS 8) | none: nothing fights her at the farm | U | = | none |
| DA7 | point 4: the rifle display 20728 in the ranged slot, sheath ranged | `wf:136-142`, `ScriptedAI.cpp:266-282` | none (R1: SET_EQUIPMENT, SET_SHEATH) | none judged: no client call reads an NPC's weapon display; a shot at p4+2 for eyes | U | D2 | wf-tome (shot) |
| DA8 | point 4 also removes the quest giver flag, already 0 since the accept | `wf:140`, `ScriptedEscortAI.cpp:513` | R1 removes it once at the accept | none: no effect | E | = | none |
| DA9 | the waits at points 7, 8 and 9 (15, 15, 10 s) count only while she is out of combat | `swp`, `ScriptedEscortAI.cpp:248` | none (R1: the waypoint waits pause in combat; wip check) | Waves: the second wave's first `seen 6180` at least 14 s after the first's (w2 >= w1+14), the third's at least 14 s after the second's | M | D3 | wf-tome |
| DA10 | point 10: she walks from here on | `wf:166-171` | none (R1: SET_RUN 0) | none judged: her wire speed after p11 recorded (lab point 7.8) | U | D2 | wf-tome (recorded) |
| DA11 | point 11: she says 3090 | `wf:172-177` | none (R1) | Back: 3090 ("Meet me down by the orchard ...", benilla, unverified) in k3..k3+40, mark p11 | M | D2 | wf-tome |
| DA12 | point 13: default equipment, sheath unarmed, emote state "use standing" | `wf:178-185` | none (R1) | none judged: a shot at p11+8 for eyes | U | D2 | wf-tome (shot) |
| DA13 | point 17: the escort's player (and his group at reward distance) has 1651 complete | `wf:186-191`, `Player.cpp:15977` | **never**: nothing completes the event quest (R1) | End: the quest log's 1651 complete (isComplete 1) in p11+10..p11+45, mark h; `.quest status 1651` "[COMPLETE] - Rewarded: No" at h+2 | M | D5 | wf-tome |
| DA14 | then she vanishes and is back at her spawn at once; raiders still listed go in 2 s | `wf:192-193`, `wf:99-122`, `Creature.cpp:2316`, `:2286` | none (R1) | End: wire `gone 6182` and `seen 6182` in h-1..h+4; `.gps` on her (re-selected) at h+3 within 5 yd of her spawn (-11482.3, 1557.4) | M | D5 | wf-tome |
| DA15 | after the respawn the quest giver flag is back (the template's) and she walks her loop again | `Creature.cpp:2119-2235`, `ScriptedEscortAI.cpp:180-195` | R1 the same (a respawn) | End: `.npc info` at h+3 "npcFlags: 2." | M | D5 | wf-tome |
| DA16 | point 18 is never reached; the escort's own end (`:252-283`) never runs | `wf:186-196`, `swp` | R1 copies points 0-17 only | none: reading | E | = | none |
| DA17 | the player's escorting guid stays set after point 17 until he logs out (item 5) | `Player.cpp:3018`, `Creature.cpp:2564` | none (no rows read it) | none: only the dynamic respawn rate reads it | U | = | none |
| DA18 | her fight: no chase, no threat added; Shoot 6660 beyond 5 yd at every attack timer, melee within 5 yd | `wf:200-207`, `wf:350-374`, `Unit.cpp:8182-8250` | none: `AggressorAI` chases and melees (R1, DECISIONS 5) | Waves: at least one "Daphne Stilwell's Shoot" line in the combat log in w1..k3 (the form a lab point, 7.6); the count recorded | M | D6 | wf-tome |
| DA19 | while escorting she joins any player's fight within 40 yd (CAN_ASSIST) | `ScriptedEscortAI.cpp:95-134`, `:140`, `w0510:6887` (0x100000) | none (R1: the starter's foe only, DECISIONS 6) | none: every fight on the way is hers already; nothing else stands near the farm to pull | U | D9 | none |
| DA20 | the lost escort: her player dead or beyond 100 yd, checked every 5 s while she is out of combat: 1651 fails for the group, the raiders go in 2 s, she is put home, vanishes and is back at once with the quest giver flag | `ScriptedEscortAI.cpp:307-349`, `wf:344-348`, `Player.cpp:15994` | none (R1; D7, D8) | Away: One runs 140 yd off, mark l; the quest log's 1651 failed (isComplete -1) in acc+5..l+20, mark f; `.quest status 1651` "[FAILED]" at f+1. Back: `.npc info` "npcFlags: 2."; `.npc aiinfo` "State=0x0" (recorded on C++) | M | D7 | wf-tome-lost |
| DA21 | her death fails 1651 for the group and clears the waves; she comes back 45 s after her corpse goes | `wf:344-348`, `ScriptedEscortAI.cpp:168-178`, `cre:59` | none (R1: the failure condition) | none: One keeps her alive; a GM kill of a friendly NPC is a shortcut | U | D7 | none |
| DA22 | the group: the credit for members at reward distance; the fail only when every online member is lost, a member who is not INCOMPLETE on the quest counting as lost | `ScriptedEscortAI.cpp:214-244`, `:230-232` (fork/1181dev 8bb8a7b11), `Player.cpp:16011-16026` | condition 5400001 (25, group flag 4, 100 yd, 1651) in the lost check 5400003 (rows 20261117040000) | Away: Pali 130 yd off, Two at the farm on 1651: 1651 open at l+12 (G1). Lost: `.quest remove 1651 Two` (r): 1651 failed within r..r+90 (G2), `.quest status` "[FAILED]". The credit at reward distance is not read | M | = | wf-tome-group |
| DA23 | her idle loop: stopped by the escort, back after any respawn | `cm:46`, `ScriptedEscortAI.cpp:505-510` | the same base rows on both modes | none judged: reading (the loop is the same rows) | E | = | none |

### 1.5 The Defias waves, "WV"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| WV1 | point 7: three Defias Raiders 6180 appear on the hill | `wf:144-149`, `wf:214-224` | none (R1) | Waves: three wire `seen 6180` in p4+4..p4+16, mark w1 at the first (the premise of every later step) | M | D3 | wf-tome |
| WV2 | point 8: four raiders | `wf:150-157`, `wf:226-236` | none (R1) | Waves: four more `seen 6180` in w1+14..w1+60, mark w2 | M | D3 | wf-tome |
| WV3 | point 9: five raiders | `wf:158-163`, `wf:238-248` | none (R1) | Waves: five more `seen 6180` in w2+14..w2+60, mark w3 | M | D3 | wf-tome |
| WV4 | the raiders walk (item 1) to WPa, then WPb by her, and stand; no attack order: they fight by their own aggro or hers | `wf:220-222`, `wf:294-334`, `Object.h:1099`, `Creature.cpp:1376` | none (R1, DECISIONS 2) | Waves: a wire `attack start by 6180 on ` in each wave's w..w+60, the targets and the times from `seen` recorded (the gait, lab point 7.1) | M | D3 | wf-tome |
| WV5 | a raider's home is her position: an evading raider walks to her | `wf:264` | R1: none (a summon's home is its spawn) | none: an evade needs every foe to leave the raider | U | D3 | none |
| WV6 | each raider goes 30 s after its last fight, alive or dead (corpses included) | `wf:220`, `TemporarySummon.cpp:50-66` | none (R1: the same despawn type) | End: every raider seen is gone by h+5 (count of `gone 6180` = count of `seen 6180` in w1..h+5); a raider gone alive (no death line) recorded | M | D3 | wf-tome |
| WV7 | the raiders' own rows: Battle Stance out of combat, Heroic Strike every 12-15 s, flight at 15 % | `aie` 618001, 618003, `cs` 61800 | the same rows on both modes once summoned | none judged: One kills a level 17 in one or two swings; recorded if seen | E | D13 | none |
| WV8 | when the list of living raiders empties by a death she says the line of the first wave flag still set: 5269, 2369, 2358 | `wf:270-292` | none (R1, DECISIONS 3) | Waves: 5269 ("We showed that one!", benilla, unverified) at least once in w1..k3+5, mark k3 = the last raider's death | M | D4 | wf-tome |
| WV9 | overlapping waves, or a raider gone alive, break the order: fewer lines, 2358 may never come (item 2) | `wf:270-292`, `wf:336-342` | R1 the same rule (DECISIONS 3) | none judged: the sequence of 5269 / 2369 / 2358 with times recorded | U | D4 | wf-tome (recorded) |
| WV10 | at the end, the fail or her death the raiders still listed go in 2 s | `wf:105-122` | none (R1: the end and failure scripts) | none judged: a forbid `seen 6180` in wf-tome-lost's Back records any left | U | D7 | none |

### 1.6 The quests, "Q", and the 1652 hook, "H"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | the chain: 1649 (Rall ends) -> 1650 (Rall gives, Daphne ends) -> 1651 (Daphne) -> 1652 (Daphne gives, Rall ends) -> 1653; Paladin, Alliance | `rel`, `w0507`, `w0516` | the same | none judged: the Setups take 1649 and 1650 by `quests_rewarded` | E | = | none |
| Q2 | 1651 is an event quest (`SpecialFlags` 2): only a script completes it; its stay-alive flag is unused, so the player's death fails it only through the lost check | `w0507`, `QuestDef.h:151` | the same | none: base data; DA13 and DA20 show the script | E | = | none |
| Q3 | Daphne ends 1651 and offers 1652 | `rel:1956`, `rel:8149` | the same (but 1651 never completes today, D5) | Turn-in: One turns 1651 in; `.quest status 1651` "[COMPLETE] - Rewarded: Yes"; her dialog offers 1652 (benilla text, unverified) | E | = | wf-tome |
| Q4 | Daphne ends 1650 | `rel:1955` | the same | none: the Setup gives 1650 rewarded | E | = | none |
| H1 | the accept of 1652 makes her vanish and reappear at her spawn | `wf:394-400` | none (R1 item 8, DECISIONS 4) | Next: wire `gone 6182` and `seen 6182` in n..n+4; `.quest status 1652` "[INCOMPLETE]" (premise of the cleanup) | M | D10 | wf-tome |
| H2 | the hook returns true for every quest | `wf:402`, `ScriptMgr.cpp:4795-4796` | n/a | none: the core ignores the value (item 8) | E | = | none |

### 1.7 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the accept of 1651 | 2360, npc flags 0, the escort starts | nothing | **rows wrong** (R1) | DA1, DA2 |
| D2 | the path and its points | the run, the rifle, 3090, the walk, the rifle put away | she keeps her loop | **rows wrong** (R1) | DA4, DA11 (DA7, DA10, DA12 eyes or recorded) |
| D3 | the waves | 3, 4, 5 raiders down the hill, the waits out of combat, the 30 s despawn | nothing | **rows wrong** (R1) | DA9, WV1-WV4, WV6 |
| D4 | the wave lines | 5269 / 2369 / 2358 when the list empties | nothing | **rows wrong** (R1, DECISIONS 3) | WV8, WV9 |
| D5 | the end | 1651 complete for the group, her blink home, the flag back | nothing: 1651, and with it 1652 and the rest of the chain, can never be done | **rows wrong** (R1) | DA13-DA15 |
| D6 | her fight | ranged, no chase, Shoot every attack timer | `AggressorAI`: chase and melee | **rows wrong** (R1, DECISIONS 5) | DA18 |
| D7 | the fail | the lost check and her death fail 1651; home, the waves cleared | nothing | **rows wrong** (R1) | DA20 (DA21, WV10) |
| D8 | the lost check's shape | every 5 s, out of combat only, the group's online members | the group by condition 5400001 (CONDITION_ESCORT with the group flag, 20261117040000); every second, not every 5 s | **group closed** by 20261117040000; the 1 s check stays open (wf-rows-2 README divergence 1) | DA20, DA22 |
| D9 | she joins any player's fight within 40 yd | `AssistPlayerInCombat` (CAN_ASSIST) | `CreatureEventAI` does not assist | **rows wrong** (R1: the starter's foe only, DECISIONS 6) | none (DA19 U) |
| D10 | the 1652 accept's blink | `wf:394-400` | nothing | **rows wrong** (R1 item 8; DECISIONS 4) | H1 |
| D11 | the rows on a C++ world | the module's AI and hook | R1's rows inert or ended at once (1.8) | **equal on both** by design | 1.8 |
| D12 | the module unloaded at run time | a Daphne already spawned keeps the C++ AI | the rows from the next accept / respawn | **equal on both** by design | W3 |
| D13 | the raiders' own rows | Battle Stance, Heroic Strike, flight (`aie`, `cs`) | the same rows | **equal on both** (the same rows act on both) | WV7 |
| D14 | the raiders' gait | they walk (the trailing `true` is `pacifiedTimer`, item 1): late, overlapping waves, raiders that may vanish alive at 30 s | R1 per DECISIONS 2 | **module wrong** (item 1), to be confirmed by the first C++ run (7.1) | WV4, WV9 |
| D15 | who drives events 150 and 151 (section 9) | the module's two `WorldEvent`s through the core hook (9.6); the hook marks both hardcoded in memory, so the rows' windows are never read | R2: `game_event` 150 / 151 as daily windows (hardcoded 0) | **equal on both** by design (the one gate is the in-memory hardcoded flag) | SC7, W4 |
| D16 | the hour under daylight saving | `localtime` (`HE:192-204`, `:234-246`): the windows follow the local clock all year | a `game_event` start is read through `UNIX_TIMESTAMP`, so a 1440-minute period is fixed in UTC: on a CET/CEST server one half of the year is 1 h off (the start written in winter: 11:00-21:59 and 23:00-10:59 local in summer) | **open** (DECISIONS 9; equal on a UTC server) | MB5, MB6, SC1 (the dusk and dawn cards in summer) |
| D17 | the moment of the change | the first pass after the hour (every 2 min at second :01, `fxc:572`): hh:00:01-hh:02:05 | the window's boundary + 1 s (`CheckOneGameEvent`) | **accepted** (equal within one pass; the cards' windows are 0-125 s) | SC2 |
| D18 | a GM `.event start` / `.event stop` of 150 or 151 | undone by the next pass (`HE:168-179`, `:210-221`), at most 2 min | `StartEvent` / `StopEvent` with overwrite move the window's start in memory (`GE:92-97`, `:116-121`): the daily phase is shifted until a restart | **accepted** (GM only; no card sends it, 9.4) | SC3 (U) |
| D19 | the module unloaded at run time | the hook drops both events and puts the rows' flag back (9.6) | the rows' windows from the next pass | **equal on both** by design (needs the hook's unload part) | W5 (U) |
| D20 | the empty hour 21:00-21:59 | neither window covers it (`HE:200`, `:242`) | R2 copies it (151 ends 21:00, 150 starts 22:00) | **equal on both** (item 10; DECISIONS 10) | SC1 |

### 1.8 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 6182 ('' today, 'EventAI' after R1) | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); `.npc aiinfo` prints the class |
| R1's `creature_ai_events` for 6182 (the waypoint informs, her fight, the assist) | no | no `CreatureEventAI` is made for her; the C++ escort walks `script_waypoint`, not `creature_movement_template` |
| R1's `creature_ai_events` for 6180 (the second leg, the wave lines) | **yes, unless gated** | the raiders have `EventAI` on every world and the C++ summons them too; R1's events run only under MAP_EVENT_ACTIVE 5400020, a map event only R1's gated start script begins |
| R1's `quest_template.StartScript` 1651 and 1652 and their `quest_start_scripts` | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` whatever the hook returned (`Player.cpp:14985-15004`); R1's first step ends each script on the shared 230121 ("the C++ runs", SCRIPT_LOADED on the giver), as the Loch Modan package |
| R1's `creature_movement_template` 6182 | no | read only by START_WAYPOINTS from R1's start script; her idle loop is `creature_movement` 66979 (`cm:46`) |

Verdict: nothing doubles once R1 carries the gates.

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (492 flat cards) and every `test-cases/**` card on fork/tc/cards-new-way for
Westfall, Sentinel Hill, Moonbrook, Defias, Saldean, Gryan, Stilwell, Daphne, Duthorian, Tome of Valor and the ids 6182, 6180,
6171, 66979, 1649-1652, 2358, 2360, 2369, 3090, 5269.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| `b212` (flat) and `test-cases/_general/_client/b212/card.toml` | a benilla terrain-streaming card that walks the Westfall road from Saldean's Farm (`.go xyz -10111.8 992.0 38.2`) | **keep**, not this module's | a client card; it names no creature, quest or script of the module and its road is 1.6 km from the farm |

Every other hit is another thing: `SEND_GOSSIP_MENU(1651, ...)` in Gnomeregan's punchograph, an unrelated 6182 in the Razorfen Kraul card `rfk-charlga`,
an unrelated 1651 in the Black Morass card `bm-rotmaw`, 5400000 as a timeout in the Naxxramas `ar10a` cards, and the Defias of the
Deadmines (another module). No green card of another zone names Daphne, her raiders or her quests. Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (9): DA8 (no effect), DA16 (reading), DA23 (the same loop rows), WV7 (the raiders' own rows, recorded), Q1, Q2, Q4 (base
  data), Q3 (the turn-in, read by wf-tome as a step), H2 (the core ignores the value).
- **U** (12):
  - W3: `module unload` is a console command.
  - DA5: a second Paladin on 1651 at the same time.
  - DA6: nothing fights her at the farm; item 3 is proven from the code.
  - DA7, DA12: no client call reads an NPC's weapon display or emote state; a shot each for eyes.
  - DA10: the walk is recorded from the wire, judged only if trt's wire shows the walk bit (7.8).
  - DA17: only the dynamic respawn rate reads the escorting guid.
  - DA19: no stray hostile to pull near the farm.
  - DA21: her death needs a GM kill of a friendly NPC (a shortcut) or One letting twelve raiders kill her (slow, not
    deterministic).
  - WV5: an evade needs every foe to leave a raider.
  - WV9: the order of the lines depends on the gait (item 1); recorded, not judged.
  - WV10: in wf-tome no raider is left at the end; in wf-tome-lost One is out of sight when they go.
- **M without a card** (1): W1, a log read for the lab (6.10).

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Paladin, Alliance (4.1).
- `.god on` in each Setup (god mode is on in every card).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature`, `.go xyz` (the marked FALLBACK of the way back),
  `.npc aiinfo`, `.npc info`, `.quest status`, `.gps`. The accepts, the follow, the fights, the run away, the walk back and the
  turn-in are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac`) | For One (Alliance) | For a Horde lead |
|---|---|---|---|---|
| Daphne Stilwell 6182 | the escort, giver and ender | 231 (friendly mask 2) | friendly; gives the quests (`RequiredRaces` 589, `RequiredClasses` 2) | not friendly; no quest at all |
| Duthorian Rall 6171 | the chain's other end (Stormwind) | Stormwind | friendly | hostile city guard country |
| Defias Raiders 6180 | the waves | 17 (hostile to players and to 231) | hostile, grey; they go for Daphne or One | the same |

Lead faction: **One** (Alliance) for both cards. The quests are Paladin only and Alliance only, Daphne and Rall are Alliance NPCs,
Westfall is a Human zone; a Horde lead could take none of the quests. One is a Paladin, so the class gate holds. Pali would do
the same as One; One is the default Alliance lead.

## 5. Card plan (3 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| wf-tome | `The-Tome-of-Valor` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Run; Waves; Back; End; Turn-in; Next | W2, DA1-DA4, DA9, DA11, DA13-DA15, DA18, WV1-WV4, WV6, WV8, Q3, H1 | about 5 min |
| wf-tome-lost | `The-Tome-of-Valor` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Away; Back | W2, DA1-DA3, DA20 | about 2 min |
| wf-tome-group | `The-Tome-of-Valor` | Pali with the companion Two (grouped) | i1 / i2 / w2 | i3 / w1 | Setup (Two summoned, god mode, held at the farm, `.quest add 1651 Two`); Accept; Away; Lost (`.quest remove 1651 Two`); Back | W2, DA1-DA3, DA20, DA22 | about 4 min |

One card per subject for both modes: no `-cpp` twin. How each card tells the modes apart: W2 in Setup, `.npc aiinfo` with Daphne
selected, the class asserted as a premise and recorded against the run's world. The checks the rows do not meet today carry a
per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is green). No check reads a module defect of
8.2: those are recorded (WV9, the gait), not expect-failed.

Expected:
- wf-tome: green on C++ (the gait of item 1 changes the times, not the checks: every window is wide enough for walking raiders).
  **Red on rows** today at Accept (DA1: no 2360; DA2: "npcFlags: 2.") and Run (DA4: no 5 s stop at point 4), expect-failed on
  i3 / w1 by R1; DA3 green on both; Waves, Back, End, Turn-in and Next "nelze posoudit" by their premise (no raider seen; 1651
  not complete; 1651 not rewarded). Green after R1.
- wf-tome-lost: green on C++. **Red on rows** today at Accept (DA1, DA2), expect-failed by R1; Away and Back "nelze posoudit" by
  their premise (npc flags 0 at acc+1). Green after R1.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 0 is per world, so the runs share
nothing. **Within one world:** both cards use Daphne, so they run one after the other: wf-tome-lost first (it ends with her home,
1651 failed and abandoned), then wf-tome (it ends with her blinked home by 1652). **No cut into sub-cards:** an escort cannot start
at a later point and the waves come only from the path; the lost check is cut out into its own short card.

### 5.1 Card spec

Build them with a generator `test-cases/Westfall/wf_cards.py` that copies the helpers of `test-cases/Loch-Modan/lm_cards.py` as
they stand (the `.npc aiinfo` read waited for, `trtwatch` for the monster-say record, the quest accept `trtaccept`, the quest log
read, the follow, the assist, the marks, the clock `until`s, the combat-log death reads) and the `gps_probe` of
`test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait).

Each card's `[card]`:
- `dungeon = "Westfall"`, `family = "wf"`, `suites = ["Westfall"]`, `covers = ["modules/mod-zone-westfall/"]`;
- `depends` = `core:modules/mod-zone-westfall/`, the rows update `rows:<stamp of wf-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`;
- `[setup]`: `quests_rewarded = [1649, 1650]`, `quests_absent = [1651, 1652]`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on
  i3 / w1) and the lead faction line (`Lead faction: One (Alliance): the quests are Paladin and Alliance only, Daphne is an
  Alliance NPC`);
- `trash = "none"` with the reason: nothing hostile stands within 120 yd of the farm, and every hostile the cards meet (the
  raiders) is a subject.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature 66979`, wait 8 s; `TargetByName('Daphne
  Stilwell')` (a frame late, then re-read); premises: alive, within 15 yd and |dz| < 3 (she walks a loop: if not, One follows her
  until she is, 7.2), not in combat; `.npc info` "npcFlags: 2." and "Faction: 231."; `.npc aiinfo` (W2); `ClearTarget()`; `.gm
  off`, then **2 s before any `seen` / `gone` check** (a GM is sent units and objects a player is not, `GameObject.cpp:1278-1284`,
  and they leave the client only at the next visibility pass). A forbid wire `seen 6180` over the Setup (no raider before the
  accept) with a `gps_probe` before its end.
- **Server-side quest premises by `.quest status <id>`** with One selected (`TargetUnit('player')`): "Quest ID: N - [COMPLETE]",
  "[INCOMPLETE]" or "[FAILED]" (`Commands.cpp:4276`); never `.quest complete` as a premise. The quest log read is the player's
  view beside it.
- **benilla is the client**: the gossip, objective and speaker texts it shows are assumptions until a first run records them;
  every quote of a text says "benilla, unverified" until then (7.5).
- **A chat forbid needs a chat line in its window**: every step with a chat forbid ends with `gps_probe` before its last mark, so
  a silent window is read as silence and not as a dead log. Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce**: 2360, 5269, 3090 never come on a rows world today, and 2369 / 2358 may
  never come on C++ (item 2), so their steps use clock windows from the act's mark (FALLBACK windows, widened from the first C++
  run) and the later steps fall to "nelze posoudit" by their premise.
- **A fight step holds melee**: `{ melee = true }` before every long wait in Waves (Loch Modan review F1).
- **Keep the escort's path clear** (an escort whose waypoint clock runs only out of combat stalls while anything fights it):
  One fights only by point 7, never pulls anything else, and stops fighting when no raider is left.
- **Played where a player can**: the accepts and the turn-in by the dialogs, the follow by `FollowUnit`, the fights by
  `TargetByName('Defias Raider')` + `AttackTarget()`, the run away and the way back by trt walk.
- **Every window hangs on a mark set by the act and ends inside its step.**
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors).

Per card (played by One, 4.1):
- **wf-tome** (Daphne 66979, the Defias Raiders 6180). Lead faction: One (Alliance), because the quests are Paladin and Alliance
  only and Daphne is an Alliance NPC.
  - Setup: as the rules. `forbid_err` from Setup.
  - Accept: `trtwatch()` armed; One follows her (`FollowUnit`) until within 4 yd, opens her dialog and accepts 1651
    (`trtaccept`), mark acc. Checks: 2360 in the monster-say record in acc..acc+3 (DA1); `.npc info` at acc+1 with her selected
    "npcFlags: 0." (DA2; the premise of every later step) and "Faction: 231." (DA3); `.npc aiinfo` at acc+1, the EscortAI lines
    recorded; `.quest status 1651` "[INCOMPLETE]" (premise).
  - Run: One follows her (`FollowUnit('Daphne Stilwell')`), her selected. Checks: `.gps` every second in acc+3..acc+25: two
    reads 1 s apart within 2 yd of point 4 (-11461.0, 1526.6), mark p4 at the first (DA4); her wire speed recorded; a shot at
    p4+2 (DA7, eyes).
  - Waves (premise: p4 set): at p4+6 One stops following and stands by point 7 (-11468.4, 1535.1), `{ melee = true }`. Checks:
    three wire `seen 6180` in p4+4..p4+16, mark w1 at the first (WV1; the premise of the rest of the card); four more in
    w1+14..w1+60, mark w2 (WV2, DA9); five more in w2+14..w2+60, mark w3 (WV3, DA9); a wire `attack start by 6180 on ` in each
    wave's w..w+60, the targets and the delay from `seen` recorded (WV4, the gait). One fights: whenever a Defias Raider is
    within 25 yd of point 7, `TargetByName('Defias Raider')`, `AttackTarget()`, until twelve raider deaths are read from
    CHAT_MSG_COMBAT_HOSTILE_DEATH or w3+90 passes; mark k3 at the last death. Checks: at least one "Daphne Stilwell's Shoot" line
    in the combat log in w1..k3 (DA18); 5269 in the monster-say record at least once in w1..k3+5 (WV8); the sequence of 5269 /
    2369 / 2358 with times recorded (WV9); any raider `gone` with no death line recorded (item 1). `gps_probe` before the step's
    end.
  - Back (premise: w3 set): One follows her again. Checks: 3090 in the monster-say record in k3..k3+40, mark p11 (DA11); her wire
    speed after p11 recorded (DA10); a shot at p11+8 (DA12, eyes).
  - End: Checks: the quest log's 1651 complete in p11+10..p11+45, mark h (DA13); `.quest status 1651` "[COMPLETE] - Rewarded: No"
    at h+2 (DA13); wire `gone 6182` and `seen 6182` in h-1..h+4 (DA14); at h+3 `TargetByName('Daphne Stilwell')` again: `.gps`
    within 5 yd of her spawn (-11482.3, 1557.4) (DA14) and `.npc info` "npcFlags: 2." (DA15); the count of `gone 6180` equals the
    count of `seen 6180` in w1..h+5 (WV6). `gps_probe` before the step's end.
  - Turn-in (premise: 1651 complete): One follows her to 4 yd, opens her dialog and turns 1651 in, mark r. Checks: `.quest
    status 1651` "[COMPLETE] - Rewarded: Yes" at r+2 (Q3); her dialog offers 1652 (recorded, benilla text unverified).
  - Next (premise: 1651 rewarded): One accepts 1652 (`trtaccept`), mark n. Checks: wire `gone 6182` and `seen 6182` in n..n+4
    (H1); `.quest status 1652` "[INCOMPLETE]" (premise). Cleanup (not judged): One abandons 1652.
- **wf-tome-lost** (Daphne 66979). Lead faction: One (Alliance), the same reason.
  - Setup: as wf-tome's.
  - Accept: as wf-tome's (DA1-DA3, mark acc).
  - Away (premise: "npcFlags: 0." at acc+1): at acc+1 One runs (trt walk, run mode) south across the open field to A (-11610.0,
    1530.0), about 140 yd from the hut (no spawn within 90 yd of A; the z from the map, 7.3), mark l at arrival; `.go xyz` to A
    as the FALLBACK if the walk fails, recorded. Checks: the quest log's 1651 failed (isComplete -1) in acc+5..l+20, mark f;
    `.quest status 1651` "[FAILED]" at f+1 (DA20). Forbid 3090 and 2358 in the monster-say record for the step (they need the
    escort); `gps_probe` before the step's end.
  - Back: One walks back to the farm (trt walk; `.go xyz` FALLBACK), mark b. Checks: `TargetByName('Daphne Stilwell')`; `.npc
    info` "npcFlags: 2." at b+1 (DA20: the flag back); `.npc aiinfo` "State=0x0" recorded (the escort ended); a forbid wire
    `seen 6180` in b..b+10 with a `gps_probe` (WV10, recorded). Cleanup (not judged): One abandons the failed 1651.

## 6. Open checks (the lab, read-only)

Ten points (nine SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2, 3, 4 and 5 decide whether a world can run the cards.

1. The templates as each world has them (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `level_max`, `health_min`, `faction`, `npc_flags`, `unit_flags`, `speed_walk`, `speed_run`, `detection_range`, `equipment_id`, `spell_list_id`, `ai_name`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (6182, 6180, 6171);
   ```
   Expected: as `w0510`: 6182 faction 231, `npc_flags` 2, walk 0.95, run 1.14286, equipment 3024, `flags_extra` 1572864,
   `ai_name` '', 'npc_daphne_stilwell'; 6180 faction 17, walk 1.02, spell list 61800, 'EventAI', `flags_extra` 0, no script.
2. The spawns and her loop (1.2, DA14, DA15, DA23):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (6182, 6180, 6171);
   SELECT COUNT(*), SUM(`waittime`) FROM `creature_movement` WHERE `id` = 66979;
   SELECT * FROM `creature_addon` WHERE `guid` = 66979;
   ```
   Expected: as `cre:58-59`: 66979 at (-11482.3, 1557.41, 48.7058), respawn 45, wander 5, movement 2; 39536 in Stormwind; no 6180
   spawn; 18 points, 0 waits; no addon.
3. The C++ path (DA4-DA16):
   ```sql
   SELECT COUNT(*), MIN(`pointid`), MAX(`pointid`), SUM(`waittime`) FROM `script_waypoint` WHERE `entry` = 6182;
   SELECT `pointid`, `location_x`, `location_y`, `location_z`, `waittime`, `point_comment` FROM `script_waypoint` WHERE `entry` = 6182 AND (`waittime` > 0 OR `pointid` IN (0, 10, 11, 17, 18));
   SELECT * FROM `script_escort_data` WHERE `creature_id` = 6182;
   ```
   Expected: 19, 0, 18, 50000; 4 (5000, 'pick up rifle'), 7 (15000), 8 (15000), 9 (10000), 13 (5000, 'deliver rifle'), 17
   (-11475.6, 1548.68, 'complete quest'), 18 (her spawn); no escort data row.
4. The quests and their givers (Q1-Q4, H1):
   ```sql
   SELECT `entry`, `Title`, `MinLevel`, `QuestLevel`, `RequiredClasses`, `RequiredRaces`, `QuestFlags`, `SpecialFlags`, `PrevQuestId`, `NextQuestId`, `NextQuestInChain`, `LimitTime`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (1649, 1650, 1651, 1652, 1653);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (1649, 1650, 1651, 1652);
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (1649, 1650, 1651, 1652);
   ```
   Expected: as `w0507`, `w0516` (1651: classes 2, races 589, flags 3, special 2, prev 1650, next in chain 1652, limit 0, start
   script 0); the givers and enders of `rel`.
5. Nothing else moves or scripts them, and R1's range is free (D1-D10, 1.8):
   ```sql
   SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` IN (6182, 6180);
   SELECT `id`, `creature_id`, `event_type`, `action1_script` FROM `creature_ai_events` WHERE `creature_id` IN (6182, 6180);
   SELECT `id`, `command` FROM `quest_start_scripts` WHERE `id` IN (1649, 1650, 1651, 1652);
   SELECT `id`, `command` FROM `quest_end_scripts` WHERE `id` IN (1649, 1650, 1651, 1652);
   SELECT COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 5400001 AND 5400099;
   SELECT COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 5400001 AND 5400099;
   SELECT COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 5400001 AND 5400099;
   SELECT `condition_entry`, `type`, `value1`, `value2`, `flags` FROM `conditions` WHERE `condition_entry` IN (230121, 230126, 230130, 999);
   ```
   Expected: 0; 618001, 618003 (6180) only; none; none; 0, 0, 0 (the R1 range free); 230121 = (62, flags 3), 230126 = (25, 2,
   100), 230130 = (25, 1, 0) where a shared package is applied (R1 reuses them), 999 = the source not in combat.
6. The texts (DA1, DA11, WV8, WV9):
   ```sql
   SELECT `entry`, `male_text`, `female_text`, `chat_type`, `language_id` FROM `broadcast_text` WHERE `entry` IN (2358, 2360, 2369, 3090, 5269);
   ```
   Expected: as `bt:49`: female texts only, says, language 0.
7. The raiders' and her combat data (DA18, WV4, WV7):
   ```sql
   SELECT `id`, `command`, `datalong`, `dataint` FROM `creature_ai_scripts` WHERE `id` IN (618001, 618003);
   SELECT * FROM `creature_spells` WHERE `entry` = 61800;
   SELECT `entry`, `equipentry1`, `equipentry2`, `equipentry3` FROM `creature_equip_template` WHERE `entry` IN (3024, 6180);
   SELECT `entry`, `rangeIndex`, `effect1`, `castingTimeIndex` FROM `spell_template` WHERE `entry` = 6660;
   ```
   Expected: Battle Stance and the flee; Heroic Strike 25710 (5-7 s, then 12-15 s); 3024 = 12801 main hand, no ranged; 6180 =
   1897; 6660 range 54, effect 2, instant.
8. The factions (WV4, 4.1):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask`, `enemy_faction1`, `friend_faction1` FROM `faction_template` WHERE `id` IN (17, 231);
   ```
   Expected: as `fac`: 17 hostile mask 1 (players), our mask 8; 231 our mask 3, friendly mask 2, hostile mask 8 (so the raiders
   and she are foes both ways).
9. Anything else at the farm, the hill and the way away (1.2, 7.3, 7.10):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `wander_distance` FROM `creature` WHERE `map` = 0 AND `position_x` BETWEEN -11700 AND -11400 AND `position_y` BETWEEN 1450 AND 1650;
   ```
   Expected: Daphne only (the undead of the north field start at x -11344). A hostile in the box would be One's interference or the
   escort's stall.
10. Config and log (W1): in each world's last startup log the module line (`ldr:21` on a C++ world; `ldr:17` or none on a rows
   world) and any line naming the script or the path: `grep -n -E "mod-zone-westfall|npc_daphne_stilwell|script_waypoint" Server.log DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. **The raiders' gait and timeline (item 1, D14):** their wire speed (walk 2.55 or run 8 yd/s), the delay from each `seen 6180`
   to its `attack start`, the times of the three waves (w2 - w1, w3 - w2), any raider `gone` alive at about seen+30, and the order
   of 5269 / 2369 / 2358. By reading they walk, waves 2 and 3 are sent while wave 1 still walks, and the fourth and fifth spawn
   slots may run out of their 30 s before they reach her. Narrow the windows from this run; set the card's timeout (about 360 s).
2. Where `.go creature 66979` lands while she walks her loop, and how One reaches 4 yd of her for the dialog (`FollowUnit`; she
   stops walking while the dialog is open).
3. The way away: whether A (-11610.0, 1530.0) is open ground and reachable on foot, its height, the time to 100 yd from her, the
   delay from arrival to the fail (the 5 s check), and whether wave 1 was already sent (it is, if she reached point 7 first).
4. The blinks: the wire forms of `gone 6182` / `seen 6182` at point 17 and at the 1652 accept, and their spacing; whether the
   dialog closes on the 1652 blink.
5. The monster-say record: the texts as One hears them (2360, 5269, 2369, 2358, 3090 in Common), the speaker name. Set the quotes
   from the first runs and drop "unverified".
6. Her Shoot: the combat log form of her Shoot hits and misses, and its cadence (the C++ shoots at every attack timer; a rows spell
   list ticks every 1.25-1.35 s, so R1's cadence is a recorded difference, not a judged one).
7. `.npc aiinfo`'s class strings per world (namespace `mod_zone_westfall`, MSVC `struct ` prefix) and the EscortAI lines
   (`ScriptedEscortAI.cpp:550-555`, "State=0x...") before, during and after the escort: set the expects from the first runs.
8. Whether trt's wire lines show a unit's walk / run state (DA10, WV4); if yes, DA10 can become an M row of wf-tome.
9. Her survival: her health at each wave's end (`.npc info`); whether One's kills keep her well clear of death with walking,
   overlapping waves (12 raiders of level 17-18 on a 532 hp level 20).
10. Anything else that comes in: every `attack start by <entry> on ` that is not a raider's, and any creature at the farm.

## 8. Coverage check (Opus, 2026-11-14)

Independent inventory of the module (1 name, 2 hooks, 421 + 22 lines of C++, the README and the conf) against the world rows on
fork/1181dev cd020242e and the escort base.

### 8.1 Every row to its card

Read by a card: W2 (both); DA1, DA2, DA3 (both); DA4, DA9, DA11, DA13, DA14, DA15, DA18, WV1, WV2, WV3, WV4, WV6, WV8, Q3, H1
(wf-tome); DA20 (wf-tome-lost, wf-tome-group); DA22 (wf-tome-group).

No card: M: W1 (log read, 6.10); E: DA8, DA16, DA23, WV7, Q1, Q2, Q4, H2; U: W3, DA5, DA6, DA7 (shot), DA10 (recorded), DA12
(shot), DA17, DA19, DA21, WV5, WV9 (recorded), WV10 (recorded).

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/wf-module`), and none changes what a card judges; each is a
gameplay note or a clean-up that needs a decision before any change (A16: the C++ is the reference until proven wrong).

1. **Medium (to be confirmed by the first C++ run, 7.1).** `wf:220`, `wf:232`, `wf:244`: the trailing `true` of each
   `SummonCreature` reads like the run flag of the script's original signature, but here it is `pacifiedTimer` (1 ms,
   `Object.h:1099`); a new creature walks (`Creature.cpp:1376`, 6180's `flags_extra` 0) and `MovePoint` keeps the unit's gait. So
   the raiders walk about 93 yd at 2.55 yd/s: each reaches her attack radius about 27-31 s after its wave is sent. Meanwhile her
   15 s waits run on out of combat, so the waves overlap (wave 2 at about +15 s, wave 3 at about +30 s), and a raider out of
   combat for 30 s vanishes alive (`TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT`): the farthest spawn slots (4 and 5, about 30.5 s by
   reading) may never arrive. Fix: `pAdd->SetWalk(false)` after each summon (or a run option on the `MovePoint`), and drop the
   stray `true`.
2. **Low.** `wf:270-292`, `wf:336-342`: the wave lines hang on the shared list emptying and read the flags first to last. With
   overlapping waves (item 1) the list empties only after the last wave: she says 5269 once, and 2369 and 2358 never come (the
   later flags stay set until `ResetEvent`). A raider despawned alive leaves the list silently: if it was the last, no line. Fix:
   one count per wave, and the empty check in `SummonedCreatureDespawn` too.
3. **Low.** `wf:385-390`: the hook sets `eventInProgress` and says 2360 whether `Start` took or not. If she is in combat at the
   accept (`ScriptedEscortAI.cpp:470`), the escort never starts and the flag stays set until her death (only `ResetEvent`
   clears it, `wf:105-122`): every later accept of 1651 on that server does nothing, and 1651 cannot be completed until she dies.
   Rare (nothing hostile stands near the farm). Fix: set the flag and say 2360 only when the escort state is escorting after
   `Start`.
4. **Trivial.** `wf:39`, `wf:79`, `wf:359-364`: `DAPHNE_SHOOT_CD` is never used and `m_uiShootTimer` is never set, so the shoot
   timer branch is dead: she shoots at every attack timer. `m_uiWPHolder` (`wf:78`, `wf:132`) is written and never read. Fix: set
   the timer after each shot or drop it; drop the holder.
5. **Trivial.** `wf:186-196`: point 17 ends the escort by `Respawn()` instead of the base end of the path, so the player's
   escorting guid stays set until he logs out (`Player.cpp:3018`); only the dynamic respawn rate reads it (`Creature.cpp:2564`).
   Fix: let the path end (drop point 18 and use the instant-respawn end) or clear the guid.
6. **Trivial.** `wf:140`: point 4 removes the quest giver flag, already 0 since `Start` (`ScriptedEscortAI.cpp:513`); `wf:265`:
   the `MoveChase` in `JustSummoned` is replaced at once by the caller's `MovePoint`. Fix: drop both.
7. **Trivial.** `wf:394-400`: the 1652 accept makes her vanish and reappear at her spawn, with no comment why (after point 17 she
   is already reset). Harmless: her npc flags are 0 while she escorts, so no one can take 1652 from her then. Fix: a comment, or
   drop the branch (and R1's copy, DECISIONS 4).
8. **Trivial.** `wf:402`: the hook returns true for every quest. The core ignores the value (`Player.cpp:14993`), but
   `ScriptMgr.cpp:4795-4796` then skips a `CreatureScript` hook on the same creature. No effect today. Fix: return true only for
   1651 and 1652.
9. **Doc.** `readme:14-15`: "the core gives the creatures their `ai_name`". Daphne's `ai_name` is '' (`AggressorAI`) and nothing
   else scripts 1651, so an unloaded module leaves 1651 (an event quest) impossible and the Paladin's chain stops there. Fix: say
   so, and name R1 once it exists.

A core note (not counted, not this module's): `ScriptedEscortAI.cpp:574` reads `GetPosition(fPosX, fPosY, fPosY)`, already noted
in the Loch Modan sheet; only its error branch for a stored combat start more than 1000 yd away passes there.

Rows defects: **1**, in one rows wip package `wf-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). The ids:
**5400001-5400099**, the block reserved for Westfall. Checked: no `\b540[0-9]{4}\b` in `sql/`, `modules/` or `src/` on fork/1181dev
(the nearest ids in use are 5470880 and up); no `test-cases/*/SHEET.md` claims it (the nearest claim is Swamp of Sorrows'
5391001-5391099, below it; Loch Modan 3800001-3800099, Teldrassil 3568001-3568099, Thunder Bluff 3057001-3057099, Undercity
1018101-1018199, Silverpine 1978001-1978099, Western Plaguelands 2800001-2800099, Searing Gorge 5100001-5100099 and Ironforge
5200001-5200099 are all elsewhere; the only `540xxxx` in `test-cases/` is 5400000 as a timeout in two Naxxramas cards); every id
stays at or below 16777215 (`generic_scripts.id` / `condition_entry` are mediumint). Inside it: the map event **5400020** (the
escort), its failure script **5400021**, conditions 5400002-5400009, generic scripts 5400010-5400019 and 5400022-5400029,
`creature_ai_events` / `creature_ai_scripts` 5400030-5400049; the quest start scripts **1651** and **1652** are the quests'
numbers (no `quest_start_scripts` 1651 or 1652 exists). One dated update in `sql/database_updates/world/` (the next free stamp at
build time), a copy in `sql/d6/westfall_as_rows.sql` and its restore file; each id deleted before it is inserted, each statement
guarded by `WHERE EXISTS (... entry 6182 AND script_name = 'npc_daphne_stilwell')`, the template and quest updates by `ai_name =
''` / `StartScript = 0`, the shared conditions by `INSERT IGNORE`. Described here in prose; the SQL is the wip step's. The model
is `sql/d6/loch_modan_as_rows.sql` (an escort started by a quest accept, its summons and their lines).

- **R1 (high): 1651 has no rows** (D1-D7, D9, D10; D8 per its decision). The package:
  1. Daphne 6182 gets `ai_name` 'EventAI' (inert on a C++ world, 1.8).
  2. Quest 1651 gets `StartScript` 1651. Its `quest_start_scripts` 1651: first, end the script on the shared 230121 ("the C++
     runs"), while 5400020 already runs (condition 5400002 = MAP_EVENT_ACTIVE 36 5400020, DA5), and while she is in combat
     (`Start`'s refusal, before the text: item 3 not copied, DA6); then text 2360 (DA1); remove the quest giver flag (MODIFY_FLAGS
     4, DA2); no faction change (DA3); START_MAP_EVENT 61 5400020 (no time limit, as `LimitTime` is 0) with the failure condition
     5400004 = "she is dead, or the starter is dead or beyond 100 yd while she is out of combat" (an OR of 230130 and an AND of
     230126 with 999, condition 5400003) and the failure script 5400021; run (SET_RUN 25 1); START_WAYPOINTS 60 on her own
     `creature_movement_template`, the first move after 2500 ms (DA4).
  3. `creature_movement_template` 6182: points 0-17 of `swp` copied as points 1-18 with their waits (5000 at 4, 15000 at 7 and 8,
     10000 at 9, 5000 at 13); point 18 left out (never reached, DA16).
  4. The points' events (EventAI MOVEMENT_INFORM 29, waypoint motion, under condition 5400002; the inform key is the point less
     one in the template's numbering, a wip check): point 4: SET_EQUIPMENT 19 (ranged display 20728), SET_SHEATH 51 ranged
     (DA7); point 7: the first wave (generic script 5400011); point 8: SET_SHEATH ranged, the second wave (5400012); point 9:
     SET_SHEATH ranged, the third wave (5400013); point 10: SET_RUN 0 (DA10); point 11: text 3090 (DA11); point 13: the default
     equipment, SET_SHEATH unarmed, the "use standing" emote state (DA12); point 17: generic script 5400014: QUEST_EXPLORED 7 for
     1651 with the group (`datalong3` 1, `GroupEventHappens`, DA13), END_MAP_EVENT 62 5400020 in success, the listed raiders
     despawned in 2 s, and she despawns and is back at her spawn at once (DA14, DA15; wip check: a despawn with a respawn delay
     of 1 s or RESPAWN_CREATURE 71).
  5. The waves (5400011-5400013): 3, 4 and 5 TEMP_SUMMON_CREATURE 10 of 6180 by Daphne at Spawn1-5, despawn type
     `TEMPSUMMON_TIMED_DESPAWN_OUT_OF_COMBAT` 30 s (`dataint4`), each with a generic script (5400015-5400019, one per spawn slot)
     that sets the gait (DECISIONS 2) and moves the raider to its WPa and then its WPb (two MOVE_TO 3 steps, the second delayed
     by the first leg's time at that gait, or an EventAI MOVEMENT_INFORM on 6180 under 5400002: a wip check), and no attack order
     (WV4, as the C++). A map event data slot (SET_MAP_EVENT_DATA 65) records the waves sent (WV8).
  6. The wave lines: EventAI DEATH 6 on 6180 under condition 5400002 (inert on a C++ world: 5400020 never starts there), a script
     on Daphne: end it when a living 6180 is within 60 yd of her (TERMINATE_SCRIPT 31, "found"); else text 5269, 2369 or 2358 by
     the first wave not yet said, as the C++ flags (DECISIONS 3). Wip check: the dying raider is not counted as living at its own
     DEATH event.
  7. Her fight while the event runs (DECISIONS 5): EventAI on 6182 under 5400002: at combat start, SET_COMBAT_MOVEMENT 43 off; in
     combat every 2 s, Shoot 6660 on the victim when it is beyond 5 yd (DA18). The assist (D9): a repeating timer event on 6182
     under 5400002, out of combat, every 1 s: ASSIST_UNIT 72 with the escort's player as target (as the Loch Modan R1).
  8. Quest 1652 gets `StartScript` 1652 (DECISIONS 4): end on 230121; then she despawns and is back at her spawn at once (H1).
  9. The failure script 5400021: FAIL_QUEST 70 for 1651 (`GroupEventFailHappens`), the listed raiders despawned in 2 s, the quest
     giver flag back, and she disappears and is back at her spawn at once when alive (the C++ `ResetEscort`, DA20); when dead she
     keeps her corpse and normal 45 s respawn (DA21).
  10. Wip checks: the inform key; the summon's despawn-type field; the gait of a summon moved by MOVE_TO; whether the waypoint
     waits pause while she fights (DA9); on i1, that the accepts of 1651 and 1652 never start 5400020 nor blink her twice.
  - Not copied: the group-wide "all lost" rule (D8), item 3 (the refused start's text and flag), items 4-6 and 8 (no behaviour).
    Items 1 and 2 per DECISIONS 2 and 3; item 7 per DECISIONS 4.
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for Daphne; wf-tome and wf-tome-lost turn green with the same
  windows and their R1 `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | DA1 on no 2360; DA2 on "npcFlags: 2." (rows today); DA3 on a faction change; DA4 on no 5 s stop at point 4 (rows: the loop has none); WV1-WV3 on fewer `seen 6180`; DA9 on a wave sent early; WV4 on no raider attacking; DA18 on no Shoot line (rows today: melee); WV8 on no 5269; DA11 on no 3090; DA13 on 1651 not complete; DA14 on no blink or a spot away from her spawn; DA15 on "npcFlags: 0."; WV6 on a raider left; Q3 on no reward; H1 on no blink; DA20 on 1651 not failed or "npcFlags: 0." after the fail |
| 2. GM-set vs played | (the character: 4.1) played: the accepts, the follow, the fights, the run away, the walk back, the turn-in; GM-set: the hop, god mode, the reads, the `.go xyz` FALLBACKs, the quest premises by `quests_rewarded` |
| 3. places a player cannot reach | none: the farm, the hut and the field south are open ground; the hut's door is the escort's own way (lab point 2) |
| 4. which world | `.npc aiinfo` class of Daphne (W2) in each card's Setup |
| 5. shortcut kills | none: the raiders die to One's and her hits; no `.aoedamage`, no `.die`, no kill of Daphne |
| 6. anchored windows | `acc`, `p4`, `w1` / `w2` / `w3`, `k3`, `p11`, `h`, `r`, `n`, `l`, `f`, `b`, each set by the act and inside its step; FALLBACK clock windows only where a mode may stay silent (no `wait_for`) |
| 7. scaled | none (the full path, the full waits and the full waves are played) |
| 8. what the card does not see | the E and U rows (section 3); the rifle and the emote (shots at p4+2 and p11+8 for eyes); the gait and the line order (recorded); items 1-9 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("Script not found" on a rows world is the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-westfall/`, `rows:<stamp of wf-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop to her (`.go creature 66979`), the same-level premise (within 15 yd, abs(dz) < 3, a follow if she walked off), `.god on`, the W2 reads; the quests by `quests_rewarded` and her own dialog; no clear (nothing hostile at the farm) |
| 12. the lead's faction | One (Alliance): the quests are Paladin and Alliance only, Daphne an Alliance NPC (4.1) |

## 9. Reopening (2026-11-23): Moonbrook (event 151) and Leprithus (event 150)

Opus 5.5, 2026-11-23, the coverage check of the reopening. the owner’s decisions of 2026-11-23 (team notes,
the port notes, owner’s DECISIONS items 2 and 3): Moonbrook's scheduler goes into this
zone module, and Leprithus with it (the night half of one day/night pair), C++ first, then the rows twin, then the cards; WF1
reopens narrowly (one more box in the zone epic). The mapping read (team notes, the port notes items 1 and
2) is reused, not redone: its facts were checked against the code and the dumps below, and they hold (Moonbrook is Westfall's:
area 20 in zone 40; Leprithus stands 891 yd north of the graveyard, also Westfall). **Leprithus has no scripted fight** (one
EventAI row and one spell list, no phase, no yell, no summon): he is a boss card inside the zone (for now counted
as a boss), not a module.

**Rows today: equal on both modes.** Both schedulers are core code (`HE:1546-1547`), so a rows world runs them exactly as a C++
world; nothing differs until the move. The move creates the rows need: with the schedulers in the module and the module off,
nothing would start 150 or 151 (both rows are hardcoded 1), so the graveyard would stay empty for good. **R2 ships with the
move**, in the same apply (9.7).

### 9.1 Sources

- `HE` = `src/game/HardcodedEvents.cpp` on fork/1181dev **0172789d5** (1556 lines), read by `git show`:
  - Leprithus `HE:164-204`: the comment "Leprithus (rare) & Rotten Ghouls spawn at night" (:165); `Update` :168-179 (in the
    window and 150 not active: `StartEvent(150, true)`; out of it and active: `StopEvent(150, true)`); `Enable` :181-184 (empty);
    `Disable` :186-190 (stops 150 if active); `GetLeprithusState` :192-204, the window `tm_hour >= 22 || tm_hour <= 9` (:200),
    from `localtime(time())`.
  - Moonbrook `HE:206-246`: the comment "Moonbrook graveyard vultures(Fleshrippers) spawn at daylight" (:207); `Update`
    :210-221, `Enable` :223-226 (empty), `Disable` :228-232, `GetMoonbrookState` :234-246, the window
    `tm_hour < 21 && tm_hour > 9` (:242).
  - `LoadHardcodedEvents` `HE:1544-1554`: `new Leprithus()` :1546, `new Moonbrook()` :1547, the list :1553 (Leprithus before
    Moonbrook, so at 10:00 one pass stops 150 and then starts 151).
- `HEh` = `src/game/HardcodedEvents.h`: Leprithus `HEh:64-84` (enum :68-72, `LEPRITHUS_EVENT_ONGOING = 150`; the struct
  :74-84 passes that enum value to `WorldEvent` as the event id); Moonbrook `HEh:86-106` (enum :90-94 with 151; struct :96-106).
- `GE` = `src/game/GameEventMgr.cpp`: `StartEvent` :73-106 (a hardcoded event's `Enable()` :82-90; with overwrite the start is
  now, :92-97); `StopEvent` :108-130 (with overwrite the start is now minus the length, :116-121); `EnableEvent` :132-171, the only
  caller of a `WorldEvent::Disable` (:157-163, and only while the event is active); `LoadFromDB` fills the hardcoded list through
  `LoadHardcodedEvents` (:262); `Update` :622-683 runs the hardcoded list unless disabled (:628-640), then the window loop, which
  skips every `hardcoded` or `disabled` event (:644-645). `GEh` = `GameEventMgr.h:84-96`, `struct WorldEvent` (`Update`,
  `Enable`, `Disable`, `GetNextUpdateDelay` with a one-day default, `m_eventId`).
- `Wd` = `src/game/World.cpp`: `GameEventMgr::LoadFromDB` :2206; `sScriptMgr.Initialize()` :2380, which calls the modules' loader
  callback (`ScriptMgr.cpp:5995`); `GameEventMgr::Initialize` and the first `Update` :2463. `DMo` =
  `src/mangosd/DynamicModules.cpp:229` (`BeginModuleScripts` / `EndModuleScripts` around each module's loader).
- `Cmd` = `src/game/Commands.cpp`: `.event start` :13012-13056 (refuses an event already active or disabled), `.event stop`,
  `.event disable` (EnableEvent); `module unload` :273-292 (`UnloadModuleWhileRunning`: the library stays loaded, the scripts
  are unregistered).
- `fxc` = `test-cases/Fireworks-Show/fx_cards.py`: the client clock is `GetGameTime()` (:364, the server's local hour and
  minute); the core's pass cadence measured by the fx cards: every 2 minutes at second :01 (:572).
- Rows (fork/1181dev base `tw_world_*.sql` and every dated update):
  - `game_event` 150 and 151: start and end `'0000-00-00 00:00:00'`, occurrence 525600, length 33720, **hardcoded 1** (never
    read by the window loop); 151's description "Fleshrippers Spawn (Westfall, Moonbrook)".
  - `game_event_creature`: 151 = 52594, 52595, 52596, 90279, 90280; 150 = 28458, 1246384, 1246385, 1246388-1246392.
  - The spawns (map 0; respawn in s; wander in yd):

| guid | entry | x, y, z | respawn | wander | event |
|---|---|---|---|---|---|
| 52594 | 1109 Fleshripper | -10988.2, 1600.1, 45.64 | 300 | 5 | 151 |
| 52595 | 1109 | -10961.7, 1603.69, 47.57 | 300 | 5 | 151 |
| 52596 | 1109 | -10976.4, 1610.5, 46.03 | 300 | 5 | 151 |
| 90279 | 1109 | -10990.2, 1623.08, 45.10 | 300 | 5 | 151 |
| 90280 | 1109 | -10962.3, 1625.83, 46.44 | 300 | 5 | 151 |
| 1246392 | 846 Ghoul | -10987.2, 1598.32 | 300 | 5 | 150 |
| 1246391 | 846 | -10962.0, 1605.37 | 300 | 5 | 150 |
| 1246390 | 846 | -10972.9, 1609.66 | 300 | 5 | 150 |
| 1246389 | 846 | -10986.2, 1623.26 | 300 | 5 | 150 |
| 1246388 | 846 | -10963.9, 1626.13 | 300 | 5 | 150 |
| 28458 | 572 Leprithus | -10085.7, 1558.14, 40.81 | 43200 | 0 | 150 |
| 1246384 | 846 | -10084.0, 1556.37, 40.86 | 300 | 0 | 150 |
| 1246385 | 846 | -10081.5, 1557.71, 41.08 | 300 | 0 | 150 |

  - 846 and 572 have no other spawn (7 + 1 in the world, all the event's). 1109 has 42 other spawns in Westfall: the nearest to
    the graveyard's centre (-10975, 1612) is **89807 at 98 yd**; the nearest to Leprithus' spot is 86145 at 87 yd (6.11).
  - EventAI (from the read, checked): 572 casts Poison Proc 3616 on itself at spawn (its melee then poisons, 744), spell list
    5720 casts Wither Touch 4974 on its victim every 12-20 s; 846 casts Poison Proc 11919 on itself at spawn; 1109's spell list
    11090 (Muscle Tear 12166) is the template's, shared by its 42 other spawns. Loot 572 (19 rows): one of Ghoul Fingers 1314
    (75 %) or Ghoulfang 1387 (25 %) in group 5, always.

### 9.2 Mechanic rows

"Rows" is the mode after the move: R2's windows. Today both modes run the core (above).

**The day, "MB" (event 151)**

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MB1 | 10:00-20:59: five Fleshrippers at the five graveyard spots | `HE:234-246`, `geC151` | R2: 151 10:00, 660 min | five `seen 1109 ` per unit within 30 yd of the centre (6.11) | M | D16 | wf-moonbrook-day |
| MB2 | by day no Ghoul in the graveyard | `HE:192-204` (150 off) | R2: 150 off | `F seen 846 ` for 20 s at the graveyard | M | D16 | wf-moonbrook-day |
| MB3 | a vulture killed by day comes back after 300 s | the spawn row | the same row | | E | equal | |
| MB4 | the vultures' fight (Muscle Tear 12166) | template 1109, list 11090 | the same | | E | equal | |
| MB5 | at the first pass after 21:00:00 the five leave | `HE:210-221` | 151's end + 1 s | five `gone 1109 ` per unit in 20:59:55-21:02:10 | M | D16, D17 | wf-moonbrook-dusk |
| MB6 | at the first pass after 10:00:00 the five come | `HE:210-221` | 151's start + 1 s | five `seen 1109 ` in 09:59:55-10:02:10 | M | D16, D17 | wf-moonbrook-dawn |
| MB7 | the loot (Stringy Vulture Meat for quest 38) | the template's table 1109 | the same | | E | equal | |

**The night, "LP" (event 150)**

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| LP1 | 22:00-09:59: five Ghouls at the vultures' spots | `HE:192-204`, `geC150` | R2: 150 22:00, 720 min | five `seen 846 ` within 30 yd of the centre | M | D16 | wf-leprithus |
| LP2 | by night no vulture in the graveyard | `HE:234-246` (151 off) | R2: 151 off | `F seen 1109 ` for 20 s, the five guids' spots (6.11) | M | D16 | wf-leprithus |
| LP3 | Leprithus with two Ghouls at his spot | `geC150` | the same | `seen 572 ` and two `seen 846 ` within 3 s of the hop | M | D16 | wf-leprithus |
| LP4 | by day nothing at his spot | 150 off | 150 off | `F seen 572 ` and `F seen 846 ` for 15 s after the hop | M | D16 | wf-moonbrook-day |
| LP5 | Wither Touch 4974 on his victim every 12-20 s | list 5720 | the same | `spell 4974 by 572` at least once in 25 s of his fight | M | equal | wf-leprithus |
| LP6 | his Poison Proc 3616 at spawn, the melee poison 744 | EventAI 57201 | the same | recorded: `aura+` 744 on the lead | E | equal | (wf-leprithus records) |
| LP7 | the loot: exactly one of Ghoul Fingers 1314 / Ghoulfang 1387 | `clt572` group 5 | the same | the bag count of the two before and after the loot: +1 in total | M | equal | wf-leprithus |
| LP8 | his 12 h respawn; killed at most once a night | the spawn row 43200 | the same | | U | equal | (`.respawn` FALLBACK, 9.5) |
| LP9 | the Ghouls' Poison Proc 11919 | EventAI 84601 | the same | | E | equal | |
| LP10 | at the first pass after 10:00:00 the graveyard Ghouls leave | `HE:168-179` | 150's end + 1 s | five `gone 846 ` in 09:59:55-10:02:10 | M | D16, D17 | wf-moonbrook-dawn |
| LP11 | at the first pass after 22:00:00 the graveyard Ghouls come | `HE:168-179` | 150's start + 1 s | five `seen 846 ` in 21:59:55-22:02:10 | M | D16, D17 | wf-moonbrook-dusk |

**The schedulers, "SC"**

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SC1 | 21:00-21:59 the graveyard is empty (no window covers it) | `HE:200`, `:242` | R2 copies | `F seen 1109 ` and `F seen 846 ` from 21:02:10 to 21:58 | M | D20 | wf-moonbrook-dusk |
| SC2 | the change comes at a pass, every 2 min at second :01 | `GE:622-683`, `fxc:572` | boundary + 1 s | recorded: each change's seconds after the hour | M | D17 | wf-moonbrook-dusk, wf-moonbrook-dawn |
| SC3 | a GM `.event start` / `.event stop` of 150 / 151 is undone by the next pass | `HE:168-179`, `:210-221` | shifts the daily phase until a restart | | U | D18 | |
| SC4 | `.event disable 150` / `151` stops it and writes the row's `disabled` | `GE:132-171`, `HE:186-190`, `:228-232` | `GE:132-171` (a plain stop) | | U | equal | |
| SC5 | a restart inside a window: the first `Update` at boot starts it | `Wd:2463` | `Initialize` reads the window | | E | equal | |
| SC6 | the local clock (daylight saving) | `localtime` | UTC-fixed period | | E | D16 | |
| SC7 | `.event info 150` / `151` says active in its window, not active out of it | `GE`, `Cmd` | the same command | each card's Setup premise | M | D15 | all four |

**The world, "W"** (W1-W3 are the module's, 1.1)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W4 | the loader registers the two schedulers; a log line says so | the loader (9.6) | no line | the mode by Daphne's `.npc aiinfo` (W2) | E | D15 | (all four, the Setup's W2 read) |
| W5 | `module unload`: the hook drops 150 / 151 and puts the rows' flag back | the hook (9.6) | n/a | | U | D19 | |

27 rows: M 15 (MB1, MB2, MB5, MB6, LP1, LP2, LP3, LP4, LP5, LP7, LP10, LP11, SC1, SC2, SC7), E 8 (MB3, MB4, MB7, LP6, LP9, SC5,
SC6, W4), U 4 (LP8, SC3, SC4, W5). Source keys `geC150` / `geC151` = `game_event_creature`, `clt572` =
`creature_loot_template` 572.

### 9.3 Parity

D15-D20 are in 1.7. In short: equal on both by design (D15, D19, D20), accepted (D17 within one pass, D18 GM only), and **one
open**: D16, daylight saving. A `game_event` window is a period in seconds from a start read through `UNIX_TIMESTAMP`, so a daily
window keeps its UTC hour; the C++ follows the local clock. The lab worlds run CET/CEST: with the start written in winter, a rows
world is right from the last Sunday of October to the last Sunday of March and 1 h late the other half (the graveyard then empty
22:00-22:59). Creatures have no spawn-state table (`gameobject_spawn_state` only, `ObjectMgr.cpp:6182`), so the rows cannot gate
them by LOCAL_TIME either. DECISIONS 9.

### 9.4 How a card reaches the time window

**By the clock, not by `.event`.** The two windows cover 23 of the 24 hours, so every card runs in its real window and none
needs a shifted clock:
- Each card names its window in its header (231 queues it inside those hours). The Setup reads the client clock
  (`GetGameTime()`, the server's local hour and minute, `fxc:364`) and `.event info 150` and `.event info 151` (SC7, the
  fx watcher's `Event NNN: ... [active]` parse); outside its window, or with the wrong event active, the card is cannot_judge,
  never red. The dusk and dawn cards then wait in the Setup (an `until` on the minute, up to 10 min, as fx-show's Setup waits for
  minute 12-55) for 20:58:00 and 09:58:00.
- **No card sends `.event start` / `.event stop` / `.event disable` for 150 or 151.** On C++ the next pass undoes a GM start or
  stop within 2 min (SC3), so the card would read a two-minute artefact; on rows the same command shifts the daily window's phase
  in memory until a restart (D18), so the card would leave the world wrong for every later card. Hence also: the cards change no
  global state and run on every world, i1 / i2 / w2 (C++) and i3 / w1 (rows), in parallel with any card that is not at the
  graveyard or at Leprithus' spot.
- The hours 02:00-03:00 are avoided (event 152's console noise reddens `forbid_err` on map 0).
- The mode is read as for the Tome cards: one hop to Daphne (`.go creature 66979`), `.npc aiinfo` (W2: the module's AI = C++,
  `CreatureEventAI` = rows), then the hop to the subject. The schedulers and Daphne's script live in one module behind one
  `Enable`, so her class is the schedulers' mode too (W4).

### 9.5 Card plan

Single, mode-agnostic cards (the same clauses on both modes), prefix `wf-`, **lead faction Alliance** (Westfall is a Human zone,
the Westfall quests are Alliance): One leads the two cards that fight, Pali the two that watch, so they can run side by side.
None starts an event.

| Card | Folder | Lead | Window (local) | Reads | Starts an event |
|---|---|---|---|---|---|
| wf-moonbrook-day | `Moonbrook-Graveyard` | One | 10:05-20:50 | SC7; MB1 (five vultures), MB2 (no Ghoul); the hop to Leprithus' spot: LP4 (nothing there) | no |
| wf-leprithus | `Leprithus` | One | 22:05-09:50, not 02:00-03:00 | SC7; LP1, LP2 at the graveyard; the hop to his spot: LP3; the fight: LP5, LP6 recorded; the loot: LP7 | no |
| wf-moonbrook-dusk | `Moonbrook-Graveyard` | Pali | starts 20:50-20:58, ends about 22:03 | SC7; MB5 (the five leave in 21:00:00-21:02:10), SC1 (empty until 21:58), LP11 (five Ghouls in 22:00:00-22:02:10), SC2 recorded | no |
| wf-moonbrook-dawn | `Moonbrook-Graveyard` | Pali | starts 09:50-09:58, ends about 10:03 | SC7; LP10 (the Ghouls leave in 10:00:00-10:02:10) and MB6 (the vultures come in the same pass), SC2 recorded | no |

- **Steps.** Setup: `.god on`, the W2 hop and read, the hop to the graveyard's centre (`.go xyz -10975 1612 46`), `.gm off`
  and 2 s before any `seen` / `F seen` read, `.gm visible on` after it (the lab's rule). wf-leprithus: One stands 5 yd off his
  spot, lets him come (he is hostile), `{ melee = true }` hold, takes 25 s of his fight under `.modify hp 500000` (not `.god`:
  the debuff must land), then kills him and loots. `.respawn` near his spot is the FALLBACK when LP3's premise finds him dead
  (killed earlier the same night; LP8, recorded).
- **The dusk card is the one that sees D16.** In summer on a rows world its MB5 and LP11 fall an hour late: red on rows, green on
  C++, as long as D16 is open (DECISIONS 9 decides whether that red is an `expect_fail` naming D16 or a defect to fix).
- **The other 1109 spawn** (6.11): 89807 wanders 98 yd from the graveyard's centre; if the wire streams it, the `seen 1109 `
  counts read the five guids' spots (`mx` 5 within 30 yd) and not the entry alone.
- **Costs:** day 3 min, leprithus 4 min, dusk 70 min (one hour of watched emptiness, SC1), dawn 8 min. The dusk card may be cut to
  two cards (20:58-21:03 and 21:58-22:03) if 231 needs the slot (`split`: the hour between is not watched then and SC1 reads
  only its two ends).
- `depends` = `core:src/game/GameEventMgr.cpp`, `core:modules/mod-zone-westfall/`, `rows:<stamp of wf-rows-3>`,
  `trt:crates/trt/`.

### 9.6 Move plan and the core hook

What moves (about 128 core lines): `HE:164-246` (both structs' code), `HEh:64-106` (both enums and structs) and the two
registrations `HE:1546-1547` with their entries in the list `HE:1553`, into a new `modules/mod-zone-westfall/src/westfall_events.cpp`
(the structs renamed into the module's namespace; the enum values kept as the event ids), registered by the loader after
`AddSC_westfall()` under the same `mod-zone-westfall.Enable`. Nothing of the two stays in core.

**The minimal core hook (one function, shared with the Darkmoon Faire move):** `GameEventMgr::AddHardcodedEvent(WorldEvent*)`,
exported, called from a module's loader:
- it appends the event to `mGameEventHardcodedList` and sets `mGameEvent[id].hardcoded = 1` **in memory**, so the window loop
  (`GE:644-645`) skips the row whatever R2 says: that one flag is the whole gate between the module and the rows;
- it refuses an id with no `game_event` row and an id already in the list (a second `module load`), with a log line;
- it records the owning module (the current one between `BeginModuleScripts` and `EndModuleScripts`, `DMo:229`), so that
  `module unload` (`Cmd:273-292`) removes the module's events from the list and puts back each row's own `hardcoded` value
  (W5, D19); a module never unloaded needs no more.

The timing holds without any other change: the loader runs at `Wd:2380`, after `LoadFromDB` built the list and read the rows
(`Wd:2206`, `GE:262`) and before the first `Update` (`Wd:2463`). `GameEventScript` (`ScriptObjects.h:682-690`, `OnStart` /
`OnStop` / `OnUpdate`) is not enough: it is keyed by an event id that something else must start, and it cannot add a
`WorldEvent`. The module also calls `IsActiveEvent`, `StartEvent` and `StopEvent` and derives from `WorldEvent`: on Windows,
mangosd is rebuilt with the new export and those symbols checked in the export list (a module calling a core function the old
exe never exported hangs the world).

### 9.7 The rows twin R2

R2 (**medium**: needed the day the move lands; until then the core drives both modes). In the Westfall package, a new delta
**`wf-rows-3`** (a dated update with its `westfall_as_rows.sql` / `westfall_restore.sql` parts), **no new ids**:
- `game_event` 151: `hardcoded` 0, `start_time` a winter day at 10:00:00 (say `'2026-11-24 10:00:00'`), `end_time`
  `'2036-12-31 23:59:59'`, `occurrence` 1440, `length` 660. `game_event` 150: the same at 22:00:00, `length` 720. Two
  UPDATEs; the spawns, EventAI, loot and links stay as they are.
- The restore puts back occurrence 525600, length 33720, hardcoded 1 and the `'0000-00-00 00:00:00'` dates (the package gate
  checks that strict mode takes the zero dates, as the dump does).
- On a C++ world the two rows are inert (the hook's in-memory flag, D15); on a rows world they are the schedulers. Both window
  ends are exclusive (`CheckOneGameEvent`), so 10:00 + 660 min ends at 21:00 and 22:00 + 720 min at 10:00, the hour 21
  copied (D20).
- Not copied: D16 (no rows can follow daylight saving); D17 and D18 are the mechanism's.
- Post-check: on i3, `.event info 151` active at 10:01, not at 21:01; `.event info 150` active at 22:01 and 09:59; then the four
  cards green on rows with the same clauses.

### 9.8 Module defects (from item 10)

10. **The empty hour** (low; SC1, D20): 21:00-21:59 has neither the vultures nor the Ghouls (`HE:200` `>= 22`, `HE:242` `< 21`).
    Possibly meant (a dusk pause), possibly an off-by-one. Copied by R2 (A16); DECISIONS 10.
11. **The enum value is the event id** (doc): `LEPRITHUS_EVENT_ONGOING = 150` and `MOONBROOK_EVENT_ONGOING = 151` are both a state
    value and the `game_event` id (`HEh:68-72`, `:90-94`). The move names the ids as ids.
12. **`Enable()` empty, `Disable()` reachable only by `.event disable`** (doc; SC4): `GE:157-163` is the only caller. No behaviour.
13. **`localtime()` shared buffer** (trivial): called on the world thread only here (the hardcoded list runs in `GE:628-640`), so no
    race in practice; `localtime_r` when the code moves.

### 9.9 Open checks and lab notes

- 6.11 (the lab, read-only): whether the wire's `seen` line carries the guid or the position; the distance at which 89807 (98 yd)
  and 86145 (87 yd from Leprithus) are streamed to a lead standing at the graveyard's centre and at 5 yd from his spot.
- 6.12: `.event info 150` / `151` output on 1181dev (the `[active]` mark the fx watcher parses).
- 6.13 (the lab, first C++ run of the dusk card): the seconds of the two changes after the hour (SC2; two passes, `fxc:572`).
- 6.14: the lab worlds' time zone (`date` on i1, i3, w1); D16 is moot on a UTC server.
- Lab: the dusk and dawn cards hold a world's graveyard for their window; any other card at the graveyard is "not with" them
  (the place, not a global state).

### 9.10 Counts of the reopening

27 mechanic rows: M 15, E 8, U 4 (all 15 M read by the four cards). D: 6 new (D15-D20: equal on both 3, accepted 2, open 1).
Module defects: 4 new (items 10-13: low 1, trivial 1, doc 2). Rows defects: 1 new (R2 medium, ships with the move). Core: one
hook (`AddHardcodedEvent`, shared with the Darkmoon Faire). Cards: 4 new, none starts an event.

## 10. Second pass (2026-11-23): the landed core hook and the event schedule

Opus 5.5, 2026-11-23, after section 9. Between section 9 and this pass the core pieces it asked for landed on fork/1181dev
**9f351f570**: the hook `GameEventMgr::AddHardcodedEvent` (aaf3ad732, with the second-event fix of 9f351f570), the table
`game_event_schedule` (eec3206e8, update `20261123220000_world.sql`), and the conditions LOCAL_WEEK 113, SPELL_COOLDOWN 114,
SAVED_VARIABLE_BEFORE_NOW 115 with the condition source 18 (4118e5bac). The module step (moving the two schedulers) has not
happened: `HardcodedEvents.cpp` / `.h` are the same on fork/1181dev 9f351f570, 0172789d5 and this branch, so every `HE` / `HEh`
line of section 9 holds (except the list line, 10.2). This pass checks section 9 against the landed code. Section 9 stays as
written; **where the two differ, this section stands** (the move plan, R2, D15-D21, the card plan).

### 10.1 Sources (fork/1181dev 9f351f570)

- `GE2` = `src/game/GameEventMgr.cpp` (1322 lines): `CheckOneGameEvent` :46-51 (the old window: a period counted from
  `UNIX_TIMESTAMP(start_time)`, so fixed in UTC); `WakeEventsPass` :138-143; **`AddHardcodedEvent` :145-242** (the owner is the
  dynamic module whose loader is running, else `<core>`; it refuses an id with no `game_event` row or one another owner drives,
  :165-196; it keeps the row's own `hardcoded` value and sets it to 1 in memory, :226-237); **`RemoveHardcodedEventsOfModule`
  :244-267** (puts the saved values back); **`LoadScheduleConditions` :269-325** (skips a row whose condition tree needs a target,
  a source or a map, :312-316); `EnableEvent` :343-381 (a listed event gets its own `Disable()`, any other a stop); the core's own
  events recorded as owners at load :475-489; **`Update` :849-924**: the hardcoded list first (:855-867), then every row that is
  neither hardcoded nor disabled (:871-872); a row with a schedule is decided by its condition alone, its window ignored
  (:874-879); a schedule asks for the next pass at the next minute (:915-918), so the rows' pass comes at hh:mm:01.
- `GEh2` = `src/game/GameEventMgr.h`: `struct WorldEvent` :84-95 (`GetNextUpdateDelay` returns `max_ge_check_delay`, 86400 s, by
  default, :94, :30); `isValid` = length above 0 (:60); `GameEventSchedule` :160-166; `HardcodedEventOwner` :206-213.
- `Cnd2` = `src/game/Conditions.cpp`: LOCAL_TIME 53 :794-810 (`localtime` of the map's time or, with no map, of `time()`: the
  local clock with daylight saving; requirement none, :123); TIME_IN_HOUR 112 :1311-1325; LOCAL_WEEK 113 :1329-1347;
  `CanBeUsedWithNoParams` :2715-2735.
- `Wd2` = `src/game/World.cpp`: `GameEventMgr::LoadFromDB` :2206, `LoadConditions` :2210, `LoadScheduleConditions` :2211,
  `sScriptMgr.Initialize()` (the modules' loaders) :2381, `GameEventMgr::Initialize` :2464.
- `SM2` = `src/game/ScriptMgr.cpp`: `UnloadModuleWhileRunning` :269-290 calls `RemoveHardcodedEventsOfModule` (:277).
- `Cmd2` = `src/game/Commands/Commands.cpp:13010-13015`: `.event info` prints `Driven by: <owner>; hardcoded <flag>`, with
  `; schedule <condition>/<hold>` when the event has a schedule row; the owner is `window/schedule` when no world event drives it.
- `wfl` = `modules/mod-zone-westfall/src/mod_zone_westfall_loader.cpp` (22 lines): `mod-zone-westfall.Enable` :15,
  `AddSC_westfall()` :20.
- The core spec of the hook and the schedule (team notes, the port notes, "(c) Module / rows side",
  "Release order" and "Expressing the events"): the three pieces of a move ship as one; each moved `WorldEvent` returns a delay
  of at most 60 s.

### 10.2 Corrections (to section 9 and to the read)

The read is team notes the port notes.

1. The list line is **`HE:1554`** (`eventList = { ... }`), not `:1553` (9.1, 9.6 and the read's items 1 and 2);
   `LoadHardcodedEvents` spans `HE:1543-1555`.
2. `Cmd` is `src/game/Commands/Commands.cpp`, not `src/game/Commands.cpp` (9.1).
3. **The plain rows twin is not equal.** The read's "151 with hardcoded 0, start 10:00, occurrence 1440, length 660 behaves the
   same way" and 9.7's R2 count the day from `UNIX_TIMESTAMP(start_time)` (`GE2:46-51`): on a CET/CEST host the windows are 1 h
   late half the year (D16), and a GM start or stop moves the phase until a restart (D18). The schedule rows of 10.5 follow the
   local clock as the C++ does; **10.5 replaces 9.7**.
4. 9.6's hook landed in the shape 9.6 asked for, plus an `alsoDriven` list (not used here). One thing 9.6 missed:
   `GetNextUpdateDelay` defaults to a day (`GEh2:94`). Today's core schedulers change on time only because other events ask for
   shorter passes (the 2-minute cadence of `fxc:572`); a moved struct must return at most 60 s itself (module item 14).
5. 9.4's mode read by Daphne's `.npc aiinfo` is replaced by `.event info 150` / `151` (`Cmd2`), which names the driver itself
   (W6); the hop to Daphne leaves every Setup.
6. 9.6's timing holds on 9f351f570: the loaders run at `Wd2:2381`, after `LoadFromDB` (`Wd2:2206`) and before the first pass
   (`Wd2:2464`). The schedule is read before the loaders (`Wd2:2211`) and keeps its rows for 150 / 151 on a C++ world too; the
   pass skips them while the hook's flag is 1 (`GE2:871-872`).

### 10.3 Mechanic rows, new and changed

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W6 | `.event info 150` / `151` names the driver: with the module an owner other than `window/schedule` and `hardcoded 1`; without it `window/schedule; hardcoded 0; schedule <condition>/0`; before the move `<core>; hardcoded 1` on every world | `GE2:145-242`, `Cmd2` | `game_event_schedule` 150 / 151 | the line, judged against the world's mode once the move has landed, recorded before | M | D15 | all three |
| SC8 | the pass that brings the change: on C++ the module's own pass (at most 60 s apart, module item 14); on rows the schedule's pass at hh:mm:01 | module item 14, `GE2:915-918` | the same | SC2's recorded seconds | E | D17 | (SC2) |

Changed rows of 9.2: SC3 (a GM start or stop) and SC6 (daylight saving) are now equal on both modes (D18, D16); MB1, MB2 and
LP4 move from wf-moonbrook-day to wf-moonbrook-dawn; LP1 and LP2 move from wf-leprithus to the dawn and dusk cards (10.7).

### 10.4 The move: what needs the hook, what is content only

| Piece | From | Lines | Goes to | Needs |
|---|---|---|---|---|
| `Leprithus`: the comment, `Update`, `Enable`, `Disable`, `GetLeprithusState` | `HE:164-204` | 41 | `modules/mod-zone-westfall/src/westfall_events.cpp` | the hook |
| `Moonbrook`: the same five | `HE:206-246` | 41 | the same file | the hook |
| the two enums and structs | `HEh:64-106` | 43 | the same file, in the module's namespace (the ids named as ids, item 11) | the hook |
| `new Leprithus()`, `new Moonbrook()` and their two names in the list | `HE:1546-1547`, `:1554` | 2 removed, 1 edited | | the core edit of the same step |
| new: two `AddHardcodedEvent` calls in the loader after `AddSC_westfall()`, under `mod-zone-westfall.Enable` (`wfl:15-21`); a `GetNextUpdateDelay` override in each struct (module item 14) | | about 15 | the module | the hook |
| **moved** | | **about 128 core lines** (`HE` 82 + 3, `HEh` 43) | | |
| R2: `hardcoded` 0 on 150 / 151, four conditions, two schedule rows (10.5) | | 7 rows | the Westfall rows package | content only (the table and the conditions exist on 9f351f570) |
| the spawns (13 `creature`, 13 `game_event_creature`), EventAI 57201 / 84601, spell list 5720, loot 572 | | unchanged | stay as rows | nothing (the same rows on both modes) |
| the three cards (10.7) | | | `test-cases/Westfall/` | content only: they read the real hours and run today (the core drives both modes until the move) |

**Ships as one** (the core spec's release order): R2, the module build that registers the two events, and the core build without
`new Leprithus()` / `new Moonbrook()`. Each alone fails: R2 before the core edit gives two drivers (the core's structs ignore the
flag, `GE2:855-867`; both follow the same hours, so the graveyard looks right, but two passes start and stop the same events); the
core edit without R2 leaves 150 / 151 at `hardcoded` 1 with no driver on a module-off world (the graveyard frozen in its last
state); the module before the core edit is refused (`<core>` owns the ids, `GE2:176-196`) and nothing changes. On Windows mangosd
is rebuilt with `AddHardcodedEvent`, `IsActiveEvent`, `StartEvent` and `StopEvent` in its export list (`dumpbin /exports`).

Nothing of the two schedulers stays in the core. What stays is shared by every event: `GameEventMgr`, the `.event` commands, the
hook and the schedule.

### 10.5 The rows twin R2 (replaces 9.7)

Plain `game_event` rows do the hours but not the clock (correction 3). The schedule does both: LOCAL_TIME 53 needs no target,
source or map (`Cnd2:123`, accepted by `LoadScheduleConditions`) and reads `localtime(time())` exactly as the C++ does (`HE:194-198`,
`:236-240`). No LOCAL_WEEK 113, SPELL_COOLDOWN 114 or SAVED_VARIABLE_BEFORE_NOW 115 leaf is needed: both windows are plain hours
of every day. No hold condition: nothing in the C++ freezes these two (`.event disable` stops them on both modes, SC4).

In the Westfall rows package, a new delta `wf-rows-3`, ids **5400050-5400053** (free in `sql/` and `modules/` of every fork branch;
R1 uses 5400001-5400049 and 5400099). Plain values below; the generator writes its usual insert-if-absent shape:

```sql
-- the day window of event 151 and the night window of event 150, read on the local clock as the scheduler reads it
INSERT INTO `conditions` (`condition_entry`, `type`, `value1`, `value2`, `value3`, `value4`, `flags`) VALUES
(5400050, 53, 10, 0, 20, 59, 0),          -- 10:00-20:59
(5400051, 53, 22, 0, 23, 59, 0),          -- 22:00-23:59
(5400052, 53, 0, 0, 9, 59, 0),            -- 00:00-09:59
(5400053, -2, 5400051, 5400052, 0, 0, 0); -- 22:00-09:59
INSERT INTO `game_event_schedule` (`event`, `condition_id`, `hold_condition_id`, `comment`) VALUES
(150, 5400053, 0, 'Leprithus and the Ghouls at night'),
(151, 5400050, 0, 'Moonbrook graveyard vultures by day');
UPDATE `game_event` SET `hardcoded` = 0 WHERE `entry` IN (150, 151);
```

- The dates, occurrence and length stay as they are: a scheduled event ignores them (`GE2:874-879`); the length must stay above
  0 (`GEh2:60`). No zero-date write, so no strict-mode question for the restore.
- The restore: `hardcoded` 1 on 150 / 151; the two schedule rows and the four conditions deleted.
- The hour 21 stays empty (D20).
- The package gate must know `game_event_schedule` and the condition types 112-115 (the core spec's trt part) before R2 can pass.
- Post-check on i3: `.event info 150` prints `Driven by: window/schedule; hardcoded 0; schedule 5400053/0`; at 10:01 151 is active
  and 150 not; at 21:01 neither; at 22:01 150 is active. On i1: `.event info 150` names the module's owner with `hardcoded 1`.

### 10.6 Parity D (restates D15-D20; D21 new)

| D | What | C++ (the module) | Rows (R2 of 10.5) | Class |
|---|---|---|---|---|
| D15 | who drives 150 / 151 | the module's two structs through the hook; the rows' flag 1 in memory | the schedule rows; flag 0 | equal on both by design; now readable (W6) |
| D16 | daylight saving | `localtime` | LOCAL_TIME reads `localtime` | **equal on both** (was open) |
| D17 | the moment of the change | the module's pass, at most 60 s after the hour | hh:00:01 | accepted (within one pass); equal to the second with module item 14's aligned delay |
| D18 | a GM `.event start` / `.event stop` of 150 / 151 | undone by the module's next pass | undone by the next minute's pass (the schedule ignores the moved start) | **equal on both** (was accepted) |
| D19 | `module unload` | the hook drops both and puts flag 0 back (`SM2:277`, `GE2:244-267`) | the schedule from the next pass | equal on both by design (the code has landed) |
| D20 | the empty hour 21:00-21:59 | `HE:200`, `:242` | 5400050 ends 20:59, 5400053 starts 22:00 | equal on both |
| D21 | a partial apply (10.4) | | | equal only when the three pieces ship as one |

DECISIONS 9 (daylight saving) is settled by D16 and DECISIONS 11 (the hook) by the landed code; neither needs an answer now.

### 10.7 Card plan (3 cards; replaces 9.5's four)

Single, mode-agnostic cards (the same clauses on both modes), prefix `wf-`. **No card sends `.event start`, `.event stop` or
`.event disable` for 150 / 151**: on both modes the next pass undoes it within a minute (D18), so a GM start buys no window, and the
two windows cover 23 of the 24 hours, so each card runs in its real hours (its header names them; 231 queues it inside). No card
sets global state; a card is "not with" another card at the same spot (the graveyard, or Leprithus' spot). **Lead faction:
Alliance** (Westfall is a Human zone, its quests are Alliance; the Fleshrippers, the Ghouls and Leprithus are hostile to both): One
fights, Pali watches.

| Card | Folder | Lead | Window (local) | Reads | Est |
|---|---|---|---|---|---|
| wf-moonbrook-dawn | `Moonbrook-Graveyard` | Pali | start 09:50-09:57, end about 10:05 | W6, SC7; LP1 before 10:00; LP10 and MB6 in the 10:00 pass; MB1 and MB2 after it; the hop to his spot: LP4; SC2 recorded | 12 min |
| wf-moonbrook-dusk | `Moonbrook-Graveyard` | Pali | start 20:50-20:57, end about 22:04 | W6, SC7; MB1 before 21:00; MB5 in the 21:00 pass; SC1 until 21:58; LP11 in the 22:00 pass; LP2 after it; SC2 recorded | 75 min (DECISIONS 12) |
| wf-leprithus | `Leprithus` | One | 22:05-09:45, not 02:00-03:00 | W6, SC7; LP3, LP5, LP6 recorded, LP7 | 4 min |

wf-moonbrook-day is dropped: the dawn card reads its rows right after the 10:00 change (MB1, MB2, LP4). wf-leprithus loses the
graveyard (LP1 goes to dawn, LP2 to dusk): the boss card is only the boss. Every M row of 9.2 and 10.3 keeps a card (10.12).

### 10.8 Card spec (for the Sonnet builder)

**Common Setup** (all three): `.god on`; `.event 150` and `.event 151` (the command's form: `.event info <id>` is refused; it
stands for `.event <id>` throughout this SHEET): SC7, the window's event active and the other not; W6, the `Driven by:` line,
judged on every world as exactly one driver (an owner with `hardcoded 1`: `<core>` before the move, the module's owner on a C++
world after it; or `window/schedule; hardcoded 0; schedule 5400053/0` for 150 and `5400050/0` for 151 on a rows world), the line
recorded. The server clock (`.server info`'s `Server Time:`, to the second) against the card's window: outside it the card is
cannot_judge, never red. Then the hop, `.gm off`, 2 s, the
reads, `.gm visible on` after them. The graveyard hop is `.go xyz -10975 1612 46` (premise: |dz| < 3 to the ground). Counts read
the five spawn spots of 9.1 (a `seen` within 6 yd of one of the five positions), not the entry alone (another 1109 wanders 98 yd
away, 6.11). His spot's hop is `.go xyz -10090.7 1558.1 41` (5 yd west of him, the Ghouls east of him; |dz| checked).

- **wf-moonbrook-dawn (Pali):** wait (`until` on the minute) for 09:58:30. LP1: five `seen 846 ` at the five spots. Window
  09:59:55-10:02:10: five `gone 846 ` (LP10) and five `seen 1109 ` (MB6); both passes' seconds after 10:00:00 recorded (SC2). At
  10:03: MB1, five 1109 at the five spots; MB2, `F seen 846 ` for 20 s. The hop to his spot: LP4, `F seen 572 ` and
  `F seen 846 ` for 15 s.
- **wf-moonbrook-dusk (Pali):** wait for 20:58:30. MB1 as the premise. Window 20:59:55-21:02:10: five `gone 1109 ` (MB5), the
  seconds recorded (SC2). 21:02:10-21:58:00: `F seen 1109 ` and `F seen 846 ` (SC1). Window 21:59:55-22:02:10: five `seen 846 `
  (LP11), the seconds recorded. 22:02:10-22:03:00: `F seen 1109 ` (LP2).
- **wf-leprithus (One):** `.god off` and `.modify hp 500000` (the poison must land); the hop to his spot. LP3: `seen 572 ` and two
  `seen 846 ` within 3 s of the hop (dead from an earlier kill this night: `.respawn` within 15 yd as the FALLBACK, recorded,
  LP8). He is hostile and comes; `{ melee = true }` hold, One does not swing for 25 s. LP5: `spell 4974 by 572` at least once in
  those 25 s. LP6: `aura+ 744` on One, recorded. Then `AttackTarget()` and the kill (the Ghouls after him). LP7: loot him; the
  bag count of 1314 plus 1387 is up by exactly 1.
- `depends` = `core:src/game/GameEventMgr.cpp`, `core:modules/mod-zone-westfall/`, `rows:<stamp of wf-rows-3>`, `trt:crates/trt/`.
- **Expected:** green today on every world (the core drives both modes; W6 recorded as `<core>`). After the move: green on the C++
  worlds and on the rows worlds with the same clauses; W6's text differs by mode by design.

### 10.9 Open checks (the lab, read-only)

- 6.15: on i1, i2, i3, w1 and w2: `SHOW TABLES LIKE 'game_event_schedule'` (update `20261123220000_world.sql` applied) and the
  core build's commit (9f351f570 or later); `.event info 150` prints a `Driven by:` line.
- 6.16: `SELECT * FROM conditions WHERE condition_entry BETWEEN 5400050 AND 5400053` and `SELECT * FROM game_event_schedule`:
  empty on every world (R2's ids free in the live databases, not only in the dumps).
- 6.17: `SELECT entry, hardcoded, disabled FROM game_event WHERE entry IN (150, 151)`: 1 / 0 on every world today (a past
  `.event disable` would have written `disabled` 1 and frozen the event on both modes).
- 6.11-6.14 of 9.9 stand; 6.14 (the lab's time zone) now sets only the cards' windows, not the parity (D16 is closed).

### 10.10 Old cards

Searched trt `Claude outputs/karty/test/*.toml` (430 flat cards) for Moonbrook, Leprithus, Goblet, Fleshripper, Rotten Ghoul, the
ids 180754 and 21267, the guids 28458 and 52594, and `.event start` / `stop` / `info` of 39, 150 and 151; and every `test-cases/**`
file on this branch except the Westfall, Fireworks-Show and Darkmoon-Faire SHEETs: **no hit**. The only Westfall flat card stays
`b212` (section 2). No retire candidate.

### 10.11 Module items (new)

14. (low, the module step) Each moved struct overrides `GetNextUpdateDelay` with the seconds to the next minute (`60 - now % 60`,
    as the schedule's pass, `GE2:915-918`); with the default day the hour's change waits for whatever other event asks for a pass
    (correction 4). DECISIONS 14.

### 10.12 Coverage and the gaps checklist (the three cards)

| Card | Rows |
|---|---|
| wf-moonbrook-dawn | W6, SC7, LP1, LP10, MB6, MB1, MB2, LP4, SC2 |
| wf-moonbrook-dusk | W6, SC7, MB1, MB5, SC1, LP11, LP2, SC2 |
| wf-leprithus | W6, SC7, LP3, LP5, LP7 (LP6 recorded) |

All 16 M rows of 9.2 and 10.3 are read.

| # | Question | Answer |
|---|---|---|
| 1 | can a check fall? | yes: a missing or wrong-hour spawn is red on any world; a module-off world with the core edit and without R2 keeps the graveyard frozen (red) |
| 2 | GM-only setup? | the hops, `.modify hp`, the `.respawn` FALLBACK; no `.event` command |
| 3 | reachable places? | the open graveyard and hills; one `.go xyz` per spot |
| 4 | which world? | W6 names the driver; the world's mode premise as every card |
| 5 | shortcuts? | none in the fight: 25 s of his own casts, then a played kill and loot |
| 6 | anchored? | on the passes (`gone` / `seen` in their windows), the seconds recorded |
| 7 | scaled? | no |
| 8 | what is not seen? | the poison's look (LP6 recorded) |
| 9 | console? | `forbid_err` from the Setup; 02:00-03:00 avoided |
| 10 | stale? | `depends` above |
| 11 | setup work? | one hop, nothing cleared (the Ghouls are the subject) |
| 12 | faction? | Alliance: One fights, Pali watches |

### 10.13 Counts of the second pass

Mechanic rows of the reopening: 29 (27 of 9.2, plus W6 M and SC8 E): **M 16, E 9, U 4**, all 16 M read by the three cards. D15-D21:
equal on both 5 (D15, D16, D18, D19, D20), accepted 1 (D17), release rule 1 (D21); none open. Module items: 1 new (14, low). Rows:
R2 = 4 conditions, 2 schedule rows and 1 UPDATE (ids 5400050-5400053), ships with the move. Core: nothing more (the hook and the
schedule are on fork/1181dev 9f351f570). Moved core lines: about 128, all needing the hook; content only: R2 (applied with the
move) and the three cards (buildable now). Open checks: 3 new (6.15-6.17). Old cards: none. Cards: 3 (wf-moonbrook-dawn,
wf-moonbrook-dusk, wf-leprithus).

## DECISIONS (for the reviewer; the default first)

1. The lead faction.
   - Default: **One** (Alliance, a Paladin) for both cards.
   - Alternative: Pali (the other Alliance Paladin lead), the same plan; no Horde lead can take the quests.
2. The raiders' gait (item 1, D14).
   - Default: the first C++ run of wf-tome records the gait and the timeline (7.1). If they walk, fix the module
     (`SetWalk(false)` on each summon, on `fix/wf-module`) and R1 runs them too; the cards judge only gait-free checks either way.
   - Alternative: keep the walk as the reference (A16): R1 walks them as well, D14 closes as equal, item 1 stays a note.
3. The wave lines on rows (WV8, WV9).
   - Default: R1 copies the C++ rule (a line when no living raider is left, the first wave not yet said), with whatever order
     the gait gives.
   - Alternative: one count per wave in both the module and R1 (item 2 fixed on both).
4. The 1652 accept's blink (H1, D10, item 7).
   - Default: R1 copies it (a start script of 1652 that blinks her home), so H1 holds on both modes.
   - Alternative: drop it from the module and leave it out of R1 (H1 and D10 deleted).
5. Her fight on rows (DA18, D6).
   - Default: R1 gives her no chase and Shoot only while the escort's map event runs; outside the escort she fights as plain
     EventAI (she rarely fights there; recorded in R1's header).
   - Alternative: the same fight at all times (the events without the map event condition).
6. The lost check's shape and the assist on rows (D8, D9).
   - Default: as the Loch Modan package: the failure condition on the starter alone, out of combat by condition 999; the assist
     of the starter's foe only. The group case (DA22) and the assist breadth (DA19) stay U rows. Superseded by 20261117040000: the
     lost check reads the group (condition 5400001) and the escort state assists; DA22 is read by wf-tome-group.
   - Alternative: a new core condition "every online group member of the starter dead or beyond N yd", shared with Loch Modan,
     Redridge and Swamp of Sorrows.
7. The way away in wf-tome-lost.
   - Default: One runs south on foot (played) to A (-11610.0, 1530.0); `.go xyz` to it as the FALLBACK, recorded.
   - Alternative: `.go xyz` at acc+1 (deterministic, GM).
8. Module defects 2-9.
   - Default: notes; R1 does not copy item 3 (it ends before the text, so a refused start leaves nothing set); the cards play
     solo and never meet the others.
   - Alternative: fix the module (items 2 and 3 change behaviour) and copy each fix to the rows in the same package.
9. Daylight saving on rows (D16, section 9).
   - Default: R2 writes the starts on a winter day and D16 stays open with a core request (a `game_event` flag "a daily window in
     local time", read where `CheckOneGameEvent` computes the window), filed with the other core requests; until it lands the
     dusk card carries an `expect_fail` naming D16 on rows worlds in summer only.
   - Alternative: accept D16 (the vultures an hour late half the year on rows) and drop the summer clauses.
10. The empty hour 21:00-21:59 (item 10, D20).
   - Default: keep it on both (A16: the C++ is the reference; SC1 reads it).
   - Alternative: close the gap in the module (Leprithus from 21:00) and in R2 the same day.
11. The core hook (9.6).
   - Default: `AddHardcodedEvent(WorldEvent*)` with the in-memory hardcoded flag and the unload part, landed once for both this
     move and the Darkmoon Faire's.
   - Alternative: leave both schedulers in core (no move, no R2: the core drives both modes, so parity holds today) and give the
     module only the cards; against the owner’s decision 3.
12. The dusk card's length (9.5).
   - Default: one card of about 70 min (it reads the empty hour whole).
   - Alternative: split into two 5-min cards at 21:00 and 22:00; SC1 then reads only the hour's ends.

13. The Moonbrook and Leprithus cards (10.7).
   - Default: three cards (wf-moonbrook-dawn, wf-moonbrook-dusk, wf-leprithus); the day card goes, its rows read right after the
     10:00 change by the dawn card; wf-leprithus is the boss alone.
   - Alternative: 9.5's four cards (the day card kept; the graveyard reads in wf-leprithus as well).
14. The moved structs' pass (module item 14, D17).
   - Default: each struct returns the seconds to the next minute, so the change comes at hh:00:01 as on rows (D17 equal to the
     second).
   - Alternative: a flat 60 s (the change within a minute of the hour; D17 stays accepted).

## Counts

42 mechanic rows: M 21, E 9, U 12. 20 of the 21 M are read by a card; W1 has none (a log read). Q3 (E) is read too.

| Class | Rows |
|---|---|
| M (21) | W1, W2, DA1, DA2, DA3, DA4, DA9, DA11, DA13, DA14, DA15, DA18, DA20, DA22, WV1, WV2, WV3, WV4, WV6, WV8, H1 |
| E (9) | DA8, DA16, DA23, WV7, Q1, Q2, Q3, Q4, H2 |
| U (12) | W3, DA5, DA6, DA7, DA10, DA12, DA17, DA19, DA21, WV5, WV9, WV10 |

D: 14:

| Class | Count | D |
|---|---|---|
| open | 1 | D8 |
| module wrong | 1 | D14 |
| rows wrong | 9 | D1, D2, D3, D4, D5, D6, D7, D9, D10 |
| accepted | 0 | |
| equal on both | 3 | D11, D12, D13 |

Module defects: 9 items: medium 1 (item 1), low 2 (items 2, 3), trivial 5 (items 4-8), doc 1 (item 9); plus one core note (not
counted). Rows defects: 1 (R1 high). Rows wip: **needed** (R1, one package `wf-rows`, ids 5400001-5400099, map event 5400020,
quest start scripts 1651 and 1652).

Old cards: one Westfall card, `b212`, a client road walk: keep, not this module's (section 2).

Open checks: 10 (6.1-6.10).

New cards: 2, both led by One (Alliance):

| Folder | Cards |
|---|---|
| `The-Tome-of-Valor` | wf-tome, wf-tome-lost |

**With the reopening of 2026-11-23 (section 9):** 69 mechanic rows: M 36, E 17, U 16 (the 42 above plus MB1-MB7, LP1-LP11,
SC1-SC7, W4, W5: M 15, E 8, U 4).

| Class | Rows added |
|---|---|
| M (15) | MB1, MB2, MB5, MB6, LP1, LP2, LP3, LP4, LP5, LP7, LP10, LP11, SC1, SC2, SC7 |
| E (8) | MB3, MB4, MB7, LP6, LP9, SC5, SC6, W4 |
| U (4) | LP8, SC3, SC4, W5 |

D: 20 (open 2: D8, D16; module wrong 1; rows wrong 9; accepted 2: D17, D18; equal on both 6: D11, D12, D13, D15, D19, D20).
Module defects: 13 items (medium 1, low 3, trivial 6, doc 3). Rows defects: 2 (R1 high; R2 medium, ships with the move, package
`wf-rows-3`, no new ids). Core hook: one (`GameEventMgr::AddHardcodedEvent`, 9.6). Open checks: 14 (6.1-6.14).

New cards of the reopening: 4, none starts an event (Moonbrook and Leprithus, led by One and Pali, Alliance):

| Folder | Cards |
|---|---|
| `Moonbrook-Graveyard` | wf-moonbrook-day (One), wf-moonbrook-dusk (Pali), wf-moonbrook-dawn (Pali) |
| `Leprithus` | wf-leprithus (One) |

**With the second pass of 2026-11-23 (section 10):** the reopening's rows 29 (M 16, E 9, U 4; W6 M and SC8 E added), all 16
M read. D15-D21: equal on both 5 (D15, D16, D18, D19, D20), accepted 1 (D17), release rule 1 (D21); D16 and D18 closed by the
schedule. Module defects: 14 items (item 14 low added). Rows defects: R2 rewritten as a schedule (ids 5400050-5400053, ships with
the move). Core: the hook and the schedule have landed (fork/1181dev 9f351f570); about 128 core lines move. Open checks: 17
(6.1-6.17). Old cards: none for Moonbrook or Leprithus.

New cards of the reopening, replacing the four above: 3, none starts an event (Alliance):

| Folder | Cards |
|---|---|
| `Moonbrook-Graveyard` | wf-moonbrook-dawn (Pali), wf-moonbrook-dusk (Pali) |
| `Leprithus` | wf-leprithus (One) |
