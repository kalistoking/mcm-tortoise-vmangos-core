# Dustwallow Marsh card review (tc/dt-review from 1c8661c86), 2026-11-16

Scope: the nine cards built by `test-cases/Dustwallow-Marsh/dt_cards.py`: dt-sentry, dt-jaina-talk, dt-jaina-fight,
dt-stinky, dt-stinky-horde, dt-stinky-lost, dt-tabetha, dt-emberstrife, dt-balos.

The review checked them against:
- SHEET.md: the rows W, TV, JA, ST, TB, EM, BJ, the D table, the card plan 5, the open checks 6, the defects in 8.2, R1 and
  DECISIONS 1-8.
- The module's C++ on fork/1181dev (`dm`: `modules/mod-zone-dustwallow-marsh/src/dustwallow_marsh.cpp`), and the core it calls:
  `ScriptedEscortAI.cpp`, `Player.cpp` (`PrepareQuestMenu`, `SendPreparedQuest`, `CanCompleteQuest`, `CanRewardQuest`),
  `GossipDef.cpp` (`SendQuestGiverRequestItems`), `QuestHandler.cpp`, `Commands.cpp` and `Creature.cpp`.
- `script_waypoint` 4880, and the quest and spawn rows in `sql/`.
- The judge and runner rules: marks, windows, `until` against `wait_for`, premises, `click`, and `expect_fail`.

There was no DB access, no lab run, no game client and no sub-agent. The fixes are in the generator only, and the cards were
regenerated from it. Two SHEET lines that named the wrong frame for 1267 were corrected in the same commit.

The rule applied: `expect_fail` goes only on i3 / w1. Where a card meets a module defect of SHEET 8.2, a step judges the
FIXED behaviour. That step is red on C++ until the fix lands, is named in the prose as an open fix, and is never
expect-failed on a C++ world.

**Note on the brief.** The brief's list of module defects (ooze merge 1, Simone 4, Ringo 6, Seductress 7636 7, trigger
cooldown 8, crash-class raw pointers 2/3/5) belongs to another zone's SHEET. This review applies the rule to this SHEET's
8.2 instead:
- 1, Tervosh's search around the player;
- 2, Balos' timer wrap;
- 3, Balos never re-targets or evades;
- 4, the autograph option is hidden on the prepared-quest branch;
- 5, Stinky's faction is set before a refused Start;
- 6, the surge event is once per Tabetha;
- 7-10 are trivial and 11 is doc.

8.2 says no timer keeps a raw pointer, so there is no crash-class item here.

## Tool checks after the fixes

- **Generator.** `dt_cards.py`, then `--check`: up to date, 9 cards. The generator has 0 CR (LF only).
- **Lint.** `lint-cards test-cases/Dustwallow-Marsh`: 9 cards, 9 clean, 0 errors. lua-syntax 0, window-owner-cut 0,
  window-owner-maybe 0. teleport-floor checked 12 points. The 2 unchecked hops are the two `.go creature 7895` hops: Jaina has
  movement_type 1 and wander 1.5, so the server uses her live spot. Both cards read the place after the hop (`here`, 15 yd,
  |dz| < 3) as a premise, so this is accepted.
- **Dry play.** `play --dry` with the 0.2.1-787508e4-b15a05c378 dist release: all nine cards say "ok: the card resolves and is
  self-contained".
- **Window check by hand.** A script went over every check, and each window was then read by hand:
  - Every `after` / `before` mark is set in the check's own step, with no window reversed, except four premises. Balos Low
    reads `fb` (set in Fight); Stinky's Plant and End read `mv` (set in Walk). Each reads a fact settled in an earlier step,
    and as premises they only turn the step to cannot-judge. The lint accepts them, so they are proven right.
  - Every chat forbid has a `.gps` or `.quest status` reply inside its window.
  - Both `wait_for` texts ("X: " of `.gps`, "npcFlags: " of `.npc info`) are printed on both modes.

## Per card

| card | as built | after the fixes |
|---|---|---|
| dt-sentry | GO | **GO** |
| dt-jaina-talk | **NO-GO**: Hello2 judged a detail frame the core never sends for 1267; Hello2b could never take 1267 (F1, F2) | **GO**; Hello2b red on C++ until item 4 is fixed |
| dt-jaina-fight | GO | **GO** |
| dt-stinky | **NO-GO**: End's `gone 4880` window opened after point 24 (F3) | **GO** |
| dt-stinky-horde | **NO-GO**: the same (F3); confusing rows prose (F6) | **GO** |
| dt-stinky-lost | GO | **GO** |
| dt-tabetha | GO | **GO** |
| dt-emberstrife | **NO-GO**: the cleanup `.die` hit One, because the `.gps` probe left him selected (F4) | **GO** |
| dt-balos | **NO-GO** as written: item 3 claimed but not judged; item 2 unnamed; `.damage` ungated on rows (F5) | **GO**; Back red on C++ while item 2's wrap bites |

## Findings and fixes

**F1 (dt-jaina-talk Hello2, major).** 1267 has Method 0, so it is auto-complete (`QuestDef.h:279`, quest row in
`20260507165648_world.sql`; no later update changes Method).
- `PrepareQuestMenu` lists it as DIALOG_STATUS_REWARD_REP (`pl:14497`). `SendPreparedQuest` with that single item calls
  `SendQuestGiverRequestItems`. 1267 has no items and can be rewarded, so the core skips to `SendQuestGiverOfferReward`
  (`GossipDef.cpp:783`).
- The client therefore shows the reward frame (the progress frame if a check fails), never the detail frame.
- **Fix:** Hello2 judges `dt frame=reward [` or `dt frame=progress [`. The quote says why.

**F2 (dt-jaina-talk Hello2b, major).** The old step had three faults:
- It used the accept helper, which takes only available quests or the detail panel. The unfixed module sends the reward frame, and
  the fixed one lists 1267 as completable, which benilla may put in the active list. So the accept could never be pressed.
- The judged list form `frame=gossip [The Missing Diplomat]` assumed the available list.
- `[COMPLETE] - Rewarded: No` is false after a turn-in.

**Fix:**
- The loop plays the turn-in helper first, then the accept helper, so the gossip active entry, progress and reward frames, or the gossip
  available entry, details and Accept all work.
- The list is judged as `frame=gossip ` plus the title substring, in the one-line window.
- The status is judged as `Quest ID: 1267 - [COMPLETE]`. Hello3 needs only COMPLETE (`dm:390`); whether it is rewarded is
  recorded.
- The prose and the SHEET's JA2 row and plan step 2 are corrected.

**F3 (dt-stinky, dt-stinky-horde: End's `gone`).** The path at 2.5 yd/s (`swp` 4880) gives:
- point 8 at about a + 72;
- point 16 at about a + 129, with its says at + 3 and + 4 s;
- point 18 at about a + 144, with the plant's `gone` at + 1 s and the say at + 2 s;
- point 24 (the end, then `DisappearAndDie`) at about a + 187.

Plant ran on the clock to a + 196, so End started after the escort was gone. ST11's `gone 4880`, judged from End's start,
fell outside its window.

**Fix:** Plant ends 1 s after the say of point 18. It also ends 25 s after the second say of point 16 if that say is missed,
and at a + 196 at the latest. End now starts about 40 s before point 24. The plant's `gone` is judged from Plant's start to
its new end mark `pl`.

**F4 (dt-emberstrife End).** Low ends with the `.gps` probe, which selects One. End's `.die` acts on the server selection,
so it struck One, not Emberstrife.

**Fix:** End selects Emberstrife by name, and sends `.die` only when he is the target. The result is recorded.

**F5 (dt-balos).** Four faults:
- **Item 3 is not judged.** No clause makes Balos lose his victim: the lone lead stays in reach under god mode, and no player
  way in one card does it. The prose now names item 3 as an open fix that no step meets.
- **Item 2 is player-visible.** A tick longer than the remainder wraps the timer, so Balos stays friendly. Back's
  `gone 5089` in d + 85..d + 100 judges the FIXED timer. It is now named as an open fix, red on C++ when the wrap bites, and
  item 2 is added to the shared prose.
- **The `.damage` was ungated.** It now fires only after a blow of One's named Balos. A friendly Balos on rows is never hit,
  so Talk stays the plain accept that is green on both modes.
- **Cleanup.** The card ends with `.gm on`: he respawns hostile beside One (SHEET 7.6).

**F6 (dt-stinky-horde prose).** "ST10 and ST11 are red there by D8, and are not expect-failed for that reason" now reads:
"would be red there by D8, and the premise makes them cannot judge, so they are not listed".

**F7 (shared prose, every card).** Item 2 is added to the list of fixes. The sentence on crash-class defects ("fixed by
guids") is replaced: SHEET 8.2 names none here, and the trivial and doc items 7-11 stay notes.

## Coverage and modes

- **M rows.** Every M row of SHEET 8.1 is judged in its card's step:
  - W2 in each Setup;
  - TV1-3, 5, 7, 8, 12, 13 in dt-sentry;
  - JA1-5 in dt-jaina-talk, JA7 and JA9 in dt-jaina-fight;
  - ST1-4, 6-9, 11 in dt-stinky, ST10 in dt-stinky-horde, ST13 in dt-stinky-lost;
  - TB1 in dt-tabetha;
  - EM1-3 in dt-emberstrife;
  - BJ1, 3-7 in dt-balos.
- **expect_fail (i3 / w1 only).** Every later rows step either is listed or has a failing premise:
  - dt-sentry lists In, Reward and Wait. GM and Accept are equal on both modes. Reward's FALLBACK hop keeps the click from
    stopping the run.
  - dt-jaina-talk lists all six steps. After F2, the rows gossip list takes 1267 through the same loop.
  - dt-stinky and dt-stinky-horde list Accept. Walk, Plant and End are cannot-judge by `mv`.
  - dt-stinky-lost lists Accept, Away and Back.
  - dt-tabetha lists Read.
  - dt-emberstrife lists Fight and Low.
  - dt-balos lists Fight, Low and Back. Low is cannot-judge by `fb`, and Talk is green on both.
- **Module fixes judged** (red on C++ until each lands):
  - item 4: dt-jaina-talk Hello2b (the page "I welcome you to Theramore", `frame=gossip`, 1267 listed, the option "rather
    silly");
  - item 2: dt-balos Back (`gone 5089` in d + 85..d + 100).
- **Module fixes in prose only** (no player way in one card): item 1 (dt-sentry), item 3 (dt-balos), item 5 (the Stinky
  cards) and item 6 (dt-tabetha). DECISIONS 3 (ST14, the group test, a core change) stays open.

## Windows by hand

- **dt-sentry.**
  - Tervosh starts in MDQP_ARRIVE (`dm:87-90`). He casts 7141 at summon + 1, salutes at + 3, casts 7077 at + 63
    (TERVOSH_SPAWN_DURATION from the salute) and is unsummoned at + 65.
  - The summon comes about 0.7-2 s before the arrival at spot B, so 7141 falls in x0..x4, and 7077 and `gone` fall at about
    x + 61..x + 64.3, inside x + 58..x + 72.
  - Spot B is 4.1 yd from the trigger centre, inside its 9 yd. Spot R is a walk target, needs no floor row, and is 2.9 yd
    from the summon point. The Theramore Tervosh (the same entry) is far out of sight of the GM step's forbid.
- **dt-jaina-talk.** Each dialog read sits between its own marks. Hello3 needs only 1267 COMPLETE.
- **dt-jaina-fight.**
  - The spell timer starts at 3 s, and the special at 15 s with one water elemental at most (`dm:300-336`), so the Teleport
    comes by about 35 s of combat. The windows to f21 and f75 hold.
  - The melee hold is released at f + 5 by design, so no hold walks Orko back after the Teleport. Her casts need only her
    victim, and god mode stays on.
- **dt-stinky.** The says use the accept's clock windows, which agree with the path times above. `move 4880 walk to` is
  within 10 s of the accept.
- **dt-stinky-lost.** Spot L is far beyond 100 yd: 150 yd in 2D, and z 147 against 35. Back runs from b0, after GM off and
  2 s, to b8, which is about a + 42, long before the 180 s respawn.
- **dt-tabetha.** A 60 s tick falls inside 62 s.
- **dt-emberstrife.**
  - Cleave comes every 6-8 s and Flame Breath every 8-12 s, from the combat start; their windows are f..f + 15 and
    f..f + 20.
  - Frenzy comes at the first update below 60 % (timer 0 at Reset), inside h..h + 5.
- **dt-balos.**
  - The surrender comes at the first update at 20 % or lower. The say is read at d3, `.npc info` at about d + 3.5, and
    blows after d + 3.5 at d + 15. The forbid runs d4..d15.
  - The walk home is read once by `.gps` at d + 20. The accept comes at d + 22, inside the friendly window.
  - `gone` falls in d + 85..d + 100, the reset 90 s after the surrender. `DisappearAndDie` sends a destroy, so the client
    logs `gone`.

## Open points of the builder

- **Card ids.** The ids are `dt-`. No stale `dm-` card id is left; the SHEET's `dm-rows` is a rows package name, not a card.
  Rename it `dt-rows` when R1 is built, to keep clear of the Deadmines prefix (a note).
- **Spots.** Spot L and spot B are accepted. Spot A and spot L have floor rows (10.35, 146.96). Spot B and spot R are walk
  targets, not hops.
- **Hello2b and the Teleport window.** Hello2b is accepted with F2. The Teleport window f0..f75 and the release at f + 5 are
  accepted.
- **The Stinky windows.** The clock windows for the says are accepted: the record is Lua, and no `.gps` can judge a say. The
  plant and end `gone`s are wire windows, now with F3.
- **Other windows.** The Sentry windows on x0 / x4, Emberstrife's `.go creature` and his 55 %, and Balos' place at d + 20
  are accepted.
- **dt-stinky-lost Back.** The window after the hop home, GM off and 2 s is accepted.
- **ORDER ON ONE WORLD.** These lines are accepted: sentry 80 s (the show ends at summon + 65), balos 120 s,
  Stinky 200 s. Emberstrife is a corpse for 1200 s after `.die`.
- **`.aoedamage`.** It hits only the lead's valid targets: Stinky at rest is faction 35 and on the escort 113, both friendly.
  No card has a `.aoedamage` where the trash is `n/a`. Balos and Jaina have none.
- **quests_rewarded.** These cover the chains: 1264 for 1265, 1324 for 1267, 1286 for 1287. 558 comes in by `.quest add`,
  which does not check its prerequisite 4822.
- **Lead factions** match DECISIONS 1: One on six cards, Orko on dt-jaina-fight, dt-stinky-horde and dt-emberstrife.

## Open for the lab

- The frame benilla shows for 1267 in Hello2 (reward or progress), and the list it puts 1267 in on the gossip frame (both
  are recorded).
- Whether 1287 is COMPLETE right after the accept (no objective, no event flag assumed).
- All benilla texts (the says, pages and options) are judged by substring.
- Stinky's real path time with fights, against the a + 196 cap.
- Jaina's live spot after the hop.
- The `.die` on Emberstrife under GM.

## Second review, 2026-11-16: the cards brought up to the rows package and the merged module fixes

**Verdict: GO** after one prose fix. Tool checks after the fix: `dt_cards.py --check` up to date (9 cards), `lint-cards` 0 errors, `play --dry` of
dt-jaina-talk resolves. The module is read at fork/1181dev (`src/dustwallow_marsh.cpp`, the merged fix).

Findings:

- **dt-stinky-lost, Away.** The old premise wanted a move line inside the away window; i1-20261116-011528 has Stinky's only walk line about 2 s after the
  accept and none later, so it could not be judged. The premise now reads his last move line by the arrival (`latest`), which is that walk on both modes
  (the rows walk him too). Accepted.
- **The order line.** w2-20261116-011607 shows Hello2 with no frame while dt-jaina-fight ran beside it on the same world (w2-20261116-011629), so the
  line is right. **Fix:** dt-jaina-talk's own header now says the same (right after dt-jaina-fight, never beside it), as dt-jaina-fight's already did.
- **The AI premise.** The rows package sets the ai_name of every scripted unit the cards read to EventAI, so `CreatureEventAI` on rows is right. Accepted.
- **Items 2 and 4.** Hello2b follows the autograph option and the branch on quest 558 (`fix:414-426`); Balos's Back step reads his reset timer as
  compared before it is lowered (`fix:938-944`). Both are in the merged module, so expected green on both modes. Accepted.
- **The expect_fail.** Only Hello2 of dt-jaina-talk on i3 / w1, with its reason in the step's quote and the header: no gossip row can send the prepared
  quest window. None on a C++ world.
- **Windows.** The changed clauses' marks lie in their steps; no wait_for waits on a line one mode never writes.

Reruns: all nine cards on a C++ world and on a rows world, first dt-stinky-lost, dt-jaina-talk (not beside dt-jaina-fight) and dt-balos.
