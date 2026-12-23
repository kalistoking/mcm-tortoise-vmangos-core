# Grim Reaches card review (tc/gr-cards, uncommitted), 2026-11-09

Scope: the two cards built by `test-cases/Grim-Reaches/gr_cards.py`, gr-thromrar-bomb and gr-thromrar-reset, and the edited
`test-cases/_general/_world/z6` and `z6c` (Krok 5 out). They were checked against SHEET.md sections 5, 7 and 8 and
`agent-wiki/gaps-checklist.md`, with `Windhorn-Canyon/REVIEW-cards.md` and `wh_cards.py` as the precedents. The sources are:
- the module: `modules/mod-zone-grim-reaches/src/grim_reaches.cpp` (32 lines; the 54 of the brief count the loader too), the same on
  fork/1181dev
- the rows: `git show fork/1181dev:sql/database_updates/world/20261020190500_world.sql` (r190)
- the world updates w0505, w0507, w0614, w0711 and `sql/base/tw_world_spell_template.sql` (spl), all in this worktree
- the core on fork/1181dev: `Commands.cpp`, `Player.cpp`, `Creature.cpp`, `CreatureEventAI.cpp`
- trt's `crates/trt/src/testrun/wire.rs` and `judge.rs`

This was a review only: no DB access, no lab run, nothing in the worktree edited except this file. The approved decisions are taken
as given: the world proof is the run's world plus the lab’s startup-line read; the zone's base EventAI and its 36 spell lists are not
carded; z6/z6c retire only after both gr cards are green on both modes.

Tool checks (dist `trt-0.2.0-65764215-beb71828b2`):
- `gr_cards.py --check`: up to date, 2 cards. All five touched files are LF (0 CR).
- `lint-cards test-cases/Grim-Reaches`: 2 cards, 2 clean, 0 errors.
- `lint-cards test-cases/_general/_world`: 6 cards, 15 errors, 25 warnings. z6 and z6c each have the same two errors:
  - preconditions (no `[preconditions]` table)
  - trash (no `trash` value)

  They have no other errors. Their 25 warnings are all premise-flag warnings on Kroks 1-4. The other errors belong to b50
  (god-off) and b92 (window-anchor).
- The z6/z6c errors were already there before the edit. I wrote `git show HEAD:` copies of both files to a scratch folder outside
  the repo and linted them. Result: 2 cards, 4 errors, all preconditions and trash. So the edit adds no error, and removes the 10
  premise-flag warnings that Krok 5 had.
- `play --dry` resolves all four cards ("the card resolves and is self-contained"). Steps: gr-thromrar-bomb 5, gr-thromrar-reset 6,
  z6 5, z6c 5.

Cite check: these cites were opened and match the quoted text:
- the module: `gr:9-11`, `gr:14-22`, `gr:20`, `gr:27`
- the rows: `r190:53`, `:67`, `:69`, `:81`, `:129`
- the world: `w0614:1956` (2592070 at -5705.26 -4733.07 198.032, 300 s), `w0614:5467-5481` (auras 52712, script name), `w0711:477`
  (6217 0/1 29/31, 2767 1/2 23/24, 20741 5/6 17/18, castFlags 0 each), `w0507:564` (41809, SrcItem 41909, 62725 x1),
  `w0505:17211` (41909, max_count 0, stackable 1, spell 52713, charges 0)
- TH11: no `creature_ai_events` row for 62725. The only other `-w 62725` rows in `sql/` are loot.

The defects below are about which wire line an act writes and when Thromrar's fight starts. None of them is a wrong cite.

| card | verdict |
|---|---|
| gr-thromrar-bomb | **NO-GO as built** (TH10 6217 / 2767 cannot pass: his fight starts seconds before `a`). GO once C1 and C2 are in |
| gr-thromrar-reset | **NO-GO as built** (TH9 `seen 62725 hp` is never written after a `.respawn`). GO once C1 is in |
| z6 / z6c edit | **GO with a timing condition**: see section 3 |

---

## 1. gr-thromrar-bomb (W2, TH1-TH4, TH10, TH11, Q1, Q2): NO-GO as built

**C1 (required). The Shielded step: TH10's three windows hang on `a`, but his fight starts before `a`.**

What happens:
- `.go creature 2592070` lands One on the creature's live position. `HandleGoCreatureCommand` takes `creature->GetPosition` when the
  creature is loaded (`Commands.cpp:9280-9288` on fork/1181dev). The same-level premise accepts that (d <= 15).
- His aggro radius against a level 60 is 5 yd: detection 18, minus the level difference 16, floored at 5
  (`Creature.cpp:2070-2116`). One stands inside it.
- So Thromrar pulls One as soon as One is attackable and visible (`.gm off` / `.gm visible on`).
- Before the swing that sets `a`, the step still has about 3 to 4.5 s of actions to play: wait 1, the pick, wait 0.5, face, the hold,
  wait 1.5, face, swing.
- His spell list counts only in combat (`CreatureEventAI.cpp:1700-1703`: `UpdateSpellsList` under `if (Combat && !hold)`).
- So 6217 (0-1 s) and 2767 (1-2 s) are cast before `a`. Their expects (`a..m25`, `a..m35`) are red on both worlds.
- This is the measured precedent of r201 bs-halycon: "the walk-in aggro at `.gm off` came 3 s before the old stamp" (the comment on
  `Stratholme/Anastari/st-anastari/card.toml:229`).
- The card already arms `trtCS` (PLAYER_REGEN_DISABLED) at `p`, but never reads it.

The change:
- Say `.gm visible on` **before** `.gm off`. A GM is not attacked, so the pull comes at `.gm off`.
- Right after `.gm off`, add `{ until = "return trtCS ~= nil", every = 0.1, max = 100, mark = "c" }`. An `until`'s `mark` is
  anchored (`docs/card-lint.md:50-56`).
- Add a Lua record `gr cs lag=<GetTime() - trtCS>` with a premise `lag < 0.5`.
- Hang TH10 on `c`:
  - `start 6217 by 62725`: `after = "c", within = 2.5`
  - `start 2767 by 62725`: `after = "c", within = 3.5`
  - `start 20741 by 62725`: `after = "c", within = 7.5`
  - Add `forbid "start 20741 by 62725"`, `after = "c", within = 4.5`.

All four windows stay inside the step, because `c <= a` and the step runs to past a+10.

On the brief's question (`a`'s wider 20741 window):
- It cannot count a second cast, because the repeat is 17-18 s and `by 62725` names him only.
- It does count an early (wrong) one: any 20741 at combat start +0..4.5 passes. That is the edge the SHEET's a+4.5 kept.
- With the fight starting before `a`, the SHEET's a+4.5 edge would itself have been wrong.
- The forbid on `c..c+4.5` puts the edge back. A correct cast lands at c+4.75 or later (5 s minus the 0.25 s lag), so the forbid
  does not catch it.

**C2 (required). The Shielded and Open steps: TH3 and the Open read depend on One's weapon.**

The numbers now:
- TH3 needs `pct >= 97`, and Open needs a drop of at least 3 points. 3 points is 534 hp of 17802 (`w0510:1828`).
- With an ordinary weapon, One's ~3-4 swings in 8 s may deal less than 534 hp.
- In that case TH3 cannot fall (it passes with no shield), and Open is red with the shield gone. This is gaps checklist question 1.
- UnitHealthMax returns real values in benilla (the a30 K2 practice), so `trtpct` is real-valued.

The change:
- TH3: `p >= 99.5`.
- Open: `trtO - p >= 0.5`.
- Why these hold: at -99 % (`spl:27169`), 8 s of shielded melee costs < 0.1 point even at 1000 hp per hit. With the shield off,
  any level 60 who deals 89 hp in 8 s crosses 0.5.
- They stay first-run numbers (SHEET 7.3). Record both drops in the run notes.

**C3 (recommended). The Bomb step has no TH11 forbid.**

The SHEET reads TH11 over a..d+3, so the ~9 s of the fight in the Bomb step are not covered. Add the same forbid
(`"Thromrar Darkflame says:"`, any `"... yells:"`) with `after = "s2", before = "la1e"`. The `uras` expect gives that window an
observed tail, the same way the `.gps` reply does in the other steps.

**C4 (recommended, for reruns). The Setup's quest.**

Say `.quest remove 41809` before `.quest add 41809` (`Commands.cpp:4158-4188`: it removes the quest and resets its status).
- Why: on a rerun the log still holds 1/1 from the last kill. The q0 premise then fails, and Q2 is `nelze posoudit` forever.
- No duplicate bomb: `.quest add` gives the SrcItem only when the bag has none (`Player.cpp:15748-15758`, has_count >= 1). So Q1's
  `bag=1` holds after the `.additem`.

Checked and sound:
- **Kill premise.** `hp- 62725 0/` is the right death read:
  - a near unit's killing blow writes `hp- <entry> 0/<max>`, even when the unit is destroyed in the same frame (`wire.rs:248-257`,
    and the B177 regression test at `wire.rs:1113-1140`)
  - `wire.rs` has no `death` line
  - ServerTrace's Died covers dungeon maps only (SHEET, `ServerTrace.cpp:160`)
  - `.damage` takes `DealDamage` directly and skips the -99 % (`Commands.cpp:3037-3042`, "skips DealDamageMods")
- **Triggered spells.** `w0711:477` castFlags 0, so the three list spells are not triggered and write `start`. The bomb is a player's
  use, read as `spell 52713 by player hit on 62725` (the SpellGo).
- **Setup.** `.go creature 2592070` plus the same-level premise is the shortest legal Setup and acceptable under checklist question
  11 (one teleport, |dz| < 3, <= 15 yd). The premise is read against the spawn. A live spot displaced on a rerun stays within 15 yd.
- **Corpses.** TargetByName's corpse case is handled: a dead premise, then `.respawn`, then a fresh pick.
- **Melee.** It is held and released inside Shielded and inside Open.
- **TH11 forbids.** They end at a `.gps` reply (`q1`, `q3`, `q4`).
- **Mins.** No `min = 0` without a `max`.
- **Card Lua.** It does not move One.

Notes:
- The `rows=` record line says "the rows answer CreatureEventAI". On this module both worlds answer CreatureEventAI (SHEET 1.3).
  Reword the comment or drop the line, so that nobody reads it as a world proof.
- The throw is still point-blank. If it gives "Target too close" or "Out of range", the hit premise turns the step into nelze, not
  red (SHEET 7.1).
- Optional: add `{ face = "target" }` right before each `trtbomb()`.

## 2. gr-thromrar-reset (W2, TH1, TH2, TH4, TH8, TH9, Q1): NO-GO as built

**C1 (required). The Respawn step: `{ expect = "seen 62725 hp", after = "r", before = "r5" }` can never pass.**

What happens:
- `.respawn` destroys the corpse and creates him again a tick later under the same guid.
- The tap keeps reading the fading corpse until the fresh store takes the guid. So the guid never leaves the tap: there is no `gone`
  and no new `seen` line.
- What it writes is one `hp+ 62725 17802/17802 (+17802)`. This is exactly the B177 test
  `a_respawn_beside_its_fading_corpse_is_one_hp_plus_not_a_death_each_frame` (`wire.rs:1065-1108`, Mol'dar's `.respawn` in
  i1-20261013-061423).
- The shield comes in the fresh create block (`Creature.cpp:2225` SetDeathState ALIVE -> LoadCreatureAddon(true)). The corpse had
  none, because death strips it. So the diff also writes `aura+ 62725 52712` (`wire.rs:261-277`).

The change:
- Replace the clause with `expect "hp+ 62725 17802/17802"`, `after = "r", before = "r5"` (TH9: he stands again).
- Add `expect "aura+ 62725 52712"`, same window (TH9, the wire read beside the `.list auras` one).

Checked and sound:
- **Respawn kill.** The Respawn step's `.gm on` makes him evade first. The shield is back before the kill, but `.damage` skips the -99 %
  (see section 1), and the `hp- 62725 0/` premise guards the kill.
- **TH8.** It reads `aura+` from e to e+20, with a 12 yd `step_back` (a trt walk, not card Lua). Whether a stationary evade still runs
  the home movement is lab point 4. If it does not, `aura+` still lands inside the window.
- **Home step.** Its `.gps` loop on Thromrar is a premise, as it should be.
- **Again step.** One is 12+ yd away, outside the 5 yd aggro radius, so the bomb alone pulls him.
- **The rest.** Windows, melee toggles, premises and cites are as in section 1. Reset has no TH10, so C1 of section 1 does not apply
  here.

## 3. z6 / z6c and the trt flats

- The fork edit is correct as text:
  - Kroks 1-4 are untouched.
  - Krok 5, `41909` and `mod-zone-grim-reaches` are gone from the header, `covers`, `depends` and the i1 `--modules-off` line.
  - lint and play --dry are as before.
- But both files say "GENERATED by scripts/hook_rows_cards.py", and `depends` names `trt:Claude outputs/karty/test/z6.toml` and the
  script.
  - trt main's generator still has Krok 5 (`hook_rows_cards.py:596-620`, header `:629`, `:635`, modules-off `:653`).
  - Both flats `Claude outputs/karty/test/z6.toml` and `z6c.toml` still have Krok 5 (`:160-185`).
  - The next regeneration brings Krok 5 back, and the board still reads the flats.
- **Do:**
  1. Edit the generator: drop the Krok 5 block, the two header sentences and `mod-zone-grim-reaches` from the modules-off list.
  2. Regenerate the flats.
  3. Diff each flat against the fork z6/z6c. They should differ only by the `card_meta.py` lines.
  4. Land it as one trt commit together with the fork edit.
- **When:** DECISIONS candidate 3's default is to take Krok 5 out once gr-thromrar-bomb is green on i2 and i3. So keep the fork edit
  on tc/gr-cards, unmerged, until then, and land it with the generator and flat change. Do not leave the flats as they are until the
  whole pair retires.
- **Until then, never schedule flat z6c on i2 in the same window as a gr card.** Its Krok 5 bombs the same guid 2592070 (SHEET 7.7):
  it would take the shield off and fail the TH2 premise of a gr card running beside it.

## 4. Running split

Yes, each card can run on i2 and i3 in parallel. Map 0 is per world, so the two runs share no unit.
- Within one world, the two gr cards share guid 2592070. Run them one after the other, in either order:
  - bomb's corpse is respawned by reset's Setup
  - reset leaves him alive and shielded
- Do not run them beside z6c on i2 (section 3).
- A green pair is one i2 run and one i3 run (SHEET 7.8). Before the first i3 run, the world needs the lab’s W1 line and open checks 3-4
  (r190 applied, world restarted).
- Avoid 02:00-03:00 server time. Event 152 (Southshore Assassins) writes map-0 START_WAYPOINTS nullptr errors, and the step
  `forbid_err` clauses would read them.
