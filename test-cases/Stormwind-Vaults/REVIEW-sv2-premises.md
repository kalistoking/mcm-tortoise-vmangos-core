# SV2 premises -- Opus review of 96a33f349 (tc/sv2-premises)

**Verdict: GO with conditions.** Both fixes are card-only, match the runs' evidence, keep the clauses real tests of the
C++ / rows behaviour, and add no clause that cannot fail. Nothing to change in the generator.

Scope: `git show --stat 96a33f349` = sv-arctiras card, sv-damian card, SHEET.md, sv_cards.py (no other card). Blobs are LF
(CR 0 in all four). `sv_cards.py --check` says 8 other cards "out of date": that is the worktree's LF copies (autocrlf=false)
against the generator's CRLF; with line endings ignored the check is "up to date: 10 cards". `trt.com lint-cards` clean on
both cards (0 errors, `revive-target` 0, `gm-target` 0); `trt.com play <card> --dry` OK on both (trt 0.2.0-54b16c5a; judge.rs /
card.rs unchanged from 54b16c5a to trt HEAD 6623c3a3).

## 1. sv-arctiras AR13 (Evade premise)

Evidence (i1-20261107-173147/sv-arctiras__*), all confirmed:
- Two died in the Pull: wire 17:39:06.794 `hp- player-18 0/2769 (-881)` (One charmed, aura 12888 until 17:39:06.264, melee
  on Two; Frostbolt 17503 at 17:39:06.481).
- The Chime's `.modify hp` on the corpse: wire 17:39:10.561 `hp+ player-18 500000/500000 (+500000)`, chat 17:39:10.562
  "You changed HP of [Twoi] to 500000/500000". The client then reads him alive.
- The Evade's `.die` on Two did nothing: no `hp- player-18` after it; `HandleDieCommand` acts only `if (target->IsAlive())`
  (src/game/Commands/Commands.cpp:2884). Lua 17:39:43.608 "dead one=1 two=0".
- AR13 itself held (One's death 17:39:40.100, `go~ 4000509 state 1 -> 0` the same tick, chat 17:39:47.664 "GO State: 0"):
  only the premise was lost.

The fix, checked:
- `.revive Two` by name: `HandleReviveCommand` takes `ExtractPlayerTarget` (a name, no selection needed); trt's
  `map_text` (slot.rs) maps the whole word `Two` to the slot's name in say texts. On a living Two it is `ResurrectPlayer(1.f)`
  = health to max, nothing else of weight (Commands.cpp:3089, Player.cpp:5823). FALLBACK-marked.
- The pick: unchanged `pick_two` (until `UnitName('target') == 'Two'` true only on a later poll, then 0.5 s) -- the frame-late
  selection is covered; the same pick said `.god off` / `.die` in the old run ("two said" 17:39:41.833 / 42.847, "Mode GOD :
  [OFF]" 17:39:41.901). `.die` reads the server's selection (Commands.cpp:2862); god off before it is needed (a god player
  takes no damage).
- The `.gps` barrier (eb1) after Two's `.die`, then the self-pick + 0.5 s, then One's `.die` at `e`: the order is sound.
  Two first, while One still holds the boss, so the evade comes at One's death as before.
- Can the revive pull the boss? No new pull: at the revive Arc'tiras is still in combat with One. A revived bot may assist
  and gain threat for the ~2-3 s before his `.die`; a dead unit leaves the threat list. Reviving after the evade (the
  rejected order) would have been the real risk -- correctly avoided.
- The poll (every 0.5, max 8 = 4 s) only waits; a death not seen leaves the premise red = cannot judge, never a pass.
  Two now lies ~4-5 s dead before the read instead of ~1.5 s: safe, the bot does not release quickly (this run's Two lay a
  corpse from 17:39:06.794 until the Ghost aura 8326 at 17:39:54.726, 48 s; a ghost has health 1 and would read alive).
- AR13 is still the boss's behaviour: the door opens in `OnCreatureEvade` only with the four boss flags
  (mod-stormwind-vaults/src/instance_stormwind_vaults.cpp:94-104) / rows 10035004; the GM commands only make the wipe.
  No check reads `e`, `eb0`, `eb1` or `eb2`; the premise reads at `ed`, AR13 at `de3` (ed + 4 s) as before.

## 2. sv-damian DA6 / DA7

Evidence (i2-20261107-173147/sv-damian__*), confirmed: wire 17:38:51.293 `spell 46320 by 80854 Miss on player`; combat
17:38:51.294 "Damian misses you." (no "Damian's Backstab" line -- that is why the premise went red); lua 17:38:55.722
"v3 ratio=98 half=no". v1 / v2 hit (17:38:11.216, 17:38:28.246; half=yes at 49 %).

The fix, checked:
- Wire format: `go_lines` writes `spell <id> by <who> <word> on <target>`, `miss_word` (wire.rs:315) = Miss, Resist, Dodge,
  Parry, Block, Evade, Immune, Deflect, Absorb, Reflect -- the card's `Miss / Dodge / Parry / Block` texts match exactly.
- `when` (judge.rs:2132-2200): read in `when_log` (wire) over the clause's own window; none seen = the clause n/a. Hence the
  half read's window moved from `gu<n> within 8` to `v<n>..v<n>z` and DA7's `dead=1` from `rd` to `v4..rde`, so the guard sees
  the hit; only the one `trthr` / `dead=` read prints in those windows, so the wider window lets nothing else in.
- A hit still asserts the half (guarded clause applies and must find `half=yes`) and the kill (`hp- player 0/` anchored on
  the hit, unguarded, plus `dead=1`). The launch clause still fails when no 46320 at One comes at all: no clause that can
  never fail. The yell "Another one bites the dust." is unconditional in the C++ (`dam:84`), so it stays unguarded.
- DA7 on a miss: the anchored kill cannot place its window (anchor absent = cannot judge, judge.rs `anchored`) and every
  `when` clause of the step is n/a (`when_clause`, judge.rs:3702) = the step cannot judge, as the commit says.
- DA6 on a miss: the step's DA5 `gone 80854` clause is also `when`-guarded and applied (`seen 80854`), so `when_clause` does
  not fire and the step can pass on DA4, DA5 and the launch while its half is n/a. That is the intended "the other vanishes
  judge it" (see N1).

## Conditions

- **C1** The next C++ and rows runs of both cards show: sv-arctiras Evade premise `dead one=1 two=1` and AR13 judged; sv-damian
  at least one `half=yes` judged (not n/a) over Vanish70/40/10 and DA7's kill judged. Read the n/a lines in verdict.md, not
  only the step verdicts.

## Notes (no change required)

- **N1** All three DA6 Backstabs missing (rough odds ~0.1-1 %) would leave the card green with the half never judged: each
  vanish step passes on its DA5 guard. Rare; whoever reads a green sv-damian checks that some DA6 half line is PASSED.
- **N2** The launch alternatives leave out Immune / Evade / Absorb / Deflect / Resist: such a launch would be a red, not a
  cannot judge. Not reachable for One (no shield, no immunity, a physical spell) in this card.
- **N3** AR13 reads the door after the wipe only; no premise that the door was shut (`GO State: 1`) just before `e0`. This run
  shows the door can flip mid-Pull (17:39:06.794 open, 17:39:07.292 shut, a brief evade with re-aggro), so a pre-wipe door
  read would make AR13 a strict transition test. Pre-existing, outside this fix.
- **N4** SHEET AR13's card column still says "One and Two leave the fight at e"; Two now leaves before `e` (the per-card
  paragraph says so correctly). Wording only.
