# Review: the lk- cards read the fixed rows and module

Reviewed: `git diff 4a76f7553 aab450712` (lk_cards.py, its 21 cards, SHEET.md) against the list in
`Claude outputs/d6-wip/lk-rows/GO-review.md` ("Cards"), the package's README.md and `update/20261129160000_world.sql`
(rows/lk-rows), and `modules/mod-lower-karazhan-halls/src` on fork `fix/lkh-core` 4fe7fda57.

**GO** after the fixes below (one NO-GO item found and fixed in the generator).

## Findings

1. **NO-GO, fixed: lk-moroes M9 could not pass on either world.** The clause read `aura+ 61225 9617` on the wire within
   1.5 s of a `.unaura 9617`. The GM line is a world-thread packet (`CMSG_MESSAGECHAT` is PACKET_PROCESS_WORLD, and a GM's
   chat is never async, `WorldSession.cpp:311-313`). It runs in `World::UpdateSessions` before `sMapMgr.Update`
   (`World.cpp:2738`, `World.cpp:2773`). In that map update Moroes's update re-adds the aura before `SendObjectUpdates`
   (`Map.cpp:1261-1264`). The C++ does it in UpdateAI (`boss_moroes.cpp:103-106` on the fix). The rows do it in event 5320104
   (type 27, precise, in combat). The aura field goes 9617 -> 0 -> 9617 inside one update (`SpellAuras.cpp:301-303`), so
   the client never sees it change. The wire tap diffs holders per spell id (`wire.rs` `diff`), so it writes neither
   `aura-` nor `aura+`: red on both worlds. b292c6 Krok 6.1 found the same.
   - The fix reads the server instead. One Lua frame says `.unaura 9617` and `.list auras` together. Both packets are
     handled in the same `UpdateSessions`, so that list names no 9617: a premise, proving the GM line hit Moroes.
   - A second `.list auras` 1.2 s later must name `id: 9617 eff: `. Both worlds put the aura back at the next update, in
     combat, so the reading is the same on w1 and w2.
   - If the two packets ever split across two updates, the first list names 9617 and the premise fails: the card cannot
     judge, it does not go red.
   - SHEET M9's check text says this. The card title and header now say M4-M9, with D13.
2. **OK: the removed expect_fails are fixed on both worlds.**
   - lk-leaper Alone (R1): rows 6120910 now target 35 with select flag 2, which is the C++ `ATTACKING_TARGET_FARTHEST,
     SELECT_FLAG_PLAYER` (in:731).
   - lk-araxxna-eggs Early (R6): 3000830 delays 20000 ms with 0x200|0x4000. Evade (R4): 6122103 steps 2-4 despawn 61206,
     61207 and 61209 when they carry the 3000834 mark. The C++ despawns her summon list.
   - lk-blackwald-wipe Evade (R5): 6122203 does the same over the four helper entries.
   - lk-champion-wipe Wipe (R7): see finding 4.
   - lk-blackwald-restart Apprentices:
     - On w2, `Creature::LoadFromDB` sets DEAD (`Creature.cpp:1926-1928`) before `AddToWorld` calls OnCreatureCreate
       (`Creature.cpp:278`), and the fixed OnCreatureCreate breaks out for a dead champion.
     - On w1, 6120410 carries condition 1000 (alive).
3. **Fixed: stale lk-leaper quotes.** The builder changed the header but left both step clauses and the step comment saying
   the rows leap at "a random player out of melee" (the line's rows). They now say the farthest player, on both worlds.
4. **OK: lk-champion-wipe's raise window.**
   - On the C++, Reset at the evade sets `m_ApprenticeCheck` to 5 s. It counts only out of combat, and the walk home is
     out of combat. The first check at evade+5 calls Respawn, which takes effect at the next update. On the rows, evade
     row 5320101 arms 5320103 with 5000 ms (precise), whose RESPAWN_CREATURE runs under 738.
   - The evade comes with `.die`, about wp+0.2. So the `hp+ 61203` line lands at about wp+5.3 on both worlds.
   - The marks: `trtW` is stamped after die_acts' 1 s wait (about wp+1.05). `wa` = trtW+2..2.5 (wp+3.1..3.6) and `wb` =
     trtW+8..8.5 (wp+9.1..9.6). That leaves 1.7 s of margin below the line and 3.5 s above it.
   - The old `up_acts(14)` became the 8 s hold plus `up_acts(6)`. The revive moves about 0.5 s later (wp+15.5). Only `rb`
     and its 4 s `appr=yes` read move with it, and the Apprentices follow again a second after the raise. Nothing else
     moves.
5. **OK: the other text changes.**
   - lk-moroes-end M16: 6122503 step 2 sets the gossip flag at the evade, and the C++ sets it at its first update out of
     combat. lk-moroes-half: 6122509 steps 1-2 carry the kick wait over the half (R3). lk-leaper's header is correct.
   - Every other card's diff is the release line only (dist trt-0.2.1-5c46fece7-b36bf6d4f5).
6. **Fixed: SHEET.**
   - The counts are true: M 84 / E 19 / U 3, counted from the class column.
   - D12, D13, R7 and 7.1 are true.
   - Section 5 said "R1, R4-R8 and the module defects are fixed". The cards' expect_fails were R1, R4-R7, R10 and module
     defect 1, so it now says that.
   - 1.15 gets one line: the D table's Rows column is the line's rows, and the package makes D1-D8, D12-D15 and D25 equal.
     Without that line, D1 and D4-D8 still read "rows wrong".
7. **R14 (the Stealth 2 s into the evade, Darkfang 61207 / Ambusher 61193): no card reads it. Not built.**
   - The only natural read is a wipe step: `aura+ <entry> 8216` at wp+1.5..wp+3.5. The timing is clear on both worlds:
     the C++ fires at evade+2.0 (in:609-620 / in:813-822 on the fix), and evade rows 5320106 / 5320108 arm a precise 2000 ms
     timer.
   - The observer cannot see it, though. After a wipe One is dead.
     - The Stealth apply first sets VISIBILITY_GROUP_NO_DETECT, which hides the unit from every player, and then STEALTH
       (`SpellAuras.cpp:3580-3584`, `Unit.cpp:7128-7130`).
     - A dead player detects nothing (`Unit.cpp:7047-7049`), so he keeps only what is still on his visible list
       (`Unit.cpp:7141-7142`), and the unit has just left that list.
     - So the client gets the unit's destroy, not the aura line.
   - To see it, One would have to be revived and in GM within 2 s of his death, in the middle of the pack's evade. That is
     a new and untried form, and the trash cards have no wipe step to hang it on.
   - The spawn Stealth stays read on both worlds (T5 / T17 premises, `8216 [` on the create lines). Before the package the
     rows differed only on the walk home, and no card sees that walk.

## Checks (after the fixes)

- `python test-cases/Lower-Karazhan-Halls/lk_cards.py --check`: up to date, 21 cards.
- `trt.exe lint-cards test-cases/Lower-Karazhan-Halls` (dist trt-0.2.1-5c46fece7-b36bf6d4f5): 0 lines for any lk- card.
  The 10 errors and 4 warnings are the old a14 / a14c / a14i3 / a14ra / a14rb cards.
- `trt.exe play --dry <dir>`: rc 0 on all 21 lk- cards.
- No CR and no TAB in the changed files.

## Left

- lk-moroes M9's first `.list auras` premise relies on the two chat packets of one Lua frame being handled in one server
  update. The first run shows whether that holds. If the premise fails often, the read needs another form (no card
  change is needed for a red).
- R14 is not read (finding 7).
