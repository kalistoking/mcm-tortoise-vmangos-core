# Arathi Highlands card review (tc/ah-cards from f68e6fb19), 2026-11-14

Scope: the six cards built by `test-cases/Arathi-Highlands/ah_cards.py`:
- ah-sunken-treasure: Setup, Accept, Walk, Cave, Back, End, Turn-in;
- ah-sunken-treasure-lost: Setup, Accept, Away, Back;
- ah-death-from-below: Setup, Accept, Waves, Credit, Turn-in (Wave 1, Wave 2 and Wave 3 merged by F2);
- ah-death-from-below-lost: Setup, Accept, Away, Back;
- ah-new-plague: Setup, Accept, Bottom, Hammerfall, Jorell, Escape, Finish, Gone, Turn-in;
- ah-new-plague-lost: Setup, Accept, Away, Back, Return.

Orko (Horde) leads the four Faldir's Cove cards and One (Alliance) the two Kinelory cards, each alone. They were checked against:
- SHEET.md (the rows PH, SH, KI, Q and D, the plan 5 and 5.1, DECISIONS, the open items);
- the module (`fork/1181dev:modules/mod-zone-arathi-highlands/src/arathi_highlands.cpp`, 481 lines) and the core's `ScriptedEscortAI.cpp`, `Commands.cpp` (`.aoedamage`, `.respawn`, `.quest status`, `.npc aiinfo`);
- the fork's SQL by `git show` / `git grep`: `tw_world_creature.sql`, the creature templates, `20260510092659_world.sql`, `script_waypoint` 2768 / 2610 / 2713 and `faction_template`;
- the runner's card code (card.rs: the anchor windows and the step holds);
- the Searing Gorge, Westfall, Ashenvale, Durotar, Loch Modan, Undercity, Thunder Bluff and Teldrassil reviews.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator, and the cards were regenerated from it. One SHEET line was corrected (SH6, F4).

Tool checks, after the fixes:
- `ah_cards.py`, then `ah_cards.py --check`: up to date, 6 cards. The generator, the cards and this file are LF (0 CR).
- `lint-cards test-cases/Arathi-Highlands`: 6 cards, 6 clean, 0 errors (teleport-floor: 12 points checked).
- `play --dry` (dist release 0.2.1-1d893d3ab-ba2e0c9c32): all six resolve ("self-contained", precondition `lab=false`). Steps: sunken 8, sunken-lost 5, death-from-below 6, death-from-below-lost 5, new-plague 10, new-plague-lost 6 (each count includes one step written by the runner).
- A per-step mark check over the six cards: every `after` / `before` mark of every clause is set inside its own step, and in order.

| card | as built | after the fixes |
|---|---|---|
| ah-sunken-treasure | **NO-GO** (F1: Turn-in is red on rows; F5: End's `gone` window opens after the despawn; F6: the surges' `attack start` comes before its window) | **GO**. C++: green expected. Rows: Accept declared; every later step cannot-judge. |
| ah-sunken-treasure-lost | **GO** (minor F7) | **GO** |
| ah-death-from-below | **NO-GO** (F1; F2: the waves overlap, so wave 2's `seen` falls in Wave 1's step; F3: Credit's premise always holds; F4: the credit window d..d+3 misses the wave timer; F12: the Accept hold pushes wave 1's window late) | **GO**. C++: green expected. Rows: Accept declared; Waves, Credit and Turn-in cannot-judge. |
| ah-death-from-below-lost | **GO** (minor F10) | **GO** (F10's run order) |
| ah-new-plague | **NO-GO** (F1; F5: Gone's `gone` window opens after the despawn; F9: a Jorell never targeted stalls the escort) | **GO**. C++: green expected; KI5 and Jorell's house stay open for the lab. Rows: Accept declared, the rest cannot-judge. |
| ah-new-plague-lost | **NO-GO** (F8: the away leg passes 25 yd from a Hammerfall Grunt; a fight blocks the lost check) | **GO** |

---

## 1. Findings and fixes

### F1 (blocker; sunken, death-from-below, new-plague; rows). Turn-in has no premise
On i3 / w1 the event quest never completes (D6), so the Turn-in's `[COMPLETE] - Rewarded: Yes` is red, not cannot-judge. Also, the click came right after a `pick`, and the giver can be out of the quest-giver reach (5.56 yd): Shakes may be tens of yards off after the waves, and Draxlegauge and Quae are at the edge.

Fix:
- `turnin_premise`: a quest-log read `tq` (`ah q=complete`) at the step's start is the step's premise.
- `near_click`: the lead selects the giver, follows it (`FollowUnit`) until it has stood within 9.9 yd for five ticks in a row (follow stops at 3 yd), then clicks. This is the Westfall pattern.

### F2 (blocker; death-from-below; C++). The waves overlap the step cuts
The wave timer (`m_uiEventTimer` 20000, `ah:171-181`) runs whether or not the lead is still fighting. Only Shakes's evade re-arms it (`esc:197-211` → Reset). So w2 lies anywhere in w1+20..w1+40, and wave 2 can arrive while wave 1 is still being fought. The builder cut Wave 1 at the naga yell + 19 and Wave 2 at + 38 using Lua clocks. At the lab's damage output, wave 2's `seen` can fall in Wave 1's step, so Wave 2 goes red.

Fix: one step, Waves.
- The fights run in three `until`s. Each ends at its wave's death count, at Shakes's wave-3 line, or 18 s after the wave. After each fight an `.aoedamage` FALLBACK (30 yd) kills any naga left standing before the next wave.
- The windows are wire windows, so they do not depend on where the fights end:
  - wave 1: `seen 2595` ×2 and `2596` ×1 in a15+2..a15+12, where a15 = acc+15 and a premise checks that a15 came on time;
  - wave 2: anchored on the step's first `seen 2595`, +19..+45, with 2 raiders per unit;
  - wave 3: anchored on the first `seen 2595` after a15+15 = acc+30, +19..+45, with 2 raiders and 1 sorceress;
  - the "hold them now" line: w1+39..w1+82 by the record's clocks.

### F3 (blocker; death-from-below Credit; rows). Credit's premise always holds
The premise matched "ah wave3 dead", and the Lua line printed it on every world. Fix: a read `pd` of the eighth death's clock, set only when all eight naga died (`ah naga8=yes`).

### F4 (major; death-from-below Credit; C++). The credit window misses the wave timer
After wave 3, the check first runs when the 20 s timer ends, then every 1 s (`ah:276-291`). If Shakes fought the last naga, his evade re-arms the timer. So the credit comes at d+20 in that case, and at most a second after max(d, w3+20) otherwise. The SHEET's d..d+3 would fail on a correct C++ run.

Fix:
- the window is d..d+22;
- the `until` waits up to d+26;
- the `qc` read now comes after the `until` (it came before it);
- SHEET SH6 and plan 5.1 were corrected to match.

### F5 (major; sunken End, new-plague Gone; C++). The `gone` windows open after the despawn
The credit step went on reading for about 2 s after the credit, so End's / Gone's start mark came later. Kinelory despawns at once at point 34, and Phizzlethorpe within seconds of point 20 (`esc:252-283`). The windows h+1..h+6 and h..h+3, counted from the next step's start, could miss the `gone`.

Fix:
- Back now ends at -1000271, and Finish at -1000956 / -1000957.
- The `until` on the quest log's complete (mark h), the credit's clock and the `qc` read and check moved into End / Gone.
- The premises are the lines (`has271`, `has956`).
- The `gone` windows run from the step start: +16 for Phizzlethorpe, +14 for Kinelory. They cover the credit at p19+5..9 / q+4..9 and the despawn.
- No ALIVE across the despawn: `DisappearAndDie` may put 0 hp on the wire in the credit's own tick.

### F6 (major; sunken Cave; C++). The surges' `attack start` comes before its window
`JustSummoned` calls `AttackStart` on the professor at the summon (`ah:109-112`), up to 1.5 s before the lead's scan sets mark s. Fix: the window runs from the walk to the cave (`cv`) to s+4, like the `seen` window.

### F7 (minor; sunken Walk, sunken-lost Away, new-plague Bottom, new-plague-lost Away; rows). A turn can pass for a walk
The move premises (`move 2768` / `move 2713`) could match a facing packet on a rows world, where the unit turns to the clicking player. Fix: a second premise, the accept's line in the record (`has264` / `has948`). On rows there is no hook and no line.

### F8 (major; new-plague-lost Away; C++). The away leg is inside a grunt's aggro
The old first leg, to (-1391.4, -2931.2), passed 25.5 yd (3D) from Hammerfall Grunt 11535 at (-1433, -2976, 42), which wanders 5 yd. It also crossed an object overhang at (-1414.4, -2997.6). A fight on the way blocks the lost check, which runs only out of combat (`esc:307-327`).

Fix:
- `KIN_AWAY` = (-1398.0, -3022.0) then (-1383.4, -2923.2): 32 yd east, then 100 yd north.
- Both legs pass a smooth floor check (vmapfloor, no structure) and stay 40 yd or more from the grunt and from every other hostile spawn.
- The end spot and its `.go xyz` FALLBACK are unchanged (121 yd).

### F9 (minor; new-plague Hammerfall / Jorell / Escape; C++)
If the lead never took Jorell as his target:
- Hammerfall waited 120 s;
- Jorell then held a melee wait for 60 s while the escort walked on;
- Escape fell to cannot-judge on `jorell=yes`.

Fix:
- Hammerfall also ends on -1000952.
- Jorell's `until` returns at once when Jorell was never taken.
- Escape's premise is `has949` (the walk is on). Jorell's own premise stays.

### F10 (minor; both Death From Below cards; prose and run order). `.respawn` cannot bring Shakes back
After the lost card, Shakes is gone for 400 s. `.respawn` acts on the server's selection, and the client's `ClearTarget` leaves that selection on the lead, so the Setup's FALLBACK cannot undo the 400 s.

Fix: the RERUN prose and the Setup's why-text now say:
- run ah-death-from-below first, then -lost;
- wait 420 s or more after the lost card before either card again on the same world.

### F11 (minor; all; quotes). `ah:` citations off
The citations now point at the module's real lines:
- Phizzlethorpe:
  - accept `ah:115-126` (faction 119, say 120, Start 123);
  - points 4 / 5 / 8 / 9 / 10 / 11 / 19 / 20 at `ah:73-100`;
  - Aggro `ah:104-107`, JustSummoned `ah:109-112`;
  - path end `esc:252-283`.
- Shakes:
  - accept `ah:305-307`;
  - waves `ah:194-214`, naga yell `ah:233-244`, run and threat `ah:252-259`;
  - the wave-3 say `ah:197-198`, the credit `ah:216-231` / `ah:276-291`.
- Kinelory:
  - accept `ah:450-452`;
  - Bear Form `ah:356-360` / `ah:411-436`;
  - credit `ah:396-399`.

### F12 (major; death-from-below Accept; C++). The SH3 hold pushed wave 1's window late
The SH3 forbid (no move of 2610) held the Accept step to acc+18. The Waves step therefore began after wave 1's earliest time, and wave 1's mark could not be acc+8 as the builder assumed (a mark set at the step's start).

Fix:
- the SH3 window is acc..acc+8, which still lies before the first wave and before Shakes's first fight;
- Accept now ends near acc+10;
- the mark a15 is set at acc+15 by an `until` and checked by the premise `a15=ok`.

---

## 2. The builder's points

| point | verdict |
|---|---|
| Away spots replaced: Sunken (-2138.5, -1984), 125 yd; Death from Below (-2071.3, -2142.8), 114 yd, inside Shakes's 150 yd; Plague (-1383.4, -2923.2), 121 yd, each with a `.go xyz` FALLBACK | **accepted** for the end spots: each is beyond the 100 yd lost check, standable, and 45 yd or more from every hostile spawn. Plague's first leg is replaced (F8). |
| Orko does not stand 3 yd NW of Shakes (water round the dock) | **accepted**: the naga run to (-2109.8, -2017.0), 26 yd from Shakes, inside the lead's pick by name. The melee hold walks him in, and the defence picks by name, not by Shakes's target. |
| Wave 2 / Wave 3 cut at the naga yell +19 / +38 | **replaced** by F2: the wave timer and evades make the cuts unsafe. |
| Jorell's wire premise dropped; record and alive check only | **accepted** (KI8 is recorded in the SHEET, not judged); F9 for the stall. |
| The surges' `seen` from the cave start to s+2 | **accepted**: nothing else summons a 2776 there. The `attack start` gets the same start (F6). |
| Anchor windows: does the runner hold the step? | **settled**: yes. The runner holds a step open until its windows end, anchor windows included. An anchor not seen within 15 s of the last action adds nothing, and is cannot-judge if it never comes. A window counted from another step's mark is cut at that step's end. No extra hold is needed. |
| expect_fail i3/w1 Accept on all six | **accepted**: it matches the SHEET's table (R1: no rows for 665 / 667 / 660). No C++ world has an `expect_fail`; module defects are prose only; no `rows:` depends. With F1, F3 and F7, every later step is cannot-judge on rows through its premises. |
| Escorts: the defence tick, UnitHealth <= 0, an AssistUnit token, swings within 9.9 yd, `{ melee = true }` before long fights, the `.aoedamage` FALLBACK after the windows | **accepted**. `.aoedamage` hits only valid attack targets (`Commands.cpp:2954`, `IsValidAttackTarget`), so every escort is spared: 113 (Phizzlethorpe's escort faction) is friendly, 390 (Shakes) is neutral and not at war, 231 (Kinelory) is Alliance. |

## 3. Checked and sound
- Lead factions: Orko for 665 / 667 (open to every race; the Blackwater Raiders are neutral); One for 660 (Alliance only; the foes are Hammerfall's Horde).
- Setup is god mode plus one `.go creature` hop to the subject (no game_tele names the place), the premises and the AI read. Every judged part is played with GM off.
- Hostile spawns in 3D, with the fork's SQL and 21-23 yd aggro: nothing within 45 yd of Phizzlethorpe's path or the cove legs, of Shakes, of the naga spawn and their run, of the away spots, or of Kinelory's camp.
- Kinelory's own path passes about 30 Horde units, all the quest's content and played (SHEET item 7):
  - Jorell at 2.3 yd;
  - four Forsaken Bodyguards and a Courier at 2.4-9.4 yd, points 15-19;
  - grunts and peons at 5-25 yd.
- Every chat forbid has a `.gps` reply inside its window. No `wait_for` waits on a line that one mode never produces. `.god on` stays on throughout.
- Quest state is read by `.quest status`. benilla's texts and frames are recorded only, as tolerant words. The gossip list reads two values per quest.

## 4. Open for the lab
- KI5 Bear Form needs 5-7 s of continuous combat. A target switch mid-fight can mis-anchor the `attack start` window (the first `attack start by 2713`).
- Whether Kinelory survives Jorell's house (four bodyguards, the courier, Jorell; SHEET item 7): played by default, with a GM clear only if a C++ run loses her.
- benilla's texts, chat types and quest frames (every text check is a tolerant word).
- PH7's -1000269 / -1000270 timing when the surges' fight runs long (the escort's wait timer freezes in combat, `esc:248`).
- The naga of a late wave lingering by the dock in death-from-below-lost's Back (recorded only).
- How long the Accept step of death-from-below takes (expected about acc+10). The premise `a15=ok` reports it if it ran past acc+16.
