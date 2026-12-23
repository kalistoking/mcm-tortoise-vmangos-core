# Northwind card review (tc/cards-new-way at da2c934b7), 2026-11-14

Scope: the two cards built by `test-cases/Northwind/nw_cards.py`:
- nw-keg: Setup, No quest, Keg A, Keg B, Complete, Respawn, Cleanup;
- nw-joust: Setup, Wait, Show, After.

Both play One, the level 60 Human Paladin, alone. They were checked against:
- SHEET.md (all sections: the rows W, J, KG and Q, the plan 5.1, the lab points of section 7, R1 of 8.2, DECISIONS 1-9, O1-O3);
- the module (`fork/1181dev:modules/mod-zone-northwind/src/northwind.cpp`, cited as `nw:`) and the core it calls:
  - `GameObject.cpp`: `Update` (GO_READY, GO_ACTIVATED, GO_JUST_DEACTIVATED), `UseDoorOrButton`, `Use`;
  - `Object.cpp` `SummonGameObject`; `GameObject.h` `isSpawned`; `SpellHandler.cpp` `HandleGameObjectUseOpcode`;
  - `Commands.cpp`: `.gobject info`, `.npc aiinfo`, `.quest status`; `SharedDefines.h` (the flag names); `World.cpp` and `mangosd.conf.dist.in` (listen and visibility ranges);
- the fork's SQL by `git show` (`w0605`: every creature and keg spawn round the quarry and the tilting ground);
- the runner's source, read only: `card.rs` (`click`, `use`, `until`, `[preconditions]`, `[[scaled]]`), `timeline.rs` (a click with nothing to do stops the run), `wire.rs` (`NEAR` = 60 yd, 2D, for ground moves only), `judge.rs`, `lint.rs`;
- benilla's `cursor_mode.rs` (15a05c378): an object flagged IN_USE or NO_INTERACT is not highlightable, so a right-click on it has nothing to do;
- `test-cases/README.md`, the Westfall and Wetlands reviews, and the `[[scaled]]` cards of Naxxramas and Blackwing Lair.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `nw_cards.py`, then `nw_cards.py --check`: up to date, 2 cards. The generator is LF (0 CR).
- `lint-cards test-cases/Northwind`: 2 cards, 2 clean, 0 errors (teleport-floor: 6 points checked).
- `play --dry` (dist `trt-0.2.1-787508e4-b15a05c378`): both resolve ("self-contained"). nw-keg: precondition `lab=false`, 8 steps (one written by the runner). nw-joust: precondition `lab=true`, 4 steps.

| card | as built | after the fixes |
|---|---|---|
| nw-keg | **NO-GO**. F1: on C++ the run stops at c2, the click on the pending keg, so KG5-KG11 are never judged. F4: the rows-today claims are wrong. | **GO**. C++: every judged step can be green. Rows before R1: No quest is green on the first run after a world start; Keg A is declared and the run stops at c1 (F4); the later steps cannot be judged. |
| nw-joust | **NO-GO**. F2: J7's second point is never written on C++. F3: `lab = true` cannot be met on any rows world, and its line is in no build. | **GO as a card**. It cannot be played until the scale exists on a world (the module's knob, and the rows overlay). Until then every run is cannot judge by its scaled proof and its lab line, never red. |

---

## 1. Findings and fixes

### F1 (blocker, nw-keg Keg A, C++). The click on the pending keg stopped the run

c2 right-clicks keg A at p1+2 (KG6). StartExplosion has set GO_FLAG_NO_INTERACT by then (`nw:517`). benilla's cursor does not highlight an object flagged 0x11, so the click has nothing to do and the runner stops the run ("nothing to do: no service on ..."). Every C++ run would end there, before KG5, KG7, KG8, Keg B, Complete and Respawn. On rows after R1 the same happens (R1 sets the same flag).

**Fix:** c2 is now the GM verb `{ use = { object = 5025734 } }`, labelled FALLBACK. It sends CMSG_GAMEOBJ_USE with no cursor. The server refuses a NO_INTERACT use itself (`SpellHandler.cpp:310-312`) before the module's pending gate (`nw:461-462`). The check is unchanged: no gossip frame by c2+2. The player's side (no click is offered) is read from the client code; the card cannot judge it.

### F2 (major, nw-joust Show, C++). J7's second point was never written

The wire writes a ground `move` only for a mover within 60 yd of One, measured in 2D at the mover's place (`wire.rs:93`, `:476-491`). The defeated's run to its ready point starts at its spawn (-7519.59, 985.34). That is 63.5 yd from the old watch spot (-7552, 1040), so `to -7540.1 996.9` would be missed and the step red on C++.

**Fix:** the watch spot is now (-7553, 1033, 49), with floor 48.94 and a single surface (new rows in `nw_floor.tsv`). From there:
- every mover's start is at most 58.2 yd away, and the defeated runs toward One;
- the speaking spectator 2589385 is 24.2 yd away in 3D, inside ListenRange.Say (25 in the code, 40 in the conf);
- the duke is 14.7 yd away, and One is 13 yd west of the lane;
- every unit within 45 yd is faction 12 (Sir Amberwood 62164 is added to the trash note).

### F3 (major, nw-joust). The lab line had no source on either mode

`lab = true` was judged on a `timer scale` line after the mark `ai`. No `timer scale` exists on fork/1181dev, so no C++ build prints it today. No row can make `.npc aiinfo` print it, so a rows world could never meet the precondition.

These alternatives were tried and refused by the tools:
- no `lab` key: lint wants a `[preconditions]` table;
- an empty table: the parser refuses it ("names nothing");
- `lab = false`: lint's `release-scaled` refuses it with a `[[scaled]]`;
- `modules` / `modules_off` / `ai`: each would pin one mode.

**Fix:** keep `lab = true`, which is right for a development card. Move the duke's evade (the mark t0) from the Setup into the Wait step, right after the `.npc aiinfo`. The lab window (mark `ai` to the step's end) now covers both of these:
- the C++ lab line: the module fix's knob line in the duke's `.npc aiinfo` (SHEET 8.2 item 1);
- the rows lab line: the rows lab overlay's lab-only talk row on the duke's evade event, whose text holds `timer scale`. This is the event whose SET_EVENT_TIMER the overlay already scales.

Both are named open in the prose, and neither is accepted. J1's forbid now starts at t0+1. The evade can clean up a show in progress (`nw:218-230`), and the Setup is a control step either way. The `[[scaled]]` live proof (the intro yell after the mark j) stays the proof of the value.

### F4 (major, nw-keg on a rows world before R1). The keg sticks, and the run stops

A plain BUTTON's use calls UseDoorOrButton: IN_USE and the state flip. With autoclose 0, nothing resets it (`GameObject.cpp:1513-1525`, `:664-672`) until a restart or the grid's unload. So:
- c0 (KG3) leaves keg A In Use;
- at c1 benilla offers no click, and the run stops inside the expect-failed Keg A;
- Keg B, Complete and Respawn never begin: they cannot be judged, they are not green;
- a second rows run before a restart stops at c0.

The builder's "KG3 and KG10 are green on both, today and after R1" was wrong for today. After R1 the use row ends every inert click as handled, so nothing sticks.

**Fix:**
- The prose says this exactly: one rows run per world start until R1.
- The Setup now has a premise: keg A's `.gobject info` "Flags:" line has no "In Use" (`SharedDefines.h:302-322`). A stuck keg then names its cause.
- KG3 stays on keg A. No other keg is in reach of A's hop, and a fourth keg would add a hop and a clear and still stick after one rows run.

### F5 (minor, nw-joust Show). The intro window had 0.3 s at its low edge

j is set by the clock (t0+112, polled every 0.25 s), and t0 is the stamp after the evade's say. The show starts on the tick when the timer runs out, which can be up to one tick early (`nw:233-250`). The intro therefore lands at about j+7.3..j+8.4.

**Fix:** the intro, the jousters' `seen` and the recorded intro now open at j+6 (window j+6..j+11). Every later beat keeps its offset from the intro (`nw:279-298`). Checked one by one, each window has at least 0.8 s of margin:
- ready points: j+11.8..12.9;
- determine: j+23.3..24.4;
- charge: j+31.8..32.9;
- slam: j+35.6..36.7;
- kill: j+36.1..37.2;
- victory: j+39.1..40.2;
- praise: j+41.3..42.4;
- glory: j+43.8..44.9;
- despawn: j+50.3..51.4.

### F6 (minor, nw-keg Keg A). The flame's `go-` window started too late

The flame is summoned with respawn 6, not spawned by default. Its timer runs on whole seconds of `time()`, so it leaves 5-6 s after the summon (`GameObject.cpp:480-520`, then `:691-783` destroys it for the client). The window p1+5..p1+9 had almost no margin at its low edge.

**Fix:** the window is now p1+4..p1+9.

### F7 (minor, nw-keg prose)

The prose said B's pick comes "at least 15 s" after A's. It comes about 35 s later (A's step to e1, then the hop, the GM switch, the clear and the click). Keg A's return is due at p1+305..307: the 5 s explosion timer, then 300 s on whole seconds (`nw:70`, `GameObject.cpp:771-773`). The window p1+300..312 holds it, and B's return (about p1+340) falls outside.

**Fix:** the prose now says so.

---

## 2. The builder's points

- **W2 in the Wait step:** accepted.
  - `.npc aiinfo` prints "AIName: %s (%s) ScriptName: %s", where the class is the typeid name (mangled on GCC, `15CreatureEventAI`). "npc_duke_sherwoodAI" does not match the ScriptName "npc_duke_sherwood". The one `any` clause takes either class, and the world names the mode.
  - The `wait_for "AIName: "` comes on every world.
  - nw-keg's `lab = false` proof (`.npc aiinfo` on the Golem, 18.3 yd from A's hop) prints no lab line on any build: accepted.
- **The extra No quest step (KG3):** accepted. On C++, OnUse returns true with no gossip when 41677 is not incomplete (`nw:465-466`). For rows, see F4.
- **GM off before `.aoedamage`:** accepted, as in the other cards.
- **J4 and J15 as one `any` clause with `per_unit`:** accepted. `seen` and `gone` lines are written for every unit, with no 60 yd filter (`wire.rs:689-724`).
- **Run-to points matched as `to <x> <y> `:** accepted.
  - MoveCreature uses MOVE_FORCE_DESTINATION | MOVE_STRAIGHT_PATH (`nw:398-399`), so each spline ends on the literal point.
  - All eight literals round to the card's one-decimal text as f32 (for example 996.851990 gives 996.9, and -7534.549805 gives -7534.5).
- **Yells and says matched on a plain word or two:** accepted. The texts as benilla shows them stay unverified (section 3).
- **The Respawn wait:** accepted, with F7's prose.
  - KEG_RESPAWN_DELAY_SECS is 300. FinishExplosion's SetLootState(GO_JUST_DEACTIVATED) resets the flags to the template, because `animprogress` is 100 (`GameObject.cpp:751-763`). The keg is destroyed for the client (`go-`), and Map::Add at the respawn sends it again (`go+`), so c5's click is offered again.
  - W is 57 yd from keg A in 3D, inside Visibility.Distance.Continents.Min (60).
- **`.quest status` premises:** "Quest ID: 41677 - [INCOMPLETE]" and "[COMPLETE]" match `Commands.cpp:4276` ("Quest ID: %u - [%s] - Rewarded: ..."). The counter is read from the quest log ("(%d+)/15"), not from the server.
- **`.gobject info`:** by database guid. It answers "Object is spawned." (`Commands.cpp:9772-9773`) and a "Flags:" line (used by F4).
- **Windows:**
  - Every window's start and end marks are set in its own step, and every read after a closing mark falls outside it.
  - The chat forbids have a line inside the window: KG4 has g1; J1 has pw; J15 (After) has pa; J11's late forbid has pj.
  - J11's early forbid (j..j+34) has the intro yell and the says on a world that plays the show. On a world with no show it cannot be judged inside the declared step.
  - No `wait_for` waits on a line that one mode never prints. No `.gm on` falls inside a `go-`, `gone` or `go+` window.
- **expect_fail:** only on i3 and w1.
  - nw-keg: Keg A, Keg B and Respawn are declared. No quest is green on the first rows run (F4); Complete does not begin before R1.
  - nw-joust: Wait and Show are declared, and After cannot be judged by its premise. Before the scaled overlay exists, the whole run cannot be judged by its preconditions.
  - No `rows:` depends: correct until R1 lands. O1-O3 are named open.
- **Hostiles (3D, `w0605`):**
  - At A's hop: the Golem at 18.3 yd (wanders 10) and three more at 28.6-38.9, all inside the 35 yd clear.
  - At B's hop: the Demolisher 2585875 at 19.8 yd, cleared at 25. The rest died in the Setup's clear.
  - At C's hop: the Supervisor 2585898 at 28.2 yd, outside both clears and outside aggro.
  - W: 45.2 yd from the nearest. The watch spot: faction 12 only.
  - The helper 8662 is faction 35, and 27745 hits only its enemies.
- **Lead faction and Setup:** both lead lines match the content: quest 41677 is Alliance only, and the show is in an Alliance town. Each Setup is one hop plus the premises. The judged parts are a player's clicks and picks, apart from c2 (F1) and the named FALLBACK reads.

## 3. Open for the lab

1. benilla texts: the gossip text ("single spark could obliterate"), the option ("[Blow up the keg]"), the quest log's "N/15" line, and each yell and say.
2. "X dies." for an NPC killed by an NPC (J11). The defeated dies 12.8 yd from the new watch spot.
3. The client's `go-` and `go+` for keg 2020173 at p1+5 and p1+305..307, and the flame's `go-` at 5-6 s.
4. The new watch spot: the hop lands on 48.94, the duke can be picked by name at 14.7 yd, and the spectator's says are heard at 24.2 yd.
5. `use` on the pending keg: no gossip and no server error.
6. A rows world before R1: keg A stuck "In Use" after c0, and the run stopping at c1 as F4 predicts.
7. nw-joust needs both scalings before any run can be judged: the module's JoustIntervalSecs knob with its `timer scale` aiinfo line, and the rows lab overlay (SET_EVENT_TIMER to 120000 plus the `timer scale` talk row on the evade event).
