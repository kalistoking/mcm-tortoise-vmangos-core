# SHEET: Gluth (15932, guid 88304)

w2 lab runs Naxx scaled (conf 2026-10-30): timing cards with lab = false are judged only on w1 (rows); on w2 they are correctly "nelze posoudit".

Source: `modules/mod-naxxramas/src/boss_gluth.cpp`. Written 2026-12-07.

| row | mechanic | C++ | card | status |
|---|---|---|---|---|
| GL-M1 | Mortal Wound 25646, first at 10 s, every 10 s | :58, :170-175 | naxx-gluth-timers | green on w1+w2 (run 20261207-064009) |
| GL-M2 | Frenzy 28371, first at 10 s, every 10 s | :60, :200-207 | naxx-gluth-timers | green on w1+w2 (run 20261207-064009) |
| GL-M3 | Terrifying Roar 29685, first at 20 s, every 20 s | :63, :230-235 | naxx-gluth-timers | green on w1+w2 (run 20261207-064009) |
| GL-M4 | a Zombie Chow summoned every 6 s at one of 3 spots, summoning stops 15 s after a Decimate and then 3 come at once; he eats a Chow within 10 yd (2D) every 3 s and heals 5 % of his max health (boss_gluth.cpp:208-216, :242-247, :297-340) | :61, :64, :215-245 | naxx-gluth-chow (green on w1+w2 6/0/0, q1052 pin 49b6cf363) | newest results: naxx-gluth-chow w1 q965 7/0/0 / w2 q965 7/0/0 (all green, chain tables, 2026-12-12) |
| GL-M5 | Decimate 28374 every 105 s | :59, :180-195 | naxx-gluth-decimate (rows, tested-scaled) + naxx-gluth-decimate-cpp (w2) | rows tested-scaled green 2/0 (the lab notes, run 20261209-003514); the w2 twin green (q496, 9/0/0, 2026-12-09) |
| GL-M6 | Berserk 26662 at 330 s | :62, :220-228 | naxx-gluth-berserk (rows, tested-scaled) + naxx-gluth-berserk-cpp (w2) | rows tested-scaled green 2/0 (the lab notes, run 20261209-001958); the w2 twin green (q493, pin 98a1c16cf, 7/0/0, 2026-12-09); the rows twin waits for the trt rollout (teardown_say) |
| GL-M7 | his pull gives slot 11 = 1, his death slot 11 = 3; his exit 533003 shut in the fight and open after; the door 533004 to Thaddius is unlocked by his death (a use opens it) | boss_gluth.cpp, instance_naxxramas.cpp | naxx-gluth-done | newest results: naxx-gluth-done w1 q896 10/0/0 / w2 q896 10/0/0 (all green, chain tables, 2026-12-12) |
