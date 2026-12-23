# Emerald Sanctum card review (cards/emerald-cards from f80cc9497), 2026-11-25

Scope: the 21 cards built by `test-cases/Emerald-Sanctum/es_cards.py`:
- Erennius: es-erennius, es-erennius-curse, es-erennius-kill, es-erennius-first, es-loot-erennius;
- Solnius: es-gossip, es-solnius-p1, es-solnius-hard, es-hard-end, es-dragon, es-sleep, es-sleep-far, es-portals-close, es-late,
  es-solnius-evade, es-dispel, es-loot-solnius;
- _trash: es-trash-dragonkin, es-trash-scalebane, es-trash-wyrm, es-trash-wyrmkin.

The seven older cards of the folder (es1, es1c, a40, a40c, ar06, a05, a05i3) are not part of this review.

The cards were checked against:
- SHEET.md (all sections: the mechanic rows W, E, S, H, T, P, B, X, Y, I, L; the parity list D1-D25; the rows items R1-R11; the module
  defects 1-5; the plan 5 and 5.1);
- the fixed module, by `git show` in `wt-core-es` (fix/emerald-core, 4b4be98d0, c265d1435, 8b9a602b8): `sanctum_creatures.cpp`
  (Erennius, Solnius, the Dreamers and the portals), `boss_solnius.cpp`, the instance script and the dispel AuraScript (`sp:9-44`);
- the rows package `sql/d6/emerald_sanctum_as_rows.sql` (the Wall and Binding timers and their condition 129001, `ra:56-57`; the hard
  mode's pull of Erennius at Solnius's, `bs:171-180`, `rs:83-93`);
- the spell data: SpellCastTimes (46080 Wail 6 s, 46082 Binding 2 s, 56507 Corrosive Bolt about 1 s at level 63, 56500 Dreamstate
  0.5 s; the rest instant) and broadcast_text 30169, 30172, 30173;
- the core's command strings (`mangos_string` 539 "DisplayID: %u (Native: %u)", "Faction Template", `Commands.cpp:17946`
  "Instance data %u = %u");
- trt's `wire.rs` line forms (`start`, `spell`, `move ... run|walk|?run|?walk to` and `move ... stop at`, `go+`, `seen`), `judge.rs`
  (`owner_span`, the per-step `expect_fail`, the melee hold to the step's end) and `card.rs` (`depends = "rows:<name>"`);
- the Onyxia review's form and `test-cases/README.md`.

There was no DB access, no lab run and no sub-agent. The fixes are in the generator only, and the cards were regenerated from it.

Tool checks, after the fixes:
- `es_cards.py`, `es_cards.py --map`, then `es_cards.py --check`: up to date, 21 cards. MAP.tsv is unchanged. The generator, the cards
  and this file have 0 CR.
- `lint-cards test-cases/Emerald-Sanctum`: 28 cards, 21 clean. All the 16 errors and 8 warnings are in the seven old cards; the es-
  cards have 0 findings.
- `play --dry` (dist `trt-0.2.1-f953360ef-b36bf6d4f5`): all 21 es- cards resolve, exit 0.

| card | as built | after the fixes |
|---|---|---|
| es-erennius | GO | **GO** |
| es-erennius-curse | **NO-GO** (F4: E9 on the `spell` form; F2: an unheld swing in Curse and Death) | **GO**; rows `expect_fail` (R1) |
| es-erennius-kill | GO | **GO** |
| es-erennius-first | **NO-GO** (F1: the join waited for a sight; F2: no hold through the 35 s Wall wait) | **GO**; rows `expect_fail` (R1) |
| es-loot-erennius | GO, minor F7 | **GO** |
| es-gossip | **NO-GO** (F1: no pull after the gossip) | **GO** |
| es-solnius-p1 | **NO-GO** (F1) | **GO** |
| es-solnius-hard | **NO-GO** (F1; F3: H2 under the rows `expect_fail`, the Binding window missed the Wall collision) | **GO** |
| es-hard-end | **NO-GO** (F1; F6: the attack read in the TargetByName chunk; F2) | **GO**; C++ `expect_fail` (defect 1) |
| es-dragon | **NO-GO** (F1) | **GO** |
| es-sleep | **NO-GO** (F1) | **GO**; rows `expect_fail` (R11, R5) |
| es-sleep-far | **NO-GO** (F1; F11: `.gps` read One's place) | **GO** |
| es-portals-close | **NO-GO** (F1; F2) | **GO** |
| es-late | **NO-GO** (F1; F2) | **GO**; rows `expect_fail` (R7) |
| es-solnius-evade | **NO-GO** (F1; F5: B2 passed on a stop line, the hold undid the walk) | **GO**; C++ `expect_fail` (defect 5) |
| es-dispel | **NO-GO** (F1; F8: a GM cast by the wrong seat, counterparts not tied to their auras) | **GO** for the first runs |
| es-loot-solnius | **NO-GO** (F1), minor F7 | **GO** |
| es-trash-dragonkin | NO-GO (F10: Y2 `mx = 1` with four casters) | **GO** |
| es-trash-scalebane | NO-GO (F9: 7-9 Cleaves in 35 s cannot happen) | **GO** |
| es-trash-wyrm | GO, minor F7 | **GO** |
| es-trash-wyrmkin | NO-GO (F10: Y7 `mx = 1` with two casters) | **GO** |

**Verdict: NO-GO as built, GO after the fixes.** The fixes are F1-F11. Section 4 lists what only the first runs can settle.

---

## 1. Findings and fixes

### F1 (blocker, every card that pulls Solnius by the gossip, and es-erennius-first's Join). Nothing pulled him
- The gossip (`GossipSelect`) yells 30169, removes UNIT_FLAG_NON_ATTACKABLE_2 and sets faction 14. It does not notify his AI, and a
  faction change does not run the sight check on a player already in view. The builder's wait for his attack start after the gossip
  would therefore time out on both modes.
- **Fix:**
  - `gossip_acts` now ends with `swing_pull`: the player picks him, faces him, turns melee on and waits up to 30 s for his attack
    start. The mark is that line, and the stamp follows it.
  - es-erennius-first's Join uses the same pull on Solnius.

### F2 (major, es-erennius-curse, es-erennius-first, es-solnius-hard, es-hard-end, es-late, es-portals-close, es-dispel). A melee hold never crosses a step
- `{ melee = true }` holds only to its step's end; the swing stays on, unheld, into the next step. Later fight steps read swing
  refusals on a player who no longer faces his target, and the long waits (the 35 s Wall, the 77 s hard mode) had no hold at all.
- **Fix:**
  - `finish()` appends `stop_melee()` to every step whose last melee action is on. The strip of a melee-off in a step with no
    melee-on stays.
  - `rehold(name)`: a fight step that follows a held one picks its boss and holds melee again (Curse, Wall, Curses, Late Rot).
  - es-hard-end's Kill and the Join step lost their leading `stop_melee` (nothing was held there any more).

### F3 (major, es-solnius-hard). H2 sat under the rows `expect_fail`, and the Binding window was short
- In the hard mode the rows pull Erennius at Solnius's pull (`bs:171-180`, `rs:83-93`), so the Wall and Binding timers start at the
  same moment as the C++'s. D1 shows only in es-erennius-first; this card has nothing to expect red on rows.
- At about 70 s the Binding's timer comes due on the same tick as the second Wall, or one tick before. The Wall is checked first and
  casts for 6 s, and `DoCastSpellIfCan` fails while he casts, so the Binding can start as late as about 76 s.
- **Fix:** one step "Hard mode", no `expect_fail`: H1 his attack start; no Wail before 33 s; the first Wail 34..36.5 (max 1); the
  Binding 69..77.5 (exactly 1), with the collision in its quote; H2 the Wall count, exactly 4 over 0..77.5.

### F4 (major, es-erennius-curse). E9 read the wrong line
- The plan 5.1 reads the Curse's cast start. The builder's `spell 56505 by 60747` is the SpellGo line, which a miss or an immune
  target changes. **Fix:** `start 56505 by 60747 ` (all three clauses).

### F5 (major, es-solnius-evade). B2 passed on a stop, and the hold undid the walk
- `move 60748 ` also matches `move 60748 stop at`, which every evade sends. And the melee hold of the pull ran on into One's walk
  away, which faces him back.
- **Fix:** the hold is released after 3 s (`hold_until`), then `stop_melee`, then the walk. B2 is "a move of his" with any of
  `move 60748 run to `, `?run to `, `walk to `, `?walk to `.

### F6 (major, es-hard-end). The attack read came in the TargetByName chunk
- A selection made by `TargetByName` is seen by `UnitCanAttack` only a frame later; the read returned the old target.
- **Fix:** `tl.do(7)` picks Erennius; `tl.do(8)` reads `ere name=<UnitName> attack=<UnitCanAttack>` and expects
  `ere name=Erennius attack=nil`, so a wrong selection fails by its name.

### F7 (minor, es-loot-erennius, es-loot-solnius, the trash cards, es-dispel). Wrong quote keys
- Loot is SHEET 1.13 (L1, L2, L3, L5), not "SHEET 7"; the trash rows are SHEET 1.11 (Y), not 1.13; the dispel rows are X1-X4, not
  "D1/D2" (D is the parity list). **Fix:** the quotes, the titles ("(L1)", "(L2, L3)") and WORLD_TXT ("L = SHEET 1.13").

### F8 (major, es-dispel). The dispeller, the read and two clauses
- The builder's `.cast 4987 triggered` by a GM cast on One, with Two as an idle companion: no seat plays the dispel, the plan 5 asks
  for Pali's Cleanse. SHEET 4's "One and Pali grouped" cannot be played: trt plays one seat, and the grouped login of guids 1 and 4
  is One and the bot Two.
- Cleanse takes one disease, one poison and one magic effect, each at random among the target's of that kind; two GM casts could
  leave a counterpart unread.
- 56513 was quoted as Bane's counterpart; it is Mind Decay's (Bane leaves 56511, X5).
- The 56517 forbid on the aura alone was vacuous: 56517 has no aura.
- **Fix:**
  - Pali leads the card (`lead`, `lead_why`: the Card class and the render gain them; the party line is `["Pali"]`). The Setup reads
    his spellbook, gives Cleanse by `.learn 4987` (FALLBACK kit) and proves it; the Restore unlearns it only if the kit gave it, and
    proves the spellbook as before.
  - Rot: the Rot's line, then Pali's played `CastSpellByName('Cleanse')` on himself; premises for the Rot on him, still on him, and
    his Cleanse's line; X1 the Rot gone and 56509 within 1.5 s of `aura- player 56508`.
  - Curses: three played Cleanses; X2 56513 anchored on `aura- player 56512`, X3 56515 on `aura- player 56514`, each within 1.5 s;
    X4 with its premises (56516 shown and still on him at the first Cleanse), 56516 gone, and both an aura and a `spell 56517 `
    forbid.

### F9 (major, es-trash-scalebane). The Cleave count could not be met
- 7-9 Cleaves over 0..35 s is about two more than the timers give (about 5). **Fix:** the timeline ends at 50 s and the count reads
  0..50, 7-9.

### F10 (major, es-trash-dragonkin, es-trash-wyrmkin). A maximum of one with several casters
- Four Dreamers cast Y2 (56500) and two Wyrmkins Y7 (56503); a second application is legal. **Fix:** the maximum is dropped; the
  first application is read in its window.

### F11 (major, es-sleep-far). `.gps` read One's place, not his
- `.gps` answers for the selected unit. The builder's read had One selected. **Fix:** `pick(SOL)` before `.gps`, and the quotes say
  the reply is Solnius's place.

---

## 2. The builder's points

- **D2 "56516 gone" without a premise:** rejected as a plain expect (its one charge goes on a Nature hit, T5); built as X4 with
  premises (F8).
- **P6 read by the portal's position:** accepted. A summon's major is random, but the summons are created at the exact portal coords
  (`bs:31-36`, `SummonCreature` at portal[1..4]), and the `seen` line's coord has one decimal.
- **P1 without a rows `expect_fail`:** accepted. R6 is conditional, and the 23-29 s band absorbs the 500 ms retries.
- **`.npc info` Faction and DisplayID lines:** accepted; both strings are real (`mangos_string` 539, other cards' "Faction Template").
- **`depends = "rows:es-rows"`:** accepted (the name form of `card.rs`). The stamp comes when the es-rows package exists.
- **es-hard-end Slot and es-solnius-evade Second pull with a C++ `expect_fail` (defects 1 and 5):** accepted as the sheet says. The
  fixes are on fix/emerald-core but not yet on the C++ worlds; the lines come off with that apply.
- **The parallel line** (every card enters a sanctum of its own; none needs a world alone): accepted, as in the Onyxia review.
- **The 30172 / 30173 texts:** verified in broadcast_text.

---

## 3. Checked and sound

- **One card for both modes:** every card names its C++ and rows worlds; `expect_fail` only on the steps the sheet names (R1, R5, R7,
  R11 on rows; defects 1 and 5 on C++), each check that can go red in its own step.
- **Fresh entry:** every Setup hops into a new sanctum (FALLBACK, `setup_reason`) and records the world with W2 (`.npc aiinfo`).
- **Windows:** every timed read is its timer +1.5 / -1 s; the cast-time spells (Wail 6 s, Binding 2 s, Bolt about 1 s, Dreamstate
  0.5 s) are read on their start lines, the instant ones on their go lines.
- **Erennius's timers** (Wall 35 s, Binding 70 s, gated on Solnius alive and in combat, the Wall checked first) and **Solnius's**
  (Expulsion 17 s before the Bolt, never blocked in the human phase; the Rot after the Bolt).
- **Marks:** every window's `after` is set in its own step or read through `owner_span`; no count spans steps.
- **Melee holds:** a script over every card's steps finds no fight step with the swing on and unheld (after F2).
- **No look clauses:** every read is a wire, chat or Lua line.
- **Setup and the played part:** the GM work (hops, the Erennius kill for the easy mode, pushes, the Cleanse kit) is FALLBACK and in
  the Setup or the push; the pulls, the gossip, the swings, the walks and the Cleanses are played.
- **The lead faction:** One (neutral content, SHEET 4.1) on every card but es-dispel, where Pali leads (F8) and the header says why.
- **The generator** has no task id or "trt" in its comments, and is LF.

---

## 4. Left open for the first runs

- The Rot at 30 s against the 5th Bolt in the human phase: the Rot comes due about 3 ticks before the Bolt; D25's skip is not read.
- The Dreamstate and venom stacking lines (Y2, Y3) on a pack that casts in one tick.
- es-dispel: whether Pali's level gives Cleanse and enough mana for four casts; whether a Fever Dream stun (56515) refuses the later
  Cleanses (nothing is lost: X3 is read from the first removal).
- Whether the portals' summons are still created at the portal coords (P6's read).
- A rows world can show E7 red if EventAI drops the Binding on a failed cast during the Wail. That is a rows defect (rows equal the
  C++), not a card fault.
- The cards with a rows `expect_fail` (es-erennius-first Wall, es-erennius-curse Curse, es-sleep Calls and Dreamers, es-late Late
  Rot) cannot be judged green on rows in those steps until R1, R5, R7, R11 are fixed; the C++ `expect_fail` steps (es-hard-end Slot,
  es-solnius-evade Second pull) not on C++ until fix/emerald-core is on the worlds.

---

## 5. Running split

- Every card enters a sanctum of its own: all 21 can run in parallel on any lab world, C++ (i1, i2, w2) and rows (i3, w1).
- es-dispel plays Pali; the other 20 play One. Two cards on one seat do not run on the same world at once.
- Suggested first wave (short, no `expect_fail`): es-gossip, es-erennius, es-erennius-kill, es-solnius-p1, es-dragon, the four trash
  cards. Second wave: es-solnius-hard, es-sleep-far, es-portals-close, es-dispel, the loot cards. Then the cards with a declared step:
  es-erennius-first, es-erennius-curse, es-sleep, es-late, es-hard-end, es-solnius-evade.

---

## 6. es-sleep, P5 reversed (2026-11-25)

**What changed.** SHEET P5 / D9 / R11 said Solnius casts and swings on in his sleep; that was wrong (SHEET "Correction
(2026-11-25)"; found by the `es-rows` review). GoSleep's CAN_NOT_MOVE carries STUNNED, `SelectHostileTarget` then starts no
attack, the victim stays empty and UpdateAI returns at `bs:361` before every timer and the melee; only the events (the wake, the
portals, the waves) run. es-sleep's Calls step (at least three Call of Nightmare in s+10..s+33, `expect_fail` on i3 / w1 for
R11) became two forbid steps:

- **Asleep**, s+8.5..s+33.5 (after the Portals step's last mark q8, before the Dreamers step), and **Still asleep**, s+37..s+44
  (after the Dreamers step's m36.5, before the wake at s+45). Each forbids any cast of his (`start` 46079 Call, 46081 Expulsion,
  24839 Acid Breath, 56507 Bolt `by 60748`; `aura+ player` 56510 / 56512 / 56514 curses, 56508 Rot) and `melee by 60748 on
  player`, the wire line the other dungeons' cards read for a creature's swing.
- `expect_fail` is `Dreamers` (R5) alone; the header says Asleep and Still asleep are judged on both modes. The shared header
  names R1, R5, R7 (no card names R11 now), so every card's header comment changed; no other step changed.

**Self-review.**
- Inside its step: both windows hang on the step's own clock marks (`hold_until trtS`), after the step mark and after the last
  mark of the step before; the Wake step still starts at s+44, its marks unchanged. The step marks shift by one (Wake s6 → s7).
- Can it fall: yes, on the old reading (a Call every 6 s, Acid Breath or the curses due in the sleep, a swing at One, who stands
  where his swing pulled him, beside the home, in reach). The melee forbid is only as strong as that reach; the cast forbid does
  not depend on it.
- Both modes: C++ no cast, no swing (the gate); the old rows mask the timers from the sleep check on and turn melee off; the new
  rows (es-rows R11) hold (COMBAT_HOLD 106 1) and mask every timer in phase 4. Green on all three. The walk home, where the old
  rows differ (D9), is not read by a card.
- Other cards: es-sleep-far, es-portals-close, es-late, es-solnius-evade and es-dispel read nothing of his casts or swings in the
  sleep (es-dispel's curses come in the dragon phase, no sleep); unchanged.
- `lint-cards` on the 21 es- cards: exit 0; `trt play --dry` on each: exit 0 (es-sleep 8 steps).
- This supersedes section 4's "es-sleep Calls and Dreamers ... until R1, R5, R7, R11": es-sleep waits on R5 alone.

## First w2 run (2026-11-27)

The C++ world w2, the first runs of cards 86aefe47f (and the reruns of es-erennius, es-erennius-first on them). Ten reds; no C++
defect found: each is a card fault (the stun chain of a lone player, a clock read from a late stamp, a walking pack) or, once, a
world-state guard. The fixes are in es_cards.py; `lint-cards` and `play --dry` exit 0 on the 16 changed cards.

- es-sleep (w2-20261127-105256), es-portals-close (-105729), es-late (-110455), es-solnius-evade (-110928): **card**. The sleep
  check came at a+24 while the push under 59 % (20000 hits from a+17) still ran; the yell fell before `p59` and the wait read
  after it. Fix: the push from a+13 with 40000 hits, done before the check; the wait reads from the push's start `pz`; a premise
  that no yell fell inside the push. SHEET P1 says t+1 (a+13).
- es-sleep-far (-105528): **card**. Call of Nightmare 46079 and Dreamstate 56500 (stuns) held One: walked 0.0 yd, Solnius at home.
  Fix: a `.go xyz` hop to the far spot (FALLBACK), the waits from `pz`.
- es-dispel (-110011): **card**. Pali was stunned (46079 / 56500) at every Cleanse; no cast went off. Fix: `.unaura 46079` and
  `.unaura 56500` on himself right before each Cleanse (FALLBACK).
- es-solnius-p1 (-110737): **card + SHEET**. The second Rot (cast a+29.9) refreshes the first, still on: no `aura+` line. Fix: S7's
  second window reads `spell 56508 by 60748 `; SHEET S7 reworded.
- es-loot-solnius (-111437): **world state (likely), card hardening**. The Head 61215 (100 %, starts quest 40963) never came; the
  rest did. `LootMgr.cpp:425-430` withholds it when One's 40963 status is not none (not readable here: w2's character DB is on
  the lab). Fix: `.quest remove 40963` before the kill (FALLBACK), a bag-room premise (12 free slots), the loot read lists item ids.
- es-hard-end (-111633): **card**. The death yells and the chest's `go+` land on the killing blow, 0.64 s before the stamp `dd0`;
  the chest walk was stunned (walked 0.0 yd), so the loot step aborted. Fix: the death windows from `kk` (the kill's start); a hop
  beside the chest (FALLBACK). es-late's Death step reads from `kk` too.
- es-loot-erennius (-105200): **card**. Pass 1 took everything (the Claw and 8 shards); pass 2's click found an empty corpse and
  aborted on no service. Fix: passes after the first carry `no_service = "continue"`.
- es-trash-wyrm (-112141): **card**. The Wyrm 2570738 walks a path (movement_type 2) and was ~40 yd off at the pull. Fix: a re-hop
  to its live spot before `.gm off` for the walkers (Wyrm, Erennius); the trash windows read from the pack's attack start line.
- es-erennius (-112446): **card**. The `trtA` stamp lagged his attack start by 1.16 s; the Howl at e+36.94 (the C++ 37 s) fell
  before the window. Fix: the TL windows anchor on the attack start line (`anchor_on`, `anchor_plus`).
- es-erennius-first (-112708): **card**. SOL_HOP lands 15 yd from Solnius; the walks in were stunned (56500, then 46079), so the
  click was out of range. Fix: `.go creature 2570721` onto him (FALLBACK).

Open: the other cards' TL windows still count from a stamp after a wait (the same lag risk); a red at a window's lower edge is
read as this first.

## Second w2 run (2026-11-27)

The reruns on cards 3dc969117: 13 of 21 green. Eight not green; no C++ defect found. Each is a card fault, and three are new
behaviours the cards had not met: the whole sanctum's trash joins the pull (`bs:154-168`); a stunned player cannot use an NPC or
an object (`Player.cpp` CanInteractWithNPC); bind-on-pickup loot waits for a confirm. `lint-cards` and `play --dry` exit 0 on the
14 changed cards.

- All the sleep cards, Pull not judged (115224, 115633, 120127, 120712): **card**. A chat forbid with no chat line in its window
  cannot be judged. Fix: a `.debug instancedata 1` read at the push's start `pz`.
- es-sleep Wake P9 (-115224): **card**. The attack start comes on the wake's tick, 0.1 s before the aura's end, before the stamp's
  s+45. Fix: the window from s+44, as the aura's end.
- es-portals-close Close P8 (-115633): **card**. The pull sends every living trash at the puller (`bs:154-168`); the three kills
  hit placed majors of the same entries, so the summons lived and no portal closed. Fix: every major in reach dies (an `until` with
  the GM hit as its `say`). SHEET P8 notes it.
- es-solnius-evade (-120712): **card**. The Die premise `within = 60` held the step 57 s, so the Evade's clock was past; the evade
  (portals `go-`, majors gone) came on the killing blow's tick. Fix: Die's windows end at `ke`, and the Evade windows anchor on the
  death line. Second pull out of range: One revived beside him and the walk in overran him. Fix: SOL_HOP first.
- es-dispel Curses (-115855): **card**. Emerald Supression 56501 (417 mana a second a stack, two stacks) emptied Pali. Fix: `.unaura
  56501` and `.modify mana 20000` before each Cleanse (FALLBACK).
- es-late Late Rot (-120127): **card + SHEET reading**. The Wake premise `within = 70` held the step 26 s, so the push came at w+27.
  The Rot came 30.0 s after the hit under 40 %, which matches `bs:286` and `bs:423-438` (the timer counts only under 40 %). The old
  reading "w+29" assumed the crossing at w+1. Fix: the premise ends at `wk`; one 40000 hit crosses 40 % and the windows count from
  its line; the Rot is read by its cast line. SHEET P10 reworded.
- es-loot-solnius (-121015): **card**. `.quest remove 40963` ran ("Quest removed."). The Head 61215 was in the window (ids listed),
  but it and four other bind-on-pickup rows stayed: the auto loot waits for one LOOT_BIND_CONFIRM at a time, and one round of
  LootSlot answers only the pending one. Fix: the confirms are asked until the window is empty.
- es-hard-end Chest (-121202): **card**. Interact acted, but the window stayed empty: One was under Dreamstate 56500, and a stunned
  player cannot open the locked chest. Fix: an unstun before each chest click, plus the confirm loop.
- es-erennius-first Join (-114846): **card**. The gossip window never opened: a stunned player cannot interact with an NPC
  (CanInteractWithNPC). Fix: an unstun before the click and before the pick.
- The PREM change (the pull premise ends at `ga`; it had held the Pull 14-16 s) also touches es-dragon, es-gossip,
  es-solnius-hard, es-solnius-p1 and es-sleep-far; the loot change touches es-loot-erennius.

## Third run (2026-11-27)

the lab ran 5665ced37 (q238): w2 C++ 16/21 green, w1 rows 14/21. Five reds were card faults. Two readings from round 2 were wrong (loot, chest) and are corrected here.

- es-loot-solnius Loot (w2-20261127-133319, w1-20261127-130205): **card**.
  - The data: `.quest remove 40963` ran and free=14. The Head 61215 was in every window, so the loot condition passed: w2 "loot=10: ... 61209 61239 61204 ... 61215 61217", then 4 rows, then 3 rows. w1 had the same shape, with the Head the fourth of five bind-on-pickup rows.
  - The cause: each window open took exactly one bind-on-pickup row. In benilla `ui_loot/calls.rs`, sweep_rows fires LOOT_BIND_CONFIRM for the first such row, and Then::SweepRest skips every later one (`0x4c21c2`). confirm (LootSlot) takes only that pending row (`0x4c27c0`). A scripted LootButton:Click() does nothing (`script/button.rs`, `scripted` return).
  - Fix: six passes. Each pass ends once its pending row is gone.
  - Round 2's "one confirm a frame" reading was wrong.
- es-hard-end Chest (w2-20261127-133510, w1-20261127-130357): **card**.
  - The chest was there and the click cast Opening. All six clicks ended in `cast failed 6478 reason 0x23`, which is SPELL_FAILED_INTERRUPTED (`SpellDefines.h`). Each failure came in the tick of a hit, either melee by a dozen 60742 or 19983 by 60746.
  - Fix: `.gm options cast` around the chest (no cast time, `Commands.cpp:14403-14404`, `Spell.cpp:3620`). An immunity cannot be used, because no chest opens under one (`GameObject.h:427`).
  - Round 2's stun reading was wrong.
- es-erennius-first Join (w2-20261127-131639, w1-20261127-124528): **card**.
  - The gossip window never opened, and trtsel then said "no option".
  - Call of Nightmare 46079 (every 7 s) was back on One at the click. In w2 the aura came at 13:18:01.022 and the click at 01.438. In w1 the aura came at 12:46:50.834 and the click at 51.117. In both runs the unstun came 1.2-1.6 s before the click. The Dreamers' 56500 also lands every 10 s.
  - Fix: four tries. Each try unstuns right before the click and picks as the window opens.
  - The yell premise is now read from `n2` to `n3`, and there is one more unstun before the swing.
- es-solnius-evade Evade B1 (w2-20261127-133021, w1-20261127-125907): **card**.
  - The 40 s window anchored on the death line had its `after` mark `gd` in the Die step. The judge cuts a window at the end of the step holding its `after` mark (`judge.rs` owner_span), so the window was cut at Die's end, with 3 of 3 `go- 177243` already read.
  - Fix: the death is now part of the Evade step, and the Die step is gone.
- es-portals-close Close P8 (w2-20261127-132128): **card**.
  - The kill loop stopped while the summoned Scalebane 0xf13000ed4a7a1667 was alive 16 yd off. It had killed the other two summoned majors, plus placed ones. The module deletes the portals only when the summoned list is empty (`bs:524-543`), so `go-` never came.
  - Why the loop stopped: trtmaj reads the target in the same chunk that selected it. That chunk still holds the old target, because a selection is paid after the chunk. Also, TargetByName takes the nearest unit of the name, corpses included.
  - Fix: a card-local trtkillmaj selects on one tick and hits on the next. It stops after 16 tries in a row that find no major.
- w1 es-sleep Still asleep (w1-20261127-124746): **no card change**. The swing at 12:49:55.157 is in the same tick as `aura- 60748 25148`. The sleep aura came at 12:49:11.058, so the rows wake came 44.1 s after the sleep. This is the early wake of rows delta 20261127150000, so the Still asleep and Wake reds on w1 follow from it.
- The loot change also touches es-loot-erennius.

## Fourth run (2026-11-27)

Rows delta 20261127150000 on both worlds. Five reds read: all are card faults, none a rows defect.

- es-erennius-first Join (w2-20261127-190700): **card**.
  - The pick went out at 19:08:35.921. The seven Dreamers' Dreamstate 56500 started at 35.120, so the server refused the pick and yell 30169 never came. The later tries saw the pick flag and did nothing.
  - Fix: eight tries. The tries end only once Solnius can be attacked, which shows the pick took (`bs:576-577`: NON_ATTACKABLE_2 off, faction 14).
- es-erennius-first Wall (w1-20261127-191950): **card**, not rows.
  - The rows met E6: Solnius's attack start came at 19:21:22.298 and the Wall 46080 at 57.288, 34.99 s later (6074710, 35000 under 129001).
  - The card's clock was late. Join's premise held that step 23.6 s past its last action, and the stamp came 4.6 s after the attack start.
  - Fix: Join and Wall merged into one step, with the windows anchored on Solnius's attack start after n2. w1 is no longer in expect_fail.
- es-hard-end Chest (w2-20261127-190502, w1-20261127-191753): **card**.
  - L5 is right: 61196 and 61197 are both at 100 %, in groups 3 and 4 (`u0511:430873-430881`).
  - 61197 has bonding 0 (`u0505:20168`), so the sweep takes it. 61196, the piece and 42165 are bind-on-pickup, one per open.
  - The chest despawns when its last row is released. Pass 4's click then stopped the run ("not streamed within 5 s"), so the deltas were never read.
  - Fix: chest_acts with five passes. A pass confirms a row only while two or more are left, and the last row waits for the last pass, so no click comes after `go- 2020042`.
- es-portals-close Close (w1-20261127-192516): **card**, not rows.
  - The helper killed eight placed majors and one summon (61212 7a1668). It gave up with summons 0xf13000ed4a7a1667 and 0xf13000ed477a1669 alive and hitting One.
  - Both worlds count only summoned majors: `bs:497-509`, and rows 6074816-6074819 add a summon to slot 10 while 6074820-6074823 take one away on a summon's death, under 807020.
  - Why the picks missed: TAB ranks the twenty-odd Dreamer attackers first, and TargetByName finds a placed corpse first.
  - Fix: the helper hits Dreamers too, TAB is the main pick, and it gives up after 24 misses.
- es-trash-wyrmkin: **card**, new check for the rows' changed venom.
  - Y7 (`sc:216-228`): each Wyrmkin's 56503 hits One (in melee, within 5 yd centre to centre) at a+24..a+26.5 and again at a+45..a+47.5, 1-2 hits per window. There are at most four in 50 s, one per Wyrmkin per 21 s. The C++ shape was checked on w2-20261127-121918 (24.5 s, 45.5 s, both Wyrmkins).

Reruns, w2 and w1: es-erennius-first, es-hard-end, es-portals-close, es-trash-wyrmkin.

## Fifth run (2026-11-28)

Both reds are card faults and were the same on w2 and w1.

- es-erennius-first Join (w2-20261127-195616, w1-20261127-200514): **card**.
  - The server ignores a pick from a stunned player. 56500 hit One at 19:57:42.208 and the pick went out at 42.477 (w1: 20:06:40.690, then 40.977). After that the tries read the stale window and logged "no option" without clicking again.
  - Fix: six tries. Each try:
    - closes the gossip first;
    - waits up to 11 s for a fresh 56500 or 46079, read as their shared client icon Spell_Nature_Sleep (Spell.dbc 44, no other aura on One in these fights);
    - unauras both, clicks, and waits for a window that holds the option;
    - picks at once, but refuses while a stun holds One ("stunned").
  - The Wall is still anchored on Solnius's attack start.
- es-hard-end Chest (w2-20261127-195834, w1-20261127-200733): **card**.
  - Passes 2 and 5 never opened during the Dreamstate flood, so 61196 stayed in the chest.
  - Fix: seven passes, each synced to a fresh stun as above and unstunned right before the click.
  - The "hold the last row for the last pass" rule stays. trt has no action that skips a click, and a click on the despawned chest stops the run (`timeline.rs` Click, "not streamed within 5 s"; w2-20261127-190502). L5 is unchanged.

Reruns, w2 and w1: es-erennius-first, es-hard-end.
