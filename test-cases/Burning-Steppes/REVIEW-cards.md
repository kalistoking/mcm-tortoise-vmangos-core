# Burning Steppes card review (tc/bp-cards from 4708ccc9d), 2026-11-14

Scope: the three cards built by `test-cases/Burning-Steppes/bp_cards.py`:
- bp-grark: Setup, Hand-in, Start, Ambush 1, Ambush 2, Drakes, Climb, Finale, End;
- bp-grark-lost: Setup, Hand-in, Start, Away;
- bp-klinfran: Setup, Without, Hello, Unmask, Cleaner, Clean.

The Grark cards play Orko, a level 60 Horde character, alone. bp-klinfran plays One, the level 60 Alliance character, alone. They were checked against:
- SHEET.md (the rows W, GL, KL and Q, the plan in 5 / 5.1, the open checks in 6, the lab notes in 7, the defects in 8.2, and the DECISIONS);
- the module's C++ (`fork/1181dev:modules/mod-zone-burning-steppes/src/burning_steppes.cpp`) and the core it calls:
  - `ScriptedEscortAI.cpp` (the lost check 307-327, JustDied 168-178, the respawn 345-348);
  - `Player.cpp` (GroupEventHappens 15977, GroupEventFailHappens 15994: it fails only INCOMPLETE quests);
  - `Commands.cpp` (`.quest status` 4276, `.respawn` 4979-5001) and the mangos_strings 539 / 542 (`.npc info`), 1504 / 1505 (`.npc aiinfo`);
  - The Cleaner in `mod-miscellaneous` (`random_scripts_0.cpp`: immunity at Reset, the 3 s empty-threat despawn, the despawn on evade, the Aggro text -1289010);
- the fork's SQL by `git show`:
  - `script_waypoint` 9520;
  - `creature_template` 9520, 9538, 9539, 14529, 14534, 14503, 9522, 9605, 7042, 7046;
  - Franklin's 145-point `creature_movement` loop;
  - every `creature` row on map 0 within 40 yd of the hops, the stand spots, the away spot A, the walk from the spawn to A, and Franklin's loop (with the faction templates for a Horde and an Alliance view);
- the judge and the runner in `crates/trt/src/testrun/`:
  - judge.rs: the 2 s lead of an `until` mark, a failed premise making the step cannot-judge, `is_fight` and the fight steps' refused-swing rule;
  - card.rs: `until`, `melee`, `walk_to` (150 yd, 170 s), `click`;
  - wire.rs: `who()` names a unit by its current OBJECT_FIELD_ENTRY;
- the Westfall review and wf_cards.py, sg_cards.py, the Wetlands, Western Plaguelands, Loch Modan and Thunder Bluff reviews, and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `bp_cards.py`, then `bp_cards.py --check`: up to date, 3 cards. The generator was CRLF at 4708ccc9d and is LF now. The generator and the cards have 0 CR.
- `lint-cards test-cases/Burning-Steppes`: 3 cards, 3 clean, 0 errors (teleport-floor: 10 points checked; the two `.go creature` hops to walking units are not checked, as for every moving unit).
- `play --dry` (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`): all three resolve ("self-contained", precondition `lab=false`). Steps: bp-grark 10, bp-grark-lost 5, bp-klinfran 7, one written by the runner in each.
- Every window was checked by a script over the generated cards: each `after` / `before` mark is set inside its own step, after comes before before, every Lua check has a Lua line between its marks, and every chat forbid has a say (a GM reply) inside its window.

| Card | As built | After the fixes |
|---|---|---|
| bp-grark | NO-GO (F1, F2, F3) | **GO** for the first runs |
| bp-grark-lost | GO with a vacuous check (F5) | **GO** for the first runs |
| bp-klinfran | NO-GO (F6, F7) | **GO** for the first runs |

## 1. Findings and fixes

**F1 (blocker, bp-grark): the follow between the fights could swing at summons still running in.**
- The follows in Start, the ambushes' text waits, Drakes, Climb and the Finale's pre-wait called `trtkg(true)`. In combat that ran the fight tick with the swing allowed.
- The ambush steps are fight steps (they hold melee). A swing from 9.9 yd at a summon still running in gives "swing refused: range", and in a fight step that is red anywhere in the step's span.
- The same tick in Drakes carried the aoe flag with a stale first-blow time from Ambush 2. A FALLBACK `.aoedamage` near point 30 would have killed the listed drakes before -1000879.
- Fix: every follow is `trtkg(false, true)`. With `ns` set, `trtkg` skips the fight branch and follows Grark on; a foe met on the way is left to the next wave's fight. The ambush text waits check the text first (`if trtSay[key] ~= nil then return true end`), so no follow tick runs after it. The fight ticks run only in the wave's own phases (no swing to +4 s, the swing to +20 s, then the fight to the deaths).

**F2 (bp-grark): the death count was one absolute counter, and wild deaths inflated it.**
- The C++ counts its own summons' deaths (`SummonedCreatureJustDied`) and speaks at 4, 8 and 11.
- The card counted every "X dies." line of the four names from the hand-in on. A wild dragonspawn or drake of the same name dying before a wave (to Orko on the way, to a Setup leftover, or to the fallback blow) would end that wave's fight early and move its clock.
- `trtD(n)` also shared its name with Westfall's `trtD` (a number there, a function here) while the Lua globals live until a relog.
- Fix: the wave's clock line sets `trtDB = trtDead` (in `trtfight0`). The fight ends at `trtDead - trtDB >= 4 / 4 / 3`. `trtwave(n, need)` records the time of the wave's last needed death in `trtKE[n]`, and `trtKT(n)` replaces `trtD(4 / 8 / 11)` for every window that hangs on it. The checks are `bp k1 dies=ok`, `bp k2 dies=ok` and `bp k3 dies=ok`, with the count recorded as `n=`. Only the "dies" lines are counted, never "You have slain".
- Residual: a wild death of the same names inside a wave's fight still counts. It is recorded, and a rerun tells it apart.

**F3 (bp-grark): the FALLBACK blow needed a blow to start its clock.**
- The aoe ran only 20 s after Orko's first blow (`trtB0`). If no blow ever landed (refused, or the foes not in reach), the fallback never fired and the escort could die.
- Fix: the aoe base is `trtB0 or trtWV + 40`, so it fires 20 s after the first blow or 60 s after the wave's text. The attack-start windows close at +20 s, so they are judged before any fallback. The aoe is passed only in the waves' fight phases. The Finale's wait at P is `trtfb(false)`: a foe in reach is swung at, but no fallback blow is fired where the shades appear.

**F4 (bp-grark): -1000888 is the Shadow of Lexlort's line, not Grark's.**
- `bs:275-279`: Lexlort says -1000888 (the SHEET's texts table). Grark's fake death comes one tick before.
- Fix: End's GL15 quote and the card's prose name Lexlort. The quote typo "a creature of 9%s" (it printed 99522, 99605, 97042) is fixed to the plain entry.

**F5 (bp-grark-lost): the -1000874 checks could not fail.**
- Away judged `bp n874=0` and a chat forbid of "get away with this incursion".
- Orko is beyond the lost check's 100 yd of Grark when the quest fails, far outside a say's range, so he can never hear the line whether Grark says it or not.
- Fix: both are dropped as checks. The count stays as a record (`bp n874=`), and the prose states the SHEET deviation. The `.gps` probe that served only the forbid is gone.

**F6 (blocker, bp-klinfran): the second click in Unmask would start the fight.**
- After the select Franklin's npc flags are 0. He is a neutral (1194), attackable unit, so a right-click attacks him.
- His Aggro by a non-hunter calls The Cleaner at once (`bs:508-516`), before the transform at s+10. Otherwise the click "has nothing to do" and the runner stops the run.
- Fix: the click is removed. The menu's close is read as the client's dialog state 1.5 s after the select (`bp dlg=none`, window `dc`..`dce`), next to the existing `npcFlags: 0.` at s+2 and the stand-still read at s+6.

**F7 (bp-klinfran): Cleaner had no premise and would go red on rows.**
- On rows Hello finds no option, Unmask is cannot-judge, but Cleaner still judged the name flip and the wire.
- Fix: a premise read at the step's start, `bp opt=1 s=set` (Hello's option count and Unmask's select clock). It fails on rows, so the step is cannot-judge there. The `trtS` clocks in the step tolerate a missing select.

**F8 (bp-klinfran): the pull was always held and never recorded.**
- The swing at t+4 ran whether or not Klinfran had already attacked.
- Fix: it is a named FALLBACK that runs only if One is out of combat (Klinfran has not attacked). It is recorded as `bp pull=fallback` or `bp pull=wire` after the hold. The hold's end has its own comment (it no longer says "before he follows Grark").

**F9 (bp-klinfran): Clean's `.respawn` was not robust.**
- The server selection at Clean is still Franklin's / Klinfran's guid: no `TargetUnit('player')` comes after the Hello click, and a Lua `ClearTarget` leaves the server's selection.
- On that guid `.respawn` respawns a corpse itself and respawns the grid for a gone guid, so both C++ paths bring Franklin back. On rows he is alive and untouched.
- The one gap was a Klinfran still alive (no despawn). Fix: `TargetByName('Klinfran the Crazed')`, and if he is alive, a recorded FALLBACK `.die` (`bp klin=die`) before `.respawn`. The prose states the 900 s spacing only for a run that shows "select a creature".

**F10 (bp-klinfran): trash and the lead line.**
- Trash was "n/a" with "nothing hostile stands within the aggro of the stretch". Hostiles to the Alliance do stand by Franklin's loop: a worg 3.6 yd from point 12, broodlings 0.8 yd from point 27 and 11.9 yd from point 96, a dragonspawn 5.4 yd from point 79, a scorpid by point 32, and a drake and the level 60 Hematos by points 91-92.
- They may pull One while GM is off, but monsters are not hostile to Franklin (1194) or Klinfran (90), and a `.aoedamage` near the neutral Franklin is forbidden (any damage calls The Cleaner).
- Fix: `trash = "keep"` with that reason, and a record of One's combat at the select (`bp lead=fight|idle`, before Franklin's place is read).
- The lead line said "One (neutral)". It now reads "One (Alliance): the content is of no side: Franklin is neutral (faction 1194) and 7636 has no race mask".

**F11 (all cards): line endings and a tool name in the prose.**
- The generator was committed CRLF. It is LF now.
- The Grark cards' prose said "trt takes no second Horde character". It now says "the runner".

## 2. The builder's deviations

| Deviation | Verdict |
|---|---|
| Windows the SHEET starts before a mark (w1-2..w1+4, f-1..f+3) start at the step's start | Accepted. A window cannot begin before its mark, and the step starts shortly before the event. |
| -1000879 judged against the eighth death (k2+50..130); the drakes seen 35..80 s from the step's start, with no mark of their own | Accepted. The card never waits on a line one mode may never produce. The clock is now `trtKT(2)` (F2). |
| 876, 878 and 880 allow 1 s before the death mark | Accepted. The say and the death line come in one server tick. |
| `gone 9520` not judged in bp-grark-lost | Accepted. At 127 yd the client's `gone` also comes from leaving range. The fail is read from the quest log and `.quest status`. |
| bp-klinfran: the surroundings read is a unit premise only | Accepted. Franklin alive, within 11 yd, out of combat; One's combat is recorded at the select (F10). |
| bp-klinfran: the second click judged `dlg=none` | Changed (F6): no second click; the client's dialog is read 1.5 s after the select. |
| bp-klinfran: the pull FALLBACK always held, not recorded | Changed (F8): gated on One out of combat, recorded. |
| KL18 (The Cleaner's say, the evade) not judged | Accepted. The say text is verified in `script_texts` (-1289010), but its timing hangs on the fight; recorded by the chat log. |
| Clean relies on an empty server selection | Changed (F9): the selection is Klinfran's guid; both C++ paths respawn him, a live Klinfran gets a recorded `.die`. |
| Run order: bp-grark-lost, bp-grark 900 s later, zone-quest-dummy-spells 900 s after that | Accepted. Grark is gone 900 s after each card, and `.respawn` cannot pick a vanished unit. |
| `trash = "clear"` on the Grark cards | Accepted. Every hostile by the path is within 50.5 yd of a Setup spot; the walk from the spawn to A passes only stronghold units 9-34 yd from S1 (inside its 55 yd clear) and the neutral Lava Crab at A (28 yd). |
| `trash = "n/a"` on bp-klinfran | Changed (F10): "keep" with the loop's hostiles named. |
| bp-klinfran depends on mod-miscellaneous | Accepted. The Cleaner's script (`random_scripts_0.cpp:1296`) lives there; without it The Cleaner has no AI and no say. |
| Lua names `trtDS` / `trtD(n)` | `trtDS` accepted (the established prefix, Westfall's convention). `trtD(n)` replaced by `trtKT(n)` (F2). |
| No `rows:` depends | Accepted until the rows land. |

## 3. Checked and sound

- **Lead faction and Setup.** Orko (Horde) leads the Grark cards: 4122 and 4121 are Horde only, and Grark (29), Nuzrak (29) and Lexlort (83) are friendly to the Horde. One (Alliance) leads bp-klinfran (F10). The Setup is god mode, the clear at the named spots (Grark cards only), one hop, the premises and the AI read. The dialogs, the follow, the fights, the walks, the gossip click and the turn-ins are a player's.
- **expect_fail and rows.** Only on i3 / w1: Start in the Grark cards (GL1 npcFlags 2, no -1000873), Hello in bp-klinfran (no option). Every later Grark step reads `bp nf=0` as its premise and falls to cannot-judge on rows. Unmask (`opts=1`) and Cleaner (`bp opt=1`, F7) fall to cannot-judge too. Without and Clean are green on both modes. No C++ world carries an expect_fail.
- **`.quest status`.** It prints "Quest ID: %u - [%s] - Rewarded: %s (%s)" (`Commands.cpp:4276`), then chain lines with no "Rewarded" and no 4121 id. The clauses use COMPLETE / No for 4122 at the accept (no objectives), Rewarded Yes after the turn-in, INCOMPLETE and COMPLETE for 4121, FAILED after the loss, NONE for 7636. GroupEventFailHappens fails only INCOMPLETE quests, so 4121 stays COMPLETE after Grark's death (GL16).
- **`.npc info` and `.npc aiinfo`.** "npcFlags: %u.", "Entry: %u." (539) and "Faction Template: %u." (542) match every clause. The AI class comes from the type name, so a substring is safe. The selection before each read is the unit named (Grark by pick, Franklin / Klinfran kept selected).
- **Despawns by wire.** `gone 9538` / `gone 9539` are summons' timed despawns, `gone 14534` is a forced despawn, and `seen 14503` is a new summon: each is a real destroy or create. No card judges a `Respawn()` of a living unit by wire; KL17 is judged by the name and the entry.
- **Death lines.** Only CHAT_MSG_COMBAT_HOSTILE_DEATH "X dies." is counted. The End's "Grark Lorkrub dies." and the ambushes' forbids use the same line.
- **Escort defence.** Orko alone, god mode on throughout. The swing starts only within 9.9 yd and after no blow for 4 s, is restarted at most every 2.5 s, and the named fallback is counted (`bp aoe=<n>`, F3). The summons attack the player and Orko stays in melee hold, so no chaser stays 24 s out of reach. Orko stays within the lost check's 100 yd of Grark by the follow, and walks ahead to P only when Grark is about at point 43.
- **Hops and spots, Horde view.** P, points 44, 45, 24, 30, 36 and 12 have no non-friendly spawn within 40 yd. Franklin's loop is 65 yd or more from every Grark spot, so the fallback's 30 yd and the Setup's 55 yd never reach him.
- **Windows.** Every window's marks are in its step. The chat forbids (`Grark Lorkrub dies.` per fight, `[FAILED]` in End, `You dare interfere` in Unmask) each have a GM reply inside. `.gm off` comes at least 2 s before every spawn read. The Lua state is reset at the Setup and at the hand-in (`trtreset`), with the new globals included.

## 4. Left open for the lab

1. **benilla's texts and dialogs.** All of -1000873 to -1000888, the quest frames of 4122 / 4121, Franklin's option text and the client's dialog state after the select are unverified.
2. **A friendly unit's death line.** Does the client print "Grark Lorkrub dies." for a friendly NPC (End, and the fights' forbids)?
3. **The wire after UpdateEntry.** Does `who()` name the transformed unit 14534 (the field update first), so `gone 14534` and `attack start by 14534` match?
4. **Klinfran's attack.** Does he attack One by line of sight within t..t+4, or does the pull fallback run (`bp pull=`)? Does The Cleaner take One from his threat list?
5. **The gossip pause.** Does an open gossip window hold Franklin, so the stand-still read (g3 vs g4) is not confounded?
6. **Wild deaths.** Is any `n=` above the wave's need? The dragonspawn by points 22-23 respawn after 500 s.
7. **The fights.** How long each wave lasts, and how many fallback blows it takes (`bp aoe=`).
8. **Klinfran's loop.** Do the loop's monsters pull One (`bp lead=`)?
9. **A live Klinfran in Clean.** Does `bp klin=die` ever show, and does the `.respawn` bring back the template's Franklin (14529)?

## 5. Running split

- Per world: bp-grark-lost first, bp-grark at least 900 s later, the capture card zone-quest-dummy-spells at least 900 s after bp-grark. bp-klinfran is independent of them.
- C++: i1 / i2 / w2. Rows: i3 / w1, with the steps above declared.
- The rows update joins `depends` and lifts the `expect_fail`s when it lands.
