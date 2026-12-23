# Moonwhisper Coast card review (tc/mw-cards from d5734ca5e), 2026-11-14

Scope: the two cards built by `test-cases/Moonwhisper-Coast/mw_cards.py`:
- mw-caravans (Orko): Setup, Accept, Site 1, Site 2, Site 3, Turn-in, Clean;
- mw-celebration (Orko): Setup, Accept, Farewell, Turn-in, Clean.

They were checked against:
- SHEET.md (all sections: the mechanic rows W*, CV*, CE*, the plan 5 / 5.1 with its expect_fail table, the DECISIONS, the module defects of 8.2 and the lab points);
- the module's C++ (`fork/1181dev:modules/mod-zone-moonwhisper-coast/src/moonwhisper_coast.cpp`: `StartEvent`, `UpdateAI` phases 1-10, `SpawnCelebrators`, the ancestor's lines, `RestoreStarstrider`, `FinishEvent`, the caravan trigger and tick handlers);
- the core: `Commands.cpp` (`.quest status` with its chain lines and the selected player, `.trigger active` string 361 and its 3D `IsPointInAreaTriggerZone`, `.npc aiinfo` string 1505, `.npc info` string 539, `.aoedamage` by `AnyAoETargetUnitInObjectRangeCheck`), and `CreatureAISelector` (the script's AI, then `ai_name`, then guard / critter, then the permit: the rows class list);
- the judge and the runner in `crates/trt/src/testrun/`: judge.rs (`MARK_LEAD_MS`, `owner_span`, `per_unit` / `per_caster`), timeline.rs (the click verdicts at 4692-4745, the step bound `over_bound` at 3204), card.rs (`until`, `wait_for`, `walk_to`);
- benilla's click cursor (`SERVICE_RANGE_SQ` 30.864, so a click reaches 5.56 yd and does not walk in; a friendly unit with npc flags 0 gives the plain pointer);
- the floor tool (`vmapfloor point`) for the new watch spot;
- the Winterspring, Westfall and Searing Gorge reviews and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards and the floor table were regenerated from it.

Tool checks, after the fixes:
- `mw_cards.py`, then `mw_cards.py --check`: up to date, 2 cards. The generator, the floor table and the cards are LF (0 CR).
- `lint-cards test-cases/Moonwhisper-Coast`: 2 cards, 2 clean, 0 errors (teleport-floor: 7 points checked; 4 `.go creature` hops not in the base dump, not checked, as expected).
- `play --dry` (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`): both "ok: the card resolves and is self-contained".

| card | as built | after the fixes |
|---|---|---|
| mw-caravans | **GO** (F5: Site 1's clear may miss the wandering Harbinger, then the step is cannot-judge) | **GO** |
| mw-celebration | **NO-GO**. F1: the CE3 click at k + 3 is a click error that stops the C++ run. F2: every click on Starstrider is out of reach from the watch spot, on both worlds. F3: f0 is not k + 31. F4: Farewell outruns its bound on rows, so Turn-in never runs. | **GO** for the first runs, with the lab points of section 3 |

---

## 1. Findings and fixes

### F1 (blocker, mw-celebration Accept, C++ world). The CE3 click stopped the run

As built, Accept clicked Starstrider at k + 3 and read the dialog frame twice ("mw frame=none", min 2).
- `StartEvent` sets his npc flags to 0 synchronously at the accept (`mw:140`). He is friendly, so benilla's cursor over him is the plain pointer and the click verdict is NoAction.
- timeline.rs (4692-4745) treats every click verdict but Acted as an error ("nothing to do: no service on ..."), and the run stops. This is the precedent in the Winterspring review (Artorius's flags) and the Searing Gorge review (a non-acted click ends the run as aborted).
- So the C++ run, the one world where the event plays, would end at k + 3 with nothing of Accept, Farewell or Turn-in judged.

Fix (mw_cards.py:697-699, 717-722):
- No click at k + 3. Orko re-picks Starstrider, and `.npc info` is read at k + 3 (ni .. nie).
- CE3 is now `npcFlags: 0.` in ni .. nie (string 539 prints the flags on their own line). `Entry: 63083.` in the same window is the premise, so a wrong selection is cannot-judge.
- The frame reads and the close helper are gone. The header says CE3 is the server's read.

### F2 (blocker, mw-celebration Accept and Turn-in, both worlds). The watch spot was out of a click's reach

As built, the watch spot was (8341.0, -5309.0), 9.8 yd south-east of Starstrider. Accept's first click and Turn-in's click are made from there.
- A click reaches 5.56 yd (benilla `SERVICE_RANGE_SQ` 30.864) and does not walk in, so both clicks are OutOfRange. That stops the run on both worlds (the Westfall review's F6).
- The Setup's place premise allowed 15 yd, so it did not catch this.

Fix (mw_cards.py:297-307, 670, 676):
- WATCH is (8336.2, -5299.9), 3.4 yd north-east of him. The assert range is now 3.0-3.8 yd.
- The eight summon points are all west of him (x 8307-8322), so the spot is still outside the ring. The ancestor's point is 8.9 yd away.
- The first candidate, 3 yd south-east, stands on a model's surface at z 47.39, 0.7 yd above the terrain (vmapfloor). The chosen spot is bare terrain (floor 46.59, no vmap surface), and that surface is 1.5 yd south of it. The floor row was fetched by the generator, and the stale row went.
- The Setup's place premise is now 5 yd of his spawn. The texts (setup_reason, the hop comment, the header) say 3.4 yd.

### F3 (major, mw-celebration Farewell). The anchor f0 was not k + 31

As built, Farewell began with `hold_k(31, mk="f0")`. But Accept itself holds to k + 31 and then reads five lines, so it ends at about k + 35 .. k + 38.
- The `until` is true at its first poll, so f0 was the step's start: k + 35 .. k + 38, not k + 31.
- CE13's window `f0+95 within 22` then ran k + 130 .. k + 155 at best, and k + 133 .. k + 155 at worst. The ancestor's despawn is a1 + 116, so k + 129 .. k + 144 (a1 is k + 13 .. k + 28). An early event's despawn fell before the window.
- CE14 moved the same way.

Fix (mw_cards.py:746-747, 758-759, 768-773):
- f0 is `hold_k(45)`, later than Accept's end.
- A premise read follows at once: "mw f0 ok" when f0 is within 1.5 s of k + 45.
- CE13 is `f0+81 within 22` (k + 126 .. k + 148), and CE14 is `f0+82 within 30` (k + 127 .. k + 157). These are the sheet's ranges, now in f0.
- The header says f0 = k + 45.

### F4 (major, mw-celebration Farewell, rows world). The two shot waits outran the step's bound

On rows there is no ancestor line, so trtA1 stays nil.
- Each of the y1 and y2 `until`s ran to its max, 300 polls at 0.5 s, so 150 s each.
- 300 s is more than Farewell's 240 s timeout, and a step that runs past its bound stops the run (timeline.rs:3204, `over_bound`).
- So Turn-in, which the card declares green on rows, and Clean never ran. A rows run left 42085 in the log for the next run.

Fix (mw_cards.py:749-752): each wait falls back to a1's latest time when trtA1 is nil.
- y1 waits until k + 78.
- y2 waits until k + 134.
- Farewell on rows now ends at about k + 160, like on C++.

### F5 (minor, mw-caravans Site 1). The clear's radius missed a wanderer

The clear ran `.aoedamage 10000 35` from the first caravan's point, and the premise needs at least 3 deaths.
- The Harbinger 2595942 spawns 31.4 yd from the point and wanders 5 yd, so it can stand 36.4 yd off.
- If it stood outside r 35, only 2 died, the premise failed, and Site 1 was cannot-judge.

Fix (mw_cards.py:301, 479, 555, 565): Site 1's radius is 40 yd. `.aoedamage` only hits valid attack targets, and the 35-40 yd band adds no friendly unit.

---

## 2. The builder's deviations

1. **Gather and Ancestor merged into Accept.** Accepted. Every window of the event hangs on k. The judge cuts a window at the end of the step that owns its after-mark (`owner_span`), so the windows must sit in the step that sets k.
2. **Farewell re-anchored on f0.** Accepted, with the anchor fixed (F3): f0 = k + 45, its lag a premise.
3. **The clears from the site's centre, then a hop to the walk-in spot.** Accepted. The SHEET names the centre itself, and a clear from the walk-in spot 20 yd off would miss the far side. Site 1's radius was raised (F5).
4. **The credit windows end on the last board read.** Accepted. The window opens on the mark before the player's walk and ends on the last poll's end mark, so it lies inside its step.
5. **`.trigger active` as a premise.** Accepted. String 361 prints "[Trigger N]", and the server tests the point in 3D, so it proves Orko stood inside 5660 / 5661 when the credit was due.
6. **Texts judged by kind and speaker only.** Accepted. The texts are unverified client strings, and the module's lines are random picks (the celebrators) or fixed ids. Kind, speaker and timing measure the script, and the texts are recorded.
7. **No chat forbid for CE22.** Accepted. A second `StartScript` yell would come within the same second, so CE22 is the Lua exactly-one count in k - 1 .. k + 6. The record's liveness (the `.gps` reply reached it) is the premise, so a silent record is cannot-judge, not green.
8. **CE12 (the bow) eyes only.** Accepted. A one-shot emote has no reliable wire line in today's log, so the bow is shot y2 at a1 + 106, and the wire line is a lab point.
9. **The expect_fail tables.** Accepted. They match SHEET 5.1 after the step merge:
   - mw-caravans: Site 1-3 on i3 and w1 (no credit rows);
   - mw-celebration: Accept and Farewell on i3 and w1 (no `quest_start_scripts` 42085, and the flags are never removed).
   - Turn-in is not expect-failed on either card. 41970's turn-in click acts on rows (Torgan keeps his flags), and the Sites' credits are its premise, so it is cannot-judge there. 42085 is complete at once (module defect 1), so it is green on rows. With F4 it now runs on rows.

Other checks:
- The W2 class list is AggressorAI, ReactorAI and CreatureEventAI. `CreatureAISelector` gives AggressorAI to a hostile-capable creature with no script and no `ai_name`, so the rows class is in the list.
- `status_read` selects Orko (SELF) before `.quest status`, which reads the selected player.
- Torgan's clicks come after `.go creature` with the gossip flag, inside a click's reach. The Starstrider clicks are now in reach too (F2).
- `per_unit` is only used on single-entry lines, where the last guid is the unit. No `per_caster` is used.
- No `when` clauses are used, so no step is all n/a.
- Every window lies inside its owning step, f0's windows included.
- Tama'an's 9448 hp is under the clear's 10000.
- CE5, CE8 and CE9 hold their margins:
  - CE5, eight `seen 63093` in k .. k + 17;
  - CE8, k + 7 .. k + 26;
  - CE9, k + 8 .. k + 27.
- No death is read by name: the clears are read on the wire (`hp- <entry> 0/`, per unit). No Lua `.damage` and no FollowUnit on a hostile are used.

## 3. Open for the lab

1. mw-celebration: the clicks from the watch spot (3.4 yd), the accept and the turn-in. Starstrider should not move during the event (he is made passive, and `UpdateAI` gives him no movement).
2. mw-celebration: the `.npc info` read at k + 3, "npcFlags: 0." on C++, and the lag premise "mw f0 ok".
3. Both cards: the rows AI class from `.npc aiinfo` (expected AggressorAI).
4. mw-caravans: the trigger latch on the hops. The GM walk-in with no credit, then the player's walk-in, each reads `.trigger active`, so check that the hop to S1 / S2 / S3 does not fire the trigger first.
5. Both cards: the texts and the speakers in the monster-line record (SHEET lab point 2).
6. mw-celebration: whether the bow (CE12) has a wire line. If it does, it can be judged.
7. Both cards: `GetQuestReward(1)` on a quest with no choice items (41970) takes the reward.
8. mw-caravans: whether `.aoedamage` with GM on kills each site's list (at least 3, 3 and 8 deaths), Site 1's Harbinger at r 40 included.
