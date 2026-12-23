# Opus review: st-r220 (681ffc380, tc/sh1-sheet)

Reviewed 2026-11-07 against `Claude outputs/r220-reds-20261107.md` (trt main), the r220 runs in `tortoise-runs`,
fork/1181dev `modules/mod-stratholme/src/instance_stratholme.cpp` and `sql/base/tw_world_*.sql`. Parent c13b210c6 was
already reviewed. No DB, no lab.

**Verdict: GO with conditions.** The fixes address the causes the r220 note proved. One defect found and fixed here
(the Away's first leg), and st-baron-run gets the same corridor walk as the clock card.

## Causes and fixes

| r220 red | Cause (checked) | Fix in 681ffc380 | Review |
|---|---|---|---|
| ra_chain undead loose | i2 wire: 34 unique Mindless Undead 11030 guids at d+5, they walk to 3941.29 -3394.84 and pile onto One; `hp- 10394 0/` 2 (C++) vs 5 (rows) | 34 name-gated `.die` kills, premise = 34 seen, guards at rm1 + 63 s from stamp trtRM | OK. The undead are a Ramstein-death side effect; RA8 (34 at d+5) stays measured in st-ramstein (`nc("sl", [11030], 34, 34, ...)`). Killing them in the Baron cards is player setup for a later boss, not a loosened clause. |
| Pull "walk in blocked" (both modes) | One walked the square straight at the room; the only open path is the guards' corridor 4033.34 -3419.75 -> 4032.84 -3380.57 (zig4/zig5 open at the guards' spawn, inst ~1010-1031) | Pull walks the corridor first | OK. Applied the same to **st-baron-run** (same blocked walk-in, same generator path); it was missing. |
| Room hop "fell" | The hop target was off the floor | marked FALLBACK `.go xyz` to the room floor | OK; wording now "ended under the map" (the server's undermap recall, not a fall). |
| ATT_STAND | 136.54 below floor + 0.25 | 136.80 | OK (+0.2544). The r219 fall could not be confirmed from the console XYZ (mixed with selected-unit gps), but the value is right by the rule. |

## Defect fixed in this review

The Away's first leg in st-baron-clock (r220 hop `gow1`) went to 3933.53 -3420.68 116.561: no floor there, and it lies
past the slaughter gate 49594 (shut except 91 s after Ramstein's death). Now the Away walks back down the guards'
corridor (`route(sp(BARON_G), [BG_TOP, BG_FOOT], "w", tol=6)`), then `go_to` the gauntlet point **GAUNTLET_IN**
3735 -3596 142.62 (vmapfloor 142.3682 Stratholme_B.wmo, +0.2518) with a marked FALLBACK hop; 3D check, tol 14.
Zig4/zig5/6911 are open after the Baron's evade/FAIL (BV2), so no hop passes a shut door.

## Judge clauses

BR3-BR6 windows are unchanged. The C++ Baron clock runs 0.9 % slow (map diff cap, module item SH2-clock), so the C++
BR reds stay red until SH2-clock; the card keeps its real-time windows. No expect/forbid was widened; the new premise
fails to n/a (never green) if the undead count is short.

## Floors (vmapfloor map 329, rule floor + 0.25)

| Point | Delta |
|---|---|
| BG_FOOT 4033.34 -3419.75 116.61 | +0.2569 |
| BG_TOP 4032.84 -3380.57 120.01 | +0.2589 |
| Room hop 4045.71 -3357.38 115.31 | +0.2517 |
| ATT_STAND 3420.36 -3076.07 136.80 | +0.2544 |
| GAUNTLET_IN 3735 -3596 142.62 (new) | +0.2518 |

Pre-existing, outside this commit (owner):
- the gz()-interpolated legs in st-attunement / st-balnazzar: 3402.07 -3288.71, 3411.21 -3182.39, 3399.82 -3277.37 and
  3406.73 -3159.7, all at z 144.635. These are far off the floor (r219 hops landed at 126.87 / 154.83 / 159.45);
- gor1 3727.29 -3599.08 142.22 (-0.147);
- goq1/goqn 3724.8 -3601.5 142.3 (-0.04);
- 3663.23 -3619.14 137.984 (+0.08);
- 3413.63 -3042.04 136.534, 3392.92 -3395.03 143.135 and 3590.87 -3643.22 138.491 (about +0.000).

## Checks

- `st_cards.py --check`: up to date, 18 cards.
- `lint-cards` (dist trt-0.2.0-54b16c5a-beb71828b2) on the 18 st- cards: clean, 0 errors. The 62 errors in the folder
  are the old hand-made `_events/a22*` cards, which st_cards.py does not generate.
- `play --dry`: OK for st-attunement, st-balnazzar, st-baron-clock and st-baron-run.

## Conditions

1. Rerun st-baron-clock and st-baron-run in both modes. The undead premise must come out at 34, and Pull/Room/Away must
   reach without the FALLBACK hops.
2. Timing note: the undead loop takes about 120 s, so the guards (rm1 + 60) spawn mid-loop and `hold_until(trtRM, 63)` is
   moot. A tab-target may hit a guard. A short count gives n/a (premise), never a false green. If a short count recurs,
   stamp trtRM after the loop.
3. The owner moves the pre-existing off-floor points above to floor + 0.25 (gz() legs: take z from vmapfloor, not the
   nearest spawn).
4. C++ BR3-BR6 stay red until SH2-clock lands. Do not widen them.
