# Review: the round-3 card fixes (054f469d5..e7c50ff77)

Verdict: **GO after e7c50ff77.** The builder's commits bb269b2fd (the fixes) and 343b0dcb3 (the release line) answer the three card
causes in the round-3 diagnosis. Two of the fixes had faults that would have given nelze runs, and one had a window too short for the
C++'s own order. All three are fixed in e7c50ff77, the review's commit. No check is weakened. Only lk-moroes, lk-leaper and
lk-trash-grellkin changed; the other 18 lk- cards differ only by the release line.

## Findings

1. **lk-moroes M7 / M8: GO (as built).**
   - M7 (`lk_cards.py:1215-1217`) reads `spell 57098 by 61225 hit on ` at +6..+14.5 s from the attack start. M8 (`lk_cards.py:1218-1219`)
     reads `aura+ player 57098` (or `player-`) within 1 s of that hit.
   - Why the Concussion is the reliable sign: `TryCastShuffleKick` (`boss_moroes.cpp:219-234`) resets the timer on
     `DoCastSpellIfCan(...) == CAST_OK`, and `CreatureAI::DoCastSpellIfCan` answers CAST_OK whatever `CastSpell` returns
     (`CreatureAI.cpp:168`). A kick at a target behind him is refused by `Spell::CheckRange` (`Spell.cpp:7095-7122`, UNIT_NOT_INFRONT
     for rangeIndex 2 only) and sends no start, but the triggered Concussion still follows on CAST_OK.
   - No weakening: if the kick's turn never comes, no Concussion comes, so M7 goes red. The kick's own start on One is judged in
     lk-moroes-half M14 (`lk_cards.py:1254`, `starts(57097, MOR_E)`, 3 to 6 in q..q+45). That card is unchanged, and One is alone there,
     so every pick is One, he is faced, and every kick sends its start.
   - Nit, not a must-fix: M7 reads `hit on`. A resisted or missed Concussion would be a red where the module did its part. It is rare
     on a bot. If it shows, read `spell 57098 by 61225 ` (any result).
2. **lk-leaper Ranged: GO after e7c50ff77.**
   - `LEAP_OUT = (-10888.8, -1717.9)` (`lk_cards.py:1487`) is 20 yd along the spawn facing 2.85. Its floor comes from
     `FLOOR.z(532, ...)` (`lk_cards.py:1488`), the same check as the card's other points. `lk_floor.tsv` has the two rows at z 90.47 /
     90.72, floor 90.4699, within 2 yd of the spawn z.
   - **Fixed:** the premise read `walked 20.0 yd, reached`. The runner prints `walk {asked:.1} yd -> walked {walked:.1} yd, reached X ..`
     (trt `session.rs:2340-2350`). The asked distance runs from where One stands when the walk starts, and the point lies about
     20.05 yd from the spawn, so `20.1` or `19.9` would have been a nelze. It now reads `yd, reached X` (`lk_cards.py:1513`), the form
     other cards use. A blocked walk prints `blocked at X` and still gives nelze.
3. **lk-trash-grellkin Shield T8: GO after e7c50ff77.**
   - The second Channeler (spawn 2574369): One clicks him, and the GM kill is said only if the target's name is the Channeler's. The
     premise `k2 Grellkin Channeler` (`lk_cards.py:1382`) and the forbid on his Heal and Grellfire starts from `kd` to `se`
     (`lk_cards.py:1384-1386`, pinned to his guid) both give nelze on a missed kill, never a green.
   - The selection: a card click selects on the server, and on a hostile unit it also attacks (benilla 4fe2e2d05,
     `crates/benilla-app/src/target/host_click.rs`). `.modify hp` (`HandleModifyHPCommand`) and `.damage` both read `GetSelectedUnit`.
     The hp premise is pinned to the Channeler's guid (`lk_cards.py:1391`), so a wrong selection gives nelze.
   - The reply texts match the core: mangos_string 118 `You changed HP of %s to %i/%i.` and 120 `You changed MANA of %s to %i/%i.`,
     with the literal `<creature>` for a non-player (`Commands.cpp:7508`, `:7550`). `.modify hp` sets the maximum, then the health.
   - **Fixed, the swing:** the click on the measured Channeler starts Pali's swing, and `stop_melee()` was in the step. But `finish()`
     (`lk_cards.py:238-254`) drops `melee = false` and the swing settle from a step with no `melee = true`, so the swing ran on through
     the Grellfire wait (up to 45 s). Round 3 had him 0.8 yd from One (w2-20261130-042208), so the swings land. That cut his health,
     could bring a self-heal into the wait, and broke the next point. Now a `melee = true` follows the click (`lk_cards.py:1371`), so
     the step's end stops the swing (trt `session.rs:962`, the Attack toggle sent only while One swings).
   - **Fixed, the hp line:** `.modify hp` and `.damage` said in one Lua chunk land in one server tick. They make one `hp-` line whose
     delta runs from the last look (trt `wire.rs:255-265`). Unless he was at 20908 before `sp`, the line is not `(-18000)` and the
     premise fails (nelze nearly every run). He is now set to 20908/20908 before `mm` (`lk_cards.py:1375`), so the crossing reads
     `2908/20908 (-18000)`.
   - **Fixed, the claim's window:** the Channeler's `UpdateAI` (`instance_lower_karazhan_halls.cpp:971-1024`) tries heal, then
     Grellfire, then shield. At 13.9 % his self-heal comes first if its timer is due (2.55 s). If his Grellfire timer (8-14 s from its
     start, so due 1.95-7.95 s after its hit) is due when the heal ends, the Grellfire (6.05 s) comes before the shield, at about
     sp+8.6 s. The rows' timers are up to 0.5 s later. The 4.5 s window would have been a false red in about 15 % of runs per mode. The
     claim now reads within 10 s and the step waits 10 s (`lk_cards.py:1381`, `:1395`). A refused shield does not set `shielded`
     (`:1016-1020`, only CAST_OK does), so the comment is now right.

## Checks (on e7c50ff77)

- `lk_cards.py --check`: up to date, 21 cards.
- `dist\trt-0.2.1-b0e07d24e-b4fe2e2d05\trt.exe play <card> --dry` from the trt repo: rc 0 on all 21 lk- cards.
- `trt lint-cards test-cases/Lower-Karazhan-Halls`: the 21 lk- cards are clean. The 10 errors and 4 warnings are the old a14* cards,
  as before.
- 0 CR and 0 TAB in lk_cards.py and the card.toml files. lk_floor.tsv is tab-separated by design.

## For the lab

- **lk-trash-grellkin:**
  - In the Shield step, `to 20908/20908` comes before `mm`, the hp line `2908/20908 (-18000)` comes at `sp`, and there is no `hp-` of
    the Channeler between `mm` and `sp`.
  - A spell-form `.damage` can crit (one `(-1500)` on a 1000 hit in round 3). An 18000 crit kills him, and the premise gives nelze.
  - If Pali carries Retribution Aura, the Channeler's own melee cuts him in the wait, and the premise gives nelze. Read his `hp-` lines
    in the wait.
- **lk-leaper:** the trt.log line `walked .. yd, reached X`.
- **lk-moroes on w2:** M7's Concussion with Two behind. A red without any `spell 57098 by 61225` line is the module's.
- **lk-moroes-half:** the M14 count (3 to 6 kick starts).
