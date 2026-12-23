# Review: bm -pali twins after r227 (8cf9977d2)

Reviewer: Opus, independent. Spec: `Claude outputs/r227-reds-20261108.md` fixes 2-5.
Cards: bm-dragonspawn, bm-dragonspawn-pali, bm-whelp, bm-whelp-pali, bm-harbinger-pali.

## Verdict: GO with conditions

One defect is fixed in this review (RG4 distance). Two premises are tightened.
`bm_cards.py --check` is up to date (22 cards). `lint-cards` is clean on all 22 generated bm-* cards.
The 20 errors are in the 8 old hand-made cards (b119, a46, a46c, ar01, a20, a20i3, b120, b120b), the same as before.
`play --dry` resolves all five cards and bm-harbinger.

## RG4 (bm-dragonspawn, bm-dragonspawn-pali)

- The charge is still the AI's choice. C++ `tra:245-256`: after 5 s, every update, `GetHostileCasterInRange(0, 50)` walks the threat list (`Creature.cpp:3647-3661`).
  It charges only while the target `IsNonMeleeSpellCasted`. Rows 6510103 is event 13, "victim casting" (`CreatureEventAI.cpp:318-325`). The card only casts. Nothing forces the charge.
- The Holy Light cast is what draws it. Without a cast, neither mode charges.
- The clause reads `start 22911 by 65101` with no target. That is enough here: One is the only player on the pair's threat list (dragonspawn-pali has no Two).
- **Defect, fixed:** 18 yd was too close. The 8-25 yd range is a combat distance (`Object.h:908`, `CreatureAI.cpp:110-119`).
  The Riftguard's reach is 2 (display 18040) x scale 1.8 = 3.6. One's reach is 1.5. So 8 yd is 13.1 yd centre to centre.
  From 18 yd, an 8 yd/s chase (run 1.14286) is under 8 yd after 0.6 s. The rows tick every 500 ms. A failed cast re-arms the event for 15 s.
  So the rows had a coin toss. A red would have looked like a rows defect.
  The spot is now -1469.6 6968.4 -187.64: 24 yd west of the pair, 25.1 and 23.5 yd from the two spawns, combat distance 18-20 yd. That leaves 1.4 s before 8 yd.
  The platform ends at 21 yd on the old 210 deg line and at 27 yd on 180 deg.
- Floor: `vmapfloor point 269 -1469.6 6968.4 -187.64` gives -187.89, one surface, with the slab's underside 8 yd below. z = floor + 0.25.
- Line of sight: `vmapfloor batch` along the lines from the midpoint and from both spawns. The floor rises smoothly from -191.3 to -187.9. There is no jump. The ceiling stays 5.7 yd or more above the eye line.
  Limit: vmapfloor sees WMO surfaces. A thin wall with no top face, or an M2 doodad, would not show.
- `.go xyz` is `TeleportTo` with no `TELE_TO_NOT_LEAVE_COMBAT` (`Player.cpp:2688-2691`). It runs `CombatStop` on One.
  The pair keep One on their threat lists, so they target him again on the next update. A walk back cannot replace the hop: the pair would follow One in melee.
- The Warrior twin gets the same hop. RG4 is n/a there (`when class=Paladin`). RG3 has already fired at a+5. The gated kills come after the pair is back in melee.
- RG1 `mx=2`: correct. Each Riftguard rolls its own line (`tra:216-228`).

## WH3 (bm-whelp, bm-whelp-pali)

- `trtT1 = GetTime()` at m1 and the hold until `trtT1 + 9` make the window 9 s whatever the walk-in lag. One's own 9 s regen (`trtRG`) now fits the window.
- Nothing passes by construction. `q` must be 10-20 % of max *above* One's own regen. With no whelp tick, q is about 0, and the read says `out`.
- The window is 9.0-9.5 s (0.5 s polling). If it catches a 4th tick, q is 20 % plus a little regen, and the read says `out`. That happens in about 8 % of runs. This was already true before the change.
  The read now logs `dt=` (the window's length), so this edge can be told apart from a rows defect.
- The WH2 quote now says "in the 9 s from m1" (it said a+1..a+10).

## Harbinger-pali

- Target choice on spawn is proximity aggro only. `.npc summon` is a plain `SummonCreature` at One's feet with no `AttackStart` (`Commands.cpp:10574-10587`).
  `boss_harbingerAI` does not pull the whole zone (`tra:1078-1100`: EnterCombat only yells and whispers).
- His aggro radius against a level-60 player is 22 yd: detection 20 + 2 levels (62 vs 60, `Creature.cpp:2070-2115`). One is GM.
  Two stands 43 yd off, and a bot does not move while its master is GM. So `two30=far` (more than 28-30 yd) is enough.
- **Tightened:** the read returned `far` when Two was not in the party (`u` nil). It now returns `none`, which fails the premise.
- **Added premise:** forbid `attack start by 65114 on ` between n and su. The Harbinger attacks no one before the pull. The builder's forbid covered only Two's hit.
- The Warrior bm-harbinger is unchanged. `pali_twins` deep-copies the steps before `harbinger_pali_setup`. Its card.toml is the same as at the parent.
- The spot's floor is -154.15. z = -153.90 = floor + 0.25.

## Conditions

1. bm-dragonspawn-pali on both modes: in k..k+4, read `start 10329 by player`, then `start 22911 by 65101` and the line.
   After k, `attack start by 65101 on` must come again (the pair targets One again after the hop's `CombatStop`).
   If the C++ run is green and the rows run is red, read the time from the hop to the cast before blaming the rows.
2. bm-whelp-pali: a WH3 `out` with q just over 20 % and `dt` over 9.2 is the 4th-tick edge. It is not a rows red.
3. bm-harbinger-pali: `two30=far` and no `attack start by 65114 on` before su. `none` or `near` means a re-check of where Two lands. It is not a Harbinger red.
