# Review bm-r243 (Opus, 2026-11-08)

Commit under review: a29cd5c31 on `tc/bm-r243` (base `fork/tc/cards-new-way` f52a94807). It changes `bm_cards.py`, `SHEET.md`
and 18 bm-* cards. The spec is `Claude outputs/bm-r243-20261108.md` (trt main 5da50758). The evidence runs are rows
`i3-20261108-041411` and C++ `i1-20261108-041412`. The earlier green runs I compared against are the Warrior bm-harbinger
runs `i2-20261107-202419` and `w1-20261107-202356`.

**Verdict: GO with conditions.** No fixes in this commit. The change does what the spec says. No clause in the 16
barrier-only cards can move, and the new harbinger windows are green on both evidence runs and on both Warrior runs.
One small new false-red risk remains (C2).

## 1. The `.gps` barrier in `kills()` (16 cards that were green before)

- **What changed in each card.** I dumped the checks of every step that now holds a `kb<tag>` mark (tomllib over all
  `card.toml`). Every one is a kill step bounded by `d<tag>..de<tag>`. Its clauses are the kill premise (`hp- X 0/`,
  `min`), the boss's death yell or whisper (`min = 1`, `before = de`), forbid_err from `s<n>`, and, on 4 steps, the
  `min = 0` chance lines. The barrier comes after the kill's hold and before `de`, so it can only add time to the end of
  these windows.
- **No clause can lose a line.** No kill-step clause uses `within` from `d` except the four Recs, and those now run to
  `de`. More window can only add lines. The only clauses with a `max` are DS2 (`mx 1`, one death) and RG2 (`mx 2`, two
  deaths), and the `.gps` reply cannot match them. The reply is Map / X: / grid / ZoneX / GroundZ / TileX / "You are
  INdoor" (`i3 ...041522` WoWChatLog:38-44), with no "too late", "only delaying", "removed a grain" or "Impossible".
- **No later step moves a window.** Every later step opens on its own marks, and `owner_span` cuts each window at its
  own step. The steps after a kill are Dragon2 / Riftguard (dragonspawn), RiftLord (riftweaver), Kaelthas / Vashj
  (shades) and Croc / Tarantula (swamp). They summon or hop and pull fresh, and nothing in them times from the previous
  kill. In bm-epochronos the barrier falls between `de` and `gn2`, so the sand-wall forbid (`2010865` absent at
  gn2..gn2e) is read about 1.5 s later. That only gives the wall more time to go.
- **forbid_err.** The 1.5 s moves from one step's console window into the next. The run's total coverage is the same.
- **Selection.** `.gps` changes no selection. The barrier is already proven: `nb1`/`nb<tag>`/`nb` on this sheet, and the
  `X: ` reply in the dragonspawn-pali Setup.
- **Residual.** A `wait_for` that times out is an action error (timeline.rs:4642-4647). That is the same exposure as the
  barriers the cards already carry.

## 2. DS2 / RG2 / RW2 / RL2 to `de` / `de3` / `de` / `de2`

- **A lone silent window is judgeable now.** judge.rs:2495-2511 makes a `min = 0` chat clause Unjudged only when the chat
  log has no line at all in the window. `wait_for "X: " after kb` returns only after the reply is in the chat log, and
  `de` follows 0.5 s later. `before` takes the mark's own time with no lead (judge.rs:2010-2016), so the reply always
  lies inside `d..de`. A window with no yell is then PASSED "without ...".
- **Too many is still red.** Two "too late" lines in d..de (three for RG2) take the exact-count branch, which is
  FAILED.
- **It cannot pass by construction.** A chat log that writes nothing stops the run at the `wait_for` before any clause
  is judged, so the clause is never PASSED. The `.gps` text cannot match any of the four phrases.

## 3. bm-harbinger / bm-harbinger-pali

- **The attacker acquire is real.** benilla-seed `target/scan.rs:751-790` `auto_acquire_attacker` selects the attacker
  when One is the victim and holds no selection. `commit` sends `ClientCommand::SetSelection` (scan.rs ~480), so the
  `.die` hits the server selection the gate saw. The same channel is green in the shipped build: bm-dragonspawn-pali
  Dragon2Death PASSED on i3-20261108-041411, by `deadlook_kill`.
- **The larvae go to One** on all four runs: `melee by 65115 on player ` i3 45 / i1 124, Warrior i2 28 / w1 31. The C++
  larvae `AttackStart(GetVictim())` (`tra` Harbinger UpdateAI). If his victim at 50 % is ever Two, the acquire never sees
  a larva swing. The `until`s then give up (5 × 15 s), no `.die` is said, the Harbinger can never be hit, and only
  LarvaeKill is nelze.
- **HB6 is still judged at h3x.** LarvaeKill is its own step, from `dl` to `del`. HB6's three clauses stay in Larvae
  (h3..h3x), so a failed kill cannot cut them. No later clause names 65115.
- **The plain push skips the crit.** Commands.cpp:3032-3040: with no school, `.damage N` is a flat `DealDamage` with no
  crit, armour or resist. The `DamageTaken` hook runs before it (:3024-3030, the call at :3028). The spell form goes through
  `SpellNonMeleeDamageLog` (:3085). The Harbinger's thresholds are in UpdateAI (`GetHealthPercent`), so the plain form
  feeds them exactly. All 7 pushes in both cards are plain; the only `1 585` left is the pull FALLBACK `.damage 1`. Plain
  pushes are already used on other dungeons' cards (sv-thamgrarr and others).
- **Burst replayed** (h4e is an until mark, so the expects open 2 s before it):

  | run | expects h4e-2 s .. h5x | aura+ 16592 / 28447 / yell | forbid h4..h4e | verdict |
  |---|---|---|---|---|
  | i3 rows -pali | 04:22:59.924 .. 04:23:14.494 | 08.365 / 08.292 / 08.293 | 59.909..01.924: none | green |
  | i1 C++ -pali | 04:28:42.518 .. 04:28:57.073 | 51.061 / 51.061 / 51.064 | 42.507..44.518: none | green |
  | i2 C++ Warrior | 20:32:55.034 .. 20:33:10.632 | 33:04.681 (all) | 32:55.016..57.034: none | green |
  | w1 rows Warrior | 20:29:51.852 .. 20:30:07.469 | 30:01.769 / 01.669 | 29:51.819..53.852: none | green |

  vol(4) is in h4..h4x on all four (i3 04:23:00.975, i1 04:28:43.541), `mx 1`. A world with no Shadowform is red
  (`min 1`). A Shadowform at the 35.5 % landing is inside h4..h4e (the landing is about 1 s before h4e), so it trips the
  forbid. That pins the threshold under 35.5.
- **Warrior bm-harbinger.** It is the same structure without Two. Nothing hits him between the 35.5 % and 34 % pushes
  (i2/w1: 19876 held until the -840), the larvae swing at One, and the replay above is green. The step list, s5/s6 and
  forbid_err are consistent, and the card passes `play --dry`.

## Checks run

| Check | Result |
|---|---|
| `python bm_cards.py --check` | up to date, 22 cards |
| `trt.com lint-cards test-cases/The-Black-Morass` (dist trt-0.2.0-e891ecfe-beb71828b2) | 30 cards, 22 clean. All findings are the old ones in b119, a46/a46c, ar01, a20/a20i3 and b120/b120b; no bm-* card is listed |
| `trt.com play --dry` on the 18 changed cards | all 18 "ok: the card resolves and is self-contained" |

## Conditions

- **C1.** Rerun bm-harbinger-pali on both modes. Read the following:
  - LarvaeKill: 5 × `hp- 65115 0/`, with the `.die` only on larva guids.
  - The 7 pushes: no `Your Smite crits` in the combat log.
  - HB6: green in Larvae.
  - HB7: green in Burst.
- **C2 (new, small).** The Shadowform forbid h4..h4e takes in about 1 s after the 35.5 % landing, and the margin to
  35 % is 281 hp. A Two hit (or hits) of 281 hp or more in that second (seen: 306, 280, 257) gives a Shadowform before
  h4e, which is a false red. Sliding-window estimate on the two runs: about 1-3 % per -pali run (i3 2.8 %, i1 0.7 %);
  0 % on the Warrior card. If it ever trips, read Two's hit in the gap before calling it a world defect. A possible
  hardening, not made here because it changes the reviewed D7 values: push to 35.8 instead of 35.5. That still volleys
  on rows (< 40) and on C++ (< ~37), and 13 still volleys on C++ (< 15.8). The margin becomes 448 hp, about 0.1 % by
  the same estimate.
- **C3.** Rerun bm-dragonspawn-pali on rows (DS2 judged) and bm-riftweaver on C++ (RW2/RL2 were nelze there at r217).
  The `X: ` line should be in each death window.
- **C4.** The other 13 barrier-only cards have no clause at risk. Rerun each once, on either mode, in the next BM round,
  to see the `.gps` reply arrive. The cards are bm-antnormi(-pali), bm-chronar, bm-chronormu, bm-epochronos, bm-shades,
  bm-mossheart, bm-rotmaw, bm-aqir, bm-swamp, bm-timeripper and bm-whelp(-pali). Do the same for bm-dragonspawn and
  bm-harbinger (Warrior).
