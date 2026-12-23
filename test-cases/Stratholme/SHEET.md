# Stratholme (map 329): the audit sheet

Opus 5.5, 2026-11-07 (board SH1, EPIC10.23). Same structure as `test-cases/Blackrock-Spire/SHEET.md`,
`test-cases/Scholomance/SHEET.md` and `test-cases/The-Black-Morass/SHEET.md`. the owner’s rule of 2026-11-01: a dungeon is covered
by its module, every boss, event, scripted NPC and object; measure the C++ first, then make the rows identical (rows that differ from
the C++ are a rows defect unless the C++ is proven wrong). Row ids (BR4, AN6, DB7 ...) are cited in the quotes of the cards to be
generated; D-numbers are the parity differences of section 1.25. It covers the whole module `modules/mod-stratholme` (24 registered
names from 14 `AddSC`). On the Live side: Cannon Master Willey and his gate, the riflemen and the cannons; the courtyard guardsman
and Timmy the Cruel; Grand Crusader Dathrohan / Balnazzar with the skeletons; the attunement Dathrohan (2000092) and the horsemen's
spirits; the postboxes and Postmaster Malown; the Unforgiven; rat trap A; the Spectral and Ghostly Citizens with the Restless and
Freed Souls; the supply crates; Atiesh. On the Undead side: Magistrate Barthilas; Aurius and The Medallion of Faith; the gauntlet
gate and the Baron's 45-minute run with Ysida; Baroness Anastari, Nerub'enkan, Maleki the Pallid and their ziggurats; the three
Ash'ari Crystals and the two ports; the thirteen abominations, Ramstein, the slaughter and the Black Guards; Baron Rivendare's
doors; rat trap B. Also the dead files and the base data these lean on (the way in, the quests, the trash).

**Count:** 134 mechanic rows: M 123, E 6, U 5 (118 M read by a card). **Cards: 19** (st-willey, st-timmy, st-balnazzar,
st-attunement, st-postmaster, st-unforgiven, st-traps, st-citizens, st-crates, st-atiesh, st-barthilas, st-anastari,
st-nerubenkan, st-maleki, st-crystals, st-ramstein, st-ramstein-walk, st-baron-run, st-baron-clock-scaled), none built. **Rows:** the whole module
**exists** as rows on fork/1181dev (`sql/d6/stratholme_as_rows.sql`, 1577 lines) for all 24 registered names. They need the
b284 / b287 core tables (`instance_data_slot`, `gameobject_spawn_state`, `map_player_script`, `aura_event_script`, conditions 62).
**D: 24** (rows defects 4, all fixed by sh-rows, trt 00add1e7: D1 medium, D2, D8 low, the 1610040 leak low; module wrong 5; open 1; accepted 12; none 3). **Module defects (SH2): 23 items**
(high 1, medium 1, low 18, trivial 1, doc 1, open 1). The world-crash item is SH2 item 1: the attunement's `SummonAdds`, whose
author wrote "TODO: Crashes the server" (`sca:151`). It is reached at 75 % on a C++ world.

The rows cites below are on 1181dev 156b0b977/07c545e92 and shift once sh-rows (trt 00add1e7) is merged.

Research only: no run, no MySQL. Live-only facts are open SELECTs in section 6 (literal, for the lab) and lab questions in section 7
(for the lab). Sources:

- **C++** = `modules/mod-stratholme/` on fork/1181dev 156b0b977. It was read by `git show fork/1181dev:<path>` in
  `<wow>\source\tortoise-wow_AIBot\tortoise-wow`. This worktree is tc/sh1-sheet off fork tc/cards-new-way 798429b8c, whose `src`
  differs. The module's last change is 5684c2054 of 2026-10-25 (B287). It holds about 4700 lines of C++:
  - `ldr` = `src/mod_stratholme_loader.cpp` (50 lines): conf `mod-stratholme.Enable`, default true (`ldr:30`). The startup line
    is "[mod-stratholme] Stratholme's scripts registered from the module" (`ldr:49`) or "[mod-stratholme] disabled by
    mod-stratholme.Enable -- no script registered" (`ldr:32`). The fourteen `AddSC` are at `ldr:35-48`.
  - `h` = `src/stratholme.h` (44): the data types (`TYPE_BARON_RUN` 0, `TYPE_BARONESS` 1, `TYPE_NERUB` 2, `TYPE_PALLID` 3,
    `TYPE_RAMSTEIN` 4, `TYPE_BARON` 5, `TYPE_CRISTAL_ALL_DIE` 6, `TYPE_EVENT_AURIUS` 7, `TYPE_RAMSTEIN_EVENT` 8,
    `TYPE_POSTMASTER` 9, `TYPE_UNFORGIVEN` 10, `TYPE_CRISTAL_DIE` 12); quest 8945; the Ultimatum auras 27861 / 27863 / 27864 /
    27865; 24627 Summon Postmaster Malown; 11142 the Undead Postman.
  - `inst` = `src/instance_stratholme.cpp` (1121):
    - the GO and NPC ids `inst:7-63`, the trap spots `inst:65-69`, the Unforgiven's spot `inst:76`;
    - `StartSlaugtherSquare` `inst:185-212`;
    - `OnCreatureCreate` `inst:229-271` (the Baron not selectable `inst:233-237`);
    - `OnGameObjectCreate` `inst:273-342` (the gauntlet gate locked `inst:280-283`; ziggurat 1 reads `TYPE_NERUB` `inst:290`);
    - `OnCreatureDeath` `inst:344-407` (the Black Guards, the chest);
    - `SetData` `inst:450-720` (the run `inst:450-486`, the ziggurats `inst:487-507`, Ramstein `inst:508-585`, the Baron
      `inst:586-650`, the crystals `inst:657-661`);
    - `Load` `inst:729-742`;
    - the unused rat functions `inst:745-797`;
    - `MoveAbomnationMob` `inst:799-820`;
    - `Update` `inst:822-1060` (the Unforgiven, the traps `inst:850-858`, the 45-minute clock, the slaughter timer
      `inst:1000-1033`, Ysida's reward);
    - `SummonRamstein` `inst:1061-1070`, `DoGateTrap` `inst:1071-1090`, `DoSpawnPlaguedCritters` `inst:1092-1104`;
    - the registration `inst:1112-1119`.
  - `str` = `src/stratholme.cpp` (719): `go_gauntlet_gate` `str:22-34`; the postboxes `str:40-68`; the Freed Soul `str:80-110`;
    the Restless Soul `str:122-183`; the citizens `str:195-295`; the crystal `str:301-365`; the dead `mobs_rat_pestifere`
    `str:371-628` (its registration commented out, `str:707-712`); the supply crate `str:634-672`; the registrations
    `str:679-714`.
  - The boss files:

    | Tag | File | Lines |
    |---|---|---|
    | `ana` | `src/boss_baroness_anastari.cpp` | 282 |
    | `bal` | `src/boss_dathrohan_balnazzar.cpp` | 399 |
    | `bar` | `src/boss_magistrate_barthilas.cpp` | 125 |
    | `mal` | `src/boss_maleki_the_pallid.cpp` | 178 |
    | `ner` | `src/boss_nerubenkan.cpp` | 179 |
    | `pm` | `src/boss_postmaster_malown.cpp` | 156 |
    | `ram` | `src/boss_ramstein_the_gorger.cpp` | 123 |
    | `tim` | `src/boss_timmy_the_cruel.cpp` | 179 (Timmy and `npc_crimson_guardsman`) |
    | `wil` | `src/boss_cannon_master_willey.cpp` | 316 (Willey and `go_scarlet_cannon`) |
    | `ati` | `src/boss_atiesh.cpp` | 142 |
    | `aur` | `src/stratholme_aurius_phantoms.cpp` | 208 (`npc_Aurius`, `spell_haunting_phantoms`) |
    | `sca` | `src/boss_sc_attunement.cpp` | 433 (`duplicate_dathrohan_balnazzar`, `npc_horsemen_spirit`) |
    | `bsh` | `src/boss_order_of_silver_hand.cpp` | 161 (compiled, never registered) |

  - The README is 51 lines and the conf is 12. README:31 says "26 script names (27 `Name =` lines)". The module has 26 `Name =`
    lines and 24 registered names. README's "Module off" section and :38-39 still speak of `module unload` (doc, SH2 item 23).
- **rows** = fork/1181dev 156b0b977. `rows` = `sql/d6/stratholme_as_rows.sql` (1577 lines). Its sections:
  - the header, with its deliberate differences numbered 1-18 (`rows:1-78`);
  - the prelude tables `rows:80-121`; `ai_name` `rows:123-146`; conditions `rows:148-256` (230000 type 62 at `rows:224`);
    `broadcast_text` 329201-329230 `rows:258-278`; the base rows taken away `rows:280-295`;
  - `creature_ai_events` `rows:300-431`:

    | Lines | Events |
    |---|---|
    | 304 | trigger 16100 |
    | 305-307 | the souls |
    | 308-329 | the citizens |
    | 330-331 | the crystal |
    | 332-343 | Willey |
    | 344-350 | Atiesh |
    | 351-359 | Barthilas |
    | 360-366 | Maleki |
    | 367-370 | Nerub'enkan |
    | 371-377 | Malown |
    | 378-382 | Ramstein |
    | 383-384 | Timmy |
    | 385-389 | the guardsman |
    | 390-401 | Dathrohan / Balnazzar |
    | 402 | the Baron |
    | 403 | the Black Guards |
    | 404-410, 431 | Aurius |
    | 411-417 | Anastari |
    | 418-421 | 2000092 |
    | 422-429 | the horsemen's spirits |

  - `creature_ai_scripts` `rows:432-672`;
  - `generic_scripts` `rows:673-1192`:

    | Lines | Script |
    |---|---|
    | 852-856 | 3291005, Ramstein called |
    | 870-913 | 3291003, the slaughter |
    | 919-924 | 3291015, the run won |
    | 929-934 | 3291002, the run started |
    | 935-945 | 3291023, the clock |
    | 1041-1143 | the traps |
    | 1144-1150 | 3291036, the Unforgiven |
    | 1150-1171 | the Haunting loops |
    | 1171-1189 | Aurius |

  - `gameobject_scripts` `rows:1193-1290`; `quest_end_scripts` 5122 `rows:1291-1297`;
  - `map_player_script` (3291029 trap A, 3291035 trap B, 3291037 the Unforgiven) `rows:1298-1315`;
  - `aura_event_script` (16336 → 3291045, 17405 event 1 → 3291053) `rows:1316-1327`;
  - the steps added to base scripts `rows:1328-1514` (the abominations, the Black Guards, the Mindless Undead, the Baron's
    1044001 / 1044003);
  - quest 5122's CompleteScript `rows:1515`; `gameobject_spawn_state` `rows:1516-1538`; `instance_data_slot` map 329 slots
    0-17 without 11 `rows:1539-1577`.

  The restore is `sql/d6/stratholme_restore.sql` (293 lines, for t1_* lab worlds only). The generator is the trt repo's
  `scripts/tier2/stratholme.py` (1307 lines). Its spec is `Claude outputs/b287-stratholme-rows-spec.md`.
- **Core** (fork/1181dev):
  - `CreatureAISelector.cpp`: a script found by name comes first, then `ai_name`.
  - `CreatureEventAI.cpp:1759-1760`: a timer counts down only while its phase is allowed
    (`if (!(i.Event.event_inverse_phase_mask & (1 << m_Phase))) i.Time -= m_EventDiff;`). A blocked phase freezes a timer;
    the 500 ms tick's SPACED / PRECISE events freeze the same way. This is D1's root.
  - `ThreatManager.cpp:650-653`: `addThreatDirectly` returns on a null victim, so Anastari's threat loop is not a crash.
- **Same on both sides** (`sql/base` on fork/1181dev, parsed offline):
  - `map_template` 329 (script `instance_stratholme`);
  - the `areatrigger_teleport` entries, all level 45:
    - 2214 "Back Entrance" to 3590.87 -3643.22 138.491 (the Undead side);
    - 2216 "Right Entrance" to 3392.92 -3395.03 143.135 (the Live side);
    - 2217 "Left Entrance" to 3392.84 -3364.44 142.965 (the Live side);
  - `creature_template` and `creature` of the module's entries and of the base units (1.1);
  - `gameobject` of the gates, ports, ziggurats, traps, cage, postboxes, cannons and crates (1.2).
- **Old cards** = the 25 `card.toml` under `test-cases/Stratholme/` (5143 lines; read; section 2).

World convention: ONE card per boss or event, the same file run on two worlds.

- A C++ world is i1 / i2 / w2, with mod-stratholme loaded.
- A rows world is i3 / w1: the module not loaded, `rows` applied, the b284 / b287 core.
- The world picks the mode; the card neither cleans nor switches it: no `module load/unload`, no clean/restore SQL, no
  `.reload`, no `[env] d6` pin, no `c` / `i3` twin, no `.event`.
- The C++ is the reference unless proven wrong (A16): a red rows run beside a green C++ run is a rows defect (section 8.2).
  Where the C++ is proven wrong, the card is written to the meant behaviour and the expected reds are listed (section 5).
- A premise failure is "nelze posoudit", not red.
- Every card lists both of its runs (green once on a C++ world and once on a rows world).

The rows header (`rows:5-8`, `rows:11`) and the generator's docstring (`stratholme.py:33-39`) still say "mod-stratholme is
the switch ... `module unload`". That is stale since; sh-rows (trt 00add1e7) removes the `module unload` text (a rows doc defect, fixed, 8.2); no card unloads.

**Lab facts every card keeps.**

- **The 20 s unload.** The lab worlds (i2 / i3) run Instance.UnloadDelay 20000 ms. An instance empty for more than 20 s
  unloads, and `Load` (`inst:729-742`) turns every IN_PROGRESS into NOT_STARTED; the rows slots with flag 1 do the same.
  No card leaves the instance for more than 20 s while it still reads; a relog is never part of a card.
- **Melee is not in wire.log.** A melee read comes from the combat log (`attack start`, the hit lines), never from wire.log.
- **The walk cap.** The host caps one `walk_to` at 150 yd (a straight walk: the forward key held, no navmesh), so the
  generator splits every longer walk into legs (the Live side to Willey is about 430 yd). FD1: a leg of more than 90 yd goes
  over a street chain of creature spawn spots (each with one standable floor and open sky above, edges of 90 yd or less, kept
  only where the chain is at most 120 yd and 1.15 times the straight line); a leg with no chain is direct only up to 140 yd.
  Each leg's FALLBACK hop lands on its own spot. A spawn standing more than 6 yd over the median z of the spawns within 30 yd
  (a balcony, a wall walk, a stair top) is no street point (review sh-floor: the Crimson Gallant 52129 on a terrace 17.6 yd
  over the Bastion's floor was st-attunement / st-balnazzar's leg 6; the leg now ends at 54116's spot on the hall floor).
- **The floor under every teleport point (FD1).** `.go xyz` takes z as written: a z under the floor is an undermap recall, a z
  well above it is a free fall. Every literal `.go xyz` of the 18 cards stands at z = floor + 0.25 (rounded to 0.01), where
  floor is the one standable floor within 2 yd of the written z in the server's vmaps (`vmapfloor.exe`; a floor with another
  less than 2 yd above it is a slab's underside and does not count). The table is `st_floor.tsv` (checked in; the exe runs
  only to fill it, `st_cards.py --floors`); `st_cards.py --check` fails on any point that is not in it or not at floor + 0.25.
  The stands that moved for it: the staging points (Live 3392 -3440 144.72, Undead 3237.46 -4045 108.9 on map 0, in the
  tunnel), trap A's and trap B's step-off 8 yd north-east of the spot (south and north are walls), the Unforgiven's stand
  and walk-out 25 / 30 yd south of his spot (west is the wall), the slaughter square's leg z 115.23.
- **`.npc summon` with GM off pulls at once.** The two summoned units (2000092 and 16387) are summoned with GM off; the summon
  is the pull's anchor `a`.
- **Long timers.** The Baron's 45 minutes run at a tenth in st-baron-clock-scaled (A39 / A53: a lab-only scaled constant, the
  scaled-constant flag, live and restore proven; the full-length r273 green stands); every other card has no long timer (7.3).

**World proof.** Every Setup makes one W2 read: `.npc aiinfo` at the card's module unit, waiting for its `AIName: ` reply.

- On a C++ world it shows the module's class. The expected names (`boss_cannon_master_willeyAI`, `npc_crimson_guardsmanAI`,
  `boss_dathrohan_balnazzarAI`, `boss_magistrate_barthilasAI`, `boss_maleki_the_pallidAI`, `boss_nerubenkanAI`,
  `boss_baroness_anastariAI`, `boss_postmaster_malownAI`, `boss_ramstein_the_gorgerAI`, `npc_AuriusAI`,
  `mobs_spectral_ghostly_citizenAI`, `mobs_cristal_zugguratAI`, `duplicate_dathrohan_balnazzarAI`, `boss_atieshAI`) are
  guesses from the struct names; the first C++ run records the exact spelling of each.
- On a rows world it shows `CreatureEventAI`.
- Cards whose module unit is summoned later read W2 at a standing unit of the same module:
  - st-postmaster, st-unforgiven, st-crates, st-traps (A) at the nearest Spectral or Ghostly Citizen;
  - st-attunement and st-atiesh at Dathrohan 10812 or a citizen;
  - st-ramstein at an abomination's neighbour, the crystal 10415 (the abominations run base EventAI on both worlds);
  - st-baron-run and st-baron-clock-scaled at the gate (W2 at Aurius 10917, read from the gate's near side).
- W3 (the AI name) is recorded in the same reply.

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes or an event / a chance, **U**
unobservable (the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or
"none" and why.

Marks:

| Mark | Event |
|---|---|
| `a` | the pull (One's first swing, or the summon) |
| `h1`, `h2` ... | the health pushes |
| `e` | an evade |
| `p2` | a second pull |
| `d` | a death |
| `s` | the use / crossing |
| `t` | the transform yell |
| `g` | the gate's use (the run's start) |
| `k1`..`k13` | the abomination deaths |
| `c1`..`c3` | the crystals' falls |
| `b1`..`b3` | the postboxes |
| `x` | the instance entry |
| `tc0` / `tce` | the trash clear |

Others are named in 5.1.

## 1. Inventory

### 1.1 Units (map 329, `sql/base`)

| Entry | Name | Script / AI on a C++ world | On a rows world | Spawns | Notes |
|---|---|---|---|---|---|
| 10997 | Cannon Master Willey | `boss_cannon_master_willey` (`wil`) | EventAI 1099701-1099742 | 1 (54433 at 3573.57 -2937.31 125.09) | his gate 24059 |
| 11054 | Crimson Rifleman | base | base | summoned, 3 every 10 s | `wil:187-239` (entry: 6.2) |
| 10418 | Crimson Guardsman | `npc_crimson_guardsman` (`tim`) | EventAI 1041811-1041840 | 17; 54070 at 3664.29 -3157.06 128.36 | 54070 brings Timmy |
| 10808 | Timmy the Cruel | `boss_timmy_the_cruel` (`tim`) | EventAI 1080811-1080812 | summoned (3614.7 -3187.64 131.41) | |
| 10812 | Grand Crusader Dathrohan | `boss_dathrohan_balnazzar` (`bal`) | EventAI 1081201-1081231 | 1 (52149 at 3413.63 -3042.04 136.53) | becomes 10813 |
| 10813 | Balnazzar | the same AI (UpdateEntry) | the same rows (phases) | none | |
| 2000092 | Grand Crusader Dathrohan (attunement) | `duplicate_dathrohan_balnazzar` (`sca`) | EventAI 14009240-14009244 | summoned at Balnazzar's death, needs item 82000 | 82000 missing (6.3) |
| 2000093-2000096 | the horsemen's spirits | `npc_horsemen_spirit` (`sca:355-410`) | EventAI 14009340-14009641 | none | |
| 10435 | Magistrate Barthilas | `boss_magistrate_barthilas` (`bar`) | EventAI 1043501-1043541 | 1 (54237 at 3663.23 -3619.14 137.98) | |
| 10917 | Aurius | `npc_Aurius` (`aur`) | EventAI 1091740-1091743 | 1 (53297 at 3680.53 -3643.8 140.03) | quest 5122 |
| 10931 | Aurius (the fight) | `npc_Aurius` | EventAI 1093141-1093143 | summoned at the Baron's aggro | |
| 10436 | Baroness Anastari | `boss_baroness_anastari` (`ana`) | EventAI 1043640-1043646 | 1 (54238 at 3855.34 -3715.75 148.18) | ziggurat 1 |
| 10437 | Nerub'enkan | `boss_nerubenkan` (`ner`) | EventAI 1043711-1043714 | 1 (54239 at 3854.98 -3528.84 144.29) | ziggurat 2 |
| 10577 / 10876 | Crypt Scarab / Undead Scarab | base | base | summoned within 10 yd | |
| 10438 | Maleki the Pallid | `boss_maleki_the_pallid` (`mal`) | EventAI 1043811-1043841 | 1 (54240 at 4035.81 -3647.78 135.74) | ziggurat 3 |
| 10415 | Ash'ari Crystal | `mobs_cristal_zuggurat` (`str:301-365`) | EventAI 1041501-1041502 | 3 (53955, 53963, 53968) | |
| 10399 | Thuzadin Acolyte | base | base | 15 | the crystals' keepers |
| 10416 / 10417 | Bile Spewer / Venom Belcher | base, plus the instance's hooks | base, plus added steps (`rows:1328-1514`) | 4 + 9 = 13 | |
| 10439 | Ramstein the Gorger | `boss_ramstein_the_gorger` (`ram`) | EventAI 1043901-1043912 | summoned (home 4033.01 -3404.33 115.36) | |
| 11030 | Mindless Undead | base (instance-summoned) | base, plus a step | 34 summoned | entry: 6.2 |
| 10394 | Black Guard Sentry | base (instance-summoned) | EventAI 1039440 | 5 summoned | |
| 10440 | Baron Rivendare | base EventAI, the instance's hooks | base, plus steps 1044001 / 1044003, event 1044040 | 1 (54241 at 4032.79 -3333.02 115.06) | |
| 16031 | Ysida Harmon | instance-summoned | generic 3291002 | summoned in the cage | |
| 16100 | Ysida's trigger | none | EventAI 1610040 (active object on rows worlds only: under 43001 since sh-rows, trt 00add1e7) | 1 (54416 at 4042.35 -3335.88 115.14) | hosts the rows' chains |
| 11143 | Postmaster Malown | `boss_postmaster_malown` (`pm`) | EventAI 1114301-1114315 | summoned by 24627 | |
| 11142 | Undead Postman | base | base | 3 a box | |
| 10516 / 10387 | The Unforgiven / Vengeful Phantom | base | base | summoned 1 + 4 | |
| 10384 / 10385 | Spectral / Ghostly Citizen | `mobs_spectral_ghostly_citizen` (`str:195-295`) | EventAI 1038401-1038442 / 1038501-1038542 | 13 / 12 | |
| 11122 | Restless Soul | `mob_restless_soul` (`str:122-183`) | EventAI 1112201 | base spawns, and rising from the citizens | quest 5282 |
| 11136 | Freed Soul | `mob_freed_soul` (`str:80-110`) | EventAI 1113601-1113602 | summoned | |
| 16387 | Atiesh | `boss_atiesh` (`ati`) | EventAI 1638711-1638740 | not spawned (the staff's event) | GM summon only |
| 10441 / 10461 / 10536 | Plagued Rat / Insect / Maggot | base | base | the traps' 30, the crates' 1-4 | |
| (bsh) | the Silver Hand's five | `boss_silver_hand_bosses` compiled, never registered | base | none here | `bsh`, SH2 item 15 |

### 1.2 Objects, quests

| Entry | Name | Guid, spot | Used by |
|---|---|---|---|
| 175357 | Gauntlet Gate | 49592 (3727.29 -3599.08 142.22) | `go_gauntlet_gate` (`str:22-34`); the run's start; locked at create (`inst:280-283`; rows: spawn state, cond 43001) |
| 175358 | Slaughter Square gate | 49594 (3960.6 -3392.89) | open 91 s at Ramstein's death |
| 175368 | Service Entrance | 6851 (3624.91 -3642.16) | stored, unused (`inst:277-278`) |
| 175380 / 175379 / 175381 | Ziggurat 1 / 2 / 3 | 11415 (3853.47 -3722.94) / 11414 / 11416 | Anastari / Nerub'enkan / Maleki dead |
| 175405 / 175796 | Ziggurat 4 / 5 | 11808 (4032.85 -3388.84) / 35848 (4032.69 -3364.54) | Ramstein, the Baron |
| 175374 / 175373 | Gauntlet port / Slaughter port | 6911 / 6908 | the three crystals; the abominations; the Baron |
| 175377 | Elders' port | 11165 | stored, unused (`inst:323`) |
| 175351 / 175350 | trap A's gates (the Scarlet side) | 47282 / 47281 | trap A at 3612.29 -3335.39 124.08 |
| 175355 / 175354 | trap B's gates (the Undead side) | 49006 / 48786 | trap B at 3919.88 -3547.34 134.27 |
| 181071 | Ysida's cage | 82643 (4044.34 -3334.22 115.06) | the run's end |
| 175969 | Willey's gate | 24059 (3575.01 -2984 125.33) | Willey |
| 176346, 176349-176353 | the postboxes | 45220 (3690.03 -3405.43), 47273 (3651.28 -3165.66), 47274 (3659.79 -3476.73), 47275 (3639.65 -3641.33), 47276 (3564.92 -3353.24), 47277 (3473.59 -3294.16) | `go_stratholme_postbox` |
| 176216 / 176217 | the Scarlet cannons | 20761 / 20768 | `go_scarlet_cannon` (`wil:292`) |
| 176304 | Supply Crate | 399000-399062 (the first at 3729.11 -3450.53) | `go_supply_crate` (`str:634-672`) |
| 5000050 | the chest of To Wake the Ashbringer | summoned at 4032.98 -3350.54 115.06 | the Baron's death (`inst:360-398`) |

Quests:

| Quest | Name | Used by |
|---|---|---|
| 5122 | The Medallion of Faith | Aurius |
| 5282 | The Restless Souls | Egan's Blaster 17368, from the item 13289 |
| 8945 | Dead Man's Plea | the run's explored credit |
| 20001 | Seek Help Elsewhere | the chest |
| 20002 | To Wake the Ashbringer | the chest |

The Ultimatum auras are 27861, 27863, 27864 and 27865.

### 1.3 The way in

The Live side is entered by 2217 (or 2216) at 3392.8 -3364.4 142.97. The Undead side is entered by 2214, the back entrance, at
3590.87 -3643.22 138.49. A fresh instance comes after `.instance unbind 329`, out of the map. The two sides do not join in play
without the Baron's path (the Elders' port 175377 is not driven by the module), so each card enters by its own side's trigger.

- A Live-side walk to Timmy or Willey passes trap A (3612 -3335). Those cards cross the trap with GM on (RT4: a GM sets nothing
  off), then turn GM off.
- An Undead-side card walks from 2214 past Barthilas (3663 -3619). He wakes at 10 yd in sight (BA1), so the cards other than
  st-barthilas clear him in Setup by a GM kill, said.

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the startup line names the module's state | `ldr:32` / `ldr:49` | no line (the module is not loaded) | none: a log read for the lab (6.9) | M | = by design | none |
| W2 | the module at the card's unit | `.npc aiinfo`: the class (world proof) | `(...CreatureEventAI)` | pick the unit by name, `.npc aiinfo`, `wait_for` the reply 20 s; either class is the premise, the class names the world | M | by world | all 18 |
| W3 | the AI name the same reply records | `AIName:  - ` on a restored world, `EventAI` where `rows` rides along | `AIName: EventAI` | the same reply, recorded | M | = / by world | all 18 |

### 1.5 The way in, "X"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| X1 | the back entrance 2214 puts One on the Undead side of a fresh instance | base | base | `.gps` map 329 and within 15 yd of 3590.9 -3643.2 at x+3 | M | = | the Undead-side cards (st-barthilas, st-anastari, st-nerubenkan, st-maleki, st-crystals, st-ramstein, st-baron-run, st-baron-clock-scaled, st-traps B) |
| X2 | the right entrance 2216 puts One on the Live side | base | base | `.gps` within 15 yd of 3392.92 -3395.03 at x+3 (the cards enter by 2216; 2217 lands at 3392.8 -3364.4) | M | = | the Live-side cards (st-willey, st-timmy, st-balnazzar, st-attunement, st-postmaster, st-unforgiven, st-citizens, st-crates, st-atiesh, st-traps A) |

### 1.6 The Baron's run: the gauntlet gate, the clock, Ysida, "BR"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BR1 | a use of the gauntlet gate, the run NOT_STARTED: the run starts; Ysida 16031 in the cage (4044.16 -3334.2 115.06); the Baron's yell; aura 27861 on every player | `str:22-34`, `inst:450-486` | gameobject_script 49592 (cond 10329001, `rows:1193-1290`) → 3291002 `rows:929-934` (slot 0 = 1, Ysida, yell 329205, 27861) | One, GM off, the Key to the City 12382 in the bags and the gate's near side cleared, clicks 49592 from 3.5 yd; the run starts when the 5 s Opening uses the gate: the clock g is the yell (`mn 1 mx 1` from the click), 49592 `GO State` 0; 27861 on One by `.list auras` (`id: 27861 `; a dummy aura, no wire line); Ysida 16031 by `.npc near 60` in the Baron's fight (she is 405 yd from the gate; st-baron-clock reads her before the pull from the top of the Black Guards' corridor 4032.84 -3380.57, 47.8 yd: r220, the melee hold's walk from the square was blocked 55-62 yd out and the read missed her) | M | = | st-baron-run, st-baron-clock-scaled |
| BR2 | a second use while the run is on starts nothing | `str:29-30` | cond 10329001 (slot 0 = 0) | One uses 49592 again at g+10 (GM off; r219: the gate's use verb `use = { object = 49592 }` as a marked FALLBACK, a second right-click on a used gate stopped the run with `no service`): no second yell in g+10..g+17 `mx 0`; the gate's state after it recorded (a use toggles a door); Ysida 1 by `.npc near 60` in the Baron's fight | M | = | st-baron-run |
| BR3 | 35 minutes in (10 left): aura 27863 | `inst:Update` (the clock) | 3291023 +300 (`rows:935`), started at 1800 s by 3291022 | `.list auras` on One: 27863 absent at g+2094, present at g+2106 (r220: the C++ clock ran 0.9 % slow on a loaded lab, +19..22 s, so C++ BR3-BR6 are expected reds until the module item SH2-clock; the windows stay real time, the rows clock is exact) (r237: the aura is read 2 s after the Baron's 10-minute yell (`foolishness is amusing`, heard in the client's yell record) and the yell's own time g+2097..2106 is a separate exact clause: rows green, C++ red = SH2 item 25 (the C++ clock runs about 0.9 % slow, +19 s)) | M | = | st-baron-clock-scaled (tested-scaled; the full-length st-baron-clock, retired, was green in r273) |
| BR4 | 40 minutes in (5 left): aura 27864 and the Baron's yell; Ysida's line 3 s later | the same | 3291023 +600, +603 (`rows:937-939`) | `.list auras` on One: 27864 absent at g+2390, present after g+2409; the yell g+2397..g+2401 `mn 1 mx 1`; Ysida's line g+2404..g+2407 `mn 1 mx 1` (r237: 27864 is read 9 s after the 5-minute yell (heard, `great pleasure in taking this poor`), Ysida's line is anchored on that yell (+1..+7 s); the yell's own time g+2397..2404 is a separate exact clause, C++ red = SH2 item 25 (+21.6 s)) | M | = | st-baron-clock-scaled (tested-scaled; the full-length st-baron-clock, retired, was green in r273) |
| BR5 | 44 minutes in (1 left): aura 27865 | the same | 3291023 +840 (`rows:940`) | `.list auras` on One: 27865 absent at g+2634, present at g+2646; Ysida 1 by `.npc near 30` in the Baron's room, from a marked FALLBACK hop to its floor 4045.71 -3357.38 115.31 (Aurius's summon spot, `inst:595`; floor + 0.25) and One's own `.gps` (r220: the straight walk from the gauntlet fell under the map, z 45.56, 31.4 yd from her) (r237: read on the 5-minute yell, not on g: absent at y4+231, present at y4+246 (the same offsets, 240 s after the yell; the C++ drift inside them is about 2.2 s, not the 23.9 s of the whole run, SH2 item 25)) | M | = | st-baron-clock-scaled (tested-scaled; the full-length st-baron-clock, retired, was green in r273) |
| BR6 | 45 minutes, the Baron alive: the fail yell; the cage 82643 opens; Ysida's line; she dies (deathtouch); the run FAIL | the same (the cage opens on a fail too, SH2 item 16) | 3291023 +900 (`rows:941-945`; cond 10035004; slot 0 = 2) | the fail yell and Ysida's last line in g+2697..g+2706 `mn 1 mx 1` each; 82643 `GO State` 0 at g+2708; Ysida 0 by `.npc near 30` at g+2712 (deathtouch, then her TIMED_OR_DEAD_DESPAWN) (r237: the fail yell and Ysida's last line at y4+297..306 (300 s after the 5-minute yell, 3 s of C++ drift, SH2 item 25); her death is `hp- 16031 0/` (TIMED_OR_DEAD_DESPAWN keeps the corpse, `.npc near` still lists it: recorded, not asserted gone)) | M | = | st-baron-clock-scaled (tested-scaled; the full-length st-baron-clock, retired, was green in r273) |
| BR7 | the Baron dead in time: the auras off; 8945 explored; the run DONE; the cage opens; Ysida walks out and speaks; her reward line 5 s later | `inst:450-486`, `inst:Update` (the reward) | 1044003 (added) → 3291015 `rows:919-924` (slot 0 = 3, 82643 open, Ysida 329230) | at d: 27861-27865 gone from One at d+3; 82643 `GO State` 0 at d+3; Ysida's lines d..d+10 `mn 1` each; quest 8945's objective (Lua `GetQuestLogLeaderBoard` if One holds 8945, GM `.quest add 8945` in Setup) | M | = | st-baron-run |
| BR8 | the Baron dead: the chest 5000050 for the first player with 20002 incomplete and 20001 complete | `inst:360-398` (owned by him, 900 s) | 1044003 → 3291016 (generic 92 per qualifying player, cond 329149) | `.gobject near 30` lists 5000050 at d+3, once (`mn 1 mx 1`) | M | D15 | st-baron-run |
| BR9 | the run lost when the instance unloads (20 s empty): IN_PROGRESS → NOT_STARTED; the gate starts a fresh clock | `inst:729-742` | slot 0 flag 1 (`rows:1570`) | none: needs an instance unload, which a card never does (the 20 s rule) | U | = (D22) | none |
| BR10 | the Baron not selectable and spawning until Ramstein is dead | `inst:233-237` | 1044040 (cond 329113) `rows:402` | Lua `TargetByName('Baron Rivendare', true)` gives no target before RA9, a target after | M | = | st-baron-run |

### 1.7 Aurius, "AU"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AU1 | 5122 turned in to Aurius 10917: no longer a questgiver; his event SPECIAL | `aur:75-81` | `quest_end_scripts` 5122 `rows:1291-1297` (slot 7 = 4) | One turns 5122 in by the gossip (played; the quest given and completed by GM in Setup, said); `.npc info` npcflags without 2 at s+3 | M | = | st-baron-run |
| AU2 | the Baron's aggro, the event SPECIAL: Aurius 10931 at 4045.71 -3357.38 attacks the Baron | `inst:586-600` (summoned by the quest player) | 1044001 (added): 10931 by the Baron (cond 329126), 3291012 (ATTACK_START, flag 512) | `seen 10931` 1 at a+3; `attack start by 10931 on Baron Rivendare` a..a+5 `mn 1` (r237: both lines are anchored on the Baron's attack line (0..6 s), from `p`: mark `a` comes 0.53 s after the aggro and a plain mark gets no lead) | M | D16 | st-baron-run |
| AU3 | a killing blow on Aurius stops at 1 hp and he feigns death | `aur:41-73` (once a life) | 1093141 (EVENT 37, each blow) | round 2 (a22b5's step): the Baron above 25 %, a GM `.damage 99999` on Aurius: Dynamic Flags 32 at once, 1 s and 2 s later; no `attack start by 10931`, no "Aurius dies" | M | D16 | st-baron-run |
| AU4 | the Baron at 20 % or under: Aurius feigns | `aur:106-113` | 1093142 (at 19 %) | after the push to 15 % (h1): 10931's stand state dead (`.npc info`) at h1+3 | M | = | st-baron-run |
| AU5 | the Baron dead, the event on: Aurius a questgiver again; his event DONE | `aur:128-136` | 3291014 `rows:1171-1189` | `.npc info` of 10931 npcflags with 2 at d+3 | M | = | st-baron-run |
| AU6 | the Baron FAIL while Aurius fights: he feigns; no questgiver; his event FAIL | `aur:117-125` | 3291013 | none: the event is spent at the first fight, so a second fight needs a fresh instance and a second turn-in | E | = | none |
| AU7 | 10917 out of view once the Baron fought and the event started | `aur:91-101` | 1091742 (cond 329140) `rows:410` | `seen 10917` 0 (Lua visibility) at a+5 | M | = | st-baron-run |

### 1.8 Baron Rivendare's doors, "BV"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BV1 | the Baron's aggro: ziggurats 4 and 5 and the gauntlet port 6911 shut | `inst:586-620` | 1044001 (added steps, `rows:1443-1513`) | 11808, 35848, 6911 `GO State` 1 at a+3 (r237: One is walked (a said FALLBACK hop at floor + 0.25, 4032.84 -3355 115.31, only if the walk is blocked at the Stratholme_B lip) into the room before the pull; the ziggurats' shutting is also read on the wire: `go~ 175405 state 0 -> 1` and `go~ 175796 state 0 -> 1` in 0..3 s of the Baron's attack line) | M | = | st-baron-run |
| BV2 | the Baron's evade: the run's Baron FAIL; the doors open again (and at his death, DONE) | `inst:620-650` (evade), `inst:634-639` (death) | the Baron's evade steps (added); 1044003 steps 10-12 (death) | the death half: the three doors `GO State` 0 after the death (st-baron-run, round 2); the evade half (GM on (e), the doors at e+5) went with st-baron-clock (retired 2026-11-08): it needs the chain and a pull before the turn-in | M | = | st-baron-run (the death half) |
| BV3 | the Baron's own spells | base EventAI | the same | none: base data | M | = | none |

### 1.9 The abominations, Ramstein, the slaughter, "RA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RA1 | an abomination's aggro: the gauntlet port 6911 shut (RAMSTEIN SPECIAL); the walk loop starts | `inst:508-516` | 1041604 / 1041704 (added; cond 43001) | One pulls the first abomination (a); 6911 `GO State` 1 at a+3 | M | = | st-ramstein |
| RA2 | the walk loop: one timer, set to 20 s by every aggro (SPECIAL); at its end a living abomination out of combat walks down to 4037.194 -3473.742, then the next in 45 s (Bile) or 35-40 s (Venom) | `inst:496-501`, `inst:930-935`, `inst:741-750` (fork/1181dev 8bb8a7b11) | 1041604 / 1041704 / 1039404 / 1103002 step 11 → 115 timer 1610041 (20000 ms) → 3291006 → 3291007 / 3291008 step 4 MOVE_TO, step 5 the next (rows 20261117100000) | first aggro (p), a second abomination's aggro (h2) 10 s later: no `move` ending `to 4037.2 -3473.7` p..h2 nor h2..h2+19; one h2+19.5..h2+24.5 `mn 1 mx 1` (the pick is random: a fighter, 2 in 13, walks none) | M | D14 | st-ramstein-walk |
| RA3 | the abominations evade (FAIL): 6911 open, the loop stops | `inst:574-580` | 1041605 / 1041705 (added) | GM on (e), 6911 `GO State` 0 at e+5 | M | = | st-ramstein |
| RA4 | the thirteenth abomination dead: the Baron's yell; ziggurat 4 open; Ramstein summoned (30 min, TIMED_OR_DEAD) | `inst:517-547`, `inst:1061-1070` | the deaths add to slot 13; at 13, 3291005 `rows:852-856` → 3291001 (Ramstein, slot 8 = 3) | at k13: the yell k13..k13+3 `mn 1 mx 1`; 11808 `GO State` 0 at k13+2; `seen 10439` 1 at k13+3 (r237: the thirteenth abomination is killed by `one_kills` (the swing is kept, a said `.damage` after 45 s)) | M | = | st-ramstein |
| RA5 | 5 s later: ziggurat 4 shut, Ramstein's yell | `inst:1000-1010` | 3291005 +5 | 11808 `GO State` 1 at k13+7; Ramstein's yell k13+4..k13+8 `mn 1 mx 1` | M | = | st-ramstein |
| RA6 | Ramstein: Trample at 3 s, then 7 s | `ram:52-58`, `ram:86-92` | 1043911 `rows:381` | `start 5568 by 10439` (spell: 6.8) a+2..a+4.5 `mn 1`, a+9..a+11.5 `mn 1` | M | = | st-ramstein |
| RA7 | Ramstein: Knockout at 12 s, then 10 s (when it took), the victim's threat dropped | `ram:94-102` | 1043912 `rows:382` | `start 17307 by 10439` a+11..a+13.5 `mn 1` | M | = | st-ramstein |
| RA8 | Ramstein dead: the slaughter gate 49594 open for 91 s; 34 Mindless Undead run to 3941.29 -3394.84 | `inst:548-574` | 1043903 → 3291003 `rows:870-913` (3291010 each) | at d: 49594 `GO State` 0 at d+3, 1 at d+95; `seen 11030` 34 at d+5 (`.npc near 60` count) | M | D14 | st-ramstein |
| RA9 | 60 s after: five Black Guards with "Who dares" yell; ziggurats 4 and 5 open; the Baron selectable | `inst:1010-1031` | 3291003 +60 `rows:905-913` (cond 230210) | the yell d+59..d+63 `mn 1 mx 1`; `seen 10394` 5 at d+63; 11808, 35848 `GO State` 0 at d+63; BR10's target read; the chain (st-baron-run, st-baron-clock) kills RA8's 34 Mindless Undead 11030 by name (`.die`, said; premise `hp- 11030 0/` 34 per unit) before the guards (r220: left alive they stood between One and the guards, whose tab cycled 11030s: 2 of 5 kills, and swarmed One in the Pull) | M | = | st-ramstein, st-baron-run (setup, said) |
| RA10 | the fifth Black Guard dead: the Baron's "ready" yell | `inst:348-358` | 1039440 `rows:403` (slot 14 + 1; at 5 the yell) | GM kills four, One kills the fifth (k5g); the yell k5g..k5g+3 `mn 1 mx 1`; no yell before it (`mx 0` in the four kills' window) | M | = | st-ramstein |
| RA11 | Ramstein's evade: FAIL, 6911 open | `ram:52-61` | 1043902 `rows:380` | in a second pull: GM on (e), 6911 `GO State` 0 at e+5 | M | = | st-ramstein |
| RA12 | Ramstein summoned and not dead at load: summoned again | `inst:729-742` | spawn state 11808 ord 1 (cond 10329101, script 3291001) | none: an instance reload | U | = | none |
| RA13 | Ramstein and the guards despawn 30 min after their summon if alive (TIMED_OR_DEAD) | `inst:1061-1070`, `inst:1016` | 3291001 (1800000 ms) | none: 30 idle minutes; SH2 item 12 | U | = | none |

### 1.10 Baroness Anastari (10436), "AN"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AN1 | Banshee Wail at 1 s, then 4 s (when it took) | `ana:67-73`, `ana:242-246` | 1043640 `rows:411` | `start 16565 by 10436` a+0.5..a+2.5 `mn 1`, then at least 3 in a..a+14 | M | = | st-anastari |
| AN2 | Banshee Curse at 11 s, then 18 s, aura not present | `ana:250-254` | 1043641 `rows:412` | `start 16867 by 10436` a+10..a+12.5 `mn 1` | M | = | st-anastari |
| AN3 | Silence on herself at 13 s, then 13-18 s | `ana:258-262` | 1043642 `rows:413` | `start 18327 by 10436` a+12..a+14.5 `mn 1` | M | = | st-anastari |
| AN4 | at 20 s she possesses a random player above 30 % who is not the top of her list (Two); she moves to him, immune, unselectable, out of view | `ana:170-232` | 1043643 `rows:414` (phase 0 → 1) | One held at 25 % by a plain GM hit from a+12 (read back `under30=yes`, a premise), so either side can take Two only; `start 17244 by 10436` a+18.5..a+24 `mn 1 mx 1`; Two charmed (Lua on One: `UnitIsCharmed`) at a+24 (r237: trtA takes One's combat start only if it came after `p` and within 30 s (a walker's fight 56 s earlier made every `GetTime() - trtA` wait true); 53799 and 53793 join the clear as walkers; Two is picked by the party unit token while charmed) | M | = | st-anastari |
| AN5 | release when Two is under 25 % or without the aura: Two's health back; she returns, casts Silence; the next possession after 13-18 s | `ana:118-160` | 1043644 `rows:415`, 3291051 | GM `.damage` Two to 20 % (h1, the GM selection on Two); Two uncharmed at h1+3; her Silence h1..h1+3 `mn 1`; the second possession h1+13..h1+20 `mn 1` (r237: Two is picked and pushed by the party unit token (`TargetByName` finds no possessed Two)) | M | = | st-anastari |
| AN6 | the threat put back at the release: Two alone gets his own threat back | `ana:182-202` (every slot gets the first player's threat) | THREAT_STORE for the possessed alone (header 9, A22-1) | `.list threat` at a+17 and after the release: Two's ratio after / before within 0.7-2, One's under 3 (`an6 two=back one=same`); both reads present is a premise | M | D5 | st-anastari |
| AN7 | the health given back is the possessed player's at this possession | `ana:204-215` (one memo a fight) | object data 3 per possession (A22-2) | Two healed before the first possession, at 80 % before the second (GM hit, said); released at 20 %; 4 s after the second release Two at 77-83 % (r237: as AN5) | M | D6 | st-anastari |
| AN8 | her death: DONE; ziggurat 1 opens | `ana:96-102`, `inst:487-493` | 1043645 `rows:416` | 11415 `GO State` 0 at d+3 | M | = | st-anastari |
| AN9 | her evade: back in view, phase 0, every charmed player freed | `ana:Reset` | 1043646 `rows:417` | none: an evade during a possession needs One out of reach with Two held | E | = | none |
| AN10 | ziggurat 1 at load, the Baroness dead | `inst:290` reads `TYPE_NERUB` (a typo) | spawn state 11415 (cond 10070025, slot 1) | none: an instance reload | U | D7 | none |

### 1.11 Nerub'enkan (10437), "NE"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| NE1 | Encasing Webs at 7 s, then 10-15 s (when it took); the victim's threat dropped | `ner:54-58`, `ner:124-138` | 1043711 `rows:367` | `start 4962 by 10437` a+6..a+8.5 `mn 1` | M | = | st-nerubenkan |
| NE2 | Pierce Armor at 15 s, then 15-20 s | `ner:140-146` | 1043712 `rows:368` | `start 6016 by 10437` a+14..a+16.5 `mn 1` | M | = | st-nerubenkan |
| NE3 | Raise Undead Scarab at 3 s, then 6-10 s: 4 / 6 / 8 Crypt Scarabs or one Undead Scarab within 10 yd, gone 10 s out of a fight | `ner:62-94`, `ner:150-157` | 1043713 `rows:369` | `seen 10577` or `seen 10876` at least 1 at a+5; at least 2 raises in a..a+20 | M | = | st-nerubenkan |
| NE4 | his death: DONE; ziggurat 2 opens | `ner:96-100`, `inst:494-500` | 1043714 `rows:370` | 11414 `GO State` 0 at d+3 | M | = | st-nerubenkan |

### 1.12 Maleki the Pallid (10438), "MA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MA1 | Frostbolt at 1 s, then 3.5-4.5 s | `mal:55-59`, `mal:100-107` | 1043811 `rows:360` | `start 17503 by 10438` a+0.5..a+2.5 `mn 1`; at least 4 in a..a+20 | M | = | st-maleki |
| MA2 | Ice Tomb at 12 s, then 20-25 s; the victim's threat dropped and restored | `mal:109-122` | 1043812 `rows:361` (THREAT_STORE) | `start 16869 by 10438` a+11..a+13.5 `mn 1`; One's threat before and 3 s after (the ac10 read) | M | = | st-maleki |
| MA3 | under 60 % health or 50 % mana: Drain Mana on a mana user, else Drain Life, 4 s, then 12-18 s | `mal:125-139` | 1043813 / 1043815 (cond 329111 / 329112) | push to 55 % (h1); `start 17238` or `start 17243 by 10438` in h1..h1x `mn 1` (One's class is not fixed: his mana pool is recorded, `ma3 mana=`) (r237: window lo1..h1+19 s (the branch opens at health under 60 % OR mana under 50 %, `mal:122-137`: a drain before the push is the mechanic; Drain_Timer 12-18 s, +1 s)) | M | = | st-maleki |
| MA4 | he keeps his victim at range: stands while it is within 40 yd and he has 10 % mana, else chases | `mal:141-155` (2D) | 1043840 / 1043841 under 10329158 / 10329159: 40 yd, or 20 yd under 60 % of health or 50 % of mana (3D, truncated; sh-rows, trt 00add1e7) | his mana 55 % or more (a premise: under 50 % the C++ holds 20 yd); One backs off to 30 yd (back_off): Maleki's `.gps` moves under 3 yd in 6 s | M | D8 | st-maleki |
| MA5 | under 60 % health or 50 % mana (NeedMoveCloser, set every update), the range is 20 yd | `mal:127-147` | 1043840 / 1043841 under 10329158 / 10329159 (built on 329154, 10329155-10329157 over 814037): 20 yd under 60 % of health or 50 % of mana, 3D, distance truncated (under 21 yd passes), 1 s tick (sh-rows, trt 00add1e7); since sc-st-chase 129 / params 0 0 1 1 (every update) on the ground plane (329165 / 329166, value3 1), so a cast hold cannot plant him | after the push under 60 %, One at 30 yd: Maleki closes to 20 yd or under (up to 21 yd read as close), then `ma5 end melee` (his `.gps` every 1.5 s until three deltas in a row are within 0.5 yd (four reads, 4.5 s), centre distance to One's spot 5 yd or less: `mal:166-170` pops the chase without StopMoving, so the spline ends at One) and, with One 12 yd back in melee, `m5k moved=no` (the stand branch) (r237: One is placed 30 yd off by a walk to 4058.79 -3667.06 (bearing 320, floor 135.2588) with a said FALLBACK hop at 135.51 if the walk is blocked; `step_back` was blocked after 0.4 yd) | M | D8 | st-maleki |
| MA6 | his death: DONE; ziggurat 3 opens | `mal:67-71`, `inst:501-507` | 1043814 `rows:366` | 11416 `GO State` 0 at d+3 | M | = | st-maleki |

### 1.13 The Ash'ari Crystals and the ports, "CR"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CR1 | a crystal falls within 2 s once the acolytes within 50 yd are dead | `str:330-363` | 1041501 (cond 329020, 2 s) `rows:330` | the acolytes within 50 yd of each crystal measured in 2D (r219: the crystals stand at z 183-196 over the acolytes' z 132-148, so 3D listed one of five) killed (GM, said; the last by One, k); `hp- 10415 0/` at k+4 (r237: `one_kills` keeps the melee hold and One's swing to the kill (a said `.damage` finishes the unit after 45 s of swinging, FALLBACK), then the hold ends) | M | = | st-crystals |
| CR2 | a crystal's fall: the zone yell | `str:311-323` | 1041502 `rows:331` (slot 12 = 1) | the yell c1..c1+3 `mn 1 mx 1` | M | = | st-crystals |
| CR3 | the third fall: the gauntlet port 6911 and the slaughter port 6908 open; the second zone yell | `inst:185-212`, `inst:657-661` | slot 6 to 3, spawn state 6911 / 6908 (cond 429057) | the second yell c3..c3+3 `mn 1 mx 1`; 6911, 6908 `GO State` 0 at c3+3; before c3 both `GO State` 1 | M | = | st-crystals |
| CR4 | a crystal with no acolyte within 50 yd at its first scan never falls | `str:340-349` | cond 329020 (a count) | none: no such spawn | E | = | none |

### 1.14 Cannon Master Willey (10997), "WI"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| WI1 | his spawn: gate 24059 open | `wil:114-131` | 1099701 `rows:332` | 24059 `GO State` 0 before a | M | = | st-willey |
| WI2 | his aggro: the gate shut | `wil:125-131` | 1099703 `rows:334` | 24059 `GO State` 1 at a+3 | M | = | st-willey |
| WI3 | his evade: the gate open, the riflemen gone | `wil:153-161` | 1099702, 1099715 `rows:333`, `rows:343` | GM on (e): 24059 `GO State` 0 at e+8; no rifleman by `.npc near 60` at e+18 (r219: a read at the evade lists the corpses of the ForcedDespawn, gone 15 s later; e+18 is a guess for the lab to confirm once) (r237: the riflemen's corpses stay listed by `.npc near` (r237: at e+30): read as `hp- 11054 0/` for the riflemen that stood before the evade (a `.npc near` read before it is the premise); the e+30 count is recorded) | M | = | st-willey |
| WI4 | his death: the gate open | `wil:132-136` | 1099704 `rows:335` | 24059 `GO State` 0 at d+3 | M | = | st-willey |
| WI5 | Pummel at 5-10 s, then 12 s | `wil:122`, `wil:168-174` | 1099711 `rows:336` | `start 15615 by 10997` a+4..a+11 `mn 1` | M | = | st-willey |
| WI6 | Knock Away at 15-20 s, then 15-20 s | `wil:121`, `wil:177-183` | 1099712 `rows:337` | `start 10101 by 10997` a+14..a+21 `mn 1` | M | = | st-willey |
| WI7 | Shoot at 1 s, then 2.5-3.5 s, his victim 8 yd off or more | `wil:247-252` | 1099713 (cond 329030) `rows:338` | an evade, One (GM on) 15 yd off toward the riflemen's street (WIL_P15), then pulled from there with no melee hold (r219: a player backing off from melee is chased, not shot): `start 20463 by 10997` (r226: `SPELL_SHOOT` `wil:88`; 22907 was the SHEET's wrong id) in the Range step `mn 1`; in melee `mx 0` | M | = | st-willey |
| WI8 | he stands at 8-27 yd in sight, else chases | `wil:252-272` (2D) | 1099740-1099742 (3D) | pulled at 15 yd (as WI7): his `.gps` moves under 3 yd in 6 s; One walks on to 35 yd (WIL_P35): he closes to the range switch and no `melee by 10997 on ` is on the wire from the snap to the end mark (forbid), a `move 10997 stop` is on the wire (guard) and 6 s later he is not within 11.1 yd of One (CheckInteractDistance 2: he stands at about 27 yd, not in melee; st-willey-stop) | M | D9 | st-willey |
| WI9 | three riflemen at 5 s, then every 10 s, gone after 240 s | `wil:187-242` | 1099714 `rows:342` | `seen 11054` 3 at a+7, 6 at a+17 (`.npc near 60` count) | M | = | st-willey |
| WI10 | a cannon's use: the cannonball | `wil:286-311` | gameobject_scripts 20761 / 20768 → 160018 | One clicks 20761 from 2 yd with the key 12973 Scarlet Cannonball in the bags (`.additem`, player setup; lock 1039, r226) (s), a rifleman 11054 within 60 yd before it (premise): `hp- 11054 0/` in s..s+10 (the key's Opening 3366 takes 5 s; premise `start 3366 by player`), `spell 17278` recorded (r219: the cannonball 160018 is flags_extra 128, invisible, so the wire never sees it; a guess for the lab to confirm once: it lands at 3534.7 -2966.5) (r237: the cannon's spell is 17199 (`spell 17199 by player hit on 176216`), not the gate key's 3366) | M | = | st-willey |

### 1.15 The courtyard guardsman and Timmy the Cruel, "TI"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TI1 | guardsman 54070 dead: Timmy at 3614.7 -3187.64 131.41 with his yell | `tim:105-122` | 1041814 (cond 329050, phase mask 2) `rows:388` | at d: `seen 10808` 1 at d+3; the yell d..d+3 `mn 1 mx 1` | M | = | st-timmy |
| TI2 | the guardsman's spells: Shield Charge at 1 s / 12 s, Disarm at 6 s / 15 s, Shield Bash at 4 s / 8 s (when they took) | `tim:97-152` | 1041811-1041813 `rows:385-387` | pulled from about 18 yd (r219: from 4 yd he never charged; Shield Charge needs 8 yd or more; a guess for the lab: the walk-in may close inside 8 yd before the charge is tried) `start 15749 by 10418` a+0.5..a+3 `mn 1`; `start 6713 by 10418` a+5..a+7.5 `mn 1`; `start 11972 by 10418` a+3..a+5.5 `mn 1` | M | = | st-timmy |
| TI3 | Timmy: Ravenous Claw at 7 s, then 12 s | `tim:46-62` | 1080811 `rows:383` | `start 17470 by 10808` a2+6..a2+8.5 `mn 1` | M | = | st-timmy |
| TI4 | Timmy under 10 %: Enrage | `tim:66-68` | 1080812 (at 9 %) `rows:384` | push to 8 % (h1): `aura+ 10808 8269 ` in h1..h1x `mn 1` (Enrage 8269, a triggered cast: its aura is read) | M | = | st-timmy |
| TI5 | a guardsman 54070 who evaded once still brings Timmy at his death (meant) | `tim:87-102`: Reset clears the spawner flag, no Timmy (wrong) | 1041840 copies it (header 16) | a second instance: pull 54070, GM on (e), pull again (p2), kill: `seen 10808` 1 at d+3 | M | D19 | st-timmy |

### 1.16 Grand Crusader Dathrohan / Balnazzar (10812), "DB"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| DB1 | his aggro yell | `bal:198-201` | 1081201 `rows:390` | the yell a..a+3 `mn 1 mx 1` | M | = | st-balnazzar |
| DB2 | Crusader's Hammer at 8 s, then 12 s | `bal:118`, `bal:219-226` | 1081212 `rows:392` | `start 17286 by 10812` a+7..a+9.5 `mn 1` | M | = | st-balnazzar |
| DB3 | Crusader Strike at 12 s, then 15 s | `bal:119`, `bal:228-235` | 1081213 `rows:393` | `start 17281 by 10812` a+11..a+13.5 `mn 1` | M | = | st-balnazzar |
| DB4 | Holy Strike at 18 s, then 15 s | `bal:121`, `bal:237-244` | 1081214 `rows:394` | `start 17284 by 10812` a+17..a+19.5 `mn 1` | M | = | st-balnazzar |
| DB5 | Mind Blast at 6 s, then 15-20 s, in both forms | `bal:120`, `bal:210-217`, `bal:314-321` | 1081211 (mask 4) `rows:391` | `start 17287 by 10812` a+5..a+7.5 `mn 1`; at least one after t | M | = | st-balnazzar |
| DB6 | under 40 %: the transform 17288, 4 s of nothing, then the Nathrezim yell | `bal:248-270` | 1081215 (at 39 %), generic 3290047 (+4: the yell, phase 1) `rows:781-782` | push to 35 % (h1); `start 17288 by 10813` (or 10812) h1..h1x `mn 1 mx 1` (r226: the wire names the transform by the new entry); the push ends on the rename, h1x 1 s later; the yell (t) after tt0 (the next step's start) within 10 s `mn 1 mx 1` | M | D20 | st-balnazzar |
| DB7 | Balnazzar: Shadow Shock 3 s after the yell, then 11 s | `bal:122`, `bal:323-329` | 1081221: initial 3000, counted from the yell (sh-rows, trt 00add1e7; was 7000) | `start 17399 by 10813` t+2..t+4.5 `mn 1` | M | **D1** | st-balnazzar |
| DB8 | Psychic Scream 12 s after the yell, then 20 s | `bal:123`, `bal:331-339` | 1081222: initial 12000, counted from the yell (sh-rows; was 16000) | `start 13704 by 10813` t+11..t+13.5 `mn 1` | M | **D1** | st-balnazzar |
| DB9 | Sleep at 9 s after the yell on a random attacker but the top (Two), then 15 s; his threat put aside and back | `bal:124`, `bal:341-358` | 1081223: initial 9000, counted from the yell (sh-rows; was 13000) | `start 12098 by 10813` t+8..t+10.5 `mn 1` on Two; Two's threat back at the Sleep's end | M | **D1** | st-balnazzar |
| DB10 | Mind Control at 18 s after the yell on the second in threat (Two), then 25-30 s; threat back | `bal:125`, `bal:360-375` | 1081224: initial 18000, counted from the yell (sh-rows; was 22000); aura_event_script 17405 | `start 17405 by 10813` t+17..t+19.5 `mn 1`; Two charmed at t+20 | M | **D1** | st-balnazzar |
| DB11 | no Dathrohan spell after the change | `bal:261-273` (the form's branch) | masks 6 (`rows:392-394`) | `start 17286` / `17281` / `17284 by 10813` t..t+25 `mx 0` | M | = | st-balnazzar |
| DB12 | his evade: Dathrohan again, at home | `bal:Reset` | 1081202 `rows:391` (phase 0) | GM on (e): `.npc info` `Entry: 10812.` at e+8 | M | = | st-balnazzar |
| DB13 | his death: his line; 32 skeletons in the street | `bal:141-169` | 1081231 `rows:401` | at d: the line d..d+3 `mn 1 mx 1`; the skeletons seen on the wire (`seen 10390` / `seen 10391`, per unit) in d..d+8 `mn 8` (12 of the 32 points are within 72 yd of his spawn; the full 32 are not in sight) | M | = | st-balnazzar |
| DB14 | his death: the attunement Dathrohan 2000092 for a player with 20002 incomplete, 20001 complete and item 82000 | `bal:170-195` | 1081231 → generic (cond 10329064) | none: item 82000 does not exist (header 11; 6.3) | U | D23 | none |

### 1.17 The attunement Dathrohan (2000092) and the horsemen's spirits, "SC"

These are reached only by a GM summon, a FALLBACK that is said. The card's verdict is on the AI, not the way in.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SC1 | his aggro yell | `sca:84-86` | 14009240 `rows:418` | `.npc summon 2000092` with GM on (he is faction 189, neutral: a summon pulls no one), then pulled as a player (p); the yell once in the pull `mn 1 mx 1`, none later than 4 s after his attack start; premise: no `attack start by 10812` in the fight (r219: the hall's Dathrohan joined from 10 yd) | M | = | st-attunement |
| SC2 | Holy Strike at 10 s, then 10 s | `sca:76`, `sca:135-145` | 14009241 `rows:419` | `start <Holy Strike> by 2000092` a+9..a+11.5 `mn 1` (spell id: 6.8) | M | = | st-attunement |
| SC3 | Holy Light every 20-35 s: a full self-heal | `sca:74`, `sca:103-116` | 14009245 Holy Light 25292 (sh-rows, trt 00add1e7) | push to 80 % (h1) at a+2; `spell 25292 by 2000092` (or `start`) a..a+36 `mn 1`; `hp- 2000092` back over 95 % | M | **D2** | st-attunement |
| SC4 | Holy Shock every 20 s on the bottom of his list (One alone: One), 3000-3500 | `sca:75`, `sca:118-133` | 14009246 Holy Shock 25902 on BOTTOMAGGRO (sh-rows, trt 00add1e7) | `spell 25902 by 2000092` (or `start`) a+19..a+22 `mn 1` | M | **D2** | st-attunement |
| SC5 | under 75 %: his line; eight Fallen Spirits | `sca:249-260` | 14009242 `rows:420` | push to 70 % (h2); the line "The souls of the fallen cry out" (66109) h2..h2+3 `mn 1 mx 1`; the spirits per unit at h2+3 (entry: 6.2) | M | = | st-attunement |
| SC6 | after 75 %: only melee | `sca:249-336` (phases 2-5 nested in phase 1) | the 75 % event ends the casts (phase) | no `start ... by 2000092` h2+3..h2+40 (`mx 0`) | M | = | st-attunement |
| SC7 | his death: the Fallen Spirits gone (meant) | `sca:88-91`, `sca:168-188`: the guid list is truncated, so none is found and they stay | 14009243 `rows:421` | gm_kill at h2+40 (d): `seen <spirit>` 0 at d+3 | M | **D3** | st-attunement |
| SC8 | his evade: the Fallen Spirits gone | not in the C++ (Reset) | 14009244 | none: an evade with eight spirits on One; recorded if seen | E | open | none |
| SC9 | a horsemen's spirit knocks back a non-GM player within 3 yd every 500 ms | `sca:355-410` | 14009340-14009641 (cond 329150) | `.npc summon 2000093` with GM off (a hostile summon pulls at once), One stands in (s, no step back): `start 28438 by 2000093` s..s+2 `mn 1` | M | = | st-attunement |

### 1.18 Postmaster Malown, "PM"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| PM1 | a postbox's use: three Undead Postmen at the user | `str:40-68` | gameobject_scripts → 3290001 (cond 10329003) `rows:677-679` | One uses a box (b1) with its key in the bags (`.additem` 13302 / 13306 / 13307 for 176346 / 176352 / 176353, locks 1079 / 1083 / 1084, r226; premise `start 3366 by player`): `seen 11142` 3 at b1+9 (r237: the box's Opening is 17432 (not 3366); the Broken Cadavers 10383 and the Patchwork Horrors 10414 are `.die`d before the click and again 1.5 s into the cast (a hit in the cast gives `cast failed 17432 reason 0x23`); no retry click: a click cannot be conditional in a card, the sweep is the guard) | M | = | st-postmaster |
| PM2 | the third box: Postmaster Malown (24627) | `str:50-57` | slot 9 to 4, then 24627 (slot 9 = 3) | at b3: `seen 11143` 1 at b3+9; none at b1+9, b2+9 (the key's 5 s Opening first, r226) | M | = | st-postmaster |
| PM3 | his aggro line and his kill line | `pm:64-80` | 1114301 / 1114302 `rows:371-372` | the aggro line a..a+8 `mn 1 mx 1`; the kill line recorded (`mn 0`: it needs a player killed by him, `KilledUnit` / event 5) | M | = | st-postmaster |
| PM4 | his chance spells: Wailing Dead 65 % / 19 s, Backhand 45 % / 8 s, the curses 3 %, Call of the Grave 5 % | `pm:82-136` | 1114311-1114315 (chances) `rows:373-377` | recorded only | E | = | none |

### 1.19 The Unforgiven, "UF"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| UF1 | a player within 10 yd of 3712.6 -3429.3 131.0: the Unforgiven 10516 and four Vengeful Phantoms 10387 | `inst:Update`, `inst:76` | map_player_script 3291037 (cond 10329135) → 3291036 `rows:1144-1150` | One walks in (s): `seen 10516` 1 and `seen 10387` 4 at s+3 | M | D13 | st-unforgiven |
| UF2 | once an instance | `TYPE_UNFORGIVEN` | slot 10 = 3 | One walks out to 30 yd and back in (s2): `seen 10516` still 1, no new phantom | M | = | st-unforgiven |

### 1.20 The rat traps, "RT"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RT1 | trap A: a non-GM player within 5.5 yd shuts both gates and brings 30 plagued critters within 8 yd | `inst:840-860`, `inst:1071-1104` | 3291029 (6 yd, cond 10329130) `rows:1041-1100` (the critters 2 s later) | One steps off the spot as a GM, GM off, then walks onto it as a player (s; r219: GM off on the spot fired the trap before s): 47282, 47281 `GO State` 1 at s+2; `seen` the critters (10441 / 10461 / 10536) 30 at s+4 | M | D12 | st-traps |
| RT2 | the gates open again | `inst:1071-1090` | the trap's chain +20 s | 47282, 47281 `GO State` 0 at s+22 | M | = | st-traps |
| RT3 | trap B (the Undead side) | the same | 3291035 (cond 329133) | the same reads with 49006 / 48786 | M | D12 | st-traps |
| RT4 | a GM sets nothing off | `inst:850` (not a GM) | map_player_script flags 7 | GM on, One on the spot: gates `GO State` 0 at s0+3 | M | = | st-traps |
| RT5 | a pet sets the trap off | `inst:850` | not ported (header 3) | none: One has no pet | E | D12 | none |
| RT6 | a trap that fired stays quiet for its cool-down | `inst:850-858` (the timer can wrap, SH2 item 13) | slots 15 / 16 (900 + 900 s) | One off spot A as a GM, GM off, back on it as a player after RT2 (s2; r219: under GM on the step proved nothing): gates `GO State` 0 at s2+3 | M | = | st-traps |

### 1.21 The citizens and the souls, "CZ"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CZ1 | a citizen in a fight: Haunting Phantoms 16336 every 20 s | `str:240-255` | 1038401 / 1038501 `rows:308`, `rows:319` | `start 16336 by 10385` a+19..a+22 `mn 1` | M | = | st-citizens |
| CZ2 | the aura's phantoms come every 30-90 s at random | `aur:166-190` | aura_event_script 16336 → 3291041-3291045 (four fixed periods) | round 2: no phantom 16334 / 16335 before a+47, one in a+47..a+116 (the aura lands at a+19..22) | M | D11 | st-citizens |
| CZ3 | One's wave / bow / flex: the citizen answers (wave, bow, flex) | `str:258-292` | 1038411-1038413, 1038511-1038513 | out of a fight: One `/wave` (DoEmote) at a citizen: `emote 3 by 10385` (or 10384) on the wire s..s+3 `mn 1` (HandleEmoteCommand / command 1: an animation, no chat line) | M | = | st-citizens |
| CZ4 | One dances at a citizen in a fight: he evades the first time, then dances | `str:264-270` | 1038440 / 1038442 (phase 2) | in a fight: `/dance`: the citizen at home at s+6 | M | D18 | st-citizens |
| CZ5 | One is rude: the citizen slaps within 5 yd, else is rude back | `str:273-278` | 1038415 / 1038441 | `/rude` at 3 yd: `start <slap> by 10385` s..s+3 (the id: 6.8) | M | = | st-citizens |
| CZ6 | Egan's Blaster 17368 on a citizen, the holder on 5282: dead in 5 s; Restless Souls rise (100 / 50 / 33 / 25 %) | `str:200-235` | 1038402 / 1038502, 1038403 / 1038503 | One uses item 13289 on a Ghostly Citizen and completes its targeting cursor (`SpellTargetUnit('target')`; r219: the cursor was left open and nothing was cast) (s): `hp- 10385 0/` at s+6; `seen 11122` at least 1 at s+7 (r237: the hostile Spectral Citizen 10384 and the Plague Ghoul 10405 die first (said `.die`); r242: the Blaster is InventoryType 26, so the setup wears it by a played bag right-click (30 s equip cooldown on 17368) and the use is `UseInventoryItem(18)`, the cursor a frame later, then a said FALLBACK `.cast 17368` only if the client saw no cast event; `blaster=use` / `blaster=cast` is logged; REVIEW-sh-r237 C3: `blaster=use` is a clause of its own, the played use, red whenever the GM fallback cast) | M | = | st-citizens |
| CZ7 | the Blaster on a Restless Soul, 5282: in 5 s a Freed Soul and the quest's credit | `str:122-183` | 1112201 (cond 329010) → 3290003 (+5 credit) | the Blaster on 11122, its cursor completed as in CZ6 (s2): `seen 11136` 1 at s2+6; 5282's count +1 (Lua `GetQuestLogLeaderBoard`) (r237: as CZ6 (the worn item's use `UseInventoryItem(18)`, then the said `.cast 17368` fallback, the path logged)) | M | = | st-citizens |
| CZ8 | the Freed Soul says one of four lines, follows the player | `str:80-110` (summoned at 0, 0, 0, SH2 item 18) | 1113601 / 1113602 | one of the four lines s2+5..s2+9 `mn 1 mx 1` (r237: as CZ6) | M | = | st-citizens |

### 1.22 The supply crates, Atiesh, Barthilas ("SP", "AT", "BA")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SP1 | a supply crate's use: 1-4 plagued critters of one kind (rat, insect or maggot) at the user | `str:634-672` | gameobject_scripts 399000-399062 | One uses crate 399000 (s): `seen` 10441 + 10461 + 10536 together 1-4 at s+3. Lab premise (r219): 399000 is the trapped crate of pool 32941 (max 1, against the lootable 398000); the run needs a lab overlay making 399000 certain (chance 100, a t1/lab write with its restore) | M | = | st-crates |
| AT1 | his spawn: Red Lightning 24240; his staff | `ati:74-82` | 1638711 (1 s after spawn) `rows:344` | `.npc summon 16387` with GM off (a); `spell 24240 by 16387` (or `start`) a..a+5 `mn 1` (a triggered cast: no `start`) | M | = | st-atiesh |
| AT2 | Unholy Aura 28340 and Thrash 12787 kept up | `ati:88-95` | 1638712 / 1638713 | `.list auras` on 16387 at a+3: 28340 and 12787 | M | = | st-atiesh |
| AT3 | Breath of Sargeras at 15 s, then 15-25 s | `ati:100-106` | 1638714 `rows:347` | `start 28352 by 16387` in the Timers step `mn 1` (28352 is the module's script spell, `ati:30`; 28342 was a guess) | M | = | st-atiesh |
| AT4 | Shadow Bolt at a random attacker at 1 s, then 13-18 s | `ati:108-116` | 1638715 `rows:348` | `start <shadow bolt> by 16387` a+0.5..a+3 `mn 1` | M | = | st-atiesh |
| AT5 | disarmed: the staff drops | `ati:68-79` (any MOD_DISARM) | 1638716 / 1638740 (676 / 14251 only) | `.cast 676 triggered` on Atiesh (GM, class-free, said) (s): `go+ ` or `spell 28355 by 16387` s..s+4 `mn 1`; `.gobject near 10` recorded | M | D17 | st-atiesh |
| BA1 | a player within 10 yd in sight wakes him | `bar:46-61` | 1043501 `rows:351` | One walks to 9 yd (s): his stand state / `attack start by 10435` s..s+3 `mn 1` | M | = | st-barthilas |
| BA2 | Furious Anger at 5 s, then every 4 s, 26 casts at most | `bar:37`, `bar:70-82` | 1043511 (phase 2), 1043540 (107 s) | `start 16791 by 10435` a+4..a+6.5 `mn 1` (in the Wake step with BA1 / BA3: r219, a window is clipped to the step that sets its `after` mark); 21-23 casts after a+20 to a+112 (22 expected, ±1 drift); none between the Anger step's own marks at a+108 and a+112 (the cap) | M | D10 | st-barthilas |
| BA3 | Draining Blow at 16 s / 15 s, Crowd Pummel at 12 s / 15 s, Mighty Blow at 8 s / 20 s | `bar:32-37`, `bar:84-105` | 1043512-1043514 `rows:357-359` | `start 16793 by 10435` a+15..a+17.5, `start 10887` a+11..a+13.5, `start 14099` a+7..a+9.5, each `mn 1` | M | D10 (the early-return tick) | st-barthilas |
| BA4 | his death: his dead form | `bar:63-67` | 1043503 `rows:359` (the death event), `rows:513` (its MORPH 3637; a rows defect, r219: MORPH refuses a dead source) | `.npc info` `DisplayID: 3637 (` at d+3 | M | = | st-barthilas |
| BA5 | his evade: phase 0 (Furious Anger again on a second pull) | `bar:Reset` | 1043541 | GM on at a+30 (e); p2: `start 16791 by 10435` p2+4..p2+6.5 `mn 1` | M | = | st-barthilas |

### 1.23 Base data, quests ("T", "Q")

| # | What | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|
| T1 | map 329's instance script `instance_stratholme` (the C++ world's map) | none: the base | M | = | none |
| T2 | the Silver Hand's five run base data (`bsh` never registered) | none | M | = | none |
| Q1 | the quests 5122, 5282, 8945, 20001, 20002 given by GM in Setup (said) | none: GM-given | M | = | none |

### 1.24 Under the loaded module

On a C++ world the module's units find their script by name first (`CreatureAISelector.cpp`). Where `rows` is applied beside the
module (`ai_name` EventAI, W3), their rules never run, so nothing runs twice. The map's instance script is `instance_stratholme`.
The rows' instance-side parts are guarded so they idle under it: the slots, the spawn states, the `map_player_script` traps and
the Unforgiven, the `aura_event_script` loops, and the steps added to the base abominations, Black Guards, Mindless Undead and
the Baron. The guards are the shared condition 43001 (cited by the header as black_morass_as_rows.sql's) and the type-62
condition 230000 (`rows:224`); 6.5 reads both. Rows that ride along on a C++ world:
- the base rows taken away (`rows:280-295`), which the C++ replaced anyway;
- quest 5122's CompleteScript (`rows:1515`): on a C++ world both the script's `QuestCompleted` and the quest_end rows run;
  6.4 reads whether the rows' steps carry the instance guard (329142).

The base units (the abominations, the Black Guards, the Baron) run their base EventAI on both worlds and feed whichever instance
is there.

### 1.25 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | Balnazzar's four spells after the change | Shadow Shock 3 s, Scream 12 s, Sleep 9 s, MC 18 s after the yell (the timers start at the yell, `bal:261-273`) | the initials 7000 / 16000 / 13000 / 22000 frozen in phase 2 (`CreatureEventAI.cpp:1759-1760`), so they start at the yell too: every cast 4 s late | **rows defect, medium, fixed by sh-rows (trt 00add1e7)**: initials 3000 / 12000 / 9000 / 18000 in 1081221-1081224 | st-balnazzar DB7-DB10: green on rows once sh-rows is applied; red before it is the D1 rows defect |
| D2 | the attunement's Holy Light and Holy Shock | cast (custom base values) | left out (header 17) | **rows defect, low, fixed by sh-rows (trt 00add1e7)** (unreachable in play: item 82000) | st-attunement SC3, SC4: green on rows once sh-rows is applied (14009245 Holy Light, 14009246 Holy Shock); red before it is the D2 rows defect |
| D3 | the Fallen Spirits after the attunement's death | they stay (the truncated guid list, `sca:58`) | gone (14009243) | **module wrong, low** (SH2 item 2); the rows carry the meant behaviour | st-attunement SC7: red on C++ |
| D4 | the Fallen Spirits' chase | MoveChase the boss | none (header 17) | accepted | nobody |
| D5 | Anastari's threat at the release | every slot of the loop takes the first player (`ana:182-202`) | the possessed alone (A22-1) | **module wrong, low** (SH2 item 4) | st-anastari AN6: red on C++ |
| D6 | Anastari's health memo | once a fight (`ana:204-215`) | per possession (A22-2) | **module wrong, low** (SH2 item 5) | st-anastari AN7: red on C++ |
| D7 | ziggurat 1 at load | reads `TYPE_NERUB` (`inst:290`) | the Baroness's slot (cond 10070025) | **module wrong, low** (SH2 item 7) | nobody (U, a reload) |
| D8 | Maleki's range | 2D, and 20 yd under 60 % of health or 50 % of mana (`mal:127-147`, NeedMoveCloser, drain or not) | 3D, 40 yd always (header 12) until sh-rows: 1043840 / 1043841 under 10329158 / 10329159, 20 yd under 60 % of health or 50 % of mana, distance truncated, 1 s tick | **rows defect, low, fixed by sh-rows (trt 00add1e7)** | st-maleki MA5: green on rows once sh-rows is applied (up to 21 yd reads as close); MA4 green on both (30 yd, his mana 55 % or more: a premise) |
| D9 | Willey's range | 2D | 3D | accepted | WI8 (flat ground: the same) |
| D10 | Barthilas's Furious Anger | a count of 26; past it each 4 s tick returns early and holds his other timers (`bar:73-81`) | a 107 s phase cap; the other timers run | accepted (header 13) | BA2 reads the 26; BA3's later casts may differ after 105 s (outside its windows) |
| D11 | the Haunting Phantoms' period | one drawn per aura, 30-90 s | four fixed periods (header 7) | accepted | nobody (E) |
| D12 | the rat traps | 5.5 yd 2D, a pet sets them off | 6 yd, no pet | accepted (header 3) | RT1 / RT3 (One at the spot's centre) |
| D13 | the Unforgiven's spot | float | whole yards | none | UF1 |
| D14 | the Mindless Undead's home and the walk's pick | random point, MoveRandom; the walk picks a living abomination | a fixed home; the pick may repeat (header 4) | accepted | RA8 counts 34 |
| D15 | the chest | owned by the player, the first qualifying player only | no owner; one per qualifying player within 500 yd (header 5) | accepted | BR8 (one qualifying player) |
| D16 | Aurius | summoned by the quest player; feigns once a life; faction 1080 | summoned by the Baron; feigns at every killing blow; flag 512 against creatures (header 8) | accepted | AU2, AU3 |
| D17 | Atiesh's staff | any MOD_DISARM | 676 and 14251 only (header 14) | accepted | AT5 (676) |
| D18 | the citizen's dance | SMSG_EMOTE once | emote state 10 (header 15) | accepted | CZ4 reads the evade, not the emote |
| D19 | the guardsman's evade | clears the Timmy flag (`tim:102`) | the same (1041840, header 16) | **module wrong, low** (SH2 item 8); the rows copy it, so both follow the fix | st-timmy TI5: red on both |
| D20 | Dathrohan's change | `< 40.0` | at 39 % (whole percent) | none | DB6 pushes to 35 % |
| D21 | the rows' long chains run on trigger 16100 | the instance's Update (always on) | 16100 made an active object (1610040) so its grid stays | **open**: whether the chains run while One is far (7.4); sh-rows (trt 00add1e7) gates 1610040 by 43001, so 16100 is an active object on rows worlds only | st-baron-clock (One away from the Baron's room; no clause reads 16100 itself) |
| D22 | the run after an unload | lost (`inst:729-742`) | lost (slot flag 1) | none | nobody (U) |
| D23 | the attunement's asking | the whole map | every player in the zone; 500 yd (header 11) | accepted | nobody (U: item 82000) |
| D24 | Anastari's release check | 2 s after the possession | 1 s on later possessions (header 9) | accepted | AN5 (its window holds both) |

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a22a (`Anastari`, 175 lines, i3) | the possession of Two, the release at 25 %, ziggurat 1; Haunting Phantoms | yes for AN4 / AN5 / AN8; `.go creature` past the gates | **retired** 2026-11-08, round 2: CZ2 to st-citizens (Haunting), the 11 s quiet to st-anastari AN5; her place after the release dropped (not judged reliably, the note) |
| a22ac (`Anastari`, i2) | the same on C++ | the same | **retired** 2026-11-08, round 2 |
| a22s (`Balnazzar`, 112, i3) | 2000092 at 75 %: eight spirits, gone after his death; a spirit's knockback; by `.npc summon`, `.damage` | yes for SC5 / SC7 / SC9 | **retired** 2026-11-08 (SC5, SC7, SC9 in st-attunement) |
| a22sc (`Balnazzar`, i2) | the same on C++ | the same (SC7 red on C++) | **retired** 2026-11-08 |
| a22b (`Baron-Rivendare`, 262, i3) | 5122 turned in, the gate, the Baron's yell, 27861, Ysida; the Ramstein / guards prep; the Baron with Aurius; the cage, Ysida, the questgiver flag | yes for BR1, AU1, AU2, AU5, BR7; the prep by `.go` past shut doors | **retired** 2026-11-08, round 2: the doors after the death to st-baron-run BV2 |
| a22b5 (`Baron-Rivendare`, 217, i3) | Aurius's feign (A22-5) | yes for AU3 / AU4 | **retired** 2026-11-08, round 2: AU3 to st-baron-run (the Aurius step) |
| a22bc, a22bc5 (`Baron-Rivendare`, i2) | the same two on C++ | the same | **retired** 2026-11-08, round 2 (2) |
| ac10 (`Maleki`, 193, i1) | AC10's threat store: Maleki's Ice Tomb, Nerub'enkan's webs, a Crypt Beast's webs (negative), Balnazzar's Sleep on Two | yes; the threat read is the one AN6 / MA2 / DB9 reuse | **retired** 2026-11-08, round 2: the threat back to st-maleki MA2 and st-nerubenkan NE1 (the parity half); the zero during the aura, Sleep's and the Crypt Beast's halves not judged (the note) |
| ac10c (`Maleki`, i1) | the same on C++ | the same | **retired** 2026-11-08, round 2 |
| a22r (`Ramstein`, 157, i3) | the 13 abominations, the port, ziggurat 4, Ramstein, gate 49594 for 91 s, five guards 60 s later | yes for RA1, RA4, RA8, RA9 | **retired** 2026-11-08 (RA1, RA4, RA5, RA8-RA10 in st-ramstein) |
| a22rc (`Ramstein`, i2) | the same on C++ | the same | **retired** 2026-11-08 |
| a22 (`_dungeon`, 359) | Willey's riflemen and gate; Maleki's drain; the change to Balnazzar; the skeletons (32); no 2000092; no doubles; with `module unload` and a C++ step | the reads are sound; the module switch breaks the convention | **retired** 2026-11-08, round 2: the second pull's gate to st-willey WI2, no 2000092 to st-balnazzar DB14; exactly 32 skeletons dropped (12 of 32 points in view) |
| a22f (`_dungeon`, 133, i3) | Willey's stand at 15 yd, the change to Balnazzar, guardsman 54070 | yes for WI8, DB6, TI1 | **retired** 2026-11-08, round 2: DB6's quiet to st-balnazzar, the guardsman's despawn to st-timmy TI1 |
| a22fc (`_dungeon`, i2) | the same on C++ | the same | **retired** 2026-11-08, round 2 |
| a22p (`_dungeon`, 358) | the B321 pilot of a22 (a `scene` setup) | a harness pilot, not a card | **retired** 2026-11-08, round 2 |
| a22pw, a22pwc, a22w, a22wc (`_dungeon`) | a22p / a22 split by `stratholme_world_split.py` into rows and C++ halves | generated twins | **retired** 2026-11-08, round 2 (4) |
| ar18 (`_dungeon`, 457, i2) | C++: Willey, Dathrohan's lines, the Ghostly Citizen's emotes / the Blaster / phantoms, a crate, Aurius at 1 hp, Nerub'enkan, Atiesh | yes, on C++ only | **retired** 2026-11-08, round 2: AU3 to st-baron-run, CZ5 far and CZ8 to st-citizens, the crate's despawn to st-crates SP1, the gate to st-willey |
| a22i (`_events`, 150, i3) | the three crystals, the ports 6911 / 6908, the ziggurats at the three deaths | yes for CR1-CR3, AN8, NE4, MA6 | **retired** 2026-11-08, round 2: the Thuzadin Acolyte speaker to st-crystals CR2 |
| a22ic (`_events`, i2) | the same on C++ | the same | **retired** 2026-11-08, round 2 |
| a22t (`_events`, 117, i3) | trap A, the Unforgiven | yes for RT1, UF1 | **retired** 2026-11-08 (RT1, RT2, RT6 in st-traps; UF1 in st-unforgiven) |
| a22tc (`_events`, i2) | the same on C++ | the same | **retired** 2026-11-08 |

2026-11-08: an old card goes when every mechanic it judges is judged by
an st-* card. Retired 6 (a22s, a22sc, a22r, a22rc, a22t, a22tc): `RETIRED` in `st_cards.py` removes their folders, `MAP.tsv` and
`INDEX.md` rows; their flat `Claude outputs/karty/test/<id>.toml` went on trt main. Kept 19 (a22a, a22ac, a22b, a22bc, a22b5, a22bc5,
ac10, ac10c, a22, a22p, a22w, a22wc, a22pw, a22pwc, a22f, a22fc, ar18, a22i, a22ic): each judges a mechanic no st-* card judges
(the Fate column; the mapping and the one line a card: trt `Claude outputs/st-flat-retire-20261108.md`). Round 2 (the owner via
the reviewer, 2026-11-08: what the flat cards test does not matter, the st-* cards must test all the C++ module does and that the rows do the
same) retired the 19 too: each of their gaps is a clause in an st-* card or one line in the note's "Round 2" with its reason. The
full-length st-baron-clock went the same day: st-baron-clock-scaled judges its clock clauses (tested-scaled; the r273
full-length green stands), BV2's evade half is judged by no card (the note's "## st-baron-clock").

## 3. Gap classes (every E and U line)

- **E** (6):
  - AU6 (the event is spent at the first fight);
  - AN9 (an evade during a possession);
  - CR4 (no such spawn);
  - SC8 (an evade under eight spirits);
  - PM4 (chances);
  - RT5 (One has no pet).
- **U** (5):
  - BR9, RA12, AN10 (an instance reload, refused by the 20 s rule and the lab lease);
  - RA13 (30 idle minutes);
  - DB14 (item 82000 does not exist).

## 4. Party spec

One is a Warrior, Alliance, level 60 (`.levelup`, read by `UnitLevel('player')`), against bosses of 58-62. One holds a boss by
melee; the profile's god mode keeps him alive and `.modify hp` (it sets max too: fine on One, never on a boss) keeps a 500000 buffer
for the reads. In this core god is a 1 HP floor (`SetInvincibilityHpThreshold(1)`, Commands.cpp:14380; Unit.cpp:882-913): every hit
still lands and is read, only the kill is skipped. `.god off` and its premise come only on a card that judges One's death
(`head(god_off=True)`); no Stratholme card does (the DA7 / DA9 reason is BRS's). r277 (st-postmaster): with god off, an aura that
re-reads stamina (Wailing Dead 7713) cut the `.modify hp` maximum to 2349 and the Postmen killed him. A boss's health moves
only by `.damage` pushes. A Warrior because MA3 needs a victim without mana (Drain Life, not Drain Mana) and AT5 needs Disarm 676.

- **16 cards are One alone.**
- **st-anastari** and **st-balnazzar** need One and Two grouped (the memory recipe: `group` / `group_member` rows in t1_char,
  One 1, Two 4). Two is a second Warrior who stands in melee behind One with less threat. He is the possession's, the Sleep's
  and the Mind Control's target and holds no reads; One reads his state by Lua (`UnitIsCharmed('Two')`, `UnitHealth('Two')`).
- **st-baron-run** needs One with 5122 in hand (`.quest add 5122` + `.quest complete 5122`, turned in by One's gossip, played),
  20001 rewarded and 20002 in the log (GM, said) for BR8, and 8945 in the log for BR7.
- **st-citizens** needs 5282 in the log and Egan's Blaster 13289 (`.additem 13289`, then worn once by a played bag right-click: InventoryType 26, r242).

## 5. Card plan (18 cards)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| st-willey | `_dungeon` | i2 (or i1 / w2) | i3 (or w1) | Setup; Walk (four legs, trap A under GM); Gate; Pull; Timers; Range; Riflemen; Evade; Again; Death; Cannon | W2, W3, X2, WI1-WI10 | 420 s |
| st-timmy | `_dungeon` | i2 | i3 | Setup; Walk; Pull; Guardsman; Death; Timmy; Enrage; Unbind; Again (evade, p2, kill) | W2, W3, X2, TI1-TI5 | 480 s |
| st-balnazzar | `Balnazzar` | i2 | i3 | Setup (group); Walk; Pull; Dathrohan; Change; Balnazzar (with Two); NoDathrohan; Evade; Again; Death; Skeletons | W2, W3, X2, DB1-DB13 | 480 s |
| st-attunement | `Balnazzar` | i2 (see 7.2) | i3 | Setup; Summon; Timers; Heal; Spirits; Melee; Death; Horseman | W2, W3, X2, SC1-SC7, SC9 | 300 s |
| st-postmaster | `_events` | i2 | i3 | Setup; Box1; Box2; Box3; Malown; Death | W2, W3, X2, PM1-PM3 (PM4 recorded) | 300 s |
| st-unforgiven | `_events` | i2 | i3 | Setup; Walk; Spot; Out; Again; Kill | W2, W3, X2, UF1, UF2 | 200 s |
| st-traps | `_events` | i2 | i3 | Setup; GMSpot; SpotA; Open; Again; Out; In (2214); SpotB; OpenB | W2, W3, X1, X2, RT1-RT4, RT6 | 360 s |
| st-citizens | `_events` | i2 | i3 | Setup; Emotes; Pull; Haunting; Dance; Rude; Blaster; Soul; Freed | W2, W3, X2, CZ1, CZ3-CZ8 | 300 s |
| st-crates | `_events` | i2 | i3 | Setup; Walk; Crate | W2, W3, X2, SP1 | 120 s |
| st-atiesh | `_dungeon` | i2 | i3 | Setup; Summon; Auras; Timers; Disarm; Death | W2, W3, X2, AT1-AT5 | 200 s |
| st-barthilas | `_dungeon` | i2 | i3 | Setup; Wake; Timers; Anger (to a+110); Evade; Again; Death | W2, W3, X1, BA1-BA5 | 330 s |
| st-anastari | `Anastari` | i2 | i3 | Setup (group); Walk; Pull; Timers; Possess; Release; Second; Death | W2, W3, X1, AN1-AN8 | 360 s |
| st-nerubenkan | `_dungeon` | i2 | i3 | Setup; Walk; Pull; Timers; Scarabs; Death | W2, W3, X1, NE1-NE4 | 220 s |
| st-maleki | `Maleki` | i2 | i3 | Setup; Walk; Pull; Timers; Range; Drain; DrainRange; Death | W2, W3, X1, MA1-MA6 | 260 s |
| st-crystals | `_events` | i2 | i3 | Setup; Ports (before); Crystal1; Crystal2; Crystal3 | W2, W3, X1, CR1-CR3 | 420 s |
| st-ramstein | `Ramstein` | i2 | i3 | Setup (the crystals by GM kills, said); Pull; Evade; Kills 1-13; Ramstein; Timers; Evade2; Again; Death; Slaughter; Guards | W2, W3, X1, RA1, RA3-RA11 | 600 s |
| st-ramstein-walk | `Ramstein` | i2 | i3 | Setup (one hop to the abomination 54050); Walk (a second abomination's aggro by a GM hit 10 s after the first); GM evade | W2, W3, X1, RA2 | 150 s |
| st-baron-run | `Baron-Rivendare` | i2 | i3 | Setup (quests; the crystals, abominations, Ramstein by GM kills, said); Medallion; Gate; Again; Guards; Baron (not selectable read); Pull (Aurius); Push; Death; Cage; Chest | W2, W3, X1, BR1, BR2, BR7, BR8, BR10, AU1-AU5, AU7, BV1 | 1020 s (r220: + the 34 undead kills) |
| st-baron-clock-scaled | `Baron-Rivendare` | the lab build of fork scaled/sh-baron-2 29a1c12f9 (i2, or i1 / w2) | i3 / w1 with scaled/st-baron-clock.sql | Setup (lab line); Gate; Scaled (the premise: the 10-minute yell at g+210); Wait; Room; Fail | W2, W3, X1, BR1, BR3-BR6 (tested-scaled) | 480 s (st-baron-clock, the real 45 min, retired 2026-11-08:; its r273 green stands) |

**Expected reds:**
- on rows: none once sh-rows (trt 00add1e7) is applied (DB7-DB10, MA5, SC3 and SC4 are red only before it: D1, D8, D2);
- on C++: **AN6** (D5: the threat loop); **AN7** (D6: the health memo); **SC7** (D3: the spirits stay);
- on both: **TI5** (D19: no Timmy after an evade).

Open for the lab: D21 (st-baron-clock-scaled, at a tenth, records whether the rows' chains ran with One far from trigger 16100). D4, D7, D11, D22, D23
are not seen by any card.

### 5.1 Card spec

A generator `test-cases/Stratholme/st_cards.py`, on the pattern of `Blackrock-Spire/bs_cards.py`, `Scholomance/so_cards.py` and
`Stormwind-Vaults/sv_cards.py`.

- It uses the same helpers: `render`, `write_card`, `update_map`, `retire`, `pick`, `pick_alive`, `gm_kill`, `hp_to`,
  `lab_proof`, `trash_clear`, `engage_at_spawn`, `back_off`, `gps_probe`, `trtheard`, `FERR`.
- Each card's `[card]` has:
  - `dungeon = "Stratholme"`, `suites = ["Stratholme"]`, `covers = ["modules/mod-stratholme/"]`;
  - `depends` = the module, `rows:Stratholme`, `trt:crates/trt/`.
- Each card has a header comment naming its C++ run and its rows run, and its ROWS_PENDING list (empty for all 18; the rows
  exist).
- Quotes cite the row ids. The text is English.

Rules every card keeps:
- **Setup premises, said, with room.**
  - Out of the map, `.instance unbind 329`, then a fresh instance by the side's trigger (X1 or X2).
  - W2 waits for its reply (`wait_for` 20 s) in a 22 s window; `lab_proof` puts a `.gps` round trip between the pick and
    `.npc aiinfo`.
  - The unit's `seen <entry>` at the hop; One's level set and read.
  - A premise failure is "nelze posoudit". FERR runs from Setup.
- **The walks.** A walk is `walk_to` in legs of 140 yd or less (the host caps 150), on the street from the trigger, over
  spawn spots for a leg past 90 yd (FD1, 1.1); every leg's FALLBACK hop is at its floor + 0.25. Exceptions (sh-floor review C2): the crystal walks (191, 250, 278 yd), the postmaster's
  after-clear walk (245 yd) and st-baron-clock's Away walk (347 yd) are over the host's 150 yd cap and always hop.
  - A Live-side walk crosses trap A with GM on and turns GM off after it (RT4 makes that safe; st-traps reads the trap itself).
  - An Undead-side walk past Barthilas: he is killed by GM in Setup (said), except in st-barthilas.
  - The gauntlet gate 49592 (lock 879, GO_FLAG_LOCKED at create): the Key to the City 12382 by `.additem` (player setup, said; the Broken Cadavers 10383 near it die to a GM-on `.die` sweep before GM off, r226), the
    trash within 40 yd of its near side 3724.8 -3601.5 cleared (all west of the gate: no hop passes it), then One clicks it GM off
    from 3.5 yd and waits 7 s for the key's 5 s Opening (a22b: with GM off and the trash standing, its hits broke the Opening).
  - No `.go` past a shut door; the gates and ports are opened by their mechanics (the crystals for 6911 / 6908, Ramstein for
    49594, the guards for ziggurats 4 / 5).
- **A card tests only its own thing.** The Setup sets only the state the subject needs, read from the module and the rows and cited (the C++ line, the row id). It does not start with walks: it first clears the interfering trash by AoE, then reaches the subject with one teleport (`.go creature` / `.go xyz`) next to him, on his level, within pull reach, followed by a `.gps` same-level premise (|dz| < 3, distance <= 15 yd); a walk stays only when the walk is the subject, and then the card states `setup_reason`. No per-spawn hops, no kill of a unit the subject does not need dead.
- **The trash clear (the SM rule of hop-and-kill per spawn is withdrawn).** Clear only the trash that interferes with the subject (it would join the fight, stand on the walk, or is a unit the card reads), by the server-side clear action or by `.aoedamage`, as far as possible from outside, where a hop in would aggro. Then one teleport next to the subject, on his level, within pull reach, followed by a `.gps` same-level premise (|dz| < 3, distance <= 15 yd). A walk-in to a unit uses navmesh `walk_to` legs, never a straight `until CheckInteractDistance` hold, unless the same-level premise came first. "Hop" means a GM `.go` teleport. No per-spawn hops, no hop-again retry, no name pick per spawn. Marks `tc0` / `tce`. A walk stays only when the walk is the subject, and then the card states `setup_reason`. The premise stays a wire read of the deaths: `hp- <entry> 0/` per entry after `tce`, with min counts of the listed spawns that interfere.
  - the lists (candidates for the clear, not hops): the base spawns of the trash entries within 40 yd in 3D of the card's fight and walk spots, the farthest first,
    from 6.1; never a boss, never a unit the card reads (never a citizen in st-citizens, never an acolyte the card counts in
    st-crystals, never an abomination in st-ramstein);
  - the read-back `hp- <entry> 0/` per unit after `tce`; in the fight windows, a premise forbid of `attack start by <entry> on `
    for the clear's entries;
  - a missing spawn on a world is a cannot-judge, never a red.
- **Played, not set.**
  - Played: the pulls by One's swing (`engage_at_spawn`), the walks by `walk_to`, the uses (the gate, the boxes, the cannon, the
    crate) by `use`, the Blaster and Disarm by the item / the spell, the emotes by `DoEmote`, 5122's turn-in by the gossip.
  - GM only for the setup (unbind, level, items, quests, the trash clear, the chains' kills of the long cards), the health
    pushes (`hp_to`), the gated kills after the read windows (`gm_kill`, FALLBACK), the evades by GM on, the two summons
    (FALLBACK, said), and the reads (`.gps`, `.npc info`, `.list auras`, `.gobject near`, `.npc near`).
- **Anchored windows.** Every window starts at its mark and ends inside its step. The 500 ms tick of the rows timers is in each
  window's slack (±1.5 s around a cast time, more for a range). No cumulative windows.
- **The 20 s rule.** No logout, no `.go` out of the map while a read is open. st-traps leaves the map once between A and B
  (its reads closed), and re-enters by 2214 within 15 s.
- **Melee reads** come from the combat log (`attack start`, the hit lines), not wire.log.

| card | where | hops | entries |
|---|---|---|---|
| st-willey | his yard (3573.6 -2937.3) and the street to it | 6.1 | the street's Scarlet trash (never 10418 54070, never 11054) |
| st-timmy | 54070 (3664.3 -3157.1) and Timmy's spot | 6.1 | the courtyard's trash, the other 10418 within 40 yd |
| st-balnazzar, st-attunement | Dathrohan's hall (3413.6 -3042.0) | 6.1 | the hall's Scarlet trash; the five standing skeletons at 3551-3555 -3070 (a22's note) |
| st-postmaster | boxes 47277, 47276, 45220 | 6.1 | the trash within 40 yd of each box (never 10384 / 10385 the card does not read) |
| st-unforgiven | 3712.6 -3429.3 | 6.1 | the square's trash |
| st-traps | spot A (3612.3 -3335.4), spot B (3919.9 -3547.3) | 6.1 | the trash within 40 yd of either |
| st-citizens | a Ghostly Citizen near 3471.3 -3363.8 | 6.1 | the trash but the citizens and souls |
| st-crates | crate 399000 (3729.1 -3450.5) | 6.1 | the crate's street |
| st-atiesh | an empty street on the Live side after the clear | 6.1 | the spot's trash |
| st-barthilas | 3663.2 -3619.1 | 6.1 | the gate's trash (never 10917) |
| st-anastari | 3855.3 -3715.8 | 6.1 | her ziggurat's trash |
| st-nerubenkan | 3855.0 -3528.8 | 6.1 | his ziggurat's trash |
| st-maleki | 4035.8 -3647.8 | 6.1 | his ziggurat's trash |
| st-crystals | the three crystals | 6.1 | none: the acolytes are the card's own kills (GM but the last) |
| st-ramstein, st-baron-run, st-baron-clock-scaled | the gate's near side (st-baron-*: `gate`, Aurius, Barthilas, 3724.8 -3601.5), the slaughter square, the Baron's room | 6.1 | the gate's and the square's trash but the abominations; the chain's own kills are GM, said |

The cards, step by step:
- **st-willey.** Setup: unbind, in by 2217, W2 at Willey (by the walk's last leg). Gate: WI1. Pull (a): WI2, WI5, WI6 and WI9
  in the Timers. Range: One backs off to 15 yd (b): WI7, WI8; to 35 yd: WI8's chase. Evade: GM on (e), WI3. Again: GM off, p2.
  Death: gm_kill after p2+25 (d), WI4. Cannon: One uses 176216 (s), WI10.
- **st-timmy.** Pull 54070 (a): TI2. Death: gm_kill at a+10 (d): TI1. Timmy: One pulls him (a2): TI3; push to 8 % (h1): TI4;
  gm_kill. Unbind (out under 15 s, a fresh instance): Again: pull 54070, GM on (e), GM off, p2, gm_kill: TI5.
- **st-balnazzar.** Pull (a) by One, Two in melee 3 s later: DB1-DB5. Change: push to 35 % at a+20 (h1): DB6. Balnazzar: from t
  to t+25: DB7-DB10 (Two's state by Lua), DB11; One heals Two by `.modify hp` after the Sleep and the MC (said). Evade: GM on (e),
  DB12. Again: p2, gm_kill at p2+10 (d): DB13.
- **st-attunement.** Summon (a, GM off, FALLBACK said): SC1, SC2, SC4; Heal: push to 80 % at a+2 (h1), SC3 by a+36. Spirits: push
  to 70 % (h2): SC5, SC6. Death: gm_kill at h2+40 (d): SC7. Horseman: a fresh summon of 2000093 at One's feet with GM off (the
  hostile summon pulls at once; One stands within 3 yd, s): SC9.
- **st-postmaster.** Box1-Box3: One uses 47277, 47276, 45220 (b1-b3), killing each box's postmen (GM, said) between: PM1, PM2.
  Malown: One pulls (a): PM3 (PM4 recorded). Death: gm_kill.
- **st-unforgiven.** Walk to 25 yd of the spot under GM on, GM off. Spot: walk in (s): UF1. Out to 30 yd and back (s2): UF2.
  Kill: gm_kill of the five (the card leaves no enemy pulled).
- **st-traps.** GMSpot: GM on at spot A (s0): RT4. SpotA: GM off, walk onto A (s): RT1; the critters killed by GM (said). Open:
  RT2. Again: walk off and back on A (s2): RT6. Out, In by 2214, walk to B: SpotB, OpenB: RT3 and its RT2 read.
- **st-citizens.** Emotes: CZ3 out of a fight. Pull a Ghostly Citizen (a): CZ1; Dance: CZ4; Rude (a second citizen, within
  3 yd): CZ5. Blaster: the Blaster on a third citizen out of a fight (s): CZ6; on a rising Restless Soul (s2): CZ7, CZ8.
- **st-crates.** Walk; Crate: SP1.
- **st-atiesh.** Summon (a, GM off, FALLBACK said): AT1-AT4. Disarm at a+20 (s): `.cast 676 triggered` on Atiesh (GM, said; One's class
  is not fixed): AT5. Death: gm_kill.
- **st-barthilas.** Wake: One walks to 9 yd (s, a): BA1, BA3. Anger: One held to a+110: BA2. Evade, Again: BA5. Death: BA4.
- **st-anastari.** Pull (a) by One, Two in melee at a+3: AN1-AN3; One to 25 % by a plain GM hit at a+12 (so the possession can
  take Two only), Two healed at a+14, the threat read at a+17; AN4. Release: GM `.damage` Two to 20 % (h1): AN5, AN6. Second: Two
  to 80 % before the second possession (GM, said), released at 20 %: AN7. Death: gm_kill (d), AN8.
- **st-nerubenkan.** Pull (a): NE1-NE3. Death: NE4.
- **st-maleki.** Pull (a): MA1, MA2. Range: One backs off to 30 yd: MA4. Drain: push to 55 % (h1): MA3. DrainRange: under 60 % of
  health (the push holds NeedMoveCloser, drain or not) One at 30 yd: MA5. Death: MA6. MA4's premise: his mana 55 % or more.
- **st-crystals.** Ports: 6911, 6908 `GO State` 1. Crystal1-3: the acolytes near each crystal killed by GM, the last one by One
  (k): CR1, CR2; after the third, CR3.
- **st-ramstein.** Setup: the crystals' acolytes by GM kills (said), the ports read open. Pull the first abomination (a): RA1;
  Evade (e): RA3. Kills 1-13: GM kills of twelve, One kills the thirteenth (k13): RA4, RA5. Ramstein pulled (a2): RA6, RA7;
  Evade2: RA11; Again; Death (gm_kill, d): RA8; Guards: RA9; GM kills of four, One kills the fifth: RA10.
- **st-ramstein-walk.** Walk: One pulls the abomination 54050 (p), a GM hit pulls the nearest Bile Spewer 10 s later (h2): no walk-down
  before h2+19, one in h2+19.5..h2+24.5 (RA2); GM on, both evade.
- **st-baron-run.** Setup: the quests (Q1), the chain through RA9 by GM kills (said). Medallion: One turns 5122 in at Aurius
  10917 (AU1); this comes before the chain, because 10917 stands at the gauntlet. Gate: One, GM off, the Key to the City in the
  bags and the near side cleared, clicks 49592 (g = the yell): BR1; Again: BR2.
  Baron: BR10 (not selectable before RA9, selectable after). Pull (a): One walks the Black Guards' corridor first (r220, as st-baron-clock), then BV1, AU2, AU3 (the Baron's own blows), AU7. Push to 15 %
  (h1): AU4. Death: gm_kill (d): BR7, BR8, AU5.
- **st-baron-clock-scaled.** The Baron's clock at a tenth (DECISIONS A39 / A53, the owner 2026-11-08: 2700 s -> 270 s, lab,
  tested-scaled); the full-length st-baron-clock is retired, its r273 green stands. The C++ side is the lab build of
  fork scaled/sh-baron-2 29a1c12f9 (`instance_stratholme.cpp` :446 :842 :846 :859 :872 :885 :892 /10), the rows side the overlay
  scaled/st-baron-clock.sql (3291002 p4, 3291022 p0, 3291023 delays /10; the 3 s before Ysida's line kept). Setup: a new instance,
  the clear of the gate's near side, one hop to the gate's near side with the same-level premise, W2 read from there at Aurius,
  the Key to the City, the lab line (`.instance unload`'s reply). Gate (g = the Baron's yell): BR1. Scaled: One idles at the gate,
  GM on; the premise is the 10-minute yell at g+210 (an unscaled world yells at g+2100), 27863 with it: BR3. Wait: 27864 with the
  5-minute yell at g+240, Ysida's line 3 s after it: BR4. Room: a marked FALLBACK hop to the room floor (the chain needs about 460 s,
  the scaled run ends at 270 s), Ysida 1 by `.npc near 30`; 27865 at g+264: BR5. Fail: the fail yell, the cage 82643 open, Ysida's
  line and her death at g+270: BR6. D21 is recorded (One far from trigger 16100). Not seen by any card: BV2's evade half.

## 6. Open SELECTs (the lab, read-only)

Literal, for the lab on d6_world (or 1181dev's world) when a first run needs them:

```sql
-- 6.1 the trash within 40 yd of each card spot (one spot shown; the generator repeats it per spot)
SELECT c.guid, c.id, t.name, ROUND(SQRT(POW(c.position_x-3573.57,2)+POW(c.position_y+2937.31,2)+POW(c.position_z-125.085,2)),1) AS d
FROM creature c JOIN creature_template t ON t.entry = c.id
WHERE c.map = 329 HAVING d <= 40 ORDER BY d DESC;
-- 6.2 the entries this sheet guesses or needs: riflemen, Mindless Undead, the cannonball, the Fallen Spirit, the displays
SELECT entry, name, display_id1, faction, unit_flags, ai_name, script_name FROM creature_template
WHERE name IN ('Crimson Rifleman', 'Mindless Undead', 'Fallen Spirit') OR entry IN (160018, 10435, 2000092, 2000093, 2000094, 2000095, 2000096, 16387, 16031, 10931, 10917);
-- 6.3 item 82000 (the attunement's key)
SELECT entry, name FROM item_template WHERE entry = 82000;
-- 6.4 the quests, and quest 5122's end script guard
SELECT entry, Title, CompleteScript FROM quest_template WHERE entry IN (5122, 5282, 8945, 20001, 20002);
SELECT * FROM quest_end_scripts WHERE id = 5122;
SELECT * FROM conditions WHERE condition_entry IN (329142);
-- 6.5 the guards the rows ride on under the C++
SELECT * FROM conditions WHERE condition_entry IN (43001, 230000, 329113, 329126, 10329001, 10035004);
-- 6.6 the gates and doors as spawned
SELECT guid, id, position_x, position_y, position_z, state FROM gameobject WHERE map = 329 AND id IN (175357, 175358, 175380, 175379, 175381, 175405, 175796, 175374, 175373, 181071, 175969);
-- 6.7 the gauntlet gate's lock
SELECT entry, type, flags, data0, data1 FROM gameobject_template WHERE entry IN (175357, 181071);
-- 6.8 the spell ids the windows name (Trample, Knockout, Holy Strike, Breath of Sargeras, Shadow Bolt, the slap, Furious Anger)
SELECT entry, name FROM spell_template WHERE entry IN (5568, 17307, 16336, 17405, 27861, 27863, 27864, 27865, 24627, 28438, 25292, 25902, 24240, 28340, 12787, 16791, 16793)
   OR name IN ('Holy Strike', 'Breath of Sargeras', 'Shadow Bolt') AND entry IN (SELECT datalong FROM creature_ai_scripts WHERE id IN (14009241, 1638714, 1638715, 1038415, 1038515));
-- 6.9 the startup line (W1): grep the world's last start log for "[mod-stratholme]"
```

## 7. Notes for the first runs (questions for the lab)

- 7.1 The C++ class names of W2 ("World proof") are guesses from the struct names. The first C++ run records them; the
  generator then pins them.
- 7.2 st-attunement on a C++ world pushes 2000092 under 75 %, which runs `SummonAdds` ("TODO: Crashes the server",
  `sca:151`). The old a22sc (retired 2026-11-08) ran the same push on i2; its run is not read here. Run the C++ half first on a world 230 has been told
  of (memory: announce runs). If the world dies, the run is red with the crash, SH2 item 1 goes first, and no further C++ run of
  st-attunement happens until it is fixed.
- 7.3 (closed) The Baron's 2700 s clock: the scaled lane was picked (DECISIONS A39 / A53, the owner 2026-11-08). st-baron-clock-scaled
  runs it at a tenth, on both the C++ clock (`inst:Update`) and the rows' delays (3291022 / 3291023), tested-scaled with live and restore
  proven; the full-length run (st-baron-clock) is retired, its r273 green stands.
- 7.4 D21: on a rows world, whether the chains on trigger 16100 (3291022 / 3291023) fire while One stands at the gauntlet
  (about 300 yd off). 1610040 makes the trigger an active object; st-baron-clock-scaled records BR3-BR6 there. If they do not fire, it is
  a rows defect (a chain host in a grid that unloads).
- 7.5 The quest setup: 5122's turn-in by gossip after `.quest complete`; 13289 for 5282; 20001 rewarded and 20002 in the
  log for the chest (6.4 confirms the quests exist).
- 7.6 BR6: the cage opens on a fail and Ysida dies. Record it; whether the open cage is meant is SH2 item 16.
- 7.7 st-atiesh: `.npc summon 16387` with GM off pulls at once. Record whether his staff GO is there at a+3 (AT1).
- 7.8 The walks: record any leg that sticks (the 150 yd cap is the generator's; the street's corners are not).
- 7.9 The two grouped cards need Two in One's group (memory: the grouped login recipe). A run without the group is a
  premise failure, not red.
- 7.10 RA8's 34: if a world counts fewer, record where the Mindless Undead went (D14: the rows' fixed home).

## 8. Coverage check (Opus, 2026-11-07)

Board task SH1. This is an independent inventory of the module (24 registered names, about 4700 lines of C++) against
`sql/base`. It covers every entry naming one of the scripts; the instance's objects (the gates, the ports, the ziggurats, the
traps, the cage, the boxes, the cannons, the crates); the summons (the riflemen, Timmy, Balnazzar, the skeletons, 2000092 and
the spirits, the scarabs, Malown and the postmen, the Unforgiven, Ramstein, the Mindless Undead, the Black Guards, Ysida,
Aurius, the critters); and the objects the scripts touch. All of it is read against `rows` on fork/1181dev.

### 8.1 Every row to its card

Read by a card:
- W2, W3, X1, X2;
- BR1-BR8, BR10; AU1-AU5, AU7; BV1, BV2; RA1, RA3-RA11;
- AN1-AN8; NE1-NE4; MA1-MA6; CR1-CR3;
- WI1-WI10; TI1-TI5; DB1-DB13; SC1-SC7, SC9;
- PM1-PM3; UF1, UF2; RT1-RT4, RT6; CZ1, CZ3-CZ8;
- SP1; AT1-AT5; BA1-BA5.

No card:
- M: W1 (a log read for the lab), BV3 (base), T1, T2, Q1 (base or GM-given);
- E: AU6, AN9, CR4, SC8, PM4 (recorded), RT5, CZ2;
- U: BR9, RA12, RA13, AN10, DB14.

### 8.2 Rows defects and module defects

Rows defects (4, all fixed by sh-rows, trt 00add1e7; 0 open):
- **D1, medium, fixed by sh-rows (trt 00add1e7).** Balnazzar's four spells are 4 s late on rows: Shadow Shock, Psychic Scream, Sleep and Mind Control are
  1081221-1081224, with initials 7000 / 16000 / 13000 / 22000. They are frozen through phase 2 (`CreatureEventAI.cpp:1759-1760`),
  so they count from the yell, where the C++ counts 3000 / 12000 / 9000 / 18000 from the same yell. The fix (done) sets the
  initials to 3000 / 12000 / 9000 / 18000 in 1081221-1081224.
- **D8, low, fixed by sh-rows (trt 00add1e7).** Maleki's 20 yd range under 60 % of health or 50 % of mana was missing (the C++ NeedMoveCloser, `mal:127-147`,
  set on every update whether or not he drains). The fix (done) is the stand / chase pair 1043840 / 1043841 under conditions 10329158 / 10329159 (3D, truncated, 1 s tick).
- **D2, low, fixed by sh-rows (trt 00add1e7).** The attunement's Holy Light and Holy Shock were missing. It is unreachable in play (item 82000). The fix (done) is 14009245 (Holy Light 25292) and 14009246 (Holy Shock 25902 on BOTTOMAGGRO).
- **Leak, 1610040, low, fixed by sh-rows (trt 00add1e7).** Ysida's trigger 16100 rule 1610040 (SET_ACTIVEOBJECT) ran on C++ worlds beside the module, which made the trigger an active object there. It is now under 43001, so it is an active object on rows worlds only (D21).

Rows doc defect, fixed by sh-rows (the text is gone): the header's "mod-stratholme is the switch ... `module unload`" (`rows:5-8`, `rows:11`) and the same in
`stratholme.py:33-39` are stale since.

The rows carry the meant behaviour where the C++ is wrong (D3, D5, D6, D7); they must stay so when SH2 fixes the C++. D19 is
copied from the C++ and must follow SH2 item 8.

Module defects, the **SH2 list** (a fix on a branch off fork/1181dev 156b0b977):
1. **High, a world crash.** `sca:151-166`: `SummonAdds` carries its author's "TODO: Crashes the server" and is reached at 75 %
   (`sca:257-258`). The phase-2 lambdas (`DoAfterTime` with a raw `creature` capture, `sca:265-280`) are unreachable behind the
   nesting (item 3) but dangle if made reachable. Fix: prove the crash on a lab world (7.2), keep the spirits as `ObjectGuid`s,
   and capture guids, not pointers.
2. Low. `sca:58`: the spirits' guids are kept as `std::list<uint32>`, which truncates them. `DespawnAdds` (`sca:168-188`) never
   finds them and they stay (D3). Fix: `GuidList`.
3. Low. `sca:249-336`: phases TWO-FIVE are nested inside `if (IsPhase() == ONE)`, so past 75 % only melee is left. Fix: un-nest,
   or delete the dead phases.
4. Low. `ana:182-202`: the threat loop gives every slot the first player's threat (D5). Fix: store the possessed player's threat
   alone.
5. Low. `ana:204-215`: the health memo is taken once a fight (D6). Fix: per possession.
6. Low. `ana:212-220`: she NearTeleports to the target before the cast; a failed cast leaves her there. Fix: move after
   `CAST_OK`.
7. Low. `inst:290`: ziggurat 1 at load reads `TYPE_NERUB` (D7). Fix: `TYPE_BARONESS`.
8. Low. `tim:87-102`: the guardsman's `Reset` clears `m_bIsTimmySpawner`, set after it in the constructor, so after any evade
   no Timmy comes (D19). Fix: set it from the guid in `Reset`. The rows (1041840) follow.
9. Low. `wil:137-146`: `ToggleGate` uses `pInstance` without a null check.
10. Low. `aur:91`, `aur:106`: `UpdateAI` uses `m_pInstance` without a check (`Reset` checks it, `aur:33`).
11. Low. `ram:52-58`: the timers are set after an instance check, so without an instance they are not initialized.
12. **Medium.** `inst:1061-1070`, `inst:1016`: Ramstein and the Black Guards are TIMED_OR_DEAD 30 min. A Ramstein left alive 30
    minutes despawns with the event IN_PROGRESS and is never summoned again in that instance, so the Baron is never selectable
    (RA13). Fix: a dead-or-manual despawn, or re-summon on the despawn.
13. Low. `inst:850-858`: the gate traps' timer can wrap (an unsigned subtraction).
14. Trivial, dead code: the rat-trap functions `inst:745-797` (Rat1 inverted), `npc_placeEcarlateGUID`, the service-entrance
    and elders' port guids (`inst:277`, `inst:323`), `mobs_rat_pestifere` (`str:371-628`, its registration commented out at
    `str:707-712`). Fix: remove.
15. Low. `bsh` (161 lines) compiled, never registered (no `AddSC` in `ldr:35-48`). Fix: register it (the instance tracks the
    five, `inst:665-680`) or remove it.
16. **Open.** `inst:Update`: at the fail the cage opens and Ysida dies (BR6). The cage opening on a fail may be unintended.
    Record (7.6); fix only on the owner’s word.
17. Low. `inst:729-742`: `Load` turns the run IN_PROGRESS into NOT_STARTED, so a 20 s unload loses the clock and the gate
    starts a fresh 45 minutes (BR9).
18. Low. `str:162`: the Freed Soul is summoned at 0, 0, 0, then moved. Fix: at the soul.
19. Low. `str:340-349`: a crystal whose first scan finds no acolyte never falls (CR4).
20. Low. `ner`: `CryptScarab_Timer` is not initialized.
21. Low. `bar:73-81`: after 25 angers each 4 s tick returns early, holding the other timers (D10).
22. Low. The texts are hard-coded: Balnazzar's says and yells (`bal:143`, `bal:200`, `bal:267`) and the attunement's
    (`sca:85`, `sca:196`, `sca:200`, `sca:239`). Fix: broadcast texts.
23. Doc. README:31 says "26 script names (27 `Name =` lines)"; the module has 24 registered of 26. README's "Module off" and
    :38-39 still say `module unload`.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every once-only line `mn 1 mx 1`; the summons `seen` with exact counts (3 postmen, 3 / 6 riflemen, 4 phantoms, 8 spirits, 30 critters, 34 undead, 5 guards, 32 skeletons); every forbid has its window; the doors read before and after; DB7-DB10, MA5, SC3, SC4 (rows), AN6, AN7, SC7 (C++), TI5 (both) read red today |
| 2. GM-set vs played | played: the walks, the crossings (2214, 2217, the trap spots, the Unforgiven's spot), the pulls, the gate's use, the boxes, the cannon, the crate, the Blaster, Disarm, the emotes, 5122's turn-in. GM-set: unbind, level, items, quests, the trash clear, the chains' kills (crystals, abominations, Ramstein, guards) in the long cards, the postmen and critters cleared, the health pushes, the gated kills, the evades by GM on, the two summons (2000092, 16387, 2000093: FALLBACK, said) |
| 3. places a player cannot reach | no `.go` past a shut door; 6911 / 6908 by the crystals, 49594 by Ramstein, ziggurats 4 / 5 by the guards; the attunement and Atiesh by summon only (said) |
| 4. which world | W2 in every Setup, W3 recorded; the header names each card's C++ and rows run |
| 5. shortcut kills | the chains' kills are GM-set and said; the last kill of each chain is One's (k, k13, k5g) so the read follows a played death; the boss deaths are gated kills after the read windows; the death reads (AN8, NE4, MA6, RA8, TI1, DB13, BR7, BR8) read the death itself |
| 6. anchored windows | `a`, `a2`, `p2`, `h1`, `h2`, `e`, `t`, `d`, `s`, `s0`, `s2`, `b`, `b1`..`b3`, `g`, `k`, `k13`, `k5g`, `c1`..`c3`, `x`, each set by the act and ending inside its step |
| 7. scaled | st-baron-clock-scaled: the Baron's 2700 s at 270 s (A39 / A53, tested-scaled, restore proven); the full-length st-baron-clock is retired, its r273 green stands (7.3) |
| 8. what the card does not see | the E and U rows (section 3); a reload (BR9, RA12, AN10); the 30-minute despawn (RA13); the attunement in play (DB14) |
| 9. console errors | FERR from Setup in every card |
| 10. staleness | `depends` = the module, `rows:Stratholme`, the dated rows update a card reads past the line (`rows:20261117100000`: st-ramstein, st-ramstein-walk, st-anastari, st-baron-run), `trt:crates/trt/` |

## Counts

134 mechanic rows: M 123, E 6 (AU6, AN9, CR4, SC8, PM4, RT5), U 5 (BR9, RA12, RA13, AN10, DB14). The rows are W1-W3,
X1, X2, BR1-BR10, AU1-AU7, BV1-BV3, RA1-RA13, AN1-AN10, NE1-NE4, MA1-MA6, CR1-CR4, WI1-WI10, TI1-TI5, DB1-DB14, SC1-SC9, PM1-PM4,
UF1, UF2, RT1-RT6, CZ1-CZ8, SP1, AT1-AT5, BA1-BA5, T1, T2, Q1. 118 M are read by a card (CZ2 since round 2, RA2 since the walk timer of 20261117100000); 5 M have no card (W1, BV3, T1, T2, Q1).

D: 24 (D1-D24):

| Class | Count | D |
|---|---|---|
| rows defects (fixed by sh-rows, trt 00add1e7; 0 open) | 3 | D1 medium; D2, D8 low (the 1610040 leak is a fifth line under D21, also fixed) |
| module wrong | 5 | D3, D5, D6, D7, D19 |
| open | 1 | D21 |
| accepted | 12 | D4, D9, D10, D11, D12, D14, D15, D16, D17, D18, D23, D24 |
| none | 3 | D13, D20, D22 |

SH2: 23 items:

| Severity | Count | Items |
|---|---|---|
| high | 1 | item 1 (the world crash) |
| medium | 1 | item 12 |
| low | 18 | |
| trivial | 1 | item 14 |
| doc | 1 | item 23 |
| open | 1 | item 16 |

Old cards: 25, all retired on 2026-11-08 by `st_cards.py`: 6 first (a22s, a22sc, a22r, a22rc, a22t, a22tc), the other 19 in round 2
(section 2; trt `Claude outputs/st-flat-retire-20261108.md`). The full-length st-baron-clock is retired too.

New cards planned: 18, none built:

| Folder | Cards |
|---|---|
| `_dungeon` | st-willey, st-timmy, st-atiesh, st-barthilas, st-nerubenkan |
| `Balnazzar` | st-balnazzar, st-attunement |
| `_events` | st-postmaster, st-unforgiven, st-traps, st-citizens, st-crates, st-crystals |
| `Anastari` | st-anastari |
| `Maleki` | st-maleki |
| `Ramstein` | st-ramstein, st-ramstein-walk |
| `Baron-Rivendare` | st-baron-run, st-baron-clock-scaled (lab, tested-scaled; st-baron-clock retired 2026-11-08) |

Expected reds:
- rows: DB7-DB10, MA5, SC3, SC4;
- C++: AN6, AN7, SC7;
- both: TI5.

Open for the lab: D21 (st-baron-clock-scaled), 7.2 (the attunement's crash on C++).

Rows: `rows` exists on fork/1181dev for all 24 registered names.
