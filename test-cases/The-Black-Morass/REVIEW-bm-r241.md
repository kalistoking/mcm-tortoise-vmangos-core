# Review bm-r241 (Opus, 2026-11-08)

Commit under review: d1a06c841 on `tc/bm-r241` (base `fork/tc/cards-new-way` db9fe60da). It changes `bm_cards.py`, `SHEET.md`,
`bm-dragonspawn`, `bm-dragonspawn-pali` and `bm-harbinger-pali`. The spec is `Claude outputs/bm-r241-20261108.md`
(trt main 78894bb3). The evidence runs are C++ `i1-20261108-032155` and rows `i3-20261108-032157`. The worktree has no
`agent-wiki/gaps-checklist.md`, so I checked the commit against the SHEET only.

**Verdict: GO with conditions.** The DS3/DS4 change is right as written. The harbinger-pali change had three gaps, and this
commit fixes them (F1-F3).

## 1. DS3 / DS4: the Cleave counted from the landed Rend

- **The anchor.** The anchor is the first `aura+ player 16509` after `p` / `p2`
  (`judge.rs` `anchored`: the first line from the `after` mark to the step's end).
  - The window passes only if there is a real `start 19642 by 6510x` in aura+ +9..+12, so it cannot pass by construction.
  - If no Rend lands, the anchor never comes, and the clause is nelze posoudit.
  - If the anchor is late enough that the window runs past `pe`, the window is cut at the step end. A missed expect in a cut
    window is nelze posoudit (`judge.rs` `window`, `clipped`; expect `win.truncated` → Unjudged), never red.
  - If the anchor comes and the Cleave never does, the clause is red. For example, with the Rend landing at a+1, the window
    a+10..a+13 lies inside the 25 s hold.
- **Replay against the evidence wire.log files.** The Rend aura lasts 15 s on both modes (aura+ → aura-), so tick 2 or tick 3
  after a landed Rend is the Cleave.

  | Run | Clause | Rend aura+ | Window | Cleave `start 19642` | Result |
  |---|---|---|---|---|---|
  | C++ i1 | DS3 | 03:25:07.815 | 16.8-19.8 | 17.721 | green |
  | C++ i1 | DS4 | 41.359 | 50.4-53.4 | 51.324 | green |
  | rows i3 | DS3 | 26.332 (a+11.5, after the miss at 15.859) | 35.3-38.3 | expected at tick 3, ~36.2 | the old run killed at 30.85, so it cannot be replayed; the new `pe` is a+25 ≈ 39.8, so the window is complete (1.5 s spare) |
  | rows i3 | DS4 | 49.302 | 58.3-61.3 | 59.668 | green |

  `trtA` ≈ wire `a` on both runs (`stamp trtA lag=3`, stamped 3 s after `trtCS`), so `pe` = a+25 holds.
- **The hold and the heals.** One's health stays above 492k of 500k across both fights in both runs (about 750 per 2 s, plus
  149 from Rend). The heal at 7 is unchanged, and the added heal at 17 is margin only. Each fight gets 11 s more, and both
  cards stay far under their timeout of 550 (the C++ run took 187 s).
- **bm-dragonspawn (the Warrior card).** It uses the same function and gets the same clauses. `play --dry` passes on it.
- **Residual risk.** If two Rends in a row miss, the anchor comes at a+21 and the clause is nelze posoudit (cut), not red.

## 2. harbinger-pali: `.bot stay Two`

- **The stay reply.** "will stay." is the exact reply: TortoiseBots ab41cd2d4 `commands/Party.cpp:445`
  `"Bot %s will stay."`.
  - The 1181dev core checkout has the same string at `modules/TortoiseBots/commands/BotCommands.cpp:529`.
  - None of the refusals contain it: `Usage: .bot stay …`, `has no AI yet.`, `could not enter stay mode.`
  - A refusal therefore fails the Setup premise, which makes the card nelze posoudit, not red.
- **Follow, then attack.** Both commands run synchronously in the command handler, so the zero gap between them is safe:
  - `SetBotFollow` (`runtime/BotManager.cpp:1817`) calls `DoSpecificAction("follow chat shortcut")`.
  - `.bot attack` calls `RelaxTacticalMovement`, which runs `DropQueuedMovementOrders` and `EndStayForOrder`. The follow is
    not a queued order, so the drop cannot cancel it.
  - `.bot attack` then runs "attack my target", which uses One's server selection (`AttackAction.cpp:89`). At `tf` that is
    the Harbinger: the Pull's pick selected him and nothing retargets before `tf`.
  - Two is released only after `a`. HB1 / HB4 are anchored on the first `attack start by 65114 on`, which is One's, so a
    follow cannot drag Two in early. Two runs about 39 yd and joins the fight several seconds later.
- **The `now following` line was not record-only.** It was `min = 1` with no premise, which is an Expected: a missing bot
  reply would have made the Pull red, HB1 / HB4 included. Fixed (F2).
- **Coordinates.** One's spot is unchanged at (-1964, 6556, -153.90). Two's distance to it was 39.2 yd on i1 from
  (-2000.3, 6570.8) and 38.5 yd on i3 from (-1999.2, 6571.5); from the portal spot (-2002.5, 6575.3) it would be 43.1 yd.
  Every case is past 30 yd (CheckInteractDistance 4) and the 22 yd aggro.

## Fixes in this commit

- **F1 (Setup).** `STAY_TWO` now reads `twoin=yes|no` after the wait for Two, and that read is a premise (tw0..ts).
  - Why: the `until` may time out with Two still outside the instance. A party unit on another map also reads `two30=far`,
    so the old premises passed, and Two could never join for HB8.
- **F2 (Pull).** `now following` is now `min = 0, max = 1`: recorded, never asserted. `lint-cards` rejects `min = 0` without
  a `max`.
- **F3 (Insanity, shared with bm-harbinger).** `hb8two=yes` now needs Two in the party, alive (`not UnitIsDeadOrGhost`) and in
  combat (`UnitAffectingCombat`). The read moved from just before `h7x` to just after `h7`, before the push and the charm.
  - Why: Two now joins at the pull, and he is a bot Warrior with 2519 HP (i1 wire). A dead or idle Two is no second member on
    the threat list (`CreatureAI.cpp:83`), so HB8 must be n/a then, not red.
  - Why the read moved: a Two killed after the cast by a charmed One must not turn a seen cast into n/a.
  - The Warrior card has no Two and still reads `no`.
- **Stale quotes.** The two30 premise and the Harbinger-attack forbid said "43 yd". They now say "about 39 yd". The SHEET HB8
  line is updated.

## Checks run

| Check | Result |
|---|---|
| `python bm_cards.py --check` | up to date, 22 cards |
| `trt.com lint-cards test-cases/The-Black-Morass` (dist trt-0.2.0-e891ecfe-beb71828b2) | none of bm-dragonspawn, bm-dragonspawn-pali, bm-harbinger or bm-harbinger-pali is listed; the remaining findings are on the old hand cards (b119, a46, a46c, ar01, a20, a20i3, b120, b120b) |
| `trt.com play --dry` on bm-dragonspawn, bm-dragonspawn-pali, bm-harbinger-pali and bm-harbinger | ok |

## Conditions

- **C1.** The rerun needs bm-dragonspawn-pali green on DS3 and DS4 on both modes. A rows DS3 that is nelze posoudit because
  of a cut window (two misses) is a rerun, not a defect.
- **C2.** On the harbinger-pali rerun, read `twoin=yes`, `will stay.`, `two30=far` and the line
  `attack start by player-… on 65114` after `tf`. HB8 is a real verdict only with `hb8two=yes`; n/a means Two was dead or out
  of the fight at h7. In that case, report it to the maintainer as a card problem (Two's survival), not as a rows defect.
- **C3.** No card had used `.bot stay` before this one. If the lab build refuses it (the Setup is nelze posoudit on
  `will stay.`), switch to the dr-zuluhed pattern (`dr_cards.py:964-991`).
