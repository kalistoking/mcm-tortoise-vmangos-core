# Review: the round-1 card fixes (e65a8c6da..e9b9a3aca)

Verdict: **NO-GO as delivered, GO after this commit's fixes.** Two of the delivered changes would have gone red, or read as
"cannot judge", on both worlds for reasons in the core, not in the module. Both are fixed here, together with a third
that could pick the wrong unit. The other items match the C++ timing they cite. The 8 green cards are byte-identical to
e65a8c6da. No card has an `expect_fail` key (the word is only in the world note).

## Findings

1. **lk-champion-wipe, step Raise (R7). Wrong mechanism. Fixed.** The builder's clause expected a raise of the dead
   Apprentice (`hp+ 61203` or `seen 61203 hp` within 2.5 s). The champion's check calls `Respawn()` on a dead Apprentice
   (`in:1059-1080`). `Creature::Respawn` calls `RemoveCorpse` first (`Creature.cpp:2322`, which sets DEAD). A dead-despawn
   temporary summon is then unsummoned (`TemporarySummon.cpp:92-98`), so the Apprentice is removed and never raised.
   - The rows' RESPAWN_CREATURE (71, in place 0) goes through the same `Respawn()`.
   - Round-1 wire, out of combat:
     - w2-20261129-165748: `gone` 2.0 s after the death.
     - w1-20261129-165910: `gone` 2.9 s and 2.9 s after the death.
     - Neither has a health line or a create in between.
   - In combat, the corpse went by its own decay at 4.6-4.8 s (round-1 lk-champion-wipe, both worlds).
   - The step now reads:
     - Premise: no attack start of the champion or an Apprentice for 10 s.
     - `gone 61203` within 4 s of the kill line.
     - A forbid on `hp+ 61203` / `seen 61203 hp` within 7 s.
   - The header, SHEET R7, D7 and the card-table row are updated to match.
2. **lk-grizikil, step Leash (Z7). The new read could never come. Fixed.**
   - The wire writes health lines only for units within 60 yd (`wire.rs` NEAR). The heal to full happens while One is
     95 yd off, so it updates the stored value silently.
   - Grizikil stays in view (round 1 has no `gone 61224`), so the hop back makes no new create either.
   - `hp+`/`seen ... 248901/248901` therefore had no line to match.
   - Now: One picks him and Lua reads `gri=full` (UnitHealth = UnitHealthMax, with a name check).
3. **lk-trash-grellkin, step Shield (T8). The wait could take the wrong Channeler. Fixed.**
   - Both Channelers (`..2747fb`, `..274821`) cast Grellfire 0.2-2 s apart in round 1. The bare `spell 57089 by 61197 hit` could match the one not being pushed.
   - The wait also ran from before the 70 % push, so it could match a hit long before the crossing.
   - Now:
     - The push goes to 55 % with 1000 hits, which stops at 52 %.
     - The wait starts at the push's end mark. It is pinned to `0xf13000ef0d2747fb`'s Grellfire hit, within 45 s.
     - One 3000 hit then crosses 50 %.
   - Premises:
     - The crossing hits land on `..2747fb`.
     - No Grellfire or Heal start of his between that hit and the crossing (each would refuse the shield while `shielded` is already set, `in:1016-1020`).
   - The stray run of spaces in the generator line is gone.
4. **lk-blackwald (B4, B6). Sound. One cosmetic fix.**
   - The second Boon at 21-35.5 s after the first is explained by the C++: due at +22, cast at the first update free of the 10 s Empowered Soul channel and a Reaver Storm. Worst case is about +33.
   - Round 1: +30.95 (w2) and +27.07 (w1).
   - B6's `target <helper> -> player` lines are in both round-1 wires.
   - The step text said 45 s for a 58 s hold. It now says 58 s.
5. **lk-trash-shadowbane. Sound.**
   - The wait matches only the Alpha (`..2747aa`) and covers his about 51 s leg.
   - Per-member anchors on each member's own attack start. Round-1 timings fit every window.
6. **Checked and fine:**
   - Grizikil Z4: window 29-35.5, worst case a+34.4; the hold reaches 35.5.
   - lk-trash-phantoms-hall: the per-guid Curse matches one per world.
   - The pull_step trash steps and lk-araxxna Q5.
   - near_premise and the raid convert: as in uk_cards.py.
   - lk-loot: corpse hops per boss.
   - lk-blackwald-restart: the hop to the champion before the kill.
   - The Setups play like a player: GM only for hops and fallback hits, no `.aoedamage`.

## Open risks

- **R7 as a module defect (for the maintainer).** The champion's check reads as a raise of a dead Apprentice. In the core it can
  only remove one, on C++ and rows alike. The card now asserts what both actually do, removal and no raise. If a raise is
  the intent, the module needs a re-summon instead of `Respawn()`. That is a module decision, not a card one.
- lk-trash-grellkin Shield: a Resisted Grellfire does not end the wait (the text pins `hit`). In 45 s there are two or three casts. If
  all of them miss, the wait stops the timeline. A Heal or Grellfire start before the crossing gives "cannot judge", not a red.
- lk-trash-shadowbane: the stealthed Ambusher's attack start may not reach the client. That member's step then reads "cannot judge".
- lk-araxxna: Crawler, Darkfang and Leaper trash share the spider entries. A stray pull near the queen could add lines. None seen in round 1.
- lk-blackwald-restart still needs the runner's relog fix to run through.

## Checks (this commit)

- `python test-cases/Lower-Karazhan-Halls/lk_cards.py --check`: up to date, 21 cards.
- `trt.exe lint-cards test-cases/Lower-Karazhan-Halls` (dist trt-0.2.1-5c46fece7-b36bf6d4f5): no lk- card line. The only errors left are in the old a14* cards.
- `trt.exe play <card> --dry`: rc 0 on all 21 lk- cards.
- Since e65a8c6da, 13 card.toml changed and the 8 green cards are unchanged. No CR and no new TAB in the diff (the TABs in lk_floor.tsv are its format).
