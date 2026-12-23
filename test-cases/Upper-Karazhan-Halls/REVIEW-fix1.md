# Upper Karazhan Halls card fix round 1: review (cards/ukh-fix1, ea3ade3d7 on 8adabd4c9), 2026-11-28

**Verdict: GO** after the changes below (made in `uk_cards.py`, regenerated; `--check` up to date, `trt lint-cards` 27 uk cards
clean, `trt play <id> --dry --cases test-cases` rc 0 on all 27, release `dist\trt-0.2.1-848545dc1-b36bf6d4f5`).

Read against: the module at fork/1181dev (`bg`, `bk`, `bs`, `bi`, `be`, `sp`), the rows package at trt 0d66b97cf
(`upper_karazhan_halls_as_rows.sql`, `delta/20261128190000_world.sql`, `delta/20261128200000_world.sql`), the SHEET, the w2 runs
`w2-20261128-164927`..`175541` and the w1 runs `w1-20261128-175939`..`190612` (both on the pre-fix cards 8adabd4c9; the w2 exe is
merged 1181dev 29e787db5, which holds the module fixes 3e81cb551, c183eb205 and 212afcb92).

## The eleven fixes of ea3ade3d7

1. ConvertToRaid after the invites: right. A raid map takes a non-GM player only in a raid group (`MapManager::CanPlayerEnter`);
   every pre-fix run shows `Summon teleport rejected` every 20 s with `isRaid 0`. Added: `trtpm` also scans the raid units.
2. Mago sent offline before the pull on the council cards: right.
3. Kruul found by his template name: right.
4. `gm_kill` over each boss's own health: right.
5. `trtswing` after every melee hold: right; the eight green cards keep their clauses (council-alone's no-`hp- 59967` holds
   under Invulnerability; bishop-bolts gains at most the 2 s swing settle, its bolts came at a+4.75 / a+9.75 against the bash at
   a+11).
6. Earth Shock 8042 for the Echo's interrupts: right (the interrupt is effect 2, mechanic 26 on the effect; the Echo has no
   school immunity; the rows list it, 6195813).
7. Gnarlmoon kit Raven step: **changed**. The pre-fix `.damage` hits write no spell line (`.damage` sends a non-melee log that the
   wire does not print), so `spell 585 by player` could never match, and a raven seen before the Red Moon may be gone (30 s life
   against a ~27.5 s moon). Now: the next Red Moon (`aura+ player 51081`, 90 s), then a living raven selected (20 s), then five
   `.cast 585 triggered` (a triggered spell skips the stun check, `Spell.cpp:6043`), premise `spell 585 by player hit on 59999` x2,
   the Blue-Moon forbid premise kept, the stun premise dropped; raven health 12034 in the comment; est 190.
8. The push gate's stall stop at 66.7 / 33.4: right. The C++ gates are `< 66.6f` / `< 33.3f`, the rows' 8140165 / 8140166 the same
   in tenths (K4), so the stop band holds on both modes. Unchanged.
9. Sanv windows (second Hatred from the first's channel end, the Feedback 66-71 s): right on both worlds' timers. Death: the
   w1 run already shows the three `gone 59973` in the death tick (rows 8140219), as w2 does: **the `expect_fail` on i3/w1 and the
   R17 header line are removed**; SHEET S13 and module defect 8 now name 8140219.
10. The council Fury read from before the Rook's kill: right.
11. uk-council-pawns' chained `seen 59972 hp` waits: the runner fix is in 848545dc1 ("a wait_for chained on one text matches the
    next line"); the cards now name that release.

## The three w1 questions

- (a) uk-incantagos-p1 N6 Whelps on w1: **the card window, not the rows.** The rows timers 6194610-6194616 equal the C++'s (Whelps
  30000-35000, the same check order). On w1 the Ley-Line came at v+30.0 (3 s cast, then the 15 s Arcane Channeling siphon) and the
  Whelps at v+48.1, just past the window's 48. The C++ does the same whenever the Whelps rolls above 30 s and he is free at +30;
  on w2 both were due when a Ley-Beam ended at +39, so the Whelps went first. Window now 29..52 (behind the cast, the siphon and
  maybe the Ley-Seeker's cast, checked first).
- (b) uk-council-rook-dead Silence: **neither module defect 9 nor the rows.** Both worlds show 0 `start 51217` in the whole run:
  Mago, the one mana user, never entered (summon rejected, no raid group) and the Silence picks only `SELECT_FLAG_POWER_MANA`. The
  w2 expectation was also stale: module defect 9 is fixed (212afcb92, in the w2 exe) and the rows' 5997105 / 5997102 cast with
  flag 1 (CF_INTERRUPT_PREVIOUS). Card fixed: the `expect_fail` on w2 removed (and the same one on uk-council-pawns Heal, which
  passed on w2), and the Silence step reads Mago beside One again as its own premise, so a missing Mago is "nelze posoudit".
- (c) uk-echo-ire Fury: **the expectation does not hold any more and is removed.** The pre-fix runs cast Counterspell (Immune on
  both worlds, no Ire, so the runs prove nothing about the Fury). The rows package's R9 casts 51110 as the second step of every
  interrupt event (6195801-57, condition 8140155, four stacks), with no event cooldown: the C++'s SpellHit behaviour.

## Further stale expectations (removed)

Every rows item the cards named is in the package and the w1 runs agree where they read it: Moons (R1, PASSED), Gaze (R19,
PASSED), Redemption (R12, PASSED), Near (R13, PASSED), Visual (R16, PASSED: `spell 1449 by 59982` from 9262010), Death (8140219,
three `gone` in the tick). Kruul Enrage (R7) and the Council Queue (R11) were "nelze posoudit" on both worlds; the package has them.
On w2 the incantagos-p2 Recount red was only the loot #61944 console error (module defect 3 fixed, c183eb205), not left to bend.
So no uk card carries an `expect_fail`; their quotes and headers now say the rows do as the C++. SHEET: G6, E2, C11, S13, N6, the
expect_fail note, module defects 8 and 9, R17 updated.

## Open for the next run

- The kit's Raven step rests on the Lunar Shift cadence (~27.5 s) and the Flock (~35 s): if the raven comes late in a Red Moon, the
  Blue-Moon premise ends it as "nelze posoudit", not red.
- The council bots in a raid: `trtpm` now finds raid units, but the beside-One wait and the Silence target range (20 yd) of Mago
  are unproven until a run.
- bishop-bolts: the swing settle (up to 2 s) before the bash; low.
- uk-incantagos-p1's timeline holds are built before its windows (the steps get no holds); harmless, the runner extends a step
  until its windows close.
- The loot #61944 must-not clause stays as is; it is clean once `delta/20261128200000_world.sql` is on w2.
