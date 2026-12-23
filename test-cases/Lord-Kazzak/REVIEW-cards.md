# Lord Kazzak card review (tc/kz-cards at 335f95885, on tc/cards-new-way), 2026-11-21

Scope: the one card built by `test-cases/Lord-Kazzak/kz_cards.py`, kz-kazzak (One: Setup, Kill, Corpse, Respawn, Reset pull, Soul,
Home, Fight, Reborn, Restore).

It was checked against:
- SHEET.md, all sections (the M rows W2, A1-A6, F1, F3-F8, F10, K1, K5; plan 5.1; the timing rule; defects 8.2; R1; DECISIONS), with
  the decisions in force over its defaults: module defects 1 (JustRespawned skips `Reset()`) and 2 (the "REUSE ME" frenzy say, to be
  broadcast 1191 as an emote) get a module fix that the rows copy; rows equal the C++; D6 open with a core request; no window widened
  for a rows form; the lost volleys stay as the C++ has them;
- the module at fork/1181dev (`boss_lord_kazzak.cpp`): Reset (volley 8-12 s, Cleave 3, Thunderclap 4-8, Void Bolt 10, Mark 10,
  enrage 180, Reflection 12), Aggro (the enrage timer only on `first_aggro`), KilledUnit (Capture Soul by DoCastSpellIfCan, then the
  yell), JustRespawned (the intro yell only), UpdateAI in its order (the volley by DoCast and re-armed whatever the result, 1 s once
  enraged; Cleave, Thunderclap, Void Bolt, the Mark and the Reflection by DoCastSpellIfCan and re-armed on CAST_OK; the frenzy text on
  every enrage fire, the supreme yell on the first);
- the core at fork/1181dev: `Player::SetGameMaster` (threat offline, CombatStop: the boss evades and `Reset()` runs),
  `HandleRespawnCommand` (a selected corpse respawns; the grid-wide respawn only with no server selection), `Creature::Respawn`
  (the saved respawn cleared, `JustRespawned`, the spawn point), `HandleGodCommand` (a selected player first), `HandleDieCommand`,
  `.npc info` (539, 582 `SpawnTime: Full:%s Remain:%s`, `secsToTimeString(.., true)`), `.npc aiinfo` (1505 `AIName: %s (%s)
  ScriptName: %s`), `.list auras` (467, 468), `IsNonMeleeSpellCasted(false)` (the melee slot and missiles left out), creature
  melee (no swing while a cast runs);
- the spell rows of 8078, 16044, 21054, 21056, 21058, 21063, 21341, 22709: only Thunderclap starts a global cooldown (category 133,
  1500 ms) and only the volley (category 133) waits on it; Cleave is an on-next-swing spell; Void Bolt has a 4 s cast; the Mark and
  the Reflection have no cooldown category;
- the runner (`judge.rs`, `card.rs`, `wire.rs`), read only: `anchor_on` takes the first line from `after` (an anchor never seen is
  cannot judge), a step's aggregate is a broken premise over Failed over cannot judge, `expect_fail` marks only a Failed non-control
  step, the wire line forms (`spell <id> by <who> <hit|miss word> on <target>`, one line per target; `start <id> by`; `attack start by`);
- the models: `test-cases/Pompa/po_cards.py` (its round 4 kill queue), `test-cases/Turtlhu/REVIEW-cards.md`,
  `test-cases/Nerubian-Overseer/no_cards.py`, and `test-cases/README.md`.

Every timer window was also run against a Monte Carlo of the module's own timeline (UpdateAI in its order, a world tick of 50-110 ms,
the 4 s Void Bolt bar, the Thunderclap cooldown on the volley, Cleave on the next swing, no swing during a cast; 5000-12000 fights).

There was no DB access, no lab run, no game client and no sub-agent. The fixes are in the generator only, and the card was regenerated
from it.

## Tool checks after the fixes

- `python -I test-cases/Lord-Kazzak/kz_cards.py`: wrote 1 card; `--check`: up to date.
- `trt.exe lint-cards test-cases/Lord-Kazzak`: 1 card, 1 clean, 0 errors (3 floor points checked).
- `trt.exe play --dry` (dist trt-0.2.1-667b0e00d-b383b27b03): 10 steps, ok.
- The generator and the card are LF, no control characters.
- No `card-stages.toml` is tracked on the branch, so no stage entry was written.

## Verdict

| card | as built | after the fixes |
|---|---|---|
| kz-kazzak | NO-GO | GO |

As built, the Reborn could not show module defect 1, the Soul's kill sent its pool line to the boss, the Fight's F3 count and the volley
total were red on the C++ in about one run in ten, and the 60 s count windows did not read the C++'s gaps.

## Findings and fixes

1. **Reborn: `.gm on` before the `.die` hides defect 1 (blocker).** `SetGameMaster(true)` drops One from the threat list and stops
   combat, so the enraged boss evades and `Reset()` runs before it dies: the old module would then pass the volley forbid, and the
   premise `kz unit=ok fight` fails (the boss is out of combat). Fix: One stays a player (god mode on) through the pool refill, the
   pick, the read and the `.die`; `.gm on` comes after the death, before the `.respawn` and the hop. A `kz die=sent` premise is added.
2. **Reborn: the window hung on a late mark.** Mark b is set after the `wait_for`, about 3 s after the attack, so b..b+7 covered the
   attack's +3..+10 and the fixed module's first volley (8-12 s) could fall inside. Fix: the forbid is anchored on the new life's own
   attack line (`anchor_on` the attack line after mark bm, 0..7 s); the step holds to b+9.5.
3. **Soul: the pool line went to the boss (blocker, the Pompa round 4 bug).** The death poll keeps the boss selected and the kill Lua
   sent `.modify hp 800` / `500000` straight away, so the line set the boss's health and maximum. Fix: the Pompa round 4 queue (select
   One, send 0.15 s later, pick the boss again 0.15 s after that), the polls leave the selection alone while a line is queued.
4. **Soul: the kill pool and the blows.** 800 is below the volley (638-862, a crit about 1293), so a volley could kill One; the old
   Lua also took Cleave for a spell kill, though Cleave is an on-next-swing spell outside the module's IsNonMeleeSpellCasted check (Capture
   Soul still comes). Fix: the pool is 2000 (above every instant spell, below the melee 2617-2818 and Cleave), set 0.7 s after each
   melee blow or Cleave; a Void Bolt's "begins to cast" puts it back to 500000 and no drop is sent within 4.7 s of it (its 4 s bar would
   refuse Capture Soul). The `22709` forbid of p2..d, which turned the step red on a Void Bolt that cannot matter any more, is dropped;
   the `kz kk` premise and the quotes follow.
5. **Respawn: the pick came before the hop.** A respawned boss stands at its spawn, not where it died, and TargetByName takes the
   nearest: the read of the new life could miss it. Fix: the hop to the stand and the `.gps` read first, then the pick and the read.
6. **Setup: `.god on` named no one.** `HandleGodCommand` takes a selected player first. Fix: One selects himself before it.
7. **Fight: the 60 s count windows did not read the timers.** The brief's rule: keep the C++'s gaps where the wire can show them. Fix:
   a gap is read from four marks (a+30, a+75, a+100, a+140): the first line past a mark is the anchor, the next line must not come
   before the lower edge (a forbid from anchor+0.3) and must come by the upper edge (+1.5 s for the rows tick):
   Thunderclap 7..17.5 s, Void Bolt start 8.9..13.5, the Mark 9.9..15.5, the Reflection 14.9..20.5 (SHEET F5-F7, F10), Cleave next by
   17 s, the volley not before 3.9 s (from the first three marks only, so its gap is read before the enrage). The model never broke
   these (the C++ ranges: Thunderclap 7.5-16.0, Void Bolt 9.0-12.1, the Mark 10.0-12.2, the Reflection 15.0-19.2, Cleave up to 15.8, the
   volley 4.0 and up). The `cadence()` helper is gone.
8. **F4's "no pair under 5 s" is not true of the C++.** A Cleave cast just before a Void Bolt bar is held in the melee slot through the
   bar and lands at its end; the next cast can then land 1.8 s later (1.4 % of sampled gaps were under 5 s, 0.02 % under 3 s). The
   lower edge of Cleave is not judged; instead the total has an upper bound (12 to 26 in a+3..a+179, the model 16-21; a Cleave on
   every swing would give about 95).
9. **F1's total of twelve volleys was red on the C++.** Lost volleys (a try during a Void Bolt bar or Thunderclap's cooldown is lost and
   its timer re-armed anyway) bring the count in a+7..a+179 down to 7 (below 12 in about 1 % of runs). Fix: five or more; the gaps are
   item 7.
10. **F3: "six or more in a+180..a+198" was red on the C++ in about 10 % of runs** (two bars and a Thunderclap take the tries; the
    model gives 3 to 13). The SHEET's own form "4 or more in a+180..a+196" also falls to three (0.5 %). Fix: the enraged cadence is
    read where the module's timeline guarantees free tries: S = the first Void Bolt start after a+182 (by then the pending 4-6 s timer
    has run out and the volley is tried every 1 s), and three or more volleys in S+3.9..S+9.9 (no bar there, the next start comes 9 s
    or more after S, Thunderclap's cooldown takes at most two tries). Three lines in 6 s need a gap under 3.9 s, which the old cadence
    never gives, so this is the SHEET's 0.8..1.6 s pair in a form the wire can judge. The model failed it in 8 of 10000 fights (a
    Thunderclap inside the span and the next start at S+9.0): kept as the C++'s own range, named here.
11. **Fight: the last window near the step end.** The hold ended at a+199 while F3's count ran to a+198; with item 10 the window ends by
    a+204.6. Fix: the hold runs to a+207; the two "no other attacker" forbids cover a..a+205.
12. **Texts.** The quote "melee itself is not on the wire" is gone (`melee by` lines exist); THE SOUL, THE FIGHT, TIMES, THE REBORN and
    SHEET POINTS NOT FOLLOWED follow the fixes; "`trt walk`" in the card text is "a scripted walk".

Checked and right as built: every expected text is a substring of the line its read prints (`kz unit=ok idle|fight`, `kz die=sent`,
`kz rs=sent`, `kz dk dies=1 end`, `kz <tag> ok=yes`, the `trty` form `kz <tag> <k> y= s= e= end`, `kz k1 read=yes ok=yes `, `kz mn
fall=` / `smp=yes` / `low=yes`, `kz hr max=ok mp=ok`, `kz fb=`), and the core strings (`Entry: 12397`, `Faction: 90`, `npcFlags: `,
`AIName: `, `Target unit has `, `id: 21056 `, `Full:3d`..`Full:7d`, `Mode GOD : [OFF]`); every GM line on One is sent after
`TargetUnit('player')`, and the boss is picked again before each read of it; death is `UnitHealth <= 0`; FACE follows a pick; the long
waits hold melee; the Lua clocks are the client's PLAYER_REGEN_DISABLED with a forbidden `late` line; the dead client's `.revive` is
whispered; each `wait_for` counts from a mark right before its pull; the prefix is `kz ` throughout; the Kill reads the dies-lines
counted since it armed (one death, not a loop); every chat forbid ends on a `.gps` probe or a `.list auras` reply.

## The builder's deviations

| deviation | decision | why |
|---|---|---|
| the stand a literal `.go xyz` (-12246.6, -2453.37) WSW | accept | the north side is a rock (floor 14.4 against the spawn's 1.8); the point is floor-checked (`kz_floor.tsv`, lint 0 errors) and read by `.gps` after each hop; 91 yd to the nearest hostile |
| Corpse step apart from the Kill | accept | the delay K5 is read on the corpse before the Respawn's `.respawn` clears it; the Kill stays green alone |
| Home step before the Fight | accept | the evade has already run `Reset()`; `.die` + `.respawn` puts the boss at the spawn, away from Dreadlord 3085, with One's 3000 mana |
| Reborn step | accept, fixed (items 1, 2) | it is the only step that can show module defect 1 |
| pulls by the melee hold | accept | a player's pull: the boss sees him at 23 yd and attacks; the attack line is on the wire on both modes |
| gaps as 60 s count windows | fixed (item 7) | a count does not prove a timer |
| F3 six or more in a+180..a+198 | fixed (item 10) | red on the C++ in one run in ten |
| Restore without `.god off` | accept | god mode is every card's standing state; the linter's god-off rule refuses it outside the death steps |
| both A2 reads in the Soul step | accept | the Reset pull stays green on a rows world; the reads use the clocks the client stamped at each pull |
| A6 judged | accept | DECISIONS: defect 2 gets the module fix |
| `trash` n/a | accept | nothing hostile within 90 yd; every pull and the Fight forbid another attacker |
| Restore: evade under `.gm on`, fallback `.die` + `.respawn` | accept | `.gm on` stops combat, the boss evades and `Reset()` runs; the fallback's `.die` saves a 3-7 day respawn, and `.respawn` on the selected corpse (`Creature::Respawn`) clears the saved row, so a rerun finds the boss alive. Kill, Corpse, Respawn in that order: the delay is read before it is cleared |

## Module-fix steps

- **Defect 1, the Reborn:** no volley 21341 in 0..7 s after the new life's attack line. The fixed module runs `Reset()` at a respawn
  (first volley 8-12 s); the old one keeps `Mode_Enrage` and a spent timer and fires on its first update (a Void Bolt or Thunderclap
  on that update delays it to at most b+6). Red on the C++ until the fix.
- **Defect 2, the Fight:** `kz y6 frz y=0 s=0 e=1 end` (the frenzy emote once in a+179..a+181.5) and `kz y6r reu y=0 s=0 e=0 end`
  (no "REUSE ME" in a+170..a+190). Red on the C++ until the fix.
- No `expect_fail` on a C++ world: the fix is open work, not an accepted difference.

## Rows

- `expect_fail` on i3 and w1, naming R1: Respawn, Soul, Fight. Each fails there on a claim (A1 / A4 yells; K1, A2, A3; the first
  casts) while its premises read only what the default AI also does (the attack, the pools, the melee kill, the `.list auras` reply,
  the mana samples), so each is an expected fail, not cannot judge. The new gap clauses anchored on a cast the rows world never makes
  are cannot judge clauses, but a Failed clause decides the step.
- Green on a rows world today: Setup (the AI read accepts the rows classes), Kill, Corpse, Reset pull, Home, Reborn (the default AI
  casts no volley, so the forbid is green; with R1 the EventAI resets its events at a respawn) and Restore. No rows run stops early:
  the only `wait_for`s are the attack lines both modes give, and every `until` has a maximum.

## Run with / not with

NOT WITH any card that fights guid 156950 or stands within 100 yd of it (none exists today); a second run of this card on the same world
would meet this run's boss. It needs no "alone on its world": it touches no global state (no event clock, no overlay, no restart, no
time). The boss's saved respawn is the boss's own state, and the Restore leaves the boss alive.

## Left open (no card change)

- A boss left dead by an aborted run and whose corpse has decayed cannot be picked: the Setup falls to cannot judge. `.respawn` with
  nothing selected on the server respawns it, but `ClearTarget()` is client-only, so the card cannot send that form; do it by hand.
- First-run forms to record (as the SHEET says): the 21058 line, the `Full:` delay, benilla's yell and emote texts.

## Round 1 fixes

First lab round: C++ `w2-20261121-123630`, `w2-20261121-123837`; rows (no rows package) `w1-20261121-123630`, `w1-20261121-123837`.

- **Setup `kz mp ok=yes` 0x, all four runs (cannot judge).** lua `kz mp ok=no mp0=100 hp0=2349`: One is a Human Warrior and
  `UnitManaMax` gives his rage max; the Mark of Kazzak 21056 picks mana players only (`SELECT_FLAG_POWER_MANA`, `bk:261`). Change:
  the lead is Pali (`party = ["Pali"]`, the Alliance Human Paladin lead, as sb-caster), the header's "Lead faction" says why not One;
  the premise also asks for power type 0 and records the class. The card casts none of Pali's spells (the lab's Pali carries only
  passives: sb-caster's `.list auras`); his lower health (about 2360) changes nothing in the god-off steps, whose pools are set by
  `.modify hp` (800, 2000) below every boss blow (2500 or more).
- **Rows Home `kz mp3 ok=yes` 0x and Restore `kz hr max=ok mp=ok` 0x** (lua `kz mp3 ok=no max=300`, `kz pools restore 2699 100`,
  `kz hr max=ok mp=off`): `.modify mana` sets the unit's own power type (`HandleModifyManaCommand`: `SetMaxPower(GetPowerType())`), so
  the Warrior got 3000 rage (300 shown) and then 100 rage (10 shown). Falls with the lead: Pali's power is mana, so `.modify mana
  3000 3000` gives 3000 mana and the Restore's `.modify mana mp0 mp0` puts back the Setup's max. No change to the Restore itself.
- **C++ runs ended at 1 min 40 s (both), and the rows first run too: not the Setup premise.** The Setup's premise failed but the run
  went on; it aborted at the Soul's `wait_for` (`no attack start by 12397 on player within 26 s`). Cause, the Reset pull's revive:
  the boss evades at the kill and walks back onto its path 13 yd from the body (wire `move 12397 run to -12176.7 -2463.2` at the
  death); `.revive` (whispered) made One a living player there, the boss took him up again (`attack start by 12397 on player`
  12:37:34.789, `hp- player 0/800` 12:37:35.776), and the `.god on`, `.gm on`, `.modify hp 500000` SAYs after it went from a dead
  client and were dropped (`kz al1 alive=no`); the Soul's `.gm off` and pull went the same way, so no pull came. The rows rerun only
  passed by timing (the second blow came after `.gm on`). Change: `.gm on` is whispered before `.revive`, so the lead lives again as
  a GM and the boss cannot take him up; `.god on` and the pool follow by SAY once he lives.
- **Rows rerun Kill K5 `kz dk dies=1 end` 0x** (lua `kz dk dies=0`). Not the rows world: `.go creature 156950` landed One on the
  spawn row's point (-12226.8, -2433.6) while the boss stood at (-12105.1, -2514.3) (`HandleGoCreatureCommand` takes the live spot
  only when `GetMap()->GetCreature` finds the object; the C++ rerun at the same moment got the live spot). The boss died 124 yd from
  One, beyond the client's update range (no `hp- 12397 0/486610` on the wire, so no "dies." line); `TargetByName` had picked the
  stale object, so the Setup's `kz unit=ok idle` was green. Change: the Setup's pick loop and a new pick loop in the Kill hop again
  (`.go creature`, 4 s apart) until the living boss is within 28 yd (CheckInteractDistance 4), and both read it (`trtnear`: premise
  `near=yes` in v0 and kv), so a far boss is cannot judge, never a red K5. Works on both modes: the Kill is the GM `.die`.
- **Rows rerun Soul: `attack start by 8716 on player` 12:39:59.494** (no clause named it, the step was an expected fail). After the
  Reset pull's evade the boss walked on along its path to (-12161.2, -2490.6), 7 yd from Dreadlord 3085 (entry 8716) of the demon
  camp, and the pull took the demon up with it. On the C++ a joiner's blow could be the kill, and Capture Soul follows only the
  boss's own. Change: the Soul starts as the Home does (`fresh_boss`: the evade, `.die`, `.respawn`, the stand, premises `kz rs=sent`
  and `kz p2s ok=yes`), so its pull is at the spawn like the Reset pull's and the Fight's (no joiner there in any run), and two forbids
  name a joiner from pm2 to the death read. The A2 quote of this pull no longer claims the evade re-armed the yell: the module yells
  at every `Aggro` (`bk:145-165`; `first_aggro` gates only the enrage timer).
- **Rows reds otherwise listed.** Respawn (A1, A4), Soul (K1, A2, A3) and Fight (F1, F4-F8, F10, A5, A6) fail on the claims the
  rows package R1 brings; the Fight's gap forbids and the expects anchored on 8078, 21341, 22709, 21056, 21063 are cannot judge
  (no anchor). All inside the `expect_fail` on i3 / w1 (Respawn, Soul, Fight). Reborn and the Corpse were green on rows. Nothing else
  went red unlisted. Reborn and the frenzy clauses of the Fight stay red on the C++ until the module fix lands (prose, no
  `expect_fail`).
- Windows checked by hand after the change: v0 / kv near reads inside their marks; the Kill's pick loop ends before `k` (the
  `.die` window is k..k+4, dk unchanged); the Soul's `sm` mark is right before its `.respawn` (`within = 2`), p2s the stand read,
  the pull's clock armed before `.gm off` and set by PLAYER_REGEN_DISABLED (nothing puts the lead in combat before the boss's
  attack line: GM until the pull, the swing only after it); the joiner forbids end on `dd` inside the step; the Soul's timeout 190 s.
