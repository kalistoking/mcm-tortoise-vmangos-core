# Lead-faction review: BRD, SFK, z6, Uldaman, Zul'Farrak, Maraudon

The rule under review: the lead follows the faction of the content (One or Pali for Alliance content, Orko or Rogo for
Horde content; a Horde lead plays alone), `card-format.md` line 30. Reviewed as built on the merge of the two card
branches (958a2c3a6: the BRD/SFK/z6 branch with the Uldaman/Zul'Farrak/Maraudon branch merged in). Cites name that
commit's files unless they say otherwise; the flat z6 cards and their generator live in the trt repo.

## Verdicts (as built)

| Card | Lead | Verdict | Findings |
|---|---|---|---|
| brd-kharan | One | NO-GO | 1 |
| brd-kharan-horde | Orko | GO | - |
| brd-emperor | One | NO-GO | 2 |
| sfk-prisoners | One | GO (minor) | 3, 4 |
| sfk-prisoners-adamant | Orko | GO (minor) | 5 |
| z6, z6c | One | NO-GO | 6, 7, 8 |
| z6-peon, z6c-peon | Orko | NO-GO | 8, 9 |
| uld-lost-dwarves | Orko | NO-GO | 10, 11, 12, 13 |
| zf-tablet | Orko | GO | - |
| ma-vines | One | GO (minor) | 14 |
| ma-theradras | One | GO (minor) | 15 |

## Findings and fixes

1. **brd-kharan clears only 4342.** `Blackrock-Depths/brd_cards.py:2081` `setup={"quests_absent": [4342]}`. The
   Horde card (`:2090`) runs the same Kharan menus on quest 4001; a One left with 4001 by an earlier run (before the
   split One played both) sees Kharan's menus by the wrong quest (KH1, `SHEET.md:251`).
   Fix: `quests_absent = [4342, 4001]`; the header says why.
2. **brd-emperor leaves 4003 as it finds it.** `brd_cards.py:1695` `setup={"quests_rewarded": [4362]}`. EM6
   (`SHEET.md:207`) swaps Moira when every player has 4362 or 4003 rewarded, so the "without" read is not clean on a
   One that holds 4003 from earlier runs; the step text named only 4362.
   Fix: `{"quests_rewarded": [4362], "quests_absent": [4003]}`; header and step text say "One does not have 4362
   rewarded" and why 4003 is cleared; SHEET lead-faction lines follow.
3. **sfk-prisoners premise text is stale.** `Shadowfang-Keep/sfk_cards.py:615` "and Ashcrombe is his side's
   prisoner" without the reason. Fix: the premise reads "Ashcrombe (faction 12, Stormwind) is his side's prisoner and
   talks to him".
4. **SFK SHEET still describes the old one-card plan.** `Shadowfang-Keep/SHEET.md:404` (`.modify faction 35`),
   `:417` (the "instance 2" Adamant step), `:693` (P8 note: Adamant set to faction 35 by GM). Fix: the plan for
   sfk-prisoners drops both, a plan block and a 5.1 table row for sfk-prisoners-adamant are added, the P8 note is
   corrected.
5. **sfk-prisoners-adamant: a stray GM pick.** `sfk_cards.py:712` `gm_pick(ADA)` after the Setup's hop picks Adamant
   with no read behind it. Fix: removed. (The Setup's `kill_adds` picks by name, so Ashcrombe is not hit.)
6. **z6 header is dishonest about Grark.** `_general/_world/z6/card.toml:24-25` says the Shackles take their target
   "whatever One's faction". Grark Lorkrub 9520 is faction 29 (Orgrimmar), hostile to the Alliance only: only an
   Alliance lead can bring him to 25 %, which is why One leads. Fix: the header says so, and that his quests 4121 /
   4122 are Horde and not held (the Shackles come by `.additem`).
7. **z6 carries a hand-edit note naming the trt repo.** `z6/card.toml:3` "Hand edit (lead-faction rule ...)". Fix:
   gone; the card is generated again (8).
8. **The generator did not reproduce the cards.** trt `scripts/hook_rows_cards.py` still emitted Krok 3 inside z6 and
   had no folder-card output, so z6, z6c, z6-peon and z6c-peon were hand-made. Fix: Krok 3 moved into its own
   `peon_steps`, a spec list writes the four fork folder cards (`--cases <core>/test-cases`), `--check` compares
   without writing; the flat z6/z6c follow. No flat peon card exists: the flat format cannot name Orko.
9. **z6-peon reads its world as a premise.** `_general/_world/z6-peon/card.toml:57` mark `ai` "his premise". Fix:
   the world read is the control step "World (control)" (mod_zone_durotar), as the other generated pairs do.
10. **uld-lost-dwarves' clean-up kills Eric and Olaf.** `Uldaman/uld_cards.py:1428` `clean_around(nm)` keeps only
    Baelog; Eric 6907 and Olaf 6908 are faction 122, hostile to Orko, and die to GM hits before their steps.
    Fix: `kill_around` takes a tuple of names (a single name keeps the old Lua byte for byte, so the other Uldaman
    cards do not change); the clean-up keeps all three, 40 ticks.
11. **The hop lands inside Baelog's reach.** `uld_cards.py:1429` `.go xyz -350.0 120.0`, about 3.6 yd from Baelog
    (-353.0, 117.2) and 8.4 yd from Eric. Fix: under GM the lead walks to (-343.5, 121.0), about 10 yd from Baelog,
    15 from Eric, 17.5 from Olaf, then `.gm off`.
12. **Eric's own step cannot work.** Eric stands 5.6 yd from Baelog with the same faction template, so Baelog's pull
    calls him in (`Creature::CallAssistance`, 10 yd, 1.5 s); a separate Eric step finds him already fighting or dead.
    Fix: one step "Baelog and Eric": pull Baelog, wait for Eric's attack line, a GM pull of Eric only as the fallback
    (Lua prints `eric joined=assist|pulled`), LD3 Rushing Charge read between the pull and mark `ej`. The header and
    SHEET (LD3 row, section 6, plan row) say so and why `.god on` (two dwarves at once).
13. **Uldaman SHEET keeps the old faction fallback.** `Uldaman/SHEET.md:703` "each dwarf turns hostile by `.modify
    faction 14`". Fix: rewritten to the Orko plan.
14. **ma-vines cites the wrong quest.** `Maraudon/SHEET.md:240` VV5 reads `qlog 7029 1/8`; One's quest
    is 7041, the Alliance form (7029 is the Horde one). Fix: VV5 cites 7041 and `qlog 7041 1/8`; the review row `:877` "7029 by `.quest add`" is
    marked superseded.
15. **ma-theradras cites both quests.** `Maraudon/SHEET.md:301` TD8 "7064 / 7065"; One plays the Alliance quest
    only. Fix: TD8 cites 7065.

zf-tablet and brd-kharan-horde: no finding (Orko alone, Horde quests 2936 and 4001; no faction change).

## Checks after the fixes

- `trt lint-cards`: 0 errors on all 13 cards (warnings left: the z6 / peon premise-flag warnings and zf-tablet's
  setup-share warning, both present before the review).
- `trt play --dry --cases test-cases`: ok for all 13 cards.
- `--check` passes on brd_cards.py, sfk_cards.py, uld_cards.py, zf_cards.py, ma_cards.py and the trt hook rows
  generator (flat and `--cases`).
- All changed files are LF.

## Rerun list

brd-kharan, brd-kharan-horde, brd-emperor, sfk-prisoners, sfk-prisoners-adamant, z6, z6c, z6-peon, z6c-peon,
uld-lost-dwarves, zf-tablet, ma-vines, ma-theradras.

## LF1 round 1 (2026-11-10): the z6 family

Runs: `tortoise-runs/w1-20261110-132316` (rows) and `w2-20261110-132316` (C++). Each card ran on both worlds; the run on
the other mode is "nelze posoudit" by design (each card's world check). Three of the four reds have one cause: the batch
plays z6 and then z6c (z6-peon and then z6c-peon) on the same world minutes apart, and the first run leaves its subject
changed for the second. The C++ itself works: z6 on w2 (the module loaded, judged only by its world check) got the bear
credit (`z1 q1 credit=1` 13:23:54), one Eranikus (`...a166b` 13:25:13), and z6-peon on w2 got the peon credit
(`z3 q1 credit=1` 13:30:25, `.list auras` showed 17743 at 13:30:15).

1. **z6 rows, Krok 4 shot (`w1/z6/shots/02-eran.png`).** Cause: `.go xyz 7881.7 -2651.2 493.3` is the rift point itself,
   over the lake: One fell from 493.3 to 450.6 (track.log 13:25:02-13:25:04, "UndwaterLoop" ambience) and faced an
   Eranikus straight above him ("turned -92 deg (0.0 yd) ... arm clipped, rise clamped", trt.log 13:25:12). Fix: the
   watch spot is Remulos's own stand at the rift (script_waypoint 11832 points 13-24, 7928.52 -2625.95 492.448): land,
   53 yd from the rift point, at Eranikus's height; then `face`, then `CameraZoomOut(10)` right before the shot.
2. **z6c C++, Krok 1: no quest credit.** Cause: a leftover. z6 on w2 trapped the bear (spawn 37191, guid ...9147) at
   13:23:49; z6c found the same unit still Captured: wire "seen 11836 ... [0xf130000874009147]" 13:26:02, `.npc aiinfo`
   "Npc Entry 11836 ... FollowerAI. Player 63 State=0x1" 13:26:22. 9439 (TARGET_UNIT_SCRIPT_NEAR_CASTER, 2164 only) found
   no Rabid bear: "cast failed 9439 reason 0x17" (SPELL_FAILED_DONT_REPORT) 13:26:27, no credit, no follow; the name
   clause passed on the old capture. A capture lasts 180 s (darkshore.cpp `Captured_Timer`). Fix: Setup kills and
   respawns the selected bear (`.die`, `.respawn`: Creature::Respawn brings back spawn entry 2164,
   FollowerAI::JustRespawned clears the follow), hops beside it again, and a new premise reads
   "AI-Information for Npc Entry 2164" before the trap.
3. **z6c C++, Krok 4: two Eranikus.** Cause: a leftover, not a double summon and not a double count. The two
   "seen 15491" are two guids: `...a166b` (z6's, summoned 13:25:13, 10 min TEMPSUMMON_TIMED_OR_DEAD_DESPAWN,
   moonglade.cpp `EffectDummyCreature_conjure_rift`) at 13:27:40 when One arrived, and `...a166c`, z6c's own, at
   13:27:48. No module defect. Fix: Setup first goes to the watch spot and unsummons any Eranikus there (`.die`, then
   `.respawn` on the corpse: RemoveCorpse sets DEAD and a TIMED_OR_DEAD summon unsummons, TemporarySummon.cpp; the rows
   summon the same type), a premise reads `z4 before=none`, and only then Remulos casts (the watch spot is 418 yd from
   him, out of sight).
4. **z6-peon rows and z6c-peon C++, Krok 3: no sleep aura.**
   - C++ (w2): a leftover again. z6-peon whacked peon 7376 (guid ...1cd0) at 13:30:20 (credit 1); z6c-peon found him 41 s
     later at the lumber pile, emote 234, `.list auras` "0 auras" (13:31:01). LazyPeonAI (durotar.cpp) keeps a woken
     peon working `WORKING_DURATION` 120 s, walks him home and only then casts 17743 again (MovementInform). The aura id
     is right (17743, read at 13:30:15 with 120 s max duration). Fix: Setup waits for the sleep (`.list auras` every
     5 s until 17743 answers, up to 160 s, read from CHAT_MSG_SYSTEM; no wait when `.npc aiinfo` names no LazyPeonAI),
     then hops beside the peon again (Awaken Peon is combat range, home is 5 yd from the pile). Card timeout 240 -> 420 s.
   - Rows (w1): **z6-peon cannot be green on rows as d6 stands. A rows defect, not a card bug.** `.list auras`
     "0 auras", credit 0: nothing casts 17743 module off (creature_template.auras of 10556 is NULL), so condition
     9420004 is never true. Green needs the owner's commented `UPDATE creature_template SET auras = '17743' WHERE
     entry = 10556` (`20261020190500_world.sql`) or another rows sleep. The card header says so. `expect_fail` named
     only `i1`, so on the PC's rows world w1 the fail was not declared: it now names `i1` and `w1`.

Generator: trt `scripts/hook_rows_cards.py`; `--check` passes flat and `--cases`. `trt lint-cards` on the four z6 cards:
0 errors (the 26 warnings are the premise-flag warnings as before; `_general/_world`'s 11 errors are ac1, ac1-diag, b50
and b92, untouched). `trt play --dry` ok on all four. LF.

**Round 2 must show:** z6 and z6c may run right after each other on one world, in either order.
- z6 on w1 and z6c on w2 PASSED: Step 1 "AI-Information for Npc Entry 2164" before the trap, `z1 q1 credit=1`,
  FOLLOW_MOTION_TYPE; Krok 4 `z4 before=none`, exactly one "seen 15491" (one guid), and `02-eran.png` showing Eranikus
  over the lake from the shore (his eyes).
- z6c-peon on w2 PASSED: 17743 at `pa`, `z3 q1 credit=1`, even when z6-peon whacked the peon just before (the wait
  shows in lua.log/chat as repeated `.list auras` until 17743).
- z6-peon on w1: Step 3 `FAILED (expected)`, exit 5 (the rows defect, declared), until the owner decides the
  auras UPDATE.
