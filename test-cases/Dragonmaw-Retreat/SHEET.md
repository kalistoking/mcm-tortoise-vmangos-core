# Dragonmaw Retreat (map 816): the audit sheet

Opus 5.5, 2026-11-02 (board DR1 box 1, EPIC10.15). Same structure as `test-cases/Karazhan-Crypt/SHEET.md` and
`test-cases/Gilneas-City/SHEET.md`. The sheet behind `dr_cards.py` (section 5.1 is its spec). Row ids (EN2, SE7, ZU6 ...) are cited in
the quotes of the generated cards; D-numbers are the parity differences of section 1.18. It covers the whole dungeon: the eleven
bosses (Gowlfang with Bogpaw Truthsay, Cavernweb Broodmother, Web Master Torkon, Garlok Flamekeeper, Halgan Redbrand, Slagfist
Destroyer, Overlord Blackheart, Elder Hollowblood, Searistrasz, Zuluhed the Whacked), the six Dragonmaw Enchanters that hold
Searistrasz's flame, the trash rules, the four areatriggers, the objects, the quest that counts in the dungeon, and the state after a
load.

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (literal, for the lab). Sources:

- **C++** = `modules/mod-dragonmaw-retreat/src/` (this worktree, tc/dr-sheet off fork tc/cards-new-way 69bb5a2c3; the module tree
  is identical to fork/1181dev 8e5a9f9c7), seven files: `inst` = `instance_dragonmaw_retreat.cpp` (96 lines), `h` =
  `dragonmaw_retreat.h` (64), `gow` = `boss_gowlfang.cpp` (69), `bog` = `boss_bogpaw_truthsay.cpp` (114), `hal` =
  `boss_halgan_redbrand.cpp` (106), `sea` = `boss_searistrasz.cpp` (117), `zul` = `boss_zuluhed_the_whacked.cpp` (109); the loader
  `mod_dragonmaw_retreat_loader.cpp` (32 lines, conf `mod-dragonmaw-retreat.Enable`, default 1; startup line "[mod-dragonmaw-retreat]
  Dragonmaw Retreat's scripts registered from the module" (`:31`) or "[mod-dragonmaw-retreat] disabled by mod-dragonmaw-retreat.Enable
  -- no script registered" (`:20-24`)). Six names: `instance_dragonmaw_retreat`, `boss_gowlfang`, `boss_bogpaw_truthsay`,
  `boss_halgan_redbrand`, `boss_searistrasz`, `boss_zuluhed_the_whacked`. The instance (`inst:9-81`): `OnCreatureCreate` keeps
  Searistrasz's guid (`inst:25-29`); `OnCreatureDeath` counts the Enchanters 62453 by guid (`inst:31-48`, the dedupe `inst:71-75`) and
  at six removes Enchanting Flames 52249 from Searistrasz, saying -1999902 first if he had it (`inst:39-45`); `GetData(2)` = the count
  (`inst:50-56`); `GetData64(1)` = the guid, called by nobody (`inst:58-64`). No `Save`, `Load`, `SetData`,
  `OnCreatureEnterCombat` or `OnObjectCreate`.
- **rows** = d6 3d7998c15, `sql/d6/dragonmaw_retreat_as_rows.sql` (153 lines, cited `rows:<line>`; trt generator
  `scripts/tier2/dragonmaw_retreat.py`, cited `gen:<line>`) with `dragonmaw_retreat_restore.sql` (34 lines). `ai_name` EventAI on
  62037, 62056, 62057, 62069, 62072, 62453 (`rows:13-18`; the base already has it, so it changes nothing); conditions 816001 (type 34,
  slot 2 `<=` 5), 816002 (slot 2 `>=` 6), 816003 (aura 52249 on Searistrasz, flag 2 swap), 816004 = AND(816002, 816003)
  (`rows:20-27`); 29 broadcast texts (`rows:29-61`); 24 EventAI rules (`rows:63-90`) and their 34 steps (`rows:92-129`); generic script
  6203704 (`rows:131-136`, condition 1000 = alive, the source: `scripts/cast_guard.py:28`); the repoint of the five script-less
  bosses' base TALK steps from negative `script_texts` ids to broadcast texts (`rows:139-153`, `gen:196`), **not gated**: it acts on
  every world that carries the as_rows. No instance-script gate anywhere: on a C++ world the six named units run their C++ (the script
  found by name wins), so only the Enchanter's rule runs there (1.19). On a rows world map 816 keeps `script_name`
  `instance_dragonmaw_retreat`, finds no script and runs `GenericInstanceData` (slot 2 saved, AC7).
- **Core**: `CreatureEventAI.cpp` (SPAWNED `:100-128` (a static spawn in the world at once, a summon at `OnAddToWorld`), `:531-547`
  respawn; EVADE `:588-600`; DEATH `:618-633`; AGGRO and the in-combat timers `:684-716`; EVENT_T_HP `:168-181`: `perc =
  health*100/max` truncated, fires for `param2 <= perc <= param1`; flags 0x01 repeat, 0x08 re-arm on a failed cast), `Conditions.cpp:436-450`
  (type 34 reads `GetInstanceData()->GetData(value1)`, value3 0 `==`, 1 `>=`, 2 `<=`), `ScriptMgr.cpp:4179-4184` with
  `Unit.cpp:10167-10208` (target 15: the first alive friendly in the player's hostile references within range and under `param2` %,
  not the lowest), `ScriptMgr.cpp:504-509` (a TALK with a negative text id loads with an error and says nothing), B61
  (`CreatureAI.cpp:82-84` for a script, `Creature.cpp:3706-3707` for the rows: a charm from a creature with one unit on its threat list
  is refused), `Map::ScriptsStart` (`Map.cpp:2543-2552`: a rows step from a death runs at the next map update, after the C++
  `OnCreatureDeath` of the same death), `Commands.cpp:10719-10730` (`.npc aiinfo`), `Commands.cpp:17901-17927` (`.debug instancedata`).
- **Same on both sides**: core `sql/database_updates/world` (map 816 is not in `sql/base`): `u0526` = 20260526123433 (first spawns),
  `u0526b` = 20260526134500 (`map_template` 816 `script_name`, the bosses' `script_name`s, `creature_spells` 62066-62071, 62038),
  `u0527` = 20260527120000 (`spell_list_id` of 62074, 62453), `u0529` = 20260529182210 (areatriggers 5345 / 5346 `:28-29`, objects
  `:1234-1564`, object templates `:1565-1818`, Torkon `:1819-1837`, the voice lines `:1840-1938`: `script_texts` -1999880..-1999908
  `:1876-1904`, the five script-less bosses' rules `:1907-1921` and steps `:1924-1938`, the Bonespeaker's spawn rule `:1945-1948`),
  `u0630` = 20260630194548 (deletes every creature on 816 and puts back 462 spawns, the set used here; trash rules 6203901, 6205101,
  6207801, 6226301), `u0517` = 20260517121832 (`areatrigger_teleport` 5343, 5344 `:19-20`), `u0513` = 20260513084003
  (`areatrigger_template` 5344, 5345 `:546-547`, 5343, 5346 `:202-203`), `u0507` = 20260507165648 (`quest_template` 41751).
  Every boss template is faction 62, rank 1, `ai_name` EventAI; the six named ones carry their `script_name` (Torkon's
  `boss_web_master_torkon` from `u0526b:5` was cleared by `u0529:1837`).
- **Docs**: `docs/a15-dragonmaw-retreat-core-copy-out.md` (the cut: 7 files, 633 lines; `npc_gowlfang` in `random_scripts_3.cpp` is
  another script and stays); the module's README.
- **Old cards** = `Dragonmaw-Retreat/Zuluhed/{a04,a04c,a04i3}` (read; section 2).

World convention: ONE card per boss or event, the same file run on a C++ world (i1 / i2 / w2: mod-dragonmaw-retreat
loaded) and on a rows world (i3 / w1: the module not loaded, the as_rows applied). The world picks the mode; the card neither cleans nor
switches it: no `module load/unload`, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `i3` twin. The C++ is the reference
unless proven wrong (A16); a red rows run beside a green C++ run is a rows defect (section 8.2). A premise failure is "nelze posoudit",
not red. Every card lists both of its runs (green once on a C++ world and once on a rows world); every red names the C++ world
and the rows world it came from.

**World proof.** Two reads in every Setup. W1, the instance's store: `.debug instancedata 0 1`, then `.debug instancedata 0`. The C++
`instance_dragonmaw_retreat` has `GetData` (slot 2 only) but no `SetData`: the write does nothing and slot 0 reads 0, `Instance data 0
= 0`. A rows world's `GenericInstanceData` stores it: `Instance data 0 = 1`. W2, the AI class of Gowlfang 62057 (`.npc aiinfo` at
2584734, the first boss from the front entrance): `boss_gowlfangAI` where the module runs, `CreatureEventAI` where it does not. The AI
name is `EventAI` on every world (the base sets it), so unlike Karazhan Crypt W2 does not tell whether a C++ world carries the as_rows
(W3, section 6 point 1).

Classes: **M** measurable (wire / chat / trt.log / Lua / GM read), **E** eyes (a shot a person judges), **U** unobservable (the reason
given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

## 1. Inventory

### 1.1 Units (map 816, after `u0630`)

| Entry | Name | Lvl, hp | Spawn guid (position) | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 62057 | Gowlfang | 28, 13981 | 2584734 (-5964.98 -3626.33 325.64) | `boss_gowlfang` | EventAI `rows:76-78` |
| 62056 | Bogpaw Truthsay | 26, 3394 | 2584735 (-5966.17 -3622.80 325.64), 3.7 yd from Gowlfang | `boss_bogpaw_truthsay` | EventAI `rows:79-81` |
| 62066 | Cavernweb Broodmother | 27, 16788 | 2584915 (-6074.10 -3977.02 72.60) | EventAI (no rule), list 62066 | the same |
| 62067 | Web Master Torkon | 29, 14811 | 2584972 (-6292.16 -4069.22 72.60) | EventAI `u0529:1907-1909`, list 62067 | the same |
| 62071 | Garlok Flamekeeper | 31, 16710 | 2584836 (-6293.57 -4095.59 264.83) | EventAI `u0529:1910-1912`, list 62071 | the same |
| 62069 | Halgan Redbrand | 31, 14899 | 2584748 (-6594.90 -3991.17 216.96), aura 22650 | `boss_halgan_redbrand` | EventAI `rows:82-86` |
| 62068 | Slagfist Destroyer | 30, 18761 | 2584745 (-6539.19 -4206.34 231.85), a path | EventAI `u0529:1919-1921`, list 62068 | the same |
| 62070 | Overlord Blackheart | 31, 17891 | 2585059 (-6305.66 -4316.22 266.17) | EventAI `u0529:1916-1918`, list 62070 | the same |
| 62038 | Elder Hollowblood | 32, 15988 | 2585105 (-6170.29 -4353.98 266.17) | EventAI `u0529:1913-1915`, list 62038 | the same |
| 62072 | Searistrasz | 32, 19099 | 2584790 (-5981.18 -4207.49 322.69), a path | `boss_searistrasz` | EventAI `rows:68-75` |
| 62453 | Dragonmaw Enchanter | 31, 3190 | 2588795 (-6021.28 -4361.11 323.96), 2588796 (-6087.11 -4289.63 324.43), 2588797 (-6021.87 -4217.88 323.96), 2588798 (-5940.86 -4217.44 323.96), 2588799 (-5874.59 -4288.79 324.43), 2588800 (-5939.85 -4360.82 323.96); a ring of 72 yd round -5981 -4289, aura 21392 Fire Channeling | EventAI (rows rule `rows:67` where the as_rows is applied) | EventAI `rows:67` |
| 62037 | Zuluhed the Whacked | 32, 19494 | 2584835 (-6104.23 -4102.83 324.68) | `boss_zuluhed_the_whacked` | EventAI `rows:87-90` |
| 62074 | Cavernweb Creeper | | 2584918, 2584921, 2584939, 2584946 (wander 5), 2585464, 2585465 (beside Torkon) | no AI name, aura 22766 Sneak, list 62074 | the same |

Every spawn respawns in 86400 s. Trash (462 spawns in all, 26 entries): 4075 x59, 62041 x52, 62036 x37, 62039 x35, 62051 x31,
62040 x28, 62045 x26, 62052 x22, 62264 x18, 62078 x16, 14881 x15, 62035 x15, 62046 x14, 62047 x13, 62048 x9, 62053 x9, 62054 x8,
62073 x8, 62263 x8, 62077 x6, 62055 x4, 62075 x3, 62076 x2, 10116 x1.

### 1.2 Objects and areatriggers

The 303 objects on 816 (`u0529:1234-1564`, all spawned in state 1) are mostly decoration (type 5: dragon eggs 2005356-2005358 x201,
hay, candles, crates, scrolls, the instance-portal doodads 3002965, the Ghost Gate 180322), ore nodes and trees (type 3: 1734, 1735,
2020277, 2020280), campfires (type 8: 1859, 20961). The rest (templates in 20260508192404, flags in 20260606142438:80-91):

| Object | Guid (position) | What | Script |
|---|---|---|---|
| 2020251 Dragonmaw Retreat Reserve Gate (door) | 5000019 (-5983.0 -4112.2 322.1), 95 yd north of Searistrasz's spawn | faction 114, flags 33 (in use, no despawn): shut, not usable | none |
| 2020232 Lower Reserve Gate (door) | 5025418 (-6120.2 -4403.6 301.0) | lock 1655, flags 34 (locked, no despawn): shut | none |
| 2020219 Chest of Dathronag (chest) | 5025291 (-6130.5 -4372.2 266.2), by Hollowblood | lock 57, loot 2020219 (item 41875) | none |
| 2020220 Pedestal of Unity (quest giver) | 5025290 (-6594.8 -3988.2 217.0), at Halgan's spot | starts / ends 41774 (20260507184157:12276, :12580) | none |
| 74447, 74448 treasure chests | 5021025, 5021026, 5021030 | lock, loot | none |

No button, no `gameobject_scripts`, nothing the module or the rows open or close.

| Trigger | Where | Goes to |
|---|---|---|
| 5343 Front Entrance (level 25) | map 0, -3812.28 -3595.80 -45.95 r5 (`u0513:202`) | 816, -6105.44 -3629.89 242.48 (`u0517:19`) |
| 5344 Front Exit | 816, -6095.64 -3630.84 241.63 r4 (`u0513:546`) | map 0, -3813.14 -3587.64 -48.15 (`u0517:20`) |
| 5346 Back Entrance (level 25) | map 0, -4519.04 -3001.23 139.20 r6 (`u0513:203`) | 816, -5725.98 -3963.36 299.61 (`u0529:29`) |
| 5345 Back Exit | 816, -5712.63 -3963.05 299.61 r6 (`u0513:547`) | map 0, -4523.64 -3011.09 139.27 (`u0529:28`) |

### 1.3 The way in and the outside point

`OUTSIDE` = `.go xyz -3813.1 -3587.6 -48.1 0` (the Front Exit's landing, Wetlands). `UNBIND` = `.instance unbind 816` there,
answered. `ENTRANCE` = walk into 5343 (trt walk to -3812.3 -3595.8 -45.9; FALLBACK `.go xyz -6105.4 -3629.9 242.5 816`), mark `in` on
the first `seen` of a map-816 unit. Gowlfang and Bogpaw stand 140 yd east of the entrance. The bosses below are reached by `.go creature
<guid>` (GM on; `.go creature` follows the live spot of the pathing Searistrasz and Slagfist); the dungeon has no door, so no hop passes
one.

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the instance store answers a write | no `SetData` (`inst:9-81`), `GetData(0)` falls to 0 (`inst:50-56`) | `GenericInstanceData` stores slot 0 | `.debug instancedata 0 1`, the reply waited for, `.debug instancedata 0` waited for (`wait_for` 20 s): premise E `Instance data 0 = 0\|Instance data 0 = 1` in w..w+22 (records the world) | M | world proof | every card |
| W2 | the module at Gowlfang | `AIName: EventAI (...boss_gowlfangAI) ScriptName: boss_gowlfang` | `AIName: EventAI (...CreatureEventAI)` | `.go creature 2584734`, pick 'Gowlfang', a `.gps` round trip, `.npc aiinfo`, the `AIName: ` reply waited for: premise E `boss_gowlfangAI\|CreatureEventAI` in w2..w2+22 | M | world proof | every card |
| W3 | whether a C++ world carries the as_rows | the five script-less bosses' lines (D7) and the Enchanter's rule (1.19) | always carried | none at run time: no GM read shows a condition or a broadcast text; section 6 point 1 answers per world | U | D7 | none |

## 1.5 The Dragonmaw Enchanters (62453) and the flame, "EN"

Six Enchanters stand in a ring round Searistrasz's hall, channelling Fire Channeling 21392 (their template aura). While fewer than six
are dead Searistrasz carries Enchanting Flames 52249; the sixth death takes it off him and he yells. The count lives in slot 2 on both
sides (the C++ `GetData(2)`, the rows' `GenericInstanceData` slot 2), so `.debug instancedata 2` reads it on both worlds.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| EN1 | each Enchanter's death counts once in slot 2 | `inst:31-37`, the dedupe by guid `inst:71-75` | `rows:67`, `rows:96` (SET_INST_DATA slot 2 +1) | `.debug instancedata 2` after each death (mark `k<n>`), waited for: E `Instance data 2 = <n>` in k<n>..k<n>+22, n = 1..6 | M | = (D5) | dr-enchanters |
| EN2 | the sixth death: Searistrasz yells "The enchanted flame has left! Who dares mess with my power?!" | `inst:38-43` (`DoScriptText(-1999902)`, only if he has 52249) | `rows:97` (TALK 6245301 by guid 2584790, under 816004) | E `The enchanted flame has left!` (chat) in k6..k6+5, mn 1 mx 1; `trtheard('enchanted flame has left')` at the step end: E `heard=1` | M | = | dr-enchanters |
| EN3 | the yell's sound 60526 | `script_texts` -1999902 (`u0529:1877`) | broadcast 6245301 (`rows:29-61`) | E `sound 2d 60526` (wire) in k6..k6+5, mn 1 mx 1 | M | = | dr-enchanters |
| EN4 | the sixth death takes Enchanting Flames 52249 off Searistrasz | `inst:44` | `rows:98` (REMOVE_AURA under 816002) | E `aura- 62072 52249` (wire) in k6..k6+5, mn 1 (the sixth is 2588797 or 2588798, 41 yd from his spawn: in view) | M | = | dr-enchanters |
| EN5 | deaths one to five: no line, the flame stays | `inst:38` (count < 6) | 816004 / 816002 fail | F `The enchanted flame has left!` (chat) in k1..k5+5; F `aura- 62072 52249` in k1..k5+5 | M | = | dr-enchanters |
| EN6 | the line only while the flame is on him | `inst:39` `HasAura` | 816003 | none: a sixth death with the flame already gone needs a GM `.unaura` on him; the code reads the same | M | = | none |
| EN7 | the Enchanters' own fight (list 62453, Fire Channeling) | base `u0527`, template aura | the same | none: base data, the same on both worlds (section 6 point 9) | M | = | none |

## 1.6 Searistrasz (62072), "SE"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SE1 | at spawn, the flame on him while fewer than six Enchanters are dead (off once six are) | `sea:31-45` (Reset: `GetData(2) < 6` casts 52249 triggered if missing, else removes it) | `rows:71` SPAWNED, `rows:102-103` (CAST flags 34 under 816001, REMOVE under 816002) | through EN2 / EN4: the line and the `aura-` need the flame on him | M | = | dr-enchanters |
| SE2 | at evade the flame follows the count again | `sea:31-45` (Reset on evade) | `rows:72`, `rows:104-105` | none: an evade needs a leash run; the same rules as SE1 | M | = | none |
| SE3 | aggro: "This sanctum is mine... Begone from this place." | `sea:47-50` | `rows:68`, `rows:99` | E `This sanctum is mine` (chat) in p..a+5, mn 1 mx 1 | M | = | dr-searistrasz |
| SE4 | Wing Flap 12882 on a unit in melee from 0.5-1.5 s, every 15-18 s | `sea:68-78` | `rows:73`, `rows:106` (target 4, param1 320, data_flags 24) | E `spell 12882 by 62072` in a..a+4, mn 1 | M | = (D8) | dr-searistrasz |
| SE5 | Flame Breath 16396 on the victim from 2-4 s, every 28-36 s | `sea:80-86` | `rows:74`, `rows:107` | E `spell 16396 by 62072` in a+1..a+6, mn 1 | M | = | dr-searistrasz |
| SE6 | Fireball 8401 on a random unit in sight from 5-7 s, every 18-23 s | `sea:88-98` | `rows:75`, `rows:108` (target 4, 257) | E `spell 8401 by 62072` in a+4..a+9, mn 1 | M | = (D8) | dr-searistrasz |
| SE7 | at half health: "Bathe in fire, and fury." (no cast), once | `sea:62-66` (`<= 50.0f`) | `rows:70` (HP, param1 49), `rows:101` | `hp_to` 45 % (mark `h`): E `Bathe in fire, and fury.` (chat) in h..h+4, mn 1 mx 1 | M | = (D1) | dr-searistrasz |
| SE8 | death: "I am... Free, once again." | `sea:52-55` | `rows:69`, `rows:100` | E `I am... Free, once again.` (chat) in d..d+4, mn 1 mx 1 | M | = | dr-searistrasz |
| SE9 | the flame decided in `Reset` called from the constructor (`sea:17-21`), before the unit is in the world | possible lost cast (DR2 item 2) | SPAWNED waits for the world (`CreatureEventAI.cpp:100-128`) | none: SE1 reads the outcome; the order inside the constructor is not visible | U | D9 | none |

## 1.7 Gowlfang (62057), "GW"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GW1 | aggro: "Who messes with Mosshide? We gnolls are strongest!" | `gow:27-30` | `rows:76`, `rows:109` | E `Who messes with Mosshide?` (chat) in p..a+5, mn 1 mx 1 | M | = | dr-gowlfang |
| GW2 | at half health Terrifying Howl 8715 on himself, once | `gow:42-50` (retried until CAST_OK) | `rows:78` (HP 49, flags 8: re-armed on a failed cast), `rows:111` | `hp_to` 45 % on Gowlfang (mark `h`): E `start 8715 by 62057` in h..he, mn 1 mx 1 | M | = (D1) | dr-gowlfang |
| GW3 | after the howl: "No one defeats Gowlfang, I am leader!" | `gow:47` | `rows:112` | E `No one defeats Gowlfang` (chat) in h..h+4, mn 1 mx 1 | M | = | dr-gowlfang |
| GW4 | after the howl his threat is wiped | `gow:48` `DoResetThreat` | `rows:113` (MODIFY_THREAT, all attackers, -100 %) | none: with One alone on his list the order does not change and no read shows a threat value | U | = | none |
| GW5 | death: "Mosshide is mine! No-no one else..." | `gow:32-35` | `rows:77`, `rows:110` | E `Mosshide is mine!` (chat) in d..d+4, mn 1 mx 1 | M | = | dr-gowlfang |

## 1.8 Bogpaw Truthsay (62056), "BP"

He stands 3.7 yd from Gowlfang and comes into the fight with him (section 6 point 8: a link or the aggro radius). No lines.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BP1 | Lightning Cloud 19513 on a random unit from 2-4 s, every 18-24 s | `bog:26-31`, `bog:33-39`, `bog:57-98` | `rows:79`, `rows:114` | E `spell 19513 by 62056` in a..a+6, mn 1 | M | = (D8) | dr-gowlfang |
| BP2 | Entangling Roots 22415 on a random unit from 5-7 s, every 12-15 s | the same | `rows:80`, `rows:115` | E `spell 22415 by 62056` in a+4..a+9, mn 1 | M | = (D8) | dr-gowlfang |
| BP3 | Healing Wave 10395 on Gowlfang once he is at half or under | `bog:41-55` (Gowlfang within 80 yd at `<= 50 %`), timer 6-8 s, then 8-11 s after a cast, 2-3 s with no target | `rows:81` (6-8 s, every 8-11 s), `rows:116` (target 15: a friend within 80 yd under 50 %) | after GW's `h`: E `spell 10395 by 62056 hit on 62057` in h..h+13, mn 1 | M | = (D2) | dr-gowlfang |
| BP4 | Healing Wave on himself when he is at half or under | `bog:50-53` (himself if lower than Gowlfang) | `rows:116` (he is in the player's hostile references) | `hp_to` 40 % on Bogpaw after Gowlfang's heal (mark `hb`): E `spell 10395 by 62056 hit on 62056` in hb..hb+13, mn 1 | M | = (D2) | dr-gowlfang |
| BP5 | both under half: who gets the heal | the lower of the two | the first in One's hostile reference list, any friend in the fight (`Unit.cpp:10167-10208`) | none: the list order is not steerable from a card | U | D2 | none |

## 1.9 Halgan Redbrand (62069), "HR"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HR1 | aggro: "These halls are a sacred place, you can go no further." | `hal:35-38` | `rows:82`, `rows:117` | E `These halls are a sacred place` (chat) in p..a+5, mn 1 mx 1 | M | = | dr-halgan |
| HR2 | Curse of Agony 11711 from 2-4 s, every 14-18 s | `hal:67-76` | `rows:85`, `rows:121` | E `spell 11711 by 62069` in a+1..a+6, mn 1 | M | = (D8) | dr-halgan |
| HR3 | Mind Flay 17311 from 5-7 s, every 10-14 s | `hal:78-87` | `rows:86`, `rows:122` | E `spell 17311 by 62069` in a+4..a+9, mn 1 | M | = (D8) | dr-halgan |
| HR4 | at half health Psychic Scream 22884 on the victim, once | `hal:58-65` | `rows:84` (HP 49, flags 8), `rows:119` | `hp_to` 45 % (mark `h`): E `start 22884 by 62069` in h..he, mn 1 mx 1 | M | = (D1) | dr-halgan |
| HR5 | after the scream: "I shall not falter." | `hal:62` | `rows:120` | E `I shall not falter.` (chat) in h..h+4, mn 1 mx 1 | M | = | dr-halgan |
| HR6 | death: "To the great... Beyond." | `hal:40-43` | `rows:83`, `rows:118` | E `To the great... Beyond.` (chat) in d..d+4, mn 1 mx 1 | M | = | dr-halgan |

## 1.10 Zuluhed the Whacked (62037), "ZU"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ZU1 | aggro: "The Dragonmaw Clan shall live forever!" | `zul:38-41` | `rows:87`, `rows:123` | E `The Dragonmaw Clan shall live forever!` (chat) in p..a+5, mn 1 mx 1 | M | = | dr-zuluhed |
| ZU2 | Soul Domination 52042 on a random player from 6-8 s, every 14-18 s; refused while one unit stands on his threat list (B61) | `zul:53-66` (`CreatureAI.cpp:82-84`) | `rows:89`, `rows:125` (target 4, 259, data_flags 24; `Creature.cpp:3706-3707`) | Two (bot) on his list: E `start 52042 by 62037` in a..a+30, mn 2 (resisted at level 60, the cast is still sent) | M | = | dr-zuluhed |
| ZU3 | each Soul Domination that starts: "You are under MY command!" | `zul:61` (on CAST_OK) | `rows:126` (after the cast step, which aborts on a failure) | E `You are under MY command!` (chat) in a..a+30, mn 2 | M | = | dr-zuluhed |
| ZU4 | at half health Withering Soul 52044 on himself, once | `zul:68-76` | `rows:90` (HP 49, flags 8), `rows:127` | `hp_to` 45 % (mark `h`): E `start 52044 by 62037` in h..he, mn 1 mx 1 | M | = (D1) | dr-zuluhed |
| ZU5 | after it: "Your power is mine!" | `zul:73` | `rows:128` | E `Your power is mine!` (chat) in h..h+4, mn 1 mx 1 | M | = | dr-zuluhed |
| ZU6 | Debilitated Soul 52045 on himself after the channel | `zul:78-86` (6.5 s, not triggered, retried each update until it takes) | `rows:129`, `rows:135` (8 s, triggered, one try, alive) | E `spell 52045 by 62037` in h+5..he, mn 1 (DR2: once, triggered: no `start`) | M | D3 | dr-zuluhed |
| ZU7 | then Empowered Soul 52046 on himself | `zul:87-90` (triggered) | `rows:136` (8 s, after 52045 in the same second) | E `aura+ 62037 52046` in h+5..he, mn 1 (triggered: the aura is the reader) | M | D3 | dr-zuluhed |
| ZU8 | death: "The Dragonmaw will never be destroyed... Another will take my place, whelps!" | `zul:43-46` | `rows:88`, `rows:124` | E `The Dragonmaw will never be destroyed` (chat) in d..d+4, mn 1 mx 1 | M | = | dr-zuluhed |

## 1.11 The script-less bosses: spell lists (base) and lines (the package), "BM", "TK", "GK", "SF", "BH", "HB"

No C++ on any world: each runs its base EventAI rules and `creature_spells` list on both worlds. Their aggro, half-health (param1 50,
flags 0: once) and death lines are base TALK steps whose text ids are negative `script_texts` ids (`u0529:1924-1938`), which the core
loads with an error and never says (`ScriptMgr.cpp:504-509`); the as_rows repoints them to broadcast texts (`rows:139-153`). So the
lines are spoken on every world carrying the as_rows and silent elsewhere (D7, W3). The spells are the same everywhere. Timers are the
list's (initial / repeat, s).

| # | Mechanic | Base | Package | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BM1 | Broodmother: Withering Poison 13884 on a random unit (0-1 / 14-17) | list 62066 (`u0526b`) | none | E `spell 13884 by 62066` in a..a+4, mn 1 | M | = | dr-broodmother |
| BM2 | Broodmother: Poison Shock 22595 (3-4 / 8-10) | list 62066 | none | E `spell 22595 by 62066` in a+2..a+7, mn 1 | M | = | dr-broodmother |
| TK1 | Torkon: Venom Sting 5416 (0-1 / 10-14) | list 62067 (`u0529:1819-1836`) | none | E `spell 5416 by 62067` in a..a+4, mn 1 | M | = | dr-torkon |
| TK2 | Torkon: Poison Cloud 3815 on a random unit (3-5 / 18-22) | list 62067 | none | E `spell 3815 by 62067` in a+2..a+8, mn 1 | M | = | dr-torkon |
| TK3 | Torkon aggro: "You won't interrupt my plans..." | `u0529:1907` | `rows:139-153` | E `You won't interrupt my plans` (chat) in p..a+5, mn 1 mx 1 | M | D7 | dr-torkon |
| TK4 | Torkon at half: "The brood will live on, my work will not end here!" | `u0529:1908` | the same | `hp_to` 45 %: E `The brood will live on` (chat) in h..h+4, mn 1 mx 1 | M | D7 | dr-torkon |
| TK5 | Torkon death: "Pointless..." | `u0529:1909` | the same | E `Pointless...` (chat) in d..d+4, mn 1 mx 1 | M | D7 | dr-torkon |
| GK1 | Garlok: Flame Lash 18958 (1-2 / 10-12) | list 62071 (`u0526b`) | none | E `spell 18958 by 62071` in a..a+4, mn 1 | M | = | dr-garlok |
| GK2 | Garlok: Flame Buffet 10452 (3-5 / 18-22) | list 62071 | none | E `spell 10452 by 62071` in a+2..a+8, mn 1 | M | = | dr-garlok |
| GK3 | Garlok: Flame Spike 6725 (6-8 / 24-30) | list 62071 | none | E `spell 6725 by 62071` in a+5..a+11, mn 1 | M | = | dr-garlok |
| GK4 | Garlok aggro: "I have been tasked to keep our sacred flame, do not test me!" | `u0529:1910` | `rows:139-153` | E `keep our sacred flame` (chat) in p..a+5, mn 1 mx 1 | M | D7 | dr-garlok |
| GK5 | Garlok at half: "You have no place here!" | `u0529:1911` | the same | E `You have no place here!` (chat) in h..h+4, mn 1 mx 1 | M | D7 | dr-garlok |
| GK6 | Garlok death: "My duty... Is failed..." | `u0529:1912` | the same | E `My duty... Is failed...` (chat) in d..d+4, mn 1 mx 1 | M | D7 | dr-garlok |
| SF1 | Slagfist: Strength of Stone 6864 on himself (1-2 / 10-14) | list 62068 (`u0526b`) | none | E `spell 6864 by 62068` in a..a+4, mn 1 | M | = | dr-slagfist |
| SF2 | Slagfist: Ground Smash 12734 (2-4 / 22-26) | list 62068 | none | E `spell 12734 by 62068` in a+1..a+6, mn 1 | M | = | dr-slagfist |
| SF3 | Slagfist: Skin of Rock 3574 on himself (3-5 / 12-16) | list 62068 | none | E `spell 3574 by 62068` in a+2..a+7, mn 1 | M | = | dr-slagfist |
| SF4 | Slagfist aggro: "Unidentified intruder detected." | `u0529:1919` | `rows:139-153` | E `Unidentified intruder detected.` (chat) in p..a+5, mn 1 mx 1 | M | D7 | dr-slagfist |
| SF5 | Slagfist at half: "Execute destruction measure 13." | `u0529:1920` | the same | E `Execute destruction measure 13.` (chat) in h..h+4, mn 1 mx 1 | M | D7 | dr-slagfist |
| SF6 | Slagfist death: "Protocal failure..." (sic) | `u0529:1921` | the same | E `Protocal failure...` (chat) in d..d+4, mn 1 mx 1 | M | D7 | dr-slagfist |
| BH1 | Blackheart: Sunder Armor 13444 (1-2 / 14-18) | list 62070 (`u0526b`) | none | E `spell 13444 by 62070` in a..a+4, mn 1 | M | = | dr-blackheart |
| BH2 | Blackheart: Thunderclap 15588 (2-4 / 12-15) | list 62070 | none | E `spell 15588 by 62070` in a+1..a+6, mn 1 | M | = | dr-blackheart |
| BH3 | Blackheart: Vicious Rend 16095 on a random unit (13-15 / 10-12) | list 62070 | none | E `spell 16095 by 62070` in a+12..a+17, mn 1 | M | = | dr-blackheart |
| BH4 | Blackheart aggro (yell): "More Slaves? How fortunate for you to deliver yourself to me!" | `u0529:1916` | `rows:139-153` | E `More Slaves?` (chat) in p..a+5, mn 1 mx 1 | M | D7 | dr-blackheart |
| BH5 | Blackheart at half (yell): "Get into order, maggots!" | `u0529:1917` | the same | E `Get into order, maggots!` (chat) in h..h+4, mn 1 mx 1 | M | D7 | dr-blackheart |
| BH6 | Blackheart death (an emote): "Overlord Blackheart begins to laugh maniacally." | `u0529:1918` | the same (6207003 chat type 2) | E `begins to laugh maniacally` (chat) in d..d+4, mn 1 mx 1 | M | D7 | dr-blackheart |
| HB1 | Hollowblood: Scorching Totem 15038 (2-3 / 11-14) | list 62038 (`u0526b`) | none | E `spell 15038 by 62038` in a+1..a+5, mn 1 | M | = | dr-hollowblood |
| HB2 | Hollowblood: Earthbind Totem 15786 (6-7 / 28-35) | list 62038 | none | E `spell 15786 by 62038` in a+5..a+9, mn 1 | M | = | dr-hollowblood |
| HB3 | Hollowblood: Chain Lightning 930 on a random unit (8-9 / 14-18) | list 62038 | none | E `spell 930 by 62038` in a+7..a+11, mn 1 | M | = | dr-hollowblood |
| HB4 | Hollowblood: Lava Spout Totem 8264 (11-12 / 24-30) | list 62038 | none | E `spell 8264 by 62038` in a+10..a+14, mn 1 | M | = | dr-hollowblood |
| HB5 | Hollowblood: Lightning Bolt 6041 (13-15 / 7-10) | list 62038 | none | E `spell 6041 by 62038` in a+12..a+17, mn 1 | M | = | dr-hollowblood |
| HB6 | Hollowblood aggro (say): "The destiny of our clan is set in stone, you can not change fate." | `u0529:1913` | `rows:139-153` | E `The destiny of our clan is set in stone` (chat) in p..a+5, mn 1 mx 1 | M | D7 | dr-hollowblood |
| HB7 | Hollowblood at half (say): "Behold, the power of the elements!" | `u0529:1914` | the same | E `Behold, the power of the elements!` (chat) in h..h+4, mn 1 mx 1 | M | D7 | dr-hollowblood |
| HB8 | Hollowblood death (say): "My legacy..." | `u0529:1915` | the same | E `My legacy...` (chat) in d..d+4, mn 1 mx 1 | M | D7 | dr-hollowblood |

## 1.12 The zone pull, "ZP"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ZP1 | a boss pulled does not pull the instance's players | no `OnCreatureEnterCombat` (`inst:9-81`) | no pull rule | none: neither side has one; nothing to compare | M | = | none |

## 1.13 The state after a load ("L")

The instance unloads after `Instance.UnloadDelay` with no player in it (20 s on i2 / i3, 30 min on i1, w1, w2); the dead Enchanters
and bosses stay dead (respawn 86400 s, saved with the bind). The C++ count is not saved: after a load `GetData(2)` is 0 and
Searistrasz's `Reset` puts the flame back with all six Enchanters dead; nothing can take it off again (D4). The rows' slot 2 is saved
and the SPAWNED rule (`rows:71`, `rows:103`) keeps the flame off.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | the Enchanter count after a load | 0 (no `Save` / `Load`) | 6 (slot 2 saved) | `.debug instancedata 2` after re-entry (mark `rx`): E `Instance data 2 = 6` in rx..rx+22 | M | D4 | dr-reload |
| L2 | Searistrasz's flame after a load | back on (`sea:39-41` with `GetData(2)` = 0) | off (`rows:103`) | `.go creature 2584790` (SETUP), pick 'Searistrasz', a Lua print of `UnitBuff('target', i)` textures (mark `fl`), and a shot: E the flame visual absent | E | D4 | dr-reload |
| L3 | the dead stay dead after a load | the bind keeps the corpses' respawn | the same | `.go creature 2588797` after re-entry: F `seen 62453 hp` in rx..rx+10 (no live Enchanter at the ring) | M | = | dr-reload |

## 1.14 Quests and loot ("Q")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | Searistrasz's kill counts for 41751 "The Dragonmaw Brood" (kill 62041 x8 and 62072 x1) | base `u0507` | the same | `.quest add 41751` after a self pick (FALLBACK; the giver is asked in section 6 point 13), the second objective read by Lua `GetQuestLogLeaderBoard` after the kill: E `Searistrasz slain: 1/1` (lua) in d..d+10 | M | = | dr-searistrasz |
| Q2 | the bosses' loot (Zuluhed's 41711 at 100 %, ...) | base `creature_loot_template` (20260511053220) | the same | none: loot is data, the same on both worlds | M | = | none |

## 1.15 Trash, paths and data notes ("T")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| T1 | trash rules: Fireseeker 62039 Fire Shield at 50 % (6203901), Veteran 62051 Enrage at 50 % (6205101), Golem 62078 Lock Down at 20 % (6207801), Marauder 62263 Enrage at 40 % (6226301) | base `u0630` | the same | none: base EventAI on both worlds | M | = | none |
| T2 | the Bonespeaker 62036 summons a skeleton (8853) one second after spawn | `u0529:1945-1948` | the same | none: base | M | = | none |
| T3 | the Cavernweb Creepers sneak (22766) and bite (list 62074, 7367) | `u0529` z_special, `u0527` | the same | none: base | M | = | none |
| T4 | Searistrasz and Slagfist walk paths (movement 2) | `u0630` `creature_movement` | the same | none: no card waits on a path; `.go creature` follows the live spot | M | = | none |
| T5 | the trash spell lists | `u0630` `creature_spells` | the same | none: base | M | = | none |
| T6 | Torkon's `script_name` `boss_web_master_torkon` (`u0526b:5`, registered by no code) was cleared by `u0529:1837` | | | none: a data history, fixed (section 6 point 1 confirms '' on every world) | M | = | none |

## 1.16 Areatriggers and objects ("X")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| X1 | the Front Entrance 5343 takes a level-25 player into 816 | base (1.2) | the same | `ENTRANCE` walked in dr-reload: premise `seen` of a map-816 unit within 15 s of the walk | M | = | dr-reload |
| X2 | the Front Exit 5344 takes him out to Wetlands | base | the same | dr-reload walks to -6095.6 -3630.8 241.6: E `.gps` reply `Map: 0 (` in out..out+15 | M | = | dr-reload |
| X3 | the Back Entrance 5346 / Back Exit 5345 | base | the same | none: the same core path as X1 / X2 | M | = | none |
| X4 | the 303 objects: decoration, nodes, campfires | base | the same | none: nothing scripted | M | = | none |
| X6 | the two Reserve Gates stay shut (2020251 flags 33, 2020232 flags 34 with lock 1655); nothing opens them | base (1.2) | the same | none: no script on either side; section 6 point 14 confirms the flags per world | M | = | none |
| X7 | the Chest of Dathronag (lock 57), the treasure chests and the Pedestal of Unity (quest 41774) | base (1.2) | the same | none: loot and quests are data, the same on both worlds | M | = | none |
| X5 | `npc_gowlfang` (`random_scripts_3.cpp`) is another script outside the module and stays in the core | core | core | none: not this dungeon's (section 6 point 15 names its entry) | M | = | none |

## 1.17 What the old card a04 read

a04 / a04c / a04i3 read ZU2 (`start 52042 by 62037` min 2 in 50 s), ZU3 (min 2), ZU5 (in 8 s after the push under 49 %), ZU6 (in
combat within 16 s) and ZU7 (eyes) and, in a04's Kontrola, ZU1, with no world proof; a04 switched the module by the console.

## 1.18 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | the half-health boundary (Gowlfang, Halgan, Searistrasz, Zuluhed) | `GetHealthPercent() <= 50.0f` | EVENT_T_HP param1 49: the truncated percent `<= 49`, under 50 % | none: integer percents cannot say `<= 50.0`; param1 50 would fire under 51 %. The cards push to 45 % | nobody |
| D2 | Bogpaw's Healing Wave target | Gowlfang within 80 yd at `<= 50 %`, or himself if lower (`bog:41-55`) | target 15: the first alive friend in One's hostile references within 80 yd under 50 % (`Unit.cpp:10167-10208`): any trash in the fight, not the lowest (`gen:148-156` says so) | **rows defect, low**: with only Gowlfang or only Bogpaw under half the two agree (BP3, BP4) | nobody (BP5 U) |
| D3 | Zuluhed's souls after Withering Soul | 6.5 s; Debilitated Soul not triggered, retried each update until it takes (`zul:78-90`) | 8 s (`rows:135-136`), triggered, one try under 1000 (alive) | **rows defect, low**: 1.5 s later; deliberate in `gen:173-193` ("once his 6 s channel is over") | dr-zuluhed reads both inside h+5..h+12 (not told apart) |
| D4 | the state after a load | the count is not saved: 0 after a load, Searistrasz takes the flame back with all six dead and nothing takes it off (DR2 item 1) | slot 2 saved: 6, the flame stays off | **module defect, medium** (high if 52249 makes him unkillable: section 6 point 10) | dr-reload L1 (red on C++), L2 (E) |
| D5 | the count's dedupe | by guid (`inst:71-75`) | +1 on each death (`rows:96`) | none: an Enchanter dies once (respawn 86400 s) | EN1 |
| D6 | the restore writes `script_name` and `flags_extra` | | `dragonmaw_retreat_restore.sql:5-10` sets them, though the as_rows changed only `ai_name` | **restore note** (as KC D6): put back `ai_name` only | nobody |
| D7 | the five script-less bosses' lines | silent on a world without the as_rows (negative text ids, `ScriptMgr.cpp:504-509`) | spoken (`rows:139-153`) | **package, not mode**: a base data defect the as_rows repairs for every world it is applied to; a C++ world without it fails TK3-TK5, GK4-GK6, SF4-SF6, BH4-BH6, HB6-HB8 | the five cards, per world (section 6 point 1) |
| D8 | random targets | a random player in sight, falling back to the victim | target 4 (random attacker, flags 257 / 259 / 320), skipped when none (data_flags 16) | none: with One alone both pick One | nobody |
| D9 | when the flame is decided at spawn | `Reset` from the constructor (`sea:17-21`), the unit maybe not yet in the world (DR2 item 2) | SPAWNED after the unit is in the world | U: the outcome is read by SE1 through EN2 / EN4 | nobody (SE9 U) |

Fixed by the rows package dr-rows (trt main 687beabf, GO 80cf9093, 2026-11-02): D3 (new rule 6203705, the souls 6.5 s after Withering Soul, triggered, as DR2; 6203704 retired), D6 (the restore puts back `ai_name` only), D7 (the restore keeps the five bosses' broadcast texts and repoints, rows_lib `repoint_kept`). The `rows:` line cites above are to the line's as_rows before that package.

Equal by construction: every line (the C++ `DoScriptText` of a `script_texts` row, the rows' broadcast text with the same text, chat
type and sound), every spell and timer of the five scripted bosses, the half-health rules' once-per-reset (the C++ flag set on CAST_OK,
the rows' flags 8 re-arming on a failed cast), Gowlfang's threat wipe, the Enchanters' count and the flame's removal at six, the
script-less bosses (no C++), the trash, the quests and the areatriggers.

## 1.19 Under the loaded module (what the as_rows state adds on a C++ world)

On a C++ world the six named units run their C++ (`script_name` wins), so their rows (`rows:68-90`) never run. The Enchanter has no
`script_name` and runs its rule `rows:67` there: `rows:96` writes slot 2 into the C++ instance, which has no `SetData` (nothing
happens); `rows:97` asks 816004, whose type 34 reads the C++ `GetData(2)` (the same count) and whose aura half reads Searistrasz,
whose flame the C++ hook already took off in the same death (`inst:44` runs inside the kill, the rows step at the next map update,
`Map.cpp:2543-2552`): the line is not said twice. `rows:98` finds no aura. EN2's `mx 1` on a C++ world carrying the as_rows is the
reader. The five script-less bosses' lines speak on such a world (D7).

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a04 (161 lines, one session: module unload, rows legs, module load, C++ legs) | Zuluhed: ZU2, ZU3 (min 2 in 50 s), ZU5, ZU6, ZU7 (eyes), Kontrola ZU1; bot Two for B61 | partly: `console = "module unload"` / load (no longer allowed), no world proof, ZU7 by eyes, ZU6 "in combat within 16 s" (not bounded to the push) | **removed**: rewritten into dr-zuluhed |
| a04c (113 lines, the C++ twin, i2) | the same, no module lines | yes for its world; the twin form is gone | **removed**: dr-zuluhed runs on both worlds |
| a04i3 (107 lines, the rows twin, i3) | the same on the rows | the same | **removed**: dr-zuluhed runs on both worlds |

Rewritten 1 (dr-zuluhed, from the three; Two's bot lines from a04c kept: `.bot summon Two`, `.bot role Two dps`, `.bot attack Two`, the
`party1` near read), new 11 (the other cards of section 5), removed 3 (none kept). `retire` removes `Dragonmaw-Retreat/Zuluhed/{a04,
a04c,a04i3}` and their `MAP.tsv` (lines 138-140) / `INDEX.md` (lines 7-9) entries.

## 3. Gap classes (every E and U line)

- **E** (1): L2, the flame after a load. A Lua print of the target's buff textures is tried beside the shot; if it names the flame's
  texture on a C++ run, L2 becomes M (section 7).
- **U** (4): W3 (which C++ world carries the as_rows: no run-time read; section 6 point 1), SE9 (the order inside the constructor),
  GW4 (a threat wipe with one unit on the list), BP5 (the order of One's hostile references).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), a level 60 warrior at his level, `.god on` in the Setup, for every card but dr-zuluhed.
The bosses are level 26-32: One's swing would kill them inside their read windows, so after the pull One stops attacking (`StopAttack()`
in Lua) and stands in melee; with One the only unit on its list the boss keeps him and casts at him. The spells are read on the wire
(`X by Y`, sent whether the spell lands, misses or is resisted); what a spell does to One is not read.

dr-zuluhed: `party = ["One", "Two"]`, `group = true`, `companion = [{ name = "Two", role = "dps" }]` (B61: Soul Domination needs a
second unit on Zuluhed's threat list), Two the immortal bot as in a04c (`.bot summon Two`, `.bot role Two dps`, `.bot attack Two`; One
drops GM out of Two's reach before the attack: a bot is frozen while its master is GM). The group's bind outlives `.instance unbind`:
Two leaves the group before One's unbind and is summoned after it (a04c's Krok 3 finding).

GM only for the setup and the reads (`.gm on/off`, `.god on`, `.instance unbind 816`, `.go creature|xyz`, `.damage`, `.quest add`,
`.debug instancedata`, `.npc aiinfo`, `.gps`), each that stands in for a player act marked `# FALLBACK`.

## 5. Card plan (12 cards)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| dr-gowlfang | `Gowlfang` | i2 (or i1 / w2) | i3 (or w1) | Setup; Fight; Half; Bogpaw; Death | W1, W2, GW1-GW3, GW5, BP1-BP4 | 140 s |
| dr-broodmother | `Broodmother` | i2 | i3 | Setup; Fight; Death | W1, W2, BM1, BM2 | 70 s |
| dr-torkon | `Torkon` | i2 | i3 | Setup; Fight; Half; Death | W1, W2, TK1-TK5 | 90 s |
| dr-garlok | `Garlok` | i2 | i3 | Setup; Fight; Half; Death | W1, W2, GK1-GK6 | 90 s |
| dr-halgan | `Halgan` | i2 | i3 | Setup; Fight; Half; Death | W1, W2, HR1-HR6 | 90 s |
| dr-slagfist | `Slagfist` | i2 | i3 | Setup; Fight; Half; Death | W1, W2, SF1-SF6 | 90 s |
| dr-blackheart | `Blackheart` | i2 | i3 | Setup; Fight; Half; Death | W1, W2, BH1-BH6 | 100 s |
| dr-hollowblood | `Hollowblood` | i2 | i3 | Setup; Fight; Half; Death | W1, W2, HB1-HB8 | 100 s |
| dr-enchanters | `Searistrasz` | i2 | i3 | Setup; Enchanters 1-5; Enchanter 6 | W1, W2, EN1-EN5, SE1 | 150 s |
| dr-searistrasz | `Searistrasz` | i2 | i3 | Setup; Fight; Half; Death | W1, W2, SE3-SE8, Q1 | 130 s |
| dr-zuluhed | `Zuluhed` | i2 | i3 | Setup; Party; Fight; Half; Death | W1, W2, ZU1-ZU8 | 200 s |
| dr-reload | `_dungeon` | i2 only | i3 only | Setup; Done; Out; In; Reads | W1, W2, L1-L3, X1, X2 | 160 s (+ the wait) |

Twelve cards, none built. Every card runs on both worlds and is written to the C++. Expected reds: dr-reload L1 on the C++ world (D4,
until DR2 item 1), L2 by eyes there; the five script-less bosses' line checks on any C++ world that does not carry the as_rows (D7,
section 6 point 1: a data fact of that world, not a module or rows defect). No red is expected on the rows world.

### 5.1 Card spec for `dr_cards.py`

Write `test-cases/Dragonmaw-Retreat/dr_cards.py` on the pattern of `Karazhan-Crypt/kc_cards.py` (`jstr` ... `render`, `write_card`,
`update_map`, `pick`, `pick_alive`, `gm_kill`, `hp_to`, `new_instance`, `lab_proof`, `pull_loops`, `engage_at_spawn`, `esc`, `trtq`,
`trtal`, `trtheard`, `FERR`). `OUTSIDE`, `UNBIND`, `ENTRANCE` as in 1.3; W2's unit is Gowlfang 2584734. Each card's `[card]`: `dungeon
= "Dragonmaw Retreat"`, `suites = ["Dragonmaw Retreat"]`, `covers = ["modules/mod-dragonmaw-retreat/"]`, `depends` = the module,
`rows:DragonmawRetreat`, `trt:crates/trt/`; a header comment naming its C++ run and its rows run (5). Quotes cite the row ids. English
text. `retire` removes `Zuluhed/a04`, `Zuluhed/a04c`, `Zuluhed/a04i3` and their `MAP.tsv` / `INDEX.md` entries.

Rules every card keeps (Karazhan Crypt's 5.1 and its rounds folded in):
- **Setup premises, said, with room.** Every Setup states its premises as `premise=True` checks: the unbind answered from outside (a
  new instance), W1 (either value), W2 (either class), the boss's `seen <entry> hp` at the hop. W1 and W2 wait for their replies
  (`wait_for` 20 s) and their windows are 22 s. `lab_proof` puts a `.gps` round trip between the pick and `.npc aiinfo`. A premise
  failure is "nelze posoudit".
- **Matchers fit both modes.** A chat clause holds the literal text both the C++ (`DoScriptText` of the `script_texts` row) and the
  rows' broadcast carry (the texts are the same, `u0529:1876-1904` against `rows:29-61`); a sound is `sound 2d N`; a spell is `X by Y`
  (a cast-time spell may be `start X by Y`, never for a triggered one); an aura is `aura+|aura- <spell> <entry>`. The W2 matchers are
  class substrings (`boss_gowlfangAI`, `CreatureEventAI`): `typeid` names differ between MSVC and gcc around them.
- **A line that can come before its window opens** (a death line racing the kill's mark, an aggro line racing `a`) is read from chat
  memory too: `trtheard('<text>')` (a frame on `CHAT_MSG_MONSTER_YELL|SAY|EMOTE` armed in the Setup) at the step's end, E `heard=1`.
  Every aggro window starts at `p` (before the pull), not at `a`.
- **The pull is at the spawn.** One hops `.go creature <guid>` (GM on), `.gm off` there, targets the boss and holds melee
  (`engage_at_spawn`: `{ melee = true }`, mark `p` before, `a` on the first `attack start by <entry>` by `wait_for`; `pull_loops` with
  the GM hit `.damage 1 1 585` after 10 s as the FALLBACK), then `StopAttack()` at once (the level gap, section 4). No computed stand
  point. A GM is off threat lists: nothing is pulled or read for combat while GM is on.
- **Half health.** `hp_to 45` (FALLBACK, a GM `.damage` to 45 % of `health_max`) after the Fight step's windows, mark `h` on the
  `.damage` reply. The half-health checks are `mx 1` (once per reset); a second push to 30 % inside the Half step (mark `h2`) with F on
  the same lines in h2..h2+4 shows they stay spent (D1's once).
- **Kills.** A boss's death is a gated kill (`until` on `UnitName('target')`, `.damage <health_max> 1 585`, FALLBACK) after its read
  windows, mark `d`. Trash the card does not fight dies by `gm_kill` (FALLBACK). `.respawn` is never used.
- **Names.** trt replaces the whole words One / Two / Three in every card string with the slot's name; no Dragonmaw Retreat unit name
  carries one, but every by-name pick goes through `esc` all the same.
- **Timers.** No path is waited on. The unload delay is 20 s on i2 / i3 and 30 min on i1, w1, w2: dr-reload runs on i2 / i3 only.
- FERR from Setup in every card; `.god on` One never dies.

**dr-gowlfang** (W1, W2, GW1-GW3, GW5, BP1-BP4), timeout 280.
- Setup: `OUTSIDE`, `UNBIND`, `ENTRANCE` (new instance, mark `in`), W1, `.go creature 2584734` (SETUP), W2, `seen 62057 hp` and `seen
  62056 hp` premises, `trtheard` armed.
- "Fight": `engage_at_spawn` on Gowlfang (marks `p`, `a`), `StopAttack()`, premise E `attack start by 62056 on player` in p..a+10
  (Bogpaw joins; section 6 point 8), hold to a+12. Checks: GW1, BP1, BP2.
- "Half": `hp_to 45` on Gowlfang (mark `h`), hold to h+14; then `hp_to 30` (mark `h2`). Checks: GW2, GW3, BP3; F GW2 / GW3 in
  h2..h2+4.
- "Bogpaw": after BP3's heal, pick 'Bogpaw Truthsay', `hp_to 40` (mark `hb`), hold to hb+14. Check: BP4. Then Bogpaw by a gated kill.
- "Death": pick 'Gowlfang', the gated kill (mark `d`), `trtheard('Mosshide is mine')`. Check: GW5.

**dr-broodmother** (W1, W2, BM1, BM2), timeout 200. Setup (hop 2584915), "Fight" (`engage_at_spawn`, `StopAttack()`, hold to a+12),
"Death" (gated kill). Checks: BM1, BM2. No lines (none in any source).

**dr-torkon**, **dr-garlok**, **dr-slagfist**, **dr-blackheart**, **dr-hollowblood** (each W1, W2 and its six or eight rows), timeout
240. One shape: Setup (hop 2584972 / 2584836 / 2584745 / 2585059 / 2585105; `trtheard` armed), "Fight" (`engage_at_spawn`,
`StopAttack()`, hold to a+18; Hollowblood's to a+18 covers his 13-15 s Lightning Bolt, Blackheart's his 13-15 s Rend), "Half" (`hp_to
45`, mark `h`, hold to h+5; `hp_to 30`, mark `h2`, F the half line in h2..h2+4), "Death" (gated kill, mark `d`, `trtheard` of the death
line). Each line check carries the quote "D7: needs the as_rows on this world". Torkon: the two Creepers 2585464 / 2585465 beside him
die by `gm_kill` in the Setup (FALLBACK: their Sneak and bite are not the card's). Slagfist walks a path: the hop follows him.

**dr-halgan** (W1, W2, HR1-HR6), timeout 240. The same shape (hop 2584748). Fight to a+12 (HR2, HR3), Half (HR4, HR5), Death (HR6).

**dr-enchanters** (W1, W2, EN1-EN5, SE1), timeout 360.
- Setup: new instance, W1, W2, `.debug instancedata 2`: premise E `Instance data 2 = 0`, `trtheard` armed.
- "Enchanters 1-5": per Enchanter in the order 2588795, 2588796, 2588799, 2588800, 2588798: `.go creature <guid>` (SETUP), `gm_kill`
  of every other hostile unit within 20 yd (FALLBACK), `.gm off`, pick 'Dragonmaw Enchanter', melee until dead (played: a level 31,
  3190 hp unit), mark `k<n>` on the kill, `.debug instancedata 2`, `.gm on`. Checks: EN1 (n = 1..5), EN5.
- "Enchanter 6": the same for 2588797 (41 yd from Searistrasz's spawn), mark `k6`, `.debug instancedata 2`, hold to k6+6,
  `trtheard('enchanted flame has left')`. Checks: EN1 (6), EN2, EN3, EN4, SE1 (EN2 / EN4 green means the flame was on him).

**dr-searistrasz** (W1, W2, SE3-SE8, Q1), timeout 320.
- Setup: new instance, W1, W2, `.quest add 41751` after a self pick (FALLBACK), the six Enchanters by `.go creature <guid>` and
  `gm_kill` (FALLBACK: dr-enchanters plays them), `.debug instancedata 2`: premise E `Instance data 2 = 6`; premise E `The enchanted
  flame has left!` (chat) in the Setup (the flame is off for the fight), `.go creature 2584790` (SETUP), `seen 62072 hp`.
- "Fight": `engage_at_spawn` (marks `p`, `a`), `StopAttack()`, hold to a+10. Checks: SE3, SE4, SE5, SE6.
- "Half": `hp_to 45` (mark `h`), hold to h+5; `hp_to 30` (mark `h2`). Checks: SE7; F SE7's line in h2..h2+4.
- "Death": the gated kill (mark `d`), `trtheard('Free, once again')`, the Lua leaderboard read waited for (1 s x 10). Checks: SE8, Q1.

**dr-zuluhed** (W1, W2, ZU1-ZU8), timeout 420.
- Setup: Two removed from the group, `OUTSIDE`, `UNBIND`, Two summoned and grouped again (a04c), `ENTRANCE`, W1, W2 (at Gowlfang),
  `.go creature 2584835` (SETUP), `seen 62037 hp`.
- "Party": `.bot role Two dps`, the `party1` near read: premise E `party1=Two near=yes` (lua).
- "Fight": `.gm off` out of Two's reach, the pull (marks `p`, `a`), `StopAttack()`, `.bot attack Two`, hold to a+30. Checks: ZU1, ZU2,
  ZU3.
- "Half": `hp_to 45` (mark `h`), hold to h+13; `hp_to 30` (mark `h2`). Checks: ZU4, ZU5, ZU6, ZU7; F ZU4 / ZU5 in h2..h2+4.
- "Death": the gated kill (mark `d`), `trtheard('will never be destroyed')`. Check: ZU8.

**dr-reload** (W1, W2, L1-L3, X1, X2), timeout 420. i2 / i3 only.
- Setup: new instance, W1, W2.
- "Done": the six Enchanters by `.go creature <guid>` and `gm_kill` (FALLBACK), `.debug instancedata 2`: premise E `Instance data 2 =
  6`.
- "Out": walk into 5344 (`.go xyz -6095.6 -3630.8 241.6 816` first, SETUP), mark `out`, `.gps`: E `Map: 0 (` (X2); wait 25 s outside
  (the 20 s unload).
- "In": walk into 5343 (`ENTRANCE`, no unbind), mark `rx` on the first `seen` (X1).
- "Reads": `.debug instancedata 2` (L1); `.go creature 2588797`: F `seen 62453 hp` (L3); `.go creature 2584790`, pick 'Searistrasz',
  the Lua buff print (mark `fl`), a shot (L2, E).

## 6. Open SELECTs (the lab, read-only)

Fifteen points, one per open question. Run each on the world DB of i1, i2, w2, i3 and w1 and answer per world in
the port notes, then a section 9.x here. Points 1, 2, 3 and 10 matter first.

1. Which worlds carry the as_rows (W3, D7) and the templates the cards rely on:
   ```sql
   SELECT `entry`, `ai_name`, `script_name`, `flags_extra`, `unit_flags`, `spell_list_id`, `auras`, `health_max` FROM `creature_template` WHERE `entry` IN (62037, 62038, 62056, 62057, 62066, 62067, 62068, 62069, 62070, 62071, 62072, 62074, 62453) ORDER BY `entry`;
   SELECT COUNT(*) AS `as_rows_texts` FROM `broadcast_text` WHERE `entry` IN (6203801, 6206701, 6206801, 6207001, 6207101, 6245301);
   SELECT `id`, `dataint` FROM `creature_ai_scripts` WHERE `id` IN (6203801, 6206701, 6206801, 6207001, 6207101) ORDER BY `id`;
   ```
2. The instance script per world; with it the latest startup log's `[mod-dragonmaw-retreat]` line and any `Script not found` or `out of
   range broadcast text id` line naming 816 / 62xxx:
   ```sql
   SELECT `entry`, `script_name` FROM `map_template` WHERE `entry` = 816;
   ```
3. The conditions the rows read (816001-816004, and 1000 of the generic script):
   ```sql
   SELECT * FROM `conditions` WHERE `condition_entry` IN (1000, 816001, 816002, 816003, 816004) ORDER BY `condition_entry`;
   ```
4. The EventAI rules per world (the base rules beside the package's):
   ```sql
   SELECT * FROM `creature_ai_events` WHERE `creature_id` IN (62037, 62038, 62056, 62057, 62066, 62067, 62068, 62069, 62070, 62071, 62072, 62453) ORDER BY `creature_id`, `id`;
   ```
5. Their steps and the souls' generic script:
   ```sql
   SELECT * FROM `creature_ai_scripts` WHERE `id` IN (SELECT `id` FROM `creature_ai_events` WHERE `creature_id` IN (62037, 62038, 62056, 62057, 62066, 62067, 62068, 62069, 62070, 62071, 62072, 62453)) ORDER BY `id`, `delay`, `priority`;
   SELECT * FROM `generic_scripts` WHERE `id` = 6203704 ORDER BY `delay`, `priority`;
   ```
6. The texts the matchers quote (text, chat type, sound) on both paths:
   ```sql
   SELECT * FROM `script_texts` WHERE `entry` BETWEEN -1999908 AND -1999880 ORDER BY `entry` DESC;
   SELECT * FROM `broadcast_text` WHERE `entry` IN (6203701, 6203702, 6203703, 6203704, 6203801, 6203802, 6203803, 6205701, 6205702, 6205703, 6206701, 6206702, 6206703, 6206801, 6206802, 6206803, 6206901, 6206902, 6206903, 6207001, 6207002, 6207003, 6207101, 6207102, 6207103, 6207201, 6207202, 6207203, 6245301) ORDER BY `entry`;
   ```
7. The spawns the cards hop to (position, respawn, movement), and that 816 holds the 462 of `u0630`:
   ```sql
   SELECT * FROM `creature` WHERE `guid` IN (2584734, 2584735, 2584745, 2584748, 2584790, 2584835, 2584836, 2584915, 2584972, 2585059, 2585105, 2585464, 2585465, 2588795, 2588796, 2588797, 2588798, 2588799, 2588800) ORDER BY `guid`;
   SELECT COUNT(*) FROM `creature` WHERE `map` = 816;
   ```
8. Whether Bogpaw is linked to Gowlfang (the Fight premise of dr-gowlfang) and the Creepers to Torkon:
   ```sql
   SELECT * FROM `creature_linking` WHERE `guid` IN (2584734, 2584735, 2584972, 2585464, 2585465) OR `master_guid` IN (2584734, 2584735, 2584972);
   ```
9. The spell lists (targets, timers; any lab change), the Enchanters' list included:
   ```sql
   SELECT * FROM `creature_spells` WHERE `entry` IN (62038, 62066, 62067, 62068, 62070, 62071, 62074, 62453) ORDER BY `entry`;
   ```
10. What Enchanting Flames does (D4's severity: an immunity would make a C++ Searistrasz unkillable after a load) and the souls'
    cast / channel times (ZU6's window):
    ```sql
    SELECT * FROM `spell_template` WHERE `entry` IN (52249, 52042, 52044, 52045, 52046, 8715, 22884, 21392);
    ```
11. Whether 816 has saved slots (L1 on the rows world):
    ```sql
    SELECT * FROM `instance_data_slot` WHERE `map` = 816;
    ```
12. The four areatriggers (X1-X3):
    ```sql
    SELECT * FROM `areatrigger_teleport` WHERE `id` IN (5343, 5344, 5345, 5346) ORDER BY `id`;
    SELECT * FROM `areatrigger_template` WHERE `id` IN (5343, 5344, 5345, 5346) ORDER BY `id`;
    ```
13. Quest 41751 (Q1): its races, objectives and giver:
    ```sql
    SELECT `entry`, `Title`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOCount1`, `ReqCreatureOrGOId2`, `ReqCreatureOrGOCount2` FROM `quest_template` WHERE `entry` = 41751;
    SELECT * FROM `creature_questrelation` WHERE `quest` = 41751;
    SELECT * FROM `gameobject_questrelation` WHERE `quest` = 41751;
    ```
14. Every object on 816 that is not decoration or a campfire (X6, X7: the gates' flags and state, the chests' locks):
    ```sql
    SELECT g.`guid`, g.`id`, g.`state`, g.`spawn_flags`, t.`type`, t.`name`, t.`faction`, t.`flags`, t.`data0`, t.`data1`, t.`data2` FROM `gameobject` g JOIN `gameobject_template` t ON t.`entry` = g.`id` WHERE g.`map` = 816 AND t.`type` NOT IN (5, 8) ORDER BY g.`guid`;
    ```
15. Which entry `npc_gowlfang` belongs to (X5), and any other script name on a map-816 entry:
    ```sql
    SELECT `entry`, `name`, `script_name` FROM `creature_template` WHERE `script_name` = 'npc_gowlfang' OR (`entry` IN (SELECT DISTINCT `id` FROM `creature` WHERE `map` = 816) AND `script_name` <> '');
    ```

`Instance.UnloadDelay` is known (20000 on i2 / i3, 1800000 on i1 / w1 / w2): no SELECT.

## 7. Notes for the first runs (guesses, said)

- `StopAttack()` after the pull: if the boss leaves One (evade) with no damage taken, the builder keeps the swing and lets the windows
  run on a boss with a raised `health_max` (`.modify hp` sets health and max), said as a FALLBACK. No card needs more than 30 s of fight
  before its half push.
- dr-gowlfang: Bogpaw is 3.7 yd from Gowlfang; if he does not join at the pull (no link, section 6 point 8), the builder pulls him by a
  click on him after Gowlfang's (`.gm off` there), and BP1 / BP2's windows hang on his own `attack start`.
- BP3: Gowlfang at 45 % is the only friend under half; the rows' target 15 walks One's hostile references (both bosses), so the trash
  must not be in the fight: the Setup's hop lands at the spawn, away from any pack. If trash joins, BP3 may heal it (D2): a red with a
  `hit on <other entry>` is D2, not a parity failure of BP3.
- EN3 / the other sounds: the C++ `DoScriptText` and the rows' broadcast both play the text's sound through `PlayDirectSound`
  (`sound 2d`); if the wire shows no `sound 2d 60526` on both worlds, EN3 goes U and the line stays the reader.
- EN4: the sixth Enchanter is 41 yd from Searistrasz's spawn, but he walks a path; if `aura- 62072 52249` is missing on both worlds,
  the card reads it after a `.go creature 2584790` hop is not possible (the removal is past): EN2 (the line needs the flame) stays the
  reader and EN4 goes E (a shot).
- L2: `UnitBuff('target', i)` lists a hostile unit's visible buffs by texture; if Enchanting Flames is hidden (no icon), the print is
  empty on both worlds and L2 stays E (the shot of the flame visual). If it names a texture on the C++ run and none on the rows run, L2
  is M from the second run on.
- ZU2: a04 saw `start 52042 by 62037` twice in 50 s with Two in the fight. Two must be on Zuluhed's list before 6 s (`.bot attack Two`
  right after `a`).
- ZU6: the rows' Debilitated Soul is triggered and comes at 8 s; the C++ one is cast at 6.5 s if Zuluhed is free, later if Withering
  Soul is still channelling (section 6 point 10 gives the channel). h+12 covers a 6 s channel plus the retry.
- The Reserve Gate 2020251 stands 95 yd north of Searistrasz's spawn, shut and unusable (X6). If his hall turns out to lie behind
  it only (no open way from the back entrance or the ring), a hop to him passes a shut door: the first dr-enchanters run says so in
  its shot of the hall, and the gate then becomes a question for the maintainer (a data barrier, not a card matter).
- Twelve cards make twelve new instances: at most 5 an hour per account, so the lab spaces them.

## 8. Coverage check (Opus, 2026-11-02)

Board task DR1 box 1. An independent inventory of map 816 from the updates (map 816 is not in `sql/base`): every `creature` entry on
816 after `u0630` (26 entries, 462 spawns), its `ai_name`, `script_name`, spell list, aura and path; every `gameobject` on 816 by
template type (303: two shut gates, chests, a quest pedestal, none scripted); `areatrigger_teleport` / `_template` to, from or on 816; the quests that count a map-816 unit
(41751 only); against the module C++ (six names, `inst` and five boss files) and the d6 as_rows at 3d7998c15.

### 8.1 Every row to its card

Read by a card: W1, W2, EN1-EN5, SE1, SE3-SE8, GW1-GW3, GW5, BP1-BP4, HR1-HR6, ZU1-ZU8, BM1, BM2, TK1-TK5, GK1-GK6, SF1-SF6, BH1-BH6,
HB1-HB8, L1-L3, Q1, X1, X2.
No card: EN6, EN7, SE2, ZP1, Q2, T1-T6, X3-X7 (each with its reason); U: W3, SE9, GW4, BP5.

### 8.2 Rows defects and module defects

Rows defects (trt, `dragonmaw_retreat.py` and the restore):
- D2 (low): Bogpaw's Healing Wave by target 15 heals the first friend under half in One's hostile references, not Gowlfang or himself
  by the lower. A closer form: two rules, one on Gowlfang (`TARGET_T_CREATURE_WITH_GUID` 2584734 under a "Gowlfang under 50 %"
  condition) and one on himself, ordered by a condition on the lower; or accept and keep the generator's note.
- D3 (low): the souls 8 s after Withering Soul against the C++'s 6.5 s; the generator chose it for the channel. Keep unless section 6
  point 10 shows a channel under 6.5 s.
- D6 (restore note): put back `ai_name` only.
- D7 is not a rows defect: the base TALK steps of the five script-less bosses point at negative ids the core cannot say; the as_rows'
  repoint repairs them. It belongs in the base (or d6's permanent data), so a world without the package is not silent; filed here so
  the five cards' reds on such a world are read right.

Module defects, the **DR2 list** (a fix on a branch off fork/1181dev; none needs the same fix in the rows):
1. `inst:9-81` no `Save` / `Load` of the Enchanter count (D4, L1, L2): after an unload the count is 0, the Enchanters stay dead, and
   Searistrasz's `Reset` (`sea:39-41`) puts Enchanting Flames back with nothing left to take it off. Fix: save and load slot 2 (the
   `GenericInstanceData` form), or count the dead Enchanters on `OnCreatureCreate`. The rows save slot 2 already: no rows fix.
2. `sea:17-21` `Reset` is called from the constructor, so the flame's cast (`sea:39-41`) may run before the unit is in the world and
   be lost (the B119 form). Unverified (SE9 U); fix: decide the flame in `JustRespawned` / the first `UpdateAI`, or from the instance's
   `OnCreatureCreate`. The rows' SPAWNED waits for the world: no rows fix.
3. Dead code: `GetData64(DATA_SEARISTRASZ_GUID)` (`inst:58-64`) is called by nobody; the guid is kept as a `uint64`, not an
   `ObjectGuid`; `h` declares SAY ids -1999883..-1999897 and NPC ids for Torkon, Garlok, Hollowblood, Blackheart, Slagfist,
   Broodmother and the Creeper that no code uses (their lines are base rows). Remove. No rows fix.
4. `zul:53-66`, `zul:78-90`: Soul Domination falls back to the victim when no player is in sight, which can be a pet (a charm on a
   pet); Debilitated Soul is cast non-triggered and retried every update, so a silenced Zuluhed holds Empowered Soul back until the
   silence ends. Low; align (triggered, one try) or keep and say so. The rows already cast it triggered once: no rows fix.

Not a module defect: Torkon's `script_name` `boss_web_master_torkon` (`u0526b:5`), registered by no code, already cleared in data
(`u0529:1837`, T6).

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every line has `mn 1 mx 1` (falls on silence and on a double, 1.19); every half-health rule has a second push with F (falls if it fires again); EN5 falls if the flame leaves early; L1 falls on a lost count (red on C++ by design, D4); L3 falls on a respawned Enchanter; the spell checks fall when a cast is missing from its window |
| 2. GM-set vs played | played: every pull (an engage at the spawn), the six Enchanter kills in dr-enchanters, the walks out through 5344 and in through 5343. GM-set: the half-health pushes and the boss kills (gated, after their windows), the Enchanters in dr-searistrasz / dr-reload (dr-enchanters plays them), the quest add, the trash near a hop |
| 3. places a player cannot reach | every hop is to a spawn (`.go creature` follows the pathing bosses) or to a trigger's landing; the two Reserve Gates are shut for good (X6) and stand off every boss's spawn, so a hop to a boss does not stand for opening one (section 7 asks the first runs to confirm the Searistrasz hall is reached without 2020251) |
| 4. which world | W1 (the store) and W2 (the module's class at Gowlfang) in every Setup; the package on a C++ world (W3) is section 6 point 1; the header names each card's C++ and rows run |
| 5. shortcut kills | every boss is fought to the end of its read windows, then a gated kill; One stops his swing so the windows are not cut short by the level gap |
| 6. anchored windows | every window hangs on `p`, `a`, `h`, `h2`, `hb`, `d`, `k<n>`, `out`, `rx`, `fl`, set by the act or a `wait_for` |
| 7. scaled | nothing scaled; the 86400 s respawn is not waited on |
| 8. what the card does not see | the U rows (section 3) and L2's flame (eyes); what a spell does to One; Gowlfang's threat wipe |
| 9. console errors | FERR from Setup in every card; the 15 `out of range broadcast text id` load errors of a world without the as_rows are startup lines, not run lines (section 6 point 2) |
| 10. staleness | `depends` = the module, `rows:DragonmawRetreat`, `trt:crates/trt/` |

## Mechanic count

95 rows: M 90, E 1 (L2), U 4 (W3, SE9, GW4, BP5) (W1-W3, EN1-EN7, SE1-SE9, GW1-GW5, BP1-BP5, HR1-HR6, ZU1-ZU8, BM1-BM2, TK1-TK5,
GK1-GK6, SF1-SF6, BH1-BH6, HB1-HB8, ZP1, L1-L3, Q1-Q2, T1-T6, X1-X7). 74 M read by a card (and L2 by eyes), 16 M with no card (EN6,
EN7, SE2, ZP1, Q2, T1-T6, X3-X7). D: 9 (D1-D9; rows defects D2, D3; module defect D4; restore note D6; package D7). DR2: 4 items.
Cards: 12 (dr-gowlfang, dr-broodmother, dr-torkon, dr-garlok, dr-halgan, dr-slagfist, dr-blackheart, dr-hollowblood, dr-enchanters,
dr-searistrasz, dr-zuluhed, dr-reload), none built. Old cards: a04, a04c, a04i3 removed (rewritten into dr-zuluhed).

## 9. Review

Done: the Opus review (DR1 box 2), section 9.1; the lab’s section 6 answers are read into it.

### 9.1 Opus review (DR1 box 2, 2026-11-02)

Read against `gaps-checklist.md`, the lab’s section 6 (the port notes, team notes), the module at DR2 a65f35dbf
(`mod-dragonmaw-retreat/src`: instance, Searistrasz, Zuluhed, Bogpaw), `dragonmaw_retreat_as_rows.sql` and trt's wire writer; GC's 9.1
as the model. Cards regenerated, lint 12 clean, the 12 dry runs resolve, `dr_cards.py --check` up to date. Cards are worded to the C++
with DR2 (slot 2 saved, the flame decided in world, Soul Domination on players only, 52045 / 52046 cast once, triggered).

| # | Finding | Blocking | Fix |
|---|---|---|---|
| F1 | EN4 (E), EN5 (F) and ZU7 read `aura- 52249 62072` / `aura+ 52046 62037`; the wire writes the unit first (`aura+ <entry> <spell>`, as `aura- 15928 28160` elsewhere): EN4 and ZU7 could never be green, EN5's forbid could never fall | yes | `aura- 62072 52249`, `aura+ 62037 52046` (cards and SHEET rows) |
| F2 | the second-push forbids (the half line of Gowlfang, Torkon, Garlok, Halgan, Slagfist, Blackheart, Hollowblood, Searistrasz, Zuluhed) are chat forbids with no chat line sure to fall in g0..ge: the judge cannot read the silence | yes | a `.gps` read (`gps_probe`, waited for `X: `) before `ge`: its reply is the window's chat line |
| F3 | GW2, HR4, ZU4 counted `spell X by Y` mx 1; the hit lines are one per target (ZU4's 52044 with Two in it writes two); with DR2 52045 / 52046 are triggered: no `start` line, and 52046's hit line is not sure | yes | GW2 / HR4 / ZU4 read `start X by Y` mx 1, their forbids `X by Y`; ZU6 `spell 52045 by 62037` mn 1; ZU7 reads the aura (mn 1), the 52046 spell line is dropped |
| F4 | B345: One stood on the exact spot before the pull at Slagfist (stand off: he paths), Searistrasz (no stand) and each of the six Enchanters (dr-enchanters) | yes | `back_off`: a pick, `{ step_back = 4 }` (a player's walk, no GM) after the hop, before `.gm off` |
| F5 | dr-enchanters' 30 yd `kill_around` spared only Enchanters: a pathing Searistrasz near the fifth or sixth spawn died to it, and EN2-EN4 read a corpse | yes | keep `Dragonmaw Enchanter|Searistrasz` |
| F6 | the `seen <entry> hp` premises had `within = 60` after `in`; dr-searistrasz's six Enchanter hops and dr-zuluhed's bot setup come first, so a slow world ran the window out: `nelze posoudit` by setup | yes | the premises run to the Setup's end mark `su` |
| F7 | X2 read `Map: 0`, which the `.gps` reply's height line `(Map: 0 VMap: 0)` matches on any map | yes | X2 `Map: 0 (`, X1 `Map: 816 (` |
| F8 | dr-reload had no proof that the instance unloaded: L1 (6) is green with no load at all on rows and on DR2 | yes (meaning) | the witness 2816001 (entry 3002965, portal doodad, type 5, DB state 1, on the Front Exit trigger: never `.go object`): `.gobject toggle` + `.gobject info` premise `GO State: 0` at the exit hop, premise `GO State: 1` first in Reads (9.8 yd from the landing) |
| F9 | L1, L2 and the dr-reload header said "red on the C++ world" (D4); DR2 a65f35dbf saves slot 2 and decides the flame in world | no | reworded: red only on a C++ build before DR2 |
| F10 | BP3: the rows' heal can come at h+11 (timer) + 3 s (cast) against a window to h+15 | no | Gowlfang's Half holds 18 s |
| F11 | dr-enchanters: six played kills with the new back-off ran close to the 360 s time-out | no | time-out 420 |

Risks settled from source, kept as they are:
- D2 (trash takes Bogpaw's heal): only the pushed units are under 50 %; a trash unit that joins stays at full health, so neither the
  C++ (`SelectHealingTarget`: Gowlfang at or under 50 %, else himself) nor the rows (target 15, 80 yd, under 50 %) picks it.
- `.go creature` onto a dead Enchanter's spawn: the DB position is used when the live creature is not there; dr-searistrasz and
  dr-reload land on the spot either way.
- Q1's `.damage` kill credit: `.damage` deals the damage with One as the attacker (One is GM off since the pull), so the kill
  credits quest 41751; 230 point 13: RequiredRaces 0 and empty objective texts, so the log reads `Searistrasz slain: 1/1`.
- Halgan's aura 22650: a visual (230: Echo of Gerastrasz, Time Anomaly, Crypt Fearfeaster carry it too); no check reads it.
- Fear (8715 3 s, 22884 4 s) and Soul Domination on One: the card's Lua runs through a fear (the client keeps ticking), `.damage` is a
  chat command; a04 saw 7 of 7 Soul Domination casts resisted at level 60; with DR2 the C++ takes players only.
- Torkon's two Creepers: `kill_around` at 11.1 yd under GM on (a GM sees stealth); one that joins later fights a god, no window reads 62074.
- ZU2's count of 2 in a..a+32: the C++ retries every update, the rows re-arm (flags 9, 14-18 s), so the second cast comes by about a+26.
- Enchanting Flames 52249 is -96 % damage taken, not an immunity (230 point 10): D4's severity is medium, the kills still land.
- D7: all five worlds carry the as_rows (230 point 1): the line checks of the five script-less bosses are green on every world.

Data notes (for the rows package and 230, no card change):
- i2 / w2 carry half-health param1 50 (i1 and the rows worlds 49: D1 drift), and generic script 6203704 without condition 1000; only
  i3 / w1 have event_flags 1 on 6207204. The pushes to 45 % sit outside the 49/50 boundary, so no card reads the difference.
- 230 counts 29 gameobjects on map 816 (section 1.4 and X4 say 303, from the dump `u0529`): X4 has no card; the dump count is to be
  checked against the world before X4 is read.
- The i1 / i2 latest logs predate build ab49185d (230 point 14): the first C++ run is on a build with DR2 or names the build.

Risks for the first lab round:
- EN4: Searistrasz paths; the sixth Enchanter's wire must see him (42 yd from his spawn) when the flame goes. If the hall lies behind
  the shut Reserve Gate only (X6), EN4 is red on both worlds: a data barrier, not a module or rows defect.
- A sized push can crit (`.damage` spell form): a 45 % push lands near 17 %; the half rule still fires once, the 30 % push then
  says nothing (already under 40 %).
- dr-enchanters: the `kill_named` after a played kill tabs (TargetNearestEnemy) at most 8 times; it says nothing unless the target is
  a living Enchanter, but a far living Enchanter may be hit early.
- BP3 / BP4: the Healing Wave margins (rows timer + 3 s cast) are 4-7 s.
- dr-reload: the unload must happen in the 25 s outside (i2 / i3 only); the `wx` premise stops the judging if not.
- w1 needs a start before a run.

Expected reds per mode: C++ with DR2 none; a C++ build before DR2: dr-reload L1 and L2 (eyes); rows none. The D7 line checks are red
only on a world without the as_rows (none today).

Verdicts: dr-gowlfang reviewed; dr-broodmother reviewed; dr-torkon reviewed; dr-garlok reviewed; dr-halgan reviewed; dr-slagfist
reviewed; dr-blackheart reviewed; dr-hollowblood reviewed; dr-enchanters reviewed; dr-searistrasz reviewed; dr-zuluhed reviewed;
dr-reload reviewed.

### 9.2 Round 1 (the lab, C++ only, core e8e20a1b with DR2, cards f721f36ea, 2026-11-02)

Runs C++ i1-20261102-103618 (dr-gowlfang, dr-broodmother, dr-torkon, dr-garlok, dr-slagfist, dr-blackheart), i2-20261102-103621
(dr-hollowblood, dr-halgan, dr-enchanters, dr-searistrasz, dr-zuluhed, dr-reload). Green: dr-torkon, dr-garlok, dr-blackheart,
dr-broodmother (i1), dr-hollowblood, dr-halgan (i2).

| # | Card | Read | Cause | Fix |
|---|---|---|---|---|
| R1 | dr-gowlfang FAILED (Death) | forbid_err: console 10:40:04 `loot id #62056 used but it doesn't have records` | base data, d6 fix B348: Bogpaw Truthsay 62056 has `loot_id` 62056 and no `creature_loot_template` rows (the lab read all five worlds; Dragonmaw Whelp 62041 the same); the kill's loot roll writes it | none in the cards; d6 sets `loot_id` 0 on both (B348) |
| R2 | dr-enchanters FAILED (Enchanters 1-5), dr-searistrasz CANNOT BE JUDGED (Setup), dr-reload CANNOT BE JUDGED (Setup) | forbid_err: the shared i2 console 10:42:37 `loot id #62041 used but it doesn't have records` | base data, d6 fix B348 (a Dragonmaw Whelp 62041 killed on the shared i2 world; the one console line fell into three cards' windows) | none in the cards; B348 |
| R3 | dr-slagfist FAILED (Fight) | SF2 `12734 by 62068` 0x in a+1..a+6 | Ground Smash in list 62068 has castFlags 64 = CF_ONLY_IN_MELEE (`Creature.cpp:3693`): its 2-4 s timer waits for melee reach. Slagfist is pulled on his path and ran 5.2 s to One (attack start 10:42:10.96, first swing 10:42:16.18); the cast started 10:42:17.27, a+6.3 | SF2 window a+1..a+11 (the next cast is 22-26 s later, no second one inside) |
| R4 | dr-zuluhed NELZE POSOUDIT (Fight) | premise `party=Two near=yes` 0x (lua printed `near=no`); ZU2, ZU3 0x | `.bot summon Two` came after the pull: "Bot 'Twon' is in combat and cannot be summoned", then "could not execute attack"; Two stayed in Stormwind, Zuluhed had one unit on his list and never cast Soul Domination 52042 (B61). Not a short window: Two never came | the summon moves before the pull (as a04c), a wait until Two is within CheckInteractDistance 4 (15 s), premise `near=yes` before the pull, `.bot attack Two` after it and a second premise `fight=yes` |
| R5 | dr-reload L3 FAILED (under the Setup's n/a) | forbid `seen 62453 hp` hit `seen 62453 hp 0/3190 ... auras: 21392` | all six Enchanters were seen after the load, every one dead (hp 0, aura 21392): the forbid also matched corpses. L3 really holds | `without = ["seen 62453 hp 0/"]`: only a live Enchanter fails it |
| R6 | dr-reload L2 nelze posoudit (eyes) | shot `01-fl.png` | the shot shows Searistrasz with no buff under his frame and the `buffs=` print is empty, but the wire says it already: `seen 62072 hp 19099/19099 ... auras: none` at 10:44:48 (at his spawn in dr-searistrasz: `auras: 52249`) | L2 is read from the wire: premise `seen 62072 hp` after the load, forbid `52249` on the latest `seen 62072 ` line, forbid `aura+ 62072 52249` to the step's end; the shot stays a picture |
| R7 | dr-zuluhed Fight nelze posoudit again (round 2, i2-20261102-105904) | `.bot summon Two` before the pull: "Bot 'Twom' is in combat and cannot be summoned.", then `near=no`, `fight=no` | grouped in the Setup, the bot followed One into the instance and met trash while One took the world proof at Gowlfang's spawn; still in combat at the summon | Two is added in Stormwind and grouped only in the Party step, with One already standing at Zuluhed (trt 2026-11-02) |
| R8 | dr-zuluhed Fight FAILED (round 3, i2-20261102-113032, i3-20261102-113031): ZU1 0x, on i2 also ZU2 1x in a..a+32 | the aggro yell is in the client's WoWChatLog at 11:34:51 (i2) / 11:34:14 (i3), with `attack start by 62037 on` Two and sound 60504 in the same ms, 2 s before `p`; `a` was a later re-target (i2 11:35:00), so the second Soul Domination fell 1.4 s past a+32 | `.bot add` makes the bot follow One once in the world ("it will follow Onek after entering the world"): Two came to One's stand 3.5 yd from Zuluhed and pulled him before the Fight step; no data question | Two stays offline in Stormwind through the Party step (premise: the `(offline) to Stormwind` reply); `.bot add` is the first action after `p`, then One's pull, invite, revive, role, the near wait; the group premise moves into the Fight step (fork, dr_cards.py) |

No other clause of the six red cards was red or n/a. Reruns: dr-slagfist (i1), dr-zuluhed, dr-reload (i2); dr-gowlfang,
dr-enchanters, dr-searistrasz after B348 is applied.
