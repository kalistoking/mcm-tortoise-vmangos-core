# Stranglethorn Vale (map 0, zone 33): the audit sheet

Opus 5.5, 2026-11-14 (the coverage check of the zone module). Same structure as `test-cases/Westfall/SHEET.md`,
`test-cases/Wetlands/SHEET.md` and `test-cases/Loch-Modan/SHEET.md`; the escort model is Searing Gorge's and Westfall's (an
`npc_escortAI` started by a quest hook) and their reviews (`test-cases/*/REVIEW-cards.md`). the owner’s rules: a zone is done
like a dungeon, by its module and not by the flat cards (2026-11-02); the rows must be the same as the C++ (2026-11-14): R1
plans the rows to equal the module exactly, and whatever the rows cannot say is an open item with its class (rows-only fix /
core needed / cannot be done), its cheapest fix and, if core is needed, the smallest generic script command or condition. No
divergence is planned as accepted; the D table has no "accepted" class. Row ids (Y1, T2, H14 ...) are cited in the quotes of the
cards to be generated; D-numbers are the parity differences of section 1.9.

It covers the whole module `modules/mod-zone-stranglethorn-vale`: **seven registered names** and one dead class
(`sv:657-703`):
- `mob_yenniku` (Yenniku 2530, the Darkspear hostage): the Soul Gem's spell 3607 cast by a player with quest 592 incomplete
  makes him friendly to the Horde (faction 83) and stops his fight for 60 s, then he turns back to faction 28 (`sv:38-100`).
- `go_transpolyporter` (the two Transpolyporter pads 142172 in Booty Bay and 142176 by Gnomeregan): the trap fires its teleport
  only for a player who carries the Goblin Transponder 9173 (`sv:144-162`).
- `npc_molthor` (Molthor 14875, Yojamba Isle): the reward of 8183 "The Heart of Hakkar" starts an `npc_escortAI` run of
  `script_waypoint` 14875 to the shore; at point 7 he kneels, says 10474 and summons the Heart of Hakkar 15069; 20 s later he
  shouts the zone yell 10537 and five Heart of Hakkar Spell Emitters 180391 (three on Yojamba Isle, two in Booty Bay) cast Spirit
  of Zandalar 24425 on the friendly players around them; 5 s later he runs home, vanishes and reappears (`sv:164-301`).
- `npc_heart_of_hakkar` (15069): the rift and banning casts, the Heart object 180402, four Servants of the Hand 15080 with their
  circles and ritual visual; at 13 s the explosion (it summons Pat's Hellfire Guy 15073) and the implode, then it despawns 2 s
  later (`sv:303-400`).
- `npc_servant_of_the_hand` (15080): a summoned servant loses its gossip flag and casts its spawn-out 24221 at 25.5 or 26.5 s
  (`sv:402-454`).
- `npc_pats_hellfire_guy` (15073): casts 24207 on itself 2 s after it is made (`sv:456-497`).
- `npc_witch_doctor_unbagwa` (Witch Doctor Unbagwa 1449): the reward of 349 "Stranglethorn Fever" starts three waves of
  gorillas at a spot 43.6 yd off (3; 4 and Konda 1516; 5 and Mokk the Savage 1514), each 10 s after the last foe of the previous
  died; Mokk drops the Heart of Mokk 2797 that quest 348 needs (`sv:499-655`).
- Dead: `mob_assistant_kryll` (`sv:102-142`), a timed talker whose registration is commented out (`sv:665-670`) and whose name no
  DB row carries.

With them, the base data the hooks lean on: the templates and spawns, `script_waypoint` 14875, the texts, the spells, the
gameobjects, the quest chains 591 -> 592 -> 593, 348 -> 349, 8181 -> 8182 and the item start of 8183, the factions 28, 35, 41, 83,
113 and 1574, and the escort base `ScriptedEscortAI.cpp` (the 100 yd lost check, the end of the line, the assist).

**Count:** 58 mechanic rows: M 33, E 10, U 15 (32 M read by a new card; W1 is a log read for the lab). **Cards: 4** new (`sv-`
prefix, none exist): sv-yenniku, sv-transpolyporter, sv-heart-of-hakkar, sv-stranglethorn-fever. No old card covers the module.
**Rows today** (fork/1181dev **b3a0eb938**, the base world and every dated update): only Yenniku has rows (`r150`, equal to the
C++ but for one evade detail, D1). Nothing else of the module has a row: 1449, 14875, 15069, 15073 and 15080 have `ai_name` '' and
no `creature_ai_events`; quests 349 and 8183 have no `CompleteScript` and no `quest_end_scripts`; there is no
`creature_movement_template` 14875; the pads have no item gate. On a rows world: **quest 348 can never be completed** (Mokk the
Savage has no static spawn; only Unbagwa's third wave makes him, and the Heart of Mokk is his loot); the 8183 reward is silent
(no run, no Heart, no Spirit of Zandalar); and both pads teleport anyone, GMs included, who steps within 2 yd. **A rows wip
package is needed** (R1, section 8.2; free ids **4900001-4900099**, the block reserved for Stranglethorn Vale; quest end scripts
349 and 8183 under the quest ids). **D: 18** (rows wrong 10, open 2, module wrong 1, equal on both 5). **Module defects: 11
items** (low 5, trivial 5, doc 1). **Rows defects: 4** (high 1, medium 1, low 1, trivial 1). **Lead faction (4.1):** Orko for the
Horde content (Yenniku's quests 592 / 593 and the pads, whose item comes from the Horde quest 2843), One for the neutral content
(8183 and 348 / 349 have `RequiredRaces` 0, Molthor, Unbagwa and Fin are neutral).

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-stranglethorn-vale/` on fork/1181dev **b3a0eb938** (the module's last commit **bfc12d0a1**,
  2026-11-10), read by `git show`. This worktree is tc/sl-sheet off fork tc/cards-new-way 0e166bb34. `src/game` last changed in
  016b1e47a. 705 + 22 lines of C++, the README and the conf:
  - `sv` = `src/stranglethorn_vale.cpp` (705):
    - the header `sv:17-26`: "Quest support: 592" and `mob_yenniku` only (item 9).
    - `mob_yennikuAI` `sv:38-100`: the constructor `bReset = false`, `Reset` (`sv:49-53`: the timer 0, emote state NONE);
      `SpellHit` `sv:56-71`: a player caster, `!bReset`, his 592 INCOMPLETE and spell 3607 -> emote state STUN (64), `CombatStop`,
      `DeleteThreatList`, faction 83, `bReset` true, the timer 60000; `Aggro` empty; `UpdateAI` `sv:73-99`: at the timer's end
      `EnterEvadeMode`, `bReset` false, faction 28; then the melee swing.
    - `mob_assistant_kryll` `sv:102-142`: texts 66152 / 66153 / 66154 at random every 15-40 min, the first at 360 s.
    - `go_transpolyporterAI` `sv:144-162`: `OnUse` (`sv:148-160`) returns false (the use goes on) for a player with 9173,
      true (blocked) for everyone else.
    - `npc_molthorAI : npc_escortAI` `sv:164-301`: the enum (Heart 15069, emitter 180391, quest 8183, texts 10473 / 10474 /
      10537); the Heart's spot (-11818.55, 1344.40, 7.93); the emitters' spots (-11818.55, 1344.40, 7.93), (-11771.92, 1273.80,
      3.96), (-11881.53, 1250.42, 6.72) on Yojamba Isle and (-14335.85, 513.95, 8.86), (-14421.20, 475.50, 11.54) in Booty Bay.
      `Reset` `sv:201-205` (the timer and phase to 0). `WaypointReached(7)` `sv:207-224`: `SetEscortPaused(true)`, kneel, 10474,
      `SummonCreature(15069, ..., TEMPSUMMON_TIMED_OR_DEAD_DESPAWN, 30000)`, the timer 20000, phase 1.
      `SummonSpellEmitters` `sv:226-245`: needs `GetPlayerForEscort()`; per spot `SummonGameObject(180391, ..., 5000)`, the
      owner cleared (`// FIXME`), `Use(player)`, the owner put back. `UpdateAI` `sv:247-279`: phase 1 -> `EMOTE_ONESHOT_SHOUT`,
      `MonsterYellToZone(10537, 0, player)`, the emitters, the timer 5000, phase 2; phase 2 -> stand, `SetWalk(false)`,
      `SetEscortPaused(false)`; then the swing. The hook `QuestComplete_npc_molthor` `sv:288-300`: for 8183 with the AI,
      `Start(true, player, nullptr, true)` and `MonsterSay(10473)`; returns true for every quest.
    - `npc_heart_of_hakkarAI` `sv:303-400`: the servants' spots (-11817.5, 1325.0, 1.46), (-11831.3, 1331.3, 1.84), (-11834.8,
      1349.4, 2.01), (-11800.9, 1335.2, 1.26); the first update (`sv:345-379`) casts 24202 (rift) and 24203 (banning) on itself
      (triggered), `SummonGameObject(180402, its own spot, 30000)`, four `SummonCreature(15080, ..., TEMPSUMMON_TIMED_DESPAWN,
      30000)`, each servant casting 24602 (circle) and 24217 (ritual visual) on itself, triggered; the timer 13000; at its end
      (`sv:380-392`) 24215 (explosion) and 24204 (implode), `ForcedDespawn(2000)`.
    - `npc_servant_of_the_handAI` `sv:402-454`: `Reset` (`sv:418-431`): a temporary summon loses `UNIT_NPC_FLAG_GOSSIP` and gets
      a timer of 25500 or 26500 at random; a static one gets 0 (never). At the timer, 24221 (spawn-out, not triggered,
      `sv:433-440`); then the swing.
    - `npc_pats_hellfire_guyAI` `sv:456-497`: 2000 ms after `Reset`, 24207 on itself, not triggered (`sv:485`).
    - `npc_witch_doctor_unbagwaAI` `sv:499-655`: the gorilla 1511, Konda 1516, Mokk 1514, quest 349, three waves; the apes'
      spot (-13773.6231, -3.8856, 41.5641, 5.7); the yell is a `#define` literal "Get ready everyone! Here come de apes!".
      `ResetCreature` `sv:536-546` (not started, not reset, wave 1, attackers 0, the timer 10000, the quest giver flag set,
      `ClearTemporaryFaction`). `SummonedCreatureDespawn` `sv:548-560` (event on and the summon alive: the reset flag, one
      attacker less, at 0 `ResetCreature`). `SummonedCreatureJustDied` `sv:562-571` (event on: one less; at 0 with the reset flag
      or wave > 3, `ResetCreature`). `JustSummoned` `sv:573-580` (`AddThreat(summon, 5)`, the summon's `AttackStart(Unbagwa)`).
      `StartEvent` `sv:582-590` (the yell, the quest giver flag removed, `SetFactionTemporary(113, TEMPFACTION_NONE)`).
      `UpdateAI` `sv:592-633`: with the event on and no attacker, the timer counts down; at its end the count is set (3, 5, 6)
      before the summons, the wave's summons (the last of wave 2 Konda, of wave 3 Mokk) at the spot +-3 yd in x and y,
      `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN` 180000; the timer 10000, the wave + 1; then the swing. The hook
      `QuestRewarded_npc_witch_doctor_unbagwa` `sv:637-646`: for 349 `static_cast` the AI and `StartEvent`; returns true.
    - `AddSC_stranglethorn_vale` `sv:657-703`: the seven names (Molthor and Unbagwa with `pQuestRewardedNPC`, the pads by
      `GOGetAI`); Kryll commented out (`sv:665-670`).
  - `ld` = `src/mod_zone_stranglethorn_vale_loader.cpp` (22): `mod-zone-stranglethorn-vale.Enable` (default true); disabled it logs
    "[mod-zone-stranglethorn-vale] disabled by mod-zone-stranglethorn-vale.Enable -- no script registered", enabled
    "[mod-zone-stranglethorn-vale] Stranglethorn Vale's scripts registered from the module".
  - `cf` = `conf.dist` (`Enable = 1`); `rd` = `README.md` ("unloaded ... the core gives the creatures their `ai_name`", item 11).
- **Core** at fork/1181dev, cited by file and line:
  - `ScriptedEscortAI.cpp`: the first move 2500 ms after `Start` (`:26-46`); `AssistPlayerInCombat` within 40 yd (`:95-134`);
    `JustDied` fails only with a quest (`:168-178`); `EnterEvadeMode` (`:197-212`, it ends in `Reset()`); the end of the line
    (`:252-283`: the quest giver flag, `DisappearAndDie`, `Respawn()` at once when asked); the lost check (`:307-327`: every 5 s,
    out of combat, no quest giver flag; the player and group dead or beyond 100 yd -> `JustDied(nullptr)`, `ResetEscort`);
    `ResetEscort` (`:332-349`: the quest giver flag, the teleport home, `DisappearAndDie`, `Respawn()`); `Start`
    (`:468-527`: refused in combat `:470` or while escorting `:476`; npc flags 0 `:513`; run `:519`).
  - `Creature.cpp`: the respawn restores `npc_flags` from the template (`:2229`); `ForcedDespawn(ms, secsToRespawn)`
    (`:2316-2340`, the respawn delay in seconds, 0 = the template's); `SetFactionTemporary` / `ClearTemporaryFaction`
    (`:3406`, `:3412`).
  - `Object.cpp:2274-2310` `SummonGameObject`: from a unit the object is attached (`Unit::AddGameObject`, `Unit.cpp:4658-4663`,
    the owner set); from anything else it has no owner.
  - `GameObject.cpp`: the trap's proximity (`:540-640`: radius `data2`, any alive player in range, GMs too; `!AI() ||
    !AI()->OnUse(player)` gates the cast of `data3`; cooldown `data5` or 4 s); `Use` (`:1541-1600`); the TRAP case
    (`:1665-1690`: an owned trap casts as its owner, with the object as the original caster).
  - `Spell.cpp`: `TARGET_LOCATION_CASTER_SRC` from the casting object (`:2713-2719`); the friendly area around it
    (`:2723-2726`); the friend test is the original caster's (`:8267-8287`); `CheckTargetCondition` (`:7925-7935`).
  - `Player.cpp:15308-15321` with `ScriptMgr.cpp:4925-4945`: a quest-rewarded hook that returns true marks the reward handled and
    the quest's `CompleteScript` is skipped. `ScriptMgr.cpp:3543-3566`: a `quest_end_scripts` id that is no quest logs an error
    at boot. `CreatureAISelector.cpp:37-46`: a script's `GetAI` comes before `ai_name`. `ScriptCommands.cpp`: ACTIVATE_OBJECT
    (`:869-888`), COMBAT_STOP (`:3155-3172`, it also clears the threat list when in combat), SUMMON_OBJECT (`:3243-3282`).
  - `ScriptMgr.h:79-660` the script commands; `Conditions.h:50-386` the condition types; `CreatureEventAI.h:39-77` the event
    types (25 `SUMMONED_JUST_DIED`, 26 `SUMMONED_JUST_DESPAWN`, 17 `SUMMONED_UNIT`).
- **Rows** = `sql/` on fork/1181dev, read as files:
  - `ctb` = `base/tw_world_creature_template.sql`, superseded for these entries by `w0510` =
    `database_updates/world/20260510092659_world.sql`: 1449 `w0510:3319` (level 42, 2179 hp, faction 35, `npc_flags` 2,
    `flags_extra` 1048578, `ai_name` '', `npc_witch_doctor_unbagwa`); 2530 `w0510:4125` (level 41, 2263 hp, faction 28,
    `npc_flags` 2, `mob_yenniku`); 14875 `w0510:10408` (level 60, faction 1574, `npc_flags` 3, run 1.14286, `flags_extra` 2,
    `ai_name` '', `npc_molthor`); 15069 `w0510:10491` (level 63, faction 14, `unit_flags` 33555200, `npc_heart_of_hakkar`); 15073
    `w0510:10495` (level 1, faction 114, `unit_flags` 768, `npc_pats_hellfire_guy`); 15080 `w0510:10502` (four displays, gossip
    menu 50157, level 60, faction 1574, `npc_flags` 1, `npc_servant_of_the_hand`); 1511, 1514, 1516 (faction 41, `EventAI`, each
    an enrage at 20 %: events 151101, 151401, 151601 casting 8599; no static spawn).
  - `ct` = `base/tw_world_creature.sql`: Unbagwa guid 1219 (-13738.5, -29.7435, 44.6395), respawn 300; Yenniku guid 1235
    (-13650.9, -268.997, 8.30007), respawn 300; Molthor guid 391 (-11812.3, 1260.91, 6.08752, o 4.276), respawn 1800; the static
    servants guids 723 (-11824.6, 1339.33, 1.135) and 385 (-11817.4, 1336.96, 1.115), respawn 1800; Fin Fizracket 2486 guid 542
    (-14433.2, 458.988, Booty Bay, faction 120); Nimboya 2497 guid 630 and Kin'weelay 2519 guid 722 (Grom'gol, near -12348, 165,
    faction 126).
  - `got` = `base/tw_world_gameobject_template.sql:72` with `w0508` = `20260508192404_world.sql:4153`, `:4155`, `:8344`,
    `:8355`: 142172 "Transpolyporter BB" (type 6, radius 2, spell 11362 Teleport to Gnomeregan, `go_transpolyporter`), spawn guid
    11011 (-14468, 457.873, 15.1661), respawn 900; 142176 "Transpolyporter" (radius 2, spell 11409 Teleport to Booty Bay, the same
    script), spawn guid 32371 (-5096.71, 750.027, 260.55), respawn 180; 180391 the emitter (type 6, faction 35, size 0.01, radius
    0, spell 24425, `data9` 1); 180402 the Heart object (type 5, size 4).
  - `stp` = `base/tw_world_spell_target_position.sql`: 11362 lands at (-5100.3, 754.3, 260.55), 5.6 yd from the Dun Morogh pad;
    11409 at (-14462, 460, 16), 6.5 yd from the Booty Bay pad.
  - `st` = `base/tw_world_spell_template.sql`: 3607 (school damage 0, target 6, range index 2, cast time index 15); 24202 (three
    object summons 180249, 180250, 180401); 24203 (a dummy aura); 24204 (dummy); 24207 (dummy, targets 18 / 8, radius index 10);
    24215 (summon wild 15073, duration index 9); 24217 (target 38, limited to 15069 by `spell_script_target`); 24221
    (invisibility, cast time index 4); 24425 Spirit of Zandalar (targets 22 / 30, a friendly area, radius index 12, duration
    index 367); 24602 (object 180404).
  - `qt` = `base/tw_world_quest_template.sql` with `w0507` = `20260507165648_world.sql` (a REPLACE with its own column list),
    `w0511` = `20260511154529_world.sql` (texts) and `w0516` = `20260516210743_world.sql`: 348 (Fin gives and ends, min 40, needs
    2797); 349 (Unbagwa gives and ends, min 32, `SpecialFlags` 1 repeatable, needs 10 Gorilla Fangs 2799, `PrevQuestId` -348 at
    `w0516:6466-6471`: 348 must be in the log); 592 "Saving Yenniku" (`RequiredRaces` 434 Horde, min 30, Kin'weelay gives,
    Nimboya ends, prev 591 `w0516:490-495`, source item Soul Gem 3912, needs Filled Soul Gem 3913); 593 "Filling the Soul Gem"
    (Yenniku gives and ends, prev -592 `w0516:496-501`, repeatable, needs 3912, gives 3913); 8182 "The Hand of Rastakhan"
    (Molthor ends, prev 8181); 8183 "The Heart of Hakkar" (`RequiredRaces` 0, min 58, started by item 19802, needs 19802, Molthor
    ends, Zandalar reputation 270); 2843 "Gnomer-gooooone!" (Horde 434, Scooty 7853 in Booty Bay, gives 9173). Every
    `StartScript` and `CompleteScript` above is 0.
  - `r150` = `20261020150500_world.sql` (77 lines): Yenniku's rows. Condition 9026801 = (9, 592, 1); event 9026110 (2530,
    condition 9026801, type 8 hit by spell 3607, inverse phase mask 2, repeatable) -> `creature_ai_scripts` 9026110 (FIELD_SET 148
    = 64; COMBAT_STOP; SET_FACTION 83; SET_PHASE 1; START_SCRIPT 9026801); `generic_scripts` 9026801 at +60 s (ENTER_EVADE_MODE,
    SET_FACTION 0, FIELD_SET 148 = 0, SET_PHASE 0); `ai_name` 'EventAI' for 2530 (`r150:77`).
  - `swp` = `base/tw_world_script_waypoint.sql:44`: 14875 points 1-13: 1 (-11817.3, 1250.34, 2.65), 2 (-11821.1, 1249.71), 3
    (-11823.9, 1251.53), 4 (-11837.8, 1287.81, 1.77), 5 (-11837.2, 1293.13), 6 (-11825.6, 1323.25, 0.32) wait 2000, 7 the same spot
    wait 0, 8-12 back over 5, 4, 3, 2, 1, 13 (-11812.3, 1260.91, 6.09) his spawn. About 95 yd to point 6, about 12 s running. No
    `script_escort_data` row.
  - `fac` = `base/tw_world_faction_template.sql:51`: 28 (hostile to players), 35 (friendly), 41 (hostile to players), 83 (Horde,
    hostile to the Alliance), 113 (`FACTION_ESCORT_N_NEUTRAL_PASSIVE`, `ScriptMgr.h:2451`), 1574 (faction 270 Zandalar Tribe, no
    masks: the player's reputation decides).
  - Searched and empty: `quest_start_scripts` / `quest_end_scripts` 348, 349, 592, 593, 8182, 8183; `creature_movement_template`
    14875; `creature_ai_events` 1449, 14875, 15069, 15073, 15080; `spell_target_condition` 11362, 11409; every `sql/d6` and
    `sql/wip_updates` file (nothing names the module's entries). Condition 36 = (2, 9173, 1) exists.

## 1. Inventory

### 1.1 Units, texts, quests (map 0)

| Thing | Entry | Where | Faction | In the module |
|---|---|---|---|---|
| Yenniku | 2530 | guid 1235, Bloodscalp ruins | 28 | `mob_yenniku` |
| Kin'weelay / Nimboya | 2519 / 2497 | Grom'gol | 126 | none (592's giver / ender) |
| Transpolyporter BB / Transpolyporter | 142172 / 142176 | Booty Bay pad / Dun Morogh pad | -- | `go_transpolyporter` |
| Molthor | 14875 | guid 391, Yojamba Isle | 1574 | `npc_molthor` |
| Heart of Hakkar | 15069 | summoned at point 7 | 14 | `npc_heart_of_hakkar` |
| Servant of the Hand | 15080 | four summoned; two static (723, 385) | 1574 | `npc_servant_of_the_hand` |
| Pat's Hellfire Guy | 15073 | summoned by 24215 | 114 | `npc_pats_hellfire_guy` |
| Heart of Hakkar Spell Emitter / Object | 180391 / 180402 | summoned | 35 / -- | used by Molthor / the Heart |
| Witch Doctor Unbagwa | 1449 | guid 1219 | 35 | `npc_witch_doctor_unbagwa` |
| Enraged Silverback Gorilla / Konda / Mokk the Savage | 1511 / 1516 / 1514 | summoned only | 41 | summoned by Unbagwa |
| Fin Fizracket | 2486 | guid 542, Booty Bay | 120 | none (348's giver / ender) |
| Texts | 10473, 10474, 10537 (Molthor); the apes' yell (a literal, no row); 66152-66154 (Kryll, dead) | | | |

### 1.2 The places

- Yojamba Isle: Molthor's spawn to point 6 is open shore; the Heart's spot is 21 yd north of point 6/7; the static servants stand
  between them. One follows Molthor (a friendly NPC: `FollowUnit` is allowed) and stops at point 7.
- Unbagwa's camp: the apes' spot is 43.6 yd from him. One stands beside Unbagwa, on the side away from the apes' spot, and swings
  only at a foe in melee reach.
- The pads: each landing is outside the other pad's 2 yd radius (5.6 and 6.5 yd off), so a landing never bounces back. The cards
  hop to a landing spot, never onto a pad.
- Yenniku stands among Bloodscalp trolls (faction 28); Orko hops onto him as a GM (GM is not attacked) and turns GM off beside
  him (7.1).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the loader's boot line: registered or disabled | `ld` | the same core | none: a log read for the lab (6.11) | M | = | none |
| W2 | which AI a creature runs | `CreatureAISelector.cpp:37-46` | `ai_name` ('' or 'EventAI') | Setup: `.npc aiinfo` on the subject (Yenniku, Molthor, Unbagwa), the class recorded against the run's world | M | = | sv-yenniku, sv-heart-of-hakkar, sv-stranglethorn-fever |
| W3 | the module unloaded at run time | a creature already spawned keeps the C++ AI | the rows from the next spawn | none: `module unload` is a console command | U | = | none |

### 1.4 Yenniku, "Y" (quest 592)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Y1 | the Soul Gem's 3607 from a player with 592 incomplete: faction 83 | `sv:56-68` | `r150` event 9026110, condition 9026801, SET_FACTION 83 | Gem: `.npc info` with Yenniku selected at g+2: "Faction: 83." | M | = | sv-yenniku |
| Y2 | his fight stops, his threat list is cleared | `sv:63-64` | COMBAT_STOP (`ScriptCommands.cpp:3165-3169`: stop and threat clear when in combat) | Gem: `UnitAffectingCombat('target')` nil at g+3 with Yenniku selected | M | = | sv-yenniku |
| Y3 | emote state STUN (64) for the 60 s | `sv:62` | FIELD_SET 148 = 64 | none judged: no client call reads an NPC's emote state; a shot at g+3 for eyes | U | = | sv-yenniku (shot) |
| Y4 | at +60 s: evade, faction 28 | `sv:77-84` | `generic_scripts` 9026801 at +60 (evade, faction 0 = the template's 28, emote 0, phase 0) | Back: `.npc info` at g+58..g+66: "Faction: 28." | M | = | sv-yenniku |
| Y5 | a second hit inside the 60 s does nothing | `sv:60` (`!bReset`) | inverse phase mask 2 (phase 1 until +60) | none: 593 takes the gem; a second gem would need `.additem` and 592 still incomplete | U | = | none |
| Y6 | a caster without 592 incomplete, or not a player, does nothing | `sv:58-60` | condition 9026801 on the invoker | none judged (a second Horde character is refused by trt) | E | = | none |
| Y7 | an evade inside the 60 s clears the emote state at once | `sv:49-53` (`Reset` on evade) | not copied: the emote stays 64 until +60 s | none: an evade needs a foe to leave him while he is friendly to the Horde | U | D1 | none |

### 1.5 Kryll "K" and the Transpolyporter pads "T"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| K1 | Assistant Kryll's timed texts | `sv:102-142`, unregistered `sv:665-670` | no row names `mob_assistant_kryll` | none: dead on both | E | = | none |
| T1 | the Booty Bay pad with 9173 in the bags: Teleport to Gnomeregan | `sv:148-156`, `GameObject.cpp:540-640` | the trap fires for anyone (no AI) | ItemBB: `.gps` within 3 yd of (-5100.3, 754.3) by st+8 | M | = | sv-transpolyporter |
| T2 | the Booty Bay pad without 9173: nothing | `sv:157-159` (OnUse true) | **the trap fires: teleported** (R1: `spell_target_condition`) | NoItemBB: `.gps` at st+8 still within 3 yd of the pad (-14468, 457.9) | M | D3 | sv-transpolyporter |
| T3 | the Dun Morogh pad with 9173: Teleport to Booty Bay | `sv:148-156` | fires for anyone | ItemDM: `.gps` within 3 yd of (-14462, 460) by st+8 | M | = | sv-transpolyporter |
| T4 | the Dun Morogh pad without 9173: nothing | `sv:157-159` | **teleported** (R1) | NoItemDM: `.gps` at st+8 still within 3 yd of the pad (-5096.7, 750.0) | M | D3 | sv-transpolyporter |
| T5 | a GM on a pad counts as a player | `GridNotifiers.h:1318-1329` | the same | none judged; the cards' hops land 5.6-6.5 yd off a pad, never on it | E | = | none |
| T6 | a pet or an NPC on a pad never fires it | the proximity check takes players only | the same | none | E | = | none |

### 1.6 Molthor and the Heart of Hakkar, "H" (quest 8183)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| H1 | the reward of 8183: he says 10473 | `sv:294-297`, `bt` 10473 | none (R1) | Reward: 10473 (benilla, unverified) in the monster-say record in rew..rew+3 | M | D4 | sv-heart-of-hakkar |
| H2 | his npc flags go to 0 | `ScriptedEscortAI.cpp:513` | none: "npcFlags: 3." stays (R1) | Reward: `.npc info` at rew+1: "npcFlags: 0." | M | D4 | sv-heart-of-hakkar |
| H3 | he runs `script_waypoint` 14875 to points 6/7, the first move 2.5 s after the reward, a 2 s stop at 6 | `ScriptedEscortAI.cpp:26-46`, `:519`, `swp` | none (R1: `creature_movement_template` 14875) | Run: `.gps` on him each second in rew+6..rew+22: two reads within 2 yd of (-11825.6, 1323.25), mark p6 at the first | M | D4 | sv-heart-of-hakkar |
| H4 | at point 7 he kneels | `sv:212` | none (R1: STAND_STATE) | none judged: no client read of an NPC's stand state; a shot at p6+4 | U | D4 | sv-heart-of-hakkar (shot) |
| H5 | at point 7 he says 10474 | `sv:213` | none (R1) | Kneel: 10474 in p6..p6+6; mark p7 at it (FALLBACK p7 = p6+2, no `wait_for`) | M | D4 | sv-heart-of-hakkar |
| H6 | the Heart 15069 at its spot, despawn type timed-or-dead 30 s | `sv:215-219` | none (R1) | Ritual: one wire `seen 15069` within 3 yd of (-11818.55, 1344.4) in p7..p7+3 | M | D5 | sv-heart-of-hakkar |
| H7 | the Heart casts 24202 (three objects) and 24203, and summons object 180402 | `sv:368-374` | none (R1) | Ritual: wire `seen` of object 180402 in p7..p7+3; 180249 / 180250 / 180401 recorded | M | D5 | sv-heart-of-hakkar |
| H8 | four Servants 15080 at their spots (timed 30 s), each casting 24602 and 24217 | `sv:350-360` | none (R1) | Ritual: four new `seen 15080` (guids not seen in Setup) in p7..p7+3; 180404 recorded | M | D5 | sv-heart-of-hakkar |
| H9 | at +13 s: 24215 (Pat's Hellfire Guy 15073 appears) and 24204 | `sv:380-387` | none (R1) | Blast: one `seen 15073` in p7+12..p7+16 | M | D5 | sv-heart-of-hakkar |
| H10 | the Heart despawns 2 s later | `sv:388` | none (R1) | Blast: `gone 15069` in p7+14..p7+19 | M | D5 | sv-heart-of-hakkar |
| H11 | Pat's Hellfire Guy casts 24207 on itself at +2 s | `sv:479-487` | none (R1) | none judged: a dummy with no handler found (6.6); its cast recorded from the combat log | U | D5 | sv-heart-of-hakkar (recorded) |
| H12 | the summoned servants lose the gossip flag, cast 24221 at 25.5 / 26.5 s, vanish at 30 s | `sv:418-440`, `TemporarySummon.cpp` | none (R1) | Ritual end: four `gone 15080` (the summoned guids) in p7+28..p7+33 | M | D5 | sv-heart-of-hakkar |
| H13 | at p7+20 s: the shout emote and the zone yell 10537 | `sv:255-258` | none (R1) | Yell: 10537 (benilla, unverified) in the monster-yell record in p7+19..p7+23 | M | D4 | sv-heart-of-hakkar |
| H14 | five emitters cast Spirit of Zandalar 24425 on the friendly players near them (Yojamba Isle) | `sv:226-245`, `GameObject.cpp:1665-1690`, `Spell.cpp:2713-2726` | none (R1; D6 open) | Yell: "You gain Spirit of Zandalar." in the combat log in p7+19..p7+24, and `UnitBuff` names it at p7+25 | M | D6 | sv-heart-of-hakkar |
| H15 | the two Booty Bay emitters | `sv:226-245` | none (R1; D6) | none: One stands on Yojamba Isle (DECISIONS 3) | U | D6 | none |
| H16 | at p7+25 s he stands and runs back over points 8-13 | `sv:262-267` | none (R1) | Home: `.gps` on him within 3 yd of his spawn or a `gone 14875` in p7+25..p7+50 | M | D4 | sv-heart-of-hakkar |
| H17 | the end of the line: `DisappearAndDie`, an instant `Respawn`, npc flags 3 again | `ScriptedEscortAI.cpp:274-282`, `Creature.cpp:2229` | none (R1; D7) | Home: `gone 14875` then `seen 14875` (a real despawn) in p7+30..p7+55; `.npc info` after the seen: "npcFlags: 3." | M | D7 | sv-heart-of-hakkar |
| H18 | the lost check: the player dead or beyond 100 yd -> no fail (no quest), the teleport home, vanish and reappear | `ScriptedEscortAI.cpp:307-349` (the teleport at `:343` reads right on 1181dev since 04b0c6e94) | none (R1) | none: the reward has no fail; DECISIONS 4 | U | D8 | none |
| H19 | he joins a fight against the escort's player within 40 yd | `ScriptedEscortAI.cpp:95-134` | none (R1; D9 open) | none: nothing hostile on Yojamba Isle | U | D9 | none |
| H20 | a reward while he fights or escorts: `Start` refused, 10473 still said | `sv:294-297`, `ScriptedEscortAI.cpp:470-476` | none (R1 copies it) | none: nothing fights him; his npc flags 0 hide the turn-in while he escorts | U | D10 | none |
| H21 | the static servants keep their gossip and never spawn out | `sv:418-431` (not a temporary summon) | the same today (default AI) | none | E | = | none |
| H22 | the reward of 8182 starts nothing, but the hook still returns true | `sv:290-300` | nothing to skip (8182 `CompleteScript` 0) | none | E | = | none |
| H23 | no emitters if the escort's player is gone from the map | `sv:228-231` | none (R1 copies it) | none: One stays | U | D11 | none |
| H24 | a fight during the pause at point 7 (evade -> `Reset`) zeroes his phase: he stays paused and kneeling, npc flags 0, until the player leaves 100 yd | `sv:201-205`, `ScriptedEscortAI.cpp:197-212` | none (R1 per DECISIONS 6) | none: nothing hostile on Yojamba Isle | U | D18 | none |

### 1.7 Stranglethorn Fever, "F" (quest 349)

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| F1 | the reward of 349: the yell "Get ready everyone! Here come de apes!" | `sv:585` | none (R1, a new text 4900001) | Yell: the line (benilla, unverified) in the monster-yell record in rew..rew+3 | M | D12, D13 | sv-stranglethorn-fever |
| F2 | the quest giver flag goes, faction 113 | `sv:586-587` | none (R1) | Yell: `.npc info` at rew+1: "npcFlags: 0." and "Faction: 113." | M | D12 | sv-stranglethorn-fever |
| F3 | wave 1: three gorillas 1511 at the apes' spot, 10 s after the reward | `sv:592-626`, `sv:536-546` | none (R1) | Wave 1: three `seen 1511` within 6 yd of (-13773.6, -3.9) in rew+9..rew+13 | M | D12 | sv-stranglethorn-fever |
| F4 | the summons go for Unbagwa (threat 5, `AttackStart`) | `sv:573-580` | none (R1) | Wave 1: `UnitAffectingCombat` on Unbagwa (selected) true by w1+15 | M | D12 | sv-stranglethorn-fever |
| F5 | wave 2: four gorillas and Konda, 10 s after wave 1's last death | `sv:562-571`, `sv:592-626` | none (R1) | Wave 2: four `seen 1511` and one `seen 1516` in k1+9..k1+13 | M | D12 | sv-stranglethorn-fever |
| F6 | wave 3: five gorillas and Mokk, 10 s after wave 2's last death | the same | none (R1) | Wave 3: five `seen 1511` and one `seen 1514` in k2+9..k2+13; "Mokk the Savage dies." | M | D12 | sv-stranglethorn-fever |
| F7 | after wave 3's last death: the quest giver flag back, faction 35 | `sv:569-570`, `sv:536-546` | none (R1) | Reset: `.npc info` at k3+2: "npcFlags: 2." and "Faction: 35." | M | D12 | sv-stranglethorn-fever |
| F8 | a summon despawned alive (180 s out of combat) ends the event after its wave | `sv:548-560` | none (R1: event 26 with an alive condition) | none: every foe dies in the card | U | D12 | none |
| F9 | Unbagwa's death mid-event: no waves while dead, reset at his respawn | `ScriptedAI.cpp:108-111`, `sv:536-546` | none (R1) | none: One keeps him alive (FALLBACK `.aoedamage`) | U | D12 | none |
| F10 | the gorillas' Enrage 8599 at 20 % | `EventAI` 151101 / 151401 / 151601 | the same rows | none judged (recorded from the combat log) | E | D17 | none |
| F11 | the wave's count is set before its summons: a failed summon leaves it stuck | `sv:604-626` (item 1) | R1 copies the count | none: a summon does not fail in the lab | U | D12 | none |

### 1.8 The quests, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | after the gem Yenniku offers 593; its turn-in takes 3912 and gives 3913 | `qt` 593, Y1 | the same | Soul: 593 accepted and completed by the dialogs; `GetItemCount(3913)` 1 | M | = | sv-yenniku |
| Q2 | 592 turned in to Nimboya with 3913 | `qt` 592 | the same | Turn-in: `.quest status 592` with Orko selected: Rewarded | M | = | sv-yenniku |
| Q3 | 348 turned in to Fin with Mokk's Heart of Mokk 2797 | `qt` 348, Mokk's loot | the same (Mokk only from F6) | Loot: `GetItemCount(2797)` 1; Fin: `.quest status 348` Rewarded | M | D12 | sv-stranglethorn-fever |
| Q4 | 349 needs 348 in the log and repeats | `w0516:6466-6471`, `SpecialFlags` 1 | the same | the Setup accepts 348 first | E | = | none |
| Q5 | 8183 starts from item 19802 and gives Zandalar reputation | `qt` 8183 | the same | the Setup's accept by the item | E | = | none |
| Q6 | 2843 gives the Goblin Transponder 9173 | `qt` 2843 | the same | none: the card gives 9173 by `.additem` | E | = | none |

### 1.9 Parity differences (D)

No row is "accepted": each difference is equal, a rows defect R1 fixes, a module defect, or an open item with its class.

| D | What differs | C++ | Rows (today -> R1) | Class | Seen by |
|---|---|---|---|---|---|
| D1 | Yenniku's emote after an evade inside the 60 s | cleared at once (`Reset`) | stays 64 until +60 s -> R1 adds an evade event (FIELD_SET 148 = 0 in phase 1) | **rows wrong**, rows-only fix | Y7 |
| D2 | Yenniku's gem, fight stop, faction and return | `sv:38-100` | `r150` | **equal on both** | Y1, Y2, Y4 |
| D3 | the pads' item gate | only a player with 9173 | anyone within 2 yd, GMs too -> R1: `spell_target_condition` (11362 and 11409, condition 36) | **rows wrong**, rows-only fix; wip check that the trap's target passes `CheckTargetCondition` (7.2). If not: core needed, the smallest generic: the trap proximity path asks a condition before it casts (a `gameobject_template` condition column read in `GameObject.cpp:540-640`) | T2, T4 |
| D4 | Molthor's reward event: 10473, flags 0, the run, the kneel, 10474, the yell, the run home | `sv:164-301` | nothing -> R1: `quest_end_scripts` 8183, `creature_movement_template` 14875, point scripts | **rows wrong**, rows-only fix | H1-H5, H13, H16 |
| D5 | the Heart, its object, the servants, the Hellfire Guy | `sv:303-497` | nothing -> R1: EventAI for 15069 and 15073, the servants' summon script | **rows wrong**, rows-only fix | H6-H12 |
| D6 | the emitters: an unowned trap used by the escort's player casts 24425 with its own faction 35 | `sv:239-243` | nothing -> R1 can summon and use the emitter (SUMMON_OBJECT `datalong4` 1), but a unit's summon is owned (`Object.cpp:2297-2300`) and an owned trap casts as its owner: the friend test becomes Molthor's faction 1574, so a player with neutral Zandalar reputation gets no buff | **open: core needed**. Cheapest fix: SUMMON_OBJECT `datalong4` 2 = summon with no owner, then the source uses it (one branch in `ScriptCommand_SummonObject`) | H14, H15 |
| D7 | the end of the line: vanish and reappear at once | `DisappearAndDie` + `Respawn()` | nothing -> R1: DESPAWN_CREATURE then RESPAWN_CREATURE on him in the same step time (the despawn's own respawn delay is in seconds, at least 1) | **rows wrong**, rows-only fix; wip check that RESPAWN_CREATURE revives the just-despawned source in the same tick. If not: core needed, the smallest: a DESPAWN_CREATURE flag "respawn at once" | H17 |
| D8 | the lost check | every 5 s out of combat: dead or beyond 100 yd -> home, vanish, reappear | nothing -> R1: an out-of-combat 5 s timer while his flags are 0, CONDITION_ESCORT on the remembered player, then TELEPORT_TO home, the flags, DESPAWN + RESPAWN | **rows wrong**, rows-only fix (wip check: CONDITION_ESCORT on a remembered target); the group part as Westfall's D8 | H18 |
| D9 | the assist | `AssistPlayerInCombat`: a unit within 40 yd that attacks the escort's player is attacked | `CreatureEventAI` has no assist | **open: rows-only if** a 1 s timer with IS_IN_COMBAT on the remembered player and ASSIST_UNIT attacks the player's attacker (wip check); else core needed, the smallest: an ASSIST_UNIT mode "attack whoever attacks the target" | H19 |
| D10 | a refused start still says 10473 | `sv:294-297` | R1's end script says 10473 first, then ends on in combat or flags 0 | **rows wrong** (nothing today), rows-only fix | H20 |
| D11 | no emitters without the escort's player | `sv:228-231` | R1: the emitter steps need the remembered unit (target type 31; none -> skipped) | **rows wrong** (nothing today), rows-only fix | H23 |
| D12 | Unbagwa's waves and reset | `sv:499-655` | nothing: 348 can never be done -> R1: `quest_end_scripts` 349, Unbagwa's EventAI (17, 25, 26, spawn), the counts in object data | **rows wrong**, rows-only fix | F1-F9, F11, Q3 |
| D13 | the apes' yell has no text row | a literal | R1 needs `broadcast_text` 4900001 with the same words and type yell | **rows wrong**, rows-only fix | F1 |
| D14 | the rows on a C++ world | the module's AI and hooks | inert (1.10) | **equal on both** by design | 1.10 |
| D15 | the module unloaded at run time | a creature already spawned keeps the C++ AI | the rows from the next spawn | **equal on both** by design | W3 |
| D16 | Kryll | unregistered | no row | **equal on both** (dead) | K1 |
| D17 | the gorillas' own rows (Enrage at 20 %) | `EventAI` | the same rows | **equal on both** | F10 |
| D18 | a fight during the pause at point 7 | he stays paused and kneeling, flags 0 (item 4) | R1's delayed point script runs on whatever the fight | **module wrong** (item 4): fix the module, R1 copies the fixed behaviour (DECISIONS 6) | H24 |

### 1.10 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `ai_name` 'EventAI' of 2530 (`r150`) and R1's of 1449, 14875, 15069, 15073 | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:37-46`); `.npc aiinfo` prints the class |
| `r150`'s event 9026110 and R1's `creature_ai_events` for 2530, 1449, 14875, 15069, 15073 | no | no `CreatureEventAI` is made for them |
| R1's `quest_template.CompleteScript` 349 / 8183 and their `quest_end_scripts` | no | both hooks return true (`sv:300`, `sv:645`), the reward is handled and the `CompleteScript` is skipped (`Player.cpp:15308-15321`): the natural gate, no `SCRIPT_LOADED` condition needed |
| R1's `creature_movement_template` 14875 | no | read only by R1's START_WAYPOINTS; the C++ walks `script_waypoint` |
| R1's servant script (started by the Heart's summon step) | no | only R1's Heart rows summon with it |
| R1's `spell_target_condition` 11362 / 11409 | **yes** | spells are shared; on a C++ world the AI already lets only a 9173 holder through, so the condition passes him and changes nothing (6.7: no other caster of these spells) |
| R1's `broadcast_text` 4900001 | no | only R1's end script names it |

Verdict: nothing doubles once R1 is applied; the only row that acts on both worlds (the target condition) is a no-op under the C++.

## 2. Existing cards (read)

Searched trt `Claude outputs/karty/test/*.toml` (492 flat cards) and every `test-cases/**` card on fork/tc/cards-new-way for
Stranglethorn, Booty Bay, Grom'gol, Yojamba, Yenniku, Kryll, Transpolyporter, Molthor, Heart of Hakkar, Servant of the Hand,
Hellfire, Unbagwa, Mokk, Konda, Fin Fizracket, Zandalar, and the ids 1449, 2530, 14875, 15069, 15073, 15080, 1511, 1514, 1516,
142172, 142176, 180391, 180402, 348, 349, 592, 593, 8182, 8183, 3607, 24425, 9173, 19802.

| Card | What it is | Verdict | Why |
|---|---|---|---|
| `a25`, `a25e1`-`a25e8`, `a25ed1`-`a25ed8` (flat) | Zul'Gurub boss cards (the raid's way in is in Stranglethorn) | **keep**, not this module's | another module (Zul'Gurub); none names Molthor or the Heart's turn-in |
| `b213` (flat) | the Booty Bay trainer Flora Silverwind, a benilla client card | **keep**, not this module's | no script of the module |
| `b216` (flat) | Auctioneer O'reely in Booty Bay, a benilla client card | **keep**, not this module's | no script of the module |
| `a17h3`, `a17h3c`, `b294p8`, `b294pc8`, `y6-ralthas-v2` (flat) | other content; the hits are a spell visual 1449, AQ40's emperors, Arcane Explosion 1449 | **keep** | number coincidences only |

`test-cases/Dun-Morogh/SHEET.md` (`:17`, `:44`, `:170`) and `test-cases/Elwynn-Forest/SHEET.md` (`:56`) name `r150`'s Yenniku
rows as another zone's; they plan nothing on them. Other hits are number coincidences (a Dire Maul file length 2530, a Razorfen
Downs coordinate). No green card of another zone touches the module. Nothing to rewrite or delete.

## 3. Gap classes (every E and U line)

- **E** (10): Y6 (a second Horde character is refused), K1 (dead on both), T5, T6 (the core's rule), H21, H22 (no effect), F10
  (the same rows), Q4, Q5, Q6 (base data; Q4 and Q5 are the Setup's own steps).
- **U** (15):
  - W3: `module unload` is a console command.
  - Y3, H4: no client call reads an NPC's emote or stand state; a shot each for eyes.
  - Y5: 593 takes the gem; a second hit needs a GM item and 592 still incomplete.
  - Y7: an evade needs a foe to leave him while he is Horde-friendly (an Alliance player).
  - H11: 24207 is a dummy with no handler found; the cast is recorded, not judged.
  - H15: One stands on Yojamba Isle; the Booty Bay emitters run the same loop (DECISIONS 3).
  - H18: the reward has no fail; the only effect is his blink home (DECISIONS 4).
  - H19, H24: nothing hostile on Yojamba Isle.
  - H20: his npc flags 0 hide the turn-in while he escorts; nothing fights him.
  - H23: One stays on the map for the whole event.
  - F8: every foe dies in the card.
  - F9: One keeps Unbagwa alive.
  - F11: a summon does not fail in the lab; proven from the code.
- **M without a card** (1): W1, a log read for the lab (6.11).

## 4. Party

- **One alone** for sv-heart-of-hakkar and sv-stranglethorn-fever; **Orko alone** for sv-yenniku and sv-transpolyporter
  (`group = false`, no `companion`).
- `.god on` in each Setup (god mode is on in every card).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature`, `.go xyz` (the hops to the landing spots),
  `.additem`, `.unaura 24425`, `.npc aiinfo`, `.npc info`, `.quest status`, `.gps`, and the named FALLBACK `.aoedamage`. The
  accepts, the item uses, the follow, the fights, the walks onto the pads, the loot and the turn-ins are a player's, GM off.

### 4.1 Character and faction

| Unit | Faction | For One (Alliance) | For Orko (Horde) |
|---|---|---|---|
| Yenniku 2530 | 28, then 83 | hostile; 83 is hostile to the Alliance | hostile, then friendly; gives 593 |
| Kin'weelay / Nimboya | 126 | not friendly | friendly; 592 is Horde only (`RequiredRaces` 434) |
| the pads | none | usable with 9173 | usable with 9173 (the Horde quest 2843 gives it) |
| Molthor 14875, the servants | 1574 (Zandalar, by reputation) | neutral; 8183 for both (`RequiredRaces` 0) | the same |
| Unbagwa 1449 | 35 | friendly; 349 for both | the same |
| Fin Fizracket 2486 | 120 (Booty Bay) | friendly; 348 for both | the same |
| the gorillas | 41 | hostile | hostile |

Lead faction:
- **sv-yenniku: Orko** (Horde): 592 and 593 are Horde only and Kin'weelay, Nimboya and Yenniku's quest are Darkspear content.
  Alone: trt refuses a second Horde character, and the card needs none.
- **sv-transpolyporter: Orko** (Horde): the pads are neutral, but the only way to the Goblin Transponder is the Horde quest 2843
  (Scooty in Booty Bay). The landing by Gnomeregan is open ground with no Alliance guard (7.2).
- **sv-heart-of-hakkar: One** (neutral content, the default): 8183 and Molthor are for both factions.
- **sv-stranglethorn-fever: One** (neutral content, the default): 348 / 349, Fin and Unbagwa are for both factions.

## 5. Card plan (4 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| sv-yenniku | `Saving-Yenniku` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Gem; Soul; Back; Turn-in | W2, Y1, Y2, Y4, Q1, Q2 | about 3 min |
| sv-transpolyporter | `Transpolyporter` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; NoItemBB; ItemBB; ItemDM; NoItemDM | T1, T2, T3, T4 | about 2 min |
| sv-heart-of-hakkar | `The-Heart-of-Hakkar` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Reward; Run; Kneel; Ritual; Blast; Yell; Ritual end; Home | W2, H1-H3, H5-H10, H12-H14, H16, H17 | about 3 min |
| sv-stranglethorn-fever | `Stranglethorn-Fever` | One | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Reward; Yell; Wave 1; Wave 2; Wave 3; Loot; Reset; Fin | W2, F1-F7, Q3 | about 5 min |

One card per subject for both modes: no `-cpp` twin. Each card tells the modes apart by W2 in its Setup (`.npc aiinfo` with the
subject selected, the class recorded against the run's world); sv-transpolyporter has no creature subject, so it records the
run's world name and the lab’s boot-line read (W1, 6.11; open point 7.2 for a gameobject AI read). The checks the rows do not meet
today carry a per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is green). H14 also carries
an `expect_fail` on i3 / w1 naming D6 until the core command of D6 exists (a rows world cannot make the emitters cast as the C++
does). No check reads a module defect of 8.2: those are recorded, not expect-failed.

Expected:
- sv-yenniku: green on both (`r150` equals the C++ for every judged check; D1 is not touched).
- sv-transpolyporter: green on C++. **Red on rows** today at NoItemBB and NoItemDM (T2, T4: teleported), expect-failed on i3 / w1
  by R1; T1 and T3 green on both. Green after R1 (if the wip check of D3 holds).
- sv-heart-of-hakkar: green on C++. **Red on rows** today from Reward on (H1, H2: no 10473, "npcFlags: 3."), expect-failed by R1;
  Run onwards "nelze posoudit" by their premise (no move). After R1: green but H14 (expect-failed by D6 until the core command).
- sv-stranglethorn-fever: green on C++. **Red on rows** today from Yell on (F1, F2), expect-failed by R1; the waves, Loot, Reset
  and Fin "nelze posoudit" by their premise (no `seen 1511`; no 2797). Green after R1.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 0 is per world. **Within one
world:** the four cards touch different units and places and can run in parallel, except that sv-yenniku and
sv-transpolyporter share Orko and sv-heart-of-hakkar and sv-stranglethorn-fever share One (one after the other per character).
**No cut into sub-cards:** the Heart's ritual and the waves are each one chain from one reward; the pads are four short steps.

### 5.1 Card spec

Build them with a generator `test-cases/Stranglethorn-Vale/sv_cards.py` that copies the helpers of
`test-cases/Westfall/wf_cards.py` as they stand (the `.npc aiinfo` read waited for, `trtwatch` for the monster-say and
monster-yell records, the quest accept and turn-in, the quest log read, the follow, the marks, the clock `until`s, the
combat-log death reads) and the `gps_probe` of `test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then
`.gps`, then a plain wait).

Each card's `[card]`:
- `dungeon = "Stranglethorn-Vale"`, `family = "sv"`, `suites = ["Stranglethorn-Vale"]`,
  `covers = ["modules/mod-zone-stranglethorn-vale/"]`;
- `depends` = `core:modules/mod-zone-stranglethorn-vale/`, the rows update `rows:<stamp of sv-rows>` (once R1 has its dated
  update), and `trt:crates/trt/`;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s and the
  `Lead faction:` line of 4.1;
- `trash = "none"` with the reason per card (below).

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one hop to the subject, the premises, the W2 read,
  `ClearTarget()`, `.gm off`, then **2 s before any `seen` / `gone` check** (a GM is sent units and objects a player is not,
  `GameObject.cpp:1278-1284`; they leave the client only at the next visibility pass). A forbid wire `seen` of the event's units
  over the Setup, with a `gps_probe` before its end.
- **Server-side quest premises by `.quest status <id>`** with the lead selected (`TargetUnit('player')`): "Quest ID: N -
  [COMPLETE]" or "[INCOMPLETE]" (`Commands.cpp:4276`); never `.quest complete` as a premise (it leaves spell-cast counters at 0).
  A quest with no objective reads "[COMPLETE] - Rewarded: No" right after its accept.
- **benilla is the client**: the gossip, objective and speaker texts it shows are assumptions until a first run records them;
  every quote of a text says "benilla, unverified" until then (7.5).
- **A chat forbid needs a chat line in its window**: every step with a chat forbid ends with `gps_probe` before its last mark.
  Windows close on the end mark.
- **No `wait_for` on a line one mode may never produce**: 10473, 10474, 10537 and the apes' yell never come on a rows world
  today, so their steps use clock windows from the act's mark (`rew`), and the later steps fall to "nelze posoudit" by their
  premise.
- **Kills are counted by "X dies." lines only** (a player's kill also prints "You have slain X!").
- **A creature's return to its spot without a despawn is a place read** (a `.gps` distance or a wire move), never `gone` /
  `seen`; Molthor's end of line is a real despawn (`DisappearAndDie`), so it is read as `gone` then `seen`.
- **A fight step holds melee and swings only at a foe in melee reach**: `{ melee = true }` before every long wait; while a foe
  still runs in, One defends without a swing; `AttackTarget()` is started again until a combat-log blow names the target.
- **Keep the escort's path clear**: One follows Molthor and never pulls anything; nothing hostile stands on Yojamba Isle (7.3).
- **Spots on open ground**: a level 60 pulls a hostile from about 23 yd, and a spawn near a walk leg's end pulls within 5 yd;
  every hop and walk target below is chosen away from spawns (7.1-7.4 confirm on the first run).
- **Every window hangs on a mark set by the act and ends inside its step.** A rows spell-list tick is 1.25-1.35 s; windows of
  rows-driven steps are at least 2 s wide.
- Do not run between 02:00 and 03:00 (event 152's map-0 console errors).

Per card:

- **sv-yenniku** (Yenniku guid 1235, Kin'weelay guid 722, Nimboya guid 630). Lead faction: Orko (Horde), because 592 / 593 are
  Horde only and their NPCs are Darkspear. `party = ["Orko"]`. `trash = "none"`: Orko meets Yenniku as a GM and the Bloodscalps
  around him are grey to a level 60 (7.1 confirms no pull from the hop spot).
  - `[setup]`: `quests_rewarded = [591]`, `quests_absent = [592, 593]`; no 3912 or 3913 in the bags.
  - Setup: as the rules; `.go creature 722`; Kin'weelay selected.
  - Accept: 592 by the dialog; quest log has "Saving Yenniku"; `GetItemCount(3912)` 1 (the source item).
  - Gem: `.gm on`, `.go creature 1235`, `.npc aiinfo` with Yenniku selected (W2), `.npc info` "Faction: 28."; `.gm off`, 2 s;
    `UseItemByName('Soul Gem')` with Yenniku selected; mark g at the combat-log line of the cast on Yenniku (FALLBACK: g = the
    use + the cast time read in 6.6); at g+2 `.npc info` "Faction: 83." (Y1); at g+3 `UnitAffectingCombat('target')` nil (Y2);
    a shot at g+3 (Y3, eyes).
  - Soul: the dialog with Yenniku: accept 593, complete it; `GetItemCount(3913)` 1, `GetItemCount(3912)` 0 (Q1).
  - Back: Orko walks 15 yd off (open ground, 7.1) and keeps Yenniku selected; `.npc info` in g+58..g+66 until "Faction: 28."
    (Y4); then `.gm on` (he turns hostile again).
  - Turn-in: `.go creature 630`, `.gm off`, 2 s, the dialog with Nimboya; `.quest status 592` "Rewarded" (Q2).
  - Expected: green on both.

- **sv-transpolyporter** (the pads 11011 and 32371). Lead faction: Orko (Horde), because the Goblin Transponder comes only from
  the Horde quest 2843. `party = ["Orko"]`. `trash = "none"`: both landings are in towns or open ground with nothing hostile
  within 23 yd (7.2).
  - `[setup]`: no 9173 in the bags (`.additem 9173 -1` if any).
  - Setup: as the rules; the run's world name recorded (no creature subject; W1 by the lab).
  - NoItemBB: `.gm on`, `.go xyz -14462 460 16 0` (the Booty Bay landing, 6.5 yd from the pad), `.gm off`, 2 s; walk onto the
    pad (-14468.0, 457.9); mark st; stay 8 s (two 4 s cooldowns); `gps_probe`: map 0 and within 3 yd of the pad (T2).
    `expect_fail` i3 / w1: R1.
  - ItemBB: `.additem 9173`; walk 4 yd off the pad and back on; mark st; `.gps` by st+8: within 3 yd of (-5100.3, 754.3) (T1).
  - ItemDM: from the Dun Morogh landing, walk onto the pad (-5096.7, 750.0); mark st; `.gps` by st+8: within 3 yd of
    (-14462, 460) (T3).
  - NoItemDM: `.additem 9173 -1`; `.gm on`, `.go xyz -5100.3 754.3 260.55 0`, `.gm off`, 2 s; walk onto the pad; mark st; stay
    8 s; `gps_probe`: within 3 yd of the Dun Morogh pad (T4). `expect_fail` i3 / w1: R1.
  - Expected: green on C++; T2, T4 red on rows until R1.

- **sv-heart-of-hakkar** (Molthor guid 391, the static servants 723 and 385). Lead faction: One (neutral content), because 8183
  and Molthor are for both factions. `party = ["One"]`. `trash = "none"`: nothing hostile on Yojamba Isle; the Heart (faction 14,
  `unit_flags` not selectable) and its summons are subjects.
  - `[setup]`: `quests_absent = [8183]`; no 19802 in the bags; `.unaura 24425` on One (a former run's buff lasts about 2 h).
  - Setup: as the rules; `.additem 19802`; `.go creature 391`; Molthor selected: `.npc aiinfo` (W2), `.npc info` "npcFlags: 3."
    and "Faction: 1574."; the two static servants' guids recorded from the wire (`seen 15080` while GM); `.gm off`, 2 s.
    Forbid wire `seen 15069` / `seen 15073` over the Setup with a `gps_probe`.
  - Accept: `UseItemByName('Heart of Hakkar')`, accept 8183 in the quest dialog; quest log has "The Heart of Hakkar".
  - Reward: the dialog with Molthor, complete 8183; mark rew at the reward; 10473 in rew..rew+3 (H1); `.npc info` at rew+1
    "npcFlags: 0." (H2). `expect_fail` i3 / w1: R1 (both).
  - Run: `FollowUnit` Molthor at rew+1; `.gps` on him each second in rew+6..rew+22, two reads within 2 yd of (-11825.6, 1323.25),
    mark p6 at the first (H3); `FollowUnit` stopped at p6. `expect_fail` i3 / w1: R1.
  - Kneel: 10474 in p6..p6+6, mark p7 at it, FALLBACK p7 = p6+2 (H5); a shot at p6+4 (H4, eyes). `expect_fail` i3 / w1: R1.
  - Ritual: in p7..p7+3: `seen 15069` within 3 yd of (-11818.55, 1344.4) (H6); `seen` of object 180402 (H7); four new
    `seen 15080`, guids not in the Setup's record (H8); 180249 / 180250 / 180401 / 180404 recorded.
  - Blast: `seen 15073` in p7+12..p7+16 (H9); `gone 15069` in p7+14..p7+19 (H10); 24207 recorded (H11).
  - Yell: 10537 in the monster-yell record in p7+19..p7+23 (H13); "You gain Spirit of Zandalar." in p7+19..p7+24 and `UnitBuff`
    at p7+25 (H14). `expect_fail` i3 / w1: R1 (H13), and D6 for H14 until the core command exists.
  - Ritual end: four `gone 15080`, the summoned guids, in p7+28..p7+33; the static two not gone (H12).
  - Home: `.gps` on Molthor or `gone 14875` in p7+25..p7+50 (H16); `gone 14875` then `seen 14875` in p7+30..p7+55, `.npc info`
    after the seen: "npcFlags: 3." (H17). One stays at point 6 (65 yd from his spawn, inside the 100 yd check and in sight).
  - Expected: green on C++; red on rows until R1 (H14 until D6's command).

- **sv-stranglethorn-fever** (Unbagwa guid 1219, Fin guid 542). Lead faction: One (neutral content), because 348 / 349, Fin and
  Unbagwa are for both factions. `party = ["One"]`. `trash`: the gorillas are subjects; any other hostile within 23 yd of
  Unbagwa's spot is listed in 7.4 after the first run (none expected by the spawn read).
  - `[setup]`: `quests_absent = [348, 349]`; no 2797 or 2799 in the bags.
  - Setup: as the rules; `.go creature 542` (Fin); accept 348 by the dialog (Accept); `.go creature 1219`; Unbagwa selected:
    `.npc aiinfo` (W2), `.npc info` "npcFlags: 2." and "Faction: 35."; `.additem 2799 10`; `.gm off`, 2 s. Forbid wire `seen
    1511` / `1514` / `1516` over the Setup with a `gps_probe`.
  - Reward: accept 349 and complete it by the dialogs; mark rew at the reward.
  - Yell: the apes' yell in rew..rew+3 (F1); `.npc info` at rew+1 "npcFlags: 0." and "Faction: 113." (F2). `expect_fail` i3 / w1:
    R1.
  - Wave 1: three `seen 1511` within 6 yd of (-13773.6, -3.9) in rew+9..rew+13, mark w1 at the first (F3);
    `UnitAffectingCombat` on Unbagwa true by w1+15 (F4); One defends: swing only at a gorilla in melee reach; three "Enraged
    Silverback Gorilla dies." lines, mark k1 at the third. FALLBACK: `.aoedamage` if Unbagwa's health falls below 50 % or a foe
    of the wave lives at w1+60; the count recorded.
  - Wave 2: four `seen 1511` and one `seen 1516` in k1+9..k1+13 (F5); four gorilla and one "Konda dies." lines, mark k2 at the
    fifth. The same FALLBACK.
  - Wave 3: five `seen 1511` and one `seen 1514` in k2+9..k2+13 (F6); five gorilla and one "Mokk the Savage dies." lines, mark
    k3 at the sixth. 14 "dies" lines over the three waves. The same FALLBACK.
  - Loot: loot Mokk; `GetItemCount(2797)` 1 (Q3).
  - Reset: `.npc info` at k3+2 with Unbagwa selected: "npcFlags: 2." and "Faction: 35." (F7).
  - Fin: `.gm on`, `.go creature 542`, `.gm off`, the dialog: turn in 348; `.quest status 348` "Rewarded" (Q3).
  - Expected: green on C++; red on rows until R1.

## 6. Open checks (the lab, read-only)

Eleven points (ten SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2, 3, 4 and 5 decide whether a world can run the cards.

1. The templates (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `faction`, `npc_flags`, `unit_flags`, `speed_run`, `ai_name`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (1449, 2530, 14875, 15069, 15073, 15080, 1511, 1514, 1516, 2486, 2497, 2519);
   ```
   Expected: as `w0510` (1.1); `ai_name` 'EventAI' only for 2530 and the gorillas.
2. The spawns (1.2), and no static spawn of the summoned units:
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin`, `movement_type` FROM `creature` WHERE `guid` IN (1219, 1235, 391, 723, 385, 542, 630, 722) OR `id` IN (1511, 1514, 1516, 15069, 15073);
   ```
   Expected: the eight guids as `ct`; no row for the five ids.
3. The objects (T1-T4, H7, H14):
   ```sql
   SELECT `entry`, `type`, `faction`, `size`, `data0`, `data1`, `data2`, `data3`, `data4`, `data5`, `data9`, `script_name` FROM `gameobject_template` WHERE `entry` IN (142172, 142176, 180391, 180402);
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin` FROM `gameobject` WHERE `id` IN (142172, 142176, 180391, 180402);
   ```
4. The quests (1.8):
   ```sql
   SELECT `entry`, `RequiredRaces`, `MinLevel`, `PrevQuestId`, `SpecialFlags`, `SrcItemId`, `StartScript`, `CompleteScript`, `ReqItemId1`, `ReqItemCount1` FROM `quest_template` WHERE `entry` IN (348, 349, 591, 592, 593, 2843, 8182, 8183);
   SELECT * FROM `creature_questrelation` WHERE `id` IN (1449, 14875, 2530, 2519, 2486, 7853);
   SELECT * FROM `creature_involvedrelation` WHERE `id` IN (1449, 14875, 2530, 2497, 2486);
   ```
5. What the rows have today (D4, D5, D12):
   ```sql
   SELECT `id` FROM `quest_end_scripts` WHERE `id` IN (348, 349, 592, 593, 8182, 8183);
   SELECT `id` FROM `quest_start_scripts` WHERE `id` IN (348, 349, 592, 593, 8182, 8183);
   SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` = 14875;
   SELECT `id`, `creature_id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` IN (1449, 2530, 14875, 15069, 15073, 15080);
   ```
   Expected: empty but `r150`'s 9026110 for 2530.
6. The spells (Y1, H6-H14):
   ```sql
   SELECT `entry`, `effect1`, `effect2`, `effect3`, `effectImplicitTargetA1`, `effectImplicitTargetB1`, `effectRadiusIndex1`, `rangeIndex`, `castingTimeIndex`, `durationIndex` FROM `spell_template` WHERE `entry` IN (3607, 11362, 11409, 24202, 24203, 24204, 24207, 24215, 24217, 24221, 24425, 24602);
   SELECT * FROM `spell_target_position` WHERE `id` IN (11362, 11409);
   SELECT * FROM `spell_script_target` WHERE `entry` IN (24217, 24207, 24204);
   ```
   Also: which effect index of 11362 / 11409 teleports (R1's `eff_index`), and whether 24207 / 24204 have any handler (a dummy
   with none is only a visual).
7. Other casters of the pads' spells (1.10: R1's target condition must touch nothing else):
   ```sql
   SELECT `entry`, `name` FROM `item_template` WHERE 11362 IN (`spellid_1`, `spellid_2`, `spellid_3`, `spellid_4`, `spellid_5`) OR 11409 IN (`spellid_1`, `spellid_2`, `spellid_3`, `spellid_4`, `spellid_5`);
   SELECT `entry` FROM `gameobject_template` WHERE `data3` IN (11362, 11409) OR `data10` IN (11362, 11409);
   SELECT * FROM `spell_target_condition` WHERE `spell_id` IN (11362, 11409);
   ```
   Expected: only 142172 and 142176; no condition row.
8. The conditions and the id block (D3, R1):
   ```sql
   SELECT * FROM `conditions` WHERE `condition_entry` IN (36, 9026801) OR `condition_entry` BETWEEN 4900001 AND 4900099;
   SELECT COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 4900001 AND 4900099;
   SELECT COUNT(*) FROM `creature_ai_scripts` WHERE `id` BETWEEN 4900001 AND 4900099;
   SELECT COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 4900001 AND 4900099;
   SELECT COUNT(*) FROM `broadcast_text` WHERE `entry` BETWEEN 4900001 AND 4900099;
   ```
   Expected: 36 = (2, 9173, 1); 9026801 = (9, 592, 1); every count 0.
9. Mokk's loot and the items (Q1, Q3):
   ```sql
   SELECT `entry`, `item`, `ChanceOrQuestChance` FROM `creature_loot_template` WHERE `entry` = 1514 AND `item` = 2797;
   SELECT `entry`, `name`, `spellid_1`, `spellcharges_1`, `startquest` FROM `item_template` WHERE `entry` IN (3912, 3913, 9173, 19802, 2797, 2799);
   ```
   Expected: 2797 a quest drop (negative chance); 3912 casts 3607 and is not used up (593 takes it).
10. The factions and One's Zandalar standing (D6):
    ```sql
    SELECT * FROM `faction_template` WHERE `id` IN (28, 35, 41, 83, 113, 1574);
    SELECT `faction`, `standing`, `flags` FROM `character_reputation` WHERE `guid` = (SELECT `guid` FROM `characters` WHERE `name` = 'One') AND `faction` = 270;
    ```
    The second read (character DB) says whether a rows world's owned emitter would still reach One (D6).
11. The boot log of each world (W1): "Stranglethorn Vale's scripts registered from the module" on i1 / i2 / w2, "disabled by
    mod-zone-stranglethorn-vale.Enable -- no script registered" on i3 / w1, and the "Script not found" lines naming the seven
    names on the rows worlds.

## 7. Notes for the first runs, lab questions

1. **sv-yenniku**: the gem's range and cast time (3607: range index 2, cast time index 15; 6.6); whether Yenniku's swings delay
   the cast (pushback) and how long; which Bloodscalps stand within 23 yd of Yenniku and the 15 yd walk-off spot; whether the
   condition holds for a gem cast with 592 just accepted.
2. **sv-transpolyporter**: the trap's proximity cadence (the cooldown `data5` or 4 s) and the 8 s stay; the landings are open
   ground (no guard, no hostile within 23 yd); whether a `spell_target_condition` filters the trap's explicit target on a wip
   world (D3's wip check); a GM command that prints a gameobject's AI (if any) for a world proof.
3. **sv-heart-of-hakkar**: the timeline (p6 about rew+15, p7 about p6+2); `FollowUnit` on Molthor (faction 1574, neutral); the
   radius of 24425 (index 12, read as about 100 yd from the DBC, unverified) and One's distance from the three Yojamba emitters;
   whether the summoned GOs at Booty Bay load their grid; whether `gone` / `seen 14875` reach One from point 6 (65 yd).
4. **sv-stranglethorn-fever**: the wave times; Unbagwa's survival without the FALLBACK; the gorillas' path from the apes' spot;
   hostiles near Unbagwa's camp (lesson (f)); the Heart of Mokk loot with 348 in the log.
5. **benilla texts**: 10473, 10474, 10537, the apes' yell, the quest titles and the combat-log line of the buff are assumptions
   until the first run records them.
6. **GM visibility**: under `.gm on` the client is sent unspawned objects (`GameObject.cpp:1278-1284`); every `seen` / `gone`
   check comes 2 s after `.gm off`.
7. **ResetEscort**: `ScriptedEscortAI.cpp:343` teleports home with the right axes on fork/1181dev (fixed by 04b0c6e94); worlds built
   from older cores pass X as Z there. No card judges the lost check (H18 U); a core note only, not planned around. A second
   slip stands in the same file: `:574` `GetPosition(fPosX, fPosY, fPosY)` reads Z into Y (only after a fight 1000 yd away).

## 8. Coverage check (Opus, 2026-11-14)

The plan covers every mechanic of the module: 33 M rows, 32 of them read by the four cards and W1 by the lab; every E and U row has
its reason in section 3.

### 8.1 Every row to its card

| Card | Rows |
|---|---|
| sv-yenniku | W2, Y1, Y2, Y4, Q1, Q2 (Y3 shot) |
| sv-transpolyporter | T1, T2, T3, T4 |
| sv-heart-of-hakkar | W2, H1, H2, H3, H5, H6, H7, H8, H9, H10, H12, H13, H14, H16, H17 (H4 shot, H11 recorded) |
| sv-stranglethorn-fever | W2, F1, F2, F3, F4, F5, F6, F7, Q3 |
| 230 | W1 |

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/sv-module`); none changes what a card judges. Each needs a
decision before any change (the C++ is the reference until proven wrong); R1 copies the C++ as it is unless DECISIONS 7 says
otherwise.

1. **Low.** `sv:604-626`: the wave's count is set (3, 5, 6) before its summons; a failed `SummonCreature` leaves the count
   above 0 for good: no more waves, no reset, the quest giver flag stays off until Unbagwa dies and respawns (349 cannot be
   turned in, 348 cannot be finished meanwhile). Fix: count only the summons that took.
2. **Low.** `sv:288-300`: Molthor's hook returns true for every quest he ends, so the `CompleteScript` of 8182 (0 today) or of
   any later quest of his is skipped on a C++ world. Fix: return true only for 8183 and only when the escort started.
3. **Low.** `sv:294-297`: 10473 is said whether `Start` took or not; a reward while he fights or escorts
   (`ScriptedEscortAI.cpp:470-476`) gives the quest and the line, and no event. Fix: say it only when the escort state is set
   after `Start`.
4. **Low.** `sv:201-205` with `ScriptedEscortAI.cpp:197-212`: a fight during the pause at point 7 ends in `Reset()`, which zeroes
   the timer and the phase: he stays paused and kneeling, npc flags 0, no yell, no emitters; nobody can turn 8183 in until the
   escort's player goes 100 yd away (the lost check). Fix: keep the phase across an evade while paused (save and restore it in
   `Reset`, or resume in `JustReachedHome`).
5. **Low.** `sv:226-245`: the emitters need the escort's player on the map (`GetPlayerForEscort`); if he logged out or left
   before p7+20 s, nobody in Yojamba or Booty Bay gets Spirit of Zandalar. Fix: use the object with Molthor (or no user) when the
   player is gone; the spell is an area spell and does not use its unit target.
6. **Trivial.** `sv:239-243`: the owner cleared and put back around `Use` (`// FIXME`): it works, but only because the cast goes
   out within `Use`. Fix: summon unowned (`SummonGameObject(..., attach = false)`).
7. **Trivial.** `sv:637-646`: Unbagwa's hook `static_cast`s the AI with no check (Molthor's uses `dynamic_cast`). Fix: the same
   check.
8. **Trivial.** The apes' yell is a `#define` literal: no `broadcast_text`, no locale, no TALK id. Fix: a text row and
   `MonsterYell(id)` (R1's 4900001 can serve both).
9. **Trivial.** `sv:17-26`: the header names quest 592 and `mob_yenniku` only. Fix: list the seven names.
10. **Trivial.** `sv:102-142`, `sv:665-670`: Kryll is dead code (no registration, no DB name). Fix: delete it, or register it
    with a creature that carries the name.
11. **Doc.** `rd`: "unloaded ... the core gives the creatures their `ai_name`", but every unit of the module except Yenniku has
    `ai_name` '' and no rows. Fix: say that the rows of R1 carry them.

Core notes (not counted): `ScriptedEscortAI.cpp:343` (right on 1181dev, X as Z in older cores) and `:574` (7.7).

**Rows defects:**
- **R1 high**: Unbagwa's event has no rows: Mokk the Savage never appears, so quest 348 can never be completed on a rows world
  (D12, D13).
- **R1 medium**: Molthor's 8183 event has no rows: no run, no ritual, no Spirit of Zandalar (D4-D11); 8183 itself is still
  rewarded.
- **R1 low**: the pads have no item gate: anyone, GMs included, who steps within 2 yd is teleported (D3).
- **Trivial**: Yenniku's emote after an evade inside the 60 s (D1).

**R1, the rows package plan** (one package `sv-rows`, `sql/wip_updates/` with its README and an Opus GO review; every statement
guarded by `WHERE EXISTS (SELECT 1 FROM creature_template WHERE entry = N AND script_name = '<the module's name>')` or the
gameobject's equivalent, so a world with other names is untouched; no task ids in any SQL comment). Ids: the block
**4900001-4900099**, reserved for Stranglethorn Vale. Checked: `git grep` of `\b4900(0[0-9][0-9]|100)\b` over `sql`, `modules`
and `src` on fork/1181dev finds nothing (the nearest are Onyxia's Lair's texts 4901801-4901806); every id is at most 16777215; no
other `test-cases/*/SHEET.md` on fork/tc/cards-new-way claims a 49000xx id (the claimed blocks of the brief: Loch Modan
3800001-, Ashenvale 3310001-, Winterspring 6180001-, Arathi 4500001-, Teldrassil 3568001-, Thunder Bluff 3057001-, Undercity
1018101-, Western Plaguelands 2800001-, Westfall 5400001-, Searing Gorge 5100001-, Ironforge 5200001-, Durotar 1400001-,
Moonwhisper Coast 6300001-, Wetlands 1150001-, Thousand Needles 4000001-, Burning Steppes 4600001-, Northwind 4800001-; none
overlaps). The quest scripts go under the quest ids, not the block: `quest_end_scripts` 349 and 8183, each checked free (no
row today in base or any update).

1. **Text**: `broadcast_text` 4900001 = "Get ready everyone! Here come de apes!" (yell, type 1).
2. **Conditions** 4900002-4900019: Unbagwa's state in object data (event on, attackers 0, wave above 3, the reset flag; by
   CONDITION_OBJECT_DATA 71 on the numbers SET_OBJECT_DATA 114 keeps), the summon alive (46), Molthor escorting (not
   HAS_FLAG questgiver), in combat (43), the escort lost (CONDITION_ESCORT 25 on the remembered player, 100 yd), the remembered
   player in combat (43, for D9). The pads reuse condition 36.
3. **The pads (D3)**: `spell_target_condition` (11362, its teleport effect, 36) and (11409, its teleport effect, 36).
4. **Yenniku (D1)**: one `creature_ai_events` row for 2530 (evade, in phase 1) -> FIELD_SET 148 = 0; `r150` otherwise kept.
5. **Unbagwa (D12, D13)**: `quest_template.CompleteScript` 349 = 349; `quest_end_scripts` 349: the yell 4900001, the quest giver
   flag off, SET_FACTION 113 (no restore flags), the data (event on, wave 1, attackers 0, no reset), the wave start after 10 s.
   `ai_name` 'EventAI' for 1449. Events: summoned unit (17) -> ADD_THREAT 5 from Unbagwa and the summon's ATTACK_START on him;
   summon died (25, event on) -> attackers - 1, then at 0 either the reset (wave above 3 or the reset flag) or the next wave
   10 s later; summon despawned (26, event on, the summon alive) -> the reset flag, attackers - 1, at 0 the reset; spawned
   (11, at a respawn) -> the reset. The waves are generic scripts 4900040-4900049: the count set first (3, 5, 6, as the C++,
   item 1), then the summons (1511; the last 1516 in wave 2, 1514 in wave 3) at the apes' spot in a 3 yd box, despawn type
   timed-or-dead 180 s. The reset script: the quest giver flag back, the temporary faction cleared, the data cleared.
6. **Molthor (D4, D7, D8, D9, D10, D11)**: `quest_template.CompleteScript` 8183 = 8183; `quest_end_scripts` 8183: TALK 10473 first
   (D10), then end on in combat or npc flags 0; REMEMBER_UNIT the player (slot 0); npc flags to 0; SET_RUN 1; START_WAYPOINTS
   from `creature_movement_template` 14875 with the 2.5 s initial delay. `creature_movement_template` 14875: the 13 points of
   `swp` as they are (wait 2000 at 6), point 7 with a 25 s wait and its script (kneel, 10474, TEMP_SUMMON 15069 at the Heart's
   spot timed-or-dead 30 s; +20 s the shout emote, TALK 10537 as a zone yell, the five emitters (D6, D11); +25 s stand and run),
   point 13 with its script (the quest giver flag, DESPAWN_CREATURE then RESPAWN_CREATURE in the same step time, D7; the
   remembered unit cleared). `ai_name` 'EventAI' for 14875; events: the lost check (D8) and the assist (D9) while his flags are 0.
7. **The Heart (D5)**: `ai_name` 'EventAI' for 15069; spawned -> CAST 24202 and 24203 on itself (triggered), SUMMON_OBJECT
   180402 at itself (30 s), four TEMP_SUMMON 15080 at the four spots, timed 30 s, each with the servant script; +13 s CAST 24215
   and 24204 (triggered), DESPAWN_CREATURE 2000 ms. The servant script: the gossip flag off, CAST 24602 and 24217 on itself
   (triggered), then one of two delays (25.5 or 26.5 s, START_SCRIPT with two ids at 50 %) and CAST 24221 (not triggered).
   The static servants are untouched (no `ai_name` change for 15080).
8. **Pat's Hellfire Guy (D5)**: `ai_name` 'EventAI' for 15073; spawned -> +2 s CAST 24207 on itself (not triggered).
9. **Open, not in R1 until settled** (open items):
   - D6, **core needed**: SUMMON_OBJECT `datalong4` 2 = summon with no owner and let the source use it. Until it exists, R1
     leaves the emitter steps out and H14 stays expect-failed on i3 / w1.
   - D9, **rows-only if** ASSIST_UNIT on the remembered player attacks his attacker (wip check); else core needed: an ASSIST_UNIT
     mode "attack whoever attacks the target".
   - D3 and D7 are rows-only fixes with a wip check each; if a check fails, the smallest core change named in 1.9 applies.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | Y1 on "Faction: 28." after the gem; Y2 on Yenniku still in combat; Y4 on no return; T1 / T3 on no teleport; T2 / T4 on a teleport (rows today); H1 on no 10473; H2 on "npcFlags: 3."; H3 on no stop at point 6; H5-H13 on a missing `seen` / `gone` / line; H14 on no buff (rows today and D6); H16 / H17 on no despawn, no seen, or flags not 3; F1-F7 on a missing line, a wrong faction or flag, fewer `seen`; Q1-Q3 on a missing item or reward |
| 2. GM-set vs played | played: the accepts, the gem, the item start of 8183, the follow, the walks onto the pads, the fights, the loot, the turn-ins; GM-set: the hops, god mode, the reads, `.additem` (9173, 19802, 2799), `.unaura`, the FALLBACK `.aoedamage` |
| 3. places a player cannot reach | none: the pads, Yojamba Isle and Unbagwa's camp are open ground |
| 4. which world | `.npc aiinfo` class of the subject (W2) in three cards; sv-transpolyporter records the world name and leans on W1 (7.2) |
| 5. shortcut kills | none planned; the named FALLBACK `.aoedamage` in the waves, its count recorded |
| 6. anchored windows | `g`, `st`, `rew`, `p6`, `p7`, `w1`, `k1`, `k2`, `k3`, each set by the act and inside its step; clock windows only where a mode may stay silent (no `wait_for`) |
| 7. scaled | none: the full waits, the full path and the full waves are played |
| 8. what the card does not see | the E and U rows (section 3); the kneel and the stun emote (shots); the Booty Bay emitters (DECISIONS 3); items 1-11 |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("Script not found" on a rows world is the boot's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-stranglethorn-vale/`, `rows:<stamp of sv-rows>`, `trt:crates/trt/` |
| 11. Setup does only its subject | one hop per subject, the item or quest the subject needs, `.unaura 24425` (the card's own read), the W2 reads; no clear |
| 12. the lead's faction | Orko for the Horde quests and the Horde item's pads, One for the neutral quests (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead factions.
   - Default: **Orko** for sv-yenniku and sv-transpolyporter, **One** for sv-heart-of-hakkar and sv-stranglethorn-fever (4.1).
   - Alternative: One for sv-transpolyporter (the pads are neutral and the card gives 9173 by `.additem` anyway).
2. The emitters on rows (D6).
   - Default: add SUMMON_OBJECT `datalong4` 2 (summon with no owner, then the source uses it) to the core as a generic command;
     R1 uses it; H14 stays expect-failed on i3 / w1 until then.
   - Alternative: also fix the module's FIXME the same way (item 6), so both sides summon an unowned emitter by the same rule.
3. The Booty Bay emitters (H15).
   - Default: U (One alone; the Booty Bay spots run the same loop as Yojamba's).
   - Alternative: Pali parked between the two Booty Bay spots reads "You gain Spirit of Zandalar." in the same window (One with
     Pali, neutral content).
4. The lost check (H18, D8).
   - Default: U on cards, copied by R1.
   - Alternative: a short second card sv-heart-lost: One runs 110 yd from Molthor during the run; read `gone` / `seen 14875` and
     "npcFlags: 3." at his spawn.
5. Molthor's end of line on rows (D7).
   - Default: DESPAWN_CREATURE then RESPAWN_CREATURE in the same step time, with a wip check.
   - Alternative: a DESPAWN_CREATURE flag "respawn at once" in the core now.
6. The pause at point 7 after a fight (item 4, D18).
   - Default: fix the module (keep the phase across the evade) and R1 copies the fixed behaviour (its delayed point script runs
     on).
   - Alternative: leave the module as it is and make R1 end its point script on an evade during the pause, so both stall alike.
7. Module defects 1-3 and 5-11.
   - Default: notes; R1 copies the C++ as it is (the count set before the summons, 10473 on a refused start, the emitters gated
     on the player); the cards never meet them.
   - Alternative: fix items 1, 2, 3 and 5 in the module and copy each fix to R1 in the same package.
8. The apes' yell (D13, item 8).
   - Default: R1 adds `broadcast_text` 4900001 with the same words; the module keeps its literal.
   - Alternative: the module yells text 4900001 as well (item 8 fixed), so both read one row.

## Counts

58 mechanic rows: M 33, E 10, U 15. 32 of the 33 M are read by a card; W1 has none (a log read).

| Class | Rows |
|---|---|
| M (33) | W1, W2, Y1, Y2, Y4, T1, T2, T3, T4, H1, H2, H3, H5, H6, H7, H8, H9, H10, H12, H13, H14, H16, H17, F1, F2, F3, F4, F5, F6, F7, Q1, Q2, Q3 |
| E (10) | Y6, K1, T5, T6, H21, H22, F10, Q4, Q5, Q6 |
| U (15) | W3, Y3, Y5, Y7, H4, H11, H15, H18, H19, H20, H23, H24, F8, F9, F11 |

D: 18:

| Class | Count | D |
|---|---|---|
| rows wrong | 10 | D1, D3, D4, D5, D7, D8, D10, D11, D12, D13 |
| open | 2 | D6 (core needed), D9 (rows-only if the wip check holds, else core needed) |
| module wrong | 1 | D18 |
| equal on both | 5 | D2, D14, D15, D16, D17 |

Module defects: 11 items: low 5 (items 1-5), trivial 5 (items 6-10), doc 1 (item 11); plus two core notes (not counted). Rows
defects: 4 (R1 high, R1 medium, R1 low, trivial). Rows wip: **needed** (R1, one package `sv-rows`, ids 4900001-4900099, quest end
scripts 349 and 8183).

Old cards: none of the module's; the Zul'Gurub, Booty Bay and number-coincidence hits are kept (section 2).

Open checks: 11 (6.1-6.11).

New cards: 4:

| Folder | Card | Lead |
|---|---|---|
| `Saving-Yenniku` | sv-yenniku | Orko |
| `Transpolyporter` | sv-transpolyporter | Orko |
| `The-Heart-of-Hakkar` | sv-heart-of-hakkar | One |
| `Stranglethorn-Fever` | sv-stranglethorn-fever | One |
