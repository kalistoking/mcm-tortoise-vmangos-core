# Stormwind City card review (tc/sc-review from 5437e1b9b, builder commit 3cfa4ec5d), 2026-11-16

Scope: the seven cards `test-cases/Stormwind-City/sc_cards.py` built, plus one card this review adds:
- sc-bartleby: Setup, Accept, Fight, End, Turn-in;
- sc-dashel: Setup, Accept A, Thugs A, Dashel A, Abandon, Accept B, Dashel B (now with the scene), Turn-in;
- sc-katrana: Setup, Before, Accept, Pages, Turn-in;
- sc-the-attack-lost: Setup, Accept, Away, Back, Respawn;
- sc-the-attack-death (new): Setup, Accept, Wait, Meeting, Death, End;
- sc-the-attack-idle: Setup, Accept, Wait, Meeting, Idle, End;
- sc-the-attack: Setup, Accept, Spybot, Lescovar, Meeting, Kill, After, Turn-in;
- sc-master-wood: Setup, Rude, Emotes.

One, the Human Warrior, plays every card alone. The cards were checked against:
- SHEET.md (the M rows, R1, the Expected table, DECISIONS 1-6, the defects of 8.2, the open checks and the lab notes);
- the module on fork/1181dev (`modules/mod-zone-stormwind-city`, "sc" below) and the core it calls: `ScriptedEscortAI.cpp`
  (`JustDied`, the lost check, `ResetEscort`, the path's end), `Unit.cpp` (the kill credit before `AI()->JustDied`),
  `Commands.cpp` (`.quest status`, `.npc info`), `Map.cpp` / `CellImpl.h` (which cells the server updates);
  `script_waypoint`, `creature`, `creature_template` and `quest_template` in `sql/base` and the dated updates;
- the runner in `crates/trt/src/testrun/` (judge.rs: premises, `declare_expected`, `final_code`, `anchor_on`, the mark lead;
  card.rs: `walk_to`, `click`, `relog`, `melee`, `god_off_reason`; lint.rs);
- the models (Felwood, Desolace, Dustwallow, Barrens, Tanaris, Duskwood, Searing Gorge, Blackrock Spire's relog and death)
  and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.
The SHEET was not edited. Its open corrections are listed at the end.

Tool checks, after the fixes:
- `sc_cards.py`, then `sc_cards.py --check`: up to date, 8 cards. The generator, `sc_floor.tsv`, the cards and this file have 0 CR
  and no control characters.
- `lint-cards test-cases/Stormwind-City`: 8 cards, 8 clean, 0 errors, window-owner-maybe 0; teleport-floor: 12 points checked.
- `play --dry` (dist `trt-0.2.1-787508e4-b15a05c378`): all eight say "ok: the card resolves and is self-contained".

| card | as built | after the fixes |
|---|---|---|
| sc-bartleby | GO with a risk: on a rows world the Fight waits ran to their maxima (F4). | **GO** |
| sc-dashel | **NO-GO**: the scene's first line could come before the Scene step's start mark (F3), the 1713 forbid had the wrong window (F2), and DS3 was not read (F1). | **GO** |
| sc-katrana | GO (no finding of its own). | **GO** |
| sc-the-attack-lost | **NO-GO**: the 325 yd `walk_to` is refused by the runner, and the far spot freezes the Spybot (F6). | **GO**, with lab check L1 |
| sc-the-attack-death | (new, F8) | **GO**, with lab check L2 |
| sc-the-attack-idle | **NO-GO**: End had no premise and goes red unlisted on rows (F9). | **GO** |
| sc-the-attack | **NO-GO**: After had no premise (F9), and GL8's window was anchored on the wrong death (F5). | **GO** |
| sc-master-wood | **NO-GO**: MW5's charge was read with One standing on top of him, so "near" passed without any charge (F7); Emotes had no premise on rows (F10). | **GO**, with lab check L3 |

## The runner: an expect_fail step that falls to "cannot judge"

judge.rs: a broken premise makes the step Unjudged. `declare_expected` marks only Failed steps as expected, and `final_code` returns
5 only when every failure was declared. So a declared step that falls to cannot-judge does **not** count as the expected fail. It
shows as "nelze posoudit" and leaves the exit code alone. It is no finding, but it hides the known fail. So the cards keep each
declared step free of premises, so that it fails outright on rows. This was checked for every declared step:
- sc-bartleby Accept and Fight (on rows Fight passes bdies=0 and fails BA4);
- sc-dashel Accept A;
- sc-katrana Accept and Pages;
- every Attack card's Accept ("By your command" is never said);
- sc-master-wood Rude (MW1-MW3 and the charge never come).

Every later step on rows has a premise that fails there:
- the escort started (4593 heard), the first fight started, or 1640 complete;
- for Master Wood's Emotes, that he answered the first /rude;
- for the death card's End, that the Spybot is away.

Clicks on rows only reach units that exist there with npc flags: Bartleby, Dashel, Katrana, Bolvar and Tyrion are quest givers on
both modes. No click targets a module-only unit.

## Findings and fixes

- **F1 (sc-dashel, DS3)** The builder left the PvP flag unread ("`.npc info` prints no unit flags"). In fact `.npc info` prints
  mangos_string 542, "Unit Flags: %u." His template's unit_flags are 4608 (0x1200), with the PvP bit 0x1000 set. Fix:
  - the Lua chat parser stores `trtUF`, and `npcinfo()` clears it;
  - Accept A reads `math.mod(math.floor(trtUF / 4096), 2)` after the accept's `.npc info`;
  - `sc pvp=0` is expected (DS3, D4).
- **F2 (sc-dashel, Dashel A)** The forbid on 1713 (no scene in round A) ran from the step start. It now runs from o1 (the fight's
  end) to q1, which covers 1712+9.
- **F3 (sc-dashel, Dashel B)** Dashel says 1713 3 s after he is home (`m_nextPhaseDelayTimer` 3000). That can be before the start
  mark of a Scene step that follows the fight's end and its record. The scene is now part of Dashel B, with its windows from o2:
  - DS8: the three lines between o2 and sc3, and their order;
  - DS9: move and gone 4969, anchored on 1715;
  - DS10: COMPLETE at q3.
  The step timeout is 300 s.
- **F4 (sc-bartleby)** The Fight waits had no off flag. The Accept now sets `trtBaOff` when One is out of combat at acc+7, and
  Fight's waits end at once on such a world. The header now names the Warrior class chain (F11).
- **F5 (sc-the-attack, GL8)** The guards' respawn comes at whichever death is the second: Lescovar's `JustDied` with Marzon dead,
  or Marzon's with Lescovar dead (`sc:655-690`). GL8's gone 1756, seen 1756 x2 and seen 7779 now run from k1 (One's first blow)
  to k3 (6 s after the second death).
- **F6 (sc-the-attack-lost, Away)** The walk to Master Wood's place (325 yd) cannot work for two reasons:
  1. the runner does not walk a `walk_to` over 150 yd;
  2. more importantly, the server updates a creature only in the cells inside a square of the grid activation distance around a
     player (`Map::UpdateCellsAroundObject`, `Cell::CalculateCellArea`). That distance is `Visibility.Distance.Continents`, 250 on
     both lab worlds. Master Wood is 298 yd west of Tyrion along x, and Elling Trias (the first replacement tried) is 445 yd.
     Beyond the square the Spybot stands frozen, and its lost check never runs.

  Fix:
  - a named FALLBACK hop to Roman (`creature` 79816, a standing citizen at -8583.88, 633.13);
  - he is 253 yd from Tyrion's spot and at least 242 yd from every point the Spybot reaches in its first 30 s (points 1-8);
  - he is at most 195 yd from those points along either axis;
  - a `.gps` premise checks that One stands more than 225 yd from Tyrion's spot and less than 210 yd from it along either axis;
  - then 30 s there.

  The unused far-spot constant and its `.go xyz` fallback are gone.
- **F7 (sc-master-wood, Setup)** The hop puts One on Master Wood's own spot, so "within 3 yd 3 s after r5" passed with no charge.
  The Setup now walks One 8 yd out in front of him: down his three steps onto the street floor 101.02, open sky from 7 yd
  (vmapfloor). The fallback is a `.go xyz` proven by `sc_floor.tsv`. A premise then checks `sc d0 far` (more than 6 yd).
  `wood_dist` now reads near < 3, far > 6, mid between.
- **F8 (new card sc-the-attack-death)** Items 2, 3 and 4 can be judged by one lead (see below):
  - One strikes after the yell and fights for 4 s, with a premise that Lescovar is in combat (phase 13);
  - a self `.god off`, with the "Mode GOD : [OFF]" premise and `god_off_reason`;
  - `.die`, with the premise that One is dead;
  - checks in the 15 s after the death:
    - `gone 1754` (the lost check resets Lescovar);
    - at most six `gone 1756` (item 3);
    - `.quest status 434` reads `[FAILED]` (items 2 and 4);
  - then `.revive` and `.god on`;
  - End: the Spybot's respawn and Tyrion's flags 3.

  The `.god off` and `.die` are skipped when the escort never started, so a rows world does not kill One for nothing. The generator
  now writes `god_off_reason` when a card has one. Run order: lost, death, idle, attack.
- **F9 (sc-the-attack After, sc-the-attack-idle End)** Neither step had a premise. On rows, 434 stays INCOMPLETE, so COMPLETE (After)
  and FAILED (End) went red unlisted. Both now have the started premise.
- **F10 (sc-master-wood, Emotes)** On rows the eyes clauses would read the default AI's silence. A premise now checks that he
  answered the first /rude (`trtSay['1403']`).
- **F11 (quest chains, proven from `sql/base/tw_world_quest_template.sql`; the dated updates change only texts, and 434's PrevQuestId
  2746 is set again by 20260516210743)**:
  - 434 ← 2746 ← 2745 ← 350 ← 393 ← 392 ← 391 ← 389 ← 373;
  - 1640 ← 1639 ← 1638, next 1665;
  - 1447 ← 1246 ← 1245 ← 1244 ← 1243 ← 1242 ← 1241 ← 1274, next 1247;
  - 4185 ← 4184 ← 4183 ← 4182, next 4186.

  Every card's `quests_rewarded` matches. 1638, 1639, 1640 and 1665 carry RequiredClasses 1 (Warrior). One is the Human Warrior
  (card.rs LEAD_BASES), so he qualifies. The SHEET's "Human Paladin" is wrong.

## The module fixes (SHEET 8.2), and the steps that judge them

These are open fixes: each judging step is red on the C++ worlds until its fix lands, and is never accepted.

- **Item 1 (434's kill window): the builder's choice stands.** At point 20, fail 434 when Lescovar was not killed, and keep
  faction 12. This is the form a player sees as right, and the one the module can do cleanly:
  - the quest text credits the overheard conversation as the event, so the event credit at phase 10 is right;
  - option (a), credit only at the death, still leaves a player who missed the window with an INCOMPLETE quest that can never
    complete;
  - keeping him on 14 lets the Royal Guards (faction 11, hostile to 14) kill him with no credit to anyone;
  - the fix is one `GroupEventFailHappens(434)` at case 20, and GL10's faction read stays valid.

  Judged by sc-the-attack-idle **End** (`[FAILED]`).
- **Item 2 (no quest on the escorts)**: pass 434 to both `Start`s. Judged by sc-the-attack-lost **Back** (`[FAILED]` after the
  Spybot's lost check) and sc-the-attack-death **Death**. On Lescovar, fix 2 needs fix 4: the lost check calls the virtual
  `JustDied(nullptr)`, and his override skips the base that fails the quest.

  Fixes 2 and 4 together do not fail a killed-and-complete 434, for two reasons:
  - the kill credit (`Unit.cpp` about line 1230) lands before `AI()->JustDied` (line 1429);
  - `GroupEventFailHappens` fails only an INCOMPLETE quest.
- **Item 3 (phases 12/13 run every update)**: judged by sc-the-attack-death **Death**: at most six `gone 1756` in the 15 s after
  One's death. That allows two for the fixed single respawn and two for Marzon's despawn at his 60 s summon timer (`sc:798`), which
  respawns them again. Today it is one pair every update until the lost check. See lab check L2.
- **Item 4 (Lescovar's JustDied skips the base)**: judged by sc-the-attack-death **Death** (`[FAILED]` needs the base).
- **Item 5 (a pet's last blow)**: One is a Warrior with no pet. Named in sc-bartleby only.
- **Item 6 (Dashel's summon failure)**: cannot be provoked. Named in sc-dashel only.
- **Item 7 (the escort player's log-out)**: **one lead cannot judge it.** With the lead logged out of an empty city, no cell around
  Lescovar is updated (F6's square), so he stands frozen. At the login he resumes with the player present, and the defect never
  shows. A second player (a bot) near the library would keep the cells live. A logout card was drafted and dropped for this reason.
  Also, the fix as written leaves an offline player's 434 INCOMPLETE, because the escort base cannot fail a player it does not
  find. Named in sc-the-attack-idle.
- **Item 8 (Master Wood's shared count)**: needs two players. Named in sc-master-wood. A run aborted between the first and the
  fifth /rude leaves the count raised (lab note).

## Window check (by hand, every step)

Every window was checked for these points:
- its start and end marks exist in its own step;
- a read printed after its closing mark falls outside it;
- an `until`'s mark opens its window 2 s early (MARK_LEAD), and a plain mark has no lead;
- `anchor_on` searches from the clause's after mark (or the step start) to the step end;
- each chat forbid has a `.gps` reply inside its window;
- no `wait_for` waits on a line one mode may never produce (all waits are `until`s with a maximum and an off flag);
- every fight has `{ melee = true }` before its long wait, with `.god on`;
- every read of a spawn or a despawn comes after `.gm off` plus 2 s.

The windows found wrong are F2, F3 and F5. GL5 and GL6 are right because of the mark lead, and the death card's windows were
checked the same way.

## The builder's open points

- **Accepted:**
  - `trash = "n/a"` with a trash_why on every card;
  - SB1/SB2 inside Accept (point 2 is 3 yd from point 1; 11 s is enough);
  - SB5/SB6 anchored on 3791;
  - SB1's 5 s stop not read (the DisplayID read stands for it);
  - DS8/DS9 cut at 1712, with the thug stop read as "attack stop by 4969 on player";
  - BA5's faction read at the fight's end;
  - deaths counted by the Lua dies counter;
  - KP1 read in Accept;
  - the same-title quests (1447/1247, 4185/4186) read as an offered title, with the earlier quest out of the log;
  - quotes and texts unverified until a first run.
- **Fixed:** DS3 (F1), Master Wood's 8 yd Setup (F7), the lost card's far spot (F6), GL8 (F5).
- **FALLBACK blows:**
  - `.aoedamage 2000 8` hits only the lead's valid attack targets (`IsValidAttackTarget`), so it spares Tyrion, the guards and the
    citizens. It runs only in the Kill fight, where the Spybot is already gone and the Royal Guards are out in the garden.
  - `.damage 800` on Dashel (787 hp) goes through his DamageTaken hook, which stands him down at 20 % and does not let him die.
  - `.damage 2000` kills a thug (733 hp).

## Lab lessons applied

- Deaths are counted by "X dies." lines only.
- `.quest status` ("Quest ID: %u - [%s]") and `.npc info` (mangos_string 539/542) are read by their exact formats, with the unit
  picked before each read.
- Picks by name are always followed by a check of the selected name.
- Each swing is a face, then a 1 s wait, then the swing within 9.9 yd.
- Every `.aoedamage` is named, with its count recorded.
- `.god off` is used only with `god_off_reason` and its premise.
- No Lua state is assumed across a relog (none is left in the cards).
- Lead faction: One (Alliance) on every card, matching its content.
- Setup is the hop, god mode, the premises and the AI read; the judged parts are a player's accepts, clicks, fights, emotes and
  turn-ins.

## Lab checks left

- **L1:** the activation square holds on the lab world (`Visibility.Distance.Continents` 250; it shrinks only under load). Away
  records One's distance and its axis bound.
- **L2:** whether a ForcedDespawn and a Respawn in one update reach benilla as a `gone` line. If today's C++ reads none in Death,
  item 3's clause is blind and needs another read.
- **L3:** Master Wood's line of sight from the street (`IsWithinLOSInMap`) for the first /rude.
- The unverified texts and quotes on the first run of each card.

## SHEET corrections left for its owner

- One is the Human Warrior, not a Paladin.
- SB7 reads `[FAILED]` (module fix 2), not `[INCOMPLETE]`.
- The lost card needs the activation-square bound.
- Section 5 lacks sc-the-attack-death.
- Item 7 needs two players.

## Second review, 2026-11-16: the cards brought up to the rows package and the merged module fix

**Verdict: GO** after one fix (MW5). Tool checks after the fix: `sc_cards.py --check` up to date (8 cards), `lint-cards` 0 errors, `play --dry` of
sc-master-wood resolves. The module is read at fork/1181dev (`src/stormwind_city.cpp`, the merged fix).

Findings, each read against the module and the round's runs:

- **Lescovar's guards (GL2).** The walk targets (-8364.1, 406.8) and (-8353.9, 415.3) are `fix:805` and `fix:811` rounded to the wire's one decimal.
  Guard 1 is the lower guid after the sort (`fix:1040-1042`) and says the line (`fix:1139`), so each clause pins its guard by the guid's tail.
  The wire writes the walk as `move 1756 walk to x y z N pts T ms [guid]` (w2-20261116-035232, 3.5 s after the point), and `latest` reads each
  guard's last guid line by the step's end, where no later line of the guard came in any run. Accepted.
- **DS2.** Dashel's npc_flags 3 lose only the quest-giver bit (`fix:463`), so `npcFlags: 1.` is right; i2-20261116-070024 reads it at the accept. Accepted.
- **DS4 and the thugs.** The thugs are summoned and attack at once (`fix:447`, `fix:470`, `fix:474`, `fix:477`); both C++ runs show the two attack starts at the accept
  and no move of 4969. One holds at Dashel's spot, 11.4 and 12.3 yd from them: beyond the swing range (no refused swing) and inside the 30 yd target check,
  so the FALLBACK `.damage 2000` lands about 13 s and 18 s in, before the thugs' unreachable evade (24 s, `Creature.cpp:1084-1098`). No melee hold is right
  there: One never stands in reach. Accepted.
- **MW5 (fixed).** Both C++ runs (w2-20261116-034014, i2-20261116-071210) show `attack start by 8383 on player` 0.08 s after the fifth /rude, no wire move of 8383,
  and Master Wood 7.9 and 8.0 yd from One 3 s later. That is MoveCharge on a path that does not exist: `PointMovementGenerator.cpp:231-236` returns on
  PATHFIND_NOPATH without a spline, and the finalize (`PointMovementGenerator.cpp:248-262`) starts the attack at once. The `.gps` reads put the terrain above
  the city's floor at both spots (GroundZ 124.07 over FloorZ 101.02 at One's, 115.09 over 103.11 at his). The module asks for the charge right (`fix:1315`)
  and the rows use the same MoveCharge, so this is a core path fact the C++ itself shows, not a module defect and not the card's. The card kept judging a
  move and a 3 yd stand, so it was red on both modes for a reason no module or rows fix can change.
  **Fix:** the move clause is now a wire forbid (no move of 8383 within 2 s of the fifth /rude), the attack start stays expected, and the 3 s read now
  expects `sc d5 far` (over 6 yd). The header says why, and that a change of the map's path data turns both red, which is the cue to judge the move again.
- **The expect_fail.** No card carries one; no C++ world is touched by one.
- **Windows.** Every new clause's marks lie in its own step; the new wire forbid has the attack start line inside its window.

Reruns: all eight cards on a C++ world (i2 or w2) and on a rows world (i3 or w1). None has a run after the merged fix and the rows package; sc-master-wood
is the card this review changed.
