# Upper Karazhan Halls card fix round 4: review (cards/ukh-fix1 on 26ec5bacd), 2026-11-29

**Verdict: GO.** The S13 edit is right as it stands. The pieces card is fixed in `uk_cards.py` and the cards are regenerated:
`--check` is up to date, `trt lint-cards` passes the 27 uk cards clean, and `trt play <id> --dry` returns rc 0 on all 27
(dist `trt-0.2.1-cd676f680-b36bf6d4f5`). Release: `dist\trt-0.2.1-cd676f680-b36bf6d4f5`.

Read against:
- the diagnosis `<wow>\scratch\uk-w1-r3-reds.md`, sections 2 and 3;
- the runs w1-20261129-050343 (uk-sanv-feedback), w1-20261129-044313 and w2-20261129-033425 (uk-council-pieces),
  w1-20261129-045242 and w2-20261129-034355 (uk-council-rook-dead);
- the module at `<wow>\scratch\wt-core-uk` e86532cc0 (`boss_kings_council.cpp`, the Rook at l.166-250);
- the bot command `.bot role` in `<wow>\scratch\TortoiseBots-tw-mainmerge-c8f0b4ad\commands\Party.cpp` (l.860-930);
- the runner's judge at trt main cd676f680 (`crates/trt/src/testrun/judge.rs`: `anchored`, `window`, `MARK_LEAD_MS`, `ANCHOR_TICK_MS`)
  and `card.rs` (`BotRole::bot_word`).

The card.toml diff against 26ec5bacd: four cards change. They are uk-sanv-feedback (S13), uk-council-pieces (the place read, C14,
the role line, the notes), and uk-council-rook-dead and uk-kruul, where only the dead role line and its 0.5 s wait go. The other 23
cards are unchanged.

## 1. uk-sanv-feedback, Death S13: the forbid anchored on his death line. Right, no change.

- **The runner's semantics.** With `anchor_on`, `window()` takes its start from `anchored()`. That is the first wire line with
  `hp- 59981 0/`, looked for from `s4` (the Death step's own plain mark, so no lead) to the step's end. The window starts at
  that line's own time plus `anchor_plus = 0`.
  - `MARK_LEAD_MS` applies only to a window that starts `after` an `until` mark with no anchor, so it no longer applies.
  - `ANCHOR_TICK_MS` moves only an `expect` on another log than the anchor's, so it does not apply either.
  - The window is [death line, death line + 10 s], both ends inclusive (`logs::scan`).
  - It is not cut: the owner step is Death (`after = "s4"`), and `kz` = `kd` + 10 s with `kd` at or after the death line.
- **A draenei in or after the death tick is still caught.** The server sends the whole tick with one stamp. In the w1 run, the death
  line, the three `gone 59973` lines and the auras are all at 05:08:00.075. The scan compares times, not line order, so a create in
  that tick counts even if it is logged before the death line.
- **The legal one is not caught.** The create at 05:07:58.840 (`seen 59976 hp 82014/82014`) is 1.235 s before the window opens. No
  `seen 5997[5-9]` comes in 05:08:00.075-05:08:10.075, so on that run's logs the clause passes.
- The text `hp- 59981 0/` cannot match a health line that is not zero (`10/` has no space before the `0`).

## 2. uk-council-pieces: Mago's place, C14, and the role line

### What the logs show (both worlds, the same chain; w2 is the C++)

| | w1 (rows) | w2 (C++) |
|---|---|---|
| a = the Rook's attack start | 04:44:30.045 | 03:35:44.734 |
| a+11 Bash at One | **Miss** on `player` (41.067) | hit, `aura+ player 51219` (55.863) |
| Mago's create (lands) | a+18.1, -11080.3 -1904.0 | a+18.1, -11080.6 -1901.5 |
| Advance at Mago, then `attack start by 59970 on player-` | a+20.0 | a+20.0 |
| Bashes at Mago | a+22 hit (stun), a+33 hit | a+22 Miss, a+33 hit |
| Mago's Blink 1953 | a+25.4, 3.3 s after the stun | a+34.3, 1.2 s after the stun |
| the Rook back on One | a+33.7 | a+33.8 |

- One walks to KC_FAR at a+2..a+4 and the Rook follows him (`move 59970 run to -11073.5 -1901.9`). So Mago lands about 5 yd past
  One and the Rook, 21 yd from KC_ONE. The Advance goes at him the moment it is due, while One still stands at KC_FAR.
- The charge makes Mago the Rook's victim on **both** modes, until One's hold takes the Rook back at about a+34. The C++ casts the Bash
  at `GetVictim()` (`DoCastSpellIfCan(m_creature->GetVictim(), SPELL_SHIELD_BASH)`), so the Bashes at a+22 and a+33 go at Mago. That
  is the C++ behaviour, not a rows defect.
- A stunned mage bot Blinks 20 yd, 1.2-3.3 s after the stun. The old mg1 read (a+30) came after the Blink on w1 (d=4.8) and before it
  on w2 (d=17.0). w2 was green by timing.

### Findings and fixes

1. **The diagnosis on C14 is wrong.** The w1 red "C14: One is stunned by it" is not caused by Mago. The a+11 Bash went at One, the
   victim then (the Advance is not due before a+20), and the server answered `spell 51219 by 59970 Miss on player`. A Bash can miss.
   The clause as written asked for a stun on every run, which the C++ does not guarantee.
   - **Fix:** the clause now passes on the stun aura on a hit, or on the server's miss-list line for the Bash on One. Those words
     are Miss, Resist, Dodge, Parry, Block, Evade, Immune, Deflect, Absorb and Reflect (`BASH_MISS`, after trt `wire.rs` `miss_word`).
     A target in that list gets none of the spell's effects.
   - It still fails on a hit with no stun, on a Bash that goes at anyone else, or on no outcome at all.
   - The `[` after `player ` keeps `player-<n>` (Mago) out.
   - No other clause of the step reads the Rook's target after the Advance:
     - C5 (the Curse) is the King's victim.
     - C3, C4, C9 and C19 are counts or start lines with any target.
     - The C15 forbid ends at a+19.
     - The C15 expect is the Advance itself.
2. **The place read moved to Mago's landing.** In the step, only C15 (the Advance at a player out of melee) depends on Mago's place, and
   only until the Advance. After it, the Rook stands on him by the C++. So the premise now reads at the moment that matters, not after.
   - **New helper `mago_landing`.** It does a `.gps` on Mago right after the "Mago beside One" wait and the NEAR read, before the stay
     (`join_acts(near=)`, `mago_far_join(landing=)`). The `.gps` comes at about a+20. The first Bash that can reach Mago is at a+22,
     and his Blink comes at least 1.2 s after a stun.
   - **The premise is now:** Mago more than 11.1 yd from KC_ONE (One's hold spot at the Rook) and within the Advance's 40 yd. Measured
     from his `.gps` coordinates, because One still stands beside him at that moment. The w1/w2 landings give 21.0 and 20.6 yd.
   - The Bishop band (8-20 yd) left this card. No clause of the pieces step reads the Bishop's range (the Silence is in
     uk-council-rook-dead).
   - After the read, One's selection goes back to the Rook (`pick`), because `.bot attack` follows it. This moves the stay, the attack
     order and One's walk back about 2.5 s later. The Advance does not depend on One's walk; on both worlds it went at a+20 with One
     still at KC_FAR.
   - The re-seat `until` the diagnosis proposed was not taken. It would re-seat Mago after the Advance has already gone, so it reads
     nothing C15 needs.
3. **The role line.** `.bot role Mago ranged` is dead: the server knows tank/healer/dps/clear. The runner's Parta step already sends
   `.bot role Mago dps` (`BotRole::Ranged.bot_word()` = "dps"). A live `.bot role` calls `ResetStrategies()` on the freshly logged-in bot.
   - **Fix:** `join_acts(role=None)` sends no role line, in `mago_far_join` (pieces, rook-dead) and in `kru_pull` (uk-kruul).
   - The bot's behaviour stays as it was on the green runs. Only the dead say and its 0.5 s wait go.
   - uk-kruul's `.bot strategy -cure Mago` still follows.
4. **uk-council-rook-dead is not broken.** It keeps `mago_place` (Bishop band and One's 11.1 yd) where it was, after the two walks back.
   Its premises guard the Silence, which is read near the Rook's death. Its only change is the dead role line.
5. SHEET C14's measure now says "One stunned on a hit (a miss-list line on One stands for it)". The comments, the docstrings and the
   card note now describe the chain as the logs show it.

## Open risks

- **uk-council-pieces timing.** The landing read has a margin of about 2-3 s before the earliest Blink. Mago landed at a+18.1 on both
  worlds. If his join is slower and he lands just before a Bash tick that already goes at him, a stun and Blink can come before the
  `.gps`. The premise then reads off and the card is nelze posoudit. It cannot go red from this.
- **uk-council-rook-dead has the same exposure.** The Advance (a+20) makes Mago the Rook's victim there too, so the a+22/a+33 Bashes and
  the Blink can come before its mg1 at a+30. It read ok on both worlds (16.8, 17.3). After a Blink into the pieces (about 5 yd from the
  Bishop) it would read off through the 8 yd lower bound, a nelze posoudit, not a red. Left as is because it is green on both worlds.
- **S13.** A legal draenei sent by a portal in the very tick of his death, before the despawn, would be stamped with the death line and
  caught. It is a one-tick edge, and it is the same on both modes. A `seen` line is also sent when a living draenei comes back into view;
  One stands still in the Death step.
- Not run on the lab (no lab or live runs in this round). The pieces change and C14 need their next w1/w2 runs.

## Round 2: uk-council-rook-dead, the Advance regroup (eff405065, fixed in cb6ea5bd5)

Verdict: **GO after cb6ea5bd5.** The red was nelze 2 (w1-20261130-020436: `uk mg1 off d=5.2 far=false`). The rows' Advance now goes
like the C++ (the delta sets CF_AI_CAST_PATH): at a+20 it charges the one player out of melee, Mago, and the knockback put him at
d=5.2, inside the band's lower bound.

1. **The builder's order is legal for either target.** `advance_regroup()` (`uk_cards.py`) waits for
   `spell 51220 by 59970 hit on player` after `nr`. That text matches One (`on player [`) and Mago (`on player-<n>`). Then
   `.bot follow Mago`, a walk to the west spot, the wait for Mago within 11.1 yd of One, `.bot stay Mago`, and the walk back. The
   C++ picks `ATTACKING_TARGET_RANDOM` with `SELECT_FLAG_PLAYER | NOT_IN_MELEE_RANGE` (`bk:214-225`), and rows 5997004 is the same.
   Either player is a legal pick, and the regroup runs the same way for both.
2. **The timing fault was real. Fixed.** The builder kept `mago_far_join`'s walk back (to KC_ONE, 5.5 s, again) before the Advance
   wait, and a second walk back after the regroup.
   - The Advance is due again 20 s after the cast that took (`bk:219-221`; rows 5997004 step 2 the same), with a 1 s retry while no
     player is out of melee.
   - With One back at the Rook before the wait, the first Advance still goes at Mago at about a+20. The regroup then starts after
     the walk-back tail (about a+29.5), and the Rook dies at about a+46-50.
   - The next Advance at about a+40 goes at Mago again: he stays out of melee at the west spot. Its knockback moves him before
     `mg1`. That is nelze, not a false green, but it would keep the card from ever judging.
   - **Fix:**
     - `mago_far_join(walk_back=False)`: One stays on the west spot, where the a+20 Advance went at Mago on both worlds (this review's
       item 2 of round 1).
     - In `advance_regroup()`, after the near-wait, a 2 s wait lets Mago close to his follow distance before the stay.
     - Then `hold_until("trtA", 27.5)` and a single walk back. The a+22 Bash (`bk:203-207`, 51219, a 5 s stun) goes at the Rook's
       victim, One in the red run (stunned at a+22.0-27.0), and a stunned One cannot walk.
   - The expected timeline: the walk at a+27.5 to about a+30, `mg1` about a+30.5, the Rook's death about a+34-35 (the old greens:
     a+34.1). That is at least 5 s before the next Advance.
   - Only this card's TOML changed. uk-council-pieces (`mago_far_join(landing=mp)`) is byte-identical.
3. **No check got weaker.** The clauses and the premises (`mpc` at mg1, `mpc2` at mg2, the Rook's death, `party=Mago near=yes`) are
   unchanged. C20's Trample polls every second until the Rook is dead (`bk:315-325`), so its window does not depend on when the Rook
   dies.

### Checks (cb6ea5bd5)

- `uk_cards.py --check`: up to date, 27 cards. `play --dry` with `dist\trt-0.2.1-67782d8b8-b78eea3e72`: rc 0 on all 27.
- `lint-cards` on Upper-Karazhan-Halls: rc 0. 0 CR, 0 TAB.

### Open risks for the lab

- If Mago lands inside the Rook's melee, the Advance never goes while One stands beside him. The 40 s wait then misses, which stops
  the timeline (nelze).
- If the Rook's victim stays Mago after the Advance (the 2026-11-29 runs: `attack start by 59970 on player-`), the a+22 and a+33
  Bashes stun Mago, and his Blink can move him before `mg1` or `mg2` (nelze through the band). This is the exposure of round 1.
- If a Bash is refused and re-armed late, a stun can cut One's single walk back. The premise then reads `far=false` (nelze).
- Run it on w1 and w2 in parallel. The wire then shows on both modes which player the Advance hit, and when the Rook died
  relative to `adv` (it must be under 20 s).
