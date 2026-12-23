# Wetlands card review (tc/wl-cards from 1c3b11c49), 2026-11-14

Scope: the two cards built by `test-cases/Wetlands/wl_cards.py`:
- wl-diplomat: Setup, Accept, Walk, Fight, Beaten, Home, Turn-in, Chain;
- wl-diplomat-escape: Setup, Accept, Walk, Run, Gate, Respawn.

Both play One, the level 60 Human Paladin, alone. They were checked against:
- SHEET.md (all sections: the rows W, TS, GG, DP, FT, Q, H and D1-D13, the plan 5 / 5.1, the open checks 6, the lab notes 7, the defects 8.2, DECISIONS 1-8);
- the module's C++ (`fork/1181dev:modules/mod-zone-wetlands/src/wetlands.cpp`) and the core it calls:
  - `ScriptedEscortAI.cpp` (Start, Stop, the path end 252-283, the lost check 307-349);
  - `Creature.cpp` (`ForcedDespawn`, `DisappearAndDie`, `Respawn`);
  - `Unit.cpp` (`Attack`, `CanDetectStealthOf`);
  - `Player.cpp` (the group credit and fail);
  - `Commands.cpp` (`.quest status` at 4276, `.aoedamage` at 2954, `.npc info` at 3409) and mangos_string 539;
- the fork's SQL by `git show`:
  - `script_waypoint` 4962 (points 0-9, no waits);
  - the spawns 9432 and 10873;
  - `creature_template` 4962 (the name 'Tapoke "Slim" Jahn', level 34);
  - every `creature` row on map 0 within 35 yd of Tapoke's path (see 3);
- the judge and the runner in `crates/trt/src/testrun/`:
  - judge.rs: `owner_span`, the 2 s lead of an `until` mark, the fight steps' refused-swing rule;
  - card.rs: `until`, `melee`, `walk_to`, `click`;
  - wire.rs: the `move <entry> walk|run to x y` line and its 0.1 rounding;
- the Westfall review and wf_cards.py, sg_cards.py, the Western Plaguelands, Loch Modan and Thunder Bluff reviews, and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `wl_cards.py`, then `wl_cards.py --check`: up to date, 2 cards. The generator was CRLF at 1c3b11c49 and is LF now. The generator and the cards have 0 CR.
- `lint-cards test-cases/Wetlands`: 2 cards, 2 clean, 0 errors (teleport-floor: 6 `.go creature` points checked).
- `play --dry` (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`): both resolve ("self-contained", precondition `lab=false`). Steps: wl-diplomat 9, wl-diplomat-escape 7, one written by the runner in each.

| Card | As built | After the fixes |
|---|---|---|
| wl-diplomat | NO-GO (F1, F2, F4) | **GO** for the first runs |
| wl-diplomat-escape | NO-GO (F1, F2, F3) | **GO** for the first runs |

## 1. Findings and fixes

**F1 (blocker, both cards): no pick of Tapoke could ever succeed.**
- Every pick called `TargetByName('Tapoke', true)`, which is an exact match.
- The unit's name is 'Tapoke "Slim" Jahn' (`creature_template` 4962), so the exact pick finds nobody.
- The Setup's control premises (`wl unit=ok idle`, the near/rest read) would fail, and the whole run would be "nelze posoudit".
- Fix: the Lua global `trtTN = 'Tapoke "Slim" Jahn'`, and every pick is `TargetByName(trtTN, true)`. The name checks after the pick still look for 'Tapoke'.

**F2 (blocker, both cards): One reached the stand after Tapoke had passed point 3.**
- The module's clock is fixed:
  - his first move comes 0.75 s after the accept;
  - point 3 comes at about acc+8.4 (19.1 yd at walk 2.5 yd/s);
  - then he runs at 7 yd/s.
- The old Accept spent about 3.6 s after the accept on a hold, a pick, an `.npc info` and a read.
- The walk to S takes about 5 s.
- The `.gps` poll on him started at about acc+10.
- A 3 yd circle round point 3 holds him about 1.2 s walking in and 0.4 s running out. p3 could not be set, DP4 was red on C++, and every later step was cannot-judge.
- Fixes:
  - The Accept is lean: click, the dialog read, the accept (mark acc), and the step ends.
  - The accept and the quest log are read during the walk (a Lua line between the first and second legs, window `ap`..`wk`).
  - The walk ends with a leg 4 yd past S and back (`S_E`), so One stops facing west, the way Tapoke comes.
  - Point 3 is read on the client: `trtflip`, every 0.25 s with Tapoke picked, sets p3 at the first tick that finds him attackable. That is faction 189 at the mailbox; 11 and 123 before are friendly.
  - In wl-diplomat the swing starts in the same tick within 9.9 yd, and the Walk ends there so the Fight's melee hold starts at once.
  - DP4 is judged on the wire: `move 4962 walk to -3796.0 -836.2` (with `?walk`). The spline to point 3 is sent at point 2, about acc+5.9, with One within 60 yd. The window runs from the step's start to the mark `p3x` after the watch.
  - In wl-diplomat, DP1 and DP5 are read from one `.npc info` in the fight's first tick: "npcFlags: 0." and "Faction: 189.". The reply would otherwise straddle the Walk / Fight edge.
  - In wl-diplomat-escape, the Walk goes on after the flip with `.npc info` (DP1, DP5) and the p3 read. The spline to point 4, `move 4962 run to -3766.6 -839.0`, is judged there as DP5's run.

**F3 (blocker, wl-diplomat-escape): the gate read could not be made, and its absence broke three steps.**
- The gate read was `.gps` within 6 yd of point 9. At 7 yd/s that window is about 0.85 s.
- He vanishes at point 9 in the same moment (`DisappearAndDie` at the path end, `esc:252-283`). After that, `.gps` reads One himself.
- With `trtG` nil, `hold_until("trtG", …)` raised a Lua error on every tick: about 325 s lost in the Respawn.
- On rows, the Respawn had no premise. Its `seen 4962` (One back near the stool he walked away from) and the 4169 read would have gone red on a step not declared.
- Fixes:
  - g is the first quest-log poll that reads 1249 failed. The fail and the vanish come in one moment at point 9 (`ws:249-257`).
  - DP6 is judged by the wire spline from point 8, `move 4962 run to -3659.1 -839.6` (with `?run`).
  - DP8's `gone 4962` window starts at g, with the 2 s lead.
  - Every hold on a clock returns at once when the clock is nil.
  - The Respawn has the premise `wl g=set`.
  - TS3's forbid also covers Run's tail from g, so the forbid runs from g to g+58 across both steps.

**F4 (major, wl-diplomat): the Fight's tail pushed FT7 out of its windows and hid FT6.**
- After 5828 came five Lua reads, each with a 0.3 s window, so Beaten started near b+3 or later. The friend leaves at b+2 (`ws:297-314`), so `gone 4971` from Beaten's start was a coin flip.
- The INCOMPLETE `.quest status` came late in Beaten, near the credit at b+12.
- The Fight carried `wl b=set` as a premise, so a missing 5828 made the step cannot-judge instead of red on FT6.
- Fixes:
  - The Fight's reads are one 1 s read.
  - The step then waits for 1743 and closes 1.5 s after it, so the friend's leave (`gone 4971`) is judged in the Fight from b-2 to that mark.
  - `wl b=set` is only Beaten's premise.
  - The INCOMPLETE read sits at about b+9 and is now a judged FT7 clause with the full line "Quest ID: 1249 - [INCOMPLETE] - Rewarded: No". A premise would hide an early credit.

**F5: Lua read windows.** Every `lread` used 0.3 s, against 1.0 s in the green models. All are 1.0 s now; reads that belong together were merged into one line.

**F6: the named FALLBACKs could not do their job.**
- `.damage 1300` at full health leaves him alive above 20 %. The clamp needs damage above his health, or health under 20 % before the blow (`ws:389`). It is now `.damage 2000`, which is always the surrender.
- `.aoedamage 50 10` at p3+6 cannot reach a Tapoke who ran past: by then he is 40 yd off. It is now `.aoedamage 50 30` at p3+3 (at most about 21 yd).
- Within 35 yd of the path there is no other valid target: the town NPCs are factions 11, 12, 35, 55, 57 and 875. The only critter, Toad 1420 (guid 10832), is about 100 yd from S.

**F7: rows would go red on Turn-in and Chain.** Their premise `P_HOME` matched "Rewarded: No", which the rows' INCOMPLETE line also holds. It is now the full "Quest ID: 1249 - [COMPLETE] - Rewarded: No".

**F8: TS2 range.**
- Mikhail says 4169 and the say range is 40 yd (`ListenRange.Say`). S is about 32 yd from him, and the fight drifts.
- After 1744 (b+6), One walks to the street door (point 2), 22 yd from Mikhail, before the credit at b+12.

**F9: a `wait_for` that one mode might miss.**
- `.npc info` outside the Setup waited for "npcFlags: ". A missed pick gets "select a creature" instead, and the timeline stops.
- Outside the Setup it is a plain 1.5 s wait now; the Setup keeps its `wait_for`, as a control step.

**F10: quotes.**
- Most quotes cited `ws:229-330`; they now cite the real lines:
  - JustRespawned 222-236;
  - WaypointReached 242-247 (mailbox) and 249-257 (gate);
  - Aggro 262-273;
  - the beaten phases 297-345;
  - DamageTaken 384-414;
  - QuestAccept 430-458;
  - GossipHello 460-519.
- The D labels follow SHEET 1.9: DP1 D1; DP4/DP5 D2; FT1-FT3 D3; FT5-FT7 D4; FT7/FT8/TS2/TS3/Q3/Q4 D5; DP6-DP8 D6; GG2 D8. For example, DP7 cited D8 and FT5 cited D2 before.

**F11: expect_fail made exact.**
- Accept no longer holds a rows-red clause (GG1 is equal on both).
- wl-diplomat: Walk on i3 / w1.
- wl-diplomat-escape: Walk and Gate on i3 / w1.
- No C++ world carries one.

**F12: the Setup ends at M4.** One walks from Mikhail's own spot to 4 yd of him, so the click and every walk out start where Home and Gate end.

## 2. The builder's deviations

| Deviation | Verdict |
|---|---|
| 1249 INCOMPLETE as a premise of Beaten | Changed (F4): a judged FT7 clause at about b+9, the full line. |
| DP5 read inside the fight tick | Accepted, moved to the first tick (not p3+1.2). The same reply gives DP1. |
| Blink-home gone / seen in Beaten, from 1744 to credit+20 s; the SHEET's 6 s and 22 s limits dropped | Accepted. `ForcedDespawn(1000)` kills the creature and removes the corpse, and the 2 s respawn creates it again. That is a real destroy and create, unlike Westfall's Respawn of a living creature. The window (t2-2 to h+20) holds both with about 10 s to spare. The credit's timing is judged by `hdt` (3-10 s from 1744), and the place by Home's `.gps` within 3 yd of the spawn. |
| FT1 / FT3 from the Fight's start mark | Accepted. The Fight starts at the flip, the friend cannot come before the first blow, and the Setup forbids an earlier friend. The friend's leave now counts from b (F4). |
| 4169 timed from the credit, 0-20 s | Accepted. The respawn is not a seen moment; Mikhail's line comes in JustRespawned (`ws:232-235`) about 3-4 s after the credit. |
| Escape Run stops at point 7; gate read 6 yd | Point 7 accepted: about 25 yd behind, inside 60 yd for the wire. The gate read was replaced (F3). |
| `trash = "n/a"` with `trash_why` | Accepted. It is the common value (lint `trash` 0), and the reason names the friendly town. |
| wl_floor.tsv header only | Accepted. Every hop is `.go creature`, and teleport-floor checked 6 points. |

## 3. Checked and sound

- **Lead faction and Setup.** Both cards lead with One, Alliance: the quests are Alliance only (RequiredRaces 589), and Mikhail and Tapoke are Stormwind NPCs. The Setup is one hop, god mode, the premises and the AI read. Everything judged is played: the dialogs, the walks, the swing, the follow, the abandon and the turn-ins.
- **God mode and GM visibility.** `.god on` stays for the whole card. Every read of a spawn comes after `.gm off` and at least 2 s.
- **Death count.** `Jahn dies` counts the death line only (CHAT_MSG_COMBAT_HOSTILE_DEATH with that text), not "You have slain".
- **`.quest status`.** It prints "Quest ID: %u - [%s] - Rewarded: %s (%s)" (`Commands.cpp:4276`). The clauses use INCOMPLETE, COMPLETE with Rewarded No / Yes, and FAILED.
- **`.npc info`.** It prints "Faction: %u.\nnpcFlags: %u." (mangos_string 539), and the selection is Tapoke at every read.
- **Gossip lists.** They give 2 values per quest (`trtaccept`, `trtturnin`, `trtgate`).
- **Stealth 6634.**
  - A level 60 player sees a stealthed level 34 creature within 30 yd in front and 21 yd behind (`CanDetectStealthOf`).
  - One stays within that range from the accept to the mailbox, so the picks and the spline to point 3 are not lost.
- **Hostiles.** None are near the path: every creature within 35 yd of points 0-9 is a town NPC friendly to the Alliance, an event-only Winter Reveler (35), or a riding ram (35). The 24 s evade and the escort's 100 yd lost check are not met: he fights One within reach, and the follower stays within about 25 yd.
- **Rows.**
  - wl-diplomat: Walk is red (DP4). Fight, Beaten, Home, Turn-in and Chain fall to cannot-judge by p3, b, t2 and the COMPLETE line.
  - wl-diplomat-escape: Walk is red (DP1, DP4, DP5) and so is Gate (GG2, TS3). Run and Respawn fall to cannot-judge by p3 and g.
  - Every `until` and hold returns at once without its clock.
- **Windows.** Every window's start and end marks are in its step (lint: no owner-cut, no clip). Each chat forbid has a `.gps` reply inside its window (`sg`, `rg`, `gp`).

## 4. Left open for the lab

1. **The bar.** Can One walk from Mikhail's spot to M4 and on to the inn door without a stall? A stall is only a warning.
2. **The race at the mailbox.**
   - One should stand at S about 2 s before Tapoke; the p3 dt is recorded (SHEET 7.2).
   - The swing in the flip tick should land before he runs past. If not, the aoe FALLBACK fires and is counted.
   - A refused swing in the Fight's first second would turn the Fight red.
3. **The spline ends.** Do they read exactly `-3796.0 -836.2`, `-3766.6 -839.0` and `-3659.1 -839.6`, or does pathfinding move x / y by 0.1?
4. **The escape's run spline.** Does the spline to point 4 land within the Walk, about 2.5 s after the flip?
5. **`.aoedamage` aggro.** If it is used, does it pull him into the fight?
6. **benilla's texts.** 5827, 5828, 1743, 1744 and 4169, and the GG1 / GG2 dialog reads, are unverified.
7. **4169 from the street door.** Is it heard there, 22 yd from Mikhail?

## 5. Running split

- On one world, wl-diplomat runs first, then wl-diplomat-escape. TS3 falls only after the 2 s blink.
- C++: i1 / i2 / w2. Rows: i3 / w1, with the steps above declared.
- The rows update joins `depends` and lifts the `expect_fail`s when it lands.
