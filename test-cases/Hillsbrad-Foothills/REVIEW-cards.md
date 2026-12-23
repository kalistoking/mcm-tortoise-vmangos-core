# Hillsbrad Foothills card review (tc/hb-cards from 446408067), 2026-11-10

Scope: the two cards built by `test-cases/Hillsbrad-Foothills/hb_cards.py`:
- hb-dusty-rug: Setup, TurnIn, Walk, Kneel, Smoke, Fade;
- hb-helcular: Setup, TurnIn, Rise, Again, Cleanup.

Both play Orko, the level 60 Orc Warrior, alone. They were checked against:
- SHEET.md (sections 1, 5, 5.1, 7, 8.2 and its DECISIONS; the defaults are taken);
- `agent-wiki/gaps-checklist.md`, every item;
- the module's C++ (`fork/1181dev:modules/mod-zone-hillsbrad-foothills/src/hillsbrad_foothills.cpp`);
- the base rows the cards meet: the keg 30031 in `tw_world_gameobject.sql` (0.437117 -942.794), the quests 524 / 553 (`w0507:1497`, `:1524`: source item = required item, x1), the templates of 2284 (`w0510:3915`, 95 hp) and 2433 (`w0510:4038`, 4706 hp, EventAI, `movement_type` 2);
- the judge in `crates/trt/src/testrun/` (judge.rs: `owner_span`, `MARK_LEAD_MS`, an `until`'s mark is the moment its expression came true; card.rs: `LAB_MARK`);
- the Swamp of Sorrows cards (`sw_cards.py`, `REVIEW-cards.md`) as the house style, and the Windhorn Canyon `grid` place read.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks (dist `trt-0.2.1-787508e4-b15a05c378`), after the fixes:
- `hb_cards.py --check`: up to date, 2 cards. The generator, the cards and this file are LF (0 CR).
- `lint-cards test-cases/Hillsbrad-Foothills`: 2 cards, 2 clean, 0 errors (teleport-floor: 2 points checked).
- `play --dry`: both cards resolve ("self-contained", precondition `lab=false`). Steps: rug 7, helcular 6 (one written by trt each).

| card | as built | after the fixes |
|---|---|---|
| hb-dusty-rug | **NO-GO** (F1: the step edges could put the deaths at t + 8.5 into Kneel's forbid or before Smoke's window; F2: the later steps were declared fails on rows instead of cannot judge) | **GO** for the first runs. C++: every step expected green. Rows: TurnIn declared (DR1), the rest cannot judge by the keg premise. |
| hb-helcular | **NO-GO** (F4: the `lab` read selected whatever `TargetNearestEnemy` found, maybe nothing; F5: Rise's window ended at the first leg's end; F6: HG1's place was one exact text) | **GO** for the first runs. C++: every step expected green. Rows: TurnIn declared, Rise and Again cannot judge. |

---

## 1. Findings and fixes

Old lines are in `hb_cards.py` at 446408067; the new text is in the regenerated file.

### F1 (high, hb-dusty-rug TurnIn, Kneel). The step edges sat too close to the events
Old 437-469. Kneel ended at `hold(t + 7.9)` polled every 0.5 s after a shot, so its mark could land at about t + 8.4. The smoke and the deaths come at t + 8.5 plus a server tick (the module's `timer < uiDiff` fires late, never early). A late mark puts the deaths in Kneel's `forbid hp- 2284` and the smoke before Smoke's window. TurnIn ended about 1.2 s after the reward by fixed waits (0.3 + 0.7 s after the dialog), close to the farmers' walk at t + 2.

Fix: the holds at the step edges poll every 0.1 s. TurnIn ends at t + 1.5 (mark `te`, the SHEET's DR2 window start). The Kneel shot is at t + 7.2 and the step ends at t + 7.6. Walk ends at 5 s and Smoke at 11 s, both polled every 0.1 s.

### F2 (medium, hb-dusty-rug, builder's deviation 2 rejected). Rows-world fails were declared where the SHEET says cannot judge
Old 494-497. `expect_fail` on i3 / w1 listed TurnIn, Walk, Smoke and Fade. SHEET 5.1 declares only TurnIn: the later steps have no event to judge on a rows world. A declared fail also hides a real C++-like run on rows.

Fix: Walk, Kneel, Smoke and Fade carry the premise `go+ 1729 state ` after `t` before `te`. That is the TurnIn's span, read through the judge's `owner_span`. `expect_fail` is `["TurnIn"]` on both rows worlds, the same as hb-helcular.

### F3 (medium, both cards). The quest-log read came 0.3 s after `GetQuestReward`
Old 440, 568, 602. The log may not have updated 0.3 s after the reward click, so Q2 / Q5 could read `q=open` on a good run.

Fix: the read is at t + 1.0 (a 0.1 s hold), and its window runs to t + 1.5. The same applies at t2.

### F4 (medium, hb-helcular Setup, builder's deviation 5). The `lab` read selected nothing definite
Old 539-541. `TargetNearestEnemy()` in a friendly graveyard may select nothing. The `.npc aiinfo` then answered for whatever the server selection was.

Fix: the `ai` mark and `.npc aiinfo` move to Again, with GM on, right after Helcular is picked and read present. That records his AI (EventAI). On a rows world nothing is selectable, so the read stays vacuous there, which `lab = false` accepts. A run cut before Again leaves the mark unreached; such a run is aborted anyway.

### F5 (medium, hb-helcular Rise). The window ended at the first leg's end
Old 584-591. Spawn to point 1 is 16.3 yd. At walk (2.5 yd/s) that is about 6.5 s, so the leg ends at about t + 7, later if the spawn cast holds him. Rise's window was s2 (about t + 3.5) to t + 8. That is enough only if a `move` line falls inside it.

Fix: Rise holds to t + 15 (mark `r15`), so the second leg's `move` (no wait at point 1) falls inside too. Again still starts its turn-in at t + 20.

### F6 (medium, hb-helcular TurnIn, builder's deviation 6). HG1's place was one exact text
Old 572. `seen 2433 hp 4706/4706 at -742.0 -621.2` failed on a 0.1 yd step of the create-block position.

Fix: HG1 is two clauses:
- existence: `seen 2433 hp 4706/4706 at `;
- the place: a `grid` (49 one-decimal `at x y ` texts within 0.3 yd of -742.0 -621.2) as `expect` plus `any`, the Windhorn Canyon form.

### F7 (low, hb-dusty-rug TurnIn, Smoke). The keg's place was not read
The keg is at 0.437117 -942.794 (`gob`) and prints as `0.4 -942.8`, far from a rounding edge. The smoke is summoned at the keg's x y.

Fix: DR1 and DR4 expect `go+ 1729|1730 state 1 at 0.4 -942.8 `, with `any` alternatives for states 0, 2 and `?`. The unknown state word no longer stops the place read.

### F8 (low, hb-dusty-rug). The three-farmer counts counted lines, not farmers
Fix: `per_unit = true` on the Setup's `seen 2284 hp 95/95` premise, on Walk's `move 2284 ` and on Smoke's `hp- 2284 0/95`, each `min = 3`. One farmer's three moves no longer pass DR2.

### F9 (low, hb-dusty-rug). The timeout did not hold a rerun's farmer wait
Old 409, 733. The card timeout was 410 s (`timeout_of(200)`). The Setup could wait up to 340 s for the respawn, and the event takes about 135 s after that.

Fix: the farmer wait is 320 s (`every = 2`, `max = 160`). `add` takes a `timeout` override, and the rug's is `timeout_of(200 + 320)` = 830 s. The duration class still comes from `est` (200 s, "m").

### F10 (low, both cards). "The item is taken" was claimed and not read
Fix: a bag scan, `trtcount` (benilla has no `GetItemCount`), in the Lua helpers:
- Setup premise: `hb item=held` for 3520 / 3710, stored as `trtN0`;
- after the reward: `hb item=taken` when the count is below `trtN0`. It is relative, so a leftover item does not break it.

The second turn-in in Again does not repeat the item read.

### F11 (low, hb-helcular). HG3 had a gap, and the Cleanup's premises read the mode
TurnIn did not forbid `gone 2433`. The Cleanup's premises (`hb clean=found`, wire `gone 2433`) are cannot judge on a rows world.

Fix:
- TurnIn forbids `gone 2433` from `t` to `ye`.
- The Cleanup re-picks after the delete and reads `hb hel=absent`. It is one premise and holds on both worlds.

### F12 (low, both cards). Text
- `trash_why`: the nearest Southshore guards stand 49.6 to 57.1 yd off the grave (SHEET), not "50 yd or more".
- The header says why `depends` has no rows file: R1 is not written yet, and its dated update joins `depends` when it lands.
- The rug's header: the farmers' stop (DR2) is read by eyes in the Smoke shot, and the Smoke shot's quote names it. The keg's place is read now (F7). Helcular's leg ends stay uncovered.
- The `ClearTarget` comments now say what it does: the client target goes, and the server selection stays (a GO click names its object).

## 2. The builder's deviations

1. **Windows anchored inside each step.** Accepted. The judge cuts a mark's window at its owner step's end, so this is the only form that reads what it claims. The edges were too tight, though (F1, F3).
2. **expect_fail lists.** The rug's is rejected (F2): TurnIn only, the rest cannot judge by the keg premise. The helcular's is accepted.
3. **`trash = "n/a"`.** Accepted: the parser takes "clear", "keep" or "n/a" with a `trash_why`, and nothing hostile stands within reach. The reason's text was corrected (F12).
4. **No rows entry in `depends`.** Accepted: no rows file exists yet (the Swamp cards did the same). The header now says so (F12).
5. **`TargetNearestEnemy` before `.npc aiinfo`.** Fixed (F4).
6. **Not covered.**
   - The keg's place is now read (F7).
   - The farmers' 2 yd stop is read by eyes in the Smoke shot.
   - HG1's place is read tolerantly (F6).
   - Helcular's first leg end stays a lab point. The `move` line's gait word is unknown, and its end is not bounded by text; a grid would need 4 gait words times 49 points before the lab records the form.

## 3. Checked and sound

- **Lead faction line.** Orko, Horde, alone, with the reasons: the quests are Horde only, the rug stands in Tarren Mill, and Helcular is friendly to the Horde.
- **gaps-checklist pitfalls.**
  - There is no `GetItemCount` (a bag scan), no `.modify hp`, no `CheckInteractDistance` and no Lua movement.
  - There is no fight, so no melee hold is needed.
  - `ClearTarget` is followed only by GO clicks, which name their object.
- **Plays like a player.** Both turn-ins are a right-click on the game object and its quest dialog, with GM off. GM is used only for the hop, god mode, the quest FALLBACKs, the reads, and the leftover removal.
- **Every check can fail.**
  - Each expect names a line that a broken module or a rows world does not write.
  - Each forbid names a line that a broken module would write.
  - The item and quest reads print a distinct failing word (`kept`, `open`).
- **Console.** `forbid_err` is on every step from s0.
- **Floor.** The two hops are in `hb_floor.tsv` (the grave lifted to z 19.87 over terrain 19.618, the rug at 62.19), and the lint checks them. The `here` premise compares against 18.62; |dz| is about 1.25 yd, under 3.
- **The module's timers.** Walk at +2 s, kneel at +6.5, smoke and deaths at +8.5, idle at +28.5; keg 120 s (`SetRespawnTime(120)` + `Refresh`), smoke 120 s from +8.5. The windows hold them with late ticks.
- **HG2.** `seen` prints at the first look only per guid, so the GM toggles in Again do not trip the `forbid seen 2433`; a second Helcular would be a new guid.
- **Task ids.** There are none in the generator's comments (grep).

## 4. Left open for the first runs (SHEET 7)

**The game objects:**
- whether the rug's and the grave's quest dialogs open on the click and reach the reward panel (`trtturnin`);
- the `go+` state word and the x y of the keg and the smoke (F7 reads `0.4 -942.8`);
- whether the keg's hide at t + 120 and the smoke's at t + 128.5 arrive as `go-` lines, and not as `go~`.

**The farmers:**
- their gait word and stopping places at the keg;
- whether the kneel shows in the shot at t + 7.2;
- whether the deaths print as `hp- 2284 0/95`.

**Helcular:**
- the `seen` place (F6's grid) and his gait on the legs (the data for a future HR2 end-point read);
- whether `spell 3390 by 2433` is the cast's wire form;
- whether his yells reach the client's monster-yell record;
- whether the Southshore guards react to him;
- whether `.npc delete` removes a summon.

**Commands and setup:**
- whether `.quest complete 553` gives the rod 3710;
- what `.npc aiinfo` with GM on prints for Helcular;
- whether a Winter Reveler or another event NPC stands in the shots.

## 5. Running split

One file per card. Each card runs on a C++ world (i1 / i2 / w2) and on a rows world (i3 / w1), four runs in all. Per world, run them one after the other, either order:
1. hb-dusty-rug: about 3.5 min (est 200 s). A rerun within 5 min of the last waits up to 320 s for the farmers' respawn; the timeout is 830 s.
2. hb-helcular: about 1.5 min (est 100 s). The Cleanup removes Helcular; a stopped run's leftover is removed by the next Setup.

Do not run between 02:00 and 03:00 (event 152).
