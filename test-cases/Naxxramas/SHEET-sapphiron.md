# SHEET: Sapphiron (15989, guid 88756)

w2 lab runs Naxx scaled (conf 2026-10-30): timing cards with lab = false are judged only on w1 (rows); on w2 they are correctly "nelze posoudit".

Source: `modules/mod-naxxramas/src/boss_sapphiron.cpp`. Written 2026-12-07.

| row | mechanic | C++ | card | status |
|---|---|---|---|---|
| SP-M1 | Cleave 19983 at his victim, first at 5 s | :326, :630 | naxx-sapphiron-timers | green on w1+w2 (run 20261207-071231) |
| SP-M2 | Life Drain 28542, first at 12 s, every 24 s | :322, :614 | naxx-sapphiron-timers | green on w1+w2 (run 20261207-071231) |
| SP-M3 | Tail Sweep 15847, first at 12 s, then 7..10 s | :325, :622 | naxx-sapphiron-timers | green on w1+w2 (run 20261207-071231) |
| SP-M4 | Blizzard: creature 16474 summoned 5 yd from a random non-GM player (30 s life), first at 10 s, then every 20 s; the module never casts 28561 itself (the spell only names the creature in the enum) | :48, :618-630 | naxx-sapphiron-flight | green on w1+w2 (run 20261207-075303) |
| SP-M5 | takeoff at 40 s, Ice Bolt, Frost Breath 28524, landing | :324, :530-610 | naxx-sapphiron-flight (Ice Bolt, Frost Breath; Ice Block go+/go-, the Cleave after the landing) | green on w1+w2 (q966, 20261212-020124: Ice Block go+ at +47/48 s, go- at +69/70 s, Cleave after the landing at +79/80 s) |
| SP-M6 | Berserk 26662 at 15 min | :157 | naxx-sapphiron-berserk (rows, tested-scaled) + naxx-sapphiron-berserk-cpp (w2) | rows tested-scaled green 2/0 (the lab notes, run 20261209-004103); the w2 twin green (q498, 7/0/0, 2026-12-09) |
| SP-M7 | the pull: slot 13 = 1 | boss_sapphiron.cpp:320-325 | naxx-sapphiron-wipe-done | newest results: naxx-sapphiron-wipe-done w1 q896 15/0/0 / w2 q896 15/0/0 (all green, chain tables, 2026-12-12) |
| SP-M8 | the wipe on the ground (slot 13 = 0, waterfall 533025 shut); his death (slot 13 = 3, waterfall open) | :154-172, :338-346 | naxx-sapphiron-wipe-done | newest results: naxx-sapphiron-wipe-done w1 q896 15/0/0 / w2 q896 15/0/0 (all green, chain tables, 2026-12-12). Earlier: death/waterfall green w1+w2 (q742); the second-pull slot read moved to SP-M10 |
| SP-M9 | the wipe in the air: the last player dies after the first Ice Bolt; Wing Buffet and Ice Block gone within 3 s, slot 13 = 0 (rows: combat hold + empty threat list ends in evade script 1598923; module :517-520) | boss_sapphiron.cpp:517-520 | naxx-sapphiron-wipe-air | newest results: naxx-sapphiron-wipe-air w1 q919 10/0/0 / w2 q919 10/0/0 (all green, chain tables, 2026-12-12) |
| SP-M12 | the Blizzard casts Chill 28547 (the hit on One depends on its walk: kept in flat ar10e) | boss_sapphiron.cpp:50-51 | naxx-sapphiron-blizzard-chill | green on w1+w2 (20261212-024354) |
| SP-M10 | the pull after a wipe sets slot 13 = 1 again | :320-325 (Aggro) | naxx-sapphiron-repull-slot | newest results: naxx-sapphiron-repull-slot w1 q856 11/0/0 / w2 q857 11/0/0 (all green, chain tables, 2026-12-12). Earlier: red as evidence (q742: slot stays 0 on w1 and w2), board |
| SP-M11 | the wake: no fight for 21.5 s after a player shows up (skeleton animation) | boss_sapphiron.cpp:98, :247-254 | naxx-sapphiron-timers | green on w1+w2 (q967, 20261212-020729) |

## Parity audit decision (read 2026-12-13 by Opus against the C++ and the rows)

- Ground evade on an unreachable victim: equal on both worlds. The module's own 10 s timer never fires (Sapphiron's flags_extra lacks NO_UNREACHABLE_EVADE, so the core stops UpdateAI after 3 s and evades him itself at about 24 s, `Creature.cpp:1108-1114`); the rows evade by the same core path. Air with an empty threat list: module `boss_sapphiron.cpp:506-508`, rows hold 1598923 on the empty-list evade; SP-M9 `naxx-sapphiron-wipe-air` green w1+w2 (q919). No card for the ground case by design (it is the core's evade).
- (slot 13 after a second pull): no defect on either world. A wipe resets slot 13 to 0 (C++ `Reset` through the evade, rows scripts 1598923/1598902); a real re-pull enters combat through the core and sets 1 (C++ `Aggro`, `boss_sapphiron.cpp:319-324`; rows event 1598901). The earlier red was the card (One at 1000 hp killed by one swing); naxx-sapphiron-repull-slot and naxx-sapphiron-wipe-done are green on both worlds on the current card: w1-20261211-163337 / w2-20261211-163338 (3/0) and w1-20261211-193635 / w2-20261211-193636 (3/0).
