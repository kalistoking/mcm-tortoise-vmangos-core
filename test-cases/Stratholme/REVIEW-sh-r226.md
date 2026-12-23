# Review: sh-r226 Stratholme round-3 card fixes (3347b424c)

Reviewer: Claude (Opus), independent of the author. Date: 2026-11-08.
Commit under review: `3347b424c` on `tc/sh-r226` (parent `42d81a556`): `st_cards.py`, `SHEET.md`,
`st_floor.tsv` and the 18 regenerated `st-*` cards.
Spec: `Claude outputs/sh-r226-20261108.md` ("Card / generator fixes for C++ round 3", "FD1 point
checks", "Next round") and the nerubenkan fix in `Claude outputs/r227-reds-20261108.md` (trt repo).

Read against: runs `i2-20261107-234716`, `w1-20261107-234649`, `i1-20261108-000613`,
`i3-20261108-002933`; fork/1181dev at `693efb9de` (worktree `tw-shrows3`: `Commands.cpp`
`.list auras`, `mangos_string` 467/468, `spell_template`, `mod-stratholme`); the client DBCs
(`Lock.dbc`, `SpellIcon.dbc`, `SpellCastTimes.dbc`, `EmotesTextData.dbc`); trt `card.rs`
(`until` + `say`) and `judge.rs` (`anchored`, `MARK_LEAD_MS`).

## Verdict: GO with conditions

Most fixes match the spec's causes and stay inside them. Three were not right. I fixed them in the
generator in this review (C1-C3), and I tightened one premise (C4). The conditions below are what
the lab must confirm.

## Tool checks

- Before my edits: `st_cards.py --check` printed "up to date: 18 cards"; `lint-cards`: 18 clean,
  0 errors; `play --dry`: 18 of 18 resolve.
- After my edits: the same three results.
- Teleport points: only two are new. Both sit at floor + 0.25 (vmapfloor):
  - `3847.58 -3748.46 148.32` (crystal 1's foot): floor 148.0661, +0.254.
  - `3995.31 -3425.23 121.23` (walker 54039's spawn): floor 120.9839, +0.246.

## The builder's deviations

- **Ramstein re-hop at the spawn, 121.23, gated z < 118: accepted.** The disk is a ramp. vmapfloor
  gives 119.09 to 122.07 within 8 yd. The fall point 3999.44 -3431.49 has floor 122.075. The
  report's 122.325 is that point's floor + 0.25, not a table point. At the spawn x, y it would be
  1.34 yd up. The lowest floor is 119.09, so 118 is a safe fall gate.
- **No 12382 postbox guess; BA4 cite already rows:359/513: accepted.** Both are true at 42d81a556.
- **Guess: Disarm seen by its icon: confirmed.** `spell_template` 676 has `spellIconId` 560.
  `SpellIcon.dbc` 560 is `Interface\Icons\Ability_Warrior_Disarm` in both client DBC sets.
- **Guess: postbox use starts Opening 3366: plausible, and guarded.** Locks 1079, 1083 and 1084
  (and the cannon's 1039) are single type-1 item locks. The gate's lock 879 has the same first
  entry (item 12382), and r226 anastari showed `start 3366 by player` for it. 3366 is the item
  Opening (effect 59), 5 s (SpellCastTimes 6). If the guess is wrong, the premise is unmet and
  the step cannot be judged; it does not go red.
- **Guess: `.list auras` has an `id: 16869 ` line: confirmed.** `Commands.cpp:1018-1065` prints
  `mangos_string` 468 (`id: %d eff: %d type: %d ...`). A real reply: `id: 25771 eff: 0 type: 77 ...`
  (`i1-20261101-151516` sfk-springvale), so the lab account may use the command (SEC_DEVELOPER).

## Findings

- **C1 (balnazzar, fixed).** The spec says the push `until` *exits* on 'Balnazzar'. The build let
  the push *go on* under that name. The transform heals him to full (i2 00:14:35.519
  `hp+ 10813 31080/31080`). So the push never sees 36 %, and its guard says a second 65 % hit 8 s
  later. tt0 then lands after the yell again, and DB7-DB11 cannot be judged again. Also, DB6 was
  red on both runs for a reason the build kept: the wire names the transform by the new entry
  (`start 17288 by 10813`, i2 00:14:35.488, w1 00:07:12.627). Fix: a `gate` ends the push on the
  tick that sees the rename. DB6 reads `by 10813` (or 10812). The push premise also takes
  `hp- 10813`. The Change step ends 1 s after the rename (was 2 s), so tt0 comes at least 1 s
  before the yell. The yell came 3.5-4.4 s after the transform on both runs. SHEET DB6-DB11 now
  say 10813.
- **C2 (willey WI10, fixed).** The cannon's window was 5 s. With the key, the click is a 5 s
  Opening first. The use, the cannonball and the kill come after cn+5, so WI10 would be red by
  timing. The window is now 10 s. SHEET WI10 says s..s+10.
- **C3 (ramstein and both baron cards, fixed).** The r227 walker pick says `.go creature <guid>`
  on every failed tick. Its first tick always fails, because the re-hop read leaves One selected.
  For 54039 that put One back on the live spot under the floor, which undid the FD1 re-hop. For a
  `WALKER_REHOP` walker the pick now re-hops to the spawn's floor point. The walker wanders 8 yd
  from it, so it stays inside the 28 yd gate. The re-hop read also waits 2 s more (the r226 fall
  took 2.8 s), so it sees a fall even if the client sends no position in the air. GM on took no
  fall damage in w1 r226.
- **C4 (maleki tomb wait, tightened).** If `.list auras` got no reply, the wait recorded
  `tomb=gone`, and the premise passed with no read. Now it records `gone` only after the
  `Target unit has %d auras:` line (mangos_string 467). Otherwise it records `noread`.
- **Generator-wide items 1-6:** as the spec says.
  - `one_kills` has no `player()` before the mark.
  - The cadaver sweep comes before GM off at the gate and at each postbox.
  - `give_length` adds 0.5 s before an end mark that follows a Lua read.
  - The keys (`.additem` 12973, 13302, 13306, 13307) are player setup and are said.
  - The SC6 forbid is anchored on the yell.
  - `pick_settle` adds 0.5 s after a pick, before an emote or a use.
- **Waits do not move windows.** The new 0.5 s waits only make a window end later, or start a
  mark after a pick. Nine end marks moved (an6, al1, b0, m1x ×2, m2x, h1 in maleki, m5x, s2y). I
  read each: none crosses an event. In maleki, h1 still comes before the push's first hit.
- **SC6 re-anchor: correct.** h2 is a plain mark, so the yell search starts at h2 with no 2 s
  lead (`judge.rs` `anchored`). If the yell is missing, the clause cannot be judged; it never
  passes.
- **Cadaver `.die` sweep: hides nothing.** Nothing in `mod-stratholme` handles 10383. The rows
  file has no 10383. Its base EventAI is one combat timer (1038301, spell 16141). No clause
  reads a Broken Cadaver.
- **Walker 28 yd gate: correct.** `.die` acts on the selection at any range. The gate only keeps
  the pick near the hop. The SHEET 5.1 premise still counts one 10408 / 10409 dead.
- **MA5 "moved at all" premise: as specced, with a cost.** If Maleki never moves, MA5 now cannot
  be judged instead of going red. That is right when the cause is the Ice Tomb. But a real
  "he never closes" defect would hide behind it. See condition 5.
- **Small items match the spec:** Aurius tolerance 4 yd, the BR2 `.gps`, the citizens premise
  (`EmotesTextData` 174 `You dance with %s.`), the Rude 5 s, the Blaster reach, timmy's ranged
  pull at about 20 yd with the hold from a+3, WI3 at e+30, WI7 20463 (`wil:88`, rows 1099713),
  the WI8 m2 snap at b2, the attunement heal, `.revive` and alive premise, anastari 53803 and
  r 35, citizens 53676.

## Conditions for C++ round 3

1. balnazzar: `h1e` comes within about 1 s of `start 17288 by 10813`. No `.damage` is said after
   the transform. The yell comes after tt0, and DB7-DB11 are judged (not "nelze").
2. willey WI10: `start 3366 by player` after cn, then `hp- 11054 0/` before cne (cn+10).
3. postmaster: `start 3366 by player` at each box (the key-only lock guess). If it is 0×, read the
   wire for the cast the client used before you change the card.
4. ramstein and the baron cards: lua.log shows `walker 54039 ok` or `rehop 54039`. After the
   pick's re-hop there is no FD1 fall line.
5. maleki: `ma3 tomb=gone` (not `noread`). If MA5 cannot be judged, read the reason. Do not count
   it as accepted: it may be a real defect behind the premise.
6. atiesh: count the `.cast 676` lines. The retry should stop once the debuff is seen. If it says
   all 4, the icon read failed.
