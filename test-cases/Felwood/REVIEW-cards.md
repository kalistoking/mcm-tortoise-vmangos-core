# Felwood card review (tc/fw-review from e04b378df, cards of e04b378df), 2026-11-15

Scope: the eight cards built by `test-cases/Felwood/fw_cards.py`:
- fw-beacon, fw-beacon-horde: Setup, Page, Accept, Turn-in, After, Beacon, Other page / Horde page;
- fw-niby: Setup, Reward, Show, Home, Cleanup;
- fw-oozes: Setup, Fight 1, Jar 1, Fight 2, Jar 2;
- fw-plant: Setup, Accept, Cleanse, Use;
- fw-arkonarin: Setup, Accept, Walk, Chest, Ambush, Out, Trey, End;
- fw-arkonarin-lost: Setup, Accept, Away, Lost;
- fw-arei: Setup, Flute, Accept, Walk, Stop, Ashenvale, End.

One (the level 60 Human Paladin) plays seven of them alone; Orko plays fw-beacon-horde alone. They were checked against:
- SHEET.md (all sections: the rows RS, NB, OZ, AK, AR, CP, AT, Q, D1-D13, the plans of 5.1, the open checks 6, the lab notes
  7.1-7.8, the defects 8.2, R1/R2, DECISIONS 1-10);
- the module's C++ (`modules/mod-zone-felwood/src/felwood.cpp`, "fw" below) and the core it calls: `ScriptedEscortAI.cpp`
  ("esc": the waypoint wait, the end-of-path check, `MovementInform`, `Start`), `Commands.cpp` (`.quest status`, `.npc aiinfo`),
  the temp summon kinds, the module's `script_texts` and waypoints (`swp`);
- the judge and the runner in `crates/trt/src/testrun/` (judge.rs: marks, `anchor_on`, `per_unit`, premises; card.rs: `until`,
  `melee`, `click`; wire.rs: the `seen` / `gone` / `move` creature forms and the `go+` / `go~` / `go-` game object forms;
  lint.rs: the window-owner checks);
- the models: `Alahthalas/REVIEW-cards.md` (this format), `Tanaris/ts_cards.py` (the shared `LUA_TS` helper), av-ruul (an
  Orko-only card) and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from
it; the SHEET rows and plans that named the old forms and windows were corrected in the same commit.

Tool checks, after the fixes:
- `fw_cards.py`, then `fw_cards.py --check`: up to date, 8 cards (7 changed; fw-beacon unchanged). The generator, the SHEET,
  the cards and this file have 0 CR.
- `lint-cards test-cases/Felwood`: 8 cards, 8 clean, 0 errors, 0 warnings (window-owner-maybe 0, was 8; teleport-floor:
  1 point checked).
- `play --dry` (dist `trt-0.2.1-787508e4-b15a05c378`): all eight say "ok: the card resolves and is self-contained".

| card | as built | after the fixes |
|---|---|---|
| fw-beacon | GO (no finding of its own). | **GO** for the first runs. |
| fw-beacon-horde | GO, a prose fix only (F9). | **GO** for the first runs. |
| fw-niby | GO with warnings: three window-owner-maybe windows (F6), one wrong quote (F10). | **GO** for the first runs; 7.1 decides whether the Paladin seat holds (DECISIONS 8). |
| fw-oozes | GO with a risk: an ooze cast in the Setup fell outside the f1+1 window (F3). | **GO** for the first runs, with 7.2. |
| fw-plant | **NO-GO**. F1: CP2/CP3 and both premises read `seen` / `gone` on game objects, a form the wire never writes for them; F4: CP6 read the chat log for an aura gain; F5: an empty quest title matched any quest. | **GO** for the first runs, with 7.7. |
| fw-arkonarin | **NO-GO**. F2: points 40 and 41 were judged on the wrong lines (-1001151 / -1001152 for -1001152 / -1001153), so AK8 and AK9 were red on every C++ run; F8: a 700 s timeout under a walk that can need more. | **GO** for the first runs, with 7.3-7.5. |
| fw-arkonarin-lost | GO, a quote fix only (F10). | **GO** for the first runs, with 7.8. |
| fw-arei | GO with warnings: five window-owner-maybe windows (F6), AR14's despawn window too tight (F7), a 600 s timeout (F8). | **GO** for the first runs. The step "Ashenvale" judges the fixed module (item 2): red on the C++ worlds until that fix lands, an open fix, not accepted. |

---

## 1. Findings and fixes

### F1 (blocker, fw-plant Setup, Cleanse, Use; CP2, CP3). Game objects were judged with the creature forms
The Setup premise read wire `seen 164886`, its forbid `gone 164886`; Cleanse judged `gone 164886` (CP2) and `seen 164882`
(CP3); the Use premise read `seen 164882`. The wire writes game objects as `go+ <entry> state n at x y`, `go~` and `go-`; `seen`
and `gone` are creature lines only. So the premises failed (the card cannot-judge everywhere) and CP2 / CP3 could never pass.
**Fix:** `go+ 164886` / `go- 164886` in the Setup, `go- 164886` and `go+ 164882` in Cleanse (r..r+3), `go+ 164882` as the
Use premise. The SHEET's CP2, CP3 and plan lines say the same.

### F2 (blocker, fw-arkonarin Chest, Ambush; AK8, AK9). Points 40 and 41 were off by one line
`fw:397-411`: point 40 says -1001152 (SAY_FOUND_EQUIPMENT) and changes her to 11018; point 41 says -1001153 (SAY_ESCAPE_DEMONS)
and summons the three Legionnaires. -1001151 is her aggro line (`fw:353-356`, 25 %). The card waited for 1151 at point 40 and
1152 at point 41, so the Chest mark p40 came from her first fight (or never), and AK8 / AK9 were red on every C++ run.
**Fix:**
- Chest: `heard("1152")` sets p40; the say read and its clause are on 1152; the defend hold runs to 1152+10.
- Chest also judges the three `seen 9862` in p40..p40+9 (they come 4 s after 1152, inside Chest's hold).
- Ambush: its `until` waits for 1153 (mark a); the read judges 1153 against 1152 (0..9 s).
- The aggro line 1151 is recorded (`trtyes('1151')` in the `lr` record).
- The SHEET's text list, AK8, AK9, the plan and the rows plan (point 40 -1001152, point 41 -1001153) are corrected.

### F3 (major, fw-oozes Fight 1, Fight 2; OZ3, OZ4). The first cast could fall before its window
GM was turned off in the Setup, next to the ooze. With GM off and One within 11 yd an ooze aggroes at once and casts about 3 s
later, so Wither Touch could come during the Setup's reads, before f1 (the first blow) and outside f1+1..f1+7.
**Fix:** GM stays on through the Setup and the reads. Fight 1 starts with mark `g1`, then `.gm off`, then the pick; OZ3 is
"Cursed Ooze gains Wither Touch." in g1..g1+20. Fight 2 does the same with `g2` and Dark Sludge (OZ4, g2..g2+20). The notes say
the jars have no quest gate (no conditions row; the module's SpellHit `fw:226-230`, `fw:263-267` reads no quest).

### F4 (major, fw-plant Use, CP6). The buff was read in the wrong log
"You gain Songflower Serenade." is an aura gain: the combat log writes it, the chat log never does.
**Fix:** CP6 reads log `combat`.

### F5 (minor, fw-plant Accept, Cleanse). An empty quest title matched any frame
The accept and turn-in presses passed an empty title, so any quest frame would be pressed.
**Fix:** `QT_PLANT = "Corrupted Songflower"` (quest 4113, repeatable; 164886 is its giver and ender).

### F6 (major, fw-niby and fw-arei). Eight window-owner-maybe windows
Each had its `after` mark in an earlier step and a window that could reach past that step's end, so the judge could cut it.
**Fix:**
- fw-niby:
  - NB2 (14469's move in r..r+3) moved into Reward, which now holds to r+3.5;
  - Show sets mark `pg` at r+7.5 and judges `seen 659` in pg..pg+7 (NB4);
  - Home sets mark `hm` at r+52.5 and judges the home move in hm..hm+9.
- fw-arei:
  - AR5's moves count from s3 (Walk's start) for 35 s;
  - AR8's summons are judged in Walk, anchored on her wire move to point 36 (`anchor_on` "to 6574.6 -1204.6 ", 14 s): the
    summons come in the server tick of -1001163, before the mark that line sets;
  - AR10's deaths count from s4 (Stop's start) for 130 s; the death record is armed at the end of Walk.
- The rest of the cross-step windows (listed by a scratch scan) are mark-pair premises closed inside their own steps, Use's
  `go+` premise inside Cleanse's hold, and the ooze Jar premises that Fight 1 / Fight 2 cover.

### F7 (major, fw-arei End, AR14). The despawn came after its window
Point 36 has a 19 000 ms wait (`swp`). In `esc:247-283` the wait counts only out of combat, the pause does not stop it, and the
end-of-path check (`DisappearAndDie`) runs before the pause check. So she disappears about 19 s after her evade, not "at once".
-1001167 comes at about k3+16, the despawn at about k3+19.
**Fix:** End holds to 1167+13; AR14 is `gone 9598` in t..t+12; the quotes of 1165, 1166, 1167 and the transform give the timings.
SHEET AR14 is corrected.

### F8 (major, fw-arkonarin, fw-arei). The run could outlast the card
fw-arkonarin can wait up to 340 s for a respawn before the walk, and fw-arei's walk is 951 yd at 3.08 yd/s (about 310 s) plus
fights.
**Fix:**
- Timeouts: fw-arkonarin 700 to 1000 s, fw-arei 600 to 900 s.
- The escort `heard` caps: 1150 up to 320 s (the t34 window 110..320), 1163 up to 560 s.
- Exact death counts where no native can add one: Trey `max = 1`, the Stomper `max = 1`, the Wanderers `max = 2`.
- No max where a native can add a death: the Legionnaires (native 9862, guid 40617, stands 18 yd from the chest) and the oozes
  (neighbours 26-34 yd off, inside the FALLBACK's 30 yd `.aoedamage`).

### F9 (minor, fw-beacon-horde). A tool name in the card's prose
The lead line named the tool. **Fix:** "Lead faction: Orko (Horde): 4102 is Horde only, Maybess is the Horde druid; Orko
plays alone (the card needs one Horde seat)."

### F10 (minor, fw-arkonarin, fw-arkonarin-lost, fw-niby). Quote texts and a speed
- AK3: -1001148 is "I am ready, $N. Let's find my equipment and get out of here." (both Arko'narin cards).
- NB3: "Stand back! Stand clear! The infernal will need to be given a wide berth!"
- Arko'narin walks 2.5 yd/s as 11016 and 2.98 yd/s as 11018 after point 40 (the card and the SHEET plan said 2.98 throughout).
- The quotes for AK7, AK8 and the Legionnaires' `seen` are corrected to the fixed lines (F2).

---

## 2. The builder's points

- **The `ts ` prefix** on the Lua clauses (`ts said1164=yes`, `ts say1152=ok`): it comes from the shared `LUA_TS` helper
  copied from Tanaris, whose `trtyes` returns `ts said...`. The clauses match their producer. Accepted.
- **Orko alone on fw-beacon-horde:** the header and the party match av-ruul (`party = ["Orko"]`); 4102 is Horde only.
  Accepted (DECISIONS 1).
- **The gossip pages by a tolerant substring,** with `trtgt` recording the whole text: accepted.
- **`trash = "n/a"`:** consistent with the SHEET's "no hostile within 40 yd" for the druids, Niby and the plant; on fw-oozes
  the oozes are the subjects. Accepted.
- **The jar's gate:** no 4512 requirement in `item_template`, `conditions` or the module (F3). Whether the spell DBC needs it
  stays lab question 7.2.
- **4261 completes at the accept** (DECISIONS 2, data kept): AR4 reads "[COMPLETE]" green on both modes. Accepted.
- **AR15 has no player way** (all three summons are fought): confirmed; it stays recorded.
- **No `rows:` depends; the open D's are called open.** Accepted.
- **fw-arkonarin-lost leaves by `.go xyz`** (DECISIONS 7) and **fw-niby plays on a Paladin** (DECISIONS 8): as decided.

---

## 3. Checked and sound

- **The decisions in force are what the cards judge:**
  - items 1 and 2 are module fixes the rows copy: "Ashenvale" judges -1001164 and its order before -1001165 (the fixed
    behaviour, never expect-failed); item 1 is prose and recorded only (no player way);
  - R2 (the rows replace 4443's end script): no card step depends on the old script;
  - CP5, AT1 and AT2 stay U; module defects 4-11 are notes the cards never meet.
- **Every row of SHEET 8.1 is judged in its window:** RS1-RS8 (both beacon cards), W2, NB1-NB7, OZ1-OZ4, CP2, CP3, CP6
  (CP1 premise), AK1-AK5, AK7-AK9, AK11-AK16, AK19, AR1-AR5, AR8-AR10, AR12-AR14, and AR11 as the fixed behaviour (item 2);
  AR6, AR7 recorded. The windows are set from marks of their own step (F6), and the lint finds no window owner left unproven.
- **The fights:** `{ melee = true }` comes before every long fight wait; `.god on` stays on except where the card needs the
  aggro (fw-oozes, after the marks); every FALLBACK `.aoedamage` has a recorded count; deaths are counted by "X dies." lines
  in the combat log.
- **The `.quest status` reads** match "Quest ID: %u - [%s] - Rewarded: ..." with its states, and SELF comes before each read.
- **The Setups** are the shortest legal way in (one hop, god mode, the cited quest or item only), with GM off and the 2 s
  visibility wait before a judged part, except fw-oozes where GM off is the start of the fight (F3).
- **No task ids and no tool name** in the card prose, the generator or its comments (the `sources` label is the repo name).

---

## 4. Left open for the first runs

1. **Item 2 is not in the module yet.** Until it lands, "Ashenvale" is red on i1/i2/w2 (1164 never said). With the fix the
   dialogue runs 1164 k3+4, 1165 k3+7, 1166 + transform k3+14, 1167 k3+19, the same second as her despawn: check that 1167 and
   the group credit (AR13) come before `gone 9598`; if not, the fix has to delay the despawn.
2. **AR15's premise** (prose and SHEET): "paused at point 36 for the rest of her 50 min" looks wrong. The end-of-path check
   runs before the pause check, so she disappears 19 s out of combat after the stop whether the summons died or not. Read it
   in the lab before item 1 is built on it.
3. **fw-arei's stop:** the anchor text "to 6574.6 -1204.6 " is the navmesh end point as the wire rounds it; a fight on her
   last leg could push the summons past anchor+14; she can kill a summon before Stop starts (the deaths count from the end of
   Walk, so it still counts, but check the record).
4. **fw-arkonarin:** the native Legionnaires at the ambush (40617 at 18 yd, 40440 at 67 yd) can add deaths and pulls; the
   hostiles of Shadow Hold, the follow in the cave, the p14 / p34 / p104 times (7.3); the cage and the chest (7.4); the
   respawned 11016 (7.5).
5. **fw-oozes:** the jar on a corpse vs a living ooze, and whether SPELLHIT fires on a corpse (7.2); the FALLBACK's 30 yd
   reaching the neighbours.
6. **fw-plant:** the click on a game object quest giver, the turn-in frame and the cleansed plant's click (7.7).
7. **fw-niby:** `.quest add 7603` and the turn-in on a Paladin (7.1); if refused, NB1-NB7 become U and the card is dropped.
8. **fw-arkonarin-lost:** the `.go xyz` spot beyond 100 yd and the lost check's 5 s period (7.8).
9. **fw-arei's walk:** the Toxic Horrors and Irontrees on points 0-35 (7.6).
