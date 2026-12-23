# BS / BM r223 card fixes: Opus review

Opus 5.5, 2026-11-07. Target: `tc/bs-bm-r223` e7f5e5268 (parent `tc/cards-new-way` 5de404f3c). The spec is
`Claude outputs/r222-r223-reds-20261107.md` (trt repo). Core cites are read at fork/1181dev 156b0b97, benilla at eb71828b2, and the
pool rows in this tree's `sql/base`.

**Verdict: GO with conditions** (C1-C3). Every change matches the report's cause and proposed diff. No clause changes meaning, and no
clause can now pass by construction. The review commit e94cb67a2 changed nothing. C1 and C2 were then applied on the
coordinator's request (see "Applied after the review" at the end). C3 is still open.

## Changes checked against the report

| card / file | report | commit | holds |
|---|---|---|---|
| bs-zigris Pull | `.god on` for the kite, off at kse; premise: no `aura+ player 1604` in ks..kse | the same; the premise window is gk..kse (a little wider, from the `.god on` itself); `wait_for "Mode GOD : "` after each switch | yes |
| bs_cards.py `_pools()` + `trash_kill` / `trash_clear` | pooled names in the pick, `any_` read-backs, the 95 % spawn not counted | the same; asserts that the other member is in the 11.1 yd gate, is not on waypoints, and is not in the same clear | yes |
| bs-urok | 43509 pick adds Spirestone Lord Magus; 9216 `mn 6`, `any_ ["hp- 9217 0/"]` | the same | yes |
| bs-voshgajin | 44376 pick adds Crystal Fang; 10374 `any_ ["hp- 10376 0/"]` | the same (both 44376 hops) | yes |
| bs-emberseer | 9817 minimum one lower | 3 -> 2 | yes (but see C1 for the stated reason) |
| bm_cards.py / bm-dragonspawn (+ -pali) | DEADLOOK {65127: 16524}; Dragon2Pull gate on max health; Dragon2Death: ClearTarget, attacker acquire, one flagged `.die`, premise on the pick | the same. The premise is named `dlpick2` (the report wrote `k2pick`). W2's pick and `back_off` are gated too, as the report's "generator check" line asks. `kill_named` refuses a DEADLOOK entry | yes |
| SHEETs | BS ZI1, 5.1; BM DS4, the card line, BM2 19 | the same text as the report's items | yes |

The -pali card's diff is line for line the same as bm-dragonspawn's.

## Question 2: can a clause now pass by construction?

- **`.god on` in the kite hides nothing.** The god threshold is read in four places only: `Unit.cpp:890` and `:918-920` (the health
  floor at 1), `Unit.cpp:1919-1921` (the daze), and `Conditions.cpp:775` (CONDITION_PLAYER_STATE GOD). Zigris's rows 973601 / 973602
  (`blackrock_spire_as_rows.sql:225-226`, `:322-323`) have condition 0. `zig` has no god check. ZI1, ZI2 and ZI4 count `start <spell> by
  9736`, and no Pull clause reads One's health or death. `.god` acts on One: SELF_PICK is said first, and a non-player selection falls
  back to the speaker (`Commands.cpp:14374-14376`). It is off again at gko, before the hold and the kill.
- **The daze premise reads a real line.** The red run's wire has `22:52:08.397 aura+ player 1604 x1 [0x1b]` (bs-zigris wire.log 2672).
  See C2 for a small gap.
- **The UnitHealthMax 16524 gate.** `sql/base` has three "Infinite Dragonspawn" templates: 65100 (14220, dynflags 0), 65127 (16524,
  dynflags 32) and 65123 (16524, dynflags 0). 65123 is the Timeripper's guard (`black_morass_trash.cpp:552-559`, rows 6510401 /
  6510402). It exists only after 65104 is summoned, which bm-dragonspawn never does. If one were there, the gate could pick it. But the
  kill premise reads `hp- 65127 0/` on the wire, and DS4 anchors on `attack start by 65127`, so a wrong pick gives cannot-judge, never
  green. The old name-only gate accepted 65123 as well, so this is no regression.
- **The flagged `.die` is safe.** Dragon2Pull ends with `TargetUnit('player')`. Dragon2Death clears the client selection. The acquire
  sends SetSelection (`scan.rs:480` inside `commit`). If no swing selects him, `trtDL` stays nil and no `.die` is said, so One is never
  the target of a `.die`. If another attacker swings first, the gate fails: cannot-judge.
- **The pool read-backs accept nothing extra.** 9217 has one spawn on map 229 (43521), and 10376 has one (44422). Each is the other
  member of a max-1 pool whose cleared member is on the same spot (44376 / 44422: 0 yd, wander 2) or 9.8 yd off (43509 / 43521). So
  `any_` can only count the unit that took the slot. NEVER still keeps both entries out of the lists by entry.
- **The 40461 minimum.** Lowering a premise minimum cannot turn a fight clause green. A live 40461 that the clear missed is still caught
  by the fight's no-trash forbid premise (`attack start by 9817`).

## Question 3: `_pools()` against `sql/base`

- The regexes parse all 193 `pool_creature` rows.
- The cleared spawns that are in any pool are exactly 40461 (5004), 43509 (22907) and 44376 (22904).
- 22907: (43509, 0) and (43521, 15), max 1. 22904: (44376, 0) and (44422, 15), max 1. These are right.
- 5004: the creature (40461, 95) and max 1, as read. But `pool_gameobject` also has three members of 5004: 131 (84), 59206 (10) and
  407822 (6). All three are on map 0, and `_pools()` does not read them. 5004 is also one of 10 children of 5665 (max 5). The other nine
  children are map-0 thorium pools. See C1.

## Question 4: cites

- Core 156b0b97:
  - `Unit.cpp:1919-1921` (Probability 0 under the threshold), `:1901-1917` (the rear-hit roll), `:890`, `:918-920`: right.
  - `Commands.cpp:14387` (`SetInvincibilityHpThreshold`): right. The reply is "Mode GOD : [ON]" / "[OFF]" at `:14390` / `:14392`.
  - `SharedDefines.h:1332` (UNIT_DYNFLAG_DEAD 0x20): right.
  - `Creature.cpp:725-728`: the code is on 726-728 (725 is blank). Now cited as 726-728 (see the end).
- Benilla eb71828b2:
  - `unit.rs:136-140` (`unit_reads_dead`), `ui_unit.rs:907-908` (UnitIsDead), `scan.rs:236-239` (TAB drops a dead-looking unit),
    `scan.rs:750-790` (the attacker acquire): right.
  - `unit.rs` also says UnitHealthMax has no dead gate, as the report says.

## Runs

- `python bs_cards.py --check`: exit 0 (up to date). `python bm_cards.py --check`: "up to date: 22 cards".
- `trt.com lint-cards` (dist trt-0.2.0-e891ecfe-beb71828b2) on all 38 bs-* / bm-* card dirs: 38 clean, 0 errors.
- `trt.com play --dry` on the six changed cards: all six resolve ("ok: the card resolves and is self-contained").

## Conditions

1. **C1 (Low, the reason text and the generator's reach).** The second reason `_pools()` gives for 40461 is wrong for this core. It
   says "pool 5004 is one of 10 children of the mother pool 5665 (max 5), so it may not spawn at all". The core loads creatures first
   (`PoolManager.cpp:750`), so 5004 is bound to map 229. The map checker (`PoolManager.cpp:627-641`) then drops 5004's map-0 game
   objects (`:816`). It also drops 5665's nine map-0 children (`:887`), because 5004, the lowest child id, bound 5665 to map 229 first.
   So 5665 rolls only 5004, and 40461 spawns 95 % of the time. The decision (not counted) still holds on the 95 % alone. Fix the
   quote, the SHEET 5.1 line and the comment. Also make `_pools()` read `pool_gameobject` with the game objects' map, or assert that
   no same-map game object shares a cleared spawn's pool. A same-map GO group spawns first (`SpawnPool`, `:968-973`), and the count is
   shared across types (`AddSpawn`, `:82-93`). So such a GO would take a max-1 slot and the creature would never spawn.
2. **C2 (Low, optional).** `aura+ player 1604` is logged only when the aura is first applied. A refresh logs only `spell 1604 by 9736 hit
   on player` (red run, wire 2743 and 2756). A daze from before gk that was refreshed in the kite would not show. One faces Zigris
   before the kite, so this is unlikely. To close it, also forbid `spell 1604 by 9736 hit on player` in p..kse.
3. **C3 (lab, the first BM C++ run).** The run must show `dlpick2=yes dead=1` and `hp- 65127 0/`. `dead=0` means the cause is wrong
   (the report's own test). A `dlpick2=no` with his swings in the wire means his max health in the client is not 16524 (for example a
   world HP rate). Read it with UnitHealthMax before you change the gate.

## Applied after the review (coordinator's request)

- **C1.** `_pools()` now reads the pools the way the core loads them. It reads `pool_gameobject` and each game object's map from
  `tw_world_gameobject.sql`. It asserts that no map-229 game object shares a cleared spawn's pool. It drops game objects and sibling
  pools that are on another map, as `PoolManager.cpp:627-641` does. It also asserts that the mother pool is bound to map 229 by its
  lowest child (otherwise the core drops the spawn's pool and it never spawns). For 40461 the read-back still counts 2. The reason now
  reads: "alone in pool 5004 at 95 % ... (its 3 game objects on another map and 9 sibling pools on another map under the mother pool
  5665 are dropped at load, `PoolManager.cpp:627-641`)". The generator comment and SHEET 5.1 say the same.
- **C2.** bs-zigris Pull has a new premise: forbid `spell 1604 by 9736 hit on player` from p to kse, next to the `aura+` premise. The
  SHEET ZI1 row says so.
- **Cite.** `Creature.cpp:726-728` replaces 725-728 in `bm_cards.py` and BM SHEET item 19. No card quoted it.
- **Runs after the fix.**
  - Both generators were regenerated, and both `--check` runs are clean (BS: exit 0; BM: "up to date: 22 cards").
  - Two cards changed: bs-emberseer (the quote) and bs-zigris (one premise).
  - `trt.com lint-cards` on the 38 bs-* / bm-* cards: 38 clean, 0 errors.
  - `trt.com play --dry` on bs-zigris and bs-emberseer: both resolve.
