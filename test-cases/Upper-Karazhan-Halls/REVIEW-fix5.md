# Upper Karazhan Halls card fix round 5: two "nelze posoudit" on w1 (cards/ukh-fix1 on 00e4843ce), 2026-11-29

**Verdict: GO for the rerun of the 27, with one card that stays open on w1.** uk-bishop-bolts is fixed in `uk_cards.py` (a card
defect). uk-kruul is not touched: its open result on w1 is a rows defect (D8). The cards are regenerated against the new runner
release: `--check` is up to date, `trt lint-cards` passes the 27 uk cards clean (0 errors, 0 warnings), and `trt play <id> --dry`
returns rc 0 on all 27 (dist `trt-0.2.1-5c46fece7-b36bf6d4f5`). Release: `dist\trt-0.2.1-5c46fece7-b36bf6d4f5`.

Read against:
- w1-20261129-083727/uk-bishop-bolts__pc__w1__20261129-083730 and w2-20261129-072926/uk-bishop-bolts__pc__w2__20261129-072929
  (lua.log, wire.log `move 59971`, runner-trt.log `walk`);
- w1-20261129-083857/uk-kruul__pc__w1__20261129-083900 and w2-20261129-073059/uk-kruul__pc__w2__20261129-073102 (verdict.md, wire.log
  `melee by 59991`, `start 51164 by 59991`);
- the module at `<wow>\scratch\wt-core-uk` (`boss_kings_council.cpp` l.30-151, the Bishop; `boss_kruul.cpp` l.141-150, the strike);
- the rows package `<wow>\scratch\trt-uk-rows\Claude outputs\d6-wip\uk-rows` (README "What the C++ does that the rows cannot say");
- the judge at trt main 5c46fece7 (`judge.rs` `when_clause`, B112).

The card.toml diff against 00e4843ce: all 27 cards take the new release line. Only uk-bishop-bolts changes beyond that: the Far
walk, its card text, two quotes and the notes.

## 1. uk-bishop-bolts, Far: the Bishop had drifted 1.5 yd toward One. A card defect (b), fixed.

- **What the run shows.** One's walk reached -11075.6 -1902.1, 12 yd west of the Bishop's spawn (-11063.6), at 08:38:38.006. The
  Bishop was not at his spawn: he stood at -11065.1, so the centre distance was 10.5 yd and `CheckInteractDistance 2` (11.1 yd)
  still said near (`far=no` at 08:38:39.022). The C13 clauses themselves passed: at 10.5 yd (over 10) both worlds' AIs cast the far
  bolt 51213 (08:38:41.372).
- **Why he stood there.** The Bishop chains his bolts (`bk:142-145`). In the gap between two of them his chase movement starts at
  his victim, and the next bolt stops it about half a yard on: `move 59971 run to ...` then `move 59971 stop at ...` 50-70 ms later.
  - w1: 08:38:13.9 to -11064.1, 08:38:26.9 to -11064.6, 08:38:37.9 to -11065.1 (the last one during One's walk back).
  - w2: 07:30:16.4 to -11064.1, 07:30:29.4 to -11064.6, 07:30:41.7 to -11065.1.
  - The pattern is the same on both worlds (about every 12 s, the C++ and the rows alike), so it is neither a rows defect nor chance.
- **Why w2 was green.** The w2 premise was read at 07:30:41.509, with the Bishop at -11064.6: 11.0 yd, `far=yes`. His third hop came
  0.2 s later. On w1 the third hop came during the walk, before the read. The card had about 1 yd of margin, and three hops take
  1.5 yd, so the card passed or failed on which side of the read the third hop fell.
- **The card's walk did not fall short.** It walked 4.0 yd and reached the point exactly. The point was wrong: it was 12 yd from his
  spawn, not from where he stands at a+30. The Far read is about a+30, not "before the next bash (22 s)" as the note said, because the
  Near step is held 18.7 s to its pull window (30 s from `pw`).
- **Fix.** The Far walk goes to -11078.6 -1902.08, 15 yd west of the spawn. That is 13.5 yd from the Bishop after three hops and
  13.0 after four, well past 11.1 and far inside the bolt's range. The card text, the two Far quotes (13-15 yd) and the notes say so.
  The premise, its 11.1 yd read and the C13 clauses are unchanged. The point is on the hall's floor: the Mago cards land a bot at
  about -11080.5 -1903 on both worlds.
- `KC_FAR` (-11075.6, used by the Mago cards for the bot's landing) is not changed. Only its comment, which named this card's walk,
  changes.

## 2. uk-kruul, Kit: the rows send no strike animation. A rows defect (c), card not touched.

- **59991 is Highlord Kruul.** He was in reach and on One the whole time: the w1 wire has 13 `start 51164 by 59991 at player [` (the
  Remorseless Strikes at One) and the `attack start by 59991 on player` at the pull. So the swing lines were not lost outside the
  wire's 60 yd, and the target did not go to a bot (Mago took the victim slot at a+16, but the strikes stayed on One).
- **Why there is no `melee by 59991` line.** On C++ each strike is followed by `SendAttackStateUpdate(HITINFO_AFFECTS_VICTIM, victim,
  0, ...)` (`boss_kruul.cpp` l.144), which the wire logs as `melee by 59991 on player 0 state 1` (13 of them in the w2 run). The rows
  event 5999110 only casts 51164: no script command sends an attacker state update (none of `ScriptCommands` calls
  `SendAttackStateUpdate`). This is D8 in the SHEET ("rows cannot", K2 "only if wanted, default not filed").
- **Is the `when` design the right read? No.** In the judge, `when` guards a variant: a step whose every guarded clause is n/a gets
  a nelze posoudit clause of its own (`when_clause`, B112), because the step asked about a variant and saw none. Here `when` was used
  as a mode switch, to make the animation clause n/a on a rows world. So on w1 the Kit step can never pass: the card is nelze
  posoudit on every w1 run, whatever else is green. The earlier w1 runs did not show it only because the Kit step was red for other
  reasons.
- **Why the card is not changed.** The honest shape is an unconditional clause (9-13 swing lines in 52 s), which on w1 is FAILED on
  D8. That is the rows defect stated as a red. Under (the rows equal the C++, no divergence accepted) the card must not hide D8,
  and it cannot pass it either without bending the clause. Both ways it stays open on w1 until D8 is decided, so the card is left as
  it is and the decision is routed.
- **What closes it.**
  - (1) A core command that sends an attacker state update (K2, through A22). The rows then call it after 5999110's cast, and the
    card's `when` goes, so the clause is read on both worlds.
  - (2) The owner accepts D8 as a divergence. The animation clause then leaves the card (not `expect_fail`), and the SHEET and the
    rows README record it.
- The rows README's "What the C++ does that the rows cannot say" lists only R1. D8 belongs there as well, whichever way it is decided.

## 3. Open risks

- **The Bishop's hops.** The fix assumes he drifts at most about 2 yd by a+30 (three or four hops of 0.5 yd, the same on both worlds).
  If a slower bolt chain gives him a longer chase gap, the drift grows. A `far=no` then shows a move line of his longer than 1 yd, and
  the next step is to read the place from the wire, not to walk further.
- **uk-kruul on w1** stays nelze posoudit in the next round, until D8 is decided (section 2). Its w2 run is unaffected.
- **The release.** `dist\trt-0.2.1-5c46fece7-b36bf6d4f5` adds Shield Bash 51219, Blood Siphon 51084, Arcane Prison 51107 and the
  Advance 51220 (as caster) to the judge's mechanics excuses, for the w2 knight-dead facing red. The cards were dry-played on it, but
  that excuse itself is proven only by the next lab run.
