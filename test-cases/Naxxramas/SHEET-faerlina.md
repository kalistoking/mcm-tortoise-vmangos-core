# SHEET: Grand Widow Faerlina (15953, guid 88496) with Worshippers 16506 and Followers 16505

w2 lab runs Naxx scaled (conf 2026-10-30): timing cards with lab = false are judged only on w1 (rows); on w2 they are correctly "nelze posoudit".

Source: `modules/mod-naxxramas/src/naxxramas_faerlina.cpp`. Written 2026-12-07.

| row | mechanic | C++ | card | status |
|---|---|---|---|---|
| FA-M1 | Poison Bolt Volley 28796, first at 8 s, then 10..12 s (retry 2.5 s under the Embrace) | :38-39, :267-283 | naxx-faerlina-timers | green on w1+w2 (run 20261207-063746) |
| FA-M2 | Rain of Fire 28794 at a target, first at 16 s, then 8..12 s | :49-50, :285-297 | naxx-faerlina-timers | green on w1+w2 (run 20261207-063746) |
| FA-M3 | Enrage 28798 at 60 s, again 60 s; not while the Embrace is on her | :299-314 | naxx-faerlina-timers; naxx-faerlina-embrace-delay (the Embrace before the Enrage holds it until the Embrace falls) | newest results: naxx-faerlina-embrace-delay w1 q968 8/0/0 / w2 q968 8/0/0; naxx-faerlina-timers w1 q960 11/0/0 / w2 q960 11/0/0 (all green, chain tables, 2026-12-12). Earlier: timers green on w1+w2 (run 20261207-063746); embrace-delay green on w1+w2 (q968, 20261212-021301) |
| FA-M4 | Widow's Embrace 28732 (worshipper sacrifice): Enrage timer to at least 30 s, the Enrage aura removed | :119-126 | naxx-faerlina-embrace | green on w2 (q671, d03d70cee, 8/0/0); w1 green too (q720, fcb06c57a) |
| FA-M5 | her adds after a reset (4 Worshippers + 2 Followers) | :152-200 | naxx-faerlina-reset (green on w1, q513, 9/0/0, 2026-12-09; One is an invisible GM for the wipe) | newest results: naxx-faerlina-reset w1 q730 9/0/0 / w2 q730 9/0/0 (all green, chain tables, 2026-12-12). Earlier: U: green on w1 |
| FA-M6 | the pull (slot 1 = 1) [her slay line :235-241 is a kept gap: the linked room kills One first (q720), a30p6fw keeps it] | :202-241 | naxx-faerlina-slay-done | green w1+w2 (q721, 9f5206a6a) |
| FA-M7 | the wipe by a death (slot 1 = 2); her death: her line and slot 1 = 3 | :195-200, :243-248 | naxx-faerlina-slay-done | green w1+w2 (q721, 9f5206a6a) |
| FA-L1 | Her door 533202 does not open while she lives (the old a30-d6 Krok 4) | instance_naxxramas.cpp | naxx-faerlina-slay-done (reads the door after her death only) | LIMIT: the shut-while-alive use is not read by a clause |
