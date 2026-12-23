# test-cases

Test cards for the core, kept apart from what is built and installed (DECISIONS A45-A49). One folder is one card: its
manifest, its steps and every piece of test data it needs travel together, the way a module keeps its own code and
SQL under `modules/<name>/`. Saying "play card XY" is enough: the card says what it needs, the runner prepares it,
plays it, puts the world back and writes the verdict.

Nothing here is compiled, installed or applied by the server. CMake never names this folder, the AutoUpdater reads
only `sql/database_updates` (not recursive). `release_guard` is to fail a release line that installs or references
any path under `test-cases/` (step 7 of the A49 plan; not built yet).

```
test-cases/
  README.md                   this standard
  MAP.tsv                     every card's place: id, dungeon folder, group ("" = directly under the dungeon)
  testruns/<suite>.toml       selection rules for a set of cards (smoke, nightly, release, per feature)
  <Dungeon>/                  one folder per dungeon (Naxxramas, Temple-of-AhnQiraj, _general)
    SHEET.md                  optional: the dungeon's boss sheet the cards are built from
    <Group>/                  one folder per boss or group (Mr-Smite, Four-Horsemen, _trash)
      <card>/                 one card; the folder name is the card id (a30p4g)
        card.toml             manifest + steps
        sql/<name>.sql        test SQL the card applies before it plays
        sql/<name>.restore.sql  what puts that file's rows back, one per applied file
        notes.md              optional: what the card proves, in prose
    <card>/                   a card with no boss or group sits directly under its dungeon
```

**Dungeon and boss levels** (the owner’s word, 2026-10-31). `<Dungeon>` is the card's `dungeon` display name with
spaces turned into `-` and apostrophes dropped: "Temple of Ahn'Qiraj" is `Temple-of-AhnQiraj`, "Onyxia's Lair" is
`Onyxias-Lair`. A card whose `dungeon` is empty (tool, camera and client checks) goes to `_general`. `<Group>` is the
boss the card is about, named the same way (`AnubRekhan`, `Four-Horsemen`), or a group starting with `_` for a card
about no single boss: `_dungeon` (several bosses or the whole instance), `_events` (doors, levers, quests, scripted
events), `_trash` (packs and mobs); under `_general` also `_camera`, `_client`, `_tool`, `_smoke`, `_bots`, `_world`,
`_recording`. Twins (a rows card and its C++ card) always share a group. Both depths coexist: a card with no group
stays at `<Dungeon>/<card>/`.

**Everything that is a test case lives here** (the owner’s word, 2026-10-31): the card, its SQL and restore, the
dungeon's boss sheet, the card map and the index. `MAP.tsv` is the one place a card's dungeon and group are written;
the generators (trt's `card_meta.card_dir`) and the converter write a card where it says, a new card enters it with
no group, and a regroup is a MAP.tsv edit plus the `git mv` in one commit. The folder name is the card id, the file
is `card.toml`, and the card id stays unique across the whole tree: trt finds `<id>` at any depth and refuses an id
found twice.

**A generator's teleport points** (FD2): a literal `.go xyz` a generator writes takes its z from `_common/floor.py`
(`FLOOR.go(map, x, y, z_hint, what)`: the server's floor + 0.25 when exactly one floor lies within 2 yd of the hint,
else the generator stops and names the column for a human). The floors live in the generator's checked-in
`<gen>_floor.tsv`: a plain run asks `tools/vmapfloor` for a missing row, `--check` reads only the table, so it needs
neither the exe nor the extracted data. A point off the floor on purpose carries `floor-ok: <why>` in its line's
comment instead (`trt lint-cards`, rule `teleport-floor`).

## A card

A card is atomic: one scenario, one verdict. Two worlds (rows and C++), or the release and the lab build, are two
cards (the twins `a30p4g` / `a30p4gc`), never one card with a switch.

`card.toml` is trt's card format (the steps, `[preconditions]`, marks, expectations; see trt's `testrun::card`) with
two tables in front of the steps: `[card]` says what the card is, `[env]` what it needs. A card without `[env]`
needs nothing beyond its `[preconditions]`, and plays exactly as a flat card plays today. The example shows the
shape only; its ids and values are illustrative, the pilot cards are cut from the inventory.

```toml
[card]
id = "a30p4g"                     # = the folder name; checked
title = "Gothik: waves at 1.0 on the rows world, the side split holds"
family = "a30p4"                  # the generator's family; groups cards in reports and batches
generated_by = "trt:Claude outputs/karty/naxxramas_gothik_gluth_scaled_cards.py"   # edit the generator, never the file ("hand" if none)
suites = ["smoke", "naxx"]        # joining a suite is this line, in the feature's own branch
duration = "m"                    # s < 2 min, m < 10 min, l < 30 min, x longer: measured in real time at scale 1.0
covers = [                        # what the card exercises; its pass stands until one of these changes
  "modules/mod-naxxramas/src/boss_gothik.cpp",
  "sql:world.creature_template:16060",
  "sql:world.creature_ai_scripts:1606001-1606099",
]

[preconditions]                   # as today; lab = the build (release | lab), modules/modules_off = the world
lab = false
modules_off = ["mod-naxxramas"]

[env]
party = ["One", "Two"]            # the slot characters the card plays; grouped in this order (One leads)
group = true
fresh = true                      # the instance is new (no saved binds); as [preconditions] fresh today

[[env.sql]]                       # applied in order before the first step, restored in reverse after the last
file = "sql/gothik_side_one.sql"
db = "world"                      # world | char
restore = "sql/gothik_side_one.restore.sql"
check = "SELECT COUNT(*) FROM creature WHERE map = 533 AND id = 16124"   # optional read-back after apply
expect = "1"                      # and the value restore must undo (checked again after restore, != expect)

[env.conf]                        # module conf keys; only lab knobs, so the card must be lab = true to set any
# "mod-naxxramas.Gothik.SideHeadcount" = 1
```

Rules the runner and `trt lint-cards` enforce:

- `id` equals the folder name; every `file`/`restore` exists inside the folder (no `..`, no absolute path): a card
  never reaches into another card or into `sql/`. Several cards that need the same file each carry a copy; git
  stores identical blobs once, so the copy costs nothing in the repository.
- Every applied file has a restore file. The restore is written for the world the card names, by the generator, and
  undoes exactly what the apply wrote (the generator proves the pair on a shadow copy before it writes them).
- **A release twin plays the real fight** (DECISIONS A53): a card with `lab = false` runs at scale 1.0, in real time,
  with the real SideHeadcount and every other value as shipped. It has no `[env.conf]` and no `[[scaled]]`; lint
  refuses either. Accelerated play (TimerScale, SideHeadcount 1, scaled rows) is for development cards only
  (`lab = true`), so a scale can never hide a defect from the release suite. Where the real fight needs more players
  than a Windows slot has (Gothik's ten per side), the twin names TortoiseBots in `[env] party` and runs on a Linux
  world, where the bots exist.
- `[env.conf]` needs `lab = true`: a release build has no lab keys (DECISIONS A46), so a release card that sets one is
  refused at load. A lab card proves its build with the aiinfo "timer scale" line, as today.
- `covers` names module files (paths), rows (`sql:<db>.<table>:<key or range>`) and conf keys (`conf:<key>`). The
  card folder itself always counts. Its covers-hash is the hash of all of them at the commit under test.
- Production SQL never sits in a card. Rows a release needs go through `sql/wip_updates` and dated updates (A47); a
  card applies only what a test needs on top (scaled values, a smaller side, a placed object) and takes it back.

## Running a set of cards (one runner)

`trt run-parallel` is the only way to play more than one card; no script starts cards one by one.

```
trt run-parallel --list cards.txt --runner 10 [--slots 4] [--server-etc <server>/etc] [--restart-cmd <cmd>] -- <lab args>
trt run-parallel --resume <out>/parallel-<stamp> ...    # only the cards with no verdict there
trt run-parallel --list cards.txt --plan                # who runs alone, and why
```

- One running world, several slot accounts side by side; each slot's characters are put back from the seed snapshot when
  the slot opens. `--serial` is the only way to one card at a time. A file `halt` in the run folder starts no further card.
- A card runs alone when its `[needs]` says so: `exclusive_world`, `reload`, a process-wide `knobs` word, `conf`,
  `restart`, or no `[needs]` table. Say the narrowest one.
- `conf = ["mod-x.Key=value"]`: a value the server's module conf must hold (release builds too, unlike `[env.conf]`).
  The runner writes it under `--server-etc`, has the world re-read it, and puts the file back.
- `restart = true` with `after = "<card>"`: only a card whose subject is a restart. Played last and alone, after the
  `after` card and `--restart-cmd` (the command returns when the world is up again).
- Module state is the world's (one world per mode); the runner does not load or unload modules.

## Decision clock (lab builds)

A build configured with `-DTW_LAB_TESTS=ON` can shift the clock that the event decisions read, so a card does not
wait for the real hour. A release build has no such hook.

- **Moves:** the local time of the time conditions (`CONDITION_LOCAL_TIME`, `CONDITION_TIME_IN_HOUR`,
  `CONDITION_LOCAL_WEEK`: every `game_event_schedule` row, and every other user of these conditions too, such as gossip
  options, scripts and spawn conditions) and of the hardcoded schedulers (Westfall Leprithus and Moonbrook, the
  fireworks show and the toasting goblets, the Darkmoon Faire).
- **Stays real:** respawns, `game_event_status`, window events (`start_time`/`occurence`), the cadence of the events
  pass, logs, the auto-restart and the client time. The New Year windows the fireworks need stay real too; force them
  with `.event start`.
- **Whole minutes:** the offset is a multiple of 60 s within +-34560000 s (400 days), because the schedulers wake on
  the real minute. `LabClock.OffsetSeconds` in the world conf sets the start value (read once at startup, a
  `.reload config` leaves it); `.debug clock` overrides it at run time.
- **Commands** (administrator):
  - `.debug clock show` replies `Real clock: <T>` and `Decision clock: <T> (offset <s> s)`, `<T>` being `%Y-%m-%d %H:%M:%S`.
  - `.debug clock offset <seconds>` sets the offset, wakes the event decisions for the next world tick and replies
    `Decision clock offset set to <s> s.` and the Decision clock line. A missing number replies
    `Usage: .debug clock offset <seconds> (whole minutes, -34560000..34560000)`, a value that is not whole minutes
    `Decision clock offset must be whole minutes (a multiple of 60 s).`, a value out of range
    `Decision clock offset must be within -34560000..34560000 s (400 days).`
  - `.debug clock clear` sets the offset to 0 and replies `Decision clock offset cleared.` and the Decision clock line.
- `.server info` carries the same `Decision clock: <T> (offset <s> s)` line on a lab build, also at offset 0, so a card
  can tell a lab build; a release build prints no such line.
- **One build:** the core and every module DLL/.so must come from the same `TW_LAB_TESTS=ON` build. A module built
  with the option OFF loads into an ON core without an error, but reads the real clock.


## Playing a card

```
trt play <card> [lab args as today: --server lab:<w> --slot N --runner R --lease ...]
```

`<card>` is an id (looked up at any depth under `test-cases/`, in the core checkout named by
`--cases` or the profile's `[cases] root`), a folder, or a flat `.toml` of the old layout (then without `[env]`, as `--live --test` today).

1. **Load.** Parse and lint the card; refuse (exit 2, nothing touched) on any rule above, a lease that does not
   cover what the card changes (`[env.sql]` or `[env.conf]` need the whole world, `*`; module load/unload needs the
   module), or a world whose journal shows an unfinished restore (see 5).
2. **Prepare.** Write the journal first (`env.json` in the run folder and on the world: what will be applied, in
   order), then apply each `[env.sql]` file (`tw-instance sql <w> <db>` on a lab, the profile's DB locally) and run
   its `check`; set `[env.conf]` keys (`tw-instance modconf <w> set <key> <value>`) and reload or restart the world;
   seed the party and group. Any failure: restore what was applied so far, in reverse, verdict `refused: env`.
3. **Play.** The steps, judged as today; the verdict names the build (`release` / `lab`), the card id and its
   covers-hash.
4. **Restore.** Always, whatever the play ended in (pass, fail, abort, timeout, client crash): restore files in reverse
   order, each `check` must no longer give `expect`; conf keys back to the values read before step 2; journal closed.
5. **Dirty world.** A restore that fails leaves the journal open and the world marked dirty: the run says so in its
   verdict (`env-dirty`), the dispatcher stops leasing that world, and the next `trt play` on it refuses until
   `trt play --restore <run>` (or the lab’s reseed) closes the journal. A world is never silently reused dirty.

### Debugging a card by hand

```
trt play <card> --debug            prepare, open the client, pause before every step
trt play <card> --debug --from 4   prepare, play steps 1-3 unattended, pause before 4
trt play --restore <run folder>    put the world back (the journal says what); also after a crash
```

In `--debug` the runner prepares the environment and then waits: Enter plays the next step, `s` skips it, `r` replays
it, `q` stops playing. Nothing is restored on `q` or at the end: the client, the world and the applied data stay as
they are, so a step can be tried again by hand in chat, until `trt play --restore` is run. The run folder holds the
journal and a verdict marked `debug` (never a pass of record).

## Lab timer scale (lab builds)

A build configured with `-DTW_LAB_TESTS=ON` can run a lab timer faster, so a card does not wait for a 45-minute clock.
A release build has no such hook; there the commands below do not exist.

- **Command** (administrator, console allowed): `.debug timescale set <factor>` makes lab timers read from now on run
  `<factor>` times faster (0.01..1000; 10 runs a lab timer ten times faster), `.debug timescale clear` sets 1 again and
  `.debug timescale show` prints the scale.
- **Replies:** `set` answers `Lab timer scale set to <f>.` and the show line, `clear` answers `Lab timer scale cleared.`
  and the show line, `show` answers `Lab timer scale: <f>` (two decimals, `Lab timer scale: 10.00`). A bad or out of range
  value answers `Usage: .debug timescale set <factor> (0.01..1000; 10 runs a lab timer ten times faster)`. A card matches
  on the `Lab timer scale: ` lines.
- **Read once:** a timer that uses the scale reads it when its run starts (the Baron's clock at the gate), so a `set` in
  the middle of a run changes nothing for that run. There is no conf key: a restart is 1.0.
- **`.npc aiinfo`** prints `Lab timer scale: <f>` only while the scale is not 1.0, so a scale left behind by a broken run
  shows up at the next card that reads `.npc aiinfo` (its lab premise fails loudly), and a world at 1.0 prints nothing.
- **ALONE:** the scale is world-wide state, so a card that sets it runs ALONE on its world (state: the lab timer
  scale) and clears it in its last step. After an aborted run, say `.debug timescale clear` or restart the world.
- **Rows worlds** on a lab build answer the command too, but rows timers do not read it: they are scaled by the lab
  overlay SQL (a scaled-constant overlay and its restore, `.reload generic_scripts`), as the Baron's clock card does.

## Suites (`testruns/`)

A suite is a selection rule, not a list. Cards join a suite through their own `suites` line; `testruns/<name>.toml`
says only how to pick and how to judge:

```toml
# testruns/nightly.toml
select = { suites = ["smoke"], or_changed = true }   # the fast set, plus every card whose covers-hash has no pass
build = ["release", "lab"]                           # both builds of the commit under test (OFF and ON)
slots = { windows = "all", linux = 1 }
rerun_red = 1                                         # a red is played once more: pass then = flaky, red = real
verdict = "no-real-red"                               # flaky cards are listed apart, they do not fail the suite
```

| Suite | Picks | When | Verdict |
|---|---|---|---|
| `smoke` | cards with `smoke` (duration `s` only; lint refuses a longer one) | every change a feature branch pushes | no real red |
| `nightly` | `smoke` + every card whose covers-hash changed since its last pass | once a night, only if the core moved since the last nightly | no real red |
| `release` | every card with `lab = false` (the release twins) | on the release candidate commit, before the tag | no red at all; flaky is a red here |
| `<feature>` | cards that name it (`naxx`, `bwl`, ...) | when the feature's branch asks | no real red |

- **A pass stands** until its covers-hash changes: nightly and per-feature suites skip a card that has a pass for the
  same hash and build. The pass ledger lives with the dispatcher on the lab (one line per pass: card, hash, build,
  core commit, run folder).
- **Release proves the build in hand.** It runs the whole release set on the candidate commit at scale 1.0, real time,
  ignoring the ledger: a pass on another build proves nothing about this one (DECISIONS A45). Its cards are the
  release twins only, so nothing in it is scaled (A53); it runs seldom and may take its long slots.
- **No filler.** A nightly with no core commit since the last one plays nothing. One with a commit plays the fast set
  plus the changed cards only; nothing is replayed because a slot is free.

```
trt play-run <suite> [--commit <sha>] [--dry-run]
```

Expands the suite into cards, drops those with a standing pass (not for `release`), groups them by build and by the
world they need (module state, an exclusive conf lease), packs them onto the free slots longest first (Windows first,
then Linux), plays them through `trt play`, replays each red once, and writes one summary (`suite.md` + `suite.json`:
per card the verdict, flaky or real, the run folder). `--dry-run` prints the plan and plays nothing.

## Who changes what

- **trt:** `[card]`/`[env]` in the card format and lint; `trt play` (load, prepare, play, restore, journal, debug);
  `trt play-run`; `trt covers-hash <card>`; the generators emit folders.
- **231 (runner, dispatcher):** call `trt play <id>` with the lab arguments instead of a card path plus a per-card
  SQL/conf hand-off; stop leasing a world marked dirty; keep the pass ledger; trigger `smoke` per push, `nightly` per
  night, `release` on request.
- **230 (worlds, builds):** `tw-instance modconf <w> set|get <key> [<value>]` (a module conf key in the instance's
  installed module conf, the old value printed), and a world reload or restart verb the runner may call under a
  whole-world lease; builds OFF and ON of the same commit for `release` and `lab` cards.
