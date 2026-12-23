# Wetlands, round 2: the reds and their causes

Round 2 ran every card once per mode on 2026-11-14 (cards 87d8e490a): C++ on w2, rows on i3. wl-diplomat-escape was green on C++ and red on rows only at the known Gate (Mikhail's gate waits on a core condition), so it is not listed. The generator change below also rewrites wl-diplomat-escape's card, because the two cards share their Lua helpers. Only the StopAttack guard and the health-jump threshold changed in it; the escape card reads neither.

## wl-diplomat

**C++ (w2-20261114-222653): Beaten red on two clauses (TS2, FT8); every other step green.**

- **FT8 `wl blink=jump`: red (`wl blink=none dt=none hp=100`).**
  - **Cause:** the respawn's jump was smaller than the card's 50 points.
    - The surrender came at `22:28:41.434 attack stop by 4962` with him at 252/1407.
    - After the credit (about 53.4) he left combat and got one regeneration tick: `22:28:53.999 hp+ 4962 721/1407 (+469)`.
    - Then the despawn (`54.567 move 4962 stop`) and the respawn: `22:28:56.033 hp+ 4962 1407/1407 (+686)`, a rise of 48.8 points.
  - **Class:** card. The threshold was too high.
  - **Fix:** the jump is now 40 points or more.
    - A regeneration tick gives at most a third of his maximum (33.3 points), so it never reaches 40.
    - From the surrender's 20 %, at most one tick fits before the despawn (1 s after the credit), so the respawn still jumps 46 points or more.
    - A world that lets him regenerate to full before the blink still reads `none`, so the clause keeps its teeth.
- **TS2 `wl say4169=ok`: red (`wl say4169=off dt=-0.6`).**
  - **Cause:** the window counted from the poll's sight of the credit, and that sight came late.
    - Mikhail said 4169 at the respawn, about 56.0.
    - The poll first saw the credit only after the walk to the door (the walk ended at 21:28:56.67 runner time), 0.6 s after the line.
  - **Class:** card.
  - **Fix:** 4169 is now timed from the line 1744 as heard, 7-20 s after it.
    - The module's order is 1744, the credit 6 s later, the despawn 1 s later, and the respawn with 4169 2 s after that: 9 s from 1744.
    - Both ends are lines the client hears, so the poll's lag is out.
- **Lua error `attempt to call global 'StopAttack' (a nil value)` (`22:28:47.748`), not a red.**
  - **Cause:** the client's Lua has no `StopAttack`, so the rest of Beaten's first line (`ClearTarget()` and its return) never ran.
  - **Class:** tool (a missing client API).
  - **Fix:** both calls are now guarded (`if StopAttack then StopAttack() end`).

**Rows (i3-20261114-224126): Fight red (FT6); Beaten red (FT7 1743, TS2, FT8).**

- **Fight, FT6 `wl say5828=ok`: red (`wl say5828=none`).**
  - **Cause:** the surrender's first steps look for the friend by a grid search, and a guardian is not in the grid. So he fought on after the surrender: `22:44:34.452 start 15582 by 4971 at player`, then `spell 15582 by 4971 hit on player`.
  - **Class:** rows.
  - **Fix:** the delta wl-rows-r2 (20261115070000). It is written and GO-reviewed, but not applied on any world yet. No card change.
- **Beaten, FT8: red (`wl blink=none hp=100`).**
  - **Cause:** the rows' surrender ends with COMBAT_STOP, so Tapoke regenerated to full straight away, long before the blink:
    - `22:44:33.818 hp- 4962 281/1407`;
    - `22:44:34.976 hp+ 4962 750/1407 (+469)`;
    - `36.979 1219/1407`;
    - `38.973 1407/1407`.

    The C++ keeps him in combat, holding him low, until the credit.
  - **Class:** rows.
  - **Fix:** wl-rows-r2 item 2 (not applied yet). No card change; the clause rightly falls here.
- **Beaten, TS2: red (`wl say4169=off dt=-0.6`).** The same card cause as on C++, with the same fix.
- **Beaten, FT7 `wl say1743=ok`: red (`wl say1743=off dt=0.8`, window 1-4.5 s).**
  - **Cause:** the rows' "2 s" step ran 1.1 s after the surrender:
    - `22:44:33.960 attack stop by 4962 on player`, then `22:44:35.075 emote 20 by 4962` (the beg, with 1743).
    - A generic script step's delay is whole seconds of game time (`Map.cpp:2881`: `sWorld.GetGameTime() + delay`), so a 2 s step runs 1-2 s after its start. The C++ timer is in milliseconds: on w2, 1743 came 2.1 s after 5828.
    - Without 5828 (FT6) the card's surrender clock is the poll's tick, up to 0.5 s late, which left 0.8 s.
  - **Class:** rows (timing).
  - **Fix:** not a card fix.
    - **Cheapest fix:** in 1150011, start the 2 s, 6 s and 12 s parts through MAP_TIMER 113 (`ScriptCommands.cpp`, a millisecond wait kept by the map), for example 2000 ms, in place of the steps' whole-second delays.
    - wl-rows-r2 does not cover this. After it lands, 5828 sets the clock exactly and 1743 will mostly pass at 1.0-2.0 s, but only by luck.

## Ready for round 3

- wl-diplomat is regenerated and ready on both modes.
- **Expected reds on rows until wl-rows-r2 is applied on i3 (and w1):** FT6, FT8, and FT7 1743 at times. After it lands, FT7 1743 can still fall below 1 s until the MAP_TIMER delta.
- **Order:** on one world run wl-diplomat first, then wl-diplomat-escape (unchanged rule).
  - wl-diplomat leaves Tapoke blinked home.
  - wl-diplomat-escape ends with his 300 s respawn, so a rerun of either on that world needs those 300 s first.
