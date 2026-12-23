# SHEET: Heigan the Unclean (15936, guid 88205)

w2 lab runs Naxx scaled (conf 2026-10-30): timing cards with lab = false are judged only on w1 (rows); on w2 they are correctly "nelze posoudit".

Source: `modules/mod-naxxramas/src/boss_heigan.cpp`. Written 2026-12-07.

| row | mechanic | C++ | card | status |
|---|---|---|---|---|
| HE-M1 | Eruption 29371 via the Plague Fissures, first at 15 s | :145, :227-236, :387 | naxx-heigan-eruption (green on w1, q449), naxx-heigan-timers | green on w1 (run 20261208-161547) |
| HE-M2 | Decrepit Fever 29998, first at 30 s (5 s into each fight phase after a dance) | :143, :336 | naxx-heigan-fever (green on w1, q450), naxx-heigan-timers | green on w1 (run 20261208-161718) |
| HE-M3 | Mana Burn 29310 on mana users in range, first at 15 s | :146, :426 | naxx-heigan-manaburn | green on w1 and w2, q538, 14/0/0 each: Mago as the mana user, +15 s after the pull (Mago pulls him, the premise counts from the Fight mark `rjf`) |
| HE-M4 | the entrance door closes at 15 s; a player is ported at 40 s | :148-149 | naxx-heigan-door (green on w1, q560, 15/0/0; w2 green q562, 15/0/0) | newest results: naxx-heigan-door w1 q981 19/0/0 / w2 q981 19/0/0 (all green, chain tables, 2026-12-12). Earlier: green on both worlds. Extended (now run, q981): One past the line x 2825 is pulled back (no X 283x..289x 3 s later), Mago is ported (X 29xx) and One is not, and no Mana Burn 29310 in 57..69 s once Mago is dead (HE-M3, HE-M10). |
| HE-M5 | the dance at 90 s: Teleport 30211, Plague Cloud 29350, 45 s, back to the fight | :144, :298-341 | naxx-heigan-dance (green on w1, q482, 9/0/0, 2026-12-09; real time 150 s, no knob; the aggro line, "The end is upon you." and the Plague Clouds 533002: green on w1+w2, q971, 20261212-022056) | green on w1+w2 |
| HE-M6 | repeat numbers: up to 3 players are ported (not one); Eruption every 10 s in the fight and every 3 s in the dance; Decrepit Fever every 20..25 s | boss_heigan.cpp:353-396, :455, :465, :317 | naxx-heigan-eruption / -fever read only the first cast; naxx-heigan-dance forbids an eruption by 533001 in 17..22 s (the 10 s beat has none there), green on w1+w2 (20261212-023216 / -023215) | newest results: naxx-heigan-dance w1 q972 13/0/0 / w2 q972 13/0/0; naxx-heigan-eruption w1 q731 6/0/0 / w2 q731 6/0/0 (all green, chain tables, 2026-12-12). Earlier: limit: the number of ported players and the later Fever repeats are not judged (the flat never judged them either) |
| HE-M7 | the dance's safe area: round k skips the areas k % 6 and 6 - k % 6; area 0 is spared in rounds 1 and 7 and erupts in 2..6 | boss_heigan.cpp:225-285 | naxx-heigan-dance-safe (queued) | newest results: naxx-heigan-dance-safe w1 q731 7/0/0 / w2 q731 7/0/0 (all green, chain tables, 2026-12-12) |
| HE-M8 | the pull: slot 4 = 1, Loatheb's door 533035 shut | boss_heigan.cpp:151-154 | naxx-heigan-wipe-done | green w1+w2 (q723, d5886e28f) |
| HE-M9 | the wipe by a death (slot 4 = 2, his entrance door 533018 open, Loatheb's door shut); his death (slot 4 = 3, Loatheb's door open) | :204-220, instance_naxxramas.cpp:817-822 | naxx-heigan-wipe-done | green w1+w2 (q723, d5886e28f) |

## Parity audit decision (read 2026-12-13 by Opus against the C++ and the rows)

- HE-L1 (recorded limit): the sight aggro is a 40 yd rows event (1593605, condition 533175 x <= 2825) against no distance limit in the module (`boss_heigan.cpp:167-186`, only the core's visibility range). The entrance door is about 36.5 yd from his spawn, so a player walking in is inside 40 yd at the first sight on both worlds; the two differ only for someone placed deeper than 40 yd (GM teleport, summon). Equal-intended, no change.
