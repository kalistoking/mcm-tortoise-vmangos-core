# Blasted Lands card review (tc/bl-sheet from 33eb16ef7), 2026-11-10

Scope: the two cards built by `test-cases/Blasted-Lands/bl_cards.py`:
- bl-servant-freed: Setup, Fight, Click, Cleanup;
- bl-stone-early: Setup, Early, Fight, Cleanup.

Both play One, the level 60 Human Warrior, alone. They were checked against:
- SHEET.md sections 1, 4, 5, 5.1, 7 and DECISIONS;
- `agent-wiki/gaps-checklist.md`;
- the module's C++ (`fork/1181dev:modules/mod-zone-blasted-lands/src/blasted_lands.cpp`) and the core's `Spell.cpp`, `Unit.cpp`, `Unit.h`, `ScriptCommands.cpp`, `Commands.cpp`;
- the client data (`<wow>/data - pro 1.18.2_7272/dbc`: Spell, SpellCastTimes, SpellDuration, Lock, LockType) and benilla-twow's lock chain and unit fields;
- the rows package `Claude outputs/d6-wip/bl-rows/` (trt repo), read but not changed;
- the judge in `crates/trt/src/testrun/` (card.rs, lint.rs, judge.rs, wire.rs);
- the model reviews `test-cases/Mulgore/REVIEW-cards.md` and `test-cases/Orgrimmar/REVIEW-cards.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks (dist `trt-0.2.0-4a60a943-beb71828b2`), after the fixes:
- `bl_cards.py --check`: up to date, 2 cards. The generator, the cards and this file are LF (0 CR).
- `lint-cards test-cases/Blasted-Lands`: 2 cards, 2 clean, 0 errors.
- `play --dry`: both cards resolve ("self-contained", precondition `lab=false`). Steps: 4 each.

| card | as built | after the fixes |
|---|---|---|
| bl-servant-freed | **NO-GO** (F1: the Setup premise fails on every world, so the whole run is cannot-judge; F2/F3: ST1 could never be green) | **GO** for the first runs. Rows red at Fight and Click until the rows package is applied (D1/D2/D3, expected). |
| bl-stone-early | **NO-GO** (F1, F2, F3 as above; F4: the Early step's premise fails on every world and hides ST1/SV7) | **GO** for the first runs. Rows red at Early and Fight until the rows package (D1/D2/D3); after the use rows alone, red at Fight on the death (D4, the card's reason). |

---

## 1. Findings and fixes

### F1 (blocker, both cards, both modes). `UnitHealth('target')` is real hit points, not a percent
The cards read the servant's health as a percent: the Setup premise `bl sv=ok hp=100 max=100 near`, the fight loop's `h <= 14`, the FALLBACK's `h <= 25`, the floor `trtMIN >= 10`, the Click premise `<= 15`, the Early read `>= 95`.
- The server sends percent values only with `ShowHealthValues = 0`. `mangosd.conf.dist` sets 1. The lab wire of every world shows real values (w2 `hp- 6390 172/260`, i2/i3 `hp- 62766 0/3284`, w1 `hp- 6172 0/205`). benilla's `UnitHealth` / `UnitHealthMax` return the raw field.
- **Effect:**
  - the Setup premise fails, and the Setup is a control step, so every run read cannot-judge;
  - the fight loop never ended before its cap;
  - the floor, shock and early reads judged nothing.
- **Fix:** every percent is worked from h and the max, as the C++ does (`Unit.h:452-453`):
  - full: `h == m`;
  - below 15 % (the loop's end, the Click premise): `h * 100 < 15 * m`;
  - the FALLBACK band: `h * 100 <= 25 * m`;
  - early: `h * 100 >= 95 * m`;
  - floor: `h >= floor(m / 10)`. The rows' INVINCIBILITY threshold is `GetMaxHealth() * pct / 100` in integers (`ScriptCommands.cpp:2511`), so it can sit 1 hp under an exact 10 %.
- The reads now record `hp=h/m`, and the floor read records `min=h/m`.

### F2 (blocker, both cards, both modes). The Fel Curse line `start 12938 by 7670` never comes
The hook casts with `CastSpell(pCreature, SPELL_FEL_CURSE, true)` (`bl:65`), a triggered cast.
- A triggered spell sends no SMSG_SPELL_START. It sends only the GO, because its SpellVisual (41) is set (`Spell.cpp:3680-3700`).
- The rows' cast (`blasted_lands_as_rows.sql:53`, command 15 with the triggered flag 2) is the same.
- **Effect:** ST1 is red on every world. SV6's death clause, anchored on that line, is cannot-judge.
- **Fix:** `CURSE = "spell 12938 by 7670 hit on 7670"`. The spell's effect target is 38 (script target), and the servant is the explicit target, so the hit is on itself.

### F3 (blocker, both cards). The ST1 window of 8 s is shorter than the act
Lock 99 is LockType 14 "Open Attacking". The opener One knows is 8386 "Attacking":
- cast time index 6 = 5 s;
- interrupt flags 31, so a move or a hit breaks it;
- range "Interact Range", 5 yd.

The hook's Fel Curse has a cast time of its own: index 15 = 4 s. A triggered cast with a cast time still waits it out. So the curse lands about 9 s after the click, plus latency.
- **Fix:**
  - ST1 is `within = 14` of `c` in both cards;
  - the Click step's `until` dead is 20 s (`max = 40`);
  - the Early step waits on a clock (`trtC`, set at the click) to c + 16, so the read comes at least 2 s after the latest curse the window allows.
- The quotes name the opener and both cast times.

### F4 (blocker, bl-stone-early Early). The SV1 premise hid ST1 and SV7, and a fighting servant breaks the opener
The Early step had the premise `attack start by 7670 on ` within 12 s of the step's start.
- Servant 2813 stands 20.6 yd from stone 42467 (wander 2). A level 60 player is outside its aggro reach there, so the premise failed and the step was cannot-judge on every world.
- Had the servant come, its melee would have broken the 5 s opener (ABORT_ON_DMG; god mode still takes the hit, `Unit.cpp:1000-1015`), and no curse would come.
- **Fix:** the Early step now runs:
  1. GM off;
  2. the click at once;
  3. 6.5 s for the opener (mark `ce`);
  4. One walks to the servant on the melee hold, with no swing. It takes him, so on C++ the curse lands on a servant with a victim, and the gate read is the aura check (`bl:116-117`), not the victim guard (`bl:114`);
  5. the clock to c + 16;
  6. the read.
- **New premises:**
  - `start 8386 by player` within 3 s of the click (the stone was really used);
  - `forbid attack start by 7670 on ` from the step's start to `ce` (no hit broke the opener).
- SV1 for this card moves to its Fight step as `melee by 7670 on player` within 10 s of the swing. The servant already took One in the Early step, so no new `attack start` comes there.

### F5 (high, both Fight steps, C++ mode). The 92 s cap was shorter than the fight
- **The arithmetic:**
  - One's hits are about 78-87 against a low mob (ti-door w2 wire);
  - against the servant's armour that is about 50-57 per hit at 1.3 s, about 42 dps;
  - the servant has 3800-4000 hp, so reaching 15 % takes about 80-95 s.
- **Effect:** a false SV2 red on C++ was likely.
- **Fix:**
  - the cap is 180 s (`until max = 185`);
  - the FALLBACK is a stall detector. Twenty s or more into the fight, with the health above 15 % and at 25 % or less and unchanged for 8 s, it sends `.damage 60` every 2 s, counted as fb=N;
  - est 230 s / 250 s.

The FALLBACK band follows SHEET DECISIONS 3. The stall itself (a C++ hit bigger than the band, the module defect) is unlikely with hits of about 55 against a band of about 195 hp.

### F6 (high, both Fight steps, rows mode). SV4 could not go red on rows today
After the loop's end (just under 15 %), the old wait was 3.5 s, about 2-3 hits. A servant with no 10 % floor would end near 11 %, and SV4 would read green on the rows world.
- **Fix:** the swing goes on 7 s (freed) and 12 s (early) after the health goes under 15 %. From 15 % the 10 % line is about 5 s of hits away, so a floorless servant passes it.
- In the freed card, the time from the shock to the curse is about 25 s, inside Spirit Shock's 30 s (SpellDuration 9). Both modes also recast while the aura is down and the health is low (C++ every update, `bl:93-95`; the rows' `CF_AURA_NOT_PRESENT`).

### F7 (medium, comments and quotes). "The shock's 3 s"
Spirit Shock lasts 30 s (duration index 9), not 3 s. The wait's comment and the quotes now say what the wait is for: the floor.

### F8 (medium, bl-servant-freed Click). The click spot hugged the stone
At 2.83 yd from the stone, the walk could end on the stone's collision ("blocked at"). It is now (-11612.2, -3399.0), 3.2 yd out on the servant's side and still inside the opener's 5 yd. The `reached X` premise stays, so a blocked walk reads cannot-judge, not red.

### F9 (low, quotes). Q2's objective index
The quest's Allistarj objective is the third (Razelikh, Grol, Allistarj, Sevine): ReqCreatureOrGOId3 / ObjectiveText3, not 2. The expected text "Servants of Allistarj Freed: 1/3" is right (QUEST_OBJECTS_FOUND `"%s: %d/%d"`).

### F10 (low, bl-servant-freed Click). `face = true` on the wait for the death
Nothing in the Click step needs a turn. A face there makes the step a "fight" for the judge's refused-swing rule while One stands at the stone with no swing. Removed.

## 2. The builder's deviations

| deviation | verdict |
|---|---|
| Cleanup steps added (`.die` if alive, `.quest remove`, `q=absent` premise) | Sound: not judged, so a rerun starts clean; the `.die` is labelled FALLBACK. |
| `.gm off` as the first act of Fight / Early | Sound: the servant's first attack falls inside the step. In Early it is now guarded by the no-attack premise up to `ce` (F4). |
| `until` loops instead of `wait_for` | Sound: a `wait_for` that misses stops the run, which would hide the rows reds behind a stop. |
| The shock mark from the health instead of the cast line | Sound as pacing only. SV2 is still judged on the wire's `start 10794 by 7670`. Fixed to `h * 100 < 15 * m` (F1). |
| SV4 by a Lua OnUpdate monitor read once at the end | Sound: the monitor sees every health change of the selected servant. Fixed to real hp (F1); its window now reaches past the floor (F6). |
| SV6 from the wire `hp- 7670 0/` | Sound: One stands next to the servant, so the `hp-` line is written, and 0 is the death. It depends on the curse line it is anchored on (F2). |

## 3. Checked and sound
- **W2:** `.npc aiinfo`'s reply. "ServantAI" is a substring of both the MSVC and GCC typeid names; "CreatureEventAI" is the rows' class. The premise holds with either.
- **Setup:**
  - the same-level `.gps` premise after the hop;
  - the self-pick before each `.quest` command;
  - the `q0` 0/3 premise.
- **Play like a player:**
  - the fight, the walk, the click and the walk-in are a player's;
  - the GM acts are all labelled FALLBACK: the hop, god mode, the quest, the reads, the stall `.damage`, the cleanup `.die`;
  - none of them does a judged act. `.damage` only feeds the health toward 15 %; the shock, the floor, the curse and the kill stay the servant's.
- **Windows:**
  - every window stays in its own step (lint `window-step`, `window-clipped`, `window-owner-cut`: 0);
  - the anchors (the swing, the click, the curse hit) occur on both modes once R1/R2 are in.
- **Premises:** each one names a missing precondition and none hides the subject. The freed card's Fight keeps SV1 as the SHEET's premise of the fight. Its servant (7.2 yd) takes One at the GM-off or at the swing.
- **Rerun:**
  - the stone is gone and the servant respawns after 300 s, so the header says to wait 5 minutes;
  - the quest is removed in the Cleanup;
  - the two places are 281 yd apart, so the cards may run in parallel.
- **No task ids:** none in the card code, comments or literals (the `trt:` depends kind and the `log = "trt"` reader are structure).

## 4. Left open for the first runs
1. **The opener:**
   - that the click starts `start 8386 by player`;
   - the real time from the click to `spell 12938 ... hit on 7670`, about 9-10 s expected;
   - if another opener id shows, the premise is the place to widen.
2. **The click spot:** whether the walk to (-11612.2, -3399.0) ends `reached X`.
3. **Early on C++:** whether `attack start by 7670` comes before the curse's hit. If it does, the run read the aura gate; if not, the victim guard. Either way it is green, but only the first case proves the gate.
4. **The fight's length and fb:** the time from the swing to below 15 % (about 80-95 s expected), and whether the stall FALLBACK ran (fb > 0 is worth a note, not a red).
5. **SV3:** the repeated `start 10794` lines on C++ after the shock. Recorded, not judged.
6. **Lab point 8:** `.quest add 2681` with 2801 not done (the `q0` premise reads it).
7. **The rows' 10 % clamp:** whether the min reads exactly `floor(max / 10)` on rows after R2.
8. **Rows Fel Curse target:** the rows cast (`blasted_lands_as_rows.sql:53`, target type 8 with data flags 22) should hit the servant itself, as on C++. A hit on One would read ST1 red.
9. **Event 152:** do not run between 02:00 and 03:00.

## 5. Running split
One file per card, run on a C++ world (i2 / w2) and on a rows world (i3 / w1, after bl-rows): four runs in all. Per world, one after the other, or in parallel on two slots (the places are 281 yd apart):
1. bl-servant-freed (about 4 min);
2. bl-stone-early (about 4-5 min).

A rerun on the same stone waits 5 minutes.

## 6. bl-servant-freed: the Click red on all four worlds (2026-11-10)
First runs w1-20261110-124423, i3-20261110-124425 (rows), w2-20261110-124423, i2-20261110-124425 (C++): Setup, Fight and Cleanup green, the Click FAILED, the same cause on every world. A card defect, not a rows one.

**The cause.**
- The walk ends `reached`, the servant is shocked (`bl shocked=ok hp=432/3966`), then `start 8386 by player` and `cast failed 8386 reason 0x23` about 1 s later. 0x23 is SPELL_FAILED_INTERRUPTED (`SpellDefines.h` enum), not "in combat": 8386 has interruptFlags 0x1F (ABORT_ON_DMG) and no not-in-combat attribute.
- The hit is a Shadowsworn one (w2: `melee by 6006 on player` at 12:46:50.009, the same ms as the fail). No hit by the servant itself: it is stunned by Spirit Shock (aura 12, 30 s, re-cast at once below 15 %), `target 7670 -> none`.
- The stone stands in a Shadowsworn camp (6004 / 6005 / 6006, one spawn row with three ids, faction 90, respawn 300 s, `cre:57`), which the SHEET's 1.2 and the card's `trash_why` missed. On all four worlds the same three spawns join 0.4-1.5 s after `attack start by 7670 on player`: 2666, 3035, 2895 (guid low 0xa6a, 0xbdb, 0xb4f), at 10.3, 5.1 and 6.3 yd from the servant. That is the servant's call for help, radius 10 yd (`Creature.cpp:2307`, CreatureFamilyAssistanceRadius 10). 2893 at 12.9 yd and the wanderers 2752 / 2664 / 2754 never join.
- So no Fel Curse came, and SV6 and Q2 fell with ST1.

**The fix (bl_cards.py).**
- **Sweep and respawn.** The Setup now sweeps after the hop and its place read, before the quest is added (`clear_trash`, x/y/z of stone 42466, r 20, map 0).
  - This kills the three, plus 2893 and 2752. It kills the servant too:
    - the servant stands inside the triangle of the three, so no `.aoedamage` circle takes them and spares it;
    - `.aoedamage` is a bare DealDamage (`Commands.cpp:2975-2979`): DamageTaken is never called, so neither the C++ floor nor the rows' clamp holds.
  - The servant's corpse is then picked and `.respawn` is said. With a dead unit selected, it respawns only that unit (`Commands.cpp:4976-4989`), fresh as at its natural respawn (SV9; the rows' SPAWNED ward is set again).
  - The quest is added after the sweep, so the GM kill counts for nothing.
  - The swept spawns respawn 300 s after the sweep. The click comes about 140 s after it, and at most about 250 s with the fight at its 180 s cap.
- **Why no second sweep before the Click.** Any circle that reaches the click spot reaches the servant (4 yd off), and the sweep would kill the subject.
- **Two Click premises.**
  - The opener started: `start 8386 by player` within 3 s of c.
  - No `by 600x on player` / `by 600x hit on player` within 6 s of c, so a stray attacker (a respawn, a wanderer) makes the step cannot-judge, not red.
- **Header and lead.** The header gets `trash = "clear"`, its own `trash_why` and `setup_reason`, and est 250 s (timeout 480). The lead stays One.
- **bl-stone-early.** Its card.toml is byte-identical. The Shadowsworn round 42467 (3811 at 8 yd) did not touch its green runs, and its `trash_why` text is left as it stands.

**What the rerun must show (bl-servant-freed, all four worlds).**
- **Setup:**
  - the `clear_trash` proof clause green (no `hp-` within 3 s of the third pass);
  - the `.respawn` followed by `bl sv=ok full near`;
  - the W2 class as before.
- **Fight:**
  - `attack start by 7670 on player`, and no `attack start by 600x on player` anywhere in the step;
  - SV2 and SV4 as before.
- **Click:**
  - `start 8386 by player`, with no `cast failed 8386`;
  - `spell 12938 by 7670 hit on 7670` within 14 s of c, then `hp- 7670 0/` within 3 s of it;
  - `bl dead=1` and "Servants of Allistarj Freed: 1/3" (C++). Rows: the same once R1/R2 are applied.
- **If a premise reads cannot-judge:** the wire's `by 600x` line names the stray spawn.

## 7. bl-servant-freed: round 2, the dead read and i3's Fight (2026-11-10)
Second runs w1-20261110-131440, i3-20261110-131442 (rows), w2-20261110-131440, i2-20261110-131444 (C++). Section 6's camp fix holds on all four: the opener 8386 runs through, `spell 12938 by 7670 hit on 7670`, `hp- 7670 0/`, Q2 1/3 (w1, w2, i2). i2 PASSED. Two card defects are left.

**Cause 1: `bl dead=wrong` on w1 and w2 (Click).**
- The client drops a selected unit that dies; a corpse picked by name after the death stays selected.
- w2: `hp- 7670 0/3966` at 13:17:00.745. The `until` saw the dying selection still selected and dead, so it ended at once (mark d 13:17:00). By `dd` (13:17:03.3) the selection was gone. w1 is the same: the death at 13:17:03.744, `dd` 13:17:06.4.
- i2: the death at 13:18:45.832. The selection was already gone at the `until`'s next tick, so its `TargetByName` re-picked the corpse (`by-name ... 0xf130001df6000b97 ... 4.0 yd`, `[dead→gray]`, 13:18:46.047). That pick held to `dd`, which read `bl dead=1`. i2 was green by timing, not by design.
- `TargetByName` reaches the corpse on every world: in the Cleanup, w1 at 13:17:10.874, w2 at 13:17:07.855 and i2 at 13:18:53.322, each `[dead→gray]` at 4.0 yd. i3 never killed the servant.

**Cause 2: i3's Fight and Click NELZE.**
- **The hp 384 is the sweep, and not on i3 alone.** The `.aoedamage` hit reaches the servant's own guard. Section 6 said it does not; it does.
  - Rows: the INVINCIBILITY clamp holds from spawn, so the servant lives at floor(max / 10), `hp- 7670 384/3841 (-3457)`, on both w1 (13:15:04.915) and i3 (13:16:28.529). It casts Spirit Shock at once and is left alive by `.respawn`.
  - The GM-on that ends the sweep makes it evade: `aura- 7670 10794`, then `hp+ ... 3841/3841` (w1 at 13:15:17, i3 at 13:16:41), both before the SV1 read (`bl sv=ok full near`).
  - C++: `DamageTaken` returns while the servant has no victim (`bl:103-104`), so it dies, `hp- 7670 0/3966 (-3966)`. The respawn brings it back (`hp+ 7670 3966/3966`).
  - `.die` is clamped the same way on rows: i3's Cleanup at 13:20:47 left it at 384/3841. So no GM kill can respawn the rows servant.
  - So the servant was full when i3's Fight began. The hp 384 did not make the NELZE.
- **The Fight never started on i3.**
  - The melee hold logged "189.1 s -- 175 faces, 0 walks in". One stood on the stone at 7.2 yd the whole time.
  - The server had answered NOT_IN_RANGE once (`swing refused: range`, 13:16:28.529; `Unit.cpp:482-487` sends it only once, and `Unit.cpp:422-423` covers both reach and line of sight). No `melee by player on 7670` followed, the floor read was `min=3841/3841`, and the servant took One only after the Click's walk brought him to 4 yd (13:20:02). That ended in `bl shocked=high` and `bl dead=0`, and the 180 s cap made the run 4:54.
  - On w1, w2 and i2 the hold logged `7.2 yd, reach 5.0 yd -> walks in 4.5 yd` and fought from 2.7 yd.
  - The hold sizes its walk-in by the servant's `UNIT_FIELD_COMBATREACH`, and 7670 picks one of four displays. 6855 has combat reach 4.05, while 6856-6858 have 1.5 (`creature_display_info_addon`). At scale 1.35 that gives 5.47, a hold reach of 8.3 yd and an edge of 7.3 yd, so the hold never walks from 7.2 yd. Only 6855 gives a reach over 8.2 yd, so i3's servant drew it.

**The fixes (bl_cards.py).**
- **The dead read:** before `dd`, One picks the servant by name (`pick`, which reaches the corpse) and waits 0.5 s; `trtdead` then reads the selection. `bl dead=1` still needs the servant's own corpse: a failed pick reads `wrong`, which stays red. The wire's `hp- 7670 0/` within 3 s of the curse line stays the anchored death clause.
- **The fight's place:**
  - After the GM-off, One walks off the stone to (-11612.2, -3397.7), 2.7 yd from the servant, where the hold's walk-in ended on the three green worlds.
  - `fight()` takes this as an optional `walk_in`.
  - A Fight premise asks for the walk's `reached X` between `wi` and `wie`.
  - The hold then holds on every display: band inside 1.4, edge 4.0 or 7.3.
- **The Setup:** after the `.respawn` barrier, a wait (at most 30 s) until the servant is alive at full health: at once on C++, after the evade on rows. The SV1 premise still reads it. The sweep's comment, action text, `trash_why`, `setup_reason` and header now say what each mode does. SHEET 4.1 says the same.
- **bl-stone-early:** its card.toml is byte-identical (`git diff` empty), and `fight()` without `walk_in` writes what it wrote before.

**What round 3 must show (bl-servant-freed, all four worlds).**
- **Setup:**
  - the full-health `until` ends;
  - `bl sv=ok full near`;
  - rows: `hp- 7670 384/` at the sweep, then `hp+ ... /3841` to full before the read;
  - C++: `hp- 7670 0/`, then the respawn's `hp+`.
- **Fight:**
  - the walk's `reached X -11612.2 Y -3397.7`;
  - `attack start by 7670 on player`;
  - `melee by player on 7670` within seconds of mark a;
  - no "0 walks in" stand at 7.2 yd;
  - SV2 and `bl floor=ok`, as before.
- **Click:**
  - the corpse re-pick (`by-name ... [dead→gray]`) after `q1e`;
  - `bl dead=1` on all four;
  - the curse, `hp- 7670 0/` and Q2 1/3, as in round 2.
- **Not judged:** the Cleanup's `.die` does not kill a rows servant (it is clamped). A rerun's Setup handles it, because the wait brings the servant to full health.

**Review of the round-2 fix (Opus, fresh eyes, 2026-11-10): GO.**
- Cause 1 holds on the wire: the deaths at 13:17:00.745 (w2) and 13:17:03.744 (w1), `bl dead=wrong` at dd. i2 re-picked the corpse 0.2 s after its death. Every by-name pick took the corpse at 4.0 yd over the second servant (`0xf130001df6000e75`, some 138 yd off). The new pick sits outside the dd window, and a failed pick still reads red.
- Cause 2 holds: 384/3841 and the evade to full come before the SV1 read on w1 and i3. On i3 the swing at 13:16:51.992 got no `melee by player on 7670` and the hold walked "0 walks in". The sweep-time `swing refused: range` is on w1 too, so it does not single out i3. By the numbers (7.2 yd against a reach of 8.3, dz 0.95) the refusal is the line-of-sight half of the check, and the generator's comment now says so. The fix holds either way, because One fights from the spot where w1, w2 and i2 landed their swings.
- The walk and the waits are safe: the 2.7 yd spot is inside the hold's band for every display (6855: inside 1.4, edge 7.3). The Fight premise's window is s1+20 against about 8 s, and the full-health wait is 30 s against 13 s on rows. bl-stone-early's card.toml is unchanged.
