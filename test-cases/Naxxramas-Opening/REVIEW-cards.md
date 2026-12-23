# Naxxramas opening card review (tc/nc-cards from a40838547), 2026-11-22

Scope: the six cards built by `test-cases/Naxxramas-Opening/nx_cards.py`:
- nx-camp: Setup, Camp, Mode C++, Mode rows, Damage, Heal back, Restore;
- nx-doom: Setup, Mode C++, Mode rows, Damage, Runes and Fight, Kill, Restore;
- nx-adds: Setup, Mode C++, Mode rows, Ghoul, Soldier, Shocktrooper, Kill, Restore;
- nx-paladin: Setup, Mode C++, Mode rows, Giver, Emissary, Restore;
- nx-initiate: Setup, Mode C++, Mode rows, Initiate, Messenger, Restore;
- nx-low: Setup, Mode C++, Mode rows, Trooper, Spirit, Apparition, Restore.

nx-camp, nx-doom, nx-adds and nx-paladin play One (Alliance). nx-initiate and nx-low play Orko (Horde). The cards were checked against:
- SHEET.md sections 1, 5, 5.1, 6, 8.2 and DECISIONS;
- `agent-wiki/gaps-checklist.md`, layer by layer and questions 1-12;
- the module's C++ (`fork/1181dev:modules/mod-event-naxxramas/src/event_naxxramas.cpp` and its header);
- the core's `Commands.cpp` (`.npc near`, `.npc delete`, `.npc info`, `.npc aiinfo`, `.variable`), `Creature.cpp` (regeneration), and `Unit.cpp` (DealDamage under `.god on`);
- the spell data (`spell_template` and the 1.18.2 DBC: SpellCastTimes, SpellRange, SpellDuration);
- benilla-twow (`TargetByName`, `FollowNonPlayers`, the `$2219W` gossip substitution);
- the judge in `crates/trt/src/testrun/` (`judge.rs`, `card.rs`, `wire.rs`, `mod.rs`);
- `test-cases/Dark-Reaver/rk_cards.py`, the model for `expect_fail`.

There was no DB write, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks (dist `trt-0.2.1-a6dc1d3c0-b383b27b03`), after the fixes:
- `nx_cards.py --check`: up to date, 6 cards. The generator, the cards and this file are LF (0 CR).
- `lint-cards test-cases/Naxxramas-Opening`: 6 cards, 6 clean, 0 errors. That includes `lua-syntax` and `teleport-floor` (12 points).
- `play --dry`: all six cards resolve ("self-contained", precondition `lab=false`).

| card | as built | after the fixes |
|---|---|---|
| nx-camp | **NO-GO**: F2 cut at 160 s; F4 means X2 can never be green; F5 breaks the world proof; F1 | **GO** for the first runs. Rows red at Camp / Damage / Heal back (D1, expected). |
| nx-doom | **NO-GO**: F2, F3 (the Kill can never kill), F5, F6, F1 | **GO**. X8 and Soul Revival once are red on C++ by design (module defects 2 and 4). |
| nx-adds | **NO-GO**: F2, F5, F1 | **GO**. The shout clause and Soul Revival once are red on C++ by design (module defects 3 and 4). |
| nx-paladin | **NO-GO**: F2, F1; F12 on a world that never saved variable 14 | **GO**. |
| nx-initiate | **NO-GO**: F2, F1, F12 | **GO**. R3 green proves little (undefined behaviour, stated in the card). |
| nx-low | **NO-GO**: F2, F1, F10 | **GO** with `--timeout 880` (the card asks 880 s, over the run's default cap of 600). |

---

## 1. Findings and fixes

Count: 4 blocker (F1-F4), 3 high (F5, F6, F12), 4 medium (F7-F10), 1 low (F11).

### F1 (blocker, policy, all cards). Every behaviour step was expect-failed on the rows worlds

`expect_fail_for(rows_steps)` put the Camp / Damage / Fight / ... steps into `expect_fail` for i3 and w1. A rows run was then green whatever the rows did, and the parity goal (rows equal the C++) could never show a red.

**Fix:** done the rk_cards way, `ef = {w_: [MODE_ROWS] for w_ in CPP_WORLDS}; ef.update({w_: [MODE_CPP] for w_ in ROWS_WORLDS})`. The `rows_steps` argument is gone from `add()`. HEADER_WORLD now says that a rows run is red where the rows are missing (D1 / D5 / D6 / D7), and that this red is the finding.

### F2 (blocker, all cards). The card timeout and duration were computed from minutes

`add()` was passed `est` in minutes (5, 6, 6, 7, 6, 9), but `timeout_of()` and `duration_of()` take seconds.
- **Effect:** every card asked 160-170 s and was marked `duration = "s"`. The run's limit is the card's timeout, so a run would stop at about 2.7 min. nx-doom's Fight alone holds 130 s after the runes.
- **Fix:** `est` is now seconds: 300 / 330 / 240 / 330 / 300 / 560. The card timeouts are 540 / 580 / 470 / 580 / 540 / 880.
- **nx-low:** it really runs about 9 min. That is two Scourge Strike holds of 126 s and the Restore's 150 s, and SHEET 5.1 sets all three. So it asks 880 s, over the default cap of 600 (`mod.rs` DEFAULT_TIMEOUT_S). Its header now says to run it with `--timeout 880`. The run warns if that is forgotten.

### F3 (blocker, nx-doom Kill). The kill loop stuck on the corpse of the first engineer

The engineer the rune option kills (DoKillUnit) stays as a corpse, because a TIMED_OR_DEAD summon unsummons only when it is despawned.
- **Effect:** benilla's `TargetByName` takes the nearest unit of that exact name, corpses included, and never cycles. `trtkill` skipped a dead target and asked `TargetByName` again, which returned the same corpse. Each engineer it killed would block it the same way. No kill was sent, the shard never died, and S11 / S2 were red on both modes.
- **Fix:** `trtkill` now does this on the tick after a pick:
  - a living engineer gets `.die`, and is counted;
  - a corpse of that name gets `.npc delete`. A TemporarySummon is unsummoned (`Commands.cpp`), and there are no DB spawns of 16230 or 16143 in `tw_world_creature.sql`.
  - One idle tick follows each act, so a target that is still alive client-side is never sent two `.die`.

### F4 (blocker, nx-camp Heal back). The X2 rises were measured from the wrong start

The first rise was taken from the `.npc info` read after the lethal push, which comes at about d+4, not from d.
- **Effect:** the clause compared a 6 s rise (about 360) against the band 500-700. It was red on a correct module.
- **Fix:** each `.npc info` health reply is timed (`trtHt`). X2 is judged as a rate per second between two timed reads: from the read after the push to d+14, then d+14 to d+24. The band is the SHEET's 50-70 a second.
  - Engineers heal in 1 s ticks, so a 10 s span is exact to about 6 a second.
  - The line prints `r=` and `dt=`, which answers open check 6.6 if the shard's own regeneration adds to the rate.
- S10's "within 70 s" was not judged before. It now is: `nx full in t=<s>` is printed after the poll, with 72 s allowed because the poll runs every 2 s.

### F5 (high, nx-camp / nx-doom / nx-adds Mode steps). The shard's class matched its ScriptName

The `.npc aiinfo` reply is `AIName: %s (%s) ScriptName: %s`. The module's class `npc_necrotic_shard` is spelled the same as the ScriptName, and the rows worlds keep that ScriptName in `creature_template`.
- **Effect:** on i3 / w1 the Mode C++ step was green and the Mode rows forbid was red. The world proof (W2) was inverted for the three camp cards.
- **Fix:** both clauses now match `<class>) ScriptName`, for all six cards. The quotes keep the bare class name.
- The other two classes cannot collide: `naxx_event_rewards_giverAI` against the script `naxx_event_rewards_giver`, and `SkeletalTrooperAI` against `npc_skeletal_trooper`.
- All three class names match the module's struct names.

### F6 (high, nx-doom X7). The windows ignored Fear's cast and the lag of `seen`

The anchor is the Shadow's first `seen`, which comes 0-1 s after its summon. Its timers run from the summon, because AttackStart is called at once. Fear 12542 has a 1500 ms cast, and the wire's `spell` line is the launch. So the first Fear launches at a+10.5..11.5, at the edge of a+9..11.5, and the second Fear and Scourge Strike sat on their window edges too.

**Fix:** the windows are now:

| cast | window |
|---|---|
| Mind Flay | a+4.5..7.5 and a+14.5..17.5 |
| Fear | a+9.5..13 and a+19.5..23.5 |
| Scourge Strike | a+117..124 |

The hold goes to r+130, and a is at most r+3, so no window passes the step end.

### F7 (medium, nx-doom Kill). No premise that the shard had healed back

The Kill pushes the shard a second time, so it needs the first engineers to have healed it back to 16136. By the code that happens about 75 s after r, with three engineers. If the shard were still 16172, `.damage` would be turned into 0 and no engineer would come, and the step's red would be the card's own.

**Fix:** a `.npc info` read before the push, with the premise `Entry: 16136`.

### F8 (medium, nx-camp). The S1 and S7 places were left unjudged

**Fix:** both are now read with `.npc near <r>`. The core lists every creature in range, temporary summons included. The record counts the lines per entry into `nx nr<tag> e<id>=<n> kinds=<k> sum=<s> end`.
- **S1:** `.npc near 35` at sm+1, before the 20 yd wander spreads the soldiers, with the lead standing where the shard was summoned. It wants `kinds=2 sum=30`: thirty soldiers of exactly two of the three entries.
- **S7:** the lead hops onto the circle and reads `.npc near 10`. It wants `e16230=4 kinds=1 sum=4`: seven yd around and 5 yd up is at most 8.6 yd.

X4's 5 yd stays unjudged. The Shadow chases the lead from its summon, so any read after it would count a Shadow already moving. The card says so.

### F9 (medium, nx-paladin / nx-initiate). A6's number was not judged

**Fix:** `.variable 14` is read right before the victory page. The card's Lua then checks that the page contains `We have won <v> battles`. benilla fills `$2219W` from world state 2219, which the hello sends as variable 14.

### F10 (medium, nx-low; also nx-adds). The combat clock and calm units

- **Before:** a unit already fighting a gate guard would have started its timers before the pull. Also, a lead already in combat never sends PLAYER_REGEN_DISABLED again, so `trtA` stayed nil and the holds ran to their max.
- **Fix:**
  - The premise `nx pre calm end` (UnitAffectingCombat on the unit) runs before each pull.
  - The arm sets `trtA` at once if the lead is already in combat.
  - Scourge Strike windows are a+117..124, and the holds run to a+126.

### F11 (low, texts). Three header and quote errors

- The nx-camp header said "the lead stays a GM through the card", but it goes GM off at Damage. That choice is right: the shard stays in combat with the lead, so its out-of-combat regeneration (a third of its health every 2 s) stays out of the heal reads. The text now says so.
- CAMP2 is 283 yd from CAMP, not 100.
- The zap reach (open check 6.7) is answered on paper: the shard is 81.4 yd away in 3D, against FindNearestCreature's 100 yd and the 100 yd range of 28032.

### F12 (high, nx-paladin / nx-initiate / nx-low Setup). An unsaved variable 14 failed the Setup premise

On a world that never saved variable 14, the core answers "Not found variable 14", and `trtV14` stayed nil.
- **Effect:** the Setup's `nx v14 low` read printed 999, the control-step premise failed, and the whole run could not be judged.
- **Fix:** the record reads "Not found variable 14" as 0, which is the default of GetSavedVariable and so the module's count too.

## 2. Checked and sound

- **Judge semantics** (`judge.rs`):
  - A `when` line is searched only in its clause's window.
  - An anchor window starts at or after the anchor plus `anchor_plus`.
  - A step whose `when`-guarded clauses are all n/a is unjudged.
  - No card uses `when`, and no anchor window passes its step end after F6.
- **nx-doom heal timing:** after the 2-min fight the Kill finds the shard healed back and the engineers gone. The second push is therefore right, and F7 makes it a premise.
- **nx-adds zap reach:** the 80 yd stand is inside the zap's reach (F11).
- **TargetByName and corpses:**
  - `trtpk` takes only living units (the shard picks).
  - `pick()` is used only for single units: the Shadow, and the soldiers summoned at the lead's feet.
  - `trtkill` is fixed (F3).
- **God mode against Scourge Strike:** INSTAKILL goes through DealDamage, which stops at the `.god` threshold (`Unit.cpp:890-920`). The lead survives at 1 hp.
- **Lab pitfalls:**
  - The `.npc info` health is parsed on the `Health (base)` line.
  - Every `.damage` push is followed by `swing_off`.
  - `.modify hp 500000` is meant as both pool and max.
  - ClearTarget is used only as a client reset before a fresh pick.
  - CheckInteractDistance uses index 3.
  - FollowUnit on a creature works because trt sets `FollowNonPlayers`.
  - No `wait_for` is used in a fight; the lead never swings, by design.
- **Setup is the shortest legal way:** GM hop, god mode, one unit per kill, no `.aoedamage`.
- **Lead faction:** Alliance for the Blasted Lands and Stormwind cards (the Scourge are hostile to both), Horde for Orgrimmar.
- **"Alone on its world":** only the event-80 cards carry it, and they name the event clock. NOT WITH sx-sw-horror / sx-uc-horror is stated.
- **No eyes clauses.**
- **Module defects 1-4** are asserted as the intended behaviour, and the quote names each defect.

## 3. Left open for the first runs

1. **6.6:** does the damaged shard regenerate on its own (regeneration 3) while it is in combat? An X2 `r=` above 70 is the answer.
2. **S1:** are all thirty soldiers inside 35 yd at sm+1? A `sum=29` with `kinds=2` would mean one wandered out. The wire's 30 `seen` lines are the cross-check.
3. **X7:** do Mind Flay and Fear keep their 10 s cadence while the lead is feared out of 20 yd? A late second cast means a failed cast retried, so the timer resets only on CAST_OK.
4. **X1:** is the Cultist Engineer gossip-able for a GM-off lead in combat with the soldiers? CanInteractWithNPC refuses a hostile or fighting NPC.
5. **nx-low:** do the gate guards leave the Trooper, Spirit and Apparition calm? Otherwise the premise makes the step unjudged.
6. **nx-low:** the run needs `--timeout 880`.

GO.

## Round 1 (first live runs)

Runs on i1 (C++), 2026-11-22. Classes: (a) a card bug, (b) a module defect the SHEET lists, (c) a new module defect, (d) a lab
or world problem. The fixes are in ca13c8d95.

- **All six cards, Mode C++** (a): the pattern `<class>) ScriptName` matched nothing. The reply prints the class mangled:
  `(N19mod_event_naxxramas18npc_necrotic_shardE) ScriptName` (nx-camp 21:50:09.950), `26naxx_event_rewards_giverAIE)`
  (nx-paladin, nx-initiate), `17SkeletalTrooperAIE)` (nx-low). Fix: the pattern is `<class>E) ScriptName`; Mode rows' forbid
  uses the same pattern, so it now means something too.
- **nx-camp i1-20261122-214803, Damage, `seen 16230 hp` x4 in d..d+3.5: 0x** (a): the engineers were seen at 21:50:14.150,
  together with `melee by player on 16172 0 state 1`. That is the swing the push to 1 hp started; it landed in the push's own
  tick, before `swing_off`, so it was the lethal hit. Mark d came at 21:50:15.461. Fix: `d` and trtD sit right before the
  first push, so every window from `d` holds both pushes (in every card that uses the pushes).
- **nx-doom i1-20261122-215158, X8 say** (b), defect 2: stays red.
- **nx-doom, Kill, `hp- 16172 0/` in ks..kk: 0x** (a): the Shadow's Fear ran the lead to about -11050 -2879 (track.log
  21:56:46-49), about 92 yd from the shard, past the wire's 60 yd health range. The shard did die at 21:57:04.241 (two
  `spell 28681 by 16172 no targets`). Fix: the Kill first kills the Shadow, takes Fear 12542 off the lead and hops him to the
  stand 8 yd east of the circle before the push.
- **nx-doom, Kill, 28681 once** (b), defect 4: two casts at 21:57:04.241; stays red.
- **nx-doom, Kill, the thirty soldiers `gone` within ks+12: 0x** (a): the kill loop took about 14 s, the shard died at
  ks+14 and the soldiers went at 21:57:06.3, 2 s after the death. Fix: the window is the death's first
  `spell 28681 by 16172` + 0..5.
- **nx-doom, Kill, `id: 28681` on the lead: 0x** (c), new defect 11 of SHEET 8.2: Soul Revival's targets are 22 / 7 with no
  `spell_script_target` row, so every cast says `no targets`; nx-adds has the lead 7 yd away and still no target. Stays red.
- **nx-adds i1-20261122-215750, Ghoul / Soldier / Shocktrooper, `attack start by <e> on player`: 0x, and every timer
  window cannot be judged** (a): a summon's attack start goes out before its create block, so the wire knows it only as
  `target <e> -> player` at first sight (16141 at 22:00:04.827, 16298 at 22:00:44.796, 16299 at 22:01:23.112). Counted from
  that line the timers sit inside their windows: Contagion of Rot a+10.05 and a+18.04, Sunder Armor a+10.0 and a+18.05, Cleave
  a+8.42 and a+18.24, Bone Shards a+10.46 and a+22.54. Fix: the anchor is `target <e> -> player`; the attack clause takes it
  or the attack start.
- **nx-adds, Soldier, the shout 27579** (b), defect 3: the self-Sunder at a+15.0 instead; stays red.
- **nx-adds, S5, `spell 28449 by 16136` within k+2.5: 0x** (a): 28449 came at 22:00:34.732, 22:01:13.067 and
  22:01:56.138, each 8.0 s after its zap: Zap Crystal 28032 flies 10 yd/s over the 81.4 yd. Fix: the window is the zap's
  launch + 7..10, and each soldier step holds 8 s more so the window lies inside it.
- **nx-adds, Kill, `hp- 16172 0/` within d+2: 0x** (a): the three zaps took 45 of the shard's health, so the push to 1 hp
  was already lethal: `hp- 16136 0/3357 (-3312)` at 22:02:11.166, before d at 22:02:12.573. The swap and the death share
  the tick, so the lines name 16136. Fix: d before the first push, the window d..d+3.5, and both entries are read (death and
  28681).
- **nx-adds, Kill, 28681 once** (b), defect 4: stays red. **`id: 28681` on the lead** (c), defect 11: stays red.
- **nx-paladin i1-20261122-220257, A4 page 8573 (e4) and A5 the zone page again (e6): 0x** (a): with seven long options
  the `nx opt` line was cut short before `text=` (lua 22:06:02.537 and 22:06:07.590). Fix: every gossip read prints the page
  on a line of its own, `nx txt<tag> text=<page>`.
- **nx-initiate i1-20261122-221418, Setup `seen 16384 hp` and the aiinfo premise: 0x; R3 red; the Messenger never
  started**: the cause is (b), defect 1. `seen 16395 hp 6101/6101 at 1582.0 -4413.1` at 22:16:27.007, on the Initiate's
  spot: the Initiate had turned into the Alliance Paladin. The card's part is (a): it picked and followed the giver by the
  one name "Argent Dawn Initiate", so the pick failed (`You should select a creature.` x5), the follow timed out and the
  steps after it could not run. Fix: the giver is picked and followed by either name and clicked by its spawn guid 12593;
  G2's seen takes 16384 or 16395; the R3 entry clauses keep 16384, so R3 stays red (b) when the turn happens.
- **nx-low i1-20261122-222250, Trooper / Spirit / Apparition, the premise `nx pre calm`: failed for all three** (a): the
  Setup turned GM off at the gate, and the pack took the lead at 22:25:02-03 (the Trooper at 22:25:03.784; its SW:P came
  at a+14.97 and a+45.0 counted from that aggro, so its timers are right). It was the pack on the lead, not the guards
  (open question 5). Fix: the lead stays a GM through the Setup and at each step's start (8 s, so a unit that fought him
  evades and resets), the calm read and the pool under GM, then GM off, a fresh player's pick and the push.
- **nx-low, `attack start by <e> on player` within p+6: 0x** (a): the same cause, already in combat. The anchor stays
  the attack start; the clause also takes `target <e> -> player`.
- **nx-low, Spirit, no cast: matched `emote 34 by 16437` (22:27:39)**, and **Apparition, nothing but Scourge Strike:
  matched `melee by 16423 on player` (22:28:24)** (a): ` by <e> ` is in every line of the unit. Fix: the forbid reads cast
  lines only: `by <e> hit on`, the miss words, `no targets`, `by <e> at ` (a targeted start); the Apparition's own 28265
  lines are barred by `without`.
- **nx-low, the Scourge Strike windows: cannot be judged**: only because their anchor never came (the item above).
- **Mode rows on all six:** the expected red (expect_fail). No (d) in this round.

Reruns: all six cards on a C++ world (i1, or i2 / w2), since every card's Mode C++ pattern changed. nx-low still needs
`--timeout 880`.

## Round 2 (the reruns)

Runs on i1 (C++), 2026-11-22, cards at 8e047a7ac. Classes as in round 1. nx-camp i1-20261122-225123, nx-initiate
i1-20261122-231316 and nx-low i1-20261122-231932 are green but for the expected Mode rows.

- **nx-adds i1-20261122-230145, Ghoul, Enrage 8599 in p..p+1.5: 0x** (a): the ghoul had 4532 maximum, not the SHEET's
  4397; the fixed push `.damage 3565` took a 4480 ghoul to `hp- 16141 915/4532` (23:04:24.853), 20.2 per cent, and the
  script casts only below 20. Fix: an `.npc info` read right before the push, the push sized in Lua to 15 per cent of the
  read maximum, its line a premise.
- **nx-adds, Soldier, `target 16298 -> player` in p+6: 0x, the timer clauses unjudged; the zap's answer 28449 at z+6.98,
  before z+7** and **Shocktrooper, Bone Shards 17014 at a+8.5 and a+20.5: out of a+9..a+11.5 and a+21..a+23.5** (a): a
  wild Starving Snickerfang 5984 (guid 0f2e, seen 26 yd from the stand at 23:03:48) attacked each summon at its creation
  (`attack start by 5984 on 16298` 23:04:37.858, `on 16299` 23:05:26.309). The soldier's first victim was the beast: its
  Sunder Armor went on 5984 at 23:04:47.8 and it chased the beast 13 yd toward the shard, so its zap flew 7.0 s. The
  shocktrooper's timers ran from its creation, 2 s before the lead's `.damage 1` took it (its target line 23:05:28.331):
  Bone Shards came at creation+10.0 and +22.0, right for the module. Fix: the Setup clears the stand (the server's clear,
  r 60, a premise on its reply) before the shard is summoned, and the zap's answer window is z+6..z+10.
- **nx-adds, Kill, 28681 twice** (b), defect 4 (D11): `en:405` casts it before `DoKillUnit`, `JustDied` casts it again at
  `en:317`; stays red. **`id: 28681` on the lead** (b), defect 11, now D16.
- **nx-doom i1-20261122-225541, X8 say: `nx say=no`** (b), defect 2 (D9): the Shadow was summoned (`seen 16143`
  22:58:26.265) and nothing said; its say sits in `ShadowOfDoomAI::JustSummoned` (`en:540-548`), which runs only for what the
  Shadow summons; the engineer's own `JustSummoned` (`en:440`) is empty. Stays red. **Kill, 28681 twice** (b), D11; stays
  red.
- **nx-paladin i1-20261122-230654, A4 and A5 "The Lich King brought only small forces": 0x** (a): the page the world sends
  is broadcast_text 12435 "The Scourge brought only small forces to bear against each of Azeroth's capital cities ..."
  (lua 23:09:58.799 and 23:10:03.856); the SHEET's quote was wrong. Fix: the clauses and the SHEET quote the world's text.

Reruns: nx-adds and nx-paladin on a C++ world. nx-doom needs none (its reds are D9 and D11).

## Round 3 (run w2-20261123-040509, nx-adds on w2, C++)

- **Mode C++, `npc_necrotic_shardE) ScriptName` 0x** (card defect): the w2 server is the Windows build, and MSVC's `typeid`
  spells the class out: `AIName: EventAI (struct mod_event_naxxramas::npc_necrotic_shard) ScriptName: npc_necrotic_shard`
  (trt.log 03:05:37.241). The pattern took only GCC's mangled `...18npc_necrotic_shardE)`. Fix: the Mode C++ expect and the
  Mode rows forbid take three shapes, `<class>E) ScriptName`, `::<class>) ScriptName` and ` <class>) ScriptName`; none of
  them matches the ScriptName a rows world keeps. All six cards regenerate (the helper is shared).
- **Soldier T2** (`spell 27579 by 16298` 0x; Sunder Armor 11971 on itself at 04:06:35.945) and **Kill S11** (`spell 28681 by
  16172` twice at 04:07:33.081): module defects 3 and 4, as known. Unchanged.

Reruns: nx-adds on w2 (and on i1 or i2 to see the GCC shape still match).

## Round 4 (the first rows runs: w1 and i3 rows with nc-rows, w2 C++)

Runs of 2026-11-23: nx-adds w1-20261123-042648 (rows) and w2-20261123-043632 (C++, cards 2fb2c83e2), nx-camp
w1-20261123-042946, nx-doom w1-20261123-043144, nx-paladin i3-20261123-051258, nx-initiate i3-20261123-051919, nx-low
i3-20261123-052517. Classes: (a) card, (b) module, (r) rows, (t) tool or runner. Every run played trt ead3f032a (its
trt.log says so); the runner pointer's fallback to af22fabea came after nx-doom had started. af22fabea differs only in
a `.variable` lease read, the Aura of Fear 28315 excuse and the fall-after-teleport rule: none of them touches these reds.

- **nx-camp w1 and nx-low i3: green** (exit 5, only the expected Mode C++). Mode rows holds on every rows run.
- **nx-adds, Soldier T2 `spell 27579 by 16298` 0x** (b), defect 3 (D10): Sunder Armor 11971 on itself at a+15 on both
  worlds (w1 04:28:14.206, w2 04:37:58.328); the rows copy it (`en:701`). **Kill S11 `spell 28681 by 16172` 2x** (b),
  defect 4 (D11): both casts in the same millisecond (w1 04:29:11.142, w2 04:38:55.547), `en:405` then JustDied's
  `en:317`; the rows copy it. **S11 `id: 28681` on the lead 0x** (b), defect 11 (D16): every cast is `no targets`.
  Unchanged: the rows equal the C++ on all three, so the module fix carries both modes.
- **nx-adds w1 and nx-doom w1, Kill, Must-not console error** (r), new D18: `SCRIPT_COMMAND_DESPAWN_CREATURE (script id
  5503616) call for a nullptr or non-creature source` 6x at 04:29:11 (nx-adds) and 4x at 04:35:10 (nx-doom), the
  shard's death second. The DEATH event's START_SCRIPT_FOR_ALL (radius 0, every soldier of the map, alive ones too)
  queues generic 5503616 by guid; a living soldier's own presence tick despawns it first, the queued DESPAWN finds no
  source (`ScriptCommands.cpp:1754-1761`). The C++ (`DespawnAdds`) logs nothing. Not a card fault.
- **nx-doom w1, X8 `nx say=yes end` 0x** (b), defect 2 (D9): `nx say=no end` (lua 04:32:39); the rows copy the dead hook.
- **nx-doom w1, X7 Scourge Strike 28265 in a+117..a+124 0x** (a): the Shadow (seen 04:32:36.030 at -11023.1 -2790.8)
  dropped the lead at 04:33:29.521 (`attack stop`, `target 16143 -> none`) when Fear had run him to -11096.1 -2862.0,
  102 yd from its combat start: `Creature::IsOutOfThreatArea` with ThreatRadius 100 (`mangosd.conf.dist.in:915`). Then it
  fought the wildlife (5984 at 04:34:14). The two C++ runs peaked at 93 and 95 yd (i1-20261122-225541,
  i1-20261122-215158) and kept their strike: chance, not the mode. Fix: the Fight hops the lead back to the stand every
  5 s from r+25 to r+110 (FALLBACK `.go xyz`), past the judged Mind Flay and Fear windows, 10 s before the strike window.
- **nx-paladin and nx-initiate i3, R4 option and page 0x, R5 cast and bag 0x** (r), new D17: the click opened the core's
  greeting with no option ("nx optg n=0 []", "nx txtg text=Greetings Onei", 05:15:35; Orkoi 05:21:54): nc-rows keeps
  `gossip_menu_id 0` on the six givers (its README "Needs the core"). The emissary's tree, rows too, is green.
- **nx-paladin, nx-initiate and nx-low refused on w1 at Setup** (t): the dispatcher tags every card with a `.event` chat
  line as own-world (`rt-attach-cases/dispatcher/tags.py:170`, `needs_own_world` :271) and skips it in a leased run
  (`loop.py:525-528`); trt's lease refuses `event` whole too (`lease.rs:77-101`, the `.event 80` read included). The
  cards need no new field: the dispatcher reads the need from the text, and each header names the global state (the
  event 80 clock). The launch is the gap: `demo/dmpar.sh:24` gives `--trt-owns-world` on w1 / w2 only to a hand list
  (si-*, nw-joust, ei-*, dn-*) without nx-paladin, nx-initiate and nx-low. Card side: the ALONE line now names
  `--trt-owns-world` and the world-wide `.event` lines, and the stale "no rows package exists yet" texts name nc-rows.

Reruns: nx-doom on w1 (rows) and on w2 (C++); nx-paladin, nx-initiate and nx-low on w1 with `--trt-owns-world`, alone.

## Round 5 (after the module fix and nc-rows-2: w2 C++, w1 rows)

Runs of 2026-11-23, cards c5d617af3, trt ead3f032a, module fix/nx-module 3eaadfdc0 on w2, update 20261119190000 on w1:
nx-adds w2-20261123-072823 and w1-20261123-072823, nx-doom w2-20261123-073114 and w1-20261123-073114. Each exit 1 with one
red besides the expected Mode step: Kill.

- **Kill, the red clause is the aura, not the cast.** S11 `spell 28681 by 16172` (mn 1, mx 1) is green on all four: one
  wire line each, `spell 28681 by 16172 no targets` (nx-adds w2 07:30:46.152, w1 07:30:46.499; nx-doom w2 07:34:41.429,
  w1 07:34:41.311). Defect 4 (D11) is fixed on both modes. The red is S11 `id: 28681 ` in `.list auras` on the lead, 0x
  in ka..kae on all four: defect 11 (D16), the `no targets` of the same line. It is not a module defect: 28681's area
  22 / 7 with positive effects takes only units `spell_script_target` names, and that table names creatures only, so
  neither the module nor the rows can reach a player (the core need NX-SOULREV). The modes are equal: one cast at the
  death, no target, no aura.
- **The D18 console errors are gone on w1** (the Must-not console clause of Kill is green in both rows runs).
- **Card change** (a): the aura clause and its premise leave Kill for a new step **Soul Revival** (no actions, it reads
  the Kill's `ka`..`kae`), expect-failed on every world of both modes as the bridge until the core lands it; a pass stays
  green. The cast clause's quote drops "red (two casts) until the module is fixed" and cites JustDied `en:317`, the rule
  `en:400-404` and the rows' 5503611. The header names the one bridge; the other module defects stay un-expect-failed.
  The header change regenerates all six cards; only nx-adds and nx-doom change steps.

Reruns: nx-adds and nx-doom on w2 (C++) and w1 (rows): each should end exit 5 (the Mode step and Soul Revival expected).
