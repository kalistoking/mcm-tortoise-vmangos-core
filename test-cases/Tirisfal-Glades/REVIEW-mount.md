# Ulag's mount: C++ vs rows (SHEET 1.7 D9, 8.2 R2)

Opus 5.5, 2026-11-09. No run, no DB, no lab: the runs' logs and shots, the core on fork/1181dev **45b004d27** and the wip
`Claude outputs/d6-wip/ti-rows` (trt repo) read.

## The observation

ti-door, runs w1 / w2-20261109-222840 (`<wow>/source/tortoise-runs/`): on w2 (C++, module loaded) Ulag the Cleaver 6390 stands in the
doorway on a horse. On w1 (rows, module off) he is on foot. Both summons land at 2390.3 336.5 at 260 / 260 hp.

## What the client got

The wire log does not decode UNIT_FIELD_MOUNTDISPLAYID. It does show who fights whom, and that is the difference:

| | w2 (C++) | w1 (rows) |
|---|---|---|
| ti-door, Door alone: summon (`seen 6390`) | 22:31:45.994, door `go~ 176594 1 -> 0` in the same batch | 22:31:46.035, same batch |
| his target | none until `attack start by 6390` at 22:31:58.744, 12.7 s later, when One walks in for the fight | `target 6390 -> player` **in his create batch**, first melee at 22:31:48.185 |
| ti-ulag, Door: summon | 22:29:41.058; his first attack 22:30:09.775 (the Fight step) | 22:29:41.003 with `target 6390 -> player`; melee at 22:29:43.086 |
| shot `01-ulag.png` (ti-door) | Ulag behind the half-closed door, no target circle | Ulag in the doorway, red target circle, fighting One |

Two runs per world give the same pattern. On rows he enters combat at once; on C++ he does not until One moves.

## Cause

1. **The mount is template data, the same on both paths.** `creature_template` 6390 has `mount_display_id` 10720 (`w0510:6998`,
   and the base `tw_world_creature_template.sql`). A summon with no `creature_addon` row takes it in `Creature::LoadCreatureAddon`
   (`Creature.cpp:2822-2826`) and mounts. Both paths make him through the same `WorldObject::SummonCreature` (`Object.cpp`; the
   rows through `ScriptCommands.cpp:749`). The core then **unmounts a creature that enters combat** (`Creature::OnEnterCombat`,
   `Creature.cpp:3539-3540`).
2. **The aggro check at his entry.** `Map::Add` -> `Unit::AddToWorld` runs an instant AI notify (`Unit.cpp:8945` ->
   `ScheduleAINotify(0)`, `:10943`). Its `canStartAttack` ends in `IsWithinLOSInMap` (`Creature.cpp:4022`). His aggro radius
   against a level 60 is the 5 yd minimum (`Creature.cpp:2070-2115`, detection 18), and One stands 4.8-4.9 yd away. A closed door's
   model blocks sight (`GameObject.cpp:2543-2544`, collision on while `GO_STATE_READY`).
3. **The order of summon and door.**
   - **C++:** the hook runs inside `GameObject::Use` (`GameObject.cpp:1581`) before `UseDoorOrButton` (`:1599`), so Ulag enters
     while the door is closed. No sight, no aggro, he stays mounted. Nothing re-checks until One or he moves
     (`Unit::OnRelocated`, `Unit.cpp:10959-10975`).
   - **Rows:** the door's row has flags 0, so the core opens the door in the use (`:1599`). The generic script is only scheduled
     (`Map.cpp:2828`) and runs at the next `ScriptsProcess` (`:1260`), with the door open. He sees One at once, his create packet
     already carries the target, he enters combat and unmounts.

The wip README already accepts the one-tick delay ("Accepted differences: Timing", SHEET D4). It did not see this consequence.

## Which side is right

The C++ is the reference, and nothing proves it wrong: he is summoned before the door opens, so he waits, mounted, behind it.
**The rows are wrong (R2).** This is not a world DB difference: both worlds load the same template and the summons' runtime
guids have no addon. The operator's SELECTs below confirm it.

## Proposed rows fix (R2, a delta to `ti-rows`; Opus GO-review before the sha goes)

```sql
UPDATE `gameobject_use_generic_script` SET `flags` = 2 WHERE `entry` = 176594 AND `script_id` = 10459302 AND `flags` = 0;
INSERT INTO `generic_scripts` (`id`, `delay`, `priority`, `command`, `datalong`, `datalong2`, `datalong3`, `datalong4`, `target_param1`, `target_param2`, `target_type`, `data_flags`, `dataint`, `dataint2`, `dataint3`, `dataint4`, `x`, `y`, `z`, `o`, `condition_id`, `comments`)
  SELECT 10459302, 0, 2, 11, 0, 3, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 'Mausoleum door - opens after Ulag is summoned' FROM DUAL
  WHERE NOT EXISTS (SELECT 1 FROM `generic_scripts` WHERE `id` = 10459302 AND `priority` = 2);
```

- With flag 2 (`GO_USE_HANDLED_IF_MET`) the use ends at the rows only when the door's condition passed (quest incomplete, the
  trigger within 30 yd, no loaded script). Then the steps run in priority order (`ORDER BY id, delay, priority`):
  1. the trigger reset;
  2. the summon, with the door still closed;
  3. OPEN_DOOR, whose source is the door (`ScriptCommands.cpp:782-817`). 3 s is the template's autoclose (196608 / 0x10000).
- Without the quest the condition fails, so the core opens the door as before (MD2). On a C++ world 230121 fails: nothing
  changes (D6).
- Residuals for the GO-review:
  - a handled door use skips the core's dismount of a mounted user (`GameObject.cpp:1578-1579`) and the door's
    `gameobject_scripts` start. Open check 4 expects none for 44816.
  - OPEN_DOOR does nothing on a door that is already open. The core's `UseDoorOrButton` does nothing there either (loot state
    not READY).
- The undo: `flags` back to 0 and delete (10459302, priority 2).

## The cards

ti-ulag (step Door) and ti-door (step Door alone) now read D9 in the step where Ulag appears, before One moves:

- `mount_read`: a player's pick of Ulag, a recorded Lua `ti mount pick=ulag|none`, then the GM read `.debug fields show 133 uint`
  (UNIT_FIELD_MOUNTDISPLAYID, index 133 = OBJECT_END 0x06 + 0x7F; no client call reads a unit's mount).
- Expect `Value of index 133 : 10720` (chat, `mt`..`mte`).
- Forbid `target 6390 -> player` / `attack start by 6390 on` / `melee by 6390 on` (wire, from the use `u` to `mte`).

Both expect the C++ state on both worlds, so today's w1 goes red in that step. Every other clause is unchanged. `ti_cards.py`
regenerated, `--check` clean, `lint-cards` 0 errors, `play --dry` ok for both.

First-run point: the read relies on One not moving between the click and `mte` (the shot, the pick and the read do not move him).
A pick that fails reads One's own field (0). The recorded pick line tells that apart from a rows red.

## SELECTs for the operator (w1 and w2)

```sql
SELECT `entry`, `mount_display_id`, `detection_range`, `display_id1`, `faction` FROM `creature_template` WHERE `entry` = 6390;
SELECT * FROM `creature_addon` WHERE `guid` IN (8001199, 8001201, 8001204, 8001206);
SELECT `entry`, `flags` FROM `gameobject_use_generic_script` WHERE `entry` = 176594;
SELECT `id`, `priority`, `command`, `datalong`, `datalong2`, `data_flags` FROM `generic_scripts` WHERE `id` = 10459302 ORDER BY `priority`;
SELECT `id`, `command`, `datalong` FROM `gameobject_scripts` WHERE `id` = 44816;
```

Expected on both worlds: 10720 / 18, and no `creature_addon` rows. On w1: flags 0 and p0-p1. No `gameobject_scripts` row for 44816.

## After ti-rows2

Opus 5.5, 2026-11-10. No run, no DB, no lab: the runs below, the core on fork/1181dev **71173b2be** (`git show`), trt's
`crates/trt/src/testrun/wire.rs` read. Question: ti-door on rows w1-20261109-225853 is still red in Door alone after the
dated update 20261110000000 (door use row flags 2, 10459302 p2 OPEN_DOOR).

### What 1742 is

The wire printer names a creature by its **entry** (`wire.rs:158-170`, `who()`): `player` is One, a creature is its entry, another
player `player-<guid>`. The guid `0xf1300006ce00853f` is high 0xF130 (unit), entry 0x0006ce = **1742**, low 0x853f = 34111.
1742 is **Deathguard Bartholomew** (base `tw_world_creature_template.sql`: level 55, faction 71, detection 18, `GuardAI`), spawn guid
34111 (`base/tw_world_creature.sql`, 2289.3 391.4, movement type 2: a waypoint patrol). He is a third unit, not One.

### The run (w1-20261109-225853, ti-door, `wire.log`)

| line | time | |
|---|---|---|
| 588 | 22:59:54.991 | `move 1742 walk to 2349.6 331.5 38.4 4 pts 9679 ms`: the patrol leg south, past the door's west |
| 594 | 22:59:56.791 | `seen 6390 hp 260/260 at 2390.3 336.5`: Ulag created **with no target** (no `target 6390 -> player` in the batch) |
| 597 | 22:59:56.841 | `go~ 176594 state 1 -> 0`: the door opens 50 ms after the create (p1 then p2, as ti-rows2 meant) |
| 598-600 | 22:59:57.074 | `attack start by 1742 on 6390`, then `by 6390 on 1742`; `move 1742 stop at 2351.5 350.4` |
| 619-621 | 22:59:59.457 | `melee by 1742 on 6390 382`, `hp- 6390 0/260 (-260)`: the guard kills him |
| lua.log | 23:00:09.457 | `ti mount pick=none` (no living Ulag); trt.log: `Value of index 133 : 0` = One's own field |

Ulag never targeted One: the first `target 6390 -> player` (line 667, 23:00:29) is the Kill step's second Ulag (`0x...166e`).
The red forbid line was `attack start by 6390 on 1742` (his answer to the guard), and the 0 is a read of One.

### Why the guard attacks, and why not on every run

- At Ulag's entry the instant notify (`Unit.cpp:8945` -> `:10943`) runs both ways for every creature near
  (`GridNotifiersImpl.h:79-83`, `CreatureCreatureRelocationWorker`): the guard's `MoveInLineOfSight(Ulag)` runs with the door still
  closed and fails its LOS test (`GuardAI.cpp:83`). That is the same blocked sight D9 rests on.
- The guard is walking: each move schedules his own notify (`Unit.cpp:10959-10975`, `Visibility.AIRelocationNotifyDelay` 1000).
  The next one came 233 ms after the door opened. His radius on Ulag is `GetAttackDistance` (`GuardAI.cpp:62`): detection 18
  minus the level difference 11 - 55, capped at -25 (`Creature.cpp:2085-2099`, `Creature.h:537`) = **43 yd**. Ulag is hostile to
  him (`GuardAI.cpp:81-83`). At 2351.5 350.4 he stood 41.2 yd from Ulag with sight through the open door, so he attacked.
- The summon is the same on both paths: C++ `pPlayer->SummonCreature` (`tirisfal_glades.cpp:59`), rows TEMP_SUMMON with the source
  swapped to the player (`ScriptCommands.cpp:749`, `WorldObject::SummonCreature` `Object.cpp:2206-2271`). No owner, no faction,
  no attack target (`dataint3` -1, `ScriptCommands.cpp:766`), no run flag. Nothing in the row makes Ulag a different target for a
  guard. The guard's choice depends only on where his patrol is in the 3 s the door is open.
- The C++ runs had him elsewhere. w2-20261109-225853 (same minute): the same leg began 22:59:50.409, so at the summon
  (22:59:56.743) he was 6.3 s into it, about 2350.4 339.9 to 2349.6 331.5 while the door was open. That is 40-41 yd, but at a
  bearing of 175-187 degrees from Ulag against 160 degrees on w1; Ulag faces 2.26 rad (130 degrees), out of the door gap.
  Estimated from the leg ends, not read: the mausoleum wall most likely blocks that sight. w2-222840 ti-ulag and w2-230819
  ti-ulag: the guard on the legs at 2361-2375 300-316, south. No `attack start by 1742 on 6390` on any C++ run.
- **The rows after ti-rows2 are right.** w1-20261109-230046 and w1-20261109-230819 (ti-ulag, rows): the door opens 49-50 ms after
  `seen 6390` (23:01:38.964 -> 39.013, 23:09:11.435 -> .485), no target in the create batch, and D9 reads **10720, PASSED**
  in the Door step of both. Before ti-rows2 (w1-222840) the create batch carried `target 6390 -> player`.

### Verdict

The red is **not** a rows defect and the D9 analysis stands. No R2b. It is a card defect: the Deathguard Bartholomew patrol
can fight Ulag through the open door on either world, which unmounts or kills him, and the card read that as D9. The one
visible difference (the door's `go~` arrives one packet, 50 ms, after the create on rows; same batch on C++) is the
next-pass timing already accepted (D4) and does not change who sees whom: the guard's check comes after the door opens on both.

### The cards (supersedes "The cards" above)

- The D9 read is now a step **Mount** of its own after the use's step (ti-ulag after Door, ti-door after Door alone). Its premises:
  `ti mount pick=ulag`, and no `on 6390 [` on the wire from the use to the read (no unit attacks Ulag; One does not attack
  before the read). A guard fight makes it nelze, never red, and never turns the use step's summon clauses into nelze.
- The forbid on One in the use step and in Mount is narrowed to `target 6390 -> player`, `attack start by 6390 on player`,
  `melee by 6390 on player`: his fight with the guard is not D9's subject.
- `pick_alive` (both cards, every pick) holds only when two ticks 0.3-3 s apart both read the living unit. ti-ulag r369 (both
  modes, w1-20261109-230819, trt.log UTC 22:09:21.418 `clear`, 21.434 step Ulag starts, no `by-name` line, 21.951 `ti pick=none`): the until's first tick
  read the Ulag that the Door step's Lua ClearTarget had not yet cleared, passed, and the clear landed after. ti-door's Door alone
  pick follows no ClearTarget (the last is the Setup's), so it did not fail that way; it is the same helper and is fixed with it.
- The step marks of the ul2 windows moved with the new step (Ulag s4, Again s5, Fight s6). `ti_cards.py --check` clean,
  `lint-cards` 0 errors on both, `play --dry` ok on both.

### SELECTs for the operator (w1 and w2)

```sql
SELECT `entry`, `name`, `level_min`, `level_max`, `faction`, `detection_range`, `ai_name` FROM `creature_template` WHERE `entry` IN (1742, 6390);
SELECT `guid`, `id`, `position_x`, `position_y`, `movement_type` FROM `creature` WHERE `guid` = 34111;
```

Expected on both: 1742 level 55, detection 18, `GuardAI`; 6390 level 11, detection 18; guid 34111 movement type 2. Equal rows on
both worlds confirm the guard is world data shared by both modes.
