# SHEET: Loatheb (16011, guid 88226)

w2 lab runs Naxx scaled (conf 2026-10-30): timing cards with lab = false are judged only on w1 (rows); on w2 they are correctly "nelze posoudit".

Source: `modules/mod-naxxramas/src/boss_loatheb.cpp`. Written 2026-12-07.

| row | mechanic | C++ | card | status |
|---|---|---|---|---|
| LO-M1 | Corrupted Mind 29201 on himself, first at 5 s, every 10 s | :212, :414 | naxx-loatheb-timers | green on w1+w2 (run 20261207-065726) |
| LO-M2 | Poison Aura 29865, first at 5 s, every 12 s | :213, :420 | naxx-loatheb-timers | green on w1+w2 (run 20261207-065726) |
| LO-M3 | Remove Curse 30281 on himself, first at 5 s, every 30 s | :215, :441 | naxx-loatheb-remove-curse (a GM `.aura 702` on him before the pull; q277 saw no cast with nothing to dispel) | green on w1+w2 (q971, 20261212-022417) |
| LO-M4 | a Spore 16286 every 13 s, first at 13 s | :211, :409 | naxx-loatheb-timers | green on w1+w2 (run 20261207-065726) |
| LO-M5 | Inevitable Doom 29204 at 2 min, then every 30 s (15 s later in the fight) | :214, :426-435 | naxx-loatheb-doom (real 2 min, w1; green on w1+w2, 20261211-010950) + naxx-loatheb-doom-cpp (w2, knob 0.25: first, second, the seventh and the eighth Doom; green on w2, q505, 10/0/0, 2026-12-09) | green on w1+w2 |
| LO-M6 | Fungal Bloom 29232 from a Spore | :35 (the enum only); the cast is the base EventAI row 1628601 (death, script 1628601), same on both worlds | naxx-loatheb-bloom (probe: kill the Spore, read 29232) | newest results: naxx-loatheb-bloom w1 q731 5/0/0 / w2 q731 5/0/0 (all green, chain tables, 2026-12-12). Earlier: U: first run is the probe |
| LO-M7 | the pull (slot 5 = 1, door 533035 shut); a GM evade (Spores and Bloom gone, slot 5 = 2, door open); a wipe by death (slot 5 = 2, door open) | boss_loatheb.cpp:266 | naxx-loatheb-wipe-done | green w1+w2 (q717, 5d8b44df2) |
| LO-M8 | Loatheb dead: slot 5 = 3, door 533035, wing portal 533126 and eye 533029 open, Kel'Thuzad's line | boss_loatheb.cpp | naxx-loatheb-wipe-done | green w1+w2 (q717, 5d8b44df2) (the class aura 29194/29195 on a priest, Remove Curse on curse 702, the corpse respawn stay in a30p6lg/lw: kept-gap) |
| LO-M9 | Eye Stalks 16236 in Heigan's room: renewed 21-25 s after a kill while Heigan lives, none after his death | boss_loatheb.cpp:422-430 | naxx-heigan-eyestalks | green on w1+w2 2/0 (20261212-0949 / 0330); the card text changed in comments since |
