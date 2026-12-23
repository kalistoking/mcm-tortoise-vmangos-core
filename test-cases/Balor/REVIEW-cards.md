# Balor card review (tc/ba-cards from cf7b707e4), 2026-11-11

Scope: the one card built by `test-cases/Balor/ba_cards.py`:
- ba-explosives: Setup, No quest, Forge, Again, Watchtower, Outer wall, Done, Cleanup.

It plays One (level 60) alone (SHEET 4.1, the default taken). It was checked against:
- SHEET.md (sections 1, 1.6, 4.1, 5, 5.1, 6, 7, 8.3 and its DECISIONS; the defaults are taken: lead One, `.quest add 41698`, D3 accepted, no turn-in at Rufus);
- `agent-wiki/gaps-checklist.md`, every item;
- the module's C++ (`fork/1181dev:modules/mod-zone-balor/src/balor.cpp`, cited `ba:<line>`);
- the Hillsbrad lessons: (a) GOs sent under `.gm on` leave the client only at the next visibility pass, (b) `.quest complete` leaves the counters at 0, so `.quest status` is the server-side read (`Commands.cpp:4276`), (c) the objective line's text form is unverified;
- the Swamp of Sorrows and Hillsbrad Foothills cards (`sw_cards.py`, `hb_cards.py`, their `REVIEW-cards.md`) as the house style.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the card was regenerated from it.

Tool checks (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`), after the fixes:
- `ba_cards.py --check`: up to date, 1 card. The generator, the card, the floor table and this file are LF (0 CR).
- `lint-cards test-cases/Balor`: 1 card, 1 clean, 0 errors (teleport-floor: 2 points checked).
- `play --dry`: the card resolves ("self-contained", precondition `lab=false`). Steps: 9 (8 the card's own, one written by trt). est 150 s, timeout 350 s.

| card | as built | after the fixes |
|---|---|---|
| ba-explosives | **NO-GO** (F1: EX3 sat in the control Setup, so it could never go red; F2: Again was declared a fail on rows, where it is cannot judge by its premise) | **GO** for the first runs. C++: every step expected green. Rows (i3 / w1): Forge, Watchtower and Outer wall declared (`expect_fail`); Again and Done cannot judge by their premises; No quest green. |

---

## 1. Findings and fixes

**F1 (high): EX3 could not go red.** The click without the quest and its "nothing opens" check sat in the Setup, which is `control = true`. A failed control step turns the whole card into cannot judge, so a wrong gossip on EX3 would never show as a fail.
Fix: a judged step "No quest" between Setup and Forge. Its premise is that 41698 is not in the quest log (`ba q absent`, read before the click); then the click on the barrel and EX3 `ba gossip=none` (`ba:131-132`). The Setup keeps only the hop, the place, the barrel's `.gobject info` and the `lab` read.

**F2 (medium): Again was declared on rows.** `expect_fail` on i3 / w1 listed Forge, Again, Watchtower and Outer wall. On rows the forge is never credited, so Again's premise (forge done) breaks and the step is cannot judge; `expect_fail` marks only steps that failed (Hillsbrad F2). SHEET 5 says the same.
Fix: Again is out of the list; `expect_fail` = Forge, Watchtower, Outer wall. The header text says why.

**F3 (medium, lessons b and c): the verdicts hung on one text form.** Every objective check expected the exact line "Explosive placed at the forge: 1/1" (the form is a lab question, SHEET 7.4), and EX7 hung on the client's complete flag.
Fix:
- a new Lua read `trtqx` returns `ba q forge=<done|open|?> tower=… wall=…` from the leaderboard's `finished` flag (benilla counts it from the slot counters), each objective found by a word of its text, or `ba q absent`. The checks expect `forge=done` etc., with the raw line kept as an `any` alternative;
- EX7 is judged on the server: `.quest status 41698` after the third pick must print `Quest ID: 41698 - [COMPLETE]` (`Commands.cpp:4276`). The client's flag (`trtqc`) is still recorded;
- Q2 also gets a server premise: `.quest status 41698` says `[INCOMPLETE]` after the add.

**F4 (medium): Done's EX8 had no premise.** "Nothing opens after the quest is complete" passed vacuously on rows (nothing ever opens there), and on C++ a failed EX7 would have made EX8 read as a wrong verdict about the complete state.
Fix: Done's premise is the Outer wall's `[COMPLETE]` read (marks `qd`..`qde`). On rows today Done is therefore cannot judge, not green. That deviates from SHEET 5's "EX8 green on rows", on purpose: a green there proves nothing about `ba:65`.

**F5 (medium): Watchtower and Outer wall had no premise on their own objective.** A crate or box click with its objective already done (a rerun leftover, a stray credit) would have read as an EX2 fail.
Fix: each step's premise is its own objective open, read in the previous pick's window (`tower=open` in `p1`..`p1e`, `wall=open` in `p3`..`p3e`).

**F6 (low): EX4's "gossip closed" could pass with no pick.** If `trtgsel` found no option, the frame stayed or closed by itself and `ba gossip=none` could still read true.
Fix: each pick step also expects `sel+ Place the explosives` (the option found and sent).

**F7 (low): the pick reads came at a fixed 2 s.** Fix: after the pick an `until` polls every 0.25 s, up to 3 s, for the frame closed and the step's own objective done; then the reads. A slow server gives a late green instead of a false red; a real fail still reads after 3 s.

**F8 (low): the barrel hop stood near a Ravager.** The spot 3 yd south of the barrel was 10.6 yd from the Ravager 2588477, whose wander radius is 5 yd; at the wander's edge it comes within the ~5 yd aggro radius of a level 60 against level 29-35.
Fix: the hop is 3 yd west (-9158.1 3466.2, single-floor terrain 70.644, z 70.89 in the card), regenerated into `ba_floor.tsv`.

**F9 (low): the crate's clear radius.** `clear_trash` r = 8 at the crate; `.aoedamage` measures 3D distance plus bounding radii, and the Warlock 2588509 on the tower stands 8.1 yd off in 3D.
Fix: r = 10. It takes the Ravager 2588508 and the Warlock 2588509; the Raider 2588505 (11.6 yd) stays out. The comment gives the distances.

**F10 (low): the place premise was looser than the click.** `d <= 6` in 2D, while benilla grays a QUESTGIVER GO beyond 5.5555 yd.
Fix: 3D distance `<= 5` and `|dz| < 3` at all three spots.

**F11 (low): the `lab` read's target.** `.npc aiinfo` read whatever `TargetNearestEnemy` found, maybe nothing (Hillsbrad F4).
Fix: an `until` selects the Stormreaver Ravager by name before the read. The read stays decoration in Balor: no knob boss stands there, so only a test-knob line could fail `lab = false`. It is kept for the house style.

**Quote fix: what carries EX1.** The header and quotes said `forbid_err` carries EX1 (the click reaches the object). A "too far away" error never reaches the server's console: the client grays an out-of-reach GO and the runner's `click` then stops the run, as it does when the object is not streamed within 5 s. EX1 is carried by the `.gobject info 5022619` premise ("Object is spawned.", `Commands.cpp:9765-9766`) plus every click. The quotes and the header now say so.

## 2. The builder's deviations

1. **The preconditions and the `aiinfo` read:** accepted, with the target picked by name (F11).
2. **`clear_trash` instead of 5.1's GM-on `.aoedamage`:** accepted. `.aoedamage` hits only what a non-GM may attack, so the GM-on form of 5.1 would do nothing; `clear_trash` turns GM off and adds a proof pass (a third pass and a 3 s `hp-` forbid). Radius per F9.
3. **Own hop spots from vmapfloor:** accepted, the barrel spot moved (F8). The crate and box spots stand.
4. **EX1 carried by `forbid_err`:** rejected as stated; EX1 is carried by the `.gobject info` premise and the clicks (the quote fix above).
5. **Extra place reads (`.gps` after each hop):** accepted (gaps question 11); the threshold tightened (F10).

## 3. Checked and sound

- **The module's paths:** OnUse (`ba:124-136`) shows the gossip only while the quest is INCOMPLETE and the object's own objective is not done (`HasIncomplete`, `ba:59-77`); otherwise `return true` with nothing shown. GossipSelect (`ba:162-176`) credits the object's own trigger NPC and closes the menu. EX2-EX8 follow these lines.
- **EX5:** the forge counter cannot exceed 1/1 (the core caps the credit), so EX5 can fall only through the other two lines; it reads all three twice (`min = 2`) over 3 s after the click. Whether a gossip opened is recorded, not judged (C++ none; rows after R1 a gossip again, D3 accepted, DECISIONS 4). An opened gossip is closed without a pick.
- **Lesson (a)** does not bite: the three objects are always spawned, no check reads an object's presence in the client, `.gobject info` is a server read, and every click comes at least 2 s after `.gm off`.
- **Lesson (b):** no `.quest complete` is used; the quest is reached by three real picks, and the complete state is read with `.quest status`.
- **The windows, by hand:** every premise and expect sits in marks of its own step, except the later-step premises, which read an earlier step's marks on purpose (Watchtower `p1`, Outer wall `p3`, Done `qd`); every `forbid_err` runs from its step's first mark to the step end. `.quest add` / `remove` / `status` select One first (`TargetUnit('player')`) and clear the target before the click.
- **expect_fail:** i3 / w1 = Forge, Watchtower, Outer wall: the steps that fail on rows today (no gossip, no credit, R1). No quest is green on both; Again and Done are cannot judge on rows.
- **Cleanup:** removes 41698 and reads `ba q absent`; the Setup also removes a leftover of an aborted run.

## 4. Left open for the first runs (SHEET 7)

- the hop spots: the landing within 3 yd and in sight at the barrel (new spot), the crate and the box on the wall (z 114);
- the GO gossip strings `trtgt` / `trtgo` read (EX2's exact `opts=[<Place the explosives.>]`);
- the inert-click read (`GossipFrame:IsVisible()`) on EX3, EX5 and EX8;
- the objective line's form ("Explosive placed at the forge: 0/1") and whether `trtqx` finds the three by their words (a `?` token means it did not);
- whether `clear_trash` r = 10 at the crate kills both guards on the tower (z 80.6) and leaves the Raider; every `attack start` at the three spots;
- the `.quest status` line form on this build (`[INCOMPLETE]` / `[COMPLETE]`);
- the fog: the shots need a near camera.

## 5. Running split

One card. It runs on a C++ world (i1 / i2 / w2) and on a rows world (i3 / w1), two runs in all, about 2.5 min each (est 150 s, timeout 350 s). The Cleanup removes the quest; a stopped run's leftover is removed by the next Setup. No split: the steps share one quest's progress, and the three objectives must be credited in one run for EX7.
