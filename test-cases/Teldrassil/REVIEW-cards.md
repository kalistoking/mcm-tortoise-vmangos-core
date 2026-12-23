# Teldrassil card review (tc/td-cards from 035627140), 2026-11-11

Scope: the four cards built by `test-cases/Teldrassil/td_cards.py` with `td_floor.tsv`:
- td-mist (`Mist/`): Setup, Accept, Walk, Home, Turn in;
- td-mist-lost (`Mist/`): Setup, Accept, Away, Back, Timer;
- td-sethir (`Sethir-the-Ancient/`): Setup, Pull, Kill;
- td-treshala (`Mortality-Wanes/`): Setup, Turn in.

They play One (level 60, Alliance) alone. They were checked against:
- SHEET.md (sections 1, 1.7, 1.8, 4.1, 5, 5.1, 6, 7, 8 and its DECISIONS; the defaults are taken: lead One, the walk-off vanish kept (D8), td-mist-lost gets away by `.go xyz`, td-treshala's world proof by an extra hop to Mist for `.npc aiinfo`, the 540 s limit read in td-mist-lost, the module's defects 1 and 3 as notes only);
- `agent-wiki/gaps-checklist.md`, every item;
- the module's C++ (`fork/1181dev:modules/mod-zone-teldrassil/src/teldrassil.cpp`, cited `td:<line>`) and the core it calls (`ScriptedFollowerAI.cpp`, `Creature.cpp`, `Player.cpp`, `Commands.cpp`);
- the lessons: (a) under `.gm on` the server sends a GM even unspawned objects and creatures (`GameObject.cpp:1278-1284`), and they leave the client after `.gm off` only at the next visibility pass; (b) `.quest complete` leaves the counters at 0, so `.quest status` is the server-side read (`Commands.cpp:4276`); (c) benilla's objective texts, dialog titles and speaker strings are assumptions;
- `ba_cards.py`, `hb_cards.py`, `sw_cards.py` (sw-galen-escort / sw-galen-lost as the escort model) and their reviews, for the house style.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`), after the fixes:
- `td_cards.py --check`: up to date, 4 cards. The generator, the cards, the floor table and this file are LF (0 CR).
- `lint-cards test-cases/Teldrassil`: 4 cards, 4 clean, 0 errors (teleport-floor: 12 points checked; the `.go creature 2499` hop is not checked because Sethir patrols).
- `play --dry`: every card resolves ("self-contained", precondition `lab=false`).

| card | as built | after the fixes |
|---|---|---|
| td-mist | **NO-GO** (F1: the arrival comes during the last leg, so MI5, MI8 and leg 6's MI4 read go red on C++) | **GO** for the first runs. est 220 s, timeout 440 s. C++: every step expected green. Rows (i3 / w1): Accept, Walk, Home declared; Turn in cannot judge by its premise. |
| td-mist-lost | **NO-GO** (F3: Accept was gated by a dialog title premise, and Q2's verdict hung on benilla's isComplete -1 alone) | **GO** for the first runs. est 600 s, timeout 930 s. C++: every step expected green. Rows: Accept, Away declared; Back cannot judge by its premise; Timer green. |
| td-sethir | **NO-GO** (F2: Sethir pulls a level 60 within 5 yd, and the Setup turned GM off on top of him) | **GO** for the first runs. est 120 s, timeout 310 s. C++: every step expected green. Rows: Pull declared; Kill cannot judge by its premise. |
| td-treshala | **NO-GO** (F3: the only judged step was gated by a dialog title premise) | **GO** for the first runs. est 70 s, timeout 250 s. C++: green. Rows: Turn in declared. |

---

## 1. Findings and fixes

**F1 (high, td-mist): the arrival happened during the last leg.** The sixth leg ends 3 yd short of Arynia, and Mist follows a yard or two behind One. Her `MoveInLineOfSight` fires on her relocation within 10 yd of Arynia (`td:62-74`). That is in the last metres of the leg, while One still walks. 1330, 1340, the credit and the vanish (`DisappearAndDie` at the next 300 ms follow check, `gone` about 2.3 s after 1330) all came before the leg ended. The card set the clock trtW0 and the mark `w` after the leg's `.gps` read, the fallback wait, the pick, the read and the catch-up wait. That is about 8-10 s later. On C++, three things went red:
- MI5: `trtsayat('1330', trtW0, 0, 15)` read dt of about -10, so 'off';
- MI8: the `gone` lay before the window `h-2..h+5`, because `h` was the `until` that found 1330 already heard;
- the leg-6 MI4 read: Mist was already gone ('td mist=gone').

Fix:
- Walk keeps legs 1-5 with their MI4 reads.
- Home starts with the record re-armed, then trtW0 and a plain mark `w`. Then it walks leg 6 (with its fallback) and reads the place (`td ar ok`, now Home's premise). Then it waits for 1330, at most 30 s from `w`.
- MI5 reads `trtsayat('1330', trtW0, 0, 30)`.
- MI8 is anchored on Arynia's 1330 line in the chat log (`anchor_on` the text, `anchor_log = "chat"`, after `w`, within 5 s).
- Leg 6 has no Mist read.

**F2 (high, td-sethir): his 5 yd pull and his patrol were not handled.** Sethir is level 12 and faction 14. Against One's 60 his aggro range bottoms out at the combat range: `Creature.cpp:2110-2113` makes the minimum min(detection, 5 yd). So he does pull One within 5 yd. The SHEET's "does not pull by sight" holds only beyond that. `.go creature 2499` lands One on him, and the Setup then turned GM off and waited 2 s. That gave three failure paths:
- he pulled One inside the control Setup. Its SE9 forbid (`seen 6911` from s0 to su) then saw the six minions, and the card became cannot judge;
- he had walked on during the hop's 8 s wait, and both "near" premises (11 yd) failed;
- the melee hold's walk-in brought One within 5 yd before the plain mark `a`. The plain-mark windows (`seen 6911` / `attack start` within 2-3 s of `a`) then missed the minions.

Fix:
- GM stays on through the Setup and the Pull's premises. Both unit premises accept near or far (`any`).
- The Pull sets a plain mark `a0` at `.gm off`. It then re-picks Sethir as a player (lint `gm-target`), holds melee, and runs an `until` that attacks once he is within 10 yd. That `until` ends when One is in combat, which is the mark `a`, whoever started the fight.
- SE6 and SE3's "no seventh" run from `a0` to the step's end.
- SE2 expects "Filfh" in the chat log within 2 s of `a` (the `until`'s 2 s lead included). Its count of one is the Lua record's.
- SE3's six and SE4's six attackers are anchored on that chat line (within 2 s / 3 s). The say comes first in `Aggro` (`td:105-114`), and the summons follow it.
- SE9's Pull forbid runs to `a0`, all under GM: no 6911 exists before an aggro, so lesson (a) does not bite.

**F3 (medium, lessons b and c): verdicts and premises hung on benilla's client reads.**
- MI1 and TR1 were premises on the quest dialog's title (`GetTitleText` in benilla's quest frames, unverified). If the frames answer differently, the Accept of both Mist cards and td-treshala's only judged step were cannot judge on every run. Fix: the title is still read, as a record. The premises are the flow's own reads: `td accept=pressed` (trtAcc set by the Accept press) and `td reward=taken` (trtR set by the reward pick).
- MI5's speaker expected the exact string "Sentinel Arynia Cloudsbreak". Fix: an `any` of "Arynia" / "Cloudsbreak" (lab point 7).
- MI7 judged the client's isComplete = 1 beside `.quest status`. Fix: the client read is a record; MI7 is the server's `[COMPLETE]`.
- Q2 was judged only on the quest log's isComplete -1 between 538 and 552 s. Fix: `.quest status 938` must say `[INCOMPLETE]` at the accept + 534 s and `[FAILED]` at + 552 s. `Player.cpp:1688-1712`'s `FailQuest` sets QUEST_STATUS_FAILED, and `QuestDef.h:103-117` names it. The client's flag is recorded.
- Server reads added: MI9 gets `[INCOMPLETE]` 5 s after the loss (`OnEscortFailed(false)` is empty, `ScriptedFollowerAI.h:50`). Q1 gets `[INCOMPLETE]` after the accept. Q3 and TR3 get "Rewarded: Yes" after the turn-in, beside the quest log's absence and the bag scan.

**F4 (medium, td-sethir on rows): Kill outran its timeout.** On rows no minion exists. Each of the six minion hunts would poll its full 45 s, 270 s in all, against the step's 240 s. Fix: a hunt that finds no minion in 40 s ends itself and the rest at once (`trtKF`). On rows the step is about 60 s and cannot judge by its premise. On C++ a minion dies in a few swings.

**F5 (low): Lua clocks could leak from an earlier run in the same client.** `trtAcc`, `trtAt` and `trtR` were only ever set. A stale one would satisfy `hold_until`, the new flow premises or the one-time attack. Fix: each is cleared at its step's start.

**F6 (low, td-sethir): `quests_absent = [938]`.** `add()` gave every card but td-treshala quest 938. Fix: td-sethir has no quest and no `[setup]` table.

**F7 (low): the generator was committed with CRLF line ends**, and it had two dead `x if False else y` expressions. Fix: LF, and the dead branches removed.

**F8 (low): run time.** td-mist est 180 s → 220 s (timeout 390 → 440 s), td-sethir est 90 s → 120 s (timeout 270 → 310 s), td-treshala's Turn in step 60 s → 75 s, for the added reads.

## 2. The builder's deviations

1. **GM stays off; the reads use `.npc info`, `.quest status`, `.gps` without `.gm on`: accepted.** The commands check the account's level, not GM mode, and the sw cards do the same. One exception, by F2: in td-sethir GM stays on through the Setup and the Pull's premises. Its reads there run under GM, which is also fine.
2. **MI8 5 s and SE5 6 s windows: accepted.** The tap writes `gone` when the client's 2 s fade ends. MI8 now counts from the chat line of 1330 (F1).
3. **MI9 from `l0` before the hop, 10 s: accepted.** A live Mist is sent to a GM and a player alike. The continents' visibility distance (250 yd) keeps her streamed at 150 yd, so only her despawn gives a `gone`. Under GM at the away point the server may send her unspawned self again (lesson a), and she then leaves at the visibility pass after `.gm off`. Either `gone` falls inside `l0 + 10 s`. Back's MI10 window (loss + 288-321 s) lies far from the GM hop home, whose possible early `seen` comes at about loss + 5 s.
4. **SE5: one window per kill on the `until` marks d1-d6, a count of six and a six-deaths premise: accepted with a caveat.** If two kills fall within about 2 s, one window may hold the previous corpse's `gone`. The six-distinct count over the step backs each.
5. **`trash = "n/a"`: accepted.** The SHEET's "none" is not a valid value (`card.rs:2016-2018`: clear, keep, n/a).
6. **Walk reads Mist's position, not her AI class, at each leg's end: accepted.** W2 reads the class in the Setup. On rows she stands on her spawn, so at leg 1's end she is 60 yd away (beyond CheckInteractDistance 4, 30 yd) and farther at each later leg, while still streamed. On C++ she is within 30 yd only if she follows. The position is the follow proof on both modes, and `move 3568` on leg 1 is the wire's. In sw-galen-escort the escort leads and Orko follows; here the NPC follows the player, so her distance at the player's stops is the right read.

## 3. Checked and sound

- **The module's paths:** the accept hook (`td:130-142`: faction 79, `StartFollow`, flags 0 through `fol:314-351`); the arrival (`td:62-88`: 1330 by Arynia (`pWho`), 1340 by Mist, `GroupEventHappens` while INCOMPLETE, `SetFollowComplete` with no end event, then `DisappearAndDie` at the next check, `fol:215-220`); the lost check (`fol:262-268`: beyond 100 yd, `fol:15`, every 300 ms, `OnEscortFailed(false)` empty, then `DisappearAndDie`); Sethir's `Aggro` (`td:105-114`: one say, six `DoSpawnCreature(6911, 8.0f, TIMED_OR_CORPSE_DESPAWN, 1000)`, each `AttackStart(pUnit)`); Treshala's reward hook (`td:150-161`: cry 18, returns false, so the core's reward runs).
- **The windows, by hand:** every premise and expect sits in marks of its own step, except the later-step premises, which read an earlier step's marks on purpose: Walk / Away on Accept's `qa`, Back on Away's `l0..ag`, td-mist's Turn in on Home's `hq`. Every `until` mark carries its 2 s lead in the numbers above. The anchored clauses search from a mark of their own step. Every `forbid_err` runs from its step's first mark to the step's end. The GM reads select One first and clear the target after.
- **expect_fail:**
  - td-mist i3 / w1 = Accept, Walk, Home (MI2-MI8 fail on rows). Turn in cannot judge by MI7's premise.
  - td-mist-lost i3 / w1 = Accept, Away (MI2, MI3, MI9). Back cannot judge by its `gone` premise; Timer's Q2 is the core's, green.
  - td-sethir i3 / w1 = Pull (SE2, SE3 red; SE4's anchor never comes; SE6 green). Kill cannot judge by its six-deaths premise.
  - td-treshala i3 / w1 = Turn in (TR2).
  - No declared step is cannot judge on rows, and no unjudged step is declared.
- **Lessons:** (a) every spawn or despawn read comes after `.gm off` plus at least 2 s, or does not depend on GM (point 3 above, F2). (b) No `.quest complete` is used; td-treshala's `.quest add 1142` plus the pendant is read `[COMPLETE]` by `.quest status`. (c) No verdict hangs on a client text of benilla's: the dialog titles and isComplete are recorded, the speaker is tolerant, and the monster lines are the server's broadcast texts.
- **Run time and the clock:** td-mist-lost waits for Mist's 300 s respawn (window loss + 288-321 s) and the 540 s limit (reads at + 534 / + 552 s), about 10 min. Every card's header says not to run between 02:00 and 03:00 (event 152).
- **The module's defects 1 and 3** are notes in td-mist's header; no card meets them.

## 4. Left open for the first runs (SHEET 7)

- the walk: the five legs on foot (a fallback `.go xyz` means a blocked leg), Mist's distance at each leg's end, and the catch-up wait;
- the arrival: that 1330 comes during leg 6 or right after it, and the delay from 1330 to `gone` (expected about 2.3 s);
- the chat log's capture of Arynia's 1330 and Sethir's "Filfh" (the anchors: the texts are the server's, only the capture is open), and 1330's speaker string;
- the quest log's isComplete after MI7 and after the timer (recorded, not judged); the `.quest status` line form with "Rewarded: Yes";
- the away spot and the delay from the hop to `gone`; the respawn's moment against loss + 288-321 s;
- Sethir: where the hop lands, who pulls first, and that the minions' `attack start by 6911` lines are on the wire (their create packets come before their attacks);
- Treshala's cry on the wire (`emote 18 by 4521`) and the core's `emote 1` beside it;
- the dialog title records (`td dlg=`).

## 5. Running split

Four cards, each run once on a C++ world (i1 / i2 / w2) and once on a rows world (i3 / w1): td-mist about 4 min, td-mist-lost about 10 min, td-sethir about 2 min, td-treshala about 1 min.
- On one world, run td-mist, td-mist-lost and td-treshala one after the other, never at once. There is one Mist, and td-treshala's world proof reads her. Wait 5 min after a Mist card before the next, for her 300 s respawn.
- td-sethir is independent. A rerun waits for Sethir's 120 s respawn.
- No run between 02:00 and 03:00.

## 6. Round 1 (r444-r447)

Runs: td-mist i3-20261111-151900 / i2-20261111-151902, td-mist-lost i3-20261111-153049 / i2-20261111-153049, td-sethir w1-20261111-151858 (rows) / i1-20261111-151904 (C++), td-treshala w1-20261111-152518 / i1-20261111-152658 (green on both, not changed).

- **Mist cards, the Accept premise window (card defect).** `lread` sets its mark, then the read, then the end mark; the Walk premise (td-mist) and the Away premise (td-mist-lost) closed on the start mark `qa`, so the read always landed after the window: td-mist 15:21:21.891 against qa .889, td-mist-lost 15:33:08.685 against qa .683, and Walk, Turn in and Away went nelze. Fix: both windows close on `qae`. Every other window of the four cards was checked for the same pattern (a window that closes on a read's start mark when the read's end mark exists): none is left.
- **td-mist, legs 4 and 5 (card defect).** The straight line's fourth point (10696.2, 1978.7) is on a lower branch of a Kalidar tree: the column there has the terrain at 1336.50, the branch's top (Kalidartree01.m2) at 1320.50 and its underside at 1313.43 (vmapfloor), so the floor table took the branch, 16 yd under the forest floor. The walk to it was blocked by the trunk at once (i2 trt.log: `walk 59.5 yd -> walked 2.2 yd, blocked at X 10711.7 Y 2033.9`), the fallback `.go xyz` to [10696.2, 1978.7, 1320.75] at 15:22:40.268 dropped One 6.8 yd, and the next leg's fallback from under the tree (15:22:55.905) fell 53.6 yd, the track down to z 1218. The Lua reads say it: `td p4 d=57.4`, `td leg4=fallback`, `td mist=far`, `td leg5=fallback`, `td mist=gone`; Mist's lost check took her (`gone 3568` 15:22:57.565 on i2, 15:22:35.577 on i3), so Home heard no 1330 (`td say1330=none`). Fix: the way bends east of the tree, seven legs (59.6, 59.6, 59.6, 23.6, 59.1, 58.2, 58.3 yd, 378.1 yd in all), every new point on the terrain with no model face over it along the legs (vmapfloor samples of each leg's line). The Walk step's timeout goes to 270 s. MI5-MI8 (Home) failed only because Mist was gone; with her following to the well they should pass on both modes (R1 is applied).
- **td-sethir on rows, w1-20261111-151858 (card defects, no rows defect).** The rows did what the C++ does: Filfh at 15:19:35.197 with six `seen 6911` and six `target 6911 -> player` in the same tick, and six minions swinging at One (`melee by 6911 on player`, six casters) at 15:19:37.110. Three things were the card's. (1) SE4 counted `attack start by 6911 on player` per caster and found two (1667, 166b): a minion summoned and set on One in one tick sends its attack start before the client has the unit, so the line is no count. SE4 now counts a swing (`melee by 6911 on player`) or an attack start per caster within 4 s of the line. (2) One's melee walk-in and swing killed Sethir in the Pull itself (`hp- 6909 0/288` 15:19:39.118). (3) The kill poll called `AttackTarget()` on every repeat, and it toggles: 1667 died at 15:19:42.762 (gone 44.775), then the swing on 1668 went start / stop every 0.5 s from 15:19:43.459, with `swing refused: facing` at 44.525 (no turn), and hunts 2-6 gave up together at 15:20:21.159. Fix: One waits on Sethir's patrol and lets him pull (below); the Kill holds melee (turned to the target) and swings under a guard (`trtswing()`: `AttackTarget()` only while not swinging, as in Elwynn's cards), 0.5 s after each pick; a corpse is passed over by the tab; SE5's per-minion windows hang on each death line (`hp- 6911 0/` after the hunt's start mark k1-k6), not on the poll's mark.
- **td-sethir on C++, i1-20261111-151904 (card defect, no module defect).** The hop left One 30.7 yd from Sethir; the melee hold's walk-ins along his patrol went down several times (the hold's `in the air` lines) and were blocked 10.7 yd from him at (11028.5, 1900.9, 1325.5), on a lower surface of the tree, while he waited at his sixth point. No fight started, `td attack` at 15:22:00.815 was refused for range, and One fell to z 1236 near (11050, 1915) at 15:22:04; `td n66151=0` and the kills timed out. His whole patrol (guid 2499, `tw_world_creature_movement.sql`) is on Kalidartree09 surfaces with the terrain far below, so a walk after him is a fall. Fix: after the AI read the Setup puts One (GM on) on a wait spot of the patrol, (11037.3, 1915.3), on the branch between its sixth and seventh points, which he passes both ways within 1 yd; the Pull turns GM off and waits up to 120 s for his pull (5 yd at One's level); One neither walks nor swings in the Pull, so Sethir lives on to the Kill. A new Setup premise checks One on the spot (`.gps`, within 3 yd, |dz| < 3).
- **Rows and module.** No rows defect: the rows (event 3568002, TALK 66151 and six TEMP_SUMMON_CREATURE 6911 that attack the aggressor) matched the C++ in every line the rows run reached. No module defect: the C++ run never reached Sethir's aggro.

Open after round 1: that Sethir pulls One on the wait spot (the 5 yd radius on his branch; the rows run's pull stopped him 4.2 yd from it), the swing guard's events on benilla (the Elwynn cards use the same guard), and the kill's corpse handling with six minions on One.

Rerun split: td-sethir is independent and can run on a C++ and a rows world at once (i1 and w1, or i2 and i3). td-mist then td-mist-lost on the same world, 5 min apart for Mist's respawn, the C++ and the rows world in parallel. td-treshala needs no rerun.

## 7. Round 2 (r449)

Runs: td-mist i2-20261111-160912 (C++: PASSED 3, FAILED Walk and Home, cannot Turn in) and i3-20261111-160911 (rows, green). td-mist-lost, td-sethir and td-treshala are green on both modes and not changed (their card.toml files are byte-identical).

All three C++ reds have one cause: a harpy pulled One at leg 1's end, and Mist fought it for 115 s, over legs 2-7 and into the well. The escort itself held: she never left, the quest never failed, and the turn-in was rewarded at 16:14:44.

- **The pull (the route, not the module).** Leg 1 ends 4.1 yd from spawn 49473 (Bloodfeather Fury / Wind Witch / Matriarch, 2019 / 2020 / 2021, wander 5 yd, `cre`). The minimum aggro radius is 5 yd at any level difference (`Creature.cpp:1982-1985`), so she pulls a level 60 there whenever her wander brings her close.
  - On i2 the Matriarch (2021, guid low 0xc141) walked to (10743.4, 2148.0) at 16:12:24.199. That is 4.1 yd from One's stop (`.gps` 10741.43 2151.62 at 16:12:26.970). She pulled One at 16:12:27.055 (`attack start by 2021 on player`, then her Lightning Bolt 9532).
  - Mist assisted 0.24 s later (`attack start by 3568 on 2021` at 16:12:27.294). This is the follower's `AssistPlayerInCombat` (`fol:49-90`): it attacks whatever attacks a player.
  - The harpy died at 16:14:22.766 (`hp- 2021 0/242`).
  - On i3 the same spawn stood 5.4-7.4 yd from One's stop (10748.9 2151.8, then 10746.3 2149.3, against `.gps` 10741.48 2151.71 at 16:11:53.582). There was no pull, and no `attack start` line in the whole run.
  - Webwood Silkspinners (2000, wander 5 yd) stand 4.8-8.6 yd off legs 2, 3 and 5, so a pull can happen there too.
  - The trash note of td-mist said "the forest's beasts do not pull a level 60". It now names these spawns (td-mist-lost keeps its own, unchanged).
- **Walk, leg 2 `td mist=far` (16:12:49.685).** The cause is the fight, not her follow distance or speed and not One's pace.
  - The harpy stood and cast from (10738.3, 2131.0) (`move 2021 stop` at 16:12:44.574), and Mist meleed her there. At the read she was about (10736, 2124): 31.5 yd from One at p2 (`td p2 d=0.1`), just past the client's 30 yd.
  - The harpy ran after One at 16:12:48.433, and Mist came with her: (10733.5, 2114.7) at 16:12:50.907 is 21.8 yd from One. The old 6 s catch-up wait let leg 3 go on that, and legs 3-6 read `near` with the fight still on.
  - Her follow is otherwise what it was on rows: the same legs, the same pace, `near` on every leg.
  - It is no loss either. The lost check does not run while she has a victim (`fol:210`), and `td q=failed` never came.
  - MI4's clause is "she follows the accepting player". The SHEET's read ("within 30 yd at each leg's end, the premise of the next leg") is about losing her, not about her exact place at the instant One stops.
- **Home, 1330 / 1340 after `hs..hse`.** The arrival needs Mist without a victim (`td:66`, `!m_creature->GetVictim()`). The C++ timing:
  - One reached the well at 16:14:00.4 (p7). Mist fought the harpy beside him: at 16:14:16.295 she was 9.6 yd from Arynia (10670.1, 1871.8), inside 10 yd but in combat, so no line.
  - The wait for 1330 ran out at trtW0 + 30 s (mark h at 16:14:21). The read at 16:14:22.965 said `none`, 0.2 s after the kill.
  - After the kill she evaded and ran back to One (`move 3568` at 16:14:23.143, from about 23 yd of Arynia, 7.95 yd/s). She crossed 10 yd at about 16:14:24.8.
  - 1330 and 1340 came at 16:14:25.207, in the same tick as `move 3568 stop at 10670.2 1868.4` (`SetFollowComplete`), 7.0 yd from Arynia.
  - So the trigger is her relocation inside 10 yd once she has no victim: about 0.4 s after the crossing and 2.4 s after the kill.
  - On rows (no fight) 1330 came 7.3 s into the last leg. The C++ line is not slow; it waited for the fight, as the module's own condition says.
  - The counts were right (`td n1330=1 td n1340=1` at 16:14:35.642), and MI8's `gone 3568` came 2.2 s after the line (16:14:27.441).
- **Turn in, COMPLETE outside hq.** The `hq` status read hangs on h, which was the wait's 30 s timeout here, not the hearing. Its `.quest status` answered `[INCOMPLETE]` at 16:14:25.041, 166 ms before the credit, which comes in 1330's tick (`td:70-84`). The quest log read `td q=complete` at 16:14:27.525, and the turn-in's read said "Rewarded: Yes" at 16:14:44.359.

Fixes (td-mist only):
- **MI4, legs 1-6.** Mark gN, then an `until` of at most 15 s (every 0.5 s) for Mist within CheckInteractDistance 4, then the read, then gNe. The read is now the catch-up wait's own result: `near` once she has come.
  - A wrong world still fails. A Mist that does not follow stands on her spawn, 60 yd and more from leg 1's end, and reads `far` after the 15 s.
  - i2's leg 2 would have read `near` by 16:12:51 at the latest.
- **MI5 / MI6, the arrival.** The Home step clears a fight clock trtF with trtW0. The wait for 1330 polls every 0.5 s and stamps trtF while One (`UnitAffectingCombat('player')`) or Mist (re-picked by name) is in combat. It ends on the hearing, or 30 s after the later of the leg's start and trtF, 180 s at most.
  - MI5 reads 1330 within 0-30 s of that later time. dt cannot be negative: the poll that hears the line ends the wait before it stamps trtF.
  - A record `td fight=` gives the seconds from the last seen fight to 1330 (`none` without a fight).
  - On i2: trtF at about 16:14:22.5, 1330 at 16:14:25.207, dt about 2.7.
  - A world with no arrival is still red: no 1330 comes, and a fight only lengthens the wait while it is seen.
  - 1340 stays within 1 s of 1330 (the same tick on both runs).
- **MI7.** No change of its own: `hq` follows h, which is now the hearing, so `.quest status` comes about 3.5 s after the credit.
- **MI8 and the counts.** Unchanged; they are anchored on 1330 already.
- **Time.** The Home step's timeout goes from 150 s to 300 s (a 180 s wait). The card's est goes from 240 s to 300 s, and its timeout from 470 s to 540 s.

The rows run against the new windows (i3-20261111-160911):
- Legs 1-6 read `near` at once (16:11:59.837 ... 16:13:16.727), so each wait ends on its first poll.
- 1330 came at 16:13:25.100, before the wait starts (after `td ar ok` at 16:13:31.330). h is set at once, with no fight seen: One was never in combat, and Mist was gone. dt = 7.3 against trtW0, in 0..30.
- `hs` and `hq` come at the same moments as before. `[COMPLETE]` was at 16:13:35.958, and `gone 3568` and the counts are unchanged.
- The rows run stays green.

Module and rows:
- **No module defect.** The follower's assist and the arrival's victim gate are the C++'s design, and the line comes 0.4 s after she is inside 10 yd without a fight.
- **A rows question, not judged by any card yet.** i3 met no pull. Does the rows Mist (CreatureEventAI with a follow motion) assist One against a hostile, and does her evade after a fight return her to the follow or to her spawn? Either would differ from the C++ (`fol:160-185`, `fol:225-231`).

Open after round 2:
- That benilla's `UnitAffectingCombat` reads `true` for a fighting Mist and for a pulled One. Only `idle` has been seen so far, in the Setup premise. If it never reads `true`, the Home wait falls back to the old 30 s from trtW0.
- Whether a fight that outlasts the 15 s at a leg's end, with the harpy kiting One at Lightning Bolt range, keeps Mist beyond 30 yd. i2's leg 2 lasted under 2 s past the read.
- Moving leg 1's end 12 yd or more from spawn 49473 would make the pull rare. It needs new floor rows, so it is not done here.
