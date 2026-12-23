# Pompa card review (tc/po-cards at 7dffc2abd), 2026-11-21

Scope: the one card built by `test-cases/Pompa/po_cards.py`, po-avatar (One): Setup, Fight, Soul, Rematch, Kill, Respawn, Restore.

It was checked against:
- SHEET.md, all sections (W, F, K, B, S, G rows; the D table; plan 5 / 5.1; defects 8.2; R1; open checks; DECISIONS), with the
  decisions in force over its defaults: items 1, 5, 6, 8 and 9 get a module fix that the rows copy, item 1 makes the 10-item gate
  count the equipment 0-18; rows equal the C++, D6 (the gate) and D7 (the pet branch) open with core requests, D5 closed by
  SET_RESPAWN_DELAY `datalong3`;
- the module at fork/1181dev (`boss_pompa.cpp`, every file): Reset, Aggro, KilledUnit (level 50, the backpack slots 23-38, then
  DoCastSpellIfCan 21054 and the yell), JustDied (the respawn delay), UpdateAI (Nova by DoCast re-rolled at every try; Cleave,
  Thunderclap and Smite re-rolled on CAST_OK);
- the core at fork/1181dev: `.npc summon` (`SummonCreature` at the GM's spot, TEMPSUMMON_DEAD_DESPAWN, no DB write), `.npc delete`
  (UnSummon on a temporary summon), `SaveRespawnTime` (returns for a pet or a creature with no static spawn data,
  `Creature.cpp:2767-2770`), DoCastSpellIfCan / DoCast while casting, `SendSpellStart` (every non-triggered spell), no pushback for
  creatures, out-of-combat regeneration (a third of the pool every 2 s, also right after an evade), the health fields sent as per
  cent to a client that may not see the values, `Unit::Attack` (no combat flag for the player; the first blow sets it in the same
  call as the victim's AttackedBy), the strings 467 / 468, 539, 541, 582, 1034, 1504 / 1505 and `HandleGodCommand`'s literals;
- the spell rows 8078, 16044, 20696, 21054 and 23858 (cast times, ranges, radii, recovery categories), the creature rows of 50055
  and Zorbin Fandazzle (guid 50014);
- the runner (`card.rs`, `judge.rs`, `timeline.rs`, `wire.rs`, `report.rs`): a `wait_for` miss stops the timeline and its `within`
  counts from the wait's first tick; `MarkRef` takes `name+secs`; `anchor_on` takes the first line from `after` or the step start;
  `expect_fail` marks only a Failed, non-control step, a failed premise makes the step cannot judge; `{ melee = true }` starts no
  swing; the runner's own "swing refused: facing" clause;
- the reviewed models: Nerubian-Overseer (`no_cards.py` and its first lab round, w2-20261121-093344: the client clock, the face
  before the swing, the recorded `.npc info` / `.npc aiinfo` / `.die` formats), Bloody-Coins, Silithus, Moonglade, Burning-Steppes,
  and `test-cases/README.md`.

There was no DB access, no lab run, no game client and no sub-agent. The fixes are in the generator only, and the card was
regenerated from it.

Tool checks, after the fixes:
- `po_cards.py`, then `po_cards.py --check`: up to date, 1 card. Generator and card are LF: 0 CR.
- `lint-cards test-cases/Pompa`: 1 card, 1 clean, 0 errors (lua-syntax and teleport-floor included).
- `play --dry` (dist `trt-0.2.1-667b0e00d-b383b27b03`): "ok: the card resolves and is self-contained", 7 steps.
- No `card-stages.toml` exists on the branch, so no stage entry was added.

| card | as built | after the fixes |
|---|---|---|
| po-avatar | **NO-GO**. F1 stops every run of both modes at the Pull: no swing is started before the wait for the boss's attack, and the boss is neutral. F2 times every Lua read from a stamp about 3 s late. F5 the item gate is judged where both gates pass, so the fixed behaviour is never read. | **GO**. C++: Setup, Fight, Rematch, Kill, Respawn, Restore green expected; Soul (K1, K2) red until the module's item-gate fix lands, with no `expect_fail` on a C++ world. Rows: Fight, Soul, Rematch, Respawn declared on i3 / w1; Setup, Kill and Restore judged. |

## 1. Findings and fixes

### F1 (blocker, both modes). The Pull and the Rematch waited for an attack nobody started

Both pulls did `{ melee = true }` and then `wait_for` the wire `attack start by 50055 on player`, with the swing (`trtback()`)
only after the wait. The hold keeps range and facing but starts no swing, and the boss is faction 31, neutral to all: it attacks
only once struck. The wait missed after 12 s and the timeline stopped, on C++ and on rows alike. `trtback()` also swung before any
turn to the boss, which the runner's own facing clause turns red. **Fix:** pick, step back, hold, `until trtback()` (now only
"picked and within 9.9 yd"), then `face = "target"`, 1 s, the swing (`trtswing()`), and only then the wait. Every later return
to the boss (`back_on_boss`) is the same pick, face, wait, swing. The ATT expectation's window grew from 12 to 30 s after s1 (45 s
in the Rematch, which first waits up to 10 s for the evade) because it now covers the walk in and the turn as well.

### F2 (the Lua clock). The reads were timed from a stamp made after the wire wait

`trtA` and `trtB` were stamped by a Lua action after the `wait_for` returned; the first lab round of another event card measured
such a stamp 3.3 s late, which puts the yell reads (a-1.5..a+2.5) and the a+10.5 aura read on the wrong second. **Fix:** the
watcher registers PLAYER_REGEN_DISABLED; each pull arms its own clock (`trtArmA`, `trtArmB`) and the first fire sets it. One's
first blow sets his combat flag in the same server call as the boss's AttackedBy and attack start, so the client clock sits on
the wire anchor. The action after the wait stamps the clock only if the event never came and prints `po a late` / `po b late`;
a forbid on that line in each step makes such a run red rather than wrongly timed. The yell windows are back to the SHEET's
a-1..a+2 and b-1..b+2. The Rematch re-arms, because One's death and revive ended his combat.

### F3. `StopAttack()` is a nil global in benilla

The Soul step opened with `StopAttack()`, an error in the client. The Fight's closing `{ melee = false }` already stops the swing.
**Fix:** removed.

### F4 (K1). The heal read was a single raw sample at d+0.5, open to the evade's regeneration

`trtk1()` compared a raw `UnitHealth('target')` to h0 once at about d+0.5. Two faults:
- The health fields reach a client that may not see the values as per cent (max 100) and otherwise as raw values. The h0
  premise "35 to 45" then fails on raw values (209000).
- The boss evades at One's death and regenerates a third of its pool every 2 s from then on. A read at d+0.5 includes a tick
  about a quarter of the time, so a correct heal reads 47 points and goes red.

**Fix:** `trtbr()` reads 100 * UnitHealth / UnitHealthMax, valid either way, for h0 and for K1. The death poll (every 0.1 s) and a
1.6 s poll after it sample the boss's health. The first rise of 5 points or more is kept with its time. K1 is green for a rise of
12 to 22 points (70000 of 512000 is 13.7, a crit 20.5) in d-0.5..d+1.5, or 45 to 56 when a regeneration tick lands in the same
0.1 s sample. A regeneration tick alone (33 points, the rows today) is no heal. The premise `read=yes` needs at least five samples
after the death. Holy Nova's heal of its caster is under 1 point and stays under the 5-point threshold.

### F5 (item 1). The card met both gates, so the fixed gate was never judged

The builder gave One 10 or more backpack items (`.additem 25`) and required 10 or more worn items, so the old gate (the backpack,
23-38) and the fixed one (the equipment, 0-18) both passed. The brief's rule: if a step can judge the fixed gate, it does. One
direction is a player's act: keep nine or fewer items in the backpack while wearing ten or more. The fixed module heals and yells,
the old one refuses both, and the rows (no gate, D6) heal as the fixed module does.

The other direction would need One undressed below ten worn items with a full backpack. It diverges from the rows (they would
heal) and it is not a state One can play from, so it stays unread (a gap, named in the header).

**Fix:**
- The `.additem` filler and its `.additem -n` are gone.
- The Setup moves backpack items beyond nine, one per 0.5 s tick, into free slots of bags 1-4 (`PickupContainerItem` twice, as a
  player drags them). It records each move and skips a bag that refuses a drop (a quiver). No item is created or destroyed.
- The Soul step's first read is the gate premise: backpack at most nine, worn at least ten, level 50 or more. If it fails (no
  bag room, too few worn items), the step cannot be judged instead of going red.
- The Restore undoes the moves, last first, and checks that the backpack count equals the Setup's and that no move is left or
  lost.
- Consequence, stated in the header and the quotes: on a C++ world the Soul step (K1, K2) is red until the module fix lands, with
  no `expect_fail` there.

### F6 (F12). The summon's own aim was not read

The other card's lab round showed that a summoned creature that attacks at once appears on the wire only as `target <entry> ->
player`, with no attack-start line. F12 forbade only `attack start by 50055` from `.gm off`. **Fix:** a forbid on
`target 50055 -> player` from the Setup's start to the end of its `.gps` probe. The probe gives the forbid a wire line before its
window ends.

### F7 (texts). The header and quotes followed the old design

The SETUP_WHY, the header's Restore, FALLBACK, TIMES, THE SOUL, THE ITEM GATE and D6 paragraphs were rewritten for F1-F5. "Mode
GOD : [OFF]" and the `.npc info` / `.npc aiinfo` / `.list auras` lines are no longer called unverified: they are core strings, and
the other card's run recorded them. The Setup's timeout grew to 220 s and the estimate to 270 s, to fit up to 40 s of moves.

## 2. The builder's deviations from the SHEET

| deviation | verdict | why |
|---|---|---|
| Pull and Fight one step | accepted | Every Fight window anchors on the Pull's attack line, and a window cannot reach across a step boundary. |
| K6 as its own Respawn step | accepted | The Kill (K9) is green on rows today. Inside a step that is expected red there, it would be hidden. |
| The stand as a literal `.go xyz` 40 yd south of Zorbin with a floor row | accepted | The coast and the sea are to the north. The south side is open land, and lint's teleport-floor check passes. The Setup reads One's place after both hops. Nothing is spawned within 120 yd. |
| No `.god off` in the Restore | accepted | God mode stays on, as in every card. Only the Soul step turns it off, and it turns it back on there. |
| The Capture Soul window opens at the poll start | accepted | Marks have no negative offset. No Capture Soul can come before the kill, and the poll starts after `.modify hp 800`. |
| The Pull waits 12 s | accepted with F1 | The wait now starts after the swing, so 12 s is generous. The ATT expectation itself spans 30 s from s1. |
| Yells read by a recorder, plus a chat forbid ending on a `.gps` probe | accepted | The recorder separates a yell from a say or an emote. The probe gives the forbid a chat line. |

## 3. Windows, by hand

All marks named below are inside their own step (checked in the card). Every Lua read ends with `w(wait)`, plus the generator's
1 s margin, before its closing mark, so a read printed just after a closing mark falls outside the window.

| clause | window | the C++ | verdict |
|---|---|---|---|
| F1 aggro yell | client clock a-1..a+2, read at a+3 | Aggro yells once per EnterCombat | right after F2 |
| F2 first Cleave | a+2..a+4.5 | Cleave_Timer 3000, tried every update until CAST_OK (next swing, melee range) | right |
| F2 gap | first+5..+13.5 | urand(6000, 12000) at CAST_OK, +1.5 behind a Smite bar | right |
| F2 count | 2..5 in a+2..a+30 | 3, then 6-12 s | right (min 2: 3 and 15 at the latest) |
| F3 first Thunderclap | a+3..a+9.5 | urand(4000, 8000) | right |
| F3 gap | first+6.5..+13.5 | urand(7500, 12000) | right |
| F3 slow on One at a+10.5 | aura read a+10.5..+12.5 | duration index 1 (10 s), radius 13, One in melee | right; a rare resist would make it red (noted) |
| F4 no Nova | a..a+7 | urand(8000, 12000) | right |
| F4 a Nova | a+7..a+30 | first 8-12 s, a skip while casting re-rolls 8-14 s | right |
| F4 no second Nova | first+1..+7 | urand(8000, 14000) at every try | right |
| F5 first Smite | a+9..a+11.5 | 10000, on CAST_OK | right |
| F5 gap | first+8..+13.5 | urand(9000, 12000) | right |
| F5 cast end | start+1..+2.5 | 1.5 s cast, no pushback for creatures | right |
| F5 counts | 2..3 starts in a+9..a+30; 2+ ends in a+10..a+30 | 10, 19-22, 28-34 | right |
| K2 negative | recorder a..a+30, chat forbid a..bqe | KilledUnit only | right; the window ends on a `.gps` chat line |
| K1 wire | dp..d+1.5 | DoCastSpellIfCan in KilledUnit, the same tick as the death | right |
| K1 heal | first rise in d-0.5..d+1.5 | instant self heal 70000 | right after F4 |
| K2 yell | client clock d-1..d+2 | in KilledUnit after the cast | right |
| F1 second | client clock b-1..b+2 | every aggro after an evade | right after F2 |
| K9 | k..k+3, one dies line | `.die`, as at the overseer run (dies=1) | right |
| K6 | the corpse's `Full:3d`..`Full:7d` | urand(3,6) days + urand(0,24 h) | right (format 582, short form) |
| Restore `gone 50055` | rd..rd+4 | UnSummon | right |

The FALLBACK blows are named: `.damage 300000` (after the timed abilities are judged) and `.die`, with a recorded dies count. The
only `wait_for`s are the two ATT lines, which both modes produce (the default AI attacks back).

## 4. Rows, Setup, Restore, the world

Rows (i3 / w1), `expect_fail` = Fight, Soul, Rematch, Respawn, unchanged.
- The Setup is green on rows: the AI premise takes the rows classes, F12 holds for a neutral default AI, and the item moves are
  mode-free.
- The Kill (`.die`, one dies line) and the Restore are mode-free.
- No rows run stops early: both ATT waits come from the default AI.
- The Soul step on rows: One really dies (no Capture Soul, so a regeneration tick of 33 points is the only rise). That is a
  Failed step, and it is declared.
- A declared step that falls to cannot judge is neither expected nor an undeclared fail, so the exit stays 5.

Setup and Restore:
- `.npc summon` writes no row (`SummonCreature`).
- `SaveRespawnTime` returns for a creature with no static spawn data, so no creature_respawn row is written.
- The Restore deletes the corpse (UnSummon, checked by `gone 50055`), moves the items back, takes off the slow, and restores
  One's pool. The Soul step itself re-enables god mode and repairs the durability loss.

RUN WITH / NOT WITH: no world-wide state (no event, no DB row, no respawn save, no conf), so the card does not need its world
alone. It stays NOT WITH a second run of this card on the same world: both runs pick "Avatar of Pompa" by name (TargetByName takes
the nearest), stand on the same literal spot, and the Thunderclap / Holy Nova area would hit the other run's player. No other card
uses 50055 or Zorbin Fandazzle.

## 5. The module fix (item 1) the card now waits for

On the module fix branch: in KilledUnit, count the items in the equipment slots 0-18 (EQUIPMENT_SLOT_START..END) instead of
INVENTORY_SLOT_ITEM_START..END (23-38), keeping `>= 10` and the level 50 check. The rows copy the gate once the core can count
items (D6, open). Until the fix is on the line, the C++ Soul step is red (K1 wire, K1 heal, K2). That red is the open fix, not a
card defect.

## 6. Round 1 fixes

The first lab round (C++ w2-20261121-101810 and w2-20261121-102112, rows w1-20261121-101827 and w1-20261121-102128) found the module and the
Fight right (every timed ability in its window) and five faults in the card. The Rematch aborted in all four runs, so Kill, Respawn and
Restore never ran.

1. Setup premise "po lo" (all four runs: lua has 0x "po lo" in lo..loe). The read there is `trtgone`, which prints `po gone=yes`. The premise
   now expects `po gone=`, the line the read prints either way. Every other premise and expect of the card was checked against the string its
   window's action prints (`po g0 ok=yes`, `po mv moved=`, `po hp0 max=ok`, `po unit=ok idle`, `po gate ... ok=yes end`, `po h0 ok=yes`,
   `po dd dead=yes`, `po k1 read=yes ok=yes `, `po k2 beh=1 `, `po al alive=yes`, `po y1/y2 who=1 `, `po yt who=2 `, `po die=sent`, `po dk dies=1 end`,
   `po del=sent`, `po gone=yes`, `po bp2 back=yes`, `po hr max=ok`): only the Rematch's "po ev unit=ok idle" (fix 4) was wrong too.
2. Item kit for the fixed gate (Soul premise red in every run: `po gate bp=2 eq=4 lvl=60 ok=no`; the Setup's move only empties the backpack,
   `po mv moved=0`). The Setup now adds white cloth pieces until ten are worn: shirt 38, tabard 5976, necklace 9333, rings 7338 and 7339, cloak
   1372, vest 193, trousers 39, boots 40, gloves 711 (all level 1, not bound, no class or race need, no max count in the base item table), each
   only for an empty slot (read by `GetInventoryItemLink`) and only while fewer than ten are worn. Each is `.additem`ed, found in a bag and worn
   by `UseContainerItem` (a pick and `AutoEquipCursorItem` after three tries) before the next is added, so the backpack never holds more than the
   one. `po kit eq= bp= added= ok=` is a premise of the Setup (`eq>=10`, `bp<=9`). The Restore destroys exactly the recorded ids
   (`PickupInventoryItem` of the slot each is worn in, `DeleteCursorItem`; a bag copy if one never got worn), last first, and reads `po kr ok=yes`
   (the worn count is the Setup's again, no recorded id left), before the backpack moves are undone. The rows clause is unchanged (D6 open).
3. The revive (One stayed dead: `po al alive=no`). The dead client sends no SAY, so `.revive` is now whispered to himself
   (`SendChatMessage('.revive', 'WHISPER', nil, UnitName('player'))`), an `until not UnitIsDeadOrGhost('player')` waits at most 10 s, and
   `.god on`, `.modify hp 500000` and `.repairitems` follow by SAY. The alive premise stays.
4. Rematch premise "po ev unit=ok idle": `trtunit` prints `po unit=ok idle`. The premise expects that line in ev..eve.
5. Rematch wait. `wait_for ... after = "s3"` counted from the step's start, but the picks, the evade wait (up to 10 s) and `trtback` (up to 20 s)
   run before the swing. A mark `bs` now sits right after the face and before the swing, the wait counts 12 s from it, and the step's
   attack-line expect counts 14 s from it. Windows hanging on b still hold: the yell window y2 hangs on the clock trtB and the hold of b+3 is
   unchanged, and `po b late` (printed right after the mark b) is forbidden within 3 s of b, because the step ends about 6 s after b and a
   15 s window would never be fully played.

## Round 2 fixes

- Rematch premise: round 7 (w2-20261121-104621, w1-20261121-104637) printed `po unit=ok idle` in ev..eve, the premise still asked `po ev unit=ok idle`: it now asks the printed line.
- Restore kit read: the read prints `po kr eq=<n> e0=<n> left=<n> ok=yes end` (10:48:53 on w2), the clause asked `po kr ok=yes`, never a substring: now a premise on `po kr eq=` and the clause on ` ok=yes end` in kr..kre.

## Round 3 fixes

Evidence: w2-20261121-112208 (C++, 7/7) and w1-20261121-112208 (rows, 6/7, only Soul red). On w2 the boss's melee blow at 11:23:49.694 killed One (`hp- player 0/800` on the same time) and Capture Soul 21054 started in the same update: K1 and K2 green. On w1 One died inside the boss's own Holy Nova (`start 23858` 50.036, `hp- player 0/800` 50.103): the yell came, no Capture Soul. Cause on both modes: the module's KilledUnit casts Capture Soul with DoCastSpellIfCan, which refuses while the killing spell's hit is processed (IsNonMeleeSpellCasted), and the rows cast with the same flag. A kill by Cleave, Holy Smite or Holy Nova gives no Capture Soul; only a melee kill does.

- Fix 1, a melee kill. The fixed wait and the single `.modify hp 800` are replaced by a client handler on the combat log's melee lines (CHAT_MSG_COMBAT_CREATURE_VS_SELF_HITS / _MISSES) that sends `.modify hp 800` 1.2 s after each swing of the boss (base attack time 1800 ms, row 50055: the next blow comes 0.6 s later, and the w2 swings are 1.8 s apart), skips it for 3 s after any spell line of the boss (a cast beginning, a hit), and puts the pool back to 500000 at once after a missed swing. So a spell can only meet a pool of 800 inside the 0.5 s before a swing and never while the boss casts. The runner's wire is not used for the timing (it is read about 3 s late). If no melee line comes in 4 s the 800 is sent once and the premise tells. The poll's limit is 20 s.
- New premise of the Soul step, `po kk melee=yes`: the last damage line of the boss before One's death was a melee hit, not a spell hit (a Lua record; the line `po kk melee=yes sets=<n> fb=<bool> end` is printed after the poll). Without it K1 and K2 are cannot judge, not red. The handler stops there.
- The text of the 800 pool's comment now says why only a melee kill counts.
- Fix 2, the rows. The rows update 20261118790000 is applied (Fight, Rematch and Respawn passed on w1): `expect_fail` is empty, the KNOWN FAILS prose says so (D6 and D7 stay open core requests that One alone, with ten worn items and no pet, does not meet), and `core:sql/database_updates/world/20261118790000_world.sql` joins `depends`.
- Unverified until a run: the 1.12 event names and the texts "hits you" / "begins to cast" in the client's combat log; the fallback above covers an event that never fires.

## Round 4 fixes

Evidence: w2-20261121-113936, Soul fell to cannot judge (`po kk melee=no sets=2`). The wire shows `hp- 50055 800/800` at 11:41:17.922: the client's `.modify hp 800` hit the boss, because the death poll keeps the boss selected and a GM line acts on the selection. One kept his 500000 pool, never died in the poll, and the later steps aborted.

- Each pool line now selects One first (`TargetUnit('player')`), sends on the next frame (0.15 s) and picks the boss again on the frame after; the poll leaves the selection alone while a line is queued (`trtKq`).
- The pool is 2000, not 800. From the spell rows and the runs: Holy Nova 875-1125 (a crit 1688) and Thunderclap 24-26 cannot kill 2000; the boss's melee (2491 or more in all 76 hits of three runs) and Cleave (2798 or more) always do. Cleave 16044 is an on-next-swing spell (attributes 0x4), held apart from the generic spell, so `IsNonMeleeSpellCasted` does not refuse Capture Soul after a Cleave kill (w1-20261121-112208 lost it to a Holy Nova kill, a generic spell). Holy Smite (1350-1650, a crit up to 2475, a 1.5 s cast) is the one spell that could kill 2000: its "begins to cast" line puts the pool back to 500000, and no drop is sent within 2.2 s of one.
- The drop comes 0.7 s after a blow (the next at 1.8 s), the server has it about 1.0 s after the blow; a Cleave line counts as a blow for the premise.

## Round 5 fixes

Evidence: round 4 green on rows (w1-20261121-115608, 7/7) and on C++ but for F4 (w2-20261121-115307): no Holy Nova in a+7..a+30, the first at a+32.4. The module casts the Nova by DoCast with no result check and re-rolls 8-14 s at every try (`bp:145-149`), so a try due during a Holy Smite bar (a+10.0-11.5 and a+19.8-21.4 in that run) is lost; two lost tries in a row put the first Nova at up to a+40.

- F4's expect is now a+7..a+44.5 (first try at 12 at the latest, two re-rolls of 14, the rows tick); the Fight holds to a+44.5 and the Soul step starts at a+45. Every other Fight window keeps its a+30 end.
