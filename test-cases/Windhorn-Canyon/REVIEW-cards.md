# Windhorn Canyon card review (tc/wh-cards 3d0c6a28c), 2026-11-09

Scope: the six cards built by `test-cases/Windhorn-Canyon/wh_cards.py`. They are wh-narlgom, wh-narlgom-evade, wh-shalk,
wh-storm-guardian, wh-lords and wh-trash. They were checked against SHEET.md sections 5, 7 and 8,
`agent-wiki/gaps-checklist.md`, and the precedents brd_cards.py, dim_cards.py and r345. The sources are:
- the module: `modules/mod-windhorn-canyon/src/*` at 311ed7276
- the rows: `git show 311ed7276:sql/d6/windhorn_canyon_as_rows.sql` and the guardian rows file
- the base world: `sql/database_updates/world/20260608174707_world.sql` (w0608) and `20260510092659_world.sql`
- `sql/base/tw_world_spell_template.sql` (spl)
- the core at 311ed7276
- trt's `crates/trt/src/testrun/wire.rs`

This was a review only: no DB access, no lab run, nothing in the worktree edited except this file. the owner’s decisions are taken
as given: D3 accepted, no card for BA10, six cards, no C++ change.

Tool checks (dist `trt-0.2.0-65764215-beb71828b2`):
- `wh_cards.py --check`: up to date, 6 cards. The new card.toml files are LF.
- `lint-cards test-cases/Windhorn-Canyon`: 8 cards, 6 clean. All 12 errors are in the old a49c/a49i3 and are known:
  - preconditions 2
  - trash 2
  - window-anchor 2
  - window-bound 2
  - gm-target 4

  The six new cards have no lint error.
- `play --dry` resolves all six cards ("the card resolves and is self-contained"). Steps: narlgom 5, narlgom-evade 4, shalk 5,
  storm-guardian 5, lords 5, trash 5.

Cite check: every module cite (`nar:*`, `wc:*`, `h:31/32/38/40`), rows cite (`rows:*`, `sg:24-26`, `sg:32-34`) and base cite
(`w0608:2752-2761`, `:2788-2796`, `:2903-2918`) was opened and matches the quoted text. The defects below are about which wire line
a cast writes and about window timing, not about wrong cites.

Lint does not catch these defects. It checks the shape of a window. It does not check whether a cast writes a `start` line, whether
a text also matches a different unit's line, or whether a timer can run while the unit is in combat.

| card | verdict |
|---|---|
| wh-narlgom | **GO with conditions** (C1 the Rotag forbid also matches the spirit's hits) |
| wh-narlgom-evade | **GO with conditions** (C1 the home mark lags the channel's restart) |
| wh-shalk | **GO with conditions** (C1 SH8 window misses the 2 s cast) |
| wh-storm-guardian | **NO-GO as built** (SG5 can never pass; Places drift). GO once C1-C3 are in |
| wh-lords | **GO with conditions** (C1 two triggered casts read as `start`) |
| wh-trash | **GO with conditions** (C1 four triggered casts read as `start`; C2 BA6 `any`) |

### Rule used throughout: a triggered cast writes no `start`

`Spell.cpp:3693-3696` (311ed7276) sends SMSG_SPELL_START only for spells that are not triggered:
`if (!m_IsTriggeredSpell) { SendSpellStart(); ... }`. The SpellGo (`spell X by Y`) is sent when `IsNeedSendToClient`
(`Spell.cpp:7937-7941`) holds. That needs a visual, a channel, a speed, or a non-triggered cast. Every EventAI cast in w0608 with
datalong2 = 2 (CF_TRIGGERED) therefore writes only `spell X by Y`, and only when the spell has a visual. The DM RM1, BRS ST12, CG,
FH and DR SHEETs already state this. The creature_spells lists (`w0608:2903-2918`) all use castFlags 0, so a `start` read of a
spell-list cast is fine.

---

## 1. wh-narlgom (W1, W2, NG1-NG8, RO1, RO2, SP1, SP2): GO with conditions

**C1 (required). Half step, the RO2 forbid `wh_cards.py:996`:**
`F("Champion Rotag hits you", "combat", after="hs", before="h1x")`.

The problem:
- The text is a substring of "Spirit of Champion Rotag hits you".
- SP2 (`:993`) expects that spirit line in h1..h1x, which is inside hs..h1x.
- So whenever SP2 passes, this forbid is red, on both worlds.
- This is the same red as a49i3's run i3-20261021-153836.
- SHEET section 2 warns about it (`a49c:106-108`).
- `without` matches only bracketed wire guids, so it cannot exclude a combat-log line.

The change: end the forbid at `h1e`, not `h1x`. Rotag (62785) is the boss's own add and is not there before the summon. The spirit
(61410) exists only after Summon Rotag 42004 from h1e is cast. That spell has castingTimeIndex 6 (about 5 s, `spl`), so hs..h1e
holds no spirit line.

Optional: give both RO2 forbids (`:982`, `:996`) `any` "Champion Rotag crits you" and "Champion Rotag misses you", as a49 had.
Rotag's misses then count too.

Notes:
- The Idle step's `.respawn` of the selected corpse relies on TargetByName picking a corpse. That is intended.
- NG7 runs to step end (22 s and 16 s), which is long enough.
- SP1 is a record (mn 0, mx 1), not a forbid with min 0 and no max.
- a49i3 run i3-20261024-102301 showed "rot_near combat=nil" with One beside Rotag, 10.5 yd from Narlgom. So the Setup spot does
  not pull the boss early.

Split: the card runs as one run per world (C++ i2, rows i3). The two runs can go in parallel. A per-step split is not needed
(about 3 min).

## 2. wh-narlgom-evade (NG9, NG10): GO with conditions

**C1 (required). Evade step, the `hom` mark, `wh_cards.py:1021-1031`.**

The mark: `hom` is set by `until(home, every=1, ... sayc=".gps")` at less than 1.5 yd from the spawn. Each poll sends `.gps`, and
the Lua reads the reply on a later frame. So `hom` lands up to about 1-2 s after Narlgom really arrives. On the run home he covers
1.5 yd in about 0.2 s, so the 1.5 yd radius gains nothing.

The C++ side: the channel restarts 1 s after JustReachedHome (`nar:36-40`). The channel 51187 is endless (durationIndex 21), so it
starts exactly once.

The result: on C++ the start can land before `hom`. The forbid e..hom is then red, and the expect hom..homx finds nothing. That is a
false red on the world that is right.

The change:
- Poll every 0.25-0.5 s and set a mark `near` at about 5 yd. At run speed he arrives well under 1 s after `near`, and the channel
  comes 1 s after that.
- End the forbid at `near` and start the expect at `near`, with `homx` as now.
- On rows a channel during the walk home (D5) still falls inside e..near. NG9's rows red stays readable.

NG10 is fine: `start 42004 by 62780` on both pulls, and CreatureEventAI Reset re-arms the timers (`CreatureEventAI.cpp:1110-1140`).
The `.gm on` evade is marked FALLBACK, and the walk away is a real `step_back`.

Split: one run per world, i2 and i3 in parallel. No per-step split: Again depends on the evade.

## 3. wh-shalk (SH1-SH8, BG1): GO with conditions

**C1 (required). Pull step, SH8 `wh_cards.py:1065` `Wa("SH8", 62782, "player", 41121, 10.5, 14, ...)`.**

The timing: Flame of Shalk sits in his spell list with init 11-13 s (`w0608:2908`). It has castingTimeIndex 5, a 2 s cast
(`spl:23696`). So `aura+ player 41121` lands at 13-15 s, plus up to 0.5 s for a rows tick. A window of a+10.5..a+14 cuts off half of
that range. Most runs would be red.

The change: an aura window of 12.5..16.5. Optionally add a `start 41121 by 62782` read at 10.5..13.5; it is a spell-list cast, so
the start is sent. `pe` = 16 s after the settle still covers this; raise the `w(16)` to `w(17)` if the window should end before `pe`.

Notes:
- SH7 Berserker Charge 19471 is instant from the spell list (castFlags 0). Its window is correct.
- BG1 Bloodguard 36732 runs in `w0608:2789` with datalong2 0 (not triggered), so its `start` read is valid.
- The yells are chat_type 1 and are heard at 50 yd.

Split: one run per world, i2 and i3 in parallel.

## 4. wh-storm-guardian (W2, SG1-SG5): NO-GO as built, GO with C1-C3

**C1 (required, SG5). Despawn step `wh_cards.py:1135-1140`.**

The defect: the Residues are TEMPSUMMON_TIMED_OR_DEAD_DESPAWN with 300000 ms (`wc:115` / `sg:32-34`). TemporarySummon.cpp:124-146
(311ed7276) counts this timer down only while `!IsInCombat() && IsAlive()`. In combat the timer goes back to m_lifetime. In the
Despawn step, One "stands and never swings" with GM off, so all three Residues attack him (SG3) and stay in combat. They never
despawn, so `gone 62866` at d3+298..306 is red on both worlds. The SHEET's SG5 reading has the same error: SG5 should say "300 s out
of combat".

The change: make One a GM so that no Residue can fight him.
- Put `say(".gm on")` right after `de` in the Death step, after SG2/SG3 are read there with GM off.
- Keep GM on through Places and Despawn.
- The GM `.damage` kill still makes One the killer.
- The Residues cannot attack a GM, so they evade, leave combat, and the 300 s timer runs.

**C2 (required, Places premise and SG4).**

The defect: with GM off, `.respawn` brings the guardian back hostile next to One. It aggroes, turns, or steps. Then:
- the 0.3 yd `.gps` premise (`:1125`) fails, which makes the step NELZE;
- or its facing moves away from 2.93059 (w0608 spawn 2593792).

C1's GM-on fixes this too: the guardian stays on its spawn spot and keeps its spawn facing.

Also add `w(20)` (or a mark and a hold) before the third kill. The Places Residues (d2) then despawn at d2+300, well before the
d3+298 window. The window has no max, so extra `gone` lines do not fail it. The step text should say that its window catches only
the d3 three.

**C3 (required, SG4 text).**

The defect: the grid variants are bare "at x y " (`grid()`, `:1105`). They are not bound to 62866. A `move ... stop at x y z`, or a
`seen` line of another unit at the same place, can match them.

The change: prefix them with "/498 at ", so that they match `seen 62866 hp 498/498 at x y`. A Residue is created at full health.

**The expect_fail on Places for i3/w1 is justified.** The rows summon at POLAR_SOURCE 1.5 yd at an angle from the source's facing.
The live worlds carry ac4w dataint 327682 (SHEET section 6 answer). The `sg` file shows TEMP_SUMMON dataint 2, but the
live worlds differ. The C++ uses world-axis offsets (`wc:100-115`). With facing 2.93 rad, the polar points do not land on the
world-axis triangle, so Places is red on rows until R1. Fix the quote at `:1131`: it still says "contact distance beside the corpse
`sg:11-13`". Per the section 6 answer, D1 is "polar 1.5 yd from the facing (ac4w)". Fix the same text in the header at `:1146`.

Notes:
- SG1 Thrash 3391 is a spell-list cast (castFlags 0), so its `start` read is fine.
- The header says Avenger 62777 is 7 yd away and joins the fight. With C1 it can no longer reach One after Death.

Split: this is the long card (420 s, timeout 700). Despawn alone is 314 s. Optional: split it into "Death+Places" and "Despawn",
each with its own Setup and GM state, and run them on two characters in separate instances. Otherwise it is one run per world, with
i2 and i3 in parallel.

## 5. wh-lords (BA1, BA3-BA5): GO with conditions

**C1 (required). The two half reads at `wh_cards.py:1184` and `:1189`.**

The defect: `start 36578 by 62783` (Vortalus, 6278301 HP 50, `w0608:2759`, `:2794`) and `start 28131 by 62784` (Walgan, 6278401
HP 15, `:2760`, `:2795`) are EventAI casts with datalong2 2, so they are triggered. No SMSG_SPELL_START is sent, so both are false
reds on both worlds.

The change: read `spell 36578 by 62783` and `spell 28131 by 62784`. The SpellGo is sent because both spells have a visual (805 and
7481).

Notes:
- The lords' spell-list reads (11672, 11712, 57748, 22355, 6982, 16044, 16727) are castFlags 0, so they keep `start`.
- These lords run on base EventAI on both worlds, so W2 cannot tell the worlds apart on this card. That is fine: the data is pooled.

Split: one run per world, i2 and i3 in parallel.

## 6. wh-trash (BA6-BA9): GO with conditions

**C1 (required). Triggered casts read as `start`, `wh_cards.py:1248-1251`.**

These four casts are all datalong2 2 (`w0608:2790-2792`, `:2796`):
- `start 12420 by 62774` (Skeletal Servant, visual 634)
- `start 11734 by 62774` (Demon Armor, visual 130), on respawn 6277401 and on evade 6277402 (type 21 REACHED_HOME)
- `start 15716 by 62777` (Enrage, visual 870)
- `start 4514 by 62985` (Consuming Rage, visual 47)

The change: read `spell X by Y` for each. For BA7, `seen 8477` (the servant that 12420 summons) can be an `any`.

**C2 (required). BA6 `aura+ 62766 36730` at `:1246`.**

The defect: after a `.respawn` the Overseer may come back in a create block that already carries the aura, and then there is no
`aura+` line.

The change: add `any` `spell 36730 by 62766`. Both rules are triggered and have visual 682 (`w0608:2752-2753`, `:2788`).

Notes:
- The evade reads fire at REACHED_HOME (type 21), so the 15 s window after `.gm on` is enough.
- trash_why calls the Overseer isolated, but Storm Guardian 2593786 patrols within about 8 yd of it (`w0608:1235-1251`). Reword
  trash_why, or check the patrol in the run.

Split: one run per world, i2 and i3 in parallel. Optional: the four mobs could split into separate runs, because each step opens
its own pull. It is not needed (about 4 min).

---

## Edits in one list

| # | card | where | change |
|---|---|---|---|
| 1 | wh-narlgom | `:996` | forbid `before="h1e"` (not h1x); optional `any` crits/misses on `:982`, `:996` |
| 2 | wh-narlgom-evade | `:1021-1031` | poll 0.25-0.5 s, mark `near` at about 5 yd; forbid e..near, expect near..homx |
| 3 | wh-shalk | `:1065` | SH8 aura window 12.5..16.5 (2 s cast); optional `start 41121` at 10.5..13.5 |
| 4 | wh-storm-guardian | Death `:1118-1124` | `.gm on` after `de`, GM kept through Places and Despawn (SG5 timer runs only out of combat) |
| 5 | wh-storm-guardian | Despawn `:1135` | `w(20)` before the third kill; SHEET SG5 reads "300 s out of combat" |
| 6 | wh-storm-guardian | `grid()` `:1105` | prefix "/498 at " |
| 7 | wh-storm-guardian | `:1131`, `:1146` | D1 quote: polar 1.5 yd from facing (ac4w), not "contact distance" |
| 8 | wh-lords | `:1184`, `:1189` | `spell 36578 by 62783`, `spell 28131 by 62784` |
| 9 | wh-trash | `:1248-1251` | `spell 12420/11734 by 62774`, `spell 15716 by 62777`, `spell 4514 by 62985` |
| 10 | wh-trash | `:1246` | BA6 `any` `spell 36730 by 62766` |

## Summary

| card | verdict | conditions | split |
|---|---|---|---|
| wh-narlgom | GO with conditions | 1 | i2 and i3 in parallel |
| wh-narlgom-evade | GO with conditions | 2 | i2 and i3 in parallel |
| wh-shalk | GO with conditions | 3 | i2 and i3 in parallel |
| wh-storm-guardian | NO-GO as built, GO after 4-7 | 4, 5, 6, 7 | i2 and i3 in parallel; optional Death+Places / Despawn split |
| wh-lords | GO with conditions | 8 | i2 and i3 in parallel |
| wh-trash | GO with conditions | 9, 10 | i2 and i3 in parallel |

Every card runs one world per run. Two cards on the same world need two characters, because each opens its own instance
(`.instance unbind`). The expect_fail on Places for i3/w1 stands: polar-from-facing does not equal the C++ world-axis offsets.
