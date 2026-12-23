# Swamp of Sorrows card review (tc/sw-sheet from cce820541), 2026-11-10

Scope: the two cards built by `test-cases/Swamp-of-Sorrows/sw_cards.py`:
- sw-galen-lost: Setup, Idle, Accept, Away, Back, Cleanup;
- sw-galen-escort: Setup, Idle, Accept, Help, Path, Credit, Leave, Strongbox, Cleanup.

Both play Orko, the level 60 Orc Warrior, alone. They were checked against:
- SHEET.md (sections 1, 5, 5.1, 8.2 and its decisions; the defaults are taken: lead Orko, GA1 an expect_fail, the way away on foot with `.go xyz` as a marked FALLBACK, the Seer 41705 as GA9's subject);
- `agent-wiki/gaps-checklist.md`;
- the module's C++ (`fork/1181dev:modules/mod-zone-swamp-of-sorrows/src/swamp_of_sorrows.cpp`) and the core's `ScriptedEscortAI.cpp`;
- `sql/base/tw_world_script_waypoint.sql` (the 22 points of 5391) and `tw_world_creature.sql` (Galen, the Lost Ones round his spawn and his path, their respawns);
- the judge in `crates/trt/src/testrun/` (card.rs: `anchor_plus`, `melee`; judge.rs: `MARK_LEAD_MS`);
- the Redridge precedent (`rr_cards.py`, `REVIEW-cards.md`) and `_common/setup_clear.py`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks (dist `trt-0.2.0-4a60a943-beb71828b2`), after the fixes:
- `sw_cards.py --check`: up to date, 2 cards (a second run writes nothing). The generator, the cards, `sw_floor.tsv` and this file are LF (0 CR).
- `lint-cards test-cases/Swamp-of-Sorrows`: 2 cards, 2 clean, 0 errors (teleport-floor: 3 points checked).
- `play --dry`: both cards resolve ("self-contained", precondition `lab=false`). Steps: lost 7, escort 10 (one written by trt each).

| card | as built | after the fixes |
|---|---|---|
| sw-galen-lost | **NO-GO** (F1: the Seer and Ongeku fight Galen before the fail, so the lost check is held and GA18 reads red on C++; F2: GA17's window could open after the respawn) | **GO** for the first runs. C++: green except Idle (GA1, a module defect). Rows: every judged step declared until the rows update lands. |
| sw-galen-escort | **NO-GO** (F3: GA9's assist was not isolated from Galen's own aggro; F5: nothing kept Galen alive through about 20 Lost Ones; F6: Leave's windows were fixed seconds after the step's start) | **GO** for the first runs, with the guesses of section 4. C++: green except Idle. Rows: every judged step declared. |

---

## 1. Findings and fixes

Old lines are in `sw_cards.py` at cce820541; new lines are in the regenerated file.

### F1 (blocker, sw-galen-lost Away, C++ mode). A fight holds the lost check past GA18's window
Old 568-629. The lost check runs only while Galen is out of combat (`esc:307-309`). The Lost One Seer 41705 stands 35.7 yd from his spawn and Ongeku 40214 58.9 yd (1.7 yd off the path's 64th yd). Either one fights him on his first 60 yd, which is before the fail. Also, the Accept's reads went through `.gm on` and back, so Orko left about 10 s after the accept and Galen reached them.

Fix:
- **The sweep.** `setup_step(sweep=True)` (new 503-541) sweeps once with `.aoedamage 50000 61` from the spawn through `SC.aoe_at`:
  - `must` asserts the Seer and Ongeku at generation time;
  - `never` keeps the Lost One Cook 38936 (71.2 yd, a 27000 s respawn) out of reach;
  - the card says `trash = "clear"` with the real reason.
- **The reads.** They come at acc+1 with GM off (`state_reads`, new 562-578; `.npc info` asks the account's level, not GM mode), so Orko leaves about 4 s after the accept.
- **The premise.** A `forbid` on ATTACK from Away's start to the fail's read makes a fight read "cannot judge", not red.
- **The disappearance.** GA18's "goes home and disappears" is now read: `gone 5391` up to GONE_HOLD s after the fail's read.

### F2 (blocker, sw-galen-lost Back). GA17's window could miss the respawn
Old 606. The window was `s4 + 287`, counted from the fail's read. That read lags the fail by up to 25 s: the fail mostly comes on the way, and the read comes after the walk away. So the 300 s respawn could fall before the window.

Fix:
- **The event clock.** The Lua stamps the fail at the client's `QUEST_LOG_UPDATE` (`trtQF`, new 360).
- **The windows.** The window opens 285 s after that event clock. Without the event it opens 262 s after the read clock. Either way it lasts 45 s (`RESPAWN_FROM`, `RESPAWN_WIN`, new 335). The read line says which clock was used (`sw f clock=event|read`).

### F3 (blocker, sw-galen-escort Accept). GA9 did not isolate the player assist
Old 637-657. Orko attacked the Seer at about acc+18. By then Galen walked within the Seer's own aggro reach (about the path's 20th yd, about 13 s), so a fight would not prove the assist.

Fix (`accept_escort_step`, new 605-629):
- Orko runs to the Seer at acc+2.8, right after the cage opens, and attacks at about acc+10, while Galen is about 28 yd away.
- A premise `forbid` on ATTACK from acc to the attack mark makes an earlier fight of Galen's "cannot judge".
- GA9 expects `attack start by 5391 on 761` (or 762, the Riftseeker of the same spawn) within 4 s.

### F4 (high, sw-galen-escort GA8). The fight line was read out of earshot
Old 654. GA8 was judged at the Seer's assist, with Galen about 28 yd off. A say carries 25 yd.

Fix: GA8 moved to Path, at the first fight of the path, with Orko following at Galen's side:
- An until (mark `fc`) sees Galen in combat at most 0.5 s after the fight starts.
- The window starts 2 s before an until's mark (`MARK_LEAD_MS`) and runs to 3 s after it.
- A premise (`sw fc=fight`, new 768) says the mark is a fight's and not the bound's.
- `anchor_plus` cannot be negative (card.rs), so anchoring on the wire's `attack start` was refused by the parser. The say can come a moment before that line anyway (Aggro runs before Galen's own swing).

### F5 (high, sw-galen-escort Path, Credit, Leave). Nothing kept Galen alive
Old 375-381 and 660-673. The `AssistUnit`/`AttackTarget` tick was the only help, and the lab's Orko is too weak to keep Galen alive through about 20 Lost Ones.

Fix:
- `trtkt()` (new 392) follows Galen and, whenever he fights and 2 s have passed since the last sweep, sends `.aoedamage 50000 40` (FALLBACK, named in the header). The sweep hits only attackable units, so never Galen (495) and never the Stonard Explorers.
- His death is a premise `forbid` in Help, Path, Credit and Leave (DEAD_WHY), so it reads "cannot judge", not red.
- The loops end at once on a failed 1393 (`trtlost`).
- `CREDIT_MAX` is 420 s (new 326).

### F6 (high, sw-galen-escort Leave). The windows were fixed offsets of the step's start
Old 700-713. The windows were hard-coded on `s6`. But the point-20 wait of 15 s counts only out of combat (`esc:248`), so any fight there moved 1856, the run and `gone` past them.

Fix:
- **The fight seconds.** `trtkt` counts Galen's fight seconds between 1855 and 1856 (`trtBF`). GA15's window is `13 .. 19 + trtBF (+5 after a fight)`, and the read prints `fight=`.
- **The anchor.** GA14 (MOVE_RUN within 5 s) and GA16 (`gone 5391` within 14 s) hang on mark `d`, the until that sees 1856.
- **Fewer fights.** One sweep at point 20 in Credit clears the Mudlurker 38896 and the Muckdweller by the leg to point 21.
- **The premise.** A `forbid` on ATTACK after `d` makes a fight on the run "cannot judge" (it would repeat 1856, GA22).

### F7 (medium, sw-galen-escort Strongbox). The fallback threshold let a click out of reach stop the run
Old 722. The `.go xyz` fallback fired only beyond 12 yd from the strongbox, but a click from more than about 5 yd stops the run.

Fix: the fallback threshold is 4 yd (new 842).

### F8 (medium, sw-galen-escort Help). GA2/GA3 are not read at acc+1
In the escort card Orko is running to the Seer at acc+1. So `.npc info` (GA2 npc flags 0, GA3 faction 495) and GA4 are read in Help, after the Seer's fight, about 15 s after the accept. The faction and flags hold until his respawn (`Creature.cpp:2215`), so the read still proves them. The lost card reads them at acc+1 as the sheet says. This is recorded as a deviation (section 2).

### F9 (low, sw-galen-lost Accept). GA5's window was clipped by the step's end
The lost card's Accept ends right after its reads, so GA5's window ran past the step's end. GA5 is now `before="ae"`, the Accept's last mark. The escort card keeps `within=6`, since its Accept is long.

### F10 (low, both cards). Header and bookkeeping
- **KNOWN.** It now says the rows worlds' lists shrink to the rows' real defects once the rows update lands, and that its dated stamp then joins depends as `rows:<stamp>` (new 490).
- **The step marks.** They are computed (`step_marks`) and asserted against the step names, not typed as `s4`/`s6`.
- **RERUN.** Both headers say what a stopped run leaves:
  - the lost card: Galen, the Seer and Ongeku are back 300 s later;
  - the escort card: a stopped run leaves Galen walking his path to its end, since with Orko offline the lost check never fails.
- **Run order.** Both headers say to run sw-galen-lost first.
- **trash.** `trash`/`trash_why` are per card: lost `clear`, escort `keep`.
- **melee.** Help's `{ melee = false }` is gone. The parser refuses one without a `melee = true` in the same step, and the hold ends at the step's end without a press anyway (b232 spec).

## 2. The builder's deviations

- **GA2/GA3 in the escort card.** They are read in Help, not at acc+1 (F8). The lost card reads them at acc+1.
- **GA8.** It is read at the first fight of the path, not at the Seer's assist (F4).
- **GA19 is not carded.** Galen's death on the way cannot be reached: players cannot hurt faction 495. It stays a sheet row with no card.
- **Strongbox fallback.** `.go xyz` to the away spot, home or the strongbox fires only when a walk did not get there (SHEET decision 3).

## 3. Checked and sound

- **Lead faction line.** Orko, Horde, with the reasons: Stonard, the Explorers at points 17-20, the assist.
- **GA6/GA7.** The cage opens within 6 s of the accept, and the shut is anchored on the opening, within 3.5 s.
- **expect_fail.** The C++ worlds (i1, i2, w2) list `["Idle"]`. The rows worlds (i3, w1) list every judged step, and the header says why and when they shrink.
- **GM.** GM mode is used only in Setup. The rest is reads (`.npc info`, `.gps`) and marked FALLBACK sweeps.
- **depends.** It names the module and trt only, until the rows package is dated.
- **Cleanup.** It runs on every ending: it abandons 1393 if it is still in the log and reads that it is gone.
- **Task ids.** There are none in the Python comments (grep).

## 4. Left open for the first runs (guesses)

**Galen and the cage:**
- whether the cage blocks Orko (`.go creature` may land him inside it);
- whether the dialog opens through the bars;
- the wire form of the cage's state change (`go~ 37118 state 1 -> 0`);
- the strongbox's lock 43.

**Timings and reach:**
- the Seer's aggro radius and how long Galen's assist takes (GA9's 4 s);
- the real time from the accept to 1855 (the bound is 420 s);
- whether the AWAY spot (-9780 -3830) is reachable on foot;
- whether `gone 5391` reaches the tap at 80-160 yd.

**Client and commands:**
- whether the client's Lua sees the monster emotes 2076/1856 (an emote to the player may arrive as a whisper);
- whether benilla fires `QUEST_LOG_UPDATE` at the fail (else the read clock and its 262 s opening apply);
- whether `.npc info` and `.gps` answer with GM mode off.

**The world:**
- whether the Ongeku spawn is present (a rare or pooled spawn; if absent, the `must` geometry still holds and nothing changes).

## 5. Running split

One file per card. Each card runs on a C++ world (i1 / i2 / w2) and on a rows world (i3 / w1), four runs in all. Per world, run them one after the other, never in parallel (there is one Galen):
1. sw-galen-lost: about 7.5 min (est 460 s, mostly the 300 s respawn);
2. sw-galen-escort: about 6-8 min (est 480 s, up to about 10 min at the bounds). Start it once the Seer is back, 300 s after the lost card's sweep.

Do not run between 02:00 and 03:00 (event 152).
