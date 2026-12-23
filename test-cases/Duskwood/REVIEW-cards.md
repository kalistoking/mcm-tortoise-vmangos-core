# Duskwood card review (tc/cards-new-way at 87d3c90bf), 2026-11-15

Scope: the three cards built by `test-cases/Duskwood/dw_cards.py`:
- dw-corrupter (One + Two): Setup, Gm, Enter, Again, Grove, Fight, Swallow (new), Kill, Loot, After;
- dw-stitches (One): Setup, Turn-in, Road, Say, Camp, Darkshire, Arrival, Kill, Home, Again;
- dw-felstrom (One): Setup, Down, Body, Copy.

They were checked against:
- SHEET.md, all sections: the rows W, TC, ST, EL, FE and Q; plan 5 / 5.1; the DECISIONS; D1-D12; RD1-RD3; the open checks; the lab notes;
- the decisions in force for this review:
  - the module is fixed and the rows copy the fix for items 1, 2, 3, 4, 5 and 10;
  - items 6, 7 and 8 stay notes;
  - D9 stays open;
  - D11: SET_LOOT_BLOCK on Felstrom's first body on rows;
- the module, `fork/1181dev:modules/mod-zone-duskwood/src/duskwood.cpp`: the Corrupter, Stitches and his escort points, Blomberg, Ello and Felstrom;
- the core at fork/1181dev:
  - `MiscHandler.cpp`: the area trigger and `IsPointInAreaTriggerZone`;
  - `SpellAuras.cpp`: HandleModCharm and the threat it clears;
  - `ScriptedEscortAI.cpp`;
  - `Commands.cpp`: the `.quest status` main and chain lines (4276, 4291), `.god`, `.modify hp`, `.damage`, `.revive` and `.npc info`;
- the base SQL by `git show`:
  - the creature templates, and the dated update `20260510092659_world.sql` (Felstrom's 1382 hp);
  - `mangos_string`;
- the runner (dist `trt-0.2.1-787508e4-b15a05c378` sources):
  - `card.rs`;
  - `judge.rs` (`when`, premises, `expect_fail`);
  - `lint.rs`;
  - `timeline.rs`: `click`'s verdicts, where "nothing to do" stops the run;
  - `wire.rs`: the `seen` / `gone` / `aura+` / `spell` / `move` / `hp+` shapes;
- the Tanaris review, `ts_cards.py`, `wf_cards.py`, `sg_cards.py` and `test-cases/README.md`.

There was no DB access, no lab run, no game client and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `dw_cards.py`, then `dw_cards.py --check`: up to date, 3 cards. The generator is LF (0 CR).
- `lint-cards test-cases/Duskwood`: 3 cards, 3 clean, 0 errors. teleport-floor checked 5 points.
- `play --dry`: all three resolve ("self-contained").

| card | as built | after the fixes |
|---|---|---|
| dw-corrupter | **NO-GO**. F1: the Fight never starts (G is 32 yd from the Corrupter; the fight tick selects within 28 yd). F2: item 1 is a fix a player meets, and it was not judged. | **GO** for the first runs, with the lab points of section 4. C++: Gm, Again and Swallow red until the module fix lands; the rest green expected. Rows: Enter declared; Gm green; Again, Grove, Fight, Swallow, Kill, Loot and After cannot judge by their premise. |
| dw-stitches | **NO-GO**. F6: the quest premises could match 401's chain line. F7: ST7 and ST8 were on the wrong entries. F8: the camp and Darkshire waits were too short for a delayed walk. F10: Home judged Dodds alone, by a partial name, with no proof that he was ever at the camp. F11: ST22 was cut off. | **GO**, with the lab points of section 4. C++: Say and Home red until the module fix lands; the rest green expected. Rows: Road declared; every later step cannot judge by its Road premise. |
| dw-felstrom | **NO-GO**. F14: 1162 hp is not his health (1382), so `.damage` left him at about 23 % and no copy came. F15: the click on an unlootable C++ body finds no service, and that stops the run. F16: the name clicks of the Copy step can hit the first body. | **GO**. C++: all green expected. Rows: Down and Body declared (D10, D11, R1); Copy green. |

## 1. Findings and fixes

### F1 (blocker, dw-corrupter Fight). The fight could never start
G stands 32 yd from the Corrupter's spot. `trtfg` selects only within the client's 28 yd (`CheckInteractDistance` 4), and nothing walked One in, so the swing loop idled to its cap.

Fix: a `walk_to` K_WALK (-10343.4, -485.4), on the line from G to the spot, 8.4 yd short of it, before the pick. This is the player's walk in.

### F2 (dw-corrupter, new step Swallow). Item 1 is judged
Item 1 (the soul swallow: `KilledUnit` gives the emote 11270 and casts Swell of Souls 21307) is a fix a player sees. A card meets it when a player dies to the Corrupter.

Fix, a new step between Fight and Kill:
- One fights on until neither player is charmed.
- Two (a bot, a Player for `KilledUnit`) is selected, `.god off`, then `.modify hp 1 <her max>`.
- One fights until Two is dead, at most 60 s.
- The emote is read from the monster record ("swallows their soul").
- Then `.revive Two`, `.summon Two` and `.god on` on her.

Judged:
- the emote;
- `spell 21307 by 15625` or `aura+ 15625 21307`.

Premises:
- "Mode GOD : [OFF]";
- `two=dead`;
- no `aura+ player 25806` (a charmed One would make the kill his);
- no evade.

The card gets `god_off_reason` (the lint's god-off rule), written without slot names. One keeps god mode in every step. The step is red on C++ until the fix lands.

### F3 (dw-corrupter Fight, Swallow). An evade would read as a pass or a fail
When One is charmed, the charm clears his threat (`SpellAuras.cpp` HandleModCharm). If Two is not on the Corrupter's list, he evades.

Fix: `P_NOEVADE`, a forbid premise on `hp+ 15625 1000616/1000616` (an evade's full heal), in Fight and Swallow. An evade leaves the step cannot judge, never red.

### F4 (dw-corrupter Fight). The forms the tolerance needs
- TC10 now takes any `25806 x` aura line, of One or of Two, or the cast's own line `spell 25806 by 15625`, in f+9 .. f+21.
- The aggro yell 11269 is read against the first blow at -15 .. +3 s: the aggro comes as One walks in.

### F5 (dw-corrupter prose)
- The prose claimed that Again was green on rows. It falls to cannot-judge there (no whisper heard).
- Gm judges TC2 and item 5.
- The quote ids: Enter is D1 / D3.
- FALLBACKs are listed, Swallow's included.
- The estimate is 420 s (about 7 min).

### F6 (dw-stitches Setup, Again). The quest premise
A bare `[COMPLETE]` also matches the chain line of 401 (`N. [PreventInChain] Quest ID: 401 - [COMPLETE]`).

Fix: the main line `Quest ID: 252 - [COMPLETE] - Rewarded: No` (Commands.cpp 4276). The hand-in keeps `Rewarded: Yes`, which only the main line prints.

### F7 (dw-stitches Turn-in, Camp, Darkshire). SHEET ids and entries
- ST7: 1001 is Hutchins and 1000 is Blomberg. The card had called them Blomberg and Dodds. Both are now judged by their `seen` and by their runs to (-10905.5, -374.1) and (-10902.2, -375.5), in any move form.
- ST8: Dodds (888) is judged by his move to (-10903.0, -377.5), and Paige (499) is added by hers to (-10906.2, -376.0).
- Blomberg's 66163 is now recorded, not judged: it is a say 3 s after his summon, when he has run 30-38 yd from the watch spot, beyond the 25 yd of a say. A closer watch spot needs a floor point, so that is a lab point.
- ST9: Cutford's 276 is judged from the record, heard between the crier's 89 and 20 s after 90. It is not anchored on `seen 412`: Stitches is in sight from the camp long before.
- ST6: the crier's 89, 90 and 92 are judged with their speaker, the Town Crier.
- ST10: the Selkin group, its four `seen` lines and the leader's move.
- ST12: the call 91.
- ST13: Watcher Sarys and Watcher Corwin, which the card had called citizens.
- ST5: the third 277 against 92's own hearing.
- ST14: Arrival.
- ST16: Aura of Rot.
- ST21: 93, now from the monster record, with its speaker.
- Road: ST1 / ST4 / ST5, with D6, not D3.
- Q3: 549 is recorded only. It is said at Cutford's first point, about 73 yd from Ello. 265 is judged.
- Chat matches on monster texts ("Beware! Beware!", "The beast is slain", "The abomination is coming") moved to the Lua monster record, as dw-corrupter does. The chat log's form for monster texts is unverified.

### F8 (dw-stitches Camp, Darkshire). The waits
The waypoint clock stops in every fight on the way (ST15). Fixes:
- Camp: the wait for 90 is up to 600 s; the step timeout is 1150 s.
- Darkshire: the waits for 91 and 92 are up to 500 s each; the timeout is 1100 s.
- Both windows now open with a mark before the hop (`ch`, `dh0`), so units already standing there stream in inside them. They close at the reads (`cr`, `dre`).

### F9 (dw-stitches Arrival). ST14 could pass on a stale read
`trtP1`, `trtDl` and the `.gps` parse were not reset before the wait. The read now requires all of these:
- the first read within 10 yd;
- 5 s or more between the reads;
- the last distance within 10 yd.

### F10 (dw-stitches Camp, Home). Item 3 judged on both watchers, by full name, when it can tell
Before the fix:
- Home read Dodds alone, picked by `TargetByName('Dodds', false)`.
- It judged "at home" even when he had never reached the camp. A Dodds who never left home passes on an unfixed C++ world.

Fix:
- The Camp step ends with a camp-state read of Watcher Dodds and of Watcher Paige, by full name: `.gps` within 5 yd of the camp point, alive, out of combat. The result is kept as `trtDodC` / `trtPaiC`.
- Home reads each one at home within 6 yd, by full name, and prints `pre=camp|no`.
- Each clause carries `when = ["pre=camp"]`, so a watcher who was not at the camp leaves his clause n/a, not green.

### F11 (dw-stitches Kill). ST16, ST22, the walk in, dead code
- One walked nowhere: D is 45 yd from Stitches' last point. Fix: a `walk_to` P65_WALK, 8.5 yd short of the point.
- ST16 counted any Aura of Rot, a watcher's included. It now counts the casts on One (`hit` or any miss word, `on player`), anchored on the first on One after k0: at least 4 in 15 s.
- ST22 was dropped by a leftover `chk = chk[:4]`, which also cut the 93 check.
  - Each watcher is now read by full name with `trtst` at the fight's start and 4 s after the death.
  - A watcher alive at the start, with no death line of its own, must be gone. The read has a premise and a forbid on `=off`.
  - A watcher that died, or was never there, is n/a.
- The dead code is gone: `chk = chk[:2]` in Arrival and `chk = chk[:4]` in Kill. The partial-name helper `trtalive` is removed.

### F12 (dw-stitches Again). The label
Again judges ST2 / ST3: no second Cutford and no second Stitches within 10 min of the death. It does not judge item 4.

Item 4 (a removal without a death) is met only by a GM removal, so no card judges it.

Again is no longer declared on i3 / w1: on rows its Road and Kill premises leave it cannot judge.

### F13 (dw-stitches prose)
- 252 is Alliance only (RequiredRaces 589). The card had said "no race gate".
- The judged-as-fixed steps are Say and Home.
- The prose names what is recorded only and what is not judged, by class:
  - ST11, ST19: U;
  - ST15, ST24, ST25, ST28: E;
  - ST17: item 2, no player way;
  - ST23: now item 3;
  - ST27: item 4, a GM removal.
- RERUN: wait 10 min after the last death (ST3). On an unfixed C++ world, Dodds and Paige stay at the camp until a restart.

### F14 (blocker, dw-felstrom Down). His health
Felstrom has 1382 hp: the dated update of 2026-05-10 overwrites the base table's 1162. With 1162, `.damage` of the percent above 9 left him at about 23 %, so no copy came.

Fix:
- `MAXHP_FELS = 1382`.
- The copy's window is d..d+2.5 (SHEET d..d+2, with half a second for the read), quoted FE1 / FE2 / D10.

### F15 (blocker, dw-felstrom Body). The click on the unlootable body stops the run
On C++ the first body has no loot. `click` on it ends in "nothing to do: no service on ...", which is an error that stops the timeline (`timeline.rs`). So the Body step could never be green on its own world.

Fix: no click on the body.
- `trtni` picks the corpses of the name in turn and reads each with `.npc info`, until the read one is guid 5126, the first body.
- The read prints `dead`, the guid, the dynamic flags and `loot=yes|no` (bit 1, lootable).
- Judged: `body=dead` (FE2) and no `loot=yes` (FE3 / D11, `when` the body was read).

### F16 (dw-felstrom Copy). The name clicks can hit the first body
The two corpses share a name. A click by name picks the nearest unit of the entry, and on the first body that stops the run. The three click tries could also not tell which corpse opened a window.

Fix: the same `.npc info` pick for a corpse that is not 5126, and `loot=yes` from its flags (FE7), with a premise that the copy was read.
- The death line is FE7, not FE6.
- The FALLBACK `.aoedamage 2000 10` quote names 1382 hp.

### F17 (dw-felstrom prose)
"JUDGED AS FIXED: all steps" was wrong. No module fix touches Felstrom. The card judges the C++ behaviour, and the rows must equal it: D10 and D11 are open until R1 lands.

Not judged:
- FE4 (E);
- FE5 (U, item 7);
- FE6 (E).

The `mn=0` records were removed: the lint refuses `min = 0` without a `max`, and the reads already stand in the Lua log.

## 2. The builder's open points: accepted or fixed

- **One + Two in dw-corrupter.** Accepted.
  - Creature of Nightmare picks `SelectAttackingTarget(RANDOM)` and needs `IsPlayer()`. A bot is a Player, so Two is a valid charm target.
  - The evade while One is charmed is possible: the charm clears his threat. It is now a cannot-judge premise (F3), not a red step. Two stays within 30 yd (P_PALI).
- **Start spot S on the south-east ramp.** Accepted.
  - S is 21.5 yd (3D) from the centre, outside the server's 10 + 5 yd (radius plus slop, `IsPointInAreaTriggerZone`), so the hop itself never fires it.
  - The client sends `CMSG_AREATRIGGER` inside the DBC radius (10) on the walk in.
  - The walk up the ramp is a player's walk. Whether the path is clear is a lab point.
- **ST21 as a `.gps` read.** ST21 is the crier's 93 (now from the record, F7). The `.gps` read is ST14, the arrival, and it judges it after F9.
- **Partial names.** Fixed: `trtalive` is gone. Sarys, Corwin, Dodds and Paige are read by their full names (`Watcher ...`, F10, F11).
- **The aura form `25806 x1` and the monster texts.** Made tolerant: any `25806 x` line or the cast line (F4), and every monster text from the Lua monster record (F7).
- **Felstrom's two corpses.** Fixed by `.npc info` guid reads (F15, F16). The three clicks could not tell the corpses apart, and a click on the first body stops the run.
- **About 22 min, the timeouts, the RERUN and Again.**
  - The step timeouts now cover the longest legal waits (F8).
  - The estimate stays 1320 s.
  - Again runs within 10 min of the death, which is the case it judges.
  - A full rerun waits 10 min (F13).

## 3. Checked and sound

- **expect_fail** is declared only on i3 / w1:
  - dw-corrupter: Enter;
  - dw-stitches: Road;
  - dw-felstrom: Down and Body.

  Every later rows step has a failing premise:
  - dw-corrupter on the whisper (P_WH);
  - dw-stitches on the first 277 (P_ROAD) and the death (P_KILL).

  dw-corrupter's Gm is green on rows (no whisper at all). dw-felstrom's Copy is green on both modes.
- **The fixed behaviour.** These steps are red on the C++ worlds until the module fix lands. Each is called an open fix in the prose, never accepted:
  - dw-corrupter: Gm and Again (item 5), Swallow (item 1);
  - dw-stitches: Say (item 10), Home (item 3).

  Not judged, with the reason in the prose:
  - item 2: no player way to make Aura of Rot fail in melee reach;
  - item 4: only a GM removal;
  - items 6, 7 and 8: notes;
  - D9: open.
- **No `rows:` depends.** Correct until the rows land.
- **Windows.** Every clause's `after` / `before` marks exist in its step or in an earlier one. Only the premises read earlier steps: P_WH, P_PALI, P_ROAD, P_KILL and After's loot read. A start mark always comes before its end mark.
  - Each read is printed between its own `<tag>` and `<tag>e`. The next read starts after that `e`.
  - The chat forbids have a `.gps` reply inside their window (`gps_probe`): the Setup's `seen 412` and Again.
  - No `wait_for` waits on a line one mode may never produce. The waits on texts are `until`s, gated on `trtOK`.
  - Every long wait in a fight is a `trtfg` loop after `{ melee = true }`. One's god mode stays on in every step, and only Two's goes off, in Swallow.
- **The death counts.** They come from "X dies." lines only:
  - Stitches: k0 .. kre, max 1, where k0 follows his arrival;
  - Felstrom's copy: k0 .. kce, max 1, where the first death is in Down, before k0.

  Neither can count a death outside its fight.
- **The `.quest status` and `.npc info` forms** are read against Commands.cpp. The selection is set before each read: `SELF` for the quest, `TargetByName` by full name for `.gps` and `.npc info`.
- **The swing lessons.** `trtfg` swings only within 9.9 yd, faced by `{ melee = true }`, and again after 4 s with no blow. It does not swing at a foe still running in.
- **FALLBACKs with recorded counts.**
  - Stitches' fight: `.aoedamage 15000 10` after 60 s.
  - The Corrupter's Kill: `.aoedamage 1100000 10`.
  - Felstrom's copy: one `.aoedamage 2000 10`.
- **The Lead faction lines and the Setups.**
  - dw-corrupter: One (Alliance) with Two. Grouped for the charm. 8735 is neutral.
  - dw-stitches: One alone. Alliance content, and 252 is Alliance only.
  - dw-felstrom: One alone, a neutral hostile boss.

  Each Setup is a hop, god mode, the premise quest by GM and the AI-class read. The judged parts are walked, clicked, fought and handed in, GM off.

## 4. Left open for the first runs (lab points)

1. dw-corrupter: whether the walk in from S up the ramp reaches the trigger's 10 yd without a detour.
2. dw-corrupter: the forms of `aura+ ... 25806`. Whether the monster emote 11270 reaches `CHAT_MSG_MONSTER_EMOTE`, and whether a bot releases at once (`UnitIsGhost` covers it).
3. dw-corrupter: whether the Corrupter evades while One is charmed (cannot-judge if so).
4. dw-stitches: whether the end points of the `move` lines are the commanded points under pathfinding (ST7, ST8, rounded to 0.1).
5. dw-stitches: whether Stitches' fights on the road and at the camp stay within the 600 s and 500 s waits.
6. dw-stitches: whether the watchers hold Stitches' aggro and keep Aura of Rot off One (ST16).
7. dw-stitches: whether `CHAT_MSG_COMBAT_FRIENDLY_DEATH` carries the watchers' deaths (ST22's n/a).
8. dw-stitches Home: a camp grid that unloads while One is in Darkshire would put Dodds and Paige home by its reload, a false green on an unfixed C++ world. Compare the run's grid unload time with the gap between the Camp and Home steps.
9. dw-stitches: a closer camp watch spot (a floor point) would let 66163 be judged.
10. dw-felstrom: whether `TargetByName` cycles through corpses, and whether `.npc info`'s Dynamic Flags carry the lootable bit as the server stores it (F15, F16).
11. dw-felstrom: whether the copy streams in within d+2.5 when the `.damage` comes less than 1.5 s into the fight.
