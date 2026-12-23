# Deadmines: audit sheet (pilot plan step 3)

Opus, 2026-10-31. Spec: trt `Claude outputs/deadmines-pilot-plan-2026-10-31.md` (trt 3c74d0e8) (step 3: its sections 1-2 grown into one row per
mechanic). Read-only research: no run, no DB read. This sheet is the deliverable; no card is built yet.

Sources, cited as below:
- **C++** = `modules/mod-deadmines/src/` in core `fork/tc/cards-new-way` (ed27571ad): `smite` = `boss_mr_smite.cpp` (335 lines),
  `dm` = `deadmines.cpp` (118), `inst` = `instance_deadmines.cpp` (335), `h` = `mod_deadmines.h`. The module log lines are
  `smite:60` ("[mod-deadmines] boss_mr_smite: the module's AI runs this creature") and the loader's "[mod-deadmines]
  boss_mr_smite, instance_deadmines and the Deadmines' objects registered from the module".
- **rows** = `sql/d6/deadmines_as_rows.sql` at d6 ref **a93dd40ab** (148 lines), cited `rows:<line>` and by rule / script id.
  Generator: trt `scripts/d6_deadmines_rows.py` (doors) and `scripts/d6_smite_rows.py` (Smite). Engine read at a93dd40ab:
  `src/game/AI/CreatureEventAI.cpp` (EVENT_UPDATE_TIME 500 ms; HP events compare the integer `health*100/max` as
  `perc > max || perc < min`, :166-177; a phase-blocked event neither fires, :130, nor counts down, :1232; NOT_CASTING 0x04
  waits out a cast, :133; a non-repeatable event is re-armed at EnterCombat, :922), `src/game/Maps/ScriptCommands.cpp`
  (OPEN_DOOR :596-630 does nothing to a door that is not READY; TALK :82 uses the script's chat type when > 0, else the
  broadcast text's), `src/game/AI/CreatureAI.cpp:409-428` (SET_MELEE_ATTACK sends attack stop / attack start),
  `src/game/Objects/GameObject.cpp:1459-1560` (`Use`: a script's GOHello returning true ends it at :1478; a button toggles
  and runs `gameobject_scripts` at :1502-1513; a goober runs its event at :1619-1658), `SpellHandler.cpp:311` (a GO with
  GO_FLAG_NO_INTERACT drops the use).
- **EventAI rules the same on both sides** (not touched by the as_rows): trt fixtures `crates/trt-model/fixtures/eventai/*.rows`
  (live tw_world, 2026-09-26), cited `fx:<rule id>`. Spell lists, texts, names: core `sql/base/tw_world_creature_spells.sql`,
  `tw_world_broadcast_text.sql`, `tw_world_spell_template.sql`, `tw_world_creature_template.sql` (base dumps; they may lag the
  live worlds, hence SELECTs 12-13).
- **Worlds** (plan section 4): rows twin = **i3** (d6 core, no mod-deadmines, as_rows a93dd40ab applied); C++ twin = **i2**
  (1181dev with mod-deadmines, its world without the as_rows; its original Smite rules 64601-64606 stay in the table but never
  run, because the script registry wins, CreatureAISelector.cpp:44-46).

Classes: **M** = a clause can measure it (wire, chat, combat log or console line, with `within`); **E** = eyes only (a shot);
**U** = unmeasurable here, with the reason. Parity: **=** = rows and C++ expected the same; **D<n>** = expected to differ,
listed in section 1.8. No difference is accepted: each D goes **to the owner by name**.

Wire forms used below are the ones existing cards already read: `start <spell> by <entry>`, `attack start by <entry> on
player`, `attack stop by <entry>`, `go~ <entry> state a -> b` (proven by y6-door for 13965 1 -> 0), `go+ <entry>`,
`seen <entry>`, `hp- <entry> 0/`, `aura+ / aura- <entry> <spell>`. Chat: "<Name> says/yells: <text>".

## 1. Inventory

Units: Rhahk'Zor 644 (spawn 79168, -192.9 -448.2), Sneed's Shredder 642 (79223, -289.5 -513.0), Sneed 643 (no spawn: summoned
by Eject Sneed 5141), Gilnid 1763 (79206, -177.4 -574.5), Mr. Smite 646 (79337, -22.8 -797.3 20.4; template: auras '6433',
health 3872, scale 1.62, script `boss_mr_smite`), Captain Greenskin 647 (no AI: no row), Edwin VanCleef 639 (79336), Cookie 645
(79344), Jared Voss 61961 (2582921), Masterpiece Harvester 61963 (2582924). Objects: Factory Door 13965 guid 30533; Heavy Door
17153 **three** spawns (26182 at x -168.5 = Gilnid's, 26183 at -262.7, 26185 at -290.3 = Sneed's); Iron Clad Door 16397 guid
30534; Door Lever 101833 guid 26206 (type 1 button); Defias Cannon 16398 guid 26205 (type 10, data2 0 in the fixture, lock 83 = item 5397: a player
needs a Defias Gunpowder in the bag to fire it, the item's spell 6250 Fire Cannon, ~2 s cast, spends it); Defias
Gunpowder 17155 guid 26203 (type 3 chest, lock 57, loot 17155 = item 5397 at 100 %); Darkmoon chest 180024; Smite's weapon chest 144111. All boss
doors have data2 = 0 (no autoclose): once open they stay open.

Correction to the plan's table (section 1): the requirements are **26182 <- 79206 (Gilnid)** and **26185 <- 79223 (the
Shredder)** (rows:99-105, `d6_deadmines_rows.py` DOORS, fixture positions); the plan has them on the wrong bosses.

### 1.1 Mr. Smite (646)

C++ constants: smite:30-54 (says 1344 / 1345; equipment sword 2179, axes 2183, hammer 10756; Nimble Reflexes 6433, Smite Slam
6435, Smite Stomp 6432, Smite's Hammer 6436, Thrash 3391; chest 144111). Rows: rules 64601-64607 (rows:30-36), steps
16777201-16777206 (creature_ai_scripts, rows:42-58), generic 16777201 axes / 16777202 hammer (rows:63-95).

| # | Mechanic | C++ (file:line) | Rows (a93dd40ab) | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|---|
| S1 | World proof: which AI runs him | smite:60 constructor log line | ai_name EventAI (rows:22-26); no module | at load | console: C++ twin expects "the module's AI runs this creature"; rows twin forbids `[mod-deadmines]` all card; `.npc aiinfo` class (`mod_deadmines` vs `CreatureEventAI`) | M | not a mechanic (world proof) |
| S2 | Spawn / reset: own sword, phase 1, Nimble Reflexes 6433 from the template | smite:71-80 (Reset: phase 1, Slam timer 9000, Thrash timer 4000, LoadEquipment) | 64607 spawned (flags 1) -> 16777206: equipment 1, phase 0, stand, melee on, movement on (rows:36, :54-58) | at spawn | shot: sword in hand at the control step | E | = |
| S3 | Aggro yell 1149 "We're under attack! A vast, ye swabs! Repel the invaders!" | none (smite:82-107 has no text) | 64601 aggro -> 16777201 TALK 1149, chat type from the text (yell) (rows:30, :42) | at aggro, chance 100, self | chat "Mr. Smite yells: ...Repel the invaders!" between "attack start by 646" and the first "start 6432 by 646" | M | **D1** |
| S4 | Stomp 6432 at 66 % (area stun, self) | smite:246-252 (`< 66.0f`, DoCastSpellIfCan self, retried every update until CAST_OK) | 64602 HP 65..33, phase mask 14 (phase 0 only), flags 4 NOT_CASTING -> 16777202 prio 0 cast 6432 self, unchecked (rows:31, :44) | once at < 66 %; rows within 500 ms of the crossing; chance 100; self | wire `start 6432 by 646` (first); y3-smite: within 60 after the pull | M | = (integer 65 == float < 66); **D2** |
| S5 | Say 1344 "You land lubbers are tougher than I thought! I'll have to improvise!" | smite:252 only after CAST_OK; 1345 instead if HP < 33 | 16777202 prio 1 TALK 1344, same tick, whatever the Stomp did (rows:45) | with S4 | chat "Mr. Smite says: You land lubbers are tougher" within 2 of S4 | M | = ; **D2** |
| S6 | Nimble Reflexes 6433 removed | smite:262 (66 % branch only) | 16777202 / 16777203 prio 2 REMOVE_AURA 6433 (rows:46, :50) | with S4 | wire `aura- 646 6433` within 2 of S4 | M | = (the second removal at 33 % finds no aura on either side) |
| S7 | Leaves the fight for the weapon change | smite:258-262 (MotionMaster Clear, AttackStop(true), PHASE_EQUIP_START, timer 2500) | generic t=0: melee off (SET_MELEE_ATTACK sends attack stop), movement off, phase 1 (rows:63-64, 16777202 prio 3) | with S4 | wire `attack stop by 646` within 2 of S4 | M | = ; **D6** (victim kept on rows) |
| S8 | Walks to the nearest weapon chest 144111 within 150 yd | smite:147-167 (at 2.5 s; MovePoint with pathfinding to the contact point; no chest -> straight to S10) | generic t=2: terminate if out of combat (cond 999); MOVE_TO nearest GO 144111 within 150 yd, 3000 ms travel, SKIP_MISSING (rows:65-66) | C++ 2.5 s then until arrival; rows 2 s, 3 s travel | shot at S4 + 4 s: Smite at the chest | E | **D3** |
| S9 | Kneels, unarmed | smite:109-132 (arrival: unarmed sheath, kneel, equip timer 3000), :134-145 (spline end: LoadEquipment(0), kneel) | generic t=5: unarmed, sheath unarmed, stand state 8 (rows:67-70) | C++ arrival + 0..3 s; rows S4 + 5 s | shot at S4 + 6 s: kneeling, empty hands | E | **D3** |
| S10 | Two axes 2183 | smite:169-190 (HP >= 33: axes; stand; PHASE_EQUIP_END, 1000 ms) | generic 16777201 t=8: equipment 2183/2183, stand (rows:71-73) | C++ arrival + 3 s; rows S4 + 8 s | shot at the S11 anchor: an axe in each hand | E | **D3** |
| S11 | Back into the fight, phase 2 | smite:192-209 (top-threat target, none -> EnterEvadeMode; sheath melee; phase 2; AttackStart) | generic 16777201 t=9: sheath melee, melee on (sends attack start), movement on, phase 2 (rows:74-78) | C++ 2.5 s + walk + 3 s + 1 s after S4; rows 9.0-9.5 s after S4 | wire `attack start by 646 on player` (second); the S4 -> S11 gap | M | = (the line); **D3** (the gap) |
| S12 | Thrash 3391 on the victim, phase 2 only | smite:266-276 (timer 4000 from Reset, counts only in phase 2; then urand(1500,4000) after CAST_OK) | 64604 timer in combat, phase mask 11 (phase 2 only), flags 1, initial 1500-4000, repeat 1500-4000 -> cast 3391 on target type 1 (rows:33, :52) | C++ first exactly 4 s after S11, then 1.5-4 s; rows first 1.5-4 s after S11 (500 ms tick), then 1.5-4 s; chance 100; victim | wire `start 3391 by 646` within 5 of S11 (y3-smite: within 40 after p66) | M | = (repeat); **D5** (the first) |
| S13 | Stomp 6432 + say 1345 "D'ah! Now you're making me angry!" at 33 % | smite:278-284 (phase 2, `< 33.0f`, Stomp until CAST_OK, then 1345, equip start; 6433 not removed) | 64603 HP 32..0, phase mask 10 (phases 0 and 2), flags 4 -> 16777203: Stomp unchecked, TALK 1345, remove 6433, phase 1, generic 16777202 (rows:32, :48-52) | once at < 33 %; chance 100; self | wire `start 6432 by 646` (second) within 12 after the p33 mark; chat "Mr. Smite says: D'ah! Now you're making me angry!" within 2 | M | = ; **D2**, **D4** |
| S14 | Hammer 10756 + Smite's Hammer 6436 (damage aura, self) | smite:169-180 (HP < 33: hammer, DoCastSpellIfCan self 6436), then :192-209 to phase 3 | generic 16777202 t=8: equipment 10756, stand, cast 6436 data_flags 20 (self, skip missing); t=9 melee on, phase 3 (rows:81-95) | C++ arrival + 3 s; rows S13 + 8 s | wire `items 646 19766` (the hammer in hand) then `attack start by 646 on player` (third); shot: hammer in hand. 6436 itself is not read: see D19 | M | = (the lines); **D3** (timing); **D19** |
| S15 | Smite Slam 6435 (stun) on the victim, phase 3 only | smite:294-306 (timer 9000 from Reset, counts only in phase 3; then 11000 after CAST_OK) | 64605 timer in combat, phase mask 7 (phase 3 only), flags 1, initial 9000, repeat 11000 -> cast 6435 on target type 1 (rows:34, :53) | first 9 s after phase 3 begins, then 11 s (rows +0..0.5 s); chance 100; victim | wire `start 6435 by 646` within 12 of the S14 attack start; the second within 13 of the first | M | = |
| S16 | Repositions when out of melee reach but within 2x reach | smite:308-313 | none | each update | shot: player steps back one reach | E | **D7** |
| S17 | 33 % crossed during the axe change | smite:169-190 (the process step checks HP: goes straight to the hammer, no second Stomp, no 1345) | 64603 is blocked in phase 1 (mask 10); the axes finish, phase 2 lets it fire: second Stomp + 1345 + second walk | inside the 9 s window | U: only a GM `.damage` timed into the window reaches it, and a FALLBACK hit cannot carry a fight claim; the plan excludes it ("not claimed: a switch mid-fight") | U | **D4** |
| S18 | Wipe or reset during the change | smite:196-198 (no target -> EnterEvadeMode) | each generic step terminates on cond 999 (not in combat); evade rule 64606 then restores | inside the 9 s window | U: needs the whole party dead or out of reach inside a 9 s window; no player-like step does that | U | = (expected) |
| S19 | Evade gives his sword back | smite:71-80 (Reset) | 64606 evade -> 16777206 (rows:35, :54-58) | at evade | shot after a leash or `.die` of the party: sword in hand, standing | E | = |
| S20 | Weapon chest 144111 absent | smite:150-160 (no chest -> process at once) | MOVE_TO with SKIP_MISSING skips the move | -- | U: needs a world without the chest spawn; no card changes world spawns | U | = (expected) |
| S21 | Death | none (no JustDied) | none | -- | wire `hp- 646 0/` with `died = fight` | M | = |

Not mechanics, for the record: the old rules on i2 (64601 aggro yell 1149, 64602 Thrash chance 85, 64603 Slam, 64604
Nimble Reflexes 6264, 64605 Dual Wield 674 + 1344 + Stomp, 64606 Stomp + 1345; fx) never run under `boss_mr_smite`; a 1149 on
i2 would mean the module is not running him (the C++ twin's S3 forbid catches it).

### 1.2 Rhahk'Zor (644) and the Factory Door (13965, guid 30533)

| # | Mechanic | C++ (file:line) | Rows (a93dd40ab) | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|---|
| R1 | Aggro yell 5619 "VanCleef pay big for you heads!" (sound 5774) | -- (world rule, both) | fx:64401 aggro -> TALK 5619 (broadcast type 1, yell) | at aggro, chance 100 | chat "Rhahk'Zor yells: VanCleef pay big for you heads!" within 3 of `attack start by 644 on player` | M | = |
| R2 | Rhahk'Zor Slam 6304 | -- (creature_spells 6440, both) | same list | initial 1-8 s, repeat 17-27 s, probability 100, castTarget 1 | wire `start 6304 by 644` within 10 of the pull | M | = |
| R3 | Door shut and not opened by a player's click before his death | inst:153-154 (GO_FLAG_NO_INTERACT; the use is dropped, SpellHandler.cpp:311) | gameobject_requirement 30533 <- 79168 (rows:99-105) | until death | click `{ object = 30533 }` with `.gm off`: forbid `go~ 13965` within 5 | M | = (state) |
| R4 | Door feel: no cursor (C++) vs a refused click (rows) | inst:153-154 | requirement refusal | -- | shot of the cursor over the door; the error text if any | E | **D12** |
| R5 | Door opens on his death | inst:104-111 (OnCreatureDeath 644: DoUseDoorOrButton door1 if not ACTIVE; patrol timer 60000) | death rule **64402**: **rule absent in the lab rows** (rows:97 names it as existing; it is not in a93dd40ab, not in the fixture, not in the core base; y6-door proved it on t1_world: OPEN_DOOR 30533 + slot 2 = 3) | same tick as the death | wire `go~ 13965 state 1 -> 0` within 2 of `hp- 644 0/` (y6-door) | M | **D13** (rule absent in the lab rows: the card dm-door-rhahk keeps the C++ expectation, rows red) |
| R6 | Rhahk patrol made visible 60 s after his death | inst:89-101 (OnCreatureCreate: every creature with respawn delay 43199 goes invisible, faction 35), :213-245 (60 s after his death: every 634 and 1729 within 400 yd of him with that delay becomes visible, faction 17) | none | 60 s | **U**: the C++ patrol code is idle on the shipped data -- no map-36 spawn has respawn 43199/43201/43202 (d6_world: 300/18000/604800 only); nothing to observe. Retired cards: dm-patrol-*. Goes **to the owner by name** (D18) | U | **D18** (no difference on the shipped data) |

### 1.3 Sneed's Shredder (642), Sneed (643) and Sneed's Heavy Door (17153, guid 26185)

| # | Mechanic | C++ (file:line) | Rows (a93dd40ab) | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|---|
| N1 | Distracting Pain 3603 | -- (creature_spells 6420, both) | same | initial 8-12 s, repeat 48-54 s, probability 100, castTarget 1 | wire `start 3603 by 642` within 14 of the pull | M | = |
| N2 | Terrify 7399 | -- (creature_spells 6420, both) | same | initial 9-14 s, repeat 15-21 s, probability 100, castTarget 1 | wire `start 7399 by 642` within 16 of the pull | M | = |
| N3 | Eject Sneed 5141 on the Shredder's death (summons Sneed 643) | -- | fx:64201 death -> cast 5141, data_flags 4 (self), datalong2 7 | at death, chance 100 | wire `start 5141 by 642` and `seen 643` within 3 of `hp- 642 0/` | M | = |
| N4 | Sneed: Disarm 6713 | -- (creature_spells 6430, both) | same | initial 7-17 s, repeat 15-20 s, probability 100, castTarget 1 | wire `start 6713 by 643` within 19 of `seen 643`; Sneed's own rules unknown (SELECT 3) | M | = |
| N5 | Door shut and not click-opened while the Shredder lives | inst:141-146 (door2 = 17153 with x in (-291,-290)), :153-154 | requirement 26185 <- 79223 (the Shredder's spawn; Sneed has none) | until death | click `{ object = 26185 }` with `.gm off`: forbid `go~ 17153` within 5 | M | = (state) |
| N6 | Door clicked between the Shredder's death and Sneed's | :153-154 keep it non-interactable until Sneed dies | requirement met at the Shredder's death: the click opens it | the eject window | click `{ object = 26185 }` after `hp- 642 0/`, before `hp- 643 0/`: forbid `go~ 17153` within 5 (the C++ answer) | M | **D11** |
| N7 | Door feel | as R4 | as R4 | -- | shot | E | **D12** |
| N8 | Door opens on Sneed's death | inst:112-119 (OnCreatureDeath 643 -> door2) | death rule **64301**: **rule absent in the lab rows** (named by rows:97, in no source) | same tick | wire `go~ 17153 state 1 -> 0` within 2 of `hp- 643 0/` | M | **D13** (card dm-door-sneed keeps the C++ expectation, rows red) |

Entry 17153 belongs to three doors (26182, 26183, 26185), and the wire line names the entry. At Sneed, Gilnid lives (26182
shut by its requirement on rows, NO_INTERACT on C++); 26183's opener is unread (SELECT 15). A `go~ 17153` clause holds only
with a shot of the door that moved.

### 1.4 Gilnid (1763) and Gilnid's Heavy Door (17153, guid 26182)

| # | Mechanic | C++ (file:line) | Rows (a93dd40ab) | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|---|
| G1 | Out-of-combat say: 1147 "Anyone want to take a break? Well too bad! Get to work you oafs!" or 1146 "Get those parts moving down to the ship!" (language 7) | -- | fx:176301 OOC timer, flags 1, 120000/120000/120000/120000 -> TALK 1147, dataint2 1146 (random) | every 120 s, chance 100 | chat "Gilnid says: " + either text within 125 of `seen 1763` | M | = |
| G2 | Molten Metal 5213 | -- (creature_spells 17630, both) | same | initial 2-4 s, repeat 23-44 s, probability 100, castTarget 1 | wire `start 5213 by 1763` within 6 of the pull | M | = |
| G3 | Door shut and not click-opened before his death | inst:141-146 (door3 = 17153 with x in (-169,-168)), :153-154 | requirement 26182 <- 79206 | until death | click `{ object = 26182 }` with `.gm off`: forbid `go~ 17153` within 5 | M | = (state) |
| G4 | Door feel | as R4 | as R4 | -- | shot | E | **D12** |
| G5 | Door opens on his death | inst:120-125 (OnCreatureDeath 1763 -> door3; patrol timer 30000) | death rule **176302**: **rule absent in the lab rows** (named by rows:97, in no source) | same tick | wire `go~ 17153 state 1 -> 0` within 2 of `hp- 1763 0/` (26185 is already open by then) | M | **D13** (card dm-door-gilnid keeps the C++ expectation, rows red) |
| G6 | Gilnid patrol 30 s after his death | inst:97-101 (hidden at create), :247-276 (30 s: every 4417 and 4418 within 400 yd of him with delay 43201) | none | 30 s | **U**: the C++ patrol code is idle on the shipped data -- no map-36 spawn has respawn 43199/43201/43202 (d6_world: 300/18000/604800 only); nothing to observe. Retired cards: dm-patrol-*. Goes **to the owner by name** (D18) | U | **D18** (no difference on the shipped data) |

### 1.5 Iron Clad Door (16397, guid 30534), cannon (16398, guid 26205), lever (101833, guid 26206), alarm

| # | Mechanic | C++ (file:line) | Rows (a93dd40ab) | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|---|
| I1 | Lever while the door is closed opens it | dm:30-40 (`go_door_lever_dm` returns false when the door is READY: button + gameobject_scripts 26206, OPEN_DOOR 30534 for 300 s) | the same step, now under condition 3600102 = "30534 is READY" (rows:110-112, :145) | at the click | the lever (-96.9 -670.6) is on the ship side of the shut door, so the card reaches it by a marked FALLBACK `.go object 26206` (the owner kept the card); click `{ object = 26206 }`: wire `go~ 16397 state 1 -> 0` within 5 | M | = |
| I2 | Lever while the door is open | dm:30-40 returns true: no button toggle, no script | the button toggles (GameObject.cpp:1502-1513), its step's condition fails: door unchanged | at the click | forbid `go~ 16397` within 5; the lever's own `go~ 101833` line appears on rows only | M | **D10** |
| I3 | Cannon use blows the door (alternative active state) | dm:42-54 (`go_defias_cannon`: ENDDOOR not DONE / IN_PROGRESS -> SetData IN_PROGRESS; returns false); inst:176-194 (UseDoorOrButton(0, true) if not ACTIVE) | cannon data2 = event 3600101 (rows:122): terminate unless 30534 is READY (cond 3600102), then SET_GO_STATE 2 on guid 30534 (rows:116-117) | at the use | wire `go~ 16397 state 1 -> 2` within 3 (state-2 form unproven) | M | = |
| I4 | Alarm 1 by Mr. Smite | inst:279-292 (3 s after I3: DoScriptText -1036000 "You there, check out that noise!", type 6 zone yell, sound 5775) | event 3600101 t=3: TALK 1148 "You there! Check out that noise." chat type 6 by the nearest 646 within 400 yd, SKIP_MISSING (rows:118) | 3 s after the use; chance 100 | chat "Mr. Smite yells: ... out that noise" (common substring) within 5 of I3, `max = 1` | M | = (time); **D8** (words) |
| I5 | Alarm 2 by Mr. Smite | inst:293-301 (15 s after alarm 1: -1036001 "We're under attack! A vast, ye swabs! Repel the invaders!", type 6, sound 5777) | event 3600101 t=18: TALK 1149, chat type 6 (rows:119) | 18 s after the use | chat "Mr. Smite yells: ... Repel the invaders!" within 20 of I3 and 13-17 s after I4, `max = 1` | M | = (time); **D8** (words) |
| I6 | Cannon used after the lever opened the door | inst:176-194: no break (door ACTIVE) but the alarm timer is set anyway: both yells | event 3600101 terminates at its first step: no yells | after I1 | after I1, the cannon (marked `.go object 26205`, the powder 5397) is clicked: chat `out that noise` within 10 and `Repel the invaders` 13-17 s after it | M | **D9** |
| I7 | Second cannon use | dm:46-50 returns at once (ENDDOOR IN_PROGRESS) | the door is no longer READY: terminate | any later use | each alarm text `max = 1` over the card | M | = |
| I8 | Alarm with Mr. Smite dead | inst:288-305 (no Smite -> timer cancelled) | SKIP_MISSING: no speaker, nothing said | -- | U: needs Smite killed before the cannon, against the instance's order; a GM kill makes it a FALLBACK claim | U | = (expected) |
| I9 | Pirates' charge at alarm 1 | inst:279-293 (case 0: every 657 within 400 yd of Smite with delay 43202 MovePoint to -99.66 -671.07 7.42, run) | none | at alarm 1 | **U**: the C++ patrol code is idle on the shipped data -- no map-36 spawn has respawn 43199/43201/43202 (d6_world: 300/18000/604800 only); nothing to observe. Retired cards: dm-patrol-*. Goes **to the owner by name** (D18) | U | **D18** (no difference on the shipped data) |
| I10 | The blown door's look (alternative state) | inst:186 | rows:117 | -- | shot after I3 | E | = |

### 1.6 Defias Gunpowder (17155, guid 26203)

| # | Mechanic | C++ (file:line) | Rows (a93dd40ab) | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|---|
| P1 | A click summons one Defias Overseer 634 at -131.29 -591.24 18.08 | dm:56-74 (GOHello: GUN_POWDER_EVENT 0 -> SummonCreature 634, TIMED_DESPAWN_OUT_OF_COMBAT 310000; Overseer respawn delay 350000; data 1; returns true) | gameobject_scripts 26203: TEMP_SUMMON 634 for 310000, unique-temp flag 8, despawn mode 4, then generic 3600101 (rows:133-135); loot event 619 emptied (rows:130) | at the click | click `{ object = 26203 }` with `.gm off`: wire `seen 634` at the summon point within 10 (the Opening's 5 s cast), `max = 1` until the second click | M | = |
| P2 | The Overseer walks down the ramp to the powder and stays | dm:76-90 (MovePoint 0 to -128.93 -616.49, on arrival point 1 to -115.26 -617.40, on arrival SetHomePosition) | generic 3600101: t=0 and t=11 MOVE_TO the same points, t=17 SET_HOME (rows:137-140) | C++ by arrival; rows at 0 / 11 / 17 s | shots at +3 and +17 s (y3-smite) | E | **D16** |
| P3 | A second click in the same instance brings none | dm:58 (GUN_POWDER_EVENT = 1 blocks any later click) | unique-temp blocks only while the first Overseer lives | any later click | second click after the first Overseer is dead: forbid the summon-point `seen 634` within 12 (the player's Opening, 3365, is a 5 s cast) | M | **D15** |
| P4 | Loot window on the click | dm:73 returns true; the loot window opens anyway (Spell::SendLoot calls GameObject::Use then Player::SendLoot, SpellEffects.cpp:1907-1941) | Use goes on (chest branch :1533-1552); the same SendLoot | at the click | shot of the loot window: expected on BOTH twins; the opening path for a lock-57 chest is not read | E | = (D17 is about the respawn and the old rows' emptied loot, not about the window) |
| P5 | Gunpowder respawn | -- (template respawn) | spawntimesecs 43200 (rows:141) | 12 h | U: a 12 h wait; SELECT 17 reads the value | U | **D17** |
| P6 | The chest's loot is the Defias Gunpowder (5397) | core: gameobject_loot_template 17155 (item 5397, 100 %, max 1; the same in d6_world and t1_world) | the same loot table | at the loot after the Overseer died | the player loots the powder from the loot window: the bag count goes up by one | E | = |

### 1.7 Darkmoon chest (180024), EventAI-only bosses

| # | Mechanic | C++ (file:line) | Rows (a93dd40ab) | Timer / chance / target | Card reads | Class | Parity |
|---|---|---|---|---|---|---|---|
| C1 | Chest invisible to a party whose entrant lacks quest 7938 complete | inst:156-160 (made invisible at load) | the package dm-pilot-rows keeps the chest unspawned until a player with 7938 complete or rewarded enters (gameobject_spawn_state 18927 + map_player_script) | at entry | One arrives with `.gm off` (a GM sees the C++'s hidden chest); forbid the chest's guid bracket `[0xf11002bf380049ef]` (`go+ 180024`) within 18 of the entry; premise: the wire shows a nearby object (Copper Vein 34847, `[0xf1100006c300881f]`, formula `0xF110<<48 | entry<<24 | lowguid`) | M | **D14** |
| C2 | Chest visible (to all) once a player with 7938 COMPLETE enters | inst:163-174 (OnPlayerEnter) | the package: spawned on the entry of a player with 7938 complete or rewarded | at entry | One arrives with `.gm off`; expect `[0xf11002bf380049ef]` (`go+ 180024`) within 18 of the entry; quest 7938 via `[setup] quests_rewarded` (status 1 COMPLETE: both the C++ COMPLETE test and the package's map_player_script match for a party of one; `phase_quest_id` is per player and rewarded-only, so it is not used) | M | = (visible) |
| V1 | VanCleef aggro yell 6061 "None may challenge the Brotherhood!" (sound 5780) | -- | fx:63902 aggro, chance 100 | at aggro | chat "Edwin VanCleef yells: None may challenge the Brotherhood!" within 3 of the pull | M | n/a (i3 only) |
| V2 | Yell 6063 "Lapdogs, all of you!" at 75-51 % | -- | fx:63903 HP 75..51, flags 0 (once) | once | chat within 3 of the p75 mark | M | n/a |
| V3 | VanCleef's Allies 5200 (summons 636 Defias Blackguard) + emote 1048 "%s calls more of his allies out of the shadows." at 50-36 % | -- | fx:63904 HP 50..36, once: cast 5200 self, TALK 1048 (type 2) | once | wire `start 5200 by 639`, `seen 636`; chat emote "calls more of his allies" within 3 of the p50 mark | M | n/a |
| V4 | Yell 6064 "Fools! Our cause is righteous!" at 35-11 % | -- | fx:63905, once | once | chat within 3 of the p35 mark | M | n/a |
| V5 | Yell 6065 "The Brotherhood shall prevail!" at 10-0 % | -- | fx:63906, once | once | chat within 3 of the p10 mark | M | n/a |
| V6 | Yell 6062 "And stay down!" on killing a player | -- | fx:63907 kill, flags 1, cooldown 5000, players only | per kill, 5 s | U: needs a party member killed by him; the pilot's party does not die on purpose | U | n/a |
| V7 | Thrash 3391 | -- (creature_spells 6390) | same | initial 8-12 s, repeat 15-20 s, probability 100 | wire `start 3391 by 639` within 14 of the pull | M | n/a |
| K1 | Cookie's Cooking 5174 (2 s cast, heal) at <= 50 % | -- | fx:64502 HP 50..0, flags 1, cooldown 10-15 s -> cast 5174 self | every 10-15 s below 50 % | wire `start 5174 by 645` within 3 of the p50 mark; again within 16 | M | n/a |
| K2 | Flees at 15 % | -- | fx:64503 HP 15..0, flags 4 -> command 47 | once | shot: Cookie running | E | n/a |
| K3 | Acid Splash 6306 | -- (creature_spells 6450) | same | initial 5 s, repeat 27-36 s, probability 100 | wire `start 6306 by 645` within 7 of the pull | M | n/a |
| J1 | Jared Voss aggro: sound 60449 + say 30243 "What?! You're not the ones from Stranglethorn!" | -- | fx:2200058 aggro, chance 100 | at aggro | chat "Jared Voss says: What?! You're not the ones from Stranglethorn!" within 3 | M | n/a |
| J2 | Jared Voss death: sound 60450 + say 30244 "I was going to make a fortune on this work!" | -- | fx:2200059 death | at death | chat within 3 of `hp- 61961 0/` | M | n/a |
| H1 | Harvester aggro: sound 60445 + say 30239 "Conducting routine sub-measure 3b, KILL!" | -- | fx:2200054 aggro | at aggro | chat "Masterpiece Harvester says: Conducting routine sub-measure 3b, KILL!" within 3 | M | n/a |
| H2 | Harvester death: sound 60446 + say 30240 "Core power unresponsive... R-r-restoring backup... Failure..." | -- | fx:2200055 death | at death | chat "Core power unresponsive" within 3 of `hp- 61963 0/` | M | n/a |

Sounds are not on the wire forms we read; the say lines carry those rules.

### 1.8 Parity differences (each to the owner by name)

| D | What differs | C++ | Rows | Seen by |
|---|---|---|---|---|
| D1 | Smite's aggro yell 1149 | silent at aggro | 64601 yells 1149 | S3 (the package dm-pilot-rows drops 64601) |
| D2 | A failed Stomp | say and weapon change wait for CAST_OK (retried each update) | say, aura removal and the walk run in the same tick, Stomp or not | S4/S5/S13 when a Stomp is interrupted or resisted |
| D3 | Weapon change timing | 2.5 s + walk until arrival + 3 s kneel + 1 s | fixed 9 s from the Stomp (walk at 2 s with 3 s travel, kneel 5-8 s) | S8-S11, S14 |
| D4 | 33 % crossed during the axe change | straight to the hammer, no second Stomp, no 1345 | axes finish, then Stomp + 1345 + a second walk | S17 (U) |
| D5 | First Thrash | exactly 4 s after phase 2 begins | 1.5-4 s | S12 (a `within 5` holds both) |
| D6 | Victim during the change | cleared (MotionMaster Clear, AttackStop) | kept (melee and movement off only) | S7 (target-of-target shot) |
| D7 | Out-of-reach repositioning | smite:308-313 | none | S16 |
| D8 | Alarm words | script_texts -1036000/-1036001 | broadcast 1148/1149 (punctuation, case, 1149's trailing space) | I4/I5 (common substrings) |
| D9 | Cannon after the lever opened the door | both yells | none | I6 |
| D10 | Lever while the door is open | nothing moves | the lever toggles; the door stays | I2 |
| D11 | Sneed's door between the Shredder's and Sneed's deaths | not clickable | click opens it (requirement is the Shredder's spawn) | N6 |
| D12 | Boss door feel | no cursor (NO_INTERACT) | click refused | R4/N7/G4 (eyes) |
| D13 | Door-opening death rules 64402/64301/176302 | OnCreatureDeath opens the door in the tick of the death | the three rules are named by rows:97 but are **absent in the lab rows** (not in a93dd40ab, not in the fixtures): nothing opens the door on rows | R5/N8/G5 (door cards R5/N8/G5 stay with the C++ expectation) |
| D14 | Darkmoon chest | hidden at load; the first entrant with 7938 COMPLETE makes it visible for the whole instance, not per player (inst:156-159, :168-172; GameObject.cpp:1258-1261) | the old rows: seen by all (no rule); the pilot rows: unspawned until such an entrant, then spawned for the instance -- the same per-instance shape | C1 (plan risk 2) |
| D15 | Gunpowder second click | blocked for the instance | blocked only while the first Overseer lives | P3 (plan risk 3) |
| D16 | Overseer walk | arrival-driven | fixed 0/11/17 s | P2 |
| D17 | Gunpowder use and respawn | use consumed by GOHello (loot path unread); Overseer respawn delay 350 s | use goes on to the chest branch; chest respawn 12 h | P4/P5 |
| D18 | Patrols (R6, G6, I9) | hides the marked spawns at load, shows/sends them after the boss's death or at alarm 1 | **no difference on the shipped data**: no map-36 spawn carries respawn 43199/43201/43202 (d6_world: 300/18000/604800 only), so the C++ code is idle; no rows | R6/G6/I9 (U, cards retired); to the owner by name |
| D19 | dm-smite(c) S14 | the hammer branch (smite:169-180) shows the hammer but Smite's Hammer 6436 never lands: no start/go/aura on the wire, and his blows stay 100-129 before and after the hammer, where 6436 adds +50 (i2-20261031-230730 dm-smitec 23:11:56 hammer, melee 101-129 after; the script's own comment: 'unclear, not casted in'). Cause: he still kneels (SetStandState KNEEL at the chest, smite:128/141) when PhaseEquipProcess casts 6436 and stands only on the lines later (smite:187), so Spell::CheckCast refuses it with SPELL_FAILED_NOT_STANDING (Spell.cpp:5553; 6436 lacks the sitting attribute); upstream vmangos has the same script and the same check (Spell.cpp:5308), so the bug is inherited. FIXED 2026-10-31 (the owner: fix the module and the rows): PhaseEquipProcess stands before the cast | the pilot rows copied the order (generic 3600106: hammer, cast 6436 untriggered, stand) and failed the same; FIXED with the module: stand at step 2, the cast at 4 (trt scripts/d6_deadmines_rows.py, d6 dated update 20261031233341_world.sql); D6's own 16777202 always stood first | S14 expects `start 6436 by 646` (the passive, visual-less aura has no client slot, so no `aura+`) within 16 s of the second Stomp in both worlds; his blows after the hammer +50 (S14 shot, melee numbers) |

World risk, not a mechanic: with the module **and** the as_rows in one world the cannon runs both the C++ alarm and event
3600101 (alarms twice); the `max = 1` on I4/I5 and SELECT 16 guard it.

## 2. Existing cards (read)

- `y3-smite` (DELETED 2026-11-01, replaced by dm-smite/dm-smitec; was core `fork/tc/cards-new-way`, test-cases/Deadmines, 161 lines): the old two-leg i2 card (module leg, `module
  unload`, rows leg). Clauses: `start 6432 by 646` within 60 after the pull; `start 3391 by 646` within 40 after p66;
  `start 6432` within 12 after p33; `start 6435` within 30; console `forbid_err`; eyes on aiinfo; re-face after `wait_for wire
  "attack start by 646 on player" within 20`; gunpowder `{ click = { object = 26203 } }`, shots at +3 and +17 s. Reused by
  dm-smite* steps 1-2 and dm-gunpowder* step 1. Not an A49 twin (it toggles a module).
- `y3-smitei3` (DELETED 2026-11-01): retired note (i3 loaded the module then; R34 S2 removed mod-deadmines from the d6 line, 2026-10-25).
- `y6-door` (test-cases/_general): proved `go~ 13965 state 1 -> 0` in the tick of `hp- 644 0/5357` on t1_world (rule 64402).

## 3. Gap classes (every E and U line)

- **Eyes by nature (E, 13):** equipment and stand state (S2, S8-S10, S19), movement without a wire form (S16, P2, K2), door
  feel (R4, N7, G4), the blown door's model (I10), the loot window (P4). Each gets one shot anchored on a wire line.
- **Out of the instance's order or needs a GM-timed hit (U):** S17 (33 % inside the change window), S18 (wipe inside it),
  I8 (Smite dead before the cannon), V6 (a player killed). A GM `.damage` / `.die` would make the claim a FALLBACK.
- **Nothing to observe (U):** R6, G6, I9: the C++ patrol code is idle on the shipped data -- no map-36 spawn has respawn 43199/43201/43202 (d6_world: 300/18000/604800 only). The patrol cards and their overlay are retired; D18 is no difference on the shipped data (to the owner by name).
- **World change needed (U):** S20 (no weapon chest).
- **Too long (U):** P5 (12 h respawn).
- **Ambiguous wire:** every `go~ 17153` (three Heavy Doors share the entry): the card holds the other two doors out of play and
  takes a shot.

## 4. Party spec

One (the owner’s local GM account, level 60 test character) as tank and damage, Two (bot) grouped: t1_char `groups` /
`group_member` rows One 1, Two 4 (grouped-login recipe). `.gm on` only for setup and reads; `.gm off` before every target,
attack or click. Movement to each boss by `.go xyz` in front of the room, marked `# FALLBACK, setup`; from there the party
walks in. HP steps (p66, p33 for Smite; p75/p50/p35/p10 for VanCleef; p50/p15 for Cookie) by the party's own damage; where a
`.damage` is used to reach a step it is marked `# FALLBACK, setup` and the killing blow stays the party's (`died = fight`).
Trash on the path is stated per card (`trash = ...`), cleared by the party or `.die`-d as `# FALLBACK, setup`.

**As built (the pilot cards):** One only (`party = ["One"]`, `group = false`); the grouped One + Two recipe above is not used, because every card here is one
pull-and-read at one place and a second member would add a target the fight does not need. The party is `.god on`; the killing blows and HP steps are `.damage`
(marked FALLBACK in the card), so the pilot reads the **mechanics**, not the party's damage.

**i2 contamination and independence.** i2 (C++) carries the as_rows state besides the module (the two were both applied), so a C++ twin could be
judged on mixed rows. Every C++ twin `dm-<x>c` therefore cleans its world itself: its `sql/dm_cpp_clean.sql` is the verbatim `deadmines_restore.sql` (32 lines, a93dd40ab),
its `sql/dm_cpp_clean.restore.sql` puts the as_rows state back (the verbatim `deadmines_as_rows.sql`, 148 lines, delete-by-key first, so it runs again), and the check
`creature_ai_events 64601 action1_script = 64601` (1 after the clean, 0 after the restore) proves both. A `premise = true` clause on `.npc aiinfo` says Smite (646) is on the
`mod_deadmines` class; a failed premise means *cannot judge*, never red. Every card is independent: each SQL a copy in the card's own `sql/`, no path outside its folder.

## 5. Card plan (as built: the whole of Deadmines, 29 cards)

Every card: `family = "dm"`, `dungeon = "Deadmines"`, generated by `test-cases/Deadmines/dm_cards.py` (next to this sheet; `python -I dm_cards.py`, idempotent, `--check` writes
nothing), `[env] d6 = "package:dm-pilot-rows"` on the rows twin, `premise = true` on premises, every clause with `within` or `before` and anchors on wire lines. A twin pair is the
rows card `dm-<x>` (world i3: d6 core without mod-deadmines, as_rows applied) and the C++ card `dm-<x>c` (world i2: 1181dev with mod-deadmines, cleaned by its own `sql/`). **The
C++ is the reference: both twins expect the C++ behaviour; where the rows differ, the rows twin waits for a rows fix** (the package dm-pilot-rows; each gap one line, below). Single cards (no
twin) read what neither side changes: the same rows run on both worlds. Setup of every card: out of the instance, `.instance unbind 36`, a new instance at its entrance, no walk-in (section 8): `.go creature` /
`.go object` straight to the place, past a shut door too (FALLBACK, marked; only dm-smite plays a lead-in, the powder and the cannon), `.gm off` + `.gm visible on` before any pick or click; a click is a `click`, a boss door (NO_INTERACT) is a `use` (FALLBACK, marked:
a player's click on a NO_INTERACT door is dropped before the script runs, SpellHandler.cpp:311).

Order (the order of the commit and of the report):

| # | Card (one, run on both worlds) | Group | Claims (section 1) | World need |
|---|---|---|---|---|
| 1 | dm-smite | Mr-Smite | S3 (no aggro yell), S4-S7, S11-S15, S21; shots S2, S8-S10, S14 | a C++ world (module on: i1, i2) and a rows world (module off: i3, w1), the same card |
| 2 | dm-gunpowder | _events | P1, P3, shots P2, P4 | same |
| 3 | dm-ironclad | _events | I2-I5, I7, I10 (cannon first, lever after) | same |
| 4 | dm-ironlever | _events | I1, I6 (lever first, then the cannon); the lever by a marked `.go object 26206` (kept by the owner) | same |
| 5 | dm-door-rhahk | _events | R3, R4, R5 (door shut, then the death opens it) | same |
| 6 | dm-door-sneed | _events | N5-N8 (shut, the eject window, Sneed's death) | same |
| 7 | dm-door-gilnid | _events | G3-G5 | same |
| 8 | dm-dmfchest | _events | C1 (quest 7938 absent) | same |
| 9 | dm-dmfquest | _events | C2 (7938 rewarded) | same |
| 10 | (retired) dm-patrol-* | -- | R6, G6, I9 are U: the C++ patrol code is idle on the shipped data | -- |
| 11 | dm-rhahkzor | Rhahkzor | R1, R2 | same |
| 12 | dm-sneed | Sneed | N1-N4 | same |
| 13 | dm-gilnid | Gilnid | G1, G2 | same |
| 14 | dm-vancleef | VanCleef | V1-V5, V7 (one card, four HP steps) | either world |
| 15 | dm-cookie | Cookie | K1-K3 | either world |
| 16 | dm-greenskin | Greenskin | no script: fights, says nothing; the same on both worlds | either world |
| 17 | dm-voss | JaredVoss | J1, J2 | either world |
| 18 | dm-harvester | Harvester | H1, H2 | either world |

Count: 12 twin pairs (24 cards) + 5 single cards (VanCleef, Cookie, Greenskin, Voss, Harvester) = **29 cards** (the three dm-patrol-* pairs are retired,
row 10; dm-ironlever* came back). dm-dmfchest* is split into two cards (C1, C2: the quest is a card setup, so one card cannot hold both), the door cards are separate
from the boss-fight cards (a door card kills the boss with a FALLBACK `.damage`; a boss card reads the boss's mechanics). Not expressed: D2 (a failed Stomp), D3 as a tight bound,
D4 / S17, S18, S20, V6, I8, P5 (class U in the rows above). Greenskin has no AI (no row, no class): one card on either world.

**Where the rows twin waits for the rows fix (the package dm-pilot-rows), one line per gap:**

| D | Card / clause | What the C++ does | What the rows lacked | the rows fix |
|---|---|---|---|---|
| D1 | dm-smite S3 | silent at aggro (boss_mr_smite.cpp:82-107) | 64601 yells 1149 (rows:30) | D1: the package drops 64601 and its script 16777201 |
| D8 | dm-ironclad I4/I5 | script_texts -1036000/-1036001 | broadcast 1148/1149 | none needed for the card (common substrings; words differ only) |
| D9 | dm-ironlever I6 | cannon after the lever still raises both alarms (inst:176-194) | the package fixes it (event_scripts 3600101) | D9 |
| D10 | dm-ironclad I2 | lever on an open door returns true, nothing toggles (dm:30-40) | the button itself toggles (GameObject.cpp:1502-1513) | D10 |
| D11 | dm-door-sneed N6 | door stays NO_INTERACT until Sneed dies (inst:153-154) | requirement names the Shredder's spawn; Sneed has none | D11 (engine cannot require a summoned creature) |
| D12 | the three door cards, eyes | no cursor | a refused click | D12 (eyes only) |
| D13 | dm-door-rhahk R5, dm-door-sneed N8, dm-door-gilnid G5 | OnCreatureDeath opens the door (inst:104-125) | death rules 64402 / 64301 / 176302 **absent in the lab rows** | D13 (creature_ai_events + creature_ai_scripts OPEN_DOOR, as y6-door proved on t1_world) |
| D14 | dm-dmfchest C1 | chest invisible until a player with quest 7938 COMPLETE enters; from then visible to everyone in the instance, a second player without the quest too -- per instance, not per player (inst:156-159, :168-172; GameObject.cpp:1258-1261) | the old rows spawned it for all | D14: gameobject_spawn_state 18927 keeps it unspawned, map_player_script spawns it for the instance on such an entry -- the C++'s own per-instance shape |
| D15 | dm-gunpowder P3 | second click blocked for the instance (dm:56-74) | unique-temp blocks only while the first Overseer lives | D15 |
| D16 | dm-gunpowder P2 | arrival-driven walk | fixed 0 / 11 / 17 s | D16 (eyes only) |
| D17 | dm-gunpowder P4 | use consumed, no loot window | use goes on to the chest branch | D17 |
| D18 | (dm-patrol-*, retired: U) | the C++ patrol code (inst:213-301) is idle on the shipped data | no map-36 spawn has respawn 43199/43201/43202 (d6_world: 300/18000/604800 only) | no difference on the shipped data; to the owner by name |

The Opus agent that drafts D1-D17 owns the d6 package (`Claude outputs\d6-wip\dm-pilot-rows\`) and the generator change (trt worktree `../trt-dmrows`); this sheet only names the
gaps. D18 is the patrols gap added by the cards (D1-D17 are the numbering of the table in section 1.8).


## 6. Open SELECTs (the lab, read-only)

1. i3 and i2: `SELECT * FROM creature_ai_events WHERE id IN (64402, 64301, 176302);`
2. i3 and i2: `SELECT * FROM creature_ai_scripts WHERE id IN (64402, 64301, 176302) ORDER BY id, delay, priority;`
3. i3 and i2: `SELECT * FROM creature_ai_events WHERE creature_id = 643;`
4. i2: `SELECT entry, data2 FROM gameobject_template WHERE entry = 16398;`
5. i2: `SELECT entry, ai_name, script_name FROM creature_template WHERE entry = 646; SELECT id, event_type FROM creature_ai_events WHERE creature_id = 646;`
6. i3 and i2 (answered by the audit, no run needed): `SELECT guid, id, spawntimesecsmin, spawntimesecsmax FROM creature WHERE map = 36 AND (spawntimesecsmin IN (43199, 43201, 43202) OR spawntimesecsmax IN (43199, 43201, 43202));` -- the core SQL at a93dd40ab and trt's live fixture carry **no** such spawn (the markers are respawn delays, not guids); the live worlds may hold some, which the overlay of the patrol cards then only repeats.
7. i3 and i2: `SELECT guid, position_x, position_y, position_z FROM gameobject WHERE map = 36 AND id = 144111;`
8. i3 and i2: `SELECT guid, map, position_x, position_y, position_z FROM gameobject WHERE id = 180024;`
9. i3: `SELECT entry, auras, ai_name, script_name FROM creature_template WHERE entry = 646;`
10. i3 and i2: `SELECT entry, male_text, chat_type, sound_id FROM broadcast_text WHERE entry IN (1148, 1149, 1344, 1345);`
11. i2: `SELECT entry, content_default, sound, type FROM script_texts WHERE entry IN (-1036000, -1036001);`
12. i3 and i2: `SELECT * FROM creature_spells WHERE entry IN (6390, 6420, 6430, 6440, 6450, 17630);`
13. i3 and i2: `SELECT entry, spell_list_id FROM creature_template WHERE entry IN (639, 642, 643, 644, 645, 646, 1763);`
14. i3 and i2: `SELECT * FROM gameobject_requirement WHERE guid IN (30533, 26182, 26183, 26185);`
15. i3 and i2: `SELECT * FROM gameobject_scripts WHERE id IN (26188, 26192, 26197, 26205, 26206) ORDER BY id, delay;`
16. i2: `SELECT COUNT(*) FROM conditions WHERE condition_entry IN (3600101, 3600102); SELECT COUNT(*) FROM generic_scripts WHERE id IN (16777201, 16777202, 3600101); SELECT COUNT(*) FROM event_scripts WHERE id = 3600101;` (all 0 expected)
17. i3: `SELECT guid, spawntimesecsmin, spawntimesecsmax FROM gameobject WHERE guid = 26203; SELECT COUNT(*) FROM event_scripts WHERE id = 619;`
18. i3 and i2: `SELECT entry, flags FROM gameobject_template WHERE entry IN (13965, 16397, 17153, 101833);`

Row count: M 48, E 13, U 11 (72 rows). U now: S17, S18, S20, V6, I8, P5, I1, I6 (lever unreachable behind the shut door), R6, G6, I9 (patrol code idle on the shipped data). Also not expressed as a tight bound: D2 (a failed Stomp) and D3 (the weapon change timing is read as a window, not the fixed 2.5 s + walk + 3 s + 1 s).

## 7. Built-card notes (the review of 2026-10-31)

- **Walk-in (retired by 2026-11-01).** The cards no longer walk in (stages A-C: a boss of the route killed, his door waited
  for): a card ports to its place, past a shut door too, as marked setup (section 8). The only played lead-in is dm-smite's stage D, the
  powder and the cannon (only powder -> cannon -> Smite fight). Jared Voss and the Harvester are ported to as before.
- **Guid brackets.** Factory Door `[0xf11000368d007745]`, Sneed's `[0xf110004301006649]`, Gilnid's `[0xf110004301006646]`, the Iron Clad Door
  `[0xf11000400d007746]`, the chest `[0xf11002bf380049ef]`; the third Heavy Door `[0xf110004301006647]` is forbidden to move in every door card.
- **Never-seen wire forms: the first run proves the form.** `go~ 16397 state 1 -> 2 [guid]` (the cannon blows the door) and the chest cards' `[guid]`
  lines (`go+`); the chest cards no longer depend on `go-`. No probe run was made.
- **Chest.** With `.gm off` both modes look the same: C1 has no wire line of the chest, C2 has it. The C++ shows the chest to everyone once one entrant
  has 7938 COMPLETE; the package's map_player_script and `quests_rewarded` (status 1 = COMPLETE) match that for a party of one.
- **World proof** (one card per mechanic, no C++ twin, no clean SQL). The world the lab runs a card on names
  the mode: a C++ world loads mod-deadmines, a rows world does not. dm-smite's Setup also reads `.npc aiinfo` at Mr. Smite
  (mod_deadmines or CreatureEventAI); no other card reads a world proof (the doors' NO_INTERACT is the door
  cards' R3/R4, N5-N7, G3/G4, read by each on its own door). A C++ world may carry the as_rows state: under the loaded module it adds nothing (dm_cards.py, ONE CARD PER
  MECHANIC).

## 8. One mechanic, one card (2026-11-01)

The rule: a mechanic is judged in ONE card. A card's Setup brings the world to the state its subject needs by the shortest
means (a new instance, a `.go` port past a shut door too, a GM kill or a GM state set), each marked `# FALLBACK, setup`, and
re-proves no other card's mechanic; its premises name only what its own subject depends on (dm_cards.py `fresh=`: the
first-look keys of NEW_INSTANCE; every card's premise of a new instance is the unbind's answer). A door, a lever, an alarm is
judged in its own card and nowhere else; the open door's picture is taken only by the door cards and
dm-ironclad. No card needs an earlier boss dead: a boss's death sets his door and the patrol timers only
(instance_deadmines.cpp:104-131; the patrols are idle on the shipped data, D18); the cannon, the powder, the lever, the
alarm, Mr. Smite and the ship's bosses read no boss-death state (deadmines.cpp:30-74, instance_deadmines.cpp:176-203), and the
rows' instance slots 10 and 11 are the cannon's and the powder's own (generic 3600101/3600102). So no GM kill was kept as
setup and no GM state command is needed. dm-smite plays the agreed shape: the powder, the cannon, the fight (only
powder -> cannon -> Smite fight); its one premise on that lead-in is Smite's alarm after the shot, the alarms themselves
are dm-ironclad's.

| Mechanic | The one card | Setup in place of the walk-in (all FALLBACK, setup) | Premises of a new instance |
|---|---|---|---|
| S2-S15, S21 (Mr. Smite's fight) | dm-smite | entrance; `.go object 26203` (powder chest), the loot and the run to the cannon played, the cannon shot; `.go xyz 5.7 -766.5 10.8 36` (the deck) | the Iron Clad Door shut; Smite's alarm 2 after the shot |
| P1-P4, P6, P7 (the gunpowder, the Overseer) | dm-gunpowder | entrance; `.go object 26203` | unbind only |
| I2-I5, I7, I10 (the cannon blows the Iron Clad Door, the alarms once, the lever on the blown door) | dm-ironclad | entrance; `.go object 26203`, the powder run; `.go object 26206` | the Iron Clad Door shut |
| I1, I6 (the lever first, then the cannon's alarms) | dm-ironlever | entrance; `.go object 26206`, `.go object 26203` | the Iron Clad Door shut |
| R3-R5 (the Factory Door) | dm-door-rhahk | entrance; `.go object 30533`, `.go creature 79168` | the Factory Door shut, Rhahk'Zor at full health |
| N5-N8 (Sneed's Heavy Door) | dm-door-sneed | entrance; `.go object 26185`, `.go creature 79223` (was: Rhahk'Zor killed, the Factory Door waited for) | Sneed's door shut |
| G3-G5 (Gilnid's Heavy Door) | dm-door-gilnid | entrance; `.go object 26182`, `.go creature 79206` (was: stages A, B) | Gilnid's door shut |
| the third Heavy Door 26183 never moves (`with_door3`) | dm-door-rhahk, -sneed, -gilnid (one clause per step, each on its own window) | -- | -- |
| C1 (the chest hidden without 7938) | dm-dmfchest | entrance as a player | unbind only (the door premises dropped) |
| C2 (the chest visible for the instance with 7938) | dm-dmfquest | entrance as a player | unbind only |
| R1, R2 | dm-rhahkzor | entrance; `.go creature 79168` | Rhahk'Zor at full health |
| N1-N4 | dm-sneed | entrance; `.go creature 79223` (was: stage A; Sneed's door view after his kill dropped, N8 is dm-door-sneed's) | unbind only |
| G1, G2 | dm-gilnid | entrance; `.go creature 79206` (was: stages A, B) | unbind only |
| V1-V5, V7 | dm-vancleef | `.go creature 79336` (was: stages A-D) | unbind only |
| K1-K3 | dm-cookie | `.go creature 79344` (was: stages A-D) | unbind only |
| Greenskin has no script | dm-greenskin | `.go creature 79333` (was: stages A-D) | unbind only |
| J1, J2 | dm-voss | `.go creature 2582921` | unbind only |
| H1, H2 | dm-harvester | `.go creature 2582924` | unbind only |
| S1 (world proof: the mode) | dm-smite's Setup (`.npc aiinfo`) | -- | -- |
| S16, S19 (eyes), S17, S18, S20, V6, I8, P5, R6, G6, I9 (U) | none, as before 288 | -- | -- |

Checked after the cuts: every mechanic that had a card keeps exactly one. What the cuts removed was re-proof only: the
walk-in's door waits and door pictures (R5/N8/G5's subject, judged by the door cards), the Factory Door's `.gobject info`
premise at the entrance in nine cards (R3/R4's subject), the four door and Rhahk'Zor first-look premises in cards whose
subject needs none of them, dm-smite's `alarm_once` step (I4/I5 `max = 1` in dm-ironclad) and its powder premise (P6 in
dm-gunpowder), and dm-sneed's door view after Sneed's kill (N8).
