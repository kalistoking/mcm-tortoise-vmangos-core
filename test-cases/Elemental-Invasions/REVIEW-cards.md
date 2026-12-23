# Elemental Invasions card review (tc/ei-cards at 0c532eb71, rebased on tc/cards-new-way a7fe1b55b), 2026-11-21

Scope: the eight cards built by `test-cases/Elemental-Invasions/ei_cards.py`: the four rift cards ei-fire-rift, ei-air-rift,
ei-earth-rift, ei-water-rift (Setup, Start, Fight, Kill, Threshold, Restore) and the four boss cards ei-charr, ei-windreaver,
ei-avalanchion, ei-tempestria (Setup, Spawn, Guards, Fight, Death, Loot, Restore).

It was checked against:
- SHEET.md, all sections, with the decisions in force over its defaults: rows equal the C++, no divergence accepted (the D rows
  the SHEET calls "accepted" are open, EI-RANDPOINT their core request); module defects are notes; every window holds the C++'s
  range plus the rows tick, never widened for a rows-only form;
- the module at fork/1181dev (`event_elemental_invasions.cpp`): the rift AI (`DoSpawn`: the summon at the rift's own position,
  `TEMPSUMMON_TIMED_OR_DEAD_DESPAWN` 2 h, the 20-try `GetWalkRandomPosition` point used only for `SetHomePosition`,
  `MoveRandom(true, 30)`, `SetCorpseDelay(5 min)`; `UpdateAI`: 500 ms then 70 s, inactive event or wrong zone returns, the bump
  at kills >= 50 or the hour, `min(3 + stage - 1, 6)` slots, a slot refilled only when its guid is not found), `npc_invaderAI`
  (the Reset timers, no timer runs without a victim, the range gates and the CAST_OK re-arms), `JustDied` (kills + 1 only while
  the element's event runs);
- the core at fork/1181dev: `Player::SetGMVisible` (Player.cpp:3518-3546: `.gm visible off` calls `SetGameMaster(true)`, and
  `.gm visible on` does not turn GM off), `HandleVariableCommand` (the read and set replies; 0 means read; the in-memory map the
  module reads every tick), the `.event` replies (mangos_string 587, 588, 1130, 1131, 1600), `GameEventMgr` start/stop (the
  event's creatures and objects leave the map at stop, corpses included), `HandleRespawnCommand` (a selected dead unit only; no
  resolvable selection: `RespawnDo` over the visibility range, which reaches a decayed creature too), `HandleNpcDeleteCommand`
  (a temporary summon is unsummoned, no DB write), `HandleGPSCommand` and `.die` / `.damage` (the selection),
  `CreatureAI::DoSpellsListCasts` (timers only in combat, reset at combat stop, a ready spell waits while another is cast,
  one cast per update);
- the world rows on 1181dev `sql/`: `creature_spells` 144610 / 144540 / 144640 / 144570 (every first and repeat delay equals the
  generator's `bspells`), `spell_template.castingTimeIndex` through `SpellCastTimes.dbc`, the `creature` rows of the bosses and
  guards (guards `spawn_flags` 1, wander 10 / 15 / 5 / 0, respawn 604800; bosses respawn 999999999, waypoints);
- the runner (read only): wire.rs line formats (`target`, `attack start`, `spell`, `seen`, `gone`, `go+`, `go-`), card.rs clause
  semantics (`anchor_on`, `when`, `within` cut at the step end); benilla's `TargetByName` (the nearest of the name, dead or alive)
  and `ClearTarget` (deselects through the select commit);
- the models (Turtlhu, Snowball, Kazzak, Bloody Coins, Pompa generators and reviews) and `test-cases/README.md`.

## Tool checks after the fixes

- `python -I test-cases/Elemental-Invasions/ei_cards.py`: wrote 8 cards; `--check`: up to date.
- `trt.exe lint-cards test-cases/Elemental-Invasions`: 8 cards, 8 clean, 0 errors (12 floor points checked).
- `trt-0.2.1-667b0e00d-b383b27b03\trt.exe play --dry` on each of the eight cards: "ok: the card resolves and is self-contained".
- `card-stages.toml` does not exist on the branch: nothing to mark.

## Verdict

| card | verdict |
|---|---|
| ei-fire-rift, ei-air-rift, ei-earth-rift, ei-water-rift | **GO** after the fixes below |
| ei-charr, ei-windreaver, ei-avalanchion, ei-tempestria | **GO** after the fixes below |

All eight were **NO-GO as built**: finding 1 alone made every Fight unjudgeable (rift) or stopped the timeline (boss).

## Findings and fixes

1. **One stayed a GM from the Setup to the end (all eight cards).** `.gm visible off` is `SetGMVisible(false)`, which calls
   `SetGameMaster(true)`; `.gm visible on` makes him visible but leaves GM on. A GM is no creature's enemy: no invader or boss
   takes him up, and the client's `TargetNearestEnemy` finds none. So the rift Fight's pull never came (Fight, Kill, Threshold
   to cannot judge on C++), the boss Fight's `wait_for attack start` timed out and stopped the run, and the Guards' TAB picks
   found nothing. Fix: no `.gm visible` line anywhere. The Setup hops and reads its absence premise with One no GM (`.gm off`,
   2 s), then says `.gm on` at its end; the Fight arms the clock, sets `pm` and only then says `.gm off` (2 s) and picks as a
   player; the rift Restore starts with `.gm off`, the boss Restore with `.gm on` and ends with `.gm off`.
2. **The line prefix was Kazzak's** (`kz ` in every Lua return and clause). Fix: `ei ` throughout.
3. **The anchors matched bots.** `target <inv> -> player` and `attack start by <boss> on player` also match `player-NN`. Fix: both
   end in `player [`.
4. **R3 judged the wrong thing.** The C++ summons the invader at the rift's own position and wanders it within 30 yd of that point;
   the point more than 15 yd away is only its home (`SetHomePosition`, where an evade walks it). The builder's "more than 8 yd,
   2.5 s after the creation" could go red on the C++ (a walk of a few seconds). Fix: `ei r3 ok=` is "within 32 yd of the nearest
   rift" (30 yd wander + 2 yd), the distance recorded; the Start picks by name (One is a GM there). **The SHEET's R3 row ("a random
   walkable point more than 15 yd") and EI-RANDPOINT's wording should be corrected**: EI-RANDPOINT only feeds the home point (D5).
5. **Boss cast bars were assumed and two were wrong.** From `castingTimeIndex` and `SpellCastTimes.dbc`: Flame Buffet 9574 2.2 s
   (Charr was 0: every Flame Buffet window too narrow on both modes), Frostbolt 23102 1 s (Tempestria was 3: windows wider than
   the C++), Chain Lightning, Enveloping Winds and Boulder 2 s (air and earth right), every other boss spell instant. Fix: cast
   2.2 / 2 / 2 / 1. The bar is added to every spell of the list, since a ready instant waits out another's bar
   (`IsNonMeleeSpellCasted` → continue).
6. **The Guards' picks.** With One a GM (finding 1) TAB finds no guard, and `TargetByName` takes the nearest of the name, dead or
   alive, so after the first `.die` the corpse is the pick. Fix: each guard is picked by name with a health check; when the nearest
   of the name is a corpse One is no GM for a TAB pick of at most 6 s (TAB skips corpses), then `.gm on` again before the `.die`
   (`ei gpick=name|tab` recorded). The aiinfo pick is by name (all guards alive then).
7. **The boss Restore left guards dead for 7 days.** A guard's corpse decays 300 s after its `.die` (normal rank); the Restore came
   220-450 s later, so a decayed guard could not be picked and kept its saved respawn: the next run's `seen <guard> min N` red.
   The name loop could also stick on a respawned living guard. Fix: GM on; the boss's corpse respawned where it lies; the hop back
   to the stand (the guards died near their spawns, all within about 8 yd of the boss's spawn); `ClearTarget()` and `.respawn`
   with no selection (`RespawnDo` over the visibility range respawns every dead creature in sight, a decayed one too, and clears
   its saved respawn); the name loop kept as a second net (`ei rg n=` recorded). The guarded `gone <guard>` became
   `gone <guard> min <guards>` within 3 s of the stop, unguarded (respawned or not, the event's creatures leave the map in sight).
8. **The I6 forbid read 3.6 s of natural despawns.** `forbid gone <inv>` from `x` to `xe` also caught a corpse's 5 min decay or an
   invader of a neighbouring rift walking out of sight (the stand is 30-80 yd from three rifts, visibility 90 yd). Fix: within 1.5 s
   of `x`, the stop's own removal.
9. **The generator had mixed line ends** (244 CRLF of 897 lines). Fix: LF only, written with `newline=''`.
10. **The headers and setup reasons** said "invisible to creatures", the old R3, the assumed bars and the old Restore. Fix: all
    rewritten to the cards as they are now; the rift header names what the Restore leaves (finding R-L below).

## The builder's deviations

- `.gm visible off` before the start: **fixed** (finding 1); the intent (no early pull) is kept with `.gm on` from the Setup's end
  to the Fight's `.gm off`. A GM is sent every new spawn a player is, so the Start's and Spawn's presence reads hold; the one
  absence read (no rift / boss at the stand) is made with One no GM, as the SHEET's lesson wants.
- R3 > 8 yd: **fixed** (finding 4).
- Per-unit spell counts dropped: **accepted**. The windows hang on the first puller's target line; any later puller's timers start at
  its own pull, after the anchor, so a second invader can only add casts to a minimum and can never break a lower-bound forbid.
- Assumed cast bars: **fixed** (finding 5).
- R4's corpse part a count bound: **accepted** (a corpse holds its slot for 5 min, so the refill is the new stage-2 slot; a distance
  check needs the guid of a slot, which no line names).
- The boss Restore picking guards by name: **fixed** (finding 7).
- No `.god off`: **accepted** (the lint allows it only on a card about One's death; god mode stays as in every card).
- The kill threshold: **accepted**. One real counted kill (`ei kc ok=yes`), then `.variable <kills> 49` only when that read was + 1,
  then one more real kill; `.variable` writes the in-memory map the rift's `UpdateAI` reads every tick (`GetSavedVariable`), so the
  next tick sees 50. The FALLBACK is named and the count is in `ei th set=` and `ei tn dies=2 fb=`.

## Windows by hand

Every window's marks are in its own step; every Lua read is printed before its end mark (the renderer's 1 s margin and the
`lread` wait); every expected text is a substring of a line an action in its window prints (checked against each return string
after the prefix change: `ei kd dies=1 `, `ei tn dies=2 `, `ei dd dies=1 ` match `dies=N fb=...`; `ei var <id>=<n> end` is
`trtvar`'s form; `ei r3 ok=yes` is `trtr3`'s). No step has a chat forbid; the Restores end with a `.gps` probe anyway.

Rift Fight (anchor `target <inv> -> player [` after `pm`; no timer runs before the victim, so the C++ range counts from the pull;
first window = C++ hi + one tick + 0.5 s, repeats at the cumulative upper edge; the step holds 36 s from the client clock):
fire Fire Shield 2.1 / 10.1 / 18.1, Blast Wave 6.8 / 24.8 (none before 0.7); air Whirlwind 2.3 / 14.3 (Lightning Shield and
15576 recorded); earth Knockdown 2.3 / 17.3, Earth Shock 6.8 / 19.8 (none before 2.7); water Chilled 6.8 / 14.8 / 22.8 (none
before 1.7), Frost Shock 6.8 / 21.8 (none before 2.7). All inside the 36 s hold.

Boss Fight (anchor `attack start by <boss> on player [` after `pm`, which is set right before the `.gm off` the `wait_for` waits on;
first window = init max + 1.35 s + bar, repeats + repeat max + 1.35 + bar, a forbid to init min - 0.3; the hold 52 s from the
client clock, the last window 46.65 s): Charr 9574 15.55 / 31.1 / 46.65 (!7.7), 15285 13.55 / 37.1 (!5.7); Windreaver 23106
15.35 / 30.7 / 46.05 (!7.7), 23103 13.35 / 40.7 (!5.7), 23105 19.35 / 42.7 (!9.7), 23104 11.35 / 22.7 / 34.05 / 45.4 (!5.7);
Avalanchion 6524 15.35 / 33.7 (!7.7), 5568 15.35 / 30.7 / 46.05 (!7.7), 23392 13.35 / 36.7 (!5.7); Tempestria 22746 14.35 / 34.7
(!7.7), 14907 12.35 / 34.7 (!5.7), 23102 8.35 / 18.7 / 29.05 / 39.4 (!3.7), 10987 16.35 / 32.7 (!9.7). The spell-list timers run
only in combat and reset at combat stop, so the boss's own attack line is the right zero.

Start: `event started <ev>` (1130's form), `go+ <rift>` and `seen <inv> min 3` within 3 s of `sm` (the GO at once, the first tick
0.5 s after its AI starts, 3 slots at stage 1). Threshold: `seen <inv>` within 72 s of `d2` (the until's own mark at the 50th
death; every rift ticks within 70 s and the first tick after the death bumps), max 2 per rift. Restore: `go- <rift>` within 3 s
of `x`; the stage reads 1, the kills 0 or not found. Boss Spawn: `seen <boss>`, `seen <guard> min N` within 3 s; the yell in
-0.5..3.5 s of the send stamp (the air emote recorded only: an emote's range is short at 35 yd). Death: the "X dies." line only,
the death text in -0.5..2.5 s of it (judged for air too: One is in melee), the stage 6.

## Rows

- The rift cards keep `expect_fail` on i3 and w1 for **Start, Fight, Kill, Threshold** (naming R1 and EI-RANDPOINT): a rows world
  spawns the rift (the event's `game_event_gameobject` rows) but has no rift AI, so no invader comes; each of those steps either
  fails a clause (`seen <inv> min 3`, R3) or falls to cannot judge on a premise (`ei p client`, `ei kg ok=true`, `ei th set=true`).
  No `wait_for` is in a rift card, so no rows run stops early. Setup and Restore cannot go red on rows: `.event start` / `.event
  stop` and the rift's `go+` / `go-` happen on both; the leftover's I4 clause is guarded on `ei die=sent` (n/a with no invader); the
  kill row is 0 or not found, so the bump branch is skipped; `.npc delete` finds nothing and ends after 4 misses.
- The boss cards carry **no** `expect_fail`, and that is right: the bosses' `creature_spells` lists and EventAI rows exist on
  1181dev and run on both modes (no boss script in the module); the guards are invaders, `npc_invaderAI` on C++ and AggressorAI on
  rows, but they are killed by `.die` under GM and never fight; the only `wait_for` (the boss's attack start) comes on both modes.
- D1, D4, D6 and EI-RANDPOINT stay open with R1; nothing here accepts a divergence.

## Setup and Restore

- Setup: `.gm on`, the helpers, `.god on`, `.gm off` 2 s, one hop to the stand, the stage (and kill) premise, `.gm on`. The
  shortest legal way; nothing judged is a GM act.
- Rift Restore: the kills to 0 by the module's own bump (stage 1, kills 50, the next tick), the stop, stage 1, one leftover `.die`
  (I4), every invader and corpse in sight `.npc delete`d (summons: no DB write), the reads, the auras. **R-L: what it leaves**:
  invaders out of One's sight (the other rifts' summons and the bump's new slots) live until their 2 h despawn or their grid's
  unload; they hold no counter, and a rerun's new rift objects fill new slots, so the rerun's Setup and Start are not touched.
  Now named in the card header.
- Boss Restore: finding 7. The stage to 1 after the stop, the looted item dropped by the bag difference, the auras, GM off.

## RUN WITH / NOT WITH

Each card **alone on its world** for its global state: game_event 68+n or 72+n (one game event per world) and the element's stage
and kill variables (one row per world, read every tick by every rift). A rift card is **not with** the same element's boss card:
they share the stage variable (the boss card reads 6 after its death and sets 1; the rift card reads and bumps it). Cards of
different elements share nothing (other events, other variables, other zones) and may run side by side.

## Points a lab run must prove first

1. SHEET 6.2: the `variables` rows 30008-30015 on each world (the base SQL carries stage 5 for 30008-30011 in a world-DB artifact; a
   characters DB seeded from it would fail the Setup premise, honestly).
2. SHEET 6.4 after the first boss run: no `creature_respawn` row for the guard and boss guids, i.e. benilla's `ClearTarget()`
   reaches the server so the unselected `.respawn` ran (`ei rg n=` says how much the second net did).
3. (Replaced 2026-11-21, see below: the TAB pick is gone.) The Guards' pick from the boss's spot: `ei gbN hop=sent d=` with d of
   32 or more for every guard after the first, and `ei gd dies=N end` with N the guard count.
4. The boss still in sight for the Fight's name pick after the Spawn and Guards (about 40-60 s of its waypoint walk); a miss is a
   cannot judge on `ei p client`, not a red.
5. The texts and emotes (benilla, unverified) and the `.variable` reply forms, as every quote says.
6. Do not run between 02:00 and 03:00 (event 152).

## Second fix round, 2026-11-21 (tc/ei-fix2 from tc/cards-new-way 452f43749)

Runs read: i1-20261121-170052 (ei-fire-rift), i1-20261121-171054 (ei-charr), cards b40264d39; the i3 round 23 and i1 round 22
folders of `231-to-trt-r14.md`. Kept from 27205028d (checked in the generator): `.gm visible on` once in the Setup, the start
windows `after="sm"` of 10 s.

1. **"The rift is never on the wire"**: not so. The fire-rift run has `go+ 179666` for every spawn, wire 17:03:00.416 (lines
   794-801), 3.8 s after `sm` (17:02:56.6), together with `event started 68` and the invaders: the server answered late, and
   the 3 s windows of b40264d39 closed before it (verdict: Start "chat has 0× event started 68 in a 3 s window"). Every other rift
   run shows the rift within 0.1 s of the start. The 10 s windows of 27205028d cover it; the stand needs no change. The
   Start's pick of the first invader now waits up to 8 s (was 6 s), so a late answer still leaves time for it.
2. **The guards' pick**: ei-charr lua 17:13:15 `ei gpick=tab`, 17:13:24 `ei gh2 hop=none`, `ei die=none`, 17:13:44 `ei gd
   dies=1 end`. Causes: (a) TargetByName takes the nearest of the name, dead or alive (benilla), so after the first `.die` One
   stands on a corpse; (b) TargetNearestEnemy ranks the units on screen and skips the recently tabbed ones, so it depends on the
   camera: trt.log shows it cycling the boss and native 6521 only; (c) guard 0xf13000387c00e3cb was dead from the start (wire
   17:12:55.9 `seen 14460 hp 0/2956`), left by the aborted round 22 run with a saved respawn of 7 days. Fix: the TAB pick is
   gone. Before each guard, One (a GM) selects the boss by name, `.gps`es it every 3 s until it stands 32 yd or more from every
   guard corpse the card made (kept in `trtCx` by a `.gps` on each corpse; at most 60 s, `ei gbN hop=sent d=` records it) and
   hops onto its spot; the guards walk in the boss's formation within 16 yd of it, so the nearest guard of the name is a living
   one; then the name pick, the hop, `.die`. The Spawn step says `.respawn` with no selection (ClearTarget sends selection 0 in
   benilla a2e0c9c32), so a guard or boss an aborted run left dead is alive again. The Restore hops to each kept corpse and says
   `.respawn` with no selection there (the guards die along the path, maybe out of sight of the stand), then the stand's net as
   before. `hop_to` hops only onto a living selection. Guards timeout 60 + 95 s per guard; the boss cards' estimate 480 s.
3. **Restore I6** (wire 17:08:43.959 `gone 14460 [0xf13000387c7a1696]`, 1.2 s after the stop): not the stop. The module keeps
   no list of its summons and has no stop hook; GameEventMgr unspawns only the event's DB rows (the rifts' `go-` at 17:08:42.777);
   a TEMPSUMMON_TIMED_OR_DEAD_DESPAWN summon has no despawn on its summoner's removal; the rows package despawns only its
   trigger. That invader stood about 250 yd from One (One at -7053 -1263, it at -7279 -1154 walking to -7296 -1169), at the edge
   of sight: it was `seen` at 17:04:16 and `gone` at 17:05:00 the same way, and other far units came in at 17:08:37 with it. The
   clause read a walk out of sight. Fix: before the stop a living invader within 30 yd (CheckInteractDistance 4) is selected
   (`ei i6 pre=`); 4 s after the stop `ei i6 kept=true` reads it still the client's target (a removed unit clears it), guarded on
   `pre=true`. No `gone` line is read.
4. **The pull and the fights**: the rift Fight's cannot-judge (`ei p client` 0×) and the boss Fight's abort (`wait_for` with no
   `attack start`) were One invisible (V21 visible=false); 27205028d fixes it, and with the hop One stands on the unit at the
   `.gm off`, inside its aggro radius. The round 22/23 "swing refused: range" came from cards without the hop (b40264d39 added
   it); the Kill and Threshold passed in i1-20261121-170052 (`ei kg ok=true`, `ei th set=true`). The re-pick inside the Kill and
   Threshold loops and `pick_acts` no longer lean on TAB alone: `trtpick` alternates TargetByName (a frame later, alive checked)
   and TargetNearestEnemy. The windows are unchanged (each is the C++'s or the rows' own); every `.die` stands on its unit, so
   its dies-line is in range; the counts (kills + 1, the threshold 49 -> 50, guard dies-lines = guard count) hold with the pick.
5. **Other card faults**: (c) of item 2 is the only one: a run that aborts before the Restore leaves dead guards for the next;
   the Spawn's `.respawn` heals it. Module faults: none new.

**Rows (R1) applied**: the ei-rows package (update 20261118850000, ids 5502601-5502699) is on i3 and w1 now. Its README's Cards
section: the rift cards' Start, Fight, Kill and Threshold lose their `expect_fail` on i3 and w1 (the rift's trigger, the
invaders' EventAI, the kill count, the stage are rows); the `expect_fail` is lifted on all four rift cards. The bridge it names
stays: the invader's random home (EI-RANDPOINT) is kept at the rift on the rows; no clause judges the home, so no step stays red
for it. Lightning Shield (Air) is recorded only on both modes (module defect 2). `depends` of all eight cards now names
`core:sql/database_updates/world/20261118850000_world.sql` (the boss cards too: their guards are invaders and run its EventAI on
a rows world). The sections "Rows" and KNOWN FAILS above are superseded by this; the card headers say it. Core batch 6 is on all
five worlds.

**Tool checks**: `python -I ei_cards.py` wrote 8, `--check` up to date; `trt lint-cards` 8 clean, 0 errors; `trt play --dry`
ok on all eight.

**A lab run must prove first**: (1) the Spawn's unselected `.respawn` (`ei sc clear`) reaches the server: a guard dead at the
start (`seen 14460 hp 0/`) comes back alive; (2) the guard pick: `ei gbN hop=sent d=` with d >= 32 for guards 2-N, inside 60 s
for Tempestria (the slowest walker), and `ei gd dies=N end`; (3) `ei i6 pre=true` (an invader within 30 yd at the stop) on both
modes; (4) the Restore's `ei rxN respawn=sent` and no `creature_respawn` row left for the guards (SHEET 6.4).
