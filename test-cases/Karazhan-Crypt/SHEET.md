# Karazhan Crypt (map 800): the audit sheet

Opus 5.5, 2026-11-02 (board KC1 box 1, EPIC10). Same structure as `test-cases/Crescent-Grove/SHEET.md` (and Maraudon, Gnomeregan).
The sheet behind `kc_cards.py` (section 5.1 is its spec). Row ids (RN3, MS4, GT2 ...) are cited in the quotes of the generated cards;
D-numbers are the parity differences of section 1.17. It covers the whole dungeon: every boss (Marrowspike, Hivaxxis, Alarus, Guard
Captain Gort, Archlich Enkhraz, Corpsemuncher, Commander Andreon), the scripted objects and events (the six Necrotic Runes and the Crypt
Watcher, the Tomb of the Unrepentant and Pauper's Walk doors, the Skeletal Remains and their 26 Remains Triggers, the tomb-bat ambush
with its Crypt Fearfeaster), the instance's zone pull, the Karazhan Crypt Gate on map 0 (Deadwind Pass) with its key rule, the three
areatriggers, the chests, the quests that count in the dungeon, and the state after a load.

Research only, no run, no MySQL. Live-only facts are open SELECTs in section 6 (copied to
the port notes; answers to the port notes). Sources:

- **C++** = `modules/mod-karazhan-crypt/src/` (this worktree, tc/kc-sheet off fork tc/cards-new-way 7006ac6e4), two files:
  `inst` = `instance_karazhan_crypt.cpp` (271 lines) and `trig` = `karazhan_crypt_triggers.cpp` (178 lines); the loader
  `mod_karazhan_crypt_loader.cpp` (26 lines, conf `mod-karazhan-crypt.Enable`, default 1; startup line "Karazhan Crypt's scripts
  registered from the module" or "[mod-karazhan-crypt] disabled"). Eight names: `instance_karazhan_crypt`, `skeletal_remains`,
  `trigger_summon_alarus`, `necrotic_rune`, `tomb_bat` (`inst:241-269`), `skeletal_remains_trigger`, `tomb_bat_event_trigger`,
  `karazhan_crypt_gate` (`trig:157-176`). The instance (`inst:13-82`): `OnObjectCreate` keeps the Tomb door 177312 and Pauper's Walk
  2006634 (`inst:29-33`); `OnCreatureEnterCombat` (`inst:35-46`: the zone pull `:37-38`, Gort's aggro say `:42-43`);
  `OnCreatureDeath` (`inst:48-81`: Marrowspike `:52-61`, Alarus `:63-72`, Gort `:74-78`). No `Load`, `Save`, `GetData` or `SetData`.
  `paupers_walk_door` (`inst:226-239`) is written but never registered.
- **rows** = d6 32089a717 (fork trt/d6-dynamic-windows), `sql/d6/karazhan_crypt_as_rows.sql` (332 lines, cited `rows:<line>`; trt
  generator `scripts/tier2/karazhan_crypt.py`, cited `gen:<line>`) with `karazhan_crypt_restore.sql` (74 lines). `ai_name`
  EventAI on 91920, 91921, 91924, 91928, 91931, 92935 (`rows:17-22`); conditions 800002-800038 (`rows:24-48`) and the shared 230000
  (SCRIPT_LOADED reversed, "the C++ is gone") and 800010 (`rows:51-55`); broadcast texts 800101-800104 (`rows:57-64`); 13 EventAI
  rules (`rows:66-82`) and their steps (`rows:84-120`); generic scripts 8000001-8000003 (`rows:122-134`); the runes' use scripts
  (`rows:136-151`); two carrier templates 800001 "Remains Trigger (rows)" and 800002 "Tomb Bats Waiting (rows)" (`rows:153-163`) with
  27 spawns 8000100-8000126 (`rows:165-325`); the six runes' `data2` = 707788800, 3 h (`rows:327-332`). **The boss rules carry no
  instance-script gate** (`rows:70-73`, condition 0; no type 63; `gen:88-105`; D2). The carriers and the runes' kneel and yells are
  gated on 230000 (inert where the C++ object script runs). On a rows world map 800 keeps `script_name` `instance_karazhan_crypt`, finds
  no script and runs `GenericInstanceData` (`Map.cpp:2003-2006`).
- **Core**: `GameObject::Use` (`GameObject.cpp:1530-1561`: `OnGameObjectUse` at `:1539`, a script returning false falls through to
  the door branch `:1555-1561`, which opens for the template's `data2` and starts `gameobject_scripts`), `GameObject::PlayerCanUse`
  (`GameObject.cpp:2335-2370`: a GM passes, a locked door refuses a keyless use), `WorldSession::HandleGameObjectUseOpcode`
  (`SpellHandler.cpp:318-321`), `Spell::EffectOpenLock` / `SendLoot` (`SpellEffects.cpp:1882-1891`, `:1937-1986`: a door opened by
  a lock spell calls `Use`), `Map::ScriptCommand_OpenDoor` (`ScriptCommands.cpp:597-637`: a door not READY aborts the script under
  data_flags 8, `:627-628`), `Map::ScriptsStart` (`Map.cpp:2543-2552`: every rows step is scheduled, it runs at the next map update,
  after the C++ hook of the same death), `ScriptMgr.cpp:4076-4079` (castTarget 2 = second on the threat list: none with one player),
  `Commands.cpp:10719-10730` (`.npc aiinfo`: `AIName: %s (%s) ScriptName: %s`, the middle one the AI class by `typeid`),
  `Commands.cpp:17901-17927` (`.debug instancedata`).
- **Same on both sides**: core `sql/base/tw_world_*.sql` plus `sql/database_updates/world` (cited `base:<table> <id>`): `creature` (250
  spawns on 800, 22 entries), `creature_template` (final values after 20260510092659 / 20260518050203), `creature_spells` 201002,
  201051-201054, 180104, 111210, `creature_linking`, `creature_movement` (5 paths), `gameobject` / `_template`, `areatrigger_teleport` /
  `_template` 5001, 5008, 5011, `quest_template` 40310, 40317, 41374, `map_template` 800 (20260511211643:4622, `script_name`
  `instance_karazhan_crypt`), the gate's B282 update 20261024204055 (14032: `data2` 655360 = 10 s, `gameobject_scripts` 14032 kneel).
  No base `creature_ai_events` names a map-800 entry; no `creature_groups`, pool or game event names a map-800 unit.
- **Docs**: `docs/am2-karazhan-crypt-module-off-findings.md`, `docs/am2-karazhan-crypt-module-move-spec.md`,
  `docs/b239-crypt-remains-module-off-spec.md` (trt repo); the module's README.
- **Old cards** = `Karazhan-Crypt/_dungeon/{a31,a31i3}`, `Karazhan-Crypt/_events/a31g` (read; section 2) and their flat copies in
  `Claude outputs/karty/test/` (deleted later).

World convention: ONE card per mechanic, the same file run on a C++ world (i1 / i2 / w2: mod-karazhan-crypt loaded) and on
a rows world (i3 / w1: the module not loaded, the as_rows applied). The world picks the mode; the card neither cleans nor switches it: no
`module load/unload`, no clean/restore SQL, no `.reload`, no `[env] d6` pin, no `i3` twin. The C++ is the reference unless proven wrong
(A16); a red rows run beside a green C++ run is a rows defect (section 8.2). A premise failure is "nelze posoudit", not red. Every card
lists both of its runs (green once on a C++ world and once on a rows world); every red names the C++ world and the rows world it
came from.

**World proof.** Two reads in every Setup. W1, the instance's store: `.debug instancedata 0 1`, then `.debug instancedata 0`. The C++
`instance_karazhan_crypt` has no `SetData` / `GetData` (the `InstanceData` defaults: the write does nothing, the read is 0): `Instance
data 0 = 0`. A rows world's `GenericInstanceData` stores it: `Instance data 0 = 1`. W2, the AI of the Crypt Watcher 91931 (`.npc aiinfo`
at 2565680), which says both the mode and the package in one line: the AI class is `trigger_summon_alarusAI` where the module runs
(the script found by name comes first) and `CreatureEventAI` where it does not; the AI name is `EventAI` with the as_rows (`rows:21`)
and `NullAI` without (the base). Unlike Crescent Grove the module owns creature AIs, so W2 alone tells the worlds apart; W1 stays as the
second proof. A C++ world carrying the as_rows runs Gort's rows beside his C++ (D2).

Classes: **M** measurable (wire / chat / trt.log / Lua / GM read), **E** eyes (a shot a person judges), **U** unobservable (the reason
given). Parity: `=` the same on both worlds, or a D-number. Column "Card": the card that reads the row, or "none" and why.

## 1. Inventory

### 1.1 Units (map 800)

| Unit | Entry | Spawn guid | Position | HP | AI |
|---|---|---|---|---|---|
| Marrowspike | 91920 | 2565347 (respawn 604800) | -11214.6 -1800.2 -28.4 | 42850 | level 62, no AI or script name (EventAI with the as_rows), list 201052; C++ `inst:52-61`; rows `rows:70`, `:88-90` |
| Hivaxxis | 91929 | 2565594 (604800) | -11255.0 -1744.5 -15.7 | | list 201053; behind the Tomb of the Unrepentant 4013011 |
| Alarus | 91928 | no spawn: summoned at the Watcher | (-11087.8 -1774.9 51.8) | 44884 | level 62, list 201054; C++ summon `inst:146-186`, death `:63-72`; rows `rows:71`, `:74`, `:91-93`, `:97-98`, `:126` |
| Crypt Watcher | 91931 | 2565680 (18000) | -11087.8 -1774.9 51.8 | 9999 | level 63, faction 35, unit_flags 4096, flags_extra 32898 (civilian, invisible trigger), base `NullAI`, script `trigger_summon_alarus` |
| Guard Captain Gort | 92935 | 2567485 (604800) | -11217.0 -1696.8 4.9, a 21-point path (movement 2) | 42959 | level 62, no AI or script name, list 111210; C++ `inst:42-43`, `:74-78`; rows `rows:72-73`, `:94-96` |
| Archlich Enkhraz | 91916 | 2565412 (604800) | -11188.2 -1791.6 4.3 | | rank 3, list 201002; base only |
| Midnight | 91927 | 2565617 | -11185.3 -1796.7 4.3 | 28 | beside Enkhraz, emote 69; no list |
| Corpsemuncher | 91917 | 2565409 (604800) | -11223.5 -1406.6 -15.4 | | list 201051; base only |
| Commander Andreon | 91919 | 2565558 (604800) | -11064.3 -1541.6 27.9 | | list 180104; 34 yd from rune 177307; base only |
| Skeletal Remains | 91924 | 96 spawns (respawn 18000), e.g. 2565490, 2565503 | | 10729 | level 61, base EventAI, script `skeletal_remains`, unit_flags 33554432 (not selectable), creature_addon stand 7 |
| Tomb Bat | 91921 | no spawn anywhere | | 2310 | script `tomb_bat`, unit_flags 33554432; template only |
| Crypt Fearfeaster | 91922 | 2567894 (natural, -11168.1 -1652.7 23.7) and the ambush's summons | | 11375 | script `generic_spell_ai` |
| trash | 14881, 91910-91913, 91915, 91918, 91923, 91925, 91926, 91930, 91932 | 147 spawns (T1) | | | lists and EventAI with no events (1.16 T1) |
| carriers (as_rows only) | 800001 x26, 800002 x1 | 8000101-8000126 at the Remains Triggers, 8000100 at Tomb Bats Waiting | | | faction 35, unit_flags 33555200, flags_extra 133250 (invisible), EventAI; D7 |

### 1.2 Objects and areatriggers

| What | Entry | Guid / position | Script |
|---|---|---|---|
| Necrotic Rune x6 | 177302, 177305, 177306, 177307, 177308, 177309 | 4013143 (-11094.0 -1624.0 28.3), 4013144 (-11030.5 -1622.5), 4013145 (-11062.8 -1612.2), 4013147 (-11096.5 -1528.9), 4013148 (-11030.8 -1611.7), 4013149 (-11094.2 -1613.1); type 0, flags 32 | `necrotic_rune` (`inst:122-144`); rows `gameobject_scripts` per guid (`rows:136-151`), `data2` 3 h (`rows:327-332`; base 196608 = 3 s) |
| Alarus's sign | 177304 | summoned at the Watcher for 1 h | the Watcher's "Alarus is out" mark (`inst:153`, `:177`; `rows:98`) |
| Tomb of the Unrepentant | 177312 | 4013011 at -11177.8 -1742.0 -15.5 (flags 16, no interact) | opened by Marrowspike's death (`inst:52-61`; `rows:88`) |
| Pauper's Walk | 2006634 | 4013110 at -11087.2 -1780.1 52.5 (flags 16) | opened by Alarus's death (`inst:63-72`; `rows:91`) |
| Remains Trigger x26 | 177310 | 4013150-4013175 (type 5) | `skeletal_remains_trigger` (`trig:116-153`); rows carriers 8000101-8000126 |
| Remains Active | 177311 | summoned, 30 min | |
| Tomb Bats Waiting | 177300 | 4013008 at -11104.3 -1797.5 52.6 (type 5), 37 yd from the entrance landing, 28 yd from the Watcher | `tomb_bat_event_trigger` (`trig:70-112`); rows carrier 8000100 |
| Tomb Bats Active | 177301 | summoned, 30 min | |
| Alarus Vortex | 177303 | no spawn, no reference | |
| Gates x11 | 177245, 177246 | 4013087-4013099, 4013276, near the runes (type 0, flags 32, `data2` 10800, no lock) | none |
| Half-Buried Treasure Chest x2 | 379545 | 4013681 (-11167.9 -1652.4 0.4), 5008785 (-11033.8 -1513.7 31.4); lock 57, respawn 432000 | base loot |
| Karazhan Crypt (Exit) | 181581 | 4012600 at -11068.3 -1814.1 54.0 | `custom_dungeon_portal`: registered nowhere |
| Karazhan Crypt (Collision) | 181582 | 4012598 | none |
| **Karazhan Crypt Gate** (map 0) | 177203 | 14032 at -11067.9 -1824.7 60.2; door, flags 32, lock 1658 (key 51356, and Pick Lock / blasting slots), `data2` 655360 = 10 s (B282) | `karazhan_crypt_gate` (`trig:19-66`); rows: the lock alone and B282's kneel |
| areatrigger 5008 "in" | | map 0 at -11068.3 -1811.7 53, r 3, level 55 | to 800 at -11068.1 -1806.4 52.7 o 1.5 |
| areatrigger 5011 "out" | | 800 at -11068.3 -1814.1 54.0 | to map 0 at -11068.9 -1828.6 60.26 o 3.1 (4 yd outside the gate) |
| areatrigger 5001 | | 800 at x -1168.4 (a typo for -11168?) | no teleport row; nothing reaches it |

### 1.3 The way in and the outside point

`OUTSIDE = ".go xyz -11068.9 -1828.6 60.26 0"` (5011's target, 4 yd outside the gate, a31g's proven click point), `UNBIND = ".instance
unbind 800"`, `ENTRANCE = ".go xyz -11068.1 -1806.4 52.7 800"` (5008's target). The gate 14032 stands between the outside point and
5008: a player walks in only through it (the key, kc-gate). Every hop inside is a SETUP hop with GM on, to a spawn (`.go creature`) or an
object (`.go object`); a hop past a shut door (the Tomb of the Unrepentant before Marrowspike dies, Pauper's Walk before Alarus dies) is
never made: Hivaxxis is reached after the read that the Tomb door is open.

No computed stand points (Crescent Grove round 1: two of five fell under the map). Every pull is at the spawn: `.go creature <guid>` (it
follows a walker's live spot: Gort), `engage_at_spawn`. The levels 61-63 here make the aggro radius large for a level 60 One: a `.gm off`
at a spawn pulls at once.

The bat ambush's trigger 4013008 is 28 yd from the Watcher and 37 yd from the landing: no Setup hop comes within its 20 yd, so only
kc-tombbats meets it (any card's FERR still holds if a run strays there).

### 1.4 Which world, "W"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| W1 | the instance store answers a write | no `SetData` / `GetData` (`inst`): the read is 0 | `GenericInstanceData` stores it | `.debug instancedata 0 1`, the reply waited for, `.debug instancedata 0` waited for (`wait_for` 20 s): premise E `Instance data 0 = 0\|Instance data 0 = 1` in w..w+22 (records the world) | M | world proof | every card |
| W2 | the module and the as_rows at the Watcher | `AIName: NullAI (...trigger_summon_alarusAI)` without the as_rows, `AIName: EventAI (...trigger_summon_alarusAI)` with | `AIName: EventAI (...CreatureEventAI)` | `.go creature 2565680` (GM on: the invisible trigger is seen), pick 'Crypt Watcher', a `.gps` round trip (the barrier), `.npc aiinfo`, the `AIName: ` reply waited for: premise E `trigger_summon_alarusAI\|CreatureEventAI` in ai..ai+22 (records the mode) and `AIName: EventAI\|AIName: NullAI` (records the package; the lint's lab proof) | M | world proof | every card |

## 1.5 The Necrotic Runes and the Crypt Watcher, "RN"

Six runes stand in the north hall (z 28), 150-250 yd from the Watcher at the entrance. A click out of combat opens the rune for 3 h and
the player kneels; three of them make the Watcher yell. When all six stand open (state ACTIVE) the Watcher summons Alarus beside himself
(C++ every update, `inst:150-185`; rows a 1 s out-of-combat timer under 800024, `rows:74`), unless the sign 177304 (1 h) stands within
20 yd or an Alarus lives within 100 yd.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| RN1 | a click out of combat opens the rune (3 h) | `inst:126` `UseDoorOrButton(10800)` | the door branch with `data2` 3 h (`rows:327-332`) | per rune: E `go~ <entry> state 1 -> 0` (wire) in u..u+4, mn 1; `.gobject info <guid>` at u+3: E `GO State: 0` | M | = | kc-runes |
| RN2 | the player kneels, once per click | `inst:127` | `rows:140` and the five like it (kneel under 800002 = AND(230000, 999)) | per rune: E `emote 16 by player` in u..u+3, mn 1 mx 1 | M | = | kc-runes |
| RN3 | at 177302 the Watcher yells "Those runes hold the remains of heroes of many good deeds, much better than you adventurer types will ever be." | `inst:133` (`MonsterYell`, raw text) | `rows:142` (800101, chat type 1) | E `Those runes hold the remains of heroes` (chat) in u1..u1+5, mn 1 mx 1 | M | = | kc-runes |
| RN4 | at 177306 "Do my words fall on deaf ears? Or are you just doing this out of spite?" | `inst:134` | 800102 | E `Do my words fall on deaf ears?` (chat) in u3..u3+5, mn 1 mx 1 | M | = | kc-runes |
| RN5 | at 177308 "Is this why you've come here, to defile sacred graves in search of precious baubles?" | `inst:135` | 800103 | E `to defile sacred graves` (chat) in u5..u5+5, mn 1 mx 1 | M | = | kc-runes |
| RN6 | 177305, 177307, 177309 make no line | no case | no yell step | F `Those runes hold\|deaf ears\|sacred graves` (chat) in u2..u2+5, u4..u4+5, u6..u6+5 (a `.gps` line closes each window) | M | = | kc-runes |
| RN7 | the sixth open rune brings Alarus at the Watcher; he yells "It seems words alone aren't enough to deter you. Find me, and meet your untimely end!" | `inst:172-181` | `rows:97-98`, `:126` (8000001) | E `words alone aren't enough to deter you` (chat) in u6..u6+8, mn 1 mx 1 | M | = | kc-runes |
| RN8 | no second Alarus while one lives (100 yd) or the sign stands (20 yd, 1 h) | `inst:153`, `:172` | 800022, 800023 (`rows:24-48`) | F `words alone aren't enough` (chat) in u6+8..u6+30; the `.gps` at about u6+27.5 is the chat line inside it (9.3 K6) | M | = | kc-runes |
| RN9 | a rune used in combat: no kneel, no Watcher line | `inst:138-141` | the kneel and the yell under 800002 (999: not in combat) | E-free window: F `emote 16 by player` (wire) in f1..f1+4; F `Those runes hold the remains` (chat) in f1..f1+6 | M | = | kc-rune-combat |
| RN10 | a rune used in combat stays shut | KC2 item 2 (fork 179e8ffa7): the use script returns true, the core's door branch (`GameObject.cpp:1555-1561`) does not run; before it `return false` (`inst:141`) opened it | the door branch opens it (no shut-again step yet) | `.gobject info 4013143` at mark g1 (after the click): E `GO State: 1`, F `GO State: 0` | M | D4 | kc-rune-combat |
| RN11 | in combat the C++ says "You are in combat." (a notification) | `inst:140` `SendNotification` | none: no step notifies | a Lua frame on `UI_ERROR_MESSAGE` (`trtnote`, armed before the click), read at f1+2, every message since the click kept; `.debug instancedata 0` read again at f1+2.5: E `note=combat` (lua) `when` `Instance data 0 = 0` (C++), E `note=none` `when` `Instance data 0 = 1` (rows, the D4 gap; 9.2 K4) | M | D4 | kc-rune-combat |
| RN12 | the in-combat open lasts `data2`: 3 s on a world without the as_rows, 3 h with | the template | `rows:327-332` | none: a data value, not a mode; section 6 point 5 says which worlds carry 3 h (D9) | M | D9 | none |
| RN13 | the Watcher missing within 300 yd when a rune is clicked | `inst:129-135`: no null check before `MonsterYell` (a crash) | the yell step finds no target and is skipped | none: making the trigger disappear is a GM act (`.npc delete`), and it would crash a C++ world; KC2 item 3 | U | KC2 | none |

## 1.6 Alarus (91928), "AL"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| AL1 | 15232 on the victim from 1 s, every 3 s (cast flags 12) | base list 201054 | the same | E `15232 by 91928` in a..a+5 | M | = | kc-alarus |
| AL2 | 16431 on himself at 6 s, every 12 s | base list 201054 (target 0) | the same | E `16431 by 91928` in a+5..a+8 | M | = | kc-alarus |
| AL3 | 17738 on the second on the threat list at 16 s, every 28-30 s | base list 201054 (target 2) | the same | none: with One alone there is no second target (`ScriptMgr.cpp:4076-4079`), the spell never fires | U | = | none |
| AL4 | his death says "Another... corpse... to the pile." | `inst:63-69` (only while Pauper's Walk is shut) | `rows:71`, `:92` (after the door step, which aborts when it is open) | E `Another... corpse... to the pile.` (chat) in d..d+4, mn 1 mx 1 | M | = | kc-alarus |
| AL5 | the door-creak 6762 on the music channel | `inst:70` `PlayDirectMusic` | `rows:93` (command 16, flag 8 = music) | E `sound music 6762` (wire) in d..d+4, mn 1 mx 1 | M | = | kc-alarus |
| AL6 | his death opens Pauper's Walk 4013110 for 3 h | `inst:68` | `rows:91` (command 11, abort if open) | E `go~ 2006634 state 1 -> 0` (wire) in d..d+4, mn 1; `.gobject info 4013110` at d+3: E `GO State: 0` | M | = | kc-alarus |
| AL7 | his kill counts for 40310 "The Depths of Karazhan VII" (Horde, races 434) / 40317 "The Mystery of Karazhan VII" (Alliance, races 589) | base `quest_template` (kill 91928 x1) | the same | the quest by `.quest add` per `trtal()` (One's race; FALLBACK: the givers stand in Stonard and Deadwind); `trtq` waited for up to 10 s after the kill: E `qlog done=1`; `.quest status` by a self pick: E `[COMPLETE]` | M | = | kc-alarus |
| AL8 | the C++ and the rows dedupe the death by the door, not by a gate | the hook runs inside the kill (shut door: open, say, music) | the steps are scheduled (`Map.cpp:2543-2552`), run after it and abort on the open door (`ScriptCommands.cpp:627-628`) | covered by AL4 / AL5 `mx 1` on a C++ world carrying the as_rows | M | = | kc-alarus |

## 1.7 Marrowspike (91920), the Tomb of the Unrepentant and Hivaxxis (91929), "MS", "HX"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| MS1 | 16727 on the victim at 10 s, every 15-18 s | base list 201052 | the same | E `16727 by 91920` in a+9..a+12 | M | = | kc-marrowspike |
| MS2 | Cleave 15579 on the second target at 4 s, every 8-10 s | base list 201052 (target 2) | the same | none: one player, no second target | U | = | none |
| MS3 | Knock Away 10101 on the second target at 8 s, every 12-14 s | base list 201052 (target 2) | the same | none: the same | U | = | none |
| MS4 | his death opens the Tomb of the Unrepentant 4013011 for 3 h | `inst:52-57` | `rows:70`, `:88` | E `go~ 177312 state 1 -> 0` (wire) in d..d+4, mn 1; `.gobject info 4013011` at d+3: E `GO State: 0` | M | = | kc-marrowspike |
| MS5 | his emote "A loud creaking echoes across the crypt..." | `inst:58` `MonsterTextEmote` | `rows:89` (TALK type 2) | E `A loud creaking echoes across the crypt` (chat) in d..d+4, mn 1 mx 1 | M | = | kc-marrowspike |
| MS6 | the door-creak 6762 on the music channel | `inst:59` | `rows:90` | E `sound music 6762` (wire) in d..d+4, mn 1 mx 1 | M | = | kc-marrowspike |
| MS7 | the door stays open while the card goes on to Hivaxxis | `UseDoorOrButton(10800)` | command 11 datalong2 10800 | `.gobject info 4013011` at hx (before the hop): E `GO State: 0` | M | = | kc-marrowspike |
| HX1 | Hivaxxis: 12252 on the victim at 8-12 s, every 8-12 s (230: list 201053, 12252 prob 100, flags 4, initial 8-12 s, repeat 8-12 s) | base list 201053 | the same | One stands 3.5 yd south-west of his spawn (9.3 K7); premise `melee by 91929 on player` x2 in a2..a2+7; E `12252 by 91929` in a2+7..a2+13; hold to a2+16; `.npc aiinfo` at a2+5 (record, 9.2 K5) | M | = | kc-marrowspike |
| HX2 | 3609 on the second target at 12 s | base list 201053 (target 2) | the same | none: one player | U | = | none |
| HX3 | 19469 on a random target not on top at 16 s | base list 201053 (target 5) | the same | none: one player | U | = | none |

## 1.8 Guard Captain Gort (92935), "GO"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GO1 | his aggro says "You have come farther than most. Now you will join us in this crypt!" | `inst:42-43` `MonsterSay(66105)` | `rows:72`, `:94` (condition 0) | E `You have come farther than most` (chat) in p..a+4, mn 1 mx 1 | M | D2 | kc-gort |
| GO2 | 16867 on himself at 7-10 s, every 15 s | base list 111210 | the same | E `16867 by 92935` in a+6..a+11 | M | = | kc-gort |
| GO3 | his death says "His grips holds me no longer... Find the runes and set us free..." | `inst:76` | `rows:73`, `:95` (condition 0) | E `His grips holds me no longer` (chat) in d..d+4, mn 1 mx 1 | M | D2 | kc-gort |
| GO4 | the door-creak 6762 at his death (no door; unconditional) | `inst:77` | `rows:96` | E `sound music 6762` (wire) in d..d+4, mn 1 mx 1 | M | D2 | kc-gort |
| GO5 | he walks a 21-point path | base `creature_movement` (movement type 2) | the same | none: base; `.go creature 2567485` follows the live spot | M | = | none |

## 1.9 The other bosses (base only), "EK", "CM", "AN"

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| EK1 | Archlich Enkhraz: 18763 on the victim at 4-9 s, every 8-14 s | base list 201002 | E `18763 by 91916` in a+3..a+10 | M | = | kc-enkhraz |
| EK2 | 18099 on the victim at 6-9 s, every 10-15 s | base list 201002 | E `18099 by 91916` in a+5..a+10 | M | = | kc-enkhraz |
| EK3 | 12096 on the victim at 12-17 s, every 15-16 s | base list 201002 | E `12096 by 91916` in a+11..a+18 | M | = | kc-enkhraz |
| EK4 | 17715 on himself at 40-50 s, every 30-35 s | base list 201002 | E `17715 by 91916` in a+39..a+52 | M | = | kc-enkhraz |
| EK5 | Midnight 91927 stands beside him (28 hp, emote 69) | base | none: a prop; no list, no link | M | = | none |
| CM1 | Corpsemuncher: 25052 on the victim from 1 s, every 4 s (cast flags 12) | base list 201051 | E `25052 by 91917` in a..a+3 | M | = | kc-corpsemuncher |
| CM2 | 26103 on the victim at 5 s, every 25 s (cast flags 41) | base list 201051 | E `26103 by 91917` in a+4..a+7 | M | = | kc-corpsemuncher |
| AN1 | Commander Andreon: 15708 on the victim at 1-2 s, every 20 s | base list 180104 | E `15708 by 91919` in a..a+3 | M | = | kc-andreon |
| AN2 | 26048 on the victim at 3-4 s, every 45 s | base list 180104 | E `26048 by 91919` in a+2..a+5 | M | = | kc-andreon |
| AN3 | 16867 on himself at 7-10 s, every 15 s | base list 180104 | E `16867 by 91919` in a+6..a+11 | M | = | kc-andreon |

Each has no module or rows rule: the same rows on both worlds; the cards prove the lists run under either AI (the zone pull aside, D1).

## 1.10 The Skeletal Remains and their triggers, "SR"

26 Remains Triggers 177310 lie among 96 Skeletal Remains. Each 2.5 s, if no Remains Active 177311 stands within 10 yd, every player
within 15 yd makes the trigger place a 177311 (30 min) and hears music 335; every remains within 30 yd of a 177311 stands and fights.
C++: `trig:116-153`, `inst:190-222`. Rows: the carrier 800001 at each trigger (`rows:81`, `:117-118`, 800032), generic script 8000002
(`rows:127-129`, 800034 = alive within 14 yd), the remains' rules 9192401-9192403 (`rows:75-77`, `:99-107`, 800030).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| SR1 | a remains lies dead and cannot be selected | `inst:194-199` Reset | `rows:75`, `:99-101` and the template's flag | One `.gm off` at 2565503 (28 yd from the nearest trigger, outside its 15 yd), `pick('Skeletal Remains')`, `rem=` read at rb: E `rem=none` (lua) in rb..rb+3 | M | = | kc-remains |
| SR2 | a player within 15 yd of a trigger hears music 335, once | `trig:141-146` | `rows:118`, `:129` | `.go xyz -11145 -1805 -28.5 800` (a31's point: 7.8 yd from trigger 4013151 and from remains 2565490), `.gm off`: E `sound music 335` (wire) in rm..rm+20, mn 1 mx 1 | M | = | kc-remains |
| SR3 | the trigger places Remains Active 177311 | `trig:143` | `rows:128` | E `go+ 177311` (wire) in rm..rm+6, mn 1 | M | = | kc-remains |
| SR4 | a remains within 30 yd of the sign stands and can be selected | `inst:202-206` | `rows:77`, `:105-107` (800030) | `pick('Skeletal Remains')` at ra (rm+6): E `rem=sel` (lua) in ra..ra+3 | M | = | kc-remains |
| SR5 | a risen remains attacks a player in reach | `inst:207-211` | EventAI melee | E `attack start by 91924` (wire) in rm..rm+12 | M | = | kc-remains |
| SR6 | a remains that evades lies down again (and rises at once while the sign stands) | Reset on evade | `rows:76`, `:102-104` | none: an evade is not played (One with `.god on` does not leave) | M | = | none |
| SR7 | a killed remains respawns in 30 min | `inst:217-220` `SetRespawnTime(1800)` | the spawn's own 18000 s (`base:creature`, `rows:14-15`) | none: a 30 min wait | M | D8 | none |

## 1.11 The tomb-bat ambush, "TB"

Tomb Bats Waiting 177300 (4013008) stands in the entrance hall. Each 2.5 s, if no Tomb Bats Active 177301 stands within 10 yd, every
player within 20 yd makes it place a 177301 (30 min) and hears music 1171; 7 s later a Crypt Fearfeaster 91922 comes at -11063.4
-1795.69 56.65 (150 s, timed or corpse) unless one stands within 20 yd of the player. C++ `trig:70-112`; rows carrier 800002 (`rows:82`,
`:119-120`, 800035), generic script 8000003 (`rows:130-134`, 800037, 800038).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| TB1 | a player within 20 yd hears music 1171, once | `trig:95-98` | `rows:120`, `:132` | `walk_to` from the landing toward the Watcher across the trigger (mark `tb` when the music came): E `sound music 1171` (wire) in tb0..tb+1, mn 1 mx 1, and F it in e1..e2e (the Ambush step; 9.2 K3) | M | = | kc-tombbats |
| TB2 | the trigger places Tomb Bats Active 177301 | `trig:97` | `rows:131` | E `go+ 177301` (wire) in tb0..tb+1, mn 1 | M | = | kc-tombbats |
| TB3 | 7 s later a Crypt Fearfeaster comes near the entrance | `trig:100-104` | `rows:133-134` | `pick('Crypt Fearfeaster')`, `ff=near\|far\|none` by `CheckInteractDistance(t, 4)` (30 yd; the natural one stands 170 yd off) at tb+10: E `ff=near` (lua) | M | = | kc-tombbats |
| TB4 | it comes no sooner than 7 s | the delayed call | `rows:133-134` (delay 7) | `ff=` at tb+3: E `ff=far\|ff=none` (lua) | M | = | kc-tombbats |
| TB5 | the Fearfeaster despawns 150 s out of combat | TIMED_OR_CORPSE 150 s | the same (command 10, 150000) | none: a core timer, 150 s of waiting | M | = | none |
| TB6 | the Tomb Bats 91921 rise near 177301 | `inst:86-118` | `rows:78-80`, `:108-116` | none: no Tomb Bat is spawned anywhere (`base:creature`), nothing rises on either world | M | = | none |

## 1.12 The zone pull, "ZP"

The module's intent (as in Crescent Grove): a creature entering combat pulls every player in the instance into its fight. `SetInCombatState`
flags the creature in combat (`Unit.cpp:6595`) before `OnEnterCombat` calls the hook (`:6620`), so `if (IsAlive() && !IsInCombat())`
(`inst:37-38`) is false on every ordinary aggro: the C++ pulls nobody. The rows have no pull rule. Both worlds today: nobody pulled (D1).

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| ZP1 | a creature's pull puts a far player of the group in combat | KC2 item 1 (fork 179e8ffa7) dropped the dead `!IsInCombat()` test (`inst:37-38`): the pull runs | none (no command 49) until kc-rows' pull rules | Two parked at the landing; One pulls Andreon 2565558 (about 270 yd off: outside Two's view? section 7) or a Risen Crypt Guard near the landing; One's Lua on Two by name (`trttwo`): premise `two=calm`, then E `two=combat` with the premise `vis=1 far=1` | M | D1 | kc-zone-pull |
| ZP2 | the far player stays in combat while the fight lasts (the 3 s re-pulse) | after the fix: `Creature.cpp:930` | after the rows rules: the same | E `two=combat` at a+12 | M | D1 | kc-zone-pull |

## 1.13 The Karazhan Crypt Gate (map 0), "GT"

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| GT1 | without the key a player's use leaves the gate shut | the lock: `PlayerCanUse` refuses before `Use` (`GameObject.cpp:2349-2370`, `SpellHandler.cpp:318`) | the same | `.additem 51356 -1` (premise: no key), `.gm off`, `{ use = { object = 14032 } }`, `.gobject info 14032` at g2: E `GO State: 1`, F `GO State: 0` | M | = | kc-gate |
| GT2 | with the key the player's click opens it | Opening 6247 -> `Use` -> `trig:21-23` `UseDoorOrButton(10)` | the door branch (`data2` 10 s, B282) | `.additem 51356 1`, `{ click = { object = 14032 } }`: E `go~ 177203 state 1 -> 0` (wire) in k0..k0+2, mn 1; `.gobject info 14032` at k1: E `GO State: 0` | M | = | kc-gate |
| GT3 | the player kneels | `trig:24` | B282 `gameobject_scripts` 14032 | E `emote 16 by player` (wire) in k0..k0+2, mn 1 mx 1 | M | = | kc-gate |
| GT4 | it shuts about 10 s later | `UseDoorOrButton(10)` | `data2` 655360 | E `go~ 177203 state 0 -> 1` (wire) in k0+8..k0+14, mn 1, in the step of k0 ("Key", held to k0+14; 9.2 K2); `.gobject info 14032` at k0+16: E `GO State: 1` | M | = | kc-gate |
| GT5 | a lock skill without the key (Pick Lock, blasting) | the lock passes, `trig:29-30`: "Requires Karazhan Crypt Key.", the gate stays shut | the lock passes, the gate opens 10 s, the kneel | none: One is a warrior; Pick Lock needs a rogue (section 6 point 12 asks the lock's slots) | U | D3 | none |
| GT6 | the gate shuts 10 s after a keyed open, by its template | KC2 item 5 (fork 179e8ffa7) removed the 25 s back timer (`trig:60-65`, `:40-58`) | the same | none: GT3 / GT4 read the 10 s close | M | = | none |
| GT7 | the walk through the open gate reaches 5008 and enters | base `areatrigger_teleport` 5008 | the same | kc-reload: the click, then `walk_to` -11068.3 -1811.7, `until IsInInstance()` (mark `in`) | M | = | kc-reload |

## 1.14 The state after a load ("L")

C++: no `Save` / `Load`; the instance remembers nothing; a dead boss stays dead by the core's saved respawn time (604800 s). Rows:
`GenericInstanceData` saves what is written (W1's slot 0); nothing in the crypt writes a slot. Read on i2 / i3 only (unload delay 20000
ms; 1800000 on i1, w1, w2). Marks `out`, `in`.

| # | Mechanic | C++ | Rows | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|---|
| L1 | Marrowspike stays dead after a load | core respawn save | the same | `.go creature 2565347` (SETUP hop), `pick`: E `ms=dead\|none` at in+12 | M | = | kc-reload |
| L2 | the Tomb of the Unrepentant after a load stands open again while Marrowspike stays dead (Hivaxxis not sealed) | KC2 item 6 (fork 179e8ffa7): `Save` / `Load` keep the Marrowspike and Alarus deaths, `OnObjectCreate` sets 177312 / 2006634 ACTIVE (no `SetData`, W1 stays 0); before it nothing reopened it | nothing reopens it: the door comes back in its template state (shut) | rune 1 toggled open before the walk out (premise `GO State: 0` at rw) and read shut after the load (premise `GO State: 1` at rx: the load is proven); `.gobject info 4013011` at ld: E `GO State: 0`, F `GO State: 1` | M | D10 | kc-reload |
| L3 | the store across a load | none | generic save | none: no mechanic reads a slot | M | = | none |

## 1.15 Quests and loot ("Q")

| # | Mechanic | Source | Card reads | Class | Parity | Card |
|---|---|---|---|---|---|---|
| Q1 | Alarus's kill counts (40310 / 40317) | base | AL7 | M | = | kc-alarus |
| Q2 | 41374 "No Honor Among Chefs": item 41416 from the Ravenous Strigoi 91910 | base loot / `quest_template` | none: loot, outside module and rows | M | = | none |
| Q3 | every boss drops the Crest of Valor 41985 for 41890 / 41897 (quest drop) | base loot | none: loot | M | = | none |
| Q4 | the key 51356 from the quest chain 40308 / 40315 (V) onward | base | none: kc-gate takes the key by `.additem` (FALLBACK) | M | = | none |

## 1.16 Trash, objects and areatriggers ("T", "X")

| # | What | Source | Class | Card |
|---|---|---|---|---|
| T1 | trash spell lists and AIs: 91910 Ravenous Strigoi (`generic_spell_ai`), 91913 Forlorn Shrieker (201050), 91918 Shadowblade Spectre (201080), 91923 Unseen Stalker (201001), 91930 Tomb Creeper (115510), 91932 Drowned Sinner (919320), 91926 Rotten Zombie (180018, EventAI with no events), 91911 Forgotten Soul (EventAI with no events), 91912, 91915, 91925, 14881 | base | M | none: base, the same rows on both worlds |
| T2 | five paths: 2571714 (91925, 34 points), 2567896 (91923, 34), 2567938 (91923, 5), 2567937 (91923, 6), 2568426 (91925, 3) | base `creature_movement` | M | none: base |
| T3 | linking: 2568423, 2568424 (91925) -> 2568425 (91918), flag 3; 2565645 -> 2565646 (91925), flag 3073 | base `creature_linking` | M | none: base, no module or rows part |
| T4 | the Half-Buried Treasure Chests 379545 (lock 57) | base | M | none: base loot |
| T5 | the eleven Gates 177245 / 177246 (no lock, no script) | base | M | none: base doors |
| T6 | the natural Crypt Fearfeaster 2567894 | base | M | none (kc-tombbats tells it from the summon by distance) |
| T7 | Midnight 91927 | base | M | none (EK5) |
| X1 | 5008 in: lands at -11068.1 -1806.4 | base `areatrigger_teleport` | M | kc-reload (`.gps` at in+2: E `X: -11068`, E `Y: -1806`) |
| X2 | 5011 out: lands at -11068.9 -1828.6 on map 0 | base | M | kc-reload (`.gps` at out+3: E `Map: 0 (Eastern Kingdoms)`, E `Y: -1828`; X and Z may be ground-snapped) |
| X3 | 5008's level 55 | base | M | none: One is 60; a level probe is no player act here |
| X4 | 5001 at x -1168.4 with no teleport row | base `areatrigger_template` | M | none: nothing reaches it (section 6 point 11) |
| X5 | the exit portal 181581 with an unregistered `custom_dungeon_portal` | base | M | none: type 5 is not usable; 5011 carries the exit |
| X6 | the collision 181582 | base | M | none: a wall |

## 1.17 Parity differences (D)

| D | What differs | C++ | Rows | Kind, severity | Seen by |
|---|---|---|---|---|---|
| D1 | the zone pull | KC2 item 1 (fork 179e8ffa7): the pull runs (before it, dead code on the ordinary aggro, `inst:37-38` after `Unit.cpp:6595`) | no pull rule | **rows defect, high for the design**: pull rules with command 49 under 43001-gated map conditions, as cg-rows, come with kc-rows; seen only with two players | ZP1 / ZP2 (kc-zone-pull): red on the rows world until kc-rows, and on a C++ world before the lab’s build of KC2 |
| D2 | Gort's lines and music on a C++ world carrying the as_rows | once (`inst:42-43`, `:74-78`) | 9293501 / 9293502 have condition 0 (`rows:72-73`): they fire beside the C++ (a31 Krok 7 saw two 6762) | **rows defect, medium**: gate 9293501 / 9293502 on 43001 (CONDITION_INSTANCE_SCRIPTED reversed), and 9192001 / 9192801 for form (they dedupe by the door today, AL8) | GO1, GO3, GO4 (`mx 1`): red on the C++ worlds i1, i2, w2 (230 section 6 point 1: all five worlds carry the rules) until kc-rows gates them; once on i3 / w1 |
| D3 | the gate opened by a lock skill without the key | "Requires Karazhan Crypt Key.", shut (`trig:29-30`) | opens 10 s, kneel | **rows defect, low**: a `gameobject_scripts` 14032 step that shuts the gate again unless the user carries 51356 (no script command sends a notification) | nobody (GT5 is U for a warrior One) |
| D4 | a rune used in combat | the notification "You are in combat." (`inst:140`) and the rune stays shut (KC2 item 2, fork 179e8ffa7: return true) | silent; the rune opens | **rows defect, low**: no script command sends a notification (kc-rows D11: open work, A25); kc-rows' RESET_DOOR_OR_BUTTON under 800004 gives RN10 | RN10 green on both (round 1); RN11 asked per world by a `when` on W1 (9.2 K4) |
| D5 | the AI class of 91920, 91928, 92935 (no script name) | the default AI (no as_rows) | EventAI | none: the spell lists run the same | W2 reads the package at the Watcher |
| D6 | the restore writes `script_name` and `flags_extra` | | `karazhan_crypt_restore.sql` sets them though the as_rows changed only `ai_name` | **restore note** (as CG D6): put back `ai_name` only | nobody |
| D7 | the 27 carriers 800001 / 800002 on a world carrying the as_rows | the C++ objects do the work | the carriers do it; on a C++ world they stand inert (step 0 terminates on 230000, `rows:117`, `:119`) | none: invisible units a GM sees | nobody |
| D8 | a killed Skeletal Remains' respawn | 1800 s (`inst:219`) | the spawn's 18000 s | **rows defect, low**: the as_rows sets the 96 spawns' `spawntimesecsmin/max` to 1800 (the restore puts 18000 back) | nobody (SR7, a 30 min wait) |
| D9 | the runes' `data2` | the C++ click passes 10800 itself; a GM `.gobject toggle` or an in-combat use takes `data2` | 3 h on every world that carries the as_rows | data: none if every world carries it (section 6 point 5) | nobody (RN12) |
| D10 | the Tomb of the Unrepentant (and Pauper's Walk 2006634) after a load with Marrowspike / Alarus dead | open again (KC2 item 6: `Load` + `OnObjectCreate`) | nothing reopens it: shut, Hivaxxis sealed | **rows defect, medium (a dead end)**: no rule fires on an object's creation after a load; a kept difference unless kc-rows finds a carrier (a spawn-time rule on a unit that respawns with the map, gated on 43001 and the boss dead) | L2 (kc-reload): red on the rows world |

Equal by construction: the Watcher's yells (the C++ raw text, the rows' broadcast with the same text, both chat type yell), Alarus's
summon and yell, the doors' death rules (the C++ hook runs first; the rows' door step aborts on an open door and takes the line and the
music with it, AL8), the remains and the ambush (the carriers do per player what the trigger objects did), the gate's 10 s and kneel,
every spell list, the quests and the areatriggers.

## 1.18 Under the loaded module (what the as_rows state adds on a C++ world)

| Rows the package writes | Acts on a C++ world? | Why |
|---|---|---|
| `ai_name` EventAI on 91924, 91921, 91931 (`rows:18-21`) | no | each has a `script_name` the module registers: `selectAI` takes the script first (W2 shows the class) |
| `ai_name` EventAI on 91920, 91928, 92935 (`rows:17`, `:20`, `:22`) | yes | no script name: their rules run (D5) |
| Marrowspike's and Alarus's death rules (`rows:70-71`) | yes, and abort | the door is open by the C++ hook first; the abort skips the line and the music (AL8) |
| Gort's aggro and death rules (`rows:72-73`) | **yes, doubled** | no door to abort on, no gate (D2) |
| the Watcher's summon rule (`rows:74`) | no | the Watcher runs `trigger_summon_alarusAI` |
| the runes' kneel and yells (`rows:136-151`) | no | under 800002, whose 230000 is false where `necrotic_rune` is loaded |
| the carriers (`rows:153-325`) | no | step 0 terminates on 230000 at the trigger object (`rows:117`, `:119`) |
| the runes' `data2` 3 h (`rows:327-332`) | yes | template data (D9) |
| the gate's B282 kneel (14032) | no | `GOHello_karazhan_crypt_gate` returns true before the door branch |

Verdict: under the loaded module only Gort's two rules double (D2); everything else is shadowed by a script name, gated on 230000, or
deduped by its door. Section 6 point 1 asks which worlds carry the as_rows.

## 2. Existing cards (read)

| Old card | Covers | Measures what it claims? | Fate |
|---|---|---|---|
| a31 (333 lines, one session that unloads and reloads the module) | Krok 1 remains (SR1, SR2, SR4), 1b bats (TB1, TB3), 2 Gort's and Marrowspike's deaths (GO3, GO4, MS5, MS6), 3 a rune in combat (RN9, RN10), 4 `.gobject toggle` keeps a rune open (D9), 4 klik the six clicks (RN1-RN8), 5 Alarus's death (AL4-AL6), 6-7 the same under the loaded module | partly: `console = "module unload"` and the load are forbidden now (the world picks the mode); the deaths are `min 1` with no `max` (D2 passes); the kills `.damage 999999` at once (no spell read); `remains=` by a select that may not skip a not-selectable unit | **removed**: rewritten into kc-runes, kc-rune-combat, kc-alarus, kc-marrowspike, kc-gort, kc-remains, kc-tombbats |
| a31i3 (283 lines, Kroky 1-5 for i3) | the same, rows only | the same; the `i3` twin form is gone | **removed**: the kc-* cards run on both worlds |
| a31g (107 lines, `_events`) | the gate: keyless use stays shut, the keyed click opens, kneel, it shuts about 10 s later | yes (green on i2-20261024-232903 and i3-20261024-232612); no world proof | **rewritten into kc-gate**: its three steps and checks kept, W1 / W2 added (the Setup enters, reads, and goes out), GT3 bounded `mx 1`; the folder removed |

Rewritten 8 (the seven from a31 / a31i3, kc-gate from a31g), new 5 (kc-enkhraz, kc-corpsemuncher, kc-andreon, kc-reload,
kc-zone-pull), removed 3 (none kept). `retire` removes the three folders and their
`MAP.tsv` (lines 198-200) / `INDEX.md` (lines 330-332) entries; the flat copies in `Claude outputs/karty/test/` are deleted later.

## 3. Gap classes (every E and U line)

- **E** (0): every row is a chat line, a wire line, a Lua read or a GM read.
- **U** (7): MS2, MS3, AL3, HX2, HX3 (a second target on the threat list or a random one not on top: One alone, `ScriptMgr.cpp:4076`);
  GT5 (a lock skill: a warrior One has none); RN13 (the Watcher gone: a GM delete, and a crash on C++). A second player standing in
  the fight (not the zone pull's 0-threat entry) would make the five spell rows M; no card brings one (a bot's threat is not steerable).

## 4. Party spec

One alone (`party = ["One"]`, `group = false`), a level 60 warrior, `.god on` in the setup, for every card except kc-zone-pull.
kc-zone-pull: `party = ["One", "Two"]`, `group = true` (the grouped login recipe: `t1_char` `groups` / `group_member` rows, One 1,
Two 4), Two a player (not GM) parked at the landing. GM only for the setup and the reads (`.gm on/off`, `.god on`, `.instance unbind
800`, `.go creature|object|xyz`, `.damage`, `.quest add`, `.additem`, `.gobject info|toggle`, `.debug instancedata`, `.npc aiinfo`,
`.gps`), each that stands in for a player act marked `# FALLBACK`. No bot commands but kc-zone-pull's park.

## 5. Card plan (13 cards)

| Card | Group | C++ run | Rows run | Steps | Measures | Est |
|---|---|---|---|---|---|---|
| kc-runes | `Runes` | i2 (or i1 / w2) | i3 (or w1) | Setup; Runes 1-3; Runes 4-5; Rune 6 and Alarus | W1, W2, RN1-RN8 | 200 s |
| kc-rune-combat | `Runes` | i2 | i3 | Setup; Combat | W1, W2, RN9-RN11 | 90 s |
| kc-alarus | `Alarus` | i2 | i3 | Setup; Summon; Fight; Death | W1, W2, AL1, AL2, AL4-AL7 | 150 s |
| kc-marrowspike | `Marrowspike` | i2 | i3 | Setup; Fight; Death; Hivaxxis | W1, W2, MS1, MS4-MS7, HX1 | 150 s |
| kc-gort | `Gort` | i2 | i3 | Setup; Pull; Death | W1, W2, GO1-GO4 | 100 s |
| kc-enkhraz | `Enkhraz` | i2 | i3 | Setup; Fight; Death | W1, W2, EK1-EK4 | 100 s |
| kc-corpsemuncher | `Corpsemuncher` | i2 | i3 | Setup; Fight; Death | W1, W2, CM1, CM2 | 70 s |
| kc-andreon | `Andreon` | i2 | i3 | Setup; Fight; Death | W1, W2, AN1-AN3 | 70 s |
| kc-remains | `_events` | i2 | i3 | Setup; Lying; Trigger | W1, W2, SR1-SR5 | 90 s |
| kc-tombbats | `_events` | i2 | i3 | Setup; Walk; Ambush | W1, W2, TB1-TB4 | 80 s |
| kc-gate | `_events` | i2 | i3 | Setup; No key; Key; Shut | W1, W2, GT1-GT4 | 90 s |
| kc-reload | `_dungeon` | i2 only | i3 only | Setup; Done; Out; In; Reads | W1, W2, L1, L2, GT7, X1, X2 | 160 s (+ the wait) |
| kc-zone-pull | `_events` | i2 | i3 | Setup; Park; Pull; Held | W1, W2, ZP1, ZP2 | 100 s |

Thirteen cards, all built (kc-zone-pull live since KC2 item 1). Every card runs on both worlds and is written to the C++ as KC2 (fork
trt/kc2-karazhan-crypt 179e8ffa7) fixed it; a C++ world shows it only after the lab’s build (before it RN10, L2, ZP1, ZP2 read the old module, red).
Expected reds on the rows world: kc-rune-combat RN10 (D4, until kc-rows' shut-again step) and RN11 (D4: no notification), kc-zone-pull
ZP1, ZP2 (D1, until kc-rows' pull rules), kc-reload L2 (D10). Expected reds on the C++ worlds i1, i2, w2: kc-gort GO1, GO3, GO4 (D2) until
kc-rows gates Gort's rules on 43001. Round 1 (9.2): with KC2 on the C++ worlds and kc-rows on the rows world none of these is red; RN11 is
asked per world (9.2 K4), so no red is expected on either.

### 5.1 Card spec for `kc_cards.py`

Write `test-cases/Karazhan-Crypt/kc_cards.py` on the pattern of `Crescent-Grove/cg_cards.py` as it stands after its round 2 (`jstr` ...
`render`, `write_card`, `update_map`, `pick`, `pick_alive`, `gm_kill`, `hp_to`, `new_instance`, `lab_proof`, `pull_loops`,
`engage_at_spawn`, `esc`, `trtq`, `trtal`, `trttwo`, `click_object`, `FERR`). `OUTSIDE`, `UNBIND`, `ENTRANCE` as in 1.3. Each card's
`[card]`: `dungeon = "Karazhan Crypt"`, `suites = ["Karazhan Crypt"]`, `covers = ["modules/mod-karazhan-crypt/"]`, `depends` = the module,
`rows:KarazhanCrypt`, `trt:crates/trt/`; a header comment naming its C++ run and its rows run (5). Quotes cite the row ids. English
text. `retire` removes `_dungeon/a31`, `_dungeon/a31i3`, `_events/a31g` and their `MAP.tsv` / `INDEX.md` entries.

Rules every card keeps (Crescent Grove's 9.4 / 9.5 folded in):
- **Setup premises, said, with room.** Every Setup states its premises as `premise=True` checks: the unbind answered from outside (a
  new instance), W1 (either value), W2 (either class, either AI name), the unit's `seen <entry> hp` at the hop. W1 and W2 wait for their
  replies (`wait_for` 20 s) and their windows are 22 s: a world stall delayed replies 6-7 s in CG round 1. `lab_proof` puts a `.gps`
  round trip between the pick and `.npc aiinfo` (the selection must reach the map first). A premise failure is "nelze posoudit".
- **Matchers fit both modes.** A chat clause holds the literal text both the C++ (`MonsterSay` / `MonsterYell` / `MonsterTextEmote`, a
  raw string or the broadcast id) and the rows' broadcast carry; a sound is `sound music N` on both (`PlayDirectMusic` and command 16
  flag 8 both send SMSG_PLAY_MUSIC); a spell is `X by Y` (triggered ones never `start`); an object state is `go~ <entry> state a -> b`
  (wire) or `GO State: N` (`.gobject info` after `.go object <guid>`). The W2 matchers are class substrings (`trigger_summon_alarusAI`,
  `CreatureEventAI`): `typeid` names differ between MSVC and gcc around them.
- **A line that can come before its window opens** (a summon's yell written the same tick as the act that marks the window, a death
  line racing the kill's mark) is read from chat memory: `trtheard('<text>')` (a frame on `CHAT_MSG_MONSTER_YELL|SAY|EMOTE` armed in
  the Setup) at the step's end, E `heard=1`. RN7 and AL4 keep the chat clause and add the `trtheard` read.
- **The pull is at the spawn.** One hops `.go creature <guid>` (GM on), `.gm off` there, targets the unit and holds melee
  (`engage_at_spawn`: `{ melee = true }`, mark `p` before, `a` on the first `attack start by <entry>` by `wait_for`; `pull_loops` with
  the GM hit `.damage 1 1 585` after 10 s as the FALLBACK). No computed stand point (CG round 1: two fell under the map; `[UNDERMAP]` in
  the console is the sign). A GM sees hidden units and is off threat lists: nothing is pulled or read for combat while GM is on.
- **Names.** trt replaces the whole words One / Two / Three in every card string with the slot's name; no Karazhan Crypt unit or
  object name carries one, but every by-name pick goes through `esc` all the same.
- **Side.** Under `.gm on` the faction template is 35 and `UnitFactionGroup('player')` is nil: the quest side is `trtal()` (One's race),
  the same in the add, the title read and the status read.
- **Kills.** `hp_to` is not needed (no percentage rule in the crypt). A boss's death is a gated kill (`until` on `UnitName('target')`,
  `.damage <health_max> 1 585`, FALLBACK) after its read windows; trash the card does not fight dies by `gm_kill` (FALLBACK).
  `.respawn` is never used. A spell a boss may never get to cast (targets 2 and 5 with one player) has no clause (U).
- **Objects.** A click is `{ click = { object = N } }` (never `{ click = N }`, a creature); a keyless try is `{ use = { object = N } }`.
  An object is read by the wire's `go~` / `go+` and by `.gobject info`, never by `.gobject near`.
- **Timers.** No `creature_movement` wait is read. The unload delay is 20 s on i2 / i3 and 30 min on i1, w1, w2: kc-reload runs on i2 /
  i3 only. A summon's spawn line is not read (it fires before `Map::Add`).
- FERR from Setup in every card; `.god on` One never dies.

**kc-runes** (W1, W2, RN1-RN8), timeout 360. C++ run i2, rows run i3.
- Setup: `OUTSIDE`, `UNBIND`, `ENTRANCE` (new instance, mark `in`), W1 (mark `w`), `.go creature 2565680` (SETUP), W2 at the Watcher,
  `trtheard` armed.
- "Runes 1-3", "Runes 4-5", and rune 6 in "Rune 6 and Alarus": per rune in the order 4013143, 4013144, 4013145, 4013147, 4013148, 4013149: `.go object <guid>` (SETUP),
  `gm_kill` of every hostile unit within 25 yd (FALLBACK: the trash is not the card's; the Forgotten Soul 2565574 stands on 4013149,
  Andreon 34 yd from 4013147 is left), `.gm off`, an `until` out of combat (1 s x 6), mark `u<n>`, the click, wait 3, `.gobject info`,
  `.gm on`. Checks: RN1, RN2 per rune; RN3 at u1, RN4 at u3, RN5 at u5; RN6 at u2, u4, u6.
- "Rune 6 and Alarus": the sixth click (mark `u6`) and, in the same step (9.2 K1), hold to u6+27.5 at the last rune, `.gps` at u6+27.5 (9.3 K6: RN8's chat window needs a line inside it);
  `trtheard('words alone')` at the end. Checks: rune 6's RN1, RN2, RN6; RN7 (chat + heard), RN8.

**kc-rune-combat** (W1, W2, RN9-RN11), timeout 200.
- Setup: new instance, W1, W2, `trtnote` armed (a frame on `UI_ERROR_MESSAGE` keeping the last line).
- "Combat": `.go object 4013149` (SETUP; the Forgotten Soul 2565574 stands on it), `.gm off` (the Soul pulls; `pull_loops` with the GM
  hit as the FALLBACK), premise `combat=1` (Lua `UnitAffectingCombat('player')`), `.go object 4013143` (FALLBACK: the Soul follows, a
  hop in combat), premise `combat=1` at f0b, mark `f1`, the click, `trtnote` read at f1+2, `.gobject info 4013143` at g1, `.gps` after.
  `.debug instancedata 0` at f1+2.5 (W1 again, inside RN11's window). Checks: RN9, RN10 (`GO State: 1`), RN11 per world (9.2 K4):
  `note=combat` `when` W1 = 0 (C++), `note=none` `when` W1 = 1 (rows, the D4 gap).
  Then the Soul by `gm_kill`.

**kc-alarus** (W1, W2, AL1, AL2, AL4-AL7), timeout 300.
- Setup: new instance, W1, W2, `.quest add` 40310 or 40317 by `trtal()` after a self pick (FALLBACK), `trtq` premise `qlog done=nil`.
- "Summon": the six runes by `.gobject toggle <guid>` after `.go object <guid>` (FALLBACK: kc-runes plays the clicks; a toggle runs no
  use script but sets the state the Watcher reads), mark `s6`, `.go creature 2565680` (SETUP: Alarus stands at the Watcher), E
  `words alone aren't enough` (chat) in s6..s6+10 as a premise, `seen 91928 hp` premise.
- "Fight": pick 'Alarus', `.gm off`, melee hold (marks `p`, `a`), hold to a+10. Checks: AL1, AL2.
- "Death": `.go object 4013110` is not needed (the door is 5 yd from the Watcher), the gated kill (mark `d`), `.gobject info 4013110` at
  d+3, `trtq` waited for (1 s x 10), `.quest status` by a self pick, `trtheard('to the pile')`. Checks: AL4-AL7.

**kc-marrowspike** (W1, W2, MS1, MS4-MS7, HX1), timeout 300.
- Setup: new instance, W1, W2, `.go creature 2565347` (SETUP), `seen 91920 hp`, `.go object 4013011` and `.gobject info 4013011`:
  premise `GO State: 1` (shut).
- "Fight": `engage_at_spawn` (marks `p`, `a`), hold to a+13. Check: MS1.
- "Death": the gated kill (mark `d`), `.go object 4013011` (SETUP), `.gobject info 4013011` at d+3. Checks: MS4, MS5, MS6.
- "Hivaxxis": mark `hx`, `.gobject info 4013011` (MS7: still open), then `.go creature 2565594` (FALLBACK, a hop through the door read
  open), `walk_to` -11257.7 -1746.8 (3.5 yd south-west of his spawn, 9.3 K7), `engage_here` (marks `p2`, `a2`), `.npc aiinfo` at a2+5
  (record, 9.2 K5), hold to a2+16, the gated kill. Premise: `melee by 91929 on player` at least twice in a2..a2+7 (he reaches One).
  Check: HX1.

**kc-gort** (W1, W2, GO1-GO4), timeout 250.
- Setup: new instance, W1, W2, `.go creature 2567485` (SETUP; he walks: the hop lands at his live spot), `seen 92935 hp`.
- "Pull": `.go creature 2567485` again, `engage_at_spawn` (marks `p`, `a`), hold to a+12. Checks: GO1, GO2.
- "Death": the gated kill (mark `d`), `.gps` at d+5, `trtheard('His grips holds me')`. Checks: GO3, GO4.

**kc-enkhraz** (W1, W2, EK1-EK4), timeout 250: Setup (new instance, W1, W2, `.go creature 2565412`, `seen 91916 hp`); "Fight"
`engage_at_spawn`, hold to a+53; "Death" gated kill.

**kc-corpsemuncher** (W1, W2, CM1, CM2), timeout 200: Setup (`.go creature 2565409`, `seen 91917 hp`); "Fight" hold to a+8; "Death".

**kc-andreon** (W1, W2, AN1-AN3), timeout 200: Setup (`.go creature 2565558`, `seen 91919 hp`); "Fight" hold to a+12; "Death".

**kc-remains** (W1, W2, SR1-SR5), timeout 200.
- Setup: new instance, W1, W2.
- "Lying": `.go creature 2565503` (SETUP; 28 yd from the nearest trigger), `.gm off`, `pick('Skeletal Remains')` (mark `rb`). Check: SR1.
- "Trigger": `.gm on`, `.go xyz -11145 -1805 -28.5 800` (SETUP: a31's point, 7.8 yd from trigger 4013151 and remains 2565490), mark
  `rm`, `.gm off`, wait 6, `pick('Skeletal Remains')` (mark `ra`), hold to rm+20 (the risen remains fight), `.gm on`. Checks: SR2-SR5.

**kc-tombbats** (W1, W2, TB1-TB4), timeout 200.
- Setup: new instance (lands 37 yd from the trigger), W1 (W2 is taken at the end: the Watcher stands 28 yd from the trigger, and a walk
  there would cross it).
- "Walk": `.gm off`, `walk_to` -11081 then -11088 -1797.5 (mark `tb0` between), `wait_for` the music, mark `tb`, wait 1. Check: TB1, TB2,
  both windows tb0..tb+1 (9.2 K3: a window holds its step to its end).
- "Ambush": the `ff=` read at tb+1 (e1..e1e) and at tb+8.5..tb+11.5 (e2..e2e), `.gm on`, W2 at the Watcher. Checks: TB1 (F a second
  music in e1..e2e), TB3, TB4.

**kc-gate** (W1, W2, GT1-GT4): a31g's steps. Setup: new instance (ENTRANCE), W1, W2, then `OUTSIDE` (SETUP). "No key": `.additem 51356
-1` (premise: none in the bags), `.gm off`, `walk_to` -11067.9 -1828.5, mark `g1`, `{ use = { object = 14032 } }`, `.gobject info 14032`
(mark `g2`). "Key": `.gm on`, `.additem 51356 1` (FALLBACK: the key's quest chain is outside), `.gm off`, mark `k0`, the click, wait 1,
`.gobject info 14032` (mark `k1`), wait to k0+14 (GT4's wire window k0+8..k0+14 is in this step, 9.2 K2). "Shut": wait 2,
`.gobject info 14032` at k0+16 (mark `c0`). Checks: GT1-GT4.

**kc-reload** (W1, W2, L1, L2, GT7, X1, X2), timeout 420, i2 / i3 only.
- Setup: new instance, W1, W2, `.additem 51356 1` (FALLBACK); premise `seen 91920 hp` in in..in+30 (9.3 K8: the wire's only
  sight of Marrowspike before the load comes about 2 s after `in`).
- "Done": rune 1 `.gobject toggle 4013143` (FALLBACK, the unload's witness, premise `GO State: 0` at rw), `.go creature 2565347`
  (SETUP), Marrowspike by `gm_kill` (FALLBACK: his fight is kc-marrowspike's), premise `ms=dead`.
- "Out": `ENTRANCE` (SETUP hop back), `.gm off`, `walk_to` -11068.3 -1814.1 (5011), `until` not `IsInInstance()` (mark `out`), `.gps`
  at out+3. Check: X2.
- "In": wait 25 s outside (the 20 s unload), the click on the gate 14032 from the landing, `walk_to` -11068.3 -1811.7 (5008) within
  its 10 s, `until IsInInstance()` (mark `in`), `.gps` at in+2. Checks: GT7, X1.
- "Reads": `.go creature 2565347` (SETUP), `pick`: `ms=dead|none` at in+12; `.go object 4013011`, `.gobject info 4013011` at in+14
  (L2: E `GO State: 0`); `.go object 4013143`, `.gobject info` at rx (premise `GO State: 1`: the load happened). Checks: L1, L2.

**kc-zone-pull** (W1, W2, ZP1, ZP2). `party = ["One", "Two"]`, `group = true`. Built on cg-zone-pull (`trttwo`, `vis` / `far`
premises, the `+stay` park). Two at the landing; One pulls a Risen Crypt Guard 91925 within Two's view but beyond 30 yd (the builder
picks the spawn from section 6 point 7's positions). Live since KC2 item 1; the rows world red until kc-rows' pull rules (D1).

## 6. Open SELECTs (the lab, read-only)

Fifteen points, in the port notes; answers to the port notes, then a
section 9.2 here. Points 1, 2 and 5 first.

1. `creature_template` (`ai_name`, `script_name`, `unit_flags`, `flags_extra`, `spell_list_id`, `faction`, `health_max`) of 91910-91932,
   92935, 800001, 800002 on i1, i2, w2, i3, w1: which worlds carry `karazhan_crypt_as_rows.sql` (D2's reach, D7).
2. `map_template` 800 `script_name` per world; the latest startup log's `[mod-karazhan-crypt]` line and any `Script not found:` naming
   one of the eight names (1.1 sources).
3. `conditions` 230000, 999, 1000, 43001, 800002, 800010-800038 per world.
4. `creature_ai_events` / `_scripts` WHERE the creature is 91920-91931, 92935, 800001, 800002; `generic_scripts` 8000001-8000003;
   `gameobject_scripts` 4013143-4013149 and 14032, per world.
5. `gameobject_template` 177302, 177305-177309 (`data2`), 177203 (`data1`, `data2`), 177312, 2006634 per world (D9: 3 s or 3 h).
6. `creature` WHERE `id` = 91924: `spawntimesecsmin/max` per world (D8); `creature` 8000100-8000126 per world.
7. `creature` 2565347, 2565409, 2565412, 2565490, 2565503, 2565558, 2565574, 2565594, 2565680, 2567485 (position, spawn times), and every
   91925 spawn within 120 yd of -11068 -1806 (kc-zone-pull's pull).
8. `gameobject` 4013008, 4013011, 4013110, 4013143-4013149, 4013151, 14032 (position, state, spawn time).
9. `broadcast_text` 66105-66108 and 800101-800104 (text, chat type, sound) per world.
10. `creature_spells` 201002, 201051, 201052, 201053, 201054, 180104, 111210 (targets, timers; any lab change).
11. `areatrigger_teleport` / `areatrigger_template` 5001, 5008, 5011 per world.
12. Lock.dbc 1658: every slot (type, index / key item, skill, value): which key and which skills open the gate (GT5, D3); Lock.dbc 57
    (the chests).
13. `quest_template` 40310, 40317 (`RequiredRaces`, `ReqCreatureOrGOId1`) and their quest relations; which quest rewards item 51356.
14. `instance_data_slot` WHERE `map` = 800 (L3).
15. `creature_linking` WHERE `guid` IN (2568423, 2568424, 2565645) (flags; T3).

`Instance.UnloadDelay` is known (20000 on i2 / i3, 1800000 on i1 / w1 / w2): no SELECT.

## 7. Notes for the first runs (guesses, said)

- W2 at the Watcher: a GM sees the invisible trigger, so the by-name pick should hold; if the pick misses ("You should select a
  creature."), the builder moves W2's package read to Gort (`AIName: EventAI|AIName:  -`) and keeps W1 as the mode proof.
- RN7: the Watcher summons in his own update; his grid is 150-250 yd from the runes. If the sixth click shows no Alarus line within 8 s
  on both worlds, the Watcher's cell was not active (no player near): a lab fact, not a rows or module defect; the card then reads RN7
  after a `.go creature 2565680` hop (FALLBACK, said).
- RN6's forbid windows are the gaps between clicks; a Watcher line late from the click before would land in them. The click spacing
  (about 12 s with the kills) is wider than any yell's delay seen (none is delayed: the yell is in the use).
- kc-rune-combat: the Soul is level 61; `.gm off` on the rune pulls it at once. `trtnote` assumes benilla raises `UI_ERROR_MESSAGE` for
  SMSG_NOTIFICATION (trt's own GM listener reads `.gm` answers the same way, `main.rs:2715-2740`); if the frame stays empty on the C++
  world too, RN11 goes U and D4 has no reader.
- MS4 / AL6: the wire's `go~` line needs the door in view; the Tomb door is 68 yd from Marrowspike, Pauper's Walk 5 yd from the Watcher.
  The `.gobject info` read after `.go object` is the second reader.
- SR2: a31's point is from a module-off run; the remains near it rise on both worlds if the sign stands within 30 yd of them. If the
  rows' sign is placed at the player rather than at the trigger (`rows:128`, data_flags 18), the set of risen remains differs slightly:
  SR4 picks the nearest, which is 7.8 yd from both.
- TB1: the rows' range check is 19 yd in 3D (800036), the C++ 20 yd in the trigger's search: the walk ends 4.3 yd from the object, well
  inside both.
- TB3: the natural Fearfeaster 2567894 stands 170 yd away; `far` (beyond 30 yd) is what it reads as. Two summons (one per player) are
  impossible with One alone.
- L2: KC2 item 6 reopens the doors on a C++ world after the lab’s build (`GO State: 0`); the rows world shows `GO State: 1` (D10). If rune 1
  reads open at rx, the instance did not unload within the 25 s: the premise stops the card (cannot judge), not a red.
- Thirteen cards make thirteen new instances: at most 5 an hour per account, so the lab spaces them.

## 8. Coverage check (Opus, 2026-11-02)

Board task KC1 box 1. An independent inventory of map 800 from the base SQL and the updates: every `creature` entry spawned on 800 (22
entries), its `ai_name`, `script_name`, spell list, linking, path; every `gameobject` on 800 with a script, lock, loot or door state, and
the gate 14032 on map 0; `areatrigger_teleport` / `_template` to, from or on 800; the quests that count a map-800 unit; against the
module C++ (eight names) and the d6 as_rows at 32089a717.

### 8.1 Every row to its card

Read by a card: W1, W2, RN1-RN11, AL1, AL2, AL4-AL8, MS1, MS4-MS7, HX1, GO1-GO4, EK1-EK4, CM1, CM2, AN1-AN3, SR1-SR5, TB1-TB4, GT1-GT4,
GT7, L1, L2, Q1, X1, X2; ZP1, ZP2 by kc-zone-pull.
No card: RN12, GO5, EK5, SR6, SR7, TB5, TB6, GT6, L3, Q2-Q4, T1-T7, X3-X6 (each with its reason); U: RN13, AL3, MS2, MS3, HX2, HX3, GT5.

### 8.2 Rows defects and module defects

Rows defects (trt, `karazhan_crypt.py` and the restore):
- D2 (medium): Gort's rules 9293501 / 9293502 without an instance-script gate double his lines and the music on a C++ world carrying
  the as_rows; gate them on 43001 (and 9192001 / 9192801 for form), as cg-rows did.
- D3 (low): the gate opens to a lock skill without the key; a shut-again step under a lacks-51356 condition.
- D4 (low): no "You are in combat." on the rows; no script command sends a notification. Open work (A25), not a deviation. RN10:
  a shut-again step under 999 (kc-rows) since KC2 item 2 keeps the rune shut on the C++.
- D8 (low): the remains' respawn 18000 s against the C++'s 1800 s.
- D6 (restore note): put back `ai_name` only.
- D1 (high for the design): KC2 item 1 landed (179e8ffa7); the rows need the pull (command 49 rules under 43001-gated map conditions), kc-rows.
- D10 (medium): after a load the rows leave the Tomb door shut (KC2 item 6 reopens it on the C++); a kept difference unless kc-rows finds
  a carrier.

Module defects, the **KC2 list**, all six fixed on fork trt/kc2-karazhan-crypt 179e8ffa7 (<wow>/source/tw-kc2); a C++ world carries
them after the lab’s build:
1. `inst:37-38` the zone pull is dead code (`!pCreature->IsInCombat()` is always false in the hook): drop it, as CG2 e293b0bd1 did.
2. `inst:138-141` a rune used in combat says "You are in combat." and returns false, so the core opens it anyway
   (`GameObject.cpp:1555-1561`): return true.
3. `inst:129-135` no null check on the Watcher before `MonsterYell`: a rune clicked with no 91931 within 300 yd crashes the world.
4. `inst:226-239` `paupers_walk_door` is never registered (dead code; the death hook opens the door): remove.
5. `trig:35-66` the gate's 25 s reset acts on a door already shut at 10 s (`UseDoorOrButton(10)`): remove or align.
6. L2: no `Save` / `Load` and no reopen on `OnObjectCreate`: after an unload the Tomb of the Unrepentant (and Pauper's Walk) come back
   shut while Marrowspike (and the despawned Alarus) stay dead, sealing Hivaxxis. Fixed: the deaths saved, the doors set ACTIVE on
   creation; kc-reload L2 reads it.

### 8.3 The gaps checklist (`agent-wiki/gaps-checklist.md`), the ten questions

| Question | Answer for this plan |
|---|---|
| 1. can each check fall? | every line and music has `mn 1 mx 1` (falls on silence and on a double: D2); the object reads fall when a door stays shut; RN6 falls when a yell is added; RN8 falls on a second Alarus; TB4 falls on an early Fearfeaster; SR1 falls if the remains stand at spawn; GT1 falls if a keyless use opens |
| 2. GM-set vs played | played: every pull (an engage at the spawn), the six rune clicks, the in-combat click, the gate's use and click, the walks out through 5011 and in through the gate and 5008, the walk into the ambush. GM-set: the kills (gated), the trash around the runes, the runes' toggles in kc-alarus (kc-runes plays them), the key, the quests by `.quest add`, Marrowspike's death in kc-reload |
| 3. places a player cannot reach | no hop passes a shut door: Hivaxxis only after MS7 reads the Tomb door open; the gate is walked; every other hop is to a spawn or an object |
| 4. which world | W1 (the store) and W2 (the module's class and the package's AI name, one line) in every Setup; the header names each card's C++ and rows run |
| 5. shortcut kills | every boss is fought to the end of its read windows, then a gated kill; Alarus's summon is GM-set in kc-alarus only |
| 6. anchored windows | every window hangs on `p`, `a`, `d`, `u<n>`, `f1`, `rm`, `tb`, `k0`, `out`, `in` set by the act or a `wait_for` |
| 7. scaled | nothing scaled; SR7 (30 min) and TB5 (150 s) are not read |
| 8. what the card does not see | the U rows (section 3); the kneel is a wire emote, the music a wire packet (not that anyone heard it) |
| 9. console errors | FERR from Setup in every card; a C++ crash (KC2 item 3) would end the run |
| 10. staleness | `depends` = the module, `rows:KarazhanCrypt`, `trt:crates/trt/` |

## Mechanic count

90 rows: M 83, E 0, U 7 (W1-W2, RN1-RN13, AL1-AL8, MS1-MS7, HX1-HX3, GO1-GO5, EK1-EK5, CM1-CM2, AN1-AN3,
SR1-SR7, TB1-TB6, ZP1-ZP2, GT1-GT7, L1-L3, Q1-Q4, T1-T7, X1-X6). D: 10 (D1-D10; rows defects D1, D2, D3, D4, D8, D10; restore note D6). KC2: 6 items, fixed on 179e8ffa7.
Cards: 13, all built. Old cards: a31, a31i3 removed (rewritten), a31g rewritten into kc-gate.

## 9. Review

### 9.1 Opus review (KC1 box 2, 2026-11-02)

Read against `gaps-checklist.md`, the lab’s section 6, the module (`mod-karazhan-crypt/src`) and KC2 179e8ffa7; cards regenerated, lint 13
clean, the 13 dry runs resolve. Cards are written to the C++ as KC2 fixed it (the coordinator's word).

| # | Finding | Blocking | Fix |
|---|---|---|---|
| F1 | kc-rune-combat RN10 read "the rune still opens" (wire 1 -> 0): KC2 item 2 keeps it shut | yes | `.gobject info 4013143` at g1: E `GO State: 1`, F `GO State: 0`; not a wire forbid (a rows shut-again step may show 1 -> 0 -> 1); red on rows until kc-rows (D4) |
| F2 | kc-reload L2 record-only | yes | KC2 item 6: E `GO State: 0`, F `GO State: 1`; new D10 for the rows world |
| F3 | kc-reload had no proof that the instance unloaded (a 25 s wait, no witness) | yes (meaning) | rune 1 toggled open in Done (premise `GO State: 0` at rw), read at rx after the load (premise `GO State: 1`: no save keeps a rune's state) |
| F4 | kc-zone-pull held and worded "red on both worlds" | yes (KC2) | HELD dropped; ZP1 / ZP2 quotes: red on the rows world until kc-rows' pull rules (D1), on a C++ world before the lab’s build |
| F5 | D2 worded "red on every world that carries the rules" (would include i3 / w1) | no | red on the C++ worlds i1, i2, w2 until kc-rows gates on 43001; once on the rows worlds |
| F6 | kc-runes: the AoE `until` (mx 6) gives up silently, a click could fall in combat (RN9's branch) | no | mark o<n> + `ooc=` read, premise `ooc=1` between o<n> and u<n> |
| F7 | kc-alarus marked t6 after the sixth toggle; the Watcher (C++ every update, rows 1 s) may summon before the mark | no | t6 before the sixth `.gobject toggle` |
| F8 | RN11's `trtNote` kept only the last UI message: a later error hid the notice | no | the frame accumulates; the read prints `note=combat` or `note=none` plus `all=...`; E `note=combat` |
| F9 | kc-rune-combat had no combat proof after the hop to rune 1 | no | mark f0b + premise `combat=1` before f1 |
| F10 | kc-gate GT6 text stale after KC2 item 5 | no | the 25 s back timer is gone; the gate autocloses at 10 s by its template |

Checked and kept: `.gm off` + `.aoedamage 50000 25` for the rune trash is safe (`.god on` holds One at 1 HP; the AoE check
`AnyAoETargetUnitInObjectRangeCheck` skips self, friends and non-targetable units, so the remains are untouched; Andreon, 42838 HP,
stands 34.6 yd from 4013147, outside the 25 yd); kc-tombbats' walk end -11088 -1797.5 is 16.3 yd from trigger 4013008 (the first leg
23.3 yd, the landing 37 yd); kc-remains' `rm` mark right after the hop is right (the C++ check and the rows' command 68 both count GMs);
kc-rune-combat's Soul cleanup is a control step only; W2 accepting EventAI or NullAI is harmless (91931 is EventAI on all five worlds, the class
premise decides); clicks use `{ click = { object = N } }` (no creature clicks); the key 51356 (max_count 1) comes in kc-gate and
kc-reload; quest picks go by race (`trtal`, RequiredRaces 589 / 434); unit names go through `esc`; RN7, AL4, GO3 read by `trtheard`;
every hop and walk has a known ground z; every card names its C++ and rows world; INDEX / MAP carry no change outside Karazhan Crypt
against fork tc/cards-new-way 8b22701ea (the review's INDEX edit takes only the three retitled KC lines).

Risks for the first lab round:
- A C++ world before the lab’s build of KC2 shows the old module: RN10, L2, ZP1, ZP2 red there; read those after the build.
- RN7: whether the Watcher's cell is active at 162 yd from rune 6 (his yell may not reach the client).
- `trtnote`: whether the frame catches the SMSG_NOTIFICATION text (UI_ERROR_MESSAGE vs UI_INFO_MESSAGE).
- kc-reload: the unload must happen within the 25 s outside (i2 / i3 only, UnloadDelay 20000); the rx premise stops the card if not.
- kc-tombbats: the walk geometry in the entrance hall (a stuck walk misses the 16 yd trigger).
- D10 stays red on the rows world unless kc-rows finds a carrier; D2 red on i1 / i2 / w2 until kc-rows.

### 9.2 Round 1 (the lab’s r82/r83, cards cb004634e, 2026-11-02)

Rows i3-20261102-075553 (kc-gate rerun i3-20261102-081042), C++ i1-20261102-075559 (core f4639f5c with KC2), kc-reload C++
i2-20261102-075559. Green on both modes: kc-alarus, kc-andreon, kc-corpsemuncher, kc-enkhraz, kc-gort, kc-remains, kc-zone-pull,
kc-reload (so D1, D2, D4's RN10 and D10 are closed by kc-rows and KC2: no expected red is left in the header).

| # | Card, step | Read | Fix |
|---|---|---|---|
| K1 | kc-runes Alarus, RN7 and RN8 | cannot judge on both: the judge cuts a window at the end of the step that holds its `after` mark (`owner_span`, judge.rs), and `u6` sat in "Runes 4-6", which ended about u6+7.5; RN7 (u6..u6+8) was cut, RN8 (u6+8..u6+30) began after it. The yell came once on both | a card fault: rune 6 moves into the step "Rune 6 and Alarus", whose own wait holds it to u6+30.5; steps now Runes 1-3, Runes 4-5, Rune 6 and Alarus |
| K2 | kc-gate Shut, GT4 | cannot judge on both: the window k0+8..k0+14 hangs on `k0` of the step "Key", which ended at about k0+3, so it had no length | a card fault: the GT4 wire clause moves into "Key", held to k0+14 by a wait; "Shut" keeps the `.gobject info` read at k0+16 |
| K3 | kc-tombbats Ambush, TB4 | red on both: the first `ff=` read came 18.7 s after the music (trt "step Walk held 18.7 s ... to cover its clauses' windows"): TB1's tb0+20 and TB2's tb0+12 held the Walk step, and the Fearfeaster summoned 7.0 s (C++) / 6.8 s (rows) after the music was already there. Both worlds summon at 7 s: no behaviour difference | a card fault: TB1 and TB2 end at tb+1 (`before`), the reads come at tb+1 and tb+8.5..tb+11.5; the music's "once" is kept by a forbid of a second music in e1..e2e |
| K4 | kc-rune-combat Combat, RN11 (rows) | red on the rows world as the card said (D4, kc-rows D11: `note=none all=nil`); C++ `note=combat all= \| You are in combat.`. The C++ sends SMSG_NOTIFICATION (`SendNotification`, `inst:140`, KC2 line 209); no script command does (ScriptMgr.h 0..99, 111; TALK's chat types are chat lines, not the UI notice), so no rows change can say it: a permanent rows red that would keep the dungeon from closing | the clause is asked per world: `.debug instancedata 0` read again at f1+2.5 and two variants with `when` on its reply (B112): `note=combat` where W1 = 0, `note=none` where W1 = 1 (the documented gap, D4 cited). A world W1 cannot name leaves both n/a and the step nelze posoudit. Parity needs a core script command that notifies (A25) |
| K5 | kc-marrowspike Hivaxxis, HX1 (C++) | red on C++ only. Rows: attack start 08:03:34.7, melee every 2 s, 12252 at +7.6 s. C++: attack start 08:15:01.2, ONE melee at that instant, a 1.3 yd chase step at +1.6 s, then nothing (no swing, no cast, no move, no attack stop) to the kill at +14.9 s; trt's face read him 3.5-3.6 yd off at +1.5 s and +14.8 s. 230: the same EventAI template and list 201053 on both; the module has no code for 91929. EventAI casts the list and swings in the same `if (Combat)` branch (CreatureEventAI.cpp:965-971), so both stopping together points away from the list's timer: either the branch is not reached (no victim after `SelectHostileTarget`, or no AI update) or One is refused to both melee and the cast for one reason (reach or line of sight). Also a card fault: the window a2+7..a2+10 missed half the 8-12 s first cast | the window a2+7..a2+13, the hold to a2+16; `.npc aiinfo` at a2+5 (record only: combat movement, melee, motion type). Cause on C++ open: if the stall repeats, 231 sends that reply and a 30 s fight's wire and world log |

### 9.3 Round 2 (the lab’s r84, cards dcea1214a, 2026-11-02)

Rows i3-20261102-083844 and i3-20261102-084756, C++ i1-20261102-083846 and i2-20261102-083846 (core f4639f5c with KC2). 11 of 13
green on both modes. B344's new lint (window-owner-maybe, trt c3ee4eaa) added K8.

| # | Card, step | Read | Fix |
|---|---|---|---|
| K6 | kc-runes Rune 6 and Alarus, RN8 | cannot judge on both; RN7 judged. A chat or combat forbid with no line of its log in its window is "cannot say it was not there" (judge.rs, the `Forbid` arm with `scan_where(...).is_empty()`). The step's `.gps` came at u6+30.5 (rows run: 07:42:54.9), half a second past the window's end u6+30, so the 22 s held no chat line | the hold before the `.gps` is 20 s, not 23: the reply lands at about u6+27.5, inside u6+8..u6+30; RN8's quote names it |
| K7 | kc-marrowspike Hivaxxis, HX1 (C++) | not reach, and not C++. The hop puts One exactly on his spawn (-11255.0 -1744.53 -15.69, every run). At the pull the core backs him out of One with a walk (`DoBackMovement`, TargetedMovementGenerator.cpp:429-443, the 4.8 yd / 1925 ms `walk to` at the attack start); with the two centres on one spot the angle is not One's choice. Rows r83 backed out south-west to -11258.7 -1747.6 (4.8 yd): no re-path, melee every 2 s, 12252 at +7.6 s. Green C++ r84 i1: 1.3 yd north-west, 12252 at +7.5 s. Red r82 i1 and r84 i2: backed out east to -11250.2 -1744.5 / -11250.6 -1746.5 (also 4.8 yd), then a 1.3 yd chase step 1.6-1.8 s later to -11251.5..-11251.8, z -15.2 (half a yard above the floor), 3.5 yd from One, then no swing, cast, move or attack stop to the kill. At 4.8 yd he is in reach (reach is at least `ATTACK_DISTANCE` 5, Unit.cpp:11122; the rows run swung from 4.8 yd), and the chase re-paths an in-reach victim only when `IsWithinLOSInMap` fails (TargetedMovementGenerator.cpp:58-63): east of the spawn he had no sight of One. The incomplete path left him 3.5 yd off on a ledge; there `CanAutoAttackTarget` refuses melee for no line of sight (Unit.cpp:422, NOT_IN_RANGE) and the cast's LOS check refuses 12252 the same way, while the victim and CHASE stay (aiinfo identical). The chase recomputes only when the victim moves 0.5 yd or he is out of chase distance (TargetedMovementGenerator.cpp:316-334); One stood, so nothing changed. Inferred, not read: no server LOS read was taken. Rows i3 runs the same core; its runs backed out to the other side | One walks off the spawn 3.5 yd south-west (-11257.7 -1746.8, floor z -15.7) before `.gm off`: a player's stand in front of him, on the line the rows run proved in sight, so he is in reach and sight without a back-out. New premise: `melee by 91929 on player` at least twice in a2..a2+7, so a boss that cannot reach One reads cannot judge, not a list fault. The aiinfo stays (record). Core: a chasing creature that ends in reach without sight of a standing victim never re-paths; a possible core task (low: a player moves), not filed by this card |
| K8 | kc-reload Done, the `seen 91920 hp` premise | B344's lint: the premise sat in "Done" with in..in+120, `in` belongs to Setup (38-92.5 s long), so the window was cut; it passed only because the line came 2 s after `in`. The wire logs a unit's `seen` once, at its first sight: in round 1 no second `seen 91920` came at Done's `.gm on` or its hop to his spawn | the premise moves to Setup (`kc_setup(checks=...)`), in..in+30 |
