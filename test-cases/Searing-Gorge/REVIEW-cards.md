# Searing Gorge card review (tc/sg-cards from 2c2c9480c), 2026-11-14

Scope: the five cards built by `test-cases/Searing-Gorge/sg_cards.py`:
- sg-suntara: Setup, Accept, Walk, Ambush, End, Gone, Letter (Gone and Letter swapped by F2);
- sg-suntara-lost: Setup, Accept, Away, Back;
- sg-obsidion: Setup, Accept, Talk, Start, Fight, Kill, Loot;
- sg-obsidion-reset: Setup, Accept, Start, Evade, Again, Clean;
- sg-archaeologist: Setup, Alive, Dead.

All five play One, the level 60 Human, alone. They were checked against:
- SHEET.md (the mechanic rows W, DO, OB, AR, Q and D, the card plan 5 and 5.1, DECISIONS, the open checks and the lab points);
- the module's C++ (`fork/1181dev:modules/mod-zone-searing-gorge/src/searing_gorge.cpp`) and the core's `ScriptedEscortAI.cpp`, `TemporarySummon.cpp` (`TEMPSUMMON_TIMED_OR_DEAD_DESPAWN`), `Commands.cpp` (`.die`, `.gps`, `.gobject tmpadd`, `.npc summon`) and `mangosd.conf.dist.in` (`GM.CreditOnDie = 1`, `ListenRange.Say = 40`);
- the fork's base SQL by `git show` / `git grep`: `script_waypoint` 8284 (34 points), `creature` round the camp, the two walk legs, the away spot, Dorius's path, point 33 and Obsidion's ground, with `creature_template`, `faction_template` and `creature_loot_template` (8400, 8391);
- the runner's judge (judge.rs: `is_fight`, `owner_span`; timeline.rs: the click verdicts; wire.rs: the entry read from the unit's fields, so `8391` after the summon's `UpdateEntry`);
- the Western Plaguelands, Loch Modan, Undercity, Thunder Bluff and Teldrassil reviews.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `sg_cards.py` then `sg_cards.py --check`: up to date, 5 cards. The generator, the cards, the floor table and this file are LF (0 CR; the generator came in with 612 CRLF lines of 1229).
- `lint-cards test-cases/Searing-Gorge`: 5 cards, 5 clean, 0 errors (teleport-floor: 8 points checked; the 2 run-time `.go xyz` of the corpse reach are built in Lua and not checked).
- `play --dry` (the dist release 0.2.1-1d893d3ab-ba2e0c9c32): all five resolve ("self-contained", precondition `lab=false`). Steps: suntara 8, lost 5, obsidion 8, reset 7, archaeologist 4 (one written by the runner each).

| card | as built | after the fixes |
|---|---|---|
| sg-suntara | **NO-GO** (F1: Letter's click stops a rows run, so it ends aborted, never "expected fails only"; F2: Gone's window opens after the letter's turn-in and can miss the `gone`; F3: Gone is red on rows with no premise) | **GO** for the first C++ run once the module fix of item 1 is in. C++: every judged step green. Rows: Accept declared; Walk to Letter cannot-judge, and the run ends. |
| sg-suntara-lost | **GO** | **GO**. C++: green. Rows: Accept declared; Away and Back cannot-judge. |
| sg-obsidion | **NO-GO** (F4: the loot clicks stop a rows run and may stop a C++ run out of reach; F5: Talk ran into the start line) | **GO** for the first runs. C++: every judged step green. Rows: Accept declared; Talk to Loot cannot-judge, and the run ends. |
| sg-obsidion-reset | **NO-GO** (F6: Again is red on rows with no premise) | **GO**. C++: green. Rows: Accept declared; Start to Again cannot-judge. |
| sg-archaeologist | **GO** | **GO**. C++: green. Rows: Alive green, Dead declared. |

---

## 1. Findings and fixes

### F1 (blocker, sg-suntara Letter, rows mode). The letter click stops a rows run
`timeline.rs:4693-4745` turns every click verdict except "acted" into an error, and an action error stops the run. On i3 / w1 no escort ever reaches point 33 (D1), so the click on `{ object_entry = 175704 }` finds no letter ("not streamed within 5 s"), and the run ends aborted (exit 3). It can never close as "expected fails only" (exit 5). The same click on C++ also needs One within reach of the letter, and One stops wherever his follow of Dorius stopped.

Fix (Letter):
- The judged read `lq0` stays first, so on rows the premise "sg q=complete" still makes the step cannot-judge.
- After it, only when 3367 is not complete in the quest log (a rows world), a named FALLBACK: `.gm on`, `.go xyz` to the letter's summon point (`sg:100`, floor 246.73 in `sg_floor.tsv`), 3 s, then `.gobject tmpadd 175704 120` at the GM's spot, `.gm off`, `.gm visible on`, 3 s. Never on a world where 3367 completed. The letter's quest relations make it usable with 3367 open, so the click acts; the turn-in loop then simply runs out.
- On both worlds the player then walks to (-6388.03, -1985.03), 1.5 yd from the letter on point 33's side, before the click.

### F2 (major, sg-suntara Gone, C++ mode). Gone's window came after the turn-in
Letter ran before Gone. Its two clicks, the turn-in loop (up to 24 s), the accept and three reads take about 26 s after h + 4. So Gone's `until h + 28` was already true when it began, at about h + 30, and the mark h28 fell at or after Dorius's `gone` (h + 30 to h + 32 with the 2 s fade).

Fix: the steps run End, Gone, Letter. Gone lives through h + 28..h + 42 from End's h4. Letter starts at about h + 44 and is done by about h + 90, inside the letter's 120 s with the module fix. The header and the step list say so.

### F3 (blocker, sg-suntara Gone, rows mode). Gone was red on rows
Gone had only the Dorius-alive premise. On rows Dorius never dies and never leaves, so `gone 8284` read red, and Gone is not (and must not be) in `expect_fail`. Fix: Gone takes the Walk step's `sg moved=true` premise (mv..mve, as Ambush and End do).

Also, as minor fixes: Ambush's and End's follow loops and Gone's two waits end at once on `not trtMoved`, so a rows run no longer idles 2 x 260 s at the camp.

### F4 (blocker, sg-obsidion Loot, both modes). The loot clicks stop the run
- Rows: the event never runs, so the click on "Lathoric the Black" finds no unit and stops the run (exit 3), and the click on Obsidion's living, immune body would be "nothing to do".
- C++: Knock Away throws One about the fight, and the melee hold idles on a dead target, so either corpse can lie beyond loot reach at the end. An out-of-range click stops the run as well.

Fix:
- The event flag `trtEv` is set when Talk finds Lathoric, or by Kill's first chunk when 4391 was heard or One is fighting. It is cleared at each accept, so no earlier run's value is left (Lua state lives until a relog). Kill's two loops end at once without it (a rows world).
- Loot, only when no event ran: a named FALLBACK `.npc summon 8391` at the player (never `.npc add`), and `.die` on the immune summon and on the lying Obsidion. `GM.CreditOnDie = 1`, so One is the looter. Both loot tables carry the quest drop at 100 % (10446 on 8400, 10447 on 8391) and gold.
- Loot, both worlds: before each click, two `.gps` reads (One, then the corpse picked by name). Only when the corpse lies more than 3.5 yd off, a FALLBACK `.go xyz` onto it is built in Lua (recorded `reach=fallback d=...`), then the player again, 4 s. Benilla's Lua cannot walk One to a place it learns only at run time.
- The kill order stays Lathoric first. `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN` runs his 180 s only while he is alive and out of combat, and his corpse stays until its decay. So the order is not a race, and the comment that said "he leaves after 180 s" is corrected.
- Loot's timeout goes from 180 to 240 s.

### F5 (major, sg-obsidion Talk / Start, C++ mode). Talk ran into the start line
Talk waited to acc + 37.6, then the pick (0.4 s), the `lt` read (0.4 s), `.npc info` (1.0 s) and the says read (0.6 s), so it ended at about acc + 40.2 plus the actions' own time. Lathoric's 4391 and both attacks come in one tick at acc + 41 (`sg:239-274`: 4398 at + 35, then 6 s). Start's attack window opens at Start's first mark, so a slow chunk put both `attack start` lines into Talk. That is a C++ red.

Fix: Talk picks Lathoric at acc + 36.3. `UpdateEntry` runs on the first AI tick after 4398 at + 35, and OB5's spec said + 38. It then reads `.npc info`, holds to acc + 37.2 so the says read still covers 4398's whole window (34-37 s), and ends near acc + 38.5, about 2.5 s before the start.

### F6 (blocker, sg-obsidion-reset Again, rows mode). Again was red on rows
Again's only premise was "sg q=open". On rows the archaeologist offers 3566 again (D13), so the premise holds, and `seen 8421` after acc2 read red undeclared. Fix: Again takes the first accept's `seen 8421` premise, `seen_dor2_premise()`. Its window is the Accept step's own, so it is legal, and Again is cannot-judge on rows, as the header always said.

### F7 (minor, sg-obsidion header). The say range
The header said One stood 23 yd from Obsidion, "near the 25 yd say range". The speaker is the summon at (-6460.25, -1244.86), 20.3 yd from One by the archaeologist, and the shipped conf sets `ListenRange.Say = 40` (25 is only the code's default). The header says so now.

---

## 2. The builder's points

| point | ruling |
|---|---|
| The away spot (-6910.8, -1634.3), 28 yd from a Glassweb Spider, Away at about acc + 13 | **Accepted.** Level 60 against the spider (L43-45, detection 18) gives a 5 yd aggro. With its 10 yd wander it can come no nearer than 18 yd. Shleipnarr (L47, faction 14) is 30.7 yd off: 7 yd aggro, 5 yd wander. Nothing hostile is within 25 yd of the leg MID to AWAY. The leg camp to MID passes geologist 6810 (3.6 yd) and golem 6793 (6.3 yd), both in the ring Setup's `.aoedamage 20000 55` kills (respawn 500 s, after the card ends). From the waypoints at 2.5 yd/s (3 s wait at point 0), Dorius is 117.6 to 130 yd from the away spot while One stands there (points 4 to 9, acc + 18..42) and farther after that. So the lost check's 100 yd holds. |
| DO11's `go+` judged in End | **Accepted.** The window runs from End's start to h4 and contains the SHEET's h-1..h+4. One has been GM off since the Setup. Letter takes it as a premise from End's own marks. |
| Back's forbid from the step start | **Accepted.** Dorius disappears at the fail (about acc + 35) and is back only 500 s later. A `seen 8284` anywhere in Back, One walking in included, would be the defect. The pick by name gives the positive read. |
| Clicks that stop the run on rows (the letter), the Lathoric loot reach | **Fixed** (F1, F4). The later steps did not run. |
| One about 23 yd from Obsidion, near the 25 yd say range | **Accepted, prose corrected** (F7). |
| The Talk/Start timing | **Fixed** (F5). |
| Module defect 1 (high): the letter summoned despawned for about 33 h | **Accepted as built, prose added.** No `expect_fail` names a C++ world. The header now says the defect and that the fix (`120, false` at the summon) lands before the first C++ run. Unfixed, End's `go+` is red and Letter's click stops the run, after Gone now (F2). |

---

## 3. Checked and sound

- **SHEET coverage.** Every M row of SHEET 1 is judged in its window: W2 (all five); DO2, DO3 (both Suntara cards); DO4, DO8, DO9, DO10 (eyes), DO11, DO14, DO13 (E, judged); DO15; OB2, OB3, OB5, OB6, OB8, OB11, OB14 (E, judged); AR1, AR2. W1 is a world-log read for the lab, not a card's. DO5 and OB4 are recorded counts only. `expect_fail` names only i3 / w1 (Accept on four cards, Dead on the archaeologist card), never a C++ world. Module defects are prose only. No card carries a `rows:` depend yet, which is correct until the rows update lands. `trash = "clear"` and `"n/a"` are the runner's words for the SHEET's "cleared" and "none".
- **Windows, by hand.** Every window's `after` and `before` are marks of one step (`judge.rs` `owner_span`). The cross-step premises (mv..mve in Ambush, End and Gone; End's `go+` in Letter; acc + 2 in Talk to Kill and Again) read their own step's span. Every lua read closes its window after its own wait. The `.npc info` reads (1 s) and the `.quest status` reads (2 s) close after the reply. The one chat forbid (Away's `[COMPLETE]`) has a `.gps` reply inside it (`gps_probe` and the `from_point` reads). Every `wait_for` waits on a line both modes print (`X: `, `npcFlags: `, `AIName: `). Clicks after a `.gm off` come at least 3 s later.
- **Fights.** Ambush's steelshifters, Fight and Kill hold `{ melee = true }` before their long loops; `.god on` stays from the Setup. Walk's and End's defence is the follow tick (`trtkm(true)`), not a fight step for `is_fight`, as in the Loch Modan escort. Start's single `AttackTarget()` at 23 yd is 3 s long and draws no hold.
- **Reads.** Quest state by `.quest status` beside the quest log. GetGossip*Quests are read two values a quest. Benilla's texts, frames and speakers are named unverified. The wire tap reads the entry from the unit's fields, so `attack start by 8391` and `gone 8391` follow the summon's `UpdateEntry`.
- **Aggro, by spawn.** Dorius's path: the only hostile within 20 yd of legs 9-33 is Glassweb Spider 5696, 4.3 yd off leg 12-13, fought on the way as the trash reason says. Point 33 and the letter: a Fire Beetle (L1, neutral). Obsidion's ground: Dark Iron Slaver 6774 is 13.5 yd from the summon's spot and 19.2 yd from Obsidion; Slave Master Blackheart (L50, 10 yd aggro) is 23.6 yd off; the Enslaved Archaeologists are neutral. The fights are picked by name, so a slaver who joins after a Knock Away is only recorded.
- **Lead faction and Setup.** Every card carries the lead faction line (One, Alliance: both quests are Alliance only, RequiredRaces 589). Each Setup is one hop, god mode, the premises and the W2 read. The accepts, the follow, the fights, the walks, the clicks, the loot and the turn-ins are a player's. Every other GM line is a named FALLBACK, and the new ones fire only on the world that needs them.

---

## 4. Left open for the first runs

1. **The letter on rows** (F1). The temporary letter with 3367 open should answer the click as "acted" (the quest frame of an unfinished quest). If benilla gives no usable cursor, the click is "nothing to do" and the rows run stops at Letter, the last step. The verdict is in the run log.
2. **The corpse reach** (F4). Read `reach=ok/fallback d=` for both corpses on C++. On rows, read `corpses=fallback`, `lath=gm`, `obs=gm` and two loot windows. Also check that `.die` on the summon leaves One as the looter.
3. **Talk at acc + 36.3** (F5). Check `sg lath=found` and "Entry: 8391." on the first C++ run. If the rename lags, move the pick later. Never past acc + 37.
4. **The lost check** on C++: 3367 failed within 15 s of the arrival away (SHEET lab point; margin 17.6 yd at Dorius's nearest point).
5. **The kill time** (SHEET lab point 9) and any slaver or Blackheart join after a Knock Away (recorded, not judged).
6. **The says' range** (SHEET lab point 5), now expected heard at 20 yd under ListenRange.Say 40.
7. **The module fix of item 1** must be on the C++ world before the first sg-suntara run.

---

## 5. Running split

Unchanged from SHEET 5. On each world (one C++, one rows): sg-suntara-lost, then sg-suntara; sg-archaeologist, then sg-obsidion-reset, then sg-obsidion. The two groups are 700 yd apart and share nothing but One, so with one lead they run one after the other.

---

## Round 2 (after the first C++ runs, 2026-11-14)

Round 1 ran C++ only: sg-suntara `i1-20261114-115455`, sg-suntara-lost `i2-20261114-115455`, sg-obsidion `w2-20261114-115448`, sg-obsidion-reset `i1-20261114-120735`, sg-archaeologist `i2-20261114-120735`. None was green. Read from the run folders only (the Lua, wire and runner logs and the summary); no lab, database or client.

### The common sign: `sg unit=dead` on a living unit (card defect)

Every Setup logged `sg respawn=fallback`, then `sg unit=dead`:

    i1-20261114-115455  11:57:27.096 sg respawn=fallback / 11:57:33.625 sg unit=dead
    w2-20261114-115448  11:55:38.042 sg respawn=fallback / 11:55:41.558 sg unit=dead

The units were alive. The wire shows full health (`11:57:17.662 seen 8284 hp 2439/2439`), Dorius accepted 3367 right after, and `.npc info` read "Dynamic Flags: 0.". The read was `UnitIsDead('target')`. In benilla, as in the 1.12 client, that reads true for health 0, for the dynamic DEAD flag, or for **stand state 7**. Dorius, Obsidion and the archaeologist all lie in stand state 7 at rest (the addon, and Obsidion's `Reset`, `sg:182`). The `.respawn` it set off was a no-op on a living target.

**Fix:** the unit read, the respawn fallback, the Obsidion fight tick, the follow tick and the fight tick read `UnitHealth('target') <= 0` for dead. Every premise that rested on `sg unit=ok idle` now reads.

### sg-suntara: FAILED (End). Card defect plus the lab character's damage

- Four steelshifters came at 12:00:44 (DO8 as designed). Dorius died to their hits: `12:00:58.940 hp- 8284 0/2439 (-89)` by `...168e`, ~14 s at ~150 a second. One was in reach, but on one steelshifter only, at ~35 a second.
- The card's assist threw `12:00:48.605 [err] ... Unknown unit name: Dorius Stonetender`: `AssistUnit` takes a unit token, not a name.
- End and Gone are red only as consequences: no escort after the death.
- **Fixes:**
  - The assist is `TargetByName('Dorius Stonetender', true)`, then `AssistUnit('target')`.
  - A named FALLBACK `.aoedamage 20000 30` at amb4, after the DO8 windows (seen and attack-start) have closed. Dorius is on the escort faction, friendly to One, and should be untouched (unverified).
  - The fight tick restarts the swing on every new target. Before, `AttackTarget()` ran only out of combat, so after a target switch mid-fight One never swung again.

### sg-suntara-lost: NELZE POSOUDIT (Setup). The common sign only

Away and Back were green (`sg q=failed`, `gone 8284`). Fixed by the health read.

### sg-obsidion: FAILED (Talk). A client quirk, a card defect, and the lab character's damage

- **Talk: `11:56:26.485 sg lath=none nil`.** Neither timing nor the spot: the entry change came at `11:56:25.050 hp+ 8391 14652/14652`, a second before the pick, and benilla refused the pick by name:

      by-name: "Lathoric the Black" (AnyUnit) -> NO MATCH over 116 named candidates (0 unnamed, ExactOnly); target left untouched

  Benilla's by-name search (`crates/benilla-app/src/target/by_name.rs:79`, `names.resolve_unit(guid, None, ...)`) keys a creature by the entry in its guid (8421, "Dorius"), not by OBJECT_FIELD_ENTRY. `UnitName` reads the descriptor, so it reads "Lathoric the Black". **Fix:** a new pick helper picks by the name, then by the first name for Lathoric ("Dorius"); the judgement stays on `UnitName`. Loot's corpse pick and click use "Dorius" too.
- **Fight: no spell in f+7..19.**
  - One's swing was refused for range, and the melee hold only started in Fight. One reached Obsidion at ~f+8.5. Neither Obsidion nor Lathoric moves (no `move 8400` / `move 8391` in either run).
  - His timers start when he holds a victim (`sg:273-290`). The run shows them 5.4 s after the start: `11:56:44.351 start 12734`, `11:56:48.345 start 10101` (+4.0), `11:56:52.383 start 12734` (+8.03).
  - **Fixes:**
    - Start holds melee at once.
    - Fight runs to f+30.
    - Fight judges the first Ground Smash anywhere in the step.
    - Knock Away is anchored on that cast at +3..5.5 s, and the second Ground Smash at +7..9 s.
- **Kill.** After the switch to Lathoric, One never swung (the fight tick bug above). Even a correct fight is 35166 hp of elites at ~35 a second, about 17 min. Obsidion evaded once One was out of reach and took Lathoric along (`11:57:17.736 gone 8391`).
  - **Fixes:**
    - 12 s of the player's fight on Lathoric, judged as `hp- 8391`.
    - A named FALLBACK `.die` on Lathoric (picked with the first-name fallback), then on Obsidion. CreditOnDie makes One the looter.
    - The deaths are judged on the wire, `hp- 8391 0/` and `hp- 8400 0/`, not by the death chat, which may name the summon by its first name.
    - The rows no-event fallback summons 8421 so that the "Dorius" pick and click work there too.

### sg-obsidion-reset: FAILED (Evade). The same cause

`12:11:10.243 gone 8391` came inside e+3, so the evade worked. `12:11:11.701 sg unit=dead` was Obsidion lying again after his `Reset`. Fixed by the health read. OB11's quote now says he lies again, alive and out of combat.

### sg-archaeologist: NELZE POSOUDIT (Setup, Dead). Card defect

`12:10:26.124 hp- 8400 0/20514 (-20514)`, yet `12:10:28.064 sg obs=alive`. The client drops the selection of a unit that dies, so the read saw no target. **Fix:** re-pick `Obsidion` by name after the kill, then read `UnitName == 'Obsidion'` and health 0. AR2 (`sg listed=no frame=gossip`) was already green.

### Rows: the update lands

Rows update `20261114190000` (fork/1181dev `ad8d142a7`) is now in every card's `depends`, and no card has an `expect_fail` any more.
- The package README's divergences don't touch these clauses when One plays alone with the runs spaced: the lost check and the assist read the starter only; one letter at a time; fixed steelshifter offsets; the fight goes to the starter; a 100 yd reset reach; events up to an hour.
- 3566 is refused without a living Obsidion on both modes, which is what AR2 expects.
- The headers say the D-notes in the quotes describe a rows world without the update.

### Spacing (RERUN)

`.respawn` acts on the server's selection (`Commands.cpp:4979`). A selected corpse comes back. A unit that is gone cannot be picked: the selection stays One, and nothing comes back until the unit's own 500 s timer.
- **Dorius cards** (both end with him gone): on one world, start the next at least 520 s after the last one ended, or run each on its own world.
- **Obsidion cards:** sg-archaeologist, sg-obsidion-reset, then sg-obsidion, each started right after the last one ended (the corpse must still be selectable), or 520 s apart.

### Still open until the lab

- why Obsidion and Lathoric never move in combat (a root, or no path);
- the anchored spell gaps on rows (Knock Away 840001 at 12 s against the spell list's 8 s);
- whether `.aoedamage` spares Dorius on faction 10;
- whether the "Dorius" pick and click reach Lathoric alive and as a corpse;
- the death chat's name for the summon;
- the letter click, which was never reached.

## Round 3 (after round 2, 2026-11-14)

Round 2 was green for sg-obsidion-reset on both modes (`w1-20261114-124451`, `i2-20261114-124718`) and for sg-suntara-lost on rows (`i3-20261114-130215`). sg-obsidion-reset's card.toml is unchanged. sg-suntara-lost changed in Setup only (see "Setup" below).

### Start, sg-obsidion on both modes (`w1-20261114-124752`, `i2-20261114-125231`): card defect

- **What happened.** The swing was started at the pick, while One stood about 20 yd off by the archaeologist. Each run then logged `swing refused: range` (w1 12:49:34.612, i2 12:56:02.183), and the melee hold walked in only after that.
- **Fix.** The hold now walks One in first. The card waits until Obsidion is within 9.9 yd (CheckInteractDistance 3), and only then starts the swing. The reset card keeps its swing from where One stands, as in the run that proved its evade.
- **The runner's range rule is right.** A swing at 9.9 yd falls in the hold's walk-in leg, which the rule exempts.

### Ambush, sg-suntara on both modes (`i3-20261114-124331`, `w2-20261114-124328`): card defect

- **What the runs showed.**
  - Four steelshifters come, both in the module (`sg:105-109`) and in the rows (attack target 6 on each summon).
  - Each one is summoned and set on Dorius in the same server tick. Its attack-start packet can reach the client before the unit does, and the client then drops it. That explains the 0 of 4 and 2 of 4 counts.
  - Every run logged all four `target 8337 -> 8284` from the units' own target field.
  - The window and the `.aoedamage` fallback were not the cause.
- **Fix.** The expect now reads `target 8337 -> 8284`, four in the window, one per unit.

### Setup, sg-suntara-lost on C++ (`w2-20261114-130014`): card made robust; suspected module or core defect

- **What happened.** An earlier card's escort ended at 12:50:45, and Dorius respawned at about 12:59:05. He was alive and at rest (npc flags 2, faction 231), but he was 44 yd from his spawn 10 s after the hop and 96 yd off 13 s later. The wire has no `move 8284` lines.
- **Suspected cause.** `.npc aiinfo` reads CurrentWaypoint 34/34, so the escort path state seems to survive the respawn: ScriptedEscortAI.cpp JustRespawned (:180) does not reset the waypoint index or the motion. This is unproven, and a lab `.npc aiinfo` read right after a respawn would settle it.
- **Fix.** Setup gains a home fallback. When Dorius is alive but not within 11.1 yd after the hop, the card sends `.die` and `.respawn`, which put him back on his spawn. The outcome is recorded as `sg home=fallback/respawn/none/nocorpse`.

### Dead, sg-archaeologist on both modes (`w1-20261114-124328`, `i2-20261114-124331`): card defect plus a runner gap

- **What happened.** With Obsidion dead the archaeologist (a quest giver only, npc flags 2) has nothing to offer. The 1.12 client gates a quest giver's cursor on its quest status (benilla `cursor_mode.rs:612-623`), so the right-click is NoAction (`host_click.rs:254`). The runner then stopped with "nothing to do: no service on …" (the runner's `testrun/timeline.rs:4722-4727`).
- **Fix.** Dead is now a shot read by eyes: no quest mark stands over him, read against the Alive step where his mark stood.
- **Runner gap.** The click should be able to record a no-service outcome instead of stopping the run.

### Other findings in the runs

- **Rows: Ground Smash repeats too slowly.** `creature_spells` 84000, slot 1 (Ground Smash 12734) repeats 9.2 s start to start on w1 (12:49:42.729, 51.911, 61.078), against 8.0 s in C++ and the card's 7-9 s window. Proposed change: delayRepeat 8 → 7, after checking the cast time.
- **C++ Kill (i2).** Lathoric evaded after the knock (attack stop 12:56:25.657), and One's attack was stopped in the same ms. This looks like lab mechanics and is left open for the rerun.

### Rerun

- **Obsidion trio, back to back on one world per mode:** sg-archaeologist, sg-obsidion-reset, then sg-obsidion.
- **sg-suntara:** both modes.
- **sg-suntara-lost:** on C++, and also on rows because its Setup changed.
- **Spacing:** every Dorius card runs at least 520 s after any other Dorius card on the same world.
