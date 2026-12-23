# Silverpine Forest card review (tc/sp-cards from fa564f0ed), 2026-11-11

Scope: the three cards built by `test-cases/Silverpine-Forest/sp_cards.py` with `sp_floor.tsv`:
- sp-erland-lost (`Escorting-Erland/`): Setup, Accept, Away, Back;
- sp-erland-escort (`Escorting-Erland/`): Setup, Accept, Help, Path, Credit, Rane, Quinn, Leave, Turn in;
- sp-astor (`The-Deathstalkers/`): Setup, Quest, Talk, Turn, Vanish, Kill.

The Erland cards play Orko (Horde) alone. sp-astor plays Rogo (Horde rogue) alone. They were checked against:
- SHEET.md (sections 1, 5 and 5.1);
- the module (`fork/1181dev:modules/mod-zone-silverpine-forest/src/silverpine_forest.cpp`, cited `sp:<line>`) and its README;
- the core it calls: `ScriptedEscortAI.cpp` (cited `esc:<line>`), `Creature.cpp`, `Player.cpp`, `Commands.cpp`, `QuestDef.h`;
- the runner and judge: `crates/trt/src/testrun/judge.rs` (owner_span, anchored), `wire.rs`;
- benilla's click and interact ranges: `benilla-app/src/target/cursor_mode.rs`, `host_click.rs`, `benilla-ui/src/script/inspect.rs`;
- the house style: `fork/tc/cards-new-way:test-cases/README.md` and the Thunder Bluff and Teldrassil reviews.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`, lint by `<wow>/cargo-target/release/trt.exe`), after the fixes:
- `sp_cards.py --check`: up to date, 3 cards. The generator, the cards and this file are LF (0 CR). No new `.go xyz` point, so the floor table is unchanged.
- `lint-cards test-cases/Silverpine-Forest`: 3 cards, 3 clean, 0 errors (teleport-floor: 8 points checked).
- `play --dry`: every card resolves ("self-contained", precondition `lab=false`).

| card | as built | after the fixes |
|---|---|---|
| sp-erland-lost | **NO-GO** (F3: ER17's window was counted from a clock that does not know the failure, and ER18's single read could miss it; F1: the header printed `%.1f` / `%s`) | **GO** for the first runs. est 590 s, timeout 920 s. C++: every step expected green. Rows (i3 / w1): Accept red (known), Away and Back cannot judge by their premise. |
| sp-erland-escort | **NO-GO** (F2: the worg 28322 gives Erland a victim of his own before Help, so ER7 reads red on C++; the stand point was inside 19112's pull) | **GO** for the first runs. est 520 s, timeout 830 s. C++: every step expected green. Rows: Accept red (known), every later step cannot judge by its premise. |
| sp-astor | **NO-GO** (F4: the click on a patrolling Astor can be out of reach, and that stops the run; F5: Vanish had no reagent) | **GO** for the first runs. est 200 s. C++: every step expected green. Rows: Quest and Talk red (known), Turn, Vanish and Kill cannot judge by their premise. |

---

## 1. Findings and fixes

**F1 (low, sp-erland-lost): the header was not formatted.** The header string about the away spot carried a literal `%.1f yd due south of Erland's spawn (%s, ...)`, and the card printed it as is.

Fix: the header is formatted with the distance and the spot (`130.0 yd ... (1409.7 960.3, ...)`).

**F2 (high, sp-erland-escort Help): ER7 could not pass on C++.** The worg 28322 stands 11.6 yd from point 2 with a wander of 10. Erland's range on it is his detection 18, so he takes it on by points 1 to 3, about acc+6 to acc+13 (`esc:136-166`). Help's attack on 19112 came at about acc+12.5. With a victim of his own, `AssistPlayerInCombat` only adds threat (`esc:122-131`), so no `attack start by 1978` came within 4 s of the player's attack. Also, the old stand point was 3.6 yd from 19112's spawn (wander 5), inside its 5 yd pull of a level 60, so the worg could pull Orko on arrival, before mark `a`. And a level 60's first swing can kill a 260 hp worg before Erland's assist lands: the assist needs the worg alive, with the player as its victim.

Fix:
- The Setup of both Erland cards clears 28322 by melee before the accept. The player walks to a point 10 yd east of its spawn, picks the nearest worg, and takes it only within 30 yd (CheckInteractDistance 4). From there 28322 is within 20 yd at any wander and 19112 is beyond 33 yd, so a dead 28322 never sends him to 19112. Then he walks back to 1.5 yd from Erland (with a `.go xyz` FALLBACK). A new Setup premise checks that Erland is alive, near and out of combat after it.
- The escort's stand point moves 12 yd short of 19112, toward Erland's spawn: (1391.2, 1064.4). That is beyond its pull at any wander, 18.9 yd from point 2 and 29.4 yd from 18399.
- Help: the player walks into the worg with a melee hold (mark `wi`) and lets it pull him (an `until` on `UnitAffectingCombat('player')`). If there is no pull within 8 s, he attacks it (recorded). He holds his blows for 5 s (mark `ah`), then kills it.
- ER7 is now `attack start by 1978 on 1766` (a Mottled Worg) from `wi` to `ah`. The fight is about 29 yd from the path and nothing else is in Erland's own range, so any such line there is the assist.
- ER6 is anchored on that line, within 3 s.
- Path's ER6 quote now names 28323 only.

**F3 (high, sp-erland-lost Away / Back): the failure's moment was not known.** The arrival mark `l` is at about acc+38 (the 19 s walk and about 6.5 s of the walk's `.gps` check). Erland is out of the 100 yd at about acc+26, so the 5 s check fails the quest at about acc+26 to 31, 7 to 12 s before `l`. The card assumed 0 to 7 s. A fight of Erland's own pauses the check, because it runs only out of combat (`esc:307-327`). That fight could be with 28322 on the first 20 s, or with 28323 at point 6 at about acc+35. It can also end in his death. So the single `.quest status` at `l`+8 could miss the failure, and ER17's fixed window `l`+400..426 could miss the respawn at failure+413.

Fix:
- The Setup's clear of 28322 (F2) removes the early fight.
- ER18 polls the server: `.quest status 435` every 2 s from the arrival until it says FAILED, at most 60 s. The watcher records the first reply of each quest and state (`trtQS`).
- ER17 is counted on the wire: `seen 1978` from 405 to 425 s after Erland's first `gone 1978` of the step. The failure disappears him at once (`esc:332-349`); if he left the player's sight first, the `gone` comes a few seconds earlier. His respawn is a fixed 413 s (spawn_flags 0, no random spread).
- The judge looks for an anchor only inside the span of the clause's own step (`judge.rs` anchored / owner_span). So the walk home and the wait (to 430 s after the first FAILED reply, which is past the window's end) moved into the Away step. Back now reads his state after the respawn: a new premise that he is selected and alive, faction 98, npc flags 2.

**F4 (high, sp-astor Quest, Talk, Kill): the click on a patrolling Astor could stop the run.** `meet()` hopped onto Astor's live spot. It then waited about 8 s before the click (w4, GM off 2 s, w1, the pick), so Astor had walked up to 20 yd ahead. The melee hold had 2.5 s to close the gap. benilla grays a service NPC beyond 5.56 yd (`cursor_mode.rs:150`), and a gray click is `OutOfRange`, which stops the run. That could happen three times per card.

Fix:
- After the hold starts, an `until` runs on `CheckInteractDistance('target', 3)` (10 yd), every 0.25 s, at most 40 s.
- Then the hold walks him on to melee reach for 2.5 s before the click.
- The extra second after GM off is gone.

**F5 (medium, sp-astor Vanish): Vanish had no reagent, and a rerun hit its cooldown.** Vanish takes one Flash Powder (5140) and has a 5 min cooldown.

Fix:
- The Setup adds one Flash Powder (`.additem 5140 1`) and clears the player's cooldowns (`.cooldown` on himself). Both are marked FALLBACKs.
- The `.gm on` fallback, when Astor stays in combat, stays as it was.

**F6 (low, sp-astor Vanish): the evade's wire form.** The runner writes SMSG_ATTACKSTOP as `attack stop by <attacker> on <victim>` (`wire.rs:417`, the judge's tests use `attack stop by 62498 on player`). The extra `any = ["evade"]` matched no line format and could match another unit's line.

Fix: AS5 reads `attack stop by 6497` alone, within 8 s of Vanish.

## 2. The builder's points

The deviations:
- **The away spot 130 yd due south: accepted.** The sheet's candidate 1530 1100 is a mountain (ground z 149.3). The road south is flat (floor 51.52, terrain) and off the path, which runs west.
- **ER17 counted from the arrival clock: fixed (F3).** It is now counted on the wire from the disappearance.
- **AS1 in the Quest step: accepted.** A control step cannot carry an `expect_fail`, and the rows world's greeting differs.
- **Accept holds to acc+11: accepted.** ER4's window (acc+2..6) and the record read of ER5 (acc+4..10) end inside it. In the escort card, the run toward 19112 now starts at about acc+4 and ends about acc+9, before the hold.
- **ER6 as at least one line in Path: accepted.** A per-fight count would need an anchor per fight. Help keeps the per-fight read (within 3 s of the assist).
- **The Leave window on the Leave step's own mark: accepted.** The Quinn step ends about 3 to 5 s after 538, so `s7`+23..38 is about 538+26..43. The path end at 538+30 is inside it, and the trailing wait holds the step to the window's end.

The open risks:
- **The worg 28322 may be the wrong spawn: fixed (F2).** It is cleared before the accept, and the pick is gated to 30 yd from its ground.
- **The Help assist margin is tight: fixed (F2).** The player is pulled and holds his blows for 5 s. Erland is about 29 yd off then, inside the 40 yd assist distance.
- **The wire form of the evade: fixed from the code (F6).**
- **The `.quest status` strings: closed from the code.** The reply is `Quest ID: %u - [%s] - Rewarded: %s (%s)` (`Commands.cpp:4228-4290`), with QuestStatusToString giving NONE / COMPLETE / UNAVAILABLE / INCOMPLETE / AVAILABLE / FAILED (`QuestDef.h:103-118`). `Player::FailQuest` sets FAILED for the non-repeatable 435. The four strings the cards expect ("[FAILED]", "[COMPLETE]", "[INCOMPLETE]", "Rewarded: Yes") are the core's own.

## 3. Checked and sound

- Every SHEET clause (W2, ER1-ER18, Q2, AS1-AS7) is judged by a step, in its window, on its mode. `expect_fail` names only i3 and w1 (Accept; Quest and Talk), never a C++ world.
- Every window's start and end marks are set in the window's own step. Premises that re-read an earlier step's mark (`acc+2`, `as`/`ase`, `cr`/`cre`, `hq`/`hqe`, `v0`/`v0e`, `g2`/`g2e`) read that step's span, as owner_span cuts them.
- The chat forbid (484 in Away) has a `.gps` probe before its end mark. The probe selects the player first and then holds a plain wait. The other forbids are on the wire (Vanish) or the lua log (Path), and both always have lines.
- No `wait_for` waits on a line that one mode never produces. The lines that rows never say are waited on by `until`s with a clock end.
- Long waits: the escort's waits are follow ticks, and Back's wait stands at the spawn out of any fight. `.god on` is kept in both Setups. Every `.gm off` is followed by `.gm visible on` and the 2 s pass.
- Quest state is read with `.quest status` beside the quest log. `trtgossip` counts `GetGossipOptions()` in pairs (two values per option). The benilla gossip texts and speaker names are tolerant substrings and recorded as unverified.
- The Path `until` budgets (60 s per 20 s leg), the Credit read at 484+3.2 (the credit is in the same waypoint handler), and the Rane, Quinn and Turn-in budgets and walk fallbacks were checked against the waypoint timings at 2.5 yd/s.
- Lead faction: each header has its line. Orko leads for 435 (Horde only). Rogo leads for 1886 (Horde rogue only), and his Vanish is the played way to make Astor evade.
- Setup is the shortest legal path: one `.go creature` hop, god mode, the reads. The clear of 28322 and the reagent are the only added prerequisites, and each is cited where it stands.
- `depends` names the module and trt only. The rows update joins it when it lands.

## 4. Left open for the first runs

- The pull: a grey Mottled Worg pulls a level 60 within 5 yd (`GetAttackDistance`'s floor). `sp pull=worg` versus `sp pull=attack` in the lua log tells which way it went.
- The assist: Erland's `attack start by 1978 on 1766` lands within the 5 s hold, and his line of sight to the worg is clear among the trees.
- The clear: `sp w28322=near` / `none`, and Erland is out of combat after it.
- The lost card's failure: the first FAILED reply's delay after the arrival (`trtQS`), and the visibility range on the lab world. With a range short of 100 yd, the first `gone 1978` is a sight loss a few seconds before the failure. The window's 20 s width is meant to take that.
- The walks: south to the away spot, home, the stand points by 28322 and 19112, and Rane's stairs. Each has a `.gps` check and a FALLBACK.
- Astor: that the 10 yd gate plus 2.5 s brings Rogo inside the click's 5.6 yd on a moving Astor, and that a hello pauses his patrol.
- Vanish: the reagent and `.cooldown` took effect (`sp vanish=ok`, not `fallback`), and `attack stop by 6497` comes within 8 s.
- benilla's texts: the gossip texts (623, 2589, 624), the speaker names (Rane Yorick, Quinn Yorick), and how 539 in Gutterspeak reads to an Orc.
- The AI class strings of `.npc aiinfo` on both worlds.
- The step timeouts against the real walk and fight times.

## Round 2: the first lab runs (2026-11-14)

Runs: `i3-20261114-084744` (rows world: sp-erland-lost, sp-erland-escort) and `i2-20261114-085828` (C++ world: sp-erland-lost). Both Erland cards came back "cannot be judged". sp-astor was green (`w1-20261114-085749`, `w2-20261114-085749`) and its card is unchanged, byte for byte.

### R2-1. The Setup's swing rule: the clear's walk ran into Erland's house wall

- **Evidence.** The clear's first walk is a straight line west from the home stand to 10 yd east of the worg 28322. In every run it stopped 3.3 yd out, at the house's west wall:
  - i3 lost: trt.log 07:50:03.576 UTC, "walk 19.9 yd -> walked 3.3 yd, blocked at X 1406.3 Y 1090.5". wire.log:962 at 08:50:05.149 has "swing refused: range".
  - i2 lost: wire.log:1022 at 09:01:20.056.
  - i3 escort: trt.log 08:03:30.62 UTC, the same block; wire.log:940 at 09:03:32.202.

  The melee hold could not walk in either ("walk in stopped after 0.0 yd of 8.0 ... (blocked)", every 5 s). The kill `until` called AttackTarget() every 0.5 s, which toggles the swing and starts it 30 yd out (the gate was CheckInteractDistance 4). The refusal came outside the hold's walk-in lead, so the control step failed. The worg was never reached.
- **The same wall in Help.** The run toward the worg 19112 also stopped at the wall: trt.log 08:04:17.43 UTC, "walk 30.9 yd -> walked 3.6 yd, blocked at X 1405.9 Y 1087.5". The lua log then has `sp pull=attack` and `sp worg=alive`.
- **What that cost.** Because 28322 was never cleared, it killed Erland: wire 09:04:21.154 "attack start by 1766 on 1978", then 09:04:42.252 "hp- 1978 0/244". 435 read failed from the first Path read (lua 09:05:37.938). The worgs also kept Erland fighting on the lost card, so the failure came at the end of that fight.
- **Fix.** The house's floor and walls were mapped with vmapfloor. The west wall is at about x 1405.3, and the door is on the south side. Every walk out now goes 9 yd due south first. That is the line of the 130 yd away walk, which both lost runs walked both ways. Then it follows points 1 and 2 of Erland's own path (`swp`).
  - The clear stands 2.4 yd from 28322's spawn and 37.4 yd from 19112's. The way back is the same route in reverse.
  - The escort's Accept walks door, then the worg 19112's stand.
  - In the clear and in Help, the hold walks in first: an `until` on CheckInteractDistance 2 with `face`, then 1.5 s. Only then is the swing started, once, and only within 9.9 yd. It goes through a swing state taken from PLAYER_ENTER/LEAVE_COMBAT (`trtswing`), as in the Blackrock Depths and Azshara cards, so it is never a toggle.
  - With no worg near, the target is cleared and the hold stands idle. Before, the hold was put on Erland.
  - The clear is now a second control step, Clear, after the Setup. The hold walk-in then follows the Setup's same-level `.gps` premise (lint straight-walk-in).
  - The follow tick (`trtkt`) also swings by `trtswing`, and keeps an assisted victim while it lives in reach. It is redefined in the Erland-only Lua (LUA_ER). LUA_SP and the Astor card are untouched.

### R2-2. The escort aborted at Turn in: no service on Rane 19109

- **Evidence.** i3 escort, trt.log 08:10:04.204 UTC: "click on 0xf13000079e004aa5 -> NoAction", then "aborted -- nothing to do: no service on creature 19109 (step Turn in, line 445)".
- **Root cause.** The guid and the entry are right: Rane 1950, guid 19109, npc flags 2, the ender of 435 (`w0507b:597`). But 435 was FAILED, because Erland died at the wall-blocked Help (R2-1). A quest giver with nothing for the player to take or turn in has no client-side service: benilla's `cursor_mode.rs:608-625` gates the click on the cached quest status. So the click did nothing and the runner stopped. This is downstream of R2-1, not a wrong target.
- **Fix.**
  - The walk down from Quinn takes Erland's points 23 to 17 in reverse. Their floors were read by vmapfloor (58.5 upstairs, 53.7 on the ground floor, 52.7 outside). A straight walk from upstairs to Rane would run into the upper floor's walls.
  - Its FALLBACK is a `.go xyz` to point 24 upstairs, which is a new floor row. It fires when the player is more than 12 yd off or below z 56.
  - Before the click, a guarded GM FALLBACK says `.quest complete 435` on the player, and only when the quest log does not read 435 as complete (`sp turnin=forced <state>`). Rane then has a service and the run reaches its end.
  - A new premise, `sp turnin=ready`, keeps such a turn-in cannot-judge, as does the Credit step's COMPLETE premise.
  - The step's timeout is now 150 s.

### R2-3. The lost card's ER17 window was anchored on the wrong line

- **Evidence.** Erland disappears at the failure, out of the player's sight, so no `gone 1978` comes then. The first `gone 1978` came about 302 s later, and the respawn came before the window built on it:

  | Run | Failure (attack stop) | First FAILED reply | `gone 1978` | Respawn (`seen 1978`) |
  |---|---|---|---|---|
  | i3 lost | wire.log:1198, 08:51:16.360 | 08:51:25.788 | wire.log:1461, 08:56:18.391 | wire.log:1496, 08:58:09.081 (fail + 412.7 s) |
  | i2 lost | wire.log:1276, 09:02:34.824 | 09:02:40.760 | wire.log:1542, 09:07:36.779 | wire.log:1582, 09:09:27.022 (fail + 412.2 s) |

  The FAILED reply came 9.4 s and 5.9 s after the failure. The respawn came 403.3 s and 406.3 s after the reply.
- **Fix.** The window is now counted from a fail clock (`trtF`), set from the first source available:
  - the quest log's own event: a QUEST_LOG_UPDATE frame stamps `trtQF` when 435 first reads isComplete -1 (the Loch Modan pattern);
  - else the first FAILED reply less 6 s (`sp f clock=event|read` records which).

  The check is now `seen 1978` from 398 to 428 s after the clock. The read clock takes reply delays from 0 to 21 s.

### R2-4. Checked for the next stop, and still open for the lab

- **Vanish (sp-astor).** In round 1 both worlds logged `sp vanish=fallback`: w1 lua 08:59:29.286 and w2 08:59:29.534. The step was green through the `.gm on` FALLBACK. No player Vanish cast is on the wire. The Astor card must not change in this round, so it stays a lab point.
- **Not measured yet.** The first runs never reached these, because of R2-1:
  - the worg pull (`sp pull=worg|attack|far`);
  - Erland's assist (ER7, his line of sight among the trees);
  - the fail event (`sp f clock=event`);
  - the follow up and down the stairs;
  - `.quest complete` with GM off, if it is ever needed.
- **Walk legs.** Each leg in a run's trt.log should say "reached", not "blocked". The legs are the door, points 1 and 2, the clear stand, the worg 19112's stand, and points 23 to 17.

Tool checks after round 2:
- `sp_cards.py --check` is up to date, 3 cards. The generator is LF. The floor table gained the point 24 rows.
- `lint-cards test-cases/Silverpine-Forest`: 3 cards, 3 clean, 0 errors.
- `play --dry` (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`) is ok on all three cards.

## Round 3: the escort's fail (2026-11-14)

Runs: `i3-20261114-100354` (rows) and `i2-20261114-100355` (C++), sp-erland-escort. Both failed the same way: 435 read failed at the first Path read, Help ER7, Path ER8 and Credit ER9 red, the rest cannot be judged. sp-erland-lost and sp-astor are green and their cards are byte-identical after this round.

### R3-1. Root cause: Erland died alone to the worg 28323

- **The Accept walk was blocked.** The leg to the worg 19112's stand stopped 4.8 yd short, at an object over the road: rows 09:06:58.55 UTC "walk 23.7 yd -> walked 18.9 yd, blocked at X 1393.6 Y 1068.9", C++ 09:07:24.65 UTC, the same point. vmapfloor has a surface at 54.27 over the 52.49 ground at 1394 1068.
- **Help never fought.** Every melee walk-in from there was blocked ("walk in stopped after 0.0-3.0 yd of 8.0 ... (blocked)"), the worg 19112 never pulled the player, and the pull read `sp pull=far` (rows 09:07:10.4, C++ 09:07:36.5). Help held the player there about 77 s.
- **Erland walked on alone.** At point 6 the worg 28323 (4.8 yd from it) came into his own 18 yd range:

  | Run | `attack start by 1978 on 1766` (28323) | Hits on Erland | Death (`hp- 1978 0/244`) | `gone 1978` |
  |---|---|---|---|---|
  | rows | 10:07:25.69 (acc + 35.7) | 13, 264 dmg | 10:07:50.43 | 10:12:52.44 (corpse, 302 s later) |
  | C++ | 10:07:49.69 (acc + 37.8) | 12, 245 dmg | 10:08:12.64 | 10:13:14.66 |

  The player stood about 78 yd from him at the death, still blocked by the object: inside the 100 yd lost check, so the fail is the death, not a lost escort.
- **The fail.** C++: JustDied calls GroupEventFailHappens(435) (`esc:168-178`). Rows: the map event's failure condition (Erland dead or lost) runs FAIL_QUEST. The "failed" read 89 s after the accept was just the first read after Help ended. Nothing else (a timer, a group check, a GM state) is involved.
- **Not a module or rows defect.** Both modes did what the C++ says: an escortee left without his player fights alone and a level 11 worg kills a 244 hp Erland in about 23 s. The card was wrong.

### R3-2. Why Help ER7 was red although an attack was on the wire

The attack on the wire was Erland's own fight with 28323 (guid 0x6ea3) at point 6, not an assist on 19112 (0x4aa8), and it came about 10 s after the window `wi`..`ah` had closed (rows `ah` about 10:07:15.4). The assist needs the worg's victim to be the player within 40 yd of Erland; with the pull blocked there was no such victim.

### R3-3. Fixes (sp_cards.py, the escort card only)

- **Accept.** The walk goes out of the house by the south door only (the 19112 leg is gone); the hold to acc+11 stays.
- **Help follows, runs ahead, holds.** The player follows Erland (the follow tick) to acc+20, by point 3; then runs ahead by points 4 and 5 to a stand on the road 11.9 yd east of 28323's spawn (1329.0 1089.5; vmapfloor every yard of the legs: one floor, nothing over it); at acc+29 picks the nearest Mottled Worg, taken only alive and within 28 yd; the melee hold walks in, the worg pulls him while Erland is still about 31-34 yd off (beyond his 18 yd range, inside the 40 yd of the assist). The player holds his blows until Erland's fight line or 12 s after the pull, then kills the worg with him.
- **ER7's premise.** The worg's victim is read before any swing (`wv=player`); if Erland's own range took the worg first, ER7 is cannot-judge, not red. ER7's window now runs from the run ahead to 1 s after the fight line.
- **A guarded FALLBACK in the follow tick (escort only, loaded at Help).** When Erland has fought 12 s unhelped, `.aoedamage 5000 20` around the player (valid attack targets only, so never Erland), at most every 3 s; its count is read at the end of Path, not judged. Alone he died in 21-25 s.
- **Texts.** The Accept and Help titles, the step comments, the ER6 / ER7 quotes and the card header name 28323 and the follow-first play. Path's ER6 quote names the worgs 28325 / 28324 / 19118 (17.2 / 12.2 / 15.7 yd from points 10-12), since 28323 is now Help's.

### R3-4. The later steps, checked for the next stop

- **Path, Credit, Rane, Quinn.** They are not fight steps (no hold), so a refused swing there is not judged. The follow tick keeps the player within about 3-4.5 yd of Erland, so every later fight on the path gets the assist within 9.9 yd. 484 (Credit) and the scene's lines are said within 25 yd of the follow.
- **Quinn.** If the follow stalls at the stairs, the player stays within about 21 yd of point 24: the lines are still heard.
- **Leave.** The follow persists into Leave; it is harmless and ends when Erland is gone.
- **Turn in.** The walk-down FALLBACK (point 24 by `.go xyz`) and the guarded `.quest complete` both worked in round 2 (`sp q=absent item3455=1`).

### R3-5. Still open

- The SHEET still names 19112 for ER7 (line 255) and in the Help plan (lines 474-477); the card now uses 28323. The SHEET is left as it is; this section records the deviation.
- The `.aoedamage` FALLBACK is untried in the lab; the Path's `sp aoe=N` read shows whether it ever fired.
- ER6 in Help needs the fight line heard: Erland runs to the worg, so the say is close, but the 25 yd say range is not proven in the lab.
- The follow up and down the stairs, and the fail event clock (`sp f clock=event`), are still unmeasured.
- If 28323 wanders within 5 yd of the stand before acc+29, the pull comes early; Erland is then 31-40 yd off, still inside the assist.

Tool checks after round 3:
- `sp_cards.py --check` is up to date, 3 cards. The generator is LF. The floor table is unchanged (walk legs need no rows).
- `lint-cards test-cases/Silverpine-Forest`: 3 cards, 3 clean, 0 errors.
- `play --dry` (dist `trt-0.2.1-1d893d3ab-ba2e0c9c32`) is ok on all three cards.
- The md5 of sp-erland-lost (bb8b9cfe...) and sp-astor (c13d5dff...) card.toml is unchanged.
