# Fireworks Show card review (tc/fx-cards at 88cf33f3e, on tc/cards-new-way a7959a821), 2026-11-21

Scope: the two cards built by `test-cases/Fireworks-Show/fx_cards.py`: fx-show (Alliance, One: Setup, Off-minute, Stormwind,
Ironforge, Rut'theran, Booty Bay, Show, Stop, Restore) and fx-horde (Horde, Orko: Setup, Orgrimmar, Thunder Bluff, Undercity,
Restore), with the floor `fx_floor.tsv`.

It was checked against:
- SHEET.md, all sections, with the decisions in force over its defaults: rows equal the C++, no divergence accepted (D4 is open, not
  accepted); DECISIONS 5 (the rotation) comes with the rows package; other module defects are notes (the C++ judged as it is: the
  New Year bang and the cheers recorded, DECISIONS 4 and 8); the clock (DECISIONS 1): the card waits for the show's minute;
- the module at fork/1181dev (`go_cheer_speaker` on GO 180749: the minute 0-9 "event is active" branch with FIRE at 1 s, FIRE's zone
  to list lookup, a random point and one of 23 entries, `SummonGameObject` then `SetRespawnTime(0)` + `Delete()`, the reschedule in
  1-2 s; minute 10 second 0: CHEER at 1 s and FIRE cancelled; the bang at 00:10:30). It casts no spell;
- the core at fork/1181dev: `FireworksShow::Update` (no parent 34 / 38 / 41 / 42 active: a pass stops event 6), the game event
  timer (events 156-164 make a pass every 120 s at second :01, its phase fixed from the boot; `.event start/stop` do not move it),
  game_event 6 (hardcoded, so its own window never starts it), the `.event` replies (mangos_string 35, 586, 587, 588, 1130, 1131),
  the `.gps` reply (101: `Map: %u (%s) Zone: %u (%s) Area: ...`; `GetZoneId` is the position's), the visibility distance (250 yd on
  the continents: every list point is in view of its stand);
- the world rows at fork/1181dev: the 25 speakers of `game_event_gameobject` 6 (all entry 180749) and every static `gameobject`
  with an entry 1807xx within 300 yd of the stands;
- the runner: the wire tap (`go+ <entry> state <n> at <x> <y> [guid]`, one decimal; `go- <entry> [guid]`; `sound object <id> at
  <name> [guid]`), the judge (`without`, `when`, anchors, premises), `wait_for`, `until`, `effective_timeout` (600 s unless
  `--timeout`), the lease rules (`.event` is world-wide: refused on an attached world).

## Tool checks after the fixes

- `python -I test-cases/Fireworks-Show/fx_cards.py`: wrote 2 cards (4 new floor rows); `--check`: up to date.
- `trt.exe lint-cards test-cases/Fireworks-Show`: 2 cards, 2 clean, 0 errors (9 floor points checked).
- `trt-0.2.1-667b0e00d-b383b27b03\trt.exe play --dry` on both cards: "ok: the card resolves and is self-contained".
- `card-stages.toml` does not exist on the branch: nothing to mark.

## Verdict

| card | verdict |
|---|---|
| fx-show | **GO** after the fixes below |
| fx-horde | **GO** after the fixes below |

Both were **NO-GO as built**: finding 1 let S1 pass on a GM's sight, and fx-horde's Restore could outrun its step timeout (finding 6).

## Findings and fixes

1. **The hops were a GM's (both cards).** Each Tour city said `.gm on`, hopped, `.gm off`, and S1 read the speaker's `go+` from the
   hop on, so a GM's sight counted for a player's; the `.gm off` 2 s before the reading window could also stream GM-only objects in
   or out of it. SHEET 4: hop by `.go xyz`, judge with `.gm off`. Fix: `.gm off` in the Setup before its first hop; no GM toggle
   after it (`.go xyz`, `.event` and `.gps` need none). The Setup's no-speaker premise now reads from the hop (`g0`), as a player.
2. **A rerun after an aborted run could not start.** An event 6 left on (no parent) made the Setup a cannot judge, though the
   world is clean but for it. Fix: when event 6 alone is active (no 34 / 38 / 41 / 42 / 39) the Setup stops it (FALLBACK,
   `fx left6=yes`), judges that its speakers leave (S2, guarded), and the premise reads a second `.event info 6`. A parent's show
   stays a dirty world: cannot judge, the Restore leaves it.
3. **Thunder Bluff was recorded, not judged.** S1 holds whatever the speakers' zone (370473 is about 75 yd from the stand, 370458
   about 147 yd, inside 250). Fix: S1 judged; fx-horde's Setup hops onto both speakers' spots and reads `.gps` (the watch frame
   takes ` Zone: N `; S7 recorded); the Thunder Bluff window prints `fx tbz fire=yes|no|unknown`. `yes` (a speaker in 1638): F3,
   F6 judged as the other cities; `no` (both in Mulgore): no firework in 20 s (F8, the C++ as it is). Two floor points added.
4. **The Off-minute's stop could meet an event the pass had just stopped** (a pass in the about 2 s between the keeper's last
   read and `.event stop 6` answers "not active": G7 and S2 red). Fix: two keeper calls right before the stop (read, then
   start again if stopped); about 1 s of 120 s stays (point 7).
5. **The Show's minute-7 wait was too short:** 420 x 0.5 s = 210 s, but a Tour started at minute 1:00 ends near 3:15. Fix: max
   900 (450 s), step timeout 700.
6. **fx-horde's Restore wait outran its step:** `until trtwp` 140 x 2 s = 280 s against a 260 s timeout. Fix: max 70 (140 s, as
   its comment says; the pass comes within 120 s).
7. **The long waits against their steps:** Orgrimmar's wait for minute 1 can be 57 min plus the polls' round trips, over the 3500 s
   step. Fix: Orgrimmar max 1750 x 2 s, timeout 3900; Stormwind max 1500 x 2 s (49 min after the Off-minute), timeout 3700; the
   Setup's minute 12-55 wait max 210 x 5 s (16 min). Card timeouts 7040 s (fx-show) and 5220 s (fx-horde) hold the step sums.
8. **The header did not say how to run it.** The runner caps a card at 600 s unless `--timeout` is given. Fix: each header says
   `run it with --timeout <card timeout>`, the parents' dates (34 Jan 1-2, 38 Feb 8-9, 41 Jun 5-6, 42 Oct 1-2), the leftover
   stop, and that the lead is a player after the Setup's `.gm off`.

## The builder's deviations

- **The cheer text `sound object 857N at `: accepted.** benilla's object sound always carries its object, so the tap's line is
  `sound object <id> at <name> [guid]` and ` at ` is in every such line; only the speakers play 8571-8574 in reach of a stand.
  The exact name form (the entry for a GO) is the lab's to see (point 4).
- **F6 as a count of `go-` lines: accepted.** The wire pairs nothing per guid; the counted text is the 23 firework entries with a
  trailing space, so no other object adds a line (the static 1807xx objects near the stands, 180700, 180712, 180715, 180743-180778,
  180793, 180796-180799, are none of the 23). D4 stays OPEN (deleted at once on C++, about 1 s on rows).
- **The Tour as four steps; the Show/Stop cut moved: accepted.** A late city is cannot judge alone, and the cheer's anchor (the
  pass) and its window are now in one step.
- **Thunder Bluff recorded: fixed** (finding 3).
- **No clause for F5: accepted.** F5 (the rotation) is an E row: the tap prints no rotation and the 1.12 client has no object
  rotation call. DECISIONS 5 comes with the rows package; judging it needs a tap change first (a runner request), then a clause on
  the fixed behaviour, red on C++ with no `expect_fail`.

## Windows by hand

Nominal times from the card's waits; every bound below includes the `wait_for` poll lag (later, never earlier).
- **Setup:** `tz1`/`tz2` hold the hop, `.gps` 2.5 s and the record; `v34`..`v39`, `v6b` each 1.5 s around one reply; `lx..z0e` holds
  the leftover stop and its `go-`; `g0..z0e` holds the hop, the reads and the `fx left6=` guard; `z0..z0e` 3 s of no speaker.
- **Off-minute:** start at `o`, `event started 6` and the speaker within 3 s; `o1..o2` about 35 s of no firework; the stop at `o2`,
  its reply and `go-` within 3 s, `oe` at +3.5 s; `i6`, `i39` reads after.
- **Stormwind / Orgrimmar:** `t` the start; T2's anchor the first `go+ 180749` after `t`, the firework 0.5-3.5 s after it, no
  cheer 5 s; the reading window `tc1..tc1e` (20 s keeper) holds the gate line, T4 >= 8, F6 >= 6, F1, F3/F4, the stops record.
- **Ironforge, Rut'theran, Booty Bay, Undercity, Thunder Bluff:** S1 from the hop; the reading opens 8-14 s after it, so the static
  objects' creates fall before F1's window; the Thunder Bluff guard prints inside its window.
- **Show:** `b0..b0e` the boundary record; the start at `sh` about 8 s after the boundary; S1, T2, no cheer as above.
- **Stop:** `a` = the pass's `go-` (within 135 s of `r`: the pass is at 8:01 or 9:01); `q..qe` a+3..a+13; the restart at
  a+17; `rs..rs2` S1, `rs2..rs3` T4. The guards print on the Lua clock `trtA` (set by the `ph0` read right after `a`), each
  inside the window of the clause it guards, since a `when` is read only in its clause's own window: `ph1` at a+58 inside the odd
  cheer window a+55..a+62; `ph2` at a+64 inside the odd T5 forbid a+62..`a2`; `ph3` at a+117 inside the even cheer window
  a+115..a+122 (C3; an earlier shape guarded the even clause by `ph1` at a+58, outside its window, so it was never asked);
  `a2` = the next pass at a+120.
- **Restore:** `r0..r0e` the read, the wait (fx-horde) and the stop with its guards printed inside; `r1`, `r2` the re-reads;
  `rq..rqe` 10 s of no speaker or firework.

## Rows

- `expect_fail` on i3 and w1, naming R1 (`fx-rows`, 5502801-5502899, not written) and FX-C1 / FX-C2: fx-show **Stormwind, Ironforge,
  Rut'theran, Booty Bay, Show, Stop**; fx-horde **Orgrimmar, Thunder Bluff, Undercity**. A rows world spawns the speakers (the
  event's object rows) but no firework or cheer, so each reads red on a firework clause. Thunder Bluff with `fire=no` passes on
  rows, which is plain PASSED (allowed).
- Setup, Off-minute and Restore are green on rows: the event, its replies, the speakers' `go+`/`go-` and the pass are the core's.
- The only `wait_for` lines are the speakers' `go- 180749` at a pass, made by the core on both modes: no rows run stops early.

## Setup and Restore

- Setup: `.gm on`, the Lua, `.god on`, `.gm off`, (fx-horde: the two Thunder Bluff spots and `.gps`), one hop to the first stand,
  the six event reads, the leftover stop, no speaker. The shortest legal way; nothing judged is a GM's sight.
- Restore: `.event info 6`; on a clean world the show still on is stopped (fx-horde first waits up to 140 s for the core's own
  pass, G3), read again, stopped once more if it stuck, 10 s of no speaker or firework. The fireworks delete themselves (C++) and
  the speakers leave with the event; nothing the card made outlives it. A dirty world is left as found.
- Event 6's own window never starts it (hardcoded); the core starts it only under a parent in minutes 0-9 of night hours, and with
  no parent its pass stops it within 120 s. On a parent's date the Setup is cannot judge.

## RUN WITH / NOT WITH

Each card **alone on its world** for game_event 6 (`.event start 6` and the pass are world-wide). fx-show is **not with**
fx-horde, and neither runs with a card that starts 6, 34, 38, 39, 41 or 42. Only on i1 (C++) and i3 (rows); the lease refuses
`.event` on an attached world. Run with `--timeout 7040` (fx-show) / `--timeout 5220` (fx-horde); not between 02:00 and 03:00
(event 152), not on the parents' dates.

## Points a lab run must prove first

1. SHEET 6.1, the pass phase of each world (fixed from its boot): on an even-phase world C1, C2 and T5 are n/a every run (the cheer
   races the 10:01 pass, C3 recorded). If i1 is even, the cheer is never judged there until the world restarts.
2. SHEET 7.1: a firework created and deleted in one tick reaches the client as a `go+` (and a `go-`); else every firework clause
   on C++ is red.
3. SHEET 6.3: the client's minute lags the server's by under 30 s (the gates and the 90 s phase threshold rest on it).
4. SHEET 7.3: the cheer's line reads `sound object 857N at 180749 [...]`.
5. SHEET 6.2: the zones `.gps` gives on the two Thunder Bluff spots (and the `fx tbz` line); Stormwind's 363921 stays unread.
6. The positions on the list to one decimal (F3/F4), and the `.event info` / `.gps` reply forms as quoted.
7. The Off-minute keeps about a 1-in-120 chance that a pass lands between the last read and the stop: a red G7 there is the race,
   rerun once.

## Review of the Toasting Goblets cards (2026-11-23)

Cards: fx-goblets and fx-goblets-off, checked against SHEET 10 and the gaps checklist. The core read is fork/1181dev 9f351f570.
Both cards pass after the fixes below. fx-show and fx-horde are byte-identical.

### What changed

1. **TG21 is judged now, on every world.**
   - The rule is the same "exactly one driver" invariant as Westfall's W6.
   - The `Driven by:` line of `.event 39` must come exactly once, and a Lua frame prints `fx w6 39=one driver`.
   - The old header said this core prints no such line. That was wrong: 9f351f570 prints it (`Commands.cpp:13010-13015`).
2. **The clock is the server's, to the second.** It comes from `Server Time:` in `.server info` (a player command).
   - The card syncs in the Setup and again before the show's minutes, the goblets' window and the stop.
   - TG4 is read 17:10:30-17:19:30, TG3 18:00:30-18:09:30, TG1 18:09:55-18:12:10, TG2 18:20:55-18:23:10 and TG13/14 at 18:24, all as the SHEET has them.
   - TG22's anchors are the server's 18:10:00 and 18:21:00.
   - fx-goblets-off now places the next hh:10:00 on the server clock (`tgoff`, never 02:10). It reads 10:30-12:30 exactly.
3. **TG8 and TG9 are read by guid.** The old header claimed the wire prints a runtime guid. That was wrong.
   - A gameobject spawn's wire guid is `0xf110` + entry + db guid, so goblet 387569 is `[0xf11002c21205e9f1]`.
   - TG8 is `go- 180754 [0xf11002c21205e9f1]` within 3 s of the click.
   - TG9 is a line of that guid at the `go-` + 115-130 s.
   - TG1 and TG2 also want the stand's goblet among the units they count.
4. **The kiss.**
   - With GM off, the click selects the Reveler, so `DoEmote('KISS')` names it. The kiss line records the target's name.
   - TG13's positive is now within 3 s of a mark set at the kiss, as the SHEET says. EventAI 1569402 casts 25947 on emote 58 with no delay.
   - The negative forbids the 4 s after the kiss.
5. **The gossip.** `GetGossipText()` keeps the last window's text after the window closes, so a stale text could pass.
   - `tggossip` now answers `closed` unless `GossipFrame` is visible, and TG14 wants `kiss` / `none` from an open frame.
   - `no_service = "continue"` stays. A Reveler with no gossip then fails TG14 red instead of stopping the run. It is not made a premise, because the gossip is TG14's own subject and a premise would void TG4 or TG3 in the same step.
6. **SHEET 10.8 is corrected:** `.event info <id>` is refused (the form is `.event <id>`). TG21 is judged as above, and the clock is the server's.

### Doubts

- **Clock.** There is no sanctioned time shift. fx-goblets stays under the lab’s overlay of 38. That overlay is the card's only global state, and its header names it.
- **Waits.** fx-goblets-off waits for the next hh:10. Start it at hh:00-hh:08 and the whole card takes about 13 min.
- **`depends`** lists no `rows:<stamp>`. That is fine for now. Add 39's schedule row stamp when it ships.

### Checklist notes

- **Q1:** every claim can fall: a missing guid line, a second `Driven by:` line, a bad driver, a closed gossip, a late Infatuation.
- **Q4:** the mode is not proven, by design. The driver line records it.
- **Q6:** the windows run in server seconds. TG9 is anchored on the goblet's own `go-`.
- **Q12:** One (Alliance) at the Stormwind stand.

### Run windows

| card | start (the world's local clock) | length | world | overlay | state |
|---|---|---|---|---|---|
| fx-goblets | 17:08:00-17:15:59 | ≈ 77 min | i1 (C++), i3 (rows); i2 for i1 if busy | the lab’s overlay of event 38, 17:05-18:30 on the run day, applied and restored by the lab | alone on its world for event 38; not with fx-show / fx-horde / fx-goblets-off |
| fx-goblets-off | any time but 01:09:01-02:59:59; best hh:00-hh:08 | 13-64 min | any world with 34, 38 and 6 not active | none | none; not with fx-goblets on the same world |

**Left open for the first runs:**
- the `Server Time:` line as benilla's CHAT_MSG_SYSTEM delivers it;
- `GossipFrame:IsVisible()` while the Reveler's menu is open.

### The stop cheer no longer reads the client clock (fx-show)

- **Defect:** the Stop step guessed the pass phase (odd or even) from the client's `GetGameTime` minute change and armed a cheer
  clause and a forbid per phase. The client's sub-minute phase differs from the server's by up to a minute (it takes only the
  minute at login and at each map change), so any lead over 27 s read the even phase as odd and judged an empty window.
- **Fix:** one cheer clause with no phase guard, `sound object 857[1-4] at`, anchored on the pass's `go- 180749` (`after r`,
  `anchor_plus` 50, `before a2`): the odd phase's cheer (about a+57 s) and the even phase's (about a+115 s, before the pass at
  a+120 s) both land in it, the restart's opening cheer (a+17 s) does not. The forbid of a firework after the cheer is anchored
  on the cheer itself (`sound object 857`, `after rs3`, +0.5 s, `before a2`). `trtph` stays as recorded lines (`ph0`, `ph3`);
  no clause reads them.
- **Checked** against four runs (i2 and i3, two evenings): in each, one cheer burst in the window and no firework after it.
- fx-horde has no phase-guarded clause and is unchanged; so are fx-goblets and fx-goblets-off.

