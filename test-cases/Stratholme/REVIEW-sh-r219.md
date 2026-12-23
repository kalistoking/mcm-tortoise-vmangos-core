# Review: sh-r219 Stratholme round-1 card fixes (d0b6bd554)

Reviewer: Claude (Opus), independent of the author. Date: 2026-11-07.
Commit under review: `d0b6bd554` on `tc/sh1-sheet` (parent `d14e627a0`): `st_cards.py` and 17
regenerated `st-*` cards. Author's note: `Claude outputs/sh-r219-20261107.md` (trt repo).

Read against: runs `i1-20261107-204612`, `i2-20261107-204612`, `i3-20261107-204610`,
`w1-20261107-204547` (and the round-2 queue `i1/i2/i3-20261107-2128xx`, `w1-20261107-212810`),
`<wow>/scratch/r219-reds.txt`, fork/1181dev (core + `mod-stratholme`), trt `judge.rs`,
`mechanics.rs`, `card.rs`, and `SHEET.md`.

## Verdict: GO with conditions

The seven causes C1-C7 are real and the generator fixes address the causes, not the symptoms. One
clause (SC1) had been widened without a C++ cite. I narrowed it again in this review. One more
cause (C8, multi-entry spawns) was missing from the note, and I fixed it in the generator. The
BA4 rows defect holds, and the proposed FIELD_SET fix is correct.

## Tool checks

- Before my edits, `python st_cards.py --check` printed "up to date: 18 cards", and a fresh
  regeneration left no diff. The committed cards match the generator byte for byte.
- `trt.com lint-cards`: no finding on any of the 18 `st-*` cards, both before and after my edits.
  (The old `a22*` cards in the same tree still carry their known findings, which are not in scope.)
- `trt.com play <card> --dry`: all 18 cards exit 0 with no `refused:` line, before and after.
- After my edits, `--check` again reports "up to date: 18 cards".

## Findings by cause

- **C1 (stand-back, Two at 30-45 yd).** Verified on Balnazzar (the ATT_STAND point, 35 yd) and on
  Anastari (spawn 53250, 34 yd, which sits inside the clear). The generator change also touches
  `st-atiesh` and `st-crates`. That is harmless, but the commit message does not list them.
- **C2 (DISABLED and event spawns out of the read-back).** `spawn_flags & 2` is
  SPAWN_FLAG_DISABLED (`Object.h:209`). `Creature.cpp:1883` loads such a spawn only when it is
  forced.
  - On map 329, NOT_THERE holds 19 spawns: 52124-52135, 52147, 52150, 52226 and 52230
    (10390/10391), plus 1068113, 1068114, 2354 and 91695.
  - The command-91 loaders are group 54054 → 52124, 54147 → 52130, and 54231 (+54223/54224) →
    52135. No clear kills a whole loader group, so none of these undead loads during a card.
    Leaving them out is correct.
- **C3 (stand distances).** Verified, as listed under C1.
- **C4 (own guid in `no_trash`).** The wire line is
  `attack start by 10418 on player [0xf1300028b200d336 -> 0x1c]`. The guid is built from the
  spawn's `id` and its db guid, as `guid_of` builds it. `without` drops by caster and time, so
  only the pulled unit's own line is excused.
- **C5 (marks owned by another step).** This matches `owner_span` (`judge.rs:1891-1905`). A window
  is clipped at the end of the step that sets its `after` mark. The new `own_marks` generator
  error therefore stops a silent cannot-judge. It fires only when a check's after/before mark is
  set in a different step, and none of the 18 cards trip it.
- **C6 (pulled entry inside a clear).** The second new generator error (a pulled entry inside a
  clear with no `own` and no `drop`) is correct. Without it, the clear's no-trash forbid would read
  the pull itself as trash. It fires only for that case, and none of the 18 cards trip it.
- **C7 (crystal acolytes, 2D).** Confirmed. `mobs_cristal_zuggurat` (`stratholme.cpp`) calls
  `GetCreatureListWithEntryInGrid(10399, 50)`, which uses `IsWithinDist(..., false)`, a 2D
  distance. There are 5/5/5 acolytes per crystal, all within 9 yd in 2D, so the margin is wide.
- **Willey.**
  - The evade at 21:20:57.838 drops the riflemen to hp 0, and they are gone by 21:21:12.633, about
    15 s later. That matches `EnterEvadeMode`'s ForcedDespawn (200 yd). The new read at about e+18
    is correct, but it differs from SHEET WI3 (`e+5`).
  - A pull at 15 yd with `m_bInMelee = true`: the 8-27 yd LOS range mode means he stands and
    shoots, and he chases a player who backs off. This is consistent with the C++.
  - WI10 now reads a rifleman's death. The cannonball 160018 is INVISIBLE (flags_extra 128).
    It lands at 3534.661 -2966.512, and the riflemen may not stand there. The clause asserts more
    than before, not less, but it is a guess until 231 sees it once.
- **SC4 (`after a` → `after p`).** This is a real fix: the anchor was being searched only after the
  attack start.
- **SC1 (widened, fixed here).** The commit changed the aggro yell from `a..a+3` to `p..p+60`.
  - The run cause is genuine. In i1, the hall's Dathrohan 10812 attacked One at 21:00:04.385,
    right after `.gm off`, and the `a` mark followed him.
  - But a 60 s window would also pass a yell that comes late or comes off the aggro, and there is
    no C++ cite for that. `sca:84-86` is the Aggro yell.
  - Both runs show the yell and `attack start by 2000092` within 3 ms of each other:
    - i1: 21:00:54.499 / .502;
    - w1: 21:06:38.392 / .392.
  - I added two clauses:
    - a forbid on the yell later than 4 s after his attack start (anchored, `after p`,
      `before pe`). The chat log has lines in that window (the `.modify hp` reheal and the death
      say), so it does not fall into cannot-judge on a silent window.
    - a premise forbid `attack start by 10812` in the fight, so the 10812 cause shows as cannot
      judge instead of a red.
- **Balnazzar Setup text.** The text said "and the five skeletons cleared". The five DISABLED
  skeletons are not there, and the clear holds only the Crimson Gallant 54219 at their spot. I
  corrected the text. An assert keeps it true: the non-DISABLED `_skel` must be exactly `[54219]`.
- **C8 (new, not in the note): multi-entry spawns.**
  - st-nerubenkan rows *did* run, in `i3-20261107-212832` (21:29-21:36). Pull and Death were
    green, but the Setup could not be judged on `hp- 10408 0/` (0x).
  - Spawn 53801 is `id 10408 / id2 10409`, and it came as a Rockwing Screecher 10409. All six
    gargoyle spawns (53793-53803) are multi-entry, and 53801 is the only one inside a clear.
  - `_spawns` now reads `id2-id4` into `ALT`, and `hops` and `_names` carry the alternates.
    `trash_clear` reads them back as `any = ["hp- 10409 0/"]` and adds 10409 to the no-trash set.
    The Bannok suffix is now gated on `9259 in es` (my first cut leaked it onto the gargoyles).
  - Only st-nerubenkan changes. No other st-* clear holds a multi-entry spawn.
- **Play like a player.** GM is used only for player setup (`.gm on` for the summon, heals, hops
  to the stand before the door) and for reads. No `.go` goes past a door, and the BR2 use
  FALLBACK is marked.
- **Timmy TI2 (concern).** `engage_here` walks One in to 11.1 yd (`reach()`). The guardsman's
  Shield Charge 15749 is retried each tick from 1 s until it casts (it needs range, at least
  8 yd). The aggro radius for level 57-58 against 60 is about 17-18 yd, so a pull from "about
  18 yd" is borderline: One may already be inside 8 yd when the charge is tried.

## BA4 rows defect: holds

- `stratholme_as_rows.sql` on fork/1181dev has two rows for this:
  - the death event, rows:359: `(1043503, 10435, 0, 6, ..., 1043503, ...)`;
  - its script, rows:513: `(1043503, 0, 0, 23, 3637, 1, ...)`.
- MORPH (23) refuses a dead source: `if (!pSource->IsAlive()) return ShouldAbortScript`, at
  `ScriptCommands.cpp` ~1681 on fork/1181dev. The note cites 1341, which is the old local tree.
- `Unit::Kill` sets JUST_DIED (`Unit.cpp:1334`) before `AI()->JustDied` (`:1429`).
  `CreatureEventAI::JustDied` (1209-1230) runs EVENT_T_DEATH, so the morph always meets a dead
  unit.
- The runs show this:
  - i3: `DisplayID: 10433 (Native: 10433)` at 20:58:25.567 (rows);
  - i2: 3637 at 21:15:16.102 (C++ `JustDied` `SetDisplayId(MODEL_HUMAN)`, `bar:63-66`).
- The fix, FIELD_SET (2) with datalong 131 (UNIT_FIELD_DISPLAYID, which ScriptMgr passes through
  unchanged), datalong2 3637 and **datalong3 0**, has no alive check (fork line 174) and is
  correct.
  - Respawn parity holds: event 1043502 (SPAWNED) morphs back to 10433 while he is alive.
  - Missing UpdateModelData does not matter on a corpse.
  - 1043503 is the only type-6 rows script on the map with an alive-gated command.

## Conditions

1. **SHEET.md** gets the method changes this round introduced:
   - SC1: GM-on summon, pull at p, aggro yell within 4 s of the attack start.
   - WI3: riflemen gone at e+18, not e+5.
   - WI7/WI8: pulled at 15 yd.
   - WI10: a rifleman's death, and 160018 is invisible.
   - TI2: range.
   - CZ6/CZ7: the cursor.
   - RT1/RT6: as a player.
   - BR2: use FALLBACK.
   - The crates premise.
   - BA2: the Wake/Anger split.
   - CR1: 2D.
   - BA4: the cite becomes `rows:359` / `rows:513`, not `rows:353`.
2. **BA4 package:** cite the fork/1181dev lines (Morph ~1681, FieldSet 174, JustDied 1209-1230,
   Unit.cpp 1334/1429), not the old tree's 1341. Keep FIELD_SET's datalong3 = 0. The package
   goes through wip_updates with an Opus GO review. Fix the card's quote `rows:353` as well.
3. **TI2** is a guess until it is seen. Pull with `engage_at_range` from about 20 yd, or record
   One's distance at `a`, so that a missed charge can be told apart from a pull made too close.
4. **Note corrections:**
   - st-nerubenkan rows ran (i3-20261107-212832). Its Setup cannot-judge is C8, fixed here.
   - st-baron-clock never ran in round 1: it was queued on i2/w1-2128xx, but no run folder
     exists. Round 2 is its first run on both modes, and its only rows round.
5. **WI3 (e+18) and WI10 (rifleman death)** go to 231 marked as guesses to confirm in one run.
6. **Lab needs through the maintainer/lab:** the crates pool overlay (pool 32941, 399000 chance 100,
   a t1/lab write with its restore), and a grouped login for Two.
7. **Informational:** the commit message's C1 list leaves out st-atiesh and st-crates.

## Changes made in this review

- `st_cards.py`:
  - SC1: an anchored late-yell forbid and the 10812 premise.
  - Balnazzar: the Setup text, held by an assert.
  - C8: multi-entry spawns (`ALT`, the `_spawns` regex, `hops`, `_names`, `trash_groups`,
    `trash_clear`).
- Regenerated: `Balnazzar/st-attunement`, `Balnazzar/st-balnazzar`, `_dungeon/st-nerubenkan`.
