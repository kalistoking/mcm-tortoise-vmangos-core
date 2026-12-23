# Shadowfang Keep (map 33): the audit sheet

Opus 5.5, 2026-11-01 (board SFK1 box 1). Same structure as `test-cases/Blackfathom-Deeps/SHEET.md`,
`test-cases/Razorfen-Kraul/SHEET.md` and the Wailing Caverns sheet (`tc/wc-cards` f7c3c7fc3). The sheet behind `sfk_cards.py` (not
written yet: section 5.1 is its spec). Row ids (P1, RE2, FE10 ...) are cited in the quotes of the generated cards; D-numbers are the
parity differences of section 1.13. It covers the whole dungeon: every boss (the Turtle-custom Prelate Ironmane and the event boss Sever
included), every instance event (the prisoners and the courtyard door, Arugal's intro and his appearance at Fenrus, the voidwalkers and the
Sorcerer's Gate, Nandos and his pack, Arugal's Door, the spawn-on-death patrols, the state after a load), every scripted NPC, object and
areatrigger on map 33.

Read-only research: no run and no DB read; every fact only a world can answer is an open SELECT in section 6. Sources, all read in this
worktree (core `tc/sfk-cards`, base e7bd4ebdb):

- **C++** = `modules/mod-shadowfang-keep/src/`: `inst` = `instance_shadowfang_keep.cpp` (441 lines, `instance_shadowfang_keep`, an
  instance script only: the module has no creature or gameobject AI), the loader `mod_shadowfang_keep_loader.cpp` (22; one start-up line,
  "[mod-shadowfang-keep] Shadowfang Keep's scripts registered from the module", or "disabled by mod-shadowfang-keep.Enable -- no script
  registered"). Everything sits in `namespace mod_shadowfang_keep`.
- **rows** = d6 `fork/trt/d6-dynamic-windows` head 0bb1ff29b, read with `git -C <wow>\source\tw-dm-284 show`:
  `sql/d6/shadowfang_keep_as_rows.sql` (85 lines, cited `rows:<line>`). trt generator `scripts/tier2/shadowfang_keep.py`.
- **Same on both sides** (no module line, no as_rows line): core `sql/base/tw_world_*.sql` (`creature`, `creature_template`,
  `creature_ai_events` / `_scripts`, `creature_spells`, `creature_groups`, `creature_linking`, `creature_movement_special`,
  `creature_movement_scripts`, `generic_scripts`, `gossip_*`, `gameobject`, `gameobject_scripts`, `pool_*`, `areatrigger_*`,
  `broadcast_text`, `spell_target_position`) plus `sql/database_updates/world` (the `creature_template` refresh in
  `20260510092659_world.sql` sets the HP used below; no other update touches a map-33 script). Cited `base:<table> <id>`. The lab worlds
  may be ahead of the dump (section 6).
- **Old cards** = `Shadowfang-Keep/_events/{a32,a32i3}` and the trt flat copies (read; section 2).

World convention: ONE card per mechanic, the same file run twice by the lab, on a
C++ world (mod-shadowfang-keep loaded; i1, i2) and on a rows world (the module not loaded, the as_rows applied; i3, w1). The world picks
the mode; the card neither cleans nor switches it: no `module load/unload` line, no clean/restore SQL, no `.reload`, no `[env] d6` pin,
no `c` twin. The C++ is the reference: both runs expect the C++ behaviour; a red rows run beside a green C++ run is a rows defect
(section 8.4), never worked around in a card. A premise failure is "nelze posoudit", not red.

**No in-card world proof.** The module owns no creature, so `.npc aiinfo` answers the same on both worlds (every Shadowfang unit runs its
base EventAI or none on both); the only thing it owns is the map's instance data. The reads that differ by world are D1 / D3 (slots 6
and 7), which no card reads. So no card carries a world proof: the run's world is the lab's dispatch, and every card's clauses expect
the same value on both worlds. (If the maintainer wants one anyway: `.debug instancedata 7` after the first voidwalker's death answers 0 on
a C++ world and 1 on a rows world, inside sfk-fenrus only.)

Classes: **M** measurable (wire / chat / trt.log / Lua / GM read, a value a clause can hold), **E** eyes (a shot a person judges),
**U** unobservable (the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or
"none" and why.

## 1. Inventory

### 1.1 Units (map 33, base dump: 180 spawns)

HP is the refreshed `creature_template.health_max` (update 20260510092659; open SELECT 2). AI: `EventAI` = `ai_name`, `list` =
`spell_list_id`. No unit has a module `script_name`.

| Unit | Entry | Spawn guid | Position | HP | AI |
|---|---|---|---|---|---|
| Rethilgore | 3914 | 16242 | -252.1 2123.1 81.2 | 3494 | EventAI 391402-391404, list 39140 |
| Sorcerer Ashcrombe | 3850 | 16262 | -240.9 2122.6 81.3 | | faction 12, npc flags 3, gossip 21213; EventAI 385001 (flee at 15 %); waypoints `creature_movement_special` 3850 points 1-12 |
| Deathstalker Adamant | 3849 | 16261 | -243.7 2113.7 81.3 | | faction 68, npc flags 1, gossip 302; no EventAI; waypoints 3849 points 1-30 |
| Arugal (the intro) | 10000 | 1246262 | -222.2 2149.4 81.0 | | spawn flags 64 (not visible), spawn time 18000; EventAI 1000000 (base), 1000001 (rows) |
| Deathstalker Vincent | 4444 | 16260 | -219.3 2147.7 81.0 | 584 | faction 714, npc flags 2 (ends quest 1098); EventAI 444401-444407 (base), 444408 (rows) |
| Razorclaw the Butcher | 3886 | 16253 | -202.6 2258.0 76.3 | 3432 | EventAI 388601 |
| Baron Silverlaine | 3887 | 16254 | -275.3 2297.3 76.2 | 4920 | list 38870 |
| Commander Springvale | 4278 | 16256 | -222.6 2259.4 102.8 | 4803 | EventAI 427801-427803; group leader of 16293 (Wailing Guardsman, 5.5 yd) and 16299 (Haunted Servitor, 5.1 yd), flags 2 |
| Odo the Blindwatcher | 4279 | 16257 | -236.7 2146.1 100.1 | 5208 | EventAI 427901-427904; group leader of 16258 (Blood Seeker) and 16259 (Vile Bat), both about 26 yd off, flags 2 |
| Deathsworn Captain | 3872 | 99291, **pool 1601** (30 %) against the Tormented Officer 134517 (70 %) on the same spot | -192.0 2124.5 97.4 | | EventAI 387201, list 38720, waypoints (movement 2) |
| Fenrus the Devourer | 4274 | 18714 | -135.6 2168.7 128.8 | 5780 | EventAI 427402-427404, list 42740 |
| Archmage Arugal (summoned at Fenrus) | 4275 | summoned by 427403 | -137.29 2169.59 136.57 | | the boss's entry, made not attackable by generic 427403 |
| Arugal's Voidwalker | 4627 | four, summoned by generic 9536 | -147.059 2163.19 128.696; -155.352 2172.78 128.448; -148.869 2180.86 128.448; -140.203 2175.26 128.448 | 774-832 | EventAI 462701-462704 (base) + the 462704 steps (rows) |
| Wolf Master Nandos | 3927 | 16237 | -120.7 2162.0 155.8 | 6036 | EventAI 392701-392708; group leader (flags 64) of 16238 Lupine Horror (-118.7 2173.4), 16239 Bleak Worg (-127.6 2153.3), 16240 Slavering Worg (-139.4 2182.9), 16241 Wolfguard Worg (-149.2 2163.2) |
| Archmage Arugal | 4275 | 16255 | -76.8 2152.4 155.8 | 7441 | EventAI 427501-427510, list 42750 |
| Sever | 14682 | 2349, game event 81 only | -225.1 2303.4 94.7 | 7486 | EventAI 1468202, list 146820 |
| Prelate Ironmane (Turtle) | 61969 | 2582940 | -224.8 2390.8 97.6 | 5089 | faction 67, template aura 9617; EventAI 2200056-2200057, list 180307 |
| Spectral Cleric (Turtle) | 61970 | 9 spawns (2583246 at 18.6 yd and 2583002 at 21.4 yd from Ironmane) | | | list 180308 |
| Other trash | 2529, 3851, 3853-3855, 3857, 3859, 3861-3866, 3868, 3873, 3875, 3877, 5058, 2110, 4075 | | | | section 1.12 |

### 1.2 Objects and areatriggers

All three doors are type 0, flags 34 (locked, no despawn), `data2` (autoclose) 0, spawn state 1 (closed). With autoclose 0 a door
opened by `UseDoorOrButton` never closes by itself: `GameObject::Update` resets a door only while `GetAutoCloseTime()` is not 0
(`src/game/Objects/GameObject.cpp:657-658`), whatever reset delay the opener passed (`GameObject.cpp:1493-1506`).

| What | Entry | Guid / position | Script |
|---|---|---|---|
| Courtyard Door | 18895 | 20835, -242.6 2159.1 90.6 | C++ `inst:197-209,299-309`; rows `rows:45-55,82`; base removes it at the prisoner's +11 s (P7) |
| Sorcerer's Gate | 18972 | 33785, -129.0 2166.2 129.2 | C++ `inst:180-189,210-220`; rows `rows:63-73,83` |
| Arugal's Lair (Arugal's Door) | 18971 | 33241, -118.1 2161.9 155.7 | C++ `inst:221-231,320-330`; rows `rows:57-61,84` |
| Cell Doors | 18934 / 18936 / 18935 | 32445 (Adamant's), 33219 (Ashcrombe's), 32446 (empty) | opened by the levers (X3) |
| Levers (type 1, autoclose 0) | 18900, 18901, 101811, 101812, 18899 | 32442 (-252.7 2114.2 82.8) -> cell 32445; 34006 (-249.2 2123.1) -> cell 33219; 32444 (-245.6 2132.3) -> cell 32446; 32443 (-236.3 2164.0 91.2) -> Courtyard Door 20835; 32480 (-113.8 2165.1 157.9) -> Arugal's Door 33241 | `base:gameobject_scripts` command 11 (15 / 15 / 120 / 15 / 120 s; the doors stay open, autoclose 0) |
| Arugal's Focus | 18973 (type 10, autoclose 3 s) | 32447 | activated by generic 427403 (FE6); the C++ names it but never uses it |
| Chests 75293 / 75295 / 75298, The Book of Ur 36738, Jordan's Hammer 91138, Melenas's Belongings 2010856 (Turtle), campfires, food | | | none (X4) |
| Areatrigger 145 (map 0, -229.49 1576.35 78.9, r 7) -> map 33 (-228.191 2111.41 76.89); 194 (map 33, -230.953 2105.06 79.8, r 5) -> map 0 (-233.0 1567.5 76.9); 2406-2411 (jump exits) -> map 0 | | | `areatrigger_teleport` only (X1) |
| Areatriggers 254 (-236.5 2202.4 97.3), 255 (-223.4 2102.0 97.4), 256 (-189.0 2145.7 97.4) | | | `areatrigger_template` only: nothing bound (X2) |
| `map_template` 33 | | | `script_name` `instance_shadowfang_keep` (kept by the as_rows; loaded = the C++ instance, unloaded = the generic store, AC7) |

### 1.3 The way in and the outside point

Every card: `.go xyz -229 1569 77 0` (outside on map 0, 7.4 yd from areatrigger 145: the old a32's point), `.instance unbind 33` from
there, then `.go creature <guid>` into a new instance (FALLBACK: the walk through the keep is not what any card tests). sfk-reload walks
out through areatrigger 194 and in through 145 (a player's way, section 5.1).

## 1.4 The prisoners and the courtyard door ("P")

Base data on both worlds: gossip menus 21213 (Ashcrombe, text 798) and 302 (Adamant, text 799), each with option 1 "Please unlock the
courtyard door." (broadcast 2802) under condition 3704 (slot 2 = 3: Rethilgore dead). The option runs `base:gossip_scripts` 21213 / 302,
the walk `creature_movement_special` 3850 / 3849, the point scripts `base:creature_movement_scripts` 385012 (Ashcrombe's point 12) and
384911 (Adamant's point 11). The C++ opens the door in `SetData(TYPE_FREE_NPC, DONE)` (`inst:299-309`, `DoUseDoorOrButton`); the rows add
a command 11 on 20835 after the slot write at the same second (`rows:45-55`, priority 1 after the priority-0 write; scripts load ordered
by delay and priority, `src/game/ScriptMgr.cpp:352`).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| P1 | before Rethilgore dies, the prisoner's gossip has no "Please unlock the courtyard door." | condition 3704 (base) | the same | Lua: `GossipFrame` open, `GetGossipOptions()` has no `unlock the courtyard`; `GetGossipText()` read for the premise | M | = | sfk-prisoners |
| P2 | after his death the option shows | the same | the same | Lua: options hold `unlock the courtyard` | M | = | sfk-prisoners |
| P3 | choosing it: the prisoner loses his gossip flag, gets unit flags 768 (immune), says 1331 "Follow me and I'll open the courtyard door for you." (Ashcrombe) / 1320 "Free from this wretched cell at last! Let me show you to the courtyard...." (Adamant) and starts his walk | `base:gossip_scripts` 21213 / 302 priorities 0-3 | the same | chat `Follow me and I'll open the courtyard door` / Adamant's 1320 in its garbled Orcish form (9.4), within 4 s of the choice mark | M | = | sfk-prisoners |
| P4 | the walk ends at the door: Ashcrombe at point 12 (-241.13 2154.56 90.624), Adamant at point 11 (-239.651 2155.98 90.624, waits 12 s) | `creature_movement_special` 3850 / 3849 | the same | wire `move 3850` / `move 3849` after the choice; the point line (below) as the arrival mark | M | = | sfk-prisoners |
| P5 | at the door: Ashcrombe says 1332 "I have just the spell to get this door open..." and casts Ashcrombe's Unlock 6421; Adamant emote 69, says 1321 "You are indeed courageous...", emote 1322 "%s fumbles with the rusty lock on the courtyard door." | `base:creature_movement_scripts` 385012 / 384911 at 0 s | the same | chat `I have just the spell` + wire `start 6421 by 3850` / chat `fumbles with the rusty lock` | M | = | sfk-prisoners |
| P6 | the door opens at +5 s (Ashcrombe, with 1334 "There it is! Wide open...") / +6 s (Adamant, with 1323 "There we go!"), and slot 1 = 3 | base slot write + `SetData` -> `DoUseDoorOrButton(20835)` (`inst:299-309`) | base slot write + command 11 on 20835 (`rows:45-55`) | `.gobject info 20835` `GO State: 1` before the arrival line, `GO State: 0` from line+2 to line+9; `.debug instancedata 1` -> `Instance data 1 = 3` | M | = | sfk-prisoners |
| P7 | +10 / +11 s: Ashcrombe casts Teleport 6422, the door is removed (command 41) at +11, "%s vanishes." (1343) and his despawn at +12; Adamant says 1324 "Good luck with Arugal. I must hurry back to Hadrec now.", runs, the door is removed at +11, he walks on to point 30 and despawns (384930) | `base:creature_movement_scripts` 385012 / 384911 / 384930 | the same | chat `vanishes` / Adamant's 1324 in its garbled Orcish form (9.4); a shot of the empty doorway at +14 (E); `.gobject info 20835` at +14 read as a guess (section 7) | M (+E) | = | sfk-prisoners |
| P8 | one prisoner per instance: the choice also strips the other prisoner's gossip flag (within 50 yd) | `base:gossip_scripts` 21213 / 302 priority 4 | the same | Lua: a click on the other prisoner opens no `GossipFrame` | M | = | sfk-prisoners |
| P9 | the door already open by lever 32443 when the prisoner arrives | `DoUseDoorOrButton` toggles it shut (`src/game/AI/ScriptedInstance.cpp:14-33`) until the removal at +11 | command 11 skips an open door (`src/game/Maps/ScriptCommands.cpp:627`) | the lever stands 7.9 yd inside the courtyard, behind the closed door | U (unreachable before the door opens) | D4 | none |

## 1.5 Rethilgore (3914), "RE"

Base EventAI on both worlds; his slot 2 goes to the C++ `SetData` (stored, `inst:310-314`) or to the generic store.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RE1 | aggro: slot 2 = 1 | `base:creature_ai_scripts` 391402 -> `SetData` | -> generic store | `.debug instancedata 2` -> `Instance data 2 = 1` | M | = | sfk-rethilgore |
| RE2 | Soul Drain 7295 on the victim, first after 1-14 s, then every 14-36 s | list 39140 | the same | wire `start 7295 by 3914` within 16 s of the pull | M | = | sfk-rethilgore |
| RE3 | death: slot 2 = 3 | 391403 | the same | `Instance data 2 = 3` | M | = | sfk-rethilgore |
| RE4 | death: Adamant says 1328 "About time someone killed the wretch.", Ashcrombe 4 s later 1329 "For once I agree with you... scum." | `base:generic_scripts` 391403 | the same | chat both within 8 s of the death mark, in that order (Adamant's 1328 in its garbled Orcish form, 9.4) | M | = | sfk-rethilgore |
| RE5 | evade: slot 2 = 2 | 391404 | the same | needs an evade | U (a card cannot leash a boss) | = | none |

## 1.6 Arugal's intro and Deathstalker Vincent ("IN")

The intro Arugal 10000 spawns invisible (spawn flags 64) and runs `base:generic_scripts` 10000 from his spawned event 1000000 while
slot 5 is not 3 (condition 3705, flags 1). In a new instance he spawns as the grid around the entrance loads, so the intro starts as
One enters.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| IN1 | 0 s: slot 5 = 3 | generic 10000 command 37 -> `SetData(TYPE_INTRO)` (saved on DONE, `inst:338-350`) | -> generic store | `.debug instancedata 5` -> `Instance data 5 = 3` | M | = | sfk-intro |
| IN2 | +3 s: says 1456 "I have changed my mind loyal servants, you do not need to bring the prisoner all the way to my study..." | generic 10000 | the same | chat `I have changed my mind loyal servants` | M | = | sfk-intro |
| IN3 | +4 s: casts 10418 (his spawn-in) | generic 10000 | the same | wire `start 10418 by 10000` or `spell 10418 by 10000` | M | = | sfk-intro |
| IN4 | +8 s: says 5680 "Vincent! You and your pathetic ilk will find no more success..." and points | generic 10000 | the same | chat `You and your pathetic ilk` | M | = | sfk-intro |
| IN5 | +13 s: says 5681 "If you will not serve my Master with your sword and knowledge of his enemies..." and talks | generic 10000 | the same | chat `If you will not serve my Master` | M | = | sfk-intro |
| IN6 | +17 s: laughs (emote 11) | generic 10000 | the same | shot | E | = | sfk-intro |
| IN7 | +20 s: Vincent (within 20 yd) lies down dead (stand state 7) and Arugal says 5682 "Your moldering remains will serve ME..." | generic 10000 | the same | chat `Your moldering remains will serve ME`; Vincent's stand by shot | M (+E) | = | sfk-intro |
| IN8 | +25 s: Dimensional Portal 6700 | generic 10000 | the same | wire `start 6700 by 10000` or `spell 6700 by 10000` | M | = | sfk-intro |

Vincent's own EventAI (444401-444407: stands up and fights unkillable, plays dead at 1 % with "Arrrgh!" 1458, back to dead on reaching
home) is base on both worlds: T11.

## 1.7 Fenrus, Arugal's appearance, the voidwalkers and the Sorcerer's Gate ("FE")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| FE1 | aggro: slot 3 = 1 | `base:creature_ai_scripts` 427402 -> `SetData` (`inst:315-319`) | -> generic store | `Instance data 3 = 1` | M | = | sfk-fenrus |
| FE2 | Toxic Saliva 7125 (target type 4), first after 2-7 s, then every 23-49 s | list 42740 | the same | wire `start 7125 by 4274` within 9 s of the pull | M | = | sfk-fenrus |
| FE3 | death: slot 3 = 3 | 427403 | the same | `Instance data 3 = 3` | M | = | sfk-fenrus |
| FE4 | death: Archmage Arugal 4275 appears above at -137.29 2169.59 136.57 for 14 s and yells 1435 "Who dares interfere with the Sons of Arugal?" | 427403 command 10 + `base:generic_scripts` 427403 | the same | chat `Who dares interfere with the Sons of Arugal` within 4 s of the death mark; wire `seen 4275` | M | = | sfk-fenrus |
| FE5 | he cannot be attacked (unit flags 898 set) | generic 427403 | the same | Lua after `TargetByName('Archmage Arugal', true)`: `UnitCanAttack('player','target')` false | M | = | sfk-fenrus |
| FE6 | +2 s Teleport 6422; +8 s Arugal's Focus 32447 activated | generic 427403 | the same | wire `start 6422 by 4275` or `spell 6422 by 4275` within death+1..+5; the focus by shot at +9 | M (+E) | = | sfk-fenrus |
| FE7 | +14 s: four Arugal's Voidwalkers at their four points (despawn after 9000 s) | `base:generic_scripts` 9536 | the same | wire `seen 4627` min 4 within death+20, in the step of the death mark (9.4) | M | = | sfk-fenrus |
| FE8 | a voidwalker heals a friend missing 150 HP within 10 yd with Dark Offering 7154, every 7 s | 462701 | the same | the spell-form GM hit (`.damage 300 1 585`) at one voidwalker, a second unhurt one pulled to One by a 1-HP hit (both must be in combat, 9.4); wire `7154 by 4627 hit on 4627` within 16 s of the wound (instant: no start line) | M | = | sfk-fenrus |
| FE9 | each voidwalker writes slot 6 (1 aggro, 2 evade, 3 death) | `SetData(6)` has no case: ignored, `GetData(6)` 0 (`inst:295-372`) | the generic store keeps it | nothing keys off slot 6 | U (no behaviour; reads differ: D1) | D1 | none |
| FE10 | the fourth voidwalker's death opens the Sorcerer's Gate; the first three do not | `OnCreatureDeath`: count to 4, `DoUseDoorOrButton(33785)` (`inst:180-189`) | 462704: slot 7 + 1 (`rows:63-67`), then command 11 on 33785 under 33005 (slot 7 at least 4, `rows:15-19,69-73`) | `.gobject info 33785` `GO State: 1` after the third death, `GO State: 0` within 4 s of the fourth | M | = | sfk-fenrus |
| FE11 | the counter after the fourth | reset to 0 in memory | slot 7 saved, counts on, no reset | needs a fifth voidwalker; there are four | U | D2, D3 | none |

## 1.8 Wolf Master Nandos, his pack and Arugal's Door ("NA")

Nandos leads group 16237 (flags 64, inform the leader on a member's death; members 16237 himself and 16238-16241). Each member's death
raises his phase (392707); with the four wolves dead (phase 4) his out-of-combat timer 392708 fires (inverse phase mask 15).
`creature_linking` ties 16239 / 16240 / 16241 to 16238 (flags 3, aggro on aggro).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| NA1 | aggro: slot 4 = 1 | 392704 -> `SetData` | -> generic store | `Instance data 4 = 1` | M | = | sfk-nandos |
| NA2 | at 75 % and every 13.7-18.8 s under it: Call Bleak Worg 7487 | 392701 | the same | wire `start 7487 by 3927` within 4 s of the 74 % mark; `seen 3861` | M | = | sfk-nandos |
| NA3 | at 50 %: Call Slavering Worg 7488, every 15.4-21.7 s | 392702 | the same | wire `start 7488 by 3927` within 4 s of the 49 % mark | M | = | sfk-nandos |
| NA4 | at 25 %: Call Lupine Horror 7489, every 19.5-29.5 s | 392703 | the same | wire `start 7489 by 3927` within 4 s of the 24 % mark | M | = | sfk-nandos |
| NA5 | the four wolves dead, Nandos out of combat: he yells 2086 "I can't believe it! You've destroyed my pack... Now face my wrath!" and runs to -171 2182.22 151.9 | 392707, 392708 | the same | chat `You've destroyed my pack` within 6 s of the fourth death; wire `move 3927 run` toward -171.0 2182.2 | M | = | sfk-nandos |
| NA6 | not after three | the phase is 3 | the same | chat forbid of `destroyed my pack` from the third death to the fourth (a `.gps` inside) | M | = | sfk-nandos |
| NA7 | death: slot 4 = 3 | 392705 | the same | `Instance data 4 = 3` | M | = | sfk-nandos |
| NA8 | death: Arugal's Door 33241 opens | `SetData(TYPE_NANDOS, DONE)` -> `DoUseDoorOrButton` (`inst:320-330`) | 392705 command 11 on 33241 after the slot write (`rows:57-61`) | `.gobject info 33241` `GO State: 1` before, `GO State: 0` from death+2 to death+10 (a32's read) | M | = | sfk-nandos |
| NA9 | evade: slot 4 = 2 and phase 0 | 392706 | the same | needs an evade | U (a card cannot leash a boss) | = | none |
| NA10 | the door already open by lever 32480 when Nandos dies | toggled shut | stays open | the lever stands on Arugal's side of the door (x -113.8 against the door's -118.1; an assumption from the positions) | U (unreachable before the door opens) | D4 | none |

## 1.9 Archmage Arugal (4275), "AR"

Base EventAI and list 42750 on both worlds. Shadow Port targets: 7136 -> -85.767 2150.22 155.607, 7586 -> -105.88 2154.87 156.445,
7587 -> -102.933 2124.29 155.648 (`spell_target_position`). The three ports run only while none of their auras holds (condition 3710,
type -1 AND of 3708 / 3709, flags 2: open SELECT 1) and not in phase 2 (inverse mask 4).

| # | Mechanic | Base row | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| AR1 | aggro: yells 6115 "You, too, shall serve!" | 427501 | chat within 3 s of the pull | M | = | sfk-arugal |
| AR2 | a player killed: yells 6116 "Another falls!" | 427502 | needs One killed | U (One fights under `.god on`; a card does not let One die) | = | none |
| AR3 | Void Bolt 7588: every 1 s while the victim is out of melee (cast flags 128), every 5-7 s in melee (cast flags 64) | list 42750 | wire `start 7588 by 4275` min 4 in 6 s with One at 15 yd; min 1 max 3 in 12 s with One in melee | M | = | sfk-arugal |
| AR4 | melee on below 10 yd, off at 10-60 yd | 427503 / 427504 | melee swings | U (wire.log omits melee) | = | none |
| AR5 | Arugal's Curse 7621 (target type 4), first after 10-15 s, then every 15-20 s; its spell script yells 6535 "Release your rage!" | list 42750, spell script 7621 | U: a charm (MOD_CHARM, base points 39 + 1): the core refuses it with one unit on his threat list (`Creature.cpp:3881-3883`) and on a target above level 40 (`Spell.cpp:6691-6692`); the lab's One is alone and level 60 (9.3) | U | = | none |
| AR6 | Thundershock 7803 (80 %), every 15 s | list 42750 | wire `start 7803 by 4275` within 54 s of the melee hop, One hopped back beside him after each port (three or four tries) | M | = | sfk-arugal |
| AR7 | Shadow Port 7586 at 22 s, 7587 at 34 s (+ phase 1), 7136 at 48 s; every 40 s | 427505-427507 | wire `start 7586 by 4275` in pull+20..+26; `start 7587 by 4275` in pull+32..+38 | M | = | sfk-arugal |
| AR8 | phase 1 and 7587's aura gone: 7586 again, phase 0 | 427511 (event 23: 7587's root up, phase 1; sfk-rows-2) + 427508 (event 27, every 5 s: the root gone, triggered 7586, phase 0) | with s = `start 7587 by 4275`: `aura+ 4275 7587` within 2 s of s; `spell 7586 by 4275` in s+9..s+13 (7586 is triggered, no `start` line); forbid `spell 7586 by 4275` in s..s+9. Green only after the sfk-rows-2 base update (427507 / 427511) is applied; before it 7587 is replaced at s+0 on every world (base data, 9.3) | M | = | sfk-arugal |
| AR9 | mana under 20 %: phase 2, no more ports | 427509 | needs a long mana drain | U (minutes of Void Bolts; no GM line in this spec sets a creature's mana) | = | none |
| AR10 | evade: phase 0 | 427510 | needs an evade | U | = | none |

## 1.10 The other bosses (base rows only; one card each, world any)

| # | Mechanic | Base row | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| RA1 | Razorclaw: Butcher Drain 7485 on the victim while within 5 yd, every 2.8-9.7 s | 388601 (event 9, flags 13) | wire `start 7485 by 3886` within 10 s of the pull, min 2 in 20 s | U (a mana drain, never cast on a warrior One: section 9) | = | none (sfk-razorclaw dropped) |
| BA1 | Baron Silverlaine: Veil of Shadow 7068 on the victim, first after 1 s, then every 22-35 s | list 38870 | wire `start 7068 by 3887` within 4 s of the pull, a second within 37 s | M | = | sfk-baron |
| BA2 | his death reveals the hidden Wolfguard patrol (3854 with respawn 7201) 6 s later, faction 17 | C++ only: `inst:151-157,235-264` | no spawn on map 33 has respawn 7201 (base `creature`: 18000, 604800, 300, 120 only); the generator leaves it out (`shadowfang_keep.py` docstring) | U (no such spawn; nothing to show on either world) | D7 | none |
| SP1 | Springvale: Holy Light 1026 on a friend missing 800 HP within 40 yd, every 12.5-22.3 s | 427801 | `.damage 1000` at the Wailing Guardsman 16293; wire `start 1026 by 4278` within 6 s | M | = | sfk-springvale |
| SP2 | Holy Light on himself at 80 %, every 7.5-15.3 s | 427802 | wire `start 1026 by 4278` within 4 s of the 75 % mark | M | = | sfk-springvale |
| SP3 | Divine Protection 498 at 25 % | 427803 | `.list auras` at him on every tick of the 25 % HP loop: `id: 498 eff: 0 type: ` between its start and the kill; no `start 498` before it | M | = | sfk-springvale |
| SP4 | his group (16293, 16299) joins the pull (flags 2) | `creature_groups` | wire `seen 3877 hp` and `seen 3875 hp` change after the pull (premise) | M | = | sfk-springvale |
| SP5 | his death reveals the patrol with respawn 7202 | C++ only: `inst:159-163,266-292` | no spawn has respawn 7202 | U (as BA2) | D7 | none |
| SP6 | Hammer of Justice 5588 in his template spells | none: no list, no event | | U (never cast) | = | none |
| OD1 | Odo: call for help 30 yd at aggro; his group (16258 Blood Seeker, 16259 Vile Bat, 26 yd off) joins (flags 2) | 427901, `creature_groups` | wire `seen 3868 hp` / `seen 3866 hp` after the pull | M | = | sfk-odo |
| OD2 | Howling Rage 7481 at 85-51 % (once) | 427902 | `.list auras`: `id: 7481 eff: 0 type: ` within 4 s of the 80 % mark | M | = | sfk-odo |
| OD3 | Howling Rage 7483 at 50-26 % | 427903 | `id: 7483 eff: 0 type: ` within 4 s of the 45 % mark | M | = | sfk-odo |
| OD4 | Howling Rage 7484 at 25 % | 427904 | `id: 7484 eff: 0 type: ` within 4 s of the 22 % mark | M | = | sfk-odo |
| DC1 | the Deathsworn Captain spawns in 30 % of instances (pool 1601, against the Tormented Officer 134517) | `pool_creature` 1601 | Lua `captain=pooled` or `captain=summoned` (the Halmgar landing) | M | = | sfk-captain |
| DC2 | Battle Stance 7165 at the first combat tick | 387201 (event 0, no timer) | `.list auras`: `id: 7165 eff: 0 type: ` within 4 s of the pull | M | = | sfk-captain |
| DC3 | Cleave 15584, first after 4-5 s, then every 8-18 s | list 38720 | wire `start 15584 by 3872` in pull+3..+7 | M | = | sfk-captain |
| DC4 | Hamstring 9080, first after 6-7 s, then every 14-33 s | list 38720 | wire `start 9080 by 3872` in pull+5..+9 | M | = | sfk-captain |
| DC5 | his patrol path | `creature` movement 2 | | U (a path, no parity line; the summoned fallback stands) | = | none |
| SV1 | Sever spawns only in game event 81 ("Scourge Invasion - Boss in instance activation", start 0, phase 3: never started on its own) | `game_event_creature` | `.npc summon 14682` (FALLBACK, the Halmgar precedent), Lua `sever=summoned` (premise) | M | = | sfk-sever |
| SV2 | Intimidating Roar 16508, first after 20-25 s, then every 20-30 s | list 146820 | wire `start 16508 by 14682` in pull+19..+26 | M | = | sfk-sever |
| SV3 | Diseased Spit 17745, first after 2-5 s, then every 10-15 s | list 146820 | wire `start 17745 by 14682` within 6 s | M | = | sfk-sever |
| SV4 | Berserking 20554 at 30 % | 1468202 | `.list auras`: `id: 20554 eff: 0 type: ` within 4 s of the 25 % mark | M | = | sfk-sever |
| PI1 | Prelate Ironmane: aura 9617 from his template | `creature_template` / `creature_addon` | `.list auras`: `id: 9617 ` before the pull | M | = | sfk-ironmane |
| PI2 | aggro: sound 60448 and says 30241 "What, you come for confession?" | 2200056 | chat within 3 s of the pull | M | = | sfk-ironmane |
| PI3 | Curse of Agony 11711 (target type 4), every 9-14 s | list 180307 | wire `start 11711 by 61969` within 15 s | M | = | sfk-ironmane |
| PI4 | Smite 6060, first after 2 s, then every 5-8 s | list 180307 | wire `start 6060 by 61969` within 4 s, min 2 in 12 s | M | = | sfk-ironmane |
| PI5 | Drain Mana 6226, first after 5 s, then every 14-17 s (on a mana user) | list 180307 | wire `start 6226 by 61969` within 8 s, if One has mana (section 7) | U (as RA1: section 9) | = | none |
| PI6 | death: sound 60447 and says 30242 "Free... At last..." | 2200057 | chat within 3 s of the death mark | M | = | sfk-ironmane |

## 1.11 The state after a load ("L")

The C++ saves on every `SetData(..., DONE)` all six types (`inst:338-350`); its `Load` reads them back (`inst:379-423`). The generic store
(module not loaded) saves on every write; the as_rows had no `instance_data_slot` rows for map 33 (the lab’s SELECT: 0), so no slot was reset
on load. **sfk-rows** (trt d5d89140, d6 de753fce6; applied on every world 2026-11-01) adds 7 rows for map 33: slots 1-5 SAVE_ON_DONE (0x10), slot 6 SAVE_ON_DONE
+ TRANSIENT (0x14), slot 7 TRANSIENT (0x4), none RESET_IN_PROGRESS (the lab’s SELECT before the apply: 0 rows). What
the state shows on a new map: `OnObjectCreate` / `OnCreatureCreate` (C++) against `gameobject_spawn_state` and the spawned events 1000001
/ 444408 (rows).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | slot 1 = 3: the Courtyard Door spawns open | `inst:197-209` (`SetGoState(GO_STATE_ACTIVE)`) | `gameobject_spawn_state` 20835 under 532001 (`rows:82`) | `.gobject info 20835` `GO State: 0` after the re-entry | M | = | sfk-reload |
| L2 | slot 3 = 3: the Sorcerer's Gate spawns open (the voidwalkers are not needed again) | `inst:210-220` | 33785 under 532003 (`rows:83`) | `.gobject info 33785` `GO State: 0` | M | = | sfk-reload |
| L3 | slot 4 = 3: Arugal's Door spawns open | `inst:221-231` | 33241 under 33003 (`rows:84`) | `.gobject info 33241` `GO State: 0` | M | = | sfk-reload |
| L4 | slot 5 = 3: the intro Arugal is not seen | `inst:112-121` (spawned, `VISIBILITY_OFF`) | 1000001 despawns him (`rows:30-42`); **sfk-rows (D5): hides him, SET_VISIBILITY 0, no despawn** | Lua at -222.2 2149.4: `TargetByName('Arugal', true)` finds none | U (spawn flag 64 hides him from a non-GM One on every map: the read cannot fail, section 9) | D5 | none |
| L5 | slot 5 = 3: Vincent lies dead | `inst:122-133` (`SetStandState(UNIT_STAND_STATE_DEAD)`) | 444408 command 28 7 (`rows:30-42`) | shot | E | = | sfk-reload |
| L6 | slot 5 = 3: no intro again | condition 3705 (base) | the same | chat forbid `I have changed my mind` from the re-entry for 30 s (a `.gps` inside) | M | = | sfk-reload |
| L7 | IN_PROGRESS after a load | kept: the reset loop `for (uint32 i : m_auiEncounter)` copies each value and changes the copy (`inst:414-419`), a no-op | kept: no RESET_IN_PROGRESS in the 7 `instance_data_slot` rows (sfk-rows; 0 rows before it) | nothing keys off a 1 or 2 here | U (the same on both; a C++ slip, section 8.3) | D6 | none |

## 1.12 Trash, objects and areatriggers (no card)

The same base rows on both worlds, no module line: a card would compare a world with itself (the module-parity rule asks no trash card,
WC 1.11, RFK X1, BFD T1-T5). The class says what a card could read; "none" says why there is none.

| # | What | Source | Class | Card |
|---|---|---|---|---|
| T1 | Shadowfang Whitescalp 3851: Frost Armor 12544 out of combat (385101, 30 min) and when missing (385102) | base | M | none (trash) |
| T2 | Shadowfang Wolfguard 3854: Summon Wolfguard Worg 7107 at the first combat tick (385401), Dark Restore 7106 (385402) | base | M | none (trash) |
| T3 | Shadowfang Darksoul 3855: Immunity: Shadow 7743 on spawn, evade and aggro (385503-385505) | base | M | none (trash) |
| T4 | Shadowfang Ragetooth 3859: Wild Rage 7072 at 35 % (385901) | base | M | none (trash) |
| T5 | Vile Bat 3866: call for help 30 yd at aggro (386601) | base | M | none (trash; Odo's bat is read as a unit by sfk-odo) |
| T6 | Tormented Officer 3873: Forsaken Skills 7054 (387301) | base | M | none (trash) |
| T7 | Wolfguard Worg 5058: flees at 15 % (505801) | base | M | none (trash) |
| T8 | spell lists only: Son of Arugal 2529 (7124), Shadowfang Moonwalker 3853 (7121), Darksoul 38550 list (970, 8140), Glutton 3857 (7122), Bleak Worg 3861 (7127), Lupine Horror 3863 (7132), Fel Steed 3864 / Shadow Charger 3865 (7139), Vile Bat 3866 (7145, 6713), Blood Seeker 3868 (7140), Haunted Servitor 3875 (7057), Wailing Guardsman 3877 (7074) | base | M | none (trash) |
| T9 | Slavering Worg 3862, Black Rat 2110, Rat 4075: no AI, no list | base | U (no mechanic) | none |
| T10 | Spectral Cleric 61970 (Turtle, 9 spawns, stand states 5 / 6): Smite 1004 (list 180308) | Turtle data | M | none (trash; the two near Ironmane die first in sfk-ironmane) |
| T11 | Deathstalker Vincent 4444: stands and fights unkillable (444401), plays dead at 1 % with "Arrrgh!" (444402), dead again at home (444403-444407); ends quest 1098 | base | M | none (no module line; his intro stand is IN7, his load stand L5) |
| T12 | Nandos's pack linking (16239 / 16240 / 16241 to 16238, flags 3) | `creature_linking` | M | none (base; sfk-nandos kills the pack as setup) |
| T13 | Fel Steed / Shadow Charger pools 3301-3303 (30 % / 70 %) | `pool_creature` | M | none (trash) |
| X1 | areatriggers 145 (entrance), 194 (exit), 2406-2411 (jump exits) | `areatrigger_teleport` | M | none (core teleport, the same on both worlds; sfk-reload walks 194 and 145 as its way out and in) |
| X2 | areatriggers 254, 255, 256 | `areatrigger_template` only | U (nothing bound) | none |
| X3 | the five levers and three cell doors (section 1.2) | `base:gameobject_scripts` 32442, 34006, 32444, 32443, 32480 | M | none (base; sfk-prisoners pulls the cell lever of its prisoner as a player would, not read) |
| X4 | chests 75293 / 75295 / 75298, The Book of Ur 36738, Jordan's Hammer 91138, Melenas's Belongings 2010856, campfires, food | base `gameobject` | U (no script) | none |
| X5 | map 33 `instance_hook_script`, `scripted_areatrigger`, `areatrigger_scripts` | none in base; the as_rows adds none | U | none |

## 1.13 Parity differences (D)

C++ is the reference; a D is a rows detail the rows cannot say or a defect for the rows package, never worked around in a card.

| D | What differs | C++ | Rows | Seen by |
|---|---|---|---|---|
| D1 | slot 6 (the voidwalkers' aggro / evade / death) | `SetData(6)` ignored, `GetData(6)` 0 (`inst:295-372`) | the generic store's value live; **after a load 0 on both sides** (sfk-rows: slot 6 TRANSIENT) | nothing: a live read difference only, no card reads slot 6 (FE9) |
| D2 | the voidwalker counter | in memory, reset to 0 at 4 (`inst:180-189`) | **sfk-rows: slot 7 TRANSIENT (0 after a load); 462704 p1 counts; p2-p5 run under condition 329125 (slot 7 = 4 exactly): the gate opens and p5 sets 7 = 0, as the C++ does.** Before sfk-rows: slot 7 saved, at least 4, no reset (`rows:15-19,63-73`) | FE10 on both; FE11 stays U (needs a fifth voidwalker) |
| D3 | `.debug instancedata 7` | 0 always | the count live (sfk-rows: 0 after a load and after the fourth death) | a live read difference, not a mechanic: no card reads slot 7 |
| D4 | how a door opens | `DoUseDoorOrButton` toggles (an open door closes, `ScriptedInstance.cpp:14-33`) | **sfk-rows: RESET (87) p1, OPEN (11) p2, CLOSE (12) p3 on the door guid, as `DoUseDoorOrButton` does (courtyard door 20835, Arugal's door 33241, Sorcerer's gate 33785).** Before it: command 11 opens a closed door only (`ScriptCommands.cpp:627`) | P6, FE10, NA8 on both; P9 and NA10 stay U (the levers stand behind their doors) |
| D5 | the intro Arugal after a load | spawned, `VISIBILITY_OFF` | **sfk-rows: hidden, SET_VISIBILITY 0, not despawned; Vincent dead at creation only; both rules SPAWNED param1 1.** Before it: despawned (command 18) | L4 reads the client view (no target), equal on both; a GM `.npc` read would differ before sfk-rows, not read |
| D6 | when the state is saved | on DONE only (`inst:338-350`): a later 1 or 2 is not saved | **sfk-rows: `instance_data_slot` rows for map 33 (slots 1-5 SAVE_ON_DONE, 6 SAVE_ON_DONE + TRANSIENT, 7 TRANSIENT; none RESET_IN_PROGRESS).** Before it: on every write | equal after sfk-rows; before it a `.debug instancedata` after a load can differ for a slot left at 1 or 2; no mechanic keys off it (L7) |
| D7 | the hidden patrols (respawn 7201 / 7202) | code in `OnCreatureCreate` / `Update` (`inst:151-163,235-293`) | none | nothing: no spawn on map 33 uses those respawn times (BA2, SP5) |

**sfk-rows (trt d5d89140, the README at `Claude outputs/d6-wip/sfk-rows/`) is the rows package that closes D1-D6 as above** (D7 stays C++,
NOT EXPRESSIBLE). Its new or changed steps carry condition 43001 ("D-guard"): they run in rows mode only; on a C++ map the rules fire
but the steps do nothing. It is **applied** (d6 de753fce6, 230 2026-11-01: the rows on i3 and w1, the C++ restore on i1, i2 and w2, the
worlds restarted); the cards that read D2, D4, D5 or D6 (sfk-prisoners, sfk-rethilgore, sfk-intro, sfk-fenrus, sfk-nandos,
sfk-reload) name in their headers what it changes. The freeze update 20261030181418 is the line's old SFK as_rows and conflicts with the package. The package's GO review (Opus)
is pending.

Equal by construction (no D): the prisoners' door opening (P6: the C++ in `SetData`, the rows by the RESET/OPEN/CLOSE steps one
priority later), the Sorcerer's Gate at the fourth voidwalker (FE10), Arugal's Door at Nandos's death (NA8), the three doors after a
load (L1-L3), Vincent after a load (L5). The old rows' command 11 passed a 3 s reset (`ScriptCommands.cpp:630`) where the C++ passes
none, but with autoclose 0 neither door closes again (`GameObject.cpp:657-658`).

## 1.14 Under the loaded module (what the as_rows state adds on a C++ world)

The as_rows keeps every `script_name`; no Shadowfang unit has a module class, so every EventAI row runs on both worlds; the generic
instance store exists only without an instance script, so on a C++ world every slot write and read goes to the C++ `SetData` /
`GetData`. **With sfk-rows (applied, d6 de753fce6) the package is gated like the Wailing Caverns one**: every new or changed step carries
condition 43001 "no instance script", so on a C++ world the rules fire and the steps do nothing. Before sfk-rows nothing was gated.

| Rows the package writes | Acts on a C++ world that carries them? | Why |
|---|---|---|
| 385012 / 384911 the door steps on 20835 (sfk-rows: RESET / OPEN / CLOSE; before: command 11) | no (sfk-rows); runs, skips (before) | sfk-rows: condition 43001 is false with a C++ script. Before: the base slot write one priority earlier made the C++ open the door; command 11 finds it not ready and returns (`ScriptCommands.cpp:627`) |
| 392705 the door steps on 33241 | no (sfk-rows); runs, skips (before) | the same: `SetData(TYPE_NANDOS, DONE)` opened the door first |
| 462704 the count in slot 7 and the gate under 329125 (sfk-rows; before: 33005) | no effect | `SetData(7)` has no case; `GetData(7)` is 0; sfk-rows also gates the steps |
| 1000001: the intro Arugal hidden once slot 5 = 3 (sfk-rows; before: despawned, D5) | no (sfk-rows); **yes, in addition (before)** | 10000 runs EventAI on both worlds and `GetData(5)` answers 3: before sfk-rows the C++ world despawned him as well as hid him; the client saw no difference |
| 444408: Vincent dead at creation (sfk-rows: SPAWNED param1 1 only) | no (sfk-rows); the same state twice (before) | `OnCreatureCreate` and the spawned event both set stand state 7 |
| `gameobject_spawn_state` 20835 / 33785 / 33241 | yes, the same state twice | the conditions read `GetData(1/3/4)` from the C++; `OnObjectCreate` sets `GO_STATE_ACTIVE` directly (no toggle), so the two writers agree |
| `instance_data_slot` rows for map 33 (sfk-rows, 7 rows) | the table is read only by the generic store | no generic store on a C++ map: no effect |
| conditions 532001, 532003, 33003, 33004 (`INSERT IGNORE`, `rows:22-28`) | as written by whichever package came first | resolved (section 6, point 1): identical on i1/i2/i3/w1 |

Verdict: a C++ world may carry the package. With sfk-rows it adds nothing there (every changed step is gated off); before it, the only
addition was D5, which no client read shows.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Replaced by |
|---|---|---|---|
| a32 (`_events`) | Krok 1 (module unloaded) and Krok 2 (loaded): Nandos killed by `.damage 30000`, `.gobject info 33241` `GO State: 1` before and `GO State: 0` at nandos+2..+10, forbid_err | yes for NA8, but a two-mode card: it unloads and loads the module inside the card, which the one-card rule forbids; its comment says "Nandos has no yells in the rows", true of his death but not of NA5 (yell 2086 when the pack dies) | sfk-nandos (NA8 with a32's door read; NA1-NA7), sfk-reload (L3) |
| a32i3 (`_events`) | a32's Krok 1 without the module lines, for i3 | yes for NA8 on a rows world only: a world twin | sfk-nandos |
| b132 (`_general/_tool`, trt flat `b132.toml`) | Server Control's load / unload button, with mod-shadowfang-keep as its subject | yes, a tool card, not a Shadowfang mechanic | kept; it toggles the module, so it never runs beside an sfk-* card on the same world (the lab's parallel check) |

a32 and a32i3 are removed (section 8.2). The trt flat copies `Claude outputs/karty/test/a32.toml` and `a32i3.toml` become obsolete with
them, and `MAP.tsv` / `INDEX.md` lose their two lines when the builder regenerates them.

## 3. Gap classes (every E and U line)

- **E** (eyes): IN6 (the laugh), L5 (Vincent dead after a load); the E parts of P7 (the doorway after the removal), IN7 (Vincent's
  stand), FE6 (the Focus).
- **U** (unobservable), each with its reason in its row: P9 / NA10 / D4 (a lever behind its door), RE5, NA9, AR10 (an evade; a card
  cannot leash a boss), AR5 (a charm the core refuses: one attacker, target above level 40), AR2 (One under god never dies), AR4 (wire.log omits melee), AR9 (mana), FE9 / D1 and FE11 / D2 (no behaviour, no
  fifth voidwalker), BA2, SP5 / D7 (no patrol spawn), SP6 (never cast), DC5 (a path), L7 / D6 (equal), T9, X2, X4, X5 (nothing bound).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), `.god on` in the setup (the fights are read, not survived). GM only for the setup and
for reads (`.gm on/off`, `.god on`, `.instance unbind 33`, `.go creature|xyz`, `.damage`, `.debug instancedata`, `.gobject info`,
`.list auras`, `.npc summon`, `.combatstop`), each marked `# FALLBACK`. A pull is One at `.gm off` 2 yd from the
unit. The prisoners talk to their own side only (Ashcrombe faction 12 Stormwind, Adamant faction 68 Undercity): sfk-prisoners frees
Ashcrombe as One, sfk-prisoners-adamant frees Adamant as Orko, each with no change of faction. No bot.

Lead faction (rule of 2026-11-10, card-format.md): the lead follows the faction of the content.
- sfk-prisoners: Lead faction: One (Human, Alliance), because Ashcrombe is faction 12 (Stormwind) and talks to the Alliance.
- sfk-prisoners-adamant: Lead faction: Orko (Orc Warrior, Horde, alone), because Deathstalker Adamant 3849 is faction 68 (Undercity)
  and talks to the Horde; his Orcish lines are plain to an Orc.
- every other card of this sheet: Lead faction: One, because the keep is neutral (the bosses and the trash are hostile to both sides) and
  the card reads no faction-gated NPC or quest.

## 5. Card plan (15 cards, the whole of Shadowfang Keep)

| Card | Group | World | Steps | Measures | Est |
|---|---|---|---|---|---|
| sfk-prisoners | `_events` | both | Setup; Before; Ashcrombe | P1-P8 (Ashcrombe) | 280 s |
| sfk-prisoners-adamant | `_events` | both | Setup; Adamant | P3-P8 (Adamant) | 200 s |
| sfk-rethilgore | `Rethilgore` | both | Setup; Fight | RE1-RE4 | 100 s |
| sfk-intro | `_events` | both | Setup; Intro | IN1-IN8 | 90 s |
| sfk-fenrus | `Fenrus` | both | Setup; Fight; Arugal; Voidwalkers | FE1-FE8, FE10 | 170 s |
| sfk-nandos | `Nandos` | both | Setup; Pack; Fight; Door | NA1-NA8 | 220 s |
| sfk-reload | `_events` | both | Setup; Out; In; Doors; Control | L1-L6 | 170 s (+ the wait) |
| sfk-arugal | `Arugal` | any | Setup; Range; Melee | AR1, AR3, AR6-AR8 | 130 s |
| ~~sfk-razorclaw~~ | `Razorclaw` | any | Fight | RA1 | dropped by the review (section 9) |
| sfk-baron | `Baron` | any | Fight | BA1 | 80 s |
| sfk-springvale | `Springvale` | any | Fight | SP1-SP4 | 110 s |
| sfk-odo | `Odo` | any | Fight | OD1-OD4 | 110 s |
| sfk-captain | `Captain` | any | Setup (pool landing); Fight | DC1-DC4 | 110 s |
| sfk-sever | `Sever` | any | Setup (summon); Fight | SV1-SV4 | 100 s |
| sfk-ironmane | `Ironmane` | any | Setup; Fight | PI1-PI6 | 90 s |

"both" = a card whose rows differ between the worlds (the instance's slots, its doors, its reactions); "any" = no module line and no
slot read. The lab runs every card on a C++ and a rows world either way.

### 5.1 Card spec for `sfk_cards.py`

Write `test-cases/Shadowfang-Keep/sfk_cards.py` on the pattern of `Razorfen-Kraul/rfk_cards.py` (its `setup_step`, `gm_pick`,
`pick_alive`, `E` / `F` clause helpers, `mark`, `say`, `w`, `until`, `shot`, `clear_target`), `Blackfathom-Deeps/bfd_cards.py`
(`gated_dmg`, `click(guid)` = `{"click": {"object": guid}}`, `reload_steps` with its `RELOAD_*` constants and `state()` control step)
and the Wailing Caverns generator (its pooled landing and the four-spot table idiom). `OUTSIDE = ".go xyz -229 1569 77 0"`, the unbind
`.instance unbind 33`. Each card's `[card]`: `dungeon = "Shadowfang Keep"`, `suites = ["Shadowfang Keep"]`, `covers =
["modules/mod-shadowfang-keep/"]`, `depends` = core module, `rows:Shadowfang Keep`, `trt:crates/trt/`; `[env] party = ["One"]`, `group =
false`. Quotes cite the row ids (`P6: ...`). Czech `card_text` like the RFK cards. Every chat forbid has a chat line inside its window (a
`.gps`); every window is bounded by marks, not by long `within`s. Every NPC aura is a `.list auras` read in the form `id: <spell> eff: 0
type: `. Premises are `premise=True` ("nelze posoudit" when they fail). Every kill is an `until` on `UnitName('target')` first (a Lua
`.damage` hits the old selection), a GM kill of a boss the card does not fight is marked FALLBACK. No world proof (header).

**sfk-prisoners** (P1-P8), timeout 600
- Setup: out, unbind, `.go creature 16262`, the Whitescalps 3483 / 18313 / 3480 and the Bleak Worgs 13352 / 13353 / 3478 by the cells
  die to GM kills (FALLBACK), `.combatstop One` (RFK round 2: far chasers), `trtwatch()`. Lua `side=<UnitFactionGroup('player')>`.
- "Before": walk to 3 yd of Ashcrombe 16262 (One's side's prisoner; Adamant is Orko's, in sfk-prisoners-adamant), `.gm off`,
  `{ click = <guid> }`, Lua `g0 text=<GetGossipText()> options=<GetGossipOptions()>`, close. Checks: E `g0 text=` lua (premise); F `unlock the courtyard` lua after the mark (P1).
- Rethilgore dies: `.go creature 16242`, gated GM kill (mark `r`), `.debug instancedata 2` at r+2. Premise: E `Instance data 2 = 3`.
- "Ashcrombe" (instance 1): walk to 2 yd of lever 34006 (-249.2 2123.1), `{ click = 34006 }` object (X3, a player's way to the cell),
  walk to 3 yd of 16262 (RFK round 2: into reach before the click), click him, Lua `g1 options=...`, `SelectGossipOption(<index of
  unlock the courtyard>)` (mark `ch`), `FollowUnit` him (re-select, hop `.go xyz -238 2152 91 33` when 28 yd behind, FALLBACK),
  `.gobject info 20835` every 2 s from ch+5 (marks `g<n>`), until chat `I have just the spell` (mark `pt`), `.gobject info 20835` at
  pt+1, `.debug instancedata 1` at pt+7, `.gobject info 20835` at pt+8, shot `doorway` at pt+14, `.gobject info 20835` at pt+14 (mark
  `rm`), then click Adamant 16261: Lua `g2 gossip=open|none`. Checks: E `unlock the courtyard` in `g1` (P2); E `Follow me and I'll open
  the courtyard door` after `ch` within 4 (P3); E `move 3850` wire after `ch` within 10 (P4); E `start 6421 by 3850` wire after `pt`
  within 3 (P5); E `GO State: 1` after `pt` within 2 (P6, premise: shut before); E `There it is! Wide open` after `pt` within 7 (P6); E
  `GO State: 0` after `pt`+2 within 7 (P6); E `Instance data 1 = 3` (P6); E `vanishes` after `pt` within 14 (P7); E `g2 gossip=none`
  (P8).

**sfk-prisoners-adamant** (P3-P8 for Adamant, Orko alone, no change of faction), timeout 410
- Setup as sfk-prisoners (with the Horde side premise); "Adamant": Rethilgore's kill, lever 32442 (-252.7 2114.2), the same reads with
  `Free from this wretched cell at last` (P3), `move 3849` (P4), the arrival line `fumbles with the rusty lock` (mark `pt2`, P5), `There
  we go!` within 8 of `pt2` and `GO State: 0` from pt2+3 to pt2+10 (P6), `Good luck with Arugal` within 12 of `pt2` (P7); P8 at
  Ashcrombe.

**sfk-rethilgore** (RE1-RE4): out, unbind, `.go creature 16242`; the Whitescalps and Bleak Worgs within 15 yd die to GM kills first
(FALLBACK), `.combatstop One`. Pull (mark `p`), `.debug instancedata 2` at p+2, hold 16 s, gated kill (3494 HP; mark `d`), `.debug
instancedata 2` at d+2, hold 8 s, `.gps` at d+7. Checks: RE1 `Instance data 2 = 1`; RE2 `start 7295 by 3914` within 16 of `p`; RE3
`Instance data 2 = 3`; RE4 `About time someone killed the wretch` within 3 of `d`, `For once I agree with you` within 8 of `d`.

**sfk-intro** (IN1-IN8): out, unbind, `.go creature 16260` (Vincent's spot, 3.4 yd from the intro Arugal; mark `in` at the port),
`trtwatch()`, hold 30 s, `.debug instancedata 5` at in+5, shots at in+18 (`laugh`) and in+23 (`vincent`). Checks: IN1 `Instance data 5
= 3`; IN2 `I have changed my mind loyal servants` within 8 of `in` (see section 7: the loading screen); IN3 `10418 by 10000` wire within
10; IN4 `You and your pathetic ilk` within 14; IN5 `If you will not serve my Master` within 19; IN7 `Your moldering remains will serve
ME` within 26; IN8 `6700 by 10000` wire within 30.

**sfk-fenrus** (FE1-FE8, FE10)
- Setup: out, unbind, `.go creature 18714`; the Sons of Arugal 16245 / 18710 (18-21 yd) die to GM kills first (FALLBACK), `trtwatch()`.
- "Fight": `.gm off`, pull (mark `p`), `.debug instancedata 3` at p+2, hold 10 s. Checks: FE1 `Instance data 3 = 1`; FE2 `start 7125 by
  4274` within 9 of `p`.
- "Arugal": gated kill (5780 HP, mark `d`), `.debug instancedata 3` at d+1, hold 10 s with Lua at d+4: `TargetByName('Archmage Arugal',
  true)`, `arugal=<UnitExists('target') and (UnitCanAttack('player','target') and 'attackable' or 'not') or 'none'>`, shot `focus` at
  d+9. Checks: FE3 `Instance data 3 = 3`; FE4 `Who dares interfere with the Sons of Arugal` within 4 of `d`, `seen 4275` within 4; FE5
  `arugal=not`; FE6 `6422 by 4275` wire in d+1..d+5.
- "Voidwalkers": hold to d+20 (they come at d+14 and attack One), `.gm on`; `pick_alive('Arugal's Voidwalker')`, `.damage 300` (mark
  `h`), hold 9 s; then kill them one by one (gated `.damage 30000`, marks `v1`..`v4`), `.gobject info 33785` 2 s after `v3` and 2 s
  after `v4`, `.gps` between. Checks: FE7 `seen 4627` min 4 in d+12..d+20; FE8 `start 7154 by 4627` within 9 of `h`; FE10 `GO State: 1`
  after `v3` within 3 and `GO State: 0` after `v4` within 4.

**sfk-nandos** (NA1-NA8)
- Setup: out, unbind, `.go creature 16237`, the Son of Arugal 16245 (17 yd) dies to a GM kill (FALLBACK), `.gobject info 33241` (mark
  `d0`). Premise: E `GO State: 1` after `d0` within 3.
- "Pack": GM on (no aggro on Nandos): kill 16238 (-118.7 2173.4), 16239 (-127.6 2153.3), 16240 (-139.4 2182.9), 16241 (-149.2 2163.2) by
  `.go xyz` beside each and a gated `.damage 30000` (marks `w1`..`w4`), `.gps` between `w3` and `w4`, hold 8 s after `w4`. Checks: NA6 F
  `destroyed my pack` after `w3` before `w4`; NA5 E `You've destroyed my pack` after `w4` within 6, E `move 3927 run` wire after `w4`
  within 8.
- "Fight": `.go xyz -171 2182.2 151.9 33` (his run's end), `.gm off`, pull (mark `p`), `.debug instancedata 4` at p+2; gated `.damage`
  to 74 % (mark `h75`), hold 6 s, to 49 % (`h50`), hold 6 s, to 24 % (`h25`), hold 6 s (the summons attack One; `.god on` holds). Checks:
  NA1 `Instance data 4 = 1`; NA2 `start 7487 by 3927` within 4 of `h75`; NA3 `start 7488 by 3927` within 4 of `h50`; NA4 `start 7489 by
  3927` within 4 of `h25`.
- "Door": `.gobject info 33241` (mark `d1`), the kill (mark `nd`), `.gobject info 33241` at nd+3 and nd+8, `.debug instancedata 4`,
  shot at nd+5 facing the door. Checks: E `GO State: 1` after `d1` within 3 (premise); NA7 `Instance data 4 = 3`; NA8 `GO State: 0` after
  `nd`+2 within 8 (a32's window); forbid_err from `nd`.

**sfk-reload** (L1-L6), on bfd-reload's pattern and its `RELOAD_CONF` text: `NEEDS Instance.UnloadDelay <= 20000` on the world (a lab
conf value 230 sets on one C++ and one rows world, never in a release conf); no lab build, no `.instance unload`.
- Setup: out, unbind, `.go creature 16260` (the intro runs: slot 5 = 3, IN1), hold 30 s; `.debug instancedata 1 3`, `3 3`, `4 3`
  (FALLBACK: the three events have their own cards; the C++ opens the courtyard door and Arugal's Door live, which the load marker
  separates from the load), `.npc summon <a critter entry absent from map 33, e.g. 721 Rabbit; the builder checks the dump>` at the
  landing (the load marker: a summon is not saved), Lua `marker=<present|none>`. Premise: E `marker=present`.
- "Out": `.go xyz -228.2 2111.4 76.9 33` (the entrance, a marked setup move), walk into areatrigger 194 (-230.95 2105.06, r 5); a marked
  `.go xyz -229 1569 77 0` only if he is still inside; wait `RELOAD_WAIT` (30 s) outside.
- "In": walk into areatrigger 145 (-229.49 1576.35, r 7), mark `re` at the arrival on map 33 (FALLBACK port only if not through); hold
  30 s; `.gps` at re+20.
- "Doors": `.go creature 16260`, Lua at the intro spot `arugal=<found|none>` (`TargetByName('Arugal', true)`), shot `vincent`;
  `.gobject info 20835`, `33785`, `33241`. Checks: L6 F `I have changed my mind` after `re` to the step end; L4 E `arugal=none`; L1-L3 E
  `GO State: 0` after each read within 3.
- "Control" (a `state()` step, BFD's): `.go xyz` to the marker spot, Lua `marker=` again. Check: E `marker=none` ("State: nová mapa;
  otherwise cannot judge": the world's UnloadDelay was too long).

**sfk-arugal** (AR1, AR3, AR6-AR8): out, unbind, `.go creature 16255`; the Son of Arugal 18691 (21 yd) dies first (FALLBACK);
`trtwatch()`. "Range": One at 15 yd (`.go xyz -91.8 2152.4 155.8 33`), `.gm off` (mark `p`), then One stands still, hold 12 s. Checks:
AR1 `You, too, shall serve!` within 3 of `p`; AR3 `start 7588 by 4275` min 4 in p+2..p+8 (out of melee). "Melee": One walks to 2 yd
(mark `m`), hold 40 s (to p+52). Checks: AR3 `start 7588 by 4275` max 3 in m+2..m+14; AR6 `start 7803 by 4275` within 17 of `m`;
AR7 `start 7586 by 4275` in p+20..p+26, `start 7587 by 4275` in p+32..p+38; AR8 with s = `start 7587 by 4275`: `aura+ 4275 7587` within
2 of s, `spell 7586 by 4275` in s+9..s+13, forbid `spell 7586 by 4275` in s..s+9 (AR5 is U, 9.3). Kill at
the end (gated).

**sfk-razorclaw** (RA1): `.go creature 16253`; the Black Rat 13355 (2.8 yd) is a critter, the Haunted Servitors 16280 / 16278 (9.5 /
12.7 yd) die first (FALLBACK). Pull `p` in melee, hold 20 s, kill. Check: `start 7485 by 3886` within 10 of `p`, min 2 within 20.

**sfk-baron** (BA1): `.go creature 16254`; the Haunted Servitors 16292 / 16282 (13-17 yd) die first. Pull `p`, hold 38 s, kill. Check:
`start 7068 by 3887` within 4 of `p`, min 2 within 37.

**sfk-springvale** (SP1-SP4): `.go creature 16256`; the Wailing Guardsmen 16294 / 16298 (13-19 yd, not in his group) die first. Pull
`p` (16293 and 16299 join), hold 4 s; `.damage 1000` at 16293 (selected by guid click, mark `g`; its HP is open SELECT 2: the hit must
leave it alive), hold 8 s; gated `.damage` at Springvale to 75 % (`h80`), hold 5 s, to 20 % (`h25`), hold 5 s, `.list auras` at him at
h25+3; kill. Checks: SP4 `seen 3877 hp` and `seen 3875 hp` after `p` within 6 (premise); SP1 `start 1026 by 4278` within 6 of `g`; SP2
`start 1026 by 4278` within 4 of `h80`; SP3 `id: 498 eff: 0 type: ` within 5 of `h25`.

**sfk-odo** (OD1-OD4): `.go creature 16257`. Pull `p`, hold 6 s; gated `.damage` to 80 % (`h85`), `.list auras` at h85+2; to 45 %
(`h50`), `.list auras`; to 22 % (`h25`), `.list auras`; kill. Checks: OD1 `seen 3868 hp` and `seen 3866 hp` after `p` within 8; OD2 `id:
7481 eff: 0 type: `; OD3 `id: 7483 eff: 0 type: `; OD4 `id: 7484 eff: 0 type: ` (each within 4 of its mark).

**sfk-captain** (DC1-DC4): out, unbind, `.go creature 99291`; Lua `TargetByName('Deathsworn Captain', true)`: if absent, the Tormented
Officer 134517 dies to a GM kill and `.npc summon 3872` puts him on the spot (FALLBACK, RFK's Halmgar), Lua `captain=pooled|summoned`.
The Tormented Officers 18189 / 18241 (4.6 / 5.2 yd) and 18183 (13.8 yd) die first. Pull `p`, `.list auras` at p+2, hold 12 s, kill.
Checks: DC1 `captain=` lua (premise); DC2 `id: 7165 eff: 0 type: `; DC3 `start 15584 by 3872` in p+3..p+7; DC4 `start 9080 by 3872` in
p+5..p+9.

**sfk-sever** (SV1-SV4): out, unbind, `.go creature 2349` (his spot; he is absent without event 81), `.npc summon 14682` (FALLBACK), Lua
`sever=summoned`. Pull `p`, hold 27 s, gated `.damage` to 25 % (`h30`), `.list auras` at h30+2, kill. Checks: SV1 `sever=summoned`
(premise); SV3 `start 17745 by 14682` within 6 of `p`; SV2 `start 16508 by 14682` in p+19..p+26; SV4 `id: 20554 eff: 0 type: ` within 4
of `h30`.

**sfk-ironmane** (PI1-PI6): `.go creature 2582940`; the Darksouls 2583227 / 2583228 (13-15 yd) and the Spectral Clerics 2583246 /
2583002 (18-21 yd) die first. `.list auras` at him (mark `a`). Pull `p`, hold 16 s, kill (mark `d`), hold 4 s. Checks: PI1 `id: 9617 `
after `a` within 3; PI2 `What, you come for confession?` within 3 of `p`; PI4 `start 6060 by 61969` within 4 of `p`, min 2 within 12;
PI3 `start 11711 by 61969` within 15 of `p`; PI5 `start 6226 by 61969` within 8 of `p` (only if One uses mana: section 7); PI6 `Free...
At last...` within 3 of `d`.

## 6. Open SELECTs (the lab, read-only)

Answered by the lab on 2026-11-01 (`tortoise-development-maintainer/the port notes): points 1, 4, 8 and 10 on i1, i2, i3
and w1; points 2, 3, 5, 6, 7 and 9 on i2 and i3 only (their results are identical).
Each point below ends in **Resolved** or **Still open**.

1. `conditions` 3704, 3705, 3708, 3709, 3710, 532001, 532003, 33003, 33004, 33005 on i1/i2/i3/w1. 532001, 532003, 33003 and 33004 are
   `INSERT IGNORE` in the as_rows: if another tier-2 package wrote one of those entries first with other values, the rows world's doors
   and Vincent follow that one (a rows defect if so).
   **Resolved.** The ten rows are identical on i1, i2, i3 and w1: 3704 (34, 2, 3), 3705 (34, 5, 3, flags 1), 3708 (1, 7136, 1, flags 1),
   3709 (-1, 3706, 3707), 3710 (-1, 3708, 3709, flags 2), 33003 (34, 4, 3), 33004 (34, 5, 3), 33005 (34, 7, 4, 1), 532001 (34, 1, 3) and
   532003 (34, 3, 3). No tier-2 package wrote another value under the four `INSERT IGNORE` entries: no rows defect (8.4). 33005 is the
   old count gate that sfk-rows replaces with 329125.
2. `creature_template` 3914, 3886, 3887, 4278, 4279, 3872, 4274, 4627, 3927, 4275, 10000, 4444, 3849, 3850, 14682, 61969, 3877, 3875:
   `health_max`, `ai_name`, `script_name`, `spell_list_id`, `faction`, `npc_flags`, `gossip_menu_id` (the gated damage and the
   Guardsman's 1000-HP hit rest on them).
   **Resolved** (i2 = i3). `health_max`: Rethilgore 3494, Razorclaw 3432, Baron 4920, Springvale 4803, Odo 5208, Captain 2495, Fenrus 5780,
   Nandos 6036, Arugal 7441, intro Arugal (10000) 7745, voidwalker 832, Vincent 584, Adamant 1376, Ashcrombe 1168, Sever 7486, Ironmane
   5089, Servitor 1860, Guardsman 2005. `ai_name` EventAI on all bosses, the prisoners, Vincent, the voidwalker and Sever; empty on the
   Baron, the Servitor and the Guardsman. Factions: prisoners 68 (Adamant) and 12 (Ashcrombe), Fenrus 16, Vincent 714, Ironmane 67, Sever
   21, the rest 24. `npc_flags` 1 (Adamant, gossip menu 302) and 3 (Ashcrombe, 21213), 2 for Vincent, 0 elsewhere. The Guardsman's
   2005 HP survives the 1000 hit, so the Holy Light premise (SP1) holds on paper.
3. `pool_creature` / `pool_template` 1601 (the Captain against 134517), 3301-3303, and any pool on 3914, 3886, 3887, 4278, 4279, 4274,
   3927, 4275, 61969.
   **Resolved** (i2 = i3). Pool 1601 (limit 1): the Captain guid 99291 at 30 %, the Officer guid 134517 (creature 3873) at 70 %. Pools
   3301-3303 are the Fel Steed / Shadow Charger pairs (30 / 70). None of the bosses 3914, 3886, 3887, 4278, 4279, 4274, 3927, 4275 or
   61969 sits in a pool.
4. `creature_ai_events` / `creature_ai_scripts` 391402-391404, 392701-392708, 427402-427404, 427501-427510, 427801-427803, 427901-427904,
   462701-462704, 1000000, 1000001, 444401-444408 on the lab worlds; whether i1/i2 carry the as_rows (section 1.14 holds either way).
   **Resolved.** All ids are present on i1, i2, i3 and w1 (47 event rows each): every lab world carries the OLD as_rows, not sfk-rows.
   444408 and 1000001 are gated by 33004; 462704 has three steps. A rows-world run before sfk-rows is applied plays on these (the
   card headers say so).
5. `gameobject_spawn_state` 20835 / 33785 / 33241; `gameobject` 20835 / 33785 / 33241 `state` 1; `gameobject_template` 18895 / 18971 /
   18972 `data2` 0 (autoclose: the "doors stay open" reasoning of 1.13 rests on it).
   **Resolved** (i2 = i3). Spawn states: 20835 under 532001, 33241 under 33003, 33785 under 532003, all `state` 0 (so the door is active
   when the condition holds). `gameobject.state` is 1 for the three guids. `gameobject_template` 18895, 18971 and 18972 are type 0 with
   `data2` 0, so the "doors stay open" reasoning of 1.13 stands.
6. `instance_data_slot` for map 33 (none expected; any row changes L7 / D6).
   **Resolved** (i2, i3): 0 rows, as expected; L7 and D6 stand as written for the old rows. sfk-rows adds 7.
7. `game_event` 81 and `game_event_creature` 2349 (Sever's event; whether a lab world runs it).
   **Resolved in part.** `game_event` 81 is "Scourge Invasion - Boss in instance activation" (length 525600 min, no start or end date);
   `game_event_creature` lists 2349-2354 for it. **Still open:** whether event 81 is active on a lab world at run time was not read;
   sfk-sever does not depend on it, it summons Sever (`.npc summon 14682`).
8. One's race on each lab world (`characters`.`race`): which prisoner is his side's (section 4).
   **Resolved.** One is race 1 (Human, Alliance) on i1, i2, i3, w1 and w2, as every other test character. The first query used the wrong
   database name for w1 and w2 (`w1_characters`) and was re-run on `w1_char` / `w2_char`. One is Alliance on every world, so the
   prisoner of section 4 is the same everywhere.
9. `gossip_menu_option` 21213 / 302 (the option text and its index) and `creature_movement_special` 3849 / 3850 (the point count; the
   point scripts 384911 / 385012).
   **Resolved** (i2). Both menus have option 0 "Please unlock the courtyard door." under condition 3704 (index 0, as the cards click
   it). `creature_movement_special` 3849 has 30 points (point 11 runs script 384911, point 30 runs 384930), 3850 has 12 points (point 12
   runs 385012).
10. Not SQL: `Instance.UnloadDelay` in the worlds' `mangosd.conf` (sfk-reload's need, as bfd-reload).
   **Resolved.** `Instance.UnloadDelay = 20000` on i2 and i3; 1800000 on i1, w1 and w2. sfk-reload therefore runs on i2 or i3 only (its
   header and `[env]` say so).

## 7. Notes for the first runs (guesses, said)

- sfk-intro: the intro starts as the grid loads, which is as One enters; the first line (+3 s) may fall into One's loading screen and
  never reach his chat log. If IN2 alone is red on both worlds, it is the client's load, not the intro: the builder then marks IN2 a
  premise or reads it with a later entry (a second unbind and port after the first instance's 30 s are not a fix: the intro runs once
  per instance).
- `.gobject info 20835` after the door's removal (P7) may answer "not found" or print the DB row with its state; the shot carries P7's
  door part until a run shows the line.
- The Nandos pack killed with GM on: the deaths should still reach his `EVENT_T_GROUP_MEMBER_DIED`; if NA5 never comes on either world,
  the builder kills the pack with GM off instead (One then fights them; Nandos may join: NA5 needs him out of combat, so `.combatstop`
  after the last wolf).
- sfk-arugal: his ports move him 20-30 yd; the "Melee" step re-walks to 2 yd after each `start 758x by 4275` (a `FollowUnit`-like
  `until`). AR8 needs an `aura- 4275 7587` tag; if the wire has none, AR8 reads the second `start 7586` 15-25 s after the `7587`.
- sfk-ironmane's Drain Mana 6226 needs a mana user; One's class is not known here (PI5 a premise then). Review: One is a warrior
  and `Creature::TryToCast` refuses a non-AoE mana drain on him, so PI5 (and RA1) are class U (section 9).
- sfk-springvale: Holy Light on a friend (SP1) needs the Guardsman to lose 800 HP and live; at an unknown `health_max` the hit is 1000
  only as a guess (open SELECT 2).
- sfk-fenrus: the voidwalkers spread 10-14 yd apart at the summon; Dark Offering's 10 yd needs them bunched on One, so `h` comes 6 s
  after they reach him.
- A `creature_ai_*` change on a lab world needs a world restart before the next run (trt `type5-skip-missing` README, 4966d01e).
- Resolved by the lab (section 6): the Guardsman's HP is 2005 (the 1000 hit and the 800 loss fit), so the Springvale note above no longer
  rests on a guess; One's race is 1 on every lab world.
- Still needing a first run (builder, 2026-11-01): IN2 in One's loading screen; AR8's aura line (`aura- 4275 7587` or the second
  `start 7586`); `.gobject info` after the door's removal (P7); whether game event 81 is active (the cards do
  not need it); the first sfk-prisoners Setup on a fresh instance (the lever and prisoner hops).
- sfk-rows is applied on every world (d6 de753fce6, 230 2026-11-01): a rows-mode run of the six cards that read D2, D4, D5
  or D6 plays on the package's rows; a red rows run beside a green C++ run is a defect of the package.

## 8. Coverage check (Opus, 2026-11-01)

Board task SFK1 box 1. An independent inventory of map 33 from the base dump and its updates: every `creature` entry with a script name,
an EventAI, a spell list, a group, a link or a pool; every `gameobject` entry with a type, script or spawn state; `areatrigger_template`,
`areatrigger_teleport`, `scripted_areatrigger`; `map_template`; `game_event_creature`; against the module C++ and the d6 as_rows at
0bb1ff29b.

### 8.1 Every row to its card

| Rows | Card |
|---|---|
| P1-P8 | sfk-prisoners |
| P9 | none (U) |
| RE1-RE4 | sfk-rethilgore |
| RE5 | none (U) |
| IN1-IN8 | sfk-intro |
| FE1-FE8, FE10 | sfk-fenrus |
| FE9, FE11 | none (U) |
| NA1-NA8 | sfk-nandos |
| NA9, NA10 | none (U) |
| AR1, AR3, AR6-AR8 | sfk-arugal |
| AR2, AR4, AR5, AR9, AR10 | none (U) |
| RA1 | none (U since the review, section 9) |
| BA1 | sfk-baron |
| BA2, SP5, SP6 | none (U) |
| SP1-SP4 | sfk-springvale |
| OD1-OD4 | sfk-odo |
| DC1-DC4 | sfk-captain |
| DC5 | none (U) |
| SV1-SV4 | sfk-sever |
| PI1-PI4, PI6 | sfk-ironmane (PI5 U since the review) |
| L1-L3, L5, L6 | sfk-reload (L4 U since the review) |
| L7 | none (U) |
| T1-T13, X1-X5 | none (trash, objects and areatriggers: the same rows on both worlds; section 1.12) |

### 8.2 Verdict per card

| Card | Verdict |
|---|---|
| a32 | remove: a two-mode card (module unload and load inside it); its door read (NA8) moves to sfk-nandos with its nandos+2..+10 window |
| a32i3 | remove: the rows-world twin of a32's Krok 1 |
| b132 | keep: a Server Control tool card; it only borrows the module as a load / unload subject |
| sfk-nandos, sfk-reload | new (rewrites of a32's door under the one-card rule, plus the pack, the summons and the load) |
| sfk-prisoners, sfk-rethilgore, sfk-intro, sfk-fenrus, sfk-arugal, sfk-razorclaw, sfk-baron, sfk-springvale, sfk-odo, sfk-captain, sfk-sever, sfk-ironmane | new (no old card covered them) |

Obsolete in trt with the two: `Claude outputs/karty/test/a32.toml`, `a32i3.toml`.

### 8.3 Facts the check corrected

- The rows open Arugal's Door and the Sorcerer's Gate by command 11, which passes a reset of at least 3 s (`ScriptCommands.cpp:630`); the
  doors still stay open, because their autoclose is 0 and the reset is applied only for a non-zero autoclose (`GameObject.cpp:657-658`).
  Checked here because it looked like a rows defect; it is not one.
- Nandos does yell (NA5, 2086 when his pack is dead and he is out of combat); a32's comment "Nandos has no yells in the rows" holds only
  for his death.
- Before sfk-rows nothing in the as_rows was gated to "no instance script": on a C++ world carrying it, the door rows ran and skipped
  (the door is already open), the slot 7 rows did nothing, and the spawned events acted in addition (D5 only). sfk-rows gates every new
  or changed step with condition 43001 (section 1.14).
- The C++ `Load` never resets IN_PROGRESS: `for (uint32 i : m_auiEncounter)` changes a copy (`inst:414-419`). A C++ slip with no effect
  here (nothing keys off 1 or 2); the rows keep IN_PROGRESS too (sfk-rows: 7 `instance_data_slot` rows, none RESET_IN_PROGRESS; before it: no rows), so the two agree (L7).
- The Baron's and Springvale's patrols (C++ respawn 7201 / 7202) have no spawn in the base dump: the C++ code runs on nothing (D7, as the
  generator's docstring says).
- One prisoner per instance: each gossip script strips the other prisoner's gossip flag (P8).
- Sever is an event boss (game event 81, never started on its own): a card summons him.

### 8.4 Rows defects

None found against the C++ read here. Open, not defects: the four `INSERT IGNORE` conditions (open SELECT 1: a defect only if a lab
world holds other values under those entries); D1-D7 are read differences or C++ code with nothing to act on, each U or unread.

### 8.5 Built (builder, 2026-11-01, `tc/sfk-cards`)

The 14 cards of 5.1 are written by `sfk_cards.py` (it writes the card.toml files and the `MAP.tsv` rows; `--check` says whether they are
up to date). `lint-cards test-cases/Shadowfang-Keep` is clean and `play <id> --dry` says ok for all 14; no card has run yet. a32 and
a32i3 are removed with their MAP and INDEX lines.

| Card | Group | World | Steps |
|---|---|---|---|
| sfk-prisoners | `_events` | both | Setup, Before, Ashcrombe |
| sfk-prisoners-adamant | `_events` | both | Setup, Adamant (Orko) |
| sfk-rethilgore | `Rethilgore` | both | one |
| sfk-intro | `_events` | both | one |
| sfk-fenrus | `Fenrus` | both | Fight, Arugal, Voidwalkers |
| sfk-nandos | `Nandos` | both | Pack, Fight, Door |
| sfk-reload | `_events` | both, i2 or i3 only | Out, In, Doors, then the control step "The load (control)" last |
| sfk-arugal | `Arugal` | any | Range, Melee, Kill |
| sfk-razorclaw, sfk-baron, sfk-springvale, sfk-odo, sfk-captain, sfk-sever, sfk-ironmane | one group each | any | one step each |

Where the build departs from the spec, and why:

- Card text, step names and comments are English (the repo language); the spec's Czech wording is not copied.
- Every Setup opens with the lab proof the lint requires for `lab = false` (`{mark="ai"}`, `.npc aiinfo` on the boss, `wait 2`), and
  every card keeps its `depends`. Intro and reload prove it on Vincent.
- P8 reads `.npc info` (`npcFlags: N.`) for the gossip flag. Each prisoner is freed by a lead of his own side (Ashcrombe by One,
  Adamant by Orko in sfk-prisoners-adamant); no faction is changed by GM.
- The lever and prisoner clicks run with GM off (`gm-target` lint): GM_OFF around the click, then `.gm on` and `.combatstop One`.
- SP4 and OD1 anchor their window on the boss's own `attack start by <entry> on player` line, so a late pull cannot make the forbid
  vacuous; the reload forbid is bounded by the mark `ge` (`window-bound`).
- Sever is reached by `.go xyz` and `.npc summon 14682`; the Captain card kills the Officer if the pool rolled him and then summons
  the Captain (`captain=pooled` or `captain=summoned`). SP2 reads a 24 s window; the intro windows are measured from the `ht` mark.
- The reload control step carries actions (the load of a fourth, unchanged instance) so its checks have a window.
- Not built (class U, as 5.1 says): P9, NA10, FE9, FE11, AR2, AR4, AR9, AR10, RE5, NA9, BA2, SP5, SP6, DC5 and L7. No P7
  `.gobject info` line is asserted (section 7); PI5 and AR8 are guesses, said in the card text.
- Each card that reads D2, D4, D5 or D6 (section 1.13) carried the header note "sfk-rows not applied yet"; since the apply
  (d6 de753fce6) the note names the package as applied and what it changes in that card.

### 8.6 Rules carried in from the BFD, RFK and WC reviews

Not a review of built cards (8.5 lists the build): the lessons of BFD 9.1, RFK 9.1 (rounds 1 and 2) and the WC sheet that this spec
already applies, so the builder does not meet them again.

#### 8.6.1 Where each lesson lands in Shadowfang Keep

| Lesson (source) | In this spec |
|---|---|
| a card tests only its own mechanic (BFD 9.1, RFK review) | every card's checks cite its own rows; Rethilgore's death in sfk-prisoners and the GM-set slots in sfk-reload are setup, read only as premises; sfk-fenrus reads the gate, not Nandos's door |
| a rows premise per mode, accepting either world's line (RFK 9.1: `PetEventAI` beside `CreatureEventAI`) | no SFK unit's AI differs by world, so no card has a mode premise; every premise (`GO State: 1` before, `marker=present`, `captain=`, `sever=`) reads the same line on both worlds |
| NPC auras by GM `.list auras`, the form `id: <spell> eff: 0 type: ` (RFK 9.1) | SP3, OD2-OD4, DC2, SV4, PI1 |
| pool-spawned NPCs made deterministic (RFK Halmgar pool 4702; BFD Lorgus; WC Anacondra) | the Deathsworn Captain, pool 1601: kill the Officer, summon the Captain, `captain=pooled` or `captain=summoned`; Sever (an event, not a pool) by the same summon; no other SFK boss is pooled (open SELECT 3) |
| the player walks into reach before a click (RFK round 2, rfk-ward: `swing refused: range`) | sfk-prisoners walks to 2-3 yd of each lever and prisoner before its click; sfk-springvale clicks the Guardsman from melee |
| `.combatstop One` for far chasers (RFK round 2, rfk-willix) | after the GM kills of the cell-block trash in sfk-prisoners and sfk-rethilgore, before any read that needs One out of combat |
| a `creature_ai_*` update needs a world restart (trt 4966d01e, the type5-skip-missing README) | section 7: a lab world that takes a new EventAI row restarts before the next run |
| a forbid's window holds a chat line (RFK 9.1, H3) | NA6 and L6 have a `.gps` inside |
| windows bounded by marks, not long `within`s (RFK 9.1, Willix) | sfk-prisoners reads between `ch`, `pt` and `rm`; sfk-arugal between `p` and `m` |
| click units and objects by spawn guid (RFK 9.1, keepers) | the prisoners `{ click = 16262 }` / `16261`, the levers `{ click = 34006 }` / `32442` |
| a Lua `.damage` hits the old selection (a44, WC 9.1) | every kill is an `until` on `UnitName('target')` first |
| a load inside a card through the unload delay, with a load marker and a control step (bfd-reload round 2) | sfk-reload: Instance.UnloadDelay <= 20000, the areatriggers out and in, a summoned critter as the marker (no SFK slot changes on a load: L7) |

## 9. Card review (Opus, 2026-11-01, SF1 box 2)

Each of the 14 built cards read against `agent-wiki/gaps-checklist.md`, this sheet (D1-D7, 1.14, 5.1, 6, 7, 8.5) and the lessons of
the BFD, RFK and WC reviews; the builder's guesses checked against the trt and core source. The fixes are in `sfk_cards.py` (the
cards regenerated; `trt lint-cards test-cases/Shadowfang-Keep` clean, `trt play <id> --dry` ok for all 13). sfk-rows is applied on
every world (d6 de753fce6), so the "not applied yet" header notes now name the package as applied.

| Card | Verdict | Why |
|---|---|---|
| sfk-prisoners | fixed | Ashcrombe's `npc_flags` are 3 (gossip + quest giver, 230 p2): the choice strips only 1, so P3 and P8 on him expect `npcFlags: 2.`, not `0.` (that read could never pass); the gossip reader now returns the option count and the options before the text, cut to 160 chars (the prisoners' long texts pushed the options past the lua line's cut); Adamant's open-door read moved to about +9 s (the door opens at +6 and is removed at +11; the read sat half a second after the opening); the doorway shot at about +14 s, after Ashcrombe's despawn at +12. The levers are usable by a click (GO flags 0) |
| sfk-rethilgore | kept | RE1-RE4 read rows 391402 / 391403, list 39140 and the two broadcast lines in mark-bounded windows; RE5 rightly U |
| sfk-intro | fixed | the windows counted from the hop mark, which includes the loading screen (up to 7 s of slack lost on IN8); now anchored on the wire's first sight of the intro Arugal (`seen 10000 hp`, a premise: One is GM, so the invisible unit is sent to him at the grid load that starts the intro); IN1 read once `IsInInstance()`; the laugh and Vincent shots follow the ear hearing IN5 / IN7, not hand-counted seconds |
| sfk-fenrus | fixed | the Voidwalkers step said `.gm on` before the heal read: under GM they let go of One and Dark Offering (a combat event) has no fight to come in; removed, and the wounding hit moved to about +20 s (6 s after the summon at +14, section 7) |
| sfk-nandos | fixed | NA4 had a 14 s `within` from `b25` while the HP loop alone can run 80 s; bounded by a step-end mark `fe` |
| sfk-reload | fixed | L4 (`arugal=none`) dropped as decoration: the intro Arugal's spawn flag 64 hides him from a non-GM One on every map, slot or no slot, so no world could fail it (L4 now U); title and text name L1-L3, L5, L6 |
| sfk-arugal | fixed | Void Bolt (7588) has a 3 s cast, so "four starts in 6 s" out of melee could never pass: now three or more in 11 s from the aggro + 1; in melee one or two between marks `m1` and `m9` (9 s), instead of a 14 s window from `m` that could also catch the last ranged bolts |
| sfk-razorclaw | dropped | Butcher Drain (7485) is a mana power drain; `Creature::TryToCast` (`src/game/Objects/Creature.cpp:3724`, the path of EventAI cast 388601) refuses a non-AoE spell on a target of the wrong power type, so on a warrior One it is never cast on either world: the card measured nothing. RA1 now U; its BA2 / SP5 header note moved to sfk-baron; folder, MAP and INDEX rows removed |
| sfk-baron | kept | BA1 against list 38870 (first at 1 s, repeat 22-35 s), windows from Baron's own attack line |
| sfk-springvale | fixed | the HP step went to under 24 % and waited 1 s before `.list auras`: Divine Protection (498) lasts 6 s and fires at 25 %, so the read now stops under 25 % and reads at once |
| sfk-odo | fixed | OD1 read `seen 3868 hp` / `seen 3866 hp` after the pull, but the wire logs a first sight once, at the Setup's hop: it could never match; now `attack start by 3868 / 3866 on player` within 8 s of Odo's own |
| sfk-captain | fixed | the DC1 premise `captain=` also matched `captain=nil` (neither way worked); now `captain=pooled` or `captain=summoned` |
| sfk-sever | fixed | SV4 read `id: 20554` in `.list auras`; 20554 is the Berserking cast and the aura it leaves may be 26635: SV4 now reads the wire cast `20554 by 14682` between `b29` and `la`, and the aura line as 26635 or 20554 |
| sfk-ironmane | fixed | PI5 (Drain Mana 6226) dropped for the TryToCast rule of sfk-razorclaw (One has no mana); the header says so, the title no longer names it |

Verdicts: 2 kept (sfk-rethilgore, sfk-baron), 11 fixed, 1 dropped (sfk-razorclaw); 13 cards remain.

### 9.1 First-run unknowns (only a run can tell)

- sfk-intro: whether the wire logs `seen 10000 hp` for the invisible intro Arugal to a GM One. If it does not, every IN clause is
  "cannot judge" (an anchor never seen), never red: the fix is then an anchor on IN1's slot read or on `IsInInstance`. IN2 (+3 s)
  may still fall into One's loading screen (section 7).
- sfk-arugal: AR8 reads `aura+ 4275 7587` and the `spell 7586` go line (no aura- line; 9.3).
- sfk-prisoners: the first Setup on a fresh instance (the `.go object` hops to the levers and the lever clicks from there); whether
  `.modify faction 35` lets Adamant's gossip open (the `g3` premise says if not); `.gobject info 20835` after the door's removal (P7)
  is not asserted, the shot carries it.
- sfk-sever: which aura id `.list auras` prints for Berserking (26635 or 20554); the wire cast clause holds either way.
- sfk-ironmane: Ironmane is faction 67 (230 p2); whether `.gm off` beside him pulls him or the marked GM-hit pull does.
- sfk-fenrus: Dark Offering's 10 yd needs the voidwalkers bunched on One at the hit (`h` at about +20 s).
- sfk-nandos: the pack killed with GM on still counting for his `EVENT_T_GROUP_MEMBER_DIED` (section 7).
- sfk-odo: the Blood Seeker's and Vile Bat's attack lines need them within the wire's 60 yd (they stand with him).
- sfk-reload: runs on i2 and i3 only (`Instance.UnloadDelay` 20000, 230 point 10); on i1, w1, w2 and s1 it is "cannot judge" by its
  control step, as designed.
- The six "both" cards on a rows world: their first run on the applied sfk-rows (D2, D4, D5, D6).

### 9.2 Round 1 fixes (Opus, 2026-11-01; runs w1-/w2-20261101-151451, i3-20261101-151514, i1-/i2-20261101-151516)

One line per card: the cause from the run, the fix in `sfk_cards.py`. No clause was loosened.

- sfk-prisoners: the side premise read `side=nil` (UnitFactionGroup is nil while GM is on), and Adamant's P3/P6/P7 lines are
  Orcish (broadcast_text language 1), garbled for an Alliance One with GM off. Fix: the side by race; in the setup an Alliance One
  selects himself and learns Orcish (`.learn 669`), a premise reads it among the client's languages; `.unlearn 669` at the end.
- sfk-rethilgore RE4: the same cause (Adamant's 1328 in Orcish, the kill GM off). Fix: the same learn / premise / unlearn.
- sfk-fenrus: the plain `.damage 300` started One's auto-attack, which killed the wounded voidwalker (i1 7f, i3 6b); the next
  pick (TargetByName) took the nearest corpse, its `.damage` hit nothing and the `hp- 4627 0/` wait stopped the run (exit 3).
  FE8 was read as a `start` line, but Dark Offering is instant (the wire has only `7154 by 4627 hit on 4627`, at h+2.4 s on both
  worlds). Fix: spell-form GM hits (`.damage N 1 585`, no swing); `pick_alive` tabs past a corpse (TargetNearestEnemy) for every
  card; FE8 reads the hit line (a `no targets` cast does not count).
- sfk-arugal AR5/AR7/AR8: cut at the Range step's end (a step owns the windows of its marks). Fix: Range and Melee are one Fight
  step. AR6 (i3 red): a roll, not parity (list 42750 is the same base row on both worlds; 7803 80 %, every 15 s, a failed roll
  waits 15 s): i3's tries fell while the melee hold's step back had taken One off the ledge. Fix: the hold ends at m9, One is
  hopped back beside him after each port (pull +27, +38, +51 s), the window is 54 s (tries at +15/+30/+45/+60 s): all of the
  first three missing is 0.8 %.
- sfk-arugal AR8: the wire never shows 7587's aura on either world: its start is followed at once by `spell 7586 by 4275 hit` and
  `aura+ 4275 7586`, and no new 7586 start came in the 18 s after it (i1, i3). Fix: anchored on `start 7587 by 4275`, a new
  `start 7586` within 16 s; expected red on both worlds, a base-data question (event 427508's aura 7587 never exists), not a
  rows / C++ difference.
- sfk-arugal AR5: Arugal's Curse 7621 was never cast in the whole fight on either world (i1, i3, aggro to kill 50 s). The clause
  stays as it is: expected red on both worlds, an open base / core question (list 42750: 7621 at 100 %, 10-15 s, target type 4).
- sfk-springvale SP3 (i1 red, i3 green): a card window, not parity (Springvale has no C++ in mod-shadowfang-keep; 427803 is the
  base row on both). On i1 498 came at 25.5 %, a Holy Light put him back over 25 %, the loop hit twice more and the one read came
  6 s after the cast, 0.1 s after the aura ended. Fix: every tick of the 25 % loop lists his auras first; SP3 reads 498 from the
  loop's start to the kill, a forbid holds no 498 start before the loop.
- Needs a live first run: all five cards; the Orcish learn (whether the client's language list and chat follow `.learn 669` at
  once), `pick_alive`'s tab on the other cards that kill adds (baron, captain, ironmane, nandos), and Arugal's three hops.

### 9.3 sfk-rows-2 follow-up (Opus analysis, trt 70074877)

- sfk-arugal AR5 M -> U, AR8 re-read (trt `Claude outputs/d6-wip/sfk-rows-2/README.md`, 70074877): 7621 is a charm the core refuses with one unit on
  his threat list and on targets above level 40 (the lab's One is alone, level 60), so the AR5 clauses (`start 7621`, `Release your rage`) are
  dropped. 7586 from 427508 is triggered and logs no `start`: with s = `start 7587 by 4275` the card reads `aura+ 4275 7587` within 2 s of s,
  `spell 7586 by 4275` in s+9..s+13 and forbids it in s..s+9. AR8 is green only after the sfk-rows-2 base update (427507 / 427511) is applied,
  red before it on every world.

### 9.4 Round 2 fixes (Opus, 2026-11-01; runs w1-/w2-20261101-155117, w1-/w2-20261101-160430)

One line per card: the cause from the run, the fix in `sfk_cards.py`. No clause was loosened.

- sfk-prisoners (P3/P6/P7, Adamant): an Alliance One cannot learn Orcish -- the core sets a language skill on a spell only with a
  SkillRaceClassInfo row for the race (`Player.cpp` addSpell), so `.learn 669` gave skill 0 (trt.log `language fluency {1:0
  7:300}`), `.setskill` refuses a skill at 0, and GetNumLanguages is not in this client. The wire log has no chat (HostWire
  carries spell, sound, emote, melee and move packets only), so the server's text is in no log. Fix: the learn, the language
  premise and the unlearn are gone; P3/P6/P7 read Adamant's line in its garbled form (`Deathstalker Adamant says: [Orcish] Maza
  maza ogar ...`), a pure function of the line's words at skill 0 (benilla `garble`, one same-length substitute per word by the
  word's hash), the same on w1, w2, i1, i3 in both rounds; the side premise (Alliance by race) stays, GM is off at each line.
- sfk-rethilgore RE4: the same cause (1328). Fix: the same; RE4 reads `[Orcish] Re'ka kagg tov'osh gezzno mog thukad`, the side
  premise added.
- sfk-fenrus FE8 (w2 red): Dark Offering is EVENT_T_FRIENDLY_HP (462701: 150 missing, 10 yd), which fires only on a voidwalker in
  combat for a friend in combat; the four do not take a level-60 One, so only the wounded one fought, picked itself and logged `no
  targets` (7154 has attributesEx 0x80000, cannot target self). On w1 the assistance call (10 yd, 1.5 s) brought a neighbour that
  healed; their points are 10.3-17.8 yd apart, so that is a roll. Fix: One wounds the voidwalker at the south point, hops 18 yd
  north and pulls the nearest unhurt one with a 1-HP spell-form hit (a premise reads that a second one fights); FE8 reads the hit
  from the wound, 16 s.
- sfk-fenrus FE7 (both cannot-judge): its window ran from `d`, set in the Arugal step, and was cut at that step's end. Fix: FE7 is
  read in the Arugal step (death+20), which the harness holds open; the Voidwalkers step no longer waits 12 s.
- Needs a live run: sfk-prisoners and sfk-rethilgore on both twins (the garbled forms must match to the byte), sfk-fenrus on both
  (the second pull: TargetByName then tab, the 1-HP hit sent from the pick's Lua, and the hold of the Arugal step to death+20).

### 9.5 Round 3 fix (Opus, 2026-11-01; runs i1-20261101-162821, w2-/w1-20261101-163718, i3-20261101-162817)

- sfk-fenrus (abort at `v4` on i1 and w2, green on i3 and w1): the card's pick, not parity -- the C++ has no voidwalker code but the death count (`inst:180-189`); the summon (9536) and EventAI 462701-462703 are base rows on both and the rows packages touch only 462704, so which voidwalkers join One is their wander against the 10 yd assistance radius (w1: all four; i3: the east one walked into One unhit; i1 167d and w2 0d30, the west one, wandered 10.3-12.5 yd from the caller and never fought). The `v4` pick at One's feet took the corpse 167e / 0d31 (TargetByName, 2.0 / 2.6 yd), then the tab's one on-screen enemy, the Lupine Horror 3f7a 29 yd off on the floor below (benilla TAB drops off-screen units while one is on screen; the voidwalker stood behind the camera), and the GM hit killed it (`hp- 3863 0/2323`, both worlds). Fix: `.gm on` after the FE8 hold (the four let go and walk home), each kill from its own point (south, west, north, east; the corpses 10+ yd off), the GM hit sent from Lua only on a living voidwalker selected (`vN=hit` / `vN=no voidwalker` in lua.log); no clause changed.

## Mechanic count

106 rows: M 81 (of which 14 are trash or areatrigger rows without a card: T1-T8, T10-T13, X1, X3; P7, IN7, FE6 also have an E part),
E 2 (IN6, L5), U 23 (RA1, PI5 and L4 moved from M by the review; AR5 by 9.3). 13 cards (2 old removed, 1 kept; sfk-razorclaw dropped by the review).
