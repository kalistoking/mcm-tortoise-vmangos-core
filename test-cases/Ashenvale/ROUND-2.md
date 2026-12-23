# Ashenvale cards: round 2 analysis

Round 2 ran cards 95de1c4f4 once per mode: i1 runs the C++ module, i3 runs the rows. Batches:

| Card | i1 (C++) | i3 (rows) |
|---|---|---|
| av-feero-lost | i1-20261114-215442: green | i3-20261114-215441: green |
| av-feero | i1-20261114-215928: green (End is a by-eye shot) | i3-20261114-215855: green (the same) |
| av-vorsha | i1-20261114-220806: Waves, End red | i3-20261114-220706: Waves, End red |
| av-ruul | i1-20261114-221537: green (Accept is a by-eye shot) | i3-20261114-221416: green (the same) |
| av-torek | i1-20261114-222415: Path, Gate red | i3-20261114-222235: Path, Gate red |
| av-foulweald | i1-20261114-223138: Banner, Loot red | i3-20261114-222939: Banner, Loot red |

The "cannot judge" lines of av-feero (End, FE12) and av-ruul (Accept, RU2/RU3) are the by-eye shots ("jen shots/01-es.png",
"jen shots/01-cs.png"), not failed premises. Every red repeats on both modes, and each has a card cause. One rows defect sits
under the vorsha reds as well.

## av-vorsha

### Waves, both modes

- **Red clauses:**
  - MU8 `seen 12940` in s3..k2+3, and `attack start by 12940 on 12717`;
  - MU9 8569 in kv..kv+3, and the move in kv+1..kv+6.
- **Cause.** Vorsha does not come at once after wave 2. The end of each fight is the escort's evade. `npc_escortAI::EnterEvadeMode` calls
  `Reset()` at once (`esc:197-211`), and Muglash's Reset sets `m_uiEventTimer = 10000` (`av:107`). This overwrites the 9 s / 0 s / 2 s that
  UpdateEscortAI had just set, and the timer only counts while he has no victim. So wave 2, Vorsha and 8569 each come 10 s after the
  fight before them.
  - i1: wave 2's last death was `hp- 3944 0/563` at 22:14:24.717, and `seen 12940` came at 22:14:34.710 (+10.0 s). Vorsha died
    (`hp- 12940 0/1338`) at 22:14:45.297, and "We have done it" (8569) came at 22:14:55.268 (+10.0 s).
  - i3: the deaths were at 22:13:14.596, and `seen 12940` came at 22:13:26.977 (+12.4 s).
  - The card's Vorsha fight started at k2 (i1 22:14:25.173). It found no target for 4 ticks, so it ended at kv 22:14:26.689. Every
    Vorsha, 8569 and move window then fell before Vorsha came.
- **Class:** card, and the SHEET was wrong about the module. MU8 said "at once"; MU7 said "9 s"; MU16 said "no evade".
- **Fix (generator):**
  - After k2 the lead defends Muglash until Vorsha attacks him (at most k2+18), then fights him.
  - Vorsha windows: `seen 12940` in k2+6..k2+14; his attack start in k2+6..k2+16.
  - After Vorsha's death the lead follows until 8569 is heard, mark y8 (at most kv+16). 8569 is read in kv+8..kv+15, the move in
    y8+1..y8+6.
- **SHEET:**
  - MU7, MU8, MU9 and MU10 are rewritten to the 10 s gaps.
  - MU16 becomes an M row read through those gaps (the counts go to M 48, U 13).

### End, both modes

- **Red clauses:** 8558, 6641 complete, 8564, 8565, `gone 12717`.
- **Cause.** These follow from the Waves red: the h follow ended at kv+11 (i1 h 22:14:35.9), before 8569 at 22:14:55.
- **Class:** card.
- **Fix:** the follow runs until 8558, at most 12 s after 8569. 8558 is read 3..9 s after 8569: 2 s, then the 8 yd walk from point 24 to 25.

### Rows defect, not fixed here

- **Defect:** the rows re-arm the wave timer at the home reach, not at the evade. The timer is TIMER_OOC 3310076, initial 10000, armed by
  the brazier's SET_EVENT_TIMER. CreatureEventAI re-arms it in `Reset()`, which runs from `JustReachedHome`.
- **Effect:** each gap on rows is longer by the walk home. On i3, wave 2 came 12.5 s after wave 1's last death (22:12:51.079 to
  22:13:03.580) and Vorsha 12.4 s after wave 2's. The C++ gives 10.0 s.
- **The package README is wrong twice:**
  - it says "8569 at once";
  - its item 8 says the timer follows the evade.
- **Cheapest fix:** a package delta that arms the next wave at the evade, so the home-reach Reset does not re-arm it. That is an EVADE
  event (type 7) of Muglash with SET_EVENT_TIMER 3310076 10000, and the timer itself moved off the out-of-combat reset. If the rows cannot
  stop the Reset re-arm, it is a core need.
- **Bridge:** the card windows (k2+6..k2+14, kv+8..kv+15) hold both modes today, so no expect_fail. Once the rows are fixed, they can
  narrow to k+8..k+12.

## av-torek

### Path, both modes

- **Red clause:** TO3 8282 in acc+15..acc+35 (`av say8282=none`).
- **Cause.** The lead was out of say range at point 8.
  - The Accept step held him at the spawn until acc+13.9.
  - Torek left point 0 at acc+8.1: i1 `move 12858 run to 1797.5 -2238.1` at 22:27:07.891. He runs 7.8 yd/s; the lead runs 7.
  - Torek reached point 8 at acc+21: `move 12858 run to 1840.0 -2149.3` at 22:27:19.936; i3 22:25:26.669. The lead then stood at
    (1810.0, -2203.5), 48 yd from it, past the 25 yd say range.
- **Class:** card.
- **Fix:** the Accept step ends at acc+9 (its reads end about acc+8.7), so the lead starts about 5 s sooner. The TO1 move window
  becomes acc+2..acc+9; his moves are at acc+2.5 and acc+8.1 on both modes. SHEET TO1 is updated.

### Gate, both modes

- **Red:** `swing refused: range`, 5 times on i1 and 4 times on i3. The first are at 22:27:39.330 (i1) and 22:25:43.120 (i3).
- **Cause.** All of them come before the gate (i1 g 22:29:12, i3 g 22:27:29), in the defending follow.
  - The follow tick swung once the target stood within 9.9 yd (CheckInteractDistance 3).
  - The client refuses FollowUnit on a hostile, so the lead never closed in.
  - The outpost's defenders fought Torek 5-10 yd beyond melee reach.
- **Class:** card.
- **Fix:**
  - The follow tick has a no-swing defence (`ns`, the Searing Gorge cards' model). Torek's Path, gate approach and gate+7 defences use it.
  - On the way to the gate a defence of 8 s ends with a FALLBACK `.aoedamage 5000 30`. The defenders there are not the subject; TO9 is
    recorded only.
  - The gate fight itself keeps its melee hold.
  - The gate's FALLBACK clock is raised from acc+150 to acc+200; i3's gate came at acc+144.

## av-foulweald

### Banner, both modes

- **Red:** `swing refused: facing`: i1 at 22:35:19.283, 43 ms after mark d4 (22:35:19.240); i3 at 22:33:02.946. The same step as round 1.
- **Why round 1's fix missed:** round 1 added the face-on-every-tick fix, but the swing here comes before any tick can turn the lead.
- **Cause.** Fight d ended with a second Foulweald still selected, and the in-reach clock trtIR was still set. So the first tick of the
  u+171 fight called the swing at once, before the melee hold had turned the lead.
- **Class:** card.
- **Fix:** the "av kills" restart also clears trtIR, so the first swing waits a second in reach and facing.

### Loot, both modes

- **Red clauses:**
  - `Quest ID: 6621 - [COMPLETE] - Rewarded: No`: i1 shows `[INCOMPLETE]` at 22:38:23.785;
  - `av item16976=1`: both modes show `av item16976=0`.
- **Cause.** The basket was opened, but nothing was taken.
  - The Opening cast landed: i1 `spell 22810 by player hit on 178227` at 22:38:19.124, then `go~ 178227 state 1 -> 0`; i3 at 22:36:03.211.
  - The loot window had a row (trtloot returned true, mark lt).
  - benilla's `LootSlot` only confirms a pending bind-on-pickup row. A row is taken by 1.12's shift-click auto-loot (`autoLootDefault`),
    which the Deadmines, Searing Gorge and Thousand Needles cards use.
  - The second object at the spot, 178228, is "Murgut's Totem Basket Aura", not a second basket.
- **Class:** card.
- **Fix:**
  - Auto-loot is switched on before the click on the basket.
  - The until waits for the totem in the bags (at most 15 s), confirming any bind-on-pickup row.
  - Then the window is closed and the switch turned off.
  - SHEET's Loot plan line now says so.

## Checks after the fix

- `python -I test-cases/Ashenvale/av_cards.py`, then `--check`: up to date, 7 cards. All seven cards change, because the follow tick
  helper in the shared Lua changed; av-feero, av-feero-lost, av-ruul and av-vorsha-lost only take the new `ns` argument, which is unused there.
- `lint-cards test-cases/Ashenvale`: 7 cards, 0 errors.
- `play --dry` on all seven cards: ok.

## Round 3

- **Ready:** all six cards.
- **Order:**
  - av-feero-lost before av-feero;
  - av-vorsha-lost before av-vorsha.
- **Spacing:**
  - Muglash, Ruul and Torek are back 300 s after an end;
  - av-foulweald needs 10 min between runs on one world;
  - no Karang accept while a Muglash card runs;
  - no runs from 02:00 to 03:00.
- **Run time:** av-vorsha now takes about 6 min and av-torek about 5 min.
