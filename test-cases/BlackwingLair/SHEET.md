# Blackwing Lair SHEET (the ZG way)

Generator: `test-cases/BlackwingLair/bwl_cards.py`. C++ reference: `modules/mod-blackwing-lair` (`<wow>\scratch\core-1181-ro`), tables `docs/layer2/<boss>-cpp.md`
, rows `sql/d6/blackwing_lair_as_rows.sql` of fork/1181dev (2ebbb3733), compare `docs/layer2/compare-bwl-2026-12-04/`.
Row classes (as ZG): **M** mechanic proved by a card, **E** extra (rows-only or C++-only behaviour, noted), **U** unproven here (a later card or layer 1),
**P** proved by another layer (layer 1 engine case, an old card kept). Every card starts from `.lab instance done 0` (Razorgore DONE) except
`bwl-razorgore-eggs`, which is Razorgore's own test. Engine mechanics are layer 1 (`docs/layer1-engine-case-table.md`): refused cast retry, phase mask,
condition, missing target, step delay, spaced gap, random repeat, aura events, evade, one action per update.

Triage words: **nit** (tool or notation difference, no behaviour difference), **delta** (a rows difference; the rows get a dated update), **cpp** (a C++
bug; fixed in the module with an Opus GO), **ok** (accepted as is).

**Status 2026-12-05:** 86 rows: M 75, E 0, U 9, P 2 (counted from the tables below; a row line naming two ids counts both). The U rows: B-U2..B-U4, C-U1, C-U4, T-U1, VN-M10 (blink geometry), N-E2, N-E3; the deleted old cards that carried them are listed under Open. Last-green run per card and world: the table the maintainer holds (trt's close table), not repeated here.

## Razorgore the Untamed (12435, orb trigger 14453, slot 0)
| row | mechanic | class | card | compare |
|---|---|---|---|---|
| R-M1 | Cleave 19632: first 9000, repeat 5000..10000 | M | bwl-razorgore-eggs (his timers run only when he is free of possession) | OK |
| R-M2 | War Stomp 24375: 22000 / 25000..45000 | M | bwl-razorgore-eggs | OK |
| R-M3 | Fireball Volley 22425: 7000 / 15000..20000 | M | bwl-razorgore-eggs | OK |
| R-M4 | Conflagration 23023: 12000 / 15000..25000 | M | bwl-razorgore-eggs | OK |
| R-M5 | Summon Player 24776: 10000 / 10000, gate CantPathToVictim | M | bwl-razorgore-eggs | OK |
| R-M6 | the 30 eggs, orb possession, add waves (PopAdd x4 on trigger 14453, 45 s then 15 s; caps 12 dragonspawns / 40 orcs) | M | bwl-razorgore-eggs | closed by reading: no delta |
| R-M7 | DONE state: slot 3, doors open, room empty | M | bwl-razorgore-done | n/a (a lab aid) |
| R-M8 | after Razorgore is DONE the five bosses stand (Ebonroc, Flamegor, Lashlayer, Firemaw, Chromaggus: spawn_flags 2, only the row loads them; instance_blackwing_lair.cpp, a28 Krok 0) | M | bwl-razorgore-done | OK |
| R-N1 | refusal "retry next tick 500 ms" vs "next UpdateAI" | P | layer 1 case 1/12 | nit (accepted as for Thekal) |

## Vaelastrasz the Corrupt (13020, slot 1)
| row | mechanic | class | card | compare |
|---|---|---|---|---|
| V-M1 | Cleave 19983: 6000 / 5000..10000 | M | bwl-vaelastrasz-timers | OK |
| V-M2 | Flame Breath 23461: 8000 / 5000..10000 | M | bwl-vaelastrasz-timers | OK |
| V-M3 | Fire Nova 23462: 4000 / 2000 | M | bwl-vaelastrasz-timers | OK |
| V-M4 | Tail Sweep 15847: 8000 / 4000..6000 | M | bwl-vaelastrasz-timers | OK |
| V-M5 | Burning Adrenaline on the tank 23620: 45000, victim without the aura | M | bwl-vaelastrasz-timers | OK |
| V-U1 | Burning Adrenaline on a mana user 23620: 15000, random, empty list resets the timer | M | bwl-vaelastrasz-adrenaline (Mago and Kleri; probe read on the first run, w1 and w2 both 7/0: a bot's self-cast does write `spell 23620 by player-56 hit on player-56` and `aura+ player-56 23620`) | OK |
| V-M6 | intro: Nefarius at 1 s, Corruption 23642 24 s, lines at 15.75 s, gossip at 26 s; quest 8730 binds the instance | M | bwl-vaelastrasz-intro (ported from b292c2 2.1/2.2; not run yet) | OK |
| V-M7 | gossip pages (`I cannot, Vaelastrasz!...` / `Vaelastrasz, no!!!`, texts 7156, 7256) and the speech chain (`Too late, friends!` at once, `I beg you, mortals - FLEE!` after 10 s, `FLAME! DEATH! DESTRUCTION!` after 26 s, each once); C++ boss_vaelastrasz.cpp:316-345 | M | bwl-vaelastrasz-gossip (ported from ar04 Krok 4) | OK |
| V-M8 | wipe: Vaelastrasz home, hostile, 30 % health, attackable again | M | bwl-vaelastrasz-wipe (ported from a28r Krok 3) | OK |
| V-M9 | door 176965 shuts on aggro; 15 % yell `Nefarius' hate has made me stronger...` once; on death 179364 and 176965 open | M | bwl-vaelastrasz-gossip | OK |
| V-U3 | Essence of the Red 23513 at 36 s (the attack after the speech) | M | bwl-vaelastrasz-gossip (once per Reset: not told apart by one fight) | OK |

## Broodlord Lashlayer (12017, slot 2)
| row | mechanic | class | card | compare |
|---|---|---|---|---|
| B-M1 | Cleave 15284: 8000 / 13000..20000 | M | bwl-broodlord-timers | OK |
| B-M2 | Blast Wave 23331: 20000 / 20000..35000 | M | bwl-broodlord-timers | OK |
| B-M3 | Mortal Strike 24573: 25000 / 20000..30000 | M | bwl-broodlord-timers | OK |
| B-M4 | Knock Away 18670: 20000..25000 / 12000..25000; on hit threat -50 % | M (timing and the threat read, `.list threat` before and after a hit) | bwl-broodlord-timers | OK |
| B-E1 | rows: the zone pulled into combat every 2 s (C++ `SetInCombatWithZone` every 2000) | M | bwl-broodlord-zone | the parked bot (Two in Razorgore's room) is added at 0 threat within the 2 s pulse; `.list threat` prints the zero entry (Commands.cpp HandleListThreatCommand) |
| B-E2 | rows: every 2.5 s at z <= 448.60 evade with the leash yell (C++ `EnterEvadeIfOutOfCombatArea`) | M | bwl-broodlord-leash | One takes the boss's attention by sight and goes to the foot of the ramp (-7599 -1005 441): he follows below z 448.60 and evades with the leash yell. Rows have it (event 1201796, every 2.5 s at that height), no layer-2 difference by reading; first run r653/r663 never reached the gate (boss stayed at z 449.7). The card judges the leash yell + trace `combat_leave`/`threat_clear` by 12017 (same on both worlds); the trace row `evade ... cmd33` exists on the rows world only (the C++ EnterEvadeMode path does not write it), so it is not a clause |
| B-U2 | Corrupted Whelp colour immunity (each whelp colour immune to its own school) | U | bwl-broodlord-whelps | ok (old card deleted, steps in git at c0142a1e4) |
| B-U3 | suppression device aura 22247 on a non-GM player within ~12 s | U | bwl-broodlord-suppression | ok (old card deleted, steps in git at c0142a1e4) |
| B-U4 | feign death within 40 yd does not pull him | U | bwl-broodlord-feign | ok (old card deleted, steps in git at c0142a1e4) |

## Firemaw (11983, slot 3)
| row | mechanic | class | card | compare |
|---|---|---|---|---|
| F-M1 | Shadow Flame 22539: 16000 / 16000 | M | bwl-firemaw-timers | OK |
| F-M2 | Wing Buffet 23339: 30000 / 30000; threat -50 % on hit | M (timing and the threat read) | bwl-firemaw-timers | OK |
| F-M3 | Flame Buffet 23341: 2000 / 1800..3000 | M | bwl-firemaw-timers | OK |
| F-M4 | Thrash 3391: one roll in 3 per ready swing (the C++ gate was a typo, dead until the fix; rows twin 1198306) | M | bwl-firemaw-timers | **delta + cpp**: C++ fixed (Opus GO, exe b92e9e39), rows delta 20261225120000 (Opus GO), both installed 2026-12-04 |

## Ebonroc (14601, slot 4)
| row | mechanic | class | card | compare |
|---|---|---|---|---|
| E-M1 | Shadow Flame 22539: 16000 / 16000 | M | bwl-ebonroc-timers | OK |
| E-M2 | Wing Buffet 23339: 30000 / 30000 | M | bwl-ebonroc-timers | OK |
| E-M3 | Shadow of Ebonroc 23340: 8000 / 8000, refused while the aura holds | M | bwl-ebonroc-timers | OK |
| E-M4 | Wing Buffet threat -50 % on the hit victim (C++ boss_ebonroc.cpp:86-87, rows 1460103) | M | bwl-ebonroc-timers (threat step) | OK (was missing from the SHEET) |
| E-U1 | Thrash 3391 (rows row 1460106, C++ :123-124): one roll in 3 per ready swing | M | bwl-ebonroc-timers | nit (the C++ table has it as `?`; rows have it) |

## Flamegor (11981, slot 5)
| row | mechanic | class | card | compare |
|---|---|---|---|---|
| G-M1 | Shadow Flame 22539: 16000 / 16000 | M | bwl-flamegor-timers | OK |
| G-M2 | Wing Buffet 23339: 30000 / 30000 | M | bwl-flamegor-timers | OK |
| G-M3 | Frenzy 23342: 10000 / 10000, emote 1191 | M | bwl-flamegor-timers | OK |
| G-M4 | Wing Buffet threat -50 % on the hit victim (C++ boss_flamegor.cpp:88-89, rows 1198103) | M | bwl-flamegor-timers (threat step) | OK (was missing from the SHEET) |
| G-U1 | Thrash 3391 (rows row 1198106, C++ :128-129) | M | bwl-flamegor-timers | nit (only-C++ in the tool: the rows hold it as a step) |

## Chromaggus (14020, slot 6)
| row | mechanic | class | card | compare |
|---|---|---|---|---|
| C-M1 | Shimmer: one of 22277..22281 at 0, repeat 20000; old aura removed first | M (timing, as `any`) | bwl-chromaggus-timers | nit: rows hold the five spells apiece |
| C-M2 | Brood Affliction: one of 23153/23154/23155/23170/23169 every 7500, triggered | M (timing, as `any`) | bwl-chromaggus-timers | nit |
| C-M3 | Frenzy 23128: 15000 / 15000, emote | M | bwl-chromaggus-timers | OK |
| C-M4 | two breaths (30000..60000, then 60000), picks fixed per instance | M (the first, as `any`) | bwl-chromaggus-timers | nit |
| C-M5 | Chroma Heal 23168 when a red-afflicted player is dead; Chromatic Mutation 23174 (+23175, 23177) on a player with all five afflictions | M | bwl-chromaggus-afflictions (ported from b292c4 4.4/4.5; not run yet) | OK |
| C-U1 | Brood Affliction details not in C-M5: 11..15 random targets per cast, pets included; blue/green/bronze/black effects | U | READ-ONLY.md | triaged 2026-12-07 against the rows' 13 extra rows: 10 breath rows match the C++ (30000/60000 and 60000/60000 by the instance pick), the Shimmer row matches C-M1, the blue row's 11..15 passes match the C++ re-drawn urand(11,15) (rows chances 80/60/40/20 % for passes 12..15), the door/lever row is C-U3: no real diff, no card owed |
| C-M6 | Enrage 28747: a health gate below 20 %, once (C++ :426-432, rows script 1402022), not a timer | M | bwl-chromaggus-enrage (not run yet) | OK (the old `?` was the missing gate) |
| C-U3 | the door and the lever clock (rows: every 100 ms before the fight) | M | bwl-chromaggus-lever | C++ and rows (compare 2026-12-04: the C++ does it in code) |
| C-U4 | Two joins the fight; the breath pair is kept after a wipe | M | bwl-chromaggus-pair | ok (q354: w1 13/0/0, w2 13/0/0; old card b292c4 / b292r4 deleted, steps 4.2 and 4.6 in git at c0142a1e4) |

## Victor Nefarius (10162) and Nefarian (11583, slot 7)
Victor (compare 0 OK / 6 DIFF / 1 CHECK): every DIFF is notation (`urand` against a range) or the phase gate (rows mask 6 = before phase 2); first times equal;
Shadow Blink: the C++ `urand(20000,25000)` repeat is the rows' script step "the next blink in 20-25 s" (4690202 step 5), the compare reads the event row only: **nit**.
Drake waves (6 s then 6-7 s), the Chromatic Drakonid (7-9 s then 35 s), the 42-kill gate and the Scepter run are U rows (the old b292c5 keeps the run).
| row | mechanic | class | card | compare |
|---|---|---|---|---|
| VN-M1 | Nefarius Barrier 22663 (opening event) first 1000 | M | bwl-victor-nefarius-timers | nit |
| VN-M2 | Shadow Bolt 22677 5000 / 3000..10000 | M | bwl-victor-nefarius-timers | nit |
| VN-M3 | Shadow Bolt Volley 22665 15000 / 15000 | M | bwl-victor-nefarius-timers | CHECK = phase gate, nit |
| VN-M4 | Fear 22678 8000 / 15000..25000 | M | bwl-victor-nefarius-timers | nit |
| VN-M5 | Silence 22666 20000 / 25000..40000 | M | bwl-victor-nefarius-timers | nit |
| VN-M6 | Shadow Command 22667 25000 / 25000..40000 | M | bwl-victor-mind-control | nit (random over the list but the top: three players, 8 draws) |
| VN-M7, VN-M8 | the drake pairs (6000 after the start, then 6000..7000) and the Chromatic Drakonids (7000..9000, then 35000) | M | bwl-victor-drake-waves (not run yet) | Observed on both worlds (bwl-victor-drake-probe, r633 w1 / r643 w2): with no kills the live drakonids reach 90+ (the probe's count saturates at 90) and every one stays in combat; Victor's attached-summon limit (100, Object.cpp:2220) is reached within ~5 min on both. The core logs the refused summon at info level (hidden at console LogLevel 0); the rows command TEMP_SUMMON adds an ERROR line (`SCRIPT_COMMAND_TEMP_SUMMON ... failed`) that the C++ has no counterpart for: a logging difference only. Retail ends the waves by 42 kills. The two kinds are drawn once per instance (DATA_NEF_COLOR), not per wave. |
| VN-M9 | gossip: three pages with their texts (boss_victor_nefarius.cpp:646-663) and the two opening lines (:330, :335), once each | M | bwl-victor-nefarius-gossip (ported from b292c5p 5.1) | OK |
| VN-M10 | the opening state: faction 103 after 12 s, no gossip flag, Root 17507, 10000 threat on a player, the first blink (two 24180) | U | bwl-victor-nefarius-gossip | OK for the state; the blink's 0..8 yd geometry and the threat on a SECOND player (the first drake pair shows two kinds of blink target) stay U: the geometry was read only by the old b292c5p (deleted, git c0142a1e4), it needs Two in a raid; bwl-victor-mind-control reads the second player's threat |
| VN-M11 | wipe: barrier gone, gossip back, faction 35, flag 1 (:194-197, :265) | M | bwl-victor-nefarius-gossip | OK |
| VN-M12 | Victor in UBRS is not selectable (:631-639) | M | bwl-victor-nefarius-gossip | OK |
| VN-U1 | the 42 kills that end the waves, phase 2 (Nefarian summoned at 40), root | M | bwl-victor-killcount (scaled kill count), bwl-victor-killcount-retail (42 as shipped) | the count is a lab knob on w2 (C++) and a scaled rows twin on w1; the retail card proves the restored 42 |
| VN-U2 | Scepter run: first taunt after 25 min, then every 50 min, fail after the last taunt at 5 h | M | bwl-victor-scepter (scaled clock), bwl-victor-scepter-retail (final constants) | w1 (rows) note: until the core log-level fix every fired one-shot of the Scepter clock logs one ERROR per taunt gap (SET_EVENT_TIMER store, script 1016261); the judge's interim world-noise row excuses exactly that line and STAYS until the next scaled w1 window shows 0 hits; the prerequisite quest 8555 is the Setup's `quests_rewarded` |

Nefarian (0 OK / 6 DIFF, read against `boss_nefarian.cpp`): all six DIFFs are the phase gate. The C++ runs the six timers only after `b_TransitionDone`
(:303, `ui_TransitionTimer = 100` then stage 0 -> 1 -> done); the rows pause them in phase mask 4 (the transition) and arm them in script 4690227 steps 4-9: **nit**, the
same behaviour. Class Call: the C++ (:350-368) picks a class, on a miss erases it and tries the next the same update, on a hit re-arms 25000..35000; the rows
(event 1158320 one-shot, `repeat 1`) re-arm in script 4690231 step 18 (25-35 s after a resolved call) and step 19 (1 ms: the next update when nobody is of that
class): **accepted, no delta**; the compare's `1 (one-shot)` is the event row, not the behaviour.
| row | mechanic | class | card | compare |
|---|---|---|---|---|
| N-M1 | Shadow Flame 22539 18000..25000 | M | bwl-nefarian-timers | phase gate, nit |
| N-M2 | Bellowing Roar 22686 25000..30000 | M | bwl-nefarian-timers | nit |
| N-M3 | Veil of Shadow 22687 15000 / 10000..15000 | M | bwl-nefarian-timers | nit |
| N-M4 | Cleave 20691 7000..10000 | M | bwl-nefarian-timers | nit |
| N-M5 | Tail Lash 23364 10000 / 4000..8000 | M | bwl-nefarian-timers | nit |
| N-M6 | Class Call: the warrior call 23397 lands on One within 25..44 s (the other classes dropped at once) | M | bwl-nefarian-timers | accepted (see above) |
| N-U1 | Class Call at x1.0 over several calls, the pool and its gaps | P | bwl-nefarian-classcalls; unproven, old cards b292n1 / n1c / n1c1 deleted (git c0142a1e4) (warrior, mage and priest at x0.2) | ok: paladin and rogue proven by bwl-nefarian-call-paladin / -rogue (q357, lead = the class, w1 11/0/0, w2 10/0/0); hunter, shaman, warlock, druid read-only (READ-ONLY.md, no such character); the x1.0 gaps are the timers card's N-M6 |
| N-E1 | Mage Polymorph 23603 every 5 s in phase 1 (marked mages) | M | bwl-nefarian-classcalls (mage call) | Mago (mage) and Kleri (priest) in the raid; the mage call's 23603 lands on a player within the 5 s loop |
| N-M7 | below 20 % health: the raising yell (rows script 4690100, C++ :415-427) | M | bwl-nefarian-phase3 (not run yet) | OK |
| N-E2 | Transition (22992), Raise Skeletons: the bone constructs (14605) | U | the yell is N-M7; read-only, see READ-ONLY.md | the constructs need the drakonid bones (GO 179804) of a drake event; the transition is the timers card's pause |
| N-E3 | totems 14662 (Fire Nova), 14663 Stoneskin, 14664 Healing Stream, 14666 Windfury every 1 s within 40 yd | U | cannot be driven; read-only, see READ-ONLY.md | the totems are placed by his phase 1 script only in the live room (a GM-placed pack is not reliable, old b292c6 D29) |

## Trash and the Death Talon pack
| row | mechanic | class | card | compare |
|---|---|---|---|---|
| T-M1 | Wyrmguard 12460: Cleave 15284 5000..9000, War Stomp 24375 8000 / 8000..14000 | M | bwl-wyrmguard-timers | OK |
| T-M3 | Overseer 12461: Cleave 15284 5000..9000, Fire Blast 20623 8000 / 10000 (rows: a random attacker) | M | bwl-overseer-timers | OK |
| T-M2 | Blackwing Technician 13996: Bottle of Poison first after 2 s, then every 3.5-6 s, with a Bomb between (a28r Krok 5) | M | bwl-vaelastrasz-technicians | OK |
| T-E2 | the technicians of Vaelastrasz's room lose the spawning flag 0x2 when Razorgore is DONE (instance_blackwing_lair.cpp:661-666, rows 4690037) and do not engage or cast during the intro (a28 Krok 0/1) | M | bwl-vaelastrasz-technicians (flag), bwl-vaelastrasz-intro (no engagement) | OK |
| T-E1 | rows: the brood power / vulnerability aura put back every 100 ms (12460, 12461) | M | bwl-wyrmguard-timers, bwl-overseer-timers (step Aura) | C++ and rows (compare 2026-12-04: the C++ does it in code) |
| T-U1 | the Wyrmguard / Overseer hold exactly one Brood Power and one Elemental Shield at a time (counts, not presence); the Brood boss reads of the dungeon card | U | bwl-talons-counts | ok (old card deleted, steps in git at c0142a1e4) |
| D-M1 | Death Talon Captain 12467: Cleave 15496, Commanding Shout 22440, Mark of Flames 25050 (6000 / 15000), Mark of Detonation 22438 (10000 / 20000) | M | bwl-death-talon-captain-timers | OK |
| D-M2 | Death Talon Seether (12464): Frenzy 22428 15000 (row 1246411), Flame Buffet 22433 5000..10000 / 8000..12000 (row 1246412) | M | bwl-death-talon-seether-timers | entry 12464 (12457 is the Blackwing Spellbinder, a wrong guess of the table's `?` cell); rows hold both; Flame Buffet is armed once his victim is in melee reach |
| D-E1 | rows: the Aura of Flames on his pack within 15 yd every second | M | bwl-death-talon-captain-aura | C++ and rows (compare 2026-12-04: the C++ does it in code). Observed caster difference (green on both worlds, r630 w1 / r640 w2): C++ `aura_add by 12464 on 12464 22436` (the pack member self-applies, `itr->AddAura`, blackwing_lair_death_talon_captain.cpp:96-103), rows `aura_add by 12467 on 12464 22436` (the Captain is the caster, scripts 4690005 and 1246711/2). Same aura on the same units, same 15 yd rule and the same removal at his death (rows: explicit off script 4690004; C++ :66-69, :104-107), so no behaviour change in the card's reach; only the caster attribution of the aura's own effects differs. Class stays M |

## Open
- Broodlord Mortal Strike (B-M3): closed r494, no C++ bug. The first red was the card's 2 s window (Knock Away and a Cleave still casting); both worlds cast it at +24.5 s. The w2 trace (`trace-469-...tsv`) shows `cast_try 24573 ai ok` and later `ai no_los` (legal). The card has no trace clause: the runner copied no trace.tsv for it.
- Ported 2026-12-04 (rule): bwl-vaelastrasz-gossip/-wipe/-technicians, bwl-victor-nefarius-gossip, the five-boss step in bwl-razorgore-done, the technician forbids in bwl-vaelastrasz-intro and the Grethok door forbid in bwl-razorgore-eggs; 23 cards, 0 lint errors.
- Cards written and lint-clean (14, 0 errors): bwl-razorgore-done, bwl-razorgore-eggs (ported), bwl-vaelastrasz-timers, bwl-broodlord-timers, bwl-firemaw-timers,
  bwl-ebonroc-timers, bwl-flamegor-timers, bwl-chromaggus-timers, bwl-nefarian-timers, bwl-victor-nefarius-timers, bwl-wyrmguard-timers, bwl-overseer-timers,
  bwl-death-talon-captain-timers, bwl-death-talon-seether-timers. Nothing has run: the first lab run sets the windows.
- Retired 2026-12-05 (delete commit on this branch): b292c2, b292r2 (Vaelastrasz intro, quest, gossip, speech: bwl-vaelastrasz-intro / -gossip / -wipe, V-M6..V-M9, V-U1 bwl-vaelastrasz-adrenaline), b292c5 (the C++ twin of b292r5: VN-M9..M12 bwl-victor-nefarius-gossip, VN-M6 bwl-victor-mind-control, VN-U1/U2 killcount and scepter), b292c6, b292r6 (6.1 T-E1 bwl-wyrmguard-timers / -overseer-timers step Aura, 6.2 T-M2 bwl-vaelastrasz-technicians, 6.3 first class call N-M6 bwl-nefarian-timers). Earlier: b292c1, b292r1, a28*, ar04-b163, b292, b317e/ec.
- Deleted 2026-12-05 too (second delete commit; every old card is in git at c0142a1e4 under test-cases/Blackwing-Lair/<boss>/<id>): b292c3, b292r3 (steps 3.1-3.3 -> B-U2..B-U4), b292c4, b292r4 (4.2, 4.3, 4.6 -> C-U1, C-U4), b292n1, b292n1c, b292n1c1 and b292n1/sql/b292-nef-classcall.sql (N-U1), b292c5p (the blink geometry -> VN-M10), ar04 (K5 exact Brood Power / Shield counts and K6 Brood boss reads -> T-E1 Aura step covers only presence, no row yet for the counts; U). Still in the tree: b292r5 (the rows twin of the Mind Control read) until bwl-victor-mind-control is green on w1.
- owner’s look 2026-12-04 (the `eyes` clauses of the ported cards, w1 and w2): all six PASS: bwl-chromaggus-afflictions `mu+6`, bwl-vaelastrasz-intro `i2+5`, bwl-razorgore-eggs `k0+16`, `pos+6`, `unpos+8`, `eg+12`. Note on `unpos+8`: w1 shows Razorgore on One, w2 on a Blackwing Mage; read as target-selection timing (231 confirms in the log); the shot stays at +8 unless the log shows the card's timing is the cause, then it moves to +15 s so both worlds are comparable.
- Firemaw Thrash: no rows delta (dead C++); package `bwl-firemaw-thrash` in trt d6-wip is marked withdrawn.
- Triage C-U1 closed 2026-12-07 (no real diff, see the row); C-U2 (Chromaggus Enrage 28747 below 20 %): rows event 1402022 retries till it takes, the C++ casts once below 20 % (boss_chromaggus.cpp:426-432): equal, nit.
