# Durotar card review (tc/du-cards from a977148d4), 2026-11-14

Scope: the two cards built by `test-cases/Durotar/du_cards.py`:
- du-peons: Setup, Accept, Sleep, Whack, Work, Back, Four more, Turn-in;
- du-den: Setup, Select, Watch, Pass.

Both play Orko, the level 60 Horde lead, alone. They were checked against:
- SHEET.md (all sections: the rows W, PE, Q, DN and D, the plan 5 and 5.1, the parity table 1.7, DECISIONS, the open checks 6 and the lab points 7, the coverage check 8);
- the module's C++ (`fork/1181dev:modules/mod-zone-durotar/src/durotar.cpp`) and its README: the Lazy Peon's states and timers, `peon_wake_up`, the commanders' loops and lines, the recruits' `SetRooted`, sparring, emotes and arrows;
- the fork's SQL via `git show` / `git grep`: the base `creature`, `gameobject` and `creature_template` dumps, `20260510092659_world.sql`, `20260518050203_world.sql`, the faction template, and `20261020190500_world.sql` (spell_scripts 19938 under condition 9420012);
- the judge and runner in `crates/trt/src/testrun/`:
  - judge.rs: `MARK_LEAD_MS` (until marks only), `latest`, `per_unit` and `per_caster` (last and first guid of the brackets), `owner_span`;
  - wire.rs: the `move`, `emotestate`, `aura+/-`, `spell ... hit on`, `start ... by` lines and `coord` (one decimal);
  - card.rs: `walk_to` ("reached" is within a yard);
- the Westfall, Searing Gorge, Loch Modan, Undercity, Thunder Bluff and Teldrassil reviews, and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `du_cards.py`, then `du_cards.py --check`: up to date, 2 cards. The generator, both cards and this file have 0 CR.
- `lint-cards test-cases/Durotar`: 2 cards, 2 clean, 0 errors (teleport-floor: 8 hops checked).
- `play --dry` (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`): both "ok: the card resolves and is self-contained", precondition `lab=false`. Steps: du-peons 9 (one written by the runner, `quests_absent`), du-den 4.

| card | as built | after the fixes |
|---|---|---|
| du-peons | **NO-GO**. F1: PE8's chopping can start before the Work step's mark, so it can be missed on C++. F2: the repeat whack of PE4 is cast from 5.9 yd, out of the blackjack's melee reach, so PE4 would pass without a whack. F3: the fifth peon 2555967 stays awake after one whack, so a second run on one world loses Four more and Turn-in. | **GO** for the first runs. C++: every judged step should be green. Rows (i3 / w1): Sleep is an expected fail; Whack to Turn-in cannot be judged because their premises fail. |
| du-den | **GO**, with minor findings F4 and F5 | **GO** for the first runs. C++: green expected. Rows: Select, Watch and Pass are expected fails. |

---

## 1. Findings and fixes

### F1 (blocker, du-peons Whack / Work, C++). PE8's window began after the arrival it judges
The peon is hit at u. Its aura goes at u + 3, it walks at u + 5 (`du:113-146`), covers about 8.3 yd at walk speed (about 2.5 yd/s) and arrives at about u + 8.3 .. 8.5. The chopping (`emotestate 10556 0 -> 234`) is sent at the arrival. The Whack step ended at about u + 8.5, and Work's window opened at Work's own plain mark `s4`, which has no 2 s lead. A chop line just before `s4` was outside the window, so PE8 could be red on C++ from a timing race alone.

**Fix:** PE8 is judged in the Whack step, on the SHEET's own window u + 6 .. u + 15 (`after = "u+6", within = 9`). Whack now holds to u + 15.5 (timeout 80). Shot `a` (EYES) is at u + 11, about 2.5 s after the arrival. Back's premise (`latest "-> 234"` before `s5`) now names the Whack step.

### F2 (major, du-peons Work, C++). The repeat whack was out of reach
The peon works at the pile's contact point, about 1.5 yd from pile 12516 on the side of its home: about (-621.1 -4336.9). From the stand point P_STAND (-626.7 -4338.8) that is about 5.9 yd. The blackjack's spell 19938 has range index 2 (melee, about 5 yd). The second use would most likely never be cast, and "count still 1, no line" would then pass with nothing tested.

**Fix:** Work starts with a player's walk to P_WORK (-623.0 -4337.5), 3.45 yd from the pile and about 2 yd from the working peon. Then the step re-selects the peon, reads it as alive and near, faces it, and uses the blackjack. Three new premises:
- PE6's distance read: the peon is within 3 yd of the pile;
- the peon is selected, alive and within 11 yd;
- the use landed: wire `spell 19938 by player hit on 10556` within 3 s of uw.

The C++ casts on an awake peon (`SpellHit` and `peon_wake_up` only test the aura), so this line exists when the use reached the peon. PE4's checks are unchanged: count 1 at uw + 2, no line in uw + 2 .. + 8, and the two chat forbids with the `.gps` probe.

### F3 (major, du-peons Four more, rerun). The stuck peon carried judged checks
Peon 2555967 has no pile within 20 yd (12458 at 24.7 yd). After one whack it stays awake until it dies (`du:124-155`, PE11). Its respawn of 25 s does not help, because it never dies. A second run on the same world finds it awake, so its `asleep` premise fails and Four more and Turn-in cannot be judged. Running "once per respawn" (the old RERUN line) does not cure that.

**Fix:**
- The fifth credit is peon 7373 (-773.458 -4201.37; pile 12329 at 3.8 yd; 300 s respawn). Measured: only two neutral Mottled Boars within 45 yd (26 and 33 yd).
- 2555967 is whacked after `.quest status` reads COMPLETE, with no judged check. Its line and its wire lines are kept as PE11's record.
- The RERUN line now says: wait 3 min between runs on one world, or use a fresh world.

### F4 (minor, du-den Watch). DN6's "both archers" counted the targets
`per_unit` keeps one hit per *last* guid of the brackets. For `start 2480 by 160103 at 160104 [archer -> target]`, that is the Invis Target, so the check counted 2 distinct targets, not 2 archers.

**Fix:** `per_caster` (the first guid).

### F5 (minor, du-den Watch). DN9 matched coordinates, not the commander
`to -580.9 -4305.1` would also match any other unit's move to that point.

**Fix:** `move 160102 run to <x> <y> `, with `?run`, `walk` and `?walk` as any. The three points round to -580.9 -4305.1, -576.4 -4297.8 and -571.2 -4288.8 under `coord` (one decimal, rounded). Lab point: the commander re-sends the spline until its x is exact, so the leg count is in the wire log.

### F6 (minor, du-peons Whack). PE6 was an x-prefix approximation
Its x prefixes -617 .. -622 did not bound y, and a path's end point is not always the contact point.

**Fix:** a real distance read. `.gps` on the selected peon at u + 12, then a Lua distance (2D) to the pile: `du pw ok` when 3 yd or less. The wire walk check stays as the plain `move 10556 walk|?walk to ` in u + 4 .. u + 7 (no other peon within 60 yd). The `.gps` reply is parsed by the card's frame (F7).

### F7 (minor, both cards). The record frame was created once under a shared name
The frame was `if not trtW then ... SetScript ... end`. 38 other card generators use the global `trtW` with their own handler. Lua state outlives a card until a relog, so after such a card the du record would keep that card's handler and never count a peon or Den line.

**Fix:** the frame is the family's own (`duW`), and its events and handler are set on every `trtwatch()`. It also registers CHAT_MSG_SYSTEM to keep the `.gps` reply's X, Y, Z (as `duGX/duGY/duGZ`).

### F8 (wording, both cards). trash_why
The old text said the cards stay away from "boars and scorpids". Measured in 2D on the fork's creature rows:
- Within 45 yd of every spot and walk leg (Thazz'ril, the stand, P_WORK, the four hop peons, 2555967, S, E), the only spawns hostile to the Horde are the Den's faction-40 trainees. They are level 1, 9.5 yd from S at the nearest, and 36-41 yd from Thazz'ril.
- The Mottled Boars are faction 189 (neutral).
- The Mysterious Stranger 7.2 yd from S is faction 35.

The text now says this.

---

## 2. The builder's points

- **Work window / PE4 as Work's first act:** replaced by F1 and F2. PE8 hangs on u in Whack. PE4 is Work's, after the walk in.
- **PE1 and Back's premise by `latest`:** accepted. The peon's first `seen ... auras: 17743` line comes in an earlier step, and `window-step` forbids a window across steps.
- **Back's windows on ba = u + 100, widened (+26 within 10, +28 within 16), timeout 240:** accepted. With the arrival at about u + 8.5: work ends about u + 128.5 (inside u + 126 .. 136); the walk home is 8.3 yd and 17743 comes about u + 131.8 (inside u + 128 .. 144).
- **PE6 by x prefixes:** replaced by the distance read (F6).
- **No 2.5 yd walk in Four more:** accepted. The hop lands on the peon, within reach; the old zone-quest-peon card used the blackjack the same way.
- **PE11 recorded only:** accepted, now on its own whack after Q2 (F3).
- **DN9 by coordinates:** fixed to the entry (F5).
- **DN2 forbids moves "to" a place:** accepted. A `stop at` is no move. See lab point 5.
- **DN11 not read:** accepted (no clock places a shot on the third line).
- **Select adds the Den Archer Commander:** accepted (DN1 says every Den unit).
- **Pass's forbids open at the step start:** accepted. A pull during the walk counts.
- **trash "n/a":** accepted, with F8's wording.
- **`rows:20261020190500` in du-peons' depends:** accepted. It is the landed quest-dummy update r6. Its spell_scripts 19938 KILL_CREDIT under condition 9420012 is the credit path PE3 / PE4 cite, so a change to it should make the card stale. It is not the zone's own rows (R1, not written); SHEET 5.1 lists it. du-den carries no `rows:`.
- **expect_fail on i3 / w1 only:** matches the SHEET's table (du-peons Sleep; du-den Select, Watch, Pass). No C++ world carries one.
  - Every later du-peons step has a premise that fails on rows: Whack (asleep), Work (obj = 1, pw ok, the hit), Back (-> 234), Four more (obj = 1), Turn-in (COMPLETE).
  - So no later step needs Sleep to pass on rows.
- **Swings within reach:** neither card swings. The only reach question was the item use, fixed in F2.

## 3. Checked and sound

- Every window's start and end marks are in the step that owns it. Every cross-step reference is a premise (`ib`, `c1`, `pw`, `q2`) or a `latest` state.
- The chat forbids (Work; du-den has none) have the `.gps` probe inside their window.
- No `wait_for` waits on a line only one mode prints: the `.npc aiinfo` and `.gps` replies come on both.
- God mode is on from the Setup and never turned off. No fight wait needs `{ melee = true }`.
- After `.gm off` and `.gm visible on`, 2 s pass before any read.
- Quest state is read with `.quest status` (INCOMPLETE, COMPLETE, Rewarded: Yes). The quest-log count sits beside it. Benilla's texts are marked unverified.
- The gossip lists step by 2 (`GetGossipAvailableQuests` / `GetGossipActiveQuests`).
- Lead faction Orko (Horde): quest 5441 is Horde only (RequiredRaces 434), and the peons, Thazz'ril and the Den are Orgrimmar's. Setup is GM on, god, one hop, premises and the AI read. The accept, walks, whacks, selection tries and turn-in are a player's.
- Module defects are only in prose. `expect_fail` covers only the rows' absence (R1).

## 4. Left open for the first runs

1. The peon's arrival time and contact point (PE6 / PE8 on C++): the window u + 6 .. 15, P_WORK's 2 yd, and the `spell 19938 ... hit` line for an item use.
2. Benilla's texts and quest frames, and `TargetByName` on a NOT_SELECTABLE unit (DN1, lab point 2).
3. The `.npc aiinfo` class strings (W2).
4. 160102's move mode word, its leg count, and whether its splines end on the points to one decimal (DN9, lab point 4).
5. DN2 on C++: `SetRooted` sets only MOVEFLAG_ROOT, not UNIT_STAT_ROOT, so a chase is not blocked. The pairs stand in melee reach, so no move is expected. A move would make DN2 red, and is a module defect to record.
6. The fourth sparring pair, 3.6 yd apart (DN3, lab point 5).
7. The rows outcomes in Pass and the 160104 reaction (lab point 6).
8. A small chance that 17743 expires and is recast exactly at a premise read.

## 5. Running split

du-peons and du-den meet only at peon 7374. On one world, run du-den first, or run du-peons once 7374 sleeps again, and wait 3 min between du-peons runs. Neither card runs between 02:00 and 03:00 (event 152).

## Round 2

Round 1: du-peons could not be judged at the fourth peon on both modes, and on C++ Back's premise had a window of no length. du-den was green, and its card.toml is unchanged.

- **The fourth peon, a card defect.** The pick re-picks only when the target's name differs. After the hop to peon 6524, the selected unit was still peon 6525, far off, so the read was `du unit=far`. Now the client target is cleared before each peon pick in Four more, the stuck peon included.
- **Back's window, a card defect.** The premise ran from Back's start to `s5`, and `s5` is Back's own start mark. The two were 0 ms apart on w2 and 1 ms apart on i3, a race. Now the premise reads the latest emote state up to `ba` (u + 100). That reading is still before the peon's 120 s of work are up.
- **Rerun.** du-peons, both modes, with 3 min between runs on one world.
