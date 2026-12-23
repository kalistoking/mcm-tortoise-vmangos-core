# Darkshore card review (tc/ds-review from 2682e087a, cards of e96f292d0), 2026-11-15

Scope: the eleven cards built by `test-cases/Darkshore/ds_cards.py`: ds-beached, ds-volcor-stealth, ds-volcor-force, ds-thresh,
ds-therylune, ds-therylune-lost, ds-remtravel, ds-sleeper, ds-terenthis, ds-bear, ds-murkdeep. All play One (Alliance) alone.

They were checked against:
- SHEET.md (every section: the rows W, KE, RT, TH, TY, VO, TE, BR, BE, MU, D; the plan 5 / 5.1; the open checks and lab notes 6-7; the
  module defects 8.2 items 1-11; DECISIONS 1-8);
- the module (`fork/1181dev:modules/mod-zone-darkshore/src/darkshore.cpp`, quoted `ds:`) and the core it calls:
  `ScriptedEscortAI.cpp` (`esc:`), `Creature.cpp` (`Respawn`, `DisappearAndDie`), `Commands.cpp` (`.additem`, `.quest remove`,
  `.quest status`, `.npc info`, `.npc aiinfo`, `.aoedamage`), `GridNotifiers.h` (the AoE target check);
- the runner: `timeline.rs` (`reaches_of`, `cover_until`: a step is held after its last action to the end of its own clauses'
  windows, capped by the step's `timeout`), `lint.rs` (the window rules), `judge.rs` (a broken premise per step);
- the models: the reviews of Alah'thalas, Westfall and Stranglethorn Vale, and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only; the cards were regenerated from it.

Tool checks, after the fixes:
- `ds_cards.py`, then `ds_cards.py --check`: up to date, 11 cards. The generator and the cards have 0 CR.
- `lint-cards test-cases/Darkshore`: 11 cards, 11 clean, 0 errors, 0 warnings (`window-owner-maybe`: 0; teleport-floor 16 points).
- `play --dry` (the 0.2.1 release, 787508e4 b15a05c378): all eleven say "ok: the card resolves and is self-contained".

| card | as built | after the fixes |
|---|---|---|
| ds-beached | **NO-GO** (F2: a rerun's leftovers are never removed, so the Setup premise breaks on every run after the first) | **GO**. C++: Copy-item red until the defect 3 fix lands (open, not accepted). Rows: green. |
| ds-volcor-stealth | GO with a thin margin (F8) | **GO** |
| ds-volcor-force | **NO-GO** (F1: the lead stood idle up to 160-230 s per wave while Volcor walked on; the escort fails at 100 yd) | **GO** |
| ds-thresh | GO (F12 only wastes time) | **GO** |
| ds-therylune | GO | **GO** |
| ds-therylune-lost | GO | **GO** |
| ds-remtravel | **NO-GO** (F1, the same idle lead; F10: Home claimed a defect it cannot see) | **GO**. RT8 is equal on both modes. |
| ds-sleeper | **NO-GO** (F1: about 25 min of idle holds; F2; F9: Turn-in red on rows) | **GO**. End's single line holds on today's C++ too (F11). |
| ds-terenthis | GO | **GO**, with lab check 5 |
| ds-bear | **NO-GO** (F7: GM stayed on through the judged part; the FALLBACK was the likely path and was frame-late) | **GO**, with lab check 2 |
| ds-murkdeep | **NO-GO** (F1, F3-F6) | **GO**, with lab checks 3 and 4 |

---

## 1. Findings and fixes

### F1 (blocker: ds-volcor-force, ds-remtravel, ds-murkdeep, ds-sleeper). Long windows held the fight steps idle
The runner holds a step after its last action until its own clauses' windows end (`cover_until`, capped by the step's `timeout`).
The fight steps judged their deaths `after = <the step's start mark>, within = 100 .. 900`, so once the deaths came the lead
stood still for the rest of the window:
- ds-volcor-force Wave1-3 (160 / 230 / 230 s) and ds-remtravel Ambush1-3 (100 / 190 / 210 s): the escort walks on, and the
  escort check fails once the player is 100 yd away (`esc:17`, `esc:310-330`).
- ds-murkdeep Wave1 (200 s): waves 2 and 3 came during the hold, so Wave3's `seen 10323` (after `w3`) was red on every run.
- ds-sleeper Wave1 / Wave2 (700 / 900 s): up to about 25 min of standing, past the card's 1320 s.

**Fix:** every such clause ends at the step's own record (`before = "a1re"`, `"w1re"`, ... the mark after the read that follows the
deaths). The quotes say so. ds-thresh Kill (F12) was given the same fix.

### F2 (major: ds-beached Setup, ds-sleeper Setup). `.additem <id> -20` removes nothing
`HandleAddItemCommand` with a negative count first asks `HasItemCount(id, 20)`. A player with one leftover gets an error and keeps
it. ds-beached's premise `ds n12289=0 n31834=0` then breaks on every run after the first, and ds-sleeper keeps an old horn.
**Fix:** `rm_item()` reads the count held (`trtcount`) and sends `.additem <id> -<n>` only when n > 0. The value is recorded.

### F3 (major: ds-murkdeep Wave3, defect 5). The MU6 forbids could not tell the fixed module from today's
The forbids were `Murkdeep casts Sunder Armor` and `... Net` within 4.5 s of the Hunter's spawn:
- Murkdeep is summoned at spot 0 (`ds:1287-1292`), about 50 yd north of the bonfire. A Sunder needs melee reach, so it cannot land
  within 4.5 s on either module.
- The fixed Net timer is 0-20 s. It lands inside 4.5 s on about a fifth of the runs.
- The combat-log wording was unverified. The wire form `spell <id> by <entry>` is the one the other cards use.

**Fix:** both forbids are removed. MU6 is recorded from the wire log (the first `spell 11971 by 10323` and `spell 6533 by 10323`
against `seen 10323`), as SHEET row MU6 (U) and DECISIONS 8 already have it. Defect 5 stays an open fix, and the prose says why
no one-run clause can judge it.

### F4 (major: ds-murkdeep on rows). Red steps that were not expect-failed, and a run longer than its timeout
Wave2, Wave3 and Kill had no premise, so they were red on i3 / w1. Their capped waits (120 + 120 + 180 s) also pushed a rows run
past the 540 s timeout.
**Fix:**
- `P_TRIG` (three `seen 2202` in the Trigger's own window) is a premise of Again through Kill. Wave1 leaves the expect_fail list:
  it is cannot-judge, like the later steps.
- Again records whether a Coastrunner can be selected (`trtNoWave`). Every fight wait ends at once when there is none.

### F5 (major: ds-murkdeep Again). The forbid window ran past its step
The window was `ag .. ag+16`, but the step's actions take about 10 s.
**Fix:** the step holds to ag+12 (`hold_to`), and the forbid is `ag .. age`.

### F6 (major: ds-murkdeep Wave3, MU5). The visibility read depended on wave 2's speed
Murkdeep turns visible at about trigger + 61-65 s. `seen 10323` after `w3` missed whenever wave 2 ended late.
**Fix:**
- After the Hunter's death, Murkdeep is picked by name: a player cannot select an invisible unit. The read is `mv`: `ds unit=ok`
  or `ds unit=dead`.
- Kill takes that read as a premise, so an early kill of the invisible Murkdeep cannot pass.
- The Hunter's death and Murkdeep's blow end at the step's reads (`mve`, `aie`).

### F7 (major: ds-bear Trap). GM on through the judged part; the FALLBACK was the real path
The card never sent `.gm off`, although the prose said "GM off". A GM is not aggroed, so the bear only ever met the trap if it
wandered onto the hop spot. The FALLBACK also picked and cast in one tick, but a pick is a frame late.
**Fix:**
- GM goes off after the hop.
- The lead walks up to the bear (`trtnear(3)`, no blow: a level 60 swing kills it) and places the trap with the bear beside him.
  The SHEET plan pulled the bear with one hit instead.
- He waits 20 s for the capture.
- The FALLBACK picks the bear, waits one tick, then casts. Both the aggro and the FALLBACK are recorded.

### F8 (minor: ds-volcor-stealth). The Walk window opened close to the vanish
Volcor starts walking at acc+9 (`ds:856-895`) and vanishes at point 5: at about acc+17 if he runs, acc+35 if he walks. `wk` came
at acc+11.5 .. 13.5.
**Fix:** the pick moves before the hold, `.list auras` is read at acc+6.8 and the step ends at about acc+9. Walk waits to acc+55,
and `gone 3692` is judged in wk .. wk+45.

### F9 (minor: ds-sleeper Turn-in). Red on rows, and a generic text
**Fix:** P1 (the faction premise) is added. The text is now `Quest ID: 5321 - [COMPLETE] - Rewarded: Yes`, the form the other
cards use.

### F10 (prose: ds-remtravel Home, header). Defect 6 is no defect on this core
Remtravel starts with instant respawn (`ds:501`, `Start(false, guid, quest, true)`). Both of his returns respawn him at once:
- the path end (`esc:270-285`);
- the lost check's `ResetEscort` (`esc:336-353`).

`JustRespawned` then restores the template faction (`esc:182-197`). So `Faction: 55.` is RT8, equal on both modes, and not a
module-fix step.
**Fix:** the RT8 quote, the Setup premise, the prose and the world header say so. SHEET 8.2 item 6 should be struck (section 2).

### F11 (prose: ds-sleeper End, header). Defect 4 cannot show on this way
On the card's way, the Liladris check (25 yd) fires first and sets `m_reached`, so the area 413 trigger stays silent (`ds:349-358`).
A double line needs three things:
- the trigger first (Kerlonian within 35 yd of 2574530, which is 70 yd past Liladris);
- the end walk cut short;
- a later pass within 25 yd of Liladris.

No player's way of this card reaches that.
**Fix:** `ds n6643=1` stays: it is the fixed behaviour. The quote, the prose and the header say it is green on today's C++ too.

### F12 (minor: ds-thresh Kill). An idle hold
`after = s5, within = 170` held the step after the kill.
**Fix:** `before = "kre"`.

---

## 2. The builder's points and the SHEET

- **7.3 (does `.quest remove` clear the reward?):** yes. `HandleQuestRemoveCommand` removes the quest, sets status NONE and
  `m_rewarded = false`. ds-terenthis's Again / Grimclaw-again can rely on it.
- **8.2 item 6** is not a defect (F10). **Item 4** is real, but no player's way reaches it (F11): a fix checked by reading.
  **Item 5** cannot be judged in one run (F3).
- **The SHEET's "no check reads a module defect" note (5, plan) vs the decision rule:**
  - Defect 3 is judged as FIXED: ds-beached Copy-item is red on C++ until the fix lands, and never expect-failed.
  - Defect 4 is judged as FIXED in ds-sleeper End, but that way cannot tell the modules apart.
  - Defects 5 and 6 are judged by no step (F3, F10).
  - Defects 1, 2 and 7-9 are named only. Defect 10 (Volcor's 8 summons) is kept: ds-volcor-force VO4 counts 4 + 2.
- **The static Warriors:** the card says "within 18 yd of the bonfire", SHEET 1.1 says 40 yd. The clear is `.aoedamage` 30 yd, with
  a premise of 8 deaths, so a static beyond 30 yd makes the card cannot-judge rather than wrong (lab check 3).

## 3. Checked and sound

- **Coverage:** every M row the SHEET gives each card is judged in its own step:
  - W2, KE1-KE6, KE11, RT1-RT5, RT7, RT8, TH1-TH4, TY1-TY5, VO1-VO4, VO6, VO8, TE1-TE4, BR1, BR2, BR5, BE1, BE2, MU1, MU3-MU5,
    MU7, MU8.
  - MU6 is recorded (as the SHEET has it, U).
- **expect_fail:** only on i3 / w1, and only on the first step that lacks the module:
  - Accept: sleeper, remtravel, therylune(-lost), both Volcor cards;
  - Gossip: thresh;
  - Turn-in: bear;
  - Selarin / Again / Grimclaw-again: terenthis;
  - Trigger: murkdeep.

  Every later rows step has a premise (`ef.py` table: each step's premise list). ds-beached is equal on rows (BE1, BE2).
- **The windows:** lint is clean, and every own-step window above 25 s was read by hand (section 1). The holds left are the
  despawn windows: ds-volcor-force End, ds-sleeper End, ds-therylune Gone and ds-thresh Gelkak. Each covers an event that comes
  after the step's actions, and the lead stands by in each.
- **Lead faction:** One (Alliance) on all eleven. Every quest is `RequiredRaces` 589 or an Alliance poster or giver.
- **Setup:** one hop to the subject, god mode, the clear where the subject's ground needs it, the item cleanup (F2), GM off before
  every judged step (ds-bear fixed, F7), and W2 by `.npc aiinfo`.

## 4. Left open for the first runs (lab checks)

1. **ds-volcor-stealth:** Form of the Moonstalker (10849) must not stealth him. A `gone 3692` at acc+5 would come before `wk`.
   Also check his speed on the six points (the gone time), and the `.list auras` wording (10849, and 25148 in ds-sleeper).
2. **ds-bear:**
   - the aggro at a level difference of about 48;
   - the trap catching the bear at the lead's feet (records `ds bear combat`, `ds trapfb`);
   - the follow over the 403 yd legs within 180 s.
3. **ds-murkdeep:** all eight statics within 30 yd of the bonfire (8 deaths in the clear), and none respawned before wave 2.
4. **ds-murkdeep MU6:** read the first Sunder / Net times from the wire log. That is the data for the defect 5 decision.
5. **ds-terenthis:** whether Selarin (3694) is still within 40 yd at the second turn-in, which blocks a second summon (`ds:1216`).
6. **ds-beached / ds-sleeper:** the reply to `.additem <id> -<n>`, and that the item leaves the bag.
