# Rares cards: the review before the first live runs

An Opus read of the twelve cards against `SHEET.md`, the module (`modules/mod-wboss-rares/src/boss_rares.cpp` on 1181dev), the core's format strings, the judge (`crates/trt/src/testrun/judge.rs`) and the Round 1 lessons of the Dragons of Nightmare and Naxxramas Opening reviews. Classes: (a) the card is wrong, (b) the module is wrong, (text) a header or quote only. One line per finding: card, what, why, fix.

## Findings

- **ra-mallon (a)**: ML4 and ML7 expected `Display ID: 18750` / `Display ID: 12237`; the core prints `DisplayID: %u (Native: %u).` (mangos_string 539), so neither could ever match. Fix: `DisplayID: 18750 (` and `DisplayID: 12237 (` (the current display, before the native one).
- **all twelve (a)**: every timed hold (`g1`, `g2`, `e15`; Mallon's `q2`, `q13`, `q14`, `q16`, `h29`, `h75`) was an `until`'s own mark, and the judge starts a window after such a mark 2 s early (MARK_LEAD_MS). ML3's "no 27737 in x1+2..x1+13.5" really read x1+0, its "a 27737 in x1+14..x1+16.5" read from x1+12, ML5 from x1+27, and each gap's anchor could be a line up to 2 s before its mark. Fix: `hold_until` puts a plain `mark` right after the hold (no lead).
- **ra-grugthok (a)**: GT3 had no `seen 3909`, so a cast with no totem would pass. Fix: an expect `seen 3909 ` on the wire within 2.5 s of the first `spell 10463 by 49005` (`anchor_on`; the spell's start is sent before the summon's object).
- **ra-grugthok (a)**: the Lightning Shield read at a+34 fell inside GT2's first window, which ends at a+34.5 with the 3 s cast wait. Fix: read at a+36.
- **ra-molly (a)**: MO8 (no Shock 12553, no Frostbolt Volley 8398 by 61498 in a..a+55) had no clause. Fix: two wire forbids anchored on the attack line, a+0..a+55.
- **ra-molly (a)**: MO4's third Overclock (23..25.5 s after the second) was not judged: the gap-mark rule dropped `g1` and `g2` for a 24 s repeat in a 55 s fight. Fix: a mark `g0` at a+20, between the first and second Overclock, read as an Overclock gap (it ends by about a+52.5); the gap quotes now cite MO4, not MO2.
- **all twelve (text)**: the header said Devotion Aura, Fire Shield, Claw Cover and Regrowth "send no packet". Only Fire Shield (`AddAura`) sends none; the other three are triggered casts with a visual, so they do send a line. Fix: the header says all four are read by `.list auras` and their wire line is not relied on. LA1's quote is changed to match.
- **all twelve (text)**: the header said the Restore leaves "One a GM at the stand". After a re-pull, One stays a GM where the second fight was. Fix: the header says where One stays. It also says the slot reset at teardown restores One's flags, and every Setup starts with `.gm on`, so the next card copes (as in dn's Restore).
- **all twelve (text)**: the header called the `.npc info`, `.npc aiinfo` and `.list auras` lines "unverified". They were checked against the core's strings 539/541, 1505 and 467/468; only the display line was wrong (above). Fix: the header now quotes the strings.
- **ra_cards.py (no change to cards)**: `aiinfo_read`, `aiinfo_checks`, `npcinfo` and `hp_read` were each defined twice, and the later copy won. The dead first copies are removed; the regenerated cards are byte-identical.
- **all eleven but ra-molly (b)**: the eleven `SetInCombatWithZone()` calls are still in the module on 1181dev, and no module-fix branch exists yet. The cards keep C1 as `forbid_err` from the Setup with no `world_noise` row (SHEET DECISIONS, default 3). So until the fix lands, every C++ run's Pull and Fight (and Re-pull) is red on the "isn't an instance" line; that red belongs to the module, not the card. The header now says so.

## Checked, no change

- **Mode C++ / Mode rows**: the pattern is the bare struct name. All twelve struct names match the module, and each ends in `AI`, which no ScriptName does (`boss_tarangos` against `boss_tarangosAI`). So the Naxx over-match cannot happen. The plain substring holds for both the GCC mangled name (`...15boss_tarangosAIE)`) and an MSVC name, so the Naxx `E) ScriptName` form is not used.
- **Spell ids, timers, HP edges**: every spell id, first window, repeat and cast wait matches the module. The x0/x1 edges (6295/6294, 15091/15090, 3019/3018, 2607/2606, 4398/4397, 3350/3349, 2939/2938) are each the lowest health at or above the mark under the module's strict float `<`. ML2 (one id 27737 for both timers) and LA5 (Hammer of Wrath is never re-armed) stay red as the C++ stands; both clauses say so.
- **C1 ruling**: per DECISIONS default 3 (see the (b) finding above).
- **Side loop**: the stand is west first, then the compass, accepted only within STAND_DZ 6 of the unit's height, with an `lv=yes` premise. This is dn's tested loop.
- **Restore**: the unit is alive, whole and home; One's auras come off by `.unaura`; his pool comes back by `.modify hp` with the Setup's value. It leaves One a GM (see the header fix).
- **Trash, not-with, lead, prefix**: trash is "none known" with its reason. The not-with lines are ra-kargron with bp-grark / bp-grark-lost and ra-ashbeard with sg-suntara / sg-suntara-lost, and all four ids exist. The lead line is One (Alliance): each rare is hostile to both factions on contested ground. Every title starts with "Rares: ".
- **Round 1 lessons**:
  - Marks are set before their lines (lread, sel_auras, the pushes).
  - The pull waits 40 s.
  - No spell needs a target with mana; One is a Warrior. SHEET section 4's "Paladin" is a SHEET slip; no card says it.
  - The swing stop retries.
  - There are no summons except Grug'thok's totem, which is named in the Pull's forbid by `friends`.
  - GM off in the Setup is harmless: no rare has an add to take the lead, and the Pull's forbid names any other attacker.
- **Parses**:
  - Health matches `Health (base): %u. (max): %u. (current): %u.` (541).
  - aiinfo keys on `AIName: ` (1505).
  - `.list auras` keys on `Target unit has ` (467) and `id: N ` (468).
  - npc info keys on `npcFlags: ` (539).
- **Wire lines**: every spell read on the wire is non-triggered, or triggered with a visual, so IsNeedSendToClient sends it. Rage-cost spells cast regardless (CheckPower lets creatures cast without the power).

## First run

The first C++ world is i1 (or i2). Expect the Pull and Fight to go red on C1 until the module fix drops the `SetInCombatWithZone()` calls; every other clause is judged as written. The rows worlds (i3 / w1) wait for the rares' rows package.

## Round 3

The reds of the second round on w2 (C++), read from their run folders. All twelve cards ran; crendus, grugthok, larsarius, mallon, molly and kargron are red only on the expected Mode rows step.

- **Superseded runs**: ashbeard w2-20261122-235000 (its Mode C++ red came from the hop fall-through) and kargron w2-20261122-234544 (the short name) ran on the cards of the first round, whose card.toml differs from the current one. They are superseded by w2-20261123-012637 (ashbeard) and w2-20261123-012247 (kargron, only the expected Mode rows red).
- **ra-kintozo KT2, ra-jalakar JA1 and JA3, ra-zareth ZA5, ra-ashbeard AB1** (w2-20261123-004436, -005604, -011915, -012637): no Sunder Armor 11596, Thunder Clap 11581, Demoralizing Shout 11556 or Sweeping Strikes 12292 line and no aura. **Module defect**, already SHEET D18 (item 11): the units have no rage, and `DoCastSpellIfCan` answers `CAST_FAIL_POWER` (`CAI:68-69`; the calls at `br:706`, `:776`, `:848`, `:866`, `:924`). No new D-line. The clauses stay red until the module fix. The "Wire lines" bullet above ("rage-cost spells cast regardless") was wrong; D18 replaces it.
- **ra-jalakar JA2** (w2-20261123-005604): the next Knockback came 0 times. The knock at 00:57:05.2 threw One about 50 yd. Jal'akar chased him and evaded at 00:57:13.1: its template 49010 has `leash_range` 40, and `Creature.cpp:927` evades a unit standing beyond the leash from its combat start, checked every 3 s. The evade reset the timers. **Card fault on world data** (rows equal), new SHEET **D20**. Fix: the knock watch. `trtkb()` runs first in every poll of the fight, the HP push and the re-pull. Once the unit (the target, in combat) has been out of 11.1 yd for 1 s, it says `.go creature 2565701` once, a FALLBACK hop onto the unit's live spot, then waits 4 s before it can hop again. Waits of 0.5 s or more in those steps become polled waits. The JA3 sample loop selects One only for each `.list auras` and selects the unit again on the next poll, so the watch keeps reading. A `ra kb n=` line records the hops of the fight.
- **ra-tarangos** (w2-20261123-011113): another creature attacked One. The Draconic Mageweaver 6131, guid 36421, joined the pull 2 s after the walk in. It is a patroller (movement_type 2): its spawn row is 70 yd off, but its path passes 10 yd from Tarangos's spawn. **Card fault on world data.** Fix: the Setup kills it before the hop to Tarangos (`.go creature 36421`, a pick by name, one `.die`, respawn 600 s), with a premise `ra cp ok=killed` / `dead`. The card's `trash_why` and the SHEET's open check 9 name it.
- **ra-knight KN4** (w2-20261123-011455): Enrage 28131 came already at x0. The 100-point spell-form push was wholly absorbed by Spellstone 128 (aura 69, 400 points). A zero-damage hit takes the early path of `Unit::DealDamage` (`Unit.cpp:769`) and never reaches `Attack()` (`:922`), so One had no victim. The plain x0 push then started his melee, and the swing took the unit past the edge. **Card fault.** Fix, in every card: the push is now 1000 points (`.damage 1000 1 585`), set under a new mark `<p>s`, with a premise that a `hp- <entry> ` wire line comes between `<p>s` and the health read `h<p>` (an absorbed push makes no victim). None of the edges or marks lies within 1000 of a unit's full health.
- **Tool (trt) faults**: none found.
- **Checks**: `trt lint-cards test-cases/Rares`: 12 cards, 0 errors. `trt play <id> --dry --cases test-cases`: ok for all twelve; every card changed, because the shared Lua helpers grew.
- **Left for a live run**:
  - whether the hop keeps Jal'akar inside its leash, so that JA2's second Knockback, JA4 and JA5 are read;
  - whether the `.die` on 36421 clears Tarangos's pull;
  - whether the 1000-point push lands through Spellstone, so that KN4's x0 holds;
  - D18's clauses stay red until the module fix.

## Round 4

The third round on w2 (C++, ServerTrace on), all twelve cards one at a time on the cards of round 3 (each run folder's card.toml equals the card here). No card changed in this round.

- **Exit 5 is not "cannot judge"**: crendus w2-20261123-031525, grugthok -031913, larsarius -032905, mallon -033207, molly -033714, tarangos -033948, knight -034340 and kargron -035123 ended exit 5, which is the judge's "only the expected reds" (`EXPECTED_ONLY`); "cannot judge" is exit 6. Each has no "nelze posoudit" clause; its only red is the Mode rows step (its expect and its forbid), declared `expect_fail` on the C++ worlds. These eight are green on C++.
- **Round 3's open checks, proven**: the knock watch keeps Jal'akar in its leash (`ra kb n=1` at 03:26:38; JA2's second Knockback, JA4 and JA5 green); the `.die` on 36421 clears Tarangos's pull (`ra cp ok` at 03:40:08); the 1000-point push lands through Spellstone (wire 03:46:11 `hp- 49007 25364/26070 (-600)`, KN4's x0 green).
- **ra-kintozo KT2, ra-jalakar JA1 and JA3, ra-zareth ZA5, ra-ashbeard AB1** (exit 1): no Sunder Armor 11596, Thunder Clap 11581, Demoralizing Shout 11556 or Sweeping Strikes 12292 line in the whole run, and no aura, while the same units' spells without a rage cost went out (Kin'Tozo 12686 and 28131, Jal'akar 19813 six times and 28131, Zareth 6434, 15087, 19627 and 20294, Ashbeard 28131). **Module defect**, SHEET D18 (item 11), as before. Every other clause of these cards is green. The clauses stay red until the module fix.
- **Trace gap, no fix**: the trace writes only the casts that go out; a `CAST_FAIL_POWER` leaves no line, so D18 is read from the absence next to the other spells, not from a failure line.
- **Checks**: `python ra_cards.py` writes the twelve cards unchanged; `trt lint-cards test-cases/Rares`: 12 cards, 0 errors.
- **Left**: D18's five clauses, after the module fix: a rerun of kintozo, jalakar, zareth and ashbeard on a C++ world.

## Round 5

The reds left after the module fix of D18 and the rows package: ra-jalakar JA3 on both modes (w2-20261123-064013, w1-20261123-064302) and ra-crendus on rows (i3-20261123-070934, w1-20261123-043538: the Pull's premise never met).

- **ra-jalakar JA3** (both modes): the Demoralizing Shout now goes out and lands on One (wire 06:41:47.058 `spell 11556 by 49010 hit on player`, `aura+ player 11556 x1`, `auras player: 2457 11556 11581`), yet every `.list auras` of the sample window answered `Target unit has 0 auras:` (nine reads, 06:41:45-06:42:07), while One carried 11 auras in the Setup's read. The knock sample loop picked One (`TargetUnit('player')`) and said `.list auras` in the same Lua chunk; the chat packet overtook the client's selection packet (benilla sends the selection a frame late, the reason trt holds its own GM lines behind `last_selection_unix_ms`), so the server read the unit, Jal'akar, who has no aura. Every round since the knock watch came (round 3) read the unit. **Card fault.** Fix: three polls a read (One picked, the read 0.5 s later, the unit picked again on the next poll), and a premise forbid of `Target unit has 0 auras:` in the window: a player always carries his stance and his race's passives, so a 0 is a read of the unit.
- **ra-crendus, rows** (exit 3): One never reached the unit. From the west stand (-6582.6 189.7) the walk in went down into a ditch and stopped at x -6564.7, 10.1 yd off and 9 yd below the unit, at the bank of its knoll (`walk in stopped ... (blocked)` six times from 06:12:29; the floors under the line rise 1.4 yd a yard there, steeper than the client's 50 degrees). On the C++ worlds the unit pulled One by sight from that ditch (w2-20261123-031525: `attack start by 49006` at 03:16:40.305, One at z 20.2), so the Pull never needed the walk; the rows' `CreatureEventAI::MoveInLineOfSight` skips a target more than 3 yd below, the C++ `ScriptedAI::MoveInLineOfSight` has no such gate (SHEET D21, core). **Card fault** (a stand whose walk in cannot reach melee), with the AI bases' difference recorded as D21. Fix: three stands 28 yd south-southeast on the hill above the knoll's saddle (-6546.0 163.0, -6547.8 162.5, -6544.1 163.7, floors 45.1-46.7): the walk goes down the hill into the saddle (z 26) and up the knoll at most 0.85 yd a yard (the floors read on a 0.5 yd grid by the teleport-floor lint's data), so One reaches melee and swings on both worlds.
- **Checks**: `python ra_cards.py` changes ra-jalakar and ra-crendus only; `trt lint-cards test-cases/Rares`: 12 cards, 0 errors; `trt play ra-jalakar --dry` and `trt play ra-crendus --dry`: ok.
- **Left for a live run**: ra-jalakar on a C++ and a rows world (JA3 read on One); ra-crendus on a rows world and a C++ world (the walk in from the new stand reaches melee; the C++ unit may pull One on the hill first, either way the Pull's premise is its attack line).
