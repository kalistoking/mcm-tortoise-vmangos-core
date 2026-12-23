# Westfall card review (tc/wf-cards from 9ae8dbc2c), 2026-11-14

Scope: the two cards built by `test-cases/Westfall/wf_cards.py`:
- wf-tome-lost: Setup, Accept, Away, Back;
- wf-tome: Setup, Accept, Run, Waves, Back, End, Turn-in, Next as built. After the fixes it is Setup, Accept, Run, Escort, Turn-in, Next (F2).

Both play One, the level 60 Human Paladin, alone. They were checked against:
- SHEET.md (all sections: the mechanic rows W, DA, WV, Q and H, the plan 5.1, DECISIONS 1-8, the open checks and the lab points 7.1-7.10);
- the module's C++ (`fork/1181dev:modules/mod-zone-westfall/src/westfall.cpp`), its README, and the core's `ScriptedEscortAI.cpp`, `TemporarySummon.cpp` and `Creature.cpp` (`ForcedDespawn`, `Respawn`);
- the fork's SQL by `git show` and the base dumps:
  - `script_waypoint` 6182 (the 19 points with their waits);
  - the `creature_movement` loop of guid 66979;
  - every hostile `creature` row round the farm, the away spot and the raiders' hill, with their paths;
- the judge and the runner in `crates/trt/src/testrun/`:
  - judge.rs: `MARK_LEAD_MS`, `anchored`, `owner_span`;
  - card.rs: `click`, `until`, `melee`;
  - timeline.rs: a click's OutOfRange verdict stops the run;
- benilla's client code:
  - `target/cursor_mode.rs`: `SERVICE_RANGE_SQ` = 30.864, so the service cursor needs 5.56 yd;
  - `target/host_click.rs`;
  - `player/follow.rs`: follow arrives at 3 yd and resumes at 4.5 yd;
- the Loch Modan, Undercity, Thunder Bluff and Teldrassil reviews and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `wf_cards.py`, then `wf_cards.py --check`: up to date, 2 cards. The generator was CRLF at 9ae8dbc2c and is LF now. The generator, the cards and this file have 0 CR.
- `lint-cards test-cases/Westfall`: 2 cards, 2 clean, 0 errors (teleport-floor: 2 points checked).
- `play --dry` (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`): both resolve ("self-contained", precondition `lab=false`). Steps: wf-tome 7, wf-tome-lost 5, one written by the runner in each.

| card | as built | after the fixes |
|---|---|---|
| wf-tome-lost | **GO**, with minor findings (F7-F9) and F6's click risk | **GO** for the first runs. C++: every judged step green. Rows: Accept declared; Away and Back cannot-judge by their premise. |
| wf-tome | **NO-GO**. F1: Accept outlasts point 4's stand, so Run misses DA4 on C++. F2: the escort ends inside the Waves step, so End's premise and its mark h fail on C++. | **GO** for the first runs, with the lab points of section 4. C++: every judged step green. Rows: Accept and Run declared; Escort, Turn-in and Next cannot-judge by their premises. |

---

## 1. Findings and fixes

### F1 (blocker, wf-tome Accept and Run, C++ mode). Accept outlasted point 4's stand

The Accept step ran these reads after the accept:
- a hold to acc + 1;
- `.npc info`;
- `.npc aiinfo`;
- a hold to acc + 4;
- three Lua reads, each with a 1 s margin;
- a `.quest status` read.

So it ended at about acc + 10.6 s. Daphne starts 2.5 s after the accept and runs points 1-4. Her 5 s stand at point 4 falls inside acc + 6.1 .. 11.1 s. Run needs two `.gps` replies a second apart inside that stand, but it started as the stand ended. DA4 would read `wf p4=none` on C++. Waves, Back, End, Turn-in and Next would then lose their premise.

**Fix:** a lean Accept that ends at about acc + 4.
- The hold to acc + 1 and `.npc info` (DA2, DA3) stay.
- Then a hold to acc + 3, so 2360's window acc - 1 .. + 3 has passed.
- Then one Lua read. Its single line carries the accept, the 2360 record with its speaker, and the quest log.
- The AI record at acc + 1 is dropped. It was not judged.
- The server's `[INCOMPLETE]` read moved into the Escort step, after w1. The first wave needs about 38 s to walk 96 yd down, so the read fits there.
- In wf-tome-lost the read is gone. Its `[FAILED]` read covers the server side.

### F2 (blocker, wf-tome Waves, Back and End, C++ mode). The escort ended inside the Waves step

Waves held One to k3 + 36 s, for WV6's corpses. But Daphne walks on after the last fight:
1. the rest of point 9's 10 s wait;
2. 3090 at point 11;
3. 37 yd at her walk (`SetRun(false)` at point 10);
4. 5 s at point 13;
5. point 17.

So the end comes about k3 + 12 .. 33 s. That is inside the hold. Back then waited up to 300 s for a 3090 already heard. End then failed its own premise "1651 still open at the step's start", so the mark h and DA13-DA15 could not be judged. The judge also clips a window at its own step's end (`owner_span`). So the corpses (death + 30 s) and the end cannot be split across steps.

**Fix:** Waves, Back and End are one step, **Escort**:
1. Walk to point 7.
2. w1 is the first raider selected.
3. The `[INCOMPLETE]` read.
4. A raider is picked and `{ melee = true }` is set.
5. The fight loop. It now ends at the twelfth death, at the escort's end (`trtdone()`, the first quest-log read of 1651 complete, for a raider gone alive), or 150 s after the first raider. Before it was 110 s, and three waves with combat-paused waits can outlast that.
6. `{ melee = false }`.
7. The follow until 3090 or the end.
8. The 3090 read.
9. The DA12 shot.
10. The follow until 1651 is complete (mark h).
11. The reads: DA14's place first, then DA15, DA13's quest log and `.quest status`, and the WV8 record.
12. A hold to max(h + 5, last death + 34). Then the WV6 window closes (wh).

`trtwatch` now stamps the last raider death (`trtRL`). The Turn-in premise still reads the hq record.

### F3 (major, wf-tome WV2-WV4). The wave anchors after w1 + 14 could land on the wrong wave

w1 is the until's tick that selects the first raider. It can come up to about 1.5 s after the first `seen`, because of the name cache and the 0.5 s tick. The second wave is sent no earlier than 15 s after the first, at point 7's 15 s wait. An anchor search from w1 + 14 can then start after the second wave's sightings, which come in one frame, and anchor on the third wave.

**Fix:** the anchors search from w1 + 5. DA9's forbid keeps w1 + 3 .. 13 free of sightings. So the first `seen 6180` after w1 + 5 is the second wave's, and the third wave sits at that + 14.

### F4 (major, wf-tome DA11). 3090's window

The window was acc + 20 .. 300 s, too loose to say anything about the waits. The SHEET's k3 .. k3 + 40 cannot hold, because she walks on in a fight (`MovementInform` runs in combat; only the waits pause). So 3090 may come before the last death.

**Fix:** 38 .. 300 s after the first raider (trtW1). The waits at points 7, 8 and 9 are 40 s out of combat, and trtW1 is up to 1.5 s late.

DA13 is now 15 .. 150 s from 3090. The point 11 → 17 walk is about 21 s. A fight still running pauses point 13's wait.

### F5 (minor, wf-tome Run → WV1). The step's end before point 7

WV1 counts three sightings within 13 s of the next step's start. The first wave is sent about 1.7 s after the stand ends. Run held to p4 + 2 after a read with a 2 s margin, so a late p4 could push s3 past the first sightings.

**Fix:** the redundant hold is gone. The shot follows the 1 s read, so Escort starts about p4 + 1 s, at most stand + 4 s.

### F6 (risk, every click on Daphne). The click's reach

The clicks came when `CheckInteractDistance(3)` held, which means within 9.9 yd. But benilla's quest-giver cursor grays beyond 5.56 yd, and a grayed click stops the run ("out of range").

**Fix:** `near_click`. One follows her (FollowUnit) until he has been within 9.9 yd for five ticks in a row (2 s). Follow closes to 3 yd behind a walking unit and resumes at 4.5 yd, so he is within the service range when he clicks. This applies to the Accept, Turn-in and Next clicks.

### F7 (minor, wf-tome-lost Away). The lost check's wait

The fail was waited for only 25 s after the arrival away. If the first wave's raiders reach her first, the check waits for their fight.

**Fix:** the wait is up to 90 s, and the step timeout is 200 s. On timing alone, the fail comes long before the raiders arrive:
- One leaves at acc + 4.5 and runs 7 yd/s, and passes 100 yd from her at about acc + 21.
- So the fail comes at about acc + 26.
- The first wave is sent at point 7, about acc + 13, and walks 96 yd at 2.55 yd/s, so it reaches her at about acc + 50.

The raiders come from the hill south-east of the farm (y 1612-1623) and One runs north (y 1425), so their paths do not cross.

### F8 (minor, wf-tome-lost Away). Two chat forbids that could not fall

3090 and 2358 were forbidden while One is away. He is beyond any say's range there, and 2358 needs the waves. **Fix:** both forbids and their `.gps` probe are removed. The header says why.

### F9 (minor, wf-tome-lost Back). A comment against its action

The follow's comment said "at most 60 s", but the until runs up to 120 ticks of 1 s. **Fix:** the comment now says 120 s.

### F10 (minor, wf-tome DA14). Her place at h + 3.5 s

The builder read 5 yd at h + 3.5 s. Her loop starts at once after `Respawn()` (the movement row's delay is 0), at 2.4 yd/s. By h + 3.5 s she can be 7-8 yd from her spawn, and h itself is up to a second late. **Fix:** the place is the first read after the end, before every other read. It must be within 9.5 yd of her spawn, at most 4.5 s after h. That is about 4.4 s of her loop. Point 17, where a missed blink leaves her, is 11 yd off.

### F11 (minor, wf-tome). Daphne-alive window

`ForcedDespawn` sets her health to 0 "for GM view" at point 17. **Fix:** the escort premise "no `hp- 6182 0/`" now runs from the step's start to the DA12 shot, 8 s after 3090 and before point 17. The end itself is proven by 1651 being complete.

---

## 2. The builder's points

1. **The away spot (-11482, 1425, z 84.6) uphill, with a `.go xyz` fallback.** Accepted.
   - It is 132 yd (2D) from her spawn and 107-116 yd (3D) from her path, over the lost check's 100 yd.
   - The floor row (84.84 over 84.5891) is lint-clean.
   - No hostile spawn or path stands within 170 yd of it or of MID.
   - Reachable on foot is a lab point. The fallback covers a blocked leg.
2. **The 3090 window acc + 20 .. 300 s.** Changed to 38 .. 300 s from the first raider (F4).
3. **WV6 inside Waves.** Accepted in principle, because a window cannot cross a step. The step now runs to the escort's end (F2), and the hold is max(h + 5, last death + 34).
4. **Waves 2-3 anchored on `seen 6180` at w1 + 14 / w1 + 28.** The wire anchor is right, but the start moved to w1 + 5 (F3).
5. **DA14 5 yd at h + 3.5 s.** Changed to 9.5 yd on the first read, at most 4.5 s after h (F10).
6. **wf-tome-lost before wf-tome on one world.** Accepted.
   - The order is stated in the shared header of both cards ("wf-tome-lost first ..., then wf-tome") and in each card's RERUN line.
   - wf-tome-lost leaves 1651 failed and abandoned, and her home with npc flags 2.
7. **The raiders' gait defect (`pacifiedTimer`, SHEET D14, item 1).** Accepted, and it is in prose only. The wf-tome header now names it.
   - No step depends on the raiders standing still. The fight loop picks any living raider within 28 yd.
   - The wave clauses count sightings and attack starts, not places.
   - The windows are the sheet's, widened for the walk (about 38 s down the hill).

---

## 3. Checked and sound

- **Coverage.**
  - wf-tome judges W2, DA1-DA4, DA7 (eyes), DA9, DA11, DA12 (eyes), DA13-DA15, DA18, WV1-WV4, WV6, WV8, Q3 and H1.
  - wf-tome-lost judges W2, DA1-DA3, DA20 and WV10.
  - Each clause sits in its own step and window.
  - The rows not covered are named in each header.
  - expect_fail is set only on i3 and w1: Accept in both cards, and Run in wf-tome. It is never set on a C++ world.
  - Module defects are in prose only. There are no `rows:` depends.
- **Windows, by hand.**
  - Every window's start and end marks are set in its own step. The exceptions are premises that read an earlier step's record (`f1`, `p4r`, `hq`, `ts`), as the judge allows.
  - Each Lua read closes 1 s after its line. The next read's line falls after the closing mark.
  - The `until` marks (`acc`, `p4`, `w1`, `k3`, `p11`, `h`, `f`) get the 2 s lead only with offset 0. DA14's h - 2 .. h + 4 covers an h up to a second late.
  - The wire forbids (no raider in Setup, DA9's two gaps, Daphne alive, WV10) read a busy wire log. WV10 and Setup also keep their `.gps` probe.
  - No chat forbid remains without a chat line in its window.
- **wait_for.** The cards wait only for GM replies both modes give: `npcFlags: `, `AIName: ` and `X: `. They wait for no module line.
- **GM and god.**
  - `.god on` is said once in Setup and never undone.
  - `.gm off` and `.gm visible on` are followed by 2 s and more before the first read of a spawn.
  - The Lua record is re-armed at the accept, and each clock is cleared at its step's start.
- **Melee.** The one fight, Escort's raiders, has `{ melee = true }` before its long until and `{ melee = false }` after it. The `AttackTarget` toggle is guarded by `UnitAffectingCombat`.
- **Reads.**
  - Quest state is read both ways: `.quest status` for the server (INCOMPLETE, FAILED, COMPLETE / Rewarded: No and Yes, 1652 INCOMPLETE), and the quest log for what the client shows.
  - The gossip lists step by 2.
  - benilla's say texts, dialog titles and death lines are records or unverified clauses, named as such.
- **Spots, in 3D, against hostiles** (level 60 aggro is about 21-23 yd):
  - every hostile spawn is 117 yd or more from points 4 and 7 and from home;
  - every hostile spawn is 174 yd or more from MID and the away spot;
  - the Murk-Eye paths (391, guid 86491) pass nowhere near;
  - no update spawns a hostile in the box.
  - The only hostiles met are the summoned raiders, which are the subject.
  - Defias are hostile to the Alliance lead, and every NPC on the path is either Daphne (faction 231) or a raider.
- **Lead faction and Setup.**
  - Both cards' headers say "Lead faction: One (Alliance)". The quests are Paladin and Alliance only, Daphne is an Alliance NPC, and Westfall is a Human zone.
  - Setup is the shortest legal way: one `.go creature` hop (no game_tele names the farm), god mode, the premises and the AI read.
  - The judged part is a player's: the dialogs, the follow, the fights, the run away, the walk back and the turn-ins.

---

## 4. Left open for the first runs

1. **The click.** Check that `near_click` (2 s of follow inside 9.9 yd) always clicks inside 5.56 yd. Watch for a run stopped "out of range".
2. **benilla's texts, unverified:**
   - the monster-say patterns (2360, 5269, 2369, 2358, 3090);
   - CHAT_MSG_COMBAT_HOSTILE_DEATH for the raiders;
   - the quest frames' titles;
   - DA18's Shoot line form (SHEET 7.6).
3. **The raiders' gait** (item 1): read the `move 6180 walk` lines and the `ws` record. A raider that vanishes alive stays in her list, so its wave's 5269 never comes. If WV8 is red with `deaths` under 12, that is the cause, not a missing say.
4. **DA14's 9.5 yd / 4.5 s.** Read the `wf dg` distance and time. Also check that `gone 6182` and `seen 6182` arrive as two lines from one blink.
5. **The fight's reach.** `{ melee = true }` walks One toward the first raider, up to about 90 yd up the hill (at most 92 yd 3D from her). That is under the lost check's 100 yd, which also runs only out of combat. Check the AttackTarget guard's gaps after kills in the swing lines.
6. **The away spot on foot.** Check whether the two legs reach it, or whether the fallback went (`wf away=walked`), and that the fail comes before the raiders reach her (expected at about acc + 26, raiders at about acc + 50).
7. **DA7 and DA12 by eyes.** The wire's `items 6182` line may read the rifle display (20728) and could replace the eyes later.

---

## 5. Running split

The two cards share Daphne, so on one world they run one after the other: wf-tome-lost first, then wf-tome. Across worlds they run in parallel. About 2.5 min and 6 min.

## Round 2

Round 1: Accept could not be judged on all four runs (both cards, both modes): Daphne's dialog never opened.

- **Cause, a card defect.** The lead was One, a Warrior. Both quests are Paladin only (RequiredClasses 2), so Daphne has no quest for him and her quest status is none. The client gives her no Speak cursor, and a click on her has no service. Her flags, the distance, the pick and her start state were sound.
- **Fix.** The lead is Pali, the Human Paladin. The prose, the helpers and both card.toml files follow. The steps and the windows are unchanged.
- **Rerun.** Both cards, both modes, with Pali. On one world, wf-tome-lost first, then wf-tome.

## Review of the graveyard and Leprithus cards (2026-11-23)

Cards: wf-moonbrook-dawn, wf-moonbrook-dusk, wf-leprithus, against SHEET 10 (10.3, 10.7, 10.8) and the gaps checklist.
Core read: fork/1181dev 9f351f570. All three pass after the fixes below; wf-tome, wf-tome-group and wf-tome-lost are byte-identical.

### What changed

1. **W6 is judged now, on every world.** `.event <id>` on 9f351f570 prints `Driven by: <owner>; hardcoded <n>[; schedule <c>/<h>]`
   (`Commands.cpp:13010-13015`; an empty owner prints `window/schedule`, the core's own list `<core>`, `GameEventMgr.cpp:44`).
   A module owner forces `hardcoded 1` (`GameEventMgr.cpp:236`) and a hardcoded event skips the schedule (`:872`). So the one
   claim every world shares, wherever the scheduler lives, is "exactly one driver": an owner with `hardcoded 1`, or
   `window/schedule; hardcoded 0` with a schedule row. A Lua frame keeps the line and prints `wf w6 <id>=one driver` or `=bad`
   (with the line). A second clause wants the line exactly once. The per-mode text (owner on C++, schedule on rows) stays in the
   chat as a record. The card does not know the world's mode, so it cannot judge that part.
2. **The clock is the server's, to the second.** `.server info` is a player command. It prints
   `Server Time: <day>, dd.mm.yyyy hh:mm:ss` from `localtime(sWorld.GetGameTime())` (`Commands.cpp:6515-6518`). The card syncs in
   the Setup and again before each pass, and keeps the offset to `GetTime()`. The windows are now the SHEET's: 09:59:55-10:02:10,
   20:59:55-21:02:10, 21:59:55-22:02:10, with the empty hour to 21:58:00. The old "the client's minute may lag" deviations are
   gone. SC2's anchor is the server's hh:00:00 as the client's time (`t=` in the record).
3. **The spawns are read by guid, not by x bands.** The old `without = [" at -10988.", ...]` filters did not work as intended.
   `without` bars a line when another line has the same timestamp and caster (judge.rs), so here a line could only bar itself.
   On the wire a creature spawn's guid is `0xf130` + entry + db guid (six hex digits each), so the five spawns of 9.1 are named
   one by one: one clause per set, `per_caster` with `any` over the guids, min = the count. For `gone` the text is the whole line,
   `gone 846 [0x…]`. The 846 count is capped at 5 at the graveyard: the entry's other two spawns stand at Leprithus' spot. 1109
   has no cap, because 89807 stands 98 yd out (6.11).
4. **Arrival proof.** Every hop is followed by `{ wait_streamed = true, within = 60 }`. LP4's two forbids and MB2's forbid now
   start from a proven arrival.
5. **Leprithus' `.respawn`.** The old Hop step targeted One (`TargetUnit('player')` for `.modify hp`) before `trtlp()` sent
   `.respawn`. If his corpse had despawned, the server selection was still One, so `.respawn` refused with "select a creature"
   (`Commands.cpp:4985-4991`). Now `.respawn` goes first, while nothing is selected, so every dead creature in sight comes back
   (`:4999-5001`, visibility range, not 15 yd). Then a premise checks Leprithus is alive, and only then come self-target and
   `.modify hp 500000`. LP8 records his corpse at the arrival (`seen 572 hp 0/`). LP3 reads the guids of Leprithus 28458 and the
   Ghouls 1246384 / 1246385. "Within 3 s of the hop" is read as the arrival: hop to 13 s after `wait_streamed` (a load takes about
   8 s). The not-02:00 gate is now 01:55-03:00, so the 4 min card cannot run into event 152's errors.
6. **SHEET 10.8 corrected:** `.event info <id>` is refused (`Chat.cpp:210`: the info form is the empty subcommand, `.event <id>`).
   W6 is judged as above, and the clock is the server's.

### The seven doubts

- `.event info N` / `Driven by:` — see 1 and 6. The god-off premise `Mode GOD : [OFF]` is the form 53 cards use.
- Clock gates and long waits: there is no sanctioned lab time shift. The only lab overlay is a DB overlay; nothing moves
  `localtime`. The cards keep their gates and state their run windows. None of them shifts a world's clock.
- Leprithus: `.modify hp 500000` with One selected is the common pattern. One number sets both health and max.
  Wither Touch is spell list 5720, initial 12-20 s and then every 12-20 s, so the 25 s hold sees at least one cast.
- `depends` lists no `rows:<stamp>`. That is fine while rows and C++ share the clauses. Add the stamp of 150/151's schedule rows
  once they ship, so a rows rerun goes stale with them.

### Checklist notes

- Q1: every positive clause can fall. Examples: a guid missing, a sixth 846, a second `Driven by:` line or none, a bad driver.
  The forbids sit after a proven arrival.
- Q4: the world's mode is not proven by these cards, by design (one card for both modes). The `Driven by:` line in the chat
  names the driver the run saw.
- Q6: the windows are in server seconds from `.server info`. The pass anchors are the boundary itself, not a hand count.
- Q9: `forbid_err` covers the Setup. The 02:00-03:00 event 152 noise is kept out by the gates.
- Q11: the Setup is GM on, helpers, god, the sync, two reads and the gate. Nothing beyond the subject.
- Q12: Pali (Alliance) watches the graveyard, One (Alliance) fights Leprithus. Westfall is Alliance content.

### Run windows

| card | start (the world's local clock) | length | world | overlay | not with |
|---|---|---|---|---|---|
| wf-moonbrook-dawn | 09:50:00-09:57:59 | ≤ 14 min | any (C++ or rows) | none | dusk, leprithus |
| wf-moonbrook-dusk | 20:50:00-20:57:59 | ≤ 74 min | any | none | dawn, leprithus |
| wf-leprithus | 22:05:00-09:45:59, not 01:55-03:00 | ≈ 4 min | any | none | dawn, dusk |

Left open for the first runs: the `Server Time:` line in benilla's CHAT_MSG_SYSTEM (unverified), and whether a corpse's `seen` line carries `hp 0/` (LP8 is only a record).
