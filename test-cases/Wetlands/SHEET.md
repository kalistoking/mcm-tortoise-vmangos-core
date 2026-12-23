# Wetlands (map 0, zone 11): the audit sheet

Opus 5.5, 2026-11-14 (the coverage check of the zone module). Same structure as `test-cases/Loch-Modan/SHEET.md` and
`test-cases/Westfall/SHEET.md`; the escort model is Loch Modan's Miran and Westfall's Daphne (an `npc_escortAI` started at a
quest accept) with the escort lessons of `test-cases/Searing-Gorge/SHEET.md`. the owner’s rule of 2026-11-02: a zone is done
like a dungeon, by its module and not by the flat cards; measure the C++ first, then make the rows identical (rows that differ from
the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (DP4, FT6 ...) are cited in the quotes of the cards to be
generated; D-numbers are the parity differences of section 1.9.

It covers the whole module `modules/mod-zone-wetlands`: **three registered names** in one legacy file (`ws:524-543`), all for
"The Missing Diplomat" part 11 (quest 1249) in the Deepwater Tavern of Menethil Harbor:
- `npc_tapoke_slim_jahn` (Tapoke "Slim" Jahn 4962): an `npc_escortAI` (`ws:175-421`). At the accept of 1249 he stealths and walks
  out of the inn to the mailbox, where he turns neutral and attackable and runs for the town gate. Attacked, he calls a friend
  (Call Friends 16457 summons Slim's Friend 4971) and says 5827. Brought below 20 % (no blow can kill him while he flees) he gives
  up: the friend says 5828 and stops, Tapoke turns friendly to all and says 1743 and 1744, the player (with his group) has 1249
  complete, and Tapoke blinks back to his stool in the inn 3 s later, where Mikhail says 4169. If he reaches the gate, 1249 fails
  for the group and he vanishes for 5 minutes.
- `npc_slims_friend` (Slim's Friend 4971): the summoned guardian's fight (`ws:74-172`): Poison Proc on himself, Slowing Poison,
  Backstab, the owner's foe.
- `npc_mikhail` (Mikhail 4963): the accept hook that starts the escort (`ws:430-458`) and a gossip gate (`ws:460-519`) that, for a
  player who has 1248 done and has not taken 1249, shows the text 1713 ("Give me a couple minutes ...") instead of his quests
  while Tapoke is away or already fleeing.

With them, the base data those hooks lean on: the three templates and two spawns, the path `script_waypoint` 4962, the six texts,
the factions 11, 35, 123, 189, the spells, the quest chain 1248 -> 1249 -> 1250 -> 1264 and the escort base `ScriptedEscortAI.cpp`
(the 100 yd lost check, the fail, the path end, `ResetEscort`).

**Count:** 41 mechanic rows: M 21, E 7, U 13 (20 M read by a new card; W1 is a log read for the lab). **Cards: 2** new (`wl-`
prefix, none exist): wl-diplomat and wl-diplomat-escape. No old card covers the module. **Rows today** (fork/1181dev
**4df1e3a08**, the base world and every dated update): all three creatures have `ai_name` '' (Tapoke `AggressorAI`, Mikhail and
the friend `ReactorAI`), quest 1249 has no `StartScript`, and nothing names 4962, 4963, 4971 or 1249 in `creature_movement_template`,
`creature_ai_events`, any script table, `sql/d6` or `sql/wip_updates`. On a rows world the accept is silent, Tapoke stays on his
stool, and **quest 1249 can never be completed** (an event quest, `SpecialFlags` 2), so 1250 and 1264 and the rest of the
Missing Diplomat chain can never be taken. **A rows wip package is needed** (R1, section 8.2; free ids **1150001-1150099**, the
block given to Wetlands; map event 1150020; quest start script 1249). **D: 13** (rows wrong 8, open 1, module wrong 1, equal on
both 3). **Module defects: 7 items** (low 2, trivial 4, doc 1). **Rows defects: 1** (R1 high: 1249 has no rows). **Lead faction
(4.1):** both cards play **One**, the level 60 Human Paladin (Alliance, alone): the quests are Alliance only (`RequiredRaces` 589),
Mikhail and Tapoke are Stormwind-faction NPCs in an Alliance harbour, and the chain starts in Stormwind.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-wetlands/` on fork/1181dev **4df1e3a08** (the module's last commit **bfc12d0a1**), read by `git show`;
  read first at ad8d142a7, and nothing in the module, `src/game` or any SQL naming 4962, 4963, 4971, 1249 or 1150xxx changed from
  there to 4df1e3a08. This worktree is tc/wl-sheet off fork tc/cards-new-way. 545 + 22 lines of C++, the README and the conf:
  - `ws` = `src/wetlands.cpp` (545):
    - the header `ws:17-22` ("Quest support: 1249"); ContentData `ws:24-27` names `npc_mikhail` and `npc_tapoke_slim_jahn` only.
    - the enum `ws:40-71`: texts 5827 (`ws:43`), 5828 (`ws:44`), 1743 (`ws:45`), 1744 (`ws:46`), 4169 (`ws:47`); quest 1249
      (`ws:49`); `FACTION_FRIENDLY` 11 "taken from DB" (`ws:51`), `FACTION_FRIENDLY_TO_ALL` 35 (`ws:52`), `FACTION_NEUTRAL` 189
      (`ws:55`); spells Stealth 6634 (`ws:57`), Call Friends 16457 (`ws:58`), Pummel 12555 (`ws:59`), Slowing Poison 7992
      (`ws:61`), Poison Proc 3616 (`ws:62`), Backstab 15582 (`ws:63`); NPCs 4963, 4971, 4962 (`ws:65-67`); points 3 (mailbox) and 9
      (gate) (`ws:69-70`).
    - `struct npc_slims_friendAI : public ScriptedAI` `ws:74-167`: `Reset` `ws:82-87` (Slowing Poison timer 5-8.9 s, Backstab
      0.5 s, casts Poison Proc 3616 on himself); `AttackStart` `ws:89-93`; `AttackedBy` `ws:95-102` (only with charm info and in
      melee reach); `UpdateCombatAI` `ws:104-127` (Slowing Poison on the victim when its aura is absent, then every 8.4-15.3 s;
      Backstab, then every 2.1-5.6 s; melee); `UpdateAI` `ws:130-160` (a victim: fight; else with an owner in combat: attack the
      owner's attacker; else follow the owner). `GetAI` `ws:169-172`.
    - `struct npc_tapoke_slim_jahnAI : public npc_escortAI` `ws:175-421`:
      - the constructor `ws:190-204`: pathfinding off between points, a 750 ms delay before the first point, the respawn delay of
        the spawn kept (`m_respawnDelay`), `m_justCreated`.
      - `Reset` `ws:206-212` (beaten flag off, Pummel timer 1.4-2.7 s).
      - `JustDied` `ws:215-220` (the friend unsummoned, then the base: the fail; also called by the lost check).
      - `JustRespawned` `ws:222-236`: the base (faction back to the template's, `Reset`), the respawn delay restored, **faction
        11**, and Mikhail within 20 yd says 4169.
      - `WaypointReached` `ws:238-260`: point 3, the mailbox: `SetRun()`, faction 189; point 9, the gate: the escort's player
        `GroupEventFailHappens(1249)`, the friend unsummoned.
      - `Aggro` `ws:262-273`: nothing while a 4971 guardian exists; else cast 16457 on himself, and 5827 only while escorting and
        when the cast took.
      - `AttackedBy` `ws:275-281`.
      - `UpdateEscortAI` `ws:283-376`: the first update calls `JustRespawned` (`ws:285-289`); beaten (`ws:291-358`): phase 0 face
        the player (and the friend faces him), 2 s; phase 1 the friend unsummoned, beg emote, 1743, 4 s; phase 2 talk emote, 1744,
        6 s; phase 3 the escort's player `GroupEventHappens(1249, Tapoke)`, `Stop()`, `ForcedDespawn(1000)`, respawn delay 2 s;
        not beaten (`ws:359-375`): Pummel on the victim, then every 7.3-15 s, melee.
      - `JustStartedEscort` `ws:378-382`: cast 6634 on himself.
      - `DamageTaken` `ws:384-414`: only while escorting; a blow above his health, or health below 20 %: the damage set to 0,
        beaten; the friend: `CombatStop`, all auras off, threat cleared, unit flags SPAWNING | IMMUNE_TO_NPC, says 5828; the
        escort paused; Tapoke: faction 35, all auras off, threat cleared, `CombatStop`, walk.
      - `DespawnFriendIfExists` `ws:416-420`.
    - `QuestAccept_npc_mikhail` `ws:430-458`: for 1249, the closest living 4962 within 20 yd of Mikhail, else `return false`; its
      friend unsummoned; `Start(false, player, quest)` (walk); `return true` for every quest (`ws:457`).
    - `GossipHello_npc_mikhail` `ws:460-519`: with 1248 COMPLETE (in the log done, or rewarded) and 1249 NONE: no 4962 within
      20 yd -> gossip 1713 (`ws:472-478`); Tapoke escorting -> 1713 (`ws:485-489`); else his quest menu (`ws:490-495`); a 4962
      without the module's AI -> 1713 (`ws:497-501`). Any other player: his quest menu.
    - `AddSC_wetlands` `ws:524-543`.
  - `ldr` = `src/mod_zone_wetlands_loader.cpp` (22): `mod-zone-wetlands.Enable` (default true) `ldr:15`; the line "disabled by
    mod-zone-wetlands.Enable -- no script registered" `ldr:17`; "Wetlands's scripts registered from the module" `ldr:21`.
  - `conf` = `conf/mod-zone-wetlands.conf.dist` (`Enable = 1`); `readme` = `README.md` (`readme:14-15`: unloaded, "the core gives
    the creatures their `ai_name`").
- **Core** (fork/1181dev): `ScriptedEscortAI.cpp` `:168-178` (`JustDied`: the fail while escorting), `:180-195` (`JustRespawned`),
  `:214-243` (the lost rule, the group's online members), `:245-330` (`UpdateAI`: the points `:248-305`, the path end `:252-283`,
  the lost check every 5 s out of combat `:307-327`), `:332-349` (`ResetEscort`), `:468-527` (`Start`: refused in combat `:470`
  or while escorting `:476`; npc flags 0 `:513`), `:574` (`ReturnToCombatStartPosition`'s `fPosY` as Z, error branch only);
  `CreatureAISelector.cpp:37-80` (the script's AI first `:44-46`; a guardian with `ai_name` 'EventAI' gets `PetEventAI` `:63-65`);
  `Player.cpp:14932-15004` (`AddQuest`: the accept hook `:14993`, its value ignored, then the `StartScript` `:15001-15003`),
  `:14523` (`SendPreparedQuest`: one quest opens its details at once), `:15886` (`GetQuestStatus`), `:15952-15975`
  (`AreaExploredOrEventHappens`), `:15977-15992` (`GroupEventHappens`: members at reward distance), `:15994-16008`
  (`GroupEventFailHappens`: every incomplete member, any distance); `QuestHandler.cpp:109` (a questgiver hello runs the gossip
  hook), `:444-445` (after a reward the next quest in chain opens at once); `SpellEffects.cpp:2665` (`EffectSummonGuardian`: a
  `GUARDIAN_PET` with the caster's faction at the summon); `GameObject.cpp:1278-1284` (a GM is sent what a player is not);
  `Commands.cpp:4276` (`.quest status`: "Quest ID: N - [COMPLETE]").
- **Rows** (fork/1181dev):
  - `w0510` = `sql/database_updates/world/20260510092659_world.sql` (the full `creature_template`): `w0510:6085` 4962, `:6086`
    4963, `:6093` 4971.
  - `w0507` = `.../20260507165648_world.sql` (`quest_template`): `w0507:2158` 1248, `:2159` 1249, `:2160` 1250, `:2169` 1264.
  - `rel` = `.../20260507184157_world.sql`: `creature_involvedrelation` `rel:1629-1632` (4963 ends 1248, 1249, 1250; 4964 ends
    1264), `rel:230` (482 ends 1247); `creature_questrelation` `rel:6367` (482 gives 1248), `rel:7795` (4962 gives 1250),
    `rel:7796-7797` (4963 gives 1249 and 1264).
  - `cre` = `sql/base/tw_world_creature.sql:57`: Tapoke guid 10873, Mikhail guid 9432; no 4971 spawn.
  - `swp` = `sql/base/tw_world_script_waypoint.sql:44`: 4962 points 0-9, every wait 0.
  - `bt` = `sql/base/tw_world_broadcast_text.sql:49`: 1743, 1744, 4169, 4102, 5827, 5828; `nt` = `tw_world_npc_text.sql:54`:
    1713 -> broadcast 4102.
  - `cs` = `sql/base/tw_world_creature_spells.sql:127`: 49620 (Tapoke's list: Pummel 12555, first 5-10 s, then 7-19 s).
  - `st` = `sql/base/tw_world_spell_template.sql`: 16457 (`st:12724`), 6634 (`st:5646`), 12555 (`st:9817`), 7992 (`st:6671`),
    3616 (`st:2916`), 15582 (`st:11983`), 744 (`st:660`).
  - `fac` = `sql/base/tw_world_faction_template.sql:51`: 11, 12, 34, 35, 123, 189.

## 1. Inventory

### 1.1 Units, texts, quests (map 0)

| Entry | Name | Facts (`w0510`, `fac`) | Spawns (`cre`) | AI on C++ | AI on rows |
|---|---|---|---|---|---|
| 4962 | Tapoke "Slim" Jahn | level 34, 1407 hp, armor 1004, **faction 123** (Stormwind: our 2, friendly 2, hostile 4), npc flags 2 (gives 1250), walk 1, run 1, unit flags 512, spell list 49620, `ai_name` '', `flags_extra` 0, 'npc_tapoke_slim_jahn' | guid 10873 (-3808.82, -825.612, 10.3019, o 3.892), respawn 300 s, in the inn | `npc_tapoke_slim_jahnAI` (EscortAI) | `AggressorAI` (faction 123 is not neutral to all) |
| 4963 | Mikhail, Bartender | level 30, 1102 hp, faction 12 (Stormwind), npc flags 2 (no gossip flag), unit flags 4608, equipment 4963, `flags_extra` 524298 (PVP, SUMMON_GUARD, NO_AGGRO), `ai_name` '', 'npc_mikhail' | guid 9432 (-3822.89, -827.898, 10.2984, o 5.166), respawn 30 s, behind the bar, 14.3 yd from Tapoke | `ReactorAI` (the script has no `GetAI`: NO_AGGRO) | `ReactorAI` |
| 4971 | Slim's Friend | level 34, 2296 hp, faction 34 (Defias), npc flags 0, walk 1.1, rogue class, gold 22-109, equipment 4971, spell list 0, `ai_name` '', 'npc_slims_friend' | none: only Call Friends 16457 makes him | `npc_slims_friendAI` (a guardian is not "controlled", so the script AI is taken, `CreatureAISelector.cpp:44-46`) | never made today; a guardian of faction 189 with `ai_name` '' would get `ReactorAI` |
| texts | 5827, 5828, 1743, 1744 (Common, language 7), 4169 (language 0) (`bt`); gossip 1713 -> 4102 "Give me a couple minutes, $n. There was some excitement in here a moment ago ..." (`nt`, `bt`) | | | | |
| quests | 1247 / 1447 -> 1248 (Elling Trias 482 gives in Stormwind, Mikhail ends; "Speak to Mikhail") -> **1249** (Mikhail gives and ends; `QuestFlags` 2, `SpecialFlags` 2, level 33, min 28, races 589, prev 1248, next 1250) -> 1250 (Tapoke gives, Mikhail ends; "Speak to Mikhail") -> 1264 (Mikhail gives, Commander Samaul 4964 ends in Dustwallow) (`w0507`, `rel`) | | | | |

Factions (`fac`): 11 Stormwind (our 3, friendly 2, hostile 12: Horde players and monsters); 123 Stormwind (our 2, friendly 2,
hostile 4); 35 friendly to all; 189 (faction 7, every mask 0: neutral to all, attackable); 34 Defias (hostile to players by
reputation). The guardian takes Tapoke's faction at the summon (`SpellEffects.cpp:2665`), so 189 in the chase.

### 1.2 The way in and the way

Menethil Harbor is an Alliance town; Mikhail and Tapoke sit in the Deepwater Tavern. A player reaches Mikhail by the road; the
cards hop there with `.go creature 9432` (the Setup's shortest legal way). Tapoke's path (`swp`): from his stool 6.7 yd to point 0,
then points 0-2 through the inn door (3.2 and 3.0 yd), 6.2 yd to point 3 by the mailbox (-3795.98, -836.212, 10.08): about 19 yd at
walk (2.5 yd/s), so about 8.4 s after the accept with the 750 ms delay. From point 3 he runs (7 yd/s) east along the street:
point 4 (-3766.63, -838.984), 5 (-3730.4, -840.066), 6 (-3707.9, -851.156), 7 (-3685.95, -846.704), 8 (-3663.17, -837.297) and 9,
the gate (-3659.13, -839.593, 9.90): about 143 yd, about 20 s. Pathfinding is off between points (`ws:193`); the street is open
ground. Nothing hostile stands on the way: in the box x -3830 .. -3640, y -870 .. -805 there are only town NPCs (eight Menethil
Sentries 1434, shopkeepers, the two of the quest; `cre`), all friendly to One. The stand spot **S** for the fight is (-3792.0,
-836.5), 4 yd east of point 3 on his way.

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:21` / `ldr:17` | none (not loaded) or `ldr:17` (Enable 0); "Script not found" lines for the three names | the world log at start: a log read for the lab (6.10) | M | n/a | none |
| W2 | Tapoke's AI | class `npc_tapoke_slim_jahnAI` with the EscortAI lines (`CreatureAISelector.cpp:44-46`, `ScriptedEscortAI.cpp:550-555`) | `AggressorAI` today (`w0510:6085`, `ai_name` ''); `CreatureEventAI` after R1 | `.npc aiinfo` on Tapoke in every Setup, the reply waited for: the module class on i1 / i2 / w2, `AggressorAI` or `CreatureEventAI` on i3 / w1 (Mikhail's is `ReactorAI` on both and proves nothing) | M | n/a (the proof) | both |
| W3 | the module unloaded while running | a Tapoke already spawned keeps the C++ AI; the hooks go at once | the rows from the next accept and respawn | none: `module unload` is a console command | U | D12 | none |

### 1.4 Tapoke at rest, "TS"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TS1 | his faction at rest is 11, set at every respawn and at the AI's first update, not the template's 123 | `ws:229`, `ws:51`, `ws:285-289` | 123 (`w0510:6085`) | Setup and Home: `.npc info` "Faction:" recorded, not judged (module defect 1) | U | D9 | both (recorded) |
| TS2 | when he respawns, Mikhail (living, within 20 yd) says 4169 | `ws:232-235`, `bt` | none (R1) | wl-diplomat Home and wl-diplomat-escape Respawn: 4169 ("I'm glad the commotions died down ...", benilla, unverified) in the monster-say record in rs-1..rs+5 | M | D5 | both |
| TS3 | his respawn delay, set to 2 s by the beaten end, is restored to the spawn's 300 s at the respawn | `ws:199`, `ws:227`, `ws:345` | the base 300 s (R1: the blink must not change it) | wl-diplomat-escape Respawn: a forbid wire `seen 4962` in g..g+60 (after wl-diplomat's 2 s blink on the same world) | M | D5 | wl-diplomat-escape |
| TS4 | out of the escort, any aggro casts Call Friends (no 5827): a Horde player who attacks him meets the friend too | `ws:262-273` | `AggressorAI`: no friend (R1 copies the cast) | none: needs a Horde attacker; trt refuses a second Horde char beside One, and a Horde lead could not take 1249 | U | D10 | none |
| TS5 | out of the escort he can die (no damage clamp); back in 300 s with faction 11 and 4169 | `ws:386-387`, `ws:215-220`, `cre` | `AggressorAI`, the same death and respawn | none: reading | E | = | none |

### 1.5 Mikhail's gossip gate, "GG"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GG1 | 1248 done, 1249 not taken, Tapoke at home: his quest menu; with one quest the details of 1249 open at once | `ws:490-495`, `Player.cpp:14523` | the same (no gossip script: the plain quest menu) | Accept: Mikhail's dialog shows the details of 1249 (the quest-detail event, benilla, unverified); wl-diplomat-escape Respawn: the same, recorded | M | = | both |
| GG2 | the same player while Tapoke is away (dead, vanished, more than 20 yd off): gossip 1713 (4102), no quest | `ws:471-478`, `nt`, `bt` | the quest menu with 1249 (no gate on rows; D8) | Gate: after the fail and the abandon, Mikhail's dialog is a gossip window with no available quest (C++); per-world `expect_fail` on i3 / w1 naming D8 | M | D8 | wl-diplomat-escape |
| GG3 | the same while Tapoke escorts another player: 1713 | `ws:484-489` | the quest menu | none: a second Alliance player at the same time | U | D8 | none |
| GG4 | the gate also hides Mikhail's other quests from that player (the turn-in of 1248 while it is in the log done, the offer of 1264 is not affected: 1249 is then not NONE) | `ws:463-503` | not gated | none: the cards take 1248 rewarded; the text 4102 ("give me a couple minutes") says the wait is meant | U | D8 | none |
| GG5 | a 4962 without the module's AI: 1713 ("something weird") | `ws:497-501` | n/a (no gossip script) | none: only when a module world has a 4962 with another AI | E | = | none |
| GG6 | the next quest in chain opens at once after 1248 is turned in, with no gossip hello: the gate is passed by | `QuestHandler.cpp:444-445` (1248's `NextQuestInChain` 1249, `w0507:2158`) | the same | none: the cards take 1248 rewarded (module defect 2) | U | = | none |

### 1.6 The escort, "DP" (quest 1249)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DP1 | at the accept with Tapoke within 20 yd of Mikhail: his friend (if any) unsummoned, the escort starts walking, his npc flags go to 0 | `ws:435-453`, `ScriptedEscortAI.cpp:468-527`, `:513` | none: "npcFlags: 2." stays (R1) | Accept: `TargetByName('Tapoke')` at acc+1, `.npc info` "npcFlags: 0." | M | D1 | both |
| DP2 | the accept with no Tapoke within 20 yd, or with him in combat or escorting: the quest is in the log with no escort and no script can complete it | `ws:439-443`, `ScriptedEscortAI.cpp:470`, `:476`, `Player.cpp:14993` | the same today (nothing starts) | none: the gate hides 1249 then; only GG6 reaches it (module defect 2) | U | = | none |
| DP3 | at the start he casts Stealth 6634 on himself (about 8 s) | `ws:378-382`, `st:5646` | none (R1) | none judged: at acc+1 the target's buffs (`UnitBuff('target', i)`) recorded (lab point 7.1) | U | D1 | wl-diplomat (recorded) |
| DP4 | he walks points 0-3 (no waits), the first move 750 ms after the accept | `ws:196`, `swp`, `ScriptedEscortAI.cpp:248-305` | none: he stays on his stool (R1) | Walk: `.gps` on him every second in acc+3..acc+16: the first read within 3 yd of point 3 (-3795.98, -836.21), mark p3; the time from acc recorded | M | D2 | both |
| DP5 | point 3, the mailbox: he runs from here, faction 189 (attackable, neutral to all) | `ws:242-248` | none (R1) | Walk: `.npc info` at p3+1 "Faction: 189." | M | D2 | both |
| DP6 | he runs points 4-9 to the gate (about 20 s) | `swp`, `ws:193` | none (R1) | Run (escape): `.gps` on him every second in p3+10..p3+35: the first read within 3 yd of point 9 (-3659.13, -839.59), mark g | M | D6 | wl-diplomat-escape |
| DP7 | point 9, the gate: 1249 fails for every incomplete group member (any distance); the friend unsummoned | `ws:249-257`, `Player.cpp:15994-16008` | none (R1) | Run: the quest log's 1249 failed (isComplete -1) in g-2..g+5, mark f; `.quest status 1249` "[FAILED]" at f+1 | M | D6 | wl-diplomat-escape |
| DP8 | the path end: quest giver flag back, he vanishes and is back at his stool after the spawn's 300 s | `ScriptedEscortAI.cpp:252-283`, `cre` | none (R1) | Run: wire `gone 4962` in g..g+5; Respawn: wire `seen 4962` in g+280..g+340, mark rs; `.npc info` at rs+2 "npcFlags: 2." | M | D6 | wl-diplomat-escape |
| DP9 | the lost check: the escort's player dead or beyond 100 yd, every 5 s while Tapoke is out of combat: 1249 fails, `ResetEscort` puts him home and he vanishes, back after 300 s | `ScriptedEscortAI.cpp:307-349`, `ws:215-220` | none (R1, D7) | none: the gate fail (DP7) ends the same escort with the same vanish; the lost check is the core's, read by the Loch Modan and Westfall cards | U | D7 | none |
| DP10 | the group: the credit to members at reward distance, the gate fail to every incomplete member, the lost rule over the online members | `Player.cpp:15977-16008`, `ScriptedEscortAI.cpp:214-243` | R1 sketch (D7) | none: One plays alone | U | D7 | none |

### 1.7 The fight, "FT"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| FT1 | attacked, he casts Call Friends 16457: Slim's Friend 4971 appears beside him, a guardian with faction 189 | `ws:262-269`, `st:12724`, `SpellEffects.cpp:2665` | none: `AggressorAI` fights alone (R1) | Fight: wire `seen 4971` in f-1..f+3 | M | D3 | wl-diplomat |
| FT2 | with the cast taken and the escort on, he says 5827 | `ws:271-272`, `bt` | none (R1) | Fight: 5827 ("Oh, it's on now! ...", benilla, unverified) in the monster-say record in f-1..f+3 | M | D3 | wl-diplomat |
| FT3 | the friend attacks his owner's attacker | `ws:138-152` | none (R1: the friend's AI, a wip check) | Fight: a wire `attack start by 4971 on ` in f..f+5 | M | D3 | wl-diplomat |
| FT4 | their spells: Tapoke Pummel 12555 (1.4-2.7 s, then 7.3-15 s); the friend Poison Proc 3616 on himself, Slowing Poison 7992, Backstab 15582 | `ws:82-127`, `ws:361-374` | Tapoke's list 49620 (Pummel 5-10 s, then 7-19 s, `cs`); no friend | none judged: the combat-log lines of each spell counted and recorded (One is in god mode) | U | D10 | wl-diplomat (recorded) |
| FT5 | below 20 % or at a lethal blow while escorting: the blow set to 0, he stays alive, faction 35, auras, threat and combat cleared, walk; the escort paused | `ws:384-414` | none: `AggressorAI` dies (R1: invincibility at 20 %) | Beaten: `.npc info` at b+1 "Faction: 35." and the health line above 0. Round 1 (w2-20261114-180101): the zeroed blow is taken as absorbed and `DealDamage` puts him back in combat after the module's `CombatStop` (`Unit.cpp` DealDamage, the `!damage` branch), so on C++ he does not regenerate between the surrender and the blink (no `hp+ 4962` from 18:02:34.5 to 18:02:49.1); rows (i3-20261114-190911) regenerate him to full in 5.5 s | M | D4 | wl-diplomat |
| FT6 | the friend stops fighting (combat stop, auras off, SPAWNING and IMMUNE_TO_NPC) and says 5828 | `ws:395-403` | none (R1) | Fight: 5828 ("Whoa! This is way more than ...", benilla, unverified) in the monster-say record in f..f+60; mark b at the surrender: 5828 or the client's first tick that finds Tapoke alive and no longer attackable (faction 35), so a world without 5828 still ends the fight at the surrender | M | D4 | wl-diplomat |
| FT7 | 2 s: the friend goes, beg emote and 1743; 4 s later talk emote and 1744; 6 s later the escort's player (and his group at reward distance) has 1249 complete | `ws:297-337` | none: **nothing completes 1249** (R1) | Beaten: 1743 in b+1..b+4, mark t1; wire `gone 4971` from b to 4 s after 1743 (round 1, w2-20261114-180101: the unsummon at 2 s reaches the client 2 s after 1743, 18:02:36.5 / 18:02:38.5); 1744 in t1+3..t1+6, mark t2. Home: the quest log's 1249 complete in t2+4..t2+9, mark h; `.quest status 1249` "[COMPLETE] - Rewarded: No" at h+1 | M | D4, D5 | wl-diplomat |
| FT8 | then `Stop()`, he vanishes in 1 s and is back on his stool 2 s later with the quest giver flag | `ws:340-345`, `ScriptedEscortAI.cpp:180-195` | none (R1) | Beaten: his health, sampled by the client, jumps to full in one update h-1..h+8 (the respawn; regeneration gives at most a third per tick). Round 1 (w2-20261114-180101) showed One's client keeps the object over the 2 s blink: no `gone 4962` / `seen 4962`, only the run home cut by the despawn (18:02:47.651 `move 4962 stop at`) and `hp+ 4962 1407/1407 (+1167)` at 18:02:49.100. Home: at rs+2 `.gps` on him within 3 yd of his spawn (-3808.82, -825.61) and `.npc info` "npcFlags: 2." | M | D5 | wl-diplomat |
| FT9 | phase 0: he and the friend face the player | `ws:297-314` | none (R1) | none: no client call reads an NPC's facing reliably | U | D4 | none |
| FT10 | a second aggro while the friend lives calls no second friend | `ws:265-266` | R1 the same (a condition on a living 4971) | none: one fight per escort | E | = | none |
| FT11 | a first blow that is already the beaten one: `Aggro` after `DamageTaken` calls the friend with faction 35 and says 5827 after the surrender; 5828 never comes | `ws:262-273`, `ws:384-414` (the code's own comment `ws:300-301`) | n/a | none judged: the order of 5827 / 5828 / 1743 recorded (module defect 3) | U | D4 | wl-diplomat (recorded) |

### 1.8 The quests, "Q", and the hook's value, "H"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | the chain 1247 / 1447 -> 1248 -> 1249 -> 1250 -> 1264; Alliance races 589 | `w0507`, `rel` | the same | none judged: the Setups take 1247 and 1248 by `quests_rewarded` | E | = | none |
| Q2 | 1249 is an event quest (`SpecialFlags` 2): only a script completes it; party accept (`QuestFlags` 2) | `w0507:2159` | the same | none: base data; FT7 and DP7 show the script | E | = | none |
| Q3 | Mikhail ends 1249 | `rel:1630` | the same (but 1249 never completes today, D5) | Turn-in: One turns 1249 in at Mikhail; `.quest status 1249` "[COMPLETE] - Rewarded: Yes" at r+2 | M | D5 | wl-diplomat |
| Q4 | Tapoke gives 1250 once 1249 is rewarded (1249's `NextQuestId`), Mikhail ends it | `rel:7795`, `rel:1631`, `w0507:2159-2160` | the same (unreachable today, D5) | Chain: One takes 1250 at Tapoke and turns it in at Mikhail; `.quest status 1250` "[COMPLETE] - Rewarded: Yes" | M | D5 | wl-diplomat |
| Q5 | Mikhail offers 1264 after 1250 | `rel:7797`, `w0507:2169` | the same | none judged: his dialog recorded after the 1250 turn-in | E | = | wl-diplomat (recorded) |
| H1 | the accept hook returns true for every quest | `ws:457`, `Player.cpp:14993` | n/a | none: the core ignores the value (module defect 5) | E | = | none |

### 1.9 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the accept of 1249 | npc flags 0, Stealth, the escort starts | nothing | **rows wrong** (R1) | DP1 (DP3 recorded) |
| D2 | the walk out and the turn at the mailbox | points 0-3 walking, run and faction 189 at point 3 | he stays on his stool | **rows wrong** (R1) | DP4, DP5 |
| D3 | the ambush | Call Friends, 5827, the friend's fight | `AggressorAI` alone | **rows wrong** (R1) | FT1, FT2, FT3 |
| D4 | the surrender | no death, faction 35, 5828, 1743, 1744, the emotes | he dies at 0 hp | **rows wrong** (R1) | FT5, FT6, FT7 |
| D5 | the end | 1249 complete for the group, the blink home, 4169, the delay restored | nothing: 1249, and with it 1250, 1264 and the rest of the chain, can never be done | **rows wrong** (R1) | FT7, FT8, TS2, TS3, Q3, Q4 |
| D6 | the escape | the run to the gate, 1249 failed, the path end and the 300 s vanish | nothing | **rows wrong** (R1) | DP6, DP7, DP8 |
| D7 | the lost check | every 5 s out of combat, the group's online members; fail and `ResetEscort` | nothing; R1 a failure condition on the starter alone | **rows wrong** (R1; its group shape as Westfall's D8, DECISIONS 5) | none (DP9, DP10 U) |
| D8 | Mikhail's gossip gate | 1713 and no quest while Tapoke is away or escorting | his plain quest menu | **open**: no row offers a quest under a condition on another creature (a wip check, DECISIONS 3) | GG2 (GG3, GG4 U) |
| D9 | Tapoke's faction at rest | 11 (`ws:229`) | 123 (the template) | **module wrong** (module defect 1; DECISIONS 2) | TS1 (recorded) |
| D10 | his fight out of the escort, and his Pummel timers | Call Friends on any aggro; Pummel 1.4-2.7 s, then 7.3-15 s | `AggressorAI` with list 49620 (5-10 s, then 7-19 s); no friend | **rows wrong** (R1 items 4 and 7) | none (TS4 U, FT4 recorded) |
| D11 | the rows on a C++ world | the module's AI and hooks | R1's rows inert or ended at once (1.10) | **equal on both** by design | 1.10 |
| D12 | the module unloaded at run time | a Tapoke already spawned keeps the C++ AI | the rows from the next accept / respawn | **equal on both** by design | W3 |
| D13 | Mikhail's AI | `ReactorAI` (the script registers hooks only) | `ReactorAI` | **equal on both** | W2 |

### 1.10 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `creature_template.ai_name` of 4962 and 4971 ('' today, 'EventAI' after R1) | no | the script's `GetAI` comes first for both (`CreatureAISelector.cpp:44-46`; a guardian is not controlled); `.npc aiinfo` prints the class |
| R1's `creature_ai_events` for 4962 and 4971 | no | no `CreatureEventAI` is made for them while the module is loaded |
| R1's `quest_template.StartScript` 1249 and its `quest_start_scripts` 1249 | **yes, unless gated** | the accept runs the C++ hook and then the `StartScript` (`Player.cpp:14993-15003`); R1's first step ends the script on the shared 230121 ("the C++ runs", SCRIPT_LOADED on the giver Mikhail, whose `npc_mikhail` is in the same module), as the Loch Modan and Westfall packages |
| R1's `creature_movement_template` 4962 | no | read only by START_WAYPOINTS from R1's start script; the C++ walks `script_waypoint` |
| R1's change of `creature_spells` 49620 (the Pummel timers) | no | the C++ `UpdateEscortAI` casts Pummel itself and never runs the spell list (`ws:283-376` replaces the base update) |
| R1's `creature_spells` 49710 for the friend | no | `npc_slims_friendAI` casts by its own timers |

Verdict: nothing doubles once R1 carries the gates.

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (492 flat cards) and every `test-cases/**` card on fork/tc/cards-new-way for
Wetlands, Menethil, Tapoke, Slim, Mikhail, Missing Diplomat and the ids 4962, 4963, 4971, 1248-1250, 1264, 10873, 9432, 1713,
1743, 1744, 4169, 5827, 5828.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| `test-cases/Dragonmaw-Retreat/_dungeon/dr-reload/card.toml` (X2) | the Dragonmaw Retreat Front Exit 5344 lands One in the Wetlands (-3813.1, -3587.6, -48.1) | **keep**, not this module's | another module's areatrigger; it names no creature, quest or script of mod-zone-wetlands and lands 2.7 km south of Menethil |

The flat-card hits are other things: coordinates (-4963.19 in Ironforge in `b216`, -1250.6 in the `b292` family). No green card
of another zone names Tapoke, Mikhail, the friend or their quests. Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (7): TS5 (reading), GG5 (a module world with a foreign AI), FT10 (one fight per escort), Q1, Q2 (base data), Q5 (recorded),
  H1 (the core ignores the value).
- **U** (13):
  - W3: `module unload` is a console command.
  - TS1: the faction at rest is a module defect (D9): recorded, not judged.
  - TS4: a Horde attacker would be needed; a Horde lead cannot take 1249 and trt refuses a second Horde char.
  - GG3: a second Alliance player escorting at the same time.
  - GG4: the cards take 1248 rewarded; the hidden turn-in of a held 1248 is the gate's intent (the text 4102).
  - GG6: the auto-offer after the 1248 turn-in; the Setup gives 1248 rewarded (module defect 2 is proven from the code).
  - DP2: reached only through GG6.
  - DP3: Stealth: no judged read of an NPC's aura; the buffs recorded (7.1).
  - DP9: the lost check; DP7 / DP8 end the same escort the same way, and the core check is read by the Loch Modan and Westfall
    cards. A third card would cost another 300 s vanish.
  - DP10: One plays alone.
  - FT4: the spells counted and recorded (One is in god mode; the cadence is the difference, not judged).
  - FT9: facing.
  - FT11: needs a first blow above 1407 hp; recorded if it happens.
- **M without a card** (1): W1, a log read for the lab (6.10).

## 4. Party

- **One alone** (`party = ["One"]`, `group = false`, no `companion`): the level 60 Human Paladin, Alliance (4.1).
- `.god on` in each Setup (god mode is on in every card): the friend's poisons and Tapoke's Pummel cannot end the run.
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature 9432`, `.npc aiinfo`, `.npc info`, `.quest status`,
  `.gps`, and the named FALLBACKs (`.aoedamage` to start the fight, `.damage` to end it, `.go creature 9432` for a failed walk
  back). The accepts, the walks, the attack, the chase, the turn-ins and the abandon are a player's, GM off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac`) | For One (Alliance) | For a Horde lead |
|---|---|---|---|---|
| Mikhail 4963 | giver and ender of 1249, ender of 1248 and 1250, giver of 1264 | 12 (Stormwind) | friendly; the quests (`RequiredRaces` 589) | hostile city NPC; no quest at all |
| Tapoke 4962 | the escort, the giver of 1250 | 11 on C++ (TS1) / 123 on rows; 189 in the chase; 35 beaten | friendly at rest; neutral and attackable in the chase | hostile at rest (both 11 and 123 have the Horde mask) |
| Slim's Friend 4971 | the ambush | 189 (Tapoke's at the summon) | neutral, attacks One as his owner's foe | the same |
| Menethil Sentries 1434 | town guards on the street | Stormwind | friendly | hostile: a Horde lead is attacked |

Lead faction: **One** (Alliance) for both cards. The quests are Alliance only, Mikhail and Tapoke are Stormwind NPCs in an
Alliance town, and the chain starts at Elling Trias in Stormwind; a Horde lead could take none of the quests and would be attacked
by the sentries. Pali would do the same as One; One is the default Alliance lead.

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| wl-diplomat | `The-Missing-Diplomat` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Walk; Fight; Beaten; Home; Turn-in; Chain | W2, GG1, DP1, DP4, DP5, FT1, FT2, FT3, FT5, FT6, FT7, FT8, TS2, Q3, Q4 | about 3 min |
| wl-diplomat-escape | `The-Missing-Diplomat` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Walk; Run; Gate; Respawn | W2, GG1, GG2, DP1, DP4, DP5, DP6, DP7, DP8, TS2, TS3 | about 7 min |

One card per subject for both modes: no `-cpp` twin. How each card tells the modes apart: W2 in Setup, `.npc aiinfo` with Tapoke
selected, the class asserted as a premise and recorded against the run's world. The checks the rows do not meet today carry a
per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is green); GG2 carries one naming D8 (open,
not lifted by R1). No check reads a module defect of 8.2: those are recorded (TS1, FT11), not expect-failed.

Expected:
- wl-diplomat: green on C++. **Red on rows** today at Accept (DP1: "npcFlags: 2.") and Walk (DP4: no read near point 3),
  expect-failed on i3 / w1 by R1; GG1 green on both; DP5, Fight, Beaten, Home, Turn-in and Chain "nelze posoudit" by their premise
  (no p3; no f; no b; 1249 not complete). Green after R1.
- wl-diplomat-escape: green on C++. **Red on rows** today at Accept (DP1) and Walk (DP4), expect-failed by R1; Run, Gate and
  Respawn "nelze posoudit" by their premise (no p3, no g). After R1: green but GG2, expect-failed by D8 until it is decided.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 0 is per world, so the runs share
nothing. **Within one world:** both cards use Tapoke, so they run one after the other: **wl-diplomat first** (it ends with him
blinked home in 2 s and the delay restored), then wl-diplomat-escape (it ends with him back after his 300 s vanish; its TS3 forbid
can fall only when the 2 s blink ran before it on that world). A rerun of either needs Tapoke on his stool: after the escape card
that is its own last step. **No cut into sub-cards:** the escort cannot start at a later point; the escape is cut out into its own
card because it ends in a 300 s vanish.

### 5.1 Card spec

Build them with a generator `test-cases/Wetlands/wl_cards.py` that copies the helpers of `test-cases/Westfall/wf_cards.py` (itself
from `test-cases/Loch-Modan/lm_cards.py`) as they stand (the `.npc aiinfo` read waited for, `trtwatch` for the monster-say record,
the quest accept `trtaccept`, the quest log read, the walk legs, the marks, the clock `until`s, the abandon of the cleanup) and the
`gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait), and the
attack loop of `test-cases/Searing-Gorge/sg_cards.py` (repeat `AttackTarget()` until a combat-log blow names the target).

Each card's `[card]`:
- `dungeon = "Wetlands"`, `family = "wl"`, `suites = ["Wetlands"]`, `covers = ["modules/mod-zone-wetlands/"]`;
- `depends` = `core:modules/mod-zone-wetlands/`, the rows update `rows:<stamp of wl-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`;
- `[setup]`: `quests_rewarded = [1247, 1248]`, `quests_absent = [1249, 1250, 1264]`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on
  i3 / w1; D8 on GG2) and the lead faction line (`Lead faction: One (Alliance): the quests are Alliance only, Mikhail and Tapoke
  are Stormwind NPCs in Menethil`);
- `trash = "none"` with the reason: Menethil is a friendly town (only town NPCs within 100 yd of the path, 1.2), and every unit
  that fights One (Tapoke in the chase, his friend) is a subject.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature 9432` (Mikhail), wait 8 s;
  `TargetByName('Tapoke')` (a frame late, then re-read); premises: alive, within 15 yd and |dz| < 3, not in combat; `.npc info`
  "npcFlags: 2." (premise), "Faction:" recorded (TS1); `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, then **2 s before any
  `seen` / `gone` check** (a GM is sent units a player is not, `GameObject.cpp:1278-1284`, and they leave the client only at the
  next visibility pass). A forbid wire `seen 4971` over the Setup (no friend before the fight) with a `gps_probe` before its end.
- **Server-side quest premises by `.quest status <id>`** with One selected (`TargetUnit('player')`): "Quest ID: N - [COMPLETE]",
  "[INCOMPLETE]" or "[FAILED]" (`Commands.cpp:4276`); never `.quest complete` as a premise (it leaves the counters at 0). The quest
  log read is the player's view beside it.
- **benilla is the client**: the dialog, gossip and monster-say texts it shows are assumptions until a first run records them;
  every quote of a text says "benilla, unverified" until then (7.6).
- **A chat forbid needs a chat line in its window**: every step with a chat forbid ends with `gps_probe` before its last mark, so
  a silent window is read as silence and not as a dead log. Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce**: 5827, 5828, 1743, 1744 and 4169 never come on a rows world today, so
  their steps use clock windows from the act's mark (FALLBACK windows, widened from the first C++ run) and the later steps fall to
  "nelze posoudit" by their premise.
- **A fight step holds melee**: `{ melee = true }` before every long wait in Fight (Loch Modan review F1).
- **Keep the escort's path clear**: in wl-diplomat-escape One never attacks and never stands in his way; an escort whose points
  run only out of combat stalls while anything fights it.
- **The attack is a player's**: `TargetByName('Tapoke')` then `AttackTarget()`, repeated every 0.5 s until a combat-log blow of
  One's names him (a swing from beyond melee is refused, "swing refused: range"; one `AttackTarget` alone is unreliable). The
  FALLBACK `.aoedamage 50 10` (it hits the player's valid targets only) is named and its count recorded.
- **Played where a player can**: the accepts and the turn-ins by the dialogs, the walks by trt walk legs (run mode), the chase on
  foot, the abandon from the quest log.
- **Every window hangs on a mark set by the act and ends inside its step.**
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors).

Per card (played by One, 4.1):
- **wl-diplomat** (Mikhail 9432, Tapoke 10873, the friend 4971). Lead faction: One (Alliance), because the quests are Alliance only
  and Mikhail and Tapoke are Stormwind NPCs in Menethil.
  - Setup: as the rules. `forbid_err` from Setup.
  - Accept: `trtwatch()` armed; One opens Mikhail's dialog (4 yd; click guid 9432). Check: the quest-detail event of 1249 (GG1;
    the one-quest auto-open of `Player.cpp:14523`). One accepts 1249 (`trtaccept`), mark acc; `.quest status 1249` "[INCOMPLETE]"
    (premise). At acc+1 `TargetByName('Tapoke')`: `.npc info` "npcFlags: 0." (DP1, the premise of every later step); the target's
    buffs recorded (DP3); `.npc aiinfo` recorded (the EscortAI state).
  - Walk: at acc+1 One walks (run mode) the legs (-3804.2, -830.5), (-3802.2, -836.1) to S (-3792.0, -836.5), Tapoke selected
    again on arrival. Checks: `.gps` on him every second in acc+3..acc+16: the first read within 3 yd of point 3 (-3795.98,
    -836.21), mark p3 (DP4); `.npc info` at p3+1 "Faction: 189." (DP5).
  - Fight (premise: p3 set): from p3+1 the attack loop of the rules, mark f at One's first blow on him (or at the FALLBACK
    `.aoedamage 50 10` if no blow by p3+6, recorded); `{ melee = true }`; One keeps Tapoke as the target (never the friend).
    Checks: wire `seen 4971` in f-1..f+3 (FT1); 5827 in the monster-say record in f-1..f+3 (FT2); a wire `attack start by 4971 on `
    in f..f+5 (FT3); 5828 in the monster-say record in f..f+60, mark b (FT6); the combat-log lines of Pummel, Slowing Poison,
    Backstab and Poison counted (FT4, recorded); the order of 5827 / 5828 / 1743 recorded (FT11). FALLBACK: no surrender (5828 or
    the faction) by f+60 ->
    `.damage 1300` with Tapoke selected (his clamp makes it the surrender), named and recorded. `gps_probe` before the step's end.
  - Beaten (premise: b set): at b One stops attacking (`StopAttack()`, `ClearTarget()`, then `TargetByName('Tapoke')`). Checks:
    `.npc info` at b+1 "Faction: 35." and the health line above 0 (FT5); 1743 in b+1..b+4, mark t1 (FT7); wire `gone 4971` in
    b+1..b+4 (FT7); 1744 in t1+3..t1+6, mark t2 (FT7). A forbid on any death line of Tapoke in the combat log over the step.
    `gps_probe` before the step's end.
  - Home (premise: t2 set): at t2 One walks back (run mode) the legs (-3802.2, -836.1), (-3804.2, -830.5) to 4 yd of Mikhail
    (FALLBACK `.go creature 9432`, recorded), so he hears Mikhail's say. Checks: the quest log's 1249 complete in t2+4..t2+9, mark h
    (FT7); `.quest status 1249` "[COMPLETE] - Rewarded: No" at h+1 (FT7); his health's jump to full in h-1..h+8 (FT8, read in
    Beaten: the client keeps the object over the 2 s blink, no gone or seen), mark rs; 4169 in the monster-say record in rs-1..rs+5 (TS2); at rs+2 `TargetByName('Tapoke')`: `.gps` within 3 yd of his
    spawn (-3808.82, -825.61) and `.npc info` "npcFlags: 2." (FT8), "Faction:" recorded (TS1). `gps_probe` before the step's end.
  - Turn-in (premise: 1249 complete): One opens Mikhail's dialog and turns 1249 in, mark r. Check: `.quest status 1249`
    "[COMPLETE] - Rewarded: Yes" at r+2 (Q3).
  - Chain (premise: 1249 rewarded): One walks to 4 yd of Tapoke, opens his dialog and accepts 1250 (`trtaccept`); walks back to
    Mikhail and turns 1250 in, mark c. Checks: `.quest status 1250` "[COMPLETE] - Rewarded: Yes" at c+2 (Q4); Mikhail's dialog
    then recorded (Q5: 1264 offered, benilla text unverified). Cleanup (not judged): none (the next Setup resets the quests).
- **wl-diplomat-escape** (Mikhail 9432, Tapoke 10873). Lead faction: One (Alliance), the same reason.
  - Setup: as wl-diplomat's.
  - Accept: as wl-diplomat's (GG1, DP1, mark acc).
  - Walk: as wl-diplomat's (DP4, DP5, mark p3), One standing at S, **no attack**.
  - Run (premise: p3 set): from p3+1 One follows on foot (trt walk legs, run mode) the points 4, 5, 6, 7 to point 8 (-3663.2,
    -837.3), staying behind him and never attacking. Checks: `.gps` on him every second in p3+10..p3+35: the first read within 3 yd
    of point 9 (-3659.13, -839.59), mark g (DP6); the quest log's 1249 failed (isComplete -1) in g-2..g+5, mark f; `.quest status
    1249` "[FAILED]" at f+1 (DP7); wire `gone 4962` in g..g+5 (DP8). Forbid 5827, 5828 and 1743 in the monster-say record for the
    step (no fight) and a forbid wire `seen 4971`; `gps_probe` before the step's end.
  - Gate (premise: f set): One walks back (run mode, the points in reverse and the inn door; FALLBACK `.go creature 9432`,
    recorded) to 4 yd of Mikhail, abandons 1249 from the quest log, mark ab; the quest log has no 1249 (premise). One opens
    Mikhail's dialog, mark gd. Check: a gossip window with no available quest (C++, GG2: 1713 / 4102 "Give me a couple minutes
    ...", benilla, unverified); per-world `expect_fail` on i3 / w1 naming D8 (the rows open the details of 1249). One closes the
    dialog.
  - Respawn: One stays by Mikhail. Checks: a forbid wire `seen 4962` in g..g+60 with a `gps_probe` before g+60 (TS3); wire `seen
    4962` in g+280..g+340, mark rs (DP8; a clock window, no `wait_for`); 4169 in the monster-say record in rs-1..rs+5 (TS2); at rs+2
    `TargetByName('Tapoke')`: `.npc info` "npcFlags: 2." (DP8), "Faction:" recorded (TS1); Mikhail's dialog opens the details of
    1249 again (GG1, recorded). Cleanup (not judged): none.

## 6. Open checks (the lab, read-only)

Ten points (nine SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2, 3, 4 and 5 decide whether a world can run the cards.

1. The templates as each world has them (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_min`, `faction`, `npc_flags`, `unit_flags`, `speed_walk`, `speed_run`, `equipment_id`, `spell_list_id`, `ai_name`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (4962, 4963, 4971);
   ```
   Expected: as `w0510`: 4962 faction 123, `npc_flags` 2, walk 1, run 1, spell list 49620, `ai_name` '', `flags_extra` 0,
   'npc_tapoke_slim_jahn'; 4963 faction 12, `flags_extra` 524298, 'npc_mikhail'; 4971 faction 34, 2296 hp, spell list 0,
   'npc_slims_friend'.
2. The spawns (1.2, FT8, DP8):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (4962, 4963, 4971);
   SELECT * FROM `creature_addon` WHERE `guid` IN (10873, 9432);
   SELECT COUNT(*) FROM `creature_movement` WHERE `id` IN (10873, 9432);
   ```
   Expected: as `cre:57`: 10873 at (-3808.82, -825.612, 10.3019), respawn 300; 9432 at (-3822.89, -827.898, 10.2984), respawn
   30; no 4971 spawn; no addon; 0.
3. The C++ path (DP4-DP8):
   ```sql
   SELECT `pointid`, `location_x`, `location_y`, `location_z`, `waittime` FROM `script_waypoint` WHERE `entry` = 4962 ORDER BY `pointid`;
   SELECT * FROM `script_escort_data` WHERE `creature_id` = 4962;
   ```
   Expected: the ten points of `swp` (0-9), every wait 0; no escort data row.
4. The quests and their givers (Q1-Q5, GG1):
   ```sql
   SELECT `entry`, `Title`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `QuestFlags`, `SpecialFlags`, `PrevQuestId`, `NextQuestId`, `NextQuestInChain`, `LimitTime`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (1247, 1248, 1249, 1250, 1264);
   SELECT `id`, `quest` FROM `creature_questrelation` WHERE `quest` IN (1248, 1249, 1250, 1264);
   SELECT `id`, `quest` FROM `creature_involvedrelation` WHERE `quest` IN (1248, 1249, 1250, 1264);
   ```
   Expected: as `w0507` (1248 next in chain 1249; 1249 flags 2, special 2, races 589, prev 1248, next 1250, limit 0, start script
   0); the givers and enders of `rel`.
5. Nothing else moves or scripts them, and R1's range is free (D1-D10, 1.10):
   ```sql
   SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` IN (4962, 4971);
   SELECT `id`, `creature_id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` IN (4962, 4963, 4971);
   SELECT `id`, `command` FROM `quest_start_scripts` WHERE `id` IN (1248, 1249, 1250);
   SELECT `id`, `command` FROM `quest_end_scripts` WHERE `id` IN (1248, 1249, 1250);
   SELECT COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 1150001 AND 1150099;
   SELECT COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 1150001 AND 1150099;
   SELECT COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 1150001 AND 1150099;
   SELECT COUNT(*) FROM `creature_ai_scripts` WHERE `id` BETWEEN 1150001 AND 1150099;
   SELECT `entry` FROM `creature_spells` WHERE `entry` IN (49620, 49710);
   SELECT `condition_entry`, `type`, `value1`, `value2`, `flags` FROM `conditions` WHERE `condition_entry` IN (230121, 230126, 230130, 999);
   ```
   Expected: 0; none; none; none; 0, 0, 0, 0 (the R1 range free; King Gordok's 1150101 and up sit just above it); 49620 only;
   230121 = (62, flags 3), 230126, 230130 where a shared package is applied (R1 reuses them), 999 = the source not in combat.
6. The texts (FT2, FT6, FT7, TS2, GG2):
   ```sql
   SELECT `entry`, `male_text`, `chat_type`, `language_id` FROM `broadcast_text` WHERE `entry` IN (1743, 1744, 4102, 4169, 5827, 5828);
   SELECT `ID`, `BroadcastTextID0` FROM `npc_text` WHERE `ID` = 1713;
   ```
   Expected: as `bt:49`: says; 1743, 1744, 5827, 5828 language 7, 4169 and 4102 language 0; 1713 -> 4102.
7. The spells (DP3, FT1, FT4):
   ```sql
   SELECT `entry`, `name`, `effect1`, `effectApplyAuraName1`, `effectMiscValue1`, `durationIndex`, `rangeIndex`, `castingTimeIndex` FROM `spell_template` WHERE `entry` IN (6634, 16457, 12555, 7992, 3616, 15582, 744);
   ```
   Expected: as `st`: 6634 stealth aura, duration index 31; 16457 effect 42 (summon guardian) of 4971, duration index 21; 12555
   melee; 7992 two auras, cast time index 4; 3616 proc trigger 744; 15582 weapon damage.
8. The factions (DP5, FT5, TS1, 4.1):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask`, `enemy_faction1`, `friend_faction1` FROM `faction_template` WHERE `id` IN (11, 12, 34, 35, 123, 189);
   ```
   Expected: as `fac`: 11 hostile mask 12; 123 hostile mask 4; 35 friendly mask 1; 189 every mask 0.
9. Anything else on the way (1.2, 7.4):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `wander_distance`, `movement_type` FROM `creature` WHERE `map` = 0 AND `position_x` BETWEEN -3830 AND -3640 AND `position_y` BETWEEN -870 AND -805;
   ```
   Expected: town NPCs only (Menethil Sentries 1434 x8, 1217, 1239, 1441, 1448, 1450, 1451, 1456, 1457, 1459, 1461, 1462, 1464,
   1476, 1479, 2086, 2097, 2911, 3182, 4710, 4779, 5082, 10046, 15760 x2, 50676), none hostile to One. A hostile in the box would
   be One's interference or the escort's stall.
10. Config and log (W1): in each world's last startup log the module line (`ldr:21` on a C++ world; `ldr:17` or none on a rows
   world) and any line naming the scripts or the path: `grep -n -E "mod-zone-wetlands|npc_tapoke_slim_jahn|npc_mikhail|npc_slims_friend|script_waypoint" Server.log DBErrors.log`.

## 7. Notes for the first runs, lab questions

1. **Stealth:** whether One (level 60) sees and can select Tapoke while Stealth 6634 is on (acc..acc+8); the wire `gone 4962` /
   `seen 4962` it may cause; the buffs read at acc+1. If One cannot select him, the DP1 read moves to p3+1 (with DP5).
2. The walk: the time from acc to p3 (by reading about 8.4 s), and whether One reaches S before him.
3. The attack: whether the first `AttackTarget` from S lands before he runs past, how many swings to his 20 % (One's swing against
   1407 hp; FT11 if one blow is above it), the length of the fight, whether the FALLBACKs ran.
4. The street: any `attack start by <entry> on ` that is not 4962's or 4971's (the sentries 1434 and the neutral 189 pair), and
   whether the chase on foot keeps One within 100 yd (it should: both run at 7 yd/s).
5. The timings of the end: b -> 1743 (2 s), -> 1744 (6 s), -> the credit (12 s), -> `gone 4962` (13 s), -> `seen 4962` (15 s or
   later by the map's respawn pass), -> 4169; and, in the escape card, g -> `gone 4962` and g -> `seen 4962` (300 s or later).
   Narrow the windows from these runs.
6. The texts as One hears them: 5827, 5828, 1743, 1744 (Common), 4169, and the gossip 1713 / 4102 in benilla's gossip window
   (the event and whether the available-quest count reads 0); the quest-detail event of 1249. Set the quotes and drop "unverified".
7. `.npc aiinfo`'s class strings per world (namespace `mod_zone_wetlands`, MSVC `struct ` prefix) and the EscortAI lines
   ("State=0x...") before, during and after the escort: set the expects from the first runs.
8. `.quest status 1249` after the abandon (the reply for a quest not in the log), for the Gate premise.
9. Whether Mikhail's say (4169) reaches One at 4 yd of the bar while Tapoke respawns 14 yd away (it should; the say range is
   about 25 yd).
10. The core under the world: whether the world's core has `ScriptedEscortAI.cpp:343` with the respawn Z (fork/1181dev since
   04b0c6e94) or X as Z (the tree of tc/cards-new-way); only the lost check (DP9, no card) reaches it.

## 8. Coverage check (Opus, 2026-11-14)

Independent inventory of the module (3 names, 2 AIs and 2 hooks, 545 + 22 lines of C++, the README and the conf) against the
world rows on fork/1181dev 4df1e3a08 and the escort base.

### 8.1 Every row to its card

Read by a card: W2, GG1, DP1, DP4, DP5, TS2 (both); FT1, FT2, FT3, FT5, FT6, FT7, FT8, Q3, Q4 (wl-diplomat); GG2, DP6, DP7, DP8,
TS3 (wl-diplomat-escape).

No card: M: W1 (log read, 6.10); E: TS5, GG5, FT10, Q1, Q2, Q5 (recorded), H1; U: W3, TS1 (recorded), TS4, GG3, GG4, GG6, DP2,
DP3 (recorded), DP9, DP10, FT4 (recorded), FT9, FT11 (recorded).

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/wl-module`), and none changes what a card judges; each is a
gameplay note or a clean-up that needs a decision before any change (A16: the C++ is the reference until proven wrong).

1. **Low.** `ws:229` with `ws:51`: `JustRespawned` sets faction 11 "to restore" it, after the base has already restored the
   template's (`ScriptedEscortAI.cpp:190-191`); the template is 123 today, so Tapoke at rest is 11 on C++ and 123 on rows (D9).
   Both are Stormwind and friendly to the Alliance, but 11 is hostile to monsters (hostile mask 12) and 123 is not. The comment
   says it restores, so the C++ is wrong by its own words. Fix: drop the line (the base restores the template's faction), or read
   the template's.
2. **Low.** `ws:439-443`, `ws:453`, `ScriptedEscortAI.cpp:470-479`: an accept with no Tapoke within 20 yd, or with him in combat
   or already escorting, gives the player 1249 with no escort; `return false` changes nothing (`Player.cpp:14993`), and no script
   can complete the event quest: he must abandon it. The gossip gate hides 1249 in those cases, but the next-quest-in-chain offer
   after the 1248 turn-in (`QuestHandler.cpp:444-445`) skips the gossip hook. Fix: in the hook, when the escort did not start,
   fail the quest at once (`FailQuest(1249)`) so the log says so, and give the 1713 text.
3. **Trivial.** `ws:262-273`, `ws:384-414` (the code's own comment `ws:300-301`): a first blow that is already the surrender calls
   `Aggro` after `DamageTaken`: the friend appears with faction 35 after the surrender, 5827 is said after it, and 5828 never comes.
   The friend is unsummoned 2 s later. Fix: in `Aggro`, return when beaten.
4. **Trivial.** `ws:285-289`: the AI's first update calls `JustRespawned`, so Mikhail says 4169 at every server start and grid
   load with no brawl before it, and the "restored" respawn delay is the one read in the constructor. Fix: call only the faction
   and delay parts on creation, the text only on a real respawn.
5. **Trivial.** `ws:457`: the hook returns true for every quest; the core ignores the value (`Player.cpp:14993`), but
   `ScriptMgr` then skips a `CreatureScript` hook on the same creature. `ws:340-345`: the beaten end stops the escort without
   clearing the player's escorting guid (only the dynamic respawn rate reads it). No effect today. Fix: return true only for 1249;
   clear the guid.
6. **Trivial.** `ws:265` (`slimsFriend` never used), `ws:231` and `ws:437` ("about 16 yards": 14.3 yd by `cre`), `ws:63` (the
   Backstab id left as a question), `ws:412` (`SetRun(false)` on a creature about to vanish). Fix: tidy.
7. **Doc.** `readme:14-15`: "the core gives the creatures their `ai_name`". All three have `ai_name` '' (`AggressorAI` and
   `ReactorAI`) and nothing else scripts 1249, so an unloaded module leaves 1249 (an event quest) impossible and the chain stops
   there. ContentData `ws:24-27` omits `npc_slims_friend`. Fix: say so, add the name, and name R1 once it exists.

A core note (not counted, not this module's; noted, not planned around): `ScriptedEscortAI.cpp:343`, `ResetEscort`'s teleport home.
On fork/1181dev it reads `NearTeleportTo(fRetX, fRetY, fRetZ, o)` since 04b0c6e94; the tree of tc/cards-new-way (and any world
built from an older core) still reads `NearTeleportTo(fRetX, fRetY, fRetX, o)`, X as Z. Tapoke reaches it only through the lost
check (DP9), and he vanishes right after the teleport and respawns at his spawn, so a player sees nothing; a world log may show the
odd height. `ScriptedEscortAI.cpp:574` (`fPosY` as Z) is the other known one, already in the Loch Modan sheet.

Rows defects: **1**, in one rows wip package `wl-rows` (none exists on fork/1181dev, in `sql/d6` or in `sql/wip_updates`). The ids:
**1150001-1150099**, the block given to Wetlands. Checked: no id from 1150001 to 1150099 in `sql/`, `modules/` or `src/` on
fork/1181dev (the nearest in use are King Gordok's `creature_ai_events` / scripts 1150101-1150106, 1150110-1150115, 1150160,
1150201-1150219, 1150291-1150293, all above it, in the base and the Dire Maul files); in `test-cases/` only the Dire Maul cards and
sheet name 1150110-1150160 (the same Gordok rows); no `test-cases/*/SHEET.md` claims the block, and the other zone blocks (Loch
Modan 3800001-, Ashenvale 3310001-, Winterspring 6180001-, Arathi 4500001-, Teldrassil 3568001-, Thunder Bluff 3057001-,
Undercity 1018101-1018199, Western Plaguelands 2800001-, Westfall 5400001-, Searing Gorge 5100001-, Ironforge 5200001-, Durotar
1400001-, Moonwhisper 6300001-) are all elsewhere; every id stays at or below 16777215 (`generic_scripts.id` /
`condition_entry` are mediumint). The quest start script **1249** is the quest's number (no `quest_start_scripts` or
`quest_end_scripts` 1249 exists in the base or any update; `quest_template.StartScript` of 1249 is 0). The friend's spell list
**49710** (the entry-times-ten habit of 49620) is free in `creature_spells` (49710 appears only as other tables' guids). Inside the
block: the map event **1150020** (the escort), its failure script **1150021**, conditions 1150002-1150009, generic scripts
1150010-1150019 and 1150022-1150029, `creature_ai_events` / `creature_ai_scripts` 1150030-1150049. One dated update in
`sql/database_updates/world/` (the next free stamp at build time), a copy in `sql/d6/wetlands_as_rows.sql`
and its restore file; each id deleted before it is inserted, each statement guarded by `WHERE EXISTS (... entry 4962 AND
script_name = 'npc_tapoke_slim_jahn')`, the template and quest updates by `ai_name = ''` / `StartScript = 0`, the shared conditions
by `INSERT IGNORE`. Described here in prose; the SQL is the wip step's. The models are `sql/d6/loch_modan_as_rows.sql` and the
Westfall package (an escort started by a quest accept, its summons and their lines).

- **R1 (high): 1249 has no rows** (D1-D7, D10; D8 per its decision; D9 per DECISIONS 2). The package:
  1. Tapoke 4962 and the friend 4971 get `ai_name` 'EventAI' (inert on a C++ world, 1.10; the friend as a guardian gets
     `PetEventAI`, `CreatureAISelector.cpp:63-65`).
  2. Quest 1249 gets `StartScript` 1249. Its `quest_start_scripts` 1249 (source Mikhail, target the player): first, end the
     script on the shared 230121 ("the C++ runs", Mikhail's `npc_mikhail` loaded); find the living 4962 within 20 yd of Mikhail and
     end if there is none (DP2, as the C++: the quest stays with no escort), if he is in combat, or while 1150020 runs (condition
     1150002 = MAP_EVENT_ACTIVE 36 1150020); then on Tapoke: REMOVE_GUARDIANS 56 of 4971 (`ws:449`); remove the quest giver flag
     (MODIFY_FLAGS 4, DP1); cast 6634 on himself (DP3); INVINCIBILITY 52 at 20 % of his health (FT5: no blow kills him while he
     escorts, a wip check of the percent form); START_MAP_EVENT 61 1150020 (no time limit) with the failure condition 1150004 =
     "the starter is dead or beyond 100 yd while Tapoke is out of combat" (230126 with 999, condition 1150003, the same shape as
     Westfall's 5400004) and the failure script 1150021; walk (SET_RUN 25 0); START_WAYPOINTS 60 on his own
     `creature_movement_template`, the first move after 750 ms (DP4; a wip check of the delay field).
  3. `creature_movement_template` 4962: points 0-9 of `swp` copied as points 1-10, every wait 0, no pathfinding between them if the
     row form allows (`ws:193`; a wip check).
  4. The points' and the fight's events (EventAI, under condition 1150002 unless said; the inform key is the point less one in the
     template's numbering, a wip check): point 3 (the mailbox): SET_RUN 1, SET_FACTION 22 189 (DP5); point 9 (the gate): generic
     script 1150012: FAIL_QUEST 70 for 1249 with the group (`GroupEventFailHappens`, DP7), REMOVE_GUARDIANS of 4971,
     END_MAP_EVENT 62 1150020 (failure), the quest giver flag back, and he despawns with the spawn's 300 s respawn (DP8, the
     C++ path end). AGGRO (with no condition, as `ws:262-273` runs on every aggro, D10): when no living 4971 is his guardian
     (FT10), cast 16457 on himself; then, under 1150002 only, text 5827 (FT2).
  5. The surrender: an EventAI HEALTH below 20 % on 4962 under 1150002 (the invincibility of item 2 holds him at 20 %), generic
     script 1150013: on the friend (buddy 4971 within 30 yd): COMBAT_STOP 73, REMOVE_AURA all, MODIFY_FLAGS unit flags SPAWNING |
     IMMUNE_TO_NPC, text 5828 (FT6); on Tapoke: SET_FACTION 35, REMOVE_AURA all, COMBAT_STOP, SET_RUN 0, the points paused (a wip
     check: the waypoint movement held while the map event's data slot says "beaten"); after 2 s: REMOVE_GUARDIANS of 4971, EMOTE
     beg, text 1743; after 6 s: EMOTE talk, text 1744; after 12 s generic script 1150014: QUEST_EXPLORED 7 for 1249 with the group
     (`datalong3` 1, `GroupEventHappens`, FT7), END_MAP_EVENT 62 1150020 (success), then he despawns in 1 s and is back on his
     stool 2 s later without changing the spawn's 300 s (FT8, TS3; RESPAWN_CREATURE 71 after the despawn, as the Westfall rows'
     blink).
  6. Mikhail's 4169 (TS2): an EventAI SPAWNED on 4962 (no condition): a script on the living 4963 within 20 yd, text 4169. Like the
     C++ it also speaks at a server start and grid load (module defect 4, copied as the reference).
  7. Tapoke's Pummel (D10): `creature_spells` 49620 set to the C++ timers (first 1.4-2.7 s, then 7.3-15 s; inert on C++, 1.10).
  8. The friend 4971: `spell_list_id` 49710, a new `creature_spells` 49710: Slowing Poison 7992 on the victim with the aura
     absent (first 5-8.9 s, then 8.4-15.3 s), Backstab 15582 (first 0.5 s, then 2.1-5.6 s); an EventAI SPAWNED: cast 3616 on
     himself; following the owner and fighting the owner's foe are the guardian's own (a wip check: does `PetEventAI` follow and
     assist, FT3).
  9. The failure script 1150021 (the lost check, DP9): FAIL_QUEST 70 for 1249 with the group, REMOVE_GUARDIANS of 4971, the
     quest giver flag back, and he is put at his spawn and despawns with the spawn's 300 s respawn (the C++ `ResetEscort` with no
     instant respawn).
  10. Faction 11 at rest per DECISIONS 2: by default not copied (the template's 123 stays; the module is fixed instead).
  11. Wip checks: the inform key; the invincibility percent; the point pause during the surrender; the 750 ms first delay; on i1,
     that the accept of 1249 never starts 1150020 and Tapoke's aggro does not cast 16457 twice.
  - Not copied: the gossip gate (D8, DECISIONS 3); the group-wide "all lost" rule (D7, DECISIONS 5); items 3, 5 and 6 (no
    behaviour). Item 2 per DECISIONS 4.
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for Tapoke; wl-diplomat turns green and wl-diplomat-escape
  green but GG2 with the same windows; their R1 `expect_fail`s are lifted.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | GG1 on no quest detail; DP1 on "npcFlags: 2." (rows today); DP4 on no read near point 3 (rows: he stays); DP5 on a faction other than 189; FT1 on no friend; FT2 on no 5827; FT3 on no friend's attack; FT6 on no 5828; FT5 on another faction or a dead Tapoke; FT7 on no 1743 / 1744 / credit, or the friend still there; FT8 on no blink or a spot off his spawn; TS2 on no 4169; Q3, Q4 on no reward; DP6 on no read at the gate; DP7 on 1249 not failed; DP8 on no vanish, or "npcFlags: 0." after the respawn; GG2 on the quest offered while he is away; TS3 on a 2 s respawn |
| 2. GM-set vs played | (the character: 4.1) played: the accepts, the walks, the attack, the chase, the turn-ins, the abandon; GM-set: the hop, god mode, the reads, the quest premises by `quests_rewarded`, the named FALLBACKs (`.aoedamage 50 10` to start, `.damage 1300` to end, `.go creature 9432` back) |
| 3. places a player cannot reach | none: the inn, its door, the street and the gate are open ground of a town |
| 4. which world | `.npc aiinfo` class of Tapoke (W2) in each card's Setup |
| 5. shortcut kills | none: nobody dies; the surrender comes from One's swings (the `.damage` FALLBACK only past f+60, named) |
| 6. anchored windows | `acc`, `p3`, `f`, `b`, `t1`, `t2`, `h`, `rs`, `r`, `c`, `g`, `ab`, `gd`, each set by the act and inside its step; FALLBACK clock windows only where a mode may stay silent (no `wait_for`) |
| 7. scaled | none (the full path, the full surrender and the full 300 s vanish are played) |
| 8. what the card does not see | the E and U rows (section 3); stealth, facing and emotes (recorded or none); the spell cadences (recorded); module defects 1-7 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("Script not found" on a rows world is the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-wetlands/`, `rows:<stamp of wl-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop to Mikhail (`.go creature 9432`), the same-level premise on Tapoke (within 15 yd, abs(dz) < 3), `.god on`, the W2 reads; the quests by `quests_rewarded` and the NPCs' own dialogs; no clear (nothing hostile in town) |
| 12. the lead's faction | One (Alliance): the quests are Alliance only, Mikhail and Tapoke Stormwind NPCs in an Alliance town (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead faction.
   - Default: **One** (Alliance) for both cards.
   - Alternative: Pali (the other Alliance lead), the same plan; no Horde lead can take the quests.
2. Tapoke's faction at rest (TS1, D9, module defect 1).
   - Default: the C++ is wrong by its own comment: fix the module on `fix/wl-module` (drop `ws:229`), R1 keeps the template's 123,
     D9 closes as equal; the cards record the faction either way.
   - Alternative: keep 11 as the reference (A16): R1 sets faction 11 at Tapoke's spawn and respawn (an EventAI SPAWNED SET_FACTION
     11), item 1 stays a note.
3. The gossip gate on rows (GG2, D8).
   - Default: a wip check whether this core can offer a quest under a condition on another creature (a quest-offer condition, or a
     gossip menu with conditions on a questgiver whose `npc_flags` lack the gossip bit); if none, D8 stays open as a core task
     ("a condition on a quest's offer"), R1 does not copy the gate, and GG2 keeps its per-world `expect_fail` on i3 / w1.
   - Alternative: drop the gate from the module (its 1713 text shows it is meant; not advised) and delete GG2 and D8.
4. The accept without an escort (DP2, module defect 2).
   - Default: a note; R1 copies the C++ (the start script ends and the quest stays); the cards take 1248 rewarded and never meet it.
   - Alternative: fix both: the module fails 1249 at once and shows 1713 when the escort did not start; R1's start script does
     the same (FAIL_QUEST 70 in its end branches).
5. The lost check's shape on rows (D7).
   - Default: as the Loch Modan and Westfall packages: the failure condition on the starter alone, out of combat by condition
     999. The group case (DP10) stays a U row.
   - Alternative: a new core condition "every online group member of the starter dead or beyond N yd", shared with Loch Modan,
     Westfall, Redridge and Swamp of Sorrows.
6. The 300 s wait in wl-diplomat-escape.
   - Default: played: One waits by Mikhail for the respawn (DP8 and TS2 judged on it; the card's timeout about 480 s).
   - Alternative: a `.respawn` FALLBACK at g+60 (named; the card shrinks to about 2 min, DP8's 300 s is then not read).
7. The fight's start.
   - Default: the swing loop from S, the `.aoedamage 50 10` FALLBACK past p3+6.
   - Alternative: a Paladin's ranged opener (Judgement with a seal) if the lab char has it (7.3).
8. Module defects 3-7.
   - Default: notes; the cards play solo and never meet them (FT11 recorded if it happens).
   - Alternative: fix the module (item 3 changes the lines' order in an edge case) and copy each fix to the rows in the same
     package.

## Counts

41 mechanic rows: M 21, E 7, U 13. 20 of the 21 M are read by a card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (21) | W1, W2, TS2, TS3, GG1, GG2, DP1, DP4, DP5, DP6, DP7, DP8, FT1, FT2, FT3, FT5, FT6, FT7, FT8, Q3, Q4 |
| E (7) | TS5, GG5, FT10, Q1, Q2, Q5, H1 |
| U (13) | W3, TS1, TS4, GG3, GG4, GG6, DP2, DP3, DP9, DP10, FT4, FT9, FT11 |

D: 13:

| Class | Count | D |
|---|---|---|
| open | 1 | D8 |
| module wrong | 1 | D9 |
| rows wrong | 8 | D1, D2, D3, D4, D5, D6, D7, D10 |
| accepted | 0 | |
| equal on both | 3 | D11, D12, D13 |

Module defects: 7 items: low 2 (items 1, 2), trivial 4 (items 3-6), doc 1 (item 7); plus one core note (not counted). Rows
defects: 1 (R1 high). Rows wip: **needed** (R1, one package `wl-rows`, ids 1150001-1150099, map event 1150020, quest start script
1249, spell list 49710).

Old cards: none of this module; one Wetlands mention, `dr-reload` (Dragonmaw Retreat's exit): keep, not this module's (section 2).

Open checks: 10 (6.1-6.10).

New cards: 2, both led by One (Alliance): wl-diplomat (the surrender and the chain) and wl-diplomat-escape (the gate fail, the
gossip gate and the 300 s vanish).
