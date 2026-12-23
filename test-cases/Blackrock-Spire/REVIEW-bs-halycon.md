# Review: bs-halycon HA1 (815d3444d on tc/bs-halycon)

Reviewer: Opus, separate session, read only (no lab, no MySQL). Verdict: **GO with conditions** (C1-C3 below; none
blocks this commit or the next run).

Cause read: `Claude outputs/bs-r252-20261108.md` §3. Runs: `tortoise-runs/w2-20261108-095313/bs-halycon__pc__w2__20261108-100105`
(r252, C++) and `tortoise-runs/i2-20261107-110625/bs-halycon__lab-linux-234__i2__20261107-112044` (830e5344, before BS2).

## The change

- Setup, after the `step_back = 4`: `walk_to` HAL_STAND (-189.9 -338.1), a self `.gps`, and a marked lua `.go xyz`
  FALLBACK when the reply is more than 3 yd (3D) off, then `w(4)` and `su`.
- Pull: `back_in` becomes `back_in_hit(40245, 14.5, 19, gap=2.5)`. The new parts are a health arm at a+14.5, the
  far / nohit / time `until`, a lua log line, and a hop `until` that says `.go creature 40245` once on `nohit`.
- HA1-HA4 checks, windows and anchors are byte-identical. Timeout 610 -> 620, est 200 -> 210.

## 1. Does it address the cause? Where do the knocks land?

- **Old geometry** (track.log): the `step_back` moved One west, from -194.7 to -197.9 (z 64.63 -> 65.20). That is
  already the foot of the ramp. Crowd Pummel 1 then took him up to -205.4 z 71.3. Mighty Blow took him to
  -207.5 z 72.8, and she froze there. The knock vector runs from her to One, so a west stand means west knocks.
- **New stand:** 4 yd east of her spawn, at the same distance as before, so her first swings come from her spawn
  as in r252 (no `move 10220` line before the first knock). Both knocks now point east.
- **Distances seen:** Crowd Pummel moves One about 7 yd and Mighty Blow about 2 yd. So One lands near x -183 after CP1,
  and near -181 after MB once she has followed. CP2 at a+22 adds 7 yd more, to about -174. That is still west of
  Gizrul's spawn x -167.6.
- **Floor evidence:**
  - One's own samples, all at z 64.40-64.42: -189.5 -338.4 (spawn 45836), -193.2 -333.0, -188.6 -319.8, -189.9 -314.3,
    -195.6 -320.7, -163.6 -321.0.
  - Gizrul's own run, 21 pts in 8.9 s, crosses from -167.6 -382.4 to the ramp foot.
  - So the floor is one plane at 64.4 east and north of her. The ramp begins only west of x -194.5.
- **Not proven:** the landing points near (-183..-174, -338) lie about 4-5 yd south of the hull of the sampled
  floor points. No run has stood exactly there.
  - A wall there would stop the knock on the floor, and a reachable spot does not freeze her.
  - Only a ledge or a raised object would reproduce the red. Nothing in the runs points to one, but nothing rules it
    out either. Hence C1.
- **Defence in depth:** the `nohit` path covers an unreachable landing wherever it happens. In r252 it would have fired:
  - the last damage was 33.655 (a+14.34), before the arm, so trtHT is the arm time, about a+14.5;
  - `nohit` comes at a+17.0..17.3 (0.25 s poll), and the hop is said about 0.1 s later (non-lua actions take
    under 1 ms: trt.log 09:03:38.477).
  - The cause is addressed.

## 2. 2.5 s against the 3 s freeze

- **Not reliably under, but it does not need to be:**
  - Her unreachable timer starts when the chase turns unreachable after One lands. In r252, the landing was at
    a+14.34 and her last move at a+14.61, so the freeze begins at about a+17.3..17.6.
  - The hop lands at about a+17.1..17.8. Add the world tick, the poll, and an arm that can come up to 0.5 s late
    (the a+14.5 `until` polls every 0.5 s). The two are a near tie.
- **Why that is safe:**
  - `Creature.cpp` (fork/1181dev, the block after `unreachableTarget = ...`) sets `m_TargetNotReachableTimer = 0`
    on the first tick she can reach One. `IsEvadeBecauseTargetNotReachable()` (`Creature.h:1028`, > 3000) is then
    false, and UpdateAI runs again.
  - Evade comes only at 24 000 ms, so the 3 s mark is not a point of no return. A hop after it costs only the frozen
    interval: UpdateAI skips those ticks, so her timers slip by it.
  - The worst case is about 0.5 s, so CP2 (due a+22) moves to about a+22.5, inside `a+21..a+24`.
- **Docstring nit:** "before her 3 s grace ends" in `back_in_hit` overstates this. See C3.

## 3. The `.go creature` hop and the judge

- **No clause reads One's movement in the Pull.** HA1/HA2 are `start` lines anchored on the wire's
  `attack start by 10220`, and HA3/HA4 are in Death.
- **No worldport:** the hop is a near teleport on map 229, so B354's port logic (17cb6d4b C1: a port no move owns is
  a move) has no port to act on.
- **The camera follower** already treats a said `.go` as a jump (`timeline.rs` `porting` / `cam.jumped`).
- **forbid_err** (C2):
  - The hop is said, so the timeline counts it as a move (`TELEPORT_WORDS` ".go"). No naming reply follows it in
    Pull or Death.
  - From the hop on, `Standing::at` is None, so `foreign_in` is false: "an unknown window keeps every error"
    (`mechanics.rs` `foreign_in`).
  - A parallel card's console error in another instance on the same world, inside s1..end, would then be One's.
  - Map-0 noise (event 152) is instance 0 and never foreign anyway.
  - The old `back_in` fallback had the same exposure. What is new is that it is now the planned path in the
    unreachable case. It is not a clause break, only stricter.
- **The setup hop** is a lua `.go xyz` (`SendChatMessage`). The judge does not see it as a move (`judge.rs:743`), and
  it is the same pattern as `gob=hop` at card:332. It is marked FALLBACK.
  - Its comment still says ".go creature follows the live spot of a pathing unit": the shared `go_spot` wording, a
    nit.

## 4. Lua and mark races

- **Setup:** `TargetUnit('player')` -> `w(0.5)` -> `mark gths` -> `.gps` -> `wait_for chat "X: " after gths` -> `w(0.5)` ->
  the lua read.
  - The mark comes before the say, so the reply is after it.
  - The 0.5 s after the selection lets it reach the server, the same as the `gtb` block at card:326-332.
- **Stale value:** the read does not clear `trtGX` first. If the reply never came, the last value is Halycon's `.gps`
  from `gb` (card:337), which sits 4.0 yd from HAL_STAND, and the check (> 3 yd) then hops. That is the safe side,
  but only by geometry. Clearing `trtGX = nil` in the self-target lua, as card:313 does, would make it explicit (C3).
- **Pull:** the arm lua, the `until` and the log lua run in order with no mark between them. No window is bounded by
  them, so no window can be cut.
- **The hop `until`:** its check comes before its say (card:400's convention). On `nohit` the first evaluation sets
  `trtHOP` and returns false, so the say goes once, and the second evaluation returns true, so max = 2 says exactly one.
  On `far` and `time` it is the old `back_in` behaviour.

## 5. Health as the hit signal

- **Her swing:** about 1.1 s in both runs (wire `melee by 10220`: 19.318, 20.473, 21.589...).
  - Zero-damage swings are rare: 2 of 27 in i2 (11:23:35.731, 11:23:39.043), and r252 has none.
  - A false `nohit` on open floor needs two non-damaging swings in a row (about 0.5 %) or a chase longer than about
    1.4 s.
  - CP1's 7 yd knock gave a 1.9 s gap (27.176 -> 29.087). MB's 2 yd knock is shorter, and the arm is 0.5 s after MB,
    so the 2.5 s gap has margin.
  - A false hop is benign for the checks: One lands on her live spot, and the CP2 start time does not depend on
    where its knock goes. It only adds the C2 exposure.
- **Regen and heals:**
  - A player's health does not regenerate in combat without an in-combat regen aura, and One has none.
  - A rise only updates `trtHL` and never sets `trtHT`. A regen tick in the same 0.25 s sample as a hit cannot hide a
    hit of 400+.
  - The Pull has no `.modify hp`, heal or self-damage, as the docstring says.
- **Max health:** 500 000 is far from 0 over the fight (hits of about 400-1000), so the read cannot saturate.

## 6. Output scope, `--check`, lint, play --dry

- `python bs_cards.py --check` exits 1 on 15 files, but only on line endings:
  - The generator writes CRLF (`put`, `CRLF`), and this worktree checked the cards out as LF (`core.autocrlf` false
    here, blobs LF).
  - A full regeneration in a scratch copy (with `sql/base`) is equal to the committed tree under
    `diff -r --strip-trailing-cr`: 0 differences.
  - The commit touches only `bs_cards.py` and `_dungeon/bs-halycon/card.toml`.
- Only bs-halycon carries `hits armed` / `back-in`. bs-wyrmthalak keeps `with_back_in(WYRM[0], 26.5, 30)` with
  `gap=None`, that is the old `back_in`, and its card is unchanged.
- `trt.com lint-cards test-cases/Blackrock-Spire` (dist trt-0.2.0-e891ecfe-beb71828b2): 16 cards, 16 clean,
  0 errors.
- `trt.com play --dry` resolves both cards and reports them self-contained: bs-halycon has 3 steps, bs-wyrmthalak 5.

## Conditions

1. **C1 (the next run's read, by whoever judges it).** HA1 green is not enough on its own. In track.log, One's landing
   after CP1 and after MB must be on the floor (z about 64.4, x east of -194). Her `melee by 10220` must resume within
   about 2 s of each landing. The lua line must read `back-in time` (or `back-in far` with the walk-in reaching).
   - A `back-in nohit` with her melee still on the wire inside the gap is a false positive. Then read hits from
     swing events, not health.
   - A raised or unreachable east landing means HAL_STAND moves (north, on the sampled floor) and gets another review.
2. **C2 (generator, with the next bs round, not blocking).** After the hop's say in `back_in_hit`, add a naming reply
   (the `.gps` B354 reads as a place on One's map, or a trace state line). This keeps the forbid_err place known
   after the hop, as Setup does after each of its hops (§3). `back_in` (Wyrmthalak) has the same gap and can take the
   same line.
3. **C3 (nits, with C2).** `back_in_hit`'s docstring and the hop comment: drop "before her 3 s grace ends"; per §2,
   the hop recovers her AI at any time before 24 s. The HAL_STAND FALLBACK comment says `.go creature`, but the line
   is `.go xyz`. In the stand's self-target lua, set `trtGX = nil` before the `.gps`, as card:313 does.
