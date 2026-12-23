# Bloody Coins card review (tc/bc-cards at 63b4d6d99), 2026-11-16

Scope: the two cards built by `test-cases/Bloody-Coins/bc_cards.py`:
- bc-vendor (One): Setup, Broke, Broke notice, Short, Short notice, Buys, Restore (as built: Setup, Broke, Short, Buys, Restore);
- bc-ambassador (One): Setup, Ask, Restore.

They were checked against:
- SHEET.md, all sections (V, A, W, C, G, S rows; D1-D10; plan 5 / 5.1; open checks 6; lab notes 7; coverage 8.1-8.3; DECISIONS);
- the module (`fork/1181dev:modules/mod-event-bloody-coins/`: `npc_arena_vendor`, `npc_arena_ambassador`, the README);
- the core at fork/1181dev:
  - `ScriptMgr` (the menu cleared before `GossipSelect`), `Player::CanInteractWithNPC` (only the creature's combat is checked;
    a player who has lost control is refused), `PrepareGossipMenu` (the menu-0 fallback with no npcflag-1 option);
  - `Commands.cpp`: `.npc summon` (`SummonCreature`, `TEMPSUMMON_DEAD_DESPAWN`, no DB write), `.npc delete` (`UnSummon` on a
    temporary summon, `DeleteFromDB` on a world creature), `.additem` with a negative count, `.unaura`, `.gps`;
  - the format strings 101 (`.gps`, "Map: %u (%s) ..." and "Have height data (Map: %u ..."), 467 / 468 (`.list auras`),
    539 (`.npc info`), 1034 / 1505 (`.npc aiinfo`);
  - `Spell.cpp` (the triggered self-cast skips the caster's state checks);
- the fork's base SQL by `git show`: Trixy 2562353 and the Arena Spectator 2554874 (wander 0, movement 0), the one 'Fergus'
  template 80927 (faction 12, no spawn), item 50015 (stack 200, no max count);
- the runner (`judge.rs`, `card.rs`, `wire.rs`, the play loop): `expect_fail` marks only a Failed step, never cannot-judge; a
  failing premise makes the step cannot-judge whatever its other clauses say; `until` at its maximum goes on with no mark; a
  `wait_for` miss stops the timeline; a `click` with nothing to do stops the run; `seen` / `gone` / `spell ... by <entry>` lines;
- the Moonglade, Stormwind City, Alahthalas and Tanaris reviews and generators, Karazhan-Crypt's notification watcher, and
  `test-cases/README.md`.

There was no DB access, no lab run, no game client and no sub-agent. The fixes are in the generator only, and the cards were
regenerated from it.

Tool checks, after the fixes:
- `bc_cards.py`, then `bc_cards.py --check`: up to date, 2 cards. The generator is LF: 0 CR.
- `lint-cards test-cases/Bloody-Coins`: 2 cards, 2 clean, 0 errors.
- `play --dry` (dist `trt-0.2.1-787508e4-b15a05c378`): both resolve ("self-contained"), bc-vendor 7 steps, bc-ambassador 3.

| card | as built | after the fixes |
|---|---|---|
| bc-vendor | **NO-GO**. F1: on a rows world Short opens the default page, its one premise holds, and its clauses go red unlisted (exit 1). F2: the notification clause rides in Broke and Short, so after R1 lands Short could never go green. F5: the pick runs on absent options. | **GO**. C++: Setup, Broke notice, Short notice, Buys, Restore green expected; Broke and Short red on the window clause until the item 1 fix lands (an open fix). Rows: Broke, Broke notice, Short notice declared; Short and Buys cannot judge by their six-options premise. |
| bc-ambassador | **NO-GO**. F6: the Restore's `seen 80927` forbid is vacuous (the unit is never created again in its window). F7: the `.npc delete` goes to whatever is selected. | **GO**. C++: all green expected. Rows: Ask declared (no option, no teleport). |

## 1. Findings and fixes

### F1 (blocker on rows, bc-vendor Short). Short went red unlisted on a rows world

Short's only gossip premise was "a frame opened" (`bc h2 options=`). On a rows world today Trixy has `gossip_menu_id` 0 and
`npc_flags` 1: `PrepareGossipMenu` falls back to menu 0, none of whose options carries npcflag 1, so the core's default page
opens with no option. The premise held, the pick did nothing, and Short's clauses failed with Short not in `expect_fail`: a red
rows run for a defect already named by Broke's V1. **Fix:** Short carries the premise `bc h2 options=6 ` (V1 is judged in
Broke): on rows Short is cannot-judge, as Buys already was.

### F2 (bc-vendor Broke and Short). The notification (V9 / D3) moved to steps of its own; Short's D3 `expect_fail` goes in now

The notification clause read in Broke and Short. Rows have no command that sends `SMSG_NOTIFICATION` (D3, an open core request,
never accepted), so after R1 lands that one clause keeps Broke and Short red for ever, and their window, coin and aura clauses
could never show green. **Fix:** a step after each failure, Broke notice and Short notice, reads the watcher (`bc ntN got=yes`)
and nothing else. Both go into the rows `expect_fail` now: Short notice is a real Failed step on rows today (the frame opens, the
watcher reads `got=no`), so it is declared from the first run rather than added later. When R1 is green, Broke leaves the list;
the two notice steps stay until the core command exists.

### F3 (bc-vendor). Item 3 (the wording) was judged

The builder judged "Blood Coins" against "Bloody Coin" as a fixed behaviour. Item 3 is Trivial: by the rule it stays a note.
**Fix:** no clause reads the wording; the record keeps it (`bloody=` / `old=` in the watcher line).

### F4 (bc-vendor). The notification watcher missed `UI_INFO_MESSAGE`

Benilla routes `SMSG_NOTIFICATION` to the UI error frame; the Karazhan-Crypt cards catch it on `UI_ERROR_MESSAGE` and
`UI_INFO_MESSAGE`. The watcher listened to `CHAT_MSG_SYSTEM` and `UI_ERROR_MESSAGE` only. **Fix:** all three events.

### F5 (bc-vendor, bc-ambassador). The pick ran on options that are not there

`trtsel(n)` called `SelectGossipOption(n)` whether or not the frame showed n options, and returned `sel=sent` either way. On the
rows' default page that picks nothing the card can name. **Fix:** `trtsel` returns `bc sel=closed` with no frame,
`bc sel=open none` when option n is absent, `bc sel=open picked` after the pick; every pick's premise is `bc sel=open`.

### F6 (blocker, bc-ambassador Restore). The despawn forbid was vacuous

The Restore forbade `seen 80927` over a window after `.gm off`. A `seen` line comes only at a unit's first sight; Fergus was
already streamed, so the line could not come whether or not the delete worked. Also the gone read picked Fergus and read the
target in one chunk, though `TargetByName`'s target comes a frame late. **Fix:** a mark `rd` just before the delete, an expect
`gone 80927` (wire, within 4 s of `rd`: the client is told the unit is destroyed); the pick by name in its own chunk, a 1 s wait,
then the `trtgone` read of the current target.

### F7 (safety, bc-ambassador Setup and Restore). An ungated `.npc delete`

`.npc delete` on a world creature calls `DeleteFromDB`. If the pick missed and another unit stayed selected, the Restore would
delete a spawn from the world DB. **Fix:** the delete is sent from Lua only while `UnitName('target') == 'Fergus'`, with a premise
`bc delete sent`. The Setup first sweeps a Fergus left by an aborted run (an `until` that deletes a picked Fergus and ends after
three empty picks, at most 12 s), so the summon's Fergus is the only one.

### F8 (bc-ambassador Ask). `Map: 0` matched the height-data line

The `.gps` reply also prints "Have height data (Map: 0 VMap: ...)", whatever the map. **Fix:** `Map: 0 (`.

### F9 (prose, bc-ambassador). A parity card, not a shipped player path

No Promoter is spawned (A5, item 4), so no player meets the script. The SHEET's reason holds: the script is registered and R1
must copy it, so the card is kept as the parity proof of the dialog and the teleport. **Fix:** the header says so: if the
module spawns the Promoters the summon becomes a `.go creature` to the spawn and item 5 a judged step; if it drops the script,
the card retires.

### F10 (prose). The header's fix list named item 3

**Fix:** the header names item 1 as the one module fix not on the module yet; the vendor header says which items are notes and why.

## 2. SHEET 8.2: the module defects decided

The rule: a module defect a player can see gets a module fix and the rows copy it; the cards judge the fixed behaviour.

| item | class | decision | the behaviour the cards judge |
|---|---|---|---|
| 1 | Low, seen | **module fix, judged** (Broke, Short: `frame=closed`) | a buy with too few coins sends the notification and **closes the window** (`CLOSE_GOSSIP_MENU` before the return). Red on C++ until the fix lands, no `expect_fail` on a C++ world. R1 copies it: the vendor options take `action_menu_id` -1 (the R1 text says 0 today), which also closes D5. |
| 2 | Low | **note**: no player way meets it | the buffs are triggered self-casts of the top rank of their scroll and potion, so no stronger aura refuses one, a triggered cast skips the caster's state checks, and a stunned or dead player cannot open the dialog. No step. |
| 3 | Trivial | **note** | the wording is recorded, not judged (F3). |
| 4 | Low (content) | **note**, a design question | the card keeps the summon for parity (F9). |
| 5 | Low | **note** today | the core lets a player in combat open a gossip (only the creature's combat is checked), so the escape is real, but only where a Promoter stands, and none does. A judged step if item 4 spawns them (refused in combat). |
| 6 | Trivial | note | none. |
| 7 | Doc | note | none. |

## 3. Expected fails on rows (i3 / w1 only; none on a C++ world)

- bc-vendor: `Broke` (V1: no option; V10), `Broke notice`, `Short notice` (D3). Short and Buys are cannot-judge by their
  six-options premise; Restore is green.
- bc-ambassador: `Ask` (A1 and A2: no option, no teleport). The builder's drop of the SHEET's A2 option premise is right: with
  it Ask would be cannot-judge on rows, which `expect_fail` does not count, and the declared fail could never be reached.

## 4. Checked and sound

- Every V and A row of 5.1 is judged in its step and window: V1 in Broke, V2-V8 and V14 in Buys, V9 in Broke / Short and the
  notice steps, V10 (item 1) in Broke and Short, A1 and A2 in Ask; W2 recorded only (no GetAI on either script).
- Windows, by hand: every `after` / `before` pair has both marks in its step; each read's end mark is set after its wait, so a
  later read falls outside; the chat forbids (`id: 12178 `) sit in windows that hold a `.list auras` reply; no `wait_for` (the
  replies are `until`s with a maximum); `.gm off` reads come after 2 s; `spell 14867 by 50015` within bN..bN+3 per buy; the bag
  counts 16 -> 15 -> 12 -> 9 -> 6 -> 3 -> 0; the aura reads after each buy; the arrival by `.gps` (map 0, within 3 yd of the
  landing point, 50 yd from the start).
- Setup: one hop each, god mode, coins by `.additem` (the only source is a PvP kill), the summon; the dialogs, picks and the
  teleport are a player's, GM off. The `.unaura` list matches the module's spells: 2379, 12178, 12176, 12174, 12179, 12177.
- Restore: coins removed by the counted negative `.additem` (bags only, after a bag count), the six auras removed and read
  absent, the summon unsummoned (temporary, no DB row) and the lead back at the stands.
- The read formats: `Target unit has %d auras:`, `id: %d eff:`, `Faction: %u.` / `npcFlags: %u.` (split lines), `AIName: `.
- The gossip API: `GetGossipOptions()` returns text / type pairs (`table.getn / 2` options); the watcher and `trtfr` read
  `GossipFrame:IsVisible()`.

## 5. Left open for the first runs

- The notification's event (`UI_ERROR_MESSAGE` or `UI_INFO_MESSAGE`) and its text on benilla: recorded by the watcher.
- The page and option texts (benilla's, tolerant substrings): recorded on the first C++ run.
- That the C++ window today stays open after a failed buy (expected red on `frame=closed` until the item 1 fix lands).
- The `gone 80927` line's timing after `.npc delete` on a summon (4 s is wide; a GM sees the unit until it is destroyed).
