# Thunder Bluff card review (tc/tb-cards from 6aaa60063), 2026-11-11

Scope: the three cards built by `test-cases/Thunder-Bluff/tb_cards.py` with `tb_floor.tsv`:
- tb-hoofprint (`Hoofprint/`): Setup, Without, Add, Hoofprint, After, Clean;
- tb-saern (`Saern-Priderunner/`): Setup, None, Complete, Lapse, Failed, Clean;
- tb-cairne-fight (`Cairne-Bloodhoof/`): Setup, Alone, Pair, Errors, Clean.

tb-hoofprint and tb-saern play Orko (Horde) alone. tb-cairne-fight plays One with the companion Two (Alliance). They were checked against:
- SHEET.md (sections 1, 4, 5, 5.1, 6, 7, 8 and DECISIONS), with these defaults taken: R1 as written; War Stomp at a whole second accepted (D2); Saern's silent click before 3581 ends recorded only; tb-saern in real time over the 390 s; the fight One with Two; no area-check call (DECISIONS 6); the hoofprint cast on oneself (DECISIONS 7); module defects are notes only;
- `agent-wiki/gaps-checklist.md`, every item;
- the module (`fork/1181dev:modules/mod-zone-thunder-bluff/src/thunder_bluff.cpp`, cited `tb:<line>`) and the core it calls (`CreatureAI.cpp`, `ScriptedAI.cpp`, `Creature.cpp`, `Unit.cpp`, `Spell.cpp`, `Commands.cpp`, `Player.cpp`, `QuestHandler.cpp`), with TortoiseBots `commands/Party.cpp` for the bot orders and benilla-twow's `crates/benilla-ui/src/script/gossip.rs` for the gossip API;
- the lessons: (a) GM visibility, the ~2 s pass after `.gm off`; (b) `.quest status`, never `.quest complete`; (c) benilla's client texts are assumptions; (d) a chat forbid needs a chat line in its window; (e) a melee hold before long waits, `.modify hp` sets max, ClearTarget leaves the server selection, a bot under GM does not run to a far target;
- `td_cards.py` and its REVIEW-cards.md, `ba_cards.py`, `hb_cards.py`, and the two-character fight cards of `sv_cards.py` / `bm_cards.py` for the house style.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`, lint by `<wow>/cargo-target/release/trt.exe`), after the fixes:
- `tb_cards.py --check`: up to date, 3 cards. The generator, the cards and this file are LF (0 CR). The floor table took the new pin point from vmapfloor.
- `lint-cards test-cases/Thunder-Bluff`: 3 cards, 3 clean, 0 errors (teleport-floor: 7 points checked).
- `play --dry`: every card resolves ("self-contained", precondition `lab=false`).

| card | as built | after the fixes |
|---|---|---|
| tb-hoofprint | **GO with fixes** (F4: the active-quest count was halved wrong; F9, F10: After had no COMPLETE premise, the select was unguarded on rows) | **GO** for the first runs. est 70 s, timeout 250 s. C++: every step expected green. Rows (i3 / w1): Hoofprint declared; After nelze posoudit (925 stays INCOMPLETE without R1). |
| tb-saern | **NO-GO** (F4: SA3's `act=1` read 0 on every world; F5: None declared failing on C++ against the defaults) | **GO** for the first runs. est 450 s, timeout 740 s. None recorded only. C++: every judged step expected green. Rows: Complete and Failed declared. |
| tb-cairne-fight | **NO-GO** (F1: the pin is inside Cairne's aggro radius; F2: a melee Two cannot be charged, CA6 and CA8 read red on C++; F7: Two held Cairne in the fight after the Clean) | **GO** for the first runs. est 170 s, timeout 380 s. CA9 recorded only. C++: every judged step expected green; Pair is nelze posoudit if Two walks in instead of opening from range. Rows: Alone and Pair declared. |

---

## 1. Findings and fixes

**F1 (high, tb-cairne-fight): the pin was inside Cairne's aggro radius.** The pin (-1209.64, -93.7) is 19.0 yd from Cairne. His radius on a level 60 is detection 20 minus the level difference (60 - 63), so 23 yd (`Creature.cpp:2070-2117`). `ScriptedAI.cpp:29` checks it as a 3D centre distance (`SizeFactor::None`). He would have taken Two in the Setup, and the whole card would have read a fight that started early.

Fix:
- The pin moves to (-1209.64, -87.2), floor 161.39. That is 25.6 yd (3D) from Cairne and 21.5 yd behind the fight spot. It is still inside the Charge's 8-25 yd: Two's combat reach alone is 1.5.
- Setup premise: no `attack start by 3057 on player-` (Two) from the summon to the Setup's end.
- Setup premise: a fresh `trthp()` read right before the pull says `combat=no`.

**F2 (high, tb-cairne-fight Pair): a melee Two defeats the Charge.** `.bot attack Two` ends the bot's stay (TortoiseBots `Party.cpp:449-450`, `:610`), and Two is a Warrior. The boss's Charge 22911 has rangeIndex 95, an 8 yd minimum, and `CreatureAI.cpp:111-119` returns CAST_FAIL_TOO_CLOSE below it. The module keeps the timer expired and retries (`tb:97-106`).
- If Two walks in, he joins the list only in melee, and CA6 reads red on C++ although the module is right.
- After a Charge, Two and Cairne stand together, so the next Charge (CA8, c+15..c+25) meets the same minimum.

Fix:
- CA6 carries `when` = Two's ranged opener on the wire in t..t+3 (Charge 100 / 6178 / 11578, Throw 2764, Shoot 2480 / 7918 / 7919, `spell <id> by player-`). Without one it is n/a, and Pair is nelze posoudit instead of red.
- CA7 and the CA8 forbid (no second Charge in c+1..c+14) stay judged, anchored on the Charge.
- The CA8 "next Charge" expect is dropped. That Charge is recorded on the wire, not judged.
- A recorded `.list threat` at t+6 shows who is on the list.

**F3 (medium, tb-cairne-fight Alone): nothing guarded Two joining the list early.** Two could join by a bot assist under the stay, or by a shout on One in combat (`Spell.cpp:1866`, `threatAssist`). Then the Charge fires in Alone, and CA5 and the timers are no longer the one-attacker case.

Fix:
- `.list threat` at a+26 (`Commands.cpp:1381-1398`) with two premises: "Player One (" is on the list and "Player Two (" is not.
- CA1 and Alone's anchor now read `attack start by 3057 on player [`, which is One only. The wire names another player `player-<guid>` (`wire.rs:159-166`).

**F4 (medium, tb-saern and tb-hoofprint helpers): `trtnact` divided by 4.** benilla has no `GetNumGossipActiveQuests`, and `GetGossipActiveQuests` gives two values per quest (title, level). So SA3's `act=1` read 0, a red on every world. Fix: divide by 2, with no dependence on the missing function.

**F5 (medium, tb-saern / tb-cairne-fight): C++ expect_fail against the defaults.** The defaults say Saern's silent click is recorded only and module defects are notes. No earlier zone declares a C++ fail.

Fix:
- tb-saern None becomes a recorded step: the click and the dialog read stay, and no clause judges them.
- The fight's CA9 forbid becomes a record: the console log keeps the line.
- Both cards lose their C++ expect_fail. Rows tb-saern is now ["Complete", "Failed"].
- SHEET DECISIONS 3's text ("C++ expect-failed until then") is superseded by the taken default. D3 and D6 stay open in SHEET 8.2 as module work.

**F6 (medium, tb-cairne-fight): the console was unread through the fight.** The builder had dropped `forbid_err` from Alone, Pair and Clean, because of the module line every 2.5 s. With CA9 a note, the card needs another way to keep a console guard.

Fix:
- Pair, Errors and Clean read `forbid_err` with `new_only`. The judge leaves out a text the console wrote before the window (`judge.rs:2416-2428`, the text without its stamp), so the known line is excluded after its first copy in Alone. Any other error is red.
- Alone keeps no console clause, because the line's first copy lands there on C++.
- The Setup keeps the whole clause: the GM One is not a target, so the AI returns before the call.

**F7 (medium, tb-cairne-fight Clean): Two kept Cairne in combat.** `.gm on` frees One, but Two is not a GM. Cairne would keep fighting him, and the Clean's `combat=no` premise would read nothing true. Fix: `.combatstop Two` after `.bot follow Two` (`Commands.cpp:13175-13188`: CombatStop and deleteReferences), as `sv_cards.py` does.

**F8 (low, tb-cairne-fight Setup): Two had no god mode.** SHEET 5.1 asks for it, and lab point 4 asks whether it can be given. The code answers that it can: `.god` takes the selected player (`Commands.cpp:14372-14394`).

Fix:
- The Setup selects Two and sends `.god on`, with the reply as a premise.
- It is not turned off in the Clean: the lint's god-off rule refuses any `.god off` in a card, because it cannot tell the target. Two keeps god mode after the run.

**F9 (low, tb-hoofprint After): no premise.** HO6, "the option is gone with 925 complete", was judged with no read of 925's state. Fix: `.quest status 925` "[COMPLETE]" as the step's premise. On rows before R1, After is now nelze posoudit, because 925 stays INCOMPLETE there, never a false green.

**F10 (low, tb-hoofprint Hoofprint): the select was unguarded.** On rows there is no option, and `SelectGossipOption(1)` ran anyway. Fix: `if trtnopt() > 0` guards it, and the Lua log records `tb select none`.

**F11 (low, tb-cairne-fight): trash_why and the estimate.**
- The 30 yd AoE also reaches Bluffwatchers 24704 and 24687 (28.8 and 28.9 yd off the fight spot). The other two stand 30-32 yd off the pin and 37 yd off the fight spot. trash_why now says so.
- The added reads lengthen the run: est 150 becomes 170 s, timeout 380 s.

## 2. The builder's points

1. **No wait_for on the Charge; windows anchored on it.** Accepted. A missed wait_for stops the timeline (card.rs), and on rows the Charge never comes. Checked by hand: c is at most t+3, and c+0.3..c+2.5 and c+1..c+14 end inside Pair (t+31).
2. **"No War Stomp before a Charge" in Alone.** Accepted. With one attacker no Charge can come (`tb:99`, position 1 of a list of one), so a..a+28 is the clean window.
3. **The AWAY point.** Accepted. (-1149.64, -108.7) has ground at 162.52 under a roof at 168.39, 60 yd off.
4. **The 19 yd pin inside the 20 yd detection.** Yes, it pulls him: the radius is 23 yd, not 20. See F1.
5. **C++ expect_fail vs recorded only.** Recorded only, per the defaults. See F5.
6. **Rows expect_fail.**
   - tb-hoofprint: Hoofprint (no option, no cast, no item) is right.
   - tb-saern: Complete (the reward window, D7) and Failed (the default text) are right. None is no longer judged.
   - tb-cairne-fight: Alone (no Uppercut / Cleave / Mortal Strike, D1) is right. Pair fails on rows when Two opens from range (no Charge, D1), and is nelze posoudit when he walks in; expect_fail only marks failed steps, so it holds either way. Errors is green on rows.

## 3. Checked and sound

- Every window by hand. Each hangs on a mark of its own step, and each `within` ends inside the step: Alone a+29, Pair t+31, the Lapse reads q+380 / q+393 against the step's 520 s.
- GM visibility. Every wire window starts at least 2 s after `.gm off` + `.gm visible on`. Every dialog read is made with GM off.
- Quest states come from `.quest status` (`Commands.cpp:4228-4300`, NONE / COMPLETE / INCOMPLETE / FAILED, `QuestDef.h:103-118`). There is no `.quest complete` anywhere.
- Client texts (gossip texts, option titles, combat-log strings) are recorded, or read with `any`. The judged reads are the dialog kind, the counts, `.quest status`, the bag scan and the wire spell records.
- The chat-silence probe (`gps_probe`) sits inside Errors. The fight holds `{ melee = true }` before every long wait. `.modify hp` is not used.
- ClearTarget comes after every GM pick, and a player's own pick follows before every server-selection read: `.list threat`, `.bot attack`.
- No bot is ordered under `.gm on`. Two acts only after One is out of GM.
- The leash and the reset: Cairne stands still in the fight (One is 4 yd in front). After `.gm on` and `.combatstop Two` his list holds only an untargetable GM, so he evades home, resets (`Creature.cpp:2726-2747`) and is read full and out of combat 13 s later.
- Run time: tb-hoofprint 70 s, tb-saern 450 s, tb-cairne-fight 170 s; each step has its own timeout.
- The no-run hour: every header says no run between 02:00 and 03:00 (event 152).

## 4. Left open for the first runs (SHEET 7)

- The pin. It lies 2.5 yd below the fight spot (floor 161.39, a slope toward Cairne's front). Cairne's line of sight to Two there (the Charge checks LoS) and the 23 yd radius in practice: the Setup premise reads the second.
- Two's opener after `.bot attack Two`: his Charge, a ranged shot, or a walk. Only an opener from range lets Pair be judged (lab point 4). Record the wire line that marks it.
- The `.list threat` lines with the slot's real names (the card's `One` / `Two` are mapped).
- The `.god on` reply for the selected bot.
- Client strings: the hoofprint option title, texts 7013 / 7014 / 90150 / 90151, and "Cairne Bloodhoof hits you" (SHEET lab point 2).
- The five Honor Guard death lines, and whether the two Bluffwatchers in the AoE die (lab point 3).
- The Lapse reads at q+380 / q+393 (lab point 8).
- Two keeps god mode after tb-cairne-fight; the lab clears it if the next card needs him mortal.

## 5. Running split

Three cards, each run once on a C++ world (i1 / i2 / w2) and once on a rows world (i3 / w1): tb-hoofprint about 1 min, tb-saern about 7.5 min, tb-cairne-fight about 3 min.
- tb-hoofprint and tb-saern both play Orko, so they run one after the other.
- Run tb-cairne-fight alone on its world. His fight and the clear reach everyone on the Elder Rise. A rerun waits 250 s for the Honor Guards' respawn.
- No run between 02:00 and 03:00.

## 6. Round 1 (r448)

Runs: tb-saern on i3-20261111-155051 and i2-20261111-155053, tb-cairne-fight on w1-20261111-155049 (rows) and i1-20261111-155051 (C++). tb-hoofprint was green on both modes and is unchanged.

### tb-saern, Lapse: the premise was read before its mark

- Cause: the step's first action was the `tb clock` read, and mark c0 came after it. The read landed outside the c0..c0e window.
- Evidence: i3, lua.log `15:53:27.393 tb clock=ok`, mark c0 at 15:53:27.911.
- Fix: mark c0 first, then the read, then a 1 s wait, then c0e.
- Every other window of both cards was checked for the same pattern (sp, hp, hf, sm, k/k2/k3, q0, q, qc, r1, f, ts, tg, ts2, cl, lt, lp, hq, e/pr). Each sets its mark before the act it reads. Only c0 was wrong.

### tb-cairne-fight, Pair: no Charge on either mode

- Cause: the Charge skips the top attacker (`SelectAttackingTarget(ATTACKING_TARGET_RANDOM, 1)`, `tb:97-106`; rows slot 1 `TARGET_T_HOSTILE_RANDOM_NOT_TOP`). It also needs a combat distance of 8-25 yd (`CreatureAI.cpp:105-119`). After `.bot attack Two`, Two ran in and joined the list only in melee: `Unit::Attack` adds no threat, damage does. So the only attacker that was not the top one stood under the 8 yd minimum. Once Two took the top, One stood in melee instead. No candidate was ever in range. CA7 and CA8 hang on the Charge, so they were nelze.
- Evidence, w1:
  - `.bot attack Two` at 15:52:36.412. Two ran to -1209.2 -106.7, 6 yd from Cairne, in 2.8 s.
  - Two's first melee at 15:52:38.361.
  - `.list threat` at 15:52:42: Two 378.1, One 353.6.
  - Cairne turned to Two at 15:52:43.244. No `22911` all step.
- Evidence, i1:
  - Two was netted by a summoned Bluffwatcher at 15:54:35.238 (12024 by 3084) and stopped 18 yd off. The net was gone at 15:54:40.53.
  - First melee at 15:54:41.188.
  - `.list threat` at 15:54:40: One only.
  - Cairne turned to Two at 15:54:48.391.
- Fix: Pair holds One in melee until Cairne's target is Two, in up to five 12 s segments with a swing between them. The premise `tb tt=two` is read in tt..tte. One then stops his swing and walks to 20 yd north of Cairne (-1209.64 -92.7, on the way to the pin). There he is the only attacker that is not the top one. 20 yd centre to centre is inside 8-25 yd of combat distance for any combat reach. The walk is given twice, in case a net or the Charge's stun stops the first one. Its premise is `reached X` in wo..woe.
- CA6 is now `spell 22911 by 3057` from t to 5 s after the walk (mark we), with no `when`. TWO_RANGED is gone. CA7 also takes War Stomp's cast start. CA8 is unchanged.

### tb-cairne-fight, Clean: Cairne was still in combat at the read

- Cause: `.combatstop Two` was given while Two stood beside Cairne. Two (the bot) attacked again at once: on w1 he re-aggroed 1.1 s later (a new summoned Bluffwatcher came with it); on i1 he attacked a guard 0.7 s later and Cairne 1.0 s later. The `tb hp=full combat=no` read therefore did come in hq..hqe, but it read `tb hp=low 995675/999300 combat=yes` (w1, 15:53:42.207) and `tb hp=low 995667/999300 combat=yes` (i1).
- Evidence: w1 combat stop at 15:53:28.742, re-aggro at 15:53:29.842; i1 combat stop at 15:55:28.119, guard at 15:55:28.778, Cairne at 15:55:29.153.
- Fix: the order is now `.gm on`, the hop 60 yd away, `.summon Two` (the summon keeps combat, TELE_TO_NOT_LEAVE_COMBAT), then `.combatstop Two` there, out of every guard's sight, then `.bot follow Two`. A wait of up to 20 s holds until Cairne reads full and out of combat, and then the hq read follows.

### tb-cairne-fight, Alone on w1 (rows): CA2's second Uppercut and both CA3 Cleaves were late

- Verdict: accepted rows timing, set by the core's spell-list clock. Not a rows row defect, and not a card anchor defect.
- Cause: a spell list is read when the counted delay reaches 1200 ms, on the next map update (`CreatureAI.cpp:200-208`, CREATURE_CASTING_DELAY 1200, `CreatureAI.h:146`). Only the counted delay comes off the timers (`:216`, `:286`). So a tick is 1.2 s plus one map update: 1.25-1.35 s, measured 1.31 s on w1. A timer due at tick n lands (n-1) ticks after a.
- The rows values are the C++ values (`creature_spells` 3057001: slot 2 Uppercut 22916 5/5 then 20/20, slot 3 Cleave 15284 10/10, slot 4 MS 16856 15/15). The ticks:

| Tick | Spell | Window from a |
|---|---|---|
| 5 | Uppercut | a+5.0..a+5.4 |
| 9 | Cleave | a+10.0..a+10.8 |
| 13 | MS | a+15.0..a+16.2 |
| 18 | Cleave | a+21.3..a+23.0 (w1: a+22.3) |
| 22 | Uppercut | a+26.3..a+28.4 (w1: a+27.5) |

- Cleave 15284 also hits only on his next swing, up to 2 s after its start.
- Fix, on both modes, only as wide as the ticks say:
  - Uppercut 2: a+24..a+29.
  - Cleave 1: the cast start `start 15284 by 3057` (or the hit) in a+9..a+12.
  - Cleave 2: a+19..a+23.5.
  - Uppercut 1 (a+4..a+7) and MS (a+14..a+17) keep their windows.
  - Alone now holds to a+30, so Pair starts at a+30.
- The header carries the clock as "RT".
- Note for the rows owner: README divergence 3 (and the GO review's numbers) models the tick as a flat 1.2 s. It is 1.2 s plus one map update. Whole-second initial delays cannot compensate for it portably, so the row values stay as they are.

### Defects

- Rows: none (above).
- Module: none new. CA9 (module defect 1) stays recorded.
- Cairne's guard call does happen on both modes: his summon-guard flag (`Creature.cpp:3408`) summons Bluffwatchers 3084 on the pull, and guards 24682 and 24701 reach Two at the pin. It is the core's and stays unjudged (CA12).
- Section 4's open point on Two's opener is closed by the new Pair.

### Rerun

- tb-saern on i3 and i2, about 7.5 min each, Orko.
- tb-cairne-fight on w1 and i1, alone on its world, about 3 min. Wait 250 s for the Honor Guards' respawn first.
- tb-hoofprint: no rerun.

## 7. Round 2 (r451)

Runs w1-20261111-163348 (rows) and i1-20261111-163350 (C++), cards c9e7ba4c0. tb-saern and tb-hoofprint were green on both modes. On tb-cairne-fight, Pair was red on rows and Errors was red on both modes.

### tb-cairne-fight, Pair on w1 (rows): no Charge (a card matter, not a rows defect)

- The rows match the module. Spell list 3057001 slot 1 holds 22911 with cast target 5 (`TARGET_T_HOSTILE_RANDOM_NOT_TOP`, `ScriptMgr.cpp:6068-6070`), a first delay of 20 s and a repeat of 15-25 s.
- A failed cast keeps the slot due and tries it again on the next tick of the list's clock (`CreatureAI.cpp:211-283`).
- The selector's range test (`Creature.cpp:2928-2982`, `SpellEntry.cpp:1161-1194`, SpellRange 95: 8-25 yd combat distance) passed. On w1 Two led the list (`.list threat` 16:35:55: Two 535, One 434). One stood at -1209.6 -92.7 from 16:35:58.6, 21.6 yd centre to centre, about 12 yd by combat distance.
- In the next 30 or so ticks the list cast Uppercut, Cleave and Mortal Strike in their slots, and not one 22911. So the Charge failed in its own cast check.
- The check that fails is line of sight (`Spell.cpp:5764`). It runs from Cairne's eye (z + 3.67) to One's z + 1 (`Object.cpp:1519-1546`).
  - On w1, Cairne stepped west to Two at 16:35:57.5 (`move 3057 run to -1214.1 -113.8`). From there the line to the stand point crosses the tent's west front flap near -1213.1 -109.2: a cloth surface at 166.4 against a line height of 166.5 (vmapfloor columns of map 1).
  - The same model is clear from the spawn to One at -98.7 and at -92.7. It is blocked from -1216.0 -112.3 to -92.8.
- C++ shows the same geometry:
  - Its one Charge (16:37:50.903) came while Cairne still stood at his spawn and One crossed into the 8 yd band on the walk.
  - Cairne then went back to Two at -1216.0 -112.3 (16:37:51.3). The next Charge was due from about 16:38:05.9, and none came while One stood at -92.8 until the step's end.
  - The C++ green was luck of timing. The stand point was the defect, on both modes.
- Fix:
  - One first walks to the doorway (the fight spot, -1209.64 -108.7). An Uppercut may have knocked him beside a flap.
  - He then walks straight through the doorway to the back of the tent, -1209.0 -134.5. That is 21.8 yd from the spawn and 23.3 yd from -1216.0 -112.3, so 12-14 yd by combat distance.
  - The repeat walk stays.
  - The `reached X` premise now reads from the second walk on (mark `wi`).
- How the stand was chosen: the LoS model was run for Cairne at every 0.5 yd in x -1218..-1207, y -115..-111. The new stand is clear for 202 of 207 positions and for all three seen in the runs (spawn, -1214.1 -113.8, -1216.0 -112.3). The old stand was clear for 28 of 40 on a 1 yd grid, and blocked for 12 of the 16 positions at x ≤ -1214. The walk path's columns show nothing at body height.
- CA6 (window t..we), CA7 and CA8 (on the Charge) are unchanged.

### tb-cairne-fight, Errors: `swing refused: range` on both modes

- The step started with `{ melee = true }` and the swing in the same frame, while One still stood 20 yd from Cairne. The hold's walk-in came after the refused swing (w1 16:36:37-16:36:41, i1 16:38:15-16:38:19).
- Fix: an `until` on `CheckInteractDistance('target', 3)` (9.9 yd, under his 10.7 yd melee reach) runs between the hold and the first swing, at most 12 s. The step timeout is now 75 s.
- Clean has no swing, and its `.gm on` and hop make it independent of where One stands, so it needs no change.

### Defects

- Rows: none. No rows package. The card's rows `depends` and `expect_fail` stay as they are.
- Module: none new.

### Rerun

- tb-cairne-fight on w1 and on i1, alone on its world, about 3.5 min. Wait 250 s for the Honor Guards' respawn first.
- tb-saern and tb-hoofprint: no rerun.
- Round limit: 2 of 2 is used. The rerun needs the reviewer’s or the owner’s word.
