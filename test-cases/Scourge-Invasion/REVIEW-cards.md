# Scourge Invasion card review (tc/sx-cards at cd8e9054a, rebased on tc/cards-new-way fa64e5ff2), 2026-11-21

Scope: the four cards built by `test-cases/Scourge-Invasion/sx_cards.py`: sx-sw-flameshocker (Setup, Start, Fight, Revenge,
Kill, Refill, Restore), sx-sw-guards (Setup, Summon, Guard, Restore), sx-sw-horror (Setup, Start, Fight, Kill, Crystal, Turn-in,
Restore) and sx-uc-horror (Setup, Start, Kill, Crystal, Turn-in, Restore). The branch's base is one commit behind
tc/cards-new-way (855643585, a Kazzak card only); nothing under `test-cases/Scourge-Invasion/` is touched by it.

It was checked against:
- SHEET.md, all sections, with the decisions in force over its defaults: rows equal the C++, D9 open and never accepted; the
  FIXED-behaviour clauses are A12 (DECISIONS 2 item 1) and C5 (DECISIONS 5 item 6), red on C++ with no `expect_fail`; other
  module defects are notes; SX-EVSTOP (stop, `.event info` about 150 s later, stop again);
- the module at fork/1181dev (`mod-event-scourge-invasion`): `_checksTimer` 2000 and `_moveTimer` 5000, `_enableAutoMove` (off
  for escorts through `InformGuid`), `TriggerGuardsReactions` (IsGuard, alive, level 40 or more, within 30 yd, z within 7 or LOS,
  1 threat, no faction check), `EnterCombat` (the first enemy only; temp summons skipped; non-summon guards into `_guards`; the
  garrison guards 68 / 5624 with a 30 s out-of-combat despawn and the two yells), `OnRemoveFromWorld` (out-of-combat guards in
  `_guards` removed: defect 1), the escorts (summoned at the horror, follow it, attack its victim, walk once it is dead), the
  crystal (`_dieTimer` 30 s from its summon in `JustDied`, then `DoKillUnit` with `CORPSE_DESPAWN`), the quest gossip (details
  only while the quest can be taken);
- the world rows: the spawn points 20099 / 20100 (`flags_extra` 0x80: invisible to a player), `creature` 189 (guard 68 at its
  post), 12088 (patroller 1976), the points within 45 yd of each spot and the guards within 60 yd of them;
- the core: `HandleNpcDeleteCommand` (a temporary summon is unsummoned; a DB creature is deleted from the DB), `.gm on` (off every
  threat list), the guid layout `(0xF130 << 48) | (entry << 24) | low`;
- the runner (read only): wire.rs line formats (`target ... [guid -> guid]`, `gone <name> [guid]`, `seen`, `at ... auras`,
  `move`), card.rs clause semantics (`anchor_on` searched from `after` to the step end, `anchor_plus` and mark offsets not negative,
  `when` read in the clause's own window), the lint's gm-target rule (no `TargetByName` + `FollowUnit` or click while GM);
- the models (Elemental Invasions, Kazzak, Snowball generators and reviews) and `test-cases/README.md`.

## Tool checks after the fixes

- `python -I test-cases/Scourge-Invasion/sx_cards.py`: wrote 4 cards; `--check`: up to date: 4 cards. The generator is LF only
  (0 CR bytes).
- `trt.exe lint-cards test-cases/Scourge-Invasion`: 4 cards, 4 clean, 0 errors (`sx_floor.tsv` refreshed for the new spots).
- `trt-0.2.1-667b0e00d-b383b27b03\trt.exe play --dry` on each card: "ok: the card resolves and is self-contained".

## Verdict

| card | verdict |
|---|---|
| sx-sw-flameshocker | **GO** after the fixes below |
| sx-sw-guards | **GO** after the fixes below (redesigned, finding 4) |
| sx-sw-horror | **GO** after the fixes below |
| sx-uc-horror | **GO** after the fixes below |

All four were **NO-GO as built**: finding 1 alone made every pick or delete of a point's monster unjudgeable, and the guards card
(finding 4) could never show A11 or A12.

## Findings and fixes

1. **The spawn points are invisible to a player.** 20099 / 20100 carry `flags_extra` 0x80, so One sees them only as a GM, and
   `.npc delete` with a point selected would delete its world row. Fix: the points are read as a GM only (`seen 20100` / `seen
   20099` at the start; `gone` at the stops); every pick and delete runs as a player, by name, within 11.1 yd.
2. **Windows.** P1 6.4 -> 6.85 s (first check at 2 s, the 5 s pick, a tick, 0.5 s slack, the reply) with a forbid to 1.5 s; P3 ->
   31.85 s with a forbid to 11.5 s; P2 to 186.85 s from the start (a forbid until 121.5 s); H3 8.15-11.85 s; H4 20.85 s; the P3
   `.gps` read moved before the `.npc aiinfo` (it was 3 s late for "just after the create").
3. **Flameshocker card restructured.** The Calm step went: the walker runs 95 yd at 8 yd/s and the Calm's `SELF` dropped the
   selection. One now pulls before the 5 s move and stops his swing at the pull clock (health kept for the Revenge); the looted
   corpse is `.npc delete`d so the Refill finds the new monster; A1, A5 (with its lower bound judged, 4.0-8.0 s) and A4 are read
   on the refill monster; P5 (the walker gone within 3 s) is judged at the Refill's `.event stop 129`.
4. **The guards card could never show A11/A12.** `EnterCombat` runs for the first enemy only, so with One pulling first the guard
   never enters `_guards`. Fix: no event; a Flameshocker is summoned 22 yd from guard 189 (outside its own aggro, inside the
   module's 30 yd); A10 is judged by the guard's guid, 1.5-4.0 s; the Summon step's premise picks the guard by name within 28 yd
   (`sx gd here=yes`); A12 (FIXED, red on C++) forbids `gone 68 [0xf1300000440000bd]` from the kill to 4 s after the corpse is
   deleted; the patroller 1976 and the yell and garrison are recorded.
5. **Horror cards.** H1 anchored on the pallid point's own place text (five creates within 0.5 s, per unit); the Escort step
   folded into the Start; One follows the horror; the UC stray Fight step went (its Kill re-pull made A8 red); C1 judged on the wire
   from the client's death stamp (`trtKD`) with a premise that the reads ended before 29 s (`sx cz lag=ok`); H6 from the kill's
   start to 1.5 s after the death stamp (the crystal's create can come a frame before the "dies" line, and `anchor_plus` cannot be
   negative); the kill loop looks for the death every 0.5 s; the Turn-in premise `go+` -> `seen <ender>`; the Restore runs as a GM
   (stop 80 at the ender, the hop back, stop the city event, `.gm off`, the delete loops as a player).
6. **Headers.** Owned worlds only (finding 7), alone / not-with wording, SHEET points not followed named; the old
   `when=["seen 16383 "]` guard was always n/a and is a recorded clause now.
7. **World-wide `.event start`** runs only on worlds trt owns: the header says "only on a Linux lab world trt owns (i1 C++, i3
   rows), never an attached Windows world (w1, w2)".

## The builder's deviations

- Guard 189 instead of the SHEET's guard: **accepted**; the summon is placed at it (22 yd), finding 4.
- A5's lower bound left out: **fixed** (finding 3, the forbid at 4.0 s).
- The guard's guid not read: **fixed** (`0xf1300000440000bd`, entry 68, low 189).
- No `.god off`: **accepted** (as every card; One's death is no subject here).
- The 10 yd spots: **accepted** (the 11.1 yd pick needs them). The Orrin hop: **accepted** (the walk is long; the hop is the
  SHEET's FALLBACK, named).
- The sw-horror neighbours (flameshocker points 29 and 43 yd off, guard 2567534 at 37 yd): **no premise**: their monsters walk off
  at 5 s, ignore a player and assist only within 10 yd, so they break no forbid; named in `trash_why`.

## Windows by hand

Every window's marks are in its own step; every Lua read is printed before its end mark; every expected text is a substring of
a line an action in its window prints. Flameshocker: P1 sm..+6.85 (forbid +1.5); F2 Touch 6.85 / 18.2 / 29.55 from the first
target line (forbid 4.2) inside the 32 s hold; F4 Revenge 4.35 / 20.7 from the drop (forbid 0.9); P2 r..+65.35; A1 r2..a1e; A5 /
A4 Lua reads; P5 e0..+3. Guards: A10 sm..+4.0 (forbid +1.5); A12 gk..a12e (36 s hold, delete, 4 s). Horrors: P3 sm..+31.85
(forbid +11.5); H1 at the place text +0.5; H4 hs..+20.85; A5 cr..+6.85 (forbid +4.0) and F6 moves +2.0 (SW); F6 targets +3.2 and
H3 +8.15..11.85 (SW Fight, 24 s hold); H6 k..h6; C1 q0..cz forbid, cz..qx expect; the stops' `gone` in e..ee / e80..e80e (3.6 s).

## Rows

`expect_fail` on i3 and w1 naming R1 (`sx-rows`, 5502701-5502799), with SX-WALK (A4, A5, F7), SX-GUARDPULL (A10) and
SX-OWNSUMMON (H5 / a point's own monster): flameshocker Fight (the Start folded in, 2026-11-21), Revenge, Kill, Refill; guards Summon; sw-horror Start,
Fight, Kill, Crystal, Turn-in; uc-horror Start, Kill, Crystal, Turn-in. A12 and C5 carry none (FIXED). Setup and Restore cannot go
red on rows. D9 stays open.

## RUN WITH / NOT WITH

sx-sw-flameshocker, sx-sw-horror and sx-uc-horror each **alone on its world**: game_event 129 / 130 / 80 are world-wide (one
state per world), and their units fill the whole city. sx-sw-guards starts no event but is **not with** sx-sw-flameshocker or
sx-sw-horror: guard 189's state and the city's walkers; after a C++ run (defect 1 removes the guard) the world needs a restart
before a rerun, which the Summon premise catches as cannot judge.

## Points a lab run must prove first

1. Guard 189's own aggro radius against 22 yd (the A10 forbid at 1.5 s) and its lowguid on the wire; the patroller not the first
   guard.
2. The pull before the 5 s move; the 11.1 yd pick margin; the f32 place texts (`at -8458.3 817.7`, `at -8500.6 925.3` (the wire's, 2026-11-21), `at 1679.2
   637.7`).
3. The follow over 95 yd, and a guard pulling the walker on its way (A4).
4. The Crystal step's reads ending before death + 29 s (`sx cz lag=ok`); the evade clearing threat before `.gm off`.
5. The yell reaching the client (A11, recorded).

## 2026-11-21: the first i1 round settled (tc/sx-fix)

Runs read: `i1-20261121-172725` (flameshocker), `i1-20261121-173609` (guards), `i1-20261121-173943` (sw-horror),
`i3-20261121-174658` (flameshocker). Card folders below are `<run>/<card>__lab-linux-234__<world>__<stamp>/`. Already in before
this round: `.gm visible on` (27205028d) and `.event N` (b0635c3d1). Both were checked here and are unchanged.

### Card faults and their fixes

1. **Flameshocker Fight: no pull** (`lua.log` `sx p none` 17:30:03; no `target 16383 -> player`; `sx deb max=0`).
   - Cause:
     - The C++ attacker never takes a player up by sight (`MoveInLineOfSight` returns for players), so One must swing first.
     - The separate Start step held 3.3 s after its last action, so the Fight began when the walker left. It was created at 17:29:28.817 and its first run came at 17:29:33.812, 5 s from the create, as the C++ move timer says.
     - The melee hold walks in 8 yd legs and cannot catch a 7.7 yd/s runner.
   - Fix:
     - The Start is folded into the Fight; its P1 clauses move with it.
     - Right after the pick, `hop_to` reads the selection's place by `.gps` and `.go xyz` puts One 2.5 yd from it, toward the spot.
     - `swing_pull` then turns him, holds melee and swings once, before 5 s.
     - Premises: `sx hp hop=sent` and `sx p client`.
2. **Revenge F4: no repeat, plus `swing refused: range`** (17:30:22 `trt.log`; Revenge 28323 once at 17:30:24).
   - Cause:
     - `.damage` goes through `Unit::DealDamage`, which calls `Attack(victim)` when the GM has no victim. Sent from out of reach, it started One's swing, which was refused for range.
     - The Revenge timer counts only while the Flameshocker keeps a victim. With no pull it had none in One's reach, so no repeat came.
   - Fix:
     - The step holds melee, facing, through its 22 s.
     - `.damage` 60 % is sent only within 9.9 yd. Otherwise the line is `sx dmg none` and the step cannot be judged.
3. **Kill F8 `loot=none`, F9 `d=na`; i3 abort at the Kill** ("out of range: a `.go` to "Flameshocker" first (step Kill, line 253)").
   - Cause:
     - `.damage 99999` re-picked whatever Flameshocker was nearest: 167f at 17:30:44, 1687 at 17:30:48, 1681 at 17:30:58. The subject was about 145 yd off, so its death line was never seen.
     - The loot click took a living 1684.
     - `trtnear` relied on `FollowUnit`, which benilla refuses on a creature (`trt.log` "follow: refused — ERR_INVALID_FOLLOW_TARGET", 16:31:03.897 UTC), so One never closed in and the runner aborted the click.
     - F9 compared against `sx ad0=-1`: Argent Dawn is not listed before the first kill.
   - Fix:
     - The Kill holds melee and sends `.damage` only while the selection is within 9.9 yd. The rows-world summon is hit 2 s after it appears.
     - An unlisted baseline counts as 0, the faction's base.
     - The loot moves to a new **Loot** step after the Restore. It summons a Flameshocker at One's feet, kills it in reach, hops 1.5 yd from the corpse and clicks. An empty corpse (all drops are chances) ends the run there, after the Restore. The summon (TEMPSUMMON_DEAD_DESPAWN) leaves when its corpse decays.
4. **Refill A5 `dt=1.52`, A4 `d=10.3`.**
   - A5 cause: the card read the create's few yards at a walk as the first move (`move 16383 walk to -8458.0 814.2`, 17:31:35.901, the default movement), and One was far from the point, so the pick came late (r2 at 17:31:42). The module's run came 5.02 s after the create (`move 16383 run to -8550.1 830.9`, 17:31:40.848), as the C++ says.
   - A5 fix: One hops back to the spot before the window. A5 is now the first `.gps` reply 7 yd or more from the point, judged over 4.0-8.5 s.
   - A4 cause: that run ended at (-8550.1, 830.9), 3.2 yd from the waypoint (-8553.13, 829.95), so the C++ is right. The card's "still" read never matches a walker: at a leg's end it walks back toward its summon spot (17:31:52.990, `walk to -8461.2 819.5 … 37224 ms`). The next run was stopped by four guards at 17:31:57.955.
   - A4 fix: a run's end is the first 1 s read under 4 yd after 20 yd covered in running seconds, judged within 9 yd. One hops after the walker every 3 running seconds, because `FollowUnit` is refused. `sx a4f fight=false` is a premise, since a walker a guard pulled cannot be judged.
5. **sw-horror Start: H1 cannot judge, A5 forbid red.**
   - Cause:
     - The place text was `-8500.5`; the wire has `at -8500.6 925.3` (17:42:27.063).
     - The A5 forbid caught the create's walk (`move 16382 walk to`, 17:42:27.104).
   - Fix: the text now reads `-8500.6`. A5 and F6 read `move <entry> run to`; the module's run is a run, and the default movement's few yards are a walk.
6. **sw-horror Fight `sx p none` (17:43:44) and Kill `sx kd dies=0 fb=1`.**
   - Cause: `FollowUnit` was refused (16:42:30.539 UTC), so the horror ran off, out of One's reach. The Kill sent one `.damage` while it was far.
   - Fix:
     - `hop_to(still=True)` reads the horror every 0.5 s and hops after it every 2 s while it runs, so it stays in the client. It hops into reach once two replies are less than 2 yd apart: its stop, or the 2.5 yd/s walk back.
     - Then `swing_pull`.
     - The Undercity Kill pull is the same.
     - The Kill's `.damage` is gated on 9.9 yd. H7's baseline is fixed as F9's.
7. **sw-horror run aborted at the Crystal** ("nothing to do: no service on Cracked Necrotic Crystal (step Crystal, line 310)"). C5's second click found no page; on C++ that is module defect 6. The run never reached its Restore.
   - Fix:
     - C5 moves to a new **Again** step after the Restore. It runs `.quest add` (the source item is given, complete at once, as the accept leaves it) with a `[COMPLETE]` premise, summons a crystal, hops 1.5 yd from it, clicks, and cleans up.
     - The Setup takes the quest and both items off first, so an abort at this last click leaves the next run clean.
     - C5 carries no `expect_fail`, as before. On C++ it now reads cannot-judge (the abort), not red.
     - The first crystal click and the ender's click now hop into reach first (`trtnear` relied on `FollowUnit`).
8. **guards: the Guard red** is A12, the FIXED behaviour (module defect 1), red on C++ by design. There is no swing refusal in its wire. No card change.

### Module and core notes (no card change)

- **Walkers walk home between legs.** At a leg's end an attacker walks back toward its summon spot at a walk until its next run: flameshocker 17:31:52.990 (37 s), horror 17:42:46.434 (`walk to -8498.6 921.5 … 49977 ms`). This is default movement the C++ does not stop. The rows (SX-WALK / D4) must match it or the C++ must be called wrong.
- **The escorts do not follow the horror on C++.** In the sw-horror run, 7a168a-168d stayed at the pallid point while the Patchwork Terror ran. Their only moves are pairs: `walk to <90 yd off> … 73 s`, then within 0.1 s `walk to -8500.8 925.1 … 1 ms` (wire 17:43:25.210 / .305, again at 17:43:31 and 17:43:40). F6 will stay red on C++. This needs a read of the escort follow in `PallidHorrorAI` before it is called a defect.
- **Guards cut legs short (A10).** Four guards 68 attacked the walker at 17:31:57.955 and stopped it 10 yd short. A4 is therefore a premise-gated read.
- **`.damage` starts the GM's swing** (core: `DealDamage` → `Attack`). Every card `.damage` is now sent only within 9.9 yd and under a melee hold.
- **Runner request:** a `click` with no service or out of range ends the run. An option to record the click and go on would let F8 and C5 stand before the Restore again.

### Points a lab run must prove first (this round)

1. The flameshocker pull: `sx hp hop=sent`, then `sx p client` before the first `run to`. The hop's `.go xyz` (z + 0.5) lands in reach as a player.
2. The horror chase: no lost selection, `sx fh hop=sent`, `sx p client`. The fear (H3) does not throw One out of the hold for good.
3. F9 `d=5` and H7 `d=50` with an unlisted Argent Dawn counted from 0.
4. A5's 7 yd and A4's 4 yd / 20 yd / 9 yd against the wire's `run to` lines. `sx a4f fight=false` on a leg no guard touched.
5. The Loot corpse has items. If it has none the run ends there, after its Restore, and the summon decays.
6. `.quest add 9292` / `9310` reads `[COMPLETE]`.
