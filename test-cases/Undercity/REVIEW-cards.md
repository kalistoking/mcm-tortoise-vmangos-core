# Undercity card review (tc/uc-cards from 979561342), 2026-11-11

Scope: the two cards built by `test-cases/Undercity/uc_cards.py` with `uc_floor.tsv`:
- uc-sylvanas-gossip (`Sylvanas-Gossip/`): Setup, Window, Parchment, Clean;
- uc-sylvanas-fight (`Sylvanas-Windrunner/`): Setup, Pull, Volleys, Fade, After, Range, Clean as built; Setup, Pull, Volleys, Fade, Range, Clean after the fixes (After is read inside Fade, F3).

uc-sylvanas-gossip plays Orko (Horde) alone. uc-sylvanas-fight plays One (Alliance) alone. They were checked against:
- SHEET.md (sections 1-8 and DECISIONS), with these defaults taken: R1 as EventAI; the Revantusk branch ported with whispers and dead on both modes today (quest 80800 is missing); she stands still after the Fade pause; Varimathras avoided by where One stands; the rows' timing accepted after the first post-Fade casts; One alone; module defects recorded only, never a C++ expect_fail;
- `agent-wiki/gaps-checklist.md`, every item;
- the module (`fork/1181dev:modules/mod-zone-undercity/src/undercity.cpp`, cited `uc:<line>`) and the core it calls (`CreatureAI.cpp`, `ScriptedAI.cpp`, `ReactorAI.cpp`, `CreatureEventAI.cpp`, `CreatureAISelector.cpp`, `Creature.cpp`, `GuardMgr.cpp`, `Object.cpp`, `GameObject.cpp`, `Player.cpp`, `Commands.cpp`), with the base spawns and templates (`sql/base/tw_world_creature.sql`, `tw_world_creature_template.sql`, `creature_display_info_addon`) and FactionTemplate.dbc for who is hostile to the Alliance;
- the lessons: (a) GM visibility, the ~2 s pass after `.gm off`; (b) `.quest status`, never `.quest complete`; (c) benilla's client texts are assumptions, two values per quest in GetGossipActive/AvailableQuests; (d) a chat forbid needs a chat line in its window; (e) no `wait_for` on a line one mode may never produce, a melee hold before long fight waits, `.god on`; (f) the 23 yd aggro of a level 63 boss on a level 60, and every unit near the spots;
- `tb_cards.py` with its REVIEW-cards.md, and `td_cards.py`, for the house style.

There was no DB access, no lab run, no game client and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it. Floors and the spot search came from `vmapfloor` (the generator's floor table took the new points).

Tool checks (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`, lint by `<wow>/cargo-target/release/trt.exe`), after the fixes:
- `uc_cards.py --check`: up to date, 2 cards. The floor table holds the new fight spot (floor -59.057) and the new Clean hop (floor -62.176).
- `lint-cards test-cases/Undercity`: 2 cards, 2 clean, 0 errors (teleport-floor: 3 points checked).
- `play --dry`: both cards resolve ("self-contained", precondition `lab=false`).

| card | as built | after the fixes |
|---|---|---|
| uc-sylvanas-gossip | **GO** (F12: two quotes name `GetNumGossipOptions()`, the read is `GetGossipOptions()` halved) | **GO** for the first runs. est 70 s, timeout 250 s. Every step expected green on both modes (D6, D7 equal today). |
| uc-sylvanas-fight | **NO-GO** (F1: the range spot is inside Sir Malory Wheeler's aggro radius; F2: the fight spot is inside Sharlindra's guard call; F3, F4: SY9, SY2 and SY7 could read red on a correct C++ world from step starts and late marks) | **GO** for the first runs. est 170 s, timeout 380 s. C++: every step expected green. Rows (i3 / w1): Volleys, Fade and Range declared; Range is nelze posoudit there by its range premise (she follows One on rows). |

## 1. Findings and fixes

**F1 (high, uc-sylvanas-fight Range): the range spot was inside Sir Malory Wheeler's aggro radius.** RANGE (1293.2, 298.5) is on the lower floor (-65.03) and 18.0 yd (3D) from Malory 15007 (1282.43, 284.592, -63.63). He is level 61, faction 412 (hostile to the Alliance), an AggressorAI with detection 20, so his radius on One is 21 yd (`Creature.cpp:2070-2117`, centre to centre). The walk would have pulled him into the fight.

Fix:
- RANGE moves to (1304.0, 312.0) on the -60 platform east of the dais, 9 yd from the new fight spot, clear of the tall object at (1300-1305, 303-308): her spawn 14.5 yd, Varimathras 26.9, Sharlindra 27.8, Malory 35.1, the Dreadguards 33824 35.6 and 41959 37.9.
- Range premise: no `attack start by 15007 on ` or `by 13839 on ` in the step.
- Range premise: a new `trtrange()` read after the walk says she is outside 10 yd and inside 30 yd (benilla's CheckInteractDistance 3 and 4). Her place after the pause is random (SY10), so without it a far or near stop would read SY12 red on a correct module.

**F2 (high, uc-sylvanas-fight Pull): the fight spot was inside Sharlindra's guard call.** Sharlindra 2227 (1277.51, 320.32, -60.0) has NO_AGGRO and SUMMON_GUARD, so she is a ReactorAI (`CreatureAISelector.cpp`). ReactorAI calls a guard on a hostile in detection range plus both bounding radii (`ReactorAI.cpp:39-52`): 18 + 0.5 + 0.306 = 18.8 yd. FIGHT (1291.6, 308.3) was 18.6 yd from her. At `.gm off` she would have called a Deathguard Elite of her own. That spends the area's charge and its 10 s cooldown (`GuardMgr.cpp:413-450`), so Sylvanas's own call (SY16) could find none, and a 7980 would be seen in SY16's window for the wrong reason.

Fix: FIGHT moves to (1295.5, 309.0), floor -59.06 on the dais steps (|dz| 1.8 to her). Measured in 3D: her 9.0 yd; Varimathras 25.7 (his aggro 22 yd, his EventAI guard call 20 + 1.2 + 0.306 = 21.5 yd, `CreatureEventAI.cpp:1405-1409`); Sharlindra 21.3; Malory 28.1; Dreadguard 33824 34.4; Horde Warbringer 44.6; Kurden 55.2.

**F3 (high, uc-sylvanas-fight Fade / After): SY9 hung on a step start that could come after f+5.** After's window was `after = "s4"`, within 3.5, so f+4.4..f+7 only if After began at f+4.4. Fade ended with a pick of up to 4 s and a face at a+54, so After could start past f+5. Black Arrow starts at f+5 (its timer is 0, `uc:101-104`), and a later step start would have missed it: a red on a correct world. The builder's f+4.3 cut of SY8 existed only to make room for that boundary.

Fix: After is read inside Fade, in one step.
- SY9 Black Arrow: `start 20733` anchored on her Fade line, plus 4.5, within 2.5 (f+4.5..f+7, the SHEET's window).
- SY9 Multi-Shot: anchored on that Black Arrow start (the first after a+49; the one before came at a+45), plus 1.5, within 2.
- SY8 goes back to the SHEET's f+0.5..f+4.5 for the casts and the melee.
- The f+6 shot (SY11) stays, taken in the same step.
- expect_fail on rows becomes `["Volleys", "Fade", "Range"]`.

**F4 (high, uc-sylvanas-fight Volleys / Fade): the clock reads delayed the first marks.** Each step opened with the clock premise read (mark, Lua, a 1 s wait, mark) before the first `at()` hold, and the holds polled every 0.5 s. Volleys starts at about a+8.6, so v9 could land at a+10 or later, after the first Multi-Shot (a+10): SY2 red. Fade's v49 had the same risk against the Fade at a+50.

Fix:
- The clock premise read moves to the end of each step. A premise covers its step wherever it stands.
- The holds that set a mark poll every 0.25 s.
- Volleys ends at about a+47.3, so Fade's v49 has room.

**F5 (medium, uc-sylvanas-fight Pull): the fight's clock lagged by the pick.** The Pull picked her, faced her, set the hold and swung before its `wait_for` on her attack line. She aggroes by sight at about g+2, so when the pick was slow the `wait_for` matched an old line and the stamp `trtA` was late by the pick's time. Every v-mark and every window of Volleys and Fade inherited that lag.

Fix: the `wait_for` follows `.gm visible on` directly, then the mark a and the stamp. The pick, face, hold and swing come 1.5 s later, once she has closed the 9 yd, so the first swing is not refused for range in a fight step.

**F6 (medium, uc-sylvanas-fight Fade): One held melee through the Fade, and the probe served no forbid.** The hold kept One swinging and walking after her while the fear ran her off at +50 %. That walk can lead toward Varimathras or the guards, and it gives a fight step (Fade has a face) its refusals. The `gps_probe` puts a chat line in the pause, but Fade has no chat forbid: its forbids read the wire and the combat log. When the combat log has no line in the window, the judge already says nelze on its own (`judge.rs`, forbid over chat/combat). Her Skeletons and the guard normally fill it.

Fix:
- The hold ends at a+46, at the end of Volleys. She stays in melee, so SY6 still holds to the step's end.
- Through the Fade One stands and does not swing. He picks and faces her only at a+55 for the f+6 shot.
- The probe and its premise are dropped, and so is the unused helper.

**F7 (medium, uc-sylvanas-fight Volleys SY4): the collision assumed one update.** Multi-Shot reaches a+30 in three rounds and Black Arrow in two. Each round adds the update's overshoot, so the two timers drift apart. If Multi-Shot runs out first it fires before the cast, Black Arrow follows after the global cooldown, and "Multi-Shot at b2+1.5..b2+3.5" reads red on a correct world.

Fix:
- Black Arrow is read in a+29..a+32.5 (half a second over the SHEET for a start that waits out a GCD).
- Multi-Shot is read in a+29..a+34 with `mn 1`, in either order.
- The forbid of a Multi-Shot during the cast (b2..b2+1.5) stays.
- D2 still falls: a rows event that does not retry waits until a+40.

**F8 (medium, uc-sylvanas-fight Pull / Fade): her melee was read by the exact hit string.** SY1 wanted two "Lady Sylvanas Windrunner hits you" (crit as the only alternative) in a..a+8. Misses, dodges and parries against a level 60 Warrior make that a false red about one run in five. SY8's forbid also missed every swing that did not land.

Fix: both read `any` of "hits you", "crits you", "misses you" and "attacks. You" (dodge / parry / block, the 1.12 GlobalStrings). The strings stay unverified until a first run records them.

**F9 (medium, uc-sylvanas-fight Clean): the Clean hop stood next to a Dreadguard and inside the view.** AWAY (1291.6, 368.3) is 10.8 yd from Royal Dreadguard 41965 (faction 71, hostile to the Alliance). It is safe only while One is GM. It is also 60 yd from the fight, inside the view, so on a rerun the Setup's hop shows no Skeleton or guard anew. The "no 6412 / 7980 seen" premise would pass blind.

Fix:
- AWAY moves to (1420.0, 284.0), floor -62.18, on the ring walk east of the Royal Quarter. It is 134 yd from her, and no spawn stands within 39 yd: the nearest is Undercity Guardian 28485, still. Patrol paths were not read.
- The Clean's pick-and-health read (impossible at 134 yd) is dropped. A fresh `trthp()` premise in the Setup says `hp=full combat=no` before the pull, as in Thunder Bluff F1.

**F10 (low, uc-sylvanas-fight Pull): a forbid that could not fall.** The Pull's "no Shoot in a+2..a+8" sits inside the Shoot timer's first 10 s (`uc:65`), so it reads nothing. Dropped. SY6 is Volleys' forbid over a+8.5..a+47.

**F11 (low, uc-sylvanas-fight Range): the step was shorter than its window.** After the new range read and the shot, the step ended about r+10 against SY12's r..r+11, so a late Shoot would have read nelze. The last wait is 10 s, so the step outlives r+11.

**F12 (low, uc-sylvanas-gossip): the quotes named a function the card does not call.** GO1 and GO3 say `GetNumGossipOptions()` is 0, but the read is `trtnopt()`, benilla's `GetGossipOptions()` halved (two values per option). The quotes now say so. The read is unchanged.

**Recorded, not changed:** SHEET 5.1 says "Lua clocks are cleared per step". They are not: the client's Lua state lives until a relog or a new world entry (`session.rs:1613`), which is why the stamp `trtA` carries from Pull to Fade. The clock premise in each step catches a relog.

## 2. The builder's points

1. **SY1 window g..g+8.** Accepted. She can aggro at once when the GM visibility pass ends (about g+2, `GameObject.cpp:1278-1284`), and an earlier line would be a real aggro. The Pull lasts to a+8.5, so the window is lived.
2. **The Fade forbid ending at f+4.3.** Superseded: with After inside Fade (F3) no step boundary falls in the pause, and the forbid ends at f+4.5 as the SHEET says.
3. **SY9 read from After's own start mark.** Wrong: the step start could come after f+5. Now anchored on her Fade line (F3).
4. **The Lua-clock marks across steps.** The stamp survives the steps (`session.rs:1613`), and each v-mark is a plain mark of its own step, so its window stays inside that step (owner span). The design holds. What did not hold was the timing: the clock reads came before the first mark (F4), and the stamp lagged by the pick (F5).
5. **The Clean hop 60 yd north.** Next to Dreadguard 41965 and inside the view (F9). Moved 134 yd east.
6. **The Fade probe selects One and drops melee; she is re-picked at a+54.** Dropping melee is right but belongs before the Fade, at a+46. The probe serves no chat forbid, so it is dropped. The re-pick is at a+55, for the shot only (F6).
7. **The Varimathras premise forbid.** Accepted, and extended to Range. The spots are 25.7 and 26.9 yd from him, against his 22 yd aggro and 21.5 yd guard call. Range adds Malory and the Dreadguards (F1).
8. **The gossip card's "0 options" proof and `.additem 83020`.** Accepted.
   - "opts=0" is a real read on both modes. On C++ the `uc:164` gate is false (80800 has no template, so QUEST_STATUS_NONE, `Player.cpp:15886-15895`). On rows menu 0 adds no line (`gmo:52`).
   - An option, if it appeared, forces the gossip window, so a quest-frame dialog with 0 options is still the absence, and `dlg=none` fails the kind read.
   - `.additem 83020` changes no result while 80800 is missing. It proves the item half of the gate is not enough, and the premise reads it in the bags.
   - 83020 has no source in the world (`it:21673`), so the GM line is a FALLBACK.

## 3. Checked and sound

- Every window by hand.
  - Pull: g..g+8, a..a+8, a..a+3 against a step that lasts to a+8.5.
  - Volleys: v9/v19+3, v14+3 with b+1.5..b+2.8, v24+3 with s+3, v29+3.5 / +5 and b2..b2+1.5, all before the step's end at about a+47.3.
  - Fade: v49+3, f+0.5..f+4.5, f+4.5..f+7 and b3+1.5..b3+3.5 (at most about a+58.8), before the step's end at about a+60.2.
  - Range: r..r+11 inside the step.
  - Gossip: k..ke and k2..k2+e around the click, the 2 s open-wait and the read.
- GM visibility: the first fight window opens at g, and every judged line in it can come only after `.gm off` + `.gm visible on`. The gossip clicks come at least 3 s after `.gm off` (GM_OFF's two seconds plus the Setup's 2 s tail, or the item read).
- Quest state comes from `.quest status` ("Quest 80800 not found." as the premise, `Commands.cpp:4228-4276`). There is no `.quest complete`.
- Client texts are recorded, or read with `any`: the dialog kind (gossip or quest), the melee strings (F8). The available and active counts are halved (two values per quest) and only recorded.
- No chat forbid remains in either card, so no probe is needed. The Fade's combat forbid has the Skeletons' and the guard's lines, and when it has none the judge says nelze.
- No `wait_for` on a line one mode may never produce. The Pull's `wait_for` is her aggro, which the core makes on both modes. The holds are `until`s, which give up without stopping the timeline.
- `{ melee = true }` before every long fight wait in Pull and Volleys. One stands on purpose in Fade and Range (F6). `.god on` in both Setups.
- Every unit near the spots was measured in 3D, with the AI that applies (F1, F2): ScriptedAI and EventAI sight aggro centre to centre; ReactorAI and the EventAI out-of-combat guard call add the bounding radii. Royal Dreadguards 13839 lack the GUARD flag (0x400), so `CallNearestGuard` cannot bring one. Sylvanas's own call is the area's Deathguard Elite 7980 (area 1497, Undercity, has no sub-area).
- Module defects stay notes: the dead area check (defect 1) and the standing still after the pause (defect 2). No C++ expect_fail.
- The no-run hour: both headers say no run between 02:00 and 03:00 (event 152).

## 4. Left open for the first runs (SHEET 7)

- Where she stops after the pause (lab point 5). If she ends more than 30 yd from One at the fight spot, SY9's Multi-Shot (0-30 yd) waits and reads red on a correct world. The fear is 3 s at +50 %, then the chase for 2 s, so she should be back inside 30 yd. Record her place from the f+6 shot.
- Her line of sight to the range spot from wherever the pause left her (Shoot checks LoS). The range premise reads the distance only.
- Whether the core gives a creature a GCD after Multi-Shot (category 133, 1500 ms). SY4's half second covers the start either way. Record which came first at a+30.
- The guard post's charges on a quick rerun (10 charges, 60 s recharge, 10 s cooldown), and another civilian's call firing SY16 early (lab point 3).
- Patrols near the Clean hop (the spawn search read only still positions).
- Client strings: her melee lines, the dialog kind, the counts (lab point 2).
- Varimathras through the Fade: her fear may run her north toward him (lab point 7). The premise reads it.

## 5. Running split

Two cards, each run once on a C++ world (i1 / i2 / w2) and once on a rows world (i3 / w1): uc-sylvanas-gossip about 1 min, uc-sylvanas-fight about 3 min.
- The gossip card plays Orko and may run beside any card except the fight.
- Run uc-sylvanas-fight alone on its world: her fight, her guard and her Skeletons reach everyone near her. A rerun waits until the Skeletons (240 s) and the guard (2 min) are gone, which the Setup premises read.
- No run between 02:00 and 03:00.

---

## Round 2 (first runs: rows i3-20261114-092057, C++ i1-20261114-093526 and i1-20261114-093959), 2026-11-14

Each red or cannot-judge verdict, with its class: (a) card defect, fixed in uc_cards.py; (b) rows defect, named for a rows delta, not fixed here; (c) module defect; (d) lab or timing effect.

### uc-sylvanas-gossip, both modes cannot judge: (a)
The runner's Setup step came from the card's `[setup] quests_absent = [80800]`. It expects `Quest ID: 80800 - [NONE]`, but the server has no template for 80800 and answers `Quest 80800 not found.`, so that step can never pass. 80800 is the right id: `undercity.cpp:164` checks it, and the rows check it in condition 1018120. The card's own premise ("Quest 80800 not found.") passed on both worlds. Fix: the `[setup]` block is gone; the card's own premise stays.

### uc-sylvanas-fight Pull, both modes cannot judge: (a)
Varimathras's `attack start by 2425 on player` comes in the same packet as hers, at the GM-off reveal, on both modes (i3 09:31:36.847, i1 09:37:46.647). Nothing links them; both simply see One. He casts 20743 and 20741 on One, and nothing moves One away. No spot on her platform keeps him out. Fix: the per-step "he stays out" premises are gone, and he is recorded, not judged. The Setup's GM-on forbid stays. Only her lines are judged.

### uc-sylvanas-fight Volleys and Fade on C++, red: (d), plus an (a) robustness fix
A client stall of about 2.4 s made the client's clock marks late, so her casts fell outside windows that counted from the marks. Her cadence was right. Measured from her first Multi-Shot m (rows / C++):
- Black Arrow at m+4.5 / m+4.5;
- Multi-Shot at m+10.1 / m+10.7;
- Summon at m+14.6 / m+15.9;
- Black Arrow at m+19.5 / m+19.7;
- Multi-Shot at m+22.1 / m+22.0;
- Fade at a+50.

Fix: the Volleys windows anchor on her own first Multi-Shot after s2, and the Fade step waits for the wire Fade (20672) and marks f there. The later windows anchor on the Fade or on her casts. The swing starts once, through a tracked swing state (PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT), because AttackTarget toggles it.

### uc-sylvanas-fight Fade on rows, red: (b), rows defect 1
The second Summon (20464) came at f+5.1 (i3 09:32:31.935, Fade at 09:32:26.86). The 25 s repeat of the creature_ai_events row 1018101 fell 40 ms after the Fade event. The COMBAT_HOLD in creature_ai_scripts 1018102 (command 106) then held it. The C++ casts the Summon before the Fade in the same update (i1 09:38:36.690 / 36.718). The card keeps SY5 (Summon before f+1), so it stays red on rows until the rows change.
Delta: re-base 1018101's timer at the Fade, or cast the Summon first in the 1018102 script.

### Rows defect 2 (seen in the same run)
The console has `FindScriptTargets: Failed to find target for script with id 1018105 (target_type: 1)` at 09:32:26.768.
Delta: creature_ai_scripts 1018105 data_flags 8 -> 24 (add 0x10, skip when the target is missing), or a victim condition.

### Rows defect 3: the chase after the fear
On C++ she runs back to One when the fear ends (i1 `move 10181 run to 1297.7 308.2` at 09:38:40.592). On rows the hold keeps her where the fear left her (i3 1306.7 321.1). So on rows she Shot One at f+7.6 (i3 09:32:34.4), because she stood at range.
Delta: the hold in 1018102 should block her casts and melee but not her chase until f+5; then SET_COMBAT_MOVEMENT off in generic_scripts 1018110.

### uc-sylvanas-fight Range: C++ cannot judge, rows by eye: (a)
On C++ she stood beside One after her return, and the read said `uc range=off in10=1` (09:39:04.616). Fix: a second leg to RANGE2 (1308, 320), 16.6 yd from the fight spot and away from Varimathras (24.3 yd), Sharlindra (30.5 yd) and the Dreadguards (35 yd and more). The read comes after each leg. SY12 counts from the first leg's arrival, within 24 s. The step timeout is 75 s.

### Left open for the lab
- Varimathras joins on both worlds; he is recorded, not judged.
- On rows, Range may stay cannot-judge until defect 3 is fixed.
- On rows, SY5's second Summon stays red until defect 1 is fixed.
- The swing state assumes that benilla sends PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT on each auto-attack switch.
- The order rule holds: one Sylvanas, so the two cards never run at once.

## Round 3 (from the round 2 runs: C++ i1-20261114-101938, uc-sylvanas-gossip i3-20261114-101937 and i1-20261114-102414 green), 2026-11-14

Classes as in round 2: (a) card defect, fixed in uc_cards.py; (b) rows defect; (c) module defect; (d) lab or timing effect.

### uc-sylvanas-fight Fade SY5 on C++, red: (a), and round 2's rows defect 1 is withdrawn
The C++ did summon again, but after the pause: `spell 20464 by 10181` at 10:22:55.305, f+4.96 (Fade 10:22:50.379), in the first update after the faded pause and before its Black Arrow (10:22:55.365). The three Skeletons were seen at 10:22:55.365. The third Summon came 25 s later (10:23:20.366).
The cause is in her timers (`uc:69-106`). The pause returns before every timer (`uc:71-80`). The Summon timer is re-armed to 25000 in the update it fires (`uc:88-89`), so its overshoot is lost and its second expiry falls at 50 s plus the first Summon's overshoot. The Fade timer counts its 50 s from the pull in one piece. The second Summon lands in the Fade's update (before the Fade, as in round 2's C++ run, 09:38:36.690 / 36.718) only when the Fade's overshoot is the larger. Otherwise it is one update late, the Fade's pause freezes it, and it fires at f+5. Both happen on C++ by chance. The SHEET's "f-1..f+1" was half right.
Fix: SY5 again is `spell 20464 by 10181` from the step's start to f+6.5. The pause's forbid f+0.5..f+4.5 still covers a Summon inside the pause. SHEET SY5 rows 227 and 445 now say the same.
Round 2's rows defect 1 (the rows' second Summon at f+5.1, held by 1018102's COMBAT_HOLD) is the C++'s own second case, so it is not a defect. The rows delta should not change 1018101 or 1018102 for it. Rows defects 2 (1018105's missing target) and 3 (no chase after the fear) stand.

### uc-sylvanas-fight Range by eye (shots/03-uc_range.png): (a)
The shot does not show her. The camera is behind One, who faces where the second leg took him. Varimathras's wings and the three Skeletons fill the frame in front of him, and Sylvanas is only in the target frame (her health part down). The Fade step's after-shot (02-uc_after.png) picks and faces her first, and it shows her nameplate behind the Skeletons.
Fix: the Range step picks her and faces her before its shot, as the Fade step does. The range itself is judged by the Lua reads (`uc range=ok in10=nil in30=1` after the first leg) and by Shoot at 10:23:13.

### Left open for the lab
- A third round reruns uc-sylvanas-fight on C++ (the Fade window and the Range shot) and on rows once the delta for rows defects 2 and 3 is in. uc-sylvanas-gossip did not change and needs no rerun.
