# Dun Morogh card review (tc/do-cards from 8394149f8), 2026-11-09

Scope: the three Narm Faulk cards built by `test-cases/Dun-Morogh/do_cards.py`: do-narm-rescue, do-narm-again and do-narm-hostile.
They were checked against SHEET.md sections 5, 7 and 8 and `agent-wiki/gaps-checklist.md`, with `Grim-Reaches/REVIEW-cards.md` and
`Windhorn-Canyon/REVIEW-cards.md` as the format. The sources are:
- the module `mod-zone-dun-morogh` (`dm`) on fork/1181dev and on fix/do2 113d23715 (the C++ runs use fix/do2: no 32343 cast, the
  stand / dynamic-flag lines gone, `JustDied` clears the guard)
- the rows update `20261020150500_world.sql` (`r150`), the world updates w0505 / w0510, `spell_script_target` (`sst`), the spell
  template (`spl`)
- the core on fork/1181dev: `Creature.cpp`, `CreatureEventAI.cpp`, `CreatureAI.cpp`, `Spell.cpp`, `SpellEffects.cpp`, `Commands.cpp`
- trt's `crates/trt/src/testrun` (`wire.rs`, `judge.rs`) and benilla's UnitIsDead

Lab facts taken as given: spell 32343 exists in no world; Corpse.Decay.NORMAL is 300 on all five worlds; the EventAI rows exist on
the C++ worlds too, so `.npc aiinfo` is the mode read. No DB access and no lab run were made for this review.

Unlike the GR / WH reviews, the fixes were made: in the generator only, the cards regenerated from it.

Tool checks (dist `trt-0.2.0-70708e09-beb71828b2`), after the fixes:
- `do_cards.py --check`: up to date, 3 cards. The generator, the three cards and this file are LF (0 CR).
- `lint-cards test-cases/Dun-Morogh/Narm-Faulk`: 3 cards, 3 clean, 0 errors.
- `play --dry`: all three resolve ("self-contained"). Steps: rescue 6, again 4, hostile 4.

| card | as built | after the fixes |
|---|---|---|
| do-narm-rescue | **NO-GO** (F1, F2, F3: the Setup premise can never pass; the 10 s cast is outside every window; NF9 waits on lines never written) | **GO** |
| do-narm-again | **NO-GO** (F1, F2) | **GO**; red on a C++ world without fix/do2 (expected) |
| do-narm-hostile | **NO-GO** (F1, F2) | **GO**; red on rows until the rows package R1 (expected) |

---

## 1. Findings and fixes

### F1 (blocker, all three cards). The dead reads compared a string that is never printed

The Setup premise `c0`, the Kill premise `kd` and the Corpse expect `cd` looked for `dead=true` / `dead=nil`. A plain `lua` action
is not wrapped (only `until` expressions get `tostring(not not ...)`), and benilla's UnitIsDead returns `1` or `nil`. So the line
was `dead=1`: every Setup premise was NELZE, every card cannot-judge before its first step.

**Fixed:** one helper `dead_read(tag, what)` folds the answer (`UnitIsDead('target') and true or false`) and prints the target's
name beside it; `dead(tag, yes)` builds the expected line with the name, so a read of another unit cannot pass.

### F2 (blocker, all three cards). The Symbol of Life has a 10 s cast

Spell 8593 has castingTimeIndex 7 (`spl`), the Hearthstone's (8690): 10 s. The cards treated it as instant:
- the `h .. h+5` windows for the hit, the thanks (NF5) and NF6 closed before the hit: NELZE or red on both worlds;
- Standing read him dead (it ran during the cast);
- the Lie-down clock started at the use, so the 123 s read came about 10 s early, before the 120 s timer: red on both worlds;
- the Refused forbid closed before a wrongly taken use could hit, so it could not fall, and its bag read came too early;
- the Again windows had the same problem.

**Fixed:** `use_and_hit(tag, what)` uses the Symbol, then `wait_for` the hit's own wire line (15 s) and closes the window 3 s after
it (`<tag>x`); all checks of a use run `after=<tag>, before=<tag>x`. The card's clock (`trtH`) is set at the hit, where the server's
timers start; lie-down reads at 108 s and 123 s, corpse window 270..335 s. Refused waits 13 s past its use before the bag read, then
a `.gps` barrier.

### F3 (blocker, do-narm-rescue). NF9 waited on lines the client never writes

NF9 waited for `gone 6177` then `seen 6177`. Why the client does not see that:
- The rescue's JUST_ALIVED on a dead-by-default unit sets the respawn to now + 270 s and the decay to 300 s (`Creature.cpp:2141-2161`).
- At 300 s the ALIVE case removes the corpse (`:997-1015`).
- The respawn is already due, so the DEAD case brings him back at once (`:881-945`).
- The new unit comes under the same guid inside benilla's 2 s fade, so the client writes an `hp-` diff, not `gone` / `seen`.

A `wait_for` miss stops the timeline, so the card ended there.

**Fixed:** two clock `until`s (270 s, then 335 s), then `expect hp- 6177 0/` with `any seen 6177 hp 0/` between `g0` and `c`, then
the `cd` corpse read and the flags read.

### F4 (medium, do-narm-rescue). The NF6 wire forbid could not fall

32343 exists in no world, so no wire line can carry it. **Fixed:** NF6 is now a console forbid on `attempt to cast spell 32343`
(the "spell does not exist" error of `CreatureAI.cpp:172`), `after=h, before=hx`. It is red on a C++ world whose module still casts
it; it is green on fix/do2 and on rows.

### F5 (low). The Setup `.respawn` fallback did nothing

`.respawn` acts only on a dead target. RemoveCorpse is a no-op for a dead-by-default corpse, and a living Narm is not dead.
**Fixed:** removed with its pick and barrier. The `c0` premise (he is a corpse) now says plainly that a living Narm means waiting
for the natural corpse (300 s after the last hit), cannot judge until then.

### F6 (low, do-narm-again). The header said he stays alive with the guard set

The natural respawn after the 300 s runs JustDied / Reset on rows (`CreatureEventAI.cpp:1209-1229`) and JustRespawned -> Reset on
the C++. **Fixed:** the header says the respawn resets either AI.

### F7 (low, do-narm-hostile). The Restore `.combatstop` found no one

HandleCombatStopCommand uses ExtractPlayerTarget, and Narm was selected, so it found no player. **Fixed:** `.combatstop One` (the
slot renamer turns `One` into the slot's name).

### F8 (low / doc)

- SHEET 7 point 7: Narm's sight radius against a level 60 is the 5 yd floor (`Creature.cpp:2111-2114`), not 18 yd. The hop puts One
  on his spot, inside it; the hostile header says so.
- SHEET 7 point 8 is answered from source: UnitIsDead is health-based (health 0, max > 0).
- Task and project ids were removed from the generator's code comments; the estimates were raised (rescue 385 s, again 85 s,
  hostile 80 s).
- The header line `ONE CARD, RUN TWICE` no longer names a task id.

## 2. Checked and sound

- Every M row the cards claim (W2, NF1-NF6, NF8-NF10, NF12, Q1) has a clause that can fall:
  - W2 `.npc aiinfo` class;
  - NF3 `dead=false`;
  - NF4 flags 0;
  - NF5 thanks;
  - NF6 console;
  - NF8 flags 0 at 108 s and 32 at 123 s;
  - NF9 `hp-` / `seen` 0 and `dead=true`;
  - NF2 forbid hit and thanks, bag=1;
  - NF10 forbid `attack start` and swings;
  - NF12 thanks again;
  - Q1 bag=0.
- Cites opened and matching:
  - `dm:30-31`, `:35`, `:37-46`, `:54`, `:56-58`, `:61`;
  - `r150:41`, `:43`, `:53-60`;
  - `sst:42`, `w0505` (charges -1), `w0510:6882`, `fac:51`;
  - `Spell.cpp:691-735` (IsCorpse for type 2), `SpellEffects.cpp:724-731`, `Creature.cpp:2202-2232`, `CreatureEventAI.cpp:1382-1447`,
    `:1735-1812`.
- No window leaves the step that sets its `after` mark. Every forbid has a chat or wire line and a closing mark inside its step
  (`.gps` barriers). `min = 0` is not used.
- The kill is a gated `.die`, said only while the target is Narm and alive. Picks are `TargetByName` with a name check, and they
  pick the corpse on purpose.
- `forbid_err` covers every step, and no allow-line is used.

## 3. Gaps checklist

1. Every clause can fall (section 2). The two that could not, NF6 on the wire and the Refused forbid, are fixed (F4, F2).
2. Played: the Symbol use (both uses), standing in his sight. GM-set:
   - the kill (`.die`);
   - the hostile faction (`.modify faction 14`), SHEET 7 point 6;
   - the second Symbol (`.additem`);
   - the reads.
3. One `.go creature` hop to Narm, an open outdoor spot; teleport-floor lint is clean. No walk is the subject.
4. W2 reads the mode (`.npc aiinfo` class). The premise accepts either class, so 231 must match each run's recorded class to its
   world (note N1).
5. No boss. The kill is a premise of NF12, not a subject.
6. Every use is anchored on the hit's own line (`wait_for`). The clock waits are Lua timestamps from the hit, with a margin of at
   least 2.5 s against a one-second-slower server. The lag of `trtH` is at most one `wait_for` poll.
7. Not scaled: the 120 s and the 300 s run in full (rescue card 385 s).
8. Eyes: standing and lying shots with zoom. Animation and appearance are the owner’s.
9. `forbid_err` on every step; no allow. Event 152 (02:00-03:00) reddens map-0 consoles (note N2).
10. `depends` names the module, the rows update and `trt:crates/trt/`.
11. The Setup is one hop with a same-level premise, the mode read, the corpse premise and the Symbol. There is no trash on the spot
    and nothing else is cleared.

## 4. Left, and why

- **N1:** W2 accepts either class by design; the run's world gives the mode. 231 records the class against its world.
- **N2:** do not run between 02:00 and 03:00. Event 152's map-0 console errors would redden `forbid_err`.
- **N3:** running order on one world: start the next card only after Narm is a corpse again, 300 s after the last hit. The rescue
  card waits that out itself; again and hostile leave him alive. A Setup run too early is cannot judge (`c0`), not red.
- **N4:** the expected reds are unchanged:
  - do-narm-again is red on C++ until fix/do2 is installed (D6, SHEET 8.2 item 2);
  - do-narm-hostile is red on rows until the rows package R1 is applied (D4);
  - do-narm-rescue's NF6 is red on a C++ world without fix/do2.

## 5. Running split

Each card runs once on a C++ world (fix/do2) and once on a rows world: six runs in all. On one world the order is:
1. rescue (about 7 min);
2. again (after the 300 s corpse);
3. hostile (after the next corpse).
