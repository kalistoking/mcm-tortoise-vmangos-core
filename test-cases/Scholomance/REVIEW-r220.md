# Opus review: so-r220 (01c54814e, tc/so2-r220)

Reviewed 2026-11-07 against `Claude outputs/r220-reds-20261107.md` (trt main), the r220 runs in `tortoise-runs` and
fork/1181dev `modules/mod-scholomance/src/instance_scholomance.cpp` and `boss_darkmaster_gandling.cpp`. No DB, no lab.

**Verdict: GO with conditions.** so-ras fixes the proven cause. so-gandling-rooms' six-gate premise had a loophole,
which is closed in this review.

## so-ras

- **Cause (checked).** The pack attacked at 21:42:39.288. Chill Nova threw One into it. One reached max health 2699 at
  21:43:01.126 and died at 21:43:04.581.
- **Fix in 01c54814e.** CLEAR["ras"] kills the pack. A Pull premise forbid keeps One alive (n/a, never green, if he
  dies). keep_until is set, and 10500 is added to TRASH_NAME.
- **Assessment: OK.** Clearing trash before a pull is player setup. The premise only makes the card n/a. No Ras clause
  was widened.
- **Notes.** 48900 never joined in four runs. 48902 and 48905 stand at a similar distance and are not cleared. If they
  join, the Pull premise catches it (n/a), and they would be the next CLEAR candidates.

## so-gandling-rooms

- **Cause (checked).** `go~ 177375 state 1 -> 0` came at 21:39:08.235 with no `hp- 1853` line and One alive
  (492785/500000). The gate opened from a room's guards dying, so the gate half of the premise is right.
- **Loophole found.** Gandling's evade opens the same six gates (JustReachedHome -> SetData FAIL, `gan:100-104`,
  `inst:178-199`). Round 3 (i2-20261107-093330) had One die and Gandling evade in this step. A gate opening therefore
  stood in for the kill even when One had died and Gandling only reset.
- **Fix (this review).** A premise forbid `hp- player 0/` between dg and de: One must live from the gate read to the
  kill's end, otherwise the step cannot be judged. With One alive, Gandling cannot evade from a wipe. A gate going
  1 -> 0 then means a room cleared or his death, and the kill expects are untouched. Mirrored in SHEET.md GA13.
- **Assessment.** Two things now hold. The room gate is shut at dg (premise). One lives through dg..de, so there is no
  wipe evade. A gate going 1 -> 0 in d..de is therefore his death, unless he evades for another reason in that 4-6 s
  window with One alive and GM off: a leash, or a threat drop after the third portal (the card's own guess, "Gandling may
  evade once One is ported"). That residual is narrow, and the Evade step forces its evade with `.gm on`, not naturally.
  It is still not proven away, so see condition 3. GA13 (`GO State: 0` x6 after the kill) and its window are unchanged.

## Checks

- `so_cards.py --check`: up to date, 14 cards.
- `lint-cards` (dist trt-0.2.0-54b16c5a-beb71828b2): 14 cards clean, 0 errors.
- `play --dry`: OK for so-ras, so-gandling-rooms and so-gandling.

## Conditions

1. Rerun so-ras in both modes.
2. Rerun so-gandling-rooms on C++ on a build that has 0a5ef1982, then on rows.
3. When the kill premise is met only by its gate alternative (no `hp- 1853 0/`), read the run's wire around d..de for
   an evade before calling GA13 green: Gandling back at full health, or `attack stop by 1853` before the kill command.
   The owner may add a positive death read after the kill (for example a GM `.npc near` / corpse read from the hall
   hop). Until then this is a manual read on gate-only greens.
4. If 48902 or 48905 joins a so-ras pull, add them to CLEAR["ras"].
