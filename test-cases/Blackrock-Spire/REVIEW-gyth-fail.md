# bs-stadium-gyth-fail review (tc/bs-gyth-fail from fork/tc/cards-new-way), 2026-11-11

Scope: the one new card `bs-stadium-gyth-fail` built by `test-cases/Blackrock-Spire/bs_cards.py`
(`card_stadium_gyth_fail`): Setup; In; Wave1-Wave7; Twenty; Evade. It is the first card to read a failed Gyth phase. It is
the run-side proof that the rows fix ST16b lacked: the GO review of `bs-rows-r3`, condition C3, said "verified by reading only
until a clause" reads it.

It was checked, as a separate pass after the card was written, against:
- SHEET.md (1.9 ST1-ST20, 5, 5.1, 8.1, the counts);
- `agent-wiki/gaps-checklist.md`, every layer and the twelve questions;
- the module's C++ at the SHEET's 830e5344d (`inst:418-449` the FAIL branch, `inst:515-547` the deaths and OnCreatureEvade,
  `inst:628-691` the waves' timer), the same at fork/1181dev 0005e6066 (`inst:435-449`, `inst:538-552`);
- the rows at fork/1181dev 0005e6066 (`sql/d6/blackrock_spire_as_rows.sql`: 1042912 `rows:294`, `rows:431-432`, the dated
  update 20261108110000; 2290047 `rows:682-694`; conditions 10229417 / 10229422 / 229257 / 818013);
- the core paths the evade takes: `Commands.cpp:10698-10712` (HandleNpcEvadeCommand), `Creature.cpp:3499-3515`
  (OnLeaveCombat: the AI's EnterEvadeMode, then the zone script's OnCreatureEvade), `CreatureEventAI.cpp:1156-1171`
  (EnterEvadeMode runs every EVADE row), `Unit.cpp:8244-8246` (the same call a creature with no target left makes);
- bs-stadium and bs-stadium-fail (the same Setup, the same waves) and so-jandice (the `.npc evade` precedent).

There was no DB access, no lab run, no game client and no sub-agent. The fixes are in the generator only, and the card was
regenerated from it.

Tool checks (lint by `<wow>/cargo-target/release/trt.exe`, dry play by dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`), after the fixes:
- `bs_cards.py` then `--check`: up to date, 17 cards, 25 old folders retired. The generator, the card, the SHEET and this file are
  LF (0 CR).
- `lint-cards test-cases/Blackrock-Spire`: rc 1 for the family. The new card has the three Setup findings every stadium card has,
  from the shared `stad_setup`: setup-size (42 hops), god-off, and the setup-share warning. The card adds nothing of its own.
- `play --dry`: the card resolves ("self-contained", precondition `lab=false`), 11 steps. est 718 s, timeout 1500 s.

| card | as written | after the fixes |
|---|---|---|
| bs-stadium-gyth-fail | **NO-GO**. F1: the 2 s and 3 s despawn windows left 0.6-0.7 s for the say's trip, two ticks and the client's destroy; a slow server would make a false red. F2: one forbid could not fail. | **GO** for the first runs. Expected green on C++ (i1 / i2 / w2) and on rows (i3 / w1) once the dated update 20261108110000 is applied. A rows world without it is red on ST16b: Nefarius and Gyth stay. |

---

## 1. Findings and fixes

**F1 (medium, question 6): the despawn windows were hand-tight.** Nefarius, Gyth and the spectators were read in e..e+2 and Gyth's
Rend in e..e+3. The mark e is set before the client says `.npc evade`. On rows the delay-1 steps of 2290047 then run about
1.2-1.4 s after e: the chat trip, the command's tick, delay 1, the next tick and the client's object destroy. That left about
0.6 s of slack.
Fix: 4 s for the spectators, Nefarius and Gyth, and 5 s for Gyth's Rend (1042912 p1, DESPAWN 2000). The width costs no
discrimination: the defect ST16b catches never despawns Nefarius or Gyth at all, because the delay-1 steps lose their source. No
other path despawns them in the window. The C++ despawns all of them in the same call (`inst:436-442`, `inst:544`). The windows end
well before q (e+12). A comment in the generator says why.

**F2 (low, question 1): a decoration.** `forbid seen 10442 hp` from e to q ("no new wave") could not fall. In the Gyth phase the C++
wave timer is already 0 (`inst:688-689`, `m_uiStadiumWaves >= MAX_STADIUM_WAVES`), and the rows have no timed wave step after the
seventh. Fix: removed. The brief's "no second event start" stays as `forbid` of the first line from e to q. That forbid falls only
on a world where the FAIL path itself restarts the dialogue, for example a rows step that calls 2290061: a weak read, kept because
it is cheap and the brief names it.

**F3 (doc): the rows cite key.** The SHEET numbers `rows:N` at 830e5344d. The card cites the fork/1181dev file with the dated
update, whose numbering differs (1042912 is `rows:285` at 830e5344d and `rows:294` now). Fix: the generator comment pins
fork/1181dev 0005e6066, and the SHEET's ST16b row says the same. Every cited line was read again at 0005e6066: `rows:294`,
`rows:431-432` and `rows:682-694` are as quoted.

**F4 (doc): the SHEET had no ST16b.** Fix: an ST16b row after ST16 (M, `=` with "rows before the update: red",
bs-stadium-gyth-fail). The card is now in the card table, in 5.1 (doors, W2, the clear table, the card note), in 8.1 and in the
counts: 145 mechanic rows, M 123, 114 M read, 17 cards. INDEX.md and MAP.tsv carry the card.

## 2. Read again and found sound

- **Who evades.** `.npc evade` calls `Creature::OnLeaveCombat` on the selection alone.
  - On C++ the zone script's OnCreatureEvade sees 10429 as a TemporarySummon (Gyth's 16328), sets FAIL (`inst:543`) and then
    despawns him (`inst:544`). The FAIL branch despawns Nefarius, the stored Rend, Gyth and the stands, and zeroes the timer and the
    counters (`inst:433-447`).
  - On rows CreatureEventAI::EnterEvadeMode runs 1042912. Its condition 10229422 = 10229417 (4623 and 818013: the rows drive the
    instance) and 229257 (not the balcony Rend's guid 41809) both hold for Gyth's Rend. 2290047 then passes p0-p2 and sets the
    stadium failed (p3) and data 9 = 0 (p4). The spectators go at delay 0 (p5-p6). Nefarius, the waves and Gyth go at delay 1
    (p7, p9-p12).
  - On a C++ world where rows ride along, 818013 is false (the C++ instance answers 0 for data 7), so 1042912 never fires there and
    the C++ alone acts.
- **Why not `.gm on`.** bs-stadium-fail's route cannot set who evades first: a GM leaves every threat list. A GM is also sent
  despawned units, so `gone` would not reach One. The FALLBACK is gated: it is said only while Gyth's Rend is the living
  selection. Two premises guard it: the `evade said at rend` lua line, and no `You should select a creature.` reply. A player-only
  route (running out of the leash) would make Gyth and Rend evade in an order the card cannot set.
- **Which Rend.** The balcony Rend 41809 leaves 5 s after SAY_NEFARIUS_WARCHIEF (`inst:589-593`). His `gone 10429` is a premise in
  Wave7, so every 10429 after it is Gyth's. On rows 2290047 p8 then finds no buddy: skip_no_buddy is expected, said in the header.
- **The leap.** Twenty pushes Gyth once to 19 %, and the premise `attack start by 10429` between h2 and h2x proves his Rend is in
  the fight before the evade. That is the read ST13 makes in bs-stadium.
- **The world.** W2 at a Veteran names the world. A rows world without 20261108110000 shows itself in the trace record:
  skip_missing on p7-p12.
- **Lead faction.** One, Alliance, alone: the content belongs to no side (`inst:918-921` fires for any alive non-GM player). The
  header says so.

## 3. The trace (C3 of the bs-rows-r3 GO review)

A clause cannot read `log = "trace"`, and a `wait_for` on the trace would abort the run on C++ worlds, which do not trace the rows.
So the card does not judge 2290047's steps; it records them. The Evade step says `.trace mark gythfail` before e. That makes the run
fetch the server's trace where the world traces, and verdict.md then lists "scripts: generic 2290047 steps" with their result words.
- On a rows world with the update: p7 and p9-p12 `ran`, p8 `skip_no_buddy`.
- On the old rows: skip_missing on p7-p12.

C3's proof is therefore the judged reads, `gone 10162` and `gone 10339` within 4 s of e, which only the delay-1 steps can produce on
rows. The trace lines are the record a reader checks beside them, not a clause.

## 4. The gaps checklist, the twelve questions

1. Each judged read can fall: the old rows keep Nefarius and Gyth, and a wrong FAIL keeps the stands. The decoration was removed
   (F2); the first-line forbid is weak and said so.
2. The following are set up by GM commands:
   - the Setup (the shared clear by `.die`, the Seal by `.additem`, Emberseer's `.die`);
   - the waves' kills (`.aoedamage 20000 20`, tab-gated);
   - the push to 19 %, the heals (`.modify hp`), the evade (`.npc evade`) and the trace mark.

   Really played: the walk into 2026, the dialogue, the waves' arrival, LOSE1, Gyth's arrival, Rend's leap and the FAIL's despawns.
3. The places are the stadium's, reached as bs-stadium reaches them. The walk-in is the shared `stad_in`.
4. The world is proven by W2. The rows package is not pinned; a red on ST16b on rows first asks whether 20261108110000 is applied
   (the trace says).
5. No boss is killed by shortcut: the card ends in a FAIL by design. One push takes Gyth from full to 19 %, and the leap is its
   premise. The 50 % step is bs-stadium's (Fifty), not read here.
6. The marks are set right before the action, and the windows are widened (F1). The waves wait on their own `seen` lines.
7. Nothing is scaled.
8. The card does not see the stands emptying or Rend's run home. There is no shot; nothing here needs eyes.
9. `forbid_err` is on every step, with no `allow`.
10. The card depends on the module, `rows:Blackrock-Spire` and trt. It goes stale with them.
11. The Setup is the stadium family's (setup-size, setup-share, god-off: the same three lint findings as bs-stadium and
    bs-stadium-fail, from the shared `stad_setup`). It is not changed here; that is the family's open item.
12. The lead faction is said (above).

## 5. Residuals, by name

- If Nefarius left One's view before e (no known path does), `gone 10162` after e would read red falsely. The wire's earlier
  `gone 10162` and the trace's p7 tell the two apart.
- Expected run time: about 12 min (Setup about 2-3 min with the clear, then the 7 waves about 7 min, Gyth and the evade about
  1 min). est 718 s, timeout 1500 s.
