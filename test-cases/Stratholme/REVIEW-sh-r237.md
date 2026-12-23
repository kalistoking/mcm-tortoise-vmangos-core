# Review: sh-r237 card leftovers (cbe9142b9 on tc/sh-r237)

Reviewer: Opus, offline. Source: `Claude outputs/sh-r237-20261108.md` and its runs (i2-20261108-014343, w1-20261108-013512).
Core read-only from fork/1181dev. Benilla read at benilla-twow eb71828b2 (the release's benilla).

## Verdict: GO with conditions

Two defects would have produced false results. I fixed both in this commit (C1, C2). I also fixed the citizens record (C3).
C4-C6 are notes for the record and for the next runs.

## Checks run

- `st_cards.py --check`: up to date, 18 cards (after the regeneration).
- `trt.com lint-cards` (trt-0.2.0-e891ecfe-beb71828b2): 18 cards, 18 clean, 0 errors.
- `trt.com play --dry`: 18 of 18 resolve.
- vmapfloor: 4032.84 -3355 has floor 115.0582, so z 115.31 = floor + 0.25. 4058.79 -3667.06 has floor 135.2588, so z 135.51 = floor + 0.25.
  Both are correct. Under the baron-run point the lip is real: at y -3373.5 the column has a surface at 122.24 over 115.06.

## Conditions

**C1 (fixed): baron-clock BR6 would go red on rows.**
The yell poll started after t4b (g+2404). On rows the 5-minute yell came at g+2399.8 (w1-20261108-013512: trtG 01:40:02.300, yell 02:20:02.101).
So trtY4 was set about 4 s late. Then f0 = trtY4+297 fell after the fail yell (g+2699.8). The fail yell, Ysida's line and `hp- 16031 0/` would all miss.
Fix: a frame on CHAT_MSG_MONSTER_YELL stamps trtY3 and trtY4 when each yell arrives. The polls now wait for those stamps.
The log line says `y4 heard ago=N`. C++ timing does not change (the poll was already on time there).

**C2 (fixed): maleki MA5 passed by construction.**
MA5_AT (go_to) ends with a `.gps` on One, so One stays selected. The m5a `.gps` then read One, not Maleki.
`trtmoved` compared Maleki's start with One's new spot (moved=yes always). The distance was One to One (d=0, `close` always).
Fix: Maleki is picked again before the m5a read.

**C3 (fixed): citizens. A GM cast no longer makes the Blaster step green.**
- `.cast 17368` hits the same SpellHit path as the item (`mod-stratholme/src/stratholme.cpp:141-150, 213-219`). So CZ6-CZ8 under the fallback prove the script, not the played use. SHEET 7 says the Blaster is played.
- `blaster=use` is now an expected clause (min 1) in both steps. It goes red whenever the fallback fires.
- The `blaster=cast` quote no longer says "a benilla defect". 17368 is an instant channel (castingTimeIndex 1, AttributesEx 0x10004004, bit 0x4 channeled). Benilla fires SPELLCAST_FAILED only for a cast that shows a bar (`spell/net.rs:632`). So a server refusal before the start, or a local refusal, also gives `blaster=cast`.
- With no item in the bags, the fallback no longer fires: the line is `blaster none`, and the premise fails.
- The use line now records `tgt=`, `in30=` and `combat=`.

**C4: the anastari stand for Two moved (not in the commit text).**
Adding 53799 and 53793 changed mk_stand's choice, from spawn 53243 (31 yd west) to spawn 53288 (3888.36 -3712.72, 33 yd east).
The trash list changed with it: 10405 1 -> 0, 10406 1 -> 2, 10407 0 -> 1, 10408/10409 1 -> 3, 10463 3 -> 2. That follows from the rule, so it is fine.
But it has not been run. The next anastari run must read `goso=walked` (or the hop), and Two must arrive out of her reach.

**C5: MA3's wider window cannot tell the two branches apart.**
lo1..h1+19 accepts a drain from the mana branch (mana < 50 %) as well as one from the health branch (< 60 %). The quote says this.
`ma3 maleki mana=` is the record that tells which branch it was. Accepted for the record.

**C6: the trtA rule works through the cap alone.**
CS_ARM clears trtCS at `p`, so the `trtCS >= trtPM` test is always true. Only CS_LAG_MAX (30 s) drops a stamp from a trash fight.
The log now says `cs=used`, `cs=stale` or `cs=none`; the old label always said `after_p`. A boss aggro early in a 40 s reach would also be dropped. trtA is then late, and `cs=stale` shows it.

## The builder's deviations

1. Postmaster, no retry after 0x23: accepted. The `.die` sweeps before the click and 1.5 s into the cast are setup. Turning to pick a target does not cancel a cast, on vmangos (MOVEFLAG_MASK_MOVING excludes turning) or on benilla (`player/controller.rs:803-816`).
2. trtA with CS_LAG_MAX 30: accepted with C6.
3. hp_push with plain 'Two' and the party token: accepted. The old esc() split never matched, so every Two push was broken. A missed pick returns false, which gives no false green.
4. baron-clock on the yells: accepted, after the C1 fix. The two exact yell-time clauses stay: red on C++ (item 25), green on rows. The header says so.
5. MA3 window lo1..h1+19 s: accepted with C5. The quote says it was widened.
6. Hop points: confirmed with vmapfloor (above).
7. Citizens: accepted after C3. For what the debug run must show, see below.

## Other checks

- Walkers: 53799 and 53793 (10408/10409) and 54205 (10424) are in WALKERS. Each gets the walker path: a re-hop on every failed pick, twice.
- one_kills: the hold stays on and One swings for 45 s. After that a said `.damage` (spell form) runs while the target lives. Chain kills are GM-set in SHEET 7, so this is fine.
- WI3: the deaths now carry the clause. The quote now says "at least one", not "each one".
- BV1: wire `go~` clauses anchored on the Baron's attack line, plus the old GM reads. With One in the room, the GM reads should come before any evade.
- No other clause passes by construction that I could find. GM commands are used only for setup, reads, or said FALLBACKs.

## What 231 must read in the st-citizens debug run (C++ i2)

Log level: debug for `benilla_app::ui_items` and `benilla_app::spell` (the `ui_action: cast ...` lines are in `spell/cast_send.rs`). Also `WOW_CAST_TRACE=1` if the runner can set it.

1. lua.log, Blaster and Soul: `blaster item used ... tgt=Ghostly Citizen in30=1 combat=nil`, then `blaster cursor=...`, then `blaster=use events=... cursor=...` or `blaster=cast`.
2. trt.log just after the use. Which one comes?
   - `ui_items: use item (lua bag ...)` and nothing after it.
   - `ui_items: the item at wire .. has no ON_USE block -- nothing sent`. This is benilla (the item template).
   - `ui_items: ... no longer holds` or `... with no template -- let go`. This is benilla.
   - `ui_action: cast 17368 refused locally -- <reason>`. A range or moving refusal is the card. A wrong reason is benilla.
   - `ui_action: cast 17368 awaits its click -- targeting cursor up`. Then `blaster cursor=target` should follow.
   - `ui_action: cast 17368 suppressed -- a cast is already in flight`. This is benilla or the card, depending on what was in flight.
   - Nothing at all. The bind-on-use deferral (no line) or a drain miss: benilla.
3. wire.log, from `s_5` to the `blaster=cast` line: `start 17368 by player`, `cast failed 17368 reason 0x..` or `spell 17368 by player hit on`. A server refusal here is not benilla.
4. If the fallback fired: does `spell 17368 by player hit on` come after the `.cast 17368` say, followed by `hp- 10385 0/` within 5-6 s? If so, the script works. CZ6 is then green, and `blaster=use` red tells the use is still open.
