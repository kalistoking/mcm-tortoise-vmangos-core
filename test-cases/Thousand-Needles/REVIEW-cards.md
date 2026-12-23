# Thousand Needles card review (tc/tn-cards from f8d9f06bd), 2026-11-14

Scope: the five cards built by `test-cases/Thousand-Needles/tn_cards.py`:
- tn-free-at-last: Setup, Accept, Ambush 1-3, Free, Turn-in;
- tn-homeward-bound: Setup, Accept, Wyverns, Home, Turn-in;
- tn-panther-cage: Setup, Accept, Open, Fight, Loot, Turn-in;
- tn-test-of-endurance: Setup, Accept, Wave 1, Wave 2, Grenka, Loot, Turn-in;
- tn-get-the-scoop: Setup, Beckon 0, Chicken, Reset, Quest, Beckon, Phrase, Turn-in.

Orko (Horde, level 60, alone) leads the first four; One (Alliance, alone) leads tn-get-the-scoop. They were checked against:
- SHEET.md (all sections: the rows W, LK, PK, ES, PC, GR, PJ, Q, the plan 5 / 5.1, DECISIONS 1-9);
- the module's C++ (`fork/1181dev:modules/mod-zone-thousand-needles/src/thousand_needles.cpp`) and the core it calls:
  - `ScriptedEscortAI.cpp` (the path end 245-283: `DisappearAndDie`, no instant respawn for `Start(false, ...)`);
  - `Creature.cpp` (`DisappearAndDie` calls `DestroyForNearbyPlayers`: a real `gone`);
  - `Commands.cpp:4276` (`.quest status`) and `QuestDef.h:103` (the status words), mangos_string 539 (`.npc info`);
- the fork's SQL by `git show` / `git grep`:
  - `script_waypoint` 10646 (46 points; waits 5 s at 8, 14, 21, 45) and 10427 (28 points; waits at 5, 15, 26; 26 and 27 are the same spot);
  - every `creature` row on map 1 within 25 yd of both paths and of every hop, stand and click spot, with the template's level and faction (`w0510`);
  - `item_template` 12942 (the key's use spell 17176);
- the client's DBCs (`Lock.dbc`, `Spell.dbc`, `SpellCastTimes.dbc`, `SpellRange.dbc`): lock 43 (the foodstuffs) opens by "Opening" 6478, a 5000 ms cast, 5 yd; the key 12942 uses 17176 (open lock item), a 5000 ms cast, 5 yd; Plucky's 9192 is instant, 9220 casts 1000 ms;
- the judge and the runner (`judge.rs`: the 2 s lead of an `until` mark, `MarkRef` offsets are `+` only; `timeline.rs`: only an acted click goes on, an out-of-range click stops the run) and benilla's reach (`cursor_mode.rs`, `lock.rs`: NPC service 5.56 yd, a lock's opener spell gives the GO's range);
- the Westfall review and wf_cards.py, sg_cards.py, the Wetlands, Western Plaguelands, Loch Modan and Thunder Bluff reviews, and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `tn_cards.py`, then `tn_cards.py --check`: up to date, 5 cards. The generator is LF (0 CR, 0 TAB).
- `lint-cards test-cases/Thousand-Needles`: 5 cards, 5 clean, 0 errors (teleport-floor: 10 points checked; 2 run-time `.go xyz` and 1 hop to a moving creature not checked).
- `play --dry` (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`): all five resolve ("self-contained", precondition `lab=false`).

| Card | As built | After the fixes |
|---|---|---|
| tn-free-at-last | NO-GO (F1, F3, F4) | **GO** for the first runs |
| tn-homeward-bound | NO-GO (F1, F5) | **GO** for the first runs |
| tn-panther-cage | NO-GO (F6) | **GO** for the first runs |
| tn-test-of-endurance | NO-GO (F2, F7) | **GO** for the first runs |
| tn-get-the-scoop | GO (F8 only tidies the code) | **GO** |

## 1. Findings and fixes

**F1 (blocker, both escorts): the arrival read slid to the end of the point's fight, so the text windows went red on C++.**
- `trtesc` marked a point only after two `.gps` replies in a row within 3 yd. It also returned before reading the reply whenever the defence had a foe (`trtDf`).
- Lakota's summons stand 8-12 yd from points 8, 14 and 21; Pao'ka's wyverns 15-32 yd from point 15. They engage her a second or two after her arrival, before the second reply.
- So the mark came only after the fight, 15-30 s after the text, and the -4 .. +3 s say windows (LK6-LK8, PK6) and the bandit window went red on a C++ world.
- **Fix:**
  - The pending reply is read first, before the defence, and the first reply within 3 yd marks the point.
  - She walks 2.5 yd/s, so that reply was sent at most 1.2 s before her arrival and is read a tick later. The mark lies in her arrival - 0.2 .. + 1 s, and the text sits at d = -1 .. +0.2 s inside -4 .. +3.
  - Each step's arm also clears a stale reply: the probe's `.gps` reads the lead's own place.
  - The click/step texts now say "the first read".

**F2 (blocker, tn-test-of-endurance): the foodstuffs open by a 5 s cast; Wave 1's windows were 5 s early, and the second click landed mid-cast.**
- Lock 43 is opened by "Opening" 6478, a 5000 ms cast (`Lock.dbc`, `Spell.dbc`). The use, event 747 and Grenka come at the cast's end, so harpy 0 comes about 10 s after the click, not 5 s.
- The windows were u+3..u+8 (seen), u+3..u+10 (exactly one) and u+3..u+14 (attack start). The click on 17207 at u+2 fell inside the first cast: refused or cutting it, and the run may stop on it.
- **Fix:**
  - The second click comes at u+6.5, after the first cast. 17207 is 3.4 yd from 17208, inside the 5 yd reach.
  - GR4 `seen` is u+3..u+13. GR3 "exactly one" is u+3..u+18: a second Grenka's harpy would come about u+16.5, and the second wave about u+25. GR4 `attack start` is u+3..u+17.
  - The windows hold for an instant use too.

**F3 (blocker, tn-free-at-last): the accept's click was out of reach after the camp's clear.**
- The Setup fights Arnak (14 yd from Lakota) and the Reaver (11 yd), so the lead ends up to 14 yd from her. The accept clicks her by guid, and an NPC needs 5.56 yd: an out-of-range click stops the run.
- **Fix:**
  - The Setup walks back to `LAK_STAND`, 1.95 yd west of her spawn.
  - A `.gps` read follows, with a premise that the lead is within 3 yd of the stand.

**F4 (tn-free-at-last): the SHEET's "no hostile near" is wrong for Lakota's camp and path.**
- `cre` has 17 Grimtotem Bandits 10758 (faction 16) on the way:
  - one patrolling 11 yd from her spawn (21109);
  - three 9-15 yd from point 8, two 6-10 yd from point 14, and 11 more within 25 yd of the path.
- The bandit clause counted `seen 10758` from the step's start. Every path bandit that came into view on the walk counted too, so the clause could not tell a summon.
- **Fix:**
  - The window now runs from the arrival read (an `until` mark, so it opens 2 s before it) to 4 s after it. The path's bandits are seen long before.
  - The Setup also kills the camp bandit if one stands within 30 yd (by full name, recorded).
  - `trash_why` names them all.

**F5 (blocker, tn-homeward-bound): no defence after point 26, and the credit window was too tight.**
- The Needles Cougar 21269 stands 2 yd from points 26/27, and the Elder Cloud Serpent 24 yd off. A fight there stops her 10 s stand's clock (`UpdateAI` counts only out of combat).
- The Home step only held clocks after the arrival: no defence, a credit tick ending at c26+20, and `gone` in c26+6..+24.
- **Fix:**
  - The lead defends under `{ melee = true }` through the stand.
  - The quest-log tick runs to c26+45.
  - `gone` is c26+6..+48, with the probe after it.

**F6 (blocker, tn-panther-cage): the key's cast is 5 s; the card waited 4 s.**
- Item 12942 uses spell 17176 (open lock item), a 5000 ms cast. The "can attack" read at uc+6.5 fell 1.5 s after the cast's end, too close.
- **Fix:** the mark u is at the click + 5.5 s. The attack-start window runs from the click to after the "can attack" read, about the click + 9.5 s.

**F7 (blocker, tn-test-of-endurance): the first harpy's pick took the roost's own harpy, so the rows world went red at Wave 2.**
- `cre` has 14 Screeching Harpies 4100 in the roost. 21039 stands 11 yd from the foodstuffs (wander 3); the SHEET says none within 45 yd.
- `TargetByName('Screeching Harpy')` took 21039 at once. On C++, h1 came about 7 s early. On rows, `trtH1` was set, so Wave 2's premise passed and its two-harpy clause went red with no `expect_fail`.
- **Fix:**
  - The pick wants a harpy in combat and within 11 yd: the summon runs at the lead, and the roost harpy idles.
  - The first fight holds to h1+9, not h1+12, so the second wave (summon + 15 s) falls after Wave 2's start even with a 2 s pick lag.
  - `trash` is now "keep", with the roost named.

**F8 (cleanup):**
- The dead `if False` branches in card_home and card_scoop are removed; the cards are unchanged by it.
- The Turn-in record's undefined `trtlist` (always `tn dlg=none`) is now `trtdlg()`.

## 2. The builder's deviations

| Deviation | Verdict |
|---|---|
| FALLBACK `.aoedamage 20000 30` instead of `.aoedamage 60 10` | Accepted. It is used after 20 s of one fight, counted in `trtAoeN` and recorded before the judged reads. It hits the player's valid targets only, so the friendly escort is untouched. It matches sg_cards. |
| Full creature names (Thalia Amberhide, Wizlo Bearingshiner, Dorn Plainstalker, Motega Firemane, `"Plucky" Johnson`) | Accepted. All five match `w0510`'s `creature_template.name`, and the picks are by exact full name. |
| Homeward Bound reaches Motega by hop only | Accepted. The turn-in is not the subject, and the 281 yd walk has no spot in the SHEET. |
| Test of Endurance hops by `.go object 17208` | Accepted. The lead stands on the foodstuffs, so both clicks are in the 5 yd reach. |
| The cage clicked by guid 16775 | Accepted. The stand is 3.0 yd west (asserted), inside the key spell's 5 yd. |
| Escort text windows: arrival read -4..+3 s | Accepted, with the read made prompt (F1). |
| Bandit `seen` from the step start to 4 s after the read | Changed (F4): it runs from the arrival read now. |
| The `.gps` read on an escort needs her as the client target | Accepted. `trtesc` sends only when `UnitName('target')` is the escort, and a reply sent then is hers. |
| Use merged into Wave 1; Wave 2 and Grenka windows on their own step start | Accepted, re-timed (F2, F7). Wave 2 starts about h1+10, and its two harpies come at h1+13..15. Grenka starts about h1+24 and shows at h1+28..30. |
| Plucky: the Reset premise read in the step, the Tirth turn-in a record, the emotes by `DoEmote` | Accepted. The reset timer is set only in `Reset()` and counts only while the gossip flag is on, so 116..134 s after the chicken is right. The turn-in is unjudgeable for a non-Mage (DECISIONS 2). |
| No harpy loot played | Accepted. The deaths are counted, and GR7 is recorded. |
| The cage cast's end a fixed 4 s after the click | Changed (F6): 5.5 s. |
| Pao'ka's credit by a quest-log tick from c26+8 | Changed (F5): it ticks from c26+4 to c26+45, under the defence. |
| The second foodstuff click (17207) | Kept, moved after the first cast (F2). It is not out of reach (3.4 yd), and the first use does not consume it. |
| Trash values | free "clear" (Arnak, the Reaver and the camp bandit, F4), home "keep", cage "clear" (the serpent, if near), test "keep" (F7), scoop "n/a". |

## 3. Checked and sound

- **SHEET coverage.** Every judged row of SHEET 5 has a clause in its step:
  - LK1-LK8, LK10, ES1, Q1;
  - PK1-PK6, PK8, PK9, ES1, Q2;
  - PC1, PC3, PC5, Q4;
  - GR2-GR6, GR8, Q5;
  - PJ1-PJ8.
  - W2 is read by `.npc aiinfo` in each Setup (Grenka's in her step).
  - The records (LK9, LK11, PK7, PK10, PC2, GR7, PJ11, Q3) stay records.
- **Rows (`expect_fail` on i3 / w1 only).** Each later step falls to cannot-judge by a failing premise:
  - free / home: Accept is red (no text, faction 104, npc flags 2). Ambush 1-3, Free, Wyverns and Home fail `tn go=true`; Turn-in fails `q=complete`.
  - cage: Open is red. Fight fails `can=true`, Loot fails `die=1`, Turn-in fails `q=complete`.
  - test: Wave 1 and Grenka are red. Wave 2 fails `h1=true` (F7 makes that hold). Loot and Turn-in fail their premises.
  - scoop: Chicken, Beckon and Phrase are red. Reset fails `gc=true`. Beckon 0 and Quest are green on both.
  - No `rows:` depends yet, which is correct.
- **`.quest status`.** It prints "Quest ID: %u - [%s] - Rewarded: %s (%s)". The words come from `QuestDef.h:103`; every clause uses INCOMPLETE, or COMPLETE with Rewarded No / Yes.
- **`.npc info`.** It prints "Faction: %u.\nnpcFlags: %u.". The selection is the subject at every read (a pick just before, and `.quest status` reads are followed by a re-pick).
- **Deaths.** Every count is "X dies." (CHAT_MSG_COMBAT_HOSTILE_DEATH), never "You have slain".
- **The despawns.**
  - Both escorts end by `DisappearAndDie`, which calls `DestroyForNearbyPlayers`, so `gone 10646` / `gone 10427` is real (not a living respawn).
  - Lakota waits 5 s at point 45, inside fr+2..+16.
- **Fights.**
  - Every fight tick swings only within 9.9 yd and again only while no blow named the foe for 4 s.
  - Each long fight wait has `{ melee = true }` before it, and `.god on` stays on.
  - Each fight has a named, counted FALLBACK.
  - The roost harpies, the cage's Galak Maulers (12 and 18 yd, level 27) and the path creatures are level 25-30. A level-60 lead is reached only within 5 yd, so no hop or stand pulls him.
- **Plucky.** 21701 does not move. One stays within the click reach from the hop. Nothing near Plucky or Tirth is hostile to the Alliance (race NPCs and goblins at 35).
- **Windows.**
  - Every window's marks are in its step (lint: no owner-cut).
  - Each chat forbid (the escorts' "dies", GR2's Wave 2 forbid) has a `.gps` probe inside.
  - No `wait_for` waits on a line only one mode prints: `npcFlags: `, `AIName: ` and `X: ` answer on both.

## 4. Left open for the lab

1. **The 5 s Opening cast.** Is it real on the foodstuffs and the cage key (Spell.dbc says so)? Read the first run's cast bar or the `spell 6478` / `17176` wire. Wave 1's windows hold either way; the cage's mark would want 1.5 s instead.
2. **The second foodstuff click at u+6.5.** Is it acted, and does it cast? A harpy blow may cut its cast. GR3 stays green then, and is weaker.
3. **The escort arrival reads.** In the first run, look at `tn say366/367/368/363 dt=` and the bandit `seen` count in the a{k}-2 .. a{k}+4 windows.
4. **Lakota's path bandits (F4).** How long do Ambush 1-3 take with them (timeouts 340 / 340 / 370 s)? Does the aoe FALLBACK fire, and is Lakota ever in danger?
5. **The walk back to `LAK_STAND`.** Is the ground clear between the fights and her side?
6. **Pao'ka at her end.** Does the cougar 21269 fight her at points 26/27, and how far does that move the credit? The window is to c26+45.
7. **benilla texts.** -1000362..-1000369, the dialog titles, and Plucky's gossip (720, 738) and buffs are unverified.
8. **`DoEmote` with Plucky selected.** Does it reach `ReceiveEmote` (SHEET 7.9)?

## 5. Running split

- C++: i1 / i2 / w2. Rows: i3 / w1, with the `expect_fail` steps above.
- Reruns on one world:
  - Lakota and Pao'ka are back 300 s after their path end.
  - The panther is back 600 s after its death.
  - Grenka is gone 60 s after her fight.
  - Plucky is a chicken again 120 s after the last emote.
- The four Orko cards can share a world one after another. tn-get-the-scoop (One) runs apart.
- The rows update joins `depends` and lifts the `expect_fail`s when it lands.
