# Hateforge Quarry (map 808): the audit sheet

Opus 5.5, 2026-11-02 (board HQ1 box 1, EPIC10.16). Same structure as `test-cases/Dragonmaw-Retreat/SHEET.md` and
`test-cases/Gilneas-City/SHEET.md`. The sheet behind `hq_cards.py` (section 5.1 is its spec). Row ids (HG9, BG1, CL2 ...) are cited in
the quotes of the generated cards; D-numbers are the parity differences of section 1.15. It covers the whole dungeon: the four
bosses (Engineer Figgles with 'Broody', Hatereaver Annihilator, High Foreman Bargul Blackhammer, Har'gesh Doomcaller with his
Faceless Terrors), the three scripted trash entries (Hateforge Cleric, Hateforge Taskmaster, Twilight Fireblade), the script-less
trash and rares (Corrosis, Broody, the spell lists), the two areatriggers, the objects, the four quests that count in the dungeon,
and the state after a load.

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (literal, for the lab). Sources:

- **C++** = `modules/mod-hateforge-quarry/src/` (this worktree, tc/hq-sheet off fork tc/cards-new-way f721f36ea; the module tree is
  identical to fork/1181dev 85921a006, `git diff` empty), five files and the loader: `har` = `boss_hargesh_doomcaller.cpp` (367
  lines: Har'gesh and `npc_faceless_terror`), `bar` = `boss_bargul_blackhammer.cpp` (145), `fig` = `boss_engineer_figgles.cpp` (82),
  `hat` = `boss_hatereaver_annhilator.cpp` (118), `trash` = `hateforge_quarry_trash.cpp` (245: Cleric `:16-82`, Taskmaster `:85-164`,
  Fireblade `:167-221`); `ldr` = `mod_hateforge_quarry_loader.cpp` (30 lines, conf `mod-hateforge-quarry.Enable`, default 1; startup
  line "[mod-hateforge-quarry] Hateforge Quarry's scripts registered from the module" (`ldr:29`) or "[mod-hateforge-quarry] disabled by
  mod-hateforge-quarry.Enable -- no script registered" (`ldr:18-23`)). Eight names: `boss_bargul_blackhammer`,
  `boss_engineer_figgles`, `boss_hargesh_doomcaller`, `npc_faceless_terror`, `boss_hatereaver_annhilator`, `mob_hateforge_cleric`,
  `mob_hateforge_taskmaster`, `mob_twilight_fireblade`. **No instance script**: `map_template` 808 has `script_name` '' (base
  `tw_world_map_template.sql:49`), so every world runs `GenericInstanceData` (`Map.cpp:2006`). 987 lines of C++.
- **rows** = d6 3d7998c15, `sql/d6/hateforge_quarry_as_rows.sql` (134 lines, cited `rows:<line>`; trt generator
  `scripts/tier2/hateforge_quarry.py`, 227 lines, cited `gen:<line>`) with `hateforge_quarry_restore.sql` (20 lines). `ai_name`
  EventAI on 60718, 60723, 60725, 60734, 60735, 60736, 60737, 60738 (`rows:13-20`; the base has `ai_name` '' on all eight, but the lab’s section 6 point 1 found EventAI on seven of them on all five worlds,
  so the AI name tells no mode, W3; only 60738 differs: '' on C++ worlds, EventAI on rows worlds); conditions 808001 (type 20: no OTHER live 60738 within 200 yd of the
  invoker, flags 1 reverse), 808002 (type 56: a live player within 250 yd, flags 2 swap), 808004 = AND(808002, 117) (`rows:22-28`;
  117 is the base "not in combat", type 43 flags 1, `tw_world_conditions.sql:45`; the generator's 808003 folded into it); 12 broadcast
  texts (`rows:30-45`); 28 EventAI rules (`rows:47-78`) and their 44 steps (`rows:80-127`); generic script 6073850 (`rows:129-133`).
  No gate: on a C++ world all eight entries find their registered script by `script_name` and no rule of the package runs (1.16).
- **Core** (this worktree): `CreatureEventAI.cpp` (TIMER_IN_COMBAT `:150`, TIMER_OOC `:159` (not in combat, not evading), HP `:168`
  (`perc = health*100/max` truncated, `param2 <= perc <= param1`), AGGRO `:196`, DEATH / EVADE `:209-210`, SUMMONED_JUST_DIED `:320`
  with `SummonedCreatureJustDied` `:660` (the dead summon is the invoker); a rule out of its phase returns before its repeat timer is
  re-set, `:133-137`), `CreatureEventAI.h:105-109` (flags 0x01 repeat, 0x08 no cooldown when the actions fail), `Conditions.cpp`
  (swap `:147`, reverse `:167`, NEARBY_CREATURE `:336`, IS_IN_COMBAT `:537`, NEARBY_PLAYER `:659`), `ScriptMgr.cpp:4173-4184` (target
  14 = `SelectRandomFriendlyTarget(.., param1 or the spell's range, inCombat = true)`, target 15 = `FindLowestHpFriendlyUnit(param1,
  param2 or 50, bPercent = true)`), `Unit.cpp:10127` (`SelectRandomFriendlyTarget`), `Unit.cpp:10167-10208` (`FindLowestHpFriendlyUnit`:
  with a player victim the first alive friend in his hostile references within range and missing more than `param2` (% with
  bPercent), not the lowest), `ScriptedAI.cpp:88-106` (`ScriptedAI::EnterEvadeMode`: auras at reset, threat, combat, home, `Reset()`;
  it does not clear `SetRooted`), `Player.cpp:3462` (`.gm on` sets the player's hostile refs offline, `.gm off` online again),
  `Spell.cpp:4636-4647` (SMSG_SPELL_START for a non-triggered cast, the wire's `start X by Y`), `Commands.cpp:10719-10728` (`.npc
  aiinfo`: `AIName: %s (%s) ScriptName: %s`, ` - ` for an empty name), `Commands.cpp:17901` (`.debug instancedata`).
- **Same on both sides** (`sql/base`, this worktree; the d6 base adds nothing on 808): `creature` (346 spawns on 808,
  `tw_world_creature.sql:62`), `creature_template` (`tw_world_creature_template.sql:119`), `creature_spells` (`:127`), base EventAI
  (only the Slave's 1011601, `tw_world_creature_ai_events.sql:52`), `script_texts` -1999950..-1999961 (`tw_world_script_texts.sql:52`),
  `gameobject` (`tw_world_gameobject.sql:60-61`), `gameobject_template` (`:72-74`), `areatrigger_teleport` 5009 / 5013
  (`tw_world_areatrigger_teleport.sql:48`), `quest_template` (`:171`); core updates `u0513` = 20260513084003 (`areatrigger_template`
  5009 `:196`, 5013 `:539`), `u0910` = 20260910042434 (trash damage), `u1019` = 20261019150918 (Har'gesh `dmg_multiplier` 1.0).
- **Docs**: `docs/a15-hateforge-quarry-core-copy-out.md` (the cut: 5 files, 960 lines; `spell_hateforge_dispel_counterpart` is map
  807's and went to mod-emerald-sanctum; nothing kept); the module's README (a `script_name` with no registered script falls back to
  the creature's `ai_name`).
- **Old cards** = `Hateforge-Quarry/Hargesh/{a06,a06c,a06i3,a06n,a06nc,a06w,a06wc}` (read; section 2).

World convention: ONE card per boss or event, the same file run on a C++ world (i1 / i2 / w2: mod-hateforge-quarry
loaded) and on a rows world (i3 / w1: the module not loaded, the as_rows applied). The world picks the mode; the card neither cleans nor
switches it: no `module load/unload`, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `c` / `i3` twin. The C++ is the
reference unless proven wrong (A16); a red rows run beside a green C++ run is a rows defect (section 8.2). A premise failure is "nelze
posoudit", not red. Every card lists both of its runs (green once on a C++ world and once on a rows world); every red names the
C++ world and the rows world it came from.

**World proof.** One read in every Setup, W2: `.npc aiinfo` at the card's own unit (Figgles 2570282, Hatereaver 2570695, Bargul
2570284, Har'gesh 2570675, the Cleric 2571654), its `AIName: ` reply waited for. A C++ world shows the module's class
(`boss_engineer_figglesAI`, `boss_hatereaver_annhilatorAI`, `boss_bargul_blackhammerAI`, `boss_hargesh_doomcallerAI`,
`mob_hateforge_clericAI`), a rows world `CreatureEventAI`. The same reply carries W3: `AIName: EventAI` for the eight scripted entries on all five worlds (the lab’s section 6 point 1: the
C++ worlds carry ai_name EventAI beside their script_name too), so W3 is recorded and tells no mode; W2 does. The store read W1 of Karazhan Crypt and
Dragonmaw Retreat (`.debug instancedata 0 1`, then `0`) does **not** tell the worlds apart here: 808 has no instance script, so every
world's `GenericInstanceData` answers `Instance data 0 = 1`. The cards drop it.

Classes: **M** measurable (wire / chat / combat log / trt.log / Lua / GM read), **E** eyes (a shot a person judges), **U** unobservable
(the reason given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

## 1. Inventory

### 1.1 Units (map 808, `sql/base`)

| Entry | Name | Lvl, hp (base) | Spawn guid (position) | AI on a C++ world | AI on a rows world |
|---|---|---|---|---|---|
| 60736 | Engineer Figgles, "The Creator" | 54, 29044 | 2570282 (-8119.55 -3462.48 170.62) | `boss_engineer_figgles` | EventAI `rows:51-53` |
| 60715 | 'Broody', "Engineer Figgle's Minion" | 52, 18539 | 2570283 (-8119.20 -3458.84 170.56), 3.7 yd from Figgles, random move | EventAI (no rule), list 180021 | the same |
| 60734 | Hatereaver Annihilator | 55, 42441 | 2570695 (-7990.59 -3581.73 111.40) | `boss_hatereaver_annhilator` | EventAI `rows:54-58` |
| 60735 | High Foreman Bargul Blackhammer | 54, 36844 | 2570284 (-8304.88 -3442.24 194.45) | `boss_bargul_blackhammer` | EventAI `rows:59-64` |
| 60737 | Har'gesh Doomcaller | 57, 43899 | 2570675 (-8307.34 -3741.49 137.94) | `boss_hargesh_doomcaller` | EventAI `rows:65-72` |
| 60738 | Faceless Terror | 53, 10925 | none: two summoned by Har'gesh at -8300.83 -3735.29 138.12 | `npc_faceless_terror` | EventAI `rows:73` |
| 60718 | Hateforge Cleric | 51-52, 6367 | 16 spawns; the card's: 2571654 (-8115.1 -3243.0 174.7), 2570664 (-8246.9 -3690.6 134.4) | `mob_hateforge_cleric` | EventAI `rows:74-75` |
| 60723 | Hateforge Taskmaster | 52-53, 8705 | 40 spawns; the card's: 2570300 (-8115.5 -3240.9 174.8), 2571655 (-8113.7 -3240.6 175.1) | `mob_hateforge_taskmaster` | EventAI `rows:76-77` |
| 60725 | Twilight Fireblade | 54, 7460 | 8 spawns; the card's: 2570666 (-8245.9 -3687.5 134.4); 2570671 / 2570672 in Har'gesh's pack 1 | `mob_twilight_fireblade` | EventAI `rows:78` |
| 60829 | Corrosis | 52, 36929 | 2571537 (-8248.47 -3572.30 92.51), a path, respawn 604800 | EventAI (no rule), list 180036 | the same |

Every template is faction 54, rank 1, detection 18 (the Terror 20), call for help 5. The health column is `health_max`, identical on all five worlds (the lab’s section 6 point 1, 2026-11-02; the base
files say 21412 / 8840 for Har'gesh / the Terror, the live worlds 43899 / 10925). Respawn: 340 spawns 18000 s, the six
of 604800 s are the four bosses, Broody and Corrosis. Trash (346 spawns, 19 entries): 60721 Miner x122, 60720 Engineer x41, 60723 x40,
60724 Warden x31, 60717 Chemist x31, 60719 Craftsman x22, 60718 x16, 60722 Overseer x15, 60726 Shadowcaller x9, 60725 x8, 60712 Decoy
Dragonling x4, 10116 Slave x1 (faction 35, 8.7 yd from Bargul). Movement: 310 still, 34 on paths, 2 random. No `creature_linking` and
no `creature_groups` row on 808.

### 1.2 Objects and areatriggers

The 46 objects on 808 (`tw_world_gameobject.sql:60-61`) are signs and boards (type 5 / 9: 2010910-2010913 "PUNISHMENT FOR THOSE THAT
DO NOT WORK HARD", "RULES AND REGULATIONS BOARD" ...), ore nodes (type 3: 324, 165658), campfires and a bonfire (type 8: 179146,
92254) and:

| Object | Guid (position) | What | Script |
|---|---|---|---|
| 112941 Hateforge Quarry (Exit) | 5007459 (-8172.85 -3114.18 200.63), on trigger 5013 | type 5 | `custom_dungeon_portal` (a core script, not this module) |
| 2010866 Ghost Gate - LARGE | 5007458 (-8170.45 -3108.81 200.48) | type 5, decoration | none |
| 2010897 Important Documents | 5008156 (-8317.31 -3444.18 195.60), 13 yd from Bargul | chest, lock 43, loot 2010897 | none |
| 2010902 Sealed Documents Container | 5008158 (-8154.52 -3525.55 116.40) | chest, lock 43, loot 2010902 | none |
| 153453 Solid Chest | 5008121 (-8102.67 -3486.52 171.51), 5008122 (-7973.98 -3641.41 111.09) | chest, lock 57 | none |
| 2020110 Glimmering Shard | 5019633 (-8260.93 -3583.19 93.27) | type 2 (quest giver) | none |

No door, no button, no `gameobject_scripts`, nothing the module or the rows open or close.

| Trigger | Where | Goes to |
|---|---|---|
| 5009 Hateforge Quarry - Entrance (level 48) | map 0, -8173.00 -3114.57 201.22 r3 (`u0513:196`) | 808, -8173.9 -3120.6 199.8 (`tw_world_areatrigger_teleport.sql:48`) |
| 5013 Hateforge Quarry - Exit | 808, -8172.85 -3114.18 200.63 r3 (`u0513:539`) | map 0, -8169.2 -3106.7 200.4 (the same line) |

### 1.3 The way in and the outside point

`OUTSIDE` = `.go xyz -8169.2 -3106.7 200.4 0` (the exit's landing, Burning Steppes; the old cards' point). `UNBIND` = `.instance unbind
808` there, answered. `ENTRANCE` = walk into 5009 (trt walk to -8173.0 -3114.6 201.2; FALLBACK `.go xyz -8173.9 -3120.6 199.8 808`),
mark `in` on the first `seen` of a map-808 unit, and a `.gps` read: premise `Map: 808 (`. The bosses are reached by `.go creature
<guid>` (GM on), then `back_off` (a pick and `{ step_back = 4 }`, a player's walk) so One never stands on a spawn spot before a pull.
No door stands between the entrance and any boss.

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the instance store answers a write | `GenericInstanceData` (no instance script, `Map.cpp:2006`) | the same | none: `Instance data 0 = 1` on every world, so it proves nothing | M | = | none |
| W2 | the module at the card's unit | `AIName: <...> (...boss_hargesh_doomcallerAI) ScriptName: boss_hargesh_doomcaller` (and the four others) | `AIName: EventAI (...CreatureEventAI) ScriptName: boss_hargesh_doomcaller` | `.go creature <guid>`, pick by name, a `.gps` round trip, `.npc aiinfo`, the `AIName: ` reply waited for (`wait_for` 20 s): premise E `<class>AI\|CreatureEventAI` in w2..w2+22 | M | world proof | every card |
| W3 | the AI name the reply records (230: EventAI for the eight on all five worlds, so it is NOT a mode discriminator; only 60738 differs: '' on C++ worlds) | `AIName: EventAI` (ai_name EventAI beside the C++ script_name) | `AIName: EventAI` | the same reply: E `AIName: EventAI` in w2..w2+22, recorded, not a premise | M | world proof | every card |

## 1.5 Engineer Figgles (60736), "FG"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| FG1 | aggro: "You foolish outsiders! You're not supposed to be here interrupting my great work. Broody, get them, destroy them!" | `fig:30-33` | `rows:51`, `rows:84` | E `You foolish outsiders!` (chat) in p..a+5, mn 1 mx 1 | M | = | hq-figgles |
| FG2 | Corrosive Poison 24111 on the victim at 10 s, once | `fig:24-28`, `fig:40-51` | `rows:53` (10 s, flags 0: no repeat), `rows:86` | E `start 24111 by 60736` in a+9..a+14, mn 1; the same in a..a+26, mx 1 | M | = | hq-figgles |
| FG3 | a failed Corrosive Poison is not tried again | `fig:44-47` (the flag is set whatever the result) | flags 0 (no 0x08): no retry | none: a failed cast cannot be forced by a card | U | = | none |
| FG4 | death: "I.. Was going to build an army... I would've never been stopped!" | `fig:35-38` | `rows:52`, `rows:85` | E `Was going to build an army` (chat) in d..d+4, mn 1 mx 1 | M | = | hq-figgles |
| FG5 | Broody (3.7 yd, random move) joins the fight and casts his list (9573 from 1 s / 35 s, 13375 from 6 s / 12 s) | base (`creature_spells:127`, list 180021) | the same | premise E `attack start by 60715` in p..a+10 | M | = | hq-figgles |

## 1.6 Hatereaver Annihilator (60734), "HA"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HA1 | aggro: "Unidentified intruders, defensive measures, engaged." | `hat:35-38` | `rows:54`, `rows:87` | E `Unidentified intruders` (chat) in p..a+5, mn 1 mx 1 | M | = | hq-hatereaver |
| HA2 | Knockback 28438 on the victim at 30 s, every 30 s | `hat:28-33`, `hat:45-58` | `rows:56` (flags 9), `rows:89` | E `start 28438 by 60734` in a+29..a+34, mn 1 mx 1 | M | = | hq-hatereaver |
| HA3 | Cleave 19983 at 40 s, every 40 s | `hat:60-73` | `rows:57`, `rows:90` | E `start 19983 by 60734` in a+39..a+44, mn 1 mx 1 | M | = | hq-hatereaver |
| HA4 | War Stomp 11876 at 45 s, every 45 s | `hat:75-88` | `rows:58`, `rows:91` | E `start 11876 by 60734` in a+44..a+49, mn 1 mx 1 | M | = | hq-hatereaver |
| HA5 | death: "Activate emergency power... Emergency power activation failed... Commence... Shut... Do..wn..." | `hat:40-43` | `rows:55`, `rows:88` | E `Activate emergency power` (chat) in d..d+4, mn 1 mx 1 | M | = | hq-hatereaver |

## 1.7 High Foreman Bargul Blackhammer (60735), "BG"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| BG1 | out of combat a work shout to the zone, one of three at random, 60 s after his AI starts, then every 300 s: "We must maintain our production! WORK HARDER!", "Shadowforge shall reward us all for our work here in the Quarry!", "I don't see enough of you busy out there, We don't have all month!" (zone yell, sounds 60349-60351) | `bar:40`, `bar:98-111`, `bar:113-127` (the else branch) | `rows:64` (OOC timer 60 s, then 300 s, flags 1), `rows:97` (TALK, three texts, chat type 6) | at the hop (mark `hb`): E `We must maintain our production\|Shadowforge shall reward us all\|I don't see enough of you busy` (chat) in hb..hb+72, mn 1 mx 1; `trtheard` of the three at the Setup's end (a shout between `in` and `hb` reaches the whole zone) | M | = | hq-bargul |
| BG2 | aggro: "You think you contend with the High Foreman? Feel the fury of the Dark Iron!" | `bar:43-46` | `rows:59`, `rows:92` | E `You think you contend with the High Foreman?` (chat) in p..a+5, mn 1 mx 1 | M | = | hq-bargul |
| BG3 | Stunning Strike 5703 on the victim at 25 s, every 25 s | `bar:34-41`, `bar:53-66` | `rows:61`, `rows:94` | E `start 5703 by 60735` in a+24..a+29, mn 1 mx 1 | M | = | hq-bargul |
| BG4 | Mortal Strike 27580 at 35 s, every 35 s | `bar:68-81` | `rows:62`, `rows:95` | E `start 27580 by 60735` in a+34..a+39, mn 1 mx 1 | M | = | hq-bargul |
| BG5 | Demoralizing Shout 27579 at 40 s, every 40 s | `bar:83-96` | `rows:63`, `rows:96` | E `start 27579 by 60735` in a+39..a+44, mn 1 mx 1 | M | = | hq-bargul |
| BG6 | death: "Curse you.. Damn you... The work, must go on." | `bar:48-51` | `rows:60`, `rows:93` | E `Curse you.. Damn you` (chat) in d..d+4, mn 1 mx 1 | M | = | hq-bargul |
| BG7 | the work shouts stop in combat | `bar:113-127` (only the else branch shouts) | TIMER_OOC (`CreatureEventAI.cpp:159`) | none: the 300 s repeat outlasts every fight window, so a forbid could not fall | M | = | none |

## 1.8 Har'gesh Doomcaller (60737) and the Faceless Terrors (60738), "HG"

Har'gesh stands 31-37 yd from pack 1 (Shadowcallers 2570670, 2570673, 2570674 (a path), Fireblades 2570671, 2570672), on a ledge at
z 137.9 above the pack's floor (vmap z 134.8; a client and his chase stand at 135.1-135.8 there, 9.6, so his ledge evade at z < 135
is not reached at pack 1). Under 60 % he enters "the void": immune, rooted, channelling, two Terrors fight for him; when
both are dead he fights on.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| HG1 | aggro: "So, you have been the ones that raised the alarms, you shall meet your demise within this cave..." | `har:74-77` | `rows:65`, `rows:98` | E `you have been the ones that raised the alarms` (chat) in p..a+5, mn 1 mx 1 | M | = | hq-hargesh |
| HG2 | Shadow Bolt 12739 (3 s cast) on the victim at 10 s, every 10 s | `har:57-64`, `har:125-138` | `rows:69` (inverse phase 6), `rows:102` | E `start 12739 by 60737` in a+9..a+14, mn 1 | M | = | hq-hargesh |
| HG3 | Immolate 11668 (2 s cast) at 30 s, every 30 s | `har:95-108` | `rows:67`, `rows:100` | E `start 11668 by 60737` in a+29..a+36, mn 1 | M | = | hq-hargesh |
| HG4 | Shadow Bolt Volley 27646 at 60 s, then every 90 s | `har:110-123` | `rows:68` (60 s, then 90 s), `rows:101` | E `start 27646 by 60737` in a+59..a+67, mn 1 mx 1 | M | = | hq-hargesh |
| HG5 | under 60 %: the void line "The Void hungers for more souls, let it consume you...", once per reset | `har:172`, `har:261-264` (`HealthBelowPct(60) && !m_bPhaseTwo`) | `rows:70` (HP 59..0, once), `rows:109` | `hp_to 55` (mark `v`): E `The Void hungers for more souls` (chat) in v..v+4, mn 1 mx 1; a second push to 45 % (mark `v2`): F the same in v2..v2+4 with a `.gps` probe in it | M | = (D1) | hq-hargesh |
| HG6 | the void: Immune All 29230 on himself (triggered) | `har:142-143` | `rows:104` (triggered, on himself) | One swings for 4 s (mark `vs`): E `Har'gesh Doomcaller is immune` (combat) in vs..vs+6, mn 1 | M | = | hq-hargesh |
| HG7 | the void: Shadow Channeling 12380 on himself (triggered) | `har:149-150` | `rows:106` | E `spell 12380 by 60737` in v..v+5, mn 1 (a06 saw it in both legs) | M | = | hq-hargesh |
| HG8 | the void: he is rooted | `har:147-148` (`SetRooted`, `UNIT_STAT_ROOT`) | `rows:105` (ADD_AURA Passive Root 17507) | One walks 10 yd back from him (mark `vr`), 5 s, Lua `CheckInteractDistance('target', 3)`: E `void near=no` (lua) in vr..vr+8 | M | = (D10) | hq-hargesh |
| HG9 | two Faceless Terrors summoned at -8300.83 -3735.29 138.12, despawned only by hand | `har:158-170` (both at `vfSpawnPoint[0]`, MANUAL_DESPAWN) | `rows:107-108` (TEMP_SUMMON, the same point, despawn type 8) | E `seen 60738 hp` in v..v+6, mn 2 mx 2 | M | = | hq-hargesh |
| HG10 | the Terrors attack a player | `har:158-170` (`AttackStart` on the first alive non-GM player of the map) | target 4 (a random unit on Har'gesh's threat list) | E `attack start by 60738` in v..v+8, mn 2 | M | = (D7) | hq-hargesh |
| HG11 | no spell in the void | `har:254-259` (the casts only while `!m_bPhaseTwo \|\| m_bAddsAreDead`) | `rows:67-69` (inverse phase mask 6: not in phase 1 or 2) | F `start 12739 by 60737`, `start 11668 by 60737`, `start 27646 by 60737` in v+3..t1 (a `.gps` probe before `t1`) | M | = (D8) | hq-hargesh |
| HG12 | one Terror dead: the void holds | `har:180-219` (ends only when every summoned guid is dead) | `rows:71` (SUMMONED_JUST_DIED 60738, condition 808001: no other live 60738 within 200 yd) | after the first kill (mark `t1`): F the three `start ... by 60737` in t1..t1+8, a `.gps` probe in it | M | = | hq-hargesh |
| HG13 | both Terrors dead: the void ends (channel and immunity off, root off) and his spells come back | `har:190-200` | `rows:110-113` (REMOVE_AURA 12380, 29230, 17507, phase 0) | after the second kill (mark `t2`): E `start 12739 by 60737\|start 11668 by 60737\|start 27646 by 60737` in t2..t2+14, mn 1; One walks 10 yd back (mark `tr`): E `end near=yes` (lua) in tr..tr+8 | M | = (D8) | hq-hargesh |
| HG14 | the void's end adds 10 threat on his victim | `har:200` | none | none: with One alone on his list the order cannot change | U | D9 | none |
| HG15 | death: "Stronger than I have anticipated... I have served my masters, till the end." | `har:79-83` | `rows:66`, `rows:99` | E `Stronger than I have anticipated` (chat) in d..d+4, mn 1 mx 1 (`trtheard` too) | M | = | hq-hargesh |
| HG16 | his death despawns live Terrors | `har:82` (`DespawnFacelessTerror`, `har:221-241`) | `rows:120-121` (DESPAWN, nearest 60738 within 200 yd, twice) | none: he is immune while they live (HG6), so no player reaches this path; a GM kill would test a GM path | M | = | none |
| HG17 | his own evade (a wipe: nobody left on his list) undoes the void and despawns the Terrors | `har:85-93` (channel, immunity, root off), then `Reset` `har:57-72` (despawn) | `rows:72`, `rows:114-119` | One `.gm on` in the void (mark `w`): E `hp+ 60737 ` in w..w+14, mn 1; E `gone 60738` in w..w+14, mn 2 mx 2; F `hp- 60738 0/` in w..w+14 | M | = | hq-hargesh-wipe |
| HG18 | the reset re-arms the void | `har:57-72` (`m_bPhaseTwo` false) | the once rule re-armed at reset | a re-pull from 14 yd and `hp_to 55` (mark `v3`): E the void line in v3..v3+4, mn 1 mx 1; E `seen 60738 hp` in v3..v3+6, mn 2 | M | = | hq-hargesh-wipe |
| HG19 | a Terror with no victim makes Har'gesh evade while any player is within 250 yd of him, with his own list not empty | `har:300-328` (every 5 s while it has no victim; the check is "a player near him", not "none left"), `har:330-343` | `rows:73`, `rows:122`, generic 6073850 `rows:129-133` (5 s after the Terror's evade, condition 808004: a live player within 250 yd of him and the Terror out of combat) | a06n's separation (One on his list offline, Two the Terrors' only target leaves; mark `k2`): E `hold combat=yes` (lua) in k2..k2+4; E `hp+ 60737 ` in k2..k2+20 and `gone 60738` mn 2 | M | = (D5) | hq-hargesh-call |
| HG20 | after that call he is rooted no more | the call is `ScriptedAI::EnterEvadeMode` past his override (`har:313` against `har:85-93`): `SetRooted(true)` stays (`ScriptedAI.cpp:88-106`) | his EventAI evade `rows:114-117` (Passive Root off) | One walks to 14 yd and comes off GM there (mark `r`): E `attack start by 60737` in r..r+10; Lua at r+8: E `root near=yes` (lua) in r..r+12 | M | D6 | hq-hargesh-call |
| HG21 | he evades when he falls below the ledge (z < 135) | `har:248-252` | hq-rows 6073710 (TIMER_IC 1 s, condition 808006: his own z < 135; not in the line's `gen:28-29`) | none: no reachable spot puts his own z under 135 near pack 1 (9.6: his lowest chase point is z 135.1, One's `.gps` there 135.12-135.13; nothing under 135 within 79 yd of his spawn in any run); the rule is near-dead at this floor | U | D4 | none |

## 1.9 Hateforge Cleric (60718), "CL"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| CL1 | Immolate 11668 on its victim as it fights, once, retried until it takes | `trash:54-70` (the flag misnamed `m_bShadowWordPainAlreadyCastedOnce`) | `rows:74` (timer 0, flags 8: no cooldown on a failed cast), `rows:123` | E `start 11668 by 60718` in p..a+6, mn 1; the same in a..a+20, mx 1 | M | = | hq-trash |
| CL2 | Greater Heal 10965 (3 s) on a friend within 40 yd that misses health, from 4 s, every 8-10 s | `trash:30-34`, `trash:36-52` (`FindLowestHpFriendlyUnit(40.f)`: missing more than 1 hp, absolute) | `rows:75` (4 s, then 8-10 s, flags 9), `rows:124` (target 15, 40 yd, param2 99: missing more than 99 %, a friend under 1 %) | `hp_to 50` on Taskmaster 2570300 (mark `h`): E `start 10965 by 60718` in h..h+14, mn 1 | M | D2 | hq-trash |

## 1.10 Hateforge Taskmaster (60723), "TM", and Twilight Fireblade (60725), "FB"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TM1 | Hooked Net 13608 (root) on its victim at 1 s, every 35 s | `trash:100-105`, `trash:125-138` | `rows:77`, `rows:126` | E `start 13608 by 60723` in p..a+5, mn 1 mx 2 (two Taskmasters) | M | = | hq-trash |
| TM2 | Whipped Into Shape 56522 once on a random friend within 5 yd at 5 s, retried every update until it takes | `trash:107-123` (`SelectRandomFriendlyTarget(nullptr, 5.f)`, any friend) | `rows:76` (5 s, flags 8), `rows:125` (target 14: a friend in combat, 5 yd; data_flags 24: skipped with none) | E `start 56522 by 60723` in a+4..a+10, mn 1 mx 2 | M | = (D3) | hq-trash |
| FB1 | Fire-Blessed Weapon 56524 (on himself, target type 1) once at 1 s, if a friend stands within 10 yd, retried until it takes | `trash:181-185`, `trash:187-203` | `rows:78` (1 s, flags 8), `rows:127` (target 14: a friend in combat, 10 yd) | E `start 56524 by 60725` in p..a+6, mn 1; the same in a..a+20, mx 1 | M | = (D3) | hq-trash |

## 1.11 The zone pull, "ZP", and the state after a load, "L"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ZP1 | a boss pulled does not pull the instance's players | no instance script | no pull rule | none: neither side has one | M | = | none |
| L1 | the state after a load | no instance script: `GenericInstanceData`, nothing written by the module | nothing written by the rows (no SET_DATA step) | none: the dead stay dead by their respawn (604800 s for the bosses, saved with the bind), the same core path on both worlds | M | = | none |

## 1.12 Quests and loot ("Q")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| Q1 | Har'gesh's kill counts for 40489 "Assaulting Hateforge" (kill 60737 x1) | base (`quest_template:171`) | the same | `.quest add 40489` after a self pick (FALLBACK; the giver is asked in section 6 point 13), Lua `GetQuestLogLeaderBoard` after the kill, waited for: E `Har'gesh Doomcaller slain: 1/1` (lua) in d..d+10 | M | = | hq-hargesh |
| Q2 | 40463 "The True High Foreman" (60735), 40504 "Of New and Old IV" (60737), 40539 "Hunting Engineer Figgles" (60736) | base | the same | none: the same core path as Q1 | M | = | none |
| Q3 | the bosses' and chests' loot | base | the same | none: loot is data, the same on both worlds | M | = | none |

## 1.13 Trash, paths and data notes ("T")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| T1 | Broody's list 180021 (9573 from 1 s every 35 s, 13375 from 6 s every 12 s, both on the victim) | base `creature_spells:127` | the same | none beyond FG5's premise: base | M | = | none |
| T2 | Corrosis 60829: list 180036 (24099 every 120 s, 21971 from 3-5 s every 10 s), a path, respawn 604800 | base | the same | none: base, no script on either side | M | = | none |
| T3 | the trash spell lists: Chemist 180022, Craftsman 180024, Engineer 180025 (leash 40), Overseer 180026, Shadowcaller 180030, Miner 180034; the Warden has none | base | the same | none: base | M | = | none |
| T4 | the Slave 10116 (faction 35) emotes out of combat (1011601) | base `tw_world_creature_ai_events.sql:52` | the same | none: base | M | = | none |
| T5 | 34 trash on paths (base `creature_movement`), the four Decoy Dragonlings 60712 round Figgles | base | the same | none: no card waits on a path; the patrols near a hop die in its Setup | M | = | none |
| T6 | the health of Har'gesh and the Terror (43899 / 10925 on all five worlds, the lab’s section 6 point 1; the base files say 21412 / 8840) | data, the same everywhere | the same | none: section 6 point 1; the pushes are in % of `health_max` | M | = | none |

## 1.14 Areatriggers and objects ("X")

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| X1 | the entrance 5009 takes a level-48 player into 808 | base (1.2) | the same | `ENTRANCE` walked in every Setup: premise `seen` of a map-808 unit within 15 s, the `.gps` premise `Map: 808 (` | M | = | every card |
| X2 | the exit 5013 takes him out to Burning Steppes | base | the same | hq-figgles walks to -8172.9 -3114.2 200.6 (mark `out`): E `Map: 0 (` (`.gps`) in out..out+15 | M | = | hq-figgles |
| X3 | the exit object 112941 runs `custom_dungeon_portal` | a core script | the same | none: not this module's; the trigger X2 is the way out | M | = | none |
| X4 | the 46 objects: signs, boards, nodes, campfires, chests (2010897 by Bargul, 2010902, 153453 x2), the Glimmering Shard 2020110 | base (1.2) | the same | none: nothing scripted; section 6 point 14 lists them per world | M | = | none |
| X5 | `spell_hateforge_dispel_counterpart` (the auras' dispel counterpart) checks map 807 | mod-emerald-sanctum (`gen:27-28`, the A15 doc) | the same | none: not this dungeon's | M | = | none |

## 1.15 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | the void boundary | `HealthBelowPct(60)`: under 60 % | HP param1 59: the truncated percent `<= 59`, under 60 % | none: the same set of health values. The cards push to 55 % | nobody |
| D2 | the Cleric's Greater Heal threshold | a friend missing more than 1 hp (`trash:40`, absolute) | target 15 with param2 99: missing more than 99 % (`ScriptMgr.cpp:4179-4184`), a friend under 1 % health: the rows Cleric practically never heals (`gen:210-213` meant "the friend missing most health") | **rows defect, medium**: param2 1 (missing more than 1 %; 0 falls back to 50). The pick is the same function on both sides (`FindLowestHpFriendlyUnit`, the first match) | hq-trash CL2 (red on the rows world) |
| D3 | the Taskmaster's and the Fireblade's friend | any friend in range (`SelectRandomFriendlyTarget(nullptr, r)`, inCombat false), retried every update until the cast takes | target 14: a friend **in combat** in range; with none the step is skipped (data_flags 16) and the once rule is spent | **rows defect, low**: a pull takes the whole pack into combat, so both pick the same; a lone Taskmaster (2570346, 2570382 ...) differs | nobody (TM2 / FB1 pull whole packs) |
| D4 | Har'gesh below the ledge | evades at z < 135 (`har:248-252`) | not written (`gen:28-29`); hq-rows adds 6073710 / 808006 (the same line: his own z < 135) | **rows defect, low**, fixed by hq-rows. Round 2 (9.6): pack 1's floor is not under 135 where a client stands (vmap 134.8, the client and the chase 135.1-135.8), so neither world's rule is reachable there; only pack B's floor (79-85 yd from him) has z 134.5. Not measured (HG21 is U); a lab `.gps` walk toward pack B could find a spot | none (round 2 removed hq-hargesh-wipe's Ledge step) |
| D5 | the Terror's call: when and who counts | every 5 s while the Terror has no victim; any player of the map (GM, dead included) with Har'gesh within 250 yd | one look 5 s after the Terror's evade, a live player within 250 yd of him, the Terror out of combat (`gen:31-36`) | none: a later look matters only with no player near him, and then he evades by himself | HG19 (the same outcome) |
| D6 | after the Terror's call he stays rooted | `har:313` calls `ScriptedAI::EnterEvadeMode` past his override (`har:85-93`): `SetRooted(true)` and `UNIT_STAT_ROOT` stay; the auras go at reset | his EventAI evade undoes the void, root included (`rows:114-117`) | **module defect, medium** (HQ2 item 2): a reset Har'gesh that cannot walk to a player (and may stay in evade, unable to reach home) | hq-hargesh-call HG20 (red on the C++ world) |
| D7 | whom the Terrors attack | the first alive non-GM player in the map's list (`har:152-170`), in the fight or not | target 4: a random unit on Har'gesh's threat list | **module defect, low** (HQ2 item 3): a player at the entrance can draw both Terrors across the Quarry; with One alone, or a06n's GM step, both pick the same | nobody (HG10 counts the attacks) |
| D8 | his timers through the void | paused: the cast functions are not called (`har:254-259`) | the rules keep counting; one that comes due in the void waits (`CreatureEventAI.cpp:133-137`) and fires as the void ends | none: HG13 reads any of the three in 14 s; on the rows the first cast can come at t2 at once | HG13 |
| D9 | the void's end | `AddThreat(victim, 10)` (`har:200`) | none | none: with one player on the list (HG14 U) | nobody |
| D10 | the form of the root | `SetRooted`, no aura | Passive Root 17507 (`rows:105`) | none: the effect is the same; `aura+ 60737 17507` is written on the rows wire only, so no check may assert or forbid it | HG8 reads the effect |
| D11 | the restore writes `script_name` and `flags_extra` | | `hateforge_quarry_restore.sql:5-12` sets them, though the as_rows changed only `ai_name` | **restore note** (as KC / DR D6): put back `ai_name` only | nobody |
| D12 | the Fireblade's Fire-Blessed Weapon 56524 | never cast: `DoCastSpellIfCan(pFriendlyTarget, 56524)` (`trash:191-193`) runs `CreatureAI::CanCastSpell`, whose power check (`CreatureAI.cpp:66-68`) fails on 60725's mana 0 against the spell's 225 mana; `Spell::CheckPower` would let a mana-less creature cast it (`Spell.cpp:7264-7268`), but the AI check comes first | cast once at the pull (`rows:78`, `rows:127`; i3-20261102-120033 wire 1800) | **module defect** (low): the C++ Fireblade has no ability at all; HQ2 item 6 proposal (9.5) | FB1 (red on the C++ world) |

Equal by construction: every line (the C++ `DoScriptText` of a `script_texts` row -1999950..-1999961, the rows' broadcast text with
the same text, chat type and sound), every timer and spell of the four bosses, Figgles' one try, Bargul's work shouts (zone yell both
ways), the void's entry and its parts (immunity and channel triggered on both sides, the two Terrors at the same point), the void's
end on the last Terror, Har'gesh's own evade, the terror call's outcome (HQ2 item 1 is copied into the rows on purpose, `gen:19-21`),
the Cleric's Immolate, the Taskmaster's Hooked Net, the script-less trash and rares, the quests and the areatriggers.

## 1.16 Under the loaded module (what the as_rows state adds on a C++ world)

Nothing runs. All eight entries carry a `script_name` the module registers, so on a C++ world they run their C++ and never their rules
(`rows:47-78`); the broadcast texts, conditions 808001-808004 and the generic script 6073850 are reached only from those rules. The
only trace is the 60738 `ai_name` ('' on a C++ world, EventAI on a rows one; the lab’s section 6 point 1) and the two extra i3/w1 rows of 9.2,
neither of which a card can read: W2 (the module's class in `.npc aiinfo`) is the mode.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a06 (141 lines, one session: module unload, rows legs, module load, C++ legs) | Har'gesh's void: HG6 (combat "is immune"), HG7, HG9, HG10 (combat "Faceless Terror"), HG11, HG12, HG13 (a cast in 20 s), HG8 by eyes | partly: `console = "module unload"` / load (no longer allowed), no world proof, the hop onto his spawn spot, HG8 by eyes, HG11 a combat forbid with no chat line in its window | **rewritten** into hq-hargesh |
| a06c (121 lines, the C++ twin, i2) | a06's Krok 1-3 without the module lines | yes for its world; the twin form is gone | **removed**: hq-hargesh runs on both worlds |
| a06i3 (115 lines, the rows twin, i3) | the same | the same | **removed**: hq-hargesh runs on both worlds |
| a06w (140 lines, rows world i3) | the wipe: Two out, One `.gm on`, Har'gesh back to full, both Terrors gone (HG17) | yes; Two is not needed (with One alone his list is empty once One is GM); the C++ root after a Terror-called evade is said in comments, not read | **rewritten** into hq-hargesh-wipe (One alone, with HG18 and HG21) |
| a06wc (137 lines, the C++ twin) | the same | the same | **removed**: hq-hargesh-wipe runs on both worlds |
| a06n (163 lines, rows world i3) | the separating case (Q14): Har'gesh keeps One (offline under GM, online again at P) while Two, the Terrors' only target, leaves; he evades all the same (HG19) | yes: the cleanest read of the Terror's call; pack 1 cleared by `.aoedamage` | **rewritten** into hq-hargesh-call (with HG20's root read) |
| a06nc (163 lines, the C++ twin) | the same | the same | **removed**: hq-hargesh-call runs on both worlds |

Rewritten 3 (hq-hargesh from a06 / a06c / a06i3, hq-hargesh-wipe from a06w / a06wc, hq-hargesh-call from a06n / a06nc), new 4
(hq-figgles, hq-hatereaver, hq-bargul, hq-trash), removed 4 (the twins a06c, a06i3, a06wc, a06nc), none kept. `retire` removes
`Hateforge-Quarry/Hargesh/{a06,a06c,a06i3,a06n,a06nc,a06w,a06wc}` and their `MAP.tsv` (lines 212-218) / `INDEX.md` (lines 9-15)
entries.

## 3. Gap classes (every E and U line)

- **E** (0): none. HG8's root, read by eyes in a06, is a Lua distance read here.
- **U** (2): FG3 (a failed Corrosive Poison cannot be forced), HG14 (the void's threat add with one unit on the list).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), a level 60 warrior, `.god on` in the Setup, for every card but hq-hargesh-call. The
bosses are level 54-57: after the pull One stops attacking (`StopAttack()` in Lua) and stands in melee, so the windows are not cut short
by his swing; with One the only unit on its list the boss keeps him and casts at him. The spells are read on the wire (`start X by Y`,
sent for a non-triggered cast whether it lands or not); what a spell does to One is not read. HG6 and the Terror kills are the only
places One swings on purpose.

hq-hargesh-call: `party = ["One", "Two"]`, `group = true`, `companion = [{ name = "Two", role = "dps" }]`, Two the immortal bot as in
a06n (`.bot summon Two`, `.bot role Two dps`, `.bot attack Two`; One drops GM out of Two's reach before the attack: a bot is frozen
while its master is GM). The group's bind outlives `.instance unbind`: Two leaves the group before One's unbind and is summoned after it.

GM only for the setup and the reads (`.gm on/off`, `.god on`, `.instance unbind 808`, `.go creature|xyz`, `.damage`, `.quest add`,
`.npc aiinfo`, `.gps`, `.tele name`), each that stands in for a player act marked `# FALLBACK`.

## 5. Card plan (7 cards)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| hq-figgles | `Figgles` | i2 (or i1 / w2) | i3 (or w1) | Setup; Fight; Death; Out | W2, W3, FG1, FG2, FG4, FG5, X1, X2 | 110 s |
| hq-hatereaver | `Hatereaver` | i2 | i3 | Setup; Fight; Death | W2, W3, HA1-HA5, X1 | 100 s |
| hq-bargul | `Bargul` | i2 | i3 | Setup (with the 72 s shout wait); Fight; Death | W2, W3, BG1-BG6, X1 | 170 s |
| hq-hargesh | `Hargesh` | i2 | i3 | Setup; Fight; Void; Terrors; Death | W2, W3, HG1-HG13, HG15, Q1, X1 | 260 s |
| hq-hargesh-wipe | `Hargesh` | i2 | i3 | Setup; Void; Wipe; Again | W2, W3, HG17, HG18, X1 | 120 s |
| hq-hargesh-call | `Hargesh` | i2 | i3 | Setup; Party; Void; Call; Root | W2, W3, HG19, HG20, X1 | 200 s |
| hq-trash | `_trash` | i2 | i3 | Setup; Pack A; Heal; Pack B | W2, W3, CL1, CL2, TM1, TM2, FB1, X1 | 150 s |

Seven cards, none built. Every card runs on both worlds and is written to the C++. Expected reds: on the C++ world hq-hargesh-call's
Root step (HG20: `attack start by 60737` and `root near=yes`; D6, until HQ2 item 2); on the rows world hq-trash CL2 (D2, until the
generator's param2 is fixed); hq-hargesh-wipe's Ledge step (HG21, D4) is gone since round 2 (9.6). hq-hargesh-call's Call step is green on both worlds and that
green is HQ2 item 1: the card reads today's behaviour (its quote says so) and flips with the fix.

### 5.1 Card spec for `hq_cards.py`

Write `test-cases/Hateforge-Quarry/hq_cards.py` on the pattern of `Dragonmaw-Retreat/dr_cards.py` (`jstr` ... `render`, `write_card`,
`update_map`, `pick`, `pick_alive`, `gm_kill`, `hp_to`, `new_instance`, `lab_proof`, `pull_loops`, `engage_at_spawn`, `back_off`,
`gps_probe`, `esc`, `trtq`, `trtal`, `trtheard`, `FERR`). `OUTSIDE`, `UNBIND`, `ENTRANCE` as in 1.3. Each card's `[card]`: `dungeon =
"Hateforge Quarry"`, `suites = ["Hateforge Quarry"]`, `covers = ["modules/mod-hateforge-quarry/"]`, `depends` = the module,
`rows:HateforgeQuarry`, `trt:crates/trt/`; a header comment naming its C++ run and its rows run (5). Quotes cite the row ids. English
text. `retire` removes the seven old cards (section 2).

Rules every card keeps (Dragonmaw Retreat's 5.1 and its 9.1 findings folded in):
- **Setup premises, said, with room.** Every Setup states its premises as `premise=True` checks: the unbind answered from outside (a
  new instance), `Map: 808 (` after the walk in, W2 (either class), the boss's `seen <entry> hp` at the hop. W2 waits for its reply
  (`wait_for` 20 s) in a 22 s window; the `seen` premises run to the Setup's end mark `su`. `lab_proof` puts a `.gps` round trip
  between the pick and `.npc aiinfo`. A premise failure is "nelze posoudit". No W1 (it reads 1 on every world here).
- **Matchers fit both modes.** A chat clause holds the literal text the C++ (`DoScriptText` of the `script_texts` row) and the rows'
  broadcast both carry (`tw_world_script_texts.sql:52` against `rows:30-45`); a non-triggered spell is `start X by Y` (a once-only one
  counted `mx 1`); a triggered one (29230, 12380) is `spell X by Y` or its aura, never `start`; an aura line is unit first, `aura+|aura-
  <entry> <spell>`; the `.gps` matcher is `Map: 808 (` / `Map: 0 (`. The W2 matchers are class substrings: `typeid` names differ between
  MSVC and gcc around them.
- **Windows inside their step.** The judge cuts a check's window at the end of the step that owns its `after` mark: every hold is sized
  so the window ends inside the step (Fight holds to a+N+2 for a read to a+N). A forbid (chat, combat or wire) gets a `gps_probe`
  before its window's end, so its window holds a chat line and the silence is readable.
- **A line that can come before its window opens** (a death line racing the kill's mark, an aggro line racing `a`) is read from chat
  memory too: `trtheard('<text>')` at the step's end, E `heard=1`. Every aggro window starts at `p` (before the pull).
- **The pull near the spawn, never on it.** One hops `.go creature <guid>` (GM on), `back_off` (a pick and `{ step_back = 4 }`), `.gm
  off`, targets the boss and holds melee (`engage_at_spawn`: mark `p` before, `a` on the first `attack start by <entry>` by
  `wait_for`; `pull_loops` with the GM hit `.damage 1 1 585` after 10 s as the FALLBACK), then `StopAttack()`. A GM is off threat
  lists: nothing is pulled or read for combat while GM is on.
- **Pushes and kills.** `hp_to <n>` (FALLBACK, a GM `.damage` to n % of `health_max`) after the windows before it, mark on its reply. A
  boss's death is a gated kill (`until` on `UnitName('target')`, `.damage <health_max> 1 585`, FALLBACK) after its windows, mark `d`.
  Trash the card does not fight dies by `gm_kill` (FALLBACK) in the Setup. `.respawn` is never used.
- **Names.** trt replaces the whole words One / Two / Three in every card string; no Hateforge unit name carries one, but every by-name
  pick goes through `esc` all the same.
- FERR from Setup in every card; `.god on`: One never dies. Seven cards make seven new instances: at most 5 an hour per account.

**hq-figgles** (W2, W3, FG1, FG2, FG4, FG5, X1, X2), timeout 240.
- Setup: `OUTSIDE`, `UNBIND`, `ENTRANCE` (mark `in`), `.go creature 2570282` (SETUP), `gm_kill` of the patrolling Overseer 2570347
  (19 yd, a path; FALLBACK), W2, `seen 60736 hp` and `seen 60715 hp` premises, `trtheard` armed, `back_off`, mark `su`.
- "Fight": `engage_at_spawn` on Figgles (marks `p`, `a`), `StopAttack()`, premise E `attack start by 60715` in p..a+10 (FG5), hold to
  a+28. Checks: FG1, FG2.
- "Death": Broody by a gated kill (FALLBACK), Figgles by a gated kill (mark `d`), `trtheard('Was going to build an army')`. Check: FG4.
- "Out": `.go xyz -8172.9 -3120.0 200.0 808` (SETUP, 6 yd short of the exit), walk into 5013 (mark `out`), `gps_probe`. Check: X2.

**hq-hatereaver** (W2, W3, HA1-HA5, X1), timeout 220. Setup (hop 2570695, `back_off`; the Miners 30 yd off stay), "Fight"
(`engage_at_spawn`, `StopAttack()`, hold to a+51: Knockback throws One off, the boss walks back to him), "Death" (gated kill,
`trtheard('Activate emergency power')`). Checks: HA1-HA4 in Fight, HA5 in Death.

**hq-bargul** (W2, W3, BG1-BG6, X1), timeout 320.
- Setup: new instance (mark `in`), `.go creature 2570284` (SETUP, mark `hb`), W2, `seen 60735 hp`, `back_off`, `gm_kill` of the
  patrols 2570480, 2570432, 2570492 (31-34 yd, paths; FALLBACK), hold to hb+74 (GM on, no pull), `trtheard` of the three shouts at the
  end, mark `su`. Check: BG1 (E in hb..hb+72, mn 1 mx 1, or `heard=1`).
- "Fight": `.gm off`, `engage_at_spawn` (marks `p`, `a`), `StopAttack()`, hold to a+46. Checks: BG2-BG5.
- "Death": gated kill (mark `d`), `trtheard('Curse you.. Damn you')`. Check: BG6.

**hq-hargesh** (W2, W3, HG1-HG13, HG15, Q1, X1), timeout 420.
- Setup: new instance, `.quest add 40489` after a self pick (FALLBACK), `.go creature 2570675` (SETUP), `gm_kill` of pack 1
  (2570670-2570674; FALLBACK: a group clears it before the boss), W2, `seen 60737 hp`, `back_off`, `trtheard` armed, mark `su`.
- "Fight": `engage_at_spawn` (marks `p`, `a`), `StopAttack()`, hold to a+69. Checks: HG1, HG2, HG3, HG4.
- "Void": `hp_to 55` (mark `v`), hold to v+6; One swings 4 s (`StartAttack()`, mark `vs`), `StopAttack()`; One walks 10 yd back (mark
  `vr`), 5 s, the Lua near read; `hp_to 45` (mark `v2`), hold to v2+5, `gps_probe`. Checks: HG5 (and its F in v2..v2+4), HG6, HG7,
  HG8, HG9, HG10, HG11 (v+3 to the step's end, the probe in it).
- "Terrors": One picks a Terror (`pick_alive 'Faceless Terror'`), melee until dead, capped at 60 s (FALLBACK `.damage` at the cap),
  mark `t1`, hold to t1+9 with a `gps_probe`; the second Terror the same (mark `t2`), hold to t2+15; One walks 10 yd back (mark `tr`),
  the Lua near read. Checks: HG12, HG13.
- "Death": pick 'Har''gesh Doomcaller', the gated kill (mark `d`), `trtheard('Stronger than I have anticipated')`, the Lua leaderboard
  read waited for (1 s x 10). Checks: HG15, Q1.

**hq-hargesh-wipe** (W2, W3, HG17, HG18, X1), timeout 360. One alone. Round 2 (9.6) removed the Ledge step below (HG21 is U).
- Setup: new instance, hop 2570675, `gm_kill` of pack 1 (FALLBACK), W2, `seen 60737 hp`, `back_off`, mark `su`.
- "Ledge": `engage_at_spawn` (marks `p`, `a`), `StopAttack()`, One walks to P (-8281.6 -3721.6 134.8; he follows, mark `l` on the
  arrival), 6 s, Lua `UnitAffectingCombat('target')` printed `ledge combat=yes|no`, hold to l+11. Check: HG21 (the C++ evades: `no`; the
  rows keep fighting: red there, D4). Then `.gm on` (both worlds: his list empties, he goes home), wait for `hp+ 60737 ` or 20 s.
- "Void": `.go creature 2570675` (SETUP), `back_off`, `.gm off`, the pull, `StopAttack()`, `hp_to 55` (mark `v`): premises `seen 60738
  hp` mn 2 in v..v+6, the void line in v..v+4.
- "Wipe": `.gm on` (mark `w`; FALLBACK for a wipe), hold to w+16, `gps_probe`. Checks: HG17.
- "Again": One (GM) walks to 14 yd of him, `.gm off` there (mark `r`): he takes One and walks to him (his own evade unroots, both
  worlds); `hp_to 55` once he is in melee (mark `v3`), hold to v3+7. Check: HG18.

**hq-hargesh-call** (W2, W3, HG19, HG20, X1), timeout 420. a06n's steps in English, with its premises (pack 1 dead, Two grouped and near,
two Terrors, under 60 %, the Terrors' target Two read by `targettarget`, `forbid attack start by 60738` after One's `.gm off` at P) and:
- Setup: Two out of the group, `OUTSIDE`, `UNBIND`, Two summoned and grouped again, `ENTRANCE`, hop 2570675, W2, `seen 60737 hp`,
  `back_off`, mark `su`.
- "Void": pack 1 by `gm_kill` (FALLBACK), the pull with Two (`.bot attack Two`), `hp_to 63`, One `.gm on`, `hp_to 55` (mark `v`).
- "Call": One (GM) to P, `.gm off` there, `.damage 1` on Har'gesh (fresh threat on the online ref), mark `k2`; Lua `hold combat=yes`;
  `.bot remove Two` (FALLBACK: a player would run or die; round 3: a `.tele` is undone by the bot's dungeon catch-up, 9.7); hold to k2+22. Check: HG19 (both worlds green: HQ2 item 1's
  behaviour, said in the quote).
- "Root": One (still at P, 32 yd) walks toward him to 14 yd (`.go xyz` while GM is not used: One is off GM since `k2`; a trt walk),
  mark `r`, hold to r+13 with the Lua near read at r+8. Check: HG20 (C++ red expected, D6).

**hq-trash** (W2, W3, CL1, CL2, TM1, TM2, FB1, X1), timeout 360.
- Setup: new instance, `.go creature 2571654` (SETUP), W2 at the Cleric, `seen 60718 hp`, `seen 60723 hp`, `back_off`, mark `su`.
- "Pack A" (Cleric 2571654, Taskmasters 2570300 and 2571655, 2-3 yd apart, nothing else within 20 yd): `.gm off`, the pull on
  Taskmaster 2570300 (marks `p`, `a`), `StopAttack()`, hold to a+22. Checks: CL1, TM1, TM2.
- "Heal": pick Taskmaster 2570300 by name (`pick_alive`), `hp_to 50` (mark `h`), hold to h+16. Check: CL2. Then the three by gated
  kills (FALLBACK).
- "Pack B" (Cleric 2570664, Fireblade 2570666, Chemist 2570662, 3 yd apart, nothing else within 20 yd): `.gm on`, `.go creature
  2570666` (SETUP), `back_off`, `.gm off`, the pull on the Fireblade (marks `p2`, `a2`), `StopAttack()`, hold to a2+22, then gated kills.
  Check: FB1 (in p2..a2+6, mx 1 in a2..a2+20).

## 6. Open SELECTs (the lab, read-only)

Sixteen points, one per open question. Run each on the world DB of i1, i2, w2, i3 and w1 and answer per world in
the port notes, then a section 9.x here. Points 1, 3, 4 and 10 matter first.

1. (Answered, 9.2.) Which worlds carry the as_rows (W3) and the templates the cards rely on. Answer: `ai_name` EventAI on seven entries on
   all five worlds, on 60738 only on rows worlds; `script_name` the eight C++ names everywhere; `as_rows_texts` 12 everywhere;
   `health_max` 43899 / 10925 for 60737 / 60738 everywhere. The query asked:
   ```sql
   SELECT `entry`, `name`, `ai_name`, `script_name`, `flags_extra`, `unit_flags`, `faction`, `rank`, `spell_list_id`, `auras`, `health_min`, `health_max`, `detection_range`, `call_for_help_range`, `leash_range` FROM `creature_template` WHERE `entry` IN (60715, 60718, 60723, 60725, 60734, 60735, 60736, 60737, 60738, 60829) ORDER BY `entry`;
   SELECT COUNT(*) AS `as_rows_texts` FROM `broadcast_text` WHERE `entry` IN (6073401, 6073403, 6073501, 6073503, 6073506, 6073507, 6073508, 6073601, 6073603, 6073701, 6073703, 6073706);
   ```
2. The map's script per world (expected '' everywhere: W1 is no proof); with it the latest startup log's `[mod-hateforge-quarry]` line
   and any `Script not found` line naming 607xx:
   ```sql
   SELECT `entry`, `script_name` FROM `map_template` WHERE `entry` = 808;
   ```
3. The conditions the rows read. Expected: 117 = type 43 flags 1; 808001 = type 20 (60738, 200, 0, 1) flags 1; 808002 = type 56 (0,
   250) flags 2; 808004 = type -1 (808002, 117); 808003 absent:
   ```sql
   SELECT * FROM `conditions` WHERE `condition_entry` IN (117, 808001, 808002, 808003, 808004) ORDER BY `condition_entry`;
   ```
4. The EventAI rules per world. Expected on a world with the package: the 28 rules of `rows:51-78` (and the Slave's 1011601); none for
   the other entries:
   ```sql
   SELECT * FROM `creature_ai_events` WHERE `creature_id` IN (10116, 60712, 60715, 60718, 60723, 60725, 60734, 60735, 60736, 60737, 60738, 60829) ORDER BY `creature_id`, `id`;
   ```
5. Their steps and the Terror's generic script. Expected: the 44 steps of `rows:84-127` (6071802's `target_param2` 99, D2) and one
   generic row (delay 5, command 33, condition 808004):
   ```sql
   SELECT * FROM `creature_ai_scripts` WHERE `id` IN (SELECT `id` FROM `creature_ai_events` WHERE `creature_id` IN (60718, 60723, 60725, 60734, 60735, 60736, 60737, 60738)) ORDER BY `id`, `delay`, `priority`;
   SELECT * FROM `generic_scripts` WHERE `id` = 6073850 ORDER BY `delay`, `priority`;
   ```
6. The texts the matchers quote (text, chat type, sound) on both paths. Expected: -1999950..-1999952 type 6 (zone yell), the rest say,
   sounds 60348-60362, texts as in 1.5-1.8:
   ```sql
   SELECT * FROM `script_texts` WHERE `entry` BETWEEN -1999961 AND -1999950 ORDER BY `entry` DESC;
   SELECT `entry`, `male_text`, `chat_type`, `sound_id` FROM `broadcast_text` WHERE `entry` BETWEEN 6071800 AND 6073899 ORDER BY `entry`;
   ```
7. The spawns the cards hop to or clear (position, respawn, movement), and that 808 holds the 346 of the base:
   ```sql
   SELECT `guid`, `id`, `position_x`, `position_y`, `position_z`, `orientation`, `spawntimesecsmin`, `movement_type`, `wander_distance` FROM `creature` WHERE `guid` IN (2570282, 2570283, 2570284, 2570300, 2570347, 2570432, 2570480, 2570492, 2570662, 2570664, 2570666, 2570670, 2570671, 2570672, 2570673, 2570674, 2570675, 2570695, 2571654, 2571655) ORDER BY `guid`;
   SELECT COUNT(*) FROM `creature` WHERE `map` = 808;
   ```
8. Links and groups on 808 (expected none: Broody joins Figgles by aggro, FG5's premise):
   ```sql
   SELECT * FROM `creature_linking` WHERE `guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 808) OR `master_guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 808);
   SELECT * FROM `creature_groups` WHERE `leader_guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 808) OR `member_guid` IN (SELECT `guid` FROM `creature` WHERE `map` = 808);
   ```
9. The spell lists (targets, timers; any lab change):
   ```sql
   SELECT * FROM `creature_spells` WHERE `entry` IN (180021, 180022, 180024, 180025, 180026, 180030, 180034, 180036) ORDER BY `entry`;
   ```
10. The spells the cards count: cast times (`start` lines need a non-triggered cast), Whipped Into Shape's range (TM2: range index 1 is
    "self only", which may never reach a friend), Immune All's effect (HG6), the root and the channel. Expected: 56522 `rangeIndex` 1,
    `EffectImplicitTargetA1` 21; 56524 target 1; 12380 a channel; 29230 school immunity:
    ```sql
    SELECT `entry`, `name`, `castingTimeIndex`, `rangeIndex`, `durationIndex`, `attributes`, `attributesEx`, `channelInterruptFlags`, `effect1`, `effectApplyAuraName1`, `effectImplicitTargetA1`, `effectRadiusIndex1` FROM `spell_template` WHERE `entry` IN (5703, 10965, 11668, 11876, 12380, 12739, 13608, 17507, 19983, 24111, 27579, 27580, 27646, 28438, 29230, 56522, 56524) ORDER BY `entry`;
    ```
11. Whether 808 has saved slots (expected none: L1):
    ```sql
    SELECT * FROM `instance_data_slot` WHERE `map` = 808;
    ```
12. The two areatriggers (X1, X2). Expected as 1.2:
    ```sql
    SELECT * FROM `areatrigger_teleport` WHERE `id` IN (5009, 5013) ORDER BY `id`;
    SELECT * FROM `areatrigger_template` WHERE `id` IN (5009, 5013) ORDER BY `id`;
    ```
13. The four quests (Q1, Q2): races, objectives and givers:
    ```sql
    SELECT `entry`, `Title`, `MinLevel`, `QuestLevel`, `RequiredRaces`, `ReqCreatureOrGOId1`, `ReqCreatureOrGOCount1`, `ObjectiveText1` FROM `quest_template` WHERE `entry` IN (40463, 40489, 40504, 40539) ORDER BY `entry`;
    SELECT * FROM `creature_questrelation` WHERE `quest` IN (40463, 40489, 40504, 40539);
    SELECT * FROM `gameobject_questrelation` WHERE `quest` IN (40463, 40489, 40504, 40539) OR `id` = 2020110;
    ```
14. Every object on 808 that is not decoration or a campfire (X4), and the exit object's script (X3):
    ```sql
    SELECT g.`guid`, g.`id`, g.`state`, g.`spawn_flags`, t.`type`, t.`name`, t.`faction`, t.`flags`, t.`data0`, t.`data1`, t.`script_name` FROM `gameobject` g JOIN `gameobject_template` t ON t.`entry` = g.`id` WHERE g.`map` = 808 AND t.`type` NOT IN (5, 8, 9) ORDER BY g.`guid`;
    SELECT `entry`, `name`, `script_name` FROM `gameobject_template` WHERE `entry` = 112941;
    ```
15. The paths near the hops (T5: the patrols the Setups clear, and Shadowcaller 2570674 by Har'gesh): the farthest point from each
    spawn:
    ```sql
    SELECT `id`, COUNT(*) AS `points`, MIN(`position_x`), MAX(`position_x`), MIN(`position_y`), MAX(`position_y`), MIN(`position_z`), MAX(`position_z`) FROM `creature_movement` WHERE `id` IN (2570347, 2570432, 2570480, 2570492, 2570674, 2571537) GROUP BY `id`;
    ```
16. Any other script name on a map-808 entry (expected only the eight of 1.1):
    ```sql
    SELECT `entry`, `name`, `ai_name`, `script_name` FROM `creature_template` WHERE `entry` IN (SELECT DISTINCT `id` FROM `creature` WHERE `map` = 808) AND (`script_name` <> '' OR `ai_name` <> '') ORDER BY `entry`;
    ```

`Instance.UnloadDelay` is known (20000 on i2 / i3, 1800000 on i1 / w1 / w2): no card waits on it, no SELECT.

## 7. Notes for the first runs (guesses, said)

- `StopAttack()` after the pull: if a boss leaves One (evade) with no damage taken, the builder keeps the swing on a boss with a raised
  `health_max` (`.modify hp` sets health and max), said as a FALLBACK. Har'gesh's Fight holds 69 s; One's swing would take a level 57
  boss under 60 % well before that.
- BG1: the shout's 60 s run from Bargul's AI start, which is his creation when his grid loads. If the grid loads with the instance (the
  first `seen` at `in`), the shout can come before the hop: the zone yell reaches One anywhere on 808, so `trtheard` at the Setup's end
  catches it; if neither the window nor `heard` has it after 74 s on both worlds, BG1 goes U (the grid's AI pause) and the builder says
  so.
- HG6: the combat log line is "Har'gesh Doomcaller is immune" only if One's swing is answered as immune (school immunity 29230 against
  physical: section 6 point 10). If the log writes "Har'gesh Doomcaller's ... is absorbed" or nothing, HG6 reads `aura+ 60737 29230` on
  the wire instead (the triggered cast has no `start` line).
- HG8 / HG13 / HG20 / the "Again" step: `CheckInteractDistance('target', 3)` is 10 yd. In the void the Terrors follow One back; they do
  not move Har'gesh. After the void he chases One (no ranged AI on either side).
- HG13: on the rows a cast that came due in the void fires at once at `t2` (D8); on the C++ the Shadow Bolt comes at most 10 s on.
  The window is t2..t2+14 for both.
- HG21: the floor at P is z 134.8, so with Har'gesh in melee there his z is under 135; if he stops short on the slope (z still above),
  the C++ keeps fighting too and HG21 is green on both by accident: the builder adds a premise `.gps` at P (`Z: 134`) and, if the first
  run shows no evade on the C++, walks One 6 yd further down the pack's floor. Round 2 (9.6): neither spot is under 135 for a client
  (135.7-135.8 at P, 135.1 at the lowest point); HG21 is U and the step is gone.
- HG20: after the Terror's call the C++ Har'gesh keeps `SetRooted(true)` while `MoveTargetedHome` runs. If he stands on his home point he
  arrives and can fight again, rooted (`attack start` green, `near=no`); if not he may never arrive and stay evading (both red). Either
  is D6. On the rows world both are green.
- hq-hargesh-call keeps a06n's hazards: Two may die under both Terrors before the tele (still a Terror without a victim); Two may chase
  toward One at P (then a Terror sees One: the `attack start by 60738` forbid shows it, a card problem). One must stand 26 yd from the
  Terrors' point (P is that).
- TM2: if Whipped Into Shape's range is 0 yd (index 1), the C++ retries it every update and lands it only on a friend inside the
  combat reach; the rows' once rule re-arms on a failed cast (flags 8) but is spent when no friend is found (D3). Pack A stands 1.8-2.8
  yd apart, so both should land it; a red on both worlds is a spell-data fact, not parity.
- CL2: Pack A's Cleric may heal earlier than `h` (One's first swing on the Taskmaster takes health on the C++ side); the check counts
  any heal from `h`, so a heal before `h` does not hurt it. On the rows world nothing heals unless a friend falls under 1 % (D2).
- Seven cards make seven new instances: at most 5 an hour per account, so the lab spaces them.

## 8. Coverage check (Opus, 2026-11-02)

Board task HQ1 box 1. An independent inventory of map 808 from `sql/base` (the d6 base adds nothing on 808): every `creature` entry on
808 (19 entries, 346 spawns), its `ai_name`, `script_name`, spell list and path; every `gameobject` on 808 by template type (46: signs,
nodes, campfires, four chests, a quest shard, the exit portal; none scripted by this module); `areatrigger_teleport` / `_template` to,
from or on 808 (5009, 5013); the quests that count a map-808 unit (40463, 40489, 40504, 40539); against the module C++ (eight names, no
instance script, 987 lines) and the d6 as_rows at 3d7998c15.

### 8.1 Every row to its card

Read by a card: W2, W3, FG1, FG2, FG4, FG5, HA1-HA5, BG1-BG6, HG1-HG13, HG15, HG17-HG20, CL1, CL2, TM1, TM2, FB1, Q1, X1, X2.
No card: W1, BG7, HG16, ZP1, L1, Q2, Q3, T1-T6, X3-X5 (each with its reason); U: FG3, HG14.

### 8.2 Rows defects and module defects

Rows defects (trt, `hateforge_quarry.py` and the restore):
- D2 (medium): the Cleric's Greater Heal by target 15 with param2 99 heals only a friend under 1 %. Fix `gen:210-213`: param2 1.
- D3 (low): the Taskmaster's and the Fireblade's target 14 asks a friend in combat and gives up when none is found. Closer: target 14
  cannot drop the in-combat filter; accept (a pull takes the pack) and say it in the generator's docstring.
- D4 (low): no evade below the ledge (`gen:28-29`). A rule on a repeating in-combat timer with a position condition (if the core has
  one) or accept and keep the note. Done in hq-rows (6073710 / 808006); not measurable at pack 1 (9.6).
- D11 (restore note): put back `ai_name` only.

Module defects, the **HQ2 list** (a fix on a branch off fork/1181dev):
1. `har:300-328` the Terror's raid-wipe check is inverted: it makes Har'gesh evade when a player **is** within 250 yd of him, so a
   Terror that loses its victim (the victim dies, vanishes or leaves while the rest fight on) resets the boss to full with the group
   alive (HG19; a06n and hq-hargesh-call read it). The intent ("raid wipe") is "no live player left near him". Medium. The rows copy
   the behaviour on purpose (`gen:19-21`, generic 6073850 with 808002): the fix must land in both, the rows' condition then reversed
   (808002 flags 3, or a "no live player within 250 yd" condition).
2. `har:313` the call is `ScriptedAI::EnterEvadeMode()`, past Har'gesh's override (`har:85-93`): `SetRooted(true)` and `UNIT_STAT_ROOT`
   stay (`ScriptedAI.cpp:88-106` clears neither), so the reset Har'gesh cannot walk (D6, HG20: red on the C++ world). Medium. Fix:
   call `pCreature->AI()->EnterEvadeMode()`. The rows already undo the root: no rows fix.
3. `har:140-178` `PhaseTwo` casts the immunity, root and channel before it looks for a target, and sets `m_bPhaseTwo` only when it finds
   one: the Terrors go to the first alive non-GM player of the **map** (D7), not one in the fight, and with none (Har'gesh fighting a
   pet or an NPC alone) the three are cast again every update and no Terror comes. Low. Fix: pick from his threat list
   (`SelectAttackingTarget`), set the flag at once.
4. `har:14-18` `vfSpawnPoint[1]` is never used: both Terrors stand on point 0 (the rows copy it). Low; use point 1 for the second (and
   the rows' `rows:108` with it).
5. Dead code: Shadow Word: Pain 10894 declared and never cast, the Cleric's Immolate flag named `m_bShadowWordPainAlreadyCastedOnce`
   (`trash:8-13`, `trash:54-70`); `CheckIfAddsAreDead` counts dead Terrors into a counter that is not reset per pass (`har:180-219`,
   harmless with two). Remove / rename. No rows fix.

Not a module defect: Figgles' Corrosive Poison is one try whatever its result (`fig:40-51`); the rows do the same (flags 0), FG3 U.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every line has `mn 1 mx 1` (falls on silence and on a double); the void line has a second push with F; the once spells (FG2, CL1, FB1, HG4) count `mx 1`; HG11 / HG12 fall on a cast in the void (a `gps_probe` in each window); HG8 / HG13 / HG20 fall on the wrong distance; HG17 falls on a Terror kill or no reset |
| 2. GM-set vs played | played: every pull (an engage beside the spawn), the walk in through 5009 and out through 5013, the two Terror kills, the walk to 14 yd, One's swing for HG6 (AttackTarget(), 9.6). GM-set: the health pushes and the boss kills (gated, after their windows), the patrols and packs near a hop, the quest add, the wipe (`.gm on`), Two's departure (`.tele name`) |
| 3. places a player cannot reach | every hop is to a spawn followed by `back_off`, or to a trigger's landing; P is the pack-1 floor a group walks; the dungeon has no door, so no hop stands for opening one |
| 4. which world | W2 (the module's class at the card's unit) in every Setup, W3 (the AI name, recorded; it tells no mode) in the same reply; W1 dropped (808 has no instance script, it reads 1 everywhere); the header names each card's C++ and rows run |
| 5. shortcut kills | every boss is fought to the end of its read windows, then a gated kill; the Terrors are played (capped); One stops his swing so the windows are not cut short |
| 6. anchored windows | every window hangs on `p`, `a`, `hb`, `v`, `vs`, `vr`, `v2`, `v3`, `t1`, `t2`, `tr`, `w`, `l`, `k2`, `r`, `h`, `p2`, `a2`, `d`, `out`, set by the act or a `wait_for`, and ends inside the step that sets it |
| 7. scaled | nothing scaled; the 300 s work shout repeat and the 604800 s respawns are not waited on |
| 8. what the card does not see | the U rows (section 3); HG16 (unreachable by play); what a spell does to One; the Terrors' choice between players (D7) |
| 9. console errors | FERR from Setup in every card |
| 10. staleness | `depends` = the module, `rows:HateforgeQuarry`, `trt:crates/trt/` |

## Mechanic count

62 rows: M 59, E 0, U 3 (FG3, HG14, HG21) (W1-W3, FG1-FG5, HA1-HA5, BG1-BG7, HG1-HG21, CL1-CL2, TM1-TM2, FB1, ZP1, L1, Q1-Q3, T1-T6, X1-X5).
43 M read by a card, 16 M with no card (W1, BG7, HG16, ZP1, L1, Q2, Q3, T1-T6, X3-X5). D: 11 (D1-D11; rows defects D2, D3, D4; module
defects D6, D7; restore note D11; none D1, D5, D8, D9, D10). HQ2: 5 items. Cards: 7 (hq-figgles, hq-hatereaver, hq-bargul, hq-hargesh,
hq-hargesh-wipe, hq-hargesh-call, hq-trash), built (9.1). Old cards a06, a06c, a06i3, a06n, a06nc, a06w, a06wc retired by `hq_cards.py`.

## 9. Review

Done: the Opus review (HQ1 box 2), 9.3; its fixes are in `hq_cards.py` and the seven cards. the lab’s section 6 answers are in 9.2.

### 9.1 Build (Sonnet, 2026-11-02)

Built: `hq_cards.py` (modelled on `dr_cards.py`: same helpers, TOML writer, MAP.tsv handling, `retire()` of the seven a06* cards, `--check`)
and the seven cards of 5.1: hq-figgles (4 steps), hq-hatereaver (3), hq-bargul (3), hq-hargesh (5), hq-hargesh-wipe (5), hq-hargesh-call
(6, one written by trt: Parta), hq-trash (4). MAP.tsv and INDEX.md carry the seven lines and lost the a06* ones (INDEX.md edited by hand, the
CR16 line of the coverage table untouched). Checks: `--check` exit 0, `lint-cards` 0 errors on 7 cards, `trt play <id> --dry` clean for all
seven. Nothing was run against a world.

Spec points not followed as written, and why:
- `engage_at_spawn` in the Fight steps: the Setup already hops and backs off, so the Fight uses `engage_here`; the re-hop variant is used only
  where a second pull needs one (hq-hargesh-wipe, Void).
- Timed windows start at `anchor_on` the first `attack start` (not at a bare-wait mark): the lint rule window-anchor refuses a window that
  starts after a mark floating behind a `wait`. That is why FG2/HA2-4/BG3-5/HG2-4/TM2 are anchored and HG11 is anchored on the first Terror seen.
- Lines that can arrive just before the "reached" mark (aggro and death texts) are read twice: the chat window starts at a mark before the
  pull or the kill, and a `heard=1` read of the monster-say record (`trtwatch`) backs it up.
- hq-bargul's Setup is not a control step: it carries BG1 (the 72 s shout wait), and a failing control means "the run's setup is wrong".
- hq-hargesh-call gets an extra control step "Party" (Two added and grouped after the unbind, dr-zuluhed R7).
- The wipe card's "wait for hp+ or 20 s" is a fixed 14 s from the wipe (stamp and `hold_until`): a window needs a fixed span, and the
  evade's regeneration shows on the wire well inside it.
- The `seen 607` premise runs between `en` and `su`, not "within 15 s".
- BG1's third shout is matched as "see enough of you busy" (the apostrophe in the text would need escaping through three layers).
- HG8 / HG13 near-reads are CheckInteractDistance 3 (10 yd) with the unit 14 yd away; HG13 reads any of the three casts (D8).
- Health pushes (`hp_to`) are one sized GM hit in spell form, corrected by the effect the last hit had (armour and resist); the unit's
  immunity in the void does not stop a GM spell-form hit (read in the core), so the second push to 45 % works.
- Quest 40489 is added by `.quest add` as a FALLBACK; the giver is asked in section 6 point 13 and not yet answered.

Guesses: the kill damage is twice `health_max` rounded up to 100 (50000 for trash of unknown health), said once a second until the corpse is
seen; the call card's walk target (-8296.2, -3732.9) is about 14 yd from Har'gesh's home; W3 is a plain expect (not a premise) whose quote
says it tells no mode.

### 9.2 the lab’s section 6 answers (2026-11-02)

1. `health_max`, identical on all five worlds: 60737 43899, 60738 10925, 60734 42441, 60735 36844, 60736 29044, 60715 18539, 60829 36929,
   60718 6367, 60723 8705, 60725 7460. Only 60738 differs by mode in `ai_name`: '' on C++ worlds, EventAI on rows worlds; the other seven
   have EventAI plus their C++ `script_name` on all five worlds. `as_rows_texts` is 12 everywhere. So W3 (`AIName: EventAI`) is not a
   mode discriminator; W2 (the module's class in `.npc aiinfo`) is. Mode markers in the logs: the C++ startup line `[mod-hateforge-quarry]
   Hateforge Quarry's scripts registered from the module`; i3 logs `Script not found for mob_hateforge_cleric` / `mob_hateforge_taskmaster`.
2. Conditions 117 and 808001 are on all worlds; 808002 and 808004 exist only on i3/w1; 808003 exists nowhere.
3. The 28 EventAI rules and 44 steps are on all five worlds, including 6071802 target_param2 99 (D2 is live everywhere). i3/w1 add rule
   6073801 (60738 evade, command 39, datalong 6073850) plus generic 6073850 (delay 5, command 33, target 60737/250/8, condition 808004).
4. Map 808 script_name is '' everywhere. Points 7-16 are identical on all worlds: 346 spawns, no links or groups, no saved slots, 56522
   rangeIndex 1 target 21, 12380 channel, 29230 immunity, 17507 root aura 26, triggers 5009/5013, exit object 112941 custom_dungeon_portal.

### 9.3 Opus review (2026-11-02)

Read against 5.1, 9.1, 9.2, `agent-wiki/gaps-checklist.md`, `modules/mod-hateforge-quarry/src/` and `dr_cards.py` with its R1-R8. The
judge clips a window that runs past the end of the step that set its `after` mark; a clipped expect that finds nothing is `nelze posoudit`,
never red, so a clipped window can hide a defect. All fixes are in `hq_cards.py` (cards regenerated, never hand-edited).

- F1, hq-hargesh-call, early pull (dr-zuluhed R8): `.bot add` makes the bot follow One once it is in the world, so Two, added in the Party
  step, came to One at Har'gesh's spawn before the pull, with pack 1 still alive. Fix (the DR R8 shape): the Party step only parks Two
  offline in Stormwind (premise `(offline) to Stormwind`, window closed by `pse`); `.bot add Two` is the first action after `p`; the invite,
  revive, role and the near wait come after the pull; `.bot summon` is gone; a new premise `party=Two fight=yes` after a wait for Two in
  combat. Fixed.
- F2, hq-hargesh Terrors, windows: HG13 `end near=yes` had `within = 10` after `tr`, the step ends about 6 s later: clipped. Now
  `before = "tre"`; HG8 `void near=no` likewise bound to `vr9`. Fixed.
- F3, hq-hargesh Death, windows and restore: Q1 `slain: 1/1` had `within = 30` after `d`, past the step's end. And `.quest add` answers
  "added" even when the quest is already in the log: an earlier run's 1/1 made Q1 green without this kill. Fix: `.quest remove 40489`
  before the add, a premise `slain: 0/1` (window `q0`..`q0e`), Q1 closed by `qe`, the quest removed again at the end. Fixed.
- F4, hq-figgles Out, windows: X2 `Map: 0 (` had `within = 15` after `xo` (walk, loading screen, 3 s, `.gps`): it could close before the
  reply and ran past the step's end. Now the `.gps` read's own window, `gpo`..`xe`. Fixed.
- F5, all seven cards, windows: every `heard=1` read (`within = 3`) and W2/W3 (`within = 22` after `ai`) ran past the end of their
  step. `heard`/`heard_any` now set an end mark `<mk>e`, `lab_proof` sets `aie`; the checks use `before`. BG1's heard read too. Fixed.
- F6, hq-hargesh-wipe Ledge, windows and anchors: HG21's reset window opened at `l` (One at P), but Har'gesh follows One and can cross
  z 135 before One arrives; `hp+ 60737` cannot show on a boss at full health (One stops his swing at the pull); the `ledge combat` read sat
  at a fixed l+9 s, before he might reach the floor. Fix: the window opens at `lw`, `attack stop by 60737` is the main text (`hp+` as
  `any`), a settle loop (out of combat, or within 10 yd of One for 3 s, cap 15 s) comes before the read; the `Z: 134.` premise closes on
  `le`. Fixed. The rows red stays: no evade, no attack stop, `combat=yes`.
- F7, hq-figgles Fight, coverage: FG1's quote cited text -1999953 (Bargul's aggro); Figgles' aggro is -1999955
  (`boss_engineer_figgles.cpp:9`). Fixed.
- F8, hq-hargesh-wipe Ledge, player play: the `.gm on` after the read carried no FALLBACK note. Now marked. Fixed.
- F9, all seven cards, restore: the monster-say record was armed before One left the old instance, so a line said there (Bargul's 300 s
  shout) could pass a heard read of the new run. `trtwatch()` now runs again right after the unbind. Fixed.
- F10, guesses, left on purpose: the kill damage 2x `health_max` (the hit repeats each second until the corpse, so a short one costs only
  a tick); the call card's walk target, about 14 yd (HG20 reads near at r+8, D6 red either way on C++); the wipe card's fixed 14 s (the
  void push leaves him at 55 %, so the evade's `hp+` and the two `gone 60738` come well inside it); `.quest add 40489` stays a FALLBACK
  (now with the remove of F3) until section 6 point 13 names the giver.
- F11, risks left for the first runs: HG6 reads the combat text `Har'gesh Doomcaller is immune` (the client's combat-log wording is not
  proven on this tree; a miss is red, not silent); the Hatereaver's Knockback may throw One toward the Miners 30 yd off (the trash note
  covers a joiner); the wipe card's Again comment "4 yd from the spawn plus 10" is approximate.

Checked with no finding: cast counts use `start X by Y` (HG7 the triggered `spell 12380`); health from 9.2 (43899, 10925); W3 is a plain
expect whose quote says it tells no mode, W2 the premise; the Fight steps' long waits need no melee hold (One stops his swing on purpose;
the god One stays on the boss's list); HG6 and the Terror kills hold melee. Expected reds, each still able to fall after the fixes: C++
hq-hargesh-call Root (HG20, D6: `root near=no`), rows hq-trash Heal (CL2, D2), rows hq-hargesh-wipe Ledge (HG21, D4). Checks after the
fixes: `hq_cards.py --check` exit 0; `lint-cards` 7 cards, 0 errors; `trt play <id> --dry` ok for all seven.

### 9.4 HQ2 and hq-hargesh-call (2026-11-02)

HQ2's five items are fixed on fork trt/hq2-hateforge-quarry 3beb90a87 (Opus, not compiled; the lab built core d96ae7a4 = the e8e20a1b line + HQ2,
w2's dll swapped; i1/i2 repoint after HQ round 1). The rows side (808002 flags 2 -> 3, the second Terror on point 1) rides on hq-rows (HQ1 box 3).
hq-hargesh-call is written to the fixed behaviour:
- Call: after Two leaves, One (a live player at P, 32 yd) keeps Har'gesh from evading for 20 s (F `hp+ 60737`, F `gone 60738` in k2..k220);
  then One goes GM, the raid wipe's stand-in, and he evades and heals within 20 s with both Terrors gone (E in wp..wpe). HG19 now reads the
  intent ("no live player left near him").
- Root: One comes off GM and walks to 14 yd; HG20 / D6 green on a C++ world with HQ2 item 2.
- Expected reds until both land: the Call step on a C++ world without HQ2 and on a rows world without hq-rows; the Root step on a C++
  world without HQ2.

### 9.5 Round 1 (the lab, 2026-11-02)

Runs (cards at 8cbd6fbd0): C++ i1-20261102-120036 (figgles, hatereaver, bargul, trash), i2-20261102-120036 / -121258 / -121845 (hargesh,
wipe, call), core e8e20a1b without HQ2; rows i3-20261102-120033 / -121257 / -121844, the line's hateforge_quarry_as_rows (not hq-rows).
Green on both: hq-figgles, hq-hatereaver, hq-bargul. Every red below is a card defect unless it says otherwise; the cards are fixed in
hq_cards.py (Opus, round 1) and all seven regenerated (the shared helpers changed: `STOP` and the Lua record).

hq-trash
- CL1 "only once in a..a+20" red on both: the Cleric's Immolate comes in the pull's own packet, before the mark `a` (i1 wire 1044
  12:05:42.216, `a` 12:05:43; i3 wire 1079 12:02:35.454, `a` 12:02:36), and an expect with only `max` has `min` 1. Fix: the once-count
  runs p..a20 with `min 1, max 1`.
- FB1 rows: the same window (i3 wire 1800 12:03:34.529, `a2` 12:03:35). Fix: p2..a220, `min 1, max 1`.
- FB1 C++: a **module defect**, D12 (new): the C++ Fireblade never casts 56524 (none on the i1 wire in the whole card). The card keeps
  FB1 and states the red; it is green once HQ2 item 6 lands.
- CL2 rows (Heal): D2 as expected, waits on hq-rows.

hq-hargesh
- HG6 red on both: One never swung. `{ melee = true }` holds facing and range but starts no auto-attack in benilla, and the card's
  `StopAttack()` is a nil global (the Lua call failed; nothing was stopped either). Fix: the ZF shape (zf_cards.py WATCH_LUA): the Lua
  record keeps trtSwing by PLAYER_ENTER/LEAVE_COMBAT, trtswing() casts Attack, a plain `.damage 1` (it passes Immune All: 1 point) is the
  hit that lets the client swing, the swing is held 5 s, `{ melee = false }` stops it. `STOP` is gone from every card (the engage's
  `melee = false` is the stop).
- HG10 red on both: a summoned Terror's AttackStart writes `target 60738 -> player` at the spawn and no `attack start` (i2 wire 1219,
  1221; i3 wire 1459, 1461). Fix: `target 60738 -> player`, any `attack start by 60738 on player` / `melee by 60738 on player`,
  `per_caster`, min 2 (two Terrors, each under its own guid). Holds on HQ2 (item 3 picks from his threat list: One alone is the same).
- HG5's second push (to 45 %) never moved him: the spell form is absorbed by Immune All ("Your Smite is absorbed by Har'gesh Doomcaller");
  the forbid passed on silence. Fix: `hp_to(..., plain=True)` says the plain `.damage N` (DealDamage straight, `Commands.cpp:3032-3040`).
- HG12 / HG13 / root-off / HG15 and the C++ exit 3: the Terrors' kill fallback (`until UnitIsDead('target')` saying the hit) killed both
  Terrors and then Har'gesh: a dead target is replaced by its attacker at once, so the loop never saw a corpse and hit the next unit
  (i2 wire 1375-1391: Terrors 12:09:15.142 / 12:09:16.170, Har'gesh 2245 then 0 at 12:09:23; i3 wire 1608-1622 the same). The modules
  were right: the void ended on the second death and Shadow Bolt came 0.6 s (i2 wire 12:09:16.794) / 1.8 s (i3) after it, before the old
  mark `t2`. Fix: the Lua record counts "Faceless Terror dies." (trtTD, one per death; "You have slain" is not counted), each Terror dies to
  one guarded GM hit (said only while the target is a living Terror and the count is short; a second only 4 s later), no melee hold, and
  the mark `t1` / `t2` is set right before the hit. New premises: two `hp- 60738 0/` in the step, and no `hp- 60737 0/` before `tre`.

hq-hargesh-wipe
- Ledge (C++ red "ledge combat=no", the premise green): a card defect. The premise `Z: 134.` matched `.gps`'s `FloorZ: 134.858` while
  One's own z at P was 135.677 (i2) / 135.843 (i3). The chase ends at One's z, so Har'gesh stood at 135.7 / 135.8 (i2 wire 1289, i3 wire
  1449), never under 135, and the C++ rightly fought on (`har:248-252`). The evade seen at 12:16:22 is the card's `.gm on`. Fix: the
  premise reads ` Z: 134.` / ` Z: 133.` (One's own z), and the walk goes on from P 12 yd to -8276.4 -3709.4, the lowest point of pack 1's
  floor the runs saw (navmesh 135.1). **Open (lab):** no client z under 135 is known on pack 1's floor (navmesh 135.0-135.6 from P to
  pack B; only pack B's own spot, -8247 -3690, 80 yd from him, has path points at 134.5). If the premise fails there too, HG21 cannot be
  produced at pack 1: a `.gps` walk from P toward pack B finds the line, or the C++ ledge rule is near-dead code at this floor (a module
  note, not a fix). D4 (rows: no ledge rule) stands.

hq-hargesh-call
- Void/Call/Root red on both: a setup defect. `.bot remove` / `.bot add` dropped the Parta step's god; the re-added Two died to the
  Terrors 6 s into the void (i2 wire 2878 12:23:49.131 `hp- player-31 0/2769`; i3 the same shape). Har'gesh's list then held only One's
  offline GM ref, so his own evade ran (aura 12380 off 12:23:49.165, `hp+ 60737` 12:23:49.772, `gone 60738` 12:23:51); the void read
  (`void hp=88 below60=no`, 12:23:50) came after the reset, the Call's victim read was nil and Root followed. (The Terrors were summoned:
  i2 wire 2853-2856.) Fix: after `.revive Two` One selects Two and says `.god on` (Parta's shape; premise `god pick=Two`), then picks
  Har'gesh again for `.bot attack`; a new premise reads Two alive at the void's end. 240b0052f's Call / Root expectations are kept: on
  HQ2 the check is `!FindNearestPlayer(250)` (alive, not GM), so One near keeps him, One GM lets him evade.

HQ2 item 6 (proposal, module): `hateforge_quarry_trash.cpp:191-193` casts 56524 with `CF_FORCE_CAST` (skips `CanCastSpell`, so the
mana-less Fireblade casts as `Spell::CheckPower` allows). The general fix is in the core: `CreatureAI::CanCastSpell`'s power check
(`CreatureAI.cpp:66-68`) to take `Spell::CheckPower`'s mana-less creature exemption (`Spell.cpp:7264-7268`), which every
`DoCastSpellIfCan` of a mana-less creature needs; that is a core change outside HQ2's module scope. No rows change.

Expected reds now: rows hq-trash Heal (CL2, D2), C++ hq-trash Pack B (FB1, D12 until HQ2 item 6), rows hq-hargesh-wipe Ledge (HG21,
D4), C++ hq-hargesh-call Root without HQ2 (D6), and the Call step on a C++ world without HQ2 / a rows world without hq-rows; on HQ2
(d96ae7a4) the C++ expectations are unchanged. Checks after the fixes: `hq_cards.py --check` exit 0; `lint-cards` 7 cards, 0 errors;
`trt play <id> --dry` ok for all seven.

### 9.6 Round 2 (the lab, 2026-11-02)

Runs (cards at 5d091209f): C++ i1-20261102-124944 (trash), i2-20261102-124944 / -125709 / -130242 (hargesh, wipe, call), core d96ae7a4
(HQ2 without item 6); rows i3-20261102-124938 (trash, hargesh) / -125708 / -130241, core ed52aede, d6 9c804b6e. Confirmed from the
verdicts: hq-trash Pack A green on both (CL1 once in p..a+20: i1 wire 12:52:28, i3 12:51:41); C++ Pack B red on FB1 (no 56524 on the i1
wire: D12, HQ2 item 6 is tw-hq2 7fd96fd90, not in d96ae7a4); rows Heal red on CL2 (D2); hq-hargesh Fight, Terrors (HG12, HG13) and Death
green on both, the Void step red on HG6 alone (HG5, HG7-HG11 green, HG10 on both). Three reds, all card defects, fixed in hq_cards.py.

hq-hargesh, HG6 (One never swings, both worlds)
- Cause: One's victim was already set without melee. The spell-form push to 55 % (`hp_to`, `.damage N 1 585`, Smite 19754 in the
  combat log) goes through `Unit::DealDamage`, which calls `Attack(victim, false)` only while One has no victim: a victim, no melee
  state, no `SMSG_ATTACKSTART`. The plain `.damage 1` then found a victim and started nothing (i2-124944 wire 1329 `melee by player on
  60737 1`, no `attack start by player` in the whole run; wire 1437 `attack stop by player on 60737` at the kill proves the hidden
  victim; i3-124938 wire 1471 and 1578 the same). The Attack spell 6603 starts no swing either (`SPELL_EFFECT_ATTACK` is EffectUnused,
  `SpellEffects.cpp:157`; i2 wire 1327-1362 `start 6603 by player` every second). Lua `vs swing=nil` (i2 12:54:33.969, i3 12:53:44.059).
  ZF/GN swung only because their plain `.damage` was the fight's first hit.
- Fix: trtswing() calls `AttackTarget()` (benilla since 740c38c87, 2026-10-08: `CMSG_ATTACKSWING`; the server's `Attack(victim, true)`
  turns a held victim into melee and sends the attack start, `Unit.cpp:5122-5131`); the Attack spell stays only as the fallback when
  the global is missing. The `.damage 1` is gone. HG6 needs the swing: "is immune" is the melee answer (`VICTIMSTATE_IS_IMMUNE`,
  `Unit.cpp:1590-1593`), no spell writes it. (The note that benilla has no `AttackTarget()` predates 740c38c87.)
- Rejudge (the new card over all four recorded runs, rounds 1 and 2): over round 2's runs no clause changes against the run's card;
  round 1's runs differ only by round 1's own fixes (8cbd6fbd0 -> 5d091209f). HG6 stays red (the runs have no swing): the fix is in
  the play, a lab run proves it.

hq-hargesh-wipe, Ledge (HG21 cannot judge on both worlds)
- Cause: no reachable spot puts Har'gesh's own z under 135 at pack 1. Round 2's walk to the lowest floor point ended his chase at
  -8275.5 -3710.8 z 135.1 (i2-125709 wire 1357; i3-125708 wire 1489 z 135.1), One's `.gps` there Z 135.119 / 135.133, and the C++ fought
  on (`ledge combat=yes`, lua 13:00:22.156). Over every HQ run (rounds 1 and 2, all cards) no move of any unit and no `.gps` is under 135
  within 79 yd of his spawn; his own lowest is 135.1 (63 move points). Only pack B's floor, 81-82 yd away, has z 134.5 (60726, i3-120033
  wire 1830, i1-120036 wire 1816). The rows rule 6073710 / condition 808006 (hq-rows, GO-review.md 72-80) is the C++ line's twin (his
  own z, strictly below 135), so both are near-dead at this floor: a module note, not a defect.
- Fix: the Ledge step is removed with HG21 (U); D4 and the HG21 row say why. The card measures W2, W3, HG17, HG18, X1.
- Rejudge: over the four wipe runs (rounds 1 and 2) with the Ledge step taken out of the recorded step list (a scratch copy; a recorded
  step list matches the card by position): Setup, Void, Wipe, Again green on all four.
- Lab (optional): a `.gps` walk from P toward pack B (pack B cleared first) finds whether any spot under 135 is reachable with him in
  tow; if so, HG21 comes back as a card step there.

hq-hargesh-call, the god pick (Void cannot judge on both worlds)
- Cause: the pick came before Two was in sight. `TargetByName('Two')` ran 9 s before the re-added bot reached the Quarry (i2-130242
  trt.log 12:07:26.367Z by-name "Twom" NO MATCH over 96 candidates; wire 2817 `seen player-31` at -8308.6 -3741.3 only at 13:07:35.284;
  i3-130241 lua 13:06:53 asked, wire 2900 13:07:02.262 seen). The read said `god pick=Har'gesh Doomcaller` (lua 13:07:27.367 / 13:06:54.314),
  `.god on` found no selected player and went to One (`HandleGodCommand`: `GetSelectedPlayer()` else the speaker), and Two died again
  (`void two dead=yes`, `void hp=100` / `88 below60=no`: his evade). Name substitution works (the lua says `god Twom asked`).
- Fix: the god block comes after the wait for Two beside One (`nr`), the pick is an `until` retried until the target is Two (a plain
  'Two' literal, which the slot renamer turns into Twom / Twok), then the `god pick=` read (premise, unchanged), then `.god on`, then
  Har'gesh again for `.bot attack`. No other HQ card selects Two or a late-arriving unit for a GM command.
- Rejudge (all four call runs): over round 2's runs no clause changes (round 1's differ only by round 1's own premises and windows);
  Void stays cannot judge on every recorded run (they hold the old order), Root green on round 2's.

Expected reds now: C++ hq-trash Pack B (FB1, D12) until HQ2 item 6 (7fd96fd90) is on the C++ world; rows hq-trash Heal (CL2, D2) until
hq-rows; C++ hq-hargesh-call Root without HQ2 (D6). Checks after the fixes: `hq_cards.py --check` exit 0; `lint-cards` 7 cards, 0
errors; `trt play <id> --dry` ok for hq-hargesh, hq-hargesh-wipe, hq-hargesh-call. Needs a lab run: hq-hargesh (HG6), hq-hargesh-call
(the god pick and everything after it), hq-hargesh-wipe (four steps, a short run).

### 9.7 Round 3 root cause (Opus, 2026-11-02)

Runs (cards at 625f96b29, core c7f44d0f with HQ2 incl. item 6 25defa076, d6 40655bd1b): C++ i2-20261102-133807 (hq-hargesh) /
-135549 (hq-hargesh-call); rows i3-20261102-133803 / -135547. Two reds, both card defects; no HQ2 item, no rows item.

hq-hargesh, Void: the swing clause (`swing refused: range`, both worlds; HG5-HG11 all green, HG6 too: "You attack but Har'gesh
Doomcaller is immune." i2 13:42:40)
- Evidence: i2 wire 1321 `attack start by player on 60737` 13:42:40.293 (trtswing, AttackTarget() works), 1336 `attack stop by player`
  13:42:46.324 (the hold's `melee = false`, trt.log 12:42:46.231Z "AttackTarget() pressed"); One walks 10 yd back (`void near=no`
  lua 13:42:53); then the push to 45 %: wire 1355-1357 13:42:54.980 `attack start by player on 60737` / `melee by player on 60737
  4390 state 1` / `swing refused: range`, same ms. i3 wire 1477 / 1491 / 1508-1510 (13:42:13.973) the same.
- Cause: the push's plain `.damage N` is DIRECT_DAMAGE (`Commands.cpp:3033-3038`), and `Unit::DealDamage` runs `Attack(pVictim,
  damagetype == DIRECT_DAMAGE)` while One has no victim (`Unit.cpp:917-923`). The hold's stop had cleared the victim, so the GM hit
  started One's melee from 14 yd and the server refused it at once. The judge's GM-pull exemption (B245) did not apply: the `.damage`
  is said from an `until` chunk, which it does not read. Side effect: the client's swing then followed the Terror pick (wire 1367-1369
  13:43:00.820 `attack start by player on 60738`, a 58-point hit). Round 2 never saw it: there One never swung at all.
- Fix (hq_cards.py, card_hargesh): the push to 45 % (with its `.gps` probe and `v24`) now comes inside the hold, before `melee = false`;
  One is in reach and already has his victim, so the plain hit starts nothing. The stop, `vs6`, the 10 yd walk back and the near read
  (HG8) follow; `ve` closes after them. All marks keep their names; HG6's window vs..vs6 now holds the push too (expect, unaffected).
- Rejudge (TRT_REJUDGE_NEW, new card over the run): i2-133807 38 passed / 1 failed, i3-133803 38 / 1, no clause changed. The failed
  one is the swing clause: the refusal is in the recorded wire, only a new run can show it gone.

hq-hargesh-call, Call: premise "no Terror takes a new victim after `.gm off`" (both worlds); on C++ also HG19 (evade + heal, Terrors
gone after `wp`) and Root's HG20 (attack start on One, root near)
- Evidence: the victim was not One but Two, back in the Quarry. i2 wire 14:01:11.821 Two's `.tele name Two Stormwind`: every
  `attack stop by ... on player-31`, both Terrors run home, `attack start by 60737 on player`; 14:01:13.820 `gone player-31`; console
  14:01:12.056 "TortoiseBots: Summon requested bot Twom to -8285.8,-3724.4,136.3 map 808 by Onem" / "bringing bot Twom into the
  dungeon after master Onem", 14:01:15.056 "Summon completed for bot Twom with follow restored to Onem"; wire 14:01:15.012 `seen
  player-31 hp 37/2769 at -8285.8 -3724.4` (5 yd from One at P), 14:01:15.083 `attack start by player-31 on 60737`, 14:01:17.103
  `attack start by 60738 on player-31` (the red line). i3: console 14:00:36.930 / 14:00:39.942, wire 14:00:39.918 seen, 14:00:41.332.
- Cause: TortoiseBots' dungeon catch-up (`TortoiseBots/ai/playerbot/PlayerbotAI.cpp:3094-3106`, Issue #644): a grouped follower whose master is in a dungeon
  and who stands on another map is summoned to him (every 20 s). The `.tele` took Two out for 3 s. Round 2 never showed it: there Two
  was dead when he was sent out (`void two dead=yes`), and its consoles hold only the first summon into the dungeon (i2-130242
  13:07:32.309, i3-130241 13:06:59.258). One's `.gm off` timing and P are not at fault: no Terror line on One in the whole Call step on
  either world.
- The C++ reds that follow come from the same cause, and the module behaved as written. On HQ2 the Terror's wipe check is
  `!FindNearestPlayer(250.f)` (`boss_hargesh_doomcaller.cpp:306`). Two, alive (god) and fighting 27 yd from him, is such a player, so
  no evade after One's `.gm on` (HG19). Har'gesh took Two (wire 14:01:19.578 `attack start by 60737 on player-31`) and fought on
  through `wp`, so the walk at `rw` found no fresh pull (HG20). The rows evaded at `wp` anyway (i3 14:00:57.919 `target 60737 ->
  none`, 14:00:58.762 `hp+ 60737`). Har'gesh never turned to the returned Two there (no `attack start by 60737 on player-18` after
  14:00:39), so One GM left his list empty and the core's own evade ran; the rows' Root was green. That split is outside the card's
  premise (Two must be gone), so it is not filed.
- Fix (hq_cards.py, card_call): `.bot remove Two` in place of the `.tele`. The headless session stops at once
  (`HeadlessSessionMgr::Stop` -> `LogoutPlayer`, the `.bot remove` of the Setup, console 13:58:56.220), the group keeps him as an
  offline member, and a bot not in the world is not summoned. No uninvite: leaving the group inside the instance starts One's
  homebind timer (`Group.cpp:2321-2333`).
- Kept as is: the `.damage 1` at P also starts One's swing at 32 yd (i2 wire 14:01:08.777, i3 14:00:33.662 `swing refused:
  range`), but it is a `say` line, and the judge exempts it as the GM's own pull (swing clause PASSED on both, verdict line 70).
- Rejudge: i2-135549 35 passed / 5 failed (the premise, HG19 x2, HG20 x2), i3-135547 39 / 1 (the premise), no clause changed. The
  Call step stays cannot judge over both runs: the runs hold Two's return, and only a new run shows the premise held.

Side note (no clause reads it): a fourth Shadowcaller, 60726 guid ...39b2, not in G_PACK1 (whose three die: i2 wire 2634-2723),
is first seen at P itself (i2 wire 2434 `seen 60726 ... at -8281.6 -3721.6`) and walks a path through it. It takes One there about
15 s after `.gm off` (i2 14:01:20.941, i3 14:00:46.672). HG19's reads come before it (`hold combat` at k2, `after combat` at gone+2).
If a later round shows it in a window, the Void step can clear it with pack 1.

Expected reds now: C++ hq-trash Pack B (FB1) only on a core without HQ2 item 6; rows hq-trash Heal (CL2, D2) until hq-rows. Checks:
`hq_cards.py --check` up to date (7 cards); `lint-cards` 7 cards, 0 errors; `trt play <folder> --dry` ok for hq-hargesh and
hq-hargesh-call. Needs a lab run: hq-hargesh (Void, the swing clause) and hq-hargesh-call (Call, Root) on both worlds.
