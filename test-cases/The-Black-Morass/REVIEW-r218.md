# BM1 r218 fixes: Opus review

Opus 5.5, 2026-11-07. Target: `tc/bm1-sheet` acc20e61d (parent f96cf0f28), `bm_cards.py`, the 7 regenerated cards, the SHEET. The author's
analysis is `Claude outputs/bm-r218-20261107.md` (trt repo). The runs are `tortoise-runs/{i1-20261107-202421, i2-20261107-202419,
i3-20261107-202421, w1-20261107-202356}`. Round 1's review (e219ecbf1) left no file, so this file is the record for r218.

**Verdict: GO with conditions** (C1-C3 below). Every claimed cause holds against the run files. The fixes do what they claim, and
nothing else in the cards moved. This review adds three small fixes: the epochronos wait after a hop, and two SHEET lines.

## Causes checked against the runs

| claim | evidence read | holds |
|---|---|---|
| Dragon: the pulled 65100 tripped its own forbid | i1 wire 1172 `20:40:32.235 attack start by 65100 on player [0xf13000fe4c271b13 -> 0x1a]`; 0x271b13 = 2562835 = `DR_PICK`. i3 `20:36:21.261`, the same guid | yes |
| Dragon2Death: walker 2567942 joined and took the name-gated `.die` | i1 `20:41:04.871 attack start by 65100 [..272f06]` (0x272f06 = 2567942) inside Dragon2Pull, then `20:41:21.789 hp- 65100 0/14220 [..272f06]`, and the 65127 `attack stop` at 20:41:27.531 (it lived). i3: `20:36:53.881` attack, `20:37:10.867` kill. The walker is seen walking its route through the fight area all along (wire 762-1225) | yes |
| 2567942 spawns 63 yd off, its route passes 18 yd from the pick; 2567944 passes 37 yd from the pair | recomputed from `sql/base`: spawn 63.1 yd, route min 18.2 yd; 2567944 route min 37.0 yd from 2562893 | yes |
| epochronos w1: the walk back ran off the ledge, and One was put on map 1 | trt.log `19:28:57.715Z walk 133.6 yd -> walked 134.7 yd, blocked at X -1276.7 Y 7062.8`, `19:28:59.503Z worldport: mapId 1 @ [-8453.4, -4690.7]`; lua `20:29:09.170 ep9near=no d=13638` | yes. The console has no `UNDERMAP` line for it, so "undermap repop" is inferred; the fix does not depend on the exact cause |
| shades w1: the fight drifted into the way out 1629 | trt.log `19:35:02.090Z area_trigger: entered 1629 on map 269 at [-2004.32, 6596.07]` (69.4 yd from 1629's centre, inside r 70) after Death Coil 28412 (wire 20:35:00.773, then `move player run`, the horror) | yes |
| chronormu CH6: Enrage at a+124.0 C++ / a+124.9 rows | i2 a = 20:27:00.340: Sand Breath start 20:29:00.314, Time Lapse 20:29:02.314, `start 12686` 20:29:04.331 = a+123.99. w1 a = 20:24:53.700: Time Lapse 20:26:54.084, Sand Breath 20:26:56.317, Enrage 20:26:58.567 = a+124.87 | yes |
| i2 epochronos FERR is chronormu's | console `20:29:04.295 [map 269 inst 104] ... entry 50117 ... -1000001`. Chronormu's trt.log says `InstanceID: 104`, epochronos's says `InstanceID: 106`. The time matches chronormu's Enrage (20:29:04.331) | yes (trt item) |
| soldier SO2: the C++ soldier never pleads | i1 has none of the five plea texts in WoWChatLog or any log (i3 has one). Code: `Unit.cpp:5514-5541` (SetFactionTemplateId adds NO_SEARCH_FOR_OTHERS when hostileMask is 0 and no search flags are set); faction_template 7 = `(7,7,0,0,0,0,...)`, hostileMask 0; creature_template 50109 faction 7; `GridNotifiersImpl.h:63` (CallAIMoveLOS skips the state); `Creature.h:958-966` (EnableMoveInLosEvent clears it); `CreatureEventAI.cpp:85-86` (an OOC_LOS event calls it); `tra:48` MoveInLineOfSight. The only other caller is `Creature.cpp:640` (CanAssistPlayers), which faction 7 does not reach | yes |

## Fixes checked

- **`no_trash(own=...)`.** `without = ["[0xf13000fe4c271b13"]` matches only a line that has this guid first in its brackets (the
  caster). `judge.rs:2296-2318` bars the (time, caster) of such lines, so only the boss's own lines are left out. Another 65100 (another
  caster) is still forbidden, and a line where the boss is only the target does not match the text. `guid_of` gives 0xf130 + entry +
  low guid, the same as the wire (0x271b13, 0x271b5b). The new generator error fires: dropping `own=` from the Dragon call stops with
  `no_trash(dragon): the pulled entry 65100 is among the clear's entries`.
- **bm-whelp `own=(65103, 2562907)`** replaces `drop=(65103,)`. The forbid now reads 65100 + 65103 with the whelp's own guid left
  out (0x271b5b is the pulled whelp on i1 20:36:56.324 and i3 20:30:43.242). It is stricter than r217's rule and still correct.
- **`clear_list` by route.**
  - The source is `sql/base/tw_world_creature_movement.sql` (`id`, `point`, `x`, `y`, `z`, ...). The regex matches the column order.
  - No dated update in `sql/database_updates/world` touches any map-269 guid, so `sql/base` is the whole source.
  - Of the 11 `movement_type 2` spawns, 6 have no `creature_movement` rows: 65126 x3, 65128, 50105 and Mossheart 65124. None of
    their entries has `creature_movement_template` rows, so no path is missed.
  - `creature_groups` has no map-269 members, so the leader branch is inert here.
  - I ran the f96cf0f28 and acc20e61d generators side by side: only `CLEAR["dragon"]` differs (it gains 2567942 and 2567944), and the old
    generator against the new tree lists exactly the 7 claimed cards as changed.
- **Dragon2Pull forbid.** 65127 is not in the entries (50106, 65100, 65101), so the forbid has no `own`. A joiner now reads as a
  premise n/a. Dragon2Death's `hp- 65127 0/` is a premise too, so a wrong kill can never turn green.
- **The walkers' second hop.** Each walker's second hop lands at its corpse. The 11.1 yd name gate cannot reach the pick (at least
  18 yd from 2567942's route) or the pair (at least 37 yd from 2567944's).
- **epochronos.**
  - The `.gps` read, then the hop only beyond 60 yd. The hop is marked FALLBACK, setup. C++ i2's 8 yd walk is unchanged.
  - EPO_Z -14.32 is the spawn's own z.
- **shades.**
  - SUMMON_SPOT (-1964, 6556) is 43.1 yd from the entrance and 125.8 yd from 1629's centre (55.8 yd outside r 70).
  - No spawn's route comes within 157 yd of it (65128 2563298), so `trash = "keep"` still holds.
  - The go_to fallback hops back to the entrance and is marked.
- **chronormu CH6 window 119..128.**
  - `chr:114-120`: the frenzy is `DoCastSpellIfCan(SPELL_ENRAGE)`, retried each update until CAST_OK.
  - All three timers are fixed: Sand Breath 30 s, Time Lapse 40 s, frenzy 120 s. So at a+120 Sand Breath and Time Lapse are due
    together, and their two 2 s casts push the Enrage to about a+124 by design. Rows 5011705 / 5011706 / 5011707 (`rows:278-280`,
    `rows:500-501`) use the same intervals, and the runs show the same result.
  - The window is still a real assertion. A timer at 90 s, at 150 s or missing is red. Its 4 s slack over the two-cast bound only
    absorbs lag.
  - The emote window is 119..129 (C++ red by design, D15).
  - The hold to 130 and the heal at 125 mirror the 118/125 pattern of r217. The Evade push is a separate step, not anchored on a.
- **The -pali twins.** `pali_twins` derives them from the originals. Their diffs in acc20e61d equal the originals' line for line
  (bm-dragonspawn vs -pali, bm-whelp vs -pali).
- `python bm_cards.py --check`: up to date (22 cards). `trt.com lint-cards`: 0 errors on all 7 changed cards. `play --dry`: all 7
  resolve.

## Changed in this review

1. **bm-epochronos Death: a wait after the hop** (generator + card).
   - The problem: after the hop, Epochronos still has up to 134 yd to run (the w1 drift). The card gave him only 4 s + 6 s + the pick
     before his `.gps` read, so `ep9near` would read "no" and leave EP9 unjudged in exactly the case the hop exists for.
   - The fix: the hop sets `trtEPH`, and only then an `until` (1 s, max 25) holds until a living Epochronos is selected within
     CheckInteractDistance 4. After 25 s the card goes on regardless (the premise then judges). The distance is read before the
     `TargetByName`, because the read lags a frame.
   - The walk branch is unchanged (trtEPH is nil there).
2. **SHEET 8.2 item 22:** the old "Fix: skip GMs (`IsGameMaster()`) like the rows." line was left under the new text and contradicted
   it. Removed.
3. **SHEET CH7:** "push to 80 % at a+125" now reads "after the fight's a+130 hold", because the Fight step holds to 130.

## Conditions

- **C1 (false red, round 3).** On a C++ world, bm-chronormu's expected FERR (-1000001 at about a+124, D15) is held against every card
  running in parallel on the same world. The cause is the trt Standing item: the place stays "unnamed" after the way out. That is what
  made r218 i2's bm-epochronos Death red. Until the trt item is fixed, either run bm-chronormu alone on its C++ world, or read any FERR
  whose `[map 269 inst N]` is not the card's own instance (`.gps` / `.trace state`) as foreign before you call it red.
- **C2 (open coverage).** No `-pali` twin ran in r218, so RG4, WH3, AN4 and HB8 have no verdict on either mode yet, not green.
  - Round 3 C++ must run all four twins: bm-dragonspawn-pali, bm-whelp-pali, **bm-antnormi-pali and bm-harbinger-pali**. The last two
    are missing from the author's round-3 list.
  - bm-harbinger-pali needs Two grouped (HB8).
  - The rows verdicts for these four clauses remain open. Rows have no rounds left, so the board must say so; it must not count
    them as green.
- **C3.** The w1 epochronos and shades fixes are not yet proven on rows. They only take effect when a fight drifts.
  - On C++ round 3, bm-epochronos should log `epback=walk` (i2 walked 8 yd).
  - bm-shades should log `goss=walked`. A `goss=hop` means the walk fell short and the summon is back at the entrance (the old drift
    risk).

## Round-3 list (the author's, amended)

- Must run (C++): bm-dragonspawn, bm-dragonspawn-pali, bm-whelp-pali, **bm-antnormi-pali, bm-harbinger-pali** (C2), and bm-chronormu
  alone on its world (C1). In bm-chronormu, CH6 timing should be green; the emote and CH7 stay red by design.
- Worth a confirmation: bm-epochronos (now with this review's wait), bm-shades, bm-whelp.
- Expected red, no rerun: the author's list (SO2 BM2 22, TR5 BM2 20, RO4 BM2 6, GE6/GE7 BM2 3, bm-instance Fall BM2 21).
