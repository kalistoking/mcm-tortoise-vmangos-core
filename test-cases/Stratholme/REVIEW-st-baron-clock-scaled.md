# Review: st-baron-clock-scaled (Opus 5.5, 2026-11-08)

- **Target:** `test-cases/Stratholme/Baron-Rivendare/st-baron-clock-scaled/card.toml` on `fork/tc/cards-new-way`
  d79552270.
- **Scaled build read:** `fork/scaled/sh-baron` 533070791, and its cherry-pick `fork/scaled/sh-baron-2` 29a1c12f9. The
  range-diff shows the same change; only the base differs.
  - `modules/mod-stratholme/src/instance_stratholme.cpp` :446 :842 :846 :859 :872 :885 :892;
  - `scaled/st-baron-clock.sql`.
- **Spec:**
  - SHEET 1 BR1, BR3-BR6 and D21;
  - DECISIONS A39 / A53 /;
  - trt `Claude outputs/st-flat-retire-20261108.md` "## st-baron-clock".

## Verdict: GO with notes

- Every clock clause matches the scaled C++ and the scaled rows. The full card's clauses all moved here, as the retire note
  says.
- The card was green on both modes twice. One of the two green pairs has its restore confirmed.
- The notes below are non-blocking.

## What was checked

### Generator

- `st_cards.py --check` reports every card as out of date. That is only line endings (`put()` writes CRLF, the worktree
  has LF).
- Regenerating in this worktree gives no diff under `git diff --ignore-cr-at-eol`, so the card is what the generator emits.

### trt 0.2.0-415977da (newest dist)

- `play --dry`: resolves and is self-contained (6 steps, `lab = true`).
- `lint-cards`: 0 errors, 1 warning. setup-share is 43 %. Lint cannot count the `until` holds, so the real share is lower.

### C++ against the card

The scaled build divides `runLength` and every threshold by 10, so the times from the run's start are:

| Event | Remaining | Card time |
|---|---|---|
| 27861 | 270 s | at start |
| 10-minute yell + 27863 | ≤ 60 s | g+210 |
| 5-minute yell + 27864 | ≤ 30 s | g+240 |
| Ysida's line | ≤ 27 s (the 3000 ms kept) | g+243 |
| 27865 | ≤ 6 s | g+264 |
| Fail | 0 | g+270 |

- `remaining` comes from `WorldTimer` real time (SH2 item 25), not from summed diffs.
- At 0 the C++ does all of these: the fail yell, the cage `SetGoState(GO_STATE_ACTIVE)`, Ysida's line and deathtouch spell
  5.

### Rows against the card

- 3291002 p4 starts 3291022 at g+90 (was 900).
- 3291022 p0 starts 3291023 at g+180 (was 900).
- 3291023 has +30, +60, +63, +84 and +90. That is g+210, 240, 243, 264 and 270, the same as the C++.
- Each UPDATE is guarded by its final value.

### Card windows against those times

| Clause | Window |
|---|---|
| BR3 forbid | g+200..203 |
| BR3 yell | g+207..216.5 |
| BR3 27863 | y3+2 |
| BR4 forbid | g+231..234 |
| BR4 yell | g+237..244.5 |
| BR4 27864 | y4+2 |
| BR4 Ysida's line | y4+1..+7 (anchored) |
| BR5 forbid | y4+19..22 |
| BR5 27865 | y4+25.5..~28 |
| BR6 yell, line and death | y4+28..36.5 |
| BR6 cage | y4+38 |

- Each window contains its event with 2-6 s of slack.
- The forbids sit before their events, so each one can fall.
- Both modes are judged by the same clauses, which is the module on/off parity.

### Runs (`<wow>/source/tortoise-runs`)

**Pair 1, restore confirmed** (`restore: final value confirmed (Baron run clock = 2700)` in both verdicts):

| Run | Mode | Result |
|---|---|---|
| `i2-20261108-145931` | C++ | PASSED 6/0, tested-scaled |
| `i3-20261108-145930` | rows | PASSED 6/0, tested-scaled |

**Pair 2, restore pending** (`restore: pending -- final value 2700 not confirmed` in both verdicts):

| Run | Mode | Result | Core revision |
|---|---|---|---|
| `i2-20261108-192946` | C++ | PASSED 6/0 | 29a1c12f9 |
| `i3-20261108-192718` | rows | PASSED 6/0 | 690eba67e |

- In i2-20261108-192946, W2 is `npc_auriusAI`, the same-level read is `dz=0.1 d=0.0`, and the lab line answered.
- Measured on both pair-2 runs:

  | Event | Time |
  |---|---|
  | 10-minute yell | g+210 |
  | 5-minute yell | g+240 |
  | Ysida's line | g+243 |
  | Fail | g+270 |

- The pair-2 runs used an earlier text of the card. That text had the comment header before the retire. It also had the
  10-minute yell's `max = 1` inside the premise; the current card puts it in a separate expected clause. The judged
  content is the same, and both runs heard the yell once.

### owner’s rules

- **Setup:** two server `clear` rounds (premised "creatures cleared"), then one `.go creature 53297` with the
  `same-level ok` premise. That is the rule.
- **God mode:** on from the harness (`Mode GOD : [ON]`, runner-trt.log). One's death is not the subject.
- **The judged acts are played:** the gate click with the key, GM off; the idle; the reads.

## Findings and notes

1. **Restore of pair 2 not confirmed.** The tested-scaled flag needs `restore: final value confirmed`. Pair 1 has it. Pair 2
   (19:28 / 19:31) does not, and no later i2 run shows i2 back on a fork/1181dev build. Its last `.server info` is
   29a1c12f9, the scaled build.
   - **Condition:** run `trt scaled-restore <run> --seen "Baron run clock=2700"` for both pair-2 runs, after 230 has put
     i2 back on the fork/1181dev build and run `scaled/st-baron-clock-restore.sql` plus `.reload generic_scripts` on i3
     (the `lab_overlay` row gone).
   - Or name pair 1 as the card's tested-scaled evidence and mark pair 2 as not counted.
2. **The build sha the card names is stale.** The header, the `[[scaled]] where` and the `.server info` quote all name
   533070791. The lab's C++ world ran 29a1c12f9 (`scaled/sh-baron-2`), the same change on base e4527f0a1.
   - The clause is recorded, not asserted (`min = 0`), so nothing goes red.
   - **Fix:** in `st_cards.py`, set `SCALED_BARON_SHA` to 29a1c12f9, or name both shas, and regenerate.
3. **A second teleport, in the judged Gate step.** `gate_hop()` is a GM-on `.go xyz 3724.8 -3601.5 142.59`. It lands
   61 yd from the Setup's one hop to Aurius, and nothing reads the landing's level.
   - Aurius is not this card's subject. He is only W2's unit and the shared `subject_setup` target.
   - **Fix (st_cards.py `card_baron_clock_scaled`):**
     - make the gate's near side the Setup's one hop (`.go xyz` to GATE_NEAR at floor + 0.25), with the same-level
       premise against GATE_NEAR;
     - read W2 from there with `TargetByName('Aurius', true)` (61 yd, in sight; `.npc aiinfo` reads the selection);
     - drop the `gate_hop()` call from the Gate step.
   - The alternative: keep the Aurius hop and replace `gate_hop()` with a `walk_to` to GATE_NEAR and a `reached` premise.
4. **The Room hop** (`.go xyz 4045.71 -3357.38 115.31`, past the shut ziggurats) is a place a player cannot reach at that
   moment. This is gaps checklist question 3.
   - It is said as a FALLBACK with its reason: the chain needs about 460 s and the scaled run ends at 270 s.
   - Only reads follow it.
   - Accepted.
5. **The SHEET is stale after the retire.**
   - Section 5.1 still holds the retired `st-baron-clock` spec, and there is no `st-baron-clock-scaled` entry.
   - 8.3 question 7 still says "nothing scaled here; st-baron-clock runs full length".
   - Lines 186-187 say "The Baron's 45 minutes are not scaled here ... this sheet invents no constant".
   - 7.3 still offers the two lanes.
   - The "seen by" columns of BR1 and X1 still name `st-baron-clock`.
   - **Fix:** a 5.1 entry for this card: Setup with the lab line, Gate (BR1), Scaled (the premise), Wait (BR3, BR4), Room
     (BR5), Fail (BR6). Also rewrite 8.3 question 7 and lines 186-187 to name the scaled lane (A39 / A53; the r273
     full-length green stands). Close 7.3, and drop `st-baron-clock` from the BR1 and X1 rows.
6. **D21 is answered.** On rows, i3-20261108-192718 and i3-20261108-145930 heard the 10- and 5-minute yells on time with
   One at the gate, about 300 yd from trigger 16100. So the rows chains run while One is far.
   - **Fix:** set SHEET D21 from **open** to closed, with those run ids.
7. **Header is duplicated.** The "ONE CARD, RUN TWICE ... Section 6 ... Spell ids ..." block appears twice in the card
   header (card lines 4-23 and 38-58). Cosmetic. Fix it in the header assembly in `st_cards.py`.
8. **Not seen by any card, accepted and said:**
   - BV2's evade half (the retire note);
   - the 0.9 % drift of SH2 item 25, which cannot show at 270 s (fixed on fork/1181dev);
   - the full-length clock, whose proof is the retired card's r273 green.

## Two halves

- C++: `.debug timescale set 10` in the Setup, read once at the gate (`:446`); Rest clears it; after an aborted run the lab says
  `.debug timescale clear` or restarts the world.
- rows: the A39 overlay, `.reload generic_scripts`, and the restore SQL, unchanged.
- The scaled/sh-baron builds are retired once both runs are green; the rows files live in trt
  `Claude outputs/d6-wip/sh-rows/lab/`.

## Gaps checklist (`tortoise-development-maintainer/agent-wiki/gaps-checklist.md`)

1. **Can each check fall?** Every expect has a timed window, every forbid comes before its event, and the scaled premise
   is red-able: an unscaled world yells at g+2100.
2. **GM-set vs played.** Played: the walk into 2214, the key click and the idle. GM-set and said: the clear, the hops, the
   key, the reads.
3. **Places.** The Room hop is unreachable at that time (note 4). The gate hop is note 3.
4. **Which world.** W2 at Aurius; `.server info` recorded; the scaled premise proves the scaled package is live on either
   mode; the lab line proves the lab build.
5. **Shortcut kill.** None; the run fails by its own clock.
6. **Anchoring.** On trtG (the gate yell) and on the yells' own arrival (trtY3, trtY4). Ysida's line is anchored on the
   5-minute yell.
7. **Scaled.** The full value is proven by r273. Live: the premise. Restore: pair 1 yes, pair 2 pending (note 1).
8. **Not seen.** BV2 evade; sounds; the cage's look (a GO state is read).
9. **Console errors.** `forbid_err` in every step.
10. **Staleness.** `depends` covers the module, `rows:Stratholme` and `trt:crates/trt/`. It does not name `scaled/`, so a
    change to the overlay or the scaled build does not stale the card. Suggest adding `core:scaled/st-baron-clock.sql`.
11. **Setup.** It follows the rule, apart from the extra gate hop (note 3).
