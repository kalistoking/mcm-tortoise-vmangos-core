# Review: so-corpses r246 (4b516aa5d on tc/so-r246)

Reviewer: Opus, separate session. Verdict: **GO with conditions** (C1-C3 below; none blocks this commit).

## The change

`engage_here(read_pick=True)`: `lua pick` -> `wait 0.3` -> `mark <mk>k` -> `wait 0.2` -> FACE, where it was
`lua pick` -> `mark <mk>k` -> `wait 0.5` -> FACE. The regenerated `so-corpses/card.toml` differs only in those two lines (417-422).

## 1. How the two stamps are taken (the cause is deterministic, not jitter)

- `lua` action: `timeline.rs:4441` calls `host.lua(chunk)` in the tick. `session.rs:1283-1296` evaluates the chunk and then
  appends the line synchronously with `logs::append_line(lua_log, Local::now(), ..)`: the wall clock *after* the eval.
  The line is never written a frame later.
- `mark` action: `timeline.rs:3183` (and `4575`) stores `self.marks.entry(name).or_insert(now)`, where `now` is the
  `tick(now, ..)` argument (`timeline.rs:3046`): the frame's time, taken *before* the ops loop ran the lua.
- One tick runs every action that finishes at once (`while let Some(op)` in `tick`), so a `lua` followed directly by a
  `mark` lands in the same tick, and the lua line's stamp is `frame now + time to the end of the eval` while the mark is
  `frame now`. The line is always at or after the mark; it falls inside `before = mark` only when both round to the
  same millisecond.
- The judge: `judge.rs:2011-2016` takes `before` as `mark_time + offset`, no lead. `logs.rs:323` `scan_where` is inclusive
  (`at <= until`). For `log = "lua"` both `before_of` and `after_of` are zero (`judge.rs:1665-1680`; only Console has reach).
- The runs back this up: w2-20261108-085400 so-corpses has the line at 09:07:29.446 and pk at 29.445 (1 ms late, unjudged).
  The green w1-20261108-085400 so-corpses (`__pc__w1__20261108-090755`) has both at 09:12:00.112: green only because the
  stamps matched to the millisecond, not because the order was right.

**Is 0.3 s enough?** Yes, with a wide margin. The `wait` starts from the same frame `now` as the lua
(`timeline.rs` `ActionKind::Wait`: `until = now + 0.3`) and ends on the first frame at or after it, so pk is at least
`0.3 s - (eval + the actions before it in that tick)` after the line. That is a few ms against 300 ms. A wait of any
length above zero pushes the mark into a later tick and would already fix the order; 0.3 s is plenty and costs nothing,
because the 0.5 s before FACE becomes 0.2 s.

**A timing-free fix (recommended for trt, not done here):** the judge cannot order on steps, because a log line carries
only a time, not the action that wrote it. The fix belongs in the timeline. Both stamps should come from the same clock
at the moment they happen: a mark set with the real instant (`Local::now()` through the Host, so the tests' fake clock
still works) instead of the frame's `now`. Then a line written by an action before the mark is always `<=` the mark,
and one written after it is always `>=`. The other way round (`host.lua` stamping with the tick's `now`) also closes
this case, but it would also put a lua line that comes *after* a mark in the same tick at the mark's own time, inside
a `before` window.

## 2. Other cards, and the w1 timing

- `read_pick=True` has one caller (`so_cards.py:2096`, so-corpses). The other `engage_here` callers (880, 1372, 1517,
  1551, 1633, 2110, 2159) keep `rp = []` and `w(0.5)`: their output is the same, and `--check` reports all 14 cards up to date.
- Pull timing: lua -> FACE is still 0.5 s; the split adds at most one frame (two waits each end on a frame). `pk` moves
  0.3 s later. Its only reader is the premise at card.toml:451 (`after = "p", before = "pk"`), whose window only grows;
  nothing else in the card uses pk as `after`, `before` or `within`. `a` stays where it was relative to the pick. In
  w1 and w2 `a - pk` was 2.05 s, so it becomes about 1.75 s, and no clause measures that span.
  The w1 green premise passes again with a 0.3 s margin, so the w1 timing still holds.
- Same exposure elsewhere (scan of 852 cards: a lua clause `before = X`, with mark X set in the same tick as the lua
  that writes the line):
  - `The-Black-Morass/Epochronos/bm-epochronos` gn1 (premise `ep9near=yes`, the lua directly before the mark)
  - `Karazhan-Crypt/_events/kc-tombbats` e2e (expect `ff=near`, the lua directly before the mark)
  - `Blackrock-Spire/Emberseer/bs-emberseer` h1 (premise `inc victim=one`, lua -> lua `push` -> mark, all one tick)
  - `kc-rune-combat` f1 is safe: a `wait 0.5` comes between its `combat=` read and the mark.

## 3. Checks run (worktree <wow>/source/tw-so246, dist trt-0.2.0-e891ecfe-beb71828b2)

- `python test-cases/Scholomance/so_cards.py --check`: `up to date: 14 cards`, exit 0.
- `trt.com lint-cards test-cases/Scholomance`: 14 cards, 14 clean, 0 errors.
- `trt.com play --dry .../so-corpses/card.toml`: exit 0, "ok: the card resolves and is self-contained", 6 steps.

## Conditions

- **C1 (trt task):** stamp marks with the real instant through the Host, not the frame's `now` (timeline.rs:3183, 4575),
  so every lua/wire line from an earlier action in the same tick is `<=` the mark. Then the card-side waits are no
  longer needed. Model: opus analysis, sonnet build.
- **C2:** until C1 lands, bm-epochronos gn1, kc-tombbats e2e and bs-emberseer h1 have the same chance of an unjudged
  clause whenever the eval crosses a millisecond. Fix them with C1, or with the same short wait before the mark.
- **C3:** on the next so-corpses run, confirm that pk in timeline.json is about 300 ms after the `pick alive` line in lua.log.
