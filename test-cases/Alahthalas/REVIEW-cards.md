# Alah'thalas card review (tc/at-review from fe2e86630, cards of fbf449465), 2026-11-15

Scope: the two cards built by `test-cases/Alahthalas/at_cards.py`:
- at-sacred-water: Setup, Accept, Bowl, Event, Turn-in;
- at-felstone: Setup, Wave 1, Wave 2, Helpers, Death.

Both play One, the level 60 Human Paladin, alone. They were checked against:
- SHEET.md (all sections: the rows W, SV, FS, RW and X, D1-D12, the plan 5.1, the open checks 6, the lab notes 7.1-7.10, the defects 8.2 items 1-14, R1, DECISIONS 1-9);
- the module's C++ (`fork/1181dev:modules/mod-zone-alahthalas/src/alahthalas.cpp`), its README and loader, and the core it calls: `Commands.cpp` (`.quest status`, `.npc aiinfo`, `.god`), `RewardPlayerAndGroupAtEvent`, `FindNearestCreature`, the temp summon kinds;
- the judge and the runner in `crates/trt/src/testrun/`:
  - judge.rs: `MARK_LEAD_MS` (until marks only, offset 0), `aggregate` (a broken premise over everything), `lab_unmet` (the chat after mark `ai` to its step's end);
  - card.rs: `click` (out of reach, not streamed or nothing to do stops the run), `until`, `melee`, `walk_to`, `min = 0` only with a `max`;
  - wire.rs: the `seen`, `gone`, `move`, `start`, `spell`, `attack start` line forms;
- the models: `Westfall/wf_cards.py` with its REVIEW-cards.md, `Searing-Gorge/sg_cards.py` (waves, a FALLBACK), `Stranglethorn-Vale/REVIEW-cards.md` (F7, the `lab` proof), and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `at_cards.py`, then `at_cards.py --check`: up to date, 2 cards. The generator, the cards and this file have 0 CR.
- `lint-cards test-cases/Alahthalas`: 2 cards, 2 clean, 0 errors (teleport-floor: 2 points checked).
- `play --dry` (dist `trt-0.2.1-787508e4-b15a05c378`): both resolve ("self-contained", precondition `lab=false`), 6 steps each (5 the card's own, 1 written by the runner).

| card | as built | after the fixes |
|---|---|---|
| at-sacred-water | **NO-GO**. F2: a failed accept passed green (the FALLBACK `.quest add` ran before the judged read). F3: the card judged today's 60 s controller, not the fixed 110 s one, and never judged the stacking. | **GO** for the first runs, with the lab points of section 4. C++: green once the module fix of DECISIONS 5 lands; until then the stacking read (SV2 at about s+97) is red, an open fix, not accepted. Rows: Event declared; Turn-in cannot-judge by its premise. |
| at-felstone | **NO-GO**. F1: FS1 read `ts opt0 n=1` against a Lua line that says `at opt0 n=1`, so Wave 1 was red on every C++ run. F5: One swung at Dra'lox in the Wave 2 hold, which could start his health window before the Helpers step reads it. | **GO** for the first runs, with the lab points of section 4. C++: green once the module fix of DECISIONS 7 lands (FS6 can be red on a health jump until then, an open fix). Rows: Wave 1 declared; Wave 2, Helpers and Death cannot-judge by their premises, and the run now ends within the card's time (F13). |

---

## 1. Findings and fixes

### F1 (blocker, at-felstone Wave 1, C++ mode). FS1 read a line that never comes
The FS1 clause expected `ts opt0 n=1`, but `trtopt` returns `at opt0 n=1 [...]`. The bowl card had the same three typos and fixed them after the fact with a loop over its checks; the Felstone card had no such loop. So FS1 was red on every C++ run.
**Fix:** the four clauses are written `at opt...` where they stand. The loop and the dead `... if False else ...` branches (three of them) are gone. The bowl card's output did not change from this clean-up.

### F2 (major, at-sacred-water Accept, SV22). A failed accept passed green
The FALLBACK `.quest add 40382` was sent before the judged `.quest status` read. So the read said "[INCOMPLETE]" whether the accept worked or not. The clause that would have caught it had been dropped (`chk[:1]`).
**Fix:** the judged read (`qa`) comes right after the Accept press, before any FALLBACK. Then the FALLBACK `.quest add` runs (recorded), so the later steps can still run when the accept fails.

### F3 (major, at-sacred-water Event, DECISIONS 5). The card judged the unfixed 60 s controller
As built, the card judged `gone 10` in s+59 .. s+63, and the card said the fix "moves this window and nothing else". The fixed behaviour is that no second event can start between s+60 and the credit. Nothing judged that.
**Fix:**
- One walks back to his spot and right-clicks the bowl at about s+97. The waves are over by then and the credit (103 s) is not yet made.
- The read `at stk=in at optk n=0` judges that no option is offered. The read is stamped `late` after s+102, so a late read cannot pass for the wrong reason.
- The frame is closed and nothing is selected.
- `gone 10` is recorded at s+109 .. s+113.5.
- SV3's click moves to s+114, after both the credit and the controller.

The prose says that today's C++ offers a second event at s+97, so the Event step goes green on the C++ worlds only after the module fix lands. That fix is open, not accepted.

### F4 (major, at-felstone Helpers, DECISIONS 7). FS6 had a premise that only the unfixed module needs
The premise `at jump=no` made FS6 cannot-judge after a health read that jumped from at least 75 % to at most 50 %. That is today's `al:460` window. The fixed module ("below 75 %" once) brings the helpers after such a jump as well.
**Fix:** the premise is gone. The jump and the health reads are recorded (FS11). FS6 is judged on every run. The prose says that today's C++ can be red on a jump until the fix lands.

### F5 (major, at-felstone Wave 2). One swung at Dra'lox before the Helpers step
After the fourth death, `{ melee = false }` was followed by an `until` running `trtfa({Dra'lox})` for 4.5 s. Once Dra'lox had stood within 9.9 yd for three ticks, `trtfa` calls `AttackTarget()`. That auto-attack keeps going through the pick and the `.npc aiinfo` read into the Helpers step. So his health could drop below 75 % before h80 was set, and the helpers would come outside FS6's window. Also, a swing started with no facing in a fight step logs "swing refused: facing".
**Fix:** a plain clock hold (`hold_until("trtK2", 4.5)`) with no swing.

### F6 (major, at-felstone Death, DECISIONS 7). FS9's windows did not fit the fixed reset
With the fix, the event resets when no player with the quest is near. The horn's loot completes 40377, so the reset (Dra'lox gone, the helpers' line, their despawn 5 s later) may come at the loot, a few seconds after the death, rather than at the corpse's 9 s.
**Fix:** `gone 60425` in d+1 .. d+12, the helper line in d+1 .. d+12.5, three `gone 60429` in d+6 .. d+18.5. The timed wave summons change no window: the FALLBACK blow after 40 s of a wave's fight keeps every death ahead of any timer. The prose says all of this.

### F7 (minor, at-sacred-water Event, SV5). A line the client may never get
`seen 10` and `gone 10` are about the invisible controller, and whether they reach benilla is SHEET 7.9. Both were judged with `min = 1`.
**Fix:** both are recorded (`min = 0, max = 9`; the lint refuses a bare `min = 0`). The lock the controller makes is judged by SV2 (the clicks at s+8 and s+97).

### F8 (minor, at-sacred-water SV7, SV8, SV10, SV12). Vestia's wire forms were guesses
- SV7 matched `move 60666 walk to -4505.` or `run to -4505.`. It now matches `move 60666 walk to ` with `any` of `?walk`, `run` and `?run`. The end point is recorded in the line, not matched.
- SV8, SV10 and SV12 match ` 23017 by 60666 ` / ` 1449 by 60666 `, so a `start` line and a `spell` line both count.

### F9 (minor, at-felstone Wave 1). The melee came before the second click
`{ melee = true }` and a `trtfa` hold came before FS3's click at f+3. The melee's 8 yd legs could take One out of reach, and an out-of-range click stops the run. The hold also swung at guardians that were still running in.
**Fix:**
- f .. f+3 is a plain clock hold.
- The melee starts after the FS3 reads.
- It is let go before the `g1` probe, which selects One himself. Wave 2 is fought in the next step.

### F10 (minor, at-felstone FS4, FS5). The wave windows opened one death early
FS4's windows hung on k1p, the poll of the first death. That window took in the whole fight with the second guardian, so a wave-1 unit that left and re-entered the client's view while One chased it could count as a wave-2 unit (`per_unit`).
**Fix:** they hang on k1, the until mark of the second death (read 2 s early). FS5's windows hang on k2 in the same way.

### F11 (minor, both Setups / Bowl). The empty-place premises opened after the hop
The forbids "nothing of an earlier event stands here" opened at `bg` / `gm2`, after the hop. An earlier run's Vestia, ogres, guardians or Dra'lox are streamed at the hop itself, and none of them are GM-only.
**Fix:** both forbids open at the step's own start mark (s2 / s0).

### F12 (minor, at-sacred-water). The `lab = false` proof
The builder picked the first Furious Ogre at s+17 and said `.npc aiinfo`, record-only. It was harmless, but it cost the fight's first seconds, and it contradicted the prose ("no creature of the module to read").
**Fix:** `mark("ai")` in the Setup with no command, the form of the Crescent Grove, Deadmines, Frostmane and Stranglethorn Vale cards. No knob boss stands in Feralas. One takes up the melee at s+15.

### F13 (risk, at-felstone on rows). The run could outlast the card's timeout
On rows every wait ran out: about 150 + 140 + 155 + 185 s plus the Setup and the login, against `timeout = 780`.
**Fix:** the FS1 read sets the live flag `trtLive` when the stone offers its option. Every later wave, health and death wait returns at once without it. Their premises then fail (cannot judge), and the run ends early.

### F14 (minor, at-sacred-water Event). The end of the fight and the walk back
- The fight loop ends at s+89, and its FALLBACK `.aoedamage` (count recorded) is at s+86 instead of s+95.
- One then lets the melee go and walks back to his spot, so the s+97 and s+114 clicks are in reach and he is within 30 yd of Vestia for SV13.
- SV14's "[INCOMPLETE]" is read in its own `qi` window at about s+95 instead of s+96 .. s+99.

---

## 2. The builder's points

- **Premises read inside each step:**
  - Event: `qp`, "[INCOMPLETE]" before the click.
  - Turn-in: `qp2`, "[COMPLETE]" after the hop.
  - Wave 2: `pw`, the two "Felstone Guardian dies." of Wave 1 in the Lua record. `trtDie` is not reset in Wave 2.
  - Helpers and Death: `pd` / `pd2`, a living Dra'lox picked by name.

  Each reads the right fact at the right time. `.quest status` is "Quest ID: %u - [%s] - Rewarded: %s", and SELF comes before each read. Accepted.
- **The Dra'lox `.npc aiinfo`, not waited for:** accepted. A missing reply fails the `AIName: ` premise (cannot judge, never red: `aggregate`). The read is also W2's world proof, so it stays. Its mark `ai` is a valid `lab = false` proof: the judge reads the chat from the mark to the step's end for a knob line, and no knob boss stands there.
- **The ogre's record-only `.npc aiinfo` at s+17:** harmless, but replaced (F12).
- **`trash = "n/a"`:** accepted. The hostiles near both spots are out of pull (66-81 yd at the bowl; the stags are neutral).
- **The say-lines by a stem, recorded whole:** accepted. Vestia's wire forms are made tolerant (F8).
- **"Event in progress!" and `seen 10`:** FS3's reads have no clause, so they are recorded only. `seen 10` and `gone 10` are recorded now (F7).
- **FS6's jump premise:** removed for DECISIONS 7 (F4). One deals only white swings with `.god on`, which changes no damage, and no GM damage is done inside the window. So a jump is unlikely, and with the fixed module it no longer matters.

---

## 3. Checked and sound

- **Every M row is judged, in its window, on the right mode:**
  - at-sacred-water: SV1-SV3, SV5 (recorded, F7), SV6-SV14, SV22.
  - at-felstone: W2, FS1, FS2, FS4-FS9.
  - Recorded: SV15, SV23, FS3, FS11.
  - expect_fail only on i3 / w1 (Event; Wave 1). On rows (R1) the bowl and the stone do nothing. Every later rows step fails a premise:
    - Turn-in: "[COMPLETE]";
    - Wave 2: `pdie`;
    - Helpers and Death: `pdra`.

    No `rows:` depends yet.
- **The merged steps:** every SHEET row keeps its own window inside the step.
  - The bowl's Use .. End: on c, s, s+N and the read marks.
  - Use with Wave 1: on f, k1 and g1.
  - Dra'lox in Wave 2: on k2.
  - Death, Loot and End: on d and d+N.

  Each start mark and end mark is set in that step. Each read's closing mark comes 1-2 s after its command, so a later read falls outside.
- **The chat forbids:** the Bowl and Setup premises and FS5's "Get away" each have a `.gps` reply inside the window (the gps_probe form). No `wait_for` waits on a line one mode may lack: the reads are plain waits.
- **The fights:**
  - `{ melee = true }` comes before every long fight wait, and `.god on` stays on.
  - A swing starts only after three ticks within 9.9 yd.
  - Deaths are counted by "X dies." lines only, the FALLBACK's included.
  - Each FALLBACK `.aoedamage` has a recorded count.
  - No foe is out of reach for 24 s: the ogres and the guardians go for One, and Dra'lox reaches him in the Wave 2 hold.
- **The gossip lists:** they give two values per quest (`trtaccept`, `trtturnin` step by 2), and `trtopt` divides `GetGossipOptions()` by 2.
- **The Lead faction:** One (Alliance) in both cards. 40382 and 40377 are races 589.
- **The Setup:** the shortest legal way in (one hop, god mode, `.quest add 40377` for a quest with no giver: DECISIONS 2). The judged part is a player's, with GM off and the 2 s visibility wait.
- **Open differences:** D3, D5 and D6 are called open. The fixes of DECISIONS 4, 5 and 7 are named as open fixes in the prose, never as accepted.
- **DECISIONS 4** (the group credit inside the reward distance) changes nothing for One alone: the group form credits a lone player at any distance. SV16 stays U, and there is no group card (DECISIONS 9).

---

## 4. Left open for the first runs

1. **The fixes of DECISIONS 5 and 7 are not in the module yet.** Until they land, expect the bowl's `stk` read to be red, and FS6 to be red on a health jump. Read the `jr` record (the health reads) before calling an FS6 red.
2. **The wire forms, unverified:**
   - Vestia's move word and her cast lines (SV7, SV8, SV10, SV12);
   - whether `seen 10` / `gone 10` come at all (SHEET 7.9).
3. **The texts, unverified:** benilla's monster-say stems and their speakers. The first helper's line (FS6) is said at its summon point, about 35 yd from One, inside the 40 yd say range. Also unverified: "Event in progress!" (7.6) and the quest frames' titles.
4. **The clicks' reach:** after the walk back at s+89 (the s+97 and s+114 clicks), and the stone's second click at f+3. Watch for a run stopped "out of range".
5. **On rows:**
   - The Death step's corpse click finds no Dra'lox and stops the run, after its premise read: cannot judge.
   - Check that the bowl's and the stone's clicks on rows give a client verdict that does not stop the run.
6. **The fixed Felstone's wave timer:** if it is shorter than about 45 s, a wave could despawn alive before the FALLBACK. Its deaths would never come.
7. **SV14's timing:** check that the walk back leaves the `qi` read before s+102 and the `stk` read stamped `in`.
