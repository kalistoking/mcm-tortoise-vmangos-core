# Turtlhu card review (tc/tu-cards at 955fe6265, on tc/cards-new-way 2b0ff6757), 2026-11-21

Scope: the two cards built by `test-cases/Turtlhu/tu_cards.py`: tu-concavius (One: Setup, Channel, Recast, Camp, Fight, Kill,
Dies, Respawn, Restore) and tu-void-summon (One and Two: Setup, Camp, Pull, Warning, Restore).

It was checked against:
- SHEET.md, all sections (W, F, P, N, K, B, S, G rows; the D table; plan 5 / 5.1; defects 8.2; R1; open checks; DECISIONS), with
  the decisions in force over its defaults: module items 1 (the Periodic Shadow Storm 2148 never cast) and 3 (the summoners recast
  21157 on every update) get a module fix that the rows copy; rows equal the C++; D7, D9, D10, D11 open with core requests;
- the module at fork/1181dev (`boss_turtlhu.cpp`): Reset (Void Bolt 12 s, Mana Burn 30 s, Shadow Bolt 4-6, Shadow Shock 6-10,
  Piercing Shadow 12, Veil 12, Blackout 6-16, Drain Life 3-6), UpdateAI in its order (the form at 30 %, Shadow Shock and Veil only
  in form, Drain Life and Veil and Void Bolt by DoCastSpellIfCan and re-armed on CAST_OK, Blackout, Shadow Bolt, Piercing Shadow,
  Shadow Shock by DoCast and re-armed whatever the result, the warning at Mana Burn's timer - 10 s, the burn with its interrupt),
  JustDied (the say 66111, `urand(3, 5) * DAY`, the population divisor only above 2500 sessions), JustRespawned (the yell), the
  summoner AI (21157 triggered on every update out of combat);
- the core at fork/1181dev: `Spell::prepare` (a non-triggered cast while `IsNonMeleeSpellCasted(false, true, true)` fails with
  SPELL_IN_PROGRESS: a DoCast is lost while the boss casts, and on the update of another cast with a recovery time, which waits one
  update in PREPARING), `HandleRespawnCommand` (a selected unit is respawned only if dead; the grid-wide respawn runs only with no
  server selection), `Creature::Respawn` / `RemoveCorpse` (the corpse decay 300 s for a normal unit, 900 s for a rare one),
  `HandleGodCommand` (a selected player first), `.npc info`'s `secsToTimeString(.., true)` (`Full:3d`);
- the spell rows of 2148, 15269, 16429, 16592, 17483, 21150, 21157, 22687, 22709, 26049, 26546, 26638, 29155, 30138 (cast times,
  durations, radii), the creature rows of the boss (guid 2567951), Gozzo, Liang, Jabiry and the Burning Blade camp
  (27748, 27750, 28306);
- the runner (`judge.rs`, `timeline.rs`, `card.rs`), read only: `expect_fail` marks only a Failed, non-control step (a step that falls
  to cannot judge stays cannot judge), a window clipped at its step's end is `truncated`, a clean forbid in a truncated window is
  cannot judge, `anchor_on` takes the first line from `after`, a `wait_for`'s `within` counts from its first tick, the MECHANICS table;
- the models: `test-cases/Nerubian-Overseer/no_cards.py` and `test-cases/Pompa/po_cards.py` with their REVIEW-cards.md, and
  `test-cases/README.md`.

There was no DB access, no lab run, no game client and no sub-agent. The fixes are in the generator only, and both cards were
regenerated from it.

## Tool checks after the fixes

- `python -I test-cases/Turtlhu/tu_cards.py`: wrote 2 cards; `--check`: up to date.
- `trt.exe lint-cards test-cases/Turtlhu`: 2 cards, 2 clean, 0 errors (31 floor points checked).
- `trt.exe play --dry` (dist trt-0.2.1-667b0e00d-b383b27b03): tu-concavius 9 steps, ok; tu-void-summon 6 steps (one written by
  trt, the companion's), ok.
- The generator and the cards are LF, no control characters.
- No `card-stages.toml` is tracked on the branch, so no stage entry was written.

## Verdict

| card | as built | after the fixes |
|---|---|---|
| tu-concavius | NO-GO (F10 cannot pass on a warrior; F4, F5, P3, P5 do not hold the C++'s range; the camp loop can leave a unit alive; the Restore's count fails when a corpse decayed) | **GO** for its first lab round |
| tu-void-summon | NO-GO (the Pull's forbids are clipped at the step's end: cannot judge on a clean run; the same camp defects) | **GO** for its first lab round |

## Findings and fixes

1. **F10's mana loss cannot pass: One is a warrior.** The `tu mb ok` clause asked for 700 mana lost between a+28 and a+33;
   `UnitMana('player')` is rage for One (the SHEETs of Dire Maul, Blackrock Depths and others: "One is a Warrior"), so the read is
   red on every world. Fix: the `m0` / `mb` reads and their two clauses are gone; F10 is judged by the cast line
   `start 26049 by 92213`, the yell and the fear aura 26049 at a+33; the header says why.
2. **F4 (Blackout) does not hold the C++.** Blackout is a DoCast re-armed whatever the result; its first time 6-16 s overlaps
   Piercing Shadow's 2 s cast (a+12..a+14) and the first Void Bolt's 4 s cast (about a+14..a+18), so about 4 runs in 10 lose the
   first and re-arm it 6-12 s, and the second can be lost again under the second Void Bolt (a+23..a+30). The window a+5..a+17.5
   was red that often on C++. Fix: at least one line in a+5..a+60 (the push at a+40 does not touch its timer; the quote says so).
3. **F5 (Piercing Shadow) does not hold the C++.** A DoCast on the update of another cast with a recovery time (Drain Life,
   Blackout, Shadow Bolt) is lost; its 12 s cycle goes on from a (a+24, a+36). Fix: at least one line in a+11..a+38.5; the debuff
   read moved from its own a+16 `.list auras` (gone, with the swing break it needed) to the a14 read at h+15.5 (the debuff lasts
   30 min).
4. **F3's first Shadow Bolt and its contrast.** The first bolt (4-6 s) can be lost to a same-update cast and re-armed 3-6 s:
   window a+3..a+7.5 widened to a+3..a+12.5. The contrast forbid "no second bolt within 0.5-2.9 s" sat on the C++'s own minimum
   (3 s less one update): narrowed to 0.5-2.7 s.
5. **F2's count.** Drain Life waits under Piercing Shadow's and Void Bolt's casts; a slow first draw, a wait to a+18 and a wait
   under the second Void Bolt up to a+30 leaves two lines in a+2..a+29, under the clause's three. Fix: three to thirteen lines in
   a+2..a+39 (every 3-6 s, the waits counted).
6. **P3 (Shadow Shock) does not hold the C++.** A DoCast in form is lost under Piercing Shadow's 2 s cast (2 s in every 12, about
   one run in six) and re-armed 6-10 s, so the first can come at h+12..h+20 and only one may fall in h+4..h+25. Fix: a forbid of any
   Shadow Shock in h0..h+4 (its first 6-10 s run only in form), the first in h+4..h+21.5, one to four in h+4..h+25 (the upper bound
   judges "never faster than every 6 s").
7. **P4 (Veil) at the window's edge.** Veil is retried while the boss casts; under a Piercing Shadow it comes up to 2 s late, h+14.3
   with the h-to-form spread, past the window's h+14. Fix: h+10.5..h+15; the aura read moved from h+14.5 to h+15.5 (Veil lasts 6 s:
   on One until h+16.3 at the earliest).
8. **P5 read a gap that does not hold the C++.** "A second bolt under 2.8 s after the first past h+1" fails on the uniform 1.5-3 s
   alone (gaps over 2.8 s, about one run in eight), and more often when Piercing Shadow's cast (a+48..a+50, fixed from a) falls in
   the gap. Fix: a new mark `p5`, the later of h+4 and a+50.5, set in the step; P5 anchors on the first bolt past it (cast in form,
   so re-armed 1.5-3 s) and expects the next one 0.5-3.3 s later, before the next Piercing Shadow at a+60. It is a weaker contrast
   with F3 (2.7 s), but it holds the C++'s range; the residual risk is a push so slow that h > a+50, and a bolt lost to a same-update
   cast (a few in a hundred).
9. **P2 judged an aura line only.** Fixed module item 1 casts 2148 triggered; a triggered cast sends its own `spell 2148 by 92213`
   line, and the aura may carry no client slot. Fix: `aura+ 92213 2148` or `spell 2148 by 92213` in h0..h+1.5, and the storm's first
   tick `spell 26546 by 92213` (2148's 9 s period) in h+4..h+11.5 restored from the SHEET (the builder had dropped it). Both are red
   on C++ until the fix, no `expect_fail` on a C++ world.
10. **The camp loop could leave a unit alive.** `trtkl` picked by name from wherever One stood; with two Burning Blade Summoners of one
    name the nearest after the first kill can be its corpse, three such picks ended the loop with the twin alive, and the only premise
    was "the loop was read". Fix: One hops onto each of the six spawns by guid (`.go creature`), the target is cleared first (a pick of
    a name already selected returns at once), the pick by name is that spawn, `.die` only on a living pick, then a read per spawn:
    premise `no unit=dead` (or `no unit=wrong nil`: the spawn is not in the world, a corpse gone and its days-long respawn pending,
    which pulls nobody).
11. **The Restore's camp count failed when a corpse had decayed.** `tu rs n=6` needed six corpses; a Burning Blade unit (normal rank)
    decays after 300 s and its spawn's 300 s respawn brings it back by itself, which tu-concavius reaches (the Camp to the Restore is
    about 5 min). Fix: the same per-spawn hop and pick, `.respawn` only on a corpse, then the target cleared, the spawn picked again and
    read: `no unit=ok` per spawn (respawned here or by itself). The count stays as a record.
12. **tu-void-summon's Pull: clipped windows.** The step ended at the client's a+2, the attacker forbid ran a..a+2 and the `tu a late`
    forbid 15 s: both clipped at the step's end, cannot judge on a clean run. Fix: the step holds to a+4, the attacker forbid a..a+3,
    `tu a late` 3 s after `a` (the line comes right after the mark).
13. **`.god on` in the Setup named no one.** `HandleGodCommand` takes a selected player first; a session whose last pick was Two
    would give Two god mode, not One. Fix: `TargetUnit('player')` before it.
14. **The pull's wait counted from the step's start.** Fix: a mark `wk` right before the melee hold; the `wait_for` and F14's expect
    (45 s) count from it, in both cards.

The header's KNOWN FAILS, TIMES, WHAT THE RESTORE UNDOES, THE STAND and SHEET POINTS NOT FOLLOWED were brought in line.

## The builder's deviations

| deviation | verdict |
|---|---|
| Pull, Fight and Form in one step | accepted: an a-window cannot hang on another step's line, and the Form's marks come from the push in the same step. On rows the step is one `expect_fail` verdict; the Pull alone is judged apart on rows by tu-void-summon's Pull, which is green there |
| N1 (Channel) and N2 (Recast) own steps before the Camp | accepted: a failed clause in a control step would turn every step into cannot judge; Channel carries the rows `expect_fail`, Recast is green on rows (no caster) |
| the camp respawned per spawn, not one `.respawn` with no selection | accepted and extended to the clearing (finding 10): the server keeps the last pick, so the grid-wide respawn never runs |
| the gap checks read one gap | accepted with the fixes 4 and 8 (a window anchors on one line) |
| P2's `spell 26546` record dropped | not accepted: restored as an expect (finding 9) |
| no gps_probe | accepted: every forbid reads the wire or the Lua log (judged empty); each chat forbid (the `.list auras` reads) has the reply's `Target unit has` line in its window, a premise or an expect |
| Two summoned to the 32 yd stand | accepted: he follows his master into melee and stays in the boss's 75 yd; the one-line count of 21150 judges the exclusion whoever holds the threat (a dps bot that takes it makes One the summoned one, still one line; the t23 read passes either way) |
| Mana Burn's fear 26049 not in MECHANICS | the swing stopped before each burn and started again after the fear (face first) is a player's play. **For the tool, not edited:** MECHANICS should carry 26049 (fear, aura 7, duration index 31 = 8 s, `Grace::FromEnd` 8000 ms) and 15269 (Blackout, stun 2 s, index 39) once a run records `spell 26049 by 92213 hit on player`; the card can then keep its swing on |

## Windows by hand

All marks of each window are in its own step; every read's closing mark is set after a 0.5-1 s wait (the render adds 1 s after a Lua
chunk), so a line printed after it falls outside. `a` = the wire line `attack start by 92213 on player`.

| clause | window | C++ range | holds |
|---|---|---|---|
| F14 | wk..wk+45 | the walk 32 yd, the aggro radius ~23 yd | yes (the wait 40 s) |
| Pull forbid (concavius) | a..a+60 | no other attacker; Burning Blade respawn at kill+300 s, a+60 is about kill+100 s | yes |
| `tu a late` | a..a+15 / a..a+3 | the line right after `a` | yes (not clipped) |
| F1 yell | trtA-2..+2 | Aggro | yes |
| F2 first / count | a+2..a+7.5 / a+2..a+39, 3-13 | 3-6, then 3-6 with waits | yes |
| F3 first / contrast | a+3..a+12.5 / first+0.5..+2.7 | 4-6 (+ one loss 3-6) / gap >= 3 s less one update | yes |
| F4 | a+5..a+60 | 6-16, losses re-armed 6-12 | yes |
| F5 / debuff | a+11..a+38.5 / a14 read | 12, 24, 36 | yes |
| F6 | a+11..a+17 | 12, waits for Piercing Shadow's 2 s cast | yes |
| F7 / yell | a+19..a+21.5 | 20 (Mana Burn 30 s - 10) | yes |
| F8 forbids | a+18..a+23, a+48..a+53 | the warnings at 20, 50; One the victim | yes (wire, empty is judged) |
| F10 / yell / fear | a+29..a+31.5 / a32 read | 30, the fear 8 s | yes |
| P1 forbid / expect / yell | step..h0 / h0..h+1.5 / h-1.5..h+1.5 | the form on the update that sees 30 % (rows 0.5 s tick, D11) | yes, both |
| P2 / 26546 | h0..h+1.5 / h+4..h+11.5 | with the form / form + 9 s | yes (fixed behaviour) |
| P3 forbid / first / count | h0..h+4 / h+4..h+21.5 / h+4..h+25, 1-4 | 6-10, a loss under Piercing Shadow re-armed 6-10 | yes |
| P4 / aura | h+10.5..h+15 / a14 read at h+15.5 | 12, a 2 s wait at most; 6 s aura | yes |
| P5 | first past p5, +0.5..+3.3 | 1.5-3 in form | yes, unless h > a+50 |
| P6 forbid | h+2..h+25 | no Void Bolt in form | yes |
| P7 casts / yells | a+49..a+51.5, a+59..a+61.5 | 50, 60 | yes |
| K3 say / K4 | d..d+3 / the `.npc info` read | JustDied | yes |
| K6 yell | r..r+5 | JustRespawned | yes |
| N2 forbid | rc..rc+3 | the fixed: no recast while the aura is on | yes (fixed behaviour) |
| F8 (void) | w1 = a+17.5 .. a+22.5, exactly one | the warning at 20 | yes, the step runs to a+23.5 |
| Pull forbid (void) | a..a+3 | the step to a+4 | yes |

Every expected text was checked against the string its read prints (`no unit=ok idle`, `no unit=dead`, `tu st ok d=`,
`tu tw party=party1 alive=yes near=yes end`, `tu hh reached end`, `tu ys f1=1;  f7=..`, `tu ky say=1;  end`,
`tu dk dies=1 end`, `tu ry yell=1;  end`, `tu hr max=ok end`, `tu t23 near=yes end`, `tu bd=sent`, `tu die=sent`,
`tu respawn=sent`), and the server's (`Entry: 92213`, `Faction: 14.`, `npcFlags: `, `AIName: `, `Target unit has `,
`id: <spell> `, `Full:3d`) and the wire's (`start <id> by <entry>`, `spell <id> by <entry> hit on ..`, `aura+ <entry> <id>`).
`f1=1;` is not a substring of `f10=1;`. The one `wait_for` (the boss's attack) is produced on both modes. No "dies" line is read
but the boss's own, counted by name.

## Rows

`expect_fail` on i3 and w1, naming R1: tu-concavius Channel, Fight, Kill, Respawn; tu-void-summon Warning. On a rows world today
(the default AI, no R1): Setup, Camp, Dies, Recast and Restore of tu-concavius and Setup, Camp, Pull and Restore of tu-void-summon
are green (the boss attacks, dies, respawns; no summoner casts). Each expect_fail step fails on a non-premise clause with its
premises true on rows (the summoners alive and picked; the push's `tu hh reached`; `tu die=sent`; `tu respawn=sent`), so it is
Failed and marked expected, never cannot judge. No rows run stops early: the only `wait_for` is the attack line, every other wait is
an `until` with a maximum.

## Setup and Restore

The Setup is the shortest legal way: the hop to the boss, god mode on One, the premises, the AI read, the pool, the camp cleared
spawn by spawn, the hop to the stand; `.gm off` opens the pull. The right unit is selected before every read (`TargetUnit('player')`
before One's own `.list auras` / `.modify hp` / `.god`; a pick by name before the boss's and the summoners'; the target cleared
before a pick of a name already selected). Death is `UnitHealth <= 0`. FACE follows a pick. The long waits run under `{ melee = true }`.

What stays on the live objects is the boss's 3-5 day respawn delay (K4) and the summoners' own 4-7 day delays: each matters only at
a natural death; `Respawn()` clears the saved respawn row, so a rerun of either card or the other card meets the boss and the camp
alive at their spawns, and the header names it. A camp unit missing at the Setup (a corpse decayed with a days-long respawn pending,
from a run that did not reach its Restore) passes the Camp and turns that Restore clause red, which the header names.

## RUN WITH / NOT WITH

NOT WITH each other, nor with a second run of the same card on the same world: both fight, kill and respawn guid 2567951 and clear
and respawn the same three live camp spawns (the other three are corpses by their spawn rows). Neither touches world-wide state (no event clock, overlay, time, restart or module switch), so
neither needs its world alone; any other card on another subject may share the world.

## Module-fix steps

- Fight's P2 (module item 1): `aura+ 92213 2148` or `spell 2148 by 92213` in h0..h+1.5 and `spell 26546 by 92213` in h+4..h+11.5.
- Recast (module item 3): no `21157 by 9221x` line in 3 s while the aura is on.

Both are red on every C++ world until the fix lands on the line, green on rows today and with R1; no `expect_fail` on a C++ world.

## Round 1 fixes

Runs: C++ `w2-20261121-120457` (concavius), `w2-20261121-121430` (void-summon); rows without a package `w1-20261121-120457`,
`w1-20261121-121441`.

1. **Restore kr4-kr6 `no unit=ok` 0x, all four runs.** Evidence: the Camp's read of 27748, 27750 and 28306 shows hp 0 on the first
   frame of every run, before any `.die`; `.respawn` in the Restore leaves them dead. Cause: the world, read wrong by the card. The
   three spawn rows carry spawn_flags 128 (SPAWN_FLAG_DEAD, `Creature.cpp` IsDeadByDefault): they load as corpses and stay so; no
   update changes the flag. Change: CAMP marks them dead; the Camp picks each corpse and reads it dead as a premise quoting the flag
   (no `.die`), the kill record counts 3, the Restore respawns and reads only Gozzo, Liang and Jabiry (kr1-kr3).
2. **void-summon Pull `tu a late`, both worlds.** Evidence: the gate's `attack start by 92213 on player` matched the boss's attack on
   Two (`on player-94`, w2 12:16:33.280; `on player-84`, w1 12:16:44.392) before One was in combat, so PLAYER_REGEN_DISABLED had not
   fired yet and the client clock stamped late. Cause: card (the bare `on player` also matches `on player-<guid>`, and Two walked in
   first). Change: the gate, F14 and every anchor read `on player [` (One only); Two is held by `.bot strategy +stay` and `+passive`
   after `.god on` (undone in the Restore by `-passive`, `-stay`); a premise forbids any boss attack on `player-` from `wk` to `a`.
3. **void-summon Warning F8 0x on w2.** Evidence: `step Pull held 38.0 s`: F14's `within = 45` after `wk` held the step to wk+45, so
   `w1` landed at a+42 and missed both warnings (a+20 at 12:16:53, a+50 at 12:17:23); One's trt log shows `teleport: snapped to` at
   11:16:53.277Z UTC, the a+20 warning working. 21150 itself never reaches the wire: it is cast triggered with no visual, so
   `Spell::IsNeedSendToClient` does not send it. Cause: card (the hold and an unprintable expect). The C++ timer fires at a+20 and every
   30 s after, with no cast check (`ManaBurn_Timer - 10000 <= diff`), so no try is lost to the boss's own casts. Change: F14 ends
   `before = "a"`; the Warning is judged by its effect in a+17.5..a+23: Two's place near the boss before (`tu t18 near=no`) and after
   (`tu t23 near=yes`), One not summoned (no `teleport: snapped to`), Two not attacked by the boss in the window (premise). Concavius's
   two 21150 forbids read One's teleport at a+18 and a+48 for 5 s each.
4. **concavius w1 F3 forbid `nelze`.** Evidence: the anchor `start 17483 by 92213` is not on the w1 wire: on rows today the boss has no
   abilities. Cause: the world (no rows package). The clause reads correctly once rows cast 17483; the Fight already carries the i3/w1
   `expect_fail` naming the rows package. No change.
5. **concavius w2 Recast and Fight P2.** Evidence: Recast: `spell 21157 by 92212 hit on 92212` about every 50 ms from 12:05:46
   (UpdateAI casts 21157 on every update out of combat); P2: P1's Shadowform green, `aura+ 92213 2148` and `spell 26546` 0x (the
   DoCast 2148 after Shadowform's cast is lost). Cause: module, items 3 and 1 only; no other Fight clause is red on w2. No change;
   KNOWN FAILS prose, no `expect_fail` on a C++ world.
6. **Rows reds.** w1 concavius: Channel, Fight, Kill and Respawn red under their i3/w1 `expect_fail`; the one unlisted red was the
   Restore (item 1, fixed). w1 void-summon: Warning red under its `expect_fail`; Pull and Restore were unlisted (items 2 and 1, fixed).
   On rows the new Warning passes t18 and fails t23 (no summon), inside the same `expect_fail`.

Still red on every C++ world until the module fix lands: concavius Recast (item 3) and the Fight's P2 (item 1).
