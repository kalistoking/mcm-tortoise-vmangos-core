# Review: bm-antnormi-pali (Opus 5.5, 2026-11-08)

Target: `test-cases/The-Black-Morass/Antnormi/bm-antnormi-pali/card.toml` on `fork/tc/cards-new-way` d79552270.
Module and rows read on `fork/1181dev` 80b7bf9ea (`modules/mod-black-morass/src/black_morass_trash.cpp`,
`sql/d6/black_morass_as_rows.sql`; trt `scripts/tier2/black_morass.py`). Spec: SHEET 1.19 AN4, SHEET 4 (party spec).
This is the one `-pali` twin the earlier reviews (REVIEW-bm-pali-r227, REVIEW-r218, REVIEW-bm-r241, REVIEW-bm-r243) did
not cover. The twin's own clause is AN4.

## Verdict: NO-GO

AN4 is green on both modes. But it cannot see a rows defect that its own green rows run shows (finding 1). The Setup also
breaks the owner’s Setup rule and fails `lint-cards` (finding 3). AN1-AN3, AN5 and AN7 are the parent's clauses and are
read the same way. They stand.

## What was checked

- **Generator.** `bm_cards.py --check` reports every card as out of date. That is only line endings: `put()` writes CRLF and
  the worktree checks out LF. Regenerating in this worktree gives no diff under `git diff --ignore-cr-at-eol`, so all 22
  cards are up to date. `pali_twins` against `bm-antnormi`: the diff is the header, id, title, `party = ["Pali"]`,
  `.levelup Pali`, the class quote, the Pull card_text and the one added AN4 clause. Nothing else differs.
- **trt 0.2.0-415977da** (newest dist). `play --dry`: resolves and is self-contained (4 steps). `lint-cards`: **1 error**
  (straight-walk-in, Pull line 166) and 1 warning (setup-share 69 %). The Warrior parent has the same two. Across the 22
  bm-* cards: 35 errors, 20 cards with an error.
- **C++ AN4** (`black_morass_trash.cpp`, npc_antnormiAI). The timer is 15000 at Reset. When it runs out:
  `DoCastSpellIfCan(GetHostileCasterInRange(0, 30), 17234)`. The timer goes back to 10000 only on CAST_OK, so with no
  caster it retries on every update. `Creature::GetHostileCasterInRange` (Creature.cpp:3647) walks the threat list for
  `Unit::IsCaster()` (Unit.cpp:11303). A unit is a caster while it casts (`IsNonMeleeSpellCasted`), or by class: Mage,
  Priest, Hunter and Warlock always; a Paladin only with Divine Favor 20216; a Shaman without Stormstrike; a Druid with
  Moonkin or Swiftmend.
- **Rows AN4** (6512505, `rows:273`, `rows:476`). Event 0, flags 9 (REPEATABLE | CHECK_RESULT), 15000 then 10000.
  Cast 17234 at target_type 4 (TARGET_T_HOSTILE_RANDOM) with param1 5 (SELECT_FLAG_IN_LOS | SELECT_FLAG_POWER_MANA). That
  picks any mana user, whether he casts or not. The generator line is `black_morass.py:588-589`
  (`T_HOSTILE_RANDOM, SEL_MANA | SEL_IN_LOS`). The rows header's list of approximations does not name it.
- **Card timing.** k = trtA + 14. Holy Light (10329, 2.5 s, pushed back by melee) is in flight over the 15 s mark on both
  modes. The `when` reads `cast class=Paladin` in the clause's own window k..k+4 (card.rs:1305-1318), so the gate is
  right.
- **Runs** (`<wow>/source/tortoise-runs`). Both runs used this exact card.toml.
  - C++ `i1-20261108-184943` (W2 `npc_antnormiAI`): PASSED 4/0.
  - Rows `i3-20261108-194737` (W2 `CreatureEventAI`): PASSED 4/0.
  - Earlier greens: i1-20261108-024558 and i3-20261107-235034 (an older card with the `.god off` premise).
  - God mode is on from the harness (`Mode GOD : [ON]`, trt.log) and the card does not judge One's death. So the god rule
    holds.

## Findings

### 1. Rows defect that AN4 cannot see (blocking)

The two green runs disagree on the wire:

| run | Holy Light (k) | Shadow Shock 17234 by 65125 |
|---|---|---|
| C++ i1 19:10:50.8 pull | 19:11:04.9 | 19:11:05.8 (a+15.0), then **none** to the end (a+39) |
| rows i3 20:05:41.3 pull | 20:05:55.4 | 20:05:56.3 (a+15.0), **20:06:06.7 (a+25.3), 20:06:17.1 (a+35.7)** |

- After Holy Light ends, Pali is not a caster to the C++ (no Divine Favor, nothing in flight), and the C++ stays quiet.
- The rows hit a Paladin who is not casting, every 10 s, because he has mana.
- AN4 only asks for a cast in k..k+4, where both modes fire. So the clause is green on a rows world that has the defect.
- The SHEET calls AN4 parity `=`, and section 1.27 has no D line for it. By the parity rule (A16, Layer 3 of the gaps
  checklist), this is a rows defect and open work. It is not a note.
- The same gap would show on any non-casting mana class the C++ does not call a caster: a Paladin without Divine Favor, an
  Enhancement Shaman, a feral Druid. A Warrior or Rogue is skipped by both modes, so the Warrior parent is unaffected.

### 2. Quote and SHEET window

- The AN4 quote and SHEET 1.19 say k..k+3. The clause reads `within = 4`, which is k..k+4.
- Both runs fired at k+0.9, so either width passes. The text should match the clause.

### 3. Setup does not follow the owner’s rule (gaps checklist question 11)

- The Setup has two `.go creature 2562766` hops and one `.go creature 2562992` hop, each followed by a `.die` pick.
- After the Crocolisk hop it can hop again. That retry compares One's position with the spawn's static coordinates
  (radius 3), which is the corpse-jumping pattern item 5 names.
- Then one `.go creature 2563178` hop to Antnormi, with no same-level premise.
- The Pull's straight hold walk-in therefore has no `same-level` read before it. That is the lint error.
- The rule is: the AoE or server clear first, then **one** teleport with a `.gps` same-level premise.
- Stratholme has moved to `test-cases/_common/setup_clear.py`. `bm_cards.py` still has its own private `trash_clear`.

### 4. Gaps checklist (`tortoise-development-maintainer/agent-wiki/gaps-checklist.md`)

1. **Can each check fall?** AN4 can fall if there is no Shadow Shock. It cannot fall on the target rule (finding 1). The
   other clauses are as on the parent.
2. **GM-set vs played.** Played: the walk-in, the pull swing and Holy Light. GM-set and said: the hops, `.die`, the 19 %
   push and the gated kill.
3. **Places.** No unreachable spot. The same-level premise is missing (finding 3).
4. **Which world.** W2 is a premise, at Antnormi. d6 is not pinned, which the SHEET header accepts.
5. **Shortcut kill.** The kill is gated, after every read. AN7 reads the death say itself.
6. **Anchoring.** AN1-AN3 are anchored on `attack start by 65125`. AN4 is on k, from the client clock trtA (stamp lag
   2.9-3.0 s is logged). The C++ retries every update and the rows use CHECK_RESULT, so a k up to the cast's own length
   late still lands in the window.
7. **Scaled.** Nothing is scaled. AN6 (5 min) is E.
8. **Not seen.** SN1 (music), AN6, D13.
9. **Console errors.** `forbid_err` in every step.
10. **Staleness.** `depends` covers the module, `rows:The-Black-Morass` and `trt:crates/trt/`.
11. **Setup.** Fails (finding 3).

## Exact fixes (not applied here)

1. **Card** (`bm_cards.py`, the AN4 addition in the `pali_twins` path for bm-antnormi). In Pull, at the existing a+20
   hold, before the `.modify hp`:
   - add `mark("nk")`;
   - add `lua("local df = false for i = 1, 300 do local n = GetSpellName(i, 'spell') if not n then break end if n == 'Divine Favor' then df = true end end return 'shock-free=' .. ((UnitClass('player') == 'Paladin' and not df) and 'yes' or 'no')")`.

   Then add this clause:

   `{ forbid = "start 17234 by 65125", log = "wire", after = "nk", before = "pe", when = ["shock-free=yes"], when_log = "lua", quote = "Must not: AN4: no Shadow Shock while One casts nothing and is no caster to Unit::IsCaster (a Paladin without Divine Favor), a+20..a+30 (GetHostileCasterInRange(0, 30) / 6512505)" }`

   This window holds the rows' a+25 tick. The C++ i1 run above shows none in it. Also align the AN4 quote and SHEET 1.19
   to the clause's window, k..k+4.
2. **Rows** (`black_morass.py:588-589` and `sql/d6/black_morass_as_rows.sql` 6512505, through the d6 package route):
   - add a core script target that is `Creature::GetHostileCasterInRange(min, max)`, with param1 / param2 as the range in
     yards (as trt B293 added TARGET_T_HOSTILE_FARTHEST);
   - give 6512505 that target with (0, 30), and keep flags 9 so the timer stays due until a caster comes, as the C++ does.

   Until it lands: a SHEET 1.27 D line (Antnormi's Shadow Shock: the C++ at a caster within 30 yd, the rows at a random mana
   user, **rows defect, open**), AN4's parity changed from `=` to that D, and the approximation added to the rows header
   list. With fix 1 the rows run goes red until the rows fix lands. That red is the intended one.
3. **Setup** (`bm_cards.py`, shared by all 22 bm-* cards; item A).
   - Import `_common/setup_clear.py` as `st_cards.py` does and delete the private `trash_clear`.
   - For this card: clear round Antnormi 2563178 (2914 and 65111 within reach), then one `.go creature 2563178`, then the
     `same-level ok` premise.
   - Drop the per-spawn hops, the `.die` picks and the hop-again.
   - Regenerate. `lint-cards` must be clean of straight-walk-in on bm-antnormi and bm-antnormi-pali.

After fixes 1 and 3, the twin needs one C++ run and one rows run again.
