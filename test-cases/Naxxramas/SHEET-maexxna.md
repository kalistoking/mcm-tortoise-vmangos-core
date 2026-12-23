# SHEET: Maexxna (15952, guid 88483)

w2 lab runs Naxx scaled (conf 2026-10-30): timing cards with lab = false are judged only on w1 (rows); on w2 they are correctly "nelze posoudit".

Source: `modules/mod-naxxramas/src/boss_maexxna.cpp`. Written 2026-12-07.

| row | mechanic | C++ | card | status |
|---|---|---|---|---|
| MX-M1 | Poison Shock 28741 at her victim, first at 9..11 s, every 9..11 s | :85, :413 | naxx-maexxna-timers | green on w1+w2 (run 20261207-065337) |
| MX-M2 | Necrotic Poison 28776, first at 15 s, then 5..10 s | :86, :422 | naxx-maexxna-timers | green on w1+w2 (run 20261207-065337) |
| MX-M3 | Summon Spiderlings 29434, first at 30 s, every 40 s | :82, :431 | naxx-maexxna-timers | green on w1+w2 (run 20261207-065337) |
| MX-M4 | Web Spray 29484, first at 40 s, every 40 s | :83, :404 | naxx-maexxna-timers | green on w1+w2 (run 20261207-065337) |
| MX-M5 | Web Wrap 28622 on up to 3 candidates, first at 20 s, every 40 s | :81, :280-300 | `naxx-maexxna-webwrap` (One + Mago, the wrap creature 16486 is seen) | green on w1 and w2 (q312, fork 88289f69b); the second-candidate threat read is not asserted (Mago never gets threat on her) Extended (q975): the wrap goes to the player who is not her current victim (the module skips the victim, boss_maexxna.cpp:262-268; the rows say "but the victim"), and the victim changes between One and Mago from run to run (w1 Mago wrapped, w2 One), so the clauses name neither: one wrap of either, the wrap creature killed frees him. q980: the wrapped player is thrown about 45 yd (x 3503 to 3545-3549) and lands near the floor (z 299.3-299.8), not on the wall (z 311-319), identically on both worlds, so the clause reads the throw (Mago and One no longer within 30 yd) instead of the wall height; the wall height itself is not judged. Green on both worlds (q982, 17/0/0, pin 5394cfab4). MX-M9 (the Spray beyond 55 yd) is not built yet. |
| MX-M6 | Enrage 28747 at 30 % | :440 | `naxx-maexxna-enrage` (health push, no 28747 at 69 %, 28747 within 8 s after) | green on w1 and w2 |
| MX-M7 | the pull: slot 2 = 1 | boss_maexxna.cpp:205-210 | naxx-maexxna-wipe-done | green w1+w2 (q735, fafac6c56) |
| MX-M8 | the wipe by the death of the last player (slot 2 = 2, inner web door 533013 open); her death (slot 2 = 3) | :213-246 | naxx-maexxna-wipe-done | green w1+w2 (q735, fafac6c56) |
