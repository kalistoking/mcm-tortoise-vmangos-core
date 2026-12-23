# SHEET: Instructor Razuvious (16061, guid 88460)

w2 lab runs Naxx scaled (conf 2026-10-30): timing cards with lab = false are judged only on w1 (rows); on w2 they are correctly "nelze posoudit".

Source: `modules/mod-naxxramas/src/boss_razuvious.cpp`. Written 2026-12-07.

| row | mechanic | C++ | card | status |
|---|---|---|---|---|
| RZ-M1 | Disrupting Shout 29107, first at 15 s, every 25 s | :250, :353-357 | naxx-razuvious-timers | green on w1+w2 (run 20261207-065905) |
| RZ-M2 | Unbalancing Strike 26613 at his victim, first at 30 s, every 30 s | :249, :349-352 | naxx-razuvious-timers | green on w1+w2 (run 20261207-065905) |
| RZ-M3 | Command yell at 40 s, then every 30..60 s | :251, :358-361 | naxx-razuvious-command (green on w1, q471, 6/0/0, 2026-12-09) | newest results: naxx-razuvious-command w1 q806 8/0/0 / w2 q807 8/0/0 (all green, chain tables, 2026-12-12). Earlier: U: green on w1 Green on both worlds (w2 q677, w1 q678, 7/0/0, pin b96b60d69): the first Command at +40 s, the second 45-47 s later; the card takes any of the four lines (script texts -1533125..-1533128). |
| RZ-M4 | Death Knight Understudies (mind control, Hopeless 29125) | :47, :203-209, :229-235 | naxx-razuvious-death (Understudies present, Hopeless on his death); the mind control is a player spell, read-only | green on w1+w2 (run 20261207-080747), + read-only |
| RZ-M5 | Gothik's entrance 533006 is created shut and stays so until Razuvious is DONE (creation rule, condition 230040 = slot 6 DONE; module :578-580): read as the grid first loads, from afar, before any Gothik grid exists | instance_naxxramas.cpp:578-580, rows gameobject_spawn_state 533006 | naxx-razuvious-death (step Gate) | newest results: naxx-razuvious-death w1 q918 10/0/0 / w2 q932 10/0/0; naxx-razuvious-pull-wipe w1 q699 29/0/0 / w2 q699 29/0/0 (all green, chain tables, 2026-12-12). Earlier: w1 expected green, w2 expect_fail (Gothik's reset opens the gate when his grid loads); the newest w2 run q932 is 10/0/0, so judge the w2 gate clause from that run |
| RZ-M5 | the pull by sight: a feigning player is not pulled, one of his three lines at the pull, slot 6 = 1 | boss_razuvious.cpp:159 | naxx-razuvious-pull-wipe | green w1+w2 (q699, 29/0/0 each) |
| RZ-M6 | the wipe: slot 6 = 2, the old Understudies gone and four new ones, Gothik's entrance shut; the evade above z 275; after his death slot 6 = 3, his line, no return after a respawn | boss_razuvious.cpp:179-201 | naxx-razuvious-pull-wipe | newest results: naxx-razuvious-pull-wipe w1 q699 29/0/0 / w2 q699 29/0/0 (all green, chain tables, 2026-12-12) |
| RZ-M7 | the out-of-combat role play: his exclamation (emote 5), the buddy's chain 0.75/2.5/7/11.5 s, all four Understudies swing every 5-10 s, slot 6 stays 0 (flat a30p6zg Krok 1) | boss_razuvious.cpp:112-121, :252-312 | naxx-razuvious-role-play | newest results: naxx-razuvious-role-play w1 q812 12/0/0 / w2 q813 12/0/0 (all green, chain tables, 2026-12-12) |
| RZ-M8 | an Understudy under Mind Control 10912: PetAttack, bar Taunt 29060 and Shield Wall 29061, Mind Exhaustion 29051 after the charm (not during), no recharm for 60 s (flat a30p6zg Krok 3) | boss_razuvious.cpp | naxx-razuvious-mind-control | newest results: naxx-razuvious-mind-control w1 q797 14/0/0 / w2 q796 14/0/0 (all green, chain tables, 2026-12-12). Earlier: (the charm is a GM cast: the player's spell is the flat's route) |
| RZ-M9 | the pull by sight (Two 25 yd away, One a GM never), the Shout's emote and mana burn of two bystanders, the Strike on Two with its 6 s debuff, Gothik's entrance shut (flat a30p6zg Krok 2) | boss_razuvious.cpp:151-171 | naxx-razuvious-shout-burn | newest results: naxx-razuvious-shout-burn w1 q810 24/0/0 / w2 q811 24/0/0 (all green, chain tables, 2026-12-12) |

Flat decisions: a30p6zw/zwc (One alone) ported as RZ-M5/M6 (aiinfo and linked-trash forbids dropped as scaffolding). a30p6z/zc (timers: the pull line, Shout emote, the second command 30-60 s after the first, Hopeless count): kept-gap for the three lines of the pull-time text and the Shout emote (naxx-razuvious-timers does not read them). a30p6zg/zgc (four players: the Understudies' role play emotes, the Mind Control, Taunt, Shield Wall, Mind Exhaustion, Unbalancing Strike on the tank only, the Shout's mana burn): kept-gap until a four-player card exists.

RZ-M10 (new, not yet run): the aggro line at the pull (naxx-razuvious-timers), the third Disrupting Shout at 65 s (timers, hold 72 s), the death yell and slot 6 = 3 (naxx-razuvious-death; RZ-M4). With these the flats a30p6z/zc/zg/zgc are covered; they go after both worlds are green.

Flats a30p6z/zc/zg/zgc deleted 2026-12-11 (timers + death q804/q805 green both worlds on 59f3b9982; shout-burn, role-play, mind-control, command green both).
