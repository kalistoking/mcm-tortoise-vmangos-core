# Review: bs-r254 (tc/bs-r254, df88cb5c6 + 267360dea on tc/bs-halycon 87ac10053)

Reviewer: Opus, 2026-11-08. Inputs: `Claude outputs/bs-r254-20261108.md`, runs `w1-/w2-20261108-110425`, core at this worktree
(`boss_quartermaster_zigris.cpp`, `boss_pyroguard_emberseer.cpp`, `Commands.cpp`, `Spell.cpp`, `Player.cpp`), the client's
`Spell.dbc` / `SpellIcon.dbc` (`data - pro 1.18.2_7272/dbc`), benilla-twow eb71828b2.

## Verdict: GO with conditions (C1-C3)

The two causes are read right and both fixes go at them. Nothing here makes a false green. The conditions are about
honest text and one gap in a premise window.

## Mechanical checks

- `python bs_cards.py --check` at the tip: 14 untouched cards report "differs". That is line endings only. This worktree has
  `core.autocrlf=false` and their working copies are LF; the generator writes CRLF. Compared with CRLF stripped, every
  file matches the generator.
- **Non-pin output is byte-identical.** I generated both trees into scratch: base 87ac10053 (git archive) and the tip.
  `diff -rq` shows only `bs-zigris/card.toml` and `bs-emberseer/card.toml` changed. No other card that uses
  `hp_push`/`push_window` moved.
- `trt.com lint-cards` (dist trt-0.2.0-977e4b92-beb71828b2) on both cards: 2 clean, 0 errors. `play --dry` on both: ok, exit 0.
- **df88cb5c6 does not parse on its own.** `P_ZIG_N = ...` sits inside the `CLEAR` dict literal (SyntaxError), and
  `ZIG_N = ...` sits at column 0 inside `card_zigris`. 267360dea moves both, and the tip parses. See N1.

## Zigris ZI1

**Claims verified:**
- The `w(1.5)` stop at ZIG_A is gone.
- `CLEAR["zigris"]` now takes the four foot-pack units first (45748 / 45742 / 45741 / 45734, 3.3-4.6 yd from P_ZIG_N).
  The next spawns are 42.9 yd away (45745 / 45747 / 45746, by ZIG_A), and those are in the hall's list. The trash
  premises count them (4x 9716, 3x 9717).
- Leg 2 runs to ZIG_N at once. The stand ends on the first 0.25 s tick inside CheckInteractDistance 2, and `kse` follows it.
- The new premises use the right strings. `kite end near ` (trailing space) does not match `near0` or `cap`.
- Reads and marks keep the safe order (REVIEW-so-r246: a mark followed by a lua is always `<=` the line). No lua is followed
  directly by a mark that bounds its window.

**Melee before kse:** low risk. Zigris runs about 7 yd/s, so 11.1 to 5 yd takes about 0.9 s. The tick is 0.25 s and the
mark follows at once, so he is about 8-11 yd off at `kse`. The window still ends at range.

**Line of sight on the ramp: the window is not one 5.7-7 s span.**
- One's track in w1 (11:24:02.732 -> .849: y -441.9 z 86.14 -> y -440.8 z 85.61) gives a slope of about 0.48. The ramp's
  top lip is at about y -444.5, z 87.4, and its foot at about y -421.
- Shoot 16496 has AttributesEx2 0 (no IGNORE_LOS), is instant, and has range 54 (5-30 yd). `Spell::CheckCast` refuses a
  creature's cast out of line of sight (`Spell.cpp:5719-5725`).
- The LoS ray runs from the caster's z + collision height (about 2) to the target's z + 1 (`Object.cpp:1529-1544`).
  - From the flat floor, Zigris sees One at the foot only from within about 4 yd of the lip.
  - While he is 10-16 yd behind the lip, he sees One only on the first about 3 yd of the ramp.
- The kite then has two spans in range and LoS (my estimate; the geometry is inferred, not measured):
  1. **S1, about 2.0-2.2 s:** leg 1 beyond 5 yd, about 1.2 s; the read tick; leg 2 on the floor until One drops past the lip, about 0.9 s.
  2. **A gap of about 1-2 s:** One on the ramp or at the foot, Zigris on the floor more than 4 yd from the lip.
  3. **S2, about 2.4-3.5 s:** Zigris from the lip (about 28 yd 3D from the foot) down to 11.1 yd, plus about 0.5 s for each Shoot's `stop at`.
- `zig:65-71` re-arms 1750 ms whether or not the cast takes, so the tries keep a fixed cadence.
- Each span is longer than one period, so each holds at least one try. "At least 2" is reachable at the floor of the model,
  but the margin is thin: about 0.3-0.5 s on S1. The expected count is about 2.5-3.
- So the clause `mn=2` stays right. But "three periods and more at 5-30 yd" (the ZI1 quote, the ZIG_N comment, the commit) is
  not the honest window. See C1 and C2.

## Emberseer

### Again / Liberation with GM off

**Order:** right.
- `.gm on` now comes after the 16047 line, so no add is left with an empty threat list in the add phase. That removes the
  r254 race (`emb:429` evade -> `JustReachedHome` FAIL `emb:385-391` -> `RespawnAddWarlocks` immune `emb:84`).
- `.go creature` and `.aoedamage` are SEC_DEVELOPER (`Chat.cpp:957`). The handler (`Commands.cpp:2952-2983`) has no GM-mode
  check. `AnyAoETargetUnitInObjectRangeCheck` (`GridNotifiers.h:1018-1040`) takes the same valid attack targets either way.

**Can One die?** No. w2's wire holds One at `/500000` through Again (`hp- player 490796/500000` at 11:34:43.762, the adds'
melee). A few seconds of seven Incarcerators and the freed Emberseer's first hits cost under 2 %.

**Extra pulls:** none in reach. The hall is cleared, and the aoe's 35 yd holds only the ring.

**Residual risk:**
- `.go creature` is a near teleport with options 0, so `Player::TeleportTo` calls `CombatStop()` on One (`Player.cpp:2684-2688`).
- That stops the adds' attacks but leaves their threat lists (`Unit.cpp:5236-5260`). With GM off, One stays a valid hostile
  target, so they should pick him up again on their next update. That is a reading of the code; no run has shown it yet.
- If it does reset the add phase, the new 15281 premises make it cannot judge, not red. Fine.

**Premise windows:**
- **Again:** `alt3` + the first `attack start by 10316 on ` + 0.5 s .. `l3a` would have caught r254: home `start 15281` at
  47.867 against the attack at 42.079.
- **Liberation:** `lb0..la` starts about 11 s after `alt2`. A reset between the adds' attack in Altar2 and `lb0` would leave
  immune adds at the aoe and a red EM8, with the premise green. See C3.

### Flee: the Encage wait

**Reliable.**
- In this client's Spell.dbc, 16045 "Encage" has SpellIconID 25 (field 117). SpellIcon 25 is `Interface\Icons\Ability_ThunderBolt`,
  and it is the only icon with "thunderbolt" in its path.
- benilla's `UnitDebuff` returns the catalog's icon path first (`benilla-ui/src/script/aura/mod.rs:74-88`). It splits buffs
  and debuffs by the server's slot (`ui_aura.rs:250`), and a stun is a negative slot.
- 16 cards already read `UnitDebuff` by icon.
- Other ThunderBolt debuffs (Concussion Blow, Head Crack, Smash, Stormbolt) are not cast in this room. A false hit would
  only cost a wait and a harmless `.unaura`.
- The FALLBACK `.unaura` is said only in the cage case, after `TargetUnit('player')`. The next selection change is `heal()`'s
  self-pick, which keeps One selected until the `.modify hp` reply, so the unaura cannot land on an add. The lua's comment
  marks it as FALLBACK and player setup.

### Flee: `pin`

**The code is correct, and it fails safe.** The pinned head never re-picks. A dead selection or a different name ends the push
as `lost`. A health read more than 5 points above the last hit's ends it as `other`. `under` is set only on the crossing tick.

**But it is not a guid pin.** All seven adds share the name. After the pinned add dies, the hold's re-pick of a living one passes
the name test, and only the +5 jump catches it.
- **12 % push:** trtPP starts near 45, so a fresh add (about 100) reads `other`. The "push2 under" premise means what it says.
- **45 % push:** trtPP is the first add's starting health, often 90-100, so a switch to an add at or below that plus 5 goes
  undetected, and the push continues on it.

This makes no false verdict. The `pk` read judges whatever add is then selected, and EM7 needs any pushed add in reach. But
"the push stays on the selected unit" (the commit) overstates it. See N2.

## Conditions

- **C1 (text, ZI1).** Replace "three periods and more" in the ZI1 quote, the ZIG_N comment and the header with the two-span model:
  - S1 on the floor (leg 1 plus the first part of leg 2, about 2 s);
  - a LoS gap while One is below the lip and Zigris more than about 4 yd behind it;
  - S2 from the lip to 11.1 yd (about 2.5-3.5 s);
  - so at least one try in each span, and "at least 2" holds with about 0.3-0.5 s of margin.

  Regenerate, then `--check`.
- **C2 (verdict rule, ZI1).** On rows, a ZI1 1x with every premise green is not a rows red until two things hold:
  1. the same kite on C++ (i1/i2; the C++ half of GO-review C2, still open) has shown at least 2;
  2. the run's wire shows two tries in S1/S2: Zigris's `run to` z against One's track.

  Otherwise it is card geometry, as in r254.
- **C3 (Liberation premise).** Close the `alt2`..`lb0` gap. Add the same forbid to Altar2: `start 15281 by 10316`, `after="alt2"`,
  anchored on the first `attack start by 10316 on ` + 0.5 s, `before="alt2e"`, as a premise. A reset before the Liberation aoe
  is then cannot judge, not an EM8 red.

## Notes (not blocking)

- **N1.** df88cb5c6 alone is a SyntaxError (see above). Merge the two commits together, and never cherry-pick df88cb5c6 by itself.
- **N2.** For a real pin, `SetRaidTarget('target', 8)` at the push's start and `GetRaidTargetIndex('target') == 8` in the head
  would hold the unit itself. benilla binds both (`party.rs:503`, `unit/bindings.rs:576`), and One is in a party. Otherwise
  reword the commit and docstring as "name + health-jump guard".
- **N3.** The first runs should keep their wire.log (not pruned), so that C2 can be read.

## r263 follow-up

- **Run:** w2-20261108-124215, bs-emberseer, C++. Flee read cannot judge. At 12:51:00.317 the pinned add (0xd5a) cast Encage 16045 on One.
  All seven adds then moved to Two and Three (`emb:399-411`, a random attacker every 20-40 s), so pk (12:51:02.916) read `victim=other cage=1`.
- **d577fc33e:** the read waited for One to be free and for the add to target him.
- **Follow-up (the reviewer):** the premise is now "the pushed add fights a user in reach", no longer "fights One".
  - A bot counts too while One is caged: the unreachable rule cannot freeze an add's AI while that add fights a user.
  - EM7 (the flee below 15 %) does not depend on whose victim it is.
- **The pk until:** the target is the live Incarcerator and `targettarget` is an existing, living player. The cage term is dropped, and the wait is 0.25 s ticks for up to 10 s.
- **The read:** `inc victim=user|none who=<name> cage= push=`. The clause expects `inc victim=user`.
- The Encage wait before the push and everything else in Flee are unchanged.
- No Opus review was needed for this wording (the reviewer).
