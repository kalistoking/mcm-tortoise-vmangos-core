# Molten Core, mechanic sheet (reviewed 2026-12-04: Opus read, `REVIEW.md` in sheet-prep; slot, spit and look cards: mc-lucifron-slot, mc-gehennas-slot, mc-magmadar-slot, mc-magmadar-spit, mc-magmadar-look)

Format follows `test-cases/BlackwingLair/SHEET.md` (fork/tc/cards-new-way) with two extra columns, C++ and Rows, and a ZG-style Counts block at the end. Classes as in the BWL sheet: **M** mechanic a card proves; **E** extra (rows-only or C++-only behaviour, noted); **U** unproven here (a later card or layer 1); **P** proved by another layer. The class is the reviewer's read. Row ids: boss prefix + class letter + number. `compare` holds the triage word (ok, nit, delta, cpp) (every candidate was resolved by the review, REVIEW.md).

C++ = `modules/mod-molten-core/src/` (core-1181-ro cf588ef5a; every line cite was checked there). Rows = `sql/d6/molten_core_as_rows.sql` (rows line numbers checked against core-1181-ro cf588ef5a, the same file), cited `rows:L`. Card = the old card folder under `test-cases/Molten-Core/` that already touches it, or "new".

Cross-cutting: map 409 has no `.lab instance done` (see RISKS R1). Every boss after Lucifron is reached with `.die` / GM travel, as the a27 family does.

## Lucifron (12118, slot 7)

| row | mechanic | class | card | compare | C++ | Rows |
|---|---|---|---|---|---|---|
| L-M1 | Impending Doom 19702, 10 s then 20 s | M | mc-lucifron-timers | ok | boss_lucifron.cpp:76-83 | rows:L188 |
| L-M2 | Lucifron's Curse 19703, 20 s then 15 s | M | mc-lucifron-timers | ok | boss_lucifron.cpp:84-91 | rows:L189 |
| L-M3 | Shadow Shock 19460 at a random attacker every 6 s | M | mc-lucifron-timers | ok | boss_lucifron.cpp:92-98 | rows:L190 |
| L-E1 | Shadow Shock lost for the fight after one refusal (C++) vs kept (rows D10) | E | - | delta (D10) | boss_lucifron.cpp:92-98 | rows:L190 |
| L-M4 | aggro / evade / death write slot 7 (1 / 0 / 3) | M | mc-lucifron-slot | ok | boss_lucifron.cpp:48-64 | rows:L185-187 |
| L-U1 | zone into combat on aggro | U | mc-lucifron-zone | ok (zone-combat step at rows:L378) | boss_lucifron.cpp:48-64 | rows:L377-378 |

## Magmadar (11982, slot 5)

| row | mechanic | class | card | compare | C++ | Rows |
|---|---|---|---|---|---|---|
| MG-M1 | Magma Spit 19449 kept on himself (spawn, evade) | M | mc-magmadar-spit | ok | boss_magmadar.cpp:60-61 | rows:L194-195 |
| MG-M2 | Frenzy 19451 + emote 7797, 15 s then 15..20 s | M | mc-magmadar-timers | ok | boss_magmadar.cpp:85-94 | rows:L196 |
| MG-M3 | Panic 19408 on victim, 10 s then 30..35 s | M | mc-magmadar-timers | ok | boss_magmadar.cpp:97-103 | rows:L197 |
| MG-M4 | Lava Bomb 19411 on a non-mana player, 12 s then 12..15 s | M | mc-magmadar-timers | ok (pick filter 4096 = no mana, rows:L392) | boss_magmadar.cpp:106-120 | rows:L198, L392 |
| MG-M5 | Lava Bomb 20474 on a mana player, 18 s then 12..15 s | M | mc-magmadar-timers | ok | boss_magmadar.cpp:123-137 | rows:L199 |
| MG-M6 | looks at the bombed player 800 ms, then victim back | M | mc-magmadar-look | ok | boss_magmadar.cpp:140-150 | rows:L394, L397 |
| MG-M7 | slot 5 aggro / evade / death | M | mc-magmadar-slot | ok | boss_magmadar.cpp | rows:L191-193 |

## Gehennas (12259, slot 6)

| row | mechanic | class | card | compare | C++ | Rows |
|---|---|---|---|---|---|---|
| GH-M1 | Rain of Fire 19717 at a random attacker, 6..12 s | M | mc-gehennas-timers | ok | boss_gehennas.cpp:84-90 | rows:L203 |
| GH-M2 | Gehennas' Curse 19716, 5..10 s then 25..30 s | M | mc-gehennas-timers | ok | boss_gehennas.cpp:93-99 | rows:L204 |
| GH-M3 | Shadow Bolt 19728 at a random attacker, 3..6 s | M | mc-gehennas-timers | ok | boss_gehennas.cpp:102-108 | rows:L205 |
| GH-M4 | Shadow Bolt 19729 at the victim, 3..6 s | M | mc-gehennas-timers | ok | boss_gehennas.cpp:111-117 | rows:L206 |
| GH-M5 | slot 6 aggro / evade / death | M | mc-gehennas-slot | ok | boss_gehennas.cpp | rows:L200-202 |
| GH-U1 | zone into combat on aggro | U | mc-gehennas-zone | ok | boss_gehennas.cpp:65-69 | rows:L398-399 (zone step L399) |

## Garr (12057, slot 4)

| row | mechanic | class | card | compare | C++ | Rows |
|---|---|---|---|---|---|---|
| G-M1 | Antimagic Pulse 19492, 15 s then 20 s | M | mc-garr-timers | ok | boss_garr.cpp:139-145 | rows:L226 |
| G-M2 | Magma Shackles 19496, 10 s then 15 s | M | mc-garr-timers | ok | boss_garr.cpp:147-153 | rows:L227 |
| G-U1 | explode a firesworn (20482 + emote) at 6 min, then every 20 s | M | mc-garr-explode-scaled (window card) | ok (q366: scaled window, w1 8/0/0 with the rows twin 36000, w2 8/0/0 with Garr.ExplodeScale 0.1); nit (q365): the emote reads `Firesworn minions` in the rows and `Firesworn Minions` (capital M) in the C++, player-visible | boss_garr.cpp:155-162 | rows:L228 |
| G-E1 | explode skips stunned / banished firesworn (C++) vs may pick a banished one (rows D14) | E | mc-garr-explode-banished-scaled | proven equal on both worlds (q379 2026-12-07, 53cee042f; the D14 delta is gone: the rows no longer explode a banished one); runs in the Garr.ExplodeScale window | boss_garr.cpp:115-132 | rows:L228 |
| G-M3 | Enrage 19516 stack on each firesworn death | M | mc-garr-firesworn | ok | boss_garr.cpp:93-113 | rows:L231-232 |
| G-M4 | Firesworn Thrash 8876 + Immolate 15733 on aggro | M | mc-garr-firesworn | ok | boss_garr.cpp:192-198 | rows:L229 |
| G-M5 | Firesworn Eruption 19497 on a normal death | M | mc-garr-firesworn | ok | boss_garr.cpp:200-218 | rows:L231 |
| G-M6 | Massive Eruption 20483 when hit by 20482, no Eruption after | M | mc-garr-eruption | new from the C++ and rows, no old card judged it | boss_garr.cpp:220-227 | rows:L230, L232 |
| G-M7 | Separation Anxiety 23492 beyond 45 yd from Garr, 10 s then 5 s | M | mc-garr-separation | ok | boss_garr.cpp:234-256 | rows:L233 |
| G-E2 | slot 4 already DONE: no Garr fight in either world (C++ removes him in OnCreatureRespawn and on aggro; rows despawn him for a week at spawn) | E | - | nit | boss_garr.cpp:61-71, instance_molten_core.cpp:167-171 | rows:L284, L512 |
| G-M8 | slot 4 aggro / evade / death | M | mc-garr-slot | new card, to run | boss_garr.cpp | rows:L223-225 |

## Baron Geddon (12056, slot 1)

| row | mechanic | class | card | compare | C++ | Rows |
|---|---|---|---|---|---|---|
| BG-M1 | Ignite Mana 19659, 10..15 s then 20..30 s | M | mc-geddon-timers | ok | boss_baron_geddon.cpp:140-146 | rows:L350 |
| BG-M2 | Living Bomb 20475 at a random player (GM included) | M | mc-geddon-timers | ok | boss_baron_geddon.cpp:108-122 | rows:L351 |
| BG-M3 | Inferno 19695: aura for ~8 s, rooted (C++: unit state; rows: cast 17507, no wire line), no melee, 9 ticks 500..2500 at 1 s | M | mc-geddon-inferno | ok | boss_baron_geddon.cpp:148-198 | rows:L352, L719-723 |
| BG-M4 | Armageddon 20478 under 5 %, emote, then nothing | M | mc-geddon-armageddon | ok | boss_baron_geddon.cpp:90-106 | rows:L349 |
| BG-M4b | his own Armageddon never resists (core fix: a spell on its own caster never misses) | M | mc-geddon-armageddon-resist | new card, to run | boss_baron_geddon.cpp:98-100 | rows:L349 |
| BG-E1 | Armageddon during Inferno leaves the root on (C++) | E | - | cpp | boss_baron_geddon.cpp:90-106 | rows:L353 |
| BG-M5 | slot 1 aggro / evade / death | M | mc-geddon-slot | new card, to run | boss_baron_geddon.cpp | rows:L346-348 |

## Shazzrah (12264, slot 2)

| row | mechanic | class | card | compare | C++ | Rows |
|---|---|---|---|---|---|---|
| S-M1 | Arcane Explosion 19712, 2 s then 3..5 s | M | mc-shazzrah-timers | ok | boss_shazzrah.cpp:86-91 | rows:L210 |
| S-M2 | Shazzrah's Curse 19713 (aura not present), 10 s then 20 s | M | mc-shazzrah-timers | ok | boss_shazzrah.cpp:94-99 | rows:L211 |
| S-M3 | Deaden Magic 19714, 5 s then 7..14 s | M | mc-shazzrah-timers | ok | boss_shazzrah.cpp:102-107 | rows:L212 |
| S-M4 | Counterspell 19715, 15 s then 16..18 s | M | mc-shazzrah-timers | ok | boss_shazzrah.cpp:110-115 | rows:L213 |
| S-M5 | Blink 23138 to a random player, threat wiped, 25..30 s then 25..35 s | M | mc-shazzrah-timers, mc-shazzrah-blink | ok (threat wipe in generic 4090001, rows:L796) | boss_shazzrah.cpp:118-134 | rows:L214, L413-414 |
| S-E1 | no zone combat on aggro (C++) | E | - | ok | boss_shazzrah.cpp | rows:L207 |
| S-M6 | slot 2 aggro / evade / death | M | mc-shazzrah-slot | ok | boss_shazzrah.cpp | rows:L207-209 |

## Golemagg the Incinerator (11988, slot 3)

| row | mechanic | class | card | compare | C++ | Rows |
|---|---|---|---|---|---|---|
| GO-M1 | Pyroblast 20228 at a random attacker, 7 s then 3..6 s | M | mc-golemagg-timers | ok | boss_golemagg.cpp:106-115 | rows:L237 |
| GO-M2 | Golemagg's Trust 20553, 10 s then 2 s | M | mc-golemagg-timers | ok | boss_golemagg.cpp:124-129 | rows:L238 |
| GO-M3 | Enrage 19953 under 10 %, once | M | mc-golemagg-enrage | ok | boss_golemagg.cpp:118-122 | rows:L239 |
| GO-M4 | Earthquake 19798 every 3 s once enraged | M | mc-golemagg-enrage | ok | boss_golemagg.cpp:132-141 | rows:L240 |
| GO-E1 | Magma Splash 13879 defined, never cast (both sides) | E | - | ok | boss_golemagg.cpp:37 | - |
| GO-M5 | Reset kills and respawns his Core Ragers within 150 yd | E | mc-golemagg-reset | delta/accepted (what the player sees is equal, the Core Ragers are alive and refilled after the reset; the 6/1/0 on w1 stays the known delta) | boss_golemagg.cpp:75-85 | rows:L241 |
| GO-M6 | Core Rager refuses to die while he lives (lethal hit or < 50 %: emote, full heal) | M | mc-golemagg-rager-heal | new from the C++ and rows, no old card judged it | boss_golemagg.cpp:177-208 | rows:L243-244 |
| GO-M7 | Core Ragers die with him | M | mc-golemagg-ragers-die | ok | boss_golemagg.cpp:212-217 | rows:L242 |
| GO-M8 | Core Rager Mangle 19820 7 s / 10 s; Thrash 3391 10 % a second | M | mc-golemagg-timers | ok | boss_golemagg.cpp:233-239 | rows:L245-246 |
| GO-M9 | slot 3 aggro / evade / death | M | mc-golemagg-slot | ok | boss_golemagg.cpp | rows:L234-236 |

## Sulfuron Harbinger (12098, slot 0)

| row | mechanic | class | card | compare | C++ | Rows |
|---|---|---|---|---|---|---|
| SU-M1 | Demoralizing Shout 19778, 15 s then 15..20 s | M | mc-sulfuron-timers | ok | boss_sulfuron_harbinger.cpp:86-92 | rows:L218 |
| SU-M2 | Knockdown (Hand of Ragnaros) 19780, 6 s then 12..15 s | M | mc-sulfuron-timers | ok | boss_sulfuron_harbinger.cpp:117-123 | rows:L219 |
| SU-M3 | Flame Spear 19781 at a random attacker, 2 s then 12..16 s | M | mc-sulfuron-timers | ok | boss_sulfuron_harbinger.cpp:125-134 | rows:L220 |
| SU-M4 | Dark Strike 19777, 10 s then 15..18 s | M | mc-sulfuron-timers | ok | boss_sulfuron_harbinger.cpp:136-142 | rows:L221 |
| SU-M5 | Inspire 19779 on himself and a friend lacking it, 13 s then 20..26 s | M | mc-sulfuron-timers | delta (B65) | boss_sulfuron_harbinger.cpp:94-115 | rows:L222 |
| SU-E1 | friend refusal returns out of UpdateAI (C++), stalls the other timers that tick | E | - | cpp (B65) | boss_sulfuron_harbinger.cpp:94-115 | rows:L423-424, L799 |
| SU-U1 | Flamewaker Priests (11662) have no C++ (NYI) | U | - | ok | boss_sulfuron_harbinger.cpp | rows creature list (1 event) |
| SU-M6 | slot 0 aggro / evade / death, zone combat | M | mc-sulfuron-slot | ok | boss_sulfuron_harbinger.cpp:68-73 | rows:L215-217 |

## Majordomo Executus (12018, slot 8)

| row | mechanic | class | card | compare | C++ | Rows |
|---|---|---|---|---|---|---|
| MJ-M1 | rune 17695x doused only when its boss is DONE; fire GO deleted | M | mc-majordomo-runes, mc-majordomo-rune-douse | ok | molten_core_runes.cpp:9-92 | (GO scripts, not in the creature dump) |
| MJ-M1b | a rune is not doused by the essence while its boss lives | M | mc-majordomo-rune-live-boss | new card, to run | molten_core_runes.cpp:9-27 | (GO scripts, not in the creature dump) |
| MJ-M2 | 7th rune summons Majordomo at 758.089,-1176.71 with say -1409004 | M | mc-majordomo-runes | ok | molten_core_runes.cpp:94-107 | rows:L299 |
| MJ-M3 | 8 adds at spawn: 4 elite 11664, 4 healer 11663 | M | mc-majordomo-adds | ok | boss_majordomo_executus.cpp:338-363 | rows:L299, L546 |
| MJ-M4 | adds and Majordomo pull each other | M | mc-majordomo-adds | ok | instance_molten_core.cpp:200-227 | rows:L296-298 |
| MJ-M5 | Aegis 20620 under 50 % (the success path) | M | mc-majordomo-gate | ok (the retry path is MJ-E4) | boss_majordomo_executus.cpp:391-392 | rows:L303 |
| MJ-M6 | Magic Reflection 20619 or Damage Shield 21075 every 30 s | M | mc-majordomo-timers | ok | boss_majordomo_executus.cpp:395-403 | rows:L304 |
| MJ-M7 | Blast Wave 20229 every 10 s | M | mc-majordomo-timers | ok | boss_majordomo_executus.cpp:406-412 | rows:L305 |
| MJ-M8 | Teleport 20618 the victim, threat wiped | M | mc-majordomo-timers | ok | boss_majordomo_executus.cpp:414-429 | rows:L306 |
| MJ-U1 | Teleport 20618 a second attacker (needs two players) | U | mc-majordomo-teleport-second | ok | boss_majordomo_executus.cpp:414-429 | rows:L307 |
| MJ-M9 | add damage ramp on each add death | U | - | ok (command 109, rows:L858-864; the rows generator's header was stale) | boss_majordomo_executus.cpp:145-165 | rows:L308-323 |  <!-- 2026-12-07: proven by reading: no wire, chat or GM read shows an add's damage; a Lua probe of the add's weapon damage is not available -->
| MJ-M10 | four adds left: immunities and confuse removed | U | mc-majordomo-adds-immune | proven green both worlds (q379, 53cee042f) | boss_majordomo_executus.cpp:167-185 | rows:L583-589 |  <!-- 2026-12-07: proven by reading: the immunity and the confuse removal have no line; needs a polymorph/stun cast on the add (no card yet) -->
| MJ-M11 | one add left: yell, last add healed full | M | mc-majordomo-adds | ok | boss_majordomo_executus.cpp:186-204 | rows:L605-607 |
| MJ-M12 | no add left: friendly, not selectable, defeat yell, slot 8 DONE | M | mc-majordomo-adds | ok | boss_majordomo_executus.cpp:205-217 | rows:L614-627 |
| MJ-M13 | cache 179703 back for an hour | U | - | ok | instance_molten_core.cpp:331-335 | rows:L617 |  <!-- 2026-12-07: card mc-majordomo-cache (.gobject near 300 after the defeat), pin a6f66d4ce -->
| MJ-E1 | to the lair: new friendly Domo summoned after 28 s (C++) vs walking waypoints (rows) | E | - | ok | boss_majordomo_executus.cpp:272-284, :379-388 | rows:L324-326 |
| MJ-E2 | evade before submitting: adds anew (rows D26), not seen in C++ | E | - | ok (both worlds re-summon the adds after an evade: Reset :107-127) | boss_majordomo_executus.cpp:338-363 | rows:L300 |
| MJ-M14 | gossip 3 pages, "Very well" starts the Ragnaros event | M | mc-majordomo-gossip | ok | boss_majordomo_executus.cpp:435-473 | (gossip rows not in dump) |
| MJ-M15 | the 70-tick summoning: GO 178108, 19774, yells -1409019/-1409008/-1409009/-1409010/-1409011, Ragnaros 20568 | M | mc-majordomo-gossip | ok | boss_majordomo_executus.cpp:286-334 | rows:L334 (Ragnaros side) |
| MJ-M16 | kill yell only while hostile; aggro yell, slot 8 IN_PROGRESS | M | mc-majordomo-adds | ok | boss_majordomo_executus.cpp:220-236 | rows:L301-302 |
| MJ-E3 | a respawned Majordomo is set DONE and removed | E | - | cpp | instance_molten_core.cpp:173-176 | - |
| MJ-E4 | Aegis of Ragnaros below 50 %: attempted on every update with no timer and no aura test, so it relies on the spell's own cooldown (not read) and occupies the cast slot (DoCast audit #16, class c); the rows path is not yet read against it | E | - | delta/accepted (the owner took B, no row or core change) | boss_majordomo_executus.cpp:391-392 | rows:L303 |
| MJ-E5 | instance reload after a world restart: Majordomo back hostile at the stairs with 8 fresh adds, a second submit gives no second cache, the lair Domo summons no adds, the runes stay doused (D2/D7/D48) | E | mc-majordomo-restart-write-a -> restart -> mc-majordomo-reload-noclick, mc-majordomo-reload-click (pair a, D2); mc-majordomo-restart-write-b -> restart -> mc-majordomo-reload-fight (pair b, D7/D48; the reads click one rune after the restart) | Proven green on both worlds with the new cards only (2026-12-07, pin fcd88921b; reload-fight w2 with module 19f2511bc = b3cac7537): the C++ divergence is fixed in the module (fork branch fix/mc-majordomo-persist-1181dev, ef9ea1155: token 23 saved, a reloaded instance summons Majordomo once). Needs a window (a world restart between a write and its read, same slot; writes mc-majordomo-restart-write-a / -b). No-click read mc-majordomo-reload-noclick green w1 + w2 (w2 13:59 after the module); click reads green on w2 (a27pc1r w2-20261207-140115 7/0/1); owner 2026-12-07 (a): the reload also calls a beaten Majordomo back while Ragnaros is not DONE, as the rows do (pair b, mc-majordomo-reload-fight; fork branch, second commit). the click reads' 1 w1 console ERROR waits for mc-rune-despawn-skip. | instance_molten_core.cpp:331-335 | rows:L617 |

## Ragnaros (11502, slot 9)

| row | mechanic | class | card | compare | C++ | Rows |
|---|---|---|---|---|---|---|
| RA-M1 | 19773 hit on Domo: 7 s to roar + yell + zone combat, 3 s more to attackable | M | mc-majordomo-gossip | ok | boss_ragnaros.cpp:201-206, :296-322 | rows:L334 |
| RA-M2 | inert while SPAWNING / IMMUNE_TO_NPC | M | mc-majordomo-gossip | ok | boss_ragnaros.cpp:324-328 | rows:L330 |
| RA-M3 | aggro: Melt Weapon 21387 + Elemental Fire 20563, slot 9 IN_PROGRESS | M | mc-ragnaros-timers | ok | boss_ragnaros.cpp:183-199 | rows:L327, L332 |
| RA-M4 | Magma Blast 20565 only with nobody in melee, 2 s then 2.5 s, yell once | M | mc-ragnaros-timers | ok | boss_ragnaros.cpp:521-561, :564-646 | rows:L336-338 |
| RA-M5 | Wrath of Ragnaros 20566, threat wiped, yell, 25..30 s | M | mc-ragnaros-timers | ok | boss_ragnaros.cpp:475-485 | rows:L339 |
| RA-M6 | Might of Ragnaros 21154 on a non-GM mana player, 10..15 s then 9..14 s, yell 50 % | M | mc-ragnaros-might (the bot Mago is the mana player; green w1 and w2, 8/0 each) | ok | boss_ragnaros.cpp:488-516 | rows:L340 |
| RA-M7 | Lava Burst waves of three (GO 178088), P1 and submerged | U | - | ok | boss_ragnaros.cpp:245-291, :416, :426 | rows:L345 |  <!-- 2026-12-07: proven by reading: the eight sons must be banished first, no banish source in the lab -->
| RA-U1 | Submerge 26234 at 3 min, 8 Sons of Flame 12143, yells -1409013 / -1409014 | U | mc-ragnaros-submerge | ok (3 min wait) | boss_ragnaros.cpp:392-412, :445-470 | rows:L341 |
| RA-U2 | Emerge 20568 after 90 s | U | mc-ragnaros-submerge | ok (4.5 min into the fight) | boss_ragnaros.cpp:344-367 | rows:L342 |
| RA-U3 | Ragnaros leaves 2 h after his summon (TIMED_DESPAWN), in combat too | U | mc-ragnaros-despawn-scaled | needs a window: scaled 7200000 -> 90000 (w2 knob Ragnaros.DespawnMs, w1 generic_scripts 4091021 datalong2), restore after | boss_majordomo_executus.cpp:303 | rows:generic 4091021 |
| RA-M8 | early emerge when every son is banished or dead | U | - | ok | boss_ragnaros.cpp:368-390 | rows:L343 |  <!-- 2026-12-07: proven by reading: the same banish source is missing -->
| RA-E1 | hidden: visual NPC 21000 for 95 s (C++) vs stealth aura 21107 (rows) | E | mc-ragnaros-submerge | ok (both worlds keep aura 21107 and summon 21000) | boss_ragnaros.cpp:392-412 | rows:L344 |
| RA-E2 | rows K3: melee to whoever is in reach, threat handed over | E | - | rows-only | - | rows:L639 |
| RA-E3 | rows: a player engaging outside the scripted entry starts the fight | E | - | rows-only | - | rows:L335 |
| RA-M9 | kill yell (not for Domo), slot 9 DONE on death | U | - | ok | boss_ragnaros.cpp:208-220 | rows:L329, L333 |  <!-- 2026-12-07: card mc-ragnaros-done reads slot 9 (1 at aggro, 3 at death); the kill yell needs a player he kills, One is a god: proven by reading; 2026-12-17: card mc-ragnaros-kill-yell judges the yell, One drops god mode after the route and dies to him -->
| RA-E4 | a respawned Ragnaros is set DONE and removed | E | - | cpp | instance_molten_core.cpp:177-180 | - |
| RA-E5 | Submerge 26234 refused path: UNIT_FLAG_SPAWNING and NOT_SELECTABLE are set before the checked cast, so a refused cast leaves him unselectable but not banished and the block reruns every update (DoCast audit #17, class c); the rows path is not yet read against it | E | - | delta/accepted (the owner took B, no row or core change) | boss_ragnaros.cpp:451-454 | rows:L341 |

## Incindis (52145, no slot)

| row | mechanic | class | card | compare | C++ | Rows |
|---|---|---|---|---|---|---|
| I-M1 | Quaking Stomp 42036 (one target), 24..30 s | M | mc-incindis-timers | ok | boss_incindis.cpp:23-29, :121-131 | rows:L286 |
| I-M2 | Fire Nova 42037 1 s after a stomp, retried until it takes | M | mc-incindis-timers | ok | boss_incindis.cpp:107-119 | rows:L287 |
| I-M3 | Molten Bite 42040 every 6 s | M | mc-incindis-timers | ok | boss_incindis.cpp:133-140 | rows:L285 |
| I-M4 | at 50 %: one large 52147 and two small 52146 eggs within 15 yd | M | mc-incindis-eggs | ok | boss_incindis.cpp:99-105 | rows:L288 |
| I-M5 | eggs passive, hatch 42044 / 42042 at once | M | mc-incindis-eggs | ok | boss_incindis.cpp:146-174 | rows:L290-295 |
| I-M6 | home / Reset: eggs gone | M | mc-incindis-reset | ok | boss_incindis.cpp:58-66 | rows:L289 |

## Sorcerer-Thane Thaurissan (57642, no slot)

| row | mechanic | class | card | compare | C++ | Rows |
|---|---|---|---|---|---|---|
| T-M1 | Arcane Rupture 52722 5 s / 6 s; Arcane Barrage 52723 random 10 s / 16 s | M | mc-thane-timers | ok | boss_thane.cpp:36-62 | rows:L355-356 |
| T-M2 | Rune of Power 52724 + 52729 at 5 s, then 75 / 50 / 25 %, yell | M | mc-thane-timers | ok | boss_thane.cpp:97-117, :178-203 | rows:L360-363 |
| T-M3 | Rune of Power refreshed every 2 s after 7 s | M | mc-thane-runes-image | partial: presence of the rune is read, the exact +2 s extension is not judged (DynamicObject.cpp:248-250: Delay subtracts, so -2000 adds 2 s) | boss_thane.cpp:166-176 | rows:L364 |
| T-M4 | raid rune Detonation 52725 / Combustion 52726 alternating every 20 s, yell + raid message | M | mc-thane-timers | ok | boss_thane.cpp:208-229 | rows:L365-366 |
| T-M5 | Mirror Image 52727 at 50 %, image 57643 attacks a random player | M | mc-thane-runes-image | ok (both retry until the cast takes) | boss_thane.cpp:119-148, :205-206 | rows:L367 |
| T-M6 | image casts Rupture and Barrage | M | mc-thane-runes-image | ok | boss_thane.cpp:236-256 | rows:L357-358 |
| T-M7 | aggro yell; death: image and runes gone, yell; home: same cleanup | M | mc-thane-timers, mc-thane-home | ok (death cleanup in mc-thane-timers, home cleanup (evade) in mc-thane-home, q359 w1 10/0/0, w2 10/0/0) | boss_thane.cpp:80-95, :135-159 | rows:L359, L368-369 |

## Basalthar and Smoldaris (65020 / 65021, no slot)

| row | mechanic | class | card | compare | C++ | Rows |
|---|---|---|---|---|---|---|
| TW-M1 | pulling one pulls both | M | mc-twins-pull | ok | boss_twin_golems.cpp:28-38 | rows:L370-371 |
| TW-M2 | health mirrored by percent (damage and heals) | M | mc-twins-health | partial, accepted gap: the heals half is read only (READ-ONLY.md: HealedBy needs a heal landing on a hostile twin, no lab source) | boss_twin_golems.cpp:40-67 | rows:L784, L787 |
| TW-E1 | death kills the twin via pKiller->Kill; no rows death event | E | - | ok (health link flag 0x10, rows:L784/787) | boss_twin_golems.cpp:69-73 | rows:L784, L787 |
| TW-P1 | their spells come from creature_spells (DB), not C++ | P | layer 1 | ok | boss_twin_golems.cpp:80-81 | - |

## Trash (no slot)

| row | mechanic | class | card | compare | C++ | Rows |
|---|---|---|---|---|---|---|
| X-M1 | Firewalker Fire Blossom 19636 + six 19637, Incite Flames 19635 (the success path) | M | mc-trash-fire-blossom | new from the C++, no old card (the refused-cast path is X-E3) | molten_core.cpp:46-115 | rows (11666, 3 events) |
| X-M2 | Ancient Core Hound random debuff, Cone of Fire 19630, bite 19771 / 19319 | M | mc-trash-core-hound-debuff | delta (D20) | molten_core.cpp:142-235 | rows (11673, 13 events) |
| X-M3 | Core Hound pack resurrection after 10 s, else dies | M | mc-trash-core-hound-rise | delta (D17) | molten_core.cpp:253-379 | rows (11671, 8 events) |
| X-M4 | Firelord Incinerate aura, Lava Spawn 19569, Soul Burn 19393 | M | mc-trash-firelord | new from the C++, no old card | molten_core.cpp:398-454 | rows (11668, 4 events) |
| X-M5 | Lava Spawn cap 18 within 100 yd | U | - | cpp | instance_molten_core.cpp:307-313 | - |  <!-- 2026-12-07: proven by reading: 19 Lava Spawns would need 19 creature adds (`.npc add` writes creature rows), no lab aid summons them -->
| X-M6 | Lava Surger Surge 19196 at the farthest player beyond 7 yd | M | mc-trash-lava-surger | ok | molten_core.cpp:470-520 | rows (12101, 2 events) |
| X-E1 | Firelord / Annihilator 50 % swap | E | - | cpp | instance_molten_core.cpp:181-196, :277-292 | - |
| X-E2 | trash removed on create once its boss is DONE (7-day respawns) | E | mc-trash-boss-done-gone | proven green both worlds (q377 2026-12-07, a242d493a) | instance_molten_core.cpp:142-198, :229-315 | rows:L277, L282, L284 |
| X-E3 | Firewalker Fire Blossom: the "casting" spell is checked but the six blossoms are re-armed on every update while it is refused, and each blossom is fired unchecked while the counter drops, so refused blossoms are lost (DoCast audit #15, class b+c); rows: 3 events on 11666, the audit says the event timer is rolled before the script runs (not yet read by me) | E | - | delta/accepted (the owner took B, no row or core change) | molten_core.cpp:82-86, :104-107 | rows (11666, 3 events) |

## Counts

128 mechanic rows (counted 2026-12-12; RA-M6 is M again: mc-ragnaros-might runs it with the bot Mago as the mana player). M 91, E 22, U 14, P 1 (the older note follows: X-E3, MJ-E4, RA-E5 added 2026-12-04 from the DoCast audit), U 15, P 1 (X-M5 carries an M id but is class U; MJ-M9, MJ-M10, MJ-M13, RA-M6, RA-M7, RA-M8, RA-M9 moved from M to U on 2026-12-04: no wire or chat line, a non-GM mana player, banished sons or a raid-length kill is needed). Cards: 20 (MJ-M3..M8, M11, M12, M14..M16 and RA-M1..M5, U1, U2, E1 have one). The 11 rows that were marked for a recheck were read against the C++, the rows and VMaNGOS (REVIEW.md): 0 real differences, 1 nit (G-E2), 10 draft misreads, now corrected.

## Open

- `.lab instance done` for map 409 is proven (r540, mc-lab-aid-proof green on both worlds; `done 0..7` the bosses, `done 23` calls Majordomo). The Majordomo and Ragnaros cards start from `done 23` and walk the real route to Ragnaros (adds killed, gossip, the 70 ticks): the aid never summons him.
- Long timers: Garr's explosion (6 min) is a scaled-constant row for later; Ragnaros's submerge (180 s) and emerge (90 s later) are played for real in mc-ragnaros-submerge (about 12 minutes with the route). Garr's card must not use `.lab instance done 4` (G-E2: no Garr with slot 4 DONE).

## Results (newest run per card, read 2026-12-12 from tortoise-runs, `verdict.md` PASSED / FAILED)

All cards are world-agnostic: one card, run on w1 (rows) and on w2 (C++). Every newest run is green, none is held or `nelze`. `mc-majordomo-adds-immune` was rerun on its current `card.toml` (q1075, 2026-12-12, green on both, 11/0; MJ-M10: a polymorph 118 or a stun 853 on one of the last adds leaves no aura on it).

| card | w1 newest run | w2 newest run |
|---|---|---|
| mc-garr-eruption | w1-20261208-052807 2/0 | w2-20261208-052807 2/0 |
| mc-garr-explode-banished-scaled | w1-20261207-161847 2/0 | w2-20261207-161847 2/0 |
| mc-garr-explode-scaled | w1-20261207-124102 2/0 | w2-20261207-124102 2/0 |
| mc-garr-firesworn | w1-20261208-004840 2/0 | w2-20261208-004840 2/0 |
| mc-garr-separation | w1-20261208-042308 3/0 | w2-20261208-042308 3/0 |
| mc-garr-slot | w1-20261208-005311 4/0 | w2-20261208-005311 4/0 |
| mc-garr-timers | w1-20261208-005620 2/0 | w2-20261208-005620 2/0 |
| mc-geddon-armageddon | w1-20261208-005802 2/0 | w2-20261208-005802 2/0 |
| mc-geddon-armageddon-resist | w1-20261209-065006 2/0 | w2-20261209-065006 2/0 |
| mc-geddon-inferno | w1-20261208-005936 2/0 | w2-20261208-005936 2/0 |
| mc-geddon-slot | w1-20261208-010116 4/0 | w2-20261208-010116 4/0 |
| mc-geddon-timers | w1-20261208-010420 2/0 | w2-20261208-010420 2/0 |
| mc-gehennas-slot | w1-20261208-010608 4/0 | w2-20261208-010608 4/0 |
| mc-gehennas-timers | w1-20261208-010917 2/0 | w2-20261208-010917 2/0 |
| mc-gehennas-zone | w1-20261208-033850 6/0 | w2-20261208-033850 6/0 |
| mc-golemagg-enrage | w1-20261208-011218 2/0 | w2-20261208-011217 2/0 |
| mc-golemagg-rager-heal | w1-20261208-065000 2/0 | w2-20261208-065752 2/0 |
| mc-golemagg-ragers-die | w1-20261208-011506 2/0 | w2-20261208-011506 2/0 |
| mc-golemagg-reset | w1-20261208-042543 2/0 | w2-20261208-042543 2/0 |
| mc-golemagg-slot | w1-20261206-030547 4/0 | w2-20261206-030547 4/0 |
| mc-golemagg-timers | w1-20261208-011908 2/0 | w2-20261208-011908 2/0 |
| mc-incindis-eggs | w1-20261208-012034 2/0 | w2-20261208-012034 2/0 |
| mc-incindis-reset | w1-20261208-012158 2/0 | w2-20261208-012158 2/0 |
| mc-incindis-timers | w1-20261208-012409 2/0 | w2-20261208-012409 2/0 |
| mc-lab-aid-proof | w1-20261206-010746 3/0 | w2-20261206-010746 3/0 |
| mc-lucifron-slot | w1-20261208-012547 4/0 | w2-20261208-012548 4/0 |
| mc-lucifron-timers | w1-20261208-012901 2/0 | w2-20261208-012901 2/0 |
| mc-lucifron-zone | w1-20261208-034139 6/0 | w2-20261208-034139 6/0 |
| mc-magmadar-look | w1-20261208-013143 2/0 | w2-20261208-013143 2/0 |
| mc-magmadar-slot | w1-20261208-013319 4/0 | w2-20261208-013318 4/0 |
| mc-magmadar-spit | w1-20261208-042751 3/0 | w2-20261208-042751 3/0 |
| mc-magmadar-timers | w1-20261208-040712 2/0 | w2-20261208-040712 2/0 |
| mc-majordomo-adds | w1-20261208-014028 2/0 | w2-20261208-014028 2/0 |
| mc-majordomo-adds-immune | w1-20261212-234130 11/0 (q1075, current card.toml) | w2-20261212-234130 11/0 (q1075, current card.toml) |
| mc-majordomo-cache | w1-20261208-014443 2/0 | w2-20261208-014443 2/0 |
| mc-majordomo-gate | w1-20261208-014656 2/0 | w2-20261208-014656 2/0 |
| mc-majordomo-gossip | w1-20261208-014840 3/0 | w2-20261208-014840 3/0 |
| mc-majordomo-reload-click | w1-20261207-144327 1/0 | w2-20261207-144347 1/0 |
| mc-majordomo-reload-fight | w1-20261207-145306 1/0 | w2-20261207-155130 1/0 |
| mc-majordomo-reload-noclick | w1-20261207-144205 1/0 | w2-20261207-144226 1/0 |
| mc-majordomo-restart-write-a | w1-20261207-143443 1/0 | w2-20261207-143500 1/0 |
| mc-majordomo-restart-write-b | w1-20261207-144606 2/0 | w2-20261207-154444 2/0 |
| mc-majordomo-rune-douse | w1-20261208-015236 2/0 | w2-20261208-015237 2/0 |
| mc-majordomo-rune-live-boss | w1-20261209-093250 2/0 | w2-20261209-093250 2/0 |
| mc-majordomo-runes | w1-20261208-043005 2/0 | w2-20261208-043007 2/0 |
| mc-majordomo-teleport | w1-20261208-034427 7/0 | w2-20261208-034427 7/0 |
| mc-majordomo-teleport-second | w1-20261208-034749 7/0 | w2-20261208-034749 7/0 |
| mc-majordomo-timers | w1-20261208-015924 2/0 | w2-20261208-015923 2/0 |
| mc-ragnaros-despawn-scaled | w1-20261207-162815 2/0 | w2-20261207-162815 2/0 |
| mc-ragnaros-done | w1-20261208-020121 4/0 | w2-20261208-020121 4/0 |
| mc-ragnaros-might | w1-20261208-055924 8/0 | w2-20261208-063122 8/0 |
| mc-ragnaros-submerge | w1-20261208-020739 3/0 | w2-20261208-020739 3/0 |
| mc-ragnaros-timers | w1-20261208-035947 3/0 | w2-20261208-035947 3/0 |
| mc-shazzrah-blink | w1-20261208-064634 6/0 | w2-20261208-065434 6/0 |
| mc-shazzrah-slot | w1-20261208-022245 4/0 | w2-20261208-022245 4/0 |
| mc-shazzrah-timers | w1-20261208-022552 2/0 | w2-20261208-022551 2/0 |
| mc-sulfuron-slot | w1-20261208-022728 4/0 | w2-20261208-022728 4/0 |
| mc-sulfuron-timers | w1-20261208-023032 2/0 | w2-20261208-023032 2/0 |
| mc-thane-home | w1-20261208-040504 2/0 | w2-20261208-042036 2/0 |
| mc-thane-runes-image | w1-20261208-064406 2/0 | w2-20261208-065156 2/0 |
| mc-thane-timers | w1-20261208-023655 2/0 | w2-20261208-023655 2/0 |
| mc-trash-boss-done-gone | w1-20261208-024050 2/0 | w2-20261208-024050 2/0 |
| mc-trash-core-hound-debuff | w1-20261208-024330 2/0 | w2-20261208-024330 2/0 |
| mc-trash-core-hound-rise | w1-20261208-041147 2/0 | w2-20261208-041401 2/0 |
| mc-trash-fire-blossom | w1-20261208-024725 2/0 | w2-20261208-024725 2/0 |
| mc-trash-firelord | w1-20261208-055524 2/0 | w2-20261208-055716 2/0 |
| mc-trash-lava-surger | w1-20261208-044448 2/0 | w2-20261208-044448 2/0 |
| mc-twins-health | w1-20261208-025211 2/0 | w2-20261208-025212 2/0 |
| mc-twins-pull | w1-20261208-025338 2/0 | w2-20261208-025338 2/0 |

## Not covered by a card, by design (limits)

- Proven by reading only (no lab aid for the state): MJ-M9, MJ-M10 (add damage ramp and immunities: no wire line), RA-M7 (Lava Burst waves) and RA-M8 (early emerge): the eight sons must be banished and no banish source exists in the lab; RA-M9 yell (One is a god; since 2026-12-17 card mc-ragnaros-kill-yell, One without god mode), X-M5 (the 19th Lava Spawn), TW-M2 (heal half), MJ-M13 (cache back after an hour).
- Rows-only, C++-only or accepted differences, no card: L-E1, G-E2, BG-E1, S-E1, GO-E1, SU-E1, SU-U1, MJ-E1..E4, RA-E2..E5, TW-E1, X-E1, X-E3 (MJ-E4, RA-E5 and X-E3 accepted by).
- Long timers are covered by scaled cards: Garr's explosion (mc-garr-explode-scaled, -banished-scaled) and Ragnaros's despawn (mc-ragnaros-despawn-scaled); the submerge and emerge are played for real in mc-ragnaros-submerge.

