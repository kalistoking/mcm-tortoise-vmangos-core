# Windhorn Canyon (map 820): the audit sheet

Opus 5.5, 2026-11-09 (board task WH1, step 1). Same structure as `test-cases/Dire-Maul/SHEET.md`; the closest sibling is
`test-cases/Frostmane-Hollow/SHEET.md` (the same tier-1 generator, the same "C++ as rows" shape). the owner’s rule of
2026-11-01: a dungeon is covered by its module and by every boss, event, scripted NPC and object; measure the C++ first, then
make the rows identical (rows that differ from the C++ are a rows defect unless the C++ is proven wrong, A16). Row ids (NG3,
SH5 ...) are cited in the quotes of the cards to be generated; D-numbers are the parity differences of section 1.8.

It covers the whole module `modules/mod-windhorn-canyon`: 4 registered names from 2 `AddSC` (`ldr:21-22`):
`boss_bonespeaker_narlgom` 62780 and `npc_champion_rotag` 62785 (`nar:184-195`), `boss_chieftain_shalk_blackwind` 62782 and
`npc_windhorn_storm_guardian` 62865 (`wc:135-146`). Map 820 has no instance script. It also covers the base data of the
dungeon that no module owns: the four lords (Pathun Duskhide, Prophet Stormhoof, Ambassador Vortalus, Walgan Bloodcaller),
the Spirit of Champion Rotag, the Blackwind Bloodguard's ritual and the scripted trash (`w0608:2699-2912`).

**Count:** 43 mechanic rows: M 37, E 3, U 3 (36 M read by a new card; BA10, the 16 base trash spell lists, has no card,
section 3). **Cards: 6** new (`wh-` prefix, none exist yet); the 2 old cards a49c and a49i3 are **retired**, their five steps
carried (folders removed 2026-11-09, once all six wh-* cards were green on rows and on C++). **Rows:** **exist** for all 4 names on fork/1181dev: `windhorn_canyon_as_rows.sql` (Narlgom, Rotag, Shalk, 122 lines)
and `windhorn_storm_guardian_as_rows.sql` (the residues, 35 lines), both written by trt `scripts/tier1_rows.py`; plain EventAI,
no condition, no instance slot. **D: 12** (open 4, module wrong 0, accepted 5, equal on both 3). **Module defects (WH2): 7
items** (high 0, medium 0, low 2, trivial 3, doc 2). **Rows defects: 3** (R1-R3, all low) and one rows doc item.

Research only: no run, no MySQL, no lab. Live-only facts are open checks in section 6; lab questions in section 7. Sources:

- **C++** = `modules/mod-windhorn-canyon/` on fork/1181dev **311ed7276**, read by `git show fork/1181dev:<path>` in
  `<wow>\source\tortoise-wow_AIBot\tortoise-wow`. The module's and the rows' last change is the merge 946f41087 of
  2026-11-02. This worktree is tc/wh-sheet off fork tc/cards-new-way 31f796e07. About 410 lines:
  - `ldr` = `src/mod_windhorn_canyon_loader.cpp` (24): conf `mod-windhorn-canyon.Enable`, default true (`ldr:16`); the lines
    "[mod-windhorn-canyon] disabled by mod-windhorn-canyon.Enable -- no script registered" (`ldr:18`) or "[mod-windhorn-canyon]
    Windhorn Canyon's scripts registered from the module" (`ldr:23`).
  - `h` = `src/windhorn_canyon.h` (44): ids 62771, 62785, 62866 (`h:6-8`); spells 11445, 41121, 42004, 51187, 57747
    (`h:13-17`); texts -1999929..-1999948 (`h:22-41`).
  - `nar` = `src/boss_bonespeaker_narlgom.cpp` (197): Narlgom `nar:9-141` (Reset `:16-22`, Aggro `:24-29`, JustDied `:31-34`,
    JustReachedHome `:36-40`, JustRespawned `:42-46`, UpdateAI `:48-92`, the idle channel `:100-122`, its stop `:124-134`);
    Rotag `nar:143-171`.
  - `wc` = `src/windhorn_canyon.cpp` (148): Shalk `wc:9-86`; the Storm Guardian `wc:88-122`.
  - `conf` = `conf/mod-windhorn-canyon.conf.dist` (12); `readme` = `README.md` (23).
- **Rows** = `rows` = `sql/d6/windhorn_canyon_as_rows.sql` (122) on the same sha: header `rows:1-25`, templates `rows:27-30`,
  broadcast texts `rows:32-55`, events `rows:57-73`, scripts `rows:75-101`, generic script `rows:103-107`, the 13 repointed
  TALKs `rows:109-122`. `restore` = `sql/d6/windhorn_canyon_restore.sql` (24). `sg` = `sql/d6/windhorn_storm_guardian_as_rows.sql`
  (35), `sgr` its restore (6). AC4: `sql/d6/ac4_polar_summon_prototype.sql` (`ac4p`) and `sql/d6/ac4_positions_whole.sql`
  (`ac4w`). Generator: trt `scripts/tier1_rows.py:566-672` (A3) and `:675-705` (the Storm Guardian).
- **World** (no Windhorn row in `sql/base`; all in `sql/database_updates/world/`): `w0510` = `20260510092659_world.sql`
  (templates `:1853-2026`: Bloodguard 62771 `:1872`, Narlgom 62780 `:1880`, Shalk 62782 `:1882`, Storm Guardian 62865 `:1931`,
  Storm Residue 62866 `:1932`); `w0608` = `20260608174707_world.sql`, the live set: it deletes every creature and gameobject of
  map 820 (`w0608:5-6`) and writes templates `:12-99` (61410 `:96`, 62785 `:97`), addons `:104-162`, spawns `:2027-2327`,
  gameobjects `:2332-2481`, scales `:2520-2633`, script_texts `:2677-2697`, the base EventAI `:2699-2796`, creature_spells
  `:2797-2912`, the spell list and script names `:2913-2935`; `w1102` = `20261102100726_world.sql` (the HP params 50 -> 49,
  `w1102:51-52`). `spl` = `sql/base/tw_world_spell_template.sql`.
- **Core** on fork/1181dev: `CreatureEventAI.cpp`, `CreatureAI.cpp`, `Unit.cpp`, `Player.cpp`, `ScriptMgr.h`, cited by line.

Spawns (`w0608`): Narlgom guid 2592916 at -7642.72 -3646.20 223.37 (`:2306`); Shalk 2593030 at -7511.33 -3797.62 285.04
(`:2308`); Rotag 2592917 at -7639.95 -3636.02 224.08 (`:2311`), 10.5 yd from Narlgom, stand state 7 (`:142`); seven Storm
Guardians 2593786-2593793 (2593791 not among them; a49's pick 2593792 stands, one Deathtotem 7 yd off); Pathun 2592763,
Stormhoof 2592951, Vortalus 2592831, Walgan 2592840 with two Bloodguards 2592841 / 2592842. Scales: Narlgom 1.35, Shalk 1.7,
Rotag 1.4, Storm Guardian 1.7 (`w0608:2520-2633`).

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes or a chance, **U** unobservable (the
reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

Marks: `a` the pull, `h1` the push under 50 %, `e` an evade, `hm` home after the evade, `d` a death, `a2` a second pull.

## 1. Inventory

### 1.1 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the module's startup line | `ldr:18`, `ldr:23` | none (the switch) | the world log line | M | n/a | every card's Setup (premise) |
| W2 | the AI of a scripted unit | class `boss_bonespeaker_narlgomAI`; `AIName:` empty without the package, `EventAI` with it (the script found by name wins) | `CreatureEventAI`, `AIName: EventAI` (`rows:27-29`, `sg:18`) | `.npc aiinfo` on the card's first unit (reply waited for) | M | n/a | every card |

W2 on Rotag: the C++ prints Combat-Movement on (it never moves because `AttackStart` is empty, `nar:157`), the rows print it off
(`rows:91`). By construction; no card reads that field as parity (section 7, point 8).

### 1.2 Bonespeaker Narlgom (62780), "NG"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| NG1 | out of combat: Targeted Arcane Channeling 51187 at Rotag (nearest alive 62785 within 100 yd), first at 1 s, never while casting, 5 s after a take, 1 s after a failure; Rotag laid down | `nar:20`, `nar:50-53`, `nar:95-122` | 6278005 TIMER_OOC 1 s / 5 s, NOT_CASTING + CHECK_RESULT (`rows:65`), cast + stand 7 (`rows:88-89`) | `start 51187 by 62780` (Narlgom's cast, **not** Rotag's aura list: Rotag's template carries 51187 itself, `w0608:97`) | M | = | wh-narlgom |
| NG2 | at aggro: the channel stops, 51187 off Rotag, Rotag out of combat, lying | `nar:26-27`, `nar:124-134` | 6278001 AGGRO (`rows:61`): INTERRUPT_CASTS, REMOVE_AURA, COMBAT_STOP, STAND 7 on Rotag (`rows:79-82`) | `aura- 62785 51187` a..a+3 `mn 1` | M | = | wh-narlgom |
| NG3 | aggro line "My powers will lead us to victory!" | `nar:28`, `h:31` | `rows:83`, text `rows:36` | chat a..a+3 `mn 1 mx 1` | M | = | wh-narlgom |
| NG4 | Bone Armor 11445 on himself at 0-1 s while not on him, retried until it takes; then 14-31 s | `nar:18`, `nar:69-78` | 6278003 TIMER_IC flags 9 0-1 s / 14-31 s (`rows:63`), CF_AURA_NOT_PRESENT (`rows:86`) | `start 11445 by 62780` a..a+2.5 `mn 1` | M | D6 | wh-narlgom |
| NG5 | Rain of Fire 57747 at his victim at 1-2 s, then 17-22 s | `nar:19`, `nar:80-89` | 6278004 TIMER_IC flags 9 (`rows:64`, `rows:87`) | `start 57747 by 62780` a..a+3 `mn 1` | M | D6 | wh-narlgom |
| NG6 | at 50 %: Summon Rotag 42004 (interrupts his channel), once per fight, retried until the cast starts; the line "The Windhorn were just a nuisance!" | `nar:59-67`, `h:32` | 6278002 HP 49 CHECK_RESULT (`rows:62`, `w1102:51`), CF_INTERRUPT_PREVIOUS (`rows:84`), TALK (`rows:85`) | `start 42004 by 62780` and the line h1..h1+4 `mn 1 mx 1` | M | D7 | wh-narlgom |
| NG7 | the Spirit of Champion Rotag 61410 appears (42004: summon wild, miscValue 61410, `spl:24096`) | the spell | the same spell | `seen 61410 hp` h1..h1+12 `mn 1 mx 1` (the cast time, section 7 point 5) | M | = | wh-narlgom |
| NG8 | death line "I do not fear death... I embrace it..." | `nar:31-34` | 6278006 DEATH (`rows:66`, `rows:90`) | chat d..d+3 `mn 1 mx 1` | M | = | wh-narlgom |
| NG9 | after an evade the channel comes back only at home | `JustReachedHome`: allowed again, 1 s (`nar:36-40`); not allowed from Aggro to home (`nar:26`) | the OOC rule keeps counting out of combat, the walk home included (`CreatureEventAI.cpp:1755-1773`); `Reset` re-arms it at 1 s (`:1110-1140`) | `start 51187 by 62780` hm..hm+3 `mn 1`; forbid it e..hm (rows: D5) | M | D5 | wh-narlgom-evade |
| NG10 | after an evade the 50 % summon and its line come again | `Reset` clears the flag (`nar:21`) | a non-repeatable rule re-arms at `EnterCombat` (`CreatureEventAI.cpp:1281-1310`) | second pull a2, push h2: the line and `seen 61410 hp` h2..h2+12 `mn 1` | M | = | wh-narlgom-evade |

### 1.3 Champion Rotag (62785) and his spirit (61410), "RO", "SP"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RO1 | he lies dead at spawn, at every channel, at Narlgom's pull | `nar:150-153`, `:161`, `:169`, `:115`, `:132`; addon stand 7 (`w0608:142`) | 6278501 SPAWNED (`rows:67`, `rows:93`), `rows:82`, `rows:89`, 6278502 / 6278504 (`rows:94`, `rows:97`) | eyes at the Idle and Half shots (no wire field for stand state) | E | = | wh-narlgom |
| RO2 | he never fights a player | immune to players (unit_flags 33024 = 0x8000 + 0x100, `w0608:97`); REACT_PASSIVE, empty `MoveInLineOfSight` / `AttackStart` (`nar:152`, `:156-157`) | the same flags; NO_AGGRO (`rows:29`), no chase, no melee (`rows:91-92`) | Lua `UnitAffectingCombat('player')` nil after 10 s beside him; forbid "Champion Rotag hits you" a..h1 | M | = | wh-narlgom |
| RO3 | if anything puts him in combat, out of it at once | `CombatStop` every update (`nar:166-167`) | 6278503 TIMER_IC 1 s (`rows:69`, `rows:95-96`) | none: no player act puts him in combat (immune to players) | U | D4 | none |
| SP1 | the spirit's spawn line "I have returned..." | base 6141001 SPAWNED (`w0608:2700`, `:2715`) | the same rule, TALK repointed (`rows:110`) | none: a summon's spawn rule fires before `Map::Add` (FH T2, `Frostmane-Hollow/SHEET.md:260`), section 7 point 1 | U | D10 | none (an info read in wh-narlgom) |
| SP2 | the spirit fights the players (faction 16, EventAI, no spell list) | base (`w0608:96`) | base | combat "Spirit of Champion Rotag hits you" h1..h1+20 `mn 1` | M | = | wh-narlgom |

### 1.4 Chieftain Shalk Blackwind (62782) and the Blackwind Bloodguard (62771), "SH", "BG"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SH1 | aggro line "You challenge the chieftain of the Blackwind? So be it." | `wc:24-27`, `h:38` | 6278201 (`rows:71`, `rows:98`) | chat a..a+3 `mn 1 mx 1` | M | = | wh-shalk |
| SH2 | at 50 % in combat, once per fight: "The Grimtotem will endure!" | `wc:36-38` | 6278202 HP 49 (`rows:72`, `w1102:52`, `rows:99`) | chat h1..h1+3 `mn 1 mx 1` | M | D7 | wh-shalk |
| SH3 | at the same moment one Blackwind Bloodguard at -7546.97 -3762.46 282.90 o 5.50, active, gone after 300 s or at death | `wc:40-43`; the flag set even if the summon fails (`wc:51`) | TEMP_SUMMON 62771, 300000, ACTIVE, TIMED_OR_DEAD_DESPAWN, the same xyz (`rows:100`) | `seen 62771 hp` h1..h1+3 `mn 1 mx 1` | M | = | wh-shalk |
| SH4 | the Bloodguard calls "Chieftain I come to your aid!" | `wc:45`, `h:40` | generic 6277105 run on the summon (`rows:100`, `rows:107`) | chat h1..h1+3 `mn 1 mx 1` | M | D8 | wh-shalk |
| SH5 | the Bloodguard attacks one of Shalk's attackers at random (One, the only one) | `wc:47-48` | attack target 4, random hostile (`rows:100`) | `target 62771 -> player` h1..h1+3; combat "Blackwind Bloodguard hits you" h1..h1+20 `mn 1` | M | = | wh-shalk |
| SH6 | death line "My death means little... the Grimtotem shall not be defeated..." | `wc:29-32` | 6278203 (`rows:73`, `rows:101`) | chat d..d+3 `mn 1 mx 1` | M | = | wh-shalk |
| SH7 | Berserker Charge 19471 at a random hostile, 0-2 s, then 19-26 s | his spell list (`w0608:2908`, `:2914-2918`) run by `ScriptedAI::UpdateAI` (`wc:79`) | the same list run by EventAI | `start 19471 by 62782` a..a+3 `mn 1` | M | = | wh-shalk |
| SH8 | Flame of Shalk 41121 (area, 200 fire every 5 s, healing -52 %, `spl:23696`) at 11-13 s, then 32-47 s | the list (`w0608:2908`) | the same | `start 41121 by 62782` a+10.5..a+13.5 and `spell 41121 by 62782` a+12.5..a+16.5 `mn 1` (hit or Resist: against a level 60 One his hit chance is under 1 %, `Object.cpp:4071-4079`, so `aura+ player 41121` is never the read; r349) | M | = | wh-shalk |
| SH9 | the Flame comes off in water | a 500 ms poll of the map's players while Shalk fights: removed when the head is under (`wc:54-77`; `Player::IsUnderwater`, `Player.h:2282`, `Player.cpp:22557`) | the spell's interrupt flag NOT_ABOVEWATER (`rows:30`): removed as the player enters deep water (`Player.cpp:1324-1326`) | none: needs deep water near Shalk (section 7 point 2) | E | D3 | none |
| SH10 | after an evade the half line and the Bloodguard come again | `Reset` clears the flag (`wc:20`) | the HP rule re-armed at `EnterCombat` | none: the first Bloodguard lives 300 s and joins the second fight, so a second count is not clean; = by source | U | = | none |
| BG1 | the Bloodguard's Bloodguard Ritual 36732 at 50 % (base) | base 6277101 (`w0608:2754`, `:2789`) | base | push the Bloodguard under 50 %: `start 36732 by 62771` `mn 1` | M | = | wh-shalk |

### 1.5 The Storm Guardian (62865) and the Storm Residues (62866), "SG"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SG1 | Thrash 3391 at 0-2 s, then 28-29 s | its spell list (`w0608:2911`), run by `ScriptedAI::UpdateAI` | the same list run by EventAI | `start 3391 by 62865` a..a+3 `mn 1` (or a `Thrash` combat line) | M | = | wh-storm-guardian |
| SG2 | at its death three Storm Residues (498 hp, `w0510:1932`), active | `wc:94-120` | three DEATH rules 6286501-03 (`sg:24-26`), TEMP_SUMMON 62866 ACTIVE (`sg:32-34`) | `seen 62866 hp` d..d+3 `mn 3 mx 3` | M | = | wh-storm-guardian |
| SG3 | they attack the killer | a random attacker, else the living killer (`wc:96-98`); the random branch is dead: the threat list is deleted before `JustDied` (`Unit.cpp:1418`, `:1429`) | the provided target, the killer (`sg:32-34`, dataint3 0) | `target 62866 -> player` d..d+3 `mn 3` | M | D2 | wh-storm-guardian |
| SG4 | where they stand | 1.5 yd triangle in world axes: (+1.5, 0), (-0.75, +1.3), (-0.75, -1.3), the corpse's z and facing (`wc:100-115`) | at contact distance beside the corpse at 0 / 120 / 240 degrees (`sg:11-13`, `sg:32-34`) | `.gps` on the guardian before the kill and on each residue after: each 1.5 yd (+-0.2) from the corpse | M | D1 | wh-storm-guardian |
| SG5 | they despawn after 300 s if alive | TIMED_OR_DEAD_DESPAWN 300000 (`wc:115`) | despawn type 1, 300000 (`sg:32-34`) | One stands, never swings: `gone 62866` d+298..d+305 `mn 3` | M | = | wh-storm-guardian |

### 1.6 The base data of the dungeon (no module), "BA"

These rows are in the world DB only; the package touches none of them except the 13 TALK steps (D10). Both worlds read the same
rows (the DB is pooled), so each is `=` by source; the cards prove that the dungeon plays.

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| BA1 | Pathun Duskhide 62779: aggro, 50 %, death lines; Shadow Bolt list (6266 / 14030 / 11554) | `w0608:2701-2703`, `:2716-2718`, `:2906` | the three lines, one `start` of his list | M | = (D10) | wh-lords |
| BA2 | Pathun: threat reset at 50 % | 6277901 (`w0608:2758`, `:2793`) | none: one player, no threat read in 1.12 | E | = | none |
| BA3 | Prophet Stormhoof 62781: three lines; list 11672 / 11712 / 57748 | `w0608:2704-2706`, `:2719-2721`, `:2907` | the lines, one `start` | M | = (D10) | wh-lords |
| BA4 | Ambassador Vortalus 62783: three lines; Engulfing Vortex 36578 at 50 %; list 22355 / 6982 | `w0608:2707-2709`, `:2722-2724`, `:2759`, `:2794`, `:2909` | the lines, `start 36578 by 62783` | M | = (D10) | wh-lords |
| BA5 | Walgan Bloodcaller 62784: three lines; Enrage 28131 at 15 %; list 16044 / 16727 | `w0608:2710-2712`, `:2725-2727`, `:2760`, `:2795`, `:2910` | the lines, `start 28131 by 62784` | M | = (D10) | wh-lords |
| BA6 | Blackwind Overseer 62766: Blackwind Aura 36730 at spawn and after an evade | `w0608:2752-2753`, `:2788` | `aura+ 62766 36730` after `.respawn`, and after an evade | M | = | wh-trash |
| BA7 | Deathtotem Bonespeaker 62774: a Skeletal Servant 12420 and Demon Armor 11734 at spawn and after an evade (12420 only when his servant is dead: a creature's living pet is never replaced, `Unit.cpp:5717-5743`, `Spell.cpp:6471-6475`; r349) | `w0608:2755-2756`, `:2790-2791` | `spell 12420` / `spell 11734` after `.respawn`, and after an evade with the servant 8477 killed first | M | = | wh-trash |
| BA8 | Deathtotem Avenger 62777: Enrage 15716 at 50 % | `w0608:2757`, `:2792` | `start 15716 by 62777` | M | = | wh-trash |
| BA9 | Deathtotem Behemoth 62985: Consuming Rage 4514 at 50 % | `w0608:2761`, `:2796` | `start 4514 by 62985` | M | = | wh-trash |
| BA10 | the 16 base trash spell lists (62759 .. 62778, 62985; the EventAI of 62774, 62777, 62985 is BA7-BA9) | `w0608:2891-2905`, `:2912` | none (section 3) | M | = | none |

### 1.7 Objects, the way in

No gameobject of map 820 has a script in the module or the rows. Whether one has a base gameobject / event script, and whether
map 820 has areatriggers, is open check 5. The way in: game_tele 945 `windhorncanyon` at -5315.93 -3284.54 -42.80 map 1
(`20260522141111_world.sql:279-290`); a49 used the Thousand Needles exit and `.instance unbind 820` (`a49c:66-67`).

### 1.8 Parity differences (D)

| D | What differs | C++ | Rows | Kind | Seen by |
|---|---|---|---|---|---|
| D1 | the residues' place | 1.5 yd, world-axis offsets (`wc:100-115`) | contact distance (half a yard and both radii, a 1.7-scaled guardian) at facing-relative angles (`sg:11-13`); AC4's prototype makes it 1.5 yd at angle o **from the facing** (`ac4p:11`, renumbered POLAR_SOURCE 5 by `ac4w:7`, `ScriptMgr.h:834`), still not world axes | **open, rows defect R1** (low). Exact: OFFSET_SOURCE 4 (`ScriptMgr.h:833`), dataint 262146 (2 or 4 << 16), x / y = the C++ offsets, z 0 | SG4 (red on rows until R1) |
| D2 | the residues' target | a random attacker, else the killer; the random branch never runs (`Unit.cpp:1418` deletes the threat list before `:1429` JustDied) | the killer (`sg:13-14`) | **equal on both** (WH2 item 1) | SG3 |
| D3 | where the Flame of Shalk comes off | head under water, polled every 500 ms, all map players, only while Shalk lives (`wc:54-77`) | on entering deep water (swim depth, not head under); a player already swimming when it lands keeps it (`rows:16-19`, `Player.cpp:1324-1326`) | **open** (low; DECISIONS candidate 1). The flag sits in `spell_template` and acts on a C++ world too (1.9) | none (E, section 7 point 2) |
| D4 | Rotag after a combat stop | never moves or swings: `AttackStart` empty (`nar:157`) | `OnCombatStop` turns combat movement and melee back on (`CreatureAI.cpp:438-446`); 6278501 sets them off only at spawn (`rows:67`, `rows:91-92`); the FH D2 shape | **open, rows defect R2** (low: immune to players, NO_AGGRO, so no player act reaches it) | none (U, RO3) |
| D5 | the idle channel after an evade | only from home + 1 s (`nar:26`, `nar:36-40`) | the OOC rule may fire on the walk home (`CreatureEventAI.cpp:1755-1773`), then 1 s after `Reset` (`:1110-1140`) | **open, rows defect R3** (low; whether a cast takes while he walks: section 7 point 3) | NG9 |
| D6 | timer granularity | per update | a 500 ms tick, no PRECISE flag (`rows:63-65`) | accepted (as in every tier-1 dungeon) | NG4, NG5 windows widened by 0.5 s |
| D7 | the 50 % edge | `GetHealthPercent() <= 50.0f` (`nar:59`, `wc:36`) | HP rule max 49 on a truncated percent (`rows:62`, `rows:72`, `w1102:51-52`): under 50 % | accepted (FH D4); differs only at exactly 50 % | NG6, SH2 pushes land under 50 % |
| D8 | the Bloodguard's call and attack order | the call, then `AttackStart` (`wc:45-48`) | the attack, then the generic script with the call (`ScriptCommands.cpp:691-790`, dataint2) | accepted (same tick) | SH4, SH5 |
| D9 | one cast per update | a taken Bone Armor or Rain returns before melee (`nar:74`, `nar:85`) | independent rules | accepted (one melee swing at most) | none |
| D10 | the 13 base TALK steps (61410, 62779, 62781, 62783, 62784) | with script_texts ids they still speak, with a DB error at load (FH D8, `ScriptMgr.cpp:504-511`) | repointed to broadcast texts with the same text and sound (`rows:109-122`, `rows:36-55` vs `w0608:2677-2697`) | **equal on both** (pooled) | BA1-BA5 lines |
| D11 | the package's shared rows on a C++ world | (1.9) | (1.9) | **equal on both** (pooled) | W2 records the package |
| D12 | the restore | puts back `flags_extra` 0 / 0 / 134217728 and `auraInterruptFlags` 0 as absolute values (`restore:4-7`), `flags_extra` 0 on 62865 (`sgr:4`) | n/a | accepted (open check 4) | none |

### 1.9 Under the loaded module (what the package adds on a C++ world)

| Rows the package writes | Acts on a C++ world? | Why |
|---|---|---|
| `ai_name` EventAI on 62780, 62782, 62785 (`rows:27-29`), 62865 (`sg:18`) | no | the script found by name wins (`CreatureAISelector.cpp:45`, FH SHEET `:32`); their rules never run |
| `flags_extra` NO_AGGRO on 62785 (`rows:29`) | yes, without effect | the C++ Rotag is passive with an empty `MoveInLineOfSight` already (`nar:152-156`) |
| `auraInterruptFlags` NOT_ABOVEWATER on 41121 (`rows:30`) | **yes** | a spell row: on a C++ world with the package the Flame goes at swim depth before the C++ poll sees a head under; so D3 shows only against a C++ world without the package |
| the 13 repointed TALK steps (`rows:109-122`) | yes | base EventAI entries; the same text and sound (D10), one DB error less at load |
| broadcast texts, the generic script 6277105 | yes, inert | read only by the rows' rules |

Verdict: nothing doubles (the scripts replace the AI). The one row that changes C++ behaviour is the Flame's spell flag (D3).

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a49i3 (`Narlgom`, 165 lines, 5 steps, rows on i3) | K1 the channel and Rotag passive; K2 Narlgom's pull, Bone Armor, Rain, the 50 % summon; K3 his death; K4 Shalk with the Bloodguard; K5 the Storm Guardian's residues | partly. K1's channel check (`a49i3:68` = `a49c:76`) takes `62785: 51187` or `aura+ 62785 51187`, which Rotag's **template aura** 51187 (`w0608:97`) satisfies with no channel at all; only `51187 by 62780` reads Narlgom. K2-K5 read what they claim. No W1 / W2, no Flame, Charge, Thrash, ritual, evade, position or base-lord read | **retired**: K1-K3 to wh-narlgom (K1's check narrowed to `start 51187 by 62780`), K4 to wh-shalk, K5 to wh-storm-guardian |
| a49c (`Narlgom`, 173 lines, the same 5 steps, C++ on i2) | the same; its header says the rows' differences are not read (`a49c:6-11`) | the same as a49i3 (the two differ in the header comment, the id, the title and one `depends` line: `a49c:1-13`, `:37-38`, `:52`) | **retired** (the C++ twin is each new card's C++ run) |

Kept from a49: the Thousand Needles exit and `.instance unbind 820` from outside (`a49c:66-67`); `.gm off` + `.damage 1` as the
pull with `.god on`; `{ melee = true }` after the pull (B232, `a49c:134`); the forbid window for "Champion Rotag hits you"
ending at h1 (the spirit's lines contain the same text, `a49c:106-108`); the push sizes (1500 a hit on Narlgom, 2000 on Shalk).

## 3. Gap classes (every E and U line)

- **E** (3): RO1 (stand state: eyes on the shots), SH9 (needs deep water near Shalk; D3), BA2 (a threat reset with one player).
- **U** (3): RO3 (no player act puts Rotag in combat; D4 hangs there), SP1 (a summon's spawn line before `Map::Add`; lab point 1
  may move it to M), SH10 (the first Bloodguard joins a second fight).
- **M without a card** (1): BA10, the 16 base trash spell lists: no module or rows touches them; DECISIONS candidate 2.

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), a level 60 Warrior, `.god on` in the Setup. GM only for the setup and the reads
(`.gm on/off`, `.god on`, `.instance unbind 820`, `.go creature|xyz`, `.damage`, `.npc aiinfo`, `.gps`, `.respawn`). No bots.
SH5's "one of Shalk's attackers" is One by construction.

## 5. Card plan (6 cards)

| Card | Folder | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| wh-narlgom | `Narlgom` | i2 | i3 | Setup; Idle; Pull; Half; Death | W1, W2, NG1-NG8, RO1, RO2, SP2 (SP1 as an info read) | 200 s |
| wh-narlgom-evade | `Narlgom` | i2 | i3 | Setup; Pull; Evade (GM on, out of reach); Home; Again (a2, h2) | W1, W2, NG9, NG10 | 220 s |
| wh-shalk | `Shalk` | i2 | i3 | Setup; Pull; Half; Ritual (the Bloodguard under 50 %); Death | W1, W2, SH1-SH8, BG1 | 200 s |
| wh-storm-guardian | `_dungeon` | i2 | i3 | Setup (`.gps` on 2593792); Pull; Death; Places (`.gps` on each residue); Despawn (300 s, no swing) | W1, W2, SG1-SG5 | 420 s |
| wh-lords | `_dungeon` | i2 | i3 | Setup; Pathun; Stormhoof; Vortalus; Walgan (pull, push 50 % / 15 %, kill) | W1, W2, BA1, BA3-BA5 | 360 s |
| wh-trash | `_dungeon` | i2 | i3 | Setup; Overseer; Bonespeaker; Avenger; Behemoth (`.respawn` reads, a push to 50 %) | W1, W2, BA6-BA9 | 240 s |

Every card runs on both worlds. Expected reds: wh-storm-guardian SG4 on rows (D1, until R1); wh-narlgom-evade NG9's forbid on
rows if the OOC rule fires on the walk home (D5, lab point 3). Everything else is expected green on both; a rows world needs the
package (W2 says so).

## 6. Open checks (the lab, read-only)

1. The live map 820 rows match `w0608`: guids 2592916, 2592917, 2593030, 2593786-2593793; `creature_template.auras` of 62785 =
   51187; `spell_list_id` of 62782 / 62865 = entry, of 62780 = 0 (`w0608:2913-2923`).
2. Which packages each world carries: `SELECT id, dataint, x, y, o FROM creature_ai_scripts WHERE id IN (6286501, 6286502,
   6286503)` (dataint 2 = `sg`, 65538 = `ac4p`, 327682 = `ac4w`); `event_param1` of 6278002 / 6278202 (49 = `w1102`).
3. `spell_template.auraInterruptFlags` of 41121 on each C++ world (128 = the package acts there, 1.9).
4. `flags_extra` of 62780 / 62782 before the package: `w0510:1880`, `:1882` read 0 by column order; the restore writes 0.
5. Gameobject scripts, event scripts and areatriggers on map 820 (`w0608:2332-2481` places gameobjects; none named in the module).
6. `movement_type` of the Storm Guardian 2593792 (a49 says it stands; some guardians patrol).

Answers (the lab, 2026-11-09): all worlds carry the same map 820 rows; 6286501-03 carry dataint 327682 (`ac4w`) on every world; the Storm Guardian 2593792 stands (check 6). Oddity, not ours: `gameobject_template` 2020320 (Windhorn Relic, 28 spawns) has `script_name` = the literal '0'; noted here only, no change.

## 7. Notes for the first runs, lab questions

1. SP1: is "I have returned..." heard after `seen 61410`? If yes, SP1 becomes M in wh-narlgom.
2. D3 / SH9: is there deep water within reach of Shalk's room (z 285)? a49 says none (`a49c:32-33`). If none, SH9 stays E.
3. D5 / NG9: does the rows' OOC rule start 51187 on the walk home, and does the cast hold while he moves?
4. D4: after Narlgom's pull, `.npc aiinfo` on Rotag (rows): Combat-Movement / melee back on? Only a note: no player reaches it.
5. NG7: the time from `start 42004` to `seen 61410` (castingTimeIndex 6, `spl:24096`); widen the window if over 10 s.
6. SG4: the residues' distance on rows today (contact distance of a 1.7-scaled guardian); and whether the judge can compare
   `.gps` numbers, or the clause reads the lines and the review computes.
7. One's Rain of Fire damage with `.god on` and the 811-mana cost: Narlgom's 5901 mana lasts the fight.
8. W2 on Rotag: Combat-Movement differs by construction (1.1); no clause reads it.

## 8. Coverage check (Opus, 2026-11-09)

Independent inventory of the module (4 names, about 410 lines) and the dungeon's base AI against `rows`, `sg` and `w0608` on
fork/1181dev 311ed7276.

### 8.1 Every row to its card

Read by a card: W1, W2; NG1-NG10; RO2; SP2; SH1-SH8; BG1; SG1-SG5; BA1, BA3-BA9 (RO1 by eyes in wh-narlgom).

No card: E: SH9, BA2 (RO1 eyes only); U: RO3, SP1, SH10; M: BA10.

### 8.2 Module defects (the WH2 list) and rows defects

WH2, a fix on a branch off fork/1181dev 311ed7276. What the cards cannot see is said per item.

1. **Low.** `wc:96`: the Storm Guardian's random attacker never exists: the threat list is gone before `JustDied`
   (`Unit.cpp:1418`, `:1429`). The killer is always taken. Fix: take the killer, or name the intent. No card can see it.
2. **Low.** `wc:54-77`: the Flame poll covers players only, and stops with Shalk's death; a Flame that outlives him
   (durationIndex 3) stays in water. Not read (SH9 is E).
3. **Trivial.** `wc:51`: the summoned flag is set even when `SummonCreature` fails; no second try.
4. **Trivial.** `nar:48-92`: Narlgom never calls `ScriptedAI::UpdateAI`; a spell list given to him would not run (his list is 0,
   `w0608:2922`).
5. **Trivial.** `h:22-30`, `h:33`, `h:35-37`: ten texts the C++ never says (Pathun, Vortalus, Walgan, the spirit, Stormhoof
   speak by base EventAI).
6. **Doc.** `readme:15` and `conf:10`: "the Storm Guardian has no rows yet (its residues wait on AC4)": stale since
   `windhorn_storm_guardian_as_rows.sql`. `readme:14` names `module unload`, which the d6 core lacks (a49i3 `:1`).
7. **Doc (trt).** `scripts/tier1_rows.py:30-31` says the same stale thing.

Rows defects (a rows fix, `scripts/tier1_rows.py:675-705` and `:566-672`):

- **R1** (low, D1): the residues at OFFSET_SOURCE 4 with the C++ offsets; the `sg` header (`sg:11`) and `rows:21` say "AC4 makes
  it exact", which the polar form is not.
- **R2** (low, D4): re-apply no chase / no melee after a combat stop (as fh-rows did for FH D2), or keep Rotag's AI out of combat.
- **R3** (low, D5): start the idle channel from REACHED_HOME (event 21) and the spawn, not from a bare OOC timer during the walk.
- Rows doc: `rows:23-25` names `.reload` steps; `rows:7` names `module unload` (as WH2 item 6).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | the lines `mn 1 mx 1`; the summons `seen` with exact counts (1 Bloodguard, 3 residues, 1 spirit); NG1 reads Narlgom's cast, not Rotag's template aura (a49's K1 could not fall); SG4 reads red on rows today |
| 2. GM-set vs played | played: the pulls, the swings, the walk away for the evade; GM-set: unbind, `.damage` pushes, `.respawn`, `.gps` reads |
| 3. places a player cannot reach | none known: no door in the module; the way in by the Thousand Needles exit |
| 4. which world | W1, W2 in every Setup; the header names the C++ and the rows run |
| 5. shortcut kills | the deaths are gated kills after the read windows; NG8, SH6, SG2 read the death itself |
| 6. anchored windows | `a`, `h1`, `e`, `hm`, `d`, `a2`, `h2`, each set by the act and inside its step |
| 7. scaled | none (the 300 s despawn fits a card) |
| 8. what the card does not see | the E and U rows (section 3); WH2 items 1-5 |
| 9. console errors | FERR from Setup; a world without the package logs the base TALK DB errors at load only (D10) |
| 10. staleness | `depends` = `modules/mod-windhorn-canyon/`, `rows:Windhorn Canyon`, `trt:crates/trt/` |
| 11. Setup does only its subject | each Setup: one teleport, unbind, `.god on`; wh-lords and wh-trash say their chain |

## DECISIONS candidates

1. D3, the Flame in water: accept swim depth on both worlds (the spell flag already acts on a C++ world with the package), or
   drop the flag and keep the C++ poll only.
2. BA10: one zone-level card for the 16 base trash spell lists, or leave them to the EPIC10 zones sweep.

## Counts

43 mechanic rows: M 37, E 3, U 3. 36 of the 37 M are read by a card (W1, W2 as premises in every card); BA10 has none.

D: 12:

| Class | Count | D |
|---|---|---|
| open | 4 | D1 (R1), D3, D4 (R2), D5 (R3) |
| module wrong | 0 | none |
| accepted | 5 | D6, D7, D8, D9, D12 |
| equal on both | 3 | D2, D10, D11 |

WH2: 7 items: high 0, medium 0, low 2 (items 1, 2), trivial 3 (items 3-5), doc 2 (items 6, 7). Rows defects: R1-R3 (low) and one
doc item.

Old cards: 2 (a49c, a49i3), both retired, their five steps carried.

New cards: 6:

| Folder | Cards |
|---|---|
| `Narlgom` | wh-narlgom, wh-narlgom-evade |
| `Shalk` | wh-shalk |
| `_dungeon` | wh-storm-guardian, wh-lords, wh-trash |
