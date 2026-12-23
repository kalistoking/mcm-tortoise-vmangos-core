# Durotar (map 1, zone 14): the audit sheet

Opus 5.5, 2026-11-14 (the coverage check of the zone module). Same structure as `test-cases/Loch-Modan/SHEET.md`,
`test-cases/Silverpine-Forest/SHEET.md` and `test-cases/Thunder-Bluff/SHEET.md`, with the lessons of their `REVIEW-cards.md`. The
owner’s rule of 2026-11-02: a zone is done like a dungeon, by its module and not by the flat cards; measure the C++ first, then
make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (PE3, DN9 ...)
are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.7.

It covers the whole module `modules/mod-zone-durotar`: **three registered names**, all legacy named scripts (`du:426-446`), all in
the Valley of Trials (the Horde start of orcs and trolls):
- `LazyPeons` (Lazy Peon 10556, 14 spawns): a `ScriptedAI` (`du:56-182`) with a dummy-effect hook (`du:184-194`) for quest 5441
  "Lazy Peons". A peon sleeps (aura 17743); a player's Foreman's Blackjack (spell 19938) on a sleeping peon gives one "Peons Awoken"
  credit; 3 s later the peon is awake, 2 s later it says one of two lines and walks to the nearest lumber pile, chops wood for 120 s,
  walks home and sleeps again.
- `npc_den_commander` (Den Commander 160102, Den Archer Commander 160105): a `ScriptedAI` (`du:202-304`). The commander walks a loop
  of three points by the training ground, saying one line at each and waiting 10 s; the archer commander says two lines every 25-60
  s. Both are made unselectable.
- `npc_den_recruit` (Den Trainees 160100, 160101, 160103): a `ScriptedAI` (`du:311-419`). The trainees are unselectable and rooted;
  each melee trainee attacks the trainee of the other faction within 3 yd (four sparring pairs), all of them play a cry, roar or
  laugh now and then, and the two archer trainees shoot an invisible target 160104 every 1-5 s.

With them, the base data those hooks lean on: the templates and spawns, the 14 lumber piles 175784, quest 5441 and its giver Foreman
Thazz'ril 11378, the blackjack 16114, the spells 19938 / 17743 / 2480, the texts, the factions 29 / 40 / 85 / 1074, and the rows
credit for 19938 that an earlier rows update added (`r6`).

**Count:** 34 mechanic rows: M 21, E 9, U 4 (20 M read by a new card; W1 is a log read for the lab). **Cards: 2** new (`du-` prefix):
du-peons and du-den. One old card touches the module (`zone-quest-peon`, keep until du-peons is green on both modes, then delete).
**Rows today** (fork/1181dev **cd020242e**, the base world and every dated update): every unit of the module has `ai_name` '' (the
peon `ReactorAI` by its NO_AGGRO flag, the Den units `AggressorAI`, the commanders `ReactorAI`), no auras, no `creature_ai_events`,
no movement rows and no script rows; the only rows are `r6`'s credit for 19938 (`spell_scripts` 19938, KILL_CREDIT under condition
9420012 "the target sleeps"), which needs a sleeping peon. On a rows world **no peon ever sleeps, so quest 5441 can never be
completed**; the Den is a silent, still crowd, and **the faction-40 trainees are hostile to every player** at the Horde start (a level
1 walks into their 18 yd aggro; nothing makes them unselectable). **A rows wip package is needed** (R1, section 8.2; the free id block
**1400001-1400099**, the zone id 14 times 100000). **D: 14** (module wrong 0, rows wrong 9, open 2, accepted 0, equal on both 3).
**Module defects: 8 items** (low 3, trivial 3, doc 2). **Rows defects: 2** (both high, both R1). **Lead faction (4.1):** both cards
play **Orko**, the level 60 Orc Warrior (Horde, alone): quest 5441 is Horde only (`RequiredRaces` 434), Thazz'ril and the peons are
Orgrimmar's (faction 29), and the Den is the orc start.

Research only: no run, no MySQL, no lab, no trt.exe. Live-only facts are open checks in section 6; lab questions in section 7.
Sources:

- **C++** = `modules/mod-zone-durotar/` on fork/1181dev **cd020242e** (the module's last commit **bfc12d0a1**), read by `git show`.
  This worktree is tc/du-sheet off fork tc/cards-new-way. 448 + 22 lines of C++, the README and the conf:
  - `du` = `src/durotar.cpp` (448):
    - header `du:20-25` (`SDComment: Quest support: Lazy peons`); the enum `du:33-44`: `QUEST_LAZY_PEONS` 5441,
      `GO_LUMBERPILE` 175784, `SPELL_BUFF_SLEEP` 17743, `SPELL_AWAKEN_PEON` 19938, `SAY_SPELL_HIT` -1000600, `SAY_SPELL_HIT2`
      -1000601, `LAZY_PEON_ENTRY` 10556, `EMOTE_WORKING` 234, `WORKING_DURATION` 120000; the states `du:46-54` (SLEEPING, WAKEUP,
      START_MOVING_TO_LUMBERPILE, MOVING_TO_LUMBERPILE, WORKING, MOVING_BACK).
    - `struct LazyPeonAI` `du:56-182`:
      - the constructor `du:58-66`: state SLEEPING, the wake timer 3000, the move timer 2000; `Reset` is empty (`du:79`).
      - `SpellHit` `du:81-91`: 19938 on a 10556 that has 17743 -> the caster kept, state WAKEUP.
      - `UpdateAI` `du:93-160`: SLEEPING casts 17743 on itself whenever it is missing (`du:96-100`); WAKEUP: after 3 s the aura
        removed, START_MOVING with 2 s (`du:113-123`); START_MOVING (`du:124-155`): the nearest 175784 within 20 yd, `SetWalk(true)`,
        `MovePoint(1, contact point, MOVE_PATHFINDING)`; then, if the player is on the map, 50/50 `DoScriptText(-1000600, peon,
        player)` or `DoScriptText(-1000601, peon)`; the state becomes MOVING_TO_LUMBERPILE **whether or not a pile was found**.
        WORKING: after 120 s the emote state 0 and `MovePoint(1, home)` (`du:101-112`).
      - `MovementInform` `du:162-181`: point 1 while MOVING_TO -> WORKING, facing the pile, emote state 234 (chop wood), 120 s;
        otherwise (MOVING_BACK) -> SLEEPING and a cast of 17743.
    - `peon_wake_up` `du:184-194` (`pEffectDummyCreature`): 19938 effect 0 on a 10556 with 17743 and a player caster ->
      `KilledMonsterCredit(10556)`.
    - `struct npc_den_commanderAI` `du:202-304`: the constructor sets `UNIT_FLAG_NOT_SELECTABLE` (`du:208`); `Reset` sets both
      timers to 1 s. For 160102 (`du:229-272`): three cases, each `MonsterMoveWithSpeed(x, y, z, 0, 2, MOVE_WALK)` re-issued on every
      update until `GetPositionX() == x` exactly; then the say and 10 s: (-580.90, -4305.14, 38.91) 66162; (-576.38, -4297.83, 39.17)
      66160; (-571.19, -4288.76, 39.18) `SetOrientation(5.59)` and 66161, back to the first. The else branch `du:273-274` lets the
      first timer run below zero on 160105. For 160105 (`du:276-302`): case 0 says 66158 and sets 5-15 s **with no break**, so case
      1 says 66159 in the same update and sets 25-60 s.
    - `struct npc_den_recruitAI` `du:311-419`: the constructor sets `UNIT_FLAG_NOT_SELECTABLE` and `SetRooted(true)` (`du:315-316`).
      The first timer (1 s after spawn or reset): case 0 `du:341-364`: a 160100 finds the nearest living 160101 within 3 yd, adds
      5000 threat and `AttackStart`; with no break it falls into the 160101 search (it finds itself, refused by `Unit::Attack`); a
      160101 finds the nearest 160100 within 3 yd the same way; then (no break) case 1 `du:365-393`: 50 % a one-shot emote 18 (cry),
      15 (roar) or 11 (laugh); at 20 % health or less `SetFullHealth`; next in 10-30 s (case 1 only from then, until a reset).
      `DoMeleeAttackIfReady` every update (`du:399`). The second timer, 160103 only (`du:401-414`): the nearest living 160104
      within 20 yd, 5000 threat, `CastSpell(2480 Shoot Bow)`; next in 1-5 s.
    - `AddSC_durotar` `du:426-446`: "LazyPeons" (`GetAI`, `pEffectDummyCreature`), "npc_den_commander", "npc_den_recruit".
  - `ldr` = `src/mod_zone_durotar_loader.cpp` (22): reads `mod-zone-durotar.Enable` (default true); logs "[mod-zone-durotar]
    disabled by mod-zone-durotar.Enable -- no script registered" or "[mod-zone-durotar] Durotar's scripts registered from the module".
  - `conf/mod-zone-durotar.conf.dist`: `mod-zone-durotar.Enable = 1`. `README.md`: local only, taken from
    `src/scripts/world/durotar.cpp`; "the core gives the creatures their `ai_name`" when it is not loaded (item 8).
- **Core** (fork/1181dev): `CreatureAISelector.cpp:44-46` (the script AI first; with `ai_name` '' the permit check: `AggressorAI`, or
  `ReactorAI` under NO_AGGRO); `Creature.cpp:2533-2550` (`CanInitiateAttack` false under NOT_SELECTABLE or NO_AGGRO);
  `Creature.cpp:2070` (`GetAttackDistance`: detection less the level gap, floored at min(detection, 5)); `Unit.cpp:5104-5133`
  (`Unit::Attack` refuses itself, the dead, a GM, an evading creature; no faction check); `ThreatManager.cpp:435-437` (no self
  threat); `Object.cpp:2739`, `GridNotifiers.h:1224-1241` (`FindNearestCreature` does not exclude the searcher); `Object.cpp:
  3103-3164` (`PMonsterSay`: the broadcast text as a monster say, LANG_UNIVERSAL, say range); `ScriptMgr.cpp:5687+` (`DoScriptText`,
  negative ids from `script_texts`); `Unit.cpp:10688-10714` (`MonsterMoveWithSpeed`: `MOVE_WALK` is the `UnitMoveType` 0 of
  `UnitDefines.h:24`, read as spline options 0: no walk flag, no path, the final facing the passed 0); `Unit.cpp:2020`
  (`HandleEmote`: a state emote sets `UNIT_NPC_EMOTESTATE`); `CreatureDefines` flags_extra (NO_AGGRO 0x2, SUMMON_GUARD 0x8, INVISIBLE
  0x80 "always invisible for player", CHASE_GEN_NO_BACKING 0x8000, PVP 0x80000); `ScriptMgr.h` command ids; `Commands.cpp:4276`
  (`.quest status`); `GameObject.cpp:1278-1284` (a GM is sent unspawned objects).
- **Rows** = the base world `sql/base/tw_world_*.sql` and every dated update in `sql/database_updates/world/` on fork/1181dev, read as
  files:
  - `w0510` = `20260510092659_world.sql` (the latest whole `creature_template`): 10556 `:8614` (level 4, 95 hp, faction 29,
    unit_flags 512, walk 1, detection 18, flags_extra 10 = NO_AGGRO + SUMMON_GUARD, no auras, `ai_name` '', 'LazyPeons'); 160100
    `:14634` (Den Trainee, level 1-3, 165286 hp, faction 85, base attack 4000, damage multiplier 1.1, equipment 15616 (2183 / 10612),
    detection 18, unit_flags 0, flags_extra 0, '', 'npc_den_recruit'); 160101 `:14635` (the same, faction 40); 160102 `:14636` (Den
    Commander, level 60, 3357 hp, faction 1074, npc_flags 3, unit_flags 4096, flags_extra 524290 = PVP + NO_AGGRO, gossip menu 0,
    equipment 15350, '', 'npc_den_commander'); 160103 `:14637` (Den Trainee, faction 40, detection 1, ranged attack 10000,
    equipment 15618 = ranged 5260, '', 'npc_den_recruit'); 160104 `:14638` (Invis Target, faction 85, flags_extra 32898 = INVISIBLE +
    NO_AGGRO + CHASE_GEN_NO_BACKING, no script); 160105 `:14639` (Den Archer Commander, as 160102 with equipment 15618). Foreman
    Thazz'ril 11378 `:9018` (faction 29, quest giver, `EventAI`). No later update names any of them.
  - `cre` = `tw_world_creature.sql:59-61` (map 1; no update moves them): the 14 Lazy Peons and their nearest pile (2D):

    | Peon guid | Spot | Nearest pile (guid, yd) | Respawn |
    |---|---|---|---|
    | 7376 | -498.713 -4456.25 | 12461, 6.5 | 300 s |
    | 7375 | -263.542 -4143.64 | 12459, 8.7 | 300 s |
    | 7374 | -628.478 -4340.70 | 12516, 9.8 | 300 s |
    | 7373 | -773.458 -4201.37 | 12329, 3.8 | 300 s |
    | 7372 | -214.149 -4220.71 | 12518, 11.7 | 300 s |
    | 6527 | -753.618 -4143.19 | 12460, 4.1 | 300 s |
    | 6526 | -371.838 -4015.88 | 12343, 3.3 | 300 s |
    | 6525 | -758.539 -4324.67 | 12517, 4.7 | 300 s |
    | 6524 | -636.336 -4477.29 | 12293, 12.4 | 300 s |
    | 6523 | -321.195 -4126.73 | 12299, 7.3 | 300 s |
    | 3347 | -231.575 -4452.83 | 12301, 4.4 | 300 s |
    | 3346 | -334.475 -4439.37 | 12249, 11.8 | 300 s |
    | 3345 | -227.913 -4277.76 | 12462, 1.0 | 300 s |
    | **2555967** | -493.038 -4376.11 | **12458, 24.7 (beyond 20 yd)** | **25 s** |

    The Den (respawns 300-600 s): commander 2561802 (-570.849 -4288.16, o 4.13); archer commander 2561837 (-572.226 -4321.16);
    160100 at 2561807 (-573.223 -4298.62), 2561812 (-568.288 -4294.66), 2561825 (-576.89 -4306.04), 2561822 (-567.465 -4289.81);
    160101 at 2561808 (-571.656 -4297.26), 2561804 (-568.102 -4292.8), 2561826 (-575.806 -4302.63), 2561821 (-567.062 -4287.25);
    160103 at 2561834 (-575.198 -4313.78), 2561833 (-575.205 -4317.28); 160104 at 2561836 (-562.8 -4313.6), 2561831 (-562.737
    -4317.31). Foreman Thazz'ril 3427 (-611.587 -4322.08 40.09, respawn 30 s).
  - `gob` = `tw_world_gameobject.sql:57`: the 14 piles 175784 (type 5, faction 114, size 1.5, no script, respawn 900): 12518, 12517,
    12516, 12462, 12461, 12460, 12459, 12458 (-517.744 -4376.21), 12343, 12329, 12301, 12299, 12293, 12249.
  - `w0507` = `20260507165648_world.sql:3485`: quest 5441 "Lazy Peons": `Method` 2, zone 363, MinLevel 3, QuestLevel 4,
    `RequiredRaces` 434 (the Horde races), `SrcItem` 16114 x1, `ReqItem` 16114 x1 (the blackjack goes back), `ReqCreatureOrGOId1`
    10556 x5 "Peons Awoken", no PrevQuest, next in chain 6394 "Thazz'ril's Pick" (its `PrevQuestId` 5441), reputation Orgrimmar
    +150, 445 XP, no start or complete script.
  - `rel` = `20260507184157_world.sql:2950-2951`, `:9064-9065`: 11378 gives and ends 5441.
  - `itm` = `20260505222630_world.sql:11399`: item 16114 Foreman's Blackjack: spell 19938 on use, 5000 ms cooldown, max 1, bonding 4.
  - `spl` = `tw_world_spell_template.sql`: 19938 Awaken Peon `:15654` (effect 0 DUMMY, target 25 any unit, range index 2 = combat
    range); 17743 Peon Sleeping `:13830` (aura 26 MOD_ROOT on self, visual 4762, a 120 s duration read live in
    `test-cases/LEAD-FACTION-REVIEW.md`); 2480 Shoot Bow `:2041` (effect 58, target 6 enemy, range index 74).
  - `r6` = `20261020190500_world.sql` (the zone quest dummies update, ids 9420001-9420099, spec `docs/zone-quest-dummies-card6.md`
    section 3.3): 19938 effect 1 = 77 (SCRIPT_EFFECT) on target 25; `spell_scripts` 19938 = KILL_CREDIT 8 of 10556 under condition
    9420012 = AND(9420003 "the target is 10556", 9420004 "the target has 17743", 9420001 "no script loaded on it", reversed); the
    template update `auras = '17743'` for 10556 is left commented as an owner decision. So on a C++ world the row stands down, and
    on a rows world it never fires (no peon has 17743).
  - `bt` = `tw_world_broadcast_text.sql:50` (language 0, say): 66158 "Lok-Narash! Arms steady! Shoot!", 66159 "The night elves are
    quick. Shoot ahead of their movements!", 66160 "My den mother hits harder than that!", 66161 "Harder! The Alliance won't be so
    forgiving!", 66162 "Brace for the attack! Watch your enemy's movement!".
  - `st` = `tw_world_script_texts.sql:52` (type 0 say, language 1 Orcish): -1000600 "Ow! Ok, I'll get back to work, $N!", -1000601
    "Sleepy... so sleepy...".
  - `fac` = `tw_world_faction_template.sql:51`: 29 (Orgrimmar, our mask 4, hostile 2), 40 (faction 34, our 8 = monster, hostile 1 =
    every player), 85 (Orgrimmar, our 5, hostile 10: Alliance and monsters), 1074 (Orgrimmar, our 4, hostile 2), 114 (an object
    faction). So 40 and 85 are mutually hostile, and 40 is hostile to every player.
- `g1` = `docs/audit-20e/g1.md` on fork/1181dev: L5 (the archer commander's missing break) and L6 (the peon with no pile stuck
  awake) are already reported there; items 1 and 2 cite them.
- Nothing else names the module's units in `creature_movement_template`, `creature_ai_events`, `creature_spells`, `generic_scripts`,
  `gossip_menu`, `sql/d6` or `sql/wip_updates` (grep of fork/1181dev).
- **Free ids:** no 7-digit `14000xx` in fork/1181dev `sql/`, `modules/` or `src/` (`git grep -E "\b14000[0-9]{2}\b"`: 0 hits), and
  no `test-cases/*/SHEET.md` on fork/tc/cards-new-way claims an id from 1400000 to 1409999.

## 1. Inventory

### 1.1 Units, texts, quests (map 1)

| Entry | Name | Facts | Spawns | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 10556 | Lazy Peon | 4, 95 hp, faction 29, NO_AGGRO (`w0510:8614`) | 14 (`cre`), one of them with no pile in reach | `LazyPeonAI` (`du:56-182`) | `ReactorAI` (NO_AGGRO, `ai_name` '') |
| 160100 | Den Trainee (melee) | 1-3, 165286 hp, faction 85 | 4 | `npc_den_recruitAI` (`du:311-419`) | `AggressorAI` |
| 160101 | Den Trainee (melee) | the same, faction 40 (hostile to players) | 4 | `npc_den_recruitAI` | `AggressorAI` |
| 160103 | Den Trainee (archer) | faction 40, detection 1, a bow (15618) | 2 | `npc_den_recruitAI` | `AggressorAI` |
| 160104 | Invis Target | faction 85, INVISIBLE + NO_AGGRO, no script | 2 | `ReactorAI` | the same |
| 160102 | Den Commander | 60, faction 1074, npc_flags 3, NO_AGGRO | 1 | `npc_den_commanderAI` (`du:202-304`) | `ReactorAI` |
| 160105 | Den Archer Commander | as 160102, a bow | 1 | `npc_den_commanderAI` | `ReactorAI` |
| 11378 | Foreman Thazz'ril | giver and ender of 5441, `EventAI` | 3427 | `CreatureEventAI` | the same |
| 175784 (object) | Lumber Pile | type 5, no script | 14 (`gob`) | | |
| 5441 (quest) | Lazy Peons | Horde only, 5 credits of 10556 | | credit by `du:184-194` | `r6`'s credit row, never met |
| -1000600, -1000601 (texts) | the peon's two lines | Orcish | | `du:148-154` | none |
| 66158-66162 (texts) | the commanders' lines | universal | | `du:229-302` | none |

No other creature, object, quest, trigger or event of the zone is named by the module. Durotar's other scripted content (Sen'jin,
Razor Hill, Echo Isles, Tiragarde Keep) has no C++ in this module.

### 1.2 The way in and the way

- **Thazz'ril and the near peon:** Foreman Thazz'ril 3427 stands at -611.6 -4322.1 in the Valley of Trials; Lazy Peon 7374 sleeps
  25 yd south-west of him (-628.5 -4340.7), its pile 12516 9.8 yd back towards Thazz'ril. A Mottled Boar 3098 (level 1, detection
  12, so 5 yd for a level 60) stands 22.6 yd beyond the peon (10374, -647.3 -4353.3); Orko walks to the peon from Thazz'ril's side
  and stays on the pile's side (about 25 yd from the boar).
- **The four other peons for the quest:** 6525 (130 yd west), 6524 (137 yd south), 7376 (139 yd east) and 2555967 (81 yd north of
  7376; no pile in reach, item 1). They are spread over boar and scorpid ground; the card reaches each by a GM hop (`.go creature`)
  in place of a 100-140 yd walk (DECISIONS 9).
- **The Den** is the training ground 45 yd east of Thazz'ril. The stand point **S = (-585.0, -4305.0)** (z from the map; lab point
  1) is within say range (25 yd) of all three commander points (4.1, 11.6 and 21.3 yd) and of the archer commander (20.6 yd); 9.5 yd
  from the nearest faction-40 trainee 2561826, 13.2 yd from the nearest archer, 7.2 yd from the Mysterious Stranger 81030 (another
  module's NPC, friendly faction 35, not this module's). Two Den Grunts 5952 (level 55, faction 85) stand 31 and 39 yd north of the
  Den centre. From S the commander walks past at 4 yd (he is friendly and NO_AGGRO).
- **The way from the peon to the Den:** 7374 to S is 56 yd over open ground (north-east, past Thazz'ril); a played walk.
- **The pass leg** (du-den Pass): from S to **E = (-578.5, -4302.0)**, 2.8 yd from the faction-40 trainee 2561826, 4.3 yd from its
  partner 2561825, 3.9 yd from the commander's first point. On a C++ world nothing there can pull a player (NOT_SELECTABLE,
  `Creature.cpp:2539`); on a rows world 2561826 pulls a level 60 within 5 yd (D9).

### 1.3 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:17` / `ldr:21` | none (not loaded) or `ldr:17` (Enable 0); "Script not found" lines for the three names | the world log at start: a log read for the lab (6.11) | M | n/a | none |
| W2 | the peon's AI | `LazyPeonAI` (`CreatureAISelector.cpp:44-46`) | `ReactorAI` today; `CreatureEventAI` after R1 | `.npc aiinfo` on Lazy Peon 7374 in each card's Setup, the reply waited for: the module class on i1 / i2 / w2, `ReactorAI` or `CreatureEventAI` on i3 / w1 | M | n/a (the proof) | du-peons, du-den |
| W3 | the module unloaded while running | units already spawned keep the C++ AI; the dummy hook goes at once | the rows from the next spawn | none: `module unload` is a console command | U | D11 | none |

### 1.4 The Lazy Peons, "PE" (quest 5441)

u = the mark of the blackjack's use on a sleeping peon; a = the peon's arrival at its pile (the `emotestate` line).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PE1 | a peon sleeps: in SLEEPING it casts 17743 on itself whenever it is missing (at spawn and after the aura's 120 s) | `du:96-100`, `spl:13830` | **never**: no auras, no `creature_ai_events` (R1) | Sleep: the wire `seen 10556 ... auras:` line of 7374 holds 17743 (and each hop's peon in Four more, as a premise) | M | D1 | du-peons |
| PE2 | the sleep roots the peon (MOD_ROOT) and shows the sleep visual | `spl:13830` | the same aura once cast | none: spell data; the peon stands still under it on both modes | E | = | none |
| PE3 | the blackjack on a sleeping peon gives the player one "Peons Awoken" credit | `du:184-194`, `itm`, `w0507` | `r6`: `spell_scripts` 19938 KILL_CREDIT under 9420012 (needs 17743, so **never** today) | Whack: the quest log's objective 1 count 1 of 5 by u+2; the quest still incomplete | M | D2 | du-peons |
| PE4 | the blackjack on an awake peon does nothing: no credit, no new wake-up | `du:83`, `du:188` | `r6`'s condition 9420004 (the same) | Whack: a second use on 7374 at u+6 (after the 5 s cooldown and the aura's removal at u+3): the count still 1 at u+8; no second peon line in u+8..u+14 (forbid, `gps_probe` before the end) | M | = | du-peons |
| PE5 | 3 s after the hit the aura goes | `du:113-123` | none (R1) | Whack: wire `aura- 10556 17743` of 7374 in u+2..u+5 | M | D1 | du-peons |
| PE6 | 2 s later it walks (walk flag, pathfinding) to the contact point of the nearest pile within 20 yd | `du:124-146` | none (R1) | Whack: wire `move 10556 walk to ` of 7374 in u+4..u+7, its end within 3 yd of pile 12516 (-619.8 -4336.2) | M | D1 | du-peons |
| PE7 | at the same moment it says, 50/50, -1000600 to the player ("Ow! Ok, I'll get back to work, Orko!") or -1000601 ("Sleepy... so sleepy...") | `du:148-154`, `st` | none (R1) | Whack: one of the two lines by Lazy Peon in the monster-say record in u+4..u+7; which one recorded (benilla text, unverified; Orcish reaches an orc plain) | M | D1 | du-peons |
| PE8 | at the pile: faces it and chops wood (emote state 234) | `du:162-172` | none (R1) | Work: wire `emotestate 10556 0 -> 234` of 7374 in u+6..u+15, mark a | M | D1 | du-peons |
| PE9 | after 120 s: the emote state 0 and a walk home | `du:101-112` | none (R1) | Back: wire `emotestate 10556 234 -> 0` in a+118..a+124; wire `move 10556 walk to -628.5 -4340.7` in the same window | M | D1 | du-peons |
| PE10 | at home it sleeps again | `du:173-178` | none (R1) | Back: wire `aura+ 10556 17743` of 7374 in a+120..a+132 | M | D1 | du-peons |
| PE11 | a peon with no pile within 20 yd says its line and then stays awake for good: no walk, no sleep, never whackable again until it dies (2555967, 24.7 yd from 12458; item 1) | `du:124-155`, `du:83` | none today; R1 copies it (DECISIONS 4) | Four more: the whack of 2555967 is judged by PE3 / PE7 only; "no `move 10556 ` of 2555967 in u+4..u+12" and "no `aura+ 10556 17743` of it before the turn-in" are recorded, not judged (a module defect) | E | D13 | du-peons (recorded) |
| PE12 | the line needs the player on the map; a player who left gets no line, the walk still happens | `du:148` | R1 the same (the say's target is the caster) | none: Orko stays | E | = | none |
| PE13 | an attack on a peon (Alliance only: faction 29, NO_AGGRO) during its walk ends in an evade whose home move is not point 1, so the peon stays awake and unwhackable (`Reset` is empty; item 3) | `du:79`, `ScriptedAI.cpp:27-104` | R1 the same (no evade event) | none: needs an Alliance attacker; Orko is Horde | U | = | none |
| PE14 | the blackjack: given at the accept, 5 s cooldown, taken back at the turn-in | `w0507`, `itm` | the same | Accept: the bag scan holds 16114 (premise); Turn-in: none left (recorded) | E | = | du-peons (premise) |

### 1.5 The quest, "Q"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | Thazz'ril gives 5441 to the Horde (`RequiredRaces` 434, MinLevel 3) | `rel`, `w0507` | the same | Accept: Orko accepts by Thazz'ril's dialog (`trtaccept`); the quest log holds 5441 incomplete (premise) | E | = | du-peons |
| Q2 | five credits complete it | `w0507` (`ReqCreatureOrGOCount1` 5), PE3 | **never** today (D2) | Four more: after the fifth whack, the quest log's count 5 of 5 and `.quest status 5441` "Quest ID: 5441 - [COMPLETE]" by u5+3 | M | D2 | du-peons |
| Q3 | Thazz'ril ends it (the blackjack back) and offers 6394 | `rel`, `w0507` | the same once complete | Turn-in: `.quest status 5441` "Rewarded: Yes"; his dialog lists 6394 (recorded, benilla text unverified) | E | = | du-peons |

### 1.6 The Den, "DN"

s = arrival at S (Watch's start); e = arrival at E (Pass).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DN1 | every Den unit (commanders, trainees, archers) is unselectable | `du:208`, `du:315` | **selectable** (unit_flags 4096 / 0) (R1) | Select: `TargetByName('Den Commander')`, then `TargetByName('Den Trainee')`, a frame later each: `UnitExists('target')` false (lab point 2: benilla's rule for NOT_SELECTABLE); `ClearTarget()` | M | D3 | du-den |
| DN2 | the trainees and archers are rooted: they never move, even fighting | `du:316` | not rooted; `AggressorAI` chases (R1) | Watch: forbid wire `move 160100 `, `move 160101 `, `move 160103 ` in s..s+120 | M | D4 | du-den |
| DN3 | the sparring pairs: each 160100 attacks the nearest 160101 within 3 yd and the reverse (5000 threat), once after spawn or reset; then they melee each other (base attack 4.0 s) | `du:341-364`, `du:399`; pairs 2561807/2561808 2.1 yd, 2561812/2561804 1.9, 2561822/2561821 2.6, 2561825/2561826 3.6 (lab point 5) | no order: two hostile `AggressorAI`s 2-4 yd apart may start their own fight (lab point 6) (R1) | Setup records the first-sight `target 1601xx -> 1601yy` lines (not judged); Watch: wire `hp- 160100 ` lines of at least 3 of the 4 guids and `hp- 160101 ` of at least 3 of the 4 in s..s+120 | M | D5 | du-den |
| DN4 | every 10-30 s, at 50 %, each trainee and archer plays cry 18, roar 15 or laugh 11 | `du:365-381` (the archers by the case 0 fall-through) | none (R1) | Watch: at least 3 wire `emote 18 by `, `emote 15 by ` or `emote 11 by ` lines of 160100 / 160101 / 160103 in s..s+120 (about 30 expected); per entry recorded | M | D5 | du-den |
| DN5 | at 20 % health or less a trainee is healed to full | `du:387-388` | none (R1 copies it) | none: at about 0.75 damage a second on 165286 hp, the 80 % takes about two days of uninterrupted sparring | U | = | none |
| DN6 | each archer shoots 2480 at the nearest invisible target within 20 yd every 1-5 s (5000 threat) | `du:401-414`, `spl:2041`, equipment 15618 (bow 5260) | none (R1) | Watch: at least 10 wire `start 2480 by 160103` lines in s..s+120 (about 80 expected), both archer guids among them | M | D6 | du-den |
| DN7 | the invisible targets are never shown to a player | `w0510:14638` (flags_extra 0x80) | the same | none judged: a GM may be sent them (lesson a); a `seen 160104` after `.gm off` is recorded | E | = | none |
| DN8 | an invisible target, shot, reacts by its own `ReactorAI` (hostile to the faction-40 archer, 12.4 yd away, not rooted) | `w0510:14638`, `CreatureAISelector.cpp` | the same rows on both modes | none judged: recorded from the wire (lab point 7) | E | D14 | none |
| DN9 | the commander walks a loop of three points at 2 yd/s (a spline re-issued every update until x matches exactly), waiting 10 s at each; one loop about 49 s | `du:229-272`, `Unit.cpp:10688-10714` | **stands** (R1) | Watch: wire `move 160102 ` lines to -580.9 -4305.1, -576.4 -4297.8 and -571.2 -4288.8, each at least once in s..s+120; the count of move lines per leg recorded (item 4) | M | D7, D12 | du-den |
| DN10 | at each point he says one line: 66162, 66160, 66161, in that order | `du:232-269`, `bt` | none (R1) | Watch: each of "Brace for the attack! ...", "My den mother hits harder than that!", "Harder! The Alliance won't be so forgiving!" by Den Commander in the monster-say record in s..s+120 (benilla, unverified); the order and the gaps (expected 14-21 s) recorded | M | D7 | du-den |
| DN11 | at the third point he is turned to 5.59 server-side only (`SetOrientation` sends nothing; the spline ends at facing 0) | `du:264`, item 4 | R1: the point's orientation (sent) | none judged: a shot at his third say records the client's facing | U | D12 | none |
| DN12 | the archer commander says 66158 and 66159 in the same update every 25-60 s (item 2) | `du:276-302`, `bt` | none (R1) | Watch: "Lok-Narash! Arms steady! Shoot!" and "The night elves are quick. ..." by Den Archer Commander each at least once in s..s+120; the gap between them recorded (expected under 1 s) | M | D8 | du-den |
| DN13 | the commanders carry npc_flags 3 (gossip, quest giver) with no menu and no quest, and nobody can select them | `w0510:14636`, `:14639`, `du:208` (item 7) | selectable with the flags (R1) | none: DN1 covers the selection; a click is impossible on C++ | E | D3 | none |
| DN14 | no Den unit attacks a player: NOT_SELECTABLE makes `CanInitiateAttack` false | `Creature.cpp:2533-2550`, `du:208`, `du:315` | **the faction-40 trainees attack players** (level 60 within 5 yd, a level 1 within about 18 yd) (R1) | Pass: Orko walks from S to E (2.8 yd from 2561826), mark e, and waits 8 s: forbid wire `attack start by 160101 on player`, `attack start by 160103 on player` and `target 160101 -> player` in e..e+8 | M | D9 | du-den |

### 1.7 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the peons' cycle | sleep, wake 3 s after the whack, a line, the walk to the pile, 120 s of work, home, sleep | the peons stand awake | **rows wrong** (R1) | PE1, PE5-PE10 |
| D2 | the credit | one per sleeping peon whacked | `r6`'s row needs 17743, which no peon has: **5441 can never be completed** | **rows wrong** (R1: the sleep) | PE3, Q2 |
| D3 | the Den units' selection | NOT_SELECTABLE | selectable (the commanders with their empty npc flags) | **rows wrong** (R1) | DN1, DN13 |
| D4 | the trainees' root | rooted | free to chase | **rows wrong** (R1) | DN2 |
| D5 | the sparring and the emotes | four pairs set on each other, cries / roars / laughs | no order (a fight only by their own aggro, if at all), no emotes | **rows wrong** (R1) | DN3, DN4 |
| D6 | the archers | Shoot every 1-5 s at the invisible targets | idle (detection 1) | **rows wrong** (R1) | DN6 |
| D7 | the commander | the three-point loop with three lines | stands, silent | **rows wrong** (R1) | DN9, DN10 |
| D8 | the archer commander | two lines every 25-60 s | silent | **rows wrong** (R1) | DN12 |
| D9 | the Den's hostility to players | none (NOT_SELECTABLE) | the faction-40 trainees pull players at the Horde start | **rows wrong**, high (R1) | DN14 |
| D10 | the rows on a C++ world | the module's AIs and dummy hook | `r6`'s credit stands down (9420001); R1's EventAI rows are never made (1.8) | **equal on both** by design | 1.8 |
| D11 | the module unloaded at run time | units already spawned keep the C++ AI | the rows from the next spawn | **equal on both** by design | W3 |
| D12 | the commander's walk | a 2 yd/s spline with no walk flag, re-issued every update, facing 0 at each end, 5.59 server-side only | R1: waypoints at his walk speed (2.5 yd/s, walk flag), the point's orientation sent | **open** (DECISIONS 5) | DN9, DN11 |
| D13 | the peon with no pile in reach | stuck awake after one whack | today: never asleep; R1 copies the stuck state | **open** (DECISIONS 4) | PE11 |
| D14 | the invisible targets | the same rows act on both | the same | **equal on both** | DN7, DN8 |

### 1.8 Under the loaded module (what the rows do on a C++ world)

| Rows (today and R1) | Acts on a C++ world? | Why |
|---|---|---|
| `r6`'s `spell_scripts` 19938 (KILL_CREDIT) | no | its condition 9420012 holds 9420001 reversed ("a script is loaded on the target" ends it): on a C++ world the module's credit is the only one (`r6`, card6 spec section 3.3) |
| `creature_template.ai_name` of 10556, 160100, 160101, 160102, 160103, 160105 ('' today, 'EventAI' after R1) and R1's `creature_ai_events` / `creature_ai_scripts` | no | the script's `GetAI` comes first (`CreatureAISelector.cpp:44-46`); no `CreatureEventAI` is made, so no event row is read; `.npc aiinfo` prints the class |
| R1's `creature_movement_template` 160102 (the loop) | no | a waypoint path is read only when a waypoint motion starts; the spawn's `movement_type` stays 0 and only R1's EventAI starts the path (START_WAYPOINTS), which a C++ world never runs |
| R1's `creature_template.unit_flags` NOT_SELECTABLE for the Den units (DECISIONS 7) | **yes**, the same value | the C++ constructors set the same flag (`du:208`, `du:315`); the template only sets it a moment earlier |
| R1's `UPDATE` of the template `auras` (only if DECISIONS 2 takes the alternative) | **yes** | template auras are applied at spawn on every world; harmless on C++ (the module casts the same aura), but the default does not use it |

Verdict: nothing doubles on a C++ world.

## 2. Existing cards (read)

Searched `test-cases/` (this worktree) and trt `Claude outputs/karty/test/*.toml` for Durotar, Razor Hill, Sen'jin, Echo Isles,
Valley of Trials, Tiragarde, Lazy Peon, Thazz'ril, Den Commander, Den Trainee, Blackjack and the ids 10556, 11378, 160100-160105,
175784, 5441, 16114, 19938, 17743:
- **`test-cases/_general/_world/zone-quest-peon/card.toml`** (`INDEX.md:829`, generated by trt `scripts/hook_rows_cards.py` for the
  zone quest dummies update `r6`): Orko; one step "Krok 3": `.go creature 7376`, the quest by a `.quest add` FALLBACK, the blackjack
  by `.additem`, a wait for 17743 by `.list auras`, the use by `UseContainerItem`, the count 1 of 5; a control step "World
  (kontrola)" with `.npc aiinfo`; `expect_fail = { i3 = ["Krok 3"], w1 = ["Krok 3"] }`, timeout 420. Its round 1 (w2 C++ green with
  the credit 1; w1 rows "0 auras") and its renames are in `test-cases/LEAD-FACTION-REVIEW.md:90-143`.
  **Verdict: keep until du-peons is green on both modes, then delete.** Its one check (the credit on a sleeping peon) is PE1 + PE3
  of du-peons, played the player's way (the accept by dialog, not `.quest add` / `.additem`), and du-peons also measures the cycle.
  Not a rewrite: the folder belongs to the zone quest dummies family; retiring it is a `git rm` of the folder and its INDEX line
  (and of a flat copy, if one exists by then).
- `test-cases/_general/_world/zone-quest-dummy-spells/card.toml` only notes that "Krok 3" moved to zone-quest-peon: untouched.
- `test-cases/Grim-Reaches/SHEET.md:379` says the Durotar sheet carries the peon step: this sheet does (du-peons).
- No flat card names a Durotar unit (the only near hit, "Korth'azz" in the Naxxramas flats a30p6qg / a30p6qgc, is unrelated). No
  green card of another zone touches the Valley of Trials.

## 3. Gap classes (every E and U line)

- **E** (9): PE2 (spell data), PE11 (a module defect: recorded by du-peons, not judged), PE12 (Orko stays on the map), PE14, Q1, Q3
  (base quest data, read by du-peons as premises and the turn-in), DN7, DN8 (160104's own data on both modes; recorded), DN13 (base
  flags; DN1 covers the selection).
- **U** (4):
  - W3: `module unload` is a console command.
  - PE13: needs an Alliance attacker on a Horde peon (item 3 proven from the code).
  - DN5: the 20 % refill needs about two days of sparring.
  - DN11: the facing is not sent; a shot records it, a check cannot read it.
- **M without a card** (1): W1, a log read for the lab (6.11).

## 4. Party

- **Orko alone** (`party = ["Orko"]`, `group = false`, no `companion`): the level 60 Orc Warrior, Horde (4.1).
- `.god on` in each Setup (god mode is on in every card).
- GM only for the setup and the reads: `.gm on/off`, `.god on`, `.go creature` (the hop to Thazz'ril and the four quest hops),
  `.npc aiinfo`, `.quest status`, `.gps`. The accept, the whacks, the walks, the selection tries and the turn-in are a player's, GM
  off.

### 4.1 Character and faction

| Unit | Role | Faction (`fac`) | For Orko (Horde) | For an Alliance lead |
|---|---|---|---|---|
| Foreman Thazz'ril 11378 | giver and ender | 29 (Orgrimmar) | friendly; gives 5441 (`RequiredRaces` 434) | hostile; no quest |
| Lazy Peon 10556 | the subject | 29 | friendly; the blackjack's target | hostile, attackable (item 3) |
| Den Commanders 160102, 160105 | the training scene | 1074 (Orgrimmar) | friendly, unselectable | hostile, unselectable |
| Den Trainees 160100 | sparring | 85 (Orgrimmar) | friendly, unselectable | hostile, unselectable |
| Den Trainees 160101, 160103 | sparring, archers | 40 (hostile to every player) | hostile but unselectable and never initiating (C++); hostile and aggressive (rows today) | the same |

Lead faction: **Orko** (Horde) for both cards. Quest 5441 is Horde only, the peons and Thazz'ril are Orgrimmar's, and the Den is the
orc start in the Valley of Trials; an Alliance lead could take no quest and would be attacked by the guards. No card needs a second
character, so **Rogo** is not used (he would play the same as Orko).

## 5. Card plan (2 cards)

| Card | Folder | Lead | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|---|
| du-peons | `Lazy-Peons` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Accept; Sleep; Whack; Work; Back; Four more; Turn-in | W2, Q1, PE14, PE1, PE3-PE8, PE9, PE10, Q2, PE11 (recorded), Q3 | about 6 min (2 of them the peon's work) |
| du-den | `The-Den` | Orko | i1 / i2 / w2 | i3 / w1 | Setup; Select; Watch; Pass | W2, DN1, DN2, DN3, DN4, DN6, DN9, DN10, DN12, DN14 | about 3.5 min |

One card per subject for both modes: no `-cpp` twin. How each card tells the modes apart: W2 in Setup, `.npc aiinfo` with Lazy Peon
7374 selected, the class asserted as a premise and recorded against the run's world. The checks the rows do not meet today carry a
per-world `expect_fail` on i3 / w1 naming R1 (lifted when R1 is applied and its run is green). No check reads a module defect of 8.2
as a fail: those are recorded, not expect-failed (PE11, DN9's move count, DN12's gap).

Expected:
- du-peons: green on C++. **Red on rows** today at Sleep (PE1: no 17743 on 7374), `expect_fail = { i3 = ["Sleep"], w1 = ["Sleep"] }`
  by R1; Setup and Accept green on both; Whack, Work, Back, Four more and Turn-in "nelze posoudit" by their premise (a sleeping peon,
  then a complete quest). Green after R1.
- du-den: green on C++. **Red on rows** today at Select (DN1), Watch (DN2 if they chase, DN3-DN4, DN6, DN9, DN10, DN12) and Pass
  (DN14), `expect_fail = { i3 = ["Select", "Watch", "Pass"], w1 = ["Select", "Watch", "Pass"] }` by R1. Two rows outcomes are not
  certain from the code (lab point 6): the trainees may already be fighting each other (then DN3's `hp-` lines exist and DN2's moves
  may too), and a busy 2561826 may not turn on Orko in Pass; the step stays red on the other checks, and an unexpected green in Pass
  is recorded, not hidden. Green after R1.

**Split across worlds:** yes. Each card is one file run on a C++ world and on a rows world; map 1 is per world, so the runs share
nothing. **Within one world:** the two cards meet only at peon 7374 (du-den's Setup reads its AI and does not touch it), so they may
run in parallel on different worlds and one after the other on the same world (du-den first, or du-peons after 7374 sleeps again).
**No cut into sub-cards:** the peon's cycle is one act from the whack to the sleep; the four extra whacks belong to the same quest.

### 5.1 Card spec

Build them with a generator `test-cases/Durotar/du_cards.py` that copies the helpers of `test-cases/Loch-Modan/lm_cards.py` (or
`test-cases/Swamp-of-Sorrows/sw_cards.py`) as they stand (the `.npc aiinfo` read waited for, `trtwatch` for the monster-say record,
the quest accept `trtaccept`, the quest log read, the bag scan, the marks and the clock `until`s) and the `gps_probe` of
`test-cases/Blackrock-Spire/bs_cards.py` (`TargetUnit('player')` first, then `.gps`, then a plain wait).

Each card's `[card]`:
- `dungeon = "Durotar"`, `family = "du"`, `suites = ["Durotar"]`, `covers = ["modules/mod-zone-durotar/"]`;
- `depends` = `core:modules/mod-zone-durotar/`, the rows update `rows:<stamp of du-rows>` (once R1 has its dated update), and
  `trt:crates/trt/`; du-peons also `rows:20261020190500` (`r6`, the credit row);
- `[setup]`: du-peons `quests_absent = [5441, 6394]`; du-den none;
- a header comment naming the C++ run (i1 / i2 / w2), the rows run (i3 / w1), the world proof (W2), the `expect_fail`s (R1 on i3 /
  w1) and the lead faction line (`Lead faction: Orko (Horde): quest 5441 is Horde only; the peons, Thazz'ril and the Den are
  Orgrimmar's`);
- `trash = "none"` with the reason: Orko's spots are on open ground away from the boars (a level 60 pulls a level 1 beast only within
  5 yd), and the only hostile the cards approach (trainee 2561826 in Pass) is a subject.

Quotes cite the row ids. English text. No task ids in code comments.

Rules every card keeps:
- **Setup = the shortest legal way to the subject**: `.gm on`, `.god on`, one `.go creature`, wait 8 s; `TargetByName` (a frame late,
  then re-read); premises: the unit alive, within 10 yd, not in combat; `.npc aiinfo` (W2); `ClearTarget()`; `.gm off`, then **2 s
  before any `seen` / `gone` check** (a GM is sent units and objects a player is not, and they leave the client only at the next
  visibility pass, `GameObject.cpp:1278-1284`).
- **Server-side quest premises by `.quest status <id>`** with Orko selected (`TargetUnit('player')`): "Quest ID: 5441 - [COMPLETE]"
  or "[INCOMPLETE]" (`Commands.cpp:4276`); never `.quest complete` (it leaves the credit counters at 0 and the client's isComplete
  nil). The quest log read is the player's view beside it.
- **benilla is the client**: the dialog, objective ("Peons Awoken") and speaker texts it shows are assumptions until a first run
  records them; every quote of a text says "benilla, unverified" until then (lab point 8).
- **A chat forbid needs a chat line in its window**: every step with a chat forbid (PE4) ends with `gps_probe` before its last mark;
  the window closes on the step's end mark, so the probe's read falls inside it.
- **No `wait_for` on a line one mode may never produce**: none of the peon's or the Den's lines and wire events exist on a rows world
  today, so every such check is a clock window from the act's mark (widened from the first C++ run), and the later steps fall to
  "nelze posoudit" by their premise.
- **Open ground** (lesson f): every stand and walk end is chosen 9 yd or more from a hostile spawn, except E in Pass, which is the
  subject; the boar by 7374 stays 25 yd off.
- **Played where a player can**: the accept and the turn-in by the dialogs, the whacks by `UseContainerItem` with the peon targeted,
  the walk to the peon, to S and to E by trt walk, the selection tries by `TargetByName`.
- **Every window hangs on a mark set by the act and ends inside its step.** Rows-only timing is not needed today (no rows spell list
  acts); after R1 the EventAI timers tick in whole updates (lesson g: about 1.25-1.35 s for a spell list; widen PE5 / PE6 by 1 s on
  i3 / w1 if the first R1 run needs it).

Per card (played by Orko, 4.1):
- **du-peons** (Thazz'ril 3427, peons 7374, 6525, 6524, 7376, 2555967). Lead faction: Orko (Horde), because quest 5441 is Horde only
  and the peons and Thazz'ril are Orgrimmar's.
  - Setup: `.gm on`, `.god on`, `.go creature 3427`, wait 8 s; `TargetByName("Foreman Thazz'ril")`; premises: alive, within 10 yd;
    `ClearTarget()`; `.gm off`, 2 s. `forbid_err` from Setup.
  - Accept: Orko opens Thazz'ril's dialog and accepts 5441 (`trtaccept`). Checks: the quest log holds 5441 incomplete with 0 of 5
    (Q1); the bag scan holds 16114 (PE14; premise of Whack).
  - Sleep: Orko walks to 2.5 yd of peon 7374 from the pile's side (trt walk, about 22 yd; the end about -626.5 -4338.5, lab point
    9); `TargetByName('Lazy Peon')`, then a frame later the target is 7374 (premise, by its `.npc aiinfo`: W2, the reply waited
    for, class recorded against the world). Checks: the wire `seen 10556 ` line of 7374 (at first sight on the way, or the
    `auras` line after it) holds 17743 (PE1).
  - Whack (premise: 17743 on 7374): `trtwatch()` armed; Orko uses the blackjack (`UseContainerItem`) with 7374 targeted, mark u.
    Checks: the objective count 1 of 5 by u+2 (PE3); wire `aura- 10556 17743` in u+2..u+5 (PE5); wire `move 10556 walk to ` in
    u+4..u+7, its end within 3 yd of -619.8 -4336.2 (PE6); one of -1000600 / -1000601 by Lazy Peon in u+4..u+7, which one recorded
    (PE7). At u+6 Orko uses the blackjack on 7374 again (it is awake and walking), mark u2: the count still 1 at u2+2; forbid any
    Lazy Peon line in u2+2..u2+8; `gps_probe` at u2+8 (PE4). The step ends at u2+9.
  - Work: Checks: wire `emotestate 10556 0 -> 234` of 7374 in u+6..u+15, mark a (PE8); a shot at a+1 (the peon at the pile).
  - Back (premise: mark a set): Orko waits by the pile. Checks: wire `emotestate 10556 234 -> 0` in a+118..a+124 and wire `move
    10556 walk to -628.5 -4340.7` in the same window (PE9); wire `aura+ 10556 17743` of 7374 in a+120..a+132 (PE10).
  - Four more (premise: the count 1): for each of 6525, 6524, 7376, 2555967 in turn: `.gm on`, `.go creature <guid>`, wait 5 s,
    `.gm off`, 2 s; `TargetByName('Lazy Peon')` (premise: alive, within 6 yd, its `seen` line with 17743); Orko steps to 2.5 yd
    (trt walk), uses the blackjack, mark u_n. Checks: the count n+1 by u_n+2 (PE3); one peon line in u_n+4..u_n+7 (PE7). For
    2555967 also recorded, not judged: "no `move 10556 ` of 2555967 in u_n+4..u_n+12" (PE11). After the fifth: the quest log 5 of 5
    and `.quest status 5441` "Quest ID: 5441 - [COMPLETE]" by u_5+3 (Q2).
  - Turn-in (premise: complete): `.gm on`, `.go creature 3427`, wait 5 s, `.gm off`, 2 s; Orko opens Thazz'ril's dialog and turns
    5441 in, mark r. Checks: `.quest status 5441` "Rewarded: Yes" at r+2 (Q3); the bag scan holds no 16114 (PE14, recorded); his
    dialog offers 6394 (recorded, benilla text unverified); recorded: whether 2555967 has an `aura+ 10556 17743` line since its
    whack (PE11, expected none). Cleanup (not judged): Orko abandons 6394 if the dialog accepted it.
- **du-den** (peon 7374 for the world proof; the Den). Lead faction: Orko (Horde), the same reason (the Den is the orc start).
  - Setup: `.gm on`, `.god on`, `.go creature 7374`, wait 8 s, mark h0; `TargetByName('Lazy Peon')`, `.npc aiinfo` (W2, the reply
    waited for); `ClearTarget()`; `.gm off`, 2 s. Recorded, not judged: the first-sight `target 160100 -> ` and `target 160101 -> `
    lines of the Den units since h0 (DN3's pairing; lab point 5). Orko walks to S (trt walk, about 56 yd north-east). `forbid_err`
    from Setup.
  - Select: `TargetByName('Den Commander')`, a frame later `UnitExists('target')` false; `TargetByName('Den Trainee')`, a frame
    later false (DN1; lab point 2); `ClearTarget()`.
  - Watch: `trtwatch()` armed, mark s; Orko stands at S for 120 s. Checks in s..s+120: DN2 (forbid the trainees' and archers' `move`
    lines), DN3 (`hp-` lines of 3 of 4 guids per entry), DN4 (3 or more trainee emotes), DN6 (10 or more `start 2480 by 160103`),
    DN9 (the commander's moves to the three points; the per-leg count recorded), DN10 (his three lines; order and gaps recorded),
    DN12 (the archer commander's two lines; their gap recorded); shots at the commander's third say (DN11, recorded). `gps_probe`
    at s+120 (no chat forbid here, the probe only ends the window in a known state).
  - Pass: Orko walks from S to E (trt walk, 7.2 yd), mark e, waits 8 s, then walks back to S. Checks: forbid in e..e+8 wire `attack
    start by 160101 on player`, `attack start by 160103 on player` and `target 160101 -> player` (DN14). On a rows world the
    trainee may attack: Orko (god on) only walks back; any `attack start` there is the rows defect, expect-failed.

## 6. Open checks (the lab, read-only)

Eleven points (ten SELECT groups and one log read). Answer per world in the port notes, then a
section 9.x here. Points 1, 2, 3, 4 and 6 decide whether a world can run the cards.

1. The templates as each world has them (W2, 1.1, 4.1):
   ```sql
   SELECT `entry`, `name`, `level_min`, `health_min`, `faction`, `npc_flags`, `unit_flags`, `speed_walk`, `detection_range`, `base_attack_time`, `equipment_id`, `auras`, `ai_name`, `flags_extra`, `script_name` FROM `creature_template` WHERE `entry` IN (10556, 160100, 160101, 160102, 160103, 160104, 160105, 11378);
   ```
   Expected: as `w0510` (sources list): 10556 faction 29, unit_flags 512, flags_extra 10, auras NULL or '', `ai_name` '',
   'LazyPeons'; 160100 / 160101 / 160103 factions 85 / 40 / 40, unit_flags 0, '', 'npc_den_recruit'; 160102 / 160105 faction 1074,
   npc_flags 3, unit_flags 4096, flags_extra 524290, 'npc_den_commander'; 160104 flags_extra 32898, no script; 11378 `EventAI`.
2. The spawns (1.2, PE11, DN3):
   ```sql
   SELECT `guid`, `id`, `map`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `spawntimesecsmax`, `wander_distance`, `movement_type` FROM `creature` WHERE `id` IN (10556, 160100, 160101, 160102, 160103, 160104, 160105, 11378);
   SELECT * FROM `creature_addon` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `id` IN (10556, 160100, 160101, 160102, 160103, 160104, 160105));
   ```
   Expected: as `cre` (the table in the sources): 14 peons (2555967 respawn 25 s), 4 + 4 + 2 + 2 Den trainees and targets, one of
   each commander, Thazz'ril 3427; wander 0, `movement_type` 0 for the Den; no addon (no emote state, no auras).
3. The lumber piles (PE6, PE11):
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `spawntimesecsmin` FROM `gameobject` WHERE `id` = 175784;
   SELECT `entry`, `type`, `faction`, `size`, `script_name` FROM `gameobject_template` WHERE `entry` = 175784;
   ```
   Expected: 14 rows as `gob`, 12458 at (-517.744 -4376.21) the nearest to peon 2555967 (24.7 yd); type 5, faction 114, size 1.5.
4. The quest, its giver and the item (Q1-Q3, PE14):
   ```sql
   SELECT `entry`, `Method`, `MinLevel`, `RequiredRaces`, `SrcItemId`, `SrcItemCount`, `ReqItemId1`, `ReqItemCount1`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOCount1`, `NextQuestInChain`, `StartScript`, `CompleteScript` FROM `quest_template` WHERE `entry` IN (5441, 6394);
   SELECT * FROM `creature_questrelation` WHERE `quest` = 5441;
   SELECT * FROM `creature_involvedrelation` WHERE `quest` = 5441;
   SELECT `entry`, `spellid_1`, `spelltrigger_1`, `spellcooldown_1`, `max_count` FROM `item_template` WHERE `entry` = 16114;
   ```
   Expected: 5441 Method 2, MinLevel 3, races 434, 16114 x1 given and required, 10556 x5, next 6394, no scripts; 11378 on both
   relations; 16114 spell 19938 on use, cooldown 5000, max 1.
5. The spells (PE1-PE5, DN6):
   ```sql
   SELECT `entry`, `effect1`, `effect2`, `effectImplicitTargetA1`, `effectImplicitTargetA2`, `effectApplyAuraName1`, `rangeIndex`, `durationIndex`, `castingTimeIndex` FROM `spell_template` WHERE `entry` IN (19938, 17743, 2480);
   ```
   Expected: 19938 effect1 3, effect2 77 (`r6`), targets 25 / 25, range 2; 17743 effect 6, aura 26, duration index 4 (120 s); 2480
   effect 58, range 74.
6. The rows credit and nothing else scripts the units (D2, 1.8):
   ```sql
   SELECT `id`, `delay`, `command`, `datalong`, `data_flags`, `condition_id` FROM `spell_scripts` WHERE `id` = 19938;
   SELECT `condition_entry`, `type`, `value1`, `value2`, `value3`, `flags` FROM `conditions` WHERE `condition_entry` BETWEEN 9420001 AND 9420015;
   SELECT `id`, `creature_id`, `event_type` FROM `creature_ai_events` WHERE `creature_id` IN (10556, 160100, 160101, 160102, 160103, 160104, 160105);
   SELECT COUNT(*) FROM `creature_movement_template` WHERE `entry` IN (10556, 160102, 160105);
   SELECT COUNT(*) FROM `creature_movement` WHERE `id` IN (2561802, 2561837);
   ```
   Expected: one KILL_CREDIT (8) of 10556 under 9420012; 9420012 = AND(9420003, 9420004, 9420001), 9420001 SCRIPT_LOADED with flags
   7 (reversed); no event rows; 0; 0 (before R1).
7. The texts (PE7, DN10, DN12):
   ```sql
   SELECT `entry`, `content_default`, `type`, `language` FROM `script_texts` WHERE `entry` IN (-1000600, -1000601);
   SELECT `entry`, `male_text`, `female_text`, `language_id` FROM `broadcast_text` WHERE `entry` BETWEEN 66158 AND 66162;
   ```
   Expected: as `st` (say, language 1) and `bt` (language 0).
8. The equipment (DN6):
   ```sql
   SELECT * FROM `creature_equip_template` WHERE `entry` IN (15616, 15618, 15350, 10556);
   ```
   Expected: 15618 ranged 5260 (a bow), 15616 2183 / 10612, 15350 13706.
9. The factions (4.1, D9, DN3):
   ```sql
   SELECT `id`, `faction_id`, `faction_flags`, `our_mask`, `friendly_mask`, `hostile_mask`, `enemy_faction1`, `enemy_faction2`, `enemy_faction3`, `enemy_faction4`, `friend_faction1`, `friend_faction2` FROM `faction_template` WHERE `id` IN (29, 40, 85, 1074, 114);
   ```
   Expected: as `fac`: 40 hostile to players (hostile mask 1) and to 85; 85 hostile to monsters (mask 8 in 10).
10. R1's id block is free (8.2):
    ```sql
    SELECT 'events', COUNT(*) FROM `creature_ai_events` WHERE `id` BETWEEN 1400001 AND 1400099
    UNION ALL SELECT 'ai scripts', COUNT(*) FROM `creature_ai_scripts` WHERE `id` BETWEEN 1400001 AND 1400099
    UNION ALL SELECT 'generic', COUNT(*) FROM `generic_scripts` WHERE `id` BETWEEN 1400001 AND 1400099
    UNION ALL SELECT 'conditions', COUNT(*) FROM `conditions` WHERE `condition_entry` BETWEEN 1400001 AND 1400099;
    ```
    Expected: 0 on every world.
11. The world log at start (W1): the line "[mod-zone-durotar] Durotar's scripts registered from the module" on i1 / i2 / w2; none (or
    the "disabled" line) on i3 / w1, with "Script not found" lines for `LazyPeons`, `npc_den_commander`, `npc_den_recruit` there.

## 7. Notes for the first runs, lab questions

1. The stand point S (-585.0 -4305.0) and the pass end E (-578.5 -4302.0): open ground, z from the map, nothing between S and the
   commander's points (the says reach 25 yd); the walk 7374 -> S on foot.
2. benilla's `TargetByName` on a NOT_SELECTABLE unit (DN1): whether it leaves no target, as the 1.12 client does. If benilla selects
   it, DN1 reads the server's answer instead (`.npc aiinfo` with it selected should then fail on C++, as the client's selection never
   reaches the server); set the check from the first run.
3. The wire forms: the peon's `emotestate 10556 0 -> 234` and back; `aura- / aura+ 10556 17743`; `move 10556 walk to `; the trainees'
   `hp-` and `emote` lines; `start 2480 by 160103`; the commander's `move 160102 ` (the word for a spline with no walk flag: `run` or
   `?run`) and how many lines one leg gives (item 4).
4. The commander's exact compare (`du:237`, `:250`, `:262`): whether he says at all on a live world. If he never reaches a point
   exactly, DN9 / DN10 stay red on C++ and item 4 becomes a high defect (report it; do not expect-fail it).
5. The fourth pair 2561825 / 2561826 (3.6 yd apart, the 3 yd search counts bounding radii): whether they spar (their `target` lines
   at first sight); DN3 asks for 3 of 4 guids per entry for that reason.
6. On a rows world: whether the faction-40 trainees fight the faction-85 ones by their own aggro (creature-to-creature line of sight),
   whether they chase (DN2), whether the Den Grunts 5952 (faction 85) join, and whether 2561826 turns on Orko at E (DN14).
7. The invisible targets: does 160104 answer the arrows (it is `ReactorAI` and not rooted) and walk to an archer? Is it sent to a GM?
   Record its `seen` and `move` lines (DN7, DN8).
8. The texts as Orko hears them (the peon's Orcish lines plain to an orc, the commanders' universal lines), the speaker names, the
   objective text "Peons Awoken", Thazz'ril's dialog after the turn-in (6394 offered). Set the quotes from the first runs and drop
   "unverified".
9. The peon 7374's walk end and timing: its walk speed on the wire (walk 1, about 2.5 yd/s), the contact point by 12516, and the
   windows u+4..u+7, u+6..u+15, a+118..a+124; the four hop peons' spots (any boar or scorpid within 5 yd of where Orko stands).
10. `.npc aiinfo`'s class string per world (namespace `mod_zone_durotar`, MSVC `struct ` prefix): set the expects from the first
    runs.
11. Any `attack start by <entry> on player` that is not a subject's (wildlife by the peons) is recorded with its spot.

## 8. Coverage check (Opus, 2026-11-14)

Independent inventory of the module (3 names, 4 hooks, 448 + 22 lines of C++, the README and the conf) against the world rows on
fork/1181dev cd020242e.

### 8.1 Every row to its card

Read by a card: W2 (both); Q1, PE14 (premise), PE1, PE3, PE4, PE5, PE6, PE7, PE8, PE9, PE10, Q2, Q3, PE11 (recorded) (du-peons);
DN1, DN2, DN3, DN4, DN6, DN9, DN10, DN12, DN14 (du-den).

No card: M: W1 (log read, 6.11); E: PE2, PE12, DN7, DN8 (recorded only), DN13; U: W3, PE13, DN5, DN11.

### 8.2 Module defects and rows defects

The module defects are a fix on a branch off fork/1181dev (`fix/du-module`), and none changes what a card judges; each is a gameplay
note or a clean-up that needs a decision before any change (A16: the C++ is the reference until proven wrong).

1. **Low.** `du:124-155`: when no lumber pile is within 20 yd the peon still goes to MOVING_TO_LUMBERPILE, which only a point-1
   arrival leaves; with no move there is none, so the peon stays awake, unrooted and unwhackable until it dies. Peon 2555967 (25 s
   respawn) is 24.7 yd from its nearest pile 12458: after one whack it is lost to every player until a restart (`g1` L6). Fix: in
   the no-pile branch go back to SLEEPING (cast 17743); or a data fix with no C++ change: move spawn 2555967 within 15 yd of 12458
   (DECISIONS 4).
2. **Low.** `du:281-297`: the archer commander's case 0 has no `break`, so 66158 and 66159 come in the same update and the 5-15 s
   gap is overwritten by the 25-60 s one (`g1` L5). Fix: `break;` after case 0 (66158, 5-15 s, 66159, 25-60 s).
3. **Low, Alliance only.** `du:79`: `LazyPeonAI::Reset` is empty and the state survives an evade; a peon attacked while it walks to
   the pile evades home by a non-point move, never gets a point-1 arrival, and stays awake and unwhackable (PE13). Fix: reset the
   state to SLEEPING and the timers in `Reset`.
4. **Trivial** (high if lab point 4 finds he never says). `du:229-272`: the commander's move is `MonsterMoveWithSpeed` re-issued on
   every update until `GetPositionX()` equals the point exactly; it passes `MOVE_WALK` (a `UnitMoveType`, 0) where spline options
   go, so the spline has no walk flag and ends at facing 0; `SetOrientation(5.59)` at the third point changes the server's value and
   sends nothing. Fix: `MovePoint` with a `MovementInform`, `SetWalk(true)`, `SetFacingTo(5.59f)`.
5. **Trivial.** `du:341-364`: the recruits' case 0 has no `break` into case 1 (the first emote roll comes at once), and the 160100
   case none into the 160101 case (a 160100 searches for 160100s within 3 yd: it finds itself, which `Unit::Attack` refuses; a
   second 160100 within 3 yd would be attacked, `Unit::Attack` checks no faction). None stands that close today. Fix: the two
   `break`s.
6. **Trivial.** `du:273-274`: on 160105 the first timer is decremented past zero every update (the entry test sits in the same `if`)
   and wraps; 160105 never reads it. Fix: test the entry outside.
7. **Doc.** `w0510:14636`, `:14639` with `du:208`: the commanders carry npc_flags 3 (gossip, quest giver) with gossip menu 0 and no
   quest, and the module makes them unselectable. Fix: npc_flags 0 in the templates (data, both modes), or a comment.
8. **Doc.** `README.md`: "the core gives the creatures their `ai_name`" when the module is not loaded; every `ai_name` is '', so an
   unloaded module leaves quest 5441 impossible and the faction-40 trainees hostile to players. Fix: say so, and name the rows
   package that replaces the module.

Not a defect: the 20 % refill (`du:387-388`) is reachable in principle (about two days of sparring, DN5).

Rows defects:
- **RD1 high (R1):** no rows for `LazyPeons`: no peon sleeps on a rows world, so `r6`'s credit row never fires and **quest 5441, the
  first quest chain of every orc and troll, can never be completed** (D1, D2).
- **RD2 high (R1):** no rows for the Den: the faction-40 Den Trainees are selectable, unrooted and `AggressorAI`, so they attack
  players at the Horde start (a level 1 within about 18 yd), on top of the silent, still scene (D3-D9).

**R1, the rows wip package** (`du-rows`; ids from the free block **1400001-1400099**, Durotar's zone id 14 times 100000, noted in the
update's header; every id at most 16777215 (`generic_scripts.id` / `condition_entry` are mediumint); free by `git grep` on
fork/1181dev and by open check 10; no other SHEET claims it; spec in the update's header, card cites the update's stamp). Inert on a
C++ world by construction (1.8): EventAI rows only; the template flag is the C++'s own value.
1. `creature_template`: `ai_name` 'EventAI' for 10556, 160100, 160101, 160102, 160103, 160105 (160104 keeps its default AI);
   `unit_flags` | 33554432 (NOT_SELECTABLE) for 160100, 160101, 160102, 160103, 160105 (DECISIONS 7). No template `auras` (DECISIONS
   2).
2. The peon (phases: 0 asleep, 1 awake and walking or working, 2 walking home):
   - 1400001 TIMER_OOC / MISSING_AURA 27 of 17743, every 1 s, phase 0: CAST_SPELL 15 17743 on itself (PE1).
   - 1400002 HIT_BY_SPELL 8 of 19938, phase 0, under condition 1400051 (the peon has 17743): script 1400002: SET_PHASE 44 to 1; at
     +3 s REMOVE_AURA 14 17743 (PE5); at +5 s TALK 0 random -1000600 / -1000601 with the caster as the target (PE7), and MOVE_TO 3,
     walking, to the nearest 175784 within 20 yd (a buddy object; its contact point; wip check), point id 1 (PE6). With no pile in
     reach the move is skipped and the phase stays 1 (the C++'s stuck state, DECISIONS 4).
   - 1400003 MOVEMENT_INFORM 29 point 1, phase 1: TURN_TO 35 the pile; EMOTE 1 234 (a state emote, PE8); at +120 s FIELD_SET 2 the
     emote state to 0, SET_PHASE 2, MOVE_TO the home point (the spawn), walking, point id 2 (PE9).
   - 1400004 MOVEMENT_INFORM 29 point 2, phase 2: CAST_SPELL 15 17743, SET_PHASE 0 (PE10).
   - The credit stays `r6`'s row (unchanged): it now meets a sleeping peon (PE3, D2). No evade event (item 3 kept).
3. The trainees and archers (160100, 160101, 160103):
   - 1400010 SPAWNED 11: SET_COMBAT_MOVEMENT 43 off (the root's effect: they never chase; out of combat they stand, `movement_type`
     0; DECISIONS 6).
   - 1400011 (160100) / 1400012 (160101) TIMER_OOC 1 s, once per spawn or evade: ATTACK_START 26 on the nearest living 160101 /
     160100 within 3 yd (a buddy), ADD_THREAT 75 5000 (DN3). The same faction check as the C++ (none) is not needed: the buddy is the
     other entry.
   - 1400013 TIMER_IN_COMBAT 0 (and OOC for 160103), every 10-30 s, chance 50: EMOTE 1 random 18 / 15 / 11 (DN4).
   - 1400014 HP 2 at 20 % or less: FIELD_SET 2 the health to the maximum (DN5).
   - 1400015 (160103) every 1-5 s: CAST_SPELL 15 2480 on the nearest living 160104 within 20 yd, ADD_THREAT 75 5000 (DN6).
4. The commander (160102): 1400020 SPAWNED 11: START_WAYPOINTS 60 on `creature_movement_template` 160102, three points (the C++'s
   coordinates), each `waittime` 10000 and a point script 1400021 / 1400022 / 1400023: TALK 0 66162 / 66160 / 66161 (DN9, DN10);
   point 3 with orientation 5.59 (DN11); cyclic. Walk speed differs from the C++'s 2 yd/s (D12, DECISIONS 5).
5. The archer commander (160105): 1400025 TIMER_OOC 1 s, then every 25-60 s: TALK 0 66158, then TALK 0 66159 in the same script at
   +0 s (the C++ as it plays, item 2; DECISIONS 3) (DN12).
6. Conditions 1400051 (the source has aura 17743) and any buddy conditions from 1400050 up.
7. Wip checks: MOVE_TO to a gameobject buddy's contact point and to the home point; the MOVEMENT_INFORM keys of a MOVE_TO; TALK's
   `$N` from the HIT_BY_SPELL invoker; that HIT_BY_SPELL fires after `r6`'s credit has read the aura (the removal is 3 s later
   anyway); that an EMOTE of 234 sets the state; on i1 that none of 1400001-1400025 ever runs (`.npc aiinfo` reads the module class).
- Post-check: on a rows world `.npc aiinfo` reads `CreatureEventAI` for the peon; du-peons and du-den turn green with the same
  windows and their R1 `expect_fail`s are lifted; quest 5441 completes for a level 4 orc the normal way.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`, team notes), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | PE1 on no 17743 (rows today); PE3 on a count 0; PE4 on a count 2 or a second line; PE5-PE10 on a missing wire line or one out of its window; Q2 on "[INCOMPLETE]"; Q3 on "Rewarded: No"; DN1 on a target; DN2 on a trainee's move; DN3 on no `hp-`; DN4 on no emote; DN6 on no `start 2480`; DN9 / DN10 on a missing move or line; DN12 on a missing line; DN14 on an attack on Orko |
| 2. GM-set vs played | (the character: 4.1) played: the accept, the walks to 7374, to S and to E, the whacks, the selection tries, the turn-in; GM-set: the hops (Thazz'ril, the four quest peons, 7374 for du-den), god mode, the reads |
| 3. places a player cannot reach | none: the valley is open ground; the hops replace 80-140 yd walks over boar ground |
| 4. which world | `.npc aiinfo` class of Lazy Peon 7374 (W2) in each card's Setup |
| 5. shortcut kills | none: nothing is killed |
| 6. anchored windows | `u`, `u2`, `a`, `u_n`, `r`, `s`, `e`, each set by the act and inside its step; clock windows only, no `wait_for` on a line a rows world never sends |
| 7. scaled | none (the full 120 s of work is played) |
| 8. what the card does not see | the E and U rows (section 3); the facing (a shot); the commander's per-leg move count and the archer commander's gap (recorded); PE11 (recorded) |
| 9. console errors | `forbid_err` from Setup; none expected on C++ ("Script not found" lines on a rows world are the start's, before the run) |
| 10. staleness | `depends` = `core:modules/mod-zone-durotar/`, `rows:<stamp of du-rows>`, `rows:20261020190500` (du-peons), `trt:crates/trt/` |
| 11. Setup does only its subject | one hop and the W2 read; the quest by its own dialog; no clear (nothing hostile stands where Orko stands) |
| 12. the lead's faction | Orko (Horde): 5441 is Horde only, the units Orgrimmar's (4.1) |

## DECISIONS (for the reviewer; the default first)

1. The lead faction.
   - Default: **Orko** (Horde) for both cards.
   - Alternative: Rogo (the other Horde lead), the same plan; no card needs two characters.
2. How R1 makes the peons sleep.
   - Default: EventAI (a missing-aura recast in phase 0, the wake-up, the walk, the work and the way home), as the C++.
   - Alternative: only the template update `auras = '17743'` that `r6` left commented: the quest completes, but the peon never wakes
     (the aura stays, so every whack every 5 s credits again: five whacks on one peon finish the quest) and there is no cycle; it also
     acts on C++ worlds.
3. The archer commander's two lines on rows (item 2).
   - Default: copy the C++ as it plays (both lines at once, every 25-60 s).
   - Alternative: fix the module's `break` and give the rows the 5-15 s gap in the same package.
4. The peon with no pile in reach (item 1, D13).
   - Default: record only; the C++ stays, R1 copies the stuck state, and du-peons records it on 2555967.
   - Alternative: a data fix for both modes (move spawn 2555967 within 15 yd of pile 12458); then PE11 becomes an M row (it walks and
     sleeps again) and du-peons judges it.
5. The commander's walk on rows (D12).
   - Default: waypoints at his walk speed with the walk flag and the point facing sent; the speed (2.5 against 2 yd/s) and the
     facing differ and are recorded in R1's header as accepted; DN9 reads only the points, not the times.
   - Alternative: MOVE_TO legs with a speed field (if the core command takes one; wip check) to copy 2 yd/s.
6. The trainees' root on rows.
   - Default: SET_COMBAT_MOVEMENT off at spawn (no chase; they stand out of combat).
   - Alternative: a root aura (needs a spell that roots with no visual; none chosen).
7. NOT_SELECTABLE on rows.
   - Default: the template `unit_flags` (data, the same value the C++ sets on both modes; also ends RD2's attacks at once).
   - Alternative: MODIFY_FLAGS at spawn by EventAI (rows only; the units are selectable for an instant after each spawn).
8. The Pass step in du-den (DN14).
   - Default: keep it (8 s): it shows the one rows defect a new player meets.
   - Alternative: drop it; DN14 becomes U.
9. The four extra peons in du-peons.
   - Default: GM hops (`.go creature`) between them, the whacks played.
   - Alternative: walks (played; about 3 more minutes over boar and scorpid ground, with pulls to record).
10. The old card zone-quest-peon.
    - Default: keep until du-peons is green on both modes, then delete (`git rm` of the folder and its INDEX line).
    - Alternative: delete it now (du-peons covers it; the gap until du-peons runs is a few days).
11. Module defects 1-8.
    - Default: notes; the cards meet only item 1 (recorded) and item 2 (read as it plays).
    - Alternative: fix the module on `fix/du-module` (items 1-5 change behaviour) and copy each fix to the rows in the same package.

## Counts

34 mechanic rows: M 21, E 9, U 4. 20 of the 21 M are read by a card; W1 has none (a log read). PE11, PE14, Q1 and Q3 (E) are read
too (recorded or premise).

| Class | Rows |
|---|---|
| M (21) | W1, W2, PE1, PE3, PE4, PE5, PE6, PE7, PE8, PE9, PE10, Q2, DN1, DN2, DN3, DN4, DN6, DN9, DN10, DN12, DN14 |
| E (9) | PE2, PE11, PE12, PE14, Q1, Q3, DN7, DN8, DN13 |
| U (4) | W3, PE13, DN5, DN11 |

D: 14:

| Class | Count | D |
|---|---|---|
| open | 2 | D12, D13 |
| module wrong | 0 | |
| rows wrong | 9 | D1, D2, D3, D4, D5, D6, D7, D8, D9 |
| accepted | 0 | |
| equal on both | 3 | D10, D11, D14 |

Module defects: 8 items: low 3 (items 1, 2, 3), trivial 3 (items 4, 5, 6), doc 2 (items 7, 8). Rows defects: 2 (RD1, RD2, both
high). Rows wip: **needed** (R1, one package `du-rows`, ids 1400001-1400099).

Old cards: 1 touches the module (zone-quest-peon: keep until du-peons is green on both modes, then delete; section 2).

Open checks: 11 (6.1-6.11).

New cards: 2, both led by Orko (Horde):

| Folder | Cards |
|---|---|
| `Lazy-Peons` | du-peons |
| `The-Den` | du-den |
