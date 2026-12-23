# SHEET: Noth the Plaguebringer (15954, guid 88100)

w2 lab runs Naxx scaled (conf 2026-10-30): timing cards with lab = false are judged only on w1 (rows); on w2 they are correctly "nelze posoudit".

Source: `modules/mod-naxxramas/src/boss_noth.cpp`. Written 2026-12-07.

| row | mechanic | C++ | card | status |
|---|---|---|---|---|
| NO-M1 | Curse of the Plaguebringer 29213, first at 8..12 s | :163 | naxx-noth-timers | green on w1+w2 (run 20261207-065141) |
| NO-M2 | Plagued Warriors 16984 summoned at 10 s, then every 30 s | :165, :174-182 | naxx-noth-timers | green on w1+w2 (run 20261207-065141) |
| NO-M3 | Blink (29208..29211) at 30..40 s, then 30..40 s; Cripple 29212 on those he left | :164, :185-194 | naxx-noth-timers | green on w1+w2 (run 20261207-065141) |
| NO-M4 | the balcony trip at 90 s: teleport 29216, immune 29230, Champions and Guardians, back to the center | :166, TP spells | naxx-noth-balcony (rows, tested-scaled x0.3) + naxx-noth-balcony-cpp (w2); the first trip: teleport, immunity, Champions, back (w2 green, q527, 10/0/0 incl. the 29230 trace clause; the rows card waits for a scaled w1 window) | newest results: naxx-noth-balcony w1 q732 10/0/0 / w2 q732 10/0/0; naxx-noth-balcony-cpp w2 q589 10/0/0 (all green, chain tables, 2026-12-12). Earlier: U: w2 green |
| NO-M4b | balcony 1 at retail timing: wave 1 and 2 of four Champions, no Guardian/Construct, return 68-71.5 s after the trip, quiet 2 s, then Curse/Blink/Warriors 2-10 s after it, no new 29230 on the ground | :353-416, :364-365 | naxx-noth-balcony-return | green on w1+w2 (q970, 20261212-021212) |
| NO-M4c | balconies 2-4 at retail timing: trips 110/180/180 s after the returns, balcony times 95/120/145 s, Champions+Guardians twice on balcony 2, +3 Constructs twice on balcony 3, one wave on balcony 4, random target 2 s after each return | :247-277, :315-327, :379-386 | naxx-noth-balconies-long | newest results: naxx-noth-balconies-long w1 q793 34/0/0 / w2 q793 34/0/0 (all green, chain tables, 2026-12-12) |
| NO-M5 | the slay line only after 5 s of fight, slot 3 = 3 at his death, the corpse respawn removes him | boss_noth.cpp:426-441 | naxx-noth-wipe-death | green on w1+w2 (20261211-041404) |
| NO-M6 | a wipe: slot 3 = 2, entrance 533016 open, Heigan door 533018 shut, Warriors and Champions gone, no immunity at home, no new balcony; the balcony with nobody left sends him down at once (29231) | boss_noth.cpp evade | naxx-noth-wipe-death | green on w1+w2 (20261211-041404) |
| NO-M7 | five players: pull by sight with no hit, zone combat for a player 50 yd away, the curse on all five, Wrath 29214 reach, Blink with Cripple on the four near him (flat a30p6ng Krok 1) | boss_noth.cpp:151-204 | naxx-noth-five-players (his aggro line is also judged in naxx-noth-timers) | w1 red 2026-12-11 04:09 on the Wrath clause was a card defect (Two and Kleri stood beside Mago before the +stay hold); hold now before the pull (dca1dacb4, f9665a683). q1058 (pin f9665a683): the "Wrath from G (76 yd) does not reach Mago" clause is dropped: no bot stands at G on the lab (the helpers stood 24-40 yd from G, Mago 51 yd), every cursed bot's Wrath hit Mago on both worlds, so Wrath reach is not testable with this setup (read: spell radius only); curse count 4-5, Cripple count 3-4 ; q1059 (pin b5311dc3f) naxx-noth-five-players GREEN w1+w2 23/0/0 |

Flat decisions: a30p6nw/nwc (One alone: wipe and death): ported as NO-M5/M6; the .npc aiinfo/module reads dropped as scaffolding. a30p6n/nc/nc1 (waves per balcony, first/second wave make-up): kept-gap (Guardian/Construct wave spacing 13.2/17.1 s, slot 3 = 1 and 3). a30p6ng/ngc (five players: Wrath of the Plaguebringer targets, Cripple victims, Blink leap, the waves' zone combat, the balcony champions): kept-gap until a five-player card exists.

Flats a30p6n/nc/nc1 deleted 2026-12-11 (naxx-noth-balconies-long green on both worlds, q793; balcony and balcony-return q781; timers q782). a30p6ng/ngc stay for the Wrath 29214 hit-count gap. The scaled-timing SQL d8-a30p6n.sql now lives under naxx-noth-balcony/sql.
