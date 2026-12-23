# Mirage Raceway card review (tc/mr-cards at ef1afd427, on tc/cards-new-way a7959a821), 2026-11-21

Scope: the three cards built by `test-cases/Mirage-Raceway/mr_cards.py`: mr-test-race (One: Setup, Book, Race, Turn-in,
Restore), mr-real-race (One and Two: Setup, Pages, Book, Race, Turn-in, Restore) and mr-real-abandon (One and Two: Setup, Far,
Rebook, Death, Restore).

It was checked against:
- SHEET.md (section 1 rows, the D table, the party, plan 5 / 5.1, the open checks, the run notes, defects 8.2, DECISIONS 1-5),
  with the decisions in force over its defaults (rows equal the C++; items 1-5 and 7 plus the 50316 start script judged FIXED);
- the module at fork/1181dev (`event_mirage_raceway.cpp`): StartRace (the car, NearLandTo at y +-2, root 20548, THREE, the
  countdown timer 3000 with an index never reset), the countdown (TWO at +1 s, ONE at +2 s, BEGUN at +3 s), EndRace (the
  yell, the credit to every racer still in a car, the cars and root removed), the manager's update (a missing or dead racer ends
  the race silently, a racer without a car is "cancelled", the win), the crystal (15 yd, DestroyForPlayer), the speed-up (5 yd,
  6600, DestroyForPlayer), the sheep (3 yd, 6601, 5162, despawn; a summoned creature) and Daisy's and Dolores's gossip;
- the core's GM commands (`.quest add/complete/remove/status <id> [name]`, `.quest status`'s line `Quest ID: %u - [%s] -
  Rewarded: %s (...)`, `.additem <id> -1` on the selection, `.revive [name]`, `.npc aiinfo`'s `AIName:`);
- the bots at tortoisebots/dev: `GossipHelloAction.cpp`, the chat command `talk`, `.bot command`;
- the runner (read only): the wire lines (`go+` / `go-` for objects, `seen` / `gone` for creatures, `aura+ player <id>` for
  One), `when` (read in the clause's own window; a step whose guarded clauses are all n/a cannot be judged), `expect_fail`, and
  `[setup]` (it applies to the lead only).

## Verdicts

| Card | Verdict |
|---|---|
| mr-test-race | **GO** after fixes 2-7 and 12 |
| mr-real-race | **GO** after fixes 1, 4, 5, 7, 8, 9 and 11; the lab proves the bot's join and the lap time first |
| mr-real-abandon | **GO** after fixes 1, 4, 10 and 11; the lab proves the bot's join first |

## The second seat (proved from the code)

**The builder's claim is wrong: a bot can book on today's C++.**
- `GossipHelloAction::Execute` returns early only when `GetGossipMenuItemsMapBounds(gossip_menu_id)` is empty.
- Daisy's gossip_menu_id is 0, and the base dump holds 16 `gossip_menu_option` rows with menu_id 0. `LoadGossipMenuItems` keeps
  them, so the check passes.
- With an empty parameter, the chat command `talk` runs `HandleGossipHelloOpcode` on the selection of the requester (One). That
  is the module's own `GossipHello_npc_daisy`. The bot then whispers the page back to One as `[1] I'll join the Goblin's Team.`.
- `talk 1` runs `ProcessGossip(0)`, which is `HandleGossipSelectOptionOpcode` and so `GossipSelect_npc_daisy`: the join.
- The conditions are those of a player:
  - One holds Daisy selected;
  - Two stands within the interaction distance;
  - Two has 50310 rewarded and 50311 incomplete.

**Daisy's menu can be held in rows, so MR-BOTGOSSIP is not needed.**
- Her pages (90250, 90255, 90256, 90257) and options can be chosen by conditions. Q5 becomes a quest relation condition.
- The module state the conditions need (a race running, the queue count, the player queued) has to be mirrored by the fixed
  module into object data (CONDITION_OBJECT_DATA / SET_OBJECT_DATA).
- The actions stay in the module's select hook, keyed by the row's action.
- After the fix the same `talk` / `talk 1` reach the menu through `PrepareGossipMenu`.

**Per the manager's decision (option c):**
- Both real-race cards carry an i1 / i2 / w2 `expect_fail` on the steps the second seat carries. It names the module fix
  "Daisy's menu as gossip_menu rows".
- Their clauses judge the FIXED behaviour once the fix is built.
- A declared step that passes is simply green, which the code above says it may already be.

## Findings and fixes

1. **The second seat could never join (both real cards).**
   - `.bot command Two gossip hello 1` sends nothing: "gossip hello" is a packet trigger, not a chat command.
   - Two had no quest premise, so Daisy would show it no join anyway. `[setup]` serves the lead only.
   - Fix:
     - Two now joins by `talk` then `talk 1`, with One holding Daisy selected. Its whisper `] I'll join the Goblin` is judged.
     - The Setup makes Two's premise at Jizzle:
       - `.quest remove` 50310-50316 for Two, and a stale 50522 destroyed;
       - `.quest add` and `.quest complete 50310 Two`;
       - the bot's own turn-in by `talk` at One's selection;
       - `.quest add 50311 Two`.
     - Each step that needs the seat opens with a premise: `.quest status 50311 Two` = INCOMPLETE.
     - The C++ `expect_fail` is added per option (c). The rows `expect_fail` stays R1.
2. **The sheep were read as objects (test card).** "go+ / go- 50513" never appears, because a sheep is a creature. Fix: H2 and
   the Restore forbids read `seen 50513` / `gone 50513`.
3. **B2 and H2's `when` could never apply.**
   - The creates came in Book, but the clause window was the Cancel step's c..c+6.
   - Fix: Book and Cancel merged into one step "Book". B2 and H2 read b..c6, so the creates and the removes share one window.
     One stands 75 yd from the nearest speed-up, so a destroy before the cancel cannot be his pass.
   - K2 reads c..c6.
4. **The countdown and THREE rested on an unverified client event (SHEET open check 4).**
   - "THREE=1" was a hard expect.
   - Fix: `trtmsg` ends in ` end`. TWO / ONE / BEGUN are judged only `when` "THREE=1 end" is in the same window. THREE itself
     is a record.
   - In the test card's first race the clause is now marked item 2 FIXED: the old module counts down only in a manager's first
     race since the boot.
5. **The speed-up reads were fragile and cost the lap time.**
   - `trtsu` compared helpful-buff counts at the waypoint: the root and the server tick race it, and it stopped the drive at
     every speed-up.
   - Fix: B1 is read on the wire, `aura+ player 6600` in the drive (dv..fl), `when` a speed-up was destroyed for One
     (`go- 1000051`). No stop is left in a drive.
6. **H1 was only recorded.** Fix: the watcher's "Sheep dies." count is armed at the drive start (`trth1arm`). H1 is judged as
   `aura+ player 6601` `when` "mr h1 touched", and is n/a with no touch. It is judged in the test card only: in the real race a
   sheep may explode on Two.
7. **The end's lines could come before the closing mark's anchor.** A crystal's 15 yd are reached before the walk arrives, so
   "has won" / "The race has ended!" (`f` within 3) could precede `f`. Fix: `drive` sets `fl` before the last leg. E4 / E3 / E6
   read fl..fx, and B1 ends at fl, so the end's removes stay out.
8. **The real lap did not fit the car.**
   - The cut line is 1985 yd = 113 s, against the car's 120 s.
   - The auras read, the `.gps` read and the countdown read started the lap at about s+6, and every speed-up read stopped it.
   - Fix: `start_reads` sends `.list auras` and `.gps` together inside the 3 s root. The lap starts at s+3.5, and the countdown
     is read after the finish (the counts since the arm).
   - The margin is still about 3 s: a lab point.
9. **E7's loser was not read.** Fix: `.quest status 50311 Two` after One's win must be INCOMPLETE (item 3 FIXED). Two is still in
   its car at the win.
10. **The far racer was not moved (abandon).** `TargetByName('Two')` + `.go xyz` teleports the GM, not the selection. Fix: One
    hops 500 yd, `.bot summon Two` brings the booked bot there (`+stay` keeps it), and One hops back. Two's queue seat is a
    premise: the reread page offers "I want to leave the race queue". Rebook brings Two back by `.bot summon`.
11. **The Restore had three faults (real cards).**
    - `.bot command Two leave` is the bots' group leave, not the race queue. Fix: removed. The bot's logout drops it from the
      queue: the manager erases a queued player not on the map.
    - Two's quests and item were never taken back. Fix: `.quest remove` 50310-50316 for Two, `.additem 50522 -1` on the selected
      Two, and `.quest status 50311 Two` = NONE judged.
    - Fix: `.revive Two` comes after `.gm on`. The Restore ends with `.gm off` at Daisy before its reads.
12. **Small.** The CUT comment said 12 yd (it is 13). The unused `trtcar` / `trtsu` / `trtBc` are gone, and every judged Lua line
    keeps the `mr ` prefix.

## Deviations of the builder

| Deviation | Verdict and reason |
|---|---|
| The bot Two as the second seat | **Accepted**: one human client; the bot joins as a party member through Daisy's page (above). |
| Q-steps merged | **Accepted** (mr-test-race now merges Cancel into Book as well). Every M row has its window in one step. Q7 (a click during the race) is not judged: One drives and no third client exists. Q3 is One's, not Pali's. |
| 50316 recorded, not judged | **Accepted**: DECISIONS 1. 113 s of lap + 3 s of root does not fit 110 s with the accept-to-start slack. |
| H1 recorded | **Fixed**: judged when a touch happened (finding 6). |
| Real-race steps cannot-judge on C++ | **Replaced**: the bot can join (above); option (c) gives the C++ `expect_fail` naming "Daisy's menu as gossip_menu rows". |
| Folder `test-cases/Mirage-Raceway/<card>/` | **Right**: the SHEET's plan names Mirage-Raceway for all three, and the README keeps a card with no group at `<Dungeon>/<card>/`. Neutral content has no faction folder. |

## Coverage of the M rows

| Rows | Where they are judged |
|---|---|
| W2 | Every Setup. |
| Q8, Q9, Q10 | Test Book. Q9 also in the test Race. |
| Q1, Q3, Q4, Q5 | Real Pages. Q4 also in the real Race. |
| Q6 | Real Book. |
| S1, S2, S6 | Test Book and test Race, the real Race; S1 and S2 also in Rebook. |
| S3, S4 | The countdown clause, guarded by THREE. |
| S5 | Far. |
| K1 | Test Race and the real Race. |
| K2 | Test Book. |
| B1 | Test Race and the real Race. |
| B2, H2 | Test Book. |
| H1 | Test Race. |
| E1 | Test Book and Far. |
| E2 | Death. |
| E3 | Test Book, the real Race and Death. |
| E4 | The real Race. |
| E5, E6 | Test Race. |
| E7 | Test Race and the real Race. |
| E8 | Recorded. |

Not judged: Q7 (above).

K1 is weak on its own, because a crystal left 250 yd behind also leaves the stream. The proof of every mark is the win (E4 / E7).

## Global state and reruns

**Not with.** Each card is NOT WITH the other two on its world: there is one race manager per track and one queue. None is
alone on its world: there is no global state, and event 161 is inert.

**No world-wide command.** The races start by gossip, so the cards run on all five worlds.

**What a rerun finds.**
- Every Restore ends a running race the player's way (the car's buff cancelled) and takes One out of the queue by the page.
- It removes the race's quests and items from One and Two, takes off Two's `+stay` / `+passive` and logs the bot out.
- The crystals, speed-ups and sheep remove themselves at their first tick with no race. Each Restore forbids their sight.
- What is left is named in each header: One at the giver with GM off.

## Rows `expect_fail` (i3 / w1, R1 mr-rows 5502901-5502999 not written)

- mr-test-race: Book, Race, Turn-in. C2 on the countdown; C1 / C3 on K1 / B1.
- mr-real-race: Pages, Book, Race, Turn-in. C1 / C3 on K1 / B1; C2 on the countdown.
- mr-real-abandon: Far, Rebook, Death. C2 on the countdown.

Setup and Restore read only what both modes give, so they carry none.

## What a lab run must prove first

1. Two's `talk` / `talk 1` books at Daisy, and its `talk` turns 50310 in at Jizzle.
2. The bot under `+stay +passive` keeps the car (a dismount is "Two cancelled the race!").
3. The real lap ends inside the car's 120 s (113 s of road, started at s+3.5).
4. THREE reaches `UI_INFO_MESSAGE` (open check 4). Without it the countdown clauses are n/a, and Rebook, whose only guarded
   clause is the countdown, cannot be judged.
5. Cancelling the car's buff with `CancelPlayerBuff` ends the race (open check 3).
6. The yell range and the visibility of 250 yd (open check 2).
7. The wire logs One's own auras as `aura+ player`.

Do not run between 02:00 and 03:00 (event 152).
