# Onyxia's Lair card review (cards/onyxia-cards from 0195e3f80), 2026-11-25

Scope: the 20 cards built by `test-cases/Onyxias-Lair/ol_cards.py`:
- Onyxia: ol-wake, ol-warders, ol-p1, ol-takeoff, ol-flight, ol-whelps, ol-landing, ol-p3, ol-hatchers, ol-cindarion, ol-pullback, ol-leash,
  ol-wipe, ol-death;
- Axelus: ol-axelus, ol-axelus-banner, ol-axelus-chains, ol-axelus-stomp;
- _dungeon: ol-eggs, ol-trash.

The six older cards of the folder (a33, a33c, a33i3, a47, a47c, ar11) are not part of this review.

The cards were checked against:
- SHEET.md (all sections: the mechanic rows W, OW, F, T, V, H, L, P, C, B, G, X, Y; the parity list D1-D28; the rows items R1-R11; the plan 5 and 5.1);
- the module's C++ by `git show fork/1181dev:modules/mod-onyxias-lair/src/`: `boss_onyxia.cpp` (Onyxia and Cindarion), `boss_axelus.cpp` and `instance_onyxia_lair.cpp`;
- the core's code:
  - `MapManager::CanPlayerEnter` (a raid map takes a non-GM only in a raid group);
  - `HandleGroupgoCommand` and `HandleGoHelper`: no combat gate, and a near teleport;
  - `Unit::Attack` (no SMSG_ATTACKSTART when `meleeAttack` is false);
  - `CreatureAI::SetMeleeAttack`;
  - `Player::SetGameMaster` (it refreshes UNIT_FIELD_FLAGS for every visible unit);
  - `Object::BuildValuesUpdate` (a GM never sees NOT_SELECTABLE);
- the fork's SQL:
  - the u11 spawns (`20261108142635_world.sql`): Axelus and his spawn area, Cindarion, the west pack and the tunnel Inciters;
  - the creature_spells of the Hatcher (50144), the Axelus Warder (40068) and the Onyxian Warder (121290);
  - the templates of Cindarion (501854 hp) and Axelus (822001 hp);
  - the egg 317900 at (-100.6, -252.9);
  - her spawn 47572 at (0.70, -211.97, -86.08);
- trt's `testrun/wire.rs` (the `target`, `attack`, `seen` and `spell` lines; One is `player`), `judge.rs` (`owner_span`, `anchored`, `MARK_LEAD_MS`) and the teleport words of `timeline.rs`;
- benilla's `script_calls.rs` at 36bf6d4f5: TargetByName refuses a NOT_SELECTABLE unit;
- the Westfall review's form and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `ol_cards.py --map`, then `ol_cards.py --check`: up to date, 20 cards. MAP.tsv is unchanged. `ol_floor.tsv` gains the two rows of the pull-back's teleport point (vmapfloor: floor -66.226 at -160 -215). The generator, the cards and this file have 0 CR.
- `lint-cards test-cases/Onyxias-Lair`: 26 cards, 20 clean. All the 49 errors and 4 warnings are in the six old cards, as at 0195e3f80.
- `play <id> --dry` (dist `trt-0.2.1-de6476879-b36bf6d4f5`): all 20 resolve ("the card resolves and is self-contained").

| card | as built | after the fixes |
|---|---|---|
| ol-wake | **NO-GO** (F1: she wakes before the mark) | **GO** |
| ol-warders | GO, minor F12 | **GO** |
| ol-p1 | GO | **GO** |
| ol-takeoff | GO | **GO** (T1's "none before" now read, F13) |
| ol-flight | GO, minor F10 | **GO** |
| ol-whelps | GO | **GO** |
| ol-landing | GO, minor F11 | **GO** (L1's "none before" now read, F13) |
| ol-p3 | **NO-GO** on C++ (F8: the second Roar may fall after r1) | **GO** |
| ol-hatchers | NO-GO on C++ (F9: the window ends before Rain of Fire) | **GO**; rows `expect_fail` (R2) |
| ol-cindarion | **NO-GO** on C++ (F6: no ATTACKSTART comes) | **GO**; rows `expect_fail` (R1) |
| ol-pullback | **NO-GO** (F2: `.gm on` ends her fight; no walk gets past 105 yd) | **GO** for the first runs |
| ol-leash | GO | **GO** |
| ol-wipe | **NO-GO** (F7: the reads open after the re-entry's sights) | **GO** |
| ol-death | GO | **GO** |
| ol-axelus | GO | **GO**; rows `expect_fail` (R6) |
| ol-axelus-banner | **NO-GO** on C++ (F5: p4 lands about 6 s after the Banner) | **GO** |
| ol-axelus-chains | **NO-GO** (F3: the bots cannot enter a raid map outside a raid) | **GO** for the first runs |
| ol-axelus-stomp | **NO-GO** (F3, F4) | **GO** for the first runs; section 4 |
| ol-eggs | GO | **GO**; rows `expect_fail` (R7) |
| ol-trash | GO | **GO** |

**Verdict: NO-GO as built, GO after the fixes.** The fixes are F1-F13. Section 4 lists what only the first runs can settle.

---

## 1. Findings and fixes

### F1 (blocker, ol-wake). The start point was inside her look
- Her look is `IsWithinDistInMap(player, 58)`. The core adds both bounding radii to that: hers is 15 on the ground, One's about 0.4. So she sees a player at about 73.4 yd centre to centre.
- The builder's 63 yd spot is inside that, and so is the sheet's 70 yd. At `.gm off` she attacks at once, before the mark w. The forbid before w fails, and the w..w+3 expect misses, on both modes.
- **Fix:**
  - The start is now (-80, -215), 80.8 yd (3D) from her spawn and 28 yd from the west pack.
  - One crosses her look about 7 yd into the walk, about a second in. Her look runs once a second, plus the 1.5 s edge, so OW1 and OW3 read w..w+4.5.
  - The quotes and the header give the real distance.

### F2 (blocker, ol-pullback). `.gm on` ended her fight, and the walk could not reach B3
- `Player::SetGameMaster(true)` stops combat. With her only target gone she evades, and both pull-back steps were read on an evading boss.
- On the ground the rule is `GetDistance2d > 90` with both radii, about 105.4 yd. She runs at 9 yd/s against One's 7, so no walk leaves her that far behind.
- **Fix:**
  - One stays a player in both steps. A FALLBACK `.go xyz -160 -215 -65.98 249` puts him on the west tunnel's floor (a vmapfloor row, so the hop rule accepts it). That is 140 yd and more from her fight on the ground, and west of x -105 in the air. `.go` has no combat gate and is a near teleport.
  - One then reads `.gps` on himself once a second, up to 16 s, until the parse shows x > -20.
  - The checks are:
    - a premise "X: -160";
    - the pull-back "X: -12.8";
    - on the ground, a forbid of her heal while he is away.
  - The air step waits through a flight leg: she checks only while she is not moving.

### F3 (major, ol-axelus-chains and ol-axelus-stomp). The companions could not enter the raid map
- `MapManager::CanPlayerEnter` refuses a non-GM on a raid map unless he is in a raid group. One gets in as a GM; the bots are not GMs, so `.groupgo` would have teleported none of them.
- **Fix:**
  - The Setup now says `ConvertToRaid()` before `.groupgo Two`. This is the BWL cards' idiom (b292c4).
  - A Lua count of the raid members within 11 yd is a premise: "party near 2" for chains, "party near 3" for stomp.
- **Accepted:** no `.instance listbinds` read. See section 4.

### F4 (major, ol-axelus-stomp). The stack did not last to his first check
- Quaking Stomp is checked every 6 s from x. It needs four players in his melee reach, pairwise within 1 yd in 2D.
- The bots' own fight spreads them within a second or two. The single `.groupgo` in the Setup and One's walk back (`ax_leg`) left no stack at x+6.
- **Fix:**
  - The legs are gone.
  - `.groupgo Two` is said again at x+5.2, x+11.2, x+17.2 and x+23.2. Each time it puts every companion on One's close point, within 1 yd of One and of each other.
  - One stands still with the melee hold on him. A `.groupgo` pauses the hold for its 2 s teleport window, which is harmless here.
- **Left open:** whether a bot keeps still for the 0.8 s to the check (section 4).

### F5 (major, ol-axelus-banner). The mark p4 came after the Banner
- `DamageTaken` nulls the hit that would leave him at 5 % or less, casts the Banner and sets his health to full (`ba:377-396`).
- The builder's `until trtpct2 < 6` therefore read false after the first hit. The second hit (the Banner already used) took him to 4 %, and p4 was set at the third look, about 6 s after the Banner. Even with the mark's 2 s lead, the window p4..be missed the cast, the heal, the yell and the Warder.
- **Fix:**
  - mark p4, then one plain GM hit of 789000, then 8 s.
  - The Banner's read also takes its go line (`spell 47408 by 49018`), because the cast is triggered.
  - The Kill step is unchanged: the 900000 hit is over his whole health.

### F6 (major, ol-cindarion; also the SHEET's OW4 read). He sends no ATTACKSTART when he joins
- Airborne, his `AttackStart` calls `Attack(target, false)` (`bo:932-947`). `Unit::Attack` sends SMSG_ATTACKSTART only for a melee attack, so `attack start by 50143` never comes.
- C2's expect and C3's anchor were therefore unjudgeable on C++.
- **Fix:**
  - Both now read his target line, `target 50143 -> player`, set by `SetTargetGuid` in the same call.
  - C3 is anchored there: 14..19.5 s, for a timer of 15-18 s.
- The SHEET's OW4 row still names `attack start by 50143`. Its next edit should take the target line too.

### F7 (major, ol-wipe). The reads opened after the re-entry's first sights
- On a hop back into the lair the client sees every unit afresh, and the `seen` lines come during the hop's 6 s wait, before the mark re.
- So the whelp and Hatcher forbids (re..ree) were vacuous. C10's `seen 50143` (s3..s3+10, a later step) could never come: Cindarion stays in view.
- **Fix:**
  - The three reads now open at e. That mark is set in Dustwallow, before the hop.
  - C10 stays alone in its step for the rows' `expect_fail`, but reads the Wipe step's e..ree. The judge's `owner_span` allows a later step to read an earlier step's marks.
  - A forbid of `seen 50143 hp 0/` keeps a corpse from passing as a respawn.
  - The melee hold is now released before the `.gm on`.

### F8 (major, ol-p3). The second Roar could fall after r1
- The landing sets the Roar timer (15-30 s) at l. Phase three's update, and so the countdown, only begins when the transition ends at l+3.
- The second Roar can therefore come at l+63, and with the 1.5 s edge at l+64.5, which is after r1 = l+64.
- **Fix:** r1 is now l+66, the Thrash window is l+68..l+90, and the pace windows are l+92..l+113.

### F9 (minor, ol-hatchers). Rain of Fire could fall after le
- The Hatchers are summoned at l+3 (the transition's third tick). Their first Rain of Fire is 3-5 s later (`u11:267`), after a run of up to 2 s into range from 41-44 yd, plus the 1.5 s edge.
- The window l..l+8 was too short. **Fix:** the window is now l..l+12.

### F10 (minor, ol-flight V2). Heated Ground is cast triggered
- **Fix:** the clause also takes `spell 22191 by 10184` and `spell 22197 by 10184`.
- **Accepted:** the 8 s window. It is the 5 s of `bo:543-554`, plus the 1.5 s edge, plus the chat anchor's offset against the wire clock.

### F11 (minor, ol-landing, ol-p3, ol-hatchers, ol-wipe, ol-cindarion). No melee hold in the ground fights after a landing
- `p3_step` and ol-landing's own step now put the melee hold on after her emote 293. Phase three's steps, up to 113 s, are now a held fight.
- ol-cindarion's Landed step picks Cindarion and holds melee on him for its 24 s.

### F12 (minor, ol-warders). The alive read could pass on a namesake
- `trtpick` falls back to `TargetNearestEnemy` when it picks a corpse. If a Warder had not respawned, another living Warder could have read "alive".
- **Fix:**
  - One `TargetByName('Onyxian Warder', true)`, with no fallback.
  - Then the read returns `w<guid>=none`, `=dead`, `=far` (more than 11 yd away; the hop stands on the spawn) or `=alive`.

### F13 (minor, ol-takeoff and ol-landing). T1's and L1's "none before" can be read
- The pull step's chat log has her wake yell. Each card's pull step now ends at a mark pz and forbids, within pw..pz:
  - the phase-2 yell in ol-takeoff (T1);
  - the phase-3 yell in ol-landing (L1).
- The pushes themselves still cannot carry the forbid: the yell comes with the crossing hit, up to a second before the until's mark reads it.

### Header text (all 20 cards)
- The world text's mark w is now "the start of One's walk into her look".
- A parallel line is added: every card enters a lair of its own, so none needs a world alone.

---

## 2. The builder's points

**Items marked NOT built:**
- **V3 "none while she moves":** accepted. The wire's move line has no paired stop that a window can anchor on per leg, because `anchor_on` takes only the first line.
- **T1 / L1 "none before":** built in the pull step (F13). **L3's "none before"** was already read on the wire (emote 293).
- **D28's ATTACKSTOP at t-1:** accepted as p2..p2+20. `SetMeleeAttack(false)` and emote 254 go in the same `MovementInform(DEPART_FLIGHT)` (`bo:792-800`), so no negative offset is needed.
- **X9 "between":** accepted as not read.
  - `.go xyz` moves only One. `.groupgo` stacks the whole party on one point, and a per-character GM teleport places one bot.
  - But a bot's own fight moves it at once, and the pair is his random pick among the non-victims. No card holds two chosen players on his two sides through a chain's ticks.
- **X10 "none while spread":** accepted. No card holds the bots apart either.
- **H1 spawn spots:** accepted. The `seen` line carries `at x y`, but a substring cannot tie the place to the 16 units.
- **D18:** accepted. SHEET 8.2 sends it to the owner with R6.
- **OW2:** accepted. One is a Warrior, and the party has no stealth class (the SHEET row says none).
- **B7:** accepted. It needs a restart under the lab lease (the SHEET row says none).

**The builder's deviations:**
- **ol-wake at 63 yd, not 70:** rejected, because both are inside her look. Fixed to 81 yd (F1).
- **ol-pullback walks instead of `.go xyz` ("no floor"):** rejected. vmapfloor gives the floor, and the walk could not do it (F2).
- **ol-leash walks:** accepted. Her chase to x -95 is the subject; the eight legs restart after a knock.
- **B1 "within 40 s of walk start":** accepted. The wire has no position of One's to anchor on (a47's clause).
- **V2 within 8 s, not 6:** accepted (F10).
- **ol-p3's separate Thrash and pace steps, and 3 pace windows instead of 9:** accepted.
  - A window cannot cross a step, and the rows' `expect_fail` is per step.
  - The pace is the same, read later. The windows moved 2 s with F8.
- **Rows-gap checks in their own steps:** accepted. This is the card rule for `expect_fail` (README).
- **A `setup_reason` on every card:** accepted. Every Setup is the FALLBACK fresh-lair entry, and the line says so.

---

## 3. Checked and sound

**Fresh lair:**
- `.instance unbind 249` is said from Dustwallow and drops One's own binds.
- `.go creature 47572` as a GM then enters a new instance: the GM bypasses the raid check, and a new instance has no saved respawns. a47 used the same entry.
- The two group cards depend on the bind question in section 4.

**Timers, from `bo:186-210`, `bo:452-520` and `bo:524-668`, and the windows built on them:**
- P1: Cleave 2-5 s, then 2-5; Tail Sweep 5 s, then 3.5; Flame Breath and Wing Buffet 10-20 s; Knock Away 15-25 s; Thrash 10-15 s (5-7 in P3).
- P2: whelps 5 s after the hover, two a second up to 16. The second wave of 5-7, summoned by pairs, gives 6 or 8 whelps 30 s after the first.
- Landing: emote 293 and the Roar at l; the walk-in at l+1; the Hatchers, the melee and the P1 timers at l+3.
- Axelus: Shout 12-14 s, Glaive 21-23 s, a Warder at 15 s and then every 45 s, Chains every 15 s, Stomp checked every 6 s.
- The Warder (121290): Fire Nova at 1 s, then every 12 s.
- The Axelus Warder (40068): Cleave 19983 at 8-11 s.

**Ids:**
- the spells 18435, 19983, 15847, 18500, 19633, 21919, 17131, 18431, 18392, 22191, 22197, 47403, 47404, 47406, 47408, 36883, 33437, 33438, 33439, 33446 and 19717;
- the entries 10184, 11262, 50143, 50144, 49018, 40068 and 12129;
- the texts -1249000 to -1249003, 4901801 to 4901806 and 5014301 to 5014304.

**Cindarion's C1 and C5:**
- A GM is sent his flags without NOT_SELECTABLE. At `.gm off`, `SetGameMaster` sends UNIT_FIELD_FLAGS to every visible unit again, so after `.gm off` the client has his real flags.
- benilla's TargetByName refuses NOT_SELECTABLE at the pinned 36bf6d4f5. So `cind=nil` at rest and `cind=Cindarion` landed are real reads.

**The rules:**
- **Marks:** each is set before its use (lint 0); the until marks carry the 2 s lead the windows allow for.
- **No eyes clauses.**
- **No `.aoedamage`:**
  - the Warders and Cindarion are killed one by one by `.die` on a pick, read back by `hp- <entry> 0/`;
  - the damage is `.damage` in the spell form, one target at a time.
- **Lead faction:** One, for neutral content (SHEET 4.1), on every card.
- **One card for both modes:**
  - The W2 `.npc aiinfo` read sits in every Setup but ol-eggs, whose read is at the egg's whelp.
  - `expect_fail` is only on i3 / w1, and only on steps whose rows are known missing: R1 Cindarion, R2 the Hatchers, R3 Thrash, R4 the P3 whelp pace, R5 the Warder 2593522, R6 Axelus, R7 the egg whelp.
- **Parallel:** every card makes a lair of its own, so there is no shared state, no "alone" and no "not with".

---

## 4. Left open for the first runs

- **ol-axelus-stomp:** does a bot stay on One's close point for the 0.8 s from `.groupgo` to the cluster check? If the C++ run has no stomp in x..x+30, suspect the setup before the core. Read the bots' `move` lines around x+6.
- **ol-axelus-chains and ol-axelus-stomp: the group bind.**
  - `.instance unbind 249` drops only One's binds, and the Parta group is bound at One's entry.
  - If a Parta group ever outlives a run, the next entry is the old lair. That is BWL b292c5's finding.
  - Then add `.instance listbinds` and make the fresh lair a premise, as b292c4 does.
- **ol-pullback:**
  - The tunnel Inciters stand 34 yd from the teleport point. If they pull One, the noise is harmless (god).
  - In the air, a flight leg delays her check. 16 s of `.gps` polling is the bound.
- **ol-wake:** the west pack (x -108) is 28 yd from the start point. A pull from it would show as an `attack start by 49016` before w, not as hers.
- **ol-cindarion:** C2 assumes his target line at first sight is `none` (at rest he has no target).
- **ol-p3:** P2's eruption read (`start 17731` within 3 s of a Roar) is unproven, as its quote says.
- **ol-eggs:** the trap's 13 s.

---

## 5. Running split

**C++ (i2, or i1 / w2):** all 20 cards, each green on its judged steps.

**Rows (i3, or w1):**
- These steps are expected red until their R item is applied:
  - ol-cindarion: every step after the Setup (R1);
  - ol-hatchers (R2);
  - ol-axelus, ol-axelus-banner, ol-axelus-chains and ol-axelus-stomp: their fight steps (R6);
  - ol-eggs: both steps (R7);
  - ol-p1's Thrash and ol-p3's Thrash and Pace (R3, R4);
  - ol-warders' Warder 2593522 (R5);
  - ol-wipe's Cindarion back and ol-death's Her death (R1).
- ol-eggs cannot name the mode on a rows world. Its W2 read is at a whelp the rows do not make, so its rows run shows only the R7 gap.

**Bots:**
- ol-axelus-chains needs Two and Three.
- ol-axelus-stomp needs Two, Three and Mago.
- Every other card is One alone.

---

## 6. ol-blade (card 21), 2026-11-25

Scope: `card_blade()` at 736b95740 (F7, SHEET 1.5 and the plan row in 5), against ol-p1 and ol-death. Checked against:
- the base dump: `spell_template` 18435, 22904, 22905, 22906, 6477; `gameobject_template` 179561, 179562; `item_template` 18488, 18489, 18492; `gameobject_loot_template` 16592; `spell_script_target` 22904, 22906;
- the client DBCs: `Lock.dbc` 93, `SpellRange.dbc` 7, 12, 36, `SpellCastTimes.dbc` 4, 6, 14, `SpellRadius.dbc` 15;
- the core: `CheckItems` (the focus check, also for a triggered cast), `GameObjectFocusCheck`, `CheckScriptTargeting`, `EffectSummonObjectWild`, `EffectDespawnObject`, the TARGET_LOCATION_UNIT_MINION_POSITION placement, `NearestCreatureEntryFitConditionInObjectRangeCheck`;
- benilla 36bf6d4f5: the follow start gate (`target/by_name.rs`), the lock chain (`target/lock.rs`), `CheckInteractDistance`'s distance, the host face;
- the module's ground radius (`bo:198-199`) and the rows' (20261124230000, actions 129 / 130 of 1018402, 1018405, 1018435, 1018502);
- the real run w2-20261125-061711 ol-p1 (wire, trt.log).

### F14 (major, Plunge). FollowUnit cannot walk One to her corpse
- benilla's follow start gate refuses every non-player (`ERR_INVALID_FOLLOW_TARGET`). The `until` therefore never moved One. It passed only if One already stood within 11.1 yd (3D, centre to centre) of her centre.
- At the kill she stands at her reach from One (the ol-p1 run: 14.5-14.6 yd), and the Chest step then walks One back to the anchor. So the corpse is usually 10-35 yd away, the `corpse=yes` premise fails, and the plunge is "cannot judge" on both modes.
- **Fix (e66360b0b):**
  - One picks the corpse by name, then turns to it and walks: `face`, then `walk` of 24, 12, 6 and 3 yd. Each leg is half the last, so from up to 48 yd he ends within 3 yd of its centre. A walk passes through a unit, and a block is a warning.
  - The premise and the clauses are unchanged.
  - The Restore's comment no longer names a follow.
- Minor quote fix: 22905 places the sword 3 yd to the caster's front left (target 32, radius index 15), not "at One's feet".

### Checked and sound
- **The chain is spell data only, on both modes:**
  - 18435 effect 2 = 64 -> 22904, with no implicit target: she is the target (the run's `spell 18435 by 10184 hit on 10184`).
  - 22904 needs focus 1223. The focus check runs in `CheckItems` for every non-passive cast, triggered ones included.
  - Effect 1 (76, target 46) takes the sword's position from `spell_script_target` 22904 -> 179561, so the chest stands where the sword lay.
  - Effect 2 (130, target 40) removes the sword: `go-`.
  - With no sword in reach, the triggered cast fails silently (DONT_REPORT). ol-p1 is green under `forbid_err` with a 22904 at every breath.
  - So `mx = 1` on 22904 and `go+ 179562` holds: the second breath finds no focus.
- **The focus reach:**
  - The reach is `IsWithinDistInMap(her, 10)` with both radii, about 25.8 yd 3D: 10, plus her 15, plus the sword's 0.78 (size 2).
  - Both modes give her radius 15 from the aggro: the module at Reset, the rows at 1018402.
  - One holds her at about 15 yd. The sword lies about 3.4 yd from the anchor, and every leg walks One back to it. So she stands about 19.4 yd from the sword or less while One is at the anchor.
- **70 s is enough:** her breaths come at a+10..20 and then every 16-18 s (the run: 06:18:16.0, 06:18:34.7). That is three or more breaths, and most fall while One is on the anchor.
- **The chest:**
  - Its lock 93 is one skill slot: LockType 12, skill 0, Action 0.
  - A wild-summoned GO has GAMEOBJECT_LEVEL 0, so benilla's requirement (level x 5) is 0. 6477 "Opening" (OPEN_LOCK 12, known by every character) opens it, and the core's `SkillByLockType(12)` has no skill.
  - 6477's range is 5 yd. The chest is at most 3.4 + 1 yd from One after his walk to the anchor.
  - Its cast takes 5 s and is interrupted by moving. One stands still, and the `until` allows 15.5 s.
  - The chest lasts 300 s (duration index 5), well past the card. Its loot (16592) is 18488 at a plain 100 %, not a quest-only drop, so autoloot plus LootSlot takes it (the Ashenvale idiom).
- **The plunge:**
  - 22906 is target 38 -> a dead 10184. The check is `IsWithinCombatDistInMap`: 10 yd plus both combat reaches, about 27 yd.
  - Its cast takes 3 s, with no cursor (targets 0). The 11 yd premise is stricter than the server, as a player stands.
- **GM and god:**
  - One is still a GM for the Place step, so she does not look at him before the sword lies there.
  - `.gm off` comes in `wake_acts`. `.god` stays on throughout, and the breath's trigger is on herself.
  - The kill and the reads are player-safe GM lines, as in ol-death.
- **Bags:**
  - All three blades are BoP or quest-bound, with charges -1, so each is spent on use.
  - The Setup and the Restore remove leftovers by `.additem <id> -1`, on a self target, only when the count is above 0.
  - The `item:<id>:` match of the link is exact.
  - The premise strings match `bag_read`'s output.
- **Windows:** every step opens at sN and has a mark-bounded window. The chat forbid of the phase-2 yell has her wake yell inside pw..be. Lint: 21 cards, 21 clean. `play --dry`: it resolves. `--check`: up to date, 21 cards. 0 CR.

### Left open for the first runs
- **A breath while One is thrown:** a breath that ends while a knock has One 20 yd off the anchor may miss the sword (about 25.8 yd). With three or more breaths in 70 s one should land at the anchor. If a run shows breaths but no 22904, read her position at each `start 18435` before suspecting either mode.
- **The click stops the run** if the chest never came (then step 2 is already red) or if 4.4 yd is out of benilla's reach. The second needs only a walk to the chest's `go+` spot. In both cases the Restore does not run, and the next Setup cleans the bags.
- **The first walk leg overshoots** up to 24 yd past a near corpse. The room is open around the anchor; a wall block is only a warning.

**Verdict: NO-GO as built (F14 leaves the plunge unjudgeable on most runs), GO after e66360b0b.**
