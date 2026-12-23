# REVIEW: bm-instance IN4, the undermap fall read at the landing (c6c9638bd, tc/bm-in4)

Reviewer: separate Opus, 2026-11-08. Range `ac5ee24fd..c6c9638bd` (1 commit). Purpose: REVIEW-bm2 C3 (`<wow>/source/tw-bm2/REVIEW-bm2.md`).
I read the code, the core on `fork/1181dev` (c0885c893), the r217 runs, the lab-w1/lab-w2 server logs, and the WorldSafeLocs.dbc copies.
I did not use MySQL or the lab.

## Verdict: GO with conditions (C1-C4)

The card reads what C3 asked for: the map, the place, the half and alive, with the console line only as support. C1 blocks
the BM2 package (ecc873f73 + bm-rows-r2), not this card. Fix C2 and C3 before the card's next run. C4 gates the rows run.

## 1. The graveyard question

- **The data.** `sql/base/tw_world_game_graveyard_zone.sql:40` has `(945,2366,0)` and `(945,5204,0)`.
  `sql/database_updates/world/20260803161618_world.sql:33` deletes the whole table and re-inserts it with the ids renumbered to
  the 174-row WorldSafeLocs.dbc, including `(145,1941,0)`, `(145,2366,0)` and `(145,5204,0)`, plus world_safe_locs_facing `(145, 4.9)`.
  All four dbc copies on the PC (`tortoise-wow_AIBot/server/data`, `backup/server/data`, the Capybara v1181 client, `data - pro 1.18.2_7272`)
  have 174 rows with max id 174. 145 is "Caverns of Time", map 1, -8453.4 -4690.7 -202.9. There is no 945.
  `LoadGraveyardZones` (`ObjectMgr.cpp:5316-5320`) skips a row whose id is not in the dbc and logs
  "has record for not existing graveyard". The base list has 150 rows on 95 ids above 174, so a world running the base list would log
  about 150 such lines at startup.
- **All five lab worlds carry the renumbered list.**
  - i1 (C++): direct proof. r217 `i1-20261107-182652/bm-instance...183817` `wire.log:2053` shows
    `seen player hp 250000/500000 at -8453.4 -4690.7`, and the `.gps` shows `Map: 1 (Kalimdor) Zone: 1941`, X -8453.400391.
  - i3 (rows): a grave was found, because a far transfer happened (see r217 below).
  - i1, i2, i3 startup (`console.log` of each r217 run): the only graveyard errors are the two subzone lines (5180, 2041). Both lists
    contain those two. There is no "not existing graveyard" line.
  - w1 and w2: every `server_*.log` in `<wow>\lab-w1\logs` (since 10-27) and `<wow>\lab-w2\logs` (since 10-29) has the same two
    subzone lines and no "not existing graveyard" line. Their `DataDir` is `<wow>/source/tortoise-wow_AIBot/server/data` (dbc with 145).
  - Only i1's row is directly proven. For i2, w1 and w2 the proof is indirect: no id is missing, so the 9xx list is absent. I ran no SELECT.
- **With no valid graveyard the player falls forever.** `Player::RepopAtGraveyard` (`Player.cpp:6464`) gets `ClosestGrave == nullptr`
  from `GetClosestGraveYard` (`ObjectMgr.cpp:5362-5363`, an empty bounds for the zone). For a living player, `Player.cpp:6519-6525`
  only teleports `if (ClosestGrave)`. There is no else branch, no homebind and no kill. The client keeps falling, and every movement packet below
  `ZFelldownLimit` runs `MovementHandler.cpp:1143-1170` again: a further halving (`GetHealth() / 2`, so it bottoms out at 1 HP
  and never kills), another `[UNDERMAP/Teleport]` line and another failed repop. Antiundermap1 (`:1125-1139`) does not save him:
  `GetHeight` below the whole map finds no floor, and neither r217 run logged a plain `[UNDERMAP]`.
  On such a world the module's -281 check (C++) and 269001 (rows) were the only rescue, because both only act when no teleport is
  pending. **Dropping them is unsafe there, so C1 is a blocking condition on BM2.**
- **r217 i3 (rows) read the entrance on 269 because the rows check overwrote the core's destination.** The check did not shadow it.
  In `i3-20261107-182652/bm-instance...182806`:
  - The hop is at 18:31:44.938 (`trt.log:6225`). `[UNDERMAP/Teleport]` follows at 45.009 (`console.log:58`) and `hp- player 250000/500000` at 45.020.
  - At 45.055 come `gone player` and the whole map's objects: SMSG_NEW_WORLD, a far transfer.
  - At 45.232 come `spell 836` (the arrival) and `sound music 30274`, which is 269002, the rows' music for a player *entering* 269.
  - At 50.98 the `.gps` reads `Map: 269 ... X -2002.5 Y 6575.3`.

  The core path: the repop's `TeleportTo(map 1)` schedules a far teleport (`Player.cpp:2747-2755`, `m_teleport_dest` = map 1). The
  player is still on 269, so the rows' 1 s 269001 `TeleportTo(269, entrance)` takes the near branch (`Player.cpp:2661-2672`). That
  branch clears the far semaphore and overwrites `m_teleport_dest`. `ExecuteTeleportFar` then sends SMSG_NEW_WORLD from
  `m_teleport_dest` (`Player.cpp:~2877-2891`), and the worldport ack uses `GetTeleportDest()`. So he arrives at the entrance on 269.
  On C++ i1 the module's check was guarded by `!IsBeingTeleported()`, so i1 landed at 145.
  **This corrects REVIEW-bm2's statement that "both modes already agree on behaviour today".** They did not: C++ landed at the
  graveyard on map 1 and rows at the entrance on 269. bm-rows-r2 removes the difference, which makes it a parity fix as well (C4).

## 2. Card correctness

- **GM off before the drop.** `.gm off` then `.gm visible on` come before `fh` and the hop. r217 i1 shows "GM mode is OFF" at 17:42:08.99.
  God mode is off from the Setup (premise `Mode GOD : [OFF]`). Correct. There is no premise on the GM-off reply (note N2).
- **Marks and lua.** Both reads use mark-then-lua (`fh` then `trthp0()`, `fr` then the read). Per the ac5ee24fd review, the lua line is
  stamped after the eval and the mark at the tick's now, so the line is always at or after its mark. The windows are 3 s and 5 s. No race.
- **`h0=100`.** `floor(h/m*100) = 100` only when h equals m. The Setup's `.modify hp 500000` sets both, and nothing hostile is fought.
  As a premise this is correct: a failure is "cannot judge", not red.
- **The until's exit.** `(not IsInInstance()) and trtFLh ~= nil`, every 0.5 s, max 60, which is 30 s (the same unit as the 0.25 x 40 = "10 s"
  helper). On a no-grave world it runs out, the step goes on, and the reds are real (`Map: 269`, `far`). The card does not hang.
  **But the exit can come before the arrival.** benilla sets `CurrentMap` at SMSG_NEW_WORLD (`benilla-app/src/player/wire_in.rs:188`),
  so IsInInstance turns nil at once. The worldport ack waits for the settle, up to `SETTLE_TIMEOUT` 6 s (`player/state.rs:119`).
  `UnitHealth('player')` reads the model's player unit (`benilla-ui/src/script/unit/mod.rs:500`), and that unit very likely keeps
  a stale value above 0 during the settle. Until the ack the core drops any chat: `WorldSession.cpp:519-523` runs a STATUS_LOGGEDIN
  opcode only `if (_player->IsInWorld())`. So the `.gps` that follows `w(2)` is lost whenever the settle takes longer than about 2 s
  (i1 took 0.8 s on a warm Tanaris). That gives a false red on `Map: 1 (` and `land=nogps`. → **C2**.
- **The half.** The minimum over every frame out of the instance is right. A stale pre-damage 500000 seen during the settle is replaced
  by the landing's value, and regeneration after the landing cannot hide the half. **The threshold has zero margin, though.**
  `250000 * 2 <= 500000` holds only at exactly half. i1 landed at exactly 250000 (`wire.log:2053`), with the first regeneration +36
  0.92 s later (`:2127`). A server regeneration tick between the damage and the arrival's create packet would read "over",
  a false red. Repeated halvings ("called many times while falling", `MovementHandler.cpp:1146`) only push it lower. → **C3**.
- **`dead=no`** at `fr`: correct (a halving never kills).
- **Console `[UNDERMAP/Teleport]` f0..f0+12, `min = 1`:** correct as support. It is `outInfo`, so `forbid_err` does not see it, and
  repeated lines are fine.
- **The `.gps` target.** `ExecuteTeleportFar` clears the selection (`Player.cpp:2786`), and `GetSelectedUnit` returns the player for an
  empty selection (`Chat.cpp:2383-2384`), so the reply is One's own position. The `trtGX`/`trtGY` parse (trtW CHAT_MSG_SYSTEM) is the
  card set's usual one and does not match the `ZoneX:` line. trtGX is cleared at arming, and no `.gps` is said between arming and `gf`.
- **The OnUpdate frame.** `trtFLon = nil` at `fr` stops recording. The frame keeps a no-op OnUpdate (note N1).
- **est and timeout.** est 240 -> 260, timeout `ceil((260*1.3+150)/10)*10 = 490`. The step normally takes about 7 s. Its worst case is about 56 s
  (until 30 s + wait_for 20 s), and 490 covers it.
- **Text.** The SHEET row and the quotes name 945 (base), 145 (since 20260803161618) and the dbc correctly. The commit subject
  says "graveyard 945". That is cosmetic.

## 3. Scope

`git diff --stat ac5ee24fd c6c9638bd` lists exactly `bm_cards.py`, `_events/bm-instance/card.toml` and `SHEET.md` (+70/-33). Every blob
is uniformly CRLF (CR count = line count: 2756/2756, 276/276, 746/746), so no line-ending churn rides along. The worktree is clean.

## 4. Tools

- `python test-cases/The-Black-Morass/bm_cards.py --check`: "up to date: 22 cards", exit 0.
- `trt.com lint-cards test-cases/The-Black-Morass`: 30 cards, 22 clean, 20 errors, 1 warning. These are the same totals as at ac5ee24fd.
  All findings are on the hand-written legacy cards (b119, a46, a46c, ar01, a20, a20i3, b120, b120b), and none is on bm-instance.
  `lint-cards .../_events/bm-instance` gives 1 card, 1 clean, 0 errors.
- `trt.com play --dry .../_events/bm-instance/card.toml`: exit 0, "ok: the card resolves and is self-contained", 6 steps.

## Conditions

1. **C1 (blocks BM2: ecc873f73 and bm-rows-r2):** both go only to a world whose `game_graveyard_zone` has `(145,2366,0)` (and
   `(145,5204,0)`), that is, a world with `20260803161618_world.sql` applied. A world on the base list (945) has no graveyard
   for the zone. There a living player who falls below -250 falls forever at 1 HP, and the dropped checks were his only rescue.
   The five lab worlds meet this: i1 directly, and i2, i3, w1 and w2 by their startup logs. The hand-off to 230 states the
   precondition, and every other target (the default, test and prod exports) proves it with a startup log free of "not existing graveyard",
   or with `SELECT id, ghost_zone FROM game_graveyard_zone WHERE ghost_zone IN (2366, 5204)` returning 145. If a target cannot
   prove it, the package does not ship there.
2. **C2 (card, before the run):** the landing's `.gps` must not depend on `w(2)`. Keep `mark("gf")`, and replace the bare
   `say(".gps")` + `wait_for` with a re-said read, for example `until("return trtGX ~= nil", sayc=".gps", every=2, mx=8)`. trtGX is
   cleared at arming, and the first `.gps` is said only after the exit, so any reply is from map 1 or from wherever the fall left him.
   Each try then lands after the worldport ack (6 s settle at most).
3. **C3 (card, before the run):** give the half a margin. Use `trtFLh * 10 <= trtFLm * 6` (at most 60 %), or the card's own `trthr` band
   (0.4-0.6 of h0). This still separates a halving from no damage, and a regeneration tick at the landing cannot turn it into "over".
   Update the quote's wording ("at most half" -> "about half, at most 60 %").
4. **C4 (rows run):** IN4's rows run counts only on a rows world with bm-rows-r2 applied (269001 and 26902 gone). Before that,
   r217 i3 shows that 269001 overwrites the core's destination, so the result is the entrance on 269: a known red, not a new rows defect. The card's
   header says "Rows package: none pending", which does not hold for IN4 until then. Either hold the rows run until bm-rows-r2 is in, or
   name the expected red. REVIEW-bm2's parity line for item 21 is corrected here: the modes differed (map 1 versus the 269 entrance).

## Notes (no condition)

- N1: at `fr`, `trtFL:SetScript('OnUpdate', nil)` would leave no per-frame script behind for a later card in the same client.
- N2: there is no premise on `.gm off`. A failed GM-off reads `hp=over` (red) instead of "cannot judge". The h0 premise does not cover it.
- N3: the limit -250 needs the zone below the floor to be 2366, while the Entity's floor reads 5204 (WMO area). r217 proves 2366 at the
  card's spot (both worlds fired 70 ms after the hop at -290). That proof covers only this spot.
