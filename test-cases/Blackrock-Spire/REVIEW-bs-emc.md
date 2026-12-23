# Review: bs-emberseer EMc (496d37feb on tc/bs-emc)

Reviewer: Opus, separate session. Verdict: **GO with conditions** (C1-C3 below; none blocks this commit).

Evidence run: `tortoise-runs/w1-20261107-161142/bs-emberseer__pc__w1__20261107-161143` (r215, rows).

## The change

- Flee: `w(0.5)` between the `inc victim=` read and `push_window` (card.toml gains `{ wait = 0.5 }` before the `push` lua).
- Altar2: `.go object 232790` + `w(2)` right after `mark("rv")`, before the revives and summons.
- The regenerated `card.toml` differs only in those three lines.

## 1. Flee: the premise window pk..h1

- r215: `pk`, the `inc victim=one` line and `h1` are all 16:20:22.944 (timeline.json, lua.log:148). The judge
  marks a window with `since >= until` as empty (`judge.rs:2134-2142`), hence "the window (pk, to h1) has no length".
  So the r215 fault was not the line falling outside, it was a zero-length window.
- Order after the fix: `w(3)` -> `mark pk` -> `lua read` -> `wait 0.5` -> `lua push` -> `mark h1` -> `until`.
  `pk` and the read run in one tick; the mark takes the frame `now`, the line `Local::now()` after the eval
  (REVIEW-so-r246 section 1), so line >= pk. `scan_where` is inclusive at both ends (`logs.rs:323`), and both stamps
  are written at millisecond resolution, so a same-ms tie counts. pk is before (or at) the read, as wanted.
- The wait starts from the read's frame and ends on the first frame at or after +0.5 s, so `h1` is about 500 ms after
  the line, in a later tick. The premise window is about 0.5 s long and holds the line.
- Side effects: `h1`, `h1e`, `h1x` keep their spacing (`push_window` = `hp_push` marks h1 / h1e + `wait 3.5` + h1x),
  so EM7's `h1..h1x` and the `hp- 10316` premise are unchanged relative to the push. The melee hold (`MELEE_ON`) stays
  on through the extra 0.5 s, as it was through the `w(3)` before pk, and the 45 % hit already made One its top
  threat; a victim switch in 0.5 s is unlikely and would at worst make the read stale by 0.5 s, still "right before
  the push". The pushed add is at 45 % then, so it cannot flee in that time. No other clause reads pk or h1.
- This also closes the bs-emberseer exposure that REVIEW-so-r246 C2 listed.

## 2. Altar2: One back at the altar

- 232790 is `ALTAR` (`bs_cards.py:1350`), the same guid every other `.go object %d % ALTAR` uses (setup :2065,
  Altar :2087, Again :2176). In r215 the Altar step's `.go object 232790` followed by the click 13 s later gave
  `click on 0xf11002ae5a038d56 -> Acted("Mail")` (trt.log:11083); Altar2's click on the same object, with no hop,
  gave `OutOfRange` and aborted the card (trt.log:11311-11313: "out of range: `.go object 232790` first").
- GM is on at `rv` (WipeAdds `gm_on()`; Altar2's `GM_OFF` comes only after `rve`), so the hop works and nothing
  aggroes. The summons come after the hop, so the bots land at One's new spot by the altar; the `party dead=0 far=0`
  read (CheckInteractDistance 3 to One) now also means near the altar. In r215 it passed at 19 yd from the altar
  because it measures bots to One, not One to the altar; that is still true, but the hop puts One there.
- From the hop to the click is about 17 s (2 + 1 + 2 + 3 + 3 + 1 + 1 + heals + 0.5 + GM off), like the Altar step's
  13 s that worked. Altar2's windows (`rv..rve`, `alt2+20`) only grow by 2 s at the start; nothing is anchored on
  `rv` except the party premise. Liberation starts with its own `gm_on()` + `.go creature` to Emberseer, so the new
  position does not reach it.

## 3. Checks run (worktree <wow>/source/tw-bsemc, dist trt-0.2.0-e891ecfe-beb71828b2)

- `python test-cases/Blackrock-Spire/bs_cards.py --check`: exit 0, nothing differs.
- `trt.com lint-cards test-cases/Blackrock-Spire`: 16 cards, 16 clean, 0 errors.
- `trt.com play --dry .../Emberseer/bs-emberseer/card.toml`: exit 0, "ok: the card resolves and is self-contained", 11 steps.
- Note: the worktree has 15 other Blackrock-Spire `card.toml` files modified by line endings only
  (`git diff --ignore-cr-at-eol` is empty); they are not part of this review and were not committed.

## Conditions

- **C1:** on the next bs-emberseer run, confirm `h1 - (inc victim line)` is about 500 ms and the premise is judged
  (green or red, not "nelze posoudit"), and that Altar2's click is `Acted`, not `OutOfRange`.
- **C2:** REVIEW-so-r246 C1 still stands (marks stamped with the real instant in the timeline); then this wait is
  no longer needed.
- **C3 (board text):** Item EMc cites bs_cards.py `:1960-1962` and `:1989`; the lines are now 2108-2110 and 2141.
