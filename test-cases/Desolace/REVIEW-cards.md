# Desolace card review (tc/de-review from 1697ca274, cards of 268e30494), 2026-11-16

Scope: the eight cards built by `test-cases/Desolace/de_cards.py`:
- de-melizza: Setup, Accept, Out, Wranglers, Credit, Hornizz, End, Turn-in;
- de-dalinda: Setup, Accept, Walk, Credit, End, Turn-in;
- de-dalinda-lost: Setup, Accept, Away, Back;
- de-iruxos: Setup, Use, Kill, Turn-in (Again added here);
- de-kragaru: Setup, Use, Kill, Again, Book, Turn-in;
- de-magnet: Setup, Place, Spectres, Fight, Turn-in;
- de-caravan-bottom: Setup, Reset, Stop, Accept, Ambush 1-3, Credit, Turn-in;
- de-caravan-top: Setup (the first half as a player, not judged), Camp, Stop, Accept, Ambush 1-3, Credit, Turn-in.

One (the level 60 Human Paladin) plays seven of them alone; Orko plays de-iruxos alone (5381 is Horde only). They were
checked against:
- SHEET.md (all sections: ME, DA, IR, KR, GM, GZ, W, D1-D15, the plans of 5, the open checks 6, the lab notes 7, the module
  defects 8.2 with R1, DECISIONS 1-5);
- the module's C++ (`modules/mod-zone-desolace/src/desolace.cpp`, "de") and the core it calls: `ScriptedEscortAI.cpp`,
  `TemporarySummon.cpp` (the despawn kinds), `Spell.cpp` (`CheckCast` of `SPELL_EFFECT_OPEN_LOCK`), `GameObject.cpp` (the
  GOOBER use, `ActivateToQuest`), `Unit.cpp` (the cast's abort on damage), `Object.cpp` (`IsValidAttackTarget`, for the
  `.aoedamage` clears), `Commands.cpp` (`.quest status`, `.npc summon`, `.npc info`, `.npc aiinfo`), `Creature.cpp`;
- the base dump `sql/base/tw_world_*.sql` (read as files, no DB): `quest_template`, `item_template`, `creature_template`,
  `creature_questrelation`, and the spell data of 18559, 19470, 19588 (cast times, interrupt flags);
- the runner and the judge (`crates/trt/src/testrun/timeline.rs`: the `until` mark, the click verdicts that stop a run,
  4693-4745; `judge.rs`: premises, marks, `expect_fail`);
- the precedents: `Felwood/REVIEW-cards.md` (this format), `Western-Plaguelands` and `Searing-Gorge` (the conditional FALLBACK
  `.npc summon` in Lua so a loot click does not stop a rows run), `Duskwood` and `Northwind` reviews.

There was no DB access, no lab run, no game client and no sub-agent. The fixes are in the generator only and the cards were
regenerated from it; the SHEET rows and plans that named the old windows and steps were corrected in the same commit.

Tool checks, after the fixes:
- `de_cards.py`, then `de_cards.py --check`: up to date, 8 cards (all 8 changed). The generator, the SHEET, the cards and
  this file have 0 CR.
- `lint-cards test-cases/Desolace`: 8 cards, 8 clean, 0 errors (lua-syntax 0, window-owner-maybe 0; teleport-floor: 27 points
  checked).
- `play --dry` (dist `trt-0.2.1-787508e4-b15a05c378`): all eight say "ok: the card resolves and is self-contained".

| card | as built | after the fixes |
|---|---|---|
| de-melizza | GO with a risk: on a rows world every later wait runs to its maximum (about 18 min against a 700 s card timeout, F6). | **GO** for the first runs, with 7.1 and 7.3. |
| de-dalinda | GO with a minor: the chain premise named 1438 and 1439 only (F9); the rows waits as F6. | **GO** for the first runs, with 7.2. |
| de-dalinda-lost | GO with a risk: Back was green on a rows world on nothing (F7). | **GO** for the first runs, with 7.2 and 4.2. |
| de-iruxos | **NO-GO**. F1: IR1's u..u+5 window shorter than the pick's 5 s cast; F2: item 3 was "judged" on a second use the spirit's blows abort (a false green on the unfixed C++); F3: the loot click stops every rows run. | **GO** for the first runs, with 4.1. |
| de-kragaru | **NO-GO**. F1: KR1's u..u+6 window as IR1; F4: the second use (KR3) summons a second Kragaru on the rows and breaks Kill; F5: Book's fight ended at once (the death count is cumulative) and its loot click could take the first, looted corpse. | **GO** for the first runs. |
| de-magnet | **NO-GO**. F3: the loot click on "Magrami Spectre" (a living or looted one, or none on the rows) stops the run; F8: GM7 judged a quest state the named `.additem` made. | **GO** for the first runs. |
| de-caravan-bottom | **NO-GO**. F3: the click on Rigger stops every rows run (exit 3, never "expected fails only"); F6: the later waits run to their maximum. | **GO** for the first runs, with 4.3. |
| de-caravan-top | **NO-GO**. F3 as bottom (Rigger in the Setup, Cork by guid at point 164 out of reach); F10: Ambush 2 and 3 ended at once (the Kolkar names repeat, the count is cumulative); F11: the GZ18 forbid was vacuous (the hop with GM on). | **GO** for the first runs, with 4.3 and 4.4. |

## 1. Findings and fixes

### F1 (major, de-iruxos Use, de-kragaru Use; IR1, KR1). The windows were shorter than the cast
The Demon Pick (18559) and the Gem of the Serpent (19470) both have castingTimeIndex 6 = 5 s (the same as Opening 6478). The
summon comes when the cast ends: at u+5 at the earliest for the module, u+7 for the rows' `gos` (2 s later). IR1 read
`seen 11876` in u..u+5 and the attack start in u..u+8; KR1 read `seen 12369` in u..u+6 and the `.gps` at u+7. Fixed: IR1 in
u..u+10 and the attack start in u..u+14 (Use waits 14 s); KR1 in u..u+14, the `.gps` at u+12. SHEET IR1 and KR1 rows say so.

### F2 (blocker, de-iruxos; item 3). The module fix was judged on a use that cannot finish
The card's second use was made while the spirit was beating on Orko. 18559's interruptFlags 31 include the abort on damage
(`Unit.cpp:1004`) and `.god` still takes the blow (it only holds the health at 1), so the cast never ended and no second spirit
came on the unfixed C++ either: a false green for item 3. Fixed: a new Again step after Kill: 5381 complete, the spirit dead,
Orko uses the pick on the crystal again (a left click on object 32541) and a forbid of `seen 11876` in ua..ua+12 judges item 3
FIXED (red on C++ until the module fix lands; the rows copy it). Two premises: the Use step's spirit came, 5381 complete.
The "in use while a spirit lives" half of item 3 is not playable (every use under the spirit's blows is aborted) and is said so
in the prose.

### F3 (blocker, de-iruxos Kill, de-magnet Fight, de-caravan-bottom Accept, de-caravan-top Setup and Accept). A click on a unit that is not there stopped the run
A click verdict other than Acted stops the run (`timeline.rs:4693-4745`); a stopped run is exit 3, never "expected fails
only". On a rows world: no Demon Spirit corpse to loot (Kill), no Magrami Spectre (Fight), no Rigger (bottom Accept, top
Setup), and Cork stays at his spawn far from point 164 (top Accept clicked his guid). Fixed:
- Kill (iruxos): where no living spirit is selected after Use, a named FALLBACK `.npc summon 11876` in Lua puts a temporary one
  at Orko for the fight and the loot (the Western-Plaguelands form); the step stays cannot-judge on its premise.
- Fight (magnet): the loot click is gone (the nearest "Magrami Spectre" can be living or already looted, a "nothing to do"
  stops the run); the eight Ghost-o-plasm come by a named FALLBACK `.additem 15849 <8 - held>`; the 80 % drop is not judged.
- The caravan: the reset probes for Rigger at r+10 (`trtCvOff`); where no caravan came the accept's giver is a temporary
  Rigger (11626) or Cork (11625) by a named FALLBACK `.npc summon`, clicked by name, removed by `.die` after the accept
  (both templates carry npc flag 2 and their quest relation, 5943 / 5821, so the dialog opens).

### F4 (major, de-kragaru Use; KR3). The second use broke the rows run
The card made a second use at u+10 "to record KR3". On C++ Kragaru's blows abort the 5 s cast (as F2), so nothing is recorded;
on the rows he may not attack, the cast lands and a second Kragaru makes Kill's "dies." and the loot ambiguous. Fixed: the
second use is gone; KR3 is "not played" in the SHEET.

### F5 (major, de-kragaru Again, Book; item 4). The fight's death count was cumulative
`trtDie` counts every "X dies." line of the card, so Book's `trtDie['Lord Kragaru'] >= 1` was true at once (the first Kragaru
fell in Kill), and `fight_acts` had the same flaw for any second fight. Fixed: `fight_acts` counts from its own start
(`trtKd0`), Book has its own fight with a 20 s exit when no living Kragaru shows (the unfixed C++: none comes), and the book for
the turn-in comes back by a named FALLBACK `.additem 15803 1` only if it is not in the bags (a name click could take the first,
looted corpse, still on the map 310 s). Again reads its premise (one death, the kill's clock set), waits 12 s after the use
(was 8: a 5 s cast plus the rows' 2 s), and stays the item 4 judge. Card estimate 330 -> 420 s.

### F6 (major, de-melizza, de-dalinda, both caravan cards). A world with no escort ran every wait to its maximum
The premises made the later steps cannot-judge, but their `until`s still ran to the end: de-melizza about 18 min on a rows
world against a 700 s card timeout, the caravans worse. Fixed: one flag per card set where the start is first proven
(`trtEscOff` after Melizza's walk read and Dalinda's walk premise, `trtCvOff` after the caravan's Rigger probe, `trtSpecOff`
after the spectres' wait), every later follow / fight / line wait ends at once on it (`follow_until`, `fw_until`, the caravan's
untils, the magnet fight), and every caravan step after the reset but the Camp reads "de caravan=on" as its own premise. The
flags start nil in the `trtwatch` reset of every card.

### F7 (major, de-dalinda-lost Back; DA7). Green on a rows world on nothing
On a rows world Dalinda never leaves, the hop back sees her (`seen 5644`) and her flag is 2: Back went green with no escort.
Fixed: Back reads 1440 in the quest log first; "de q=failed" is its premise.

### F8 (minor, de-magnet Fight; GM7). A FALLBACK's result was judged
"de q=complete" after `.additem 15849 8` judged what the GM put in the bags. GM7 is now judged by the four "Magrami Spectre
dies." lines only; the quest state is the Turn-in's premise.

### F9 (minor, de-dalinda, de-dalinda-lost; quests_rewarded). The chain was short
The base `quest_template` reads 1437 (prev 0) -> 1465 -> 1438 (Alliance, races 589) -> 1439 -> 1440, each PrevQuestId the
one before (also `20260516210743_world.sql:1409` for 1440; no later update touches them). The cards gave 1438 and 1439 only.
Fixed: `quests_rewarded = [1437, 1465, 1438, 1439]`; the prose and SHEET 6.3 say where it was read. 5381 prev 0 (none),
6027 prev 5741 (kept).

### F10 (major, de-caravan-top Ambush 1-3; GZ14). Ambush 2 and 3 ended at once
The three top ambushes are the same two names (Kolkar Ambusher, Kolkar Waylayer), and `trtds(...) >= 4` read the card's whole
count: Ambush 2 and 3 were done before they began. Fixed: each ambush counts from its own start (`trtDs0`).

### F11 (major, de-caravan-top Camp; GZ18, GZ10). The forbid was vacuous and GZ10's mark early
The hop to the camp was made with `.gm on`: a GM is sent the hidden units, a unit already sent is not sent again after
`.gm off`, so the `seen 12245` forbid over g0..g2 could never fire. Fixed: g0, then the `.go xyz` to point 141 with GM off,
the `.gps` probe, g2. GZ10's mark came at 28 yd (`CheckInteractDistance` 4), up to 11 s before Cork stops at the camp's point:
now at 11.1 yd (2), the window cp..cp+12. The arrival wait's maximum is 900 s (the comment said 450).

### F12 (minor, all cards). Reads that could stop a rows run
`.npc info` and `.npc aiinfo` waited on a `wait_for` of their reply; with no unit selected (a rows world, a unit that never
came) a missed `wait_for` stops the run. Now an `until` on the reply's first field (`npcFlags: ` / `AIName: `) caught by the
`trtwatch` system-message branch, 20 s at most.

### F13 (minor, de-iruxos, de-kragaru, de-magnet; quests_absent). The header's promise was not kept
The header says "a card's quest is absent before the run (the harness's quests_absent)", but these three gave none. Now 5381,
6027 and 6134 are absent before the run (a rerun after a failed run starts clean).

## 2. The builder's points

- GZ1/GZ2 Reset (`.die` + `.respawn` on Cork): sound as a named GM reset (DECISIONS 2); the step is the rows' first red
  (`expect_fail` i3 / w1) and now also carries the Rigger probe of F3/F6.
- GZ18 Camp: kept rows `expect_fail` (D9: the rows show the vendor always); the hop fixed by F11.
- The magnet loot and its FALLBACK: the loot click is gone (F3); the FALLBACK is named and counts what is held.
- de-kragaru Again / Book: kept and fixed (F5); Again judges item 4 FIXED; Book is the turn-in's way back.
- de-dalinda `quests_rewarded`: proved from `quest_template` (F9).
- The widened windows: IR1 and KR1 widened further (F1); GZ10 re-anchored (F11); ME6 / GZ3 / GZ12 widened to the step are
  sound (each has its own step mark and the line it waits for).
- The run order: de-dalinda-lost, de-dalinda, de-iruxos on one world (the courtyard); de-caravan-bottom then de-caravan-top
  (2 min apart); the rest free. Sound; unchanged.
- `.aoedamage` sparing: sound (section 3).

## 3. Checked and sound

- The `.aoedamage` clears spare the subjects: Melizza (faction 474 -> 369) is hit only where One's reputation is at war
  (`Object.cpp:6072-6091`); Dalinda has unit_flags 4610 (not attackable); the caravan (35, and 495 with friendly_mask 1) is
  friendly.
- Item 4's timing: the 120 s lockout counts from the use, the corpse stands about 310 s (`TIMED_DESPAWN_OUT_OF_COMBAT`, the
  corpse counts as out of combat; Corpse.Decay.NORMAL 300); a use at k+125 is past the lockout and meets the corpse.
- The rows' Kragaru (`TIMED_OR_DEAD`, rank 0): a looted corpse goes in about 40 s (Rate.Corpse.Decay.Looted 0 -> respawnDelay/3).
- `.quest status` reads "Quest ID: %u - [%s] - Rewarded: %s (%s)" (`Commands.cpp`); the cards' substrings match it.
- The item cooldowns allow the second uses: 14523 none, 15766 1 s, 15848 30 s (the crate is used once).
- `OPEN_LOCK` `CheckCast` has no quest check, so the pick on the crystal with 5381 complete is cast (item 3's measure is
  possible); GOOBER `ActivateToQuest` only sets the client flags (see 4.1).
- The lead faction line is on every card (One for seven, Orko for de-iruxos); the `expect_fail` lists are only on i3 / w1.
- No task ids and no tool names in the cards' prose; the generator and the cards are LF only.

## 4. Left open for the first runs

1. de-iruxos Again: whether benilla's left click on the crystal binds the pick's cursor when 5381 is complete (the client may
   grey the GOOBER out); an "Unbound spell cursor" stops the run at Again. The same on a rows world.
2. de-dalinda-lost: the far point 140 yd south-east is under a structure (surfaces at 112.8 / 110.1 / 107.6 over the floor
   101.06): the walk or the `.go xyz` may land on the roof; 1440 fails either way (beyond 100 yd).
3. The caravans: the first `.npc summon` of Rigger / Cork on a rows world (the dialog, the accept, the `.die` after); the Cork
   run time from point 42 to the camp (the arrival wait is 900 s); GZ10 with the 11 yd mark.
4. de-caravan-top: the whole card is about 40 min (DECISIONS 3 keeps the 10 min camp).
5. The counts of the `.aoedamage` clears (7.3), the texts (benilla's, unverified: tolerant substrings), and whether Melizza is
   spared where One is not at war with the Gadgetzan factions.
6. The Demon Pick's and the gem's 5 s cast (castingTimeIndex 6) under the lab's latency.
