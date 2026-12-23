# Elwynn Forest card review (tc/el-cards from 29e66928b), 2026-11-10

Scope: the three Henze Faulk cards built by `test-cases/Elwynn-Forest/el_cards.py`: el-henze-rescue, el-henze-hostile and
el-henze-return. Checked against SHEET.md sections 1, 5, 5.1, 7 and 8 and `agent-wiki/gaps-checklist.md`. The model is
the Narm Faulk set that ran green on both modes: `test-cases/Dun-Morogh/do_cards.py`, its `REVIEW-cards.md` (`drc`) and
`REVIEW-r357.md` (`dr357`), and the do-narm-hostile runs `w2-20261109-222910` (C++) and `w1-20261109-230405` (rows) under
`tortoise-runs/`. Core lines cited below are fork/1181dev 71173b2be, as in the SHEET.

No DB access, no lab run, no sub-agent. The fixes are in the generator only; the cards were regenerated from it.

Tool checks (dist `trt-0.2.0-70708e09-beb71828b2`), after the fixes:
- `el_cards.py --check`: up to date, 3 cards. The generator, the cards and this file are LF (0 CR).
- `lint-cards test-cases/Elwynn-Forest`: 3 cards, 3 clean, 0 errors (teleport-floor checked the Away hop).
- `play --dry`: all three resolve ("self-contained"). Steps: rescue 6, hostile 5, return 5.

| card | as built | after the fixes |
|---|---|---|
| el-henze-rescue | GO with one low finding (F5) | **GO**; red on a C++ world until EL2 item 1 (HF6, expected) |
| el-henze-hostile | **NO-GO** (F1: HF14 expects a flags number the server never prints, red on both worlds) | **GO**; C++ Rescue `forbid_err` red until EL2 item 1 (F6) |
| el-henze-return | **NO-GO** (F3: the Back order not read; F4: an unverified hop and an Away step that checks nothing of its own) | **GO**; C++ `forbid_err` red until EL2 item 1 (F6) |

The draft is a faithful copy of `do_cards.py` after `drc` F1-F8 and r357 (dead read with the name, `use_and_hit` on the hit's own
line, the `trtH` clock, the two corpse `until`s, the console forbid for 32343, `trtswing` / settle, `.combatstop One`), and Henze's
numbers are right. The defects are in what is Henze's own and in the new card.

---

## 1. Findings and fixes

### F1 (blocker, el-henze-hostile). HF14 expected "Unit Flags: 4864.", which `.npc info` does not print

The template's 4864 is not the live value. The core ORs `UNIT_FLAG_USE_SWIM_ANIMATION` 0x8000 into every creature whose
`inhabit_type` has INHABIT_WATER (`Creature.cpp:719-720`). Henze's `inhabit_type` is 3, the same as Narm's (`w0510:6877`, `:6882`).
Narm's template has 4096, and his live read was `Unit Flags: 36864.` (4096 | 32768) in both green runs (chat log of
`w2-20261109-222910`, 22:29:32 and 22:29:56). Henze will read 37632. Both HF14 expects (at `fa` and `fx`) were red on both worlds.

**Fixed:** expect `Unit Flags: 37632.` with `any = ["Unit Flags: 4864."]`. Both values carry IMMUNE_TO_PLAYER and IMMUNE_TO_NPC, and
the quote says why. The SHEET's HF14 "Card reads" cell and 5.1 still say 4864: correct it on the next SHEET edit.

### F2 (low, el-henze-hostile; builder assumption 2). The swing premise accepted "You miss Henze Faulk"

The proven form is in both green do-narm-hostile runs. The premise was `You hit` with `any = ["You crit"]`, and the combat logs show
only those lines: nine swings in each 10 s window (for example `You hit Narm Faulk for 107.`, `You crit Narm Faulk for 168.`). A level 60
against a level 10 has no miss chance left. So "You miss" adds no case a run can show. benilla does write that form (`You miss
Patchwerk.` in other runs), but it is unproven on this card.

**Fixed:** the premise is `You hit Henze Faulk` with `any = ["You crit Henze Faulk"]`. The quote cites both runs. SHEET 7 point 6 is
still open: whether a swing on an IMMUNE_TO_PLAYER unit starts at all (the server's `HandleAttackSwingOpcode` has no immune check).

### F3 (blocker, el-henze-return; builder assumption 3). Back did not read "seen alive, then removed"

The two premises had separate windows, `seen 6172 hp 205/` in r..r+8 and `hp- 6172 0/` in r..r+10. Neither was tied to the first
sighting or to the order between them. The premise is meant to show that his AI clock did not run while One was away (the D8 path).

**Fixed** with the wait's own mark, which takes the matched line's stamp (`lint.rs` rule `wait-for-start-mark`):
- After the hop, `wait_for` wire `seen 6172 ` (15 s), with mark `rs`.
- Premise `seen 6172 hp 205/` in rs..rs+1: the first sighting is the living Henze.
- Premise `hp- 6172 0/`, with `any` `seen 6172 hp 0/` (the gone-and-seen form), in rs..rs+6. The window opens on the sighting, so the
  removal is read after it.
- A first sighting at `hp 0/` fails the first premise, which is cannot judge.
- Five seconds after `rs`, the corpse pick, the dead read and the flags read follow (all premises).

### F4 (medium, el-henze-return; builder assumption 1). The Away hop and its proof

- The hop `.go xyz -8913.23 554.633 93.7944 0` is not this world's `game_tele` 'Stormwind'. That row is 246:
  -8833.38 628.628 94.0066 (`sql/base/tw_world_game_tele.sql`). It is also not the spot the other cards use. The Deadmines cards use
  `.go xyz -8833.4 628.6 94.1 0` (`dm_cards.py` STORM), and dm-smite w2-20261109-003842 played it with its Setup PASSED. **Fixed:** the
  hop now uses that spot, about 1640 yd from Henze.
- **Away needs absence only, not a grid unload.** The map updates only the cells inside the grid activation distance around a player
  (`Map.cpp:914-940`). That distance is at most the continents' visibility distance, which is capped below one grid (533 yd)
  (`World.cpp:700-709`, `Object.h:55`). At 1640 yd his cell gets no update, so his AI clock stops (`Creature.cpp:1105`). The corpse
  delay counts real time and is applied at the first update after the return (`dr357` 1, Narm on w1).
- A grid unload would hurt the card. With `GridUnload` 1 and `GridCleanUpDelay` 300 s, the roughly 315 s away could unload the grid,
  and he would load as a fresh corpse. Back's first premise would then fail, which is cannot judge. This is SHEET 6 point 8; the
  expected setting is 0.
- The Away step's only check was a copy of the Rescue's `el use=used`, whose window lies in the previous step. **Fixed:** two
  premises of its own:
  - a dead read of false before he leaves (the SHEET 5.1 Rescue's "dead read = false", missing in the draft);
  - wire `gone 6172 ` in w..w+12: the client dropped him. A same-map hop writes `gone` about 2 s after it (ti-door
    w1-20261109-222840: `.go object` at 22:30:52.7, `gone 8524` at 22:30:54.9).

### F5 (low, el-henze-rescue and el-henze-return). A pick right after a Lua ClearTarget

The client applies a Lua ClearTarget a frame late. The pick's first tick can still read the cleared Henze and pass. The selection is
then gone, and the dead read prints `name=nil`. In Corpse (rescue), `cd` is an expect, so that run is red. This is the Tirisfal lesson
of a914e3260.

**Fixed:** `fresh_pick()` waits 1 s after the ClearTarget. Used in the Setup, in Corpse and in Back.

### F6 (low, el-henze-hostile and el-henze-return headers). "Both worlds are expected green" left out the 32343 line

The Elwynn C++ still casts 32343 at every rescue (`el:79`; EL2 is not installed). The `forbid_err` of the Rescue step (and of Again in
return) reads that error line on a C++ world, as SHEET 7 point 2 says. **Fixed:** both headers say so, with no allow-line.

### F7 (low, all three Setups; checklist question 11). No same-level premise after the hop

The hostile sight read needs One inside Henze's 5 yd floor (SHEET 7 point 7). Nothing proved where the hop put One. **Fixed:**
`same_level()` is added. It is the `.gps` parse of `ti_cards.py`: One selects himself, `.gps`, then |dz| < 3 and a 2D distance to the
spawn of at most 15 yd, or 4 yd in el-henze-hostile. It is a premise in every Setup. `.go creature` lands on the live spot
(`Commands.cpp:9286`), so the distance read is about 0.

### F8 (doc)

- The hostile estimate was 80 s, below Narm's measured 1 min 28 s. It is now 110 s, as in `do_cards.py` (timeout 300).
- The hostile title now names HF5 (premise), as SHEET 5 does.

## 2. Checked and sound

- Every SHEET M row with a card has a clause that can fall:
  - W2: the class, in every Setup;
  - HF1: `c0`, `i0`;
  - HF2: Refused, the forbid hit and the thanks, and `bag=1`;
  - HF3: `sd`, and the hit premise;
  - HF4: `f1`, `f3`;
  - HF5: the thanks;
  - HF6: the console;
  - HF8: flags 0 at 108 s and 32 at 123 s;
  - HF9: `hp-` / `seen hp 0` in 270..335, `cd`, `fc`;
  - HF10: `attack start` forbid, and the swing forbids on the combat and chat logs;
  - HF14: flags at `fa` and `fx` (F1);
  - HF15: the thanks at Again;
  - Q1: `bag=0`.
- Premises and expects:
  - The subject's clauses are expects.
  - The world read, the corpse state, the use, the hit, the first rescue in hostile and return, the faction change, the fight and all
    of Back are premises (Back's subject is Again).
- Windows:
  - Every window starts on a mark set by its act and ends inside its step.
  - Each use runs to its hit's own line plus 3 s.
  - Every forbid has a chat or wire line and a closing `.gps` inside its step.
  - The Away fix removed the one window that left its step.
- Mode: `.npc aiinfo` in every Setup, with the reply waited for. Either class is accepted, and 231 matches the class to the world
  (`drc` N1). The C++ class prints as `struct mod_zone_elwynn_forest::npc_henze_faulkAI` (Narm's form), which contains the expected
  string.
- Timing:
  - Corpse.Decay.NORMAL 300 s and respawn 270 s give the rescue's 270..335 s window. The clock starts at the hit.
  - Lie-down reads at 108 s and 123 s, inside 120 s ± the margins.
  - Away runs to h+320, past the 300 s corpse delay.
  - Run order per world, as SHEET 5: rescue (ends on a fresh corpse) -> return at once -> at least 300 s after return's last hit (h3)
    -> hostile. Before 300 s the Setup's `c0` is cannot judge, not red.
- Plays like a player:
  - The Symbol is used from the bag with Henze selected, and each GM read has a fresh pick and a `.gps` barrier.
  - The swing is `AttackTarget()` under a melee hold.
  - The FALLBACKs are named: `.additem`, the reads, `.modify faction` and `.modify hp` (a Horde passer-by, a fight long enough), and the
    Away / Back hops for a player who walks 1640 yd off and back.
  - No `.die`.
- No task ids in the generator's code comments.

## 3. Left open for the first runs

1. **HF14's value:** 37632 is expected (F1). A world that prints another number is red at `fa` / `fx`. Read the number and recheck
   the template's `inhabit_type` (open check 1).
2. **Lab point 6:** does One's swing land on an IMMUNE_TO_PLAYER Henze? If not, Attacked is cannot judge on both worlds (DECISIONS 3). Answered on 2026-11-10: it does not; see section 5.
3. **HF6 / F6:** the outErrorDb line `DoCastSpellIfCan by creature entry 6172 attempt to cast spell 32343 but spell does not exist.`
   has never been seen in a run's `console.log`. No run under `tortoise-runs/` has it, because Narm's C++ runs had DO2.
   - If it does not reach the console the runner reads, HF6 cannot fall.
   - Run el-henze-rescue once on a C++ world **before** EL2 is installed (against the default of DECISIONS 2), or confirm that the
     line reaches the console, so that HF6 is shown to fall.
4. **el-henze-return Away / Back:**
   - Keep the world's `GridUnload` at 0 (open check 8).
   - No player or bot within about 200 yd of Heroes' Vigil, and no y6-ralthas run, while One is away.
   - If `gone 6172` or the sighting order fails with nobody near, record the wire log.

## 4. Running split

One file per card, run on a C++ world (i2 / w2) and on a rows world (i3 / w1): six runs in all. Per world:
1. el-henze-rescue (about 7 min);
2. el-henze-return, at once (about 7 min);
3. after at least 300 s from return's last hit, el-henze-hostile (about 2 min).

Do not run between 02:00 and 03:00: event 152 makes map-0 console errors.

## 5. Attacked rewritten as the immunity check, 2026-11-10

The first runs (rows w1-20261110-065603, C++ w2-20261110-071712) went Setup, Rescue, Hostile and Restore PASSED and Attacked
"nelze posoudit". Its premise, One's hit on Henze, can never hold: his unit_flags carry IMMUNE_TO_PLAYER (37632), and a player's
melee does not land on him on either world. Both wires show the card's `hp+ 6172 100000/100000`, then no health change of his, no
`attack start by player`, no `melee by player` and no `swing refused` until the Restore's `hp- 6172 205/205`. The combat log has no
line in the window, so its forbids were cannot judge as well.

The step keeps its actions and now reads the player-visible immunity:
- premise: the card's `el swing=nil` (or `=false`), One's `AttackTarget()` asked, read fhe..a10 (06:57:18 / 07:18:28 in the runs);
- his health does not move: forbid `hp- 6172 ` / `hp+ 6172 ` on the wire a..a10;
- One's swing never lands nor starts: forbid `melee by player on 6172 ` / `attack start by player on 6172 ` on the wire, and
  "You hit / crit Henze Faulk" in chat;
- he never swings at One: forbid `attack start by 6172 on ` / `melee by 6172 on ` on the wire, and the old chat forbid.

No clause reads the combat log: with no line in the window it judges nothing (judge rule), so its forbids moved to the wire's
packet forms. Re-judged with the new card, both runs are PASSED on every step.
