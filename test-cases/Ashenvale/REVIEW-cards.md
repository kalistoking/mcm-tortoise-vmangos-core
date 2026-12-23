# Ashenvale card review (tc/av-cards from c94bd66f3), 2026-11-14

Scope: the seven cards built by `test-cases/Ashenvale/av_cards.py`:
- av-feero-lost: Setup, Accept, Away, Back;
- av-feero: Setup, Accept, Ambush1, Ambush2, Final, End;
- av-vorsha: Setup, Accept, Brazier, Waves, End;
- av-vorsha-lost: Setup, Accept, Brazier, Wait, Fail, Back;
- av-ruul: Setup, Accept, Ambush1, Ambush2, End;
- av-torek: Setup, Accept, Path, Gate, End;
- av-foulweald: Setup (the accept inside), Use, Banner, Murgut, Loot, End.

One (Alliance) leads the two Feero cards and Orko (Horde) the five others, alone, level 60. The cards were checked against:
- SHEET.md (the rows W, FE, MU, RU, TO, FW, Q and D of section 1; the card plan 5 and 5.1; DECISIONS; the open checks 7);
- the module's C++ (`fork/1181dev:modules/mod-zone-ashenvale/src/ashenvale.cpp`) and the core's `ScriptedEscortAI.cpp`;
- the fork's base SQL by `git show`: `script_waypoint` of 4484, 12717, 12818 and 12858 (each leg and wait), `creature` round every path, clear spot, away spot, the brazier, the mound and the gate, with `creature_template` and `faction_template` for the hostility;
- the runner's judge (`judge.rs`: `owner_span`, the fight steps, `without` by time and caster; `session.rs`: `truth_probe`, so a bare `until` expression is valid);
- the Loch Modan swing model (`lm_cards.py`) and the Searing Gorge, Silverpine and Westfall reviews.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `av_cards.py`, then `av_cards.py --check`: up to date, 7 cards. Three new floor rows (the late-leg clears of Ruul's path) were fetched by vmapfloor. The generator is LF (0 CR).
- `lint-cards test-cases/Ashenvale`: 7 cards, 7 clean, 0 errors (teleport-floor: 34 points checked).
- `play --dry` (dist 0.2.1-1d893d3ab-ba2e0c9c32): all seven resolve ("self-contained").

| card | as built | after the fixes |
|---|---|---|
| av-feero-lost | **GO** | **GO**. C++: every judged step green. Rows: Accept declared; Away and Back cannot-judge. |
| av-feero | **NO-GO** (F1: swings out of reach in the three fights; F2: 1374's window can miss) | **GO**. C++: green. Rows: Accept declared; the rest cannot-judge. |
| av-vorsha | **NO-GO** (F1; F4: the waves' `seen` caught static nagas; F5: a Sea Witch by point 14) | **GO**. C++: green. Rows: Accept declared; the rest cannot-judge. |
| av-vorsha-lost | **GO** (F5 and F4 touch it lightly) | **GO**. C++: green. Rows: Accept declared; the rest cannot-judge. |
| av-ruul | **NO-GO** (F1; F4: the village's statics stream in during the `seen` windows; F5: the late legs were not cleared and the clears respawn before Ruul gets there) | **GO**. C++: green. Rows: Accept declared; the rest cannot-judge. |
| av-torek | **NO-GO** (F1; F3: a swing out of reach at the gate; F4: the outpost's statics; F7: the gate fight could end at once) | **GO**. C++: green. Rows: Accept declared; the rest cannot-judge. |
| av-foulweald | **NO-GO** (F1 in Banner and Murgut; F6: Loot had no premise) | **GO**. C++: green. Rows: Use, Banner, Murgut and End declared; Loot green or cannot-judge. |

---

## 1. Findings and fixes

### F1 (blocker, every fight). The swing started out of reach and toggled
`trtft` called `AttackTarget()` on the first tick of every pick, and again on every tick where the player was out of combat. In 1.12 `AttackTarget()` toggles the swing. The melee hold was still walking One in, so the first call gave "swing refused: range", and in a fight step any refused swing fails the step. Out of combat, each later tick switched the swing off again. `trtkm`'s defence did the same through `AttackTarget()`, and it read a lying unit as dead through `UnitIsDead`.

Fix (`LUA_AV`), the Loch Modan model:
- `trtswing()` keeps the swing state from PLAYER_ENTER_COMBAT and PLAYER_LEAVE_COMBAT, and calls `AttackTarget()` only when the swing is off.
- `trtreach()` starts the swing only after the target has stood within 9.9 yd (`CheckInteractDistance 3`) for 1 s.
- `trtft` resets the reach clock on a new pick and calls `trtreach()`.
- `trtkm`'s defence uses `AssistUnit('target')` (a unit token), then `trtreach()` and `FollowUnit`. Alive is read as `UnitHealth > 0`.
- The melee hold of `fight_acts` still walks One in (to 11.1 yd, facing the target).

### F2 (major, av-feero Final). 1374's window could miss
1374 was allowed only in k2 + 80..150. Two things make it come earlier:
- The run from point 21 to point 29 is 551 yd at 7 yd/s, about 80 s.
- The escort's wait timers at points 20 (5 s) and 21 (20 s) may run out during the scouts' fight. Then Feero leaves at once after k2.

Fix: the follow runs to k2 + 161, and the record's window is k2 + 45..160 (quote and header prose updated).

### F3 (major, av-torek Gate). A lone swing at the gate
After the g7 follow, `lua("return trtft({'Duriel Moonfire'}, 0, 1)")` swung at Duriel from wherever the follow had left Orko, before the melee hold. Fix: the line is gone. `fight_acts` picks Duriel first by its name list.

### F4 (major, av-ruul, av-torek, av-vorsha). A static spawn read as a summon
Static spawns share entries with the summons:

| card | entries | statics within 160 yd of the path | effect |
|---|---|---|---|
| av-ruul | 3921, 3922, 3926 | 32 | they stream in during the long `seen` windows on the walk |
| av-torek | 12896, 12897 | 14 | several 5-8 yd from Torek's path |
| av-vorsha | 3711, 3712, 3713, 3715 | 31 | some wander (12 yd) |

Fix:
- A `STATICS` table in the generator, citing `cre`, and a `nostatic(entry)` helper.
- Every `seen` and `attack start` check of a summoned entry, and the `seen 3713` forbid of av-vorsha-lost Wait, now has `without` set to `" hp 0/"` plus the wire guid of each static (0xF130 << 48 | entry << 24 | guid).
- The attack checks name their target from the C++:
  - `on 12818` for Ruul's ambushes (`av:387`);
  - `on 12858` for Duriel (`av:502`);
  - `on 12717` for the waves and Vorsha (`av:212`);
  - `on player` for Feero's assassins (`av:719`).
- Duriel 12860, Vorsha 12940, 3717, 3944 and Feero's summons have no static spawn by the paths. Their reads were sharp already.

### F5 (major, av-ruul; minor, the Muglash cards). The clears
**Ruul.**
- Leg 21-24 was not cleared. On it stand:
  - Wildthorn Stalker 34838, 4.3 yd from the leg;
  - Thistlefur Avenger 32511, 12.5 yd;
  - Dal Bloodclaw 32882, 20.6 yd;
  - three Thistlefur Shamans: 32480 at 18.2 yd, 32488 at 3.6 yd (wander 15) and 32479 at 25.4 yd.
- Ruul reaches points 21-25 at about acc + 180..280. The first clears came about 80 s before acc, and every clear respawns 300 s after it. So the bear 3809 (2.8 yd from point 25) and the village's south clears were back before Ruul got there.
- Totemic 32461 was 30.5 yd from the (3455, -592) spot. Ursa 32442 and Totemic 32462 were 24-28 yd from points 10-11.

Fix:
- Eleven clears in the path's order, the late legs last: three new spots on the path, (3450.9, -471) r25, (3340, -449) r30 and (3304, -490) r35, and the bear's spot last. The (3430, -625) and (3455, -592) radii go to 35. No clear is within 28 yd of the cage.
- The 3D rescan at 30 yd leaves only two Den Watchers at 29.8 and 29.9 yd, beyond a level 23 creature's reach.
- End now follows with the defence (`df`). After 20 s of one defence, a named FALLBACK `.aoedamage` ends it. End judges no fight, so the fallback comes after every ambush window.

**Muglash.** Sea Witch 32770 (wander 12) stands 33.8 yd from point 14. The (3540, 1075) clear's radius goes from 25 to 36.

### F6 (major, av-foulweald Loot). Loot had no premise
Loot is not expect-failed on rows, where Murgut comes too. If Murgut did not die in Murgut (a failed fight), there is no basket, and Loot read red. Fix: the read `av murgut=dead` (the count by name since Murgut's `deaths_arm`) is Loot's premise.

### F7 (major, av-torek Gate). The gate fight could end at once
The death count was armed at Path's start. The Sentinels and Warriors Orko and Torek kill on the way through the outpost counted towards the gate's 3. So `trtft` could return true on its first tick, and k (8280's base) was a death from minutes before. Fix: the count is armed again when Duriel is selected (g). A static killed in the gate fight still counts. That is recorded in the header and kept as a lab point.

---

## 2. The builder's points

| point | ruling |
|---|---|
| Feero's away spot (3070.65, 82.17), not the SHEET's (3060, 90) | **Accepted.** The spot is one standable floor, 150 yd from Feero's spawn, off his path (he runs east, One goes south-west), and has no creature within 45 yd. The two legs are clear (the nearest hostiles to the path, two Ghostpaw Runners, are 42-46 yd off). |
| Ruul's south clears (3331, -673) and (3370.3, -669.4) | **Accepted.** They are 27.4 and 34.3 yd from Ruul and the cage in 3D, beyond radii 25 and 30, and they cover points 2-5. The rest of the village and the late legs: F5. |
| Windows that open at the step's start | **Accepted** where nothing earlier in the step can match: the ambush `seen` and `attack start` windows (with F4 nothing static is left), Vorsha's `seen 12940`, Murgut's `seen 12918`, Muglash's `seen 12717` in Back, the `gone` reads. Torek's `seen 12896/12897`: with F4. |
| Monster-text forbids on the Lua record | **Accepted.** They are the record's lower bound (`trtnosay`), read in a window of their own step and not chat forbids. The one chat forbid (av-feero-lost Away's `[COMPLETE]`) and the GO forbid of av-foulweald End have a `.gps` reply inside their windows. |
| Torek's `seen 12896` / `seen 12897` | **Fixed** (F4): the outpost's 14 statics are barred by their wire guids. That the low part is the DB guid is a lab point. |
| Step-suffixed marks; trash "clear" / "n/a" | **Accepted.** |
| expect_fail on i3 / w1 only | **Accepted.** It matches SHEET 5: the six escorts' Accept (R1) and av-foulweald Use, Banner, Murgut and End (R2). No C++ world is named. Every later escort step takes the `moved` premise. av-foulweald Loot: F6. |
| Escort rules | **Accepted after F1 and F5**: <ul><li>The lead defends through `trtkm(n, true)`.</li><li>The FALLBACK `.aoedamage` comes 20-40 s into a fight, after the attack windows.</li><li>Death is read as `UnitHealth <= 0`.</li><li>`AssistUnit('target')` takes a token.</li><li>A corpse is re-picked by name, or else the nearest enemy, every tick.</li></ul> |
| Every swing in reach | **Fixed** (F1). |
| No `rows:` depends | **Accepted** until the rows update lands. |

---

## 3. Checked and sound

- **SHEET coverage.** The rows SHEET 5 assigns are each judged in their windows: W2 (all seven); FE1-FE8, FE10-FE13; MU1-MU4, MU6-MU14; RU1, RU4-RU7; TO1-TO3, TO5-TO7; FW1, FW2, FW4, FW5, FW7-FW11. The recorded-only rows match SHEET 5.1: FE9, FE14, MU15, RU2, RU3, TO4, TO8, TO9 and FW13.
- **Windows, by hand.**
  - Every `after` and `before` mark of a check is set inside its own step.
  - Every lua read closes its window after its own wait (`lread`: tag..tag e).
  - The Accept move windows hold against the paths and waits: Feero acc + 1..6, Muglash acc + 1..6, Ruul acc + 3..10, Torek acc + 5..12.
  - FE4 (acc + 45..90) and FE6 (k1 + 20..75) cover the runs; MU6-MU11 cover the waves' timers.
  - The vorsha-lost Wait / Fail / Back chain and the feero-lost Away / Back chain hold.
  - A bare `until` expression (`trtSay['-1780222'] ~= nil or ...`) is valid (`truth_probe`).
  - `e0` in Banner is a harmless no-op.
- **Fights.** Every fight holds `{ melee = true }` before its loop, and `.god on` stays from the Setup. The follow's defence is not a fight step.
- **Reads.** Quest state is read by `.quest status` beside the quest log. The gossip lists are read two values a quest. Benilla's texts, speakers, frames and the GO reply forms are named unverified.
- **Aggro, by spawn (3D).**
  - Feero: the path and both away legs are clear.
  - Muglash: clear after the clears (F5); the brazier spot and Karang are clear.
  - Torek: only the outpost's defenders, which are the content.
  - The mound: only Oakpaw (29.3 yd) and a Foulweald Warrior (39.6 yd) within 50 yd, both cleared; the other Foulweald Warriors are 55-62 yd off.
  - Ruul: F5.
- **Lead faction and Setup.** Every card has a lead faction line matching its content: 976 is Alliance; 6641, 6482, 6544 and 6621 are Horde. Each Setup is god mode, the clears the path needs, one hop, the premises and the W2 read. The accepts, the follow, the fights, the clicks, the item use and the loot are a player's.

---

## 4. Left open for the first runs

1. **The swing gate in benilla** (F1): there should be no "swing refused" line in a fight step, and PLAYER_ENTER_COMBAT / PLAYER_LEAVE_COMBAT should keep `trtSwing` true.
2. **The static guids** (F4): the wire guid's low part should equal the `creature` guid. If not, `without` bars nothing and a static can pass a `seen` again (a possible false green, never a false red).
3. **Ruul's End** (F5): whether a late-leg clear is back before Ruul, how often the End fallback fires, and 8265 inside k2 + 100..160.
4. **Feero's 1374** (F2): narrow k2 + 45..160 from the first C++ run.
5. **Torek's gate count** (F7): whether a static joins the gate fight and moves k before 8280.
6. **The clears' reach**: radii 35 and 36 should kill only the hostiles, and nothing friendly.
7. SHEET 7 items 4-8: the banner's place and cooldown; the texts and speakers as the lead hears them (emote 8398); the `.gobject info` state and flags of the brazier; the `.gobject near` reply form; the cast lines; `.npc aiinfo`'s class strings.

---

## 5. Running split

Unchanged from SHEET 5. On each world (one C++, one rows):
- av-feero-lost, then av-feero;
- av-vorsha-lost, then av-vorsha (not while av-foulweald accepts at Karang);
- av-ruul;
- av-torek;
- av-foulweald.

The groups are far apart and share nothing but the lead. Each escort's respawn (10 s to 300 s) is in its card's RERUN line, and avoid 02:00-03:00.
