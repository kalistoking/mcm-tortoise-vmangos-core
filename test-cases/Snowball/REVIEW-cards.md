# Snowball card review (tc/sb-cards at b3f347bb2, rebased on fork/tc/cards-new-way ec2425b51), 2026-11-21

Scope: the two cards built by `test-cases/Snowball/sb_cards.py`:
- sb-lock (One and the bystander Two): Setup, Fight, Kill, Dies, Restore;
- sb-caster (One): Setup, Fight, Frost, Restore.

It was checked against:
- SHEET.md, all sections (W, F, K, S, G rows; the D table; plan 5 / 5.1; defects 8.2; R1; open checks; DECISIONS). These
  decisions are in force over its defaults:
  - items 1 (the DRRS `if` without braces that guards `SetRespawnDelay`) and 2 (the heal timer not reset at a lock) get a
    module fix that the rows copy;
  - items 3-9 are notes;
  - rows equal the C++;
  - D4 is not settled, so every window holds the C++'s range exactly.
- The module at fork/1181dev, `boss_snowball.cpp`:
  - `SetDefaults`: the lock at 15 s, heal 1 s, breath 3 s, block 22 s, kick 3 s, knock 2 s, Blizzard 4 s, and 6 fire hits;
  - `JustDied`: the braceless `if` skips only `SetRespawnDelay`, while `SetRespawnTime` and `SaveRespawnTime` still run;
  - `SpellHit`: the fire unlock does not touch `Heal_Timer`; the frost count;
  - `UpdateAI`: the frozen branch returns before every timer; the heal unlock sets `Heal_Timer = 1000`; the lock does not.
- The core at fork/1181dev:
  - `Creature::GetHostileCasterInRange` → `WorldObject::IsInRange(min 0, max 8)`: a min of 0 skips the edge test, and the
    max is 8 plus both bounding radii;
  - `Unit::IsCaster` (a Paladin counts only with 20216, or while casting);
  - `CreatureAI::CanCastSpell` has no immunity test, so the knock is cast at a shielded One;
  - `HandleGodCommand` acts on the selected player;
  - `.npc info`: string 539 `Faction: %u.` / `Entry: %u.`, and 582 `SpawnTime: Full:%s Remain:%s` with the short
    `secsToTimeString` (`5h12m3s`, no spaces) of `GetRespawnDelay()` and `GetRespawnTimeEx() - now`;
  - strings 467 / 468 (`.list auras`) and 1034 / 1505 (`AIName: `).
- The world rows on 1181dev:
  - creature 2573642: map 813, (-3236.91, 958.555, 84.38), spawntimesecs 18000-21600, movement_type 1 with wander 5, spawn_flags 0;
  - template 50112: display 10278 (bounding 1.3, combat reach 1.625) at scale 3.2, 817056 hp;
  - the spell rows 2136, 116, 865, 1020, 10887, 20216, 22479, 22856, 23131, 25677, 26607, 28479, 28498 (amplitude 2000,
    trigger 28479) and 30094.
- The runner (`judge.rs`, `timeline.rs`, `wire.rs`, `session.rs`):
  - `anchor_on` takes the first line from `after` or the step start;
  - an `until`'s own `mark` with offset 0 opens its windows `MARK_LEAD_MS` (2 s) early, and a plain `mark` does not;
  - an `until` that reaches its max goes on (`gave_up`);
  - `expect_fail` marks only a Failed non-control step, and a broken premise makes the step cannot judge;
  - the wire has `melee by X on Y`, `hp+`/`hp-` once a frame for units within 60 yd, and `go+`/`go-`;
  - the melee band for this boss: inside 4.16 yd, edge 7.03 yd, stand 5.6 yd from the centre.
- The models: Pompa and Nerubian-Overseer (their reviews and the first lab round w2-20261121-093344), Bloody-Coins,
  Silithus, Moonglade, Burning-Steppes, and `test-cases/README.md`.

There was no DB access, no lab run, no game client and no sub-agent. The fixes are in the generator only, and both cards were
regenerated from it.

## Verdict

| card | verdict |
|---|---|
| sb-lock | **GO** after the fixes below |
| sb-caster | **GO** after the fixes below |

Tool checks after the fixes:
- `python -I test-cases/Snowball/sb_cards.py`, then `--check`: up to date, 2 cards; the generator is LF.
- `lint-cards test-cases/Snowball`: 2 cards, 0 errors.
- `play --dry` on both cards: ok.

There is no `card-stages.toml` on the branch.

## Findings and fixes

### F1 (sb-lock, Fight). F6 was anchored on the wrong lock
`sp(28479, 1, 24, anchor="spell 22856 by 50112")` took the first Ice Lock line of the step. That is the first lock at a+15,
which is fire-unlocked, so it gets no Mass Frostbolt. Its window a+16..a+40 ends before the second lock's heal unlock at about
u+28..u+45, so the clause was red on every C++ run.

**Fix:** `sp()` takes `after`. F6 is anchored on the first Ice Lock after `h6e` (1.5 s after the 6th fire hit), which is the
second lock. The quote also says that the line count is 2 because Two is hit too.

### F2 (sb-lock, Fight). F7's fixed time window missed the fire count
The Frost Reflector was expected in a fixed a+26.5..a+30, and its absence before the 5th cast was read as `c0`+4.5. Fire Blast
misses a level 63 boss about 17 % of the time, so the 6th landed hit moves later by one cast per miss. One or more misses in six
casts (about two runs in three) put the reflector out of the window.

**Fix:** marks at the client's 5th landed hit (`h5`) and 1.5 s after the 6th (`h6e`), with:
- `F(U, after c0, before h5)`;
- `E(U, after h5, before h6e, 1..1)`;
- the Lua count (exactly 6 hits before the gain) kept.

Both marks are plain marks, so they get no 2 s lead.

### F3 (sb-lock, Fight). Module defect 2 can be met, and is now judged
The builder said that no step meets item 2. It does:
- After a fire unlock, `Heal_Timer` keeps what was left of the heal second (`SpellHit` does not reset it, and the lock branch
  does not either).
- So the second lock's first heal tick comes r = 1 - (hit - last tick) after the lock, against 1.0 s fixed.
- One alone can make r short by phasing the unlocking hit.

**Fix:**
- The watcher frame records every rise of the selected boss's health by more than half a point (`OnUpdate`, 100 * UnitHealth /
  UnitHealthMax).
- The fire loop casts once a heal tick, 0.35 s after the rise is seen. That puts the 6th hit 0.4-0.6 s after the tick, so r is
  about 0.4-0.6 s.
- The r2 read prints `trth2()`, the first rise at or after the second lock's emote:
  - `h2=ok` at 0.9..1.9 s: the C++'s fresh 1000 ms, up to 0.4 s of update and transport, and 0.5 s of a rows tick;
  - `h2=early` below 0.9 s, which proves the stale timer whatever the phase;
  - `h2=late` above 1.9 s;
  - `h2=unphased` when the hit's phase was outside 0.25..0.8 s, the loop's own miss, which proves nothing.
- The clause `E("h2=ok ")` judges the FIXED behaviour (F5, D8, item 2). It is red on a C++ world until fix/snowball-module
  lands, and there is no `expect_fail` on C++. On rows it lies inside the Fight's `expect_fail` until R1.
- The headers are rewritten: D8 is the module's own defect, not an open core difference.

### F4 (both). The health percent assumed a client that sees per cent
`trtpct()` rounded `UnitHealth('target')`. With raw values (the Pompa F4 lesson), the h0 premise (78..80), F5 (+3..5), F6
(>= 99) and sb-caster's r14 premise would all have read wrong.

**Fix:** 100 * UnitHealth / UnitHealthMax, which is right for both.

### F5 (sb-caster, Fight). `StopAttack()` is nil in benilla
The stop of the swing at the first hit or a+2 raised a Lua error at every poll. The swing never stopped, the boss fell below 99 %,
and F6 (the heal unlock at a+16) was lost to the r14 premise.

**Fix:** `if trtSwing then AttackTarget() end` (AttackTarget toggles a running swing off).

### F6 (sb-lock, Fight). F4's silence of the melee is on the wire too
The pull's quote said that melee is not on the wire. It is (`melee by 50112 on player`).

**Fix:**
- a wire forbid `melee by 50112 ` in a+16.5..a+21, beside the Lua count;
- the quote corrected.

### F7 (sb-caster, Frost). Berserk's window opened 2 s before the emote
`em` was the `until`'s own mark, so `after = "em"` opened its window `MARK_LEAD_MS` (2 s) early. That window can count a Mass
Frostbolt from before the emote.

**Fix:** a plain `mark("em")` right after the loop, so the window is em..em+9.5. That holds 4 or 5 of Berserk's bolts, which
come every 2 s.

### F8 (sb-lock, Setup). The bystander's pool
Two was god mode only, which floors him at 1 hp. A hurt bot that heals with a cast time is a caster to `Unit::IsCaster` while it
casts. If he is on the threat list, the knock or Blizzard can go to him, and F14 / F16 turn red for a reason outside the subject.

**Fix:** `.modify hp 500000` on Two in the Setup. He logs out in the Restore, so his pool is recomputed.

## The builder's deviations

| deviation | decision |
|---|---|
| Pull and Fight one step | accepted: every timer window hangs on the attack line, which a later step cannot read |
| Dies its own step | accepted: its green on both modes stays apart from Kill's fixed-behaviour red on C++ |
| no `companion` key, Two added by hand | accepted: Two must be ungrouped and stand 15 yd east, more than 6 yd from the boss, to get the block |
| emote and melee silences as Lua counts | accepted, with a premise that the recorder heard system lines in the same window; F4 now also has a wire forbid |
| caster Frost mark = the emote's moment to half a second | accepted, as a plain mark (F7) |
| no `.god off` in the Restore | accepted: the linter refuses it outside a card about One's death; god mode stays by rule |
| floor tsv header only, hops from the boss's `.gps` | accepted: every hop is a FALLBACK relative to the boss's live spot (it wanders 5 yd, movement_type 1), on flat open ground; the lint reports them as built at run time, not checked. It is stable because the melee hold brings One in from the stand |

## Windows by hand (C++ timer, window)

All times are counted from a, the boss's attack line. "Unfrozen" means fight time while the boss is not locked.

**sb-lock:**
- F1, the breath (3 s): a+2..4.5. The repeat is 6-16 s, judged as none in 1..5.5 s after the first and at least 2 in a+2..36.
  The unlock lands at a+27..31 in about 98 % of runs, at a 17 % miss rate.
- F2, the lock (15 s): a+14..16.5.
- F4, the frozen silence (no breath, no swing): a+16.5..21.
- F5, the heal of +1 a second: +3..5 points between a+17 and a+21.
- F7, the reflector: between h5 and h6e.
- F19, the Nova at 22 s unfrozen, i.e. u+7: u+6..8.5.
- F21:
  - go+: exactly 1 in u+6..9;
  - go-: 23..43.5 s after it, since the despawn time is `Block_Event_Timer / 1000`, 24-42 s in whole seconds;
  - the second block event (u+40 or later) comes after these windows.
- F3, the next lock (20-35 s unfrozen): u+19..36.5.
- F6, the heal unlock (about 92 % back to 100 %, about 9 ticks): l2+1..25, with `pct99` at l2+20.
- Item 2: 0.9..1.9 s after the second lock's emote.
- F14, F16, F17 forbids: a..a+86. The timers re-check every 200 / 150 / 3000 ms and find no caster.
- K1: rng 5-6 h on both modes; eq (|Full - Remain| <= 90 s) is the fixed behaviour.
  - Unfixed, Full is the load-time draw and Remain is the new draw, so it is about 97 % red.
  - Fixed, and on rows, they are one draw (about 3 s apart).

**sb-caster:**
- F14, the knock (2 s, then every 1.5 s at a caster): first in a+1..3.5, second 1.3..2 s later, 7-10 in a+1..14.5.
- F17, the mana check (3 s): the "irritated" emote in a+2..4.5, then Pummel and "senses" in a+5..7.5, a+8..10.5 and a+11..13.5.
  One is held 4.2-7 yd from the centre, which is always inside 8 yd plus the radii.
- F16, Blizzard (4 s, then 8 s): a+3..5.5 and a+11..13.5.
- F2, the lock: a+14..16.5.
- F6, the heal unlock (a fresh timer, the boss above 99 %): a+15..17.5.
- F19, the Nova (22 s unfrozen plus the 1 s frozen): a+22..24.5.
- F20, no go+: a+22..26.
- F3: 19.5..38 s from the first lock's emote to the second's (20-35 s unfrozen plus the frozen second).
- F10, the frost emote: exactly 30 landed hits at its time, within 1.5 s of the 30th.
- F11, Berserk's bolts: 3-5 in em..em+9.5.

**Other window checks:**
- Every closing mark ends after a 1 s margin past its Lua line, and the generator adds the margin.
- The only `wait_for` is the pull's attack line, which both modes produce.
- No chat forbid stands without a recorder premise.
- "Snowball dies." is counted only in Dies, after the FALLBACK `.die`, with the recorded count 1.

## Rows

The `expect_fail` lists:
- sb-lock: i3 and w1 `["Fight"]`;
- sb-caster: i3 and w1 `["Fight", "Frost"]`.

Outside them, everything is green on a rows world with the default AI:
- **Setup:** the AI class is in `ROWS_AI`; the template's 26000 is on the boss; the yetis, the stand and Two.
- **Kill:** `m_respawnTime` is now plus the spawn's own 5-6 h draw, so rng and eq are ok.
- **Dies.**
- **Restore.**

On rows the Fight's loops run to their max (no lock and no heal rises: about 290 s, under the step's 420 s). They go on as
`gave_up` without stopping the timeline, and Kill finds the living boss. An `expect_fail` step that falls to cannot judge is not
asked to fail, and the run's exit code stays 0 or 5 (the Pompa F-row on the runner).

## Setup, Restore, world

- **Setup:**
  - the GM hop to 2573642 (no player way into map 813);
  - the four nearest yetis are killed by `.die`, and they return after 300 s;
  - the stand is 3 yd east of the boss's live spot, on the open side;
  - from `.gm off` the walk in, the pull and the swing are One's.
- **Two:**
  - a bot sent to Stormwind while offline, then added, revived and summoned 15 yd east;
  - ungrouped, with god mode and a 500000 pool;
  - in the Restore his auras are removed, he is sent to Stormwind and he is removed with `.bot remove`. Nothing about him is
    left on the world.
- **Restore:**
  - `.respawn` while the selection is the dead boss, so `Respawn()` saves creature_respawn 0. No 5-6 h timer is left for the
    other card.
  - `.go creature` to the respawned boss before the read (it appears at its spawn).
  - sb-lock waits 44 s for the blocks.
  - The auras are removed, 20216 is unlearned, and the pools are back.
  - The live object keeps the delay that its last death set (the fixed module) or its load draw, until a restart. That is
    harmless.
- **NOT WITH** each other: the boss is unique, and each card kills or locks it. No global state is changed, so no `RUN WITH`
  line and no world alone.

## Module fix (fix/snowball-module; the rows copy it)

- **Item 1:** braces around the DRRS scale, so `SetRespawnDelay(x)` always runs. Judged by sb-lock Kill `eq=ok`.
- **Item 2:** `Heal_Timer = 1000` where the lock is set (the `IceBlock_Timer` branch). Judged by sb-lock Fight `h2=ok`.

## Lab points (first run)

- The benilla emote and combat-log texts.
- `OnUpdate` on the watcher frame.
- The phase printed as `ph=`.
- The bot's own moves: a bot that walks into melee range gets no block, and F21 names it.
- A third lock's Mass Frostbolt inside Berserk's window: F11's upper bound of 5 holds one.

## Round 1 fixes (2026-11-21; runs: sb-lock C++ w2-20261121-104401, rows w1-20261121-104417; sb-caster C++ w2-20261121-105347, rows w1-20261121-105838)

The Lua line prefix is now the card family's own: `no ` became `sb ` in every Lua return and every lua clause.

### R1-1 (both cards, both modes, Setup): `yk n=4` could not be judged. Card fault
**Evidence:** all four runs printed `no yk n=1 end`. In the sb-lock C++ run, the wire shows one yeti kill,
`hp- 61135 0/3518` at 10:44:32 (guid ...2745d2, spawn -3231.2 939.1, 20 yd south of the boss). After that, only the
14-pick maximum ended the loop.

**Cause:** `TargetByName` takes the nearest unit of the name, and a corpse counts. After the first kill, every pick
returned the corpse of 2745d2, so the loop never reached a second yeti. In the four runs' wire paths, every other yeti
stayed 33.9 yd or more from the boss's spot and 31.6 yd or more from One's stand, which is beyond the 23 yd pull. The
four-kill premise was therefore both impossible and unnecessary.

**Change:** the loop now kills the nearest yeti only while it is alive and within 30 yd (`CheckInteractDistance` 4). It
ends on a corpse, on a yeti beyond 30 yd, on no yeti at all, or after 8 picks. It prints
`sb yk near=<0|1> n=<kills> last=<corpse|far|none|max> end`. The premise is `sb yk near=0 `. One limit remains: a living
yeti behind the nearest corpse is not seen. The Pull's forbid on any other attacker names such a yeti. The texts no longer
say "four yetis".

### R1-2 (sb-lock C++, Fight): F21 `go+ 181247` 0x. Card fault (setup)
**Evidence:**
- The block event was reached. F19 is green: `spell 30094 by 50112 Resist on player-64` at 10:46:18.000.
- The bystander Two did not stay where he was summoned. He followed One to the stand (`move player-64 run to -3235.0
  958.7` from 10:45:27), joined the fight (`attack start by player-64 on 50112` at 10:45:41) and Taunted.
- He was in melee from 10:45:41 to 10:47:22 (`melee by player-64 on 50112`), so he was in melee at the Nova.

**Cause:** the block event (`bsb:256-264`) skips a player with `GetDistance2d(boss) <= 6`. That distance subtracts both
bounding radii, and the boss's radius is 4.16 at scale 3.2. A player in melee is always skipped, so the event spawned no
block and gave Two no root 865 (F20 red, F21 go- could not be judged). The GO line format is right (`go+ <entry> state ..`
from `wire.rs`), and the module spawns the block whenever the test passes.

**Change:**
- Two's stand is a floor-table point, `.go xyz -3225.59 947.29 89.76 813`, 16 yd south-east of the boss's spawn. Its
  centre is about 11.5 yd beyond the event's 6 yd, and every yeti path but the killed one's stays 34 yd or more from it.
- After `.bot summon Two`, the card sends `.bot strategy +stay Two` and then `.bot strategy +passive Two`. The passive
  multiplier allows only the stay, follow and chat-shortcut actions: no swing and no Taunt.
- A `.gps` read of Two (premise `sb tp ok`, 12 yd or more from s0) runs in the Setup and again at u+10.5, after the event.
- The Restore sends `.bot strategy -passive Two` and `-stay Two` before the remove, because both are saved with the bot.

### R1-3 (sb-caster C++, Fight and Frost): F14 knock 25677 0x, F12 `irr=1 fe=1` 0x. Card fault (the lead)
**Evidence:**
- The wire shows `auras player: 2457` (Battle Stance), so One is a Warrior.
- `.learn 20216` worked (`no df=yes end`), and One was the victim on the threat list (`attack start by 50112 on player`).
- There are 0 lines of 25677, 26607 or 10887.
- The Lua reads are `no r17 irr=0 irrall=0 se1=0 se2=0 se3=0 lk=1 end` and `no rz irr=0 fe=1 end`.

**Cause:** `Unit::IsCaster` (`U:11305-11329`) returns false for `CLASS_WARRIOR` before any spell test. Divine Favor makes
only a Paladin a caster (`U:11324`). The knock (a random caster on the threat list), Blizzard and the mana check
(`GetHostileCasterInRange`) all need a caster, so the "irritated" emote of F12 never came either. This is no module fault.

**Change:**
- The card is led by Pali, the Human Paladin (`party = ["Pali"]`). Its text says Pali where the lead is meant.
- New premise `sb cls=Paladin end` (`UnitClass`).
- The spellbook is read before the kit (`sb df0=`), and the Restore unlearns 20216 only if the kit gave it. The Restore
  clause is `sb dg=ok end`: the spellbook is back as the Setup found it.
- The rows `expect_fail`s stay.

### Premise texts against the runs
Every lua clause of both cards was checked against the Lua that its window runs, and against the four runs' lua.log
(with `no ` read as `sb `):
- Each text is a prefix or a part of a line that an action in the same window returns.
- One text could never match: the sb-lock `sb r2 l2=ok `, because the read prints `sb l2=ok pct99=.. h2=..`. It is now
  `sb l2=ok `.
- The new texts (`yk near=0`, `tp ok`, `cls=Paladin`, `df0=`, `dg=ok`) come from the code in their windows.

### For the module fix
- **Item 2 (the heal timer):** the C++ run met it as predicted, with `h2=early d=0.43 ph=0.62`.
- **Item 1 (the respawn draw):** Kill's `eq=ok` was green on the C++ run (`full=20802 rem=20782`), against the
  prediction that it would be red until the fix. Either the C++ path draws once here or the defect needs a different
  reading. The module fix should check this before it claims item 1.

## Round 2 fixes (2026-11-21; runs: sb-lock C++ w2-20261121-114819, rows w1-20261121-114819; sb-caster C++ w2-20261121-115749, rows w1-20261121-120234)

Setup was green on all four runs.

### R2-1 (sb-lock C++, Fight): F5 `h2=ok` 0x. Module item 2, no change
**Evidence:** `h2=early d=0.48 ph=0.65`. The phase is inside 0.25-0.8 s, so the fire loop did its part. The second lock's
first heal tick came 0.48 s after its emote, which is what is left of the stale heal second.

**Cause:** module defect 2 (`Heal_Timer` is not reset at a lock), as round 1 found (`d=0.43 ph=0.62`). Nothing else is
in the lines. The clause judges the fixed behaviour. It stays red on a C++ world until its module is built with the fix
(f4539ec06 on 1181dev sets `Heal_Timer = 1000` at the lock). It is no `expect_fail`.

### R2-2 (sb-lock C++, Kill): K1 `eq=ok` 0x. Module item 1, and the clause was too loose (card fault)
**Evidence:**
- C++ round 2: `sb sp rng=ok eq=off full=19745 rem=19058`. The Setup's living boss showed `Full:5h29m5s` (19745). The
  stored delay is the load-time draw, the time left is a new draw, 687 s apart.
- C++ round 1: `full=20802 rem=20782`, 20 s apart, about 4 s after the `.die`.
- Rows round 2: `full=19777 rem=19773` (f0 19777), about 4.1 s after the `.die`.

**Cause:** module defect 1. The DRRS `if` without braces skips `SetRespawnDelay`, so Full and Remain are two
independent draws of 5-6 h. The 90 s tolerance let two independent draws pass by chance (about 1 in 20). Round 1's green
was such a chance, so the round 1 note "For the module fix: item 1" is withdrawn: the module does have the defect.

**Change:**
- `DIE_IF_ALIVE` stamps `trtDd` at the `.die`, and the SpawnTime parse stamps `trtSpT` when the reply arrives.
- `trtsp` reads `eq=ok` only when (Full - Remain) is within 3 s of `el = trtSpT - trtDd`. It also prints `el`, `dlt`,
  and `f0` (the Setup's stored delay, kept by the Kill's arm).
- Against the three runs, the new clause gives:

  | Run | dlt | Result |
  |---|---|---|
  | rows | -0.1 | ok |
  | C++ round 2 | 683 | off |
  | C++ round 1 | about 16 | off |

- The quote and the header say this clause is red on a C++ world until the fix is built in. It is no `expect_fail`.

### R2-3 (sb-lock rows, Fight): the forbid `melee by 50112` at a+16.5, F2 0x. The world (no rows), no change
**Evidence:**
- The AI read is a plain default AI. There is no 22856, so there is no lock, and the boss swings on at a+16.5.
- Every other Fight red is also one of the abilities missing.
- Kill, Dies and Restore were green: `eq=ok` with `dlt` -0.1.

**Cause:** the rows were not applied, so the reds were the expected `expect_fail`. No step outside the Fight went red.
That `expect_fail` is now gone (below).

### R2-4 (sb-caster C++, Fight and Frost): the yeti forbid, F17, F19, F10, F3, F12. Card fault (Divine Shield)
**Evidence:**
- Every knock was `spell 25677 by 50112 hit on player` (47 of them) while Divine Shield 1020 was on.
- `r17 irr=0 irrall=1 se1=0 se2=0 se3=0 lk=1`: the first mana check missed its window, and no Pummel came.
- `attack start by 61135 on player` came 9 s after the boss's attack.
- There was no Frost Nova 30094 in a+22..a+24.5.
- The Frost step showed `sb fe n30=off42`, `sb l2=off99.3`, and `rz irr=3 fe=1`.

**Cause:**
- Divine Shield does not stop the knock's throw. `Unit::KnockBackFrom` and `KnockBack` return only for
  `UNIT_STAT_STUNNED | UNIT_STAT_ROOT`.
- Pali was thrown out of `GetHostileCasterInRange(0, 8)`. The 3 s check then lost its tries, so there was no
  "senses" and no Pummel.
- He was also thrown towards the yetis, and one pulled.
- The boss's chase and the yeti broke the fight. The Nova did not come in its window, the frost count ran long (42), the
  second lock came late, and "irritated" came three times.
- The lead (a Paladin with 20216) is right: the knock and Blizzard went to him.
- Blizzard is `DoCast` without a check. It goes out whether Pali is immune or not, so dropping the shield moves no boss
  timer.

**Change:**
- Pali is rooted by `.aura 23973` (Root Self: endless, aura 26 MOD_ROOT, no interrupt flags) once, in reach, before the
  swing.
- A `.list auras` read (`rt`) carries the premises `Target unit has ` and `id: 23973 `.
- All Divine Shield gives are gone (the pull, the three Fight holds, the Frost loop's states). The frost loop now only
  re-picks the boss and casts.
- The Restore sends `.unaura 23973` and forbids `id: 23973 `.
- God mode and the 500000 pool carry the damage.
- s1 to `a` was 8.4 s in both caster runs. The read adds about 3 s against the 20 s `wait_for`.

Lab point: whether a later aura from the boss breaks the root. A broken root would again show as a yeti or a missed mana
check.

### R2-5 (sb-caster rows): Fight and Frost red as expected, the rest green
The AI read showed the default AI, and Setup and Restore were green. Nothing else went red.

### Rows applied: `expect_fail` dropped
- The rows update 20261118800000 (ids 5502301-5502369, fork/1181dev a40cc4acb) is in `depends` on both cards. It sits
  beside the module and the crate.
- `expect_fail` is empty on both: the sb-lock Fight, and the sb-caster Fight and Frost.
- The KNOWN FAILS say the rows equal the C++ as fixed. The module's README (8ceadfbb0) names two differences, the 1 %
  heal's rounding and the ice block's height, and no clause reads either of them.
- On a C++ world until its module is built with the fix, two steps stay red: sb-lock Fight (`h2=ok`, item 2) and
  sb-lock Kill (`eq=ok`, item 1).

### Checks
- `python -I test-cases/Snowball/sb_cards.py --check` reports `up to date: 2 cards`.
- `lint-cards` reports `total: 2 cards, 2 clean, 0 errors`.
- `play --dry` reports `ok: the card resolves and is self-contained` for both cards.

## Round 3 fixes

### R3-1 (rows, both cards): the console error `Failed to find target ... 5502316`. Rows defect, delta 20261118830000
**Evidence:** both sb-lock rows runs (w1-20261121-125143, i3-20261121-125501) went red only on `forbid_err`, by
`FindScriptTargets: Failed to find target for script with id 5502316 (target_type: 36)`. They logged 21 and 22 lines.
The sb-caster rows runs logged none, because the caster is always within 8 yd.

**Cause:** step 0 of creature_ai_scripts 5502315 and 5502316 searches the threat list for a caster within 8 yd. When
there is none, the abort flag 8 ends the script, as the C++ (`bsb:209`) does nothing. Without the skip flag 16 the core
also logs every miss (`Map.cpp` `FindScriptFinalTargets`).

**Change:** the package `sb-rows-2` (update 20261118830000) sets data_flags 8 -> 24 on both steps. The WHERE carries the
whole old row, and the undo sets 8 back. The package README lists every other search of the rows and why it stays. The
delta joins `depends` once it lands on the line; until then the sb-lock rows Kill and Fight keep this red.

### R3-2 (sb-lock C++ w2-20261121-125143): `sb tp ok` 0x in tp and tq, F19 and F20 red. Card fault (the stand)
**Evidence:**
- Two was 11.1 yd from s0. On the other worlds he was 13.2 (i1), 16.5 (w1) and 15.0 (i3).
- s0 drifts up to 5 yd from the spawn, because the boss wanders.
- `.bot summon` lands Two about 5 yd from One, and his follow brings him back to 2.2-3.2 yd off the stand before `+stay`.
- Every Frost Breath of every sb-lock run hit Two at 16 yd (30 of 30: `spell 22479 by 50112 hit on player-N`).
- The breath's damage breaks the root 865: w1 shows `aura- player-54 865` 51 ms after a breath hit, and w2's second
  event shows the same.
- In w2 the first block event (go+ at 12:53:53.425) fell 0.1 s before a breath hit on Two. The root 865 was gone before
  the client saw it, so F20 was red.

**Cause:**
- The 12 yd premise fails by chance: the wander plus the summon offset.
- The F20 read at u+10.5 is chance-bound as long as Two is inside the breath's reach. The reach is a 20 yd cone radius
  (SpellRadius 9) plus both bounding radii, 24.6 yd.

**Change:**
- Two's stand is now 34 yd from the spawn on the same south-east bearing, `.go xyz -3212.81 934.57 91.92 813` (floor
  table: the flat ground above the boss's hollow).
- The `tp` and `tq` premises ask 25 yd or more from s0. The worst case is 25.8 yd.
- Every yeti path in the runs stays 42 yd or more from the stand (the killed yeti aside). The block event's 50 yd still
  holds him.
- Lab point: whether a `+stay` bot 34 yd from his master stays put.

**F19, reported, not worked around:** the w2 Nova 30094 was lost. The block event came 0.23 s into a Frost Breath cast
(start 12:53:53.195). `DoCastAOE(30094)` has no check and fails while the boss casts; the roots and blocks still come
(`bsb:252-274`). This is module behaviour, with about 2 % chance per event (a 250 ms cast in every 6-16 s).

### R3-3 (sb-caster C++ i1-20261121-130704, Fight): F16 second Blizzard 0x. Card fault (the C++ timer)
**Evidence:**
- Blizzard came at a+4 (13:10:07.567) and next at a+21 (13:10:24.609).
- At a+12 the mana check's Crowd Pummel started at 13:10:15.586, in the update where Blizzard was due.
- w2 and i3 show a+4, a+12 and a+21. In w2 Blizzard was one update before the Pummel.

**Cause:**
- `UpdateAI` runs the mana check before Blizzard. The Pummel's cast is still in flight, so `DoCast(BLIZZARD)` fails.
- `Blizzard_Timer = 8000` is set either way (`bsb:232-250`), so the try is lost.
- The a+21 try is the next one either way: a+20 plus the frozen second.

**Change:** F16's second clause is 1 to 2 Blizzards in a+11..a+22.5. The TIMELINE says a+4, a+12 and a+21, and that a
try in the update of a Pummel or a knock is lost.

### R3-4 (sb-caster C++ i1-20261121-130704, Restore): `sb rs=sent` 0x. Card fault (a fixed wait)
**Evidence:**
- `sb die=sent` at 13:11:31.281. The boss's `hp- 50112 0/817056` reached the client at 13:11:33.851, in a batch after
  2.8 s without packets.
- The `rs` read ran in that same frame and found the boss alive (`sb rs=none`).
- The clock read of the run shows a 1.16 s round trip.

**Cause:** the 2 s wait after the `.die` was shorter than the reply's way.

**Change:** `die_wait()` waits for the boss's death, polling every 0.25 s for up to 10 s, after each `DIE_IF_ALIVE`. It
is used in the sb-caster Restore and the sb-lock Kill. The Kill's `el` is measured from `trtDd`, so it is unaffected.

### R3-5 (sb-caster rows w1-20261121-130113, Fight): the Pull's `attack start by 50112` never came. Card fault (the stand)
**Evidence:**
- Pali landed 3.0 yd from s0 and was rooted at 13:02:14.707.
- At 13:02:15.906 the boss wandered (`move 50112 walk to -3240.3 961.2`) to 8.4 yd from him.
- At 13:02:18.923 the wire shows `attack start by player on 50112`, then `swing refused: range`.
- No yeti attacked.

**Cause:** the root holds the lead where he stood, s0 + 3 yd east, while the wandering boss can be 10 yd from that spot.
This is the same on both modes, so it is not a rows defect.

**Change:**
- The caster card's stand is the boss's spawn point, `.go xyz -3236.91 958.56 84.63 813`.
- The premise is `sb st ok` within 1.5 yd of it.
- The root is sent right after the hop, before the melee hold. The boss wanders at most 5 yd from the spawn (5.0 at most
  in every run), within the 5 yd melee minimum.

### Rows reds explained
- sb-lock rows: only R3-1.
- sb-caster rows: only R3-5. i3-20261121-130642 was green.
- Nothing carries `expect_fail`.

### Checks (round 3)
- `python -I test-cases/Snowball/sb_cards.py --check` reports `up to date: 2 cards`.
- `lint-cards` reports `total: 2 cards, 2 clean, 0 errors`.
- `play --dry` reports `ok: the card resolves and is self-contained` for both cards.
