# Temple of Ahn'Qiraj: lines proven by reading only (2026-12-07)

| row | mechanic | C++ read | why no card can prove it |
|---|---|---|---|
| FK-M7 | Fankriss at y > 1400 evades | boss_fankriss.cpp:354-375, :438-445 | his spawn is far from y 1400; only `.npc move` could put him there and it writes the creature row (rows must equal the C++); a player's pull cannot take him there |
| SA-M5 | Sartura and her guards evade or respawn beyond y 1780 | boss_sartura.cpp:156-166, :263-273 | the same: the boss can be put there only by `.npc move` |
| SK-M2 | Earth Shock 26194 only at a victim out of melee reach | boss_skeram.cpp:222-236 | a victim stays out of reach only if Skeram cannot walk to him; no legal setup holds a victim out of reach on the open platform (a GM cannot be his victim, a bot walks to him) and `.npc move`/roots are banned |
| SK-M3 | True Fulfillment 785 + 2313 + 26525 on the nearest player within 40 yd | boss_skeram.cpp:238-256 | q251/q255 saw no 785 in 45 s on either world, C++ control too; the cast is refused on a god One and a bot victim would be mind-controlled away from the card |
| VI-M4 | a frost wand's Shoot counts as frost damage | boss_viscidus.cpp:311-325 | One is a warrior (Battle Stance reads in the threat values): a warrior cannot learn or cast Shoot, and a triggered Shoot (5019) takes its school from a wand One does not carry; no legal setup makes a wand hit on the wire |
