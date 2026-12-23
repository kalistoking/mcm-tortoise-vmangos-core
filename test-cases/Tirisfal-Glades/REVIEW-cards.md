# Tirisfal Glades card review (tc/ti-cards f29a2afa8), 2026-11-09

Scope: the two cards built by `test-cases/Tirisfal-Glades/ti_cards.py`, `Mausoleum/ti-ulag` and `Mausoleum/ti-door`. They were
checked against SHEET.md (every M row of section 1, the plan of section 5, the lab points of section 7),
`agent-wiki/gaps-checklist.md`, the faults recorded in `Grim-Reaches/REVIEW-cards.md` and `Windhorn-Canyon/REVIEW-cards.md`, and
trt's judge (`card.rs`, `timeline.rs`, `judge.rs`, `lint.rs`). The sources are:
- the module on fork/1181dev: `modules/mod-zone-tirisfal-glades/src/tirisfal_glades.cpp` (`tg`)
- the world updates w0507, w0508, w0510 in this worktree (the SHEET's cites)
- the core on fork/1181dev: `GameObject.cpp` (Use, the goober and door paths, autoclose), `PlayerCanUse` / `IsUseRequirementMet`,
  `SpellEffects.cpp` EffectOpenLock, `Commands` `.gobject info` and `.npc aiinfo`
- `Lock.dbc` and `Spell.dbc` of the 1.12 client data (lock 43; spells 6478 and 22810)
- benilla `cursor_mode.rs:301` (the client's refusal of an Interact Condition object)

This was a review with fixes in the generator only: no DB access, no lab run, no card edited by hand. The maintainer's decisions are
taken as given: the world picks the mode (rows on w1 / i3, C++ on w2 / i2) plus the lab’s startup-line read; the door's C++ behaviour
as it acts today is the expectation; the base AI (Calvin Montague 6784) is out of scope; both cards stay red on rows until the rows
package for 104593 / 176594 / 6390 is applied.

Tool checks (dist `trt-0.2.0-70708e09-beb71828b2`):
- `ti_cards.py --check`: up to date, 2 cards. The generator, both cards and SHEET.md are LF (0 CR).
- `lint-cards test-cases/Tirisfal-Glades/Mausoleum`: 2 cards, 2 clean, 0 errors.
- `play --dry`: both cards resolve. Steps: ti-ulag 7, ti-door 6. Clauses: ti-ulag 46, ti-door 23 (the console clause of every step
  counted).

Cite check: the module cites `tg:49-65` (door hook), `tg:51-52`, `tg:54`, `tg:56`, `tg:58-60`, `tg:61`, `tg:67-80` (trigger hook),
`tg:69-70`, `tg:72`, `tg:74-76`; the world cites `w0508:3656` (104593, goober, lock 43, autoclose 655360), `w0508:7012` (176594,
door, flags 32, autoclose 196608), `w0510:6998` (6390, 260 hp, level 11, faction 14, no ai_name / script_name, spell_list_id 0),
`w0507:2450` (1819, ReqCreatureOrGOId1 6390 x1); the core cites `GameObject.cpp:663-673`, `:675-684`, `:690-713`, `:1504-1540`,
`:1597-1604`, `:1749-1754`, `:1777-1778`, `:1786`, `:1788`. All open to the quoted text. No wrong cite was found.

## Verdict

| card | before the review | after the fixes |
|---|---|---|
| ti-ulag | not ready: the trigger reads came during the 5 s Opening cast (C1); a rows world without Ulag made the Door step nelze or aborted the run (C2) | ready for runs |
| ti-door | not ready: the same Ulag-dependent premise and `wait_for` in Door alone (D1) | ready for runs |

## 1. ti-ulag

### C1 (required): the trigger is read before the server's use

What happens: lock 43 is slot 1 type 2 (skill) index 13 = LockType 13 "Open Kneeling" (`Lock.dbc`). The client opens it with an
OPEN_LOCK spell of misc 13: 6478 "Opening" or 22810 "Opening - No Text", both castingTimeIndex 6 = 5000 ms. The server's
`Use()` comes when the cast ends (EffectOpenLock -> SendLoot -> goober -> Use), about 5 s after the click. The builder read
`.gobject info` at t+3, inside the cast: MT3 and MT4 would read State 1 on a correct world. The MT4 point read at t+14 was then
only 9 s after the opening, before the 10 s reset it was meant to catch.

The change: the reads wait 7 s after the click (`OPEN_CAST_WAIT`). MT3 is also read on the wire: `go~ 104593 state 1 -> 0` after
t within 9 s. MT4 is a wire forbid of `go~ 104593 state 0 -> 1` anchored on the open line (`anchor_on`), 14 s from the opening,
so the window starts when the trigger really opened and the harness holds the step until it closes. The t+14 chat read is gone.

### C2 (required): Ulag-dependent premises and a `wait_for` in the Door step

What happens: the Door step held the premises same-level, `ti spot d=` and `AIName: `, and a `wait_for "AIName: "`. On the rows
world before the package (no hook, so no Ulag), `pick_alive` gives up, the `.npc aiinfo` has no selection, and the `wait_for`
either times out (the run stops) or the broken premise makes the whole step nelze. MD4 is the claim that must be red there, and
it became nelze or an abort.

The change: the Door step keeps only the door use's own claims (MD4 one `seen 6390` within 3 s, MD4's spot grid, MD3 on the wire
and in chat, MD7, UL2). A new step Ulag, after Door, holds everything that needs a living Ulag: the pick as a premise
(`ti pick=ulag`), the `.gps` spot record, `.npc aiinfo` with a fixed wait (no `wait_for`), UL1, D2's despawn type, the same-level
premise of the fight and the eyes shot. On a world without Ulag this step alone is nelze; the Door step is red, as it should be.

### C3 (required): MD3's chat read cannot fall

What happens: the d2 read `GO State: 1` of the trigger after the door use would also pass if the trigger had closed by itself
(the 10 s reset MT4 forbids) or never opened. The change: `go~ 104593 state 0 -> 1` after the door use within 3 s, `min 1`.
The chat read stays as the second view.

### C4 (required): MD4 read only that a Ulag came

What happens: `seen 6390` within 3 s said nothing of the count or the place. The change: `max 1` on that clause (a second summon
is a second guid and a second `seen`), and an `any` grid of the wire's one-decimal `/260 at x y ` text within 0.2 yd of the hook's
spot 2390.26 336.47 (at full health 260): a summon at the player or at the door is red.

### C5 (required): the step After had no premise that the quest is done

What happens: on a world where Ulag never came (rows before the package) the quest is still incomplete, the use opens the trigger,
and MT2 goes red for a reason that is not MT2's. The change: a `ti q kill=1/1` premise read before the use, and a wire forbid of
`go~ 104593 state 1 -> 0` after the use within 6 s next to the chat reads.

### C6 (required): UL2 read only his chat, and only in the Fight step

What happens: the builder left the spell forbid out ("a forbid needs a spell id"). It does not: the wire writes `spell X by 6390
hit on`, `start X by 6390 at` and `spell X by 6390 no targets`, and a substring forbid of `by 6390 hit on` with the two others as
`any` catches any cast of his. The change: `ul2()` puts the chat forbid (says / yells) and the wire spell forbid into every step
where he lives (Door, Ulag, Again, Fight), each over its own step's window; every one of those windows has chat lines (the
`.gobject info` replies or a `.gps`), so the chat forbid is judged, never nelze. `melee by 6390 on` is not matched.

### C7 (recommended): the fight starts behind a closed door

What happens: Ulag is summoned 4.83 yd from the door spot, behind the door, which closes 3 s after the use. One walked in with
nothing that opens it. The change: the Fight step starts with a door click (mark u3), as a player opens it to reach him, and a
forbid of a third `seen 6390` after it (MD5 again). Whether he comes out through the door by himself (the 5 yd minimum aggro
radius reaches One at the door spot) is a first-run point.

### Checked and sound

- MD5's forbid of `seen 6390` after the second use: wire, so no line is needed; its window stays in its step through the trailing
  hold; a second summon is a new guid and writes a new `seen`.
- MT5 cannot fall: the door never had Interact Condition (flags 32). It is kept as a recorded read and the quote says so.
- `.go object 44766` instead of the SHEET's `.go xyz`: one hop onto the trigger itself, inside both hooks' 30 yd; accepted.
- The Setup premises (MT1, MD1, no living Ulag, the quest state) are control-step premises: a failed one makes the card nelze, as
  the SHEET wants.
- The SHEET's `until` count of units named Ulag is not built (no client call lists units). MD5 is now `seen 6390` `max 1` in the
  Door step plus forbids after the second and third uses, which says the same thing.

## 2. ti-door

### D1 (required): the same Ulag-dependent premise in Door alone

What happens: Door alone held the same-level premise, `.npc aiinfo` with a `wait_for` and an `AIName: ` premise: on a world
without Ulag, MD6 became nelze or the run stopped. The change: Door alone holds only `summon_checks` (one `seen 6390`, the spot
grid) and the eyes. A new step Place, before Kill, holds the same-level premise and the `.npc aiinfo` that `lab = false` is read on
(no clause reads that reply; UL1 is ti-ulag's). The `ai` mark must stay: the parser refuses `lab` without it.

### D2 (required): MT2 had only chat reads

The change: a wire forbid of `go~ 104593 state 1 -> 0` after the use within 6 s, as in ti-ulag's After.

### D3 (recommended): the kill starts behind a closed door

The same as C7: Kill starts with a door click. Kill stays unjudged (cleanup only).

## 3. The builder's open decisions

| decision | answer |
|---|---|
| Ulag count: `seen 6390` first, plus a forbid of a second after u2 | sound; now `max 1` on the first and forbids after u2 and u3 (C4, C7) |
| UL2's spell forbid not built | built: a substring forbid on the wire needs no spell id (C6) |
| the Trigger reads at t+3 after the lock-43 cast | wrong: the cast is 5 s; reads at t+7 and on the wire (C1) |
| `use` where the client refuses a click | legal as a FALLBACK: `use` is a GM-hand CMSG_GAMEOBJ_USE and the server path after it is the same (`PlayerCanUse` -> `Use()` -> the goober quest test at `GameObject.cpp:1749-1754`), so no module defect hides behind it. The client's own refusal (benilla `cursor_mode.rs:301` greys an Interact Condition object without dynamic flag 0x1) is not read: a gap, written in the cards' headers. A `click` there would stop the run (NoAction). |
| `depends` without `rows:` | added `rows:Tirisfal Glades` |
| the lint-forced same-level premise | it stays, but in a step of its own before the fight (Ulag in ti-ulag, Place in ti-door), so its failure never turns a summon claim into nelze |
| the `ai` mark plus `.npc aiinfo` in ti-door | kept, because `lab = false` needs the mark; moved to Place, no clause reads it |

## 4. Gaps written down

- The client's refusal of the trigger without an incomplete quest is not read (`use` is sent instead).
- MD9 / D2: the 300 s despawn itself is not waited for; the despawn type is read.
- MT5 is a read that cannot fall on this world (the door never had the flag).
- Avoid 02:00-03:00: Event 152 (Southshore Assassins) writes map-0 console errors that every step's `forbid_err` reads.
- First-run points: the Opening cast reaching the server, Deathguard Kel 44557 (stands still), the rats 4075 (wander), the
  `.go object` landing, whether Ulag comes out through the door, the 5 yd aggro at the door spot.

## 5. Edits

| file | change |
|---|---|
| `ti_cards.py` | `E` takes `max` and `any`; `F` takes `anchor_on`; `OPEN_CAST_WAIT`, `TRIG_OPENS` / `TRIG_CLOSES`, `spot_grid`, `summon_checks`, `ul2`; ti-ulag rebuilt as Setup, Trigger, Door, Ulag, Again, Fight, After; ti-door as Setup, Closed, Quest, Door alone, Place, Kill; FALLBACK labels on `use`; `rows:Tirisfal Glades` in `depends`; est 150 / 110 s; header texts |
| `Mausoleum/ti-ulag/card.toml`, `Mausoleum/ti-door/card.toml` | regenerated |
| `SHEET.md` | section 5: the Built line (7 steps 46 clauses, 6 steps 23 clauses, reviewed) and the run lengths |

## Summary

Both cards are ready for runs on the C++ world (w2 / i2) and on the rows world (w1 / i3). On rows before the package the expected
result is: ti-ulag red in Trigger (MT4: the plain goober sets In Use and closes after its 10 s) and Door (MD4, MD3), nelze in Ulag, Again, Fight and After; ti-door red in Door alone
(MD6 / MD4), nelze in Place, Kill unjudged. Run the two one after another, not in parallel, and not between 02:00 and 03:00.

## After r385/r386 (2026-11-10): the lead is Orko

**The red.** i2-20261110-105255, ti-ulag, step Trigger (MT3 and MT3 / MT4 red, the MT4 forbid nelze, and MD3 red in Door after it).
One, a level 60 Human Warrior, was attacked by a Deathguard Elite as soon as `.gm off` made him visible, and the trigger's Opening
cast failed on the combat (`wire.log`):

```
421  10:55:04.422 attack start by 7980 on player [0xf130001f2c7a166b -> 0x1b]
424  10:55:04.422 seen 7980 hp 5134/5134 at 2365.1 355.9
427  10:55:04.466 target 7980 -> player
429  10:55:05.422 start 6478 by player
434  10:55:06.472 cast failed 6478 reason 0x23
```

No `go~ 104593 state 1 -> 0` followed, so the trigger never opened. 7980 hit him 35 times in the run. It is not a one-off. The
green i2 ti-ulag run i2-20261109-223250 had the same guard (`attack start by 7980 on player` at 22:35:07.015, line 521, 25 hits); it
stayed green only because the cast (22:34:58.651) had ended and the trigger had opened (22:35:03.533) first. The i2 ti-door runs
i2-20261110-095752 (48 lines) and i2-20261110-104321 (23 lines) and w1-20261109-220233 (2 lines) show the same attack. No w2 or i3
run shows it.

**The change.** Both cards play Orko, the level 60 Orc Warrior (`party = ["Orko"]`; a Horde lead plays alone). The Deathguards are
friendly to him, so the guard reaction is gone for every guard and not only for 7980, and the FALLBACK quote "One is an Alliance
Warrior" goes. 1819 is a Horde Warrior quest. It is still given by `.quest add` because the chain is not the subject. `.god on` is
dropped: Ulag hits for 21-25 (`melee by 6390 on player`), and the guards were the other reason. The card Lua never names the player
(`TargetUnit('player')` stays before the GM quest commands), so the slot names need nothing. Every "One" in a comment, a step text
and a quote now reads "Orko". The header gains a LEAD paragraph.

**What does not change.** No judged clause depended on the guards being hostile to the lead. The player-side forbids are Ulag's
alone (`target 6390 -> player`, `attack start by 6390 on player`, `melee by 6390 on player`). Ulag is faction 14 (`w0510:6998`),
hostile to every player. The hooks test only quest 1819's status (`tg:51-52`, `tg:69-70`) and summon at a fixed spot, so the lead's
side changes no mechanic. A guard's attack on Ulag (`on 6390 [`) is still the Mount step's premise. Ulag is hostile to the guards
whoever the player is, and the quote now names any guard, Bartholomew 1742 as the example.

**For the first Orko runs.** 7980 is no longer busy with the lead. If he or another guard reaches Ulag through the open door, the
Mount premise turns nelze, as with 1742 before. A guard that kills Ulag before Orko's swing lands leaves no credit. The Fight step therefore
holds a premise, `{ forbid = "on 6390 [", without = ["by player on 6390"] }` from s6 to e1: any `attack start` / `melee` /
`spell ... hit on 6390` line by another unit (the recorded form is `melee by 1742 on 6390 382`) makes UL3 nelze, not red. Orko's
own lines (`melee by player on 6390`, caster 0x1b) bar themselves, so a death to Orko alone is still read. ti-door's Kill is
cleanup and is not judged, so it gets no such premise.

Tool checks (dist `trt-0.2.0-4a60a943-beb71828b2`): `ti_cards.py --check` up to date; `lint-cards test-cases/Tirisfal-Glades`
2 cards, 2 clean, 0 errors; `play --dry` ti-ulag and ti-door both `ok`, `env.party: Orko`.
