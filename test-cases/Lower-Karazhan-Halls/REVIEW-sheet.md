# Lower Karazhan Halls SHEET: review

Opus 5.5, 2026-11-28. Reviewed: `test-cases/Lower-Karazhan-Halls/SHEET.md` at af14ceaa4 (branch `cards/lkh-sheet`) against fork/1181dev
cf588ef5a (`modules/mod-lower-karazhan-halls/`, `sql/d6/lower_karazhan_halls_as_rows.sql`, `_restore.sql`, `src/game` headers), the old
cards a14, a14c, a14i3, a14ra, a14rb, the gaps checklist and the Upper Karazhan SHEET (786e2db37). Read-only: no DB, no lab, no run.
Every fix below is applied in the SHEET in the same commit.

**Verdict: GO** (after the fixes below; no finding blocks the card build or needs the core).

## What was checked

1. Every mechanic has a row: each boss, the champion and his Apprentices, the instance script and the 19 trash AIs were read line by
   line; every timer, yell, summon, gate and slot is a row. Two behaviours had no D (S8, S9). 8.1 maps every M row to a card.
2. Citations: about 120 were opened (`bq`, `bb`, `bh`, `bz` all; `bm` 20-563; `in` 8-1181; `sai`; `h`; `MAP.tsv`, `INDEX.md`). Most are
   right; the wrong ones are S3.
3. The D classes against an own C++-vs-rows diff of every event of `ra`: S6, S7, S8 changed or added.
4. Module defects 1-5 are real C++ behaviour (read in the source), not card wishes; two more found (S9, S10).
5. R items against the core's `ScriptMgr.h`, `Conditions.h`, `CreatureEventAI.h` / `.cpp` at cf588ef5a (what `scripts/rows_lint.py`
   reads): every form exists; R4's form was wrong (S11). "No core item" holds; K1 is dropped.
6. Card plan: every timer window (35 rows) is the C++ timer +1.5 s / -1 s; spells are read by `start` only for cast spells (no `start` of
   57074, 57078, 57098, 8216, 2565 or 12493); no `.aoedamage`; no eyes clause; "alone on the world" only on lk-blackwald-restart with
   its state named (the restart); a lead line (One, Alliance, 4.1) on every card; single mode-agnostic cards with per-world
   `expect_fail` naming an R item or a module defect; **WINLIMIT** tagged; Two only on lk-moroes (Glittering Dust's second), Pali only on
   lk-trash-grellkin (Drain Mana's mana user). One clause mapping fixed (S12).
7. The id range 5320101-5320299: no hit in fork/1181dev `sql/`, `modules/`, `src/` (`git grep` at cf588ef5a), none in trt HEAD,
   none on fork `tc/cards-new-way` or any `cards/*` branch other than this SHEET; no `rows/*` branch exists. Free.
8. DECISIONS: the defaults are sane; DECISION 2 and 3 widened, DECISION 7 added (S6, S7, S9, S10). The counts match the body after the
   changes (106 rows: M 83, E 20, U 3; D 25; cards 21).

## Findings

- **S1** 1.1 and the intro said "twenty trash AIs" and "313 in all". The trash entries are 61191-61211 without 61203 / 61204: nineteen
  AIs, 290 spawns on map 532 in `b:creature`. Fixed (intro, 1.1).
- **S2** The header said the D-numbers are in 1.16; the D table is 1.15. Fixed.
- **S3** Wrong line citations, fixed: Moroes's half block (M10 `bm:382`, `bm:388-395`; M11 `bm:401-410`; M12 `bm:412-418`; M13
  `bm:420-426`; M14 and D3 the kick calls `bm:386` / `bm:399`); the gossip flag `bm:369-375` (M16, D12); the owner’s-cut options
  `bm:546-556` (M17, module defect 3); the champion's Reaver Storm `in:1116-1122`, Scream `in:1124-1130`, Hamstring `in:1132-1138`,
  death `in:1064-1068`, the Apprentice check `in:1070-1111` (R2-R4, R6, R7, D7); Soul Exchange `in:1170-1178` (D20); the egg's 20 s
  set at `bq:140` (D6); `EnterEvadeIfOutOfCombatArea` `sai:294-342`.
- **S4** Q6 called condition 116 "the source alive"; it is type 46 flags 0, the target alive (the egg itself, the START_SCRIPT target;
  6.5 already said so). Fixed.
- **S5** Z7 put the leash point "63 yd off at the Primalist's spawn". a14 Krok 2 moves One 95 yd, to a Grellkin spawn (2574363,
  `.go xyz -10892.8 -2025.1 92.2`); 63 yd was its failed first attempt. Fixed.
- **S6** D3 was "rows cannot exactly" while R3 claimed an exact form; the R3 form given (one event setting its own next wait) does not
  carry the running wait over the half. The exact form exists: at the half event, SET_EVENT_TIMER mode 1 STORE 6122506's remaining
  ms into an instance slot, then mode 2 ARM 6122507 from it (6122506 is frozen in phase 1, `ceai:2092`). D3 is **rows wrong, low**; R3
  rewritten; DECISION 3 names the form. "rows cannot" count 1 -> 0.
- **S7** D15 (the 500 ms EventAI tick against the C++'s every-update retry) was "equal". The core has EFLAG_PRECISE 0x80 and
  EFLAG_RETRY_KEEP_WAIT 0x8000 (`ceai.h:131`, `ceai.h:140`), which reproduce the C++ `if (t < diff) { if (cast OK) t = repeat; }`
  exactly; the rule is rows equal the C++, and Upper Karazhan classed the same thing rows wrong (its D13 / R10). D15 -> **rows wrong,
  trivial**, **R12** (0x80 on every timer row, 0x8000 where 0x08), DECISION 7 (default R12, alternative accept). Lesson 2 in 1.16 now
  says so.
- **S8** Missing D: Alpha Presence. The C++ re-casts 57078 in Reset, which ScriptedAI::EnterEvadeMode calls right after
  RemoveAurasAtReset (`in:242-248`, `sai:88-105`): the Alpha walks home with the aura. The rows re-cast it at reached-home (6119111).
  Added **D25** (rows wrong, trivial) and **R13** (an evade row casting 57078; CEAI runs evade events after the auras are removed).
- **S9** Missing module defect: CheckAppretinces returns at once when either Apprentice is gone (`in:1075-1076`); a
  TEMPSUMMON_DEAD_DESPAWN Apprentice is unsummoned when its corpse despawns, so after that neither is raised or re-followed again.
  Added **module defect 6** (low), R7 told to copy the early return unless the defect is fixed first, R7 and D7 text qualified.
  lk-champion-wipe is not affected (it reads at w+15, while the corpse stands).
- **S10** Missing module defect: the Darkfang's and the Ambusher's Reset re-cast Stealth only `if (HasAura(8216))` (`in:608-609`,
  `in:813-814`), an inverted test that never runs (Reset follows the aura removal). Dead code, no parity effect (the 2 s re-stealth
  timer is the live path). Added **module defect 7** (trivial).
- **S11** R4's form could not work: a hatched spider's summoner is its egg (the C++ DoSpawnCreature in the egg's JustDied, `bq:163`;
  the rows' 3000831-33 also summon from the egg), and the egg corpse goes 2 s later, so "the summoner's entry is 61221" never holds.
  R4 now marks every hatched spider with SET_OBJECT_DATA 114 in 3000834 and guards the evade DESPAWN with CONDITION_OBJECT_DATA 71.
  R5 can use the same mark (Blackwald's helpers run 3000834 too) or CONDITION_SOURCE_ENTRY 16 with CONDITION_FLAG_SWAP_TARGETS on the
  summoner. Both conditions exist, so **K1 is dropped**; "no core item" holds.
- **S12** a14 Krok 3's "no evade" clause was mapped to M16 (the evade itself). It guards the map-532 120 yd leash branch mid-fight (M18
  / D21). Mapped to lk-moroes-half, which now reads slot 4 still 1 at q+50.

## Count changes

- D 24 -> 25 (D25 added). Rows wrong 8 -> 11 (D3, D15, D25 in); rows cannot 1 -> 0; module wrong 3; equal 12 -> 11 (D15 out).
- R items R1-R11 -> R1-R13 (R12 the clock, R13 Alpha Presence); R3, R4, R5, R7 rewritten. K1 dropped.
- Module defects 5 -> 7 (low 2 -> 3, trivial 2 -> 3, doc 1).
- DECISIONS 6 -> 7 (DECISION 7, the clock); DECISION 2 and 3 widened.
- Mechanic rows 106 (M 83, E 20, U 3), cards 21, open checks 11: unchanged.

## For the core

Nothing. Every R form uses a command, target type, condition, event or flag already in fork/1181dev cf588ef5a.
