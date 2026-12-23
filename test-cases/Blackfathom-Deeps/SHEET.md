# Blackfathom Deeps: audit sheet

Sonnet 5.5, 2026-11-01 (revised for one card per mechanic). Same shape as `test-cases/Deadmines/SHEET.md`. Read-only research: no run, no DB read (the lab DB is not
reachable from here, every fact only it can answer is an open SELECT in section 6). The cards are generated from
`bfd_cards.py` next to this file; this sheet is the spec its quotes cite (`V1..`, `S1..`, `A1..`, `KE1..`, `GR1..`, `SA1..`,
`GE1..`, `LJ1..`, `SE1..`, `AK1..`, `D1..`).

Sources, cited as below:
- **C++** = `modules/mod-blackfathom-deeps/src/` in core `fork/tc/cards-new-way` (f8ffc8030): `velt` =
  `boss_velthelaxx_the_defiler.cpp` (212 lines), `inst` = `instance_blackfathom_deeps.cpp` (457), `h` = `blackfathom_deeps.h` (54),
  the loader `mod_blackfathom_deeps_loader.cpp` (logs one line at server start, "[mod-blackfathom-deeps] Blackfathom Deeps's
  scripts registered from the module"; there is no per-creature AI line as in Deadmines, so the module is proven by
  `.npc aiinfo`, the class name carries the namespace `mod_blackfathom_deeps`).
- **rows** = `sql/d6/blackfathom_deeps_as_rows.sql` (159 lines) and `..._restore.sql` (28 lines) on `fork/trt/d6-dynamic-windows`,
  cited `rows:<line>`; generator trt `scripts/tier2/blackfathom_deeps.py`; design `docs/a15-blackfathom-deeps-core-copy-out.md`.
  The as_rows keeps the C++'s script names: loaded, the C++ runs as before (a script found by name comes first); unloaded
  (`module unload mod-blackfathom-deeps`), the names find nothing and the creatures run these rows (their `ai_name`). Map 48 then
  runs the generic instance data (slots 10, 11, 12 are the C++'s three types, 13 and 14 two transient counts).
- **Same on both sides** (not touched by the as_rows): core `sql/base/tw_world_*.sql` (creature_template, creature_spells,
  creature_ai_events, gameobject), the lab worlds may be ahead of the base dump (open SELECTs 4-6).
- **Old cards** = `Blackfathom-Deeps/_events/{a09,a09-d6,a09c,a09i3,a09k1cpp,ac3a,ac3b}`, read; deleted by the coverage check
  (section 8), with `bfd-serrakis`.

World convention (2026-11-01): ONE card per mechanic, run twice by the lab, the same file: on a C++
world (mod-blackfathom-deeps loaded; i1, i2) and on a rows world (the module not loaded, `blackfathom_deeps_as_rows.sql` applied;
i3, w1). The world picks the mode; the card neither cleans nor switches it. No `bfd-<x>c` cards, no clean/restore SQL, no `.reload`,
no `[env] d6` pin, no per-world premise. The C++ is the reference: both runs expect the C++ behaviour, a red rows run beside a green
C++ run is a rows defect (D1..D6). Where a premise names the mode (Velthelaxx's AI class) it is an expect with `any = [...]` that
accepts either world's line. A boss without a script and without rows is a plain single card, as before.

## 1. Inventory

Entrance: areatrigger 257 -> map 48 (-150.234, 106.594, -39.779). Exit: areatrigger 259 -> map 1 (4246.68, 743.40, -24.86); the
cards stand outside at `.go xyz 4246.7 743.4 -24.9 1` and `.instance unbind 48`. The only door between the entrance and a boss is the
**Portal of Aku'mai** (21117, guid 32682, state 1 shut, flags 34) in front of Aku'mai. Every other boss is reachable on foot, so
a card lands on its boss with one `.go creature <guid>` (a marked setup move that crosses no shut door).

| Unit | Entry | Spawn guid | Position | Level / HP (base dump) | AI |
|---|---|---|---|---|---|
| Ghamoo-ra | 4887 | 25732 | -442.4 211.8 -52.6 | 25 / 4194 | none; spell list 48870 |
| Lady Sarevess | 4831 | 26129 | -305.6 409.5 -57.1 | 25 / 4880 | EventAI; list 48310 |
| Gelihast | 6243 | 18743 | -413.6 39.8 -48.4 | 26 / 4500 | EventAI 624301 |
| Lorgus Jett | 12902 | 26329 / 27414 / 26173 | -455.9 -40.0 -32.5 / -474.2 -87.0 -39.9 / -622.4 -10.4 -22.8 | 26 / 1953 | EventAI 1290201; list 129020 |
| Old Serra'kis | 4830 | 27402 | -746.7 -169.4 -50.6 | 26 / 3750 | none |
| Twilight Lord Kelris | 4832 | 27424 | -818.8 -155.6 -25.8 | 27 / 5520 | EventAI 483201-483206; list 48320 |
| Aku'mai | 4829 | 27433 | -848.4 -453.9 -33.9 | 28 / 8530 | EventAI 482901, 482902; list 48290 |
| Velthelaxx the Defiler | 62530 | 2589823 | -627.467 -197.407 -25.029 o 1.509 | 26 / 9163 | C++ class (`script_name`), rows EventAI |
| Woji the Toad | 62531 | 2589822 | -626.54 -182.465 -23.864 | | none |
| Baron Aquanis | 12876 | none (summoned) | -782.21 -63.26 -42.43 o 2.36 | 28 / 2196 | none; rows EventAI (death only) |
| Kelris's waves | 4825 / 4978 / 4815 / 4977 | summoned | x -768 or -867, y -153..-177 (50 yd from the fires) | | none |
| Morridune | 6729 | summoned by Aku'mai's death for 120 s | -859.4 -454.3 -33.9 | | EventAI 672901 (say 2848 1 s after the summon); gossip 321 |

Regular Aku'mai Snapjaw (4825) and Murkshallow spawns also stand in the dungeon (e.g. 4825 at -795.8 -214.8, 59 yd from the
fires): a wave is therefore counted by `seen <entry> hp` in a window right after the click (they are in view from the entry on),
and a wave's deaths are counted with `min` only (an AoE of 60 yd can reach a stray one).

| Object | Entry | Guid | Position | Notes |
|---|---|---|---|---|
| Fire of Aku'mai x4 | 21118 / 21119 / 21120 / 21121 | 32930 / 32932 / 32933 / 32931 | -813.47 -158.54 / -813.58 -170.46 / -823.96 -170.41 / -823.88 -158.54 | type 1 button, script `go_fire_of_akumai`, state 1, flags 0 (usable from the start: while Kelris lives the C++ OnUse returns false and the core button branch lights the fire, S1); rows:`gameobject_spawn_state` for the restart case (D4) |
| Portal of Aku'mai | 21117 | 32682 | -818.361 -200.647 -25.79 | door, state 1, flags 34; opens when Kelris and the shrine are done |
| Fathom Stone | 177964 | 32686 | -782.021 -63.588 -45.094 | type 3 chest, lock 93, loot 15100, script `go_fathom_stone`, respawn 10 s (open SELECT 1) |
| Altar of the Deeps | 103016 | 32935 | -839.6 -477.9 -33.7 | flags 16 NO_INTERACT until Aku'mai dies (rule 482901); lock 93, linked trap 94039 (the Blessing, as the shrine; trap spawn 14107) |
| Shrine of Gelihast | 103015 | 32610 | -413.3 43.65 -47.97 | type 1 button, no lock, linked trap 94039 (type 6, spell 8733 Blessing of Blackfathom; trap spawn 32611 on the same spot); no script on either side (BL1) |
| Campfire | 2061 | | | a type 6 trap, spell 7897; base world, same on both sides |

Instance data (`.debug instancedata <slot>` answers "Instance data <slot> = N" in chat): 10 Kelris (3 done), 11 the shrine (1 first
fire lit, 3 done), 12 Aquanis (1 summoned, 3 done), 13 fires lit and 14 wave mobs dead (**transient, rows only**: the C++ answers 0, D5;
the bfd-rows package drops slot 14 and keeps 13 transient).
`h:` TYPE_KELRIS 10, TYPE_SHRINE 11, TYPE_AQUANIS 12.

### 1.1 Velthelaxx the Defiler (62530) and Woji the Toad (62531), "V"

C++ spells: Mind Flay 18807, Howl of Terror 5484, Enrage 8269 (`velt:12-14`); texts 6253001 aggro, 6253002 half health, 6253003 death
(SAY, broadcast text; sound 60631 / 60633). Rows: events 6253001-6253007 (`rows:44-50`), scripts `rows:60-68`.

| # | Mechanic | C++ (file:line) | Rows | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|---|
| V1 | idle: Velthelaxx holds an arcane beam on Woji the Toad (aura 51187 on Woji) | `velt:130-189` UpdateIdleChannel, StartIdleChannel `:164-174` (UNIT_CHANNEL_SPELL + AddAura on Woji if missing) | 6253001 (`rows:44,60`): OOC, 1 s then every 5 s, flag 32 (cast only if Woji has no aura) | check every 5 s (1 s when it failed); target Woji (guid 2589822) | wire `aura+ 62531 51187` (or `auras: 51187` in Woji's first look) within 30 s of landing | M | = |
| V2 | the beam is no real cast of Velthelaxx | the C++ writes the channel field and the aura, never casts | the rows cast 51187 (command 15) | | wire: forbid `start 51187 by 62530` | M | **D1** |
| V3 | aggro line "The power of Elune shall be mine!" | `velt:59-64` | 6253002 (`rows:45,62-63`) | at aggro | chat, anchored on `attack start by 62530 on player`, 3 s | M | = |
| V4 | the channel ends at aggro (aura leaves Woji) | StopIdleChannel `velt:176-189` | 6253002 command 14 (`rows:62`) | at aggro | wire `aura- 62531 51187` within 4 s of the attack start | M | = |
| V5 | Mind Flay, first cast | `velt:105-111`, timer reset to 1 s | 6253006 (`rows:49,67`): IC timer 1000/1000/16000/19000, flags 9 | ~1 s after the pull, at the victim | wire `start 18807 by 62530` within 5 s | M | = |
| V6 | Mind Flay repeats | `velt:111` `urand(16000, 19000)` after a successful cast | 6253006 repeat 16000-19000 | 16-19 s after the first | wire second `start 18807` 14..23 s after the first | M | = |
| V7 | half-health line "Behold the power of Velthelaxx!", once | `velt:83-89`, `<= 50.0` | 6253003 (`rows:46`), param 49 (integer %) | at <= 50 % | chat: none before p56, exactly one after | M | = (HP 9163: no exact-50 case) |
| V8 | Howl of Terror at the victim, retried until it takes | `velt:83-95` | 6253004 flags 8 (`rows:47,65`) | at <= 50 % | wire `start 5484 by 62530`: none above 56 %, one after | M | = |
| V9 | Enrage on himself, retried until it takes | `velt:98-104`, `<= 20.0` | 6253005 param 19 flags 8 (`rows:48,66`) | at <= 20 % | wire `start 8269 by 62530`: none above 26 %, one after | M | = |
| V10 | death line "I serve in death..." | `velt:66-70` | 6253007 (`rows:50,68`) | at death | chat within 10 s of the kill | M | = |
| V11 | the beam as the player sees it | | | | shot `idle`, eyes: a beam Velthelaxx -> Woji | E | = |
| V12 | the idle channel returns after a reset (evade, respawn) | `JustReachedHome` / Reset `velt:36-57`: idle timer 1 s | the 5 s OOC tick | | needs an evade, not carded | U (an evade needs a leash walk: no player does it in a card) | **D2** |
| V13 | Velthelaxx's AI class | `script_name` boss_velthelaxx_the_defiler, `ai_name` '' | `ai_name` EventAI (`rows:16`) | | `.npc aiinfo` at the landing: C++ expects `mod_blackfathom_deeps`, forbids CreatureEventAI; one premise accepts either line (`mod_blackfathom_deeps` or `CreatureEventAI`) and so names the mode the run played | M (premise) | = |

### 1.2 The shrine of Kelris (Kelris 4832, the four fires, the waves, the Portal), "S"

C++: `inst:142-170` OnObjectCreate, `:172-214` SetData, `:298-339` DoSpawnMobs, `:342-357` IsWaveEventFinished, `:359-388` Update,
`:396-416` `go_fire_of_akumai::OnUse`. Rows: Kelris events 483207-483210 (`rows:39-42`) and script 483207 (`rows:56-58`), fire scripts
32930-32933 (`rows:99-125`), waves 483210-483213 and 483220 (`rows:74-93`), conditions 48002-48009 (`rows:22-33`),
`gameobject_spawn_state` (`rows:130-143`), slots (`rows:145-155`).

| # | Mechanic | C++ (file:line) | Rows | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|---|
| S1 | a fire clicked while Kelris lives: no wave, no count, the fire is lit for good | `inst:408-409` OnUse returns false, the core button branch lights the fire (GameObject.cpp UseDoorOrButton, autoclose 0) | the fire script is gated on condition 8506 (Kelris done); the core branch lights it too | | wire: forbid `seen 4825 hp` 8 s; chat slots 13 = 0, 11 = 0; `.gobject info` "GO State: 0" (a09k1cpp, a09) | M | = |
| S2 | Kelris's death sets slot 10 = 3 | `inst:172-180` TYPE_KELRIS DONE | event 483204 (same on both worlds) | | wire `hp- 4832 0/`, chat "Instance data 10 = 3" | M | = |
| S3 | fire 1 -> wave of 4 Aku'mai Snapjaw, 3 s after the click, summoned by Kelris | `inst:298-339`, snapjaw at positions 0, 1, 5, 4 | scripts 483210 (`rows:76-79`), same coordinates | delay 3 s | wire `seen 4825 hp` min 4 max 4 within 12 s | M | = |
| S4 | fire 2 -> 2 Aku'mai Servant | positions 1, 4 | 483211 (`rows:80-81`) | | `seen 4978 hp` x2 | M | = |
| S5 | fire 3 -> 4 Murkshallow Snapclaw | positions 0, 2, 3, 4 | 483212 (`rows:82-85`) | | `seen 4815 hp` x4 | M | = |
| S6 | fire 4 -> 8 Murkshallow Softshell | 2x0, 1, 2, 3, 4, 2x5 (y offset -2.5 + k*2.5) | 483213 (`rows:86-93`) | | `seen 4977 hp` x8 | M | = |
| S7 | each wave goes for One at once | `inst:331-332` SetInCombatWithZone | 483220 command 49 (`rows:75`) | | wire `attack start by <entry> on player` within 12 s of the click, before the AoE (the combat log's name passed on the AoE's own hits) | M | = |
| S8 | a lit fire cannot be used again; In Use flag | NO_INTERACT + `inst:411-413` | `gameobject_scripts` command 4 (`rows:101,108,...`) | | chat "No Interact" (the C++ OnUse returns true: no core branch sets In Use); wire: forbid `seen 4978 hp` 6 s after a second `use` of fire 1, in reach, before fire 2 | M | = |
| S9 | the first lit fire starts the shrine (slot 11 = 1) | `inst:185-195` TYPE_SHRINE IN_PROGRESS (spawn timer 3000, check 5000) | script `rows:100` slot 11 = 1 | | chat "Instance data 11 = 1" | M | = |
| S10 | the 18th wave-mob death finishes the shrine (slot 11 = 3) | `inst:342-357` all 4 lit and all list mobs dead, polled each second | event 483207 on every SUMMONED_DIED (`rows:39-42`), slot 14 += 1, at 18 (cond 48005) slot 11 = 3 (`rows:56-57`) | C++ <= 1 s after the last death, rows on it | wire `hp- <entry> 0/` per wave; chat "Instance data 11 = 3" | M | **D6** (a timing note) |
| S11 | the Portal of Aku'mai opens only then | `inst:172-214` DoUseDoorOrButton(main door) | script 483207 command 11 (`rows:58`) | | wire `go~ 21117 state 1 -> 0 [guid]` within 30 s of the last kill, none before the 4th wave's kill; chat `.gobject info 32682` "GO State: 0" | M | = |
| S12 | counts of lit fires and dead wave mobs (slots 13, 14) | the C++ keeps none (answers 0) | slots 13, 14 transient, counted | | the count is not read; only S1 reads slot 13 = 0 after an early click (0 on both worlds there) | U (a read difference, NOT EXPRESSIBLE in the package) | **D5** |
| S13 | the wave mobs walk and go home to Kelris | `inst:329` SetWalk(true), home = Kelris's respawn point | no walk command; they go home to where they were summoned | | needs a leash/evade watch | U | **D3** |
| S14 | after a restart / instance load: the portal and the fires | `inst:164-168` OnObjectCreate opens the portal when both are done; Load `inst:259-290` keeps 10/11 DONE; the fires spawn unlit and usable, a click brings wave 1 again (OnUse needs Kelris DONE, the lit count starts at 0) | old: `gameobject_spawn_state` under condition 48002: lit and No Interact; bfd-rows: the spawn state deleted, slots 10-12 flags 17 | | one card, a load inside it (bfd-reload, release build: One walks out, waits out `Instance.UnloadDelay` (<= 20000 ms on the world) and walks back in; slot 12 = 1 as the load marker, read 0 after re-entry by the control step): slots 10/11 = 3 (premise), `.gobject info 32682` "GO State: 0", fire 32930 "GO State: 1" and no "No Interact", a click brings 4 x `seen 4825 hp` and slot 11 = 1 | M | **D4** |
| S15 | order: shrine done before Kelris | `inst:172-214` the unreachable branch (OnUse needs Kelris DONE first) | the same gate (8506) | | | U (unreachable) | = |
| S16 | each wave mob arrives with the summon visual 7741 on itself | `inst:330` CastSpell(7741) after the summon | 483220 command 15 (`rows:75`); bfd-rows 4800106 | at the summon | wire `spell 7741 by <entry>` min n per wave within 12 s of the click | M | = |
| S17 | a second shrine after a load shuts the open portal (DoUseDoorOrButton toggles) | `inst:192-193` with `ScriptedInstance.cpp:11-27` | bfd-rows 4800107 (RESET/CLOSE/OPEN under c14, README D4) | | needs a whole second shrine after a load | U (a second 18-mob shrine after a load; the package's README leaves it uncarded) | = (by the package) |

### 1.3 Baron Aquanis (12876) and the Fathom Stone (177964), "A"

C++: `GOUse_go_fathom_stone` `inst:423-436`, OnCreatureDeath `:291-295`. Rows: script 32686 (`rows:127-128`), event 1287601 (`rows:43,59`),
condition 48004 (slot 12 == 0, `rows:23`).

| # | Mechanic | C++ (file:line) | Rows | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|---|
| A1 | using the stone summons Baron Aquanis once, at -782.21 -63.26 -42.43 | `inst:424-435` if TYPE_AQUANIS NOT_STARTED: SummonCreature(12876, DEAD_DESPAWN) | script 32686 command 10 (`rows:127`) | | wire `seen 12876 hp` min 1 max 1 within 10 s | M | = |
| A2 | slot 12 = 1 at the summon | `inst:434` SetData IN_PROGRESS | `rows:128` | | chat "Instance data 12 = 1" | M | = |
| A3 | the summoned Baron fights the player | | | | wire `attack start by 12876 on player` within 12 s | M | = (assumed, flags_extra: open SELECT 4) |
| A4 | his AI | none (flags_extra 32) | `ai_name` EventAI (`rows:15`) | | `.npc aiinfo` answers (shot); the mode is not asserted | M (premise) | = (invisible; the rule only sets the value the C++ sets) |
| A5 | his death sets slot 12 = 3 | `inst:291-295` OnCreatureDeath | event 1287601 command 37 (`rows:43,59`) | | wire `hp- 12876 0/`; chat "Instance data 12 = 3" | M | = |
| A6 | the stone summons nobody once he is done | NOT_STARTED check | condition 48004 | | wire: forbid `seen 12876 hp` after a second use; chat slot 12 stays 3 | M | = |
| A7 | the stone's loot window / key (lock 93) | core chest branch, `GOUse` returns false | same | | the card `use`s the stone (CMSG_GAMEOBJ_USE) and closes the window with `CloseLoot()` | E (the lock's item is an open SELECT) | = |

### 1.4 Twilight Lord Kelris (4832), "KE" (same rows on both worlds; KE5's slot is the C++ instance's or the generic store's, so his card runs on both worlds)

| # | Mechanic | Source | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|
| KE1 | aggro yell 6171 "Who dares disturb my meditation?" plus Call for Help | base `creature_ai_events` 483201 | at aggro | chat within 3 s of the attack start | M | = |
| KE2 | the meditation aura 8734 leaves at aggro | 483206 | at aggro | wire `aura- 4832 8734` within 4 s | M | = |
| KE3 | Mind Blast 15587 | spell list 48320 | initial 2-5 s, repeat 7-9 s | wire `start 15587 by 4832` within 9 s | M | = |
| KE4 | Sleep 8399 on a random target (+ sound 5804) | 483203, target_type 5 = TARGET_T_HOSTILE_RANDOM_NOT_TOP (`src/game/ScriptMgr.cpp:4088-4090`, SelectAttackingTarget RANDOM, position 1) | initial 9-12 s, repeat 15-20 s | not carded: with a party of One there is no second target, the rule never casts (the old clause could only go red) | U (needs a second attacker) | = |
| KE5 | death sets slot 10 = 3 | 483204 | | chat "Instance data 10 = 3" | M | = |
| KE6 | "Dust to dust." on a killed player | 483205 (15 s cooldown) | needs a dead player; One is god | not carded | U | = |
| KE7 | Call for Help pulls the room | 483201 | | not read | U | = |

### 1.5 Ghamoo-ra (4887), "GR"; Lady Sarevess (4831), "SA"; Gelihast (6243), "GE"; Lorgus Jett (12902), "LJ"; Old Serra'kis (4830), "SE"

None of these has a line in the module or in the as_rows: **no AI difference**, one single card each.

| # | Mechanic | Source | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|
| GR1 | plain melee, no EventAI | template 4887 | | wire attack start | M | = |
| GR2 | Trample 5568 on himself | spell list 48870 | initial 5-8 s | wire `start 5568 by 4887` within 10 s | M | = |
| GR3 | Trample repeats | 48870 | 9-13 s | 8..16 s after the first | M | = |
| GR4 | says nothing | no script | | chat forbids "Ghamoo-ra says/yells:" | M | = |
| GR5 | dies | | | wire `hp- 4887 0/` | M | = |
| SA1 | she fights the party | EventAI + list 48310 | | wire attack start | M | = |
| SA2 | Forked Lightning 8435 | list 48310: 80 %, initial 0, repeat 1-3 s | | wire `start 8435 by 4831` within 12 s | M | = |
| SA3 | dies | | | `hp- 4831 0/` | M | = |
| SA4 | aggro yell 6169 "You should not be here! Slay them!" (female_text) | EventAI 483102 (100 %) | at aggro | chat within 3 s of the attack start | M | = |
| SA5 | "Paltry kill." 6170 on a killed player | 483101 | | needs a dead player; One is god | U | = |
| SA6 | Slow 246 | list 48310, castTarget 5 (random not top) | 7-9 s | a party of One has no second target | U (needs a second attacker) | = |
| SA7 | Frost Nova 865 on herself | list 48310, 50 % | 6-9 s, repeat 9-13 s | a 50 % roll per try: a 30 s hold still misses it one run in eight | U (chance; the same list on both worlds) | = |
| SA8 | Shoot 6660 | list 48310, the main ranged spell (CF_MAIN_RANGED_SPELL) | 0, repeat 2-4 s | in melee the shot fails and she fights in melee; One cannot keep range and be hit | U (needs a ranged distance) | = |
| GE1 | he fights the party | EventAI 624301 | | wire attack start | M | = |
| GE2 | Net 12024 on the range rule | 624301 RANGE 0-20 | first check at once | wire `start 12024 by 6243` within 6 s | M | = |
| GE3 | Net repeats | 624301 | 15.5-25.3 s | 14..27 s after the first | M | = |
| GE4 | -30 % threat after the Net | 624301 action 2 | | threat is not on the wire | U | = |
| BL1 | the Shrine of Gelihast (103015) gives the Blessing of Blackfathom 8733 | gameobject_template 103015 data3 = linked trap 94039 (spell 8733) | | at the click | wire `aura+ player 8733` within 5 s of the click | M | = |
| LJ1 | he fights the party (pool 12902, max 1: one of 26329 / 27414 / 26173 per instance, base `pool_creature`) | EventAI 1290201 | | wire attack start; the landing tries the three spawns until he is picked within 28 yd | M | = |
| LJ2 | his list spell 12167 | list 129020 | | wire `start 12167 by 12902` within 12 s | M | = |
| LJ3 | Lightning Shield 12550 on him out of combat | template aura 12550, renewed by 1290201 (OOC 1 s / 600 s) | from the spawn | chat: `.list auras` on him before the pull names `id: 12550 eff: 0 type: 43` (round 1 fix: the client's `UnitBuff` lists none on him; the 600 s renewal itself is not read) | M | = |
| SE1 | plain melee, no script, no spell list | template 4830 | | nothing his own to read: a swing and a death are every creature's | U (no mechanic; the rfk-blindhunter precedent) | = |

### 1.6 Aku'mai (4829), the Altar of the Deeps (103016) and Morridune (6729), "AK"

| # | Mechanic | Source | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|
| AK1 | the Altar is locked while Aku'mai lives | gameobject 32935 flags 16 | | chat `.gobject info 32935` "No Interact" before the pull | M | = |
| AK2 | Poison Cloud 3815 on himself | list 48290 | 5-9 s | wire `start 3815 by 4829` within 11 s | M | = |
| AK3 | Frenzied Rage 3490 + emote 1191 "goes into a frenzy" | EventAI 482902 | timer 15 / 20 s (the exact event type is open SELECT 6) | wire `start 3490` and chat 12..26 s after the attack start | M | = |
| AK4 | his death removes NO_INTERACT from the Altar | 482901 | | chat: no "No Interact" after the kill | M | = |
| AK5 | Morridune 6729 is summoned for 120 s | 482901 | | wire `seen 6729` within 12 s | M | = |
| AK6 | the way to him: the Portal of Aku'mai | S11 | | not this card's: a marked `.go creature 27433` past the shut portal; the portal is bfd-shrine's S11 | setup | = |
| AK7 | Morridune's line 2848 "Aku'mai is dead! At last, I can leave this wretched place." | EventAI 672901 (OOC 1 s, once) | 1 s after his summon | chat within 12 s of the kill | M | = |
| AK8 | his gossip offers the port to Darnassus to an Alliance player | gossip_menu_option 321/0, condition 3 (team 469) | | lua `GetGossipOptions()` after a player's click | M | = |
| AK9 | the option teleports the player to Darnassus | gossip script 12: command 15 cast 17608 | | wire `spell 17608 by 6729`; lua `GetRealZoneText()` = Darnassus | M | = |
| AK10 | the Altar of the Deeps, used once open, gives the same Blessing | gameobject 103016: lock 93, linked trap 94039 | | the same trap as BL1; the lock's key (open SELECT 1) decides whether a player can use it | U (the Blessing is BL1's; the altar's opening is AK4) | = |

### 1.6a Aquanis's spells, "A8"

| # | Mechanic | Source | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|
| A8 | Frostbolt 15043 at the victim, Frost Nova 14907 on himself | spell list 128760 (the C++ world: no AI name, the default AI runs the list; the old as_rows: EventAI, the bfd-rows package: ai_name '' again) | Frostbolt initial 0, repeat 2 s (main ranged); Nova 7-12 s, repeat 14-19 s | wire `start 15043 by 12876` within 6 s and `start 14907 by 12876` 5..15 s after the attack start | M | = (the AI swap on the old as_rows, SHEET 1.8, is what this reads) |

### 1.6b Trash and areatriggers, "T"

None of these is touched by the module or by the as_rows: the same base rows on both worlds.

| # | What | Source | Card reads | Class | Parity |
|---|---|---|---|---|---|
| T1 | custom trash Fallenroot Darkweaver 62528, Lingering Priestess 62529: spell lists | `sql/database_updates/world/20260622203054_world.sql` | | U (trash, the same on both worlds) | = |
| T2 | base trash EventAI: Murkshallow Snapclaw 481502, Softshell 497701 flee at 15 % | base `creature_ai_events` | | U (trash, the same on both worlds) | = |
| T3 | Woji the Toad 62531: `ai_name` EventAI with no events | base | V1 reads his aura | U (nothing runs) | = |
| T4 | areatriggers 283 and 762 on map 48 | base `areatrigger_template` | nothing bound to them (no teleport, script, quest or tavern) | U (nothing bound) | = |
| T5 | Campfire 2061, a trap of spell 7897 | base | | U (trash) | = |

## 1.7 Parity differences (each to the owner by name)

C++ is the reference; a D is a rows defect (or a C++ detail the rows cannot say) for the package `bfd-rows`, never worked around in a card.

| D | Where | C++ | Rows | Seen by |
|---|---|---|---|---|
| D1 | V1/V2, idle beam | sets UNIT_CHANNEL_SPELL and AddAura 51187 on Woji, **never casts** | casts 51187 for real (command 15, flag 32, every 5 s OOC) | the rows run: `start 51187 by 62530` on the wire (V2's forbid goes red there); to be confirmed by the first rows run |
| D2 | V12, idle after a reset | back 1 s after Reset / JustReachedHome | back at the next 5 s OOC tick | not carded (U) |
| D3 | S13, wave mobs | SetWalk(true) after the visual, home = Kelris's respawn point | no walk command (483220), home = where they were summoned | not carded (U) |
| D4 | S14, fires after a restart / instance load | the fires can be lit again and the waves come again | they spawn lit and No Interact once the shrine is done (`gameobject_spawn_state` under 48002, AC3); the bfd-rows package deletes it | bfd-reload (a load inside the card) |
| D5 | S12, slots 13 and 14 | the C++ keeps no count, `.debug instancedata 13/14` answers 0 | slot 13 counts lit fires, slot 14 dead wave mobs | a read difference, not a mechanic; bfd-fire-early reads slot 13 only where both answer 0 (an early click), the others read 10-12 |
| D6 | S10/S11, the end of the shrine | polls once a second (first check 5 s after a fire), needs 4 lit and the list dead | acts on the 18th SUMMONED_DIED (483207) | up to 1 s later in the C++; the portal's window is 30 s |

Equal by construction (checked against the rows, no D): the wave sizes and the exact spawn coordinates (4 + 2 + 4 + 8 = 18, `rows:76-93`
against `inst:aSpawnLocations`), Velthelaxx's thresholds (C++ `<= 50.0` / `<= 20.0`, rows integer `49` / `19`: the same for a
9163-hp boss unless a hit lands on exactly 50.0 %), the early click (S1), Kelris's death rule, the Fathom Stone's one-time summon.

## 1.8 Under the loaded module (what the as_rows state adds on a C++ world)

Read 2026-11-01 at core f8ffc8030 + trt/d6-dynamic-windows (as_rows 159 lines). The as_rows keeps every `script_name`, and the AI
selector asks the script registry first (`src/game/AI/CreatureAISelector.cpp:44-47`: a script found by name returns before `ai_name` is
read), so a loaded module wins wherever it has a class. A map's instance script is named in `map_template` (kept); the generic store
and its `instance_data_slot` rows exist only "when no instance script is loaded" (`src/game/AI/ScriptedInstance.h:89-95`). The C++
instance answers `GetData` for the types 10, 11, 12 only and 0 for everything else (`inst:221-232`), and its `SetData` has no case for
13 or 14 (`inst:172-214`).

| Rows the package writes (as_rows line) | Acts on a C++ world that carries it? | Why (code) |
|---|---|---|
| Velthelaxx `ai_name` EventAI + events 6253001-6253007 + their scripts (`rows:16,44-50,60-68`) | no | `script_name` stays, so `selectAI` returns the module's `boss_velthelaxx_the_defilerAI` (`velt:29`, a ScriptedAI) and no CreatureEventAI is made: the events never run |
| Aquanis `ai_name` EventAI + event 1287601 + script 1287601 (`rows:15,43,59`) | **yes, in place of the default AI**, with no second effect | the module has no class for 12876 (it registers three scripts and Velthelaxx, `inst:439-455`, `velt:207`; the restore leaves `script_name` empty), so EventAI really is made for him. Its one rule sets slot 12 = 3 on his death: the same value `inst:291-295` sets, the C++ `SetData` runs twice with 3 (an idempotent write, two saves). Whether EventAI fights differently from the default AI he had (spell list 128760) is not read: open SELECTs 4-6; the Aquanis card reads his fight and death on both worlds, so a difference shows |
| Kelris events 483207-483210 (SUMMONED_JUST_DIED of the four wave entries) + script 483207 (`rows:39-42,56-58`) | yes, they fire, but every effect is skipped | Kelris has no module class, he stays on EventAI; the C++ waves are summoned BY him (`inst:329`, `pKelris->SummonCreature`), so each dead wave mob fires the event (`CreatureEventAI.h:64`). Step 0 adds 1 to slot 14: `ScriptCommand_SetData` (`src/game/Maps/ScriptCommands.cpp:1701-1729`) reads `GetData(14)` = 0 and writes `SetData(14, 1)`, which the C++ ignores (no case, 1 is not DONE). Steps 1-2 are gated by condition 48005 (slot 14 >= 18, `rows:24`): `CONDITION_INSTANCE_DATA` reads `GetData(14)` = 0 (`src/game/Conditions.cpp:436-447`), so the shrine is never set done and the portal never opened by the rows; the C++ does both itself (`inst:342-357,359-388`) |
| Wave scripts: generic_scripts 483210-483213, 483220 (`rows:74-93`) | no | they are started only by the fire scripts' commands 39 (`rows:99-125`), see the next line |
| Fire scripts: gameobject_scripts 32930-32933 (`rows:99-125`) | no | Kelris done: the module's `go_fire_of_akumaiAI::OnUse` returns true (`inst:396-416`), `GameObject::Use` returns at once (`GameObject.cpp:1529`), the button branch and its `ScriptsStart` (`:1564-1578`) never run. Kelris alive (the early click, S1): OnUse returns false, the core lights the fire and starts the script; commands 0-2 are gated by 8506 (Kelris done), commands 3-6 by 14351 / 48007-48009, conditions on slot 13 that read the C++'s 0 (14351 is defined outside the as_rows, open SELECT 7: this holds if it reads slot 13 or 11 like its neighbours) |
| Fathom Stone gameobject_scripts 32686 (`rows:127-128`) | no second summon | the module's `GOUse_go_fathom_stone` summons Aquanis and sets slot 12 = 1 first and returns false (`inst:423-436`); `OnGameObjectUse` falls through (`ScriptMgr.cpp:3250-3262`) and the chest branch starts script 32686 (`GameObject.cpp:1614`). Its both steps are gated by condition 48004 (slot 12 == 0, `rows:23`) which now reads 1: skipped. One Aquanis |
| conditions 48003-48009 (`rows:20-33`) | only as the gates above | they are read by the rows listed above and by `gameobject_spawn_state`; no other reader |
| `gameobject_spawn_state` for the Portal 32682 (cond 48003) (`rows:130-143`) | yes, the same result | the portal spawns open when the shrine and Kelris are done: the C++ `OnObjectCreate` does the same (`inst:142-148`); two writers of one state |
| `gameobject_spawn_state` for the four fires (cond 48002, lit + No Interact) (`rows:130-143`) | **yes, in addition: D4** | the C++ lets the fires spawn unlit again after a restart or instance load; with the package they spawn lit and not usable once slot 11 = 3 is saved. Not reachable without a load (the same map never respawns the fires): bfd-reload unloads map 48 inside the card |
| `instance_data_slot` rows for map 48 (`rows:145-155`) | no | the generic store exists only without an instance script (`ScriptedInstance.h:89-95`); `.debug instancedata 13/14` therefore answers 0 on a C++ world (D5) |

Verdict: the package adds, on a C++ world, only the Aquanis AI swap and the fires' spawn state (D4); both stay invisible to the
three cards. A C++ world may carry the package. Unverified: condition 14351 and the Aquanis combat under EventAI (open SELECTs 4-7).

## 2. Existing cards (read)

| Old card | Covers | Replaced by |
|---|---|---|
| a09 (rows, module unloaded in the card) | Krok 1 early click; Krok 2 four fires, waves, slots 13/14, In Use; Krok 3 portal | bfd-fire-early (S1), bfd-shrine (S3-S11; slots 13/14 not read, D5); **deleted** |
| a09-d6 | the same on the d6 core | the same; **deleted** |
| a09c | the C++ run (slots 13, 14 read 0) | bfd-shrine on a C++ world; **deleted** |
| a09i3 | rows steps without module lines | bfd-shrine; **deleted** |
| a09k1cpp | the C++ early click lights the fire | bfd-fire-early; **deleted** |
| ac3a, ac3b | fires lit and No Interact after a restart (AC3), `[setup] keep_binds` | bfd-reload (the C++ state: unlit, usable, a wave); **deleted** |

No old card covered Velthelaxx or Aquanis. The old cards' lint findings (7 without `[preconditions]`/`trash`, 2 `gm-target`) went
with them.

## 3. Gap classes (every E and U line)

- **E** (eyes): V11 (the beam), A7 (the stone's loot window).
- **U** (unobservable), each with its reason in its row: V12 / D2 (needs an evade; a card cannot leash a boss), S12 / D5 (a read
  difference), S13 / D3 (a mob's walk and home point are not on the wire, and need an evade), S15 (unreachable), S17 (a second shrine
  after a load), KE4 and SA6 (a random-not-top target: a party of One has none), KE6 / SA5 (a dead player; One is god), KE7 (a call
  for help), GE4 (threat), SA7 (a 50 % roll), SA8 (a ranged distance), SE1 (no mechanic), AK10 (BL1's trap), T1-T5 (trash and
  areatriggers, the same on both worlds).

## 4. Party spec

One (`party = ["One"]`, `group = false`), `.god on` in the setup (the fights are read, not survived). GM mode only in the setup and
for reads (`.gm on`, `.debug instancedata`, `.gobject info`, `.npc aiinfo`, `.go creature|object`, `.damage`, `.aoedamage`), each
marked `# FALLBACK`. Pull: Kelris, Velthelaxx and the other bosses take One at `.gm off` (One lands 2 yd from them), so a
single card reads the aggro from the step's start. The world names its mode (`.npc aiinfo`, Velthelaxx's Setup premise).

## 5. Card plan (as built after the coverage check and the review: the whole of Blackfathom Deeps, 13 cards)

| Card | Group | World | Steps | Measures | Est |
|---|---|---|---|---|---|
| bfd-velthelaxx | Velthelaxx | both | Idle (landing, aiinfo, beam read), Fight (pull, 22 s hold, under 50 %, under 20 %, kill) | V1-V11, V13 | 130 s |
| bfd-fire-early | _events | both | Early click (Kelris alive) | S1 | 60 s |
| bfd-shrine | _events | both | Kelris dead (a marked GM kill, premises); Four fires and their waves; Portal | S3-S11, S16 | 300 s |
| bfd-reload | _events | both (needs `Instance.UnloadDelay <= 20000`) | Setup; Saved, then left (GM kill, GM state 11 = 3, marker 12 = 1, port to the entrance, walk out through areatrigger 259, 30 s outside); After the load (walk in through areatrigger 257, slots premise, portal open, fire unlit and usable); A fire after the load (wave 1, slot 11 = 1); The load (control: back inside, marker 0) | S14 / D4 | 185 s |
| bfd-aquanis | Aquanis | both | Summon (stone, slot 12 = 1, Frostbolt, Frost Nova); AI read and death (slot 12 = 3); Used again | A1-A8 | 135 s |
| bfd-kelris | Kelris | both | Fight | KE1-KE3, KE5 | 80 s |
| bfd-ghamoora | GhamooRa | any | Fight | GR1-GR5 | 80 s |
| bfd-sarevess | Sarevess | any | Fight | SA1-SA4 | 70 s |
| bfd-gelihast | Gelihast | any | Fight | GE1-GE3 | 100 s |
| bfd-blessing | Gelihast | any | Blessing (a marked GM kill of Gelihast, the shrine clicked) | BL1 | 60 s |
| bfd-lorgus | LorgusJett | any | Fight (the landing finds the pooled spawn; his buffs read before the pull) | LJ1-LJ3 | 90 s |
| bfd-akumai | Akumai | any | Setup ports past the shut portal, then Fight | AK1-AK5 | 110 s |
| bfd-morridune | Akumai | any | Setup ports past the portal; Morridune (a marked GM kill of Aku'mai, his line, the gossip, the port) | AK7-AK9 | 70 s |

Velthelaxx, the shrine cards, Aquanis and Kelris (his slot) are the cards where the module and the rows differ (D1-D6); the lab runs
each on a C++ world and on a rows world. bfd-reload runs on the release build but needs the world's
`Instance.UnloadDelay <= 20000` (a lab conf value, section 9.1, round 2). The other six are plain cards, like dm-greenskin: no script, no row, the same on either world.

## 6. Open SELECTs (the lab, read-only)

1. Fathom Stone lock: `SELECT entry, type, data0, data1, data2, data3, script_name FROM gameobject_template WHERE entry = 177964;`
   (data0 is the lock id; the key item of Lock.dbc 93 is a DBC fact, the lab reads it from the DBC). Decides whether a click works or
   only the card's `use` does (A7).
2. Lorgus Jett's spawns and pool: `SELECT guid, id, position_x, position_y, position_z FROM creature WHERE map = 48 AND id = 12902;`
   `SELECT * FROM pool_creature WHERE guid IN (26329, 27414, 26173);` and the pool's template row.
3. Sarevess's texts: `SELECT entry, male_text, female_text FROM broadcast_text WHERE entry IN (6169, 6170, 6171, 6172, 6253001, 6253002, 6253003);`
   (6169/6170 carry only `female_text` in the base dump, "You should not be here! Slay them!" / "Paltry kill."; SA4 quotes 6169).
4. The lab templates of every carded unit (the base dump may lag):
   `SELECT entry, name, minlevel, maxlevel, minhealth, maxhealth, faction, ai_name, script_name, flags_extra, spell_list_id FROM creature_template WHERE entry IN (4887, 4831, 6243, 12902, 12876, 4830, 4832, 4829, 62530, 62531, 4825, 4978, 4815, 4977, 6729);`
   (A3's "he fights the player" and the under-the-module read of Baron Aquanis depend on `ai_name`, `script_name` and `flags_extra` of 12876.)
5. The spell lists: `SELECT * FROM creature_spells WHERE id IN (48870, 48310, 129020, 48320, 48290, 128760);` (the timers of GR2/GR3,
   SA2, LJ2, KE3, AK2 and the unread Sarevess / Aquanis entries).
6. The EventAI rows and their scripts: `SELECT * FROM creature_ai_events WHERE creature_id IN (4832, 4831, 6243, 12902, 4829, 62530, 12876) ORDER BY creature_id, id;`
   and `SELECT * FROM creature_ai_scripts WHERE id IN (SELECT action1_script FROM creature_ai_events WHERE creature_id IN (4832, 4831, 6243, 12902, 4829, 62530, 12876));`
   (the exact event types and params of KE2-KE4, GE2-GE3, AK3).
7. The conditions and slots the as_rows uses: `SELECT * FROM conditions WHERE condition_entry IN (8506, 14351, 48002, 48003, 48004, 48005, 48007, 48008, 48009);`
   and `SELECT * FROM instance_data_slot WHERE map = 48;` (14351, the first-fire gate, is defined outside the as_rows).
8. The lab spawns: `SELECT guid, id, position_x, position_y, position_z FROM creature WHERE map = 48 AND id IN (62530, 62531, 4832, 4829, 4830, 4831, 4887, 6243);`
   (the cards use the base dump's guids 2589823, 27424, 27433, 27402, 26129, 25732, 18743).
9. The lab objects: `SELECT guid, id, position_x, position_y, position_z, state FROM gameobject WHERE map = 48 AND id IN (21117, 21118, 21119, 21120, 21121, 177964, 103015, 103016);`
   and `SELECT entry, type, flags, data0, data1 FROM gameobject_template WHERE entry IN (21117, 21118, 21119, 21120, 21121, 103016);`
10. Auras and addon rows: `SELECT * FROM creature_template_addon WHERE entry IN (62530, 62531, 12902, 4832, 4829);` (does Woji carry
    another aura, so that V1's `auras: 51187` alternative would not match; Lorgus's and Kelris's start auras).

## 7. Notes for the first runs (guesses, said)

- Positions are the base dump's spawn rows; no navmesh was read. Velthelaxx's room is reached by one `.go creature 2589823` (no door
  on the way); Lorgus Jett is pool 12902 (one of three spawns; a09-20261007-095514 saw him at 26173): the landing tries all three.
- `.npc aiinfo` prints `typeid(*AI()).name()` (Commands.cpp:10723): the class sits in `namespace mod_blackfathom_deeps`, so the name
  carries it on MSVC and in GCC's mangled form (`21mod_blackfathom_deeps`); EventAI prints `CreatureEventAI` likewise.
- The aura wire forms (`wire.rs`): `aura+ 62531 51187 x1 [guid]` on arrival; in Woji's first look `auras: 51187 ...` (first) or
  `... 51187 [0xf13000f44327847e]` (last); an aura between two others in the first look is not matched (open SELECT 10).
- The whole instance is on the wire at the entry (a09-20261007-095514: Kelris, Woji, Lorgus, the portal at one timestamp); every
  `.go` sends it again, so a `seen` window never spans a port.
- The Fathom Stone: CMSG_GAMEOBJ_USE checks no chest lock (GameObject.cpp:2335-2386 PlayerCanUse locks doors only), so `use` works;
  a client click would cast Opening against lock 93.
- The Fathom Stone is `use`d, not clicked (a lock the client refuses would drop a click and abort the run, as the old a09 card
  noted); the card closes the loot window with `CloseLoot()`.
- `INDEX.md`: the BFD lines are edited by hand (`trt cases list --index` also rewrites unrelated lines).

## 8. Coverage check (Opus, 2026-11-01)

STANDING-ORDERS.md:277-278 applied to the whole instance (core worktree tc/bfd-cards at 12e4e9de1; C++
`modules/mod-blackfathom-deeps/src/`; rows `fork/trt/d6-dynamic-windows:sql/d6/blackfathom_deeps_as_rows.sql`; the bfd-rows
package README D1-D6 read, not edited; the base dump and `sql/database_updates` for the trash). One mechanic per card; a card's setup
reaches its state by the shortest marked means (a port, a GM kill, a GM slot) and does not prove another card's door, lever or boss.

### 8.1 Every row to its card

| Row | Class | Card | Row | Class | Card |
|---|---|---|---|---|---|
| V1-V11, V13 | M / E | bfd-velthelaxx | KE1-KE3, KE5 | M | bfd-kelris |
| V12 / D2 | U | none (an evade) | KE4 | U | none (random-not-top, a party of One) |
| S1 | M | bfd-fire-early | KE6, KE7 | U | none (a dead player; a call for help) |
| S2 | M | bfd-kelris (KE5); bfd-shrine and bfd-reload only as a premise | GR1-GR5 | M | bfd-ghamoora |
| S3-S11 | M | bfd-shrine | SA1-SA4 | M | bfd-sarevess |
| S12 / D5 | U | none (slot 13 = 0 read in bfd-fire-early only) | SA5-SA8 | U | none (a dead player; random-not-top; 50 %; ranged) |
| S13 / D3 | U | none (walk and home not on the wire) | GE1-GE3 | M | bfd-gelihast |
| S14 / D4 | M | bfd-reload | GE4 | U | none (threat) |
| S15 | U | none (unreachable) | BL1 | M | bfd-blessing |
| S16 | M | bfd-shrine | LJ1-LJ3 | M | bfd-lorgus |
| S17 | U | none (a second shrine after a load) | SE1 | U | none (no mechanic) |
| A1-A3, A5, A6 | M | bfd-aquanis | AK1-AK5 | M | bfd-akumai |
| A4 | M (premise) | bfd-aquanis | AK6 | setup | bfd-akumai, bfd-morridune (a marked port) |
| A7 | E | bfd-aquanis (`use` + `CloseLoot`) | AK7-AK9 | M | bfd-morridune |
| A8 | M | bfd-aquanis | AK10 | U | none (BL1's trap) |
| D1 (V2), D6 (S10/S11) | M | bfd-velthelaxx, bfd-shrine | T1-T5 | U | none (trash and areatriggers, the same on both worlds) |

### 8.2 Verdict per card

| Card | Verdict | Why |
|---|---|---|
| a09, a09-d6, a09c, a09i3, a09k1cpp | **removed** | hand cards with a module unload, a C++ twin and d6 pins: the world convention runs one card on both worlds; S1 is bfd-fire-early's, S3-S11 bfd-shrine's |
| ac3a, ac3b | **removed** | they assert the old AC3 rows state (the fires lit and No Interact after a restart), which the C++ reference never has (ac3b NEPROSLO i3-20261027-114431 on that); replaced by bfd-reload, which expects the C++ |
| bfd-serrakis | **removed** | no script, no spell list, no rows: a swing and a death are nothing his own (the rfk-blindhunter precedent) |
| bfd-shrine | **rewritten** | the early click moved out (it lit a fire for good, so the card needed a second new instance); Kelris's death and slot 10 = 3 are bfd-kelris's KE5, here only a marked GM kill with premises; S16 (the 7741 visual per wave mob) added |
| bfd-kelris | **rewritten** | KE4 Sleep removed (target type 5 needs a second attacker, the clause could only go red); now one card on both worlds, since KE5 reads the C++ instance or the generic store |
| bfd-sarevess | **rewritten** | SA4, the aggro yell 6169 (female_text), added: the sheet called it empty |
| bfd-aquanis | **rewritten** | A8, Frostbolt and Frost Nova, added: his list runs under whatever AI the world gives him (the old as_rows swapped it to EventAI) |
| bfd-lorgus | **rewritten** | LJ3, his Lightning Shield, read on his buffs before the pull; the death quote no longer misnames LJ3 |
| bfd-gelihast | **rewritten** (quote) | "GE4: he dies" misnamed the threat row; now unnumbered |
| bfd-velthelaxx, bfd-ghamoora, bfd-akumai | **kept** | each clause reads its row; the title of bfd-velthelaxx now says V1-V11 (V12 is U) |
| bfd-fire-early | **new** | S1 |
| bfd-reload | **new** | S14 / D4: a load inside one card (`.instance unload`, lab), the C++ state expected; the review merged the reload-a / -b pair into it |
| bfd-blessing | **new** | BL1 |
| bfd-morridune | **new** | AK7-AK9 |

### 8.3 Facts the check corrected

- The fires are flags 0 (gameobject_template 21118-21121): no NO_INTERACT before Kelris dies; S1 is the C++ OnUse returning false.
- Sarevess's 6169 / 6170 are not empty: they carry `female_text` (SA4, SA5).
- Lorgus's Lightning Shield is a template aura, on him from the spawn (LJ3 is M, not 600 s).

### 8.4 Rows defects

None new beyond D1-D6. Checked: the generic store's flags (1 on 10-12) load IN_PROGRESS as 0 like the C++ Load (`inst:259-290`);
Aquanis's death rule writes the value the C++ writes; the wave sizes, coordinates and the 7741 visual match `inst:298-339`; the fires'
gate, the Fathom Stone's one summon and Velthelaxx's thresholds are as in 1.7. The bfd-rows package's own changes (D4's deleted spawn
state, D5, D6) are what bfd-reload, bfd-fire-early and bfd-shrine read.

## 9. Review (Opus, 2026-11-01)

Each new or changed card read clause by clause against `inst` (instance_blackfathom_deeps.cpp), the core and the base dump; "run"
names what only a live run can settle.

| Card | Verdict | Review note |
|---|---|---|
| bfd-fire-early | kept | S1 is the C++ OnUse returning false while Kelris lives (`inst:408-409`), the rows' use row gated on slot 10 = 3; slot 13 reads 0 on both (D5); the lit fire is the core button branch (`GameObject.cpp:1564-1578`, autoclose 0). Red only if a wave or a count comes. |
| bfd-shrine | kept | S16's form `spell 7741 by 4825 hit on 4825` is on the wire in a09 runs; the waves, S8's second use (`SpellHandler.cpp:311`) and the portal windows hold. Run: none beyond the waves reaching One in time for the AoE. |
| bfd-reload | **fixed** (replaces bfd-reload-a / -b) | The pair needed one runner slot, an order and a restart nobody makes inside a run. trt has no restart action, but `.instance unload` (core B221, `Commands.cpp:5400-5417`) unloads the map as One leaves (unload delay 1 ms) and the re-entry builds a new map from the save. Slot 12 = 1, set after the last DONE save, is the load marker: the C++ saves only on DONE (`inst:202-212`) and Load clears IN_PROGRESS (`inst:285-287`); the generic store resets it too (flags 17). A 0 after re-entry proves a new map; a 1 makes the card "cannot judge", never red. The command is a TW_LAB_TESTS aid (A46, L6a), so the card is `lab = true` and says it in the setup right after `.npc aiinfo` (its reply is the lab proof, `card.rs:135-138`). Run: whether the rows world (w1) is a lab build, so the rows half can run at all; a C++ world still carrying the old as_rows spawn state goes red here, as it should (D4). |
| bfd-aquanis | fixed (quote) | A8 holds on the C++ world: `ai_name` '' with no script gives AggressorAI (`CreatureAISelector.cpp:36-100`), whose UpdateAI runs the spell list (`AggressorAI.cpp:60-68`); the quote now cites it. Frostbolt 15043 (main ranged, 2 s) and Frost Nova 14907 (7-12 s) are list 128760. Run: that the summoned Baron (faction 91) takes One at all (A3), and the live Frostbolt / Nova timing. |
| bfd-kelris | kept | KE4 Sleep removal is right (target type 5 needs a second attacker); list 48320 Mind Blast 15587 at 2-5 s; 483206 removes 8734 at aggro. |
| bfd-sarevess | kept | SA4: display 4979 is gender 1, so 6169's `female_text` is what she says (`ObjectMgr.h:160-175`); list 48310 confirmed. |
| bfd-gelihast | kept | Event 624301: RANGE 0-20, repeat 15.5-25.3 s, Net 12024 on the victim; the windows cover the range. |
| bfd-lorgus | fixed (quote) | The icon holds: 12550 has spellIconId 19, the same as Lightning Shield 324 (`Spell_Nature_LightningShield`); template aura plus EventAI 1290201. LJ3's quote said "out of combat", but `.gm off` may already have pulled him: it now says "as One meets him, before any hit". |
| bfd-blessing | kept | The trap path is source-proven: the shrine 103015 is a button with linked trap 94039 (data3); the button branch calls TriggerLinkedGameObject(user), the trap casts 8733 on the user, triggered, with no GM check (`GameObject.cpp:1564-1578, 1624-1631`); the trap is found within 8733's range (index 6). `.unaura` takes the selection and falls back to the player only with none (`Chat.cpp:2359-2371`), so `TargetUnit('player')` before it is needed (a selected dead Gelihast would take it). Run: the `aura+ player 8733` within 5 s. |
| bfd-morridune | kept | 17608 "Portal Effect: Darnassus" is instant, teleport, its target position the mage's 3565 (map 1, 9660.8 2513.6), so the zone reads Darnassus; the gossip option (321, condition 3 Alliance, script 12 casts 17608) is 2.7 yd from the walk spot (< 5, INTERACTION_DISTANCE); the `start/spell 17608 by 6729` forms are both allowed. Run: that the click by name opens the gossip, that the wire logs the cast before the far teleport (the zone read backs it), and GetRealZoneText right after the loading screen. |

Only a run can tell, across the cards: the lab worlds against the base dump (section 6's open SELECTs); `.instance unload` on the lab
build bfd-reload runs on; the dead Kelris summoning the wave after the load (the source says yes: a dead creature is still added to
the map and OnCreatureCreate keeps his GUID).

### 9.1 Round 1 fix (the lab’s wave 1, cards 3b5352667: i1/i2 C++, i3 rows; red on both worlds, so card defects)

Run folders `tortoise-runs/i1-20261101-114616`, `i2-20261101-114616`, `i3-20261101-114614` (wire, console, lua logs read).

| Card | Red | Cause | Round 1 fix |
|---|---|---|---|
| bfd-ghamoora, bfd-sarevess, bfd-aquanis, bfd-velthelaxx (Setup), bfd-lorgus | P1: `go+ 21117 state 1` not within 25 s of `in` | The client gets the Portal of Aku'mai only near it: every green run saw it 9 s after `in`, at a landing within ~470 yd (Kelris 45 yd, Lorgus's three spawns 270-400, Gelihast 470); Ghamoo-ra (558 yd) and Sarevess (797 yd) never did, and Aquanis and Velthelaxx land nowhere in the setup (their go+ came 26 s after `in`, at the stone / the idle landing, just past the window). None of these mechanics reads the portal or Kelris. | `setup_step(portal=False)`: no NEW_INSTANCE premises (portal shut, Kelris not a corpse) on these five; their setup rests on the unbind premise. Kept where the landing sees the portal and the mechanic is the shrine's or Kelris's (shrine, fire-early, reload, kelris), and on the green akumai, morridune, gelihast, blessing (not touched by order; drop it there at their next change). |
| bfd-kelris (and bfd-sarevess on i3) | E1: `[err] FindScriptTargets: Failed to find target for script with id 483203 ... (target_type: 5)` | Base data only (`tw_world_creature_ai_scripts`, `tw_world_creature_ai_events` 483203: in combat 9-12 s / 15-20 s, Sleep 8399 at TARGET_T_HOSTILE_RANDOM_NOT_TOP, `ScriptMgr.cpp:4088-4090`); not in the as_rows, the GO'd bfd-rows wip or the module, so the same on every world. A party of One has no second target, the core logs every try (`Map.cpp:2625`, no SF_GENERAL_SKIP_MISSING_TARGETS). Not a world-data defect: with a party the rule casts (KE4, not carded: section 3). The card's 10 s hold reached the first try (i1 11.9 s, i3 9.7 s after aggro). Sarevess on i3 caught Kelris's line from the shared console (same 11:52:44.964; her setup's Kelris-corpse premise wrote 4832, so the judge read script 483203 as hers). | The 10 s hold is now 3.5 s after the shot: the kill comes about 7 s into the fight, after the first Mind Blast (list 48320: 2-5 s) and before the rule's 9 s minimum, so the error is not written at all (a fixed hold, not a wait_for on the Mind Blast: a missed cast would abort the run). The forbid_err stays strict (no narrowing, no noise row). |
| bfd-lorgus | LJ3: `Spell_Nature_LightningShield` 0 times in lua 3 s after `buf` | The aura is there: the wire's first look is `seen 12902 ... auras: 12550` (i1 at -455.9 -40.0, i3 at -622.4 -10.4) and it leaves only at the kill; the target was Lorgus (the pick passed), but the client's `UnitBuff('target', i)` returned nil for all 16 (lua `lorgus buffs ` empty, both worlds), as it did for a24's Anubisath Guardian (19595, i1-20261018-150910). The texture string was never reached. | LJ3 read as the server holds it: `.list auras` before the pull (a GM read, marked), `expect "id: 12550 eff: 0 type: 43 "` in chat (ar03's form). |
| bfd-velthelaxx | V7/V8: the half-health line and Howl of Terror 5484 1 s before `p56` | The C++ is HP-only (`velt:83-96`, <= 50 %, no timer). The card's gate mark `p56` is set at the loop's poll after the hit; the 800 step (8.7 %) went 56.3 % -> 47.6 % in one hit (5162 -> 4362 / 9163, i2 11:57:22, i3 11:49:26), so the line and the Howl came before the mark. The same flaw sat in the 26 % gate before the Enrage (20 %). | `gated_dmg(gate, threshold)`: the step to each gate stays under its gap less 1 point (450 = 4.9 % of 9163), so `p56` falls at 51-56 % and `p26` at 21-26 %; the clauses are unchanged. est 130 -> 145 s. |

Round 2 reruns: bfd-ghamoora, bfd-aquanis, bfd-sarevess, bfd-velthelaxx, bfd-lorgus, bfd-kelris (both worlds). bfd-reload: see the round 2 fix below.

#### Round 2 fix: bfd-reload without the lab build

`.instance unload` exists only with TW_LAB_TESTS (A46); no lab world has that build and the d6 (rows) line has none, so the
card could not run anywhere. Not ported: the card now uses the release config `Instance.UnloadDelay` (World.cpp:1196,
default 1800000 ms), which 230 sets low (<= 20000 ms) on one C++ world and one rows world as a lab conf value (never in a
release conf; A45/A46). Read on `fork/1181dev` and `fork/trt/d6-dynamic-windows` (the same code on both):

- The delay counts from the last player leaving: DungeonMap::Remove starts `m_unloadTimer` (Map.cpp 1181dev 2312-2318,
  d6 2588-2594), MapManager::Update counts it down on every map tick even for an empty, not-updated map (MapManager.cpp
  1181dev 440, d6 447, Map.h CanUnload); a player entering first stops it (DungeonMap::Add).
- The save survives: DungeonMap::UnloadAll deletes the respawn times and data only with `m_resetAfterUnload` (a reset);
  One's solo bind keeps the persistent state. Re-entry finds no map for the bound instance id and CreateInstance builds
  one from the save (CreateDungeonMap: `load_data = save != nullptr` -> CreateInstanceData(true) -> Load of `instance.data`).
- C++: slot 10 (Kelris) and 11 (shrine) DONE are saved by SetData(DONE) (`inst:202-212`); the marker 12 = 1 is never
  saved and Load turns IN_PROGRESS to NOT_STARTED (`inst:285-287`); OnObjectCreate opens the portal (`inst:164-168`).
  Rows: slots 10-12 flags 17 = SAVE_ON_DONE | RESET_IN_PROGRESS: a 1 written to 12 is not saved (InstanceData.cpp:138)
  and Load turns a 1 to 0 (InstanceData.cpp:84). The marker reads 0 on a new map on both worlds, as the card expects.

The card: after the DONE save and the marker, One is ported to the entrance inside the same instance (marked: Kelris's
room is over 700 yd away by water and through the trash) and walks out like a player through areatrigger 259 (map 48,
-148.6 121.1, radius 12; the client sends CMSG_AREATRIGGER, the server teleports him to map 1, 4246.68 743.40), waits
`RELOAD_WAIT` = 30 s (one named constant in bfd_cards.py: 20000 ms plus 10 s), and walks back in through areatrigger 257
(map 1, 4252.4 757.0, radius 12, 2.7 yd from where the exit puts him). A marked GM port out or in follows each walk only
if the walk did not take him through. The marker is read by a last control step, "The load (control)": One back inside
(a lua line) and slot 12 = 0. If the map did not unload, the marker reads 1, the control step fails and every step is
"cannot judge" with "Instance.UnloadDelay too long on this world", never red (a control step failing is the run's
fault, judge.rs control_failed). `lab = true`, the `.instance unload` step and its "unloads when empty" premise are gone;
the rest (premises, S14 / D4 claims, the fire click) is unchanged. est 110 -> 185 s, timeout 400.

Run: that the client's walk into either trigger takes One through (else the marked port's `.go` shows in chat); that
30 s outside is enough on the lab worlds (UnloadDelay <= 20000).
