# Upper Karazhan Halls card fix round 6: uk-rift-portal's Elemental on w1 (cards/ukh-fix1 on ab4e0b9df), 2026-11-29

**Verdict: GO for a plain rerun of uk-rift-portal on w1 and w2.** The Elemental step's red on w1 is a card defect (b): its clause
asked every Form for a Rift Elemental, and the C++ makes one only from a Form that lands on **another** Riftwalker. Not a rows
defect (the rows carry the same guard holds here) and not the runner. Only uk-rift-portal changes. `--check` is up to date,
`trt lint-cards` passes the 27 uk cards clean (0 errors, 0 warnings), `trt play <id> --dry` returns rc 0 on all 27, and the
changed files are LF only. Release: `dist\trt-0.2.1-5c46fece7-b36bf6d4f5` (the card's release line is unchanged).

Read against:
- the red: w1-20261129-112025/uk-rift-portal__pc__w1__20261129-112028 (verdict.md, wire.log, timeline.json);
- the greens with an Elemental: w1-20261129-050820, w1-20261129-085002, w2-20261129-074203, w2-20261129-101132 (each
  `uk-rift-portal__pc__...`, wire.log `51199`, `59974`, `hp- 59977`, `51203`; marks from timeline.json). The five older runs
  (2026-11-28 and w2-20261129-035940) have no wire.log;
- the module at `<wow>\scratch\wt-core-uk` (`upper_karazhan_halls_spells.cpp` l.262-288, the Hatred and the Form;
  `boss_sanv_tasdal.cpp` l.97-101, l.171-182, l.265-283, the phase 2 timers and the portals);
- the rows `sql/database_updates/world/20261020114515_world.sql` l.92-94 and l.143-147 (spell_scripts 51199 and 9262040);
- the judge at trt main 5c46fece7 (`logs.rs` `scan`: `when`, `expect` and `anchor_on` texts are plain substrings; `judge.rs`
  `judge_check`, `anchored`).

## 1. The finding holds

- **Every Elemental follows a Form hit on another Riftwalker, in the same update, on both worlds.** Seven such hits (bracket
  `[A -> B]`, A != B), seven `seen 59974` lines at the same stamp, each with both Riftwalkers' `hp- 59977 0/` there too:
  - w1-050820 05:11:29.401 `[...16a9 -> ...16a5]`;
  - w1-085002 08:51:39.815/.832 `[...167e -> ...167d]` (phase 1), 08:52:22.649 `[...1695 -> ...1691]`, 08:52:49.565
    `[...16a4 -> ...16a0]`;
  - w2-074203 07:44:31.735 `[...1697 -> ...1692]`, 07:45:11.302 `[...16ad -> ...16ac]`;
  - w2-101132 10:14:43.464 `[...16ac -> ...16a8]`.
- **A hit on its own caster (`[A -> A]`) never creates one.** 18 such hits in the five runs, none followed by a 59974 or a
  death: the C++ returns when caster == target (`sp:279-280`); the rows' condition 9262009 (the target lacks the caster's mark
  22805) is the same guard. The caster lives and casts again 17 s later (w2-101132: `...1693` hit itself at 10:13:48, 10:14:05,
  10:14:22).
- **The red run had no Form on another Riftwalker.** Its three hits are all `[A -> A]`: 11:22:06.338 (`...167d`, phase 1),
  11:22:50.524 and 11:23:07.591 (`...1695`). Phase 2 sent one Riftwalker (`...1695`, qb+30 s, killed by the Hatred at qb+68 s) and
  then seven Riftstalkers in a row. At 11:22:06 `...1681` was alive, but it was created 1 s before `...167d`'s cast began, at its portal
  72 yd from where `...167d` was created: a second Riftwalker being alive is not enough.
- **The `start 51199 ... at X` target says nothing.** OTHER hits followed starts `at 59975`, `at 59976`, `at 59981` and `at 59977`
  alike. What decides it in every run: another Riftwalker already near the caster when its cast starts (05:11:23.468, 08:51:33.948,
  08:52:16.749, 08:52:43.648, 07:44:25.817, 07:45:05.384, 10:14:37.531); a caster alone hits itself.

So the Elemental depends on the portals' urand(0, 1) in both modes, and the old clause (`when = ["spell 51199 by 59977"]`, any hit)
over-claimed.

## 2. The fix

The judge's `when`, `expect` and `anchor_on` texts are plain substrings: no key compares the two guids of a bracket, and a hit
`[A -> B]` has no text that `[A -> A]` lacks. So the guard is read from the C++'s own act instead of the hit line:

- **Elemental:** `expect "seen 59974 hp"`, qb..qz, `when = ["hp- 59977 0/21305 (-21305)"]`: a Riftwalker dying from its full
  health in one line. Only the Form's `DoKillUnit` of its caster does that: the Hatred deals 6000 a tick (`sp:262-273`), and across the
  five runs' wire logs a Riftwalker's `hp-` lines are -6000 (33), -12000 (5, two ticks in one update) or a kill of -3305, -9305 or
  -15305; never more than two ticks at once. Every one of the seven OTHER hits' casters died with `(-21305)`; no other line has it.
  A Form on another Riftwalker whose caster had taken a Hatred tick first is missed (the clause is then n/a, never a false red).
- **Two deaths:** `expect "hp- 59977 0/"`, `min = 2`, anchored on the first `seen 59974 hp` after qb, `within = 1`: the caster and
  its target die in the Elemental's own update (the C++ summons, then kills both, in one call; the rows 9262040 alike). The old
  `any` of draenei deaths is dropped: the Form's target is always a 59977. The Hatred's kills (qb+65 s on) no longer count.
- **The self hit's "no Elemental" is not a clause:** the judge cannot tell `[A -> A]` from `[A -> B]` by text, and an anchor on the
  first Form hit would fail when that one lands on another Riftwalker. It is said in the card's notes and the SHEET.
- **The step is held longer:** `hold_until("trtQ", 300)` (was 60): phase 2 now runs about qb+354 s instead of qb+114 s. Sanv has no
  timer past phase 2 (`bs:97-196`: the Hatred every 30-37 s, the Feedback every 45 s, the enrage only at 20 %), One is `.god on`,
  and the Hatred keeps the draenei down, so the longer hold changes nothing else. est 210 -> 450 s (timeout 430 -> 740 s, still
  duration m). No GM summon: no card of this encounter summons a Riftwalker, and the portals' own waves are the shortest legal way.
- SHEET P4's behaviour and measure say the same; the card's notes and step text follow.

**The chance of no Form on another Riftwalker.** Measured: 6 such Forms in the five runs' phase 2 windows (5 x 111 s), 0.65 a
minute; one run of five had none. A model of the C++ (three portals at urand(30, 50) s, each a Riftwalker with p 0.5; a Form 2.7 s
after the create, 6 s cast, recast every 17 s; it lands on another Riftwalker present 3 s or more; the Hatred from qb+65 s, 6 s
bursts every ~33 s, killing a Riftwalker in reach), 20000 runs, gives 0.63 a minute and 19 % with none at qb+111 s (the data: 20 %).
At the new qb+354 s: **0.9 % with no such Form, 2.7 % with none whose caster dies from full health** (the model counts any Hatred
burst during the caster's life as a lost full kill; all seven real casters were at full, so the true figure is nearer 1 %). Such a
run leaves the Elemental n/a and the deaths cannot be judged: the step is cannot be judged, never FAILED. A near-certain green needs a
second Riftwalker on demand, which no legal player way gives.

Replayed on the five wire logs (the new clauses, the old windows): w1-050820, w1-085002, w2-074203, w2-101132 PASS both; the red
w1-112025 becomes cannot be judged (no full-health kill, no Elemental), not FAILED.

## 3. Checks

- `python uk_cards.py` wrote 27 cards, 1 changed; `--check`: up to date.
- `trt lint-cards` on the 27 uk card folders: 27 clean, 0 errors, 0 warnings; teleport-floor 96 points, 0 off.
- `trt play <folder> --dry`: rc 0 on all 27.
- `b'\r'` count 0 in `uk_cards.py`, `SHEET.md`, `Sanv-Tasdal/uk-rift-portal/card.toml`.

## 4. Open risks

- About 1-3 % of runs see no Form on another Riftwalker with a full-health caster: nelze posoudit, a plain rerun.
- The two deaths are read from the `seen 59974` stamp on: in all seven cases the `hp-` lines share the create's stamp (one
  update). An `hp-` written a few ms before the create would miss the window (red); not seen in any run.
- A GM hit of the push landing on a Riftwalker (30000 > 21305) would read as a Form kill. The pushes pick Sanv by name first;
  no run shows a GM hit on a 59977.
- The card is ~4 min longer (about 7.5 min a run).
- A rows world that did neither the summon nor the kills would stay nelze posoudit on every run, never green: visible, not a false
  pass. Telling it from bad luck needs a judge key that compares a bracket's caster and target.
