# SHEET: the Four Horsemen (16062 Mograine, 16063 Zeliek, 16064 Korth'azz, 16065 Blaumeux)

w2 lab runs Naxx scaled (conf 2026-10-30): timing cards with lab = false are judged only on w1 (rows); on w2 they are correctly "nelze posoudit".

Source: `modules/mod-naxxramas/src/boss_four_horsemen.cpp`, `instance_naxxramas.cpp`; rows creature_ai_events of 16062-16065.
Card: `Four-Horsemen/naxx-four-horsemen-encounter` (both worlds). Written 2026-12-06.

| row | mechanic | C++ | card | status |
|---|---|---|---|---|
| FH-U1 (P-1) | a Horseman's death sets slot 8 to 4 (SPECIAL); the fourth sets 3 (DONE) | boss_four_horsemen.cpp:313-316, instance_naxxramas.cpp:860-875 | naxx-four-horsemen-encounter, steps "First death" and "DONE" | card; reconciled 2026-12-12: green on w1+w2, card text unchanged since the run (naxx-four-horsemen-encounter w1 1211-2139 4/0 / w2 1211-2139 4/0) |
| FH-U2 | a wipe: a Horseman reaching home sets FAIL, zeroes the counter, respawns the dead | boss_four_horsemen.cpp:305-308, instance_naxxramas.cpp:873-880 | naxx-horsemen-wipe (FH-M10) | 2026-12-17: covered by the FH-M10 card, which wipes the raid (a player without god mode) and judges slot 8 = 2, the dead Horseman renewed at full health and the second pull counting from zero (green both worlds, q709); before: STATIC (maintainer 2026-12-12) |
| FH-U3 (P-5) | the hall's door 533002 shut in the fight, open after DONE and after FAIL | instance_naxxramas.cpp:864 | naxx-four-horsemen-encounter (shut in the fight, open after DONE) | card; the FAIL half proven by reading; reconciled 2026-12-12: green on w1+w2, card text unchanged since the run (naxx-four-horsemen-encounter w1 1211-2139 4/0 / w2 1211-2139 4/0) |
| FH-U4 (P-8) | after DONE Blaumeux and Mograine are force-despawned on a respawn | instance_naxxramas.cpp:716-719 | none: a respawn after DONE needs a world restart (Naxxramas/READ-ONLY.md) | proven by reading ; STATIC (maintainer 2026-12-12: no card, recorded static with the code line in the column before) |
| FH-U5 | pulling one pulls all four | boss_four_horsemen.cpp:283-300 | naxx-four-horsemen-encounter, step "Pull" | green on w1+w2 (run 20261206-230011) |

Delta state: the Oct-31 packages are applied on w1 and w2.
| FH-M6 | Void Zone 15 s then 12 s, Meteor 20 s then 12-15 s, Holy Wrath 20 s then 10-14 s | boss_four_horsemen.cpp:573, :797, :893 | naxx-horsemen-timers | green on both worlds (q931, 2026-12-11) |
| FH-M7 | the four first Marks at 20 s, then every 11.5-13 s | boss_four_horsemen.cpp:245, :418 | naxx-horsemen-timers | green on both worlds (q931, 2026-12-11) |
| FH-M8 | Shield Wall at 50 % and 20 % (30 s apart), Blaumeux's spirit and its Marks, DONE: +100 Argent Dawn once, the spirits vanish, Kel'Thuzad's line (slot 15 = the dead count is rows-only: the C++ has no slot 15, no card clause) | boss_four_horsemen.cpp:403-411 | naxx-horsemen-wall-spirit | green on both worlds (q708, pin 74df38da1) |
| FH-M9 | the pull from 60 yd without a hit (four on One within 3 s), the opening lines (sounds 8892/8913/8899, Mograine at 6-8 s), Bow to the might at most every 12 s, no Mark damage at one stack, then 250/1000/3000/5000/6000 by stack on One | boss_four_horsemen.cpp:339 | naxx-horsemen-marks | green on both worlds (q711, pin bf5bb80f3); Two's Mark damage and the threat halving stay in a30p6qg/qgc (kept-gap) |
| FH-M10 | the pull shuts the hall door (slot 8 = 1); a wipe: slot 8 = 2, the Spirit gone, the dead Horseman renewed at full health, the door open; the second pull counts the deaths from zero (three are no DONE, the fourth: chest 181366, slot 8 = 3) | boss_four_horsemen.cpp:302-308, instance_naxxramas.cpp:860-880 | naxx-horsemen-wipe | green on both worlds (q709, pin 066cc1db0); Mograine corpse respawn P-8 stays in a30p6qw/qwc |
| FH-M11 | Mograine's death casts his Spirit 28928 (rows script 1606203) and the first reputation line (+100 Argent Dawn) comes only with the fourth death of the second pull | boss_four_horsemen.cpp, instance_naxxramas.cpp:860-880 | naxx-horsemen-wipe | green on both worlds (q945, 29/0/0) |
| FH-M12 | a player past the door line (10 yd beyond it) is called back by a Horseman (Summon Player 25104, boss_four_horsemen.cpp:356-360) | boss_four_horsemen.cpp:356-360 | naxx-horsemen-marks (last step, lua `fhm qs back=1`) | green on both worlds (q959). LIMIT: the wire log prints no line for 25104 (an instant server-side teleport), so the proof is the player's own position read, not the cast |
